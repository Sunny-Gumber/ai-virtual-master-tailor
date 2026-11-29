# SPDX-License-Identifier: LGPL-3.0-or-later
"""Data models for drafted pattern pieces, seam topology, QC checks, and execution steps."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

from shapely.geometry import Polygon

from navic_patterns.geometry import DartSpec, DimensionCallout, EdgeSpec, Notch, Point, UnitCode

FabricRole = Literal["main", "lining", "contrast", "interfacing"]
VerificationStatus = Literal["community_draft", "math_verified", "toile_verified"]


@dataclass
class DesignOptions:
    """User-customizable garment design options that directly drive pattern geometry."""

    neckline: str = "round"  # round | v_neck | boat | square | sweetheart
    back_neckline: str = "round"
    sleeve_style: str = "three_quarter"  # sleeveless | short | elbow | three_quarter | full
    fit_profile: str = "regular"  # snug | fitted | regular | comfort | loose
    flare_level: str = "classic"  # subtle | classic | generous (A-line)
    pleat_style: str = "simple"  # simple (1.8x) | semi_patiala (2.5x) | full_patiala (3.2x)
    hook_side: str = "front_hook"  # front_hook | back_hook (blouse)
    slit_from_waist_mm: float = 177.8  # 7 in below waist (~21.5 in from HPS)
    side_seam_allowance_mm: float = 38.1  # 1.5 in Indian boutique alteration margin
    standard_seam_allowance_mm: float = 12.7  # 0.5 in shoulder/armhole/waist
    hem_allowance_mm: float = 38.1  # 1.5 in hem turn
    include_lining: bool = False
    panel_count: int = 12  # 8 | 12 | 16 kalis for Anarkali & Lehenga
    churi_length_mm: float = 254.0  # 10 in ankle gathers extension for Churidar


@dataclass
class PatternPiece:
    piece_code: str
    name: str
    fabric_role: FabricRole
    cut_quantity: int
    cut_on_fold: bool
    mirror_pair: bool
    allowed_rotations: tuple[int, ...]  # (0,) for nap/one-way, (0, 180) for grain-safe, (45,) bias
    edges: list[EdgeSpec]
    sew_polygon: Polygon
    cut_polygon: Polygon
    grainline: tuple[Point, Point]
    notches: list[Notch] = field(default_factory=list)
    darts: list[DartSpec] = field(default_factory=list)
    callouts: list[DimensionCallout] = field(default_factory=list)
    notes: str = ""

    @property
    def cut_instruction(self) -> str:
        if self.cut_on_fold:
            return f"CUT {self.cut_quantity} ON FOLD ({self.fabric_role.upper()})"
        if self.mirror_pair:
            return f"CUT {self.cut_quantity} MIRRORED PAIR ({self.fabric_role.upper()})"
        return f"CUT {self.cut_quantity} ({self.fabric_role.upper()})"

    def edge_by_name(self, name: str) -> EdgeSpec | None:
        for e in self.edges:
            if e.name == name:
                return e
        return None

    @property
    def bbox_mm(self) -> tuple[float, float, float, float]:
        minx, miny, maxx, maxy = self.cut_polygon.bounds
        return (round(minx, 2), round(miny, 2), round(maxx, 2), round(maxy, 2))

    @property
    def width_mm(self) -> float:
        minx, _, maxx, _ = self.cut_polygon.bounds
        return round(maxx - minx, 2)

    @property
    def height_mm(self) -> float:
        _, miny, _, maxy = self.cut_polygon.bounds
        return round(maxy - miny, 2)

    @property
    def area_sq_mm(self) -> float:
        return round(float(self.cut_polygon.area), 2)


@dataclass(frozen=True)
class StitchingSeam:
    """Declares two edges (or edge groups) that will be stitched together for QC verification."""

    name: str
    piece_a: str
    edges_a: tuple[str, ...]
    piece_b: str
    edges_b: tuple[str, ...]
    expected_ease_min_mm: float = -2.0
    expected_ease_max_mm: float = 2.0


@dataclass(frozen=True)
class FormulaAuditItem:
    parameter: str
    formula: str
    value_mm: float
    explanation: str


@dataclass(frozen=True)
class ChalkMarkingStep:
    step_number: int
    piece_name: str
    action: str
    measurement_mm: float | None
    detail: str


@dataclass(frozen=True)
class QCCheckResult:
    code: str
    status: Literal["pass", "warning", "error"]
    message: str
    measured_delta_mm: float | None = None


@dataclass
class QCReport:
    passed: bool
    checks: list[QCCheckResult]

    @property
    def warnings(self) -> list[QCCheckResult]:
        return [c for c in self.checks if c.status == "warning"]

    @property
    def errors(self) -> list[QCCheckResult]:
        return [c for c in self.checks if c.status == "error"]


@dataclass
class DraftedPattern:
    garment_code: str
    garment_name: str
    formula_version: str
    method_reference: str
    verification_status: VerificationStatus
    unit_display: UnitCode
    measurements_used_mm: dict[str, float]
    ease_applied_mm: dict[str, float]
    design_options: DesignOptions
    pieces: list[PatternPiece]
    seams: list[StitchingSeam]
    formula_audit: list[FormulaAuditItem]
    chalk_steps: list[ChalkMarkingStep]
    qc_report: QCReport
    extra_metadata: dict[str, Any] = field(default_factory=dict)
