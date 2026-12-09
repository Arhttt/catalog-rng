"""Parede interna do Museu em cor de contraste para o T-Rex (osso creme) se destacar.

Roda no Blender (MCP): runpy.run_path(path). Nao cria nem apaga geometria: so troca o material das faces
de `M_LM_brick` de SM_MapV2_LM_Museum_Shell que olham para DENTRO do salao (e do tambor da cupula)
para `M_LM_museum_wall` (copia do brick, mesmos studs, outra cor). A fachada externa continua creme.
Idempotente; rode de novo depois de regerar o Museu com remodel_landmarks.py.
"""

import bpy
from mathutils import Vector

S, T = 1.1, 1.5  # studs -> unidades do mapa; espessura das paredes (remodel_landmarks.py)
COLOR = "2B5F63"  # verde-azulado escuro de museu
SRC, DST = "M_LM_brick", "M_LM_museum_wall"
# volumes internos em studs locais do Museu: salao (x -40..40, y 0..50, z 1..26) e tambor (x -17..17, y 8..42, z 26..41)
ROOMS = (((-40 + T, 40 - T), (T, 50 - T), (1.0, 26.0)), ((-17 + T, 17 - T), (8 + T, 42 - T), (26.0, 41.0)))


def _lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def _inside(p):
    return any(a[0] < p.x < a[1] and b[0] < p.y < b[1] and c[0] < p.z < c[1] for a, b, c in ROOMS)


def run():
    ob = bpy.data.objects["SM_MapV2_LM_Museum_Shell"]
    me = ob.data
    dst = bpy.data.materials.get(DST)
    if dst is None:
        dst = bpy.data.materials[SRC].copy()
        dst.name = DST
    bsdf = next(n for n in dst.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = _lin(COLOR)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.7
    dst.diffuse_color = (*rgb, 1.0)
    if DST not in [m.name for m in me.materials if m]:
        me.materials.append(dst)
    names = [m.name if m else "" for m in me.materials]
    si, di = names.index(SRC), names.index(DST)
    n = 0
    for f in me.polygons:
        if f.material_index not in (si, di):
            continue
        probe = (f.center + f.normal * 1.0) / S  # 1 unidade para fora da face, em studs
        want = di if _inside(probe) else si
        if f.material_index != want:
            f.material_index = want
        n += want == di
    me.update()
    return n


print("faces internas pintadas:", run())
