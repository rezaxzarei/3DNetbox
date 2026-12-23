# 3DNetbox — Architecture, Data Model & UX Design Document

**Version:** `1.0.0` (Phase 4 Gate Deliverable)
**Date:** `2026-12-22`
**Target Platform:** NetBox `>=4.7.0, <4.8.0` (verified `v4.7.7`), Python `3.12–3.14`, Django `6.1.*`, PostgreSQL `15+` (`ltree`), Redis `6.0+`.
**Distribution / Package:** `netbox-3dnetbox` / `netbox_3dnetbox` (Display: `3DNetbox`).
**Licenses (`ADR-004`):** `Apache-2.0` (code), `CC0-1.0` (original catalog & generated 3D/SVG assets).

---

## 1. High-Level Architecture

3DNetbox separates **offline catalog/asset build** from **online NetBox runtime** behind versioned JSON schemas (`v1`). The NetBox plugin **never** crawls external sites, makes zero outbound CDN calls, and bundles its TypeScript/Three.js frontend and compiled `CC0-1.0` catalog/GLB assets directly inside the wheel (`ADR-008`) for air-gapped operation.

```mermaid
flowchart LR
    subgraph Offline["Offline Build Pipeline (outside NetBox process)"]
        DTL["devicetype-library + Official Datasheets"] --> ING["tools/ingest/ (Schema v1)"]
        ING --> CAT["catalog/vendors + catalog/standards"]
        CAT --> GEN["tools/generate/ (GLB 2.0 + SVGs)"]
        GEN --> GATE["Release License & GLB Gate"]
        GATE --> PKG["Bundled inside netbox-3dnetbox wheel"]
    end

    subgraph Runtime["NetBox 4.7.x Runtime (Air-Gapped)"]
        NB["NetBox Core ORM (dcim, circuits, core)"]
        PL["netbox_3dnetbox Django Plugin"]
        REST["Scene & CRUD REST API + GraphQL"]
        UI["TypeScript + Three.js Local Bundle (+ 2D SVG Fallback)"]
        NB --> PL
        PKG --> PL
        PL --> REST
        REST --> UI
    end
```

### Architectural Boundaries & Invariants
1. **Zero NetBox Core Monkey-Patching:** Uses strictly public `netbox.plugins` APIs (`PluginConfig`, `PrimaryModel`, `register_model_view`, `ViewTab`, `PluginTemplateExtension`, `RestrictedQuerySet`, `RestrictedPrefetch`, `graphql.py`, `graphql_extensions.py` with `strawberry.lazy()`, `preferences.py`, `django-rq` `jobs.py`).
2. **Per-User Security Boundary (`ADR-002`):** Every view, REST endpoint, GraphQL field, aggregate count, cable trace hop, and export filters NetBox core and plugin querysets via `.restrict(request.user, action)`.
3. **Versioned Contracts:**
   - Catalog Schema: `catalog/schema/v1/` (`1.0.0`)
   - Scene API Payload Schema: `netbox_3dnetbox/schemas/scene_v1.json` (`1.0.0`) — decouples Django serialization from Three.js rendering.

---

## 2. NetBox 4.7.x Core Data Mapping

| NetBox 4.7 Model | 3DNetbox Mapping & 4.7-Specific Handling |
|---|---|
| `dcim.Region` / `dcim.Site` / `dcim.Location` | Hierarchical navigation tree using v4.7 `ltree` (`NestedLtreeGroupModel`). `Site` and `Location` receive a **"View in 3D"** `ViewTab` showing associated `RoomLayout`s and placed/unplaced racks. |
| `dcim.RackGroup` | Reintroduced in v4.6; mapped to visual **row / aisle** groupings inside a `RoomLayout`. |
| `dcim.Rack` & `dcim.RackType` | **4.7 rule:** Resolve `form_factor`, `width`, `u_height`, `starting_unit`, `desc_units`, `outer_width`, `outer_height`, `outer_depth`, `outer_unit`, `mounting_depth`, `cooling_capability`, `cooling_capacity` from **`rack.rack_type` first**, falling back to deprecated `rack.*` fields for legacy unassigned racks, then EIA-310-D defaults (`600×1070 mm`, `42U`). |
| `dcim.Device` & `dcim.DeviceType` | Mounted at exact `device.position` (half-U precision: `0.5U = 22.225 mm`), `device.face` (`front`/`rear`), `u_height`, `is_full_depth`, `airflow`, v4.7 `cooling_method` (`air`/`liquid`/`hybrid`/`immersion`), and v4.7 `end_of_life` date. Child devices (`parent_bay`) mount inside their parent chassis's `bay:<name>` GLB node! |
| `dcim.Module`, `ModuleType`, `ModuleBay`, `ModuleBayType` | Installed `Module`s load into their parent device's `bay:<module_bay.name>` GLB anchor node; v4.7 `ModuleBayType` compatibility (`is_bay_compatible` / `is_module_compatible`) surfaced in inspector & what-if checks. |
| `dcim.InventoryItem` | Legacy read-only support (deprecated for new DTL entries since v4.3); displayed in device detail drawer where present. |
| `Interface`, `ConsolePort`, `ConsoleServerPort`, `PowerPort`, `PowerOutlet`, `FrontPort`, `RearPort`, `PortMapping` | Mapped 1:1 by exact NetBox component name to `port:<component_name>` GLB anchor nodes for click-to-inspect and exact 3D cable termination attachment. |
| `dcim.Cable`, `CableBundle`, `CablePath` | Renders physical splines using `cable.type` (TIA-598-D fiber jacket color, copper/DAC/power thickness), `cable.color` override, `cable.length`, `cable.bundle` (grouping into managed bundles), and **all 30 NetBox 4.7 `Cable.profile` classes** (single, trunk, breakout `1C2P:2C1P`–`1C8P:8C1P`, shuffle). Uses `CableTermination._rack_id` for single-query room-level cable fetches and `CablePath` for permission-filtered end-to-end traces across front↔rear patch panel mappings. |
| `circuits.Circuit` / `CircuitTermination` | Highlighted in Site & Room views and included in end-to-end cable traces when user holds `circuits.view_circuit`. |
| `dcim.PowerPanel` & `dcim.PowerFeed` | Mapped to rack power feeds, breaker panels, and failure-impact graphs (`PowerPort.get_power_draw()` resolved level-by-level in bulk, never per-port N+1). |
| `dcim.CoolingSource`, `CoolingFeed`, `CoolingIntake`, `CoolingOutflow` | **New in v4.7:** Rendered as cooling loops from `CoolingSource` (chiller/CDU/CRAC) via `CoolingFeed` to `Rack` and device `CoolingIntake`/`CoolingOutflow` ports for liquid/hybrid cooling visualization and cooling heatmaps. |

### Deterministic 4-Step Model Matching Pipeline

For every NetBox `DeviceType`, `ModuleType`, or `RackType`, the backend resolves its 3D asset in strict order and returns **`match_method`** in the Scene API so the UI always displays a transparent badge:

1. **`slug`:** Exact match of `object.slug` against bundled catalog index (`catalog/vendors/*.json` → `AssetRecord`).
2. **`part_number`:** Normalized case-insensitive match of `object.part_number` against catalog `part_number` index.
3. **`manual_override`:** Explicit `ModelMapping` record created by an administrator (note: `ModelMapping.force_override = True` also allows an admin to intentionally override a default `slug`/`part_number` match with a custom local GLB/texture).
4. **`dimension_fallback`:** Parametric T0 generator using `u_height × 44.45 mm`, `is_full_depth` (`700 mm` full / `350 mm` half), and standard 19" width (`482.6 mm`), ensuring **nothing ever renders as missing**.

---

## 3. Minimal Plugin Data Model (`netbox_3dnetbox/models.py`)

We add **only** the 6 models NetBox core cannot store. Every model inherits from `netbox.models.PrimaryModel` (giving `tags`, `custom_fields`, `owner`, `description`, `comments`, `ObjectChange` changelog, **automatic `netbox-branching >= 1.2.4` compatibility**, REST/GraphQL/tables/filtersets/search/permissions):

1. **`AssetRecord(PrimaryModel)`**
   - Stores catalog & operator-imported 3D/2D assets: `slug` (unique), `asset_kind` (`glb_lod0`, `glb_lod2`, `faceplate_svg`, `local_texture`, `local_glb`), `catalog_ref`, `fidelity_tier` (`T0`–`T3`), `file` (`FileField` for local uploads) / `bundled_path` (read-only static path for shipped `CC0-1.0` assets), `sha256` (64-char hex), `license`, `redistributable` (`yes`/`no`/`unknown`), `is_local_upload` (`bool`), `dimensions_mm` (`JSONField`), `triangle_count` (`int`).
   - Custom `Meta.permissions`: `[('import_local_asset', 'Can import local images or 3D models')]`.
2. **`ModelMapping(PrimaryModel)`**
   - Maps a NetBox `DeviceType`, `ModuleType`, or `RackType` (via `object_type` `ForeignKey(ContentType)` + `object_id` GFK, unique constraint) to an `AssetRecord` (`lod0_asset`, optional `lod2_asset`, optional `front_texture`, `rear_texture`), plus `force_override` (`bool`), `offset_mm` (`JSONField`: `[x, y, z]`), `scale_factor` (`DecimalField`, default `1.0`).
3. **`RoomLayout(PrimaryModel)`**
   - Spatial container linked to `site` (`FK(dcim.Site)`) and optional `location` (`FK(dcim.Location)`, validated to belong to `site`): `name`, `slug`, `width_mm`, `depth_mm`, `ceiling_height_mm`, `raised_floor_height_mm`, `tile_pitch_mm` (default `600`), `floor_polygon_mm` (`JSONField`, optional non-rectangular outline), `aisles` (`JSONField`: hot/cold aisle rectangles).
4. **`RackPlacement(PrimaryModel)`**
   - Places a `dcim.Rack` (`OneToOneField` or unique per `room`) inside a `RoomLayout`: `room` (`FK(RoomLayout)`), `rack` (`FK(dcim.Rack)`), `x_mm`, `y_mm`, `z_mm` (default `0`), `rotation_deg` (`0`/`90`/`180`/`270` or arbitrary `0–359`), `aisle_label`, `imported_from` (`native` | `netbox_floorplan`).
5. **`FacilityObject(PrimaryModel)`**
   - Spatial datacenter room infrastructure: `room` (`FK(RoomLayout)`), `name`, `kind` (`crac`, `crah`, `in_row_cooler`, `rdhx`, `cdu`, `liquid_manifold`, `containment`, `cable_tray`, `ladder_rack`, `fiber_runner`, `busway`, `breaker_panel`, `ups_freestanding`, `battery_cabinet`, `fire_suppression`, `sensor`, `camera`, `access_control`, `grounding_bar`, `perforated_tile_zone`), `x_mm`, `y_mm`, `z_mm`, `width_mm`, `height_mm`, `depth_mm`, `rotation_deg`, `path_points_mm` (for overhead trays/busway/fiber runners), optional `linked_object_type` + `linked_object_id` (links to NetBox `CoolingSource`, `PowerPanel`, or `Device`).
6. **`SavedView(PrimaryModel)`**
   - Saved camera bookmarks & overlay presets: `name`, `scope_type` (`site`, `room`, `rack`, `device`), `scope_id`, `camera_position`, `camera_target`, `active_overlay`, `visibility_flags`, `is_shared` (`bool`).

---

## 4. API & Integration Surface

### 4.1 Web Views & NetBox UI Tabs
- `@register_model_view(Rack, name="view_3d", path="3d")` → **`View in 3D` tab** on every Rack page
- `@register_model_view(Device, name="view_3d", path="3d")` → **`View in 3D` tab** on every Device page (loads its parent rack centered & focused on the device, or standalone device view if unracked)
- `@register_model_view(Cable, name="view_3d", path="3d")` → **`View in 3D` tab** on every Cable page (renders end-to-end traced path)
- `@register_model_view(Site, name="view_3d", path="3d")` & `@register_model_view(Location, name="view_3d", path="3d")` → **`View in 3D` tab** showing rooms & 3D floorplans
- Navigation menu (`PluginMenu`): Rooms, Rack Placements, Facility Objects, Asset Registry, Model Mappings, Saved Views, Floorplan Importer.

### 4.2 REST API (`/api/plugins/3dnetbox/`)
- Standard `NetBoxModelViewSet` CRUD endpoints for all 6 plugin models (with v4.6/4.7 `ETag`/`If-Match` and cursor pagination `?start=`).
- Specialized read-only Scene & Trace endpoints (all strictly enforcing `.restrict(request.user, 'view')`):
  - `GET /api/plugins/3dnetbox/scene/rack/<int:pk>/` — Complete rack elevation, devices, child blades, installed modules, intra-rack cables, power & cooling feeds.
  - `GET /api/plugins/3dnetbox/scene/room/<int:pk>/?lod=2&limit=50&start=<id>` — Paginated room scene with racks, spatial coordinates, facility objects, and inter-rack cable bundles.
  - `GET /api/plugins/3dnetbox/scene/site/<int:pk>/` — Site overview with rooms, rack summaries, and inter-room circuits.
  - `GET /api/plugins/3dnetbox/trace/cable/<int:pk>/` — Permission-filtered end-to-end cable path hops (redacts/stops at unauthorized objects).
  - `GET /api/plugins/3dnetbox/assets/<int:pk>/file/` — Serves verified local or bundled asset with `X-Content-Type-Options: nosniff` and strict MIME type.
  - `POST /api/plugins/3dnetbox/import/netbox-floorplan/` — One-way read-only importer reading `netbox_floorplan.models.Floorplan` via optional runtime `apps.get_model()` (zero hard dependency, zero LGPL code reuse; `ADR-009`).

### 4.3 GraphQL (`graphql.py` & `graphql_extensions.py`)
- `graphql.py`: Exposes Strawberry types & queries for all 6 plugin models with `RestrictedQuerySet`.
- `graphql_extensions.py` (NetBox 4.7 API): Extends `dcim.Rack` (`placement_3d`), `dcim.DeviceType` (`model_mapping_3d`), and `dcim.Location` (`room_layouts_3d`) using **`strawberry.lazy(...)`** and `RestrictedPrefetch` (never importing core GraphQL modules at module level).

---

## 5. Frontend Architecture & Performance Engineering

- **Stack:** TypeScript (`strict: true`, ESLint) + **Three.js** bundled locally via Vite into `netbox_3dnetbox/static/netbox_3dnetbox/dist/` (zero CDN, zero `eval`, CSP-compatible, air-gapped).
- **Theme Sync:** Reads `window.localStorage['netbox-color-mode']` on boot and listens to `netbox.colorModeChanged` to switch studio background, grid lines, labels, and HUD panels seamlessly between Light and Dark modes.
- **2D Fallback without WebGL:** Probes `canvas.getContext('webgl2') || canvas.getContext('webgl')`; if unavailable or context lost, transparently mounts `Fallback2DViewer` rendering interactive SVG rack elevations (using our shipped `CC0-1.0` procedural faceplates) and 2D room grid plans with click-to-inspect and cable trace lists.

### Performance Budget Plan (`200 racks / 5,000 devices / 20,000 cables` on Reference Hardware `ADR-010`)
Target: **First render `< 5.0 s`**, **Navigation `>= 30 fps`** on integrated GPU (Apple M-series / Intel Iris Xe at 1080p) + 4-core/8GB NetBox server.

1. **Three-Tier LOD Switching:**
   - **Room scale (`LOD2`, distance `> 6 m`):** Single `InstancedMesh` for cabinet frames + single `InstancedMesh` for device blocks (`24` tris/device) + packed 2D canvas texture atlas for rack/aisle labels + bundled tray-routed cable ribbons (<= 400 draw calls total for 200 racks!).
   - **Aisle scale (`LOD1`, `2–6 m`):** Procedural faceplate texture atlas + open-door cabinet frames + primary inter-rack cables.
   - **Rack / Device focus (`LOD0`, `< 2 m`):** Lazy-loaded T2/T3 `.glb` models with instanced reusable parts (`catalog/assets/parts/*.glb`), installed modules, and individual port-to-port cable splines snapped to `port:<name>` anchors.
2. **Texture Atlas Packing:** All dynamic text labels and T0/T1 faceplates pack into shared `2048×2048` texture atlases (avoiding the 352 MB / 4 s texture-upload stall observed in `netbox-spatial-lens`).
3. **Three.js Rendering Optimizations:**
   - Dynamic camera `near` / `far` planes scaled to scene bounding sphere (prevents z-fighting across 20 m rooms).
   - On-demand render loop (`requestRender()`) + cached shadow maps (only re-rendered when scene geometry changes, not on camera orbit).
   - OrbitControls damping disabled at millimetre rack scale; raycasting filters strictly on `object.visible`.
4. **Backend Query & Caching Optimizations:**
   - Cursor-paginated room scene API (`?start=`), `select_related`/`prefetch_related` with `only()`, `CableTermination._rack_id` bulk fetch, and `django-rq` background pre-computation of immutable catalog geometry indices. (User-scoped inventory payloads are **never** cached globally across different users.)

---

## 6. UX & Accessibility Specification

- **Interaction Grammar:**
  - **Hover:** Lightweight non-blocking tooltip (name, role, U-position, match method badge, action hint).
  - **Single Click:** Selects rack / device / module / port / cable; populates right-hand **NetBox Details Drawer** (all NetBox strings rendered via `textContent`, never `innerHTML`) with clickable "Open in NetBox" link.
  - **Search & Fly-To (`/` shortcut):** Instant client + server permission-filtered search across racks, devices, cables, and ports with smooth camera fly-to.
  - **Camera Controls:** Front (`1`), Rear (`2`), Isometric (`3`), Fit Selection (`F`), Reset (`R`), Orbit/Pan/Zoom, and Rack-Door Transparency toggle.
- **Accessibility (WCAG 2.1 AA):**
  - Full keyboard control for search, object list navigation, camera presets, and drawer controls; visible focus rings.
  - `aria-live="polite"` region announcing selected object and cable-trace hop count for screen readers.
  - Colorblind-safe palettes (Viridis / Okabe-Ito) for heatmaps, plus pattern/label indicators (never color alone).
  - Respects `prefers-reduced-motion` (instant camera transitions instead of animated fly-to).

---

## 7. Feature Scope: MVP vs. Feature-Flagged Later vs. Proposed New Features

### 7.1 MVP (Phase 5 Core)
- Rack, Room, and Site 3D views (plus Room Layout Editor for rack placement)
- Front / Rear / Isometric presets and Orbit navigation
- Click for NetBox Details drawer (with model `match_method` badge)
- Search and fly-to
- Cable rendering (with 4.7 `Cable.profile` & `CableBundle` support) + end-to-end permission-filtered trace
- **"View in 3D"** tab on Rack, Device, Cable, Site, and Location pages
- Light & Dark theme sync with NetBox
- 2D SVG fallback when WebGL is unavailable
- Operator Local Asset Importer (hardened per `LOCAL_ASSET_IMPORTER.md`)
- One-way read-only rack-coordinate importer from `netbox-floorplan-plugin` (`ADR-009`)

### 7.2 Later Features (Each Behind `PLUGINS_CONFIG['netbox_3dnetbox']['features'][...]`)
- Heatmaps: power, cooling (`v4.7 CoolingFeed`), space, weight, port utilization, lifecycle/EOL (`v4.7 end_of_life`)
- Failure impact highlighting (PDU, PowerFeed, CoolingSource, or switch/device)
- What-if placement with U-space, power, weight, and airflow validation
- Airflow & hot/cold aisle conflict detection
- Cable length estimation & overhead tray routing
- Walkthrough mode, T3 exploded view, 3D measuring tool
- Change-log time travel & NetBox Branching awareness
- QR labels + export to PNG, SVG, and glTF
- Optional monitoring overlay (Zabbix, Prometheus) via allow-listed server-side connector

### 7.3 Original Feature Proposals (Awaiting Explicit Approval — Not Built Without Sign-Off)

| # | Proposed Feature | Operator Value | Engineering Cost | Risk & Mitigation |
|---|---|---|---|---|
| **P1** | **3D Branch Diff View (NetBox Branching Visual Comparison)** | Renders a planned NetBox Branch side-by-side or overlaid against `main` (green = added devices/cables, red = removed, amber = moved), catching rack collisions before merging a change. | **Medium** (leverages `netbox-branching >= 1.2.4` schema diff API + material tinting) | **Low** — requires `netbox-branching` installed; gracefully hidden when absent. |
| **P2** | **Automated Depth & Rear-PDU Collision Audit** | Compares verified catalog `depth_mm` against `RackType.mounting_depth_max_mm` and placed 0U rear PDUs to flag physical fitment conflicts before hardware ships. | **Low** (pure geometric AABB check using our verified mm catalog) | **Low** — explicitly distinguishes `verified` vs `UNVERIFIED` dimensions so fallback boxes never raise false-positive alarms. |
| **P3** | **Cable Length & Bend-Radius Audit** | Compares NetBox `Cable.length` against computed 3D tray-routed path + service slack, and flags tight bends violating catalog `min_bend_radius_mm` (especially DAC & fiber trunks). | **Medium** (path-length + curvature check on cable splines) | **Low–Medium** — depends on operator placing overhead trays (`FacilityObject`); clearly labeled as an estimate. |
| **P4** | **Optical Polarity & Link-Budget Preview** | Uses NetBox 4.7 `Cable.profile`, fiber grade (`OM1`–`OM5`, `OS1`/`OS2`), and mated cassette count along a `CablePath` to flag TIA-568 Type-A/B/C polarity mismatches and rough dB attenuation. | **Medium** (pure graph traversal over `CablePath` + standards catalog) | **Low** — clearly marked as an engineering estimate, not OTDR measurement. |
| **P5** | **Offline Air-Gapped Field Snapshot (`.3dnb`)** | Exports a permission-filtered, self-contained read-only HTML/JSON bundle of a single room/rack for datacenter field technicians working in dark cages on tablets without NetBox access. | **Medium** (reuses existing Scene v1 JSON + local JS bundle) | **Medium (Security)** — data leaves NetBox; must be behind an explicit `export_snapshot` custom permission, logged in `ObjectChange`, and strictly `.restrict(user, 'view')`-filtered. |
