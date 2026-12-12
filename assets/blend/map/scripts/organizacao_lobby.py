"""Organizacao natural do lobby (Catalog RNG, 2026-12-11).

Plano aprovado: assets/previews/organizacao_lobby_plano.png. Nao mexe em predios, penhascos, praia, pier, poco da
cachoeira, spawns, tags nem prompts; nao remodela o relevo (tudo fica POR CIMA do terreno existente).

Gera, no mapa_arthur_studs.blend (coords Blender = Studio x 1.1, (x, -z, y)):
  COL_Map_V2_Organizacao      malhas novas (exportadas como MapV3_Organizacao_*.fbx):
      caminho principal (praia -> praca), 5 caminhos curvos ate as portas, 6 trilhas de terra batida,
      riacho com lagoinha, terra gasta nas portas, franja do patio do Cafe V2, anel no piso da praca,
      manchas de flores / tufos / cogumelos / pedrinhas agrupadas por zona.
  COL_Org_Protos (oculta)     prototipos novos (coqueiro, cadeira de praia, guarda-sois, mesa de piquenique,
                              tronco caido, pedra grande com musgo, horta) -> MapV3_OrgProtos_01.fbx
  COL_Org_Inst                instancias (copias ligadas) de prototipos/arvores so para revisao no Blender.
  assets/fbx/map/organizacao_placements.json   lista de clones para o Studio.
Os 4 caminhos retos antigos (SM_MapV2_<Cafe|Library|Mine|Museum>_Path) so sao OCULTADOS.

    import organizacao_lobby as O
    O.build()            # tudo acima (idempotente: recria as colecoes novas)
    O.qa()               # qa_check --profile roblox por objeto (junto com o chao embaixo)
    O.export()           # FBX + manifestos + placements
"""

import importlib
import json
import math
import os
import random
import sys

import bmesh
import bpy
import mathutils

HERE = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\blend\map\scripts"
KIT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\stud-world-art-modeling\scripts"
for p in (HERE, KIT):
    if p not in sys.path:
        sys.path.insert(0, p)
import gravel_paths as gp  # noqa: E402
import stud_pro_kit as kit  # noqa: E402
import terracos_deco as D  # noqa: E402
import terracos_lobby as TL  # noqa: E402

importlib.reload(gp)

OUT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\fbx\map"
COL = "COL_Map_V2_Organizacao"
PROTO_COL = "COL_Org_Protos"
INST_COL = "COL_Org_Inst"
B = 1.1
F = (-1303.0, -216.0)  # centro da fonte
SPAWN = (-1300.0, -51.0)
PARK = (-600.0, 0.0, -560.0)  # prototipos novos estacionados fora do mapa (coords Studio), i -> +40 em x

# ============================================================================ tracados (plano aprovado)
MAIN = [(-1303, -184), (-1297, -150), (-1308, -112), (-1301, -80), (-1300, -51), (-1293, -15), (-1297, 25), (-1293, 56)]
PATHS = {  # praca -> porta
    "Loja": [(-1278, -195), (-1258, -172), (-1236, -170), (-1214, -150), (-1196, -118), (-1170, -108), (-1143, -98)],
    "Museu": [(-1330, -196), (-1352, -175), (-1378, -178), (-1402, -160), (-1416, -128), (-1440, -112), (-1463, -94)],
    "Mina": [(-1336, -222), (-1362, -246), (-1392, -240), (-1418, -226), (-1446, -240), (-1468, -262), (-1490, -258)],
    "Biblioteca": [(-1320, -245), (-1316, -268), (-1336, -288), (-1362, -300), (-1372, -320), (-1388, -335)],
    "Cafe": [(-1277, -237), (-1262, -262), (-1240, -266), (-1222, -288), (-1203, -293), (-1191, -289)],
}
TRAILS = {  # so 3 trilhas de terra (v2: menos linhas em volta da praca)
    "MuseuMina": [(-1500, -170), (-1508, -190), (-1501, -212), (-1495, -228)],
    "CafeLoja": [(-1158, -236), (-1162, -200), (-1150, -166), (-1132, -133)],
    "BibliotecaCafe": [(-1336, -300), (-1316, -322), (-1298, -336), (-1268, -332), (-1240, -312), (-1222, -290)],
}
STREAM = [(-1298, -428), (-1297, -410), (-1300, -393), (-1295, -376), (-1287, -362), (-1293, -349), (-1302, -340),
          (-1298, -326), (-1289, -314), (-1281, -304)]
POND = ((-1270.0, -298.0), 13.5)
CROSSING = (-1299.0, -337.0)  # ponte de pedra da trilha Biblioteca <-> Cafe sobre o riacho
PLAZA_R = 44.0  # raio do disco de pedra da praca (terreno plano em 9.5 ate r 46)
DOORS = {"Loja": (-1143, -98), "Museu": (-1463, -94), "Mina": (-1490, -258), "Biblioteca": (-1388, -335),
         "Cafe": (-1191, -289)}

# pegadas (Blender), ja com a escala que so existe no Studio (Museu/Biblioteca x1.3 em torno da porta)
RECTS = {
    "Museu": (-1592, -1438, -172, 6), "Biblioteca": (-1490, -1306, -492, -322), "Cafe": (-1206, -1037, -404, -235),
    "Loja": (-1150, -1083, -133, -54), "Mina": (-1580, -1472, -306, -204), "Poco": (-1332, -1266, -512, -441),
    "Pier": (-1205, -1177, 40, 146), "CachoeiraRochas": (-1338, -1260, -490, -452),
}
EXISTING_TREES = [(-1548, -166), (-1477, -175), (-1225, -110), (-1199, -45), (-1225, -420), (-1140, -436),
                  (-1466, -362), (-1490, -365), (-1422, -85)]

# ============================================================================ paleta extra (M_LM_*)
ORG = {
    "dirt_a": ("8B6B49", 0.96), "dirt_b": ("9D7C56", 0.96), "dirt_c": ("74573B", 0.96), "dirt_d": ("A98C64", 0.95),
    "mud": ("5F4A33", 0.9), "moss": ("6F8F4B", 0.92), "bank_st": ("8E8C86", 0.9), "bank_st_d": ("6E6C68", 0.9),
    "reed": ("5E8F3A", 0.85), "reed_t": ("7E5A34", 0.85),
    "ring_l": ("DCCBA2", 0.8), "ring_d": ("7C7062", 0.86), "plank": ("9B6C3F", 0.9), "plank_d": ("7A532F", 0.9),
    "fl_r": ("E8525C", 0.8), "fl_y": ("FAD448", 0.8), "fl_w": ("F6F4EE", 0.8), "fl_p": ("AC70DE", 0.8),
    "fl_pk": ("F58CBE", 0.8), "fl_o": ("F59A3C", 0.8), "fl_b": ("6FA8F0", 0.8), "stem": ("468C32", 0.85),
    "tuft_a": ("5E9A34", 0.85), "tuft_b": ("6FAE3E", 0.85), "tuft_c": ("4A7A2A", 0.85),
    "mush_r": ("D8403A", 0.7), "mush_w": ("F2EADB", 0.8), "pebble": ("A9A59E", 0.9), "pebble_d": ("7F7B74", 0.9),
    # disco da praca (v2): pedra creme, cinza-areia e rejunte/friso escuro
    "plz_l": ("D9CDB2", 0.85), "plz_m": ("BDB3A0", 0.86), "plz_s": ("A79F90", 0.88), "plz_d": ("7C7366", 0.9),
}
WATER = ("M_MapV2_WaterShallow", "M_MapV2_WaterFoam")  # mesmos materiais da agua do mapa
MATS = list(gp.KEYS) + list(ORG) + ["water", "foam"]


def materials():
    gp.materials(kit)
    ng = bpy.data.node_groups.get("NG_StudBump1x1")
    out = [bpy.data.materials["M_LM_" + k] for k in gp.KEYS]
    for k, (hx, r) in ORG.items():
        studs = k.startswith(("dirt", "ring", "bank", "plank", "plz"))
        out.append(kit.get_or_create_material("M_LM_" + k, hx, roughness=r, stud_ng=ng if studs else None))
    out += [bpy.data.materials[WATER[0]], bpy.data.materials[WATER[1]]]
    return out


def mi(key):
    return MATS.index(key)


# ============================================================================ chao
GROUND = set()
SOFT = ("Terrain", "_Berm", "_Foundation")  # onde trilha/terra/flor podem ficar


def _ground_set():
    GROUND.clear()
    for o in bpy.data.objects:
        n = o.name
        if o.type != "MESH" or not o.visible_get():
            continue
        if n.startswith("SM_MapV2_Terrain") or n.endswith(("_Berm", "_Foundation")) or n in (
                "SM_MapV2_LM_CafeV2_Gramado", "SM_MapV2_LM_CafeV2_Calcada", "SM_MapV2_LM_Loja2_Calcada",
                "SM_MapV2_LM_Museum_Calcada", "SM_MapV2_Mine_Apron", "SM_MapV2_FountainPlaza",
                "SM_MapV2_Waterfall2_Pool"):
            GROUND.add(n)


_DG = [None]
_GC = {}


def hit(x, y):
    """(z, nome do objeto, material) do chao em (x, y), atravessando predios, arvores e props."""
    k = (round(x, 2), round(y, 2))
    if k in _GC:
        return _GC[k]
    z, res = 400.0, (None, "", "")
    for _ in range(48):
        ok, loc, _n, idx, ob, _m = bpy.context.scene.ray_cast(_DG[0], mathutils.Vector((x, y, z)),
                                                               mathutils.Vector((0, 0, -1)))
        if not ok:
            break
        if ob.name in GROUND:
            mat = ""
            if ob.data.polygons and idx < len(ob.data.polygons):
                m = ob.material_slots[ob.data.polygons[idx].material_index].material if ob.material_slots else None
                mat = m.name if m else ""
            res = (loc.z, ob.name, mat)
            break
        z = loc.z - 0.01
    _GC[k] = res
    return res


def gz(x, y):
    return hit(x, y)[0]


def soft(x, y):
    z, n, m = hit(x, y)
    return z is not None and z > 5.0 and any(s in n for s in SOFT) and "Sand" not in m and "Water" not in m


def sandy(x, y):
    z, n, m = hit(x, y)
    return z is not None and "Sand" in m


# ============================================================================ curvas
def cr(pts, n=12):
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
    out.append(tuple(pts[-1]))
    return out


def near(px, py, pts):
    return gp._nearest(px, py, pts)  # (distancia, s ao longo)


# ============================================================================ caixas
def box(bm, x0, x1, y0, y1, z0, z1, idx):
    gp._box(bm, x0, x1, y0, y1, z0, z1, idx)


_JR = random.Random(77)


def jbox(bm, x0, x1, y0, y1, z0, z1, idx):
    """Caixa solta (flor, tufo, pedra, espuma): cada face com deslocamento proprio de 2-25 mm, nunca coplanar."""
    j = _JR.uniform
    gp._box(bm, x0 - j(0.002, 0.025), x1 + j(0.002, 0.025), y0 - j(0.002, 0.025), y1 + j(0.002, 0.025),
            z0 - j(0.002, 0.06), z1 + j(0.002, 0.025), idx)


TC, TO = 1.1, 0.29  # grade fina (1 stud) deslocada: nunca coincide com as arestas do terreno (2.2) nem do cascalho (2.0)


def tcell(x, y):
    return math.floor((x - TO) / TC), math.floor((y - TO) / TC)


def tcen(i, j):
    return TO + (i + 0.5) * TC, TO + (j + 0.5) * TC


def tv(i, j):
    return (i % 3) * 3 + j % 3


# ============================================================================ caminhos largos (grade do cascalho)
def wide_cells(pts, hw0, hw1, seed, owned):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = hw1 + 6
    out = {}
    for i in range(math.floor((min(xs) - pad) / gp.CELL), math.ceil((max(xs) + pad) / gp.CELL)):
        for j in range(math.floor((min(ys) - pad) / gp.CELL), math.ceil((max(ys) + pad) / gp.CELL)):
            if (i, j) in owned:
                continue
            cx, cy = gp.centre(i, j)
            d, s = near(cx, cy, pts)
            w = hw0 + (hw1 - hw0) * gp._noise(s / 16.0, 0.5, seed)
            edge = d + (gp._h(i, j, seed + 1) - 0.5) * 1.3
            if edge < w:
                if edge > w - 1.2 and gp._h(i, j, seed + 2) < 0.05:
                    continue  # grama invade (pouco: o caminho tem que ler continuo)
                out[(i, j)] = max(0.0, edge / w)
            elif w + 0.8 < d < w + 3.0 and gp._h(i, j, seed + 3) < 0.03:
                out[(i, j)] = 1.0  # pedra/cascalho solto na grama
    return out


DIRT = ("dirt_a", "dirt_b", "dirt_c", "dirt_d")


def _cell_style(i, j, dn, seed, kind):
    r = gp._h(i, j, seed + 33)
    # v2: pedra continua ate perto da borda; cascalho e terra so na franja
    if dn < 0.74 or (dn < 0.86 and r < 0.5):
        return "paver"
    if dn < (0.95 if kind == "main" else 0.97):
        return "gravel"
    return "dirt"


def build_wide(col, name, cells, all_cells, seed, kind, tuft=0.2):
    """Copia do gravel_paths.build com 3 materiais por faixa (pedra no meio, cascalho, terra na borda)."""
    rng = random.Random(seed)
    z = {}
    for c, dn in cells.items():
        g = gz(*gp.centre(*c))
        if g is not None and g > 4.0 and not sandy(*gp.centre(*c)):
            z[c] = g
    if kind == "main":  # grama entre algumas pedras do meio
        for c in list(z):
            if 0.45 < cells[c] < 0.75 and gp._h(c[0], c[1], seed + 40) < 0.03:
                del z[c]
    comps = gp._components(set(z))
    if not comps:
        return None
    keep = set().union(*comps[:1])
    for comp in comps[1:]:
        if len(comp) >= 2 or True:
            keep |= comp  # cada bloco solto toca o chao (QA roda junto com o terreno)
    bm = bmesh.new()
    used = set()
    for (i, j) in keep:
        cx, cy = gp.centre(i, j)
        hb = gp.CELL / 2 + 0.02 + 0.004 * ((i % 3) * 3 + j % 3)
        for k_, v_ in ((0, cx - hb), (1, cx + hb), (2, cy - hb), (3, cy + hb)):
            used.add((k_, round(v_ / 0.003)))
    for (i, j) in keep:
        cx, cy = gp.centre(i, j)
        v = (i % 3) * 3 + j % 3
        st = _cell_style(i, j, cells[(i, j)], seed, kind)
        hb = gp.CELL / 2 + 0.02 + 0.004 * v
        if st == "paver":
            pid = gp._paver(i, j, seed)
            lift = (0.0, 0.03, 0.06)[int(gp._h(pid[1] * 3 + pid[3], pid[2] * 3 + pid[0], seed + 17) * 2.999)]
            top = z[(i, j)] + 0.16 + lift + 0.006 * v
            base = top - lift - 0.17
            box(bm, cx - hb, cx + hb, cy - hb, cy + hb, top - 2.6 - 0.012 * v, base, mi("mortar"))
            g = 0.08 + 0.003 * v
            ins = [g if gp._paver(i + di, j + dj, seed) != pid or (i + di, j + dj) not in keep else -0.023 - 0.004 * v
                   for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1))]
            box(bm, cx - gp.CELL / 2 + ins[0], cx + gp.CELL / 2 - ins[1], cy - gp.CELL / 2 + ins[2],
                cy + gp.CELL / 2 - ins[3], base - 0.05, top, gp.KEYS.index(gp.KEYS[gp._paver_color(pid, seed)]))
        else:
            top = z[(i, j)] + (0.12 if st == "gravel" else 0.07) + 0.006 * v
            col_i = gp._color(i, j, seed) if st == "gravel" else mi(DIRT[int(gp._noise(i / 3.1, j / 3.1, seed + 5) * 3.99)])
            box(bm, cx - hb, cx + hb, cy - hb, cy + hb, top - 2.6 - 0.012 * v, top, col_i)
        if st != "dirt" and gp._h(i, j, seed + 5) < 0.07:  # pedrinha
            ox, oy = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)
            sx, sy = rng.uniform(0.28, 0.45), rng.uniform(0.2, 0.32)
            box(bm, cx + ox - sx, cx + ox + sx, cy + oy - sy, cy + oy + sy, top - 0.05, top + rng.uniform(0.2, 0.3),
                mi("pebble"))
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # tufos na borda com a grama
            if (i + di, j + dj) in all_cells or gp._h(i * 3 + di, j * 3 + dj, seed + 6) > tuft:
                continue
            ex, ey = cx + di * gp.CELL / 2, cy + dj * gp.CELL / 2
            for _b in range(rng.randint(3, 6)):
                u = rng.uniform(-0.85, 0.85)
                bx, by = (ex, ey + u) if di else (ex + u, ey)
                t = rng.uniform(0.08, 0.13)
                off = rng.uniform(-0.1, t - 0.01)
                bx += di * off
                by += dj * off
                hgt = rng.uniform(0.9, 2.3)
                x0, x1 = gp._uniq(used, 0, bx - t, -1), gp._uniq(used, 1, bx + t, 1)
                y0, y1 = gp._uniq(used, 2, by - t, -1), gp._uniq(used, 3, by + t, 1)
                z0 = gp._uniq(used, 4, z[(i, j)] - 0.4 - rng.uniform(0.0, 0.4), -1)
                box(bm, x0, x1, y0, y1, z0, gp._uniq(used, 5, z[(i, j)] + hgt, 1),
                    mi("grass_a" if rng.random() < 0.55 else "grass_b"))
    return kit.finalize_bmesh_object(col, name, bm, materials()), set(keep)


def planks(bm, rng):
    """Tabuas soltas na areia no fim do caminho principal."""
    y = 60.0
    while y < 101:
        x = -1293.0 + rng.uniform(-0.5, 0.5)  # v2: passarela continua (tabua a tabua), so um pouco torta
        g = gz(x, y)
        if g is None or g < 2.5:
            break
        L, w = rng.uniform(4.8, 5.8), rng.uniform(1.0, 1.25)
        jbox(bm, x - L / 2, x + L / 2, y - w / 2, y + w / 2, g - 0.35, g + 0.24 + rng.uniform(0, 0.06),
            mi("plank" if rng.random() < 0.6 else "plank_d"))
        y += w + rng.uniform(0.25, 0.55)


# ============================================================================ grade fina: trilhas, riacho, terra, anel
OCC = {}  # (i,j) grade fina -> dono (evita caixas duplicadas)


def fine_box(bm, i, j, z0, z1, idx, grow=0.0):
    cx, cy = tcen(i, j)
    hb = TC / 2 + 0.012 + 0.003 * tv(i, j) + grow
    box(bm, cx - hb, cx + hb, cy - hb, cy + hb, z0, z1, idx)


def build_trail(col, name, pts, seed, wide_cells_all):
    c = cr(pts, 10)
    xs, ys = [p[0] for p in c], [p[1] for p in c]
    bm = bmesh.new()
    n = 0
    for i in range(tcell(min(xs) - 4, 0)[0], tcell(max(xs) + 4, 0)[0] + 1):
        for j in range(tcell(0, min(ys) - 4)[1], tcell(0, max(ys) + 4)[1] + 1):
            if (i, j) in OCC:
                continue
            x, y = tcen(i, j)
            d, s = near(x, y, c)
            w = 1.05 + 0.6 * gp._noise(s / 9.0, 0.3, seed)
            e = d + (gp._h(i, j, seed + 1) - 0.5) * 1.1
            inside = e < w and not (e > w - 0.9 and gp._h(i, j, seed + 2) < 0.22)
            stray = (w + 0.4 < d < w + 1.8 and gp._h(i, j, seed + 3) < 0.06)
            if not (inside or stray):
                continue
            if (math.floor(x / gp.CELL), math.floor(y / gp.CELL)) in wide_cells_all or not soft(x, y):
                continue
            g = gz(x, y)
            v = tv(i, j)
            k = DIRT[int(gp._noise(i / 2.7, j / 2.7, seed + 9) * 3.99)]
            fine_box(bm, i, j, g - 1.0 - 0.01 * v, g + 0.06 + 0.004 * v, mi(k))
            OCC[(i, j)] = name
            n += 1
    if n == 0:
        bm.free()
        return None
    return kit.finalize_bmesh_object(col, name, bm, materials())


def build_stream(col, name, seed, wide_cells_all):
    rng = random.Random(seed)
    c = cr(STREAM, 10)
    (pcx, pcy), pr = POND
    xs = [p[0] for p in c] + [pcx - pr - 4, pcx + pr + 4]
    ys = [p[1] for p in c] + [pcy - pr - 4, pcy + pr + 4]
    water = {}
    for i in range(tcell(min(xs) - 5, 0)[0], tcell(max(xs) + 5, 0)[0] + 1):
        for j in range(tcell(0, min(ys) - 5)[1], tcell(0, max(ys) + 5)[1] + 1):
            x, y = tcen(i, j)
            d, s = near(x, y, c)
            w = 3.0 + 1.3 * gp._noise(s / 11.0, 0.7, seed)  # v2: ~6-8 studs de largura
            a = math.atan2(y - pcy, x - pcx)
            rp = pr * (0.85 + 0.3 * gp._noise(a * 1.7 + 5, 0.2, seed)) * (1.0 if abs(math.sin(a)) < 0.6 else 0.8)
            e = d + (gp._h(i, j, seed + 1) - 0.5) * 0.9
            if e < w or math.hypot(x - pcx, y - pcy) < rp:
                g = gz(x, y)
                if g is None:
                    continue
                water[(i, j)] = round(g / 2.2) * 2.2 + (g - round(g / 2.2) * 2.2)  # nivel do terraco
    bm = bmesh.new()  # agua + espuma
    bmb = bmesh.new()  # margens, pedras, juncos, nascente
    lv = dict(water)
    rows = {}
    for (i, j), g in water.items():
        rows.setdefault((j, round(g, 2)), []).append(i)
        OCC[(i, j)] = name
    for (j, gl), is_ in rows.items():  # faixas continuas por linha (mesmo nivel): bem menos tris
        is_.sort()
        a = is_[0]
        for k, i in enumerate(is_ + [None]):
            if i is not None and (k == 0 or i == is_[k - 1] + 1):
                continue
            b = is_[k - 1]
            q = j % 3
            g0 = 0.012 + 0.003 * q
            box(bm, TO + a * TC - g0, TO + (b + 1) * TC + g0, TO + j * TC - g0, TO + (j + 1) * TC + g0,
                gl - 2.4 - 0.01 * q, gl + 0.24 + 0.004 * q, mi("water"))
            a = i
    # espuma ao pe de cada degrau (cascata)
    for (i, j), g in lv.items():
        up = max((lv.get((i + a, j + b), -99) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))), default=-99)
        if up - g > 1.0:
            x, y = tcen(i, j)
            for _ in range(2):
                ox, oy = rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35)
                s = rng.uniform(0.25, 0.45)
                jbox(bm, x + ox - s, x + ox + s, y + oy - s, y + oy + s, g + 0.1, g + 0.42 + rng.uniform(0, 0.15),
                    mi("foam"))
    # margens: lama/pedra/musgo, pedras maiores e juncos
    bank = set()
    for (i, j) in water:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                q = (i + a, j + b)
                if q not in water:
                    bank.add(q)
    for (i, j) in sorted(bank):
        if (i, j) in OCC:
            continue
        x, y = tcen(i, j)
        if (math.floor(x / gp.CELL), math.floor(y / gp.CELL)) in wide_cells_all:
            continue
        g = gz(x, y)
        if g is None or g < 5:
            continue
        v = tv(i, j)
        r = gp._h(i, j, seed + 7)
        k = "mud" if r < 0.35 else ("moss" if r < 0.6 else ("bank_st" if r < 0.85 else "bank_st_d"))
        fine_box(bmb, i, j, g - 1.0 - 0.01 * v, g + 0.3 + 0.004 * v, mi(k))
        OCC[(i, j)] = name
        top = g + 0.3
        if gp._h(i, j, seed + 8) < 0.12:  # pedra maior com musgo
            s1, s2 = rng.uniform(0.6, 1.0), rng.uniform(0.5, 0.9)
            h = rng.uniform(0.5, 1.1)
            jbox(bmb, x - s1, x + s1, y - s2, y + s2, top - 0.2, top + h, mi("bank_st" if rng.random() < 0.6 else "bank_st_d"))
            jbox(bmb, x - s1 * 0.6, x + s1 * 0.5, y - s2 * 0.5, y + s2 * 0.7, top + h - 0.05, top + h + 0.2, mi("moss"))
        elif gp._h(i, j, seed + 9) < 0.22:  # touceira de juncos
            for _ in range(rng.randint(2, 4)):
                ox, oy = rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4)
                t = rng.uniform(0.09, 0.13)
                h = rng.uniform(1.4, 3.2)
                jbox(bmb, x + ox - t, x + ox + t, y + oy - t, y + oy + t, top - 0.3, top + h, mi("reed"))
                if rng.random() < 0.45:
                    jbox(bmb, x + ox - t - 0.08, x + ox + t + 0.08, y + oy - t - 0.08, y + oy + t + 0.08,
                        top + h - 0.6, top + h - 0.05, mi("reed_t"))
    # nascente: monte de pedras com musgo na cabeceira (encosta no poco da cachoeira)
    hx, hy = STREAM[0]
    g = gz(hx, hy)
    for k, (ox, oy, s1, s2, h) in enumerate(((-2.4, -1.2, 1.6, 1.3, 1.6), (2.2, -0.8, 1.4, 1.5, 1.2),
                                              (0.1, -2.4, 1.8, 1.0, 2.1), (-1.0, 1.4, 0.9, 0.8, 0.8))):
        jbox(bmb, hx + ox - s1, hx + ox + s1, hy + oy - s2, hy + oy + s2, g - 0.5, g + h + 0.013 * k, mi("bank_st"))
        jbox(bmb, hx + ox - s1 * 0.7, hx + ox + s1 * 0.6, hy + oy - s2 * 0.6, hy + oy + s2 * 0.5,
            g + h - 0.1 + 0.013 * k, g + h + 0.25 + 0.013 * k, mi("moss"))
    # (v2) a travessia da trilha Biblioteca <-> Cafe virou ponte de pedra (prototipo "bridge", no plano de clones)
    kit.finalize_bmesh_object(col, name + "_Margem", bmb, materials())
    return kit.finalize_bmesh_object(col, name + "_Agua", bm, materials()), water


def build_dirt(col, name, spots, seed):
    """Terra gasta: manchas irregulares na porta de cada predio (ao lado do fim do caminho)."""
    bm = bmesh.new()
    n = 0
    for k, (x0, y0, r) in enumerate(spots):
        for i in range(tcell(x0 - r - 2, 0)[0], tcell(x0 + r + 2, 0)[0] + 1):
            for j in range(tcell(0, y0 - r - 2)[1], tcell(0, y0 + r + 2)[1] + 1):
                if (i, j) in OCC:
                    continue
                x, y = tcen(i, j)
                a = math.atan2(y - y0, x - x0)
                rr = r * (0.7 + 0.5 * gp._noise(a * 1.9 + k * 3, 0.4, seed)) + (gp._h(i, j, seed + k) - 0.5) * 1.2
                if math.hypot(x - x0, y - y0) > rr or not soft(x, y):
                    continue
                if (math.floor(x / gp.CELL), math.floor(y / gp.CELL)) in WIDE_ALL:
                    continue
                g = gz(x, y)
                v = tv(i, j)
                fine_box(bm, i, j, g - 0.8 - 0.01 * v, g + 0.05 + 0.003 * v,
                         mi(DIRT[int(gp._noise(i / 2.3, j / 2.3, seed + 4) * 3.99)]))
                OCC[(i, j)] = name
                n += 1
    if not n:
        bm.free()
        return None
    return kit.finalize_bmesh_object(col, name, bm, materials())


def build_ring(col, name):
    """Anel decorativo no piso da praca (r 24-27.3): faixa clara entre dois frisos escuros."""
    plaza = bpy.data.objects["SM_MapV2_FountainPlaza"]
    bvh_bm = bmesh.new()
    bvh_bm.from_mesh(plaza.data)
    bvh_bm.transform(plaza.matrix_world)
    bvh = mathutils.bvhtree.BVHTree.FromBMesh(bvh_bm)
    bm = bmesh.new()
    n = 0
    for i in range(tcell(F[0] - 30, 0)[0], tcell(F[0] + 30, 0)[0] + 1):
        for j in range(tcell(0, F[1] - 30)[1], tcell(0, F[1] + 30)[1] + 1):
            x, y = tcen(i, j)
            r = math.hypot(x - F[0], y - F[1])
            if not 24.0 <= r <= 27.3:
                continue
            tops = []
            for ox in (-0.6, 0.0, 0.6):
                for oy in (-0.6, 0.0, 0.6):
                    h = bvh.ray_cast(mathutils.Vector((x + ox, y + oy, 60)), mathutils.Vector((0, 0, -1)))
                    if h[0] is not None:
                        tops.append(h[0].z)
            if len(tops) < 5:
                continue
            v = tv(i, j)
            a = math.degrees(math.atan2(y - F[1], x - F[0])) % 360
            k = "ring_d" if (r < 24.9 or r > 26.4 or (a % 22.5) < 2.4) else "ring_l"
            fine_box(bm, i, j, min(tops) - 0.5, max(tops) + 0.09 + 0.004 * v, mi(k))
            n += 1
    bvh_bm.free()
    return kit.finalize_bmesh_object(col, name, bm, materials()) if n else None


def plaza_cells(owned):
    """Celulas (grade do cascalho, 2.0) do disco de pedra da praca: tudo ate PLAZA_R que nao seja a FountainPlaza."""
    out = set()
    n = int(PLAZA_R / gp.CELL) + 2
    i0, j0 = math.floor(F[0] / gp.CELL), math.floor(F[1] / gp.CELL)
    for i in range(i0 - n, i0 + n + 1):
        for j in range(j0 - n, j0 + n + 1):
            cx, cy = gp.centre(i, j)
            if (i, j) not in owned and math.hypot(cx - F[0], cy - F[1]) <= PLAZA_R:
                out.add((i, j))
    return out


def build_plaza(col, cells):
    """Disco de pedra (v2, como na referencia): aneis concentricos claro/medio, friso escuro em r 33.5-35.5,
    12 raios a cada 30 graus, meio-fio escuro na borda. Cada celula = rejunte + pedra recuada (junta visivel).
    Duas malhas (metade norte/sul) para ficar < 20k tris cada."""
    halves = {"N": bmesh.new(), "S": bmesh.new()}
    for (i, j) in cells:
        cx, cy = gp.centre(i, j)
        g = gz(cx, cy)
        if g is None:
            continue
        r = math.hypot(cx - F[0], cy - F[1])
        a = math.degrees(math.atan2(cy - F[1], cx - F[0])) % 360
        spoke = min(a % 30, 30 - a % 30) * math.pi / 180 * r < 1.0
        v = (i % 3) * 3 + j % 3
        if r > PLAZA_R - 2.2:
            k, lift = "plz_d", 0.12  # meio-fio
        elif 33.5 < r < 35.5:
            k, lift = "plz_d", 0.0
        elif spoke:
            k, lift = "plz_s", 0.0
        else:
            k = ("plz_l", "plz_m")[int((r - 35.5) // 3.0) % 2 if r > 35.5 else 0]
            if gp._h(i, j, 901) < 0.06:
                k = "plz_s"
            lift = 0.0
        top = g + 0.2 + lift + 0.006 * v
        base = top - 0.12
        hb = gp.CELL / 2 + 0.02 + 0.004 * v
        bm = halves["N" if cy > F[1] else "S"]
        box(bm, cx - hb, cx + hb, cy - hb, cy + hb, top - 2.6 - 0.012 * v, base, mi("mortar"))
        ins = 0.07 + 0.003 * v
        box(bm, cx - gp.CELL / 2 + ins, cx + gp.CELL / 2 - ins, cy - gp.CELL / 2 + ins, cy + gp.CELL / 2 - ins,
            base - 0.05, top, mi(k))
    out = []
    for h, bm in halves.items():
        out.append(kit.finalize_bmesh_object(col, f"SM_Org_Praca_{h}", bm, materials()))
    return out


CAFE_FOOT = []


def build_cafe_fringe(col, name, seed):
    """Borda do patio do Cafe V2: cascalho, terra e tufos avancando de forma irregular sobre a grama do plinto
    (fora das ilhas cercadas) e saia de terra/pedras na base do plinto. Sem sebe."""
    rng = random.Random(seed)
    bm = bmesh.new()
    n = 0
    x0, x1, y0, y1 = RECTS["Cafe"]
    for i in range(tcell(x0 - 6, 0)[0], tcell(x1 + 6, 0)[0] + 1):
        for j in range(tcell(0, y0 - 6)[1], tcell(0, y1 + 6)[1] + 1):
            if (i, j) in OCC:
                continue
            x, y = tcen(i, j)
            if math.hypot(x - DOORS["Cafe"][0], y - DOORS["Cafe"][1]) < 9:
                continue  # escada da frente fica livre
            z, nm, _m = hit(x, y)
            if z is None:
                continue
            nb = [hit(*tcen(i + a, j + b))[1] for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2), (3, 3), (-3, -3),
                                                            (3, -3), (-3, 3))]
            on_lawn = nm == "SM_MapV2_LM_CafeV2_Gramado"
            by_floor = any(q == "SM_MapV2_LM_CafeV2_Calcada" for q in nb)
            at_foot = (("Terrain" in nm or nm.endswith("_Berm")) and any(q in ("SM_MapV2_Cafe_Foundation",
                                                                              "SM_MapV2_LM_CafeV2_Gramado") for q in nb))
            r = gp._h(i, j, seed + 3)
            nz = gp._noise(i / 3.6, j / 3.6, seed + 2)
            if on_lawn and by_floor and r < 0.8 and nz > 0.45:
                k = gp.KEYS[gp._color(i, j, seed)] if r < 0.42 else DIRT[int(r * 7) % 4]
                v = tv(i, j)
                fine_box(bm, i, j, z - 0.8 - 0.01 * v, z + 0.07 + 0.004 * v, mi(k))
            elif at_foot and r < 0.8 and nz > 0.52:
                CAFE_FOOT.append((x, y))
                v = tv(i, j)
                k = DIRT[int(gp._noise(i / 2.0, j / 2.0, seed) * 3.99)] if r < 0.32 else "bank_st"
                fine_box(bm, i, j, z - 0.8 - 0.01 * v, z + (0.07 if k != "bank_st" else rng.uniform(0.4, 0.9)) + 0.004 * v,
                         mi(k))
            else:
                continue
            OCC[(i, j)] = name
            n += 1
            if rng.random() < 0.18:  # tufo
                for _ in range(rng.randint(2, 4)):
                    ox, oy = rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45)
                    t = rng.uniform(0.09, 0.14)
                    jbox(bm, x + ox - t, x + ox + t, y + oy - t, y + oy + t, z - 0.3, z + rng.uniform(0.9, 2.0),
                        mi("tuft_a" if rng.random() < 0.5 else "tuft_b"))
    return kit.finalize_bmesh_object(col, name, bm, materials()) if n else None


# ============================================================================ espalhamento livre
PLACED = []  # (x, y, raio) de tudo que ja ocupa o chao (props, arvores, manchas)
WIDE_ALL = set()
CURVES = {}


def _rect_d(x, y, r):
    x0, x1, y0, y1 = r
    dx = max(x0 - x, 0, x - x1)
    dy = max(y0 - y, 0, y - y1)
    return math.hypot(dx, dy)


def free(x, y, r, plaza=True, paths=True, beach=False):
    if beach:
        if not sandy(x, y):
            return False
    elif not soft(x, y):
        return False
    t = _top(x, y)
    if t is not None and t - gz(x, y) > 1.0:
        return False  # tem montanha/penhasco por cima
    for nm, rc in RECTS.items():
        if _rect_d(x, y, rc) < r + 1.5:
            return False
    if plaza and math.hypot(x - F[0], y - F[1]) < PLAZA_R + 3 + r:
        return False
    if math.hypot(x - SPAWN[0], y - SPAWN[1]) < 18 + r:
        return False
    for dx, dy in DOORS.values():
        if math.hypot(x - dx, y - dy) < 9 + r:
            return False
    if paths:
        for nm, (c, hw) in CURVES.items():
            if near(x, y, c)[0] < hw + r + 1.0:
                return False
    for tx, ty in EXISTING_TREES:
        if math.hypot(x - tx, y - ty) < 7 + r:
            return False
    for px_, py_, pr in PLACED:
        if math.hypot(x - px_, y - py_) < (pr + r) * 0.85:
            return False
    return True


def find_free(x, y, r, tries=40, spread=10.0, seed=0, **kw):
    rng = random.Random(seed + int(x * 7 + y * 13))
    if free(x, y, r, **kw):
        return (x, y)
    for k in range(tries):
        a = rng.uniform(0, 6.283)
        q = spread * (0.3 + 0.7 * k / tries)
        nx, ny = x + math.cos(a) * q, y + math.sin(a) * q
        if free(nx, ny, r, **kw):
            return (nx, ny)
    return None


HG = {}
HS = 4.0


def _top(x, y):
    """Altura do relevo (terreno + montanhas/penhascos), atravessando arvores e predios."""
    z = 400.0
    for _ in range(48):
        ok, loc, _n, _i, ob, _m = bpy.context.scene.ray_cast(_DG[0], mathutils.Vector((x, y, z)),
                                                             mathutils.Vector((0, 0, -1)))
        if not ok:
            return None
        if ob.name.startswith(("SM_MapV2_Terrain", "SM_MapV2_Mtn_", "SM_MapV2_Details", "SM_MapV2_Mine_Cliff")):
            return loc.z
        z = loc.z - 0.01
    return None


def _hg(i, j):
    k = (i, j)
    if k not in HG:
        HG[k] = _top(i * HS, j * HS)
    return HG[k]


def near_cliff(x, y):
    """Pe de penhasco: algum ponto a ate ~9 studs fica 7+ acima (grade de alturas de 4 em 4, em cache)."""
    i, j = round(x / HS), round(y / HS)
    g = _hg(i, j)
    if g is None:
        return False
    for a in range(-2, 3):
        for b in range(-2, 3):
            h = _hg(i + a, j + b)
            if h is not None and h - g > 7.0:
                return True
    return False


# ---- micro-props agrupados por zona (uma malha por zona)
def flower(bm, rng, x, y, g, colr, big=False):
    h = rng.uniform(0.6, 1.2) if big else rng.uniform(0.7, 1.6)
    t = 0.1
    jbox(bm, x - t, x + t, y - t, y + t, g - 0.35, g + h, mi("stem"))
    s = rng.uniform(0.6, 0.85) if big else rng.uniform(0.3, 0.42)
    jbox(bm, x - s, x + s, y - s * 0.55, y + s * 0.55, g + h - 0.02, g + h + 0.32, mi(colr))
    jbox(bm, x - s * 0.55, x + s * 0.55, y - s, y + s, g + h - 0.06, g + h + 0.28, mi(colr))
    if rng.random() < 0.4:
        jbox(bm, x - 0.32, x + 0.06, y - 0.08, y + 0.12, g - 0.2, g + 0.32, mi("stem"))


def _gl(x, y, g):
    """Chao exatamente sob cada folha/pedrinha (o tufo pode cair por cima de um degrau de 2.2)."""
    q = gz(x, y)
    return g if q is None else q


def tuft(bm, rng, x, y, g, tall=False):
    for _ in range(rng.randint(3, 6)):
        ox, oy = rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55)
        t = rng.uniform(0.09, 0.15)
        h = rng.uniform(1.6, 3.4) if tall else rng.uniform(0.8, 1.8)
        g = _gl(x + ox, y + oy, g)
        jbox(bm, x + ox - t, x + ox + t, y + oy - t, y + oy + t, g - 0.35, g + h,
            mi(rng.choice(("tuft_a", "tuft_b", "tuft_c"))))


def mushroom(bm, rng, x, y, g):
    for _ in range(rng.randint(1, 3)):
        ox, oy = rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7)
        h = rng.uniform(0.4, 0.8)
        g = _gl(x + ox, y + oy, g)
        jbox(bm, x + ox - 0.13, x + ox + 0.13, y + oy - 0.13, y + oy + 0.13, g - 0.3, g + h, mi("mush_w"))
        s = rng.uniform(0.3, 0.5)
        jbox(bm, x + ox - s, x + ox + s, y + oy - s, y + oy + s, g + h - 0.04, g + h + 0.28, mi("mush_r"))
        jbox(bm, x + ox - 0.08, x + ox + 0.06, y + oy - s * 0.4, y + oy - s * 0.4 + 0.14, g + h + 0.22, g + h + 0.33,
            mi("mush_w"))


def pebbles(bm, rng, x, y, g):
    for _ in range(rng.randint(2, 4)):
        ox, oy = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
        s1, s2 = rng.uniform(0.25, 0.6), rng.uniform(0.2, 0.5)
        g = _gl(x + ox, y + oy, g)
        jbox(bm, x + ox - s1, x + ox + s1, y + oy - s2, y + oy + s2, g - 0.25, g + rng.uniform(0.15, 0.45),
            mi("pebble" if rng.random() < 0.6 else "pebble_d"))


FLOWER_PATCHES = [  # v2: canteiros silvestres grandes de 3 cores (como a referencia), perto da praca e dos caminhos
    ((-1250, -160), ("fl_r", "fl_y", "fl_w")), ((-1360, -165), ("fl_p", "fl_pk", "fl_w")),
    ((-1350, -262), ("fl_y", "fl_o", "fl_r")), ((-1262, -128), ("fl_b", "fl_p", "fl_w")),
    ((-1338, -118), ("fl_pk", "fl_r", "fl_y")), ((-1268, -62), ("fl_y", "fl_w", "fl_p")),
    ((-1338, -40), ("fl_r", "fl_o", "fl_y")), ((-1258, 12), ("fl_p", "fl_b", "fl_w")),
    ((-1350, 24), ("fl_pk", "fl_y", "fl_w")), ((-1425, -168), ("fl_r", "fl_y", "fl_w")),
    ((-1398, -92), ("fl_p", "fl_pk", "fl_w")), ((-1180, -150), ("fl_r", "fl_pk", "fl_y")),
    ((-1160, -58), ("fl_y", "fl_o", "fl_w")), ((-1440, -282), ("fl_b", "fl_p", "fl_w")),
    ((-1222, -352), ("fl_y", "fl_r", "fl_w")), ((-1095, -200), ("fl_p", "fl_y", "fl_w")),
    ((-1525, -205), ("fl_r", "fl_pk", "fl_w")), ((-1432, -20), ("fl_y", "fl_p", "fl_o")),
]


def zone_of(x, y):
    if y > -150:
        return "Norte"
    if x < -1390:
        return "Oeste"
    if x > -1240:
        return "Leste"
    return "Sul"


def scatter(seed=11):
    rng = random.Random(seed)
    zones = {z: bmesh.new() for z in ("Norte", "Oeste", "Leste", "Sul", "Bordas")}
    fz = {z: bmesh.new() for z in ("NorteO", "NorteL", "Oeste", "Leste", "Sul")}  # canteiros (malhas proprias)
    sz = {z: bmesh.new() for z in ("Norte", "Oeste", "Leste", "Sul")}  # tufos ao pe dos degraus do terreno
    stats = {"flores": 0, "tufos": 0, "cogumelos": 0, "pedrinhas": 0, "manchas": 0}
    # manchas de flores silvestres (forma irregular, 1-2 cores)
    for k, ((cx, cy), cols) in enumerate(FLOWER_PATCHES):
        p = find_free(cx, cy, 5.5, spread=14.0, seed=k)
        if p is None:
            continue
        cx, cy = p
        PLACED.append((cx, cy, 8.0))
        stats["manchas"] += 1
        ang = rng.uniform(0, math.pi)
        ax, ay = rng.uniform(6.0, 8.5), rng.uniform(3.5, 5.0)
        for _ in range(rng.randint(52, 70)):
            a, q = rng.uniform(0, 6.283), rng.random() ** 0.7
            lx, ly = math.cos(a) * q * ax, math.sin(a) * q * ay
            x = cx + lx * math.cos(ang) - ly * math.sin(ang)
            y = cy + lx * math.sin(ang) + ly * math.cos(ang)
            if not soft(x, y):
                continue
            if math.hypot(x - F[0], y - F[1]) < PLAZA_R + 1.5 or any(near(x, y, c)[0] < hw + 0.8
                                                                       for c, hw in CURVES.values()):
                continue  # nao invade praca, caminhos nem riacho
            zf = zone_of(x, y)
            zf = ("NorteO" if x < -1300 else "NorteL") if zf == "Norte" else zf
            flower(fz[zf], rng, x, y, gz(x, y), rng.choice(cols), big=True)
            stats["flores"] += 1
        for _ in range(rng.randint(1, 3)):
            a = rng.uniform(0, 6.283)
            x, y = cx + math.cos(a) * ax * 0.8, cy + math.sin(a) * ay * 0.8
            if soft(x, y):
                tuft(zones[zone_of(x, y)], rng, x, y, gz(x, y))
                stats["tufos"] += 1
    # bordas (pe dos penhascos): mato alto, cogumelos, pedrinhas -- baguncado
    for i in range(-1585, -1025, 5):
        for j in range(-525, 70, 5):
            x, y = i + rng.uniform(-2, 2), j + rng.uniform(-2, 2)
            if not near_cliff(x, y) or not free(x, y, 1.0):
                continue
            r = rng.random()
            g = gz(x, y)
            if r < 0.5:
                tuft(zones["Bordas"], rng, x, y, g, tall=True)
                stats["tufos"] += 1
            elif r < 0.62:
                mushroom(zones["Bordas"], rng, x, y, g)
                stats["cogumelos"] += 1
            elif r < 0.8:
                pebbles(zones["Bordas"], rng, x, y, g)
                stats["pedrinhas"] += 1
            if rng.random() < 0.5:
                x2, y2 = x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)
                if soft(x2, y2):
                    tuft(zones["Bordas"], rng, x2, y2, gz(x2, y2), tall=rng.random() < 0.6)
                    stats["tufos"] += 1
    # degraus do terreno (2.2): tufos altos e uma flor ou outra ao pe do degrau quebram a linha escura
    for i in range(-1580, -1030, 2):
        for j in range(-520, 50, 2):
            x, y = i + rng.uniform(-0.6, 0.6), j + rng.uniform(-0.6, 0.6)
            g = gz(x, y)
            if g is None or g < 5:
                continue
            up = [gz(x + a, y + b) for a, b in ((1.8, 0), (-1.8, 0), (0, 1.8), (0, -1.8))]
            if not any(u is not None and 1.6 < u - g < 2.8 for u in up):
                continue
            if rng.random() > 0.42 or not free(x, y, 0.6):
                continue
            z = zone_of(x, y)
            if rng.random() < 0.85:
                tuft(sz[z], rng, x, y, g, tall=rng.random() < 0.7)
                stats["tufos"] += 1
            else:
                flower(sz[z], rng, x, y, g, rng.choice(("fl_y", "fl_w", "fl_p")))
                stats["flores"] += 1
    # campo aberto: pouco (mais limpo perto da praca)
    for i in range(-1570, -1040, 11):
        for j in range(-510, 50, 11):
            x, y = i + rng.uniform(-4, 4), j + rng.uniform(-4, 4)
            dpl = math.hypot(x - F[0], y - F[1])
            if rng.random() > min(0.55, (dpl - 50) / 260) or not free(x, y, 0.8):
                continue
            g = gz(x, y)
            if rng.random() < 0.7:
                tuft(zones[zone_of(x, y)], rng, x, y, g)
                stats["tufos"] += 1
            else:
                pebbles(zones[zone_of(x, y)], rng, x, y, g)
                stats["pedrinhas"] += 1
    # areia: tufos na transicao grama/areia (suaviza a borda) -- so onde a areia encosta na grama
    for i in range(-1560, -1040, 4):
        for j in range(20, 120, 4):
            x, y = i + rng.uniform(-1.5, 1.5), j + rng.uniform(-1.5, 1.5)
            if not sandy(x, y) or not any(soft(x + a, y + b) for a, b in ((0, -3), (3, 0), (-3, 0), (0, 3))):
                continue
            if rng.random() < 0.35 and _rect_d(x, y, RECTS["Pier"]) > 3 and near(x, y, CURVES["Principal"][0])[0] > 7:
                tuft(zones["Norte"], rng, x, y, gz(x, y))
                stats["tufos"] += 1
    out = []
    mats = materials()
    named = [(f"SM_Org_Flora_{z}", bm) for z, bm in zones.items()]
    named += [(f"SM_Org_Flores_{z}", bm) for z, bm in fz.items()] + [(f"SM_Org_Degraus_{z}", bm) for z, bm in sz.items()]
    for nm, bm in named:
        if len(bm.faces):
            out.append(kit.finalize_bmesh_object(bpy.data.collections[COL], nm, bm, mats))
        else:
            bm.free()
    return out, stats


# ============================================================================ prototipos novos (voxel 0.5, coords Studio)
D.PAL.update({
    "palm_t": (150, 112, 70), "palm_t2": (122, 88, 54), "palm_l": (72, 160, 64), "palm_l2": (52, 130, 52),
    "coco": (96, 66, 40), "fab_r": (226, 70, 70), "fab_w": (244, 240, 230), "fab_b": (70, 130, 220),
    "fab_y": (248, 206, 70), "moss": (111, 143, 75), "soil": (92, 64, 44), "crop": (86, 170, 60),
    "carrot": (240, 140, 50), "bark": (98, 70, 46), "bark_d": (74, 52, 34), "ring_w": (214, 178, 128),
    # v2: copa na paleta de carvalho das MeadowTree (M_Oak_*)
    "oak_d": (52, 94, 34), "oak_m": (75, 125, 45), "oak_s": (101, 153, 56), "oak_b": (130, 181, 68),
    "oak_bark": (89, 60, 39), "oak_bark_d": (59, 40, 27),
})


def _palm(f):
    xs = [0, 0, 0.5, 0.5, 1, 1.5, 1.5, 2, 2.5, 3]  # tronco curvado em degraus (cada bloco sobrepoe o anterior)
    for k, ox in enumerate(xs):
        f(ox - 0.5, ox + 0.5, 1.5 * k, 1.5 * k + 2.0, -0.5, 0.5, "palm_t" if k % 2 else "palm_t2")
    f(-1, 1, 0, 0.5, -1, 1, "palm_t2")
    top, tx = 15.0, 3.0
    f(tx - 1, tx + 1, top - 0.5, top + 0.5, -1, 1, "coco")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for s_ in range(1, 6):
            h = top + 0.5 - (0.0 if s_ < 3 else 0.5 * (s_ - 2))
            m = "palm_l" if s_ % 2 else "palm_l2"
            x0, z0 = tx + dx * s_, dz * s_
            f(x0 - 0.5 - (0.5 if dx == 0 else 0), x0 + 0.5 + (0.5 if dx == 0 else 0), h, h + 1.0,
              z0 - 0.5 - (0.5 if dz == 0 else 0), z0 + 0.5 + (0.5 if dz == 0 else 0), m)
    for dx, dz in ((1, 1), (-1, 1), (1, -1), (-1, -1)):  # diagonais em escada (faces encostadas, nunca so aresta)
        for s_ in range(1, 4):
            h = top + 0.5 - 0.5 * max(0, s_ - 1)
            x0, z0 = tx + dx * s_, dz * s_
            f(min(x0, x0 - dx) - 0.5, max(x0, x0 - dx) + 0.5, h, h + 1.0, z0 - 0.5, z0 + 0.5, "palm_l2")
    f(tx - 0.5, tx + 0.5, top + 0.5, top + 1.5, -0.5, 0.5, "palm_l")


def _beach_chair(f):  # 6 de comprido em X, encosto em -X
    f(-3, 3, 0, 0.5, -1.5, -1, "wood_d")
    f(-3, 3, 0, 0.5, 1, 1.5, "wood_d")
    f(-2.5, 3, 0.5, 1, -1.5, 1.5, "fab_b")
    for k in range(4):
        f(-3 + 0.5 * k, -2.5 + 0.5 * k, 0.5 + 0.5 * k, 2.0 + 0.5 * k, -1.5, 1.5, "fab_w" if k % 2 else "fab_b")
    f(2.5, 3, 0, 1, -1.5, 1.5, "wood")


def _umbrella(col_a, col_b):
    def fn(f):
        f(-0.5, 0.5, 0, 8, -0.5, 0.5, "wood_d")
        f(-1, 1, 0, 0.5, -1, 1, "wood_d")
        for k, (r, h) in enumerate(((4, 7.5), (3, 8), (2, 8.5), (1, 9))):
            for q in range(4):
                a0, a1 = (-r, 0) if q < 2 else (0, r)
                b0, b1 = (-r, 0) if q % 2 == 0 else (0, r)
                f(a0, a1, h, h + 0.5, b0, b1, col_a if (q + k) % 2 == 0 else col_b)
    return fn


def _picnic(f):  # mesa 7x3 + bancos fixos; furo de guarda-sol no meio
    f(-3.5, 3.5, 2.5, 3, -1.5, 1.5, "wood")
    for x in (-3, 2.5):
        f(x, x + 0.5, 0, 2.5, -1, -0.5, "wood_d")
        f(x, x + 0.5, 0, 2.5, 0.5, 1, "wood_d")
        f(x, x + 0.5, 0, 0.5, -3.5, 3.5, "wood_d")
    for z in (-3.5, 2.5):
        f(-3.5, 3.5, 1.5, 2, z, z + 1, "wood")
        for x in (-3, 2.5):
            f(x, x + 0.5, 0.5, 1.5, z + 0.25, z + 0.75, "wood_d")


def _log(f):  # tronco caido 9 em X, com musgo e cogumelo
    f(-4.5, 4, 0, 2, -1, 1, "bark")
    f(-4, 3.5, 0.5, 2.5, -1.5, 1.5, "bark")
    f(-4, 3.5, 2.5, 3, -1, 1, "bark_d")
    f(4, 4.5, 0.5, 2, -1, 1, "ring_w")
    f(-5, -4.5, 0.5, 2, -1, 1, "ring_w")
    f(-2, 1, 2.5, 3.5, -1, 0.5, "moss")
    f(2, 2.5, 2.5, 3, 1, 1.5, "fl_w")
    f(1.5, 3, 3, 3.5, 0.5, 2, "fl_r")


def _rock_big(f):
    f(-3.5, 3, 0, 2.5, -2.5, 2.5, "stone_b")
    f(-2.5, 2.5, 2.5, 4, -2, 1.5, "stone_a")
    f(-4.5, -3.5, 0, 1.5, -1, 2, "stone_c")
    f(3, 4, 0, 1.5, -2, 0.5, "stone_c")
    f(-2, 1.5, 4, 4.5, -1.5, 1, "moss")
    f(-3.5, -1, 2.5, 3, 1.5, 2.5, "moss")


def _horta(f):  # canteiro 10x7 com mureta de pedra baixa
    f(-5, 5, 0, 1, -3.5, -3, "stone_b")
    f(-5, 5, 0, 1, 3, 3.5, "stone_c")
    f(-5, -4.5, 0, 1, -3, 3, "stone_b")
    f(4.5, 5, 0, 1, -3, 3, "stone_c")
    for x in (-2.5, 1.5):  # pedras mais altas quebrando a mureta
        f(x, x + 1, 1, 1.5, -3.5, -3, "stone_a")
    f(-4.5, 4.5, 0, 0.5, -3, 3, "soil")
    for k, z in enumerate((-2, 0, 2)):
        for x in range(-4, 4, 2):
            if k == 1:
                f(x, x + 1, 0.5, 1, z - 0.5, z, "carrot")
                f(x, x + 1, 1, 1.5, z - 0.5, z, "crop")
            else:
                f(x, x + 1.5, 0.5, 1.5, z - 0.5, z + 0.5, "crop")
    f(5, 5.5, 0, 3, 3, 3.5, "wood_d")  # plaquinha
    f(4.5, 6.5, 2.5, 3.5, 3, 3.5, "wood")


LEAF = ("oak_d", "oak_m", "oak_s", "oak_b")  # baixo -> topo, mesma familia das MeadowTree do mapa


def _canopy(f, blobs, rng, drops=3, leaf=None):
    leaf = leaf or LEAF
    for (bx, by, bz, R) in blobs:
        n = int(R * 2)
        for k in range(n):
            dz = -R + 0.5 + k
            rr = math.sqrt(max(R * R - dz * dz, 0.0))
            if rr < 1.0:
                continue
            a = round(rr * 2) / 2
            b = round(rr * 1.4) / 2 * 1.0
            m = leaf[0] if dz < -R * 0.35 else (leaf[1] if dz < R * 0.3 else (leaf[2] if dz < R * 0.7 else leaf[3]))
            z0 = by + dz
            f(bx - a, bx + a, z0, z0 + 1, bz - b, bz + b, m)
            f(bx - b, bx + b, z0, z0 + 1, bz - a, bz + a, m)
    for _ in range(drops):  # pingos de folha soltos encostados na copa
        bx, by, bz, R = rng.choice(blobs)
        ang = rng.uniform(0, 6.283)
        px, pz = bx + math.cos(ang) * (R - 0.5), bz + math.sin(ang) * (R - 0.5)
        px, pz = round(px * 2) / 2, round(pz * 2) / 2
        f(px - 0.5, px + 0.5, by - 1, by + 0.5, pz - 0.5, pz + 0.5, leaf[0])


def _tree_round(seed, blobs, trunk_h=9.5):
    """Arvore redonda (v2): raizes abertas, tronco alto com galho (aparece abaixo da copa), copa de 4 bolhas
    escalonadas na paleta de carvalho do mapa."""
    rng = random.Random(seed)

    def fn(f):
        f(-1, 1, 0, trunk_h, -1, 1, "oak_bark")
        f(-1.5, 1.5, 0, 1, -1.5, 1.5, "oak_bark_d")
        f(1, 2, 0, 0.5, -0.5, 0.5, "oak_bark_d")
        f(-2, -1, 0, 0.5, 0, 1, "oak_bark_d")
        f(1, 3, trunk_h - 2.5, trunk_h - 1.5, -0.5, 0.5, "oak_bark")  # galho
        f(-2.5, -1, trunk_h - 3.5, trunk_h - 2.5, -0.5, 0.5, "oak_bark")
        _canopy(f, blobs, rng)
    return fn


def _bush_round(seed, blobs):
    """Moita redonda baixa (substitui o cubo verde-limao do kit): 3 bolhas de folha escura, sem tronco."""
    rng = random.Random(seed)

    def fn(f):
        f(-0.5, 0.5, 0, 0.5, -0.5, 0.5, "oak_bark_d")
        _canopy(f, blobs, rng, drops=2, leaf=("oak_d", "oak_d", "oak_m", "oak_s"))  # moita mais escura
    return fn


def _bridge(f):
    """Ponte de pedra baixa sobre o riacho (comprimento em X). So o tabuleiro (stone_a) colide no Studio: caixa
    plana de 0.8 de altura, da para subir andando. Muretas, arco e degraus sao visuais (sem colisao)."""
    f(-7, 7, 0, 0.8, -2.5, 2.5, "stone_a")  # tabuleiro
    f(-8.5, -7, 0, 0.4, -2.5, 2.5, "stone_c")  # degrau de chegada
    f(7, 8.5, 0, 0.4, -2.5, 2.5, "stone_c")
    for z0, z1 in ((-3, -2.5), (2.5, 3)):  # arco nas duas faces
        f(-7, -5, -1.5, 0.8, z0, z1, "stone_c")
        f(5, 7, -1.5, 0.8, z0, z1, "stone_c")
        f(-5, -3, -0.5, 0.8, z0, z1, "stone_c")
        f(3, 5, -0.5, 0.8, z0, z1, "stone_c")
        f(-3, 3, 0.2, 0.8, z0, z1, "stone_c")
        f(-6.5, 6.5, 0.8, 1.8, z0, z1, "stone_b")  # mureta
        f(-7.5, -6.5, 0.4, 2.4, z0 - 0.5, z1 + 0.5, "stone_b")  # pilaretes das pontas
        f(6.5, 7.5, 0.4, 2.4, z0 - 0.5, z1 + 0.5, "stone_b")
    f(-2, 1, 1.8, 2.1, 2.5, 3, "moss")
    f(3, 4.5, 1.8, 2.1, -3, -2.5, "moss")


TREE_A = [(0, 13, 0, 5.0), (3, 12, 1.5, 3.5), (-2.5, 14.5, -1, 3.5), (0.5, 16, 0.5, 2.5)]
TREE_B = [(0.5, 12.5, 0, 4.0), (-3, 12, 1, 3.0), (2.5, 15, -1, 3.5), (-1, 16.5, 1.5, 2.5)]
TREE_C = [(0, 12.5, 0, 3.5), (0.5, 15, 0.5, 3.0), (-0.5, 17.5, 0, 2.5), (0, 19.5, 0, 1.5)]  # alta e fina
BUSH_A = [(0, 1.5, 0, 2.0), (1.6, 1.3, 0.6, 1.5), (-1.4, 1.2, -0.5, 1.5)]
BUSH_B = [(0, 1.3, 0, 1.6), (-1.2, 1.1, 0.8, 1.3)]

NEW_PROTOS = [("palm", _palm), ("beach_chair", _beach_chair), ("umbrella_rw", _umbrella("fab_r", "fab_w")),
              ("umbrella_bw", _umbrella("fab_b", "fab_w")), ("umbrella_yw", _umbrella("fab_y", "fab_w")),
              ("picnic_table", _picnic), ("log", _log), ("rock_big", _rock_big), ("horta", _horta),
              ("tree_round_a", _tree_round(1, TREE_A)), ("tree_round_b", _tree_round(2, TREE_B)),
              ("tree_round_c", _tree_round(3, TREE_C, 10.5)), ("bush_a", _bush_round(4, BUSH_A)),
              ("bush_b", _bush_round(5, BUSH_B)), ("bridge", _bridge)]
# colisao em caixa no Studio (materiais que colidem por prototipo)
PROTO_COLLIDE = {"beach_chair": ["wood", "wood_d", "fab_b", "fab_w"], "picnic_table": ["wood", "wood_d"],
                 "log": ["bark", "bark_d"], "rock_big": ["stone_a", "stone_b", "stone_c"],
                 "palm": ["palm_t", "palm_t2"], "horta": ["stone_a", "stone_b", "stone_c"],
                 "tree_round_a": ["oak_bark", "oak_bark_d"], "tree_round_b": ["oak_bark", "oak_bark_d"],
                 "tree_round_c": ["oak_bark", "oak_bark_d"], "bridge": ["stone_a"]}


def build_protos():
    col = _col(PROTO_COL, hidden=False)
    out = {}
    for i, (nm, fn) in enumerate(NEW_PROTOS):
        org = (PARK[0] + 40 * i, PARK[1], PARK[2])
        ob = D.proto_object(f"SM_OrgProto_{nm}", fn, org, col)
        out[nm] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    return out


# ============================================================================ plano de clones
PLAN = []  # dicts: proto, src (PracaDeco|Org|Meadow), x, y (Blender), yaw (graus), s


def put(proto, src, x, y, yaw, s=1.0, r=2.0, beach=False, force=False, **kw):
    if not force:
        p = find_free(x, y, r, seed=len(PLAN), beach=beach, **kw)
        if p is None:
            return False
        x, y = p
    g = gz(x, y)
    if g is None:
        return False
    if math.hypot(x - F[0], y - F[1]) < PLAZA_R:
        g += 0.2
    PLAN.append({"proto": proto, "src": src, "x": round(x, 3), "y": round(y, 3), "z": round(g, 3),
                 "yaw": round(yaw % 360, 2), "s": round(s, 3)})
    PLACED.append((x, y, r))
    return True


MEADOW = {"A": "SM_MapV2_MeadowTree_06", "B": "SM_MapV2_MeadowTree_08", "C": "SM_MapV2_MeadowTree_01"}
TREE_GROUPS = [  # (x, y, tamanho) S/M/L = arvore redonda pequena/media/grande; T = redonda alta
    # v2: miolo do prado (praia <-> praca) mais aberto; arvores soltas perto da praca, grupos nas bordas
    [(-1400, -42, "M"), (-1414, -60, "S")],
    [(-1226, -16, "M"), (-1240, -34, "S")],
    [(-1206, -88, "T")],
    [(-1366, -122, "S")],
    [(-1170, -30, "M"), (-1160, -12, "S")],
    [(-1460, 30, "M"), (-1498, 28, "T"), (-1518, 18, "S"), (-1484, 44, "S")],
    [(-1078, 12, "L"), (-1062, 28, "S"), (-1094, 32, "T")],
    [(-1110, -24, "M")],
    # oeste (museu / mina)
    [(-1446, -196, "M"), (-1462, -214, "S"), (-1432, -212, "S")],
    [(-1395, -205, "T")],
    [(-1530, -195, "M"), (-1545, -210, "S")],
    # sul (biblioteca / riacho / cafe)
    [(-1372, -262, "T"), (-1358, -282, "S")],
    [(-1252, -372, "M"), (-1238, -390, "S"), (-1264, -396, "T")],
    [(-1168, -420, "S")],
    [(-1240, -482, "T"), (-1222, -496, "S"), (-1256, -500, "M")],
    [(-1338, -500, "M"), (-1352, -486, "S")],
    # leste (cafe / loja)
    [(-1214, -212, "M"), (-1198, -230, "S"), (-1190, -198, "T")],
    [(-1060, -95, "M"), (-1048, -112, "S")],
    # bordas (mais fechado perto dos penhascos)
    [(-1530, -345, "L"), (-1515, -362, "S"), (-1546, -372, "M"), (-1528, -386, "T")],
    [(-1505, -425, "M"), (-1492, -442, "S"), (-1518, -452, "S")],
    [(-1498, -478, "T"), (-1478, -490, "S")],
    [(-1185, -458, "L"), (-1166, -470, "S"), (-1200, -475, "M")],
    [(-1118, -440, "M"), (-1100, -452, "S"), (-1066, -432, "T")],
    [(-1062, -150, "M"), (-1070, -128, "S"), (-1052, -170, "T")],
    [(-1075, -455, "S")],
]


def bush(x, y, rng, s=1.0, r=2.5, **kw):
    """Moita redonda (bush_a grande / bush_b pequena) em vez do cubo do kit."""
    return put("bush_a" if rng.random() < 0.55 else "bush_b", "Org", x, y, rng.uniform(0, 360),
               s * rng.uniform(0.75, 1.0), r=r, **kw)


ROCK_CLUSTERS = [(-1548, -300), (-1520, -455), (-1410, -480), (-1225, -470), (-1090, -400), (-1050, -270),
                 (-1065, -60), (-1555, -235), (-1570, -120), (-1460, -505), (-1130, -480), (-1045, -200),
                 (-1555, 0), (-1050, 30)]


def plan_clones(seed=5):
    rng = random.Random(seed)
    PLAN.clear()
    # praca: 4 bancos virados para a fonte + 4 postes (o unico ponto arrumado)
    # v2: bancos na borda interna do disco (r 39.5), entre as bocas dos caminhos; postes ladeando as bocas
    mouths = []  # (angulo da boca na borda do disco, meia-largura angular)
    for nm in ["Principal"] + list(PATHS):
        c, hw = CURVES[nm]
        q = min(c, key=lambda p: abs(math.hypot(p[0] - F[0], p[1] - F[1]) - PLAZA_R))
        mouths.append((math.degrees(math.atan2(q[1] - F[1], q[0] - F[0])) % 360, math.degrees((hw + 2.5) / PLAZA_R), nm))
    mouths.sort()
    for k, (a0, da, nm) in enumerate(mouths):
        sides = (-1, 1) if nm == "Principal" else ((-1,) if k % 2 else (1,))
        for sg in sides:
            a = math.radians(a0 + sg * da)
            put("lamp_post", "PracaDeco", F[0] + 41.5 * math.cos(a), F[1] + 41.5 * math.sin(a), 0, 1.0, r=1, force=True)
        a1 = mouths[(k + 1) % len(mouths)][0]
        mid = a0 + ((a1 - a0) % 360) / 2  # banco no meio do arco entre duas bocas
        a = math.radians(mid)
        x, y = F[0] + 39.5 * math.cos(a), F[1] + 39.5 * math.sin(a)
        # banco: frente em -Z Studio = +Y Blender; girar para a frente apontar para a fonte
        yaw = math.degrees(math.atan2(-(F[0] - x), (F[1] - y)))
        put("bench", "PracaDeco", x, y, yaw, 1.0, r=3, force=True)
    # arvores em grupos (v2: menores, tronco aparecendo, 3 formas + carvalho grande raro)
    for gi, grp in enumerate(TREE_GROUPS):
        for (x, y, sz) in grp:
            yaw = rng.uniform(0, 360)
            if sz == "S":
                put(rng.choice(("tree_round_a", "tree_round_b")), "Org", x, y, yaw, rng.uniform(0.8, 0.92), r=4.0)
            elif sz == "M":
                put(rng.choice(("tree_round_a", "tree_round_b")), "Org", x, y, yaw, rng.uniform(0.9, 1.05), r=5.5)
            elif sz == "T":
                put("tree_round_c", "Org", x, y, yaw, rng.uniform(0.85, 1.0), r=4.5)
            else:
                # L: redonda grande (as MeadowTree do mapa foram movidas depois do export v2: clonar delas no Studio
                # sairia fora do lugar). Mesmo numero de chamadas ao rng que a versao anterior.
                put(rng.choice(("tree_round_a", "tree_round_b")), "Org", x, y, yaw, rng.uniform(1.25, 1.4), r=8.0)
            if rng.random() < 0.5:  # moita ao pe de parte das arvores
                bush(x + rng.uniform(-6, 6), y + rng.uniform(-6, 6), rng)
    # piquenique na clareira + guarda-sol; horta perto da loja
    put("picnic_table", "Org", -1352, -98, 18, 1.0, r=5, force=True)
    put("umbrella_rw", "Org", -1352, -98, 18, 1.0, r=0.5, force=True)
    put("horta", "Org", -1105, -150, 8, 1.0, r=6)
    # ponte: eixo X do prototipo alinhado com a trilha Biblioteca <-> Cafe no ponto onde ela cruza o riacho
    tc = cr(TRAILS["BibliotecaCafe"], 10)
    q = min(range(len(tc)), key=lambda n: math.hypot(tc[n][0] - CROSSING[0], tc[n][1] - CROSSING[1]))
    dx, dy = tc[min(q + 1, len(tc) - 1)][0] - tc[max(q - 1, 0)][0], tc[min(q + 1, len(tc) - 1)][1] - tc[max(q - 1, 0)][1]
    ua = math.atan2(dy, dx)  # chao nas duas cabeceiras, ao longo do eixo da ponte
    gb = max(gz(tc[q][0] + math.cos(ua) * d, tc[q][1] + math.sin(ua) * d) or 0 for d in (-9, -7, 7, 9))
    PLAN.append({"proto": "bridge", "src": "Org", "x": round(tc[q][0], 3), "y": round(tc[q][1], 3),
                 "z": round(gb, 3), "yaw": round(math.degrees(math.atan2(dy, dx)) % 360, 2), "s": 1.1})
    PLACED.append((tc[q][0], tc[q][1], 9.0))
    # base dos predios: arbustos, pedras e um canteiro arrumado na porta de 2 predios
    bases = {
        "Museu": [(-1434, -150), (-1436, -40), (-1520, -176), (-1580, -178)],
        "Biblioteca": [(-1495, -330), (-1302, -360), (-1300, -470), (-1480, -320)],
        "Cafe": [(-1210, -250), (-1210, -360), (-1150, -232), (-1060, -232), (-1215, -310)],
        "Loja": [(-1155, -135), (-1155, -60), (-1080, -138), (-1100, -50)],
        "Mina": [(-1468, -212), (-1468, -300), (-1474, -284)],
    }
    for nm, pts in bases.items():
        for (x, y) in pts:
            k = rng.random()
            if k < 0.45:
                bush(x, y, rng, 1.1)
                bush(x + rng.uniform(-4, 4), y + rng.uniform(-4, 4), rng, 0.8, r=2.0)
            elif k < 0.75:
                put("rock", "PracaDeco", x, y, rng.uniform(0, 360), rng.uniform(1.0, 1.6), r=2.0)
                bush(x + rng.uniform(-4, 4), y + rng.uniform(-4, 4), rng, 0.9, r=2.0)
            else:
                put("rock_big", "Org", x, y, rng.uniform(0, 360), rng.uniform(0.7, 0.95), r=4.0)
    for (x, y) in CAFE_FOOT:
        if rng.random() > 0.09 or math.hypot(x - DOORS["Cafe"][0], y - DOORS["Cafe"][1]) < 14 or not soft(x, y):
            continue
        if any(math.hypot(x - px_, y - py_) < 7 for px_, py_, _r in PLACED):
            continue
        if any(near(x, y, c)[0] < hw + 3 for c, hw in CURVES.values()):
            continue
        k = rng.random()
        if k < 0.55:
            bush(x, y, rng, 1.1, r=2.0, force=True)
        elif k < 0.8:
            put("rock", "PracaDeco", x, y, rng.uniform(0, 360), rng.uniform(1.1, 1.7), r=2.0, force=True)
    put("planter", "PracaDeco", -1452, -84, 90, 1.0, r=2.2, paths=False)   # porta do museu
    put("planter", "PracaDeco", -1148, -110, 0, 1.0, r=2.2, paths=False)   # porta da loja
    # bordas: grupos de 2-3 pedras (grande + media + pequena) no pe dos penhascos e 2 troncos caidos
    for (x, y) in ROCK_CLUSTERS:
        if put("rock_big", "Org", x, y, rng.uniform(0, 360), rng.uniform(0.9, 1.3), r=4.5):
            px_, py_ = PLAN[-1]["x"], PLAN[-1]["y"]
            a = rng.uniform(0, 6.283)
            put("rock_big", "Org", px_ + math.cos(a) * 6.5, py_ + math.sin(a) * 6.5, rng.uniform(0, 360),
                rng.uniform(0.5, 0.7), r=2.5)
            if rng.random() < 0.7:
                put("rock", "PracaDeco", px_ + math.cos(a + 2.2) * 5.5, py_ + math.sin(a + 2.2) * 5.5,
                    rng.uniform(0, 360), rng.uniform(1.2, 1.8), r=1.5)
    put("log", "Org", -1532, -392, 25, 1.0, r=5.5)
    put("log", "Org", -1082, -332, 110, 1.0, r=5.5)
    # praia: 2 grupos de guarda-sol + cadeiras, coqueiros perto da chegada do caminho
    for (ux, uy, um) in ((-1400, 44, "umbrella_rw"), (-1235, 74, "umbrella_bw")):
        put(um, "Org", ux, uy, rng.uniform(0, 360), 1.25, r=4, beach=True)
        put("beach_chair", "Org", ux + 2.5, uy - 6.5, 95, 1.0, r=3, beach=True)
        put("beach_chair", "Org", ux - 4.0, uy - 6.0, 80, 1.0, r=3, beach=True)
    put("umbrella_yw", "Org", -1384, 56, 40, 0.9, r=4, beach=True)
    # v2: coqueiros maiores na chegada do caminho + 2 postes ladeando o fim do caminho na areia
    for (x, y, s) in ((-1318, 78, 2.3), (-1279, 72, 2.0), (-1266, 96, 1.7), (-1306, 100, 1.5), (-1420, 58, 1.8),
                      (-1225, 62, 1.6)):
        put("palm", "Org", x, y, rng.uniform(0, 360), s, r=3, beach=True)
    for x in (-1302.5, -1283.5):
        put("lamp_post", "PracaDeco", x, 56, 0, 1.0, r=1, force=True)
    return len(PLAN)


# ============================================================================ montagem
def _col(name, hidden=False, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(col)
    for ob in list(col.objects):
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    col.hide_render = hidden
    return col


def read_cells(ob):
    mw = ob.matrix_world
    out = set()
    for f in ob.data.polygons:
        n = mw.to_3x3() @ f.normal
        if n.z < 0.99:
            continue
        c = mw @ f.center
        out.add((math.floor(c.x / gp.CELL), math.floor(c.y / gp.CELL)))
    return out


OLD_PATHS = ("SM_MapV2_Cafe_Path", "SM_MapV2_Library_Path", "SM_MapV2_Mine_Path", "SM_MapV2_Museum_Path")


def instances():
    col = _col(INST_COL)
    protos = {}
    for o in bpy.data.collections["COL_Map_V2_DecoPraca"].objects:
        protos[("PracaDeco", o.name.replace("SM_PracaDeco_", ""))] = o
    for o in bpy.data.collections[PROTO_COL].objects:
        protos[("Org", o.name.replace("SM_OrgProto_", ""))] = o
    n = 0
    for k, p in enumerate(PLAN):
        src = bpy.data.objects[p["proto"]] if p["src"] == "Meadow" else protos.get((p["src"], p["proto"]))
        if src is None:
            continue
        ob = bpy.data.objects.new(f"INST_{k:03d}_{p['proto']}", src.data)
        base = 1.1 if p["src"] == "Meadow" else 1.0
        ob.location = (p["x"], p["y"], p["z"])
        ob.rotation_euler = (0, 0, math.radians(p["yaw"]))
        ob.scale = (base * p["s"],) * 3
        col.objects.link(ob)
        n += 1
    return n


def build():
    global WIDE_ALL
    _ground_set()
    for nm in OLD_PATHS:  # so oculta (nao apaga)
        o = bpy.data.objects.get(nm)
        if o is not None:
            o.hide_set(True)
            o.hide_render = True
    _ground_set()
    bpy.context.view_layer.update()
    _DG[0] = bpy.context.evaluated_depsgraph_get()
    _GC.clear()
    HG.clear()
    OCC.clear()
    CAFE_FOOT.clear()
    PLACED.clear()
    CURVES.clear()
    col = _col(COL)
    rng = random.Random(3)
    owned = read_cells(bpy.data.objects["SM_MapV2_FountainPlaza"]) | read_cells(bpy.data.objects["SM_MapV2_Mine_Apron"])
    res = {}
    # disco de pedra da praca (v2): os caminhos nascem na borda dele
    pcells = plaza_cells(owned)
    build_plaza(col, pcells)
    res["praca_celulas"] = len(pcells)
    owned |= pcells
    # caminhos largos (v2: principal ~11-12 studs, predios ~8-10 studs)
    main_c = cr(MAIN, 14)
    CURVES["Principal"] = (main_c, 7.0)
    mc = wide_cells(main_c, 5.6, 6.6, 201, owned)
    cells = {"Principal_Praca": ({c: v for c, v in mc.items() if gp.centre(*c)[1] < -100}, "main"),
             "Principal_Praia": ({c: v for c, v in mc.items() if gp.centre(*c)[1] >= -100}, "main")}
    for k, (nm, pts) in enumerate(PATHS.items()):
        c = cr(pts, 14)
        CURVES[nm] = (c, 5.6)
        cells[nm] = (wide_cells(c, 4.4, 5.4, 211 + 10 * k, owned), "bld")
    claimed = set()
    for nm in cells:  # celula compartilhada fica com o primeiro
        cs, kind = cells[nm]
        cells[nm] = ({c: v for c, v in cs.items() if c not in claimed}, kind)
        claimed |= set(cells[nm][0])
    WIDE_ALL = claimed | owned
    for k, (nm, (cs, kind)) in enumerate(cells.items()):
        r = build_wide(col, f"SM_Org_Caminho_{nm}", cs, WIDE_ALL, 201 + 10 * k, kind)
        if r:
            res[nm] = len(r[1])
    bm = bmesh.new()
    planks(bm, rng)
    kit.finalize_bmesh_object(col, "SM_Org_Tabuas_Praia", bm, materials())
    # riacho primeiro (ocupa a grade fina), depois trilhas, terra, anel e franja do cafe
    st, water = build_stream(col, "SM_Org_Riacho", 301, WIDE_ALL)
    CURVES["Riacho"] = (cr(STREAM, 10), 4.8)
    res["riacho_celulas"] = len(water)
    for k, (nm, pts) in enumerate(TRAILS.items()):
        c = cr(pts, 10)
        CURVES["T_" + nm] = (c, 1.7)
        build_trail(col, f"SM_Org_Trilha_{nm}", pts, 401 + 7 * k, WIDE_ALL)
    build_dirt(col, "SM_Org_TerraPortas", [(DOORS["Loja"][0] - 4, DOORS["Loja"][1] - 7, 5.0),
                                           (DOORS["Museu"][0] + 5, DOORS["Museu"][1] + 7, 5.0),
                                           (DOORS["Mina"][0] + 6, DOORS["Mina"][1] - 9, 6.0),
                                           (DOORS["Biblioteca"][0] + 8, DOORS["Biblioteca"][1] + 5, 5.0),
                                           (DOORS["Cafe"][0] - 7, DOORS["Cafe"][1] + 6, 5.0),
                                           (-1352, -98, 5.5), (-1105, -142, 5.0)], 501)
    build_ring(col, "SM_Org_AnelPraca")
    build_cafe_fringe(col, "SM_Org_CafeBorda", 601)
    # pequenos marcos: clareiras ficam livres
    for (x, y, r) in ((-1352, -98, 12), (-1440, -287, 11), (-1262, -150, 11), (-1215, -440, 11)):
        PLACED.append((x, y, r))
    # protos, plano de clones, flora
    res["protos"] = build_protos()
    res["clones"] = plan_clones()
    _, res["flora"] = scatter()
    res["instancias"] = instances()
    res["decouple"] = decouple(list(col.objects))
    res["tris"] = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in col.objects}
    return res


# ============================================================================ anti z-fighting com o chao existente
def _faces(ob):
    me, mw, out = ob.data, ob.matrix_world, []
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        if abs(n[ax]) < 0.999:
            continue
        vs = [mw @ me.vertices[i].co for i in p.vertices]
        o = [k for k in range(3) if k != ax]
        out.append(((ax, 1 if n[ax] > 0 else -1, round(vs[0][ax], 3)),
                    (min(v[o[0]] for v in vs), max(v[o[0]] for v in vs), min(v[o[1]] for v in vs), max(v[o[1]] for v in vs)),
                    p.index))
    return out


def _bucketed(faces):
    from collections import defaultdict
    G = defaultdict(list)
    for (ax, sg, pl), rc, idx in faces:
        G[(ax, sg, round(pl / 0.002))].append((pl, rc, idx))
    return G


def _ov(A, B):
    return min(A[1], B[1]) - max(A[0], B[0]) > 1e-4 and min(A[3], B[3]) - max(A[2], B[2]) > 1e-4


def decouple(objs, passes=4):
    """Separa faces coplanares (< 1.5 mm, mesmo sentido, sobrepostas): contra o chao existente e dentro da propria
    malha. A face nova anda 4 mm para fora da caixa (as caixas nao compartilham vertices)."""
    GB = _bucketed([f for g in GROUND for f in _faces(bpy.data.objects[g])])
    moved = 0
    for ob in objs:
        me = ob.data
        for _ in range(passes):
            fs = _faces(ob)
            own = _bucketed(fs)
            push = set()
            for (ax, sg, pl), rc, idx in fs:
                b = round(pl / 0.002)
                for bb in (b - 1, b, b + 1):
                    for pl2, rc2, _i2 in GB.get((ax, sg, bb), ()):
                        if abs(pl2 - pl) < 0.0015 and _ov(rc, rc2):
                            push.add((idx, ax, sg))
                    for pl2, rc2, i2 in own.get((ax, sg, bb), ()):
                        if i2 > idx and abs(pl2 - pl) < 0.0015 and _ov(rc, rc2):
                            push.add((i2, ax, sg))
            if not push:
                break
            for idx, ax, sg in push:
                for vi in me.polygons[idx].vertices:
                    me.vertices[vi].co[ax] += sg * 0.004
            me.update()
            moved += len(push)
    return moved


# ============================================================================ QA e export
def qa(names=None):
    sys.path.insert(0, r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\blender-asset-qa\scripts")
    import qa_check
    importlib.reload(qa_check)
    out = {}
    obs = names or [o.name for o in bpy.data.collections[COL].objects] + [o.name for o in bpy.data.collections[PROTO_COL].objects]
    for nm in obs:
        ob = bpy.data.objects[nm]
        grounds = []
        if not nm.startswith("SM_OrgProto_"):  # pecas espalhadas: confere junto com o chao embaixo
            bb = [ob.matrix_world @ mathutils.Vector(v) for v in ob.bound_box]
            x0, x1 = min(v.x for v in bb), max(v.x for v in bb)
            y0, y1 = min(v.y for v in bb), max(v.y for v in bb)
            for g in GROUND:
                gb = [bpy.data.objects[g].matrix_world @ mathutils.Vector(v) for v in bpy.data.objects[g].bound_box]
                if min(v.x for v in gb) < x1 and max(v.x for v in gb) > x0 and min(v.y for v in gb) < y1 and max(v.y for v in gb) > y0:
                    grounds.append(g)
        r = qa_check.run(objects=[nm] + grounds, profile="roblox")
        errs = [e for e in r["errors"] if nm in e or "tris" in e]
        out[nm] = {"own_errors": errs[:6], "n_own_errors": len(errs), "tris": sum(len(p.vertices) - 2 for p in ob.data.polygons)}
    return out


def export():
    r1 = TL.export(prefix="MapV3_Organizacao", manifest="v3_organizacao_manifest.json", collection=COL,
                   folder="Organizacao", max_tris=60000)
    r2 = TL.export(prefix="MapV3_OrgProtos", manifest="v3_orgprotos_manifest.json", collection=PROTO_COL,
                   folder="OrgProtos", max_tris=60000)
    pl = []
    for p in PLAN:
        pl.append({"proto": p["proto"], "src": p["src"], "pos": [round(p["x"] / B, 3), round(p["z"] / B, 3),
                                                                  round(-p["y"] / B, 3)],
                   "yaw": p["yaw"], "s": p["s"]})
    meta = {"protos_park_studio": PARK, "collide": PROTO_COLLIDE, "org_order": [n for n, _ in NEW_PROTOS],
            "old_paths": [n + "__" for n in OLD_PATHS], "note": "pos = Studio (x, y, z); yaw em graus no eixo Y"}
    with open(os.path.join(OUT, "organizacao_placements.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "placements": pl}, f, indent=0)
    return r1, r2, len(pl)
