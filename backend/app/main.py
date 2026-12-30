from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.core.logging import configure_logging, get_logger
from backend.app.api.v1.health import router as health_router
from backend.app.api.v1.applications import router as applications_router
from backend.app.api.v1.workspaces import router as workspaces_router
from backend.app.db.database import engine


configure_logging()

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting CloudGuard")
    logger.info("Version: %s", settings.app_version)
    logger.info("Environment: %s", settings.app_env)

    yield

    engine.dispose()

    logger.info("CloudGuard shutdown completed")


app = FastAPI(
    title="CloudGuard API",
    description=(
        "Unified Multi-Application Backup, Monitoring "
        "and Disaster Recovery Platform"
    ),
    version=settings.app_version,
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)


app.include_router(
    health_router,
    prefix=settings.api_prefix,
)

app.include_router(
    applications_router,
    prefix=settings.api_prefix,
)

@app.get("/", tags=["General"])
def root():

    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "description": (
            "Automated Backup and Disaster Recovery Platform"
        ),
        "status": "running",
        "documentation": "/docs",
    }


app.include_router(workspaces_router, prefix=settings.api_prefix)
