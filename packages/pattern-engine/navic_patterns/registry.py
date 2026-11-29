# SPDX-License-Identifier: LGPL-3.0-or-later
"""Garment catalog, required-measurement contracts, and drafting dispatcher."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass

from navic_patterns.blocks.blouse import draft_princess_cut_blouse, draft_saree_blouse
from navic_patterns.blocks.bottoms import (
    draft_churidar,
    draft_cigarette_pants,
    draft_palazzo,
    draft_womens_trousers,
)
from navic_patterns.blocks.indian_extended import (
    draft_anarkali_suit,
    draft_dupatta,
    draft_lehenga,
    draft_pakistani_suit,
)
from navic_patterns.blocks.kurti import draft_a_line_kurti, draft_straight_kurti
from navic_patterns.blocks.salwar import draft_patiala_salwar, draft_simple_salwar
from navic_patterns.blocks.western import (
    draft_aline_dress,
    draft_flared_skirt,
    draft_mens_shirt,
    draft_womens_shirt,
)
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
    # ---------------- PRIORITY 1: INDIAN WOMEN'S GARMENTS (13) ----------------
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
        code="anarkali_suit",
        name="Anarkali Suit (Kali-dar)",
        hindi_name="Kali-dar Anarkali Suit",
        category="indian_womens",
        difficulty="Intermediate",
        description="Fitted choli bodice joined cleanly to 8, 12, or 16 flared kalis with curved anti-droop hem lift and matched set-in sleeves.",
        method_reference="Classic Indian Kali-dar Anarkali Choli & Multi-Panel Flared Skirt System",
        required_measurements=(
            "bust",
            "waist",
            "shoulder_width",
            "kurti_length",
            "front_neck_depth",
            "back_neck_depth",
        ),
        optional_measurements=("height", "upper_arm", "sleeve_length", "wrist", "bust_wearing_ease", "waist_wearing_ease"),
        supported_options=("neckline", "back_neckline", "sleeve_style", "fit_profile", "flare_level", "panel_count", "include_lining"),
        estimated_time_minutes=210,
    ),
    GarmentSpec(
        code="pakistani_suit",
        name="Pakistani Straight Suit",
        hindi_name="Pakistani Long Kameez",
        category="indian_womens",
        difficulty="Beginner-Friendly",
        description="Relaxed straight-drape long Pakistani kameez with generous bust/waist ease, wide lace-ready daman hem, and airy wide sleeves.",
        method_reference="Pakistani Straight Long Kameez Drafting System",
        required_measurements=(
            "bust",
            "waist",
            "hip",
            "shoulder_width",
            "kurti_length",
            "front_neck_depth",
            "back_neck_depth",
        ),
        optional_measurements=("upper_arm", "sleeve_length", "wrist", "bust_wearing_ease", "waist_wearing_ease"),
        supported_options=("neckline", "back_neckline", "sleeve_style"),
        estimated_time_minutes=155,
    ),
    GarmentSpec(
        code="simple_salwar",
        name="Simple Punjabi Salwar",
        hindi_name="Sada Punjabi Salwar",
        category="indian_womens",
        difficulty="Beginner-Friendly",
        description="Traditional belt-and-kali Punjabi salwar with drawstring waist belt, 2 center pallas, 4 flared kalis, and stiffened poncha cuffs.",
        method_reference="Classic Punjabi Belt-and-Kali Salwar Drafting System (ITI Cutting & Sewing)",
        required_measurements=("waist", "hip", "salwar_length", "ankle", "crotch_depth"),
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
        required_measurements=("waist", "hip", "salwar_length", "ankle", "crotch_depth"),
        optional_measurements=("hip_wearing_ease",),
        supported_options=("pleat_style",),
        estimated_time_minutes=160,
    ),
    GarmentSpec(
        code="churidar",
        name="Bias-Cut Churidar Pajama",
        hindi_name="Churidar Pajama (45° Bias)",
        category="indian_womens",
        difficulty="Intermediate",
        description="Authentic 45° true-bias fitted churidar with tapered knee/calf shaping, extra 10 in ankle churi gathers, and straight-grain belt.",
        method_reference="Traditional Indian 45° Bias-Cut Churidar Drafting System",
        required_measurements=("hip", "thigh", "knee", "ankle", "salwar_length", "crotch_depth"),
        optional_measurements=("waist",),
        supported_options=(),
        estimated_time_minutes=145,
    ),
    GarmentSpec(
        code="palazzo",
        name="Flared High-Waist Palazzo",
        hindi_name="Flared Palazzo Pant",
        category="indian_womens",
        difficulty="Beginner-Friendly",
        description="Breezy wide-leg palazzo with anatomical Front vs. Back rise curves, back seat lift, and comfortable elasticated waistband.",
        method_reference="Anatomical Front/Back Rise Trouser Drafting System",
        required_measurements=("waist", "hip", "outseam", "crotch_depth"),
        optional_measurements=("thigh", "hip_wearing_ease"),
        supported_options=(),
        estimated_time_minutes=120,
    ),
    GarmentSpec(
        code="cigarette_pants",
        name="Indian Cigarette Pants",
        hindi_name="Straight Ankle-Slit Pant",
        category="indian_womens",
        difficulty="Intermediate",
        description="Sleek tapered Indian cigarette pants with anatomical front/back rise, waist darts, center-crease grainline, and 2.5 in ankle side slits.",
        method_reference="Tailored Indian Cigarette Pant Drafting System",
        required_measurements=("waist", "hip", "thigh", "knee", "ankle", "outseam", "crotch_depth"),
        optional_measurements=("hip_wearing_ease",),
        supported_options=(),
        estimated_time_minutes=165,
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
    GarmentSpec(
        code="lehenga",
        name="Kali-dar Flared Lehenga",
        hindi_name="Kali-dar Lehenga / Ghagra",
        category="indian_womens",
        difficulty="Intermediate",
        description="Festive 8/12/16-panel flared lehenga skirt with balanced hem arc lift, structured interfaced waistband, and optional 4-panel underskirt lining.",
        method_reference="Indian Bridal & Festive Kali-dar Lehenga Drafting System",
        required_measurements=("waist", "lehenga_length"),
        optional_measurements=("hip", "waist_wearing_ease"),
        supported_options=("flare_level", "panel_count", "include_lining"),
        estimated_time_minutes=190,
    ),
    GarmentSpec(
        code="dupatta",
        name="Dupatta / Stole with Border",
        hindi_name="Dupatta / Chunni Finishing",
        category="indian_womens",
        difficulty="Beginner-Friendly",
        description="True-grain dupatta cutting guide with exact rolled-hem margins and automatic lace / gota-patti border metre calculation (incl. mitered corners).",
        method_reference="Indian Dupatta Squaring & Mitered Border System",
        required_measurements=("dupatta_length", "dupatta_width"),
        optional_measurements=(),
        supported_options=(),
        estimated_time_minutes=60,
    ),
    # ---------------- PRIORITY 2: WESTERN GARMENTS (5) ----------------
    GarmentSpec(
        code="womens_shirt",
        name="Tailored Women's Shirt",
        hindi_name="Ladies' Collar Button-Down Shirt",
        category="western",
        difficulty="Intermediate",
        description="Structured Western button-down shirt with integrated front button placket, bust shaping dart, back yoke line, shirt collar, and cuffed sleeves.",
        method_reference="Tailored Button-Down Shirt Drafting System",
        required_measurements=("bust", "waist", "hip", "shoulder_width", "shirt_length", "neck_round"),
        optional_measurements=("upper_arm", "sleeve_length", "wrist", "bust_wearing_ease"),
        supported_options=("sleeve_style",),
        estimated_time_minutes=210,
    ),
    GarmentSpec(
        code="womens_trousers",
        name="Tailored Women's Trousers",
        hindi_name="Formal Western Pant",
        category="western",
        difficulty="Intermediate",
        description="Structured Western trousers with anatomical front/back rise curves, waist darts, center-crease grainline, and interfaced waistband.",
        method_reference="Anatomical Front/Back Rise Trouser Drafting System",
        required_measurements=("waist", "hip", "thigh", "knee", "ankle", "outseam", "crotch_depth"),
        optional_measurements=("hip_wearing_ease",),
        supported_options=(),
        estimated_time_minutes=185,
    ),
    GarmentSpec(
        code="aline_dress",
        name="Western A-Line Dress",
        hindi_name="Tailored A-Line One-Piece Dress",
        category="western",
        difficulty="Intermediate",
        description="Flattering tailored A-line dress with Front on fold, Back center-zipper seam, balanced hem lift, shaped facings, and optional sleeves.",
        method_reference="Western Fitted Bodice & Balanced A-Line Skirt Dress System",
        required_measurements=(
            "bust",
            "waist",
            "hip",
            "shoulder_width",
            "dress_length",
            "front_neck_depth",
            "back_neck_depth",
        ),
        optional_measurements=("upper_arm", "sleeve_length", "wrist", "bust_wearing_ease", "waist_wearing_ease"),
        supported_options=("neckline", "back_neckline", "sleeve_style", "fit_profile", "flare_level"),
        estimated_time_minutes=195,
    ),
    GarmentSpec(
        code="flared_skirt",
        name="Flared A-Line Skirt",
        hindi_name="A-Line Western Skirt",
        category="western",
        difficulty="Beginner-Friendly",
        description="Clean A-line skirt with Front on fold, Center Back invisible zipper seam, balanced anti-droop hem curve, and matched interfaced waistband.",
        method_reference="Classic Western A-Line Skirt & Balanced Hem Arc System",
        required_measurements=("waist", "hip", "skirt_length"),
        optional_measurements=("waist_wearing_ease", "hip_wearing_ease"),
        supported_options=("flare_level",),
        estimated_time_minutes=110,
    ),
    GarmentSpec(
        code="mens_shirt",
        name="Classic Men's Shirt",
        hindi_name="Men's Formal / Casual Collar Shirt",
        category="western",
        difficulty="Intermediate",
        description="Classic men's tailored shirt with button placket, chest patch pocket, back yoke line, structured shirt collar, and cuffed sleeves.",
        method_reference="Classic Men's Tailored Shirt Drafting System",
        required_measurements=("bust", "waist", "shoulder_width", "shirt_length", "neck_round"),
        optional_measurements=("upper_arm", "sleeve_length", "wrist", "bust_wearing_ease"),
        supported_options=("sleeve_style",),
        estimated_time_minutes=210,
    ),
)

SPEC_BY_CODE: dict[str, GarmentSpec] = {g.code: g for g in GARMENT_CATALOG}

_DRAFTERS: dict[str, Callable[[dict[str, float], DesignOptions, UnitCode], DraftedPattern]] = {
    "straight_kurti": draft_straight_kurti,
    "a_line_kurti": draft_a_line_kurti,
    "anarkali_suit": draft_anarkali_suit,
    "pakistani_suit": draft_pakistani_suit,
    "simple_salwar": draft_simple_salwar,
    "patiala_salwar": draft_patiala_salwar,
    "churidar": draft_churidar,
    "palazzo": draft_palazzo,
    "cigarette_pants": draft_cigarette_pants,
    "saree_blouse": draft_saree_blouse,
    "princess_cut_blouse": draft_princess_cut_blouse,
    "lehenga": draft_lehenga,
    "dupatta": draft_dupatta,
    "womens_shirt": draft_womens_shirt,
    "womens_trousers": draft_womens_trousers,
    "aline_dress": draft_aline_dress,
    "flared_skirt": draft_flared_skirt,
    "mens_shirt": draft_mens_shirt,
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
