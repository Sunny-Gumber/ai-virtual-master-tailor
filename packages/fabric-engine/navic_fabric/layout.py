# SPDX-License-Identifier: LGPL-3.0-or-later
"""Geometry-driven fabric requirement calculator & grainline/fold/nap-safe cutting layout marker.

Evaluates both folded-lengthwise (2-layer) and open-width (1-layer) valid grainline-safe
placements using Shapely collision checks, selecting the most material-efficient layout
that satisfies all fold, grainline, and nap/one-way print constraints.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any

from navic_patterns.geometry import fmt_mm, polygon_to_svg_path
from navic_patterns.models import DraftedPattern, PatternPiece
from shapely.affinity import rotate, translate
from shapely.geometry import Polygon

FABRIC_TYPE_SPECS: dict[str, dict[str, Any]] = {
    "cotton": {
        "label": "Cotton / Mulmul",
        "shrinkage_pct": 6.0,
        "recommended_needle": "Universal #11–14 (75/11–90/14)",
        "beginner_tip": "Pre-wash and steam-iron before cutting; easiest fabric for beginners.",
    },
    "rayon": {
        "label": "Rayon / Viscose",
        "shrinkage_pct": 7.0,
        "recommended_needle": "Microtex / Universal #11 (75/11)",
        "beginner_tip": "Use extra pins when cutting because rayon drapes and shifts smoothly.",
    },
    "silk": {
        "label": "Silk / Chanderi / Banarasi",
        "shrinkage_pct": 3.0,
        "recommended_needle": "Microtex #9–11 (65/9–75/11)",
        "beginner_tip": "Always test iron heat on a scrap corner and pair with pre-washed cotton lining.",
    },
    "crepe": {
        "label": "Crepe / Georgette",
        "shrinkage_pct": 2.0,
        "recommended_needle": "Microtex #9–11 (70/10)",
        "beginner_tip": "Pin pattern over tissue paper or a cotton sheet so slippery fabric does not slide.",
    },
    "linen": {
        "label": "Linen / Khadi",
        "shrinkage_pct": 5.0,
        "recommended_needle": "Universal #14 (90/14)",
        "beginner_tip": "Finish raw seams cleanly (overlock or zigzag) because linen frays quickly.",
    },
    "polyester": {
        "label": "Polyester / Blended",
        "shrinkage_pct": 1.0,
        "recommended_needle": "Universal #11 (75/11)",
        "beginner_tip": "Use low-to-medium iron heat and press seams carefully.",
    },
}


@dataclass(frozen=True)
class FabricConfig:
    fabric_width_inches: float = 44.0  # 36, 44, 54, 58, 60 (or custom)
    fabric_type: str = "cotton"
    garment_count: int = 1
    has_nap_or_one_way_print: bool = False
    print_repeat_mm: float = 0.0
    available_fabric_metres: float | None = None
    selvedge_each_side_mm: float = 12.7  # 0.5 in unusable selvedge on each side
    cutting_gap_mm: float = 10.0  # 10 mm shears clearance between pieces


@dataclass
class PlacedPiece:
    instance_id: str
    piece_code: str
    name: str
    fabric_role: str
    x_mm: float
    y_mm: float
    width_mm: float
    height_mm: float
    rotation_deg: int
    allowed_rotations: list[int]
    cut_on_fold: bool
    locked: bool
    svg_path: str


def _normalize_poly(poly: Polygon) -> Polygon:
    minx, miny, _, _ = poly.bounds
    return translate(poly, xoff=-minx, yoff=-miny)


def _orient_piece_for_bolt(poly: Polygon) -> Polygon:
    """Orient drafted piece (grainline along Y, fold at x=0) onto fabric bolt (grainline along X, fold at y=0)."""
    norm = _normalize_poly(poly)
    oriented = Polygon([(y, x) for (x, y) in norm.exterior.coords])
    if not oriented.is_valid:
        oriented = oriented.buffer(0)
    return _normalize_poly(oriented)


def _unfold_across_y0(oriented: Polygon) -> Polygon:
    """Mirror a half-width piece across its y=0 fold line to produce its full single-layer shape."""
    mirrored = Polygon([(x, -y) for (x, y) in oriented.exterior.coords])
    unfolded = oriented.union(mirrored)
    if not unfolded.is_valid:
        unfolded = unfolded.buffer(0)
    return _normalize_poly(unfolded)


def _run_packer(
    pieces: list[PatternPiece],
    *,
    strip_width: float,
    use_folded: bool,
    config: FabricConfig,
    role: str,
) -> tuple[list[PlacedPiece], float, float, list[str]]:
    """Deterministic zero-overlap Shapely polygon packer along bolt length X within width Y."""
    warnings: list[str] = []
    gap = config.cutting_gap_mm
    instances: list[tuple[PatternPiece, Polygon, list[int], str, bool]] = []

    for p in pieces:
        if p.fabric_role != role:
            continue
        allowed = [0] if config.has_nap_or_one_way_print else list(p.allowed_rotations)
        if 45 in p.allowed_rotations:
            allowed = [45]

        oriented = _orient_piece_for_bolt(p.cut_polygon)
        if use_folded:
            slots = p.cut_quantity * config.garment_count if p.cut_on_fold else math.ceil((p.cut_quantity * config.garment_count) / 2)
            pinned_fold = p.cut_on_fold
        else:
            if p.cut_on_fold:
                oriented = _unfold_across_y0(oriented)
            slots = p.cut_quantity * config.garment_count
            pinned_fold = False

        for idx in range(slots):
            inst_id = f"{p.piece_code}_{idx + 1}"
            instances.append((p, oriented, allowed, inst_id, pinned_fold))

    # Place fold-pinned pieces first (strictly along y=0), then largest area pieces first
    instances.sort(key=lambda item: (0 if item[4] else 1, -item[1].area, -item[1].bounds[3]))

    placed: list[PlacedPiece] = []
    placed_polys: list[Polygon] = []
    fold_cursor_x = gap
    max_used_x = 0.0

    for p, base_poly, allowed, inst_id, pinned_fold in instances:
        pw = base_poly.bounds[2] - base_poly.bounds[0]
        ph = base_poly.bounds[3] - base_poly.bounds[1]

        if ph > strip_width + 1.0:
            warnings.append(
                f"{p.name} width ({fmt_mm(ph, 'in')}) exceeds usable layout width ({fmt_mm(strip_width, 'in')})."
            )

        best_x, best_y, chosen_rot, chosen_poly = 0.0, 0.0, 0, base_poly

        if pinned_fold:
            cand_x = fold_cursor_x
            cand_poly = translate(base_poly, xoff=cand_x, yoff=0.0)
            while any(cand_poly.intersects(other.buffer(gap * 0.4)) for other in placed_polys):
                cand_x += 15.0
                cand_poly = translate(base_poly, xoff=cand_x, yoff=0.0)
            best_x, best_y, chosen_poly = cand_x, 0.0, cand_poly
            fold_cursor_x = cand_x + pw + gap
        else:
            # Candidate X anchors (start at gap, plus right edges of all placed pieces)
            # Candidate Y anchors (start at gap, plus bottom edges of all placed pieces)
            cand_xs = sorted({gap} | {round(pp.bounds[2] + gap, 1) for pp in placed_polys})
            cand_ys = sorted({gap} | {round(pp.bounds[3] + gap, 1) for pp in placed_polys})

            rot_options = [0, 180] if (180 in allowed and not config.has_nap_or_one_way_print) else [0]
            best_score: tuple[float, float] | None = None

            for cx in cand_xs:
                for cy in cand_ys:
                    if cy + ph > strip_width + 0.5 and cy > gap:
                        continue
                    for rot in rot_options:
                        test_poly = (
                            _normalize_poly(rotate(base_poly, rot, origin="centroid"))
                            if rot != 0
                            else base_poly
                        )
                        shifted = translate(test_poly, xoff=cx, yoff=cy)
                        if shifted.bounds[3] > strip_width + 0.5 and cy > gap:
                            continue
                        if not any(shifted.intersects(other.buffer(gap * 0.4)) for other in placed_polys):
                            # Minimize resulting total bolt length first, then X position
                            new_len = max(max_used_x, shifted.bounds[2] + gap)
                            score = (round(new_len, 1), round(cx, 1))
                            if best_score is None or score < best_score:
                                best_score = score
                                best_x, best_y, chosen_rot, chosen_poly = cx, cy, rot, shifted

            if best_score is None:
                best_x = max_used_x + gap
                best_y = gap
                chosen_poly = translate(base_poly, xoff=best_x, yoff=best_y)

        placed_polys.append(chosen_poly)
        max_used_x = max(max_used_x, chosen_poly.bounds[2] + gap)
        placed.append(
            PlacedPiece(
                instance_id=inst_id,
                piece_code=p.piece_code,
                name=p.name,
                fabric_role=p.fabric_role,
                x_mm=round(best_x, 1),
                y_mm=round(best_y, 1),
                width_mm=round(chosen_poly.bounds[2] - chosen_poly.bounds[0], 1),
                height_mm=round(chosen_poly.bounds[3] - chosen_poly.bounds[1], 1),
                rotation_deg=chosen_rot,
                allowed_rotations=allowed,
                cut_on_fold=pinned_fold,
                locked=False,
                svg_path=polygon_to_svg_path(chosen_poly),
            )
        )

    total_piece_area = sum(poly.area for poly in placed_polys)
    total_fabric_area = max(1.0, max_used_x * strip_width)
    wastage_pct = round(max(0.0, (1.0 - total_piece_area / total_fabric_area) * 100.0), 1)
    return placed, round(max_used_x, 1), wastage_pct, warnings


def _pack_role_pieces(
    pieces: list[PatternPiece],
    *,
    fabric_width_mm: float,
    config: FabricConfig,
    role: str,
) -> tuple[list[PlacedPiece], float, float, str, float, list[str]]:
    """Evaluate folded-lengthwise vs open-width layout and choose the tighter valid zero-overlap plan."""
    role_pieces = [p for p in pieces if p.fabric_role == role]
    usable_open_width = max(300.0, fabric_width_mm - 2.0 * config.selvedge_each_side_mm)
    folded_width = usable_open_width / 2.0

    # Candidate A: Open single-layer layout across full usable bolt width (allows placing sleeves
    # & facings directly beside front/back bodice — matching how master tailors save cloth!)
    open_placed, open_len, open_waste, open_warns = _run_packer(
        role_pieces,
        strip_width=usable_open_width,
        use_folded=False,
        config=config,
        role=role,
    )

    # Candidate B: Lengthwise folded layout (when all fold pieces fit in half-width)
    max_fold_w = max((p.width_mm for p in role_pieces if p.cut_on_fold), default=0.0)
    if max_fold_w > 0.0 and (max_fold_w + config.cutting_gap_mm <= folded_width):
        fold_placed, fold_len, fold_waste, fold_warns = _run_packer(
            role_pieces,
            strip_width=folded_width,
            use_folded=True,
            config=config,
            role=role,
        )
        # Prefer folded layout unless open-width saves at least 12% fabric length (and has no overflow)
        if not fold_warns and (fold_len <= open_len * 1.12 or open_warns):
            return fold_placed, fold_len, fold_waste, "folded_lengthwise", folded_width, fold_warns

    return open_placed, open_len, open_waste, "open_single_layer", usable_open_width, open_warns


def _render_cutting_layout_svg(
    *,
    placed: list[PlacedPiece],
    used_length_mm: float,
    strip_width_mm: float,
    fold_mode: str,
    has_nap: bool,
    unit: str,
) -> str:
    pad_l, pad_r, pad_t, pad_b = 58.0, 45.0, 52.0, 48.0
    total_w = max(used_length_mm, 400.0)
    vx, vy = -pad_l, -pad_t
    vw = total_w + pad_l + pad_r
    vh = strip_width_mm + pad_t + pad_b

    palette = ["#D7E3F0", "#F9E2DC", "#E4F1E9", "#F5EAD0", "#EDE4F3"]
    pieces_svg = []
    for idx, item in enumerate(placed):
        fill = palette[idx % len(palette)]
        cx = item.x_mm + item.width_mm / 2.0
        cy = item.y_mm + item.height_mm / 2.0
        rot_note = f" ({item.rotation_deg}°)" if item.rotation_deg else ""
        pieces_svg.append(
            f'<g data-piece="{item.instance_id}">'
            f'<path d="{item.svg_path}" fill="{fill}" fill-opacity="0.84" stroke="#1B314C" stroke-width="2.2" />'
            f'<text x="{cx:.1f}" y="{cy - 4:.1f}" font-size="15" font-weight="800" fill="#122236" text-anchor="middle">{item.name}{rot_note}</text>'
            f'<text x="{cx:.1f}" y="{cy + 15:.1f}" font-size="12" font-weight="600" fill="#574E45" text-anchor="middle">'
            f'{fmt_mm(item.width_mm, unit)} × {fmt_mm(item.height_mm, unit)}'  # type: ignore[arg-type]
            "</text>"
            "</g>"
        )

    fold_banner = (
        f'<line x1="0" y1="0" x2="{total_w:.1f}" y2="0" stroke="#9E3A26" stroke-width="4" stroke-dasharray="12 6" />'
        f'<text x="{total_w / 2:.1f}" y="-14" font-size="14" font-weight="800" fill="#9E3A26" text-anchor="middle">'
        "▲ FOLD EDGE (DO NOT CUT FOLD — 2 LAYERS) ▲</text>"
        if fold_mode == "folded_lengthwise"
        else f'<text x="{total_w / 2:.1f}" y="-14" font-size="14" font-weight="800" fill="#1B314C" text-anchor="middle">'
        "OPTIMIZED FULL-WIDTH LAYOUT (UNFOLDED PIECES BESIDE SLEEVES &amp; FACINGS)</text>"
    )

    nap_badge = (
        f'<text x="10" y="{strip_width_mm + 28:.1f}" font-size="13" font-weight="700" fill="#9E3A26">'
        "→ NAP / ONE-WAY PRINT LOCKED (0° ONLY — NO 180° FLIP)</text>"
        if has_nap
        else f'<text x="10" y="{strip_width_mm + 28:.1f}" font-size="13" font-weight="700" fill="#236B4A">'
        "↔ WARP GRAINLINE DIRECTION (0° / 180° PERMITTED)</text>"
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}" class="w-full h-auto" role="img" aria-label="Raw cloth cutting layout marker">
  <rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" fill="#FCF9F4" />
  <rect x="0" y="0" width="{total_w:.1f}" height="{strip_width_mm:.1f}" fill="#F6EFE6" stroke="#1B314C" stroke-width="2.5" />
  {fold_banner}
  {"".join(pieces_svg)}
  {nap_badge}
  <text x="{total_w - 8:.1f}" y="{strip_width_mm + 28:.1f}" font-size="14" font-weight="800" fill="#1B314C" text-anchor="end">
    Cutting Length: {used_length_mm / 1000.0:.2f} m ({fmt_mm(used_length_mm, unit)})
  </text>
  <text x="-24" y="{strip_width_mm / 2:.1f}" font-size="13.5" font-weight="700" fill="#1B314C" text-anchor="middle"
        transform="rotate(-90 -24 {strip_width_mm / 2:.1f})">
    Usable Layout Width: {fmt_mm(strip_width_mm, unit)}
  </text>
</svg>'''


def calculate_fabric_and_layout(
    pattern: DraftedPattern,
    config: FabricConfig,
) -> dict[str, Any]:
    """Compute exact fabric requirements and grainline-safe cutting layout from drafted pattern pieces."""
    fabric_width_mm = round(config.fabric_width_inches * 25.4, 2)
    fabric_spec = FABRIC_TYPE_SPECS.get(config.fabric_type, FABRIC_TYPE_SPECS["cotton"])
    shrinkage_pct = float(fabric_spec["shrinkage_pct"])

    main_placed, main_len_mm, main_wastage, fold_mode, strip_w, warnings = _pack_role_pieces(
        pattern.pieces,
        fabric_width_mm=fabric_width_mm,
        config=config,
        role="main",
    )

    lining_pieces = [p for p in pattern.pieces if p.fabric_role == "lining"]
    lining_len_mm = 0.0
    if lining_pieces:
        _, lining_len_mm, _, _, _, lining_warns = _pack_role_pieces(
            lining_pieces,
            fabric_width_mm=fabric_width_mm,
            config=config,
            role="lining",
        )
        warnings.extend(lining_warns)

    interfacing_pieces = [p for p in pattern.pieces if p.fabric_role == "interfacing"]
    interfacing_metres = round(
        sum((p.height_mm * p.cut_quantity) / 1000.0 for p in interfacing_pieces) * config.garment_count,
        2,
    )

    repeat_extra_mm = (
        config.print_repeat_mm * max(1, len(main_placed) // 2)
        if config.print_repeat_mm > 0
        else 0.0
    )
    shrinkage_extra_mm = main_len_mm * (shrinkage_pct / 100.0)
    straightening_mm = 60.0

    extra_allowance_metres = round((shrinkage_extra_mm + straightening_mm + repeat_extra_mm) / 1000.0, 2)
    main_net_metres = round(main_len_mm / 1000.0, 2)
    total_main_metres = round(math.ceil((main_net_metres + extra_allowance_metres) * 20.0) / 20.0, 2)
    lining_metres = (
        round(math.ceil(((lining_len_mm * (1.0 + shrinkage_pct / 100.0) + 50.0) / 1000.0) * 20.0) / 20.0, 2)
        if lining_len_mm > 0
        else 0.0
    )

    cloth_check: dict[str, Any] | None = None
    if config.available_fabric_metres is not None:
        diff = round(config.available_fabric_metres - total_main_metres, 2)
        cloth_check = {
            "available_metres": config.available_fabric_metres,
            "required_metres": total_main_metres,
            "is_sufficient": diff >= 0,
            "delta_metres": diff,
            "message": (
                f"Your {config.available_fabric_metres:.2f} m raw cloth is ENOUGH for this design "
                f"(about {diff:.2f} m spare after shrinkage & cutting margins)."
                if diff >= 0
                else f"Your {config.available_fabric_metres:.2f} m cloth is short by about {abs(diff):.2f} m "
                f"(needs {total_main_metres:.2f} m at {config.fabric_width_inches:g}\" width). "
                "Consider shorter sleeves, reduced flare, or a wider fabric bolt."
            ),
        }

    layout_svg = _render_cutting_layout_svg(
        placed=main_placed,
        used_length_mm=main_len_mm,
        strip_width_mm=strip_w,
        fold_mode=fold_mode,
        has_nap=config.has_nap_or_one_way_print,
        unit=pattern.unit_display,
    )

    assumptions = [
        f"Fabric width: {config.fabric_width_inches:g} in ({fabric_width_mm:.0f} mm), minus {config.selvedge_each_side_mm * 2:.1f} mm total selvedge.",
        f"Selected layout: {'Folded lengthwise (2 layers cut simultaneously)' if fold_mode == 'folded_lengthwise' else 'Optimized full-width single-layer layout (places sleeves & facings beside bodice to minimize cloth)'}.",
        f"Fabric type '{fabric_spec['label']}': +{shrinkage_pct:g}% pre-wash shrinkage allowance + 6 cm edge-straightening buffer.",
        f"Shears clearance gap between pattern pieces: {config.cutting_gap_mm:.0f} mm.",
        (
            "Directional print / nap lock ENABLED: all pieces strictly locked to 0° (no 180° flips)."
            if config.has_nap_or_one_way_print
            else "Non-directional fabric: 0° and 180° warp-aligned placement permitted to minimize wastage."
        ),
    ]
    if config.print_repeat_mm > 0:
        assumptions.append(f"Pattern-matching repeat buffer added for {config.print_repeat_mm:.0f} mm print repeat.")

    return {
        "fabric_width_inches": config.fabric_width_inches,
        "fabric_width_mm": fabric_width_mm,
        "fabric_type": config.fabric_type,
        "fabric_type_label": fabric_spec["label"],
        "recommended_needle": fabric_spec["recommended_needle"],
        "beginner_fabric_tip": fabric_spec["beginner_tip"],
        "fold_mode": fold_mode,
        "usable_layout_width_mm": round(strip_w, 1),
        "main_net_metres": main_net_metres,
        "extra_allowance_metres": extra_allowance_metres,
        "total_main_metres": total_main_metres,
        "lining_metres": lining_metres,
        "interfacing_metres": interfacing_metres,
        "cutting_wastage_pct": main_wastage,
        "cloth_sufficiency": cloth_check,
        "assumptions": assumptions,
        "warnings": warnings,
        "placed_pieces": [asdict(p) for p in main_placed],
        "layout_svg": layout_svg,
    }
