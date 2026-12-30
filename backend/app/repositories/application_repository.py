from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.models import Application


def application_query():

    return select(Application).options(
        selectinload(Application.backup_policy),
        selectinload(Application.monitoring_policy),
    )


def get_application_by_name(
    db: Session,
    workspace_id: str,
    name: str,
):

    statement = application_query().where(
        Application.workspace_id == workspace_id,
        Application.name == name,
    )

    return db.scalar(statement)


def get_application_by_id(
    db: Session,
    workspace_id: str,
    application_id: str,
):

    statement = application_query().where(
        Application.workspace_id == workspace_id,
        Application.id == application_id,
    )

    return db.scalar(statement)


def list_applications(
    db: Session,
    workspace_id: str,
    include_inactive: bool = False,
):

    statement = application_query().where(
        Application.workspace_id == workspace_id
    )

    if not include_inactive:
        statement = statement.where(
            Application.is_active.is_(True)
        )

    statement = statement.order_by(
        Application.created_at.desc()
    )

    return list(db.scalars(statement).all())
