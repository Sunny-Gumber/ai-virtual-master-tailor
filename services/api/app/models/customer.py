"""Customer profile model scoped strictly to an owning user account."""

from typing import Any
from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampUUIDMixin


class Customer(TimestampUUIDMixin, Base):
    __tablename__ = "customers"
    __table_args__ = (
        Index("ix_customers_owner_active", "owner_user_id", "is_archived"),
        Index("ix_customers_owner_name", "owner_user_id", "full_name"),
    )

    owner_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(32), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    gender_preference: Mapped[str] = mapped_column(
        String(32), default="indian_womens", nullable=False
    )
    age_group: Mapped[str] = mapped_column(String(32), default="adult", nullable=False)
    fitting_preference: Mapped[str] = mapped_column(String(32), default="regular", nullable=False)
    fitting_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    extension_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    owner = relationship("User", back_populates="customers")
    measurement_records = relationship(
        "MeasurementRecord",
        back_populates="customer",
        cascade="all, delete-orphan",
        order_by="desc(MeasurementRecord.created_at)",
    )
    measurement_history = relationship(
        "MeasurementHistory",
        back_populates="customer",
        cascade="all, delete-orphan",
        order_by="desc(MeasurementHistory.recorded_at)",
    )
