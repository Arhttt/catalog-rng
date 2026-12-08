"""Upgrade and animate the Map V2 Waterfall (`SM_MapV2_Waterfall`) + Cove Boulders.

Rebuilds `SM_MapV2_Waterfall` as a full, watertight 2.0-stud voxel cascade filling the
stepped mountain gorge (`z=80 -> 28`) and plunging into the plunge pool (`z=10.8`), adds
two mossy shore boulder + reed clusters (`SM_MapV2_WaterfallRocks_L/R`), animates
`M_MapV2_WaterfallWater` shader flow, and creates 68 seamlessly looping (60 frames @ 30 FPS)
Studs water FX objects inside `COL_Map_V2_Rounded_WaterfallAnim`.

Usage (headless, in-place update on mapa_arthur_studs.blend):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ^
    assets/blend/map/mapa_arthur_studs.blend --python-exit-code 1 ^
    -P assets/scripts/animate_waterfall_v2.py -- --save assets/blend/map/mapa_arthur_studs.blend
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
from bpy_extras import anim_utils

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
KIT_DIR = os.path.abspath(
    os.path.join(SCRIPT_DIR, "..", "..", ".agents", "skills", "stud-world-art-modeling", "scripts")
)
for p in (SCRIPT_DIR, KIT_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import stud_pro_kit

COL_MAP_V2 = "COL_Map_V2_Rounded"
COL_WF_ANIM = "COL_Map_V2_Rounded_WaterfallAnim"
MAP_ORIGIN = (-1180.0, -200.0, 0.0)

VOX = 2.0
Z_OFFSET = -1.2

FPS = 30
FRAME_START = 1
FRAME_END = 60
LOOP_LEN = 60


def _hash2(ix: int, iy: int, seed: int = 0) -> float:
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = n ^ (n >> 16)
    return n / 4294967295.0


def _smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _gorge_stone_z(y_local: float) -> float:
    """Exact carved gorge rock elevation matching `build_map_v2_rounded.py`."""
    if y_local <= -252.0:
        iy = int(math.floor(y_local / 4.0))
        step_t = _smoothstep((iy + 96.0) / 34.0)
        gorge_h = max(4, int(round(19.0 - 14.0 * step_t)))
        return float((gorge_h + 1) * 4.0)
    return 10.0


# ---------------------------------------------------------------------------
# Blender 5.3 Collection, Material & Shader Helpers
# ---------------------------------------------------------------------------

def _reset_child_collection(parent_col: bpy.types.Collection, name: str) -> bpy.types.Collection:
    old_col = bpy.data.collections.get(name)
    if old_col is not None:
        for ob in list(old_col.objects):
            me = ob.data if ob.type == "MESH" else None
            act = ob.animation_data.action if (ob.animation_data and ob.animation_data.action) else None
            bpy.data.objects.remove(ob, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
            if act is not None and act.users == 0:
                bpy.data.actions.remove(act)
        for pcol in list(bpy.data.collections):
            if old_col.name in pcol.children:
                pcol.children.unlink(old_col)
        if old_col.name in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.unlink(old_col)
        bpy.data.collections.remove(old_col)

    col = bpy.data.collections.new(name)
    parent_col.children.link(col)
    return col


def _remove_object_if_present(name: str) -> None:
    ob = bpy.data.objects.get(name)
    if ob is not None:
        me = ob.data if ob.type == "MESH" else None
        bpy.data.objects.remove(ob, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)


def _set_fcurve_interp(
    anim_data: bpy.types.AnimData | None,
    interp: str = "LINEAR",
    constant_frames: set[int] | None = None,
) -> None:
    if anim_data is None or anim_data.action is None or anim_data.action_slot is None:
        return
    cb = anim_utils.action_ensure_channelbag_for_slot(anim_data.action, anim_data.action_slot)
    if cb is None:
        return
    cframes = constant_frames or set()
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            f_idx = int(round(kp.co.x))
            kp.interpolation = "CONSTANT" if f_idx in cframes else interp


def _set_material_props(
    mat: bpy.types.Material,
    hex_color: str,
    roughness: float,
    alpha: float = 1.0,
) -> bpy.types.Material:
    if mat.node_tree is None:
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
    return mat


def _ensure_waterfall_materials() -> tuple[list[bpy.types.Material], dict[str, int]]:
    stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or stud_pro_kit.get_or_create_stud_node_group()
    specs = (
        ("wf_water", "M_MapV2_WaterfallWater", "3AA8D4", 0.12, 1.00),
        ("wf_foam", "M_MapV2_WaterfallFoam", "E2F6FD", 0.22, 1.00),
        ("wf_mist", "M_MapV2_WaterfallMist", "EFFAFF", 0.30, 1.00),
        ("rock_dark", "M_MapV2_WFRockDark", "5B6068", 0.84, 1.00),
        ("rock_mid", "M_MapV2_WFRockMid", "7A8089", 0.80, 1.00),
        ("rock_moss", "M_MapV2_WFRockMoss", "427332", 0.66, 1.00),
        ("reed_dark", "M_MapV2_WFReedDark", "2E5824", 0.64, 1.00),
    )
    mats: list[bpy.types.Material] = []
    idx: dict[str, int] = {}
    for i, (key, mname, hex_col, rough, alpha) in enumerate(specs):
        mat = stud_pro_kit.get_or_create_material(mname, hex_col, roughness=rough, stud_ng=stud_ng)
        _set_material_props(mat, hex_col, roughness=rough, alpha=alpha)
        mats.append(mat)
        idx[key] = i
    return mats, idx


def _animate_waterfall_shader(mat: bpy.types.Material) -> bool:
    if mat.node_tree is None:
        return False
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return False

    if nt.animation_data is not None:
        old_act = nt.animation_data.action
        nt.animation_data_clear()
        if old_act is not None and old_act.users == 0:
            bpy.data.actions.remove(old_act)
    for node in list(nt.nodes):
        if node.name.startswith("AnimWF_"):
            nt.nodes.remove(node)

    stud_group = next(
        (n for n in nt.nodes if n.type == "GROUP" and n.node_tree and n.node_tree.name == "NG_StudBump1x1"),
        None,
    )

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.name = "AnimWF_Geom"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.name = "AnimWF_Sep"
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    # High-contrast stylized scrolling water streaks (stretched along flow, scrolling in Z + Y)
    y_scaled = nt.nodes.new("ShaderNodeMath")
    y_scaled.name = "AnimWF_YScaled"
    y_scaled.operation = "MULTIPLY"
    y_scaled.inputs[1].default_value = 0.72
    nt.links.new(sep.outputs["Y"], y_scaled.inputs[0])

    zy_add = nt.nodes.new("ShaderNodeMath")
    zy_add.name = "AnimWF_ZYAdd"
    zy_add.operation = "ADD"
    nt.links.new(sep.outputs["Z"], zy_add.inputs[0])
    nt.links.new(y_scaled.outputs["Value"], zy_add.inputs[1])

    wave_freq = nt.nodes.new("ShaderNodeMath")
    wave_freq.name = "AnimWF_WaveFreq"
    wave_freq.operation = "MULTIPLY"
    wave_freq.inputs[1].default_value = (2.0 * math.pi) / 7.0
    nt.links.new(zy_add.outputs["Value"], wave_freq.inputs[0])

    val_phase = nt.nodes.new("ShaderNodeValue")
    val_phase.name = "AnimWF_Phase"
    val_phase.outputs[0].default_value = 0.0
    val_phase.outputs[0].keyframe_insert("default_value", frame=FRAME_START)
    val_phase.outputs[0].default_value = 2.0 * math.pi
    val_phase.outputs[0].keyframe_insert("default_value", frame=FRAME_END + 1)

    wave_arg = nt.nodes.new("ShaderNodeMath")
    wave_arg.name = "AnimWF_WaveArg"
    wave_arg.operation = "ADD"
    nt.links.new(wave_freq.outputs["Value"], wave_arg.inputs[0])
    nt.links.new(val_phase.outputs[0], wave_arg.inputs[1])

    wave_sin = nt.nodes.new("ShaderNodeMath")
    wave_sin.name = "AnimWF_WaveSin"
    wave_sin.operation = "SINE"
    nt.links.new(wave_arg.outputs["Value"], wave_sin.inputs[0])

    wave_map = nt.nodes.new("ShaderNodeMapRange")
    wave_map.name = "AnimWF_WaveMap"
    wave_map.clamp = True
    wave_map.inputs["From Min"].default_value = -1.0
    wave_map.inputs["From Max"].default_value = 1.0
    wave_map.inputs["To Min"].default_value = 0.0
    wave_map.inputs["To Max"].default_value = 1.0
    nt.links.new(wave_sin.outputs["Value"], wave_map.inputs["Value"])

    # Circularly-offset stretched Noise for rushing water streaks (frame 61 == frame 1)
    val_cos = nt.nodes.new("ShaderNodeValue")
    val_cos.name = "AnimWF_Cos"
    val_sin = nt.nodes.new("ShaderNodeValue")
    val_sin.name = "AnimWF_Sin"
    for f in range(FRAME_START, FRAME_END + 2, 4):
        ang = 2.0 * math.pi * ((f - FRAME_START) / float(LOOP_LEN))
        val_cos.outputs[0].default_value = 1.8 * math.cos(ang)
        val_cos.outputs[0].keyframe_insert("default_value", frame=f)
        val_sin.outputs[0].default_value = 1.8 * math.sin(ang)
        val_sin.outputs[0].keyframe_insert("default_value", frame=f)

    x_mul = nt.nodes.new("ShaderNodeMath")
    x_mul.name = "AnimWF_XMul"
    x_mul.operation = "MULTIPLY"
    x_mul.inputs[1].default_value = 2.4
    nt.links.new(sep.outputs["X"], x_mul.inputs[0])

    y_off = nt.nodes.new("ShaderNodeMath")
    y_off.name = "AnimWF_YOff"
    y_off.operation = "ADD"
    nt.links.new(sep.outputs["Y"], y_off.inputs[0])
    nt.links.new(val_cos.outputs[0], y_off.inputs[1])

    z_off = nt.nodes.new("ShaderNodeMath")
    z_off.name = "AnimWF_ZOff"
    z_off.operation = "ADD"
    nt.links.new(sep.outputs["Z"], z_off.inputs[0])
    nt.links.new(val_sin.outputs[0], z_off.inputs[1])

    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    comb.name = "AnimWF_Comb"
    nt.links.new(x_mul.outputs["Value"], comb.inputs["X"])
    nt.links.new(y_off.outputs["Value"], comb.inputs["Y"])
    nt.links.new(z_off.outputs["Value"], comb.inputs["Z"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.name = "AnimWF_Noise"
    noise.inputs["Scale"].default_value = 0.28
    noise.inputs["Detail"].default_value = 2.0
    noise.inputs["Roughness"].default_value = 0.50
    nt.links.new(comb.outputs["Vector"], noise.inputs["Vector"])

    # Combine scrolling wave + stretched streak noise and sharpen contrast
    flow_mix = nt.nodes.new("ShaderNodeMix")
    flow_mix.name = "AnimWF_FlowMix"
    flow_mix.data_type = "FLOAT"
    flow_mix.inputs["Factor"].default_value = 0.45
    nt.links.new(wave_map.outputs["Result"], flow_mix.inputs["A"])
    nt.links.new(noise.outputs["Fac"], flow_mix.inputs["B"])

    contrast = nt.nodes.new("ShaderNodeMapRange")
    contrast.name = "AnimWF_Contrast"
    contrast.clamp = True
    contrast.inputs["From Min"].default_value = 0.34
    contrast.inputs["From Max"].default_value = 0.70
    contrast.inputs["To Min"].default_value = 0.0
    contrast.inputs["To Max"].default_value = 1.0
    nt.links.new(flow_mix.outputs["Result"], contrast.inputs["Value"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.name = "AnimWF_Bump"
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.14
    nt.links.new(contrast.outputs["Result"], bump.inputs["Height"])
    if stud_group is not None:
        nt.links.new(stud_group.outputs["Normal"], bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    r0, g0, b0 = stud_pro_kit._srgb_hex_to_linear("1F7FB8")
    r1, g1, b1 = stud_pro_kit._srgb_hex_to_linear("9EE8FC")
    col_mix = nt.nodes.new("ShaderNodeMix")
    col_mix.name = "AnimWF_ColorMix"
    col_mix.data_type = "RGBA"
    col_mix.inputs["A"].default_value = (r0, g0, b0, 1.0)
    col_mix.inputs["B"].default_value = (r1, g1, b1, 1.0)
    nt.links.new(contrast.outputs["Result"], col_mix.inputs["Factor"])
    nt.links.new(col_mix.outputs["Result"], bsdf.inputs["Base Color"])

    _set_fcurve_interp(nt.animation_data, interp="LINEAR")
    return True


# ---------------------------------------------------------------------------
# Watertight 2.0-Stud Voxel Engine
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


def _emit_2stud_voxel_mesh(
    col: bpy.types.Collection,
    name: str,
    vox: dict[tuple[int, int, int], str],
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    origin: tuple[float, float, float],
    map_scale: float = 1.0,
) -> bpy.types.Object:
    bm = bmesh.new()
    vcache: dict[tuple[int, int, int], bmesh.types.BMVert] = {}

    def gv(vx: int, vy: int, vz: int) -> bmesh.types.BMVert:
        key = (vx, vy, vz)
        v = vcache.get(key)
        if v is None:
            v = bm.verts.new((
                vx * VOX * map_scale,
                vy * VOX * map_scale,
                (vz * VOX + Z_OFFSET) * map_scale,
            ))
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


# ---------------------------------------------------------------------------
# 1. Lush Watertight Waterfall Mesh + Mossy Cove Boulders
# ---------------------------------------------------------------------------

def _build_static_waterfall_mesh(
    col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    origin: tuple[float, float, float],
    map_scale: float = 1.0,
) -> bpy.types.Object:
    _remove_object_if_present("SM_MapV2_Waterfall")
    vox: dict[tuple[int, int, int], str] = {}

    # Upper river + stepped mountain gorge cascade filling full stone wall-to-wall width (x_local in [-12..20])
    for vy in range(-192, -126):
        z_here = _gorge_stone_z(vy * VOX + 1.0)
        z_prev = _gorge_stone_z((vy - 1) * VOX + 1.0) if vy > -192 else z_here
        vz_hi = int(round(z_here // 2))
        vz_prev = int(round(z_prev // 2))
        is_drop = z_prev > z_here

        for vx in range(-6, 10):
            if is_drop:
                for vz in range(vz_hi, vz_prev + 1):
                    is_lip = (vz == vz_prev) or (vz == vz_hi)
                    vox[(vx, vy, vz)] = "wf_foam" if (is_lip or _hash2(vx, vy + vz, 51) < 0.22) else "wf_water"
            else:
                vox[(vx, vy, vz_hi)] = "wf_foam" if _hash2(vx, vy, 73) < 0.16 else "wf_water"
            # Crest cleanly over the lower mossy lip (z=32) at vy=-127
            if vy == -127:
                for vz in range(vz_hi, 17):
                    vox[(vx, vy, vz)] = "wf_foam" if vz == 16 else "wf_water"

    # Full vertical freefall curtain at vy=-126 (z=8.8..32.8) and thickened front face at vy=-125 (z=8.8..30.8)
    for vx in range(-6, 10):
        for vz in range(5, 17):
            vox[(vx, -126, vz)] = "wf_foam" if (vz in (5, 16) or _hash2(vx, vz, 89) < 0.24) else "wf_water"
        for vz in range(5, 16):
            is_boil = vz in (5, 15)
            vox[(vx, -125, vz)] = "wf_foam" if (is_boil or _hash2(vx, vz, 97) < 0.30) else "wf_water"

    # Plunge pool sheet covering carved pool floor (x_local=-24..+28, y_local=-256..-212, z=8.8..10.8)
    for vx in range(-12, 14):
        for vy in range(-128, -106):
            if abs(vx - 1) >= 12 and vy >= -110:
                continue
            is_boil = (-6 <= vx <= 9) and (-126 <= vy <= -121)
            if is_boil and _hash2(vx, vy, 131) < 0.68:
                vox[(vx, vy, 5)] = "wf_foam"
            else:
                vox.setdefault((vx, vy, 5), "wf_water")

    _repair_voxel_dict(vox, fill_mat="wf_water")
    return _emit_2stud_voxel_mesh(col, "SM_MapV2_Waterfall", vox, mats, mat_idx, origin, map_scale=map_scale)


def _build_shore_boulder_cluster(
    col: bpy.types.Collection,
    name: str,
    vx_min: int,
    vx_max: int,
    vy_min: int,
    vy_max: int,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    origin: tuple[float, float, float],
    seed: int,
    map_scale: float = 1.0,
) -> bpy.types.Object:
    _remove_object_if_present(name)
    vox: dict[tuple[int, int, int], str] = {}
    cx = 0.5 * (vx_min + vx_max)
    cy = 0.5 * (vy_min + vy_max)
    rx = max(1.0, 0.5 * (vx_max - vx_min + 1))
    ry = max(1.0, 0.5 * (vy_max - vy_min + 1))

    top_map: dict[tuple[int, int], int] = {}
    for vx in range(vx_min, vx_max + 1):
        for vy in range(vy_min, vy_max + 1):
            ell = math.sqrt(((vx - cx) / rx) ** 2 + ((vy - cy) / ry) ** 2)
            if ell > 1.05:
                continue
            h_n = _hash2(vx, vy, seed)
            vz_top = 5 + int(round((1.0 - ell) * 3.0 + h_n * 1.4))
            vz_top = max(5, min(8, vz_top))
            top_map[(vx, vy)] = vz_top
            for vz in range(4, vz_top + 1):
                if vz == vz_top and (vz >= 7 or h_n < 0.55):
                    vox[(vx, vy, vz)] = "rock_moss"
                elif vz <= 5 or _hash2(vx + vz, vy, seed + 17) < 0.38:
                    vox[(vx, vy, vz)] = "rock_dark"
                else:
                    vox[(vx, vy, vz)] = "rock_mid"

    # Connect 3 reed stalks cleanly onto inner-shore rock edges
    shore_candidates = sorted(
        ((vx, vy, vz) for (vx, vy), vz in top_map.items() if vz <= 6),
        key=lambda item: _hash2(item[0], item[1], seed + 91),
    )
    for rx_i, ry_i, rz_i in shore_candidates[:3]:
        for dz in (1, 2, 3):
            vox[(rx_i, ry_i, rz_i + dz)] = "reed_dark"

    _repair_voxel_dict(vox, fill_mat="rock_dark")
    return _emit_2stud_voxel_mesh(col, name, vox, mats, mat_idx, origin, map_scale=map_scale)


# ---------------------------------------------------------------------------
# 2. Seamless 60-Frame Waterfall FX (68 Animated Studs Objects)
# ---------------------------------------------------------------------------

def _make_box_mesh(name: str, sx: float, sy: float, sz: float, mat: bpy.types.Material) -> bpy.types.Mesh:
    bm = bmesh.new()
    hx, hy, hz = 0.5 * sx, 0.5 * sy, 0.5 * sz
    vs = [
        bm.verts.new((-hx, -hy, -hz)),
        bm.verts.new((hx, -hy, -hz)),
        bm.verts.new((hx, hy, -hz)),
        bm.verts.new((-hx, hy, -hz)),
        bm.verts.new((-hx, -hy, hz)),
        bm.verts.new((hx, -hy, hz)),
        bm.verts.new((hx, hy, hz)),
        bm.verts.new((-hx, hy, hz)),
    ]
    for quad in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new(tuple(vs[i] for i in quad))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return me


def _make_ripple_ring_mesh(name: str, mat: bpy.types.Material) -> bpy.types.Mesh:
    bm = bmesh.new()
    outer_r, thickness, height = 0.5, 0.14, 0.18
    inner_r = outer_r - thickness
    z0, z1 = 0.0, height
    outer_xy = ((outer_r, -outer_r), (outer_r, outer_r), (-outer_r, outer_r), (-outer_r, -outer_r))
    inner_xy = ((inner_r, -inner_r), (inner_r, inner_r), (-inner_r, inner_r), (-inner_r, -inner_r))
    ob = [bm.verts.new((x, y, z0)) for x, y in outer_xy]
    ot = [bm.verts.new((x, y, z1)) for x, y in outer_xy]
    ib = [bm.verts.new((x, y, z0)) for x, y in inner_xy]
    it = [bm.verts.new((x, y, z1)) for x, y in inner_xy]
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ib[j], ib[i], it[i], it[j]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((ib[i], ib[j], ob[j], ob[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return me


def _build_waterfall_fx_objects(
    parent_col: bpy.types.Collection,
    mats: list[bpy.types.Material],
    mat_idx: dict[str, int],
    origin: tuple[float, float, float],
    map_scale: float = 1.0,
) -> int:
    anim_col = _reset_child_collection(parent_col, COL_WF_ANIM)
    ox, oy, oz = origin
    ms = map_scale

    mat_foam = mats[mat_idx["wf_foam"]]
    mat_mist = mats[mat_idx["wf_mist"]]

    me_ribbon = _make_box_mesh("ME_WF_CascadeRibbon", 7.6, 2.2, 4.2, mat_foam)
    me_boil = _make_box_mesh("ME_WF_BoilMound", 4.2, 3.2, 1.8, mat_mist)
    me_spray = _make_box_mesh("ME_WF_SprayChunk", 1.8, 1.8, 1.8, mat_foam)
    me_ripple = _make_ripple_ring_mesh("ME_WF_RippleRing", mat_foam)
    me_wave = _make_box_mesh("ME_WF_PoolWave", 46.0, 2.2, 0.16, mat_foam)

    anim_count = 0

    def spawn(name: str, me: bpy.types.Mesh, loc: tuple[float, float, float]) -> bpy.types.Object:
        ob = bpy.data.objects.new(name, me)
        ob.location = loc
        anim_col.objects.link(ob)
        return ob

    # 1. 12 Wide Surging Cascade Foam Ribbons (4 wide lanes across full 32-stud width x 3 staggered)
    lanes_x = (-8.0, -0.5, 7.5, 15.0)
    cycle_cas = 30
    for l_idx, lx in enumerate(lanes_x):
        for i in range(3):
            phase = (i * 10 + l_idx * 4) % cycle_cas
            ob = spawn(f"FX_WF_Cascade_{l_idx}_{i}", me_ribbon, (ox + lx * ms, oy - 376.0 * ms, oz + 82.0 * ms))
            const_frames: set[int] = set()
            prev_u = -1.0
            for f in range(FRAME_START, FRAME_END + 2):
                u = ((f - FRAME_START + phase) % cycle_cas) / float(cycle_cas)
                if f > FRAME_START and u < prev_u:
                    const_frames.add(f - 1)
                prev_u = u

                if u < 0.72:
                    t = u / 0.72
                    yl = -376.0 + 125.8 * t
                    zl = _gorge_stone_z(yl) + 1.6
                    sy_fac = 1.0
                    sz_fac = 0.65
                else:
                    v = (u - 0.72) / 0.28
                    yl = -247.5 + 1.4 * v
                    zl = 32.0 - 21.0 * (0.30 * v + 0.70 * (v * v))
                    sy_fac = 0.75
                    sz_fac = 1.35

                s_fade = max(0.05, math.sin(math.pi * u))
                ob.location = (ox + lx * ms, oy + yl * ms, oz + zl * ms)
                ob.scale = (s_fade * ms, sy_fac * s_fade * ms, sz_fac * s_fade * ms)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("scale", frame=f)

            _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
            anim_count += 1

    # 2. 10 Continuous Churning Plunge-Base Foam Boils (bobbing smoothly without popping out)
    for b_idx in range(10):
        lx = -10.0 + (b_idx / 9.0) * 28.0
        ly0 = -247.5 + (b_idx % 2) * 2.2
        phase_rad = (b_idx / 10.0) * 2.0 * math.pi
        ob = spawn(f"FX_WF_Mist_{b_idx}", me_boil, (ox + lx * ms, oy + ly0 * ms, oz + 11.2 * ms))
        for f in range(FRAME_START, FRAME_END + 2, 3):
            ang = 2.0 * math.pi * ((f - FRAME_START) / float(LOOP_LEN)) + phase_rad
            ang2 = 2.0 * ang + phase_rad
            ob.location = (
                ox + (lx + 0.6 * math.sin(ang)) * ms,
                oy + (ly0 + 1.1 * math.cos(ang)) * ms,
                oz + (11.2 + 0.85 * math.sin(ang2)) * ms,
            )
            ob.scale = (
                (0.85 + 0.25 * math.sin(ang)) * ms,
                (0.85 + 0.25 * math.cos(ang2)) * ms,
                (0.75 + 0.40 * math.sin(ang2)) * ms,
            )
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        _set_fcurve_interp(ob.animation_data, interp="BEZIER")
        anim_count += 1

    # 3. 8 Wide Expanding Plunge Pool Ripples (4 impact zones x 2 staggered)
    zone_xs = (-8.0, 0.0, 8.0, 16.0)
    cycle_rip = 30
    for z_idx, zx in enumerate(zone_xs):
        for r_idx in range(2):
            phase = r_idx * 15 + z_idx * 4
            ob = spawn(f"FX_WF_Ripple_{z_idx}_{r_idx}", me_ripple, (ox + zx * ms, oy - 244.0 * ms, oz + 10.92 * ms))
            const_frames = set()
            prev_u = -1.0
            for f in range(FRAME_START, FRAME_END + 2):
                u = ((f - FRAME_START + phase) % cycle_rip) / float(cycle_rip)
                if f > FRAME_START and u < prev_u:
                    const_frames.add(f - 1)
                prev_u = u
                sxy = (3.0 + 9.0 * u) * ms
                sz = max(0.02, 1.0 - 0.95 * u) * ms
                ob.scale = (sxy, sxy, sz)
                ob.keyframe_insert("scale", frame=f)
            _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
            anim_count += 1

    # 4. 12 Energetic Parabolic Spray Plumes (4 zones x 3 plumes)
    cycle_spl = 20
    for z_idx, zx in enumerate(zone_xs):
        for s_idx in range(3):
            phase = (s_idx * 7 + z_idx * 3) % cycle_spl
            lat = (s_idx - 1.0) * 2.2
            fwd_dist = 5.5 + (s_idx % 2) * 2.5
            arc_h = 4.5 + (s_idx % 2) * 2.5
            ob = spawn(f"FX_WF_Splash_{z_idx}_{s_idx}", me_spray, (ox + zx * ms, oy - 245.5 * ms, oz + 11.0 * ms))
            const_frames = set()
            prev_u = -1.0
            for f in range(FRAME_START, FRAME_END + 2):
                u = ((f - FRAME_START + phase) % cycle_spl) / float(cycle_spl)
                if f > FRAME_START and u < prev_u:
                    const_frames.add(f - 1)
                prev_u = u
                xl = zx + lat * u
                yl = -245.5 + fwd_dist * u
                zl = 11.0 + 4.0 * arc_h * u * (1.0 - u)
                s = max(0.05, 0.75 * math.sin(math.pi * u))
                ob.location = (ox + xl * ms, oy + yl * ms, oz + zl * ms)
                ob.scale = (s * ms, s * ms, s * ms)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("scale", frame=f)
            _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
            anim_count += 1

    # 5. 4 Gliding Plunge Pool Surface Wave Bars
    for w_idx in range(4):
        phase = w_idx * 15
        ob = spawn(f"FX_WF_PoolWave_{w_idx}", me_wave, (ox + 2.0 * ms, oy - 244.0 * ms, oz + 10.90 * ms))
        const_frames = set()
        prev_u = -1.0
        for f in range(FRAME_START, FRAME_END + 2):
            u = ((f - FRAME_START + phase) % LOOP_LEN) / float(LOOP_LEN)
            if f > FRAME_START and u < prev_u:
                const_frames.add(f - 1)
            prev_u = u
            yl = -244.0 + 28.0 * u
            s_fade = max(0.05, math.sin(math.pi * u))
            ob.location = (ox + 2.0 * ms, oy + yl * ms, oz + 10.90 * ms)
            ob.scale = ((0.70 + 0.30 * s_fade) * ms, 1.0 * ms, s_fade * ms)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
        anim_count += 1

    return anim_count


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def _detect_map_transform() -> tuple[tuple[float, float, float], float]:
    ref = bpy.data.objects.get("SM_MapV2_Mtn_S2") or bpy.data.objects.get("SM_MapV2_Ocean")
    if ref is not None:
        return (float(ref.location.x), float(ref.location.y), float(ref.location.z)), float(ref.scale.x)
    return MAP_ORIGIN, 1.0


def build_and_animate_waterfall(
    col: bpy.types.Collection,
    origin: tuple[float, float, float] | None = None,
    map_scale: float | None = None,
) -> dict[str, object]:
    """Rebuild lush watertight waterfall + shore rocks and animate 60-frame 30 FPS flow."""
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END

    det_origin, det_scale = _detect_map_transform()
    if origin is None:
        origin = det_origin
    if map_scale is None:
        map_scale = det_scale

    mats, mat_idx = _ensure_waterfall_materials()
    shader_animated = _animate_waterfall_shader(mats[mat_idx["wf_water"]])

    wf_obj = _build_static_waterfall_mesh(col, mats, mat_idx, origin, map_scale=map_scale)
    rocks_l = _build_shore_boulder_cluster(
        col, "SM_MapV2_WaterfallRocks_L", -15, -11, -124, -111, mats, mat_idx, origin, seed=301, map_scale=map_scale
    )
    rocks_r = _build_shore_boulder_cluster(
        col, "SM_MapV2_WaterfallRocks_R", 12, 16, -124, -111, mats, mat_idx, origin, seed=709, map_scale=map_scale
    )

    anim_objects = _build_waterfall_fx_objects(col, mats, mat_idx, origin, map_scale=map_scale)
    scene.frame_set(15)

    return {
        "collection": col.name,
        "anim_collection": COL_WF_ANIM,
        "origin": [round(x, 4) for x in origin],
        "map_scale": round(map_scale, 4),
        "waterfall_tris": len(wf_obj.data.polygons) * 2,
        "rocks_l_tris": len(rocks_l.data.polygons) * 2,
        "rocks_r_tris": len(rocks_r.data.polygons) * 2,
        "anim_objects": anim_objects,
        "shader_animated": shader_animated,
        "fps": FPS,
        "frames": [FRAME_START, FRAME_END],
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Upgrade and animate Map V2 Waterfall")
    p.add_argument("--collection", type=str, default=COL_MAP_V2)
    p.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    col = bpy.data.collections.get(args.collection)
    if col is None:
        raise RuntimeError(f"Collection not found: {args.collection}")
    summary = build_and_animate_waterfall(col)
    print(f"WATERFALL_SUMMARY={json.dumps(summary)}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
