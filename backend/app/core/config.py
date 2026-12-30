from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    # Application
    app_name: str = "CloudGuard"
    app_version: str = "0.1.0"
    app_env: str = "development"
    debug: bool = False

    # API
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    api_prefix: str = "/api/v1"

    # Database
    database_url: str = "sqlite:///./database/cloudguard.db"

    # Workspace
    default_workspace_name: str = "Local Workspace"

    # Storage
    storage_provider: str = "local"
    backup_root: Path = Path("./backups")
    recovery_root: Path = Path("./recovery-tests")

    # Security
    allowed_source_root: Path = Path("./sample-apps")

    # Backup policies
    backup_interval_minutes: int = 360
    backup_retention_days: int = 30

    # Monitoring
    monitoring_interval_seconds: int = 5
    anomaly_window_seconds: int = 60
    emergency_cooldown_seconds: int = 300

    # Worker
    worker_poll_interval_seconds: int = 5
    max_backup_retries: int = 3

    # AWS
    aws_region: str = "us-east-1"
    aws_s3_bucket: str = ""
    aws_sns_topic_arn: str = ""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
