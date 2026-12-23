/**
 * 3DNetbox Frontend Entrypoint (bundled locally, zero CDN, CSP-compatible).
 * Detects WebGL support, streams cursor-paginated rooms, syncs NetBox light/dark mode,
 * and mounts Scene3DViewer or Fallback2DViewer.
 */

import { Fallback2DViewer } from "./engine/Fallback2DViewer";
import { Scene3DViewer } from "./engine/Scene3DViewer";
import type { RoomScenePayload, ScenePayload, ThemeMode } from "./types/scene";

declare global {
  interface Window {
    __NETBOX_3DNETBOX_PRELOADED_SCENE__?: ScenePayload;
    __NETBOX_3DNETBOX_FORCE_2D__?: boolean;
    __NETBOX_3DNETBOX_VIEWER__?: Scene3DViewer | Fallback2DViewer;
  }
}

let activeThemeListener: ((ev: Event) => void) | null = null;

function detectTheme(): ThemeMode {
  try {
    return window.localStorage.getItem("netbox-color-mode") === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

function hasWebGL(): boolean {
  if (window.__NETBOX_3DNETBOX_FORCE_2D__) return false;
  try {
    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("webgl2") || canvas.getContext("webgl");
    return ctx !== null;
  } catch {
    return false;
  }
}

async function fetchScenePayload(apiUrl: string): Promise<ScenePayload> {
  const res = await fetch(apiUrl, { credentials: "same-origin" });
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`);
  }
  const first = (await res.json()) as ScenePayload;
  if (first.scope === "room") {
    const roomPayload: RoomScenePayload = {
      ...first,
      racks: [...first.racks],
      devices: [...(first.devices ?? [])],
      cables: [...(first.cables ?? [])],
      facility_objects: [...(first.facility_objects ?? [])],
    };
    let nextStart = first.next_start ?? null;
    let pages = 1;
    while (nextStart !== null && pages < 50) {
      const sep = apiUrl.includes("?") ? "&" : "?";
      const pageRes = await fetch(`${apiUrl}${sep}start=${encodeURIComponent(String(nextStart))}`, {
        credentials: "same-origin",
      });
      if (!pageRes.ok) break;
      const page = (await pageRes.json()) as RoomScenePayload;
      roomPayload.racks.push(...page.racks);
      if (page.devices) roomPayload.devices?.push(...page.devices);
      if (page.cables) roomPayload.cables?.push(...page.cables);
      nextStart = page.next_start ?? null;
      pages += 1;
    }
    return roomPayload;
  }
  return first;
}

export async function mount3DNetbox(root: HTMLElement): Promise<Scene3DViewer | Fallback2DViewer> {
  const apiUrl = root.dataset.sceneApiUrl || "";
  const staticBase = root.dataset.staticBase || "/static/netbox_3dnetbox/";
  const theme = detectTheme();

  if (activeThemeListener) {
    window.removeEventListener("netbox.colorModeChanged", activeThemeListener);
    activeThemeListener = null;
  }
  if (window.__NETBOX_3DNETBOX_VIEWER__) {
    window.__NETBOX_3DNETBOX_VIEWER__.dispose();
    window.__NETBOX_3DNETBOX_VIEWER__ = undefined;
  }

  let payload: ScenePayload;
  if (window.__NETBOX_3DNETBOX_PRELOADED_SCENE__) {
    payload = window.__NETBOX_3DNETBOX_PRELOADED_SCENE__;
  } else {
    try {
      payload = await fetchScenePayload(apiUrl);
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Unknown error";
      root.textContent = `Unable to load 3D scene (${msg}).`;
      throw err;
    }
  }

  let viewer: Scene3DViewer | Fallback2DViewer;
  if (hasWebGL()) {
    try {
      const v3d = new Scene3DViewer(root, payload, staticBase, theme);
      const focusParam = new URL(apiUrl || window.location.href, window.location.origin).searchParams.get(
        "focus_device"
      );
      if (focusParam && /^\d+$/.test(focusParam)) {
        v3d.focusDeviceById(Number(focusParam));
      }
      viewer = v3d;
    } catch {
      viewer = new Fallback2DViewer(root, payload, theme);
    }
  } else {
    viewer = new Fallback2DViewer(root, payload, theme);
  }

  activeThemeListener = (ev: Event): void => {
    const detail = (ev as CustomEvent<{ netboxColorMode?: string }>).detail;
    const next: ThemeMode = detail?.netboxColorMode === "light" ? "light" : "dark";
    viewer.setTheme(next);
  };
  window.addEventListener("netbox.colorModeChanged", activeThemeListener);

  window.__NETBOX_3DNETBOX_VIEWER__ = viewer;
  return viewer;
}

if (typeof document !== "undefined") {
  const boot = (): void => {
    const root = document.getElementById("netbox-3dnetbox-root");
    if (root) {
      void mount3DNetbox(root);
    }
  };
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
}
