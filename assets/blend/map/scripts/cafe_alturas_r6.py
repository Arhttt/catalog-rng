"""Acerta as alturas do interior do cafe para o R6 (pernas 2, tronco 2, cabeca 1; sentado as pernas ficam
na horizontal, 1 stud de espessura logo acima do assento). Rodar UMA vez, depois de cafe_moveis_r6.py.

Uso: blender -b mapa_arthur_studs.blend --python-exit-code 1 -P scripts/cafe_alturas_r6.py -- <blend_pre_ampliacao>

- Balcao (L + bancada dos fundos): tampo de ~3.9 para ~3.3 studs (altura do cotovelo em pe). O que esta em cima
  (maquina, vitrine, xicaras, prateleiras ate +4) desce junto; acima disso volta ao lugar aos poucos.
- Mesa comunitaria e mesas do booth: tampo 3.0 -> 3.36 (~3.5 studs) e um pouco mais larga; banquetas sobem junto.
- Banquetas altas do balcao de janela e do bar do terraco: assento mais baixo, para as pernas caberem sob o tampo.
Tudo e feito pelas coordenadas do blend pre-ampliacao (mesmos indices de vertice): novo = atual + (f(pre) - pre).
"""
import bpy, bmesh, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

S = 1.925
FZ, DZ = 1.2, 16.2
PRE_BLEND = sys.argv[sys.argv.index("--") + 1]
OBJS = ("Assentos", "Terraco", "Balcao", "Decoracao")

with bpy.data.libraries.load(PRE_BLEND) as (src, dst):
    dst.objects = ["SM_MapV2_LM_Cafe_" + n for n in OBJS]
pre = {o.name.rsplit(".", 1)[0]: o.data for o in dst.objects if o is not None}


def islands(bm, pm):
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
        pv = [pm.vertices[v.index].co for v in vs]
        mn = Vector((min(q.x for q in pv), min(q.y for q in pv), min(q.z for q in pv))) / S
        mx = Vector((max(q.x for q in pv), max(q.y for q in pv), max(q.z for q in pv))) / S
        out.append({"vs": vs, "mn": mn, "mx": mx, "used": False})
    return out


def inside(it, x0, x1, y0, y1, z0=-1e9, z1=1e9):
    mn, mx = it["mn"], it["mx"]
    return mn.x >= x0 and mx.x <= x1 and mn.y >= y0 and mx.y <= y1 and mn.z >= z0 and mx.z <= z1


def apply(it, pm, fn):
    """fn(pre_gen: Vector) -> nova posicao pre (unidades do gerador)."""
    for v in it["vs"]:
        p = pm.vertices[v.index].co / S
        v.co = v.co + (fn(p) - p) * S
    it["used"] = True


# ---- funcoes de altura
CT = 4.75                      # tampo do balcao (z absoluto do gerador)
K = 3.15 / (CT - FZ)           # 3.55 -> 3.15 acima do piso
DROP = (CT - FZ) * (1 - K)


def f_counter(p):
    z = p.z
    if z <= FZ:
        nz = z
    elif z <= CT:
        nz = FZ + (z - FZ) * K
    elif z <= CT + 4.0:
        nz = z - DROP
    elif z <= CT + 5.0:
        nz = z - DROP * (CT + 5.0 - z)
    else:
        nz = z
    return Vector((p.x, p.y, nz))


def f_scale(cx, cy, z0, sx, sy, sz):
    return lambda p: Vector((cx + (p.x - cx) * sx, cy + (p.y - cy) * sy, z0 + (p.z - z0) * sz))


def f_lift(dx, dy, dz):
    return lambda p: Vector((p.x + dx, p.y + dy, p.z + dz))


TABLE_Z = 1.12
data = {}
for n in OBJS:
    obj = bpy.data.objects["SM_MapV2_LM_Cafe_" + n]
    pm = pre[obj.name]
    assert len(pm.vertices) == len(obj.data.vertices), n
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
    data[n] = (obj, pm, bm, islands(bm, pm))

stats = {}
def count(k): stats[k] = stats.get(k, 0) + 1

# 1) mesas: comunitaria e booth (tampo + pes) e o que esta em cima delas
tables = [(-12.25, -3.55, 15.25, 17.75, -7.9, 16.5, 1.1, 1.3, "comunitaria")]
for y0, y1, yc in ((2.3, 5.9, 4.1), (8.2, 11.8, 10.0)):
    tables.append((13.9, 16.4, y0 - 0.1, y1 + 0.1, 15.15, yc, 1.1, 1.1, "booth"))
for x0, x1, y0, y1, cx, cy, sx, sy, tag in tables:
    top = FZ + 3.0
    fn = f_scale(cx, cy, FZ, sx, sy, TABLE_Z)
    obj, pm, bm, isl = data["Assentos"]
    for it in isl:
        if not it["used"] and inside(it, x0, x1, y0, y1, FZ - 0.1, top + 0.05):
            apply(it, pm, fn); count("mesa_" + tag)
    for n in OBJS:
        obj, pm, bm, isl = data[n]
        for it in isl:
            if not it["used"] and inside(it, x0, x1, y0, y1, top - 0.1, top + 2.0):
                c = (it["mn"] + it["mx"]) / 2
                apply(it, pm, f_lift((c.x - cx) * (sx - 1), (c.y - cy) * (sy - 1), (top - FZ) * (TABLE_Z - 1)))
                count("em_cima_" + tag)

# 2) banquetas da mesa comunitaria sobem junto (assento 2.02 -> 2.26)
obj, pm, bm, isl = data["Assentos"]
for x in (-11.0, -8.9, -6.8, -4.7):
    for y in (14.1, 18.9):
        for it in isl:
            if not it["used"] and inside(it, x - 0.72, x + 0.72, y - 0.72, y + 0.72, FZ - 0.1, FZ + 2.15):
                apply(it, pm, f_scale(x, y, FZ, 1, 1, TABLE_Z)); count("banqueta")

# 3) banquetas altas: assento mais baixo (pernas sob o tampo)
for x in (-12.6, -10.0, -7.4):  # balcao de janela: tampo FZ+3.52, assento 2.8 -> 2.3
    for it in isl:
        if not it["used"] and inside(it, x - 0.8, x + 0.8, 3.7 - 0.8, 3.7 + 0.8, FZ - 0.1, FZ + 2.95):
            apply(it, pm, f_scale(x, 3.7, FZ, 1, 1, 2.3 / 2.8)); count("alta_janela")
obj, pm, bm, isl = data["Terraco"]
for y in (4.2, 6.6, 9.0, 11.4):  # bar do terraco: tampo DZ+3.45, assento 3.1 -> 2.35
    for it in isl:
        if not it["used"] and inside(it, 15.8 - 0.8, 15.8 + 0.8, y - 0.8, y + 0.8, DZ - 0.1, DZ + 3.25):
            apply(it, pm, f_scale(15.8, y, DZ, 1, 1, 2.35 / 3.1)); count("alta_terraco")

# 4) balcao em L + bancada dos fundos (objeto Balcao inteiro) e o que estiver em cima vindo de outros objetos
obj, pm, bm, isl = data["Balcao"]
for it in isl:
    if not it["used"]:
        apply(it, pm, f_counter); count("balcao")
FOOT = ((1.7, 13.1, 20.2, 23.2), (12.7, 15.7, 12.7, 23.2), (1.3, 17.6, 28.8, 31.1))
for n in ("Assentos", "Decoracao"):
    obj, pm, bm, isl = data[n]
    for it in isl:
        if it["used"]:
            continue
        c = (it["mn"] + it["mx"]) / 2
        if it["mn"].z >= 4.3 and it["mn"].z <= CT + 0.3 and any(a <= c.x <= b and d <= c.y <= e for a, b, d, e in FOOT):
            apply(it, pm, f_counter); count("em_cima_balcao_" + n)

for n in OBJS:
    obj, pm, bm, isl = data[n]
    bm.to_mesh(obj.data); bm.free(); obj.data.update()
print("STATS", stats)
bpy.ops.wm.save_mainfile()
