"""Loja de dois andares (Catalog RNG) - "Emporio" de pedra + enxaimel, refeita para nao parecer o Cafe.

O Cafe e tijolo, cornija, toldo listrado e esquadria verde-petroleo em telhado plano. A loja agora usa outra
linguagem: terreo em cantaria de pedra (fiadas de 1.2, blocos longos, cunhais claros), andar de cima em enxaimel
(reboco creme + madeira escura com maos-francesas) avancando 1.2 sobre a rua, telhado de duas aguas em ardosia
roxa com frontao central "LOJA", janela em balanco (oriel), torre octogonal de pedra com o frasco gigante no topo.

Ficha:
  lote 52 x 40 (x -26..26, y 0..40), frente -y (no mapa: oeste, para o spawn), z = 0 no chao.
  Terreo: piso FZ 1.2, laje 11.6..12.4. 2o andar: piso 12.4, forro 21.8, beiral EZ 22.4, cumeeira ~35.8.
  Escada de 14 degraus (0.8 x 1.3) na parede leste, subindo para os fundos (y 7 -> 25.2).
  Terreo: balcao de boticario (POCOES) nos fundos, armario de gavetas com frascos e escada de biblioteca,
          caldeirao, 2 expositores redondos, canto OFERTAS (em breve).
  2o andar: ARMAS (oeste: painel de espadas e escudos, armadura, barril de lancas) e VISUAIS (leste: arara,
          manequins, espelho, provador, chapeleiro), todos "EM BREVE"; banco na janela em balanco.
Mesmo lote, ancora e rotacao da loja anterior (loja_grande.py): studio = (-1030 + y, 6.6 + z, 88 + x).
Uso (MCP):      import loja_2andares as L2; L2.build()
Uso (headless): blender --factory-startup -b -P loja_2andares.py -- --dev --review <pasta> --qa
"""

import importlib
import json
import math
import os
import sys

import bpy

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import loja_grande as L  # noqa: E402  (reaproveita frasco, frasco gigante, vaso, plaquinha e a paleta)

importlib.reload(L)
va = L.va

OUT = L.OUT
COL_NAME = "COL_Map_V2_LM_Loja2"
PFX = "SM_MapV2_LM_Loja2_"
ANCHOR, STUDIO0, S = L.ANCHOR, L.STUDIO0, L.S
COLL = L.COLL
coll = L.coll
to_studio = L.to_studio

FZ, LZ, SL0, SL1, C2, EZ = 1.2, 11.8, 11.6, 12.4, 21.8, 22.4
X0, X1, Y0, Y1 = -26.0, 26.0, 0.0, 40.0
JY = -1.2  # plano do andar de cima na frente (balanco)
RY0, RY1 = JY - 1.2, Y1 + 1.2  # beirais
RZ0, RS, RT = 22.0, 0.6, 0.75  # telhado: z da 1a fiada, subida por fiada, espessura
RX = 27.2  # beiral lateral
NF, NB = 22, 21  # fiadas frente / fundos
RIDGE_Z = RZ0 + RS * (NF - 1) + RT
TWR = (-28.5, -2.5, 5.5)  # torre: centro e raio
STEP_N, STEP_R, STEP_T, STEP_Y0, STX0, STX1 = 14, 0.8, 1.3, 7.0, 20.5, 25.0
OPEN = (20.3, X1 - 1.0, STEP_Y0, STEP_Y0 + (STEP_N - 1) * STEP_T)  # vao da laje sobre a escada

PAL = dict(L.PAL)
PAL.update({
    "st1": ("8E8A82", 0.9), "st2": ("77736C", 0.9), "st3": ("A29E95", 0.88), "st_d": ("5E5A54", 0.92),
    "st_l": ("CFC7B5", 0.85), "st_l2": ("B8B09F", 0.86),
    "pl1": ("EFE3C6", 0.85), "pl2": ("E2D1AC", 0.86), "pl3": ("F6EDD8", 0.84),
    "tim": ("3A2416", 0.75), "tim2": ("4D301C", 0.72),
    "sl1": ("4A3F6B", 0.7), "sl2": ("3B3358", 0.72), "sl3": ("5A4D80", 0.7), "ridge": ("2A2440", 0.7),
    "fl1": ("9A9286", 0.9), "fl2": ("857E73", 0.9), "fl3": ("ADA599", 0.88),
    "cb1": ("8B8478", 0.92), "cb2": ("736D62", 0.92), "cb3": ("A0998C", 0.9),
    "pk1": ("8C623D", 0.7), "pk2": ("7A5232", 0.72), "pk3": ("9E7449", 0.7),
    "cl_r": ("B8322B", 0.9), "cl_b": ("2E5FA8", 0.9), "cl_g": ("3C8A45", 0.9), "cl_y": ("D9A92E", 0.9),
    "cl_w": ("EDE7DA", 0.9), "manq": ("D8C6A2", 0.6), "felt": ("3D2E5C", 0.95), "mirror": ("D7E4EA", 0.05),
})
NO_STUDS = set(L.NO_STUDS) | {"mirror", "cl_r", "cl_b", "cl_g", "cl_y", "cl_w", "felt", "manq"}
ALPHA = {"glass": 0.4}
STONE = ("st1", "st2", "st3")
W_STYLE = {"frame": "tim", "frame_d": "tim2", "sill": "st_l", "sill2": "st_l2", "trim": "st_l", "trim2": "st_l2",
           "bricks": STONE, "wood2": "tim2", "brick_dark": "st_d"}
SHOP_STYLE = dict(W_STYLE, frame="purple", frame_d="purple_d")

# aberturas -------------------------------------------------------------------------------------------------
DOOR = (-3.2, 3.2, FZ, FZ + 9.4)  # vao em arco (degraus do arco preenchidos depois)
WIN_LF = [(-17.0, -7.6, 3.0, 9.2), (7.6, 17.0, 3.0, 9.2), (19.8, 23.4, 4.2, 9.2)]  # terreo frente (u = x)
WIN_LW = [(10.0, 14.0, 4.2, 9.2), (20.0, 24.0, 4.2, 9.2)]  # terreo oeste (u = y)
SVC_DOOR = (30.0, 34.4, FZ, FZ + 7.6)
WIN_LE = [(9.0, 13.0, 4.2, 9.2), (30.0, 34.0, 4.2, 9.2)]  # terreo leste
WIN_LB = [(-21.0, -16.0, 4.2, 9.2), (16.0, 21.0, 4.2, 9.2)]  # terreo fundos
ORIEL = (-4.6, 4.6, 13.0, 20.4)
WIN_UF = [(-18.4, -15.6, 14.6, 19.4), (-12.2, -8.8, 14.6, 19.4), (8.8, 12.2, 14.6, 19.4), (15.6, 18.4, 14.6, 19.4)]
WIN_UW = [(6.0, 9.6, 14.6, 19.4), (16.0, 19.6, 14.6, 19.4), (28.0, 31.6, 14.6, 19.4)]
WIN_UE = [(2.0, 5.6, 14.6, 19.4), (30.0, 33.6, 14.6, 19.4)]
WIN_UB = [(-16.0, -12.4, 14.6, 19.4), (-1.8, 1.8, 14.6, 19.4), (12.4, 16.0, 14.6, 19.4)]


def zr_front(i):
    return RZ0 + RS * i


# ============================================================================= receitas novas
def stone_face(B, p, face, fp, u0, u1, z0, z1, skips=(), proud=0.18, ground=3.0, ch=1.2):
    """Cantaria: fiadas de 1.2 (junta 0.1), blocos de 1.5 a 3.0 desencontrados, 3 tons, mais escura ate `ground`."""
    rng, z, k = B.rng, z0, 0
    while z < z1 - 0.2:
        zt = min(z + ch - 0.1, z1)
        cuts = [(q[0] - 0.1, q[1] + 0.1) for q in skips if q[2] < zt and q[3] > z]
        u = u0 + 0.03 - (rng.uniform(0.4, 1.2) if k % 2 else 0.0)
        while u < u1:
            ln = rng.choice((1.5, 2.0, 2.5, 3.0))
            for a, b in va.sub_intervals([(max(u, u0), min(u + ln - 0.1, u1))], cuts):
                if b - a < 0.35:
                    continue
                key = "st_d" if (z < ground and rng.random() < 0.5) else STONE[rng.randrange(3)]
                pr = proud + (0.08 if rng.random() < 0.12 else 0.0)
                B.fb(p, key, face, fp, a, b, -0.06, pr, z, zt, exact=True)
            u += ln
        z += ch
        k += 1


def quoin_st(B, p, cx, cy, sx, sy, z0, z1, ch=1.2):
    """Cunhal de pedra clara (comprido/curto alternado nas duas faces), fiadas iguais a cantaria."""
    fy, fx = ("-y" if sy < 0 else "+y"), ("-x" if sx < 0 else "+x")
    k, z = 0, z0
    while z < z1 - 0.2:
        zt = min(z + ch - 0.1, z1)
        la, lb = (2.6, 1.3) if k % 2 == 0 else (1.3, 2.6)
        key = "st_l" if k % 2 == 0 else "st_l2"
        a = sorted((cx + sx * 0.34, cx - sx * la))
        B.fb(p, key, fy, cy, a[0], a[1], -0.06, 0.34, z, zt)
        b = sorted((cy - sy * 0.07, cy - sy * lb))
        B.fb(p, key, fx, cx, b[0], b[1], -0.06, 0.32, z, zt)
        z += ch
        k += 1


def stone_lintel(B, p, face, fp, u0, u1, z0):
    """Verga de pedra em leque (blocos de 1.0) com pedra-chave mais alta."""
    n = max(3, round((u1 - u0) / 1.0))
    if n % 2 == 0:
        n += 1
    w, mid = (u1 - u0) / n, n // 2
    for i in range(n):
        a, b = u0 + i * w + 0.05, u0 + (i + 1) * w - 0.05
        key = "st_l" if i % 2 == 0 else "st_l2"
        if i == mid:
            B.fb(p, "st_l", face, fp, a - 0.1, b + 0.1, -0.06, 0.42, z0 - 0.15, z0 + 1.55, exact=True)
        else:
            B.fb(p, key, face, fp, a, b, -0.06, 0.3, z0, z0 + 1.2, exact=True)


def shutters(B, p, face, fp, u0, u1, z0, z1):
    """Venezianas roxas abertas dos dois lados (tabuas verticais, travessas e losango vazado)."""
    w = min(1.8, (u1 - u0) / 2 + 0.2)
    for a, b in ((u0 - 0.45 - w, u0 - 0.45), (u1 + 0.45, u1 + 0.45 + w)):
        B.fb(p, "purple_d", face, fp, a, b, -0.06, 0.2, z0, z1)
        n = 3
        for i in range(n):
            c0 = a + (b - a) * i / n + 0.04
            c1 = a + (b - a) * (i + 1) / n - 0.04
            B.fb(p, "purple", face, fp, c0, c1, 0.1, 0.28, z0 + 0.05, z1 - 0.05)
        for zz in (z0 + 0.6, z1 - 0.9):
            B.fb(p, "purple_d", face, fp, a + 0.05, b - 0.05, 0.2, 0.36, zz, zz + 0.3)
        cu, cz = (a + b) / 2, (z0 + z1) / 2
        B.fb(p, "tim", face, fp, cu - 0.2, cu + 0.2, 0.22, 0.32, cz - 0.35, cz + 0.35, j=0.01)
        B.fb(p, "tim", face, fp, cu - 0.4, cu + 0.4, 0.22, 0.32, cz - 0.15, cz + 0.15, j=0.01)
        B.fb(p, "iron", face, fp, a + 0.1, b - 0.1, 0.25, 0.38, z0 + 0.9, z0 + 1.1, j=0.01)


def timber_face(B, p, face, fp, u0, u1, z0, z1, wins=(), rails=(14.0, 19.9), braces=True, solid=()):
    """Enxaimel: frechal/baldrame, montantes nos vaos e cantos, travessas, maos-francesas em degraus e
    remendos de reboco. wins = (u0, u1, z0, z1); solid = trechos (u0, u1) sem membros (torre, oriel)."""
    rng = B.rng
    posts = {u0 + 0.4, u1 - 0.4}
    for w in wins:
        posts |= {w[0] - 2.6, w[1] + 2.6}
    ps = sorted(posts)
    extra = []
    for a, b in zip(ps, ps[1:]):
        gap = b - a
        if gap > 6.5 and not any(w[0] < (a + b) / 2 < w[1] for w in wins):
            m = max(1, int(gap // 5.5))
            extra += [a + gap * (i + 1) / (m + 1) for i in range(m)]
    ps = sorted(ps + extra)

    def free(a, b):
        return va.sub_intervals([(a, b)], [(s0, s1) for s0, s1 in solid])

    for a, b in free(u0, u1):
        B.fb(p, "tim", face, fp, a, b, -0.06, 0.28, z0, z0 + 0.6)  # baldrame
        B.fb(p, "tim", face, fp, a, b, -0.06, 0.28, z1 - 0.55, z1)  # frechal
    for zr in rails:
        cuts = [(w[0] - 0.4, w[1] + 0.4) for w in wins if w[2] < zr + 0.5 and w[3] > zr]
        for a, b in free(u0, u1):
            for c, d in va.sub_intervals([(a, b)], cuts):
                B.fb(p, "tim2", face, fp, c, d, -0.06, 0.24, zr, zr + 0.5)
    for u in ps:
        if any(s0 <= u <= s1 for s0, s1 in solid):
            continue
        B.fb(p, "tim", face, fp, u - 0.4, u + 0.4, -0.06, 0.32, z0 + 0.3, z1 - 0.3)
    if braces:
        for a, b in zip(ps, ps[1:]):
            mid = (a + b) / 2
            if b - a < 2.6 or any(w[0] < mid < w[1] for w in wins) or any(s0 < mid < s1 for s0, s1 in solid):
                continue
            # duas maos-francesas em degraus (do baldrame ate a travessa), formando um "V" invertido
            n = int(min((b - a) / 2 - 0.4, rails[0] - z0 - 0.6) / 0.5)
            for i in range(n):
                zz = z0 + 0.5 + i * 0.5
                B.fb(p, "tim2", face, fp, a + 0.4 + i * 0.5, a + 1.1 + i * 0.5, -0.06, 0.22, zz, zz + 0.7, j=0.02)
                B.fb(p, "tim2", face, fp, b - 1.1 - i * 0.5, b - 0.4 - i * 0.5, -0.06, 0.22, zz, zz + 0.7, j=0.02)
            # cruz de santo andre no painel de cima
            h = rails[1] - rails[0] - 0.5
            n2 = int(min(b - a - 0.8, h) / 0.5) - 1
            for i in range(n2):
                zz = rails[0] + 0.5 + i * (h / n2)
                t = i / max(1, n2 - 1)
                ua = a + 0.4 + t * (b - a - 1.5)
                ub = b - 0.4 - t * (b - a - 1.5)
                B.fb(p, "tim2", face, fp, ua, ua + 0.7, -0.06, 0.2, zz, zz + 0.6, j=0.02)
                B.fb(p, "tim2", face, fp, ub - 0.7, ub, -0.06, 0.2, zz, zz + 0.6, j=0.02)
    # remendos de reboco (quebram superficies lisas)
    for _ in range(int((u1 - u0) / 3)):
        u = rng.uniform(u0 + 1, u1 - 2)
        zz = rng.uniform(z0 + 1, z1 - 2)
        if any(w[0] - 1 < u < w[1] + 1 and w[2] - 1 < zz < w[3] + 1 for w in wins):
            continue
        if any(abs(u - q) < 1.0 for q in ps) or any(s0 - 1 < u < s1 + 1 for s0, s1 in solid):
            continue
        B.fb(p, rng.choice(("pl2", "pl3")), face, fp, u, u + rng.uniform(0.8, 1.6), -0.06, 0.05, zz,
             zz + rng.uniform(0.5, 1.2), j=0.01)


def flat_window(B, p, face, fp, u0, u1, z0, z1):
    """Janela aplicada (sem vao) para empenas macicas: moldura, vidro roxo, cruzeta."""
    B.fb(p, "tim", face, fp, u0, u1, -0.06, 0.3, z0, z1)
    B.fb(p, "p_purple", face, fp, u0 + 0.3, u1 - 0.3, 0.25, 0.35, z0 + 0.3, z1 - 0.3, j=0.01)
    um, zm = (u0 + u1) / 2, (z0 + z1) / 2
    B.fb(p, "tim2", face, fp, um - 0.12, um + 0.12, 0.3, 0.42, z0 + 0.25, z1 - 0.25, j=0.01)
    B.fb(p, "tim2", face, fp, u0 + 0.25, u1 - 0.25, 0.3, 0.42, zm - 0.12, zm + 0.12, j=0.01)
    B.fb(p, "st_l", face, fp, u0 - 0.2, u1 + 0.2, -0.06, 0.5, z0 - 0.35, z0 + 0.02, j=0.02)


def barrel(B, p, x, y, z0, h=2.6, r=1.0, key="barrel", top="wood_d"):
    B.disc(p, key, x, y, r, z0 - 0.05, z0 + h)
    B.disc(p, key, x, y, r * 1.08, z0 + h * 0.25, z0 + h * 0.75)
    for zz in (z0 + 0.15, z0 + h * 0.45, z0 + h - 0.35):
        B.disc(p, "iron", x, y, r * 1.12, zz, zz + 0.18, j=0.01)
    B.disc(p, top, x, y, r * 0.86, z0 + h - 0.05, z0 + h + 0.08, j=0.01)


def crate(B, p, x0, y0, z0, w=2.2, d=2.2, h=2.0, key="wood_l2"):
    B.bx(p, key, x0, x0 + w, y0, y0 + d, z0 - 0.05, z0 + h, j=0.02)
    for yy in (y0 - 0.06, y0 + d - 0.08):
        B.bx(p, "wood_d2", x0 + 0.05, x0 + w - 0.05, yy, yy + 0.14, z0 + 0.05, z0 + 0.35, j=0.01)
        B.bx(p, "wood_d2", x0 + 0.05, x0 + w - 0.05, yy, yy + 0.14, z0 + h - 0.35, z0 + h - 0.05, j=0.01)
        for xx in (x0 + 0.05, x0 + w - 0.35):
            B.bx(p, "wood_d2", xx, xx + 0.3, yy, yy + 0.14, z0 + 0.3, z0 + h - 0.3, j=0.01)


def lantern(B, p, x, y, z0, name, s=1.0, night=True, hang=False):
    """Lanterna de ferro (base, vidro com chama, chapeu em degraus, argola)."""
    r = 0.55 * s
    B.bx(p, "iron", x - r, x + r, y - r, y + r, z0, z0 + 0.25 * s, j=0.01)
    for dx in (-r + 0.08 * s, r - 0.08 * s):
        for dy in (-r + 0.08 * s, r - 0.08 * s):
            B.bx(p, "iron", x + dx - 0.08 * s, x + dx + 0.08 * s, y + dy - 0.08 * s, y + dy + 0.08 * s, z0 + 0.2 * s,
                 z0 + 1.3 * s, j=0.01)
    B.bx(p, "glass", x - r + 0.1 * s, x + r - 0.1 * s, y - r + 0.1 * s, y + r - 0.1 * s, z0 + 0.22 * s, z0 + 1.28 * s,
         j=0.01)
    B.bx(p, "lamp", x - 0.18 * s, x + 0.18 * s, y - 0.18 * s, y + 0.18 * s, z0 + 0.2 * s, z0 + 0.8 * s, j=0.005)
    B.bx(p, "iron", x - r - 0.1 * s, x + r + 0.1 * s, y - r - 0.1 * s, y + r + 0.1 * s, z0 + 1.25 * s, z0 + 1.45 * s,
         j=0.01)
    B.bx(p, "iron", x - r * 0.6, x + r * 0.6, y - r * 0.6, y + r * 0.6, z0 + 1.4 * s, z0 + 1.7 * s, j=0.01)
    B.bx(p, "iron", x - 0.1 * s, x + 0.1 * s, y - 0.1 * s, y + 0.1 * s, z0 + 1.65 * s, z0 + (2.1 if hang else 1.95) * s,
         j=0.01)
    B.light(name, "PointLight", (x, y, z0 + 0.7 * s), color="#FFC27A", brightness=1.1, rng=14, night_only=night)


# ============================================================================= estrutura
def structure(B):
    est = B.part(PFX + "Estrutura")
    est2 = B.part(PFX + "Estrutura2")
    B.ex(est, "st_d", X0 - 0.5, X1 + 0.5, Y0 - 0.5, Y1 + 0.5, -1.6, -0.1)  # fundacao enterrada
    B.ex(est, "conc2", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, 0.0, FZ - 0.25)  # contrapiso
    lw_f = WIN_LF + [DOOR]
    va.wall(B, est, "pl1", 0, X0, X1, Y0, Y0 + 1, 0.0, LZ, holes=lw_f)
    va.wall(B, est, "pl1", 0, X0, X1, Y1 - 1, Y1, 0.0, EZ, holes=WIN_LB + WIN_UB)
    va.wall(B, est, "pl1", 1, Y0 + 1, Y1 - 1, X0, X0 + 1, 0.0, EZ, holes=WIN_LW + [SVC_DOOR] + WIN_UW)
    va.wall(B, est, "pl1", 1, Y0 + 1, Y1 - 1, X1 - 1, X1, 0.0, EZ, holes=WIN_LE + WIN_UE)
    # arco escalonado da porta (preenche os cantos do vao)
    for (a, z0, z1) in ((0.6, FZ + 7.8, FZ + 8.4), (1.3, FZ + 8.4, FZ + 8.9), (2.2, FZ + 8.9, FZ + 9.4)):
        B.ex(est, "pl1", DOOR[0], DOOR[0] + a, Y0, Y0 + 1, z0, z1)
        B.ex(est, "pl1", DOOR[1] - a, DOOR[1], Y0, Y0 + 1, z0, z1)
    # laje entre andares (com vao da escada) + balanco da frente
    for x0, x1, y0, y1 in va.rect_minus(X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, [OPEN]):
        B.ex(est2, "tim2", x0, x1, y0, y1, SL0, SL1)
    B.ex(est2, "tim2", X0, X1, JY, Y0 + 1, LZ, SL1)
    # andar de cima: frente em balanco + cantos que ligam o balanco as laterais
    va.wall(B, est2, "pl1", 0, X0, X1, JY, JY + 1, SL1, EZ, holes=WIN_UF + [ORIEL])
    for x0, x1 in ((X0, X0 + 1), (X1 - 1, X1)):
        B.ex(est2, "pl1", x0, x1, JY + 1, Y0 + 1, SL1, EZ)
    # forro do 2o andar
    B.ex(est2, "pl2", X0 + 1, X1 - 1, JY + 1, Y1 - 1, C2, EZ)
    # embasamento de pedra rustica (1.4) saliente
    for face, fp, u0, u1, gaps in (("-y", Y0, X0 - 0.45, X1 + 0.45, [(DOOR[0] - 1.0, DOOR[1] + 1.0)]),
                                   ("+y", Y1, X0 - 0.45, X1 + 0.45, []),
                                   ("-x", X0, Y0 + 0.1, Y1 - 0.1, [(SVC_DOOR[0] - 0.3, SVC_DOOR[1] + 0.3)]),
                                   ("+x", X1, Y0 + 0.1, Y1 - 0.1, [])):
        side = face in ("-x", "+x")
        for a, b in va.sub_intervals([(u0, u1)], gaps):
            B.fb(est, "st_d", face, fp, a, b, -0.09, 0.42 if side else 0.45, -0.08, 1.32 if side else 1.35,
                 exact=True)
            B.fb(est, "st_l2", face, fp, a - 0.04, b + 0.04, -0.07, 0.52 if side else 0.55, 1.32 if side else 1.35,
                 1.55 if side else 1.58, exact=True)
    # colisao
    coll("Piso", X0, X1, Y0, Y1, -1.0, FZ)
    coll("ParedeFrente_E", X0, DOOR[0], Y0, Y0 + 1, FZ, LZ)
    coll("ParedeFrente_D", DOOR[1], X1, Y0, Y0 + 1, FZ, LZ)
    coll("ParedeFrente_Arco", DOOR[0], DOOR[1], Y0, Y0 + 1, DOOR[3] - 1.6, LZ)
    coll("ParedeFundos", X0, X1, Y1 - 1, Y1, FZ, EZ)
    coll("ParedeOeste", X0, X0 + 1, Y0, Y1, FZ, EZ)
    coll("ParedeLeste", X1 - 1, X1, Y0, Y1, FZ, EZ)
    coll("FrenteAlta", X0, X1, JY, JY + 1, SL1, EZ)
    for i, (x0, x1, y0, y1) in enumerate(va.rect_minus(X0, X1, JY, Y1, [OPEN])):
        coll(f"Laje_{i}", x0, x1, y0, y1, LZ, SL1)
    coll("Forro", X0, X1, JY, Y1, C2, EZ + 0.6)


# ============================================================================= terreo de pedra (fachadas)
def ground_skin(B):
    fac = B.part(PFX + "Fachada")
    lat = B.part(PFX + "FachadaLateral")
    tx, ty, _r = TWR
    # frente
    sk = [(w[0] - 0.6, w[1] + 0.6, w[2] - 0.7, w[3] + 1.6) for w in WIN_LF]
    sk += [(DOOR[0] - 1.3, DOOR[1] + 1.3, FZ, FZ + 9.9), (X0 - 1, X0 + 2.0, 0, LZ), (X1 - 2.0, X1 + 1, 0, LZ),
           (X0 - 1, -21.8, 0, LZ)]
    stone_face(B, fac, "-y", Y0, X0, X1, 1.6, LZ - 0.03, skips=sk)
    for w in WIN_LF:
        st = SHOP_STYLE if w[1] - w[0] > 6 else W_STYLE
        va.window(B, fac, "-y", Y0, w[0], w[1], w[2], w[3], cols=4 if w[1] - w[0] > 6 else 2, rows=3,
                  lintel=False, sill=True, box=False, style=st)
        stone_lintel(B, fac, "-y", Y0, w[0] - 0.5, w[1] + 0.5, w[3] + 0.15)
    # portal em arco: aduelas claras seguindo os degraus, pedra-chave com frasco
    k = 0
    z = FZ
    while z < FZ + 7.7:
        la = 1.3 if k % 2 == 0 else 0.8
        for sgn in (-1, 1):
            u = DOOR[1] if sgn > 0 else DOOR[0]
            a, b = sorted((u - sgn * 0.25, u + sgn * la))
            B.fb(fac, "st_l" if k % 2 == 0 else "st_l2", "-y", Y0, a, b, -0.06, 0.38, z, z + 1.1)
        z += 1.2
        k += 1
    for i, (hw, z0, z1) in enumerate(((2.6, FZ + 7.7, FZ + 8.9), (1.9, FZ + 8.4, FZ + 9.5), (1.0, FZ + 8.9, FZ + 10.1))):
        for sgn in (-1, 1):
            u0, u1 = sorted((sgn * (hw - 0.25), sgn * (hw + 1.3)))
            B.fb(fac, "st_l" if i % 2 == 0 else "st_l2", "-y", Y0, u0, u1, -0.06, 0.4, z0, z1 + 0.2)
    B.fb(fac, "st_l", "-y", Y0, -0.75, 0.75, -0.06, 0.55, FZ + 9.2, FZ + 10.4)  # pedra-chave
    # bandeira (leque) de vidro sobre a porta + travessa
    B.fb(fac, "purple_d", "-y", Y0, DOOR[0], DOOR[1], -0.75, -0.45, FZ + 7.6, FZ + 7.95)
    B.fb(fac, "glass", "-y", Y0, -2.6, 2.6, -0.62, -0.56, FZ + 7.9, FZ + 9.3, j=0.01)
    for u in (-1.3, 0.0, 1.3):
        B.fb(fac, "purple_d", "-y", Y0, u - 0.1, u + 0.1, -0.7, -0.5, FZ + 7.9, FZ + 9.35, j=0.01)
    # cunhais
    quoin_st(B, fac, X1, Y0, 1, -1, 1.6, LZ)
    # laterais e fundos
    for face, fp, u0, u1, wins, extra in (
            ("-x", X0, Y0, Y1, WIN_LW, [(SVC_DOOR[0] - 0.8, SVC_DOOR[1] + 0.8, 0, SVC_DOOR[3] + 1.4)]),
            ("+x", X1, Y0, Y1, WIN_LE, []),
            ("+y", Y1, X0, X1, WIN_LB, [])):
        sk = [(w[0] - 0.6, w[1] + 0.6, w[2] - 0.7, w[3] + 1.6) for w in wins] + extra
        sk += [(u0 - 1, u0 + 2.0, 0, SL1), (u1 - 2.0, u1 + 1, 0, SL1)]
        top = SL1 if face != "-y" else LZ
        stone_face(B, lat, face, fp, u0, u1, 1.6, top, skips=sk)
        for w in wins:
            va.window(B, lat, face, fp, w[0], w[1], w[2], w[3], cols=2, rows=3, lintel=False, sill=True, box=False,
                      style=W_STYLE)
            stone_lintel(B, lat, face, fp, w[0] - 0.5, w[1] + 0.5, w[3] + 0.15)
    for cx, cy, sx, sy in ((X0, Y1, -1, 1), (X1, Y1, 1, 1)):
        quoin_st(B, lat, cx, cy, sx, sy, 1.6, SL1)
    quoin_st(B, lat, X1, Y0, 1, -1, LZ, SL1)  # cunhal da frente segue ate a laje na lateral
    # faixa de pedra clara na altura da laje (laterais e fundos) marcando os andares
    for face, fp, u0, u1 in (("-x", X0, Y0 + 0.1, Y1 + 0.5), ("+x", X1, Y0 + 0.1, Y1 + 0.5),
                             ("+y", Y1, X0 - 0.5, X1 + 0.5)):
        B.fb(lat, "st_l2", face, fp, u0, u1, -0.09, 0.45, SL1 - 0.05, SL1 + 0.4, j=0.02)
    service_side(B, lat)


def service_side(B, p):
    """Lateral oeste: porta de servico de tabuas com ferragens, degrau, caixotes, barris, lanterna."""
    a, b, z0, z1 = SVC_DOOR
    B.fb(p, "tim", "-x", X0, a - 0.35, b + 0.35, -0.06, 0.3, z0 - 0.1, z1 + 0.35)
    for i in range(6):
        u0 = a + 0.05 + i * (b - a) / 6
        B.fb(p, "wood_d2" if i % 2 else "wood_d", "-x", X0, u0, u0 + (b - a) / 6 - 0.08, -0.7, -0.4, z0, z1)
    for zz in (z0 + 1.2, z1 - 1.6):
        B.fb(p, "iron", "-x", X0, a + 0.2, b - 0.6, -0.45, -0.3, zz, zz + 0.3, j=0.01)
    B.fb(p, "brass", "-x", X0, b - 0.9, b - 0.6, -0.42, -0.25, z0 + 3.4, z0 + 3.8, j=0.01)
    stone_lintel(B, p, "-x", X0, a - 0.5, b + 0.5, z1 + 0.15)
    B.bx(p, "st_l", X0 - 1.6, X0 + 0.05, a - 0.6, b + 0.6, 0.0, 0.7, j=0.02)
    deco = B.part(PFX + "Entorno")
    crate(B, deco, X0 - 4.2, 35.6, 0.0)
    crate(B, deco, X0 - 4.0, 35.8, 2.0, w=1.8, d=1.8, h=1.6, key="wood_l")
    crate(B, deco, X0 - 6.8, 36.0, 0.0, w=2.2, d=2.0, h=1.8)
    barrel(B, deco, X0 - 2.6, 27.6, 0.0)
    barrel(B, deco, X0 - 4.8, 28.4, 0.0, h=2.2, r=0.9)
    lantern(B, p, X0 - 1.0, (a + b) / 2 - 3.2, z1 + 0.4, "Lanterna_Servico", s=0.9)
    B.bx(p, "iron", X0 - 1.1, X0 + 0.05, (a + b) / 2 - 3.3, (a + b) / 2 - 3.1, z1 + 1.95, z1 + 2.15, j=0.01)
    coll("Caixotes", X0 - 7.0, X0 - 1.8, 35.5, 38.0, 0.0, 3.6)
    coll("Barris", X0 - 5.8, X0 - 1.5, 26.5, 29.4, 0.0, 2.6)
    coll("DegrauServico", X0 - 1.6, X0, a - 0.6, b + 0.6, 0.0, 0.7)


# ============================================================================= andar de cima (enxaimel)
def upper_skin(B):
    enx = B.part(PFX + "Enxaimel")
    tx, ty, tr = TWR
    tower_cut = (X0 - 1, tx + tr + 0.2)
    timber_face(B, enx, "-y", JY, X0, X1, SL1, EZ, wins=WIN_UF + [ORIEL], solid=[tower_cut, (-5.6, 5.6)])
    timber_face(B, enx, "-x", X0, JY, Y1, SL1, EZ, wins=WIN_UW, solid=[(JY - 1, ty + tr * 0.58 + 0.3)])
    timber_face(B, enx, "+x", X1, JY, Y1, SL1, EZ, wins=WIN_UE)
    timber_face(B, enx, "+y", Y1, X0, X1, SL1, EZ, wins=WIN_UB)
    for face, fp, wins in (("-y", JY, WIN_UF), ("-x", X0, WIN_UW), ("+x", X1, WIN_UE), ("+y", Y1, WIN_UB)):
        for w in wins:
            va.window(B, enx, face, fp, w[0], w[1], w[2], w[3], cols=2, rows=3, lintel=False, sill=True,
                      box=(face == "-y"), style=W_STYLE)
            shutters(B, enx, face, fp, w[0], w[1], w[2], w[3])
    # cabecas das vigas do balanco + misulas (consolos) em degraus
    x = X0 + 0.8
    while x < X1 - 0.5:
        if not (tower_cut[0] < x < tower_cut[1]):
            B.bx(enx, "tim", x - 0.35, x + 0.35, JY - 0.35, Y0 + 0.05, LZ - 0.05, SL1 - 0.1, j=0.02)
        x += 1.6
    for x in (-19.6, -14.0, -6.2, 6.2, 14.0, 20.0, 25.4):
        for i, (d, z0) in enumerate(((1.2, LZ - 0.6), (0.8, LZ - 1.2), (0.4, LZ - 1.8))):
            B.bx(enx, "tim2", x - 0.4, x + 0.4, Y0 - d - 0.05, Y0 + 0.05, z0, z0 + 0.65, j=0.02)
    oriel(B, enx)


def oriel(B, p):
    """Janela em balanco central com banco interno e telhadinho de ardosia."""
    xa, xb, ya = -5.2, 5.2, JY - 1.7
    for i, (dx, dy, z0) in enumerate(((0.0, 0.0, SL1 - 0.5), (0.6, 0.5, SL1 - 1.1), (1.6, 1.0, SL1 - 1.7))):
        B.bx(p, "tim" if i % 2 == 0 else "tim2", xa + dx, xb - dx, ya + dy, JY + 0.05, z0, z0 + 0.65, j=0.02)
    B.bx(p, "tim", xa, xb, ya, JY + 0.05, SL1 - 0.05, SL1 + 1.2, j=0.02)  # peitoril macico
    for x0, x1 in ((xa, xa + 0.5), (xb - 0.5, xb)):
        B.bx(p, "tim", x0, x1, ya, ya + 0.5, SL1 + 1.1, 20.9, j=0.02)
    B.bx(p, "tim", xa, xb, ya, JY + 0.05, 19.9, 20.9, j=0.02)
    # vidros (frente e lados) com montantes
    B.bx(p, "glass", xa + 0.45, xb - 0.45, ya + 0.15, ya + 0.25, SL1 + 1.15, 19.95, j=0.01)
    for x0, x1 in ((xa + 0.1, xa + 0.2), (xb - 0.2, xb - 0.1)):
        B.bx(p, "glass", x0, x1, ya + 0.45, JY, SL1 + 1.15, 19.95, j=0.01)
    for u in (-2.6, 0.0, 2.6):
        B.bx(p, "tim2", u - 0.15, u + 0.15, ya - 0.05, ya + 0.35, SL1 + 1.15, 19.95, j=0.01)
    B.bx(p, "tim2", xa + 0.4, xb - 0.4, ya - 0.05, ya + 0.35, 17.2, 17.5, j=0.01)
    # painel roxo com losango sob a janela
    B.bx(p, "purple", -2.0, 2.0, ya - 0.12, ya + 0.1, SL1 + 0.1, SL1 + 1.0, j=0.01)
    # telhadinho
    for i in range(4):
        B.bx(p, ("sl1", "sl2", "sl3", "sl1")[i], xa - 0.3 + i * 0.2, xb + 0.3 - i * 0.2, ya - 0.4 + i * 0.5,
             JY + 0.1, 20.85 + i * 0.4, 21.35 + i * 0.4, j=0.02)
    # banco interno
    inn = B.part(PFX + "Andar2")
    B.bx(inn, "tim2", xa + 0.55, xb - 0.55, ya + 0.4, JY + 0.05, SL1 - 0.05, SL1 + 1.6, j=0.02)
    B.bx(inn, "felt", xa + 0.6, xb - 0.6, ya + 0.45, JY, SL1 + 1.55, SL1 + 1.85, j=0.01)
    for x in (-3.4, 3.4):
        B.bx(inn, ("purple", "rug2")[x > 0], x - 0.6, x + 0.6, ya + 0.5, ya + 0.9, SL1 + 1.8, SL1 + 2.9, j=0.01)
    coll("Oriel", xa, xb, ya, JY, SL1 - 1.0, 21.0)


# ============================================================================= torre com frasco gigante
def tower(B):
    tw = B.part(PFX + "Torre")
    cx, cy, r = TWR
    rng = B.rng
    B.disc(tw, "st_d", cx, cy, r + 0.45, -0.6, 1.4)
    B.disc(tw, "st_l2", cx, cy, r + 0.55, 1.35, 1.6)
    z, k = 1.6, 0
    top = 25.0
    while z < top - 0.1:
        zt = min(z + 1.2, top)
        rr = r if k % 2 == 0 else r - 0.12
        B.disc(tw, STONE[rng.randrange(3)], cx, cy, rr, z - 0.02, zt)
        z += 1.2
        k += 1
    B.disc(tw, "st_l2", cx, cy, r + 0.3, SL1 - 0.05, SL1 + 0.45)  # faixa na altura da laje
    for i, (dr, h) in enumerate(((0.2, 0.6), (0.45, 0.6), (0.7, 0.6))):  # cachorrada
        B.disc(tw, ("st_l", "st_l2", "st_l")[i], cx, cy, r + dr, top + i * 0.55, top + i * 0.55 + h)
    pz = top + 1.7
    B.disc(tw, "st2", cx, cy, r + 0.75, pz, pz + 1.3)  # parapeito / plataforma
    B.disc(tw, "st_l2", cx, cy, r + 0.85, pz + 1.25, pz + 1.5)
    # ameias nas 4 faces retas
    zm = pz + 1.45
    R = r + 0.8
    for face, fp, uc in (("-y", cy - R, cx), ("+y", cy + R, cx), ("-x", cx - R, cy), ("+x", cx + R, cy)):
        for du in (-2.2, 0.0, 2.2):
            B.fb(tw, "st_l", face, fp, uc + du - 0.6, uc + du + 0.6, -0.8, 0.05, zm, zm + 1.2)
    # seteiras com vidro roxo e arco em degraus (frente e lado oeste)
    for face, fp, uc in (("-y", cy - r, cx), ("-x", cx - r, cy)):
        for z0, z1 in ((4.4, 8.2), (15.0, 19.6)):
            B.fb(tw, "st_l", face, fp, uc - 1.1, uc + 1.1, -0.06, 0.3, z0 - 0.5, z1 + 0.6)
            B.fb(tw, "p_purple", face, fp, uc - 0.55, uc + 0.55, 0.25, 0.36, z0, z1, j=0.01)
            B.fb(tw, "iron", face, fp, uc - 0.08, uc + 0.08, 0.3, 0.42, z0, z1, j=0.01)
            B.fb(tw, "st_l2", face, fp, uc - 0.4, uc + 0.4, 0.25, 0.45, z1 + 0.05, z1 + 0.55, j=0.01)
            B.fb(tw, "st_l2", face, fp, uc - 1.3, uc + 1.3, 0.2, 0.55, z0 - 0.7, z0 - 0.35, j=0.01)
    # hera subindo pela base da torre (lado da frente)
    for i in range(16):
        a = rng.uniform(-2.5, 2.5)
        zz = rng.uniform(0.8, 9.0 - abs(a))
        B.fb(tw, ("leaf1", "leaf2", "leaf3")[i % 3], "-y", cy - r, cx + a - 0.5, cx + a + 0.5, -0.2, 0.3, zz,
             zz + 0.9, j=0.02)
    giant_bottle(B, tw, cx, cy, pz + 1.5, k=1.2)
    coll("Torre", cx - r * 0.92, cx + r * 0.92, cy - r * 0.92, cy + r * 0.92, -0.5, pz + 1.5)


def giant_bottle(B, p, cx, cy, z0, k=1.0):
    """Frasco de pocao gigante (assinatura): base, corpo roxo, faixa-rotulo, ombro, gargalo, rolha e brilhos."""
    B.disc(p, "conc", cx, cy, 3.6 * k, z0, z0 + 0.6 * k)
    B.disc(p, "glass", cx, cy, 3.1 * k, z0 + 0.6 * k, z0 + 0.9 * k)
    B.disc(p, "p_purple", cx, cy, 3.0 * k, z0 + 0.6 * k, z0 + 5.4 * k)
    B.disc(p, "cream", cx, cy, 3.08 * k, z0 + 2.0 * k, z0 + 3.6 * k)
    B.disc(p, "p_purple", cx, cy, 2.3 * k, z0 + 5.3 * k, z0 + 6.2 * k)
    B.disc(p, "glass", cx, cy, 1.1 * k, z0 + 6.1 * k, z0 + 8.0 * k)
    B.disc(p, "p_purple", cx, cy, 0.9 * k, z0 + 6.1 * k, z0 + 6.9 * k)
    B.disc(p, "glass", cx, cy, 1.4 * k, z0 + 7.7 * k, z0 + 8.2 * k)
    B.disc(p, "cork", cx, cy, 0.85 * k, z0 + 8.1 * k, z0 + 9.3 * k)
    B.disc(p, "wood_d", cx, cy, 0.6 * k, z0 + 9.2 * k, z0 + 9.45 * k)
    # rotulo "P" (frente) e brilhos verticais
    va.text(B, p, "purple_d", "-y", cy - 3.08 * k - 0.02 * k, cx, z0 + 2.25 * k, "P", 0.36 * k, -0.2 * k, 0.06 * k)
    for dx in (-1.9 * k, -1.4 * k):
        B.bx(p, "paper", cx + dx, cx + dx + 0.3 * k, cy - 2.65 * k, cy - 2.4 * k, z0 + 3.9 * k, z0 + 5.0 * k, j=0.01)
    # bolhas saindo do gargalo
    for i, (dx, dz, r) in enumerate(((0.3 * k, 10.2 * k, 0.3 * k), (-0.4 * k, 11.0 * k, 0.22 * k), (0.1 * k, 11.8 * k, 0.16 * k))):
        B.bx(p, "p_pink", cx + dx - r, cx + dx + r, cy - r, cy + r, z0 + dz - r, z0 + dz + r, j=0.01)
        B.bx(p, "glass", cx + dx - 0.04 * k, cx + dx + 0.04 * k, cy - 0.04 * k, cy + 0.04 * k, z0 + dz - r - 0.75 * k + 0.05 * k,
             z0 + dz - r + 0.02 * k, j=0.005)
    B.light("Bottle_Glow", "PointLight", (cx, cy - 3.6 * k, z0 + 4.0 * k), color="#B57CFF", brightness=1.4, rng=24)
    coll("Garrafa", cx - 3.6 * k, cx + 3.6 * k, cy - 3.6 * k, cy + 3.6 * k, z0, z0 + 9.4 * k)


# ============================================================================= telhado
def roof(B):
    tel = B.part(PFX + "Telhado")
    rng = B.rng

    def row(y0, y1, z0, xa=-RX, xb=RX):
        x = xa
        while x < xb - 0.05:
            ln = rng.uniform(2.0, 5.0)
            b = min(x + ln, xb)
            if xb - b < 1.0:
                b = xb
            B.bx(tel, ("sl1", "sl2", "sl3")[rng.randrange(3)], x, b, y0, y1, z0, z0 + RT, j=0.02)
            x = b
        B.bx(tel, "tim", xa - 0.2, xa + 0.1, y0, y1, z0 - 0.25, z0 + 0.55, j=0.02)  # empena (tabeira)
        B.bx(tel, "tim", xb - 0.1, xb + 0.2, y0, y1, z0 - 0.25, z0 + 0.55, j=0.02)

    for i in range(NF):
        row(RY0 + i, RY0 + i + 1.6, zr_front(i))
    for i in range(NB):
        row(RY1 - i - 1.6, RY1 - i, zr_front(i))
    yr = RY0 + NF - 1 + 0.8
    B.bx(tel, "ridge", -RX - 0.3, RX + 0.3, yr - 0.8, yr + 0.8, RIDGE_Z - 0.2, RIDGE_Z + 0.5, j=0.02)
    for x in (-RX - 0.1, RX + 0.1):  # pinaculos de ferro
        B.bx(tel, "iron", x - 0.2, x + 0.2, yr - 0.2, yr + 0.2, RIDGE_Z + 0.4, RIDGE_Z + 2.2, j=0.01)
        B.bx(tel, "iron", x - 0.45, x + 0.45, yr - 0.1, yr + 0.1, RIDGE_Z + 1.4, RIDGE_Z + 1.6, j=0.01)
    # testeira do beiral (frente e fundos)
    B.bx(tel, "tim", -RX, RX, RY0 - 0.2, RY0 + 0.15, RZ0 - 0.4, RZ0 + 0.45, j=0.02)
    B.bx(tel, "tim", -RX, RX, RY1 - 0.15, RY1 + 0.2, RZ0 - 0.4, RZ0 + 0.45, j=0.02)
    gables(B, tel)
    cross_gable(B, tel)
    # chamine de pedra nos fundos
    cx, cy = 14.0, 31.0
    zb = zr_front(int(RY1 - cy - 1.6)) - 0.2
    zt = RIDGE_Z + 2.6
    z, k = zb, 0
    while z < zt:
        B.bx(tel, STONE[k % 3], cx - 1.5 + (0.08 if k % 2 else 0), cx + 1.5 - (0.08 if k % 2 else 0), cy - 1.5, cy + 1.5,
             z, min(z + 1.2, zt), j=0.02)
        z += 1.2
        k += 1
    B.bx(tel, "st_l", cx - 1.9, cx + 1.9, cy - 1.9, cy + 1.9, zt, zt + 0.45, j=0.02)
    for dx in (-0.7, 0.7):
        B.bx(tel, "conc_d", cx + dx - 0.45, cx + dx + 0.45, cy - 0.45, cy + 0.45, zt + 0.4, zt + 1.4, j=0.02)
    # colisao em degraus (a cada 4 fiadas)
    for i in range(0, NF, 4):
        coll(f"TelhadoF_{i}", -RX, RX, RY0 + i, yr, EZ, zr_front(min(i + 3, NF - 1)) + RT)
    for i in range(0, NB, 4):
        coll(f"TelhadoB_{i}", -RX, RX, yr, RY1 - i, EZ, zr_front(min(i + 3, NB - 1)) + RT)


def gables(B, tel):
    """Empenas laterais: tiras macicas sob cada fiada + enxaimel e janelinha."""
    strips = []
    for i in range(1, NF):
        y0 = max(RY0 + i + 0.5, JY) if i == 1 else RY0 + i + 0.5
        strips.append((y0, RY0 + i + 1.5, zr_front(i) + 0.4))
    for i in range(1, NB):
        y1 = min(RY1 - i - 0.5, Y1)
        strips.append((RY1 - i - 1.5, y1, zr_front(i) + 0.4))
    for x0, x1, face, fp in ((X0, X0 + 1, "-x", X0), (X1 - 1, X1, "+x", X1)):
        for y0, y1, ztop in strips:
            if ztop > EZ + 0.05 and y1 > max(y0, JY):
                B.bx(tel, "pl1", x0, x1, max(y0, JY), min(y1, Y1), EZ - 0.05, ztop, j=0.02)
        # enxaimel da empena: baldrame, pendural, 2 montantes e linha alta, recortados pelo telhado
        B.fb(tel, "tim", face, fp, JY + 0.2, Y1 - 0.2, -0.06, 0.28, EZ - 0.1, EZ + 0.5)
        yr = RY0 + NF - 1 + 0.8
        for y in (yr, 9.0, 30.0):
            i = int(min(y - RY0, RY1 - y) - 0.5)
            B.fb(tel, "tim", face, fp, y - 0.4, y + 0.4, -0.06, 0.3, EZ + 0.4, zr_front(i) + 0.3)
        zc = EZ + 6.0
        ya, yb = RY0 + (zc + 0.6 - RZ0) / RS + 0.6, RY1 - (zc + 0.6 - RZ0) / RS - 0.6
        B.fb(tel, "tim2", face, fp, ya, yb, -0.06, 0.24, zc, zc + 0.6)
        for y in (13.6, 25.2):
            flat_window(B, tel, face, fp, y - 1.6, y + 1.6, EZ + 1.6, EZ + 4.8)
        flat_window(B, tel, face, fp, yr - 1.0, yr + 1.0, zc + 1.6, zc + 4.0)


def cross_gable(B, tel):
    """Frontao central sobre o oriel, com letreiro LOJA e oculo."""
    rng = B.rng
    hw0, rise, th = 10.2, 0.9, 0.95
    j = 0
    while True:
        hw = hw0 - j
        zj = RZ0 + rise * j
        i_end = math.ceil((rise * j + th) / RS)
        y_end = RY0 + i_end + 0.5
        if hw <= 1.25:
            B.bx(tel, "ridge", -hw - 0.3, hw + 0.3, RY0 - 0.2, y_end, zj, zj + th + 0.3, j=0.02)
            B.bx(tel, "pl1", -0.7, 0.7, JY, y_end - 0.6, EZ - 0.05, zj + 0.4, j=0.02)
            B.bx(tel, "iron", -0.2, 0.2, RY0 - 0.1, RY0 + 0.3, zj + th + 0.2, zj + th + 2.2, j=0.01)
            B.bx(tel, "p_gold", -0.45, 0.45, RY0 - 0.25, RY0 + 0.45, zj + th + 2.1, zj + th + 2.8, j=0.01)
            break
        for sgn in (-1, 1):
            a, b = sorted((sgn * hw, sgn * (hw - 1.6)))
            B.bx(tel, ("sl1", "sl2", "sl3")[rng.randrange(3)], a, b, RY0, y_end, zj, zj + th, j=0.02)
        B.bx(tel, "tim", -hw - 0.1, -hw + 1.7, RY0 - 0.25, RY0 + 0.1, zj - 0.2, zj + 0.6, j=0.02)
        B.bx(tel, "tim", hw - 1.7, hw + 0.1, RY0 - 0.25, RY0 + 0.1, zj - 0.2, zj + 0.6, j=0.02)
        if zj + 0.4 > EZ + 0.05:  # miolo macico (tira sob a fiada)
            for sgn in (-1, 1):
                a, b = sorted((sgn * (hw - 0.5), sgn * (hw - 1.5)))
                B.bx(tel, "pl1", a, b, JY, y_end - 0.6, EZ - 0.05, zj + 0.4, j=0.02)
        j += 1
    # letreiro LOJA: tabua escura, moldura dourada e letras creme; oculo roxo em cima
    fp = JY
    B.fb(tel, "brass", "-y", fp, -4.6, 4.6, -0.06, 0.25, EZ + 0.05, EZ + 3.75)
    B.fb(tel, "tim", "-y", fp, -4.4, 4.4, 0.2, 0.45, EZ + 0.25, EZ + 3.55)
    va.text(B, tel, "pl3", "-y", fp - 0.45, 0.0, EZ + 0.65, "LOJA", 0.5, -0.06, 0.12)
    zo = EZ + 5.0
    B.fb(tel, "st_l", "-y", fp, -1.3, 1.3, -0.06, 0.3, zo, zo + 2.6)
    B.fb(tel, "st_l", "-y", fp, -1.8, 1.8, -0.06, 0.3, zo + 0.5, zo + 2.1)
    B.fb(tel, "p_purple", "-y", fp, -0.8, 0.8, 0.25, 0.35, zo + 0.35, zo + 2.25, j=0.01)
    B.fb(tel, "p_purple", "-y", fp, -1.3, 1.3, 0.25, 0.35, zo + 0.8, zo + 1.8, j=0.01)
    B.fb(tel, "tim2", "-y", fp, -0.1, 0.1, 0.3, 0.42, zo + 0.35, zo + 2.25, j=0.01)
    B.fb(tel, "tim2", "-y", fp, -1.3, 1.3, 0.3, 0.42, zo + 1.2, zo + 1.4, j=0.01)
    for u in (-3.2, 3.2):  # luminarias do letreiro
        B.fb(tel, "iron", "-y", fp, u - 0.1, u + 0.1, 0.4, 1.2, EZ + 3.9, EZ + 4.1, j=0.01)
        B.fb(tel, "lamp", "-y", fp, u - 0.3, u + 0.3, 0.9, 1.3, EZ + 3.6, EZ + 3.95, j=0.01)
        B.light(f"Letreiro_{'E' if u < 0 else 'D'}", "SpotLight", (u, fp - 1.1, EZ + 3.6), color="#FFD9A0",
                brightness=1.6, rng=10, face="Bottom", angle=70, night_only=True)


# ============================================================================= praca de pedra e entorno
def plaza(B):
    cal = B.part(PFX + "Calcada")
    rng = B.rng
    xa, xb, ya, yb = -36.0, 30.0, -11.0, Y0 - 0.1
    tx, ty, tr = TWR
    B.ex(cal, "conc_d", xa, xb, ya, Y0, -0.45, -0.05)
    y, k = ya + 0.1, 0
    while y < yb - 0.3:
        y1 = min(y + 0.9, yb)
        x = xa + 0.1 + (0.0 if k % 2 == 0 else -0.7)
        while x < xb - 0.1:
            x1 = min(x + rng.uniform(1.2, 2.2), xb - 0.1)
            x0 = max(x, xa + 0.1)
            inside = abs((x0 + x1) / 2 - tx) < tr * 0.9 and abs((y + y1) / 2 - ty) < tr * 0.9
            if x1 - x0 > 0.3 and not inside:
                h = rng.choice((0.25, 0.28, 0.31))
                B.ex(cal, ("cb1", "cb2", "cb3")[rng.randrange(3)], x0, x1 - 0.1, y, y1 - 0.1, -0.1, h)
            x = x1
        y += 1.0
        k += 1
    B.ex(cal, "st_d", xa - 0.6, xb + 0.6, ya - 0.6, ya, -0.3, 0.4)  # meio-fio
    B.ex(cal, "st_d", xa - 0.6, xa, ya, Y0, -0.3, 0.4)
    B.ex(cal, "st_d", xb, xb + 0.6, ya, Y0, -0.3, 0.4)
    B.bx(cal, "st_l", DOOR[0] - 1.0, DOOR[1] + 1.0, Y0 - 1.8, Y0 + 0.05, 0.2, 0.75, j=0.02)  # degrau
    coll("Calcada", xa - 0.6, xb + 0.6, ya - 0.6, Y0, -1.0, 0.3)
    coll("Degrau", DOOR[0] - 1.0, DOOR[1] + 1.0, Y0 - 1.8, Y0, 0.0, 0.75)
    deco = B.part(PFX + "Entorno")
    # postes de lampiao
    for name, x, y in (("Poste_E", -19.0, -8.6), ("Poste_D", 26.5, -8.6)):
        B.bx(deco, "iron", x - 0.7, x + 0.7, y - 0.7, y + 0.7, 0.25, 0.9, j=0.02)
        B.bx(deco, "iron", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 0.85, 2.0, j=0.02)
        B.bx(deco, "iron", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 1.9, 10.4, j=0.02)
        for zz in (4.0, 8.0):
            B.bx(deco, "iron", x - 0.32, x + 0.32, y - 0.32, y + 0.32, zz, zz + 0.3, j=0.01)
        lantern(B, deco, x, y, 10.3, name, s=1.3)
        coll(name, x - 0.7, x + 0.7, y - 0.7, y + 0.7, 0.0, 12.5)
    # banco de madeira e ferro
    bx0, by = 14.0, -7.0
    for k2 in range(3):
        B.bx(deco, ("wood_l", "wood_l2")[k2 % 2], bx0 - 3.0, bx0 + 3.0, by - 0.9 + k2 * 0.6, by - 0.4 + k2 * 0.6, 2.0,
             2.3, j=0.02)
    for k2 in range(2):
        B.bx(deco, "wood_l2", bx0 - 3.0, bx0 + 3.0, by + 1.0, by + 1.3, 2.9 + k2 * 0.7, 3.4 + k2 * 0.7, j=0.02)
    for xx in (bx0 - 2.4, bx0 + 2.4):
        B.bx(deco, "iron", xx - 0.15, xx + 0.15, by - 1.0, by - 0.6, 0.25, 2.05, j=0.02)
        B.bx(deco, "iron", xx - 0.15, xx + 0.15, by + 0.9, by + 1.35, 0.25, 4.3, j=0.02)
        B.bx(deco, "iron", xx - 0.15, xx + 0.15, by - 1.0, by + 1.3, 1.85, 2.05, j=0.02)
    coll("Banco", bx0 - 3.0, bx0 + 3.0, by - 1.0, by + 1.35, 0.0, 2.3)
    # meio-barris com flores nos dois lados da porta
    for sgn in (-1, 1):
        x, y = sgn * 5.6, -1.8
        barrel(B, deco, x, y, 0.25, h=1.4, r=1.1, top="soil")
        for i, (dx, dy) in enumerate(((0.0, 0.0), (-0.5, 0.4), (0.5, -0.3), (0.3, 0.5))):
            kk = ("leaf1", "leaf2", "leaf3")[i % 3]
            B.bx(deco, kk, x + dx - 0.45, x + dx + 0.45, y + dy - 0.45, y + dy + 0.45, 1.6, 2.6 + i * 0.2, j=0.02)
        for i, (dx, dy) in enumerate(((-0.4, -0.5), (0.5, 0.2), (0.0, 0.6), (-0.6, 0.3))):
            B.bx(deco, ("fl_red", "fl_yel", "fl_wht", "p_pink")[i], x + dx - 0.2, x + dx + 0.2, y + dy - 0.2,
                 y + dy + 0.2, 2.3 + i * 0.12, 2.8 + i * 0.12, j=0.01)
        coll(f"Barril_{sgn}", x - 1.2, x + 1.2, y - 1.2, y + 1.2, 0.0, 1.7)
    # cavalete OFERTAS / EM BREVE
    x, y = -11.0, -4.0
    for xx in (x - 1.9, x + 1.9):
        B.bx(deco, "wood_d", xx - 0.15, xx + 0.15, y - 0.15, y + 0.15, 0.25, 3.6, j=0.02)
    B.bx(deco, "wood_d", x - 2.0, x + 2.0, y - 0.15, y + 0.15, 0.8, 3.4, j=0.02)
    B.bx(deco, "chalk", x - 1.8, x + 1.8, y - 0.22, y - 0.1, 0.95, 3.25, j=0.01)
    va.text(B, deco, "chalkw", "-y", y - 0.22, x, 2.3, "OFERTAS", 0.1, -0.04, 0.03)
    va.text(B, deco, "p_gold", "-y", y - 0.22, x, 1.4, "EM BREVE", 0.1, -0.04, 0.03)
    # placa pendurada (bandeira) com frasco: braco de ferro saindo da parede
    fac = B.part(PFX + "Fachada")
    sx = -5.4
    B.bx(fac, "iron", sx - 0.12, sx + 0.12, Y0 - 3.4, Y0 + 0.05, 10.3, 10.55, j=0.01)
    for i in range(4):  # mao-francesa em degraus
        B.bx(fac, "iron", sx - 0.1, sx + 0.1, Y0 - 0.4 - i * 0.6, Y0 + 0.05 - i * 0.6, 8.5 + i * 0.45, 9.1 + i * 0.45,
             j=0.01)
    for yy in (Y0 - 3.0, Y0 - 0.9):
        B.bx(fac, "iron", sx - 0.06, sx + 0.06, yy - 0.06, yy + 0.06, 9.9, 10.35, j=0.005)
    B.bx(fac, "tim", sx - 0.15, sx + 0.15, Y0 - 3.3, Y0 - 0.6, 7.0, 9.95, j=0.01)
    B.bx(fac, "brass", sx - 0.2, sx + 0.2, Y0 - 3.4, Y0 - 0.5, 6.9, 7.1, j=0.01)
    for face, fp in (("-x", sx - 0.15), ("+x", sx + 0.15)):
        B.fb(fac, "p_purple", face, fp, Y0 - 2.4, Y0 - 1.5, -0.05, 0.08, 7.9, 9.0, j=0.01)
        B.fb(fac, "glass", face, fp, Y0 - 2.15, Y0 - 1.75, -0.05, 0.08, 9.0, 9.6, j=0.01)
        B.fb(fac, "cork", face, fp, Y0 - 2.1, Y0 - 1.8, -0.05, 0.1, 9.55, 9.8, j=0.005)
        va.text(B, fac, "pl3", face, fp, Y0 - 1.95, 7.25, "LOJA", 0.13, -0.04, 0.06)
    # lanternas de parede ao lado da porta
    for sgn in (-1, 1):
        x = sgn * 4.7
        B.bx(fac, "iron", x - 0.12, x + 0.12, Y0 - 1.0, Y0 + 0.05, 8.25, 8.45, j=0.01)
        lantern(B, fac, x, Y0 - 0.95, 6.6, f"Lanterna_Porta_{'E' if sgn < 0 else 'D'}", s=0.9, hang=True)


# ============================================================================= interior: terreo
def ground_interior(B):
    piso = B.part(PFX + "Piso")
    ip = B.part(PFX + "Interior")
    rng = B.rng
    # lajotas de pedra irregulares
    y, k = Y0 + 1.0, 0
    while y < Y1 - 1.05:
        h = rng.choice((1.9, 2.4))
        y1 = min(y + h, Y1 - 1.0)
        x = X0 + 1.0 - (rng.uniform(0.3, 1.0) if k % 2 else 0.0)
        while x < X1 - 1.05:
            x1 = min(x + rng.uniform(1.8, 3.4), X1 - 1.0)
            x0 = max(x, X0 + 1.0)
            if x1 - x0 > 0.3:
                B.ex(piso, ("fl1", "fl2", "fl3")[rng.randrange(3)], x0 + 0.05, x1 - 0.05, y + 0.05, y1 - 0.05,
                     FZ - 0.3, FZ)
            x = x1
        y = y1
        k += 1
    B.ex(piso, "st_d", X0 + 1.03, X1 - 1.03, Y0 + 1.03, Y1 - 1.03, FZ - 0.45, FZ - 0.2)  # rejunte
    # tapete redondo no salao
    B.disc(piso, "rug2", 0.0, 15.0, 4.6, FZ - 0.04, FZ + 0.06)
    B.disc(piso, "rug", 0.0, 15.0, 4.2, FZ + 0.02, FZ + 0.1)
    B.disc(piso, "rug2", 0.0, 15.0, 1.4, FZ + 0.08, FZ + 0.13, j=0.01)
    # vigamento do teto: 2 madres sobre pilares + barrotes
    teto = B.part(PFX + "Teto")
    for yb in (13.0, 26.0):
        B.bx(teto, "tim", X0 + 1.0, X1 - 1.0, yb - 0.6, yb + 0.6, SL0 - 1.0, SL0 + 0.05, j=0.02)
        for xp in (-15.0, 15.0):
            B.bx(ip, "tim", xp - 0.6, xp + 0.6, yb - 0.6, yb + 0.6, FZ - 0.05, SL0 - 0.95, j=0.02)
            B.bx(ip, "st_l2", xp - 0.8, xp + 0.8, yb - 0.8, yb + 0.8, FZ - 0.05, FZ + 0.6, j=0.02)
            for i in range(4):  # maos-francesas em degraus
                for sgn in (-1, 1):
                    B.bx(ip, "tim2", xp + sgn * (0.5 + i * 0.5) - 0.35, xp + sgn * (0.5 + i * 0.5) + 0.35,
                         yb - 0.35, yb + 0.35, SL0 - 3.0 + i * 0.5, SL0 - 2.3 + i * 0.5, j=0.02)
            coll(f"Pilar_{int(xp)}_{int(yb)}", xp - 0.8, xp + 0.8, yb - 0.8, yb + 0.8, FZ, SL0)
    x = X0 + 2.5
    while x < X1 - 1.5:
        for y0, y1 in ((Y0 + 1.0, 12.4), (13.6, 25.4), (26.6, Y1 - 1.0)):
            if OPEN[0] - 0.5 < x and y1 > OPEN[2] and y0 < OPEN[3]:
                continue
            B.bx(teto, "tim2", x - 0.3, x + 0.3, y0, y1, SL0 - 0.55, SL0 + 0.05, j=0.02)
        x += 3.0
    # rodape escuro e montantes de madeira nas paredes internas
    for face, fp, u0, u1, cuts in (("+y", Y0 + 1, X0 + 1, X1 - 1, [(DOOR[0] - 0.2, DOOR[1] + 0.2)]),
                                   ("-y", Y1 - 1, X0 + 1, X1 - 1, []),
                                   ("+x", X0 + 1, Y0 + 1, Y1 - 1, [(SVC_DOOR[0], SVC_DOOR[1])]),
                                   ("-x", X1 - 1, Y0 + 1, STEP_Y0, [])):
        for a, b in va.sub_intervals([(u0 + 0.1, u1 - 0.1)], cuts):
            B.fb(ip, "tim", face, fp, a, b, -0.06, 0.2, FZ - 0.05, FZ + 0.7, j=0.02)
    for face, fp, us in (("+x", X0 + 1, (7.0, 17.0, 27.0)), ("-y", Y1 - 1, (-22.0, 22.0)),
                         ("+y", Y0 + 1, (-19.0, 19.0))):
        for u in us:
            B.fb(ip, "tim", face, fp, u - 0.45, u + 0.45, -0.06, 0.3, FZ + 0.6, SL0 + 0.02, j=0.02)
    # porta: folhas roxas abertas para dentro com ferragens
    for sgn in (-1, 1):
        x0, x1 = sorted((sgn * 3.25, sgn * 3.55))
        B.bx(ip, "purple", x0, x1, Y0 + 1.0, Y0 + 4.2, FZ, FZ + 7.5, j=0.02)
        for zz in (FZ + 1.4, FZ + 6.0):
            B.bx(ip, "iron", x0 - 0.05, x1 + 0.05, Y0 + 1.0, Y0 + 3.6, zz, zz + 0.3, j=0.01)
        B.bx(ip, "brass", x0 - 0.08, x1 + 0.08, Y0 + 3.6, Y0 + 3.9, FZ + 3.6, FZ + 4.2, j=0.01)
    # caixilho roxo do vao da porta
    for sgn in (-1, 1):
        x0, x1 = sorted((sgn * 3.2, sgn * 2.95))
        B.bx(ip, "purple_d", x0, x1, Y0 - 0.05, Y0 + 1.05, FZ - 0.05, FZ + 7.65, j=0.02)
    apothecary(B)
    displays(B)
    stairs(B)
    ground_decor(B)


def apothecary(B):
    """Balcao de boticario com gavetinhas + armario de gavetas/prateleiras com escada de biblioteca."""
    bal = B.part(PFX + "Balcao")
    rng = B.rng
    cy0, cy1, ct = 29.2, 31.6, FZ + 3.3
    xa, xb = -11.0, 11.0
    B.bx(bal, "tim2", xa, xb, cy0 + 0.2, cy1, FZ - 0.05, ct - 0.35, j=0.02)
    B.bx(bal, "tim", xa - 0.1, xb + 0.1, cy0 + 0.1, cy1 + 0.05, FZ - 0.05, FZ + 0.5, j=0.02)
    # gavetinhas na frente (3 fileiras), puxadores de latao
    rows = ((FZ + 0.6, FZ + 1.35), (FZ + 1.45, FZ + 2.2), (FZ + 2.3, FZ + 2.9))
    x = xa + 0.15
    while x < xb - 1.0:
        x1 = min(x + 1.55, xb - 0.15)
        for z0, z1 in rows:
            B.ex(bal, rng.choice(("wood_l", "wood_l2")), x + 0.05, x1 - 0.05, cy0 + 0.05, cy0 + 0.25, z0, z1)
            B.bx(bal, "brass", (x + x1) / 2 - 0.2, (x + x1) / 2 + 0.2, cy0 - 0.08, cy0 + 0.1, (z0 + z1) / 2 - 0.08,
                 (z0 + z1) / 2 + 0.08, j=0.005)
        x = x1
    B.bx(bal, "tim", xa - 0.3, xb + 0.3, cy0 - 0.35, cy1 + 0.15, ct - 0.4, ct, j=0.02)  # tampo
    B.bx(bal, "felt", -3.5, 3.5, cy0 + 0.2, cy1 - 0.2, ct - 0.05, ct + 0.05, j=0.01)  # pano roxo
    # placa POCOES pendurada na frente do tampo
    B.bx(bal, "purple", -3.6, 3.6, cy0 - 0.5, cy0 - 0.3, FZ + 0.9, ct - 0.35, j=0.01)
    B.bx(bal, "brass", -3.75, 3.75, cy0 - 0.45, cy0 - 0.25, FZ + 0.8, ct - 0.3, j=0.01)
    va.text(B, bal, "p_gold", "-y", cy0 - 0.5, 0.0, FZ + 1.4, "POCOES", 0.2, -0.06, 0.06)
    # caixa registradora de latao, balanca, pilao, livro-caixa, vela
    B.bx(bal, "brass", 6.0, 8.2, cy0 + 0.5, cy1 - 0.3, ct - 0.05, ct + 0.9, j=0.02)
    B.bx(bal, "brass", 6.2, 8.0, cy0 + 0.3, cy0 + 1.1, ct + 0.85, ct + 1.3, j=0.02)
    B.bx(bal, "pl3", 6.5, 7.7, cy0 + 0.25, cy0 + 0.6, ct + 0.3, ct + 0.7, j=0.01)
    B.bx(bal, "brass", -8.5, -6.5, cy0 + 0.5, cy0 + 2.0, ct - 0.05, ct + 0.2, j=0.02)
    B.bx(bal, "brass", -7.6, -7.4, cy0 + 1.1, cy0 + 1.3, ct + 0.15, ct + 1.6, j=0.01)
    B.bx(bal, "brass", -8.8, -6.2, cy0 + 1.1, cy0 + 1.3, ct + 1.5, ct + 1.7, j=0.01)
    for xx in (-8.6, -6.4):
        B.bx(bal, "brass", xx - 0.4, xx + 0.4, cy0 + 0.8, cy0 + 1.6, ct + 0.6, ct + 0.75, j=0.01)
        B.bx(bal, "brass", xx - 0.03, xx + 0.03, cy0 + 1.17, cy0 + 1.23, ct + 0.7, ct + 1.55, j=0.005)
    B.disc(bal, "st_l", -4.6, cy0 + 1.2, 0.5, ct - 0.05, ct + 0.6, j=0.01)
    B.bx(bal, "wood_d", -4.5, -4.3, cy0 + 1.1, cy0 + 1.3, ct + 0.3, ct + 1.3, j=0.005)
    B.bx(bal, "paper", 2.2, 4.4, cy0 + 0.6, cy0 + 2.0, ct - 0.05, ct + 0.15, j=0.01)
    B.bx(bal, "tim2", 3.25, 3.35, cy0 + 0.55, cy0 + 2.05, ct + 0.1, ct + 0.2, j=0.005)
    for i, xx in enumerate((-2.6, -1.4, 0.6, 1.6)):
        L.bottle(B, bal, xx, cy0 + 0.9, ct, L.POTIONS[i % len(L.POTIONS)], s=1.0, tall=(i % 2 == 0))
    coll("BalcaoPocoes", xa - 0.3, xb + 0.3, cy0 - 0.5, cy1 + 0.15, FZ, ct)
    # armario dos fundos: gavetas embaixo, prateleiras com frascos em cima, cornija com POCOES
    sy0, sy1 = 36.2, Y1 - 1.0
    sa, sb = -13.0, 13.0
    B.bx(bal, "tim2", sa, sb, sy0, sy1 + 0.05, FZ - 0.05, FZ + 3.2, j=0.02)
    x = sa + 0.15
    while x < sb - 0.5:
        x1 = min(x + 1.3, sb - 0.15)
        for z0 in (FZ + 0.5, FZ + 1.35, FZ + 2.2):
            B.ex(bal, rng.choice(("wood_l", "wood_l2", "pk3")), x + 0.05, x1 - 0.05, sy0 - 0.15, sy0 + 0.05, z0,
                 z0 + 0.75)
            B.bx(bal, "brass", (x + x1) / 2 - 0.15, (x + x1) / 2 + 0.15, sy0 - 0.25, sy0 - 0.05, z0 + 0.3, z0 + 0.45,
                 j=0.005)
        x = x1
    B.bx(bal, "tim", sa - 0.2, sb + 0.2, sy0 - 0.4, sy1 + 0.05, FZ + 3.15, FZ + 3.45, j=0.02)
    for x in (sa, -4.4, 4.4, sb):
        B.bx(bal, "tim", x - 0.3, x + 0.3, sy0 + 0.4, sy1 + 0.05, FZ + 3.4, FZ + 10.6, j=0.02)
    B.bx(bal, "tim2", sa, sb, sy1 - 0.3, sy1 + 0.04, FZ + 3.4, FZ + 10.6, j=0.02)
    for z in (FZ + 5.6, FZ + 7.8):
        B.bx(bal, "wood_l2", sa + 0.1, sb - 0.1, sy0 + 0.4, sy1, z - 0.22, z, j=0.02)
    for z in (FZ + 3.45, FZ + 5.6, FZ + 7.8):
        x = sa + 0.9
        while x < sb - 0.6:
            if all(abs(x - c) > 0.75 for c in (-4.4, 4.4)):
                L.bottle(B, bal, x, (sy0 + 0.4 + sy1) / 2, z, L.POTIONS[rng.randrange(len(L.POTIONS))],
                         s=rng.uniform(0.85, 1.1), tall=rng.random() < 0.35)
            x += rng.uniform(1.05, 1.4)
    B.bx(bal, "tim", sa - 0.5, sb + 0.5, sy0 - 0.1, sy1 + 0.05, FZ + 10.5, FZ + 11.0, j=0.02)
    B.bx(bal, "purple", -5.0, 5.0, sy0 - 0.35, sy0 - 0.1, FZ + 9.0, FZ + 10.5, j=0.01)
    va.text(B, bal, "p_gold", "-y", sy0 - 0.35, 0.0, FZ + 9.3, "POCOES", 0.18, -0.06, 0.06)
    # escada de biblioteca em trilho de latao
    B.bx(bal, "brass", sa + 0.2, sb - 0.2, sy0 - 0.15, sy0 + 0.1, FZ + 9.4, FZ + 9.6, j=0.01)
    lx = 8.0
    for i in range(10):
        yy = sy0 - 1.6 + i * 0.16
        zz = FZ + i * 0.95
        for dx in (-0.8, 0.8):
            B.bx(bal, "wood_d", lx + dx - 0.12, lx + dx + 0.12, yy - 0.15, yy + 0.15, zz - 0.05, zz + 1.0, j=0.01)
        if i > 0:
            B.bx(bal, "wood_d2", lx - 0.75, lx + 0.75, yy - 0.08, yy + 0.08, zz, zz + 0.12, j=0.01)
    coll("ArmarioPocoes", sa - 0.5, sb + 0.5, sy0 - 1.8, Y1, FZ, FZ + 11.0)
    # caldeirao borbulhante
    cx, cy = 15.0, 33.5
    B.disc(bal, "iron", cx, cy, 1.6, FZ + 0.4, FZ + 2.4)
    B.disc(bal, "iron", cx, cy, 1.8, FZ + 2.3, FZ + 2.6)
    B.disc(bal, "p_green", cx, cy, 1.45, FZ + 2.4, FZ + 2.7)
    for dx, dy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        B.bx(bal, "iron", cx + dx - 0.25, cx + dx + 0.25, cy + dy - 0.25, cy + dy + 0.25, FZ - 0.05, FZ + 0.5, j=0.01)
    for dx, dy, dz in ((0.3, -0.2, 2.85), (0.1, 0.0, 3.15), (-0.1, 0.2, 3.45)):
        B.bx(bal, "p_green", cx + dx - 0.18, cx + dx + 0.18, cy + dy - 0.18, cy + dy + 0.18, FZ + dz - 0.18,
             FZ + dz + 0.18, j=0.01)
    B.light("Caldeirao", "PointLight", (cx, cy, FZ + 3.2), color="#7CFF8A", brightness=0.9, rng=9)
    coll("Caldeirao", cx - 1.8, cx + 1.8, cy - 1.8, cy + 1.8, FZ, FZ + 2.6)


def displays(B):
    """Dois expositores redondos em degraus com frascos + canto OFERTAS (em breve) na parede oeste."""
    st = B.part(PFX + "Setores")
    rng = B.rng
    for gx in (-9.0, 9.0):
        gy = 17.0
        tiers = ((2.6, FZ - 0.05, FZ + 1.2), (1.9, FZ + 1.1, FZ + 2.2), (1.2, FZ + 2.1, FZ + 3.1))
        for i, (r, z0, z1) in enumerate(tiers):
            B.disc(st, ("tim2", "tim", "tim2")[i], gx, gy, r, z0, z1)
            B.disc(st, "brass", gx, gy, r + 0.08, z1 - 0.12, z1 + 0.02, j=0.01)
        for i, (r, z0, z1) in enumerate(tiers):
            n = (8, 6, 0)[i]
            for k in range(n):
                a = 2 * math.pi * k / max(n, 1) + 0.3
                rr = (r + (tiers[i + 1][0] if i < 2 else 0)) / 2
                L.bottle(B, st, gx + rr * math.cos(a), gy + rr * math.sin(a), z1,
                         L.POTIONS[(k + i) % len(L.POTIONS)], s=0.85, tall=k % 2 == 0)
        L.bottle(B, st, gx, gy, FZ + 3.1, "p_gold" if gx < 0 else "p_purple", s=1.6, tall=True)
        coll(f"Expositor_{int(gx)}", gx - 2.6, gx + 2.6, gy - 2.6, gy + 2.6, FZ, FZ + 3.1)
    # canto OFERTAS: pilha de caixotes com etiquetas + mesa + placa
    xw = X0 + 1.0
    crate(B, st, xw + 0.4, 6.0, FZ, w=2.6, d=2.6, h=2.2)
    crate(B, st, xw + 0.6, 6.2, FZ + 2.2, w=2.2, d=2.2, h=1.8, key="wood_l")
    crate(B, st, xw + 0.4, 9.2, FZ, w=2.6, d=2.4, h=1.6)
    barrel(B, st, xw + 2.0, 13.0, FZ, h=2.4)
    B.bx(st, "tim", xw + 0.1, xw + 3.4, 16.0, 23.0, FZ + 2.8, FZ + 3.2, j=0.02)
    for yy in (16.4, 22.6):
        for xx in (xw + 0.5, xw + 3.0):
            B.bx(st, "tim2", xx - 0.2, xx + 0.2, yy - 0.2, yy + 0.2, FZ - 0.05, FZ + 2.85, j=0.02)
    for i, yy in enumerate((17.0, 18.6, 20.2, 21.8)):
        c = ("cl_r", "cl_b", "cl_g", "cl_y")[i]
        B.bx(st, c, xw + 0.6, xw + 2.4, yy - 0.6, yy + 0.6, FZ + 3.15, FZ + 3.15 + 0.5 + 0.2 * (i % 2), j=0.01)
        B.bx(st, "rug2", xw + 1.3, xw + 1.7, yy - 0.62, yy + 0.62, FZ + 3.15, FZ + 3.75 + 0.2 * (i % 2), j=0.01)
    L.sign_board(B, st, "+x", xw, 19.5, FZ + 6.4)
    B.fb(st, "purple", "+x", xw, 16.2, 22.8, -0.06, 0.25, FZ + 8.2, FZ + 10.0)
    va.text(B, st, "p_gold", "+x", xw + 0.25, 19.5, FZ + 8.55, "OFERTAS", 0.2, -0.06, 0.06)
    coll("Ofertas", xw, xw + 3.4, 5.9, 23.0, FZ, FZ + 3.2)


def stairs(B):
    esc = B.part(PFX + "Escada")
    for i in range(1, STEP_N):  # o 14o degrau e o proprio piso do 2o andar
        y0 = STEP_Y0 + (i - 1) * STEP_T
        y1 = y0 + STEP_T
        top = FZ + i * STEP_R
        B.ex(esc, "tim2", STX0, STX1 - 0.02, y0, y1, FZ - 0.25, top - 0.2)
        B.ex(esc, ("pk1", "pk3")[i % 2], STX0 - 0.1, STX1 - 0.04, y0 - 0.12, y1, top - 0.2, top)
        coll(f"Degrau_{i:02d}", STX0, STX1, y0, y1, FZ, top)
        # banzo (tabua lateral) em degraus + corrimao
        B.bx(esc, "tim", STX0 - 0.3, STX0 + 0.05, y0 - 0.1, y1 + 0.1, top - 1.3, top - 0.1, j=0.02)
        B.bx(esc, "tim", STX0 - 0.25, STX0 + 0.05, y0 - 0.05, y1 + 0.05, top + 2.75, top + 3.0, j=0.02)
        if i % 3 == 1 or i == STEP_N - 1:
            B.bx(esc, "tim", STX0 - 0.3, STX0 + 0.1, y0 + 0.4, y0 + 0.8, top - 0.25, top + 3.05, j=0.02)
            B.bx(esc, "brass", STX0 - 0.35, STX0 + 0.15, y0 + 0.35, y0 + 0.85, top + 3.0, top + 3.2, j=0.01)
        for yy in (y0 + 0.1, y0 + 0.75):
            B.bx(esc, "tim2", STX0 - 0.2, STX0, yy, yy + 0.15, top - 0.05, top + 2.8, j=0.01)
    coll("CorrimaoEscada", STX0 - 0.35, STX0, STEP_Y0, OPEN[3], FZ, FZ + STEP_N * STEP_R + 3.0)
    # guarda-corpo do 2o andar em volta do vao
    gx = OPEN[0]
    for (a0, a1, b0, b1, along) in ((gx - 0.2, gx + 0.2, OPEN[2] - 0.4, OPEN[3], "y"),
                                    (gx - 0.2, OPEN[1], OPEN[2] - 0.4, OPEN[2], "x")):
        B.bx(esc, "tim", a0, a1, b0, b1, SL1 + 2.9, SL1 + 3.25, j=0.02)
        B.bx(esc, "tim2", a0, a1, b0, b1, SL1 - 0.05, SL1 + 0.3, j=0.02)
        if along == "y":
            u = b0
            while u < b1:
                B.bx(esc, "tim2", a0 + 0.05, a1 - 0.05, u, u + 0.18, SL1 + 0.25, SL1 + 2.95, j=0.01)
                u += 0.7
            for u in (b0, (b0 + b1) / 2, b1 - 0.5):
                B.bx(esc, "tim", a0 - 0.1, a1 + 0.1, u, u + 0.5, SL1 - 0.05, SL1 + 3.4, j=0.02)
        else:
            u = a0 + 0.6
            while u < a1:
                B.bx(esc, "tim2", u, u + 0.18, b0 + 0.05, b1 - 0.05, SL1 + 0.25, SL1 + 2.95, j=0.01)
                u += 0.7
            B.bx(esc, "tim", a1 - 0.5, a1 + 0.02, b0 - 0.1, b1 + 0.1, SL1 - 0.05, SL1 + 3.4, j=0.02)
    coll("GuardaCorpoY", gx - 0.25, gx + 0.25, OPEN[2] - 0.4, OPEN[3], SL1, SL1 + 3.4)
    coll("GuardaCorpoX", gx - 0.25, OPEN[1], OPEN[2] - 0.45, OPEN[2], SL1, SL1 + 3.4)


def ground_decor(B):
    dec = B.part(PFX + "Decoracao")
    il = B.part(PFX + "Iluminacao")
    # lustres de ferro em anel com velas
    for i, (x, y) in enumerate(((0.0, 8.0), (0.0, 20.0))):
        zr = SL0 - 3.6
        B.bx(il, "iron", x - 0.08, x + 0.08, y - 0.08, y + 0.08, zr + 0.2, SL0 + 0.05, j=0.005)
        B.bx(il, "iron", x - 1.6, x + 1.6, y - 0.06, y + 0.06, zr + 0.9, zr + 1.0, j=0.005)  # raios
        B.bx(il, "iron", x - 0.06, x + 0.06, y - 1.6, y + 1.6, zr + 0.88, zr + 1.02, j=0.005)
        for sx in (-1, 1):  # aro quadrado
            B.bx(il, "iron", x + sx * 1.6 - 0.15, x + sx * 1.6 + 0.15, y - 1.75, y + 1.75, zr, zr + 0.2, j=0.01)
            B.bx(il, "iron", x - 1.75, x + 1.75, y + sx * 1.6 - 0.15, y + sx * 1.6 + 0.15, zr - 0.02, zr + 0.18,
                 j=0.01)
            B.bx(il, "iron", x + sx * 1.6 - 0.05, x + sx * 1.6 + 0.05, y - 0.05, y + 0.05, zr + 0.15, zr + 0.95,
                 j=0.005)
        for dx, dy in ((-1.6, -1.6), (1.6, -1.6), (-1.6, 1.6), (1.6, 1.6), (0, -1.6), (0, 1.6), (-1.6, 0), (1.6, 0)):
            B.bx(il, "cream", x + dx - 0.12, x + dx + 0.12, y + dy - 0.12, y + dy + 0.12, zr + 0.15, zr + 0.6, j=0.005)
            B.bx(il, "lamp", x + dx - 0.07, x + dx + 0.07, y + dy - 0.07, y + dy + 0.07, zr + 0.55, zr + 0.85,
                 j=0.005)
        B.light(f"Lustre_{i}", "PointLight", (x, y, zr - 0.5), color="#FFC98A", brightness=1.5, rng=22)
    # lanternas sobre o balcao (pendem da madre)
    for i, x in enumerate((-6.0, 6.0)):
        y = 26.0
        B.bx(il, "iron", x - 0.06, x + 0.06, y - 0.06, y + 0.06, SL0 - 3.2, SL0 - 0.95, j=0.005)
        lantern(B, il, x, y, SL0 - 5.0, f"Lanterna_Balcao_{i}", s=1.0, night=False, hang=True)
    # arandelas nas paredes
    for i, (face, fp, u) in enumerate((("+x", X0 + 1, 12.0), ("+x", X0 + 1, 26.0), ("-y", Y1 - 1, -18.5),
                                       ("-y", Y1 - 1, 18.5))):
        B.fb(il, "iron", face, fp, u - 0.3, u + 0.3, -0.06, 0.2, FZ + 6.0, FZ + 7.0, j=0.01)
        B.fb(il, "iron", face, fp, u - 0.1, u + 0.1, 0.1, 0.9, FZ + 6.3, FZ + 6.5, j=0.005)
        B.fb(il, "cream", face, fp, u - 0.15, u + 0.15, 0.5, 0.8, FZ + 6.45, FZ + 7.0, j=0.005)
        B.fb(il, "lamp", face, fp, u - 0.08, u + 0.08, 0.57, 0.73, FZ + 6.95, FZ + 7.3, j=0.005)
        c = (fp + 1.0 if face == "+x" else fp - 1.0)
        pos = (c, u, FZ + 7.0) if face == "+x" else (u, c, FZ + 7.0)
        B.light(f"Arandela_{i}", "PointLight", pos, color="#FFC27A", brightness=0.8, rng=10)
    # quadros de frascos e relogio
    for i, x in enumerate((-21.5, 21.5)):
        B.fb(dec, "tim", "-y", Y1 - 1, x - 1.8, x + 1.8, -0.06, 0.2, 7.4, 10.6, j=0.01)
        B.fb(dec, "paper", "-y", Y1 - 1, x - 1.5, x + 1.5, 0.1, 0.25, 7.7, 10.3, j=0.01)
        B.fb(dec, ("p_red", "p_blue")[i], "-y", Y1 - 1, x - 0.5, x + 0.5, 0.2, 0.3, 8.1, 9.3, j=0.005)
        B.fb(dec, "glass", "-y", Y1 - 1, x - 0.2, x + 0.2, 0.2, 0.3, 9.25, 10.0, j=0.005)
    B.fb(dec, "brass", "+y", Y0 + 1, 21.4, 23.0, -0.06, 0.2, 10.2, 11.4, j=0.01)
    B.fb(dec, "cream", "+y", Y0 + 1, 21.6, 22.8, 0.1, 0.26, 10.35, 11.25, j=0.01)
    B.fb(dec, "black", "+y", Y0 + 1, 22.15, 22.25, 0.2, 0.3, 10.7, 11.15, j=0.005)
    # vasos dentro, cestas de compra
    for sgn in (-1, 1):
        L.planter(B, dec, sgn * 7.0, 3.0, FZ)
        coll(f"Vaso_In_{sgn}", sgn * 7.0 - 1.1, sgn * 7.0 + 1.1, 1.9, 4.1, FZ, FZ + 2.2)
    for k in range(3):
        z = FZ + k * 0.5
        B.bx(dec, "purple", 4.2, 5.9, 5.6, 7.0, z - 0.02, z + 0.55, j=0.01)
        B.bx(dec, "purple_d", 4.3, 5.8, 5.7, 6.9, z + 0.5, z + 0.6, j=0.01)


# ============================================================================= interior: 2o andar
def upper_interior(B):
    p2 = B.part(PFX + "Piso2")
    a2 = B.part(PFX + "Andar2")
    rng = B.rng
    # assoalho de tabuas largas (correm em x), comprimentos variados
    y = JY + 1.0
    while y < Y1 - 1.05:
        y1 = min(y + 1.0, Y1 - 1.0)
        x = X0 + 1.0 - rng.uniform(0.0, 3.0)
        while x < X1 - 1.05:
            x1 = min(x + rng.uniform(4.0, 9.0), X1 - 1.0)
            x0 = max(x, X0 + 1.0)
            for c0, c1 in va.sub_intervals([(x0, x1)], [(OPEN[0], OPEN[1] + 1)] if (y1 > OPEN[2] and y < OPEN[3])
                                           else []):
                if c1 - c0 > 0.3:
                    B.ex(p2, ("pk1", "pk2", "pk3")[rng.randrange(3)], c0 + 0.04, c1 - 0.04, y + 0.05, y1 - 0.05,
                         SL1 - 0.06, SL1 + 0.06)
            x = x1
        y = y1
    # vigas do forro (correm em y) e montantes nas paredes
    x = X0 + 3.0
    while x < X1 - 1.5:
        B.bx(B.part(PFX + "Teto2"), "tim", x - 0.45, x + 0.45, JY + 1.0, Y1 - 1.0, C2 - 0.7, C2 + 0.05, j=0.02)
        x += 5.0
    for face, fp, us in (("+x", X0 + 1, (4.0, 13.0, 24.0, 35.0)), ("-x", X1 - 1, (12.0, 26.0, 36.0)),
                         ("-y", Y1 - 1, (-20.0, -6.0, 6.0, 20.0)), ("+y", JY + 1, (-21.0, -14.0, 14.0, 21.0))):
        for u in us:
            B.fb(a2, "tim", face, fp, u - 0.4, u + 0.4, -0.06, 0.3, SL1 - 0.05, C2 + 0.02, j=0.02)
        for a, b in ((X0 + 1.1, X1 - 1.1),) if face in ("-y", "+y") else ((JY + 1.1, Y1 - 1.1),):
            B.fb(a2, "tim", face, fp, a, b, -0.06, 0.18, SL1 - 0.05, SL1 + 0.55, j=0.02)
    weapons(B, a2)
    visuals(B, a2)
    extras2(B, a2)
    il = B.part(PFX + "Iluminacao")
    for i, (x, y) in enumerate(((-13.0, 9.0), (-13.0, 28.0), (8.0, 9.0), (6.0, 30.0))):
        B.bx(il, "iron", x - 0.06, x + 0.06, y - 0.06, y + 0.06, C2 - 2.6, C2 + 0.05, j=0.005)
        lantern(B, il, x, y, C2 - 4.4, f"Lanterna_A2_{i}", s=1.1, night=False, hang=True)


def weapons(B, p):
    """Setor ARMAS (oeste): painel com espadas e escudos, armadura num cavalete, barril de lancas, mesa de adagas."""
    xw = X0 + 1.0
    ya, yb = 8.0, 30.0
    B.fb(p, "tim2", "+x", xw, ya, yb, -0.06, 0.25, SL1 + 1.0, SL1 + 8.0)
    B.fb(p, "tim", "+x", xw, ya - 0.2, yb + 0.2, -0.06, 0.35, SL1 + 0.9, SL1 + 1.2)
    B.fb(p, "tim", "+x", xw, ya - 0.2, yb + 0.2, -0.06, 0.35, SL1 + 7.9, SL1 + 8.2)
    fp = xw + 0.25
    blades = ("steel", "steel", "brass", "steel", "steel", "steel")
    for i, y in enumerate((10.5, 13.0, 15.5, 22.5, 25.0, 27.5)):
        z0 = SL1 + 1.6
        B.fb(p, "brass", "+x", fp, y - 0.25, y + 0.25, -0.05, 0.25, z0, z0 + 0.3, j=0.01)  # pomo
        B.fb(p, "wood_d", "+x", fp, y - 0.15, y + 0.15, -0.05, 0.22, z0 + 0.25, z0 + 1.3, j=0.01)  # empunhadura
        B.fb(p, "brass", "+x", fp, y - 0.8, y + 0.8, -0.05, 0.3, z0 + 1.25, z0 + 1.55, j=0.01)  # guarda
        B.fb(p, blades[i], "+x", fp, y - 0.22, y + 0.22, -0.05, 0.18, z0 + 1.5, z0 + 5.4, j=0.01)  # lamina
        B.fb(p, blades[i], "+x", fp, y - 0.1, y + 0.1, -0.05, 0.18, z0 + 5.35, z0 + 5.8, j=0.01)  # ponta
        B.fb(p, "iron", "+x", fp, y - 0.35, y + 0.35, -0.05, 0.12, z0 + 1.6, z0 + 1.8, j=0.005)  # suporte
    for i, y in enumerate((19.0,)):
        zc = SL1 + 4.6
        for (du, dz) in ((1.6, 0.95), (0.95, 1.6)):
            B.fb(p, "purple", "+x", fp, y - du, y + du, -0.05, 0.25, zc - dz, zc + dz, j=0.01)
        for (du, dz) in ((1.75, 0.7), (0.7, 1.75)):
            B.fb(p, "brass", "+x", fp, y - du, y + du, -0.05, 0.18, zc - dz, zc + dz, j=0.01)
        B.fb(p, "p_gold", "+x", fp, y - 0.45, y + 0.45, 0.2, 0.4, zc - 0.45, zc + 0.45, j=0.01)
        B.fb(p, "brass", "+x", fp, y - 0.12, y + 0.12, 0.2, 0.32, zc - 1.5, zc + 1.5, j=0.005)
    coll("PainelArmas", xw, xw + 0.5, ya, yb, SL1, SL1 + 8.2)
    # armadura no cavalete
    cx, cy = -16.0, 33.5
    B.bx(p, "tim", cx - 1.2, cx + 1.2, cy - 1.2, cy + 1.2, SL1 - 0.05, SL1 + 0.4, j=0.02)
    B.bx(p, "tim2", cx - 0.2, cx + 0.2, cy - 0.2, cy + 0.2, SL1 + 0.35, SL1 + 2.6, j=0.01)
    for dx in (-0.55, 0.55):  # pernas (grevas)
        B.bx(p, "steel", cx + dx - 0.45, cx + dx + 0.45, cy - 0.45, cy + 0.45, SL1 + 0.4, SL1 + 2.6, j=0.01)
    B.bx(p, "steel", cx - 1.05, cx + 1.05, cy - 0.6, cy + 0.6, SL1 + 2.5, SL1 + 4.6, j=0.02)  # peitoral
    B.bx(p, "purple", cx - 1.1, cx + 1.1, cy - 0.65, cy + 0.65, SL1 + 2.5, SL1 + 2.85, j=0.01)  # cinto
    B.bx(p, "brass", cx - 0.2, cx + 0.2, cy - 0.7, cy - 0.55, SL1 + 2.55, SL1 + 2.8, j=0.005)
    for dx in (-1.35, 1.35):  # ombreiras e bracos
        B.bx(p, "steel", cx + dx - 0.45, cx + dx + 0.45, cy - 0.5, cy + 0.5, SL1 + 2.6, SL1 + 4.5, j=0.01)
        B.bx(p, "brass", cx + dx - 0.6, cx + dx + 0.6, cy - 0.65, cy + 0.65, SL1 + 4.2, SL1 + 4.7, j=0.01)
    B.bx(p, "steel", cx - 0.6, cx + 0.6, cy - 0.6, cy + 0.6, SL1 + 4.55, SL1 + 5.9, j=0.01)  # elmo
    B.bx(p, "black", cx - 0.45, cx + 0.45, cy - 0.65, cy - 0.5, SL1 + 5.1, SL1 + 5.3, j=0.005)  # viseira
    B.bx(p, "cl_r", cx - 0.12, cx + 0.12, cy - 0.5, cy + 0.6, SL1 + 5.85, SL1 + 6.6, j=0.005)  # penacho
    coll("Armadura", cx - 1.8, cx + 1.8, cy - 1.2, cy + 1.2, SL1, SL1 + 6.6)
    # barril de lancas e machado
    bx0, by0 = -21.5, 34.5
    barrel(B, p, bx0, by0, SL1, h=2.4, r=1.1)
    for i, (dx, dy, h) in enumerate(((-0.4, -0.3, 7.0), (0.4, 0.1, 6.4), (0.0, 0.5, 7.6), (-0.3, 0.4, 5.8))):
        B.bx(p, "wood_d", bx0 + dx - 0.12, bx0 + dx + 0.12, by0 + dy - 0.12, by0 + dy + 0.12, SL1 + 0.3, SL1 + h,
             j=0.01)
        B.bx(p, "steel", bx0 + dx - 0.22, bx0 + dx + 0.22, by0 + dy - 0.08, by0 + dy + 0.08, SL1 + h - 0.05,
             SL1 + h + 0.8, j=0.01)
    B.bx(p, "steel", bx0 + 0.5, bx0 + 1.4, by0 + 0.05, by0 + 0.17, SL1 + 5.6, SL1 + 6.4, j=0.01)
    coll("BarrilLancas", bx0 - 1.2, bx0 + 1.2, by0 - 1.2, by0 + 1.2, SL1, SL1 + 2.4)
    # mesa de adagas sob pano roxo
    tx0, tx1, ty0, ty1 = -14.0, -6.0, 14.0, 18.0
    B.bx(p, "tim", tx0, tx1, ty0, ty1, SL1 + 2.6, SL1 + 3.0, j=0.02)
    for xx in (tx0 + 0.4, tx1 - 0.4):
        for yy in (ty0 + 0.4, ty1 - 0.4):
            B.bx(p, "tim2", xx - 0.2, xx + 0.2, yy - 0.2, yy + 0.2, SL1 - 0.05, SL1 + 2.65, j=0.01)
    B.bx(p, "felt", tx0 + 0.3, tx1 - 0.3, ty0 - 0.05, ty1 + 0.05, SL1 + 2.3, SL1 + 3.05, j=0.01)
    for i, xx in enumerate((-12.6, -11.0, -9.4, -7.8)):
        B.bx(p, "steel", xx - 0.15, xx + 0.15, ty0 + 0.8, ty0 + 2.6, SL1 + 3.0, SL1 + 3.12, j=0.005)
        B.bx(p, "brass", xx - 0.4, xx + 0.4, ty0 + 2.55, ty0 + 2.7, SL1 + 3.0, SL1 + 3.14, j=0.005)
        B.bx(p, "wood_d", xx - 0.12, xx + 0.12, ty0 + 2.65, ty0 + 3.3, SL1 + 3.0, SL1 + 3.16, j=0.005)
    coll("MesaAdagas", tx0, tx1, ty0, ty1, SL1, SL1 + 3.0)
    # placas ARMAS + EM BREVE
    B.fb(p, "purple", "+x", xw, 15.6, 22.4, -0.06, 0.3, SL1 + 8.4, SL1 + 9.4)
    va.text(B, p, "p_gold", "+x", xw + 0.3, 19.0, SL1 + 8.55, "ARMAS", 0.15, -0.06, 0.06)
    L.sign_board(B, p, "+x", xw + 0.3, 19.0, SL1 + 1.3)
    L.sign_board(B, p, "-y", ty0, -10.0, SL1 + 3.9, standing=True)


def visuals(B, p):
    """Setor VISUAIS (leste/fundos): arara com camisas, 2 manequins, espelho, provador, chapeleiro."""
    # arara
    ax0, ax1, ay = 2.0, 12.0, 33.0
    for xx in (ax0, ax1):
        B.bx(p, "tim", xx - 0.8, xx + 0.8, ay - 0.6, ay + 0.6, SL1 - 0.05, SL1 + 0.3, j=0.02)
        B.bx(p, "brass", xx - 0.15, xx + 0.15, ay - 0.15, ay + 0.15, SL1 + 0.25, SL1 + 5.2, j=0.01)
    B.bx(p, "brass", ax0 - 0.1, ax1 + 0.1, ay - 0.12, ay + 0.12, SL1 + 5.0, SL1 + 5.25, j=0.01)
    cols = ("cl_r", "cl_b", "cl_g", "cl_y", "cl_w", "purple", "cl_b", "cl_r")
    x = ax0 + 0.8
    i = 0
    while x < ax1 - 0.6:
        B.bx(p, "iron", x - 0.04, x + 0.04, ay - 0.04, ay + 0.04, SL1 + 4.6, SL1 + 5.05, j=0.005)
        B.bx(p, "iron", x - 0.5, x + 0.5, ay - 0.05, ay + 0.05, SL1 + 4.45, SL1 + 4.65, j=0.005)
        B.bx(p, cols[i % len(cols)], x - 0.55, x + 0.55, ay - 0.35, ay + 0.35, SL1 + 2.4, SL1 + 4.55, j=0.01)
        B.bx(p, cols[i % len(cols)], x - 0.75, x + 0.75, ay - 0.3, ay + 0.3, SL1 + 3.7, SL1 + 4.5, j=0.01)
        x += 1.15
        i += 1
    coll("Arara", ax0 - 0.8, ax1 + 0.8, ay - 0.6, ay + 0.6, SL1, SL1 + 5.2)
    # manequins (escala R6)
    for k, (mx, my, shirt, pants) in enumerate(((7.0, 21.0, "cl_g", "cl_b"), (13.0, 21.0, "purple", "tim2"))):
        B.disc(p, "tim", mx, my, 1.0, SL1 - 0.05, SL1 + 0.3)
        B.bx(p, "brass", mx - 0.12, mx + 0.12, my - 0.12, my + 0.12, SL1 + 0.25, SL1 + 1.0, j=0.005)
        for dx in (-0.5, 0.5):
            B.bx(p, pants, mx + dx - 0.48, mx + dx + 0.48, my - 0.48, my + 0.48, SL1 + 0.9, SL1 + 2.9, j=0.01)
        B.bx(p, shirt, mx - 1.0, mx + 1.0, my - 0.5, my + 0.5, SL1 + 2.85, SL1 + 4.9, j=0.01)
        for dx in (-1.45, 1.45):
            B.bx(p, shirt if k == 0 else "manq", mx + dx - 0.48, mx + dx + 0.48, my - 0.48, my + 0.48, SL1 + 2.9,
                 SL1 + 4.9, j=0.01)
        B.bx(p, "manq", mx - 0.6, mx + 0.6, my - 0.6, my + 0.6, SL1 + 4.85, SL1 + 6.05, j=0.01)
        B.bx(p, ("cl_y", "black")[k], mx - 0.75, mx + 0.75, my - 0.75, my + 0.75, SL1 + 5.85, SL1 + 6.2, j=0.01)
        B.bx(p, ("cl_y", "black")[k], mx - 0.5, mx + 0.5, my - 0.5, my + 0.5, SL1 + 6.15, SL1 + 6.8, j=0.01)
        coll(f"Manequim_{k}", mx - 2.0, mx + 2.0, my - 1.0, my + 1.0, SL1, SL1 + 6.8)
    # espelho de corpo inteiro na parede dos fundos
    fp, u = Y1 - 1, 18.5
    B.fb(p, "purple_d", "-y", fp, u - 1.8, u + 1.8, -0.06, 0.25, SL1 + 0.3, SL1 + 7.6)
    B.fb(p, "brass", "-y", fp, u - 1.6, u + 1.6, 0.2, 0.32, SL1 + 0.5, SL1 + 7.4, j=0.01)
    B.fb(p, "mirror", "-y", fp, u - 1.3, u + 1.3, 0.3, 0.38, SL1 + 0.8, SL1 + 7.1, j=0.01)
    B.fb(p, "p_gold", "-y", fp, u - 0.4, u + 0.4, 0.2, 0.36, SL1 + 7.5, SL1 + 8.1, j=0.01)
    # provador com cortina (canto leste dos fundos)
    pa, pb, py0 = 21.0, X1 - 1.0, 31.5
    for xx in (pa,):
        B.bx(p, "tim", xx - 0.25, xx + 0.25, py0, Y1 - 1.0, SL1 - 0.05, SL1 + 8.0, j=0.02)
    B.bx(p, "tim2", pa - 0.25, pa + 0.25, py0 + 0.6, Y1 - 1.0, SL1 + 0.5, SL1 + 7.5, j=0.02)
    B.bx(p, "tim", pa - 0.3, pb + 0.05, py0 - 0.3, py0 + 0.3, SL1 + 7.7, SL1 + 8.1, j=0.02)
    B.bx(p, "brass", pa, pb + 0.05, py0 - 0.06, py0 + 0.06, SL1 + 7.4, SL1 + 7.55, j=0.005)
    x = pa + 0.3
    k = 0
    while x < pb - 0.2:
        B.bx(p, ("purple", "purple_d")[k % 2], x, x + 0.6, py0 - 0.2 + (0.12 if k % 2 else 0.0),
             py0 + 0.05 + (0.12 if k % 2 else 0.0), SL1 + 0.4, SL1 + 7.45, j=0.01)
        x += 0.55
        k += 1
    coll("Provador", pa - 0.3, pb, py0 - 0.3, Y1 - 1.0, SL1, SL1 + 8.1)
    # chapeleiro
    hx, hy = 2.5, 25.0
    B.bx(p, "tim", hx - 0.8, hx + 0.8, hy - 0.8, hy + 0.8, SL1 - 0.05, SL1 + 0.3, j=0.02)
    B.bx(p, "tim2", hx - 0.15, hx + 0.15, hy - 0.15, hy + 0.15, SL1 + 0.25, SL1 + 5.8, j=0.01)
    for (dx, dy, key, z) in ((-0.8, 0.0, "cl_r", 4.6), (0.8, 0.0, "black", 5.0), (0.0, 0.8, "cl_b", 4.2)):
        B.bx(p, "tim2", hx + min(0, dx) - 0.05, hx + max(0, dx) + 0.05, hy + min(0, dy) - 0.05, hy + max(0, dy) + 0.05,
             SL1 + z - 0.2, SL1 + z, j=0.005)
        B.bx(p, key, hx + dx - 0.55, hx + dx + 0.55, hy + dy - 0.55, hy + dy + 0.55, SL1 + z - 0.05, SL1 + z + 0.15,
             j=0.01)
        B.bx(p, key, hx + dx - 0.35, hx + dx + 0.35, hy + dy - 0.35, hy + dy + 0.35, SL1 + z + 0.1, SL1 + z + 0.7,
             j=0.01)
    coll("Chapeleiro", hx - 0.8, hx + 0.8, hy - 0.8, hy + 0.8, SL1, SL1 + 5.8)
    # placas VISUAIS + EM BREVE (parede dos fundos)
    B.fb(p, "purple", "-y", Y1 - 1, 3.0, 11.0, -0.06, 0.3, SL1 + 7.4, SL1 + 8.4)
    va.text(B, p, "p_gold", "-y", Y1 - 1.3, 7.0, SL1 + 7.55, "VISUAIS", 0.15, -0.06, 0.06)
    L.sign_board(B, p, "-y", Y1 - 1.3, 7.0, SL1 + 5.6)
    # tapete do 2o andar
    B.bx(p, "rug", -4.0, 4.0, 4.0, 12.0, SL1 + 0.02, SL1 + 0.1, j=0.01)
    B.bx(p, "rug2", -4.3, 4.3, 3.7, 12.3, SL1 - 0.02, SL1 + 0.06, j=0.01)


def extras2(B, p):
    """Frente do 2o andar: vitrine de joias/coroas sobre o tapete, mesa de roupas dobradas, boneco de treino."""
    # vitrine oca de vidro (base de madeira, 4 lados + tampo de vidro, cantoneiras de latao)
    cx, cy = 0.0, 8.0
    x0, x1, y0, y1 = cx - 2.4, cx + 2.4, cy - 1.4, cy + 1.4
    B.bx(p, "tim2", x0, x1, y0, y1, SL1 - 0.05, SL1 + 2.6, j=0.02)
    B.bx(p, "tim", x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, SL1 + 2.55, SL1 + 2.8, j=0.02)
    B.bx(p, "felt", x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, SL1 + 2.75, SL1 + 2.9, j=0.01)
    zt = SL1 + 5.0
    for xx in (x0, x1):
        for yy in (y0, y1):
            B.bx(p, "brass", xx - 0.12, xx + 0.12, yy - 0.12, yy + 0.12, SL1 + 2.75, zt + 0.1, j=0.01)
    for a, b in ((x0 + 0.1, x1 - 0.1),):
        for yy in (y0, y1):
            B.bx(p, "glass", a, b, yy - 0.04, yy + 0.04, SL1 + 2.78, zt, j=0.005)
    for xx in (x0, x1):
        B.bx(p, "glass", xx - 0.04, xx + 0.04, y0 + 0.1, y1 - 0.1, SL1 + 2.78, zt, j=0.005)
    B.bx(p, "glass", x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, zt - 0.05, zt + 0.03, j=0.005)
    B.bx(p, "brass", x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, zt, zt + 0.15, j=0.01)
    # coroa dourada com gemas, amuleto, anel
    kx = cx - 1.0
    B.bx(p, "p_gold", kx - 0.7, kx + 0.7, cy - 0.7, cy + 0.7, SL1 + 2.85, SL1 + 3.35, j=0.01)
    for dx, dy in ((-0.55, -0.55), (0.55, -0.55), (-0.55, 0.55), (0.55, 0.55), (0, -0.6), (0, 0.6)):
        B.bx(p, "p_gold", kx + dx - 0.15, kx + dx + 0.15, cy + dy - 0.15, cy + dy + 0.15, SL1 + 3.3, SL1 + 3.85,
             j=0.005)
    B.bx(p, "p_red", kx - 0.15, kx + 0.15, cy - 0.78, cy - 0.68, SL1 + 3.0, SL1 + 3.25, j=0.005)
    B.bx(p, "p_blue", kx - 0.6, kx - 0.45, cy - 0.78, cy - 0.68, SL1 + 3.0, SL1 + 3.2, j=0.005)
    B.bx(p, "p_purple", cx + 1.0, cx + 1.5, cy - 0.3, cy + 0.2, SL1 + 2.85, SL1 + 3.35, j=0.005)
    B.bx(p, "brass", cx + 1.15, cx + 1.35, cy - 0.15, cy + 0.6, SL1 + 2.85, SL1 + 2.95, j=0.005)
    B.light("Vitrine2", "PointLight", (cx, cy, SL1 + 4.0), color="#FFE7C2", brightness=0.7, rng=8)
    coll("VitrineJoias", x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, SL1, zt + 0.15)
    # mesa de roupas dobradas
    tx0, tx1, ty0, ty1 = 5.0, 13.0, 12.0, 15.0
    B.bx(p, "tim", tx0, tx1, ty0, ty1, SL1 + 2.6, SL1 + 3.0, j=0.02)
    for xx in (tx0 + 0.4, tx1 - 0.4):
        for yy in (ty0 + 0.4, ty1 - 0.4):
            B.bx(p, "tim2", xx - 0.2, xx + 0.2, yy - 0.2, yy + 0.2, SL1 - 0.05, SL1 + 2.65, j=0.01)
    B.bx(p, "tim2", tx0 + 0.3, tx1 - 0.3, ty0 + 0.3, ty1 - 0.3, SL1 + 0.6, SL1 + 0.8, j=0.01)
    cols = ("cl_r", "cl_b", "cl_w", "cl_y", "cl_g", "purple")
    for i, xx in enumerate((6.0, 8.0, 10.0, 12.0)):
        n = 2 + i % 3
        for k in range(n):
            B.bx(p, cols[(i + k) % 6], xx - 0.8, xx + 0.8, ty0 + 0.6, ty1 - 0.6, SL1 + 2.95 + k * 0.35,
                 SL1 + 3.3 + k * 0.35, j=0.01)
    coll("MesaRoupas", tx0, tx1, ty0, ty1, SL1, SL1 + 4.2)
    # boneco de treino (armas): poste, bracos cruzados, saco de palha, cabeca
    dx, dy = -19.0, 8.0
    B.bx(p, "tim", dx - 1.2, dx + 1.2, dy - 1.2, dy + 1.2, SL1 - 0.05, SL1 + 0.35, j=0.02)
    B.bx(p, "tim2", dx - 0.25, dx + 0.25, dy - 0.25, dy + 0.25, SL1 + 0.3, SL1 + 5.6, j=0.02)
    B.bx(p, "cl_y", dx - 0.9, dx + 0.9, dy - 0.7, dy + 0.7, SL1 + 2.4, SL1 + 4.8, j=0.02)
    for zz in (SL1 + 2.9, SL1 + 4.1):
        B.bx(p, "wood_d", dx - 0.95, dx + 0.95, dy - 0.75, dy + 0.75, zz, zz + 0.2, j=0.01)
    B.bx(p, "tim", dx - 2.3, dx + 2.3, dy - 0.2, dy + 0.2, SL1 + 4.2, SL1 + 4.6, j=0.02)
    B.bx(p, "cl_w", dx - 0.6, dx + 0.6, dy - 0.6, dy + 0.6, SL1 + 4.75, SL1 + 5.9, j=0.01)
    B.bx(p, "cl_r", dx - 0.25, dx + 0.25, dy - 0.68, dy - 0.58, SL1 + 5.1, SL1 + 5.6, j=0.005)
    coll("BonecoTreino", dx - 2.3, dx + 2.3, dy - 1.2, dy + 1.2, SL1, SL1 + 5.9)


# ============================================================================= build / export
def _collection():
    col = bpy.data.collections.get(COL_NAME)
    if not col:
        col = bpy.data.collections.new(COL_NAME)
        parent = bpy.data.collections.get("COL_Map_V2_Landmarks")
        (parent.children if parent else bpy.context.scene.collection.children).link(col)
    for o in list(col.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    for me in [m for m in bpy.data.meshes if m.name.startswith(PFX) and m.users == 0]:
        bpy.data.meshes.remove(me)
    return col


def build(dev=False):
    COLL.clear()
    col = _collection()
    B = va.Builder(PAL, no_studs=NO_STUDS, alpha=ALPHA, seed=73, mat_prefix="M_LM_lj2_")
    structure(B)
    ground_skin(B)
    upper_skin(B)
    tower(B)
    roof(B)
    plaza(B)
    ground_interior(B)
    upper_interior(B)
    objs = B.finish(col, origin=(0.0, 0.0, 0.0) if dev else ANCHOR, scale=1.0 if dev else S)
    if not dev:
        for o in objs:
            o.rotation_euler = (0.0, 0.0, -math.pi / 2)
    bpy.context.view_layer.update()
    lights_out = []
    for d in B.lights:
        e = dict(d)
        e["studio_pos"] = [round(v, 3) for v in to_studio(*d["pos"])]
        lights_out.append(e)
    col_out = []
    for name, x0, x1, y0, y1, z0, z1 in COLL:
        a, b = to_studio(x0, y0, z0), to_studio(x1, y1, z1)
        c = [round((a[i] + b[i]) / 2, 3) for i in range(3)]
        s = [round(abs(b[i] - a[i]), 3) for i in range(3)]
        col_out.append({"name": "Loja_Collision_" + name, "center": c, "size": s})
    meta = {"studio_origin": STUDIO0, "rule": "studio = (-1030 + y, 6.6 + z, 88 + x) do desenho",
            "prompt_OpenShop": [round(v, 3) for v in to_studio(0.0, 29.2 - 1.6, FZ + 3.0)],
            "safe_zone": {"center": [round(v, 3) for v in to_studio(-3.0, 15.0, 20.0)], "size": [56.0, 44.0, 72.0]}}
    if not dev:
        json.dump({"lights": lights_out, "meta": meta}, open(os.path.join(OUT, "loja2_lights.json"), "w"), indent=1)
        json.dump(col_out, open(os.path.join(OUT, "loja2_collision.json"), "w"), indent=1)
    return objs, B


def review(objs, out_dir, res=900):
    sys.path.insert(0, os.path.abspath(os.path.join(_HERE, "..", "..", "..", "..", ".agents", "skills",
                                                    "blender-asset-qa", "scripts")))
    import review_shots as rs
    names = [o.name for o in objs]
    hide_g = ("Estrutura2", "Enxaimel", "Telhado", "Torre", "Andar2", "Piso2", "Teto", "Teto2")
    hide_u = ("Telhado", "Torre", "Teto2", "Estrutura2")
    sets = {
        "ext": (names, ["front", "three_quarter", "right", "back"]),
        "terreo": ([n for n in names if not n.endswith(hide_g) and "Iluminacao" not in n], ["top", "three_quarter"]),
        "andar2": ([n for n in names if not n.endswith(hide_u)], ["top", "three_quarter"]),
    }
    res_out = {}
    for k, (obs, views) in sets.items():
        res_out[k] = rs.run(objects=obs, out=os.path.join(out_dir, f"loja2_{k}.png"), views=views, mode="material",
                            res=res)["sheet"]
    return res_out


def qa(objs):
    sys.path.insert(0, os.path.abspath(os.path.join(_HERE, "..", "..", "..", "..", ".agents", "skills",
                                                    "blender-asset-qa", "scripts")))
    import qa_check
    return qa_check.run(objects=[o.name for o in objs], profile="roblox")


if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    objs, B = build(dev="--dev" in args)
    tris = {o.name.replace(PFX, ""): sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in objs}
    print("@@TRIS", json.dumps(tris), "total", sum(tris.values()))
    if "--review" in args:
        print("@@REVIEW", review(objs, args[args.index("--review") + 1]))
    if "--qa" in args:
        r = qa(objs)
        print("@@QA", json.dumps({k: r[k] for k in r if k in ("pass", "errors")}, default=str)[:6000])
        print("@@ZF", json.dumps(r.get("zfighting"), default=str)[:5000])
    if "--save" in args:
        bpy.ops.wm.save_as_mainfile(filepath=args[args.index("--save") + 1])
