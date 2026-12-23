"""Deterministic generator for original CC0-1.0 procedural front/rear SVG faceplates.

Generates clean, schematic front and rear vector faceplates strictly from verified catalog
metadata (dimensions, U-height, interfaces, front/rear ports, power ports/outlets, module bays,
and device bays). Zero vendor logos or copyrighted photographs are used.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
VENDORS_DIR = REPO_ROOT / "catalog" / "vendors"
STANDARDS_DIR = REPO_ROOT / "catalog" / "standards"
ASSETS_FACEPLATES_DIR = REPO_ROOT / "catalog" / "assets" / "faceplates"

# Standard EIA-310-D 1U = 44.45 mm, 19" rail width = 482.6 mm; render at 2 px/mm for crisp detail.
PX_PER_MM = 2.0
UNIT_HEIGHT_MM = 44.45
STD_19_WIDTH_MM = 482.6

CATEGORY_PALETTE: dict[str, tuple[str, str]] = {
    "server": ("#2b3038", "#3b82f6"),
    "blade_chassis": ("#242a33", "#0ea5e9"),
    "blade_server": ("#2c333d", "#38bdf8"),
    "storage": ("#272d36", "#f59e0b"),
    "switch": ("#1f2937", "#10b981"),
    "modular_switch": ("#1e293b", "#14b8a6"),
    "router": ("#1e2430", "#6366f1"),
    "firewall": ("#2e2226", "#ef4444"),
    "adc_load_balancer": ("#2a2433", "#a855f7"),
    "patch_panel": ("#1c2026", "#94a3b8"),
    "odf_fiber_enclosure": ("#1d262b", "#22d3ee"),
    "pdu": ("#202226", "#eab308"),
    "ups": ("#262422", "#f97316"),
    "rack": ("#181b20", "#64748b"),
}


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _port_color(port_type: str) -> str:
    t = port_type.lower()
    if "sfp" in t or "qsfp" in t or "osfp" in t or "xfp" in t or "cfp" in t:
        return "#38bdf8"
    if "lc" in t or "sc" in t or "mpo" in t or "mtp" in t:
        return "#22d3ee"
    if "c13" in t or "c14" in t or "c19" in t or "c20" in t or "nema" in t:
        return "#facc15"
    if "console" in t or "de-9" in t or "rj-12" in t:
        return "#34d399"
    return "#cbd5e1"


def _compute_canvas_mm(rec: dict[str, Any], is_rack: bool = False) -> tuple[float, float]:
    """Return (width_mm, height_mm) for faceplate canvas."""
    dims = rec.get("dimensions_mm", {})
    w = dims.get("width_mm")
    h = dims.get("height_mm")
    if isinstance(w, (int, float)) and isinstance(h, (int, float)) and w > 0 and h > 0:
        return float(w), float(h)
    u = float(rec.get("u_height", 1.0) or 1.0)
    if is_rack:
        return 600.0, max(u * UNIT_HEIGHT_MM + 120.0, 400.0)
    return STD_19_WIDTH_MM, max(u * UNIT_HEIGHT_MM, 44.45)


def render_device_faceplate_svg(rec: dict[str, Any], side: str) -> str:
    """Render an original deterministic SVG faceplate for a hardware device (front or rear)."""
    width_mm, height_mm = _compute_canvas_mm(rec, is_rack=False)
    is_vertical_0u = rec.get("u_height", 1) == 0 and height_mm > width_mm * 2

    # Keep SVG viewBox proportional while clamping extreme aspect ratios cleanly
    scale = 0.6 if is_vertical_0u else PX_PER_MM
    vw = max(round(width_mm * scale), 64)
    vh = max(round(height_mm * scale), 64)

    cat = str(rec.get("category", "server"))
    bg, accent = CATEGORY_PALETTE.get(cat, ("#262b33", "#60a5fa"))
    title = f"{rec['manufacturer']} {rec['model']}"
    u_label = f"{rec['u_height']:g}U" if rec.get("u_height", 0) else "0U"
    tier = rec.get("fidelity_tier", "T0")
    comps = rec.get("components", {})

    elements: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}">',
        f"  <title>{_esc(title)} ({side}) — 3DNetbox Procedural CC0-1.0</title>",
        f'  <rect x="0" y="0" width="{vw}" height="{vh}" rx="4" fill="{bg}" stroke="#475569" stroke-width="2"/>',
        f'  <rect x="0" y="0" width="{vw}" height="6" fill="{accent}"/>',
    ]

    if is_vertical_0u:
        # Vertical 0U PDU faceplate layout
        outlets = comps.get("power_outlets", []) if side == "front" else comps.get("power_ports", [])
        n = max(len(outlets), 1)
        pad_y = 32
        avail_h = max(vh - pad_y * 2, 20)
        step = avail_h / n
        box_h = max(min(step * 0.68, 18.0), 4.0)
        for i, item in enumerate(outlets):
            cy = pad_y + i * step
            ptype = str(item.get("type", "c13"))
            col = _port_color(ptype)
            elements.append(
                f'  <rect x="{int(vw * 0.2)}" y="{cy:.1f}" width="{int(vw * 0.6)}" height="{box_h:.1f}" '
                f'rx="2" fill="#0f172a" stroke="{col}" stroke-width="1.2"/>'
            )
        elements.append(
            f'  <text x="{vw / 2:.1f}" y="20" text-anchor="middle" fill="#e2e8f0" '
            f'font-family="monospace" font-size="9">{_esc(rec["model"][:12])}</text>'
        )
    else:
        # Standard rack-mount horizontal chassis with mounting ears
        ear_w = max(int(vw * 0.032), 14)
        elements.append(
            f'  <rect x="2" y="6" width="{ear_w}" height="{vh - 10}" fill="#334155" stroke="#64748b" stroke-width="1"/>'
        )
        elements.append(
            f'  <rect x="{vw - ear_w - 2}" y="6" width="{ear_w}" height="{vh - 10}" fill="#334155" stroke="#64748b" stroke-width="1"/>'
        )
        # Mounting screw holes on ears
        for hy in (vh * 0.25, vh * 0.75):
            elements.append(f'  <circle cx="{ear_w / 2 + 2:.1f}" cy="{hy:.1f}" r="3.2" fill="#0f172a"/>')
            elements.append(f'  <circle cx="{vw - ear_w / 2 - 2:.1f}" cy="{hy:.1f}" r="3.2" fill="#0f172a"/>')

        inner_x = ear_w + 14
        inner_w = vw - (ear_w + 14) * 2
        header_h = 24
        # Header label bar
        elements.append(
            f'  <text x="{inner_x}" y="22" fill="#f8fafc" font-family="monospace" font-size="13" font-weight="bold">'
            f"{_esc(title[:48])}</text>"
        )
        elements.append(
            f'  <text x="{vw - ear_w - 14}" y="22" text-anchor="end" fill="#94a3b8" font-family="monospace" font-size="11">'
            f"{_esc(u_label)} | {_esc(side.upper())} | {_esc(tier)}</text>"
        )

        # Select components relevant to this side
        if side == "front":
            port_list = (
                comps.get("front_ports", [])
                or comps.get("interfaces", [])
                or comps.get("console_server_ports", [])
            )
            bays = comps.get("device_bays", []) or comps.get("module_bays", [])
        else:
            port_list = (
                comps.get("rear_ports", [])
                or comps.get("power_ports", [])
                or comps.get("console_ports", [])
            )
            bays = comps.get("module_bays", [])

        body_y = header_h + 10
        body_h = max(vh - body_y - 12, 24)

        if bays and (cat in {"blade_chassis", "modular_switch", "odf_fiber_enclosure"} or not port_list):
            # Draw structured bay grid
            n_bays = len(bays)
            cols = min(n_bays, 8 if cat == "blade_chassis" else 4)
            rows = max((n_bays + cols - 1) // cols, 1)
            gap = 6
            cell_w = (inner_w - gap * (cols - 1)) / cols
            cell_h = (body_h - gap * (rows - 1)) / rows
            for idx, bay in enumerate(bays):
                r, c = divmod(idx, cols)
                bx = inner_x + c * (cell_w + gap)
                by = body_y + r * (cell_h + gap)
                bname = str(bay.get("name", f"Bay {idx + 1}"))[:16]
                elements.append(
                    f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{cell_w:.1f}" height="{cell_h:.1f}" '
                    f'rx="3" fill="#0f172a" stroke="#64748b" stroke-width="1.2"/>'
                )
                if cell_h >= 18 and cell_w >= 48:
                    elements.append(
                        f'  <text x="{bx + cell_w / 2:.1f}" y="{by + cell_h / 2 + 4:.1f}" text-anchor="middle" '
                        f'fill="#94a3b8" font-family="monospace" font-size="9">{_esc(bname)}</text>'
                    )
        elif port_list:
            # Draw port banks cleanly (up to 2 rows for 48+ ports)
            n_ports = len(port_list)
            rows = 2 if n_ports > 24 else 1
            cols = (n_ports + rows - 1) // rows
            gap_x = 4
            gap_y = 6
            pw = min((inner_w - gap_x * max(cols - 1, 0)) / max(cols, 1), 36.0)
            ph = min((body_h - gap_y * (rows - 1)) / rows, 28.0)
            for idx, port in enumerate(port_list):
                r = idx % rows if rows == 2 else 0
                c = idx // rows if rows == 2 else idx
                px = inner_x + c * (pw + gap_x)
                py = body_y + r * (ph + gap_y)
                col = _port_color(str(port.get("type", "1000base-t")))
                elements.append(
                    f'  <rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
                    f'rx="2" fill="#0f172a" stroke="{col}" stroke-width="1.3"/>'
                )
        else:
            # Ventilation / generic server bezel grille
            vent_step = 14
            for vx in range(inner_x, inner_x + inner_w - 8, vent_step):
                elements.append(
                    f'  <rect x="{vx}" y="{body_y}" width="8" height="{body_h}" rx="2" fill="#111827"/>'
                )

    elements.append("</svg>")
    return "\n".join(elements) + "\n"


def render_rack_faceplate_svg(rec: dict[str, Any], side: str) -> str:
    """Render an original deterministic SVG elevation for a rack enclosure (front or rear)."""
    width_mm, height_mm = _compute_canvas_mm(rec, is_rack=True)
    scale = 0.35
    vw = max(round(width_mm * scale), 160)
    vh = max(round(height_mm * scale), 320)
    u_height = int(rec.get("u_height", 42))
    title = f"{rec['manufacturer']} {rec['model']} ({u_height}U)"

    pad = 16
    rail_w = 12
    inner_h = vh - pad * 2 - 24
    u_px = inner_h / max(u_height, 1)

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}">',
        f"  <title>{_esc(title)} ({side}) — 3DNetbox Procedural CC0-1.0</title>",
        f'  <rect x="0" y="0" width="{vw}" height="{vh}" rx="4" fill="#181b20" stroke="#475569" stroke-width="2"/>',
        f'  <text x="{vw / 2:.1f}" y="18" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="10">{_esc(title[:28])}</text>',
        f'  <rect x="{pad}" y="26" width="{rail_w}" height="{inner_h:.1f}" fill="#334155"/>',
        f'  <rect x="{vw - pad - rail_w}" y="26" width="{rail_w}" height="{inner_h:.1f}" fill="#334155"/>',
        f'  <rect x="{pad + rail_w}" y="26" width="{vw - (pad + rail_w) * 2}" height="{inner_h:.1f}" fill="#0f172a" stroke="#334155" stroke-width="1"/>',
    ]
    for u in range(1, u_height + 1):
        uy = 26 + inner_h - u * u_px
        elements.append(
            f'  <line x1="{pad + rail_w}" y1="{uy:.1f}" x2="{vw - pad - rail_w}" y2="{uy:.1f}" '
            f'stroke="#1e293b" stroke-width="0.8"/>'
        )
    elements.append("</svg>")
    return "\n".join(elements) + "\n"


def generate_all_faceplates(
    vendors_dir: Path = VENDORS_DIR,
    output_dir: Path = ASSETS_FACEPLATES_DIR,
) -> dict[str, int]:
    """Generate original CC0-1.0 SVGs for all T1/T2/T3 devices, pilot items, and all racks."""
    output_dir.mkdir(parents=True, exist_ok=True)
    counts = {"device_svgs": 0, "rack_svgs": 0}

    for vfile in sorted(vendors_dir.glob("*.json")):
        doc = json.loads(vfile.read_text(encoding="utf-8"))
        vslug = doc["vendor_slug"]

        for dev in doc.get("devices", []):
            if dev.get("fidelity_tier") in {"T1", "T2", "T3"} or dev.get("pilot_item"):
                vdir = output_dir / vslug
                vdir.mkdir(parents=True, exist_ok=True)
                for side in ("front", "rear"):
                    out_path = vdir / f"{dev['slug']}.{side}.svg"
                    out_path.write_text(render_device_faceplate_svg(dev, side), encoding="utf-8")
                    counts["device_svgs"] += 1

        for rack in doc.get("racks", []):
            vdir = output_dir / vslug
            vdir.mkdir(parents=True, exist_ok=True)
            for side in ("front", "rear"):
                out_path = vdir / f"{rack['slug']}.{side}.svg"
                out_path.write_text(render_rack_faceplate_svg(rack, side), encoding="utf-8")
                counts["rack_svgs"] += 1

    return counts


def main() -> None:
    counts = generate_all_faceplates()
    print(json.dumps(counts, indent=2))


if __name__ == "__main__":
    main()
