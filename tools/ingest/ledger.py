"""Deterministic Coverage Ledger generator (catalog/coverage_ledger.json & COVERAGE_LEDGER.md)."""

from __future__ import annotations

import collections
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
VENDORS_DIR = REPO_ROOT / "catalog" / "vendors"
STANDARDS_DIR = REPO_ROOT / "catalog" / "standards"
LEDGER_JSON = REPO_ROOT / "catalog" / "coverage_ledger.json"
LEDGER_MD = REPO_ROOT / "catalog" / "COVERAGE_LEDGER.md"


def build_ledger(
    vendors_dir: Path = VENDORS_DIR,
    standards_dir: Path = STANDARDS_DIR,
) -> dict[str, Any]:
    """Compute exact coverage metrics per vendor, family, and standards domain."""
    generated_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    vendor_rows: list[dict[str, Any]] = []
    totals = collections.Counter[str]()

    for vfile in sorted(vendors_dir.glob("*.json")):
        doc = json.loads(vfile.read_text(encoding="utf-8"))
        devices = doc.get("devices", [])
        modules = doc.get("modules", [])
        racks = doc.get("racks", [])
        mbts = doc.get("module_bay_types", [])

        dims_verified = sum(1 for d in devices if d["dimensions_mm"]["status"] == "verified")
        dims_partial = sum(1 for d in devices if d["dimensions_mm"]["status"] == "partial")
        racks_dims_verified = sum(1 for r in racks if r["dimensions_mm"]["status"] in {"verified", "partial"})
        with_upstream_img = sum(
            1
            for d in devices
            if d.get("upstream_image_refs", {}).get("front") or d.get("upstream_image_refs", {}).get("rear")
        )
        tiers = collections.Counter[str]()
        families: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
        lifecycle_counts = collections.Counter[str]()

        for d in devices:
            tiers[d["fidelity_tier"]] += 1
            lifecycle_counts[d["lifecycle"]["status"]] += 1
            fam = families[d["family"]]
            fam["found"] += 1
            if d["dimensions_mm"]["status"] == "verified":
                fam["dims_verified"] += 1
            if d.get("upstream_image_refs", {}).get("front") or d.get("upstream_image_refs", {}).get("rear"):
                fam["upstream_img_ref"] += 1
            fam[f"tier_{d['fidelity_tier']}"] += 1

        for m in modules:
            tiers[m["fidelity_tier"]] += 1
        for r in racks:
            tiers[r["fidelity_tier"]] += 1

        top_families = [
            {"family": fam_name, **dict(cnt)}
            for fam_name, cnt in sorted(families.items(), key=lambda kv: (-kv[1]["found"], kv[0]))[:12]
        ]

        row = {
            "vendor": doc["vendor"],
            "vendor_slug": doc["vendor_slug"],
            "devices_found": len(devices),
            "modules_found": len(modules),
            "racks_found": len(racks),
            "module_bay_types_found": len(mbts),
            "devices_dims_verified": dims_verified,
            "devices_dims_partial": dims_partial,
            "racks_dims_verified": racks_dims_verified,
            "devices_with_upstream_img_ref_non_redistributable": with_upstream_img,
            "lifecycle": dict(lifecycle_counts),
            "tiers": {t: tiers[t] for t in ("T0", "T1", "T2", "T3")},
            "top_families": top_families,
            "sources_checked": doc.get("sources_checked", []),
            "known_gaps": doc.get("known_gaps", []),
        }
        vendor_rows.append(row)

        totals["vendors"] += 1
        totals["devices"] += len(devices)
        totals["modules"] += len(modules)
        totals["racks"] += len(racks)
        totals["module_bay_types"] += len(mbts)
        totals["devices_dims_verified"] += dims_verified
        totals["racks_dims_verified"] += racks_dims_verified
        totals["upstream_img_refs"] += with_upstream_img
        for t in ("T0", "T1", "T2", "T3"):
            totals[f"tier_{t}"] += tiers[t]

    standards_summary: list[dict[str, Any]] = []
    if standards_dir.is_dir():
        for sfile in sorted(standards_dir.glob("*.json")):
            sdoc = json.loads(sfile.read_text(encoding="utf-8"))
            entries = sdoc.get("entries", [])
            cats = collections.Counter(e["category"] for e in entries)
            standards_summary.append(
                {
                    "domain": sdoc["domain"],
                    "file": sfile.name,
                    "entries_count": len(entries),
                    "categories": dict(sorted(cats.items())),
                    "sources_checked": sdoc.get("sources_checked", []),
                }
            )
            totals["standards_entries"] += len(entries)

    return {
        "schema_version": "1.0.0",
        "generated_at": generated_at,
        "totals": dict(totals),
        "vendors": vendor_rows,
        "standards": standards_summary,
    }


def render_markdown(ledger: dict[str, Any]) -> str:
    """Render human-readable COVERAGE_LEDGER.md."""
    t = ledger["totals"]
    lines = [
        "# 3DNetbox — Phase 1 Catalog Coverage Ledger",
        "",
        f"**Generated:** `{ledger['generated_at']}`",
        "",
        "> **Completeness Disclaimer (Non-Negotiable #3):** This catalog is **not** claimed to be exhaustive across all hardware ever manufactured. All counts below reflect measured coverage against named, verifiable sources, with explicit known gaps listed per vendor.",
        "",
        "## Aggregate Summary",
        "",
        "| Metric | Measured Count |",
        "|---|---:|",
        f"| Vendors cataloged | **{t.get('vendors', 0)}** |",
        f"| Hardware devices | **{t.get('devices', 0):,}** |",
        f"| Hardware modules (line cards, PSUs, cassettes, NICs, etc.) | **{t.get('modules', 0):,}** |",
        f"| Rack types | **{t.get('racks', 0):,}** |",
        f"| Module bay types | **{t.get('module_bay_types', 0):,}** |",
        f"| Standards / passive / cable / transceiver / facility entries | **{t.get('standards_entries', 0):,}** |",
        f"| Devices with verified mm dimensions (HxWxD) | **{t.get('devices_dims_verified', 0):,}** |",
        f"| Racks with verified/partial mm dimensions | **{t.get('racks_dims_verified', 0):,}** |",
        f"| Devices with upstream image ref (marked `redistributable: unknown` / NOT shipped) | **{t.get('upstream_img_refs', 0):,}** |",
        f"| 3D Tier assignment (T0 / T1 / T2 / T3) | `{t.get('tier_T0', 0):,}` / `{t.get('tier_T1', 0):,}` / `{t.get('tier_T2', 0):,}` / `{t.get('tier_T3', 0):,}` |",
        "",
        "## Per-Vendor Coverage Table",
        "",
        "| Vendor | Devices | Modules | Racks | Dims Verified (Dev / Rack) | Upstream Img Refs (Non-Redist.) | Tiers (T0/T1/T2/T3) | Sources Checked |",
        "|---|---:|---:|---:|---:|---:|---|---:|",
    ]
    for v in ledger["vendors"]:
        tr = v["tiers"]
        lines.append(
            f"| **{v['vendor']}** (`{v['vendor_slug']}`) | {v['devices_found']} | {v['modules_found']} | "
            f"{v['racks_found']} | {v['devices_dims_verified']} / {v['racks_dims_verified']} | "
            f"{v['devices_with_upstream_img_ref_non_redistributable']} | "
            f"`{tr['T0']}/{tr['T1']}/{tr['T2']}/{tr['T3']}` | {len(v['sources_checked'])} |"
        )

    lines.extend(["", "## Standards, Passive, Cables, Transceivers, Power & Facility Catalogs", ""])
    if ledger["standards"]:
        lines.append("| Domain | File | Entries | Categories |")
        lines.append("|---|---|---:|---|")
        for s in ledger["standards"]:
            cat_str = ", ".join(f"{k} ({cnt})" for k, cnt in s["categories"].items())
            lines.append(f"| `{s['domain']}` | `catalog/standards/{s['file']}` | {s['entries_count']} | {cat_str} |")
    else:
        lines.append("_Pending standards catalog generation._")

    lines.extend(["", "## Per-Vendor Top Families, Sources & Known Gaps", ""])
    for v in ledger["vendors"]:
        lines.append(f"### {v['vendor']} (`{v['vendor_slug']}`)")
        if v["top_families"]:
            fams = ", ".join(
                f"{f['family']} ({f['found']}, {f.get('dims_verified', 0)} mm-verified)" for f in v["top_families"][:8]
            )
            lines.append(f"- **Top families:** {fams}")
        srcs = "; ".join(f"{s['name']} [{s['access_status']}]" for s in v["sources_checked"])
        lines.append(f"- **Sources checked:** {srcs}")
        if v["known_gaps"]:
            for gap in v["known_gaps"]:
                lines.append(f"- **Gap:** {gap}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_ledger() -> dict[str, Any]:
    """Generate and save both JSON and Markdown coverage ledgers."""
    ledger = build_ledger()
    LEDGER_JSON.write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    LEDGER_MD.write_text(render_markdown(ledger), encoding="utf-8")
    return ledger


def main() -> None:
    ledger = write_ledger()
    print(json.dumps(ledger["totals"], indent=2))


if __name__ == "__main__":
    main()
