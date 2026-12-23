"""ChoiceSet enumerations for 3DNetbox models and APIs."""

from __future__ import annotations

try:
    from utilities.choices import ChoiceSet
except ImportError:

    class ChoiceSet:  # type: ignore[no-redef]
        CHOICES: tuple[tuple[str, str], ...] = ()


class AssetKindChoices(ChoiceSet):
    KIND_GLB_LOD0 = "glb_lod0"
    KIND_GLB_LOD2 = "glb_lod2"
    KIND_FACEPLATE_SVG = "faceplate_svg"
    KIND_LOCAL_TEXTURE = "local_texture"
    KIND_LOCAL_GLB = "local_glb"

    CHOICES = (
        (KIND_GLB_LOD0, "Parametric GLB (LOD0)"),
        (KIND_GLB_LOD2, "Parametric GLB (LOD2)"),
        (KIND_FACEPLATE_SVG, "Procedural Faceplate SVG"),
        (KIND_LOCAL_TEXTURE, "Local Operator Texture"),
        (KIND_LOCAL_GLB, "Local Operator GLB"),
    )


class FidelityTierChoices(ChoiceSet):
    TIER_T0 = "T0"
    TIER_T1 = "T1"
    TIER_T2 = "T2"
    TIER_T3 = "T3"

    CHOICES = (
        (TIER_T0, "T0 — Dimensions & Generic Faceplate"),
        (TIER_T1, "T1 — Front/Rear Procedural Textures"),
        (TIER_T2, "T2 — Modeled Ports, Bays & Anchors"),
        (TIER_T3, "T3 — Flagship Removable & Exploded View"),
    )


class RedistributableChoices(ChoiceSet):
    YES = "yes"
    NO = "no"
    UNKNOWN = "unknown"

    CHOICES = (
        (YES, "Yes"),
        (NO, "No"),
        (UNKNOWN, "Unknown (treated as No)"),
    )


class MatchMethodChoices(ChoiceSet):
    SLUG = "slug"
    PART_NUMBER = "part_number"
    MANUAL_OVERRIDE = "manual_override"
    DIMENSION_FALLBACK = "dimension_fallback"

    CHOICES = (
        (SLUG, "DeviceType / RackType Slug"),
        (PART_NUMBER, "Part Number"),
        (MANUAL_OVERRIDE, "Manual Override"),
        (DIMENSION_FALLBACK, "Dimension-Based Fallback (T0)"),
    )


class FacilityObjectKindChoices(ChoiceSet):
    CRAC = "crac"
    CRAH = "crah"
    IN_ROW_COOLER = "in_row_cooler"
    RDHX = "rdhx"
    CDU = "cdu"
    LIQUID_MANIFOLD = "liquid_manifold"
    CONTAINMENT = "containment"
    CABLE_TRAY = "cable_tray"
    LADDER_RACK = "ladder_rack"
    FIBER_RUNNER = "fiber_runner"
    BUSWAY = "busway"
    BREAKER_PANEL = "breaker_panel"
    UPS_FREESTANDING = "ups_freestanding"
    BATTERY_CABINET = "battery_cabinet"
    FIRE_SUPPRESSION = "fire_suppression"
    SENSOR = "sensor"
    CAMERA = "camera"
    ACCESS_CONTROL = "access_control"
    GROUNDING_BAR = "grounding_bar"
    PERFORATED_TILE_ZONE = "perforated_tile_zone"

    CHOICES = (
        (CRAC, "CRAC (DX)"),
        (CRAH, "CRAH (Chilled Water)"),
        (IN_ROW_COOLER, "In-Row Cooling Unit"),
        (RDHX, "Rear-Door Heat Exchanger"),
        (CDU, "Liquid Cooling Distribution Unit (CDU)"),
        (LIQUID_MANIFOLD, "Liquid Cooling Manifold"),
        (CONTAINMENT, "Hot/Cold Aisle Containment"),
        (CABLE_TRAY, "Overhead Cable Tray"),
        (LADDER_RACK, "Ladder Rack"),
        (FIBER_RUNNER, "Overhead Fiber Runner"),
        (BUSWAY, "Overhead Power Busway"),
        (BREAKER_PANEL, "Breaker Panel / RPP"),
        (UPS_FREESTANDING, "Freestanding UPS"),
        (BATTERY_CABINET, "Battery Cabinet"),
        (FIRE_SUPPRESSION, "Clean-Agent Fire Suppression"),
        (SENSOR, "Environmental Sensor"),
        (CAMERA, "Security Camera"),
        (ACCESS_CONTROL, "Access Control Reader"),
        (GROUNDING_BAR, "Copper Grounding Bar (TMGB/TGB)"),
        (PERFORATED_TILE_ZONE, "Perforated Raised Floor Zone"),
    )


class SavedViewScopeChoices(ChoiceSet):
    SITE = "site"
    ROOM = "room"
    RACK = "rack"
    DEVICE = "device"

    CHOICES = (
        (SITE, "Site"),
        (ROOM, "Room Layout"),
        (RACK, "Rack"),
        (DEVICE, "Device"),
    )
