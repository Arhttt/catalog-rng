"""Exporta a Loja grande (COL_Map_V2_LM_Loja) separada por material, no padrao do cafe_export_partes.py.

Uso (MCP ao vivo): import loja_export as E; E.run("MapV3_LM_Loja_24.fbx", "v3_loja_manifest.json")
Uso (headless):    blender -b mapa_arthur_studs.blend -P scripts/loja_export.py -- MapV3_LM_Loja_24.fbx v3_loja_manifest.json
"""
import json
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_mapv2_delta as ex  # noqa: E402

COL = "COL_Map_V2_LM_Loja"


def run(outfbx, manifest):
    dg = bpy.context.evaluated_depsgraph_get()
    tmp = bpy.data.collections.new("TMP_LojaExport")
    bpy.context.scene.collection.children.link(tmp)
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    man, made = {}, []
    try:
        for src in sorted(bpy.data.collections[COL].objects, key=lambda o: o.name):
            if src.type != "MESH":
                continue
            for mat, b, mn, mx in ex.split(src, dg):
                mname = mat.name if mat else "NoMat"
                pname = f"{src.name}__{mname}"
                c = (mn + mx) / 2
                tris = sum(len(f.verts) - 2 for f in b.faces)
                bmesh.ops.translate(b, verts=b.verts, vec=-c)
                color, transp = ex.mat_color(mat)
                sz = mx - mn
                man[pname] = {"src": src.name, "mat": mname, "tris": tris, "color": color, "transparency": transp,
                              "pos": [round(c.x, 3), round(c.z, 3), round(-c.y, 3)],
                              "size": [round(sz.x, 3), round(sz.z, 3), round(sz.y, 3)],
                              "folder": "Landmarks/Loja", "group": "LM_Loja", "file": outfbx}
                nm = bpy.data.meshes.new(pname)
                b.to_mesh(nm)
                b.free()
                if mat:
                    nm.materials.append(mat)
                no = bpy.data.objects.new(pname, nm)
                no.location = c
                tmp.objects.link(no)
                no.select_set(True)
                made.append(no)
        fp = os.path.join(ex.OUT, outfbx)
        bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={"MESH"},
                                 apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                                 bake_anim=False, path_mode="STRIP", mesh_smooth_type="FACE")
        json.dump(man, open(os.path.join(ex.OUT, manifest), "w"), indent=0)
        return len(man), sum(v["tris"] for v in man.values()), max(v["tris"] for v in man.values()), os.path.getsize(fp)
    finally:
        for no in made:
            me = no.data
            bpy.data.objects.remove(no, do_unlink=True)
            bpy.data.meshes.remove(me)
        bpy.data.collections.remove(tmp)


if __name__ == "__main__" and "--" in sys.argv:
    a = sys.argv[sys.argv.index("--") + 1:]
    print("EXPORTED", run(a[0], a[1]))
