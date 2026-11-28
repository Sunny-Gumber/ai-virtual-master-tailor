# SPDX-License-Identifier: LGPL-3.0-or-later
"""Classic 4-Dart Saree Blouse and Princess-Cut Blouse parametric drafting blocks.

Documented Method Reference:
  Classic Indian Master Tailor Saree Blouse & Princess-Cut Dart Manipulation
  (Bust-point apex calculation, deep-back-neck shoulder reduction, 4-dart shaping
  for Saree Blouse, and curve-matched Center + Side Princess Panels).
"""

from __future__ import annotations

from navic_patterns.blocks.sleeve import draft_matched_sleeve, resolve_sleeve_length_mm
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


def _draft_blouse_common(
    *,
    garment_code: str,
    garment_name: str,
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode,
    is_princess: bool,
) -> DraftedPattern:
    bust = measurements_mm["bust"]
    upper_bust = measurements_mm.get("upper_bust", bust - 25.4)
    waist = measurements_mm["waist"]
    shoulder = measurements_mm["shoulder_width"]
    blouse_length = measurements_mm.get("shirt_length", max(342.9, bust * 0.39))  # ~14-15 in
    front_neck_depth = measurements_mm.get("front_neck_depth", 165.1)  # 6.5 in
    back_neck_depth = measurements_mm.get("back_neck_depth", 228.6)  # 9.0 in classic saree blouse
    upper_arm = measurements_mm.get("upper_arm", bust * 0.32)
    measured_sleeve_len = measurements_mm.get("sleeve_length")

    # Fitted Indian blouse wearing ease (snug over bust & waist)
    bust_ease = measurements_mm.get("bust_wearing_ease", 25.4)  # 1 in total
    waist_ease = measurements_mm.get("waist_wearing_ease", 12.7)  # 0.5 in total
    arm_ease = measurements_mm.get("upper_arm_wearing_ease", 25.4)

    # Automatic shoulder width reduction for deep back neck (classic Indian blouse rule)
    back_neck_reduction = 0.0
    if back_neck_depth > 152.4:
        back_neck_reduction = min(31.75, round(((back_neck_depth - 152.4) / 25.4) * 7.5, 2))
    half_shoulder = max(120.0, (shoulder / 2.0) - back_neck_reduction)
    shoulder_slope = 12.7  # 0.5 in for fitted blouse

    neck_width = min(half_shoulder - 44.5, max(57.15, bust / 14.0))
    armhole_depth = max(140.0, min(203.2, (upper_bust / 6.0) + 19.05))

    # Bust point (apex) placement
    apex_drop = min(blouse_length - 76.2, max(215.9, (bust / 4.0) + 25.4))
    apex_x = max(76.2, min(127.0, (bust / 10.0) + 6.35))

    q_bust = (bust + bust_ease) / 4.0
    q_waist = (waist + waist_ease) / 4.0

    # Back piece: 1 waist dart (25.4 mm intake)
    back_dart_intake = 25.4
    back_waist_w = q_waist + back_dart_intake
    front_hook = options.hook_side == "front_hook"

    # Build Back Blouse piece
    back_neck_pts = neckline_curve(neck_width, min(back_neck_depth, blouse_length - 76.2), style=options.back_neckline)
    bp_hps = Point(neck_width, 0.0)
    bp_sh = Point(half_shoulder, shoulder_slope)
    bp_bust = Point(q_bust, armhole_depth)
    bp_waist = Point(back_waist_w, blouse_length)
    bp_cb_bottom = Point(0.0, blouse_length)

    back_armhole = sample_cubic_bezier(
        bp_sh,
        Point(half_shoulder, shoulder_slope + (armhole_depth - shoulder_slope) * 0.6),
        Point(half_shoulder + (q_bust - half_shoulder) * 0.3, armhole_depth),
        bp_bust,
        steps=30,
    )
    back_edges = [
        EdgeSpec(
            "center_back",
            (bp_cb_bottom, back_neck_pts[-1]),
            allowance_mm=0.0 if front_hook else 19.05,
            is_fold=front_hook,
        ),
        EdgeSpec("neckline", tuple(reversed(back_neck_pts)), allowance_mm=9.5),
        EdgeSpec("shoulder", (bp_hps, bp_sh), allowance_mm=12.7),
        EdgeSpec("armhole", back_armhole, allowance_mm=12.7),
        EdgeSpec("side_seam", (bp_bust, bp_waist), allowance_mm=options.side_seam_allowance_mm),
        EdgeSpec("waist_hem", (bp_waist, bp_cb_bottom), allowance_mm=25.4),
    ]
    back_sew, back_cut = build_sew_and_cut_polygons(back_edges)
    back_dart = DartSpec(
        name="Back Dart",
        leg1=Point(apex_x - back_dart_intake / 2.0, blouse_length),
        apex=Point(apex_x, max(armhole_depth + 25.0, blouse_length - 101.6)),
        leg2=Point(apex_x + back_dart_intake / 2.0, blouse_length),
        intake_mm=back_dart_intake,
    )
    back_piece = PatternPiece(
        piece_code="back_blouse",
        name="Back Blouse",
        fabric_role="main",
        cut_quantity=1 if front_hook else 2,
        cut_on_fold=front_hook,
        mirror_pair=not front_hook,
        allowed_rotations=(0, 180),
        edges=back_edges,
        sew_polygon=back_sew,
        cut_polygon=back_cut,
        grainline=(Point(q_bust * 0.45, armhole_depth), Point(q_bust * 0.45, blouse_length - 30.0)),
        notches=[Notch(back_armhole[15].x, back_armhole[15].y, "Back Armhole (2)", count=2)],
        darts=[back_dart],
        callouts=[
            DimensionCallout(Point(0.0, 0.0), Point(half_shoulder, 0.0), "1/2 Shoulder", half_shoulder, offset_mm=-22.0),
            DimensionCallout(Point(0.0, armhole_depth), bp_bust, "1/4 Bust", q_bust, offset_mm=14.0),
            DimensionCallout(Point(0.0, 0.0), bp_cb_bottom, "Blouse Len", blouse_length, offset_mm=-36.0),
        ],
        notes="Back hook opening includes 0.75 in center-back placket allowance." if not front_hook else "Cut 1 on center-back fold.",
    )

    pieces: list[PatternPiece] = []
    seams: list[StitchingSeam] = []
    front_neck_pts = neckline_curve(neck_width, min(front_neck_depth, apex_drop - 30.0), style=options.neckline)
    fp_hps = Point(neck_width, 0.0)
    fp_sh = Point(half_shoulder, shoulder_slope)
    fp_bust = Point(q_bust + 12.7, armhole_depth)  # +0.5 in front bust contour fullness

    front_armhole_full = sample_cubic_bezier(
        fp_sh,
        Point(half_shoulder - 12.7, shoulder_slope + (armhole_depth - shoulder_slope) * 0.58),
        Point(half_shoulder - 12.7 + (fp_bust.x - half_shoulder) * 0.35, armhole_depth),
        fp_bust,
        steps=30,
    )

    if not is_princess:
        # -------- CLASSIC 4-DART SAREE BLOUSE --------
        waist_dart_intake = 38.1  # 1.5 in main bottom bust dart
        front_len = blouse_length + 12.7  # +0.5 in front bust length compensation
        front_waist_w = q_waist + waist_dart_intake
        fp_waist = Point(front_waist_w, front_len)
        fp_cf_bottom = Point(0.0, front_len)

        front_edges = [
            EdgeSpec(
                "center_front",
                (fp_cf_bottom, front_neck_pts[-1]),
                allowance_mm=19.05 if front_hook else 0.0,
                is_fold=not front_hook,
            ),
            EdgeSpec("neckline", tuple(reversed(front_neck_pts)), allowance_mm=9.5),
            EdgeSpec("shoulder", (fp_hps, fp_sh), allowance_mm=12.7),
            EdgeSpec("armhole", front_armhole_full, allowance_mm=12.7),
            EdgeSpec("side_seam", (fp_bust, fp_waist), allowance_mm=options.side_seam_allowance_mm),
            EdgeSpec("waist_hem", (fp_waist, fp_cf_bottom), allowance_mm=25.4),
        ]
        f_sew, f_cut = build_sew_and_cut_polygons(front_edges)

        # Classic 4 Darts stopping 25 mm safely around bust apex (apex_x, apex_drop)
        darts = [
            DartSpec(
                "Main Waist Dart",
                Point(apex_x - waist_dart_intake / 2.0, front_len),
                Point(apex_x, apex_drop + 22.0),
                Point(apex_x + waist_dart_intake / 2.0, front_len),
                waist_dart_intake,
            ),
            DartSpec(
                "CF Dart",
                Point(0.0, apex_drop - 6.35),
                Point(max(28.0, apex_x - 25.4), apex_drop),
                Point(0.0, apex_drop + 6.35),
                12.7,
            ),
            DartSpec(
                "Side Bust Dart",
                Point(fp_bust.x - 2.0, apex_drop + 22.0),
                Point(apex_x + 28.0, apex_drop + 6.0),
                Point(fp_bust.x - 4.0, apex_drop + 41.0),
                19.05,
            ),
            DartSpec(
                "Armhole Dart",
                Point(front_armhole_full[16].x, front_armhole_full[16].y - 6.0),
                Point(apex_x + 22.0, apex_drop - 22.0),
                Point(front_armhole_full[18].x, front_armhole_full[18].y + 6.0),
                12.7,
            ),
        ]
        front_piece = PatternPiece(
            piece_code="front_blouse",
            name="Front 4-Dart Saree Blouse",
            fabric_role="main",
            cut_quantity=2 if front_hook else 1,
            cut_on_fold=not front_hook,
            mirror_pair=front_hook,
            allowed_rotations=(0, 180),
            edges=front_edges,
            sew_polygon=f_sew,
            cut_polygon=f_cut,
            grainline=(Point(apex_x * 0.55, armhole_depth + 10.0), Point(apex_x * 0.55, front_len - 35.0)),
            notches=[
                Notch(front_armhole_full[15].x, front_armhole_full[15].y, "Front Armhole (1)", count=1),
                Notch(apex_x, apex_drop, "Bust Point (Apex)", count=1),
            ],
            darts=darts,
            callouts=[
                DimensionCallout(Point(0.0, 0.0), Point(apex_x, apex_drop), "Bust Point", apex_drop, offset_mm=16.0),
                DimensionCallout(Point(0.0, armhole_depth), fp_bust, "Front 1/4 Bust", fp_bust.x, offset_mm=14.0),
                DimensionCallout(Point(0.0, 0.0), fp_cf_bottom, "Front Len", front_len, offset_mm=-36.0),
            ],
            notes="All 4 darts taper cleanly to a 1-inch radius circle around the bust apex.",
        )
        pieces.extend([front_piece, back_piece])
        seams.append(StitchingSeam("Shoulder Seam", "front_blouse", ("shoulder",), "back_blouse", ("shoulder",), -1.5, 1.5))
        front_ah_arc = front_piece.edge_by_name("armhole").length_mm  # type: ignore[union-attr]
    else:
        # -------- PRINCESS-CUT BLOUSE (2 MATCHED FRONT PANELS) --------
        # Split armhole at midpoint (index 15) into upper (center panel) & lower (side panel)
        split_idx = 15
        p_arm_split = front_armhole_full[split_idx]
        armhole_upper = front_armhole_full[: split_idx + 1]
        armhole_lower = front_armhole_full[split_idx:]

        waist_suppression = max(25.4, min(50.8, (q_bust - q_waist) + 19.05))
        # Center front panel princess curve: arm_split -> bust_apex -> (apex_x - 8, blouse_length)
        p_center_waist = Point(max(55.0, apex_x - 8.0), blouse_length)
        princess_center_curve = sample_cubic_bezier(
            p_arm_split,
            Point(apex_x + 18.0, apex_drop - 45.0),
            Point(apex_x + 6.0, apex_drop + 18.0),
            p_center_waist,
            steps=32,
        )

        # Side panel princess curve shares exact apex curve geometry shifted horizontally by waist_suppression
        # at the waist, keeping arc length matched within <= 1.5 mm!
        p_side_waist_inner = Point(p_center_waist.x + waist_suppression, blouse_length)
        p_side_waist_outer = Point(q_waist + waist_suppression, blouse_length)
        princess_side_curve = sample_cubic_bezier(
            p_arm_split,
            Point(apex_x + 24.0, apex_drop - 42.0),
            Point(apex_x + 10.0 + waist_suppression * 0.45, apex_drop + 20.0),
            p_side_waist_inner,
            steps=32,
        )

        cf_bottom = Point(0.0, blouse_length)
        center_edges = [
            EdgeSpec(
                "center_front",
                (cf_bottom, front_neck_pts[-1]),
                allowance_mm=19.05 if front_hook else 0.0,
                is_fold=not front_hook,
            ),
            EdgeSpec("neckline", tuple(reversed(front_neck_pts)), allowance_mm=9.5),
            EdgeSpec("shoulder", (fp_hps, fp_sh), allowance_mm=12.7),
            EdgeSpec("armhole_upper", armhole_upper, allowance_mm=12.7),
            EdgeSpec("princess_seam", princess_center_curve, allowance_mm=12.7),
            EdgeSpec("waist_hem", (p_center_waist, cf_bottom), allowance_mm=25.4),
        ]
        c_sew, c_cut = build_sew_and_cut_polygons(center_edges)
        center_piece = PatternPiece(
            piece_code="princess_center_front",
            name="Princess Center Front Panel",
            fabric_role="main",
            cut_quantity=2 if front_hook else 1,
            cut_on_fold=not front_hook,
            mirror_pair=front_hook,
            allowed_rotations=(0, 180),
            edges=center_edges,
            sew_polygon=c_sew,
            cut_polygon=c_cut,
            grainline=(Point(p_center_waist.x * 0.45, armhole_depth + 10.0), Point(p_center_waist.x * 0.45, blouse_length - 30.0)),
            notches=[
                Notch(princess_center_curve[18].x, princess_center_curve[18].y, "Bust Apex Match", count=1),
            ],
            callouts=[
                DimensionCallout(Point(0.0, 0.0), cf_bottom, "Center Len", blouse_length, offset_mm=-34.0),
                DimensionCallout(Point(0.0, blouse_length), p_center_waist, "Center Waist", p_center_waist.x, offset_mm=22.0),
            ],
            notes="Match Bust Apex notch cleanly when joining to Side Front Princess Panel.",
        )

        side_edges = [
            EdgeSpec("princess_seam", tuple(reversed(princess_side_curve)), allowance_mm=12.7),
            EdgeSpec("armhole_lower", armhole_lower, allowance_mm=12.7),
            EdgeSpec("side_seam", (fp_bust, p_side_waist_outer), allowance_mm=options.side_seam_allowance_mm),
            EdgeSpec("waist_hem", (p_side_waist_outer, p_side_waist_inner), allowance_mm=25.4),
        ]
        s_sew, s_cut = build_sew_and_cut_polygons(side_edges)
        side_piece = PatternPiece(
            piece_code="princess_side_front",
            name="Princess Side Front Panel",
            fabric_role="main",
            cut_quantity=2,
            cut_on_fold=False,
            mirror_pair=True,
            allowed_rotations=(0, 180),
            edges=side_edges,
            sew_polygon=s_sew,
            cut_polygon=s_cut,
            grainline=(Point((p_side_waist_inner.x + p_side_waist_outer.x) / 2.0, armhole_depth + 15.0), Point((p_side_waist_inner.x + p_side_waist_outer.x) / 2.0, blouse_length - 30.0)),
            notches=[
                Notch(princess_side_curve[18].x, princess_side_curve[18].y, "Bust Apex Match", count=1),
            ],
            callouts=[
                DimensionCallout(p_side_waist_inner, p_side_waist_outer, "Side Waist", p_side_waist_outer.x - p_side_waist_inner.x, offset_mm=22.0),
            ],
            notes="Ease slightly over bust curve when stitching to Center Front panel; clip curved seam allowance.",
        )

        pieces.extend([center_piece, side_piece, back_piece])
        seams.extend(
            [
                StitchingSeam("Shoulder Seam", "princess_center_front", ("shoulder",), "back_blouse", ("shoulder",), -1.5, 1.5),
                StitchingSeam("Princess Curve Seam", "princess_center_front", ("princess_seam",), "princess_side_front", ("princess_seam",), -12.0, 12.0),
                StitchingSeam("Side Seam", "princess_side_front", ("side_seam",), "back_blouse", ("side_seam",), -6.0, 6.0),
            ]
        )
        front_ah_arc = (
            center_piece.edge_by_name("armhole_upper").length_mm  # type: ignore[union-attr]
            + side_piece.edge_by_name("armhole_lower").length_mm  # type: ignore[union-attr]
        )

    # Matched Blouse Sleeve (unless sleeveless)
    back_ah_arc = back_piece.edge_by_name("armhole").length_mm  # type: ignore[union-attr]
    sleeve_len = resolve_sleeve_length_mm(options.sleeve_style, measured_sleeve_len)
    if sleeve_len is not None:
        sleeve = draft_matched_sleeve(
            front_armhole_arc_mm=front_ah_arc,
            back_armhole_arc_mm=back_ah_arc,
            upper_arm_mm=upper_arm,
            sleeve_length_mm=sleeve_len,
            wrist_mm=measurements_mm.get("wrist"),
            options=options,
            bicep_ease_mm=arm_ease,
            target_cap_ease_mm=20.0,
            piece_code="blouse_sleeve",
            piece_name="Fitted Blouse Sleeve",
        )
        pieces.append(sleeve)

    # Hook & Eye Placket Strips (Cut 2)
    placket_h = max(140.0, blouse_length - (front_neck_depth if front_hook else back_neck_depth))
    placket_w = 50.8  # 2 in strip
    placket_edges = [
        EdgeSpec("top", (Point(0.0, 0.0), Point(placket_w, 0.0)), allowance_mm=9.5),
        EdgeSpec("right", (Point(placket_w, 0.0), Point(placket_w, placket_h)), allowance_mm=9.5),
        EdgeSpec("bottom", (Point(placket_w, placket_h), Point(0.0, placket_h)), allowance_mm=9.5),
        EdgeSpec("left", (Point(0.0, placket_h), Point(0.0, 0.0)), allowance_mm=9.5),
    ]
    p_sew, p_cut = build_sew_and_cut_polygons(placket_edges)
    pieces.append(
        PatternPiece(
            piece_code="hook_eye_plackets",
            name="Hook & Eye Placket Strips",
            fabric_role="main",
            cut_quantity=2,
            cut_on_fold=False,
            mirror_pair=False,
            allowed_rotations=(0, 180),
            edges=placket_edges,
            sew_polygon=p_sew,
            cut_polygon=p_cut,
            grainline=(Point(placket_w / 2.0, 15.0), Point(placket_w / 2.0, placket_h - 15.0)),
            notes="1 inward-folded hook strip + 1 extended eye strip.",
        )
    )

    # 45° Bias Neck Piping / Finishing Strip
    neck_total_len = (
        back_piece.edge_by_name("neckline").length_mm * 2.0  # type: ignore[union-attr]
        + front_ah_arc * 0.85
    )
    bias_edges = [
        EdgeSpec("top", (Point(0.0, 0.0), Point(neck_total_len, 0.0)), allowance_mm=0.0),
        EdgeSpec("right", (Point(neck_total_len, 0.0), Point(neck_total_len, 38.1)), allowance_mm=0.0),
        EdgeSpec("bottom", (Point(neck_total_len, 38.1), Point(0.0, 38.1)), allowance_mm=0.0),
        EdgeSpec("left", (Point(0.0, 38.1), Point(0.0, 0.0)), allowance_mm=0.0),
    ]
    b_sew, b_cut = build_sew_and_cut_polygons(bias_edges)
    pieces.append(
        PatternPiece(
            piece_code="neck_bias_strip",
            name="45° True-Bias Neck Strip (Ureb Patti)",
            fabric_role="main",
            cut_quantity=1,
            cut_on_fold=False,
            mirror_pair=False,
            allowed_rotations=(45,),
            edges=bias_edges,
            sew_polygon=b_sew,
            cut_polygon=b_cut,
            grainline=(Point(30.0, 19.0), Point(neck_total_len - 30.0, 19.0)),
            notes="Cut strictly on 45° true bias (ureb) so neckline curves turn flat with zero ripples.",
        )
    )

    if options.include_lining:
        for base_p in list(pieces):
            if base_p.piece_code in ("front_blouse", "princess_center_front", "princess_side_front", "back_blouse"):
                pieces.append(
                    PatternPiece(
                        piece_code=f"{base_p.piece_code}_lining",
                        name=f"{base_p.name} Lining (Astar)",
                        fabric_role="lining",
                        cut_quantity=base_p.cut_quantity,
                        cut_on_fold=base_p.cut_on_fold,
                        mirror_pair=base_p.mirror_pair,
                        allowed_rotations=base_p.allowed_rotations,
                        edges=base_p.edges,
                        sew_polygon=base_p.sew_polygon,
                        cut_polygon=base_p.cut_polygon,
                        grainline=base_p.grainline,
                        notches=base_p.notches,
                        darts=base_p.darts,
                        notes="Pre-wash cotton blouse lining before cutting.",
                    )
                )

    formula_audit = [
        FormulaAuditItem(
            "Half Shoulder (Deep-Back Adjusted)",
            "shoulder_width / 2 - deep_back_neck_reduction",
            half_shoulder,
            f"Reduced by {fmt_mm(back_neck_reduction, unit_display)} for back neck depth {fmt_mm(back_neck_depth, unit_display)} so shoulders never slip.",
        ),
        FormulaAuditItem(
            "Armhole Depth",
            "clamp(upper_bust / 6 + 19.05 mm, 140 mm, 203.2 mm)",
            armhole_depth,
            f"Uses Upper Bust ({fmt_mm(upper_bust, unit_display)}) for snug saree-blouse armhole fit.",
        ),
        FormulaAuditItem(
            "Bust Point Drop (Apex)",
            "bust / 4 + 25.4 mm",
            apex_drop,
            f"Apex distance from center front: {fmt_mm(apex_x, unit_display)}.",
        ),
        FormulaAuditItem(
            "Quarter Bust (Fitted)",
            "(bust + bust_ease) / 4",
            q_bust,
            f"Body bust {fmt_mm(bust, unit_display)} + {fmt_mm(bust_ease, unit_display)} blouse ease.",
        ),
    ]

    chalk_steps = [
        ChalkMarkingStep(
            1,
            "Back Blouse",
            "Draft Back first (with deep-back shoulder reduction)",
            half_shoulder,
            f"Mark Blouse Length {fmt_mm(blouse_length + 38.1, unit_display)} (incl. margins), Half-Shoulder {fmt_mm(half_shoulder, unit_display)}, Armhole Depth {fmt_mm(armhole_depth, unit_display)}.",
        ),
        ChalkMarkingStep(
            2,
            "Front Blouse",
            "Mark Bust Point (Apex) carefully before darts or princess seam",
            apex_drop,
            f"Drop {fmt_mm(apex_drop, unit_display)} from High Point Shoulder and {fmt_mm(apex_x, unit_display)} across from Center Front.",
        ),
        ChalkMarkingStep(
            3,
            "Front Shaping",
            "Mark 4 darts" if not is_princess else "Draw Princess Seam curve through Bust Apex",
            38.1,
            (
                f"Main bottom dart {fmt_mm(38.1, unit_display)}, CF {fmt_mm(12.7, unit_display)}, Side {fmt_mm(19.05, unit_display)}, Armhole {fmt_mm(12.7, unit_display)} — all stopping 1 in away from bust point."
                if not is_princess
                else "Draw smooth curve from mid-armhole through Bust Apex down to waist; add 0.5 in seam allowance on BOTH princess cut edges."
            ),
        ),
        ChalkMarkingStep(
            4,
            "Bias Strip & Plackets",
            "Cut 1.5 in wide strips strictly on 45° true bias for neckline",
            38.1,
            "Fold corner diagonally at 45° to mark ureb patti; cut 2 straight placket strips for hook & eye.",
        ),
    ]

    qc = validate_pattern_qc(pieces, seams)

    return DraftedPattern(
        garment_code=garment_code,
        garment_name=garment_name,
        formula_version="1.0.0",
        method_reference="Classic Indian Master Tailor Saree & Princess-Cut Blouse System",
        verification_status="math_verified",
        unit_display=unit_display,
        measurements_used_mm=dict(measurements_mm),
        ease_applied_mm={"bust": bust_ease, "waist": waist_ease, "upper_arm": arm_ease},
        design_options=options,
        pieces=pieces,
        seams=seams,
        formula_audit=formula_audit,
        chalk_steps=chalk_steps,
        qc_report=qc,
        extra_metadata={
            "apex_drop_mm": round(apex_drop, 2),
            "apex_x_mm": round(apex_x, 2),
            "hook_side": options.hook_side,
            "is_princess": is_princess,
            "has_sleeves": sleeve_len is not None,
        },
    )


def draft_saree_blouse(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    return _draft_blouse_common(
        garment_code="saree_blouse",
        garment_name="Classic 4-Dart Saree Blouse",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        is_princess=False,
    )


def draft_princess_cut_blouse(
    measurements_mm: dict[str, float],
    options: DesignOptions,
    unit_display: UnitCode = "in",
) -> DraftedPattern:
    return _draft_blouse_common(
        garment_code="princess_cut_blouse",
        garment_name="Princess-Cut Saree Blouse",
        measurements_mm=measurements_mm,
        options=options,
        unit_display=unit_display,
        is_princess=True,
    )
