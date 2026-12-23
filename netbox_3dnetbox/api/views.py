"""REST API ViewSets and permission-restricted Scene v1 / Trace / Upload / Snapshot endpoints."""

from __future__ import annotations

from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any

from dcim.models import Cable, CableTermination, Device, Location, Module, Rack, Site
from django.contrib.contenttypes.models import ContentType
from django.core.files.base import ContentFile
from django.db.models import Q, QuerySet
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from netbox.api.viewsets import NetBoxModelViewSet
from netbox.plugins.utils import get_plugin_config
from rest_framework import permissions, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from netbox_3dnetbox import filtersets
from netbox_3dnetbox.api import serializers
from netbox_3dnetbox.models import (
    AssetRecord,
    FacilityObject,
    ModelMapping,
    RackPlacement,
    RoomLayout,
    SavedView,
)
from netbox_3dnetbox.services.analytics import (
    audit_depth_and_pdu_collisions,
    build_offline_snapshot_bundle,
    compute_rack_heatmap,
    detect_airflow_conflicts,
)
from netbox_3dnetbox.services.floorplan_importer import (
    discover_floorplan_model,
    parse_floorplan_canvas_json,
)
from netbox_3dnetbox.services.matching import CatalogMatcher
from netbox_3dnetbox.services.scene_builder import (
    SCENE_SCHEMA_VERSION,
    build_rack_scene,
    redact_cable_trace,
    resolve_rack_dimensions_mm,
    serialize_device_node,
)
from netbox_3dnetbox.services.upload_security import (
    MAX_GLB_BYTES,
    AssetUploadError,
    validate_uploaded_asset,
)


@lru_cache(maxsize=1)
def get_catalog_matcher() -> CatalogMatcher:
    """Load bundled catalog metadata once per worker process (immutable static data only)."""
    bundled = Path(__file__).resolve().parents[1] / "catalog"
    if (bundled / "vendors").exists():
        return CatalogMatcher(bundled)
    return CatalogMatcher(Path(__file__).resolve().parents[2] / "catalog")


def _feature_enabled(flag: str) -> bool:
    features = get_plugin_config("netbox_3dnetbox", "features", default={})
    if isinstance(features, dict):
        return bool(features.get(flag, False))
    return False


def _private_json_response(payload: dict[str, Any], status_code: int = status.HTTP_200_OK) -> Response:
    """Return per-user JSON response with Cache-Control: private, no-store (ASVS V8.3.4)."""
    resp = Response(payload, status=status_code)
    resp["Cache-Control"] = "private, no-store"
    return resp


def _weight_to_kg(weight: Any, unit: str | None) -> float:
    if weight is None:
        return 0.0
    val = float(weight)
    if unit == "g":
        return round(val / 1000.0, 3)
    if unit == "lb":
        return round(val * 0.45359237, 3)
    if unit == "oz":
        return round(val * 0.02834952, 3)
    return round(val, 3)


def _device_to_dict(
    dev: Any,
    modules_by_dev: dict[int, list[dict[str, Any]]],
    children_by_dev: dict[int, list[dict[str, Any]]],
) -> dict[str, Any]:
    dt = dev.device_type
    power_w = 0.0
    powerports = getattr(dev, "powerports", None)
    if powerports is not None:
        for pp in powerports.all():
            draw = getattr(pp, "allocated_draw", None) or getattr(pp, "maximum_draw", None)
            if draw:
                power_w += float(draw)
    weight_kg = _weight_to_kg(getattr(dt, "weight", None), getattr(dt, "weight_unit", None))
    return {
        "id": dev.pk,
        "name": dev.name,
        "url": dev.get_absolute_url(),
        "role": dev.role.name if dev.role_id else "",
        "role_color": f"#{dev.role.color}" if dev.role_id and dev.role.color else "#64748b",
        "status": dev.status,
        "position": float(dev.position) if dev.position is not None else None,
        "face": dev.face or "front",
        "airflow": dev.airflow,
        "power_draw_w": round(power_w, 2),
        "weight_kg": weight_kg,
        "custom_fields": dev.custom_field_data or {},
        "modules": modules_by_dev.get(dev.pk, []),
        "child_devices": children_by_dev.get(dev.pk, []),
        "device_type": {
            "slug": dt.slug,
            "part_number": dt.part_number,
            "manufacturer": dt.manufacturer.name,
            "model": dt.model,
            "u_height": float(dt.u_height),
            "is_full_depth": dt.is_full_depth,
            "airflow": dt.airflow,
            "cooling_method": getattr(dt, "cooling_method", "air"),
            "end_of_life": (
                dt.end_of_life.isoformat() if getattr(dt, "end_of_life", None) else None
            ),
        },
    }


def _collect_overrides(user: Any, dt_ids: list[int]) -> dict[str, dict[str, Any]]:
    if not dt_ids:
        return {}
    dt_ct = ContentType.objects.get(app_label="dcim", model="devicetype")
    visible_assets = set(AssetRecord.objects.restrict(user, "view").values_list("pk", flat=True))
    mappings = (
        ModelMapping.objects.restrict(user, "view")
        .filter(object_type=dt_ct, object_id__in=dt_ids)
        .select_related("lod0_asset", "lod2_asset", "front_texture", "rear_texture")
    )
    overrides: dict[str, dict[str, Any]] = {}
    for m in mappings:
        target = m.target_object
        if target is None or not hasattr(target, "slug"):
            continue
        asset = m.lod0_asset
        if asset.pk not in visible_assets:
            continue
        lod2 = m.lod2_asset if (m.lod2_asset_id and m.lod2_asset_id in visible_assets) else None
        ftex = m.front_texture if (m.front_texture_id and m.front_texture_id in visible_assets) else None
        rtex = m.rear_texture if (m.rear_texture_id and m.rear_texture_id in visible_assets) else None
        dims = asset.dimensions_mm or {}

        def _asset_url(a: Any) -> str | None:
            if a is None:
                return None
            return f"/api/plugins/3dnetbox/assets/{a.pk}/file/" if a.is_local_upload else (a.bundled_path or None)

        overrides[target.slug] = {
            "catalog_slug": asset.slug,
            "fidelity_tier": asset.fidelity_tier,
            "force_override": bool(m.force_override),
            "lod0_glb_path": _asset_url(asset),
            "lod2_glb_path": _asset_url(lod2),
            "front_svg_path": _asset_url(ftex),
            "rear_svg_path": _asset_url(rtex),
            "dimensions_mm": dims,
        }
    return overrides


def _serialize_terminations(user: Any, terms: Any, visible_device_ids: set[int]) -> list[dict[str, Any]]:
    term_list = list(terms)
    if not term_list:
        return []
    ids_by_model: dict[type[Any], set[int]] = {}
    for term in term_list:
        ids_by_model.setdefault(type(term), set()).add(int(term.pk))
    allowed_by_model: dict[type[Any], set[int]] = {}
    for model_cls, obj_ids in ids_by_model.items():
        mgr = getattr(model_cls, "objects", None)
        if mgr is not None and hasattr(mgr, "restrict"):
            allowed_by_model[model_cls] = set(
                mgr.restrict(user, "view").filter(pk__in=obj_ids).values_list("pk", flat=True)
            )
        else:
            allowed_by_model[model_cls] = set()

    out: list[dict[str, Any]] = []
    for term in term_list:
        if int(term.pk) not in allowed_by_model.get(type(term), set()):
            continue
        dev_id = getattr(term, "device_id", None)
        if dev_id is not None and dev_id not in visible_device_ids:
            continue
        out.append(
            {
                "object_type": f"{term._meta.app_label}.{term._meta.model_name}",
                "object_id": term.pk,
                "device_id": dev_id,
                "name": str(getattr(term, "name", "")),
            }
        )
    return out


def _build_rack_scene_for_user(user: Any, pk: int) -> dict[str, Any]:
    rack = get_object_or_404(
        Rack.objects.restrict(user, "view").select_related("site", "location", "rack_type"),
        pk=pk,
    )
    can_view_site = bool(
        rack.site_id and Site.objects.restrict(user, "view").filter(pk=rack.site_id).exists()
    )
    can_view_location = bool(
        rack.location_id and Location.objects.restrict(user, "view").filter(pk=rack.location_id).exists()
    )

    devices_qs = list(
        Device.objects.restrict(user, "view")
        .filter(rack=rack)
        .select_related("device_type", "device_type__manufacturer", "role")
        .prefetch_related("powerports")
    )
    visible_device_ids = {d.pk for d in devices_qs}
    dt_ids = list({d.device_type_id for d in devices_qs})

    modules_by_dev: dict[int, list[dict[str, Any]]] = {}
    if visible_device_ids:
        for mod in (
            Module.objects.restrict(user, "view")
            .filter(device_id__in=visible_device_ids)
            .select_related("module_bay", "module_type", "module_type__manufacturer")
        ):
            modules_by_dev.setdefault(mod.device_id, []).append(
                {
                    "id": mod.pk,
                    "bay_name": mod.module_bay.name if mod.module_bay_id else "",
                    "model": mod.module_type.model if mod.module_type_id else "",
                    "manufacturer": mod.module_type.manufacturer.name if mod.module_type_id else "",
                }
            )

    children_by_dev: dict[int, list[dict[str, Any]]] = {}
    if visible_device_ids:
        for child in (
            Device.objects.restrict(user, "view")
            .filter(parent_bay__device_id__in=visible_device_ids)
            .select_related("parent_bay", "device_type")
        ):
            pb = getattr(child, "parent_bay", None)
            if pb is not None:
                children_by_dev.setdefault(pb.device_id, []).append(
                    {
                        "id": child.pk,
                        "name": child.name,
                        "bay_name": pb.name,
                        "model": child.device_type.model if child.device_type_id else "",
                    }
                )

    cable_ids = (
        CableTermination.objects.filter(_rack_id=rack.pk).values_list("cable_id", flat=True).distinct()
    )
    cables_qs = Cable.objects.restrict(user, "view").filter(pk__in=cable_ids)

    rack_dict: dict[str, Any] = {
        "id": rack.pk,
        "name": rack.name,
        "url": rack.get_absolute_url(),
        "site_name": rack.site.name if can_view_site else "",
        "location_name": rack.location.name if can_view_location else "",
        "u_height": rack.u_height,
        "starting_unit": rack.starting_unit,
        "desc_units": rack.desc_units,
        "form_factor": rack.form_factor,
        "outer_width": rack.outer_width,
        "outer_height": rack.outer_height,
        "outer_depth": rack.outer_depth,
        "outer_unit": rack.outer_unit,
        "mounting_depth": rack.mounting_depth,
        "cooling_capability": getattr(rack, "cooling_capability", None),
        "cooling_capacity_kw": float(rack.cooling_capacity) if getattr(rack, "cooling_capacity", None) else None,
        "rack_type": (
            {
                "slug": rack.rack_type.slug,
                "u_height": rack.rack_type.u_height,
                "starting_unit": rack.rack_type.starting_unit,
                "desc_units": rack.rack_type.desc_units,
                "form_factor": rack.rack_type.form_factor,
                "outer_width": rack.rack_type.outer_width,
                "outer_height": rack.rack_type.outer_height,
                "outer_depth": rack.rack_type.outer_depth,
                "outer_unit": rack.rack_type.outer_unit,
                "mounting_depth": rack.rack_type.mounting_depth,
            }
            if rack.rack_type_id
            else None
        ),
    }

    dev_dicts = [_device_to_dict(d, modules_by_dev, children_by_dev) for d in devices_qs]
    cable_dicts = [
        {
            "id": c.pk,
            "label": c.label,
            "type": c.type,
            "profile": getattr(c, "profile", "single-1c1p"),
            "bundle_id": getattr(c, "bundle_id", None),
            "color": c.color,
            "length_m": float(c.length) if c.length is not None else None,
            "a_terminations": _serialize_terminations(user, c.a_terminations, visible_device_ids),
            "b_terminations": _serialize_terminations(user, c.b_terminations, visible_device_ids),
        }
        for c in cables_qs
    ]
    overrides = _collect_overrides(user, dt_ids)
    return build_rack_scene(rack_dict, dev_dicts, cable_dicts, get_catalog_matcher(), overrides)


# --- Standard NetBoxModelViewSets (automatically enforce ObjectPermissions) ---


class AssetRecordViewSet(NetBoxModelViewSet):
    queryset = AssetRecord.objects.all()
    serializer_class = serializers.AssetRecordSerializer
    filterset_class = filtersets.AssetRecordFilterSet


class ModelMappingViewSet(NetBoxModelViewSet):
    queryset = ModelMapping.objects.select_related("lod0_asset", "lod2_asset")
    serializer_class = serializers.ModelMappingSerializer
    filterset_class = filtersets.ModelMappingFilterSet


class RoomLayoutViewSet(NetBoxModelViewSet):
    queryset = RoomLayout.objects.select_related("site", "location")
    serializer_class = serializers.RoomLayoutSerializer
    filterset_class = filtersets.RoomLayoutFilterSet


class RackPlacementViewSet(NetBoxModelViewSet):
    queryset = RackPlacement.objects.select_related("room", "rack")
    serializer_class = serializers.RackPlacementSerializer
    filterset_class = filtersets.RackPlacementFilterSet


class FacilityObjectViewSet(NetBoxModelViewSet):
    queryset = FacilityObject.objects.select_related("room")
    serializer_class = serializers.FacilityObjectSerializer
    filterset_class = filtersets.FacilityObjectFilterSet


class SavedViewViewSet(NetBoxModelViewSet):
    queryset = SavedView.objects.all()
    serializer_class = serializers.SavedViewSerializer
    filterset_class = filtersets.SavedViewFilterSet

    def get_queryset(self) -> QuerySet[Any]:
        qs: QuerySet[Any] = super().get_queryset()
        user = getattr(self.request, "user", None)
        if user is None or not user.is_authenticated:
            return qs.none()
        if getattr(user, "is_superuser", False):
            return qs
        owner_q = Q(owner__users=user) | Q(owner__groups__user=user)
        if getattr(self.request, "method", "GET") not in {"GET", "HEAD", "OPTIONS"}:
            return qs.filter(owner_q).distinct()
        return qs.filter(Q(is_shared=True) | owner_q).distinct()


# --- Permission-Restricted Scene v1 & Security Endpoints ---


class RackSceneAPIView(APIView):
    """Return Scene v1 JSON for one rack, strictly filtered by request.user permissions."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> Response:
        payload = _build_rack_scene_for_user(request.user, pk)
        return _private_json_response(payload)


class DeviceSceneAPIView(APIView):
    """Return Scene v1 JSON for a standalone (unracked or racked) device."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> Response:
        dev = get_object_or_404(
            Device.objects.restrict(request.user, "view")
            .select_related("device_type", "device_type__manufacturer", "role")
            .prefetch_related("powerports"),
            pk=pk,
        )
        overrides = _collect_overrides(request.user, [dev.device_type_id])
        node = serialize_device_node(
            _device_to_dict(dev, {}, {}),
            get_catalog_matcher(),
            manual_override=overrides.get(dev.device_type.slug),
        )
        payload = {
            "schema_version": SCENE_SCHEMA_VERSION,
            "scope": "device",
            "device": node,
        }
        return _private_json_response(payload)


class RoomSceneAPIView(APIView):
    """Paginated Room 3D Scene API strictly restricted to request.user permissions."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> Response:
        room = get_object_or_404(RoomLayout.objects.restrict(request.user, "view").select_related("site"), pk=pk)
        can_view_site = bool(
            room.site_id and Site.objects.restrict(request.user, "view").filter(pk=room.site_id).exists()
        )
        try:
            limit = min(max(int(request.query_params.get("limit", 100)), 1), 100)
            start_id = max(int(request.query_params.get("start", 0)), 0)
        except (TypeError, ValueError):
            return Response({"detail": "Invalid 'limit' or 'start' query parameter."}, status=status.HTTP_400_BAD_REQUEST)

        visible_racks_qs = Rack.objects.restrict(request.user, "view").filter(site_id=room.site_id)
        placements = list(
            RackPlacement.objects.restrict(request.user, "view")
            .filter(room=room, rack__in=visible_racks_qs, pk__gte=start_id)
            .select_related("rack", "rack__rack_type")
            .order_by("pk")[: limit + 1]
        )
        next_start: int | None = None
        if len(placements) > limit:
            next_start = placements[limit].pk
            placements = placements[:limit]

        page_rack_ids = [p.rack_id for p in placements]
        page_devices = list(
            Device.objects.restrict(request.user, "view")
            .filter(rack_id__in=page_rack_ids)
            .select_related("device_type", "role")
        )
        devs_by_rack: dict[int, list[Any]] = {}
        for d in page_devices:
            if d.rack_id is not None:
                devs_by_rack.setdefault(d.rack_id, []).append(d)

        # Inter-rack cables scoped strictly to this page's visible racks
        cable_rack_map: dict[int, set[int]] = {}
        if page_rack_ids:
            for c_id, r_id in CableTermination.objects.filter(_rack_id__in=page_rack_ids).values_list(
                "cable_id", "_rack_id"
            ):
                if r_id is not None:
                    cable_rack_map.setdefault(c_id, set()).add(r_id)
        visible_cables = (
            Cable.objects.restrict(request.user, "view").filter(pk__in=list(cable_rack_map.keys()))
            if cable_rack_map
            else []
        )
        room_cables: list[dict[str, Any]] = []
        for c in visible_cables:
            r_ids = sorted(cable_rack_map.get(c.pk, set()))
            if len(r_ids) >= 2:
                color = (c.color or "").strip()
                if color and not color.startswith("#"):
                    color = f"#{color}"
                room_cables.append(
                    {
                        "id": c.pk,
                        "rack_a": r_ids[0],
                        "rack_b": r_ids[1],
                        "color": color or "#38bdf8",
                    }
                )

        facility_objs = FacilityObject.objects.restrict(request.user, "view").filter(room=room)

        racks_out: list[dict[str, Any]] = []
        for p in placements:
            r_obj = p.rack
            dims = resolve_rack_dimensions_mm(
                {
                    "u_height": r_obj.u_height,
                    "outer_width": r_obj.outer_width,
                    "outer_height": r_obj.outer_height,
                    "outer_depth": r_obj.outer_depth,
                    "outer_unit": r_obj.outer_unit,
                    "rack_type": (
                        {
                            "u_height": r_obj.rack_type.u_height,
                            "outer_width": r_obj.rack_type.outer_width,
                            "outer_height": r_obj.rack_type.outer_height,
                            "outer_depth": r_obj.rack_type.outer_depth,
                            "outer_unit": r_obj.rack_type.outer_unit,
                        }
                        if r_obj.rack_type_id
                        else None
                    ),
                }
            )
            r_devs = devs_by_rack.get(p.rack_id, [])
            used_u = sum(float(d.device_type.u_height) for d in r_devs if d.position is not None)
            racks_out.append(
                {
                    "id": p.rack_id,
                    "name": r_obj.name,
                    "url": r_obj.get_absolute_url(),
                    "x_mm": p.x_mm,
                    "y_mm": p.y_mm,
                    "z_mm": p.z_mm,
                    "rotation_deg": p.rotation_deg,
                    "u_height": dims["u_height"],
                    "width_mm": dims["width_mm"],
                    "height_mm": dims["height_mm"],
                    "depth_mm": dims["depth_mm"],
                    "device_count": len(r_devs),
                    "u_utilization_pct": round(min(100.0, (used_u / max(dims["u_height"], 1)) * 100.0), 1),
                    "power_w": 0.0,
                }
            )

        payload = {
            "schema_version": SCENE_SCHEMA_VERSION,
            "scope": "room",
            "next_start": next_start,
            "room": {
                "id": room.pk,
                "name": room.name,
                "site_name": room.site.name if can_view_site else "",
                "width_mm": room.width_mm,
                "depth_mm": room.depth_mm,
                "ceiling_height_mm": room.ceiling_height_mm,
                "tile_pitch_mm": room.tile_pitch_mm,
            },
            "racks": racks_out,
            "devices": [
                {
                    "id": d.pk,
                    "rack_id": d.rack_id,
                    "name": d.name,
                    "position_u": float(d.position),
                    "u_height": float(d.device_type.u_height),
                    "role_color": f"#{d.role.color}" if d.role_id and d.role.color else "#64748b",
                }
                for d in page_devices
                if d.rack_id is not None and d.position is not None
            ],
            "cables": room_cables,
            "facility_objects": [
                {
                    "id": f.pk,
                    "name": f.name,
                    "kind": f.kind,
                    "x_mm": f.x_mm,
                    "y_mm": f.y_mm,
                    "z_mm": f.z_mm,
                    "width_mm": f.width_mm,
                    "height_mm": f.height_mm,
                    "depth_mm": f.depth_mm,
                    "rotation_deg": f.rotation_deg,
                }
                for f in facility_objs
            ],
        }
        return _private_json_response(payload)


class SiteSceneAPIView(APIView):
    """Site-level 3D overview listing only rooms and racks visible to request.user."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> Response:
        site = get_object_or_404(Site.objects.restrict(request.user, "view"), pk=pk)
        rooms = RoomLayout.objects.restrict(request.user, "view").filter(site=site)
        visible_racks = Rack.objects.restrict(request.user, "view").filter(site=site).count()
        payload = {
            "schema_version": SCENE_SCHEMA_VERSION,
            "scope": "site",
            "site": {
                "id": site.pk,
                "name": site.name,
                "url": site.get_absolute_url(),
                "visible_rack_count": visible_racks,
            },
            "rooms": [
                {
                    "id": r.pk,
                    "name": r.name,
                    "url": r.get_absolute_url(),
                    "width_mm": r.width_mm,
                    "depth_mm": r.depth_mm,
                }
                for r in rooms
            ],
        }
        return _private_json_response(payload)


class LocationSceneAPIView(APIView):
    """Location-level 3D overview listing only rooms and racks visible to request.user."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> Response:
        loc = get_object_or_404(Location.objects.restrict(request.user, "view"), pk=pk)
        rooms = RoomLayout.objects.restrict(request.user, "view").filter(location=loc)
        visible_racks = Rack.objects.restrict(request.user, "view").filter(location=loc).count()
        payload = {
            "schema_version": SCENE_SCHEMA_VERSION,
            "scope": "location",
            "location": {
                "id": loc.pk,
                "name": loc.name,
                "url": loc.get_absolute_url(),
                "visible_rack_count": visible_racks,
            },
            "rooms": [
                {
                    "id": r.pk,
                    "name": r.name,
                    "url": r.get_absolute_url(),
                    "width_mm": r.width_mm,
                    "depth_mm": r.depth_mm,
                }
                for r in rooms
            ],
        }
        return _private_json_response(payload)


class CableTraceAPIView(APIView):
    """Permission-filtered end-to-end CablePath trace with scoped queries & redaction of hidden hops."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> Response:
        cable = get_object_or_404(Cable.objects.restrict(request.user, "view"), pk=pk)

        # Collect multi-hop path via NetBox term.trace() when available, falling back to immediate ends
        seen_keys: set[tuple[str, int]] = set()
        raw_nodes: list[Any] = []

        def _push(obj: Any) -> None:
            if obj is None or not hasattr(obj, "_meta"):
                return
            key = (f"{obj._meta.app_label}.{obj._meta.model_name}", int(obj.pk))
            if key not in seen_keys:
                seen_keys.add(key)
                raw_nodes.append(obj)

        _push(cable)
        for term in list(cable.a_terminations) + list(cable.b_terminations):
            trace_fn = getattr(term, "trace", None)
            if callable(trace_fn):
                for seg_a, seg_cables, seg_b in trace_fn():
                    for n in seg_a or ():
                        _push(n)
                    for n in seg_cables or ():
                        _push(n)
                    for n in seg_b or ():
                        _push(n)
            else:
                _push(term)

        # Scoped per-model permission checks (never full-table PK scans)
        ids_by_model: dict[type[Any], set[int]] = {}
        rack_ids_needed: set[int] = set()
        for node in raw_nodes:
            ids_by_model.setdefault(type(node), set()).add(int(node.pk))
            dev = getattr(node, "device", None)
            if dev is not None:
                ids_by_model.setdefault(Device, set()).add(int(dev.pk))
                if dev.rack_id:
                    rack_ids_needed.add(int(dev.rack_id))

        allowed_by_type: dict[str, set[int]] = {}
        for model_cls, obj_ids in ids_by_model.items():
            otype = f"{model_cls._meta.app_label}.{model_cls._meta.model_name}"
            mgr = getattr(model_cls, "objects", None)
            if mgr is not None and hasattr(mgr, "restrict"):
                allowed_by_type[otype] = set(
                    mgr.restrict(request.user, "view").filter(pk__in=obj_ids).values_list("pk", flat=True)
                )
            else:
                allowed_by_type[otype] = set()

        allowed_racks: set[int] = (
            set(Rack.objects.restrict(request.user, "view").filter(pk__in=rack_ids_needed).values_list("pk", flat=True))
            if rack_ids_needed
            else set()
        )

        raw_hops: list[dict[str, Any]] = []
        for node in raw_nodes:
            otype = f"{node._meta.app_label}.{node._meta.model_name}"
            dev = getattr(node, "device", None)
            if dev is not None:
                term_allowed = int(node.pk) in allowed_by_type.get(otype, set())
                rack_allowed = bool(dev.rack_id and int(dev.rack_id) in allowed_racks)
                raw_hops.append(
                    {
                        "object_type": "dcim.device",
                        "object_id": int(dev.pk),
                        "name": dev.name,
                        "rack_id": int(dev.rack_id) if rack_allowed else None,
                        "rack_name": dev.rack.name if rack_allowed else None,
                        "port_name": str(getattr(node, "name", "")) if term_allowed else None,
                    }
                )
            else:
                raw_hops.append(
                    {
                        "object_type": otype,
                        "object_id": int(node.pk),
                        "name": str(getattr(node, "label", None) or getattr(node, "name", None) or f"{otype} #{node.pk}"),
                        "rack_id": None,
                        "rack_name": None,
                        "port_name": None,
                    }
                )

        def _can_view(otype: str, oid: int) -> bool:
            return oid in allowed_by_type.get(otype, set())

        return _private_json_response(redact_cable_trace(raw_hops, _can_view))


class LocalAssetUploadAPIView(APIView):
    """Hardened operator local asset importer (PNG/JPEG/WebP/GLB; rejects SVG & external URIs)."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request) -> Response:
        if not request.user.has_perm("netbox_3dnetbox.import_local_asset"):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        uploaded = request.FILES.get("file")
        if uploaded is None:
            return Response({"detail": "Missing 'file' upload."}, status=status.HTTP_400_BAD_REQUEST)
        if getattr(uploaded, "size", 0) > MAX_GLB_BYTES:
            return Response(
                {"detail": f"Uploaded file exceeds maximum allowed size ({MAX_GLB_BYTES} bytes)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        raw = uploaded.read(MAX_GLB_BYTES + 1)
        if len(raw) > MAX_GLB_BYTES:
            return Response(
                {"detail": f"Uploaded file exceeds maximum allowed size ({MAX_GLB_BYTES} bytes)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            validated = validate_uploaded_asset(raw, original_filename=getattr(uploaded, "name", ""))
        except AssetUploadError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        slug = f"local-{validated.sha256[:32]}"
        existing = AssetRecord.objects.filter(slug=slug).first()
        if existing is not None:
            if not AssetRecord.objects.restrict(request.user, "view").filter(pk=existing.pk).exists():
                return Response({"detail": "Asset already exists and is restricted."}, status=status.HTTP_403_FORBIDDEN)
            record = existing
        else:
            record = AssetRecord.objects.create(
                slug=slug,
                name=str(request.data.get("name") or slug)[:200],
                asset_kind=validated.kind,
                fidelity_tier="T2" if validated.kind == "local_glb" else "T1",
                sha256=validated.sha256,
                license=str(request.data.get("license") or "Operator-Local")[:64],
                redistributable="no",
                is_local_upload=True,
                triangle_count=validated.triangle_count,
                description=f"Uploaded by {request.user.username}",
            )
            record.file.save(
                Path(validated.storage_relpath).name,
                ContentFile(validated.sanitized_bytes),
                save=True,
            )

        return _private_json_response(
            {"id": record.pk, "slug": record.slug, "sha256": record.sha256, "kind": validated.kind},
            status_code=status.HTTP_201_CREATED,
        )


class AssetFileAPIView(APIView):
    """Serve an authorized AssetRecord binary with strict nosniff and private cache headers."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> HttpResponse:
        asset = get_object_or_404(AssetRecord.objects.restrict(request.user, "view"), pk=pk)
        if asset.file:
            suffix = Path(asset.file.name).suffix.lower()
            mime_map = {
                ".glb": "model/gltf-binary",
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".webp": "image/webp",
            }
            content_type = mime_map.get(suffix, "application/octet-stream")
            resp = FileResponse(asset.file.open("rb"), content_type=content_type)
            resp["X-Content-Type-Options"] = "nosniff"
            resp["Cache-Control"] = "private, no-store"
            return resp
        if asset.bundled_path:
            catalog_root = (Path(__file__).resolve().parents[1] / "catalog").resolve()
            candidate = (catalog_root / asset.bundled_path).resolve()
            if not candidate.is_relative_to(catalog_root) or not candidate.is_file():
                return Response({"detail": "Bundled asset file not found."}, status=status.HTTP_404_NOT_FOUND)
            ctype = "model/gltf-binary" if candidate.suffix == ".glb" else "image/svg+xml"
            resp = FileResponse(candidate.open("rb"), content_type=ctype)
            resp["X-Content-Type-Options"] = "nosniff"
            if ctype == "image/svg+xml":
                resp["Content-Security-Policy"] = "default-src 'none'; sandbox"
            resp["Cache-Control"] = "public, max-age=3600"
            return resp
        return Response({"detail": "Asset has no file."}, status=status.HTTP_404_NOT_FOUND)


class FloorplanImportAPIView(APIView):
    """One-way read-only importer for netbox-floorplan-plugin rack coordinates (ADR-009)."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request) -> Response:
        if not request.user.has_perm("netbox_3dnetbox.add_rackplacement"):
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)
        fp_model = discover_floorplan_model()
        if fp_model is None:
            return Response({"detail": "netbox-floorplan-plugin is not installed."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            room_id = int(request.data.get("room_id"))
        except (TypeError, ValueError):
            return Response({"detail": "Invalid or missing integer 'room_id'."}, status=status.HTTP_400_BAD_REQUEST)
        fp_id_raw = request.data.get("floorplan_id")
        fp_id: int | None = None
        if fp_id_raw is not None:
            try:
                fp_id = int(fp_id_raw)
            except (TypeError, ValueError):
                return Response({"detail": "Invalid integer 'floorplan_id'."}, status=status.HTTP_400_BAD_REQUEST)

        room = get_object_or_404(RoomLayout.objects.restrict(request.user, "change"), pk=room_id)
        visible_racks = set(
            Rack.objects.restrict(request.user, "view").filter(site=room.site).values_list("pk", flat=True)
        )
        editable_rooms = set(RoomLayout.objects.restrict(request.user, "change").values_list("pk", flat=True))
        editable_placements = set(
            RackPlacement.objects.restrict(request.user, "change")
            .filter(rack_id__in=visible_racks)
            .values_list("rack_id", flat=True)
        )
        existing_by_rack = {
            p.rack_id: p for p in RackPlacement.objects.filter(rack_id__in=visible_racks)
        }

        fp_qs = fp_model.objects.all()
        if hasattr(fp_qs, "restrict"):
            fp_qs = fp_qs.restrict(request.user, "view")
        if fp_id is not None:
            fp_qs = fp_qs.filter(pk=fp_id)
        elif hasattr(fp_model, "assigned_object_id"):
            fp_qs = fp_qs.filter(assigned_object_id=room.site_id)

        imported = 0
        skipped_unauthorized = 0
        for fp in fp_qs:
            canvas = getattr(fp, "canvas", None)
            if not isinstance(canvas, dict):
                continue
            for coord in parse_floorplan_canvas_json(canvas):
                if coord.rack_id not in visible_racks:
                    continue
                existing = existing_by_rack.get(coord.rack_id)
                if existing is not None:
                    if coord.rack_id not in editable_placements or existing.room_id not in editable_rooms:
                        skipped_unauthorized += 1
                        continue
                    existing.room = room
                    existing.x_mm = coord.x_mm
                    existing.y_mm = coord.y_mm
                    existing.rotation_deg = coord.rotation_deg
                    existing.imported_from = "netbox_floorplan"
                    existing.full_clean()
                    existing.save()
                else:
                    placement = RackPlacement(
                        rack_id=coord.rack_id,
                        room=room,
                        x_mm=coord.x_mm,
                        y_mm=coord.y_mm,
                        rotation_deg=coord.rotation_deg,
                        imported_from="netbox_floorplan",
                    )
                    placement.full_clean()
                    placement.save()
                    existing_by_rack[coord.rack_id] = placement
                imported += 1
        return _private_json_response(
            {
                "room_id": room.pk,
                "imported_rack_placements": imported,
                "skipped_unauthorized": skipped_unauthorized,
            }
        )


class SnapshotExportAPIView(APIView):
    """P5: Export permission-filtered read-only offline .3dnb snapshot bundle (feature-flagged)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> HttpResponse:
        if not _feature_enabled("offline_snapshot_export"):
            return Response(
                {"detail": "Offline snapshot export is disabled in plugin configuration."},
                status=status.HTTP_403_FORBIDDEN,
            )
        rack = get_object_or_404(Rack.objects.restrict(request.user, "view"), pk=pk)
        placement = RackPlacement.objects.filter(rack=rack).select_related("room").first()
        if placement is not None:
            can_export = RoomLayout.objects.restrict(request.user, "export_snapshot").filter(
                pk=placement.room_id
            ).exists()
        else:
            can_export = bool(request.user.has_perm("netbox_3dnetbox.export_snapshot"))
        if not can_export:
            return Response({"detail": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        scene_payload = _build_rack_scene_for_user(request.user, pk)
        raw = build_offline_snapshot_bundle(
            scene_payload=scene_payload,
            exported_by=request.user.username,
            exported_at=datetime.now(UTC).isoformat(),
        )

        # Record audit trail in NetBox ObjectChange when available
        try:
            from core.models import ObjectChange

            ObjectChange.objects.create(
                user=request.user,
                user_name=request.user.username,
                request_id=getattr(request, "id", None),
                action="update",
                changed_object=rack,
                object_repr=f"3DNetbox snapshot export: {rack.name}",
                postchange_data={"action": "export_snapshot", "scope": "rack", "rack_id": rack.pk},
            )
        except Exception:  # noqa: S110 - audit fallback if ObjectChange schema differs
            pass

        resp = HttpResponse(raw, content_type="application/json")
        resp["Content-Disposition"] = f'attachment; filename="rack-{pk}.3dnb.json"'
        resp["X-Content-Type-Options"] = "nosniff"
        resp["Cache-Control"] = "private, no-store"
        return resp


class RackAnalyticsAPIView(APIView):
    """Feature-flagged analytics endpoint (heatmaps, airflow conflicts, P2 depth collision audit)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request: Request, pk: int) -> Response:
        scene = _build_rack_scene_for_user(request.user, pk)
        rack_data = scene["rack"]
        devices = scene["devices"]
        result: dict[str, Any] = {"rack_id": pk, "enabled_features": {}}

        if _feature_enabled("heatmaps"):
            mode = str(request.query_params.get("heatmap", "space"))
            summary = rack_data["summary"]
            rack_metric = {
                "id": rack_data["id"],
                "u_utilization_pct": summary["u_utilization_pct"],
                "power_draw_w": summary["visible_power_w"],
                "weight_kg": summary["visible_weight_kg"],
                "device_eol_dates": [d["end_of_life"] for d in devices if d.get("end_of_life")],
            }
            try:
                result["heatmap"] = compute_rack_heatmap([rack_metric], mode)
            except ValueError as exc:
                return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
            result["enabled_features"]["heatmaps"] = True

        if _feature_enabled("airflow_conflict"):
            result["airflow_conflicts"] = detect_airflow_conflicts(
                [{"id": rack_data["id"], "devices": devices}]
            )
            result["enabled_features"]["airflow_conflict"] = True

        if _feature_enabled("depth_collision_audit"):
            dims = rack_data["dimensions_mm"]
            result["depth_collisions"] = audit_depth_and_pdu_collisions(
                rack_mounting_depth_mm=dims.get("mounting_depth_mm"),
                rack_outer_depth_mm=float(dims.get("depth_mm") or 1070.0),
                devices=devices,
            )
            result["enabled_features"]["depth_collision_audit"] = True

        return _private_json_response(result)
