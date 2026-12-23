/** Scene v1 JSON contract shared between Django backend and Three.js / 2D fallback viewers. */

export interface ModelMatchInfo {
  match_method: "slug" | "part_number" | "manual_override" | "dimension_fallback";
  catalog_slug: string | null;
  fidelity_tier: "T0" | "T1" | "T2" | "T3";
  lod0_glb_path: string | null;
  lod2_glb_path: string | null;
  front_svg_path: string | null;
  rear_svg_path: string | null;
  height_mm: number;
  width_mm: number;
  depth_mm: number;
  dimensions_verified: boolean;
}

export interface RackDeviceNode {
  id: number;
  name: string;
  url: string;
  role: string;
  role_color: string;
  status: string;
  position_u: number | null;
  face: string;
  u_height: number;
  is_full_depth: boolean;
  airflow: string | null;
  cooling_method: string;
  end_of_life: string | null;
  manufacturer: string;
  model: string;
  device_type_slug: string;
  power_draw_w: number;
  weight_kg: number;
  custom_fields: Record<string, unknown>;
  match: ModelMatchInfo;
}

export interface CableTerminationRef {
  object_type?: string;
  object_id?: number;
  device_id?: number | null;
  name?: string;
}

export interface RackCableNode {
  id: number;
  label: string;
  type: string;
  profile: string;
  bundle_id: number | null;
  color: string;
  length_m: number | null;
  a_terminations: (string | CableTerminationRef)[];
  b_terminations: (string | CableTerminationRef)[];
}

export interface RackScenePayload {
  schema_version: string;
  scope: "rack";
  rack: {
    id: number;
    name: string;
    url: string;
    site_name: string;
    location_name: string;
    dimensions_mm: {
      u_height: number;
      starting_unit?: number;
      desc_units?: boolean;
      mounting_depth_mm?: number | null;
      height_mm: number;
      width_mm: number;
      depth_mm: number;
      form_factor: string;
    };
    match: ModelMatchInfo;
    summary: {
      visible_device_count: number;
      used_u: number;
      u_utilization_pct: number;
      visible_power_w: number;
      visible_weight_kg: number;
      visible_cable_count: number;
    };
  };
  devices: RackDeviceNode[];
  cables: RackCableNode[];
}

export interface RoomRackSummary {
  id: number;
  name: string;
  url?: string;
  x_mm: number;
  y_mm: number;
  z_mm: number;
  rotation_deg: number;
  u_height: number;
  width_mm?: number;
  height_mm?: number;
  depth_mm?: number;
  device_count?: number;
  u_utilization_pct?: number;
  power_w?: number;
}

export interface RoomDeviceSummary {
  id: number;
  rack_id: number;
  name: string;
  position_u: number;
  u_height: number;
  role_color: string;
}

export interface RoomCableSummary {
  id: number;
  rack_a: number;
  rack_b: number;
  color: string;
}

export interface FacilityObjectNode {
  id: number;
  name: string;
  kind: string;
  x_mm: number;
  y_mm: number;
  z_mm: number;
  width_mm: number;
  height_mm: number;
  depth_mm: number;
  rotation_deg: number;
}

export interface RoomScenePayload {
  schema_version: string;
  scope: "room";
  next_start?: number | null;
  room: {
    id: number;
    name: string;
    site_name?: string;
    width_mm: number;
    depth_mm: number;
    ceiling_height_mm: number;
    tile_pitch_mm: number;
  };
  racks: RoomRackSummary[];
  devices?: RoomDeviceSummary[];
  cables?: RoomCableSummary[];
  facility_objects?: FacilityObjectNode[];
}

export interface OverviewRoomRef {
  id: number;
  name: string;
  url?: string;
  width_mm: number;
  depth_mm: number;
}

export interface SiteScenePayload {
  schema_version: string;
  scope: "site";
  site: {
    id: number;
    name: string;
    url?: string;
    visible_rack_count: number;
  };
  rooms: OverviewRoomRef[];
}

export interface LocationScenePayload {
  schema_version: string;
  scope: "location";
  location: {
    id: number;
    name: string;
    url?: string;
    visible_rack_count: number;
  };
  rooms: OverviewRoomRef[];
}

export interface DeviceScenePayload {
  schema_version: string;
  scope: "device";
  device: RackDeviceNode;
}

export interface CableTraceHop {
  hop_index: number;
  redacted: boolean;
  reason?: string;
  object_type?: string;
  object_id?: number;
  name?: string;
  rack_id?: number | null;
  rack_name?: string | null;
  port_name?: string | null;
}

export interface CableTracePayload {
  schema_version: string;
  scope?: "cable";
  hop_count: number;
  redacted_hop_count: number;
  hops: CableTraceHop[];
}

export type ScenePayload =
  | RackScenePayload
  | RoomScenePayload
  | SiteScenePayload
  | LocationScenePayload
  | DeviceScenePayload
  | CableTracePayload;

export type ThemeMode = "light" | "dark";
