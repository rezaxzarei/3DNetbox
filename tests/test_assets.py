"""Tests for Phase 2 asset manifest, procedural faceplates, and release licensing gate."""

from __future__ import annotations

import json
from pathlib import Path

from tools.assets.check_release_assets import check_release_assets


def test_real_release_asset_gate_passes() -> None:
    errors = check_release_assets()
    assert errors == [], f"Release asset gate failed: {errors[:10]}"


def test_release_gate_rejects_untracked_file(tmp_path: Path) -> None:
    assets_dir = tmp_path / "catalog" / "assets"
    assets_dir.mkdir(parents=True)
    (assets_dir / "smuggled_vendor_photo.png").write_bytes(b"\x89PNG\r\n\x1a\nfake")

    manifest = {
        "schema_version": "1.0.0",
        "generated_at": "2026-12-22T00:00:00Z",
        "permitted_release_licenses": ["CC0-1.0"],
        "summary": {
            "total_records": 0,
            "shipped_assets": 0,
            "quarantined_upstream_refs": 0,
            "non_redistributable_vendor_refs": 0,
        },
        "assets": [],
    }
    mpath = tmp_path / "catalog" / "asset_manifest.json"
    mpath.write_text(json.dumps(manifest), encoding="utf-8")

    errors = check_release_assets(manifest_path=mpath, assets_dir=assets_dir, repo_root=tmp_path)
    assert any("Untracked file" in e for e in errors)


def test_release_gate_rejects_unknown_or_proprietary_shipped_asset(tmp_path: Path) -> None:
    assets_dir = tmp_path / "catalog" / "assets"
    assets_dir.mkdir(parents=True)
    f1 = assets_dir / "a.svg"
    f1.write_text("<svg/>", encoding="utf-8")
    f2 = assets_dir / "b.svg"
    f2.write_text("<svg/>", encoding="utf-8")

    manifest = {
        "schema_version": "1.0.0",
        "generated_at": "2026-12-22T00:00:00Z",
        "permitted_release_licenses": ["CC0-1.0"],
        "summary": {
            "total_records": 2,
            "shipped_assets": 2,
            "quarantined_upstream_refs": 0,
            "non_redistributable_vendor_refs": 0,
        },
        "assets": [
            {
                "asset_id": "bad:unknown",
                "catalog_ref": "vendor:x:y",
                "asset_kind": "upstream_elevation_ref",
                "side": "front",
                "file_path": "catalog/assets/a.svg",
                "source": "upstream",
                "source_url": "https://example.com/a",
                "license": "Unknown",
                "author": "Unknown",
                "checksum_sha256": None,
                "redistributable": "unknown",
                "ship_in_release": True,
                "retrieved_at": "2026-12-22",
            },
            {
                "asset_id": "bad:proprietary",
                "catalog_ref": "vendor:x:z",
                "asset_kind": "procedural_faceplate_svg",
                "side": "front",
                "file_path": "catalog/assets/b.svg",
                "source": "vendor",
                "source_url": "https://example.com/b",
                "license": "Proprietary",
                "author": "Vendor",
                "checksum_sha256": "0" * 64,
                "redistributable": "yes",
                "ship_in_release": True,
                "retrieved_at": "2026-12-22",
            },
        ],
    }
    mpath = tmp_path / "catalog" / "asset_manifest.json"
    mpath.write_text(json.dumps(manifest), encoding="utf-8")

    errors = check_release_assets(manifest_path=mpath, assets_dir=assets_dir, repo_root=tmp_path)
    assert any("forbidden when redistributable='unknown'" in e for e in errors)
    assert any("not in permitted_release_licenses" in e for e in errors)


def test_release_gate_rejects_checksum_tampering(tmp_path: Path) -> None:
    assets_dir = tmp_path / "catalog" / "assets"
    assets_dir.mkdir(parents=True)
    f = assets_dir / "tampered.svg"
    f.write_text("<svg>modified</svg>", encoding="utf-8")

    manifest = {
        "schema_version": "1.0.0",
        "generated_at": "2026-12-22T00:00:00Z",
        "permitted_release_licenses": ["CC0-1.0"],
        "summary": {
            "total_records": 1,
            "shipped_assets": 1,
            "quarantined_upstream_refs": 0,
            "non_redistributable_vendor_refs": 0,
        },
        "assets": [
            {
                "asset_id": "proc:tampered",
                "catalog_ref": "vendor:x:t",
                "asset_kind": "procedural_faceplate_svg",
                "side": "front",
                "file_path": "catalog/assets/tampered.svg",
                "source": "3DNetbox",
                "source_url": "urn:3dnetbox:procedural:tampered",
                "license": "CC0-1.0",
                "author": "3DNetbox Project",
                "checksum_sha256": "f" * 64,
                "redistributable": "yes",
                "ship_in_release": True,
                "retrieved_at": "2026-12-22",
            }
        ],
    }
    mpath = tmp_path / "catalog" / "asset_manifest.json"
    mpath.write_text(json.dumps(manifest), encoding="utf-8")

    errors = check_release_assets(manifest_path=mpath, assets_dir=assets_dir, repo_root=tmp_path)
    assert any("SHA-256 mismatch" in e for e in errors)
