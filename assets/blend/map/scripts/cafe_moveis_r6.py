"""Deixa cadeiras, banquetas e mesas do cafe ampliado na proporcao R6 (rodar UMA vez, depois de cafe_ampliar.py).

Uso: blender -b mapa_arthur_studs.blend --python-exit-code 1 -P scripts/cafe_moveis_r6.py -- <blend_pre_ampliacao> <seats.json>

Cada movel e achado pelas ilhas de malha dentro da sua caixa (centro ja ampliado, via delta do blend pre-ampliacao) e
escalado em torno do proprio pe: cadeiras x1.3 em x/y e x1.1 em z (assento ~2.3 studs, 2.1 de largura = quadril R6),
banquetas x1.3 em x/y, mesas redondas x1.5/x1.4 em x/y e x1.1 em z (tampo ~3.5 studs). Cadeiras das mesas redondas
recuam para longe da mesa. Xicaras/pratos em cima das mesas so mudam de lugar. Exporta Assentos, Terraco e Calcada
(Calcada so como referencia de posicao) e grava os Seats recalculados.
"""
import bpy, bmesh, json, os, sys
from mathutils import Vector, kdtree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_mapv2_delta as ex

S = 1.925
FZ, DZ = 1.2, 16.2
OUTFBX = "MapV3_LM_Cafe_Moveis_18.fbx"
args = sys.argv[sys.argv.index("--") + 1:]
PRE_BLEND, SEATS_OUT = args[0], args[1]

# (obj, tipo, x, y, z0, face, sxy, sz, recuo, raio_caixa, altura_caixa) em unidades do gerador
items = []
FACE = {"-x": (-1, 0), "+x": (1, 0), "-y": (0, -1), "+y": (0, 1)}
for x, y in ((-15.6, 9.0), (-9.0, 9.6), (6.2, 7.8), (6.8, 14.6)):
    items.append(("Assentos", "mesa", x, y, FZ, None, 1.5, 1.1, 0.0, 1.32, 3.05))
    items.append(("Assentos", "cadeira", x - 2.1, y, FZ, "-x", 1.3, 1.1, 0.3, 0.9, 4.2))
    items.append(("Assentos", "cadeira", x + 2.1, y, FZ, "+x", 1.3, 1.1, 0.3, 0.9, 4.2))
for yc in (4.1, 10.0):
    items.append(("Assentos", "cadeira", 12.75, yc, FZ, "-x", 1.3, 1.1, 0.0, 0.9, 4.2))
for x in (-11.0, -8.9, -6.8, -4.7):
    items.append(("Assentos", "banqueta", x, 14.1, FZ, "-y", 1.3, 1.0, 0.0, 0.72, 2.1))
    items.append(("Assentos", "banqueta", x, 18.9, FZ, "+y", 1.3, 1.0, 0.0, 0.72, 2.1))
for x in (-12.6, -10.0, -7.4):
    items.append(("Assentos", "banqueta_alta", x, 3.7, FZ, None, 1.3, 1.0, 0.0, 0.8, 2.85))
for x, y in ((-12.5, 8.0), (-1.5, 9.5), (9.5, 7.5)):
    items.append(("Terraco", "mesa", x, y, DZ, None, 1.4, 1.1, 0.0, 1.52, 3.05))
    for face, (dx, dy) in (("-x", (-2.2, 0.0)), ("+x", (2.2, 0.0)), ("-y", (0.0, -2.2))):
        items.append(("Terraco", "cadeira", x + dx, y + dy, DZ, face, 1.3, 1.1, 0.2, 0.9, 4.2))
for y in (4.2, 6.6, 9.0, 11.4):
    items.append(("Terraco", "banqueta_alta", 15.8, y, DZ, None, 1.3, 1.0, 0.0, 0.8, 3.15))

with bpy.data.libraries.load(PRE_BLEND) as (src, dst):
    dst.objects = [n for n in src.objects if n in ("SM_MapV2_LM_Cafe_Assentos", "SM_MapV2_LM_Cafe_Terraco")]
pre = {o.name.rsplit(".", 1)[0]: o.data for o in dst.objects if o is not None}


def islands(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, comp = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        vs = list({v for g in comp for v in g.verts})
        mn = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
        mx = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
        out.append([vs, mn, mx, False])
    return out


seat_moves = {}  # (obj, gx, gy) -> (center_post, sxy, sz, z0_post, offset)
stats = {}
for oname in ("Assentos", "Terraco"):
    obj = bpy.data.objects["SM_MapV2_LM_Cafe_" + oname]
    pm = pre[obj.name]
    assert len(pm.vertices) == len(obj.data.vertices)
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    isl = islands(bm)
    for it in isl:  # caixa da ilha no blend pre-ampliacao (mesmos indices de vertice)
        pv = [pm.vertices[v.index].co for v in it[0]]
        it.append(Vector((min(q.x for q in pv), min(q.y for q in pv), min(q.z for q in pv))))
        it.append(Vector((max(q.x for q in pv), max(q.y for q in pv), max(q.z for q in pv))))
    st = {}
    for o, kind, x, y, z0, face, sxy, sz, back, rad, hgt in items:
        if o != oname:
            continue
        cp = Vector((x * S, y * S, z0 * S))
        R, H = rad * S, hgt * S
        top = cp.z + H
        sel, accs = [], []
        for it in isl:
            vs, _, _, used, mn, mx = it
            if used or not (mn.x >= cp.x - R and mx.x <= cp.x + R and mn.y >= cp.y - R and mx.y <= cp.y + R):
                continue
            if mn.z >= cp.z - 0.15 and mx.z <= top:
                sel.append(it)
            elif kind == "mesa" and mn.z >= top - 0.6 and mx.z <= top + 1.6 * S:
                accs.append(it)
        if not sel:
            print("MISS", o, kind, x, y); continue
        v0 = sel[0][0][0]
        delta = v0.co - pm.vertices[v0.index].co
        c = cp + delta
        off = Vector((0, 0, 0))
        if back and face:
            off = Vector((FACE[face][0], FACE[face][1], 0)) * back * S
        for it in sel:
            for v in it[0]:
                d = v.co - c
                v.co = Vector((c.x + d.x * sxy, c.y + d.y * sxy, c.z + d.z * sz)) + off
            it[3] = True
        for it in accs:
            cc = (it[1] + it[2]) / 2
            mv = Vector(((cc.x - c.x) * (sxy - 1), (cc.y - c.y) * (sxy - 1), H * (sz - 1)))
            for v in it[0]:
                v.co = v.co + mv
            it[3] = True
        st.setdefault(kind, []).append((len(sel), len(accs)))
        if kind != "mesa":
            seat_moves[(o, x, y)] = (c, sxy, sz, c.z, off)
    bm.to_mesh(obj.data); bm.free(); obj.data.update()
    stats[oname] = st
    print("DONE", oname, st)

bpy.ops.wm.save_mainfile()

# ---- Seats: mesma lista/conversao de cafe_seats.py, aplicando a mesma transformacao do movel
seats = []
def add(o, x, y, z, f, w=1.4, d=1.3, item=None):
    seats.append((o, x, y, z, f, w, d, item))
for x in (-12.6, -10.0, -7.4): add("Assentos", x, 3.7, FZ + 2.75, (0, -1), 1.7, 1.7, ("Assentos", x, 3.7))
for yc in (3.0, 5.6, 8.5, 11.1): add("Assentos", 17.4, yc, FZ + 2.05, (-1, 0), 2.2, 1.7)
for yc in (4.1, 10.0): add("Assentos", 12.75, yc, FZ + 2.0, (1, 0), 1.8, 1.7, ("Assentos", 12.75, yc))
for x, y in ((-15.6, 9.0), (-9.0, 9.6), (6.2, 7.8), (6.8, 14.6)):
    add("Assentos", x - 2.1, y, FZ + 2.0, (1, 0), 1.8, 1.7, ("Assentos", x - 2.1, y))
    add("Assentos", x + 2.1, y, FZ + 2.0, (-1, 0), 1.8, 1.7, ("Assentos", x + 2.1, y))
for x in (-11.0, -8.9, -6.8, -4.7):
    add("Assentos", x, 14.1, FZ + 2.02, (0, 1), 1.7, 1.7, ("Assentos", x, 14.1))
    add("Assentos", x, 18.9, FZ + 2.02, (0, -1), 1.7, 1.7, ("Assentos", x, 18.9))
add("Assentos", -16.2, 17.0, FZ + 1.85, (1, 0), 1.9, 1.8)
for x, y in ((-12.5, 8.0), (-1.5, 9.5), (9.5, 7.5)):
    add("Terraco", x - 2.2, y, DZ + 2.0, (1, 0), 1.8, 1.7, ("Terraco", x - 2.2, y))
    add("Terraco", x + 2.2, y, DZ + 2.0, (-1, 0), 1.8, 1.7, ("Terraco", x + 2.2, y))
    add("Terraco", x, y - 2.2, DZ + 2.0, (0, 1), 1.8, 1.7, ("Terraco", x, y - 2.2))
for y in (4.2, 6.6, 9.0, 11.4): add("Terraco", 15.8, y, DZ + 3.1, (1, 0), 1.7, 1.7, ("Terraco", 15.8, y))
for xc in (-6.5, -3.15, 0.2): add("Terraco", xc, 29.0, DZ + 2.05, (0, -1), 2.6, 1.8)
for x in (-6.2, -3.8): add("Calcada", x, -10.2, 2.05, (0, 1), 2.2, 1.2)
for y in (12.8, 15.2): add("Calcada", -26.0, y, 2.05, (1, 0), 2.2, 1.2)

with bpy.data.libraries.load(PRE_BLEND) as (src, dst):
    dst.objects = ["SM_MapV2_LM_Cafe_Calcada"]
pre["SM_MapV2_LM_Cafe_Calcada"] = [o for o in dst.objects if o is not None][0].data
anchor = bpy.data.objects["LM_Cafe_MapAnchor"]
A = anchor.matrix_world
trees = {}
out = []
P = Vector((-1027.2, 17.0, 285.0)); K = 0.6
for o, x, y, z, f, w, d, item in seats:
    obj = bpy.data.objects["SM_MapV2_LM_Cafe_" + o]
    pm = pre[obj.name]
    if o not in trees:
        kd = kdtree.KDTree(len(pm.vertices))
        for i, v in enumerate(pm.vertices): kd.insert(v.co, i)
        kd.balance(); trees[o] = kd
    loc = Vector((x * S, y * S, z * S))
    co, idx, dist = trees[o].find(loc)
    # assento de movel escalado: centro ja ampliado + altura escalada + recuo
    if item and item in seat_moves:
        c, sxy, sz, z0, off = seat_moves[item]
        h = (z - (FZ if o == "Assentos" else DZ)) * S
        lp = Vector((c.x, c.y, z0 + h * sz)) + off
    else:
        delta = bpy.data.objects["SM_MapV2_LM_Cafe_" + o].data.vertices[idx].co - pm.vertices[idx].co
        lp = loc + delta
    wp = A @ lp
    rb = Vector((wp.x / 1.1, wp.z / 1.1, -wp.y / 1.1))
    rb = P + (rb - P) * K
    fd = A.to_3x3() @ Vector((f[0], f[1], 0))
    out.append({"obj": o, "pos": [round(rb.x, 3), round(rb.y, 3), round(rb.z, 3)], "look": [round(fd.x, 4), 0, round(-fd.y, 4)],
                "w": round(w * S / 1.1 * K, 2), "d": round(d * S / 1.1 * K, 2), "snap": round(dist, 2)})
json.dump(out, open(SEATS_OUT, "w"))
print("SEATS", len(out))

# ---- export (Assentos, Terraco e Calcada como referencia)
dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections.new("TMP_CafeMoveis"); bpy.context.scene.collection.children.link(col)
for ob in bpy.context.view_layer.objects: ob.select_set(False)
man = {}
for nm_ in ("Assentos", "Terraco", "Calcada"):
    src = bpy.data.objects["SM_MapV2_LM_Cafe_" + nm_]
    for mat, b, mn, mx in ex.split(src, dg):
        mname = mat.name if mat else "NoMat"; pname = f"{src.name}__{mname}"
        c = (mn + mx) / 2; tris = sum(len(f.verts) - 2 for f in b.faces)
        bmesh.ops.translate(b, verts=b.verts, vec=-c)
        color, transp = ex.mat_color(mat); sz_ = mx - mn
        man[pname] = {"src": src.name, "mat": mname, "tris": tris, "color": color, "transparency": transp,
                      "pos": [round(c.x, 3), round(c.z, 3), round(-c.y, 3)], "size": [round(sz_.x, 3), round(sz_.z, 3), round(sz_.y, 3)],
                      "folder": "Landmarks/Cafe", "group": "LM_Cafe", "file": OUTFBX}
        nm = bpy.data.meshes.new(pname); b.to_mesh(nm); b.free()
        if mat: nm.materials.append(mat)
        no = bpy.data.objects.new(pname, nm); no.location = c; col.objects.link(no); no.select_set(True)
fp = os.path.join(ex.OUT, OUTFBX)
bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_anim=False, path_mode="STRIP", mesh_smooth_type="FACE")
json.dump(man, open(os.path.join(ex.OUT, "v3_cafe_moveis_manifest.json"), "w"), indent=0)
print("EXPORTED", len(man), sum(v["tris"] for v in man.values()), max(v["tris"] for v in man.values()), os.path.getsize(fp))
