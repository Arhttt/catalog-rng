"""Aterro natural (voxel) em volta das fundacoes dos landmarks: o chao do predio "assenta" no mapa.

Para cada landmark gera SM_MapV2_<Nome>_Berm no MESMO padrao do terreno: blocos de 6.6 studs na grade
do mapa (alinhados ao mundo) e patamares de 2.2 studs nos mesmos niveis dos patamares do gramado. A altura
segue um perfil em S (patamar mais alto logo abaixo do piso, descendo ate o nivel do terreno), com contorno
ondulado por ruido de baixa frequencia e sem degraus isolados. Grama do terreno no topo e nas laterais.
A escadaria e os caminhos de pedra ficam livres.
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

# grade do terreno do mapa (SM_MapV2_Terrain_*): blocos de 6.6 studs alinhados ao mundo, patamares de 2.2 studs
TC = 6.597923
OX, OY = 5.33, 3.97  # linhas da grade: x = OX + k*TC, y = OY + k*TC
Z0, TL = 0.7, 2.1995  # topos dos patamares: z = Z0 + k*TL (7.3, 9.5, 11.69, 13.89, 16.09...)
REACH = 135.0  # alcance (studs) da busca de paredao/patamares altos em volta do predio
GAP = 125.0  # vao maximo predio-paredao (studs) preenchido ate o piso
RUN = 3.0  # celulas de piso por patamar na descida do aterro (degraus largos, menos artificial)
CHEEK = 4.0  # quanto (studs) a mureta lateral avanca sobre a ponta dos degraus
PARAPET = 1.3  # altura da mureta acima de cada degrau
RING = 2  # celulas de piso por patamar nos aneis em volta do predio e na descida ate o caminho
CLOSE = 3  # raio (celulas) do fechamento que preenche recantos baixos junto do predio
# nome: (largura media do talude, semente, preenche o vao ate o paredao)
BERMS = {"Cafe": (36.0, 501, True), "Library": (36.0, 502, False), "Museum": (12.0, 503, False)}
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


def _rbox(bm, m, x0, x1, y0, y1, z0, z1, mat):
    """Caixa no referencial do predio (m = ancora sem z); z em coordenadas do mundo."""
    vs = [bm.verts.new((m @ mathutils.Vector((x, y, 0))).xy[:] + (z,)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        bm.faces.new([vs[k] for k in f]).material_index = mat


def _mountain(dg, x, y):
    """Topo de montanha/paredao (SM_MapV2_Mtn_*) sobre o ponto, se houver."""
    o = mathutils.Vector((x, y, 300.0))
    for _ in range(12):
        hit, loc, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, o, mathutils.Vector((0, 0, -1)))
        if not hit:
            return None
        if ob.name.startswith("SM_MapV2_Mtn_"):
            return loc.z
        if ob.name.startswith("SM_MapV2_Terrain"):
            return None
        o = loc - mathutils.Vector((0, 0, 0.01))
    return None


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


def lift_trees(cells):
    """Arvores do gramado sobre celulas aterradas sobem junto com o chao (z original guardado: rodar de novo
    nao acumula)."""
    for ob in bpy.data.objects:
        if ob.type != "MESH" or "Tree" not in ob.name or ob.parent is not None or ob.name.startswith("SM_LM_"):
            continue
        k = (math.floor((ob.location.x - OX) / TC), math.floor((ob.location.y - OY) / TC))
        if k not in cells:
            continue
        cx, cy, g, gl, lvl, free = cells[k][:6]
        if not free or lvl <= gl:
            continue
        base = ob.get("z_before_berm", ob.location.z)
        ob["z_before_berm"] = base
        ob.location.z = max(ob.location.z, base + (lvl - gl) * TL)


def build_berm(nm, dg, terr, mats):
    width, seed, fill_gap = BERMS[nm]
    anchor = bpy.data.objects[f"LM_{nm}_MapAnchor"]
    (x0, x1, y0, y1), door = footprint(nm)
    rot = anchor.rotation_euler.z
    flat = mathutils.Matrix.Translation((anchor.location.x, anchor.location.y, 0)) @ mathutils.Matrix.Rotation(rot, 4, "Z")
    inv = flat.inverted()
    top_f = anchor.location.z - PL["BURY"]
    n_steps = json.load(open(os.path.join(PL["OUT"], "landmark_placements.json"), encoding="utf-8"))["landmarks"][nm]["steps"]
    sw = min(40.0, (x1 - x0) - 8.0)
    st = (door - sw / 2 - n_steps * 0.6 - 0.5, door + sw / 2 + n_steps * 0.6 + 0.5, y0 - n_steps * PL["STEP_D"] - 0.5)

    front = [PL["_ground"](dg, terr, *(flat @ mathutils.Vector((door + u, y0 - 3.0, 0))).xy) for u in (-sw / 2, 0, sw / 2)]
    gs = min(z for z in front if z is not None)
    hs = (top_f - gs) / (n_steps + 0.25)
    # muretas: por lado, avancam ate cobrir qualquer patamar do terreno que fique acima dos degraus
    # inner[sgn][k]: meia-largura livre do degrau k (1..n); so os degraus de baixo estreitam se o terreno subir ali
    inner = {}
    for sgn in (-1, 1):
        a = sw / 2 - CHEEK
        row = [a]
        for k in range(1, n_steps + 1):
            for u in [0.5 * t for t in range(0, int(2 * (sw / 2 - CHEEK)) + 1)]:
                gp_ = flat @ mathutils.Vector((door + sgn * u, y0 - (k - 0.5) * PL["STEP_D"], 0))
                z = PL["_ground"](dg, terr, gp_.x, gp_.y)
                if z is not None and z > top_f - k * hs + 0.05:
                    a = min(a, max(4.0, u - 1.0))
                    break
            row.append(a)
        inner[sgn] = row

    def half(sgn, ly):
        k = min(n_steps, max(1, math.ceil((y0 - ly) / PL["STEP_D"])))
        return inner[sgn][k]

    def local(x, y):
        return inv @ mathutils.Vector((x, y, 0))

    def on_stair(x, y):
        lp = local(x, y)
        # so a parte visivel dos degraus (entre as muretas) fica livre de grama; a grama pode encostar nas muretas
        return door - half(-1, lp.y) - 0.6 < lp.x < door + half(1, lp.y) + 0.6 and st[2] - 1.0 < lp.y < y0 + 0.5

    near = width * 1.6 + TC  # faixa do talude: so aqui os filtros mexem no gramado
    pad = max(near, REACH) if fill_gap else near  # alcance da busca de paredao/patamares altos
    corners = [flat @ mathutils.Vector((x, y, 0)) for x in (x0 - pad, x1 + pad) for y in (y0 - pad, y1 + pad)]
    i0 = math.floor((min(c.x for c in corners) - OX) / TC)
    i1 = math.ceil((max(c.x for c in corners) - OX) / TC)
    j0 = math.floor((min(c.y for c in corners) - OY) / TC)
    j1 = math.ceil((max(c.y for c in corners) - OY) / TC)
    lmax = math.floor((top_f - 0.15 - Z0) / TL)  # patamar logo abaixo do piso
    cells = {}  # (i, j) -> [cx, cy, g, nivel_terreno, nivel_final, livre, encostada, dist, caminho]
    for i in range(i0, i1):
        for j in range(j0, j1):
            cx, cy = OX + (i + 0.5) * TC, OY + (j + 0.5) * TC
            lp = local(cx, cy)
            d = math.hypot(max(x0 - lp.x, 0.0, lp.x - x1), max(y0 - lp.y, 0.0, lp.y - y1))
            if d > pad:
                continue
            g = PL["_ground"](dg, terr, cx, cy)
            if g is None:
                continue
            gl = round((g - Z0) / TL)
            q = TC * 0.45
            pts = [(cx + a, cy + b) for a in (-q, 0, q) for b in (-q, 0, q)]
            path = any(_blocked(dg, x, y) for x, y in pts[::2])
            sq = [(cx + a * TC / 2, cy + b * TC / 2) for a in (-1, -0.5, 0, 0.5, 1) for b in (-1, -0.5, 0, 0.5, 1)]
            free = not path and not any(on_stair(x, y) for x, y in sq)  # nenhum canto da celula sobre os degraus
            mz = _mountain(dg, cx, cy)
            if mz is not None and mz > g + 1.0:  # paredao/montanha: conta como parede alta, nunca recebe bloco
                cells[(i, j)] = [cx, cy, g, gl, round((mz - Z0) / TL), False, False, d, False]
                continue
            edge = free and d < TC * 0.75  # encostada na fundacao: patamar logo abaixo do piso (esconde a parede)
            cells[(i, j)] = [cx, cy, g, gl, max(gl, lmax) if edge else gl, free, edge, d, path]

    def cheb_field(srcs):
        """Distancia de Chebyshev (em celulas) ate o conjunto srcs, por BFS na grade."""
        dist = {k: 0 for k in srcs}
        front = list(srcs)
        while front:
            nxt = []
            for i, j in front:
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        q = (i + a, j + b)
                        if q in cells and q not in dist:
                            dist[q] = dist[(i, j)] + 1
                            nxt.append(q)
            front = nxt
        return dist

    # 1) aneis a partir da fundacao: um patamar a cada RING celulas (linhas retas na grade do mundo, como o terreno)
    dup = cheb_field([k for k, c in cells.items() if c[6]])
    # 2) teto pelos caminhos: o gramado desce ate o caminho em patamares largos (sem vala ao lado do caminho)
    pths = [(k, c[3]) for k, c in cells.items() if c[8]]

    def cap(i, j):
        best = lmax
        for (pi, pj), pl in pths:
            v = pl + max(abs(pi - i), abs(pj - j)) // RING
            if v < best:
                best = v
        return best

    caps = {k: cap(*k) for k, c in cells.items() if c[5] and not c[6]}
    for k, c in cells.items():
        if k in caps and k in dup:
            c[4] = max(c[3], min(lmax, lmax - (dup[k] - 1) // RING, caps[k]))
    # 3) entre o predio e o paredao: plato no nivel do piso; na boca do vao desce um patamar a cada RUN celulas
    walls = [(c[0], c[1]) for c in cells.values() if c[4] >= lmax and not c[5] and c[4] > c[3]]
    walls += [(c[0], c[1]) for c in cells.values() if c[3] >= lmax]
    for k, c in cells.items():
        if not fill_gap or k not in caps or not walls:
            continue
        lp = local(c[0], c[1])
        bx, by = min(max(lp.x, x0), x1), min(max(lp.y, y0), y1)
        vb = flat.to_3x3() @ mathutils.Vector((bx - lp.x, by - lp.y, 0.0))
        dbl = vb.length
        wx, wy = min(walls, key=lambda w: (w[0] - c[0]) ** 2 + (w[1] - c[1]) ** 2)
        vw = mathutils.Vector((wx - c[0], wy - c[1], 0.0))
        if vw.length < 1e-3 or dbl < 1e-3 or vb.normalized().dot(vw.normalized()) > -0.35:
            continue  # nao esta entre o predio e uma parede alta
        excess = dbl + vw.length - GAP
        lv = lmax if excess <= 0 else lmax - math.ceil(excess / (TC * RUN))
        c[4] = max(c[4], min(lmax, lv, caps[k]))

    # 4) bolsoes: fechamento morfologico (recantos baixos cercados sobem ao nivel em volta), respeitando o teto
    def _win(src, i, j, r, fn):
        return fn(src[(i + a, j + b)] for a in range(-r, r + 1) for b in range(-r, r + 1) if (i + a, j + b) in src)

    h0 = {k: c[4] for k, c in cells.items()}
    dil = {(i, j): _win(h0, i, j, CLOSE, max) for (i, j) in h0}
    for (i, j), c in cells.items():
        if (i, j) in caps:
            c[4] = max(c[4], min(lmax, caps[(i, j)], _win(dil, i, j, CLOSE, min)))
    # 5) limpeza: celula com menos de 3 vizinhas (8) no mesmo nivel vira o nivel mais comum em volta. Some faixa
    # fina, ponta solta, morrinho e buraco: sobram so patamares largos com bordas limpas
    for _ in range(4):
        upd = {}
        for (i, j), c in cells.items():
            if (i, j) not in caps:
                continue
            nb = [cells[(i + a, j + b)][4] for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (i + a, j + b) in cells]
            if len(nb) < 8 or nb.count(c[4]) >= 3:
                continue
            best = max(set(nb), key=lambda v: (nb.count(v), v))
            upd[(i, j)] = max(c[3], min(lmax, caps[(i, j)], best))
        for k, v in upd.items():
            cells[k][4] = v
    lift_trees(cells)
    bm = bmesh.new()
    n = 0
    for (i, j), (cx, cy, g, gl, lvl, free, _e, _d, _p) in cells.items():
        if not free or lvl <= gl:
            continue
        top = Z0 + lvl * TL + 0.01  # 1 cm acima do patamar do terreno de mesmo nivel (sem plano coincidente)
        h = TC / 2 + 0.01
        r = gp._h(i, j, seed + 1)
        gi = 0 if r < 0.7 else (1 if r < 0.9 else 2)  # mesma mistura de grama dos patamares do terreno
        _box(bm, cx - h, cx + h, cy - h, cy + h, g - 1.0, top, gi, 0, 3)
        n += 1
    # muretas de pedra dos dois lados da escadaria: escondem a parede da fundacao e o serrilhado da grama
    fnd = bpy.data.objects[f"SM_MapV2_{nm}_Foundation"]
    mats = list(mats) + [fnd.material_slots[0].material]  # mesma pedra da escadaria
    stone = len(mats) - 1
    for sgn in (-1, 1):
        for k in range(1, n_steps + 1):
            a = inner[sgn][k]  # mureta avanca sobre a ponta dos degraus e cobre o alargamento
            b = sw / 2 + n_steps * 0.6 + 0.6
            ya, yb = y0 - k * PL["STEP_D"], y0 - (k - 1) * PL["STEP_D"] + (0.3 if k == 1 else 0.0)
            ztop = top_f - k * hs + PARAPET  # parapeito acima do degrau (le como mureta, nao como degrau)
            xs = sorted((door + sgn * a, door + sgn * b))
            _rbox(bm, flat, xs[0], xs[1], ya, yb, gs - 1.0, ztop, stone)
            n += 1
        # pilar no pe da mureta: segura o patamar de grama que encosta na base da escadaria
        a, b = inner[sgn][n_steps], sw / 2 + n_steps * 0.6 + 0.6
        xs = sorted((door + sgn * a, door + sgn * b))
        yb = y0 - n_steps * PL["STEP_D"]
        zs = [PL["_ground"](dg, terr, *(flat @ mathutils.Vector((x, y, 0))).xy) for x in (xs[0], (xs[0] + xs[1]) / 2, xs[1]) for y in (yb - 3.0, yb - 1.5, yb)]
        zt = max([top_f - n_steps * hs + PARAPET] + [z + PARAPET for z in zs if z is not None])
        _rbox(bm, flat, xs[0], xs[1], yb - 3.0, yb + 0.02, gs - 1.0, zt, stone)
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
    for ob in bpy.data.objects:  # arvores voltam a altura original antes de recalcular os aterros
        if "z_before_berm" in ob:
            ob.location.z = ob["z_before_berm"]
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
