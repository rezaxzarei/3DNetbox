"""Permission-safe Scene v1 JSON builder and cable-trace redaction engine.

Every object (racks, devices, modules, cables, trace hops, counts, aggregates) MUST pass
through caller-supplied permission checks (.restrict(user, 'view') in Django views) so
hidden objects NEVER leak via geometry, counts, cable traces, or exports.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict
from typing import Any

from netbox_3dnetbox.services.matching import CatalogMatcher

SCENE_SCHEMA_VERSION = "1.0.0"

# TIA-598-D & standard jacket color fallbacks when NetBox Cable.color is blank
CABLE_TYPE_DEFAULT_COLORS: dict[str, str] = {
    "mmf-om1": "#f97316",
    "mmf-om2": "#f97316",
    "mmf-om3": "#06b6d4",
    "mmf-om4": "#06b6d4",
    "mmf-om5": "#84cc16",
    "smf-os1": "#eab308",
    "smf-os2": "#eab308",
    "smf": "#eab308",
    "dac-passive": "#1e293b",
    "dac-active": "#334155",
    "aoc": "#0ea5e9",
    "cat6": "#2563eb",
    "cat6a": "#1d4ed8",
    "cat8": "#4f46e5",
    "power": "#dc2626",
}


def resolve_rack_dimensions_mm(rack: dict[str, Any]) -> dict[str, Any]:
    """Resolve effective rack outer dimensions: RackType first (NetBox 4.7+), then legacy Rack fields."""
    rt = rack.get("rack_type") or {}
    u_height = int(rt.get("u_height") or rack.get("u_height") or 42)
    unit = rt.get("outer_unit") or rack.get("outer_unit") or "mm"
    mult = 25.4 if unit == "in" else 1.0

    raw_h = rt.get("outer_height") or rack.get("outer_height")
    raw_w = rt.get("outer_width") or rack.get("outer_width")
    raw_d = rt.get("outer_depth") or rack.get("outer_depth")

    height_mm = round(float(raw_h) * mult, 2) if raw_h else round(u_height * 44.45 + 124.0, 2)
    width_mm = round(float(raw_w) * mult, 2) if raw_w else 600.0
    depth_mm = round(float(raw_d) * mult, 2) if raw_d else 1070.0
    mounting_depth_mm = rt.get("mounting_depth") or rack.get("mounting_depth")

    return {
        "u_height": u_height,
        "starting_unit": int(rt.get("starting_unit") or rack.get("starting_unit") or 1),
        "desc_units": bool(rt.get("desc_units") if "desc_units" in rt else rack.get("desc_units", False)),
        "form_factor": str(rt.get("form_factor") or rack.get("form_factor") or "4-post-cabinet"),
        "height_mm": height_mm,
        "width_mm": width_mm,
        "depth_mm": depth_mm,
        "mounting_depth_mm": float(mounting_depth_mm) if mounting_depth_mm else None,
        "source": "rack_type" if rt else "legacy_rack",
    }


def serialize_device_node(
    dev: dict[str, Any],
    matcher: CatalogMatcher,
    manual_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Serialize a single authorized NetBox device into a Scene v1 device node."""
    dt = dev.get("device_type") or {}
    match = matcher.match(
        slug=dt.get("slug"),
        part_number=dt.get("part_number"),
        u_height=float(dt.get("u_height") or 1.0),
        is_full_depth=bool(dt.get("is_full_depth", True)),
        manual_override=manual_override,
    )
    return {
        "id": dev["id"],
        "name": str(dev.get("name") or f"Device-{dev['id']}"),
        "url": str(dev.get("url") or f"/dcim/devices/{dev['id']}/"),
        "role": str(dev.get("role") or ""),
        "role_color": str(dev.get("role_color") or "#64748b"),
        "status": str(dev.get("status") or "active"),
        "position_u": dev.get("position"),
        "face": str(dev.get("face") or "front"),
        "u_height": float(dt.get("u_height") or 1.0),
        "is_full_depth": bool(dt.get("is_full_depth", True)),
        "airflow": dev.get("airflow") or dt.get("airflow"),
        "cooling_method": dt.get("cooling_method") or "air",
        "end_of_life": dt.get("end_of_life"),
        "manufacturer": str(dt.get("manufacturer") or ""),
        "model": str(dt.get("model") or ""),
        "device_type_slug": str(dt.get("slug") or ""),
        "power_draw_w": float(dev.get("power_draw_w") or 0.0),
        "weight_kg": float(dev.get("weight_kg") or 0.0),
        "custom_fields": dict(dev.get("custom_fields") or {}),
        "modules": list(dev.get("modules") or []),
        "child_devices": list(dev.get("child_devices") or []),
        "match": asdict(match),
    }


def build_rack_scene(
    rack: dict[str, Any],
    authorized_devices: list[dict[str, Any]],
    authorized_cables: list[dict[str, Any]],
    matcher: CatalogMatcher,
    overrides_by_dt_slug: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build Scene v1 JSON payload for a single rack (Vertical Slice & Rack 3D Tab).

    All inputs MUST already be permission-filtered via .restrict(user, 'view').
    Counts and utilization are derived strictly from authorized_devices so hidden
    devices never leak through aggregate counts.
    """
    overrides = overrides_by_dt_slug or {}
    rack_dims = resolve_rack_dimensions_mm(rack)
    rt = rack.get("rack_type") or {}
    rack_match = matcher.match(
        slug=rt.get("slug"),
        part_number=rt.get("part_number"),
        u_height=float(rack_dims["u_height"]),
        is_full_depth=True,
    )

    device_nodes = [
        serialize_device_node(d, matcher, manual_override=overrides.get((d.get("device_type") or {}).get("slug", "")))
        for d in authorized_devices
    ]
    used_u = sum(d["u_height"] for d in device_nodes if d["position_u"] is not None)
    total_power_w = round(sum(d["power_draw_w"] for d in device_nodes), 2)
    total_weight_kg = round(sum(d["weight_kg"] for d in device_nodes), 2)

    cable_nodes = []
    for c in authorized_cables:
        ctype = str(c.get("type") or "")
        color = str(c.get("color") or "").strip()
        if color and not color.startswith("#"):
            color = f"#{color}"
        cable_nodes.append(
            {
                "id": c["id"],
                "label": str(c.get("label") or f"Cable #{c['id']}"),
                "type": ctype,
                "profile": str(c.get("profile") or "single-1c1p"),
                "bundle_id": c.get("bundle_id"),
                "color": color or CABLE_TYPE_DEFAULT_COLORS.get(ctype, "#38bdf8"),
                "length_m": c.get("length_m"),
                "a_terminations": list(c.get("a_terminations") or []),
                "b_terminations": list(c.get("b_terminations") or []),
            }
        )

    return {
        "schema_version": SCENE_SCHEMA_VERSION,
        "scope": "rack",
        "rack": {
            "id": rack["id"],
            "name": str(rack.get("name") or f"Rack-{rack['id']}"),
            "url": str(rack.get("url") or f"/dcim/racks/{rack['id']}/"),
            "site_name": str(rack.get("site_name") or ""),
            "location_name": str(rack.get("location_name") or ""),
            "cooling_capability": rack.get("cooling_capability"),
            "cooling_capacity_kw": rack.get("cooling_capacity_kw"),
            "dimensions_mm": rack_dims,
            "match": asdict(rack_match),
            "summary": {
                "visible_device_count": len(device_nodes),
                "used_u": round(used_u, 1),
                "u_utilization_pct": round(min(100.0, (used_u / max(rack_dims["u_height"], 1)) * 100.0), 1),
                "visible_power_w": total_power_w,
                "visible_weight_kg": total_weight_kg,
                "visible_cable_count": len(cable_nodes),
            },
        },
        "devices": device_nodes,
        "cables": cable_nodes,
    }


def redact_cable_trace(
    raw_hops: list[dict[str, Any]],
    can_view_object: Callable[[str, int], bool],
) -> dict[str, Any]:
    """Filter an end-to-end CablePath trace so unauthorized hops NEVER leak metadata.

    Each raw hop has: {"object_type": "dcim.device"|"dcim.cable"|..., "object_id": int,
    "name": str, "rack_id": int|None, "rack_name": str|None, "port_name": str|None}.
    Any hop failing `can_view_object(object_type, object_id)` is replaced with an opaque
    redacted placeholder carrying ZERO identifying metadata.
    """
    safe_hops: list[dict[str, Any]] = []
    redacted_count = 0
    for idx, hop in enumerate(raw_hops):
        otype = str(hop.get("object_type", ""))
        oid = int(hop.get("object_id", 0))
        if can_view_object(otype, oid):
            safe_hops.append(
                {
                    "hop_index": idx,
                    "redacted": False,
                    "object_type": otype,
                    "object_id": oid,
                    "name": str(hop.get("name", "")),
                    "rack_id": hop.get("rack_id"),
                    "rack_name": hop.get("rack_name"),
                    "port_name": hop.get("port_name"),
                }
            )
        else:
            redacted_count += 1
            safe_hops.append(
                {
                    "hop_index": idx,
                    "redacted": True,
                    "reason": "permission_denied",
                }
            )
    return {
        "schema_version": SCENE_SCHEMA_VERSION,
        "scope": "cable",
        "hop_count": len(safe_hops),
        "redacted_hop_count": redacted_count,
        "hops": safe_hops,
    }


def build_synthetic_room_scene(
    rack_count: int = 200,
    devices_per_rack: int = 25,
    cable_count: int = 20_000,
) -> dict[str, Any]:
    """Generate a deterministic room fixture for performance benchmarking (200 racks / 5k devs / 20k cables)."""
    racks = []
    cols = 20
    for r in range(rack_count):
        row, col = divmod(r, cols)
        racks.append(
            {
                "id": r + 1,
                "name": f"R{row + 1:02d}-{col + 1:02d}",
                "x_mm": col * 850,
                "y_mm": row * 2400,
                "z_mm": 0,
                "rotation_deg": 0 if row % 2 == 0 else 180,
                "u_height": 42,
                "width_mm": 600,
                "height_mm": 1991,
                "depth_mm": 1070,
                "device_count": devices_per_rack,
                "u_utilization_pct": round((devices_per_rack / 42.0) * 100.0, 1),
                "power_w": devices_per_rack * 280,
            }
        )

    devices = []
    dev_id = 1
    for r in range(rack_count):
        for u in range(devices_per_rack):
            devices.append(
                {
                    "id": dev_id,
                    "rack_id": r + 1,
                    "name": f"srv-{r + 1:03d}-u{u + 1:02d}",
                    "position_u": u + 1,
                    "u_height": 1.0,
                    "role_color": "#3b82f6" if u < 22 else "#10b981",
                }
            )
            dev_id += 1

    # Compact room-level cable endpoints for instanced/batched line rendering
    cables = []
    for c in range(cable_count):
        r_a = (c % rack_count) + 1
        r_b = ((c + 1 + (c % 3)) % rack_count) + 1
        cables.append(
            {
                "id": c + 1,
                "rack_a": r_a,
                "rack_b": r_b,
                "color": "#06b6d4" if c % 3 == 0 else ("#eab308" if c % 3 == 1 else "#2563eb"),
            }
        )

    return {
        "schema_version": SCENE_SCHEMA_VERSION,
        "scope": "room",
        "room": {
            "id": 1,
            "name": "Perf-Benchmark-Hall-A",
            "width_mm": cols * 850 + 2000,
            "depth_mm": (rack_count // cols) * 2400 + 2000,
            "ceiling_height_mm": 3600,
            "tile_pitch_mm": 600,
        },
        "racks": racks,
        "devices": devices,
        "cables": cables,
    }
