"""Release build licensing and checksum gate for 3DNetbox assets.

Fails with non-zero exit code if:
1. catalog/asset_manifest.json fails JSON Schema validation.
2. Any asset marked ship_in_release=true has redistributable != 'yes' or an unpermitted license.
3. Any asset with redistributable in {'no', 'unknown'} points to a local file or ship_in_release=true.
4. Any shipped asset's file is missing or its SHA-256 checksum does not match disk.
5. Any untracked file exists under catalog/assets/ or netbox_3dnetbox/static/ without manifest approval.
6. Optional --wheel <path.whl>: any media/GLB/SVG in the wheel is unapproved or bundled catalog is missing.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path
from typing import Any

from tools.ingest.validate import build_validator

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / "catalog" / "asset_manifest.json"
ASSETS_DIR = REPO_ROOT / "catalog" / "assets"
STATIC_DIR = REPO_ROOT / "netbox_3dnetbox" / "static"

MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".glb", ".gltf", ".bmp", ".ico"}


def check_release_assets(
    manifest_path: Path = MANIFEST_PATH,
    assets_dir: Path = ASSETS_DIR,
    repo_root: Path = REPO_ROOT,
    wheel_path: Path | None = None,
) -> list[str]:
    """Verify release asset licensing, manifest schema, SHA-256 checksums, static dir, and optional wheel."""
    errors: list[str] = []
    if not manifest_path.exists():
        return [f"Missing asset manifest: {manifest_path}"]

    manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))
    validator = build_validator("asset_manifest.schema.json")
    for err in validator.iter_errors(manifest):
        loc = ".".join(str(p) for p in err.absolute_path)
        errors.append(f"asset_manifest.json schema error at '{loc}': {err.message}")

    permitted = set(manifest.get("permitted_release_licenses", []))
    seen_ids: set[str] = set()
    tracked_files: set[str] = set()
    tracked_shas: dict[str, str] = {}

    for entry in manifest.get("assets", []):
        aid = entry.get("asset_id", "<missing>")
        if aid in seen_ids:
            errors.append(f"Duplicate asset_id: {aid}")
        seen_ids.add(aid)

        redist = entry.get("redistributable")
        ship = entry.get("ship_in_release")
        lic = entry.get("license")
        fpath_str = entry.get("file_path")

        if redist != "yes":
            if ship:
                errors.append(f"{aid}: ship_in_release=true forbidden when redistributable='{redist}'")
            if fpath_str is not None:
                errors.append(f"{aid}: local file_path='{fpath_str}' forbidden when redistributable='{redist}'")
            continue

        if ship:
            if lic not in permitted:
                errors.append(f"{aid}: license '{lic}' is not in permitted_release_licenses {sorted(permitted)}")
            if not fpath_str:
                errors.append(f"{aid}: ship_in_release=true requires a valid file_path")
                continue
            tracked_files.add(fpath_str)
            disk_path = repo_root / fpath_str
            if not disk_path.is_file():
                errors.append(f"{aid}: shipped file missing on disk: {fpath_str}")
                continue
            actual_sha = hashlib.sha256(disk_path.read_bytes()).hexdigest()
            expected_sha = entry.get("checksum_sha256")
            if actual_sha != expected_sha:
                errors.append(f"{aid}: SHA-256 mismatch for {fpath_str} (expected {expected_sha}, got {actual_sha})")
            if fpath_str.startswith("catalog/assets/"):
                tracked_shas[fpath_str.removeprefix("catalog/assets/")] = actual_sha

    if assets_dir.is_dir():
        for disk_file in sorted(assets_dir.rglob("*")):
            if not disk_file.is_file():
                continue
            rel = disk_file.relative_to(repo_root).as_posix()
            if rel not in tracked_files:
                errors.append(f"Untracked file in catalog/assets/ not approved in manifest: {rel}")

    # Also audit netbox_3dnetbox/static/ for any unapproved media/GLB/SVG files
    static_dir = repo_root / "netbox_3dnetbox" / "static"
    if static_dir.is_dir():
        static_assets_prefix = "netbox_3dnetbox/static/netbox_3dnetbox/catalog/assets/"
        for disk_file in sorted(static_dir.rglob("*")):
            if not disk_file.is_file() or disk_file.suffix.lower() not in MEDIA_EXTS:
                continue
            rel = disk_file.relative_to(repo_root).as_posix()
            if not rel.startswith(static_assets_prefix):
                errors.append(f"Unapproved media file in netbox_3dnetbox/static/: {rel}")
                continue
            sub = rel.removeprefix(static_assets_prefix)
            if sub not in tracked_shas:
                errors.append(f"Untracked static catalog asset not in manifest: {rel}")
            else:
                sha = hashlib.sha256(disk_file.read_bytes()).hexdigest()
                if sha != tracked_shas[sub]:
                    errors.append(f"Static asset SHA-256 drift vs manifest: {rel}")

    # Optional wheel audit: verify bundled catalog + GLBs exist and zero unapproved media
    if wheel_path is not None:
        if not wheel_path.is_file():
            errors.append(f"Wheel file not found: {wheel_path}")
        else:
            with zipfile.ZipFile(wheel_path, "r") as zf:
                names = zf.namelist()
                vendor_jsons = [n for n in names if n.startswith("netbox_3dnetbox/catalog/vendors/") and n.endswith(".json")]
                glb_files = [n for n in names if n.startswith("netbox_3dnetbox/static/netbox_3dnetbox/catalog/assets/") and n.endswith(".glb")]
                if not vendor_jsons:
                    errors.append("Built wheel contains 0 bundled vendor catalog JSONs.")
                if not glb_files:
                    errors.append("Built wheel contains 0 bundled CC0-1.0 GLB models.")
                wheel_assets_prefix = "netbox_3dnetbox/static/netbox_3dnetbox/catalog/assets/"
                for name in names:
                    if Path(name).suffix.lower() in MEDIA_EXTS:
                        if not name.startswith(wheel_assets_prefix):
                            errors.append(f"Unapproved media file in wheel: {name}")
                        else:
                            sub = name.removeprefix(wheel_assets_prefix)
                            if sub not in tracked_shas:
                                errors.append(f"Untracked media file in wheel: {name}")

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify release asset licensing and checksums.")
    parser.add_argument("--wheel", type=Path, default=None, help="Optional built .whl file to audit.")
    args = parser.parse_args()

    errors = check_release_assets(wheel_path=args.wheel)
    if errors:
        print(f"RELEASE ASSET LICENSE GATE FAILED ({len(errors)} errors):", file=sys.stderr)
        for e in errors[:50]:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    s = manifest["summary"]
    print(
        f"RELEASE ASSET LICENSE GATE PASSED: {s['shipped_assets']} shipped CC0-1.0 assets verified, "
        f"{s['quarantined_upstream_refs']} upstream refs quarantined, "
        f"{s['non_redistributable_vendor_refs']} vendor refs non-shipped, 0 errors."
    )


if __name__ == "__main__":
    main()
