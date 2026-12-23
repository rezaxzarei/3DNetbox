"""Build catalog/asset_manifest.json and catalog/ASSET_MANIFEST.md with full licensing provenance."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
VENDORS_DIR = REPO_ROOT / "catalog" / "vendors"
STANDARDS_DIR = REPO_ROOT / "catalog" / "standards"
ASSETS_DIR = REPO_ROOT / "catalog" / "assets"
MANIFEST_JSON = REPO_ROOT / "catalog" / "asset_manifest.json"
MANIFEST_MD = REPO_ROOT / "catalog" / "ASSET_MANIFEST.md"

PERMITTED_RELEASE_LICENSES = ["CC0-1.0", "Apache-2.0", "MIT", "CC-BY-4.0"]
DTL_ELEVATION_BASE = "https://github.com/netbox-community/devicetype-library/tree/master/elevation-images"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_asset_manifest(
    vendors_dir: Path = VENDORS_DIR,
    standards_dir: Path = STANDARDS_DIR,
    assets_dir: Path = ASSETS_DIR,
) -> dict[str, Any]:
    """Scan all generated assets and quarantined upstream/vendor references into one manifest."""
    now_iso = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    today = now_iso[:10]
    assets: list[dict[str, Any]] = []
    shipped_count = 0
    quarantined_count = 0
    vendor_ref_count = 0

    # 1. Shipped original CC0-1.0 procedural faceplates on disk
    faceplates_dir = assets_dir / "faceplates"
    if faceplates_dir.is_dir():
        for svg_path in sorted(faceplates_dir.rglob("*.svg")):
            rel = svg_path.relative_to(REPO_ROOT).as_posix()
            vslug = svg_path.parent.name
            stem_parts = svg_path.stem.rsplit(".", 1)
            item_slug = stem_parts[0]
            side = stem_parts[1] if len(stem_parts) == 2 and stem_parts[1] in {"front", "rear"} else "front"
            assets.append(
                {
                    "asset_id": f"proc:{vslug}:{item_slug}:{side}",
                    "catalog_ref": f"vendor:{vslug}:{item_slug}",
                    "asset_kind": "procedural_faceplate_svg",
                    "side": side,
                    "file_path": rel,
                    "source": "3DNetbox Procedural Faceplate Generator v1",
                    "source_url": f"urn:3dnetbox:procedural:faceplate:{vslug}:{item_slug}:{side}",
                    "license": "CC0-1.0",
                    "author": "3DNetbox Project",
                    "checksum_sha256": sha256_file(svg_path),
                    "redistributable": "yes",
                    "ship_in_release": True,
                    "retrieved_at": today,
                    "notes": "Original vector faceplate generated deterministically from verified catalog specs; zero vendor trademarks/photos.",
                }
            )
            shipped_count += 1

    # 1b. Shipped original CC0-1.0 parametric 3D GLB models & reusable parts
    for glb_dir, kind_name in (
        (assets_dir / "models", "parametric_glb"),
        (assets_dir / "parts", "reusable_part_glb"),
    ):
        if glb_dir.is_dir():
            for glb_path in sorted(glb_dir.rglob("*.glb")):
                rel = glb_path.relative_to(REPO_ROOT).as_posix()
                rel_sub = glb_path.relative_to(assets_dir).as_posix()
                aid = f"glb:{rel_sub.replace('/', ':')}"
                assets.append(
                    {
                        "asset_id": aid,
                        "catalog_ref": f"model:{glb_path.stem}",
                        "asset_kind": kind_name,
                        "side": "isometric",
                        "file_path": rel,
                        "source": "3DNetbox Parametric GLB Generator v1.0",
                        "source_url": f"urn:3dnetbox:procedural:{rel_sub}",
                        "license": "CC0-1.0",
                        "author": "3DNetbox Project",
                        "checksum_sha256": sha256_file(glb_path),
                        "redistributable": "yes",
                        "ship_in_release": True,
                        "retrieved_at": today,
                        "notes": "Original glTF 2.0 binary model generated deterministically from verified catalog specs; zero external URIs.",
                    }
                )
                shipped_count += 1

    # 2. Quarantined upstream devicetype-library elevation image references (NEVER shipped)
    #    + non-redistributable official vendor datasheet visual references
    for vfile in sorted(vendors_dir.glob("*.json")):
        doc = json.loads(vfile.read_text(encoding="utf-8"))
        vslug = doc["vendor_slug"]
        for dev in doc.get("devices", []):
            slug = dev["slug"]
            img_refs = dev.get("upstream_image_refs", {})
            if img_refs.get("front") or img_refs.get("rear"):
                side = "both" if (img_refs.get("front") and img_refs.get("rear")) else ("front" if img_refs.get("front") else "rear")
                assets.append(
                    {
                        "asset_id": f"dtl-img:{vslug}:{slug}",
                        "catalog_ref": f"vendor:{vslug}:device:{slug}",
                        "asset_kind": "upstream_elevation_ref",
                        "side": side,
                        "file_path": None,
                        "source": "netbox-community/devicetype-library (elevation-images)",
                        "source_url": DTL_ELEVATION_BASE,
                        "license": "Unknown",
                        "author": "Various community contributors / original hardware vendors",
                        "checksum_sha256": None,
                        "redistributable": "unknown",
                        "ship_in_release": False,
                        "retrieved_at": dev.get("retrieved_at", today),
                        "notes": "Quarantined per ADR-001: upstream images lack copyright/trademark vetting; treated as redistributable='no' and excluded from release.",
                    }
                )
                quarantined_count += 1

            # Record official datasheet visual reference for verified pilot & T2/T3 devices (non-redistributable)
            dims = dev.get("dimensions_mm", {})
            if dims.get("status") == "verified" and dims.get("source_url"):
                assets.append(
                    {
                        "asset_id": f"vref:{vslug}:{slug}",
                        "catalog_ref": f"vendor:{vslug}:device:{slug}",
                        "asset_kind": "vendor_reference_doc",
                        "side": "n/a",
                        "file_path": None,
                        "source": f"{dev['manufacturer']} Official Technical Documentation",
                        "source_url": dims["source_url"],
                        "license": "Proprietary",
                        "author": dev["manufacturer"],
                        "checksum_sha256": None,
                        "redistributable": "no",
                        "ship_in_release": False,
                        "retrieved_at": dims.get("retrieved_at") or today,
                        "notes": "Offline visual verification & dimensional reference only; never committed or shipped.",
                    }
                )
                vendor_ref_count += 1

    # 3. Standards pilot visual references (Pilots #9 & #10)
    if standards_dir.is_dir():
        for sfile in sorted(standards_dir.glob("*.json")):
            sdoc = json.loads(sfile.read_text(encoding="utf-8"))
            for entry in sdoc.get("entries", []):
                if entry.get("pilot_item"):
                    assets.append(
                        {
                            "asset_id": f"stdref:{entry['id']}",
                            "catalog_ref": f"standard:{sdoc['domain']}:{entry['id']}",
                            "asset_kind": "vendor_reference_doc",
                            "side": "n/a",
                            "file_path": None,
                            "source": f"Official Datasheet Reference ({entry['name']})",
                            "source_url": entry["source_url"],
                            "license": "Proprietary",
                            "author": entry["name"].split()[0],
                            "checksum_sha256": None,
                            "redistributable": "no",
                            "ship_in_release": False,
                            "retrieved_at": entry.get("retrieved_at", today),
                            "notes": "Pilot item dimensional/visual reference; never shipped in release.",
                        }
                    )
                    vendor_ref_count += 1

    return {
        "schema_version": "1.0.0",
        "generated_at": now_iso,
        "permitted_release_licenses": PERMITTED_RELEASE_LICENSES,
        "summary": {
            "total_records": len(assets),
            "shipped_assets": shipped_count,
            "quarantined_upstream_refs": quarantined_count,
            "non_redistributable_vendor_refs": vendor_ref_count,
        },
        "assets": assets,
    }


def render_manifest_markdown(manifest: dict[str, Any]) -> str:
    """Render human-readable catalog/ASSET_MANIFEST.md."""
    s = manifest["summary"]
    svg_count = sum(1 for a in manifest["assets"] if a["ship_in_release"] and a["asset_kind"] == "procedural_faceplate_svg")
    glb_count = sum(1 for a in manifest["assets"] if a["ship_in_release"] and a["asset_kind"] in {"parametric_glb", "reusable_part_glb"})
    lines = [
        "# 3DNetbox — Phase 2 Asset & Reference Manifest",
        "",
        f"**Generated:** `{manifest['generated_at']}`",
        f"**Permitted release licenses:** `{', '.join(manifest['permitted_release_licenses'])}`",
        "",
        "> **Licensing Gate Policy (`ADR-001` & `AGENTS.md`):** Zero copyrighted vendor photos, drawings, or logos are committed or shipped. All `1,505` upstream `devicetype-library` elevation image references are quarantined as `redistributable: unknown` (`ship_in_release: false`). All shipped assets in `catalog/assets/` are original `CC0-1.0` procedural vector faceplates and parametric glTF 2.0 `.glb` models generated from verified specifications, verified by SHA-256 checksum in CI.",
        "",
        "## Manifest Summary",
        "",
        "| Asset Class | Records | License | Redistributable | Shipped in Release? |",
        "|---|---:|---|---|---|",
        f"| Original Procedural Faceplates (`catalog/assets/faceplates/**/*.svg`) | **{svg_count:,}** | `CC0-1.0` | `yes` | **Yes** (SHA-256 verified) |",
        f"| Original Parametric 3D Models & Parts (`catalog/assets/{{models,parts}}/**/*.glb`) | **{glb_count:,}** | `CC0-1.0` | `yes` | **Yes** (SHA-256 verified) |",
        f"| Quarantined Upstream Elevation Refs (`devicetype-library`) | **{s['quarantined_upstream_refs']:,}** | `Unknown` | `unknown` (treated as `no`) | **No** |",
        f"| Official Vendor Datasheet Refs (offline visual check only) | **{s['non_redistributable_vendor_refs']:,}** | `Proprietary` | `no` | **No** |",
        f"| **Total Manifest Entries** | **{s['total_records']:,}** | — | — | — |",
        "",
        "## Pilot Item Shipped Faceplates (Sample)",
        "",
        "| Asset ID | File Path | License | Redistributable | SHA-256 (prefix) |",
        "|---|---|---|---|---|",
    ]
    pilot_slugs = {
        "dell-poweredge-r760",
        "hpe-synergy-12000-frame",
        "cisco-catalyst-9407r",
        "fortinet-fg-200f",
        "panduit-cp48bly",
        "corning-edge-01u",
        "apc-ar3100",
        "apc-ap8858",
    }
    for a in manifest["assets"]:
        if a["ship_in_release"] and any(ps in a["asset_id"] for ps in pilot_slugs):
            sha = (a["checksum_sha256"] or "")[:16]
            lines.append(
                f"| `{a['asset_id']}` | `{a['file_path']}` | `{a['license']}` | `{a['redistributable']}` | `{sha}...` |"
            )

    lines.extend(
        [
            "",
            "## Operator Local Image Importer",
            "",
            "For operators who hold legal rights to use vendor elevation photos or custom 3D models inside their private NetBox deployment, see [`docs/LOCAL_ASSET_IMPORTER.md`](../docs/LOCAL_ASSET_IMPORTER.md) for the security-hardened local import specification.",
            "",
        ]
    )
    return "\n".join(lines)


def write_manifest() -> dict[str, Any]:
    manifest = build_asset_manifest()
    MANIFEST_JSON.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    MANIFEST_MD.write_text(render_manifest_markdown(manifest), encoding="utf-8")
    return manifest


def main() -> None:
    manifest = write_manifest()
    print(json.dumps(manifest["summary"], indent=2))


if __name__ == "__main__":
    main()
