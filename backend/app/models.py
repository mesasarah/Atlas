import uuid
import enum
from datetime import datetime

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Text, Integer, Float, Enum, JSON, Boolean
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class NodeStatus(str, enum.Enum):
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    RETRYING = "retrying"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SKIPPED = "skipped"


class RunStatus(str, enum.Enum):
    QUEUED = "queued"
    PLANNING = "planning"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ApprovalStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    MODIFIED = "modified"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    api_keys = relationship("ApiKey", back_populates="user", cascade="all, delete-orphan")
    workflows = relationship("Workflow", back_populates="owner", cascade="all, delete-orphan")


class ApiKey(Base):
    __tablename__ = "api_keys"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    key_prefix = Column(String, nullable=False)
    hashed_key = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="api_keys")


class Workflow(Base):
    """A workflow is the durable definition of a goal + its planned DAG."""
    __tablename__ = "workflows"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    owner_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    goal = Column(Text, nullable=False)
    title = Column(String, nullable=False)
    status = Column(String, default="draft")  # draft | planned | archived
    graph = Column(JSON, nullable=True)  # {nodes: [...], edges: [...]}
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="workflows")
    runs = relationship("Run", back_populates="workflow", cascade="all, delete-orphan")


class Run(Base):
    """A single execution instance of a Workflow's DAG."""
    __tablename__ = "runs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    workflow_id = Column(UUID(as_uuid=False), ForeignKey("workflows.id"), nullable=False)
    status = Column(Enum(RunStatus), default=RunStatus.QUEUED)
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)

    workflow = relationship("Workflow", back_populates="runs")
    nodes = relationship("WorkflowNode", back_populates="run", cascade="all, delete-orphan")
    logs = relationship("ExecutionLog", back_populates="run", cascade="all, delete-orphan")
    approvals = relationship("Approval", back_populates="run", cascade="all, delete-orphan")


class WorkflowNode(Base):
    """A single DAG node's runtime state within a Run."""
    __tablename__ = "workflow_nodes"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    run_id = Column(UUID(as_uuid=False), ForeignKey("runs.id"), nullable=False)
    node_key = Column(String, nullable=False)  # matches key in workflow.graph
    name = Column(String, nullable=False)
    tool = Column(String, nullable=False)
    depends_on = Column(JSON, default=list)  # list of node_keys
    input_params = Column(JSON, default=dict)
    requires_approval = Column(Boolean, default=False)
    status = Column(Enum(NodeStatus), default=NodeStatus.PENDING)
    output = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    attempt = Column(Integer, default=0)
    max_retries = Column(Integer, default=3)
    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)
    runtime_ms = Column(Integer, nullable=True)

    run = relationship("Run", back_populates="nodes")


class ExecutionLog(Base):
    """Append-only audit log: every decision, tool call, and outcome."""
    __tablename__ = "execution_logs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    run_id = Column(UUID(as_uuid=False), ForeignKey("runs.id"), nullable=False)
    node_key = Column(String, nullable=True)
    level = Column(String, default="info")  # info | warn | error | decision
    message = Column(Text, nullable=False)
    meta = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    run = relationship("Run", back_populates="logs")


class Approval(Base):
    """A human-in-the-loop gate blocking a node until resolved."""
    __tablename__ = "approvals"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    run_id = Column(UUID(as_uuid=False), ForeignKey("runs.id"), nullable=False)
    node_key = Column(String, nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(Enum(ApprovalStatus), default=ApprovalStatus.PENDING)
    requested_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)
    modified_params = Column(JSON, nullable=True)

    run = relationship("Run", back_populates="approvals")


class ToolDefinition(Base):
    """Registry metadata for a tool (mirrors the code-level registry for the UI)."""
    __tablename__ = "tools"

    id = Column(UUID(as_uuid=False), primary_key=True, default=gen_uuid)
    key = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    input_schema = Column(JSON, nullable=False)
    dangerous = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
