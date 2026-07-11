import json
import httpx

from app.config import settings
from app.tools.registry import list_tools

SYSTEM_PROMPT = """You are the planning module of Atlas AI, an agent orchestration platform.
Given a user's goal, decompose it into a directed acyclic graph (DAG) of executable steps.

You may ONLY use these tools:
{tools_json}

Respond with ONLY valid JSON (no markdown fences, no commentary) matching this exact shape:
{{
  "title": "Short title for this workflow",
  "nodes": [
    {{
      "key": "step_1",
      "name": "Human readable step name",
      "tool": "tool_key_from_the_list_above",
      "depends_on": [],
      "input_params": {{...matches the tool's input_schema...}},
      "requires_approval": false,
      "risk_score": 0.1
    }}
  ]
}}

Rules:
- "key" values must be unique, short, snake_case.
- "depends_on" lists the "key"s of nodes that must finish first (empty list if none).
- Set "requires_approval": true for any step that could spend money, delete data, publish
  content publicly, or send external communications (email, push to GitHub, etc).
- Keep plans to 2-6 nodes. Prefer the simplest DAG that accomplishes the goal.
- Only reference tools from the provided list. If no tool fits a step, use "http_request"
  or "python_executor" as a generic fallback.
"""


async def generate_plan(goal: str) -> dict:
    """Calls the Groq chat completions endpoint and parses the returned DAG JSON."""
    tools_json = json.dumps(list_tools(), indent=2)
    system_prompt = SYSTEM_PROMPT.format(tools_json=tools_json)

    if not settings.GROQ_API_KEY:
        # Deterministic fallback so the platform is demoable without a key configured.
        return _fallback_plan(goal)

    payload = {
        "model": settings.GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Goal: {goal}"},
        ],
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
    }
    headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}"}

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            f"{settings.GROQ_BASE_URL}/chat/completions", json=payload, headers=headers
        )
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]

    try:
        plan = json.loads(content)
    except json.JSONDecodeError:
        return _fallback_plan(goal)

    return _validate_plan(plan, goal)


def _validate_plan(plan: dict, goal: str) -> dict:
    valid_tools = {t["key"] for t in list_tools()}
    nodes = plan.get("nodes", [])
    cleaned = []
    keys_seen = set()

    for n in nodes:
        key = n.get("key")
        tool = n.get("tool")
        if not key or key in keys_seen or tool not in valid_tools:
            continue
        keys_seen.add(key)
        cleaned.append(
            {
                "key": key,
                "name": n.get("name", key),
                "tool": tool,
                "depends_on": [d for d in n.get("depends_on", []) if d in keys_seen or d == key],
                "input_params": n.get("input_params", {}),
                "requires_approval": bool(n.get("requires_approval", False)),
                "risk_score": n.get("risk_score", 0.1),
            }
        )

    if not cleaned:
        return _fallback_plan(goal)

    return {"title": plan.get("title", goal[:60]), "nodes": cleaned}


def _fallback_plan(goal: str) -> dict:
    """Used when no GROQ_API_KEY is set, or the model output couldn't be parsed."""
    return {
        "title": goal[:60],
        "nodes": [
            {
                "key": "search_context",
                "name": "Search for relevant context",
                "tool": "web_search",
                "depends_on": [],
                "input_params": {"query": goal, "max_results": 5},
                "requires_approval": False,
                "risk_score": 0.1,
            },
            {
                "key": "synthesize",
                "name": "Synthesize findings",
                "tool": "python_executor",
                "depends_on": ["search_context"],
                "input_params": {"code": "print('Synthesis placeholder - configure GROQ_API_KEY for real planning')"},
                "requires_approval": False,
                "risk_score": 0.1,
            },
        ],
    }
