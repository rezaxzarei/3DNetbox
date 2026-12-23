"""Schema and integrity validator for the 3DNetbox catalog (Phase 1 merge check)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_DIR = REPO_ROOT / "catalog" / "schema" / "v1"
VENDORS_DIR = REPO_ROOT / "catalog" / "vendors"
STANDARDS_DIR = REPO_ROOT / "catalog" / "standards"


def build_validator(schema_filename: str) -> Draft202012Validator:
    """Build a Draft 2020-12 validator with local schema registry."""
    resources: list[tuple[str, Resource[Any]]] = []
    for spath in SCHEMA_DIR.glob("*.schema.json"):
        sdoc = json.loads(spath.read_text(encoding="utf-8"))
        res = Resource.from_contents(sdoc)
        if "$id" in sdoc:
            resources.append((sdoc["$id"], res))
        resources.append((spath.name, res))
    registry: Registry[Any] = Registry().with_resources(resources)
    target = json.loads((SCHEMA_DIR / schema_filename).read_text(encoding="utf-8"))
    return Draft202012Validator(target, registry=registry)


def validate_catalog(
    vendors_dir: Path = VENDORS_DIR,
    standards_dir: Path = STANDARDS_DIR,
    require_standards: bool = False,
) -> list[str]:
    """Validate all vendor and standards catalog files and return a list of errors."""
    errors: list[str] = []
    vendor_validator = build_validator("vendor_catalog.schema.json")
    standards_validator = build_validator("standards_catalog.schema.json")

    global_device_slugs: dict[str, str] = {}
    global_rack_slugs: dict[str, str] = {}
    global_module_slugs: dict[str, str] = {}

    vendor_files = sorted(vendors_dir.glob("*.json")) if vendors_dir.is_dir() else []
    if not vendor_files:
        errors.append(f"No vendor catalog files found in {vendors_dir}")

    for vfile in vendor_files:
        doc = json.loads(vfile.read_text(encoding="utf-8"))
        for err in vendor_validator.iter_errors(doc):
            loc = ".".join(str(p) for p in err.absolute_path)
            errors.append(f"{vfile.name}: schema error at '{loc}': {err.message}")

        vslug = doc.get("vendor_slug", vfile.stem)
        if vslug != vfile.stem:
            errors.append(f"{vfile.name}: vendor_slug '{vslug}' does not match filename stem '{vfile.stem}'")

        for dev in doc.get("devices", []):
            slug = dev["slug"]
            if slug in global_device_slugs:
                errors.append(f"Duplicate device slug '{slug}' in {vfile.name} and {global_device_slugs[slug]}")
            global_device_slugs[slug] = vfile.name
            _check_dimensions_integrity(f"{vfile.name}:device:{slug}", dev["dimensions_mm"], errors, u_height=dev.get("u_height"))
            _check_provenance_license(f"{vfile.name}:device:{slug}", dev["provenance"], errors)

        for mod in doc.get("modules", []):
            slug = mod["slug"]
            if slug in global_module_slugs:
                errors.append(f"Duplicate module slug '{slug}' in {vfile.name} and {global_module_slugs[slug]}")
            global_module_slugs[slug] = vfile.name
            _check_dimensions_integrity(f"{vfile.name}:module:{slug}", mod["dimensions_mm"], errors)
            _check_provenance_license(f"{vfile.name}:module:{slug}", mod["provenance"], errors)

        for rack in doc.get("racks", []):
            slug = rack["slug"]
            if slug in global_rack_slugs:
                errors.append(f"Duplicate rack slug '{slug}' in {vfile.name} and {global_rack_slugs[slug]}")
            global_rack_slugs[slug] = vfile.name
            _check_dimensions_integrity(f"{vfile.name}:rack:{slug}", rack["dimensions_mm"], errors)
            _check_rack_weight_integrity(f"{vfile.name}:rack:{slug}", rack.get("weight") or {}, errors)
            _check_provenance_license(f"{vfile.name}:rack:{slug}", rack["provenance"], errors)

    standards_files = sorted(standards_dir.glob("*.json")) if standards_dir.is_dir() else []
    if require_standards and not standards_files:
        errors.append(f"No standards catalog files found in {standards_dir}")

    global_std_ids: dict[str, str] = {}
    for sfile in standards_files:
        doc = json.loads(sfile.read_text(encoding="utf-8"))
        for err in standards_validator.iter_errors(doc):
            loc = ".".join(str(p) for p in err.absolute_path)
            errors.append(f"{sfile.name}: schema error at '{loc}': {err.message}")
        for entry in doc.get("entries", []):
            eid = entry["id"]
            if eid in global_std_ids:
                errors.append(f"Duplicate standards entry id '{eid}' in {sfile.name} and {global_std_ids[eid]}")
            global_std_ids[eid] = sfile.name
            _check_provenance_license(f"{sfile.name}:entry:{eid}", entry["provenance"], errors)

    return errors


BLOCKED_RESELLER_DOMAINS = ("everpuredata.com",)


def _check_dimensions_integrity(
    label: str,
    dims: dict[str, Any],
    errors: list[str],
    u_height: float | None = None,
) -> None:
    status = dims.get("status")
    h, w, d = dims.get("height_mm"), dims.get("width_mm"), dims.get("depth_mm")
    if status == "verified":
        if not all(isinstance(v, (int, float)) for v in (h, w, d)):
            errors.append(f"{label}: dimensions_mm.status='verified' requires numeric H/W/D")
        src = str(dims.get("source_url") or "")
        if not src or not dims.get("retrieved_at"):
            errors.append(f"{label}: dimensions_mm.status='verified' requires source_url and retrieved_at")
        for bad in BLOCKED_RESELLER_DOMAINS:
            if bad in src.lower():
                errors.append(f"{label}: verified source_url uses blocked third-party mirror '{bad}'")
        if (
            u_height is not None
            and u_height >= 1.0
            and isinstance(h, (int, float))
            and abs(float(h) - float(u_height) * 44.45) > 25.0
        ):
            errors.append(
                f"{label}: verified height_mm={h} contradicts u_height={u_height}U (expected ~{u_height * 44.45:.1f} mm)"
            )
    elif status == "UNVERIFIED" and any(isinstance(v, (int, float)) for v in (h, w, d)):
        errors.append(f"{label}: dimensions_mm.status='UNVERIFIED' must not carry numeric H/W/D")


def _check_rack_weight_integrity(label: str, weight: dict[str, Any], errors: list[str]) -> None:
    val = weight.get("value_kg")
    max_load = weight.get("max_load_kg")
    if isinstance(val, (int, float)) and isinstance(max_load, (int, float)) and val > max_load:
        errors.append(f"{label}: empty rack weight {val} kg exceeds max_load_kg {max_load} kg")


def _check_provenance_license(label: str, prov_list: list[dict[str, Any]], errors: list[str]) -> None:
    for entry in prov_list:
        if entry.get("redistributable") == "yes" and "image" in entry.get("source_name", "").lower():
            errors.append(f"{label}: unvetted image source cannot be marked redistributable='yes'")


def main() -> None:
    require_std = "--require-standards" in sys.argv
    errors = validate_catalog(require_standards=require_std)
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors):", file=sys.stderr)
        for e in errors[:50]:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)
    v_count = len(list(VENDORS_DIR.glob("*.json"))) if VENDORS_DIR.is_dir() else 0
    s_count = len(list(STANDARDS_DIR.glob("*.json"))) if STANDARDS_DIR.is_dir() else 0
    print(f"VALIDATION PASSED: {v_count} vendor catalog files, {s_count} standards catalog files, 0 errors.")


if __name__ == "__main__":
    main()
