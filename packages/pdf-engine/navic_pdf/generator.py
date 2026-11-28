# SPDX-License-Identifier: LGPL-3.0-or-later
"""True 1:1 scale PostScript-point PDF generator (A4, A3, A0) + Execution Guide PDF.

Exact PostScript scale conversion:
  1 inch = 72.0 pt
  1 mm   = 72.0 / 25.4 = 2.834645669291339 pt
  5 cm   = 50.0 mm     = 141.73228346456693 pt
"""

from __future__ import annotations

import io
import math
from typing import Any, Literal

from navic_patterns.geometry import fmt_mm
from navic_patterns.models import DraftedPattern
from reportlab.lib import colors
from reportlab.lib.pagesizes import A0, A3, A4
from reportlab.pdfgen import canvas
from shapely.affinity import translate

PaperSize = Literal["A4", "A3", "A0"]

MM_TO_PT = 72.0 / 25.4  # Exact ISO/PostScript conversion

PAPER_SIZES_PT: dict[PaperSize, tuple[float, float]] = {
    "A4": A4,
    "A3": A3,
    "A0": A0,
}


def _col_label(idx: int) -> str:
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    return letters[idx] if idx < len(letters) else f"C{idx + 1}"


def generate_tiled_pattern_pdf(
    pattern: DraftedPattern,
    *,
    paper_size: PaperSize = "A4",
    customer_name: str = "Custom Measurement Profile",
) -> bytes:
    """Generate a 1:1 full-scale tiled PDF cutting pattern with 5 cm & 2 in calibration squares."""
    buf = io.BytesIO()
    page_w_pt, page_h_pt = PAPER_SIZES_PT.get(paper_size, A4)
    c = canvas.Canvas(buf, pagesize=(page_w_pt, page_h_pt))
    c.setTitle(f"NAVIC 1:1 Cutting Pattern - {pattern.garment_name} ({paper_size})")

    # Lay all pattern pieces side by side in a clean master cutting sheet (mm)
    gap_mm = 25.0
    cursor_x = gap_mm
    cursor_y = gap_mm
    row_h = 0.0
    max_sheet_row_w = 1100.0 if paper_size != "A0" else 800.0

    placed_master: list[tuple[Any, Any, Any, float, float]] = []
    sheet_w_mm = 0.0
    sheet_h_mm = 0.0

    for piece in pattern.pieces:
        minx, miny, maxx, maxy = piece.cut_polygon.bounds
        pw, ph = maxx - minx, maxy - miny
        if cursor_x > gap_mm and cursor_x + pw + gap_mm > max_sheet_row_w:
            cursor_x = gap_mm
            cursor_y += row_h + gap_mm
            row_h = 0.0
        sew_t = translate(piece.sew_polygon, xoff=cursor_x - minx, yoff=cursor_y - miny)
        cut_t = translate(piece.cut_polygon, xoff=cursor_x - minx, yoff=cursor_y - miny)
        placed_master.append((piece, sew_t, cut_t, cursor_x, cursor_y))
        sheet_w_mm = max(sheet_w_mm, cursor_x + pw + gap_mm)
        sheet_h_mm = max(sheet_h_mm, cursor_y + ph + gap_mm)
        cursor_x += pw + gap_mm
        row_h = max(row_h, ph)

    # Tile dimensions in mm (10 mm margin on every edge -> usable tile = page - 20 mm)
    margin_mm = 10.0
    tile_w_mm = (page_w_pt / MM_TO_PT) - 2.0 * margin_mm
    tile_h_mm = (page_h_pt / MM_TO_PT) - 2.0 * margin_mm
    cols = max(1, math.ceil(sheet_w_mm / tile_w_mm))
    rows = max(1, math.ceil(sheet_h_mm / tile_h_mm))

    # ---------------- PAGE 1: COVER + 100% CALIBRATION SQUARE + ASSEMBLY MAP ----------------
    c.setFillColor(colors.HexColor("#1B314C"))
    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, page_h_pt - 52, f"NAVIC 1:1 Full-Scale Cutting Pattern ({paper_size})")

    c.setFillColor(colors.HexColor("#9E3A26"))
    c.setFont("Helvetica-Bold", 13)
    c.drawString(40, page_h_pt - 74, f"{pattern.garment_name}  |  Customer: {customer_name}")

    c.setFillColor(colors.HexColor("#333333"))
    c.setFont("Helvetica", 9.5)
    c.drawString(
        40,
        page_h_pt - 94,
        f"Method: {pattern.method_reference}  |  Formula v{pattern.formula_version}  |  Status: {pattern.verification_status}",
    )
    c.drawString(
        40,
        page_h_pt - 110,
        "PRINT AT 100% / ACTUAL SIZE (disable 'Fit to Page'). Verify calibration squares below BEFORE cutting cloth!",
    )

    # Exact 5 cm x 5 cm (141.732 pt) Calibration Square
    cal_x = 40.0
    cal_y = page_h_pt - 280.0
    sq_5cm_pt = 50.0 * MM_TO_PT
    c.setStrokeColor(colors.HexColor("#9E3A26"))
    c.setLineWidth(1.5)
    c.rect(cal_x, cal_y, sq_5cm_pt, sq_5cm_pt, stroke=1, fill=0)
    c.setFont("Helvetica-Bold", 9.5)
    c.setFillColor(colors.HexColor("#9E3A26"))
    c.drawCentredString(cal_x + sq_5cm_pt / 2.0, cal_y + sq_5cm_pt / 2.0 + 4, "5 cm x 5 cm")
    c.setFont("Helvetica", 8)
    c.drawCentredString(cal_x + sq_5cm_pt / 2.0, cal_y + sq_5cm_pt / 2.0 - 10, "(50.0 mm EXACT)")

    # Exact 2 in x 2 in (144.0 pt) Calibration Square
    cal2_x = cal_x + sq_5cm_pt + 28.0
    sq_2in_pt = 2.0 * 72.0
    c.setStrokeColor(colors.HexColor("#1B314C"))
    c.rect(cal2_x, cal_y, sq_2in_pt, sq_2in_pt, stroke=1, fill=0)
    c.setFillColor(colors.HexColor("#1B314C"))
    c.setFont("Helvetica-Bold", 9.5)
    c.drawCentredString(cal2_x + sq_2in_pt / 2.0, cal_y + sq_2in_pt / 2.0 + 4, '2" x 2" Square')
    c.setFont("Helvetica", 8)
    c.drawCentredString(cal2_x + sq_2in_pt / 2.0, cal_y + sq_2in_pt / 2.0 - 10, "(144.0 pt EXACT)")

    # Legend & Piece List
    y_cursor = cal_y - 30.0
    c.setFont("Helvetica-Bold", 11)
    c.setFillColor(colors.HexColor("#1B314C"))
    c.drawString(40, y_cursor, f"Assembly Grid: {cols} columns x {rows} rows ({cols * rows} pattern pages)")
    y_cursor -= 18
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.HexColor("#333333"))
    c.drawString(40, y_cursor, "Solid dark line = Stitching Line   |   Dashed red line = Cutting Line (with seam & hem allowances)")
    y_cursor -= 22

    c.setFont("Helvetica-Bold", 10)
    c.drawString(40, y_cursor, "Pattern Pieces Included:")
    y_cursor -= 15
    c.setFont("Helvetica", 9)
    for piece in pattern.pieces:
        c.drawString(
            48,
            y_cursor,
            f"- {piece.name}: {piece.cut_instruction}  ({fmt_mm(piece.width_mm, pattern.unit_display)} x {fmt_mm(piece.height_mm, pattern.unit_display)})",
        )
        y_cursor -= 14
        if y_cursor < 70:
            break

    c.showPage()

    # ---------------- TILED 1:1 FULL-SCALE PATTERN PAGES ----------------
    for r in range(rows):
        for col in range(cols):
            tile_label = f"{_col_label(col)}{r + 1}"
            ox_mm = col * tile_w_mm
            oy_mm = r * tile_h_mm

            # Draw outer trim frame & corner registration crosshairs (+)
            m_pt = margin_mm * MM_TO_PT
            tw_pt = tile_w_mm * MM_TO_PT
            th_pt = tile_h_mm * MM_TO_PT

            c.setStrokeColor(colors.HexColor("#BDB3A6"))
            c.setLineWidth(0.6)
            c.setDash(4, 3)
            c.rect(m_pt, m_pt, tw_pt, th_pt, stroke=1, fill=0)
            c.setDash()

            # Registration crosshairs at 4 tile corners
            c.setStrokeColor(colors.HexColor("#1B314C"))
            c.setLineWidth(0.9)
            for cx_pt, cy_pt in [
                (m_pt, m_pt),
                (m_pt + tw_pt, m_pt),
                (m_pt, m_pt + th_pt),
                (m_pt + tw_pt, m_pt + th_pt),
            ]:
                c.line(cx_pt - 7, cy_pt, cx_pt + 7, cy_pt)
                c.line(cx_pt, cy_pt - 7, cx_pt, cy_pt + 7)

            # Tile Badge
            c.setFillColor(colors.HexColor("#1B314C"))
            c.setFont("Helvetica-Bold", 9)
            c.drawString(m_pt + 8, m_pt + th_pt - 14, f"Tile {tile_label}  |  {pattern.garment_name} (1:1 {paper_size})")

            # Clip drawing strictly to the usable tile rectangle
            c.saveState()
            clip = c.beginPath()
            clip.rect(m_pt, m_pt, tw_pt, th_pt)
            c.clipPath(clip, stroke=0, fill=0)

            def to_pdf_xy(
                mm_x: float,
                mm_y: float,
                _m_pt: float = m_pt,
                _th_pt: float = th_pt,
                _ox_mm: float = ox_mm,
                _oy_mm: float = oy_mm,
            ) -> tuple[float, float]:
                # Convert top-down pattern mm into ReportLab bottom-up PostScript points
                px = _m_pt + (mm_x - _ox_mm) * MM_TO_PT
                py = (_m_pt + _th_pt) - (mm_y - _oy_mm) * MM_TO_PT
                return (px, py)

            for piece, sew_t, cut_t, _px, _py in placed_master:
                # Draw Cutting Line (dashed terracotta)
                cut_coords = list(cut_t.exterior.coords)
                if cut_coords:
                    path = c.beginPath()
                    x0, y0 = to_pdf_xy(cut_coords[0][0], cut_coords[0][1])
                    path.moveTo(x0, y0)
                    for x, y in cut_coords[1:]:
                        px, py = to_pdf_xy(x, y)
                        path.lineTo(px, py)
                    path.close()
                    c.setStrokeColor(colors.HexColor("#9E3A26"))
                    c.setLineWidth(1.2)
                    c.setDash(6, 3)
                    c.drawPath(path, stroke=1, fill=0)
                    c.setDash()

                # Draw Sewing Line (solid dark indigo)
                sew_coords = list(sew_t.exterior.coords)
                if sew_coords:
                    path = c.beginPath()
                    x0, y0 = to_pdf_xy(sew_coords[0][0], sew_coords[0][1])
                    path.moveTo(x0, y0)
                    for x, y in sew_coords[1:]:
                        px, py = to_pdf_xy(x, y)
                        path.lineTo(px, py)
                    path.close()
                    c.setStrokeColor(colors.HexColor("#1B314C"))
                    c.setLineWidth(1.5)
                    c.drawPath(path, stroke=1, fill=0)

                # Piece title at centroid
                centroid = sew_t.centroid
                lx, ly = to_pdf_xy(centroid.x, centroid.y)
                c.setFillColor(colors.HexColor("#1B314C"))
                c.setFont("Helvetica-Bold", 11)
                c.drawCentredString(lx, ly + 6, piece.name)
                c.setFillColor(colors.HexColor("#9E3A26"))
                c.setFont("Helvetica", 8.5)
                c.drawCentredString(lx, ly - 8, piece.cut_instruction)

            c.restoreState()
            c.showPage()

    c.save()
    return buf.getvalue()


def generate_execution_guide_pdf(
    pattern: DraftedPattern,
    fabric_result: dict[str, Any],
    guide: dict[str, Any],
    *,
    customer_name: str = "Custom Measurement Profile",
) -> bytes:
    """Generate a printable A4 Tailor's Cutting & Stitching Execution Packet PDF."""
    buf = io.BytesIO()
    page_w, page_h = A4
    c = canvas.Canvas(buf, pagesize=A4)
    c.setTitle(f"NAVIC Cutting & Stitching Guide - {pattern.garment_name}")

    y = page_h - 48

    def ensure_space(needed: float) -> None:
        nonlocal y
        if y < needed + 40:
            c.showPage()
            y = page_h - 48

    def draw_wrapped(text: str, *, x: float = 44, size: float = 9.2, bold: bool = False, max_chars: int = 92) -> None:
        nonlocal y
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        words = text.split()
        line = ""
        for w in words:
            cand = f"{line} {w}".strip()
            if len(cand) > max_chars:
                ensure_space(16)
                c.drawString(x, y, line)
                y -= size + 4
                line = w
            else:
                line = cand
        if line:
            ensure_space(16)
            c.drawString(x, y, line)
            y -= size + 4

    # Header
    c.setFillColor(colors.HexColor("#1B314C"))
    c.setFont("Helvetica-Bold", 17)
    c.drawString(40, y, f"NAVIC Tailor's Execution Guide: {pattern.garment_name}")
    y -= 20
    c.setFillColor(colors.HexColor("#9E3A26"))
    c.setFont("Helvetica-Bold", 10.5)
    c.drawString(
        40,
        y,
        f"Customer: {customer_name}  |  Raw Cloth Needed: {fabric_result['total_main_metres']:.2f} m ({fabric_result['fabric_width_inches']:g}\" {fabric_result['fabric_type_label']})",
    )
    y -= 18
    c.setFillColor(colors.HexColor("#444444"))
    draw_wrapped(
        f"Drafting Method: {pattern.method_reference} (v{pattern.formula_version}, {pattern.verification_status}).",
        x=40,
        size=8.8,
    )
    y -= 8

    # Section 1: Chalk-on-Cloth Direct Drafting Dimensions
    c.setFillColor(colors.HexColor("#1B314C"))
    draw_wrapped("1. Exact Chalk-on-Cloth Marking Dimensions", x=40, size=12, bold=True)
    c.setFillColor(colors.HexColor("#222222"))
    for step in pattern.chalk_steps:
        val_txt = f" [{fmt_mm(step.measurement_mm, pattern.unit_display)}]" if step.measurement_mm else ""
        draw_wrapped(f"Step {step.step_number} ({step.piece_name}) — {step.action}{val_txt}", x=44, size=9.2, bold=True)
        draw_wrapped(step.detail, x=54, size=8.8)
    y -= 8

    # Section 2: Raw Cloth Requirements & Assumptions
    c.setFillColor(colors.HexColor("#1B314C"))
    draw_wrapped("2. Raw Cloth Requirement & Cutting Assumptions", x=40, size=12, bold=True)
    c.setFillColor(colors.HexColor("#222222"))
    draw_wrapped(
        f"Main Cloth: {fabric_result['total_main_metres']:.2f} m (Net {fabric_result['main_net_metres']:.2f} m + Allowance {fabric_result['extra_allowance_metres']:.2f} m) | "
        f"Lining: {fabric_result['lining_metres']:.2f} m | Est. Wastage: {fabric_result['cutting_wastage_pct']}%",
        x=44,
        size=9.2,
        bold=True,
    )
    for a in fabric_result["assumptions"]:
        draw_wrapped(f"• {a}", x=50, size=8.6)
    y -= 8

    # Section 3: Step-by-Step Cutting & Stitching Instructions
    c.setFillColor(colors.HexColor("#1B314C"))
    draw_wrapped(
        f"3. Complete Cutting-to-Stitching Execution Steps (~{guide['total_estimated_minutes']} mins)",
        x=40,
        size=12,
        bold=True,
    )
    c.setFillColor(colors.HexColor("#222222"))
    for s in guide["steps"]:
        ensure_space(65)
        draw_wrapped(f"Step {s['step_number']}: {s['title']} (~{s['estimated_minutes']} min)", x=44, size=9.8, bold=True)
        draw_wrapped(s["instructions"], x=52, size=8.8)
        draw_wrapped(f"Tools: {', '.join(s['tools'])}", x=52, size=8.4)
        draw_wrapped(f"Avoid mistake: {s['common_mistake']}", x=52, size=8.4)
        draw_wrapped(f"Checkpoint: {s['checkpoint']}", x=52, size=8.4, bold=True)
        y -= 4

    # Section 4: Final Quality Checklist
    ensure_space(90)
    c.setFillColor(colors.HexColor("#1B314C"))
    draw_wrapped("4. Final Garment Quality Inspection Checklist", x=40, size=12, bold=True)
    c.setFillColor(colors.HexColor("#222222"))
    for item in guide["final_quality_checklist"]:
        draw_wrapped(f"[  ]  {item}", x=48, size=9.0)

    c.save()
    return buf.getvalue()
