"""Build the Main Studs Fountain Showcase (`COL_Showcase_MainFountain`) beside existing showcases.

Creates a 3-tier notched-diamond architectural gray concrete urban plaza Studs fountain
(`NG_StudBump1x1` beveled square studs, watertight 1.0-stud voxels):
  - SM_MainFountain_Stonework  (concrete pond + tiled floor, 3 tiered basins, compact nozzle)
  - SM_MainFountain_Water      (translucent 4-tier water sheets, 4 cascades & central plume)
  - SM_MainFountain_GardenRing (concrete plaza apron, boxwood hedges, bollards & 4 iron/wood benches)
  - SM_Showcase_FountainPlinth (matching white showcase floor plinth)
  - SM_Showcase_FountainR6Ref  (5-stud R6 scale dummy)

Exposes `build_main_fountain(col, origin)` for direct reuse inside `build_map_v2_rounded.py`.

Usage (headless):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ^
    assets/blend/map/mapa_arthur_studs.blend --python-exit-code 1 ^
    -P assets/scripts/build_fountain_showcase.py -- --save assets/blend/map/mapa_arthur_studs.blend
"""

from __future__ import annotations

import argparse
from collections import deque
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
KIT_DIR = os.path.abspath(
    os.path.join(SCRIPT_DIR, "..", "..", ".agents", "skills", "stud-world-art-modeling", "scripts")
)
for p in (SCRIPT_DIR, KIT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import animate_fountain_v2
import expand_mapa_arthur_studs as exp
import stud_pro_kit

COL_FOUNTAIN_SHOWCASE = "COL_Showcase_MainFountain"
FOUNTAIN_ORIGIN = (1830.0, 134.0, 0.0)


def _hash2(ix: int, iy: int, seed: int = 0) -> float:
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return n / 4294967295.0


def _in_notched_basin(ix: int, iy: int, r_flat: int, diag_sum: int) -> bool:
    ax, ay = abs(ix), abs(iy)
    return ax <= r_flat and ay <= r_flat and (ax + ay) <= diag_sum


def _set_material_props(
    mat: bpy.types.Material,
    hex_color: str,
    roughness: float,
    alpha: float = 1.0,
    emission: float = 0.0,
) -> bpy.types.Material:
    if not mat.use_nodes or mat.node_tree is None:
        return mat
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return mat
    rl, gl, bl = stud_pro_kit._srgb_hex_to_linear(hex_color)
    if "Base Color" in bsdf.inputs:
        bsdf.inputs["Base Color"].default_value = (rl, gl, bl, 1.0)
    if "Roughness" in bsdf.inputs:
        bsdf.inputs["Roughness"].default_value = roughness
    if "Alpha" in bsdf.inputs:
        bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        if "IOR" in bsdf.inputs:
            bsdf.inputs["IOR"].default_value = 1.33
        if hasattr(mat, "blend_method"):
            mat.blend_method = "BLEND"
    elif hasattr(mat, "blend_method"):
        mat.blend_method = "OPAQUE"
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (rl, gl, bl, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def _create_fountain_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = (
        ("concrete_light", "M_Fountain_ConcreteLight", "C6CACF", 0.74, 1.0, 0.0),
        ("concrete_main", "M_Fountain_ConcreteMain", "A5AAB2", 0.78, 1.0, 0.0),
        ("concrete_mid", "M_Fountain_ConcreteMid", "888D96", 0.82, 1.0, 0.0),
        ("concrete_dark", "M_Fountain_ConcreteDark", "646972", 0.84, 1.0, 0.0),
        ("concrete_wet", "M_Fountain_ConcreteWet", "4C535D", 0.56, 1.0, 0.0),
        ("water_clear", "M_Fountain_WaterClear", "3C98C2", 0.10, 0.58, 0.0),
        ("water_foam", "M_Fountain_WaterFoam", "D8F2FA", 0.20, 0.90, 0.0),
        ("hedge_light", "M_Fountain_HedgeLight", "4C7A3D", 0.62, 1.0, 0.0),
        ("hedge_mid", "M_Fountain_HedgeMid", "3B6430", 0.66, 1.0, 0.0),
        ("hedge_dark", "M_Fountain_HedgeDark", "2A4B22", 0.70, 1.0, 0.0),
        ("wood_bench", "M_Fountain_WoodBench", "7A5336", 0.70, 1.0, 0.0),
        ("wood_dark", "M_Fountain_WoodDark", "4A311E", 0.76, 1.0, 0.0),
        ("iron_dark", "M_Fountain_IronDark", "2A2E35", 0.40, 1.0, 0.0),
        ("lantern_glow", "M_Fountain_LanternGlow", "FFE4A3", 0.20, 1.0, 1.4),
    )
    mats: list[bpy.types.Material] = []
    idx: dict[str, int] = {}
    for i, (key, mname, hex_col, rough, alpha, emit) in enumerate(specs):
        mat = stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=stud_ng)
        _set_material_props(mat, hex_col, roughness=rough, alpha=alpha, emission=emit)
        mats.append(mat)
        idx[key] = i
    return mats, idx


def _create_showcase_support_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = (
        ("plinth_light", "M_MtnShowcase_PlinthLight", "EAEDF2", 0.68),
        ("r6_skin", "M_MtnShowcase_R6Skin", "F5CD30", 0.42),
        ("r6_torso", "M_MtnShowcase_R6Torso", "0D69AC", 0.45),
        ("r6_legs", "M_MtnShowcase_R6Legs", "4B974B", 0.48),
    )
    mats: list[bpy.types.Material] = []
    idx: dict[str, int] = {}
    for i, (key, mname, hex_col, rough) in enumerate(specs):
        mats.append(stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=stud_ng))
        idx[key] = i
    return mats, idx


# ---------------------------------------------------------------------------
# Watertight 1.0-Stud Voxel Repair & Mesh Emitter
# ---------------------------------------------------------------------------

def _repair_voxel_dict(vox: dict[tuple[int, int, int], str], fill_mat: str) -> None:
    if not vox:
        return
    dirs6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))

    def prune_connected() -> None:
        remaining = set(vox.keys())
        best_comp: set[tuple[int, int, int]] = set()
        while remaining:
            start = next(iter(remaining))
            comp = {start}
            q = deque([start])
            remaining.remove(start)
            while q:
                cx, cy, cz = q.popleft()
                for dx, dy, dz in dirs6:
                    nb = (cx + dx, cy + dy, cz + dz)
                    if nb in remaining:
                        remaining.remove(nb)
                        comp.add(nb)
                        q.append(nb)
            if len(comp) > len(best_comp):
                best_comp = comp
        for k in list(vox.keys()):
            if k not in best_comp:
                del vox[k]

    def fill_enclosed_air() -> bool:
        xs = [k[0] for k in vox]
        ys = [k[1] for k in vox]
        zs = [k[2] for k in vox]
        x0, x1 = min(xs) - 1, max(xs) + 1
        y0, y1 = min(ys) - 1, max(ys) + 1
        z0, z1 = min(zs) - 1, max(zs) + 1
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
                if nb not in vox and nb not in outside:
                    outside.add(nb)
                    q.append(nb)
        filled = False
        for ix in range(x0 + 1, x1):
            for iy in range(y0 + 1, y1):
                for iz in range(z0 + 1, z1):
                    cell = (ix, iy, iz)
                    if cell not in vox and cell not in outside:
                        vox[cell] = fill_mat
                        filled = True
        return filled

    prune_connected()
    fill_enclosed_air()

    for _ in range(10):
        xs = [k[0] for k in vox]
        ys = [k[1] for k in vox]
        zs = [k[2] for k in vox]
        rx0, rx1 = min(xs), max(xs)
        ry0, ry1 = min(ys), max(ys)
        rz0, rz1 = min(zs), max(zs)
        to_add: dict[tuple[int, int, int], str] = {}

        for ix in range(rx0, rx1):
            for iy in range(ry0, ry1):
                for iz in range(rz0, rz1 + 1):
                    a = (ix, iy, iz) in vox
                    b = (ix + 1, iy + 1, iz) in vox
                    c = (ix + 1, iy, iz) in vox
                    d = (ix, iy + 1, iz) in vox
                    if a and b and not c and not d:
                        to_add[(ix + 1, iy, iz)] = vox[(ix, iy, iz)]
                    elif c and d and not a and not b:
                        to_add[(ix, iy, iz)] = vox[(ix + 1, iy, iz)]

        for ix in range(rx0, rx1):
            for iy in range(ry0, ry1 + 1):
                for iz in range(rz0, rz1):
                    a = (ix, iy, iz) in vox
                    b = (ix + 1, iy, iz + 1) in vox
                    c = (ix + 1, iy, iz) in vox
                    d = (ix, iy, iz + 1) in vox
                    if a and b and not c and not d:
                        to_add[(ix + 1, iy, iz)] = vox[(ix, iy, iz)]
                    elif c and d and not a and not b:
                        to_add[(ix, iy, iz)] = vox[(ix + 1, iy, iz)]

        for ix in range(rx0, rx1 + 1):
            for iy in range(ry0, ry1):
                for iz in range(rz0, rz1):
                    a = (ix, iy, iz) in vox
                    b = (ix, iy + 1, iz + 1) in vox
                    c = (ix, iy + 1, iz) in vox
                    d = (ix, iy, iz + 1) in vox
                    if a and b and not c and not d:
                        to_add[(ix, iy + 1, iz)] = vox[(ix, iy, iz)]
                    elif c and d and not a and not b:
                        to_add[(ix, iy, iz)] = vox[(ix, iy + 1, iz)]

        if not to_add:
            if not fill_enclosed_air():
                break
            continue
        vox.update(to_add)
        prune_connected()
        fill_enclosed_air()


def _finalize_used_mats(
    col: bpy.types.Collection,
    name: str,
    bm: bmesh.types.BMesh,
    mats: list[bpy.types.Material],
    origin: tuple[float, float, float],
) -> bpy.types.Object:
    used_indices = sorted({f.material_index for f in bm.faces})
    remap = {old_i: new_i for new_i, old_i in enumerate(used_indices)}
    for f in bm.faces:
        f.material_index = remap[f.material_index]
    used_mats = [mats[i] for i in used_indices]
    obj = stud_pro_kit.finalize_bmesh_object(col, name, bm, used_mats, location=origin)
    tris = len(obj.data.polygons) * 2
    if tris >= 19500:
        raise RuntimeError(f"{name} reached {tris} tris (>= 19500 Roblox threshold)")
    return obj


def _emit_voxel_mesh(
    col: bpy.types.Collection,
    name: str,
    vox: dict[tuple[int, int, int], str],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    origin: tuple[float, float, float],
    inset_margin: float = 0.0,
) -> bpy.types.Object:
    bm = bmesh.new()
    vcache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

    def gv(vx: int, vy: int, vz: int) -> bmesh.types.BMVert:
        key = (vx, vy, vz)
        v = vcache.get(key)
        if v is None:
            v = bm.verts.new((float(vx), float(vy), float(vz)))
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

    if inset_margin > 0.0:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update()
        for v in bm.verts:
            if v.normal.length > 1e-4:
                v.co -= v.normal * inset_margin

    return _finalize_used_mats(col, name, bm, mats, origin)


# ---------------------------------------------------------------------------
# Fountain Sub-Asset 1: Architectural Gray Concrete Basins & Tiled Pool Floor
# ---------------------------------------------------------------------------

def _concrete_tone(
    ix: int,
    iy: int,
    iz: int,
    top_layer: bool = False,
    dark_band: bool = False,
) -> str:
    if dark_band:
        return "concrete_dark"
    h = _hash2(ix + iz * 5, iy - iz * 3, 101)
    if top_layer:
        return "concrete_main" if h < 0.15 else "concrete_light"
    if h < 0.10:
        return "concrete_dark"
    if h < 0.45:
        return "concrete_mid"
    return "concrete_main"


def _build_stonework_voxels() -> dict[tuple[int, int, int], str]:
    vox: dict[tuple[int, int, int], str] = {}

    # 1. Ground Pool Basin (r_flat=18, diag_sum=25, span 37x37, floor at iz=0, rim wall iz=0..2)
    for ix in range(-19, 20):
        for iy in range(-19, 20):
            if not _in_notched_basin(ix, iy, 18, 25):
                continue
            if not _in_notched_basin(ix, iy, 16, 23):
                # 2-stud stepped concrete rim wall (dark grounded plinth + poured body + light coping lip)
                vox[(ix, iy, 0)] = "concrete_dark"
                vox[(ix, iy, 1)] = _concrete_tone(ix, iy, 1)
                vox[(ix, iy, 2)] = _concrete_tone(ix, iy, 2, top_layer=True)
            else:
                # Geometric wet concrete pool floor with dark concentric border & cardinal tile lines
                is_border = not _in_notched_basin(ix, iy, 14, 20)
                is_axis_line = ix == 0 or iy == 0
                vox[(ix, iy, 0)] = "concrete_dark" if (is_border or is_axis_line) else "concrete_wet"

    # 2. Central Pedestal & Stepped Corbels Supporting Tier 1 (iz=1..7)
    for iz in range(1, 8):
        if iz <= 2:
            r = 3
        elif iz <= 5:
            r = 2
        elif iz == 6:
            r = 3
        else:
            r = 4
        for ix in range(-r, r + 1):
            for iy in range(-r, r + 1):
                if iz == 7 and abs(ix) == 4 and abs(iy) == 4:
                    continue
                if 3 <= iz <= 5 and abs(ix) == 2 and abs(iy) == 2:
                    continue
                vox[(ix, iy, iz)] = _concrete_tone(
                    ix, iy, iz, top_layer=(iz == 7), dark_band=(iz in (1, 6))
                )

    # 3. Tier 1 Basin (r_flat=11, diag_sum=15, floor iz=8, rim wall iz=9..10 with 4 cardinal spillways)
    for ix in range(-12, 13):
        for iy in range(-12, 13):
            if _in_notched_basin(ix, iy, 9, 13):
                vox[(ix, iy, 8)] = _concrete_tone(ix, iy, 8)
            elif _in_notched_basin(ix, iy, 11, 15):
                if _in_notched_basin(ix, iy, 10, 14):
                    vox[(ix, iy, 8)] = _concrete_tone(ix, iy, 8)
                vox[(ix, iy, 9)] = _concrete_tone(ix, iy, 9)
                is_spout = (abs(ix) >= 10 and iy == 0) or (abs(iy) >= 10 and ix == 0)
                if not is_spout:
                    vox[(ix, iy, 10)] = _concrete_tone(ix, iy, 10, top_layer=True)

    # 4. Mid Column & Corbels Supporting Tier 2 (iz=9..15)
    for iz in range(9, 16):
        if iz == 9 or iz == 14:
            r = 2
        elif iz == 15:
            r = 3
        else:
            r = 1
        for ix in range(-r, r + 1):
            for iy in range(-r, r + 1):
                if iz == 15 and abs(ix) == 3 and abs(iy) == 3:
                    continue
                vox[(ix, iy, iz)] = _concrete_tone(
                    ix, iy, iz, top_layer=(iz == 15), dark_band=(iz in (9, 14))
                )
    # Cardinal fluted ribs on mid shaft
    for iz in range(10, 14):
        for px, py in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            vox[(px, py, iz)] = _concrete_tone(px, py, iz)

    # 5. Tier 2 Basin (r_flat=7, diag_sum=10, floor iz=16, rim wall iz=17..18 with 4 cardinal spillways)
    for ix in range(-8, 9):
        for iy in range(-8, 9):
            if _in_notched_basin(ix, iy, 5, 8):
                vox[(ix, iy, 16)] = _concrete_tone(ix, iy, 16)
            elif _in_notched_basin(ix, iy, 7, 10):
                if _in_notched_basin(ix, iy, 6, 9):
                    vox[(ix, iy, 16)] = _concrete_tone(ix, iy, 16)
                vox[(ix, iy, 17)] = _concrete_tone(ix, iy, 17)
                is_spout = (abs(ix) >= 6 and iy == 0) or (abs(iy) >= 6 and ix == 0)
                if not is_spout:
                    vox[(ix, iy, 18)] = _concrete_tone(ix, iy, 18, top_layer=True)

    # 6. Upper Pedestal, Square Crown Tray & Compact Nozzle (iz=17..27)
    for iz in range(17, 25):
        if iz <= 18 or iz == 24:
            r = 2
        else:
            r = 1
        for ix in range(-r, r + 1):
            for iy in range(-r, r + 1):
                if iz == 18 and abs(ix) == 2 and abs(iy) == 2:
                    continue
                vox[(ix, iy, iz)] = _concrete_tone(ix, iy, iz, dark_band=(iz in (17, 24)))

    # Tier 3 Square Crown Basin (7x7 at iz=25..26, recessed 5x5 dish, 4 cardinal spillways at iz=26)
    for ix in range(-3, 4):
        for iy in range(-3, 4):
            vox[(ix, iy, 25)] = _concrete_tone(ix, iy, 25)
            is_rim = abs(ix) == 3 or abs(iy) == 3
            is_spout = (abs(ix) == 3 and iy == 0) or (abs(iy) == 3 and ix == 0)
            if is_rim and not is_spout:
                vox[(ix, iy, 26)] = _concrete_tone(ix, iy, 26, top_layer=True)

    # Compact architectural spout nozzle at center of crown tray
    vox[(0, 0, 26)] = "concrete_dark"
    vox[(0, 0, 27)] = "iron_dark"

    _repair_voxel_dict(vox, fill_mat="concrete_mid")
    return vox


# ---------------------------------------------------------------------------
# Fountain Sub-Asset 2: Translucent 4-Tier Water + Cascading Cardinal Spouts
# ---------------------------------------------------------------------------

def _build_water_voxels(stone_vox: dict[tuple[int, int, int], str]) -> dict[tuple[int, int, int], str]:
    vox: dict[tuple[int, int, int], str] = {}

    # 1. Ground Pool Water (iz=2 inside 16,23 avoiding underwater plants/column)
    for ix in range(-17, 18):
        for iy in range(-17, 18):
            if _in_notched_basin(ix, iy, 16, 23) and (ix, iy, 2) not in stone_vox:
                vox[(ix, iy, 2)] = "water_clear"

    # 2. Tier 1 Water (iz=10 inside 9,13)
    for ix in range(-10, 11):
        for iy in range(-10, 11):
            if _in_notched_basin(ix, iy, 9, 13) and (ix, iy, 10) not in stone_vox:
                vox[(ix, iy, 10)] = "water_clear"

    # 3. Tier 2 Water (iz=18 inside 5,8)
    for ix in range(-6, 7):
        for iy in range(-6, 7):
            if _in_notched_basin(ix, iy, 5, 8) and (ix, iy, 18) not in stone_vox:
                vox[(ix, iy, 18)] = "water_clear"

    # 4. Tier 3 Crown Dish Water (iz=26 inside 5x5)
    for ix in range(-2, 3):
        for iy in range(-2, 3):
            if (ix, iy, 26) not in stone_vox:
                vox[(ix, iy, 26)] = "water_clear"

    # 5. Four Cardinal Cascading Water Streams connecting all 4 water tiers into 1 watertight shell
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        # Tier 3 -> Tier 2 spout (radius 3 -> 4, iz 26 -> 18)
        vox[(dx * 3, dy * 3, 26)] = "water_foam"
        for iz in range(18, 27):
            vox[(dx * 4, dy * 4, iz)] = "water_foam" if (iz in (18, 26)) else "water_clear"

        # Tier 2 -> Tier 1 spout (radius 6 -> 8, iz 18 -> 10)
        vox[(dx * 6, dy * 6, 18)] = "water_foam"
        vox[(dx * 7, dy * 7, 18)] = "water_foam"
        for iz in range(10, 19):
            vox[(dx * 8, dy * 8, iz)] = "water_foam" if (iz in (10, 18)) else "water_clear"

        # Tier 1 -> Ground Pool spout (radius 10 -> 12, iz 10 -> 2)
        vox[(dx * 10, dy * 10, 10)] = "water_foam"
        vox[(dx * 11, dy * 11, 10)] = "water_foam"
        for iz in range(2, 11):
            vox[(dx * 12, dy * 12, iz)] = "water_foam" if (iz in (2, 10)) else "water_clear"

        # Splash foam ring where main stream hits Ground Pool
        for sx in range(-1, 2):
            for sy in range(-1, 2):
                fx, fy = dx * 12 + sx, dy * 12 + sy
                if (fx, fy, 2) in vox and (abs(sx) + abs(sy) <= 1):
                    vox[(fx, fy, 2)] = "water_foam"

    # 6. Central bubbling water base around the top spout nozzle (iz=26..28; animated plume rises above)
    for cx, cy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        vox[(cx, cy, 26)] = "water_foam"
        vox[(cx, cy, 27)] = "water_foam"
        vox[(cx, cy, 28)] = "water_foam"
    vox[(0, 0, 28)] = "water_foam"

    _repair_voxel_dict(vox, fill_mat="water_clear")
    return vox


# ---------------------------------------------------------------------------
# Fountain Sub-Asset 3: Urban Concrete Plaza Apron, Boxwood Hedges, Bollards & Benches
# ---------------------------------------------------------------------------

def _add_oriented_box(
    bm: bmesh.types.BMesh,
    center: Vector,
    fwd: Vector,
    right: Vector,
    half_f: float,
    half_r: float,
    z_bot: float,
    z_top: float,
    mat_idx: int,
) -> None:
    corners_xy = ((-half_f, -half_r), (half_f, -half_r), (half_f, half_r), (-half_f, half_r))
    bot_v = [bm.verts.new((center.x + fwd.x * df + right.x * dr, center.y + fwd.y * df + right.y * dr, z_bot)) for df, dr in corners_xy]
    top_v = [bm.verts.new((center.x + fwd.x * df + right.x * dr, center.y + fwd.y * df + right.y * dr, z_top)) for df, dr in corners_xy]
    vs = bot_v + top_v
    for quad in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        f = bm.faces.new(tuple(vs[i] for i in quad))
        f.material_index = mat_idx


def _add_diagonal_park_bench(
    bm: bmesh.types.BMesh,
    mat_idx: dict[str, int],
    cx: float,
    cy: float,
    out_dir: Vector,
) -> None:
    """Build a crisp 45-deg cast-iron & wood park bench seated into the iz=0 concrete apron."""
    fwd = out_dir.normalized()
    right = Vector((fwd.y, -fwd.x, 0.0)).normalized()
    center = Vector((cx, cy, 0.0))
    m_iron = mat_idx["iron_dark"]
    m_wood = mat_idx["wood_bench"]

    # Four cast-iron frame legs & armrests rooted cleanly into iz=0 plaza paving
    for s_off in (-2.4, 2.4):
        _add_oriented_box(bm, center + right * s_off + fwd * 0.7, fwd, right, 0.28, 0.28, 0.05, 1.85, m_iron)
        _add_oriented_box(bm, center + right * s_off - fwd * 0.7, fwd, right, 0.28, 0.28, 0.05, 3.15, m_iron)
        # Side armrests
        _add_oriented_box(bm, center + right * s_off, fwd, right, 1.02, 0.24, 1.75, 2.08, m_iron)

    # Horizontal weathered wood seat planks
    for f_off in (-0.36, 0.36):
        _add_oriented_box(bm, center + fwd * f_off, fwd, right, 0.30, 2.62, 1.18, 1.56, m_wood)

    # Backrest slats along rear posts
    for z_lo, z_hi in ((1.92, 2.36), (2.48, 2.94)):
        _add_oriented_box(bm, center - fwd * 0.70, fwd, right, 0.20, 2.62, z_lo, z_hi, m_wood)


def _build_garden_ring_object(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    origin: tuple[float, float, float],
    stone_vox: dict[tuple[int, int, int], str],
) -> bpy.types.Object:
    vox: dict[tuple[int, int, int], str] = {}

    # 1. Continuous flush iz=0 gray concrete plaza apron + outer dark curb
    for ix in range(-22, 23):
        for iy in range(-22, 23):
            if _in_notched_basin(ix, iy, 18, 25):
                continue
            if not _in_notched_basin(ix, iy, 21, 30):
                continue
            if (ix, iy, 0) in stone_vox:
                continue

            is_outer_curb = not _in_notched_basin(ix, iy, 20, 28)
            is_walkway = abs(ix) <= 3 or abs(iy) <= 3
            if is_outer_curb:
                vox[(ix, iy, 0)] = "concrete_dark"
            elif is_walkway:
                vox[(ix, iy, 0)] = "concrete_light" if ((ix + iy) % 2 == 0) else "concrete_main"
            else:
                vox[(ix, iy, 0)] = "concrete_mid" if ((ix + iy) % 2 == 0) else "concrete_main"

            # 2. Eight symmetrical manicured boxwood hedges flanking the 4 cardinal walkways
            ax, ay = abs(ix), abs(iy)
            if max(ax, ay) == 19 and 6 <= min(ax, ay) <= 8:
                vox[(ix, iy, 1)] = "hedge_dark"
                vox[(ix, iy, 2)] = "hedge_light" if ((ix + iy) % 2 == 0) else "hedge_mid"

    # 3. Eight symmetrical cast-iron plaza bollard lamps framing the 4 walkway entrances
    bollard_coords = (
        (4, 20), (-4, 20), (4, -20), (-4, -20),
        (20, 4), (20, -4), (-20, 4), (-20, -4),
    )
    for lx, ly in bollard_coords:
        vox[(lx, ly, 1)] = "concrete_dark"
        vox[(lx, ly, 2)] = "iron_dark"
        vox[(lx, ly, 3)] = "lantern_glow"
        vox[(lx, ly, 4)] = "iron_dark"

    _repair_voxel_dict(vox, fill_mat="concrete_mid")

    # Emit voxel garden ring into bmesh, then append the 4 oriented wooden benches
    bm = bmesh.new()
    vcache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

    def gv(vx: int, vy: int, vz: int) -> bmesh.types.BMVert:
        key = (vx, vy, vz)
        v = vcache.get(key)
        if v is None:
            v = bm.verts.new((float(vx), float(vy), float(vz)))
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

    # 4 Diagonal Wooden Park Benches rooted cleanly into the iz=0..1 sandstone pads
    for bx, by in ((13.8, 13.8), (-13.8, 13.8), (13.8, -13.8), (-13.8, -13.8)):
        _add_diagonal_park_bench(bm, mat_idx, bx, by, Vector((bx, by, 0.0)))

    return _finalize_used_mats(col, "SM_MainFountain_GardenRing", bm, mats, origin)


# ---------------------------------------------------------------------------
# Reusable Main Fountain Builder + Showcase Scene Entry Point
# ---------------------------------------------------------------------------

def build_main_fountain(
    col: bpy.types.Collection,
    origin: tuple[float, float, float] = FOUNTAIN_ORIGIN,
    include_animation: bool = True,
) -> dict[str, int]:
    """Build the 3 reusable Main Studs Fountain meshes (and optional water loop) inside `col`."""
    mats, mat_idx = _create_fountain_materials()
    stone_vox = _build_stonework_voxels()
    water_vox = _build_water_voxels(stone_vox)

    stone_obj = _emit_voxel_mesh(col, "SM_MainFountain_Stonework", stone_vox, mats, mat_idx, origin)
    water_obj = _emit_voxel_mesh(col, "SM_MainFountain_Water", water_vox, mats, mat_idx, origin, inset_margin=0.02)
    garden_obj = _build_garden_ring_object(col, mats, mat_idx, origin, stone_vox)

    if include_animation:
        animate_fountain_v2.animate_main_fountain(col, origin)

    return {
        stone_obj.name: len(stone_obj.data.polygons) * 2,
        water_obj.name: len(water_obj.data.polygons) * 2,
        garden_obj.name: len(garden_obj.data.polygons) * 2,
    }


def _build_showcase_plinth(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    idx: dict[str, int],
) -> bpy.types.Object:
    bm = bmesh.new()
    stud_pro_kit._add_box(bm, 1772.0, 1888.0, 76.0, 192.0, -4.0, 0.0, mat_idx=idx["plinth_light"])
    return stud_pro_kit.finalize_bmesh_object(col, "SM_Showcase_FountainPlinth", bm, mats)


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
    return stud_pro_kit.finalize_bmesh_object(col, "SM_Showcase_FountainR6Ref", bm, mats, location=location)


def build_fountain_showcase() -> dict[str, object]:
    """Build isolated Main Studs Fountain Showcase beside existing showcases."""
    col = exp._reset_collection(COL_FOUNTAIN_SHOWCASE)
    tris = build_main_fountain(col, FOUNTAIN_ORIGIN, include_animation=True)
    sup_mats, sup_idx = _create_showcase_support_materials()
    _build_showcase_plinth(col, sup_mats, sup_idx)
    _build_r6_scale_dummy(col, sup_mats, sup_idx, location=(FOUNTAIN_ORIGIN[0], FOUNTAIN_ORIGIN[1] - 32.0, 0.0))
    anim_col = bpy.data.collections.get(animate_fountain_v2.COL_FOUNTAIN_ANIM)
    scene = bpy.context.scene
    return {
        "collection": COL_FOUNTAIN_SHOWCASE,
        "origin": list(FOUNTAIN_ORIGIN),
        "objects": len(col.objects),
        "tris": tris,
        "max_tris": max(tris.values()),
        "anim_objects": len(anim_col.objects) if anim_col else 0,
        "fps": scene.render.fps,
        "frames": [scene.frame_start, scene.frame_end],
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Build Main Studs Fountain Showcase")
    p.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    summary = build_fountain_showcase()
    print(f"FOUNTAIN_SHOWCASE_SUMMARY={json.dumps(summary)}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
