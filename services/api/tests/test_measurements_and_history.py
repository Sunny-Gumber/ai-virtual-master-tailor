"""End-to-end tests for separated measurement categories, custom fields, history diffs, and .vit XML."""

from fastapi.testclient import TestClient

from tests.conftest import register_and_get_headers


def test_multiple_records_separated_ease_history_and_unit_views(client: TestClient):
    headers, _ = register_and_get_headers(
        client, email="kavya@atelier.example", full_name="Kavya Master"
    )

    # 1. Create reusable custom measurement field
    cf = client.post(
        "/api/v1/custom-fields",
        headers=headers,
        json={
            "label": "Apex to Apex Distance",
            "category": "body",
            "guidance": "Horizontal distance between bust points for princess-cut blouse.",
            "default_unit": "in",
        },
    )
    assert cf.status_code == 201
    assert cf.json()["field_key"] == "apex_to_apex_distance"

    # 2. Create customer profile
    cust = client.post(
        "/api/v1/customers",
        headers=headers,
        json={
            "full_name": "Ananya Joshi",
            "phone": "+91-9876543210",
            "gender_preference": "indian_womens",
            "age_group": "adult",
            "fitting_preference": "comfort",
            "fitting_notes": "Prefers slightly looser armhole on summer cotton kurtis.",
        },
    )
    assert cust.status_code == 201
    cid = cust.json()["id"]

    # 3. Create first measurement record in INCHES with separated body, garment, wearing_ease, design_ease
    rec1 = client.post(
        f"/api/v1/customers/{cid}/measurements",
        headers=headers,
        json={
            "record_label": "Cotton Straight Kurti",
            "garment_context": "straight_kurti",
            "unit": "in",
            "weight_kg": 62.5,
            "body_measurements": {
                "height": 64.0,
                "bust": 36.0,
                "upper_bust": 35.0,
                "under_bust": 31.0,
                "waist": 30.0,
                "hip": 39.0,
                "shoulder_width": 14.5,
                "armhole": 16.5,
                "upper_arm": 12.0,
                "wrist": 6.5,
            },
            "garment_measurements": {
                "front_neck_depth": 6.5,
                "back_neck_depth": 5.0,
                "sleeve_length": 16.0,
                "kurti_length": 42.0,
            },
            "wearing_ease": {
                "bust_wearing_ease": 2.5,
                "waist_wearing_ease": 2.0,
                "hip_wearing_ease": 2.5,
            },
            "design_ease": {
                "hip_design_ease": 0.0,
            },
            "custom_measurements": [
                {
                    "field_key": "apex_to_apex_distance",
                    "label": "Apex to Apex Distance",
                    "category": "body",
                    "value": 7.5,
                    "unit": "in",
                }
            ],
            "fitting_notes": "Side slits starting 21 inches from shoulder.",
        },
    )
    assert rec1.status_code == 201, rec1.text
    r1_data = rec1.json()
    r1_id = r1_data["id"]
    assert r1_data["body_measurements"]["bust"] == 36.0
    assert r1_data["body_measurements_mm"]["bust"] == 914.4
    assert r1_data["garment_measurements"]["kurti_length"] == 42.0
    assert r1_data["wearing_ease"]["bust_wearing_ease"] == 2.5
    assert r1_data["design_ease"]["hip_design_ease"] == 0.0
    assert r1_data["validation_warnings"] == []

    # 4. Read the exact same record converted live to CENTIMETRES
    r1_cm = client.get(
        f"/api/v1/customers/{cid}/measurements/{r1_id}?unit=cm",
        headers=headers,
    )
    assert r1_cm.status_code == 200
    assert r1_cm.json()["display_unit"] == "cm"
    assert r1_cm.json()["body_measurements"]["bust"] == 91.44
    assert r1_cm.json()["wearing_ease"]["bust_wearing_ease"] == 6.35

    # 5. Update record with an unusual measurement (upper_bust > bust) — MUST warn AND preserve exact value
    upd = client.patch(
        f"/api/v1/customers/{cid}/measurements/{r1_id}",
        headers=headers,
        json={
            "unit": "in",
            "body_measurements": {
                "height": 64.0,
                "bust": 36.0,
                "upper_bust": 37.5,  # triggers warning; must NOT be silently changed!
                "under_bust": 31.0,
                "waist": 31.5,  # changed from 30.0 -> 31.5
                "hip": 39.0,
                "shoulder_width": 14.5,
                "armhole": 16.5,
                "upper_arm": 12.0,
                "wrist": 6.5,
            },
            "change_reason": "Post-festival re-measurement",
        },
    )
    assert upd.status_code == 200
    upd_data = upd.json()
    assert upd_data["body_measurements"]["upper_bust"] == 37.5
    assert upd_data["body_measurements"]["waist"] == 31.5
    assert upd_data["current_version"] == 2
    assert any(w["code"] == "UPPER_BUST_GT_BUST" for w in upd_data["validation_warnings"])

    # 6. Verify immutable measurement history preserves v1 & v2 with field diff
    hist = client.get(
        f"/api/v1/customers/{cid}/measurements/{r1_id}/history",
        headers=headers,
    )
    assert hist.status_code == 200
    entries = hist.json()
    assert len(entries) == 2
    assert entries[0]["version_number"] == 2
    assert entries[0]["change_reason"] == "Post-festival re-measurement"
    diff_fields = {d["field"] for d in entries[0]["diff_json"]}
    assert {"waist", "upper_bust"}.issubset(diff_fields)
    assert entries[1]["version_number"] == 1
    assert entries[1]["snapshot_json"]["body_measurements_mm"]["waist"] == 762.0

    # 7. Create a SECOND measurement record for the same customer (in centimetres)
    rec2 = client.post(
        f"/api/v1/customers/{cid}/measurements",
        headers=headers,
        json={
            "record_label": "Festive Saree Blouse",
            "garment_context": "saree_blouse",
            "unit": "cm",
            "body_measurements": {"bust": 91.5, "under_bust": 78.5, "waist": 79.0},
            "garment_measurements": {"shirt_length": 36.0, "back_neck_depth": 22.0},
            "wearing_ease": {"bust_wearing_ease": 1.5},
            "design_ease": {},
            "is_current": False,
        },
    )
    assert rec2.status_code == 201
    all_recs = client.get(f"/api/v1/customers/{cid}/measurements", headers=headers)
    assert all_recs.status_code == 200
    assert len(all_recs.json()) == 2

    # 8. Export Seamly2D .vit XML and re-import round-trip
    vit_resp = client.get(
        f"/api/v1/customers/{cid}/measurements/{r1_id}/export.vit?unit=cm",
        headers=headers,
    )
    assert vit_resp.status_code == 200
    assert "<vit>" in vit_resp.text
    assert 'name="bust_circ"' in vit_resp.text

    imp_resp = client.post(
        f"/api/v1/customers/{cid}/measurements/import-vit?record_label=Imported+Backup",
        headers={**headers, "Content-Type": "application/xml"},
        content=vit_resp.text,
    )
    assert imp_resp.status_code == 201, imp_resp.text
    assert imp_resp.json()["body_measurements"]["bust"] == 91.44
