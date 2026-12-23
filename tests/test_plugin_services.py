"""Unit, security, permission-matrix, upload-fuzz, and analytics tests for netbox_3dnetbox."""

from __future__ import annotations

import json
import struct
from datetime import date
from pathlib import Path

import pytest

from netbox_3dnetbox import DEFAULT_PLUGIN_SETTINGS, ThreeDNetboxConfig
from netbox_3dnetbox.services.analytics import (
    MonitoringConfig,
    SecurityPolicyError,
    audit_cable_length_and_bend,
    audit_depth_and_pdu_collisions,
    build_offline_snapshot_bundle,
    compute_branch_diff_3d,
    compute_failure_impact,
    compute_rack_heatmap,
    detect_airflow_conflicts,
    preview_optical_polarity_and_budget,
    validate_monitoring_url,
    validate_what_if_placement,
)
from netbox_3dnetbox.services.floorplan_importer import parse_floorplan_canvas_json
from netbox_3dnetbox.services.matching import CatalogMatcher
from netbox_3dnetbox.services.scene_builder import (
    build_rack_scene,
    build_synthetic_room_scene,
    redact_cable_trace,
)
from netbox_3dnetbox.services.upload_security import AssetUploadError, validate_uploaded_asset

CATALOG_ROOT = Path(__file__).resolve().parents[1] / "catalog"


@pytest.fixture(scope="module")
def matcher() -> CatalogMatcher:
    return CatalogMatcher(CATALOG_ROOT)


def test_plugin_config_metadata_and_feature_flags() -> None:
    assert ThreeDNetboxConfig.name == "netbox_3dnetbox"
    assert ThreeDNetboxConfig.min_version == "4.7.0"
    assert ThreeDNetboxConfig.max_version == "4.7.99"
    # All later & proposed features default to False until explicitly enabled
    for feat, enabled in DEFAULT_PLUGIN_SETTINGS["features"].items():
        assert enabled is False, f"Feature {feat} must default to False"


def test_four_step_model_matching_pipeline(matcher: CatalogMatcher) -> None:
    # 1. Exact slug match (Pilot #1)
    m1 = matcher.match(slug="dell-poweredge-r760", part_number=None, u_height=2.0)
    assert m1.match_method == "slug"
    assert m1.fidelity_tier == "T3"
    assert m1.dimensions_verified is True
    assert m1.lod0_glb_path is not None and m1.lod0_glb_path.endswith("dell-poweredge-r760.glb")

    # 2. Part number match when slug differs
    m2 = matcher.match(slug="custom-local-slug", part_number="FG-200F", u_height=1.0)
    assert m2.match_method == "part_number"
    assert m2.catalog_slug == "fortinet-fg-200f"

    # 3. Manual override when neither slug nor part number matches
    m3 = matcher.match(
        slug="unknown-vendor-box",
        part_number="NOPE-999",
        u_height=2.0,
        manual_override={"lod0_glb_path": "local/custom.glb", "fidelity_tier": "T2"},
    )
    assert m3.match_method == "manual_override"
    assert m3.lod0_glb_path == "local/custom.glb"

    # 4. Dimension-based T0 fallback (nothing ever renders missing)
    m4 = matcher.match(slug="nonexistent-device", part_number=None, u_height=4.0, is_full_depth=False)
    assert m4.match_method == "dimension_fallback"
    assert m4.fidelity_tier == "T0"
    assert m4.height_mm == pytest.approx(4 * 44.45, abs=0.1)
    assert m4.depth_mm == 350.0


def test_upload_security_rejects_svg_external_uri_glb_and_png_bomb() -> None:
    # 1. Reject raw SVG (XSS/XXE vector)
    with pytest.raises(AssetUploadError, match="SVG"):
        validate_uploaded_asset(b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>', "x.svg")

    # 2. Reject GLB with external URI (SSRF/tracking vector)
    bad_json = json.dumps({"asset": {"version": "2.0"}, "buffers": [{"uri": "https://evil.test/x.bin"}]}).encode()
    pad = (4 - len(bad_json) % 4) % 4
    jchunk = bad_json + b" " * pad
    bad_glb = struct.pack("<IIIII", 0x46546C67, 2, 20 + len(jchunk), len(jchunk), 0x4E4F534A) + jchunk
    with pytest.raises(AssetUploadError, match="forbidden external/data"):
        validate_uploaded_asset(bad_glb, "../../etc/passwd.glb")

    # 3. Reject PNG decompression bomb (>4096x4096), JPEG HTML polyglot, and truncated JPEG bomb
    bomb_png = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", 20000, 20000) + b"\x00" * 16
    with pytest.raises(AssetUploadError):
        validate_uploaded_asset(bomb_png, "bomb.png")
    with pytest.raises(AssetUploadError):
        validate_uploaded_asset(b"\xff\xd8\xff<html><script>alert(1)</script></html>", "polyglot.jpg")
    with pytest.raises(AssetUploadError):
        validate_uploaded_asset(
            b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xc0\x00\x11\x08\xff\xff\xff\xff\x03",
            "bomb.jpg",
        )

    # 3b. Reject 45M-triangle node-instanced GLB, negative indices, and malformed buffers
    inst_gltf = {
        "asset": {"version": "2.0"},
        "accessors": [{"count": 270000}],
        "meshes": [{"primitives": [{"indices": 0, "attributes": {"POSITION": 0}}]}],
        "nodes": [{"mesh": 0} for _ in range(500)],
    }
    jb = json.dumps(inst_gltf).encode()
    jb += b" " * ((4 - len(jb) % 4) % 4)
    with pytest.raises(AssetUploadError, match="rendered triangle count"):
        validate_uploaded_asset(struct.pack("<IIIII", 0x46546C67, 2, 20 + len(jb), len(jb), 0x4E4F534A) + jb)

    for bad_obj in (
        {"asset": {"version": "2.0"}, "accessors": [{"count": 3}], "meshes": [{"primitives": [{"indices": -1}]}]},
        {"asset": {"version": "2.0"}, "accessors": [{"count": 3}], "meshes": [{"primitives": [{"indices": -2}]}]},
        {"asset": {"version": "2.0"}, "buffers": 123},
    ):
        bb = json.dumps(bad_obj).encode()
        bb += b" " * ((4 - len(bb) % 4) % 4)
        with pytest.raises(AssetUploadError):
            validate_uploaded_asset(struct.pack("<IIIII", 0x46546C67, 2, 20 + len(bb), len(bb), 0x4E4F534A) + bb)

    # 3c. Reject GLB with unvalidated trailing 3rd chunk (polyglot)
    ok_j = b'{"asset":{"version":"2.0"}} '
    ok_b = b"\x00\x00\x00\x00"
    extra = b"XXXXABCD"
    poly_glb = (
        struct.pack("<IIIII", 0x46546C67, 2, 20 + len(ok_j) + 8 + len(ok_b) + len(extra), len(ok_j), 0x4E4F534A)
        + ok_j
        + struct.pack("<II", len(ok_b), 0x004E4942)
        + ok_b
        + extra
    )
    with pytest.raises(AssetUploadError, match="trailing-data"):
        validate_uploaded_asset(poly_glb, "poly.glb")

    # 4. Accept real valid pilot GLB and strip path traversal from filename
    pilot_glb = (CATALOG_ROOT / "assets" / "models" / "pilots" / "fortinet-fg-200f.glb").read_bytes()
    res = validate_uploaded_asset(pilot_glb, "../../evil/../../../traversal.glb")
    assert res.kind == "local_glb"
    assert ".." not in res.storage_relpath
    assert res.storage_relpath.startswith("3dnetbox/local_assets/")
    assert res.triangle_count > 0
    assert len(res.sanitized_bytes) == res.size_bytes


def test_permission_matrix_and_cable_trace_redaction(matcher: CatalogMatcher) -> None:
    # Restricted user can view device 10 and cable 100, CANNOT view hidden device 99 (patch panel)
    rack = {
        "id": 1,
        "name": "R01-A",
        "rack_type": {"slug": "apc-ar3100", "u_height": 42, "outer_height": 1991, "outer_width": 600, "outer_depth": 1070, "outer_unit": "mm"},
    }
    visible_devices = [
        {
            "id": 10,
            "name": "srv-web-01",
            "position": 10,
            "power_draw_w": 350,
            "weight_kg": 25.1,
            "device_type": {"slug": "dell-poweredge-r760", "manufacturer": "Dell", "model": "PowerEdge R760", "u_height": 2, "is_full_depth": True},
        }
    ]
    scene = build_rack_scene(rack, visible_devices, [], matcher)
    # Summary counts reflect ONLY visible devices (zero leakage of hidden devices)
    assert scene["rack"]["summary"]["visible_device_count"] == 1
    assert scene["rack"]["summary"]["used_u"] == 2.0

    # Cable trace redaction: hop 1 is unauthorized secret patch panel -> must redact all metadata
    raw_hops = [
        {"object_type": "dcim.device", "object_id": 10, "name": "srv-web-01", "rack_id": 1, "rack_name": "R01-A", "port_name": "Gig-E 1"},
        {"object_type": "dcim.device", "object_id": 99, "name": "SECRET-CRYPTO-PANEL", "rack_id": 2, "rack_name": "VAULT-R99", "port_name": "01"},
        {"object_type": "dcim.device", "object_id": 10, "name": "srv-web-01", "rack_id": 1, "rack_name": "R01-A", "port_name": "Gig-E 2"},
    ]
    traced = redact_cable_trace(raw_hops, lambda otype, oid: not (otype == "dcim.device" and oid == 99))
    assert traced["redacted_hop_count"] == 1
    assert traced["hops"][1] == {"hop_index": 1, "redacted": True, "reason": "permission_denied"}
    assert "SECRET-CRYPTO-PANEL" not in json.dumps(traced)
    assert "VAULT-R99" not in json.dumps(traced)


def test_analytics_and_p1_to_p5_features(matcher: CatalogMatcher) -> None:
    # Heatmaps (space, power, cooling, weight, port, lifecycle_eol)
    racks = [
        {"id": 1, "u_utilization_pct": 50.0, "power_draw_w": 5000.0, "power_capacity_w": 10000.0, "cooling_capacity_kw": 10.0, "weight_kg": 750.0, "max_weight_kg": 1500.0, "total_ports": 48, "used_ports": 24, "device_eol_dates": ["2025-01-01", "2030-01-01"]}
    ]
    for mode in ("space", "power", "cooling", "weight", "port_utilization", "lifecycle_eol"):
        hm = compute_rack_heatmap(racks, mode, today=date(2026, 12, 22))
        assert hm[0]["score"] == pytest.approx(0.5, abs=0.01)

    # Failure impact BFS
    impacted = compute_failure_impact("pdu-1", [("pdu-1", "srv-1"), ("srv-1", "vm-1"), ("pdu-2", "srv-2")])
    assert impacted == ["srv-1", "vm-1"]

    # What-if placement validation & airflow conflicts
    res = validate_what_if_placement(
        {"u_height": 42, "power_capacity_w": 5000, "max_weight_kg": 1000, "expected_airflow": "front-to-rear"},
        [{"name": "existing", "position_u": 10, "u_height": 2, "is_full_depth": True, "power_draw_w": 400, "weight_kg": 25}],
        {"position_u": 11, "u_height": 2, "is_full_depth": True, "power_draw_w": 500, "weight_kg": 20, "airflow": "rear-to-front"},
    )
    assert res["valid"] is False
    assert any("U-collision" in e for e in res["errors"])
    assert any("Airflow mismatch" in w for w in res["warnings"])
    assert len(detect_airflow_conflicts([{"id": 1, "expected_airflow": "front-to-rear", "devices": [{"id": 1, "name": "sw1", "airflow": "rear-to-front"}]}])) == 1

    # P1: 3D Branch diff
    diff = compute_branch_diff_3d(
        [{"id": 1, "rack_id": 1, "position_u": 1, "face": "front"}, {"id": 2, "rack_id": 1, "position_u": 5, "face": "front"}],
        [{"id": 1, "rack_id": 1, "position_u": 3, "face": "front"}, {"id": 3, "rack_id": 1, "position_u": 10, "face": "front"}],
    )
    assert [d["id"] for d in diff["added"]] == [3]
    assert [d["id"] for d in diff["removed"]] == [2]
    assert [d["id"] for d in diff["moved"]] == [1]

    # P2: Depth & Rear-PDU collision audit
    r760_match = matcher.match(slug="dell-poweredge-r760", u_height=2.0)
    collisions = audit_depth_and_pdu_collisions(
        rack_mounting_depth_mm=750.0,
        rack_outer_depth_mm=900.0,
        devices=[{"id": 1, "name": "r760", "match": {"depth_mm": r760_match.depth_mm, "dimensions_verified": True}}],
        has_rear_0u_pdu=True,
    )
    assert len(collisions) == 1 and collisions[0]["overflow_mm"] > 0

    # P3: Cable length & bend radius audit
    cab_audit = audit_cable_length_and_bend([(0, 0, 0), (1000, 0, 0), (1000, 1000, 0)], documented_length_m=1.5, min_bend_radius_mm=50.0)
    assert cab_audit["length_sufficient"] is False
    assert cab_audit["estimated_length_m"] == 2.2

    # P4: Optical polarity & link budget
    opt = preview_optical_polarity_and_budget("mmf-om4", 100.0, 2, ["A", "B"])
    assert opt["polarity_ok"] is False
    assert opt["estimated_loss_db"] == pytest.approx(0.98, abs=0.01)

    # P5: Offline .3dnb snapshot bundle
    snap = build_offline_snapshot_bundle({"scope": "rack"}, "alice", "2026-12-23T00:00:00Z")
    parsed = json.loads(snap.decode("utf-8"))
    assert parsed["format"] == "3dnetbox-offline-snapshot" and parsed["read_only"] is True

    # Floorplan importer parser (ADR-009)
    coords = parse_floorplan_canvas_json({"objects": [{"left": 100, "top": 250, "angle": 90, "netboxObject": {"type": "rack", "id": 42}}]})
    assert len(coords) == 1 and coords[0].rack_id == 42 and coords[0].rotation_deg == 90

    # SSRF guard on optional monitoring connector (including IPv4-mapped IPv6, 0.0.0.0, trailing dot)
    cfg = MonitoringConfig(provider="prometheus", base_url="https://prom.corp.example", allowed_hosts=("prom.corp.example",))
    assert validate_monitoring_url("https://prom.corp.example/api/v1/query", cfg, resolve_dns=False).startswith("https://")
    with pytest.raises(SecurityPolicyError):
        validate_monitoring_url("http://169.254.169.254/latest/meta-data/", cfg, resolve_dns=False)
    with pytest.raises(SecurityPolicyError):
        validate_monitoring_url("https://evil.example/api", cfg, resolve_dns=False)
    for bad_host in ("::ffff:169.254.169.254", "::ffff:127.0.0.1", "0.0.0.0", "localhost."):  # noqa: S104
        bad_cfg = MonitoringConfig("prometheus", f"https://{bad_host}", (bad_host,), allow_private_ips=True)
        bad_url = f"https://[{bad_host}]/meta" if ":" in bad_host else f"https://{bad_host}/meta"
        with pytest.raises(SecurityPolicyError):
            validate_monitoring_url(bad_url, bad_cfg, resolve_dns=False)

    # Synthetic 200-rack / 5,000-device / 20,000-cable fixture sanity check + Scene v1 JSON Schema check
    room = build_synthetic_room_scene(200, 25, 20_000)
    assert len(room["racks"]) == 200 and len(room["devices"]) == 5000 and len(room["cables"]) == 20_000
    from jsonschema import Draft202012Validator

    scene_schema = json.loads((Path(__file__).resolve().parents[1] / "netbox_3dnetbox" / "schemas" / "scene_v1.json").read_text())
    Draft202012Validator(scene_schema).validate(room)
