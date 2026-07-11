import os
import httpx

from app.tools.base import BaseTool, ToolResult

# Uses Tavily's search API if TAVILY_API_KEY is set (generous free tier, simple REST API).
# Swap this out for any provider by changing the request below - the tool interface doesn't change.
TAVILY_URL = "https://api.tavily.com/search"


class WebSearchTool(BaseTool):
    key = "web_search"
    name = "Web Search"
    description = "Searches the web for a query and returns top results (title, url, snippet)."
    dangerous = False
    input_schema = {
        "type": "object",
        "properties": {"query": {"type": "string"}, "max_results": {"type": "integer", "default": 5}},
        "required": ["query"],
    }

    async def run(self, params: dict) -> ToolResult:
        query = params.get("query")
        max_results = params.get("max_results", 5)
        api_key = os.getenv("TAVILY_API_KEY", "")

        if not query:
            return ToolResult(False, error="No query provided")
        if not api_key:
            return ToolResult(
                False,
                error="TAVILY_API_KEY is not configured. Set it in backend/.env to enable web search.",
            )

        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    TAVILY_URL,
                    json={"api_key": api_key, "query": query, "max_results": max_results},
                )
                resp.raise_for_status()
                data = resp.json()
                results = [
                    {"title": r.get("title"), "url": r.get("url"), "snippet": r.get("content")}
                    for r in data.get("results", [])
                ]
                return ToolResult(True, output={"results": results})
        except httpx.HTTPError as e:
            return ToolResult(False, error=str(e))
