"""One-way read-only rack coordinate importer from netbox-floorplan-plugin (ADR-009).

Uses optional runtime model lookup (`django.apps.apps.get_model`) with zero hard dependency
and zero LGPL code copying.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ImportedRackCoord:
    """Normalized rack coordinate extracted from an external 2D floorplan record."""

    rack_id: int
    x_mm: int
    y_mm: int
    rotation_deg: int
    source: str = "netbox_floorplan"


def parse_floorplan_canvas_json(
    canvas_json: dict[str, Any],
    grid_unit_mm: int = 100,
) -> list[ImportedRackCoord]:
    """Extract rack placements from a netbox-floorplan Fabric.js canvas JSON payload."""
    results: list[ImportedRackCoord] = []
    for obj in canvas_json.get("objects", []):
        if not isinstance(obj, dict):
            continue
        nb_obj = obj.get("netboxObject") or {}
        if nb_obj.get("type") != "rack" or not nb_obj.get("id"):
            continue
        rack_id = int(nb_obj["id"])
        left = float(obj.get("left", 0.0))
        top = float(obj.get("top", 0.0))
        angle = round(float(obj.get("angle", 0.0))) % 360
        results.append(
            ImportedRackCoord(
                rack_id=rack_id,
                x_mm=round(left * grid_unit_mm / 10.0),
                y_mm=round(top * grid_unit_mm / 10.0),
                rotation_deg=angle,
            )
        )
    return results


def discover_floorplan_model() -> Any | None:
    """Safely check if netbox_floorplan.Floorplan is installed in the active NetBox instance."""
    try:
        from django.apps import apps

        return apps.get_model("netbox_floorplan", "Floorplan")
    except (ImportError, LookupError):
        return None
