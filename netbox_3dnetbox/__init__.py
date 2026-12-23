"""3DNetbox — Interactive 3D datacenter & hardware visualization plugin for NetBox 4.7+."""

from __future__ import annotations

from typing import Any

__version__ = "0.1.0"

DEFAULT_PLUGIN_SETTINGS: dict[str, Any] = {
    "max_racks_per_page": 100,
    "default_lod_room": 2,
    "allow_svg_uploads": False,
    "max_upload_raster_bytes": 5 * 1024 * 1024,
    "max_upload_glb_bytes": 10 * 1024 * 1024,
    "max_upload_glb_triangles": 100_000,
    "features": {
        "heatmaps": False,
        "failure_impact": False,
        "what_if_placement": False,
        "airflow_conflict": False,
        "cable_length_routing": False,
        "walkthrough_exploded_measure": False,
        "changelog_time_travel": False,
        "qr_and_exports": False,
        "monitoring_overlay": False,
        # Approved Phase 4 proposals (ADR-011), each disabled until enabled by admin:
        "branch_diff_3d": False,
        "depth_collision_audit": False,
        "cable_bend_audit": False,
        "optical_polarity_preview": False,
        "offline_snapshot_export": False,
    },
    "monitoring": {
        "provider": None,  # "prometheus" | "zabbix" | None
        "base_url": None,
        "allowed_hosts": [],
        "allow_private_ips": False,
        "timeout_seconds": 3.0,
        "verify_tls": True,
    },
}

try:
    from netbox.plugins import PluginConfig
except ImportError:  # Allows offline unit testing of services without full NetBox installed

    class PluginConfig:  # type: ignore[no-redef]
        """Fallback stub only when netbox core is not on sys.path."""


class ThreeDNetboxConfig(PluginConfig):
    """NetBox 4.7 PluginConfig for 3DNetbox."""

    name = "netbox_3dnetbox"
    verbose_name = "3DNetbox"
    description = "Interactive 3D datacenter and hardware visualization driven by live NetBox data"
    version = __version__
    author = "3DNetbox Project"
    author_email = "maintainers@3dnetbox.local"
    base_url = "3dnetbox"
    min_version = "4.7.0"
    max_version = "4.7.99"
    required_settings: list[str] = []
    default_settings = DEFAULT_PLUGIN_SETTINGS
    graphql_schema = "graphql.schema"
    graphql_type_extensions = "graphql_extensions.type_extensions"
    graphql_filter_extensions = "graphql_extensions.filter_extensions"
    user_preferences = "preferences.preferences"
    search_indexes = "search.indexes"


config = ThreeDNetboxConfig
