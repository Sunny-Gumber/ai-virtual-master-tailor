"""Database migration round-trip tests against real PostgreSQL 16."""

from sqlalchemy import inspect

from alembic import command
from tests.conftest import get_alembic_config


def test_alembic_upgrade_downgrade_roundtrip(pg_engine):
    """Verify migrations upgrade cleanly, downgrade cleanly to base, and re-upgrade."""
    cfg = get_alembic_config()

    expected_tables = {
        "users",
        "customers",
        "measurement_records",
        "measurement_history",
        "custom_field_definitions",
        "audit_logs",
        "pattern_runs",
        "lesson_progress",
        "user_ai_settings",
        "assistant_messages",
    }

    # Ensure upgraded state has all expected tables & separated measurement columns
    command.upgrade(cfg, "head")
    inspector = inspect(pg_engine)
    tables = set(inspector.get_table_names())
    assert expected_tables.issubset(tables)

    mr_cols = {col["name"] for col in inspector.get_columns("measurement_records")}
    assert {
        "body_measurements_mm",
        "garment_measurements_mm",
        "wearing_ease_mm",
        "design_ease_mm",
        "custom_measurements",
        "validation_warnings",
        "extension_metadata",
    }.issubset(mr_cols)

    # Downgrade all the way to base and verify clean removal
    command.downgrade(cfg, "base")
    inspector_after_down = inspect(pg_engine)
    remaining = set(inspector_after_down.get_table_names()) - {"alembic_version"}
    assert remaining.isdisjoint(expected_tables)

    # Re-upgrade to head so subsequent tests have a clean schema
    command.upgrade(cfg, "head")
    inspector_after_reup = inspect(pg_engine)
    assert expected_tables.issubset(set(inspector_after_reup.get_table_names()))
