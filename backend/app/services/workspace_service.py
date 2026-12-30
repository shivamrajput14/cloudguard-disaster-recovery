from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.models import Workspace


def get_or_create_default_workspace(db: Session) -> Workspace:

    statement = select(Workspace).where(
        Workspace.name == settings.default_workspace_name
    )

    workspace = db.scalar(statement)

    if workspace is not None:
        return workspace

    workspace = Workspace(
        name=settings.default_workspace_name,
        description="Default local CloudGuard workspace",
        is_active=True,
    )

    db.add(workspace)

    try:
        db.commit()
        db.refresh(workspace)

    except IntegrityError:
        db.rollback()

        workspace = db.scalar(statement)

        if workspace is None:
            raise

    return workspace
