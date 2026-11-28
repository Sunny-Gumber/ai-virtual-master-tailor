# SPDX-License-Identifier: LGPL-3.0-or-later
"""NAVIC geometry-driven fabric calculator and grainline-safe cutting layout engine."""

from navic_fabric.layout import (
    FABRIC_TYPE_SPECS,
    FabricConfig,
    calculate_fabric_and_layout,
)

__all__ = ["FABRIC_TYPE_SPECS", "FabricConfig", "calculate_fabric_and_layout"]
