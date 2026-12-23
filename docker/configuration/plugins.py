"""NetBox 4.7.7 plugin configuration for Dockerized development & integration testing."""

PLUGINS = ["netbox_3dnetbox"]

PLUGINS_CONFIG = {
    "netbox_3dnetbox": {
        "max_racks_per_page": 100,
        "allow_svg_uploads": False,
        "features": {
            "heatmaps": True,
            "failure_impact": True,
            "what_if_placement": True,
            "airflow_conflict": True,
            "cable_length_routing": True,
            "walkthrough_exploded_measure": True,
            "changelog_time_travel": False,
            "qr_and_exports": True,
            "monitoring_overlay": False,
            "branch_diff_3d": True,
            "depth_collision_audit": True,
            "cable_bend_audit": True,
            "optical_polarity_preview": True,
            "offline_snapshot_export": True,
        },
    }
}
