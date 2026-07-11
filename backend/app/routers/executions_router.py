from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user
from app.models import RunStatus, NodeStatus, ApprovalStatus
from app.executor import start_run, resume_run

router = APIRouter(prefix="/api", tags=["executions"])


def _own_workflow_or_404(db: Session, workflow_id: str, user: models.User) -> models.Workflow:
    wf = db.query(models.Workflow).filter(
        models.Workflow.id == workflow_id, models.Workflow.owner_id == user.id
    ).first()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return wf


@router.post("/workflows/{workflow_id}/runs", response_model=schemas.RunOut, status_code=201)
def create_run(workflow_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    wf = _own_workflow_or_404(db, workflow_id, user)
    if not wf.graph or not wf.graph.get("nodes"):
        raise HTTPException(status_code=400, detail="Workflow has no planned graph yet")

    run = models.Run(workflow_id=wf.id, status=RunStatus.QUEUED)
    db.add(run)
    db.commit()
    db.refresh(run)

    for n in wf.graph["nodes"]:
        node = models.WorkflowNode(
            run_id=run.id,
            node_key=n["key"],
            name=n["name"],
            tool=n["tool"],
            depends_on=n.get("depends_on", []),
            input_params=n.get("input_params", {}),
            requires_approval=n.get("requires_approval", False),
            status=NodeStatus.PENDING,
            max_retries=3,
        )
        db.add(node)
    db.commit()
    db.refresh(run)

    start_run(run.id)
    return run


@router.get("/workflows/{workflow_id}/runs", response_model=list[schemas.RunOut])
def list_runs(workflow_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    _own_workflow_or_404(db, workflow_id, user)
    return db.query(models.Run).filter(models.Run.workflow_id == workflow_id).order_by(
        models.Run.started_at.desc()
    ).all()


@router.get("/runs/{run_id}", response_model=schemas.RunOut)
def get_run(run_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    run = db.query(models.Run).filter(models.Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    _own_workflow_or_404(db, run.workflow_id, user)
    return run


@router.get("/runs/{run_id}/logs", response_model=list[schemas.LogOut])
def get_run_logs(run_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    run = db.query(models.Run).filter(models.Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    _own_workflow_or_404(db, run.workflow_id, user)
    return db.query(models.ExecutionLog).filter(models.ExecutionLog.run_id == run_id).order_by(
        models.ExecutionLog.created_at.asc()
    ).all()


@router.get("/runs/{run_id}/approvals", response_model=list[schemas.ApprovalOut])
def get_run_approvals(run_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    run = db.query(models.Run).filter(models.Run.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    _own_workflow_or_404(db, run.workflow_id, user)
    return db.query(models.Approval).filter(models.Approval.run_id == run_id).order_by(
        models.Approval.requested_at.asc()
    ).all()


@router.post("/approvals/{approval_id}/decide")
def decide_approval(
    approval_id: str,
    payload: schemas.ApprovalDecision,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    approval = db.query(models.Approval).filter(models.Approval.id == approval_id).first()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval not found")
    run = db.query(models.Run).filter(models.Run.id == approval.run_id).first()
    _own_workflow_or_404(db, run.workflow_id, user)

    node = db.query(models.WorkflowNode).filter(
        models.WorkflowNode.run_id == run.id, models.WorkflowNode.node_key == approval.node_key
    ).first()

    if payload.decision == "approve":
        approval.status = ApprovalStatus.APPROVED
        node.status = NodeStatus.PENDING
    elif payload.decision == "reject":
        approval.status = ApprovalStatus.REJECTED
        node.status = NodeStatus.CANCELLED
    elif payload.decision == "modify":
        approval.status = ApprovalStatus.MODIFIED
        approval.modified_params = payload.modified_params
        node.input_params = payload.modified_params or node.input_params
        node.status = NodeStatus.PENDING
    else:
        raise HTTPException(status_code=400, detail="decision must be approve, reject, or modify")

    from datetime import datetime
    approval.resolved_at = datetime.utcnow()
    approval.resolved_by = user.id
    db.commit()

    resume_run(run.id)
    return {"ok": True}
