"""NetBox 4.7 FilterSets for 3DNetbox plugin models."""

from __future__ import annotations

from netbox.filtersets import NetBoxModelFilterSet

from netbox_3dnetbox.models import (
    AssetRecord,
    FacilityObject,
    ModelMapping,
    RackPlacement,
    RoomLayout,
    SavedView,
)


class AssetRecordFilterSet(NetBoxModelFilterSet):
    class Meta:
        model = AssetRecord
        fields = ("id", "slug", "name", "asset_kind", "fidelity_tier", "license", "redistributable", "is_local_upload")


class ModelMappingFilterSet(NetBoxModelFilterSet):
    class Meta:
        model = ModelMapping
        fields = ("id", "object_type", "object_id", "lod0_asset", "force_override")


class RoomLayoutFilterSet(NetBoxModelFilterSet):
    class Meta:
        model = RoomLayout
        fields = ("id", "name", "slug", "site", "location")


class RackPlacementFilterSet(NetBoxModelFilterSet):
    class Meta:
        model = RackPlacement
        fields = ("id", "room", "rack", "aisle_label", "imported_from")


class FacilityObjectFilterSet(NetBoxModelFilterSet):
    class Meta:
        model = FacilityObject
        fields = ("id", "room", "name", "kind")


class SavedViewFilterSet(NetBoxModelFilterSet):
    class Meta:
        model = SavedView
        fields = ("id", "name", "scope_type", "scope_id", "is_shared")
