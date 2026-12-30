from datetime import datetime

from sqlalchemy import (
    String,
    Boolean,
    Integer,
    DateTime,
    ForeignKey,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base
from backend.app.models.common import generate_uuid, utc_now


class BackupPolicy(Base):

    __tablename__ = "backup_policies"

    __table_args__ = (
        CheckConstraint(
            "interval_minutes > 0",
            name="ck_backup_interval_positive",
        ),
        CheckConstraint(
            "retention_days > 0",
            name="ck_backup_retention_positive",
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_uuid,
    )

    application_id: Mapped[str] = mapped_column(
        ForeignKey("applications.id"),
        unique=True,
        nullable=False,
    )

    scheduled_backup_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    interval_minutes: Mapped[int] = mapped_column(
        Integer,
        default=360,
        nullable=False,
    )

    retention_days: Mapped[int] = mapped_column(
        Integer,
        default=30,
        nullable=False,
    )

    verify_checksum: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    verify_archive: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    emergency_backup_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    last_backup_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    next_backup_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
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

    application = relationship(
        "Application",
        back_populates="backup_policy",
    )
