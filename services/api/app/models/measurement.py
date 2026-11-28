"""Extensible measurement models separating body, garment, wearing ease, and design ease."""

from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampUUIDMixin, utc_now


class MeasurementRecord(TimestampUUIDMixin, Base):
    """Stores a named set of customer measurements in canonical millimetres (mm).

    Explicitly separates:
      1. body_measurements_mm   — raw body measurements taken snugly on the person
      2. garment_measurements_mm — desired finished garment lengths and neckline depths
      3. wearing_ease_mm        — breathing and movement comfort allowance
      4. design_ease_mm         — style/silhouette fullness (flare, pleats, gathers)
      5. custom_measurements    — tailor-defined extra measurements with category tags

    Raw measurements are NEVER silently modified; inconsistencies are recorded in
    validation_warnings for the tailor to review.
    """

    __tablename__ = "measurement_records"
    __table_args__ = (
        Index("ix_measurement_records_customer_current", "customer_id", "is_current"),
        Index("ix_measurement_records_owner_customer", "owner_user_id", "customer_id"),
    )

    owner_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    customer_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False
    )

    record_label: Mapped[str] = mapped_column(
        String(120), default="Standard Measurements", nullable=False
    )
    garment_context: Mapped[str | None] = mapped_column(String(64), nullable=True)
    unit_entered: Mapped[str] = mapped_column(String(4), default="in", nullable=False)
    weight_kg: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Four strictly separated measurement buckets (all length values stored in mm)
    body_measurements_mm: Mapped[dict[str, float]] = mapped_column(
        JSONB, default=dict, nullable=False
    )
    garment_measurements_mm: Mapped[dict[str, float]] = mapped_column(
        JSONB, default=dict, nullable=False
    )
    wearing_ease_mm: Mapped[dict[str, float]] = mapped_column(JSONB, default=dict, nullable=False)
    design_ease_mm: Mapped[dict[str, float]] = mapped_column(JSONB, default=dict, nullable=False)

    # Custom fields: list of {field_key, label, category, value_mm, unit_entered, notes}
    custom_measurements: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, default=list, nullable=False
    )

    # Non-destructive validation warnings computed on save
    validation_warnings: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, default=list, nullable=False
    )

    fitting_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_current: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    current_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    schema_version: Mapped[str] = mapped_column(String(16), default="1.0", nullable=False)

    # Extensible hook for future garment families & pattern versions (Phase 3+)
    extension_metadata: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

    customer = relationship("Customer", back_populates="measurement_records")
    history_entries = relationship(
        "MeasurementHistory",
        back_populates="measurement_record",
        cascade="all, delete-orphan",
        order_by="desc(MeasurementHistory.version_number)",
    )


class MeasurementHistory(Base):
    """Immutable audit snapshot created on every measurement creation or update."""

    __tablename__ = "measurement_history"
    __table_args__ = (
        Index("ix_measurement_history_customer_recorded", "customer_id", "recorded_at"),
        Index("ix_measurement_history_record_version", "measurement_record_id", "version_number"),
    )

    id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    owner_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    customer_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("customers.id", ondelete="CASCADE"), nullable=False
    )
    measurement_record_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("measurement_records.id", ondelete="CASCADE"),
        nullable=False,
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    change_type: Mapped[str] = mapped_column(String(32), nullable=False)  # created | updated
    change_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    changed_by_user_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    snapshot_json: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    diff_json: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    customer = relationship("Customer", back_populates="measurement_history")
    measurement_record = relationship("MeasurementRecord", back_populates="history_entries")


class CustomFieldDefinition(TimestampUUIDMixin, Base):
    """Reusable custom measurement field definitions created by a tailor."""

    __tablename__ = "custom_field_definitions"
    __table_args__ = (
        UniqueConstraint("owner_user_id", "field_key", name="uq_custom_field_owner_key"),
    )

    owner_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    field_key: Mapped[str] = mapped_column(String(64), nullable=False)
    label: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(
        String(32), default="body", nullable=False
    )  # body | garment | wearing_ease | design_ease
    guidance: Mapped[str | None] = mapped_column(Text, nullable=True)
    default_unit: Mapped[str] = mapped_column(String(4), default="in", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    owner = relationship("User", back_populates="custom_field_definitions")
