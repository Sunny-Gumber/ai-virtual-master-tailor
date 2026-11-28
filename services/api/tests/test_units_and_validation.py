"""Unit conversion accuracy and non-destructive tailoring consistency validation tests."""

import pytest

from app.domain.units import from_mm, to_mm
from app.domain.validation import (
    MeasurementRangeError,
    compute_consistency_warnings,
    validate_hard_bounds,
)


def test_exact_inch_cm_mm_conversions():
    assert to_mm(1.0, "in") == 25.4
    assert to_mm(36.0, "in") == 914.4
    assert from_mm(914.4, "cm") == 91.44
    assert from_mm(914.4, "in") == 36.0

    # Round-trip precision across fractional tailoring values (quarter / eighth inches)
    for inches in (0.25, 0.5, 6.75, 14.5, 34.25, 38.75, 42.5):
        mm = to_mm(inches, "in")
        assert from_mm(mm, "in", decimals=2) == inches

    for cm in (2.5, 15.2, 86.4, 96.5, 112.0):
        mm = to_mm(cm, "cm")
        assert from_mm(mm, "cm", decimals=2) == cm


def test_hard_bounds_reject_physically_impossible_and_miscategorized_values():
    with pytest.raises(MeasurementRangeError) as exc_info:
        validate_hard_bounds(
            body_mm={"bust": to_mm(-5, "in")},
            garment_mm={},
            wearing_ease_mm={},
            design_ease_mm={},
        )
    assert exc_info.value.errors[0]["field"] == "bust"

    # Putting a garment measurement into body bucket must be rejected
    with pytest.raises(MeasurementRangeError) as exc_bucket:
        validate_hard_bounds(
            body_mm={"kurti_length": to_mm(42, "in")},
            garment_mm={},
            wearing_ease_mm={},
            design_ease_mm={},
        )
    assert exc_bucket.value.errors[0]["field"] == "kurti_length"


def test_consistency_warnings_detect_issues_without_modifying_inputs():
    body = {
        "bust": to_mm(36.0, "in"),
        "upper_bust": to_mm(38.5, "in"),  # > bust
        "under_bust": to_mm(36.5, "in"),  # >= bust
        "shoulder_width": to_mm(9.0, "in"),  # too narrow for 36" bust
        "armhole": to_mm(12.0, "in"),
        "upper_arm": to_mm(13.0, "in"),  # armhole <= upper_arm
        "inseam": to_mm(38.0, "in"),
        "outseam": to_mm(36.0, "in"),  # inseam >= outseam
    }
    garment = {"back_neck_depth": to_mm(9.5, "in")}  # deep back neck
    wearing_ease = {"bust_wearing_ease": to_mm(-0.5, "in")}  # negative ease
    design_ease: dict[str, float] = {}

    body_before = dict(body)
    garment_before = dict(garment)
    wearing_before = dict(wearing_ease)

    warnings = compute_consistency_warnings(
        body_mm=body,
        garment_mm=garment,
        wearing_ease_mm=wearing_ease,
        design_ease_mm=design_ease,
        unit_display="in",
    )

    # Inputs MUST NEVER be silently mutated
    assert body == body_before
    assert garment == garment_before
    assert wearing_ease == wearing_before

    codes = {w["code"] for w in warnings}
    assert {
        "UPPER_BUST_GT_BUST",
        "UNDER_BUST_GE_BUST",
        "SHOULDER_BUST_RATIO_UNUSUAL",
        "ARMHOLE_LE_UPPER_ARM",
        "INSEAM_GE_OUTSEAM",
        "DEEP_BACK_NECK_STABILITY",
        "NEGATIVE_WEARING_EASE",
    }.issubset(codes)
