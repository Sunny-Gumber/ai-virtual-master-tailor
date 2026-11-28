# SPDX-License-Identifier: LGPL-3.0-or-later
"""Extended Indian Ladies' Garment parametric drafting blocks.

Covers:
  - Anarkali Suit (Fitted Choli Front/Back + Multi-Panel Flared Kali + Matched Sleeve + Facings)
  - Pakistani Suit (Relaxed Long Straight Kameez + Wide Loose Sleeves + Facings)
  - Kali-dar Flared Lehenga Skirt (Balanced Multi-Panel Kali + Contoured Waistband + Optional Lining)
  - Dupatta / Stole (Exact Cutting Panel + Lace / Gota-Patti Border Perimeter Calculator)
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


def draft_anarkali_suit(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    """Draft an Anarkali Suit with fitted Choli bodice, N-panel flared Kalis, and matched sleeves."""
    bust = measurements_mm["bust"]
    waist = measurements_mm["waist"]
    shoulder = measurements_mm["shoulder_width"]
    total_len = measurements_mm["kurti_length"]
    front_neck_depth = measurements_mm["front_neck_depth"]
    back_neck_depth = measurements_mm["back_neck_depth"]
    height = measurements_mm.get("height", 1600.0)
    upper_arm = measurements_mm.get("upper_arm", bust * 0.31)
    wrist = measurements_mm.get("wrist", 165.1)

    panel_count = options.panel_count if options.panel_count in (8, 12, 16) else 12
    profile = FIT_EASE_PROFILES_MM.get(options.fit_profile, FIT_EASE_PROFILES_MM["regular"])
    bust_ease = measurements_mm.get("bust_wearing_ease", max(profile["bust"] - 12.7, 38.1))
    waist_ease = measurements_mm.get("waist_wearing_ease", max(profile["waist"] - 12.7, 38.1))
    arm_ease = profile["arm"]

    # Choli length = natural waist (~23.5% height, clamped 340..430 mm)
    choli_len = max(340.0, min(430.0, height * 0.238))
    kali_len = max(550.0, total_len - choli_len)

    deep_back_reduction = max(0.0, (back_neck_depth - 127.0) * 0.14)
    half_shoulder = max(shoulder / 2.0 - deep_back_reduction, 130.0)
    shoulder_slope = 19.05
    neck_width = max(63.5, min(95.0, bust / 12.0 - deep_back_reduction * 0.25))
    armhole_depth = max(165.0, min(230.0, bust / 6.0 + 38.1))

    q_bust = (bust + bust_ease) / 4.0
    q_waist = (waist + waist_ease) / 4.0
    side_sa = options.side_seam_allowance_mm
    std_sa = options.standard_seam_allowance_mm
    hem_sa = options.hem_allowance_mm

    def _build_choli(is_front: bool) -> PatternPiece:
        code = "anarkali_choli_front" if is_front else "anarkali_choli_back"
        title = "Anarkali Choli Front" if is_front else "Anarkali Choli Back"
        neck_depth = front_neck_depth if is_front else back_neck_depth
        neck_style = options.neckline if is_front else options.back_neckline

        p_cf_neck = Point(0.0, neck_depth)
        p_hps = Point(neck_width, 0.0)
        p_sh_tip = Point(half_shoulder, shoulder_slope)
        p_arm_bottom = Point(q_bust, armhole_depth)
        p_waist = Point(q_waist, choli_len)
        p_cf_waist = Point(0.0, choli_len)

        neck_pts = tuple(reversed(neckline_curve(neck_width, neck_depth, style=neck_style)))
        arm_x_ctrl = half_shoulder - (19.05 if is_front else 6.35)
        arm_pts = sample_cubic_bezier(
            p_sh_tip,
            Point(arm_x_ctrl, shoulder_slope + (armhole_depth - shoulder_slope) * 0.56),
            Point(arm_x_ctrl + 12.7, armhole_depth - 6.35),
            p_arm_bottom,
            steps=18,
        )

        edges = [
            EdgeSpec("center_fold", (p_cf_waist, p_cf_neck), allowance_mm=0.0, is_fold=True),
            EdgeSpec("neckline", neck_pts, allowance_mm=9.5),
            EdgeSpec("shoulder", (p_hps, p_sh_tip), allowance_mm=std_sa),
            EdgeSpec("armhole", arm_pts, allowance_mm=std_sa),
            EdgeSpec("side_seam", (p_arm_bottom, p_waist), allowance_mm=side_sa),
            EdgeSpec("waist_join", (p_waist, p_cf_waist), allowance_mm=std_sa),
        ]
        sew_poly, cut_poly = build_sew_and_cut_polygons(edges)

        dart_apex = Point(q_bust * 0.44, min(choli_len - 50.0, armhole_depth + 45.0))
        darts = [
            DartSpec(
                name="Waist Fitting Dart" if is_front else "Back Shaping Dart",
                leg1=Point(dart_apex.x - 9.5, choli_len),
                apex=dart_apex,
                leg2=Point(dart_apex.x + 9.5, choli_len),
                intake_mm=19.0,
            )
        ]
        notches = [
            Notch((arm_pts[len(arm_pts) // 2]).x, (arm_pts[len(arm_pts) // 2]).y,
                label="Front Armhole (1)" if is_front else "Back Armhole (2)",
                count=1 if is_front else 2,
            ),
            Notch(q_waist * 0.5, choli_len, label="Kali Center Mark", count=1),
        ]
        callouts = [
            DimensionCallout(Point(0.0, 0.0), Point(half_shoulder, 0.0), f"1/2 Shoulder: {fmt_mm(half_shoulder, unit_display)}", -18.0),
            DimensionCallout(Point(0.0, armhole_depth), Point(q_bust, armhole_depth), f"1/4 Bust + Ease: {fmt_mm(q_bust, unit_display)}", -12.0),
            DimensionCallout(Point(0.0, choli_len), Point(q_waist, choli_len), f"1/4 Waist + Ease: {fmt_mm(q_waist, unit_display)}", 14.0),
            DimensionCallout(Point(0.0, 0.0), Point(0.0, choli_len), f"Choli Length: {fmt_mm(choli_len, unit_display)}", -32.0),
        ]
        return PatternPiece(
            piece_code=code,
            name=title,
            fabric_role="main",
            cut_quantity=1,
            cut_on_fold=True,
            mirror_pair=False,
            allowed_rotations=(0,),
            edges=edges,
            sew_polygon=sew_poly,
            cut_polygon=cut_poly,
            grainline=(Point(28.0, neck_depth + 25.0), Point(28.0, choli_len - 25.0)),
            notches=notches,
            darts=darts,
            callouts=callouts,
            notes=f"Joins smoothly to {panel_count // 2} Anarkali kalis across waist ({fmt_mm(q_waist * 2.0, unit_display)} half-waist).",
        )

    front_choli = _build_choli(True)
    back_choli = _build_choli(False)

    # Flared Anarkali Kali Panel (Cut N): top width = full choli waist / panel_count
    total_choli_waist = q_waist * 4.0
    kali_top_w = total_choli_waist / panel_count
    flare_mult = {"subtle": 2.8, "classic": 3.6, "generous": 4.4}.get(options.flare_level, 3.6)
    kali_hem_w = max(kali_top_w * flare_mult, 220.0)
    half_top = kali_top_w / 2.0
    half_hem = kali_hem_w / 2.0

    # Balanced curved hem lift so kali side slant equals center vertical length (zero corner droop!)
    dx_flare = half_hem - half_top
    side_len_straight = math.hypot(dx_flare, kali_len)
    hem_lift = max(6.0, side_len_straight - kali_len)
    side_y_hem = kali_len - hem_lift

    p_tl = Point(-half_top, 0.0)
    p_tr = Point(half_top, 0.0)
    p_br = Point(half_hem, side_y_hem)
    p_bl = Point(-half_hem, side_y_hem)
    hem_curve = sample_cubic_bezier(
        p_br,
        Point(half_hem * 0.45, kali_len),
        Point(-half_hem * 0.45, kali_len),
        p_bl,
        steps=14,
    )

    kali_edges = [
        EdgeSpec("kali_waist_top", (p_tl, p_tr), allowance_mm=std_sa),
        EdgeSpec("kali_right_seam", (p_tr, p_br), allowance_mm=std_sa),
        EdgeSpec("kali_hem", hem_curve, allowance_mm=hem_sa),
        EdgeSpec("kali_left_seam", (p_bl, p_tl), allowance_mm=std_sa),
    ]
    k_sew, k_cut = build_sew_and_cut_polygons(kali_edges)
    kali_piece = PatternPiece(
        piece_code="anarkali_kali",
        name=f"Anarkali Flared Kali ({panel_count}-Panel)",
        fabric_role="main",
        cut_quantity=panel_count,
        cut_on_fold=False,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=kali_edges,
        sew_polygon=k_sew,
        cut_polygon=k_cut,
        grainline=(Point(0.0, 50.0), Point(0.0, kali_len - 70.0)),
        notches=[
            Notch(0.0, 0.0, label="Kali Center Top", count=1),
            Notch((half_top + half_hem) / 2.0, side_y_hem * 0.5, label="Mid-Kali Match", count=1),
        ],
        callouts=[
            DimensionCallout(p_tl, p_tr, f"Top Width: {fmt_mm(kali_top_w, unit_display)}", -16.0),
            DimensionCallout(Point(-half_hem, kali_len), Point(half_hem, kali_len), f"Hem Flare: {fmt_mm(kali_hem_w, unit_display)}", 20.0),
            DimensionCallout(Point(0.0, 0.0), Point(0.0, kali_len), f"Kali Length: {fmt_mm(kali_len, unit_display)}", 22.0),
        ],
        notes=(
            f"Cut {panel_count} identical panels (total hem gher ≈ {fmt_mm(kali_hem_w * panel_count, unit_display)}). "
            f"Sides lifted {fmt_mm(hem_lift, unit_display)} so bias seams never sag."
        ),
    )

    pieces: list[PatternPiece] = [front_choli, back_choli, kali_piece]
    seams: list[StitchingSeam] = [
        StitchingSeam("Shoulder Seam", "anarkali_choli_front", ("shoulder",), "anarkali_choli_back", ("shoulder",)),
        StitchingSeam("Choli Side Seam", "anarkali_choli_front", ("side_seam",), "anarkali_choli_back", ("side_seam",)),
        StitchingSeam("Kali-to-Kali Side Join", "anarkali_kali", ("kali_right_seam",), "anarkali_kali", ("kali_left_seam",)),
    ]

    if options.sleeve_style != "sleeveless":
        f_arm = front_choli.edge_by_name("armhole")
        b_arm = back_choli.edge_by_name("armhole")
        assert f_arm is not None and b_arm is not None
        sleeve_len = resolve_sleeve_length_mm(options.sleeve_style, measurements_mm.get("sleeve_length"))
        sleeve_piece = draft_matched_sleeve(
            front_armhole_arc_mm=f_arm.length_mm,
            back_armhole_arc_mm=b_arm.length_mm,
            upper_arm_mm=upper_arm,
            sleeve_length_mm=sleeve_len,
            wrist_mm=wrist,
            options=options,
            bicep_ease_mm=arm_ease,
        )
        pieces.append(sleeve_piece)
        seams.append(
            StitchingSeam(
                name="Sleeve Cap to Choli Armhole",
                piece_a="sleeve",
                edges_a=("sleeve_cap_back", "sleeve_cap_front"),
                piece_b="anarkali_choli_front",
                edges_b=("armhole",),
                expected_ease_min_mm=b_arm.length_mm + 12.0,
                expected_ease_max_mm=b_arm.length_mm + 38.0,
            )
        )

    f_neck = front_choli.edge_by_name("neckline")
    b_neck = back_choli.edge_by_name("neckline")
    assert f_neck is not None and b_neck is not None
    pieces.append(draft_neck_facing(piece_code="front_neck_facing", piece_name="Front Neck Facing", neck_curve_pts=tuple(reversed(f_neck.points))))
    pieces.append(draft_neck_facing(piece_code="back_neck_facing", piece_name="Back Neck Facing", neck_curve_pts=tuple(reversed(b_neck.points))))

    if options.include_lining:
        for base_p in (front_choli, back_choli):
            pieces.append(
                PatternPiece(
                    piece_code=f"{base_p.piece_code}_lining",
                    name=f"{base_p.name} Lining",
                    fabric_role="lining",
                    cut_quantity=1,
                    cut_on_fold=True,
                    mirror_pair=False,
                    allowed_rotations=(0,),
                    edges=base_p.edges,
                    sew_polygon=base_p.sew_polygon,
                    cut_polygon=base_p.cut_polygon,
                    grainline=base_p.grainline,
                    notes="Cut identical choli lining from breathable cotton/crepe.",
                )
            )

    formula_audit = [
        FormulaAuditItem("Choli Length", "23.8% of Height (clamped 13.5–17 in)", choli_len, "Places Anarkali waist seam cleanly above natural waist."),
        FormulaAuditItem("Kali Skirt Length", "Total Anarkali Length − Choli Length", kali_len, "Full flowing skirt drop below choli waist."),
        FormulaAuditItem("Single Kali Top Width", "(Waist + Ease) ÷ Panel Count", kali_top_w, f"Exact match across all {panel_count} kalis to Choli waist ({fmt_mm(total_choli_waist, unit_display)})."),
        FormulaAuditItem("Single Kali Hem Width", f"Kali Top Width × {flare_mult:.1f}", kali_hem_w, f"Total flared gher = {fmt_mm(kali_hem_w * panel_count, unit_display)}."),
        FormulaAuditItem("Kali Hem Corner Lift", "√(Flare² + Length²) − Length", hem_lift, "Eliminates drooping corners on bias-angled kali seams."),
    ]
    chalk_steps = [
        ChalkMarkingStep(1, "Anarkali Choli", "Mark Choli Length & 1/2 Shoulder on Fold", choli_len, f"Fold cloth lengthwise; mark choli length {fmt_mm(choli_len, unit_display)} and 1/2 shoulder {fmt_mm(half_shoulder, unit_display)}."),
        ChalkMarkingStep(2, "Anarkali Choli", "Mark Bust & Waist Quarter Widths", q_bust, f"At armhole depth {fmt_mm(armhole_depth, unit_display)} mark 1/4 bust {fmt_mm(q_bust, unit_display)}; at waist mark 1/4 waist {fmt_mm(q_waist, unit_display)} + {fmt_mm(side_sa, unit_display)} margin."),
        ChalkMarkingStep(3, f"Anarkali Kali (×{panel_count})", "Alternate Head-to-Toe Kali Layout", kali_len, f"Draft top width {fmt_mm(kali_top_w, unit_display)} (+1 in total seam allowance), bottom width {fmt_mm(kali_hem_w, unit_display)} (+1 in SA), length {fmt_mm(kali_len, unit_display)} (+{fmt_mm(hem_sa, unit_display)} hem). Flip alternate kalis head-to-toe if fabric has no directional print."),
        ChalkMarkingStep(4, f"Anarkali Kali (×{panel_count})", "Curve Kali Bottom Corners Up", hem_lift, f"Lift outer hem corners upward by {fmt_mm(hem_lift, unit_display)} and blend into a smooth shallow arc."),
    ]

    qc_report = validate_pattern_qc(pieces, seams)
    return DraftedPattern(
        garment_code="anarkali_suit",
        garment_name=f"Anarkali Suit ({panel_count}-Kali)",
        formula_version="1.0.0",
        method_reference="Classic Indian Kali-dar Anarkali Choli & Multi-Panel Flared Skirt System",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={"bust": bust_ease, "waist": waist_ease, "arm": arm_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=formula_audit,
        chalk_steps=chalk_steps,
        qc_report=qc_report,
        extra_metadata={"panel_count": panel_count, "total_gher_mm": round(kali_hem_w * panel_count, 1)},
    )


def draft_pakistani_suit(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    """Draft a Pakistani Long Straight Kameez with relaxed waist, wide hem, and loose sleeves."""
    bust = measurements_mm["bust"]
    waist = measurements_mm["waist"]
    hip = measurements_mm["hip"]
    shoulder = measurements_mm["shoulder_width"]
    length = measurements_mm["kurti_length"]
    front_neck_depth = measurements_mm["front_neck_depth"]
    back_neck_depth = measurements_mm["back_neck_depth"]
    upper_arm = measurements_mm.get("upper_arm", bust * 0.32)
    wrist = measurements_mm.get("wrist", 177.8)

    # Pakistani kameez signature: generous ease + straight relaxed drape + wide sleeve opening
    bust_ease = measurements_mm.get("bust_wearing_ease", 101.6)  # +4 in relaxed ease
    waist_ease = measurements_mm.get("waist_wearing_ease", 127.0)  # +5 in minimal waist cinch
    hip_ease = measurements_mm.get("hip_wearing_ease", 101.6)  # +4 in straight drape
    arm_ease = 63.5  # +2.5 in airy Pakistani sleeve

    deep_back_reduction = max(0.0, (back_neck_depth - 127.0) * 0.12)
    half_shoulder = max(shoulder / 2.0 - deep_back_reduction, 132.0)
    shoulder_slope = 19.05
    neck_width = max(63.5, min(95.0, bust / 12.0))
    armhole_depth = max(172.0, min(238.0, bust / 6.0 + 44.5))
    waist_y = 381.0
    hip_y = 558.8  # 22 in high side-slit mark

    q_bust = (bust + bust_ease) / 4.0
    # Keep waist very gentle (almost straight) for authentic Pakistani silhouette
    q_waist = max((waist + waist_ease) / 4.0, q_bust - 12.7)
    q_hip = max((hip + hip_ease) / 4.0, q_bust + 12.7)
    q_hem = q_hip + 38.1  # Crisp subtle Pakistani straight-wide daman

    side_sa = options.side_seam_allowance_mm
    std_sa = options.standard_seam_allowance_mm
    hem_sa = 50.8  # 2 in wide border-ready daman hem

    def _build_body(is_front: bool) -> PatternPiece:
        code = "pakistani_front" if is_front else "pakistani_back"
        title = "Pakistani Kameez Front" if is_front else "Pakistani Kameez Back"
        neck_depth = front_neck_depth if is_front else back_neck_depth
        neck_style = options.neckline if is_front else options.back_neckline

        p_cf_neck = Point(0.0, neck_depth)
        p_hps = Point(neck_width, 0.0)
        p_sh_tip = Point(half_shoulder, shoulder_slope)
        p_arm_bottom = Point(q_bust, armhole_depth)
        p_waist = Point(q_waist, waist_y)
        p_hip = Point(q_hip, hip_y)
        p_hem_outer = Point(q_hem, length)
        p_cf_hem = Point(0.0, length)

        neck_pts = tuple(reversed(neckline_curve(neck_width, neck_depth, style=neck_style)))
        arm_x_ctrl = half_shoulder - (19.05 if is_front else 6.35)
        arm_pts = sample_cubic_bezier(
            p_sh_tip,
            Point(arm_x_ctrl, shoulder_slope + (armhole_depth - shoulder_slope) * 0.56),
            Point(arm_x_ctrl + 12.7, armhole_depth - 6.35),
            p_arm_bottom,
            steps=18,
        )
        side_pts = sample_cubic_bezier(p_arm_bottom, p_waist, p_hip, p_hip, steps=14)
        slit_pts = (p_hip, p_hem_outer)

        edges = [
            EdgeSpec("center_fold", (p_cf_hem, p_cf_neck), allowance_mm=0.0, is_fold=True),
            EdgeSpec("neckline", neck_pts, allowance_mm=9.5),
            EdgeSpec("shoulder", (p_hps, p_sh_tip), allowance_mm=std_sa),
            EdgeSpec("armhole", arm_pts, allowance_mm=std_sa),
            EdgeSpec("side_seam", side_pts, allowance_mm=side_sa),
            EdgeSpec("side_slit", slit_pts, allowance_mm=25.4),
            EdgeSpec("hem", (p_hem_outer, p_cf_hem), allowance_mm=hem_sa),
        ]
        sew_poly, cut_poly = build_sew_and_cut_polygons(edges)
        return PatternPiece(
            piece_code=code,
            name=title,
            fabric_role="main",
            cut_quantity=1,
            cut_on_fold=True,
            mirror_pair=False,
            allowed_rotations=(0,),
            edges=edges,
            sew_polygon=sew_poly,
            cut_polygon=cut_poly,
            grainline=(Point(35.0, neck_depth + 35.0), Point(35.0, length - 40.0)),
            notches=[
                Notch((arm_pts[len(arm_pts) // 2]).x, (arm_pts[len(arm_pts) // 2]).y, label="Front Armhole (1)" if is_front else "Back Armhole (2)", count=1 if is_front else 2),
                Notch((p_hip).x, (p_hip).y, label="Chak / Side Slit Start", count=1),
            ],
            callouts=[
                DimensionCallout(Point(0.0, 0.0), Point(half_shoulder, 0.0), f"1/2 Shoulder: {fmt_mm(half_shoulder, unit_display)}", -18.0),
                DimensionCallout(Point(0.0, armhole_depth), Point(q_bust, armhole_depth), f"1/4 Bust + 4\" Ease: {fmt_mm(q_bust, unit_display)}", -12.0),
                DimensionCallout(Point(0.0, length), Point(q_hem, length), f"1/2 Daman Width: {fmt_mm(q_hem, unit_display)}", 20.0),
            ],
            notes="Straight relaxed Pakistani drape with 2\" border-ready daman hem allowance and generous loose sleeves.",
        )

    front = _build_body(True)
    back = _build_body(False)
    f_arm = front.edge_by_name("armhole")
    b_arm = back.edge_by_name("armhole")
    assert f_arm is not None and b_arm is not None

    sleeve_len = resolve_sleeve_length_mm(
        "full" if options.sleeve_style == "three_quarter" else options.sleeve_style,
        measurements_mm.get("sleeve_length"),
    )
    # Wide Pakistani sleeve cuff opening (+4 in wider than standard wrist)
    wide_cuff_wrist = max(wrist + 101.6, 280.0)
    sleeve = draft_matched_sleeve(
        front_armhole_arc_mm=f_arm.length_mm,
        back_armhole_arc_mm=b_arm.length_mm,
        upper_arm_mm=upper_arm,
        sleeve_length_mm=sleeve_len,
        wrist_mm=wide_cuff_wrist,
        options=options,
        bicep_ease_mm=arm_ease,
    )
    f_neck = front.edge_by_name("neckline")
    b_neck = back.edge_by_name("neckline")
    assert f_neck is not None and b_neck is not None

    pieces = [
        front,
        back,
        sleeve,
        draft_neck_facing(piece_code="front_neck_facing", piece_name="Front Neck Facing", neck_curve_pts=tuple(reversed(f_neck.points))),
        draft_neck_facing(piece_code="back_neck_facing", piece_name="Back Neck Facing", neck_curve_pts=tuple(reversed(b_neck.points))),
    ]
    seams = [
        StitchingSeam("Shoulder Seam", "pakistani_front", ("shoulder",), "pakistani_back", ("shoulder",)),
        StitchingSeam("Side Seam", "pakistani_front", ("side_seam",), "pakistani_back", ("side_seam",)),
        StitchingSeam("Side Slit Edge", "pakistani_front", ("side_slit",), "pakistani_back", ("side_slit",)),
        StitchingSeam(
            "Loose Sleeve Cap to Armhole",
            "sleeve",
            ("sleeve_cap_back", "sleeve_cap_front"),
            "pakistani_front",
            ("armhole",),
            expected_ease_min_mm=b_arm.length_mm + 12.0,
            expected_ease_max_mm=b_arm.length_mm + 38.0,
        ),
    ]
    qc_report = validate_pattern_qc(pieces, seams)
    return DraftedPattern(
        garment_code="pakistani_suit",
        garment_name="Pakistani Straight Suit (Kameez)",
        formula_version="1.0.0",
        method_reference="Pakistani Straight Long Kameez Drafting System (Relaxed Fit & Wide Sleeves)",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={"bust": bust_ease, "waist": waist_ease, "hip": hip_ease, "arm": arm_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=[
            FormulaAuditItem("1/4 Bust (Relaxed)", "(Bust + 4 in) ÷ 4", q_bust, "Relaxed airy Pakistani drape without bust pulling."),
            FormulaAuditItem("1/4 Waist (Straight)", "max((Waist + 5 in) ÷ 4, 1/4 Bust − 0.5 in)", q_waist, "Gentle straight waist fall typical of Pakistani kurtas."),
            FormulaAuditItem("Wide Sleeve Cuff", "max(Wrist + 4 in, 11 in)", wide_cuff_wrist, "Signature loose straight sleeve ready for organza/lace border."),
        ],
        chalk_steps=[
            ChalkMarkingStep(1, "Pakistani Front & Back", "Mark Full Straight Length on Fold", length, f"Mark length {fmt_mm(length, unit_display)} + 2 in daman hem fold."),
            ChalkMarkingStep(2, "Pakistani Front & Back", "Mark Relaxed Quarter Widths", q_bust, f"Bust {fmt_mm(q_bust, unit_display)}, Waist {fmt_mm(q_waist, unit_display)}, Hip {fmt_mm(q_hip, unit_display)}, Daman {fmt_mm(q_hem, unit_display)}."),
            ChalkMarkingStep(3, "Loose Sleeve", "Cut Wide Straight Sleeve", sleeve_len, f"Length {fmt_mm(sleeve_len, unit_display)}, cuff opening {fmt_mm(wide_cuff_wrist, unit_display)} round."),
        ],
        qc_report=qc_report,
    )


def draft_lehenga(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    """Draft a Multi-Panel Kali-dar Flared Lehenga Skirt with Contoured Waistband."""
    waist = measurements_mm["waist"]
    lehenga_len = measurements_mm["lehenga_length"]
    panel_count = options.panel_count if options.panel_count in (8, 12, 16) else 16

    waist_ease = measurements_mm.get("waist_wearing_ease", 25.4)  # 1 in comfort ease
    belt_h = 50.8  # 2 in finished waistband height
    kali_len = max(450.0, lehenga_len - belt_h)
    finished_waist = waist + waist_ease

    kali_top_w = finished_waist / panel_count
    flare_mult = {"subtle": 3.4, "classic": 4.2, "generous": 5.2}.get(options.flare_level, 4.2)
    kali_hem_w = max(kali_top_w * flare_mult, 230.0)
    half_top = kali_top_w / 2.0
    half_hem = kali_hem_w / 2.0

    # Balanced hem corner lift so kali edges hang perfectly level around the circle
    dx_flare = half_hem - half_top
    hem_lift = max(8.0, math.hypot(dx_flare, kali_len) - kali_len)
    side_y_hem = kali_len - hem_lift

    p_tl, p_tr = Point(-half_top, 0.0), Point(half_top, 0.0)
    p_br, p_bl = Point(half_hem, side_y_hem), Point(-half_hem, side_y_hem)
    hem_pts = sample_cubic_bezier(p_br, Point(half_hem * 0.45, kali_len), Point(-half_hem * 0.45, kali_len), p_bl, steps=14)

    std_sa = 12.7
    hem_sa = 50.8  # 2 in hem / border facing allowance
    kali_edges = [
        EdgeSpec("kali_waist", (p_tl, p_tr), allowance_mm=std_sa),
        EdgeSpec("kali_right", (p_tr, p_br), allowance_mm=std_sa),
        EdgeSpec("kali_hem", hem_pts, allowance_mm=hem_sa),
        EdgeSpec("kali_left", (p_bl, p_tl), allowance_mm=std_sa),
    ]
    k_sew, k_cut = build_sew_and_cut_polygons(kali_edges)
    kali_piece = PatternPiece(
        piece_code="lehenga_kali",
        name=f"Lehenga Kali Panel ({panel_count}-Kali)",
        fabric_role="main",
        cut_quantity=panel_count,
        cut_on_fold=False,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=kali_edges,
        sew_polygon=k_sew,
        cut_polygon=k_cut,
        grainline=(Point(0.0, 45.0), Point(0.0, kali_len - 60.0)),
        notches=[Notch(0.0, 0.0, label="Center Top", count=1)],
        callouts=[
            DimensionCallout(p_tl, p_tr, f"Kali Waist: {fmt_mm(kali_top_w, unit_display)}", -16.0),
            DimensionCallout(Point(-half_hem, kali_len), Point(half_hem, kali_len), f"Kali Hem: {fmt_mm(kali_hem_w, unit_display)}", 20.0),
            DimensionCallout(Point(0.0, 0.0), Point(0.0, kali_len), f"Kali Length: {fmt_mm(kali_len, unit_display)}", 22.0),
        ],
        notes=f"Cut {panel_count} kalis; total flare ≈ {fmt_mm(kali_hem_w * panel_count, unit_display)}. Leave top 7 in of one side seam open for invisible zipper + hook.",
    )

    # Lehenga Waistband (Cut 1 on Fold, doubled height for fold-over waistband with drawstring/hook)
    half_belt_w = finished_waist / 2.0 + 25.4  # +1 in overlap tab for hook/button
    belt_cut_h = belt_h * 2.0
    wb_edges = [
        EdgeSpec("center_fold", (Point(0.0, belt_cut_h), Point(0.0, 0.0)), allowance_mm=0.0, is_fold=True),
        EdgeSpec("top_edge", (Point(0.0, 0.0), Point(half_belt_w, 0.0)), allowance_mm=std_sa),
        EdgeSpec("side_end", (Point(half_belt_w, 0.0), Point(half_belt_w, belt_cut_h)), allowance_mm=std_sa),
        EdgeSpec("bottom_edge", (Point(half_belt_w, belt_cut_h), Point(0.0, belt_cut_h)), allowance_mm=std_sa),
    ]
    wb_sew, wb_cut = build_sew_and_cut_polygons(wb_edges)
    wb_piece = PatternPiece(
        piece_code="lehenga_waistband",
        name="Lehenga Waistband (Nefa / Belt)",
        fabric_role="main",
        cut_quantity=1,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=wb_edges,
        sew_polygon=wb_sew,
        cut_polygon=wb_cut,
        grainline=(Point(20.0, belt_h), Point(half_belt_w - 20.0, belt_h)),
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(half_belt_w, 0.0), f"1/2 Waist + Overlap: {fmt_mm(half_belt_w, unit_display)}", -14.0),
            DimensionCallout(Point(half_belt_w, 0.0), Point(half_belt_w, belt_cut_h), f"Folded Belt Cut: {fmt_mm(belt_cut_h, unit_display)}", 14.0),
        ],
        notes="Fuse medium canvas/buckram inside half of the belt so the lehenga sits flat without rolling.",
    )

    pieces = [kali_piece, wb_piece]
    if options.include_lining:
        # 4-panel A-line cotton/satin lining skirt
        l_top = finished_waist / 4.0
        l_hem = l_top * 2.2
        l_len = kali_len - 38.1  # 1.5 in shorter than outer lehenga
        l_edges = [
            EdgeSpec("lining_top", (Point(-l_top / 2, 0.0), Point(l_top / 2, 0.0)), allowance_mm=std_sa),
            EdgeSpec("lining_right", (Point(l_top / 2, 0.0), Point(l_hem / 2, l_len)), allowance_mm=std_sa),
            EdgeSpec("lining_hem", (Point(l_hem / 2, l_len), Point(-l_hem / 2, l_len)), allowance_mm=25.4),
            EdgeSpec("lining_left", (Point(-l_hem / 2, l_len), Point(-l_top / 2, 0.0)), allowance_mm=std_sa),
        ]
        ls, lc = build_sew_and_cut_polygons(l_edges)
        pieces.append(
            PatternPiece(
                piece_code="lehenga_lining",
                name="Lehenga Underskirt Lining (4-Panel)",
                fabric_role="lining",
                cut_quantity=4,
                cut_on_fold=False,
                mirror_pair=False,
                allowed_rotations=(0, 180),
                edges=l_edges,
                sew_polygon=ls,
                cut_polygon=lc,
                grainline=(Point(0.0, 40.0), Point(0.0, l_len - 40.0)),
                notes="Cut 1.5 in shorter than main lehenga so lining never peeks out.",
            )
        )

    seams = [StitchingSeam("Kali-to-Kali Seam", "lehenga_kali", ("kali_right",), "lehenga_kali", ("kali_left",))]
    qc_report = validate_pattern_qc(pieces, seams)
    return DraftedPattern(
        garment_code="lehenga",
        garment_name=f"Kali-dar Flared Lehenga ({panel_count}-Kali)",
        formula_version="1.0.0",
        method_reference="Indian Bridal & Festive Kali-dar Lehenga Drafting System",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={"waist": waist_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=[
            FormulaAuditItem("Finished Waist", "Waist + 1 in Ease", finished_waist, "Comfortable structured waist fit."),
            FormulaAuditItem("Kali Top Width", f"Finished Waist ÷ {panel_count}", kali_top_w, "Sum of all kali tops matches waistband cleanly."),
            FormulaAuditItem("Total Lehenga Flare (Gher)", f"{panel_count} × Kali Hem", kali_hem_w * panel_count, "Full dramatic swirl at floor hem."),
            FormulaAuditItem("Hem Corner Lift", "√(Flare² + Length²) − Length", hem_lift, "Keeps hem perfectly circular and floor-level."),
        ],
        chalk_steps=[
            ChalkMarkingStep(1, f"Lehenga Kali (×{panel_count})", "Draft Master Paper/Cardboard Kali Template", kali_len, f"Top {fmt_mm(kali_top_w, unit_display)} (+1 in SA), Bottom {fmt_mm(kali_hem_w, unit_display)} (+1 in SA), Length {fmt_mm(kali_len, unit_display)} (+2 in hem)."),
            ChalkMarkingStep(2, "Lehenga Waistband", "Cut Waistband Strip", finished_waist, f"Cut length {fmt_mm(finished_waist + 50.8, unit_display)} × width {fmt_mm(belt_cut_h + 25.4, unit_display)}."),
        ],
        qc_report=qc_report,
        extra_metadata={"panel_count": panel_count, "total_gher_mm": round(kali_hem_w * panel_count, 1)},
    )


def draft_dupatta(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    """Draft a Dupatta / Stole cutting panel with exact lace / gota-patti border requirement."""
    dup_len = measurements_mm["dupatta_length"]
    dup_width = measurements_mm["dupatta_width"]
    turn_sa = 25.4  # 1 in double-rolled hem / border turn on all 4 edges

    # Drafted on lengthwise center fold so piece fits cleanly in layout and 1:1 preview
    half_w = dup_width / 2.0
    edges = [
        EdgeSpec("center_fold", (Point(0.0, dup_len), Point(0.0, 0.0)), allowance_mm=0.0, is_fold=True),
        EdgeSpec("top_pallu", (Point(0.0, 0.0), Point(half_w, 0.0)), allowance_mm=turn_sa),
        EdgeSpec("long_side_edge", (Point(half_w, 0.0), Point(half_w, dup_len)), allowance_mm=turn_sa),
        EdgeSpec("bottom_pallu", (Point(half_w, dup_len), Point(0.0, dup_len)), allowance_mm=turn_sa),
    ]
    sew_poly, cut_poly = build_sew_and_cut_polygons(edges)
    panel = PatternPiece(
        piece_code="dupatta_panel",
        name="Dupatta / Stole Panel",
        fabric_role="main",
        cut_quantity=1,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=edges,
        sew_polygon=sew_poly,
        cut_polygon=cut_poly,
        grainline=(Point(half_w * 0.5, 80.0), Point(half_w * 0.5, dup_len - 80.0)),
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(half_w, 0.0), f"1/2 Width: {fmt_mm(half_w, unit_display)}", -18.0),
            DimensionCallout(Point(half_w, 0.0), Point(half_w, dup_len), f"Length: {fmt_mm(dup_len, unit_display)}", 20.0),
        ],
        notes="Square all four corners by pulling a single weft thread before cutting so the dupatta never twists.",
    )

    perimeter_m = round((2.0 * (dup_len + dup_width) + 300.0) / 1000.0, 2)  # +30 cm for 4 mitered corners
    qc_report = validate_pattern_qc([panel], [])
    return DraftedPattern(
        garment_code="dupatta",
        garment_name="Dupatta / Stole with Border Guide",
        formula_version="1.0.0",
        method_reference="Indian Dupatta Squaring, Rolled-Hem & Mitered Gota/Lace Border Calculation",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=measurements_mm,
        ease_applied_mm={},
        design_options=options,
        pieces=[panel],
        seams=[],
        formula_audit=[
            FormulaAuditItem("Cut Length", "Finished Length + 2 in (1 in each pallu)", dup_len + 50.8, "Allows crisp 1/2 in double-rolled pallu hems."),
            FormulaAuditItem("Cut Width", "Finished Width + 2 in", dup_width + 50.8, "Allows narrow rolled/piped side edges."),
            FormulaAuditItem("Lace / Border Trim Needed", "2 × (Length + Width) + 30 cm corners", perimeter_m * 1000.0, f"Buy approximately {perimeter_m:.2f} metres of lace, gota-patti, or kinari."),
        ],
        chalk_steps=[
            ChalkMarkingStep(1, "Dupatta Panel", "Pull a Single Cross-Thread to True Both Ends", dup_width, "Snip 1 cm at selvedge, pull one crosswise thread, and cut cleanly along that pulled line so ends are 90° true."),
            ChalkMarkingStep(2, "Dupatta Panel", "Measure Full Cut Length & Trim Width", dup_len + 50.8, f"Cut rectangle {fmt_mm(dup_len + 50.8, unit_display)} long × {fmt_mm(dup_width + 50.8, unit_display)} wide."),
            ChalkMarkingStep(3, "Border / Lace", "Prepare Trim Perimeter", perimeter_m * 1000.0, f"Prepare {perimeter_m:.2f} m of lace/border trim (includes 30 cm mitering ease for 4 corners)."),
        ],
        qc_report=qc_report,
        extra_metadata={"border_trim_metres": perimeter_m},
    )
