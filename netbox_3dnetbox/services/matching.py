"""Deterministic 4-step 3D model matching pipeline.

Deterministic matching order:
1. DeviceType / RackType slug
2. Part number (normalized case-insensitive)
3. Manual override (ModelMapping; or first if force_override=True)
4. Dimension-based T0 fallback (guarantees nothing renders as missing)
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

UNIT_HEIGHT_MM = 44.45
DEFAULT_19_WIDTH_MM = 482.6
DEFAULT_FULL_DEPTH_MM = 700.0
DEFAULT_HALF_DEPTH_MM = 350.0


@dataclass(frozen=True)
class ModelMatchResult:
    """Resolved 3D asset & dimensions with transparent match method for the UI."""

    match_method: str  # slug | part_number | manual_override | dimension_fallback
    catalog_slug: str | None
    fidelity_tier: str
    lod0_glb_path: str | None
    lod2_glb_path: str | None
    front_svg_path: str | None
    rear_svg_path: str | None
    height_mm: float
    width_mm: float
    depth_mm: float
    dimensions_verified: bool


def _norm_part(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"[^a-z0-9]+", "", value.lower())


class CatalogMatcher:
    """Loads bundled catalog metadata once and resolves NetBox types deterministically."""

    def __init__(self, catalog_root: Path) -> None:
        self.catalog_root = catalog_root
        self._by_slug: dict[str, dict[str, Any]] = {}
        self._by_part: dict[str, dict[str, Any]] = {}
        self._glb_by_slug: dict[str, tuple[str | None, str | None]] = {}
        self._svg_by_slug: dict[str, tuple[str | None, str | None]] = {}
        self._load()

    def _load(self) -> None:
        vendors_dir = self.catalog_root / "vendors"
        if vendors_dir.is_dir():
            for vfile in sorted(vendors_dir.glob("*.json")):
                doc = json.loads(vfile.read_text(encoding="utf-8"))
                for section in ("devices", "racks", "modules"):
                    for rec in doc.get(section, []):
                        slug = rec["slug"]
                        self._by_slug[slug] = rec
                        pn = _norm_part(rec.get("part_number"))
                        if pn and pn not in self._by_part:
                            self._by_part[pn] = rec

        # Index shipped GLBs (pilots + families) from catalog/assets or packaged static/netbox_3dnetbox/catalog/assets
        assets_root = self.catalog_root
        if not (assets_root / "assets").is_dir():
            pkg_static = self.catalog_root.parent / "static" / "netbox_3dnetbox" / "catalog"
            if (pkg_static / "assets").is_dir():
                assets_root = pkg_static

        models_dir = assets_root / "assets" / "models"
        if models_dir.is_dir():
            for glb in sorted(models_dir.rglob("*.glb")):
                rel = glb.relative_to(assets_root).as_posix()
                if glb.name.endswith(".lod2.glb"):
                    slug = glb.name[: -len(".lod2.glb")]
                    cur = self._glb_by_slug.get(slug, (None, None))
                    self._glb_by_slug[slug] = (cur[0], rel)
                else:
                    slug = glb.stem
                    cur = self._glb_by_slug.get(slug, (None, None))
                    self._glb_by_slug[slug] = (rel, cur[1])

        # Index shipped CC0-1.0 SVG faceplates
        fp_dir = assets_root / "assets" / "faceplates"
        if fp_dir.is_dir():
            for svg in sorted(fp_dir.rglob("*.svg")):
                rel = svg.relative_to(assets_root).as_posix()
                if svg.name.endswith(".front.svg"):
                    slug = svg.name[: -len(".front.svg")]
                    cur = self._svg_by_slug.get(slug, (None, None))
                    self._svg_by_slug[slug] = (rel, cur[1])
                elif svg.name.endswith(".rear.svg"):
                    slug = svg.name[: -len(".rear.svg")]
                    cur = self._svg_by_slug.get(slug, (None, None))
                    self._svg_by_slug[slug] = (cur[0], rel)

    def _from_record(
        self,
        rec: dict[str, Any],
        method: str,
        u_height: float,
        is_full_depth: bool,
    ) -> ModelMatchResult:
        slug = rec["slug"]
        dims = rec.get("dimensions_mm", {})
        verified = dims.get("status") == "verified"
        h = (
            float(dims["height_mm"])
            if isinstance(dims.get("height_mm"), (int, float))
            else max(u_height * UNIT_HEIGHT_MM, UNIT_HEIGHT_MM)
        )
        w = float(dims["width_mm"]) if isinstance(dims.get("width_mm"), (int, float)) else DEFAULT_19_WIDTH_MM
        d = (
            float(dims["depth_mm"])
            if isinstance(dims.get("depth_mm"), (int, float))
            else (DEFAULT_FULL_DEPTH_MM if is_full_depth else DEFAULT_HALF_DEPTH_MM)
        )
        lod0, lod2 = self._glb_by_slug.get(slug, (None, None))
        fsvg, rsvg = self._svg_by_slug.get(slug, (None, None))
        return ModelMatchResult(
            match_method=method,
            catalog_slug=slug,
            fidelity_tier=str(rec.get("fidelity_tier", "T0")),
            lod0_glb_path=lod0,
            lod2_glb_path=lod2,
            front_svg_path=fsvg,
            rear_svg_path=rsvg,
            height_mm=round(h, 2),
            width_mm=round(w, 2),
            depth_mm=round(d, 2),
            dimensions_verified=verified,
        )

    def match(
        self,
        slug: str | None,
        part_number: str | None = None,
        u_height: float = 1.0,
        is_full_depth: bool = True,
        manual_override: dict[str, Any] | None = None,
    ) -> ModelMatchResult:
        """Resolve a NetBox DeviceType/RackType/ModuleType using the 4-step pipeline."""
        # Explicit force_override allows an admin to replace a catalog match with a custom local asset
        if manual_override and manual_override.get("force_override"):
            return self._from_override(manual_override, u_height, is_full_depth)

        # Step 1: DeviceType / RackType slug
        if slug and slug in self._by_slug:
            return self._from_record(self._by_slug[slug], "slug", u_height, is_full_depth)

        # Step 2: Part number
        pn = _norm_part(part_number)
        if pn and pn in self._by_part:
            return self._from_record(self._by_part[pn], "part_number", u_height, is_full_depth)

        # Step 3: Manual override
        if manual_override:
            return self._from_override(manual_override, u_height, is_full_depth)

        # Step 4: Dimension-based T0 fallback
        h = max(u_height * UNIT_HEIGHT_MM, UNIT_HEIGHT_MM) if u_height > 0 else 44.45
        d = DEFAULT_FULL_DEPTH_MM if is_full_depth else DEFAULT_HALF_DEPTH_MM
        return ModelMatchResult(
            match_method="dimension_fallback",
            catalog_slug=None,
            fidelity_tier="T0",
            lod0_glb_path=None,
            lod2_glb_path=None,
            front_svg_path=None,
            rear_svg_path=None,
            height_mm=round(h, 2),
            width_mm=DEFAULT_19_WIDTH_MM,
            depth_mm=d,
            dimensions_verified=False,
        )

    def _from_override(
        self,
        override: dict[str, Any],
        u_height: float,
        is_full_depth: bool,
    ) -> ModelMatchResult:
        dims = override.get("dimensions_mm") or {}
        h = float(dims.get("height_mm") or max(u_height * UNIT_HEIGHT_MM, UNIT_HEIGHT_MM))
        w = float(dims.get("width_mm") or DEFAULT_19_WIDTH_MM)
        d = float(dims.get("depth_mm") or (DEFAULT_FULL_DEPTH_MM if is_full_depth else DEFAULT_HALF_DEPTH_MM))
        return ModelMatchResult(
            match_method="manual_override",
            catalog_slug=override.get("catalog_slug"),
            fidelity_tier=str(override.get("fidelity_tier", "T2")),
            lod0_glb_path=override.get("lod0_glb_path"),
            lod2_glb_path=override.get("lod2_glb_path"),
            front_svg_path=override.get("front_svg_path"),
            rear_svg_path=override.get("rear_svg_path"),
            height_mm=round(h, 2),
            width_mm=round(w, 2),
            depth_mm=round(d, 2),
            dimensions_verified=bool(dims.get("height_mm") and dims.get("width_mm") and dims.get("depth_mm")),
        )
