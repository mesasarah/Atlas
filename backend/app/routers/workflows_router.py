from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.auth import get_current_user
from app.planner import generate_plan

router = APIRouter(prefix="/api/workflows", tags=["workflows"])


@router.post("", response_model=schemas.WorkflowOut, status_code=201)
async def create_workflow(
    payload: schemas.WorkflowCreate,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    """Creates a workflow and immediately runs the planner to build its DAG."""
    plan = await generate_plan(payload.goal)

    graph = {
        "nodes": plan["nodes"],
        "edges": [
            {"source": dep, "target": n["key"]}
            for n in plan["nodes"]
            for dep in n["depends_on"]
        ],
    }

    workflow = models.Workflow(
        owner_id=user.id,
        goal=payload.goal,
        title=payload.title or plan.get("title", payload.goal[:60]),
        status="planned",
        graph=graph,
    )
    db.add(workflow)
    db.commit()
    db.refresh(workflow)
    return workflow


@router.get("", response_model=list[schemas.WorkflowOut])
def list_workflows(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    return db.query(models.Workflow).filter(models.Workflow.owner_id == user.id).order_by(
        models.Workflow.created_at.desc()
    ).all()


@router.get("/{workflow_id}", response_model=schemas.WorkflowOut)
def get_workflow(workflow_id: str, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    wf = db.query(models.Workflow).filter(
        models.Workflow.id == workflow_id, models.Workflow.owner_id == user.id
    ).first()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return wf
