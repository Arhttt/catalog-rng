"""Cafe "Grao & Brasa" - cafe de esquina em estilo studs/voxel (substitui o Cafe rosa).

Chamado por remodel_landmarks.build_cafe: `build(globals(), col, origin)`; usa a API de Part de la
(`p.box(key, x0, x1, y0, y1, z0, z1, exact=False, jit=0.2)`), escala S=1.1 aplicada no finish.

Coordenadas em studs no espaco local do predio:
  lote 40 x 32 (x -20..20, y 0..32), fachada principal voltada para -y, z=0 = topo da calcada base.
  piso interno FZ=1.2, forro CZ=15.2 (pe-direito 14), deck do terraco DZ=16.2, mureta ate PZ=17.7.

Regras de malha (qa_check roblox): grades repetidas (tijolos, pisos, tabuas, pixels) usam caixas
`exact` com frestas reais e penetram a base; props usam jitter pequeno (planos unicos, zero z-fighting).
"""

import json
import math
import os
import random

import bpy

import importlib

import cafe_gb_interior as interior
import cafe_gb_terrace as terrace

importlib.reload(interior)
importlib.reload(terrace)

FZ, CZ, DZ, PZ = 1.2, 15.2, 16.2, 17.7
X0, X1, Y0, Y1 = -20.0, 20.0, 0.0, 32.0
PAD = (-31.5, 31.5, -26.2, 36.2)  # pegada da calcada/fundacao (studs)
# escala do cafe no mapa: 1.1 era o padrao dos landmarks; 1.925 (= 1.1 x 1.75) poe o cafe na escala
# da Biblioteca/Museu (~80 x 65 x 48 studs) sem redesenhar nada. Grade de studs (UV 1 stud) nao muda.
CAFE_S = 1.925
_HERE = os.path.dirname(os.path.abspath(__file__))

PAL_GB = {
    "gb_brick1": ("A0522D", 0.78), "gb_brick2": ("8B4513", 0.8), "gb_brick3": ("B5653A", 0.76),
    "gb_wood_d": ("4A3020", 0.7), "gb_wood_d2": ("5C3A21", 0.68), "gb_wood_l": ("C19A6B", 0.62),
    "gb_wood_l2": ("AD8757", 0.64), "gb_olive": ("556B2F", 0.62), "gb_olive_d": ("46592A", 0.66),
    "gb_brass": ("B8860B", 0.3), "gb_black": ("1E1E1E", 0.45), "gb_cream": ("F3E5C8", 0.7),
    "gb_cream2": ("E6D5B3", 0.72), "gb_conc": ("B3AEA5", 0.85), "gb_conc2": ("A19C93", 0.86),
    "gb_conc_d": ("75716B", 0.88), "gb_marble": ("EFECE6", 0.18), "gb_marble_v": ("D6D0C6", 0.2),
    "gb_glass": ("CFE6EE", 0.05), "gb_steam": ("F6F6F4", 0.5), "gb_steel": ("C8CDD2", 0.22),
    "gb_lamp": ("FFE2B0", 0.3), "gb_neon": ("FFD27A", 0.3), "gb_heat": ("FF8A3D", 0.3),
    "gb_leaf1": ("4E7A2E", 0.6), "gb_leaf2": ("6A9A3A", 0.58), "gb_leaf3": ("37592A", 0.62),
    "gb_fl_red": ("C8372D", 0.55), "gb_fl_yel": ("E8C23A", 0.55), "gb_fl_wht": ("F4F1EA", 0.55),
    "gb_lav": ("8E6BBF", 0.55), "gb_jute": ("C8A97A", 0.9), "gb_jute_d": ("A88A5E", 0.9),
    "gb_soil": ("3B2A1E", 0.95), "gb_bean": ("3A2216", 0.5), "gb_chalk": ("2E3430", 0.8),
    "gb_chalkw": ("EDEBE3", 0.8), "gb_cork": ("B98A5A", 0.9), "gb_paper": ("F2EEE2", 0.8),
    "gb_paper2": ("F1DC8A", 0.8), "gb_paper3": ("A9CBE0", 0.8), "gb_leather": ("6B3A22", 0.5),
    "gb_rug": ("8A3A28", 0.9), "gb_pastry": ("D9A441", 0.6), "gb_cake_c": ("5A3420", 0.6),
    "gb_cake_p": ("E7A3A8", 0.6), "gb_red": ("C62828", 0.45), "gb_blue": ("3A5F7D", 0.6),
    "gb_mustard": ("D3A23A", 0.6), "gb_stone1": ("8E8A84", 0.88), "gb_stone2": ("77736D", 0.9),
    "gb_screen": ("1F2B33", 0.2), "gb_ui": ("6FB7C6", 0.3),
}
NO_STUDS_GB = {"gb_glass", "gb_steam", "gb_brass", "gb_black", "gb_steel", "gb_lamp", "gb_neon", "gb_heat",
               "gb_marble", "gb_marble_v", "gb_chalk", "gb_chalkw", "gb_paper", "gb_paper2", "gb_paper3",
               "gb_screen", "gb_ui", "gb_leather", "gb_red", "gb_fl_red", "gb_fl_yel", "gb_fl_wht", "gb_lav"}
ALPHA = {"gb_glass": 0.4, "gb_steam": 0.45}
BRICKS = ("gb_brick1", "gb_brick2", "gb_brick3")
LEAVES = ("gb_leaf1", "gb_leaf2", "gb_leaf3")
FLOWERS = ("gb_fl_red", "gb_fl_yel", "gb_fl_wht")

FONT = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"], "L": ["100", "100", "100", "100", "111"],
    "M": ["10001", "11011", "10101", "10001", "10001"], "N": ["1001", "1101", "1011", "1001", "1001"],
    "O": ["010", "101", "101", "101", "010"], "P": ["110", "101", "110", "100", "100"],
    "R": ["110", "101", "110", "101", "101"], "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"], "U": ["101", "101", "101", "101", "111"],
    "W": ["10001", "10001", "10101", "11011", "10001"], "Y": ["101", "101", "010", "010", "010"],
    "Ã": ["011", "110", "000", "010", "101", "111", "101", "101"],
    "É": ["001", "010", "000", "111", "100", "110", "100", "111"],
    "&": ["01100", "10010", "01101", "10010", "01101"], "$": ["011", "110", "010", "011", "110"],
    "-": ["000", "000", "111", "000", "000"], ".": ["0", "0", "0", "0", "1"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"], "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "110"],
    " ": ["00", "00", "00", "00", "00"],
}


class Ctx:
    def __init__(self, ns):
        self.ns = ns
        self.rng = random.Random(27)
        self.lights = []
        self.p = {}

    def light(self, name, kind, pos, color="#FFB46B", brightness=1.0, rng=12.0, shadows=False, **kw):
        d = {"name": name, "type": kind, "pos": list(pos), "color": color, "brightness": brightness,
             "range": rng, "shadows": shadows}
        d.update(kw)
        self.lights.append(d)


# ============================================================================= primitivas
# ---- registro espacial de planos (anti z-fighting): um plano so evita outro se as caixas se sobrepoem de fato
_REG: dict = {}
_JR = random.Random(2701)
_BK = 0.001


def _rect(axis, b):
    return (b[2], b[3], b[4], b[5]) if axis == 0 else (b[0], b[1], b[4], b[5]) if axis == 1 else b[:4]


def _hit(axis, sign, v, r):
    k = round(v / _BK)
    for kk in range(k - 2, k + 3):
        for q in _REG.get((axis, sign, kk), ()):
            if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
                return True
    return False


def _add(axis, sign, v, r):
    _REG.setdefault((axis, sign, round(v / _BK)), []).append(r)


def bx(p, k, x0, x1, y0, y1, z0, z1, j=0.04):
    b = [min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)]
    if b[1] - b[0] < 1e-4 or b[3] - b[2] < 1e-4 or b[5] - b[4] < 1e-4:
        return
    hi = max(j, 0.012)
    m = hi * 3 + 0.01
    pad = [b[0] - m, b[1] + m, b[2] - m, b[3] + m, b[4] - m, b[5] + m]
    out = list(b)
    for axis in range(3):
        r = _rect(axis, pad)
        for side, sign in ((0, -1), (1, 1)):
            v = b[axis * 2 + side]
            nv = v + sign * _JR.uniform(0.004, hi)
            for t in range(120):
                if not _hit(axis, sign, nv, r):
                    break
                nv = v + sign * _JR.uniform(0.004, hi * (1.0 + t / 20.0))
            _add(axis, sign, nv, r)
            out[axis * 2 + side] = nv
    p.box(k, *out, exact=True)


def ex(p, k, x0, x1, y0, y1, z0, z1):
    b = (x0, x1, y0, y1, z0, z1)
    for axis in range(3):
        r = _rect(axis, b)
        _add(axis, -1, b[axis * 2], r)
        _add(axis, 1, b[axis * 2 + 1], r)
    p.box(k, x0, x1, y0, y1, z0, z1, exact=True)


def fb(p, k, face, fp, u0, u1, n0, n1, z0, z1, exact=False, j=0.04):
    """Caixa relativa a uma face: u ao longo da parede, n para fora do plano fp."""
    if face == "-y":
        a = (u0, u1, fp - n1, fp - n0)
    elif face == "+y":
        a = (u0, u1, fp + n0, fp + n1)
    elif face == "-x":
        a = (fp - n1, fp - n0, u0, u1)
    else:
        a = (fp + n0, fp + n1, u0, u1)
    if exact:
        ex(p, k, a[0], a[1], a[2], a[3], z0, z1)
    else:
        bx(p, k, a[0], a[1], a[2], a[3], z0, z1, j)


def _loc(cx, cy, face, a, b):
    if face == "+y":
        return cx + a, cy + b
    if face == "-y":
        return cx - a, cy - b
    if face == "+x":
        return cx + b, cy - a
    return cx - b, cy + a


def lb(p, k, cx, cy, face, a0, a1, b0, b1, z0, z1, j=0.04):
    """Caixa no frame local de um movel: b aponta para `face` (encosto), a e lateral."""
    pts = [_loc(cx, cy, face, a, b) for a in (a0, a1) for b in (b0, b1)]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    bx(p, k, min(xs), max(xs), min(ys), max(ys), z0, z1, j)


def disc(p, k, cx, cy, r, z0, z1, j=0.03):
    """'Redondo' voxel: duas caixas cruzadas (octogono escalonado)."""
    bx(p, k, cx - r, cx + r, cy - r * 0.58, cy + r * 0.58, z0, z1, j)
    bx(p, k, cx - r * 0.58, cx + r * 0.58, cy - r, cy + r, z0, z1, j)


def _sub(segs, cuts):
    out = list(segs)
    for c0, c1 in cuts:
        nxt = []
        for a, b in out:
            if c1 <= a or c0 >= b:
                nxt.append((a, b))
                continue
            if c0 > a:
                nxt.append((a, c0))
            if c1 < b:
                nxt.append((c1, b))
        out = nxt
    return out


def glyph(ch):
    return FONT.get(ch, FONT[" "])


def text_width(txt, px):
    return (sum(len(glyph(c)[0]) for c in txt) + len(txt) - 1) * px


def text(p, k, face, fp, u, z0, txt, px, n0, n1, pz=None, align="c"):
    """Texto pixel (runs horizontais fundidos), base em z0, lido de frente para `face`."""
    pz = pz or px
    sgn = {"-y": 1, "+y": -1, "+x": 1, "-x": -1}[face]
    total = text_width(txt, px)
    start = u - sgn * total / 2 if align == "c" else (u if align == "l" else u - sgn * total)
    pos = 0.0
    for ch in txt:
        rows = glyph(ch)
        nr = len(rows)
        for r, row in enumerate(rows):
            zb = z0 + (nr - 1 - r) * pz
            k0 = None
            for i, bit in enumerate(row + "0"):
                if bit == "1" and k0 is None:
                    k0 = i
                elif bit != "1" and k0 is not None:
                    a, b = start + sgn * (pos + k0 * px), start + sgn * (pos + i * px)
                    fb(p, k, face, fp, min(a, b) + 0.01, max(a, b) - 0.01, n0, n1, zb + 0.01, zb + pz - 0.01, exact=True)
                    k0 = None
        pos += (len(rows[0]) + 1) * px
    return total


def brick_face(c, p, face, fp, u0, u1, z0, z1, skips=(), proud=0.15, phase=0.0, ground=3.5):
    """Tijolos 2x1 em amarracao (running bond), cores sorteadas, mais escuros perto do chao.
    skips: (u0, u1, z0, z1) onde nao ha tijolo (aberturas, pilastras, vergas...)."""
    rng, z, k = c.rng, z0, 0
    while z < z1 - 0.15:
        zt = min(z + 0.9, z1)
        cuts = [(s[0] - 0.1, s[1] + 0.1) for s in skips if s[2] < zt and s[3] > z]
        u = u0 - phase - (1.0 if k % 2 else 0.0) + 0.03
        while u < u1:
            for a, b in _sub([(max(u, u0), min(u + 1.9, u1))], cuts):
                if b - a < 0.3:
                    continue
                if z < ground and rng.random() < 0.55:
                    key = "gb_brick2"
                else:
                    key = BRICKS[rng.randrange(3)]
                pr = proud + (0.05 if rng.random() < 0.07 else 0.0)
                fb(p, key, face, fp, a, b, -0.06, pr, z, zt, exact=True)
            u += 2.0
        z += 1.0
        k += 1


def pilaster(c, p, face, fp, uc, z0, z1, w=1.2):
    """Pilastra de tijolo saliente 0.4 (fiadas alternando 1 inteiro / 2 meios)."""
    k, z = 0, z0
    while z < z1 - 0.15:
        zt = min(z + 0.9, z1)
        if k % 2 == 0:
            fb(p, BRICKS[c.rng.randrange(3)], face, fp, uc - w / 2, uc + w / 2, -0.06, 0.4, z, zt, exact=True)
        else:
            fb(p, BRICKS[c.rng.randrange(3)], face, fp, uc - w / 2, uc - 0.05, -0.06, 0.4, z, zt, exact=True)
            fb(p, BRICKS[c.rng.randrange(3)], face, fp, uc + 0.05, uc + w / 2, -0.06, 0.4, z, zt, exact=True)
        z += 1.0
        k += 1


def soldier_lintel(c, p, face, fp, u0, u1, z0, keystone=True):
    """Verga de tijolos em soldado (em pe) sobre uma abertura."""
    n = max(3, round((u1 - u0) / 1.0))
    w = (u1 - u0) / n
    mid = n // 2
    for i in range(n):
        a, b = u0 + i * w + 0.05, u0 + (i + 1) * w - 0.05
        if keystone and i == mid and n % 2 == 1:
            fb(p, "gb_cream2", face, fp, a - 0.05, b + 0.05, -0.06, 0.38, z0 - 0.1, z0 + 2.15, exact=True)
        else:
            fb(p, BRICKS[c.rng.randrange(3)], face, fp, a, b, -0.06, 0.25, z0, z0 + 1.9, exact=True)


def quoin(c, p, cx, cy, sx, sy, z0, z1):
    """Cunhal (quoin) de pedra creme alternado no canto (cx, cy); sx/sy = sentido para fora."""
    fa, fpa = ("-y" if sy < 0 else "+y"), cy
    fbb, fpb = ("-x" if sx < 0 else "+x"), cx
    k, z = 0, z0
    while z < z1 - 0.2:
        zt = min(z + 0.9, z1)
        key = "gb_cream2" if k % 2 == 0 else "gb_cream"
        if k % 2 == 0:
            ua = sorted((cx + sx * 0.4, cx - sx * 1.9))
            fb(p, key, fa, fpa, ua[0], ua[1], -0.06, 0.4, z, zt, exact=True)
            ub = sorted((cy - sy * 0.16, cy - sy * 1.1))
            fb(p, key, fbb, fpb, ub[0], ub[1], -0.06, 0.4, z, zt, exact=True)
        else:
            ub = sorted((cy + sy * 0.4, cy - sy * 1.6))
            fb(p, key, fbb, fpb, ub[0], ub[1], -0.06, 0.4, z, zt, exact=True)
            ua = sorted((cx - sx * 0.1, cx - sx * 1.05))
            fb(p, key, fa, fpa, ua[0], ua[1], -0.06, 0.4, z, zt, exact=True)
        z += 1.0
        k += 1


# ============================================================================= janelas e portas
def window(c, p, face, fp, u0, u1, z0, z1, cols=4, rows=3, box=True, lintel=True, sill=True):
    """Janela recuada 0.4 com esquadria verde-oliva em grade, vidro, peitoril e floreira.
    fp = plano EXTERNO da parede; a parede tem 1 stud (o buraco ja existe)."""
    # esquadria: perimetro + montantes (caixilhos 0.3), recuada (n negativo = para dentro)
    fb(p, "gb_olive", face, fp, u0 - 0.05, u0 + 0.3, -0.75, -0.4, z0 - 0.05, z1 + 0.05, exact=True)
    fb(p, "gb_olive", face, fp, u1 - 0.3, u1 + 0.05, -0.75, -0.4, z0 - 0.05, z1 + 0.05, exact=True)
    fb(p, "gb_olive", face, fp, u0 + 0.3, u1 - 0.3, -0.74, -0.41, z0 - 0.05, z0 + 0.3, exact=True)
    fb(p, "gb_olive", face, fp, u0 + 0.3, u1 - 0.3, -0.74, -0.41, z1 - 0.3, z1 + 0.05, exact=True)
    for i in range(1, cols):
        uc = u0 + (u1 - u0) * i / cols
        fb(p, "gb_olive_d", face, fp, uc - 0.15, uc + 0.15, -0.7, -0.45, z0 + 0.29, z1 - 0.29, exact=True)
    for j in range(1, rows):
        zc = z0 + (z1 - z0) * j / rows
        fb(p, "gb_olive_d", face, fp, u0 + 0.29, u1 - 0.29, -0.72, -0.47, zc - 0.15, zc + 0.15, exact=True)
    fb(p, "gb_glass", face, fp, u0 + 0.1, u1 - 0.1, -0.62, -0.55, z0 + 0.1, z1 - 0.1, exact=True)
    # moldura saliente (guarnicao) nas laterais
    fb(p, "gb_olive", face, fp, u0 - 0.35, u0 + 0.02, -0.06, 0.3, z0 - 0.02, z1 + 0.08, exact=True)
    fb(p, "gb_olive", face, fp, u1 - 0.02, u1 + 0.35, -0.06, 0.3, z0 - 0.02, z1 + 0.08, exact=True)
    if lintel:
        soldier_lintel(c, p, face, fp, u0 - 0.4, u1 + 0.4, z1 + 0.12)
    if sill:
        fb(p, "gb_conc", face, fp, u0 - 0.5, u1 + 0.5, -0.38, 0.72, z0 - 0.5, z0 + 0.06, j=0.02)
        fb(p, "gb_conc2", face, fp, u0 - 0.45, u1 + 0.45, 0.2, 0.62, z0 - 0.62, z0 - 0.45, j=0.02)
    if box:
        flowerbox(c, p, face, fp, u0 - 0.2, u1 + 0.2, z0)


def flowerbox(c, p, face, fp, u0, u1, zs):
    """Floreira de madeira cheia de flores voxel (vermelho/amarelo/branco), 2 tons de folha."""
    rng = c.rng
    zb, zt = zs - 1.75, zs - 0.95
    fb(p, "gb_wood_d2", face, fp, u0, u1, 0.05, 1.25, zb, zt, j=0.02)
    fb(p, "gb_wood_d", face, fp, u0 - 0.05, u1 + 0.05, 1.2, 1.32, zb + 0.08, zb + 0.32, j=0.02)
    fb(p, "gb_wood_d", face, fp, u0 - 0.05, u1 + 0.05, 1.2, 1.32, zt - 0.3, zt - 0.06, j=0.02)
    fb(p, "gb_soil", face, fp, u0 + 0.15, u1 - 0.15, 0.2, 1.1, zt - 0.2, zt + 0.05, j=0.02)
    for uu in (u0 + 0.7, u1 - 0.7):  # maos-francesas de ferro
        fb(p, "gb_black", face, fp, uu - 0.12, uu + 0.12, -0.05, 0.2, zb - 0.8, zb + 0.1, j=0.02)
        fb(p, "gb_black", face, fp, uu - 0.12, uu + 0.12, -0.05, 1.0, zb - 0.15, zb + 0.02, j=0.02)
    u = u0 + 0.2
    while u < u1 - 0.4:
        w = rng.uniform(0.5, 0.9)
        b = min(u + w, u1 - 0.2)
        fb(p, LEAVES[rng.randrange(2)], face, fp, u, b, 0.25, 1.15, zt, zt + rng.uniform(0.35, 0.65), j=0.02)
        if rng.random() < 0.8:
            um = (u + b) / 2 + rng.uniform(-0.15, 0.15)
            fl = FLOWERS[rng.randrange(3)]
            n0 = rng.uniform(0.75, 0.95)
            fb(p, fl, face, fp, um - 0.2, um + 0.2, n0, n0 + 0.4, zs - 0.05, zs + rng.uniform(0.25, 0.5), j=0.02)
            fb(p, "gb_leaf2", face, fp, um - 0.08, um + 0.08, n0 + 0.12, n0 + 0.28, zt + 0.3, zs, j=0.02)
        if rng.random() < 0.35:  # folhagem pendente
            fb(p, "gb_leaf3", face, fp, u + 0.1, u + 0.4, 1.25, 1.42, zb - rng.uniform(0.2, 0.7), zt - 0.1, j=0.02)
        u = b + 0.02


def door_double(c, p, face, fp, u0, u1, z0, zd, zt, leaves=False):
    """Porta dupla de madeira escura com vidro superior, puxadores de latao e bandeira.

    leaves=False: so batentes + bandeira (vao aberto para o jogador entrar no Roblox)."""
    m = (u0 + u1) / 2
    fb(p, "gb_wood_d", face, fp, u0 - 0.05, u0 + 0.3, -0.95, -0.25, z0 - 0.02, zt + 0.05, exact=True)
    fb(p, "gb_wood_d", face, fp, u1 - 0.3, u1 + 0.05, -0.95, -0.25, z0 - 0.02, zt + 0.05, exact=True)
    fb(p, "gb_wood_d", face, fp, u0 + 0.3, u1 - 0.3, -0.94, -0.26, zd, zd + 0.35, exact=True)
    fb(p, "gb_wood_d", face, fp, u0 + 0.3, u1 - 0.3, -0.94, -0.26, zt - 0.3, zt + 0.05, exact=True)
    if leaves:
        for a, b in ((u0 + 0.3, m - 0.03), (m + 0.03, u1 - 0.3)):
            st = 0.35
            fb(p, "gb_wood_d2", face, fp, a, a + st, -0.8, -0.45, z0, zd, j=0.015)
            fb(p, "gb_wood_d2", face, fp, b - st, b, -0.8, -0.45, z0, zd, j=0.015)
            for za, zb_ in ((z0, z0 + 0.6), (z0 + 2.9, z0 + 3.3), (zd - 0.35, zd)):
                fb(p, "gb_wood_d2", face, fp, a + st - 0.02, b - st + 0.02, -0.79, -0.46, za, zb_, j=0.015)
            fb(p, "gb_wood_d2", face, fp, a + st - 0.02, b - st + 0.02, -0.66, -0.56, z0 + 0.55, z0 + 2.95, j=0.015)
            fb(p, "gb_wood_d", face, fp, a + st + 0.1, b - st - 0.1, -0.7, -0.5, z0 + 0.75, z0 + 2.75, j=0.015)  # almofada
            fb(p, "gb_glass", face, fp, a + st, b - st, -0.66, -0.6, z0 + 3.25, zd - 0.3, j=0.01)
            fb(p, "gb_brass", face, fp, a + 0.05, b - 0.05, -0.47, -0.4, z0 + 0.05, z0 + 0.45, j=0.01)  # chapa de chute
        for s in (-1, 1):  # puxadores verticais de latao
            uh = m + s * 0.35
            fb(p, "gb_brass", face, fp, uh - 0.08, uh + 0.08, -0.48, -0.2, z0 + 2.6, z0 + 2.75, j=0.01)
            fb(p, "gb_brass", face, fp, uh - 0.08, uh + 0.08, -0.48, -0.2, z0 + 4.25, z0 + 4.4, j=0.01)
            fb(p, "gb_brass", face, fp, uh - 0.1, uh + 0.1, -0.24, -0.08, z0 + 2.6, z0 + 4.4, j=0.01)
    # bandeira com grade e numero 27 em latao
    fb(p, "gb_glass", face, fp, u0 + 0.25, u1 - 0.25, -0.62, -0.56, zd + 0.3, zt - 0.25, j=0.01)
    for uu in (m - 0.9, m + 0.9):
        fb(p, "gb_olive_d", face, fp, uu - 0.1, uu + 0.1, -0.7, -0.5, zd + 0.33, zt - 0.28, j=0.01)
    text(p, "gb_brass", face, fp, m, zd + 0.75, "27", 0.28, -0.56, -0.48)


# ============================================================================= estrutura
def structure(c):
    est, wall = c.p["Estrutura"], c.ns["wall"]
    W = "gb_cream"
    bx(est, "gb_conc_d", -19.5, 19.5, 0.5, 31.5, 0.05, 1.0, j=0.02)  # laje do terreo
    front = [(-14, -6, 3, 11), (6, 14, 3, 11), (-2, 2, FZ, 11)]
    wall(est, W, 0, -19.5, 19.5, 0.0, 1.0, 0.0, PZ, front)
    wall(est, W, 0, -19.5, 19.5, 31.0, 32.0, 0.0, PZ, [])
    left = [(7, 11, 4, 10)]
    wall(est, W, 1, 0.02, 31.98, -20.0, -19.0, 0.01, PZ - 0.01, left)
    right = [(5, 9, 5.5, 10.5), (26, 29.5, FZ, 8.2), (13.2, 15.8, DZ - 0.1, PZ)]
    wall(est, W, 1, 0.02, 31.98, 19.0, 20.0, 0.01, PZ - 0.01, right)
    # casinha da escada no terraco (paredes acima da mureta)
    CZT = 24.2
    ex(est, W, -19.5, -9.4, 31.02, 31.98, PZ - 0.1, CZT)
    ex(est, W, -19.98, -19.02, 26.2, 31.5, PZ - 0.1, CZT)
    ex(est, W, -10.4, -9.4, 26.22, 31.02, DZ - 0.2, CZT - 0.01)
    wall(est, W, 0, -19.02, -10.4, 26.2, 27.2, DZ - 0.2, CZT - 0.02, [(-19.02, -15.0, DZ, DZ + 7.0)])
    bx(est, "gb_conc_d", -20.3, -9.1, 25.9, 32.3, CZT, CZT + 0.5, j=0.02)
    bx(est, "gb_conc", -20.5, -8.9, 25.7, 32.5, CZT + 0.45, CZT + 0.75, j=0.02)
    # laje de cobertura (forro creme por baixo, base escura sob o deck), furo da escada
    for (a0, a1, b0, b1) in ((-19.5, 19.5, 0.5, 27.5), (-10.4, 19.5, 27.5, 31.5)):
        bx(est, "gb_cream", a0, a1, b0, b1, CZ, CZ + 0.4, j=0.02)
        bx(est, "gb_conc_d", a0, a1, b0, b1, CZ + 0.38, DZ - 0.2, j=0.02)
    # rodape de concreto (1.5, saliente 0.4) e cornija de 3 camadas em todo o perimetro
    for face, fp, ua, ub, gaps in (("-y", 0.0, -20.45, 20.45, [(-2.6, 2.6)]), ("+y", 32.0, -20.45, 20.45, []),
                                    ("-x", -20.0, 0.08, 31.92, []), ("+x", 20.0, 0.08, 31.92, [(25.8, 29.7)])):
        for a, b in _sub([(ua, ub)], gaps):
            fb(est, "gb_conc2", face, fp, a, b, -0.06, 0.4, 0.0, 1.5, exact=True)
            fb(est, "gb_conc", face, fp, a + 0.02, b - 0.02, -0.06, 0.48, 1.45, 1.62, j=0.01)
    cornice(c, est)


def cornice(c, p):
    layers = ((16.45, 16.85, 0.4, "gb_conc"), (16.8, 17.3, 0.6, "gb_conc2"), (17.25, 17.72, 0.8, "gb_conc"))
    for z0, z1, n, key in layers:
        fb(p, key, "-y", 0.0, -20.0 - n, 20.0 + n, -0.09, n, z0, z1, exact=True)
        fb(p, key, "+y", 32.0, -20.0 - n, 20.0 + n, -0.09, n, z0, z1, exact=True)
        fb(p, key, "-x", -20.0, 0.08, 31.92, -0.09, n, z0, z1, exact=True)
        fb(p, key, "+x", 20.0, 0.08, 13.0, -0.09, n, z0, z1, exact=True)  # vao do portao da escada externa
        fb(p, key, "+x", 20.0, 16.0, 31.92, -0.09, n, z0, z1, exact=True)
    # dentilhoes sob a ultima camada (frente)
    u = -19.6
    while u < 19.6:
        fb(p, "gb_conc_d", "-y", 0.0, u, u + 0.35, 0.5, 0.72, 16.9, 17.26, j=0.01)
        u += 0.7
    # capeamento da mureta (frente/lados/fundos), acompanha a casinha
    for (a0, a1, b0, b1) in ((-20.2, 20.2, -0.2, 1.2), (-20.18, 20.18, 30.8, 32.2)):
        if b0 > 30:
            bx(p, "gb_conc", -9.4, a1, b0, b1, PZ - 0.02, PZ + 0.2, j=0.01)
        else:
            bx(p, "gb_conc", a0, a1, b0, b1, PZ - 0.02, PZ + 0.2, j=0.01)
    bx(p, "gb_conc", -20.2, -18.8, 1.2, 26.2, PZ - 0.02, PZ + 0.2, j=0.01)
    bx(p, "gb_conc", 18.8, 20.2, 1.2, 13.2, PZ - 0.02, PZ + 0.2, j=0.01)
    bx(p, "gb_conc", 18.8, 20.2, 15.8, 30.8, PZ - 0.02, PZ + 0.2, j=0.01)


# ============================================================================= fachadas
def facade_front(c):
    p, rng = c.p["Fachada"], c.rng
    fp = 0.0
    pil = (-15.0, -5.0, 5.0, 15.0)
    skips = [(-20.5, -18.0, 0, 30), (18.0, 20.5, 0, 30)]
    skips += [(u - 0.6, u + 0.6, 0, 16.45) for u in pil]
    skips += [(-14.45, -5.55, 2.3, 13.1), (5.55, 14.45, 2.3, 13.1), (-2.5, 2.5, 0, 13.4), (-10.7, 10.7, 13.5, 16.45)]
    brick_face(c, p, "-y", fp, -20.0, 20.0, 1.62, 16.45, skips)
    for u in pil:
        fb(p, "gb_conc", "-y", fp, u - 0.8, u + 0.8, -0.06, 0.62, 0.0, 1.85, j=0.02)  # base
        pilaster(c, p, "-y", fp, u, 1.95, 15.85)
        fb(p, "gb_conc", "-y", fp, u - 0.75, u + 0.75, -0.06, 0.5, 15.85, 16.2, j=0.02)  # capitel
        fb(p, "gb_conc2", "-y", fp, u - 0.68, u + 0.68, -0.06, 0.45, 16.15, 16.47, j=0.02)
    for cx in (-20.0, 20.0):
        quoin(c, p, cx, 0.0, 1 if cx > 0 else -1, -1, 1.62, 16.45)
    for u0, u1 in ((-14, -6), (6, 14)):
        window(c, p, "-y", fp, u0, u1, 3.0, 11.0)
        awning(c, p, u0 - 0.35, u1 + 0.35, 13.45)
    door_double(c, p, "-y", fp, -2.0, 2.0, FZ, 8.2, 11.0)
    fb(p, "gb_cream2", "-y", fp, -2.5, -2.0, -0.06, 0.32, 0.0, 11.1, j=0.02)  # ombreiras de pedra
    fb(p, "gb_cream2", "-y", fp, 2.0, 2.5, -0.06, 0.32, 0.0, 11.1, j=0.02)
    soldier_lintel(c, p, "-y", fp, -2.5, 2.5, 11.15)
    # degraus de concreto + capacho
    bx(p, "gb_conc", -3.0, 3.0, -1.7, 0.02, 0.2, 0.7, j=0.02)
    bx(p, "gb_conc2", -2.6, 2.6, -0.9, 0.95, 0.65, FZ + 0.02, j=0.02)
    bx(p, "gb_marble", -2.0, 2.0, 0.3, 0.98, FZ - 0.1, FZ + 0.03, j=0.01)
    bx(p, "gb_black", -1.6, 1.6, -3.5, -1.9, 0.28, 0.36, j=0.01)
    for k in range(5):
        bx(p, "gb_jute_d", -1.45, 1.45, -3.35 + k * 0.3, -3.22 + k * 0.3, 0.33, 0.4, j=0.01)
    sign(c, p)
    cup(c, p, 0.0, 0.45, PZ + 0.2)
    # placa de horario e numero na baia lateral
    fb(p, "gb_wood_d", "-y", fp, -18.6, -16.0, -0.06, 0.3, 7.5, 9.3, j=0.02)
    fb(p, "gb_brass", "-y", fp, -18.7, -15.9, -0.06, 0.25, 7.4, 9.4, j=0.02)
    text(p, "gb_cream", "-y", -0.3, -17.3, 8.65, "7-19H", 0.09, -0.02, 0.04)
    text(p, "gb_brass", "-y", -0.3, -17.3, 7.8, "SEG-SAB", 0.07, -0.02, 0.04)
    # arandela pequena na baia direita (luz de servico)
    fb(p, "gb_black", "-y", fp, 16.6, 17.4, -0.06, 0.2, 9.0, 9.8, j=0.02)
    fb(p, "gb_brass", "-y", fp, 16.85, 17.15, 0.15, 0.9, 9.3, 9.5, j=0.02)
    fb(p, "gb_lamp", "-y", fp, 16.75, 17.25, 0.6, 1.1, 8.7, 9.36, j=0.02)
    c.light("Front_Sconce", "PointLight", (17.0, -0.9, 8.9), brightness=0.8, rng=10)
    # tijolos mais escuros perto do chao ja sorteados em brick_face; manchas de musgo no rodape
    for u in (-18.4, -11.3, 8.7, 17.6):
        fb(p, "gb_leaf3", "-y", fp, u, u + rng.uniform(0.5, 1.1), 0.38, 0.47, 0.0, rng.uniform(0.3, 0.7), j=0.01)


def awning(c, p, u0, u1, zt):
    """Toldo listrado oliva/creme em degraus (placas de 0.2) com franja recortada e mao-francesa."""
    steps = 9
    i, u = 0, u0
    while u < u1 - 0.05:
        b = min(u + 1.0, u1)
        key = "gb_olive" if i % 2 == 0 else "gb_cream"
        for k in range(steps):
            fb(p, key, "-y", 0.0, u, b, k * 0.5 - 0.06, k * 0.5 + 0.6, zt - k * 0.22 - 0.24, zt - k * 0.22, j=0.015)
        ze = zt - (steps - 1) * 0.22 - 0.24
        nf = (steps - 1) * 0.5 + 0.6
        half = (b - u) / 2
        for s in range(2):  # franja: blocos alternados pendurados
            ua, ub = u + s * half, u + (s + 1) * half
            drop = 0.7 if s == 0 else 0.4
            fb(p, key if s == 0 else ("gb_cream" if key == "gb_olive" else "gb_olive"), "-y", 0.0, ua + 0.02, ub - 0.02,
               nf - 0.2, nf - 0.02, ze - drop, ze + 0.1, j=0.015)
        u = b
        i += 1
    fb(p, "gb_olive_d", "-y", 0.0, u0 - 0.05, u1 + 0.05, -0.06, 0.25, zt - 0.05, zt + 0.35, j=0.015)  # trilho
    ze = zt - (steps - 1) * 0.22 - 0.24
    for uu in (u0 + 0.3, u1 - 0.3):
        fb(p, "gb_black", "-y", 0.0, uu - 0.1, uu + 0.1, -0.06, 4.3, ze - 0.3, ze - 0.12, j=0.015)
        fb(p, "gb_black", "-y", 0.0, uu - 0.1, uu + 0.1, -0.06, 0.25, ze - 1.6, ze - 0.12, j=0.015)
        for k in range(4):  # escora escalonada (45 graus em degraus)
            fb(p, "gb_black", "-y", 0.0, uu - 0.08, uu + 0.08, 0.2 + k * 0.35, 0.6 + k * 0.35,
               ze - 1.45 + k * 0.35, ze - 1.02 + k * 0.35, j=0.015)


def sign(c, p):
    """Letreiro de madeira escura com moldura de latao, 'CAFÉ' em pixel + arandelas gooseneck."""
    z0, z1, u0, u1 = 13.6, 16.3, -10.6, 10.6
    fb(p, "gb_brass", "-y", 0.0, u0, u1, -0.06, 0.62, z0, z1, j=0.015)
    fb(p, "gb_wood_d", "-y", 0.0, u0 + 0.2, u1 - 0.2, 0.3, 0.75, z0 + 0.2, z1 - 0.2, j=0.015)
    for uu in (u0 + 0.45, u1 - 0.45):  # rebites
        for zz in (z0 + 0.45, z1 - 0.45):
            fb(p, "gb_brass", "-y", 0.0, uu - 0.1, uu + 0.1, 0.7, 0.85, zz - 0.1, zz + 0.1, j=0.01)
    px, pz = 0.6, 0.255
    fp = -0.75
    label = "- CAFÉ -"
    total = text_width(label, px)
    start = -total / 2
    pos = 0.0
    for ch in label:
        w = (len(glyph(ch)[0]) + 1) * px
        key = "gb_brass" if ch == "-" else "gb_cream"
        text(p, key, "-y", fp, start + pos, z0 + 0.38, ch, px, -0.06, 0.12, pz=pz, align="l")
        pos += w
    for s in (-1, 1):  # arandelas pescoco-de-ganso
        ux = s * 11.4
        fb(p, "gb_brass", "-y", 0.0, ux - 0.3, ux + 0.3, -0.06, 0.15, 15.3, 16.2, j=0.01)
        fb(p, "gb_black", "-y", 0.0, ux - 0.08, ux + 0.08, 0.1, 1.9, 16.15, 16.35, j=0.01)
        fb(p, "gb_black", "-y", 0.0, min(ux, s * 10.1), max(ux, s * 10.1), 1.72, 1.9, 16.15, 16.35, j=0.01)
        hx = s * 10.1
        fb(p, "gb_brass", "-y", 0.0, hx - 0.45, hx + 0.45, 1.35, 2.25, 15.75, 16.18, j=0.01)
        fb(p, "gb_brass", "-y", 0.0, hx - 0.3, hx + 0.3, 1.5, 2.1, 15.55, 15.8, j=0.01)
        fb(p, "gb_lamp", "-y", 0.0, hx - 0.2, hx + 0.2, 1.6, 2.0, 15.4, 15.58, j=0.01)
        c.light(f"Gooseneck_{'L' if s < 0 else 'R'}", "SpotLight", (hx, -1.8, 15.45), brightness=3.0, rng=10,
                shadows=True, angle=75, target=[s * 5.0, -0.7, 14.6])


def cup(c, p, cx, cy, z):
    """Xicara voxel 3D sobre a mureta com vapor em blocos semitransparentes."""
    bx(p, "gb_brass", cx - 2.0, cx + 2.0, cy - 0.85, cy + 1.25, z, z + 0.25, j=0.01)
    bx(p, "gb_cream", cx - 1.9, cx + 1.9, cy - 0.75, cy + 1.15, z + 0.2, z + 0.42, j=0.01)  # pires
    bx(p, "gb_cream2", cx - 1.1, cx + 1.1, cy - 0.45, cy + 0.85, z + 0.38, z + 0.7, j=0.01)
    bx(p, "gb_cream", cx - 1.45, cx + 1.45, cy - 0.75, cy + 1.15, z + 0.65, z + 2.65, j=0.01)
    bx(p, "gb_cream", cx - 1.25, cx + 1.25, cy - 0.95, cy + 1.35, z + 0.85, z + 2.55, j=0.01)
    bx(p, "gb_olive", cx - 1.5, cx + 1.5, cy - 0.8, cy + 1.2, z + 1.5, z + 1.85, j=0.01)
    bx(p, "gb_cream2", cx - 1.55, cx + 1.55, cy - 0.8, cy + 1.2, z + 2.6, z + 2.9, j=0.01)
    bx(p, "gb_bean", cx - 1.25, cx + 1.25, cy - 0.55, cy + 0.95, z + 2.7, z + 2.93, j=0.01)
    bx(p, "gb_cream", cx + 1.4, cx + 2.2, cy - 0.05, cy + 0.45, z + 2.1, z + 2.4, j=0.01)  # asa
    bx(p, "gb_cream", cx + 1.9, cx + 2.2, cy - 0.05, cy + 0.45, z + 1.1, z + 2.4, j=0.01)
    bx(p, "gb_cream", cx + 1.4, cx + 2.2, cy - 0.05, cy + 0.45, z + 1.1, z + 1.4, j=0.01)
    text(p, "gb_brass", "-y", cy - 0.95, cx, z + 0.95, "CAFÉ", 0.12, -0.05, 0.07)  # na face mais saliente da xicara
    for k, (dx, ph) in enumerate(((-0.6, 0.0), (0.2, 1.0), (0.9, 0.4))):  # vapor ondulado
        zz = z + 2.9
        for s in range(5):
            off = 0.3 * math.sin(ph + s * 1.3)
            sz = 0.55 - s * 0.07
            bx(p, "gb_steam", cx + dx + off - sz / 2, cx + dx + off + sz / 2, cy + 0.2 - sz / 2, cy + 0.2 + sz / 2,
               zz, zz + 0.7, j=0.01)
            zz += 0.62


def facade_sides(c):
    p, rng = c.p["FachadaLateral"], c.rng
    # ---- lateral direita (+x): servico, escada de incendio, ar-condicionado
    skips = [(-1, 1.9, 0, 30), (30.1, 33, 0, 30), (4.45, 9.55, 4.9, 12.6), (6.45, 7.55, 12.5, 12.9), (25.6, 29.9, 0, 10.2), (12.8, 16.2, 16.2, 18)]
    brick_face(c, p, "+x", 20.0, 0.0, 32.0, 1.62, 16.45, skips)
    window(c, p, "+x", 20.0, 5.0, 9.0, 5.5, 10.5, cols=2, rows=3)
    door_service(c, p, "+x", 20.0, 26.0, 29.5)
    # ---- lateral esquerda (-x): janela do canto de leitura, trepadeira
    skips = [(-1, 1.9, 0, 30), (30.1, 33, 0, 30), (6.45, 11.55, 3.4, 12.2)]
    brick_face(c, p, "-x", -20.0, 0.0, 32.0, 1.62, 16.45, skips)
    brick_face(c, p, "-x", -20.0, 26.07, 32.13, 17.74, 24.12, [], phase=1.0)
    window(c, p, "-x", -20.0, 7.0, 11.0, 4.0, 10.0, cols=2, rows=3)
    # ---- fundos (+y)
    skips = [(-21, -18, 0, 30), (18, 21, 0, 30), (-3.0, 3.0, 9.5, 12.5)]
    brick_face(c, p, "+y", 32.0, -20.0, 20.0, 1.62, 16.45, skips)
    brick_face(c, p, "+y", 32.0, -19.92, -9.27, 17.74, 24.12, [], phase=1.0)
    for uu in (-2.4, -1.2, 0.0, 1.2, 2.4):  # grelha de ventilacao
        fb(p, "gb_black", "+y", 32.0, uu - 0.4, uu + 0.4, -0.06, 0.25, 9.7, 12.3, j=0.01)
    fb(p, "gb_conc", "+y", 32.0, -3.2, 3.2, -0.06, 0.35, 9.4, 9.75, j=0.01)
    # casinha: faces voltadas ao terraco
    brick_face(c, p, "-y", 26.2, -19.0, -9.27, DZ, 24.12, [(-19.5, -14.6, 0, DZ + 7.3)], ground=0)
    brick_face(c, p, "+x", -9.4, 26.28, 30.75, DZ, 18.1, [], ground=0)
    brick_face(c, p, "+x", -9.4, 26.28, 31.92, 18.2, 24.12, [], ground=0)
    for cx, cy, sx, sy in ((-20.0, 32.0, -1, 1), (20.0, 32.0, 1, 1)):
        quoin(c, p, cx, cy, sx, sy, 1.62, 16.45)
    # calha + tubos de descida nos cantos dos fundos
    for sx in (-1, 1):
        x = sx * 19.3
        bx(p, "gb_olive_d", x - 0.35, x + 0.35, 32.15, 32.75, 0.25, 16.3, j=0.01)
        bx(p, "gb_olive_d", x - 0.45, x + 0.45, 32.1, 33.3, 0.15, 0.55, j=0.01)
        bx(p, "gb_olive_d", x - 0.45, x + 0.45, 32.1, 32.85, 16.0, 16.45, j=0.01)
        for zz in (3.0, 7.5, 12.0):
            bx(p, "gb_black", x - 0.45, x + 0.45, 31.95, 32.85, zz, zz + 0.18, j=0.01)
    bx(p, "gb_olive_d", -19.6, 19.6, 32.1, 32.8, 16.0, 16.47, j=0.01)  # calha
    # trepadeira subindo pela lateral esquerda (3 tons de folha)
    bx(p, "gb_wood_d2", -21.4, -20.2, 20.0, 28.0, 0.15, 1.2, j=0.02)
    bx(p, "gb_soil", -21.25, -20.3, 20.2, 27.8, 1.0, 1.3, j=0.02)
    for strand in range(6):
        y = 20.6 + strand * 1.25
        z = 1.2
        while z < 13.5 + rng.uniform(-3, 1.5):
            dy = rng.choice((-0.5, 0.0, 0.5))
            y = min(29.5, max(19.0, y + dy))
            h = rng.uniform(0.5, 0.9)
            key = LEAVES[rng.randrange(3)]
            bx(p, key, -20.75 + rng.uniform(0, 0.15), -20.1, y - rng.uniform(0.3, 0.5), y + rng.uniform(0.3, 0.5),
               z, z + h, j=0.02)
            if rng.random() < 0.18:
                bx(p, "gb_fl_wht", -20.85, -20.6, y - 0.15, y + 0.15, z + 0.2, z + 0.45, j=0.01)
            z += h * 0.8
    # quadro de luz/gas nos fundos
    bx(p, "gb_conc_d", 8.0, 10.2, 31.9, 32.6, 4.0, 6.6, j=0.02)
    bx(p, "gb_black", 8.1, 10.1, 32.55, 32.65, 5.5, 5.7, j=0.01)
    bx(p, "gb_steel", 8.4, 9.8, 32.55, 32.7, 4.5, 5.2, j=0.01)


def door_service(c, p, face, fp, u0, u1):
    m = (u0 + u1) / 2
    fb(p, "gb_olive_d", face, fp, u0 - 0.05, u0 + 0.25, -0.9, -0.3, FZ - 0.02, 8.25, exact=True)
    fb(p, "gb_olive_d", face, fp, u1 - 0.25, u1 + 0.05, -0.9, -0.3, FZ - 0.02, 8.25, exact=True)
    fb(p, "gb_olive_d", face, fp, u0 + 0.25, u1 - 0.25, -0.89, -0.31, 7.95, 8.25, exact=True)
    fb(p, "gb_olive", face, fp, u0 + 0.25, u1 - 0.25, -0.75, -0.5, FZ, 7.95, j=0.015)
    for zz in (2.0, 4.6):
        fb(p, "gb_olive_d", face, fp, u0 + 0.6, u1 - 0.6, -0.52, -0.42, zz, zz + 1.9, j=0.015)
    fb(p, "gb_glass", face, fp, u0 + 0.8, u1 - 0.8, -0.55, -0.45, 6.8, 7.6, j=0.01)
    fb(p, "gb_brass", face, fp, u1 - 0.75, u1 - 0.45, -0.52, -0.25, 4.3, 4.6, j=0.01)
    fb(p, "gb_conc", face, fp, u0 - 0.6, u1 + 0.6, -0.06, 1.2, 0.1, FZ + 0.02, j=0.02)  # degrau
    fb(p, "gb_wood_d", face, fp, m - 1.2, m + 1.2, -0.06, 0.25, 8.6, 9.6, j=0.015)  # plaquinha
    text(p, "gb_cream", face, fp + (0.25 if face == "+x" else -0.25), m, 8.8, "ENTREGAS", 0.075, -0.02, 0.04)
    fb(p, "gb_black", face, fp, m - 0.25, m + 0.25, -0.06, 0.3, 9.8, 10.4, j=0.01)  # luminaria de servico
    fb(p, "gb_lamp", face, fp, m - 0.3, m + 0.3, 0.2, 0.7, 9.6, 10.0, j=0.01)
    c.light("Service_Lamp", "PointLight", (fp + 0.8, m, 9.5), brightness=0.9, rng=11)
    rng = c.rng
    # sacas de juta e caixas de graos empilhadas ao lado da porta
    for k, (y, z, w) in enumerate(((30.4, 0.3, 1.6), (31.9, 0.3, 1.5), (31.1, 1.45, 1.4))):
        bx(p, "gb_jute", 20.7, 22.5, y - w / 2, y + w / 2, z, z + 1.2, j=0.02)
        bx(p, "gb_jute_d", 20.85, 22.35, y - w / 2 + 0.15, y + w / 2 - 0.15, z + 1.1, z + 1.35, j=0.02)
        bx(p, "gb_jute_d", 22.45, 22.6, y - 0.4, y + 0.4, z + 0.3, z + 0.8, j=0.01)  # carimbo
    for k, (x, y, z) in enumerate(((23.2, 30.8, 0.3), (23.2, 30.8, 1.75), (24.9, 31.3, 0.3))):
        bx(p, "gb_wood_l2", x - 0.8, x + 0.8, y - 0.8, y + 0.8, z, z + 1.45, j=0.02)
        for zz in (z + 0.15, z + 0.75):
            bx(p, "gb_wood_l", x - 0.85, x + 0.85, y - 0.85, y + 0.85, zz, zz + 0.4, j=0.02)
        if k == 1:
            bx(p, "gb_bean", x - 0.6, x + 0.6, y - 0.6, y + 0.6, z + 1.3, z + 1.55, j=0.02)
    _ = rng


# ============================================================================= calcada
def sidewalk(c):
    p, rng = c.p["Calcada"], c.rng
    x0, x1, y0, y1 = PAD
    yc = -12.6  # meio-fio
    bx(p, "gb_conc_d", x0, x1, yc + 0.6, y1, -0.6, 0.15, j=0.02)  # base (juntas escuras)
    bx(p, "gb_stone2", x0, x1, y0, yc, -0.6, -0.05, j=0.02)  # base do calcadao
    holes = [(-20.45, 20.45, -0.45, 32.45), (-15.2, -10.8, -11.6, -7.2), (17.4, 19.6, -12.0, -11.2)]
    y = yc + 0.6
    j = 0
    while y < y1 - 0.05:
        x = x0
        while x < x1 - 0.05:
            xa, xb, ya, yb = x + 0.05, min(x + 4.0, x1) - 0.05, y + 0.05, min(y + 4.0, y1) - 0.05
            pieces = [q for q in interior.rect_minus(xa, xb, ya, yb, holes, g=0.05)
                      if q[1] - q[0] > 0.25 and q[3] - q[2] > 0.25]
            key = "gb_conc" if rng.random() < 0.6 else "gb_conc2"
            for a0, a1, b0, b1 in pieces:
                ex(p, key, a0, a1, b0, b1, 0.08, 0.3)
            x += 4.0
            j += 1
        y += 4.0
    # meio-fio de granito + sarjeta + bueiro
    bx(p, "gb_cream2", x0, x1, yc, yc + 0.62, -0.5, 0.35, j=0.02)
    bx(p, "gb_stone1", x0, x1, yc - 1.0, yc + 0.02, -0.3, -0.02, j=0.02)
    bx(p, "gb_conc_d", 17.3, 19.7, -12.1, -11.1, -0.2, 0.25, j=0.01)
    for k in range(5):
        bx(p, "gb_black", 17.45 + k * 0.45, 17.7 + k * 0.45, -12.05, -11.15, 0.2, 0.32, j=0.01)
    bx(p, "gb_black", 17.4, 19.6, -12.6, -12.4, -0.2, 0.32, j=0.01)
    # calcadao de paralelepipedos (2x2) ate a escadaria
    y = y0 + 0.05
    r = 0
    while y < yc - 1.05:
        x = x0 + (1.0 if r % 2 else 0.0)
        while x < x1:
            a, b = max(x, x0) + 0.06, min(x + 2.0, x1) - 0.06
            if b - a > 0.4:
                ex(p, "gb_stone1" if rng.random() < 0.55 else "gb_conc2", a, b, y + 0.06, min(y + 2.0, yc - 1.0) - 0.06,
                   -0.12, rng.choice((0.0, 0.02, 0.04)))
            x += 2.0
        y += 2.0
        r += 1
    street_props(c, p)


def tree(c, p, x, y, z, h=9.0, r=3.6):
    """Arvore de rua voxel: tronco escalonado + copa em camadas de 3 verdes."""
    rng = c.rng
    bx(p, "gb_wood_d", x - 0.45, x + 0.45, y - 0.45, y + 0.45, z, z + h * 0.75, j=0.02)
    bx(p, "gb_wood_d2", x - 0.7, x + 0.7, y - 0.7, y + 0.7, z, z + 0.6, j=0.02)
    bx(p, "gb_wood_d", x - 0.2, x + 1.4, y - 0.2, y + 0.2, z + h * 0.5, z + h * 0.5 + 0.35, j=0.02)
    bx(p, "gb_wood_d", x - 1.2, x + 0.2, y - 0.2, y + 0.2, z + h * 0.6, z + h * 0.6 + 0.35, j=0.02)
    zc = z + h * 0.55
    for layer, (rr, hh) in enumerate(((r, 1.4), (r * 1.08, 1.4), (r * 0.9, 1.3), (r * 0.6, 1.1), (r * 0.32, 0.8))):
        for _k in range(3):
            ox, oy = rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6)
            w = rr * rng.uniform(0.7, 1.0)
            bx(p, LEAVES[(layer + _k) % 3], x + ox - w, x + ox + w, y + oy - w * 0.8, y + oy + w * 0.8, zc,
               zc + hh * rng.uniform(0.8, 1.1), j=0.03)
        zc += hh * 0.85


def bench(c, p, x, y, face):
    """Banco de madeira com pes de ferro (encosto do lado `face`)."""
    for a in (-1.9, 1.9):
        lb(p, "gb_black", x, y, face, a - 0.15, a + 0.15, -0.6, 0.6, 0.25, 1.9)
        lb(p, "gb_black", x, y, face, a - 0.15, a + 0.15, 0.45, 0.65, 1.8, 3.9)
    for k in range(4):
        lb(p, "gb_wood_l2" if k % 2 else "gb_wood_l", x, y, face, -2.4, 2.4, -0.75 + k * 0.32, -0.47 + k * 0.32, 1.8, 2.05)
    for k in range(3):
        lb(p, "gb_wood_l", x, y, face, -2.4, 2.4, 0.5, 0.72, 2.4 + k * 0.5, 2.7 + k * 0.5)


def street_props(c, p):
    rng = c.rng
    # canteiro com grade de ferro + arvore
    bx(p, "gb_soil", -15.1, -10.9, -11.5, -7.3, -0.3, 0.18, j=0.02)
    bx(p, "gb_conc2", -15.3, -10.7, -11.7, -7.1, -0.3, 0.12, j=0.02)
    for k in range(9):
        bx(p, "gb_leaf2" if k % 2 else "gb_leaf1", -14.9 + rng.uniform(0, 3.2), -14.5 + rng.uniform(0, 3.4),
           -11.2 + rng.uniform(0, 3.2), -10.9 + rng.uniform(0, 3.4), 0.15, 0.45, j=0.02)
    for xx in (-15.25, -10.75):
        for yy in (-11.65, -7.15):
            bx(p, "gb_black", xx - 0.12, xx + 0.12, yy - 0.12, yy + 0.12, 0.2, 1.6, j=0.01)
            bx(p, "gb_brass", xx - 0.15, xx + 0.15, yy - 0.15, yy + 0.15, 1.55, 1.75, j=0.01)
    for zz in (0.7, 1.35):
        bx(p, "gb_black", -15.3, -10.7, -11.72, -11.58, zz, zz + 0.1, j=0.01)
        bx(p, "gb_black", -15.3, -10.7, -7.22, -7.08, zz, zz + 0.1, j=0.01)
        bx(p, "gb_black", -15.32, -15.18, -11.7, -7.1, zz, zz + 0.1, j=0.01)
        bx(p, "gb_black", -10.82, -10.68, -11.7, -7.1, zz, zz + 0.1, j=0.01)
    xx = -15.0
    while xx < -10.9:
        bx(p, "gb_black", xx - 0.05, xx + 0.05, -11.7, -11.6, 0.7, 1.45, j=0.01)
        bx(p, "gb_black", xx - 0.05, xx + 0.05, -7.2, -7.1, 0.7, 1.45, j=0.01)
        xx += 0.6
    tree(c, p, -13.0, -9.4, 0.1)
    # bicicleta encostada na grade do canteiro
    bike(c, p, -13.0, -6.5)
    # banco, poste retro, lixeira, cavalete
    bench(c, p, -5.0, -10.2, "-y")
    lamp_post(c, p, 11.0, -11.2)
    bx(p, "gb_olive_d", 14.4, 15.6, -11.6, -10.4, 0.25, 2.7, j=0.02)
    bx(p, "gb_black", 14.3, 15.7, -11.7, -10.3, 2.6, 2.85, j=0.02)
    bx(p, "gb_black", 14.6, 15.4, -11.4, -10.6, 2.8, 3.0, j=0.02)
    bx(p, "gb_brass", 14.35, 15.65, -11.65, -10.35, 1.6, 1.75, j=0.01)
    aframe(c, p, 4.6, -3.2)
    # vasos com oliveirinhas ladeando a porta
    for x in (-3.9, 3.9):
        bx(p, "gb_brick3", x - 0.7, x + 0.7, -1.4, -0.1, 0.28, 1.6, j=0.02)
        bx(p, "gb_brick1", x - 0.8, x + 0.8, -1.5, 0.0, 1.45, 1.75, j=0.02)
        bx(p, "gb_wood_d", x - 0.12, x + 0.12, -0.87, -0.63, 1.6, 3.6, j=0.01)
        for k, (w, z0) in enumerate(((0.9, 3.2), (1.1, 3.8), (0.75, 4.6), (0.4, 5.2))):
            bx(p, LEAVES[(k + (x > 0)) % 3], x - w, x + w, -0.75 - w * 0.8, -0.75 + w * 0.8, z0, z0 + 0.75, j=0.02)
    # lateral direita: bicicletario / lateral esquerda: banquinho
    bench(c, p, -26.0, 14.0, "-x")


def bike(c, p, x, y):
    """Bicicleta voxel (rodas escalonadas, quadro oliva, cesta de vime)."""
    for wx in (x - 1.55, x + 1.55):
        for (a, b, z0, z1) in ((-0.95, 0.95, 0.3, 0.5), (-0.95, 0.95, 2.1, 2.3), (-1.15, -0.95, 0.5, 2.1),
                               (0.95, 1.15, 0.5, 2.1), (-0.95, -0.7, 0.5, 0.75), (0.7, 0.95, 0.5, 0.75),
                               (-0.95, -0.7, 1.85, 2.1), (0.7, 0.95, 1.85, 2.1)):
            bx(p, "gb_black", wx + a, wx + b, y - 0.1, y + 0.1, z0, z1, j=0.01)
        bx(p, "gb_steel", wx - 0.15, wx + 0.15, y - 0.15, y + 0.15, 1.15, 1.45, j=0.01)
    bx(p, "gb_olive", x - 1.55, x + 0.4, y - 0.08, y + 0.08, 1.25, 1.45, j=0.01)
    bx(p, "gb_olive", x - 0.3, x + 1.55, y - 0.08, y + 0.08, 2.05, 2.25, j=0.01)
    bx(p, "gb_olive", x - 0.25, x - 0.05, y - 0.08, y + 0.08, 1.3, 2.6, j=0.01)
    bx(p, "gb_olive", x + 1.3, x + 1.5, y - 0.08, y + 0.08, 1.3, 2.9, j=0.01)
    bx(p, "gb_leather", x - 0.55, x + 0.25, y - 0.2, y + 0.2, 2.6, 2.8, j=0.01)
    bx(p, "gb_black", x + 1.2, x + 1.6, y - 0.7, y + 0.7, 2.85, 3.0, j=0.01)
    bx(p, "gb_jute", x + 1.6, x + 2.5, y - 0.45, y + 0.45, 2.2, 2.8, j=0.01)
    bx(p, "gb_fl_red", x + 1.8, x + 2.2, y - 0.2, y + 0.2, 2.75, 3.05, j=0.01)
    bx(p, "gb_leaf2", x + 2.0, x + 2.35, y - 0.3, y + 0.0, 2.75, 3.1, j=0.01)
    bx(p, "gb_steel", x - 0.3, x + 0.3, y - 0.25, y + 0.25, 0.95, 1.32, j=0.01)  # pedivela
    for s in (-1, 1):  # pedais
        bx(p, "gb_black", x + s * 0.35 - 0.2, x + s * 0.35 + 0.2, y + s * 0.15, y + s * 0.45, 0.98 + s * 0.12, 1.12 + s * 0.12, j=0.01)


def lamp_post(c, p, x, y):
    """Poste de luz retro com lanterna de latao."""
    bx(p, "gb_black", x - 0.7, x + 0.7, y - 0.7, y + 0.7, 0.25, 0.9, j=0.02)
    bx(p, "gb_black", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.85, 1.9, j=0.02)
    bx(p, "gb_black", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 1.8, 10.6, j=0.02)
    for zz in (3.2, 7.4):
        bx(p, "gb_black", x - 0.32, x + 0.32, y - 0.32, y + 0.32, zz, zz + 0.3, j=0.02)
    bx(p, "gb_black", x - 0.5, x + 0.5, y - 0.5, y + 0.5, 10.5, 10.8, j=0.02)
    bx(p, "gb_lamp", x - 0.42, x + 0.42, y - 0.42, y + 0.42, 10.75, 12.0, j=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx(p, "gb_brass", x + sx * 0.5 - 0.06, x + sx * 0.5 + 0.06, y + sy * 0.5 - 0.06, y + sy * 0.5 + 0.06,
               10.75, 12.0, j=0.01)
    bx(p, "gb_black", x - 0.65, x + 0.65, y - 0.65, y + 0.65, 11.95, 12.3, j=0.02)
    bx(p, "gb_black", x - 0.35, x + 0.35, y - 0.35, y + 0.35, 12.25, 12.6, j=0.02)
    bx(p, "gb_brass", x - 0.1, x + 0.1, y - 0.1, y + 0.1, 12.55, 13.0, j=0.01)
    c.light("Street_Lamp", "PointLight", (x, y, 11.4), color="#FFC98A", brightness=2.0, rng=24, shadows=True)


def aframe(c, p, x, y):
    """Cavalete-lousa A: 'ESPRESSO R$ 6' + desenho de grao de cafe."""
    for s, yy in ((-1, y - 0.45), (1, y + 0.45)):
        bx(p, "gb_wood_d", x - 1.3, x + 1.3, yy - 0.12, yy + 0.12, 0.6, 4.2, j=0.015)
        bx(p, "gb_chalk", x - 1.1, x + 1.1, yy - 0.18 if s < 0 else yy + 0.06, yy - 0.06 if s < 0 else yy + 0.18,
           0.85, 3.95, j=0.015)
        for xx in (x - 1.2, x + 1.2):
            bx(p, "gb_wood_d", xx - 0.12, xx + 0.12, yy + s * 0.05 - 0.12, yy + s * 0.25 + 0.12, 0.28, 0.65, j=0.01)
    bx(p, "gb_wood_d2", x - 1.35, x + 1.35, y - 0.58, y + 0.58, 4.15, 4.4, j=0.015)
    bx(p, "gb_brass", x - 0.2, x + 0.2, y - 0.62, y + 0.62, 4.0, 4.3, j=0.01)
    fpl = y - 0.63
    text(p, "gb_chalkw", "-y", fpl, x, 3.35, "ESPRESSO", 0.075, -0.05, 0.03)
    text(p, "gb_fl_yel", "-y", fpl, x + 0.5, 1.3, "R$6", 0.11, -0.05, 0.03)
    # grao de cafe (oval escalonado com sulco)
    gx, gz = x - 0.78, 1.55
    for (a, b, z0, z1) in ((-0.18, 0.18, -0.45, 0.45), (-0.28, 0.28, -0.32, 0.32), (-0.34, 0.34, -0.16, 0.16)):
        bx(p, "gb_cake_c", gx + a, gx + b, fpl - 0.03, fpl + 0.05, gz + z0, gz + z1, j=0.01)
    bx(p, "gb_chalkw", gx - 0.04, gx + 0.04, fpl - 0.06, fpl + 0.02, gz - 0.32, gz + 0.32, j=0.01)
    text(p, "gb_chalkw", "-y", fpl, x, 2.65, "GRAO", 0.06, -0.05, 0.03)


# ============================================================================= montagem
def _glass_alpha():
    for key, a in ALPHA.items():
        m = bpy.data.materials.get("M_LM_" + key)
        if m is None or not m.use_nodes:
            continue
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None and "Alpha" in bsdf.inputs:
            bsdf.inputs["Alpha"].default_value = a
        for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(m, attr, val)
            except (AttributeError, TypeError):
                pass
        m.diffuse_color = (m.diffuse_color[0], m.diffuse_color[1], m.diffuse_color[2], a)


def write_json(c, S):
    lights = []
    for d in c.lights:
        e = dict(d)
        for k in ("pos", "target"):
            if k in e:
                e[k] = [round(v * S, 3) for v in e[k]]
        e["range"] = round(min(60.0, e["range"] * S / 1.1), 2)  # alcance acompanha o predio (teto Roblox 60)
        lights.append(e)
    out = {
        "landmark": "Cafe",
        "axes": "Blender (Z up), studs, relativo a origem do predio (LM_Cafe_MapAnchor)",
        "color_default": "#FFB46B",
        "lighting_suggestion": {
            "ClockTime": 17.5, "Brightness": 2.2, "ColorShift_Top": [255, 196, 140],
            "ColorShift_Bottom": [120, 80, 60], "OutdoorAmbient": [128, 112, 100],
            "Atmosphere": {"Density": 0.28, "Haze": 1.4, "Color": [255, 214, 170], "Decay": [120, 90, 80]},
            "note": "Lighting e global no lobby; aplicar so se o mapa inteiro aceitar a golden hour.",
        },
        "lights": lights,
    }
    path = os.path.join(_HERE, "..", "..", "..", "fbx", "map", "cafe_lights.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return len(lights)


def stair_collision(ns, col, origin):
    """Rampa invisivel sobre a escada interna: com S=1.925 cada degrau tem ~1.9 stud e o R6 nao sobe
    andando. A rampa passa pelos bocéis dos degraus (x -1..-19, y 27.5..31) e termina no patamar (DZ)."""
    import bmesh
    fz, dz = FZ, DZ
    y0, y1 = 27.5, 31.0
    pts = [(0.2, fz + 0.02), (-17.8, dz + 0.02), (-19.0, dz + 0.02), (-19.0, fz + 0.02)]
    bm = bmesh.new()
    vs = [[bm.verts.new((x * CAFE_S, y * CAFE_S, z * CAFE_S)) for x, z in pts] for y in (y0, y1)]
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[1])
    for k in range(4):
        a, b = k, (k + 1) % 4
        bm.faces.new((vs[0][a], vs[0][b], vs[1][b], vs[1][a]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = ns["kit"].finalize_bmesh_object(col, "SM_LM_Cafe_Escada_Collision", bm, [ns["mat"]("gb_black")],
                                         location=origin)
    ob.display_type = "WIRE"
    ob.hide_render = True
    ob["roblox_collision_proxy"] = True
    return ob


def build(ns, col, origin):
    ns["PAL"].update(PAL_GB)
    ns["NO_STUDS"].update(NO_STUDS_GB)
    _REG.clear()
    _JR.seed(2701)
    c = Ctx(ns)
    P = ns["Part"]
    names = ("Estrutura", "Estrutura_Piso", "Fachada", "FachadaLateral", "Balcao", "Assentos", "Decoracao",
             "Iluminacao", "Terraco", "Terraco_Gradil", "Calcada")
    c.p = {n: P("SM_LM_Cafe_" + n) for n in names}
    structure(c)
    facade_front(c)
    facade_sides(c)
    sidewalk(c)
    interior.build(c)
    terrace.build(c)
    s_old = ns["S"]
    ns["S"] = CAFE_S  # Part.finish le o S global do remodel_landmarks
    try:
        objs = [c.p[n].finish(col, origin) for n in names]
    finally:
        ns["S"] = s_old
    objs.append(stair_collision(ns, col, origin))
    _glass_alpha()
    n = write_json(c, CAFE_S)
    print("cafe lights:", n)
    return [o for o in objs if o is not None]
