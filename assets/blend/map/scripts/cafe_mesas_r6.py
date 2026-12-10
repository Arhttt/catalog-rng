"""Mesa no tamanho exato do R6 sentado (rodar UMA vez, depois de cafe_alturas_r6.py).

Regra: tampo 1.5 stud acima do assento (meio do tronco) e borda da mesa a 0.9 stud do centro do assento
(tronco de 1 stud de profundidade + folga). Distancias medidas no Studio (raycast a partir de cada Seat) e
passadas aqui como recuo em studs, na mesma ordem dos Seats de cafe_seats.py.

Uso: blender -b mapa_arthur_studs.blend --python-exit-code 1 -P scripts/cafe_mesas_r6.py -- <blend_pre_ampliacao>
"""
import bpy, bmesh, sys
from mathutils import Vector

S = 1.925
FZ, DZ = 1.2, 16.2
L = 1.1 / 0.6          # 1 stud no Studio = L unidades locais do objeto
PRE_BLEND = sys.argv[sys.argv.index("--") + 1]
OBJS = ("Assentos", "Terraco", "Decoracao")
EDGE = 0.9             # borda da mesa -> centro do assento (studs)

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


data = {}
for n in OBJS:
    obj = bpy.data.objects["SM_MapV2_LM_Cafe_" + n]
    pm = pre[obj.name]
    assert len(pm.vertices) == len(obj.data.vertices), n
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
    data[n] = (obj, pm, bm, islands(bm, pm))


def pick(n, x0, x1, y0, y1, z0, z1):
    obj, pm, bm, isl = data[n]
    got = []
    for it in isl:
        mn, mx = it["mn"], it["mx"]
        if not it["used"] and mn.x >= x0 and mx.x <= x1 and mn.y >= y0 and mx.y <= y1 and mn.z >= z0 and mx.z <= z1:
            got.append(it)
    return got


def move(its, look, studs, sz=1.0, dz_studs=0.0):
    """Escala z em torno do pe (z minimo atual) e desloca `studs` na direcao `look` (eixos do gerador)."""
    if not its:
        return 0
    base = min(v.co.z for it in its for v in it["vs"])
    off = Vector((look[0], look[1], 0)) * studs * L + Vector((0, 0, dz_studs * L))
    for it in its:
        for v in it["vs"]:
            v.co = Vector((v.co.x, v.co.y, base + (v.co.z - base) * sz)) + off
        it["used"] = True
    return len(its)


# recuo medido (studs) por Seat; mover = medido - EDGE
measured = {1: 1.7, 2: 1.7, 3: 1.7, 8: 2.2 + 1.3, 9: 2.2 + 1.3, 10: 1.2, 11: 1.7, 12: 1.7, 13: 1.3, 14: 1.3, 15: 1.6,
            16: 1.6, 17: 1.3, 27: 1.5, 28: 1.2, 29: 1.4, 30: 1.2, 31: 1.5, 32: 1.3, 33: 1.2, 34: 1.5, 35: 1.3}
for i in range(18, 26):
    measured[i] = 1.9
for i in range(36, 40):
    measured[i] = 1.9

CHAIR_Z = 1.97 / 2.31      # assento 2.31 -> 1.97 (mesa 3.47)
BANQ_Z = 2.03 / 2.37       # assento 2.37 -> 2.03 (mesa 3.53)
JANELA_Z = 2.2 / 2.42      # balcao de janela 3.70
BAR_UP = 0.4               # bar do terraco sobe 0.4 stud
BARSTOOL_Z = (2.47 - 0.33) / 2.47
st = {}


def chair(n, seat, x, y, z0, look, sz, r=0.9, h=4.7):
    st[seat] = move(pick(n, x - r, x + r, y - r, y + r, z0 - 0.15, z0 + h), look, measured[seat] - EDGE, sz)


# booth: mesas vao 1.3 stud em direcao ao sofa (+x) e sobem 0.1; o que esta em cima vai junto
for y0, y1, yc in ((2.3, 5.9, 4.1), (8.2, 11.8, 10.0)):
    tb = pick("Assentos", 13.9, 16.4, y0 - 0.1, y1 + 0.1, FZ - 0.1, FZ + 3.4)
    top_items = [it for n in ("Assentos", "Decoracao") for it in pick(n, 13.9, 16.4, y0 - 0.1, y1 + 0.1, FZ + 2.9, FZ + 5.5)]
    base = min(v.co.z for it in tb for v in it["vs"])
    top = max(v.co.z for it in tb for v in it["vs"])
    k = (top - base + 0.1 * L) / (top - base)
    st["booth_mesa_%s" % yc] = move(tb, (1, 0), 1.3, k)
    st["booth_top_%s" % yc] = move(top_items, (1, 0), 1.3, 1.0, 0.1)
# cadeiras do booth (olham +x)
chair("Assentos", 8, 12.75, 4.1, FZ, (1, 0), CHAIR_Z)
chair("Assentos", 9, 12.75, 10.0, FZ, (1, 0), CHAIR_Z)
# mesas redondas
seat = 10
for x, y in ((-15.6, 9.0), (-9.0, 9.6), (6.2, 7.8), (6.8, 14.6)):
    chair("Assentos", seat, x - 2.1, y, FZ, (1, 0), CHAIR_Z); seat += 1
    chair("Assentos", seat, x + 2.1, y, FZ, (-1, 0), CHAIR_Z); seat += 1
# banquetas da mesa comunitaria
seat = 18
for x in (-11.0, -8.9, -6.8, -4.7):
    chair("Assentos", seat, x, 14.1, FZ, (0, 1), BANQ_Z, r=0.75, h=2.4); seat += 1
    chair("Assentos", seat, x, 18.9, FZ, (0, -1), BANQ_Z, r=0.75, h=2.4); seat += 1
# banquetas altas do balcao de janela (olham -y)
for seat, x in ((1, -12.6), (2, -10.0), (3, -7.4)):
    chair("Assentos", seat, x, 3.7, FZ, (0, -1), JANELA_Z, r=0.82, h=3.0)
# terraco: cadeiras das mesas com guarda-sol
seat = 27
for x, y in ((-12.5, 8.0), (-1.5, 9.5), (9.5, 7.5)):
    chair("Terraco", seat, x - 2.2, y, DZ, (1, 0), CHAIR_Z); seat += 1
    chair("Terraco", seat, x + 2.2, y, DZ, (-1, 0), CHAIR_Z); seat += 1
    chair("Terraco", seat, x, y - 2.2, DZ, (0, 1), CHAIR_Z); seat += 1
# bar do terraco: sobe 0.4; banquetas descem e chegam perto (olham +x)
bar = pick("Terraco", 16.4, 19.0, 2.6, 13.0, DZ - 0.15, DZ + 3.6)
bar_top = pick("Terraco", 16.4, 19.0, 2.6, 13.0, DZ + 3.3, DZ + 5.0)
base = min(v.co.z for it in bar for v in it["vs"])
top = max(v.co.z for it in bar for v in it["vs"])
st["bar"] = move(bar, (0, 0), 0, (top - base + BAR_UP * L) / (top - base))
st["bar_top"] = move(bar_top, (0, 0), 0, 1.0, BAR_UP)
for seat, y in ((36, 4.2), (37, 6.6), (38, 9.0), (39, 11.4)):
    chair("Terraco", seat, 15.8, y, DZ, (1, 0), BARSTOOL_Z, r=0.82, h=3.3)

for n in OBJS:
    obj, pm, bm, isl = data[n]
    bm.to_mesh(obj.data); bm.free(); obj.data.update()
print("STATS", st)
bpy.ops.wm.save_mainfile()
