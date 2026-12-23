"""Strict glTF 2.0 binary (.glb) structural, security, and NetBox-anchor validator."""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path
from typing import Any

MAX_GLB_BYTES = 10 * 1024 * 1024  # 10 MiB hard limit
MAX_TRIANGLES_PER_MODEL = 100_000


def inspect_glb(path: Path) -> dict[str, Any]:
    """Parse and validate a single .glb file; returns metadata + list of errors."""
    errors: list[str] = []
    raw = path.read_bytes()
    size = len(raw)
    if size < 20:
        return {"path": str(path), "errors": ["File smaller than 20-byte GLB header"]}
    if size > MAX_GLB_BYTES:
        errors.append(f"GLB size {size} exceeds {MAX_GLB_BYTES} byte limit")

    magic, version, length = struct.unpack_from("<III", raw, 0)
    if magic != 0x46546C67:
        errors.append(f"Invalid GLB magic: 0x{magic:08x}")
    if version != 2:
        errors.append(f"Unsupported glTF version: {version}")
    if length != size:
        errors.append(f"Header length {length} != actual file size {size}")

    json_len, json_type = struct.unpack_from("<II", raw, 12)
    if json_type != 0x4E4F534A:
        errors.append(f"First chunk is not JSON: 0x{json_type:08x}")
    json_end = 20 + json_len
    if json_end > size:
        return {"path": str(path), "errors": [*errors, "Truncated JSON chunk"]}

    gltf: dict[str, Any] = json.loads(raw[20:json_end].decode("utf-8"))

    # Security: strictly reject any external URI in buffers or images
    for bi, buf in enumerate(gltf.get("buffers", [])):
        if buf.get("uri"):
            errors.append(f"SECURITY: buffer[{bi}] contains forbidden external/data URI")
    for ii, img in enumerate(gltf.get("images", [])):
        if img.get("uri"):
            errors.append(f"SECURITY: image[{ii}] contains forbidden external/data URI")

    # Verify BIN chunk exists and covers buffer[0].byteLength
    bin_len = 0
    if json_end < size:
        b_len, b_type = struct.unpack_from("<II", raw, json_end)
        if b_type != 0x004E4942:
            errors.append(f"Second chunk is not BIN: 0x{b_type:08x}")
        bin_len = b_len
        if json_end + 8 + b_len != size:
            errors.append("BIN chunk length does not match remaining bytes")

    buffers = gltf.get("buffers", [])
    if buffers and buffers[0].get("byteLength", 0) > bin_len:
        errors.append("buffer[0].byteLength exceeds BIN chunk size")

    # Count triangles & verify POSITION min/max bounds
    accessors = gltf.get("accessors", [])
    triangles = 0
    for mi, mesh in enumerate(gltf.get("meshes", [])):
        for pi, prim in enumerate(mesh.get("primitives", [])):
            pos_idx = prim.get("attributes", {}).get("POSITION")
            if pos_idx is None:
                errors.append(f"mesh[{mi}].primitives[{pi}] missing POSITION attribute")
            else:
                acc = accessors[pos_idx]
                if "min" not in acc or "max" not in acc:
                    errors.append(f"accessor[{pos_idx}] missing required min/max bounds")
            idx_acc = prim.get("indices")
            if idx_acc is not None:
                triangles += int(accessors[idx_acc]["count"]) // 3
            elif pos_idx is not None:
                triangles += int(accessors[pos_idx]["count"]) // 3

    if triangles > MAX_TRIANGLES_PER_MODEL:
        errors.append(f"Triangle count {triangles} exceeds {MAX_TRIANGLES_PER_MODEL} limit")

    nodes = gltf.get("nodes", [])
    port_nodes = [n["name"] for n in nodes if str(n.get("name", "")).startswith("port:")]
    bay_nodes = [n["name"] for n in nodes if str(n.get("name", "")).startswith("bay:")]
    removable_nodes = [n["name"] for n in nodes if (n.get("extras") or {}).get("removable")]

    return {
        "path": str(path),
        "bytes": size,
        "triangles": triangles,
        "meshes": len(gltf.get("meshes", [])),
        "nodes": len(nodes),
        "port_anchors": len(port_nodes),
        "bay_anchors": len(bay_nodes),
        "removable_parts": len(removable_nodes),
        "extras": gltf.get("asset", {}).get("extras", {}),
        "errors": errors,
    }


def main() -> None:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("catalog/assets/models")
    files = sorted(root.rglob("*.glb"))
    if not files:
        print(f"No .glb files found under {root}", file=sys.stderr)
        sys.exit(1)
    total_err = 0
    total_bytes = 0
    for f in files:
        res = inspect_glb(f)
        total_bytes += int(res.get("bytes", 0))
        if res["errors"]:
            total_err += len(res["errors"])
            print(f"FAIL {f}: {res['errors']}", file=sys.stderr)
    if total_err:
        sys.exit(1)
    print(f"GLB VALIDATION PASSED: {len(files)} .glb files ({total_bytes / 1024:.1f} KiB total), 0 errors.")


if __name__ == "__main__":
    main()
