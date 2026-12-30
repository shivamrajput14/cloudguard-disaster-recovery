from datetime import datetime

from sqlalchemy import (
    String,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base
from backend.app.models.common import generate_uuid, utc_now


class Application(Base):

    __tablename__ = "applications"

    __table_args__ = (
        UniqueConstraint(
            "workspace_id",
            "name",
            name="uq_workspace_application_name",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_uuid,
    )

    workspace_id: Mapped[str] = mapped_column(
        ForeignKey("workspaces.id"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    application_type: Mapped[str] = mapped_column(
        String(50),
        default="local",
        nullable=False,
    )

    source_path: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )

    log_path: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )

    environment: Mapped[str] = mapped_column(
        String(50),
        default="development",
        nullable=False,
    )

    storage_provider: Mapped[str] = mapped_column(
        String(50),
        default="local",
        nullable=False,
    )

    health_status: Mapped[str] = mapped_column(
        String(50),
        default="unknown",
        nullable=False,
    )

    protection_status: Mapped[str] = mapped_column(
        String(50),
        default="unprotected",
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False,
    )

    workspace = relationship(
        "Workspace",
        back_populates="applications",
    )

    backup_policy = relationship(
        "BackupPolicy",
        back_populates="application",
        uselist=False,
    )

    monitoring_policy = relationship(
        "MonitoringPolicy",
        back_populates="application",
        uselist=False,
    )
