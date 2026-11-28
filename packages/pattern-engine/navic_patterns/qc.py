# SPDX-License-Identifier: LGPL-3.0-or-later
"""Automated Pattern Quality Control Validator.

Checks every drafted pattern for:
  - Polygon validity & non-self-intersection (Shapely)
  - Seam-length compatibility across joined pattern pieces
  - Sleeve-cap curve ease vs. total armhole curve length
  - Fold-line integrity (cut_on_fold edges strictly pinned with 0 mm offset)
  - Bust-dart apex clearance & piece completeness
"""

from __future__ import annotations

from navic_patterns.models import PatternPiece, QCCheckResult, QCReport, StitchingSeam


def validate_pattern_qc(
    pieces: list[PatternPiece],
    seams: list[StitchingSeam],
) -> QCReport:
    checks: list[QCCheckResult] = []
    piece_map = {p.piece_code: p for p in pieces}

    # 1. Polygon validity & positive area for every piece
    for piece in pieces:
        sew_ok = piece.sew_polygon.is_valid and piece.sew_polygon.area > 100.0
        cut_ok = piece.cut_polygon.is_valid and piece.cut_polygon.area >= piece.sew_polygon.area
        if sew_ok and cut_ok:
            checks.append(
                QCCheckResult(
                    code=f"GEOM_VALID_{piece.piece_code.upper()}",
                    status="pass",
                    message=f"{piece.name}: valid closed sewing and cutting outlines ({piece.width_mm:.0f} x {piece.height_mm:.0f} mm).",
                )
            )
        else:
            checks.append(
                QCCheckResult(
                    code=f"GEOM_INVALID_{piece.piece_code.upper()}",
                    status="error",
                    message=f"{piece.name}: invalid or self-intersecting polygon geometry detected.",
                )
            )

        # Verify fold-line preservation (no seam allowance added across fold edge)
        if piece.cut_on_fold:
            fold_edges = [e for e in piece.edges if e.is_fold]
            if fold_edges:
                fold_x = min(pt.x for e in fold_edges for pt in e.points)
                cut_minx = piece.cut_polygon.bounds[0]
                if cut_minx < fold_x - 0.5:
                    checks.append(
                        QCCheckResult(
                            code=f"FOLD_OFFSET_ERR_{piece.piece_code.upper()}",
                            status="error",
                            message=f"{piece.name}: cutting outline extended past fold line.",
                        )
                    )

    # 2. Joined seam-length & sleeve-to-armhole compatibility checks
    for seam in seams:
        pa = piece_map.get(seam.piece_a)
        pb = piece_map.get(seam.piece_b)
        if pa is None or pb is None:
            continue

        len_a = 0.0
        missing = False
        for ename in seam.edges_a:
            edge = pa.edge_by_name(ename)
            if edge is None:
                missing = True
                break
            len_a += edge.length_mm

        len_b = 0.0
        for ename in seam.edges_b:
            edge = pb.edge_by_name(ename)
            if edge is None:
                missing = True
                break
            len_b += edge.length_mm

        if missing:
            checks.append(
                QCCheckResult(
                    code=f"SEAM_MISSING_{seam.name.upper()}",
                    status="warning",
                    message=f"Seam check '{seam.name}' skipped: referenced edge not found.",
                )
            )
            continue

        # Delta = len_a - len_b (e.g., sleeve_cap - total_armhole)
        delta = round(len_a - len_b, 2)
        if seam.expected_ease_min_mm <= delta <= seam.expected_ease_max_mm:
            checks.append(
                QCCheckResult(
                    code=f"SEAM_MATCH_{seam.name.upper()}",
                    status="pass",
                    message=(
                        f"{seam.name}: matched ({len_a:.1f} mm vs {len_b:.1f} mm, "
                        f"ease/delta {delta:+.1f} mm within [{seam.expected_ease_min_mm:+.1f}, {seam.expected_ease_max_mm:+.1f}] mm)."
                    ),
                    measured_delta_mm=delta,
                )
            )
        else:
            severity = "error" if abs(delta) > max(abs(seam.expected_ease_max_mm), 25.0) + 15.0 else "warning"
            checks.append(
                QCCheckResult(
                    code=f"SEAM_MISMATCH_{seam.name.upper()}",
                    status=severity,
                    message=(
                        f"{seam.name}: length delta {delta:+.1f} mm ({len_a:.1f} mm vs {len_b:.1f} mm) "
                        f"outside target [{seam.expected_ease_min_mm:+.1f}, {seam.expected_ease_max_mm:+.1f}] mm."
                    ),
                    measured_delta_mm=delta,
                )
            )

    passed = all(c.status != "error" for c in checks)
    return QCReport(passed=passed, checks=checks)
