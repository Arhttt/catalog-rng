"""Seamless 60-frame (2.0s @ 30 FPS) looping Studs water animation for the Main Fountain.

Creates dynamic animated water FX inside `COL_Showcase_MainFountain_Anim` (child of the
fountain collection) and animates the `M_Fountain_WaterClear` shader node tree using
Blender 5.3 Action slots/channelbags (`bpy_extras.anim_utils`):
  - FX_Fountain_TopPulse            (pulsing central vertical geyser plume)
  - FX_Fountain_JetDrop_00..15      (16 parabolic radial spray droplets from top nozzle)
  - FX_Fountain_Cascade_{t}_{d}_{i} (36 downward-accelerating foam streaks on all 12 falls)
  - FX_Fountain_Ripple_{t}_{d}_{i}  (24 expanding impact ripple rings on water basins)
  - FX_Fountain_SplashDrop_{t}_{d}_{i} (16 bouncing splash droplets around Tier 1 & Ground Pool)
  - FX_Fountain_BasinWave_0..2      (3 subtly breathing octagonal surface wave rings)

All static export meshes in `COL_Showcase_MainFountain` remain untouched & Roblox-QA clean.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys

import bmesh
import bpy
from bpy_extras import anim_utils

COL_FOUNTAIN_ANIM = "COL_Showcase_MainFountain_Anim"
FPS = 30
FRAME_START = 1
FRAME_END = 60
LOOP_LEN = 60


# ---------------------------------------------------------------------------
# Blender 5.3 Collection & Channelbag Helpers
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


# ---------------------------------------------------------------------------
# Flowing Ripple Shader Layer on M_Fountain_WaterClear
# ---------------------------------------------------------------------------

def _animate_water_shader(mat: bpy.types.Material | None) -> bool:
    if mat is None or mat.node_tree is None:
        return False
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return False

    # Clean up prior AnimWater_ nodes & stale shader animation
    if nt.animation_data is not None:
        old_act = nt.animation_data.action
        nt.animation_data_clear()
        if old_act is not None and old_act.users == 0:
            bpy.data.actions.remove(old_act)
    for node in list(nt.nodes):
        if node.name.startswith("AnimWater_"):
            nt.nodes.remove(node)

    # Restore direct NG_StudBump1x1 & base color connections cleanly before rebuilding
    stud_group = next(
        (n for n in nt.nodes if n.type == "GROUP" and n.node_tree and n.node_tree.name == "NG_StudBump1x1"),
        None,
    )

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    geom.name = "AnimWater_Geom"

    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.name = "AnimWater_Sep"
    nt.links.new(geom.outputs["Position"], sep.inputs["Vector"])

    # Vertical downward cascade wave: sin(Z * 2*pi/4.0 + phase), phase 0 -> 2*pi
    z_scale = nt.nodes.new("ShaderNodeMath")
    z_scale.name = "AnimWater_ZScale"
    z_scale.operation = "MULTIPLY"
    z_scale.inputs[1].default_value = (2.0 * math.pi) / 4.0
    nt.links.new(sep.outputs["Z"], z_scale.inputs[0])

    val_phase = nt.nodes.new("ShaderNodeValue")
    val_phase.name = "AnimWater_Phase"
    val_phase.outputs[0].default_value = 0.0
    val_phase.outputs[0].keyframe_insert("default_value", frame=FRAME_START)
    val_phase.outputs[0].default_value = 2.0 * math.pi
    val_phase.outputs[0].keyframe_insert("default_value", frame=FRAME_END + 1)

    z_add = nt.nodes.new("ShaderNodeMath")
    z_add.name = "AnimWater_ZAdd"
    z_add.operation = "ADD"
    nt.links.new(z_scale.outputs["Value"], z_add.inputs[0])
    nt.links.new(val_phase.outputs[0], z_add.inputs[1])

    z_sin = nt.nodes.new("ShaderNodeMath")
    z_sin.name = "AnimWater_ZSin"
    z_sin.operation = "SINE"
    nt.links.new(z_add.outputs["Value"], z_sin.inputs[0])

    z_map = nt.nodes.new("ShaderNodeMapRange")
    z_map.name = "AnimWater_ZMap"
    z_map.clamp = True
    z_map.inputs["From Min"].default_value = -1.0
    z_map.inputs["From Max"].default_value = 1.0
    z_map.inputs["To Min"].default_value = 0.0
    z_map.inputs["To Max"].default_value = 1.0
    nt.links.new(z_sin.outputs["Value"], z_map.inputs["Value"])

    # Horizontal circular ripple shimmer via Noise Texture offset around unit circle
    val_cos = nt.nodes.new("ShaderNodeValue")
    val_cos.name = "AnimWater_Cos"
    val_sin = nt.nodes.new("ShaderNodeValue")
    val_sin.name = "AnimWater_Sin"
    for f in range(FRAME_START, FRAME_END + 2, 4):
        ang = 2.0 * math.pi * ((f - FRAME_START) / float(LOOP_LEN))
        val_cos.outputs[0].default_value = 0.8 * math.cos(ang)
        val_cos.outputs[0].keyframe_insert("default_value", frame=f)
        val_sin.outputs[0].default_value = 0.8 * math.sin(ang)
        val_sin.outputs[0].keyframe_insert("default_value", frame=f)

    x_off = nt.nodes.new("ShaderNodeMath")
    x_off.name = "AnimWater_XOff"
    x_off.operation = "ADD"
    nt.links.new(sep.outputs["X"], x_off.inputs[0])
    nt.links.new(val_cos.outputs[0], x_off.inputs[1])

    y_off = nt.nodes.new("ShaderNodeMath")
    y_off.name = "AnimWater_YOff"
    y_off.operation = "ADD"
    nt.links.new(sep.outputs["Y"], y_off.inputs[0])
    nt.links.new(val_sin.outputs[0], y_off.inputs[1])

    comb_pos = nt.nodes.new("ShaderNodeCombineXYZ")
    comb_pos.name = "AnimWater_CombPos"
    nt.links.new(x_off.outputs["Value"], comb_pos.inputs["X"])
    nt.links.new(y_off.outputs["Value"], comb_pos.inputs["Y"])
    nt.links.new(sep.outputs["Z"], comb_pos.inputs["Z"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.name = "AnimWater_Noise"
    noise.inputs["Scale"].default_value = 0.55
    noise.inputs["Detail"].default_value = 2.0
    noise.inputs["Roughness"].default_value = 0.50
    nt.links.new(comb_pos.outputs["Vector"], noise.inputs["Vector"])

    # Combine 50/50 vertical cascade wave + horizontal noise ripple -> ripple_fac
    ripple_mix = nt.nodes.new("ShaderNodeMix")
    ripple_mix.name = "AnimWater_RippleMix"
    ripple_mix.data_type = "FLOAT"
    ripple_mix.inputs["Factor"].default_value = 0.50
    nt.links.new(z_map.outputs["Result"], ripple_mix.inputs["A"])
    nt.links.new(noise.outputs["Fac"], ripple_mix.inputs["B"])

    # Bump chained on top of NG_StudBump1x1
    bump = nt.nodes.new("ShaderNodeBump")
    bump.name = "AnimWater_Bump"
    bump.inputs["Strength"].default_value = 0.20
    bump.inputs["Distance"].default_value = 0.08
    nt.links.new(ripple_mix.outputs["Result"], bump.inputs["Height"])
    if stud_group is not None:
        nt.links.new(stud_group.outputs["Normal"], bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Subtle bright blue-white crest shimmer mixed with base water (#3C98C2 -> #78CEF0)
    shimmer_fac = nt.nodes.new("ShaderNodeMath")
    shimmer_fac.name = "AnimWater_ShimmerFac"
    shimmer_fac.operation = "MULTIPLY"
    shimmer_fac.inputs[1].default_value = 0.24
    nt.links.new(ripple_mix.outputs["Result"], shimmer_fac.inputs[0])

    col_mix = nt.nodes.new("ShaderNodeMix")
    col_mix.name = "AnimWater_ColorMix"
    col_mix.data_type = "RGBA"
    col_mix.inputs["A"].default_value = (0.045186, 0.313989, 0.533276, 1.0)  # #3C98C2 linear
    col_mix.inputs["B"].default_value = (0.187821, 0.617207, 0.871367, 1.0)  # #78CEF0 linear
    nt.links.new(shimmer_fac.outputs["Value"], col_mix.inputs["Factor"])
    nt.links.new(col_mix.outputs["Result"], bsdf.inputs["Base Color"])

    _set_fcurve_interp(nt.animation_data, interp="LINEAR")
    return True


# ---------------------------------------------------------------------------
# Lightweight Shared Mesh Builders
# ---------------------------------------------------------------------------

def _assign_mat(me: bpy.types.Mesh, mat: bpy.types.Material | None) -> None:
    if mat is not None:
        me.materials.append(mat)


def _make_box_mesh(
    name: str,
    sx: float,
    sy: float,
    sz: float,
    z_base_zero: bool = False,
    mat: bpy.types.Material | None = None,
) -> bpy.types.Mesh:
    bm = bmesh.new()
    z0 = 0.0 if z_base_zero else -0.5 * sz
    z1 = sz if z_base_zero else 0.5 * sz
    hx, hy = 0.5 * sx, 0.5 * sy
    vs = [
        bm.verts.new((-hx, -hy, z0)),
        bm.verts.new((hx, -hy, z0)),
        bm.verts.new((hx, hy, z0)),
        bm.verts.new((-hx, hy, z0)),
        bm.verts.new((-hx, -hy, z1)),
        bm.verts.new((hx, -hy, z1)),
        bm.verts.new((hx, hy, z1)),
        bm.verts.new((-hx, hy, z1)),
    ]
    for quad in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new(tuple(vs[i] for i in quad))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    _assign_mat(me, mat)
    return me


def _make_ripple_ring_mesh(
    name: str,
    outer_r: float = 0.5,
    thickness: float = 0.14,
    height: float = 0.16,
    mat: bpy.types.Material | None = None,
) -> bpy.types.Mesh:
    bm = bmesh.new()
    inner_r = max(0.05, outer_r - thickness)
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
    _assign_mat(me, mat)
    return me


def _make_oct_wave_ring_mesh(
    name: str,
    r_flat: float,
    diag_sum: float,
    band_width: float = 0.42,
    height: float = 0.06,
    mat: bpy.types.Material | None = None,
) -> bpy.types.Mesh:
    bm = bmesh.new()

    def oct_pts(rf: float, ds: float) -> list[tuple[float, float]]:
        d = ds - rf
        return [
            (rf, -d), (rf, d), (d, rf), (-d, rf),
            (-rf, d), (-rf, -d), (-d, -rf), (d, -rf),
        ]

    outer_xy = oct_pts(r_flat, diag_sum)
    inner_xy = oct_pts(r_flat - band_width, diag_sum - band_width * 1.4142)
    z0, z1 = 0.0, height

    ob = [bm.verts.new((x, y, z0)) for x, y in outer_xy]
    ot = [bm.verts.new((x, y, z1)) for x, y in outer_xy]
    ib = [bm.verts.new((x, y, z0)) for x, y in inner_xy]
    it = [bm.verts.new((x, y, z1)) for x, y in inner_xy]

    n = len(outer_xy)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ib[j], ib[i], it[i], it[j]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))
        bm.faces.new((ib[i], ib[j], ob[j], ob[i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    _assign_mat(me, mat)
    return me


# ---------------------------------------------------------------------------
# Main Animation Rig & Keyframing (96 Looping Studs Water Objects)
# ---------------------------------------------------------------------------

def _spawn_fx_object(
    col: bpy.types.Collection,
    name: str,
    mesh: bpy.types.Mesh,
    loc: tuple[float, float, float],
) -> bpy.types.Object:
    ob = bpy.data.objects.new(name, mesh)
    ob.location = loc
    col.objects.link(ob)
    return ob


def animate_main_fountain(
    parent_col: bpy.types.Collection,
    origin: tuple[float, float, float],
) -> dict[str, object]:
    """Build & keyframe seamless 60-frame fountain water animation under `parent_col`."""
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END

    cx = origin[0] + 0.5
    cy = origin[1] + 0.5
    cz = origin[2]

    anim_col = _reset_child_collection(parent_col, COL_FOUNTAIN_ANIM)

    mat_clear = bpy.data.materials.get("M_Fountain_WaterClear")
    mat_foam = bpy.data.materials.get("M_Fountain_WaterFoam") or mat_clear
    shader_animated = _animate_water_shader(mat_clear)

    me_geyser = _make_box_mesh("ME_Fountain_TopPulse", 0.95, 0.95, 2.8, z_base_zero=True, mat=mat_foam)
    me_drop = _make_box_mesh("ME_Fountain_Drop", 0.42, 0.42, 0.42, z_base_zero=False, mat=mat_foam)
    me_cascade = _make_box_mesh("ME_Fountain_CascadeStreak", 0.72, 0.72, 1.35, z_base_zero=False, mat=mat_foam)
    me_ripple = _make_ripple_ring_mesh("ME_Fountain_RippleRing", outer_r=0.5, thickness=0.14, height=0.16, mat=mat_foam)

    anim_count = 0

    # 1. Pulsing Top Geyser (1 object)
    geyser = _spawn_fx_object(anim_col, "FX_Fountain_TopPulse", me_geyser, (cx, cy, cz + 27.9))
    for f in range(FRAME_START, FRAME_END + 2, 2):
        t = ((f - FRAME_START) % LOOP_LEN) / float(LOOP_LEN)
        sz = 0.85 + 0.35 * math.sin(4.0 * math.pi * t)
        sxy = 0.92 + 0.14 * math.cos(4.0 * math.pi * t)
        geyser.scale = (sxy, sxy, sz)
        geyser.keyframe_insert("scale", frame=f)
    _set_fcurve_interp(geyser.animation_data, interp="BEZIER")
    anim_count += 1

    # 2. 16 Parabolic Top Spray Droplets (8 radial angles x 2 staggered)
    cycle_jet = 30
    for idx_ang in range(8):
        ang = idx_ang * (math.pi / 4.0)
        ca, sa = math.cos(ang), math.sin(ang)
        for j in range(2):
            phase = j * 15 + (idx_ang % 2) * 7
            ob = _spawn_fx_object(anim_col, f"FX_Fountain_JetDrop_{idx_ang * 2 + j:02d}", me_drop, (cx, cy, cz + 28.4))
            const_frames: set[int] = set()
            prev_u = -1.0
            for f in range(FRAME_START, FRAME_END + 2):
                u = ((f - FRAME_START + phase) % cycle_jet) / float(cycle_jet)
                if f > FRAME_START and u < prev_u:
                    const_frames.add(f - 1)
                prev_u = u
                r = 0.28 + (2.10 - 0.28) * u
                z = cz + 28.4 + 11.2 * u - 13.0 * (u * u)
                s = max(0.01, math.sin(math.pi * u))
                ob.location = (cx + ca * r, cy + sa * r, z)
                ob.scale = (s, s, s)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("scale", frame=f)
            _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
            anim_count += 1

    # 3. 36 Falling Cascade Foam Streaks (3 tiers x 4 directions x 3 staggered)
    cascade_specs = (
        (4.18, 26.7, 19.0),
        (8.18, 18.7, 11.0),
        (12.18, 10.7, 3.0),
    )
    cardinal_dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    cycle_cas = 30
    for t_idx, (rad, z_top, z_bot) in enumerate(cascade_specs):
        for d_idx, (dx, dy) in enumerate(cardinal_dirs):
            px = cx + dx * rad
            py = cy + dy * rad
            for s_idx in range(3):
                phase = s_idx * 10 + (d_idx % 2) * 3
                ob = _spawn_fx_object(
                    anim_col,
                    f"FX_Fountain_Cascade_{t_idx}_{d_idx}_{s_idx}",
                    me_cascade,
                    (px, py, cz + z_top),
                )
                const_frames = set()
                prev_u = -1.0
                for f in range(FRAME_START, FRAME_END + 2):
                    u = ((f - FRAME_START + phase) % cycle_cas) / float(cycle_cas)
                    if f > FRAME_START and u < prev_u:
                        const_frames.add(f - 1)
                    prev_u = u
                    drop_frac = 0.30 * u + 0.70 * (u * u)
                    z = cz + z_top - (z_top - z_bot) * drop_frac
                    fade = max(0.01, math.sin(math.pi * u))
                    sz = 0.45 + 0.85 * fade
                    ob.location = (px, py, z)
                    ob.scale = (fade, fade, sz)
                    ob.keyframe_insert("location", frame=f)
                    ob.keyframe_insert("scale", frame=f)
                _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
                anim_count += 1

    # 4. 24 Expanding Splash Ripple Rings (3 tiers x 4 directions x 2 staggered)
    ripple_specs = (
        (4.0, 19.06, 0.6, 2.1),
        (8.0, 11.06, 0.7, 2.5),
        (12.0, 3.06, 0.8, 3.6),
    )
    cycle_rip = 30
    for t_idx, (rad, z_surf, s_min, s_max) in enumerate(ripple_specs):
        for d_idx, (dx, dy) in enumerate(cardinal_dirs):
            px = cx + dx * rad
            py = cy + dy * rad
            for r_idx in range(2):
                phase = r_idx * 15 + t_idx * 4
                ob = _spawn_fx_object(
                    anim_col,
                    f"FX_Fountain_Ripple_{t_idx}_{d_idx}_{r_idx}",
                    me_ripple,
                    (px, py, cz + z_surf),
                )
                const_frames = set()
                prev_u = -1.0
                for f in range(FRAME_START, FRAME_END + 2):
                    u = ((f - FRAME_START + phase) % cycle_rip) / float(cycle_rip)
                    if f > FRAME_START and u < prev_u:
                        const_frames.add(f - 1)
                    prev_u = u
                    sxy = s_min + (s_max - s_min) * u
                    sz = max(0.02, (1.0 - u) * 0.9)
                    ob.scale = (sxy, sxy, sz)
                    ob.keyframe_insert("scale", frame=f)
                _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
                anim_count += 1

    # 5. 16 Bouncing Splash Droplets (Tier 1 & Ground Pool: 8 impact points x 2 droplets)
    splash_specs = (
        (1, 8.0, 11.1, 1.6),
        (2, 12.0, 3.1, 2.1),
    )
    cycle_spl = 20
    for t_tag, rad, z_base, arc_h in splash_specs:
        for d_idx, (dx, dy) in enumerate(cardinal_dirs):
            bx = cx + dx * rad
            by = cy + dy * rad
            perp_x, perp_y = -dy, dx
            for s_idx in range(2):
                side = -1.0 if s_idx == 0 else 1.0
                phase = s_idx * 10 + d_idx * 3
                ob = _spawn_fx_object(
                    anim_col,
                    f"FX_Fountain_SplashDrop_{t_tag}_{d_idx}_{s_idx}",
                    me_drop,
                    (bx, by, cz + z_base),
                )
                const_frames = set()
                prev_u = -1.0
                for f in range(FRAME_START, FRAME_END + 2):
                    u = ((f - FRAME_START + phase) % cycle_spl) / float(cycle_spl)
                    if f > FRAME_START and u < prev_u:
                        const_frames.add(f - 1)
                    prev_u = u
                    out_push = 0.85 * u
                    lat_push = side * 0.65 * u
                    x = bx + dx * out_push + perp_x * lat_push
                    y = by + dy * out_push + perp_y * lat_push
                    z = cz + z_base + 4.0 * arc_h * u * (1.0 - u)
                    s = max(0.01, 0.72 * math.sin(math.pi * u))
                    ob.location = (x, y, z)
                    ob.scale = (s, s, s)
                    ob.keyframe_insert("location", frame=f)
                    ob.keyframe_insert("scale", frame=f)
                _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
                anim_count += 1

    # 6. 3 Basin Surface Shimmer Rings (Ground Pool, Tier 1, Tier 2)
    basin_specs = (
        (14.5, 20.5, 3.05, 0.0),
        (7.5, 11.2, 11.05, 2.1),
        (4.0, 6.2, 19.05, 4.2),
    )
    for b_idx, (r_flat, diag_sum, z_base, phase_rad) in enumerate(basin_specs):
        me_wave = _make_oct_wave_ring_mesh(
            f"ME_Fountain_BasinWave_{b_idx}", r_flat, diag_sum, band_width=0.42, height=0.06, mat=mat_foam
        )
        ob = _spawn_fx_object(anim_col, f"FX_Fountain_BasinWave_{b_idx}", me_wave, (cx, cy, cz + z_base))
        for f in range(FRAME_START, FRAME_END + 2, 4):
            ang = 2.0 * math.pi * ((f - FRAME_START) / float(LOOP_LEN)) + phase_rad
            sxy = 1.0 + 0.025 * math.sin(ang)
            dz = 0.07 * math.cos(ang)
            ob.location = (cx, cy, cz + z_base + dz)
            ob.scale = (sxy, sxy, 1.0)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)
        _set_fcurve_interp(ob.animation_data, interp="BEZIER")
        anim_count += 1

    scene.frame_set(12)
    return {
        "anim_collection": COL_FOUNTAIN_ANIM,
        "anim_objects": anim_count,
        "fps": FPS,
        "frame_start": FRAME_START,
        "frame_end": FRAME_END,
        "shader_animated": shader_animated,
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Animate Main Studs Fountain Showcase")
    p.add_argument("--collection", type=str, default="COL_Showcase_MainFountain")
    p.add_argument("--origin", type=float, nargs=3, default=(1830.0, 134.0, 0.0))
    p.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    col = bpy.data.collections.get(args.collection)
    if col is None:
        raise RuntimeError(f"Collection not found: {args.collection}")
    res = animate_main_fountain(col, tuple(args.origin))
    print(f"FOUNTAIN_ANIM_SUMMARY={json.dumps(res)}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
