"""Measurement record, separated ease buckets, custom fields, and history schemas."""

import re
from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

UnitLiteral = Literal["in", "cm"]
CategoryLiteral = Literal["body", "garment", "wearing_ease", "design_ease"]


class CustomMeasurementInput(BaseModel):
    field_key: str = Field(min_length=1, max_length=64)
    label: str = Field(min_length=1, max_length=120)
    category: CategoryLiteral = "body"
    value: float = Field(gt=-500.0, lt=5000.0)
    unit: UnitLiteral | None = None
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("field_key")
    @classmethod
    def normalize_key(cls, v: str) -> str:
        slug = re.sub(r"[^a-z0-9_]+", "_", v.strip().lower()).strip("_")
        if not slug:
            raise ValueError("Custom field key must contain letters or numbers.")
        return slug


class CustomMeasurementOutput(BaseModel):
    field_key: str
    label: str
    category: CategoryLiteral
    value: float
    value_mm: float
    unit_entered: UnitLiteral
    notes: str | None = None


class MeasurementCreateRequest(BaseModel):
    record_label: str = Field(default="Standard Measurements", min_length=1, max_length=120)
    garment_context: str | None = Field(default=None, max_length=64)
    unit: UnitLiteral = "in"
    weight_kg: float | None = None
    body_measurements: dict[str, float] = Field(default_factory=dict)
    garment_measurements: dict[str, float] = Field(default_factory=dict)
    wearing_ease: dict[str, float] = Field(default_factory=dict)
    design_ease: dict[str, float] = Field(default_factory=dict)
    custom_measurements: list[CustomMeasurementInput] = Field(default_factory=list)
    fitting_notes: str | None = Field(default=None, max_length=4000)
    is_current: bool = True
    change_reason: str | None = Field(default="Initial measurement entry", max_length=255)
    extension_metadata: dict[str, Any] = Field(default_factory=dict)


class MeasurementUpdateRequest(BaseModel):
    record_label: str | None = Field(default=None, min_length=1, max_length=120)
    garment_context: str | None = Field(default=None, max_length=64)
    unit: UnitLiteral = "in"
    weight_kg: float | None = None
    body_measurements: dict[str, float] | None = None
    garment_measurements: dict[str, float] | None = None
    wearing_ease: dict[str, float] | None = None
    design_ease: dict[str, float] | None = None
    custom_measurements: list[CustomMeasurementInput] | None = None
    fitting_notes: str | None = Field(default=None, max_length=4000)
    is_current: bool | None = None
    change_reason: str | None = Field(default=None, max_length=255)
    extension_metadata: dict[str, Any] | None = None


class MeasurementWarning(BaseModel):
    code: str
    severity: str
    field: str
    related_fields: list[str]
    message: str
    guidance: str


class MeasurementRecordResponse(BaseModel):
    id: UUID
    customer_id: UUID
    owner_user_id: UUID
    record_label: str
    garment_context: str | None
    unit_entered: UnitLiteral
    display_unit: UnitLiteral
    weight_kg: float | None
    body_measurements: dict[str, float]
    garment_measurements: dict[str, float]
    wearing_ease: dict[str, float]
    design_ease: dict[str, float]
    body_measurements_mm: dict[str, float]
    garment_measurements_mm: dict[str, float]
    wearing_ease_mm: dict[str, float]
    design_ease_mm: dict[str, float]
    custom_measurements: list[CustomMeasurementOutput]
    validation_warnings: list[MeasurementWarning]
    fitting_notes: str | None
    is_current: bool
    current_version: int
    schema_version: str
    extension_metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class MeasurementHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    customer_id: UUID
    measurement_record_id: UUID
    version_number: int
    change_type: str
    change_reason: str | None
    changed_by_user_id: UUID | None
    snapshot_json: dict[str, Any]
    diff_json: list[dict[str, Any]]
    recorded_at: datetime


class CustomFieldDefinitionCreate(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    field_key: str | None = Field(default=None, max_length=64)
    category: CategoryLiteral = "body"
    guidance: str | None = Field(default=None, max_length=1000)
    default_unit: UnitLiteral = "in"


class CustomFieldDefinitionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    owner_user_id: UUID
    field_key: str
    label: str
    category: CategoryLiteral
    guidance: str | None
    default_unit: UnitLiteral
    is_active: bool
    created_at: datetime


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID | None
    action: str
    resource_type: str
    resource_id: str | None
    ip_address: str | None
    metadata_json: dict[str, Any]
    created_at: datetime
