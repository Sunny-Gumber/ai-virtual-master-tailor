# SPDX-License-Identifier: LGPL-3.0-or-later
"""Garment catalog, required-measurement contracts, and drafting dispatcher."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass

from navic_patterns.blocks.blouse import draft_princess_cut_blouse, draft_saree_blouse
from navic_patterns.blocks.kurti import draft_a_line_kurti, draft_straight_kurti
from navic_patterns.blocks.salwar import draft_patiala_salwar, draft_simple_salwar
from navic_patterns.geometry import UnitCode
from navic_patterns.models import DesignOptions, DraftedPattern


class MissingRequiredMeasurementsError(ValueError):
    def __init__(self, missing_keys: list[str]) -> None:
        self.missing_keys = missing_keys
        super().__init__(
            "Cannot draft pattern without required measurements: " + ", ".join(missing_keys)
        )


@dataclass(frozen=True)
class GarmentSpec:
    code: str
    name: str
    hindi_name: str
    category: str
    difficulty: str
    description: str
    method_reference: str
    required_measurements: tuple[str, ...]
    optional_measurements: tuple[str, ...]
    supported_options: tuple[str, ...]
    estimated_time_minutes: int


GARMENT_CATALOG: tuple[GarmentSpec, ...] = (
    GarmentSpec(
        code="straight_kurti",
        name="Straight-Cut Kurti",
        hindi_name="Seedha Kurti / Kameez",
        category="indian_womens",
        difficulty="Beginner-Friendly",
        description="Classic Indian straight-cut kurti with side slits, custom neckline, front armhole shaping, and matched set-in sleeves.",
        method_reference="ITI Dress Making & Classic Indian Master Tailor Kameez Block",
        required_measurements=(
            "bust",
            "waist",
            "hip",
            "shoulder_width",
            "kurti_length",
            "front_neck_depth",
            "back_neck_depth",
        ),
        optional_measurements=(
            "upper_arm",
            "sleeve_length",
            "wrist",
            "height",
            "bust_wearing_ease",
            "waist_wearing_ease",
            "hip_wearing_ease",
        ),
        supported_options=("neckline", "back_neckline", "sleeve_style", "fit_profile", "include_lining"),
        estimated_time_minutes=150,
    ),
    GarmentSpec(
        code="a_line_kurti",
        name="A-Line Kurti",
        hindi_name="A-Line Flared Kurti",
        category="indian_womens",
        difficulty="Beginner-Friendly",
        description="Gracefully flared A-line kurti with mathematically balanced side-hem lift so outer corners hang level without drooping.",
        method_reference="ITI Dress Making & Classic Indian Master Tailor A-Line Kameez Block",
        required_measurements=(
            "bust",
            "waist",
            "hip",
            "shoulder_width",
            "kurti_length",
            "front_neck_depth",
            "back_neck_depth",
        ),
        optional_measurements=(
            "upper_arm",
            "sleeve_length",
            "wrist",
            "height",
            "bust_wearing_ease",
            "waist_wearing_ease",
            "hip_design_ease",
        ),
        supported_options=("neckline", "back_neckline", "sleeve_style", "fit_profile", "flare_level", "include_lining"),
        estimated_time_minutes=165,
    ),
    GarmentSpec(
        code="simple_salwar",
        name="Simple Punjabi Salwar",
        hindi_name="Sada Punjabi Salwar",
        category="indian_womens",
        difficulty="Beginner-Friendly",
        description="Traditional belt-and-kali Punjabi salwar with drawstring waist belt, 2 center pallas, 4 flared kalis, and stiffened poncha cuffs.",
        method_reference="Classic Punjabi Belt-and-Kali Salwar Drafting System (ITI Cutting & Sewing)",
        required_measurements=(
            "waist",
            "hip",
            "salwar_length",
            "ankle",
            "crotch_depth",
        ),
        optional_measurements=("hip_wearing_ease",),
        supported_options=("pleat_style",),
        estimated_time_minutes=135,
    ),
    GarmentSpec(
        code="patiala_salwar",
        name="Patiala Salwar",
        hindi_name="Full Patiala Salwar",
        category="indian_womens",
        difficulty="Intermediate",
        description="Richly pleated Patiala salwar with deep belt, wide kali gher (2.5x–3.2x fullness), and calculated pleat-count guide.",
        method_reference="Classic Punjabi Patiala Belt-and-Kali Salwar Drafting System",
        required_measurements=(
            "waist",
            "hip",
            "salwar_length",
            "ankle",
            "crotch_depth",
        ),
        optional_measurements=("hip_wearing_ease",),
        supported_options=("pleat_style",),
        estimated_time_minutes=160,
    ),
    GarmentSpec(
        code="saree_blouse",
        name="Classic 4-Dart Saree Blouse",
        hindi_name="4-Plate / Sada Saree Blouse",
        category="indian_womens",
        difficulty="Intermediate",
        description="Tailored Indian saree blouse with calculated bust-point apex, 4 precision darts, deep-back shoulder adjustment, hook/eye plackets, and 45° bias neck strip.",
        method_reference="Classic Indian Master Tailor 4-Dart Saree Blouse System",
        required_measurements=(
            "bust",
            "upper_bust",
            "waist",
            "shoulder_width",
            "shirt_length",
            "front_neck_depth",
            "back_neck_depth",
        ),
        optional_measurements=("under_bust", "upper_arm", "sleeve_length", "bust_wearing_ease", "waist_wearing_ease"),
        supported_options=("neckline", "back_neckline", "sleeve_style", "hook_side", "include_lining"),
        estimated_time_minutes=180,
    ),
    GarmentSpec(
        code="princess_cut_blouse",
        name="Princess-Cut Saree Blouse",
        hindi_name="Princess-Cut Blouse",
        category="indian_womens",
        difficulty="Intermediate",
        description="Sculpted two-panel princess-cut front blouse with matched Bézier princess seams, bust-apex alignment notch, plackets, and bias neck finishing.",
        method_reference="Classic Indian Master Tailor Princess-Cut Dart Manipulation System",
        required_measurements=(
            "bust",
            "upper_bust",
            "waist",
            "shoulder_width",
            "shirt_length",
            "front_neck_depth",
            "back_neck_depth",
        ),
        optional_measurements=("under_bust", "upper_arm", "sleeve_length", "bust_wearing_ease", "waist_wearing_ease"),
        supported_options=("neckline", "back_neckline", "sleeve_style", "hook_side", "include_lining"),
        estimated_time_minutes=200,
    ),
)

SPEC_BY_CODE: dict[str, GarmentSpec] = {g.code: g for g in GARMENT_CATALOG}

_DRAFTERS: dict[str, Callable[[dict[str, float], DesignOptions, UnitCode], DraftedPattern]] = {
    "straight_kurti": draft_straight_kurti,
    "a_line_kurti": draft_a_line_kurti,
    "simple_salwar": draft_simple_salwar,
    "patiala_salwar": draft_patiala_salwar,
    "saree_blouse": draft_saree_blouse,
    "princess_cut_blouse": draft_princess_cut_blouse,
}


def list_garments() -> list[dict]:
    return [asdict(g) for g in GARMENT_CATALOG]


def get_garment_spec(garment_code: str) -> GarmentSpec:
    spec = SPEC_BY_CODE.get(garment_code)
    if spec is None:
        raise KeyError(f"Unknown garment code: '{garment_code}'")
    return spec


def draft_garment(
    *,
    garment_code: str,
    measurements_mm: dict[str, float],
    options: DesignOptions | None = None,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    """Validate required measurements (never inventing missing ones) and draft the garment."""
    spec = get_garment_spec(garment_code)
    missing = [k for k in spec.required_measurements if k not in measurements_mm or measurements_mm[k] <= 0]
    if missing:
        raise MissingRequiredMeasurementsError(missing)

    drafter = _DRAFTERS[garment_code]
    return drafter(measurements_mm, options or DesignOptions(), unit_display)
