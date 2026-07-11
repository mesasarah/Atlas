# Atlas AI

**The execution engine for autonomous AI agents.**

Give it a goal in plain English. It plans a dependency graph of tool-bound
steps, executes independent branches concurrently, pauses for human approval
before anything risky, retries failures with exponential backoff, and logs
every decision along the way.

## Status: working core, not the full original spec

This repository implements a real, running vertical slice of the platform:
auth, planner, DAG executor, sandboxed tool execution, live WebSocket
timeline, and a workflow builder UI. It intentionally does **not** yet
include everything from the original brief — no Celery/Redis task queue,
no RAG knowledge base, no tool marketplace, no scheduled/cron/webhook
triggers, no monitoring dashboards, no CI/CD pipeline. Those are natural
next slices to add on top of this foundation (see "Extending" below);
building them all at once would mean unverified code, and that's not
useful to hand you.

## Architecture

```
atlas-ai/
├── backend/            FastAPI service
│   ├── app/
│   │   ├── main.py          entrypoint, router wiring, CORS
│   │   ├── config.py        env-driven settings
│   │   ├── database.py      SQLAlchemy engine/session
│   │   ├── models.py        ORM schema (users, workflows, runs, nodes, logs, approvals)
│   │   ├── schemas.py       Pydantic request/response models
│   │   ├── auth.py          JWT + bcrypt
│   │   ├── planner.py       goal -> DAG via Groq's chat completions API
│   │   ├── executor.py      the scheduler: runs ready nodes, retries, pauses for approval
│   │   ├── ws_manager.py    WebSocket broadcast per run
│   │   ├── tools/           one file per tool (base.py defines the interface)
│   │   └── routers/         auth, workflows, executions, tools, ws
│   └── alembic/             migration scaffolding (create_all is used for the demo; see below)
├── frontend/            Next.js 15 (App Router) + TypeScript + Tailwind
│   ├── app/                 landing, login, signup, dashboard, workflow detail, run detail
│   ├── components/          AppShell, WorkflowGraph (React Flow), StatusBadge
│   └── lib/                 api client, auth store (Zustand), WebSocket hook
└── docker-compose.yml   Postgres + backend + frontend
```

### How a run actually executes

1. `POST /api/workflows` sends the goal to `planner.py`, which calls Groq's
   OpenAI-compatible `/chat/completions` endpoint with the tool registry's
   schema and asks for a DAG back as JSON. The result is validated (unknown
   tools and cyclic/dangling dependencies are dropped) and stored on the
   `Workflow.graph` column.
2. `POST /api/workflows/{id}/runs` materializes that graph into `WorkflowNode`
   rows for a new `Run`, then kicks off `executor.run_execution_loop` as an
   asyncio background task.
3. The executor repeatedly finds nodes whose dependencies have all
   succeeded, runs them concurrently via `asyncio.gather`, and broadcasts
   status over the run's WebSocket channel. Failing nodes retry with
   exponential backoff up to `MAX_RETRIES` before being marked `failed`.
   Nodes flagged `requires_approval` (or using a `dangerous` tool like the
   Python executor) stop the run in `waiting_approval` and create an
   `Approval` row instead of executing.
4. `POST /api/approvals/{id}/decide` resolves that gate and calls
   `resume_run`, which re-derives everything from the database and keeps
   going — so a run can be resumed after approval, after a backend restart,
   or after any crash, since state never lives only in memory.

### Tool system

Every tool is one file in `backend/app/tools/` subclassing `BaseTool`. Four
are implemented: `python_executor` (runs code inside a `docker run --network
none` sandbox with memory/CPU/PID limits), `http_request`, `web_search`
(Tavily-backed, optional), and `csv_analyze`. Adding a new one is:

```python
# app/tools/my_tool.py
from app.tools.base import BaseTool, ToolResult

class MyTool(BaseTool):
    key = "my_tool"
    name = "My Tool"
    description = "..."
    input_schema = {...}

    async def run(self, params: dict) -> ToolResult:
        ...
        return ToolResult(True, output={...})
```

...then add `MyTool` to `TOOL_CLASSES` in `app/tools/registry.py`. Nothing
else needs to change — the planner sees it automatically (it's included in
the tool list sent to the LLM), and the frontend picks it up from
`GET /api/tools`.

## Running it

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
# edit backend/.env: set GROQ_API_KEY (https://console.groq.com, free tier)
# optionally set TAVILY_API_KEY to enable the web_search tool

docker compose up --build
```

- Frontend: http://localhost:3000
- Backend docs (Swagger): http://localhost:8000/docs

Without `GROQ_API_KEY` set, workflow creation still works — the planner
falls back to a deterministic two-step plan so you can exercise the rest
of the system (execution, retries, approvals, live timeline) without a key.

### Local dev without Docker

```bash
# backend
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
# point DATABASE_URL at a local Postgres, or run just the db service:
#   docker compose up db
uvicorn app.main:app --reload

# frontend
cd frontend
npm install
npm run dev
```

### Database migrations

The demo uses `Base.metadata.create_all()` on startup for convenience.
For a real deployment, generate and run Alembic migrations instead:

```bash
cd backend
alembic revision --autogenerate -m "init"
alembic upgrade head
```

Then remove the `create_all()` call in `app/main.py`.

## Extending

Natural next slices, roughly in the order they'd matter for a real
deployment:

- **Task queue**: move `executor.run_execution_loop` off in-process asyncio
  and onto Celery + Redis so runs survive a backend restart mid-execution
  and scale across workers.
- **RAG knowledge base**: file upload + embeddings + pgvector, consulted by
  `planner.py` before generating a plan.
- **Monitoring**: Prometheus metrics from the executor (queue depth, retry
  rate, node duration) + a Grafana or in-app dashboard.
- **Scheduled/webhook triggers**: a `triggers` table + APScheduler or Celery
  beat to kick off runs on a cron or inbound webhook.
- **CI/CD**: GitHub Actions running `pytest` (backend) and `next build`
  (frontend) on push, then deploying to Railway/Render and Vercel.

## License

MIT — build on it freely.
