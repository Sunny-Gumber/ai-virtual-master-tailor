# SPDX-License-Identifier: LGPL-3.0-or-later
"""2D parametric garment geometry, Bézier curves, Shapely seam-allowance offsetting, and CAD SVG."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

UnitCode = Literal["in", "cm"]
MM_PER_INCH = 25.4
MM_PER_CM = 10.0


@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def as_tuple(self) -> tuple[float, float]:
        return (round(self.x, 3), round(self.y, 3))


@dataclass(frozen=True)
class EdgeSpec:
    """Named edge along a pattern piece sewing outline with its specific seam allowance."""

    name: str
    points: tuple[Point, ...]
    allowance_mm: float = 12.7
    is_fold: bool = False

    @property
    def length_mm(self) -> float:
        return polyline_length(self.points)


@dataclass(frozen=True)
class Notch:
    x: float
    y: float
    label: str
    count: int = 1  # 1 = single front notch, 2 = double back notch


@dataclass(frozen=True)
class DartSpec:
    name: str
    leg1: Point
    apex: Point
    leg2: Point
    intake_mm: float


@dataclass(frozen=True)
class DimensionCallout:
    start: Point
    end: Point
    label: str
    value_mm: float
    offset_mm: float = 18.0


def fmt_mm(value_mm: float, unit: UnitCode = "in") -> str:
    if unit == "in":
        val = round(value_mm / MM_PER_INCH, 2)
        return f'{val}"'
    val = round(value_mm / MM_PER_CM, 1)
    return f"{val} cm"


def fmt_num(value_mm: float, unit: UnitCode = "in") -> float:
    return round(value_mm / (MM_PER_INCH if unit == "in" else MM_PER_CM), 2)


def sample_cubic_bezier(
    p0: Point, p1: Point, p2: Point, p3: Point, steps: int = 36
) -> tuple[Point, ...]:
    """Sample a cubic Bézier curve deterministically into ordered 2D points."""
    t = np.linspace(0.0, 1.0, steps + 1)
    mt = 1.0 - t
    x = (
        (mt**3) * p0.x
        + 3.0 * (mt**2) * t * p1.x
        + 3.0 * mt * (t**2) * p2.x
        + (t**3) * p3.x
    )
    y = (
        (mt**3) * p0.y
        + 3.0 * (mt**2) * t * p1.y
        + 3.0 * mt * (t**2) * p2.y
        + (t**3) * p3.y
    )
    return tuple(Point(float(xi), float(yi)) for xi, yi in zip(x, y, strict=True))


def polyline_length(points: tuple[Point, ...] | list[Point]) -> float:
    """Compute exact Euclidean arc length of an ordered polyline in mm."""
    if len(points) < 2:
        return 0.0
    total = 0.0
    for a, b in zip(points[:-1], points[1:], strict=True):
        total += math.hypot(b.x - a.x, b.y - a.y)
    return round(total, 3)


def assemble_closed_ring(edges: list[EdgeSpec]) -> list[Point]:
    """Concatenate ordered edge polylines into a single closed ring without duplicate joints."""
    ring: list[Point] = []
    for edge in edges:
        for pt in edge.points:
            if not ring or math.hypot(pt.x - ring[-1].x, pt.y - ring[-1].y) > 1e-3:
                ring.append(pt)
    if len(ring) >= 2 and math.hypot(ring[0].x - ring[-1].x, ring[0].y - ring[-1].y) > 1e-3:
        ring.append(ring[0])
    return ring


def build_sew_and_cut_polygons(edges: list[EdgeSpec]) -> tuple[Polygon, Polygon]:
    """Build valid Shapely polygons for the sewing line and per-edge offset cutting line.

    Fold edges (`is_fold=True`, `allowance_mm=0`) remain strictly pinned on the fold
    axis (never expanded past x=0), while every seam/hem edge expands outward by its
    configured seam allowance using Shapely GEOS geometry operations.
    """
    sew_ring = assemble_closed_ring(edges)
    sew_poly = Polygon([p.as_tuple() for p in sew_ring])
    if not sew_poly.is_valid:
        sew_poly = sew_poly.buffer(0)

    # Expand each non-fold edge outward by its specific seam/hem allowance, then take union
    # with the sewing polygon so every edge gets its exact allowance cleanly with valid corners.
    parts: list[Polygon] = [sew_poly]
    for edge in edges:
        if edge.is_fold or edge.allowance_mm <= 0.0:
            continue
        coords = [p.as_tuple() for p in edge.points]
        if len(coords) < 2:
            continue
        ls = LineString(coords)
        # Buffer around edge using flat/mitred caps & joins, keeping valid geometry
        expanded = ls.buffer(edge.allowance_mm, cap_style="square", join_style="mitre", mitre_limit=2.5)
        if isinstance(expanded, Polygon) and expanded.is_valid:
            parts.append(expanded)

    cut_geom = unary_union(parts)
    if not cut_geom.is_valid:
        cut_geom = cut_geom.buffer(0)

    # Strictly clip to fold line (x >= fold_x) for any piece cut on the fold
    fold_edges = [e for e in edges if e.is_fold]
    if fold_edges:
        fold_x = min(p.x for e in fold_edges for p in e.points)
        minx, miny, maxx, maxy = cut_geom.bounds
        clip_box = Polygon(
            [
                (fold_x, miny - 5.0),
                (maxx + 5.0, miny - 5.0),
                (maxx + 5.0, maxy + 5.0),
                (fold_x, maxy + 5.0),
            ]
        )
        cut_geom = cut_geom.intersection(clip_box)
        if not cut_geom.is_valid:
            cut_geom = cut_geom.buffer(0)

    if not isinstance(cut_geom, Polygon):
        # Pick largest polygon if intersection produced tiny slivers
        cut_geom = max(list(cut_geom.geoms), key=lambda g: g.area)

    return sew_poly, cut_geom


def polygon_to_svg_path(poly: Polygon) -> str:
    coords = list(poly.exterior.coords)
    if not coords:
        return ""
    cmds = [f"M {coords[0][0]:.2f} {coords[0][1]:.2f}"]
    for x, y in coords[1:]:
        cmds.append(f"L {x:.2f} {y:.2f}")
    cmds.append("Z")
    return " ".join(cmds)


def neckline_curve(
    neck_width_mm: float,
    neck_depth_mm: float,
    style: str = "round",
) -> tuple[Point, ...]:
    """Generate a smooth neckline curve from shoulder-neck point (neck_width, 0) to CF (0, depth)."""
    p_top = Point(neck_width_mm, 0.0)
    p_bottom = Point(0.0, neck_depth_mm)

    if style == "v_neck":
        return sample_cubic_bezier(
            p_top,
            Point(neck_width_mm * 0.72, neck_depth_mm * 0.34),
            Point(neck_width_mm * 0.28, neck_depth_mm * 0.72),
            p_bottom,
            steps=24,
        )
    if style == "square":
        corner = Point(neck_width_mm, neck_depth_mm)
        return (p_top, corner, p_bottom)
    if style == "sweetheart":
        mid = Point(neck_width_mm * 0.45, neck_depth_mm * 0.96)
        c1 = sample_cubic_bezier(
            p_top,
            Point(neck_width_mm * 0.98, neck_depth_mm * 0.55),
            Point(neck_width_mm * 0.78, neck_depth_mm * 1.02),
            mid,
            steps=18,
        )
        c2 = sample_cubic_bezier(
            mid,
            Point(neck_width_mm * 0.22, neck_depth_mm * 0.92),
            Point(neck_width_mm * 0.12, neck_depth_mm * 0.80),
            Point(0.0, neck_depth_mm * 0.82),
            steps=16,
        )
        return c1 + c2[1:]
    if style == "boat":
        return sample_cubic_bezier(
            p_top,
            Point(neck_width_mm * 0.78, neck_depth_mm * 0.75),
            Point(neck_width_mm * 0.35, neck_depth_mm),
            p_bottom,
            steps=28,
        )
    # Default: classic round neckline with perpendicular tangent at CF fold
    return sample_cubic_bezier(
        p_top,
        Point(neck_width_mm * 0.95, neck_depth_mm * 0.62),
        Point(neck_width_mm * 0.48, neck_depth_mm),
        p_bottom,
        steps=28,
    )


def render_piece_svg(
    *,
    piece_name: str,
    cut_instruction: str,
    sew_polygon: Polygon,
    cut_polygon: Polygon,
    edges: list[EdgeSpec],
    notches: list[Notch],
    darts: list[DartSpec],
    callouts: list[DimensionCallout],
    grainline: tuple[Point, Point],
    unit: UnitCode = "in",
) -> str:
    """Render a crisp, beginner-readable technical CAD SVG for a single pattern piece."""
    minx, miny, maxx, maxy = cut_polygon.bounds
    pad_left = 75.0
    pad_right = 95.0
    pad_top = 65.0
    pad_bottom = 65.0
    vx = minx - pad_left
    vy = miny - pad_top
    vw = (maxx - minx) + pad_left + pad_right
    vh = (maxy - miny) + pad_top + pad_bottom

    sew_d = polygon_to_svg_path(sew_polygon)
    cut_d = polygon_to_svg_path(cut_polygon)

    # Fold edge highlight
    fold_lines_svg = []
    for e in edges:
        if e.is_fold and len(e.points) >= 2:
            p0, p1 = e.points[0], e.points[-1]
            mid_y = (p0.y + p1.y) / 2.0
            fold_lines_svg.append(
                f'<line x1="{p0.x:.2f}" y1="{p0.y:.2f}" x2="{p1.x:.2f}" y2="{p1.y:.2f}" '
                f'stroke="#1B314C" stroke-width="3.2" stroke-dasharray="10 5" />'
                f'<text x="{p0.x - 12:.2f}" y="{mid_y:.2f}" fill="#1B314C" font-size="13" '
                f'font-weight="700" text-anchor="middle" '
                f'transform="rotate(-90 {p0.x - 12:.2f} {mid_y:.2f})">CUT ON FOLD</text>'
            )

    # Darts SVG
    darts_svg = []
    for d in darts:
        darts_svg.append(
            f'<polygon points="{d.leg1.x:.2f},{d.leg1.y:.2f} {d.apex.x:.2f},{d.apex.y:.2f} '
            f'{d.leg2.x:.2f},{d.leg2.y:.2f}" fill="#9E3A26" fill-opacity="0.12" '
            f'stroke="#9E3A26" stroke-width="1.6" stroke-dasharray="5 3" />'
            f'<circle cx="{d.apex.x:.2f}" cy="{d.apex.y:.2f}" r="3.5" fill="#9E3A26" />'
            f'<text x="{d.apex.x + 8:.2f}" y="{d.apex.y + 4:.2f}" font-size="11" '
            f'font-weight="600" fill="#9E3A26">{d.name} ({fmt_mm(d.intake_mm, unit)})</text>'
        )

    # Notches SVG
    notches_svg = []
    for n in notches:
        notches_svg.append(
            f'<circle cx="{n.x:.2f}" cy="{n.y:.2f}" r="4.2" fill="#B57D24" stroke="#FFFFFF" stroke-width="1.4" />'
            f'<text x="{n.x + 8:.2f}" y="{n.y - 4:.2f}" font-size="10.5" font-weight="600" fill="#7A5212">{n.label}</text>'
        )

    # Dimension callouts SVG
    callouts_svg = []
    for c in callouts:
        dx = c.end.x - c.start.x
        dy = c.end.y - c.start.y
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length
        sx = c.start.x + nx * c.offset_mm
        sy = c.start.y + ny * c.offset_mm
        ex = c.end.x + nx * c.offset_mm
        ey = c.end.y + ny * c.offset_mm
        mx, my = (sx + ex) / 2.0, (sy + ey) / 2.0
        text_label = f"{c.label}: {fmt_mm(c.value_mm, unit)}"
        callouts_svg.append(
            f'<g class="dim-callout">'
            f'<line x1="{sx:.2f}" y1="{sy:.2f}" x2="{ex:.2f}" y2="{ey:.2f}" stroke="#236B4A" stroke-width="1.4" />'
            f'<circle cx="{sx:.2f}" cy="{sy:.2f}" r="2.6" fill="#236B4A" />'
            f'<circle cx="{ex:.2f}" cy="{ey:.2f}" r="2.6" fill="#236B4A" />'
            f'<rect x="{mx - 58:.2f}" y="{my - 11:.2f}" width="116" height="20" rx="5" fill="#FFFFFF" fill-opacity="0.92" stroke="#236B4A" stroke-width="0.9" />'
            f'<text x="{mx:.2f}" y="{my + 3:.2f}" font-size="11" font-weight="700" fill="#1B553A" text-anchor="middle">{text_label}</text>'
            f"</g>"
        )

    # Grainline SVG
    g0, g1 = grainline
    gmx, gmy = (g0.x + g1.x) / 2.0, (g0.y + g1.y) / 2.0
    grain_svg = (
        f'<line x1="{g0.x:.2f}" y1="{g0.y:.2f}" x2="{g1.x:.2f}" y2="{g1.y:.2f}" '
        f'stroke="#1B314C" stroke-width="1.5" marker-start="url(#arrow)" marker-end="url(#arrow)" />'
        f'<text x="{gmx + 10:.2f}" y="{gmy:.2f}" font-size="10.5" font-weight="700" '
        f'fill="#1B314C" opacity="0.85">GRAINLINE</text>'
    )

    cx = (minx + maxx) / 2.0
    cy = miny + (maxy - miny) * 0.45

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}" class="w-full h-auto" role="img" aria-label="{piece_name} pattern cutting piece">
  <defs>
    <pattern id="cadGrid" width="25.4" height="25.4" patternUnits="userSpaceOnUse">
      <path d="M 25.4 0 L 0 0 0 25.4" fill="none" stroke="#E8DFD2" stroke-width="0.7" />
    </pattern>
    <marker id="arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1B314C" />
    </marker>
  </defs>
  <rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" fill="#FCF9F4" />
  <rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" fill="url(#cadGrid)" opacity="0.65" />

  <!-- Cutting Line (with seam & hem allowances) -->
  <path d="{cut_d}" fill="#F9E2DC" fill-opacity="0.35" stroke="#9E3A26" stroke-width="2.2" stroke-dasharray="8 4" stroke-linejoin="round" />

  <!-- Sewing Line (exact stitching boundary) -->
  <path d="{sew_d}" fill="#FFFFFF" fill-opacity="0.85" stroke="#1B314C" stroke-width="2.4" stroke-linejoin="round" />

  {"".join(fold_lines_svg)}
  {"".join(darts_svg)}
  {grain_svg}
  {"".join(notches_svg)}
  {"".join(callouts_svg)}

  <!-- Center Piece Identification Block -->
  <g>
    <rect x="{cx - 92:.1f}" y="{cy - 24:.1f}" width="184" height="44" rx="8" fill="#FFFFFF" fill-opacity="0.92" stroke="#D7E3F0" stroke-width="1.2" />
    <text x="{cx:.1f}" y="{cy - 5:.1f}" font-size="13.5" font-weight="800" fill="#122236" text-anchor="middle">{piece_name}</text>
    <text x="{cx:.1f}" y="{cy + 12:.1f}" font-size="11" font-weight="600" fill="#9E3A26" text-anchor="middle">{cut_instruction}</text>
  </g>
</svg>'''
