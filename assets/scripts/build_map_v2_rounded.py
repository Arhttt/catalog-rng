"""Build a complete rounded Studs island map (`COL_Map_V2_Rounded`) beside the old square map.

Uses the old map (`COL_Map_Expansion_Studs` + `COL_Map_Mountains_Studs`) as layout reference:
  - Crescent sandy beach, turquoise ocean bay & wooden pier on +Y
  - Organic rounded island of randomized walkable rolling meadow plains (6x6 XY, 2.0-stud steps)
  - Non-repeating randomized horseshoe barrier mountains wrapping West (-X), Back (-Y) & East (+X)
  - Back-center carved waterfall gorge & cascading plunge pool
  - All 5 approved Oak Tree variations randomly distributed across mountain terraces & meadow hills

Keep existing `COL_Map_*` and `COL_Showcase_*` collections completely untouched.

Usage (headless):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ^
    assets/blend/map/mapa_arthur_studs.blend --python-exit-code 1 ^
    -P assets/scripts/build_map_v2_rounded.py -- --save assets/blend/map/mapa_arthur_studs.blend
"""

from __future__ import annotations

import argparse
from collections import deque
import json
import math
import os
import random
import sys

import bmesh
import bpy

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
KIT_DIR = os.path.abspath(
    os.path.join(SCRIPT_DIR, "..", "..", ".agents", "skills", "stud-world-art-modeling", "scripts")
)
for p in (SCRIPT_DIR, KIT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import animate_oak_trees
import animate_waterfall_v2
import expand_mapa_arthur_studs as exp
import stud_pro_kit
import build_paths_v2
import build_spawn_v2

COL_MAP_V2 = "COL_Map_V2_Rounded"
MAP_ORIGIN = (-1180.0, -200.0, 0.0)
SPAWN_LOCAL_XY = (0.0, 148.0)
ENABLE_GRAVEL_PATHS = False

# (dest_name, src_name, local_x, local_y, rot_deg, target_elev, pad_r, tree_clear_r, forecourt_r)
LANDMARK_SPECS = (
    ("SM_MapV2_Prop_WishingWell", "PROP_ParkMarket_StudStand", -18.0, -102.0, 0.0, 4.0, 18.0, 34.0, 14.5),
    ("SM_MapV2_Prop_PotionShop", "PROP_ParkGazebo", -156.0, 24.0, -90.0, 4.0, 21.0, 38.0, 16.0),
    ("SM_MapV2_Prop_MarketStall", "PROP_ParkMarket_Booth", 144.0, 48.0, 180.0, 3.0, 15.0, 32.0, 11.5),
)

TERRAIN_XY = 6.0
TERRAIN_STEP_Z = 2.0
T_MIN, T_MAX = -62, 61

TERRAIN_X_SLICES = ((-62, -21), (-20, 20), (21, 61))
TERRAIN_Y_SLICES = ((-62, -21), (-20, 20), (21, 61))

MTN_XY = 4.0
MTN_Z = 4.0
M_MIN, M_MAX = -112, 112

MTN_CHUNK_SPECS = (
    # West Wing (ix <= -56)
    ("SM_MapV2_Mtn_W1", -112, -56, -112, -56),
    ("SM_MapV2_Mtn_W2", -112, -56, -55, -26),
    ("SM_MapV2_Mtn_W3", -112, -56, -25, 4),
    ("SM_MapV2_Mtn_W4", -112, -56, 5, 76),
    # Back Arc (-55 <= ix <= 55, iy <= 0)
    ("SM_MapV2_Mtn_S1", -55, -28, -112, 0),
    ("SM_MapV2_Mtn_S2", -27, -1, -112, 0),
    ("SM_MapV2_Mtn_S3", 0, 27, -112, 0),
    ("SM_MapV2_Mtn_S4", 28, 55, -112, 0),
    # East Wing (ix >= 56)
    ("SM_MapV2_Mtn_E1", 56, 112, -112, -56),
    ("SM_MapV2_Mtn_E2", 56, 112, -55, -26),
    ("SM_MapV2_Mtn_E3", 56, 112, -25, 4),
    ("SM_MapV2_Mtn_E4", 56, 112, 5, 76),
)

OAK_TREE_SOURCES = (
    "SM_OakTree_01_Asymmetric",
    "SM_OakTree_02_Umbrella",
    "SM_OakTree_03_Spreading",
    "SM_OakTree_04_Grand",
    "SM_OakTree_05_TieredAncient",
)


# ---------------------------------------------------------------------------
# Deterministic 2D Noise Helpers
# ---------------------------------------------------------------------------

def _hash2(ix: int, iy: int, seed: int = 0) -> float:
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return n / 4294967295.0


def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _vnoise(x: float, y: float, seed: int = 0) -> float:
    ix = math.floor(x)
    iy = math.floor(y)
    fx = _smoothstep(x - ix)
    fy = _smoothstep(y - iy)
    v00 = _hash2(ix, iy, seed)
    v10 = _hash2(ix + 1, iy, seed)
    v01 = _hash2(ix, iy + 1, seed)
    v11 = _hash2(ix + 1, iy + 1, seed)
    nx0 = v00 + (v10 - v00) * fx
    nx1 = v01 + (v11 - v01) * fx
    return nx0 + (nx1 - nx0) * fy


def _fbm(x: float, y: float, octaves: int = 3, seed: int = 0) -> float:
    amp = 0.5
    freq = 1.0
    total = 0.0
    norm = 0.0
    for i in range(octaves):
        total += amp * _vnoise(x * freq, y * freq, seed + i * 31)
        norm += amp
        amp *= 0.5
        freq *= 2.05
    return total / max(1e-6, norm)


# ---------------------------------------------------------------------------
# Materials (Beveled Square Studs via NG_StudBump1x1)
# ---------------------------------------------------------------------------

def _create_map_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = [
        ("grass_main", "M_Barrier_GrassMain", "56963A", 0.56),
        ("grass_sun", "M_Barrier_GrassSun", "63A643", 0.54),
        ("grass_dark", "M_Barrier_GrassDark", "498430", 0.60),
        ("dirt_main", "M_Barrier_DirtMain", "6B4426", 0.78),
        ("dirt_dark", "M_Barrier_DirtDark", "56351C", 0.82),
        ("dirt_light", "M_Barrier_DirtLight", "7A502E", 0.74),
        ("stone_main", "M_Barrier_StoneMain", "7D828A", 0.80),
        ("stone_dark", "M_Barrier_StoneDark", "646970", 0.84),
        ("stone_light", "M_Barrier_StoneLight", "92979F", 0.76),
        ("gravel_light", "M_MapV2_GravelLight", "B2AC9E", 0.78),
        ("gravel_mid", "M_MapV2_GravelMid", "948E82", 0.82),
        ("gravel_dark", "M_MapV2_GravelDark", "757066", 0.86),
        ("gravel_earth", "M_MapV2_GravelEarth", "8A775E", 0.84),
        ("sand_main", "M_MapV2_SandMain", "E3CF9E", 0.72),
        ("sand_light", "M_MapV2_SandLight", "EFE0B6", 0.68),
        ("water_deep", "M_MapV2_WaterDeep", "3B8FC2", 0.18),
        ("water_shallow", "M_MapV2_WaterShallow", "56B2DF", 0.16),
        ("water_foam", "M_MapV2_WaterFoam", "BFE8F7", 0.24),
        ("wood_pier", "M_MapV2_WoodPier", "7D5736", 0.72),
        ("wood_post", "M_MapV2_WoodPost", "5C3E24", 0.76),
    ]
    mats: list[bpy.types.Material] = []
    idx: dict[str, int] = {}
    for i, (key, mname, hex_col, rough) in enumerate(specs):
        mats.append(stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=stud_ng))
        idx[key] = i
    return mats, idx


def _create_r6_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = [
        ("r6_skin", "M_MtnShowcase_R6Skin", "F5CD30", 0.42),
        ("r6_torso", "M_MtnShowcase_R6Torso", "0D69AC", 0.45),
        ("r6_legs", "M_MtnShowcase_R6Legs", "4B974B", 0.48),
    ]
    mats: list[bpy.types.Material] = []
    idx: dict[str, int] = {}
    for i, (key, mname, hex_col, rough) in enumerate(specs):
        mats.append(stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=stud_ng))
        idx[key] = i
    return mats, idx


# ---------------------------------------------------------------------------
# Generic Bounded Watertight Voxel Repair + Mesh Builder
# ---------------------------------------------------------------------------

def _repair_chunk_voxels(
    chunk_vox: dict[tuple[int, int, int], str],
    x_min: int,
    x_max: int,
    y_min: int,
    y_max: int,
    fill_mat: str = "dirt_dark",
) -> dict[tuple[int, int, int], str]:
    """Ensure 1 closed 6-connected manifold shell with 0 non-manifold edges inside [x_min..x_max, y_min..y_max]."""
    if not chunk_vox:
        return chunk_vox

    dirs6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))

    def prune_connected() -> None:
        grounds = [k for k in chunk_vox if k[2] == 0]
        start = grounds[0] if grounds else min(chunk_vox.keys(), key=lambda k: k[2])
        visited = {start}
        q = deque([start])
        while q:
            cx, cy, cz = q.popleft()
            for dx, dy, dz in dirs6:
                nb = (cx + dx, cy + dy, cz + dz)
                if nb in chunk_vox and nb not in visited:
                    visited.add(nb)
                    q.append(nb)
        for k in list(chunk_vox.keys()):
            if k not in visited:
                del chunk_vox[k]

    def fill_enclosed_air() -> bool:
        xs = [k[0] for k in chunk_vox]
        ys = [k[1] for k in chunk_vox]
        zs = [k[2] for k in chunk_vox]
        x0, x1 = min(xs) - 1, max(xs) + 1
        y0, y1 = min(ys) - 1, max(ys) + 1
        z0, z1 = 0, max(zs) + 1

        start = (x0, y0, z0)
        outside = {start}
        q = deque([start])
        while q:
            cx, cy, cz = q.popleft()
            for dx, dy, dz in dirs6:
                nx, ny, nz = cx + dx, cy + dy, cz + dz
                if nx < x0 or nx > x1 or ny < y0 or ny > y1 or nz < z0 or nz > z1:
                    continue
                nb = (nx, ny, nz)
                if nb not in chunk_vox and nb not in outside:
                    outside.add(nb)
                    q.append(nb)

        filled = False
        for ix in range(x0 + 1, x1):
            for iy in range(y0 + 1, y1):
                for iz in range(z0, z1):
                    cell = (ix, iy, iz)
                    if cell not in chunk_vox and cell not in outside:
                        chunk_vox[cell] = fill_mat
                        filled = True
        return filled

    prune_connected()
    fill_enclosed_air()

    for _ in range(10):
        xs = [k[0] for k in chunk_vox]
        ys = [k[1] for k in chunk_vox]
        zs = [k[2] for k in chunk_vox]
        rx0, rx1 = max(x_min, min(xs)), min(x_max, max(xs))
        ry0, ry1 = max(y_min, min(ys)), min(y_max, max(ys))
        rz0, rz1 = 0, max(zs)
        to_add: dict[tuple[int, int, int], str] = {}

        for ix in range(rx0, rx1):
            for iy in range(ry0, ry1):
                for iz in range(rz0, rz1 + 1):
                    a = (ix, iy, iz) in chunk_vox
                    b = (ix + 1, iy + 1, iz) in chunk_vox
                    c = (ix + 1, iy, iz) in chunk_vox
                    d = (ix, iy + 1, iz) in chunk_vox
                    if a and b and not c and not d:
                        to_add[(ix + 1, iy, iz)] = chunk_vox[(ix, iy, iz)]
                    elif c and d and not a and not b:
                        to_add[(ix, iy, iz)] = chunk_vox[(ix + 1, iy, iz)]

        for ix in range(rx0, rx1):
            for iy in range(ry0, ry1 + 1):
                for iz in range(rz0, rz1):
                    a = (ix, iy, iz) in chunk_vox
                    b = (ix + 1, iy, iz + 1) in chunk_vox
                    c = (ix + 1, iy, iz) in chunk_vox
                    d = (ix, iy, iz + 1) in chunk_vox
                    if a and b and not c and not d:
                        to_add[(ix + 1, iy, iz)] = chunk_vox[(ix, iy, iz)]
                    elif c and d and not a and not b:
                        to_add[(ix, iy, iz)] = chunk_vox[(ix + 1, iy, iz)]

        for ix in range(rx0, rx1 + 1):
            for iy in range(ry0, ry1):
                for iz in range(rz0, rz1):
                    a = (ix, iy, iz) in chunk_vox
                    b = (ix, iy + 1, iz + 1) in chunk_vox
                    c = (ix, iy + 1, iz) in chunk_vox
                    d = (ix, iy, iz + 1) in chunk_vox
                    if a and b and not c and not d:
                        to_add[(ix, iy + 1, iz)] = chunk_vox[(ix, iy, iz)]
                    elif c and d and not a and not b:
                        to_add[(ix, iy, iz)] = chunk_vox[(ix, iy + 1, iz)]

        if not to_add:
            if not fill_enclosed_air():
                break
            continue
        chunk_vox.update(to_add)
        prune_connected()
        fill_enclosed_air()

    return chunk_vox


def _emit_voxel_mesh(
    col: bpy.types.Collection,
    name: str,
    vox: dict[tuple[int, int, int], str],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    scale_xy: float,
    scale_z: float,
) -> bpy.types.Object:
    bm = bmesh.new()
    vcache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

    def gv(vx: int, vy: int, vz: int) -> bmesh.types.BMVert:
        key = (vx, vy, vz)
        v = vcache.get(key)
        if v is None:
            v = bm.verts.new((vx * scale_xy, vy * scale_xy, vz * scale_z))
            vcache[key] = v
        return v

    face_specs = (
        ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))),
        ((-1, 0, 0), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1))),
        ((0, 1, 0), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1))),
        ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
        ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))),
        ((0, 0, -1), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))),
    )

    for (ix, iy, iz), mkey in vox.items():
        m_i = mat_idx[mkey]
        for (dx, dy, dz), corners in face_specs:
            if (ix + dx, iy + dy, iz + dz) not in vox:
                verts = tuple(gv(ix + cx, iy + cy, iz + cz) for cx, cy, cz in corners)
                f = bm.faces.new(verts)
                f.material_index = m_i

    obj = stud_pro_kit.finalize_bmesh_object(col, name, bm, mats, location=MAP_ORIGIN)
    tris = len(obj.data.polygons) * 2
    if tris >= 19500:
        raise RuntimeError(f"{name} reached {tris} tris (>= 19500 Roblox threshold)")
    return obj


def _emit_terrain_voxel_mesh(
    col: bpy.types.Collection,
    name: str,
    vox: dict[tuple[int, int, int], str],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    scale_xy: float,
    scale_z: float,
    subdiv_cells: set[tuple[int, int, int]],
    beach_micro_base: dict[tuple[int, int], tuple[bool, str]],
    gravel_field: build_paths_v2.GravelPathField,
) -> bpy.types.Object:
    """Emit watertight terrain chunk with 3x3 (2x2-stud) top micro-cells along gravel paths."""
    bm = bmesh.new()
    micro_xy = scale_xy / 3.0
    vcache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

    def gv(mx: int, my: int, vz: int) -> bmesh.types.BMVert:
        key = (mx, my, vz)
        v = vcache.get(key)
        if v is None:
            v = bm.verts.new((mx * micro_xy, my * micro_xy, vz * scale_z))
            vcache[key] = v
        return v

    def edge_key(a: tuple[int, int, int], b: tuple[int, int, int]) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
        return (a, b) if a < b else (b, a)

    # Precompute all horizontal coarse edges belonging to exposed +Z faces of subdiv_cells
    split_edges: set[tuple[tuple[int, int, int], tuple[int, int, int]]] = set()
    for ix, iy, iz in subdiv_cells:
        if (ix, iy, iz) not in vox or (ix, iy, iz + 1) in vox:
            continue
        vz = iz + 1
        c00 = (3 * ix, 3 * iy, vz)
        c10 = (3 * (ix + 1), 3 * iy, vz)
        c11 = (3 * (ix + 1), 3 * (iy + 1), vz)
        c01 = (3 * ix, 3 * (iy + 1), vz)
        split_edges.add(edge_key(c00, c10))
        split_edges.add(edge_key(c10, c11))
        split_edges.add(edge_key(c11, c01))
        split_edges.add(edge_key(c01, c00))

    face_specs = (
        ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))),
        ((-1, 0, 0), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1))),
        ((0, 1, 0), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1))),
        ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
        ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))),
        ((0, 0, -1), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))),
    )

    def side_micro_coords(ix: int, iy: int, dx: int, dy: int) -> tuple[tuple[int, int], tuple[int, int], tuple[int, int]]:
        if dx == 1:
            return ((3 * ix + 2, 3 * iy + 0), (3 * ix + 2, 3 * iy + 1), (3 * ix + 2, 3 * iy + 2))
        if dx == -1:
            return ((3 * ix + 0, 3 * iy + 2), (3 * ix + 0, 3 * iy + 1), (3 * ix + 0, 3 * iy + 0))
        if dy == 1:
            return ((3 * ix + 2, 3 * iy + 2), (3 * ix + 1, 3 * iy + 2), (3 * ix + 0, 3 * iy + 2))
        return ((3 * ix + 0, 3 * iy + 0), (3 * ix + 1, 3 * iy + 0), (3 * ix + 2, 3 * iy + 0))

    for (ix, iy, iz), base_mat in vox.items():
        m_base_i = mat_idx[base_mat]
        is_beach, top_base_mat = beach_micro_base.get((ix, iy), (False, base_mat))

        for (dx, dy, dz), corners in face_specs:
            if (ix + dx, iy + dy, iz + dz) in vox:
                continue

            # Exposed +Z top face on a gravel-subdivided tile -> emit 3x3 (2x2-stud) micro-quads
            if dz == 1 and (ix, iy, iz) in subdiv_cells:
                vz = iz + 1
                for sx in range(3):
                    for sy in range(3):
                        mx = 3 * ix + sx
                        my = 3 * iy + sy
                        mkey = gravel_field.classify_micro_cell(mx, my, is_beach, base_mat)
                        f = bm.faces.new((
                            gv(mx, my, vz),
                            gv(mx + 1, my, vz),
                            gv(mx + 1, my + 1, vz),
                            gv(mx, my + 1, vz),
                        ))
                        f.material_index = mat_idx[mkey]
                continue

            p = tuple((3 * (ix + cx), 3 * (iy + cy), iz + cz) for cx, cy, cz in corners)
            ring: list[tuple[int, int, int]] = []
            for k in range(4):
                pa = p[k]
                pb = p[(k + 1) % 4]
                ring.append(pa)
                if edge_key(pa, pb) in split_edges:
                    dmx = (pb[0] - pa[0]) // 3
                    dmy = (pb[1] - pa[1]) // 3
                    ring.append((pa[0] + dmx, pa[1] + dmy, pa[2]))
                    ring.append((pa[0] + 2 * dmx, pa[1] + 2 * dmy, pa[2]))

            # Compute riser material index helper if this is an exposed top-step side face of a subdiv cell
            is_top_riser = dz == 0 and (ix, iy, iz) in subdiv_cells
            edge_mats: list[int] | None = None
            if is_top_riser:
                edge_mats = []
                for emx, emy in side_micro_coords(ix, iy, dx, dy):
                    cm = gravel_field.classify_micro_cell(emx, emy, is_beach, top_base_mat)
                    if cm != top_base_mat:
                        r_mat = "gravel_earth" if (not is_beach and _hash2(emx, emy, 991) < 0.45) else "gravel_dark"
                        edge_mats.append(mat_idx[r_mat])
                    else:
                        edge_mats.append(m_base_i)

            if len(ring) == 4:
                riser_i = m_base_i
                if edge_mats is not None and sum(1 for mi in edge_mats if mi != m_base_i) >= 2:
                    riser_i = next(mi for mi in edge_mats if mi != m_base_i)
                f = bm.faces.new(tuple(gv(*r) for r in ring))
                f.material_index = riser_i
            elif len(ring) == 8 and edge_key(p[0], p[1]) in split_edges and edge_key(p[2], p[3]) in split_edges:
                quads = (
                    (ring[0], ring[1], ring[6], ring[7]),
                    (ring[1], ring[2], ring[5], ring[6]),
                    (ring[2], ring[3], ring[4], ring[5]),
                )
                for q_i, qpts in enumerate(quads):
                    f = bm.faces.new(tuple(gv(*r) for r in qpts))
                    f.material_index = edge_mats[q_i] if edge_mats is not None else m_base_i
            else:
                cx_f = 0.25 * sum(pt[0] for pt in p) * micro_xy
                cy_f = 0.25 * sum(pt[1] for pt in p) * micro_xy
                cz_f = 0.25 * sum(pt[2] for pt in p) * scale_z
                c_vert = bm.verts.new((cx_f, cy_f, cz_f))
                riser_i = m_base_i
                if edge_mats is not None and sum(1 for mi in edge_mats if mi != m_base_i) >= 2:
                    riser_i = next(mi for mi in edge_mats if mi != m_base_i)
                rn = len(ring)
                for k in range(rn):
                    f = bm.faces.new((c_vert, gv(*ring[k]), gv(*ring[(k + 1) % rn])))
                    f.material_index = riser_i

    obj = stud_pro_kit.finalize_bmesh_object(col, name, bm, mats, location=MAP_ORIGIN)
    tris = len(obj.data.polygons) * 2
    if tris >= 19500:
        raise RuntimeError(f"{name} reached {tris} tris (>= 19500 Roblox threshold)")
    return obj


# ---------------------------------------------------------------------------
# Part A — Rounded Walkable Rolling Meadow Terrain + Crescent Beach (9 Chunks)
# ---------------------------------------------------------------------------

def _terrain_chunk_id(ix: int, iy: int) -> tuple[int, int]:
    cx = next((i for i, (a, b) in enumerate(TERRAIN_X_SLICES) if a <= ix <= b), -1)
    cy = next((i for i, (a, b) in enumerate(TERRAIN_Y_SLICES) if a <= iy <= b), -1)
    return cx, cy


def _generate_rounded_terrain() -> tuple[dict[tuple[int, int], int], set[tuple[int, int]], set[tuple[int, int]]]:
    """Generate rounded organic island terrain with randomized rolling plains & crescent beach."""
    levels: dict[tuple[int, int], int] = {}
    beach_tiles: set[tuple[int, int]] = set()
    pool_tiles: set[tuple[int, int]] = set()

    for ix in range(T_MIN, T_MAX + 1):
        for iy in range(T_MIN, T_MAX + 1):
            r = math.sqrt(ix * ix + iy * iy)
            ang = math.atan2(iy, ix)  # +pi/2 = +Y beach
            warp = (_fbm(ix * 0.045 + 2.1, iy * 0.045 - 1.7, 3, seed=51) - 0.5) * 9.0
            bay_indent = 6.5 * max(0.0, math.sin(ang) - 0.25)
            r_max = 55.5 + 3.6 * math.sin(3.0 * ang + 0.5) + 2.4 * math.cos(5.0 * ang - 1.1) + warp - bay_indent
            if r > r_max:
                continue

            # Domain-warped organic rolling terrain undulations
            wx = ix + (_fbm(ix * 0.032 + 4.3, iy * 0.032 - 2.9, 3, seed=101) - 0.5) * 22.0
            wy = iy + (_fbm(ix * 0.032 - 6.7, iy * 0.032 + 1.8, 3, seed=211) - 0.5) * 20.0

            broad_wave = (_fbm(wx * 0.028 + 1.9, wy * 0.028 - 2.4, 3, seed=307) - 0.5) * 3.2
            cross_wave = 0.65 * math.sin(wx * 0.052 + wy * 0.031 + 0.8)

            # South-to-North gentle grade: higher back highlands (-Y), gentle mid plains, sloping to +Y beach
            back_rise = 3.2 * _smoothstep((-iy - 4.0) / 42.0)
            wing_rise = 1.4 * _smoothstep((abs(ix) - 18.0) / 30.0) * _smoothstep((30.0 - iy) / 45.0)
            elev = 2.6 + back_rise + wing_rise + broad_wave + cross_wave

            # Wide gentle central Roll/Arena basin stabilization around (0, +8)
            hub_d = math.sqrt((ix / 21.0) ** 2 + ((iy - 6.0) / 18.0) ** 2)
            if hub_d < 1.0:
                w_hub = _smoothstep(1.0 - hub_d) * 0.72
                elev = elev * (1.0 - w_hub) + 2.4 * w_hub

            # Gentle flat pad around Spawn Sanctuary red-square location (local 0, 148)
            sp_dx = ix * TERRAIN_XY - SPAWN_LOCAL_XY[0]
            sp_dy = iy * TERRAIN_XY - SPAWN_LOCAL_XY[1]
            sp_r = math.sqrt(sp_dx * sp_dx + sp_dy * sp_dy)
            if sp_r <= 44.0:
                elev = 3.0
            elif sp_r <= 68.0:
                w_sp = _smoothstep((68.0 - sp_r) / 24.0)
                elev = elev * (1.0 - w_sp) + 3.0 * w_sp

            # Level terrain pads beneath relocated old-map landmarks
            lx_tile = ix * TERRAIN_XY
            ly_tile = iy * TERRAIN_XY
            for _dname, _sname, lm_x, lm_y, _rot, target_elev, pad_r, _clear_r, _fore_r in LANDMARK_SPECS:
                lm_r = math.hypot(lx_tile - lm_x, ly_tile - lm_y)
                if lm_r <= pad_r:
                    elev = target_elev
                elif lm_r <= pad_r + 22.0:
                    w_lm = _smoothstep((pad_r + 22.0 - lm_r) / 22.0)
                    elev = elev * (1.0 - w_lm) + target_elev * w_lm

            # Beach cove sloping smoothly down to L=0..1 on +Y coast
            coast_dist = r_max - r
            is_front = math.sin(ang) > 0.36
            if is_front and coast_dist < 13.5:
                t_shore = _smoothstep(coast_dist / 13.5)
                beach_target = 0.25 if coast_dist < 5.2 else 1.1
                elev = beach_target * (1.0 - t_shore) + elev * t_shore
                if coast_dist < 9.5 and elev < 2.2:
                    beach_tiles.add((ix, iy))

            # Waterfall plunge pool basin in upper-back center (ix in [-4, 4], iy in [-44, -36])
            if -4 <= ix <= 4 and -44 <= iy <= -36:
                pool_tiles.add((ix, iy))
                elev = min(elev, 3.0)

            levels[(ix, iy)] = max(0, min(8, int(round(elev))))

    # Prune disconnected perimeter specks
    if levels:
        start = (0, 0) if (0, 0) in levels else next(iter(levels))
        visited = {start}
        q = deque([start])
        while q:
            cx, cy = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (cx + dx, cy + dy)
                if nb in levels and nb not in visited:
                    visited.add(nb)
                    q.append(nb)
        for k in list(levels.keys()):
            if k not in visited:
                del levels[k]
                beach_tiles.discard(k)
                pool_tiles.discard(k)

    # 3 passes of majority smoothing (eliminates isolated 1-tile noise while keeping beach floor intact)
    for _ in range(3):
        nxt = dict(levels)
        for (ix, iy), cur in levels.items():
            if (ix, iy) in pool_tiles:
                continue
            nbs = [levels[(ix + dx, iy + dy)] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (ix + dx, iy + dy) in levels]
            if not nbs:
                continue
            diff = [n for n in nbs if n != cur]
            if len(diff) >= 3:
                best = max(set(diff), key=diff.count)
                if diff.count(best) >= 3 or len(nbs) <= 3:
                    nxt[(ix, iy)] = best
        levels = nxt

    # Iterative single-step gradient clamp: |L(a) - L(b)| <= 1 everywhere (strict 2.0-stud steps!)
    changed = True
    while changed:
        changed = False
        for (ix, iy), cur in list(levels.items()):
            min_nb = cur
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (ix + dx, iy + dy)
                if nb in levels and levels[nb] < min_nb:
                    min_nb = levels[nb]
            if cur > min_nb + 1:
                levels[(ix, iy)] = min_nb + 1
                changed = True

    heights = {k: 1 + lvl for k, lvl in levels.items()}
    return heights, beach_tiles, pool_tiles


def _build_terrain_chunks(
    col: bpy.types.Collection,
    heights: dict[tuple[int, int], int],
    beach_tiles: set[tuple[int, int]],
    pool_tiles: set[tuple[int, int]],
    gravel_field: build_paths_v2.GravelPathField | None,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
) -> tuple[dict[str, int], int]:
    tris_by_chunk: dict[str, int] = {}
    subdiv_tile_count = 0

    for cy_i, (y0, y1) in enumerate(TERRAIN_Y_SLICES):
        for cx_i, (x0, x1) in enumerate(TERRAIN_X_SLICES):
            name = f"SM_MapV2_Terrain_{cx_i}_{cy_i}"
            cvox: dict[tuple[int, int, int], str] = {}
            subdiv_cells: set[tuple[int, int, int]] = set()
            beach_micro_base: dict[tuple[int, int], tuple[bool, str]] = {}
            for ix in range(x0, x1 + 1):
                for iy in range(y0, y1 + 1):
                    h_top = heights.get((ix, iy))
                    if h_top is None:
                        continue
                    lvl = h_top - 1
                    is_beach = (ix, iy) in beach_tiles or (lvl <= 1 and iy > 18)
                    is_pool = (ix, iy) in pool_tiles
                    for iz in range(0, h_top + 1):
                        if iz == h_top:
                            if is_pool:
                                mkey = "stone_dark"
                            elif is_beach:
                                s_n = _fbm(ix * 0.14, iy * 0.14, 2, seed=411)
                                mkey = "sand_light" if s_n > 0.56 else "sand_main"
                            else:
                                g_n = _fbm(ix * 0.085 + 3.0, iy * 0.085 - 2.0, 2, seed=601)
                                if (lvl >= 5 and g_n > 0.48) or g_n > 0.72:
                                    mkey = "grass_sun"
                                elif (lvl <= 2 and g_n < 0.44) or g_n < 0.25:
                                    mkey = "grass_dark"
                                else:
                                    mkey = "grass_main"
                            beach_micro_base[(ix, iy)] = (is_beach, mkey)
                            if gravel_field is not None and not is_pool and gravel_field.is_subdiv_tile(ix, iy):
                                subdiv_cells.add((ix, iy, h_top))
                                subdiv_tile_count += 1
                        elif iz == 0:
                            mkey = "stone_dark" if _hash2(ix, iy, 71) < 0.35 else "stone_main"
                        elif is_beach and iz == h_top - 1:
                            mkey = "sand_main"
                        else:
                            mkey = "dirt_dark" if _hash2(ix, iy, iz * 17 + 19) < 0.28 else "dirt_main"
                        cvox[(ix, iy, iz)] = mkey

            if not cvox:
                continue
            cvox = _repair_chunk_voxels(cvox, x0, x1, y0, y1, fill_mat="dirt_dark")
            if gravel_field is not None:
                obj = _emit_terrain_voxel_mesh(
                    col,
                    name,
                    cvox,
                    mats,
                    mat_idx,
                    TERRAIN_XY,
                    TERRAIN_STEP_Z,
                    subdiv_cells,
                    beach_micro_base,
                    gravel_field,
                )
            else:
                obj = _emit_voxel_mesh(col, name, cvox, mats, mat_idx, TERRAIN_XY, TERRAIN_STEP_Z)
            tris_by_chunk[name] = len(obj.data.polygons) * 2

    return tris_by_chunk, subdiv_tile_count


# ---------------------------------------------------------------------------
# Part B — Randomized Non-Repeating Horseshoe Barrier Mountains (12 Chunks)
# ---------------------------------------------------------------------------

def _mtn_chunk_id(ix: int, iy: int) -> int:
    for idx, (_name, x0, x1, y0, y1) in enumerate(MTN_CHUNK_SPECS):
        if x0 <= ix <= x1 and y0 <= iy <= y1:
            return idx
    return -1


def _rotated_rounded_box_sdf(
    ix: int,
    iy: int,
    cx: float,
    cy: float,
    hx: float,
    hy: float,
    rot: float,
    corner_r: float,
    warp_amp: float,
    seed: int,
) -> float:
    wx = (_fbm(ix * 0.09 + seed * 0.07, iy * 0.09 - 1.9, 2, seed=seed) - 0.5) * 2.0 * warp_amp
    wy = (_fbm(ix * 0.09 - 2.3, iy * 0.09 + seed * 0.11, 2, seed=seed + 19) - 0.5) * 2.0 * warp_amp
    dx = (ix + wx) - cx
    dy = (iy + wy) - cy
    ca, sa = math.cos(-rot), math.sin(-rot)
    lx = ca * dx - sa * dy
    ly = sa * dx + ca * dy
    px = abs(lx) - max(0.5, hx - corner_r)
    py = abs(ly) - max(0.5, hy - corner_r)
    qx = max(px, 0.0)
    qy = max(py, 0.0)
    return math.sqrt(qx * qx + qy * qy) + min(max(px, py), 0.0) - corner_r


def _generate_randomized_horseshoe_mountains() -> dict[tuple[int, int], int]:
    """Generate ~42 randomized overlapping curved barrier lobes wrapping West/Back/East."""
    rng = random.Random(7731)
    # List of (cx, cy, hx, hy, rot, corner_r, warp_amp, h_top, seed)
    lobes: list[tuple[float, float, float, float, float, float, float, int, int]] = []

    # Horseshoe angles from 146 deg (West beach end) through 270 deg (Back) to 34 deg (East beach end)
    # In standard atan2 radians: 146 deg .. 394 deg (i.e. +34 deg)
    n_primary = 24
    for i in range(n_primary):
        t = i / (n_primary - 1)
        deg = 146.0 + t * (394.0 - 146.0) + rng.uniform(-3.8, 3.8)
        ang = math.radians(deg)
        # Higher along back arc (around 270 deg), tapering gracefully toward beachfront tips
        back_factor = 0.5 * (1.0 - math.sin(ang))  # 0 at +Y, 1 at -Y (270 deg)
        # Keep slightly inward near 270 deg so outer radius stays within [-112..112]
        r_mid = rng.uniform(86.0, 95.0)
        cx = r_mid * math.cos(ang)
        cy = r_mid * math.sin(ang)
        hx = rng.uniform(11.0, 17.5)
        hy = rng.uniform(13.5, 19.5)
        rot = ang + rng.uniform(-0.32, 0.32)
        cr = rng.uniform(3.2, 5.5)
        wa = rng.uniform(1.8, 2.8)
        # Varied randomized barrier heights: 10..15 voxels (40..60 studs) at ends, 19..28 voxels (76..112 studs) at back
        h_base = 10.0 + 14.5 * (back_factor ** 0.85) + rng.uniform(-3.0, 4.0)
        h_top = max(9, min(28, int(round(h_base))))
        lobes.append((cx, cy, hx, hy, rot, cr, wa, h_top, 1000 + i * 37))

    # Inner staggered mid-step & low-foothill terrace lobes projecting inward toward the meadow
    n_inner = 20
    for i in range(n_inner):
        t = i / (n_inner - 1)
        deg = 152.0 + t * (388.0 - 152.0) + rng.uniform(-5.5, 5.5)
        ang = math.radians(deg)
        back_factor = 0.5 * (1.0 - math.sin(ang))
        r_mid = rng.uniform(73.0, 82.0)
        cx = r_mid * math.cos(ang)
        cy = r_mid * math.sin(ang)
        hx = rng.uniform(9.5, 14.5)
        hy = rng.uniform(11.0, 16.5)
        rot = ang + rng.uniform(-0.45, 0.45)
        cr = rng.uniform(3.0, 5.0)
        wa = rng.uniform(1.6, 2.6)
        h_base = 6.5 + 8.5 * (back_factor ** 0.8) + rng.uniform(-2.2, 2.8)
        h_top = max(5, min(17, int(round(h_base))))
        lobes.append((cx, cy, hx, hy, rot, cr, wa, h_top, 3000 + i * 53))

    heights: dict[tuple[int, int], int] = {}
    for ix in range(M_MIN, M_MAX + 1):
        for iy in range(M_MIN, 77):
            # Keep South-Wing vs West/East wings clean inside allowed [-112..112] bounds
            h = 0
            for cx, cy, hx, hy, rot, cr, wa, h_top, sd in lobes:
                if abs(ix - cx) > hx + wa + 6.0 or abs(iy - cy) > hy + wa + 6.0:
                    continue
                if _rotated_rounded_box_sdf(ix, iy, cx, cy, hx, hy, rot, cr, wa, sd) <= 0.0:
                    if h_top > h:
                        h = h_top
            if h <= 0:
                continue

            # Carve back-center cascading waterfall gorge around ix in [-5, 5], iy <= -64
            if iy <= -62:
                gorge_dx = abs(ix - 0.5)
                if gorge_dx <= 3.5:
                    step_t = _smoothstep((iy + 96.0) / 34.0)
                    gorge_h = int(round(19.0 - 14.0 * step_t))
                    h = min(h, max(4, gorge_h))
                elif gorge_dx <= 6.5 and iy <= -68:
                    h = min(h, 21)

            heights[(ix, iy)] = h

    # Fecha o recorte do canto SE (chunk E1): espelha o canto SW (W1) para a borda ficar arredondada
    for (ix, iy), h in list(heights.items()):
        if ix <= -56 and iy <= -56 and 56 <= -ix <= 112:
            if h > heights.get((-ix, iy), 0):
                heights[(-ix, iy)] = h

    return heights


def _build_mountain_chunks(
    col: bpy.types.Collection,
    heights: dict[tuple[int, int], int],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
) -> dict[str, int]:
    # Populate solid voxels + overhanging grass rims per X/Y chunk
    vox_by_chunk: dict[int, dict[tuple[int, int, int], str]] = {i: {} for i in range(len(MTN_CHUNK_SPECS))}
    lip_cells_by_chunk: dict[int, set[tuple[int, int, int]]] = {i: set() for i in range(len(MTN_CHUNK_SPECS))}
    fringe_cells_by_chunk: dict[int, set[tuple[int, int, int]]] = {i: set() for i in range(len(MTN_CHUNK_SPECS))}

    for (ix, iy), h_top in heights.items():
        cid = _mtn_chunk_id(ix, iy)
        if cid < 0:
            continue
        for iz in range(0, h_top + 1):
            vox_by_chunk[cid][(ix, iy, iz)] = "solid"

    # Inward-facing grass overhang lips (bounded strictly within each chunk!)
    for (ix, iy), h_top in list(heights.items()):
        cid = _mtn_chunk_id(ix, iy)
        if cid < 0 or h_top < 5:
            continue
        _cname, x0, x1, y0, y1 = MTN_CHUNK_SPECS[cid]
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = ix + dx, iy + dy
            if not (x0 <= nx <= x1 and y0 <= ny <= y1):
                continue
            nh = heights.get((nx, ny), 0)
            if h_top - nh >= 2 and (nx, ny, h_top) not in vox_by_chunk[cid]:
                if _fbm(nx * 0.24 + 1.0, ny * 0.24 - 1.0, 2, seed=911) > 0.28:
                    vox_by_chunk[cid][(nx, ny, h_top)] = "grass_lip"
                    lip_cells_by_chunk[cid].add((nx, ny, h_top))
                    if h_top - nh >= 4 and _hash2(nx, ny, 947) < 0.28 and (nx, ny, h_top - 1) not in vox_by_chunk[cid]:
                        vox_by_chunk[cid][(nx, ny, h_top - 1)] = "grass_fringe"
                        fringe_cells_by_chunk[cid].add((nx, ny, h_top - 1))

    # Shade all chunk voxels cleanly in 3-layer palette
    tris_by_chunk: dict[str, int] = {}
    for cid, (name, x0, x1, y0, y1) in enumerate(MTN_CHUNK_SPECS):
        raw_vox = vox_by_chunk[cid]
        if not raw_vox:
            continue
        shaded: dict[tuple[int, int, int], str] = {}
        lips = lip_cells_by_chunk[cid]
        fringes = fringe_cells_by_chunk[cid]

        for ix, iy, iz in raw_vox:
            cell = (ix, iy, iz)
            if cell in fringes:
                shaded[cell] = "grass_dark"
                continue
            if cell in lips:
                ng = _hash2(ix, iy, 607)
                shaded[cell] = "grass_main" if ng < 0.72 else ("grass_sun" if ng < 0.86 else "grass_dark")
                continue

            h_top = heights[(ix, iy)]
            in_gorge = abs(ix - 0.5) <= 6.0 and iy <= -64

            if iz == h_top:
                if in_gorge and abs(ix - 0.5) <= 3.5:
                    shaded[cell] = "stone_dark"
                else:
                    gn = _fbm(ix * 0.14, iy * 0.14, 2, seed=601)
                    shaded[cell] = "grass_sun" if (iz >= 18 and gn > 0.60) else ("grass_dark" if gn < 0.32 else "grass_main")
                continue

            stone_top = int(round(1.6 + 1.4 * _fbm(ix * 0.12, iy * 0.12, 2, seed=409)))
            if iz <= stone_top or in_gorge:
                sn = _hash2(ix, iy, iz * 13 + 71)
                if iz == 0 or sn < 0.25:
                    shaded[cell] = "stone_dark"
                elif sn > 0.84:
                    shaded[cell] = "stone_light"
                else:
                    shaded[cell] = "stone_main"
                continue

            dn = _hash2(ix, iy, iz * 17 + 29)
            if iz == h_top - 1 and _hash2(ix, iy, 311) < 0.55:
                shaded[cell] = "dirt_dark"
            elif dn < 0.17:
                shaded[cell] = "dirt_dark"
            elif dn > 0.84:
                shaded[cell] = "dirt_light"
            else:
                shaded[cell] = "dirt_main"

        shaded = _repair_chunk_voxels(shaded, x0, x1, y0, y1, fill_mat="dirt_dark")
        obj = _emit_voxel_mesh(col, name, shaded, mats, mat_idx, MTN_XY, MTN_Z)
        tris_by_chunk[name] = len(obj.data.polygons) * 2

    return tris_by_chunk


# ---------------------------------------------------------------------------
# Part C — Ocean Bay, Wooden Beach Pier, Cascading Waterfall & R6 Dummy
# ---------------------------------------------------------------------------

def _build_ocean_and_pier(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
) -> None:
    # Crescent ocean bay on +Y side (Z = [-4.0, 2.6] studs — sits cleanly above L=0 (2.0) and below L=1 (4.0))
    bm_ocean = bmesh.new()
    stud_pro_kit._add_box(bm_ocean, -440.0, 440.0, 140.0, 320.0, -4.0, 2.6, mat_idx["water_shallow"])
    stud_pro_kit._add_box(bm_ocean, -440.0, 440.0, 320.0, 500.0, -4.0, 2.6, mat_idx["water_deep"])
    stud_pro_kit.finalize_bmesh_object(col, "SM_MapV2_Ocean", bm_ocean, mats, location=MAP_ORIGIN)

    # Classic Studs wooden pier extending out over the eastern-center bay
    bm_pier = bmesh.new()
    px0, px1 = 92.0, 108.0
    for y_start in range(236, 316, 4):
        stud_pro_kit._add_box(bm_pier, px0, px1, float(y_start), float(y_start + 3.8), 4.6, 5.8, mat_idx["wood_pier"])
    for py in (244.0, 268.0, 292.0, 314.0):
        stud_pro_kit._add_box(bm_pier, px0 + 0.6, px0 + 3.4, py, py + 2.8, -4.0, 7.0, mat_idx["wood_post"])
        stud_pro_kit._add_box(bm_pier, px1 - 3.4, px1 - 0.6, py, py + 2.8, -4.0, 7.0, mat_idx["wood_post"])
    stud_pro_kit._add_box(bm_pier, px0 - 2.0, px1 + 2.0, 314.0, 324.0, 4.6, 5.8, mat_idx["wood_pier"])
    stud_pro_kit.finalize_bmesh_object(col, "SM_MapV2_BeachPier", bm_pier, mats, location=MAP_ORIGIN)


def _build_waterfall(
    col: bpy.types.Collection,
    heights_t: dict[tuple[int, int], int],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
) -> None:
    """Build upgraded stepped cascading waterfall, shore boulders, and 60-frame flow FX."""
    del heights_t, mats, mat_idx
    animate_waterfall_v2.build_and_animate_waterfall(col, MAP_ORIGIN)


def _build_r6_scale_dummy(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    bm = bmesh.new()
    stud_pro_kit._add_box(bm, -0.98, -0.02, -0.48, 0.48, 0.0, 2.08, idx["r6_legs"])
    stud_pro_kit._add_box(bm, 0.02, 0.98, -0.49, 0.49, 0.02, 2.10, idx["r6_legs"])
    stud_pro_kit._add_box(bm, -1.0, 1.0, -0.52, 0.52, 1.98, 4.02, idx["r6_torso"])
    stud_pro_kit._add_box(bm, -1.96, -0.92, -0.47, 0.47, 2.02, 3.96, idx["r6_skin"])
    stud_pro_kit._add_box(bm, 0.92, 1.96, -0.46, 0.46, 2.04, 3.94, idx["r6_skin"])
    stud_pro_kit._add_box(bm, -0.55, 0.55, -0.55, 0.55, 3.95, 5.00, idx["r6_skin"])
    return stud_pro_kit.finalize_bmesh_object(col, "SM_MapV2_R6Ref", bm, mats, location=location)


# ---------------------------------------------------------------------------
# Part D — Randomized Forest Using All 5 Approved Oak Tree Variations
# ---------------------------------------------------------------------------

def _place_randomized_oak_forest(
    col: bpy.types.Collection,
    heights_t: dict[tuple[int, int], int],
    beach_tiles: set[tuple[int, int]],
    pool_tiles: set[tuple[int, int]],
    path_samples: list[tuple[float, float]],
    heights_m: dict[tuple[int, int], int],
) -> dict[str, int]:
    """Randomly scatter all 5 Oak Tree variations on mountain barrier terraces & outer rolling hills."""
    src_meshes: dict[str, bpy.types.Mesh] = {}
    for sname in OAK_TREE_SOURCES:
        ob = bpy.data.objects.get(sname)
        if ob is None or ob.type != "MESH":
            raise RuntimeError(f"Missing required source tree mesh '{sname}'")
        src_meshes[sname] = ob.data

    rng = random.Random(2026)
    placed_xy: list[tuple[float, float]] = []
    counts = {s: 0 for s in OAK_TREE_SOURCES}
    idx_counter = 0

    def too_close(wx: float, wy: float, min_dist: float) -> bool:
        d2 = min_dist * min_dist
        return any((wx - px) ** 2 + (wy - py) ** 2 < d2 for px, py in placed_xy)

    # 1. Mountain Barrier Plateau Candidates (verify all cells in 2-voxel radius >= h_top - 1)
    mtn_candidates: list[tuple[int, int, int, int]] = []
    for (ix, iy), h_top in heights_m.items():
        if h_top < 6 or (abs(ix - 0.5) <= 9.0 and iy <= -60):
            continue
        foot = [heights_m.get((ix + dx, iy + dy), 0) for dx in range(-2, 3) for dy in range(-2, 3)]
        if min(foot) >= h_top - 1:
            cid = _mtn_chunk_id(ix, iy)
            if cid >= 0:
                mtn_candidates.append((cid, ix, iy, min(foot)))

    rng.shuffle(mtn_candidates)
    # Sort subtly by chunk coverage first so every wing gets organic forest distribution
    mtn_candidates.sort(key=lambda c: rng.random())
    tree_seq = list(OAK_TREE_SOURCES)

    for cid, ix, iy, base_h in mtn_candidates:
        if sum(counts.values()) >= 30:
            break
        wx = MAP_ORIGIN[0] + (ix + 0.5) * MTN_XY
        wy = MAP_ORIGIN[1] + (iy + 0.5) * MTN_XY
        if too_close(wx, wy, 44.0):
            continue
        wz = (base_h + 1) * MTN_Z - 0.5
        sname = tree_seq[idx_counter % len(tree_seq)] if idx_counter < 15 else rng.choice(tree_seq)
        idx_counter += 1
        inst = bpy.data.objects.new(f"SM_MapV2_MtnTree_{idx_counter:02d}", src_meshes[sname])
        col.objects.link(inst)
        inst.location = (wx, wy, wz)
        inst.rotation_euler = (0.0, 0.0, math.radians(rng.choice((0.0, 90.0, 180.0, 270.0))))
        inst.scale = (1.0, 1.0, 1.0)
        placed_xy.append((wx, wy))
        counts[sname] += 1

    # 2. Outer Rolling Meadow Hill Trees (clear of central hub r < 145 studs, clear of beach/pool/mountain wall)
    mtn_world_footprint = {
        (round(MAP_ORIGIN[0] + (ix + 0.5) * MTN_XY, -1), round(MAP_ORIGIN[1] + (iy + 0.5) * MTN_XY, -1))
        for ix, iy in heights_m
    }
    meadow_candidates: list[tuple[int, int, int]] = []
    for (ix, iy), h_top in heights_t.items():
        if (ix, iy) in beach_tiles or (ix, iy) in pool_tiles or iy > 28 or h_top <= 2:
            continue
        lx, ly = (ix + 0.5) * TERRAIN_XY, (iy + 0.5) * TERRAIN_XY
        r_world = math.sqrt(lx * lx + ly * ly)
        if r_world < 145.0 or r_world > 268.0:
            continue
        if math.hypot(lx - SPAWN_LOCAL_XY[0], ly - SPAWN_LOCAL_XY[1]) < 66.0:
            continue  # Keep Spawn Sanctuary & staircases clear while nearby trees frame it
        if abs(lx) < 34.0 and ly < -140.0:
            continue  # Keep waterfall vista corridor clear
        if any(math.hypot(lx - lm_x, ly - lm_y) < clear_r for _dname, _sname, lm_x, lm_y, _rot, _telev, _pr, clear_r, _fr in LANDMARK_SPECS):
            continue  # Keep shop & wishing well footprints clear of trees
        if any((lx - px) ** 2 + (ly - py) ** 2 < 169.0 for px, py in path_samples):
            continue  # Keep at least 13 studs clearance from organic gravel trails
        foot = [heights_t.get((ix + dx, iy + dy), 0) for dx in range(-1, 2) for dy in range(-1, 2)]
        if min(foot) >= h_top - 1:
            wx = MAP_ORIGIN[0] + lx
            wy = MAP_ORIGIN[1] + ly
            if (round(wx, -1), round(wy, -1)) not in mtn_world_footprint:
                meadow_candidates.append((ix, iy, min(foot)))

    rng.shuffle(meadow_candidates)
    meadow_placed = 0
    for ix, iy, base_h in meadow_candidates:
        if meadow_placed >= 14:
            break
        wx = MAP_ORIGIN[0] + (ix + 0.5) * TERRAIN_XY
        wy = MAP_ORIGIN[1] + (iy + 0.5) * TERRAIN_XY
        if too_close(wx, wy, 56.0):
            continue
        wz = (base_h + 1) * TERRAIN_STEP_Z - 0.3
        idx_counter += 1
        meadow_placed += 1
        sname = rng.choice(tree_seq)
        inst = bpy.data.objects.new(f"SM_MapV2_MeadowTree_{meadow_placed:02d}", src_meshes[sname])
        col.objects.link(inst)
        inst.location = (wx, wy, wz)
        inst.rotation_euler = (0.0, 0.0, math.radians(rng.choice((0.0, 90.0, 180.0, 270.0))))
        inst.scale = (1.0, 1.0, 1.0)
        placed_xy.append((wx, wy))
        counts[sname] += 1

    return counts


def _place_relocated_shops_and_well(
    col: bpy.types.Collection,
    heights_t: dict[tuple[int, int], int],
) -> list[dict[str, object]]:
    """Clone the old-map Potion Shop, Market Stall, and Wishing Well onto leveled gravel clearings."""
    placed: list[dict[str, object]] = []
    for dest_name, src_name, lx, ly, rot_deg, _telev, _pr, _cr, _fr in LANDMARK_SPECS:
        src = bpy.data.objects.get(src_name)
        if src is None or src.type != "MESH" or src.data is None:
            raise RuntimeError(f"Required source landmark '{src_name}' missing in scene")

        ix = int(round(lx / TERRAIN_XY - 0.5))
        iy = int(round(ly / TERRAIN_XY - 0.5))
        foot = [heights_t.get((ix + dx, iy + dy), 5) for dx in range(-1, 2) for dy in range(-1, 2)]
        base_h = min(foot)
        world_x = MAP_ORIGIN[0] + lx
        world_y = MAP_ORIGIN[1] + ly
        world_z = (base_h + 1) * TERRAIN_STEP_Z - 0.05

        mesh_copy = src.data.copy()
        mesh_copy.name = dest_name
        inst = bpy.data.objects.new(dest_name, mesh_copy)
        col.objects.link(inst)
        inst.location = (world_x, world_y, world_z)
        inst.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
        inst.scale = (1.0, 1.0, 1.0)

        placed.append({
            "name": dest_name,
            "source": src_name,
            "location": [round(world_x, 2), round(world_y, 2), round(world_z, 2)],
            "rot_deg": rot_deg,
            "tris": len(mesh_copy.polygons) * 2,
        })
    return placed


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build_map_v2_rounded() -> dict[str, object]:
    """Build isolated rounded Studs map V2 west of the existing old map."""
    col = exp._reset_collection(COL_MAP_V2)
    mats, mat_idx = _create_map_materials()
    r6_mats, r6_idx = _create_r6_materials()

    heights_t, beach_tiles, pool_tiles = _generate_rounded_terrain()
    gravel_field = build_paths_v2.build_gravel_field() if ENABLE_GRAVEL_PATHS else None
    terrain_tris, subdiv_tiles = _build_terrain_chunks(
        col, heights_t, beach_tiles, pool_tiles, gravel_field, mats, mat_idx
    )

    heights_m = _generate_randomized_horseshoe_mountains()
    mtn_tris = _build_mountain_chunks(col, heights_m, mats, mat_idx)

    _build_ocean_and_pier(col, mats, mat_idx)
    _build_waterfall(col, heights_t, mats, mat_idx)

    spawn_ix = int(round(SPAWN_LOCAL_XY[0] / TERRAIN_XY))
    spawn_iy = int(round(SPAWN_LOCAL_XY[1] / TERRAIN_XY))
    spawn_z = (heights_t.get((spawn_ix, spawn_iy), 4) + 1) * TERRAIN_STEP_Z
    spawn_origin = (
        MAP_ORIGIN[0] + SPAWN_LOCAL_XY[0],
        MAP_ORIGIN[1] + SPAWN_LOCAL_XY[1],
        spawn_z,
    )
    spawn_tris = build_spawn_v2.build_spawn_sanctuary(col, spawn_origin)

    r6_loc = (spawn_origin[0], spawn_origin[1], spawn_origin[2] + 6.0)
    _build_r6_scale_dummy(col, r6_mats, r6_idx, location=r6_loc)

    placed_landmarks = _place_relocated_shops_and_well(col, heights_t)
    path_samples = gravel_field.get_path_clearance_samples() if gravel_field is not None else []
    tree_counts = _place_randomized_oak_forest(col, heights_t, beach_tiles, pool_tiles, path_samples, heights_m)
    animate_oak_trees.animate_all_oak_trees()

    max_unique_tris = max(
        [len(o.data.polygons) * 2 for o in col.objects if o.type == "MESH" and not o.name.startswith("SM_MapV2_MtnTree_") and not o.name.startswith("SM_MapV2_MeadowTree_")],
        default=0,
    )
    return {
        "objects": len(col.objects),
        "terrain_chunks": len(terrain_tris),
        "mountain_chunks": len(mtn_tris),
        "spawn_tris": spawn_tris,
        "gravel_subdiv_tiles": subdiv_tiles,
        "max_chunk_tris": max_unique_tris,
        "terrain_tris": terrain_tris,
        "mtn_tris": mtn_tris,
        "placed_landmarks": placed_landmarks,
        "tree_counts": tree_counts,
        "total_trees": sum(tree_counts.values()),
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Build rounded Studs island map V2")
    p.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    summary = build_map_v2_rounded()
    print(f"BUILD_MAP_V2_SUMMARY={json.dumps(summary)}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
