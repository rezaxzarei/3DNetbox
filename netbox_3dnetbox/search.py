"""Global NetBox search indexes for 3DNetbox models."""

from __future__ import annotations

from netbox.search import SearchIndex

from netbox_3dnetbox.models import AssetRecord, FacilityObject, RoomLayout, SavedView


class RoomLayoutIndex(SearchIndex):
    model = RoomLayout
    fields = (("name", 100), ("slug", 110), ("description", 500))


class FacilityObjectIndex(SearchIndex):
    model = FacilityObject
    fields = (("name", 100), ("kind", 200), ("description", 500))


class AssetRecordIndex(SearchIndex):
    model = AssetRecord
    fields = (("name", 100), ("slug", 110), ("catalog_ref", 120))


class SavedViewIndex(SearchIndex):
    model = SavedView
    fields = (("name", 100), ("description", 500))


indexes = [RoomLayoutIndex, FacilityObjectIndex, AssetRecordIndex, SavedViewIndex]
