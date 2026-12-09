"""Aterro natural (voxel) em volta das fundacoes dos landmarks: o chao do predio "assenta" no mapa.

Para cada landmark gera SM_MapV2_<Nome>_Berm: celulas de 2 studs alinhadas ao predio num anel em volta
da fundacao. A altura segue um perfil em S liso (rente ao piso junto da borda, sumindo no gramado) sobre
um chao de referencia unico, quantizado em curvas de nivel de 0.6 stud; a largura varia devagar ao longo
do perimetro. Topo e laterais em grama do terreno do mapa (sem faixas de terra). A frente da escadaria e os caminhos de pedra ficam livres.
Rode dentro do Blender (MCP).
"""

import importlib
import json
import math
import os
import sys

import bmesh
import bpy
import mathutils

_HERE = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\blend\map\scripts"
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import gravel_paths as gp  # noqa: E402

importlib.reload(gp)

_src = open(os.path.join(_HERE, "place_landmarks.py"), encoding="utf-8").read()
_src = _src.replace("RESULT = place()", "RESULT = {\"landmarks\": {}}")
PL = {"__file__": os.path.join(_HERE, "place_landmarks.py"), "__name__": "place_landmarks_lib"}
exec(compile(_src, PL["__file__"], "exec"), PL)

CELL = 2.0
LAYER = 0.6
# nome: (largura media do aterro em studs, semente)
BERMS = {"Cafe": (17.5, 501), "Library": (20.0, 502), "Museum": (9.0, 503)}
GRASS = ("M_Barrier_GrassMain", "M_Barrier_GrassSun", "M_Barrier_GrassDark")
DIRT = ("M_Barrier_DirtMain", "M_Barrier_DirtDark")
STONE = "M_Barrier_StoneMain"


def footprint(nm):
    """Pegada local (x0, x1, y0, y1) da fundacao (com MARGIN) e centro X da porta."""
    if nm == "Cafe":
        k = 1.75
        fp, door = (-33.0 * k, 33.0 * k, -27.0 * k, 38.0 * k), 0.0
    else:
        fp, door = PL["SPECS"][nm][3], PL["SPECS"][nm][4]
    m = PL["MARGIN"]
    return (fp[0] - m, fp[1] + m, fp[2] - m, fp[3] + m), door


def _box(bm, x0, x1, y0, y1, z0, z1, top_mat, side_mat, bot_mat):
    vs = [bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for f, mi in (((0, 2, 3, 1), bot_mat), ((4, 5, 7, 6), top_mat), ((0, 1, 5, 4), side_mat), ((2, 6, 7, 3), side_mat),
                  ((0, 4, 6, 2), side_mat), ((1, 3, 7, 5), side_mat)):
        bm.faces.new([vs[k] for k in f]).material_index = mi


def _box_m(bm, m, x0, x1, y0, y1, z0, z1, top_mat, side_mat, bot_mat):
    """Caixa no referencial XY de m (rotacao Z + translacao), z absoluto."""
    vs = []
    for z in (z0, z1):
        for y in (y0, y1):
            for x in (x0, x1):
                p = m @ mathutils.Vector((x, y, 0.0))
                vs.append(bm.verts.new((p.x, p.y, z)))
    for f, mi in (((0, 2, 3, 1), bot_mat), ((4, 5, 7, 6), top_mat), ((0, 1, 5, 4), side_mat), ((2, 6, 7, 3), side_mat),
                  ((0, 4, 6, 2), side_mat), ((1, 3, 7, 5), side_mat)):
        bm.faces.new([vs[k] for k in f]).material_index = mi


def _blocked(dg, x, y):
    """Celula ja ocupada por caminho/praca de pedra (o aterro nao cobre os caminhos)."""
    o = mathutils.Vector((x, y, 300.0))
    for _ in range(12):
        hit, loc, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, o, mathutils.Vector((0, 0, -1)))
        if not hit:
            return False
        if "_Path" in ob.name or "FountainPlaza" in ob.name or "Mine_Apron" in ob.name:
            return True
        if ob.name.startswith("SM_MapV2_Terrain"):
            return False
        o = loc - mathutils.Vector((0, 0, 0.01))
    return False


def build_berm(nm, dg, terr, mats):
    width, seed = BERMS[nm]
    anchor = bpy.data.objects[f"LM_{nm}_MapAnchor"]
    (x0, x1, y0, y1), door = footprint(nm)
    rot = anchor.rotation_euler.z
    flat = mathutils.Matrix.Translation((anchor.location.x, anchor.location.y, 0)) @ mathutils.Matrix.Rotation(rot, 4, "Z")
    inv = flat.inverted()
    top_f = anchor.location.z - PL["BURY"]
    n_steps = json.load(open(os.path.join(PL["OUT"], "landmark_placements.json"), encoding="utf-8"))["landmarks"][nm]["steps"]
    sw = min(40.0, (x1 - x0) - 8.0)
    stair = (door - sw / 2 - n_steps * 0.6 - 3.0, door + sw / 2 + n_steps * 0.6 + 3.0, y0 - n_steps * PL["STEP_D"] - 4.0)
    pad = width * 1.8 + 4.0
    stair_x = (door - sw / 2 - n_steps * 0.6 - 0.6, door + sw / 2 + n_steps * 0.6 + 0.6)
    # celulas no referencial do predio: os contornos do talude ficam paralelos as paredes (nada de serrilhado)
    us = [x0 - pad + CELL * (k + 0.5) for k in range(int((x1 - x0 + 2 * pad) / CELL))]
    vs = [y0 - pad + CELL * (k + 0.5) for k in range(int((y1 - y0 + 2 * pad) / CELL))]
    ring = []
    for u in us:
        for v in vs:
            dx, dy = max(x0 - u, 0.0, u - x1), max(y0 - v, 0.0, v - y1)
            d = math.hypot(dx, dy)
            if d <= 0.0 or d > width * 1.7:
                continue
            if v < y0 and stair_x[0] < u < stair_x[1] and v > stair[2]:
                continue  # so a propria escadaria fica livre: o talude encosta nas laterais dela
            ring.append((u, v, d))
    samples = []
    for u, v, d in ring:
        wp = flat @ mathutils.Vector((u, v, 0))
        g = PL["_ground"](dg, terr, wp.x, wp.y)
        samples.append(g)
    # chao local suavizado (media 7x7 celulas): o pe do talude acompanha o terreno sem copiar os degraus dele
    gmap = {(math.floor(u / CELL), math.floor(v / CELL)): g for (u, v, d), g in zip(ring, samples) if g is not None}

    def gsmooth(u, v):
        ci, cj = math.floor(u / CELL), math.floor(v / CELL)
        vals = [gmap[(ci + a, cj + b)] for a in range(-3, 4) for b in range(-3, 4) if (ci + a, cj + b) in gmap]
        return sum(vals) / len(vals)
    lv = {}  # (iu, iv) -> (u, v, g, nivel); nivel = curva de nivel absoluta (z = nivel * LAYER), -1 = sem aterro
    lmax = math.floor((top_f - 0.06) / LAYER)
    for (u, v, d), g in zip(ring, samples):
        key = (math.floor(u / CELL), math.floor(v / CELL))
        lv[key] = (u, v, g, -1)
        if g is None:
            continue
        wp = flat @ mathutils.Vector((u, v, 0))
        # borda organica: largura e distancia distorcidas por ruido 2D de baixa frequencia em coordenadas do
        # mundo (contornos ondulados que entram na grama como os patamares do terreno, nada paralelo a parede)
        w = width * (0.75 + 0.6 * gp._noise(wp.x / 40.0, wp.y / 40.0, seed + 40))
        d = max(0.0, d + (gp._noise(wp.x / 26.0, wp.y / 26.0, seed + 30) - 0.5) * width * 0.55)
        if d > w or _blocked(dg, wp.x, wp.y):
            continue
        t = d / w
        f = 0.5 * (1.0 + math.cos(math.pi * t))  # perfil em S: ombro rente ao piso, pe que some no gramado
        gs = gsmooth(u, v)
        hgt = gs + (top_f - gs) * f
        lv[key] = (u, v, g, min(lmax, math.floor(hgt / LAYER + 0.5)))
    # limpeza: sem ilhas nem buracos de uma celula (degrau isolado vira o nivel dos vizinhos)
    for _ in range(3):
        nxt = dict(lv)
        for (a, b), (u, v, g, lvl) in lv.items():
            nb = [lv[q][3] for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)) if q in lv]
            if len(nb) < 4:
                continue
            if lvl > max(nb):
                nxt[(a, b)] = (u, v, g, max(nb))
            elif lvl < min(nb) and g is not None:
                nxt[(a, b)] = (u, v, g, min(nb))
        lv = nxt
    bm = bmesh.new()
    n = 0
    for (u, v, g, lvl) in lv.values():
        if g is None or lvl < 0:
            continue
        top = min(lvl * LAYER, top_f - 0.06)
        if top - g < 0.25:
            continue  # terreno ja esta nessa altura
        k = (int(u // CELL) % 3) * 3 + int(v // CELL) % 3
        top += 0.004 * k
        hb = CELL / 2 + 0.02 + 0.004 * k
        gi = 0 if gp._h(int(u), int(v), seed + 1) < 0.85 else 1
        # laterais em grama: degraus de 0.6 viram curvas de nivel discretas, sem faixas de terra
        _box_m(bm, flat, u - hb, u + hb, v - hb, v + hb, g - 1.5 - 0.01 * k, top, gi, gi, 3)
        n += 1
    old = bpy.data.objects.get(f"SM_MapV2_{nm}_Berm")
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    col = bpy.data.objects[f"SM_MapV2_{nm}_Foundation"].users_collection[0]
    if n == 0:
        bm.free()
        return None, 0
    ob = PL["kit"].finalize_bmesh_object(col, f"SM_MapV2_{nm}_Berm", bm, mats)
    return ob, n


def run():
    mats = [bpy.data.materials[k] for k in GRASS + DIRT + (STONE,)]
    dg = bpy.context.evaluated_depsgraph_get()
    terr = PL["_terrain"]()
    out = {}
    for nm in BERMS:
        ob, n = build_berm(nm, dg, terr, mats)
        if ob is not None:
            out[nm] = (n, sum(len(p.vertices) - 2 for p in ob.data.polygons))
    path = os.path.join(PL["OUT"], "landmark_placements.json")
    data = json.load(open(path, encoding="utf-8"))
    for nm in out:
        data["landmarks"][nm]["berm"] = f"SM_MapV2_{nm}_Berm"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return out


RESULT = run()
print(RESULT)
