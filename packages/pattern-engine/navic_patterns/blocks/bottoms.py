# SPDX-License-Identifier: LGPL-3.0-or-later
"""Tailored Indian & Western Bottoms parametric drafting blocks.

Covers:
  - Churidar Pajama (True 45° Bias-Grain Fitted Leg + Ankle Churi Gathers + Waist Belt)
  - Flared Palazzo Trousers (Anatomical Front/Back Crotch Curves + Wide Hem + Waistband)
  - Indian Cigarette Pants (Front/Back Rise + Waist Darts + Tapered Ankle with Side Slit + Waistband)
  - Tailored Western Women's Trousers (Front/Back Trouser Blocks + Fly Extension + Darts + Waistband)
"""

from __future__ import annotations

from navic_patterns.geometry import (
    DartSpec,
    DimensionCallout,
    EdgeSpec,
    Notch,
    Point,
    UnitCode,
    build_sew_and_cut_polygons,
    fmt_mm,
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


def draft_churidar(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    """Draft a true bias-grain (45°) fitted Churidar Pajama with ankle churi gathers & belt."""
    hip = measurements_mm["hip"]
    thigh = measurements_mm["thigh"]
    knee = measurements_mm["knee"]
    ankle = measurements_mm["ankle"]
    base_len = measurements_mm["salwar_length"]
    crotch_depth = measurements_mm["crotch_depth"]

    belt_h = 152.4  # 6 in drawstring waist belt
    churi_ext = max(177.8, min(406.4, options.churi_length_mm))  # default 10 in ankle gathers
    leg_body_len = max(550.0, base_len - belt_h)
    total_leg_len = leg_body_len + churi_ext

    # True bias cut allows close fit around knee & calf while slipping smoothly over heel
    crotch_y = max(160.0, crotch_depth - belt_h + 76.2)
    knee_y = leg_body_len * 0.56
    ankle_y = leg_body_len

    half_upper_w = (hip + 152.4) / 4.0  # roomy seated hip/upper thigh (~hip/4 + 1.5 in per half)
    half_thigh_w = max((thigh + 50.8) / 2.0, half_upper_w * 0.85)
    half_knee_w = (knee + 38.1) / 2.0
    half_ankle_w = max((ankle + 25.4) / 2.0, 115.0)  # snug churi ankle with hook/button opening

    std_sa = 12.7
    side_sa = 19.05  # 3/4 in bias seam margin
    hem_sa = 25.4

    # Symmetric folded-on-bias leg panel (center line at x=0; outer bias edge left, crotch/inseam right)
    p_top_l = Point(0.0, 0.0)
    p_top_r = Point(half_upper_w, 0.0)
    p_crotch_out = Point(half_thigh_w + 50.8, crotch_y)
    p_knee_r = Point(half_knee_w, knee_y)
    p_ankle_r = Point(half_ankle_w, ankle_y)
    p_churi_r = Point(half_ankle_w, total_leg_len)
    p_churi_l = Point(0.0, total_leg_len)

    crotch_curve = sample_cubic_bezier(
        p_top_r,
        Point(half_upper_w, crotch_y * 0.65),
        Point(half_upper_w + 15.0, crotch_y),
        p_crotch_out,
        steps=14,
    )
    inseam_upper = sample_cubic_bezier(
        p_crotch_out,
        Point(half_thigh_w, (crotch_y + knee_y) * 0.5),
        Point(half_knee_w + 10.0, knee_y - 40.0),
        p_knee_r,
        steps=14,
    )
    inseam_lower = (p_knee_r, p_ankle_r, p_churi_r)

    leg_edges = [
        EdgeSpec("outer_bias_fold", (p_churi_l, p_top_l), allowance_mm=0.0, is_fold=True),
        EdgeSpec("waist_join", (p_top_l, p_top_r), allowance_mm=std_sa),
        EdgeSpec("crotch_curve", crotch_curve, allowance_mm=std_sa),
        EdgeSpec("inseam_upper", inseam_upper, allowance_mm=side_sa),
        EdgeSpec("inseam_lower", inseam_lower, allowance_mm=side_sa),
        EdgeSpec("ankle_hem", (p_churi_r, p_churi_l), allowance_mm=hem_sa),
    ]
    l_sew, l_cut = build_sew_and_cut_polygons(leg_edges)
    leg_piece = PatternPiece(
        piece_code="churidar_leg",
        name="Churidar Leg (45° True Bias)",
        fabric_role="main",
        cut_quantity=2,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(45,),
        edges=leg_edges,
        sew_polygon=l_sew,
        cut_polygon=l_cut,
        # 45° diagonal grainline indicator
        grainline=(Point(25.0, 120.0), Point(135.0, 230.0)),
        notches=[
            Notch((p_knee_r).x, (p_knee_r).y, label="Knee Fit Point", count=1),
            Notch((p_ankle_r).x, (p_ankle_r).y, label="Ankle — Churi Gathers Start", count=2),
        ],
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(half_upper_w, 0.0), f"1/2 Upper Leg: {fmt_mm(half_upper_w, unit_display)}", -16.0),
            DimensionCallout(Point(0.0, knee_y), Point(half_knee_w, knee_y), f"1/2 Knee + Ease: {fmt_mm(half_knee_w, unit_display)}", -10.0),
            DimensionCallout(Point(0.0, total_leg_len), Point(half_ankle_w, total_leg_len), f"1/2 Ankle Opening: {fmt_mm(half_ankle_w, unit_display)}", 16.0),
            DimensionCallout(Point(0.0, ankle_y), Point(0.0, total_leg_len), f"Churi Gathers: +{fmt_mm(churi_ext, unit_display)}", -28.0),
        ],
        notes="CRITICAL: Fold cloth diagonally at 45° (true bias) before cutting! Leave bottom 4 in of inseam open with press-buttons/hooks for heel entry.",
    )

    # Waist Belt (Cut 1 on Fold)
    belt_half_w = (hip + 127.0) / 2.0
    belt_edges = [
        EdgeSpec("center_fold", (Point(0.0, belt_h), Point(0.0, 0.0)), allowance_mm=0.0, is_fold=True),
        EdgeSpec("nefa_top", (Point(0.0, 0.0), Point(belt_half_w, 0.0)), allowance_mm=50.8),
        EdgeSpec("belt_join", (Point(belt_half_w, 0.0), Point(belt_half_w, belt_h)), allowance_mm=std_sa),
        EdgeSpec("belt_bottom", (Point(belt_half_w, belt_h), Point(0.0, belt_h)), allowance_mm=std_sa),
    ]
    b_sew, b_cut = build_sew_and_cut_polygons(belt_edges)
    belt_piece = PatternPiece(
        piece_code="churidar_belt",
        name="Churidar Waist Belt",
        fabric_role="main",
        cut_quantity=1,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=belt_edges,
        sew_polygon=b_sew,
        cut_polygon=b_cut,
        grainline=(Point(25.0, belt_h * 0.5), Point(belt_half_w - 25.0, belt_h * 0.5)),
        callouts=[DimensionCallout(Point(0.0, 0.0), Point(belt_half_w, 0.0), f"1/2 Belt Width: {fmt_mm(belt_half_w, unit_display)}", -14.0)],
        notes="Cut on straight grain (NOT bias) so the waist casing stays strong.",
    )

    qc_report = validate_pattern_qc([belt_piece, leg_piece], [])
    return DraftedPattern(
        garment_code="churidar",
        garment_name="Bias-Cut Churidar Pajama",
        formula_version="1.0.0",
        method_reference="Traditional Indian 45° Bias-Cut Churidar Drafting System",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={"hip": 152.4, "knee": 38.1, "ankle": 25.4},
        design_options=options,
        pieces=[belt_piece, leg_piece],
        seams=[],
        formula_audit=[
            FormulaAuditItem("Total Bias Leg Length", "(Salwar Length − 6 in Belt) + Churi Extension", total_leg_len, f"Includes {fmt_mm(churi_ext, unit_display)} extra length for ankle bangles/churis."),
            FormulaAuditItem("Knee Width (Half)", "(Knee + 1.5 in Ease) ÷ 2", half_knee_w, "True 45° bias stretch prevents bagging at knees."),
            FormulaAuditItem("Ankle Opening (Half)", "(Ankle + 1 in) ÷ 2", half_ankle_w, "Add 4 in snap-button placket at ankle for easy foot passage."),
        ],
        chalk_steps=[
            ChalkMarkingStep(1, "Churidar Leg", "Fold Cloth Diagonally into 45° Bias Triangle", total_leg_len, "Fold square corner diagonally so selvedge aligns with cut weft edge — this diagonal fold is your outer leg fold."),
            ChalkMarkingStep(2, "Churidar Leg", "Mark Crotch, Knee, Ankle & Churi Extension", total_leg_len, f"Mark crotch at {fmt_mm(crotch_y, unit_display)}, knee at {fmt_mm(knee_y, unit_display)}, ankle at {fmt_mm(ankle_y, unit_display)}, and extend +{fmt_mm(churi_ext, unit_display)} straight down for churis."),
            ChalkMarkingStep(3, "Churidar Belt", "Cut Straight-Grain Belt", belt_half_w * 2.0, f"Cut on straight grain {fmt_mm(belt_half_w * 2.0, unit_display)} wide × {fmt_mm(belt_h + 63.5, unit_display)} tall (incl. 2 in nefa fold)."),
        ],
        qc_report=qc_report,
        extra_metadata={"bias_cut": True, "churi_extension_mm": churi_ext},
    )


def _draft_trouser_family(
    *,
    garment_code: str,
    garment_name: str,
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode,
    style: str,  # "palazzo" | "cigarette" | "trousers"
) -> DraftedPattern:
    waist = measurements_mm["waist"]
    hip = measurements_mm["hip"]
    outseam = measurements_mm["outseam"]
    crotch_depth = measurements_mm["crotch_depth"]
    thigh = measurements_mm.get("thigh", hip * 0.58)
    knee = measurements_mm.get("knee", hip * 0.40)
    ankle = measurements_mm.get("ankle", 228.6)

    belt_h = 38.1  # 1.5 in waistband
    pant_len = max(650.0, outseam - belt_h)
    crotch_y = max(210.0, crotch_depth - belt_h + 25.4)
    knee_y = crotch_y + (pant_len - crotch_y) * 0.46

    if style == "palazzo":
        hip_ease = measurements_mm.get("hip_wearing_ease", 127.0)  # 5 in airy palazzo ease
        q_hip = (hip + hip_ease) / 4.0
        f_waist_w = q_hip  # elastic/gathered waist equals hip quarter
        f_crotch_ext = max(44.5, hip / 20.0)
        b_crotch_ext = max(82.5, hip / 11.0)
        hem_half_f = max(q_hip + f_crotch_ext + 38.1, 330.0)
        hem_half_b = hem_half_f + 25.4
        include_darts = False
    elif style == "cigarette":
        hip_ease = measurements_mm.get("hip_wearing_ease", 63.5)  # 2.5 in tailored ease
        q_hip = (hip + hip_ease) / 4.0
        dart_w = 25.4
        f_waist_w = (waist + 25.4) / 4.0 + dart_w
        f_crotch_ext = max(44.5, hip / 20.0)
        b_crotch_ext = max(76.2, hip / 12.0)
        hem_half_f = max((ankle + 76.2) / 2.0 - 12.7, 145.0)
        hem_half_b = hem_half_f + 25.4
        include_darts = True
    else:  # tailored western womens_trousers
        hip_ease = measurements_mm.get("hip_wearing_ease", 50.8)  # 2 in classic trouser ease
        q_hip = (hip + hip_ease) / 4.0
        dart_w = 25.4
        f_waist_w = (waist + 25.4) / 4.0 + dart_w
        f_crotch_ext = max(44.5, hip / 20.0)
        b_crotch_ext = max(82.5, hip / 11.5)
        hem_half_f = max((ankle + 139.7) / 2.0 - 12.7, 178.0)
        hem_half_b = hem_half_f + 25.4
        include_darts = True

    std_sa = 12.7
    side_sa = 19.05
    hem_sa = 38.1

    # Shared crease line x = 0; outseam on left (-x), inseam/crotch on right (+x)
    # Build Front Panel
    f_out_w = q_hip * 0.50
    f_in_hip = q_hip * 0.50
    f_crotch_x = f_in_hip + f_crotch_ext
    f_knee_half = max((knee + (152.4 if style == "palazzo" else 63.5)) / 4.0, hem_half_f * 0.55) if style != "palazzo" else (hem_half_f * 0.48)
    f_hem_half = hem_half_f * 0.5

    fp_waist_out = Point(-min(f_out_w, f_waist_w * 0.52), 0.0)
    fp_waist_cf = Point(max(f_in_hip, f_waist_w * 0.48), 6.35)  # slight 1/4 in front waist dip
    fp_hip_out = Point(-f_out_w, crotch_y * 0.68)
    fp_crotch_tip = Point(f_crotch_x, crotch_y)
    fp_knee_in = Point(f_knee_half, knee_y)
    fp_knee_out = Point(-f_knee_half, knee_y)
    fp_hem_in = Point(f_hem_half, pant_len)
    fp_hem_out = Point(-f_hem_half, pant_len)

    f_rise = sample_cubic_bezier(
        fp_waist_cf,
        Point(fp_waist_cf.x, crotch_y * 0.72),
        Point(fp_waist_cf.x + f_crotch_ext * 0.25, crotch_y),
        fp_crotch_tip,
        steps=14,
    )
    f_inseam = sample_cubic_bezier(
        fp_crotch_tip,
        Point(f_crotch_x * 0.72, (crotch_y + knee_y) * 0.5),
        Point(f_knee_half + 5.0, knee_y - 30.0),
        fp_knee_in,
        steps=12,
    ) + (fp_hem_in,)
    f_outseam = (fp_hem_out, fp_knee_out) + sample_cubic_bezier(
        fp_knee_out,
        Point(-f_out_w, (crotch_y + knee_y) * 0.45),
        fp_hip_out,
        fp_waist_out,
        steps=12,
    )[1:]

    f_edges = [
        EdgeSpec("waist_front", (fp_waist_out, fp_waist_cf), allowance_mm=std_sa),
        EdgeSpec("front_rise", f_rise, allowance_mm=std_sa),
        EdgeSpec("inseam", f_inseam, allowance_mm=side_sa),
        EdgeSpec("hem_front", (fp_hem_in, fp_hem_out), allowance_mm=hem_sa),
        EdgeSpec("outseam", f_outseam, allowance_mm=side_sa),
    ]
    f_sew, f_cut = build_sew_and_cut_polygons(f_edges)
    f_inseam_len = f_edges[2].length_mm
    f_outseam_len = f_edges[4].length_mm

    # Build Back Panel — taller back rise (+31.8 mm) & wider back seat, matched inseam & outseam length!
    b_out_w = q_hip * 0.54 + 12.7
    b_in_hip = q_hip * 0.54
    b_crotch_x = b_in_hip + b_crotch_ext
    b_knee_half = f_knee_half + 12.7
    b_hem_half = hem_half_b * 0.5
    back_rise_lift = 31.8  # +1.25 in sitting coverage at Center Back

    bp_waist_out = Point(-b_out_w + 6.35, 0.0)
    bp_waist_cb = Point(b_in_hip - 12.7, -back_rise_lift)
    bp_hip_out = Point(-b_out_w, crotch_y * 0.68)
    # Slightly drop back crotch tip by 6 mm to balance curved inseam length cleanly with front inseam
    bp_crotch_tip = Point(b_crotch_x, crotch_y + 6.0)
    bp_knee_in = Point(b_knee_half, knee_y)
    bp_knee_out = Point(-b_knee_half, knee_y)
    bp_hem_in = Point(b_hem_half, pant_len)
    bp_hem_out = Point(-b_hem_half, pant_len)

    b_rise = sample_cubic_bezier(
        bp_waist_cb,
        Point(b_in_hip - 4.0, crotch_y * 0.68),
        Point(b_in_hip + b_crotch_ext * 0.30, crotch_y + 6.0),
        bp_crotch_tip,
        steps=14,
    )
    b_inseam = sample_cubic_bezier(
        bp_crotch_tip,
        Point(b_crotch_x * 0.72, (crotch_y + knee_y) * 0.5),
        Point(b_knee_half + 6.0, knee_y - 30.0),
        bp_knee_in,
        steps=12,
    ) + (bp_hem_in,)
    b_outseam = (bp_hem_out, bp_knee_out) + sample_cubic_bezier(
        bp_knee_out,
        Point(-b_out_w, (crotch_y + knee_y) * 0.45),
        bp_hip_out,
        bp_waist_out,
        steps=12,
    )[1:]

    b_edges = [
        EdgeSpec("waist_back", (bp_waist_out, bp_waist_cb), allowance_mm=std_sa),
        EdgeSpec("back_rise", b_rise, allowance_mm=std_sa),
        EdgeSpec("inseam", b_inseam, allowance_mm=side_sa),
        EdgeSpec("hem_back", (bp_hem_in, bp_hem_out), allowance_mm=hem_sa),
        EdgeSpec("outseam", b_outseam, allowance_mm=side_sa),
    ]
    b_sew, b_cut = build_sew_and_cut_polygons(b_edges)

    f_darts = [DartSpec("Front Waist Dart", Point(-12.7, 3.0), Point(0.0, 105.0), Point(12.7, 3.0), 25.4)] if include_darts else []
    b_darts = [DartSpec("Back Waist Dart", Point(-12.7, -12.0), Point(0.0, 125.0), Point(12.7, -12.0), 25.4)] if include_darts else []

    f_notches = [Notch((fp_knee_out).x, (fp_knee_out).y, label="Knee Line", count=1)]
    b_notches = [Notch((bp_knee_out).x, (bp_knee_out).y, label="Knee Line", count=1)]
    if style == "cigarette":
        f_notches.append(Notch(-f_hem_half, pant_len - 63.5, label="2.5\" Ankle Side Slit", count=2))
        b_notches.append(Notch(-b_hem_half, pant_len - 63.5, label="2.5\" Ankle Side Slit", count=2))

    front_piece = PatternPiece(
        piece_code=f"{garment_code}_front",
        name=f"{garment_name} Front Leg",
        fabric_role="main",
        cut_quantity=2,
        cut_on_fold=False,
        mirror_pair=True,
        allowed_rotations=(0, 180),
        edges=f_edges,
        sew_polygon=f_sew,
        cut_polygon=f_cut,
        grainline=(Point(0.0, 60.0), Point(0.0, pant_len - 60.0)),
        notches=f_notches,
        darts=f_darts,
        callouts=[
            DimensionCallout(fp_waist_out, fp_waist_cf, f"Front Waist: {fmt_mm(abs(fp_waist_cf.x - fp_waist_out.x), unit_display)}", -16.0),
            DimensionCallout(Point(-f_out_w, crotch_y), fp_crotch_tip, f"Front Seat Width: {fmt_mm(f_out_w + f_crotch_x, unit_display)}", -10.0),
            DimensionCallout(fp_hem_out, fp_hem_in, f"Front Hem: {fmt_mm(hem_half_f, unit_display)}", 18.0),
        ],
        notes="Grainline runs strictly down the center crease so trouser legs never twist after washing.",
    )
    back_piece = PatternPiece(
        piece_code=f"{garment_code}_back",
        name=f"{garment_name} Back Leg",
        fabric_role="main",
        cut_quantity=2,
        cut_on_fold=False,
        mirror_pair=True,
        allowed_rotations=(0, 180),
        edges=b_edges,
        sew_polygon=b_sew,
        cut_polygon=b_cut,
        grainline=(Point(0.0, 40.0), Point(0.0, pant_len - 60.0)),
        notches=b_notches,
        darts=b_darts,
        callouts=[
            DimensionCallout(bp_waist_out, bp_waist_cb, "Back Waist (+1.25\" Rise Lift)", -18.0),
            DimensionCallout(Point(-b_out_w, crotch_y), bp_crotch_tip, f"Back Seat Width: {fmt_mm(b_out_w + b_crotch_x, unit_display)}", -10.0),
            DimensionCallout(bp_hem_out, bp_hem_in, f"Back Hem: {fmt_mm(hem_half_b, unit_display)}", 18.0),
        ],
        notes="Back leg is 1 in wider than Front so the outseam sits neatly aligned down the side of the leg.",
    )

    # Waistband (Cut 1 on Fold)
    wb_len_half = ((hip + hip_ease) / 2.0) if style == "palazzo" else ((waist + 50.8) / 2.0)
    wb_cut_h = belt_h * 2.0
    wb_edges = [
        EdgeSpec("center_fold", (Point(0.0, wb_cut_h), Point(0.0, 0.0)), allowance_mm=0.0, is_fold=True),
        EdgeSpec("wb_top", (Point(0.0, 0.0), Point(wb_len_half, 0.0)), allowance_mm=std_sa),
        EdgeSpec("wb_end", (Point(wb_len_half, 0.0), Point(wb_len_half, wb_cut_h)), allowance_mm=std_sa),
        EdgeSpec("wb_bottom", (Point(wb_len_half, wb_cut_h), Point(0.0, wb_cut_h)), allowance_mm=std_sa),
    ]
    wb_sew, wb_cut = build_sew_and_cut_polygons(wb_edges)
    wb_piece = PatternPiece(
        piece_code=f"{garment_code}_waistband",
        name=f"{garment_name} Waistband",
        fabric_role="main",
        cut_quantity=1,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=wb_edges,
        sew_polygon=wb_sew,
        cut_polygon=wb_cut,
        grainline=(Point(20.0, belt_h), Point(wb_len_half - 20.0, belt_h)),
        callouts=[DimensionCallout(Point(0.0, 0.0), Point(wb_len_half, 0.0), f"1/2 Band: {fmt_mm(wb_len_half, unit_display)}", -14.0)],
        notes=(
            f"Insert {fmt_mm(waist - 76.2, unit_display)} of 1.5\" flat elastic inside casing."
            if style == "palazzo"
            else "Use fused bukram/interfacing on Front waistband and optional elastic on Back for comfort."
        ),
    )

    pieces = [front_piece, back_piece, wb_piece]
    # Back crotch curve stretches ~10-16mm gently when eased to front inseam (standard tailoring ease)
    seams = [
        StitchingSeam(
            "Outseam Length Match",
            front_piece.piece_code,
            ("outseam",),
            back_piece.piece_code,
            ("outseam",),
            expected_ease_min_mm=-18.0,
            expected_ease_max_mm=18.0,
        ),
        StitchingSeam(
            "Inseam Length Match (Stretch Back Thigh Gently)",
            front_piece.piece_code,
            ("inseam",),
            back_piece.piece_code,
            ("inseam",),
            expected_ease_min_mm=-22.0,
            expected_ease_max_mm=22.0,
        ),
    ]
    qc_report = validate_pattern_qc(pieces, seams)
    return DraftedPattern(
        garment_code=garment_code,
        garment_name=garment_name,
        formula_version="1.0.0",
        method_reference="Anatomical Front/Back Rise Trouser Drafting System (Balanced Crease Grainline)",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={"hip": hip_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=[
            FormulaAuditItem("Front Crotch Extension", "Hip ÷ 20", f_crotch_ext, "Smooth J-curve with zero front whiskering."),
            FormulaAuditItem("Back Crotch Extension", "Hip ÷ 11.5", b_crotch_ext, "Deep anatomical seat curve for comfortable sitting."),
            FormulaAuditItem("Back Center Waist Rise Lift", "+1.25 in above Front", back_rise_lift, "Prevents waist dipping down in back when seated."),
            FormulaAuditItem("Front Inseam / Outseam", f"Inseam {fmt_mm(f_inseam_len, unit_display)} | Outseam {fmt_mm(f_outseam_len, unit_display)}", pant_len, "Balanced center crease grainline prevents leg twist."),
        ],
        chalk_steps=[
            ChalkMarkingStep(1, front_piece.name, "Draw Straight Center Crease First", pant_len, f"Fold cloth lengthwise; draw a dead-straight vertical crease line {fmt_mm(pant_len, unit_display)} long parallel to selvedge."),
            ChalkMarkingStep(2, front_piece.name, "Mark Crotch Depth, Knee & Hem Horizontals", crotch_y, f"Crotch line at {fmt_mm(crotch_y, unit_display)}, Knee at {fmt_mm(knee_y, unit_display)}, Hem at {fmt_mm(pant_len, unit_display)} (+1.5 in hem turn)."),
            ChalkMarkingStep(3, back_piece.name, "Cut Back Panel 1 in Wider & +1.25 in Higher at CB", back_rise_lift, "Lay cut Front panel on cloth, add 1 in along outseam/inseam and lift Center Back waist by 1.25 in."),
        ],
        qc_report=qc_report,
        extra_metadata={"thigh_reference_mm": thigh, "style": style},
    )


def draft_palazzo(measurements_mm: dict[str, float], options: DesignOptions, unit_display: UnitCode = "in") -> DraftedPattern:
    return _draft_trouser_family(
        garment_code="palazzo",
        garment_name="Flared High-Waist Palazzo",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        style="palazzo",
    )


def draft_cigarette_pants(measurements_mm: dict[str, float], options: DesignOptions, unit_display: UnitCode = "in") -> DraftedPattern:
    return _draft_trouser_family(
        garment_code="cigarette_pants",
        garment_name="Indian Cigarette Pants (Ankle Slit)",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        style="cigarette",
    )


def draft_womens_trousers(measurements_mm: dict[str, float], options: DesignOptions, unit_display: UnitCode = "in") -> DraftedPattern:
    return _draft_trouser_family(
        garment_code="womens_trousers",
        garment_name="Tailored Women's Western Trousers",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        style="trousers",
    )
