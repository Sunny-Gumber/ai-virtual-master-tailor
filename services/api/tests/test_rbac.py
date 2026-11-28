"""Role-Based Access Control (RBAC) authorization tests."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import UserRole, create_access_token, hash_password
from app.models.user import User
from tests.conftest import register_and_get_headers


def test_boutique_staff_permissions_enforced(client: TestClient):
    staff_headers, _ = register_and_get_headers(
        client,
        email="staff@boutique.example",
        full_name="Priya Staff",
        role="boutique_staff",
    )

    # Staff can create and read customers
    cust = client.post(
        "/api/v1/customers",
        headers=staff_headers,
        json={"full_name": "Kavita Verma"},
    )
    assert cust.status_code == 201
    cust_id = cust.json()["id"]

    # Staff CANNOT delete customers
    del_resp = client.delete(f"/api/v1/customers/{cust_id}", headers=staff_headers)
    assert del_resp.status_code == 403

    # Staff CANNOT define new custom measurement fields
    cf_resp = client.post(
        "/api/v1/custom-fields",
        headers=staff_headers,
        json={"label": "Dupatta Width", "category": "garment"},
    )
    assert cf_resp.status_code == 403

    # Staff CANNOT read global audit logs
    global_logs = client.get("/api/v1/audit-logs/all", headers=staff_headers)
    assert global_logs.status_code == 403


def test_tailor_vs_admin_audit_permissions(client: TestClient, db_session: Session):
    tailor_headers, _ = register_and_get_headers(
        client,
        email="tailor@studio.example",
        full_name="Asha Tailor",
        role="tailor",
    )

    # Tailor can read own audit logs but NOT global audit logs
    assert client.get("/api/v1/audit-logs/me", headers=tailor_headers).status_code == 200
    assert client.get("/api/v1/audit-logs/all", headers=tailor_headers).status_code == 403

    # Create an admin user directly in DB (public register never allows self-promoting to admin)
    admin = User(
        email="admin@studio.example",
        password_hash=hash_password("AdminPass123"),
        full_name="Master Admin",
        role=UserRole.ADMIN.value,
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    admin_headers = {
        "Authorization": f"Bearer {create_access_token(admin.id, admin.role, admin.email)}"
    }
    all_logs = client.get("/api/v1/audit-logs/all", headers=admin_headers)
    assert all_logs.status_code == 200
    assert len(all_logs.json()) >= 1


def test_public_registration_cannot_self_assign_admin_role(client: TestClient):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "attacker@example.com",
            "password": "AttackPass123",
            "full_name": "Attempted Admin",
            "role": "admin",
        },
    )
    assert resp.status_code == 422
