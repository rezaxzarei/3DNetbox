"""Unit and integrity tests for the Phase 1 catalog schema, ingestion, and validation."""

from __future__ import annotations

import json
from pathlib import Path

from tools.ingest.dtl_ingest import PILOT_DEVICE_SLUGS, PILOT_RACK_SLUGS, convert_weight_kg
from tools.ingest.validate import STANDARDS_DIR, VENDORS_DIR, validate_catalog

PILOT_STANDARD_IDS = {"dac-cisco-qsfp-100g-cu3m", "mtp-corning-edge-12f-om4-trunk"}


def test_weight_conversion() -> None:
    assert convert_weight_kg(10, "kg") == {"value_kg": 10.0, "status": "verified"}
    assert convert_weight_kg(500, "g") == {"value_kg": 0.5, "status": "verified"}
    assert convert_weight_kg(10, "lb")["status"] == "verified"
    assert convert_weight_kg(None, None) == {"value_kg": "UNVERIFIED", "status": "UNVERIFIED"}


def test_catalog_passes_schema_and_merge_checks() -> None:
    errors = validate_catalog(vendors_dir=VENDORS_DIR, standards_dir=STANDARDS_DIR, require_standards=True)
    assert errors == [], f"Catalog validation errors: {errors[:10]}"


def test_all_10_pilot_items_present_verified_and_flagged() -> None:
    found_devices: dict[str, dict[str, object]] = {}
    found_racks: dict[str, dict[str, object]] = {}
    found_standards: set[str] = set()

    for vfile in VENDORS_DIR.glob("*.json"):
        doc = json.loads(vfile.read_text(encoding="utf-8"))
        for d in doc["devices"]:
            if d.get("pilot_item"):
                found_devices[d["slug"]] = d
        for r in doc["racks"]:
            if r.get("pilot_item"):
                found_racks[r["slug"]] = r

    for sfile in STANDARDS_DIR.glob("*.json"):
        doc = json.loads(sfile.read_text(encoding="utf-8"))
        for entry in doc["entries"]:
            if entry.get("pilot_item"):
                found_standards.add(entry["id"])

    assert set(found_devices) == PILOT_DEVICE_SLUGS
    assert set(found_racks) == PILOT_RACK_SLUGS
    assert found_standards == PILOT_STANDARD_IDS
    assert len(found_devices) + len(found_racks) + len(found_standards) == 10

    for slug, dev in found_devices.items():
        dims = dev["dimensions_mm"]
        assert isinstance(dims, dict) and dims["status"] == "verified", f"Pilot {slug} missing verified dims"
        assert dev["fidelity_tier"] in {"T2", "T3"}, f"Pilot {slug} tier should be T2/T3"

    for slug, rack in found_racks.items():
        dims = rack["dimensions_mm"]
        assert isinstance(dims, dict) and dims["status"] == "verified", f"Pilot rack {slug} missing verified dims"
        assert rack["fidelity_tier"] in {"T2", "T3"}


def test_every_scoped_vendor_has_records() -> None:
    required_vendors = {
        "hpe",
        "dell",
        "supermicro",
        "cisco",
        "mikrotik",
        "fortinet",
        "juniper",
        "arista",
        "huawei",
        "h3c",
        "nokia",
        "extreme-networks",
        "brocade",
        "palo-alto-networks",
        "check-point",
        "f5",
        "a10",
        "ubiquiti",
        "lenovo-ibm",
        "inspur",
        "netapp",
        "pure-storage",
        "hitachi",
        "nvidia-mellanox",
        "opengear",
    }
    for vslug in required_vendors:
        vfile = VENDORS_DIR / f"{vslug}.json"
        assert vfile.exists(), f"Missing vendor catalog: {vslug}"
        doc = json.loads(vfile.read_text(encoding="utf-8"))
        total = len(doc["devices"]) + len(doc["modules"]) + len(doc["racks"])
        assert total > 0, f"Vendor {vslug} has 0 records"


def test_no_upstream_image_marked_redistributable() -> None:
    for vfile in VENDORS_DIR.glob("*.json"):
        doc = json.loads(vfile.read_text(encoding="utf-8"))
        for d in doc["devices"]:
            if "upstream_image_refs" in d:
                assert d["upstream_image_refs"]["redistributable"] == "unknown"


def test_no_redirect_urls_in_catalog() -> None:
    for folder in (VENDORS_DIR, STANDARDS_DIR):
        for jfile in folder.glob("*.json"):
            text = jfile.read_text(encoding="utf-8")
            assert "vertexaisearch.cloud.google.com" not in text, f"Redirect URL leaked into {jfile.name}"


def test_validator_rejects_unverified_with_numeric_dims(tmp_path: Path) -> None:
    bad_vendor = {
        "schema_version": "1.0.0",
        "vendor": "Bad",
        "vendor_slug": "bad",
        "retrieved_at": "2026-12-22",
        "sources_checked": [],
        "known_gaps": [],
        "devices": [
            {
                "slug": "bad-box",
                "manufacturer": "Bad",
                "model": "Box",
                "family": "Box",
                "category": "server",
                "u_height": 1,
                "is_full_depth": True,
                "dimensions_mm": {
                    "height_mm": 44.0,
                    "width_mm": "UNVERIFIED",
                    "depth_mm": "UNVERIFIED",
                    "status": "UNVERIFIED",
                    "source_url": None,
                    "retrieved_at": None,
                },
                "weight": {"value_kg": "UNVERIFIED", "status": "UNVERIFIED"},
                "lifecycle": {"status": "UNVERIFIED"},
                "fidelity_tier": "T0",
                "components": {},
                "source_url": "https://example.com/bad",
                "retrieved_at": "2026-12-22",
                "provenance": [
                    {
                        "source_name": "test",
                        "source_url": "https://example.com/bad",
                        "retrieved_at": "2026-12-22",
                        "license": "CC0-1.0",
                        "redistributable": "yes",
                    }
                ],
            }
        ],
        "modules": [],
        "racks": [],
        "module_bay_types": [],
    }
    (tmp_path / "bad.json").write_text(json.dumps(bad_vendor), encoding="utf-8")
    errors = validate_catalog(vendors_dir=tmp_path, standards_dir=tmp_path / "none")
    assert any("must not carry numeric H/W/D" in e for e in errors)
