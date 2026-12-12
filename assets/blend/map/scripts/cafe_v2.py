"""Cafe V2 "COFFEE" (Catalog RNG) - substitui o Cafe Grao & Brasa no mesmo lugar, ja em escala final (1:1).

Referencia: cafe americano de esquina, cartoon minimalista em voxel/studs. Reboco creme com pilastras e cornija em
degraus com fileira de studs, rodape de tijolo vermelho em amarracao (fiada de cima mais clara), caixilhos menta,
toldo listrado vermelho/branco sobre a porta dupla, terraco em balanco (frente + lateral direita) com guarda-corpo
preto, varal de luzinhas, escada externa metalica com patamar, letreiro oval "COFFEE" em neon sobre o telhado plano.

Ficha (desenho em studs = studs do Studio; frente voltada para -y; z = 0 no piso do patio):
  predio 36 x 26 (x -18..18, y 0..26). Terreo: piso FZ 0.6, laje 13.0..14.0 (pe-direito ~12.4).
  1o andar: piso 14.0, forro 25.0, telhado 25.86..26.0, platibanda ate 27.2 + capa com studs (27.85).
  Terraco: frente y -5..0 (x -18..23) e lateral x 18..23 (y 0..26), deck no nivel 14.0 (= piso do 1o andar).
  Escada externa x 23.3..27.3: 13 degraus de 1.0 x 1.5 (y 1.5 -> 21) + patamar x 23..27.5, y 21..26.
  Patio de placas 4x4 x -36..43, y -15..31.5 em 3 ilhas cercadas; caminho reto x -6..6 ate a escadaria da
  fundacao de pedra do mapa; grama igual a do mapa (manchas, tufos, flores) cobrindo o topo da fundacao.
Pecas repetidas (cadeiras, mesas, guarda-sois, vasos, grades, postes, sofas, banquetas) sao PROTOTIPOS exportados
uma vez e instanciados no Studio pelas posicoes de cafe_v2_placements.json (no Blender: copias ligadas).

Mapa: ancora = posicao no Studio do cafe antigo depois do x0.6, rotacao -120 graus (frente do cafe antigo).
  Studio (pos) = Blender / 1.1 com eixos (x, z, -y). Nada de x0.6 no Studio para este landmark.
Uso (MCP):      import cafe_v2 as C; C.build(dev=True)   # dev: na origem, escala 1, sem rotacao
                C.build()                                # no mapa (COL_Map_V2_LM_CafeV2) + JSONs
"""

import importlib
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

_HERE = os.path.dirname(os.path.abspath(__file__))
_KIT = os.path.abspath(os.path.join(_HERE, "..", "..", "..", "..", ".agents", "skills", "stud-world-art-modeling",
                                    "scripts"))
if _KIT not in sys.path:
    sys.path.insert(0, _KIT)
import stud_pro_kit  # noqa: E402,F401
import voxel_arch_kit as va  # noqa: E402

importlib.reload(va)

OUT = os.path.abspath(os.path.join(_HERE, "..", "..", "..", "fbx", "map"))
COL_NAME = "COL_Map_V2_LM_CafeV2"
PROTO_COL = "COL_CafeV2_Protos"
INST_COL = "COL_CafeV2_Inst"
PFX = "SM_MapV2_LM_CafeV2_"
PPFX = "SM_CafeV2_Proto_"
S = 1.1
THETA = math.radians(-120.0)
STUDIO0 = (-1027.236, 15.96, 285.818)  # ancora no Studio (cafe antigo escalado x0.6 em torno de (-1027.2, 17, 285))
ANCHOR = (STUDIO0[0] * S, -STUDIO0[2] * S, STUDIO0[1] * S)  # Blender

FZ, SL0, SL1, RZ0, RZ1, PZ = 0.6, 13.0, 14.0, 25.0, 25.86, 27.2
X0, X1, Y0, Y1 = -18.0, 18.0, 0.0, 26.0
TD, TX, DZ0 = -5.0, 23.0, 12.8  # terraco: borda da frente, borda lateral, fundo do deck
STX0, STX1, STY0, ST_N, ST_T = 23.3, 27.3, 1.5, 13, 1.5  # escada
LND = (23.0, 27.5, 21.0, 26.0)  # patamar
PLAZA = (-36.0, 43.0, -15.0, 31.5)
FOUND = (-53.8, 54.8, -44.5, 62.5)  # topo da fundacao de pedra do mapa (z -1.1): a grama cobre ela toda
GZ0, GZ1 = -1.15, -0.85  # grama: base e topo
WALK = (-6.0, 6.0)
WALK_STEPS = ((-38.0, PLAZA[2], 0.0), (-41.2, -38.0, -0.4), (-44.3, -41.2, -0.8))  # (y0, y1, topo) ate a escadaria
SAFE = (-40.0, 47.0, -20.0, 36.0)  # zona segura PvP (patio + margem)

DOOR_G = (-3.5, 3.5, FZ, 11.0)
DOOR_U = (-3.5, 3.5, SL1, 22.0)
WF_G = [(-16.0, -7.5, 3.2, 11.0), (7.5, 16.0, 3.2, 11.0)]
WF_U = [(-16.0, -7.5, 15.5, 23.0), (7.5, 16.0, 15.5, 23.0)]
SIDE_W = ((2.5, 7.5), (10.5, 15.5), (18.5, 23.5))  # 3 janelas por andar nas laterais (u = y)
SIDE_PIERS = (8.2, 16.2)  # pilastras entre elas (largura 1.6)
WR_G = [(a, b, 3.2, 11.0) for a, b in SIDE_W]
WR_U = [(a, b, 15.5, 23.0) for a, b in SIDE_W]
WL_G = list(WR_G)
WL_U = list(WR_U)
WB_G = [(-8.5, -1.5, 4.5, 10.5)]
WB_U = [(-8.5, -1.5, 16.0, 22.0)]

PAL = {
    "cr1": ("EFE3C2", 0.75), "cr2": ("E2D2AA", 0.76), "cr3": ("CDBB92", 0.78), "mortar": ("D9C6A5", 0.9),
    "br1": ("A8432F", 0.8), "br2": ("8E3626", 0.82), "br3": ("B04A34", 0.8), "brl1": ("C2654C", 0.78),
    "brl2": ("B95C44", 0.78),
    "mint": ("9CCFB4", 0.6), "mint_d": ("7FB89B", 0.62), "glass": ("E4E8E5", 0.05),
    "aw_r": ("D8333A", 0.7), "aw_w": ("F7F2EA", 0.7), "blk": ("232323", 0.5), "blk2": ("343434", 0.5),
    "wd1": ("8A5A35", 0.7), "wd2": ("A8743F", 0.68), "wd3": ("6B4428", 0.72),
    "fl1": ("A8743F", 0.7), "fl2": ("96653A", 0.72), "fl3": ("B8834C", 0.7),
    "pv1": ("C9C6BF", 0.9), "pv2": ("BDB9B1", 0.9), "pv3": ("B0ABA2", 0.9), "pv_d": ("9A958C", 0.92),
    "st1": ("8E8A82", 0.92), "st2": ("7A766F", 0.93), "st3": ("9C978E", 0.9),
    "cb1": ("8B8478", 0.92), "cb2": ("736D62", 0.92), "cb3": ("A0998C", 0.9),
    "sign": ("6E3A22", 0.6), "neon": ("FFE2A8", 0.3), "lamp": ("FFC870", 0.3),
    "rf1": ("4A4A4E", 0.85), "rf2": ("3F3F43", 0.86), "rf3": ("55555A", 0.84), "rf_d": ("2E2E31", 0.9),
    "gold": ("D4A62A", 0.3), "steel": ("A7ADB2", 0.35), "steel_d": ("6E757B", 0.4),
    "sofa": ("B5332E", 0.75), "sofa2": ("962824", 0.78),
    "tc1": ("C0673E", 0.85), "tc2": ("A8552F", 0.86), "soil": ("4B3424", 0.95),
    "lf1": ("5E9A3A", 0.6), "lf2": ("4C8530", 0.62), "lf3": ("79B04E", 0.58),
    "gm": ("56963A", 0.8), "gs": ("63A643", 0.78), "gd": ("498430", 0.82),  # = M_Barrier_Grass* do mapa
    "gt1": ("7FAE3A", 0.7), "gt2": ("9DC24B", 0.7), "fo": ("F29A3A", 0.6), "fp": ("C77DFF", 0.6),
    "fr": ("E8575A", 0.6), "fy": ("F5D33B", 0.6), "fw": ("F0F2F5", 0.6),
    "ol1": ("244218", 0.8), "ol2": ("345E22", 0.8), "ol3": ("4B7D2D", 0.78), "ol4": ("659938", 0.75),
    "ol5": ("82B544", 0.72), "ob1": ("3B281B", 0.85), "ob2": ("593C27", 0.85), "ob3": ("724F34", 0.85),
    "can": ("4E6B57", 0.6), "can2": ("3E5546", 0.62),
    "lw1": ("D2AE7A", 0.65), "lw2": ("BF9A64", 0.66), "chalk_b": ("2E3B32", 0.9), "chalk": ("F2F2EA", 0.9),
    "bike": ("C8282E", 0.5), "ps1": ("E0A050", 0.7), "ps2": ("C77D3A", 0.7), "ps3": ("F2D7A0", 0.7),
    "ps4": ("E89AAE", 0.7), "kraft": ("C9A26B", 0.85), "bag_g": ("3C6E4E", 0.8), "coffee": ("4A2C1A", 0.5),
    "art1": ("6F8FB5", 0.8), "art2": ("D9A441", 0.8), "art3": ("8FB08A", 0.8), "rug": ("7A3B32", 0.95),
    "rug2": ("C9A26B", 0.95),
}
NO_STUDS = {"glass", "neon", "lamp", "gold", "steel", "steel_d", "chalk", "chalk_b", "coffee", "ps1", "ps2", "ps3",
            "ps4", "art1", "art2", "art3", "bike", "blk", "blk2", "sofa", "sofa2", "aw_r", "aw_w", "mint", "mint_d",
            "kraft", "bag_g", "rug", "rug2", "soil", "sign", "cr1", "cr2", "cr3", "mortar", "pv1", "pv2", "pv3",
            "pv_d", "fl1", "fl2", "fl3", "wd1", "wd2", "wd3", "lw1", "lw2", "tc1", "tc2", "st1", "st2", "st3",
            "gt1", "gt2", "fo", "fp", "fr", "fy", "fw", "ol1", "ol2", "ol3", "ol4", "ol5", "ob1", "ob2", "ob3", "can",
            "can2"}
ALPHA = {"glass": 0.4}
W_STYLE = {"frame": "mint", "frame_d": "mint_d", "glass": "glass", "sill": "cr2", "sill2": "cr3", "metal": "blk"}
BR = {"bricks": ("br1", "br2", "br3"), "brick_dark": "br2"}
BRL = {"bricks": ("brl1", "brl2", "brl1"), "brick_dark": "brl2"}
AWN = {"stripe": ("aw_r", "aw_w"), "frame_d": "blk", "metal": "blk"}
UMB = {"stripe": ("aw_r", "aw_w"), "metal": "blk", "brass": "blk"}

COLL = []  # (nome, x0, x1, y0, y1, z0, z1) no desenho
SEATS = []  # (grupo, x, y, z_topo, lx, ly, w, d)
PLACE = []  # (prototipo, x, y, z, psi_graus)


def coll(name, x0, x1, y0, y1, z0, z1):
    COLL.append((name, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def seat(group, x, y, z, lx, ly, w=1.5, d=1.4):
    SEATS.append((group, x, y, z, lx, ly, w, d))


def rot2(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def psi_for(lx, ly):
    """Rotacao do prototipo (sentado olha -y local) para olhar na direcao (lx, ly)."""
    return round(math.degrees(math.atan2(lx, -ly)), 3)


def to_studio(x, y, z):
    c, s = math.cos(THETA), math.sin(THETA)
    return (STUDIO0[0] + (c * x - s * y), STUDIO0[1] + z, STUDIO0[2] - (s * x + c * y))


def dir_studio(lx, ly):
    c, s = math.cos(THETA), math.sin(THETA)
    return (c * lx - s * ly, 0.0, -(s * lx + c * ly))


# ============================================================================= estrutura
def coll_wall(name, axis, u0, u1, t0, t1, z0, z1, holes=()):
    for a0, a1, b0, b1 in va.rect_minus(u0, u1, z0, z1, holes):
        if axis == 0:
            coll(name, a0, a1, t0, t1, b0, b1)
        else:
            coll(name, t0, t1, a0, a1, b0, b1)


def structure(B):
    est = B.part(PFX + "Estrutura")
    est2 = B.part(PFX + "Estrutura2")
    hf = WF_G + [DOOR_G] + WF_U + [DOOR_U]
    walls = (  # (parte, axis, u0, u1, t0, t1, holes)
        (est, 0, X0, X1, Y0, Y0 + 1, hf),
        (est, 0, X0, X1, Y1 - 1, Y1, WB_G + WB_U),
        (est2, 1, Y0 + 1, Y1 - 1, X0, X0 + 1, WL_G + WL_U),
        (est2, 1, Y0 + 1, Y1 - 1, X1 - 1, X1, WR_G + WR_U),
    )
    for p, axis, u0, u1, t0, t1, holes in walls:
        va.wall(B, p, "mortar", axis, u0, u1, t0, t1, -0.3, 3.0, holes)
        va.wall(B, p, "cr1", axis, u0, u1, t0, t1, 3.0, PZ, holes)
    coll_wall("ParedeFrente", 0, X0, X1, Y0, Y0 + 1, -0.3, PZ, [DOOR_G, DOOR_U])
    coll_wall("ParedeFundos", 0, X0, X1, Y1 - 1, Y1, -0.3, PZ)
    coll_wall("ParedeEsq", 1, Y0 + 1, Y1 - 1, X0, X0 + 1, -0.3, PZ)
    coll_wall("ParedeDir", 1, Y0 + 1, Y1 - 1, X1 - 1, X1, -0.3, PZ)
    # lajes: terreo, entre pisos (forro creme), forro do 1o andar + telhado
    B.ex(est, "wd3", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, -0.3, FZ - 0.14)
    B.ex(est, "cr2", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, SL0, SL1 - 0.14)
    B.ex(est2, "cr2", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, RZ0, RZ0 + 0.3)
    B.ex(est2, "rf_d", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, RZ0 + 0.3, RZ1)
    coll("PisoTerreo", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, -0.3, FZ)
    coll("Laje", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, SL0, SL1)
    coll("Telhado", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, RZ0, RZ1 + 0.14)


def plank_floor(B, p, area, z0, z1, along="y", keys=("fl1", "fl2", "fl3"), length=6.0, width=1.0):
    a0, a1, b0, b1 = area
    if along == "y":
        x, k = a0, 0
        while x < a1 - 0.1:
            y = b0 - (k % 3) * length / 3
            while y < b1 - 0.1:
                ya, yb = max(y, b0) + 0.04, min(y + length, b1) - 0.04
                if yb - ya > 0.3:
                    B.ex(p, keys[B.rng.randrange(3)], x + 0.04, min(x + width, a1) - 0.04, ya, yb, z0, z1)
                y += length
            x += width
            k += 1
    else:
        y, k = b0, 0
        while y < b1 - 0.1:
            x = a0 - (k % 3) * length / 3
            while x < a1 - 0.1:
                xa, xb = max(x, a0) + 0.04, min(x + length, a1) - 0.04
                if xb - xa > 0.3:
                    B.ex(p, keys[B.rng.randrange(3)], xa, xb, y + 0.04, min(y + width, b1) - 0.04, z0, z1)
                x += length
            y += width
            k += 1


def floors(B):
    piso = B.part(PFX + "Piso")
    plank_floor(B, piso, (X0 + 1, X1 - 1, Y0 + 1, Y1 - 1), FZ - 0.2, FZ, along="y")
    plank_floor(B, B.part(PFX + "Piso2"), (X0 + 1, X1 - 1, Y0 + 1, Y1 - 1), SL1 - 0.2, SL1, along="x",
                keys=("wd2", "fl3", "fl1"))


# ============================================================================= fachada
def door_frame(B, p, u0, u1, z0, zd, zt, transom=True):
    f, fd = "mint", "mint_d"
    B.fb(p, f, "-y", 0.0, u0, u0 + 0.35, -0.95, -0.15, z0, zt, exact=True)
    B.fb(p, f, "-y", 0.0, u1 - 0.35, u1, -0.95, -0.15, z0, zt, exact=True)
    B.fb(p, f, "-y", 0.0, u0 + 0.35, u1 - 0.35, -0.95, -0.15, zt - 0.35, zt, exact=True)
    B.fb(p, f, "-y", 0.0, u0 - 0.4, u0 + 0.02, -0.06, 0.3, z0, zt + 0.02, exact=True)
    B.fb(p, f, "-y", 0.0, u1 - 0.02, u1 + 0.4, -0.06, 0.3, z0, zt + 0.02, exact=True)
    B.fb(p, f, "-y", 0.0, u0 - 0.4, u1 + 0.4, -0.06, 0.32, zt + 0.02, zt + 0.42, j=0.015)
    if transom:
        B.fb(p, f, "-y", 0.0, u0 + 0.35, u1 - 0.35, -0.94, -0.16, zd, zd + 0.3, exact=True)
        B.fb(p, "glass", "-y", 0.0, u0 + 0.35, u1 - 0.35, -0.6, -0.5, zd + 0.3, zt - 0.35, exact=True)
        for k in (1, 2):
            uu = u0 + (u1 - u0) * k / 3
            B.fb(p, fd, "-y", 0.0, uu - 0.1, uu + 0.1, -0.7, -0.4, zd + 0.25, zt - 0.3, exact=True)
    m = (u0 + u1) / 2
    B.fb(p, "gold", "-y", 0.0, m - 0.06, m + 0.06, -1.3, -0.85, zd - 0.45, zd + 0.15, j=0.01)  # sininho (suporte)
    B.fb(p, "gold", "-y", 0.0, m - 0.25, m + 0.25, -1.4, -1.0, zd - 0.95, zd - 0.45, j=0.01)
    B.fb(p, "gold", "-y", 0.0, m - 0.08, m + 0.08, -1.28, -1.12, zd - 1.15, zd - 0.9, j=0.01)


def open_leaf(B, p, xa, xb, y0, y1, z0, zd):
    """Folha de porta de vidro aberta para dentro (perpendicular a parede)."""
    f, fd = "mint", "mint_d"
    B.bx(p, f, xa, xb, y0, y1, z0, z0 + 0.7, j=0.015)
    B.bx(p, f, xa, xb, y0, y1, zd - 0.35, zd, j=0.015)
    B.bx(p, f, xa, xb, y0, y0 + 0.35, z0 + 0.68, zd - 0.33, j=0.015)
    B.bx(p, f, xa, xb, y1 - 0.35, y1, z0 + 0.68, zd - 0.33, j=0.015)
    xm = (xa + xb) / 2
    B.bx(p, "glass", xm - 0.04, xm + 0.04, y0 + 0.3, y1 - 0.3, z0 + 0.65, zd - 0.3, j=0.01)
    h = zd - z0 - 1.05
    for zm in (z0 + 0.7 + h / 3, z0 + 0.7 + 2 * h / 3):
        B.bx(p, fd, xa + 0.05, xb - 0.05, y0 + 0.33, y1 - 0.33, zm - 0.09, zm + 0.09, j=0.01)
    ym = (y0 + y1) / 2
    B.bx(p, fd, xa + 0.05, xb - 0.05, ym - 0.09, ym + 0.09, z0 + 0.68, zd - 0.33, j=0.01)
    for xx in (xa - 0.14, xb - 0.03):
        B.bx(p, "gold", xx, xx + 0.17, y1 - 0.3, y1 - 0.12, z0 + 3.4, z0 + 5.0, j=0.01)


def pilaster(B, p, face, fp, u0, u1, z0=3.0, z1=24.7):
    B.fb(p, "cr2", face, fp, u0, u1, -0.06, 0.4, z0, z1)
    B.fb(p, "cr3", face, fp, u0 - 0.1, u1 + 0.1, -0.06, 0.5, z0, z0 + 0.45)  # base


def awning_wide(B, p, u0, u1, zt, steps=9, supports=()):
    """Toldo listrado largo (porta + vitrines) com sanefa de borda ondulada: cada listra termina numa lingua
    arredondada em 3 degraus. Laterais fechadas em degraus e escoras so nas pilastras."""
    face, fp = "-y", Y0
    ze = zt - (steps - 1) * 0.22 - 0.24
    nf = (steps - 1) * 0.5 + 0.6
    i, u = 0, u0
    while u < u1 - 0.05:
        b = min(u + 1.0, u1)
        key = "aw_r" if i % 2 == 0 else "aw_w"
        for k in range(steps):
            B.fb(p, key, face, fp, u, b, k * 0.5 - 0.06, k * 0.5 + 0.6, zt - k * 0.22 - 0.24, zt - k * 0.22, j=0.015)
        m = (u + b) / 2
        B.fb(p, key, face, fp, u + 0.02, b - 0.02, nf - 0.22, nf - 0.02, ze - 0.35, ze + 0.1, j=0.015)
        B.fb(p, key, face, fp, m - 0.32, m + 0.32, nf - 0.2, nf - 0.04, ze - 0.62, ze - 0.3, j=0.015)
        B.fb(p, key, face, fp, m - 0.15, m + 0.15, nf - 0.18, nf - 0.06, ze - 0.8, ze - 0.57, j=0.015)
        u, i = b, i + 1
    for k in range(steps - 1):  # bochechas laterais (triangulo em degraus sob as placas)
        zt_k = zt - k * 0.22 - 0.2
        if zt_k - ze > 0.15:
            for a, b in ((u0 - 0.08, u0 + 0.06), (u1 - 0.06, u1 + 0.08)):
                B.fb(p, "aw_r", face, fp, a, b, k * 0.5 - 0.06, k * 0.5 + 0.5, ze, zt_k, j=0.015)
    B.fb(p, "blk", face, fp, u0 - 0.05, u1 + 0.05, -0.06, 0.25, zt - 0.05, zt + 0.35, j=0.015)
    for uu, n0 in supports:
        B.fb(p, "blk", face, fp, uu - 0.1, uu + 0.1, n0, nf - 0.3, ze - 0.3, ze - 0.12, j=0.015)
        B.fb(p, "blk", face, fp, uu - 0.1, uu + 0.1, n0, n0 + 0.3, ze - 1.6, ze - 0.12, j=0.015)
        for k in range(4):
            B.fb(p, "blk", face, fp, uu - 0.08, uu + 0.08, n0 + 0.25 + k * 0.35, n0 + 0.65 + k * 0.35,
                 ze - 1.45 + k * 0.35, ze - 1.02 + k * 0.35, j=0.015)


def facade(B):
    fac = B.part(PFX + "Fachada")
    rod = B.part(PFX + "Rodape")
    cai = B.part(PFX + "Caixilhos")
    cor = B.part(PFX + "Cornija")
    # rodape de tijolo (3 fiadas, a de cima mais clara) nas 4 faces
    e = 0.06  # tijolos param 0.06 antes do canto: a ponta nunca fica coplanar com a parede vizinha
    for face, fp, u0, u1, skips in (("-y", Y0, X0 + e, X1 - e, [(DOOR_G[0] - 0.45, DOOR_G[1] + 0.45, 0, 3.0)]),
                                     ("+y", Y1, X0 + e, X1 - e, [(-16.0, -11.0, 0, 3.0)]),
                                     ("-x", X0, Y0 + e, Y1 - e, []), ("+x", X1, Y0 + e, Y1 - e, [])):
        va.brick_face(B, rod, face, fp, u0, u1, 0.0, 2.0, skips, ground=1.0, style=BR)
        va.brick_face(B, rod, face, fp, u0, u1, 2.0, 3.0, skips, ground=0.0, style=BRL)
    # pilastras (cantos + entre os vaos)
    for x in (X0 - 0.4, X1 - 1.4):
        pilaster(B, fac, "-y", Y0, x, x + 1.8)
        pilaster(B, fac, "+y", Y1, x, x + 1.8)
    for y in (Y0 - 0.4, Y1 - 1.4):
        pilaster(B, fac, "-x", X0, y, y + 1.8)
        pilaster(B, fac, "+x", X1, y, y + 1.8)
    for x in (-6.2, 4.6):
        pilaster(B, fac, "-y", Y0, x, x + 1.6)
    for y in SIDE_PIERS:
        pilaster(B, fac, "-x", X0, y, y + 1.6)
        pilaster(B, fac, "+x", X1, y, y + 1.6)
    for x in (-10.8, 0.2, 9.2):
        pilaster(B, fac, "+y", Y1, x, x + 1.6)
    # faixa no nivel da laje nas faces sem terraco
    B.fb(fac, "cr2", "-x", X0, Y0 + 1.4, Y1 - 1.4, -0.06, 0.3, SL0, SL1 - 0.2)
    B.fb(fac, "cr2", "+y", Y1, X0 + 1.4, X1 - 1.4, -0.06, 0.3, SL0, SL1 - 0.2)
    # janelas
    for w in WF_G:
        va.window(B, cai, "-y", Y0, *w, cols=3, rows=2, lintel=False, sill=True, box=False, style=W_STYLE)
    for w in WF_U:
        va.window(B, cai, "-y", Y0, *w, cols=3, rows=3, lintel=False, sill=True, box=False, style=W_STYLE)
    for w in WR_G + WR_U:
        va.window(B, cai, "+x", X1, *w, cols=2, rows=3 if w[2] > 14 else 2, lintel=False, sill=True, box=False,
                  style=W_STYLE)
    for w in WL_G + WL_U:
        va.window(B, cai, "-x", X0, *w, cols=2, rows=3 if w[2] > 14 else 2, lintel=False, sill=True, box=False,
                  style=W_STYLE)
    for w in WB_G + WB_U:
        va.window(B, cai, "+y", Y1, *w, cols=2, rows=2, lintel=False, sill=True, box=False, style=W_STYLE)
    # portas: terreo (com bandeira) e terraco; folhas abertas para dentro
    door_frame(B, cai, DOOR_G[0], DOOR_G[1], FZ, 9.6, DOOR_G[3], transom=True)
    door_frame(B, cai, DOOR_U[0], DOOR_U[1], SL1, 21.6, DOOR_U[3], transom=False)
    for z0, zd in ((FZ, 9.6), (SL1, 21.6)):
        open_leaf(B, cai, -3.15, -2.85, 1.0, 4.15, z0, zd)
        open_leaf(B, cai, 2.85, 3.15, 1.0, 4.15, z0, zd)
    # porta de servico fechada nos fundos (so desenho)
    for a, b in ((-15.4, -13.5), (-13.4, -11.5)):
        B.fb(cai, "mint_d", "+y", Y1, a, b, -0.06, 0.2, FZ, 8.4, exact=True)
        B.fb(cai, "mint", "+y", Y1, a + 0.3, b - 0.3, 0.15, 0.3, 1.4, 7.6, j=0.015)
    B.fb(cai, "mint", "+y", Y1, -15.8, -11.1, -0.06, 0.3, 8.4, 8.8, j=0.015)
    B.fb(cai, "gold", "+y", Y1, -13.7, -13.55, 0.15, 0.45, 4.2, 5.2, j=0.01)
    # toldo listrado largo (porta + as duas vitrines), borda ondulada, escoras nas pilastras
    awning_wide(B, fac, -17.0, 17.0, 12.25, supports=((-16.8, 0.38), (-5.4, 0.38), (5.4, 0.38), (16.8, 0.38)))
    # cornija em degraus, platibanda, capa com studs
    va.cornice(B, cor, (X0, X1, Y0, Y1), 24.7, layers=((0.5, 0.3), (0.6, 0.6), (0.5, 0.9)),
               keys=("cr2", "cr3", "cr2"), dentils=False)
    cap = ((X0 - 0.3, X1 + 0.3, Y0 - 0.3, Y0 + 1.3), (X0 - 0.3, X1 + 0.3, Y1 - 1.3, Y1 + 0.3),
           (X0 - 0.3, X0 + 1.3, Y0 + 1.3, Y1 - 1.3), (X1 - 1.3, X1 + 0.3, Y0 + 1.3, Y1 - 1.3))
    for x0, x1, y0, y1 in cap:
        B.ex(cor, "cr2", x0, x1, y0, y1, PZ, PZ + 0.4)
    for x in [X0 + 0.5 + i for i in range(36)]:
        for y in (Y0 + 0.5, Y1 - 0.5):
            B.disc(cor, "cr1", x, y, 0.3, PZ + 0.35, PZ + 0.62, j=0.01)
    for y in [Y0 + 1.5 + i for i in range(24)]:
        for x in (X0 + 0.5, X1 - 0.5):
            B.disc(cor, "cr1", x, y, 0.3, PZ + 0.35, PZ + 0.62, j=0.01)


def roof(B):
    tel = B.part(PFX + "Telhado")
    x = X0 + 1
    while x < X1 - 1.01:
        y = Y0 + 1
        while y < Y1 - 1.01:
            B.ex(tel, ("rf1", "rf2", "rf3")[B.rng.randrange(3)], x + 0.04, min(x + 2, X1 - 1) - 0.04, y + 0.04,
                 min(y + 2, Y1 - 1) - 0.04, RZ1 - 0.06, RZ1 + 0.14)
            y += 2
        x += 2


# ============================================================================= letreiro
SIGN_Y, SIGN_W, SIGN_H, SIGN_Z0 = 7.0, 25.0, 7.0, 28.4
va.FONT["@"] = ["010100", "101000", "000000", "111110", "111101", "111101", "111110", "011100", "111111"]


def stadium_half(w, h, z0, zc):
    r = h / 2
    dz = abs(zc - (z0 + r))
    return w / 2 - r + math.sqrt(max(r * r - dz * dz, 0.0))


def sign(B):
    p = B.part(PFX + "Letreiro")
    fp, w, h, z0 = SIGN_Y, SIGN_W, SIGN_H, SIGN_Z0
    bk = fp + 0.6  # verso da placa marrom
    wi, hi, zi0 = w - 1.4, h - 1.4, z0 + 0.7
    dz = 0.25  # fiadas de 0.25: oval bem mais redondo
    z = z0
    while z < z0 + h - 0.01:
        zc = z + dz / 2
        wo = stadium_half(w, h, z0, zc)
        if zi0 < zc < zi0 + hi:
            wn = stadium_half(wi, hi, zi0, zc)
            B.fb(p, "cr1", "-y", fp, -wo, -wn, -0.85, 0.25, z, z + dz, exact=True)
            B.fb(p, "cr1", "-y", fp, wn, wo, -0.85, 0.25, z, z + dz, exact=True)
            B.fb(p, "sign", "-y", fp, -wn, wn, -0.6, 0.0, z, z + dz, exact=True)
        else:
            B.fb(p, "cr1", "-y", fp, -wo, wo, -0.85, 0.25, z, z + dz, exact=True)
        z += dz
    # contorno de neon nos dois lados: arcos laterais + barras retas em cima e embaixo
    flat = wi / 2 - hi / 2
    for face, pl in (("-y", fp), ("+y", bk)):
        z = zi0 + 0.45
        while z < zi0 + hi - 0.45:
            zc = z + dz / 2
            wn = stadium_half(wi, hi, zi0, zc) - 0.35
            for sg in (-1, 1):
                a, b = sg * wn, sg * (wn - 0.22)
                B.fb(p, "neon", face, pl, min(a, b), max(a, b), -0.1, 0.12, z, z + dz, j=0.01)
            z += dz
        for zb in (zi0 + 0.22, zi0 + hi - 0.42):
            B.fb(p, "neon", face, pl, -flat, flat, -0.1, 0.12, zb, zb + 0.2, j=0.01)
    va.text(B, p, "neon", "-y", fp, -1.9, 30.15, "COFFEE", 0.7, -0.1, 0.3)
    va.text(B, p, "neon", "-y", fp, 8.6, 29.55, "@", 0.45, -0.1, 0.3)
    va.text(B, p, "neon", "+y", bk, 1.9, 30.15, "COFFEE", 0.7, -0.1, 0.3)  # verso: visto dos fundos/estrada
    va.text(B, p, "neon", "+y", bk, -8.6, 29.55, "@", 0.45, -0.1, 0.3)
    # pernas pretas sob a placa (nada atras: o verso fica limpo)
    for x in (-7.5, -2.5, 2.5, 7.5):
        B.bx(p, "blk", x - 0.25, x + 0.25, fp + 0.05, fp + 0.55, RZ1 + 0.1, z0 + 0.3, j=0.02)
        B.bx(p, "blk", x - 0.6, x + 0.6, fp - 0.3, fp + 0.9, RZ1 + 0.1, RZ1 + 0.35, j=0.02)
    B.bx(p, "blk", -7.75, 7.75, fp + 0.12, fp + 0.48, RZ1 + 1.1, RZ1 + 1.4, j=0.02)
    for nm, y in (("Letreiro_Frente", fp - 2.5), ("Letreiro_Verso", bk + 2.5)):
        B.light(nm, "PointLight", (0.0, y, z0 + 3.5), color="#FFE2A8", brightness=1.0, rng=12, night_only=True)
    B.light("Letreiro_Brilho", "SurfaceLight", (0.0, fp + 0.3, z0 + h / 2), color="#FFE2A8", brightness=0.6, rng=8,
            night_only=True, size=[w - 3.0, h - 2.0, 0.2], faces=["Front", "Back"], angle=120)


# ============================================================================= terraco, gradil, escada
def rail_x(B, p, x0, x1, y, z):
    n = max(2, round((x1 - x0) / 1.1))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        big = i in (0, n) or i % 5 == 0
        r = 0.35 if big else 0.22
        B.bx(p, "blk", x - r, x + r, y - r, y + r, z - 0.05, z + 3.2 + (0.15 if big else 0.0), j=0.02)
    B.bx(p, "blk", x0 - 0.25, x1 + 0.25, y - 0.25, y + 0.25, z + 3.05, z + 3.4, j=0.02)
    B.bx(p, "blk", x0, x1, y - 0.15, y + 0.15, z + 0.35, z + 0.6, j=0.02)
    coll("Gradil", x0 - 0.25, x1 + 0.25, y - 0.25, y + 0.25, z, z + 3.4)


def rail_y(B, p, y0, y1, x, z):
    n = max(2, round((y1 - y0) / 1.1))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        big = i in (0, n) or i % 5 == 0
        r = 0.35 if big else 0.22
        B.bx(p, "blk", x - r, x + r, y - r, y + r, z - 0.05, z + 3.2 + (0.15 if big else 0.0), j=0.02)
    B.bx(p, "blk", x - 0.25, x + 0.25, y0 - 0.25, y1 + 0.25, z + 3.05, z + 3.4, j=0.02)
    B.bx(p, "blk", x - 0.15, x + 0.15, y0, y1, z + 0.35, z + 0.6, j=0.02)
    coll("Gradil", x - 0.25, x + 0.25, y0 - 0.25, y1 + 0.25, z, z + 3.4)


def bracket(B, p, face, fp, u, z_top=DZ0, reach=4.6, n0=0.38):
    """Mao-francesa preta (voxel): chapa na pilastra, braco sob o deck e diagonal em degraus a 45 graus."""
    B.fb(p, "blk", face, fp, u - 0.25, u + 0.25, n0, n0 + 0.4, z_top - 4.4, z_top + 0.02, j=0.015)
    B.fb(p, "blk", face, fp, u - 0.25, u + 0.25, n0, reach, z_top - 0.45, z_top + 0.02, j=0.015)
    for k in range(6):
        a, zb = n0 + 0.3 + k * 0.62, z_top - 4.1 + k * 0.62
        B.fb(p, "blk2", face, fp, u - 0.18, u + 0.18, a, a + 0.75, zb, zb + 0.75, j=0.015)


def terrace(B):
    ter = B.part(PFX + "Terraco")
    gra = B.part(PFX + "Gradil")
    B.ex(ter, "cr2", X0, TX, TD, Y0, DZ0, SL1 - 0.14)
    B.ex(ter, "cr2", X1, TX, Y0, Y1, DZ0, SL1 - 0.14)
    B.fb(ter, "cr3", "-y", TD, X0 - 0.05, TX + 0.05, -0.06, 0.18, DZ0 + 0.1, DZ0 + 0.45, j=0.015)
    B.fb(ter, "cr3", "+x", TX, TD + 0.1, Y1 + 0.05, -0.06, 0.18, DZ0 + 0.1, DZ0 + 0.45, j=0.015)
    plank_floor(B, ter, (X0, TX, TD, Y0), SL1 - 0.2, SL1, along="x", keys=("wd1", "wd2", "fl2"), length=7.0)
    plank_floor(B, ter, (X1, TX, Y0, Y1), SL1 - 0.2, SL1, along="y", keys=("wd1", "wd2", "fl2"), length=7.0)
    coll("Terraco", X0, TX, TD, Y0, DZ0, SL1)
    coll("Terraco", X1, TX, Y0, Y1, DZ0, SL1)
    for u in (-17.5, 17.5):  # maos-francesas nas pilastras de canto (o toldo ocupa o meio da frente)
        bracket(B, ter, "-y", Y0, u)
    for u in (0.5, SIDE_PIERS[0] + 0.8, SIDE_PIERS[1] + 0.8, 25.5):
        bracket(B, ter, "+x", X1, u)
    rail_x(B, gra, X0 + 0.25, TX - 0.25, TD + 0.25, SL1)
    rail_y(B, gra, TD + 0.25, Y0, X0 + 0.25, SL1)
    rail_y(B, gra, TD + 0.25, LND[2], TX - 0.25, SL1)
    rail_x(B, gra, X1, LND[1] - 0.25, Y1 - 0.25, SL1)
    # varal de luzinhas sob o terraco (frente e lateral)
    luz = B.part(PFX + "Luzes")
    zt = DZ0 - 0.05
    pts = [(-17.5, TD + 0.4, zt), (-6.0, TD + 0.4, zt), (6.0, TD + 0.4, zt), (17.5, TD + 0.4, zt),
           (TX - 0.4, TD + 0.4, zt), (TX - 0.4, 8.0, zt), (TX - 0.4, 20.0, zt)]
    va.string_lights(B, luz, luz, pts, sag=0.7, steps=24, every=3, light_every=3, bulb="lamp", wire="blk",
                     light_color="#FFC870")
    for d in B.lights:
        if d["name"].startswith("String_"):
            d["night_only"] = True


def stairs(B):
    p = B.part(PFX + "Escada")
    for i in range(1, ST_N + 1):
        y0, y1 = STY0 + (i - 1) * ST_T, STY0 + i * ST_T
        B.ex(p, ("wd1", "wd2")[i % 2], STX0 + 0.3, STX1 - 0.3, y0 + 0.05, y1 - 0.05, i - 0.3, i)
        for xa in (STX0, STX1 - 0.3):
            B.ex(p, "blk", xa, xa + 0.3, y0, y1, max(i - 1.4, 0.0), i + 0.25)
            for k in range(3):
                B.bx(p, "blk", xa + 0.03, xa + 0.27, y0 + k * 0.5, y0 + (k + 1) * 0.5, i + 2.9 + k / 3,
                     i + 3.4 + k / 3, j=0.02)
            B.bx(p, "blk", xa + 0.05, xa + 0.25, y0 + 0.6, y0 + 0.85, i + 0.2, i + 3.3, j=0.02)
            coll("EscadaCorrimao", xa, xa + 0.3, y0, y1, i, i + 3.35)
        coll("Escada", STX0, STX1, y0, y1, max(i - 1.0, 0.0), i)
    lx0, lx1, ly0, ly1 = LND
    B.ex(p, "blk", lx0 + 0.05, lx1, ly0, ly1, DZ0 + 0.4, SL1 - 0.14)
    plank_floor(B, p, (lx0, lx1, ly0, ly1), SL1 - 0.2, SL1, along="y", keys=("wd1", "wd2", "fl2"), length=5.0)
    for x, y in ((lx0 + 0.55, ly0 + 0.55), (lx1 - 0.5, ly0 + 0.55), (lx1 - 0.5, ly1 - 0.5)):
        B.bx(p, "blk", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.0, DZ0 + 0.45, j=0.02)
        B.bx(p, "blk2", x - 0.62, x + 0.62, y - 0.62, y + 0.62, 0.0, 0.35, j=0.02)
        coll("Patamar", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.0, DZ0 + 0.45)
    coll("Patamar", lx0, lx1, ly0, ly1, DZ0 + 0.4, SL1)
    gra = B.part(PFX + "Gradil")
    rail_y(B, gra, ly0, ly1 - 0.25, lx1 - 0.25, SL1)


# ============================================================================= patio e plinto
def tiles(B, cal, area, skip, top=0.0):
    """Placas ~4x4 em 3 cinzas sorteados, fiadas desencontradas (meia placa), junta fina de 0.1."""
    a0, a1, b0, b1 = area
    y, row = b0, 0
    while y < b1 - 0.1:
        x = a0 - (2.0 if row % 2 else 0.0)
        while x < a1 - 0.1:
            xa, xb, ya, yb = max(x, a0) + 0.05, min(x + 4, a1) - 0.05, y + 0.05, min(y + 4, b1) - 0.05
            if xb - xa > 0.3:
                for q in va.rect_minus(xa, xb, ya, yb, skip, g=0.05):
                    if q[1] - q[0] > 0.3 and q[3] - q[2] > 0.3:
                        B.ex(cal, ("pv1", "pv2", "pv3")[B.rng.randrange(3)], q[0], q[1], q[2], q[3], top - 0.3, top)
            x += 4
        y += 4
        row += 1


def plaza(B):
    cal = B.part(PFX + "Calcada")
    px0, px1, py0, py1 = PLAZA
    bld = (X0, X1, Y0, Y1)
    for a0, a1, b0, b1 in va.rect_minus(px0, px1, py0, py1, [bld]):
        B.ex(cal, "pv_d", a0, a1, b0, b1, GZ0, -0.25)
    tiles(B, cal, PLAZA, [bld])
    coll("Calcada", px0, px1, py0, py1, GZ1, 0.0)
    # caminho reto ate a escadaria da fundacao (degraus baixos no fim)
    for ya, yb, top in WALK_STEPS:
        B.ex(cal, "pv_d", WALK[0], WALK[1], ya, yb, GZ0, top - 0.25)
        tiles(B, cal, (WALK[0], WALK[1], ya, yb), [], top)
        coll("Caminho", WALK[0], WALK[1], ya, yb, GZ0, top)
    # mancha de pedra irregular, mais escura, ao pe da escada (por cima das placas)
    cx, cy, g = 25.3, -1.2, 0.8
    x = cx - 5.2
    while x < cx + 5.0:
        y = cy - 4.0
        while y < cy + 3.8:
            dx, dy = (x + g / 2 - cx) / 4.4, (y + g / 2 - cy) / 3.2
            wob = 0.2 * math.sin(x * 1.7 + y * 0.9) + 0.14 * math.sin(y * 2.3 - x * 0.6)
            if dx * dx + dy * dy < 1.0 + wob - B.rng.random() * 0.15:
                B.ex(cal, ("st1", "st2", "st3")[B.rng.randrange(3)], x + 0.06, x + g - 0.06, y + 0.06, y + g - 0.06,
                     -0.08, B.rng.choice((0.03, 0.05, 0.07)))
            y += g
        x += g
    grass(B)


def grass(B):
    """Grama igual a do mapa (M_Barrier_Grass*: manchas grandes em 3 verdes, com studs) sobre o topo da fundacao
    de pedra do mapa, + tufos, flores e moitinhas soltas (GramaDeco, sem colisao)."""
    gram = B.part(PFX + "Gramado")
    deco = B.part(PFX + "GramaDeco")
    holes = [PLAZA, (WALK[0], WALK[1], FOUND[2] - 1.0, PLAZA[2])]
    ph = [B.rng.uniform(0.0, 6.28) for _ in range(4)]
    tops = (("gd", GZ1 - 0.03), ("gm", GZ1), ("gs", GZ1 + 0.03))

    def cls(x, y):
        v = (math.sin(x * 0.09 + ph[0]) + math.sin(y * 0.11 + ph[1]) + 0.7 * math.sin((x + y) * 0.19 + ph[2])
             + 0.5 * math.sin((x - y) * 0.23 + ph[3]))
        return 0 if v < -0.8 else (2 if v > 0.9 else 1)

    def emit(r, y, yb):
        k, zt = tops[r[2]]
        B.ex(gram, k, r[0], r[1], y, yb, GZ0, zt)

    for a0, a1, b0, b1 in va.rect_minus(*FOUND, holes):
        y = b0
        while y < b1 - 0.05:
            yb = min(math.floor(y / 2.0) * 2.0 + 2.0, b1)
            x, run = a0, None
            while x < a1 - 0.05:
                xb = min(math.floor(x / 2.0) * 2.0 + 2.0, a1)
                c = cls(x + 1.0, y + 1.0)
                if B.rng.random() < 0.07:
                    c = B.rng.randrange(3)
                if run and run[2] == c:
                    run[1] = xb
                else:
                    if run:
                        emit(run, y, yb)
                    run = [x, xb, c]
                x = xb
            emit(run, y, yb)
            y = yb
    coll("Gramado", FOUND[0], FOUND[1], FOUND[2], FOUND[3], GZ0 - 0.4, GZ1)
    # tufos, flores e moitinhas (como no resto do mapa)
    zb = GZ1 - 0.08
    nt = nf = nb = tries = 0
    while (nt < 170 or nf < 55 or nb < 14) and tries < 6000:
        tries += 1
        x = B.rng.uniform(FOUND[0] + 0.8, FOUND[1] - 0.8)
        y = B.rng.uniform(FOUND[2] + 0.8, FOUND[3] - 0.8)
        if any(h[0] - 0.8 < x < h[1] + 0.8 and h[2] - 0.8 < y < h[3] + 0.8 for h in holes):
            continue
        r = B.rng.random()
        if nt < 170 and r < 0.66:
            for _ in range(B.rng.choice((2, 3, 3))):
                dx, dy, hh = B.rng.uniform(-0.3, 0.3), B.rng.uniform(-0.3, 0.3), B.rng.uniform(0.5, 1.25)
                B.bx(deco, ("gt1", "gt2")[B.rng.randrange(2)], x + dx - 0.07, x + dx + 0.07, y + dy - 0.07,
                     y + dy + 0.07, zb, GZ1 + hh, j=0.01)
            nt += 1
        elif nf < 55 and r < 0.93:
            fk = ("fo", "fp", "fr", "fy", "fw")[B.rng.randrange(5)]
            for dx, dy in ((0.0, 0.0), (B.rng.uniform(0.35, 0.6), B.rng.uniform(-0.5, 0.5)))[:B.rng.choice((1, 2))]:
                hh = B.rng.uniform(0.55, 0.85)
                B.bx(deco, "lf2", x + dx - 0.05, x + dx + 0.05, y + dy - 0.05, y + dy + 0.05, zb, GZ1 + hh, j=0.01)
                B.bx(deco, fk, x + dx - 0.18, x + dx + 0.18, y + dy - 0.18, y + dy + 0.18, GZ1 + hh - 0.05,
                     GZ1 + hh + 0.28, j=0.01)
            nf += 1
        elif nb < 14:
            s = B.rng.uniform(0.45, 0.7)
            B.bx(deco, ("ol3", "ol2")[B.rng.randrange(2)], x - s, x + s, y - s, y + s, zb, GZ1 + s * 1.4, j=0.02)
            B.bx(deco, "ol4", x - s * 0.6, x + s * 0.6, y - s * 0.6, y + s * 0.6, GZ1 + s * 1.35, GZ1 + s * 1.65,
                 j=0.02)
            nb += 1


# ============================================================================= prototipos
PROTO_SEATS = {
    "CadeiraPreta": [(0.0, 0.0, 2.0, 0.0, -1.0, 1.5, 1.4)],
    "CadeiraMadeira": [(0.0, 0.0, 2.0, 0.0, -1.0, 1.5, 1.4)],
    "Sofa": [(-1.35, -0.25, 2.0, 0.0, -1.0, 2.3, 1.3), (1.35, -0.25, 2.0, 0.0, -1.0, 2.3, 1.3)],
    "Banqueta": [(0.0, 0.0, 2.9, 0.0, -1.0, 1.2, 1.2)],
}
PROTO_COLL = {
    "CadeiraPreta": [(-0.85, 0.85, -0.85, 0.85, 0.0, 2.0), (-0.85, 0.85, 0.5, 0.85, 2.0, 4.2)],
    "CadeiraMadeira": [(-0.85, 0.85, -0.85, 0.85, 0.0, 2.0), (-0.85, 0.85, 0.5, 0.85, 2.0, 4.2)],
    "MesaBistro": [(-1.25, 1.25, -1.25, 1.25, 0.0, 2.8)],
    "GuardaSol": [(-0.2, 0.2, -0.2, 0.2, 0.0, 6.2)],
    "GuardaSolGrande": [(-0.2, 0.2, -0.2, 0.2, 0.0, 6.2)],
    "Vaso": [(-0.8, 0.8, -0.8, 0.8, 0.0, 1.5)],
    "Grade": [(-2.0, 2.0, -0.15, 0.15, 0.0, 2.8)],
    "Poste": [(-0.7, 0.7, -0.7, 0.7, 0.0, 10.6)],
    "Sofa": [(-2.8, 2.8, -0.95, 0.5, 0.0, 2.0), (-2.8, 2.8, 0.5, 0.95, 0.0, 4.6)],
    "MesaBooth": [(-2.2, 2.2, -1.1, 1.1, 0.0, 2.8)],
    "Banqueta": [(-0.7, 0.7, -0.7, 0.7, 0.0, 2.9)],
}


def proto_chair(B, p, wood=False):
    a, b = ("lw1", "lw2") if wood else ("blk", "blk2")
    for x in (-0.65, 0.65):
        B.bx(p, a, x - 0.12, x + 0.12, -0.77, -0.53, 0.0, 1.8, j=0.01)
        B.bx(p, a, x - 0.12, x + 0.12, 0.53, 0.77, 0.0, 4.2, j=0.01)
    B.bx(p, b, -0.85, 0.85, -0.85, 0.85, 1.75, 2.0, j=0.01)
    B.bx(p, a, -0.6, 0.6, -0.72, -0.58, 0.6, 0.78, j=0.01)
    B.bx(p, a, -0.6, 0.6, 0.58, 0.72, 0.6, 0.78, j=0.01)
    B.bx(p, b, -0.8, 0.8, 0.55, 0.75, 3.75, 4.1, j=0.01)
    if wood:
        for x in (-0.3, 0.0, 0.3):
            B.bx(p, b, x - 0.08, x + 0.08, 0.58, 0.72, 2.0, 3.78, j=0.01)
    else:
        B.bx(p, b, -0.6, 0.6, 0.58, 0.72, 2.85, 3.1, j=0.01)


def proto_table(B, p):
    B.disc(p, "blk2", 0, 0, 1.25, 2.55, 2.8)
    B.bx(p, "blk", -0.15, 0.15, -0.15, 0.15, 0.2, 2.6, j=0.01)
    B.disc(p, "blk", 0, 0, 0.75, 0.0, 0.22)
    B.bx(p, "aw_w", 0.25, 0.6, -0.4, -0.05, 2.78, 3.15, j=0.01)
    B.bx(p, "coffee", 0.3, 0.55, -0.35, -0.1, 3.1, 3.17, j=0.005)
    B.bx(p, "aw_w", 0.6, 0.72, -0.3, -0.15, 2.85, 3.05, j=0.005)


def proto_umbrella(B, p, radius=2.4):
    va.umbrella(B, p, 0.0, 0.0, 6.2, radius=radius, layers=5 if radius < 2.8 else 6, style=UMB)
    B.bx(p, "blk", -0.1, 0.1, -0.1, 0.1, 0.02, 4.2, j=0.01)
    B.disc(p, "blk", 0, 0, 0.55, 0.02, 0.32)


def proto_pot(B, p):
    B.bx(p, "tc1", -0.7, 0.7, -0.7, 0.7, 0.0, 1.25, j=0.01)
    B.bx(p, "tc2", -0.82, 0.82, -0.82, 0.82, 1.2, 1.5, j=0.01)
    B.bx(p, "soil", -0.6, 0.6, -0.6, 0.6, 1.3, 1.55, j=0.01)
    rng = B.rng
    for i, (dx, dy, h) in enumerate(((0, 0, 3.2), (-0.45, 0.3, 2.5), (0.4, -0.35, 2.7), (0.35, 0.45, 2.3),
                                     (-0.4, -0.4, 2.4))):
        k = ("lf1", "lf2", "lf3")[i % 3]
        B.bx(p, "lf2", dx - 0.08, dx + 0.08, dy - 0.08, dy + 0.08, 1.45, h - 0.3, j=0.01)
        B.bx(p, k, dx - 0.45, dx + 0.45, dy - 0.2, dy + 0.2, h - 0.5, h - 0.25, j=0.01)
        B.bx(p, k, dx - 0.2, dx + 0.2, dy - 0.45, dy + 0.45, h - 0.4, h - 0.1, j=0.01)
        if rng.random() < 0.5:
            B.bx(p, "lf3", dx - 0.15, dx + 0.15, dy - 0.15, dy + 0.15, h - 0.15, h, j=0.01)


def proto_fence(B, p):
    B.bx(p, "blk", -2.0, -1.7, -0.15, 0.15, 0.0, 2.8, j=0.01)
    B.bx(p, "blk", -2.05, -1.65, -0.2, 0.2, 2.8, 3.0, j=0.01)
    B.bx(p, "blk", -1.72, 2.0, -0.1, 0.1, 2.2, 2.45, j=0.01)
    B.bx(p, "blk", -1.72, 2.0, -0.1, 0.1, 0.5, 0.7, j=0.01)
    x = -1.25
    while x < 1.9:
        B.bx(p, "blk2", x - 0.09, x + 0.09, -0.07, 0.07, 0.68, 2.22, j=0.01)
        x += 0.55


def proto_lamppost(B, p):
    B.bx(p, "blk", -0.7, 0.7, -0.7, 0.7, 0.0, 0.35, j=0.01)
    B.bx(p, "blk2", -0.5, 0.5, -0.5, 0.5, 0.3, 0.8, j=0.01)
    B.bx(p, "blk", -0.25, 0.25, -0.25, 0.25, 0.75, 9.05, j=0.01)
    B.bx(p, "blk2", -0.4, 0.4, -0.4, 0.4, 5.0, 5.3, j=0.01)
    B.bx(p, "blk", -0.7, 0.7, -0.7, 0.7, 9.0, 9.25, j=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.bx(p, "blk", sx * 0.6 - 0.1, sx * 0.6 + 0.1, sy * 0.6 - 0.1, sy * 0.6 + 0.1, 9.2, 10.65, j=0.01)
    B.bx(p, "lamp", -0.5, 0.5, -0.5, 0.5, 9.25, 10.55, j=0.01)
    B.bx(p, "blk", -0.8, 0.8, -0.8, 0.8, 10.6, 10.9, j=0.01)
    B.bx(p, "blk", -0.5, 0.5, -0.5, 0.5, 10.85, 11.2, j=0.01)
    B.bx(p, "blk", -0.15, 0.15, -0.15, 0.15, 11.15, 11.6, j=0.01)


def proto_sofa(B, p):
    B.bx(p, "wd3", -2.8, 2.8, -0.9, 0.85, 0.0, 0.75, j=0.01)
    for a, b in ((-2.7, -0.03), (0.03, 2.7)):
        B.bx(p, "sofa", a, b, -0.95, 0.55, 0.7, 2.0, j=0.01)
    B.bx(p, "sofa2", -2.8, 2.8, 0.5, 0.95, 0.7, 4.3, j=0.01)
    B.bx(p, "sofa", -2.7, 2.7, 0.45, 0.9, 4.25, 4.6, j=0.01)
    for x in (-1.35, 1.35):
        B.bx(p, "sofa", x - 0.9, x + 0.9, 0.4, 0.55, 2.3, 3.9, j=0.01)


def proto_booth_table(B, p):
    B.bx(p, "wd2", -2.2, 2.2, -1.1, 1.1, 2.55, 2.8, j=0.01)
    B.bx(p, "wd3", -2.05, 2.05, -0.95, 0.95, 2.4, 2.58, j=0.01)
    B.bx(p, "blk", -0.2, 0.2, -0.2, 0.2, 0.15, 2.42, j=0.01)
    B.bx(p, "blk", -1.0, 1.0, -0.5, 0.5, 0.0, 0.18, j=0.01)
    for x, y in ((-1.2, -0.45), (1.2, 0.45)):
        B.bx(p, "aw_w", x - 0.18, x + 0.18, y - 0.18, y + 0.18, 2.78, 3.15, j=0.01)
        B.bx(p, "coffee", x - 0.13, x + 0.13, y - 0.13, y + 0.13, 3.1, 3.17, j=0.005)
    B.bx(p, "ps1", -0.3, 0.3, -0.25, 0.25, 2.78, 2.95, j=0.01)


def proto_stool(B, p):
    B.disc(p, "sofa", 0, 0, 0.65, 2.65, 2.9)
    B.disc(p, "blk", 0, 0, 0.5, 2.5, 2.68)
    B.bx(p, "blk", -0.12, 0.12, -0.12, 0.12, 0.2, 2.55, j=0.01)
    B.disc(p, "blk", 0, 0, 0.45, 1.0, 1.12)
    B.disc(p, "blk", 0, 0, 0.6, 0.0, 0.22)


PROTOS = {
    "CadeiraPreta": lambda B, p: proto_chair(B, p, False),
    "CadeiraMadeira": lambda B, p: proto_chair(B, p, True),
    "MesaBistro": proto_table, "GuardaSol": proto_umbrella,
    "GuardaSolGrande": lambda B, p: proto_umbrella(B, p, 3.0), "Vaso": proto_pot, "Grade": proto_fence,
    "Poste": proto_lamppost, "Sofa": proto_sofa, "MesaBooth": proto_booth_table, "Banqueta": proto_stool,
}


def place(proto, x, y, z=0.0, look=None, psi=0.0):
    if look is not None:
        psi = psi_for(*look)
    PLACE.append((proto, x, y, z, psi))
    for sx, sy, sz, lx, ly, w, d in PROTO_SEATS.get(proto, ()):
        ox, oy = rot2(sx, sy, psi)
        lx2, ly2 = rot2(lx, ly, psi)
        seat(proto, x + ox, y + oy, z + sz, round(lx2, 4), round(ly2, 4), w, d)
    for bx0, bx1, by0, by1, bz0, bz1 in PROTO_COLL.get(proto, ()):
        pts = [rot2(a, b, psi) for a in (bx0, bx1) for b in (by0, by1)]
        coll(proto, x + min(q[0] for q in pts), x + max(q[0] for q in pts), y + min(q[1] for q in pts),
             y + max(q[1] for q in pts), z + bz0, z + bz1)


def group(proto_chair_name, x, y, z, chairs, umbrella=False):
    """Mesa bistro + cadeiras em volta (lados: 'w','e','s','n') + guarda-sol opcional."""
    place("MesaBistro", x, y, z)
    for side in chairs:
        dx, dy = {"w": (-2.3, 0.0), "e": (2.3, 0.0), "s": (0.0, -2.3), "n": (0.0, 2.3)}[side]
        place(proto_chair_name, x + dx, y + dy, z, look=(-dx / 2.3, -dy / 2.3))
    if umbrella:
        place("GuardaSol" if z > 1.0 else "GuardaSolGrande", x, y, z)


def fence_line(x0, y0, x1, y1, end_post=True, flip=False):
    """Grade em modulos de 4 (comprimentos multiplos de 4). O poste do prototipo fica na ponta -u; flip=True gira
    180 graus (poste na ponta +u), para nao duplicar o poste do canto ja dado por outra linha."""
    n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 4.0))
    alongx = abs(x1 - x0) > abs(y1 - y0)
    for i in range(n):
        t = (i + 0.5) / n
        psi = (0.0 if alongx else 90.0) + (180.0 if flip else 0.0)
        place("Grade", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0.0, psi=psi)
    if not end_post:
        return None
    return (x0, y0) if flip else (x1, y1)


def layout():
    """Todas as instancias (patio em 3 ilhas cercadas, terraco, interiores). Assento no topo 2.0 (R6)."""
    ends = []
    # ilha esquerda, encostada na fachada oeste: 3 mesas, guarda-sol, grade em 3 lados (entrada pela frente)
    group("CadeiraPreta", -25.5, -5.0, 0.0, "wes", umbrella=True)
    group("CadeiraPreta", -25.5, 2.5, 0.0, "we")
    group("CadeiraPreta", -25.5, 9.0, 0.0, "wen")
    ends.append(fence_line(-32.0, -11.0, -32.0, 13.0))
    ends.append(fence_line(-32.0, -11.0, -24.0, -11.0, flip=True, end_post=False))
    ends.append(fence_line(-32.0, 13.0, -20.0, 13.0, flip=True, end_post=False))
    for x, y in ((-33.2, -12.2), (-22.9, -11.6), (-33.2, 14.2), (-19.2, 14.1)):
        place("Vaso", x, y, 0.0)
    # ilha da frente, ao lado da porta: 2 mesas + guarda-sol, grade na frente e no lado do caminho
    group("CadeiraPreta", -12.5, -8.5, 0.0, "wes", umbrella=True)
    group("CadeiraPreta", -12.5, -2.6, 0.0, "we")
    ends.append(fence_line(-17.0, -13.0, -9.0, -13.0, end_post=False))
    ends.append(fence_line(-9.0, -13.0, -9.0, -5.0))
    for x, y in ((-18.2, -13.9), (-9.0, -3.9)):
        place("Vaso", x, y, 0.0)
    # ilha da direita, perto da escada: 2 mesas de madeira clara + guarda-sol, banco e arvore, grade em 3 lados
    group("CadeiraMadeira", 33.5, -6.0, 0.0, "wes", umbrella=True)
    group("CadeiraMadeira", 33.5, 1.5, 0.0, "wen")
    ends.append(fence_line(39.5, -11.0, 39.5, 13.0))
    ends.append(fence_line(31.5, -11.0, 39.5, -11.0, end_post=False))
    ends.append(fence_line(31.5, 13.0, 39.5, 13.0, end_post=False))
    for x, y in ((30.4, -11.7), (40.7, -12.2), (40.7, 14.2), (30.4, 13.7)):
        place("Vaso", x, y, 0.0)
    # postes no caminho, logo na entrada do patio
    for nm, x in (("Poste_E", -5.3), ("Poste_D", 5.3)):
        place("Poste", x, -19.0, 0.0)
        B_LIGHTS.append((nm, "PointLight", (x, -19.0, 9.9), "#FFC870", 1.4, 18))
    # terraco: 5 mesas, 3 guarda-sois (o da quina tem mesa embaixo), 2 vasos
    group("CadeiraPreta", -14.0, -2.8, SL1, "we", umbrella=True)
    group("CadeiraPreta", 7.0, -2.8, SL1, "we")
    group("CadeiraPreta", 20.5, -2.6, SL1, "w", umbrella=True)
    group("CadeiraPreta", 20.5, 6.5, SL1, "sn")
    group("CadeiraPreta", 20.5, 15.0, SL1, "sn")
    place("Vaso", -5.2, -3.6, SL1)
    place("Vaso", 20.0, 24.2, SL1)
    # terreo: 3 booths na parede esquerda + 3 banquetas no balcao
    for yc in (5.0, 12.4, 19.8):
        place("MesaBooth", -13.5, yc, FZ)
        place("Sofa", -13.9, yc - 2.5, FZ, look=(0, 1))
        place("Sofa", -13.9, yc + 2.5, FZ, look=(0, -1))
    for y in (8.0, 11.5, 15.0):
        place("Banqueta", 8.8, y, FZ, look=(1, 0))
    place("Vaso", -4.0, 23.6, FZ)
    place("Vaso", 16.1, 4.75, FZ)
    # 1o andar: 2 booths (esquerda), cabine na janela da frente, sofa na parede da escada, mesas
    for yc in (6.0, 13.4):
        place("MesaBooth", -13.5, yc, SL1)
        place("Sofa", -13.9, yc - 2.5, SL1, look=(0, 1))
        place("Sofa", -13.9, yc + 2.5, SL1, look=(0, -1))
    place("Sofa", 12.0, 2.0, SL1, look=(0, 1))
    place("MesaBooth", 12.0, 4.4, SL1)
    place("CadeiraPreta", 10.6, 6.7, SL1, look=(0, -1))
    place("CadeiraPreta", 13.4, 6.7, SL1, look=(0, -1))
    place("Sofa", 16.0, 17.5, SL1, look=(-1, 0))
    place("MesaBistro", 13.6, 17.5, SL1)
    place("CadeiraPreta", 11.3, 17.5, SL1, look=(1, 0))
    group("CadeiraPreta", 6.0, 9.0, SL1, "we")
    group("CadeiraPreta", 9.5, 14.0, SL1, "we")
    place("Vaso", -6.0, 1.9, SL1)
    place("Vaso", 16.0, 2.2, SL1)
    place("Vaso", 16.0, 13.0, SL1)
    return [e for e in ends if e]


B_LIGHTS = []


# ============================================================================= props unicos
def pendant(B, p, x, y, ztop, zb, name):
    B.bx(p, "blk", x - 0.06, x + 0.06, y - 0.06, y + 0.06, zb + 0.95, ztop + 0.05, j=0.005)
    B.bx(p, "blk2", x - 0.3, x + 0.3, y - 0.3, y + 0.3, zb + 0.75, zb + 1.0, j=0.01)
    B.bx(p, "blk2", x - 0.55, x + 0.55, y - 0.55, y + 0.55, zb + 0.35, zb + 0.78, j=0.01)
    B.bx(p, "gold", x - 0.8, x + 0.8, y - 0.8, y + 0.8, zb, zb + 0.38, j=0.01)
    B.bx(p, "lamp", x - 0.3, x + 0.3, y - 0.3, y + 0.3, zb - 0.3, zb + 0.05, j=0.01)
    B.light(name, "PointLight", (x, y, zb - 0.8), color="#FFC870", brightness=0.9, rng=14, night_only=True)


def frame_art(B, p, face, fp, u, z0, w, h, art):
    B.fb(p, "wd3", face, fp, u - w / 2, u + w / 2, -0.06, 0.2, z0, z0 + h, j=0.01)
    B.fb(p, "cr1", face, fp, u - w / 2 + 0.25, u + w / 2 - 0.25, 0.1, 0.24, z0 + 0.25, z0 + h - 0.25, j=0.01)
    B.fb(p, art[0], face, fp, u - w / 2 + 0.5, u + w / 2 - 0.5, 0.2, 0.3, z0 + 0.5, z0 + h / 2, j=0.01)
    B.fb(p, art[1], face, fp, u - w / 4, u + w / 2 - 0.5, 0.2, 0.32, z0 + h / 2 - 0.1, z0 + h - 0.5, j=0.01)


def ground_interior(B):
    p = B.part(PFX + "Interior")
    # lambri de madeira nas paredes internas
    va.wainscot(B, p, "+y", Y0 + 1, X0 + 1, X1 - 1, FZ, skips=[(w[0], w[1], w[2], w[3]) for w in WF_G]
                + [(DOOR_G[0] - 0.45, DOOR_G[1] + 0.45, FZ, DOOR_G[3])], height=3.0, keys=("wd1", "wd3"), trim="gold")
    va.wainscot(B, p, "+x", X0 + 1, Y0 + 1, Y1 - 1, FZ, skips=list(WL_G), height=3.0, keys=("wd1", "wd3"), trim="gold")
    va.wainscot(B, p, "-y", Y1 - 1, X0 + 1, X1 - 1, FZ, skips=list(WB_G), height=3.0, keys=("wd1", "wd3"), trim="gold")
    # quadros sobre os booths
    for yc, art in ((9.0, ("art1", "art2")), (17.0, ("art2", "art1"))):
        frame_art(B, p, "+x", X0 + 1, yc, 6.2, 2.4, 3.0, art)
    # balcao (cliente a oeste), caixa registradora
    B.ex(p, "wd1", 10.2, 11.6, 6.0, 19.5, FZ, FZ + 3.0)
    B.bx(p, "wd3", 9.8, 11.8, 5.8, 19.7, FZ + 3.0, FZ + 3.3, j=0.02)
    for y in (7.0, 9.5, 12.0, 14.5, 17.0):
        B.fb(p, "mint_d", "-x", 10.2, y - 0.9, y + 0.9, -0.06, 0.12, FZ + 0.5, FZ + 2.5, j=0.015)
    B.bx(p, "gold", 9.85, 10.2, 6.0, 19.5, FZ + 0.4, FZ + 0.55, j=0.01)
    B.bx(p, "steel_d", 10.4, 11.3, 13.0, 14.2, FZ + 3.28, FZ + 3.9, j=0.01)
    B.bx(p, "blk", 10.5, 10.6, 13.1, 14.1, FZ + 3.9, FZ + 4.5, j=0.01)
    coll("Balcao", 9.8, 11.8, 5.8, 19.7, FZ, FZ + 3.3)
    # vitrine de doces (frente direita, aparece pela janela)
    B.ex(p, "wd1", 8.5, 15.5, 2.0, 3.8, FZ, FZ + 1.9)
    B.bx(p, "blk", 8.4, 15.6, 1.9, 3.9, FZ + 1.85, FZ + 2.05, j=0.01)
    B.bx(p, "glass", 8.55, 15.45, 2.05, 3.75, FZ + 2.0, FZ + 3.55, j=0.01)
    B.bx(p, "blk", 8.4, 15.6, 1.9, 3.9, FZ + 3.5, FZ + 3.7, j=0.01)
    B.bx(p, "steel", 8.7, 15.3, 2.2, 3.6, FZ + 2.7, FZ + 2.8, j=0.01)
    for i, x in enumerate([9.2 + k * 1.0 for k in range(6)]):
        for zz in (FZ + 2.03, FZ + 2.78):
            k = ("ps1", "ps2", "ps3", "ps4")[(i + int(zz)) % 4]
            B.bx(p, k, x - 0.35, x + 0.35, 2.5, 3.3, zz, zz + 0.35, j=0.01)
    coll("Vitrine", 8.4, 15.6, 1.9, 3.9, FZ, FZ + 3.7)
    # bar de tras na parede direita: maquina de espresso, moedor, xicaras
    B.ex(p, "wd3", 15.6, 17.0, 6.0, 24.0, FZ, FZ + 3.2)
    B.bx(p, "wd2", 15.4, 17.0, 5.9, 24.0, FZ + 3.2, FZ + 3.45, j=0.02)
    B.bx(p, "steel", 15.8, 16.9, 12.0, 14.6, FZ + 3.43, FZ + 5.6, j=0.01)
    B.bx(p, "steel_d", 15.7, 15.85, 12.2, 14.4, FZ + 4.6, FZ + 5.4, j=0.01)
    for y in (12.7, 13.9):
        B.bx(p, "blk", 15.45, 15.8, y - 0.2, y + 0.2, FZ + 4.2, FZ + 4.55, j=0.01)
        B.bx(p, "aw_w", 15.45, 15.75, y - 0.18, y + 0.18, FZ + 3.45, FZ + 3.8, j=0.01)
    B.bx(p, "gold", 16.0, 16.7, 12.1, 14.5, FZ + 5.58, FZ + 5.75, j=0.01)
    for i in range(5):
        B.bx(p, "aw_w", 16.0, 16.6, 12.3 + i * 0.45, 12.65 + i * 0.45, FZ + 5.73, FZ + 6.05, j=0.01)
    B.bx(p, "steel_d", 16.0, 16.7, 19.6, 20.4, FZ + 3.43, FZ + 5.0, j=0.01)
    B.bx(p, "coffee", 16.05, 16.65, 19.65, 20.35, FZ + 5.0, FZ + 5.7, j=0.01)
    coll("BarFundo", 15.4, 17.0, 5.9, 24.0, FZ, FZ + 3.45)
    # prateleiras com sacos de cafe na parede dos fundos + quadro de menu
    for zz in (5.5, 8.0, 10.5):
        B.fb(p, "wd2", "-y", Y1 - 1, 4.0, 15.0, -0.06, 1.0, zz, zz + 0.22, j=0.01)
        x = 4.3
        while x < 14.5:
            k = ("kraft", "bag_g", "kraft")[B.rng.randrange(3)]
            B.fb(p, k, "-y", Y1 - 1, x, x + 0.75, 0.15, 0.75, zz + 0.2, zz + 1.4, j=0.01)
            x += 1.05
    B.fb(p, "wd3", "-y", Y1 - 1, -1.2, 3.2, -0.06, 0.2, 5.4, 9.6, j=0.01)
    B.fb(p, "chalk_b", "-y", Y1 - 1, -0.9, 2.9, 0.1, 0.25, 5.7, 9.3, j=0.01)
    va.text(B, p, "chalk", "-y", Y1 - 1.2, 1.0, 8.2, "MENU", 0.18, -0.08, 0.08)
    for i in range(4):
        B.fb(p, "chalk", "-y", Y1 - 1.2, -0.4, 2.4 - (i % 2) * 0.8, -0.08, 0.06, 6.2 + i * 0.45, 6.35 + i * 0.45,
             j=0.005)
    # pendentes
    for i, y in enumerate((8.5, 13.0, 17.5)):
        pendant(B, p, 10.8, y, SL0, 9.2, f"Pend_Balcao_{i}")
    for i, yc in enumerate((5.0, 12.4, 19.8)):
        pendant(B, p, -13.5, yc, SL0, 8.6, f"Pend_Booth_{i}")
    pendant(B, p, 12.0, 3.0, SL0, 8.8, "Pend_Vitrine")


def upper_interior(B):
    p = B.part(PFX + "Interior2")
    z = SL1
    # bar dos fundos com prateleiras
    B.ex(p, "wd1", 3.0, 15.0, 21.6, 23.0, z, z + 3.2)
    B.bx(p, "wd3", 2.8, 15.2, 21.3, 23.1, z + 3.2, z + 3.5, j=0.02)
    for x in (4.5, 7.5, 10.5, 13.5):
        B.fb(p, "mint_d", "-y", 21.6, x - 1.1, x + 1.1, -0.06, 0.12, z + 0.5, z + 2.6, j=0.015)
    B.bx(p, "steel", 11.0, 13.4, 21.9, 22.9, z + 3.48, z + 5.3, j=0.01)
    B.bx(p, "gold", 11.2, 13.2, 22.0, 22.8, z + 5.28, z + 5.45, j=0.01)
    coll("Bar2", 2.8, 15.2, 21.3, 23.1, z, z + 3.5)
    for zz in (z + 4.5, z + 6.8):
        B.fb(p, "wd2", "-y", Y1 - 1, 3.0, 15.0, -0.06, 0.9, zz, zz + 0.2, j=0.01)
        x = 3.3
        while x < 14.6:
            k = ("aw_w", "kraft", "bag_g", "steel")[B.rng.randrange(4)]
            B.fb(p, k, "-y", Y1 - 1, x, x + 0.5, 0.15, 0.65, zz + 0.18, zz + 0.18 + B.rng.uniform(0.5, 1.1), j=0.01)
            x += 0.8
    # sofa lounge (parede esquerda, fundos) + mesa de centro + tapete
    B.ex(p, "rug", -16.6, -9.0, 17.6, 24.6, z - 0.04, z + 0.06)
    B.bx(p, "rug2", -16.3, -9.3, 17.9, 24.3, z + 0.04, z + 0.08, j=0.01)
    B.bx(p, "wd3", -17.0, -15.2, 18.4, 24.4, z, z + 0.75, j=0.01)
    for a, b in ((18.5, 21.37), (21.43, 24.3)):
        B.bx(p, "sofa", -16.55, -15.0, a, b, z + 0.7, z + 2.0, j=0.01)
    B.bx(p, "sofa2", -17.0, -16.5, 18.4, 24.4, z + 0.7, z + 4.3, j=0.01)
    for a, b in ((18.0, 18.5), (24.3, 24.8)):
        B.bx(p, "sofa2", -17.0, -14.9, a, b, z + 0.7, z + 2.8, j=0.01)
    for y in (19.95, 22.85):
        seat("Lounge", -15.8, y, z + 2.0, 1.0, 0.0, 2.3, 1.3)
    coll("Lounge", -17.0, -14.9, 18.0, 24.8, z, z + 2.0)
    B.bx(p, "wd2", -13.6, -10.6, 19.9, 23.1, z + 1.4, z + 1.65, j=0.01)
    for x, y in ((-13.3, 20.2), (-10.9, 20.2), (-13.3, 22.8), (-10.9, 22.8)):
        B.bx(p, "wd3", x - 0.15, x + 0.15, y - 0.15, y + 0.15, z + 0.04, z + 1.42, j=0.01)
    B.bx(p, "aw_w", -12.4, -12.0, 21.2, 21.6, z + 1.63, z + 2.0, j=0.01)
    coll("MesaCentro", -13.6, -10.6, 19.9, 23.1, z, z + 1.65)
    frame_art(B, p, "-x", X1 - 1, 9.0, z + 5.0, 2.4, 3.2, ("art3", "art2"))
    for i, (x, y) in enumerate(((-13.5, 6.0), (-13.5, 13.4), (6.0, 22.2), (12.0, 22.2), (-12.8, 21.5))):
        pendant(B, p, x, y, RZ0, z + 7.6 if i < 4 else z + 8.4, f"Pend_Andar_{i}")
    pendant(B, p, 12.0, 4.4, RZ0, z + 7.6, "Pend_Andar_5")
    pendant(B, p, 13.6, 17.5, RZ0, z + 7.6, "Pend_Andar_6")


def map_tree(B, p, tx, ty):
    """Arvore no estilo das do mapa (carvalho voxel: tronco com raizes e galhos, copa em cachos de 3 tons) num vaso."""
    B.bx(p, "wd1", tx - 1.4, tx + 1.4, ty - 1.4, ty + 1.4, 0.0, 2.0, j=0.01)
    B.bx(p, "wd3", tx - 1.55, tx + 1.55, ty - 1.55, ty + 1.55, 1.9, 2.2, j=0.01)
    B.bx(p, "soil", tx - 1.2, tx + 1.2, ty - 1.2, ty + 1.2, 1.95, 2.3, j=0.01)
    B.bx(p, "ob2", tx - 0.45, tx + 0.45, ty - 0.45, ty + 0.45, 2.2, 8.6, j=0.01)
    B.bx(p, "ob3", tx - 0.5, tx - 0.2, ty - 0.2, ty + 0.25, 3.0, 6.5, j=0.01)
    for dx, dy in ((0.65, 0.0), (-0.65, 0.0), (0.0, 0.65), (0.0, -0.65)):
        B.bx(p, "ob1", tx + dx - 0.25, tx + dx + 0.25, ty + dy - 0.25, ty + dy + 0.25, 2.2, 2.75, j=0.01)
    for sg in (-1, 1):  # galhos
        B.bx(p, "ob2", tx + sg * 0.4, tx + sg * 1.7, ty - 0.18, ty + 0.18, 6.2, 6.6, j=0.01)
        B.bx(p, "ob2", tx + sg * 1.35, tx + sg * 1.75, ty - 0.18, ty + 0.18, 6.4, 7.6, j=0.01)
    for cx, cy, cz, r in ((0.0, 0.0, 8.0, 2.8), (-1.8, 0.9, 7.2, 1.9), (1.7, -1.0, 7.4, 2.0), (0.5, 1.4, 9.6, 1.9),
                          (-0.7, -0.8, 10.2, 1.5), (0.2, 0.1, 11.3, 1.0)):
        x, y = tx + cx, ty + cy
        B.bx(p, "ol2", x - r * 0.8, x + r * 0.8, y - r * 0.8, y + r * 0.8, cz, cz + 0.5, j=0.02)
        B.disc(p, "ol3", x, y, r, cz + 0.4, cz + 1.6, j=0.02)
        B.bx(p, "ol4", x - r * 0.62, x + r * 0.62, y - r * 0.62, y + r * 0.62, cz + 1.55, cz + 2.0, j=0.02)
        B.bx(p, "ol5", x - r * 0.25, x + r * 0.35, y - r * 0.3, y + r * 0.25, cz + 1.95, cz + 2.2, j=0.02)
    coll("Arvore", tx - 1.55, tx + 1.55, ty - 1.55, ty + 1.55, 0.0, 2.2)
    coll("Arvore", tx - 0.45, tx + 0.45, ty - 0.45, ty + 0.45, 2.2, 7.0)


def patio_props(B, ends):
    p = B.part(PFX + "Patio")
    for x, y in ends:
        B.bx(p, "blk", x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.0, 2.8, j=0.01)
        B.bx(p, "blk", x - 0.2, x + 0.2, y - 0.2, y + 0.2, 2.8, 3.0, j=0.01)
    # banco de madeira na ilha da direita (encostado na grade leste, olhando para a escada) + arvore no vaso
    for y in (3.6, 7.4):
        B.bx(p, "blk", 37.1, 38.9, y - 0.15, y + 0.15, 0.0, 1.6, j=0.01)
        B.bx(p, "blk", 38.55, 38.9, y - 0.15, y + 0.15, 1.6, 4.0, j=0.01)
    for i, x in enumerate((37.0, 37.6, 38.2)):
        B.bx(p, ("wd2", "wd1")[i % 2], x, x + 0.55, 3.2, 7.8, 1.6, 2.0, j=0.01)
    for zz in (2.4, 3.2):
        B.bx(p, "wd2", 38.45, 38.8, 3.2, 7.8, zz, zz + 0.55, j=0.01)
    for y in (4.4, 6.6):
        seat("Banco", 37.8, y, 2.0, -1.0, 0.0, 1.6, 1.4)
    coll("Banco", 36.9, 38.9, 3.2, 7.8, 0.0, 2.0)
    coll("Banco", 38.45, 38.9, 3.2, 7.8, 2.0, 4.0)
    map_tree(B, p, 37.6, 10.4)
    # cavalete com quadro-negro (xicara desenhada), fora do caminho da porta
    ex_, ey = 8.8, -7.0
    for x in (ex_ - 1.1, ex_ + 1.1):
        B.bx(p, "wd1", x - 0.12, x + 0.12, ey - 0.12, ey + 0.12, 0.0, 4.2, j=0.01)
        B.bx(p, "wd1", x - 0.12, x + 0.12, ey + 0.6, ey + 0.84, 0.0, 3.4, j=0.01)
    B.bx(p, "wd3", ex_ - 1.0, ex_ + 1.0, ey - 0.08, ey + 0.08, 0.9, 4.0, j=0.01)
    B.bx(p, "chalk_b", ex_ - 0.85, ex_ + 0.85, ey - 0.14, ey - 0.06, 1.05, 3.85, j=0.01)
    va.text(B, p, "chalk", "-y", ey - 0.1, ex_, 1.8, "@", 0.22, -0.04, 0.09)
    coll("Cavalete", ex_ - 1.25, ex_ + 1.25, ey - 0.2, ey + 0.9, 0.0, 4.2)
    # bicicleta vermelha encostada na parede da escada, perto do pe da escada
    bx0, by0, bz = 18.55, 2.0, 1.25

    def wheel(yc):
        for dz, w in ((1.2, 0.5), (0.95, 0.9), (0.5, 1.15), (0.0, 1.25), (-0.5, 1.15), (-0.95, 0.9), (-1.2, 0.5)):
            if abs(dz) > 1.0:
                B.bx(p, "blk", bx0, bx0 + 0.25, yc - w, yc + w, bz + dz - 0.12, bz + dz + 0.12, j=0.01)
            else:
                for sg in (-1, 1):
                    B.bx(p, "blk", bx0, bx0 + 0.25, yc + sg * w - 0.14, yc + sg * w + 0.14, bz + dz - 0.27,
                         bz + dz + 0.27, j=0.01)
        B.bx(p, "steel", bx0 - 0.05, bx0 + 0.3, yc - 0.15, yc + 0.15, bz - 0.15, bz + 0.15, j=0.01)
        B.bx(p, "steel_d", bx0 + 0.08, bx0 + 0.17, yc - 1.15, yc + 1.15, bz - 0.04, bz + 0.04, j=0.005)
        B.bx(p, "steel_d", bx0 + 0.08, bx0 + 0.17, yc - 0.04, yc + 0.04, bz - 1.1, bz + 1.1, j=0.005)

    for yc in (by0, by0 + 3.6):
        wheel(yc)
    B.bx(p, "bike", bx0 + 0.02, bx0 + 0.23, by0, by0 + 3.6, bz + 1.0, bz + 1.22, j=0.01)
    for k in range(5):
        B.bx(p, "bike", bx0 + 0.02, bx0 + 0.23, by0 + 0.55 + k * 0.45, by0 + 1.0 + k * 0.45, bz + 0.05 + k * 0.22,
             bz + 0.3 + k * 0.22, j=0.01)
    B.bx(p, "bike", bx0 + 0.02, bx0 + 0.23, by0 + 2.2, by0 + 2.42, bz, bz + 1.9, j=0.01)
    B.bx(p, "blk", bx0 - 0.1, bx0 + 0.35, by0 + 2.0, by0 + 2.7, bz + 1.85, bz + 2.05, j=0.01)
    B.bx(p, "bike", bx0 + 0.02, bx0 + 0.23, by0 + 3.4, by0 + 3.62, bz, bz + 2.2, j=0.01)
    B.bx(p, "blk", bx0 - 0.4, bx0 + 0.65, by0 + 3.35, by0 + 3.6, bz + 2.15, bz + 2.35, j=0.01)
    coll("Bicicleta", bx0, bx0 + 0.6, by0 - 1.3, by0 + 4.9, 0.0, 2.6)


def back_props(B):
    """Fundo de cafe: latas de lixo, caixotes, sacos de cafe, cano de agua, arandela na porta e floreira."""
    p = B.part(PFX + "Fundos")
    y = Y1
    for i, x in enumerate((6.6, 8.8)):
        B.bx(p, ("can", "can2")[i], x - 0.85, x + 0.85, y + 0.6, y + 2.2, 0.0, 2.6, j=0.01)
        B.bx(p, "can2", x - 0.92, x + 0.92, y + 0.53, y + 2.27, 0.9, 1.1, j=0.01)
        B.bx(p, "can2", x - 0.95, x + 0.95, y + 0.5, y + 2.3, 2.55, 2.85, j=0.01)
        B.bx(p, "blk", x - 0.3, x + 0.3, y + 1.3, y + 1.5, 2.8, 3.05, j=0.01)
        coll("Lixo", x - 0.95, x + 0.95, y + 0.5, y + 2.3, 0.0, 2.85)

    def crate(x0, y0, z0, s):
        B.bx(p, "wd2", x0, x0 + s, y0, y0 + s, z0, z0 + s, j=0.01)
        for zz in (z0 + 0.12, z0 + s - 0.42):
            B.bx(p, "wd3", x0 - 0.04, x0 + s + 0.04, y0 - 0.04, y0 + s + 0.04, zz, zz + 0.3, j=0.01)
        coll("Caixote", x0, x0 + s, y0, y0 + s, z0, z0 + s)

    crate(11.0, y + 0.6, 0.0, 1.6)
    crate(12.8, y + 0.6, 0.0, 1.6)
    crate(11.5, y + 0.75, 1.65, 1.3)
    for x0, z0, k in ((14.4, 0.0, "kraft"), (15.0, 0.0, "bag_g"), (14.7, 0.65, "kraft")):  # sacos de cafe
        B.bx(p, k, x0, x0 + 1.0, y + 0.7, y + 2.0, z0, z0 + 0.7, j=0.02)
        B.bx(p, k, x0 + 0.15, x0 + 0.85, y + 0.85, y + 1.85, z0 + 0.65, z0 + 0.85, j=0.02)
    coll("Sacos", 14.4, 16.0, y + 0.7, y + 2.0, 0.0, 1.35)
    # cano descendo do telhado (com bracadeiras e sapata)
    B.bx(p, "steel_d", 16.0, 16.4, y + 0.2, y + 0.6, 0.45, 24.6, j=0.01)
    B.bx(p, "steel_d", 16.0, 16.4, y + 0.2, y + 1.05, 0.0, 0.5, j=0.01)
    B.bx(p, "steel_d", 15.95, 16.45, y + 0.2, y + 0.65, 24.5, 24.75, j=0.01)
    for zz in (4.0, 9.0, 14.5, 19.5):
        B.bx(p, "steel", 15.9, 16.5, y + 0.15, y + 0.68, zz, zz + 0.25, j=0.01)
    # arandela sobre a porta de servico
    B.fb(p, "blk", "+y", Y1, -13.75, -13.15, -0.06, 0.25, 9.3, 10.3, j=0.01)
    B.fb(p, "blk", "+y", Y1, -13.55, -13.35, 0.2, 0.9, 9.9, 10.1, j=0.01)
    B.fb(p, "lamp", "+y", Y1, -13.75, -13.15, 0.68, 1.2, 9.2, 9.8, j=0.01)
    B.fb(p, "blk", "+y", Y1, -13.85, -13.05, 0.62, 1.26, 9.75, 9.95, j=0.01)
    B.light("Arandela_Fundos", "PointLight", (-13.45, Y1 + 1.6, 9.0), color="#FFC870", brightness=1.0, rng=12,
            night_only=True)
    # floreira na janela de cima dos fundos
    B.fb(p, "tc1", "+y", Y1, -8.3, -1.7, 0.2, 1.2, 14.7, 15.45, j=0.01)
    B.fb(p, "soil", "+y", Y1, -8.1, -1.9, 0.35, 1.05, 15.4, 15.55, j=0.01)
    for xb in (-7.5, -2.5):
        B.fb(p, "blk", "+y", Y1, xb - 0.12, xb + 0.12, 0.2, 1.0, 14.3, 14.72, j=0.01)
    x = -7.85
    while x < -2.1:
        k = ("lf1", "lf2", "lf3")[B.rng.randrange(3)]
        zt = 15.5 + B.rng.uniform(0.5, 0.9)
        B.fb(p, k, "+y", Y1, x, x + 0.6, 0.45, 0.95, 15.5, zt, j=0.02)
        if B.rng.random() < 0.5:
            B.fb(p, ("fr", "fy", "fp")[B.rng.randrange(3)], "+y", Y1, x + 0.15, x + 0.45, 0.55, 0.85, zt - 0.1, zt + 0.2,
                 j=0.01)
        x += 0.75


# ============================================================================= montagem
def _clear_col(name, parent_name=None, hidden=False):
    col = bpy.data.collections.get(name)
    if not col:
        col = bpy.data.collections.new(name)
        parent = bpy.data.collections.get(parent_name) if parent_name else None
        (parent.children if parent else bpy.context.scene.collection.children).link(col)
    for o in list(col.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    col.hide_render = hidden
    for lc in _layer_cols(bpy.context.view_layer.layer_collection):
        if lc.collection == col:
            lc.hide_viewport = hidden
    return col


def _layer_cols(lc):
    yield lc
    for c in lc.children:
        yield from _layer_cols(c)


def build(dev=False):
    COLL.clear()
    SEATS.clear()
    PLACE.clear()
    B_LIGHTS.clear()
    for me in [m for m in bpy.data.meshes if (m.name.startswith(PFX) or m.name.startswith(PPFX)) and m.users == 0]:
        bpy.data.meshes.remove(me)
    parent = None if dev else "COL_Map_V2_Landmarks"
    col = _clear_col(COL_NAME + ("_Dev" if dev else ""), parent)
    inst = _clear_col(INST_COL + ("_Dev" if dev else ""), col.name)
    pcol = _clear_col(PROTO_COL + ("_Dev" if dev else ""), None, hidden=True)
    for m in [m for m in bpy.data.materials if m.name.startswith("M_LM_cf2_") and m.users == 0]:
        bpy.data.materials.remove(m)
    B = va.Builder(PAL, no_studs=NO_STUDS, alpha=ALPHA, seed=91, mat_prefix="M_LM_cf2_")
    structure(B)
    floors(B)
    facade(B)
    roof(B)
    sign(B)
    terrace(B)
    stairs(B)
    plaza(B)
    ends = layout()
    ground_interior(B)
    upper_interior(B)
    patio_props(B, ends)
    back_props(B)
    for nm, kind, pos, color, br, rng in B_LIGHTS:
        B.light(nm, kind, pos, color=color, brightness=br, rng=rng, night_only=True)
    B.light("Porta_Toldo", "SpotLight", (0.0, -1.6, 10.0), color="#FFC870", brightness=1.6, rng=14, night_only=True,
            face="Bottom")
    for i, (x, y, z) in enumerate(((0.0, 13.0, 9.0), (0.0, 13.0, 21.0), (-8.0, 6.0, 9.0), (8.0, 20.0, 21.0))):
        B.light(f"Sala_{i}", "PointLight", (x, y, z), color="#FFD9A0", brightness=0.7, rng=18, night_only=True)
    scale = 1.0 if dev else S
    origin = (0.0, 0.0, 0.0) if dev else ANCHOR
    objs = B.finish(col, origin=origin, scale=scale)
    theta = 0.0 if dev else THETA
    for o in objs:
        o.rotation_euler = (0.0, 0.0, theta)
    # prototipos (um Builder por prototipo: malha centrada na origem do prototipo)
    protos = {}
    for name, fn in PROTOS.items():
        PB = va.Builder(PAL, no_studs=NO_STUDS, alpha=ALPHA, seed=sum(map(ord, name)) % 997, mat_prefix="M_LM_cf2_")
        fn(PB, PB.part(PPFX + name))
        protos[name] = PB.finish(pcol, origin=(0.0, 0.0, 0.0), scale=scale)[0]
    a = Vector(origin)
    rz = Matrix.Rotation(theta, 4, "Z")
    for i, (pn, x, y, z, psi) in enumerate(PLACE):
        ob = bpy.data.objects.new(f"INST_CafeV2_{pn}_{i:03d}", protos[pn].data)
        loc = a + (rz @ Vector((x, y, z))) * scale
        ob.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(theta + math.radians(psi), 4, "Z")
        inst.objects.link(ob)
    bpy.context.view_layer.update()
    if not dev:
        write_json(B)
    return objs, list(protos.values()), B


def write_json(B):
    c3 = round(math.degrees(THETA), 4)
    lights = []
    for d in B.lights:
        e = dict(d)
        e["studio_pos"] = [round(v, 3) for v in to_studio(*d["pos"])]
        e["night_only"] = True
        lights.append(e)
    colls = []
    for name, x0, x1, y0, y1, z0, z1 in COLL:
        c = to_studio((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        colls.append({"name": "CafeV2_Col_" + name, "center": [round(v, 3) for v in c],
                      "size": [round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)], "yaw_deg": c3})
    seats = []
    for g, x, y, z, lx, ly, w, d in SEATS:
        seats.append({"obj": g, "pos": [round(v, 3) for v in to_studio(x, y, z)],
                      "look": [round(v, 4) for v in dir_studio(lx, ly)], "w": w, "d": d, "snap": 0.0})
    places = [{"proto": PPFX + pn, "draw": [round(x, 3), round(y, 3), round(z, 3)], "psi_deg": psi,
               "yaw_deg": round(c3 + psi, 4)} for pn, x, y, z, psi in PLACE]
    meta = {"studio_origin": list(STUDIO0), "theta_deg": c3,
            "rule": "studio = O + Rz(theta) * desenho, eixos Studio (x, z, -y); CFrame yaw = theta (+psi)",
            "safe_zone": {"center": [round(v, 3) for v in to_studio((SAFE[0] + SAFE[1]) / 2, (SAFE[2] + SAFE[3]) / 2,
                                                                    18.0)],
                          "size": [SAFE[1] - SAFE[0], 44.0, SAFE[3] - SAFE[2]], "yaw_deg": c3},
            "studio_scale": 1.0}
    json.dump({"lights": lights, "meta": meta}, open(os.path.join(OUT, "cafe_v2_lights.json"), "w"), indent=1)
    json.dump(colls, open(os.path.join(OUT, "cafe_v2_collision.json"), "w"), indent=1)
    json.dump(seats, open(os.path.join(OUT, "v3_cafe_v2_seats.json"), "w"), indent=1)
    json.dump({"placements": places, "meta": meta}, open(os.path.join(OUT, "cafe_v2_placements.json"), "w"),
              indent=1)


def qa(objs):
    sys.path.insert(0, os.path.abspath(os.path.join(_HERE, "..", "..", "..", "..", ".agents", "skills",
                                                    "blender-asset-qa", "scripts")))
    import qa_check
    importlib.reload(qa_check)
    return qa_check.run(objects=[o.name for o in objs], profile="roblox")


def stats(objs):
    return {o.name.replace(PFX, "").replace(PPFX, "P_"): sum(len(pl.vertices) - 2 for pl in o.data.polygons)
            for o in objs}
