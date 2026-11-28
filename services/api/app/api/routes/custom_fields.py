"""Reusable tailor-defined custom measurement field routes."""

import re
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_permission
from app.core.audit import record_audit_event
from app.core.database import get_db
from app.core.security import Permission
from app.models.measurement import CustomFieldDefinition
from app.models.user import User
from app.schemas.measurement import CustomFieldDefinitionCreate, CustomFieldDefinitionResponse

router = APIRouter(prefix="/custom-fields", tags=["Custom Measurement Fields"])


def _slugify(label: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", label.strip().lower()).strip("_")
    return slug[:60] or "custom_field"


@router.get("", response_model=list[CustomFieldDefinitionResponse])
def list_custom_fields(
    current_user: User = Depends(require_permission(Permission.MEASUREMENTS_READ)),
    db: Session = Depends(get_db),
) -> list[CustomFieldDefinitionResponse]:
    fields = list(
        db.scalars(
            select(CustomFieldDefinition)
            .where(
                CustomFieldDefinition.owner_user_id == current_user.id,
                CustomFieldDefinition.is_active.is_(True),
            )
            .order_by(CustomFieldDefinition.created_at.asc())
        ).all()
    )
    return [CustomFieldDefinitionResponse.model_validate(f) for f in fields]


@router.post(
    "",
    response_model=CustomFieldDefinitionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_custom_field(
    payload: CustomFieldDefinitionCreate,
    request: Request,
    current_user: User = Depends(require_permission(Permission.CUSTOM_FIELDS_WRITE)),
    db: Session = Depends(get_db),
) -> CustomFieldDefinitionResponse:
    field_key = _slugify(payload.field_key or payload.label)
    existing = db.scalar(
        select(CustomFieldDefinition).where(
            CustomFieldDefinition.owner_user_id == current_user.id,
            CustomFieldDefinition.field_key == field_key,
        )
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Custom field '{field_key}' already exists for your account.",
        )

    defn = CustomFieldDefinition(
        owner_user_id=current_user.id,
        field_key=field_key,
        label=payload.label.strip(),
        category=payload.category,
        guidance=payload.guidance.strip() if payload.guidance else None,
        default_unit=payload.default_unit,
    )
    db.add(defn)
    db.flush()

    record_audit_event(
        db,
        action="custom_field.created",
        resource_type="custom_field_definition",
        resource_id=defn.id,
        user_id=current_user.id,
        request=request,
        metadata={"field_key": field_key, "category": defn.category},
    )
    db.commit()
    db.refresh(defn)
    return CustomFieldDefinitionResponse.model_validate(defn)


@router.delete("/{field_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_custom_field(
    field_id: UUID,
    request: Request,
    current_user: User = Depends(require_permission(Permission.CUSTOM_FIELDS_WRITE)),
    db: Session = Depends(get_db),
) -> None:
    defn = db.scalar(
        select(CustomFieldDefinition).where(
            CustomFieldDefinition.id == field_id,
            CustomFieldDefinition.owner_user_id == current_user.id,
        )
    )
    if defn is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Custom field not found.",
        )
    record_audit_event(
        db,
        action="custom_field.deleted",
        resource_type="custom_field_definition",
        resource_id=defn.id,
        user_id=current_user.id,
        request=request,
        metadata={"field_key": defn.field_key},
    )
    db.delete(defn)
    db.commit()
