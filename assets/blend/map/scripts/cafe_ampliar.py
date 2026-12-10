"""Aumenta o predio do Cafe sem aumentar os moveis.

Rodar UMA vez, headless, depois de gerar o cafe (cafe_grao_brasa.py):
  blender -b mapa_arthur_studs.blend --python-exit-code 1 -P scripts/cafe_ampliar.py

Casca (paredes, piso, fachada, gradil, escada): x,y *SH e z *SV a partir da ancora (frente da calcada).
Demais objetos: pisos/tabuas/tapetes finos (altura <= BASE_H) encostados num nivel de apoio sao 'base': esticam em x/y sozinhas e nao grudam
em nada. O resto vira blocos de caixas encostadas ('objetos'): so mudam de lugar (centro *SH), exceto os
muito compridos (> LONG, ex. balcao, sofa de parede, pergolado), que esticam em x/y; a altura nunca escala, so sobe junto com o nivel onde
estao apoiados (calcada, piso, deck) ou com o forro (pendentes). Pecas do piso ao forro escalam como casca.
"""
import bpy, bmesh, json, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import export_mapv2_delta as ex

SH, SV = 1.4, 1.2
S = 1.925
FZ, CZ, DZ = 1.2 * S, 15.2 * S, 16.2 * S
SHELL = {"Estrutura", "Estrutura_Piso", "Fachada", "FachadaLateral", "Terraco_Gradil", "Escada_Collision"}
BASE_H = 1.2   # caixa achatada = piso/tabua/tapete (base)
BASE_W = 3.0
LONG = 20.0
# terraco: guarda-sois, pergolado, postes e varal foram desenhados baixos; nas pecas altas apoiadas no deck,
# tudo acima de LIFT_H0 (altura da mesa) sobe LIFT (hastes/postes esticam, lona/teto sobem inteiros).
TALL_ON_DECK = 10.0
LIFT_H0 = 6.5
LIFT = 6.4  # ~3.5 studs no mapa (x1.1 / 0.6)
EPS = 0.06

def shell_v(co):
    return Vector((co.x * SH, co.y * SH, co.z * SV))

def clusters(bm):
    bm.verts.ensure_lookup_table()
    seen, comps = set(), []
    for f in bm.faces:
        if f.index in seen: continue
        stack, comp = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: seen.add(h.index); stack.append(h)
        vs = {v for g in comp for v in g.verts}
        mn = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
        mx = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
        d = mx - mn
        on_level = any(mn.z <= lvl + 0.6 and mx.z >= lvl - 0.6 for lvl in (0.0, FZ, DZ))
        comps.append([vs, mn, mx, d.z <= BASE_H and max(d.x, d.y) > BASE_W and on_level])
    n = len(comps); par = list(range(n))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    order = sorted(range(n), key=lambda i: comps[i][1].x)
    active = []
    for i in order:
        if comps[i][3]:
            continue  # base nao une com nada
        mn, mx = comps[i][1], comps[i][2]
        active = [j for j in active if comps[j][2].x >= mn.x - EPS]
        for j in active:
            a, b = comps[j][1], comps[j][2]
            if a.y <= mx.y + EPS and b.y >= mn.y - EPS and a.z <= mx.z + EPS and b.z >= mn.z - EPS:
                ri, rj = find(i), find(j)
                if ri != rj: par[ri] = rj
        active.append(i)
    groups = {}
    for i in range(n): groups.setdefault(find(i), []).append(i)
    out = []
    for idx in groups.values():
        base = len(idx) == 1 and comps[idx[0]][3]
        vs = set().union(*(comps[i][0] for i in idx))
        mn = Vector((min(comps[i][1].x for i in idx), min(comps[i][1].y for i in idx), min(comps[i][1].z for i in idx)))
        mx = Vector((max(comps[i][2].x for i in idx), max(comps[i][2].y for i in idx), max(comps[i][2].z for i in idx)))
        out.append((vs, mn, mx, base))
    return out

stats = {}
anchor = bpy.data.objects["LM_Cafe_MapAnchor"]
objs = [o for o in anchor.children_recursive if o.type == "MESH"]
for o in objs:
    key = o.name.replace("SM_MapV2_LM_Cafe_", "")
    bm = bmesh.new(); bm.from_mesh(o.data)
    st = {"shell": 0, "move": 0, "stretch": 0, "hang": 0, "tall": 0}
    if key in SHELL:
        for v in bm.verts: v.co = shell_v(v.co)
        st["shell"] = 1
    else:
        for vs, mn, mx, base in clusters(bm):
            c = (mn + mx) / 2
            ext = max(mx.x - mn.x, mx.y - mn.y)
            if mn.z < FZ + 1.0 and mx.z > CZ - 1.0:
                for v in vs: v.co = shell_v(v.co)
                st["tall"] += 1; continue
            if mx.z >= CZ - 0.8 and mn.z > FZ + 3.0 and mn.z < CZ:
                dz = CZ * (SV - 1); st["hang"] += 1
            else:
                lvl = DZ if mn.z >= CZ - 0.4 else (FZ if mn.z >= FZ - 0.4 else 0.0)
                dz = lvl * (SV - 1)
            lift = (not base) and mn.z >= CZ - 0.4 and mx.z - DZ > TALL_ON_DECK
            if lift: st["lift"] = st.get("lift", 0) + 1
            if base or ext > LONG:
                for v in vs:
                    up = LIFT if lift and v.co.z - DZ > LIFT_H0 else 0.0
                    v.co = Vector((v.co.x * SH, v.co.y * SH, v.co.z + dz + up))
                st["stretch"] += 1
            else:
                for v in vs:
                    up = LIFT if lift and v.co.z - DZ > LIFT_H0 else 0.0
                    v.co = Vector((v.co.x + c.x * (SH - 1), v.co.y + c.y * (SH - 1), v.co.z + dz + up))
                st["move"] += 1
    bm.to_mesh(o.data); bm.free(); o.data.update()
    stats[key] = st
    print("DONE", key, st)

bpy.ops.wm.save_mainfile()

dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections.new("TMP_CafeMaior"); bpy.context.scene.collection.children.link(col)
for ob in bpy.context.view_layer.objects: ob.select_set(False)
man = {}
for src in objs:
    for mat, b, mn, mx in ex.split(src, dg):
        mname = mat.name if mat else "NoMat"; pname = f"{src.name}__{mname}"
        c = (mn + mx) / 2; tris = sum(len(f.verts) - 2 for f in b.faces)
        bmesh.ops.translate(b, verts=b.verts, vec=-c)
        color, transp = ex.mat_color(mat); sz = mx - mn
        man[pname] = {"src": src.name, "mat": mname, "tris": tris, "color": color, "transparency": transp,
                      "pos": [round(c.x, 3), round(c.z, 3), round(-c.y, 3)], "size": [round(sz.x, 3), round(sz.z, 3), round(sz.y, 3)],
                      "folder": "Landmarks/Cafe", "group": "LM_Cafe", "file": "MapV3_LM_Cafe_Maior_15.fbx"}
        nm = bpy.data.meshes.new(pname); b.to_mesh(nm); b.free()
        if mat: nm.materials.append(mat)
        no = bpy.data.objects.new(pname, nm); no.location = c; col.objects.link(no); no.select_set(True)
fp = os.path.join(ex.OUT, "MapV3_LM_Cafe_Maior_15.fbx")
bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Z", axis_up="Y", bake_anim=False, path_mode="STRIP", mesh_smooth_type="FACE")
json.dump(man, open(os.path.join(ex.OUT, "v3_cafe_maior_manifest.json"), "w"), indent=0)
print("EXPORTED", len(man), sum(v["tris"] for v in man.values()), max(v["tris"] for v in man.values()), os.path.getsize(fp))
