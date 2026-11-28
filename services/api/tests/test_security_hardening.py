# SPDX-License-Identifier: AGPL-3.0-or-later
"""Security hardening tests: production secret startup guard and auth rate limiting."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import DEV_DEFAULT_JWT_SECRET, Settings
from app.core.rate_limit import SlidingWindowRateLimiter


def test_production_startup_guard_rejects_default_or_weak_jwt_secret():
    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        Settings(
            environment="production",
            jwt_secret_key=DEV_DEFAULT_JWT_SECRET,
            database_url="postgresql+psycopg://tailor:strong_prod_pw@db:5432/navic",
        ).validate_runtime_security()

    with pytest.raises(RuntimeError, match="JWT_SECRET_KEY"):
        Settings(
            environment="production",
            jwt_secret_key="too-short-secret",
            database_url="postgresql+psycopg://tailor:strong_prod_pw@db:5432/navic",
        ).validate_runtime_security()

    with pytest.raises(RuntimeError, match="database password"):
        Settings(
            environment="production",
            jwt_secret_key="a" * 48,
            database_url="postgresql+psycopg://tailor:tailor_dev_pass@db:5432/navic",
        ).validate_runtime_security()

    # Strong production secrets pass cleanly
    Settings(
        environment="production",
        jwt_secret_key="x" * 48,
        database_url="postgresql+psycopg://tailor:strong_prod_pw@db:5432/navic",
    ).validate_runtime_security()

    # Development environment permits local dev defaults
    Settings(environment="development").validate_runtime_security()


def test_sliding_window_rate_limiter_enforces_429():
    limiter = SlidingWindowRateLimiter()
    for _ in range(3):
        limiter.check("login:198.51.100.10", max_requests=3, window_seconds=60)

    from fastapi import HTTPException

    with pytest.raises(HTTPException) as exc_info:
        limiter.check("login:198.51.100.10", max_requests=3, window_seconds=60)
    assert exc_info.value.status_code == 429

    # Distinct IP address is unaffected
    limiter.check("login:198.51.100.11", max_requests=3, window_seconds=60)


def test_proxied_api_health_endpoint_responds(client: TestClient):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
