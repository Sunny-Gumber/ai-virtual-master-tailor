# SPDX-License-Identifier: LGPL-3.0-or-later
"""Simple Salwar and Patiala Salwar parametric drafting blocks.

Documented Method Reference:
  Classic Punjabi Belt-and-Kali Salwar Construction (ITI Cutting & Sewing).
  Generates Waist Belt (Cut 1 on Fold), Center Leg Palla (Cut 2), Flared Kali
  Panels (Cut 4), and Poncha Buckram Strips (Cut 2) with exact pleat math.
"""

from __future__ import annotations

from navic_patterns.geometry import (
    DimensionCallout,
    EdgeSpec,
    Notch,
    Point,
    UnitCode,
    build_sew_and_cut_polygons,
    fmt_mm,
)
from navic_patterns.models import (
    ChalkMarkingStep,
    DesignOptions,
    DraftedPattern,
    FormulaAuditItem,
    PatternPiece,
    StitchingSeam,
)
from navic_patterns.qc import validate_pattern_qc

PLEAT_RATIOS: dict[str, float] = {
    "simple": 1.85,
    "semi_patiala": 2.45,
    "full_patiala": 3.15,
}


def _draft_salwar_common(
    *,
    garment_code: str,
    garment_name: str,
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode,
    default_pleat_style: str,
) -> DraftedPattern:
    hip = measurements_mm["hip"]
    waist = measurements_mm.get("waist", hip * 0.8)
    salwar_length = measurements_mm["salwar_length"]
    ankle = measurements_mm.get("ankle", 228.6)  # 9 in body ankle default
    crotch_depth = measurements_mm.get("crotch_depth", hip * 0.28 + 38.1)

    pleat_style = options.pleat_style if options.pleat_style in PLEAT_RATIOS else default_pleat_style
    pleat_ratio = PLEAT_RATIOS[pleat_style]

    # 1. Waist Belt (Cut 1 on Fold): hip + 5 in drawstring slip-on ease
    belt_ease = measurements_mm.get("hip_wearing_ease", 127.0)  # 5 in classic salwar ease
    belt_finished_height = 177.8  # 7 in standard Punjabi belt
    nefa_fold = 50.8  # 2 in drawstring casing fold at top
    belt_half_width = (hip + max(belt_ease, 101.6)) / 2.0

    belt_edges = [
        EdgeSpec("center_fold", (Point(0.0, belt_finished_height), Point(0.0, 0.0)), allowance_mm=0.0, is_fold=True),
        EdgeSpec("nefa_top", (Point(0.0, 0.0), Point(belt_half_width, 0.0)), allowance_mm=nefa_fold),
        EdgeSpec("belt_join", (Point(belt_half_width, 0.0), Point(belt_half_width, belt_finished_height)), allowance_mm=12.7),
        EdgeSpec("belt_bottom", (Point(belt_half_width, belt_finished_height), Point(0.0, belt_finished_height)), allowance_mm=12.7),
    ]
    belt_sew, belt_cut = build_sew_and_cut_polygons(belt_edges)
    belt_piece = PatternPiece(
        piece_code="salwar_belt",
        name="Salwar Waist Belt",
        fabric_role="main",
        cut_quantity=1,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=belt_edges,
        sew_polygon=belt_sew,
        cut_polygon=belt_cut,
        grainline=(Point(belt_half_width * 0.5, 25.0), Point(belt_half_width * 0.5, belt_finished_height - 25.0)),
        notches=[
            Notch(belt_half_width * 0.5, belt_finished_height, "Side Pleat Guide", count=1),
        ],
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(belt_half_width, 0.0), "1/2 Belt Width", belt_half_width, offset_mm=-24.0),
            DimensionCallout(Point(belt_half_width, 0.0), Point(belt_half_width, belt_finished_height), "Finished Belt H", belt_finished_height, offset_mm=24.0),
        ],
        notes=f"Includes {fmt_mm(nefa_fold, unit_display)} top fold for drawstring casing (nefa).",
    )

    # 2. Main Leg Center Panel (Palla / Goda — Cut 2)
    lower_length = max(560.0, salwar_length - belt_finished_height)
    poncha_flat = max(165.1, min(228.6, ankle * 0.5 + 50.8))  # ~6.5–7.5 in finished flat mohri
    palla_width = poncha_flat + 25.4  # ~7.5–8.5 in center leg panel

    palla_edges = [
        EdgeSpec("palla_top", (Point(0.0, 0.0), Point(palla_width, 0.0)), allowance_mm=12.7),
        EdgeSpec("palla_right_seam", (Point(palla_width, 0.0), Point(palla_width, lower_length)), allowance_mm=12.7),
        EdgeSpec("palla_hem", (Point(palla_width, lower_length), Point(0.0, lower_length)), allowance_mm=38.1),
        EdgeSpec("palla_left_seam", (Point(0.0, lower_length), Point(0.0, 0.0)), allowance_mm=12.7),
    ]
    palla_sew, palla_cut = build_sew_and_cut_polygons(palla_edges)
    palla_piece = PatternPiece(
        piece_code="salwar_palla",
        name="Center Leg Panel (Palla)",
        fabric_role="main",
        cut_quantity=2,
        cut_on_fold=False,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=palla_edges,
        sew_polygon=palla_sew,
        cut_polygon=palla_cut,
        grainline=(Point(palla_width / 2.0, 60.0), Point(palla_width / 2.0, lower_length - 60.0)),
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(palla_width, 0.0), "Palla Width", palla_width, offset_mm=-22.0),
            DimensionCallout(Point(palla_width, 0.0), Point(palla_width, lower_length), "Lower Length", lower_length, offset_mm=24.0),
        ],
        notes="Each leg has 1 center palla flanked by 2 flared kali panels.",
    )

    # 3. Flared Kali Panel (Cut 4 — 2 per leg)
    # Total top gher per leg = (belt_half_width) * pleat_ratio; subtract palla_width, split across 2 kalis
    target_leg_top = belt_half_width * pleat_ratio
    kali_top_width = max(165.1, min(460.0, (target_leg_top - palla_width) / 2.0))
    kali_bottom_width = 38.1  # 1.5 in flare base joining at poncha
    # Crotch / Aasan drop inside lower section (total aasan = crotch_depth + 50 mm comfort - belt_height)
    aasan_lower = max(203.2, min(292.1, (crotch_depth + 63.5) - belt_finished_height))

    kali_edges = [
        EdgeSpec("kali_top", (Point(0.0, 0.0), Point(kali_top_width, 0.0)), allowance_mm=12.7),
        EdgeSpec("kali_crotch", (Point(kali_top_width, 0.0), Point(kali_top_width, aasan_lower)), allowance_mm=19.05),
        EdgeSpec("kali_inseam", (Point(kali_top_width, aasan_lower), Point(kali_bottom_width, lower_length)), allowance_mm=25.4),
        EdgeSpec("kali_hem", (Point(kali_bottom_width, lower_length), Point(0.0, lower_length)), allowance_mm=38.1),
        EdgeSpec("kali_straight_join", (Point(0.0, lower_length), Point(0.0, 0.0)), allowance_mm=12.7),
    ]
    kali_sew, kali_cut = build_sew_and_cut_polygons(kali_edges)
    kali_piece = PatternPiece(
        piece_code="salwar_kali",
        name="Flared Kali Panel",
        fabric_role="main",
        cut_quantity=4,
        cut_on_fold=False,
        mirror_pair=True,
        allowed_rotations=(0, 180),
        edges=kali_edges,
        sew_polygon=kali_sew,
        cut_polygon=kali_cut,
        grainline=(Point(kali_top_width * 0.28, 60.0), Point(kali_top_width * 0.28, lower_length - 60.0)),
        notches=[
            Notch(kali_top_width, aasan_lower, "Crotch Point (Aasan)", count=1),
        ],
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(kali_top_width, 0.0), "Kali Top Gher", kali_top_width, offset_mm=-24.0),
            DimensionCallout(Point(kali_top_width, 0.0), Point(kali_top_width, aasan_lower), "Lower Aasan", aasan_lower, offset_mm=24.0),
            DimensionCallout(Point(0.0, 0.0), Point(0.0, lower_length), "Straight Join", lower_length, offset_mm=-28.0),
        ],
        notes="Cut 4 panels (often cut in interlocking inverted pairs on folded cloth to minimize wastage).",
    )

    # 4. Poncha Buckram Interfacing Strip (Cut 2)
    poncha_strip_len = poncha_flat * 2.0 + 38.1
    poncha_strip_h = 50.8  # 2 in crisp ankle cuff
    poncha_edges = [
        EdgeSpec("top", (Point(0.0, 0.0), Point(poncha_strip_len, 0.0)), allowance_mm=12.7),
        EdgeSpec("right", (Point(poncha_strip_len, 0.0), Point(poncha_strip_len, poncha_strip_h)), allowance_mm=12.7),
        EdgeSpec("bottom", (Point(poncha_strip_len, poncha_strip_h), Point(0.0, poncha_strip_h)), allowance_mm=12.7),
        EdgeSpec("left", (Point(0.0, poncha_strip_h), Point(0.0, 0.0)), allowance_mm=12.7),
    ]
    poncha_sew, poncha_cut = build_sew_and_cut_polygons(poncha_edges)
    poncha_piece = PatternPiece(
        piece_code="poncha_strip",
        name="Poncha (Ankle Cuff) Strip",
        fabric_role="interfacing",
        cut_quantity=2,
        cut_on_fold=False,
        mirror_pair=False,
        allowed_rotations=(0, 90, 180),
        edges=poncha_edges,
        sew_polygon=poncha_sew,
        cut_polygon=poncha_cut,
        grainline=(Point(35.0, poncha_strip_h / 2.0), Point(poncha_strip_len - 35.0, poncha_strip_h / 2.0)),
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(poncha_strip_len, 0.0), "Poncha Length", poncha_strip_len, offset_mm=-18.0),
        ],
        notes="Cut from medium canvas/buckram + matching cloth facing for crisp decorative mohri stitching.",
    )

    pieces = [belt_piece, palla_piece, kali_piece, poncha_piece]
    seams = [
        StitchingSeam(
            "Kali Straight Edge to Palla Side",
            "salwar_kali",
            ("kali_straight_join",),
            "salwar_palla",
            ("palla_left_seam",),
            -1.0,
            1.0,
        ),
    ]

    # Pleat instructions math
    actual_leg_top = palla_width + 2.0 * kali_top_width
    excess_to_pleat = max(0.0, actual_leg_top - belt_half_width)
    pleat_depth_mm = 38.1  # 1.5 in deep pleats
    approx_pleats_per_side = max(4, round(excess_to_pleat / (pleat_depth_mm * 2.0)))

    formula_audit = [
        FormulaAuditItem(
            "Waist Belt Half-Width",
            "(hip + drawstring_ease) / 2",
            belt_half_width,
            f"Hip {fmt_mm(hip, unit_display)} + {fmt_mm(max(belt_ease, 101.6), unit_display)} ease (waist {fmt_mm(waist, unit_display)} gathers with nada/drawstring).",
        ),
        FormulaAuditItem(
            "Lower Salwar Length (Below Belt)",
            "salwar_length - belt_finished_height",
            lower_length,
            f"Total length {fmt_mm(salwar_length, unit_display)} minus {fmt_mm(belt_finished_height, unit_display)} belt.",
        ),
        FormulaAuditItem(
            "Kali Top Gher Width",
            "(belt_half_width * pleat_ratio - palla_width) / 2",
            kali_top_width,
            f"Pleat fullness ratio {pleat_ratio}x ({pleat_style.replace('_', ' ')}) yields ~{approx_pleats_per_side} pleats per front side.",
        ),
        FormulaAuditItem(
            "Lower Crotch (Aasan)",
            "(crotch_depth + 63.5 mm) - belt_finished_height",
            aasan_lower,
            f"Total seated crotch depth {fmt_mm(belt_finished_height + aasan_lower, unit_display)} including belt.",
        ),
        FormulaAuditItem(
            "Finished Flat Poncha (Ankle Opening)",
            "ankle / 2 + 50.8 mm",
            poncha_flat,
            f"Circumference {fmt_mm(poncha_flat * 2.0, unit_display)} around ankle.",
        ),
    ]

    chalk_steps = [
        ChalkMarkingStep(
            1,
            "Waist Belt",
            "Cut Belt rectangle from top end of raw cloth",
            belt_finished_height + nefa_fold + 12.7,
            f"Cut height {fmt_mm(belt_finished_height + nefa_fold + 12.7, unit_display)} × full width {fmt_mm(belt_half_width * 2.0 + 25.4, unit_display)}.",
        ),
        ChalkMarkingStep(
            2,
            "Center Leg Panels (2 Pallas)",
            "Fold cloth lengthwise and mark 2 rectangular leg panels",
            lower_length + 50.8,
            f"Width {fmt_mm(palla_width + 25.4, unit_display)} × length {fmt_mm(lower_length + 50.8, unit_display)} (cut 2).",
        ),
        ChalkMarkingStep(
            3,
            "4 Flared Kali Panels",
            "Fold remaining cloth lengthwise; mark inverted pairs to save fabric",
            aasan_lower,
            f"Mark Aasan {fmt_mm(aasan_lower, unit_display)} on opposite corners, join diagonally across lower length {fmt_mm(lower_length + 50.8, unit_display)} to cut 4 kalis cleanly.",
        ),
        ChalkMarkingStep(
            4,
            "Pleating Math",
            "Gather top edge to match Waist Belt before stitching",
            excess_to_pleat,
            f"Fold ~{approx_pleats_per_side} knife pleats ({fmt_mm(pleat_depth_mm, unit_display)} each) facing center-front on each side to reduce {fmt_mm(actual_leg_top, unit_display)} down to {fmt_mm(belt_half_width, unit_display)}.",
        ),
    ]

    qc = validate_pattern_qc(pieces, seams)

    return DraftedPattern(
        garment_code=garment_code,
        garment_name=garment_name,
        formula_version="1.0.0",
        method_reference="Classic Punjabi Belt-and-Kali Salwar Drafting System (ITI Cutting & Sewing)",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=dict(measurements_mm),
        ease_applied_mm={"hip_belt_ease": max(belt_ease, 101.6), "pleat_ratio": pleat_ratio},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=formula_audit,
        chalk_steps=chalk_steps,
        qc_report=qc,
        extra_metadata={
            "pleat_ratio": pleat_ratio,
            "approx_pleats_per_side": approx_pleats_per_side,
            "belt_finished_height_mm": belt_finished_height,
            "poncha_flat_mm": round(poncha_flat, 2),
        },
    )


def draft_simple_salwar(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    return _draft_salwar_common(
        garment_code="simple_salwar",
        garment_name="Simple Punjabi Salwar",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        default_pleat_style="simple",
    )


def draft_patiala_salwar(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    patiala_opts = DesignOptions(**{**options.__dict__, "pleat_style": "full_patiala" if options.pleat_style == "simple" else options.pleat_style})
    return _draft_salwar_common(
        garment_code="patiala_salwar",
        garment_name="Patiala Salwar",
        measurements_mm=measurements_mm,
        options=patiala_opts,
        unit_display=unit_display,
        default_pleat_style="full_patiala",
    )
