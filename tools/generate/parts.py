"""Reusable datacenter 3D part library (ports, cages, drive trays, PSUs, fans, plugs, racks).

All dimensions are in metres (mm * 0.001). Every part uses shared cached glTF meshes so
48-port switches and 24-drive servers stay compact and fast to instance in Three.js.
"""

from __future__ import annotations

import math

from tools.generate.glb_builder import (
    MM_TO_M,
    GLBBuilder,
    MaterialSpec,
    MeshData,
    make_box,
    make_cylinder,
    make_tube_along_points,
)

# Shared PBR material palette (metallic <= 0.55 so dark metal stays crisp under dim lighting)
STANDARD_MATERIALS: tuple[MaterialSpec, ...] = (
    MaterialSpec("chassis_dark", (0.14, 0.16, 0.19, 1.0), metallic=0.45, roughness=0.52),
    MaterialSpec("chassis_mid", (0.24, 0.27, 0.31, 1.0), metallic=0.45, roughness=0.48),
    MaterialSpec("chassis_steel", (0.58, 0.61, 0.65, 1.0), metallic=0.55, roughness=0.42),
    MaterialSpec("bezel_black", (0.07, 0.08, 0.09, 1.0), metallic=0.15, roughness=0.62),
    MaterialSpec("bezel_silver", (0.68, 0.71, 0.75, 1.0), metallic=0.52, roughness=0.38),
    MaterialSpec("accent_blue", (0.06, 0.42, 0.78, 1.0), metallic=0.2, roughness=0.45),
    MaterialSpec("accent_teal", (0.04, 0.56, 0.52, 1.0), metallic=0.25, roughness=0.45),
    MaterialSpec("accent_red", (0.76, 0.14, 0.16, 1.0), metallic=0.2, roughness=0.48),
    MaterialSpec("accent_orange", (0.86, 0.44, 0.08, 1.0), metallic=0.2, roughness=0.45),
    MaterialSpec("accent_yellow", (0.88, 0.72, 0.08, 1.0), metallic=0.2, roughness=0.45),
    MaterialSpec("fiber_aqua_om4", (0.08, 0.76, 0.82, 1.0), metallic=0.05, roughness=0.42),
    MaterialSpec("fiber_yellow_os2", (0.94, 0.80, 0.08, 1.0), metallic=0.05, roughness=0.42),
    MaterialSpec("port_cavity", (0.03, 0.035, 0.045, 1.0), metallic=0.1, roughness=0.85),
    MaterialSpec("port_gold", (0.82, 0.66, 0.22, 1.0), metallic=0.55, roughness=0.35),
    MaterialSpec("port_cage", (0.64, 0.67, 0.70, 1.0), metallic=0.55, roughness=0.36),
    MaterialSpec("led_green", (0.12, 0.92, 0.32, 1.0), metallic=0.0, roughness=0.2, emissive=(0.15, 0.85, 0.25)),
    MaterialSpec("led_amber", (0.95, 0.62, 0.08, 1.0), metallic=0.0, roughness=0.2, emissive=(0.85, 0.45, 0.05)),
    MaterialSpec("led_blue", (0.15, 0.55, 0.98, 1.0), metallic=0.0, roughness=0.2, emissive=(0.1, 0.45, 0.95)),
    MaterialSpec("rack_mesh_door", (0.09, 0.10, 0.12, 0.72), metallic=0.35, roughness=0.58, alpha_mode="BLEND"),
    MaterialSpec("lcd_screen", (0.08, 0.28, 0.42, 1.0), metallic=0.05, roughness=0.22, emissive=(0.06, 0.26, 0.44)),
    MaterialSpec("cable_black", (0.08, 0.085, 0.095, 1.0), metallic=0.05, roughness=0.62),
)


def register_standard_materials(b: GLBBuilder) -> None:
    for m in STANDARD_MATERIALS:
        b.add_material(m)


def register_part_rj45(b: GLBBuilder) -> int:
    """RJ45 (8P8C) shielded port jack centered at (0,0,0), facing +Z."""
    w, h, d = 15.0 * MM_TO_M, 13.0 * MM_TO_M, 8.0 * MM_TO_M
    prims = [
        make_box(w, h, d, "port_cage", (0.0, 0.0, -d * 0.5)),
        make_box(w * 0.78, h * 0.74, 2.0 * MM_TO_M, "port_cavity", (0.0, 0.0, 0.2 * MM_TO_M)),
        make_box(w * 0.55, 1.2 * MM_TO_M, 1.5 * MM_TO_M, "port_gold", (0.0, h * 0.24, 0.4 * MM_TO_M)),
        make_box(2.0 * MM_TO_M, 1.6 * MM_TO_M, 1.0 * MM_TO_M, "led_green", (-w * 0.34, h * 0.34, 0.8 * MM_TO_M)),
    ]
    return b.register_mesh("part_rj45", prims, cache_key="part_rj45")


def register_part_sfp_cage(b: GLBBuilder) -> int:
    """SFP/SFP+/SFP28 metallic cage (14 x 9.5 mm) facing +Z."""
    w, h, d = 14.2 * MM_TO_M, 9.6 * MM_TO_M, 12.0 * MM_TO_M
    prims = [
        make_box(w, h, d, "port_cage", (0.0, 0.0, -d * 0.5)),
        make_box(w * 0.84, h * 0.78, 2.0 * MM_TO_M, "port_cavity", (0.0, 0.0, 0.3 * MM_TO_M)),
        make_box(2.0 * MM_TO_M, 1.5 * MM_TO_M, 1.0 * MM_TO_M, "led_green", (w * 0.35, h * 0.38, 0.8 * MM_TO_M)),
    ]
    return b.register_mesh("part_sfp_cage", prims, cache_key="part_sfp_cage")


def register_part_qsfp_cage(b: GLBBuilder) -> int:
    """QSFP+/QSFP28/QSFP-DD metallic cage (19 x 9.5 mm) facing +Z."""
    w, h, d = 19.0 * MM_TO_M, 9.6 * MM_TO_M, 14.0 * MM_TO_M
    prims = [
        make_box(w, h, d, "port_cage", (0.0, 0.0, -d * 0.5)),
        make_box(w * 0.86, h * 0.78, 2.2 * MM_TO_M, "port_cavity", (0.0, 0.0, 0.3 * MM_TO_M)),
        make_box(2.2 * MM_TO_M, 1.6 * MM_TO_M, 1.0 * MM_TO_M, "led_blue", (w * 0.36, h * 0.38, 0.8 * MM_TO_M)),
    ]
    return b.register_mesh("part_qsfp_cage", prims, cache_key="part_qsfp_cage")


def register_part_lc_duplex(b: GLBBuilder, color_mat: str = "fiber_aqua_om4") -> int:
    """LC duplex fiber adapter facing +Z."""
    key = f"part_lc_duplex_{color_mat}"
    w, h, d = 13.0 * MM_TO_M, 9.4 * MM_TO_M, 10.0 * MM_TO_M
    prims = [
        make_box(w, h, d, color_mat, (0.0, 0.0, -d * 0.5)),
        make_box(4.4 * MM_TO_M, 5.2 * MM_TO_M, 2.0 * MM_TO_M, "port_cavity", (-3.1 * MM_TO_M, 0.0, 0.3 * MM_TO_M)),
        make_box(4.4 * MM_TO_M, 5.2 * MM_TO_M, 2.0 * MM_TO_M, "port_cavity", (3.1 * MM_TO_M, 0.0, 0.3 * MM_TO_M)),
    ]
    return b.register_mesh(key, prims, cache_key=key)


def register_part_mpo_adapter(b: GLBBuilder, color_mat: str = "fiber_aqua_om4") -> int:
    """MPO/MTP adapter facing -Z or +Z."""
    key = f"part_mpo_{color_mat}"
    w, h, d = 15.0 * MM_TO_M, 9.6 * MM_TO_M, 12.0 * MM_TO_M
    prims = [
        make_box(w, h, d, color_mat, (0.0, 0.0, -d * 0.5)),
        make_box(10.5 * MM_TO_M, 5.4 * MM_TO_M, 2.0 * MM_TO_M, "port_cavity", (0.0, 0.0, 0.3 * MM_TO_M)),
    ]
    return b.register_mesh(key, prims, cache_key=key)


def register_part_iec_outlet(b: GLBBuilder, kind: str = "c13") -> int:
    """IEC 60320 C13 / C14 / C19 / C20 socket facing +Z."""
    key = f"part_iec_{kind}"
    if kind in {"c19", "c20"}:
        w, h = 32.0 * MM_TO_M, 24.0 * MM_TO_M
        col = "accent_red" if kind == "c19" else "accent_yellow"
    else:
        w, h = 24.0 * MM_TO_M, 18.0 * MM_TO_M
        col = "bezel_black"
    d = 8.0 * MM_TO_M
    prims = [
        make_box(w, h, d, col, (0.0, 0.0, -d * 0.5)),
        make_box(w * 0.78, h * 0.72, 2.0 * MM_TO_M, "port_cavity", (0.0, 0.0, 0.4 * MM_TO_M)),
        # Three contact slots/pins
        make_box(2.2 * MM_TO_M, 4.5 * MM_TO_M, 1.8 * MM_TO_M, "port_gold", (-w * 0.22, -h * 0.1, 0.6 * MM_TO_M)),
        make_box(2.2 * MM_TO_M, 4.5 * MM_TO_M, 1.8 * MM_TO_M, "port_gold", (w * 0.22, -h * 0.1, 0.6 * MM_TO_M)),
        make_box(2.2 * MM_TO_M, 4.5 * MM_TO_M, 1.8 * MM_TO_M, "port_gold", (0.0, h * 0.16, 0.6 * MM_TO_M)),
    ]
    return b.register_mesh(key, prims, cache_key=key)


def register_part_drive_sff_25(b: GLBBuilder, vertical: bool = True) -> int:
    """2.5-inch SFF hot-swap drive sled with release latch and status LED."""
    key = "part_drive_sff_v" if vertical else "part_drive_sff_h"
    w, h = (15.5 * MM_TO_M, 75.0 * MM_TO_M) if vertical else (75.0 * MM_TO_M, 15.5 * MM_TO_M)
    d = 12.0 * MM_TO_M
    prims = [
        make_box(w, h, d, "bezel_black", (0.0, 0.0, -d * 0.5)),
        make_box(w * 0.84, h * 0.84, 2.5 * MM_TO_M, "chassis_mid", (0.0, 0.0, 1.2 * MM_TO_M)),
        # Release button
        make_box(
            w * 0.65 if vertical else 10.0 * MM_TO_M,
            9.0 * MM_TO_M if vertical else h * 0.65,
            3.5 * MM_TO_M,
            "accent_red",
            (0.0, -h * 0.34, 2.2 * MM_TO_M) if vertical else (-w * 0.35, 0.0, 2.2 * MM_TO_M),
        ),
        make_box(
            3.0 * MM_TO_M,
            3.0 * MM_TO_M,
            2.5 * MM_TO_M,
            "led_green",
            (0.0, h * 0.36, 2.0 * MM_TO_M) if vertical else (w * 0.36, 0.0, 2.0 * MM_TO_M),
        ),
    ]
    return b.register_mesh(key, prims, cache_key=key)


def register_part_psu_module(b: GLBBuilder, w_mm: float = 86.0, h_mm: float = 40.0) -> int:
    """Hot-swap server/switch PSU faceplate facing +Z (rotate 180 deg for rear)."""
    key = f"part_psu_{int(w_mm)}x{int(h_mm)}"
    w, h, d = w_mm * MM_TO_M, h_mm * MM_TO_M, 20.0 * MM_TO_M
    prims = [
        make_box(w, h, d, "chassis_steel", (0.0, 0.0, -d * 0.5)),
        make_box(w * 0.32, h * 0.58, 2.0 * MM_TO_M, "port_cavity", (-w * 0.25, 0.0, 0.4 * MM_TO_M)),
        # Pull handle bar
        make_box(w * 0.24, h * 0.14, 14.0 * MM_TO_M, "accent_orange", (w * 0.28, 0.0, 7.0 * MM_TO_M)),
        # Status LED
        make_box(3.5 * MM_TO_M, 3.5 * MM_TO_M, 2.0 * MM_TO_M, "led_green", (w * 0.05, h * 0.30, 0.8 * MM_TO_M)),
    ]
    return b.register_mesh(key, prims, cache_key=key)


def register_part_rack_ears(b: GLBBuilder, h_mm: float) -> int:
    """Left/right EIA-310 mounting ear pair (single 22 mm ear, instanced left & right)."""
    key = f"part_ear_{round(h_mm)}"
    w, h, d = 20.0 * MM_TO_M, max(h_mm - 1.0, 20.0) * MM_TO_M, 4.0 * MM_TO_M
    prims = [
        make_box(w, h, d, "chassis_steel", (0.0, 0.0, 0.0)),
        make_box(6.0 * MM_TO_M, 5.0 * MM_TO_M, d + 1.0 * MM_TO_M, "port_cavity", (0.0, h * 0.3, 0.0)),
        make_box(6.0 * MM_TO_M, 5.0 * MM_TO_M, d + 1.0 * MM_TO_M, "port_cavity", (0.0, -h * 0.3, 0.0)),
    ]
    return b.register_mesh(key, prims, cache_key=key)


def register_part_qsfp28_plug(b: GLBBuilder) -> int:
    """SFF-8661 QSFP28 transceiver/DAC plug shell (18.35 x 8.5 x 72.4 mm) + pull tab."""
    w, h, d = 18.35 * MM_TO_M, 8.5 * MM_TO_M, 72.4 * MM_TO_M
    prims = [
        make_box(w, h, d, "chassis_steel", (0.0, 0.0, 0.0)),
        make_box(w * 0.85, h * 0.65, 18.0 * MM_TO_M, "bezel_black", (0.0, 0.0, -d * 0.5 - 9.0 * MM_TO_M)),
        # Pull tab
        make_box(12.0 * MM_TO_M, 2.2 * MM_TO_M, 26.0 * MM_TO_M, "accent_blue", (0.0, -h * 0.32, -d * 0.5 - 15.0 * MM_TO_M)),
    ]
    return b.register_mesh("part_qsfp28_plug", prims, cache_key="part_qsfp28_plug")


def register_part_mtp_connector(b: GLBBuilder, color_mat: str = "fiber_aqua_om4") -> int:
    """12-fiber MTP/MPO connector housing + furcation boot."""
    key = f"part_mtp_conn_{color_mat}"
    w, h, d = 12.6 * MM_TO_M, 7.6 * MM_TO_M, 34.0 * MM_TO_M
    prims = [
        make_box(w, h, d, color_mat, (0.0, 0.0, 0.0)),
        make_box(6.4 * MM_TO_M, 2.5 * MM_TO_M, 6.0 * MM_TO_M, "bezel_silver", (0.0, 0.0, d * 0.5 + 3.0 * MM_TO_M)),
        make_cylinder(4.2 * MM_TO_M, 26.0 * MM_TO_M, "bezel_black", segments=10, axis="z", center=(0.0, 0.0, -d * 0.5 - 13.0 * MM_TO_M)),
    ]
    return b.register_mesh(key, prims, cache_key=key)


def make_cable_loop_mesh(
    length_m: float,
    outer_diameter_m: float,
    min_bend_radius_m: float,
    material_name: str,
) -> tuple[MeshData, tuple[float, float, float], tuple[float, float, float]]:
    """Build a smooth U-shaped / coiled cable spline strictly obeying min_bend_radius_m.

    Returns (tube_mesh, start_pos, end_pos) where both connector ends face +Z.
    """
    radius = max(min_bend_radius_m * 1.4, 0.08)
    # Compact display loop keeping both connectors visible side-by-side
    straight = max(min((length_m - math.pi * radius) * 0.25, 0.38), 0.14)
    pts: list[tuple[float, float, float]] = []
    # Left leg from front (z=0) back to z=-straight
    for i in range(6):
        t = i / 5.0
        pts.append((-radius, 0.015, -t * straight))
    # Semicircular bend of radius >= min_bend_radius_m
    arc_steps = 20
    for i in range(1, arc_steps):
        ang = math.pi * (1.0 - i / arc_steps)  # pi -> 0
        x = radius * math.cos(ang)
        z = -straight - radius * math.sin(ang)
        pts.append((x, 0.015, z))
    # Right leg returning to front (z=0)
    for i in range(6):
        t = i / 5.0
        pts.append((radius, 0.015, -(1.0 - t) * straight))

    tube = make_tube_along_points(pts, radius=outer_diameter_m * 0.5, material_name=material_name, radial_segments=12)
    return tube, pts[0], pts[-1]
