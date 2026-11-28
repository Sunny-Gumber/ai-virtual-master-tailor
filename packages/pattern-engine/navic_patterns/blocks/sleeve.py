# SPDX-License-Identifier: LGPL-3.0-or-later
"""Mathematically matched set-in sleeve block and neckline facing/bias helpers."""

from __future__ import annotations

from navic_patterns.geometry import (
    DimensionCallout,
    EdgeSpec,
    Notch,
    Point,
    build_sew_and_cut_polygons,
    polyline_length,
    sample_cubic_bezier,
)
from navic_patterns.models import DesignOptions, PatternPiece


def resolve_sleeve_length_mm(
    style: str,
    measured_sleeve_length_mm: float | None,
) -> float | None:
    """Resolve finished sleeve length from style or customer measurement."""
    if style == "sleeveless":
        return None
    if measured_sleeve_length_mm is not None and measured_sleeve_length_mm > 50.0:
        if style == "short":
            return min(measured_sleeve_length_mm, 177.8)  # up to 7 in
        if style == "elbow":
            return min(max(measured_sleeve_length_mm, 240.0), 305.0)  # ~10-11 in
        if style == "three_quarter":
            return min(max(measured_sleeve_length_mm, 360.0), 460.0)  # ~15-17 in
        return measured_sleeve_length_mm
    defaults = {
        "short": 152.4,  # 6 in
        "elbow": 266.7,  # 10.5 in
        "three_quarter": 406.4,  # 16 in
        "full": 558.8,  # 22 in
    }
    return defaults.get(style, 406.4)


def draft_matched_sleeve(
    *,
    front_armhole_arc_mm: float,
    back_armhole_arc_mm: float,
    upper_arm_mm: float,
    sleeve_length_mm: float,
    wrist_mm: float | None,
    options: DesignOptions,
    bicep_ease_mm: float = 38.1,
    target_cap_ease_mm: float = 22.0,
    piece_code: str = "sleeve",
    piece_name: str = "Set-In Sleeve",
) -> PatternPiece:
    """Draft a full symmetrical-width set-in sleeve with distinct front/back cap curves.

    Solves half_bicep_width by binary search so the drafted cap Bézier arc length
    matches (front_armhole_arc + back_armhole_arc + target_cap_ease_mm) accurately,
    while never narrowing below (upper_arm + bicep_ease)/2.
    """
    total_armhole = front_armhole_arc_mm + back_armhole_arc_mm
    target_cap_arc = total_armhole + target_cap_ease_mm

    # Cap height: classic Indian/ITI proportion (~1/3 armhole depth, ~3.5-5.5 in)
    cap_height = max(88.9, min(146.0, total_armhole * 0.275))
    min_half_bicep = (upper_arm_mm + bicep_ease_mm) / 2.0

    def cap_curves(half_w: float) -> tuple[tuple[Point, ...], tuple[Point, ...]]:
        # Origin at top-left of sleeve bounding box: apex at x = half_w, y = 0
        # Back side: x = 0..half_w; Front side: x = half_w..2*half_w
        p_back_under = Point(0.0, cap_height)
        p_apex = Point(half_w, 0.0)
        p_front_under = Point(2.0 * half_w, cap_height)

        # Back sleeve cap: fuller upper curve
        back_cap = sample_cubic_bezier(
            p_back_under,
            Point(half_w * 0.34, cap_height * 0.92),
            Point(half_w * 0.60, cap_height * 0.02),
            p_apex,
            steps=32,
        )
        # Front sleeve cap: slightly deeper lower scoop (classic Indian front-sleeve cut)
        front_cap = sample_cubic_bezier(
            p_apex,
            Point(half_w * 1.42, cap_height * 0.04),
            Point(half_w * 1.62, cap_height * 1.02),
            p_front_under,
            steps=32,
        )
        return back_cap, front_cap

    # Binary search half_bicep width so cap arc matches target_cap_arc
    lo = min_half_bicep
    hi = max(min_half_bicep + 120.0, total_armhole * 0.65)
    for _ in range(30):
        mid = (lo + hi) / 2.0
        b_pts, f_pts = cap_curves(mid)
        arc = polyline_length(b_pts) + polyline_length(f_pts)
        if arc < target_cap_arc:
            lo = mid
        else:
            hi = mid
    half_bicep = round((lo + hi) / 2.0, 2)
    back_cap_pts, front_cap_pts = cap_curves(half_bicep)
    cap_pts = back_cap_pts + front_cap_pts[1:]

    # Hem/mohri width tapers gracefully from bicep to wrist/elbow opening
    if options.sleeve_style == "full" and wrist_mm:
        hem_opening = max(wrist_mm + 44.5, 190.0)  # wrist + 1.75 in pull-on ease
    elif options.sleeve_style == "three_quarter":
        base_wrist = wrist_mm or (upper_arm_mm * 0.56)
        hem_opening = max(base_wrist + 76.2, upper_arm_mm * 0.78)
    elif options.sleeve_style == "elbow":
        hem_opening = max(upper_arm_mm * 0.88 + 25.4, 240.0)
    else:  # short sleeve
        hem_opening = max(upper_arm_mm + bicep_ease_mm * 0.8, 260.0)

    half_hem = min(half_bicep, hem_opening / 2.0)
    full_w = 2.0 * half_bicep
    hem_left_x = half_bicep - half_hem
    hem_right_x = half_bicep + half_hem
    hem_y = max(sleeve_length_mm, cap_height + 40.0)

    edges = [
        EdgeSpec("sleeve_cap", cap_pts, allowance_mm=options.standard_seam_allowance_mm),
        EdgeSpec(
            "front_underarm",
            (Point(full_w, cap_height), Point(hem_right_x, hem_y)),
            allowance_mm=25.4,  # 1 in sleeve side alteration margin
        ),
        EdgeSpec(
            "sleeve_hem",
            (Point(hem_right_x, hem_y), Point(hem_left_x, hem_y)),
            allowance_mm=options.hem_allowance_mm,
        ),
        EdgeSpec(
            "back_underarm",
            (Point(hem_left_x, hem_y), Point(0.0, cap_height)),
            allowance_mm=25.4,
        ),
    ]
    sew_poly, cut_poly = build_sew_and_cut_polygons(edges)

    notches = [
        Notch(half_bicep, 0.0, "Shoulder Apex", count=1),
        Notch(front_cap_pts[16].x, front_cap_pts[16].y, "Front (1)", count=1),
        Notch(back_cap_pts[16].x, back_cap_pts[16].y, "Back (2)", count=2),
    ]
    callouts = [
        DimensionCallout(Point(0.0, cap_height), Point(full_w, cap_height), "Bicep Width", full_w, offset_mm=-22.0),
        DimensionCallout(Point(half_bicep, 0.0), Point(half_bicep, hem_y), "Sleeve Len", hem_y, offset_mm=22.0),
        DimensionCallout(Point(hem_left_x, hem_y), Point(hem_right_x, hem_y), "Mohri / Cuff", 2.0 * half_hem, offset_mm=24.0),
    ]

    return PatternPiece(
        piece_code=piece_code,
        name=piece_name,
        fabric_role="main",
        cut_quantity=2,
        cut_on_fold=False,
        mirror_pair=True,
        allowed_rotations=(0, 180),
        edges=edges,
        sew_polygon=sew_poly,
        cut_polygon=cut_poly,
        grainline=(Point(half_bicep, cap_height * 0.45), Point(half_bicep, hem_y - 35.0)),
        notches=notches,
        callouts=callouts,
        notes=f"Cap height {cap_height:.1f} mm; total cap arc {polyline_length(cap_pts):.1f} mm matched to armhole ({total_armhole:.1f} mm).",
    )


def draft_neck_facing(
    *,
    piece_code: str,
    piece_name: str,
    neck_curve_pts: tuple[Point, ...],
    facing_width_mm: float = 38.1,
    seam_allowance_mm: float = 9.5,
) -> PatternPiece:
    """Draft a shaped neckline facing cut on the fold matching the exact neckline curve."""
    # Outer boundary offset cleanly outward by facing_width_mm
    p_top = neck_curve_pts[0]
    p_bottom = neck_curve_pts[-1]
    outer_pts = tuple(
        Point(pt.x + facing_width_mm * (0.85 if pt.x > 0 else 0.0), pt.y + facing_width_mm)
        for pt in reversed(neck_curve_pts)
    )
    # Snap outer bottom point strictly onto x=0 fold line and outer top to shoulder line
    outer_adjusted = list(outer_pts)
    outer_adjusted[0] = Point(0.0, p_bottom.y + facing_width_mm)
    outer_adjusted[-1] = Point(p_top.x + facing_width_mm, p_top.y + 6.0)

    edges = [
        EdgeSpec("center_fold", (Point(0.0, p_bottom.y + facing_width_mm), p_bottom), allowance_mm=0.0, is_fold=True),
        EdgeSpec("neckline", tuple(reversed(neck_curve_pts)), allowance_mm=seam_allowance_mm),
        EdgeSpec("shoulder_edge", (p_top, outer_adjusted[-1]), allowance_mm=12.7),
        EdgeSpec("outer_edge", tuple(reversed(outer_adjusted)), allowance_mm=6.35),
    ]
    sew_poly, cut_poly = build_sew_and_cut_polygons(edges)
    return PatternPiece(
        piece_code=piece_code,
        name=piece_name,
        fabric_role="main",
        cut_quantity=1,
        cut_on_fold=True,
        mirror_pair=False,
        allowed_rotations=(0, 180),
        edges=edges,
        sew_polygon=sew_poly,
        cut_polygon=cut_poly,
        grainline=(Point(18.0, p_bottom.y + 8.0), Point(18.0, p_bottom.y + facing_width_mm - 6.0)),
        callouts=[
            DimensionCallout(p_bottom, Point(0.0, p_bottom.y + facing_width_mm), "Facing W", facing_width_mm, offset_mm=-22.0),
        ],
        notes="Fuse lightweight paper buckram/canvas before stitching for a crisp neckline.",
    )
