# 3DNetbox (`netbox-3dnetbox`)

Interactive 3D datacenter, rack, hardware, cabling, and facility visualization plugin for **NetBox 4.7.x** (`v4.7.7` verified), driven by live NetBox data and an air-gapped, `CC0-1.0` procedural 3D hardware catalog.

- **Plugin Code License:** `Apache-2.0` ([LICENSE](LICENSE))
- **Original Catalog & Generated 3D/SVG Assets License:** `CC0-1.0` ([LICENSE-CC0](LICENSE-CC0))
- **Target NetBox Version:** `>=4.7.0, <4.8.0` (Python `3.12–3.14`, Django `6.1.*`, PostgreSQL `15+` with `ltree`, Redis `6.0+`)
- **Air-Gapped Frontend:** Strict TypeScript + Three.js bundled locally (`0` external CDN calls)

---

## Screenshots

### 42U Flagship Rack — 3D Bundled GLB Hardware (Dark Mode)
![42U Flagship Rack 3D Dark](docs/screenshots/01-rack-3d-dark.png)

### Close-Up Hardware Inspection & Details Drawer (Light Mode)
![Close-Up Light Mode](docs/screenshots/02-rack-3d-light.png)

### 200-Rack Datacenter Hall (5,000 Devices / 20,000 Cables / CRAC / CDU / UPS)
![200-Rack Hall 3D](docs/screenshots/03-room-200-racks-3d.png)

### End-to-End Cable Trace with RBAC Permission Redaction
![Cable Trace RBAC](docs/screenshots/04-cable-trace-rbac.png)

### Accessible 2D SVG Fallback (Front & Rear Elevations + 0U Vertical PDU)
![2D SVG Fallback](docs/screenshots/05-fallback-2d-svg.png)

---

## Key Features
- **Native NetBox 4.7 Integration:** "View in 3D" tabs on Rack, Device, Cable, Site, Location, and RoomLayout pages; `PrimaryModel` plugin models with migrations, forms, tables, filtersets, REST API, Strawberry GraphQL, search, change logging, and object-level permissions (`.restrict(user, action)`).
- **Verified Hardware Catalog:** `7,493` validated records across `54` datacenter vendors and `4` passive/facility standards domains (`1,283` shipped `CC0-1.0` GLB 3D models & procedural SVG faceplates; `0` copyrighted vendor photos).
- **High-Performance Rendering:** InstancedMesh batching for 200-rack / 5,000-device rooms and single-draw-call `LineSegments` for 20,000 cables.
- **Security-First:** Strict `textContent`-only DOM (zero `innerHTML`), hardened local asset importer (Pillow re-encoding, GLB bounds/triangle/URI checks), SSRF-guarded optional monitoring connector, and OWASP ASVS / STRIDE threat model.
- **Optional Feature-Flagged Analytics (`ADR-011`):** Heatmaps, failure impact BFS, what-if placement validation, airflow conflict detection, NetBox Branching 3D diff (`P1`), depth & rear-PDU collision audit (`P2`), cable length & bend radius audit (`P3`), optical polarity & link budget preview (`P4`), and offline `.3dnb` snapshot export (`P5`).

---

## Installation

### 1. Install into an Existing NetBox 4.7 Environment
```bash
pip install netbox-3dnetbox
```
Add `netbox_3dnetbox` to `PLUGINS` in `configuration.py`, then run:
```bash
python manage.py migrate netbox_3dnetbox
python manage.py collectstatic --no-input
```

### 2. Docker Compose (NetBox 4.7 + PostgreSQL 16 + Redis 7)
```bash
cp docker/.env.example docker/.env
# Edit docker/.env to set strong DB_PASSWORD, NETBOX_SECRET_KEY, and SUPERUSER_PASSWORD
docker compose --env-file docker/.env -f docker/docker-compose.yml up --build
```

---

## Documentation
- [Feasibility Report](docs/FEASIBILITY.md)
- [Architecture, Data Model & UX Design](docs/DESIGN.md)
- [STRIDE Threat Model & OWASP ASVS Mapping](docs/THREAT_MODEL.md)
- [Catalog Coverage Ledger](catalog/COVERAGE_LEDGER.md)
- [Asset & License Manifest](catalog/ASSET_MANIFEST.md)
- [Phase 3 Render Gallery](docs/render_gallery/GALLERY.md)
- [Operator Local Asset Importer Spec](docs/LOCAL_ASSET_IMPORTER.md)
- [Project Status](docs/STATUS.md) & [Architecture Decisions](docs/DECISIONS.md)
