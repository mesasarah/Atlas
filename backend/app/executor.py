import asyncio
import time
from datetime import datetime

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import WorkflowNode, Run, NodeStatus, RunStatus, ExecutionLog, Approval, ApprovalStatus
from app.tools.registry import get_tool
from app.ws_manager import manager
from app.config import settings


def _log(db: Session, run_id: str, message: str, level: str = "info", node_key: str | None = None, meta: dict | None = None):
    entry = ExecutionLog(run_id=run_id, node_key=node_key, level=level, message=message, meta=meta)
    db.add(entry)
    db.commit()


async def _broadcast_node(run_id: str, node: WorkflowNode):
    await manager.broadcast(
        run_id,
        {
            "type": "node_update",
            "node_key": node.node_key,
            "status": node.status.value if hasattr(node.status, "value") else node.status,
            "output": node.output,
            "error": node.error,
            "attempt": node.attempt,
        },
    )


async def _broadcast_run(run_id: str, status: str, extra: dict | None = None):
    payload = {"type": "run_update", "status": status}
    if extra:
        payload.update(extra)
    await manager.broadcast(run_id, payload)


def _ready_nodes(nodes: list[WorkflowNode]) -> list[WorkflowNode]:
    """Nodes whose dependencies have all succeeded and which are still pending."""
    done_keys = {n.node_key for n in nodes if n.status == NodeStatus.SUCCESS}
    ready = []
    for n in nodes:
        if n.status != NodeStatus.PENDING:
            continue
        deps = n.depends_on or []
        if all(d in done_keys for d in deps):
            ready.append(n)
    return ready


def _blocked_forever(nodes: list[WorkflowNode]) -> bool:
    """True if remaining pending nodes can never run because a dependency failed/cancelled."""
    failed_keys = {n.node_key for n in nodes if n.status in (NodeStatus.FAILED, NodeStatus.CANCELLED)}
    if not failed_keys:
        return False
    changed = True
    pending = {n.node_key: (n.depends_on or []) for n in nodes if n.status == NodeStatus.PENDING}
    skip = set()
    while changed:
        changed = False
        for key, deps in pending.items():
            if key in skip:
                continue
            if any(d in failed_keys or d in skip for d in deps):
                skip.add(key)
                changed = True
    return len(skip) == len(pending) and len(pending) > 0


async def _execute_node(db: Session, run: Run, node: WorkflowNode):
    node.status = NodeStatus.RUNNING
    node.started_at = datetime.utcnow()
    db.commit()
    await _broadcast_node(run.id, node)
    _log(db, run.id, f"Starting node '{node.name}' (tool={node.tool})", node_key=node.node_key, level="decision")

    start = time.monotonic()
    try:
        tool = get_tool(node.tool)
    except KeyError as e:
        node.status = NodeStatus.FAILED
        node.error = str(e)
        node.finished_at = datetime.utcnow()
        db.commit()
        _log(db, run.id, f"Unknown tool: {node.tool}", node_key=node.node_key, level="error")
        await _broadcast_node(run.id, node)
        return

    try:
        result = await asyncio.wait_for(tool.run(node.input_params or {}), timeout=settings.NODE_TIMEOUT_SECONDS)
    except asyncio.TimeoutError:
        result = None
        node.error = f"Node timed out after {settings.NODE_TIMEOUT_SECONDS}s"

    node.runtime_ms = int((time.monotonic() - start) * 1000)

    if result is not None and result.success:
        node.status = NodeStatus.SUCCESS
        node.output = result.output
        node.finished_at = datetime.utcnow()
        db.commit()
        _log(db, run.id, f"Node '{node.name}' succeeded in {node.runtime_ms}ms", node_key=node.node_key)
        await _broadcast_node(run.id, node)
        return

    # Failure path - retry with exponential backoff
    error_msg = result.error if result else node.error
    node.attempt += 1
    node.error = error_msg

    if node.attempt <= node.max_retries:
        node.status = NodeStatus.RETRYING
        db.commit()
        _log(db, run.id, f"Node '{node.name}' failed (attempt {node.attempt}): {error_msg}. Retrying...",
             node_key=node.node_key, level="warn")
        await _broadcast_node(run.id, node)
        delay = settings.RETRY_BASE_DELAY_SECONDS * (2 ** (node.attempt - 1))
        await asyncio.sleep(delay)
        node.status = NodeStatus.PENDING  # will be picked up again by the scheduler loop
        db.commit()
    else:
        node.status = NodeStatus.FAILED
        node.finished_at = datetime.utcnow()
        db.commit()
        _log(db, run.id, f"Node '{node.name}' failed permanently after {node.attempt} attempts: {error_msg}",
             node_key=node.node_key, level="error")
        await _broadcast_node(run.id, node)


async def run_execution_loop(run_id: str):
    """
    Drives a Run to completion (or pauses for approval). Safe to call again later
    to resume - it always re-derives what's left to do from persisted DB state.
    """
    db = SessionLocal()
    try:
        run = db.query(Run).filter(Run.id == run_id).first()
        if not run:
            return

        run.status = RunStatus.RUNNING
        db.commit()
        await _broadcast_run(run.id, "running")

        while True:
            nodes = db.query(WorkflowNode).filter(WorkflowNode.run_id == run_id).all()

            # Pause if any node is currently waiting on approval
            pending_approval = [n for n in nodes if n.status == NodeStatus.WAITING_APPROVAL]
            if pending_approval:
                run.status = RunStatus.WAITING_APPROVAL
                db.commit()
                await _broadcast_run(run.id, "waiting_approval")
                return  # executor exits; resume_run() will be called when approval resolves

            # Gate any pending node that requires approval and hasn't been gated yet
            gated_any = False
            for n in _ready_nodes(nodes):
                if n.requires_approval:
                    existing = db.query(Approval).filter(
                        Approval.run_id == run_id, Approval.node_key == n.node_key
                    ).first()
                    if not existing:
                        n.status = NodeStatus.WAITING_APPROVAL
                        db.add(Approval(
                            run_id=run_id,
                            node_key=n.node_key,
                            reason=f"Node '{n.name}' uses tool '{n.tool}' flagged as requiring human approval.",
                        ))
                        db.commit()
                        _log(db, run.id, f"Node '{n.name}' requires human approval before running.",
                             node_key=n.node_key, level="decision")
                        gated_any = True
            if gated_any:
                await _broadcast_run(run.id, "waiting_approval")
                run.status = RunStatus.WAITING_APPROVAL
                db.commit()
                return

            ready = _ready_nodes(nodes)
            if not ready:
                if all(n.status in (NodeStatus.SUCCESS, NodeStatus.SKIPPED) for n in nodes):
                    run.status = RunStatus.SUCCESS
                    run.result = {n.node_key: n.output for n in nodes}
                    run.finished_at = datetime.utcnow()
                    db.commit()
                    _log(db, run.id, "Run completed successfully.")
                    await _broadcast_run(run.id, "success", {"result": run.result})
                    return
                if any(n.status == NodeStatus.FAILED for n in nodes) or _blocked_forever(nodes):
                    run.status = RunStatus.FAILED
                    run.error = "One or more nodes failed and blocked downstream execution."
                    run.finished_at = datetime.utcnow()
                    db.commit()
                    _log(db, run.id, "Run failed.", level="error")
                    await _broadcast_run(run.id, "failed", {"error": run.error})
                    return
                # Nodes are RETRYING/RUNNING elsewhere - brief yield and re-check
                await asyncio.sleep(0.5)
                continue

            # Execute all currently-ready nodes concurrently (parallel branches)
            await asyncio.gather(*[_execute_node(db, run, n) for n in ready])
    finally:
        db.close()


def resume_run(run_id: str):
    """Schedule the execution loop again after an approval decision or manual resume."""
    asyncio.create_task(run_execution_loop(run_id))


def start_run(run_id: str):
    asyncio.create_task(run_execution_loop(run_id))
