"""Exporta a Biblioteca V2 em duas partes, separadas por material (padrao do cafe_v2_export.py).

  MapV3_BibliotecaV2_Predio_<n>.fbx : as malhas de COL_Map_V2_LM_BibliotecaV2 (ja no lugar do mapa, rotacao aplicada)
  MapV3_BibliotecaV2_Props_<n>.fbx  : os prototipos de COL_BibliotecaV2_Protos (centrados; o Studio clona
                                      por biblioteca_v2_placements.json)
Manifesto unico v3_biblioteca_v2_manifest.json (pos/size em studs do Studio; prototipos com "proto": true).

Uso (MCP ao vivo): import biblioteca_v2_export as E; E.run(1)
Uso (headless):    blender -b mapa_arthur_studs.blend -P scripts/biblioteca_v2_export.py -- 1
"""
import json
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_mapv2_delta as ex  # noqa: E402

COL = "COL_Map_V2_LM_BibliotecaV2"
PROTO_COL = "COL_BibliotecaV2_Protos"


def _export(objs, outfbx, man, proto):
    dg = bpy.context.evaluated_depsgraph_get()
    tmp = bpy.data.collections.new("TMP_BibliotecaV2Export")
    bpy.context.scene.collection.children.link(tmp)
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    made = []
    try:
        for src in sorted(objs, key=lambda o: o.name):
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
                              "folder": "Landmarks/Biblioteca", "group": "LM_BibliotecaV2", "file": outfbx, "proto": proto}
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
        return os.path.getsize(fp)
    finally:
        for no in made:
            me = no.data
            bpy.data.objects.remove(no, do_unlink=True)
            bpy.data.meshes.remove(me)
        bpy.data.collections.remove(tmp)


def run(n=1):
    man = {}
    main = [o for o in bpy.data.collections[COL].objects if o.type == "MESH"]
    protos = [o for o in bpy.data.collections[PROTO_COL].objects if o.type == "MESH"]
    f1, f2 = f"MapV3_BibliotecaV2_Predio_{n:02d}.fbx", f"MapV3_BibliotecaV2_Props_{n:02d}.fbx"
    s1 = _export(main, f1, man, False)
    s2 = _export(protos, f2, man, True)
    json.dump(man, open(os.path.join(ex.OUT, "v3_biblioteca_v2_manifest.json"), "w"), indent=0)
    tris = [v["tris"] for v in man.values()]
    return {"pieces": len(man), "tris": sum(tris), "max": max(tris), f1: s1, f2: s2}


if __name__ == "__main__" and "--" in sys.argv:
    print("EXPORTED", run(int(sys.argv[sys.argv.index("--") + 1])))
