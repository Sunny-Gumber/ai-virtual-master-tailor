"""Measurement validation, non-destructive tailoring consistency warnings, and history diffing.

Critical Rule:
  NEVER silently modify customer measurements.
  - Hard errors only reject physically impossible inputs (e.g., negative body circumference or
    absurd extremes outside human/garment physical bounds).
  - Anatomical / proportional inconsistencies ALWAYS return structured warnings while
    preserving the exact numbers entered by the tailor.
"""

from typing import Any

from app.domain.measurement_registry import CATALOG_BY_KEY
from app.domain.units import UnitCode, from_mm


class MeasurementRangeError(ValueError):
    def __init__(self, errors: list[dict[str, Any]]) -> None:
        self.errors = errors
        super().__init__("One or more measurements are outside physically valid bounds.")


def validate_hard_bounds(
    *,
    body_mm: dict[str, float],
    garment_mm: dict[str, float],
    wearing_ease_mm: dict[str, float],
    design_ease_mm: dict[str, float],
    weight_kg: float | None = None,
    unit_display: UnitCode = "in",
) -> None:
    """Validate strictly impossible values without mutating any measurements."""
    errors: list[dict[str, Any]] = []

    if weight_kg is not None and not (2.0 <= weight_kg <= 350.0):
        errors.append(
            {
                "field": "weight_kg",
                "message": "Weight must be between 2 kg and 350 kg.",
            }
        )

    buckets = [
        ("body", body_mm),
        ("garment", garment_mm),
        ("wearing_ease", wearing_ease_mm),
        ("design_ease", design_ease_mm),
    ]
    for bucket_name, values in buckets:
        for key, val_mm in values.items():
            spec = CATALOG_BY_KEY.get(key)
            if spec is not None:
                if spec.category != bucket_name:
                    errors.append(
                        {
                            "field": key,
                            "message": (
                                f"'{spec.label}' belongs in '{spec.category}', "
                                f"not '{bucket_name}'."
                            ),
                        }
                    )
                    continue
                if val_mm < spec.min_mm or val_mm > spec.max_mm:
                    min_disp = from_mm(spec.min_mm, unit_display)
                    max_disp = from_mm(spec.max_mm, unit_display)
                    errors.append(
                        {
                            "field": key,
                            "message": (
                                f"{spec.label} must be between {min_disp} {unit_display} "
                                f"and {max_disp} {unit_display}."
                            ),
                        }
                    )
            else:
                # Extensible future field keys are permitted as long as physically plausible
                min_allowed = -100.0 if bucket_name in ("wearing_ease", "design_ease") else 1.0
                if val_mm < min_allowed or val_mm > 5000.0:
                    errors.append(
                        {
                            "field": key,
                            "message": f"Measurement '{key}' is outside physically valid bounds.",
                        }
                    )

    if errors:
        raise MeasurementRangeError(errors)


def compute_consistency_warnings(
    *,
    body_mm: dict[str, float],
    garment_mm: dict[str, float],
    wearing_ease_mm: dict[str, float],
    design_ease_mm: dict[str, float],
    unit_display: UnitCode = "in",
) -> list[dict[str, Any]]:
    """Generate non-destructive warnings for unusual or inconsistent measurements.

    Returns a list of warning dictionaries. Never alters any input dictionary.
    """
    warnings: list[dict[str, Any]] = []

    def fmt(val_mm: float) -> str:
        return f"{from_mm(val_mm, unit_display)} {unit_display}"

    def add(
        code: str,
        severity: str,
        field: str,
        related: list[str],
        message: str,
        guidance: str,
    ) -> None:
        warnings.append(
            {
                "code": code,
                "severity": severity,
                "field": field,
                "related_fields": related,
                "message": message,
                "guidance": guidance,
            }
        )

    bust = body_mm.get("bust")
    upper_bust = body_mm.get("upper_bust")
    under_bust = body_mm.get("under_bust")
    waist = body_mm.get("waist")
    hip = body_mm.get("hip")
    shoulder = body_mm.get("shoulder_width")
    armhole = body_mm.get("armhole")
    upper_arm = body_mm.get("upper_arm")
    elbow = body_mm.get("elbow")
    wrist = body_mm.get("wrist")
    inseam = body_mm.get("inseam")
    outseam = body_mm.get("outseam")
    crotch_depth = body_mm.get("crotch_depth")
    thigh = body_mm.get("thigh")
    knee = body_mm.get("knee")
    ankle = body_mm.get("ankle")
    height = body_mm.get("height")

    # 1. Upper bust vs Full bust
    if upper_bust is not None and bust is not None and upper_bust > bust + 12.7:
        add(
            "UPPER_BUST_GT_BUST",
            "warning",
            "upper_bust",
            ["bust"],
            f"Upper Bust ({fmt(upper_bust)}) is larger than Full Bust ({fmt(bust)}).",
            "Saved as entered. Double-check that the full bust tape passed over the fullest point and stayed level across the back.",
        )

    # 2. Under bust vs Full bust
    if under_bust is not None and bust is not None and under_bust >= bust:
        add(
            "UNDER_BUST_GE_BUST",
            "warning",
            "under_bust",
            ["bust"],
            f"Under Bust ({fmt(under_bust)}) is greater than or equal to Full Bust ({fmt(bust)}).",
            "Saved as entered. Verify that the under-bust tape was placed snugly on the ribcage directly beneath the bust.",
        )

    # 3. Waist vs Hip (advisory — valid for apple/straight figures, worth confirming)
    if waist is not None and hip is not None and waist > hip + 25.4:
        add(
            "WAIST_GT_HIP",
            "info",
            "waist",
            ["hip"],
            f"Natural Waist ({fmt(waist)}) is noticeably larger than Full Hip ({fmt(hip)}).",
            "Saved as entered. This is completely valid for some body shapes; confirm hip was measured at the fullest seat curve.",
        )

    # 4. Shoulder width relative to Bust
    if shoulder is not None and bust is not None:
        ratio = shoulder / bust
        if ratio < 0.28 or ratio > 0.58:
            add(
                "SHOULDER_BUST_RATIO_UNUSUAL",
                "warning",
                "shoulder_width",
                ["bust"],
                f"Shoulder Width ({fmt(shoulder)}) looks unusual compared to Full Bust ({fmt(bust)}).",
                "Saved as entered. Measure shoulder bone-to-bone across the upper back (teera), not half-shoulder or including upper arms.",
            )

    # 5. Armhole vs Upper Arm
    if armhole is not None and upper_arm is not None and armhole <= upper_arm:
        add(
            "ARMHOLE_LE_UPPER_ARM",
            "warning",
            "armhole",
            ["upper_arm"],
            f"Armhole ({fmt(armhole)}) is smaller than or equal to Upper Arm ({fmt(upper_arm)}).",
            "Saved as entered. Armhole circumference is normally larger than bicep circumference; check that the full loop around the shoulder tip was recorded.",
        )

    # 6. Arm taper: Upper arm >= Elbow >= Wrist
    if upper_arm is not None and elbow is not None and elbow > upper_arm + 12.7:
        add(
            "ELBOW_GT_UPPER_ARM",
            "warning",
            "elbow",
            ["upper_arm"],
            f"Elbow ({fmt(elbow)}) is larger than Upper Arm ({fmt(upper_arm)}).",
            "Saved as entered. Check if upper arm and elbow values were swapped.",
        )
    if elbow is not None and wrist is not None and wrist > elbow + 12.7:
        add(
            "WRIST_GT_ELBOW",
            "warning",
            "wrist",
            ["elbow"],
            f"Wrist ({fmt(wrist)}) is larger than Elbow ({fmt(elbow)}).",
            "Saved as entered. Check if wrist and elbow values were swapped.",
        )

    # 7. Leg taper: Thigh >= Knee >= Ankle
    if thigh is not None and knee is not None and knee > thigh + 12.7:
        add(
            "KNEE_GT_THIGH",
            "warning",
            "knee",
            ["thigh"],
            f"Knee ({fmt(knee)}) is larger than Upper Thigh ({fmt(thigh)}).",
            "Saved as entered. Verify that thigh was measured at the fullest point 1 inch below the crotch.",
        )
    if knee is not None and ankle is not None and ankle > knee + 12.7:
        add(
            "ANKLE_GT_KNEE",
            "warning",
            "ankle",
            ["knee"],
            f"Ankle ({fmt(ankle)}) is larger than Knee ({fmt(knee)}).",
            "Saved as entered. Remember to enter the body ankle here and place palazzo/salwar poncha width in garment or design ease.",
        )

    # 8. Inseam vs Outseam & Crotch Depth check
    if inseam is not None and outseam is not None:
        if inseam >= outseam:
            add(
                "INSEAM_GE_OUTSEAM",
                "warning",
                "inseam",
                ["outseam"],
                f"Inseam ({fmt(inseam)}) is greater than or equal to Outseam ({fmt(outseam)}).",
                "Saved as entered. Outseam (waist to ankle) is always longer than inseam (crotch to ankle); check if the two values were swapped.",
            )
        elif crotch_depth is not None:
            implied_rise = outseam - inseam
            if abs(implied_rise - crotch_depth) > 76.2:  # > 3 inches discrepancy
                add(
                    "CROTCH_DEPTH_RISE_MISMATCH",
                    "warning",
                    "crotch_depth",
                    ["outseam", "inseam"],
                    (
                        f"Seated Crotch Depth ({fmt(crotch_depth)}) differs from "
                        f"Outseam minus Inseam ({fmt(implied_rise)}) by more than 3 inches."
                    ),
                    "Saved as entered. Re-check seated crotch depth on a flat hard chair from the same waist line used for outseam.",
                )

    # 9. Kurti / Salwar length vs Height
    kurti_len = garment_mm.get("kurti_length")
    if kurti_len is not None and height is not None and kurti_len > height * 0.85:
        add(
            "KURTI_LONGER_THAN_BODY_PROPORTION",
            "info",
            "kurti_length",
            ["height"],
            f"Kurti Length ({fmt(kurti_len)}) is over 85% of Full Height ({fmt(height)}).",
            "Saved as entered. Confirm if a floor-length gown/Anarkali is intended.",
        )

    # 10. Deep Back Neck advisory
    back_neck = garment_mm.get("back_neck_depth")
    if back_neck is not None and back_neck > 203.2:  # > 8 inches
        add(
            "DEEP_BACK_NECK_STABILITY",
            "info",
            "back_neck_depth",
            ["shoulder_width"],
            f"Back Neck Depth ({fmt(back_neck)}) is deeper than 8 inches.",
            "Saved as entered. Deep back necks usually need a dori/tie or shoulder-width reduction during drafting so shoulders do not slip.",
        )

    # 11. Negative wearing ease check (only valid for stretch/knit fabrics)
    for ease_key, ease_val in wearing_ease_mm.items():
        if ease_val < 0:
            spec = CATALOG_BY_KEY.get(ease_key)
            label = spec.label if spec else ease_key
            add(
                "NEGATIVE_WEARING_EASE",
                "warning",
                ease_key,
                [],
                f"{label} is negative ({fmt(ease_val)}).",
                "Saved as entered. Negative ease only works for stretch/knit fabrics — woven cotton, silk, and crepe require positive wearing ease.",
            )

    return warnings


def build_snapshot(record_dict: dict[str, Any]) -> dict[str, Any]:
    """Build a canonical immutable snapshot dictionary for MeasurementHistory."""
    return {
        "record_label": record_dict.get("record_label"),
        "garment_context": record_dict.get("garment_context"),
        "unit_entered": record_dict.get("unit_entered"),
        "weight_kg": record_dict.get("weight_kg"),
        "body_measurements_mm": dict(record_dict.get("body_measurements_mm") or {}),
        "garment_measurements_mm": dict(record_dict.get("garment_measurements_mm") or {}),
        "wearing_ease_mm": dict(record_dict.get("wearing_ease_mm") or {}),
        "design_ease_mm": dict(record_dict.get("design_ease_mm") or {}),
        "custom_measurements": list(record_dict.get("custom_measurements") or []),
        "fitting_notes": record_dict.get("fitting_notes"),
    }


def compute_snapshot_diff(
    previous: dict[str, Any] | None, current: dict[str, Any]
) -> list[dict[str, Any]]:
    """Compute a structured field-by-field diff between two measurement snapshots."""
    if previous is None:
        return []

    diffs: list[dict[str, Any]] = []

    for scalar_key in ("record_label", "garment_context", "unit_entered", "weight_kg", "fitting_notes"):
        old_val = previous.get(scalar_key)
        new_val = current.get(scalar_key)
        if old_val != new_val:
            diffs.append(
                {
                    "category": "metadata",
                    "field": scalar_key,
                    "old_value": old_val,
                    "new_value": new_val,
                }
            )

    bucket_map = [
        ("body", "body_measurements_mm"),
        ("garment", "garment_measurements_mm"),
        ("wearing_ease", "wearing_ease_mm"),
        ("design_ease", "design_ease_mm"),
    ]
    for category, bucket_key in bucket_map:
        old_bucket = previous.get(bucket_key) or {}
        new_bucket = current.get(bucket_key) or {}
        all_keys = sorted(set(old_bucket.keys()) | set(new_bucket.keys()))
        for key in all_keys:
            old_v = old_bucket.get(key)
            new_v = new_bucket.get(key)
            if old_v != new_v:
                diffs.append(
                    {
                        "category": category,
                        "field": key,
                        "old_value_mm": old_v,
                        "new_value_mm": new_v,
                    }
                )

    old_custom = {c["field_key"]: c for c in (previous.get("custom_measurements") or [])}
    new_custom = {c["field_key"]: c for c in (current.get("custom_measurements") or [])}
    for key in sorted(set(old_custom.keys()) | set(new_custom.keys())):
        old_c = old_custom.get(key)
        new_c = new_custom.get(key)
        if old_c != new_c:
            diffs.append(
                {
                    "category": "custom",
                    "field": key,
                    "old_value_mm": old_c.get("value_mm") if old_c else None,
                    "new_value_mm": new_c.get("value_mm") if new_c else None,
                    "label": (new_c or old_c or {}).get("label", key),
                }
            )

    return diffs
