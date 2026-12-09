"""Museu das Raridades - reforma profissional (mesmo predio, mesma silhueta) em estilo studs/voxel.

Chamado por remodel_landmarks.build_museum: `build(globals(), col, origin)`. Usa o Builder do
voxel_arch_kit (registro espacial anti z-fighting, exclusao +-2 baldes) e escala S=1.1 no finish.

Coordenadas em studs de desenho, frente = -y, z=0 = chao externo (ver notas da Etapa 1):
  salao x -40..40, y 0..50, pe-direito ate UZ=26; terreo em vitrine (vaos 5.5 a cada 7), superior em
  cantaria creme; torre x -52..-40, y -2..12 ate 40; lanternim x -17..17, y 8..42 ate 41;
  telhado em 4 aneis escalonados (recuo 3, 2 de altura). O interior fica em museum_pro_interior.py.
Contrato preservado: SM_LM_Museum_Canvas_01..09 (PrintSlot), SM_LM_Museum_TRex, SM_LM_Museum_TRex_Collision.
"""

import importlib
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_KIT = os.path.join(_HERE, "..", "..", "..", "..", ".agents", "skills", "stud-world-art-modeling", "scripts")
for _p in (os.path.normpath(_KIT), _HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import bpy  # noqa: E402
import voxel_arch_kit as va  # noqa: E402
import museum_pro_interior as interior  # noqa: E402

importlib.reload(va)
importlib.reload(interior)

X0, X1, Y0, Y1, T = -40.0, 40.0, 0.0, 50.0, 1.5
FZ, BZ, UZ = 1.0, 16.0, 26.0
FRONT_BAYS = [(-38.75, -33.25), (-31.75, -26.25), (-24.75, -19.25), (-17.75, -12.25),
              (12.25, 17.75), (19.25, 24.75), (26.25, 31.75), (33.25, 38.75)]
SIDE_BAYS = [(2.75, 8.25), (9.75, 15.25), (16.75, 22.25), (23.75, 29.25), (30.75, 36.25), (37.75, 43.25)]
BAY_Z = (2.5, 14.5)
UP_WIN = [(-37.5, -32.5), (-28.5, -23.5), (-16.5, -11.5), (11.5, 16.5), (23.5, 28.5), (32.5, 37.5)]
SIDE_WIN = [(15.0, 20.0), (30.0, 35.0)]
BACK_WIN = [(-36.0, -30.0), (30.0, 36.0)]
WIN_Z = (18.0, 24.0)
SLATS = [(-22.6, -17.4), (17.4, 22.6), (-31.9, -29.1), (29.1, 31.9)]
DOOR = (-5.0, 5.0, FZ, 12.0)
TW = (-52.0, -40.0, -2.0, 12.0, 40.0)  # torre x0, x1, y0, y1, topo
DRUM = (-17.0, 17.0, 8.0, 42.0, 41.0)
DRUM_WX = [(-10.0, -6.0), (-2.0, 2.0), (6.0, 10.0)]
DRUM_WY = [(14.0, 18.0), (23.0, 27.0), (32.0, 36.0)]
DRUM_WZ = (35.0, 39.0)
SITE = (-53.4, 41.6, -13.4, 51.6)

PAL = {
    # cantaria creme (tijolo creme original E2DCBC / D3BE96) em 3 tons + escuro de base
    "mu_cream1": ("E2DCBC", 0.64), "mu_cream2": ("D9D0AE", 0.66), "mu_cream3": ("ECE6CC", 0.62),
    "mu_cream_d": ("D3BE96", 0.68), "mu_mortar": ("B9AF95", 0.8),
    # azul-marinho dos caixilhos (1B2A35) e ardosias do telhado
    "mu_navy": ("1B2A35", 0.5), "mu_navy2": ("233646", 0.5), "mu_navy_d": ("131D26", 0.52),
    "mu_slate1": ("20313E", 0.58), "mu_slate2": ("2A4253", 0.58), "mu_slate3": ("3A5068", 0.56),
    "mu_slate_w": ("4A6070", 0.62),
    "mu_white": ("E7E7EC", 0.5), "mu_white2": ("F4F5F7", 0.48), "mu_column": ("DFDFDE", 0.55),
    "mu_column2": ("CDCDCB", 0.57),
    "mu_stone1": ("A3A2A5", 0.66), "mu_stone2": ("8A8990", 0.68), "mu_stone3": ("6B6A70", 0.72),
    "mu_pave": ("BDB9B0", 0.8), "mu_curb": ("D6D1C4", 0.7),
    "mu_gold": ("EBB434", 0.32), "mu_gold_d": ("B8862A", 0.36), "mu_cyan": ("6FE8FF", 0.2),
    "mu_glass": ("B4D2E4", 0.08), "mu_iron": ("2A2E36", 0.42), "mu_zinc": ("7C8590", 0.4),
    "mu_lamp": ("FFE9A8", 0.3),
    "mu_wood": ("43332A", 0.7), "mu_wood_m": ("564236", 0.68), "mu_wood_l": ("7A5C45", 0.66),
    "mu_leaf1": ("63B847", 0.56), "mu_leaf2": ("468C32", 0.58), "mu_leaf3": ("3E7A2C", 0.6),
    "mu_soil": ("4B3424", 0.95), "mu_terra": ("B5643C", 0.7),
    "mu_fl_red": ("D9383A", 0.5), "mu_fl_yel": ("F2D03B", 0.5), "mu_fl_pur": ("8A46D9", 0.5),
    "mu_fl_wht": ("F4F1EA", 0.5),
    "mu_r_common": ("B0B4BA", 0.5), "mu_r_uncommon": ("5BD15B", 0.45), "mu_r_rare": ("3C8DFF", 0.4),
    "mu_r_epic": ("A64DFF", 0.4), "mu_r_legend": ("FFC234", 0.3), "mu_r_mythic": ("FF4D6A", 0.35),
    "mu_r_godly": ("00FFF0", 0.25), "mu_r_imposs": ("FF2080", 0.25),
    "mu_red": ("C62828", 0.45), "mu_green": ("2E9E4F", 0.4), "mu_black": ("1E1E1E", 0.45),
    "mu_velvet": ("8C1F2E", 0.7), "mu_velvet_d": ("6E1724", 0.72),
}
NO_STUDS = {"mu_glass", "mu_gold", "mu_gold_d", "mu_cyan", "mu_lamp", "mu_iron", "mu_zinc", "mu_black",
            "mu_r_legend", "mu_r_godly", "mu_r_imposs", "mu_red", "mu_green", "mu_fl_red", "mu_fl_yel",
            "mu_fl_pur", "mu_fl_wht"}
ALPHA = {"mu_glass": 0.4}
CREAM = ("mu_cream1", "mu_cream2", "mu_cream3")
STONE = ("mu_stone1", "mu_stone2", "mu_pave")
LEAVES = ("mu_leaf1", "mu_leaf2", "mu_leaf3")
FLOWERS = ("mu_fl_red", "mu_fl_yel", "mu_fl_pur", "mu_fl_wht")
WSTYLE = {"frame": "mu_white", "frame_d": "mu_white2", "glass": "mu_glass", "sill": "mu_stone1", "sill2": "mu_stone2",
          "trim": "mu_cream3", "trim2": "mu_stone1", "bricks": CREAM, "brass": "mu_gold", "metal": "mu_iron",
          "wood": "mu_wood", "wood2": "mu_wood_m", "soil": "mu_soil", "leaves": LEAVES, "flowers": FLOWERS[:3]}
QSTYLE = {"trim": "mu_cream3", "trim2": "mu_stone1"}


class Ctx:
    def __init__(self, ns, B):
        self.ns, self.B, self.rng = ns, B, B.rng
        self.p = {}

    def part(self, key):
        if key not in self.p:
            self.p[key] = self.B.part("SM_LM_Museum_" + key)
        return self.p[key]

    def light(self, name, kind, pos, layer, color="#FFE2B0", brightness=1.0, rng=14.0, shadows=False, night=False, **kw):
        self.B.light(name, kind, pos, color=color, brightness=brightness, rng=rng, shadows=shadows, layer=layer,
                     night_only=night, **kw)

    def reg_box(self, b):
        """Registra planos de uma caixa que nao passa pelo Builder (telas, colisao) para o bx desviar dela."""
        for axis in range(3):
            r = self.B._rect(axis, b)
            self.B._add(axis, -1, b[axis * 2], r)
            self.B._add(axis, 1, b[axis * 2 + 1], r)


# ============================================================================= primitivas do museu
def ashlar(c, p, face, fp, u0, u1, z0, z1, skips=(), bw=2.4, bh=1.0, keys=CREAM, proud=0.15, dark="mu_cream_d",
           ground=0.0, phase=0.0, stained=()):
    """Cantaria: blocos bw x bh com junta recuada 0.1, amarracao alternada, 3 tons sorteados,
    6% salientes +0.05, mais escuros ate `ground` (respingo) e sob peitoris (`stained` = (u0,u1,zt))."""
    B, rng = c.B, c.rng
    z, k = z0, 0
    while z < z1 - 0.2:
        zt = min(z + bh - 0.1, z1)
        cuts = [(q[0] - 0.1, q[1] + 0.1) for q in skips if q[2] < zt and q[3] > z]
        u = u0 - phase - (bw / 2 if k % 2 else 0.0) + 0.03
        while u < u1:
            for a, b in va.sub_intervals([(max(u, u0), min(u + bw - 0.1, u1))], cuts):
                if b - a < 0.35:
                    continue
                key = keys[rng.randrange(len(keys))]
                if z < ground and rng.random() < 0.45:
                    key = dark
                for s0, s1, st in stained:
                    if a < s1 and b > s0 and st - 3.2 < zt <= st + 0.05 and rng.random() < 0.7:
                        key = dark
                pr = proud + (0.05 if rng.random() < 0.06 else 0.0)
                B.fb(p, key, face, fp, a, b, -0.06, pr, z, zt, exact=True)
            u += bw
        z += bh
        k += 1


def molding(c, p, runs, z0, layers, keys, dentil=None):
    """Cornija/cinta em camadas (altura, projecao) sobrepostas 0.05, penetrando 0.09 na parede.
    runs = (face, fp, u0, u1, ext0, ext1): ext estende a ponta pela projecao (quina externa)."""
    z = z0
    for li, ((h, n), key) in enumerate(zip(layers, keys)):
        for face, fp, u0, u1, e0, e1 in runs:
            c.B.fb(p, key, face, fp, u0 - (n if e0 else 0.0), u1 + (n if e1 else 0.0), -0.09, n, z, z + h, exact=True)
        if dentil is not None and li == dentil:
            hd = layers[li + 1][0] if li + 1 < len(layers) else 0.4
            for face, fp, u0, u1, _e0, _e1 in runs:
                u = u0 + 0.35
                while u < u1 - 0.5:
                    c.B.fb(p, keys[-1], face, fp, u, u + 0.35, n - 0.02, n + 0.22, z + h - 0.02, z + h + hd * 0.7, j=0.01)
                    u += 0.75
        z += h - 0.05
    return z + 0.05


def mwin(c, p, face, fp, u0, u1, z0, z1, cols=2, rows=3, box=False):
    """Janela branca recuada (kit) com verga de pedra e pedra-chave creme. Retorna o skip de cantaria."""
    va.window(c.B, p, face, fp, u0, u1, z0, z1, cols=cols, rows=rows, lintel=False, sill=True, box=box, style=WSTYLE)
    uc = (u0 + u1) / 2
    c.B.fb(p, "mu_stone1", face, fp, u0 - 0.7, u1 + 0.7, -0.06, 0.32, z1 + 0.1, z1 + 0.95, j=0.02)
    c.B.fb(p, "mu_cream3", face, fp, uc - 0.45, uc + 0.45, -0.06, 0.48, z1 + 0.04, z1 + 1.2, j=0.02)
    return (u0 - 0.8, u1 + 0.8, z0 - 0.75, z1 + 1.3)


def bay(c, p, face, fp, u0, u1, z0, z1, zt=10.6):
    """Vao de vitrine do terreo: caixilho marinho recuado 0.55-1.0, montante, bandeira com 2 pinazios."""
    B, nd, nv = c.B, "mu_navy_d", "mu_navy"
    for a, b in ((u0 - 0.05, u0 + 0.3), (u1 - 0.3, u1 + 0.05)):
        B.fb(p, nd, face, fp, a, b, -1.0, -0.55, z0 - 0.05, z1 + 0.05, exact=True)
    B.fb(p, nd, face, fp, u0 + 0.3, u1 - 0.3, -0.99, -0.56, z0 - 0.05, z0 + 0.35, exact=True)
    B.fb(p, nd, face, fp, u0 + 0.3, u1 - 0.3, -0.99, -0.56, z1 - 0.3, z1 + 0.05, exact=True)
    B.fb(p, nv, face, fp, u0 + 0.29, u1 - 0.29, -0.98, -0.57, zt, zt + 0.4, exact=True)
    uc = (u0 + u1) / 2
    B.fb(p, nv, face, fp, uc - 0.15, uc + 0.15, -0.95, -0.6, z0 + 0.34, z1 - 0.29, exact=True)
    for f in (0.25, 0.75):
        um = u0 + (u1 - u0) * f
        B.fb(p, nv, face, fp, um - 0.06, um + 0.06, -0.9, -0.65, zt + 0.39, z1 - 0.29, exact=True)
    B.fb(p, "mu_glass", face, fp, u0 + 0.1, u1 - 0.1, -0.85, -0.78, z0 + 0.1, z1 - 0.1, exact=True)
    B.fb(p, "mu_navy2", face, fp, u0 - 0.15, u1 + 0.15, -0.06, 0.28, z1 + 0.15, z1 + 0.6, j=0.02)  # pingadeira


def pier(c, p, face, fp, uc, z0=2.2, z1=14.95, w=0.95):
    """Pilastra marinho sobre o pilar entre vaos: fuste, base, capitel em 2 camadas e filete dourado."""
    B = c.B
    B.fb(p, "mu_navy2", face, fp, uc - w, uc + w, -0.06, 0.35, z0, z1, j=0.02)
    B.fb(p, "mu_gold", face, fp, uc - w - 0.05, uc + w + 0.05, 0.2, 0.42, z1 - 0.25, z1 - 0.1, j=0.01)
    B.fb(p, "mu_navy_d", face, fp, uc - w - 0.15, uc + w + 0.15, -0.06, 0.5, z1 - 0.12, z1 + 0.25, j=0.02)
    B.fb(p, "mu_navy2", face, fp, uc - w - 0.25, uc + w + 0.25, -0.06, 0.6, z1 + 0.2, z1 + 0.45, j=0.02)


def stone_pilaster(c, p, face, fp, uc, z0, z1, w=0.8):
    """Pilastra de cantaria (blocos alternando largo/estreito) com base e capitel."""
    B, k, z = c.B, 0, z0 + 0.4
    B.fb(p, "mu_stone1", face, fp, uc - w - 0.2, uc + w + 0.2, -0.06, 0.5, z0, z0 + 0.45, j=0.02)
    while z < z1 - 0.6:
        zt = min(z + 0.9, z1 - 0.5)
        ww = w if k % 2 == 0 else w - 0.2
        B.fb(p, CREAM[c.rng.randrange(3)], face, fp, uc - ww, uc + ww, -0.06, 0.38, z, zt, exact=True)
        z += 1.0
        k += 1
    B.fb(p, "mu_stone1", face, fp, uc - w - 0.15, uc + w + 0.15, -0.06, 0.5, z1 - 0.55, z1, j=0.02)


def plinth(c, p, face, fp, u0, u1, skips=(), z1=2.3):
    """Rodape (embasamento) de pedra saliente 0.45 em 2 fiadas + capa chanfrada (2 camadas)."""
    ashlar(c, p, face, fp, u0, u1, 0.05, z1, skips, bw=3.2, bh=1.15, keys=STONE, proud=0.45, dark="mu_stone3",
           ground=1.2)
    for a, b in va.sub_intervals([(u0, u1)], [(q[0], q[1]) for q in skips]):
        c.B.fb(p, "mu_stone1", face, fp, a, b, -0.06, 0.58, z1 - 0.05, z1 + 0.15, j=0.02)
        c.B.fb(p, "mu_pave", face, fp, a + 0.02, b - 0.02, -0.06, 0.42, z1 + 0.1, z1 + 0.27, j=0.02)


def moss(c, p, face, fp, u0, u1, n=6, z0=0.0):
    """Desgaste: tufos de musgo/erva no pe da parede, sobre a calcada."""
    for _ in range(n):
        u = c.rng.uniform(u0, u1 - 1.0)
        w = c.rng.uniform(0.4, 1.0)
        c.B.fb(p, LEAVES[c.rng.randrange(3)], face, fp, u, u + w, 0.3, c.rng.uniform(0.55, 0.85), z0,
               z0 + c.rng.uniform(0.25, 0.6), j=0.02)


def downspout(c, p, face, fp, u, ztop):
    """Tubo de descida de zinco a 2 studs da parede (sob a calha do beiral), abracadeiras e sapata."""
    B = c.B
    B.fb(p, "mu_zinc", face, fp, u - 0.25, u + 0.25, 1.95, 2.45, 0.35, ztop, j=0.02)
    B.fb(p, "mu_zinc", face, fp, u - 0.3, u + 0.3, 1.9, 3.0, 0.08, 0.55, j=0.02)
    for z in (3.5, 9.5, 15.0, 21.0):
        B.fb(p, "mu_iron", face, fp, u - 0.1, u + 0.1, -0.06, 2.1, z, z + 0.2, j=0.01)
        B.fb(p, "mu_iron", face, fp, u - 0.32, u + 0.32, 1.9, 2.5, z - 0.05, z + 0.25, j=0.01)


# ============================================================================= estrutura
def structure(c):
    B, sh = c.B, c.part("Shell")
    B.bx(sh, "mu_stone3", SITE[0] + 0.2, SITE[1] - 0.2, SITE[2] + 0.2, SITE[3] - 0.2, -0.6, 0.0, j=0.02)
    B.bx(sh, "mu_stone2", X0 + T - 0.1, X1 - T + 0.1, Y0 + T - 0.1, Y1 - T + 0.1, 0.05, 0.8, j=0.02)
    fh = [(a, b) + BAY_Z for a, b in FRONT_BAYS] + [DOOR]
    va.wall(B, sh, "mu_navy", 0, X0, X1, Y0, Y0 + T, 0.0, BZ, fh)
    sh_ = [(a, b) + BAY_Z for a, b in SIDE_BAYS]
    va.wall(B, sh, "mu_navy", 1, Y0 + T, Y1 - T, X0, X0 + T, 0.0, BZ, sh_)
    va.wall(B, sh, "mu_navy", 1, Y0 + T, Y1 - T, X1 - T, X1, 0.0, BZ, sh_)
    va.wall(B, sh, "mu_mortar", 0, X0, X1, Y0, Y0 + T, BZ, UZ, [(a, b) + WIN_Z for a, b in UP_WIN])
    sw = [(a, b) + WIN_Z for a, b in SIDE_WIN]
    va.wall(B, sh, "mu_mortar", 1, Y0 + T, Y1 - T, X0, X0 + T, BZ, UZ, sw)
    va.wall(B, sh, "mu_mortar", 1, Y0 + T, Y1 - T, X1 - T, X1, BZ, UZ, sw)
    va.wall(B, sh, "mu_mortar", 0, X0, X1, Y1 - T, Y1, 0.0, UZ, [(a, b) + WIN_Z for a, b in BACK_WIN])
    # lanternim (tambor) sobre o vazio central do telhado
    dx0, dx1, dy0, dy1, dz = DRUM
    hx = [(a, b) + DRUM_WZ for a, b in DRUM_WX]
    hy = [(a, b) + DRUM_WZ for a, b in DRUM_WY]
    va.wall(B, sh, "mu_mortar", 0, dx0, dx1, dy0, dy0 + T, UZ, dz, hx)
    va.wall(B, sh, "mu_mortar", 0, dx0, dx1, dy1 - T, dy1, UZ, dz, hx)
    va.wall(B, sh, "mu_mortar", 1, dy0 + T, dy1 - T, dx0, dx0 + T, UZ, dz, hy)
    va.wall(B, sh, "mu_mortar", 1, dy0 + T, dy1 - T, dx1 - T, dx1, UZ, dz, hy)


def runs_hall(front_gap=None, tower=True):
    r = []
    if front_gap:
        r += [("-y", Y0, X0 + 0.03, front_gap[0], False, False), ("-y", Y0, front_gap[1], X1, False, True)]
    else:
        r += [("-y", Y0, X0 + 0.03, X1, False, True)]
    r += [("+x", X1, Y0 + 0.08, Y1 - 0.08, False, False), ("+y", Y1, X0, X1, True, True),
          ("-x", X0, (TW[3] + 0.9) if tower else Y0 + 0.08, Y1 - 0.08, False, False)]
    return r


def runs_tower(full_x=False):
    x0, x1, y0, y1, _ = TW
    return [("-y", y0, x0, x1 + 0.03, True, False), ("-x", x0, y0 + 0.08, y1 - 0.08, False, False),
            ("+y", y1, x0, x1 + 0.05, True, False), ("+x", x1, y0 + 0.08, (y1 - 0.08) if full_x else -0.8, False, False)]


BELT = (((0.55, 0.35), (0.85, 0.7), (0.6, 0.22)), ("mu_navy2", "mu_slate2", "mu_cream_d"))
TOPC = (((0.45, 0.35), (0.55, 0.62), (0.55, 0.95)), ("mu_navy2", "mu_navy", "mu_navy_d"))


# ============================================================================= fachada principal
def facade_front(c):
    B, p = c.B, c.part("Fachada")
    fp = Y0
    door_s = (-6.5, 6.5, 0.0, 14.2)
    plinth(c, p, "-y", fp, X0 + 0.03, X1 + 0.45, [door_s])
    for a, b in FRONT_BAYS:
        bay(c, p, "-y", fp, a, b, *BAY_Z)
    for k in range(len(FRONT_BAYS) - 1):
        if FRONT_BAYS[k + 1][0] - FRONT_BAYS[k][1] < 3:
            pier(c, p, "-y", fp, (FRONT_BAYS[k][1] + FRONT_BAYS[k + 1][0]) / 2)
    for uc in (-9.0,):  # pilar largo entre a vitrine e a porta (lado esquerdo e direito)
        pier(c, p, "-y", fp, uc, w=1.6)
        pier(c, p, "-y", fp, -uc, w=1.6)
    B.bx(p, "mu_navy2", X1 - 1.85, X1 + 0.4, -0.4, 1.6, 2.2, 14.95, j=0.02)  # pilar de quina
    B.bx(p, "mu_navy_d", X1 - 2.0, X1 + 0.55, -0.55, 1.75, 14.83, 15.2, j=0.02)
    # portal da porta principal (pedra) + porta valorizada
    for s in (-1, 1):
        B.fb(p, "mu_stone1", "-y", fp, *sorted((s * 5.0, s * 6.4)), -0.06, 0.55, 0.05, 12.7, j=0.02)
        B.fb(p, "mu_stone2", "-y", fp, *sorted((s * 5.15, s * 6.25)), 0.5, 0.75, 0.05, 1.3, j=0.02)
    B.fb(p, "mu_stone1", "-y", fp, -6.6, 6.6, -0.06, 0.65, 12.0, 13.4, j=0.02)
    B.fb(p, "mu_navy2", "-y", fp, -6.8, 6.8, -0.06, 0.82, 13.35, 13.75, j=0.02)
    B.fb(p, "mu_gold", "-y", fp, -0.55, 0.55, -0.06, 0.9, 11.85, 13.9, j=0.02)  # pedra-chave dourada
    main_door(c, p)
    lantern(c, p, -7.6, 9.6)
    lantern(c, p, 7.6, 9.6)
    plaque(c, p, -9.1, ("HORARIO", "TER-DOM", "9H-18H"))
    plaque(c, p, 9.1, ("ENTRADA", "GRATIS", "TODOS"))
    # cinta entre terreo e superior + cornija do topo
    molding(c, p, [r for r in runs_hall((-10.6, 10.6)) if r[0] == "-y"], 15.3, *BELT, dentil=0)
    molding(c, p, [r for r in runs_hall() if r[0] == "-y"], 24.95, *TOPC, dentil=1)
    # andar superior: cantaria, janelas brancas, paineis de ripas, cunhal
    skips = [(-10.7, 10.7, 0, 30), (X1 - 2.1, X1 + 1, 0, 30)]
    stained = []
    for a, b in UP_WIN:
        skips.append(mwin(c, p, "-y", fp, a, b, *WIN_Z))
        stained.append((a - 0.4, b + 0.4, WIN_Z[0] - 0.65))
    for a, b in SLATS:
        skips.append((a - 0.1, b + 0.1, 16.0, 25.0))
        slat_panel(c, p, "-y", fp, a, b, 17.45, 24.75)
    ashlar(c, p, "-y", fp, X0 + 0.03, X1, 17.2, 24.95, skips, stained=stained)
    va.quoin(B, p, X1, Y0, 1, -1, 17.2, 24.95, style=QSTYLE)
    moss(c, p, "-y", fp, -38.0, -12.0, 5)
    moss(c, p, "-y", fp, 12.0, 38.0, 5)


def main_door(c, p):
    """Porta dupla de madeira e vidro aberta para dentro (folhas rebatidas contra a parede interna),
    batente de bronze no vao, bandeira com pinazios. Vao livre 10 x 9 (fluxo preservado)."""
    B, fp = c.B, Y0
    for s in (-1, 1):
        a, b = sorted((s * 5.0, s * 4.7))
        B.fb(p, "mu_gold_d", "-y", fp, a, b, -1.35, -0.15, FZ - 0.02, 12.0, j=0.01)
    B.fb(p, "mu_gold_d", "-y", fp, -4.75, 4.75, -1.3, -0.2, 9.75, 10.3, j=0.01)
    B.fb(p, "mu_glass", "-y", fp, -4.7, 4.7, -0.8, -0.72, 10.25, 11.98, j=0.01)
    for u in (-2.4, 0.0, 2.4):
        B.fb(p, "mu_gold_d", "-y", fp, u - 0.1, u + 0.1, -0.85, -0.65, 10.25, 11.98, j=0.01)
    B.fb(p, "mu_gold_d", "-y", fp, -4.72, 4.72, -0.85, -0.65, 11.05, 11.2, j=0.01)
    B.fb(p, "mu_stone1", "-y", fp, -5.0, 5.0, -1.45, 0.1, 0.4, FZ + 0.02, j=0.01)  # soleira
    for s in (-1, 1):  # folhas abertas, rebatidas contra a face interna da fachada (y = 1.5)
        u0, u1 = sorted((s * 5.25, s * 9.95))
        n0, n1 = -1.98, -1.46
        B.fb(p, "mu_wood", "-y", fp, u0, u1, n0, n1, FZ, 9.6, j=0.01)
        B.fb(p, "mu_wood_m", "-y", fp, u0 + 0.4, u1 - 0.4, n0 - 0.08, n0 + 0.1, FZ + 0.5, 3.6, j=0.01)
        B.fb(p, "mu_glass", "-y", fp, u0 + 0.5, u1 - 0.5, n0 - 0.05, n1 - 0.1, 4.2, 9.0, j=0.01)
        B.fb(p, "mu_gold", "-y", fp, u0 + 0.3, u1 - 0.3, n0 - 0.12, n0 + 0.05, FZ + 0.05, FZ + 0.45, j=0.01)
        hu = u1 - 0.6 if s < 0 else u0 + 0.6
        B.fb(p, "mu_gold", "-y", fp, hu - 0.12, hu + 0.12, n0 - 0.35, n0 + 0.05, 4.4, 6.4, j=0.01)


def lantern(c, p, u, z):
    """Lanterna de parede (bronze + vidro iluminado) ao lado da porta."""
    B = c.B
    B.fb(p, "mu_gold_d", "-y", Y0, u - 0.45, u + 0.45, -0.06, 0.2, z - 0.6, z + 1.6, j=0.01)
    B.fb(p, "mu_iron", "-y", Y0, u - 0.12, u + 0.12, 0.1, 1.0, z + 0.9, z + 1.15, j=0.01)
    B.fb(p, "mu_iron", "-y", Y0, u - 0.55, u + 0.55, 0.55, 1.65, z + 0.65, z + 0.95, j=0.01)
    B.fb(p, "mu_lamp", "-y", Y0, u - 0.4, u + 0.4, 0.7, 1.5, z - 0.6, z + 0.7, j=0.01)
    B.fb(p, "mu_iron", "-y", Y0, u - 0.5, u + 0.5, 0.62, 1.58, z - 0.85, z - 0.55, j=0.01)
    B.fb(p, "mu_iron", "-y", Y0, u - 0.15, u + 0.15, 0.95, 1.25, z - 1.2, z - 0.8, j=0.01)
    c.light(f"Door_Lantern_{'L' if u < 0 else 'R'}", "PointLight", (u, -1.1, z), "entrada", brightness=1.2, rng=14,
            night=True)


def plaque(c, p, u, lines):
    """Placa de bronze aparafusada no pilar ao lado da porta (horario / entrada)."""
    B, fp = c.B, Y0
    B.fb(p, "mu_gold_d", "-y", fp, u - 1.75, u + 1.75, -0.06, 0.62, 3.2, 7.1, j=0.01)
    B.fb(p, "mu_navy_d", "-y", fp, u - 1.55, u + 1.55, 0.5, 0.72, 3.4, 6.9, j=0.01)
    for i, txt in enumerate(lines):
        va.text(B, p, "mu_gold", "-y", fp - 0.7, u, 6.05 - i * 1.0, txt, 0.12, -0.12, 0.07)
    for uu in (u - 1.45, u + 1.45):
        for zz in (3.45, 6.85):
            B.fb(p, "mu_gold", "-y", fp, uu - 0.07, uu + 0.07, 0.6, 0.78, zz - 0.07, zz + 0.07, j=0.005)


def slat_panel(c, p, face, fp, u0, u1, z0, z1):
    """Painel de ripas verticais de madeira (essencia da fachada) com moldura marinho recuada."""
    B = c.B
    B.fb(p, "mu_navy", face, fp, u0, u1, -0.06, 0.18, z0 - 0.3, z0, j=0.02)
    B.fb(p, "mu_navy", face, fp, u0, u1, -0.06, 0.18, z1, z1 + 0.3, j=0.02)
    B.fb(p, "mu_navy_d", face, fp, u0 + 0.05, u1 - 0.05, -0.06, 0.05, z0 - 0.02, z1 + 0.02, j=0.02)
    k, u = 0, u0 + 0.15
    while u + 0.55 <= u1 - 0.1:
        B.fb(p, ("mu_wood_m", "mu_wood_l", "mu_wood")[k % 3], face, fp, u, u + 0.55, -0.06, 0.32, z0 + 0.02, z1 - 0.02,
             exact=True)
        u += 0.75
        k += 1


# ============================================================================= laterais e fundos
def facade_sides(c):
    B, p = c.B, c.part("FachadaLateral")
    for face, fp, west in (("-x", X0, True), ("+x", X1, False)):
        ua = TW[3] + 0.9 if west else Y0 + 0.1
        plinth(c, p, face, fp, ua, Y1 - 0.1)
        for a, b in SIDE_BAYS:
            if west and b < TW[3]:
                continue
            bay(c, p, face, fp, a, b, *BAY_Z)
        for k in range(len(SIDE_BAYS) - 1):
            uc = (SIDE_BAYS[k][1] + SIDE_BAYS[k + 1][0]) / 2
            if not (west and uc < TW[3] + 1.5):
                pier(c, p, face, fp, uc)
        pier(c, p, face, fp, 46.2, w=2.4)
        molding(c, p, [r for r in runs_hall() if r[0] == face], 15.3, *BELT)
        molding(c, p, [r for r in runs_hall() if r[0] == face], 24.95, *TOPC)
        skips, stained = [(48.0, 51, 0, 30), (-1, 1.75, 0, 30)], []
        for a, b in SIDE_WIN:
            skips.append(mwin(c, p, face, fp, a, b, *WIN_Z))
            stained.append((a - 0.4, b + 0.4, WIN_Z[0] - 0.65))
        for uc in (8.0, 25.0, 41.0):
            if not (west and uc < TW[3]):
                stone_pilaster(c, p, face, fp, uc, 17.25, 24.95)
                skips.append((uc - 1.05, uc + 1.05, 17.0, 25.0))
        ashlar(c, p, face, fp, ua if west else 1.75, Y1 - 1.9, 17.2, 24.95, skips, stained=stained, phase=0.8)
        downspout(c, p, face, fp, 47.4, 25.9)
        moss(c, p, face, fp, ua + 2, 46.0, 4)
        # arandelas externas (luz de seguranca) nos pilares
        for uc in (16.0, 30.0):
            sconce_out(c, p, face, fp, uc, 12.0)


def sconce_out(c, p, face, fp, u, z):
    B = c.B
    B.fb(p, "mu_iron", face, fp, u - 0.35, u + 0.35, 0.25, 0.5, z - 0.4, z + 0.6, j=0.01)
    B.fb(p, "mu_iron", face, fp, u - 0.1, u + 0.1, 0.45, 1.2, z + 0.3, z + 0.5, j=0.01)
    B.fb(p, "mu_gold_d", face, fp, u - 0.45, u + 0.45, 0.85, 1.6, z - 0.05, z + 0.4, j=0.01)
    B.fb(p, "mu_lamp", face, fp, u - 0.3, u + 0.3, 0.95, 1.5, z - 0.35, z + 0.02, j=0.01)
    n = 1.3
    pos = {"-x": (fp - n, u, z), "+x": (fp + n, u, z), "-y": (u, fp - n, z), "+y": (u, fp + n, z)}[face]
    c.light(f"Sconce_Out_{face[1]}{'W' if fp < 0 else 'E'}_{int(u)}", "PointLight", pos, "arandela", brightness=0.7,
            rng=10, night=True)


def facade_back(c):
    B, p = c.B, c.part("Fundos")
    fp = Y1
    plinth(c, p, "+y", fp, X0 - 0.45, X1 + 0.45)
    blind = [(-25.0, -15.0), (-5.0, 5.0), (15.0, 25.0)]
    skips = [(X0 - 1, X0 + 2.1, 0, 30), (X1 - 2.1, X1 + 1, 0, 30)]
    for a, b in blind:  # janelas cegas que ecoam o ritmo das vitrines
        skips.append((a - 0.5, b + 0.5, 3.6, 13.6))
        B.fb(p, "mu_navy", "+y", fp, a, b, -0.06, 0.05, 4.0, 13.0, j=0.02)
        for s0, s1 in ((a - 0.4, a + 0.05), (b - 0.05, b + 0.4)):
            B.fb(p, "mu_stone1", "+y", fp, s0, s1, -0.06, 0.35, 3.75, 13.35, j=0.02)
        B.fb(p, "mu_stone1", "+y", fp, a - 0.5, b + 0.5, -0.06, 0.6, 3.5, 3.9, j=0.02)
        B.fb(p, "mu_stone1", "+y", fp, a - 0.5, b + 0.5, -0.06, 0.42, 13.2, 13.8, j=0.02)
        for u in (a + (b - a) / 3, a + 2 * (b - a) / 3):
            B.fb(p, "mu_navy2", "+y", fp, u - 0.2, u + 0.2, -0.06, 0.2, 4.0, 13.0, j=0.02)
    ashlar(c, p, "+y", fp, X0, X1, 2.55, 15.3, skips, bw=3.0, bh=1.25, proud=0.22, ground=4.0, phase=0.4)
    molding(c, p, [r for r in runs_hall() if r[0] == "+y"], 15.3, *BELT)
    molding(c, p, [r for r in runs_hall() if r[0] == "+y"], 24.95, *TOPC)
    skips2, stained = [(X0 - 1, X0 + 2.1, 0, 30), (X1 - 2.1, X1 + 1, 0, 30)], []
    for a, b in BACK_WIN:
        skips2.append(mwin(c, p, "+y", fp, a, b, *WIN_Z))
        stained.append((a - 0.4, b + 0.4, WIN_Z[0] - 0.65))
    for uc in (-20.0, -8.0, 8.0, 20.0):
        stone_pilaster(c, p, "+y", fp, uc, 17.25, 24.95)
        skips2.append((uc - 1.05, uc + 1.05, 17.0, 25.0))
    ashlar(c, p, "+y", fp, X0, X1, 17.2, 24.95, skips2, stained=stained)
    for cx in (X0, X1):
        va.quoin(B, p, cx, Y1, 1 if cx > 0 else -1, 1, 2.55, 24.95, style=QSTYLE)
    for u in (-28.5, 28.5):
        downspout(c, p, "+y", fp, u, 25.9)
    # servico: condensadoras, grelha, medidor, caixotes e trepadeira
    for x in (-12.0, -9.0):
        B.bx(p, "mu_stone2", x - 1.3, x + 1.3, 50.4, 52.4, 0.0, 0.35, j=0.02)
        B.bx(p, "mu_white", x - 1.2, x + 1.2, 50.55, 52.2, 0.3, 2.6, j=0.02)
        B.bx(p, "mu_navy_d", x - 0.9, x + 0.9, 52.15, 52.28, 0.7, 2.3, j=0.01)
        for zz in (0.95, 1.4, 1.85):
            B.bx(p, "mu_iron", x - 0.85, x + 0.85, 52.2, 52.34, zz, zz + 0.12, j=0.01)
    B.fb(p, "mu_zinc", "+y", fp, -10.9, -10.1, -0.06, 2.1, 2.3, 2.6, j=0.01)
    B.fb(p, "mu_stone2", "+y", fp, 9.0, 11.4, -0.06, 0.65, 4.0, 6.8, j=0.02)
    B.fb(p, "mu_iron", "+y", fp, 9.2, 11.2, 0.6, 0.75, 4.2, 6.6, j=0.01)
    B.fb(p, "mu_white", "+y", fp, 9.6, 10.8, 0.7, 0.82, 5.4, 6.2, j=0.01)
    for k, (x, z) in enumerate(((31.0, 0.05), (33.0, 0.05), (32.0, 1.7))):
        B.bx(p, "mu_wood_l", x - 0.8, x + 0.8, 50.6, 52.2, z, z + 1.6, j=0.02)
        B.bx(p, "mu_wood_m", x - 0.85, x + 0.85, 50.55, 52.25, z + 0.6, z + 0.95, j=0.02)
    ivy(c, p, "+y", fp, -38.0, -30.5, 2.6, 14.0)
    ivy(c, p, "+y", fp, 34.0, 37.5, 2.6, 10.0)
    moss(c, p, "+y", fp, -38.0, 38.0, 8)


def ivy(c, p, face, fp, u0, u1, z0, zmax):
    rng, u = c.rng, u0
    while u < u1:
        z = z0
        top = zmax + rng.uniform(-3.0, 1.0)
        uu = u
        while z < top:
            uu = min(u1, max(u0, uu + rng.choice((-0.5, 0.0, 0.5))))
            h = rng.uniform(0.5, 0.9)
            c.B.fb(p, LEAVES[rng.randrange(3)], face, fp, uu - rng.uniform(0.3, 0.5), uu + rng.uniform(0.3, 0.5),
                   0.1, 0.3 + rng.uniform(0.0, 0.15), z, z + h, j=0.02)
            if rng.random() < 0.12:
                c.B.fb(p, "mu_fl_wht", face, fp, uu - 0.15, uu + 0.15, 0.25, 0.55, z + 0.2, z + 0.45, j=0.01)
            z += h * 0.8
        u += 1.2


# ============================================================================= torre
def tower(c):
    B, p = c.B, c.part("Torre")
    x0, x1, y0, y1, zt = TW
    B.bx(p, "mu_mortar", x0 + 0.6, x1 + 0.05, y0 + 0.6, y1 - 0.6, 0.05, zt - 1.1, j=0.02)
    wins = (5.0, 19.0, 29.0)
    hf = [(-48.0, -44.0, z, z + 6.5) for z in wins]
    hx = [(3.0, 7.0, z, z + 6.5) for z in wins]
    va.wall(B, p, "mu_mortar", 0, x0, x1, y0, y0 + 0.7, 0.0, zt - 1.1, hf)
    va.wall(B, p, "mu_mortar", 1, y0 + 0.7, y1, x0, x0 + 0.7, 0.0, zt - 1.1, hx)
    va.wall(B, p, "mu_mortar", 0, x0 + 0.7, x1, y1 - 0.7, y1, 0.0, zt - 1.1, hf)
    faces = (("-y", y0, hf, x0 - 0.45, x1 + 0.03), ("-x", x0, hx, y0 + 0.1, y1 - 0.1), ("+y", y1, hf, x0 - 0.45, x1 + 0.05))
    for face, fp, holes, ua, ub in faces:
        plinth(c, p, face, fp, ua, ub)
        skips = [(x0 - 1, x0 + 2.1, 0, 60), (x1 - 2.1, x1 + 1, 0, 60)] if face != "-x" else \
                [(y0 - 1, y0 + 2.1, 0, 60), (y1 - 2.1, y1 + 1, 0, 60)]
        stained = []
        for a, b, z, z2 in holes:
            B.fb(p, "mu_navy_d", face, fp, a + 0.05, b - 0.05, -0.75, -0.66, z, z2, j=0.01)  # fundo escuro
            skips.append(mwin(c, p, face, fp, a, b, z, z2, cols=2, rows=3))
            stained.append((a - 0.4, b + 0.4, z - 0.65))
            if z > 25:  # arco escalonado sobre a janela alta
                skips.append((a - 1.4, b + 1.4, z2, z2 + 3.4))
                uc = (a + b) / 2
                for k, w in enumerate((3.2, 2.4, 1.4)):
                    B.fb(p, "mu_stone1", face, fp, uc - w, uc + w, -0.06, 0.4 - k * 0.05, z2 + 1.2 + k * 0.6,
                         z2 + 1.85 + k * 0.6, j=0.02)
                B.fb(p, "mu_gold", face, fp, uc - 0.4, uc + 0.4, -0.06, 0.55, z2 + 1.1, z2 + 3.35, j=0.02)
        ashlar(c, p, face, fp, ua if face != "-x" else y0 + 0.1, ub, 2.55, 15.3, skips, ground=4.5, stained=stained)
        ashlar(c, p, face, fp, ua if face != "-x" else y0 + 0.1, ub, 17.2, zt - 1.25, skips, stained=stained,
               phase=1.1)
    # face +x acima do telhado do salao (z 28..39) e o trechinho da frente (y -2..0)
    ashlar(c, p, "+x", x1, y0 + 2.0, y1 - 2.1, 28.3, zt - 1.25, [], phase=0.6)
    for cx, cy, sx, sy, za in ((x0, y0, -1, -1, 2.55), (x0, y1, -1, 1, 2.55), (x1, y0, 1, -1, 2.55)):
        va.quoin(B, p, cx, cy, sx, sy, za, zt - 1.25, style=QSTYLE)
    molding(c, p, runs_tower(), 15.3, *BELT)
    molding(c, p, runs_tower(full_x=True), zt - 1.2, *TOPC, dentil=1)
    top = hip(c, p, c.part("Torre_Telhado"), x0 - 1.5, x1 + 1.5, y0 - 1.5, y1 + 1.5, zt + 0.2, 6, 2.0, 1.15, 1.25,
              ("mu_navy", "mu_slate1", "mu_slate2"))
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    finial(c, c.part("Torre_Telhado"), xc, yc, top, tall=4.6)


# ============================================================================= telhados
def shingle_face(c, p, face, fp, u0, u1, z0, z1, keys, rows=2):
    """Fiadas de telha de ardosia (placas 1.8 com junta 0.1, fiadas desencontradas e sobrepostas)."""
    rng, h = c.rng, (z1 - z0) / rows
    for r in range(rows):
        za, zb = z0 + r * h - (0.06 if r else 0.0), z0 + (r + 1) * h
        n1 = 0.12 + 0.07 * (rows - 1 - r)
        u = u0 - (0.9 if r % 2 else 0.0) + 0.03
        while u < u1:
            a, b = max(u, u0), min(u + 1.8, u1)
            if b - a > 0.3:
                key = keys[rng.randrange(len(keys))] if rng.random() > 0.05 else "mu_slate_w"
                c.B.fb(p, key, face, fp, a, b, -0.06, n1, za, zb, exact=True)
            u += 1.9


def hip(c, p_core, p_tiles, x0, x1, y0, y1, z0, n, step, dx, dy, cols):
    """Telhado piramidal escalonado (mesmo formato do original) com telhas, rufo e espigoes."""
    B = c.B
    tones = {"mu_navy": ("mu_navy", "mu_navy2", "mu_slate1"), "mu_slate1": ("mu_slate1", "mu_slate2", "mu_navy2"),
             "mu_slate2": ("mu_slate2", "mu_slate3", "mu_slate1")}
    for i in range(n):
        key = cols[0] if i == 0 else cols[1 + (i % 2)]
        a0, a1, b0, b1 = x0 + i * dx, x1 - i * dx, y0 + i * dy, y1 - i * dy
        za, zb = z0 + i * step, z0 + (i + 1) * step
        B.bx(p_core, key, a0 + 0.12, a1 - 0.12, b0 + 0.12, b1 - 0.12, za, zb, j=0.02)
        tk = tones[key]
        if a1 - a0 > 3.0 and b1 - b0 > 3.0:
            for face, fp, u0, u1 in (("-y", b0 + 0.12, a0 + 0.12, a1 - 0.12), ("+y", b1 - 0.12, a0 + 0.12, a1 - 0.12),
                                     ("-x", a0 + 0.12, b0 + 0.4, b1 - 0.4), ("+x", a1 - 0.12, b0 + 0.4, b1 - 0.4)):
                shingle_face(c, p_tiles, face, fp, u0 + 0.5, u1 - 0.5, za + 0.05, zb - 0.02, tk)
            # rufo (flashing) claro na borda do degrau e espigoes nos 4 cantos
            B.bx(p_core, "mu_slate3", a0 + 0.02, a1 - 0.02, b0 + 0.02, b1 - 0.02, zb - 0.18, zb + 0.02, j=0.01)
            for cx, cy in ((a0, b0), (a1, b0), (a0, b1), (a1, b1)):
                B.bx(p_tiles, "mu_navy_d", cx - 0.55, cx + 0.55, cy - 0.55, cy + 0.55, za + 0.05, zb + 0.18, j=0.02)
    return z0 + n * step


def finial(c, p, xc, yc, top, tall=4.6, lantern_cyan=False):
    B = c.B
    B.bx(p, "mu_navy_d", xc - 1.4, xc + 1.4, yc - 1.4, yc + 1.4, top - 0.2, top + 0.5, j=0.02)
    B.bx(p, "mu_gold_d", xc - 1.0, xc + 1.0, yc - 1.0, yc + 1.0, top + 0.45, top + 1.0, j=0.02)
    if lantern_cyan:
        B.bx(p, "mu_gold", xc - 1.6, xc + 1.6, yc - 1.6, yc + 1.6, top + 0.9, top + 1.3, j=0.02)
        for sx in (-1, 1):
            for sy in (-1, 1):
                B.bx(p, "mu_gold", xc + sx * 1.3 - 0.25, xc + sx * 1.3 + 0.25, yc + sy * 1.3 - 0.25,
                     yc + sy * 1.3 + 0.25, top + 1.2, top + 3.2, j=0.01)
        B.bx(p, "mu_cyan", xc - 1.15, xc + 1.15, yc - 1.15, yc + 1.15, top + 1.25, top + 3.05, j=0.01)
        B.bx(p, "mu_gold", xc - 1.9, xc + 1.9, yc - 1.9, yc + 1.9, top + 3.0, top + 3.5, j=0.02)
        B.bx(p, "mu_gold", xc - 1.2, xc + 1.2, yc - 1.2, yc + 1.2, top + 3.45, top + 3.9, j=0.02)
        base = top + 3.85
    else:
        base = top + 0.95
    B.bx(p, "mu_gold", xc - 0.35, xc + 0.35, yc - 0.35, yc + 0.35, base, base + tall, j=0.01)
    B.bx(p, "mu_gold", xc - 0.75, xc + 0.75, yc - 0.75, yc + 0.75, base + tall * 0.45, base + tall * 0.45 + 1.0, j=0.01)
    B.bx(p, "mu_gold", xc - 0.5, xc + 0.5, yc - 0.5, yc + 0.5, base + tall * 0.45 + 0.9, base + tall * 0.45 + 1.4, j=0.01)
    B.bx(p, "mu_gold_d", xc - 0.55, xc + 0.55, yc - 0.55, yc + 0.55, base + tall - 0.1, base + tall + 0.9, j=0.01)
    B.bx(p, "mu_gold", xc - 0.2, xc + 0.2, yc - 0.2, yc + 0.2, base + tall + 0.85, base + tall + 1.6, j=0.01)


def roof(c):
    """4 aneis escalonados de ardosia (mesma silhueta) + telhas, beiral com cachorros, calha e espigoes."""
    B, core, tiles, tiles2 = c.B, c.part("Telhado"), c.part("Telhado_Telhas"), c.part("Telhado_Telhas2")
    cols = ("mu_navy", "mu_slate1", "mu_slate2", "mu_slate1")
    tones = {"mu_navy": ("mu_navy", "mu_navy2", "mu_slate1"), "mu_slate1": ("mu_slate1", "mu_slate2", "mu_navy2"),
             "mu_slate2": ("mu_slate2", "mu_slate3", "mu_slate1")}
    dx0, dx1, dy0, dy1, _ = DRUM
    for k in range(4):
        ox0, ox1, oy0, oy1 = -42 + 3 * k, 42 - 3 * k, -2 + 3 * k, 52 - 3 * k
        z0 = UZ + 2 * k
        key = cols[k]
        for a0, a1, b0, b1 in ((ox0, ox1, oy0, dy0), (ox0, ox1, dy1, oy1), (ox0, dx0, dy0, dy1), (dx1, ox1, dy0, dy1)):
            B.bx(core, key, a0, a1, b0, b1, z0, z0 + 2.0, j=0.02)
        pt = tiles if k < 2 else tiles2
        for face, fp, u0, u1 in (("-y", oy0, ox0, ox1), ("+y", oy1, ox0, ox1), ("-x", ox0, oy0 + 0.3, oy1 - 0.3),
                                 ("+x", ox1, oy0 + 0.3, oy1 - 0.3)):
            if face == "-x" and k == 0:  # torre encostada: telhas so fora dela
                for a, b in va.sub_intervals([(u0, u1)], [(TW[2] - 0.5, TW[3] + 0.5)]):
                    shingle_face(c, pt, face, fp, a, b, z0 + 0.05, z0 + 1.98, tones[key])
                continue
            if face == "-y" and k == 0:  # frente do anel 0 comeca depois da torre
                u0 = TW[1] + 0.3
            shingle_face(c, pt, face, fp, u0 + 0.4, u1 - 0.4, z0 + 0.05, z0 + 1.98, tones[key])
        B.bx(core, "mu_slate3", ox0 + 0.02, ox1 - 0.02, oy0 + 0.02, oy1 - 0.02, z0 + 1.82, z0 + 2.03, j=0.01) \
            if False else None
        for a0, a1, b0, b1 in ((ox0, ox1, oy0, oy0 + 0.5), (ox0, ox1, oy1 - 0.5, oy1), (ox0, ox0 + 0.5, oy0 + 0.5, oy1 - 0.5),
                               (ox1 - 0.5, ox1, oy0 + 0.5, oy1 - 0.5)):
            if k == 0 and a1 <= ox0 + 0.6 and b0 < TW[3] + 0.5 and b1 > TW[2]:
                for s0, s1 in va.sub_intervals([(b0, b1)], [(TW[2] - 0.5, TW[3] + 0.5)]):
                    B.bx(core, "mu_slate3", a0 - 0.05, a1, s0, s1, z0 + 1.85, z0 + 2.08, j=0.01)
                continue
            B.bx(core, "mu_slate3", a0 - (0.05 if a0 == ox0 else 0), a1 + (0.05 if a1 == ox1 else 0),
                 b0 - (0.05 if b0 == oy0 else 0), b1 + (0.05 if b1 == oy1 else 0), z0 + 1.85, z0 + 2.08, j=0.01)
        for cx, cy in ((ox0, oy0), (ox1, oy0), (ox0, oy1), (ox1, oy1)):
            if k == 0 and cx < 0 and cy < 0:
                continue
            B.bx(core, "mu_navy_d", cx - 0.6, cx + 0.6, cy - 0.6, cy + 0.6, z0 + 0.05, z0 + 2.25, j=0.02)
    # telhas planas no campo de cima do 4o anel (visivel do morro)
    top = UZ + 8.0
    area = (-33.0, 33.0, 7.0, 43.0)
    hole = [(dx0 - 0.2, dx1 + 0.2, dy0 - 0.2, dy1 + 0.2)]
    y, r = area[2] + 0.55, 0
    while y < area[3] - 0.6:
        x = area[0] + 0.55 - (1.0 if r % 2 else 0.0)
        while x < area[1] - 0.55:
            for a0, a1, b0, b1 in va.rect_minus(max(x, area[0] + 0.55), min(x + 1.9, area[1] - 0.55), y,
                                                min(y + 1.4, area[3] - 0.63), hole):
                if a1 - a0 > 0.3 and b1 - b0 > 0.3:
                    key = ("mu_slate1", "mu_slate2", "mu_navy2")[c.rng.randrange(3)] if c.rng.random() > 0.05 \
                        else "mu_slate_w"
                    B.ex(tiles2, key, a0, a1, b0, b1, top - 0.15, top + 0.12 + 0.04 * (r % 2))
            x += 2.0
        y += 1.5
        r += 1
    eave(c, core)


def eave(c, p):
    """Beiral do 1o anel: cachorros (modilhoes) sob o balanco, calha de zinco com bocal nas quinas."""
    B, z0 = c.B, UZ
    runs = (("-y", Y0, X0 + 0.5, X1 - 0.5), ("+y", Y1, X0 - 1.0, X1 + 1.0), ("+x", X1, Y0 - 1.0, Y1 + 1.0),
            ("-x", X0, TW[3] + 0.6, Y1 + 1.0))
    for face, fp, u0, u1 in runs:
        u = u0 + 0.6
        while u < u1 - 0.6:
            if not (face == "-y" and -11.0 < u < 11.0):
                B.fb(p, "mu_navy_d", face, fp, u - 0.25, u + 0.25, 0.8, 1.9, z0 - 0.45, z0 + 0.06, j=0.01)
            u += 2.0
    # calha: canal em U pendurado na borda do anel 0 (x +-42, y -2/52)
    for a0, a1, b0, b1 in ((-42.6, 42.6, -2.6, -1.95), (-42.6, 42.6, 51.95, 52.6), (41.95, 42.6, -1.95, 51.95),
                           (-42.6, -41.95, TW[3] + 0.6, 51.95)):
        B.bx(p, "mu_zinc", a0, a1, b0, b1, z0 - 0.35, z0 + 0.35, j=0.01)
    B.bx(p, "mu_zinc", -42.6, -40.0, -2.6, -1.95, z0 - 0.35, z0 + 0.35, j=0.01) if False else None


# ============================================================================= lanternim (tambor)
def drum(c):
    B, p = c.B, c.part("Tambor")
    dx0, dx1, dy0, dy1, dz = DRUM
    zr = UZ + 8.0  # topo do 4o anel
    for face, fp, wins, ua, ub in (("-y", dy0, DRUM_WX, dx0, dx1), ("+y", dy1, DRUM_WX, dx0, dx1),
                                   ("-x", dx0, DRUM_WY, dy0, dy1), ("+x", dx1, DRUM_WY, dy0, dy1)):
        skips = [(ua - 1, ua + 2.1, 0, 60), (ub - 2.1, ub + 1, 0, 60)]
        for a, b in wins:
            skips.append(mwin(c, p, face, fp, a, b, *DRUM_WZ, cols=2, rows=2))
        pil = (-4.0, 4.0) if face in ("-y", "+y") else (20.5, 29.5)
        for uc in pil:
            stone_pilaster(c, p, face, fp, uc, zr - 0.1, dz - 1.15, w=0.7)
            skips.append((uc - 0.95, uc + 0.95, 0, 60))
        ashlar(c, p, face, fp, ua, ub, zr - 0.1, dz - 1.15, skips, bh=1.0)
    for cx, cy, sx, sy in ((dx0, dy0, -1, -1), (dx1, dy0, 1, -1), (dx0, dy1, -1, 1), (dx1, dy1, 1, 1)):
        va.quoin(B, p, cx, cy, sx, sy, zr - 0.1, dz - 1.15, style=QSTYLE)
    runs = [("-y", dy0, dx0, dx1, True, True), ("+y", dy1, dx0, dx1, True, True),
            ("-x", dx0, dy0 + 0.08, dy1 - 0.08, False, False), ("+x", dx1, dy0 + 0.08, dy1 - 0.08, False, False)]
    molding(c, p, runs, dz - 1.15, *TOPC, dentil=1)
    rt = c.part("Tambor_Telhado")
    top = hip(c, rt, rt, -18.5, 18.5, 6.5, 43.5, dz, 8, 2.0, 2.1, 2.1, ("mu_navy", "mu_slate1", "mu_slate2"))
    finial(c, rt, 0.0, 25.0, top, tall=2.6, lantern_cyan=True)
    c.light("Roof_Lantern", "PointLight", (0.0, 25.0, top + 2.2), "letreiro", color="#6FE8FF", brightness=1.5, rng=18,
            night=True)


# ============================================================================= portico + letreiro
def portico(c):
    B, p = c.B, c.part("Portico")
    # plataforma, piso de placas e degraus
    B.bx(p, "mu_stone2", -11.0, 11.0, -8.0, 0.45, 0.0, 0.92, j=0.02)
    y = -7.9
    while y < 0.2:
        x = -10.9
        while x < 10.8:
            B.ex(p, STONE[c.rng.randrange(3)], x + 0.05, min(x + 2.0, 10.9) - 0.05, y + 0.05, min(y + 2.0, 0.35) - 0.05,
                 0.85, 1.02)
            x += 2.0
        y += 2.0
    B.bx(p, "mu_stone1", -11.3, 11.3, -8.3, -7.7, 0.05, 1.06, j=0.02)  # borda/bocel do patamar
    B.bx(p, "mu_stone2", -9.9, 9.9, -10.3, -7.6, 0.0, 0.5, j=0.02)
    B.bx(p, "mu_stone1", -10.0, 10.0, -10.45, -9.9, 0.0, 0.56, j=0.02)
    for s in (-1, 1):  # muretas laterais do patamar
        B.bx(p, "mu_stone1", *sorted((s * 11.0, s * 12.0)), -8.4, 0.3, 0.0, 1.5, j=0.02)
        B.bx(p, "mu_pave", *sorted((s * 10.9, s * 12.1)), -8.5, 0.35, 1.45, 1.7, j=0.02)
    B.bx(p, "mu_velvet", -2.4, 2.4, -2.3, -0.45, 1.0, 1.1, j=0.01)  # capacho
    B.bx(p, "mu_gold", -2.5, 2.5, -2.4, -0.4, 0.98, 1.06, j=0.01)
    for x in (-7.5, -2.5, 2.5, 7.5):
        column(c, p, x, -5.6)
    # entablamento: arquitrave em 2 faixas, friso creme com letreiro MUSEU, cornija com denticulos
    B.bx(p, "mu_stone1", -10.4, 10.4, -7.6, 0.6, 15.0, 15.45, j=0.02)
    B.bx(p, "mu_stone2", -10.45, 10.45, -7.7, 0.6, 15.4, 15.8, j=0.02)
    B.bx(p, "mu_cream1", -10.5, 10.5, -7.4, 0.6, 15.75, 19.9, j=0.02)
    for s in (-1, 1):  # blocos de cantaria nas pontas do friso
        for k, z in enumerate((15.8, 17.2, 18.6)):
            B.fb(p, CREAM[(k + (s > 0)) % 3], "-y", -7.4, *sorted((s * 10.45, s * (9.95 - 0.3 * (k % 2)))), -0.06, 0.18,
                 z, z + 1.3, j=0.02)
    B.fb(p, "mu_gold", "-y", -7.4, -9.9, 9.9, -0.06, 0.32, 15.9, 19.75, j=0.02)
    B.fb(p, "mu_navy", "-y", -7.4, -9.6, 9.6, 0.1, 0.42, 16.15, 19.5, j=0.02)
    va.text(B, p, "mu_gold", "-y", -7.82, 0.0, 16.12, "MUSEU", 0.66, -0.06, 0.4)
    for uu in (-9.3, 9.3):  # estrelas de raridade nas pontas da placa
        B.fb(p, "mu_r_legend", "-y", -7.82, uu - 0.12, uu + 0.12, -0.06, 0.28, 17.1, 18.5, j=0.01)
        B.fb(p, "mu_r_legend", "-y", -7.82, uu - 0.55, uu + 0.55, -0.06, 0.26, 17.68, 17.92, j=0.01)
    corn = [("-y", -7.4, -10.5, 10.5, True, True), ("-x", -10.5, -7.32, 0.0, False, False),
            ("+x", 10.5, -7.32, 0.0, False, False)]
    zc = molding(c, p, corn, 19.85, ((0.4, 0.3), (0.55, 0.6), (0.5, 0.9)), ("mu_stone1", "mu_cream1", "mu_stone1"),
                 dentil=0)
    # frontao escalonado (4 degraus) com capas e emblema de gema
    for i, hw in enumerate((10.5, 7.8, 5.1, 2.4)):
        za = zc - 0.05 + i * 1.3
        B.bx(p, "mu_cream1" if i % 2 == 0 else "mu_cream2", -hw, hw, -7.0, 0.6, za, za + 1.35, j=0.02)
        B.bx(p, "mu_stone1", -hw - 0.3, hw + 0.3, -7.35, 0.6, za + 1.2, za + 1.5, j=0.02)
        if hw > 3:
            for s in (-1, 1):
                B.fb(p, "mu_navy_d", "-y", -7.0, *sorted((s * (hw - 0.6), s * (hw - 1.4))), -0.06, 0.12, za + 0.25,
                     za + 1.0, j=0.01)
    gz = zc + 0.25
    for k, (w, h) in enumerate(((0.5, 0.55), (1.3, 0.55), (2.0, 0.55), (1.3, 0.55), (0.5, 0.5))):
        B.fb(p, "mu_gold", "-y", -7.0, -w, w, -0.06, 0.4, gz + k * 0.5, gz + k * 0.5 + h, j=0.01)
    B.fb(p, "mu_cyan", "-y", -7.0, -0.55, 0.55, 0.3, 0.55, gz + 0.85, gz + 1.75, j=0.01)
    # forro do portico: vigas marinho e lanterna pendente
    for x in (-5.0, 0.0, 5.0):
        B.bx(p, "mu_navy", x - 0.35, x + 0.35, -7.2, 0.1, 14.4, 15.05, j=0.01)
    B.bx(p, "mu_iron", -0.12, 0.12, -3.62, -3.38, 12.3, 15.05, j=0.01)
    B.bx(p, "mu_gold_d", -0.7, 0.7, -4.2, -2.8, 11.9, 12.4, j=0.01)
    B.bx(p, "mu_lamp", -0.55, 0.55, -4.05, -2.95, 10.6, 11.95, j=0.01)
    B.bx(p, "mu_gold_d", -0.7, 0.7, -4.2, -2.8, 10.3, 10.65, j=0.01)
    c.light("Portico_Lantern", "PointLight", (0.0, -3.5, 11.2), "entrada", brightness=1.6, rng=18, shadows=True, night=True)
    for s in (-1, 1):  # projetores de chao iluminando o letreiro
        x = s * 5.5
        B.bx(p, "mu_iron", x - 0.5, x + 0.5, -9.6, -8.8, 0.5, 0.85, j=0.01)
        B.bx(p, "mu_iron", x - 0.4, x + 0.4, -9.45, -8.95, 0.8, 1.35, j=0.01)
        B.bx(p, "mu_lamp", x - 0.3, x + 0.3, -9.0, -8.85, 0.9, 1.3, j=0.01)
        c.light(f"Sign_Uplight_{'L' if s < 0 else 'R'}", "SpotLight", (x, -9.2, 1.2), "letreiro", brightness=3.0, rng=22,
                shadows=True, night=True, angle=40, target=[x * 0.4, -7.6, 17.9])
    for x in (-7.5, -2.5, 2.5, 7.5):
        c.light(f"Column_Uplight_{x:+.1f}", "SpotLight", (x, -7.0, 1.3), "entrada", brightness=0.9, rng=16,
                night=True, angle=30, target=[x, -5.6, 14.5])


def column(c, p, x, y):
    """Coluna classica voxel: plinto, toro, fuste octogonal com caneluras, colarinho, equino, abaco."""
    B = c.B
    B.bx(p, "mu_stone1", x - 1.3, x + 1.3, y - 1.4, y + 1.4, 0.95, 1.55, j=0.02)
    c.B.disc(p, "mu_column2", x, y, 1.15, 1.5, 1.9)
    B.bx(p, "mu_column", x - 1.0, x + 1.0, y - 1.0, y + 1.0, 1.85, 2.15, j=0.02)
    c.B.disc(p, "mu_column", x, y, 0.92, 2.1, 13.75)
    for s in (-1, 1):  # caneluras (filetes em tom mais escuro nas 4 faces)
        for off in (-0.3, 0.3):
            B.bx(p, "mu_column2", x + off - 0.07, x + off + 0.07, y + s * 0.9, y + s * 0.98, 2.3, 13.5, j=0.005) \
                if s < 0 else B.bx(p, "mu_column2", x + off - 0.07, x + off + 0.07, y + s * 0.98, y + s * 0.9, 2.3, 13.5,
                                   j=0.005)
            B.bx(p, "mu_column2", *sorted((x + s * 0.9, x + s * 0.98)), y + off - 0.07, y + off + 0.07, 2.3, 13.5, j=0.005)
    c.B.disc(p, "mu_column2", x, y, 1.02, 13.7, 14.0)
    B.bx(p, "mu_column", x - 1.05, x + 1.05, y - 1.05, y + 1.05, 13.95, 14.5, j=0.02)
    B.bx(p, "mu_stone1", x - 1.35, x + 1.35, y - 1.35, y + 1.35, 14.45, 15.05, j=0.02)


# ============================================================================= entorno
def site(c):
    B, p, e = c.B, c.part("Calcada"), c.part("Entorno")
    x0, x1, y0, y1 = SITE
    yc = y0 + 0.8  # meio-fio
    holes = [(X0 - 0.5, X1 + 0.5, Y0 - 0.5, Y1 + 0.5), (TW[0] - 0.5, TW[1] + 0.5, TW[2] - 0.5, TW[3] + 0.5),
             (-12.2, 12.2, -10.5, 0.5)]
    for sx in (-26, 26):
        holes.append((sx - 3.6, sx + 3.6, -13.6, -6.4))
    for px in (-33, -19, 19, 33):
        holes.append((px - 2.9, px + 2.9, -3.9, -0.1))
    for fx in (-37.0, 37.0):
        holes.append((fx - 1.1, fx + 1.1, -6.1, -3.9))
    y, r = yc + 0.05, 0
    while y < y1 - 0.05:
        x = x0 + (1.5 if r % 2 else 0.0)
        while x < x1 - 0.05:
            xa, xb = max(x, x0) + 0.05, min(x + 3.0, x1) - 0.05
            ya, yb = y + 0.05, min(y + 3.0, y1) - 0.05
            for a0, a1, b0, b1 in va.rect_minus(xa, xb, ya, yb, holes, g=0.05):
                if a1 - a0 > 0.35 and b1 - b0 > 0.35:
                    key = ("mu_pave", "mu_stone1", "mu_curb")[c.rng.randrange(3)] if c.rng.random() > 0.08 else "mu_stone2"
                    B.ex(p, key, a0, a1, b0, b1, -0.12, 0.06 + (0.02 if c.rng.random() < 0.1 else 0.0))
            x += 3.0
        y += 3.0
        r += 1
    B.bx(p, "mu_curb", x0, x1, y0, yc, -0.5, 0.18, j=0.02)
    B.bx(p, "mu_stone3", x0, x1, y0 - 0.0, y0 + 0.35, -0.45, 0.12, j=0.01) if False else None
    # estatuas (coroa e cartola) em pedestais escalonados com placa
    statue_base(c, e, -26.0, "COROA")
    statue_base(c, e, 26.0, "CARTOLA")
    crown_statue(c, e, -26.0)
    tophat_statue(c, e, 26.0)
    for fx, fk in ((-37.0, "mu_r_legend"), (37.0, "mu_r_epic")):
        banner(c, e, fx, fk)
    for x, y in ((-13.0, -9.0), (13.0, -9.0), (-46.0, -9.5), (38.5, -9.5)):
        lamp_post(c, e, x, y)
    for px in (-33, -19, 19, 33):
        planter(c, e, px)
    for s in (-1, 1):
        bench(c, e, s * 18.5, -10.6)
        bin_(c, e, s * 15.6, -11.0)
    # tufos de grama nas juntas perto do meio-fio (desgaste)
    for _ in range(14):
        x = c.rng.uniform(x0 + 1, x1 - 1)
        if any(h[0] < x < h[1] for h in holes[2:3]):
            continue
        yy = c.rng.uniform(yc + 0.2, yc + 1.2)
        B.bx(e, LEAVES[c.rng.randrange(3)], x, x + c.rng.uniform(0.3, 0.6), yy, yy + 0.35, 0.0, c.rng.uniform(0.25, 0.45),
             j=0.02)


def statue_base(c, p, sx, txt):
    B = c.B
    B.bx(p, "mu_stone2", sx - 3.5, sx + 3.5, -13.5, -6.5, 0.0, 0.6, j=0.02)
    B.bx(p, "mu_stone1", sx - 3.0, sx + 3.0, -13.0, -7.0, 0.55, 3.0, j=0.02)
    for k, z in enumerate((0.7, 1.55, 2.4)):
        for s0, s1 in ((sx - 3.05, sx - 0.05 + 0.6 * (k % 2)), (sx + 0.05 + 0.6 * (k % 2), sx + 3.05)):
            B.fb(p, STONE[(k + int(s0)) % 3], "-y", -13.0, s0 + 0.05, s1 - 0.05, -0.06, 0.12, z, z + 0.78, j=0.01)
    B.bx(p, "mu_stone2", sx - 3.4, sx + 3.4, -13.4, -6.6, 2.95, 3.6, j=0.02)
    B.fb(p, "mu_gold_d", "-y", -13.0, sx - 1.8, sx + 1.8, 0.05, 0.25, 1.2, 2.3, j=0.01)
    va.text(B, p, "mu_navy_d", "-y", -13.25, sx, 1.45, txt, 0.12, -0.05, 0.05)


def crown_statue(c, p, sx):
    B = c.B
    B.bx(p, "mu_velvet", sx - 2.8, sx + 2.8, -12.8, -7.2, 3.55, 4.1, j=0.02)  # almofada
    for a, b, cc, d in ((-2.6, 2.6, -12.6, -11.8), (-2.6, 2.6, -8.2, -7.4), (-2.6, -1.8, -12.6, -7.4), (1.8, 2.6, -12.6, -7.4)):
        B.bx(p, "mu_gold", sx + a, sx + b, cc, d, 4.05, 6.2, j=0.02)
    B.bx(p, "mu_gold_d", sx - 2.75, sx + 2.75, -12.75, -7.25, 4.0, 4.5, j=0.02)
    for dx, dy in ((-2.2, -12.2), (2.2, -12.2), (-2.2, -7.8), (2.2, -7.8), (0, -12.2), (0, -7.8), (-2.2, -10), (2.2, -10)):
        B.bx(p, "mu_gold", sx + dx - 0.4, sx + dx + 0.4, dy - 0.4, dy + 0.4, 6.1, 7.6, j=0.02)
        B.bx(p, "mu_gold_d", sx + dx - 0.25, sx + dx + 0.25, dy - 0.25, dy + 0.25, 7.55, 8.0, j=0.01)
    B.bx(p, "mu_red", sx - 0.6, sx + 0.6, -12.85, -12.5, 4.7, 5.7, j=0.01)
    B.bx(p, "mu_r_rare", sx - 2.0, sx - 1.2, -12.85, -12.5, 4.9, 5.5, j=0.01)
    B.bx(p, "mu_r_uncommon", sx + 1.2, sx + 2.0, -12.85, -12.5, 4.9, 5.5, j=0.01)
    B.bx(p, "mu_velvet_d", sx - 1.8, sx + 1.8, -11.8, -8.2, 4.05, 5.6, j=0.01)


def tophat_statue(c, p, sx):
    B = c.B
    B.bx(p, "mu_iron", sx - 3.0, sx + 3.0, -13.0, -7.0, 3.55, 4.15, j=0.02)
    B.bx(p, "mu_iron", sx - 2.0, sx + 2.0, -12.0, -8.0, 4.1, 10.0, j=0.02)
    B.bx(p, "mu_r_rare", sx - 2.1, sx + 2.1, -12.1, -7.9, 4.6, 5.6, j=0.02)
    B.bx(p, "mu_iron", sx - 2.15, sx + 2.15, -12.15, -7.85, 9.7, 10.25, j=0.02)
    B.bx(p, "mu_gold", sx + 1.0, sx + 1.7, -12.2, -11.95, 4.8, 5.4, j=0.01)  # fivela


def banner(c, p, fx, fk):
    B = c.B
    sgn = 1 if fx < 0 else -1
    B.bx(p, "mu_stone2", fx - 1.0, fx + 1.0, -6.0, -4.0, 0.0, 0.7, j=0.02)
    B.bx(p, "mu_stone1", fx - 0.7, fx + 0.7, -5.7, -4.3, 0.65, 1.3, j=0.02)
    B.bx(p, "mu_iron", fx - 0.25, fx + 0.25, -5.25, -4.75, 1.25, 22.0, j=0.01)
    for z in (6.0, 12.0):
        B.bx(p, "mu_gold_d", fx - 0.35, fx + 0.35, -5.35, -4.65, z, z + 0.3, j=0.01)
    B.bx(p, "mu_gold", fx - 0.5, fx + 0.5, -5.5, -4.5, 21.8, 22.6, j=0.01)
    B.bx(p, "mu_gold", fx - 0.3, fx + 0.3, -5.3, -4.7, 22.5, 23.6, j=0.01)
    a, b = sorted((fx, fx + sgn * 6.2))
    B.bx(p, "mu_iron", a, b, -5.12, -4.88, 21.05, 21.3, j=0.01)  # braco
    a, b = sorted((fx + sgn * 0.25, fx + sgn * 6.0))
    B.bx(p, fk, a, b, -5.15, -4.85, 16.0, 21.1, j=0.01)
    for k in range(3):  # faixas e rabo-de-andorinha
        zz = 16.6 + k * 1.6
        B.bx(p, "mu_white", a + 0.3, b - 0.3, -5.2, -4.8, zz, zz + 0.25, j=0.01)
    mid = (a + b) / 2
    B.bx(p, fk, a, mid - 0.4, -5.15, -4.85, 15.0, 16.05, j=0.01)
    B.bx(p, fk, mid + 0.4, b, -5.15, -4.85, 15.0, 16.05, j=0.01)
    for s in (-1, 1):  # estrela de raridade dos dois lados
        yy = -5.15 if s < 0 else -4.85
        B.bx(p, "mu_white", mid - 0.15, mid + 0.15, *sorted((yy, yy + s * 0.12)), 17.7, 19.7, j=0.01)
        B.bx(p, "mu_white", mid - 1.0, mid + 1.0, *sorted((yy, yy + s * 0.12)), 18.55, 18.85, j=0.01)


def lamp_post(c, p, x, y):
    B = c.B
    B.bx(p, "mu_stone2", x - 0.9, x + 0.9, y - 0.9, y + 0.9, 0.0, 0.7, j=0.02)
    B.bx(p, "mu_iron", x - 0.55, x + 0.55, y - 0.55, y + 0.55, 0.65, 2.0, j=0.02)
    B.bx(p, "mu_iron", x - 0.28, x + 0.28, y - 0.28, y + 0.28, 1.9, 10.3, j=0.02)
    for zz in (3.6, 7.6):
        B.bx(p, "mu_gold_d", x - 0.38, x + 0.38, y - 0.38, y + 0.38, zz, zz + 0.3, j=0.01)
    B.bx(p, "mu_iron", x - 0.8, x + 0.8, y - 0.8, y + 0.8, 10.2, 10.6, j=0.02)
    B.bx(p, "mu_lamp", x - 0.65, x + 0.65, y - 0.65, y + 0.65, 10.55, 12.0, j=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.bx(p, "mu_iron", x + sx * 0.72 - 0.08, x + sx * 0.72 + 0.08, y + sy * 0.72 - 0.08, y + sy * 0.72 + 0.08,
                 10.55, 12.0, j=0.01)
    B.bx(p, "mu_iron", x - 0.95, x + 0.95, y - 0.95, y + 0.95, 11.95, 12.4, j=0.02)
    B.bx(p, "mu_iron", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 12.35, 12.8, j=0.02)
    B.bx(p, "mu_gold", x - 0.12, x + 0.12, y - 0.12, y + 0.12, 12.75, 13.3, j=0.01)
    c.light(f"Street_Lamp_{int(x):+d}", "PointLight", (x, y, 11.3), "entrada", color="#FFD9A0", brightness=2.0, rng=24,
            shadows=True, night=True)


def planter(c, p, px):
    """Canteiro com meio-fio de pedra, terra, arbusto em camadas e flores."""
    B, rng = c.B, c.rng
    a0, a1, b0, b1 = px - 2.8, px + 2.8, -3.8, -0.2
    B.bx(p, "mu_soil", a0 + 0.3, a1 - 0.3, b0 + 0.3, b1 - 0.3, 0.0, 1.25, j=0.02)
    for q in ((a0, a1, b0, b0 + 0.4), (a0, a1, b1 - 0.4, b1), (a0, a0 + 0.4, b0 + 0.4, b1 - 0.4), (a1 - 0.4, a1, b0 + 0.4, b1 - 0.4)):
        B.bx(p, "mu_stone1", *q, 0.0, 1.45, j=0.02)
    B.bx(p, "mu_leaf2", px - 2.1, px + 2.1, -3.2, -0.8, 1.2, 2.4, j=0.02)
    B.bx(p, "mu_leaf1", px - 1.6, px + 1.4, -2.9, -1.0, 2.3, 3.3, j=0.02)
    B.bx(p, "mu_leaf3", px - 0.7, px + 0.9, -2.5, -1.3, 3.2, 3.9, j=0.02)
    for _ in range(7):
        x = rng.uniform(px - 2.0, px + 1.7)
        y = rng.choice((-3.35, -0.95))
        B.bx(p, FLOWERS[rng.randrange(4)], x, x + 0.35, y, y + 0.3, rng.uniform(1.9, 2.2), 2.55, j=0.01)


def bench(c, p, x, y):
    """Banco de praca virado para o museu (encosto no lado -y)."""
    B = c.B
    for a in (-2.0, 2.0):
        B.bx(p, "mu_iron", x + a - 0.18, x + a + 0.18, y - 0.7, y + 0.7, 0.0, 1.95, j=0.01)
        B.bx(p, "mu_iron", x + a - 0.18, x + a + 0.18, y - 0.75, y - 0.5, 1.85, 4.1, j=0.01)
    for k in range(4):
        B.bx(p, ("mu_wood_l", "mu_wood_m")[k % 2], x - 2.6, x + 2.6, y - 0.75 + k * 0.38, y - 0.43 + k * 0.38, 1.85, 2.1,
             j=0.01)
    for k in range(3):
        B.bx(p, "mu_wood_l", x - 2.6, x + 2.6, y - 0.72, y - 0.5, 2.5 + k * 0.5, 2.8 + k * 0.5, j=0.01)


def bin_(c, p, x, y):
    B = c.B
    B.bx(p, "mu_navy", x - 0.65, x + 0.65, y - 0.65, y + 0.65, 0.0, 2.6, j=0.02)
    B.bx(p, "mu_gold_d", x - 0.7, x + 0.7, y - 0.7, y + 0.7, 2.1, 2.3, j=0.01)
    B.bx(p, "mu_navy_d", x - 0.75, x + 0.75, y - 0.75, y + 0.75, 2.55, 2.85, j=0.02)


# ============================================================================= montagem
def write_json(c, S):
    lights = []
    for d in c.B.lights:
        e = dict(d)
        for k in ("pos", "target"):
            if k in e:
                e[k] = [round(v * S, 3) for v in e[k]]
        lights.append(e)
    out = {
        "landmark": "Museu das Raridades",
        "axes": "Blender (Z up), studs, relativo a origem do predio (LM_Museum_MapAnchor)",
        "color_default": "#FFE2B0",
        "layers": {
            "teto": "lustre do lanternim + pendentes (quente 2700K), sempre ligados",
            "spot": "SpotLight nas pecas (quadros, vitrines, pedestais, T-Rex)",
            "arandela": "arandelas de parede (internas e externas)",
            "janela": "SurfaceLight nas vitrines/janelas (luz do dia entrando), desligar a noite",
            "entrada": "lanternas da porta, portico, postes (night_only)",
            "letreiro": "projetores do MUSEU e lanterna do lanternim (night_only)",
        },
        "lighting_suggestion": {"Brightness": 2.0, "EnvironmentDiffuseScale": 0.6,
                                "note": "Ligar night_only quando Lighting.ClockTime < 6.5 ou > 18."},
        "lights": lights,
    }
    path = os.path.join(_HERE, "..", "..", "..", "fbx", "map", "museum_lights.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return len(lights)


def _sync_materials(B):
    """Materiais ja existentes sao reutilizados pelo kit: reaplica a cor da paleta (iteracao de tons)."""
    for key, (hx, rough) in B.palette.items():
        m = bpy.data.materials.get(B.mat_prefix + key)
        if m is None or not m.use_nodes:
            continue
        c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
            bsdf.inputs["Roughness"].default_value = rough
        m.diffuse_color = (*lin, ALPHA.get(key, 1.0))


def build(ns, col, origin):
    S = ns["S"]
    B = va.Builder(PAL, no_studs=NO_STUDS, alpha=ALPHA, seed=12, mat_prefix="M_LM_")
    c = Ctx(ns, B)
    extra = interior.reserve(c)  # telas e colisao entram no registro antes de tudo
    structure(c)
    facade_front(c)
    facade_sides(c)
    facade_back(c)
    tower(c)
    roof(c)
    drum(c)
    portico(c)
    site(c)
    interior.build(c)
    objs = B.finish(col, origin=origin, scale=S)
    _sync_materials(B)
    objs += extra(col, origin)
    n = write_json(c, S)
    print("museum lights:", n)
    return objs
