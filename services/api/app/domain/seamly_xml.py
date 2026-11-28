"""Seamly2D / OpenSloper individual measurement (.vit / .smis) XML interchange.

Provides clean file-format interoperability without linking GPLv3 code.
Uses defusedxml for safe XML parsing against XXE/entity-expansion attacks.
"""

from xml.etree.ElementTree import Element, SubElement, tostring

from defusedxml import ElementTree as DefusedET

from app.domain.measurement_registry import CATALOG_BY_KEY, MEASUREMENT_CATALOG
from app.domain.units import UnitCode, from_mm, to_mm

SEAMLY_TO_LOCAL: dict[str, str] = {
    spec.seamly_name: spec.key for spec in MEASUREMENT_CATALOG if spec.seamly_name
}


def export_seamly_vit(
    *,
    customer_name: str,
    unit: UnitCode,
    body_mm: dict[str, float],
    garment_mm: dict[str, float],
    custom_measurements: list[dict],
    notes: str | None = None,
) -> str:
    """Serialize customer measurements into Seamly2D individual (.vit) XML format."""
    root = Element("vit")
    version = SubElement(root, "version")
    version.text = "0.5.3"
    read_only = SubElement(root, "read-only")
    read_only.text = "false"

    notes_el = SubElement(root, "notes")
    notes_el.text = notes or "Exported from AI Virtual Master Tailor"

    unit_el = SubElement(root, "unit")
    unit_el.text = "inch" if unit == "in" else "cm"

    personal = SubElement(root, "personal")
    family_name = SubElement(personal, "family-name")
    given_name = SubElement(personal, "given-name")
    parts = customer_name.strip().split(" ", 1)
    given_name.text = parts[0]
    family_name.text = parts[1] if len(parts) > 1 else ""

    bm = SubElement(root, "body-measurements")

    for key, val_mm in sorted(body_mm.items()):
        spec = CATALOG_BY_KEY.get(key)
        name = spec.seamly_name if (spec and spec.seamly_name) else f"@body_{key}"
        SubElement(
            bm,
            "m",
            {
                "name": name,
                "value": str(from_mm(val_mm, unit, decimals=2)),
                "description": spec.label if spec else key,
            },
        )

    for key, val_mm in sorted(garment_mm.items()):
        spec = CATALOG_BY_KEY.get(key)
        SubElement(
            bm,
            "m",
            {
                "name": f"@garment_{key}",
                "value": str(from_mm(val_mm, unit, decimals=2)),
                "description": spec.label if spec else key,
            },
        )

    for custom in custom_measurements:
        val_mm = custom.get("value_mm")
        if val_mm is None:
            continue
        SubElement(
            bm,
            "m",
            {
                "name": f"@custom_{custom['field_key']}",
                "value": str(from_mm(val_mm, unit, decimals=2)),
                "description": custom.get("label", custom["field_key"]),
            },
        )

    return '<?xml version="1.0" encoding="UTF-8"?>\n' + tostring(root, encoding="unicode")


def import_seamly_vit(xml_content: str) -> dict:
    """Parse Seamly2D/OpenSloper .vit/.smis XML into separated measurement buckets."""
    root = DefusedET.fromstring(xml_content)
    unit_text = (root.findtext("unit") or "cm").strip().lower()
    unit: UnitCode = "in" if unit_text in ("in", "inch", "inches") else "cm"
    notes = root.findtext("notes")

    body_mm: dict[str, float] = {}
    garment_mm: dict[str, float] = {}
    custom_measurements: list[dict] = []

    bm = root.find("body-measurements")
    if bm is not None:
        for m in bm.findall("m"):
            name = (m.attrib.get("name") or "").strip()
            raw_val = (m.attrib.get("value") or "").strip()
            if not name or not raw_val:
                continue
            try:
                numeric = float(raw_val)
            except ValueError:
                continue
            val_mm = to_mm(numeric, unit)

            if name in SEAMLY_TO_LOCAL:
                body_mm[SEAMLY_TO_LOCAL[name]] = val_mm
            elif name.startswith("@body_"):
                local_key = name.removeprefix("@body_")
                body_mm[local_key] = val_mm
            elif name.startswith("@garment_"):
                local_key = name.removeprefix("@garment_")
                garment_mm[local_key] = val_mm
            else:
                clean_key = name.lstrip("@").removeprefix("custom_")
                custom_measurements.append(
                    {
                        "field_key": clean_key,
                        "label": m.attrib.get("description") or clean_key.replace("_", " ").title(),
                        "category": "body",
                        "value_mm": val_mm,
                        "unit_entered": unit,
                        "notes": "Imported from Seamly2D .vit",
                    }
                )

    return {
        "unit_entered": unit,
        "body_measurements_mm": body_mm,
        "garment_measurements_mm": garment_mm,
        "custom_measurements": custom_measurements,
        "fitting_notes": notes,
    }
