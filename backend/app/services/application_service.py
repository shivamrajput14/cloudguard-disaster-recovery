from datetime import timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.app.core.path_security import (
    validate_source_path,
    validate_log_path,
    PathValidationError,
)
from backend.app.models import (
    Application,
    BackupPolicy,
    MonitoringPolicy,
)
from backend.app.models.common import utc_now
from backend.app.schemas.application import ApplicationCreate
from backend.app.repositories.application_repository import (
    get_application_by_name,
    get_application_by_id,
    list_applications,
)
from backend.app.services.workspace_service import (
    get_or_create_default_workspace,
)


class DuplicateApplicationError(ValueError):
    pass


class ApplicationNotFoundError(ValueError):
    pass


class WorkspaceInactiveError(ValueError):
    pass


def get_active_workspace(db: Session):

    workspace = get_or_create_default_workspace(db)

    if not workspace.is_active:
        raise WorkspaceInactiveError("Workspace is inactive")

    return workspace


def register_application(
    db: Session,
    payload: ApplicationCreate,
) -> Application:

    workspace = get_active_workspace(db)

    source_path = validate_source_path(payload.source_path)

    log_path = None

    if payload.log_path is not None:
        log_path = validate_log_path(payload.log_path)

    if payload.monitoring_policy.monitoring_enabled and log_path is None:
        raise PathValidationError(
            "Log path is required when monitoring is enabled"
        )

    existing = get_application_by_name(
        db,
        workspace.id,
        payload.name,
    )

    if existing is not None:
        raise DuplicateApplicationError(
            "Application name already exists in this workspace"
        )

    application = Application(
        workspace_id=workspace.id,
        name=payload.name,
        description=payload.description,
        application_type=payload.application_type,
        source_path=str(source_path),
        log_path=str(log_path) if log_path else None,
        environment=payload.environment,
        storage_provider=payload.storage_provider,
        health_status="unknown",
        protection_status="unprotected",
        is_active=True,
    )

    backup_config = payload.backup_policy

    next_backup_at = None

    if backup_config.scheduled_backup_enabled:
        next_backup_at = utc_now() + timedelta(
            minutes=backup_config.interval_minutes
        )

    application.backup_policy = BackupPolicy(
        **backup_config.model_dump(),
        verify_checksum=True,
        verify_archive=True,
        next_backup_at=next_backup_at,
    )

    application.monitoring_policy = MonitoringPolicy(
        **payload.monitoring_policy.model_dump()
    )

    db.add(application)

    try:
        db.commit()
        db.refresh(application)

    except IntegrityError:
        db.rollback()

        if get_application_by_name(
            db, workspace.id, payload.name
        ) is not None:
            raise DuplicateApplicationError(
                "Application name already exists"
            )

        raise

    return application


def get_registered_applications(
    db: Session,
    include_inactive: bool = False,
):

    workspace = get_active_workspace(db)

    return list_applications(
        db,
        workspace.id,
        include_inactive,
    )


def get_registered_application(
    db: Session,
    application_id: str,
):

    workspace = get_active_workspace(db)

    application = get_application_by_id(
        db,
        workspace.id,
        application_id,
    )

    if application is None:
        raise ApplicationNotFoundError(
            "Application not found"
        )

    return application


def disable_application(
    db: Session,
    application_id: str,
):

    application = get_registered_application(
        db,
        application_id,
    )

    application.is_active = False
    application.backup_policy.scheduled_backup_enabled = False
    application.backup_policy.emergency_backup_enabled = False
    application.backup_policy.next_backup_at = None
    application.monitoring_policy.monitoring_enabled = False

    db.commit()
    db.refresh(application)

    return application


def update_application(db: Session, application_id: str, payload):

    application = get_registered_application(
        db, application_id
    )

    if not application.is_active:
        raise ValueError("Inactive applications cannot be updated")

    changes = payload.model_dump(exclude_unset=True)

    backup_changes = changes.pop("backup_policy", None)
    monitoring_changes = changes.pop("monitoring_policy", None)

    for field in ("name", "source_path", "environment"):
        if field in changes and changes[field] is None:
            raise ValueError(f"{field} cannot be null")

    if "name" in changes:

        existing = get_application_by_name(
            db,
            application.workspace_id,
            changes["name"],
        )

        if existing and existing.id != application.id:
            raise DuplicateApplicationError(
                "Application name already exists"
            )

    source_path = changes.get(
        "source_path", application.source_path
    )

    log_path = changes.get(
        "log_path", application.log_path
    )

    source_path = str(validate_source_path(source_path))

    if log_path is not None:
        log_path = str(validate_log_path(log_path))

    monitoring_enabled = (
        monitoring_changes["monitoring_enabled"]
        if monitoring_changes is not None
        else application.monitoring_policy.monitoring_enabled
    )

    if monitoring_enabled and not log_path:
        raise PathValidationError(
            "Log path is required when monitoring is enabled"
        )

    source_changed = source_path != application.source_path
    log_changed = log_path != application.log_path

    changes["source_path"] = source_path
    changes["log_path"] = log_path

    for field, value in changes.items():
        setattr(application, field, value)

    if source_changed:
        application.protection_status = "unprotected"
        application.backup_policy.last_backup_at = None

    if source_changed or log_changed:
        application.health_status = "unknown"

    if backup_changes is not None:

        policy = application.backup_policy

        schedule_changed = (
            policy.interval_minutes != backup_changes["interval_minutes"]
            or policy.scheduled_backup_enabled
            != backup_changes["scheduled_backup_enabled"]
        )

        for field, value in backup_changes.items():
            setattr(policy, field, value)

        if not policy.scheduled_backup_enabled:
            policy.next_backup_at = None

        elif schedule_changed:
            policy.next_backup_at = utc_now() + timedelta(
                minutes=policy.interval_minutes
            )

    if monitoring_changes is not None:

        for field, value in monitoring_changes.items():
            setattr(
                application.monitoring_policy,
                field,
                value,
            )

    application.updated_at = utc_now()

    try:
        db.commit()
        db.refresh(application)

    except IntegrityError:
        db.rollback()

        existing = get_application_by_name(
            db,
            application.workspace_id,
            changes.get("name", application.name),
        )

        if existing and existing.id != application.id:
            raise DuplicateApplicationError(
                "Application name already exists"
            )

        raise

    return application
