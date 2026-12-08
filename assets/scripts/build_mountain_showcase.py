"""Build an isolated staggered barrier-cliff mountain in 1:1 beveled-square-Stud style.

Creates `COL_Showcase_Mountain` in mapa_arthur_studs.blend (X=[1180, 1390], Y=[40, 210])
next to the 5 Oak Trees showcase:
  - Staggered overlapping barrier-cliff plateaus with curved non-straight walls
  - Clean 3-layer palette: green grass top + overhanging lip, warm brown dirt middle,
    and a small grey stone bedrock skirt at the bottom
  - 2.0-stud voxel blocks (exact 2x2 beveled square studs via NG_StudBump1x1)

Chunks (X-partitioned watertight closed meshes, < 19,500 tris each):
  - SM_Mountain_Showcase_West       (ix <= -23)
  - SM_Mountain_Showcase_CenterWest (-22 <= ix <= -1)
  - SM_Mountain_Showcase_CenterEast (0 <= ix <= 22)
  - SM_Mountain_Showcase_East       (ix >= 23)
Plus open studio plinth `SM_Showcase_MountainPlinth` and R6 dummy `SM_Showcase_MountainR6Ref`.

Usage (headless):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ^
    assets/blend/map/mapa_arthur_studs.blend --python-exit-code 1 ^
    -P assets/scripts/build_mountain_showcase.py -- --save assets/blend/map/mapa_arthur_studs.blend
"""

from __future__ import annotations

import argparse
from collections import deque
import math
import os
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

import expand_mapa_arthur_studs as exp
import stud_pro_kit

COL_MOUNTAIN_SHOWCASE = "COL_Showcase_Mountain"
VOXEL_SIZE = 2.0
MOUNTAIN_ORIGIN = (1284.0, 134.0, 0.0)

CHUNK_SPECS = (
    ("SM_Mountain_Showcase_West", -45, -23),
    ("SM_Mountain_Showcase_CenterWest", -22, -1),
    ("SM_Mountain_Showcase_CenterEast", 0, 22),
    ("SM_Mountain_Showcase_East", 23, 45),
)


def _chunk_id(ix: int) -> int:
    for idx, (_name, x_lo, x_hi) in enumerate(CHUNK_SPECS):
        if x_lo <= ix <= x_hi:
            return idx
    return -1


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
# Clean 3-Layer Studs Palette (Grass Top, Brown Dirt Middle, Stone Base)
# ---------------------------------------------------------------------------

def _create_mountain_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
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
    ]
    mats: list[bpy.types.Material] = []
    idx: dict[str, int] = {}
    for i, (key, mname, hex_col, rough) in enumerate(specs):
        mats.append(stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=stud_ng))
        idx[key] = i
    return mats, idx


def _create_studio_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = [
        ("plinth_light", "M_MtnShowcase_PlinthLight", "D8DCE2", 0.48),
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
# Staggered Non-Straight Barrier Massif Heightfield
# ---------------------------------------------------------------------------

def _barrier_tier(
    ix: int,
    iy: int,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    h_top: int,
    corner_r: float,
    warp_amp: float,
    seed: int,
) -> int:
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    hx = max(0.5, 0.5 * (x1 - x0) - corner_r)
    hy = max(0.5, 0.5 * (y1 - y0) - corner_r)

    wx = (_fbm(ix * 0.11 + seed * 0.1, iy * 0.11 - 2.3, 2, seed=seed) - 0.5) * 2.0 * warp_amp
    wy = (_fbm(ix * 0.11 - 3.7, iy * 0.11 + seed * 0.2, 2, seed=seed + 17) - 0.5) * 2.0 * warp_amp
    px = abs((ix + wx) - cx) - hx
    py = abs((iy + wy) - cy) - hy
    qx = max(px, 0.0)
    qy = max(py, 0.0)
    sdf = math.sqrt(qx * qx + qy * qy) + min(max(px, py), 0.0) - corner_r
    if sdf > 0.0:
        return 0
    return h_top


def _generate_mountain_heightfield() -> dict[tuple[int, int], int]:
    """Build deterministic staggered barrier-cliff plateau massif (flat walkable tops)."""
    tiers = (
        # (x0, x1, y0, y1, h_top, corner_r, warp_amp, seed)
        (6.0, 38.0, 2.0, 19.0, 34, 5.0, 2.6, 101),      # Back-right rear upper barrier (68 studs)
        (-1.0, 42.0, -13.0, 17.0, 28, 5.0, 2.8, 203),   # Main right barrier mesa (56 studs)
        (-42.0, 4.0, -10.0, 16.0, 22, 5.0, 2.6, 307),   # Main left barrier mesa (44 studs)
        (-22.0, -2.0, -18.0, -3.0, 18, 4.0, 2.2, 409),  # Front-center-left mid terrace (36 studs)
        (-37.0, -17.0, -17.0, -5.0, 14, 4.0, 2.2, 521), # Front-far-left lower terrace (28 studs)
        (-22.0, -8.0, -21.0, -11.0, 10, 3.5, 1.8, 631), # Front-center lowest buttress step (20 studs)
        (24.0, 42.0, -18.0, -7.0, 19, 4.0, 2.2, 743),   # Front-right mid shoulder terrace (38 studs)
    )

    heights: dict[tuple[int, int], int] = {}
    for ix in range(-44, 45):
        for iy in range(-22, 23):
            # Recessed organic front cove cut around (2, -16) bending the barrier inward
            cove_dx = (ix - 2.0) / 7.5
            cove_dy = (iy + 17.5) / 6.5
            if cove_dx * cove_dx + cove_dy * cove_dy < 0.85:
                continue

            h = 0
            for x0, x1, y0, y1, h_top, cr, wa, sd in tiers:
                th = _barrier_tier(ix, iy, x0, x1, y0, y1, h_top, cr, wa, sd)
                if th > h:
                    h = th

            if h <= 0:
                continue

            # Subtle gentle +1 voxel meadow swell in interior plateau centers only
            swell = _fbm(ix * 0.14 + 2.0, iy * 0.14 - 1.0, 2, seed=853)
            if h >= 18 and swell > 0.72:
                h += 1

            heights[(ix, iy)] = h

    # Prune any disconnected 2D specks outside main massif
    if heights:
        start = max(heights.items(), key=lambda kv: kv[1])[0]
        visited = {start}
        q = deque([start])
        while q:
            cx, cy = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (cx + dx, cy + dy)
                if nb in heights and nb not in visited:
                    visited.add(nb)
                    q.append(nb)
        for k in list(heights.keys()):
            if k not in visited:
                del heights[k]

    return heights


# ---------------------------------------------------------------------------
# Voxel Population, Grass Overhang Rim & Clean 3-Layer Shading
# ---------------------------------------------------------------------------

def _populate_and_shade(
    heights: dict[tuple[int, int], int],
) -> dict[tuple[int, int, int], str]:
    vox: dict[tuple[int, int, int], str] = {}

    # 1. Populate solid columns iz = 0..H
    for (ix, iy), h_top in heights.items():
        for iz in range(0, h_top + 1):
            vox[(ix, iy, iz)] = "solid"

    # 2. Clean 1-voxel grass overhang lip along steep cliff rims (staying inside same X-chunk)
    lip_cells: set[tuple[int, int, int]] = set()
    fringe_cells: set[tuple[int, int, int]] = set()
    for (ix, iy), h_top in list(heights.items()):
        my_chunk = _chunk_id(ix)
        if my_chunk < 0 or h_top < 6:
            continue
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            nx, ny = ix + dx, iy + dy
            if _chunk_id(nx) != my_chunk:
                continue
            nh = heights.get((nx, ny), 0)
            if h_top - nh >= 3 and (nx, ny, h_top) not in vox:
                edge_n = _fbm(nx * 0.25 + 1.0, ny * 0.25 - 1.0, 2, seed=911)
                if edge_n > 0.24:
                    vox[(nx, ny, h_top)] = "grass_lip"
                    lip_cells.add((nx, ny, h_top))
                    # Occasional 1-voxel hanging grass fringe tooth right beneath the lip
                    if h_top - nh >= 5 and _hash2(nx, ny, 947) < 0.30 and (nx, ny, h_top - 1) not in vox:
                        vox[(nx, ny, h_top - 1)] = "grass_fringe"
                        fringe_cells.add((nx, ny, h_top - 1))

    # 3. Clean 3-layer material shading: grass top, warm brown dirt middle, small grey stone base
    shaded: dict[tuple[int, int, int], str] = {}
    for ix, iy, iz in vox:
        cell = (ix, iy, iz)

        if cell in fringe_cells:
            shaded[cell] = "grass_dark"
            continue

        if cell in lip_cells:
            n_g = _hash2(ix, iy, 607)
            shaded[cell] = "grass_main" if n_g < 0.72 else ("grass_sun" if n_g < 0.86 else "grass_dark")
            continue

        h_top = heights[(ix, iy)]
        nb_heights = [heights.get((ix + dx, iy + dy), 0) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        is_cove = (sum(nb_heights) / 4.0) - h_top > 1.8

        # Top Grass Layer (simple, crisp green cap on plateau surfaces + step tops)
        if iz == h_top:
            g_n = _fbm(ix * 0.16, iy * 0.16, 2, seed=601)
            if iz >= 24 and g_n > 0.62:
                shaded[cell] = "grass_sun"
            elif g_n < 0.34 or (iz <= 14 and _hash2(ix, iy, 619) < 0.22):
                shaded[cell] = "grass_dark"
            else:
                shaded[cell] = "grass_main"
            continue

        # Bottom Stone Foundation ("um pouquinho de pedra em baixo": 2..4 voxels = 4..8 studs)
        stone_top = int(round(2.4 + 2.2 * _fbm(ix * 0.14, iy * 0.14, 2, seed=409)))
        if iz <= stone_top:
            s_n = _hash2(ix, iy, iz * 13 + 71)
            if iz == 0 or (is_cove and s_n < 0.55) or s_n < 0.24:
                shaded[cell] = "stone_dark"
            elif s_n > 0.84 and iz >= 1:
                shaded[cell] = "stone_light"
            else:
                shaded[cell] = "stone_main"
            continue

        # Middle Dirt Layer (rich cohesive warm brown earth — zero zebra stripes)
        d_n = _hash2(ix, iy, iz * 17 + 29)
        if iz == h_top - 1 and _hash2(ix, iy, 311) < 0.58:
            shaded[cell] = "dirt_dark"
        elif is_cove and d_n < 0.52:
            shaded[cell] = "dirt_dark"
        elif d_n < 0.16:
            shaded[cell] = "dirt_dark"
        elif d_n > 0.84 and iy < 0:
            shaded[cell] = "dirt_light"
        else:
            shaded[cell] = "dirt_main"

    return shaded


# ---------------------------------------------------------------------------
# Chunk Watertightness (6-Connected + Enclosed Air + Bounded 2x2 Checkerboard)
# ---------------------------------------------------------------------------

def _repair_chunk_voxels(
    chunk_vox: dict[tuple[int, int, int], str],
    x_min: int,
    x_max: int,
) -> dict[tuple[int, int, int], str]:
    """Ensure 1 closed 6-connected manifold shell with 0 non-manifold edges inside [x_min, x_max]."""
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
                        chunk_vox[cell] = "dirt_dark"
                        filled = True
        return filled

    prune_connected()
    fill_enclosed_air()

    # Eliminate 3-plane 2x2 diagonal pinches strictly within this chunk's X bounds
    for _ in range(10):
        xs = [k[0] for k in chunk_vox]
        ys = [k[1] for k in chunk_vox]
        zs = [k[2] for k in chunk_vox]
        rx0, rx1 = max(x_min, min(xs)), min(x_max, max(xs))
        ry0, ry1 = min(ys), max(ys)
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


def _build_chunk_mesh(
    col: bpy.types.Collection,
    name: str,
    chunk_vox: dict[tuple[int, int, int], str],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
) -> bpy.types.Object:
    bm = bmesh.new()
    vcache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

    def gv(vx: int, vy: int, vz: int) -> bmesh.types.BMVert:
        key = (vx, vy, vz)
        v = vcache.get(key)
        if v is None:
            v = bm.verts.new((vx * VOXEL_SIZE, vy * VOXEL_SIZE, vz * VOXEL_SIZE))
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

    for (ix, iy, iz), mkey in chunk_vox.items():
        m_i = mat_idx[mkey]
        for (dx, dy, dz), corners in face_specs:
            if (ix + dx, iy + dy, iz + dz) not in chunk_vox:
                verts = tuple(gv(ix + cx, iy + cy, iz + cz) for cx, cy, cz in corners)
                f = bm.faces.new(verts)
                f.material_index = m_i

    obj = stud_pro_kit.finalize_bmesh_object(col, name, bm, mats, location=MOUNTAIN_ORIGIN)
    tris = len(obj.data.polygons) * 2
    if tris >= 19500:
        raise RuntimeError(f"{name} reached {tris} tris (>= 19500 Roblox threshold)")
    return obj


# ---------------------------------------------------------------------------
# Studio Floor Plinth & R6 Scale Dummy (5 Studs)
# ---------------------------------------------------------------------------

def _build_mountain_plinth(col: bpy.types.Collection, mats: list[bpy.types.Material], idx: dict[str, int]) -> bpy.types.Object:
    bm = bmesh.new()
    # Open studio floor (X=[1180, 1390], Y=[40, 210], Z=[-4, 0]) - no back wall for 360 orbit
    stud_pro_kit._add_box(bm, 1180.0, 1390.0, 40.0, 210.0, -4.0, 0.0, mat_idx=idx["plinth_light"])
    return stud_pro_kit.finalize_bmesh_object(col, "SM_Showcase_MountainPlinth", bm, mats)


def _build_r6_scale_dummy(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    """Exact 5-stud R6 scale dummy (1 connected mesh, zero z-fighting)."""
    bm = bmesh.new()
    stud_pro_kit._add_box(bm, -0.98, -0.02, -0.48, 0.48, 0.0, 2.08, idx["r6_legs"])
    stud_pro_kit._add_box(bm, 0.02, 0.98, -0.49, 0.49, 0.02, 2.10, idx["r6_legs"])
    stud_pro_kit._add_box(bm, -1.0, 1.0, -0.52, 0.52, 1.98, 4.02, idx["r6_torso"])
    stud_pro_kit._add_box(bm, -1.96, -0.92, -0.47, 0.47, 2.02, 3.96, idx["r6_skin"])
    stud_pro_kit._add_box(bm, 0.92, 1.96, -0.46, 0.46, 2.04, 3.94, idx["r6_skin"])
    stud_pro_kit._add_box(bm, -0.55, 0.55, -0.55, 0.55, 3.95, 5.00, idx["r6_skin"])
    return stud_pro_kit.finalize_bmesh_object(col, "SM_Showcase_MountainR6Ref", bm, mats, location=location)


def _place_oak_trees_on_mountain(
    col: bpy.types.Collection,
    heights: dict[tuple[int, int], int],
) -> dict[str, tuple[float, float, float]]:
    """Place instances of all 5 oak tree variations solidly onto the grassy barrier plateaus."""
    # (dest_name, src_name, ix, iy, rot_deg)
    specs = (
        ("SM_Mountain_Tree_02_Umbrella", "SM_OakTree_02_Umbrella", -31, 4, 90.0),
        ("SM_Mountain_Tree_01_Asymmetric", "SM_OakTree_01_Asymmetric", -14, -10, 0.0),
        ("SM_Mountain_Tree_05_TieredAncient", "SM_OakTree_05_TieredAncient", -6, 9, 0.0),
        ("SM_Mountain_Tree_03_Spreading", "SM_OakTree_03_Spreading", 12, -5, 180.0),
        ("SM_Mountain_Tree_04_Grand", "SM_OakTree_04_Grand", 24, 10, 270.0),
    )

    placed: dict[str, tuple[float, float, float]] = {}
    for dest_name, src_name, ix, iy, rot_deg in specs:
        src_obj = bpy.data.objects.get(src_name)
        if src_obj is None or src_obj.type != "MESH":
            raise RuntimeError(f"Missing source oak mesh '{src_name}' in blend file")

        footprint_hs = [
            heights[(ix + dx, iy + dy)]
            for dx in range(-2, 3)
            for dy in range(-2, 3)
            if heights.get((ix + dx, iy + dy), 0) > 0
        ]
        if not footprint_hs:
            raise RuntimeError(f"No terrain footprint under {dest_name} at ({ix}, {iy})")

        base_h = min(footprint_hs)
        world_x = MOUNTAIN_ORIGIN[0] + (ix + 0.5) * VOXEL_SIZE
        world_y = MOUNTAIN_ORIGIN[1] + (iy + 0.5) * VOXEL_SIZE
        world_z = (base_h + 1) * VOXEL_SIZE - 0.3

        inst = bpy.data.objects.new(dest_name, src_obj.data)
        col.objects.link(inst)
        inst.location = (world_x, world_y, world_z)
        inst.rotation_euler = (0.0, 0.0, math.radians(rot_deg))
        inst.scale = (1.0, 1.0, 1.0)
        placed[dest_name] = (round(world_x, 2), round(world_y, 2), round(world_z, 2))

    return placed


def build_mountain_showcase() -> dict[str, object]:
    """Rebuild COL_Showcase_Mountain next to COL_Showcase_OakTrees without touching other collections."""
    col = exp._reset_collection(COL_MOUNTAIN_SHOWCASE)
    mtn_mats, mtn_idx = _create_mountain_materials()
    studio_mats, studio_idx = _create_studio_materials()

    _build_mountain_plinth(col, studio_mats, studio_idx)
    _build_r6_scale_dummy(col, studio_mats, studio_idx, location=(1262.0, 62.0, 0.0))

    heights = _generate_mountain_heightfield()
    all_shaded = _populate_and_shade(heights)

    tris_by_chunk: dict[str, int] = {}
    for name, x_lo, x_hi in CHUNK_SPECS:
        cvox = {k: v for k, v in all_shaded.items() if x_lo <= k[0] <= x_hi}
        cvox = _repair_chunk_voxels(cvox, x_lo, x_hi)
        obj = _build_chunk_mesh(col, name, cvox, mtn_mats, mtn_idx)
        tris_by_chunk[name] = len(obj.data.polygons) * 2

    placed_trees = _place_oak_trees_on_mountain(col, heights)

    total_tris = sum(len(o.data.polygons) * 2 for o in col.objects if o.type == "MESH")
    return {
        "objects": len(col.objects),
        "total_tris": total_tris,
        "tris_by_chunk": tris_by_chunk,
        "placed_trees": placed_trees,
        "max_height_studs": max(heights.values()) * VOXEL_SIZE,
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Build staggered barrier-cliff voxel mountain showcase")
    p.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    summary = build_mountain_showcase()
    print(f"BUILT_MOUNTAIN_SHOWCASE={summary}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
