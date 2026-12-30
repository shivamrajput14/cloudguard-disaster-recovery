from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.models import Workspace
from backend.app.schemas.workspace import WorkspaceResponse


router = APIRouter(
    prefix="/workspaces",
    tags=["Workspaces"],
)


@router.get("", response_model=list[WorkspaceResponse])
def list_workspaces(db: Session = Depends(get_db)):

    statement = select(Workspace).where(
        Workspace.is_active.is_(True)
    )

    return list(db.scalars(statement).all())
