from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class BackupPolicyCreate(BaseModel):

    scheduled_backup_enabled: bool = True
    interval_minutes: int = Field(default=360, ge=1, le=525600)
    retention_days: int = Field(default=30, ge=1, le=3650)
    emergency_backup_enabled: bool = True


class MonitoringPolicyCreate(BaseModel):

    monitoring_enabled: bool = True
    poll_interval_seconds: int = Field(default=5, ge=1, le=3600)
    anomaly_window_seconds: int = Field(default=60, ge=10, le=86400)
    database_error_threshold: int = Field(default=5, ge=1)
    disk_error_threshold: int = Field(default=3, ge=1)
    critical_error_threshold: int = Field(default=5, ge=1)
    emergency_cooldown_seconds: int = Field(default=300, ge=1)


class ApplicationCreate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str = Field(min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=500)

    application_type: Literal["local"] = "local"

    source_path: str = Field(min_length=1, max_length=2048)
    log_path: str | None = Field(default=None, max_length=2048)

    environment: Literal[
        "development",
        "testing",
        "staging",
        "production",
    ] = "development"

    storage_provider: Literal["local"] = "local"

    backup_policy: BackupPolicyCreate = Field(
        default_factory=BackupPolicyCreate
    )

    monitoring_policy: MonitoringPolicyCreate = Field(
        default_factory=MonitoringPolicyCreate
    )


class BackupPolicyResponse(BackupPolicyCreate):

    model_config = ConfigDict(from_attributes=True)

    id: str
    verify_checksum: bool
    verify_archive: bool
    last_backup_at: datetime | None
    next_backup_at: datetime | None


class MonitoringPolicyResponse(MonitoringPolicyCreate):

    model_config = ConfigDict(from_attributes=True)

    id: str


class ApplicationResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: str
    workspace_id: str
    name: str
    description: str | None
    application_type: str
    source_path: str | None
    log_path: str | None
    environment: str
    storage_provider: str
    health_status: str
    protection_status: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    backup_policy: BackupPolicyResponse
    monitoring_policy: MonitoringPolicyResponse


class ApplicationUpdate(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    name: str | None = Field(
        default=None, min_length=1, max_length=150
    )

    description: str | None = Field(
        default=None, max_length=500
    )

    source_path: str | None = Field(
        default=None, min_length=1, max_length=2048
    )

    log_path: str | None = Field(
        default=None, max_length=2048
    )

    environment: Literal[
        "development",
        "testing",
        "staging",
        "production",
    ] | None = None

    backup_policy: BackupPolicyCreate | None = None

    monitoring_policy: MonitoringPolicyCreate | None = None
