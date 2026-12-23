"""Deterministic ingestion of netbox-community/devicetype-library + official enrichment overlays."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from tools.ingest.vendor_registry import VENDOR_REGISTRY, VendorSpec

REPO_ROOT = Path(__file__).resolve().parents[2]
DTL_CACHE_DEFAULT = REPO_ROOT / ".cache" / "devicetype-library"
CATALOG_VENDORS_DIR = REPO_ROOT / "catalog" / "vendors"
ENRICHMENT_DIR = REPO_ROOT / "catalog" / "enrichment"
DTL_RAW_BASE = "https://raw.githubusercontent.com/netbox-community/devicetype-library"

PILOT_DEVICE_SLUGS = {
    "dell-poweredge-r760",
    "hpe-synergy-12000-frame",
    "cisco-catalyst-9407r",
    "fortinet-fg-200f",
    "panduit-cp48bly",
    "corning-edge-01u",
    "apc-ap8858",
}
PILOT_RACK_SLUGS = {"apc-ar3100"}

WEIGHT_TO_KG = {
    "kg": 1.0,
    "g": 0.001,
    "lb": 0.45359237,
    "oz": 0.028349523125,
}
INCH_TO_MM = 25.4


def get_dtl_commit_sha(dtl_root: Path) -> str:
    """Return pinned git HEAD commit SHA of local devicetype-library cache."""
    git_bin = shutil.which("git")
    if git_bin is None:
        raise RuntimeError("git executable not found on PATH")
    if not dtl_root.is_dir():
        raise FileNotFoundError(f"devicetype-library cache directory not found: {dtl_root}")
    out = subprocess.check_output(  # noqa: S603
        [git_bin, "-C", str(dtl_root), "rev-parse", "HEAD"],
        text=True,
    )
    return out.strip()


def sha256_file(path: Path) -> str:
    """Compute SHA-256 hex digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def slugify(text: str) -> str:
    """Produce a safe lowercase hyphenated slug."""
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "unnamed"


def convert_weight_kg(weight: Any, unit: Any) -> dict[str, Any]:
    """Convert NetBox weight + weight_unit to canonical kg spec."""
    if isinstance(weight, (int, float)) and isinstance(unit, str) and unit in WEIGHT_TO_KG:
        return {
            "value_kg": round(float(weight) * WEIGHT_TO_KG[unit], 3),
            "status": "verified",
        }
    return {"value_kg": "UNVERIFIED", "status": "UNVERIFIED"}


def infer_device_category(raw: dict[str, Any], vendor_slug: str) -> str:
    """Deterministically infer hardware category from NetBox device-type fields."""
    model = str(raw.get("model", "")).lower()
    desc = str(raw.get("description", "")).lower()
    comments = str(raw.get("comments", "")).lower()
    blob = f"{model} {desc} {comments}"
    subrole = raw.get("subdevice_role")
    has_device_bays = bool(raw.get("device-bays"))
    has_module_bays = bool(raw.get("module-bays"))
    has_front_rear = bool(raw.get("front-ports")) or bool(raw.get("rear-ports"))
    has_power_outlets = bool(raw.get("power-outlets"))
    has_console_server = bool(raw.get("console-server-ports"))
    is_powered = raw.get("is_powered", True)

    if subrole == "parent" and has_device_bays:
        if any(k in blob for k in ("blade", "synergy", "mx7000", "vrtx", "fx2", "ucs", "chassis", "frame")):
            return "blade_chassis"
        if any(k in blob for k in ("edge-", "cch-", "odf", "fiber", "optic")):
            return "odf_fiber_enclosure"
    if subrole == "child" and any(
        k in blob for k in ("blade", "synergy", "bl4", "bl6", "mx7", "mx8", "m6", "fc6", "b200", "x210")
    ):
        return "blade_server"
    if any(
        k in blob
        for k in (
            "odf",
            "fiber-optic housing",
            "fiber optic panel",
            "edge-0",
            "cch-0",
            "fhd-",
            "fhu-",
            "fms-",
            "optic enclosure",
            "splice",
        )
    ):
        return "odf_fiber_enclosure"
    if any(k in blob for k in ("patch panel", "patch-panel", "keystone", "mini-com")) or (
        has_front_rear and not is_powered
    ):
        return "patch_panel"
    if any(k in blob for k in ("ats", "automatic transfer switch", "sts", "static transfer")):
        return "ats_sts"
    if any(k in blob for k in ("ups", "smart-ups", "symmetra", "9px", "9sx", "93pm", "gxt", "uninterruptible")):
        return "ups"
    if any(k in blob for k in ("pdu", "power distribution", "epdu", "rack pdu")) or (
        has_power_outlets and not raw.get("interfaces")
    ):
        return "pdu"
    if any(k in blob for k in ("crac", "crah", "cdu", "chiller", "cooling unit", "in-row", "inrow", "rdhx")):
        return "cooling_unit"
    if any(k in blob for k in ("kvm", "lcd console", "console drawer")):
        return "kvm_drawer"
    if (
        has_console_server
        or vendor_slug in {"opengear", "wti"}
        or any(k in blob for k in ("console server", "terminal server", "serial console"))
    ):
        return "console_server"
    if any(k in blob for k in ("360g2", "odf", "opticom", "fce1u", "edge-01u", "fiber enclosure")):
        return "odf_fiber_enclosure"
    if any(
        k in blob
        for k in (
            "fortigate",
            "palo alto",
            "pa-",
            "firepower",
            "fpr-",
            "asa",
            "srx",
            "check point",
            "sonicwall",
            "sophos",
            "stormshield",
            "firewall",
            "secure firewall",
        )
    ):
        return "firewall"
    if any(k in blob for k in ("big-ip", "viprion", "velos", "a10", "thunder", "netscaler", "adc")):
        return "adc_load_balancer"
    if any(
        k in blob
        for k in (
            "proliant",
            "poweredge",
            "thinksystem",
            "system x",
            "superserver",
            "dgx",
            "hgx",
            "nf5",
            "apollo",
            "integrity",
            "moonshot",
            "ucs c",
            "server",
        )
    ):
        return "server"
    if any(
        k in blob
        for k in (
            "powervault",
            "powerstore",
            "equallogic",
            "compellent",
            "unity",
            "3par",
            "primera",
            "alletra",
            "storeonce",
            "netapp",
            "flasharray",
            "flashblade",
            "oceanstor",
            "synology",
            "qnap",
            "rackstation",
            "diskstation",
            "storage",
        )
    ) or (
        re.search(r"\b(msa|fas\d|aff-?[a-z0-9]|nas|san)\b", blob) is not None
        and "switch" not in blob
        and "extreme" not in blob
    ) or ("hitachi" in blob and re.search(r"\bvsp\b", blob) is not None):
        return "storage"
    if any(k in blob for k in ("wlc", "wireless controller", "air-ct", "c9800", "mobility controller")):
        return "wireless_controller"
    if any(
        k in blob for k in ("uap", "u6-", "u7-", "access point", "aironet", "mr3", "mr4", "mr5", "fortiap", "aruba ap")
    ):
        return "wireless_ap"
    # MikroTik CRS* are Cloud Router Switches (L2/L3 switches), whereas Cisco CRS-* are Carrier Routing System routers
    if "mikrotik" in blob and re.search(r"\bcrs\d", blob) is not None:
        return "switch"
    if any(
        k in blob
        for k in (
            "asr",
            "isr",
            "ncs",
            "ccr",
            "mx2",
            "mx4",
            "mx9",
            "ptx",
            "ne40",
            "ne8000",
            "7750 sr",
            "router",
            "rb4",
            "rb5",
            "edgerouter",
            "udm",
        )
    ) or re.search(r"\b(hex|crs-\d)\b", blob) is not None:
        return "router"
    if (
        has_module_bays
        and float(raw.get("u_height", 1) or 0) >= 3
        and any(
            k in blob
            for k in (
                "catalyst",
                "nexus",
                "c94",
                "c96",
                "n9k-c95",
                "n7k",
                "7500",
                "7800",
                "ex92",
                "qfx10",
                "mds",
                "director",
                "switch",
            )
        )
    ):
        return "modular_switch"
    if any(
        k in blob
        for k in (
            "catalyst",
            "nexus",
            "switch",
            "crs",
            "css",
            "fortiswitch",
            "ex2",
            "ex3",
            "ex4",
            "qfx",
            "dcs-",
            "ccs-",
            "aruba",
            "procurve",
            "usw-",
            "powerswitch",
            "icx",
            "vdx",
            "slx",
            "sn2",
            "sn3",
            "sn4",
            "qm8",
            "qm9",
            "ce6",
            "ce8",
            "ce12",
            "ixr-h",
            "sx6",
            "vsp-",
            "netpower",
            "s5100",
        )
    ):
        return "switch"
    if not is_powered and float(raw.get("u_height", 1) or 0) <= 4:
        return "rack_accessory"
    return "appliance_other"


def infer_family(model: str, vendor: str) -> str:
    """Extract a stable product-family label from a model name."""
    tokens = re.split(r"[\s/_]+", model.strip())
    if not tokens:
        return vendor
    first = tokens[0]
    if len(tokens) >= 2 and first.lower() in {
        "proliant",
        "poweredge",
        "catalyst",
        "nexus",
        "thinksystem",
        "fortigate",
        "fortiswitch",
        "powerstore",
        "powervault",
        "powerswitch",
        "bladesystem",
        "synergy",
        "aruba",
        "superserver",
        "superblade",
        "flasharray",
        "flashblade",
        "cloudengine",
        "oceanstor",
        "big-ip",
        "netshelter",
        "smart-ups",
    }:
        return f"{tokens[0]} {tokens[1]}"
    m = re.match(r"^([A-Za-z]+-?[0-9]{1,2})", first)
    if m:
        return m.group(1).upper()
    return first


def infer_module_class(raw: dict[str, Any]) -> str:
    """Categorize a NetBox module-type definition."""
    blob = f"{raw.get('model', '')} {raw.get('description', '')} {raw.get('profile', '')}".lower()
    if any(k in blob for k in ("psu", "power supply", "pwr-", "power module")):
        return "psu"
    if any(k in blob for k in ("fan", "blower")):
        return "fan_tray"
    if any(k in blob for k in ("sup", "supervisor", "routing engine", "re-", "rp-", "management")):
        return "supervisor"
    if any(k in blob for k in ("fabric", "fm-", "sfm")):
        return "fabric_module"
    if any(k in blob for k in ("cassette", "mtp", "mpo", "lcm", "ecm-um", "fhd-")):
        return "fiber_cassette"
    if any(k in blob for k in ("sfp", "qsfp", "osfp", "xfp", "cfp", "transceiver", "optic")):
        return "transceiver"
    if any(k in blob for k in ("line card", "line-card", "lc-", "mpc", "fpc", "mic", "pic", "mda", "imm", "iom")):
        return "line_card"
    if any(k in blob for k in ("nic", "ocp", "pcie", "network module", "nm-", "uplink", "hba", "connectx")):
        return "nic_uplink"
    if any(k in blob for k in ("raid", "storage controller", "perc", "smart array")):
        return "storage_controller"
    if raw.get("front-ports") or raw.get("rear-ports"):
        return "fiber_cassette"
    if raw.get("power-ports") and not raw.get("interfaces"):
        return "psu"
    if raw.get("interfaces"):
        return "line_card"
    return "other"


def extract_components(raw: dict[str, Any]) -> tuple[dict[str, list[dict[str, Any]]], dict[str, int]]:
    """Extract NetBox component arrays and compute counts."""
    mapping = {
        "interfaces": "interfaces",
        "console-ports": "console_ports",
        "console-server-ports": "console_server_ports",
        "power-ports": "power_ports",
        "power-outlets": "power_outlets",
        "front-ports": "front_ports",
        "rear-ports": "rear_ports",
        "port-mappings": "port_mappings",
        "module-bays": "module_bays",
        "device-bays": "device_bays",
        "inventory-items": "inventory_items",
        "cooling-intakes": "cooling_intakes",
        "cooling-outflows": "cooling_outflows",
    }
    components: dict[str, list[dict[str, Any]]] = {}
    counts: dict[str, int] = {}
    for src_key, dst_key in mapping.items():
        items = raw.get(src_key)
        if isinstance(items, list) and items:
            cleaned = [x for x in items if isinstance(x, dict)]
            components[dst_key] = cleaned
            counts[dst_key] = len(cleaned)
    return components, counts


def convert_rack_dimensions(raw: dict[str, Any], source_url: str, retrieved_at: str) -> dict[str, Any]:
    """Convert devicetype-library rack-type outer dimensions to canonical mm."""
    unit = raw.get("outer_unit")
    mult = INCH_TO_MM if unit == "in" else 1.0

    def _conv(val: Any) -> float | str:
        if isinstance(val, (int, float)) and val > 0:
            return round(float(val) * mult, 2)
        return "UNVERIFIED"

    h = _conv(raw.get("outer_height"))
    w = _conv(raw.get("outer_width"))
    d = _conv(raw.get("outer_depth"))
    # Handle cases where rack description states 600mm x 1070mm but outer_width was omitted
    all_num = all(isinstance(v, (int, float)) for v in (h, w, d))
    any_num = any(isinstance(v, (int, float)) for v in (h, w, d))
    status = "verified" if all_num else ("partial" if any_num else "UNVERIFIED")
    dims: dict[str, Any] = {
        "height_mm": h,
        "width_mm": w,
        "depth_mm": d,
        "status": status,
        "source_url": source_url if any_num else None,
        "retrieved_at": retrieved_at if any_num else None,
    }
    mdepth = raw.get("mounting_depth")
    if isinstance(mdepth, (int, float)) and mdepth > 0:
        dims["mounting_depth_max_mm"] = round(float(mdepth), 2)
    return dims


def load_enrichment_overlay(vendor_slug: str) -> dict[str, Any] | None:
    """Load optional official-source enrichment overlay JSON for a vendor."""
    overlay_path = ENRICHMENT_DIR / f"{vendor_slug}.json"
    if not overlay_path.exists():
        return None
    data: dict[str, Any] = json.loads(overlay_path.read_text(encoding="utf-8"))
    return data


def apply_enrichment(vendor_doc: dict[str, Any], overlay: dict[str, Any]) -> None:
    """Merge official-source enrichments and additional verified models into vendor catalog."""
    if overlay.get("sources_checked"):
        vendor_doc["sources_checked"].extend(overlay["sources_checked"])
    if overlay.get("known_gaps"):
        existing_gaps = set(vendor_doc["known_gaps"])
        for g in overlay["known_gaps"]:
            if g not in existing_gaps:
                vendor_doc["known_gaps"].append(g)

    dev_by_slug = {d["slug"]: d for d in vendor_doc["devices"]}
    for upd in overlay.get("device_updates", []):
        slug = upd["slug"]
        if slug not in dev_by_slug:
            raise KeyError(f"Enrichment device_update slug not found in baseline: {slug}")
        rec = dev_by_slug[slug]
        for field in (
            "u_height",
            "dimensions_mm",
            "weight",
            "lifecycle",
            "fidelity_tier",
            "generation",
            "family",
            "category",
            "pilot_item",
            "notes",
        ):
            if field in upd:
                rec[field] = upd[field]
        if "provenance" in upd:
            rec["provenance"].extend(upd["provenance"])

    for new_dev in overlay.get("additional_devices", []):
        slug = new_dev["slug"]
        if slug in dev_by_slug:
            raise ValueError(f"Duplicate slug in additional_devices enrichment: {slug}")
        vendor_doc["devices"].append(new_dev)
        dev_by_slug[slug] = new_dev

    mod_by_slug = {m["slug"]: m for m in vendor_doc["modules"]}
    for upd in overlay.get("module_updates", []):
        slug = upd["slug"]
        if slug not in mod_by_slug:
            raise KeyError(f"Enrichment module_update slug not found: {slug}")
        rec = mod_by_slug[slug]
        for field in ("dimensions_mm", "weight", "lifecycle", "fidelity_tier", "notes"):
            if field in upd:
                rec[field] = upd[field]
        if "provenance" in upd:
            rec["provenance"].extend(upd["provenance"])

    for new_mod in overlay.get("additional_modules", []):
        slug = new_mod["slug"]
        if slug in mod_by_slug:
            raise ValueError(f"Duplicate slug in additional_modules enrichment: {slug}")
        vendor_doc["modules"].append(new_mod)
        mod_by_slug[slug] = new_mod

    rack_by_slug = {r["slug"]: r for r in vendor_doc["racks"]}
    for upd in overlay.get("rack_updates", []):
        slug = upd["slug"]
        if slug not in rack_by_slug:
            raise KeyError(f"Enrichment rack_update slug not found: {slug}")
        rec = rack_by_slug[slug]
        for field in ("dimensions_mm", "weight", "fidelity_tier", "pilot_item", "notes"):
            if field in upd:
                rec[field] = upd[field]
        if "provenance" in upd:
            rec["provenance"].extend(upd["provenance"])

    for new_rack in overlay.get("additional_racks", []):
        slug = new_rack["slug"]
        if slug in rack_by_slug:
            raise ValueError(f"Duplicate slug in additional_racks enrichment: {slug}")
        vendor_doc["racks"].append(new_rack)
        rack_by_slug[slug] = new_rack


def ingest_vendor(
    spec: VendorSpec,
    dtl_root: Path,
    dtl_sha: str,
    retrieved_at: str,
) -> dict[str, Any]:
    """Ingest one vendor from pinned devicetype-library + any official enrichment overlay."""
    devices: list[dict[str, Any]] = []
    modules: list[dict[str, Any]] = []
    racks: list[dict[str, Any]] = []
    module_bay_types: list[dict[str, Any]] = []
    seen_dev_slugs: set[str] = set()
    seen_mod_slugs: set[str] = set()
    seen_rack_slugs: set[str] = set()

    for dtl_dir in spec.dtl_dirs:
        # 1. Device Types
        dt_dir = dtl_root / "device-types" / dtl_dir
        if dt_dir.is_dir():
            for ypath in sorted(dt_dir.iterdir()):
                if ypath.suffix.lower() not in {".yaml", ".yml"} or not ypath.is_file():
                    continue
                raw = yaml.safe_load(ypath.read_text(encoding="utf-8"))
                if not isinstance(raw, dict) or not raw.get("slug"):
                    continue
                slug = str(raw["slug"])
                if slug in seen_dev_slugs:
                    continue
                seen_dev_slugs.add(slug)
                rel = ypath.relative_to(dtl_root).as_posix()
                source_url = f"{DTL_RAW_BASE}/{dtl_sha}/{rel}"
                components, comp_counts = extract_components(raw)
                model = str(raw.get("model", slug))
                manufacturer = str(raw.get("manufacturer", spec.name))
                rec: dict[str, Any] = {
                    "slug": slug,
                    "manufacturer": manufacturer,
                    "model": model,
                    "part_number": str(raw["part_number"]) if raw.get("part_number") is not None else None,
                    "family": infer_family(model, spec.name),
                    "generation": None,
                    "category": infer_device_category(raw, spec.slug),
                    "u_height": float(raw.get("u_height", 0) or 0),
                    "is_full_depth": bool(raw.get("is_full_depth", True)),
                    "is_powered": bool(raw.get("is_powered", True)),
                    "subdevice_role": raw.get("subdevice_role"),
                    "airflow": raw.get("airflow"),
                    "cooling_method": raw.get("cooling_method"),
                    "dimensions_mm": {
                        "height_mm": "UNVERIFIED",
                        "width_mm": "UNVERIFIED",
                        "depth_mm": "UNVERIFIED",
                        "status": "UNVERIFIED",
                        "source_url": None,
                        "retrieved_at": None,
                    },
                    "weight": convert_weight_kg(raw.get("weight"), raw.get("weight_unit")),
                    "lifecycle": {"status": "UNVERIFIED"},
                    "fidelity_tier": "T0",
                    "upstream_image_refs": {
                        "front": bool(raw.get("front_image", False)),
                        "rear": bool(raw.get("rear_image", False)),
                        "redistributable": "unknown",
                    },
                    "components": components,
                    "component_counts": comp_counts,
                    "pilot_item": slug in PILOT_DEVICE_SLUGS,
                    "source_url": source_url,
                    "retrieved_at": retrieved_at,
                    "provenance": [
                        {
                            "source_name": "netbox-community/devicetype-library",
                            "source_url": source_url,
                            "retrieved_at": retrieved_at,
                            "license": "CC0-1.0",
                            "redistributable": "yes",
                            "source_sha256": sha256_file(ypath),
                            "fields_sourced": [
                                "slug",
                                "manufacturer",
                                "model",
                                "part_number",
                                "u_height",
                                "is_full_depth",
                                "airflow",
                                "weight",
                                "components",
                            ],
                        }
                    ],
                }
                devices.append(rec)

        # 2. Module Types
        mt_dir = dtl_root / "module-types" / dtl_dir
        if mt_dir.is_dir():
            for ypath in sorted(mt_dir.iterdir()):
                if ypath.suffix.lower() not in {".yaml", ".yml"} or not ypath.is_file():
                    continue
                raw = yaml.safe_load(ypath.read_text(encoding="utf-8"))
                if not isinstance(raw, dict) or not raw.get("model"):
                    continue
                model = str(raw["model"])
                manufacturer = str(raw.get("manufacturer", spec.name))
                mslug = slugify(f"{manufacturer}-{model}")
                if mslug in seen_mod_slugs:
                    continue
                seen_mod_slugs.add(mslug)
                rel = ypath.relative_to(dtl_root).as_posix()
                source_url = f"{DTL_RAW_BASE}/{dtl_sha}/{rel}"
                components, comp_counts = extract_components(raw)
                mrec: dict[str, Any] = {
                    "slug": mslug,
                    "manufacturer": manufacturer,
                    "model": model,
                    "part_number": str(raw["part_number"]) if raw.get("part_number") is not None else None,
                    "module_class": infer_module_class(raw),
                    "profile": raw.get("profile"),
                    "module_bay_types": list(raw.get("module_bay_types", []) or []),
                    "airflow": raw.get("airflow"),
                    "cooling_method": raw.get("cooling_method"),
                    "dimensions_mm": {
                        "height_mm": "UNVERIFIED",
                        "width_mm": "UNVERIFIED",
                        "depth_mm": "UNVERIFIED",
                        "status": "UNVERIFIED",
                        "source_url": None,
                        "retrieved_at": None,
                    },
                    "weight": convert_weight_kg(raw.get("weight"), raw.get("weight_unit")),
                    "lifecycle": {"status": "UNVERIFIED"},
                    "fidelity_tier": "T0",
                    "components": components,
                    "component_counts": comp_counts,
                    "source_url": source_url,
                    "retrieved_at": retrieved_at,
                    "provenance": [
                        {
                            "source_name": "netbox-community/devicetype-library",
                            "source_url": source_url,
                            "retrieved_at": retrieved_at,
                            "license": "CC0-1.0",
                            "redistributable": "yes",
                            "source_sha256": sha256_file(ypath),
                            "fields_sourced": ["manufacturer", "model", "part_number", "weight", "components"],
                        }
                    ],
                }
                modules.append(mrec)

        # 3. Rack Types
        rt_dir = dtl_root / "rack-types" / dtl_dir
        if rt_dir.is_dir():
            for ypath in sorted(rt_dir.iterdir()):
                if ypath.suffix.lower() not in {".yaml", ".yml"} or not ypath.is_file():
                    continue
                raw = yaml.safe_load(ypath.read_text(encoding="utf-8"))
                if not isinstance(raw, dict) or not raw.get("slug"):
                    continue
                slug = str(raw["slug"])
                if slug in seen_rack_slugs:
                    continue
                seen_rack_slugs.add(slug)
                rel = ypath.relative_to(dtl_root).as_posix()
                source_url = f"{DTL_RAW_BASE}/{dtl_sha}/{rel}"
                weight_spec = convert_weight_kg(raw.get("weight"), raw.get("weight_unit"))
                max_w = raw.get("max_weight")
                unit = raw.get("weight_unit")
                if isinstance(max_w, (int, float)) and isinstance(unit, str) and unit in WEIGHT_TO_KG:
                    weight_spec["max_load_kg"] = round(float(max_w) * WEIGHT_TO_KG[unit], 3)
                # Guard against upstream DTL swapped weight/max_weight anomalies (e.g. weight > max_load_kg)
                if (
                    isinstance(weight_spec.get("value_kg"), (int, float))
                    and isinstance(weight_spec.get("max_load_kg"), (int, float))
                    and weight_spec["value_kg"] > weight_spec["max_load_kg"]
                ):
                    weight_spec = {"value_kg": "UNVERIFIED", "max_load_kg": "UNVERIFIED", "status": "UNVERIFIED"}
                rrec: dict[str, Any] = {
                    "slug": slug,
                    "manufacturer": str(raw.get("manufacturer", spec.name)),
                    "model": str(raw.get("model", slug)),
                    "form_factor": str(raw.get("form_factor", "4-post-cabinet")),
                    "rack_width_inches": float(raw.get("width", 19)),
                    "u_height": float(raw.get("u_height", 42)),
                    "starting_unit": int(raw.get("starting_unit", 1)),
                    "desc_units": bool(raw.get("desc_units", False)),
                    "dimensions_mm": convert_rack_dimensions(raw, source_url, retrieved_at),
                    "weight": weight_spec,
                    "fidelity_tier": "T0",
                    "pilot_item": slug in PILOT_RACK_SLUGS,
                    "source_url": source_url,
                    "retrieved_at": retrieved_at,
                    "provenance": [
                        {
                            "source_name": "netbox-community/devicetype-library",
                            "source_url": source_url,
                            "retrieved_at": retrieved_at,
                            "license": "CC0-1.0",
                            "redistributable": "yes",
                            "source_sha256": sha256_file(ypath),
                            "fields_sourced": [
                                "slug",
                                "manufacturer",
                                "model",
                                "form_factor",
                                "width",
                                "u_height",
                                "outer_dimensions",
                                "weight",
                            ],
                        }
                    ],
                }
                racks.append(rrec)

        # 4. Module Bay Types
        mbt_dir = dtl_root / "module-bay-types" / dtl_dir
        if mbt_dir.is_dir():
            for ypath in sorted(mbt_dir.iterdir()):
                if ypath.suffix.lower() not in {".yaml", ".yml"} or not ypath.is_file():
                    continue
                raw = yaml.safe_load(ypath.read_text(encoding="utf-8"))
                if not isinstance(raw, dict) or not raw.get("name"):
                    continue
                rel = ypath.relative_to(dtl_root).as_posix()
                source_url = f"{DTL_RAW_BASE}/{dtl_sha}/{rel}"
                name = str(raw["name"])
                module_bay_types.append(
                    {
                        "slug": slugify(f"{dtl_dir}-{name}"),
                        "manufacturer": raw.get("manufacturer"),
                        "name": name,
                        "description": raw.get("description"),
                        "source_url": source_url,
                        "retrieved_at": retrieved_at,
                        "provenance": [
                            {
                                "source_name": "netbox-community/devicetype-library",
                                "source_url": source_url,
                                "retrieved_at": retrieved_at,
                                "license": "CC0-1.0",
                                "redistributable": "yes",
                                "source_sha256": sha256_file(ypath),
                                "fields_sourced": ["name", "manufacturer", "description"],
                            }
                        ],
                    }
                )

    sources_checked: list[dict[str, Any]] = [
        {
            "name": f"netbox-community/devicetype-library@{dtl_sha[:12]}",
            "url": f"https://github.com/netbox-community/devicetype-library/tree/{dtl_sha}",
            "retrieved_at": retrieved_at,
            "access_status": "ok",
            "notes": f"Ingested DTL directories: {', '.join(spec.dtl_dirs) if spec.dtl_dirs else 'none (not present upstream)'}",
        }
    ]

    vendor_doc: dict[str, Any] = {
        "schema_version": "1.0.0",
        "vendor": spec.name,
        "vendor_slug": spec.slug,
        "aliases": list(spec.aliases),
        "retrieved_at": retrieved_at,
        "sources_checked": sources_checked,
        "known_gaps": list(spec.default_gaps),
        "devices": devices,
        "modules": modules,
        "racks": racks,
        "module_bay_types": module_bay_types,
    }

    overlay = load_enrichment_overlay(spec.slug)
    if overlay is not None:
        apply_enrichment(vendor_doc, overlay)

    vendor_doc["devices"].sort(key=lambda x: x["slug"])
    vendor_doc["modules"].sort(key=lambda x: x["slug"])
    vendor_doc["racks"].sort(key=lambda x: x["slug"])
    vendor_doc["module_bay_types"].sort(key=lambda x: x["slug"])
    return vendor_doc


def run_ingest(
    dtl_root: Path = DTL_CACHE_DEFAULT,
    output_dir: Path = CATALOG_VENDORS_DIR,
    only_vendors: set[str] | None = None,
) -> dict[str, int]:
    """Ingest all (or selected) vendors and write canonical JSON files."""
    dtl_sha = get_dtl_commit_sha(dtl_root)
    retrieved_at = datetime.now(UTC).strftime("%Y-%m-%d")
    output_dir.mkdir(parents=True, exist_ok=True)
    totals = {"vendors": 0, "devices": 0, "modules": 0, "racks": 0, "module_bay_types": 0}

    for spec in VENDOR_REGISTRY:
        if only_vendors and spec.slug not in only_vendors:
            continue
        doc = ingest_vendor(spec, dtl_root, dtl_sha, retrieved_at)
        out_path = output_dir / f"{spec.slug}.json"
        out_path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        totals["vendors"] += 1
        totals["devices"] += len(doc["devices"])
        totals["modules"] += len(doc["modules"])
        totals["racks"] += len(doc["racks"])
        totals["module_bay_types"] += len(doc["module_bay_types"])
    return totals


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest devicetype-library + overlays into catalog/vendors/")
    parser.add_argument("--dtl-root", type=Path, default=DTL_CACHE_DEFAULT)
    parser.add_argument("--output-dir", type=Path, default=CATALOG_VENDORS_DIR)
    parser.add_argument("--vendor", action="append", help="Limit to specific vendor_slug (repeatable)")
    args = parser.parse_args()
    only = set(args.vendor) if args.vendor else None
    totals = run_ingest(dtl_root=args.dtl_root, output_dir=args.output_dir, only_vendors=only)
    print(json.dumps(totals, indent=2))


if __name__ == "__main__":
    main()
