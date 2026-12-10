"""Exporta para o Roblox o que mudou no MapV2 desde a importacao do v2_manifest.json.

Rode dentro do Blender (MCP). Compara o mapa atual com assets/fbx/map/v2_manifest.json (pecas "objeto__material",
1 cor por MeshPart, mesma convencao de antes: escala 1/1.1, pos Roblox = (x, z, -y)) e exporta:
  - Landmarks (COL_Map_V2_LM_*) -> pasta MapV2/Landmarks/<Nome>, 1+ FBX por landmark (<= MAX_TRIS cada)
  - Details (COL_Map_V2_Details) -> MapV2/Details
  - pecas do Rounded que mudaram (arvores realocadas) -> mesma pasta de antes (substituem as antigas)
Escreve assets/fbx/map/v3_delta_manifest.json com arquivo, pasta, cor, pos, tamanho e colisao de cada peca, e a
lista "remove" (pecas antigas que sairam/mudaram e devem ser apagadas no Studio).
"""

import json
import os
from collections import defaultdict

import bmesh
import bpy
from mathutils import Matrix, Vector

OUT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\fbx\map"
S = 1 / 1.1
MAX_TRIS = 140000
LM_NAMES = {"Library": "Biblioteca", "Museum": "Museu", "Cafe": "Cafe", "Plaza": "Praca", "Mine": "Mina"}
NO_COLLIDE = ("Livros", "Iluminacao", "OwnerPortrait", "Telhas", "FX_", "Leaf", "Flower", "grass_", "Vine", "Ivy")  # "grass_" = tufos; Barrier_Grass* (gramado) colide


def lin2s(c):
    return round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))


def mat_color(mat):
    if mat and mat.use_nodes:
        b = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b and not b.inputs["Base Color"].is_linked:
            alpha = b.inputs["Alpha"].default_value if "Alpha" in b.inputs else 1.0
            return [lin2s(x) for x in b.inputs["Base Color"].default_value[:3]], round(1 - alpha, 2)
    if mat:
        return [lin2s(x) for x in mat.diffuse_color[:3]], 0.0
    return [163, 162, 165], 0.0


def lm_folder(o):
    for c in o.users_collection:
        if c.name.startswith("COL_Map_V2_LM_"):
            key = c.name[len("COL_Map_V2_LM_"):]
            return "Landmarks/" + LM_NAMES.get(key, key), "LM_" + key
    return None, None


def collect():
    old = json.load(open(os.path.join(OUT, "v2_manifest.json")))
    jobs = []  # (obj, folder, group)
    for o in bpy.data.collections["COL_Map_V2_Landmarks"].all_objects:
        if o.type == "MESH":
            f, g = lm_folder(o)
            jobs.append((o, f, g))
    for o in bpy.data.collections["COL_Map_V2_Details"].all_objects:
        if o.type == "MESH":
            jobs.append((o, "Details", "Details"))
    rounded = [o for o in bpy.data.collections["COL_Map_V2_Rounded"].objects if o.type == "MESH"]
    rounded += [o for o in bpy.data.collections["COL_Map_V2_Rounded_TreeAnim"].all_objects if o.type == "MESH"]
    return old, jobs, rounded


def split(o, dg):
    """Pecas por material do objeto (bmesh em coords Roblox-escala, centradas)."""
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    out = []
    used = sorted({p.material_index for p in me.polygons})
    for mi in used:
        mat = o.material_slots[mi].material if mi < len(o.material_slots) else None
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(Matrix.Scale(S, 4) @ o.matrix_world)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != mi], context="FACES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        if not bm.faces:
            bm.free()
            continue
        for f in bm.faces:
            f.material_index = 0
        mn = Vector((min(v.co[i] for v in bm.verts) for i in range(3)))
        mx = Vector((max(v.co[i] for v in bm.verts) for i in range(3)))
        out.append((mat, bm, mn, mx))
    e.to_mesh_clear()
    return out


def run(dry=False):
    old, jobs, rounded = collect()
    dg = bpy.context.evaluated_depsgraph_get()
    # pecas do Rounded que mudaram (mesmo nome, tris ou posicao diferentes) -> reexporta com a pasta antiga
    for o in rounded:
        keys = [k for k in old if old[k]["src"] == o.name]
        if not keys:
            continue
        jobs.append((o, "@old", "Rounded"))
    tmp = bpy.data.scenes.get("TMP_Export") or bpy.data.scenes.new("TMP_Export")
    for ob in list(tmp.collection.objects):
        bpy.data.objects.remove(ob)
    man, remove, by_group = {}, [], defaultdict(list)
    cur_names = set()
    for o, folder, group in jobs:
        for mat, bm, mn, mx in split(o, dg):
            mname = mat.name if mat else "NoMat"
            pname = f"{o.name}__{mname}"
            c = (mn + mx) / 2
            tris = sum(len(f.verts) - 2 for f in bm.faces)
            pos = [round(c.x, 3), round(c.z, 3), round(-c.y, 3)]
            cur_names.add(pname)
            if group == "Rounded":
                ok = pname in old and old[pname]["tris"] == tris and max(
                    abs(a - b) for a, b in zip(old[pname]["pos"], pos)) <= 0.05
                if ok:
                    bm.free()
                    continue
                folder = "@old"
                if pname in old:
                    remove.append(pname)
            bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
            color, transp = mat_color(mat)
            sz = mx - mn
            collide = not any(t in pname for t in NO_COLLIDE) and transp < 0.5
            if "_Collision" in o.name:  # proxy de colisao: invisivel no Studio, mas solido
                transp, collide = 1.0, True
            man[pname] = {"src": o.name, "mat": mname, "tris": tris, "color": color, "transparency": transp,
                          "pos": pos, "size": [round(sz.x, 3), round(sz.z, 3), round(sz.y, 3)], "folder": folder,
                          "group": group, "can_collide": collide}
            if not dry:
                nm = bpy.data.meshes.new(pname)
                bm.to_mesh(nm)
                if mat:
                    nm.materials.append(mat)
                no = bpy.data.objects.new(pname, nm)
                no.location = c
                tmp.collection.objects.link(no)
            bm.free()
            by_group[group].append(pname)
    # pecas antigas a apagar no Studio: as reexportadas (vao para a pasta nova) e as de objetos processados que
    # perderam o material ou objetos que sumiram do .blend (o lago da cachoeira nao entra no delta e fica)
    done = {o.name for o, _f, _g in jobs}
    rb = bpy.data.collections.get("COL_Map_V2_Removed_Backup")
    retired = {o.name for o in rb.all_objects} if rb else set()
    remove += [k for k in old if k in man or (old[k]["src"] in done and k not in cur_names)
               or old[k]["src"] not in bpy.data.objects or old[k]["src"] in retired]
    # agrupa em arquivos por grupo, <= MAX_TRIS
    files = []
    for g in sorted(by_group):
        cur, ct = [], 0
        for k in sorted(by_group[g], key=lambda k: (man[k]["pos"][0] // 100, man[k]["pos"][2] // 100, k)):
            if ct + man[k]["tris"] > MAX_TRIS and cur:
                files.append((g, cur))
                cur, ct = [], 0
            cur.append(k)
            ct += man[k]["tris"]
        files.append((g, cur))
    res = []
    win = bpy.context.window
    prev = win.scene
    win.scene = tmp
    try:
        for fi, (g, ks) in enumerate(files):
            fn = f"MapV3_{g}_{fi + 1:02d}.fbx"
            for k in ks:
                man[k]["file"] = fn
            if dry:
                res.append((fn, len(ks), sum(man[k]["tris"] for k in ks)))
                continue
            for ob in tmp.objects:
                ob.select_set(ob.name in set(ks))
            fp = os.path.join(OUT, fn)
            bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={"MESH"},
                                     apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                                     bake_anim=False, path_mode="STRIP", mesh_smooth_type="FACE")
            res.append((fn, len(ks), sum(man[k]["tris"] for k in ks), round(os.path.getsize(fp) / 1e6, 2)))
    finally:
        win.scene = prev
        if not dry:
            for ob in list(tmp.collection.objects):
                me = ob.data
                bpy.data.objects.remove(ob)
                bpy.data.meshes.remove(me)
        bpy.data.scenes.remove(tmp)
    if not dry:
        with open(os.path.join(OUT, "v3_delta_manifest.json"), "w", encoding="utf-8") as f:
            json.dump({"pieces": man, "remove": sorted(set(remove)), "files": [r[0] for r in res]}, f, indent=0)
    return res, len(man), sorted(set(remove))


if __name__ in ("__main__", "export_run"):
    RESULT = run(dry=globals().get("DRY", False))
    print(RESULT[0], RESULT[1], len(RESULT[2]))
