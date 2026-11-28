"""Phase 3 pattern_runs table for immutable drafted pattern snapshots.

Revision ID: 0002_phase3_pattern_runs
Revises: 0001_phase2_core
Create Date: 2026-11-28
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0002_phase3_pattern_runs"
down_revision: str | None = "0001_phase2_core"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "pattern_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "owner_user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "customer_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("customers.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "measurement_record_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("measurement_records.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("garment_code", sa.String(length=64), nullable=False),
        sa.Column("garment_name", sa.String(length=120), nullable=False),
        sa.Column("formula_version", sa.String(length=32), nullable=False),
        sa.Column(
            "verification_status",
            sa.String(length=32),
            nullable=False,
            server_default="math_verified",
        ),
        sa.Column("unit_display", sa.String(length=4), nullable=False, server_default="in"),
        sa.Column(
            "measurements_snapshot_mm",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "design_options_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "fabric_config_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "qc_report_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column(
            "summary_json",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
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
    op.create_index("ix_pattern_runs_owner_created", "pattern_runs", ["owner_user_id", "created_at"])
    op.create_index("ix_pattern_runs_customer", "pattern_runs", ["owner_user_id", "customer_id"])


def downgrade() -> None:
    op.drop_index("ix_pattern_runs_customer", table_name="pattern_runs")
    op.drop_index("ix_pattern_runs_owner_created", table_name="pattern_runs")
    op.drop_table("pattern_runs")
