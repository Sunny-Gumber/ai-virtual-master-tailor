# SPDX-License-Identifier: LGPL-3.0-or-later
"""Indian Straight-Cut Kurti and A-Line Kurti parametric drafting blocks.

Documented Method Reference:
  ITI Dress Making / Classic Indian Master Tailor Kameez Drafting System
  (Quarter-body drafting on center fold, deep-back-neck shoulder reduction,
  distinct front vs. back armhole scoop, and balanced A-line side-hem lift).
"""

from __future__ import annotations

import math

from navic_patterns.blocks.sleeve import (
    draft_matched_sleeve,
    draft_neck_facing,
    resolve_sleeve_length_mm,
)
from navic_patterns.geometry import (
    DimensionCallout,
    EdgeSpec,
    Notch,
    Point,
    UnitCode,
    build_sew_and_cut_polygons,
    fmt_mm,
    neckline_curve,
    sample_cubic_bezier,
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

FIT_EASE_PROFILES_MM: dict[str, dict[str, float]] = {
    "snug": {"bust": 38.1, "waist": 38.1, "hip": 38.1, "arm": 25.4},
    "fitted": {"bust": 50.8, "waist": 50.8, "hip": 50.8, "arm": 31.8},
    "regular": {"bust": 76.2, "waist": 63.5, "hip": 63.5, "arm": 38.1},
    "comfort": {"bust": 101.6, "waist": 88.9, "hip": 88.9, "arm": 44.5},
    "loose": {"bust": 127.0, "waist": 114.3, "hip": 114.3, "arm": 50.8},
}

FLARE_PER_QUARTER_MM: dict[str, float] = {
    "subtle": 76.2,  # +3 in per quarter (+12 in total hem flare)
    "classic": 127.0,  # +5 in per quarter (+20 in total hem flare)
    "generous": 177.8,  # +7 in per quarter (+28 in total hem flare)
}


def _draft_kurti_common(
    *,
    garment_code: str,
    garment_name: str,
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode,
    is_a_line: bool,
) -> DraftedPattern:
    bust = measurements_mm["bust"]
    waist = measurements_mm["waist"]
    hip = measurements_mm["hip"]
    shoulder = measurements_mm["shoulder_width"]
    kurti_length = measurements_mm["kurti_length"]
    front_neck_depth = measurements_mm.get("front_neck_depth", 165.1)  # 6.5 in default
    back_neck_depth = measurements_mm.get("back_neck_depth", 127.0)  # 5.0 in default
    upper_arm = measurements_mm.get("upper_arm", bust * 0.33)
    height = measurements_mm.get("height")
    wrist = measurements_mm.get("wrist")
    measured_sleeve_len = measurements_mm.get("sleeve_length")

    # Resolve wearing ease (user overrides take priority over fit profile defaults)
    profile = FIT_EASE_PROFILES_MM.get(options.fit_profile, FIT_EASE_PROFILES_MM["regular"])
    bust_ease = measurements_mm.get("bust_wearing_ease", profile["bust"]) + measurements_mm.get(
        "bust_design_ease", 0.0
    )
    waist_ease = measurements_mm.get("waist_wearing_ease", profile["waist"]) + measurements_mm.get(
        "waist_design_ease", 0.0
    )
    hip_ease = measurements_mm.get("hip_wearing_ease", profile["hip"])
    arm_ease = measurements_mm.get("upper_arm_wearing_ease", profile["arm"])

    # Classic Indian deep-back-neck shoulder reduction to prevent shoulder slipping
    back_neck_reduction = 0.0
    if options.back_neckline != "boat" and back_neck_depth > 165.1:
        excess_in = (back_neck_depth - 165.1) / 25.4
        back_neck_reduction = min(25.4, round(excess_in * 6.35, 2))

    half_shoulder = max(130.0, (shoulder / 2.0) - back_neck_reduction)
    shoulder_slope = 19.05  # 0.75 in

    # Neckline width
    if options.neckline == "boat":
        neck_width = min(half_shoulder - 31.75, max(88.9, bust / 9.0))
        front_neck_eff = min(front_neck_depth, 108.0)  # Boat neck max ~4.25 in deep
    else:
        neck_width = min(half_shoulder - 38.1, max(63.5, bust / 12.0 + 3.0))
        front_neck_eff = min(front_neck_depth, 241.3)

    # Vertical reference drops from High Point Shoulder (HPS)
    armhole_depth = max(158.0, min(235.0, (bust / 6.0) + 38.1))
    waist_drop = max(330.0, min(420.0, (height * 0.235) if height else 368.3))  # ~14.5 in
    hip_drop = min(kurti_length - 120.0, waist_drop + options.slit_from_waist_mm)  # ~21.5 in

    q_bust = (bust + bust_ease) / 4.0
    q_waist = (waist + waist_ease) / 4.0
    q_hip = (hip + hip_ease) / 4.0

    if is_a_line:
        flare_add = measurements_mm.get("hip_design_ease", 0.0) / 4.0
        if flare_add < 25.0:
            flare_add = FLARE_PER_QUARTER_MM.get(options.flare_level, 127.0)
        q_hem = max(q_hip + flare_add, q_bust + 76.2)
        # Balanced side-hem lift so A-line corners never sag on the body
        side_run = max(0.0, q_hem - q_waist)
        side_drop = kurti_length - waist_drop
        hyp = math.hypot(side_run, side_drop)
        hem_lift = min(38.1, max(12.7, round((hyp - side_drop) * 0.85, 2)))
    else:
        q_hem = q_hip + 12.7  # +0.5 in gentle straight hang
        hem_lift = 0.0

    def build_bodice_piece(*, is_front: bool) -> PatternPiece:
        code = "front_bodice" if is_front else "back_bodice"
        title = (
            f"{'Front' if is_front else 'Back'} {'A-Line ' if is_a_line else ''}Kurti"
        )
        neck_d = front_neck_eff if is_front else min(back_neck_depth, 260.0)
        neck_style = options.neckline if is_front else options.back_neckline

        p_hps = Point(neck_width, 0.0)
        p_sh = Point(half_shoulder, shoulder_slope)
        p_bust = Point(q_bust, armhole_depth)
        p_waist = Point(q_waist, waist_drop)
        p_hip = Point(q_hip, hip_drop)
        p_hem_side = Point(q_hem, kurti_length - hem_lift)
        p_hem_cf = Point(0.0, kurti_length)

        # Front armhole scoops 14 mm inward at across-chest; back armhole stays fuller
        scoop = 14.0 if is_front else 0.0
        armhole_pts = sample_cubic_bezier(
            p_sh,
            Point(half_shoulder - scoop, shoulder_slope + (armhole_depth - shoulder_slope) * 0.56),
            Point(half_shoulder - scoop + (q_bust - half_shoulder) * 0.28, armhole_depth),
            p_bust,
            steps=32,
        )

        # Smooth side seam (bust -> waist -> hip -> hem)
        if is_a_line:
            upper_side = sample_cubic_bezier(
                p_bust,
                Point(q_bust - (q_bust - q_waist) * 0.35, armhole_depth + (waist_drop - armhole_depth) * 0.45),
                Point(q_waist + (q_bust - q_waist) * 0.15, waist_drop - (waist_drop - armhole_depth) * 0.25),
                p_waist,
                steps=18,
            )
            lower_side = sample_cubic_bezier(
                p_waist,
                Point(q_hip, hip_drop),
                Point(q_hip + (q_hem - q_hip) * 0.55, hip_drop + (kurti_length - hip_drop) * 0.52),
                p_hem_side,
                steps=24,
            )
            side_pts = upper_side + lower_side[1:]
            hem_pts = sample_cubic_bezier(
                p_hem_side,
                Point(q_hem * 0.62, kurti_length - hem_lift * 0.2),
                Point(q_hem * 0.28, kurti_length),
                p_hem_cf,
                steps=20,
            )
        else:
            s1 = sample_cubic_bezier(
                p_bust,
                Point(q_bust, armhole_depth + (waist_drop - armhole_depth) * 0.35),
                Point(q_waist, waist_drop - (waist_drop - armhole_depth) * 0.35),
                p_waist,
                steps=16,
            )
            s2 = sample_cubic_bezier(
                p_waist,
                Point(q_waist, waist_drop + (hip_drop - waist_drop) * 0.35),
                Point(q_hip, hip_drop - (hip_drop - waist_drop) * 0.35),
                p_hip,
                steps=16,
            )
            side_pts = s1 + s2[1:] + (p_hem_side,)
            hem_pts = (p_hem_side, p_hem_cf)

        neck_pts_top_to_cf = neckline_curve(neck_width, neck_d, style=neck_style)
        # Closed clockwise order: center_fold (bottom->neck_cf) -> neckline (neck_cf->hps) -> shoulder -> armhole -> side_seam -> hem
        edges = [
            EdgeSpec(
                "center_fold",
                (p_hem_cf, neck_pts_top_to_cf[-1]),
                allowance_mm=0.0,
                is_fold=True,
            ),
            EdgeSpec(
                "neckline",
                tuple(reversed(neck_pts_top_to_cf)),
                allowance_mm=9.5,  # 3/8 in neckline turn
            ),
            EdgeSpec(
                "shoulder",
                (p_hps, p_sh),
                allowance_mm=options.standard_seam_allowance_mm,
            ),
            EdgeSpec(
                "armhole",
                armhole_pts,
                allowance_mm=options.standard_seam_allowance_mm,
            ),
            EdgeSpec(
                "side_seam",
                side_pts,
                allowance_mm=options.side_seam_allowance_mm,
            ),
            EdgeSpec(
                "hem",
                hem_pts,
                allowance_mm=options.hem_allowance_mm,
            ),
        ]
        sew_poly, cut_poly = build_sew_and_cut_polygons(edges)

        notches = [
            Notch(armhole_pts[16].x, armhole_pts[16].y, "Front Armhole (1)" if is_front else "Back Armhole (2)", count=1 if is_front else 2),
            Notch(p_waist.x, p_waist.y, "Waist", count=1),
        ]
        if not is_a_line:
            notches.append(Notch(p_hip.x, p_hip.y, "Chalk / Slit Start", count=1))

        callouts = [
            DimensionCallout(Point(0.0, 0.0), Point(half_shoulder, 0.0), "1/2 Shoulder", half_shoulder, offset_mm=-24.0),
            DimensionCallout(Point(0.0, armhole_depth), p_bust, "1/4 Bust + Ease", q_bust, offset_mm=16.0),
            DimensionCallout(Point(0.0, waist_drop), p_waist, "1/4 Waist + Ease", q_waist, offset_mm=16.0),
            DimensionCallout(Point(0.0, kurti_length), Point(q_hem, kurti_length), "1/4 Hem Width", q_hem, offset_mm=24.0),
            DimensionCallout(Point(0.0, 0.0), p_hem_cf, "Kurti Length", kurti_length, offset_mm=-44.0),
        ]

        return PatternPiece(
            piece_code=code,
            name=title,
            fabric_role="main",
            cut_quantity=1,
            cut_on_fold=True,
            mirror_pair=False,
            allowed_rotations=(0, 180),
            edges=edges,
            sew_polygon=sew_poly,
            cut_polygon=cut_poly,
            grainline=(Point(q_bust * 0.42, armhole_depth + 40.0), Point(q_bust * 0.42, kurti_length - 90.0)),
            notches=notches,
            callouts=callouts,
            notes=(
                f"Side seam allowance {fmt_mm(options.side_seam_allowance_mm, unit_display)} "
                f"included for future alterations; hem fold {fmt_mm(options.hem_allowance_mm, unit_display)}."
            ),
        )

    front = build_bodice_piece(is_front=True)
    back = build_bodice_piece(is_front=False)

    pieces: list[PatternPiece] = [front, back]
    seams: list[StitchingSeam] = [
        StitchingSeam("Shoulder Seam", "front_bodice", ("shoulder",), "back_bodice", ("shoulder",), -1.5, 1.5),
        StitchingSeam("Side Seam", "front_bodice", ("side_seam",), "back_bodice", ("side_seam",), -2.0, 2.0),
    ]

    # Add matched sleeve if not sleeveless
    sleeve_len = resolve_sleeve_length_mm(options.sleeve_style, measured_sleeve_len)
    front_ah_arc = front.edge_by_name("armhole").length_mm  # type: ignore[union-attr]
    back_ah_arc = back.edge_by_name("armhole").length_mm  # type: ignore[union-attr]
    if sleeve_len is not None:
        sleeve = draft_matched_sleeve(
            front_armhole_arc_mm=front_ah_arc,
            back_armhole_arc_mm=back_ah_arc,
            upper_arm_mm=upper_arm,
            sleeve_length_mm=sleeve_len,
            wrist_mm=wrist,
            options=options,
            bicep_ease_mm=arm_ease,
            target_cap_ease_mm=22.0,
        )
        pieces.append(sleeve)
        # QC check comparing sleeve cap against combined front + back armhole
        seams.append(
            StitchingSeam(
                "Sleeve Cap to Front+Back Armhole",
                "sleeve",
                ("sleeve_cap",),
                "front_bodice",
                ("armhole",),
                expected_ease_min_mm=back_ah_arc + 10.0,
                expected_ease_max_mm=back_ah_arc + 38.0,
            )
        )

    # Front & Back shaped neck facings
    front_neck_pts = neckline_curve(neck_width, front_neck_eff, style=options.neckline)
    back_neck_pts = neckline_curve(neck_width, min(back_neck_depth, 260.0), style=options.back_neckline)
    pieces.append(
        draft_neck_facing(
            piece_code="front_neck_facing",
            piece_name="Front Neck Facing",
            neck_curve_pts=front_neck_pts,
        )
    )
    pieces.append(
        draft_neck_facing(
            piece_code="back_neck_facing",
            piece_name="Back Neck Facing",
            neck_curve_pts=back_neck_pts,
        )
    )

    # Optional lining (astar) copies for front & back bodice
    if options.include_lining:
        for base_p, code, lbl in [
            (front, "front_lining", "Front Kurti Lining (Astar)"),
            (back, "back_lining", "Back Kurti Lining (Astar)"),
        ]:
            pieces.append(
                PatternPiece(
                    piece_code=code,
                    name=lbl,
                    fabric_role="lining",
                    cut_quantity=1,
                    cut_on_fold=True,
                    mirror_pair=False,
                    allowed_rotations=(0, 180),
                    edges=base_p.edges,
                    sew_polygon=base_p.sew_polygon,
                    cut_polygon=base_p.cut_polygon,
                    grainline=base_p.grainline,
                    notches=base_p.notches,
                    callouts=base_p.callouts,
                    notes="Cut 1 inch shorter at bottom hem so lining stays hidden beneath main fabric.",
                )
            )

    formula_audit = [
        FormulaAuditItem(
            "Half Shoulder (Teera / 2)",
            "shoulder_width / 2 - deep_back_neck_reduction",
            half_shoulder,
            f"Reduced by {fmt_mm(back_neck_reduction, unit_display)} for back neck depth {fmt_mm(back_neck_depth, unit_display)}.",
        ),
        FormulaAuditItem(
            "Armhole Depth (Muddha)",
            "clamp(bust / 6 + 38.1 mm, 158 mm, 235 mm)",
            armhole_depth,
            f"Front armhole arc {fmt_mm(front_ah_arc, unit_display)}, Back armhole arc {fmt_mm(back_ah_arc, unit_display)}.",
        ),
        FormulaAuditItem(
            "Quarter Bust (Finished)",
            "(bust + bust_ease) / 4",
            q_bust,
            f"Body bust {fmt_mm(bust, unit_display)} + {fmt_mm(bust_ease, unit_display)} ease.",
        ),
        FormulaAuditItem(
            "Quarter Waist (Finished)",
            "(waist + waist_ease) / 4",
            q_waist,
            f"Body waist {fmt_mm(waist, unit_display)} + {fmt_mm(waist_ease, unit_display)} ease at {fmt_mm(waist_drop, unit_display)} drop.",
        ),
        FormulaAuditItem(
            "Quarter Hip (Finished)",
            "(hip + hip_ease) / 4",
            q_hip,
            f"Body hip {fmt_mm(hip, unit_display)} + {fmt_mm(hip_ease, unit_display)} ease at {fmt_mm(hip_drop, unit_display)} drop.",
        ),
        FormulaAuditItem(
            "Quarter Hem Width",
            "quarter_hip + flare_per_quarter" if is_a_line else "quarter_hip + 12.7 mm",
            q_hem,
            (
                f"A-line flare with {fmt_mm(hem_lift, unit_display)} balanced corner lift so sides hang level."
                if is_a_line
                else "Straight-cut hem with side slits starting at hip mark."
            ),
        ),
    ]

    chalk_steps = [
        ChalkMarkingStep(
            1,
            "Front & Back Kurti",
            "Fold cloth lengthwise so folded width >= quarter hem + side allowance",
            q_hem + options.side_seam_allowance_mm,
            f"Keep the fold edge on your left. Verify folded cloth width is at least {fmt_mm(q_hem + options.side_seam_allowance_mm, unit_display)}.",
        ),
        ChalkMarkingStep(
            2,
            "Front & Back Kurti",
            "Mark Total Cutting Length from top straight edge",
            kurti_length + options.standard_seam_allowance_mm + options.hem_allowance_mm,
            f"Finished length {fmt_mm(kurti_length, unit_display)} + {fmt_mm(options.standard_seam_allowance_mm, unit_display)} top shoulder + {fmt_mm(options.hem_allowance_mm, unit_display)} bottom hem fold.",
        ),
        ChalkMarkingStep(
            3,
            "Front & Back Kurti",
            "Draw 3 horizontal lines down from top shoulder line",
            armhole_depth,
            f"Chest line at {fmt_mm(armhole_depth, unit_display)}, Waist line at {fmt_mm(waist_drop, unit_display)}, Hip/Slit line at {fmt_mm(hip_drop, unit_display)}.",
        ),
        ChalkMarkingStep(
            4,
            "Front & Back Kurti",
            "Mark Half-Shoulder & Shoulder Slope from center fold",
            half_shoulder,
            f"Mark {fmt_mm(half_shoulder, unit_display)} across top, drop {fmt_mm(shoulder_slope, unit_display)} at outer tip, connect to neck width {fmt_mm(neck_width, unit_display)}.",
        ),
        ChalkMarkingStep(
            5,
            "Front & Back Kurti",
            "Mark Quarter Bust, Waist, Hip & Hem widths from fold",
            q_bust,
            f"Bust: {fmt_mm(q_bust, unit_display)}, Waist: {fmt_mm(q_waist, unit_display)}, Hip: {fmt_mm(q_hip, unit_display)}, Hem: {fmt_mm(q_hem, unit_display)}. Add {fmt_mm(options.side_seam_allowance_mm, unit_display)} outer cutting margin.",
        ),
        ChalkMarkingStep(
            6,
            "Front Armhole Scoop",
            "Cut Back & Front together along back armhole first, then separate",
            14.0,
            f"Remove back piece, scoop front armhole {fmt_mm(14.0, unit_display)} deeper inward at mid-chest so front sleeves never crease.",
        ),
    ]
    if sleeve_len is not None:
        chalk_steps.append(
            ChalkMarkingStep(
                7,
                "Set-In Sleeve (2 layers)",
                "Fold remaining cloth into 4 layers for both sleeves",
                sleeve_len + options.hem_allowance_mm + options.standard_seam_allowance_mm,
                f"Mark finished sleeve length {fmt_mm(sleeve_len, unit_display)} + {fmt_mm(options.hem_allowance_mm, unit_display)} hem fold; scoop front sleeve cap slightly deeper than back.",
            )
        )

    qc = validate_pattern_qc(pieces, seams)

    return DraftedPattern(
        garment_code=garment_code,
        garment_name=garment_name,
        formula_version="1.0.0",
        method_reference="ITI Dress Making & Classic Indian Master Tailor Kameez Block",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=dict(measurements_mm),
        ease_applied_mm={"bust": bust_ease, "waist": waist_ease, "hip": hip_ease, "upper_arm": arm_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=formula_audit,
        chalk_steps=chalk_steps,
        qc_report=qc,
        extra_metadata={
            "armhole_total_arc_mm": round(front_ah_arc + back_ah_arc, 2),
            "hip_drop_mm": round(hip_drop, 2),
            "waist_drop_mm": round(waist_drop, 2),
            "hem_lift_mm": round(hem_lift, 2),
            "is_a_line": is_a_line,
            "has_sleeves": sleeve_len is not None,
        },
    )


def draft_straight_kurti(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    return _draft_kurti_common(
        garment_code="straight_kurti",
        garment_name="Straight-Cut Kurti",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        is_a_line=False,
    )


def draft_a_line_kurti(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    return _draft_kurti_common(
        garment_code="a_line_kurti",
        garment_name="A-Line Kurti",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        is_a_line=True,
    )
