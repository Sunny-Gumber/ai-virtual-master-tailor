# SPDX-License-Identifier: AGPL-3.0-or-later
"""Phase 4: lesson_progress, user_ai_settings, and assistant_messages tables.

Revision ID: 0003_phase4_learning_and_ai
Revises: 0002_phase3_pattern_runs
Create Date: 2026-11-28
"""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0003_phase4_learning_and_ai"
down_revision = "0002_phase3_pattern_runs"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "lesson_progress",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("lesson_number", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False, server_default="in_progress"),
        sa.Column(
            "completed_drills",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column("quiz_score_pct", sa.Integer(), nullable=True),
        sa.Column("quiz_passed", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("user_id", "lesson_number", name="uq_lesson_progress_user_lesson"),
    )
    op.create_index("ix_lesson_progress_user", "lesson_progress", ["user_id"])

    op.create_table(
        "user_ai_settings",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("provider", sa.String(length=32), nullable=False, server_default="offline"),
        sa.Column("base_url", sa.String(length=255), nullable=True),
        sa.Column("model_name", sa.String(length=120), nullable=True),
        sa.Column("api_key_secret", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("user_id", name="uq_user_ai_settings_user"),
    )

    op.create_table(
        "assistant_messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "pattern_run_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("pattern_runs.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("provider_used", sa.String(length=32), nullable=False, server_default="offline"),
        sa.Column("model_used", sa.String(length=120), nullable=True),
        sa.Column(
            "verified_facts_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index(
        "ix_assistant_messages_user_created", "assistant_messages", ["user_id", "created_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_assistant_messages_user_created", table_name="assistant_messages")
    op.drop_table("assistant_messages")
    op.drop_table("user_ai_settings")
    op.drop_index("ix_lesson_progress_user", table_name="lesson_progress")
    op.drop_table("lesson_progress")
