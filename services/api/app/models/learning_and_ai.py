# SPDX-License-Identifier: AGPL-3.0-or-later
"""SQLAlchemy models for 14-Lesson Beginner Learning Progress and Optional AI Master Tailor."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampUUIDMixin


class LessonProgress(TimestampUUIDMixin, Base):
    __tablename__ = "lesson_progress"
    __table_args__ = (
        UniqueConstraint("user_id", "lesson_number", name="uq_lesson_progress_user_lesson"),
        Index("ix_lesson_progress_user", "user_id"),
    )

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    lesson_number: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="in_progress", nullable=False)
    completed_drills: Mapped[list[int]] = mapped_column(JSONB, default=list, nullable=False)
    quiz_score_pct: Mapped[int | None] = mapped_column(Integer, nullable=True)
    quiz_passed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class UserAISettings(TimestampUUIDMixin, Base):
    __tablename__ = "user_ai_settings"
    __table_args__ = (UniqueConstraint("user_id", name="uq_user_ai_settings_user"),)

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    provider: Mapped[str] = mapped_column(String(32), default="offline", nullable=False)
    base_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    model_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    # Optional user-supplied key for external OpenAI-compatible provider; never echoed in API responses
    api_key_secret: Mapped[str | None] = mapped_column(Text, nullable=True)


class AssistantMessage(TimestampUUIDMixin, Base):
    __tablename__ = "assistant_messages"
    __table_args__ = (Index("ix_assistant_messages_user_created", "user_id", "created_at"),)

    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    pattern_run_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("pattern_runs.id", ondelete="SET NULL"), nullable=True
    )
    role: Mapped[str] = mapped_column(String(16), nullable=False)  # "user" | "assistant"
    content: Mapped[str] = mapped_column(Text, nullable=False)
    provider_used: Mapped[str] = mapped_column(String(32), default="offline", nullable=False)
    model_used: Mapped[str | None] = mapped_column(String(120), nullable=True)
    verified_facts_json: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
