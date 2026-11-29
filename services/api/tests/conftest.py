"""Pytest fixtures backed by real PostgreSQL 16 test database."""

import os
from collections.abc import Generator

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from alembic import command

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://tailor:tailor_dev_pass@localhost:5432/master_tailor_test",
)

os.environ["DATABASE_URL"] = TEST_DATABASE_URL

from app.core.database import get_db  # noqa: E402
from app.core.rate_limit import auth_rate_limiter  # noqa: E402
from app.main import app  # noqa: E402


def get_alembic_config() -> Config:
    alembic_ini = os.path.join(os.path.dirname(__file__), "..", "alembic.ini")
    cfg = Config(alembic_ini)
    cfg.set_main_option("sqlalchemy.url", TEST_DATABASE_URL)
    return cfg


@pytest.fixture(scope="session")
def pg_engine():
    cfg = get_alembic_config()
    command.upgrade(cfg, "head")
    eng = create_engine(TEST_DATABASE_URL, pool_pre_ping=True, future=True)
    yield eng
    eng.dispose()


@pytest.fixture()
def db_session(pg_engine) -> Generator[Session, None, None]:
    auth_rate_limiter.reset()
    TestingSessionLocal = sessionmaker(
        bind=pg_engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
        class_=Session,
    )
    session = TestingSessionLocal()
    try:
        # Clean all application tables before each test for full isolation
        session.execute(
            text(
                "TRUNCATE TABLE assistant_messages, user_ai_settings, lesson_progress, "
                "pattern_runs, audit_logs, measurement_history, measurement_records, "
                "custom_field_definitions, customers, users RESTART IDENTITY CASCADE"
            )
        )
        session.commit()
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def register_and_get_headers(
    client: TestClient,
    *,
    email: str,
    password: str = "TailorPass123",
    full_name: str = "Meera Devi",
    role: str = "tailor",
) -> tuple[dict[str, str], dict]:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
            "role": role,
            "skill_level": "complete_beginner",
            "preferred_unit": "in",
            "preferred_language": "en",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return {"Authorization": f"Bearer {data['access_token']}"}, data
