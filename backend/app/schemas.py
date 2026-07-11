from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, EmailStr, Field


# ---- Auth ----

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: Optional[str] = None


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ---- Workflows ----

class WorkflowCreate(BaseModel):
    goal: str = Field(min_length=3)
    title: Optional[str] = None


class WorkflowOut(BaseModel):
    id: str
    title: str
    goal: str
    status: str
    graph: Optional[dict] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ---- Runs / Nodes ----

class NodeOut(BaseModel):
    id: str
    node_key: str
    name: str
    tool: str
    depends_on: list[str]
    status: str
    output: Optional[Any] = None
    error: Optional[str] = None
    attempt: int
    max_retries: int
    runtime_ms: Optional[int] = None
    requires_approval: bool

    class Config:
        from_attributes = True


class RunOut(BaseModel):
    id: str
    workflow_id: str
    status: str
    result: Optional[Any] = None
    error: Optional[str] = None
    started_at: datetime
    finished_at: Optional[datetime] = None
    nodes: list[NodeOut] = []

    class Config:
        from_attributes = True


class LogOut(BaseModel):
    id: str
    node_key: Optional[str] = None
    level: str
    message: str
    meta: Optional[Any] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ApprovalOut(BaseModel):
    id: str
    run_id: str
    node_key: str
    reason: str
    status: str
    requested_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ApprovalDecision(BaseModel):
    decision: str  # "approve" | "reject" | "modify"
    modified_params: Optional[dict] = None
