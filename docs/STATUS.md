# 3DNetbox — Project Status

**Version:** `0.1.0`
**Target NetBox:** `4.7.x` (`>=4.7.0, <4.8.0`)

## Release Components

| Component | Status | Reference |
|---|---|---|
| **Hardware Catalog** | **Ready** | [`catalog/COVERAGE_LEDGER.md`](../catalog/COVERAGE_LEDGER.md) (`7,493` validated records across `54` vendors and `4` passive/facility standards domains) |
| **Asset & License Manifest** | **Ready** | [`catalog/ASSET_MANIFEST.md`](../catalog/ASSET_MANIFEST.md), [`LICENSE`](../LICENSE), [`LICENSE-CC0`](../LICENSE-CC0) (`1,283` shipped `CC0-1.0` assets verified by SHA-256) |
| **Parametric 3D Pipeline** | **Ready** | [`docs/render_gallery/GALLERY.md`](render_gallery/GALLERY.md) (`445` validated `.glb` models, `7.75 MiB`) |
| **Architecture & Security** | **Ready** | [`docs/DESIGN.md`](DESIGN.md), [`docs/THREAT_MODEL.md`](THREAT_MODEL.md), [`netbox_3dnetbox/schemas/scene_v1.json`](../netbox_3dnetbox/schemas/scene_v1.json) |
| **NetBox 4.7 Plugin & Frontend** | **Ready** | `netbox_3dnetbox/`, `frontend/`, `docker/`, `tests/` |
| **CI & Quality Gates** | **Active** | [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) (`ruff`, Bandit `S`, strict `mypy`, `pytest`, Playwright E2E, license gate, `gitleaks`) |
