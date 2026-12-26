<div align="center">

# 3DNetbox

**Interactive 3D Datacenter, Rack, Hardware, Cabling & Facility Visualization Plugin for NetBox 4.7+**

*Driven by live NetBox data · Air-gapped Three.js bundle · 100% CC0-1.0 procedural 3D hardware catalog*

<p>
  <a href="https://github.com/rezaxzarei/3DNetbox/actions/workflows/ci.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/rezaxzarei/3DNetbox/ci.yml?branch=main&style=flat-square&logo=githubactions&logoColor=white&label=CI" alt="CI Status" />
  </a>
  <img src="https://img.shields.io/badge/NetBox-4.7.x-1d4ed8?style=flat-square" alt="NetBox 4.7.x" />
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776ab?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/TypeScript-Strict-3178c6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript Strict" />
  <img src="https://img.shields.io/badge/Three.js-WebGL%20%2B%202D%20SVG-000000?style=flat-square&logo=threedotjs&logoColor=white" alt="Three.js" />
  <img src="https://img.shields.io/badge/Air--Gapped-Zero%20CDN-0f766e?style=flat-square" alt="Air-Gapped" />
</p>

<p>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/Code%20License-Apache--2.0-2563eb?style=flat-square" alt="Code License: Apache-2.0" />
  </a>
  <a href="LICENSE-CC0">
    <img src="https://img.shields.io/badge/Assets%20License-CC0--1.0-059669?style=flat-square" alt="Assets License: CC0-1.0" />
  </a>
  <a href="https://www.linkedin.com/in/rezaxzarei">
    <img src="https://img.shields.io/badge/LinkedIn-rezaxzarei-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn" />
  </a>
  <a href="https://t.me/rezaxzarei">
    <img src="https://img.shields.io/badge/Telegram-%40rezaxzarei-26A5E4?style=flat-square&logo=telegram&logoColor=white" alt="Telegram" />
  </a>
</p>

<p>
  <a href="#visual-tour">Visual Tour</a> •
  <a href="#key-capabilities">Capabilities</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#installation">Installation</a> •
  <a href="#configuration">Configuration</a> •
  <a href="#security">Security</a> •
  <a href="#documentation">Documentation</a> •
  <a href="#author--contact">Author</a>
</p>

<br />

<img src="docs/screenshots/01-rack-3d-dark.png" alt="3DNetbox 42U Flagship Rack in Dark Mode" width="100%" />

</div>

---

## Overview

**3DNetbox** (`netbox-3dnetbox`) brings real-time, interactive 3D visualization directly inside **NetBox 4.7.x** without external SaaS dependencies, CDN calls, or monkey-patching of NetBox core. Every rack, server, blade chassis, modular switch, firewall, patch panel, ODF, 0U PDU, cable, and datacenter room facility object is rendered directly from your live NetBox inventory while strictly enforcing NetBox's native object-level permissions (`.restrict(user, action)`).

---

## Visual Tour

<table>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/02-rack-3d-light.png" alt="Close-up Hardware Inspection in Light Mode" />
      <p align="center"><b>Hardware Inspection &amp; Light Mode</b><br />Detailed bundled GLBs, match-method badges, custom fields, and WCAG AA contrast</p>
    </td>
    <td width="50%">
      <img src="docs/screenshots/03-room-200-racks-3d.png" alt="200-Rack Datacenter Hall" />
      <p align="center"><b>200-Rack Datacenter Hall</b><br />InstancedMesh rendering for 200 racks, 5,000 devices, 20,000 cables, CRAC, CDU &amp; UPS</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="docs/screenshots/04-cable-trace-rbac.png" alt="End-to-End Cable Trace with RBAC Redaction" />
      <p align="center"><b>End-to-End Cable Trace (RBAC Safe)</b><br />Multi-hop <code>CablePath</code> traversal with automatic redaction of unauthorized hops</p>
    </td>
    <td width="50%">
      <img src="docs/screenshots/05-fallback-2d-svg.png" alt="Accessible 2D SVG Fallback" />
      <p align="center"><b>Accessible 2D SVG Fallback</b><br />Automatic WebGL-free fallback with Front/Rear elevations, 0U PDU channel &amp; keyboard navigation</p>
    </td>
  </tr>
</table>

---

## Key Capabilities

| Area | What's Included |
|---|---|
| **Native NetBox 4.7 Plugin** | Native **"View in 3D"** tabs on `Rack`, `Device`, `Cable`, `Site`, `Location`, and `RoomLayout`. Built on `PrimaryModel` with migrations, forms, tables, filtersets, REST API, Strawberry GraphQL, search, changelog, and `netbox-branching` compatibility. |
| **Verified Hardware Catalog** | **7,493** schema-validated catalog records across **54** datacenter vendors and **4** passive/facility standards domains, bundled with **1,283** original `CC0-1.0` procedural 3D `.glb` models and `.svg` faceplates (`0` copyrighted vendor photos). |
| **4-Step Model Matching** | Deterministic resolution: `DeviceType.slug` → `part_number` → `ModelMapping` manual override → dimension-accurate `T0` fallback (nothing ever renders missing; match method & fidelity tier `T0–T3` shown in UI). |
| **High-Scale 3D Engine** | `InstancedMesh` batching for racks/devices and single-draw-call `LineSegments` for 20,000+ cables. Dynamic near/far camera scaling, `Front`/`Rear`/`Iso`/`Fit`, `Explode`, `Frame X-Ray`, search & fly-to (`/`), and live NetBox Light/Dark sync. |
| **Feature-Flagged Analytics** | All optional capabilities default to `False` and enable per-deployment: rack heatmaps, failure-impact BFS, what-if placement validation, airflow conflict detection, NetBox Branching 3D diff (`P1`), depth & rear-PDU collision audit (`P2`), cable length & bend-radius audit (`P3`), optical polarity & link budget preview (`P4`), and offline `.3dnb` snapshot export (`P5`). |

---

## Architecture

```mermaid
flowchart LR
  NB["NetBox 4.7 ORM<br/>(DCIM, Circuits, Power, Cooling)"] -->|"ObjectPermissions<br/>.restrict(user, 'view')"| API["3DNetbox REST &amp; GraphQL API<br/>(Scene v1 JSON · CablePath Trace)"]
  CAT["Bundled CC0-1.0 Catalog<br/>(54 Vendors · 1,283 GLBs/SVGs)"] --> API
  API -->|"Cache-Control: private, no-store"| FE["Air-Gapped Local Bundle<br/>(Three.js WebGL + 2D SVG Fallback)"]
```

---

## Installation

### Option 1 — Existing NetBox 4.7+ Environment

```bash
pip install netbox-3dnetbox
```

Enable the plugin in `configuration.py`:

```python
PLUGINS = [
    "netbox_3dnetbox",
]
```

Run migrations and collect static assets:

```bash
python manage.py migrate netbox_3dnetbox
python manage.py collectstatic --no-input
```

### Option 2 — Docker Compose (NetBox 4.7 + PostgreSQL 16 + Redis 7)

```bash
cp docker/.env.example docker/.env
# Edit docker/.env to set strong DB_PASSWORD, NETBOX_SECRET_KEY, and SUPERUSER_PASSWORD
docker compose --env-file docker/.env -f docker/docker-compose.yml up --build
```

---

## Configuration

All advanced analytics and export features are off by default and controlled via `PLUGINS_CONFIG` in `configuration.py`:

```python
PLUGINS_CONFIG = {
    "netbox_3dnetbox": {
        "features": {
            "heatmaps": False,
            "failure_impact": False,
            "what_if_placement": False,
            "airflow_conflict": False,
            "branch_diff_3d": False,
            "depth_collision_audit": False,
            "cable_bend_audit": False,
            "optical_link_budget": False,
            "offline_snapshot_export": False,
            "monitoring_overlay": False,
        },
        "monitoring": {
            "provider": None,          # "prometheus" | "zabbix"
            "base_url": None,
            "allowed_hosts": [],       # Explicit SSRF allow-list
            "allow_private_ips": False,
            "verify_tls": True,
        },
    }
}
```

---

## Security

3DNetbox is designed against a documented **STRIDE threat model** and mapped to **OWASP ASVS v4.0.3** ([`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md)):

- **Zero Permission Leakage:** Every view, REST endpoint, GraphQL type, cable trace hop, aggregate count, and export enforces NetBox's `.restrict(user, action)`. Hidden hops are replaced with opaque redacted placeholders.
- **Hardened Local Asset Importer:** Operator-uploaded PNG/JPEG/WebP textures are magic-byte verified, pixel-capped (`4096×4096`), and decoded/re-encoded via Pillow; uploaded `.glb` files are validated for strict chunk alignment, zero external/data URIs, embedded image limits, and node-instanced triangle budgets (`≤ 100,000` tris). Raw SVG uploads are rejected.
- **XSS, Open-Redirect & SSRF Defenses:** Strict `textContent`-only DOM rendering (zero `innerHTML`, zero `eval`, CSP-compatible), same-origin-only link validation, and IPv4-mapped IPv6 / DNS-verified SSRF allow-listing for the optional monitoring connector.
- **Automated CI Gates:** `ruff` + Bandit (`S`), strict `mypy` across all modules, `pytest`, Playwright E2E/XSS suite, `npm audit`, `pip-audit`, CycloneDX SBOM, `gitleaks`, wheel asset-license checksum gate, and NetBox `v4.7.7` Docker migration verification.

---

## Documentation

| Document | Description |
|---|---|
| [`docs/DESIGN.md`](docs/DESIGN.md) | System architecture, 6 `PrimaryModel` schemas, Scene v1 contract, and UX spec |
| [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) | STRIDE threat model and OWASP ASVS v4.0.3 control mapping |
| [`docs/FEASIBILITY.md`](docs/FEASIBILITY.md) | NetBox 4.7 API verification, plugin ecosystem survey, and fidelity plan |
| [`catalog/COVERAGE_LEDGER.md`](catalog/COVERAGE_LEDGER.md) | Measured per-vendor catalog coverage and documented gaps |
| [`catalog/ASSET_MANIFEST.md`](catalog/ASSET_MANIFEST.md) | SHA-256 asset manifest and licensing provenance (`CC0-1.0` vs quarantined refs) |
| [`docs/LOCAL_ASSET_IMPORTER.md`](docs/LOCAL_ASSET_IMPORTER.md) | Security specification for operator-imported private elevation images & GLBs |
| [`docs/render_gallery/GALLERY.md`](docs/render_gallery/GALLERY.md) | Multi-angle Three.js 3D model visual verification gallery |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | Architecture Decision Records (`ADR-000` through `ADR-011`) |

---

## License

- **Plugin & Tooling Source Code:** Licensed under the [Apache License 2.0](LICENSE).
- **Original Catalog Metadata & Generated 3D/SVG Assets:** Dedicated to the public domain under [CC0 1.0 Universal](LICENSE-CC0).

---

## Author & Contact

Built by **Reza Zarei** (`@rezaxzarei`)

<p>
  <a href="https://www.linkedin.com/in/rezaxzarei">
    <img src="https://img.shields.io/badge/LinkedIn-rezaxzarei-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn: rezaxzarei" />
  </a>
  <a href="https://t.me/rezaxzarei">
    <img src="https://img.shields.io/badge/Telegram-%40rezaxzarei-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram: @rezaxzarei" />
  </a>
  <a href="https://github.com/rezaxzarei">
    <img src="https://img.shields.io/badge/GitHub-rezaxzarei-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub: rezaxzarei" />
  </a>
</p>
