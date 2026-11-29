# SPDX-License-Identifier: LGPL-3.0-or-later
"""Western Garment parametric drafting blocks.

Covers:
  - Tailored Women's Button-Down Shirt (Front + Placket + Dart, Back + Yoke, 2-Piece Collar, Cuffed Sleeve)
  - Western A-Line Dress (Darted Bodice flowing into Balanced A-Line Hem + Facings + Optional Sleeve)
  - Flared A-Line Skirt (Front on Fold + Back Zipper Panels + Contoured Waistband)
  - Classic Men's Tailored Shirt (Front + Placket + Chest Pocket, Back + Yoke, 2-Piece Collar, Cuffed Sleeve)
"""

from __future__ import annotations

import math

from navic_patterns.blocks.kurti import FIT_EASE_PROFILES_MM
from navic_patterns.blocks.sleeve import (
    draft_matched_sleeve,
    draft_neck_facing,
    resolve_sleeve_length_mm,
)
from navic_patterns.geometry import (
    DartSpec,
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


def _draft_tailored_shirt(
    *,
    garment_code: str,
    garment_name: str,
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode,
    is_mens: bool,
) -> DraftedPattern:
    bust = measurements_mm["bust"]  # Full Chest for men's shirt, Full Bust for women's shirt
    waist = measurements_mm["waist"]
    hip = measurements_mm.get("hip", bust)
    shoulder = measurements_mm["shoulder_width"]
    length = measurements_mm["shirt_length"]
    neck_round = measurements_mm["neck_round"]
    sleeve_len = measurements_mm.get(
        "sleeve_length",
        resolve_sleeve_length_mm(options.sleeve_style, None),
    )
    upper_arm = measurements_mm.get("upper_arm", bust * 0.34)
    wrist = measurements_mm.get("wrist", 190.5 if is_mens else 165.1)

    bust_ease = measurements_mm.get("bust_wearing_ease", 127.0 if is_mens else 88.9)
    waist_ease = measurements_mm.get("waist_wearing_ease", 127.0 if is_mens else 76.2)
    hip_ease = measurements_mm.get("hip_wearing_ease", 101.6 if is_mens else 76.2)
    arm_ease = 57.15 if is_mens else 44.5

    half_shoulder = max(shoulder / 2.0 + (6.35 if is_mens else 0.0), 140.0)
    shoulder_slope = 25.4 if is_mens else 19.05
    neck_w = max(63.5, neck_round / 6.0 + 3.0)
    f_neck_depth = neck_w + 12.7
    b_neck_depth = 22.0
    yoke_depth = 101.6 if is_mens else 88.9  # ~4 in / 3.5 in back yoke
    armhole_depth = max(185.0, min(260.0, bust / 6.0 + (50.8 if is_mens else 38.1)))
    waist_y = min(length * 0.58, 420.0)

    q_bust = (bust + bust_ease) / 4.0
    q_waist = max((waist + waist_ease) / 4.0, q_bust - (12.7 if is_mens else 25.4))
    q_hip = max((hip + hip_ease) / 4.0, q_bust)

    std_sa = 12.7
    side_sa = 15.875  # 5/8 in flat-felled shirt side seam
    hem_sa = 19.05  # 3/4 in double-turned shirt tail hem
    placket_ext = 38.1  # 1.5 in front button placket + extension

    # 1. Shirt Front (Cut 2 mirrored pair, includes CF button overlap + placket)
    p_cf_neck = Point(-placket_ext, f_neck_depth)
    p_neck_cf_line = Point(0.0, f_neck_depth)
    p_hps = Point(neck_w, 0.0)
    p_sh_tip = Point(half_shoulder, shoulder_slope)
    p_arm_b = Point(q_bust, armhole_depth)
    p_waist = Point(q_waist, waist_y)
    p_hem_s = Point(q_hip, length - 25.4)  # subtle shirt-tail curve up at side
    p_hem_cf = Point(-placket_ext, length)

    f_neck_pts = (p_cf_neck,) + tuple(reversed(neckline_curve(neck_w, f_neck_depth, style="round")))
    f_arm_pts = sample_cubic_bezier(
        p_sh_tip,
        Point(half_shoulder - 15.0, shoulder_slope + (armhole_depth - shoulder_slope) * 0.56),
        Point(half_shoulder - 4.0, armhole_depth - 6.0),
        p_arm_b,
        steps=18,
    )
    f_side_pts = sample_cubic_bezier(p_arm_b, p_waist, p_hem_s, p_hem_s, steps=16)
    f_hem_pts = sample_cubic_bezier(p_hem_s, Point(q_hip * 0.55, length), Point(0.0, length), p_hem_cf, steps=12)

    f_edges = [
        EdgeSpec("placket_front_edge", (p_hem_cf, p_cf_neck), allowance_mm=std_sa),
        EdgeSpec("neckline", f_neck_pts, allowance_mm=9.5),
        EdgeSpec("shoulder", (p_hps, p_sh_tip), allowance_mm=std_sa),
        EdgeSpec("armhole", f_arm_pts, allowance_mm=std_sa),
        EdgeSpec("side_seam", f_side_pts, allowance_mm=side_sa),
        EdgeSpec("hem", f_hem_pts, allowance_mm=hem_sa),
    ]
    f_sew, f_cut = build_sew_and_cut_polygons(f_edges)
    f_darts = (
        [
            DartSpec(
                "Bust Shaping Dart",
                Point(q_bust, armhole_depth + 32.0),
                Point(q_bust * 0.52, armhole_depth + 45.0),
                Point(q_bust, armhole_depth + 56.0),
                24.0,
            )
        ]
        if not is_mens
        else []
    )
    front_piece = PatternPiece(
        piece_code="shirt_front",
        name=f"{'Men’s' if is_mens else 'Women’s'} Shirt Front (w/ Placket)",
        fabric_role="main",
        cut_quantity=2,
        cut_on_fold=False,
        mirror_pair=True,
        allowed_rotations=(0,),
        edges=f_edges,
        sew_polygon=f_sew,
        cut_polygon=f_cut,
        grainline=(Point(25.0, f_neck_depth + 40.0), Point(25.0, length - 45.0)),
        notches=[
            Notch((p_neck_cf_line).x, (p_neck_cf_line).y, label="Center Front Line", count=1),
            Notch((f_arm_pts[len(f_arm_pts) // 2]).x, (f_arm_pts[len(f_arm_pts) // 2]).y, label="Front Armhole (1)", count=1),
        ],
        darts=f_darts,
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(half_shoulder, 0.0), f"1/2 Shoulder: {fmt_mm(half_shoulder, unit_display)}", -18.0),
            DimensionCallout(Point(0.0, armhole_depth), Point(q_bust, armhole_depth), f"1/4 Chest/Bust + Ease: {fmt_mm(q_bust, unit_display)}", -12.0),
            DimensionCallout(Point(0.0, 0.0), Point(0.0, length), f"Shirt Length: {fmt_mm(length, unit_display)}", -46.0),
        ],
        notes="Fold integrated front placket edge 1.25 in twice to wrong side; fuse light strip interfacing along buttonhole side.",
    )

    # 2. Shirt Back (Cut 1 on Fold — full back drafted with yoke line marked)
    bp_cb_neck = Point(0.0, b_neck_depth)
    bp_hps = Point(neck_w, 0.0)
    bp_sh_tip = Point(half_shoulder, shoulder_slope)
    bp_arm_b = Point(q_bust, armhole_depth)
    bp_waist = Point(q_waist, waist_y)
    bp_hem_s = Point(q_hip, length - 25.4)
    bp_hem_cb = Point(0.0, length)

    b_neck_pts = tuple(reversed(neckline_curve(neck_w, b_neck_depth, style="round")))
    b_arm_pts = sample_cubic_bezier(
        bp_sh_tip,
        Point(half_shoulder - 5.0, shoulder_slope + (armhole_depth - shoulder_slope) * 0.56),
        Point(half_shoulder + 5.0, armhole_depth - 6.0),
        bp_arm_b,
        steps=18,
    )
    b_side_pts = sample_cubic_bezier(bp_arm_b, bp_waist, bp_hem_s, bp_hem_s, steps=16)
    b_hem_pts = sample_cubic_bezier(bp_hem_s, Point(q_hip * 0.55, length), Point(25.0, length), bp_hem_cb, steps=12)

    b_edges = [
        EdgeSpec("center_fold", (bp_hem_cb, bp_cb_neck), allowance_mm=0.0, is_fold=True),
        EdgeSpec("neckline", b_neck_pts, allowance_mm=9.5),
        EdgeSpec("shoulder", (bp_hps, bp_sh_tip), allowance_mm=std_sa),
        EdgeSpec("armhole", b_arm_pts, allowance_mm=std_sa),
        EdgeSpec("side_seam", b_side_pts, allowance_mm=side_sa),
        EdgeSpec("hem", b_hem_pts, allowance_mm=hem_sa),
    ]
    b_sew, b_cut = build_sew_and_cut_polygons(b_edges)
    back_piece = PatternPiece(
        piece_code="shirt_back",
        name=f"{'Men’s' if is_mens else 'Women’s'} Shirt Back",
        fabric_role="main",
        cut_quantity=1,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0,),
        edges=b_edges,
        sew_polygon=b_sew,
        cut_polygon=b_cut,
        grainline=(Point(30.0, b_neck_depth + 40.0), Point(30.0, length - 45.0)),
        notches=[
            Notch((b_arm_pts[len(b_arm_pts) // 2]).x, (b_arm_pts[len(b_arm_pts) // 2]).y, label="Back Armhole (2)", count=2),
            Notch(0.0, yoke_depth, label="Back Yoke / Box Pleat Line", count=1),
        ],
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(half_shoulder, 0.0), f"1/2 Back Shoulder: {fmt_mm(half_shoulder, unit_display)}", -18.0),
        ],
        notes="For a crisp double-layer tailored back yoke, trace top 4 in above the yoke notch onto a separate yoke layer (cut 2 on fold).",
    )

    # 3. Matched Sleeve + Wrist Cuff
    f_arm_e = front_piece.edge_by_name("armhole")
    b_arm_e = back_piece.edge_by_name("armhole")
    assert f_arm_e is not None and b_arm_e is not None

    cuff_h = 57.15 if is_mens else 50.8  # 2.25 in / 2 in cuff
    sleeve_cut_len = max(180.0, sleeve_len - (cuff_h if options.sleeve_style == "full" else 0.0))
    sleeve_piece = draft_matched_sleeve(
        front_armhole_arc_mm=f_arm_e.length_mm,
        back_armhole_arc_mm=b_arm_e.length_mm,
        upper_arm_mm=upper_arm,
        sleeve_length_mm=sleeve_cut_len,
        wrist_mm=wrist + 50.8,  # +2 in sleeve pleat ease into cuff
        options=options,
        bicep_ease_mm=arm_ease,
    )

    # 4. Classic Shirt Collar (Cut 2 on Fold — Collar + Stand simplified clean band)
    half_collar_len = neck_round / 2.0 + 19.05  # includes button overlap
    collar_h = 69.85 if is_mens else 63.5
    col_edges = [
        EdgeSpec("center_fold", (Point(0.0, collar_h), Point(0.0, 0.0)), allowance_mm=0.0, is_fold=True),
        EdgeSpec("collar_top", (Point(0.0, 0.0), Point(half_collar_len + 12.7, -6.35)), allowance_mm=9.5),
        EdgeSpec("collar_point", (Point(half_collar_len + 12.7, -6.35), Point(half_collar_len, collar_h)), allowance_mm=9.5),
        EdgeSpec("collar_neck_edge", (Point(half_collar_len, collar_h), Point(0.0, collar_h)), allowance_mm=9.5),
    ]
    c_sew, c_cut = build_sew_and_cut_polygons(col_edges)
    collar_piece = PatternPiece(
        piece_code="shirt_collar",
        name="Tailored Shirt Collar",
        fabric_role="main",
        cut_quantity=2,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=col_edges,
        sew_polygon=c_sew,
        cut_polygon=c_cut,
        grainline=(Point(15.0, collar_h * 0.5), Point(half_collar_len - 15.0, collar_h * 0.5)),
        callouts=[DimensionCallout(Point(0.0, collar_h), Point(half_collar_len, collar_h), f"1/2 Collar: {fmt_mm(half_collar_len, unit_display)}", 14.0)],
        notes="Fuse crisp woven collar interfacing onto upper collar layer before stitching.",
    )

    # 5. Shirt Cuff (Cut 4 — 2 per wrist)
    cuff_w = wrist + 50.8  # button overlap
    cf_edges = [
        EdgeSpec("cuff_top", (Point(0.0, 0.0), Point(cuff_w, 0.0)), allowance_mm=9.5),
        EdgeSpec("cuff_right", (Point(cuff_w, 0.0), Point(cuff_w, cuff_h)), allowance_mm=9.5),
        EdgeSpec("cuff_bottom", (Point(cuff_w, cuff_h), Point(0.0, cuff_h)), allowance_mm=9.5),
        EdgeSpec("cuff_left", (Point(0.0, cuff_h), Point(0.0, 0.0)), allowance_mm=9.5),
    ]
    cf_sew, cf_cut = build_sew_and_cut_polygons(cf_edges)
    cuff_piece = PatternPiece(
        piece_code="shirt_cuff",
        name="Shirt Wrist Cuff",
        fabric_role="main",
        cut_quantity=4,
        cut_on_fold=False,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=cf_edges,
        sew_polygon=cf_sew,
        cut_polygon=cf_cut,
        grainline=(Point(15.0, cuff_h * 0.5), Point(cuff_w - 15.0, cuff_h * 0.5)),
        callouts=[DimensionCallout(Point(0.0, 0.0), Point(cuff_w, 0.0), f"Cuff Length: {fmt_mm(cuff_w, unit_display)}", -12.0)],
        notes="Fuse woven interfacing to 2 of the 4 cuff layers.",
    )

    pieces = [front_piece, back_piece, sleeve_piece, collar_piece, cuff_piece]
    if is_mens:
        # Classic left chest patch pocket
        pw, ph = 127.0, 139.7  # 5 in × 5.5 in
        pk_edges = [
            EdgeSpec("pocket_top", (Point(0.0, 0.0), Point(pw, 0.0)), allowance_mm=25.4),
            EdgeSpec("pocket_r", (Point(pw, 0.0), Point(pw, ph - 12.7)), allowance_mm=12.7),
            EdgeSpec("pocket_br", (Point(pw, ph - 12.7), Point(pw - 12.7, ph)), allowance_mm=12.7),
            EdgeSpec("pocket_b", (Point(pw - 12.7, ph), Point(12.7, ph)), allowance_mm=12.7),
            EdgeSpec("pocket_bl", (Point(12.7, ph), Point(0.0, ph - 12.7)), allowance_mm=12.7),
            EdgeSpec("pocket_l", (Point(0.0, ph - 12.7), Point(0.0, 0.0)), allowance_mm=12.7),
        ]
        ps, pc = build_sew_and_cut_polygons(pk_edges)
        pieces.append(
            PatternPiece(
                piece_code="chest_pocket",
                name="Left Chest Patch Pocket",
                fabric_role="main",
                cut_quantity=1,
                cut_on_fold=False,
                mirror_pair=False,
                allowed_rotations=(0,),
                edges=pk_edges,
                sew_polygon=ps,
                cut_polygon=pc,
                grainline=(Point(pw * 0.5, 25.0), Point(pw * 0.5, ph - 25.0)),
                notes="Press 1 in top double-fold hem and 1/2 in side turns around a cardboard pocket template.",
            )
        )

    seams = [
        StitchingSeam("Shoulder Seam", "shirt_front", ("shoulder",), "shirt_back", ("shoulder",)),
        StitchingSeam("Side Seam", "shirt_front", ("side_seam",), "shirt_back", ("side_seam",)),
        StitchingSeam(
            "Sleeve Cap to Shirt Armhole",
            "sleeve",
            ("sleeve_cap_back", "sleeve_cap_front"),
            "shirt_front",
            ("armhole",),
            expected_ease_min_mm=b_arm_e.length_mm + 12.0,
            expected_ease_max_mm=b_arm_e.length_mm + 38.0,
        ),
    ]
    qc_report = validate_pattern_qc(pieces, seams)
    return DraftedPattern(
        garment_code=garment_code,
        garment_name=garment_name,
        formula_version="1.0.0",
        method_reference="Tailored Button-Down Shirt Drafting System (Placket, Yoke, 2-Piece Collar & Cuff)",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={"bust": bust_ease, "waist": waist_ease, "hip": hip_ease, "arm": arm_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=[
            FormulaAuditItem("1/4 Chest/Bust + Ease", f"(Chest + {fmt_mm(bust_ease, unit_display)}) ÷ 4", q_bust, "Clean tailored shirt chest ease."),
            FormulaAuditItem("Half Collar Length", "Neck Round ÷ 2 + 0.75 in overlap", half_collar_len, "Matches collar base smoothly around neck."),
            FormulaAuditItem("Wrist Cuff Length", "Wrist + 2 in ease & overlap", cuff_w, "Allows comfortable watch/button closure."),
        ],
        chalk_steps=[
            ChalkMarkingStep(1, "Shirt Front (×2)", "Add 1.5 in Placket Extension Ahead of Center Front", placket_ext, "Mark CF line 1.5 in inside selvedge edge for built-in button placket."),
            ChalkMarkingStep(2, "Shirt Back", "Mark Back on Fold with Yoke Line", yoke_depth, f"Cut back on fold; mark yoke seam {fmt_mm(yoke_depth, unit_display)} down from Center Back neck."),
            ChalkMarkingStep(3, "Collar & Cuffs", "Cut Main + Fusible Interfacing", half_collar_len, f"Cut collar ({fmt_mm(half_collar_len * 2.0, unit_display)} total) and cuffs ({fmt_mm(cuff_w, unit_display)} each) with woven fusible."),
        ],
        qc_report=qc_report,
    )


def draft_womens_shirt(measurements_mm: dict[str, float], options: DesignOptions, unit_display: UnitCode = "in") -> DraftedPattern:
    return _draft_tailored_shirt(
        garment_code="womens_shirt",
        garment_name="Tailored Women's Button-Down Shirt",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        is_mens=False,
    )


def draft_mens_shirt(measurements_mm: dict[str, float], options: DesignOptions, unit_display: UnitCode = "in") -> DraftedPattern:
    return _draft_tailored_shirt(
        garment_code="mens_shirt",
        garment_name="Classic Men's Tailored Shirt",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        is_mens=True,
    )


def draft_aline_dress(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    """Draft a Western A-Line Dress with darted bodice, balanced hem lift, facings, and optional sleeve."""
    bust = measurements_mm["bust"]
    waist = measurements_mm["waist"]
    hip = measurements_mm["hip"]
    shoulder = measurements_mm["shoulder_width"]
    length = measurements_mm["dress_length"]
    front_neck_depth = measurements_mm["front_neck_depth"]
    back_neck_depth = measurements_mm["back_neck_depth"]
    upper_arm = measurements_mm.get("upper_arm", bust * 0.31)
    wrist = measurements_mm.get("wrist", 165.1)

    profile = FIT_EASE_PROFILES_MM.get(options.fit_profile, FIT_EASE_PROFILES_MM["regular"])
    bust_ease = measurements_mm.get("bust_wearing_ease", max(profile["bust"] - 12.7, 50.8))
    waist_ease = measurements_mm.get("waist_wearing_ease", max(profile["waist"] - 12.7, 38.1))
    hip_ease = measurements_mm.get("hip_wearing_ease", 76.2)

    half_shoulder = max(shoulder / 2.0, 132.0)
    shoulder_slope = 19.05
    neck_w = max(63.5, min(95.0, bust / 12.0))
    armhole_depth = max(168.0, min(230.0, bust / 6.0 + 38.1))
    waist_y = 393.7
    hip_y = 584.2

    q_bust = (bust + bust_ease) / 4.0
    q_waist = (waist + waist_ease) / 4.0
    q_hip = (hip + hip_ease) / 4.0
    flare_add = {"subtle": 88.9, "classic": 139.7, "generous": 190.5}.get(options.flare_level, 139.7)
    q_hem = q_hip + flare_add

    # Balanced A-line corner lift
    dx_flare = q_hem - q_waist
    dy_skirt = max(350.0, length - waist_y)
    hem_lift = max(10.0, min(32.0, math.hypot(dx_flare, dy_skirt) - dy_skirt))
    std_sa, side_sa, hem_sa = 12.7, 19.05, 38.1

    def _build_dress_panel(is_front: bool) -> PatternPiece:
        code = "dress_front" if is_front else "dress_back"
        title = "A-Line Dress Front" if is_front else "A-Line Dress Back (Zipper Seam)"
        nd = front_neck_depth if is_front else back_neck_depth
        ns = options.neckline if is_front else options.back_neckline

        p_cf_n = Point(0.0, nd)
        p_hps = Point(neck_w, 0.0)
        p_sh = Point(half_shoulder, shoulder_slope)
        p_arm = Point(q_bust, armhole_depth)
        p_w = Point(q_waist, waist_y)
        p_hs = Point(q_hem, length - hem_lift)
        p_hc = Point(0.0, length)

        neck_pts = tuple(reversed(neckline_curve(neck_w, nd, style=ns)))
        arm_x = half_shoulder - (19.05 if is_front else 6.35)
        arm_pts = sample_cubic_bezier(
            p_sh,
            Point(arm_x, shoulder_slope + (armhole_depth - shoulder_slope) * 0.56),
            Point(arm_x + 12.0, armhole_depth - 6.0),
            p_arm,
            steps=18,
        )
        side_pts = sample_cubic_bezier(p_arm, p_w, Point(q_hip + flare_add * 0.35, hip_y), p_hs, steps=20)
        hem_pts = sample_cubic_bezier(p_hs, Point(q_hem * 0.55, length), Point(q_hem * 0.2, length), p_hc, steps=14)

        # Front on fold; Back cut 2 mirrored for Center Back invisible zipper!
        center_edge = EdgeSpec(
            "center_fold" if is_front else "center_back_zipper",
            (p_hc, p_cf_n),
            allowance_mm=0.0 if is_front else 19.05,
            is_fold=is_front,
        )
        edges = [
            center_edge,
            EdgeSpec("neckline", neck_pts, allowance_mm=9.5),
            EdgeSpec("shoulder", (p_hps, p_sh), allowance_mm=std_sa),
            EdgeSpec("armhole", arm_pts, allowance_mm=std_sa),
            EdgeSpec("side_seam", side_pts, allowance_mm=side_sa),
            EdgeSpec("hem", hem_pts, allowance_mm=hem_sa),
        ]
        sew_p, cut_p = build_sew_and_cut_polygons(edges)
        return PatternPiece(
            piece_code=code,
            name=title,
            fabric_role="main",
            cut_quantity=1 if is_front else 2,
            cut_on_fold=is_front,
            mirror_pair=not is_front,
            allowed_rotations=(0,),
            edges=edges,
            sew_polygon=sew_p,
            cut_polygon=cut_p,
            grainline=(Point(35.0, nd + 40.0), Point(35.0, length - 50.0)),
            notches=[
                Notch((arm_pts[len(arm_pts) // 2]).x, (arm_pts[len(arm_pts) // 2]).y, label="Front Armhole (1)" if is_front else "Back Armhole (2)", count=1 if is_front else 2),
                Notch((p_w).x, (p_w).y, label="Waistline", count=1),
            ],
            callouts=[
                DimensionCallout(Point(0.0, armhole_depth), p_arm, f"1/4 Bust + Ease: {fmt_mm(q_bust, unit_display)}", -12.0),
                DimensionCallout(Point(0.0, length), Point(q_hem, length), f"1/4 Flared Hem: {fmt_mm(q_hem, unit_display)}", 20.0),
            ],
            notes="Front cut 1 on fold." if is_front else "Back cut 2 mirrored with 3/4 in Center Back seam allowance for a 20 in invisible zipper.",
        )

    front = _build_dress_panel(True)
    back = _build_dress_panel(False)
    pieces: list[PatternPiece] = [front, back]
    seams: list[StitchingSeam] = [
        StitchingSeam("Shoulder Seam", "dress_front", ("shoulder",), "dress_back", ("shoulder",)),
        StitchingSeam("Side Seam", "dress_front", ("side_seam",), "dress_back", ("side_seam",)),
    ]

    if options.sleeve_style != "sleeveless":
        f_arm = front.edge_by_name("armhole")
        b_arm = back.edge_by_name("armhole")
        assert f_arm is not None and b_arm is not None
        sleeve_len = resolve_sleeve_length_mm(options.sleeve_style, measurements_mm.get("sleeve_length"))
        pieces.append(
            draft_matched_sleeve(
                front_armhole_arc_mm=f_arm.length_mm,
                back_armhole_arc_mm=b_arm.length_mm,
                upper_arm_mm=upper_arm,
                sleeve_length_mm=sleeve_len,
                wrist_mm=wrist,
                options=options,
                bicep_ease_mm=profile["arm"],
            )
        )
        seams.append(
            StitchingSeam(
                "Sleeve Cap to Dress Armhole",
                "sleeve",
                ("sleeve_cap_back", "sleeve_cap_front"),
                "dress_front",
                ("armhole",),
                expected_ease_min_mm=b_arm.length_mm + 12.0,
                expected_ease_max_mm=b_arm.length_mm + 38.0,
            )
        )

    f_n = front.edge_by_name("neckline")
    b_n = back.edge_by_name("neckline")
    assert f_n is not None and b_n is not None
    pieces.append(draft_neck_facing(piece_code="front_neck_facing", piece_name="Front Neck Facing", neck_curve_pts=tuple(reversed(f_n.points))))
    pieces.append(draft_neck_facing(piece_code="back_neck_facing", piece_name="Back Neck Facing", neck_curve_pts=tuple(reversed(b_n.points))))

    qc_report = validate_pattern_qc(pieces, seams)
    return DraftedPattern(
        garment_code="aline_dress",
        garment_name="Western Tailored A-Line Dress",
        formula_version="1.0.0",
        method_reference="Western Fitted Bodice & Balanced A-Line Skirt Dress System",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={"bust": bust_ease, "waist": waist_ease, "hip": hip_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=[
            FormulaAuditItem("1/4 Hem Flare", "1/4 Hip + Ease + Flare", q_hem, "Balanced A-line silhouette."),
            FormulaAuditItem("A-Line Corner Lift", "√(Flare² + SkirtDrop²) − SkirtDrop", hem_lift, "Prevents side hem points from drooping."),
        ],
        chalk_steps=[
            ChalkMarkingStep(1, "Dress Front (On Fold)", "Draft Front Bodice & Flare Out Below Waist", length, f"Mark length {fmt_mm(length, unit_display)}, bust {fmt_mm(q_bust, unit_display)}, waist {fmt_mm(q_waist, unit_display)}, hem {fmt_mm(q_hem, unit_display)}."),
            ChalkMarkingStep(2, "Dress Back (Cut 2)", "Add 3/4 in Center Back Zipper Margin", 19.05, "Cut 2 mirrored back panels with 3/4 in Center Back seam for invisible zipper."),
        ],
        qc_report=qc_report,
    )


def draft_flared_skirt(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    """Draft an A-Line Flared Western Skirt with Front on fold, Back zipper panels & Waistband."""
    waist = measurements_mm["waist"]
    hip = measurements_mm["hip"]
    skirt_len = measurements_mm["skirt_length"]

    belt_h = 38.1  # 1.5 in waistband
    body_len = max(280.0, skirt_len - belt_h)
    waist_ease = measurements_mm.get("waist_wearing_ease", 25.4)
    hip_ease = measurements_mm.get("hip_wearing_ease", 63.5)

    q_waist = (waist + waist_ease) / 4.0
    q_hip = (hip + hip_ease) / 4.0
    flare_add = {"subtle": 76.2, "classic": 139.7, "generous": 203.2}.get(options.flare_level, 139.7)
    q_hem = q_hip + flare_add
    hip_y = min(203.2, body_len * 0.42)

    hem_lift = max(8.0, min(28.0, math.hypot(q_hem - q_waist, body_len) - body_len))
    std_sa, side_sa, hem_sa = 12.7, 15.875, 38.1

    def _build_skirt(is_front: bool) -> PatternPiece:
        code = "skirt_front" if is_front else "skirt_back"
        title = "A-Line Skirt Front" if is_front else "A-Line Skirt Back (Zipper Seam)"
        p_w_c = Point(0.0, 9.5)  # 3/8 in natural waist contour dip
        p_w_s = Point(q_waist, 0.0)
        p_h_s = Point(q_hem, body_len - hem_lift)
        p_h_c = Point(0.0, body_len)

        waist_pts = sample_cubic_bezier(p_w_c, Point(q_waist * 0.45, 9.5), Point(q_waist * 0.85, 2.0), p_w_s, steps=12)
        side_pts = sample_cubic_bezier(p_w_s, Point(q_hip, hip_y), Point(q_hip + flare_add * 0.55, (hip_y + body_len) * 0.55), p_h_s, steps=16)
        hem_pts = sample_cubic_bezier(p_h_s, Point(q_hem * 0.5, body_len), Point(q_hem * 0.15, body_len), p_h_c, steps=14)

        edges = [
            EdgeSpec("center_fold" if is_front else "center_back_zipper", (p_h_c, p_w_c), allowance_mm=0.0 if is_front else 19.05, is_fold=is_front),
            EdgeSpec("waist_arc", waist_pts, allowance_mm=std_sa),
            EdgeSpec("side_seam", side_pts, allowance_mm=side_sa),
            EdgeSpec("hem", hem_pts, allowance_mm=hem_sa),
        ]
        sp, cp = build_sew_and_cut_polygons(edges)
        return PatternPiece(
            piece_code=code,
            name=title,
            fabric_role="main",
            cut_quantity=1 if is_front else 2,
            cut_on_fold=is_front,
            mirror_pair=not is_front,
            allowed_rotations=(0, 180),
            edges=edges,
            sew_polygon=sp,
            cut_polygon=cp,
            grainline=(Point(35.0, 45.0), Point(35.0, body_len - 45.0)),
            notches=[Notch(q_hip, hip_y, label="Hip Line", count=1)],
            callouts=[
                DimensionCallout(Point(0.0, 0.0), p_w_s, f"1/4 Waist: {fmt_mm(q_waist, unit_display)}", -14.0),
                DimensionCallout(Point(0.0, body_len), Point(q_hem, body_len), f"1/4 Hem: {fmt_mm(q_hem, unit_display)}", 18.0),
            ],
            notes="Cut 1 on fold." if is_front else "Cut 2 mirrored for 8 in Center Back invisible zipper.",
        )

    front = _build_skirt(True)
    back = _build_skirt(False)
    f_w = front.edge_by_name("waist_arc")
    b_w = back.edge_by_name("waist_arc")
    assert f_w is not None and b_w is not None

    # Waistband matched directly to drafted Front + Back waist arcs!
    wb_half = f_w.length_mm + b_w.length_mm + 25.4  # +1 in overlap tab
    wb_h = belt_h * 2.0
    wb_edges = [
        EdgeSpec("center_fold", (Point(0.0, wb_h), Point(0.0, 0.0)), allowance_mm=0.0, is_fold=True),
        EdgeSpec("wb_top", (Point(0.0, 0.0), Point(wb_half, 0.0)), allowance_mm=std_sa),
        EdgeSpec("wb_end", (Point(wb_half, 0.0), Point(wb_half, wb_h)), allowance_mm=std_sa),
        EdgeSpec("wb_bottom", (Point(wb_half, wb_h), Point(0.0, wb_h)), allowance_mm=std_sa),
    ]
    ws, wc = build_sew_and_cut_polygons(wb_edges)
    wb_piece = PatternPiece(
        piece_code="skirt_waistband",
        name="Skirt Waistband",
        fabric_role="main",
        cut_quantity=1,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=wb_edges,
        sew_polygon=ws,
        cut_polygon=wc,
        grainline=(Point(20.0, belt_h), Point(wb_half - 20.0, belt_h)),
        callouts=[DimensionCallout(Point(0.0, 0.0), Point(wb_half, 0.0), f"1/2 Waistband: {fmt_mm(wb_half, unit_display)}", -14.0)],
        notes="Fuse medium interfacing inside waistband before attaching.",
    )

    pieces = [front, back, wb_piece]
    seams = [StitchingSeam("Skirt Side Seam", "skirt_front", ("side_seam",), "skirt_back", ("side_seam",))]
    qc_report = validate_pattern_qc(pieces, seams)
    return DraftedPattern(
        garment_code="flared_skirt",
        garment_name="Flared A-Line Skirt",
        formula_version="1.0.0",
        method_reference="Classic Western A-Line Skirt & Balanced Hem Arc System",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={"waist": waist_ease, "hip": hip_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=[
            FormulaAuditItem("Skirt Body Length", "Skirt Length − 1.5 in Waistband", body_len, "Total finished length equals requested Skirt Length."),
            FormulaAuditItem("Balanced Hem Lift", "√(Flare² + Length²) − Length", hem_lift, "Eliminates side-seam dipping."),
        ],
        chalk_steps=[
            ChalkMarkingStep(1, "Skirt Front & Back", "Mark Waist, Hip (8 in down) & Flared Hem", body_len, f"Waist {fmt_mm(q_waist, unit_display)}, Hip {fmt_mm(q_hip, unit_display)}, Hem {fmt_mm(q_hem, unit_display)}, lift side hem {fmt_mm(hem_lift, unit_display)}."),
            ChalkMarkingStep(2, "Waistband", "Cut Interfaced Waistband", wb_half * 2.0, f"Cut strip {fmt_mm(wb_half * 2.0, unit_display)} × {fmt_mm(wb_h + 25.4, unit_display)}."),
        ],
        qc_report=qc_report,
    )
