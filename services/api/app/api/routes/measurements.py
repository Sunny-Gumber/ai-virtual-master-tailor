"""Measurement Studio routes: separated body/garment/wearing_ease/design_ease, history, and .vit XML."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_owned_customer_or_404, require_permission
from app.core.audit import record_audit_event
from app.core.database import get_db
from app.core.security import Permission
from app.domain.measurement_registry import serialize_catalog
from app.domain.seamly_xml import export_seamly_vit, import_seamly_vit
from app.domain.units import UnitCode, convert_dict_from_mm, convert_dict_to_mm, from_mm, to_mm
from app.domain.validation import (
    MeasurementRangeError,
    build_snapshot,
    compute_consistency_warnings,
    compute_snapshot_diff,
    validate_hard_bounds,
)
from app.models.measurement import MeasurementHistory, MeasurementRecord
from app.models.user import User
from app.schemas.measurement import (
    CustomMeasurementOutput,
    MeasurementCreateRequest,
    MeasurementHistoryResponse,
    MeasurementRecordResponse,
    MeasurementUpdateRequest,
    UnitLiteral,
)

router = APIRouter(tags=["Measurements"])


def _serialize_record(
    record: MeasurementRecord, display_unit: UnitCode | None = None
) -> MeasurementRecordResponse:
    unit: UnitCode = display_unit or record.unit_entered  # type: ignore[assignment]
    custom_outputs: list[CustomMeasurementOutput] = []
    for item in record.custom_measurements or []:
        val_mm = float(item["value_mm"])
        custom_outputs.append(
            CustomMeasurementOutput(
                field_key=item["field_key"],
                label=item["label"],
                category=item.get("category", "body"),
                value=from_mm(val_mm, unit),
                value_mm=val_mm,
                unit_entered=item.get("unit_entered", record.unit_entered),
                notes=item.get("notes"),
            )
        )

    return MeasurementRecordResponse(
        id=record.id,
        customer_id=record.customer_id,
        owner_user_id=record.owner_user_id,
        record_label=record.record_label,
        garment_context=record.garment_context,
        unit_entered=record.unit_entered,  # type: ignore[arg-type]
        display_unit=unit,
        weight_kg=record.weight_kg,
        body_measurements=convert_dict_from_mm(record.body_measurements_mm or {}, unit),
        garment_measurements=convert_dict_from_mm(record.garment_measurements_mm or {}, unit),
        wearing_ease=convert_dict_from_mm(record.wearing_ease_mm or {}, unit),
        design_ease=convert_dict_from_mm(record.design_ease_mm or {}, unit),
        body_measurements_mm=dict(record.body_measurements_mm or {}),
        garment_measurements_mm=dict(record.garment_measurements_mm or {}),
        wearing_ease_mm=dict(record.wearing_ease_mm or {}),
        design_ease_mm=dict(record.design_ease_mm or {}),
        custom_measurements=custom_outputs,
        validation_warnings=list(record.validation_warnings or []),
        fitting_notes=record.fitting_notes,
        is_current=record.is_current,
        current_version=record.current_version,
        schema_version=record.schema_version,
        extension_metadata=dict(record.extension_metadata or {}),
        created_at=record.created_at,
        updated_at=record.updated_at,
    )


def _get_owned_record_or_404(
    db: Session, customer_id: UUID, record_id: UUID, current_user: User
) -> MeasurementRecord:
    get_owned_customer_or_404(db, customer_id, current_user)
    record = db.scalar(
        select(MeasurementRecord).where(
            MeasurementRecord.id == record_id,
            MeasurementRecord.customer_id == customer_id,
            MeasurementRecord.owner_user_id == current_user.id,
        )
    )
    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Measurement record not found.",
        )
    return record


@router.get("/measurements/catalog")
def get_measurement_catalog() -> dict:
    """Return the complete extensible catalog of body, garment, wearing ease, and design ease fields."""
    return {"fields": serialize_catalog()}


@router.get(
    "/customers/{customer_id}/measurements",
    response_model=list[MeasurementRecordResponse],
)
def list_customer_measurements(
    customer_id: UUID,
    unit: UnitLiteral | None = Query(default=None),
    current_user: User = Depends(require_permission(Permission.MEASUREMENTS_READ)),
    db: Session = Depends(get_db),
) -> list[MeasurementRecordResponse]:
    get_owned_customer_or_404(db, customer_id, current_user)
    records = list(
        db.scalars(
            select(MeasurementRecord)
            .where(
                MeasurementRecord.customer_id == customer_id,
                MeasurementRecord.owner_user_id == current_user.id,
            )
            .order_by(MeasurementRecord.is_current.desc(), MeasurementRecord.updated_at.desc())
        ).all()
    )
    return [_serialize_record(r, display_unit=unit) for r in records]


@router.post(
    "/customers/{customer_id}/measurements",
    response_model=MeasurementRecordResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_measurement_record(
    customer_id: UUID,
    payload: MeasurementCreateRequest,
    request: Request,
    current_user: User = Depends(require_permission(Permission.MEASUREMENTS_WRITE)),
    db: Session = Depends(get_db),
) -> MeasurementRecordResponse:
    customer = get_owned_customer_or_404(db, customer_id, current_user)

    body_mm = convert_dict_to_mm(payload.body_measurements, payload.unit)
    garment_mm = convert_dict_to_mm(payload.garment_measurements, payload.unit)
    wearing_ease_mm = convert_dict_to_mm(payload.wearing_ease, payload.unit)
    design_ease_mm = convert_dict_to_mm(payload.design_ease, payload.unit)

    try:
        validate_hard_bounds(
            body_mm=body_mm,
            garment_mm=garment_mm,
            wearing_ease_mm=wearing_ease_mm,
            design_ease_mm=design_ease_mm,
            weight_kg=payload.weight_kg,
            unit_display=payload.unit,
        )
    except MeasurementRangeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": str(exc), "errors": exc.errors},
        ) from None

    warnings = compute_consistency_warnings(
        body_mm=body_mm,
        garment_mm=garment_mm,
        wearing_ease_mm=wearing_ease_mm,
        design_ease_mm=design_ease_mm,
        unit_display=payload.unit,
    )

    custom_stored = [
        {
            "field_key": item.field_key,
            "label": item.label.strip(),
            "category": item.category,
            "value_mm": to_mm(item.value, item.unit or payload.unit),
            "unit_entered": item.unit or payload.unit,
            "notes": item.notes.strip() if item.notes else None,
        }
        for item in payload.custom_measurements
    ]

    if payload.is_current:
        existing_currents = db.scalars(
            select(MeasurementRecord).where(
                MeasurementRecord.customer_id == customer.id,
                MeasurementRecord.owner_user_id == current_user.id,
                MeasurementRecord.is_current.is_(True),
            )
        ).all()
        for prev in existing_currents:
            prev.is_current = False

    record = MeasurementRecord(
        owner_user_id=current_user.id,
        customer_id=customer.id,
        record_label=payload.record_label.strip(),
        garment_context=payload.garment_context.strip() if payload.garment_context else None,
        unit_entered=payload.unit,
        weight_kg=payload.weight_kg,
        body_measurements_mm=body_mm,
        garment_measurements_mm=garment_mm,
        wearing_ease_mm=wearing_ease_mm,
        design_ease_mm=design_ease_mm,
        custom_measurements=custom_stored,
        validation_warnings=warnings,
        fitting_notes=payload.fitting_notes.strip() if payload.fitting_notes else None,
        is_current=payload.is_current,
        current_version=1,
        extension_metadata=payload.extension_metadata,
    )
    db.add(record)
    db.flush()

    snapshot = build_snapshot(
        {
            "record_label": record.record_label,
            "garment_context": record.garment_context,
            "unit_entered": record.unit_entered,
            "weight_kg": record.weight_kg,
            "body_measurements_mm": record.body_measurements_mm,
            "garment_measurements_mm": record.garment_measurements_mm,
            "wearing_ease_mm": record.wearing_ease_mm,
            "design_ease_mm": record.design_ease_mm,
            "custom_measurements": record.custom_measurements,
            "fitting_notes": record.fitting_notes,
        }
    )

    history = MeasurementHistory(
        owner_user_id=current_user.id,
        customer_id=customer.id,
        measurement_record_id=record.id,
        version_number=1,
        change_type="created",
        change_reason=payload.change_reason or "Initial measurement entry",
        changed_by_user_id=current_user.id,
        snapshot_json=snapshot,
        diff_json=[],
    )
    db.add(history)

    record_audit_event(
        db,
        action="measurement.created",
        resource_type="measurement_record",
        resource_id=record.id,
        user_id=current_user.id,
        request=request,
        metadata={
            "customer_id": str(customer.id),
            "unit": payload.unit,
            "warning_count": len(warnings),
        },
    )
    db.commit()
    db.refresh(record)
    return _serialize_record(record, display_unit=payload.unit)


@router.get(
    "/customers/{customer_id}/measurements/{record_id}",
    response_model=MeasurementRecordResponse,
)
def get_measurement_record(
    customer_id: UUID,
    record_id: UUID,
    unit: UnitLiteral | None = Query(default=None),
    current_user: User = Depends(require_permission(Permission.MEASUREMENTS_READ)),
    db: Session = Depends(get_db),
) -> MeasurementRecordResponse:
    record = _get_owned_record_or_404(db, customer_id, record_id, current_user)
    return _serialize_record(record, display_unit=unit)


@router.patch(
    "/customers/{customer_id}/measurements/{record_id}",
    response_model=MeasurementRecordResponse,
)
def update_measurement_record(
    customer_id: UUID,
    record_id: UUID,
    payload: MeasurementUpdateRequest,
    request: Request,
    current_user: User = Depends(require_permission(Permission.MEASUREMENTS_WRITE)),
    db: Session = Depends(get_db),
) -> MeasurementRecordResponse:
    record = _get_owned_record_or_404(db, customer_id, record_id, current_user)

    previous_snapshot = build_snapshot(
        {
            "record_label": record.record_label,
            "garment_context": record.garment_context,
            "unit_entered": record.unit_entered,
            "weight_kg": record.weight_kg,
            "body_measurements_mm": record.body_measurements_mm,
            "garment_measurements_mm": record.garment_measurements_mm,
            "wearing_ease_mm": record.wearing_ease_mm,
            "design_ease_mm": record.design_ease_mm,
            "custom_measurements": record.custom_measurements,
            "fitting_notes": record.fitting_notes,
        }
    )

    body_mm = (
        convert_dict_to_mm(payload.body_measurements, payload.unit)
        if payload.body_measurements is not None
        else dict(record.body_measurements_mm or {})
    )
    garment_mm = (
        convert_dict_to_mm(payload.garment_measurements, payload.unit)
        if payload.garment_measurements is not None
        else dict(record.garment_measurements_mm or {})
    )
    wearing_ease_mm = (
        convert_dict_to_mm(payload.wearing_ease, payload.unit)
        if payload.wearing_ease is not None
        else dict(record.wearing_ease_mm or {})
    )
    design_ease_mm = (
        convert_dict_to_mm(payload.design_ease, payload.unit)
        if payload.design_ease is not None
        else dict(record.design_ease_mm or {})
    )
    weight_kg = payload.weight_kg if "weight_kg" in payload.model_fields_set else record.weight_kg

    try:
        validate_hard_bounds(
            body_mm=body_mm,
            garment_mm=garment_mm,
            wearing_ease_mm=wearing_ease_mm,
            design_ease_mm=design_ease_mm,
            weight_kg=weight_kg,
            unit_display=payload.unit,
        )
    except MeasurementRangeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": str(exc), "errors": exc.errors},
        ) from None

    warnings = compute_consistency_warnings(
        body_mm=body_mm,
        garment_mm=garment_mm,
        wearing_ease_mm=wearing_ease_mm,
        design_ease_mm=design_ease_mm,
        unit_display=payload.unit,
    )

    if payload.record_label is not None:
        record.record_label = payload.record_label.strip()
    if "garment_context" in payload.model_fields_set:
        record.garment_context = payload.garment_context.strip() if payload.garment_context else None
    record.unit_entered = payload.unit
    record.weight_kg = weight_kg
    record.body_measurements_mm = body_mm
    record.garment_measurements_mm = garment_mm
    record.wearing_ease_mm = wearing_ease_mm
    record.design_ease_mm = design_ease_mm
    record.validation_warnings = warnings

    if payload.custom_measurements is not None:
        record.custom_measurements = [
            {
                "field_key": item.field_key,
                "label": item.label.strip(),
                "category": item.category,
                "value_mm": to_mm(item.value, item.unit or payload.unit),
                "unit_entered": item.unit or payload.unit,
                "notes": item.notes.strip() if item.notes else None,
            }
            for item in payload.custom_measurements
        ]

    if "fitting_notes" in payload.model_fields_set:
        record.fitting_notes = payload.fitting_notes.strip() if payload.fitting_notes else None
    if payload.extension_metadata is not None:
        record.extension_metadata = payload.extension_metadata

    if payload.is_current is True:
        others = db.scalars(
            select(MeasurementRecord).where(
                MeasurementRecord.customer_id == customer_id,
                MeasurementRecord.owner_user_id == current_user.id,
                MeasurementRecord.id != record.id,
                MeasurementRecord.is_current.is_(True),
            )
        ).all()
        for prev in others:
            prev.is_current = False
        record.is_current = True
    elif payload.is_current is False:
        record.is_current = False

    record.current_version += 1

    new_snapshot = build_snapshot(
        {
            "record_label": record.record_label,
            "garment_context": record.garment_context,
            "unit_entered": record.unit_entered,
            "weight_kg": record.weight_kg,
            "body_measurements_mm": record.body_measurements_mm,
            "garment_measurements_mm": record.garment_measurements_mm,
            "wearing_ease_mm": record.wearing_ease_mm,
            "design_ease_mm": record.design_ease_mm,
            "custom_measurements": record.custom_measurements,
            "fitting_notes": record.fitting_notes,
        }
    )
    diff = compute_snapshot_diff(previous_snapshot, new_snapshot)

    history = MeasurementHistory(
        owner_user_id=current_user.id,
        customer_id=customer_id,
        measurement_record_id=record.id,
        version_number=record.current_version,
        change_type="updated",
        change_reason=payload.change_reason or "Measurement updated",
        changed_by_user_id=current_user.id,
        snapshot_json=new_snapshot,
        diff_json=diff,
    )
    db.add(history)

    record_audit_event(
        db,
        action="measurement.updated",
        resource_type="measurement_record",
        resource_id=record.id,
        user_id=current_user.id,
        request=request,
        metadata={
            "customer_id": str(customer_id),
            "version": record.current_version,
            "changed_count": len(diff),
            "warning_count": len(warnings),
        },
    )
    db.commit()
    db.refresh(record)
    return _serialize_record(record, display_unit=payload.unit)


@router.get(
    "/customers/{customer_id}/measurements/{record_id}/history",
    response_model=list[MeasurementHistoryResponse],
)
def get_measurement_history(
    customer_id: UUID,
    record_id: UUID,
    current_user: User = Depends(require_permission(Permission.MEASUREMENTS_READ)),
    db: Session = Depends(get_db),
) -> list[MeasurementHistoryResponse]:
    _get_owned_record_or_404(db, customer_id, record_id, current_user)
    rows = list(
        db.scalars(
            select(MeasurementHistory)
            .where(
                MeasurementHistory.measurement_record_id == record_id,
                MeasurementHistory.owner_user_id == current_user.id,
            )
            .order_by(MeasurementHistory.version_number.desc())
        ).all()
    )
    return [MeasurementHistoryResponse.model_validate(r) for r in rows]


@router.get("/customers/{customer_id}/measurements/{record_id}/export.vit")
def export_measurement_vit(
    customer_id: UUID,
    record_id: UUID,
    request: Request,
    unit: UnitLiteral = Query(default="cm"),
    current_user: User = Depends(require_permission(Permission.MEASUREMENTS_READ)),
    db: Session = Depends(get_db),
) -> Response:
    customer = get_owned_customer_or_404(db, customer_id, current_user)
    record = _get_owned_record_or_404(db, customer_id, record_id, current_user)

    xml_str = export_seamly_vit(
        customer_name=customer.full_name,
        unit=unit,
        body_mm=record.body_measurements_mm or {},
        garment_mm=record.garment_measurements_mm or {},
        custom_measurements=record.custom_measurements or [],
        notes=record.fitting_notes,
    )
    record_audit_event(
        db,
        action="measurement.exported_vit",
        resource_type="measurement_record",
        resource_id=record.id,
        user_id=current_user.id,
        request=request,
        metadata={"customer_id": str(customer.id), "unit": unit},
    )
    db.commit()

    safe_name = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in customer.full_name)
    return Response(
        content=xml_str,
        media_type="application/xml",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_measurements.vit"'},
    )


@router.post(
    "/customers/{customer_id}/measurements/import-vit",
    response_model=MeasurementRecordResponse,
    status_code=status.HTTP_201_CREATED,
)
async def import_measurement_vit_route(
    customer_id: UUID,
    request: Request,
    record_label: str = Query(default="Imported from Seamly2D (.vit)", max_length=120),
    current_user: User = Depends(require_permission(Permission.MEASUREMENTS_WRITE)),
    db: Session = Depends(get_db),
) -> MeasurementRecordResponse:
    customer = get_owned_customer_or_404(db, customer_id, current_user)
    raw_bytes = await request.body()
    if not raw_bytes or len(raw_bytes) > 512_000:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="XML payload is empty or exceeds 512 KB limit.",
        )

    try:
        parsed = import_seamly_vit(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError, Exception) as exc:
        if isinstance(exc, HTTPException):
            raise
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid Seamly2D .vit/.smis XML file.",
        ) from None

    unit: UnitCode = parsed["unit_entered"]
    body_mm = parsed["body_measurements_mm"]
    garment_mm = parsed["garment_measurements_mm"]

    try:
        validate_hard_bounds(
            body_mm=body_mm,
            garment_mm=garment_mm,
            wearing_ease_mm={},
            design_ease_mm={},
            unit_display=unit,
        )
    except MeasurementRangeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": str(exc), "errors": exc.errors},
        ) from None

    warnings = compute_consistency_warnings(
        body_mm=body_mm,
        garment_mm=garment_mm,
        wearing_ease_mm={},
        design_ease_mm={},
        unit_display=unit,
    )

    record = MeasurementRecord(
        owner_user_id=current_user.id,
        customer_id=customer.id,
        record_label=record_label.strip(),
        unit_entered=unit,
        body_measurements_mm=body_mm,
        garment_measurements_mm=garment_mm,
        wearing_ease_mm={},
        design_ease_mm={},
        custom_measurements=parsed["custom_measurements"],
        validation_warnings=warnings,
        fitting_notes=parsed["fitting_notes"],
        is_current=False,
        current_version=1,
    )
    db.add(record)
    db.flush()

    snapshot = build_snapshot(
        {
            "record_label": record.record_label,
            "garment_context": record.garment_context,
            "unit_entered": record.unit_entered,
            "weight_kg": record.weight_kg,
            "body_measurements_mm": record.body_measurements_mm,
            "garment_measurements_mm": record.garment_measurements_mm,
            "wearing_ease_mm": record.wearing_ease_mm,
            "design_ease_mm": record.design_ease_mm,
            "custom_measurements": record.custom_measurements,
            "fitting_notes": record.fitting_notes,
        }
    )
    db.add(
        MeasurementHistory(
            owner_user_id=current_user.id,
            customer_id=customer.id,
            measurement_record_id=record.id,
            version_number=1,
            change_type="created",
            change_reason="Imported from Seamly2D .vit XML",
            changed_by_user_id=current_user.id,
            snapshot_json=snapshot,
            diff_json=[],
        )
    )
    record_audit_event(
        db,
        action="measurement.imported_vit",
        resource_type="measurement_record",
        resource_id=record.id,
        user_id=current_user.id,
        request=request,
        metadata={"customer_id": str(customer.id), "unit": unit},
    )
    db.commit()
    db.refresh(record)
    return _serialize_record(record, display_unit=unit)
