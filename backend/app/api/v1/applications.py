from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.core.path_security import (
    PathValidationError,
    validate_source_path,
    validate_log_path,
)
from backend.app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
)
from backend.app.services.application_service import (
    register_application,
    get_registered_applications,
    get_registered_application,
    disable_application,
    DuplicateApplicationError,
    ApplicationNotFoundError,
    WorkspaceInactiveError,
)


router = APIRouter(
    prefix="/applications",
    tags=["Applications"],
)


@router.post(
    "",
    response_model=ApplicationResponse,
    status_code=201,
)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
):

    try:
        return register_application(db, payload)

    except PathValidationError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )

    except DuplicateApplicationError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )

    except WorkspaceInactiveError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )


@router.get(
    "",
    response_model=list[ApplicationResponse],
)
def applications(
    include_inactive: bool = False,
    db: Session = Depends(get_db),
):

    try:
        return get_registered_applications(
            db,
            include_inactive,
        )

    except WorkspaceInactiveError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )


@router.get(
    "/{application_id}",
    response_model=ApplicationResponse,
)
def application_details(
    application_id: str,
    db: Session = Depends(get_db),
):

    try:
        return get_registered_application(
            db,
            application_id,
        )

    except ApplicationNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except WorkspaceInactiveError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )


@router.post("/{application_id}/validate")
def validate_application(
    application_id: str,
    db: Session = Depends(get_db),
):

    application = application_details(
        application_id,
        db,
    )

    try:
        validate_source_path(application.source_path)

        if application.log_path:
            validate_log_path(application.log_path)

        return {
            "application_id": application.id,
            "status": "valid",
            "source_accessible": True,
            "log_accessible": (
                True if application.log_path else None
            ),
        }

    except PathValidationError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )


@router.delete(
    "/{application_id}",
    response_model=ApplicationResponse,
)
def remove_application(
    application_id: str,
    db: Session = Depends(get_db),
):

    try:
        return disable_application(
            db,
            application_id,
        )

    except ApplicationNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except WorkspaceInactiveError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )


from backend.app.schemas.application import ApplicationUpdate
from backend.app.services.application_service import update_application


@router.patch(
    "/{application_id}",
    response_model=ApplicationResponse,
)
def modify_application(
    application_id: str,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
):

    try:
        return update_application(
            db,
            application_id,
            payload,
        )

    except ApplicationNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        )

    except DuplicateApplicationError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )

    except WorkspaceInactiveError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        )
