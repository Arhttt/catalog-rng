"""Build mapa_arthur_studs.blend with crowded center landmarks/props spread across the expanded island.

Keeps 100% of original asset proportions (1:1 R6 scale) and moves selected models/clusters
from the crowded central red-box area into `COL_Map_Relocated_Props` with bottom-center pivots.

Usage (headless):
  python .agents/skills/blender-core/scripts/run_in_blender.py assets/scripts/build_spread_mapa_arthur.py -- --rbxm "C:\\Users\\Administrator\\Downloads\\mapa arthur.rbxm" --out "assets/blend/map/mapa_arthur_studs.blend"
"""

import argparse
import json
import math
import os
import sys
from collections import defaultdict

import bmesh
import bpy
from mathutils import Euler, Vector

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import expand_mapa_arthur_studs as exp  # noqa: E402
import import_rbxm_to_blender as imp  # noqa: E402


RELOCATED_MODEL_SPECS = [
    # East Plaza -> East Esplanade & East-South Overlook
    ("PROP_BlueJumpTower", {1350}, None, (468.0, 126.0, 19.15)),
    ("PROP_Trampoline", {6453}, None, (430.0, 8.0, 19.15)),
    ("PROP_Watchtower", {2114, 3341}, None, (455.0, -148.0, 32.55)),
    ("PROP_EastFoodStall", {3750, 4069, 4984, 4166}, (252.0, 275.0, 54.0, 74.0, 18.5, 31.0), (385.0, 115.0, 19.15)),
    ("PROP_EastLamp_01", {3719}, None, (350.0, 140.0, 19.15)),
    ("PROP_EastLamp_02", {5067}, None, (350.0, 62.0, 19.15)),
    ("PROP_EastLamp_03", {5891}, None, (445.0, 62.0, 19.15)),
    ("PROP_EastLamp_04", {5952}, None, (495.0, 10.0, 19.15)),
    # Central Park -> West Meadow, East Esplanade & South-West Highlands
    ("PROP_ParkGazebo", {1653}, None, (-272.0, -30.0, 18.10)),
    ("PROP_ParkMarket_Booth", {1215}, None, (-185.0, 88.0, 18.10)),
    ("PROP_ParkMarket_StudStand", set(), (140.0, 160.0, 68.0, 88.0, 0.5, 15.0), (-185.0, 30.0, 18.10)),
    ("PROP_ParkMarket_Stall1", {5303}, None, (-178.0, -20.0, 18.10)),
    ("PROP_ParkMarket_Stall2", {6048}, None, (-210.0, -78.0, 18.10)),
    ("PROP_ParkTree_01", {2095}, None, (-292.0, 82.0, 18.10)),
    ("PROP_ParkTree_02", {5156}, None, (-168.0, -88.0, 18.10)),
    ("PROP_ParkTree_03", {5865}, None, (-255.0, -245.0, 32.55)),
    ("PROP_ParkTree_04", {5662}, None, (-190.0, -405.0, 32.55)),
    ("PROP_ParkTree_05", {5468}, None, (372.0, -22.0, 19.15)),
    ("PROP_Bench_01", {168}, None, (-222.0, 35.0, 18.10)),
    ("PROP_Bench_02", {184}, None, (-222.0, 88.0, 18.10)),
    ("PROP_LogBench_01", {2875}, None, (-296.0, 15.0, 18.10)),
    ("PROP_LogBench_02", {5822}, None, (-212.0, -35.0, 18.10)),
    # North Beach & Sea -> Expanded West/East Shores & Open Water
    ("PROP_Palm_West", {4643}, None, (-285.0, 188.0, -1.69)),
    ("PROP_Palm_East", {4195}, None, (362.0, 215.0, -1.69)),
    ("PROP_BeachSet_East", set(), (106.0, 128.0, 136.0, 154.0, -2.0, 12.0), (310.0, 214.0, -1.69)),
    ("PROP_BeachSet_West", set(), (64.0, 83.0, 138.0, 152.0, -2.0, 12.0), (-192.0, 192.0, -1.69)),
    ("PROP_BeachMat_West", {5336}, None, (-218.0, 198.0, -1.69)),
    ("PROP_Sailboat", {5629}, None, (115.0, 355.0, -2.89)),
]

OPTIONAL_NPC_SPECS = [
    ("NPC_Nixebuni", {6992}),
    ("NPC_TungTungSahur", {6729}),
]


def _get_prim_kind(cls, p):
    if cls in ("MeshPart", "UnionOperation"):
        return "Block"
    if cls == "WedgePart":
        return "Wedge"
    if cls == "CornerWedgePart":
        return "CornerWedge"
    sh = p.get("shape", 1)
    return {0: "Ball", 1: "Block", 2: "Cylinder", 3: "Wedge", 4: "CornerWedge"}.get(sh, "Block")


def _build_multi_mat_prop(col, name, part_refs, inst_class, props, target_loc=None):
    """Build one editable multi-material object from part_refs.

    If target_loc is provided, shifts mesh vertices so pivot is at bottom-center (0, 0, 0)
    and places ob.location at target_loc.
    """
    bm = bmesh.new()
    mat_slots = []
    mat_idx_map = {}

    for r in part_refs:
        cls = inst_class[r]
        p = props[r]
        pos = p["Pos"]
        rot = p.get("Rot", imp.ROT_IDS[0x02])
        size = p["Size"]
        rgb = p.get("Color", (163, 162, 165))
        trans = float(p.get("Transparency", 0.0))
        mat_bucket = imp._classify_material(p.get("Material", 256))
        alpha_bucket = round(max(0.05, 1.0 - trans), 2) if trans < 0.99 else 0.05
        is_studs = cls == "Part" and p.get("TopSurface", 0) == 3

        key = (mat_bucket, rgb, alpha_bucket, is_studs)
        if key not in mat_idx_map:
            hex_col = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
            prefix = "M_Studs" if is_studs else "M"
            mname = f"{prefix}_{mat_bucket}_{hex_col}_{int(alpha_bucket * 100)}"
            mat = imp._make_material(mname, rgb, alpha_bucket, mat_bucket, is_studs=is_studs)
            mat_idx_map[key] = len(mat_slots)
            mat_slots.append(mat)
        midx = mat_idx_map[key]

        before_faces = len(bm.faces)
        bm.faces.ensure_lookup_table()
        imp._add_primitive_to_bm(bm, _get_prim_kind(cls, p), size, pos, rot)
        bm.faces.ensure_lookup_table()
        for f in bm.faces[before_faces:]:
            f.material_index = midx

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    imp._apply_stud_uv_box_bm(bm)

    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    orig_center = ((min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5, min(zs))

    if target_loc is not None and bm.verts:
        cx, cy, z_min = orig_center
        for v in bm.verts:
            v.co.x -= cx
            v.co.y -= cy
            v.co.z -= z_min

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mat_slots:
        me.materials.append(m)
    if "UVMap" in me.uv_layers:
        me.uv_layers.active = me.uv_layers["UVMap"]
    me.calc_loop_triangles()

    ob = bpy.data.objects.new(name, me)
    if target_loc is not None:
        ob.location = Vector(target_loc)
    col.objects.link(ob)
    return ob, orig_center, len(me.loop_triangles)


def build_spread_map(rbxm_path, out_blend):
    inst_class, props, parents = imp.parse_rbxm(rbxm_path)
    root_id = [r for r in inst_class if parents.get(r, -1) == -1][0]

    def top_child(r):
        cur = r
        while parents.get(cur, -1) != root_id and parents.get(cur, -1) != -1:
            cur = parents[cur]
        return cur

    by_top = defaultdict(list)
    all_baseparts = []
    for r, cls in inst_class.items():
        if cls in imp.BASEPART_CLASSES and "Pos" in props[r] and "Size" in props[r]:
            by_top[top_child(r)].append(r)
            all_baseparts.append(r)

    assigned = set()
    relocated_batches = []

    for prop_name, top_ids, loose_box, target_loc in RELOCATED_MODEL_SPECS:
        refs = []
        for tid in top_ids:
            for r in by_top.get(tid, ()):
                if r not in assigned:
                    refs.append(r)
                    assigned.add(r)

        if loose_box is not None:
            x0, x1, y0, y1, z0, z1 = loose_box
            for r in all_baseparts:
                if r in assigned:
                    continue
                if top_child(r) != r or len(by_top.get(r, ())) != 1:
                    continue
                sx, _, sz = props[r]["Size"]
                if (sx * sz) >= 180.0 or max(sx, sz) >= 20.0:
                    continue
                pb = imp._rbx_to_blender(*props[r]["Pos"])
                if x0 <= pb.x <= x1 and y0 <= pb.y <= y1 and z0 <= pb.z <= z1:
                    refs.append(r)
                    assigned.add(r)

        relocated_batches.append((prop_name, refs, target_loc))

    npc_batches = []
    for npc_name, top_ids in OPTIONAL_NPC_SPECS:
        refs = []
        for tid in top_ids:
            for r in by_top.get(tid, ()):
                if r not in assigned:
                    refs.append(r)
                    assigned.add(r)
        npc_batches.append((npc_name, refs))

    # Build clean scene
    imp._clear_scene()
    scene = bpy.context.scene
    scene.unit_settings.system = "NONE"
    scene.unit_settings.scale_length = 1.0

    col_ref = imp._make_collection("COL_Reference")
    col_studs = imp._make_collection("COL_Map_Studs")
    col_smooth = imp._make_collection("COL_Map_Smooth")
    col_proxies = imp._make_collection("COL_Map_MeshProxies")
    col_invis = imp._make_collection("COL_Map_Invisible")
    col_reloc = imp._make_collection("COL_Map_Relocated_Props")
    col_npcs = imp._make_collection("COL_Map_Optional_NPCs")

    groups = defaultdict(list)
    spawn_blender = Vector((0.0, 0.0, 0.0))
    base_counts = {"parts_base": 0, "parts_relocated": 0, "parts_npcs": 0}

    for r in all_baseparts:
        if r in assigned:
            continue
        cls = inst_class[r]
        p = props[r]
        pos = p["Pos"]
        rot = p.get("Rot", imp.ROT_IDS[0x02])
        size = p["Size"]
        rgb = p.get("Color", (163, 162, 165))
        trans = float(p.get("Transparency", 0.0))
        mat_bucket = imp._classify_material(p.get("Material", 256))

        if cls == "SpawnLocation":
            spawn_blender = imp._rbx_to_blender(*pos)

        if cls in ("MeshPart", "UnionOperation"):
            prim_kind = "Block"
            gkind = "PROXY_MeshPart" if cls == "MeshPart" else "PROXY_Union"
        else:
            prim_kind = _get_prim_kind(cls, p)
            if trans >= 0.99:
                gkind = "INVIS"
            elif cls == "Part" and p.get("TopSurface", 0) == 3:
                gkind = "STUDS"
            else:
                gkind = "SMOOTH"

        alpha_bucket = round(max(0.05, 1.0 - trans), 2) if trans < 0.99 else 0.0
        groups[(gkind, mat_bucket, rgb, alpha_bucket)].append((prim_kind, size, pos, rot))
        base_counts["parts_base"] += 1

    imp._create_r6_ref(col_ref, spawn_blender)

    base_tris = 0
    for (gkind, mat_bucket, rgb, alpha_bucket), items in groups.items():
        bm = bmesh.new()
        for prim_kind, size, pos, rot in items:
            imp._add_primitive_to_bm(bm, prim_kind, size, pos, rot)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        hex_col = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"

        if gkind == "STUDS":
            imp._apply_stud_uv_box_bm(bm)
            name = f"SM_Studs_{mat_bucket}_{hex_col}"
            col = col_studs
            mat = imp._make_material(f"M_Studs_{mat_bucket}_{hex_col}", rgb, alpha_bucket, mat_bucket, is_studs=True)
        elif gkind == "SMOOTH":
            name = f"SM_Smooth_{mat_bucket}_{hex_col}_{int(alpha_bucket * 100)}"
            col = col_smooth
            mat = imp._make_material(f"M_{mat_bucket}_{hex_col}_{int(alpha_bucket * 100)}", rgb, alpha_bucket, mat_bucket, is_studs=False)
        elif gkind in ("PROXY_MeshPart", "PROXY_Union"):
            name = f"{gkind}_{hex_col}_{int(alpha_bucket * 100)}"
            col = col_proxies
            mat = imp._make_material(f"M_Proxy_{hex_col}_{int(alpha_bucket * 100)}", rgb, alpha_bucket, "Plastic", is_studs=False)
        else:
            name = "COL_InvisibleColliders"
            col = col_invis
            mat = None

        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        if mat is not None:
            me.materials.append(mat)
        me.calc_loop_triangles()
        base_tris += len(me.loop_triangles)
        ob = bpy.data.objects.new(name, me)
        if gkind == "INVIS":
            ob.display_type = "WIRE"
            ob.hide_viewport = True
            ob.hide_render = True
        col.objects.link(ob)

    # Relocated individual editable props
    reloc_report = []
    reloc_tris = 0
    for prop_name, refs, target_loc in relocated_batches:
        if not refs:
            continue
        ob, orig_c, tris = _build_multi_mat_prop(col_reloc, prop_name, refs, inst_class, props, target_loc=target_loc)
        base_counts["parts_relocated"] += len(refs)
        reloc_tris += tris
        reloc_report.append({
            "name": ob.name,
            "parts": len(refs),
            "tris": tris,
            "from": [round(orig_c[0], 1), round(orig_c[1], 1), round(orig_c[2], 1)],
            "to": list(target_loc),
        })

    # Optional NPCs
    for npc_name, refs in npc_batches:
        if refs:
            _build_multi_mat_prop(col_npcs, npc_name, refs, inst_class, props, target_loc=None)
            base_counts["parts_npcs"] += len(refs)

    # Lighting & Overview Camera
    sun_data = bpy.data.lights.new("SUN_Map", type="SUN")
    sun_data.energy = 3.5
    sun_obj = bpy.data.objects.new("SUN_Map", sun_data)
    sun_obj.rotation_euler = Euler((math.radians(45.0), math.radians(15.0), math.radians(35.0)), "XYZ")
    scene.collection.objects.link(sun_obj)

    cam_data = bpy.data.cameras.new("CAM_MapOverview")
    cam_data.lens = 22.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 6000.0
    cam_obj = bpy.data.objects.new("CAM_MapOverview", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Build expanded Stud terrain/connections underneath
    exp_res = exp.build_expansion()

    out_abs = os.path.abspath(out_blend)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)

    return {
        "out": out_abs,
        "total_baseparts_source": len(all_baseparts),
        "total_accounted": base_counts["parts_base"] + base_counts["parts_relocated"] + base_counts["parts_npcs"],
        **base_counts,
        "base_tris": base_tris,
        "reloc_tris": reloc_tris,
        "expansion_tris": exp_res["expansion_tris"],
        "relocated_count": len(reloc_report),
        "relocated": reloc_report,
    }


def _parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rbxm", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    res = build_spread_map(args.rbxm, args.out)
    print(json.dumps(res))
