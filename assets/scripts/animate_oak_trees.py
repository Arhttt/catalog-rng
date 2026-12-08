"""Seamless 60-frame (2.0s @ 30 FPS) wind animation for all Studs Oak Tree leaves.

Applies vertex-weighted Geometry Nodes wind sway (`GN_OakLeafWind`) across every Oak Tree
instance in `mapa_arthur_studs.blend` (54 trees across `COL_Showcase_OakTrees`,
`COL_Showcase_Mountain`, and `COL_Map_V2_Rounded`), while keeping 100% of trunk/branch
vertices and bark-leaf boundary vertices rigidly pinned (`leaf_wind_weight = 0.0`).

Also adds 15 gently drifting beveled-stud falling leaves inside
`COL_Showcase_OakTrees_Anim` (child of `COL_Showcase_OakTrees`).

Usage (headless, in-place update without unlinking map instances):
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b ^
    assets/blend/map/mapa_arthur_studs.blend --python-exit-code 1 ^
    -P assets/scripts/animate_oak_trees.py -- --save assets/blend/map/mapa_arthur_studs.blend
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

COL_OAK_SHOWCASE = "COL_Showcase_OakTrees"
COL_OAK_ANIM = "COL_Showcase_OakTrees_Anim"
COL_MAP_V2 = "COL_Map_V2_Rounded"
COL_MAP_V2_TREE_ANIM = "COL_Map_V2_Rounded_TreeAnim"
GN_WIND_NAME = "GN_OakLeafWind"
MOD_WIND_NAME = "OakLeafWind"
ATTR_WEIGHT_NAME = "leaf_wind_weight"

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
# Step 1A: Bake Topological Leaf Wind Weights (`leaf_wind_weight`)
# ---------------------------------------------------------------------------

def _bake_leaf_wind_weights(mesh: bpy.types.Mesh) -> dict[str, int | float]:
    n_verts = len(mesh.vertices)
    if n_verts == 0:
        return {"verts": 0, "pinned_bark_verts": 0, "leaf_verts": 0, "max_weight": 0.0}

    bark_slots = {i for i, m in enumerate(mesh.materials) if m and "Bark" in m.name}
    dist = [-1] * n_verts

    for poly in mesh.polygons:
        if poly.material_index in bark_slots:
            for vi in poly.vertices:
                dist[vi] = 0

    adj: list[list[int]] = [[] for _ in range(n_verts)]
    for edge in mesh.edges:
        u, v = edge.vertices[0], edge.vertices[1]
        adj[u].append(v)
        adj[v].append(u)

    q = deque(i for i, d in enumerate(dist) if d == 0)
    while q:
        cur = q.popleft()
        nd = dist[cur] + 1
        for nb in adj[cur]:
            if dist[nb] == -1:
                dist[nb] = nd
                q.append(nb)

    leaf_zs = [mesh.vertices[i].co.z for i, d in enumerate(dist) if d > 0]
    z_min_leaf = min(leaf_zs) if leaf_zs else 0.0
    z_max_leaf = max(leaf_zs) if leaf_zs else 1.0
    z_span = max(1.0, z_max_leaf - z_min_leaf)

    hop_table = (0.00, 0.25, 0.55, 0.82)
    weights = [0.0] * n_verts
    pinned = 0
    leaf_cnt = 0

    for i, d in enumerate(dist):
        if d <= 0:
            pinned += 1
            continue
        leaf_cnt += 1
        base_w = hop_table[d] if d < len(hop_table) else 1.00
        h_frac = (mesh.vertices[i].co.z - z_min_leaf) / z_span
        h_frac = 0.0 if h_frac < 0.0 else (1.0 if h_frac > 1.0 else h_frac)
        weights[i] = base_w * (0.55 + 0.45 * h_frac)

    old_attr = mesh.attributes.get(ATTR_WEIGHT_NAME)
    if old_attr is not None:
        mesh.attributes.remove(old_attr)
    attr = mesh.attributes.new(name=ATTR_WEIGHT_NAME, type="FLOAT", domain="POINT")
    attr.data.foreach_set("value", weights)
    mesh.update()

    return {
        "verts": n_verts,
        "pinned_bark_verts": pinned,
        "leaf_verts": leaf_cnt,
        "max_weight": max(weights) if weights else 0.0,
    }


# ---------------------------------------------------------------------------
# Step 1B: Geometry Nodes Wind Modifier (`GN_OakLeafWind`)
# ---------------------------------------------------------------------------

def _math_op(
    nt: bpy.types.NodeTree,
    operation: str,
    in0: bpy.types.NodeSocket | float,
    in1: bpy.types.NodeSocket | float | None = None,
) -> bpy.types.NodeSocket:
    node = nt.nodes.new("ShaderNodeMath")
    node.operation = operation
    if isinstance(in0, (int, float)):
        node.inputs[0].default_value = float(in0)
    else:
        nt.links.new(in0, node.inputs[0])
    if in1 is not None:
        if isinstance(in1, (int, float)):
            node.inputs[1].default_value = float(in1)
        else:
            nt.links.new(in1, node.inputs[1])
    return node.outputs[0]


def _build_wind_geometry_nodes() -> bpy.types.NodeTree:
    ng = bpy.data.node_groups.get(GN_WIND_NAME)
    if ng is not None:
        if ng.animation_data is not None:
            old_act = ng.animation_data.action
            ng.animation_data_clear()
            if old_act is not None and old_act.users == 0:
                bpy.data.actions.remove(old_act)
        ng.nodes.clear()
        ng.interface.clear()
    else:
        ng = bpy.data.node_groups.new(GN_WIND_NAME, "GeometryNodeTree")

    ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    n_in = ng.nodes.new("NodeGroupInput")
    n_out = ng.nodes.new("NodeGroupOutput")

    # Single seamless 60-frame looping clock (0 -> 2*pi across frames 1..61)
    n_phase = ng.nodes.new("ShaderNodeValue")
    n_phase.name = "Wind_Phase"
    n_phase.outputs[0].default_value = 0.0
    n_phase.outputs[0].keyframe_insert("default_value", frame=FRAME_START)
    n_phase.outputs[0].default_value = 2.0 * math.pi
    n_phase.outputs[0].keyframe_insert("default_value", frame=FRAME_END + 1)
    _set_fcurve_interp(ng.animation_data, interp="LINEAR")
    s_phase = n_phase.outputs[0]

    # Object origin (world spatial phase variation across all 54 trees)
    n_self = ng.nodes.new("GeometryNodeSelfObject")
    n_obj_info = ng.nodes.new("GeometryNodeObjectInfo")
    n_obj_info.transform_space = "ORIGINAL"
    ng.links.new(n_self.outputs["Self Object"], n_obj_info.inputs["Object"])

    n_sep_obj = ng.nodes.new("ShaderNodeSeparateXYZ")
    ng.links.new(n_obj_info.outputs["Location"], n_sep_obj.inputs["Vector"])
    ox, oy = n_sep_obj.outputs["X"], n_sep_obj.outputs["Y"]

    # Local vertex position
    n_pos = ng.nodes.new("GeometryNodeInputPosition")
    n_sep_pos = ng.nodes.new("ShaderNodeSeparateXYZ")
    ng.links.new(n_pos.outputs["Position"], n_sep_pos.inputs["Vector"])
    lx, ly, lz = n_sep_pos.outputs["X"], n_sep_pos.outputs["Y"], n_sep_pos.outputs["Z"]

    # Primary traveling gust: arg1 = Wind_Phase - (ox*0.035 + oy*0.025 + lx*0.10 + ly*0.08 + lz*0.12)
    p1 = _math_op(ng, "ADD", _math_op(ng, "MULTIPLY", ox, 0.035), _math_op(ng, "MULTIPLY", oy, 0.025))
    p2 = _math_op(ng, "ADD", _math_op(ng, "MULTIPLY", lx, 0.10), _math_op(ng, "MULTIPLY", ly, 0.08))
    p_sum1 = _math_op(ng, "ADD", _math_op(ng, "ADD", p1, p2), _math_op(ng, "MULTIPLY", lz, 0.12))
    arg1 = _math_op(ng, "SUBTRACT", s_phase, p_sum1)

    gust_x = _math_op(ng, "MULTIPLY", _math_op(ng, "SINE", arg1), 0.58)
    gust_y = _math_op(ng, "MULTIPLY", _math_op(ng, "SINE", _math_op(ng, "ADD", arg1, 0.7)), 0.28)
    gust_z = _math_op(ng, "MULTIPLY", _math_op(ng, "COSINE", arg1), 0.16)

    # Secondary leaf-clump flutter: arg2 = Wind_Phase*2.0 + (ox*0.09 + lx*0.34 - ly*0.28 + lz*0.30)
    f1 = _math_op(ng, "ADD", _math_op(ng, "MULTIPLY", ox, 0.09), _math_op(ng, "MULTIPLY", lx, 0.34))
    f2 = _math_op(ng, "SUBTRACT", _math_op(ng, "MULTIPLY", lz, 0.30), _math_op(ng, "MULTIPLY", ly, 0.28))
    arg2 = _math_op(ng, "ADD", _math_op(ng, "MULTIPLY", s_phase, 2.0), _math_op(ng, "ADD", f1, f2))

    flut_x = _math_op(ng, "MULTIPLY", _math_op(ng, "SINE", arg2), 0.18)
    flut_y = _math_op(ng, "MULTIPLY", _math_op(ng, "COSINE", arg2), 0.16)
    flut_z = _math_op(ng, "MULTIPLY", _math_op(ng, "SINE", _math_op(ng, "ADD", arg2, 1.1)), 0.14)

    # Combine & scale by named vertex attribute `leaf_wind_weight`
    n_attr = ng.nodes.new("GeometryNodeInputNamedAttribute")
    n_attr.data_type = "FLOAT"
    n_attr.inputs["Name"].default_value = ATTR_WEIGHT_NAME
    s_w = n_attr.outputs["Attribute"]

    off_x = _math_op(ng, "MULTIPLY", _math_op(ng, "ADD", gust_x, flut_x), s_w)
    off_y = _math_op(ng, "MULTIPLY", _math_op(ng, "ADD", gust_y, flut_y), s_w)
    off_z = _math_op(ng, "MULTIPLY", _math_op(ng, "ADD", gust_z, flut_z), s_w)

    n_comb = ng.nodes.new("ShaderNodeCombineXYZ")
    ng.links.new(off_x, n_comb.inputs["X"])
    ng.links.new(off_y, n_comb.inputs["Y"])
    ng.links.new(off_z, n_comb.inputs["Z"])

    # Rotate world-space wind gust vector into each rotated tree's local space
    n_inv_rot = ng.nodes.new("FunctionNodeInvertRotation")
    ng.links.new(n_obj_info.outputs["Rotation"], n_inv_rot.inputs["Rotation"])

    n_rot_vec = ng.nodes.new("FunctionNodeRotateVector")
    ng.links.new(n_comb.outputs["Vector"], n_rot_vec.inputs["Vector"])
    ng.links.new(n_inv_rot.outputs["Rotation"], n_rot_vec.inputs["Rotation"])

    n_set_pos = ng.nodes.new("GeometryNodeSetPosition")
    ng.links.new(n_in.outputs["Geometry"], n_set_pos.inputs["Geometry"])
    ng.links.new(n_rot_vec.outputs["Vector"], n_set_pos.inputs["Offset"])
    ng.links.new(n_set_pos.outputs["Geometry"], n_out.inputs["Geometry"])

    return ng


# ---------------------------------------------------------------------------
# Step 1C: Drifting Showcase Falling Leaves (`COL_Showcase_OakTrees_Anim`)
# ---------------------------------------------------------------------------

def _make_leaf_tile_mesh(name: str, mat: bpy.types.Material | None) -> bpy.types.Mesh:
    bm = bmesh.new()
    hx, hy, hz = 0.275, 0.275, 0.08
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
    if mat is not None:
        me.materials.append(mat)
    return me


def _get_shared_leaf_meshes() -> list[bpy.types.Mesh]:
    leaf_mats = [
        bpy.data.materials.get("M_Oak_LeafMid"),
        bpy.data.materials.get("M_Oak_LeafSun"),
        bpy.data.materials.get("M_Oak_LeafBright"),
    ]
    out: list[bpy.types.Mesh] = []
    for i, mat in enumerate(leaf_mats):
        mname = f"ME_OakWind_DriftLeaf_{i}"
        me = bpy.data.meshes.get(mname)
        if me is None:
            me = _make_leaf_tile_mesh(mname, mat)
        out.append(me)
    return out


def _build_drifting_leaves_for_collection(
    parent_col: bpy.types.Collection,
    anim_col_name: str,
    tree_specs: list[tuple[bpy.types.Object, int]],
    prefix: str,
) -> int:
    anim_col = _reset_child_collection(parent_col, anim_col_name)
    leaf_meshes = _get_shared_leaf_meshes()

    spawned = 0
    for t_idx, (tree_ob, leaves_count) in enumerate(tree_specs):
        max_z = max(v.co.z for v in tree_ob.data.vertices)
        z_start = 0.72 * max_z
        ox, oy, oz = tree_ob.location.x, tree_ob.location.y, tree_ob.location.z

        for l_idx in range(leaves_count):
            ang = t_idx * 1.15 + l_idx * (2.0 * math.pi / max(1, leaves_count))
            rad = 3.2 + ((t_idx + l_idx) % 3) * 1.3
            sx0 = ox + math.cos(ang) * rad
            sy0 = oy + math.sin(ang) * rad
            sz0 = oz + z_start + (l_idx - 1) * 1.6
            drift_dist = 8.0 + ((t_idx + l_idx) % 4) * 1.0
            phase = (t_idx * 12 + l_idx * 20) % LOOP_LEN

            me = leaf_meshes[(t_idx + l_idx) % len(leaf_meshes)]
            ob = bpy.data.objects.new(f"{prefix}_{t_idx}_{l_idx}", me)
            ob.location = (sx0, sy0, sz0)
            anim_col.objects.link(ob)

            const_frames: set[int] = set()
            prev_u = -1.0
            for f in range(FRAME_START, FRAME_END + 2):
                u = ((f - FRAME_START + phase) % LOOP_LEN) / float(LOOP_LEN)
                if f > FRAME_START and u < prev_u:
                    const_frames.add(f - 1)
                prev_u = u

                sway_lat = 1.4 * math.sin(4.0 * math.pi * u + l_idx * 1.3)
                lx = sx0 + drift_dist * u
                ly = sy0 + drift_dist * 0.35 * u + sway_lat
                lz = sz0 - (sz0 - (oz + 0.35)) * u + 0.45 * math.sin(6.0 * math.pi * u)

                s = max(0.01, math.sin(math.pi * u))
                ob.location = (lx, ly, lz)
                ob.rotation_euler = (
                    0.55 * math.sin(4.0 * math.pi * u + l_idx),
                    0.65 * math.cos(4.0 * math.pi * u + t_idx),
                    0.90 * math.sin(2.0 * math.pi * u + l_idx),
                )
                ob.scale = (s, s, s)
                ob.keyframe_insert("location", frame=f)
                ob.keyframe_insert("rotation_euler", frame=f)
                ob.keyframe_insert("scale", frame=f)

            _set_fcurve_interp(ob.animation_data, interp="LINEAR", constant_frames=const_frames)
            spawned += 1

    return spawned


# ---------------------------------------------------------------------------
# Entry Point: Animate All Oak Trees Across the Entire Scene
# ---------------------------------------------------------------------------

def animate_all_oak_trees() -> dict[str, object]:
    """Bake wind weights, attach `GN_OakLeafWind` to all Oak Trees, and add showcase & map leaf drift."""
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start = FRAME_START
    scene.frame_end = FRAME_END

    oak_meshes = sorted(
        (m for m in bpy.data.meshes if m.name.startswith("SM_OakTree_")),
        key=lambda m: m.name,
    )
    if not oak_meshes:
        raise RuntimeError("No SM_OakTree_* meshes found in bpy.data.meshes")

    weight_stats: dict[str, dict[str, int | float]] = {}
    for me in oak_meshes:
        weight_stats[me.name] = _bake_leaf_wind_weights(me)

    ng = _build_wind_geometry_nodes()

    oak_mesh_set = set(oak_meshes)
    animated_trees = 0
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.data in oak_mesh_set:
            mod = ob.modifiers.get(MOD_WIND_NAME)
            if mod is None or mod.type != "NODES":
                if mod is not None:
                    ob.modifiers.remove(mod)
                mod = ob.modifiers.new(name=MOD_WIND_NAME, type="NODES")
            mod.node_group = ng
            animated_trees += 1

    oak_col = bpy.data.collections.get(COL_OAK_SHOWCASE)
    drifting_leaves = 0
    if oak_col is not None:
        showcase_objs = sorted(
            (ob for ob in oak_col.objects if ob.type == "MESH" and ob.data and ob.data.name.startswith("SM_OakTree_")),
            key=lambda o: o.name,
        )
        drifting_leaves = _build_drifting_leaves_for_collection(
            oak_col,
            COL_OAK_ANIM,
            [(ob, 3) for ob in showcase_objs],
            prefix="FX_OakLeaf",
        )

    map_col = bpy.data.collections.get(COL_MAP_V2)
    map_v2_trees = 0
    map_v2_drifting_leaves = 0
    if map_col is not None:
        map_trees = sorted(
            (ob for ob in map_col.objects if ob.type == "MESH" and ob.data and ob.data in oak_mesh_set),
            key=lambda o: o.name,
        )
        map_v2_trees = len(map_trees)
        meadow_trees = [ob for ob in map_trees if ob.name.startswith("SM_MapV2_MeadowTree_")]
        mtn_trees = [ob for ob in map_trees if ob.name.startswith("SM_MapV2_MtnTree_")]
        map_specs: list[tuple[bpy.types.Object, int]] = [(ob, 2) for ob in meadow_trees]
        map_specs.extend((mtn_trees[i], 1) for i in range(0, len(mtn_trees), 3))
        map_v2_drifting_leaves = _build_drifting_leaves_for_collection(
            map_col,
            COL_MAP_V2_TREE_ANIM,
            map_specs,
            prefix="FX_MapV2_OakLeaf",
        )

    scene.frame_set(15)
    return {
        "oak_meshes": len(oak_meshes),
        "animated_trees": animated_trees,
        "map_v2_trees": map_v2_trees,
        "drifting_leaves": drifting_leaves,
        "map_v2_drifting_leaves": map_v2_drifting_leaves,
        "fps": FPS,
        "frames": [FRAME_START, FRAME_END],
        "weight_stats": weight_stats,
    }


def _parse_args() -> argparse.Namespace:
    argv = sys.argv
    argv = argv[argv.index("--") + 1 :] if "--" in argv else []
    p = argparse.ArgumentParser(description="Animate all Studs Oak Tree leaves with wind")
    p.add_argument("--save", type=str, default="", help="Optional .blend output path")
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    summary = animate_all_oak_trees()
    print(f"OAK_ANIM_SUMMARY={json.dumps(summary)}")
    if args.save:
        out_path = os.path.abspath(args.save)
        bpy.ops.wm.save_as_mainfile(filepath=out_path)
        print(f"SAVED_BLEND={out_path}")
