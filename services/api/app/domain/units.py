"""Exact unit conversion utilities between inches (in), centimetres (cm), and millimetres (mm).

Canonical storage in the database is millimetres (mm) using exact IEEE definitions:
  1 inch = 25.4 mm
  1 cm   = 10.0 mm
"""

from decimal import ROUND_HALF_UP, Decimal
from typing import Literal

UnitCode = Literal["in", "cm"]

MM_PER_INCH = Decimal("25.4")
MM_PER_CM = Decimal("10.0")


def to_mm(value: float | Decimal, unit: UnitCode) -> float:
    """Convert a length value from inches or centimetres to millimetres with 0.01 mm precision."""
    dec_val = Decimal(str(value))
    factor = MM_PER_INCH if unit == "in" else MM_PER_CM
    result = (dec_val * factor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return float(result)


def from_mm(value_mm: float | Decimal, unit: UnitCode, decimals: int = 2) -> float:
    """Convert canonical millimetres to inches or centimetres."""
    dec_val = Decimal(str(value_mm))
    factor = MM_PER_INCH if unit == "in" else MM_PER_CM
    quant = Decimal("1").scaleb(-decimals)
    result = (dec_val / factor).quantize(quant, rounding=ROUND_HALF_UP)
    return float(result)


def convert_dict_to_mm(values: dict[str, float], unit: UnitCode) -> dict[str, float]:
    return {k: to_mm(v, unit) for k, v in values.items() if v is not None}


def convert_dict_from_mm(
    values_mm: dict[str, float], unit: UnitCode, decimals: int = 2
) -> dict[str, float]:
    return {k: from_mm(v, unit, decimals=decimals) for k, v in values_mm.items() if v is not None}
