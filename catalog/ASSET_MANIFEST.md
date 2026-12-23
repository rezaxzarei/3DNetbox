# 3DNetbox — Phase 2 Asset & Reference Manifest

**Generated:** `2026-12-23T09:52:02Z`
**Permitted release licenses:** `CC0-1.0, Apache-2.0, MIT, CC-BY-4.0`

> **Licensing Gate Policy (`ADR-001` & `AGENTS.md`):** Zero copyrighted vendor photos, drawings, or logos are committed or shipped. All `1,505` upstream `devicetype-library` elevation image references are quarantined as `redistributable: unknown` (`ship_in_release: false`). All shipped assets in `catalog/assets/` are original `CC0-1.0` procedural vector faceplates and parametric glTF 2.0 `.glb` models generated from verified specifications, verified by SHA-256 checksum in CI.

## Manifest Summary

| Asset Class | Records | License | Redistributable | Shipped in Release? |
|---|---:|---|---|---|
| Original Procedural Faceplates (`catalog/assets/faceplates/**/*.svg`) | **838** | `CC0-1.0` | `yes` | **Yes** (SHA-256 verified) |
| Original Parametric 3D Models & Parts (`catalog/assets/{models,parts}/**/*.glb`) | **445** | `CC0-1.0` | `yes` | **Yes** (SHA-256 verified) |
| Quarantined Upstream Elevation Refs (`devicetype-library`) | **1,505** | `Unknown` | `unknown` (treated as `no`) | **No** |
| Official Vendor Datasheet Refs (offline visual check only) | **298** | `Proprietary` | `no` | **No** |
| **Total Manifest Entries** | **3,086** | — | — | — |

## Pilot Item Shipped Faceplates (Sample)

| Asset ID | File Path | License | Redistributable | SHA-256 (prefix) |
|---|---|---|---|---|
| `proc:apc-schneider:apc-ap8858:front` | `catalog/assets/faceplates/apc-schneider/apc-ap8858.front.svg` | `CC0-1.0` | `yes` | `31f3fd84bb1013fc...` |
| `proc:apc-schneider:apc-ap8858:rear` | `catalog/assets/faceplates/apc-schneider/apc-ap8858.rear.svg` | `CC0-1.0` | `yes` | `90a5670a3f083e2b...` |
| `proc:apc-schneider:apc-ar3100:front` | `catalog/assets/faceplates/apc-schneider/apc-ar3100.front.svg` | `CC0-1.0` | `yes` | `6067c54e8769451f...` |
| `proc:apc-schneider:apc-ar3100:rear` | `catalog/assets/faceplates/apc-schneider/apc-ar3100.rear.svg` | `CC0-1.0` | `yes` | `3200572ebfdc1865...` |
| `proc:cisco:cisco-catalyst-9407r:front` | `catalog/assets/faceplates/cisco/cisco-catalyst-9407r.front.svg` | `CC0-1.0` | `yes` | `c5ae009a6acfb0d1...` |
| `proc:cisco:cisco-catalyst-9407r:rear` | `catalog/assets/faceplates/cisco/cisco-catalyst-9407r.rear.svg` | `CC0-1.0` | `yes` | `de68b7b7cc02f1ea...` |
| `proc:corning:corning-edge-01u:front` | `catalog/assets/faceplates/corning/corning-edge-01u.front.svg` | `CC0-1.0` | `yes` | `d6a747f8ed9bcff9...` |
| `proc:corning:corning-edge-01u:rear` | `catalog/assets/faceplates/corning/corning-edge-01u.rear.svg` | `CC0-1.0` | `yes` | `050691a2d5867e0e...` |
| `proc:dell:dell-poweredge-r760:front` | `catalog/assets/faceplates/dell/dell-poweredge-r760.front.svg` | `CC0-1.0` | `yes` | `2708bbb94a6093db...` |
| `proc:dell:dell-poweredge-r760:rear` | `catalog/assets/faceplates/dell/dell-poweredge-r760.rear.svg` | `CC0-1.0` | `yes` | `73e5384248b28516...` |
| `proc:fortinet:fortinet-fg-200f:front` | `catalog/assets/faceplates/fortinet/fortinet-fg-200f.front.svg` | `CC0-1.0` | `yes` | `739dc34fd0dfdaea...` |
| `proc:fortinet:fortinet-fg-200f:rear` | `catalog/assets/faceplates/fortinet/fortinet-fg-200f.rear.svg` | `CC0-1.0` | `yes` | `ab830d6764632c18...` |
| `proc:hpe:hpe-synergy-12000-frame:front` | `catalog/assets/faceplates/hpe/hpe-synergy-12000-frame.front.svg` | `CC0-1.0` | `yes` | `b65fb740481bb377...` |
| `proc:hpe:hpe-synergy-12000-frame:rear` | `catalog/assets/faceplates/hpe/hpe-synergy-12000-frame.rear.svg` | `CC0-1.0` | `yes` | `b0c509e33787e23d...` |
| `proc:panduit:panduit-cp48bly:front` | `catalog/assets/faceplates/panduit/panduit-cp48bly.front.svg` | `CC0-1.0` | `yes` | `efe26cddddac64ea...` |
| `proc:panduit:panduit-cp48bly:rear` | `catalog/assets/faceplates/panduit/panduit-cp48bly.rear.svg` | `CC0-1.0` | `yes` | `681d46dcfb763fda...` |
| `glb:models:pilots:apc-ap8858.glb` | `catalog/assets/models/pilots/apc-ap8858.glb` | `CC0-1.0` | `yes` | `89c191262c1c4d5a...` |
| `glb:models:pilots:apc-ap8858.lod2.glb` | `catalog/assets/models/pilots/apc-ap8858.lod2.glb` | `CC0-1.0` | `yes` | `f87664a041235c29...` |
| `glb:models:pilots:apc-ar3100.glb` | `catalog/assets/models/pilots/apc-ar3100.glb` | `CC0-1.0` | `yes` | `064942853a6d6976...` |
| `glb:models:pilots:apc-ar3100.lod2.glb` | `catalog/assets/models/pilots/apc-ar3100.lod2.glb` | `CC0-1.0` | `yes` | `6556f97ce51aee58...` |
| `glb:models:pilots:cisco-catalyst-9407r.glb` | `catalog/assets/models/pilots/cisco-catalyst-9407r.glb` | `CC0-1.0` | `yes` | `8a1131d53bce3ef1...` |
| `glb:models:pilots:cisco-catalyst-9407r.lod2.glb` | `catalog/assets/models/pilots/cisco-catalyst-9407r.lod2.glb` | `CC0-1.0` | `yes` | `e5952dff9309b244...` |
| `glb:models:pilots:corning-edge-01u.glb` | `catalog/assets/models/pilots/corning-edge-01u.glb` | `CC0-1.0` | `yes` | `711ae66ce3fef887...` |
| `glb:models:pilots:corning-edge-01u.lod2.glb` | `catalog/assets/models/pilots/corning-edge-01u.lod2.glb` | `CC0-1.0` | `yes` | `375b22949531e285...` |
| `glb:models:pilots:dell-poweredge-r760.glb` | `catalog/assets/models/pilots/dell-poweredge-r760.glb` | `CC0-1.0` | `yes` | `9b5d0af63b091109...` |
| `glb:models:pilots:dell-poweredge-r760.lod2.glb` | `catalog/assets/models/pilots/dell-poweredge-r760.lod2.glb` | `CC0-1.0` | `yes` | `24cc4e190db52e87...` |
| `glb:models:pilots:fortinet-fg-200f.glb` | `catalog/assets/models/pilots/fortinet-fg-200f.glb` | `CC0-1.0` | `yes` | `f23ad3b4343775ef...` |
| `glb:models:pilots:fortinet-fg-200f.lod2.glb` | `catalog/assets/models/pilots/fortinet-fg-200f.lod2.glb` | `CC0-1.0` | `yes` | `e39bee83409529f0...` |
| `glb:models:pilots:hpe-synergy-12000-frame.glb` | `catalog/assets/models/pilots/hpe-synergy-12000-frame.glb` | `CC0-1.0` | `yes` | `dfef1d43673457a5...` |
| `glb:models:pilots:hpe-synergy-12000-frame.lod2.glb` | `catalog/assets/models/pilots/hpe-synergy-12000-frame.lod2.glb` | `CC0-1.0` | `yes` | `e18a69d406dafd28...` |
| `glb:models:pilots:panduit-cp48bly.glb` | `catalog/assets/models/pilots/panduit-cp48bly.glb` | `CC0-1.0` | `yes` | `ab0af65adbe470ba...` |
| `glb:models:pilots:panduit-cp48bly.lod2.glb` | `catalog/assets/models/pilots/panduit-cp48bly.lod2.glb` | `CC0-1.0` | `yes` | `6f073618e6da427f...` |

## Operator Local Image Importer

For operators who hold legal rights to use vendor elevation photos or custom 3D models inside their private NetBox deployment, see [`docs/LOCAL_ASSET_IMPORTER.md`](../docs/LOCAL_ASSET_IMPORTER.md) for the security-hardened local import specification.
