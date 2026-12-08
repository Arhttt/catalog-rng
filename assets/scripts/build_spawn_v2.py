"""Build an open festive ancient-ruins Studs Spawn Plaza for COL_Map_V2_Rounded.

Provides a clean circular stepped stone ruin plaza with 4 wide staircases,
rune inlay floor, golden/glowing Spawn Medallion, low mossy perimeter curb,
festive flower/confetti planter tufts, and 8 glowing entrance lantern posts.

Uses 1.0-stud watertight integer voxels (`NG_StudBump1x1` beveled square studs,
0 floating islands, 0 non-manifold edges, < 19,500 tris):
  - SM_MapV2_Spawn_Plaza
"""

from __future__ import annotations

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

import stud_pro_kit


# ---------------------------------------------------------------------------
# Materials (Beveled Square Studs + Soft Emissive Festive Lanterns / Beacons)
# ---------------------------------------------------------------------------

def _set_emission(mat: bpy.types.Material, hex_color: str, strength: float) -> bpy.types.Material:
    if not mat.use_nodes or mat.node_tree is None:
        return mat
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return mat
    rl, gl, bl = stud_pro_kit._srgb_hex_to_linear(hex_color)
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (rl, gl, bl, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def _create_spawn_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = [
        ("stone_light", "M_Spawn_StoneLight", "B8B3A8", 0.72, 0.0),
        ("stone_mid", "M_Spawn_StoneMid", "969188", 0.76, 0.0),
        ("stone_dark", "M_Spawn_StoneDark", "6B6862", 0.82, 0.0),
        ("rune_slate", "M_Spawn_RuneSlate", "494D57", 0.70, 0.0),
        ("moss_green", "M_Spawn_MossGreen", "4E8632", 0.60, 0.0),
        ("moss_dark", "M_Spawn_MossDark", "3B6B25", 0.64, 0.0),
        ("gold_trim", "M_Spawn_GoldTrim", "E8B93C", 0.34, 0.0),
        ("festive_pink", "M_Spawn_FestivePink", "F06AA8", 0.42, 0.0),
        ("festive_cyan", "M_Spawn_FestiveCyan", "4CC9E6", 0.42, 0.0),
        ("festive_gold", "M_Spawn_FestiveGold", "F5C542", 0.40, 0.0),
        ("festive_green", "M_Spawn_FestiveGreen", "56B85E", 0.44, 0.0),
        ("festive_purple", "M_Spawn_FestivePurple", "9B6CE0", 0.42, 0.0),
        ("festive_coral", "M_Spawn_FestiveCoral", "F2795A", 0.42, 0.0),
        ("glow_amber", "M_Spawn_GlowAmber", "FFD25A", 0.22, 1.6),
        ("glow_cyan", "M_Spawn_GlowCyan", "66DCFF", 0.22, 1.6),
        ("glow_pink", "M_Spawn_GlowPink", "FF8EC7", 0.24, 1.5),
    ]
    mats: list[bpy.types.Material] = []
    idx: dict[str, int] = {}
    for i, (key, mname, hex_col, rough, emit) in enumerate(specs):
        mat = stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=stud_ng)
        if emit > 0.0:
            _set_emission(mat, hex_col, emit)
        mats.append(mat)
        idx[key] = i
    return mats, idx


def _hash2(ix: int, iy: int, seed: int = 0) -> float:
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return n / 4294967295.0


# ---------------------------------------------------------------------------
# Watertight 1.0-Stud Voxel Engine (0 Floating Islands, 0 Non-Manifold Edges)
# ---------------------------------------------------------------------------

def _repair_and_build_voxel_mesh(
    col: bpy.types.Collection,
    name: str,
    vox: dict[tuple[int, int, int], str],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    origin: tuple[float, float, float],
    fill_mat: str = "stone_dark",
) -> bpy.types.Object:
    if not vox:
        raise RuntimeError(f"Empty voxel dictionary for {name}")

    dirs6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))

    def prune_connected() -> None:
        # Keep the largest 6-connected component (guarantees 1 shell, 0 floating specks)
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

    obj = stud_pro_kit.finalize_bmesh_object(col, name, bm, mats, location=origin)
    tris = len(obj.data.polygons) * 2
    if tris >= 19500:
        raise RuntimeError(f"{name} reached {tris} tris (>= 19500 Roblox threshold)")
    return obj


# ---------------------------------------------------------------------------
# Mesh 1 — Circular Stepped Ruin Sanctuary Plaza + 4 Stairs + 8 Lanterns
# ---------------------------------------------------------------------------

def _build_spawn_plaza(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    origin: tuple[float, float, float],
) -> int:
    vox: dict[tuple[int, int, int], str] = {}

    # 1. Circular stepped stone foundation (r=28 for iz in [-2..2], r=26 for iz in [3..4])
    for ix in range(-30, 31):
        for iy in range(-30, 31):
            r = math.sqrt((ix + 0.5) ** 2 + (iy + 0.5) ** 2)
            if r <= 28.0:
                for iz in range(-2, 3):
                    tone = "stone_dark" if iz <= 0 or _hash2(ix, iy, iz + 17) < 0.25 else "stone_mid"
                    vox[(ix, iy, iz)] = tone
            if r <= 26.2:
                for iz in (3, 4):
                    if iz == 4:
                        # Clean ruin floor pattern: rune rings & 4 cardinal stone walkways
                        if 18.2 <= r <= 20.0 or 10.2 <= r <= 11.6:
                            m = "rune_slate"
                        elif abs(ix + 0.5) <= 4.5 or abs(iy + 0.5) <= 4.5:
                            m = "stone_light" if _hash2(ix, iy, 31) > 0.2 else "stone_mid"
                        else:
                            m = "stone_light" if _hash2(ix, iy, 53) > 0.42 else "stone_mid"
                        vox[(ix, iy, iz)] = m
                    else:
                        vox[(ix, iy, iz)] = "stone_mid"

            # Raised central Spawn Medallion (iz = 5, r <= 7.5)
            if r <= 7.5:
                if r >= 5.5:
                    vox[(ix, iy, 5)] = "gold_trim"
                elif r >= 3.0:
                    vox[(ix, iy, 5)] = "rune_slate"
                else:
                    vox[(ix, iy, 5)] = "glow_cyan"

            # Low open perimeter stone curb + crenellations & creeping moss (between staircases)
            if 24.4 <= r <= 26.2 and abs(ix + 0.5) > 5.2 and abs(iy + 0.5) > 5.2:
                vox[(ix, iy, 5)] = "moss_green" if _hash2(ix, iy, 101) < 0.22 else "stone_mid"
                ang_deg = math.degrees(math.atan2(iy + 0.5, ix + 0.5)) % 360.0
                if int(ang_deg) % 18 < 7:
                    vox[(ix, iy, 6)] = "moss_dark" if _hash2(ix, iy, 109) < 0.18 else "stone_light"
                # Subtle festive flower/confetti planter spots along diagonal curb quadrants
                if abs(abs(ix + 0.5) - abs(iy + 0.5)) < 2.2 and r <= 25.4:
                    pal = ("festive_pink", "festive_cyan", "festive_gold", "festive_coral")
                    vox[(ix, iy, 6)] = pal[(abs(ix) + abs(iy)) % len(pal)]

    # Soft climbing moss drapes on outer curb wall (iz = 2..4 around r ~ 27)
    for ix in range(-29, 30):
        for iy in range(-29, 30):
            r = math.sqrt((ix + 0.5) ** 2 + (iy + 0.5) ** 2)
            if 26.2 < r <= 27.5 and abs(ix + 0.5) > 6.5 and abs(iy + 0.5) > 6.5:
                if _hash2(ix, iy, 211) < 0.26:
                    drop = 1 if _hash2(ix, iy, 223) < 0.5 else 2
                    for iz in range(4 - drop, 5):
                        vox[(ix, iy, iz)] = "moss_green" if iz == 4 else "moss_dark"

    # 2. Four Wide Welcoming Staircases (+Y, -Y, +X, -X) descending from iz=4 down to meadow iz=0
    # Each step is 1 voxel tall; step radius 26..33
    for direction in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        dx, dy = direction
        px, py = -dy, dx  # perpendicular tangent
        for step_idx in range(6):
            dist = 26 + step_idx
            step_h = max(0, 4 - step_idx)
            for lat in range(-6, 7):
                ix = dx * dist + px * lat
                iy = dy * dist + py * lat
                is_cheek = abs(lat) >= 5
                top_z = min(5, step_h + 1) if is_cheek else step_h
                for iz in range(-2, top_z + 1):
                    if iz == top_z:
                        vox[(ix, iy, iz)] = "stone_mid" if is_cheek else "stone_light"
                    else:
                        vox[(ix, iy, iz)] = "stone_dark"

    # 3. Eight Glowing Entrance Lantern Posts integrated on stair cheek walls (r ~ 26, lat = +-6)
    lantern_spots = (
        (-6, 25), (5, 25),
        (-6, -26), (5, -26),
        (25, -6), (25, 5),
        (-26, -6), (-26, 5),
    )
    for lx, ly in lantern_spots:
        for iz in range(0, 11):
            if iz <= 4:
                vox[(lx, ly, iz)] = "stone_dark"
            elif iz <= 7:
                vox[(lx, ly, iz)] = "stone_mid"
            elif iz == 8:
                vox[(lx, ly, iz)] = "gold_trim"
            elif iz == 9:
                vox[(lx, ly, iz)] = "glow_amber"
            else:
                vox[(lx, ly, iz)] = "stone_light"

    obj = _repair_and_build_voxel_mesh(col, "SM_MapV2_Spawn_Plaza", vox, mats, mat_idx, origin, fill_mat="stone_dark")
    return len(obj.data.polygons) * 2


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build_spawn_sanctuary(
    col: bpy.types.Collection,
    spawn_origin: tuple[float, float, float],
) -> dict[str, int]:
    """Build open circular festive ancient-ruins Spawn Plaza in target collection."""
    mats, mat_idx = _create_spawn_materials()
    return {"SM_MapV2_Spawn_Plaza": _build_spawn_plaza(col, mats, mat_idx, spawn_origin)}
