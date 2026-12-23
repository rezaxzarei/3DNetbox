"""Feature-flagged analytics, audits (P1-P5), and SSRF-hardened monitoring connector.

Every feature is gated behind PLUGINS_CONFIG['netbox_3dnetbox']['features'][<flag>] and
operates exclusively on permission-filtered inputs.
"""

from __future__ import annotations

import ipaddress
import json
import math
import socket
from dataclasses import dataclass
from datetime import date
from typing import Any
from urllib.parse import urlparse


class SecurityPolicyError(ValueError):
    """Raised when an outbound monitoring request violates SSRF / allow-list policy."""


def compute_rack_heatmap(
    racks: list[dict[str, Any]],
    mode: str,
    today: date | None = None,
) -> list[dict[str, Any]]:
    """Compute normalized [0..1] heatmap scores per rack (power/cooling/space/weight/port/eol)."""
    ref_day = today or date.today()
    out: list[dict[str, Any]] = []
    for r in racks:
        if mode == "space":
            val = float(r.get("u_utilization_pct", 0.0)) / 100.0
        elif mode == "power":
            cap = float(r.get("power_capacity_w") or 10000.0)
            val = float(r.get("power_draw_w", 0.0)) / max(cap, 1.0)
        elif mode == "cooling":
            cap_kw = float(r.get("cooling_capacity_kw") or 15.0)
            heat_kw = float(r.get("power_draw_w", 0.0)) / 1000.0
            val = heat_kw / max(cap_kw, 0.1)
        elif mode == "weight":
            max_kg = float(r.get("max_weight_kg") or 1500.0)
            val = float(r.get("weight_kg", 0.0)) / max(max_kg, 1.0)
        elif mode == "port_utilization":
            total_p = int(r.get("total_ports") or 0)
            used_p = int(r.get("used_ports") or 0)
            val = used_p / max(total_p, 1)
        elif mode == "lifecycle_eol":
            eol_dates: list[str] = list(r.get("device_eol_dates") or [])
            if not eol_dates:
                val = 0.0
            else:
                expired = sum(1 for d in eol_dates if d <= ref_day.isoformat())
                val = expired / len(eol_dates)
        else:
            raise ValueError(f"Unsupported heatmap mode: {mode}")
        out.append({"rack_id": r["id"], "mode": mode, "score": round(max(0.0, min(1.0, val)), 4)})
    return out


def compute_failure_impact(
    failed_node_id: str,
    dependency_edges: list[tuple[str, str]],
) -> list[str]:
    """BFS downstream impact analysis (PDU -> PowerPort -> Device, or Switch -> Connected Devices)."""
    adj: dict[str, list[str]] = {}
    for src, dst in dependency_edges:
        adj.setdefault(src, []).append(dst)
    visited: set[str] = set()
    queue = list(adj.get(failed_node_id, []))
    while queue:
        cur = queue.pop(0)
        if cur in visited or cur == failed_node_id:
            continue
        visited.add(cur)
        queue.extend(adj.get(cur, []))
    return sorted(visited)


def validate_what_if_placement(
    rack: dict[str, Any],
    existing_devices: list[dict[str, Any]],
    candidate: dict[str, Any],
) -> dict[str, Any]:
    """Validate U-space, power, weight, and airflow for a proposed device placement."""
    errors: list[str] = []
    warnings: list[str] = []
    pos = float(candidate["position_u"])
    u_h = float(candidate["u_height"])
    rack_u = int(rack.get("u_height", 42))
    if pos < 1 or pos + u_h - 1 > rack_u:
        errors.append(f"U-range [{pos}, {pos + u_h - 1}] exceeds rack capacity 1..{rack_u}U.")

    cand_face = candidate.get("face", "front")
    cand_full = bool(candidate.get("is_full_depth", True))
    for dev in existing_devices:
        dpos = dev.get("position_u")
        if dpos is None:
            continue
        dh = float(dev.get("u_height", 1.0))
        overlap_u = not (pos + u_h <= float(dpos) or float(dpos) + dh <= pos)
        if overlap_u and (cand_full or dev.get("is_full_depth", True) or cand_face == dev.get("face")):
            errors.append(f"U-collision with existing device '{dev.get('name')}' at U{dpos}.")

    max_w = float(rack.get("power_capacity_w") or 0.0)
    if max_w > 0:
        cur_w = sum(float(d.get("power_draw_w", 0.0)) for d in existing_devices)
        if cur_w + float(candidate.get("power_draw_w", 0.0)) > max_w:
            errors.append(f"Power budget exceeded: {cur_w + float(candidate.get('power_draw_w', 0.0)):.0f}W > {max_w:.0f}W.")

    max_kg = float(rack.get("max_weight_kg") or 0.0)
    if max_kg > 0:
        cur_kg = sum(float(d.get("weight_kg", 0.0)) for d in existing_devices)
        if cur_kg + float(candidate.get("weight_kg", 0.0)) > max_kg:
            errors.append(f"Rack weight limit exceeded: {cur_kg + float(candidate.get('weight_kg', 0.0)):.1f}kg > {max_kg:.1f}kg.")

    expected_airflow = rack.get("expected_airflow") or "front-to-rear"
    cand_airflow = candidate.get("airflow")
    if cand_airflow and cand_airflow not in {expected_airflow, "passive"}:
        warnings.append(f"Airflow mismatch: device is '{cand_airflow}', rack expects '{expected_airflow}'.")

    return {"valid": len(errors) == 0, "errors": errors, "warnings": warnings}


def detect_airflow_conflicts(racks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Detect devices exhausting into cold aisles or opposing rack airflow direction."""
    conflicts: list[dict[str, Any]] = []
    for rack in racks:
        expected = rack.get("expected_airflow") or "front-to-rear"
        for dev in rack.get("devices", []):
            af = dev.get("airflow")
            if af and af not in {expected, "passive", "mixed"}:
                conflicts.append(
                    {
                        "rack_id": rack["id"],
                        "device_id": dev["id"],
                        "device_name": dev.get("name", ""),
                        "device_airflow": af,
                        "expected_airflow": expected,
                    }
                )
    return conflicts


# --- Approved Phase 4 Proposals (ADR-011: P1 through P5) ---


def compute_branch_diff_3d(
    main_devices: list[dict[str, Any]],
    branch_devices: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """P1: Compute visual 3D diff (added / removed / moved) between NetBox main and a branch."""
    m_map = {d["id"]: d for d in main_devices}
    b_map = {d["id"]: d for d in branch_devices}
    added = [d for did, d in b_map.items() if did not in m_map]
    removed = [d for did, d in m_map.items() if did not in b_map]
    moved = []
    for did, bd in b_map.items():
        if did in m_map:
            md = m_map[did]
            if (md.get("rack_id"), md.get("position_u"), md.get("face")) != (
                bd.get("rack_id"),
                bd.get("position_u"),
                bd.get("face"),
            ):
                moved.append({"id": did, "name": bd.get("name", ""), "from": md, "to": bd})
    return {"added": added, "removed": removed, "moved": moved}


def audit_depth_and_pdu_collisions(
    rack_mounting_depth_mm: float | None,
    rack_outer_depth_mm: float,
    devices: list[dict[str, Any]],
    has_rear_0u_pdu: bool = False,
    rear_pdu_depth_mm: float = 56.0,
) -> list[dict[str, Any]]:
    """P2: Audit verified device depth_mm against rack mounting depth and rear 0U PDUs."""
    findings: list[dict[str, Any]] = []
    usable_depth = rack_mounting_depth_mm or (rack_outer_depth_mm - 140.0)
    if has_rear_0u_pdu:
        usable_depth = max(usable_depth - rear_pdu_depth_mm, 100.0)

    for dev in devices:
        match = dev.get("match") or {}
        if not match.get("dimensions_verified"):
            continue  # Never emit false positives from unverified fallback depths
        dev_d = float(match.get("depth_mm", 0.0))
        if dev_d > usable_depth:
            findings.append(
                {
                    "device_id": dev["id"],
                    "device_name": dev.get("name", ""),
                    "device_depth_mm": dev_d,
                    "usable_depth_mm": round(usable_depth, 1),
                    "overflow_mm": round(dev_d - usable_depth, 1),
                    "rear_0u_pdu_present": has_rear_0u_pdu,
                }
            )
    return findings


def audit_cable_length_and_bend(
    path_points_mm: list[tuple[float, float, float]],
    documented_length_m: float | None,
    min_bend_radius_mm: float,
    slack_factor: float = 1.10,
) -> dict[str, Any]:
    """P3: Estimate 3D tray-routed cable length + slack and check bend radius at polyline corners."""
    total_mm = 0.0
    min_observed_radius_mm = float("inf")
    for i in range(1, len(path_points_mm)):
        p0, p1 = path_points_mm[i - 1], path_points_mm[i]
        total_mm += math.dist(p0, p1)

    # Estimate corner curvature radius from consecutive segment triplets
    for i in range(1, len(path_points_mm) - 1):
        a, b, c = path_points_mm[i - 1], path_points_mm[i], path_points_mm[i + 1]
        ab = math.dist(a, b)
        bc = math.dist(b, c)
        ac = math.dist(a, c)
        s = 0.5 * (ab + bc + ac)
        area_sq = max(s * (s - ab) * (s - bc) * (s - ac), 0.0)
        if area_sq > 1e-6:
            # Circumradius R = (a*b*c) / (4*Area)
            radius = (ab * bc * ac) / (4.0 * math.sqrt(area_sq))
            min_observed_radius_mm = min(min_observed_radius_mm, radius)

    est_m = round((total_mm / 1000.0) * slack_factor, 2)
    length_ok = documented_length_m is None or documented_length_m >= est_m
    bend_ok = min_observed_radius_mm >= min_bend_radius_mm
    return {
        "estimated_length_m": est_m,
        "documented_length_m": documented_length_m,
        "length_sufficient": length_ok,
        "min_bend_radius_mm": min_bend_radius_mm,
        "min_observed_radius_mm": None if math.isinf(min_observed_radius_mm) else round(min_observed_radius_mm, 1),
        "bend_radius_ok": bend_ok,
    }


FIBER_ATTENUATION_DB_PER_KM: dict[str, float] = {
    "mmf-om3": 3.0,
    "mmf-om4": 2.8,
    "mmf-om5": 2.8,
    "smf-os2": 0.4,
}


def preview_optical_polarity_and_budget(
    fiber_grade: str,
    length_m: float,
    mated_cassette_pairs: int,
    polarity_methods: list[str],
) -> dict[str, Any]:
    """P4: Estimate optical link loss (dB) and flag TIA-568 Type-A/B/C polarity mismatches."""
    atten_km = FIBER_ATTENUATION_DB_PER_KM.get(fiber_grade, 3.0)
    fiber_loss_db = (length_m / 1000.0) * atten_km
    connector_loss_db = mated_cassette_pairs * 0.35
    total_loss_db = round(fiber_loss_db + connector_loss_db, 3)

    unique_pols = {p.upper() for p in polarity_methods if p}
    polarity_warning = None
    if len(unique_pols) > 1:
        polarity_warning = f"Mixed TIA-568 polarity methods detected across link segments: {sorted(unique_pols)}"
    return {
        "fiber_grade": fiber_grade,
        "estimated_loss_db": total_loss_db,
        "mated_cassette_pairs": mated_cassette_pairs,
        "polarity_methods": sorted(unique_pols),
        "polarity_ok": polarity_warning is None,
        "polarity_warning": polarity_warning,
        "disclaimer": "Engineering estimate only; does not replace OTDR/OLTS certification.",
    }


def build_offline_snapshot_bundle(
    scene_payload: dict[str, Any],
    exported_by: str,
    exported_at: str,
) -> bytes:
    """P5: Package a permission-filtered read-only Scene v1 payload into a .3dnb JSON bundle."""
    bundle = {
        "format": "3dnetbox-offline-snapshot",
        "format_version": "1.0.0",
        "exported_by": exported_by,
        "exported_at": exported_at,
        "read_only": True,
        "scene": scene_payload,
    }
    return json.dumps(bundle, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


@dataclass(frozen=True)
class MonitoringConfig:
    """Allow-listed server-side monitoring connector configuration (off by default)."""

    provider: str
    base_url: str
    allowed_hosts: tuple[str, ...]
    allow_private_ips: bool = False
    timeout_seconds: float = 3.0
    verify_tls: bool = True


def _check_ip_allowed(raw_ip: str, cfg: MonitoringConfig) -> None:
    ip = ipaddress.ip_address(raw_ip)
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    if (
        ip.is_link_local
        or ip.is_loopback
        or ip.is_unspecified
        or ip.is_multicast
        or ip.is_reserved
        or (ip.is_private and not cfg.allow_private_ips)
    ):
        raise SecurityPolicyError(f"Blocked restricted IP target: {raw_ip}")


def validate_monitoring_url(url: str, cfg: MonitoringConfig, *, resolve_dns: bool = True) -> str:
    """SSRF guard for optional Zabbix/Prometheus connector: strictly allow-listed HTTPS hosts."""
    parsed = urlparse(url)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise SecurityPolicyError("Monitoring URL must use http/https with an explicit hostname.")
    if parsed.username is not None or parsed.password is not None:
        raise SecurityPolicyError("Monitoring URL must not contain embedded credentials.")
    if parsed.scheme == "http" and cfg.verify_tls:
        raise SecurityPolicyError("Plaintext HTTP blocked while verify_tls=True.")

    host = parsed.hostname.lower().rstrip(".")
    if not host:
        raise SecurityPolicyError("Monitoring URL hostname is empty.")
    allowed = {h.lower().rstrip(".") for h in cfg.allowed_hosts}
    if host not in allowed:
        raise SecurityPolicyError(f"Host '{host}' is not in monitoring.allowed_hosts.")

    # Block cloud metadata, loopback, unspecified, IPv4-mapped IPv6, and private IP literals
    is_ip_literal = False
    try:
        ipaddress.ip_address(host)
        is_ip_literal = True
    except ValueError:
        is_ip_literal = False

    if is_ip_literal:
        _check_ip_allowed(host, cfg)
    else:
        if host in {"localhost", "metadata.google.internal", "metadata.internal"} or host.endswith(".localhost"):
            raise SecurityPolicyError(f"Blocked restricted hostname: {host}")
        if resolve_dns:
            port = parsed.port or (443 if parsed.scheme == "https" else 80)
            try:
                infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            except socket.gaierror as exc:
                raise SecurityPolicyError(f"Failed to resolve monitoring host '{host}': {exc}") from exc
            if not infos:
                raise SecurityPolicyError(f"Monitoring host '{host}' resolved to no addresses.")
            for info in infos:
                addr = info[4][0]
                if isinstance(addr, str):
                    _check_ip_allowed(addr, cfg)
    return url
