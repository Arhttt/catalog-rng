"""Build dramatic Stud-style cliff mountains around mapa_arthur_studs.blend.

Implements the stud-world-art-modeling architecture:
- 11 interlocking vertical Stud cliff sections wrapping East, SE, South, SW, and West
  (sheer monolith pillars + recessed canyon coves + broad foreground overlooks).
- Thick overhanging green grass caps, jagged dripping grass teeth, hanging vines,
  and embedded gray cliff stones.
- Hero South cascading Stud waterfall (SM_Mtn_Waterfall) with foam splash basins.
- Foliage & storytelling props from stud_pro_kit.py (Bonsai stud-plate trees,
  stepped pines, compound 3-tone rocks, berry bushes, mushrooms & flowers).

Usage (headless):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ^
    assets/blend/map/mapa_arthur_studs.blend --python-exit-code 1 ^
    -P assets/scripts/build_mountains_studs.py -- --save assets/blend/map/mapa_arthur_studs.blend
"""

from __future__ import annotations

import argparse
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

import expand_mapa_arthur_studs as exp
import stud_pro_kit

COL_MOUNTAINS = "COL_Map_Mountains_Studs"

# Protected playable interior + North beach (never overlap).
SAFE_X_MIN = -338.0
SAFE_X_MAX = 518.0
SAFE_Y_MIN = -638.0
SAFE_Y_MAX = 480.0


def _assert_outside_safe_zone(x0: float, x1: float, y0: float, y1: float, label: str) -> None:
    if (x1 > SAFE_X_MIN and x0 < SAFE_X_MAX) and (y1 > SAFE_Y_MIN and y0 < SAFE_Y_MAX):
        raise ValueError(
            f"{label} overlaps protected inner zone [{SAFE_X_MIN},{SAFE_X_MAX}] x [{SAFE_Y_MIN},{SAFE_Y_MAX}]: "
            f"x=[{x0:.2f},{x1:.2f}], y=[{y0:.2f},{y1:.2f}]"
        )


def _create_cliff_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = [
        ("earth", "M_StudCliff_Earth", "6E4F3A", 0.72),
        ("earth_dark", "M_StudCliff_EarthDark", "523928", 0.76),
        ("earth_warm", "M_StudCliff_EarthWarm", "7F5E45", 0.70),
        ("grass", "M_StudCliff_Grass", "67A853", 0.56),
        ("grass_bright", "M_StudCliff_GrassBright", "7DC264", 0.52),
        ("grass_dark", "M_StudCliff_GrassDark", "4A823B", 0.58),
        ("slate_light", "M_StudCliff_SlateLight", "8E959E", 0.62),
        ("slate_mid", "M_StudCliff_SlateMid", "69707A", 0.66),
        ("slate_dark", "M_StudCliff_SlateDark", "4D545E", 0.70),
        ("water_blue", "M_StudCliff_WaterBlue", "3FA7F5", 0.22),
        ("water_deep", "M_StudCliff_WaterDeep", "257ACC", 0.24),
        ("foam_white", "M_StudCliff_FoamWhite", "EDF7FF", 0.35),
    ]
    mats: list[bpy.types.Material] = []
    idx_map: dict[str, int] = {}
    for i, (key, mname, hex_col, rough) in enumerate(specs):
        mats.append(stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=stud_ng))
        idx_map[key] = i
    return mats, idx_map


def _nudge(seq: int, factor: float, amp: float = 0.52) -> float:
    return ((seq * factor) % 1.0) * amp + 0.02


def _add_staggered_box(
    bm: bmesh.types.BMesh,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    mat_idx: int,
    seq: int,
    label: str,
) -> None:
    """Add a box with golden-ratio micro-staggered extents to guarantee zero coplanar z-fighting."""
    nx0 = x0 - _nudge(seq, 0.6180339887)
    nx1 = x1 + _nudge(seq, 0.7548776662)
    ny0 = y0 - _nudge(seq, 0.5698402910)
    ny1 = y1 + _nudge(seq, 0.8191725134)
    nz0 = z0 - _nudge(seq, 0.4655712319)
    nz1 = z1 + _nudge(seq, 0.6823278038)
    _assert_outside_safe_zone(nx0, nx1, ny0, ny1, label)
    stud_pro_kit._add_box(bm, nx0, nx1, ny0, ny1, nz0, nz1, mat_idx=mat_idx)


def _build_cliff_section(
    col: bpy.types.Collection,
    name: str,
    face_dirs: tuple[str, ...],
    monoliths: list[tuple[float, float, float, float, float, str, str]],
    shelves: list[tuple[float, float, float, float, float, str]],
    seed: int,
    mats: list[bpy.types.Material],
    idx: dict[str, int],
) -> tuple[bpy.types.Object, list[tuple[float, float, float, float, float]]]:
    """Build 1 connected sheer Stud cliff section with dripping grass, vines, and stones.

    monolith: (x0, x1, y0, y1, z_top, earth_key, grass_key)
    shelf:    (x0, x1, y0, y1, z_top, grass_key)
    Returns (object, prop_anchors[(cx, cy, z_top, span_x, span_y), ...]).
    """
    rng = random.Random(seed)
    bm = bmesh.new()
    seq = 1
    anchors: list[tuple[float, float, float, float, float]] = []

    all_blocks: list[tuple[float, float, float, float, float, str, str, bool]] = [
        (x0, x1, y0, y1, z_top, ek, gk, False) for (x0, x1, y0, y1, z_top, ek, gk) in monoliths
    ] + [(x0, x1, y0, y1, z_top, "earth_dark", gk, True) for (x0, x1, y0, y1, z_top, gk) in shelves]

    for b_i, (x0, x1, y0, y1, z_top, earth_key, grass_key, is_shelf) in enumerate(all_blocks):
        cap_thick = 4.6 if not is_shelf else 4.0
        earth_top = z_top - cap_thick + 0.85

        # 1. Core earth monolith rising cleanly from cliff foundation
        seq += 1
        _add_staggered_box(bm, x0, x1, y0, y1, -22.0, earth_top, idx[earth_key], seq, f"{name}.earth{b_i}")

        # 2. Lower stone foundation skirt on tall monoliths
        if z_top >= 110.0 and not is_shelf:
            seq += 1
            skirt_top = 18.0 + (b_i % 3) * 7.0
            sx0, sx1 = x0 - (1.8 if "W" in face_dirs else 0.6), x1 + (1.8 if "E" in face_dirs else 0.6)
            sy0, sy1 = y0 - 0.6, y1 + (1.8 if "N" in face_dirs else 0.6)
            _add_staggered_box(
                bm, sx0, sx1, sy0, sy1, -22.0, skirt_top, idx["slate_dark" if b_i % 2 == 0 else "slate_mid"], seq, f"{name}.skirt{b_i}"
            )

        # 3. Overhanging green Stud grass cap (+2.6..3.4 studs proud on map-facing cliff edges!)
        ox0 = x0 - (2.8 if "W" in face_dirs else 0.8)
        ox1 = x1 + (2.8 if "E" in face_dirs else 0.8)
        oy0 = y0 - 0.8
        oy1 = y1 + (2.8 if "N" in face_dirs else 0.8)
        seq += 1
        _add_staggered_box(
            bm, ox0, ox1, oy0, oy1, z_top - cap_thick, z_top, idx[grass_key], seq, f"{name}.cap{b_i}"
        )

        # Anchor candidate on usable flat plateau
        w, d = x1 - x0, y1 - y0
        if w >= 36.0 and d >= 36.0:
            anchors.append(((x0 + x1) * 0.5, (y0 + y1) * 0.5, z_top, w, d))

        # 4. Dripping irregular grass teeth, hanging vines & embedded stones on map-facing walls
        for fdir in face_dirs:
            if fdir in ("W", "E"):
                edge_x = x0 if fdir == "W" else x1
                sign = -1.0 if fdir == "W" else 1.0
                span = y1 - y0
                # Vertical buttress rib protruding 5-10 studs from sheer wall (never flat!)
                if span >= 64.0 and not is_shelf:
                    rib_w = span * 0.42
                    ry0 = y0 + rng.uniform(0.18, 0.36) * (span - rib_w)
                    ry1 = ry0 + rib_w
                    rib_top = z_top - rng.uniform(14.0, 28.0)
                    rx_outer = edge_x + sign * rng.uniform(6.0, 12.0)
                    rx0, rx1 = (rx_outer, edge_x + 4.0) if sign < 0 else (edge_x - 4.0, rx_outer)
                    seq += 1
                    _add_staggered_box(
                        bm, rx0, rx1, ry0, ry1, -22.0, rib_top - 3.2, idx["earth_warm" if b_i % 2 == 0 else "earth_dark"], seq, f"{name}.rib{b_i}"
                    )
                    seq += 1
                    _add_staggered_box(
                        bm,
                        rx0 - (2.0 if sign < 0 else 0.5),
                        rx1 + (2.0 if sign > 0 else 0.5),
                        ry0 - 1.2,
                        ry1 + 1.2,
                        rib_top - 4.0,
                        rib_top,
                        idx["grass_bright" if b_i % 2 == 1 else "grass"],
                        seq,
                        f"{name}.ribcap{b_i}",
                    )
                    if rib_w >= 34.0:
                        anchors.append(((rx0 + rx1) * 0.5, (ry0 + ry1) * 0.5, rib_top, abs(rx1 - rx0), rib_w))

                # Jagged dripping grass teeth along top rim
                n_teeth = max(2, int(span // 22))
                for ti in range(n_teeth):
                    ty = y0 + (ti + 0.5) * (span / n_teeth) + rng.uniform(-3.0, 3.0)
                    tw = rng.uniform(6.5, 13.0)
                    drop = rng.uniform(3.0, 8.5)
                    tx_out = edge_x + sign * rng.uniform(2.8, 3.8)
                    tx_in = edge_x - sign * 1.4
                    tx0, tx1 = min(tx_out, tx_in), max(tx_out, tx_in)
                    seq += 1
                    _add_staggered_box(
                        bm, tx0, tx1, ty - tw * 0.5, ty + tw * 0.5, earth_top - drop, z_top - 0.6, idx["grass_bright" if ti % 2 == 0 else "grass_dark"], seq, f"{name}.tooth{b_i}_{ti}"
                    )

                # Hanging green vines down sheer brown face
                n_vines = 2 if span >= 55.0 else 1
                for vi in range(n_vines):
                    vy = y0 + (vi + 0.5) * (span / n_vines) + rng.uniform(-10.0, 10.0)
                    vw = rng.uniform(2.6, 4.4)
                    v_drop = rng.uniform(14.0, min(42.0, z_top - 10.0))
                    vx_out = edge_x + sign * rng.uniform(2.2, 3.4)
                    vx_in = edge_x - sign * 1.5
                    seq += 1
                    _add_staggered_box(
                        bm, min(vx_out, vx_in), max(vx_out, vx_in), vy - vw * 0.5, vy + vw * 0.5, earth_top - v_drop, earth_top + 1.4, idx["grass_dark"], seq, f"{name}.vine{b_i}_{vi}"
                    )

                # Embedded gray cliff pebbles on vertical face
                n_stones = 3 if span >= 60.0 else 2
                for si in range(n_stones):
                    sy = y0 + (si + 0.5) * (span / n_stones) + rng.uniform(-8.0, 8.0)
                    sz = rng.uniform(12.0, max(22.0, earth_top - 16.0))
                    sw = rng.uniform(5.5, 11.5)
                    sh = rng.uniform(4.0, 8.0)
                    sx_out = edge_x + sign * rng.uniform(2.2, 4.0)
                    sx_in = edge_x - sign * 1.8
                    seq += 1
                    _add_staggered_box(
                        bm, min(sx_out, sx_in), max(sx_out, sx_in), sy - sw * 0.5, sy + sw * 0.5, sz, sz + sh, idx["slate_mid" if si % 2 == 0 else "slate_dark"], seq, f"{name}.stone{b_i}_{si}"
                    )

            elif fdir == "N":
                edge_y = y1
                span = x1 - x0
                if span >= 70.0 and not is_shelf:
                    rib_w = span * 0.40
                    rx0 = x0 + rng.uniform(0.18, 0.36) * (span - rib_w)
                    rx1 = rx0 + rib_w
                    rib_top = z_top - rng.uniform(16.0, 32.0)
                    ry_out = edge_y + rng.uniform(6.0, 12.0)
                    seq += 1
                    _add_staggered_box(
                        bm, rx0, rx1, edge_y - 4.0, ry_out, -22.0, rib_top - 3.2, idx["earth_warm" if b_i % 2 == 0 else "earth_dark"], seq, f"{name}.ribN{b_i}"
                    )
                    seq += 1
                    _add_staggered_box(
                        bm, rx0 - 1.2, rx1 + 1.2, edge_y - 4.5, ry_out + 2.2, rib_top - 4.0, rib_top, idx["grass_bright" if b_i % 2 == 1 else "grass"], seq, f"{name}.ribNcap{b_i}"
                    )
                    if rib_w >= 34.0:
                        anchors.append(((rx0 + rx1) * 0.5, (edge_y + ry_out) * 0.5, rib_top, rib_w, abs(ry_out - edge_y)))

                n_teeth = max(2, int(span // 22))
                for ti in range(n_teeth):
                    tx = x0 + (ti + 0.5) * (span / n_teeth) + rng.uniform(-3.0, 3.0)
                    tw = rng.uniform(6.5, 13.0)
                    drop = rng.uniform(3.0, 9.0)
                    ty_out = edge_y + rng.uniform(2.8, 3.8)
                    ty_in = edge_y - 1.4
                    seq += 1
                    _add_staggered_box(
                        bm, tx - tw * 0.5, tx + tw * 0.5, ty_in, ty_out, earth_top - drop, z_top - 0.6, idx["grass_bright" if ti % 2 == 0 else "grass_dark"], seq, f"{name}.toothN{b_i}_{ti}"
                    )

                n_vines = 2 if span >= 55.0 else 1
                for vi in range(n_vines):
                    vx = x0 + (vi + 0.5) * (span / n_vines) + rng.uniform(-10.0, 10.0)
                    vw = rng.uniform(2.8, 4.6)
                    v_drop = rng.uniform(16.0, min(44.0, z_top - 10.0))
                    seq += 1
                    _add_staggered_box(
                        bm, vx - vw * 0.5, vx + vw * 0.5, edge_y - 1.5, edge_y + rng.uniform(2.2, 3.4), earth_top - v_drop, earth_top + 1.4, idx["grass_dark"], seq, f"{name}.vineN{b_i}_{vi}"
                    )

                n_stones = 3 if span >= 60.0 else 2
                for si in range(n_stones):
                    sx = x0 + (si + 0.5) * (span / n_stones) + rng.uniform(-8.0, 8.0)
                    sz = rng.uniform(12.0, max(22.0, earth_top - 16.0))
                    sw = rng.uniform(5.5, 11.5)
                    sh = rng.uniform(4.0, 8.0)
                    seq += 1
                    _add_staggered_box(
                        bm, sx - sw * 0.5, sx + sw * 0.5, edge_y - 1.8, edge_y + rng.uniform(2.2, 4.0), sz, sz + sh, idx["slate_mid" if si % 2 == 0 else "slate_dark"], seq, f"{name}.stoneN{b_i}_{si}"
                    )

    obj = stud_pro_kit.finalize_bmesh_object(col, name, bm, mats)
    tris = len(obj.data.polygons) * 2
    if tris >= 19500:
        raise RuntimeError(f"{name} reached {tris} tris (>= 19500)")
    return obj, anchors


def _build_waterfall(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    idx: dict[str, int],
) -> bpy.types.Object:
    """Build the hero South cascading Stud waterfall inside SM_Mtn_Cliff_S2's recessed cove."""
    bm = bmesh.new()
    seq = 500

    # Upper slate spout channel lip protruding out of S2 cliff (Z ~ 142..152, Y ~ -754..-724)
    _add_staggered_box(bm, 14.0, 72.0, -764.0, -724.0, 126.0, 144.0, idx["slate_dark"], seq + 1, "wf.lip")
    _add_staggered_box(bm, 16.0, 26.0, -762.0, -720.0, 140.0, 152.0, idx["slate_mid"], seq + 2, "wf.railL")
    _add_staggered_box(bm, 60.0, 70.0, -762.0, -720.0, 140.0, 152.0, idx["slate_mid"], seq + 3, "wf.railR")

    # Top pool feeding the fall + main upper water curtain (Z: 147 -> 66)
    _add_staggered_box(bm, 24.0, 62.0, -760.0, -714.0, 138.0, 148.5, idx["water_deep"], seq + 4, "wf.topPool")
    _add_staggered_box(bm, 25.0, 61.0, -724.0, -708.0, 64.0, 147.0, idx["water_blue"], seq + 5, "wf.upperFall")
    _add_staggered_box(bm, 33.0, 52.0, -712.0, -704.0, 65.0, 145.5, idx["water_deep"], seq + 6, "wf.upperCore")

    # Mid-shelf splash basin + foam blocks at Z=66
    _add_staggered_box(bm, 18.0, 68.0, -726.0, -686.0, 62.0, 70.0, idx["water_deep"], seq + 7, "wf.midPool")
    _add_staggered_box(bm, 23.0, 63.0, -716.0, -698.0, 66.0, 74.5, idx["foam_white"], seq + 8, "wf.midFoam")
    _add_staggered_box(bm, 29.0, 42.0, -704.0, -692.0, 68.0, 77.0, idx["foam_white"], seq + 9, "wf.midFoam2")

    # Lower cascade (Z: 68 -> 26)
    _add_staggered_box(bm, 24.0, 62.0, -696.0, -678.0, 24.0, 69.0, idx["water_blue"], seq + 10, "wf.lowFall")
    _add_staggered_box(bm, 34.0, 50.0, -682.0, -674.0, 25.0, 67.5, idx["water_deep"], seq + 11, "wf.lowCore")

    # Base splash basin at South foot (Y: -692..-647, safely < -644)
    _add_staggered_box(bm, 10.0, 76.0, -694.0, -648.0, 18.0, 28.0, idx["water_deep"], seq + 12, "wf.basePool")
    _add_staggered_box(bm, 18.0, 68.0, -686.0, -666.0, 25.0, 33.0, idx["foam_white"], seq + 13, "wf.baseFoam1")
    _add_staggered_box(bm, 28.0, 56.0, -670.0, -654.0, 24.0, 30.5, idx["foam_white"], seq + 14, "wf.baseFoam2")

    # Side slate rocks framing lower pool
    _add_staggered_box(bm, 4.0, 16.0, -688.0, -652.0, 16.0, 36.0, idx["slate_light"], seq + 15, "wf.rockL")
    _add_staggered_box(bm, 70.0, 82.0, -686.0, -650.0, 16.0, 34.0, idx["slate_mid"], seq + 16, "wf.rockR")

    return stud_pro_kit.finalize_bmesh_object(col, "SM_Mtn_Waterfall", bm, mats)


def _cliff_section_defs() -> list[tuple[str, tuple[str, ...], list[tuple], list[tuple]]]:
    """Return 11 interlocking architectural Stud cliff sections wrapping East, South, and West."""
    return [
        # EAST FLANK (monoliths X >= 542 so ribs + caps stay >= 526; shelves X >= 526)
        (
            "SM_Mtn_Cliff_E1",
            ("W",),
            [
                (544.0, 646.0, 74.0, 162.0, 58.0, "earth", "grass"),
                (540.0, 658.0, 14.0, 96.0, 78.0, "earth_dark", "grass_bright"),
            ],
            [
                (526.0, 560.0, 92.0, 152.0, 38.0, "grass_bright"),
            ],
        ),
        (
            "SM_Mtn_Cliff_E2",
            ("W",),
            [
                (556.0, 692.0, -62.0, 38.0, 108.0, "earth", "grass"),
                (542.0, 680.0, -148.0, -38.0, 92.0, "earth_warm", "grass_dark"),
                (552.0, 712.0, -242.0, -124.0, 128.0, "earth_dark", "grass"),
            ],
            [
                (526.0, 574.0, -96.0, 16.0, 54.0, "grass_bright"),
                (528.0, 568.0, -214.0, -110.0, 60.0, "grass"),
            ],
        ),
        (
            "SM_Mtn_Cliff_E3",
            ("W",),
            [
                (544.0, 710.0, -346.0, -218.0, 116.0, "earth", "grass_dark"),
                (564.0, 738.0, -448.0, -322.0, 148.0, "earth_dark", "grass"),
                (548.0, 730.0, -528.0, -420.0, 134.0, "earth_warm", "grass_bright"),
            ],
            [
                (528.0, 580.0, -410.0, -280.0, 68.0, "grass"),
            ],
        ),
        # SE CORNER BASTION (bridges East & South seamlessly)
        (
            "SM_Mtn_Cliff_SE",
            ("W", "N"),
            [
                (542.0, 746.0, -654.0, -504.0, 158.0, "earth_dark", "grass"),
                (556.0, 762.0, -824.0, -640.0, 182.0, "earth", "grass_bright"),
                (466.0, 592.0, -834.0, -686.0, 164.0, "earth_warm", "grass_dark"),
            ],
            [
                (480.0, 560.0, -708.0, -648.0, 78.0, "grass_bright"),
            ],
        ),
        # SOUTH CORDILLERA (monoliths Y <= -664 so ribs + caps stay <= -649)
        (
            "SM_Mtn_Cliff_S1",
            ("N",),
            [
                (356.0, 494.0, -880.0, -688.0, 152.0, "earth", "grass"),
                (260.0, 386.0, -906.0, -706.0, 192.0, "earth_dark", "grass_bright"),
                (176.0, 290.0, -894.0, -692.0, 174.0, "earth_warm", "grass"),
            ],
            [
                (300.0, 460.0, -714.0, -648.0, 76.0, "grass_dark"),
                (190.0, 290.0, -708.0, -650.0, 70.0, "grass_bright"),
            ],
        ),
        (
            "SM_Mtn_Cliff_S2",
            ("N",),
            [
                (82.0, 204.0, -888.0, -674.0, 184.0, "earth_dark", "grass"),
                (-22.0, 108.0, -900.0, -734.0, 150.0, "earth", "grass_dark"),
                (-122.0, -2.0, -892.0, -678.0, 178.0, "earth_warm", "grass_bright"),
            ],
            [
                (92.0, 178.0, -694.0, -648.0, 62.0, "grass_bright"),
                (-98.0, -6.0, -696.0, -648.0, 64.0, "grass"),
            ],
        ),
        (
            "SM_Mtn_Cliff_S3",
            ("N",),
            [
                (-230.0, -96.0, -908.0, -698.0, 186.0, "earth", "grass"),
                (-338.0, -206.0, -892.0, -682.0, 156.0, "earth_dark", "grass_bright"),
                (-416.0, -310.0, -878.0, -668.0, 146.0, "earth_warm", "grass_dark"),
            ],
            [
                (-318.0, -148.0, -716.0, -648.0, 72.0, "grass_bright"),
            ],
        ),
        # SW CORNER BASTION (bridges South & West seamlessly)
        (
            "SM_Mtn_Cliff_SW",
            ("E", "N"),
            [
                (-566.0, -374.0, -828.0, -652.0, 174.0, "earth_dark", "grass"),
                (-550.0, -362.0, -666.0, -496.0, 148.0, "earth", "grass_bright"),
            ],
            [
                (-416.0, -346.0, -644.0, -540.0, 70.0, "grass_dark"),
            ],
        ),
        # WEST FLANK (monoliths X <= -360 so ribs + caps stay <= -345; shelves X <= -346)
        (
            "SM_Mtn_Cliff_W1",
            ("E",),
            [
                (-538.0, -368.0, -524.0, -384.0, 128.0, "earth_warm", "grass_dark"),
                (-528.0, -360.0, -412.0, -242.0, 142.0, "earth_dark", "grass"),
            ],
            [
                (-396.0, -346.0, -448.0, -312.0, 64.0, "grass_bright"),
            ],
        ),
        (
            "SM_Mtn_Cliff_W2",
            ("E",),
            [
                (-516.0, -366.0, -264.0, -138.0, 108.0, "earth", "grass_bright"),
                (-498.0, -360.0, -160.0, -16.0, 88.0, "earth_warm", "grass_dark"),
            ],
            [
                (-392.0, -346.0, -210.0, -90.0, 50.0, "grass"),
            ],
        ),
        (
            "SM_Mtn_Cliff_W3",
            ("E",),
            [
                (-484.0, -362.0, -40.0, 62.0, 74.0, "earth_dark", "grass"),
                (-468.0, -358.0, 44.0, 138.0, 54.0, "earth", "grass_bright"),
            ],
            [
                (-382.0, -346.0, 62.0, 122.0, 34.0, "grass"),
            ],
        ),
    ]


def _place_skill_foliage_and_props(
    col: bpy.types.Collection,
    anchors: list[tuple[float, float, float, float, float]],
) -> dict[str, int]:
    """Place Bonsai trees, stepped Pines, compound Rocks, Bushes & Micro Props cleanly onto anchors."""
    # Filter anchors that keep at least 11 studs clearance from safe boundary for wide canopies
    usable: list[tuple[float, float, float]] = []
    for cx, cy, z_top, span_x, span_y in anchors:
        if (cx > SAFE_X_MIN - 11.0 and cx < SAFE_X_MAX + 11.0) and (cy > SAFE_Y_MIN - 11.0 and cy < SAFE_Y_MAX + 11.0):
            continue
        usable.append((cx, cy, z_top))
        # Large wide anchors can host a secondary slightly offset spot
        if span_x >= 80.0 or span_y >= 80.0:
            sx = cx + (18.0 if span_x >= 80.0 else 0.0)
            sy = cy + (18.0 if span_y >= 80.0 else 0.0)
            if not ((sx > SAFE_X_MIN - 11.0 and sx < SAFE_X_MAX + 11.0) and (sy > SAFE_Y_MIN - 11.0 and sy < SAFE_Y_MAX + 11.0)):
                usable.append((sx, sy, z_top))

    # Deduplicate close candidates
    picked_tree_spots: list[tuple[float, float, float]] = []
    for cx, cy, z_top in usable:
        if any(math.hypot(cx - px, cy - py) < 28.0 for px, py, _ in picked_tree_spots):
            continue
        picked_tree_spots.append((cx, cy, z_top))

    bonsai_count = 0
    pine_count = 0
    for i, (cx, cy, z_top) in enumerate(picked_tree_spots[:26]):
        scale = 1.85 + (i % 4) * 0.22
        if i % 2 == 0 and bonsai_count < 14:
            bonsai_count += 1
            ob = stud_pro_kit.build_bonsai_stud_tree(
                col, f"SM_Mtn_Bonsai_{bonsai_count:02d}", location=(cx, cy, z_top - 0.35), scale=scale, seed=100 + i
            )
            ob.rotation_euler[2] = (i % 4) * (math.pi * 0.5)
        elif pine_count < 12:
            pine_count += 1
            ob = stud_pro_kit.build_pine_stud_tree(
                col, f"SM_Mtn_Pine_{pine_count:02d}", location=(cx, cy, z_top - 0.35), scale=scale * 1.05, seed=200 + i
            )
            ob.rotation_euler[2] = (i % 4) * (math.pi * 0.5)

    # Secondary shelf props (Compound Rocks, Bushes, Micro Flower/Mushroom clusters)
    prop_spots: list[tuple[float, float, float]] = []
    for cx, cy, z_top, _, _ in anchors:
        for dx, dy in ((11.0, -10.0), (-11.0, 10.0)):
            px, py = cx + dx, cy + dy
            if (px > SAFE_X_MIN - 9.0 and px < SAFE_X_MAX + 9.0) and (py > SAFE_Y_MIN - 9.0 and py < SAFE_Y_MAX + 9.0):
                continue
            if any(math.hypot(px - tx, py - ty) < 16.0 for tx, ty, _ in picked_tree_spots):
                continue
            if any(math.hypot(px - qx, py - qy) < 22.0 for qx, qy, _ in prop_spots):
                continue
            prop_spots.append((px, py, z_top))

    rock_count = 0
    bush_count = 0
    micro_count = 0
    palettes = ("slate", "moss", "warm")
    for i, (px, py, z_top) in enumerate(prop_spots[:28]):
        mod = i % 3
        if mod == 0 and rock_count < 12:
            rock_count += 1
            stud_pro_kit.build_compound_rock(
                col,
                f"SM_Mtn_Rock_{rock_count:02d}",
                location=(px, py, z_top - 0.3),
                scale=1.7 + (i % 3) * 0.35,
                seed=300 + i,
                palette=palettes[i % 3],
            )
        elif mod == 1 and bush_count < 10:
            bush_count += 1
            stud_pro_kit.build_compound_bush(
                col,
                f"SM_Mtn_Bush_{bush_count:02d}",
                location=(px, py, z_top - 0.3),
                scale=1.6 + (i % 2) * 0.35,
                seed=400 + i,
                with_berries=True,
            )
        elif micro_count < 6:
            micro_count += 1
            kind = "mushroom" if (micro_count % 2 == 0) else "flower"
            ob = stud_pro_kit.build_micro_props_cluster(
                col, f"SM_Mtn_Micro_{micro_count:02d}", location=(px, py, z_top - 0.2), kind=kind, seed=500 + i
            )
            bpy.ops.object.select_all(action="DESELECT")
            ob.scale = (2.2, 2.2, 2.2)
            bpy.context.view_layer.objects.active = ob
            ob.select_set(True)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            ob.select_set(False)

    return {
        "bonsai_trees": bonsai_count,
        "pine_trees": pine_count,
        "rocks": rock_count,
        "bushes": bush_count,
        "micro_props": micro_count,
    }


def build_mountains() -> dict[str, int]:
    """Rebuild COL_Map_Mountains_Studs using the stud-world-art-modeling architecture."""
    col = exp._reset_collection(COL_MOUNTAINS)
    mats, idx = _create_cliff_materials()

    all_anchors: list[tuple[float, float, float, float, float]] = []
    cliff_count = 0
    for s_i, (name, face_dirs, monoliths, shelves) in enumerate(_cliff_section_defs()):
        _, sec_anchors = _build_cliff_section(col, name, face_dirs, monoliths, shelves, seed=42 + s_i, mats=mats, idx=idx)
        cliff_count += 1
        all_anchors.extend(sec_anchors)

    _build_waterfall(col, mats, idx)
    prop_stats = _place_skill_foliage_and_props(col, all_anchors)

    cam = bpy.data.objects.get("CAM_MapOverview")
    if cam and cam.data:
        cam.data.clip_end = 8000.0

    total_tris = sum(len(o.data.polygons) * 2 for o in col.objects if o.type == "MESH")
    max_obj_tris = max((len(o.data.polygons) * 2 for o in col.objects if o.type == "MESH"), default=0)
    return {
        "cliff_sections": cliff_count,
        "waterfall": 1,
        **prop_stats,
        "total_objects": len(col.objects),
        "total_tris": total_tris,
        "max_obj_tris": max_obj_tris,
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    parser = argparse.ArgumentParser(description="Build Stud World Art Modeling mountain cliffs")
    parser.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    summary = build_mountains()
    print(f"BUILT_MOUNTAINS={summary}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
