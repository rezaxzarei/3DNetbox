"""User preferences registered in NetBox 4.7 Preferences -> Plugins."""

from __future__ import annotations

from users.preferences import UserPreference

preferences = {
    "default_camera_preset": UserPreference(
        label="3DNetbox Default Camera",
        choices=(("iso", "Isometric (3/4)"), ("front", "Front"), ("rear", "Rear")),
        default="iso",
        description="Initial camera angle when opening a 3D rack or room view.",
    ),
    "prefer_2d_fallback": UserPreference(
        label="Prefer 2D SVG Fallback",
        choices=((False, "Use 3D WebGL when available"), (True, "Always use 2D SVG fallback")),
        default=False,
        description="Force lightweight 2D SVG elevations instead of WebGL 3D.",
    ),
}
