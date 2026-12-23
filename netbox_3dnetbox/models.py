"""Minimal NetBox 4.7 PrimaryModel plugin models for 3DNetbox.

Only stores data NetBox core cannot store: asset registry, model mappings, room geometry,
rack placements, facility objects, and saved 3D views. All models inherit PrimaryModel
for changelog (ObjectChange), netbox-branching >= 1.2.4 support, tags, custom fields,
ownership, REST/GraphQL, search, and object-level permissions.
"""

from __future__ import annotations

from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from netbox.models import PrimaryModel

from netbox_3dnetbox.choices import (
    AssetKindChoices,
    FacilityObjectKindChoices,
    FidelityTierChoices,
    RedistributableChoices,
    SavedViewScopeChoices,
)


class AssetRecord(PrimaryModel):
    """Bundled CC0-1.0 or operator-imported local 3D/2D visual asset."""

    slug = models.SlugField(max_length=160, unique=True)
    name = models.CharField(max_length=200)
    asset_kind = models.CharField(max_length=32, choices=AssetKindChoices)
    catalog_ref = models.CharField(max_length=200, blank=True)
    fidelity_tier = models.CharField(
        max_length=4, choices=FidelityTierChoices, default=FidelityTierChoices.TIER_T0
    )
    bundled_path = models.CharField(max_length=300, blank=True)
    file = models.FileField(upload_to="3dnetbox/local_assets/", blank=True, null=True)
    sha256 = models.CharField(max_length=64)
    license = models.CharField(max_length=64, default="CC0-1.0")
    redistributable = models.CharField(
        max_length=16, choices=RedistributableChoices, default=RedistributableChoices.NO
    )
    is_local_upload = models.BooleanField(default=False)
    dimensions_mm = models.JSONField(default=dict, blank=True)
    triangle_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("slug",)
        permissions = [
            ("import_local_asset", "Can import local elevation images or 3D models"),
        ]

    def __str__(self) -> str:
        return str(self.name or self.slug)

    def get_absolute_url(self) -> str:
        return str(reverse("plugins:netbox_3dnetbox:assetrecord", args=[self.pk]))

    def clean(self) -> None:
        super().clean()
        if self.is_local_upload and self.redistributable == RedistributableChoices.YES:
            raise ValidationError("Local operator uploads must not be marked redistributable='yes'.")
        if self.bundled_path and (
            self.bundled_path.startswith("/")
            or "\\" in self.bundled_path
            or ".." in self.bundled_path.split("/")
            or "://" in self.bundled_path
        ):
            raise ValidationError("bundled_path must be a safe relative catalog path.")
        if not self.bundled_path and not self.file:
            raise ValidationError("Either bundled_path or an uploaded file must be set.")


class ModelMapping(PrimaryModel):
    """Explicit mapping between a NetBox DeviceType/ModuleType/RackType and 3DNetbox assets."""

    object_type = models.ForeignKey(
        to=ContentType,
        on_delete=models.CASCADE,
        limit_choices_to={"app_label": "dcim", "model__in": ("devicetype", "moduletype", "racktype")},
    )
    object_id = models.PositiveBigIntegerField()
    target_object = GenericForeignKey("object_type", "object_id")

    lod0_asset = models.ForeignKey(
        to=AssetRecord,
        on_delete=models.PROTECT,
        related_name="lod0_mappings",
    )
    lod2_asset = models.ForeignKey(
        to=AssetRecord,
        on_delete=models.SET_NULL,
        related_name="lod2_mappings",
        blank=True,
        null=True,
    )
    front_texture = models.ForeignKey(
        to=AssetRecord,
        on_delete=models.SET_NULL,
        related_name="front_texture_mappings",
        blank=True,
        null=True,
    )
    rear_texture = models.ForeignKey(
        to=AssetRecord,
        on_delete=models.SET_NULL,
        related_name="rear_texture_mappings",
        blank=True,
        null=True,
    )
    force_override = models.BooleanField(default=False)
    offset_mm = models.JSONField(default=list, blank=True)
    scale_factor = models.DecimalField(
        max_digits=6,
        decimal_places=4,
        default=1.0,
        validators=[MinValueValidator(0.05), MaxValueValidator(10.0)],
    )

    class Meta:
        ordering = ("object_type", "object_id")
        constraints = [
            models.UniqueConstraint(
                fields=("object_type", "object_id"),
                name="netbox_3dnetbox_modelmapping_unique_target",
            )
        ]

    def __str__(self) -> str:
        return f"{self.object_type.model}:{self.object_id} -> {self.lod0_asset.slug}"

    def get_absolute_url(self) -> str:
        return str(reverse("plugins:netbox_3dnetbox:modelmapping", args=[self.pk]))


class RoomLayout(PrimaryModel):
    """Physical datacenter room geometry associated with a NetBox Site and optional Location."""

    site = models.ForeignKey(to="dcim.Site", on_delete=models.PROTECT, related_name="room_layouts_3d")
    location = models.ForeignKey(
        to="dcim.Location",
        on_delete=models.PROTECT,
        related_name="room_layouts_3d",
        blank=True,
        null=True,
    )
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=120, unique=True)
    width_mm = models.PositiveIntegerField(default=12000, validators=[MinValueValidator(1000)])
    depth_mm = models.PositiveIntegerField(default=18000, validators=[MinValueValidator(1000)])
    ceiling_height_mm = models.PositiveIntegerField(default=3600, validators=[MinValueValidator(2000)])
    raised_floor_height_mm = models.PositiveIntegerField(default=600)
    tile_pitch_mm = models.PositiveIntegerField(default=600, validators=[MinValueValidator(300)])
    floor_polygon_mm = models.JSONField(default=list, blank=True)
    aisles = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ("site", "name")
        permissions = [
            ("export_snapshot", "Can export offline permission-filtered 3D room snapshots"),
        ]

    def __str__(self) -> str:
        return f"{self.site.name} / {self.name}"

    def get_absolute_url(self) -> str:
        return str(reverse("plugins:netbox_3dnetbox:roomlayout", args=[self.pk]))

    def clean(self) -> None:
        super().clean()
        if self.location and self.location.site_id != self.site_id:
            raise ValidationError("Location must belong to the selected Site.")


class RackPlacement(PrimaryModel):
    """Spatial placement (mm coordinates + rotation) of a NetBox Rack inside a RoomLayout."""

    room = models.ForeignKey(to=RoomLayout, on_delete=models.CASCADE, related_name="rack_placements")
    rack = models.OneToOneField(to="dcim.Rack", on_delete=models.CASCADE, related_name="placement_3d")
    x_mm = models.IntegerField(default=0)
    y_mm = models.IntegerField(default=0)
    z_mm = models.IntegerField(default=0)
    rotation_deg = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(359)]
    )
    aisle_label = models.CharField(max_length=64, blank=True)
    imported_from = models.CharField(max_length=32, default="native")

    class Meta:
        ordering = ("room", "rack")

    def __str__(self) -> str:
        return f"{self.rack.name} @ {self.room.name} ({self.x_mm}, {self.y_mm})"

    def get_absolute_url(self) -> str:
        return str(reverse("plugins:netbox_3dnetbox:rackplacement", args=[self.pk]))

    def clean(self) -> None:
        super().clean()
        if self.rack_id and self.room_id and self.rack.site_id != self.room.site_id:
            raise ValidationError("Rack must belong to the same Site as its RoomLayout.")


class FacilityObject(PrimaryModel):
    """Non-rack datacenter room infrastructure (CRAC, CDU, trays, containment, busway, sensors)."""

    room = models.ForeignKey(to=RoomLayout, on_delete=models.CASCADE, related_name="facility_objects")
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=32, choices=FacilityObjectKindChoices)
    x_mm = models.IntegerField(default=0)
    y_mm = models.IntegerField(default=0)
    z_mm = models.IntegerField(default=0)
    width_mm = models.PositiveIntegerField(default=600)
    height_mm = models.PositiveIntegerField(default=2000)
    depth_mm = models.PositiveIntegerField(default=1000)
    rotation_deg = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(359)]
    )
    path_points_mm = models.JSONField(default=list, blank=True)
    linked_object_type = models.ForeignKey(
        to=ContentType,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        limit_choices_to={"app_label": "dcim", "model__in": ("coolingsource", "powerpanel", "device")},
    )
    linked_object_id = models.PositiveBigIntegerField(blank=True, null=True)
    linked_object = GenericForeignKey("linked_object_type", "linked_object_id")

    class Meta:
        ordering = ("room", "name")

    def __str__(self) -> str:
        return f"{self.name} ({self.kind})"

    def get_absolute_url(self) -> str:
        return str(reverse("plugins:netbox_3dnetbox:facilityobject", args=[self.pk]))


class SavedView(PrimaryModel):
    """Saved 3D camera pose, active overlay, and filter preset."""

    name = models.CharField(max_length=120)
    scope_type = models.CharField(max_length=16, choices=SavedViewScopeChoices)
    scope_id = models.PositiveBigIntegerField()
    camera_position = models.JSONField(default=list)
    camera_target = models.JSONField(default=list)
    active_overlay = models.CharField(max_length=32, blank=True)
    visibility_flags = models.JSONField(default=dict, blank=True)
    is_shared = models.BooleanField(default=False)

    class Meta:
        ordering = ("name",)

    def __str__(self) -> str:
        return str(self.name)

    def get_absolute_url(self) -> str:
        return str(reverse("plugins:netbox_3dnetbox:savedview", args=[self.pk]))
