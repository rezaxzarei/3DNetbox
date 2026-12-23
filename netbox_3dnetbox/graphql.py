"""NetBox 4.7 Strawberry GraphQL schema for 3DNetbox plugin models."""

from __future__ import annotations

from typing import Any

import strawberry
import strawberry_django
from django.db.models import Q, QuerySet
from netbox.graphql.types import PrimaryObjectType

from netbox_3dnetbox import models


@strawberry_django.type(
    models.AssetRecord,
    fields=(
        "id",
        "slug",
        "name",
        "asset_kind",
        "catalog_ref",
        "fidelity_tier",
        "bundled_path",
        "sha256",
        "license",
        "redistributable",
        "is_local_upload",
        "dimensions_mm",
        "triangle_count",
        "description",
        "comments",
        "created",
        "last_updated",
    ),
)
class AssetRecordType(PrimaryObjectType):
    pass


@strawberry_django.type(
    models.ModelMapping,
    fields=(
        "id",
        "object_id",
        "lod0_asset",
        "lod2_asset",
        "front_texture",
        "rear_texture",
        "force_override",
        "offset_mm",
        "scale_factor",
        "description",
        "comments",
        "created",
        "last_updated",
    ),
)
class ModelMappingType(PrimaryObjectType):
    pass


@strawberry_django.type(
    models.RoomLayout,
    fields=(
        "id",
        "name",
        "slug",
        "width_mm",
        "depth_mm",
        "ceiling_height_mm",
        "raised_floor_height_mm",
        "tile_pitch_mm",
        "floor_polygon_mm",
        "aisles",
        "description",
        "comments",
        "created",
        "last_updated",
    ),
)
class RoomLayoutType(PrimaryObjectType):
    pass


@strawberry_django.type(
    models.RackPlacement,
    fields=(
        "id",
        "room",
        "x_mm",
        "y_mm",
        "z_mm",
        "rotation_deg",
        "aisle_label",
        "imported_from",
        "description",
        "comments",
        "created",
        "last_updated",
    ),
)
class RackPlacementType(PrimaryObjectType):
    pass


@strawberry_django.type(
    models.FacilityObject,
    fields=(
        "id",
        "room",
        "name",
        "kind",
        "x_mm",
        "y_mm",
        "z_mm",
        "width_mm",
        "height_mm",
        "depth_mm",
        "rotation_deg",
        "path_points_mm",
        "linked_object_id",
        "description",
        "comments",
        "created",
        "last_updated",
    ),
)
class FacilityObjectType(PrimaryObjectType):
    pass


@strawberry_django.type(
    models.SavedView,
    fields=(
        "id",
        "name",
        "scope_type",
        "scope_id",
        "camera_position",
        "camera_target",
        "active_overlay",
        "visibility_flags",
        "is_shared",
        "description",
        "comments",
        "created",
        "last_updated",
    ),
)
class SavedViewType(PrimaryObjectType):
    @classmethod
    def get_queryset(cls, queryset: QuerySet[Any], info: Any, **kwargs: Any) -> QuerySet[Any]:
        req = getattr(getattr(info, "context", None), "request", None)
        req_user = getattr(req, "user", None)
        if req_user is None or not getattr(req_user, "is_authenticated", False):
            return queryset.none()
        if hasattr(queryset, "restrict"):
            queryset = queryset.restrict(req_user, "view")
        if getattr(req_user, "is_superuser", False):
            return queryset
        return queryset.filter(
            Q(is_shared=True) | Q(owner__users=req_user) | Q(owner__groups__user=req_user)
        ).distinct()


@strawberry.type
class ThreeDNetboxQuery:
    asset_record: AssetRecordType = strawberry_django.field()
    asset_record_list: list[AssetRecordType] = strawberry_django.field()
    model_mapping: ModelMappingType = strawberry_django.field()
    model_mapping_list: list[ModelMappingType] = strawberry_django.field()
    room_layout: RoomLayoutType = strawberry_django.field()
    room_layout_list: list[RoomLayoutType] = strawberry_django.field()
    rack_placement: RackPlacementType = strawberry_django.field()
    rack_placement_list: list[RackPlacementType] = strawberry_django.field()
    facility_object: FacilityObjectType = strawberry_django.field()
    facility_object_list: list[FacilityObjectType] = strawberry_django.field()
    saved_view: SavedViewType = strawberry_django.field()
    saved_view_list: list[SavedViewType] = strawberry_django.field()


schema = [ThreeDNetboxQuery]
