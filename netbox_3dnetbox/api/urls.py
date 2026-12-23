"""REST API URL routing for netbox_3dnetbox."""

from __future__ import annotations

from django.urls import path
from netbox.api.routers import NetBoxRouter

from netbox_3dnetbox.api import views

router = NetBoxRouter()
router.register("assets", views.AssetRecordViewSet)
router.register("mappings", views.ModelMappingViewSet)
router.register("rooms", views.RoomLayoutViewSet)
router.register("placements", views.RackPlacementViewSet)
router.register("facility-objects", views.FacilityObjectViewSet)
router.register("saved-views", views.SavedViewViewSet)

urlpatterns = [
    *router.urls,
    path("assets/<int:pk>/file/", views.AssetFileAPIView.as_view(), name="asset_file"),
    path("scene/rack/<int:pk>/", views.RackSceneAPIView.as_view(), name="scene_rack"),
    path("scene/device/<int:pk>/", views.DeviceSceneAPIView.as_view(), name="scene_device"),
    path("scene/room/<int:pk>/", views.RoomSceneAPIView.as_view(), name="scene_room"),
    path("scene/site/<int:pk>/", views.SiteSceneAPIView.as_view(), name="scene_site"),
    path("scene/location/<int:pk>/", views.LocationSceneAPIView.as_view(), name="scene_location"),
    path("trace/cable/<int:pk>/", views.CableTraceAPIView.as_view(), name="trace_cable"),
    path("analytics/rack/<int:pk>/", views.RackAnalyticsAPIView.as_view(), name="analytics_rack"),
    path("upload/local-asset/", views.LocalAssetUploadAPIView.as_view(), name="upload_local_asset"),
    path("import/netbox-floorplan/", views.FloorplanImportAPIView.as_view(), name="import_floorplan"),
    path("export/snapshot/rack/<int:pk>/", views.SnapshotExportAPIView.as_view(), name="export_snapshot_rack"),
]
