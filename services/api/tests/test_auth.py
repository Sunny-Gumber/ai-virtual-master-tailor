"""Authentication lifecycle tests: register, login, refresh, profile update, and audit logging."""

from fastapi.testclient import TestClient


def test_register_login_refresh_and_profile_update(client: TestClient):
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "Sunita.Tailor@Example.com",
            "password": "StrongPassword9",
            "full_name": "Sunita Sharma",
            "role": "tailor",
            "skill_level": "basic_stitching",
            "preferred_unit": "in",
            "preferred_language": "hinglish",
            "business_name": "Sunita Ladies Boutique",
        },
    )
    assert reg.status_code == 201, reg.text
    reg_data = reg.json()
    assert reg_data["user"]["email"] == "sunita.tailor@example.com"
    assert reg_data["user"]["role"] == "tailor"
    assert reg_data["access_token"]
    assert reg_data["refresh_token"]

    # Duplicate email rejected
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "email": "sunita.tailor@example.com",
            "password": "StrongPassword9",
            "full_name": "Duplicate",
        },
    )
    assert dup.status_code == 409

    # Login succeeds
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "sunita.tailor@example.com", "password": "StrongPassword9"},
    )
    assert login.status_code == 200
    tokens = login.json()

    # Wrong password rejected and audit-logged
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "sunita.tailor@example.com", "password": "WrongPassword1"},
    )
    assert bad_login.status_code == 401

    # Refresh works
    refreshed = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refreshed.status_code == 200
    new_access = refreshed.json()["access_token"]

    # Access token cannot be used as refresh token
    bad_refresh = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": new_access},
    )
    assert bad_refresh.status_code == 401

    # Profile read and update
    headers = {"Authorization": f"Bearer {new_access}"}
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["business_name"] == "Sunita Ladies Boutique"

    upd = client.patch(
        "/api/v1/auth/me",
        headers=headers,
        json={"preferred_unit": "cm", "skill_level": "experienced_tailor"},
    )
    assert upd.status_code == 200
    assert upd.json()["preferred_unit"] == "cm"
    assert upd.json()["skill_level"] == "experienced_tailor"

    # Verify audit trail captured register, login, login_failed, and profile update
    logs = client.get("/api/v1/audit-logs/me", headers=headers)
    assert logs.status_code == 200
    actions = {item["action"] for item in logs.json()}
    assert {"auth.register", "auth.login", "auth.login_failed", "user.profile_updated"}.issubset(
        actions
    )


def test_weak_password_and_unauthenticated_access_rejected(client: TestClient):
    weak = client.post(
        "/api/v1/auth/register",
        json={
            "email": "weak@example.com",
            "password": "onlyletters",
            "full_name": "Weak Pass",
        },
    )
    assert weak.status_code == 422

    unauth = client.get("/api/v1/customers")
    assert unauth.status_code == 401

    bad_token = client.get(
        "/api/v1/customers",
        headers={"Authorization": "Bearer not.a.real.jwt"},
    )
    assert bad_token.status_code == 401
