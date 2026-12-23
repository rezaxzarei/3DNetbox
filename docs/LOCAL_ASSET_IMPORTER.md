# 3DNetbox — Operator Local Asset Importer Specification

**Status:** Phase 2 Specification (implemented in NetBox plugin during Phase 5)
**Applies to:** Operator-supplied elevation images and custom 3D models imported locally into a private NetBox instance.

---

## Purpose

Per `ADR-001` and `AGENTS.md`, 3DNetbox **never ships copyrighted vendor photographs, CAD drawings, or trademarked logos**. Instead, 3DNetbox ships original `CC0-1.0` procedural faceplates and parametric 3D geometry.

Organizations that already hold legal rights to vendor elevation photos or custom GLB models (for example, through vendor partner portals or internal photography) can attach them locally using the **Operator Local Asset Importer**, stored exclusively in the operator's NetBox `MEDIA_ROOT` / configured Django storage backend and never redistributed by 3DNetbox.

---

## Security & Validation Controls (Mandatory for Phase 5 Implementation)

| Control | Requirement |
|---|---|
| **Authorization** | Requires explicit NetBox object permission (`netbox_3dnetbox.add_localasset` / `change_localasset`) plus `view` permission on the target `DeviceType`, `ModuleType`, or `RackType`. |
| **CSRF Protection** | All upload and delete endpoints require standard Django CSRF tokens (`CSRF_COOKIE_HTTPONLY = True` compatible). |
| **Allow-listed File Types** | Raster elevation textures: **PNG**, **JPEG**, **WebP** only. 3D models: **GLB (glTF 2.0 binary)** only. **Raw SVG uploads are rejected by default** (to eliminate XSS/XXE/SMIL vectors; if ever enabled via explicit admin setting, must pass strict allow-list XML sanitization stripping `<script>`, event handlers, `<foreignObject>`, and external `<use>`/`href`). |
| **Magic-Byte & Parser Verification** | Never trust file extensions or `Content-Type` headers. Verify magic bytes (`\x89PNG`, `\xff\xd8\xff`, `RIFF....WEBP`, `glTF` `0x46546C67` version `2`) and parse the full container with Pillow (re-encoding raster images to strip EXIF/ICC/polyglot payloads) or a strict glTF 2.0 JSON chunk validator. |
| **Size & Decompression Bomb Guards** | Max raster file size: `5 MiB`, max pixel count: `4096 × 4096` (`Pillow.Image.MAX_IMAGE_PIXELS` enforced before decode). Max GLB file size: `10 MiB`, max triangles: `100,000`, max embedded texture dimension: `2048 × 2048`. |
| **glTF External URI Rejection** | Reject any glTF/GLB whose `buffers[].uri` or `images[].uri` contains a non-empty URI (blocks `http://`, `https://`, `file://`, `data:` external/SSRF/tracking references; all binary payloads must live inside the GLB `BIN` chunk). |
| **Path Traversal Protection** | Discard user-supplied filenames; store under deterministic UUID/SHA-256 paths (`3dnetbox/local_assets/<sha256[:2]>/<sha256>.<ext>`) via Django `Storage.save()`. |
| **Audit & Provenance** | Every imported local asset records `uploaded_by`, `uploaded_at`, `sha256`, `license_note` (operator-entered), and `redistributable = "no"` (local-only flag), logged in NetBox's `ObjectChange` changelog. |
