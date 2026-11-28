"""Strict cross-account and cross-customer data isolation tests."""

from fastapi.testclient import TestClient

from tests.conftest import register_and_get_headers


def test_cross_account_customer_and_measurement_isolation(client: TestClient):
    headers_a, _ = register_and_get_headers(
        client, email="tailor_a@example.com", full_name="Tailor A"
    )
    headers_b, _ = register_and_get_headers(
        client, email="tailor_b@example.com", full_name="Tailor B"
    )

    # Tailor A creates a customer and a measurement record
    cust_a = client.post(
        "/api/v1/customers",
        headers=headers_a,
        json={"full_name": "Private Customer A", "phone": "9999900001"},
    )
    assert cust_a.status_code == 201
    cust_a_id = cust_a.json()["id"]

    meas_a = client.post(
        f"/api/v1/customers/{cust_a_id}/measurements",
        headers=headers_a,
        json={
            "record_label": "Secret Fitting",
            "unit": "in",
            "body_measurements": {"bust": 34.0, "waist": 28.0},
        },
    )
    assert meas_a.status_code == 201
    meas_a_id = meas_a.json()["id"]

    # Tailor B must see 0 customers
    list_b = client.get("/api/v1/customers", headers=headers_b)
    assert list_b.status_code == 200
    assert list_b.json() == []

    # Every direct access attempt by Tailor B to Tailor A's resources MUST return 404
    assert client.get(f"/api/v1/customers/{cust_a_id}", headers=headers_b).status_code == 404
    assert (
        client.patch(
            f"/api/v1/customers/{cust_a_id}",
            headers=headers_b,
            json={"full_name": "Hijacked"},
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/customers/{cust_a_id}", headers=headers_b).status_code == 404
    assert (
        client.get(f"/api/v1/customers/{cust_a_id}/measurements", headers=headers_b).status_code
        == 404
    )
    assert (
        client.post(
            f"/api/v1/customers/{cust_a_id}/measurements",
            headers=headers_b,
            json={"unit": "in", "body_measurements": {"bust": 40.0}},
        ).status_code
        == 404
    )
    assert (
        client.get(
            f"/api/v1/customers/{cust_a_id}/measurements/{meas_a_id}", headers=headers_b
        ).status_code
        == 404
    )
    assert (
        client.patch(
            f"/api/v1/customers/{cust_a_id}/measurements/{meas_a_id}",
            headers=headers_b,
            json={"unit": "in", "body_measurements": {"bust": 50.0}},
        ).status_code
        == 404
    )
    assert (
        client.get(
            f"/api/v1/customers/{cust_a_id}/measurements/{meas_a_id}/history",
            headers=headers_b,
        ).status_code
        == 404
    )
    assert (
        client.get(
            f"/api/v1/customers/{cust_a_id}/measurements/{meas_a_id}/export.vit",
            headers=headers_b,
        ).status_code
        == 404
    )


def test_cross_customer_record_isolation_within_same_account(client: TestClient):
    headers, _ = register_and_get_headers(
        client, email="same_tailor@example.com", full_name="Ritu Boutique"
    )
    c1 = client.post("/api/v1/customers", headers=headers, json={"full_name": "Customer One"}).json()
    c2 = client.post("/api/v1/customers", headers=headers, json={"full_name": "Customer Two"}).json()

    m1 = client.post(
        f"/api/v1/customers/{c1['id']}/measurements",
        headers=headers,
        json={"unit": "in", "body_measurements": {"bust": 34.0}},
    ).json()

    # Accessing Customer One's measurement record through Customer Two's URL MUST fail with 404
    cross_get = client.get(
        f"/api/v1/customers/{c2['id']}/measurements/{m1['id']}",
        headers=headers,
    )
    assert cross_get.status_code == 404

    cross_patch = client.patch(
        f"/api/v1/customers/{c2['id']}/measurements/{m1['id']}",
        headers=headers,
        json={"unit": "in", "body_measurements": {"bust": 42.0}},
    )
    assert cross_patch.status_code == 404

    # Customer Two's measurement list remains completely empty
    c2_list = client.get(f"/api/v1/customers/{c2['id']}/measurements", headers=headers)
    assert c2_list.status_code == 200
    assert c2_list.json() == []
