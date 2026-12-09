"""Entrada gigante da Mina Abandonada ("MINE") no penhasco a direita da Biblioteca (Mapa V2).

Roda dentro do Blender (MCP): runpy.run_path(path). Nao apaga nada do mapa: cria
`COL_Map_V2_LM_Mine` (dentro de `COL_Map_V2_Landmarks`) com uma ancora (Empty) e malhas
filhas desenhadas em studs no frame local da mina (frente para -Y, x ao longo do penhasco,
z = chao). S converte studs para unidades do mapa (1.1, igual aos outros landmarks).
Move apenas tres arvores que ficavam na frente da boca/andaime (TREE_MOVES).
"""

import importlib
import json
from collections import deque
from contextlib import contextmanager
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

KIT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\stud-world-art-modeling\scripts"
if KIT not in sys.path:
    sys.path.insert(0, KIT)
import stud_pro_kit as kit  # noqa: E402

_HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.path.join(
    os.path.dirname(KIT), "..", "..", "..", "assets", "blend", "map", "scripts")
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import gravel_paths  # noqa: E402

importlib.reload(kit)
importlib.reload(gravel_paths)

OUT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\fbx\map"
S = 1.1
ANCHOR = (-1570.2, -276.1, 9.5)  # deslocada 42 studs para a direita (pedido do usuario)
ROT_Z = 111.5  # -Y local aponta para a praca da fonte
FOUNTAIN = (-1301.0, -213.0)
PLAZA_IN = 24.8
TREE_MOVES = {"SM_MapV2_MeadowTree_01": (86.0, -56.0), "SM_MapV2_MeadowTree_11": (-108.0, -58.0),
              "SM_MapV2_MeadowTree_03": (55.0, -112.0)}  # local studs
RNG = random.Random(23)
NG = bpy.data.node_groups.get("NG_StudBump1x1") or kit.get_or_create_stud_node_group()

PAL = {
    "rock_1": ("8E9097", 0.8), "rock_2": ("797B83", 0.82), "rock_3": ("686A72", 0.84), "rock_4": ("55575E", 0.86),
    "stone_l": ("A3A2A5", 0.66), "stone_m": ("8A8990", 0.68), "stone_d": ("6B6A70", 0.72),
    "moss": ("6FA03C", 0.85), "moss_d": ("4F7D2E", 0.86), "leaf": ("63B847", 0.56), "leaf_d": ("468C32", 0.58),
    "dirt_d": ("3E3029", 0.9), "void": ("0C0B10", 0.95), "dom": ("17161C", 0.35),
    "timber": ("2B211C", 0.74), "wood": ("43332A", 0.7), "wood_m": ("564236", 0.68), "wood_l": ("7A5C45", 0.66),
    "iron": ("2A2E36", 0.42), "rail": ("5C6068", 0.35), "rust": ("8A4B2A", 0.7), "gold": ("EBB434", 0.32),
    "yellow": ("F2D03B", 0.45), "tred": ("D9383A", 0.5), "bone_d": ("B39A72", 0.68), "white": ("F0F2F5", 0.5),
    "flame": ("FF7A1A", 0.4), "flame_y": ("FFC93C", 0.4), "lamp": ("FFE9A8", 0.3),
    "cry_c": ("5FE6FF", 0.2), "cry_p": ("B36BFF", 0.2), "cry_g": ("FFC234", 0.2), "ice": ("9FE3FF", 0.3),
    "flower_y": ("F5D33B", 0.6), "flower_p": ("C77DFF", 0.6),
    # fallback dos materiais M_Barrier_* (so usados se o .blend nao os tiver)
    "b_dirt": ("6B4527", 0.78), "b_dirt_d": ("55361E", 0.82), "b_dirt_l": ("7A5031", 0.74),
    "b_grass": ("55962E", 0.56), "b_grass_s": ("63A63A", 0.54), "b_grass_d": ("4A8429", 0.6),
    "b_stone": ("8A8990", 0.7), "b_stone_d": ("6B6A70", 0.74), "b_stone_l": ("A3A2A8", 0.68),
}
STUDS = {"rock_1", "rock_2", "rock_3", "rock_4", "stone_l", "stone_m", "stone_d", "moss", "moss_d", "dirt_d"}
GLOW = {"flame": 2.2, "flame_y": 2.6, "lamp": 2.0, "cry_c": 1.2, "cry_p": 1.2, "cry_g": 1.0}
ROCKS = ("rock_1", "rock_2", "rock_3", "rock_4")
FONT = {
    "M": ["10001", "11011", "10101", "10001", "10001"], "I": ["111", "010", "010", "010", "111"],
    "N": ["1001", "1101", "1011", "1001", "1001"], "A": ["1111", "1001", "1111", "1001", "1001"],
    "P": ["110", "101", "110", "100", "100"], "E": ["1111", "1000", "1110", "1000", "1111"],
    "R": ["110", "101", "110", "101", "101"], "G": ["011", "100", "101", "101", "011"],
    "D": ["1110", "1001", "1001", "1001", "1110"],
    "O": ["010", "101", "101", "101", "010"],
}
ARCH_C, R_IN, R_OUT = 22.0, 14.0, 20.5  # arco: centro z, raio interno (vao 28 studs), raio externo
ARCH_F = -34.6  # face frontal do arco
ARCH_B = ARCH_F + 9.6  # fundo do arco (inicio do tunel)
CAP = ARCH_C + 1.0  # topo dos pilares de madeira
YP = ARCH_F + 6.4  # quadro de madeira da boca
TUN_BACK = -12.0  # fundo do tunel (logo antes da face do bloco de penhasco de 50 studs)
F0 = -35.5  # frente media da rocha na base
STONE_R = 12.0  # largura da coroa de rocha cinza alem do arco (o resto vira penhasco de studs)
Y_STONE = F0 + 12.0  # fundo dos blocos de rocha (encaixam nas colunas do penhasco)
LIGHTS: list = []
_GZ: dict = {"fn": None, "cache": {}, "lz": 0.0}
_MATS: dict = {}
_PLANES: dict = {}


EXT = {  # materiais do proprio penhasco do Mapa V2 (camuflagem: mesma cor/rugosidade/studs)
    "b_dirt": "M_Barrier_DirtMain", "b_dirt_d": "M_Barrier_DirtDark", "b_dirt_l": "M_Barrier_DirtLight",
    "b_grass": "M_Barrier_GrassMain", "b_grass_s": "M_Barrier_GrassSun", "b_grass_d": "M_Barrier_GrassDark",
    "b_stone": "M_Barrier_StoneMain", "b_stone_d": "M_Barrier_StoneDark", "b_stone_l": "M_Barrier_StoneLight",
}


def mat(key):
    if key in EXT and bpy.data.materials.get(EXT[key]) is not None:
        return bpy.data.materials[EXT[key]]
    if key not in _MATS:
        hx, rough = PAL[key]
        m = kit.get_or_create_material("M_LM_" + key, hx, roughness=rough, stud_ng=NG if key in STUDS else None)
        if key in GLOW:  # sempre reaplica (material pode ja existir no .blend)
            bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is not None and "Emission Strength" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (*kit._srgb_hex_to_linear(hx), 1.0)
                bsdf.inputs["Emission Strength"].default_value = GLOW[key]
        _MATS[key] = m
    return _MATS[key]


def _uniq(axis, sign, v, jit):
    used = _PLANES.setdefault((axis, sign), set())
    nv = v
    for k in range(600):
        nv = v + sign * RNG.uniform(0.006, jit * (1.0 + k / 150))
        b = round(nv / 0.001)
        if b not in used and b - 1 not in used and b + 1 not in used:
            used.add(b)
            return nv
    return nv


def _verts_box(bm, x0, x1, y0, y1, z0, z1, idx):
    vs = [bm.verts.new(c) for c in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                     (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
    for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new(tuple(vs[i] for i in q)).material_index = idx
    return vs


class Part:
    count = 0

    def __init__(self, name):
        self.name, self.bm, self.keys, self.stack = name, bmesh.new(), [], []

    def _idx(self, key):
        if key not in self.keys:
            self.keys.append(key)
        return self.keys.index(key)

    def push(self, m):
        self.stack.append(m)

    def pop(self):
        self.stack.pop()

    def box(self, key, x0, x1, y0, y1, z0, z1, jit=0.2):
        if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        if self.stack:
            self.mbox(key, x0, x1, y0, y1, z0, z1, Matrix.Identity(4))
            return
        _verts_box(self.bm, _uniq(0, -1, x0, jit), _uniq(0, 1, x1, jit), _uniq(1, -1, y0, jit),
                   _uniq(1, 1, y1, jit), _uniq(2, -1, z0, jit), _uniq(2, 1, z1, jit), self._idx(key))

    def mbox(self, key, x0, x1, y0, y1, z0, z1, m):
        cur = Matrix.Identity(4)
        for st in self.stack:
            cur = cur @ st
        full = cur @ m
        r3 = full.to_3x3()
        if all(abs(r3[i][j] - (1.0 if i == j else 0.0)) < 1e-6 for i in range(3) for j in range(3)):
            # so translacao: volta ao registro de planos unicos (_uniq), compartilhado com as caixas alinhadas
            t = full.translation
            st, self.stack = self.stack, []
            self.box(key, x0 + t.x, x1 + t.x, y0 + t.y, y1 + t.y, z0 + t.z, z1 + t.z, jit=0.06)
            self.stack = st
            return
        # rotacionada: offset unico por caixa (passo 2.5 mm > tolerancia do qa_check, ciclo 41,
        # sempre expandindo para manter contato) evita faces coplanares entre caixas vizinhas
        Part.count += 1
        o = 0.004 + 0.0025 * (Part.count % 41)
        vs = _verts_box(self.bm, x0 - o, x1 + o, y0 - o, y1 + o, z0 - o, z1 + o, self._idx(key))
        bmesh.ops.transform(self.bm, matrix=full, verts=vs)

    def rbox(self, key, c, size, rot):
        """Caixa centrada em c, tamanho (sx, sy, sz), rotacao Euler (rad)."""
        m = Matrix.Translation(Vector(c)) @ Euler(rot).to_matrix().to_4x4()
        sx, sy, sz = size
        self.mbox(key, -sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2, m)

    def finish(self, col, anchor):
        if not self.bm.verts:
            self.bm.free()
            return None
        bmesh.ops.scale(self.bm, vec=(S, S, S), verts=self.bm.verts)
        ob = kit.finalize_bmesh_object(col, self.name, self.bm, [mat(k) for k in self.keys])
        ob.parent = anchor
        ob.matrix_parent_inverse.identity()
        ob.location = (0, 0, 0)
        return ob


def tr(x, y, z, rz=0.0, rx=0.0, ry=0.0):
    return Matrix.Translation((x, y, z)) @ Euler((rx, ry, rz)).to_matrix().to_4x4()


def gz(x, y):
    """Altura do terreno (studs locais) sob o ponto local x, y; 0 se nao houver terreno."""
    key = (round(x, 1), round(y, 1))
    if key not in _GZ["cache"]:
        fn = _GZ["fn"]
        _GZ["cache"][key] = fn(x, y) if fn else 0.0
    return _GZ["cache"][key]


@contextmanager
def grounded(p, x, y):
    """Desloca o que for desenhado dentro do bloco para a altura do terreno em (x, y)."""
    z = gz(x, y)
    p.push(tr(0.0, 0.0, z))
    _GZ["lz"] = z
    try:
        yield
    finally:
        p.pop()
        _GZ["lz"] = 0.0


def light(name, x, y, z, color, rng=16.0, bright=1.2):
    z += _GZ["lz"]
    LIGHTS.append({"name": name, "type": "PointLight", "pos": [round(x * S, 3), round(y * S, 3), round(z * S, 3)],
                   "color": "#" + PAL[color][0], "range": rng, "brightness": bright})


# ============================================================================= rocha (macico voxel)
def _hw(z, x_sign):
    pts = ((0, 62), (12, 60), (24, 56), (36, 49), (46, 41), (54, 32), (62, 22), (68, 13), (73, 5), (76, 0))
    for (za, wa), (zb, wb) in zip(pts, pts[1:]):
        if za <= z <= zb:
            w = wa + (wb - wa) * (z - za) / (zb - za)
            return w * (0.92 if x_sign < 0 else 1.0)
    return 0.0


def _in_arch(x, z, r):
    return abs(x) < r if z <= ARCH_C else math.hypot(x, z - ARCH_C) < r


def rocks(pl, pr):
    """Blocos grandes 3-5 studs inclinados para o penhasco; musgo no topo e lascas na frente.

    Metade esquerda/direita em MeshParts separados (cada um < 20k tris)."""
    g = 3.5
    blocks, cells = [], {}
    for k in range(23):
        cz = -0.5 + k * g
        for i in range(-19, 20):
            cx = i * g + RNG.uniform(-0.6, 0.6)
            hw = _hw(cz, cx) + RNG.uniform(-2.5, 1.5)
            if abs(cx) > hw or _in_arch(cx, cz, R_OUT + 0.6):
                continue
            # camuflagem: rocha cinza so numa coroa irregular em volta do arco; o resto e penhasco (cliff_shell)
            if math.hypot(cx, max(cz - ARCH_C, 0.0)) - R_OUT > STONE_R + RNG.uniform(-3.5, 3.0):
                continue
            sx, sz = g * RNG.uniform(1.05, 1.6), g * RNG.uniform(0.95, 1.45)
            near = abs(math.hypot(cx, max(cz - ARCH_C, 0.0)) - R_OUT) < 4.5
            yf = F0 + 0.1 * cz + 5.0 * (abs(cx) / max(hw, 1.0)) ** 2 + RNG.uniform(-2.2, 1.5) - (1.2 if near else 0.0)
            key = ROCKS[min(3, max(0, int(RNG.random() * 3.2 + (0.8 if cz < 9 else 0.0))))]
            if math.hypot(cx, max(cz - ARCH_C, 0.0)) - R_OUT > STONE_R - 5.0 and RNG.random() < 0.55:
                key = "b_stone" if RNG.random() < 0.6 else "b_stone_d"  # borda: pedra do proprio penhasco
            zb = cz - sz / 2 - (2.0 if k == 0 else 0.0)
            # 2-3 segmentos em profundidade com largura/altura proprias: perfil lateral quebrado
            segs, ya = [], yf
            xa, xb, zt = cx - sx / 2, cx + sx / 2, cz + sz / 2
            while True:
                yb = Y_STONE if len(segs) == 2 else min(Y_STONE, ya + RNG.uniform(3.0, 5.0))
                segs.append((xa, xb, ya, yb, zb, zt))
                if yb >= Y_STONE:
                    break
                xa, xb = xa + RNG.uniform(-1.4, 0.9), xb + RNG.uniform(-0.9, 1.4)
                zt += RNG.uniform(-2.2, 1.4)
                ya = yb - 0.4
            p = pl if cx < 0 else pr
            for sg in segs:
                p.box(key if sg is segs[0] else RNG.choice(ROCKS), *sg)
            blocks.append(segs[0])
            cells[(i, k)] = segs
    for (i, k), segs in cells.items():
        x0, x1, y0, y1, z0, z1 = segs[0]
        p = pl if (x0 + x1) < 0 else pr
        top_open = (i, k + 1) not in cells
        mk = None
        if top_open:  # musgo/grama cobrindo o topo de cada segmento exposto
            mk = "moss" if RNG.random() < 0.6 else "moss_d"
            for sx0, sx1, sy0, sy1, _sz0, sz1 in segs:
                p.box(mk, sx0 - 0.15, sx1 + 0.15, sy0 - 0.2, sy1, sz1 - 0.3, sz1 + 0.45)
        elif RNG.random() < 0.28:
            mk = "moss" if RNG.random() < 0.6 else "moss_d"
            p.box(mk, x0 - 0.15, x1 + 0.15, y0 - 0.2, y0 + RNG.uniform(1.2, 3.0), z1 - 0.3, z1 + 0.45)
        if mk:
            for _ in range(RNG.randint(1, 3)):  # gotas de musgo escorrendo
                dx = RNG.uniform(x0 + 0.3, x1 - 0.9)
                p.box(mk, dx, dx + RNG.uniform(0.5, 1.1), y0 - 0.32, y0 + 0.4, z1 - RNG.uniform(0.8, 2.2), z1)
            if top_open and z1 > 20:
                for _ in range(RNG.randint(2, 5)):  # tufos de grama
                    gx, gy = RNG.uniform(x0, x1), RNG.uniform(y0 + 0.2, min(y1 - 0.2, y0 + 6.0))  # dentro do 1o segmento
                    p.box("leaf" if RNG.random() < 0.5 else "leaf_d", gx - 0.15, gx + 0.15, gy - 0.15, gy + 0.15,
                          z1 + 0.2, z1 + RNG.uniform(1.0, 2.4), jit=0.05)
        if RNG.random() < 0.38:  # lasca de pedra saltada na frente
            cs = RNG.uniform(1.3, 2.4)
            cx, cz = RNG.uniform(x0 + cs / 2, x1 - cs / 2), RNG.uniform(z0 + cs / 2, z1 - cs / 2)
            p.box(RNG.choice(ROCKS), cx - cs / 2, cx + cs / 2, y0 - RNG.uniform(0.5, 1.1), y0 + 1.0, cz - cs / 2, cz + cs / 2)
    return blocks


def _vnoise(seed):
    """Ruido de valor 2D suave (-1..1), deterministico."""
    def h(ix, iy):
        n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1.0

    def f(x, y):
        ix, iy = math.floor(x), math.floor(y)
        fx, fy = x - ix, y - iy
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = h(ix, iy) + (h(ix + 1, iy) - h(ix, iy)) * sx
        b = h(ix, iy + 1) + (h(ix + 1, iy + 1) - h(ix, iy + 1)) * sx
        return a + (b - a) * sy
    return f


_QUAD = {
    (1, 0, 0): ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
    (-1, 0, 0): ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)),
    (0, 1, 0): ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
    (0, -1, 0): ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)),
    (0, 0, 1): ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)),
    (0, 0, -1): ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
}


def _fix_diagonals(cells, banned):
    """Fecha contatos so por aresta (geram arestas nao-manifold ao soldar os vertices)."""
    changed = True
    while changed:
        changed = False
        for c in list(cells):
            if c not in cells:
                continue
            for u, v in ((0, 1), (0, 2), (1, 2)):
                for a in (-1, 1):
                    for b in (-1, 1):
                        d = list(c)
                        d[u] += a
                        d[v] += b
                        d = tuple(d)
                        if d not in cells:
                            continue
                        b1, b2 = list(c), list(c)
                        b1[u] += a
                        b2[v] += b
                        b1, b2 = tuple(b1), tuple(b2)
                        if b1 in cells or b2 in cells:
                            continue
                        opts = sorted((b1, b2), key=lambda q: q[2])  # prefere preencher embaixo
                        add = next((q for q in opts if q not in banned), None)
                        if add is None:
                            cells.discard(d)
                        else:
                            cells.add(add)
                        changed = True


def _fill_front(mx):
    """Linha de frente do preenchimento entre a montanha da mina e os vizinhos (liga quina a quina)."""
    pts = ((-150.0, -21.0), (-104.0, -21.0), (-46.0, -27.0), (46.0, -27.0), (92.0, -24.0), (106.0, -36.0), (150.0, -40.0))
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if xa <= mx <= xb:
            return ya + (yb - ya) * (mx - xa) / (xb - xa)
    return pts[0][1] if mx < 0 else pts[-1][1]


def cliff_shell(pl, pr, pg):
    """Camuflagem: a montanha da mina vira relevo do proprio Mapa V2 — voxels de 4 studs na MESMA grade
    (e orientacao) do penhasco existente, alturas por ruido suave em patamares largos (42..82) com paredoes
    de terra, grama no topo escorrendo pela borda e afloramentos de pedra que se fundem a rocha da boca."""
    mtn = bpy.data.objects.get("SM_MapV2_Mtn_W3")
    if mtn is None:
        return
    am = Matrix.Translation(ANCHOR) @ Matrix.Rotation(math.radians(ROT_Z), 4, "Z")
    T = Matrix.Diagonal((1.0 / S, 1.0 / S, 1.0 / S, 1.0)) @ am.inverted() @ mtn.matrix_world  # grade -> studs da mina
    Ti = T.inverted()
    n1, n2, n3, n4 = _vnoise(11), _vnoise(12), _vnoise(13), _vnoise(14)

    def l_of(zm):
        return (Ti @ Vector((0.0, 0.0, zm))).z

    def hill_level(mx, my):
        r = abs(mx) / (58.0 + 7.0 * n1(my / 30.0, 7.3))
        if r > 1.0:
            return None
        yf = F0 + 4.0 + 7.0 * r * r + 3.0 * n2(mx / 14.0, 0.5)
        if abs(mx) < R_OUT + STONE_R:
            yf = max(yf, F0 + 5.0)
        if my < yf:
            return None
        # plato largo e plano na frente (paredao alto como os penhascos do mapa), lobos laterais mais
        # baixos e assimetricos, e um paredao irregular ate o plato de 82 atras
        sl = r + 0.16 * n2(mx / 15.0, my / 15.0) + (0.1 if mx < 0 else 0.0)
        if sl >= 0.88:
            return None
        d1 = 24.0 + 10.0 * n1(mx / 20.0, 1.7) + 4.0 * n3(my / 10.0, mx / 10.0)
        if my - yf > d1:
            return 82.0
        return 66.0 if sl < 0.62 else 58.0

    xs, ys = [], []
    for mx, my in ((-150, -44), (156, -44), (-150, 112), (156, 112)):
        q = Ti @ Vector((mx, my, 0.0))
        xs.append(q.x)
        ys.append(q.y)
    cols, hill = {}, {}
    for i in range(math.floor(min(xs) / 4), math.ceil(max(xs) / 4)):
        for j in range(math.floor(min(ys) / 4), math.ceil(max(ys) / 4)):
            c = T @ Vector((4 * i + 2, 4 * j + 2, 0.0))
            if not (-150.0 <= c.x <= 156.0 and -44.0 <= c.y <= 112.0):
                continue
            cols[(i, j)] = (c.x, c.y, gz(c.x, c.y))
            lv = hill_level(c.x, c.y)
            if lv is not None:
                hill[(i, j)] = lv

    def spread(src):  # distancia (em celulas, 8-vizinhanca) e valor da fonte mais proxima
        out = {q: (0, v) for q, v in src.items()}
        dq = deque(src)
        while dq:
            q = dq.popleft()
            d, v = out[q]
            if d >= 14:
                continue
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    n = (q[0] + di, q[1] + dj)
                    if n in cols and n not in out:
                        out[n] = (d + 1, v)
                        dq.append(n)
        return out

    # conexao com as montanhas vizinhas: os vaos entre a montanha da mina e os penhascos ao lado viram
    # patamares que descem da altura da montanha ate a altura de cada vizinho (encaixe no mesmo nivel)
    d_hill = spread(hill)
    d_nb = spread({q: v[2] for q, v in cols.items() if v[2] > 30.0 and q not in hill})
    target = dict(hill)
    for q, (mx, my, g) in cols.items():
        if q in hill or q not in d_hill or q not in d_nb:
            continue
        dh, hh = d_hill[q]
        dn, hn = d_nb[q]
        if dn == 0 or dh > 13 or dn > 13 or my < _fill_front(mx) + 1.5 * n2(mx / 10.0, 3.1):
            continue
        h = hh + (hn - hh) * dh / (dh + dn) + 3.0 * n1(mx / 12.0 + 9.0, my / 12.0)
        lvl = max(min(hh, hn), min(max(hh, hn), hn + 8.0 * round((h - hn) / 8.0)))
        if lvl > g + 1.0:
            target[q] = lvl
    # vales estreitos entre massas altas (ex.: faixa de 74 entre os platos de 82 e 90, dente de 50 a direita):
    # fechamento morfologico (dilata e erode) do mapa de alturas, so perto da mina e atras da linha de frente
    hmap = {q: max(v[2], target.get(q, -99.0)) for q, v in cols.items()}
    disk = [(a, b) for a in range(-5, 6) for b in range(-5, 6) if a * a + b * b <= 27]
    dil = {q: max(hmap[(q[0] + a, q[1] + b)] for a, b in disk if (q[0] + a, q[1] + b) in hmap) for q in hmap}
    clo = {q: min(dil[(q[0] + a, q[1] + b)] for a, b in disk if (q[0] + a, q[1] + b) in dil) for q in hmap}
    for q, (mx, my, g) in cols.items():
        if clo[q] <= hmap[q] + 1.0 or q not in d_hill or abs(mx) > 128.0 or my > 100.0:
            continue
        if my >= _fill_front(mx) + 1.5 * n2(mx / 10.0, 3.1):
            target[q] = clo[q]
    cells, banned, top_cells = set(), set(), []
    for (i, j), lvl in target.items():
        mx, my, g = cols[(i, j)]
        kt = round(l_of(lvl) / 4.0)
        pts = [T @ Vector((4 * i + a, 4 * j + b, 0.0)) for a, b in ((0.3, 0.3), (3.7, 0.3), (3.7, 3.7), (0.3, 3.7), (2, 2))]
        gc = l_of(g)
        if gc > 14.0:  # coluna de penhasco existente: comeca exatamente no topo dele
            klo = round(gc / 4.0)
        else:
            klo = math.floor(min(l_of(gz(q.x, q.y)) for q in pts) / 4.0) - 1
        if kt <= klo:
            continue
        arch_col = any(abs(q.x) < R_OUT + 1.5 and q.y < TUN_BACK + 3.0 for q in pts)
        for k in range(klo, kt):
            zb = (T @ Vector((0.0, 0.0, 4.0 * k))).z
            if arch_col and zb < ARCH_C + R_OUT + 1.5:
                banned.add((i, j, k))
                continue
            cells.add((i, j, k))
        top_cells.append((mx, my, (T @ Vector((0.0, 0.0, 4.0 * kt))).z))
    _fix_diagonals(cells, banned)
    col_top = {}
    for i, j, k in cells:
        col_top[(i, j)] = max(col_top.get((i, j), k), k)
    ic = round((Ti @ Vector((0.0, 0.0, 0.0))).x / 4.0)  # divide em 2 MeshParts pela grade (cada um < 20k tris)
    dirt = ("b_dirt",) * 13 + ("b_dirt_d",) * 4 + ("b_dirt_l",) * 3
    grass = ("b_grass",) * 14 + ("b_grass_s",) * 4 + ("b_grass_d",) * 2
    stone = ("b_stone",) * 6 + ("b_stone_d",) * 7  # mesma mistura da base dos penhascos existentes
    for p, own in ((pl, lambda q: q[0] < ic), (pr, lambda q: q[0] >= ic)):
        sub = {q for q in cells if own(q)}
        faces, vnorm = [], {}
        for c in sorted(sub):
            i, j, k = c
            for dn, quad in _QUAD.items():
                if (i + dn[0], j + dn[1], k + dn[2]) in sub:
                    continue
                corners = [(i + a, j + b, k + w) for a, b, w in quad]
                ctr = T @ Vector((4 * i + 2 + 2 * dn[0], 4 * j + 2 + 2 * dn[1], 4 * k + 2 + 2 * dn[2]))
                if dn[2] == 1:
                    key = RNG.choice(grass)
                elif dn[2] == -1:
                    key = "b_dirt_d"
                else:
                    depth = col_top[(i, j)] - k
                    if depth == 0 or (depth == 1 and RNG.random() < 0.3):
                        key = RNG.choice(grass)
                    elif k <= 2:  # so a faixa de pedra da base, igual aos penhascos do mapa (z local 0-12)
                        key = RNG.choice(stone)
                    else:  # paredes so de terra (sem manchas de pedra soltas)
                        key = RNG.choice(dirt)
                faces.append((corners, key))
                for q in corners:
                    vnorm.setdefault(q, set()).add(dn)
        verts = {}
        eps = 0.03  # dilata a casca: nada coplanar com o penhasco/terreno existentes (mesma grade)
        for q, ns in vnorm.items():
            off = Vector((sum(n[0] for n in ns), sum(n[1] for n in ns), sum(n[2] for n in ns))) * eps
            verts[q] = p.bm.verts.new(T @ (Vector((4 * q[0], 4 * q[1], 4 * q[2])) + off))
        for corners, key in faces:
            p.bm.faces.new([verts[q] for q in corners]).material_index = p._idx(key)
    # tufos de grama e moitas nos patamares
    for mx, my, mz in top_cells:
        if RNG.random() < 0.16:
            for _ in range(RNG.randint(2, 4)):
                gx, gy = mx + RNG.uniform(-1.1, 1.1), my + RNG.uniform(-1.1, 1.1)
                pg.box("leaf" if RNG.random() < 0.5 else "leaf_d", gx - 0.15, gx + 0.15, gy - 0.15, gy + 0.15,
                       mz - RNG.uniform(0.2, 1.4), mz + RNG.uniform(0.9, 2.0), jit=0.3)
        elif RNG.random() < 0.035 and n4(mx / 16.0, my / 16.0) > -0.2:
            bush(pg, mx, my, mz - RNG.uniform(0.0, 0.25), RNG.uniform(1.4, 2.0))


def front_at(blocks, x, z):
    ys = [b[2] for b in blocks if b[0] < x < b[1] and b[4] < z < b[5]]
    return min(ys) if ys else None


# ============================================================================= arco de pedra lavrada + tunel
def arch(p):
    for sgn in (-1, 1):
        p.box("stone_d", *sorted((sgn * (R_IN - 0.6), sgn * (R_IN + 6.8))), ARCH_F - 1.0, ARCH_B + 0.5, -1.0, 2.4)  # embasamento
        z, k = 2.2, 0
        while z < ARCH_C - 0.5:
            h = 3.6 if k % 2 == 0 else 2.9
            ow = R_IN + (6.0 if k % 2 == 0 else 4.2)  # cantaria alternada (quoins)
            p.box("stone_l" if k % 2 == 0 else "stone_m", *sorted((sgn * R_IN, sgn * ow)),
                  ARCH_F - RNG.uniform(0.0, 0.4), ARCH_B, z, min(z + h, ARCH_C))
            z += h
            k += 1
        p.box("stone_l", *sorted((sgn * (R_IN - 0.8), sgn * (R_IN + 7.0))), ARCH_F - 1.1, ARCH_B - 0.2, ARCH_C - 1.0, ARCH_C + 0.8)  # imposta
    n = 15
    for j in range(n):  # aduelas: rasterizadas em colunas de 0.75 stud
        a0, a1 = math.pi * j / n, math.pi * (j + 1) / n
        key_stone = j == n // 2
        ro = R_OUT + (2.0 if key_stone else (0.0 if j % 2 == 0 else -1.0))
        key = "stone_l" if key_stone or j % 2 == 0 else "stone_m"
        yf = ARCH_F - (1.0 if key_stone else RNG.uniform(0.0, 0.35))
        c = 0.75
        cols = {}
        for xi in range(-32, 33):
            for zi in range(0, 38):
                x, z = (xi + 0.5) * c, ARCH_C + (zi + 0.5) * c
                r, a = math.hypot(x, z - ARCH_C), math.atan2(z - ARCH_C, -x)
                if R_IN <= r <= ro and a0 <= a < a1:
                    cols.setdefault(xi, []).append(zi)
        for xi, zs in cols.items():
            zs.sort()
            run = [zs[0]]
            for zi in zs[1:] + [None]:
                if zi is not None and zi == run[-1] + 1:
                    run.append(zi)
                    continue
                p.box(key, xi * c, (xi + 1) * c, yf, ARCH_B, ARCH_C + run[0] * c, ARCH_C + (run[-1] + 1) * c, jit=0.05)
                if zi is not None:
                    run = [zi]
    # gema embutida na chave do arco
    kz = ARCH_C + R_OUT + 0.3
    p.box("gold", -2.0, 2.0, ARCH_F - 1.6, ARCH_F - 0.8, kz - 0.9, kz + 0.9, jit=0.05)
    p.box("cry_c", -1.2, 1.2, ARCH_F - 1.9, ARCH_F - 1.4, kz - 1.7, kz + 1.7, jit=0.05)
    p.box("cry_c", -1.9, 1.9, ARCH_F - 1.85, ARCH_F - 1.45, kz - 0.6, kz + 0.6, jit=0.05)
    light("Crystal_Keystone", 0, ARCH_F - 3.0, kz, "cry_c", 12.0, 0.8)


def tunnel(p):
    y0, y1 = ARCH_B - 2.0, TUN_BACK
    for seg in range(5):  # revestimento em faixas que escurecem para o fundo
        ya = y0 + seg * (y1 - y0) / 5
        yb = ya + (y1 - y0) / 5
        key = ("rock_3", "rock_4", "stone_d", "dom", "void")[seg]
        for sgn in (-1, 1):
            p.box(key, *sorted((sgn * R_IN, sgn * (R_IN + 2.5))), ya, yb, -0.6, ARCH_C)
        c = 1.0
        for xi in range(-int(R_IN) - 3, int(R_IN) + 3):
            x = xi + 0.5
            if abs(x) >= R_IN + 2.5:
                continue
            zin = ARCH_C + math.sqrt(max(R_IN**2 - x * x, 0.0)) if abs(x) < R_IN else ARCH_C
            p.box(key, xi * c, (xi + 1) * c, ya, yb, zin - 0.2, ARCH_C + R_IN + 2.6, jit=0.05)
    p.box("dirt_d", -R_IN, R_IN, y0 - 0.5, y1, -0.8, 0.25)
    p.box("void", -R_IN - 2.0, R_IN + 2.0, y1 - 0.6, y1 + 0.6, -0.8, ARCH_C + R_IN + 2.5)
    for _ in range(40):  # cascalho no chao do tunel
        x, y, s = RNG.uniform(-R_IN + 1, R_IN - 1), RNG.uniform(y0, y1 - 1), RNG.uniform(0.3, 0.8)
        if abs(x) < 4.2:
            continue  # faixa dos trilhos e do vagonete
        p.box(RNG.choice(("rock_3", "rock_4", "stone_d")), x - s, x + s, y - s, y + s, 0.0, 0.25 + s * 0.6, jit=0.05)


# ============================================================================= madeira
def frame(p, yf, depth, post_w, beam_h):
    for sgn in (-1, 1):
        p.box("timber" if depth > 2 else "wood", *sorted((sgn * (R_IN - post_w), sgn * R_IN)), yf, yf + depth, -0.5, CAP)
        p.box("wood_m", *sorted((sgn * (R_IN - post_w - 0.2), sgn * R_IN)), yf - 0.15, yf + depth + 0.15, -0.5, 1.2)  # sapata
        for t in range(4):  # mao-francesa em degraus
            bx = sgn * (R_IN - post_w - 0.9 * (t + 0.5))
            p.box("wood_m", bx - 0.6, bx + 0.6, yf + 0.25, yf + depth - 0.25, CAP - (4 - t) * 0.95, CAP - (3 - t) * 0.95, jit=0.05)
    p.box("timber" if depth > 2 else "wood", -R_IN - 1.2, R_IN + 1.2, yf - 0.1, yf + depth + 0.1, CAP, CAP + beam_h)
    for sgn in (-1, 1):  # cravos de ferro
        p.box("iron", sgn * (R_IN - post_w / 2) - 0.25, sgn * (R_IN - post_w / 2) + 0.25, yf - 0.3, yf, CAP + 0.6, CAP + 1.1, jit=0.05)


def timber(p):
    yp = YP
    frame(p, yp, 2.4, 2.4, 2.8)
    for yf in (-19.0, -11.0, -3.0, 5.0):
        if yf + 1.4 < TUN_BACK - 1.0:
            frame(p, yf, 1.4, 1.5, 1.8)
    x = -R_IN + 0.6
    while x < R_IN - 0.6:  # forro de tabuas sobre os quadros
        if RNG.random() > 0.12:
            p.box(RNG.choice(("wood", "wood_m", "timber")), x, x + 1.5, yp, TUN_BACK - 1.0, CAP + 2.0 + RNG.uniform(0.0, 0.3), CAP + 2.7)
        x += 1.75
    x, k = -R_IN + 0.4, 0
    while x < R_IN - 0.4:  # tabuado vertical tapando o topo do arco (com falhas)
        top = ARCH_C + math.sqrt(max(R_IN**2 - (x + 0.9) ** 2, 0.0)) - 0.3
        if k not in (3, 8, 11):
            p.box(RNG.choice(("wood", "wood_m", "wood_l")), x, x + 1.8, yp - 0.8, yp - 0.1, CAP + 2.6, top - RNG.uniform(0.0, 1.2))
            p.box("iron", x + 0.7, x + 1.1, yp - 1.0, yp - 0.7, CAP + 4.5, CAP + 5.0, jit=0.05)
        x += 1.95
        k += 1
    p.rbox("wood_l", (7.6, yp - 0.95, CAP + 3.4), (1.7, 0.6, 5.5), (0, math.radians(24), 0))  # tabua solta pendurada
    # tabuas atravessadas (barricada quebrada) na metade esquerda
    p.rbox("wood_l", (-7.4, yp - 1.6, 11.0), (14.5, 0.6, 1.6), (0, math.radians(-38), 0))
    p.rbox("wood_m", (-8.0, yp - 2.2, 6.0), (8.5, 0.6, 1.5), (0, math.radians(27), 0))
    # suportes da placa e vigas de balanco entrando na rocha
    for sgn in (-1, 1):
        p.box("timber", sgn * 13.0 - 0.9, sgn * 13.0 + 0.9, ARCH_F - 2.6, ARCH_F - 0.8, 41.0, 63.0)
        for z in (49.0, 57.0):
            p.box("wood", sgn * 13.0 - 0.7, sgn * 13.0 + 0.7, ARCH_F - 2.2, ARCH_F + 12.0, z, z + 1.3)


def scaffold(p):
    """Andaime com escadas e guincho no lado direito da fachada."""
    xs, ys = (33.0, 45.0), (-44.0, -38.5)
    for x in xs:
        for y in ys:
            p.box("wood", x - 0.55, x + 0.55, y - 0.55, y + 0.55, -0.5, 28.0)
    for z in (12.0, 24.0):
        x = xs[0] - 0.7
        while x < xs[1] + 0.7:
            if RNG.random() > 0.1:
                p.box(RNG.choice(("wood_m", "wood_l")), x, x + 1.3, ys[0] - 0.9, ys[1] + 0.9, z - 0.45 - RNG.uniform(0, 0.15), z)
            x += 1.45
        for y in ys:
            p.box("wood_m", xs[0] - 0.9, xs[1] + 0.9, y - 0.5, y + 0.5, z - 1.4, z - 0.45)
    p.box("wood_l", xs[0] - 0.6, xs[1] + 0.6, ys[0] - 0.35, ys[0] + 0.35, 27.2, 27.9)  # guarda-corpo
    p.box("wood_l", xs[0] - 0.6, xs[1] + 0.6, ys[0] - 0.35, ys[0] + 0.35, 25.6, 26.1)
    for z0, z1 in ((0.0, 12.0), (12.0, 24.0)):  # contraventamento em X na frente
        ang = math.atan2(z1 - z0, xs[1] - xs[0])
        L = math.hypot(z1 - z0, xs[1] - xs[0]) - 1.0
        p.rbox("wood_m", ((xs[0] + xs[1]) / 2, ys[0] - 0.75, (z0 + z1) / 2), (L, 0.4, 0.7), (0, -ang, 0))
        if z0 == 0.0:
            p.rbox("wood_m", ((xs[0] + xs[1]) / 2, ys[0] - 0.95, (z0 + z1) / 2), (L, 0.4, 0.7), (0, ang, 0))
    for lx, z0, z1 in ((36.5, 0.0, 12.0), (41.5, 12.0, 24.0)):  # escadas de mao
        lean = math.radians(10)
        p.push(tr(lx, ys[0] - 1.6 - (z1 - z0) * 0.18, z0, rx=-lean))
        for sx in (-1.0, 1.0):
            p.box("wood_l", sx - 0.25, sx + 0.25, -0.25, 0.25, 0.0, z1 - z0 + 1.2)
        r = 1.0
        while r < z1 - z0:
            p.box("wood_m", -1.0, 1.0, -0.18, 0.18, r, r + 0.3)
            r += 1.25
        p.pop()
    # guincho: viga em balanco, carretel, corda e balde
    cx = 39.0
    p.box("timber", cx - 0.6, cx + 0.6, -51.0, -37.5, 28.0, 29.4)
    p.rbox("wood", (cx, -46.0, 27.3), (0.8, 0.8, 5.5), (math.radians(-38), 0, 0))  # escora
    p.box("iron", cx - 0.7, cx + 0.7, -51.2, -50.0, 27.0, 28.0)  # roldana
    p.box("bone_d", cx - 0.2, cx + 0.2, -50.8, -50.4, 14.6, 27.0)  # corda
    p.box("wood_m", cx - 1.4, cx + 1.4, -52.0, -49.2, 11.8, 14.6)  # balde
    p.box("iron", cx - 1.5, cx + 1.5, -52.1, -49.1, 13.4, 13.9)
    p.box("rock_3", cx - 1.1, cx + 1.1, -51.7, -49.5, 14.4, 15.2)
    for sgn in (-1, 1):
        p.box("wood", cx + sgn * 2.2 - 0.3, cx + sgn * 2.2 + 0.3, -40.6, -39.6, 24.0, 26.6)
    p.rbox("wood_l", (cx, -40.1, 26.0), (4.6, 1.6, 1.6), (0, 0, 0))  # carretel
    p.rbox("iron", (cx + 2.35, -40.1, 26.0), (0.4, 0.4, 2.2), (math.radians(30), 0, 0))  # manivela


# ============================================================================= placa "MINE"
def sign(p):
    p.push(tr(0.0, ARCH_F - 5.0, 46.0, ry=math.radians(-4.0), rx=math.radians(-8.0)))  # torta e inclinada
    rows = ((0.0, 4.4, "wood_l"), (4.4, 8.8, "wood_m"), (8.8, 13.2, "wood_l"))
    for z0, z1, key in rows:
        p.box(key, -18.5, 18.5, 0.0, 0.9, z0, z1)
    p.box("wood", -19.4, 19.4, -0.3, 0.6, -0.7, 0.5)
    p.box("wood", -19.4, 19.4, -0.3, 0.6, 12.7, 13.9)
    for sx in (-1, 1):
        p.box("wood", sx * 19.4 - (0.0 if sx < 0 else 1.2), sx * 19.4 + (1.2 if sx < 0 else 0.0), -0.3, 0.6, -0.7, 13.9)
        for z in (2.2, 6.6, 11.0):
            p.box("iron", sx * 17.4 - 0.3, sx * 17.4 + 0.3, -0.45, 0.0, z - 0.3, z + 0.3)
    px, txt = 1.75, "MINE"
    widths = [len(FONT[c][0]) for c in txt]
    u = -(sum(widths) + len(txt) - 1) * px / 2
    for ch in txt:
        for r, row in enumerate(FONT[ch]):
            for k, v in enumerate(row):
                if v == "1":
                    x0, z0 = u + k * px, 2.0 + (4 - r) * px
                    p.box("iron", x0 - 0.12, x0 + px + 0.12, -0.35, 0.05, z0 - 0.12, z0 + px - 0.12)  # sombra
                    p.box("gold", x0, x0 + px, -0.6, -0.2, z0, z0 + px)
        u += (len(FONT[ch][0]) + 1) * px
    p.pop()


def word(p, txt, px, x0, y, z0, key):
    for ch in txt:
        for r, row in enumerate(FONT[ch]):
            for k, v in enumerate(row):
                if v == "1":
                    p.box(key, x0 + k * px, x0 + (k + 1) * px, y - 0.25, y, z0 + (4 - r) * px, z0 + (5 - r) * px, jit=0.02)
        x0 += (len(FONT[ch][0]) + 1) * px


# ============================================================================= trilhos e vagonetes
def rail_path():
    n0 = int((TUN_BACK - 1.0 + 47.0) / 2.0) + 1
    pts = [(0.0, TUN_BACK - 1.0 - 2.0 * i) for i in range(n0)]  # reto ate y~-47
    cx, cy, r = 28.0, pts[-1][1], 28.0
    for k in range(1, 17):
        a = math.pi + math.radians(40) * k / 16
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rails(p):
    pts = rail_path()
    raw = [0.25 if y > ARCH_B - 2.0 else gz(x, y) + 0.12 for x, y in pts]
    zs = []  # media movel: degrau de 2 studs do terreno vira rampa suave
    for i in range(len(pts)):
        if pts[i][1] > ARCH_B - 2.0:
            zs.append(raw[i])
            continue
        win = [raw[j] for j in range(max(0, i - 4), min(len(raw), i + 5)) if pts[j][1] <= ARCH_B - 2.0]
        zs.append(sum(win) / len(win))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        yaw = math.atan2(dy, dx) - math.pi / 2
        pitch = math.atan2(zs[i + 1] - zs[i], L)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        nx, ny = -dy / L, dx / L
        z = (zs[i] + zs[i + 1]) / 2
        for off in (-2.1, 2.1):
            p.rbox("rail", (mx + nx * off, my + ny * off, z + 0.75), (0.5, L + 0.12, 0.55), (pitch, 0, yaw))
            p.rbox("iron", (mx + nx * off, my + ny * off, z + 0.4), (0.9, L + 0.1, 0.2), (pitch, 0, yaw))
        if RNG.random() > 0.1:  # dormente (alguns faltando / tortos)
            p.rbox(RNG.choice(("wood", "wood_m", "timber")), (a[0], a[1], zs[i] + 0.115),
                   (6.4, 1.0, 0.53), (pitch, 0, yaw + RNG.uniform(-0.08, 0.08)))
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    yaw = math.atan2(by - ay, bx - ax) - math.pi / 2
    p.push(tr(bx, by, zs[-1] - 0.12, rz=yaw))  # para-choque de fim de linha
    for sx in (-2.4, 2.4):
        p.box("timber", sx - 0.6, sx + 0.6, -1.6, -0.4, -0.3, 3.4)
        p.rbox("wood", (sx, 0.6, 1.4), (0.7, 0.7, 3.8), (math.radians(-40), 0, 0))
    p.box("wood_l", -3.6, 3.6, -2.0, -1.0, 2.0, 3.4)
    p.box("tred", -3.0, -1.0, -2.25, -1.95, 2.2, 3.2)
    p.box("yellow", -1.0, 1.0, -2.25, -1.95, 2.2, 3.2)
    p.box("tred", 1.0, 3.0, -2.25, -1.95, 2.2, 3.2)
    p.pop()


def ore(p, x, y, z, n, spread, hgt, gems=("cry_g", "cry_c", "cry_p", "gold")):
    for _ in range(n):
        a, d = RNG.uniform(0, math.tau), RNG.random() ** 0.7 * spread
        s = RNG.uniform(0.5, 1.0)
        h = hgt * (1.0 - d / (spread + 0.1))
        ox, oy = x + math.cos(a) * d, y + math.sin(a) * d
        p.box(RNG.choice(ROCKS), ox - s, ox + s, oy - s, oy + s, z - 0.3, z + max(h, 0.4) + s * 0.4, jit=0.05)
    for _ in range(max(2, n // 4)):
        a, d = RNG.uniform(0, math.tau), RNG.random() * spread * 0.7
        L = RNG.uniform(1.0, 2.2)
        gx, gy = x + math.cos(a) * d, y + math.sin(a) * d
        tilt = (RNG.uniform(-0.5, 0.5), RNG.uniform(-0.5, 0.5), RNG.uniform(0, 3))
        p.rbox(RNG.choice(gems), (gx, gy, z + hgt * 0.45 + L * 0.3), (0.6, 0.6, L + hgt * 0.5), tilt)  # cravada no monte


def cart(p, m, fill=True):
    p.push(m)
    p.box("iron", -2.0, 2.0, -3.0, 3.0, 1.1, 1.6)
    for sx in (-1, 1):
        for k, key in enumerate(("wood", "wood_m", "wood")):
            p.box(key, *sorted((sx * 2.3, sx * 1.9)), -3.0, 3.0, 1.6 + k * 1.0, 2.6 + k * 1.0)
    for sy in (-1, 1):
        for k, key in enumerate(("wood_m", "wood", "wood_m")):
            p.box(key, -1.9, 1.9, *sorted((sy * 3.0, sy * 2.6)), 1.6 + k * 1.0, 2.6 + k * 1.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box("iron", *sorted((sx * 2.45, sx * 1.75)), *sorted((sy * 3.15, sy * 2.45)), 1.0, 4.85)
            p.box("rust", *sorted((sx * 2.75, sx * 2.25)), sy * 1.9 - 0.75, sy * 1.9 + 0.75, 0.05, 1.55)
            p.box("iron", *sorted((sx * 2.85, sx * 2.65)), sy * 1.9 - 0.25, sy * 1.9 + 0.25, 0.55, 1.05)
    p.box("iron", -2.5, 2.5, -3.2, -2.9, 4.4, 4.85)
    p.box("iron", -2.5, 2.5, 2.9, 3.2, 4.4, 4.85)
    if fill:
        for _ in range(12):
            x, y, s = RNG.uniform(-1.4, 1.4), RNG.uniform(-2.3, 2.3), RNG.uniform(0.5, 0.85)
            p.box(RNG.choice(ROCKS), x - s, x + s, y - s, y + s, 3.6, 4.6 + RNG.uniform(0.0, 0.9))
        for _ in range(4):
            x, y = RNG.uniform(-1.2, 1.2), RNG.uniform(-2.0, 2.0)
            p.rbox(RNG.choice(("cry_g", "cry_c", "cry_p")), (x, y, 5.6), (0.6, 0.6, 1.8),
                   (RNG.uniform(-0.4, 0.4), RNG.uniform(-0.4, 0.4), RNG.uniform(0, 3)))
    p.pop()


# ============================================================================= props
def barrel(p, x, y, z=0.0, h=3.4, m=None):
    p.push(m or tr(x, y, z))
    p.box("wood_m", -1.4, 1.4, -1.0, 1.0, 0.0, h)
    p.box("wood", -1.0, 1.0, -1.4, 1.4, 0.0, h)
    for zb in (0.5, h - 0.9):
        p.box("iron", -1.55, 1.55, -1.12, 1.12, zb, zb + 0.4)
        p.box("iron", -1.12, 1.12, -1.55, 1.55, zb + 0.02, zb + 0.42)
    p.box("wood_l", -1.1, 1.1, -1.1, 1.1, h - 0.05, h + 0.12)
    p.pop()


def crate(p, x, y, z=0.0, s=3.0, rz=0.0):
    p.push(tr(x, y, z, rz=rz))
    h = s / 2
    p.box("wood_l", -h + 0.2, h - 0.2, -h + 0.2, h - 0.2, 0.05, s - 0.05)
    e = 0.45
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box("wood", *sorted((sx * h, sx * (h - e))), *sorted((sy * h, sy * (h - e))), 0.0, s)
    for zz in (0.0, s - e):
        for sy in (-1, 1):
            p.box("wood_m", -h + e, h - e, *sorted((sy * h, sy * (h - e))), zz, zz + e)
        for sx in (-1, 1):
            p.box("wood_m", *sorted((sx * h, sx * (h - e))), -h + e, h - e, zz, zz + e)
    p.rbox("wood_m", (0, -h - 0.05, h), (s * 1.25, 0.3, 0.5), (0, math.radians(45), 0))
    p.pop()


def tnt(p, x, y, z):
    p.push(tr(x, y, z, rz=0.3))
    for k, ox in enumerate((-0.75, 0.0, 0.75)):
        p.box("tred", ox - 0.35, ox + 0.35, -0.35, 0.35, 0.0, 2.2 + 0.05 * k)
    p.box("bone_d", -1.2, 1.2, -0.42, 0.42, 0.7, 1.1)
    p.box("bone_d", -1.2, 1.2, -0.42, 0.42, 1.5, 1.9)
    p.rbox("iron", (0.2, 0.0, 2.6), (0.15, 0.15, 1.0), (0.5, 0.3, 0))
    p.pop()


def pickaxe(p, x, y, rz, lean):
    p.push(tr(x, y, 0.0, rz=rz) @ Euler((lean, 0, 0)).to_matrix().to_4x4())
    p.box("wood_l", -0.22, 0.22, -0.22, 0.22, 0.0, 4.6)
    p.box("iron", -0.4, 0.4, -0.4, 0.4, 4.0, 4.9)
    for sx in (-1, 1):
        p.rbox("iron", (sx * 1.1, 0.0, 4.6), (1.6, 0.45, 0.5), (0, sx * 0.25, 0))
        p.rbox("rail", (sx * 2.0, 0.0, 4.25), (0.7, 0.35, 0.4), (0, sx * 0.6, 0))
    p.pop()


def shovel(p, x, y, z, rz):
    p.push(tr(x, y, z, rz=rz, rx=0.25))
    p.box("wood_l", -0.2, 0.2, -0.2, 0.2, 0.0, 4.4)
    p.box("wood", -0.6, 0.6, -0.2, 0.2, 4.4, 4.75)
    p.box("rail", -0.8, 0.8, -0.12, 0.12, -1.8, 0.1)
    p.pop()


def torch(p, x, y, z, tilt_x=0.0, name="Torch"):
    p.box("iron", x - 0.6, x + 0.6, y - 0.3, y + 1.6, z - 0.5, z)
    p.box("iron", x - 0.7, x + 0.7, y - 0.7, y + 0.1, z - 0.6, z + 0.4)
    p.rbox("wood_l", (x, y - 0.3, z + 1.1), (0.55, 0.55, 3.0), (tilt_x, 0, 0))
    fz = z + 2.6
    p.box("flame", x - 0.6, x + 0.6, y - 1.2, y - 0.0, fz, fz + 1.2, jit=0.05)
    p.box("flame_y", x - 0.35, x + 0.35, y - 1.0, y - 0.25, fz + 0.9, fz + 2.0, jit=0.05)
    p.box("lamp", x - 0.2, x + 0.2, y - 0.85, y - 0.4, fz + 1.8, fz + 2.5, jit=0.05)
    light(name, x, y - 1.5, fz + 1.2, "flame", 20.0, 1.6)


def brazier(p, x, y, name):
    p.box("stone_d", x - 1.8, x + 1.8, y - 1.8, y + 1.8, -0.5, 1.0)
    p.box("stone_l", x - 1.0, x + 1.0, y - 1.0, y + 1.0, 1.0, 4.0)
    p.box("stone_m", x - 1.4, x + 1.4, y - 1.4, y + 1.4, 3.6, 4.2)
    p.box("iron", x - 1.8, x + 1.8, y - 1.8, y + 1.8, 4.2, 5.3)
    p.box("rust", x - 1.95, x + 1.95, y - 1.95, y + 1.95, 5.0, 5.5)
    p.box("timber", x - 1.4, x + 1.4, y - 1.4, y + 1.4, 5.2, 5.7)
    for k in range(6):
        fx, fy = x + RNG.uniform(-0.9, 0.9), y + RNG.uniform(-0.9, 0.9)
        s, h = RNG.uniform(0.4, 0.7), RNG.uniform(1.2, 2.8)
        p.box("flame" if k % 2 else "flame_y", fx - s, fx + s, fy - s, fy + s, 5.3, 5.3 + h, jit=0.05)
    p.box("lamp", x - 0.4, x + 0.4, y - 0.4, y + 0.4, 5.6, 7.9, jit=0.05)
    light(name, x, y, 8.0, "flame", 26.0, 2.0)


def lantern(p, x, y, z, name):
    """Lanterna pendurada (topo da corrente em z)."""
    p.box("iron", x - 0.12, x + 0.12, y - 0.12, y + 0.12, z - 1.6, z)
    p.box("iron", x - 0.75, x + 0.75, y - 0.75, y + 0.75, z - 2.0, z - 1.6)
    p.box("lamp", x - 0.5, x + 0.5, y - 0.5, y + 0.5, z - 3.3, z - 2.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.box("iron", x + sx * 0.6 - 0.12, x + sx * 0.6 + 0.12, y + sy * 0.6 - 0.12, y + sy * 0.6 + 0.12, z - 3.4, z - 1.9, jit=0.05)
    p.box("iron", x - 0.75, x + 0.75, y - 0.75, y + 0.75, z - 3.7, z - 3.3)
    light(name, x, y, z - 2.7, "lamp", 18.0, 1.0)


def lamp_post(p, x, y, arm, name):
    p.box("timber", x - 0.5, x + 0.5, y - 0.5, y + 0.5, -0.6, 10.0)
    p.box("wood", x - 0.8, x + 0.8, y - 0.8, y + 0.8, -0.6, 0.8)
    ax = x + arm
    p.box("wood", min(x, ax) - 0.4, max(x, ax) + 0.4, y - 0.35, y + 0.35, 9.0, 9.7)
    p.rbox("wood_m", (x + arm * 0.45, y, 8.0), (0.35, 0.35, 2.6), (0, -math.copysign(0.75, arm), 0))
    lantern(p, ax, y, 9.0, name)


def sawhorse(p, m):
    p.push(m)
    for sx in (-1.6, 1.6):
        for sy in (-1, 1):
            p.rbox("wood", (sx, sy * 0.55, 1.3), (0.35, 0.35, 2.9), (sy * 0.35, 0, 0))
    p.box("wood_m", -2.0, 2.0, -0.35, 0.35, 2.5, 3.0)
    p.pop()


def striped_plank(p, m, length, w=1.0):
    p.push(m)
    x, k = -length / 2, 0
    while x < length / 2 - 0.01:
        p.box("yellow" if k % 2 == 0 else "iron", x, min(x + 1.0, length / 2), -0.15, 0.15, 0.0, w, jit=0.02)
        x += 1.0
        k += 1
    p.pop()


def warning_sign(p, x, y):
    p.box("timber", x - 0.4, x + 0.4, y - 0.4, y + 0.4, -0.5, 6.4)
    p.push(tr(x, y - 0.5, 3.3, ry=math.radians(-6)))
    p.box("wood_l", -5.0, 5.0, -0.2, 0.2, 0.0, 3.6)
    p.box("tred", -5.0, 5.0, -0.35, -0.15, 3.0, 3.6)
    p.box("tred", -5.0, 5.0, -0.35, -0.15, 0.0, 0.6)
    txt, px = "DANGER", 0.34  # texto no mesmo frame da tabua (acompanha a inclinacao)
    wdt = (sum(len(FONT[c][0]) for c in txt) + len(txt) - 1) * px
    word(p, txt, px, -wdt / 2, -0.2, 1.8 - 2.5 * px, "iron")
    p.pop()


def crystals(p, x, y, z, n, fam):
    tips = {"cry_c": "ice", "cry_p": "flower_p", "cry_g": "flower_y"}
    for _ in range(n):
        L, w = RNG.uniform(2.0, 5.0), RNG.uniform(0.7, 1.2)
        rx, ry, rz = RNG.uniform(0.35, 0.95), RNG.uniform(-0.45, 0.45), RNG.uniform(-0.3, 0.3)
        rot = Euler((rx, ry, rz)).to_matrix()
        base = Vector((x + RNG.uniform(-1.2, 1.2), y + 1.0, z + RNG.uniform(-1.2, 1.2)))
        p.rbox(fam, base + rot @ Vector((0, 0, L / 2)), (w, w, L), (rx, ry, rz))
        p.rbox(tips[fam], base + rot @ Vector((0, 0, L + 0.25)), (w * 0.55, w * 0.55, 0.9), (rx, ry, rz))
    light(f"Crystal_{fam}_{len(LIGHTS)}", x, y - 3.0, z + 1.5, fam, 12.0, 0.7)


def bush(p, x, y, z, r):
    tops = []
    for _ in range(7):
        ox, oy, s = RNG.uniform(-r, r) * 0.6, RNG.uniform(-r, r) * 0.6, RNG.uniform(0.6, 1.0) * r * 0.6
        p.box("leaf" if RNG.random() < 0.6 else "leaf_d", x + ox - s, x + ox + s, y + oy - s, y + oy + s,
              z - RNG.uniform(0.3, 1.0), z + s * 1.6, jit=0.25)  # base enterrada em profundidade variada
        tops.append((x + ox, y + oy, z + s * 1.6))
    for fx, fy, ft in RNG.sample(tops, 3):  # flores apoiadas no topo de um bloco
        p.box(RNG.choice(("flower_y", "flower_p", "white")), fx - 0.25, fx + 0.25, fy - 0.25, fy + 0.25,
              ft - 0.2, ft + 0.4, jit=0.05)


def vine(p, x, y, ztop, length, blocks=None):
    z, k = ztop, 0
    while z > ztop - length:
        if blocks is not None:  # acompanha a face da rocha; para onde nao ha rocha atras
            yf = front_at(blocks, x, z - 0.6)
            if yf is None:
                break
            y = yf - 0.1
        dx = 0.25 if k % 2 else -0.25
        p.box("leaf_d", x + dx - 0.3, x + dx + 0.3, y - 0.3, y + 0.3, z - 1.3, z + 0.05, jit=0.12)
        if RNG.random() < 0.6:
            sx = 1 if RNG.random() < 0.5 else -1
            la, lb = x + dx + sx * 0.2, x + dx + sx * 1.0  # folha lateral sempre encostada no caule
            p.box("leaf", min(la, lb), max(la, lb), y - 0.5, y + 0.1, z - 1.0, z - 0.4, jit=0.12)
        z -= 1.25
        k += 1


def props(p, blocks):
    for sgn in (-1, 1):
        torch(p, sgn * (R_IN + 2.7), ARCH_F - 0.4, 12.0, tilt_x=0.2, name=f"Torch_{'L' if sgn < 0 else 'R'}")
        with grounded(p, sgn * 25.0, -50.0):
            brazier(p, sgn * 25.0, -50.0, f"Brazier_{'L' if sgn < 0 else 'R'}")
    for k, y in enumerate(y for y in (-19.6, -11.6, -3.6, 4.4) if y < TUN_BACK - 1.0):
        lantern(p, 0.0, y, CAP, f"Lantern_Tunnel_{k + 1}")
    with grounded(p, -14.0, -68.0):
        lamp_post(p, -14.0, -68.0, 2.6, "LampPost_L")
    with grounded(p, 18.0, -80.0):
        lamp_post(p, 18.0, -80.0, -2.6, "LampPost_R")
    # barris (um tombado), caixotes, TNT e ferramentas
    with grounded(p, -27.5, -41.5):
        barrel(p, -27.5, -41.5)
    with grounded(p, -31.0, -40.0):
        barrel(p, -31.0, -40.0)
    with grounded(p, -29.2, -40.6):
        barrel(p, -29.2, -40.6, z=3.45)
    with grounded(p, -23.0, -45.5):
        barrel(p, 0, 0, m=tr(-23.0, -45.5, 1.4, rz=0.5, rx=math.pi / 2))
    with grounded(p, 22.5, -44.5):
        crate(p, 22.5, -44.5, rz=0.1)
    with grounded(p, 25.8, -43.8):
        crate(p, 25.8, -43.8, rz=-0.08)
    with grounded(p, 24.0, -44.3):
        crate(p, 24.0, -44.3, z=3.0, s=2.6, rz=0.35)
    with grounded(p, 24.0, -44.3):
        tnt(p, 24.0, -44.3, 5.6)
    with grounded(p, -25.3, -43.4):
        pickaxe(p, -25.3, -43.4, 0.2, -0.32)
    with grounded(p, 20.6, -46.6):
        pickaxe(p, 20.6, -46.6, 2.4, 0.3)
    # vagonete dentro do tunel (cheio) e um descarrilado tombado perto do para-choque
    cart(p, tr(0.0, -18.5, 0.25))  # no piso do tunel
    with grounded(p, 15.5, -66.0):
        cart(p, tr(15.5, -66.0, 2.75, rz=0.6) @ Euler((0, math.radians(95), 0)).to_matrix().to_4x4(), fill=False)
    with grounded(p, 19.5, -68.5):
        ore(p, 19.5, -68.5, 0.0, 22, 3.2, 1.6)
    with grounded(p, -17.0, -56.0):
        ore(p, -17.0, -56.0, 0.0, 26, 3.6, 2.6)
    with grounded(p, -16.6, -55.4):
        shovel(p, -16.6, -55.4, 0.2, 0.5)
    # barricada derrubada na frente da boca
    with grounded(p, -10.0, -33.0):
        sawhorse(p, tr(-10.0, -33.0, 0.0, rz=0.1))
    with grounded(p, 3.5, -35.0):
        sawhorse(p, tr(3.5, -35.0, 0.55, rz=1.1) @ Euler((0, math.radians(90), 0)).to_matrix().to_4x4())
    with grounded(p, -4.8, -33.5):
        striped_plank(p, tr(-4.8, -33.5, 1.6, rz=0.15, ry=math.radians(18)), 11.0)
    with grounded(p, -13.0, -49.5):
        warning_sign(p, -13.0, -49.5)
    # cristais crescendo na rocha em volta do arco
    for x, z, fam in ((-27.0, 30.0, "cry_c"), (29.0, 41.0, "cry_p"), (-38.0, 11.0, "cry_p"), (41.0, 34.0, "cry_c"),
                      (-21.0, 51.0, "cry_g"), (19.0, 56.0, "cry_c"), (-44.0, 38.0, "cry_g"), (50.0, 10.0, "cry_g"),
                      (-52.0, 22.0, "cry_c")):
        yf = front_at(blocks, x, z)
        if yf is not None:
            crystals(p, x, yf, z, RNG.randint(3, 5), fam)


def greenery(p, blocks):
    for _ in range(12):  # cipos pendurados no arco e na rocha
        x = RNG.uniform(-R_OUT + 1.0, R_OUT - 1.0)
        if abs(x) < 3.5:
            continue
        ztop = ARCH_C + math.sqrt(max((R_OUT - 1.4) ** 2 - x * x, 0.0))
        vine(p, x, ARCH_F - 0.2, ztop, RNG.uniform(3.0, 8.0))
    for x in (-35.0, -29.0, 27.0, 31.5, 48.0, -41.0, -55.0, 57.0):
        z = RNG.uniform(14, 34)
        yf = front_at(blocks, x, z)
        if yf is not None:
            vine(p, x, yf - 0.1, z, RNG.uniform(5.0, 12.0), blocks)
    for x, y, r in ((-37.0, -38.0, 2.8), (-18.0, -38.5, 1.9), (17.0, -38.0, 1.9), (31.0, -47.0, 2.4),
                    (50.0, -37.0, 3.0), (-46.0, -34.0, 2.6), (9.0, -50.0, 1.4), (-7.0, -60.0, 1.5),
                    (-57.0, -31.0, 2.8), (61.0, -32.0, 2.6)):
        with grounded(p, x, y):
            bush(p, x, y, 0.0, r)
    for _ in range(60):  # entulho na base
        x = RNG.uniform(-56, 62)
        if abs(x) < 15:
            continue
        y, s = RNG.uniform(-46, -35), RNG.uniform(0.5, 1.7)
        with grounded(p, x, y):
            p.box(RNG.choice(ROCKS), x - s, x + s, y - s, y + s, -2.6, s * RNG.uniform(0.8, 1.6), jit=0.05)


def collision(p):
    """Proxy invisivel simples (CanCollide no Studio); a malha visual fica CanCollide=false."""
    p.box("void", -54.0, -R_IN + 0.4, -34.0, 14.0, -1.0, 52.0)
    p.box("void", R_IN - 0.4, 60.0, -34.0, 14.0, -1.0, 52.0)
    p.box("void", -22.0, 22.0, -34.0, 14.0, ARCH_C + R_IN - 1.0, 70.0)
    p.box("void", -R_IN, R_IN, TUN_BACK - 0.6, 14.0, -1.0, ARCH_C + R_IN)


# ============================================================================= caminho de cascalho
def _ground(dg, x, y):
    sc = bpy.context.scene
    o = Vector((x, y, 400.0))
    for _ in range(10):
        hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, Vector((0, 0, -1)))
        if not hit:
            return None, None
        if ob.name.startswith("SM_MapV2_Terrain") or ob.name.startswith("SM_MapV2_Mtn_"):
            return loc.z, ob
        if "_Path" in ob.name or "FountainPlaza" in ob.name:
            return loc.z, ob
        o = loc - Vector((0, 0, 0.01))
    return None, None


def gravel(col, anchor):
    gp = gravel_paths
    dg = bpy.context.evaluated_depsgraph_get()
    mw = anchor.matrix_world
    inv = mw.inverted()
    owned, terrain_z = set(), {}
    cells = set()
    ci, cj = int(ANCHOR[0] // gp.CELL), int(ANCHOR[1] // gp.CELL)
    grid = [(i, j) for i in range(ci - 80, ci + 80) for j in range(cj - 80, cj + 80)]
    for i, j in grid:
        cx, cy = gp.centre(i, j)
        lp = inv @ Vector((cx, cy, ANCHOR[2]))
        lx, ly = lp.x / S, lp.y / S  # S aplicado na malha, nao na ancora
        if not (-74.0 <= ly <= ARCH_F + 6.0):
            continue
        t = (ly + 74.0) / (ARCH_F + 80.0)
        half = 13.0 + 24.0 * math.sin(min(t * 1.3, 1.0) * math.pi / 2) - (6.0 if t > 0.93 else 0.0)
        if abs(lx) < half:
            cells.add((i, j))
    foot = mw @ Vector((0.0, -73.0 * S, 0.0))
    dx, dy = FOUNTAIN[0] - foot.x, FOUNTAIN[1] - foot.y
    d = math.hypot(dx, dy)
    end = (FOUNTAIN[0] - dx / d * (PLAZA_IN + 3.0), FOUNTAIN[1] - dy / d * (PLAZA_IN + 3.0))
    apron = set(cells)
    cells |= gp.path_cells((foot.x, foot.y), end, seed=97, owned=apron)
    keep = set()
    for c in cells:
        z, ob = _ground(dg, *gp.centre(*c))
        if z is None:
            continue
        if "_Path" in ob.name or "FountainPlaza" in ob.name:
            owned.add(c)  # ja existe cascalho de outro caminho aqui
            continue
        terrain_z[c] = z
        keep.add(c)
    blocked = set()  # boca do tunel e base da rocha: sem tufos de grama na borda
    for i, j in grid:
        cx, cy = gp.centre(i, j)
        lp = inv @ Vector((cx, cy, ANCHOR[2]))
        if lp.y / S > ARCH_F + 4.0 and abs(lp.x / S) < 65.0:
            blocked.add((i, j))
    ground = lambda x, y: _ground(dg, x, y)[0]  # noqa: E731
    allc = keep | owned | blocked
    # dois MeshParts (patio + caminho) para ficar abaixo do teto de 20k tris cada
    return [gp.build(col, kit, "SM_MapV2_Mine_Apron", keep & apron, ground, allc, 97),
            gp.build(col, kit, "SM_MapV2_Mine_Path", keep - apron, ground, allc, 98)]


# ============================================================================= principal
def ensure_col(name, parent):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in [ch.name for ch in parent.children]:
        parent.children.link(c)
    return c


def build():
    root = bpy.data.collections["COL_Map_V2_Landmarks"]
    col = ensure_col("COL_Map_V2_LM_Mine", root)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    _PLANES.clear()
    LIGHTS.clear()
    Part.count = 0
    RNG.seed(23)
    anchor = bpy.data.objects.new("LM_Mine_MapAnchor", None)
    anchor.empty_display_type = "ARROWS"
    anchor.empty_display_size = 6
    anchor.location = ANCHOR
    anchor.rotation_euler = (0, 0, math.radians(ROT_Z))
    col.objects.link(anchor)
    bpy.context.view_layer.update()

    mw0 = anchor.matrix_world.copy()
    dg0 = bpy.context.evaluated_depsgraph_get()
    _GZ["cache"].clear()

    def _gz(x, y):
        w = mw0 @ Vector((x * S, y * S, 0.0))
        z, _ob = _ground(dg0, w.x, w.y)
        return 0.0 if z is None else (z - ANCHOR[2]) / S

    _GZ["fn"] = _gz
    parts = {k: Part(f"SM_MapV2_Mine_{k}") for k in ("RocksL", "RocksR", "CliffL", "CliffR", "Portal", "Timber", "Sign", "Rails", "Props", "Greenery", "Collision")}
    blocks = rocks(parts["RocksL"], parts["RocksR"])
    stages = (
        lambda: cliff_shell(parts["CliffL"], parts["CliffR"], parts["Greenery"]),
        lambda: arch(parts["Portal"]),
        lambda: tunnel(parts["Portal"]),
        lambda: timber(parts["Timber"]),
        lambda: scaffold(parts["Timber"]),
        lambda: sign(parts["Sign"]),
        lambda: rails(parts["Rails"]),
        lambda: props(parts["Props"], blocks),
        lambda: greenery(parts["Greenery"], blocks),
        lambda: collision(parts["Collision"]),
    )
    for n, stage in enumerate(stages):  # semente propria por etapa: mexer numa nao embaralha as outras
        RNG.seed(1000 + n)
        stage()
    out = {}
    for k, p in parts.items():
        ob = p.finish(col, anchor)
        if ob is not None:
            out[ob.name] = len(ob.data.polygons) * 2
    cob = bpy.data.objects.get("SM_MapV2_Mine_Collision")
    if cob is not None:
        cob.display_type = "WIRE"
        cob.hide_render = True
        cob["roblox_collision_proxy"] = True
        cob.hide_set(True)
    bpy.context.view_layer.update()
    for path in gravel(col, anchor):
        if path is not None:
            out[path.name] = len(path.data.polygons) * 2

    dg = bpy.context.evaluated_depsgraph_get()
    for name, (tx, ty) in TREE_MOVES.items():
        tree = bpy.data.objects.get(name)
        if tree is None:
            continue
        wp = anchor.matrix_world @ Vector((tx * S, ty * S, 0.0))
        z, _ob = _ground(dg, wp.x, wp.y)
        if z is not None:
            tree.location = (wp.x, wp.y, round(z - 0.3, 3))

    with open(os.path.join(OUT, "mine_lights.json"), "w", encoding="utf-8") as f:
        json.dump({"anchor": "LM_Mine_MapAnchor", "anchor_position": list(ANCHOR), "rotation_z_deg": ROT_Z,
                   "space": "local da ancora (unidades do mapa)", "lights": LIGHTS}, f, indent=1)
    return out


RESULT = build()
print(RESULT)
