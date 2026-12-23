"""Deterministic, zero-external-URI glTF 2.0 binary (.glb) builder.

Canonical 3DNetbox coordinate system (metres, right-handed Y-up):
- 1 mm = 0.001 m; 1U = 44.45 mm = 0.04445 m.
- X: width centered at 0 (-W/2 left to +W/2 right).
- Y: height bottom-anchored at 0 (0.0 bottom of U-slot / floor to +H top).
- Z: depth with front mounting plane at z = 0.0, chassis body extending to -D
     (bezel/handles/connectors may protrude slightly into +Z).
"""

from __future__ import annotations

import json
import math
import struct
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray

MM_TO_M = 0.001
UNIT_HEIGHT_M = 0.04445


@dataclass(frozen=True)
class MaterialSpec:
    """PBR Metallic-Roughness material definition."""

    name: str
    base_color: tuple[float, float, float, float]  # RGBA linear [0..1]
    metallic: float = 0.25
    roughness: float = 0.55
    emissive: tuple[float, float, float] = (0.0, 0.0, 0.0)
    alpha_mode: str = "OPAQUE"  # OPAQUE | BLEND | MASK
    double_sided: bool = False


@dataclass
class MeshData:
    """Indexed triangle mesh with flat/vertex normals."""

    positions: NDArray[np.float32]  # (N, 3)
    normals: NDArray[np.float32]  # (N, 3)
    indices: NDArray[np.uint32]  # (M,)
    material_name: str


def make_box(
    wx: float,
    hy: float,
    dz: float,
    material_name: str,
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> MeshData:
    """Create a sharp-edged axis-aligned box with 24 vertices (outward face normals)."""
    hx, hy2, hz = wx * 0.5, hy * 0.5, dz * 0.5
    cx, cy, cz = center
    faces = [
        # +Z front
        ((0, 0, 1), [(-hx, -hy2, hz), (hx, -hy2, hz), (hx, hy2, hz), (-hx, hy2, hz)]),
        # -Z rear
        ((0, 0, -1), [(hx, -hy2, -hz), (-hx, -hy2, -hz), (-hx, hy2, -hz), (hx, hy2, -hz)]),
        # +X right
        ((1, 0, 0), [(hx, -hy2, hz), (hx, -hy2, -hz), (hx, hy2, -hz), (hx, hy2, hz)]),
        # -X left
        ((-1, 0, 0), [(-hx, -hy2, -hz), (-hx, -hy2, hz), (-hx, hy2, hz), (-hx, hy2, -hz)]),
        # +Y top
        ((0, 1, 0), [(-hx, hy2, hz), (hx, hy2, hz), (hx, hy2, -hz), (-hx, hy2, -hz)]),
        # -Y bottom
        ((0, -1, 0), [(-hx, -hy2, -hz), (hx, -hy2, -hz), (hx, -hy2, hz), (-hx, -hy2, hz)]),
    ]
    pos_list: list[tuple[float, float, float]] = []
    norm_list: list[tuple[float, float, float]] = []
    idx_list: list[int] = []
    for fi, (n, verts) in enumerate(faces):
        base = fi * 4
        for vx, vy, vz in verts:
            pos_list.append((vx + cx, vy + cy, vz + cz))
            norm_list.append(n)
        idx_list.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    return MeshData(
        positions=np.array(pos_list, dtype=np.float32),
        normals=np.array(norm_list, dtype=np.float32),
        indices=np.array(idx_list, dtype=np.uint32),
        material_name=material_name,
    )


def make_cylinder(
    radius: float,
    length: float,
    material_name: str,
    segments: int = 12,
    axis: str = "z",
    center: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> MeshData:
    """Create a capped cylinder aligned along 'x', 'y', or 'z'."""
    half = length * 0.5
    pos_list: list[tuple[float, float, float]] = []
    norm_list: list[tuple[float, float, float]] = []
    idx_list: list[int] = []

    def _orient(u: float, v: float, w: float) -> tuple[float, float, float]:
        if axis == "z":
            return (u, v, w)
        if axis == "y":
            return (u, w, -v)
        return (w, v, -u)

    cx, cy, cz = center
    # Side ring
    side_start = 0
    for i in range(segments):
        ang = 2.0 * math.pi * i / segments
        ca, sa = math.cos(ang), math.sin(ang)
        for w in (-half, half):
            ox, oy, oz = _orient(radius * ca, radius * sa, w)
            nx, ny, nz = _orient(ca, sa, 0.0)
            pos_list.append((ox + cx, oy + cy, oz + cz))
            norm_list.append((nx, ny, nz))
    for i in range(segments):
        i0 = side_start + i * 2
        i1 = side_start + ((i + 1) % segments) * 2
        idx_list.extend([i0, i1, i1 + 1, i0, i1 + 1, i0 + 1])

    # End caps
    for sign, w in ((-1.0, -half), (1.0, half)):
        cap_center = len(pos_list)
        ox, oy, oz = _orient(0.0, 0.0, w)
        nx, ny, nz = _orient(0.0, 0.0, sign)
        pos_list.append((ox + cx, oy + cy, oz + cz))
        norm_list.append((nx, ny, nz))
        ring_start = len(pos_list)
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            ox, oy, oz = _orient(radius * math.cos(ang), radius * math.sin(ang), w)
            pos_list.append((ox + cx, oy + cy, oz + cz))
            norm_list.append((nx, ny, nz))
        for i in range(segments):
            a = ring_start + i
            b = ring_start + (i + 1) % segments
            if sign > 0:
                idx_list.extend([cap_center, a, b])
            else:
                idx_list.extend([cap_center, b, a])

    return MeshData(
        positions=np.array(pos_list, dtype=np.float32),
        normals=np.array(norm_list, dtype=np.float32),
        indices=np.array(idx_list, dtype=np.uint32),
        material_name=material_name,
    )


def make_tube_along_points(
    points: list[tuple[float, float, float]],
    radius: float,
    material_name: str,
    radial_segments: int = 10,
) -> MeshData:
    """Sweep a circular tube along a 3D polyline using parallel transport frames."""
    pts = np.array(points, dtype=np.float64)
    n_pts = len(pts)
    if n_pts < 2:
        raise ValueError("Tube requires at least 2 points")

    tangents = np.zeros_like(pts)
    tangents[0] = pts[1] - pts[0]
    tangents[-1] = pts[-1] - pts[-2]
    for i in range(1, n_pts - 1):
        tangents[i] = pts[i + 1] - pts[i - 1]
    norms = np.linalg.norm(tangents, axis=1, keepdims=True)
    tangents = np.divide(tangents, np.maximum(norms, 1e-9))

    # Pick initial normal perpendicular to tangents[0]
    ref = np.array([0.0, 1.0, 0.0]) if abs(tangents[0, 1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    normal = np.cross(tangents[0], ref)
    normal /= max(float(np.linalg.norm(normal)), 1e-9)

    pos_list: list[tuple[float, float, float]] = []
    norm_list: list[tuple[float, float, float]] = []
    idx_list: list[int] = []

    for i in range(n_pts):
        t = tangents[i]
        if i > 0:
            # Project previous normal onto plane perpendicular to current tangent
            normal = normal - np.dot(normal, t) * t
            nlen = float(np.linalg.norm(normal))
            if nlen < 1e-6:
                ref = np.array([0.0, 1.0, 0.0]) if abs(t[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
                normal = np.cross(t, ref)
                nlen = float(np.linalg.norm(normal))
            normal /= max(nlen, 1e-9)
        binormal = np.cross(t, normal)
        for j in range(radial_segments):
            ang = 2.0 * math.pi * j / radial_segments
            dvec = math.cos(ang) * normal + math.sin(ang) * binormal
            p = pts[i] + radius * dvec
            pos_list.append((float(p[0]), float(p[1]), float(p[2])))
            norm_list.append((float(dvec[0]), float(dvec[1]), float(dvec[2])))

    for i in range(n_pts - 1):
        r0 = i * radial_segments
        r1 = (i + 1) * radial_segments
        for j in range(radial_segments):
            jn = (j + 1) % radial_segments
            idx_list.extend([r0 + j, r1 + j, r1 + jn, r0 + j, r1 + jn, r0 + jn])

    return MeshData(
        positions=np.array(pos_list, dtype=np.float32),
        normals=np.array(norm_list, dtype=np.float32),
        indices=np.array(idx_list, dtype=np.uint32),
        material_name=material_name,
    )


def merge_meshes_by_material(meshes: list[MeshData]) -> list[MeshData]:
    """Batch multiple MeshData primitives sharing the same material into single draw primitives."""
    grouped: dict[str, list[MeshData]] = {}
    for m in meshes:
        grouped.setdefault(m.material_name, []).append(m)

    merged: list[MeshData] = []
    for mat_name, mlist in grouped.items():
        if len(mlist) == 1:
            merged.append(mlist[0])
            continue
        pos_parts = []
        norm_parts = []
        idx_parts = []
        offset = 0
        for m in mlist:
            pos_parts.append(m.positions)
            norm_parts.append(m.normals)
            idx_parts.append(m.indices + np.uint32(offset))
            offset += len(m.positions)
        merged.append(
            MeshData(
                positions=np.concatenate(pos_parts, axis=0),
                normals=np.concatenate(norm_parts, axis=0),
                indices=np.concatenate(idx_parts, axis=0),
                material_name=mat_name,
            )
        )
    return merged


@dataclass
class GLBBuilder:
    """Assembles materials, shared meshes, and hierarchical nodes into a single binary .glb."""

    asset_extras: dict[str, Any] = field(default_factory=dict)
    _materials: dict[str, int] = field(default_factory=dict)
    _material_defs: list[dict[str, Any]] = field(default_factory=list)
    _meshes: list[dict[str, Any]] = field(default_factory=list)
    _mesh_cache: dict[str, int] = field(default_factory=dict)
    _nodes: list[dict[str, Any]] = field(default_factory=list)
    _root_children: list[int] = field(default_factory=list)
    _buffer_views: list[dict[str, Any]] = field(default_factory=list)
    _accessors: list[dict[str, Any]] = field(default_factory=list)
    _bin_chunks: list[bytes] = field(default_factory=list)
    _bin_len: int = 0
    _triangle_count: int = 0

    def add_material(self, spec: MaterialSpec) -> int:
        if spec.name in self._materials:
            return self._materials[spec.name]
        idx = len(self._material_defs)
        mat: dict[str, Any] = {
            "name": spec.name,
            "pbrMetallicRoughness": {
                "baseColorFactor": [round(c, 4) for c in spec.base_color],
                "metallicFactor": round(spec.metallic, 4),
                "roughnessFactor": round(spec.roughness, 4),
            },
        }
        if any(c > 0.0 for c in spec.emissive):
            mat["emissiveFactor"] = [round(c, 4) for c in spec.emissive]
        if spec.alpha_mode != "OPAQUE":
            mat["alphaMode"] = spec.alpha_mode
        if spec.double_sided:
            mat["doubleSided"] = True
        self._materials[spec.name] = idx
        self._material_defs.append(mat)
        return idx

    def _append_bytes(self, data: bytes, target: int) -> int:
        # 4-byte align start offset
        pad = (4 - (self._bin_len % 4)) % 4
        if pad:
            self._bin_chunks.append(b"\x00" * pad)
            self._bin_len += pad
        offset = self._bin_len
        self._bin_chunks.append(data)
        self._bin_len += len(data)
        bv_idx = len(self._buffer_views)
        self._buffer_views.append(
            {
                "buffer": 0,
                "byteOffset": offset,
                "byteLength": len(data),
                "target": target,
            }
        )
        return bv_idx

    def register_mesh(self, name: str, primitives: list[MeshData], cache_key: str | None = None) -> int:
        """Add a multi-primitive mesh (optionally cached by key for instanced reuse)."""
        if cache_key and cache_key in self._mesh_cache:
            return self._mesh_cache[cache_key]

        batched = merge_meshes_by_material(primitives)
        gltf_prims: list[dict[str, Any]] = []
        for m in batched:
            if m.material_name not in self._materials:
                raise KeyError(f"Material not registered: {m.material_name}")
            mat_idx = self._materials[m.material_name]

            pos_bytes = np.ascontiguousarray(m.positions, dtype="<f4").tobytes()
            pos_bv = self._append_bytes(pos_bytes, target=34962)  # ARRAY_BUFFER
            pmin = [round(float(x), 6) for x in m.positions.min(axis=0)]
            pmax = [round(float(x), 6) for x in m.positions.max(axis=0)]
            pos_acc = len(self._accessors)
            self._accessors.append(
                {
                    "bufferView": pos_bv,
                    "componentType": 5126,  # FLOAT
                    "count": len(m.positions),
                    "type": "VEC3",
                    "min": pmin,
                    "max": pmax,
                }
            )

            norm_bytes = np.ascontiguousarray(m.normals, dtype="<f4").tobytes()
            norm_bv = self._append_bytes(norm_bytes, target=34962)
            norm_acc = len(self._accessors)
            self._accessors.append(
                {
                    "bufferView": norm_bv,
                    "componentType": 5126,
                    "count": len(m.normals),
                    "type": "VEC3",
                }
            )

            use_u16 = len(m.positions) < 65535
            if use_u16:
                idx_arr = np.ascontiguousarray(m.indices, dtype="<u2")
                comp_type = 5123  # UNSIGNED_SHORT
            else:
                idx_arr = np.ascontiguousarray(m.indices, dtype="<u4")
                comp_type = 5125  # UNSIGNED_INT
            idx_bv = self._append_bytes(idx_arr.tobytes(), target=34963)  # ELEMENT_ARRAY_BUFFER
            idx_acc = len(self._accessors)
            self._accessors.append(
                {
                    "bufferView": idx_bv,
                    "componentType": comp_type,
                    "count": len(m.indices),
                    "type": "SCALAR",
                }
            )
            self._triangle_count += int(len(m.indices) // 3)
            gltf_prims.append(
                {
                    "attributes": {"POSITION": pos_acc, "NORMAL": norm_acc},
                    "indices": idx_acc,
                    "material": mat_idx,
                }
            )

        mesh_idx = len(self._meshes)
        self._meshes.append({"name": name, "primitives": gltf_prims})
        if cache_key:
            self._mesh_cache[cache_key] = mesh_idx
        return mesh_idx

    def add_node(
        self,
        name: str,
        mesh_idx: int | None = None,
        translation: tuple[float, float, float] | None = None,
        rotation: tuple[float, float, float, float] | None = None,
        scale: tuple[float, float, float] | None = None,
        extras: dict[str, Any] | None = None,
        parent_idx: int | None = None,
    ) -> int:
        node: dict[str, Any] = {"name": name}
        if mesh_idx is not None:
            node["mesh"] = mesh_idx
        if translation is not None and any(abs(v) > 1e-7 for v in translation):
            node["translation"] = [round(v, 6) for v in translation]
        if rotation is not None:
            node["rotation"] = [round(v, 6) for v in rotation]
        if scale is not None and any(abs(v - 1.0) > 1e-7 for v in scale):
            node["scale"] = [round(v, 6) for v in scale]
        if extras:
            node["extras"] = extras
        idx = len(self._nodes)
        self._nodes.append(node)
        if parent_idx is None:
            self._root_children.append(idx)
        else:
            self._nodes[parent_idx].setdefault("children", []).append(idx)
        return idx

    def to_glb_bytes(self) -> bytes:
        """Serialize deterministic glTF 2.0 binary GLB bytes."""
        # Pad BIN chunk to 4-byte boundary with 0x00
        bin_pad = (4 - (self._bin_len % 4)) % 4
        bin_data = b"".join(self._bin_chunks) + (b"\x00" * bin_pad)

        gltf: dict[str, Any] = {
            "asset": {
                "version": "2.0",
                "generator": "3DNetbox Parametric GLB Generator v1.0",
                "copyright": "CC0-1.0 3DNetbox Project",
            },
            "scene": 0,
            "scenes": [{"name": "3DNetboxScene", "nodes": self._root_children}],
            "nodes": self._nodes,
            "materials": self._material_defs,
            "meshes": self._meshes,
            "buffers": [{"byteLength": len(bin_data)}],
            "bufferViews": self._buffer_views,
            "accessors": self._accessors,
        }
        if self.asset_extras:
            gltf["asset"]["extras"] = self.asset_extras

        json_bytes = json.dumps(gltf, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
        json_pad = (4 - (len(json_bytes) % 4)) % 4
        json_chunk = json_bytes + (b" " * json_pad)

        total_length = 12 + 8 + len(json_chunk) + 8 + len(bin_data)
        header = struct.pack("<III", 0x46546C67, 2, total_length)  # 'glTF', version 2
        j_hdr = struct.pack("<II", len(json_chunk), 0x4E4F534A)  # 'JSON'
        b_hdr = struct.pack("<II", len(bin_data), 0x004E4942)  # 'BIN\0'
        return header + j_hdr + json_chunk + b_hdr + bin_data

    def write(self, path: Path) -> int:
        path.parent.mkdir(parents=True, exist_ok=True)
        data = self.to_glb_bytes()
        path.write_bytes(data)
        return len(data)
