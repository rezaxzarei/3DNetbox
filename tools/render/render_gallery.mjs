/**
 * Headless Playwright + Three.js visual verification renderer for 3DNetbox Phase 3.
 * Renders each GLB from Front, Rear, and Isometric views onto a single labeled 1200x400 PNG.
 */
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import { chromium } from "playwright";

const REPO_ROOT = path.resolve(process.cwd());
const PILOTS_DIR = path.join(REPO_ROOT, "catalog/assets/models/pilots");
const FAMILIES_DIR = path.join(REPO_ROOT, "catalog/assets/models/families");
const GALLERY_IMG_DIR = path.join(REPO_ROOT, "docs/render_gallery/images");
const THREE_DIR = path.join(REPO_ROOT, "tools/render/node_modules/three");

const TARGETS = [
  // All 10 pilot items
  { slug: "dell-poweredge-r760", rel: "catalog/assets/models/pilots/dell-poweredge-r760.glb", title: "Pilot #1: Dell PowerEdge R760 (2U Server, T3)" },
  { slug: "hpe-synergy-12000-frame", rel: "catalog/assets/models/pilots/hpe-synergy-12000-frame.glb", title: "Pilot #2: HPE Synergy 12000 Frame (10U Blade Chassis, T3)" },
  { slug: "cisco-catalyst-9407r", rel: "catalog/assets/models/pilots/cisco-catalyst-9407r.glb", title: "Pilot #3: Cisco Catalyst 9407R (10U Modular Switch, T3)" },
  { slug: "fortinet-fg-200f", rel: "catalog/assets/models/pilots/fortinet-fg-200f.glb", title: "Pilot #4: Fortinet FortiGate 200F (1U Firewall, T2)" },
  { slug: "panduit-cp48bly", rel: "catalog/assets/models/pilots/panduit-cp48bly.glb", title: "Pilot #5: Panduit CP48BLY (2U 48-Port Patch Panel, T2)" },
  { slug: "corning-edge-01u", rel: "catalog/assets/models/pilots/corning-edge-01u.glb", title: "Pilot #6: Corning EDGE-01U + OM4 Cassettes (1U ODF, T3)" },
  { slug: "apc-ar3100", rel: "catalog/assets/models/pilots/apc-ar3100.glb", title: "Pilot #7: APC NetShelter SX AR3100 (42U Rack, T3)" },
  { slug: "apc-ap8858", rel: "catalog/assets/models/pilots/apc-ap8858.glb", title: "Pilot #8: APC AP8858 (0U Vertical PDU, T2)" },
  { slug: "dac-cisco-qsfp-100g-cu3m", rel: "catalog/assets/models/pilots/dac-cisco-qsfp-100g-cu3m.glb", title: "Pilot #9: Cisco QSFP-100G-CU3M (100G Passive DAC, T2)" },
  { slug: "mtp-corning-edge-12f-om4-trunk", rel: "catalog/assets/models/pilots/mtp-corning-edge-12f-om4-trunk.glb", title: "Pilot #10: Corning EDGE 12F OM4 MTP Trunk (T2)" },
  // Representative family batch renders
  { slug: "family-arista-7050sx3", rel: "catalog/assets/models/families/arista/arista-dcs-7050sx3-48yc8-f.glb", title: "Family Batch: Arista DCS-7050SX3-48YC8-F (1U Switch, T2)" },
  { slug: "family-mikrotik-ccr2216", rel: "catalog/assets/models/families/mikrotik/mikrotik-ccr2216-1g-12xs-2xq.glb", title: "Family Batch: MikroTik CCR2216-1G-12XS-2XQ (1U Router, T2)" },
  { slug: "family-pure-flasharray-x90", rel: "catalog/assets/models/families/pure-storage/pure-storage-flasharray-x90.glb", title: "Family Batch: Pure Storage FlashArray//X90 (3U Storage, T2)" },
];

const HTML = `<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <style>
    body { margin: 0; background: #0f172a; color: #f8fafc; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }
    #header { height: 32px; line-height: 32px; padding: 0 14px; font-size: 13px; background: #1e293b; border-bottom: 1px solid #334155; }
    #row { display: flex; width: 1200px; height: 368px; }
    .pane { position: relative; width: 400px; height: 368px; border-right: 1px solid #334155; box-sizing: border-box; }
    .pane:last-child { border-right: none; }
    .label { position: absolute; top: 8px; left: 10px; font-size: 11px; background: rgba(15,23,42,0.8); padding: 2px 6px; border-radius: 3px; color: #94a3b8; z-index: 2; }
    canvas { display: block; width: 400px; height: 368px; }
  </style>
  <script type="importmap">
    {
      "imports": {
        "three": "/three/build/three.module.js",
        "three/addons/": "/three/examples/jsm/"
      }
    }
  </script>
</head>
<body>
  <div id="header"></div>
  <div id="row">
    <div class="pane"><div class="label">FRONT (+Z)</div><canvas id="c0" width="400" height="368"></canvas></div>
    <div class="pane"><div class="label">REAR (-Z)</div><canvas id="c1" width="400" height="368"></canvas></div>
    <div class="pane"><div class="label">ISOMETRIC (3/4)</div><canvas id="c2" width="400" height="368"></canvas></div>
  </div>
  <script type="module">
    import * as THREE from "three";
    import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

    const loader = new GLTFLoader();

    function renderView(canvas, rootModel, viewType) {
      const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
      renderer.setSize(400, 368, false);
      renderer.setClearColor(0x111827, 1);
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.25;

      const scene = new THREE.Scene();
      const model = rootModel.clone(true);
      scene.add(model);

      // Studio lighting so dark/metallic faces read cleanly
      scene.add(new THREE.HemisphereLight(0xf1f5f9, 0x334155, 1.35));
      const key = new THREE.DirectionalLight(0xffffff, 1.6);
      key.position.set(2, 3, 4);
      scene.add(key);
      const back = new THREE.DirectionalLight(0xcbd5e1, 1.1);
      back.position.set(-2, 2, -4);
      scene.add(back);

      const box = new THREE.Box3().setFromObject(model);
      const center = new THREE.Vector3();
      const size = new THREE.Vector3();
      box.getCenter(center);
      box.getSize(size);
      const maxDim = Math.max(size.x, size.y, size.z, 0.05);

      const camera = new THREE.PerspectiveCamera(32, 400 / 368, maxDim * 0.02, maxDim * 40);
      const fovRad = (camera.fov * Math.PI) / 180;
      let dist = (maxDim * 0.72) / Math.tan(fovRad / 2);

      if (viewType === "front") {
        const span = Math.max(size.x / (400 / 368), size.y, 0.05);
        dist = (span * 0.65) / Math.tan(fovRad / 2) + size.z * 0.55;
        camera.position.set(center.x, center.y, center.z + dist);
      } else if (viewType === "rear") {
        const span = Math.max(size.x / (400 / 368), size.y, 0.05);
        dist = (span * 0.65) / Math.tan(fovRad / 2) + size.z * 0.55;
        camera.position.set(center.x, center.y, center.z - dist);
      } else {
        camera.position.set(center.x + dist * 0.75, center.y + dist * 0.52, center.z + dist * 0.85);
      }
      camera.lookAt(center);
      renderer.render(scene, camera);
      renderer.dispose();
    }

    window.renderGlb = async (url, title) => {
      document.getElementById("header").textContent = title;
      const gltf = await loader.loadAsync(url);
      renderView(document.getElementById("c0"), gltf.scene, "front");
      renderView(document.getElementById("c1"), gltf.scene, "rear");
      renderView(document.getElementById("c2"), gltf.scene, "iso");
      return true;
    };
  </script>
</body>
</html>`;

fs.mkdirSync(GALLERY_IMG_DIR, { recursive: true });

const server = http.createServer((req, res) => {
  const urlPath = (req.url || "/").split("?")[0];
  if (urlPath === "/") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end(HTML);
    return;
  }
  let filePath = null;
  if (urlPath.startsWith("/three/")) {
    filePath = path.join(THREE_DIR, urlPath.slice("/three/".length));
  } else if (urlPath.startsWith("/model/")) {
    filePath = path.join(REPO_ROOT, urlPath.slice("/model/".length));
  }
  if (!filePath || !fs.existsSync(filePath)) {
    res.writeHead(404);
    res.end("Not found");
    return;
  }
  const ext = path.extname(filePath);
  const ct = ext === ".js" ? "application/javascript" : ext === ".glb" ? "model/gltf-binary" : "application/octet-stream";
  res.writeHead(200, { "Content-Type": ct });
  fs.createReadStream(filePath).pipe(res);
});

await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const { port } = server.address();

const browser = await chromium.launch({
  args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
});
const page = await browser.newPage({ viewport: { width: 1200, height: 400 } });
const consoleErrors = [];
page.on("pageerror", (e) => consoleErrors.push(e.message));
await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: "networkidle" });

const results = [];
for (const t of TARGETS) {
  const full = path.join(REPO_ROOT, t.rel);
  if (!fs.existsSync(full)) {
    results.push({ slug: t.slug, status: "MISSING", rel: t.rel });
    continue;
  }
  await page.evaluate(({ u, title }) => window.renderGlb(u, title), {
    u: `/model/${t.rel}`,
    title: t.title,
  });
  const outPng = path.join(GALLERY_IMG_DIR, `${t.slug}.png`);
  await page.screenshot({ path: outPng });
  results.push({ slug: t.slug, status: "RENDERED", png: path.relative(REPO_ROOT, outPng) });
}

await browser.close();
server.close();
console.log(JSON.stringify({ rendered: results.length, errors: consoleErrors, results }, null, 2));
if (consoleErrors.length > 0) process.exit(1);
