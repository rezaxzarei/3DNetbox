"""NetBox 4.7 plugin navigation menu for 3DNetbox."""

from __future__ import annotations

from netbox.plugins import PluginMenu, PluginMenuItem

menu = PluginMenu(
    label="3DNetbox",
    groups=(
        (
            "Datacenter 3D",
            (
                PluginMenuItem(
                    link="plugins:netbox_3dnetbox:roomlayout_list",
                    link_text="Room Layouts",
                    permissions=["netbox_3dnetbox.view_roomlayout"],
                ),
                PluginMenuItem(
                    link="plugins:netbox_3dnetbox:rackplacement_list",
                    link_text="Rack Placements",
                    permissions=["netbox_3dnetbox.view_rackplacement"],
                ),
                PluginMenuItem(
                    link="plugins:netbox_3dnetbox:facilityobject_list",
                    link_text="Facility Objects",
                    permissions=["netbox_3dnetbox.view_facilityobject"],
                ),
                PluginMenuItem(
                    link="plugins:netbox_3dnetbox:savedview_list",
                    link_text="Saved Views",
                    permissions=["netbox_3dnetbox.view_savedview"],
                ),
            ),
        ),
        (
            "3D Asset Registry",
            (
                PluginMenuItem(
                    link="plugins:netbox_3dnetbox:assetrecord_list",
                    link_text="Asset Records",
                    permissions=["netbox_3dnetbox.view_assetrecord"],
                ),
                PluginMenuItem(
                    link="plugins:netbox_3dnetbox:modelmapping_list",
                    link_text="Model Mappings",
                    permissions=["netbox_3dnetbox.view_modelmapping"],
                ),
            ),
        ),
    ),
    icon_class="mdi mdi-cube-outline",
)
