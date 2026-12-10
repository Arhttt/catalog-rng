"""Calcula os Seats do cafe ampliado. Uso: blender -b mapa.blend -P cafe_seats.py -- <blend_pre_ampliacao> <saida.json>"""
import bpy, json, sys
from mathutils import Vector, kdtree
S = 1.925; FZ, DZ = 1.2, 16.2
seats = []  # (obj, x, y, ztop, facing(dx,dy), width, depth)
def add(o, x, y, z, f, w=1.4, d=1.3): seats.append((o, x, y, z, f, w, d))
for x in (-12.6, -10.0, -7.4): add("Assentos", x, 3.7, FZ + 2.75, (0, -1), 1.3, 1.3)
for yc in (3.0, 5.6, 8.5, 11.1): add("Assentos", 17.4, yc, FZ + 2.05, (-1, 0), 2.2, 1.7)
for yc in (4.1, 10.0): add("Assentos", 12.75, yc, FZ + 2.0, (1, 0))
for x, y in ((-15.6, 9.0), (-9.0, 9.6), (6.2, 7.8), (6.8, 14.6)):
    add("Assentos", x - 2.1, y, FZ + 2.0, (1, 0)); add("Assentos", x + 2.1, y, FZ + 2.0, (-1, 0))
for x in (-11.0, -8.9, -6.8, -4.7):
    add("Assentos", x, 14.1, FZ + 2.02, (0, 1), 1.3, 1.3); add("Assentos", x, 18.9, FZ + 2.02, (0, -1), 1.3, 1.3)
add("Assentos", -16.2, 17.0, FZ + 1.85, (1, 0), 1.9, 1.8)
for x, y in ((-12.5, 8.0), (-1.5, 9.5), (9.5, 7.5)):
    add("Terraco", x - 2.2, y, DZ + 2.0, (1, 0)); add("Terraco", x + 2.2, y, DZ + 2.0, (-1, 0)); add("Terraco", x, y - 2.2, DZ + 2.0, (0, 1))
for y in (4.2, 6.6, 9.0, 11.4): add("Terraco", 15.8, y, DZ + 3.1, (1, 0), 1.3, 1.3)
for xc in (-6.5, -3.15, 0.2): add("Terraco", xc, 29.0, DZ + 2.05, (0, -1), 2.6, 1.8)
for x in (-6.2, -3.8): add("Calcada", x, -10.2, 2.05, (0, 1), 2.2, 1.2)
for y in (12.8, 15.2): add("Calcada", -26.0, y, 2.05, (1, 0), 2.2, 1.2)

with bpy.data.libraries.load(sys.argv[sys.argv.index("--") + 1]) as (src, dst):
    names = [n for n in src.objects if n.startswith("SM_MapV2_LM_Cafe_")]
    dst.objects = names
print("LIB", len(names), names[:3], [getattr(o, "name", o) for o in dst.objects][:3])
pre = {o.name.rsplit(".", 1)[0]: o.data for o in dst.objects if o is not None}
anchor = bpy.data.objects["LM_Cafe_MapAnchor"]
A = anchor.matrix_world
trees = {}
out = []
P = Vector((-1027.2, 17.0, 285.0)); K = 0.6
for o, x, y, z, f, w, d in seats:
    obj = bpy.data.objects["SM_MapV2_LM_Cafe_" + o]
    pm = pre[obj.name]
    assert len(pm.vertices) == len(obj.data.vertices), o
    if o not in trees:
        kd = kdtree.KDTree(len(pm.vertices))
        for i, v in enumerate(pm.vertices): kd.insert(v.co, i)
        kd.balance(); trees[o] = kd
    loc = Vector((x * S, y * S, z * S))
    co, idx, dist = trees[o].find(loc)
    delta = obj.data.vertices[idx].co - pm.vertices[idx].co
    lp = loc + delta
    wp = A @ lp
    rb = Vector((wp.x / 1.1, wp.z / 1.1, -wp.y / 1.1))
    rb = P + (rb - P) * K
    fd = A.to_3x3() @ Vector((f[0], f[1], 0))
    out.append({"obj": o, "pos": [round(rb.x, 3), round(rb.y, 3), round(rb.z, 3)], "look": [round(fd.x, 4), 0, round(-fd.y, 4)],
                "w": round(w * S / 1.1 * K, 2), "d": round(d * S / 1.1 * K, 2), "snap": round(dist, 2)})
json.dump(out, open(sys.argv[sys.argv.index("--") + 2], "w"))
print("SEATS", len(out), "maxsnap", max(s["snap"] for s in out))
