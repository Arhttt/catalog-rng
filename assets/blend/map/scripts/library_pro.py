"""Biblioteca - reforma profissional (mesmo predio, mesma silhueta) em estilo studs/voxel.

Chamado por remodel_landmarks.build_library: `build(globals(), col, origin)`. Usa o Builder do
voxel_arch_kit (registro espacial anti z-fighting) e escala S=1.1 no finish.

Essencia preservada (quem conhecia reconhece na hora): enxaimel marrom-escuro com montantes pretos,
telhado A malva em degraus com rosacea na empena, letreiro dourado BIBLIOTECA, porta em arco com
tapete vermelho, ala oeste com telhado menor e chamine de pedra, escada de livros gigantes a leste.
Mesmo lote e mesmas aberturas da versao antiga: o interior (library_interior.py), o mezanino, a sala
da colecao OG (slots) e o retrato do dono continuam valendo sem mudanca.

Coordenadas em studs de desenho, frente = -y, z=0 = chao externo:
  salao x -26..26, y 0..60, paredes ate EZ=20, cumeeira ~54 (15 degraus de 2.25, beiral ate x +-29);
  ala x -46..-26, y 10..44, paredes ate 14, cumeeira ~26; chamine x -49.5..-45.6, y 24..30, ate 34.
Camadas: embasamento de pedra (3 tons) -> frechal -> tabuas horizontais em 3 tons (fiadas alternando
saliencia, emendas desencontradas) -> montantes, travessas e maos-francesas a 45 graus em degraus ->
janelas recuadas com grade e floreiras -> empenas em tabua-e-mata-junta -> telhas em 2 fiadas por
degrau + pisadas, testeiras em escada, cumeeira, calhas e condutores -> entorno.
"""

import importlib
import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_KIT = os.path.join(_HERE, "..", "..", "..", "..", ".agents", "skills", "stud-world-art-modeling", "scripts")
for _p in (os.path.normpath(_KIT), _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import voxel_arch_kit as va  # noqa: E402
import library_interior  # noqa: E402

importlib.reload(va)
importlib.reload(library_interior)

X0, X1, Y0, Y1, T = -26.0, 26.0, 0.0, 60.0, 1.5
EZ, PZ, SZ = 20.0, 2.3, 3.25  # topo das paredes, topo do embasamento, inicio das tabuas
W0, W1, WY0, WY1, WEZ = -46.0, -26.0, 10.0, 44.0, 14.0
CH = (-49.5, -45.6, 24.0, 30.0, 34.0)
DOOR = [(-5.0, 5.0, 1.0, 12.0), (-3.5, 3.5, 12.0, 13.5), (-2.0, 2.0, 13.5, 14.5)]
FWIN = [(-21.0, -13.0, 4.0, 12.0), (13.0, 21.0, 4.0, 12.0)]
BWIN = [(-20.0, -14.0, 13.0, 18.0), (14.0, 20.0, 13.0, 18.0)]
LWIN = [(4.0, 9.0, 13.0, 18.0), (48.0, 53.0, 13.0, 18.0)]
PASS = [(14.0, 40.0, 1.0, 11.0), (16.0, 38.0, 11.0, 12.0)]  # passagem salao -> ala
RWIN = [(y, y + 4.0, 13.0, 18.0) for y in (4.0, 14.0, 24.0, 34.0, 44.0, 52.0)]
WFW, WBW = (-41.0, -31.0, 4.0, 10.0), (-40.0, -32.0, 4.0, 10.0)
WLW = [(14.0, 20.0, 4.0, 10.0), (34.0, 40.0, 4.0, 10.0)]
WGW = (-38.0, -34.0, 16.5, 20.5)
ROSE = [(-7.0, 7.0, 29.0, 37.0), (-5.0, 5.0, 27.0, 39.0), (-3.0, 3.0, 26.0, 40.0)]
BROSE = [(-4.0, 4.0, 30.0, 36.0), (-2.5, 2.5, 29.0, 37.0)]
POSTS = {"-y": [-26.0, -10.0, 10.0, 26.0], "+y": [-26.0, -10.0, 10.0, 26.0],
         "+x": [0.0, 11.0, 21.0, 31.0, 41.0, 50.0, 60.0], "-x": [0.0, 47.0, 60.0]}
HALL_ROOF = dict(xc=0.0, half0=29.0, z0=EZ, zpk=54.0, y0=-3.0, y1=63.0, step=2.25, thick=4.2)
WING_ROOF = dict(xc=-36.0, half0=11.5, z0=WEZ, zpk=26.0, y0=8.0, y1=46.0, step=2.0, thick=3.6)

LB_PAL = {
    # tabuas (madeira escura original 43332A) em 3 tons + escurecida de respingo
    "lb_board1": ("4A382D", 0.7), "lb_board2": ("3E2F26", 0.72), "lb_board3": ("54402F", 0.68),
    "lb_board_d": ("33271F", 0.75),
    # enxaimel (timber 2B211C) e cavilhas
    "lb_timber": ("2B211C", 0.74), "lb_timber2": ("3A2C23", 0.72), "lb_peg": ("1E1712", 0.8),
    # pedra do embasamento / chamine / arco
    "lb_stone1": ("A3A2A5", 0.66), "lb_stone2": ("8A8990", 0.68), "lb_stone3": ("76757C", 0.7),
    "lb_stone_l": ("BDBCBE", 0.62), "lb_stone_d": ("5F5E64", 0.74),
    # telhas malva (roof_m 957977 / roof_l AA8E8C / roof_d 6E5A5B)
    "lb_roof1": ("957977", 0.62), "lb_roof2": ("AA8E8C", 0.6), "lb_roof3": ("86696A", 0.64),
    "lb_roof_d": ("6E5A5B", 0.66), "lb_roof_core": ("5E4C4D", 0.7), "lb_moss": ("6F8F4A", 0.8),
    "lb_white": ("F0F2F5", 0.5), "lb_white2": ("DADDE3", 0.52), "lb_glass": ("B4D2E4", 0.08),
    "lb_gold": ("EBB434", 0.32), "lb_gold_d": ("B8862A", 0.36), "lb_iron": ("2A2E36", 0.42),
    "lb_zinc": ("7C8590", 0.4), "lb_lamp": ("FFE9A8", 0.3),
    "lb_sg_red": ("C8443A", 0.25), "lb_sg_pur": ("7E44C9", 0.25), "lb_sg_blue": ("2F6FD0", 0.25),
    "lb_sg_yel": ("F2C53D", 0.25), "lb_sg_grn": ("3E9E5A", 0.25),
    "lb_leaf1": ("63B847", 0.56), "lb_leaf2": ("468C32", 0.58), "lb_leaf3": ("3E7A2C", 0.6),
    "lb_soil": ("4B3424", 0.95), "lb_fl_red": ("D9383A", 0.5), "lb_fl_yel": ("F2D03B", 0.5),
    "lb_fl_pur": ("8A46D9", 0.5), "lb_fl_wht": ("F4F1EA", 0.5),
    "lb_wood_l": ("7A5C45", 0.66), "lb_wood_m": ("564236", 0.68), "lb_cork": ("B07A4A", 0.85),
    "lb_page": ("F4EEDC", 0.7), "lb_page_d": ("D8CFB6", 0.72), "lb_velvet": ("8C1F2E", 0.7),
    "lb_terra": ("B5643C", 0.7), "lb_terra_d": ("8E4A2C", 0.72), "lb_logend": ("C9A27A", 0.75),
    "lb_ring": ("8C6A48", 0.75), "lb_fire": ("F08A24", 0.3), "lb_fire2": ("FFD45A", 0.3),
    "lb_bluebox": ("2F5FA8", 0.45), "lb_paper": ("F7F4EA", 0.7),
    "lb_amber": ("F2C27A", 0.1), "lb_green_sign": ("1F8A4C", 0.4),
    # lombadas em tons sobrios (bordo, verde-escuro, marinho, marrom, mostarda, creme...)
    "bk_bordo": ("6E1F2A", 0.6), "bk_verde": ("2F4A33", 0.62), "bk_navy": ("22304F", 0.6),
    "bk_marrom": ("5A3A26", 0.64), "bk_mostarda": ("B8892B", 0.55), "bk_creme": ("E3D6B4", 0.6),
    "bk_vinho": ("8A2E2E", 0.6), "bk_oliva": ("5F6B34", 0.62), "bk_cinza": ("5B5E63", 0.6),
}
LB_NO_STUDS = {"lb_glass", "lb_gold", "lb_gold_d", "lb_iron", "lb_zinc", "lb_lamp", "lb_sg_red", "lb_sg_pur",
               "lb_sg_blue", "lb_sg_yel", "lb_sg_grn", "lb_fl_red", "lb_fl_yel", "lb_fl_pur", "lb_fl_wht",
               "lb_page", "lb_page_d", "lb_fire", "lb_fire2", "lb_paper", "lb_peg", "lb_amber", "lb_green_sign",
               "bk_bordo", "bk_verde", "bk_navy", "bk_marrom", "bk_mostarda", "bk_creme", "bk_vinho", "bk_oliva",
               "bk_cinza"}
BOARDS = ("lb_board1", "lb_board2", "lb_board3")
STONES = ("lb_stone1", "lb_stone2", "lb_stone3")
ROOFS = ("lb_roof1", "lb_roof2", "lb_roof3")
LEAVES = ("lb_leaf1", "lb_leaf2", "lb_leaf3")
FLOWERS = ("lb_fl_red", "lb_fl_yel", "lb_fl_pur", "lb_fl_wht")
WSTYLE = {"frame": "lb_white", "frame_d": "lb_white2", "glass": "lb_glass", "sill": "lb_wood_l",
          "sill2": "lb_wood_m", "trim": "lb_stone_l", "trim2": "lb_stone1", "bricks": BOARDS, "brass": "lb_gold",
          "metal": "lb_iron", "wood": "lb_timber", "wood2": "lb_wood_m", "soil": "lb_soil", "leaves": LEAVES,
          "flowers": FLOWERS[:3]}
ASTYLE = dict(WSTYLE, glass="lb_amber")  # janelas altas: vidro ambar sugere luz quente la dentro
# malhas por subpasta do Studio (folder -> CanCollide / CollisionFidelity no library_manifest.json)
PART_NAMES = {"Shell": "Estrutura", "Plinth": "Estrutura_Embasamento", "Front": "Fachada_Frente",
              "Back": "Fachada_Fundos", "Right": "Fachada_Leste", "Left": "Fachada_Oeste", "Wing": "Fachada_Ala",
              "Chimney": "Fachada_Chamine", "Roof": "Telhado", "RoofTiles_W": "Telhado_TelhasOeste",
              "RoofTiles_E": "Telhado_TelhasLeste", "WingRoof": "Telhado_Ala", "Props": "Entorno",
              "GiantBooks": "Entorno_LivrosGigantes", "Interior": "Interior_Decoracao"}
INTERIOR_PARTS = {"Piso": "Interior_Piso", "Paredes": "Interior_Paredes", "Estantes": "Interior_Estantes",
                  "Livros_Corredores": "Interior_Estantes_LivrosCorredores",
                  "Livros_Parede": "Interior_Estantes_LivrosParede",
                  "Livros_Mezanino": "Interior_Estantes_LivrosMezanino", "Leitura": "Interior_Leitura",
                  "Balcao": "Interior_Balcao", "Decoracao": "Interior_Decoracao", "Iluminacao": "Iluminacao",
                  "Mezanino": "Interior_Mezanino", "Colecao": "Interior_Colecao"}


class Ctx:
    def __init__(self, ns, B):
        self.ns, self.B, self.rng = ns, B, B.rng
        self.p = {}

    def part(self, key):
        if key not in self.p:
            self.p[key] = self.B.part("SM_LM_Library_" + PART_NAMES.get(key, key))
        return self.p[key]

    def reg_box(self, b):
        for axis in range(3):
            r = self.B._rect(axis, b)
            self.B._add(axis, -1, b[axis * 2], r)
            self.B._add(axis, 1, b[axis * 2 + 1], r)


class LegacyPart:
    """Ponte para o interior antigo (API p.box do remodel_landmarks) sobre o Builder."""

    def __init__(self, B, p):
        self.B, self.p = B, p

    def box(self, key, x0, x1, y0, y1, z0, z1, exact=False, jit=0.2):
        if exact:
            self.B.ex(self.p, key, x0, x1, y0, y1, z0, z1)
        else:
            self.B.bx(self.p, key, x0, x1, y0, y1, z0, z1, j=0.04)

    def fbox(self, key, face, fp, u0, u1, n0, n1, z0, z1):
        self.B.fb(self.p, key, face, fp, u0, u1, n0, n1, z0, z1)


# ============================================================================= primitivas
def boards(c, p, face, fp, u0, u1, z0, z1, skips=(), row=1.0, stained=()):
    """Tabuas horizontais (0.9 + junta 0.1), emendas desencontradas, 3 tons, fiadas alternando saliencia
    0.2/0.13 (le como tabua sobreposta), respingo escuro nas 2 primeiras fiadas."""
    B, rng = c.B, c.rng
    z, k = z0 + 0.03, 0
    while z < z1 - 0.3:
        zt = min(z + row - 0.1, z1)
        cuts = [(q[0], q[1]) for q in skips if q[2] < zt and q[3] > z]
        pr = 0.2 if k % 2 == 0 else 0.13
        u = u0 + 0.03 - rng.uniform(0.0, 3.0)
        while u < u1:
            ln = rng.choice((3.0, 4.0, 5.0, 6.0))
            for a, b in va.sub_intervals([(max(u, u0 + 0.03), min(u + ln - 0.1, u1 - 0.03))], cuts):
                if b - a < 0.4:
                    continue
                key = BOARDS[rng.randrange(3)]
                if z < z0 + 2.0 and rng.random() < 0.35:
                    key = "lb_board_d"
                for s0, s1, zs in stained:  # escorrido sob o peitoril
                    if a < s1 and b > s0 and zs - 2.6 < zt <= zs + 0.05 and rng.random() < 0.6:
                        key = "lb_board_d"
                B.fb(p, key, face, fp, a, b, -0.06, pr + (0.04 if rng.random() < 0.06 else 0.0), z, zt, exact=True)
            u += ln
        z += row
        k += 1


def ashlar(c, p, face, fp, u0, u1, z0, z1, skips=(), bw=2.0, bh=0.8, proud=0.4, keys=STONES):
    B, rng = c.B, c.rng
    z, k = z0, 0
    while z < z1 - 0.2:
        zt = min(z + bh - 0.1, z1)
        cuts = [(q[0], q[1]) for q in skips if q[2] < zt and q[3] > z]
        u = u0 - (bw / 2 if k % 2 else 0.0) + 0.03
        while u < u1:
            for a, b in va.sub_intervals([(max(u, u0), min(u + bw - 0.1, u1))], cuts):
                if b - a < 0.35:
                    continue
                key = keys[rng.randrange(len(keys))]
                if rng.random() < 0.08:
                    key = "lb_stone_d"
                B.fb(p, key, face, fp, a, b, -0.06, proud + (0.06 if rng.random() < 0.1 else 0.0), z, zt, exact=True)
            u += bw
        z += bh
        k += 1


def post(c, p, face, fp, uc, z0, z1, w=1.6):
    """Montante: peca bruta + face aplainada + cavilhas."""
    B = c.B
    B.fb(p, "lb_timber", face, fp, uc - w / 2, uc + w / 2, -0.06, 0.45, z0, z1)
    B.fb(p, "lb_timber2", face, fp, uc - w / 2 + 0.3, uc + w / 2 - 0.3, 0.3, 0.58, z0 + 0.4, z1 - 0.4, j=0.02)
    for z in (z0 + 1.0, z1 - 1.2):
        B.fb(p, "lb_peg", face, fp, uc - 0.16, uc + 0.16, 0.5, 0.7, z - 0.16, z + 0.16, j=0.01)


def beam(c, p, face, fp, u0, u1, z0, z1, gaps=(), proud=0.45):
    for a, b in va.sub_intervals([(u0, u1)], gaps):
        if b - a > 0.3:
            c.B.fb(p, "lb_timber", face, fp, a, b, -0.06, proud, z0, z1)


def brace(c, p, face, fp, ua, za, zb, du, s=0.8, w=1.0):
    """Mao-francesa a 45 graus em degraus de 1 stud (sobrepostos 0.2): de (ua, za) subindo para du=+-1."""
    n = int((zb - za - w) / s + 1e-6) + 1
    for k in range(n):
        u, z = ua + du * k * s, za + k * s
        c.B.fb(p, "lb_timber", face, fp, min(u, u + du * w), max(u, u + du * w), -0.06, 0.38, z, z + w, j=0.02)
    return (n - 1) * s + w


def lwin(c, p, face, fp, u0, u1, z0, z1, cols=2, rows=2, box=False, head=True, style=WSTYLE):
    va.window(c.B, p, face, fp, u0, u1, z0, z1, cols=cols, rows=rows, lintel=False, sill=True, box=box, style=style)
    if head:
        c.B.fb(p, "lb_timber", face, fp, u0 - 0.7, u1 + 0.7, -0.06, 0.5, z1 + 0.1, z1 + 0.85)


def win_skip(w, head=True):
    return (w[0] - 0.75, w[1] + 0.75, w[2] - 0.75, w[3] + (0.95 if head else 0.15))


def stone_ring(c, p, face, fp, holes, pad, zlo, proud=0.45, keystone=True):
    """Arco/aro de pedra em degraus seguindo o contorno de aberturas empilhadas (porta, rosacea)."""
    B, rng = c.B, c.rng
    zs = sorted({h[2] for h in holes} | {h[3] for h in holes} | {min(h[2] for h in holes) - pad,
                                                                  max(h[3] for h in holes) + pad})
    bands = []
    for a, b in zip(zs, zs[1:]):
        n = max(1, math.ceil((b - a) / 1.0 - 1e-6))
        bands += [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
    bands = [(max(a, zlo), b) for a, b in bands if b > zlo + 0.2]
    for k, (z, zt) in enumerate(bands):
        zt -= 0.08
        inner = [h for h in holes if h[2] < zt and h[3] > z]
        outer = [h for h in holes if h[2] - pad < zt and h[3] + pad > z]
        if not outer:
            continue
        o0, o1 = min(h[0] for h in outer) - pad, max(h[1] for h in outer) + pad
        top = k == len(bands) - 1
        if inner:
            i0, i1 = min(h[0] for h in inner), max(h[1] for h in inner)
            jut = 0.45 if k % 2 else 0.0
            for a, b in ((o0 - jut, i0), (i1, o1 + jut)):
                B.fb(p, STONES[rng.randrange(3)], face, fp, a, b, -0.06, proud, z, zt, j=0.02)
        else:
            n = max(1, round((o1 - o0) / 1.8))
            wd = (o1 - o0) / n
            mid = n // 2
            for i in range(n):
                a, b = o0 + i * wd + 0.04, o0 + (i + 1) * wd - 0.04
                if keystone and top and i == mid and n % 2 == 1:
                    B.fb(p, "lb_stone_l", face, fp, a - 0.1, b + 0.1, -0.06, proud + 0.25, z - 0.6, zt + 0.3, j=0.02)
                else:
                    B.fb(p, STONES[rng.randrange(3)], face, fp, a, b, -0.06, proud, z, zt, j=0.02)


def rose(c, p, face, fp, holes, zc):
    """Rosacea: vidro de fundo, vitral em petalas (setores alternando vermelho/roxo, miolo amarelo,
    aro azul), raios em pedra (verticais, horizontais e diagonais a 45 graus em degraus), botao dourado."""
    B = c.B
    for a, b, z0, z1 in holes:
        B.fb(p, "lb_glass", face, fp, a, b, -1.0, -0.94, z0, z1, j=0.01)
    hw = max(h[1] for h in holes)
    rr = hw
    for i in range(-int(hw) - 1, int(hw) + 1):
        for j in range(-int(hw) - 1, int(hw) + 1):
            u, dz = i + 0.5, j + 0.5
            z = zc + dz
            if not any(h[0] <= u - 0.45 and u + 0.45 <= h[1] and h[2] <= z - 0.45 and z + 0.45 <= h[3] for h in holes):
                continue
            if abs(u) < 0.6 or abs(dz) < 0.6 or abs(abs(u) - abs(dz)) < 0.55:
                continue
            r = max(abs(u), abs(dz))
            if r < 2.0:
                key = "lb_sg_yel"
            elif r > rr - 1.6 or not any(h[0] <= u - 1.45 and u + 1.45 <= h[1] and h[2] <= z - 1.45 and z + 1.45 <= h[3]
                                         for h in holes):
                key = "lb_sg_blue"
            else:
                sec = int((math.atan2(dz, u) + math.pi) / (math.pi / 4)) % 8
                key = ("lb_sg_red", "lb_sg_pur")[sec % 2] if r < rr - 3.0 else "lb_sg_grn"
            B.fb(p, key, face, fp, u - 0.42, u + 0.42, -0.97, -0.8, z - 0.42, z + 0.42, j=0.01)
    zt0, zt1 = min(h[2] for h in holes), max(h[3] for h in holes)
    B.fb(p, "lb_stone_l", face, fp, -0.3, 0.3, -1.05, -0.55, zt0 - 0.05, zt1 + 0.05, j=0.02)
    B.fb(p, "lb_stone_l", face, fp, -hw - 0.05, hw + 0.05, -1.05, -0.55, zc - 0.3, zc + 0.3, j=0.02)
    for sx in (-1, 1):
        for sz in (-1, 1):
            t = 0.3
            while True:
                u, z = sx * t, zc + sz * t
                if not any(h[0] <= min(u, u + sx * 0.7) and max(u, u + sx * 0.7) <= h[1] + 0.3 and
                           h[2] - 0.3 <= min(z, z + sz * 0.7) and max(z, z + sz * 0.7) <= h[3] + 0.3 for h in holes):
                    break
                B.fb(p, "lb_stone_l", face, fp, min(u, u + sx * 0.7), max(u, u + sx * 0.7), -1.05, -0.58,
                     min(z, z + sz * 0.7), max(z, z + sz * 0.7), j=0.02)
                t += 0.5
    for r in (1.9,):  # aro interno quadrado em degraus
        for a, b, z0, z1 in ((-r - 0.3, r + 0.3, zc + r - 0.3, zc + r), (-r - 0.3, r + 0.3, zc - r, zc - r + 0.3),
                             (-r - 0.3, -r, zc - r, zc + r), (r, r + 0.3, zc - r, zc + r)):
            B.fb(p, "lb_stone_l", face, fp, a, b, -1.04, -0.6, z0, z1, j=0.02)
    B.fb(p, "lb_gold", face, fp, -0.8, 0.8, -1.1, -0.3, zc - 0.5, zc + 0.5, j=0.02)
    B.fb(p, "lb_gold", face, fp, -0.5, 0.5, -1.1, -0.3, zc - 0.8, zc + 0.8, j=0.02)
    B.fb(p, "lb_gold_d", face, fp, -0.3, 0.3, -0.4, -0.1, zc - 0.3, zc + 0.3, j=0.02)


def gable_boards(c, p, face, fp, rf, zstart, holes=(), pad=0.2):
    """Empena em tabua-e-mata-junta (verticais), seguindo o degrau do telhado e recortando aberturas."""
    B, rng = c.B, c.rng
    xc, h0, step, thick = rf["xc"], rf["half0"], rf["step"], rf["thick"]
    n = max(2, round((rf["zpk"] - rf["z0"]) / step))
    ws = [h0 - (h0 - 1.6) * i / (n - 1) for i in range(n)]
    lim = ws[0] - thick + 0.2
    u = xc - lim
    while u < xc + lim - 0.5:
        um = u + 0.5
        tops = [rf["z0"] + (i + 1) * step for i in range(n) if abs(um - xc) + 0.5 <= ws[i] - thick + 0.25]
        if tops:
            top = max(tops) + 0.1
            cut = [(h[2] - pad, h[3] + pad) for h in holes if h[0] - pad < u + 1.0 and h[1] + pad > u]
            for za, zb in va.sub_intervals([(zstart, top)], cut):
                if zb - za < 0.4:
                    continue
                B.fb(p, BOARDS[rng.randrange(3)], face, fp, u + 0.05, u + 0.9, -0.06, 0.14, za, zb, exact=True)
                B.fb(p, "lb_timber2", face, fp, u + 0.82, u + 1.13, -0.06, 0.3, za, zb - 0.05, j=0.02)
        u += 1.0


def stepped_gable(c, core, tl, tr, rf, ends=(), xclip=None, avoid=()):
    """Telhado A em degraus: nucleo + telhas (2 fiadas por espelho, pisada com pingadeira) + testeiras em
    escada nas duas empenas + cumeeira. ends = [(face, fp, wall_y0, wall_y1, holes)] fecham as empenas."""
    B, rng = c.B, c.rng
    xc, h0, z0, step, thick, y0, y1 = (rf[k] for k in ("xc", "half0", "z0", "step", "thick", "y0", "y1"))
    n = max(2, round((rf["zpk"] - z0) / step))
    ws = [h0 - (h0 - 1.6) * i / (n - 1) for i in range(n)]
    sh = c.part("Shell")
    for i, w in enumerate(ws):
        za, zb = z0 + i * step, z0 + (i + 1) * step
        if w <= thick + 0.8:
            B.bx(core, "lb_roof_core", xc - w, xc + w, y0, y1, za, zb, j=0.02)
        else:
            B.bx(core, "lb_roof_core", xc - w, xc - w + thick, y0, y1, za, zb, j=0.02)
            B.bx(core, "lb_roof_core", xc + w - thick, xc + w, y0, y1, za, zb, j=0.02)
            for _f, _fp, wy0, wy1, holes in ends:
                va.wall(B, sh, "wood", 0, xc - w + thick - 0.3, xc + w - thick + 0.3, wy0, wy1, za, zb, holes)
        nxt = ws[i + 1] if i + 1 < n else 0.0
        for side, tp in ((-1, tl), (1, tr)):
            fx = xc + side * w
            face = "-x" if side < 0 else "+x"
            if xclip is not None and side > 0 and fx > xclip - 0.2:
                continue
            blocked = [(a0, a1) for (bx0, bx1, a0, a1) in avoid if bx0 - 0.3 < fx < bx1 + 0.3]
            for r in range(2):
                rz0 = za + r * step / 2 + 0.02
                rz1 = za + (r + 1) * step / 2 - 0.08
                u = y0 + 0.03 - (1.2 if (r + i) % 2 else 0.0)
                while u < y1:
                    for a, b in va.sub_intervals([(max(u, y0 + 0.03), min(u + 2.3, y1 - 0.03))], blocked):
                        if b - a < 0.4:
                            continue
                        base = ROOFS[i % 2]
                        q = rng.random()
                        key = base if q < 0.78 else ("lb_roof3" if q < 0.95 else "lb_roof_d")
                        if r == 0 and i < 3 and rng.random() < 0.05:
                            key = "lb_moss"
                        B.fb(tp, key, face, fx, a, b, -0.06, (0.26 if r == 0 else 0.17), rz0, rz1, exact=True)
                    u += 2.4
            if i + 1 < n:  # pisada
                xa, xb = sorted((fx - side * 0.0 + side * 0.3, xc + side * nxt - side * 0.1))
                if xclip is not None:
                    xb = min(xb, xclip)
                if xb - xa > 0.3:
                    u = y0 + 0.03 - (1.2 if i % 2 else 0.0)
                    while u < y1:
                        for a, b in va.sub_intervals([(max(u, y0 + 0.11), min(u + 2.3, y1 - 0.11))], blocked):
                            if b - a >= 0.4:
                                B.ex(tp, ROOFS[i % 2] if rng.random() < 0.8 else "lb_roof3", xa, xb, a, b, zb - 0.06,
                                     zb + 0.16)
                        u += 2.4
    top = z0 + n * step
    # testeiras em escada (as duas empenas)
    for face, fp in (("-y", y0), ("+y", y1)):
        for i, w in enumerate(ws):
            za, zb = z0 + i * step, z0 + (i + 1) * step
            nxt = ws[i + 1] if i + 1 < n else None
            for side in (-1, 1):
                if xclip is not None and side > 0 and xc + w > xclip - 0.2:
                    continue
                ua, ub = sorted((xc + side * (w + 0.35), xc + side * (w - 0.75)))
                B.fb(core, "lb_timber", face, fp, ua, ub, -0.06, 0.4, za - 0.1, zb + 0.3, j=0.02)
                if nxt is not None:
                    ua, ub = sorted((xc + side * (w + 0.35), xc + side * (nxt - 0.75)))
                    if xclip is not None:
                        ub = min(ub, xclip)
                    B.fb(core, "lb_timber", face, fp, ua, ub, -0.06, 0.4, zb - 0.45, zb + 0.3, j=0.02)
            if nxt is None:
                ub = min(xc + w + 0.35, xclip) if xclip is not None else xc + w + 0.35
                B.fb(core, "lb_timber", face, fp, xc - w - 0.35, ub, -0.06, 0.4, zb - 0.45, zb + 0.3, j=0.02)
    # cumeeira
    u, k = y0 - 0.35, 0
    while u < y1 + 0.35 - 0.2:
        b = min(u + 2.3, y1 + 0.35)
        B.ex(core, ROOFS[k % 2] if k % 3 else "lb_roof_d", xc - 1.7, xc + 1.7, u, b, top - 0.1, top + 0.7)
        u += 2.4
        k += 1
    B.bx(core, "lb_roof_d", xc - 0.6, xc + 0.6, y0 - 0.3, y1 + 0.3, top + 0.6, top + 1.05, j=0.02)
    return top, ws


def gutter(c, p, x, y0, y1, side):
    """Calha de zinco sob o beiral (x = borda), side = -1 oeste / +1 leste."""
    B = c.B
    xa, xb = sorted((x - side * 0.4, x + side * 0.6))
    B.bx(p, "lb_zinc", xa, xb, y0, y1, 19.35 if x > -40 else 13.35, 20.05 if x > -40 else 14.05, j=0.02)


def downspout(c, p, face, fp, u, zt, z0=0.4, out=3.0):
    """Condutor: sai da calha (out studs para fora da parede), desce a 45 graus em degraus ate a parede,
    braçadeiras e sapata."""
    B = c.B
    n = int(out / 0.4)
    for k in range(n + 1):
        nn = out - k * 0.4
        B.fb(p, "lb_zinc", face, fp, u - 0.3, u + 0.3, nn - 0.05, nn + 0.6, zt - k * 0.4 - 0.7, zt - k * 0.4, j=0.02)
    zb = zt - n * 0.4 - 0.4
    B.fb(p, "lb_zinc", face, fp, u - 0.3, u + 0.3, 0.1, 0.7, z0 + 0.5, zb, j=0.02)
    z = z0 + 2.0
    while z < zb - 1.0:
        B.fb(p, "lb_iron", face, fp, u - 0.4, u + 0.4, -0.06, 0.78, z, z + 0.2, j=0.01)
        z += 4.0
    B.fb(p, "lb_zinc", face, fp, u - 0.35, u + 0.35, 0.05, 1.5, z0, z0 + 0.6, j=0.02)


def lantern(c, p, face, fp, u, z, name):
    """Lanterna de parede no montante: braco, gaiola com 4 colunas, vidro aceso, chapeu em degraus."""
    B = c.B
    B.fb(p, "lb_iron", face, fp, u - 0.4, u + 0.4, 0.3, 0.7, z + 1.4, z + 2.8, j=0.01)
    B.fb(p, "lb_iron", face, fp, u - 0.15, u + 0.15, 0.5, 2.0, z + 2.4, z + 2.7, j=0.01)
    B.fb(p, "lb_iron", face, fp, u - 0.15, u + 0.15, 1.75, 2.05, z + 2.2, z + 2.6, j=0.01)
    B.fb(p, "lb_iron", face, fp, u - 0.65, u + 0.65, 1.25, 2.55, z, z + 0.3, j=0.01)
    B.fb(p, "lb_lamp", face, fp, u - 0.45, u + 0.45, 1.45, 2.35, z + 0.25, z + 1.75, j=0.01)
    for du in (-0.55, 0.45):
        for dn in (1.3, 2.3):
            B.fb(p, "lb_iron", face, fp, u + du, u + du + 0.12, dn, dn + 0.12, z + 0.25, z + 1.8, j=0.01)
    B.fb(p, "lb_iron", face, fp, u - 0.75, u + 0.75, 1.15, 2.65, z + 1.75, z + 2.0, j=0.01)
    B.fb(p, "lb_iron", face, fp, u - 0.45, u + 0.45, 1.45, 2.35, z + 1.95, z + 2.25, j=0.01)
    pos = {"-y": (u, fp - 1.9, z + 1.0), "+y": (u, fp + 1.9, z + 1.0), "-x": (fp - 1.9, u, z + 1.0),
           "+x": (fp + 1.9, u, z + 1.0)}[face]
    B.light(name, "PointLight", pos, color="#FFD9A0", brightness=1.2, rng=14.0, shadows=True, layer="exterior")


def bush(c, p, x, y, r=2.0, z=0.0, flowers=True):
    """Moita composta: 6 sub-blocos deslocados em 3 tons + flores."""
    B, rng = c.B, c.rng
    for k in range(6):
        lim = 0.0 if k == 0 else (0.45 if k < 3 else 0.2)  # bloco 0 central ancora os de cima
        dx, dy = rng.uniform(-lim, lim) * r, rng.uniform(-lim, lim) * r
        s = r * (0.65 if k == 0 else rng.uniform(0.45, 0.7))
        zz = z + (0.0 if k < 3 else r * rng.uniform(0.5, 0.8))
        B.bx(p, LEAVES[k % 3], x + dx - s, x + dx + s, y + dy - s * 0.9, y + dy + s * 0.9, zz, zz + r * rng.uniform(0.8, 1.1),
             j=0.04)
    if flowers:
        for k in range(4):
            a = rng.uniform(0, 2 * math.pi)
            fx, fy = x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.4  # dentro do bloco central
            fz = z + r * rng.uniform(0.55, 0.7)
            B.bx(p, FLOWERS[k % 4], fx - 0.25, fx + 0.25, fy - 0.25, fy + 0.25, fz, fz + 0.45, j=0.02)


def ivy(c, p, face, fp, u0, u1, zmax):
    B, rng = c.B, c.rng
    u = u0
    while u < u1:
        h = rng.uniform(zmax * 0.4, zmax)
        B.fb(p, "lb_timber2", face, fp, u + 0.35, u + 0.55, -0.06, 0.32, 0.0, h, j=0.02)
        z = rng.uniform(0.0, 1.0)
        while z < h:
            du = rng.uniform(-0.6, 0.6)
            B.fb(p, LEAVES[rng.randrange(3)], face, fp, u + du, u + du + rng.uniform(0.7, 1.3), 0.1,
                 rng.uniform(0.4, 0.7), z, z + rng.uniform(0.6, 1.1), j=0.03)
            z += rng.uniform(0.6, 1.0)
        u += rng.uniform(1.0, 1.6)


# ============================================================================= estrutura
def structure(c):
    B, sh = c.B, c.part("Shell")
    B.ex(sh, "stone_m", X0 + T, X1 - T, Y0 + T, Y1 - T, 0.0, 1.0)
    B.ex(sh, "stone_m", W0 + T, W1, WY0 + T, WY1 - T, 0.0, 1.0)
    va.wall(B, sh, "wood", 0, X0, X1, Y0, Y0 + T, 0.0, EZ, DOOR + FWIN)
    va.wall(B, sh, "wood", 0, X0, X1, Y1 - T, Y1, 0.0, EZ, BWIN)
    va.wall(B, sh, "wood", 1, Y0 + T, Y1 - T, X0, X0 + T, 0.0, EZ, LWIN + PASS)
    va.wall(B, sh, "wood", 1, Y0 + T, Y1 - T, X1 - T, X1, 0.0, EZ, RWIN)
    va.wall(B, sh, "wood", 0, W0, W1, WY0, WY0 + T, 0.0, WEZ, [WFW])
    va.wall(B, sh, "wood", 0, W0, W1, WY1 - T, WY1, 0.0, WEZ, [WBW])
    va.wall(B, sh, "wood", 1, WY0 + T, WY1 - T, W0, W0 + T, 0.0, WEZ, WLW)


def plinths(c):
    pl = c.part("Plinth")
    runs = [("-y", Y0, X0 - 0.4, X1 + 0.4, [(-7.2, 7.2)]), ("+y", Y1, X0 - 0.4, X1 + 0.4, []),
            ("+x", X1, Y0 + 0.1, Y1 - 0.1, []), ("-x", X0, Y0 + 0.1, WY0 - 0.5, []),
            ("-x", X0, WY1 + 0.5, Y1 - 0.1, []),
            ("-y", WY0, W0 - 0.4, X0 - 0.5, []), ("+y", WY1, W0 - 0.4, X0 - 0.5, []),
            ("-x", W0, WY0 + 0.1, WY1 - 0.1, [(CH[2] - 0.5, CH[3] + 0.5)])]
    for face, fp, u0, u1, gaps in runs:
        sk = [(a, b, -1.0, 9.0) for a, b in gaps]
        ashlar(c, pl, face, fp, u0, u1, 0.0, PZ, skips=sk)
        for a, b in va.sub_intervals([(u0 - 0.1, u1 + 0.1)], gaps):
            c.B.fb(pl, "lb_stone_l", face, fp, a, b, -0.06, 0.62, PZ - 0.05, PZ + 0.3, j=0.02)
        if face in ("+y", "-x"):
            u = u0 + c.rng.uniform(0.5, 3.0)
            while u < u1 - 1.5:
                if not any(a - 1.5 < u < b for a, b in gaps):
                    w = c.rng.uniform(0.8, 2.2)
                    c.B.fb(pl, ("lb_moss", "lb_leaf3")[c.rng.random() < 0.3], face, fp, u, u + w, 0.3, 0.75, 0.0,
                           c.rng.uniform(0.5, 1.4), j=0.02)
                u += c.rng.uniform(2.5, 7.0)


def frame_face(c, p, face, fp, u0, u1, posts, rail_z, wins, extra_skips=(), top=EZ - 1.0, z0=SZ,
               brace_panels=(), head=True, box=False, cols=2, rows=2, rail_gaps=(), style=WSTYLE):
    """Uma fachada de enxaimel: frechal, tabuas, montantes, travessa, maos-francesas e janelas."""
    B = c.B
    beam(c, p, face, fp, u0, u1, PZ + 0.25, z0 - 0.05, gaps=[(g[0], g[1]) for g in extra_skips if g[2] < z0])
    skips = [(uc - 0.85, uc + 0.85, -1.0, 99.0) for uc in posts]
    skips += [win_skip(w, head) for w in wins] + list(extra_skips)
    if rail_z is not None:
        skips.append((-999.0, 999.0, rail_z[0] - 0.05, rail_z[1] + 0.05))
    stained = [(w[0] - 0.3, w[1] + 0.3, w[2] - 0.75) for w in wins]
    boards(c, p, face, fp, u0, u1, z0, top, skips=skips, stained=stained)
    for uc in posts:
        post(c, p, face, fp, uc, PZ + 0.2, top + 0.1)
    if rail_z is not None:
        beam(c, p, face, fp, u0, u1, rail_z[0], rail_z[1], gaps=list(rail_gaps) + [(uc - 0.8, uc + 0.8) for uc in posts])
    for w in wins:
        lwin(c, p, face, fp, w[0], w[1], w[2], w[3], cols=cols, rows=rows, box=box, head=head, style=style)
    for ua, za, zb, du in brace_panels:
        brace(c, p, face, fp, ua, za, zb, du)


def facade_front(c):
    B, p = c.B, c.part("Front")
    ring = [(a - 1.3, b + 1.3, 0.0, d + 1.3) for a, b, _c, d in DOOR]
    sign = (-17.1, 17.1, 15.4, 99.0)
    braces = [(-25.15, 13.05, EZ - 1.0, 1), (25.15, 13.05, EZ - 1.0, -1)]
    frame_face(c, p, "-y", Y0, X0, X1, POSTS["-y"], (12.2, 13.0), FWIN, extra_skips=ring + [sign],
               brace_panels=braces, head=False, box=True, cols=4, rows=4, rail_gaps=[(-6.4, 6.4)])
    stone_ring(c, p, "-y", Y0, DOOR, 1.2, 1.0)
    # folhas da porta abertas para dentro (apoiadas no vao), ferragens de ferro e argola dourada
    for sx in (-1, 1):
        xa, xb = sorted((sx * 5.0, sx * 4.55))
        B.bx(p, "lb_wood_m", xa, xb, T + 0.02, T + 4.9, 1.05, 11.8, j=0.02)
        xi = xa - 0.12 if sx > 0 else xb
        for z0_, z1_ in ((1.8, 5.6), (6.6, 11.0)):  # almofadas em relevo
            B.bx(p, "lb_wood_l", xi - 0.02, xi + 0.14, T + 0.6, T + 4.3, z0_, z1_, j=0.01)
        for zz in (2.0, 6.4, 10.6):
            B.bx(p, "lb_iron", xi, xi + 0.12, T + 0.3, T + 4.4, zz, zz + 0.4, j=0.01)
        B.bx(p, "lb_gold", xi - 0.06, xi + 0.18, T + 4.0, T + 4.4, 5.6, 6.4, j=0.01)
    B.bx(p, "lb_stone_l", -5.6, 5.6, -0.6, T + 0.1, 0.8, 1.08, j=0.02)  # soleira
    # letreiro BIBLIOTECA: prancha, painel, moldura dourada, letras, livrinhos nas pontas
    B.fb(p, "lb_timber", "-y", Y0, -16.6, 16.6, -0.06, 0.5, 15.5, 20.15, j=0.02)
    B.fb(p, "lb_timber2", "-y", Y0, -15.9, 15.9, 0.4, 0.62, 15.8, 19.85, j=0.02)
    for a, b, z0, z1 in ((-16.6, 16.6, 15.5, 15.82), (-16.6, 16.6, 19.86, 20.2), (-16.6, -16.2, 15.5, 20.2),
                         (16.2, 16.6, 15.5, 20.2)):
        B.fb(p, "lb_gold", "-y", Y0, a, b, -0.06, 0.82, z0, z1, j=0.02)
    va.text(B, p, "lb_gold", "-y", Y0, 0.0, 15.85, "BIBLIOTECA", 0.8, 0.55, 0.95)
    for sx in (-1, 1):
        for k, (key, h) in enumerate((("red", 2.8), ("blue", 2.3), ("leaf_d", 2.6))):
            u = sx * (13.6 + k * 0.75)
            B.fb(p, key, "-y", Y0, u - 0.33, u + 0.33, 0.55, 0.85, 16.3, 16.3 + h, j=0.01)
            B.fb(p, "lb_gold", "-y", Y0, u - 0.34, u + 0.34, 0.6, 0.88, 16.3 + h - 0.5, 16.3 + h - 0.35, j=0.01)
    for u in (-10.0, 10.0):
        lantern(c, p, "-y", Y0, u, 7.6, f"Lantern_Front_{'W' if u < 0 else 'E'}")
    # placa de horario de funcionamento ao lado da porta
    B.fb(p, "lb_timber2", "-y", Y0, 6.8, 9.15, -0.06, 0.3, 4.6, 8.2, j=0.02)
    for a, b, z0_, z1_ in ((6.8, 9.15, 4.6, 4.75), (6.8, 9.15, 8.05, 8.2), (6.8, 6.95, 4.6, 8.2), (9.0, 9.15, 4.6, 8.2)):
        B.fb(p, "lb_gold", "-y", Y0, a, b, -0.06, 0.38, z0_, z1_, j=0.01)
    for txt, zt in (("ABERTO", 7.2), ("SEG-SAB", 6.05), ("8-20H", 5.0)):
        va.text(B, p, "lb_paper" if zt < 7 else "lb_gold", "-y", Y0, 7.975, zt, txt, 0.075, 0.25, 0.36)
    # luminarias pescoco-de-ganso iluminando o letreiro
    for u in (-9.0, 9.0):
        B.fb(p, "lb_iron", "-y", Y0, u - 0.3, u + 0.3, -0.06, 0.3, 21.3, 22.1, j=0.01)
        B.fb(p, "lb_iron", "-y", Y0, u - 0.12, u + 0.12, 0.2, 1.5, 21.6, 21.85, j=0.01)
        B.fb(p, "lb_iron", "-y", Y0, u - 0.12, u + 0.12, 1.3, 1.55, 21.0, 21.85, j=0.01)
        B.fb(p, "lb_iron", "-y", Y0, u - 0.45, u + 0.45, 0.95, 1.85, 20.75, 21.05, j=0.01)
        B.fb(p, "lb_lamp", "-y", Y0, u - 0.3, u + 0.3, 1.1, 1.7, 20.55, 20.8, j=0.01)
        B.light(f"Sign_Spot_{'W' if u < 0 else 'E'}", "SpotLight", (u, -1.4, 20.5), color="#FFD9A0", brightness=2.0,
                rng=10.0, shadows=False, layer="exterior", night_only=True, angle=60, target=[u * 0.6, -0.6, 17.8])
    # empena: tabua-e-mata-junta + aro de pedra + rosacea em vitral
    gable_boards(c, p, "-y", Y0, HALL_ROOF, EZ + 0.4, holes=ROSE)
    stone_ring(c, p, "-y", Y0, ROSE, 0.9, EZ + 0.5, proud=0.4)
    rose(c, p, "-y", Y0, ROSE, 33.0)


def facade_back(c):
    B, p = c.B, c.part("Back")
    lower = [(-25.15, SZ, 10.4, 1), (-10.85, SZ, 10.4, -1), (-9.15, SZ, 10.4, 1), (9.15, SZ, 10.4, -1),
             (10.85, SZ, 10.4, 1), (25.15, SZ, 10.4, -1), (-9.15, 11.25, EZ - 1.0, 1), (9.15, 11.25, EZ - 1.0, -1)]
    frame_face(c, p, "+y", Y1, X0, X1, POSTS["+y"], (10.4, 11.2), BWIN, brace_panels=lower, style=ASTYLE)
    gable_boards(c, p, "+y", Y1, HALL_ROOF, EZ + 0.4, holes=BROSE)
    stone_ring(c, p, "+y", Y1, BROSE, 0.8, EZ + 0.5, proud=0.4)
    rose(c, p, "+y", Y1, BROSE, 33.0)
    ivy(c, p, "+y", Y1, -24.6, -19.0, 12.0)
    ivy(c, p, "+y", Y1, 21.5, 24.6, 8.0)
    lantern(c, p, "+y", Y1, -10.0, 7.6, "Lantern_Back")


def facade_right(c):
    p = c.part("Right")
    ps = POSTS["+x"]
    panels = []
    for k, (a, b) in enumerate(zip(ps, ps[1:])):
        panels.append((a + 0.85, SZ, 10.4, 1) if k % 2 == 0 else (b - 0.85, SZ, 10.4, -1))
    frame_face(c, p, "+x", X1, Y0, Y1, ps, (10.4, 11.2), RWIN, brace_panels=panels, style=ASTYLE)
    lantern(c, p, "+x", X1, 31.0, 7.6, "Lantern_East")


def facade_left(c):
    p = c.part("Left")
    hidden = (WY0 - 0.3, WY1 + 0.3, -1.0, WEZ + 0.45)
    panels = [(0.85, SZ, 10.4, 1), (WY1 + 0.4, SZ, 10.4, 1), (59.15, SZ, 10.4, -1)]
    frame_face(c, p, "-x", X0, Y0, Y1, POSTS["-x"], None, LWIN, extra_skips=[hidden], brace_panels=panels,
               style=ASTYLE)
    for a, b in ((Y0, WY0 - 0.3), (WY1 + 0.3, Y1)):
        beam(c, p, "-x", X0, a, b, 10.4, 11.2, gaps=[(uc - 0.8, uc + 0.8) for uc in POSTS["-x"]])
    post(c, p, "-x", X0, 28.0, WEZ + 0.3, EZ - 0.9)


def wing(c):
    """Ala oeste (sala da colecao + lareira): mesma linguagem, escala menor."""
    B, p = c.B, c.part("Wing")
    top = WEZ - 1.0
    frame_face(c, p, "-y", WY0, W0, W1, [-46.0, -28.5], (10.15, 10.95), [WFW], top=top, head=False, box=True,
               cols=4, rows=2)
    frame_face(c, p, "+y", WY1, W0, W1, [-46.0, -28.5], (10.15, 10.95), [WBW], top=top, head=False, cols=4, rows=2)
    chim = (CH[2] - 0.6, CH[3] + 0.6, -1.0, 99.0)
    frame_face(c, p, "-x", W0, WY0, WY1, [10.0, 22.7, 31.3, 44.0], (10.15, 10.95), WLW, extra_skips=[chim], top=top,
               head=False, cols=3, rows=2)
    gable_boards(c, p, "-y", WY0, WING_ROOF, WEZ + 0.4, holes=[WGW])
    lwin(c, p, "-y", WY0, *WGW, cols=2, rows=2)
    gable_boards(c, p, "+y", WY1, WING_ROOF, WEZ + 0.4)
    lantern(c, p, "-y", WY0, -28.5, 6.6, "Lantern_Wing")


def plates(c):
    """Frechal superior (cinta de madeira) do salao e da ala + mísulas sob o beiral."""
    B, p = c.B, c.part("Roof")
    for (x0, x1, y0, y1), z0, z1, skip in (((X0, X1, Y0, Y1), EZ - 1.0, EZ + 0.4, ()),
                                           ((W0, W1, WY0, WY1), WEZ - 1.0, WEZ + 0.4, ("+x",))):
        for face, fp, u0, u1 in (("-y", y0, x0 - 0.45, x1 + 0.45), ("+y", y1, x0 - 0.45, x1 + 0.45),
                                 ("-x", x0, y0 + 0.08, y1 - 0.08), ("+x", x1, y0 + 0.08, y1 - 0.08)):
            if face in skip:
                continue
            if x0 == X0 and face == "-x":
                for a, b in ((u0, WY0 - 0.1), (WY1 + 0.1, u1)):
                    B.fb(p, "lb_timber", face, fp, a, b, -0.06, 0.5, z0, z1, j=0.02)
                B.fb(p, "lb_timber", face, fp, WY0 - 0.1, WY1 + 0.1, -0.06, 0.5, z0, z1, j=0.02)
                continue
            B.fb(p, "lb_timber", face, fp, u0, u1, -0.06, 0.5, z0, z1, j=0.02)
    # misulas (cachorros) em degraus sob o beiral, sobre os montantes laterais
    for face, fp, us in (("+x", X1, POSTS["+x"][1:-1]), ("-x", X0, [3.0, 50.0, 57.0])):
        for u in us:
            for n1, za in ((1.2, EZ - 1.6), (2.1, EZ - 0.9), (2.9, EZ - 0.4)):
                B.fb(p, "lb_timber", face, fp, u - 0.35, u + 0.35, -0.06, n1, za, EZ + 0.08, j=0.02)


def roofs(c):
    core = c.part("Roof")
    top, _ws = stepped_gable(c, core, c.part("RoofTiles_W"), c.part("RoofTiles_E"), HALL_ROOF,
                             ends=[("-y", Y0, Y0, Y0 + T, ROSE), ("+y", Y1, Y1 - T, Y1, BROSE)])
    wt = c.part("WingRoof")
    stepped_gable(c, wt, wt, wt, WING_ROOF, ends=[("-y", WY0, WY0, WY0 + T, [WGW]), ("+y", WY1, WY1 - T, WY1, [])],
                  xclip=X0, avoid=[(CH[0], CH[1], CH[2] - 0.4, CH[3] + 0.4)])
    B = c.B
    # pinaculos dourados (frente maior, fundo menor)
    for yc, s in ((-2.9, 1.0), (62.9, 0.7)):
        B.bx(core, "lb_gold_d", -0.9 * s, 0.9 * s, yc - 0.9 * s, yc + 0.9 * s, top + 0.9, top + 1.6, j=0.02)
        B.bx(core, "lb_gold", -0.35 * s, 0.35 * s, yc - 0.35 * s, yc + 0.35 * s, top + 1.5, top + 1.5 + 2.4 * s, j=0.02)
        zc = top + 1.5 + 2.4 * s
        B.disc(core, "lb_gold", 0.0, yc, 0.95 * s, zc, zc + 1.2 * s)
        B.disc(core, "lb_gold", 0.0, yc, 0.6 * s, zc + 1.1 * s, zc + 1.8 * s)
        B.bx(core, "lb_gold_d", -0.18, 0.18, yc - 0.18, yc + 0.18, zc + 1.7 * s, zc + 3.0 * s, j=0.01)
    # calhas e condutores
    for side in (-1, 1):
        gutter(c, core, side * 29.0, -3.0, 63.0, side)
    gutter(c, wt, -47.5, 8.0, 46.0, -1)
    p = c.part("Roof")
    for face, fp, u in (("+x", X1, 2.2), ("+x", X1, 57.8), ("-x", X0, 2.2), ("-x", X0, 57.8)):
        downspout(c, p, face, fp, u, 19.4, out=3.0, z0=(3.3 if u > 50 and face == "+x" else 0.3))
    for u in (12.2, 41.8):
        downspout(c, wt, "-x", W0, u, 13.4, out=1.5)


def chimney(c):
    B, p = c.B, c.part("Chimney")
    x0, x1, y0, y1, zt = CH
    B.bx(p, "lb_stone3", x0, x1, y0, y1, 0.0, zt, j=0.02)
    for face, fp, u0, u1 in (("-x", x0, y0 + 0.05, y1 - 0.05), ("-y", y0, x0 - 0.4, W0 - 0.12),
                             ("+y", y1, x0 - 0.4, W0 - 0.12)):
        ashlar(c, p, face, fp, u0, u1, 0.0, zt - 1.2, skips=[(-999, 999, 13.9, 15.1), (-999, 999, 23.9, 25.1)],
               bw=1.6, proud=0.35)
    for zb in (14.0, 24.0):
        B.bx(p, "lb_stone_d", x0 - 0.55, x1 - 0.1, y0 - 0.55, y1 + 0.55, zb, zb + 1.0, j=0.02)
    B.bx(p, "lb_stone_l", x0 - 0.5, x1 + 0.3, y0 - 0.5, y1 + 0.5, zt - 1.2, zt - 0.3, j=0.02)
    B.bx(p, "lb_stone_d", x0 - 0.8, x1 + 0.6, y0 - 0.8, y1 + 0.8, zt - 0.4, zt + 0.5, j=0.02)
    B.bx(p, "lb_stone_l", x0 - 0.3, x1 + 0.1, y0 - 0.3, y1 + 0.3, zt + 0.4, zt + 0.9, j=0.02)
    for yc in (y0 + 1.6, y1 - 1.6):
        xc = (x0 + x1) / 2
        B.disc(p, "lb_terra", xc, yc, 0.85, zt + 0.8, zt + 2.6)
        B.disc(p, "lb_terra_d", xc, yc, 1.0, zt + 2.5, zt + 2.9)
        B.bx(p, "lb_iron", xc - 0.45, xc + 0.45, yc - 0.45, yc + 0.45, zt + 2.85, zt + 2.95, j=0.01)
    # lenha empilhada encostada na ala (micro-historia da lareira)
    rng = c.rng
    B.bx(p, "lb_timber", -49.6, -46.0, 31.6, 38.4, 0.0, 0.4, j=0.02)
    for r in range(4):
        for k in range(6 - (r // 2)):
            yc = 32.2 + k * 1.0 + (0.5 if r % 2 else 0.0)
            zc = 0.85 + r * 0.9
            if yc > 37.9:
                continue
            ln = rng.uniform(-0.3, 0.2)
            B.bx(p, "lb_wood_m", -49.2 + ln, -46.0, yc - 0.45, yc + 0.45, zc - 0.45, zc + 0.45, j=0.02)
            B.bx(p, "lb_logend", -49.3 + ln, -49.1 + ln, yc - 0.38, yc + 0.38, zc - 0.38, zc + 0.38, j=0.01)
            B.bx(p, "lb_ring", -49.38 + ln, -49.2 + ln, yc - 0.15, yc + 0.15, zc - 0.15, zc + 0.15, j=0.01)
    for yy in (31.7, 38.0):
        B.bx(p, "lb_timber", -49.7, -46.0, yy, yy + 0.3, 0.3, 4.6, j=0.02)
    B.bx(p, "lb_timber2", -50.2, -46.0, 31.3, 38.7, 4.5, 4.8, j=0.02)


def fireplace(c):
    """Lareira da sala da colecao (embaixo do retrato do dono): pedra, fornalha, toras, fogo, consolo."""
    B, it = c.B, c.part("Interior")
    x0 = -44.5
    B.bx(it, "lb_stone2", x0, -42.4, 22.6, 31.4, 0.9, 7.0, j=0.02)
    for k, (y0, y1) in enumerate(((22.6, 24.0), (30.0, 31.4))):
        for z in (1.0, 2.6, 4.2):
            B.bx(it, STONES[(k + int(z)) % 3], -42.6, -42.15, y0 + 0.05, y1 - 0.05, z, z + 1.5, j=0.02)
    B.bx(it, "lb_stone_l", -42.6, -42.1, 24.0, 30.0, 5.4, 6.5, j=0.02)
    B.bx(it, "lb_stone_l", -42.55, -42.05, 26.5, 27.5, 5.3, 6.7, j=0.02)
    B.bx(it, "lb_iron", -43.9, -42.3, 24.3, 29.7, 0.9, 5.2, j=0.02)
    for yc in (25.6, 27.0, 28.4):
        B.bx(it, "lb_wood_m", -43.6, -42.6, yc - 0.45, yc + 0.45, 1.0, 1.7, j=0.02)
    B.bx(it, "lb_fire", -43.3, -42.5, 25.2, 28.8, 1.5, 2.8, j=0.02)
    B.bx(it, "lb_fire2", -43.1, -42.45, 26.0, 28.0, 1.6, 3.5, j=0.02)
    B.bx(it, "lb_lamp", -42.95, -42.4, 26.6, 27.4, 1.7, 4.1, j=0.02)
    B.bx(it, "lb_wood_m", -44.5, -41.4, 22.3, 31.7, 7.0, 7.7, j=0.02)
    B.bx(it, "lb_wood_l", -44.5, -41.2, 22.1, 31.9, 7.6, 7.9, j=0.02)
    for yc in (23.0, 31.0):
        B.bx(it, "lb_wood_m", -42.45, -41.7, yc - 0.3, yc + 0.3, 6.2, 7.1, j=0.02)
    for yc, h in ((23.4, 1.0), (30.6, 0.8)):  # velas
        B.bx(it, "lb_gold", -42.4, -41.9, yc - 0.25, yc + 0.25, 7.85, 8.05, j=0.01)
        B.bx(it, "lb_paper", -42.3, -42.0, yc - 0.15, yc + 0.15, 8.0, 8.0 + h, j=0.01)
        B.bx(it, "lb_fire2", -42.22, -42.08, yc - 0.07, yc + 0.07, 7.95 + h, 8.25 + h, j=0.01)
    for k, key in enumerate(("red", "blue", "leaf_d", "purple")):
        B.bx(it, key, -43.9, -42.5, 29.0 + k * 0.38, 29.32 + k * 0.38, 7.85, 9.0 - 0.1 * k, j=0.01)
    B.light("Fireplace", "PointLight", (-42.6, 27.0, 2.6), color="#FF9A3C", brightness=1.6, rng=16.0, shadows=True,
            layer="interior")


# ============================================================================= entorno
def giant_book(c, p, x0, x1, y0, y1, z, cover, ribbon):
    B = c.B
    B.bx(p, cover, x0, x1, y0, y1, z, z + 0.4, j=0.02)
    B.bx(p, cover, x0, x1, y0, y1, z + 1.6, z + 2.0, j=0.02)
    B.bx(p, cover, x1 - 0.5, x1, y0, y1, z + 0.3, z + 1.7, j=0.02)
    B.bx(p, "lb_page", x0 + 0.2, x1 - 0.3, y0 + 0.4, y1 - 0.4, z + 0.36, z + 1.64, j=0.02)
    for zz in (z + 0.62, z + 0.95, z + 1.28):  # linhas das folhas nas 3 faces
        B.bx(p, "lb_page_d", x0 + 0.12, x1 - 0.35, y0 + 0.32, y1 - 0.32, zz, zz + 0.08, j=0.01)
    for yy in (y0 + 2.0, y1 - 2.5):
        B.bx(p, "lb_gold", x1 - 0.1, x1 + 0.3, yy, yy + 0.5, z + 0.3, z + 1.7, j=0.01)
    ym = (y0 + y1) / 2
    B.bx(p, "lb_gold", x1 - 0.1, x1 + 0.25, ym - 2.0, ym + 2.0, z + 0.7, z + 1.3, j=0.01)
    B.bx(p, ribbon, x0 + 0.6, x0 + 1.1, y0 + 0.1, y0 + 0.5, z - 0.6 if z > 0.5 else z + 0.05, z + 1.5, j=0.01)


def lamp_post(c, p, x, y, h, name):
    B = c.B
    B.bx(p, "lb_stone2", x - 1.0, x + 1.0, y - 1.0, y + 1.0, 0.0, 0.6, j=0.02)
    B.bx(p, "lb_stone_l", x - 0.75, x + 0.75, y - 0.75, y + 0.75, 0.5, 1.1, j=0.02)
    B.bx(p, "lb_iron", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 1.0, h + 0.1, j=0.02)
    for za, s in ((1.0, 0.55), (h * 0.55, 0.45), (h - 0.5, 0.5)):
        B.bx(p, "lb_iron", x - s, x + s, y - s, y + s, za, za + 0.45, j=0.02)
    B.bx(p, "lb_iron", x - 0.8, x + 0.8, y - 0.8, y + 0.8, h, h + 0.3, j=0.02)
    B.bx(p, "lb_lamp", x - 0.5, x + 0.5, y - 0.5, y + 0.5, h + 0.25, h + 1.9, j=0.02)
    for dx in (-0.7, 0.55):
        for dy in (-0.7, 0.55):
            B.bx(p, "lb_iron", x + dx, x + dx + 0.15, y + dy, y + dy + 0.15, h + 0.25, h + 2.0, j=0.01)
    for k, s in enumerate((1.0, 0.7, 0.4)):
        B.bx(p, "lb_iron", x - s, x + s, y - s, y + s, h + 1.95 + k * 0.3, h + 2.3 + k * 0.3, j=0.02)
    B.bx(p, "lb_gold", x - 0.15, x + 0.15, y - 0.15, y + 0.15, h + 2.8, h + 3.5, j=0.01)
    c.B.light(name, "PointLight", (x, y, h + 1.1), color="#FFD9A0", brightness=1.4, rng=18.0, shadows=True,
              layer="exterior")


def site(c):
    B, rng = c.B, c.rng
    pr = c.part("Props")
    # escadaria: 2 degraus com bocel, espelho em pedra e passadeira vermelha
    B.bx(pr, "lb_stone2", -7.0, 7.0, -3.0, 0.4, 0.0, 0.85, j=0.02)
    B.bx(pr, "lb_stone_l", -7.1, 7.1, -3.25, -2.5, 0.7, 1.0, j=0.02)
    B.bx(pr, "lb_stone2", -8.0, 8.0, -5.0, -2.8, 0.0, 0.35, j=0.02)
    B.bx(pr, "lb_stone_l", -8.1, 8.1, -5.25, -4.5, 0.25, 0.5, j=0.02)
    B.bx(pr, "lb_velvet", -2.5, 2.5, -2.7, 0.6, 0.9, 1.06, j=0.02)
    for a in (-2.7, 2.5):
        B.bx(pr, "lb_gold", a, a + 0.2, -2.7, 0.6, 0.9, 1.08, j=0.01)
    # floreiras de pedra ladeando a escada
    for sx in (-1, 1):
        xa, xb = sorted((sx * 7.3, sx * 10.3))
        B.bx(pr, "lb_stone1", xa, xb, -3.4, -0.4, 0.0, 1.7, j=0.02)
        B.bx(pr, "lb_stone_l", xa - 0.2, xb + 0.2, -3.6, -0.2, 1.6, 2.0, j=0.02)
        B.bx(pr, "lb_soil", xa + 0.3, xb - 0.3, -3.1, -0.7, 1.7, 2.1, j=0.02)
        bush(c, pr, (xa + xb) / 2, -1.9, r=1.2, z=1.9)
    # caminho de lajes 2x2 (3 tons, juntas, algumas meias) sobre leito de brita que encosta na escada
    B.bx(pr, "lb_stone_d", -5.25, 5.25, -17.25, -4.9, -0.3, 0.02, j=0.02)
    y = -17.0
    while y < -5.3:
        x = -5.0 + (1.0 if round(y) % 4 else 0.0)
        while x < 4.9:
            w = 2.0 if rng.random() > 0.15 else 1.0
            xb = min(x + w, 5.0)
            if xb - x > 0.6:
                B.ex(pr, STONES[rng.randrange(3)], max(x, -5.0) + 0.08, xb - 0.08, y + 0.08, y + 1.92, -0.15, 0.12)
            x += w
        y += 2.0
    for sx in (-1, 1):
        lamp_post(c, pr, sx * 11.0, -7.0, 10.0, f"LampPost_{'W' if sx < 0 else 'E'}")
    # banco de ripas
    for k, yy in enumerate((-7.9, -7.3, -6.7)):
        B.bx(pr, ("lb_wood_l", "lb_wood_m")[k % 2], -22.0, -16.0, yy, yy + 0.5, 1.8, 2.2, j=0.02)
    for zz in (2.7, 3.5):
        B.bx(pr, "lb_wood_l", -22.0, -16.0, -6.3, -5.9, zz, zz + 0.55, j=0.02)
    for x in (-21.6, -17.0):
        B.bx(pr, "lb_iron", x, x + 0.5, -7.9, -7.4, 0.0, 1.9, j=0.02)
        B.bx(pr, "lb_iron", x, x + 0.5, -6.4, -5.8, 0.0, 4.2, j=0.02)
        B.bx(pr, "lb_iron", x, x + 0.5, -7.9, -5.8, 1.6, 1.85, j=0.02)
        B.bx(pr, "lb_iron", x, x + 0.5, -7.9, -6.0, 2.9, 3.1, j=0.02)
    # caixa de devolucao de livros (azul, tampa em degraus, fenda, etiqueta)
    B.bx(pr, "lb_bluebox", -26.0, -23.5, -6.0, -4.0, 0.5, 4.2, j=0.02)
    B.bx(pr, "lb_bluebox", -26.2, -23.3, -6.2, -3.8, 4.0, 4.6, j=0.02)
    B.bx(pr, "lb_bluebox", -25.7, -23.8, -5.7, -4.3, 4.5, 5.0, j=0.02)
    B.bx(pr, "lb_iron", -25.4, -24.1, -6.15, -5.9, 3.0, 3.35, j=0.01)
    B.bx(pr, "lb_paper", -25.5, -24.0, -6.1, -5.95, 1.6, 2.6, j=0.01)
    B.bx(pr, "red", -25.0, -24.5, -6.18, -6.05, 1.8, 2.4, j=0.01)
    for x in (-25.9, -23.9):
        B.bx(pr, "lb_iron", x, x + 0.3, -5.9, -4.1, 0.0, 0.6, j=0.01)
    # quadro de avisos (clube do livro): postes, cortica, cartazes, telhadinho, letreiro AVISOS
    for x in (15.6, 21.0):
        B.bx(pr, "lb_timber", x, x + 0.5, -6.0, -5.5, 0.0, 6.4, j=0.02)
    B.bx(pr, "lb_timber", 15.4, 21.7, -6.05, -5.45, 2.0, 5.6, j=0.02)
    B.bx(pr, "lb_cork", 15.9, 21.2, -6.15, -5.9, 2.3, 5.3, j=0.02)
    for (a, b, z0, z1, key) in ((16.2, 17.8, 3.4, 5.0, "lb_paper"), (18.1, 19.4, 2.6, 4.4, "lb_sg_yel"),
                                 (19.7, 20.9, 3.6, 5.1, "lb_sg_blue"), (16.4, 17.6, 2.5, 3.1, "lb_sg_red")):
        B.bx(pr, key, a, b, -6.25, -6.1, z0, z1, j=0.01)
        B.bx(pr, "red", (a + b) / 2 - 0.1, (a + b) / 2 + 0.1, -6.32, -6.2, z1 - 0.3, z1 - 0.1, j=0.01)
    B.bx(pr, "lb_timber2", 15.3, 21.8, -6.05, -5.45, 5.5, 6.3, j=0.02)
    va.text(B, pr, "lb_paper", "-y", -6.05, 18.55, 5.65, "AVISOS", 0.12, -0.06, 0.08)
    B.bx(pr, "lb_roof_d", 15.0, 22.1, -6.7, -4.8, 6.3, 6.6, j=0.02)
    B.bx(pr, "lb_roof1", 15.4, 21.7, -6.5, -5.0, 6.55, 6.85, j=0.02)
    # escada de livros gigantes (sobe e senta no topo) - essencia da biblioteca antiga
    bp = c.part("GiantBooks")
    covers = ("red", "blue", "leaf_d", "purple", "yellow", "orange")
    ribbons = ("lb_gold", "red", "lb_gold", "yellow", "red", "blue")
    for k in range(6):
        giant_book(c, bp, 28 + 2.6 * k, 46, -16 + 0.5 * (k % 2), -2 - 0.5 * (k % 2), 2.0 * k, covers[k], ribbons[k])
    leg = LegacyPart(B, bp)
    c.ns["beanbag"](leg, 43.5, -9, 12.0, "cpink")
    B.bx(bp, "lb_gold", 44.0, 44.6, -14.3, -13.7, 11.8, 15.2, j=0.02)
    B.bx(bp, "leaf_d", 43.3, 45.3, -15.0, -13.0, 15.0, 16.2, j=0.02)
    B.bx(bp, "lb_lamp", 43.7, 44.9, -14.4, -13.6, 14.6, 15.1, j=0.02)
    B.bx(bp, "lb_gold", 43.2, 45.4, -15.1, -12.9, 11.95, 12.25, j=0.02)
    B.light("Books_ReadingLamp", "PointLight", (44.3, -14.0, 14.5), color="#FFE2B0", brightness=0.8, rng=10.0,
            layer="exterior")
    # bicicletario (arcos em degraus) + uma bicicleta estacionada
    for k in range(4):
        x = -15.0 + k * 1.6
        B.bx(pr, "lb_iron", x, x + 0.25, -13.9, -13.65, 0.0, 2.4, j=0.01)
        B.bx(pr, "lb_iron", x, x + 0.25, -12.75, -12.5, 0.0, 2.4, j=0.01)
        B.bx(pr, "lb_iron", x, x + 0.25, -13.9, -12.5, 2.3, 2.6, j=0.01)
    B.bx(pr, "lb_stone2", -15.4, -9.6, -14.1, -12.3, -0.1, 0.1, j=0.02)
    for wy in (-15.9, -11.3):  # rodas (quadrado vazado em degraus, no plano y-z)
        for a, b, z0_, z1_ in ((wy - 0.9, wy + 0.9, 0.1, 0.35), (wy - 0.9, wy + 0.9, 1.85, 2.1),
                               (wy - 1.05, wy - 0.8, 0.3, 1.9), (wy + 0.8, wy + 1.05, 0.3, 1.9)):
            B.bx(pr, "lb_iron", -12.0, -11.8, a, b, z0_, z1_, j=0.01)
        B.bx(pr, "lb_zinc", -12.0, -11.8, wy - 0.1, wy + 0.1, 0.3, 1.9, j=0.01)
    for k in range(6):  # quadro diagonal em degraus (verde-garrafa)
        B.bx(pr, "lb_sg_grn", -12.05, -11.75, -15.8 + k * 0.7, -15.0 + k * 0.7, 1.0 + k * 0.15, 1.35 + k * 0.15, j=0.01)
    B.bx(pr, "lb_sg_grn", -12.05, -11.75, -14.5, -14.25, 1.0, 2.6, j=0.01)
    B.bx(pr, "lb_timber", -12.3, -11.5, -14.8, -13.9, 2.55, 2.75, j=0.01)
    B.bx(pr, "lb_iron", -12.05, -11.75, -11.45, -11.2, 1.9, 2.9, j=0.01)
    B.bx(pr, "lb_iron", -12.6, -11.2, -11.5, -11.2, 2.8, 3.0, j=0.01)
    B.bx(pr, "lb_wood_m", -12.4, -11.4, -11.2, -10.3, 2.4, 3.0, j=0.01)  # cestinha com livro
    B.bx(pr, "bk_bordo", -12.2, -11.6, -11.1, -10.4, 2.9, 3.2, j=0.01)
    # moitas nos mesmos lugares de antes + barril de chuva no fundo
    for x, y in ((-30, -3), (-48, 6), (-48, 46), (30, 2), (28, 62)):
        bush(c, pr, x, y, r=2.2)
    B.disc(pr, "lb_wood_m", 28.6, 57.8, 1.3, 0.0, 3.0)
    for zz in (0.5, 2.3):
        B.disc(pr, "lb_iron", 28.6, 57.8, 1.38, zz, zz + 0.25)
    B.disc(pr, "lb_wood_l", 28.6, 57.8, 1.1, 2.95, 3.1)


# ============================================================================= montagem
def build(ns, col, origin):
    S = ns["S"]
    pal = dict(ns["PAL"])
    pal.update(LB_PAL)
    B = va.Builder(pal, no_studs=set(ns["NO_STUDS"]) | LB_NO_STUDS, alpha={"lb_glass": 0.4}, seed=11,
                   mat_prefix="M_LM_")
    c = Ctx(ns, B)
    # retrato do dono (tela com UV 0-1): entra no registro antes de tudo
    portrait = ns["canvas_obj"](col, origin, "SM_LM_Library_OwnerPortrait", "+x", -44.5, 23.7, 30.3, 0.52, 0.62,
                                9.1, 13.3)
    portrait["PrintSlot"] = "Owner"  # print do avatar do BRksthur (dono do jogo) via TextureID no Studio
    c.reg_box((-44.5 + 0.52, -44.5 + 0.62, 23.7, 30.3, 9.1, 13.3))
    structure(c)
    plinths(c)
    facade_front(c)
    facade_back(c)
    facade_right(c)
    facade_left(c)
    wing(c)
    plates(c)
    roofs(c)
    chimney(c)
    fireplace(c)
    site(c)
    # interior (salao, mezanino, colecao OG) - mesmo modulo de antes, agora sobre o Builder
    rng = ns["RNG"]
    lp = {k: LegacyPart(B, c.part(v)) for k, v in INTERIOR_PARTS.items()}
    og_lights, og_slots = library_interior.build(lp, rng, ns["BOOK_COLS"],
                                                 {"beanbag": ns["beanbag"], "potted_plant": ns["potted_plant"],
                                                  "font": ns["FONT"]})
    objs = B.finish(col, origin=origin, scale=S)
    a = bpy_alpha_fix(B)
    ns["write_lights"]("library_lights.json", list(og_lights) + B.lights)
    ns["write_og_slots"]("library_og_items.json", og_slots, origin)
    print("library lights:", len(og_lights) + len(B.lights), "alpha:", a)
    return objs + [portrait]


def bpy_alpha_fix(B):
    """Reaplica cor/rugosidade da paleta nos materiais lb_ ja existentes (iteracao de tons)."""
    import bpy

    n = 0
    for key, (hx, rough) in B.palette.items():
        if not key.startswith("lb_"):
            continue
        m = bpy.data.materials.get(B.mat_prefix + key)
        if m is None or not m.use_nodes:
            continue
        cc = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in cc]
        bsdf = next((nd for nd in m.node_tree.nodes if nd.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
            bsdf.inputs["Roughness"].default_value = rough
        m.diffuse_color = (*lin, 0.4 if key == "lb_glass" else 1.0)
        n += 1
    return n
