"""Exporta so algumas partes do cafe (mais a Calcada, usada como referencia de posicao no Studio).

Uso: blender -b mapa_arthur_studs.blend --python-exit-code 1 -P scripts/cafe_export_partes.py -- <arquivo.fbx> <manifest.json> Parte1 Parte2 ...
"""
import bpy, bmesh, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_mapv2_delta as ex

args = sys.argv[sys.argv.index("--") + 1:]
OUTFBX, MANIFEST, PARTS = args[0], args[1], args[2:] + ["Calcada"]
dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections.new("TMP_CafeExport"); bpy.context.scene.collection.children.link(col)
for ob in bpy.context.view_layer.objects: ob.select_set(False)
man = {}
for part in PARTS:
    src = bpy.data.objects["SM_MapV2_LM_Cafe_" + part]
    for mat, b, mn, mx in ex.split(src, dg):
        mname = mat.name if mat else "NoMat"; pname = f"{src.name}__{mname}"
        c = (mn + mx) / 2; tris = sum(len(f.verts) - 2 for f in b.faces)
        bmesh.ops.translate(b, verts=b.verts, vec=-c)
        color, transp = ex.mat_color(mat); sz = mx - mn
        man[pname] = {"src": src.name, "mat": mname, "tris": tris, "color": color, "transparency": transp,
                      "pos": [round(c.x, 3), round(c.z, 3), round(-c.y, 3)], "size": [round(sz.x, 3), round(sz.z, 3), round(sz.y, 3)],
                      "folder": "Landmarks/Cafe", "group": "LM_Cafe", "file": OUTFBX}
        nm = bpy.data.meshes.new(pname); b.to_mesh(nm); b.free()
        if mat: nm.materials.append(mat)
        no = bpy.data.objects.new(pname, nm); no.location = c; col.objects.link(no); no.select_set(True)
fp = os.path.join(ex.OUT, OUTFBX)
bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_anim=False, path_mode="STRIP", mesh_smooth_type="FACE")
json.dump(man, open(os.path.join(ex.OUT, MANIFEST), "w"), indent=0)
print("EXPORTED", len(man), sum(v["tris"] for v in man.values()), max(v["tris"] for v in man.values()), os.path.getsize(fp))
