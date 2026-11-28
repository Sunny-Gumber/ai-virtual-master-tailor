# SPDX-License-Identifier: AGPL-3.0-or-later
"""Comprehensive tests for Pattern Engine, Fabric/Layout Engine, 1:1 PDF Scale, and Studio API."""

import re
import zlib

import pytest
from fastapi.testclient import TestClient
from navic_fabric import FabricConfig, calculate_fabric_and_layout
from navic_patterns import DesignOptions, draft_garment, list_garments
from navic_pdf import generate_tiled_pattern_pdf

from tests.conftest import register_and_get_headers

BODY_SHAPES_MM = {
    "petite": {
        "height": 1524.0,
        "bust": 812.8,
        "upper_bust": 787.4,
        "under_bust": 685.8,
        "waist": 660.4,
        "hip": 889.0,
        "shoulder_width": 342.9,
        "upper_arm": 266.7,
        "wrist": 152.4,
        "thigh": 508.0,
        "knee": 342.9,
        "outseam": 965.2,
        "neck_round": 330.2,
        "kurti_length": 965.2,
        "shirt_length": 342.9,
        "salwar_length": 914.4,
        "lehenga_length": 990.6,
        "skirt_length": 609.6,
        "dress_length": 1016.0,
        "dupatta_length": 2286.0,
        "dupatta_width": 914.4,
        "ankle": 203.2,
        "crotch_depth": 241.3,
        "front_neck_depth": 152.4,
        "back_neck_depth": 165.1,
        "sleeve_length": 368.3,
    },
    "standard": {
        "height": 1625.6,
        "bust": 914.4,
        "upper_bust": 889.0,
        "under_bust": 787.4,
        "waist": 762.0,
        "hip": 1003.3,
        "shoulder_width": 368.3,
        "upper_arm": 304.8,
        "wrist": 165.1,
        "thigh": 571.5,
        "knee": 381.0,
        "outseam": 1016.0,
        "neck_round": 368.3,
        "kurti_length": 1066.8,
        "shirt_length": 368.3,
        "salwar_length": 990.6,
        "lehenga_length": 1041.4,
        "skirt_length": 660.4,
        "dress_length": 1066.8,
        "dupatta_length": 2400.0,
        "dupatta_width": 1016.0,
        "ankle": 228.6,
        "crotch_depth": 266.7,
        "front_neck_depth": 165.1,
        "back_neck_depth": 203.2,
        "sleeve_length": 406.4,
    },
    "plus_size": {
        "height": 1676.4,
        "bust": 1168.4,
        "upper_bust": 1117.6,
        "under_bust": 1016.0,
        "waist": 1041.4,
        "hip": 1270.0,
        "shoulder_width": 419.1,
        "upper_arm": 381.0,
        "wrist": 190.5,
        "thigh": 685.8,
        "knee": 431.8,
        "outseam": 1066.8,
        "neck_round": 419.1,
        "kurti_length": 1117.6,
        "shirt_length": 406.4,
        "salwar_length": 1041.4,
        "lehenga_length": 1092.2,
        "skirt_length": 711.2,
        "dress_length": 1143.0,
        "dupatta_length": 2500.0,
        "dupatta_width": 1066.8,
        "ankle": 266.7,
        "crotch_depth": 304.8,
        "front_neck_depth": 177.8,
        "back_neck_depth": 228.6,
        "sleeve_length": 431.8,
    },
}


@pytest.mark.parametrize("shape_name", list(BODY_SHAPES_MM.keys()))
@pytest.mark.parametrize("garment_code", [g["code"] for g in list_garments()])
def test_all_garments_pass_geometry_and_qc_across_body_shapes(shape_name: str, garment_code: str):
    meas = dict(BODY_SHAPES_MM[shape_name])
    if garment_code in ("womens_shirt", "mens_shirt"):
        meas["shirt_length"] = 685.8
    pat = draft_garment(
        garment_code=garment_code,
        measurements_mm=meas,
        options=DesignOptions(include_lining=(garment_code == "saree_blouse")),
        unit_display="in",
    )
    assert pat.qc_report.passed, f"{garment_code} ({shape_name}) QC errors: {pat.qc_report.errors}"
    assert len(pat.pieces) >= 1
    for piece in pat.pieces:
        assert piece.sew_polygon.is_valid
        assert piece.cut_polygon.is_valid
        assert piece.cut_polygon.area >= piece.sew_polygon.area


def test_fabric_calculator_respects_all_standard_widths_and_nap_lock():
    pat = draft_garment(
        garment_code="straight_kurti",
        measurements_mm=BODY_SHAPES_MM["standard"],
        options=DesignOptions(),
        unit_display="in",
    )
    for width_in in (36.0, 44.0, 54.0, 58.0, 60.0):
        res = calculate_fabric_and_layout(
            pat,
            FabricConfig(
                fabric_width_inches=width_in,
                fabric_type="cotton",
                has_nap_or_one_way_print=True,
                available_fabric_metres=2.0,
            ),
        )
        assert res["total_main_metres"] > 1.0
        assert res["cloth_sufficiency"] is not None
        assert len(res["assumptions"]) >= 4
        # Nap/one-way print MUST lock every placed piece rotation to 0 degrees
        for placed in res["placed_pieces"]:
            assert placed["rotation_deg"] == 0, f"Illegal rotation under nap lock: {placed}"


def test_tiled_pdf_contains_exact_5cm_and_2in_calibration_squares():
    pat = draft_garment(
        garment_code="straight_kurti",
        measurements_mm=BODY_SHAPES_MM["standard"],
        options=DesignOptions(),
        unit_display="in",
    )
    pdf_bytes = generate_tiled_pattern_pdf(pat, paper_size="A4", customer_name="Scale Test")
    assert pdf_bytes.startswith(b"%PDF-")

    # Decompress PDF content streams (ReportLab uses ASCII85Decode + FlateDecode by default)
    # to verify exact PostScript calibration rect ops: 50 mm = 141.732283 pt; 2 in = 144.0 pt
    import base64

    streams_text: list[str] = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\n?endstream", pdf_bytes, re.DOTALL):
        raw = match.group(1).strip()
        decoded = raw
        if raw.endswith(b"~>"):
            decoded = base64.a85decode(raw, adobe=True)
        try:
            streams_text.append(zlib.decompress(decoded).decode("latin-1", errors="ignore"))
        except zlib.error:
            streams_text.append(decoded.decode("latin-1", errors="ignore"))

    joined = "\n".join(streams_text)
    assert "141.732" in joined, "Missing exact 5 cm (141.732 pt) calibration square in PDF stream"
    assert "144 144 re" in joined or "144.0 144.0 re" in joined, "Missing exact 2 in (144 pt) calibration square"


def test_studio_api_end_to_end_missing_fields_pdf_and_customer_isolation(client: TestClient):
    headers_a, _ = register_and_get_headers(client, email="studio_a@example.com", full_name="Studio A")
    headers_b, _ = register_and_get_headers(client, email="studio_b@example.com", full_name="Studio B")

    # Public catalog accessible
    cat = client.get("/api/v1/studio/garments")
    assert cat.status_code == 200
    assert len(cat.json()["garments"]) == 18

    # Missing required measurements MUST return 422 (never silently guessed!)
    bad = client.post(
        "/api/v1/studio/generate",
        headers=headers_a,
        json={
            "garment_code": "straight_kurti",
            "unit": "in",
            "measurements": {"bust": 36.0},
        },
    )
    assert bad.status_code == 422
    assert "waist" in bad.json()["detail"]["missing_measurements"]

    # Create Customer + Saved Phase 2 Measurement Record for Studio A
    cust = client.post(
        "/api/v1/customers",
        headers=headers_a,
        json={"full_name": "Neha Verma"},
    ).json()
    meas = client.post(
        f"/api/v1/customers/{cust['id']}/measurements",
        headers=headers_a,
        json={
            "record_label": "Kurti Set",
            "unit": "in",
            "body_measurements": {
                "bust": 36.0,
                "waist": 30.0,
                "hip": 39.5,
                "shoulder_width": 14.5,
                "upper_arm": 12.0,
            },
            "garment_measurements": {
                "kurti_length": 42.0,
                "front_neck_depth": 6.5,
                "back_neck_depth": 5.5,
                "sleeve_length": 16.0,
            },
        },
    ).json()

    # Generate complete cutting shapes, fabric layout, chalk steps & execution guide from saved record!
    gen = client.post(
        "/api/v1/studio/generate",
        headers=headers_a,
        json={
            "garment_code": "straight_kurti",
            "unit": "in",
            "customer_id": cust["id"],
            "measurement_record_id": meas["id"],
            "design_options": {"neckline": "v_neck", "sleeve_style": "three_quarter", "fit_profile": "regular"},
            "fabric_config": {"fabric_width_inches": 44, "fabric_type": "cotton", "available_fabric_metres": 2.5},
        },
    )
    assert gen.status_code == 200, gen.text
    data = gen.json()
    assert data["run_id"]
    assert data["qc_report"]["passed"] is True
    assert len(data["pieces"]) == 5
    assert "<svg" in data["pieces"][0]["svg"]
    assert "<svg" in data["fabric"]["layout_svg"]
    assert data["fabric"]["cloth_sufficiency"]["is_sufficient"] is True
    assert len(data["chalk_steps"]) >= 6
    assert len(data["execution_guide"]["steps"]) >= 5

    # Export both 1:1 A4 Tiled PDF and Execution Guide PDF
    pdf_resp = client.post(
        "/api/v1/studio/export-pdf",
        headers=headers_a,
        json={
            "garment_code": "straight_kurti",
            "unit": "in",
            "customer_id": cust["id"],
            "measurement_record_id": meas["id"],
            "export_kind": "tiled_pattern",
            "paper_size": "A4",
        },
    )
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF-")

    guide_pdf_resp = client.post(
        "/api/v1/studio/export-pdf",
        headers=headers_a,
        json={
            "garment_code": "straight_kurti",
            "unit": "in",
            "customer_id": cust["id"],
            "measurement_record_id": meas["id"],
            "export_kind": "execution_guide",
        },
    )
    assert guide_pdf_resp.status_code == 200
    assert guide_pdf_resp.content.startswith(b"%PDF-")

    # Cross-account isolation: Studio B CANNOT generate using Studio A's customer_id or see Studio A's runs
    cross = client.post(
        "/api/v1/studio/generate",
        headers=headers_b,
        json={
            "garment_code": "straight_kurti",
            "unit": "in",
            "customer_id": cust["id"],
            "measurement_record_id": meas["id"],
        },
    )
    assert cross.status_code == 404
    runs_b = client.get("/api/v1/studio/runs", headers=headers_b)
    assert runs_b.status_code == 200
    assert runs_b.json() == []
