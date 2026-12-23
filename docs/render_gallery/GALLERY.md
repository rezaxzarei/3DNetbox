# 3DNetbox — Phase 3 Parametric 3D Render Gallery & Visual Verification Log

**Date:** `2026-12-22`
**Generator:** `tools/generate/` (Deterministic Pure-Python glTF 2.0 binary `.glb` builder + reusable parts library, `CC0-1.0`, zero external URIs)
**Renderer:** Headless Chromium (Playwright) + **Three.js `GLTFLoader`** (matching production WebGL engine)
**Coordinate Convention:** Metres (`mm × 0.001`, `1U = 0.04445 m`), right-handed Y-up, `X` centered, `Y` bottom-anchored (`0..H`), front mounting plane at `Z = 0.0` extending to `-D`.

---

## Summary of Generated Assets

| Asset Batch | GLB Files | Total Size | GLB Validator Errors | License / Gate |
|---|---:|---:|---:|---|
| 10 Pilot Models (`LOD0` + `LOD2`) | `20` | `~332 KiB` | `0` | `CC0-1.0` (PASS) |
| Standalone Reusable Parts (`catalog/assets/parts/`) | `14` | `~74 KiB` | `0` | `CC0-1.0` (PASS) |
| Family Batch Devices (all verified T1/T2 models across vendors) | `298` | `~6,320 KiB` | `0` | `CC0-1.0` (PASS) |
| Family Batch Racks (all cataloged 2-post/4-post/wall cabinets) | `113` | `~1,215 KiB` | `0` | `CC0-1.0` (PASS) |
| **Total Bundled 3D Models** | **445** | **7,940.7 KiB (~7.75 MiB)** | **0** | **1,283 total shipped assets verified** |

---

## Visual Verification Results — 10 Pilot Items

Each pilot item was rendered from **Front (`+Z`)**, **Rear (`-Z`)**, and **Isometric (`3/4`)** angles and visually inspected against its verified catalog specifications and NetBox component names. Three initial geometry overlaps discovered during first-pass inspection (`dell-poweredge-r760` rear PCIe/NIC spacing, `hpe-synergy-12000-frame` rear FLM overlap, and `corning-edge-01u` occluded front/rear ports) were fixed and re-verified on second pass.

| # | Pilot Item | Tier | Verified Dims (mm) | Port / Bay / Removable Nodes | Visual Inspection Verdict & Notes | Render Triptych |
|---|---|---|---|---|---|---|
| **1** | **Dell PowerEdge R760** (`dell-poweredge-r760`) | **T3** | `86.8 × 482.0 × 758.29` | 4 ports, 35 bays (24 SFF + 2 PSU + 9 PCIe/OCP), removable bezel/lid/drives/PSUs | **PASS** (after fix: rear PCIe slots cleanly separated above dual PSUs & rear NIC/serial ports; 24 SFF bays visible behind translucent bezel) | ![Dell PowerEdge R760](images/dell-poweredge-r760.png) |
| **2** | **HPE Synergy 12000 Frame** (`hpe-synergy-12000-frame`) | **T3** | `442.0 × 482.0 × 936.0` | 1 front console port, 28 bays (12 compute + 2 appliance + 6 PSU + 6 interconnect + 2 FLM), 10 removable rear fans | **PASS** (after fix: rear 6 interconnect bays, 2 teal FLMs, and 10 fans stack cleanly with zero overlap) | ![HPE Synergy 12000 Frame](images/hpe-synergy-12000-frame.png) |
| **3** | **Cisco Catalyst 9407R** (`cisco-catalyst-9407r`) | **T3** | `442.2 × 439.4 × 414.0` | 56 ports (`C9400-LC-48UX` in Slot 1 + `C9400X-SUP-2` in Slot 3), 16 module bays (7 card slots + 8 PSU bays + fan tray) | **PASS** (10U proportions, 48-port line card, 4× SFP28 + 4× QSFP28 supervisor, 8 bottom PSUs, blue right-side fan tray handle) | ![Cisco Catalyst 9407R](images/cisco-catalyst-9407r.png) |
| **4** | **Fortinet FortiGate 200F** (`fortinet-fg-200f`) | **T2** | `44.0 × 432.0 × 342.0` | 33 ports (Console + 30 front interfaces + 2 rear IEC C14 inlets) | **PASS** (1U silver chassis, red accent strip, dual-row RJ45/SFP front ports, dual rear C14 inlets) | ![FortiGate 200F](images/fortinet-fg-200f.png) |
| **5** | **Panduit CP48BLY** (`panduit-cp48bly`) | **T2** | `88.13 × 482.6 × 17.8` | 96 ports (48 front 8P8C + 48 rear mapped ports) | **PASS** (2U shallow 17.8 mm profile, six 4-port Mini-Com bezel groups per row, front/rear ports aligned 1:1) | ![Panduit CP48BLY](images/panduit-cp48bly.png) |
| **6** | **Corning EDGE-01U + OM4 Cassettes** (`corning-edge-01u`) | **T3** | `44.0 × 432.0 × 561.0` | 64 ports (48 front aqua LC duplex + 8 cassette MPO + 8 rear bulkhead MPO), 8 module bays (`01A–02D`), removable sliding tray | **PASS** (after fix: open-front/open-rear housing cleanly displays all 48 aqua LC duplex ports and 8 rear MPO trunk ports) | ![Corning EDGE-01U](images/corning-edge-01u.png) |
| **7** | **APC NetShelter SX 42U** (`apc-ar3100`) | **T3** | `1991.0 × 600.0 × 1070.0` | 2× 0U rear PDU bays, 4× internal 19" steel rails, 5 removable enclosures (perforated front door, split rear doors, left/right side panels) | **PASS** (42U proportions, translucent perforated doors reveal internal mounting rails and 0U PDU channels) | ![APC AR3100](images/apc-ar3100.png) |
| **8** | **APC AP8858 0U PDU** (`apc-ap8858`) | **T2** | `902.0 × 56.0 × 44.0` | 22 ports (18× IEC C13 + 2× red IEC C19 + bottom yellow C20 inlet + serial port) + LCD display | **PASS** (vertical 0U profile, crisp LCD meter, distinct C13/C19/C20 sockets mapped to NetBox outlet names) | ![APC AP8858](images/apc-ap8858.png) |
| **9** | **Cisco QSFP-100G-CU3M DAC** (`dac-cisco-qsfp-100g-cu3m`) | **T2** | `7.0 mm OD`, `50 mm` min bend, `3.0 m` | 2× QSFP28 SFF-8661 plug shells (`port:end_a`, `port:end_b`) + twinax spline | **PASS** (metallic QSFP28 plug shells with blue pull-tabs and smooth twinax bend honoring >=50 mm radius) | ![Cisco QSFP-100G-CU3M](images/dac-cisco-qsfp-100g-cu3m.png) |
| **10** | **Corning EDGE 12F OM4 MTP Trunk** (`mtp-corning-edge-12f-om4-trunk`) | **T2** | `5.5 mm OD`, `27.5 mm` op bend | 2× aqua MTP-12 housings (`port:end_a`, `port:end_b`) + furcation boots + aqua OM4 spline | **PASS** (TIA-598-D aqua OM4 jacket, metallic MT ferrule tips, black furcation boots, smooth bend radius) | ![Corning EDGE 12F OM4 MTP Trunk](images/mtp-corning-edge-12f-om4-trunk.png) |

---

## Visual Verification Results — Family Batch Sample Renders

| Sample Family Model | Category / Tier | Visual Inspection Verdict | Render Triptych |
|---|---|---|---|
| **Arista DCS-7050SX3-48YC8-F** | Fixed DC Switch (`1U`, `T2`) | **PASS** — 48× SFP28 + 8× QSFP28 + mgmt RJ45 rendered cleanly across dual rows | ![Arista 7050SX3](images/family-arista-7050sx3.png) |
| **MikroTik CCR2216-1G-12XS-2XQ** | Core Router (`1U`, `T2`) | **PASS** — 1× RJ45 + 12× SFP28 + 2× QSFP28 front layout matches spec | ![MikroTik CCR2216](images/family-mikrotik-ccr2216.png) |
| **Pure Storage FlashArray//X90** | All-Flash Storage (`3U`, `T2`) | **PASS** — 3U proportions, orange accent stripe, 12 vertical hot-swap NVMe bays | ![Pure Storage FlashArray X90](images/family-pure-flasharray-x90.png) |
