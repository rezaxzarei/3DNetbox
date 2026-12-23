"""Tests for Phase 3 parametric GLB generation, security invariants, anchors, and determinism."""

from __future__ import annotations

from pathlib import Path

from tools.generate.glb_validator import inspect_glb
from tools.generate.pilots import MODELS_PILOTS_DIR, PILOT_BUILDERS, build_pilot_1_dell_r760


def test_all_10_pilot_glbs_exist_and_pass_validation() -> None:
    assert len(PILOT_BUILDERS) == 10
    for slug, _ in PILOT_BUILDERS:
        p0 = MODELS_PILOTS_DIR / f"{slug}.glb"
        p2 = MODELS_PILOTS_DIR / f"{slug}.lod2.glb"
        assert p0.is_file(), f"Missing pilot LOD0 GLB: {p0}"
        assert p2.is_file(), f"Missing pilot LOD2 GLB: {p2}"

        r0 = inspect_glb(p0)
        r2 = inspect_glb(p2)
        assert r0["errors"] == [], f"{slug} LOD0 errors: {r0['errors']}"
        assert r2["errors"] == [], f"{slug} LOD2 errors: {r2['errors']}"
        assert r2["triangles"] <= 48, f"{slug} LOD2 too heavy: {r2['triangles']} tris"


def test_pilot_netbox_anchors_and_t3_removable_metadata() -> None:
    r760 = inspect_glb(MODELS_PILOTS_DIR / "dell-poweredge-r760.glb")
    assert r760["port_anchors"] >= 4
    assert r760["bay_anchors"] >= 10
    assert r760["removable_parts"] >= 4

    c9407 = inspect_glb(MODELS_PILOTS_DIR / "cisco-catalyst-9407r.glb")
    assert c9407["port_anchors"] >= 56  # 48 LC-48UX + 8 SUP-2
    assert c9407["bay_anchors"] >= 16

    cp48 = inspect_glb(MODELS_PILOTS_DIR / "panduit-cp48bly.glb")
    assert cp48["port_anchors"] == 96  # 48 front + 48 rear

    ap8858 = inspect_glb(MODELS_PILOTS_DIR / "apc-ap8858.glb")
    assert ap8858["port_anchors"] >= 22  # 20 outlets + inlet + serial

    ar3100 = inspect_glb(MODELS_PILOTS_DIR / "apc-ar3100.glb")
    assert ar3100["bay_anchors"] == 2  # left & right 0U PDU channels
    assert ar3100["removable_parts"] >= 5  # front door, split rear doors, 2 side panels


def test_all_family_and_part_glbs_pass_security_validation() -> None:
    assets_root = Path("catalog/assets")
    glbs = sorted(assets_root.rglob("*.glb"))
    assert len(glbs) >= 400
    for g in glbs:
        res = inspect_glb(g)
        assert res["errors"] == [], f"GLB {g} failed: {res['errors']}"


def test_generator_is_byte_for_byte_deterministic() -> None:
    b1, _ = build_pilot_1_dell_r760()
    b2, _ = build_pilot_1_dell_r760()
    assert b1.to_glb_bytes() == b2.to_glb_bytes()
