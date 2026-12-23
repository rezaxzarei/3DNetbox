"""Sync compiled catalog JSONs & CC0-1.0 shipped assets into netbox_3dnetbox/ package data.

Ensures `python -m build --wheel` and Django `collectstatic` include:
- netbox_3dnetbox/catalog/{vendors,standards,asset_manifest.json}
- netbox_3dnetbox/static/netbox_3dnetbox/catalog/assets/{faceplates,models,parts}
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_CATALOG = REPO_ROOT / "catalog"
PKG_CATALOG = REPO_ROOT / "netbox_3dnetbox" / "catalog"
STATIC_ASSETS = REPO_ROOT / "netbox_3dnetbox" / "static" / "netbox_3dnetbox" / "catalog" / "assets"


def sync_package_assets(repo_root: Path = REPO_ROOT) -> tuple[int, int]:
    src_cat = repo_root / "catalog"
    pkg_cat = repo_root / "netbox_3dnetbox" / "catalog"
    static_assets = repo_root / "netbox_3dnetbox" / "static" / "netbox_3dnetbox" / "catalog" / "assets"

    if pkg_cat.exists():
        shutil.rmtree(pkg_cat)
    if static_assets.exists():
        shutil.rmtree(static_assets)

    json_count = 0
    for sub in ("vendors", "standards"):
        src_sub = src_cat / sub
        dst_sub = pkg_cat / sub
        dst_sub.mkdir(parents=True, exist_ok=True)
        for jf in sorted(src_sub.glob("*.json")):
            shutil.copy2(jf, dst_sub / jf.name)
            json_count += 1

    manifest_src = src_cat / "asset_manifest.json"
    shutil.copy2(manifest_src, pkg_cat / "asset_manifest.json")
    json_count += 1

    # Copy ONLY manifest-approved ship_in_release=true CC0-1.0 files into static/
    manifest = json.loads(manifest_src.read_text(encoding="utf-8"))
    asset_count = 0
    for entry in manifest.get("assets", []):
        if not entry.get("ship_in_release") or entry.get("redistributable") != "yes":
            continue
        rel = entry.get("file_path")
        if not rel or not rel.startswith("catalog/assets/"):
            continue
        src_file = repo_root / rel
        sub_rel = Path(rel).relative_to("catalog/assets")
        dst_file = static_assets / sub_rel
        dst_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dst_file)
        asset_count += 1

    return json_count, asset_count


def main() -> None:
    j_cnt, a_cnt = sync_package_assets()
    print(f"Synced {j_cnt} catalog JSONs and {a_cnt} CC0-1.0 static assets into netbox_3dnetbox/.")


if __name__ == "__main__":
    main()
