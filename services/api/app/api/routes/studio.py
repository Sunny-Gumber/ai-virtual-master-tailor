# SPDX-License-Identifier: AGPL-3.0-or-later
"""End-to-End Raw Cloth -> Pattern Cutting Shapes -> Stitching Execution Guide API routes."""

from dataclasses import asdict
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from navic_fabric import FABRIC_TYPE_SPECS, FabricConfig, calculate_fabric_and_layout
from navic_patterns import DesignOptions, draft_garment, list_garments
from navic_patterns.execution_guide import build_execution_guide
from navic_patterns.geometry import fmt_mm, fmt_num, render_piece_svg
from navic_patterns.registry import MissingRequiredMeasurementsError
from navic_pdf import generate_execution_guide_pdf, generate_tiled_pattern_pdf
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_owned_customer_or_404
from app.core.audit import record_audit_event
from app.core.database import get_db
from app.domain.units import convert_dict_to_mm
from app.models.measurement import MeasurementRecord
from app.models.pattern_run import PatternRun
from app.models.user import User
from app.schemas.studio import (
    PatternRunSummaryResponse,
    StudioGenerateRequest,
    StudioPdfExportRequest,
)

router = APIRouter(prefix="/studio", tags=["Cut & Stitch Studio"])


def _resolve_measurements_mm(
    payload: StudioGenerateRequest,
    current_user: User,
    db: Session,
) -> tuple[dict[str, float], str]:
    """Combine optional saved Phase 2 measurement record with any direct user overrides (strictly owner-isolated)."""
    merged_mm: dict[str, float] = {}
    customer_label = payload.customer_name or "Custom Profile"

    if payload.customer_id is not None:
        customer = get_owned_customer_or_404(db, payload.customer_id, current_user)
        customer_label = customer.full_name

        if payload.measurement_record_id is not None:
            record = db.scalar(
                select(MeasurementRecord).where(
                    MeasurementRecord.id == payload.measurement_record_id,
                    MeasurementRecord.customer_id == customer.id,
                    MeasurementRecord.owner_user_id == current_user.id,
                )
            )
            if record is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Measurement record not found.",
                )
            for bucket in (
                record.body_measurements_mm,
                record.garment_measurements_mm,
                record.wearing_ease_mm,
                record.design_ease_mm,
            ):
                merged_mm.update(bucket or {})

    # Direct user-entered measurements override/supplement saved record (converted accurately to mm)
    entered_mm = convert_dict_to_mm(payload.measurements, payload.unit)
    merged_mm.update(entered_mm)
    return merged_mm, customer_label


def _build_engine_options(payload: StudioGenerateRequest) -> tuple[DesignOptions, FabricConfig]:
    d = payload.design_options
    design_opts = DesignOptions(
        neckline=d.neckline,
        back_neckline=d.back_neckline,
        sleeve_style=d.sleeve_style,
        fit_profile=d.fit_profile,
        flare_level=d.flare_level,
        pleat_style=d.pleat_style,
        hook_side=d.hook_side,
        slit_from_waist_mm=round(d.slit_from_waist_in * 25.4, 2),
        side_seam_allowance_mm=round(d.side_seam_allowance_in * 25.4, 2),
        hem_allowance_mm=round(d.hem_allowance_in * 25.4, 2),
        include_lining=d.include_lining,
        panel_count=d.panel_count,
        churi_length_mm=round(d.churi_length_in * 25.4, 2),
    )
    f = payload.fabric_config
    fabric_cfg = FabricConfig(
        fabric_width_inches=f.fabric_width_inches,
        fabric_type=f.fabric_type,
        garment_count=f.garment_count,
        has_nap_or_one_way_print=f.has_nap_or_one_way_print,
        print_repeat_mm=f.print_repeat_mm,
        available_fabric_metres=f.available_fabric_metres,
    )
    return design_opts, fabric_cfg


@router.get("/garments")
def get_studio_garments() -> dict[str, Any]:
    """Return all available garment blocks, required dimensions, and fabric presets."""
    return {
        "garments": list_garments(),
        "fabric_types": [
            {"code": code, **meta} for code, meta in FABRIC_TYPE_SPECS.items()
        ],
        "standard_fabric_widths_in": [36, 44, 54, 58, 60],
    }


@router.post("/generate")
def generate_studio_package(
    payload: StudioGenerateRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Draft exact pattern pieces, QC report, raw-cloth layout, chalk table, and stitching guide."""
    measurements_mm, customer_label = _resolve_measurements_mm(payload, current_user, db)
    design_opts, fabric_cfg = _build_engine_options(payload)

    try:
        pattern = draft_garment(
            garment_code=payload.garment_code,
            measurements_mm=measurements_mm,
            options=design_opts,
            unit_display=payload.unit,
        )
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from None
    except MissingRequiredMeasurementsError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "message": str(exc),
                "missing_measurements": exc.missing_keys,
            },
        ) from None

    fabric_result = calculate_fabric_and_layout(pattern, fabric_cfg)
    guide = build_execution_guide(
        pattern,
        fabric_result["fabric_width_mm"],
        fabric_result["fabric_type"],
        fabric_result["total_main_metres"],
    )

    pieces_out = []
    for p in pattern.pieces:
        svg_str = render_piece_svg(
            piece_name=p.name,
            cut_instruction=p.cut_instruction,
            sew_polygon=p.sew_polygon,
            cut_polygon=p.cut_polygon,
            edges=p.edges,
            notches=p.notches,
            darts=p.darts,
            callouts=p.callouts,
            grainline=p.grainline,
            unit=payload.unit,
        )
        pieces_out.append(
            {
                "piece_code": p.piece_code,
                "name": p.name,
                "fabric_role": p.fabric_role,
                "cut_quantity": p.cut_quantity,
                "cut_on_fold": p.cut_on_fold,
                "mirror_pair": p.mirror_pair,
                "cut_instruction": p.cut_instruction,
                "width_display": fmt_mm(p.width_mm, payload.unit),
                "height_display": fmt_mm(p.height_mm, payload.unit),
                "width_mm": p.width_mm,
                "height_mm": p.height_mm,
                "notes": p.notes,
                "svg": svg_str,
            }
        )

    qc_dict = {
        "passed": pattern.qc_report.passed,
        "checks": [asdict(c) for c in pattern.qc_report.checks],
    }

    run_id: str | None = None
    if payload.save_run:
        run = PatternRun(
            owner_user_id=current_user.id,
            customer_id=payload.customer_id,
            measurement_record_id=payload.measurement_record_id,
            garment_code=pattern.garment_code,
            garment_name=pattern.garment_name,
            formula_version=pattern.formula_version,
            verification_status=pattern.verification_status,
            unit_display=payload.unit,
            measurements_snapshot_mm=measurements_mm,
            design_options_json=payload.design_options.model_dump(),
            fabric_config_json=payload.fabric_config.model_dump(),
            qc_report_json=qc_dict,
            summary_json={
                "customer_name": customer_label,
                "piece_count": len(pattern.pieces),
                "total_main_metres": fabric_result["total_main_metres"],
                "lining_metres": fabric_result["lining_metres"],
                "cutting_wastage_pct": fabric_result["cutting_wastage_pct"],
            },
        )
        db.add(run)
        db.flush()
        run_id = str(run.id)

        record_audit_event(
            db,
            action="studio.pattern_generated",
            resource_type="pattern_run",
            resource_id=run.id,
            user_id=current_user.id,
            request=request,
            metadata={
                "garment_code": pattern.garment_code,
                "qc_passed": pattern.qc_report.passed,
                "total_main_metres": fabric_result["total_main_metres"],
            },
        )
        db.commit()

    return {
        "run_id": run_id,
        "customer_name": customer_label,
        "garment_code": pattern.garment_code,
        "garment_name": pattern.garment_name,
        "formula_version": pattern.formula_version,
        "method_reference": pattern.method_reference,
        "verification_status": pattern.verification_status,
        "unit": payload.unit,
        "qc_report": qc_dict,
        "pieces": pieces_out,
        "formula_audit": [
            {
                "parameter": f.parameter,
                "formula": f.formula,
                "value_display": fmt_mm(f.value_mm, payload.unit),
                "value_num": fmt_num(f.value_mm, payload.unit),
                "explanation": f.explanation,
            }
            for f in pattern.formula_audit
        ],
        "chalk_steps": [
            {
                "step_number": s.step_number,
                "piece_name": s.piece_name,
                "action": s.action,
                "measurement_display": fmt_mm(s.measurement_mm, payload.unit)
                if s.measurement_mm is not None
                else None,
                "detail": s.detail,
            }
            for s in pattern.chalk_steps
        ],
        "fabric": fabric_result,
        "execution_guide": guide,
    }


@router.get("/runs", response_model=list[PatternRunSummaryResponse])
def list_my_pattern_runs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[PatternRunSummaryResponse]:
    rows = list(
        db.scalars(
            select(PatternRun)
            .where(PatternRun.owner_user_id == current_user.id)
            .order_by(PatternRun.created_at.desc())
            .limit(30)
        ).all()
    )
    return [PatternRunSummaryResponse.model_validate(r) for r in rows]


@router.post("/export-pdf")
def export_studio_pdf(
    payload: StudioPdfExportRequest,
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    """Stream either a 1:1 Full-Scale Tiled Cutting Pattern PDF or a Tailor's Execution Guide PDF."""
    measurements_mm, customer_label = _resolve_measurements_mm(payload, current_user, db)
    design_opts, fabric_cfg = _build_engine_options(payload)

    try:
        pattern = draft_garment(
            garment_code=payload.garment_code,
            measurements_mm=measurements_mm,
            options=design_opts,
            unit_display=payload.unit,
        )
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from None
    except MissingRequiredMeasurementsError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": str(exc), "missing_measurements": exc.missing_keys},
        ) from None

    if payload.export_kind == "tiled_pattern":
        pdf_bytes = generate_tiled_pattern_pdf(
            pattern,
            paper_size=payload.paper_size,
            customer_name=customer_label,
        )
        filename = f"NAVIC_{pattern.garment_code}_1to1_{payload.paper_size}.pdf"
    else:
        fabric_result = calculate_fabric_and_layout(pattern, fabric_cfg)
        guide = build_execution_guide(
            pattern,
            fabric_result["fabric_width_mm"],
            fabric_result["fabric_type"],
            fabric_result["total_main_metres"],
        )
        pdf_bytes = generate_execution_guide_pdf(
            pattern,
            fabric_result,
            guide,
            customer_name=customer_label,
        )
        filename = f"NAVIC_{pattern.garment_code}_Execution_Guide.pdf"

    record_audit_event(
        db,
        action="studio.pdf_exported",
        resource_type="pattern_export",
        resource_id=pattern.garment_code,
        user_id=current_user.id,
        request=request,
        metadata={"export_kind": payload.export_kind, "paper_size": payload.paper_size},
    )
    db.commit()

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
