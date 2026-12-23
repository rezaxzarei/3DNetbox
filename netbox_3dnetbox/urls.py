"""URL routes for 3DNetbox plugin web views."""

from __future__ import annotations

from django.urls import path

from netbox_3dnetbox import views

urlpatterns = [
    path("assets/", views.AssetRecordListView.as_view(), name="assetrecord_list"),
    path("assets/add/", views.AssetRecordEditView.as_view(), name="assetrecord_add"),
    path("assets/<int:pk>/", views.AssetRecordView.as_view(), name="assetrecord"),
    path("assets/<int:pk>/edit/", views.AssetRecordEditView.as_view(), name="assetrecord_edit"),
    path("assets/<int:pk>/delete/", views.AssetRecordDeleteView.as_view(), name="assetrecord_delete"),
    path("mappings/", views.ModelMappingListView.as_view(), name="modelmapping_list"),
    path("mappings/add/", views.ModelMappingEditView.as_view(), name="modelmapping_add"),
    path("mappings/<int:pk>/", views.ModelMappingView.as_view(), name="modelmapping"),
    path("mappings/<int:pk>/edit/", views.ModelMappingEditView.as_view(), name="modelmapping_edit"),
    path("mappings/<int:pk>/delete/", views.ModelMappingDeleteView.as_view(), name="modelmapping_delete"),
    path("rooms/", views.RoomLayoutListView.as_view(), name="roomlayout_list"),
    path("rooms/add/", views.RoomLayoutEditView.as_view(), name="roomlayout_add"),
    path("rooms/<int:pk>/", views.RoomLayoutView.as_view(), name="roomlayout"),
    path("rooms/<int:pk>/edit/", views.RoomLayoutEditView.as_view(), name="roomlayout_edit"),
    path("rooms/<int:pk>/delete/", views.RoomLayoutDeleteView.as_view(), name="roomlayout_delete"),
    path("placements/", views.RackPlacementListView.as_view(), name="rackplacement_list"),
    path("placements/add/", views.RackPlacementEditView.as_view(), name="rackplacement_add"),
    path("placements/<int:pk>/", views.RackPlacementView.as_view(), name="rackplacement"),
    path("placements/<int:pk>/edit/", views.RackPlacementEditView.as_view(), name="rackplacement_edit"),
    path("placements/<int:pk>/delete/", views.RackPlacementDeleteView.as_view(), name="rackplacement_delete"),
    path("facility/", views.FacilityObjectListView.as_view(), name="facilityobject_list"),
    path("facility/add/", views.FacilityObjectEditView.as_view(), name="facilityobject_add"),
    path("facility/<int:pk>/", views.FacilityObjectView.as_view(), name="facilityobject"),
    path("facility/<int:pk>/edit/", views.FacilityObjectEditView.as_view(), name="facilityobject_edit"),
    path("facility/<int:pk>/delete/", views.FacilityObjectDeleteView.as_view(), name="facilityobject_delete"),
    path("views/", views.SavedViewListView.as_view(), name="savedview_list"),
    path("views/add/", views.SavedViewEditView.as_view(), name="savedview_add"),
    path("views/<int:pk>/", views.SavedViewView.as_view(), name="savedview"),
    path("views/<int:pk>/edit/", views.SavedViewEditView.as_view(), name="savedview_edit"),
    path("views/<int:pk>/delete/", views.SavedViewDeleteView.as_view(), name="savedview_delete"),
]
