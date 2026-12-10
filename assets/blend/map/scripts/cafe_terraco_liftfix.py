"""Desfaz a subida do terraco (cafe_ampliar.py, regra LIFT) nas pecas baixas que nao deviam subir.

A regra levantou tudo acima de LIFT_H0 nos blocos altos do deck; isso pegou tambem pecas baixas encostadas neles:
tampo e xicaras do bar, plantas das floreiras, letras e moldura do quadro de giz, graos de cafe nas xicaras.
Aqui: em toda ilha do Terraco com topo original abaixo de DZ+5.5 (exceto lona/franja dos guarda-sois), os vertices
que subiram LIFT voltam ao lugar; o bar volta a altura original (a subida de 0.4 de cafe_mesas_r6.py vinha da medicao no tampo esticado).
Uso: blender -b mapa_arthur_studs.blend --python-exit-code 1 -P scripts/cafe_terraco_liftfix.py -- <blend_pre_ampliacao>
"""
import bpy, bmesh, sys
from mathutils import Vector

S = 1.925; DZ = 16.2; LIFT = 6.4; L = 1.1 / 0.6
BAR_UP = 0.0  # o bar volta a altura original: com o tampo inteiro, banqueta (assento ~2.15) fica a +1.5 do tampo
UMBR = ((-12.5, 8.0), (-1.5, 9.5), (9.5, 7.5))
pre_path = sys.argv[sys.argv.index("--") + 1]
with bpy.data.libraries.load(pre_path) as (src, dst):
    dst.objects = ["SM_MapV2_LM_Cafe_Terraco"]
pm = [o for o in dst.objects][0].data
obj = bpy.data.objects["SM_MapV2_LM_Cafe_Terraco"]
bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
isl, seen = [], set()
for f in bm.faces:
    if f.index in seen:
        continue
    st, comp = [f], []
    seen.add(f.index)
    while st:
        g = st.pop(); comp.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen:
                    seen.add(h.index); st.append(h)
    vs = list({v for g in comp for v in g.verts})
    pv = [pm.vertices[v.index].co / S for v in vs]
    mn = Vector([min(q[i] for q in pv) for i in range(3)]); mx = Vector([max(q[i] for q in pv) for i in range(3)])
    isl.append((vs, mn, mx))
dzs = sorted(v.co.z - pm.vertices[v.index].co.z for vs, _, _ in isl for v in vs[:1])
base = dzs[len(dzs) // 2]
deck = DZ * S


def in_bar(mn, mx):
    return mn.x >= 16.4 and mx.x <= 19.0 and mn.y >= 2.6 and mx.y <= 13.0 and mn.z >= DZ - 0.15


bar_body = [(vs, mn, mx) for vs, mn, mx in isl if in_bar(mn, mx) and mx.z <= DZ + 3.6]
bar_h = max(mx.z for _, _, mx in bar_body) - DZ
kbar = (bar_h * S + BAR_UP * L) / (bar_h * S)
n_fix = n_bar = n_top = 0
for vs, mn, mx in isl:
    if mx.z - DZ >= 5.5:
        continue
    if mn.z - DZ >= 4.45 and any(abs((mn.x + mx.x) / 2 - ux) < 3.6 and abs((mn.y + mx.y) / 2 - uy) < 3.6 for ux, uy in UMBR):
        continue  # lona e franja do guarda-sol
    if in_bar(mn, mx) and mx.z <= DZ + 3.6:  # corpo e tampo do bar: refaz a partir do original
        for v in vs:
            pz = pm.vertices[v.index].co.z
            v.co.z = base + deck + (pz - deck) * kbar
        n_bar += 1
        continue
    if in_bar(mn, mx):  # o que esta em cima do bar: original + 0.4 stud
        for v in vs:
            v.co.z = pm.vertices[v.index].co.z + base + BAR_UP * L
        n_top += 1
        continue
    hit = False
    for v in vs:
        if v.co.z - pm.vertices[v.index].co.z - base > LIFT / 2:
            v.co.z -= LIFT; hit = True
    n_fix += hit
bm.to_mesh(obj.data); bm.free(); obj.data.update()
print("LIFTFIX base %.3f bar_h %.2f kbar %.3f fixed %d bar %d bar_top %d" % (base, bar_h, kbar, n_fix, n_bar, n_top))
bpy.ops.wm.save_mainfile()
