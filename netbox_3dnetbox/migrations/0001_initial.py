"""Initial reversible migration for netbox_3dnetbox (NetBox 4.7+)."""

from __future__ import annotations

import django.core.validators
import django.db.models.deletion
import taggit.managers
import utilities.json
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("contenttypes", "0002_remove_content_type_name"),
        ("dcim", "0252_default_ordering_tiebreakers"),
        ("extras", "0146_default_ordering_tiebreakers"),
        ("users", "0015_owner"),
    ]

    operations = [
        migrations.CreateModel(
            name="AssetRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                (
                    "custom_field_data",
                    models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder),
                ),
                ("description", models.CharField(blank=True, max_length=200)),
                ("comments", models.TextField(blank=True)),
                ("slug", models.SlugField(max_length=160, unique=True)),
                ("name", models.CharField(max_length=200)),
                ("asset_kind", models.CharField(max_length=32)),
                ("catalog_ref", models.CharField(blank=True, max_length=200)),
                ("fidelity_tier", models.CharField(default="T0", max_length=4)),
                ("bundled_path", models.CharField(blank=True, max_length=300)),
                ("file", models.FileField(blank=True, null=True, upload_to="3dnetbox/local_assets/")),
                ("sha256", models.CharField(max_length=64)),
                ("license", models.CharField(default="CC0-1.0", max_length=64)),
                ("redistributable", models.CharField(default="no", max_length=16)),
                ("is_local_upload", models.BooleanField(default=False)),
                ("dimensions_mm", models.JSONField(blank=True, default=dict)),
                ("triangle_count", models.PositiveIntegerField(default=0)),
                (
                    "owner",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="+",
                        to="users.owner",
                    ),
                ),
                (
                    "tags",
                    taggit.managers.TaggableManager(
                        related_name="%(app_label)s_%(class)s_tagged+",
                        through="extras.TaggedItem",
                        to="extras.Tag",
                    ),
                ),
            ],
            options={
                "ordering": ("slug",),
                "permissions": [("import_local_asset", "Can import local elevation images or 3D models")],
            },
        ),
        migrations.CreateModel(
            name="RoomLayout",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                (
                    "custom_field_data",
                    models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder),
                ),
                ("description", models.CharField(blank=True, max_length=200)),
                ("comments", models.TextField(blank=True)),
                ("name", models.CharField(max_length=120)),
                ("slug", models.SlugField(max_length=120, unique=True)),
                (
                    "width_mm",
                    models.PositiveIntegerField(default=12000, validators=[django.core.validators.MinValueValidator(1000)]),
                ),
                (
                    "depth_mm",
                    models.PositiveIntegerField(default=18000, validators=[django.core.validators.MinValueValidator(1000)]),
                ),
                (
                    "ceiling_height_mm",
                    models.PositiveIntegerField(default=3600, validators=[django.core.validators.MinValueValidator(2000)]),
                ),
                ("raised_floor_height_mm", models.PositiveIntegerField(default=600)),
                (
                    "tile_pitch_mm",
                    models.PositiveIntegerField(default=600, validators=[django.core.validators.MinValueValidator(300)]),
                ),
                ("floor_polygon_mm", models.JSONField(blank=True, default=list)),
                ("aisles", models.JSONField(blank=True, default=list)),
                (
                    "location",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="room_layouts_3d",
                        to="dcim.location",
                    ),
                ),
                (
                    "owner",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="+",
                        to="users.owner",
                    ),
                ),
                (
                    "site",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT, related_name="room_layouts_3d", to="dcim.site"
                    ),
                ),
                (
                    "tags",
                    taggit.managers.TaggableManager(
                        related_name="%(app_label)s_%(class)s_tagged+",
                        through="extras.TaggedItem",
                        to="extras.Tag",
                    ),
                ),
            ],
            options={
                "ordering": ("site", "name"),
                "permissions": [("export_snapshot", "Can export offline permission-filtered 3D room snapshots")],
            },
        ),
        migrations.CreateModel(
            name="ModelMapping",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                (
                    "custom_field_data",
                    models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder),
                ),
                ("description", models.CharField(blank=True, max_length=200)),
                ("comments", models.TextField(blank=True)),
                ("object_id", models.PositiveBigIntegerField()),
                ("force_override", models.BooleanField(default=False)),
                ("offset_mm", models.JSONField(blank=True, default=list)),
                (
                    "scale_factor",
                    models.DecimalField(
                        decimal_places=4,
                        default=1.0,
                        max_digits=6,
                        validators=[
                            django.core.validators.MinValueValidator(0.05),
                            django.core.validators.MaxValueValidator(10.0),
                        ],
                    ),
                ),
                (
                    "front_texture",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="front_texture_mappings",
                        to="netbox_3dnetbox.assetrecord",
                    ),
                ),
                (
                    "lod0_asset",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="lod0_mappings",
                        to="netbox_3dnetbox.assetrecord",
                    ),
                ),
                (
                    "lod2_asset",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="lod2_mappings",
                        to="netbox_3dnetbox.assetrecord",
                    ),
                ),
                (
                    "object_type",
                    models.ForeignKey(
                        limit_choices_to={"app_label": "dcim", "model__in": ("devicetype", "moduletype", "racktype")},
                        on_delete=django.db.models.deletion.CASCADE,
                        to="contenttypes.contenttype",
                    ),
                ),
                (
                    "owner",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="+",
                        to="users.owner",
                    ),
                ),
                (
                    "rear_texture",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name="rear_texture_mappings",
                        to="netbox_3dnetbox.assetrecord",
                    ),
                ),
                (
                    "tags",
                    taggit.managers.TaggableManager(
                        related_name="%(app_label)s_%(class)s_tagged+",
                        through="extras.TaggedItem",
                        to="extras.Tag",
                    ),
                ),
            ],
            options={"ordering": ("object_type", "object_id")},
        ),
        migrations.AddConstraint(
            model_name="modelmapping",
            constraint=models.UniqueConstraint(
                fields=("object_type", "object_id"), name="netbox_3dnetbox_modelmapping_unique_target"
            ),
        ),
        migrations.CreateModel(
            name="RackPlacement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                (
                    "custom_field_data",
                    models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder),
                ),
                ("description", models.CharField(blank=True, max_length=200)),
                ("comments", models.TextField(blank=True)),
                ("x_mm", models.IntegerField(default=0)),
                ("y_mm", models.IntegerField(default=0)),
                ("z_mm", models.IntegerField(default=0)),
                (
                    "rotation_deg",
                    models.PositiveSmallIntegerField(
                        default=0,
                        validators=[
                            django.core.validators.MinValueValidator(0),
                            django.core.validators.MaxValueValidator(359),
                        ],
                    ),
                ),
                ("aisle_label", models.CharField(blank=True, max_length=64)),
                ("imported_from", models.CharField(default="native", max_length=32)),
                (
                    "owner",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="+",
                        to="users.owner",
                    ),
                ),
                (
                    "rack",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE, related_name="placement_3d", to="dcim.rack"
                    ),
                ),
                (
                    "room",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="rack_placements",
                        to="netbox_3dnetbox.roomlayout",
                    ),
                ),
                (
                    "tags",
                    taggit.managers.TaggableManager(
                        related_name="%(app_label)s_%(class)s_tagged+",
                        through="extras.TaggedItem",
                        to="extras.Tag",
                    ),
                ),
            ],
            options={"ordering": ("room", "rack")},
        ),
        migrations.CreateModel(
            name="FacilityObject",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                (
                    "custom_field_data",
                    models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder),
                ),
                ("description", models.CharField(blank=True, max_length=200)),
                ("comments", models.TextField(blank=True)),
                ("name", models.CharField(max_length=120)),
                ("kind", models.CharField(max_length=32)),
                ("x_mm", models.IntegerField(default=0)),
                ("y_mm", models.IntegerField(default=0)),
                ("z_mm", models.IntegerField(default=0)),
                ("width_mm", models.PositiveIntegerField(default=600)),
                ("height_mm", models.PositiveIntegerField(default=2000)),
                ("depth_mm", models.PositiveIntegerField(default=1000)),
                (
                    "rotation_deg",
                    models.PositiveSmallIntegerField(
                        default=0,
                        validators=[
                            django.core.validators.MinValueValidator(0),
                            django.core.validators.MaxValueValidator(359),
                        ],
                    ),
                ),
                ("path_points_mm", models.JSONField(blank=True, default=list)),
                ("linked_object_id", models.PositiveBigIntegerField(blank=True, null=True)),
                (
                    "linked_object_type",
                    models.ForeignKey(
                        blank=True,
                        limit_choices_to={"app_label": "dcim", "model__in": ("coolingsource", "powerpanel", "device")},
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="contenttypes.contenttype",
                    ),
                ),
                (
                    "owner",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="+",
                        to="users.owner",
                    ),
                ),
                (
                    "room",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="facility_objects",
                        to="netbox_3dnetbox.roomlayout",
                    ),
                ),
                (
                    "tags",
                    taggit.managers.TaggableManager(
                        related_name="%(app_label)s_%(class)s_tagged+",
                        through="extras.TaggedItem",
                        to="extras.Tag",
                    ),
                ),
            ],
            options={"ordering": ("room", "name")},
        ),
        migrations.CreateModel(
            name="SavedView",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ("created", models.DateTimeField(auto_now_add=True, null=True)),
                ("last_updated", models.DateTimeField(auto_now=True, null=True)),
                (
                    "custom_field_data",
                    models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder),
                ),
                ("description", models.CharField(blank=True, max_length=200)),
                ("comments", models.TextField(blank=True)),
                ("name", models.CharField(max_length=120)),
                ("scope_type", models.CharField(max_length=16)),
                ("scope_id", models.PositiveBigIntegerField()),
                ("camera_position", models.JSONField(default=list)),
                ("camera_target", models.JSONField(default=list)),
                ("active_overlay", models.CharField(blank=True, max_length=32)),
                ("visibility_flags", models.JSONField(blank=True, default=dict)),
                ("is_shared", models.BooleanField(default=False)),
                (
                    "owner",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="+",
                        to="users.owner",
                    ),
                ),
                (
                    "tags",
                    taggit.managers.TaggableManager(
                        related_name="%(app_label)s_%(class)s_tagged+",
                        through="extras.TaggedItem",
                        to="extras.Tag",
                    ),
                ),
            ],
            options={"ordering": ("name",)},
        ),
    ]
