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


class MonitoringPolicy(Base):

    __tablename__ = "monitoring_policies"

    __table_args__ = (
        CheckConstraint(
            "poll_interval_seconds > 0 AND "
            "anomaly_window_seconds > 0 AND "
            "database_error_threshold > 0 AND "
            "disk_error_threshold > 0 AND "
            "critical_error_threshold > 0 AND "
            "emergency_cooldown_seconds > 0",
            name="ck_monitoring_values_positive",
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

    monitoring_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    poll_interval_seconds: Mapped[int] = mapped_column(
        Integer,
        default=5,
        nullable=False,
    )

    anomaly_window_seconds: Mapped[int] = mapped_column(
        Integer,
        default=60,
        nullable=False,
    )

    database_error_threshold: Mapped[int] = mapped_column(
        Integer,
        default=5,
        nullable=False,
    )

    disk_error_threshold: Mapped[int] = mapped_column(
        Integer,
        default=3,
        nullable=False,
    )

    critical_error_threshold: Mapped[int] = mapped_column(
        Integer,
        default=5,
        nullable=False,
    )

    emergency_cooldown_seconds: Mapped[int] = mapped_column(
        Integer,
        default=300,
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

    application = relationship(
        "Application",
        back_populates="monitoring_policy",
    )
