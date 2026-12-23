"""NetBox 4.7 tables (django-tables2 v3) for 3DNetbox plugin models."""

from __future__ import annotations

import django_tables2 as tables
from netbox.tables import NetBoxTable

from netbox_3dnetbox.models import (
    AssetRecord,
    FacilityObject,
    ModelMapping,
    RackPlacement,
    RoomLayout,
    SavedView,
)


class AssetRecordTable(NetBoxTable):
    name = tables.Column(linkify=True)

    class Meta(NetBoxTable.Meta):
        model = AssetRecord
        fields = ("pk", "id", "name", "slug", "asset_kind", "fidelity_tier", "license", "redistributable", "is_local_upload")
        default_columns = ("name", "asset_kind", "fidelity_tier", "license", "redistributable")


class ModelMappingTable(NetBoxTable):
    id = tables.Column(linkify=True)

    class Meta(NetBoxTable.Meta):
        model = ModelMapping
        fields = ("pk", "id", "object_type", "object_id", "lod0_asset", "force_override", "scale_factor")
        default_columns = ("id", "object_type", "object_id", "lod0_asset", "force_override")


class RoomLayoutTable(NetBoxTable):
    name = tables.Column(linkify=True)
    site = tables.Column(linkify=True)
    location = tables.Column(linkify=True)

    class Meta(NetBoxTable.Meta):
        model = RoomLayout
        fields = ("pk", "id", "name", "site", "location", "width_mm", "depth_mm", "ceiling_height_mm")
        default_columns = ("name", "site", "location", "width_mm", "depth_mm")


class RackPlacementTable(NetBoxTable):
    rack = tables.Column(linkify=True)
    room = tables.Column(linkify=True)

    class Meta(NetBoxTable.Meta):
        model = RackPlacement
        fields = ("pk", "id", "room", "rack", "x_mm", "y_mm", "rotation_deg", "aisle_label", "imported_from")
        default_columns = ("room", "rack", "x_mm", "y_mm", "rotation_deg", "aisle_label")


class FacilityObjectTable(NetBoxTable):
    name = tables.Column(linkify=True)
    room = tables.Column(linkify=True)

    class Meta(NetBoxTable.Meta):
        model = FacilityObject
        fields = ("pk", "id", "name", "room", "kind", "x_mm", "y_mm", "width_mm", "depth_mm")
        default_columns = ("name", "room", "kind", "x_mm", "y_mm")


class SavedViewTable(NetBoxTable):
    name = tables.Column(linkify=True)

    class Meta(NetBoxTable.Meta):
        model = SavedView
        fields = ("pk", "id", "name", "scope_type", "scope_id", "active_overlay", "is_shared")
        default_columns = ("name", "scope_type", "active_overlay", "is_shared")
