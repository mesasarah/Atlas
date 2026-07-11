from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers import auth_router, workflows_router, executions_router, tools_router, ws_router

app = FastAPI(
    title=settings.APP_NAME,
    description="The execution engine for autonomous AI agents.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(workflows_router.router)
app.include_router(executions_router.router)
app.include_router(tools_router.router)
app.include_router(ws_router.router)


@app.on_event("startup")
def on_startup():
    # For a portfolio/demo deployment this creates tables directly.
    # For a real production rollout, run `alembic upgrade head` instead
    # (see alembic/ directory) and remove this call.
    Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME}
