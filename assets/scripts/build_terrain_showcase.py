"""Build an isolated rolling meadow plains terrain next to the Mountain showcase.

Creates `COL_Showcase_Terrain` in mapa_arthur_studs.blend (X=[1436, 1724], Y=[14, 254])
featuring wide, R6-walkable rolling meadow terraces (only a few clean levels, never
noisy static), 4x4-stud horizontal tiles, 2.0-stud vertical contour steps, vibrant
grass tops, warm brown earth risers, and a stone bedrock base in beveled square studs.

Chunks (2x2 XY watertight closed meshes, < 19,500 tris each):
  - SM_Terrain_Showcase_SW (ix in [-36, -1], iy in [-30, -1])
  - SM_Terrain_Showcase_SE (ix in [0, 35],   iy in [-30, -1])
  - SM_Terrain_Showcase_NW (ix in [-36, -1], iy in [0, 29])
  - SM_Terrain_Showcase_NE (ix in [0, 35],   iy in [0, 29])
Plus 5-stud R6 scale dummy `SM_Showcase_TerrainR6Ref` standing on the central plain.

Usage (headless):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ^
    assets/blend/map/mapa_arthur_studs.blend --python-exit-code 1 ^
    -P assets/scripts/build_terrain_showcase.py -- --save assets/blend/map/mapa_arthur_studs.blend
"""

from __future__ import annotations

import argparse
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

COL_TERRAIN_SHOWCASE = "COL_Showcase_Terrain"
TILE_XY = 4.0
STEP_Z = 2.0
TERRAIN_ORIGIN = (1580.0, 134.0, 0.0)

X_MIN, X_MAX = -36, 35
Y_MIN, Y_MAX = -30, 29

CHUNK_SPECS = (
    ("SM_Terrain_Showcase_SW", -36, -1, -30, -1),
    ("SM_Terrain_Showcase_SE", 0, 35, -30, -1),
    ("SM_Terrain_Showcase_NW", -36, -1, 0, 29),
    ("SM_Terrain_Showcase_NE", 0, 35, 0, 29),
)


# ---------------------------------------------------------------------------
# Deterministic 2D Value Noise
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
# Materials (Cohesive with Barrier Mountain & Oak Trees, Beveled Square Studs)
# ---------------------------------------------------------------------------

def _create_terrain_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = [
        ("grass_main", "M_Barrier_GrassMain", "56963A", 0.56),
        ("grass_sun", "M_Barrier_GrassSun", "63A643", 0.54),
        ("grass_dark", "M_Barrier_GrassDark", "498430", 0.60),
        ("dirt_main", "M_Barrier_DirtMain", "6B4426", 0.78),
        ("dirt_dark", "M_Barrier_DirtDark", "56351C", 0.82),
        ("stone_main", "M_Barrier_StoneMain", "7D828A", 0.80),
        ("stone_dark", "M_Barrier_StoneDark", "646970", 0.84),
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
# Broad Walkable Rolling Plains Heightfield (Domain-Warped Organic Contours)
# ---------------------------------------------------------------------------

def _generate_plains_levels() -> dict[tuple[int, int], int]:
    """Generate clean, wide rolling meadow plains with strictly 1-step (2-stud) transitions."""
    levels: dict[tuple[int, int], int] = {}

    for ix in range(X_MIN, X_MAX + 1):
        for iy in range(Y_MIN, Y_MAX + 1):
            wx = ix + (_fbm(ix * 0.036 + 5.2, iy * 0.036 - 3.1, 3, seed=101) - 0.5) * 24.0
            wy = iy + (_fbm(ix * 0.036 - 7.4, iy * 0.036 + 2.6, 3, seed=211) - 0.5) * 22.0

            macro_tilt = (wy + 28.0) / 56.0 * 2.1 + (-wx + 34.0) / 68.0 * 0.65
            broad_wave = (_fbm(wx * 0.028 + 1.3, wy * 0.028 - 2.1, 3, seed=307) - 0.5) * 2.6
            diag_ridge = 0.55 * math.sin((wx * 0.048 - wy * 0.036) + 0.6)
            elev = 0.45 + macro_tilt + broad_wave + diag_ridge

            levels[(ix, iy)] = max(0, min(4, int(round(elev))))

    # 3 passes of majority smoothing to eliminate isolated 1-tile bumps/pits
    for _ in range(3):
        next_levels = dict(levels)
        for ix in range(X_MIN, X_MAX + 1):
            for iy in range(Y_MIN, Y_MAX + 1):
                cur = levels[(ix, iy)]
                nbs = [
                    levels[(ix + dx, iy + dy)]
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                    if X_MIN <= ix + dx <= X_MAX and Y_MIN <= iy + dy <= Y_MAX
                ]
                diff = [n for n in nbs if n != cur]
                if len(diff) >= 3:
                    # Pick most common neighbor level
                    best = max(set(diff), key=diff.count)
                    if diff.count(best) >= 3 or len(nbs) == 3:
                        next_levels[(ix, iy)] = best
        levels = next_levels

    # Iterative single-step gradient clamping: |L(a) - L(b)| <= 1 everywhere
    changed = True
    while changed:
        changed = False
        for ix in range(X_MIN, X_MAX + 1):
            for iy in range(Y_MIN, Y_MAX + 1):
                cur = levels[(ix, iy)]
                min_nb = cur
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = ix + dx, iy + dy
                    if X_MIN <= nx <= X_MAX and Y_MIN <= ny <= Y_MAX:
                        if levels[(nx, ny)] < min_nb:
                            min_nb = levels[(nx, ny)]
                if cur > min_nb + 1:
                    levels[(ix, iy)] = min_nb + 1
                    changed = True

    return {k: 2 + lvl for k, lvl in levels.items()}


# ---------------------------------------------------------------------------
# Watertight 2x2 Chunk Mesh Builder (Grass Tops, Dirt Risers, Stone Skirt)
# ---------------------------------------------------------------------------

def _build_terrain_chunk(
    col: bpy.types.Collection,
    name: str,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    heights: dict[tuple[int, int], int],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
) -> bpy.types.Object:
    bm = bmesh.new()
    vcache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

    def gv(vx: int, vy: int, vz: int) -> bmesh.types.BMVert:
        key = (vx, vy, vz)
        v = vcache.get(key)
        if v is None:
            v = bm.verts.new((vx * TILE_XY, vy * TILE_XY, vz * STEP_Z))
            vcache[key] = v
        return v

    # Chunk solid voxel set (strictly watertight inside [x0..x1] x [y0..y1])
    solid = {(ix, iy, iz) for ix in range(x0, x1 + 1) for iy in range(y0, y1 + 1) for iz in range(0, heights[(ix, iy)] + 1)}

    face_specs = (
        ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))),
        ((-1, 0, 0), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1))),
        ((0, 1, 0), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1))),
        ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
        ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))),
        ((0, 0, -1), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))),
    )

    for ix, iy, iz in solid:
        h_top = heights[(ix, iy)]
        lvl = h_top - 2
        for (dx, dy, dz), corners in face_specs:
            if (ix + dx, iy + dy, iz + dz) in solid:
                continue

            if dz == 1:
                # Top grass face: broad organic sunlit & shaded meadow sweeps
                g_n = _fbm(ix * 0.065 + 3.0, iy * 0.065 - 2.0, 2, seed=601)
                if (lvl >= 3 and g_n > 0.48) or g_n > 0.72:
                    mkey = "grass_sun"
                elif (lvl == 0 and g_n < 0.52) or g_n < 0.26:
                    mkey = "grass_dark"
                else:
                    mkey = "grass_main"
            elif dz == -1:
                mkey = "stone_dark"
            else:
                # Vertical step riser or outer cliff wall
                if iz == 0:
                    mkey = "stone_dark" if _hash2(ix, iy, 71) < 0.35 else "stone_main"
                elif iz == h_top:
                    # 2-stud dirt step riser directly beneath grass lip
                    mkey = "dirt_dark" if _hash2(ix, iy, dx * 7 + dy * 13) < 0.32 else "dirt_main"
                else:
                    mkey = "dirt_dark" if _hash2(ix, iy, iz * 17) < 0.25 else "dirt_main"

            verts = tuple(gv(ix + cx, iy + cy, iz + cz) for cx, cy, cz in corners)
            f = bm.faces.new(verts)
            f.material_index = mat_idx[mkey]

    obj = stud_pro_kit.finalize_bmesh_object(col, name, bm, mats, location=TERRAIN_ORIGIN)
    tris = len(obj.data.polygons) * 2
    if tris >= 19500:
        raise RuntimeError(f"{name} reached {tris} tris (>= 19500 Roblox threshold)")
    return obj


def _build_r6_scale_dummy(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    """Exact 5-stud R6 scale dummy standing on the rolling plains."""
    bm = bmesh.new()
    stud_pro_kit._add_box(bm, -0.98, -0.02, -0.48, 0.48, 0.0, 2.08, idx["r6_legs"])
    stud_pro_kit._add_box(bm, 0.02, 0.98, -0.49, 0.49, 0.02, 2.10, idx["r6_legs"])
    stud_pro_kit._add_box(bm, -1.0, 1.0, -0.52, 0.52, 1.98, 4.02, idx["r6_torso"])
    stud_pro_kit._add_box(bm, -1.96, -0.92, -0.47, 0.47, 2.02, 3.96, idx["r6_skin"])
    stud_pro_kit._add_box(bm, 0.92, 1.96, -0.46, 0.46, 2.04, 3.94, idx["r6_skin"])
    stud_pro_kit._add_box(bm, -0.55, 0.55, -0.55, 0.55, 3.95, 5.00, idx["r6_skin"])
    return stud_pro_kit.finalize_bmesh_object(col, "SM_Showcase_TerrainR6Ref", bm, mats, location=location)


def build_terrain_showcase() -> dict[str, object]:
    """Rebuild COL_Showcase_Terrain beside COL_Showcase_Mountain without touching other collections."""
    col = exp._reset_collection(COL_TERRAIN_SHOWCASE)
    mats, mat_idx = _create_terrain_materials()
    r6_mats, r6_idx = _create_r6_materials()

    heights = _generate_plains_levels()

    tris_by_chunk: dict[str, int] = {}
    for name, x0, x1, y0, y1 in CHUNK_SPECS:
        obj = _build_terrain_chunk(col, name, x0, x1, y0, y1, heights, mats, mat_idx)
        tris_by_chunk[name] = len(obj.data.polygons) * 2

    # Place R6 scale dummy cleanly on the central plain at tile (0, 0)
    r6_loc = (
        TERRAIN_ORIGIN[0] + 2.0,
        TERRAIN_ORIGIN[1] + 2.0,
        (heights[(0, 0)] + 1) * STEP_Z,
    )
    _build_r6_scale_dummy(col, r6_mats, r6_idx, location=r6_loc)

    level_counts = {lvl: sum(1 for h in heights.values() if h == 2 + lvl) for lvl in range(5)}
    total_tris = sum(len(o.data.polygons) * 2 for o in col.objects if o.type == "MESH")
    return {
        "objects": len(col.objects),
        "total_tris": total_tris,
        "tris_by_chunk": tris_by_chunk,
        "level_counts": level_counts,
        "r6_loc": r6_loc,
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Build walkable rolling meadow plains showcase")
    p.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    summary = build_terrain_showcase()
    print(f"BUILT_TERRAIN_SHOWCASE={summary}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
