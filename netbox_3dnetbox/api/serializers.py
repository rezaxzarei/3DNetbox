"""DRF serializers for 3DNetbox plugin models."""

from __future__ import annotations

from netbox.api.serializers import NetBoxModelSerializer

from netbox_3dnetbox.models import (
    AssetRecord,
    FacilityObject,
    ModelMapping,
    RackPlacement,
    RoomLayout,
    SavedView,
)


class AssetRecordSerializer(NetBoxModelSerializer):
    class Meta:
        model = AssetRecord
        fields = (
            "id",
            "url",
            "display",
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
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        read_only_fields = (
            "bundled_path",
            "sha256",
            "redistributable",
            "is_local_upload",
            "triangle_count",
        )


class ModelMappingSerializer(NetBoxModelSerializer):
    class Meta:
        model = ModelMapping
        fields = (
            "id",
            "url",
            "display",
            "object_type",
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
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )


class RoomLayoutSerializer(NetBoxModelSerializer):
    class Meta:
        model = RoomLayout
        fields = (
            "id",
            "url",
            "display",
            "site",
            "location",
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
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )


class RackPlacementSerializer(NetBoxModelSerializer):
    class Meta:
        model = RackPlacement
        fields = (
            "id",
            "url",
            "display",
            "room",
            "rack",
            "x_mm",
            "y_mm",
            "z_mm",
            "rotation_deg",
            "aisle_label",
            "imported_from",
            "description",
            "comments",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )


class FacilityObjectSerializer(NetBoxModelSerializer):
    class Meta:
        model = FacilityObject
        fields = (
            "id",
            "url",
            "display",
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
            "linked_object_type",
            "linked_object_id",
            "description",
            "comments",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )


class SavedViewSerializer(NetBoxModelSerializer):
    class Meta:
        model = SavedView
        fields = (
            "id",
            "url",
            "display",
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
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
