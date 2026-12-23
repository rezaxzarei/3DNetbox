"""NetBox 4.7 forms using FieldSet for 3DNetbox plugin models."""

from __future__ import annotations

from django import forms
from netbox.forms import NetBoxModelFilterSetForm, NetBoxModelForm
from utilities.forms.rendering import FieldSet

from netbox_3dnetbox.models import (
    AssetRecord,
    FacilityObject,
    ModelMapping,
    RackPlacement,
    RoomLayout,
    SavedView,
)


class AssetRecordForm(NetBoxModelForm):
    """Metadata-only form; binary uploads MUST go through LocalAssetUploadAPIView."""

    fieldsets = (
        FieldSet("name", "slug", "asset_kind", "fidelity_tier", "catalog_ref", name="Asset"),
        FieldSet("license", name="License"),
        FieldSet("description", "comments", "tags", name="Metadata"),
    )

    class Meta:
        model = AssetRecord
        fields = (
            "name",
            "slug",
            "asset_kind",
            "fidelity_tier",
            "catalog_ref",
            "license",
            "description",
            "comments",
            "tags",
        )


class ModelMappingForm(NetBoxModelForm):
    fieldsets = (
        FieldSet("object_type", "object_id", "lod0_asset", "lod2_asset", name="Mapping"),
        FieldSet("front_texture", "rear_texture", "force_override", "scale_factor", "offset_mm", name="Calibration"),
        FieldSet("description", "comments", "tags", name="Metadata"),
    )

    class Meta:
        model = ModelMapping
        fields = (
            "object_type",
            "object_id",
            "lod0_asset",
            "lod2_asset",
            "front_texture",
            "rear_texture",
            "force_override",
            "scale_factor",
            "offset_mm",
            "description",
            "comments",
            "tags",
        )


class RoomLayoutForm(NetBoxModelForm):
    fieldsets = (
        FieldSet("site", "location", "name", "slug", name="Room"),
        FieldSet("width_mm", "depth_mm", "ceiling_height_mm", "raised_floor_height_mm", "tile_pitch_mm", name="Dimensions (mm)"),
        FieldSet("floor_polygon_mm", "aisles", "description", "comments", "tags", name="Geometry & Metadata"),
    )

    class Meta:
        model = RoomLayout
        fields = (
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
        )


class RackPlacementForm(NetBoxModelForm):
    fieldsets = (
        FieldSet("room", "rack", "aisle_label", name="Placement"),
        FieldSet("x_mm", "y_mm", "z_mm", "rotation_deg", name="Coordinates (mm / deg)"),
        FieldSet("description", "comments", "tags", name="Metadata"),
    )

    class Meta:
        model = RackPlacement
        fields = ("room", "rack", "aisle_label", "x_mm", "y_mm", "z_mm", "rotation_deg", "description", "comments", "tags")


class FacilityObjectForm(NetBoxModelForm):
    fieldsets = (
        FieldSet("room", "name", "kind", name="Facility Object"),
        FieldSet("x_mm", "y_mm", "z_mm", "width_mm", "height_mm", "depth_mm", "rotation_deg", name="Geometry (mm)"),
        FieldSet("path_points_mm", "linked_object_type", "linked_object_id", "description", "tags", name="Routing & Link"),
    )

    class Meta:
        model = FacilityObject
        fields = (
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
            "tags",
        )


class SavedViewForm(NetBoxModelForm):
    fieldsets = (
        FieldSet("name", "scope_type", "scope_id", "is_shared", name="Saved View"),
        FieldSet("camera_position", "camera_target", "active_overlay", "visibility_flags", name="Camera & Overlay"),
        FieldSet("description", "tags", name="Metadata"),
    )

    class Meta:
        model = SavedView
        fields = (
            "name",
            "scope_type",
            "scope_id",
            "is_shared",
            "camera_position",
            "camera_target",
            "active_overlay",
            "visibility_flags",
            "description",
            "tags",
        )


class RoomLayoutFilterForm(NetBoxModelFilterSetForm):
    model = RoomLayout
    q = forms.CharField(required=False, label="Search")
