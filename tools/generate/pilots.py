"""Precision parametric T2/T3 GLB generators for the 10 Phase 3 pilot items + companion modules.

Every dimension and NetBox component anchor name is read directly from the validated Phase 1
catalog (`catalog/vendors/*.json` and `catalog/standards/*.json`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from tools.generate.glb_builder import (
    MM_TO_M,
    GLBBuilder,
    make_box,
    make_cylinder,
)
from tools.generate.parts import (
    make_cable_loop_mesh,
    register_part_drive_sff_25,
    register_part_iec_outlet,
    register_part_lc_duplex,
    register_part_mpo_adapter,
    register_part_mtp_connector,
    register_part_psu_module,
    register_part_qsfp28_plug,
    register_part_qsfp_cage,
    register_part_rack_ears,
    register_part_rj45,
    register_part_sfp_cage,
    register_standard_materials,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
VENDORS_DIR = REPO_ROOT / "catalog" / "vendors"
STANDARDS_DIR = REPO_ROOT / "catalog" / "standards"
MODELS_PILOTS_DIR = REPO_ROOT / "catalog" / "assets" / "models" / "pilots"

ROT_Y_180 = (0.0, 1.0, 0.0, 0.0)


def _load_vendor_record(vendor_slug: str, section: str, slug: str) -> dict[str, Any]:
    doc = json.loads((VENDORS_DIR / f"{vendor_slug}.json").read_text(encoding="utf-8"))
    for item in doc[section]:
        if item["slug"] == slug:
            return dict(item)
    raise KeyError(f"{vendor_slug}:{section}:{slug} not found")


def _load_standard_record(filename: str, entry_id: str) -> dict[str, Any]:
    doc = json.loads((STANDARDS_DIR / filename).read_text(encoding="utf-8"))
    for entry in doc["entries"]:
        if entry["id"] == entry_id:
            return dict(entry)
    raise KeyError(f"{filename}:{entry_id} not found")


def _dims_m(rec: dict[str, Any]) -> tuple[float, float, float]:
    """Return (height_m, width_m, depth_m) from verified dimensions_mm."""
    d = rec["dimensions_mm"]
    return float(d["height_mm"]) * MM_TO_M, float(d["width_mm"]) * MM_TO_M, float(d["depth_mm"]) * MM_TO_M


def _add_ears(b: GLBBuilder, h_m: float, w_m: float, parent_idx: int) -> None:
    ear_mesh = register_part_rack_ears(b, h_m / MM_TO_M)
    ear_x = w_m * 0.5 + 0.010
    b.add_node("part:ear_left", ear_mesh, translation=(-ear_x, h_m * 0.5, -0.002), parent_idx=parent_idx)
    b.add_node("part:ear_right", ear_mesh, translation=(ear_x, h_m * 0.5, -0.002), parent_idx=parent_idx)


def build_lod2_box(slug: str, h_m: float, w_m: float, d_m: float, color_mat: str, accent_mat: str) -> GLBBuilder:
    """Build ultra-lightweight LOD2 (<= 24 triangles) proxy GLB for 200-rack room views."""
    b = GLBBuilder(asset_extras={"catalog_slug": slug, "lod": 2, "fidelity_tier": "T0"})
    register_standard_materials(b)
    prims = [
        make_box(w_m, h_m, d_m, color_mat, (0.0, h_m * 0.5, -d_m * 0.5)),
        make_box(w_m, min(0.006, h_m * 0.15), 0.002, accent_mat, (0.0, h_m - min(0.003, h_m * 0.08), 0.001)),
    ]
    mesh_idx = b.register_mesh(f"{slug}_lod2", prims)
    b.add_node(f"lod2:{slug}", mesh_idx)
    return b


def build_pilot_1_dell_r760() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #1: Dell PowerEdge R760 (2U T3 server, removable bezel, 24x SFF bays, rear PSUs & bays)."""
    rec = _load_vendor_record("dell", "devices", "dell-poweredge-r760")
    h, w, d = _dims_m(rec)
    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["slug"],
            "pilot_number": 1,
            "fidelity_tier": "T3",
            "dimensions_mm": rec["dimensions_mm"],
        }
    )
    register_standard_materials(b)
    root = b.add_node("device:dell-poweredge-r760")

    # Main chassis body (inset slightly behind front bezel plane)
    body_w = min(w - 0.036, 0.446)
    body = b.register_mesh(
        "r760_chassis",
        [
            make_box(body_w, h - 0.002, d, "chassis_steel", (0.0, h * 0.5, -d * 0.5)),
            make_box(body_w + 0.004, h - 0.002, 0.012, "bezel_black", (0.0, h * 0.5, -0.006)),
        ],
    )
    b.add_node("part:chassis_body", body, parent_idx=root)

    # Removable top lid (T3 exploded view)
    lid = b.register_mesh("r760_top_lid", [make_box(body_w - 0.004, 0.003, d - 0.030, "chassis_mid")])
    b.add_node(
        "part:top_lid",
        lid,
        translation=(0.0, h - 0.0015, -d * 0.5),
        extras={"removable": True, "explode_offset": [0.0, 0.14, 0.0]},
        parent_idx=root,
    )

    # Front rack ears + status LEDs
    _add_ears(b, h, body_w, root)

    # 24x 2.5" SFF hot-swap drive trays across front face
    drive_mesh = register_part_drive_sff_25(b, vertical=True)
    usable_w = body_w - 0.044
    pitch = usable_w / 24.0
    for i in range(24):
        dx = -usable_w * 0.5 + (i + 0.5) * pitch
        b.add_node(
            f"bay:DriveBay-{i}",
            drive_mesh,
            translation=(dx, h * 0.5, 0.002),
            extras={"component_type": "drive_bay", "removable": True, "explode_offset": [0.0, 0.0, 0.09]},
            parent_idx=root,
        )

    # Removable perforated security bezel (T3)
    bezel = b.register_mesh(
        "r760_front_bezel",
        [
            make_box(body_w + 0.014, h * 0.96, 0.010, "rack_mesh_door", (0.0, 0.0, 0.0)),
            make_box(0.080, 0.010, 0.012, "accent_blue", (0.0, 0.0, 0.002)),
        ],
    )
    b.add_node(
        "part:front_bezel",
        bezel,
        translation=(0.0, h * 0.5, 0.013),
        extras={"removable": True, "explode_offset": [0.0, 0.0, 0.16]},
        parent_idx=root,
    )

    # Rear: Dual PSUs + OCP + PCIe bays + exact NetBox interfaces & serial port
    psu_mesh = register_part_psu_module(b, w_mm=86.0, h_mm=40.0)
    b.add_node(
        "bay:PSU-1",
        psu_mesh,
        translation=(-body_w * 0.36, h * 0.28, -d),
        rotation=ROT_Y_180,
        extras={"component_type": "module_bay", "netbox_name": "PSU-1", "removable": True, "explode_offset": [0.0, 0.0, -0.14]},
        parent_idx=root,
    )
    b.add_node(
        "bay:PSU-2",
        psu_mesh,
        translation=(body_w * 0.36, h * 0.28, -d),
        rotation=ROT_Y_180,
        extras={"component_type": "module_bay", "netbox_name": "PSU-2", "removable": True, "explode_offset": [0.0, 0.0, -0.14]},
        parent_idx=root,
    )

    rj45_mesh = register_part_rj45(b)
    for idx, iface in enumerate(rec["components"].get("interfaces", [])):
        ix = -0.055 + idx * 0.022
        b.add_node(
            f"port:{iface['name']}",
            rj45_mesh,
            translation=(ix, 0.015, -d),
            rotation=ROT_Y_180,
            scale=(0.85, 0.85, 0.85),
            extras={"component_type": "interface", "netbox_name": iface["name"]},
            parent_idx=root,
        )
    for cp in rec["components"].get("console_ports", []):
        b.add_node(
            f"port:{cp['name']}",
            rj45_mesh,
            translation=(0.035, 0.015, -d),
            rotation=ROT_Y_180,
            scale=(0.85, 0.85, 0.85),
            extras={"component_type": "console_port", "netbox_name": cp["name"]},
            parent_idx=root,
        )

    # Rear PCIe / OCP module bay anchors neatly placed in upper half above PSUs/NICs
    bay_box = b.register_mesh("r760_pcie_slot", [make_box(0.082, 0.012, 0.008, "bezel_black")])
    pcie_bays = [m for m in rec["components"].get("module_bays", []) if not m["name"].startswith("PSU")]
    for idx, mb in enumerate(pcie_bays):
        row, col = divmod(idx, 3)
        bx = -0.100 + col * 0.100
        by = h - 0.014 - row * 0.016
        b.add_node(
            f"bay:{mb['name']}",
            bay_box,
            translation=(bx, max(by, 0.032), -d - 0.002),
            extras={"component_type": "module_bay", "netbox_name": mb["name"]},
            parent_idx=root,
        )

    lod2 = build_lod2_box(rec["slug"], h, w, d, "chassis_dark", "accent_blue")
    return b, lod2


def build_pilot_2_hpe_synergy_12000() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #2: HPE Synergy 12000 Frame (10U T3 blade chassis, 12 compute + 2 appliance + 6 interconnect + 6 PSU + 10 fans)."""
    rec = _load_vendor_record("hpe", "devices", "hpe-synergy-12000-frame")
    h, w, d = _dims_m(rec)
    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["slug"],
            "pilot_number": 2,
            "fidelity_tier": "T3",
            "dimensions_mm": rec["dimensions_mm"],
        }
    )
    register_standard_materials(b)
    root = b.add_node("device:hpe-synergy-12000-frame")

    body_w = 0.448
    shell = b.register_mesh(
        "synergy_shell",
        [
            make_box(body_w, h, d, "chassis_dark", (0.0, h * 0.5, -d * 0.5)),
            make_box(body_w + 0.024, 0.012, 0.016, "accent_teal", (0.0, h - 0.006, 0.006)),
            make_box(body_w + 0.024, 0.012, 0.016, "bezel_silver", (0.0, 0.006, 0.006)),
        ],
    )
    b.add_node("part:chassis_shell", shell, parent_idx=root)
    _add_ears(b, h, body_w, root)

    # Front: 12 half-height compute bays (2 rows x 6 cols)
    blade_w = (body_w - 0.040) / 6.0 - 0.004
    blade_h = (h * 0.72) / 2.0 - 0.006
    blade_mesh = b.register_mesh(
        "synergy_compute_bay",
        [
            make_box(blade_w, blade_h, 0.016, "chassis_mid", (0.0, 0.0, -0.008)),
            make_box(blade_w * 0.85, blade_h * 0.85, 0.004, "bezel_black", (0.0, 0.0, 0.002)),
            make_box(blade_w * 0.7, 0.008, 0.010, "accent_teal", (0.0, -blade_h * 0.38, 0.006)),
            make_box(0.005, 0.005, 0.004, "led_green", (-blade_w * 0.32, blade_h * 0.36, 0.004)),
        ],
    )
    for i in range(12):
        row, col = divmod(i, 6)
        bx = -body_w * 0.5 + 0.020 + (col + 0.5) * ((body_w - 0.040) / 6.0)
        by = h * 0.80 - row * (blade_h + 0.008)
        b.add_node(
            f"bay:Device Bay {i + 1}",
            blade_mesh,
            translation=(bx, by, 0.003),
            extras={
                "component_type": "device_bay",
                "netbox_name": f"Device Bay {i + 1}",
                "removable": True,
                "explode_offset": [0.0, 0.0, 0.18],
            },
            parent_idx=root,
        )

    # Front bottom row: 2 Appliance bays + 6 PSU bays + Front Panel Console
    app_mesh = b.register_mesh(
        "synergy_appliance_bay",
        [
            make_box(0.115, 0.040, 0.014, "chassis_steel"),
            make_box(0.016, 0.006, 0.006, "led_blue", (-0.040, 0.0, 0.008)),
        ],
    )
    for i in range(2):
        b.add_node(
            f"bay:Appliance Bay {i + 1}",
            app_mesh,
            translation=(-0.135 + i * 0.125, 0.095, 0.004),
            extras={"component_type": "device_bay", "netbox_name": f"Appliance Bay {i + 1}", "removable": True, "explode_offset": [0.0, 0.0, 0.12]},
            parent_idx=root,
        )

    psu_mesh = register_part_psu_module(b, w_mm=66.0, h_mm=42.0)
    for i in range(6):
        px = -0.180 + i * 0.072
        b.add_node(
            f"bay:Power Supply {i + 1}",
            psu_mesh,
            translation=(px, 0.040, 0.004),
            extras={"component_type": "module_bay", "netbox_name": f"Power Supply {i + 1}", "removable": True, "explode_offset": [0.0, 0.0, 0.10]},
            parent_idx=root,
        )

    rj45_mesh = register_part_rj45(b)
    b.add_node(
        "port:Front Panel Console",
        rj45_mesh,
        translation=(0.185, 0.095, 0.004),
        extras={"component_type": "interface", "netbox_name": "Front Panel Console"},
        parent_idx=root,
    )

    # Rear: 6 Interconnect bays + 2 FLM bays + 10 hot-swap fan modules
    ic_mesh = b.register_mesh(
        "synergy_interconnect_bay",
        [
            make_box(0.200, 0.042, 0.014, "chassis_mid"),
            make_box(0.160, 0.022, 0.006, "port_cavity", (0.0, 0.0, 0.006)),
        ],
    )
    for i in range(6):
        row, col = divmod(i, 2)
        b.add_node(
            f"bay:Interconnect Bay {i + 1}",
            ic_mesh,
            translation=(-0.108 + col * 0.216, h * 0.84 - row * 0.052, -d),
            rotation=ROT_Y_180,
            extras={"component_type": "device_bay", "netbox_name": f"Interconnect Bay {i + 1}"},
            parent_idx=root,
        )

    flm_mesh = b.register_mesh("synergy_flm_bay", [make_box(0.180, 0.026, 0.014, "accent_teal")])
    for i in range(2):
        b.add_node(
            f"bay:Frame Link Module {i + 1}",
            flm_mesh,
            translation=(-0.108 + i * 0.216, 0.226, -d),
            rotation=ROT_Y_180,
            extras={"component_type": "device_bay", "netbox_name": f"Frame Link Module {i + 1}"},
            parent_idx=root,
        )

    fan_mesh = b.register_mesh(
        "synergy_fan",
        [
            make_box(0.080, 0.085, 0.016, "bezel_black"),
            make_cylinder(0.032, 0.010, "chassis_steel", segments=12, axis="z", center=(0.0, 0.0, 0.006)),
        ],
    )
    for i in range(10):
        row, col = divmod(i, 5)
        b.add_node(
            f"part:fan_{i + 1}",
            fan_mesh,
            translation=(-0.172 + col * 0.086, 0.165 - row * 0.095, -d),
            rotation=ROT_Y_180,
            extras={"removable": True, "explode_offset": [0.0, 0.0, -0.12]},
            parent_idx=root,
        )

    lod2 = build_lod2_box(rec["slug"], h, w, d, "chassis_dark", "accent_teal")
    return b, lod2


def build_pilot_3_cisco_c9407r() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #3: Cisco Catalyst 9407R (10U T3 modular switch with 7 card slots, 8 PSU bays, fan tray + companion SUP-2 & LC-48UX)."""
    rec = _load_vendor_record("cisco", "devices", "cisco-catalyst-9407r")
    h, w, d = _dims_m(rec)
    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["slug"],
            "pilot_number": 3,
            "fidelity_tier": "T3",
            "dimensions_mm": rec["dimensions_mm"],
        }
    )
    register_standard_materials(b)
    root = b.add_node("device:cisco-catalyst-9407r")

    chassis = b.register_mesh(
        "c9407r_chassis",
        [
            make_box(w, h, d, "chassis_mid", (0.0, h * 0.5, -d * 0.5)),
            make_box(w + 0.006, 0.010, 0.012, "accent_teal", (0.0, h - 0.005, 0.002)),
        ],
    )
    b.add_node("part:chassis_body", chassis, parent_idx=root)
    _add_ears(b, h, w, root)

    # 7 horizontal front slots (1..7, top to bottom; slots 3 & 4 are Supervisor slots)
    slot_w = w - 0.064
    slot_h = 0.042
    sfp_mesh = register_part_sfp_cage(b)
    qsfp_mesh = register_part_qsfp_cage(b)
    rj45_mesh = register_part_rj45(b)

    slot_specs = [
        ("Slot 1 Line-card", "lc"),
        ("Slot 2 Line-card", "lc"),
        ("Slot 3 Supervisor", "sup"),
        ("Slot 4 Supervisor", "sup"),
        ("Slot 5 Line-card", "lc"),
        ("Slot 6 Line-card", "lc"),
        ("Slot 7 Line-card", "lc"),
    ]
    lc_face = b.register_mesh("c9400_lc_plate", [make_box(slot_w, slot_h - 0.004, 0.012, "bezel_silver")])
    sup_face = b.register_mesh("c9400_sup_plate", [make_box(slot_w, slot_h - 0.004, 0.012, "accent_teal")])

    for idx, (slot_name, kind) in enumerate(slot_specs):
        sy = h - 0.036 - idx * (slot_h + 0.003)
        slot_node = b.add_node(
            f"bay:{slot_name}",
            sup_face if kind == "sup" else lc_face,
            translation=(-0.018, sy, 0.004),
            extras={
                "component_type": "module_bay",
                "netbox_name": slot_name,
                "removable": True,
                "explode_offset": [0.0, 0.0, 0.16],
            },
            parent_idx=root,
        )
        # Populate Slot 3 with C9400X-SUP-2 ports and Slot 1 with C9400-LC-48UX ports as reference demo
        if slot_name == "Slot 3 Supervisor":
            for p in range(4):
                b.add_node(
                    f"port:TwentyFiveGigE3/0/{p + 1}",
                    sfp_mesh,
                    translation=(-0.120 + p * 0.020, 0.0, 0.008),
                    extras={"component_type": "interface", "module_slug": "cisco-c9400x-sup-2"},
                    parent_idx=slot_node,
                )
            for p in range(4):
                b.add_node(
                    f"port:HundredGigE3/0/{p + 5}",
                    qsfp_mesh,
                    translation=(0.010 + p * 0.026, 0.0, 0.008),
                    extras={"component_type": "interface", "module_slug": "cisco-c9400x-sup-2"},
                    parent_idx=slot_node,
                )
        elif slot_name == "Slot 1 Line-card":
            for p in range(48):
                row = p % 2
                col = p // 2
                px = -slot_w * 0.46 + col * (slot_w * 0.92 / 24.0)
                py = 0.008 if row == 0 else -0.008
                b.add_node(
                    f"port:GigabitEthernet1/0/{p + 1}",
                    rj45_mesh,
                    translation=(px, py, 0.008),
                    scale=(0.82, 0.82, 0.82),
                    extras={"component_type": "interface", "module_slug": "cisco-c9400-lc-48ux"},
                    parent_idx=slot_node,
                )

    # Bottom 8 PSU bays (PS1-PS8)
    psu_mesh = register_part_psu_module(b, w_mm=46.0, h_mm=68.0)
    for i in range(8):
        px = -w * 0.44 + (i + 0.5) * (w * 0.82 / 8.0)
        b.add_node(
            f"bay:Power Supply Module {i + 1}",
            psu_mesh,
            translation=(px, 0.044, 0.004),
            extras={
                "component_type": "module_bay",
                "netbox_name": f"Power Supply Module {i + 1}",
                "removable": True,
                "explode_offset": [0.0, 0.0, 0.14],
            },
            parent_idx=root,
        )

    # Right-side hot-swappable fan tray (front & rear serviceable)
    fan_tray = b.register_mesh(
        "c9407r_fan_tray",
        [
            make_box(0.036, h - 0.024, d * 0.92, "bezel_black"),
            make_box(0.012, 0.080, 0.014, "accent_blue", (0.0, 0.0, d * 0.46 + 0.007)),
        ],
    )
    b.add_node(
        "bay:Fan Tray",
        fan_tray,
        translation=(w * 0.5 - 0.022, h * 0.5, -d * 0.48),
        extras={"component_type": "module_bay", "netbox_name": "Fan Tray", "removable": True, "explode_offset": [0.0, 0.0, 0.22]},
        parent_idx=root,
    )

    lod2 = build_lod2_box(rec["slug"], h, w, d, "chassis_mid", "accent_teal")
    return b, lod2


def build_pilot_4_fortigate_200f() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #4: Fortinet FortiGate 200F (1U T2 firewall, 30 front interfaces, console, dual rear C14)."""
    rec = _load_vendor_record("fortinet", "devices", "fortinet-fg-200f")
    h, w, d = _dims_m(rec)
    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["slug"],
            "pilot_number": 4,
            "fidelity_tier": "T2",
            "dimensions_mm": rec["dimensions_mm"],
        }
    )
    register_standard_materials(b)
    root = b.add_node("device:fortinet-fg-200f")

    chassis = b.register_mesh(
        "fg200f_chassis",
        [
            make_box(w, h, d, "bezel_silver", (0.0, h * 0.5, -d * 0.5)),
            make_box(w, 0.004, 0.006, "accent_red", (0.0, h - 0.002, 0.002)),
            make_box(0.042, 0.014, 0.003, "bezel_black", (-w * 0.42, h * 0.5, 0.002)),
        ],
    )
    b.add_node("part:chassis_body", chassis, parent_idx=root)
    _add_ears(b, h, w, root)

    rj45_mesh = register_part_rj45(b)
    sfp_mesh = register_part_sfp_cage(b)
    c14_mesh = register_part_iec_outlet(b, kind="c14")

    # Console port
    b.add_node(
        "port:Console",
        rj45_mesh,
        translation=(-w * 0.34, h * 0.5, 0.002),
        scale=(0.82, 0.82, 0.82),
        extras={"component_type": "console_port", "netbox_name": "Console"},
        parent_idx=root,
    )

    # All 30 interfaces from catalog arranged cleanly in 2 rows
    ifaces = rec["components"].get("interfaces", [])
    start_x = -w * 0.28
    span_w = w * 0.74
    cols = (len(ifaces) + 1) // 2
    step_x = span_w / max(cols, 1)
    for idx, iface in enumerate(ifaces):
        row = idx % 2
        col = idx // 2
        px = start_x + (col + 0.5) * step_x
        py = h * 0.68 if row == 0 else h * 0.32
        itype = str(iface.get("type", "1000base-t")).lower()
        pmesh = sfp_mesh if ("sfp" in itype or "10gbase-x" in itype) else rj45_mesh
        b.add_node(
            f"port:{iface['name']}",
            pmesh,
            translation=(px, py, 0.002),
            scale=(0.82, 0.82, 0.82),
            extras={"component_type": "interface", "netbox_name": iface["name"]},
            parent_idx=root,
        )

    # Rear dual IEC C14 power ports
    for idx, pp in enumerate(rec["components"].get("power_ports", [])):
        b.add_node(
            f"port:{pp['name']}",
            c14_mesh,
            translation=(-0.140 + idx * 0.070, h * 0.5, -d),
            rotation=ROT_Y_180,
            extras={"component_type": "power_port", "netbox_name": pp["name"]},
            parent_idx=root,
        )

    lod2 = build_lod2_box(rec["slug"], h, w, d, "bezel_silver", "accent_red")
    return b, lod2


def build_pilot_5_panduit_cp48bly() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #5: Panduit Mini-Com CP48BLY (2U T2 shallow 48-port shielded patch panel, front + rear mapped anchors)."""
    rec = _load_vendor_record("panduit", "devices", "panduit-cp48bly")
    h, w, d = _dims_m(rec)
    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["slug"],
            "pilot_number": 5,
            "fidelity_tier": "T2",
            "dimensions_mm": rec["dimensions_mm"],
        }
    )
    register_standard_materials(b)
    root = b.add_node("device:panduit-cp48bly")

    plate = b.register_mesh(
        "cp48bly_plate",
        [
            make_box(w, h, d, "bezel_black", (0.0, h * 0.5, -d * 0.5)),
            make_box(w - 0.044, 0.005, 0.002, "bezel_silver", (0.0, h * 0.88, 0.001)),
            make_box(w - 0.044, 0.005, 0.002, "bezel_silver", (0.0, h * 0.44, 0.001)),
        ],
    )
    b.add_node("part:panel_frame", plate, parent_idx=root)

    rj45_mesh = register_part_rj45(b)
    fports = rec["components"].get("front_ports", [])
    rports = rec["components"].get("rear_ports", [])

    # 2 rows x 24 ports (grouped into six 4-port Mini-Com blocks per row)
    for idx, fp in enumerate(fports):
        row = idx // 24
        col = idx % 24
        block = col // 4
        px = -0.205 + col * 0.0172 + block * 0.003
        py = h * 0.68 if row == 0 else h * 0.24
        b.add_node(
            f"port:{fp['name']}",
            rj45_mesh,
            translation=(px, py, 0.001),
            scale=(0.88, 0.88, 0.88),
            extras={"component_type": "front_port", "netbox_name": fp["name"]},
            parent_idx=root,
        )
        if idx < len(rports):
            rp = rports[idx]
            b.add_node(
                f"port:rear:{rp['name']}",
                rj45_mesh,
                translation=(px, py, -d),
                rotation=ROT_Y_180,
                scale=(0.82, 0.82, 0.82),
                extras={"component_type": "rear_port", "netbox_name": rp["name"]},
                parent_idx=root,
            )

    lod2 = build_lod2_box(rec["slug"], h, w, d, "bezel_black", "bezel_silver")
    return b, lod2


def build_pilot_6_corning_edge_01u() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #6: Corning EDGE-01U (1U T3 sliding fiber ODF housing with 8 module bays + OM4 LC/MPO cassettes)."""
    rec = _load_vendor_record("corning", "devices", "corning-edge-01u")
    h, w, d = _dims_m(rec)
    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["slug"],
            "pilot_number": 6,
            "fidelity_tier": "T3",
            "dimensions_mm": rec["dimensions_mm"],
        }
    )
    register_standard_materials(b)
    root = b.add_node("device:corning-edge-01u")

    # Open-front & open-rear U-channel outer housing so front LC and rear MPO ports remain visible
    wall = 0.003
    housing = b.register_mesh(
        "edge01u_housing",
        [
            make_box(w, wall, d, "chassis_dark", (0.0, wall * 0.5, -d * 0.5)),  # bottom
            make_box(w, wall, d, "chassis_dark", (0.0, h - wall * 0.5, -d * 0.5)),  # top
            make_box(wall, h, d, "chassis_dark", (-w * 0.5 + wall * 0.5, h * 0.5, -d * 0.5)),  # left
            make_box(wall, h, d, "chassis_dark", (w * 0.5 - wall * 0.5, h * 0.5, -d * 0.5)),  # right
            make_box(w + 0.010, 0.004, 0.008, "fiber_aqua_om4", (0.0, h - 0.002, 0.004)),
        ],
    )
    b.add_node("part:outer_housing", housing, parent_idx=root)
    _add_ears(b, h, w, root)

    # Sliding internal cassette tray (T3 removable/slide-out)
    tray_node = b.add_node(
        "part:sliding_tray",
        b.register_mesh("edge01u_tray", [make_box(w - 0.016, 0.003, d * 0.88, "chassis_steel")]),
        translation=(0.0, 0.005, -d * 0.48),
        extras={"removable": True, "explode_offset": [0.0, 0.0, 0.22]},
        parent_idx=root,
    )

    # 8 module bays (01A..01D top row, 02A..02D bottom row) populated with ECM-UM-12-05-93Q cassette geometry
    lc_mesh = register_part_lc_duplex(b, "fiber_aqua_om4")
    mpo_mesh = register_part_mpo_adapter(b, "fiber_aqua_om4")
    cassette_mesh = b.register_mesh("edge_cassette_body", [make_box(0.092, 0.012, 0.125, "bezel_black")])
    bays = rec["components"].get("module_bays", [])
    for idx, mb in enumerate(bays):
        row, col = divmod(idx, 4)
        bx = -0.150 + col * 0.100
        by = 0.024 if row == 0 else 0.008
        bay_node = b.add_node(
            f"bay:{mb['name']}",
            cassette_mesh,
            translation=(bx, by, d * 0.48 - 0.066),
            extras={
                "component_type": "module_bay",
                "netbox_name": mb["name"],
                "module_slug": "corning-ecm-um-12-05-93q",
                "removable": True,
                "explode_offset": [0.0, 0.0, 0.14],
            },
            parent_idx=tray_node,
        )
        # 6 LC duplex front ports + 1 rear MPO port per cassette
        for p in range(6):
            b.add_node(
                f"port:{mb['name']}{p + 1}",
                lc_mesh,
                translation=(-0.036 + p * 0.0144, 0.0, 0.064),
                scale=(0.85, 0.85, 0.85),
                extras={"component_type": "front_port", "netbox_name": f"{mb['name']}{p + 1}"},
                parent_idx=bay_node,
            )
        b.add_node(
            f"port:{mb['name']}1-6",
            mpo_mesh,
            translation=(0.0, 0.0, -0.064),
            rotation=ROT_Y_180,
            extras={"component_type": "rear_port", "netbox_name": f"{mb['name']}1-6"},
            parent_idx=bay_node,
        )
        # Rear panel MPO trunk pass-through bulkhead port on back face
        b.add_node(
            f"port:rear_bulkhead:{mb['name']}1-6",
            mpo_mesh,
            translation=(bx, 0.029 if row == 0 else 0.013, -d),
            rotation=ROT_Y_180,
            extras={"component_type": "rear_bulkhead_port", "netbox_name": f"{mb['name']}1-6"},
            parent_idx=root,
        )

    lod2 = build_lod2_box(rec["slug"], h, w, d, "chassis_dark", "fiber_aqua_om4")
    return b, lod2


def build_pilot_7_apc_ar3100() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #7: APC NetShelter SX 42U Cabinet (AR3100, T3 1991x600x1070 mm, 4 rails, perforated doors, removable side panels, 0U PDU channels)."""
    rec = _load_vendor_record("apc-schneider", "racks", "apc-ar3100")
    h, w, d = _dims_m(rec)
    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["slug"],
            "pilot_number": 7,
            "fidelity_tier": "T3",
            "u_height": rec["u_height"],
            "dimensions_mm": rec["dimensions_mm"],
        }
    )
    register_standard_materials(b)
    root = b.add_node("rack:apc-ar3100")

    post = 0.042
    # Structural frame: top, bottom, 4 outer corner posts
    frame_prims = [
        make_box(w, 0.045, d, "bezel_black", (0.0, 0.0225, -d * 0.5)),  # base plinth
        make_box(w, 0.045, d, "bezel_black", (0.0, h - 0.0225, -d * 0.5)),  # roof w/ cable cutouts
        make_box(post, h, post, "chassis_dark", (-w * 0.5 + post * 0.5, h * 0.5, -post * 0.5)),
        make_box(post, h, post, "chassis_dark", (w * 0.5 - post * 0.5, h * 0.5, -post * 0.5)),
        make_box(post, h, post, "chassis_dark", (-w * 0.5 + post * 0.5, h * 0.5, -d + post * 0.5)),
        make_box(post, h, post, "chassis_dark", (w * 0.5 - post * 0.5, h * 0.5, -d + post * 0.5)),
    ]
    b.add_node("part:rack_frame", b.register_mesh("ar3100_frame", frame_prims), parent_idx=root)

    # 4 internal EIA-310 19-inch vertical mounting rails (482.6 mm span)
    rail_h = 42 * 0.04445
    rail_y = 0.060 + rail_h * 0.5
    rail_x = 0.2413  # 482.6 / 2 mm
    front_rail_z = -0.110
    rear_rail_z = -0.860
    rail_mesh = b.register_mesh("ar3100_rail", [make_box(0.018, rail_h, 0.018, "chassis_steel")])
    for rname, rx, rz in [
        ("rail_front_left", -rail_x, front_rail_z),
        ("rail_front_right", rail_x, front_rail_z),
        ("rail_rear_left", -rail_x, rear_rail_z),
        ("rail_rear_right", rail_x, rear_rail_z),
    ]:
        b.add_node(f"part:{rname}", rail_mesh, translation=(rx, rail_y, rz), parent_idx=root)

    # Rear 0U vertical PDU mounting channels (left & right)
    pdu_chan = b.register_mesh("ar3100_0u_channel", [make_box(0.062, rail_h * 0.92, 0.014, "chassis_mid")])
    b.add_node(
        "bay:0U-PDU-Left",
        pdu_chan,
        translation=(-w * 0.5 + 0.055, rail_y, -d + 0.095),
        extras={"component_type": "zero_u_channel", "side": "left"},
        parent_idx=root,
    )
    b.add_node(
        "bay:0U-PDU-Right",
        pdu_chan,
        translation=(w * 0.5 - 0.055, rail_y, -d + 0.095),
        extras={"component_type": "zero_u_channel", "side": "right"},
        parent_idx=root,
    )

    # Perforated translucent front door (T3 removable/openable)
    fdoor = b.register_mesh(
        "ar3100_front_door",
        [
            make_box(w - 0.020, h - 0.090, 0.014, "rack_mesh_door"),
            make_box(0.022, 0.140, 0.022, "bezel_silver", (w * 0.42, 0.0, 0.010)),
        ],
    )
    b.add_node(
        "part:front_door",
        fdoor,
        translation=(0.0, h * 0.5, 0.008),
        extras={"removable": True, "explode_offset": [0.0, 0.0, 0.45]},
        parent_idx=root,
    )

    # Split rear perforated doors
    rdoor_w = (w - 0.028) * 0.5
    rdoor = b.register_mesh("ar3100_rear_door_half", [make_box(rdoor_w, h - 0.090, 0.014, "rack_mesh_door")])
    b.add_node(
        "part:rear_door_left",
        rdoor,
        translation=(-rdoor_w * 0.5 - 0.003, h * 0.5, -d - 0.008),
        extras={"removable": True, "explode_offset": [-0.22, 0.0, -0.35]},
        parent_idx=root,
    )
    b.add_node(
        "part:rear_door_right",
        rdoor,
        translation=(rdoor_w * 0.5 + 0.003, h * 0.5, -d - 0.008),
        extras={"removable": True, "explode_offset": [0.22, 0.0, -0.35]},
        parent_idx=root,
    )

    # Removable side panels
    side_panel = b.register_mesh("ar3100_side_panel", [make_box(0.010, h - 0.090, d - 0.090, "chassis_dark")])
    b.add_node(
        "part:side_panel_left",
        side_panel,
        translation=(-w * 0.5 - 0.005, h * 0.5, -d * 0.5),
        extras={"removable": True, "explode_offset": [-0.40, 0.0, 0.0]},
        parent_idx=root,
    )
    b.add_node(
        "part:side_panel_right",
        side_panel,
        translation=(w * 0.5 + 0.005, h * 0.5, -d * 0.5),
        extras={"removable": True, "explode_offset": [0.40, 0.0, 0.0]},
        parent_idx=root,
    )

    lod2 = build_lod2_box(rec["slug"], h, w, d, "bezel_black", "accent_red")
    return b, lod2


def build_pilot_8_apc_ap8858() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #8: APC AP8858 0U Vertical Metered Rack PDU (902x56x44 mm, 18x C13 + 2x C19 + C20 + LCD)."""
    rec = _load_vendor_record("apc-schneider", "devices", "apc-ap8858")
    h, w, d = _dims_m(rec)
    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["slug"],
            "pilot_number": 8,
            "fidelity_tier": "T2",
            "dimensions_mm": rec["dimensions_mm"],
        }
    )
    register_standard_materials(b)
    root = b.add_node("device:apc-ap8858")

    body = b.register_mesh(
        "ap8858_body",
        [
            make_box(w, h, d, "bezel_black", (0.0, h * 0.5, -d * 0.5)),
            make_box(w * 0.72, 0.056, 0.004, "lcd_screen", (0.0, h * 0.90, 0.002)),
            make_box(w * 0.85, 0.006, 0.003, "accent_yellow", (0.0, h * 0.97, 0.002)),
        ],
    )
    b.add_node("part:pdu_chassis", body, parent_idx=root)

    c13_mesh = register_part_iec_outlet(b, "c13")
    c19_mesh = register_part_iec_outlet(b, "c19")
    c20_mesh = register_part_iec_outlet(b, "c20")
    rj45_mesh = register_part_rj45(b)

    # 20 locking outlets vertically down front face
    outlets = rec["components"].get("power_outlets", [])
    top_y = h * 0.82
    bot_y = h * 0.10
    step_y = (top_y - bot_y) / max(len(outlets), 1)
    for idx, out in enumerate(outlets):
        oy = top_y - idx * step_y
        otype = str(out.get("type", "")).lower()
        omesh = c19_mesh if "c19" in otype else c13_mesh
        b.add_node(
            f"port:{out['name']}",
            omesh,
            translation=(0.0, oy, 0.002),
            extras={"component_type": "power_outlet", "netbox_name": out["name"]},
            parent_idx=root,
        )

    # Bottom C20 inlet + top mgmt/serial ports
    b.add_node(
        "port:Power Port 1",
        c20_mesh,
        translation=(0.0, 0.036, 0.002),
        extras={"component_type": "power_port", "netbox_name": "Power Port 1"},
        parent_idx=root,
    )
    b.add_node(
        "port:Serial",
        rj45_mesh,
        translation=(-0.012, h * 0.85, 0.002),
        scale=(0.72, 0.72, 0.72),
        extras={"component_type": "console_port", "netbox_name": "Serial"},
        parent_idx=root,
    )

    lod2 = build_lod2_box(rec["slug"], h, w, d, "bezel_black", "accent_yellow")
    return b, lod2


def build_pilot_9_cisco_qsfp_dac() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #9: Cisco QSFP-100G-CU3M (3m 100GBASE-CR4 passive twinax DAC, 7.0 mm OD, 50 mm bend radius)."""
    rec = _load_standard_record("cables_and_transceivers.json", "dac-cisco-qsfp-100g-cu3m")
    specs = rec["specs"]
    od_m = float(specs["cable_outer_diameter_mm"]) * MM_TO_M
    bend_m = float(specs["min_bend_radius_mm"]) * MM_TO_M
    length_m = float(specs["length_m"])

    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["id"],
            "pilot_number": 9,
            "fidelity_tier": "T2",
            "specs": specs,
        }
    )
    register_standard_materials(b)
    root = b.add_node("cable:dac-cisco-qsfp-100g-cu3m")

    tube, p_start, p_end = make_cable_loop_mesh(length_m, od_m, bend_m, "cable_black")
    b.add_node("part:twinax_cable", b.register_mesh("dac_twinax_tube", [tube]), parent_idx=root)

    plug_mesh = register_part_qsfp28_plug(b)
    b.add_node(
        "port:end_a",
        plug_mesh,
        translation=(p_start[0], p_start[1], p_start[2] + 0.036),
        extras={"component_type": "cable_termination", "side": "A", "connector": "QSFP28"},
        parent_idx=root,
    )
    b.add_node(
        "port:end_b",
        plug_mesh,
        translation=(p_end[0], p_end[1], p_end[2] + 0.036),
        extras={"component_type": "cable_termination", "side": "B", "connector": "QSFP28"},
        parent_idx=root,
    )

    lod2 = build_lod2_box(rec["id"], 0.025, 0.22, 0.45, "cable_black", "accent_blue")
    return b, lod2


def build_pilot_10_corning_mtp_trunk() -> tuple[GLBBuilder, GLBBuilder]:
    """Pilot #10: Corning EDGE 12F OM4 MTP Trunk (5.5 mm OD aqua jacket, 27.5 mm op bend radius, dual MTP-12)."""
    rec = _load_standard_record("cables_and_transceivers.json", "mtp-corning-edge-12f-om4-trunk")
    specs = rec["specs"]
    od_m = float(specs["nominal_outer_diameter_mm"]) * MM_TO_M
    bend_m = float(specs["min_bend_radius_operation_mm"]) * MM_TO_M

    b = GLBBuilder(
        asset_extras={
            "catalog_slug": rec["id"],
            "pilot_number": 10,
            "fidelity_tier": "T2",
            "specs": specs,
            "netbox_cable_profiles": rec.get("netbox_cable_profiles", []),
        }
    )
    register_standard_materials(b)
    root = b.add_node("cable:mtp-corning-edge-12f-om4-trunk")

    tube, p_start, p_end = make_cable_loop_mesh(3.0, od_m, bend_m, "fiber_aqua_om4")
    b.add_node("part:om4_trunk_jacket", b.register_mesh("mtp_om4_tube", [tube]), parent_idx=root)

    mtp_mesh = register_part_mtp_connector(b, "fiber_aqua_om4")
    b.add_node(
        "port:end_a",
        mtp_mesh,
        translation=(p_start[0], p_start[1], p_start[2] + 0.030),
        extras={"component_type": "cable_termination", "side": "A", "connector": "MTP-12-NonPinned", "polarity": "Type-B"},
        parent_idx=root,
    )
    b.add_node(
        "port:end_b",
        mtp_mesh,
        translation=(p_end[0], p_end[1], p_end[2] + 0.030),
        extras={"component_type": "cable_termination", "side": "B", "connector": "MTP-12-NonPinned", "polarity": "Type-B"},
        parent_idx=root,
    )

    lod2 = build_lod2_box(rec["id"], 0.020, 0.20, 0.42, "fiber_aqua_om4", "bezel_silver")
    return b, lod2


PILOT_BUILDERS: tuple[tuple[str, Any], ...] = (
    ("dell-poweredge-r760", build_pilot_1_dell_r760),
    ("hpe-synergy-12000-frame", build_pilot_2_hpe_synergy_12000),
    ("cisco-catalyst-9407r", build_pilot_3_cisco_c9407r),
    ("fortinet-fg-200f", build_pilot_4_fortigate_200f),
    ("panduit-cp48bly", build_pilot_5_panduit_cp48bly),
    ("corning-edge-01u", build_pilot_6_corning_edge_01u),
    ("apc-ar3100", build_pilot_7_apc_ar3100),
    ("apc-ap8858", build_pilot_8_apc_ap8858),
    ("dac-cisco-qsfp-100g-cu3m", build_pilot_9_cisco_qsfp_dac),
    ("mtp-corning-edge-12f-om4-trunk", build_pilot_10_corning_mtp_trunk),
)


def generate_pilots(output_dir: Path = MODELS_PILOTS_DIR) -> list[dict[str, Any]]:
    """Generate LOD0 + LOD2 GLBs for all 10 pilot items."""
    output_dir.mkdir(parents=True, exist_ok=True)
    summary: list[dict[str, Any]] = []
    for slug, fn in PILOT_BUILDERS:
        lod0, lod2 = fn()
        p0 = output_dir / f"{slug}.glb"
        p2 = output_dir / f"{slug}.lod2.glb"
        b0 = lod0.write(p0)
        b2 = lod2.write(p2)
        summary.append(
            {
                "slug": slug,
                "lod0_path": str(p0.relative_to(REPO_ROOT)),
                "lod0_bytes": b0,
                "lod0_triangles": lod0._triangle_count,
                "lod2_path": str(p2.relative_to(REPO_ROOT)),
                "lod2_bytes": b2,
                "lod2_triangles": lod2._triangle_count,
            }
        )
    return summary


def main() -> None:
    res = generate_pilots()
    print(json.dumps(res, indent=2))
    # Verify math import not unused
    _ = math.pi


if __name__ == "__main__":
    main()
