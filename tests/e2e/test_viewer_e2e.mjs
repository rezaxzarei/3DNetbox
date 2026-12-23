/**
 * Playwright E2E, XSS Security, 2D Fallback, and 200-Rack/5,000-Device/20,000-Cable Performance Benchmark
 * against the REAL compiled Three.js bundle (netbox_3dnetbox/static/netbox_3dnetbox/dist/netbox-3dnetbox.js).
 */
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import { execFileSync } from "node:child_process";
import { chromium } from "../../tools/render/node_modules/playwright/index.mjs";

const REPO_ROOT = path.resolve(process.cwd());
const BUNDLE_PATH = path.join(REPO_ROOT, "netbox_3dnetbox/static/netbox_3dnetbox/dist/netbox-3dnetbox.js");

if (!fs.existsSync(BUNDLE_PATH)) {
  console.error("Missing compiled frontend bundle:", BUNDLE_PATH);
  process.exit(1);
}

// Generate real Scene v1 payloads directly from our Python backend services!
const fixtureJson = execFileSync(
  path.join(REPO_ROOT, ".venv/bin/python"),
  [
    "-c",
    `
import json
from pathlib import Path
from netbox_3dnetbox.services.matching import CatalogMatcher
from netbox_3dnetbox.services.scene_builder import build_rack_scene, build_synthetic_room_scene

matcher = CatalogMatcher(Path("catalog"))
rack = {
    "id": 1,
    "name": "R01-A <img src=x onerror=window.__xss=1>",
    "rack_type": {"slug": "apc-ar3100", "u_height": 42, "outer_height": 1991, "outer_width": 600, "outer_depth": 1070, "outer_unit": "mm"},
}
devices = [
    {
        "id": 101,
        "name": "srv-r760 <script>window.__xss=2</script>",
        "position": 10,
        "role": "Compute",
        "role_color": "#3b82f6",
        "custom_fields": {"notes": "<img src=x onerror=window.__xss=3>"},
        "device_type": {"slug": "dell-poweredge-r760", "manufacturer": "Dell", "model": "PowerEdge R760", "u_height": 2, "is_full_depth": True},
    },
    {
        "id": 102,
        "name": "fw-fg200f",
        "position": 40,
        "role": "Firewall",
        "role_color": "#ef4444",
        "device_type": {"slug": "fortinet-fg-200f", "manufacturer": "Fortinet", "model": "FortiGate 200F", "u_height": 1, "is_full_depth": True},
    },
]
cables = [{"id": 501, "label": "DAC-100G", "type": "dac-passive", "color": "#06b6d4"}]
rack_scene = build_rack_scene(rack, devices, cables, matcher)
room_scene = build_synthetic_room_scene(200, 25, 20000)
print(json.dumps({"rack": rack_scene, "room": room_scene}))
`,
  ],
  { cwd: REPO_ROOT, env: { ...process.env, PYTHONPATH: REPO_ROOT }, maxBuffer: 64 * 1024 * 1024 }
).toString("utf-8");

const fixtures = JSON.parse(fixtureJson);

const server = http.createServer((req, res) => {
  const urlPath = (req.url || "/").split("?")[0];
  if (urlPath === "/bundle.js") {
    res.writeHead(200, { "Content-Type": "application/javascript" });
    fs.createReadStream(BUNDLE_PATH).pipe(res);
    return;
  }
  if (urlPath === "/rack" || urlPath === "/room" || urlPath === "/fallback2d" || urlPath === "/site" || urlPath === "/cable") {
    const force2d = urlPath === "/fallback2d";
    let scene = fixtures.rack;
    if (urlPath === "/room") scene = fixtures.room;
    if (urlPath === "/site") {
      scene = { schema_version: "1.0.0", scope: "site", site: { id: 1, name: "DC-East", visible_rack_count: 12 }, rooms: [{ id: 1, name: "Hall A", width_mm: 12000, depth_mm: 18000 }] };
    }
    if (urlPath === "/cable") {
      scene = { schema_version: "1.0.0", scope: "cable", hop_count: 2, redacted_hop_count: 1, hops: [{ hop_index: 0, redacted: false, object_type: "dcim.device", object_id: 1, name: "sw-01" }, { hop_index: 1, redacted: true, reason: "permission_denied" }] };
    }
    res.writeHead(200, {
      "Content-Type": "text/html; charset=utf-8",
      "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:;",
    });
    res.end(`<!doctype html><html><body style="margin:0">
      <div id="netbox-3dnetbox-root" data-static-base="/static/" style="width:1280px;height:720px;position:relative"></div>
      <script>
        window.__NETBOX_3DNETBOX_FORCE_2D__ = ${force2d};
        window.__NETBOX_3DNETBOX_PRELOADED_SCENE__ = ${JSON.stringify(scene).replace(/</g, "\\u003c")};
      </script>
      <script type="module" src="/bundle.js"></script>
    </body></html>`);
    return;
  }
  if (urlPath.startsWith("/static/catalog/")) {
    const fp = path.join(REPO_ROOT, "catalog", urlPath.slice("/static/catalog/".length));
    if (fs.existsSync(fp)) {
      res.writeHead(200, { "Content-Type": "model/gltf-binary" });
      fs.createReadStream(fp).pipe(res);
      return;
    }
  }
  res.writeHead(404);
  res.end("Not found");
});

await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const { port } = server.address();
const baseUrl = `http://127.0.0.1:${port}`;

let browser;
try {
  browser = await chromium.launch({
    args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
  });
} catch {
  browser = await chromium.launch({
    channel: "chrome",
    args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
  });
}

const pageErrors = [];
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
page.on("pageerror", (e) => pageErrors.push(e.message));

// 1. Vertical Slice Rack 3D + XSS Resistance + Search & Theme Sync
await page.goto(`${baseUrl}/rack`, { waitUntil: "networkidle" });
await page.waitForSelector('[data-render-mode="webgl-3d"]');
await page.fill(".nb3d-search", "srv-r760");
await page.press(".nb3d-search", "Enter");
const rackCheck = await page.evaluate(() => {
  window.dispatchEvent(new CustomEvent("netbox.colorModeChanged", { detail: { netboxColorMode: "light" } }));
  const drawerTitle = document.querySelector(".nb3d-drawer-title")?.textContent || "";
  const badge = document.querySelector(".nb3d-match-badge")?.textContent || "";
  return {
    xssTriggered: window.__xss !== undefined,
    drawerTitle,
    badge,
    metrics: window.__NETBOX_3DNETBOX_VIEWER__?.metrics,
  };
});

// 2. 2D Fallback without WebGL + Keyboard a11y + Close button
await page.goto(`${baseUrl}/fallback2d`, { waitUntil: "networkidle" });
await page.waitForSelector('[data-render-mode="2d-fallback"]');
const fallbackCheck = await page.evaluate(() => ({
  mode: document.getElementById("netbox-3dnetbox-root")?.getAttribute("data-render-mode"),
  svgCount: document.querySelectorAll("svg").length,
  focusableCount: document.querySelectorAll('svg [tabindex="0"][role="button"]').length,
  hasCloseBtn: document.querySelector('.nb3d-drawer-close[aria-label="Close details"]') !== null,
  xssTriggered: window.__xss !== undefined,
}));

// 2b. Site & Cable Trace 3D views (must render with zero TypeError crashes)
await page.goto(`${baseUrl}/site`, { waitUntil: "networkidle" });
await page.waitForSelector('[data-render-mode="webgl-3d"]');
await page.goto(`${baseUrl}/cable`, { waitUntil: "networkidle" });
await page.waitForSelector('[data-render-mode="webgl-3d"]');

// 3. Performance Benchmark: 200 racks / 5,000 devices / 20,000 cables
await page.goto(`${baseUrl}/room`, { waitUntil: "networkidle" });
await page.waitForSelector('[data-render-mode="webgl-3d"]');
const perfResult = await page.evaluate(async () => {
  const viewer = window.__NETBOX_3DNETBOX_VIEWER__;
  const fps = await viewer.benchmarkNavigationFps(45);
  return { metrics: viewer.metrics, navFps: fps };
});

await browser.close();
server.close();

const report = { pageErrors, rackCheck, fallbackCheck, perfResult };
console.log(JSON.stringify(report, null, 2));

if (pageErrors.length > 0) process.exit(1);
if (rackCheck.xssTriggered || fallbackCheck.xssTriggered) process.exit(1);
if (!rackCheck.badge.includes("slug")) process.exit(1);
if (fallbackCheck.mode !== "2d-fallback" || fallbackCheck.svgCount < 1 || fallbackCheck.focusableCount < 1 || !fallbackCheck.hasCloseBtn) process.exit(1);
if (perfResult.metrics.firstRenderMs >= 5000) process.exit(1);
if (perfResult.metrics.rackCount !== 200 || perfResult.metrics.deviceCount !== 5000 || perfResult.metrics.cableCount !== 20000) process.exit(1);
