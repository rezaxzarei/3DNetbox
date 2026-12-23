# 3DNetbox — Architecture & Project Decisions Log

Decisions are recorded chronologically so any new session can resume without chat history.

---

## ADR-000: Target NetBox Platform Baseline (`2026-12-22`)

- **Status:** Accepted (Phase 0 Gate Approved)
- **Context:** Verified latest stable NetBox release on GitHub (`2026-12-22`) is `v4.7.7` (published `2026-12-08`; `v4.8.0-beta1` is prerelease).
- **Decision:** Target NetBox `>=4.7.0, <4.8.0` on Python `3.12–3.14`, Django `6.1.*`, PostgreSQL `15+` (`ltree` enabled), and Redis `6.0+`. Use only public `netbox.plugins` APIs, `PrimaryModel` / `NestedLtreeGroupModel` (never deprecated MPTT `NestedGroupModel`), `RackType`-first rack dimensions, v4.7 `ModuleBayType`, `Cable.profile` + `CableBundle`, and v4.7 cooling models (`CoolingSource`, `CoolingFeed`, `CoolingIntake`, `CoolingOutflow`).
- **Consequences:** Full compatibility with NetBox 4.7.x and `netbox-branching >= 1.2.4`, and clean upgrade path toward NetBox 4.8/5.0.

## ADR-001: Licensing Guardrail on Upstream Elevation Images (`2026-12-22`)

- **Status:** Accepted (Phase 0 Gate Approved)
- **Context:** Although `netbox-community/devicetype-library` carries a repo-level `CC0-1.0` license, its `3,153` elevation images and `74` module images are community uploads with no upstream copyright/trademark audit, and many appear to be cropped vendor marketing photos.
- **Decision:** Ingest `devicetype-library` **YAML definitions** as `CC0-1.0` (`redistributable: yes`), but mark all upstream vendor/community photos as `redistributable: unknown` (treated as `no`) and **never commit or ship them** in 3DNetbox releases. Produce 100% original procedural textures and 3D geometry from verified factual specifications, and give operators a local importer for images they have rights to use.
- **Consequences:** Release builds remain legally clean and pass automated license-gate checks.

## ADR-002: Reject External-Proxy Architecture (`2026-12-22`)

- **Status:** Accepted (Phase 0 Gate Approved)
- **Context:** Existing 3D viewer `net3d` runs as an external Node app querying NetBox with a single shared API token, which bypasses per-user NetBox object permissions.
- **Decision:** Build 3DNetbox strictly as a **native Django/NetBox plugin** (`netbox_3dnetbox`) enforcing `.restrict(request.user, action)` on every view, REST endpoint, GraphQL resolver, aggregate, cable trace, and export, with all frontend TypeScript/Three.js assets bundled locally for air-gapped operation.
- **Consequences:** Preserves NetBox's RBAC/object-level security boundary and eliminates external services or CDNs.

## ADR-003: Exclude NetBox Data Exchange (NDX) Scraping (`2026-12-22`)

- **Status:** Accepted (Phase 0 Gate Approved)
- **Context:** NetBox Data Exchange (`netboxlabs.com/ndx`) automated API/enrichment is commercially licensed for NetBox Cloud/Enterprise subscribers and requires outbound HTTPS to `netboxlabs.com`.
- **Decision:** Do not scrape or redistribute NDX proprietary enrichment data. Build the 3DNetbox catalog from `devicetype-library` (CC0-1.0) plus verified factual specifications from official vendor datasheets and archived vendor documents.
- **Consequences:** Zero commercial license conflicts and full air-gapped independence.

## ADR-004: Licensing of 3DNetbox Code & Assets (`2026-12-22`)

- **Status:** Accepted (User Answer `1.A`)
- **Decision:** License 3DNetbox Python/TypeScript code under **Apache-2.0** (matching NetBox core) and original catalog data + procedurally generated 3D GLB/texture assets under **CC0-1.0**.

## ADR-005: Full-Scope Phase 1 Catalog Strategy (`2026-12-22`)

- **Status:** Accepted (User Answer `2.B`)
- **Decision:** Execute full-scope Phase 1 cataloging across all scoped hardware vendors (HPE, Dell, Supermicro, Cisco, MikroTik, Fortinet, and all "Others" vendors) plus full passive, rack, cable, transceiver, power, cooling, and facility catalogs. Run resumable per-vendor batches with strict JSON Schema validation and a per-vendor/per-family coverage ledger documenting measured coverage against named sources and explicit gaps (never fabricating unverified facts).

## ADR-006: Phase 3 3D Pipeline Toolchain (`2026-12-22`)

- **Status:** Accepted (User Answer `3.A`)
- **Decision:** Build a deterministic pure-Python parametric GLB generator (`pygltflib` / procedural geometry / reusable part library + meshopt/Draco compression) verified visually with headless Playwright + Three.js front/rear/isometric snapshot renders.

## ADR-007: Dockerized NetBox 4.7.7 Test Harness (`2026-12-22`)

- **Status:** Accepted (User Answer `4`)
- **Decision:** Use a Dockerized NetBox `v4.7.7` + PostgreSQL 15+ + Redis 6+ stack for Phase 5 integration, permission-matrix, migration, and Playwright end-to-end testing. (Requires installing Docker / OrbStack / Colima locally before running container tests.)

## ADR-008: Bundled Catalog & Asset Distribution (`2026-12-22`)

- **Status:** Accepted (User Answer `5`)
- **Decision:** Bundle the compiled catalog metadata and compressed procedural/parametric 3D assets directly inside the `netbox-3dnetbox` distribution for single-package air-gapped installation. Prioritize shared instanced sub-parts, procedural assembly, and mesh compression to keep wheel size reasonable.

## ADR-009: Floorplan Coordinate Importer in MVP (`2026-12-22`)

- **Status:** Accepted (User Answer `6`)
- **Decision:** Include a one-way read-only rack-coordinate importer from `netbox-floorplan-plugin` (via optional runtime model introspection, zero hard dependency and no LGPL code copying) in the MVP.

## ADR-010: Reference Hardware for Performance Budgets (`2026-12-22`)

- **Status:** Accepted (User Answer `7`)
- **Decision:** Benchmark the `200 racks / 5,000 devices / 20,000 cables` performance budget (`<5 s` first render, `>=30 fps` navigation) against a stated reference profile: mid-range laptop with integrated GPU (Apple M-series / Intel Iris Xe at 1080p) and 4-core / 8 GB RAM NetBox server.

## ADR-011: Phase 4 Design & Optional Feature Proposals P1–P5 Approved (`2026-12-23`)

- **Status:** Accepted (Phase 4 Gate Approved)
- **Decision:** Approved `docs/DESIGN.md`, `docs/THREAT_MODEL.md`, and all 5 proposed optional features (`P1` 3D Branch Diff, `P2` Depth & Rear-PDU Collision Audit, `P3` Cable Length & Bend-Radius Audit, `P4` Optical Polarity & Link-Budget Preview, `P5` Offline Air-Gapped Field Snapshot `.3dnb`), each gated behind a `PLUGINS_CONFIG['netbox_3dnetbox']['features']` setting and strict NetBox object permissions.
