"""Hardened upload validation for operator-supplied local images & 3D GLB assets.

Implements every control in docs/LOCAL_ASSET_IMPORTER.md and docs/THREAT_MODEL.md:
- Allow-listed types (PNG, JPEG, WebP, GLB); raw SVG rejected by default.
- Magic-byte verification + full Pillow decode & re-encode for raster images (strips polyglots/EXIF
  and blocks JPEG/WebP/PNG decompression bombs).
- Size limits, pixel cap, node-instanced triangle budget cap, embedded GLB image checks.
- Recursive rejection of external or data URIs anywhere inside glTF/GLB JSON.
- Deterministic SHA-256 storage path (eliminates path traversal).
"""

from __future__ import annotations

import hashlib
import io
import json
import struct
from dataclasses import dataclass
from typing import Any

from PIL import Image

MAX_RASTER_BYTES = 5 * 1024 * 1024  # 5 MiB
MAX_RASTER_DIM = 4096
MAX_RASTER_PIXELS = 4096 * 4096
MAX_GLB_BYTES = 10 * 1024 * 1024  # 10 MiB
MAX_GLB_TRIANGLES = 100_000
MAX_GLB_NODES = 2_000

Image.MAX_IMAGE_PIXELS = MAX_RASTER_PIXELS


class AssetUploadError(ValueError):
    """Raised when an uploaded local asset fails security or structural validation."""


@dataclass(frozen=True)
class ValidatedUpload:
    """Result of validating and sanitizing an uploaded asset."""

    kind: str  # local_texture | local_glb
    extension: str  # png | jpg | webp | glb
    mime_type: str
    sha256: str
    storage_relpath: str
    size_bytes: int
    sanitized_bytes: bytes
    triangle_count: int = 0
    width_px: int | None = None
    height_px: int | None = None


def _detect_magic(data: bytes) -> tuple[str, str, str]:
    """Identify file format strictly from leading magic bytes."""
    if len(data) < 12:
        raise AssetUploadError("Uploaded file is too small to be a valid image or GLB.")
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ("local_texture", "png", "image/png")
    if data.startswith(b"\xff\xd8\xff"):
        return ("local_texture", "jpg", "image/jpeg")
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ("local_texture", "webp", "image/webp")
    if data[:4] == b"glTF":
        return ("local_glb", "glb", "model/gltf-binary")
    if b"<svg" in data[:512].lower():
        raise AssetUploadError("Raw SVG uploads are rejected by default for XSS/XXE protection.")
    raise AssetUploadError("Unsupported or unrecognized file format (allowed: PNG, JPEG, WebP, GLB).")


def _decode_and_reencode_raster(data: bytes, expected_ext: str) -> tuple[bytes, int, int]:
    """Decode raster image with Pillow (enforcing pixel/dimension limits) and re-encode cleanly."""
    if len(data) > MAX_RASTER_BYTES:
        raise AssetUploadError(f"Image size {len(data)} exceeds {MAX_RASTER_BYTES} bytes.")

    expected_fmt = {"png": "PNG", "jpg": "JPEG", "webp": "WEBP"}[expected_ext]
    try:
        with Image.open(io.BytesIO(data)) as img:
            if (img.format or "").upper() != expected_fmt:
                raise AssetUploadError(
                    f"Image format mismatch: magic indicated {expected_fmt}, decoded as {img.format}."
                )
            w, h = img.size
            if w <= 0 or h <= 0 or w > MAX_RASTER_DIM or h > MAX_RASTER_DIM or (w * h) > MAX_RASTER_PIXELS:
                raise AssetUploadError(
                    f"Image dimensions {w}x{h} exceed security limits (max {MAX_RASTER_DIM}x{MAX_RASTER_DIM})."
                )
            img.load()
            clean_mode = "RGBA" if expected_fmt in {"PNG", "WEBP"} and "A" in img.getbands() else "RGB"
            converted = img.convert(clean_mode)
            out = io.BytesIO()
            if expected_fmt == "PNG":
                converted.save(out, format="PNG", optimize=True)
            elif expected_fmt == "JPEG":
                converted.save(out, format="JPEG", quality=90, optimize=True)
            else:
                converted.save(out, format="WEBP", quality=90)
            sanitized = out.getvalue()
    except AssetUploadError:
        raise
    except Image.DecompressionBombError as exc:
        raise AssetUploadError(f"Image exceeds decompression bomb pixel limit: {exc}") from exc
    except Exception as exc:
        raise AssetUploadError(f"Invalid or corrupted {expected_fmt} image: {exc}") from exc

    if len(sanitized) > MAX_RASTER_BYTES:
        raise AssetUploadError(f"Re-encoded image size {len(sanitized)} exceeds {MAX_RASTER_BYTES} bytes.")
    return sanitized, w, h


def _reject_any_uri(obj: Any) -> None:
    """Recursively reject any 'uri' field anywhere in a glTF JSON structure."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str) and k.lower() == "uri" and v not in (None, ""):
                raise AssetUploadError("GLB contains forbidden external/data URI.")
            _reject_any_uri(v)
    elif isinstance(obj, list):
        for item in obj:
            _reject_any_uri(item)


def _is_valid_index(val: Any, length: int) -> bool:
    return isinstance(val, int) and not isinstance(val, bool) and 0 <= val < length


def _primitive_triangle_count(prim: dict[str, Any], accessors: list[Any]) -> int:
    """Compute triangle count for a single glTF primitive, validating accessor bounds & mode."""
    mode = prim.get("mode", 4)
    if not isinstance(mode, int) or isinstance(mode, bool):
        raise AssetUploadError("GLB primitive mode must be an integer.")
    if mode not in {0, 1, 2, 3, 4, 5, 6}:
        raise AssetUploadError(f"Unsupported glTF primitive mode: {mode}.")

    idx_acc = prim.get("indices")
    attrs = prim.get("attributes")
    if attrs is not None and not isinstance(attrs, dict):
        raise AssetUploadError("GLB primitive attributes must be an object.")
    pos_acc = attrs.get("POSITION") if isinstance(attrs, dict) else None

    if idx_acc is not None:
        if not _is_valid_index(idx_acc, len(accessors)):
            raise AssetUploadError("GLB primitive indices accessor out of bounds.")
        acc_obj = accessors[idx_acc]
    elif pos_acc is not None:
        if not _is_valid_index(pos_acc, len(accessors)):
            raise AssetUploadError("GLB primitive POSITION accessor out of bounds.")
        acc_obj = accessors[pos_acc]
    else:
        return 0

    if not isinstance(acc_obj, dict):
        raise AssetUploadError("GLB accessor entry must be an object.")
    count = acc_obj.get("count", 0)
    if not isinstance(count, int) or isinstance(count, bool) or count < 0:
        raise AssetUploadError("GLB accessor count must be a non-negative integer.")

    if mode == 4:  # TRIANGLES
        return count // 3
    if mode in {5, 6}:  # TRIANGLE_STRIP / TRIANGLE_FAN
        return max(count - 2, 0)
    return 0


def _validate_glb_embedded_images(
    gltf: dict[str, Any],
    bin_chunk: bytes | None,
) -> None:
    """Validate any embedded bufferView images inside a GLB against Pillow decompression limits."""
    images = gltf.get("images", [])
    if not isinstance(images, list):
        raise AssetUploadError("GLB 'images' must be a list.")
    if not images:
        return

    buffer_views = gltf.get("bufferViews", [])
    if not isinstance(buffer_views, list):
        raise AssetUploadError("GLB 'bufferViews' must be a list.")
    if bin_chunk is None:
        raise AssetUploadError("GLB references embedded images without a binary chunk.")

    for img_obj in images:
        if not isinstance(img_obj, dict):
            raise AssetUploadError("GLB image entry must be an object.")
        bv_idx = img_obj.get("bufferView")
        if bv_idx is None:
            continue
        if not _is_valid_index(bv_idx, len(buffer_views)):
            raise AssetUploadError("GLB image bufferView index out of bounds.")
        bv = buffer_views[bv_idx]
        if not isinstance(bv, dict):
            raise AssetUploadError("GLB bufferView entry must be an object.")
        offset = bv.get("byteOffset", 0)
        byte_len = bv.get("byteLength", 0)
        if (
            not isinstance(offset, int)
            or isinstance(offset, bool)
            or not isinstance(byte_len, int)
            or isinstance(byte_len, bool)
            or offset < 0
            or byte_len <= 0
            or offset + byte_len > len(bin_chunk)
        ):
            raise AssetUploadError("GLB image bufferView slice is out of bounds.")
        img_bytes = bin_chunk[offset : offset + byte_len]
        try:
            with Image.open(io.BytesIO(img_bytes)) as pil_img:
                if (pil_img.format or "").upper() not in {"PNG", "JPEG", "WEBP"}:
                    raise AssetUploadError(f"Unsupported embedded GLB image format: {pil_img.format}.")
                w, h = pil_img.size
                if w <= 0 or h <= 0 or w > MAX_RASTER_DIM or h > MAX_RASTER_DIM or (w * h) > MAX_RASTER_PIXELS:
                    raise AssetUploadError(f"Embedded GLB image {w}x{h} exceeds dimension limits.")
                pil_img.load()
        except AssetUploadError:
            raise
        except Image.DecompressionBombError as exc:
            raise AssetUploadError(f"Embedded GLB image exceeds pixel limit: {exc}") from exc
        except Exception as exc:
            raise AssetUploadError(f"Invalid embedded GLB image: {exc}") from exc


def _validate_glb_bytes(data: bytes) -> int:
    if len(data) > MAX_GLB_BYTES:
        raise AssetUploadError(f"GLB size {len(data)} exceeds {MAX_GLB_BYTES} bytes.")
    if len(data) < 20:
        raise AssetUploadError("Truncated GLB header.")
    magic, version, length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or version != 2:
        raise AssetUploadError("Invalid glTF 2.0 binary header.")
    if length != len(data):
        raise AssetUploadError("GLB declared length does not match uploaded byte size.")

    json_len, json_type = struct.unpack_from("<II", data, 12)
    if json_type != 0x4E4F534A or json_len % 4 != 0 or 20 + json_len > len(data):
        raise AssetUploadError("Malformed or truncated GLB JSON chunk.")
    try:
        gltf = json.loads(data[20 : 20 + json_len].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AssetUploadError(f"Invalid GLB JSON chunk: {exc}") from exc

    if not isinstance(gltf, dict):
        raise AssetUploadError("GLB JSON root must be an object.")

    # Extract optional BIN chunk and reject any unvalidated trailing bytes or extra chunks
    bin_chunk: bytes | None = None
    bin_offset = 20 + json_len
    if bin_offset < len(data):
        if bin_offset + 8 > len(data):
            raise AssetUploadError("Truncated GLB binary chunk header.")
        bin_len, bin_type = struct.unpack_from("<II", data, bin_offset)
        if bin_type != 0x004E4942 or bin_len % 4 != 0 or bin_offset + 8 + bin_len != len(data):
            raise AssetUploadError("Malformed, truncated, or trailing-data GLB binary chunk.")
        bin_chunk = data[bin_offset + 8 : bin_offset + 8 + bin_len]

    _reject_any_uri(gltf)

    for list_key in ("buffers", "bufferViews", "accessors", "meshes", "nodes", "images"):
        val = gltf.get(list_key)
        if val is not None and not isinstance(val, list):
            raise AssetUploadError(f"GLB '{list_key}' must be a list.")

    _validate_glb_embedded_images(gltf, bin_chunk)

    accessors = gltf.get("accessors") or []
    meshes = gltf.get("meshes") or []
    nodes = gltf.get("nodes") or []
    if len(nodes) > MAX_GLB_NODES:
        raise AssetUploadError(f"GLB node count {len(nodes)} exceeds {MAX_GLB_NODES} limit.")

    mesh_tris: list[int] = []
    for mesh in meshes:
        if not isinstance(mesh, dict):
            raise AssetUploadError("GLB mesh entry must be an object.")
        prims = mesh.get("primitives", [])
        if not isinstance(prims, list):
            raise AssetUploadError("GLB mesh 'primitives' must be a list.")
        m_tris = 0
        for prim in prims:
            if not isinstance(prim, dict):
                raise AssetUploadError("GLB primitive entry must be an object.")
            m_tris += _primitive_triangle_count(prim, accessors)
        mesh_tris.append(m_tris)

    # Sum rendered triangles across scene nodes (accounting for node instancing & EXT_mesh_gpu_instancing)
    instanced_tris = 0
    referenced_meshes: set[int] = set()
    for node in nodes:
        if not isinstance(node, dict):
            raise AssetUploadError("GLB node entry must be an object.")
        mesh_idx = node.get("mesh")
        if mesh_idx is None:
            continue
        if not _is_valid_index(mesh_idx, len(mesh_tris)):
            raise AssetUploadError("GLB node mesh index out of bounds.")
        referenced_meshes.add(mesh_idx)
        multiplier = 1
        exts = node.get("extensions")
        if isinstance(exts, dict) and isinstance(exts.get("EXT_mesh_gpu_instancing"), dict):
            inst_attrs = exts["EXT_mesh_gpu_instancing"].get("attributes")
            if isinstance(inst_attrs, dict):
                for attr_acc in inst_attrs.values():
                    if _is_valid_index(attr_acc, len(accessors)) and isinstance(accessors[attr_acc], dict):
                        cnt = accessors[attr_acc].get("count", 1)
                        if isinstance(cnt, int) and not isinstance(cnt, bool) and cnt > 0:
                            multiplier = max(multiplier, cnt)
        instanced_tris += mesh_tris[mesh_idx] * multiplier

    unreferenced_tris = sum(t for idx, t in enumerate(mesh_tris) if idx not in referenced_meshes)
    total_triangles = instanced_tris + unreferenced_tris
    if total_triangles > MAX_GLB_TRIANGLES:
        raise AssetUploadError(
            f"GLB rendered triangle count {total_triangles} exceeds {MAX_GLB_TRIANGLES} limit."
        )
    return total_triangles


def validate_uploaded_asset(data: bytes, original_filename: str = "") -> ValidatedUpload:
    """Validate and sanitize uploaded bytes and return deterministic SHA-256 storage metadata.

    original_filename is deliberately ignored when building storage_relpath to prevent
    path traversal (../, null bytes, Windows drive letters).
    """
    _ = original_filename  # Explicitly unused for path construction
    kind, ext, mime = _detect_magic(data)

    if kind == "local_glb":
        tris = _validate_glb_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        storage_relpath = f"3dnetbox/local_assets/{digest[:2]}/{digest}.{ext}"
        return ValidatedUpload(
            kind=kind,
            extension=ext,
            mime_type=mime,
            sha256=digest,
            storage_relpath=storage_relpath,
            size_bytes=len(data),
            sanitized_bytes=data,
            triangle_count=tris,
        )

    sanitized, w_px, h_px = _decode_and_reencode_raster(data, ext)
    digest = hashlib.sha256(sanitized).hexdigest()
    storage_relpath = f"3dnetbox/local_assets/{digest[:2]}/{digest}.{ext}"
    return ValidatedUpload(
        kind=kind,
        extension=ext,
        mime_type=mime,
        sha256=digest,
        storage_relpath=storage_relpath,
        size_bytes=len(sanitized),
        sanitized_bytes=sanitized,
        width_px=w_px,
        height_px=h_px,
    )
