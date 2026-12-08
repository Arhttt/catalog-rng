"""Build all 4 Calven Oak Tree Pack variations in 1:1 beveled-square-Stud style.

Creates an isolated showcase collection `COL_Showcase_OakTrees` next to the map
in mapa_arthur_studs.blend (X=[880, 1044], Y=[80, 160], Z=0):
  1. SM_OakTree_01_Asymmetric (Tall asymmetric upright crown + left horizontal arm)
  2. SM_OakTree_02_Umbrella   (High spreading canopy + splayed roots + lower bare twig)
  3. SM_OakTree_03_Spreading  (Short stout angled trunk + wide low sprawling canopy)
  4. SM_OakTree_04_Grand      (Massive gnarled buttressed trunk + lush billowing crown)

Each tree uses integer 1-stud voxels with:
- 6-connected BFS connectivity pruning (zero floating specks),
- 3D 3-plane 2x2 checkerboard elimination (zero non-manifold edges),
- Real sky-exposure + height + density shading across 3 bark & 5 leaf tones,
- Watertight exposed-face bmesh + NG_StudBump1x1 beveled square studs.

Usage (headless):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ^
    assets/blend/map/mapa_arthur_studs.blend --python-exit-code 1 ^
    -P assets/scripts/build_oak_trees_showcase.py -- --save assets/blend/map/mapa_arthur_studs.blend
"""

from __future__ import annotations

import argparse
from collections import deque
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
import expand_mapa_arthur_studs as exp
import stud_pro_kit

COL_SHOWCASE = "COL_Showcase_OakTrees"


# ---------------------------------------------------------------------------
# Materials (Beveled Square Studs + Studio Plinth + R6 Reference Dummy)
# ---------------------------------------------------------------------------

def _create_oak_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = [
        ("bark_dark", "M_Oak_BarkDark", "3B281B", 0.78),
        ("bark_mid", "M_Oak_BarkMid", "593C27", 0.74),
        ("bark_light", "M_Oak_BarkLight", "724F34", 0.70),
        ("leaf_shadow", "M_Oak_LeafShadow", "244218", 0.64),
        ("leaf_dark", "M_Oak_LeafDark", "345E22", 0.60),
        ("leaf_mid", "M_Oak_LeafMid", "4B7D2D", 0.56),
        ("leaf_sun", "M_Oak_LeafSun", "659938", 0.52),
        ("leaf_bright", "M_Oak_LeafBright", "82B544", 0.48),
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
        ("plinth_light", "M_Showcase_PlinthLight", "D8DCE2", 0.48, stud_ng),
        ("plinth_trim", "M_Showcase_PlinthTrim", "AAB2BE", 0.52, stud_ng),
        ("r6_skin", "M_Showcase_R6Skin", "F5CD30", 0.42, stud_ng),
        ("r6_torso", "M_Showcase_R6Torso", "0D69AC", 0.45, stud_ng),
        ("r6_legs", "M_Showcase_R6Legs", "4B974B", 0.48, stud_ng),
    ]
    mats: list[bpy.types.Material] = []
    idx: dict[str, int] = {}
    for i, (key, mname, hex_col, rough, ng) in enumerate(specs):
        mats.append(stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=ng))
        idx[key] = i
    return mats, idx


# ---------------------------------------------------------------------------
# 3D Watertight Voxel Engine
# ---------------------------------------------------------------------------

class VoxelTreeBuilder:
    """1-stud integer voxel builder with manifold guarantees & AO/sun shading."""

    def __init__(self, seed: int = 0) -> None:
        self.vox: dict[tuple[int, int, int], str] = {}
        self.rng = random.Random(seed)

    def set_voxel(self, ix: int, iy: int, iz: int, kind: str, preserve_bark: bool = True) -> None:
        if iz < 0:
            return
        if preserve_bark and kind == "leaf" and self.vox.get((ix, iy, iz)) == "bark":
            return
        self.vox[(ix, iy, iz)] = kind

    def draw_segment(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        r0: float,
        r1: float,
        kind: str = "bark",
    ) -> None:
        dist = math.sqrt((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2 + (p1[2] - p0[2]) ** 2)
        steps = max(2, int(math.ceil(dist * 3.0)))
        for s in range(steps + 1):
            t = s / steps
            px = p0[0] + (p1[0] - p0[0]) * t
            py = p0[1] + (p1[1] - p0[1]) * t
            pz = p0[2] + (p1[2] - p0[2]) * t
            r = r0 + (r1 - r0) * t
            ri = int(math.ceil(r))
            for dx in range(-ri, ri + 1):
                for dy in range(-ri, ri + 1):
                    for dz in range(-ri, ri + 1):
                        if math.sqrt(dx * dx + dy * dy + dz * dz) <= r + 0.15:
                            self.set_voxel(round(px) + dx, round(py) + dy, round(pz) + dz, kind, preserve_bark=(kind == "leaf"))

    def add_leaf_lobe(
        self,
        center: tuple[float, float, float],
        rx: float,
        ry: float,
        rz: float,
        edge_keep: float = 0.72,
        dangling_chance: float = 0.22,
    ) -> None:
        cx, cy, cz = center
        x_lo, x_hi = math.floor(cx - rx - 1), math.ceil(cx + rx + 1)
        y_lo, y_hi = math.floor(cy - ry - 1), math.ceil(cy + ry + 1)
        z_lo, z_hi = max(1, math.floor(cz - rz - 1)), math.ceil(cz + rz + 1)

        added: list[tuple[int, int, int, float]] = []
        for ix in range(x_lo, x_hi + 1):
            for iy in range(y_lo, y_hi + 1):
                for iz in range(z_lo, z_hi + 1):
                    dx = (ix - cx) / max(0.5, rx)
                    dy = (iy - cy) / max(0.5, ry)
                    dz = (iz - cz) / max(0.5, rz)
                    # Organic bumpy warp
                    warp = 0.14 * math.sin(ix * 0.9 + iy * 0.6) * math.cos(iz * 1.1)
                    d = math.sqrt(dx * dx + dy * dy + dz * dz) + warp
                    if d <= 0.76:
                        self.set_voxel(ix, iy, iz, "leaf", preserve_bark=True)
                    elif d <= 1.04:
                        if self.rng.random() <= edge_keep:
                            self.set_voxel(ix, iy, iz, "leaf", preserve_bark=True)
                            added.append((ix, iy, iz, d))

        # Add signature lacy dangling outer tips (1-2 studs below perimeter)
        for ix, iy, iz, d in added:
            if d >= 0.86 and iz <= cz and self.rng.random() <= dangling_chance:
                self.set_voxel(ix, iy, iz - 1, "leaf", preserve_bark=True)
                if self.rng.random() <= 0.38:
                    self.set_voxel(ix, iy, iz - 2, "leaf", preserve_bark=True)

    def _prune_6_connected(self) -> None:
        if not self.vox:
            return
        dirs6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
        # Start BFS from lowest bark voxel near (0, 0, 0)
        bark_cells = [k for k, v in self.vox.items() if v == "bark"]
        start = min(bark_cells or list(self.vox.keys()), key=lambda k: (k[2], abs(k[0]) + abs(k[1])))

        visited = {start}
        q = deque([start])
        while q:
            cx, cy, cz = q.popleft()
            for dx, dy, dz in dirs6:
                nb = (cx + dx, cy + dy, cz + dz)
                if nb in self.vox and nb not in visited:
                    visited.add(nb)
                    q.append(nb)

        for k in list(self.vox.keys()):
            if k not in visited:
                del self.vox[k]

    def _fill_enclosed_air(self) -> bool:
        """Fill any trapped interior air pockets so the voxel mesh has 1 clean exterior shell."""
        if not self.vox:
            return False
        xs = [k[0] for k in self.vox]
        ys = [k[1] for k in self.vox]
        zs = [k[2] for k in self.vox]
        x0, x1 = min(xs) - 1, max(xs) + 1
        y0, y1 = min(ys) - 1, max(ys) + 1
        z0, z1 = 0, max(zs) + 1
        dirs6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))

        start = (x0, y0, z0)
        outside: set[tuple[int, int, int]] = {start}
        q = deque([start])
        while q:
            cx, cy, cz = q.popleft()
            for dx, dy, dz in dirs6:
                nx, ny, nz = cx + dx, cy + dy, cz + dz
                if nx < x0 or nx > x1 or ny < y0 or ny > y1 or nz < z0 or nz > z1:
                    continue
                nb = (nx, ny, nz)
                if nb not in self.vox and nb not in outside:
                    outside.add(nb)
                    q.append(nb)

        filled_any = False
        for ix in range(x0 + 1, x1):
            for iy in range(y0 + 1, y1):
                for iz in range(z0, z1):
                    cell = (ix, iy, iz)
                    if cell not in self.vox and cell not in outside:
                        bark_nbs = sum(
                            1 for dx, dy, dz in dirs6 if self.vox.get((ix + dx, iy + dy, iz + dz)) == "bark"
                        )
                        self.vox[cell] = "bark" if bark_nbs >= 2 else "leaf"
                        filled_any = True
        return filled_any

    def finalize_voxels(self) -> None:
        """Guarantee 1 single 6-connected exterior shell and 0 non-manifold edges across all 3 planes."""
        self._prune_6_connected()
        self._fill_enclosed_air()
        if not self.vox:
            return

        xs = [k[0] for k in self.vox]
        ys = [k[1] for k in self.vox]
        zs = [k[2] for k in self.vox]
        x0, x1 = min(xs) - 1, max(xs) + 1
        y0, y1 = min(ys) - 1, max(ys) + 1
        z0, z1 = max(0, min(zs)), max(zs) + 1

        dirs6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))

        def pick_fill(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> None:
            # Prefer c1/c2 >= 0 in Z and adjacent to the most occupied voxels
            score1 = sum(1 for dx, dy, dz in dirs6 if (c1[0] + dx, c1[1] + dy, c1[2] + dz) in self.vox)
            score2 = sum(1 for dx, dy, dz in dirs6 if (c2[0] + dx, c2[1] + dy, c2[2] + dz) in self.vox)
            target = c1 if score1 >= score2 else c2
            if target[2] < 0:
                target = c2 if c2[2] >= 0 else c1
            bark_nbs = sum(
                1 for dx, dy, dz in dirs6 if self.vox.get((target[0] + dx, target[1] + dy, target[2] + dz)) == "bark"
            )
            self.vox[target] = "bark" if bark_nbs >= 2 else "leaf"

        changed = True
        while changed:
            changed = False
            # Plane XY (fixed iz)
            for iz in range(z0, z1 + 1):
                for ix in range(x0, x1):
                    for iy in range(y0, y1):
                        a = (ix, iy, iz) in self.vox
                        b = (ix + 1, iy, iz) in self.vox
                        c = (ix, iy + 1, iz) in self.vox
                        d = (ix + 1, iy + 1, iz) in self.vox
                        if a and d and not b and not c:
                            pick_fill((ix + 1, iy, iz), (ix, iy + 1, iz))
                            changed = True
                        elif b and c and not a and not d:
                            pick_fill((ix, iy, iz), (ix + 1, iy + 1, iz))
                            changed = True
            # Plane XZ (fixed iy)
            for iy in range(y0, y1 + 1):
                for ix in range(x0, x1):
                    for iz in range(z0, z1):
                        a = (ix, iy, iz) in self.vox
                        b = (ix + 1, iy, iz) in self.vox
                        c = (ix, iy, iz + 1) in self.vox
                        d = (ix + 1, iy, iz + 1) in self.vox
                        if a and d and not b and not c:
                            pick_fill((ix + 1, iy, iz), (ix, iy, iz + 1))
                            changed = True
                        elif b and c and not a and not d:
                            pick_fill((ix, iy, iz), (ix + 1, iy, iz + 1))
                            changed = True
            # Plane YZ (fixed ix)
            for ix in range(x0, x1 + 1):
                for iy in range(y0, y1):
                    for iz in range(z0, z1):
                        a = (ix, iy, iz) in self.vox
                        b = (ix, iy + 1, iz) in self.vox
                        c = (ix, iy, iz + 1) in self.vox
                        d = (ix, iy + 1, iz + 1) in self.vox
                        if a and d and not b and not c:
                            pick_fill((ix, iy + 1, iz), (ix, iy, iz + 1))
                            changed = True
                        elif b and c and not a and not d:
                            pick_fill((ix, iy, iz), (ix, iy + 1, iz + 1))
                            changed = True
            if not changed and self._fill_enclosed_air():
                changed = True

        self._prune_6_connected()

    def shade_voxels(self) -> dict[tuple[int, int, int], str]:
        """Map every voxel to a specific bark (3-tone) or leaf (5-tone) material key."""
        leaf_zs = [k[2] for k, v in self.vox.items() if v == "leaf"]
        z_min = min(leaf_zs, default=4)
        z_max = max(leaf_zs, default=20)
        z_span = max(1, z_max - z_min)
        dirs6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))

        shaded: dict[tuple[int, int, int], str] = {}
        for (ix, iy, iz), kind in self.vox.items():
            if kind == "bark":
                under_leaf = self.vox.get((ix, iy, iz + 1)) == "leaf" or self.vox.get((ix, iy, iz + 2)) == "leaf"
                grain = abs(ix * 5 + iy * 7 + (iz // 3) * 3) % 10
                if under_leaf or iz <= 1:
                    shaded[(ix, iy, iz)] = "bark_dark" if grain < 7 else "bark_mid"
                elif grain < 3:
                    shaded[(ix, iy, iz)] = "bark_dark"
                elif grain < 8:
                    shaded[(ix, iy, iz)] = "bark_mid"
                else:
                    shaded[(ix, iy, iz)] = "bark_light"
            else:
                sky_open = sum(1 for dz in range(1, 5) if (ix, iy, iz + dz) not in self.vox) / 4.0
                nb_occ = sum(1 for dx, dy, dz in dirs6 if (ix + dx, iy + dy, iz + dz) in self.vox) / 6.0
                h_norm = (iz - z_min) / z_span
                mottle = (math.sin(ix * 1.7 + iz * 0.8) + math.cos(iy * 1.5 - ix * 0.6)) * 0.11
                light = 0.50 * sky_open + 0.34 * h_norm + 0.16 * (1.0 - nb_occ) + mottle
                if light < 0.25:
                    shaded[(ix, iy, iz)] = "leaf_shadow"
                elif light < 0.43:
                    shaded[(ix, iy, iz)] = "leaf_dark"
                elif light < 0.62:
                    shaded[(ix, iy, iz)] = "leaf_mid"
                elif light < 0.79:
                    shaded[(ix, iy, iz)] = "leaf_sun"
                else:
                    shaded[(ix, iy, iz)] = "leaf_bright"

        return shaded

    def build_mesh_from_voxels(
        self,
        col: bpy.types.Collection,
        name: str,
        mats: list[bpy.types.Material],
        mat_idx: dict[str, int],
        location: tuple[float, float, float],
    ) -> bpy.types.Object:
        self.finalize_voxels()
        shaded = self.shade_voxels()

        bm = bmesh.new()
        vcache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

        def gv(vx: int, vy: int, vz: int) -> bmesh.types.BMVert:
            key = (vx, vy, vz)
            v = vcache.get(key)
            if v is None:
                v = bm.verts.new((float(vx), float(vy), float(vz)))
                vcache[key] = v
            return v

        # 6 neighbor directions + outward quad corner offsets
        face_specs = (
            ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))),
            ((-1, 0, 0), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1))),
            ((0, 1, 0), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1))),
            ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1))),
            ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))),
            ((0, 0, -1), ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))),
        )

        for (ix, iy, iz), mkey in shaded.items():
            m_i = mat_idx[mkey]
            for (dx, dy, dz), corners in face_specs:
                if (ix + dx, iy + dy, iz + dz) not in shaded:
                    verts = tuple(gv(ix + cx, iy + cy, iz + cz) for cx, cy, cz in corners)
                    f = bm.faces.new(verts)
                    f.material_index = m_i

        obj = stud_pro_kit.finalize_bmesh_object(col, name, bm, mats, location=location)
        tris = len(obj.data.polygons) * 2
        if tris >= 19500:
            raise RuntimeError(f"{name} reached {tris} tris (>= 19500 threshold)")
        return obj


# ---------------------------------------------------------------------------
# The 4 Calven Oak Tree Pack Archetypes (-X = Left, +X = Right)
# ---------------------------------------------------------------------------

def build_oak_01_asymmetric(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    """1. Calven Top-Left redesigned: multi-directional flared roots, S-curved trunk, curved boughs & rounded-asymmetric canopy."""
    vt = VoxelTreeBuilder(seed=108)

    # Multi-directional splayed roots gripping the ground in 5 asymmetric directions (Z=0..4.4)
    vt.draw_segment((-4.6, -0.4, 0.0), (-2.4, -0.2, 1.4), 0.72, 1.10)
    vt.draw_segment((-2.4, -0.2, 1.4), (-0.8, 0.0, 4.4), 1.10, 1.25)

    vt.draw_segment((3.8, -0.6, 0.0), (1.6, -0.3, 1.2), 0.65, 1.00)
    vt.draw_segment((1.6, -0.3, 1.2), (0.5, -0.1, 3.6), 1.00, 1.15)

    vt.draw_segment((-2.2, -3.8, 0.0), (-0.7, -1.5, 1.5), 0.62, 0.95)
    vt.draw_segment((-0.7, -1.5, 1.5), (-0.2, -0.4, 3.8), 0.95, 1.05)

    vt.draw_segment((-2.6, 3.6, 0.0), (-0.8, 1.6, 1.5), 0.62, 0.95)
    vt.draw_segment((-0.8, 1.6, 1.5), (-0.2, 0.4, 4.0), 0.95, 1.05)

    vt.draw_segment((2.4, 3.2, 0.0), (0.9, 1.3, 1.3), 0.58, 0.88)
    vt.draw_segment((0.9, 1.3, 1.3), (0.3, 0.3, 3.2), 0.88, 0.98)

    # Subtle S-curved organic trunk (Z=0..15.8) + vertical buttress rib
    vt.draw_segment((0.0, 0.0, 0.0), (-0.6, 0.2, 5.2), 1.80, 1.48)
    vt.draw_segment((-0.6, 0.2, 5.2), (0.2, -0.2, 10.6), 1.48, 1.32)
    vt.draw_segment((0.2, -0.2, 10.6), (1.1, 0.1, 15.8), 1.32, 1.08)
    vt.draw_segment((-0.9, -0.6, 0.0), (-1.0, -0.3, 5.6), 1.05, 0.85)
    vt.draw_segment((-1.0, -0.3, 5.6), (-0.4, -0.3, 9.8), 0.85, 0.65)

    # Curved multi-segment boughs & Y-forks clearly visible beneath canopy
    vt.draw_segment((0.0, 0.0, 9.8), (-4.8, 0.3, 11.8), 1.05, 0.82)
    vt.draw_segment((-4.8, 0.3, 11.8), (-9.6, 0.6, 15.0), 0.82, 0.62)
    vt.draw_segment((-4.8, 0.3, 11.8), (-8.0, -3.6, 14.4), 0.72, 0.56)
    vt.draw_segment((-4.2, 0.3, 11.6), (-6.2, 3.4, 16.8), 0.70, 0.56)

    vt.draw_segment((0.7, -0.1, 12.6), (5.4, -0.5, 15.2), 0.98, 0.76)
    vt.draw_segment((5.4, -0.5, 15.2), (11.2, -0.8, 18.6), 0.76, 0.58)
    vt.draw_segment((4.6, -0.3, 14.8), (6.8, 3.6, 18.2), 0.68, 0.55)

    vt.draw_segment((0.4, -0.2, 11.8), (-1.0, -5.2, 15.4), 0.86, 0.66)
    vt.draw_segment((-1.0, -5.2, 15.4), (-1.6, -7.8, 17.6), 0.66, 0.54)
    vt.draw_segment((0.5, 0.2, 12.8), (0.6, 5.4, 16.4), 0.86, 0.66)
    vt.draw_segment((0.6, 5.4, 16.4), (0.2, 8.0, 18.6), 0.66, 0.54)

    # Upper crown leaders
    vt.draw_segment((1.1, 0.1, 15.8), (2.2, -0.4, 24.8), 0.98, 0.66)
    vt.draw_segment((1.1, 0.1, 15.8), (-2.6, 0.8, 24.0), 0.88, 0.62)
    vt.draw_segment((1.8, -0.2, 19.2), (6.8, -1.4, 23.8), 0.72, 0.56)

    # Expanded fuller rounded-asymmetric foliage clusters matching reference
    lower_left_lobes = [
        ((-11.0, 0.5, 16.4), 5.3, 4.8, 3.2),
        ((-8.2, -3.6, 15.8), 4.6, 4.4, 2.9),
        ((-6.6, 3.8, 18.2), 4.8, 4.4, 3.1),
    ]
    for center, rx, ry, rz in lower_left_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.73, dangling_chance=0.30)

    mid_lobes = [
        ((-5.4, 0.4, 21.8), 5.4, 5.0, 3.8),
        ((10.6, -0.8, 19.2), 5.4, 5.0, 3.7),
        ((7.2, 3.6, 20.4), 4.8, 4.6, 3.3),
        ((6.8, -2.6, 23.6), 5.0, 4.6, 3.6),
        ((-1.4, -7.4, 19.4), 4.9, 4.6, 3.3),
        ((0.6, 7.6, 20.2), 5.0, 4.6, 3.4),
        ((0.8, 0.0, 22.4), 5.6, 5.4, 3.8),
    ]
    for center, rx, ry, rz in mid_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.77, dangling_chance=0.24)

    upper_lobes = [
        ((2.0, -0.4, 28.4), 5.6, 5.2, 4.1),
        ((-2.8, 0.6, 26.8), 5.2, 4.8, 3.7),
        ((0.6, 3.6, 26.2), 4.8, 4.5, 3.4),
        ((0.2, -3.8, 25.8), 4.8, 4.5, 3.4),
    ]
    for center, rx, ry, rz in upper_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.80, dangling_chance=0.18)

    return vt.build_mesh_from_voxels(col, "SM_OakTree_01_Asymmetric", mats, mat_idx, location)


def build_oak_02_umbrella(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    """2. Calven Top-Right upgraded: 5-root flare, tall S-curved trunk, curved boughs & undulating umbrella dome."""
    vt = VoxelTreeBuilder(seed=208)

    # 5 multi-directional 2-segment flared roots (Z=0..4.5)
    vt.draw_segment((-5.2, 0.4, 0.0), (-2.4, 0.2, 1.4), 0.68, 1.08)
    vt.draw_segment((-2.4, 0.2, 1.4), (-0.8, 0.1, 4.4), 1.08, 1.25)

    vt.draw_segment((5.0, -0.5, 0.0), (2.2, -0.2, 1.4), 0.68, 1.06)
    vt.draw_segment((2.2, -0.2, 1.4), (0.7, -0.1, 4.2), 1.06, 1.22)

    vt.draw_segment((-0.6, 4.8, 0.0), (-0.3, 2.0, 1.4), 0.64, 1.00)
    vt.draw_segment((-0.3, 2.0, 1.4), (-0.1, 0.5, 4.0), 1.00, 1.12)

    vt.draw_segment((0.5, -4.8, 0.0), (0.3, -2.0, 1.4), 0.64, 1.00)
    vt.draw_segment((0.3, -2.0, 1.4), (0.1, -0.5, 4.0), 1.00, 1.12)

    vt.draw_segment((-3.2, -3.2, 0.0), (-1.2, -1.2, 1.3), 0.58, 0.90)
    vt.draw_segment((-1.2, -1.2, 1.3), (-0.4, -0.4, 3.6), 0.90, 1.00)

    # Tall subtle S-curved trunk (Z=0..19.5) + buttress rib + angled natural bark stub
    vt.draw_segment((0.0, 0.0, 0.0), (0.5, -0.2, 6.5), 1.85, 1.50)
    vt.draw_segment((0.5, -0.2, 6.5), (-0.4, 0.2, 13.5), 1.50, 1.32)
    vt.draw_segment((-0.4, 0.2, 13.5), (0.2, 0.0, 19.5), 1.32, 1.12)
    vt.draw_segment((0.9, -0.7, 0.0), (0.8, -0.4, 7.2), 1.05, 0.80)
    vt.draw_segment((0.8, -0.4, 7.2), (0.2, -0.2, 12.2), 0.80, 0.62)
    vt.draw_segment((-0.5, 0.1, 10.6), (-3.6, 0.4, 12.4), 0.68, 0.48)

    # Curved 2-segment umbrella boughs & Y-forks + upper dome leaders (Z=17.8..34.0)
    boughs = [
        ((-0.1, 0.0, 17.8), (-7.4, 0.4, 21.8), 1.12, 0.82),
        ((-7.4, 0.4, 21.8), (-15.2, 0.6, 25.2), 0.82, 0.60),
        ((-7.4, 0.4, 21.8), (-11.2, -5.2, 25.0), 0.72, 0.56),
        ((-6.8, 0.3, 21.5), (-10.0, 5.6, 25.4), 0.72, 0.56),
        ((0.3, 0.0, 18.2), (7.6, -0.4, 22.0), 1.12, 0.82),
        ((7.6, -0.4, 22.0), (15.4, -0.6, 25.0), 0.82, 0.60),
        ((7.6, -0.4, 22.0), (11.2, 5.2, 25.2), 0.72, 0.56),
        ((7.0, -0.3, 21.7), (10.2, -5.4, 25.0), 0.72, 0.56),
        ((0.1, -0.2, 18.4), (-0.6, -6.6, 22.2), 0.98, 0.74),
        ((-0.6, -6.6, 22.2), (-1.0, -12.6, 25.0), 0.74, 0.58),
        ((0.1, 0.2, 18.6), (0.6, 6.8, 22.4), 0.98, 0.74),
        ((0.6, 6.8, 22.4), (0.8, 12.8, 25.2), 0.74, 0.58),
        ((0.2, 0.0, 19.2), (-0.8, 0.2, 34.0), 1.04, 0.68),
        ((0.0, 0.0, 24.5), (-5.8, 0.4, 31.8), 0.84, 0.60),
        ((0.0, 0.0, 24.5), (5.6, -0.5, 31.4), 0.84, 0.60),
    ]
    for p0, p1, r0, r1 in boughs:
        vt.draw_segment(p0, p1, r0, r1)

    # Tall & wide arching umbrella dome (Z=22..43)
    outer_lobes = [
        ((-15.0, 0.5, 25.8), 5.4, 5.0, 3.4),
        ((15.2, -0.5, 25.6), 5.4, 5.0, 3.4),
        ((-10.8, -5.4, 26.2), 5.2, 4.8, 3.5),
        ((-9.8, 5.8, 26.4), 5.2, 4.8, 3.5),
        ((10.8, 5.4, 26.2), 5.2, 4.8, 3.5),
        ((9.8, -5.6, 26.0), 5.2, 4.8, 3.5),
        ((-1.0, -12.4, 26.0), 5.4, 5.0, 3.4),
        ((0.8, 12.6, 26.2), 5.4, 5.0, 3.4),
    ]
    for center, rx, ry, rz in outer_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.77, dangling_chance=0.26)

    mid_upper_lobes = [
        ((-8.4, 0.3, 30.8), 6.0, 5.6, 4.4),
        ((8.6, -0.3, 30.4), 6.0, 5.6, 4.4),
        ((0.0, 7.2, 30.6), 5.6, 5.2, 4.2),
        ((0.0, -7.2, 30.4), 5.6, 5.2, 4.2),
        ((0.0, 0.0, 31.6), 7.0, 6.6, 4.8),
        ((-1.2, 0.2, 37.6), 6.4, 5.8, 4.8),
        ((4.2, -0.6, 35.8), 5.6, 5.2, 4.2),
        ((-5.8, 0.4, 34.8), 5.4, 5.0, 4.0),
    ]
    for center, rx, ry, rz in mid_upper_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.82, dangling_chance=0.18)

    return vt.build_mesh_from_voxels(col, "SM_OakTree_02_Umbrella", mats, mat_idx, location)


def build_oak_03_spreading(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    """3. Calven Bottom-Left upgraded: much taller gnarled S-curved trunk + sweeping wide canopy high above ground."""
    vt = VoxelTreeBuilder(seed=308)

    # 5 robust 2-segment flared roots (Z=0..4.8)
    vt.draw_segment((-5.4, 0.6, 0.0), (-2.6, 0.3, 1.6), 0.75, 1.18)
    vt.draw_segment((-2.6, 0.3, 1.6), (-1.0, 0.1, 4.8), 1.18, 1.38)

    vt.draw_segment((4.8, -0.6, 0.0), (2.2, -0.3, 1.5), 0.72, 1.12)
    vt.draw_segment((2.2, -0.3, 1.5), (0.8, -0.1, 4.4), 1.12, 1.30)

    vt.draw_segment((-1.6, -4.6, 0.0), (-0.8, -2.0, 1.5), 0.68, 1.05)
    vt.draw_segment((-0.8, -2.0, 1.5), (-0.3, -0.5, 4.2), 1.05, 1.18)

    vt.draw_segment((-1.2, 4.8, 0.0), (-0.5, 2.1, 1.5), 0.68, 1.05)
    vt.draw_segment((-0.5, 2.1, 1.5), (-0.2, 0.5, 4.2), 1.05, 1.18)

    vt.draw_segment((3.0, 3.4, 0.0), (1.2, 1.4, 1.4), 0.64, 0.96)
    vt.draw_segment((1.2, 1.4, 1.4), (0.4, 0.4, 3.8), 0.96, 1.10)

    # Tall gnarled leaning S-curved trunk (Z=0..14.8, ~2x taller) + dual ribs
    vt.draw_segment((0.0, 0.0, 0.0), (-1.1, 0.2, 5.2), 2.10, 1.72)
    vt.draw_segment((-1.1, 0.2, 5.2), (-0.2, -0.2, 10.4), 1.72, 1.52)
    vt.draw_segment((-0.2, -0.2, 10.4), (0.8, 0.1, 14.8), 1.52, 1.28)
    vt.draw_segment((-1.5, -0.7, 0.0), (-1.6, -0.4, 5.8), 1.15, 0.88)
    vt.draw_segment((-1.6, -0.4, 5.8), (-0.8, -0.3, 10.2), 0.88, 0.68)
    vt.draw_segment((1.2, 0.7, 0.0), (0.6, 0.5, 6.0), 1.05, 0.78)

    # 6 thick 2-segment curved wide-spreading boughs + tall crown leaders (Z=13.4..28.8)
    boughs = [
        ((0.0, 0.0, 13.4), (-7.6, 0.4, 16.6), 1.25, 0.90),
        ((-7.6, 0.4, 16.6), (-15.6, 0.7, 20.0), 0.90, 0.65),
        ((-7.6, 0.4, 16.6), (-11.4, -5.6, 20.4), 0.82, 0.60),
        ((-7.0, 0.4, 16.4), (-10.6, 5.8, 20.8), 0.82, 0.60),
        ((0.8, 0.0, 13.8), (8.2, -0.4, 16.8), 1.25, 0.90),
        ((8.2, -0.4, 16.8), (16.0, -0.6, 20.2), 0.90, 0.65),
        ((8.2, -0.4, 16.8), (11.6, 5.6, 20.6), 0.82, 0.60),
        ((7.6, -0.3, 16.6), (10.8, -5.6, 20.2), 0.82, 0.60),
        ((0.4, -0.3, 14.0), (-0.4, -6.8, 17.4), 1.08, 0.80),
        ((-0.4, -6.8, 17.4), (-0.8, -12.6, 20.4), 0.80, 0.60),
        ((0.4, 0.3, 14.2), (0.6, 7.0, 17.6), 1.08, 0.80),
        ((0.6, 7.0, 17.6), (0.8, 12.8, 20.6), 0.80, 0.60),
        ((0.8, 0.1, 14.8), (-2.4, 0.5, 28.8), 1.08, 0.68),
        ((0.8, 0.1, 14.8), (3.2, -0.5, 28.2), 1.04, 0.66),
    ]
    for p0, p1, r0, r1 in boughs:
        vt.draw_segment(p0, p1, r0, r1)

    # Broad lush rounded oak dome (Z=17..38)
    outer_lobes = [
        ((-15.4, 0.6, 21.0), 5.5, 5.0, 3.6),
        ((15.8, -0.5, 21.2), 5.5, 5.0, 3.6),
        ((-11.2, -5.6, 21.8), 5.3, 5.0, 3.6),
        ((-10.4, 5.8, 22.0), 5.3, 5.0, 3.6),
        ((11.4, 5.6, 21.8), 5.3, 5.0, 3.6),
        ((10.6, -5.6, 21.6), 5.3, 5.0, 3.6),
        ((-0.8, -12.4, 21.6), 5.4, 5.0, 3.6),
        ((0.8, 12.6, 21.8), 5.4, 5.0, 3.6),
    ]
    for center, rx, ry, rz in outer_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.77, dangling_chance=0.25)

    mid_upper_lobes = [
        ((-9.0, 0.3, 26.4), 6.2, 5.8, 4.6),
        ((9.2, -0.3, 26.2), 6.2, 5.8, 4.6),
        ((0.0, 7.4, 26.4), 5.8, 5.4, 4.4),
        ((0.0, -7.4, 26.2), 5.8, 5.4, 4.4),
        ((0.0, 0.0, 27.6), 7.2, 6.8, 5.0),
        ((-2.0, 0.4, 32.8), 6.6, 6.0, 4.8),
        ((4.2, -0.6, 31.8), 5.8, 5.4, 4.4),
        ((-6.4, 0.2, 30.2), 5.4, 5.0, 4.0),
    ]
    for center, rx, ry, rz in mid_upper_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.82, dangling_chance=0.18)

    return vt.build_mesh_from_voxels(col, "SM_OakTree_03_Spreading", mats, mat_idx, location)


def build_oak_04_grand(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    """4. Calven Bottom-Right upgraded: 6 monumental roots, tall gnarled S-curved trunk, sculpted grand crown."""
    vt = VoxelTreeBuilder(seed=408)

    # 6 monumental 2-segment flared roots (Z=0..5.4)
    roots = [
        ((-6.0, 0.6, 0.0), (-2.8, 0.3, 1.8), 0.82, 1.28),
        ((-2.8, 0.3, 1.8), (-1.1, 0.1, 5.4), 1.28, 1.45),
        ((6.0, -0.8, 0.0), (2.8, -0.4, 1.8), 0.82, 1.28),
        ((2.8, -0.4, 1.8), (1.1, -0.2, 5.2), 1.28, 1.45),
        ((0.5, 5.8, 0.0), (0.3, 2.6, 1.7), 0.78, 1.22),
        ((0.3, 2.6, 1.7), (0.1, 0.7, 5.0), 1.22, 1.38),
        ((-0.6, -5.6, 0.0), (-0.3, -2.5, 1.7), 0.78, 1.22),
        ((-0.3, -2.5, 1.7), (-0.1, -0.7, 5.0), 1.22, 1.38),
        ((-4.0, -4.0, 0.0), (-1.6, -1.6, 1.5), 0.72, 1.12),
        ((-1.6, -1.6, 1.5), (-0.6, -0.6, 4.4), 1.12, 1.25),
        ((4.0, 3.8, 0.0), (1.6, 1.5, 1.5), 0.72, 1.12),
        ((1.6, 1.5, 1.5), (0.6, 0.5, 4.4), 1.12, 1.25),
    ]
    for p0, p1, r0, r1 in roots:
        vt.draw_segment(p0, p1, r0, r1)

    # Tall gnarled S-curved monumental trunk (Z=0..19.5) + twisted ribs + angled low bark stub
    vt.draw_segment((0.0, 0.0, 0.0), (0.6, -0.3, 6.8), 2.35, 1.95)
    vt.draw_segment((0.6, -0.3, 6.8), (-0.4, 0.2, 13.4), 1.95, 1.72)
    vt.draw_segment((-0.4, 0.2, 13.4), (0.4, -0.1, 19.5), 1.72, 1.42)
    vt.draw_segment((-1.6, -1.0, 0.0), (-1.3, -0.8, 7.6), 1.25, 0.92)
    vt.draw_segment((-1.3, -0.8, 7.6), (-0.9, -0.4, 13.6), 0.92, 0.72)
    vt.draw_segment((1.6, 1.0, 0.0), (1.4, 0.7, 8.2), 1.25, 0.92)
    vt.draw_segment((1.4, 0.7, 8.2), (0.8, 0.4, 14.2), 0.92, 0.72)
    vt.draw_segment((-1.4, -0.4, 8.6), (-4.2, -0.8, 10.6), 0.72, 0.50)

    # Heavy 2-segment curved boughs, twin towering leaders & upper shoulder arms (Z=17.4..40.5)
    boughs = [
        ((-0.4, 0.1, 17.4), (-7.4, 0.4, 21.8), 1.32, 0.92),
        ((-7.4, 0.4, 21.8), (-14.6, 0.6, 26.0), 0.92, 0.66),
        ((-7.4, 0.4, 21.8), (-10.8, -6.0, 26.2), 0.85, 0.62),
        ((-6.8, 0.4, 21.6), (-10.2, 6.2, 26.8), 0.85, 0.62),
        ((0.5, -0.1, 18.0), (7.6, -0.4, 22.2), 1.32, 0.92),
        ((7.6, -0.4, 22.2), (14.8, -0.6, 26.2), 0.92, 0.66),
        ((7.6, -0.4, 22.2), (11.0, 6.0, 26.4), 0.85, 0.62),
        ((7.0, -0.3, 22.0), (10.4, -6.2, 26.2), 0.85, 0.62),
        ((0.1, -0.4, 18.4), (-0.5, -6.6, 22.6), 1.15, 0.84),
        ((-0.5, -6.6, 22.6), (-0.8, -12.4, 26.4), 0.84, 0.62),
        ((0.1, 0.4, 18.6), (0.6, 6.8, 22.8), 1.15, 0.84),
        ((0.6, 6.8, 22.8), (0.8, 12.6, 26.6), 0.84, 0.62),
        ((0.4, -0.1, 19.5), (-2.4, 0.5, 40.5), 1.28, 0.78),
        ((0.4, -0.1, 19.5), (3.6, -0.7, 38.5), 1.18, 0.74),
        ((-1.2, 0.3, 30.0), (-9.6, 0.4, 34.8), 0.94, 0.64),
        ((1.8, -0.4, 29.5), (9.8, -0.4, 34.2), 0.94, 0.64),
    ]
    for p0, p1, r0, r1 in boughs:
        vt.draw_segment(p0, p1, r0, r1)

    # Monumental soaring 3-tier billowing cloud crown (Z=22..53)
    lower_lobes = [
        ((-14.2, 0.5, 26.8), 5.6, 5.2, 4.0),
        ((14.4, -0.5, 27.0), 5.6, 5.2, 4.0),
        ((-10.4, -6.0, 27.6), 5.4, 5.0, 4.0),
        ((-9.8, 6.2, 28.2), 5.4, 5.0, 4.0),
        ((10.6, 6.0, 27.8), 5.4, 5.0, 4.0),
        ((10.0, -6.2, 27.6), 5.4, 5.0, 4.0),
        ((-0.8, -12.0, 27.6), 5.4, 5.0, 4.0),
        ((0.8, 12.2, 27.8), 5.4, 5.0, 4.0),
    ]
    for center, rx, ry, rz in lower_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.80, dangling_chance=0.22)

    mid_upper_lobes = [
        ((-9.8, 0.5, 35.2), 6.4, 5.8, 5.2),
        ((10.0, -0.5, 34.6), 6.2, 5.6, 5.0),
        ((0.2, 8.2, 34.8), 6.0, 5.6, 4.8),
        ((-0.4, -8.2, 34.6), 6.0, 5.6, 4.8),
        ((0.0, 0.0, 36.2), 7.6, 7.2, 5.6),
        ((-1.4, 0.4, 45.6), 6.6, 6.2, 5.6),
        ((4.2, -0.8, 42.4), 5.6, 5.2, 4.6),
        ((-5.4, 0.6, 42.0), 5.4, 5.0, 4.4),
    ]
    for center, rx, ry, rz in mid_upper_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.85, dangling_chance=0.14)

    return vt.build_mesh_from_voxels(col, "SM_OakTree_04_Grand", mats, mat_idx, location)


def build_oak_05_tiered_ancient(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    """Tree 5 upgraded: 6 flared roots, raised gnarled S-curved trunk, raised 3-tier shelves & bark windows."""
    vt = VoxelTreeBuilder(seed=508)

    # 6 sculpted 2-segment flared roots (Z=0..4.8)
    vt.draw_segment((-5.6, -1.0, 0.0), (-2.6, -0.5, 1.6), 0.78, 1.20)
    vt.draw_segment((-2.6, -0.5, 1.6), (-1.0, -0.2, 4.8), 1.20, 1.38)

    vt.draw_segment((5.4, -0.8, 0.0), (2.5, -0.4, 1.6), 0.78, 1.18)
    vt.draw_segment((2.5, -0.4, 1.6), (0.9, -0.1, 4.6), 1.18, 1.36)

    vt.draw_segment((-1.0, 5.4, 0.0), (-0.5, 2.4, 1.5), 0.74, 1.12)
    vt.draw_segment((-0.5, 2.4, 1.5), (-0.2, 0.6, 4.4), 1.12, 1.28)

    vt.draw_segment((1.2, -5.2, 0.0), (0.5, -2.3, 1.5), 0.74, 1.12)
    vt.draw_segment((0.5, -2.3, 1.5), (0.2, -0.6, 4.4), 1.12, 1.28)

    vt.draw_segment((-3.8, 3.8, 0.0), (-1.5, 1.6, 1.4), 0.68, 1.04)
    vt.draw_segment((-1.5, 1.6, 1.4), (-0.5, 0.5, 4.0), 1.04, 1.18)

    vt.draw_segment((4.0, 3.6, 0.0), (1.6, 1.4, 1.4), 0.68, 1.04)
    vt.draw_segment((1.6, 1.4, 1.4), (0.5, 0.4, 4.0), 1.04, 1.18)

    # Tall gnarled S-curved trunk (Z=0..35.5) + twisted buttress ribs
    vt.draw_segment((0.0, 0.0, 0.0), (-0.7, 0.2, 7.8), 2.18, 1.82)
    vt.draw_segment((-0.7, 0.2, 7.8), (0.4, -0.2, 17.5), 1.82, 1.56)
    vt.draw_segment((0.4, -0.2, 17.5), (-0.5, 0.2, 27.5), 1.56, 1.32)
    vt.draw_segment((-0.5, 0.2, 27.5), (0.2, 0.0, 35.5), 1.32, 1.04)

    vt.draw_segment((-1.3, -0.8, 0.0), (-1.2, -0.5, 8.2), 1.15, 0.85)
    vt.draw_segment((-1.2, -0.5, 8.2), (-0.4, -0.4, 14.8), 0.85, 0.65)
    vt.draw_segment((1.3, 0.8, 0.0), (1.1, 0.5, 9.0), 1.15, 0.85)
    vt.draw_segment((1.1, 0.5, 9.0), (0.6, 0.3, 15.6), 0.85, 0.65)

    # Tier 1: Wider, thicker dramatic low-left branch shelf (Z=11.4..14.6)
    vt.draw_segment((-0.2, 0.0, 11.4), (-7.8, 0.3, 12.8), 1.18, 0.86)
    vt.draw_segment((-7.8, 0.3, 12.8), (-14.6, 0.5, 14.4), 0.86, 0.64)
    vt.draw_segment((-5.8, 0.2, 12.4), (-9.4, -5.0, 14.2), 0.84, 0.60)
    vt.draw_segment((-5.8, 0.2, 12.4), (-9.2, 5.0, 14.2), 0.84, 0.60)

    # Tier 2: Raised & fuller sweeping mid-left & mid-right boughs with open bark windows
    vt.draw_segment((0.1, 0.0, 21.4), (-7.6, 0.4, 24.0), 1.18, 0.86)
    vt.draw_segment((-7.6, 0.4, 24.0), (-14.8, 0.6, 26.4), 0.86, 0.65)
    vt.draw_segment((0.4, -0.2, 19.6), (8.4, -0.3, 21.8), 1.22, 0.88)
    vt.draw_segment((8.4, -0.3, 21.8), (15.4, -0.5, 23.8), 0.88, 0.66)
    vt.draw_segment((5.6, -0.3, 21.0), (8.8, -6.2, 23.2), 0.86, 0.62)
    vt.draw_segment((5.6, 0.2, 21.4), (8.6, 6.4, 24.4), 0.86, 0.62)
    vt.draw_segment((0.0, -0.3, 21.8), (-2.6, -7.0, 24.8), 0.88, 0.64)
    vt.draw_segment((0.0, 0.3, 22.0), (-2.4, 7.2, 25.0), 0.88, 0.64)

    # Tier 3: Large billowing upper crown boughs radiating from Z=32.0..35.5
    vt.draw_segment((-0.2, 0.1, 32.4), (-8.4, 0.2, 37.8), 1.04, 0.68)
    vt.draw_segment((0.1, 0.0, 32.0), (8.2, -0.2, 37.0), 1.04, 0.68)
    vt.draw_segment((0.0, 0.1, 32.8), (0.2, 8.2, 37.6), 1.00, 0.66)
    vt.draw_segment((0.0, -0.1, 32.6), (-0.2, -8.2, 37.2), 1.00, 0.66)

    # Tier 1 wider, thicker low-left foliage shelf
    tier1_lobes = [
        ((-13.4, 0.3, 14.6), 5.6, 5.0, 3.1),
        ((-8.2, -3.6, 14.8), 5.2, 4.8, 3.0),
        ((-8.0, 3.8, 14.6), 5.2, 4.8, 3.0),
        ((-15.0, -1.0, 13.8), 4.8, 4.6, 2.8),
    ]
    for center, rx, ry, rz in tier1_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.78, dangling_chance=0.28)

    # Tier 2 fuller sweeping horizontal mid clouds keeping open trunk windows
    tier2_lobes = [
        ((-13.6, 0.5, 27.0), 5.8, 5.2, 3.7),
        ((-8.2, -5.2, 26.2), 5.4, 5.0, 3.6),
        ((-8.0, 5.6, 26.4), 5.4, 5.0, 3.6),
        ((14.2, -0.4, 24.4), 6.0, 5.4, 3.9),
        ((15.0, -0.5, 20.6), 4.8, 4.8, 3.2),
        ((8.4, -6.0, 24.0), 5.4, 5.0, 3.5),
        ((8.2, 6.2, 25.2), 5.4, 5.0, 3.6),
        ((4.8, -0.2, 26.4), 5.2, 5.0, 3.5),
        ((-3.0, -6.8, 25.8), 4.8, 4.6, 3.4),
        ((-2.8, 7.0, 26.0), 4.8, 4.6, 3.4),
    ]
    for center, rx, ry, rz in tier2_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.81, dangling_chance=0.20)

    # Tier 3 large billowing upper crown dome (Z=34..47)
    tier3_lobes = [
        ((-0.6, 0.0, 42.6), 6.6, 6.0, 4.6),
        ((-7.8, 0.3, 39.0), 5.8, 5.4, 4.0),
        ((7.6, -0.3, 38.2), 5.8, 5.4, 3.9),
        ((0.2, 7.6, 38.6), 5.4, 5.2, 3.9),
        ((-0.2, -7.6, 38.2), 5.4, 5.2, 3.9),
    ]
    for center, rx, ry, rz in tier3_lobes:
        vt.add_leaf_lobe(center, rx, ry, rz, edge_keep=0.84, dangling_chance=0.16)

    return vt.build_mesh_from_voxels(col, "SM_OakTree_05_TieredAncient", mats, mat_idx, location)


# ---------------------------------------------------------------------------
# Isolated Showcase Platform & R6 Dummy (1 Connected Mesh Each)
# ---------------------------------------------------------------------------

def _build_showcase_plinth(col: bpy.types.Collection, mats: list[bpy.types.Material], idx: dict[str, int]) -> bpy.types.Object:
    bm = bmesh.new()
    # Neutral light studio floor (X=[870, 1154], Y=[70, 175], Z=[-4, 0])
    stud_pro_kit._add_box(bm, 870.0, 1154.0, 70.0, 175.0, -4.0, 0.0, mat_idx=idx["plinth_light"])
    # Subtle back studio wall for crisp silhouette contrast (Y=[171, 175], Z=[-0.5, 58])
    stud_pro_kit._add_box(bm, 870.2, 1153.8, 171.0, 175.0, -0.5, 58.0, mat_idx=idx["plinth_trim"])
    return stud_pro_kit.finalize_bmesh_object(col, "SM_Showcase_OakPlatform", bm, mats)


def _build_r6_scale_dummy(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    idx: dict[str, int],
    location: tuple[float, float, float],
) -> bpy.types.Object:
    """Exact 5-stud R6 scale dummy (1 connected mesh, zero z-fighting)."""
    bm = bmesh.new()
    # Legs (2x2x2 studs each: left [-1..0], right [0..1] slightly overlapped into torso)
    stud_pro_kit._add_box(bm, -0.98, -0.02, -0.48, 0.48, 0.0, 2.08, idx["r6_legs"])
    stud_pro_kit._add_box(bm, 0.02, 0.98, -0.49, 0.49, 0.02, 2.10, idx["r6_legs"])
    # Torso (2x1x2 studs: Z=2..4)
    stud_pro_kit._add_box(bm, -1.0, 1.0, -0.52, 0.52, 1.98, 4.02, idx["r6_torso"])
    # Arms (1x1x2 studs each overlapping torso)
    stud_pro_kit._add_box(bm, -1.96, -0.92, -0.47, 0.47, 2.02, 3.96, idx["r6_skin"])
    stud_pro_kit._add_box(bm, 0.92, 1.96, -0.46, 0.46, 2.04, 3.94, idx["r6_skin"])
    # Head (1x1x1 stud centered on top, reaching exact Z=5.0)
    stud_pro_kit._add_box(bm, -0.55, 0.55, -0.55, 0.55, 3.95, 5.00, idx["r6_skin"])
    return stud_pro_kit.finalize_bmesh_object(col, "SM_Showcase_R6Ref", bm, mats, location=location)


def build_oak_showcase() -> dict[str, object]:
    """Rebuild COL_Showcase_OakTrees next to the map without touching other collections."""
    col = exp._reset_collection(COL_SHOWCASE)
    oak_mats, oak_idx = _create_oak_materials()
    studio_mats, studio_idx = _create_studio_materials()

    _build_showcase_plinth(col, studio_mats, studio_idx)
    _build_r6_scale_dummy(col, studio_mats, studio_idx, location=(928.0, 102.0, 0.0))

    t1 = build_oak_01_asymmetric(col, oak_mats, oak_idx, location=(902.0, 120.0, 0.0))
    t2 = build_oak_02_umbrella(col, oak_mats, oak_idx, location=(954.0, 120.0, 0.0))
    t3 = build_oak_03_spreading(col, oak_mats, oak_idx, location=(1010.0, 120.0, 0.0))
    t4 = build_oak_04_grand(col, oak_mats, oak_idx, location=(1064.0, 120.0, 0.0))
    t5 = build_oak_05_tiered_ancient(col, oak_mats, oak_idx, location=(1120.0, 120.0, 0.0))

    trees = (t1, t2, t3, t4, t5)
    tris_by_tree = {ob.name: len(ob.data.polygons) * 2 for ob in trees}
    total_tris = sum(len(o.data.polygons) * 2 for o in col.objects if o.type == "MESH")
    anim_summary = animate_oak_trees.animate_all_oak_trees()
    return {
        "objects": len(col.objects),
        "total_tris": total_tris,
        "tris_by_tree": tris_by_tree,
        "wind_anim": {
            "animated_trees": anim_summary["animated_trees"],
            "drifting_leaves": anim_summary["drifting_leaves"],
            "fps": anim_summary["fps"],
            "frames": anim_summary["frames"],
        },
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Build 4 Calven Oak Tree Pack variations in Stud style")
    p.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    summary = build_oak_showcase()
    print(f"BUILT_OAK_SHOWCASE={summary}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
