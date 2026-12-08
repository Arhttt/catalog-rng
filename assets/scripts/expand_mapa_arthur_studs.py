"""Non-destructive Stud-style map expansion for mapa_arthur_studs.blend (Blender 5.3).

Creates 4 large open zones + 360-degree connections inside `COL_Map_Expansion_Studs`
without modifying any original map collection.

Usage (headless):
  python .agents/skills/blender-core/scripts/run_in_blender.py --blend assets/blend/map/mapa_arthur_studs.blend assets/scripts/expand_mapa_arthur_studs.py -- --save assets/blend/map/mapa_arthur_studs.blend
"""

import argparse
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector


def _srgb_hex_to_linear(hex_str):
    h = hex_str.lstrip("#")
    vals = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in vals)


def _get_or_create_stud_node_group():
    """Shared procedural 1:1 beveled square stud bump node group driven by world Position & Normal."""
    ng_name = "NG_StudBump1x1"
    ng = bpy.data.node_groups.get(ng_name)
    if ng is None:
        ng = bpy.data.node_groups.new(ng_name, "ShaderNodeTree")
    ng.nodes.clear()
    if not any(item.item_type == "SOCKET" and item.in_out == "OUTPUT" and item.name == "Normal" for item in ng.interface.items_tree):
        ng.interface.new_socket(name="Normal", in_out="OUTPUT", socket_type="NodeSocketVector")

    out_node = ng.nodes.new("NodeGroupOutput")
    geom = ng.nodes.new("ShaderNodeNewGeometry")

    sep_n = ng.nodes.new("ShaderNodeSeparateXYZ")
    abs_n = ng.nodes.new("ShaderNodeVectorMath")
    abs_n.operation = "ABSOLUTE"

    gt_x = ng.nodes.new("ShaderNodeMath")
    gt_x.operation = "GREATER_THAN"
    gt_x.inputs[1].default_value = 0.707

    gt_y = ng.nodes.new("ShaderNodeMath")
    gt_y.operation = "GREATER_THAN"
    gt_y.inputs[1].default_value = 0.707

    sep_p = ng.nodes.new("ShaderNodeSeparateXYZ")

    # Z-facing: (Px, Py, 0) | X-facing: (Py, Pz, 0) | Y-facing: (Px, Pz, 0)
    comb_z = ng.nodes.new("ShaderNodeCombineXYZ")
    comb_x = ng.nodes.new("ShaderNodeCombineXYZ")
    comb_y = ng.nodes.new("ShaderNodeCombineXYZ")

    mix_xy = ng.nodes.new("ShaderNodeMix")
    mix_xy.data_type = "VECTOR"
    mix_all = ng.nodes.new("ShaderNodeMix")
    mix_all.data_type = "VECTOR"

    frac = ng.nodes.new("ShaderNodeVectorMath")
    frac.operation = "FRACTION"

    # Chebyshev square distance: max(|u - 0.5|, |v - 0.5|) -> modern beveled square stud
    sub_c = ng.nodes.new("ShaderNodeVectorMath")
    sub_c.operation = "SUBTRACT"
    sub_c.inputs[1].default_value = (0.5, 0.5, 0.0)

    abs_uv = ng.nodes.new("ShaderNodeVectorMath")
    abs_uv.operation = "ABSOLUTE"

    sep_uv = ng.nodes.new("ShaderNodeSeparateXYZ")

    sq_dist = ng.nodes.new("ShaderNodeMath")
    sq_dist.operation = "MAXIMUM"

    mrange = ng.nodes.new("ShaderNodeMapRange")
    mrange.clamp = True
    mrange.interpolation_type = "LINEAR"
    mrange.inputs["From Min"].default_value = 0.25
    mrange.inputs["From Max"].default_value = 0.34
    mrange.inputs["To Min"].default_value = 1.0
    mrange.inputs["To Max"].default_value = 0.0

    bump = ng.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.42
    bump.inputs["Distance"].default_value = 0.14

    ng.links.new(geom.outputs["Normal"], abs_n.inputs[0])
    ng.links.new(abs_n.outputs["Vector"], sep_n.inputs["Vector"])
    ng.links.new(sep_n.outputs["X"], gt_x.inputs[0])
    ng.links.new(sep_n.outputs["Y"], gt_y.inputs[0])

    ng.links.new(geom.outputs["Position"], sep_p.inputs["Vector"])
    ng.links.new(sep_p.outputs["X"], comb_z.inputs["X"])
    ng.links.new(sep_p.outputs["Y"], comb_z.inputs["Y"])
    ng.links.new(sep_p.outputs["Y"], comb_x.inputs["X"])
    ng.links.new(sep_p.outputs["Z"], comb_x.inputs["Y"])
    ng.links.new(sep_p.outputs["X"], comb_y.inputs["X"])
    ng.links.new(sep_p.outputs["Z"], comb_y.inputs["Y"])

    # If |Ny| > 0.707 choose comb_y else comb_z; then if |Nx| > 0.707 choose comb_x
    ng.links.new(gt_y.outputs["Value"], mix_xy.inputs["Factor"])
    ng.links.new(comb_z.outputs["Vector"], mix_xy.inputs["A"])
    ng.links.new(comb_y.outputs["Vector"], mix_xy.inputs["B"])

    ng.links.new(gt_x.outputs["Value"], mix_all.inputs["Factor"])
    ng.links.new(mix_xy.outputs["Result"], mix_all.inputs["A"])
    ng.links.new(comb_x.outputs["Vector"], mix_all.inputs["B"])

    ng.links.new(mix_all.outputs["Result"], frac.inputs[0])
    ng.links.new(frac.outputs["Vector"], sub_c.inputs[0])
    ng.links.new(sub_c.outputs["Vector"], abs_uv.inputs[0])
    ng.links.new(abs_uv.outputs["Vector"], sep_uv.inputs["Vector"])
    ng.links.new(sep_uv.outputs["X"], sq_dist.inputs[0])
    ng.links.new(sep_uv.outputs["Y"], sq_dist.inputs[1])
    ng.links.new(sq_dist.outputs["Value"], mrange.inputs["Value"])
    ng.links.new(mrange.outputs["Result"], bump.inputs["Height"])
    ng.links.new(bump.outputs["Normal"], out_node.inputs["Normal"])

    return ng


def _get_or_create_material(name, hex_color, roughness=0.45, alpha=1.0, stud_ng=None):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        bpy.data.materials.remove(mat)
    mat = bpy.data.materials.new(name)
    rl, gl, bl = _srgb_hex_to_linear(hex_color)
    mat.diffuse_color = (rl, gl, bl, alpha)

    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return mat

    bsdf.inputs["Base Color"].default_value = (rl, gl, bl, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if alpha < 0.99:
        bsdf.inputs["Alpha"].default_value = alpha

    if stud_ng is not None:
        gnode = nt.nodes.new("ShaderNodeGroup")
        gnode.node_tree = stud_ng
        nt.links.new(gnode.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def _reset_collection(name):
    old_col = bpy.data.collections.get(name)
    if old_col is not None:
        for ob in list(old_col.objects):
            me = ob.data if ob.type == "MESH" else None
            bpy.data.objects.remove(ob, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)
        bpy.data.collections.remove(old_col)
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def _add_box(bm, x0, x1, y0, y1, z0, z1, mat_idx=0):
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
        return
    vs = [
        bm.verts.new((x0, y0, z0)),
        bm.verts.new((x1, y0, z0)),
        bm.verts.new((x1, y1, z0)),
        bm.verts.new((x0, y1, z0)),
        bm.verts.new((x0, y0, z1)),
        bm.verts.new((x1, y0, z1)),
        bm.verts.new((x1, y1, z1)),
        bm.verts.new((x0, y1, z1)),
    ]
    for quad in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        f = bm.faces.new(tuple(vs[i] for i in quad))
        f.material_index = mat_idx


def _add_stairs_x(bm, x_low, x_high, y0, y1, z_low, z_high, step_h=1.0, mat_idx=0):
    steps = max(2, int(round(abs(z_high - z_low) / step_h)))
    dx = (x_high - x_low) / steps
    dz = (z_high - z_low) / steps
    for i in range(steps):
        xa = x_low + i * dx
        xb = x_low + (i + 1) * dx
        x_min, x_max = (xa, xb) if xa < xb else (xb, xa)
        z_top = z_low + (i + 1) * dz
        _add_box(bm, x_min, x_max, y0, y1, z_low - 1.5, z_top, mat_idx=mat_idx)


def _add_stairs_y(bm, x0, x1, y_low, y_high, z_low, z_high, step_h=1.0, mat_idx=0):
    steps = max(2, int(round(abs(z_high - z_low) / step_h)))
    dy = (y_high - y_low) / steps
    dz = (z_high - z_low) / steps
    for i in range(steps):
        ya = y_low + i * dy
        yb = y_low + (i + 1) * dy
        y_min, y_max = (ya, yb) if ya < yb else (yb, ya)
        z_top = z_low + (i + 1) * dz
        _add_box(bm, x0, x1, y_min, y_max, z_low - 1.5, z_top, mat_idx=mat_idx)


def _apply_packed_uv_01(bm):
    """Pack every face cleanly inside [0.02, 0.98] without overlap or zero-area UVs."""
    uv_layer = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    faces = list(bm.faces)
    n = max(1, len(faces))
    cols = max(1, math.ceil(math.sqrt(n)))
    rows = max(1, math.ceil(n / cols))
    margin = 0.02
    span = 1.0 - 2.0 * margin
    cw = span / cols
    ch = span / rows
    pad_u = cw * 0.1
    pad_v = ch * 0.1
    uw = cw - 2.0 * pad_u
    vh = ch - 2.0 * pad_v

    for idx, f in enumerate(faces):
        c = idx % cols
        r = idx // cols
        u0 = margin + c * cw + pad_u
        v0 = margin + r * ch + pad_v
        coords = ((u0, v0), (u0 + uw, v0), (u0 + uw, v0 + vh), (u0, v0 + vh))
        for li, loop in enumerate(f.loops):
            loop[uv_layer].uv = coords[li % 4]


def _finalize_bm_object(col, name, bm, materials):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _apply_packed_uv_01(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    if "UVMap" in me.uv_layers:
        me.uv_layers.active = me.uv_layers["UVMap"]
    me.calc_loop_triangles()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def _build_border_tree(col, name, cx, cy, z_base, scale, mat_wood, mat_leaf):
    bm = bmesh.new()
    s = scale
    _add_box(bm, cx - 1.5 * s, cx + 1.5 * s, cy - 1.5 * s, cy + 1.5 * s, z_base - 0.5, z_base + 8.0 * s, mat_idx=0)
    _add_box(bm, cx - 5.5 * s, cx + 5.5 * s, cy - 5.5 * s, cy + 5.5 * s, z_base + 7.5 * s, z_base + 12.5 * s, mat_idx=1)
    _add_box(bm, cx - 4.0 * s, cx + 4.0 * s, cy - 4.0 * s, cy + 4.0 * s, z_base + 12.0 * s, z_base + 16.0 * s, mat_idx=1)
    _add_box(bm, cx - 2.2 * s, cx + 2.2 * s, cy - 2.2 * s, cy + 2.2 * s, z_base + 15.6 * s, z_base + 18.4 * s, mat_idx=1)
    return _finalize_bm_object(col, name, bm, [mat_wood, mat_leaf])


def build_expansion():
    col = _reset_collection("COL_Map_Expansion_Studs")
    stud_ng = _get_or_create_stud_node_group()

    mats = {
        "grass": _get_or_create_material("M_Exp_Studs_Grass", "#799C71", roughness=0.45, stud_ng=stud_ng),
        "grass_dark": _get_or_create_material("M_Exp_Studs_GrassDark", "#698661", roughness=0.45, stud_ng=stud_ng),
        "cliff": _get_or_create_material("M_Exp_Studs_Cliff", "#6C584B", roughness=0.50, stud_ng=stud_ng),
        "cliff_dark": _get_or_create_material("M_Exp_Studs_CliffDark", "#564236", roughness=0.52, stud_ng=stud_ng),
        "stone": _get_or_create_material("M_Exp_Studs_Stone", "#A3A2A5", roughness=0.42, stud_ng=stud_ng),
        "trim": _get_or_create_material("M_Exp_Studs_Trim", "#D3BE96", roughness=0.38, stud_ng=stud_ng),
        "sand": _get_or_create_material("M_Exp_Studs_Sand", "#FFFFCC", roughness=0.48, stud_ng=stud_ng),
        "wood": _get_or_create_material("M_Exp_Studs_Wood", "#7E683F", roughness=0.48, stud_ng=stud_ng),
        "water": _get_or_create_material("M_Exp_Smooth_Water", "#527CAE", roughness=0.15, alpha=0.95, stud_ng=None),
    }

    created_objs = []

    # ZONA 1: Grande Prado Aberto Oeste (Z_top = 18.10)
    bm = bmesh.new()
    _add_box(bm, -340.0, -135.0, -120.0, 130.0, 16.10, 18.10)
    _add_box(bm, -135.0, -102.0, 46.0, 74.0, 16.10, 18.10)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_WestMeadow_Grass", bm, [mats["grass"]]))

    bm = bmesh.new()
    _add_box(bm, -340.0, -135.0, -120.0, 130.0, -22.0, 16.10)
    _add_box(bm, -352.0, -340.0, -120.0, 136.0, -22.0, 10.0)
    _add_box(bm, -360.0, -352.0, -120.0, 142.0, -22.0, 2.0)
    _add_box(bm, -340.0, -142.0, 130.0, 138.0, -22.0, 10.0)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_WestMeadow_Cliff", bm, [mats["cliff"]]))

    bm = bmesh.new()
    _add_stairs_x(bm, -62.0, -102.0, 49.0, 71.0, 1.0, 18.10, step_h=1.0, mat_idx=0)
    _add_box(bm, -102.0, -62.0, 47.0, 49.0, 1.0, 20.5, mat_idx=1)
    _add_box(bm, -102.0, -62.0, 71.0, 73.0, 1.0, 20.5, mat_idx=1)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_WestMeadow_Stairs", bm, [mats["stone"], mats["trim"]]))

    bm = bmesh.new()
    _add_box(bm, -245.0, -102.0, 53.0, 67.0, 17.90, 18.30, mat_idx=0)
    _add_box(bm, -245.0, -231.0, -120.0, 53.0, 17.90, 18.30, mat_idx=0)
    _add_box(bm, -245.0, -231.0, 67.0, 130.0, 17.90, 18.30, mat_idx=0)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_WestMeadow_Path", bm, [mats["stone"]]))

    # ZONA 2: Orla, Praia Ampliada & Mar Norte
    bm = bmesh.new()
    _add_box(bm, -340.0, -142.0, 138.0, 236.0, -16.0, -1.69)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_WestBeach_Sand", bm, [mats["sand"]]))

    bm = bmesh.new()
    _add_stairs_y(bm, -245.0, -231.0, 176.0, 130.0, -1.69, 18.10, step_h=1.0, mat_idx=0)
    _add_box(bm, -245.0, -231.0, 176.0, 212.0, -2.0, -1.30, mat_idx=0)
    _add_box(bm, -247.0, -245.0, 130.0, 212.0, -2.0, 19.6, mat_idx=1)
    _add_box(bm, -231.0, -229.0, 130.0, 212.0, -2.0, 19.6, mat_idx=1)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_WestBeach_Boardwalk", bm, [mats["wood"], mats["trim"]]))

    bm = bmesh.new()
    _add_box(bm, 252.0, 520.0, 184.0, 250.0, -16.0, -1.69)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_EastBeach_Sand", bm, [mats["sand"]]))

    bm = bmesh.new()
    _add_stairs_y(bm, 418.0, 434.0, 212.0, 168.0, -1.69, 19.15, step_h=1.0, mat_idx=0)
    _add_box(bm, 418.0, 434.0, 212.0, 244.0, -2.0, -1.30, mat_idx=0)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_EastBeach_Stairs", bm, [mats["wood"]]))

    for nm, (x0, x1, y0, y1) in (
        ("SM_Exp_NorthOcean_West", (-400.0, -102.5, 192.0, 460.0)),
        ("SM_Exp_NorthOcean_North", (-102.5, 215.5, 382.5, 460.0)),
        ("SM_Exp_NorthOcean_East", (215.5, 580.0, 192.0, 460.0)),
    ):
        bm = bmesh.new()
        _add_box(bm, x0, x1, y0, y1, -22.0, -2.89)
        created_objs.append(_finalize_bm_object(col, nm, bm, [mats["water"]]))

    # ZONA 3: Esplanada Leste Aberta & Planalto Leste-Sul (zero overlap de quinas)
    bm = bmesh.new()
    _add_box(bm, 332.0, 520.0, 40.0, 168.0, 17.15, 19.15, mat_idx=0)
    _add_box(bm, 517.0, 520.0, 40.0, 165.0, 19.15, 21.15, mat_idx=1)
    _add_box(bm, 332.0, 418.0, 165.0, 168.0, 19.15, 21.15, mat_idx=1)
    _add_box(bm, 434.0, 520.0, 165.0, 168.0, 19.15, 21.15, mat_idx=1)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_EastPlaza_Stone", bm, [mats["stone"], mats["trim"]]))

    bm = bmesh.new()
    _add_box(bm, 332.0, 520.0, -60.0, 40.0, 17.15, 19.15)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_EastPlaza_Grass", bm, [mats["grass"]]))

    bm = bmesh.new()
    _add_box(bm, 362.0, 520.0, -240.0, -64.0, 30.55, 32.55)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_EastSouth_Grass", bm, [mats["grass"]]))

    bm = bmesh.new()
    _add_stairs_y(bm, 420.0, 436.0, -32.0, -64.0, 19.15, 32.55, step_h=1.0, mat_idx=0)
    _add_box(bm, 418.0, 420.0, -64.0, -32.0, 19.15, 34.0, mat_idx=1)
    _add_box(bm, 436.0, 438.0, -64.0, -32.0, 19.15, 34.0, mat_idx=1)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_EastSouth_Stairs", bm, [mats["stone"], mats["trim"]]))

    bm = bmesh.new()
    _add_box(bm, 332.0, 520.0, -60.0, 168.0, -22.0, 17.15)
    _add_box(bm, 362.0, 520.0, -240.0, -64.0, -22.0, 30.55)
    _add_box(bm, 520.0, 530.0, -240.0, 168.0, -22.0, 10.0)
    _add_box(bm, 530.0, 538.0, -240.0, 174.0, -22.0, 2.0)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_East_Cliff", bm, [mats["cliff"]]))

    # ZONA 4: Grande Planalto Sul, Arena Aberta & Ponte 360 graus
    bm = bmesh.new()
    _add_box(bm, -340.0, -117.0, -363.0, -124.0, 30.55, 32.55)
    _add_box(bm, -340.0, 71.0, -470.0, -363.0, 30.55, 32.55)
    _add_box(bm, 278.5, 520.0, -470.0, -240.0, 30.55, 32.55)
    _add_box(bm, -340.0, 520.0, -640.0, -470.0, 30.55, 32.55)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_SouthHighlands_Grass", bm, [mats["grass"]]))

    bm = bmesh.new()
    _add_box(bm, -340.0, -117.0, -363.0, -124.0, -22.0, 30.55)
    _add_box(bm, -340.0, 71.0, -470.0, -363.0, -22.0, 30.55)
    _add_box(bm, 278.5, 520.0, -470.0, -240.0, -22.0, 30.55)
    _add_box(bm, -340.0, 520.0, -640.0, -470.0, -22.0, 30.55)
    _add_box(bm, -352.0, -340.0, -640.0, -124.0, -22.0, 18.0)
    _add_box(bm, 520.0, 530.0, -640.0, -240.0, -22.0, 18.0)
    _add_box(bm, -352.0, 530.0, -650.0, -640.0, -22.0, 18.0)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_SouthHighlands_Cliff", bm, [mats["cliff"]]))

    bm = bmesh.new()
    _add_stairs_y(bm, -250.0, -232.0, -120.0, -154.0, 18.10, 32.55, step_h=1.0, mat_idx=0)
    _add_box(bm, -252.0, -250.0, -154.0, -120.0, 18.10, 34.0, mat_idx=1)
    _add_box(bm, -232.0, -230.0, -154.0, -120.0, 18.10, 34.0, mat_idx=1)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_SouthWest_Stairs", bm, [mats["stone"], mats["trim"]]))

    bm = bmesh.new()
    _add_box(bm, 80.0, 220.0, -620.0, -500.0, 32.45, 32.85, mat_idx=0)
    _add_box(bm, 76.0, 224.0, -624.0, -620.0, 32.45, 33.45, mat_idx=1)
    _add_box(bm, 76.0, 224.0, -500.0, -496.0, 32.45, 33.45, mat_idx=1)
    _add_box(bm, 76.0, 80.0, -620.0, -500.0, 32.45, 33.45, mat_idx=1)
    _add_box(bm, 220.0, 224.0, -620.0, -500.0, 32.45, 33.45, mat_idx=1)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_SouthArena_Plaza", bm, [mats["stone"], mats["trim"]]))

    bm = bmesh.new()
    _add_box(bm, 285.0, 303.0, -242.0, -130.0, 31.8, 32.75, mat_idx=0)
    _add_box(bm, 283.5, 285.0, -242.0, -130.0, 31.8, 35.0, mat_idx=1)
    _add_box(bm, 303.0, 304.5, -242.0, -130.0, 31.8, 35.0, mat_idx=1)
    _add_box(bm, 284.0, 304.0, -220.0, -214.0, -10.0, 31.8, mat_idx=2)
    _add_box(bm, 284.0, 304.0, -189.0, -183.0, -10.0, 31.8, mat_idx=2)
    _add_box(bm, 284.0, 304.0, -158.0, -152.0, -10.0, 31.8, mat_idx=2)
    created_objs.append(_finalize_bm_object(col, "SM_Exp_LakeBridge", bm, [mats["wood"], mats["trim"], mats["cliff_dark"]]))

    # Moldura Leve de Bordas (16 arvores em blocos de Studs nas quinas externas)
    tree_spots = [
        (-324.0, 112.0, 18.10, 1.3),
        (-324.0, 10.0, 18.10, 1.4),
        (-324.0, -96.0, 18.10, 1.2),
        (-160.0, 112.0, 18.10, 1.1),
        (-322.0, -200.0, 32.55, 1.3),
        (-322.0, -340.0, 32.55, 1.4),
        (-322.0, -490.0, 32.55, 1.3),
        (-322.0, -618.0, 32.55, 1.4),
        (-140.0, -622.0, 32.55, 1.2),
        (20.0, -622.0, 32.55, 1.3),
        (280.0, -622.0, 32.55, 1.3),
        (498.0, -618.0, 32.55, 1.4),
        (500.0, -420.0, 32.55, 1.3),
        (500.0, -190.0, 32.55, 1.3),
        (500.0, -30.0, 19.15, 1.2),
        (500.0, 146.0, 19.15, 1.1),
    ]
    for idx, (tx, ty, tz, sc) in enumerate(tree_spots, 1):
        created_objs.append(
            _build_border_tree(col, f"SM_Exp_BorderTree_{idx:02d}", tx, ty, tz, sc, mats["wood"], mats["grass_dark"])
        )

    cam = bpy.data.objects.get("CAM_MapOverview")
    if cam and cam.data:
        cam.data.clip_end = 6000.0
        cam.location = Vector((720.0, -780.0, 480.0))
        target = Vector((90.0, -100.0, 20.0))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()

    bpy.context.view_layer.update()
    total_tris = sum(len(o.data.loop_triangles) for o in created_objs)
    return {
        "collection": col.name,
        "objects_created": [o.name for o in created_objs],
        "object_count": len(created_objs),
        "expansion_tris": total_tris,
    }


def _parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", help="Output .blend path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    res = build_expansion()
    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(args.save))
    print(json.dumps(res))
