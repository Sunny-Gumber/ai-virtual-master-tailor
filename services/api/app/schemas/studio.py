# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pydantic schemas for the End-to-End Cut & Stitch Studio API."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

UnitLiteral = Literal["in", "cm"]
PaperLiteral = Literal["A4", "A3", "A0"]


class DesignOptionsInput(BaseModel):
    neckline: Literal["round", "v_neck", "boat", "square", "sweetheart"] = "round"
    back_neckline: Literal["round", "v_neck", "boat", "square"] = "round"
    sleeve_style: Literal["sleeveless", "short", "elbow", "three_quarter", "full"] = "three_quarter"
    fit_profile: Literal["snug", "fitted", "regular", "comfort", "loose"] = "regular"
    flare_level: Literal["subtle", "classic", "generous"] = "classic"
    pleat_style: Literal["simple", "semi_patiala", "full_patiala"] = "simple"
    hook_side: Literal["front_hook", "back_hook"] = "front_hook"
    slit_from_waist_in: float = Field(default=7.0, ge=3.0, le=14.0)
    side_seam_allowance_in: float = Field(default=1.5, ge=0.5, le=2.5)
    hem_allowance_in: float = Field(default=1.5, ge=0.5, le=3.0)
    include_lining: bool = False
    panel_count: Literal[8, 12, 16] = 12
    churi_length_in: float = Field(default=10.0, ge=6.0, le=18.0)


class FabricConfigInput(BaseModel):
    fabric_width_inches: float = Field(default=44.0, ge=28.0, le=72.0)
    fabric_type: Literal["cotton", "rayon", "silk", "crepe", "linen", "polyester"] = "cotton"
    garment_count: int = Field(default=1, ge=1, le=20)
    has_nap_or_one_way_print: bool = False
    print_repeat_mm: float = Field(default=0.0, ge=0.0, le=600.0)
    available_fabric_metres: float | None = Field(default=None, gt=0.0, le=50.0)


class StudioGenerateRequest(BaseModel):
    garment_code: str = Field(min_length=2, max_length=64)
    unit: UnitLiteral = "in"
    customer_id: UUID | None = None
    measurement_record_id: UUID | None = None
    customer_name: str | None = Field(default=None, max_length=150)
    measurements: dict[str, float] = Field(default_factory=dict)
    design_options: DesignOptionsInput = Field(default_factory=DesignOptionsInput)
    fabric_config: FabricConfigInput = Field(default_factory=FabricConfigInput)
    save_run: bool = True


class StudioPdfExportRequest(StudioGenerateRequest):
    export_kind: Literal["tiled_pattern", "execution_guide"] = "tiled_pattern"
    paper_size: PaperLiteral = "A4"


class PatternRunSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    customer_id: UUID | None
    measurement_record_id: UUID | None
    garment_code: str
    garment_name: str
    formula_version: str
    verification_status: str
    unit_display: str
    qc_report_json: dict[str, Any]
    summary_json: dict[str, Any]
    created_at: datetime
