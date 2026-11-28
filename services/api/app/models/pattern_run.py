# SPDX-License-Identifier: AGPL-3.0-or-later
"""Persisted pattern run snapshot linked immutably to measurements and formula versions."""

from typing import Any
from uuid import UUID

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampUUIDMixin


class PatternRun(TimestampUUIDMixin, Base):
    __tablename__ = "pattern_runs"
    __table_args__ = (
        Index("ix_pattern_runs_owner_created", "owner_user_id", "created_at"),
        Index("ix_pattern_runs_customer", "owner_user_id", "customer_id"),
    )

    owner_user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    customer_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("customers.id", ondelete="SET NULL"), nullable=True
    )
    measurement_record_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("measurement_records.id", ondelete="SET NULL"),
        nullable=True,
    )
    garment_code: Mapped[str] = mapped_column(String(64), nullable=False)
    garment_name: Mapped[str] = mapped_column(String(120), nullable=False)
    formula_version: Mapped[str] = mapped_column(String(32), nullable=False)
    verification_status: Mapped[str] = mapped_column(
        String(32), default="math_verified", nullable=False
    )
    unit_display: Mapped[str] = mapped_column(String(4), default="in", nullable=False)
    measurements_snapshot_mm: Mapped[dict[str, float]] = mapped_column(
        JSONB, default=dict, nullable=False
    )
    design_options_json: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    fabric_config_json: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    qc_report_json: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    summary_json: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
