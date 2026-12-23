"""NetBox 4.7 views & 'View in 3D' model tabs for Rack, Device, Cable, Site, and Location."""

from __future__ import annotations

from dcim.models import Cable, Device, Location, Rack, Site
from django.db.models import Q, QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from netbox.views import generic
from utilities.views import ViewTab, register_model_view

from netbox_3dnetbox import filtersets, forms, tables
from netbox_3dnetbox.models import (
    AssetRecord,
    FacilityObject,
    ModelMapping,
    RackPlacement,
    RoomLayout,
    SavedView,
)

# --- Standard NetBoxModel CRUD Views for the 6 plugin models ---


class AssetRecordListView(generic.ObjectListView):
    queryset = AssetRecord.objects.all()
    table = tables.AssetRecordTable
    filterset = filtersets.AssetRecordFilterSet


class AssetRecordView(generic.ObjectView):
    queryset = AssetRecord.objects.all()


class AssetRecordEditView(generic.ObjectEditView):
    queryset = AssetRecord.objects.all()
    form = forms.AssetRecordForm


class AssetRecordDeleteView(generic.ObjectDeleteView):
    queryset = AssetRecord.objects.all()


class ModelMappingListView(generic.ObjectListView):
    queryset = ModelMapping.objects.all()
    table = tables.ModelMappingTable
    filterset = filtersets.ModelMappingFilterSet


class ModelMappingView(generic.ObjectView):
    queryset = ModelMapping.objects.all()


class ModelMappingEditView(generic.ObjectEditView):
    queryset = ModelMapping.objects.all()
    form = forms.ModelMappingForm


class ModelMappingDeleteView(generic.ObjectDeleteView):
    queryset = ModelMapping.objects.all()


class RoomLayoutListView(generic.ObjectListView):
    queryset = RoomLayout.objects.select_related("site", "location")
    table = tables.RoomLayoutTable
    filterset = filtersets.RoomLayoutFilterSet
    filterset_form = forms.RoomLayoutFilterForm


class RoomLayoutView(generic.ObjectView):
    queryset = RoomLayout.objects.select_related("site", "location")


class RoomLayoutEditView(generic.ObjectEditView):
    queryset = RoomLayout.objects.all()
    form = forms.RoomLayoutForm


class RoomLayoutDeleteView(generic.ObjectDeleteView):
    queryset = RoomLayout.objects.all()


class RackPlacementListView(generic.ObjectListView):
    queryset = RackPlacement.objects.select_related("room", "rack")
    table = tables.RackPlacementTable
    filterset = filtersets.RackPlacementFilterSet


class RackPlacementView(generic.ObjectView):
    queryset = RackPlacement.objects.select_related("room", "rack")


class RackPlacementEditView(generic.ObjectEditView):
    queryset = RackPlacement.objects.all()
    form = forms.RackPlacementForm


class RackPlacementDeleteView(generic.ObjectDeleteView):
    queryset = RackPlacement.objects.all()


class FacilityObjectListView(generic.ObjectListView):
    queryset = FacilityObject.objects.select_related("room")
    table = tables.FacilityObjectTable
    filterset = filtersets.FacilityObjectFilterSet


class FacilityObjectView(generic.ObjectView):
    queryset = FacilityObject.objects.select_related("room")


class FacilityObjectEditView(generic.ObjectEditView):
    queryset = FacilityObject.objects.all()
    form = forms.FacilityObjectForm


class FacilityObjectDeleteView(generic.ObjectDeleteView):
    queryset = FacilityObject.objects.all()


def _filter_saved_views_for_user(
    qs: QuerySet[SavedView],
    user: object,
    *,
    write: bool = False,
) -> QuerySet[SavedView]:
    if not getattr(user, "is_authenticated", False):
        return qs.none()
    if getattr(user, "is_superuser", False):
        return qs
    owner_q = Q(owner__users=user) | Q(owner__groups__user=user)
    if write:
        return qs.filter(owner_q).distinct()
    return qs.filter(Q(is_shared=True) | owner_q).distinct()


class SavedViewListView(generic.ObjectListView):
    queryset = SavedView.objects.all()
    table = tables.SavedViewTable
    filterset = filtersets.SavedViewFilterSet

    def get_queryset(self, request: HttpRequest) -> QuerySet[SavedView]:
        return _filter_saved_views_for_user(super().get_queryset(request), request.user)


class SavedViewView(generic.ObjectView):
    queryset = SavedView.objects.all()

    def get_queryset(self, request: HttpRequest) -> QuerySet[SavedView]:
        return _filter_saved_views_for_user(super().get_queryset(request), request.user)


class SavedViewEditView(generic.ObjectEditView):
    queryset = SavedView.objects.all()
    form = forms.SavedViewForm

    def get_queryset(self, request: HttpRequest) -> QuerySet[SavedView]:
        return _filter_saved_views_for_user(super().get_queryset(request), request.user, write=True)


class SavedViewDeleteView(generic.ObjectDeleteView):
    queryset = SavedView.objects.all()

    def get_queryset(self, request: HttpRequest) -> QuerySet[SavedView]:
        return _filter_saved_views_for_user(super().get_queryset(request), request.user, write=True)


@register_model_view(RoomLayout, name="view_3d", path="3d")
class RoomLayout3DView(generic.ObjectView):
    queryset = RoomLayout.objects.select_related("site", "location")
    tab = ViewTab(label="View in 3D", permission="netbox_3dnetbox.view_roomlayout", weight=650)

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        room = self.get_object(pk=pk)
        return render(
            request,
            "netbox_3dnetbox/viewer.html",
            {
                "object": room,
                "tab": self.tab,
                "scene_scope": "room",
                "scene_api_url": f"/api/plugins/3dnetbox/scene/room/{room.pk}/",
            },
        )


# --- "View in 3D" Native Tabs on Core NetBox Models ---


@register_model_view(Rack, name="view_3d", path="3d")
class Rack3DView(generic.ObjectView):
    queryset = Rack.objects.all()
    tab = ViewTab(label="View in 3D", permission="dcim.view_rack", weight=650)

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        rack = self.get_object(pk=pk)
        return render(
            request,
            "netbox_3dnetbox/viewer.html",
            {
                "object": rack,
                "tab": self.tab,
                "scene_scope": "rack",
                "scene_api_url": f"/api/plugins/3dnetbox/scene/rack/{rack.pk}/",
            },
        )


@register_model_view(Device, name="view_3d", path="3d")
class Device3DView(generic.ObjectView):
    queryset = Device.objects.all()
    tab = ViewTab(label="View in 3D", permission="dcim.view_device", weight=650)

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        device = self.get_object(pk=pk)
        can_view_rack = bool(
            device.rack_id and Rack.objects.restrict(request.user, "view").filter(pk=device.rack_id).exists()
        )
        api_url = (
            f"/api/plugins/3dnetbox/scene/rack/{device.rack_id}/?focus_device={device.pk}"
            if can_view_rack
            else f"/api/plugins/3dnetbox/scene/device/{device.pk}/"
        )
        return render(
            request,
            "netbox_3dnetbox/viewer.html",
            {
                "object": device,
                "tab": self.tab,
                "scene_scope": "rack" if can_view_rack else "device",
                "scene_api_url": api_url,
            },
        )


@register_model_view(Cable, name="view_3d", path="3d")
class Cable3DView(generic.ObjectView):
    queryset = Cable.objects.all()
    tab = ViewTab(label="View in 3D", permission="dcim.view_cable", weight=650)

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        cable = self.get_object(pk=pk)
        return render(
            request,
            "netbox_3dnetbox/viewer.html",
            {
                "object": cable,
                "tab": self.tab,
                "scene_scope": "cable",
                "scene_api_url": f"/api/plugins/3dnetbox/trace/cable/{cable.pk}/",
            },
        )


@register_model_view(Site, name="view_3d", path="3d")
class Site3DView(generic.ObjectView):
    queryset = Site.objects.all()
    tab = ViewTab(label="View in 3D", permission="dcim.view_site", weight=650)

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        site = self.get_object(pk=pk)
        return render(
            request,
            "netbox_3dnetbox/viewer.html",
            {
                "object": site,
                "tab": self.tab,
                "scene_scope": "site",
                "scene_api_url": f"/api/plugins/3dnetbox/scene/site/{site.pk}/",
            },
        )


@register_model_view(Location, name="view_3d", path="3d")
class Location3DView(generic.ObjectView):
    queryset = Location.objects.all()
    tab = ViewTab(label="View in 3D", permission="dcim.view_location", weight=650)

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        location = self.get_object(pk=pk)
        return render(
            request,
            "netbox_3dnetbox/viewer.html",
            {
                "object": location,
                "tab": self.tab,
                "scene_scope": "location",
                "scene_api_url": f"/api/plugins/3dnetbox/scene/location/{location.pk}/",
            },
        )
