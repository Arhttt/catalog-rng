"""Loja grande "SHOP" (Catalog RNG) - predio voxel/studs no padrao do Cafe Grao & Brasa (voxel_arch_kit).

Ficha:
  lote 52 x 40 (x -26..26, y 0..40), fachada principal voltada para -y (no mapa: para o oeste, o spawn).
  z = 0 no gramado. Piso interno FZ = 1.2, forro CZ = 16.4, laje ate 17.0, platibanda ate TOP = 18.
  Escala R6: porta 6.4 x 9, balcao 3.3, mesas 3.2, prateleiras ate ~10.
  Zonas: entrada (tapete, plantas, lousa), balcao de POCOES nos fundos (prateleiras com frascos, caldeirao,
  caixa), setores vazios "EM BREVE" (estante na parede oeste, vitrines na leste, duas gondolas no centro,
  dois balcoes nos cantos dos fundos), servico lateral (porta, caixotes, barris, ar-condicionado, calha).
  Elemento-assinatura: frasco de pocao gigante no telhado + letreiro pixel "SHOP" sobre a porta.

Mapa: desenho em studs; finish(scale=1.1) e rotacao -90 graus em Z, ancora ANCHOR (Blender).
Studio (pos = (x, z, -y) / 1.1) => ponto do desenho (x, y, z) vai para (-1030 + y, 6.6 + z, 88 + x).
Uso (MCP): import loja_grande as L; L.build()  -> cria COL_Map_V2_LM_Loja, grava luzes e colisao em JSON.
"""

import json
import math
import os
import sys

import bpy

_HERE = os.path.dirname(os.path.abspath(__file__))
_KIT = os.path.abspath(os.path.join(_HERE, "..", "..", "..", "..", ".agents", "skills", "stud-world-art-modeling",
                                    "scripts"))
if _KIT not in sys.path:
    sys.path.insert(0, _KIT)
import importlib  # noqa: E402

import stud_pro_kit  # noqa: E402,F401
import voxel_arch_kit as va  # noqa: E402

importlib.reload(va)

OUT = os.path.abspath(os.path.join(_HERE, "..", "..", "..", "fbx", "map"))
COL_NAME = "COL_Map_V2_LM_Loja"
PFX = "SM_MapV2_LM_Loja_"
ANCHOR = (-1133.0, -96.8, 7.26)  # Blender; = Studio (-1030, 6.6, 88)
STUDIO0 = (-1030.0, 6.6, 88.0)
S = 1.1

FZ, CZ, SZ, TOP = 1.2, 16.4, 17.0, 18.0
X0, X1, Y0, Y1 = -26.0, 26.0, 0.0, 40.0

PAL = {
    "brick1": ("9E5B3C", 0.8), "brick2": ("7A4330", 0.82), "brick3": ("B4704A", 0.78),
    "cream": ("F1E6CF", 0.7), "cream2": ("DCCBA8", 0.72),
    "olive": ("2F6F73", 0.6), "olive_d": ("22504F", 0.62),  # papel "frame": esquadria verde-petroleo
    "purple": ("6E3FA3", 0.6), "purple_d": ("4E2B78", 0.62),
    "glass": ("CFE6EE", 0.05), "conc": ("BDB7AA", 0.85), "conc2": ("A69F92", 0.86), "conc_d": ("7D786F", 0.88),
    "black": ("1E1E1E", 0.45), "wood_d": ("4A3020", 0.7), "wood_d2": ("5C3A21", 0.68),
    "wood_l": ("C19A6B", 0.62), "wood_l2": ("A9825A", 0.64), "brass": ("B8860B", 0.3),
    "soil": ("3B2A1E", 0.95), "leaf1": ("4E7A2E", 0.6), "leaf2": ("6A9A3A", 0.58), "leaf3": ("37592A", 0.62),
    "fl_red": ("C8372D", 0.55), "fl_yel": ("E8C23A", 0.55), "fl_wht": ("F4F1EA", 0.55),
    "lamp": ("FFE2B0", 0.3), "marble": ("EFECE6", 0.18), "marble_v": ("D6D0C6", 0.2),
    "tile_d": ("3A3F4A", 0.5), "rug": ("6E3FA3", 0.9), "rug2": ("E8B83A", 0.9), "chalk": ("2E3430", 0.8),
    "chalkw": ("EDEBE3", 0.8), "steel": ("C8CDD2", 0.22), "cork": ("B98A5A", 0.9), "paper": ("F2EEE2", 0.8),
    "p_red": ("D2303C", 0.25), "p_blue": ("2F7BE0", 0.25), "p_green": ("3FBF4F", 0.25),
    "p_purple": ("9B4DDC", 0.25), "p_gold": ("E8B83A", 0.25), "p_pink": ("F06AB4", 0.25),
    "iron": ("2B2B30", 0.5), "barrel": ("8A5A33", 0.75), "roof": ("57534D", 0.9), "roof2": ("6A665E", 0.9),
}
NO_STUDS = {"glass", "brass", "black", "lamp", "marble", "marble_v", "chalk", "chalkw", "steel", "paper",
            "p_red", "p_blue", "p_green", "p_purple", "p_gold", "p_pink", "iron", "fl_red", "fl_yel", "fl_wht"}
ALPHA = {"glass": 0.4}
STYLE = {"stripe": ("purple", "cream")}
POTIONS = ("p_red", "p_blue", "p_green", "p_purple", "p_gold", "p_pink")

COLL = []  # caixas de colisao (desenho): (nome, x0, x1, y0, y1, z0, z1)


def coll(name, x0, x1, y0, y1, z0, z1):
    COLL.append((name, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def to_studio(x, y, z):
    return (STUDIO0[0] + y, STUDIO0[1] + z, STUDIO0[2] + x)


# ============================================================================= estrutura
DOOR = (-3.2, 3.2, FZ, FZ + 9.0)
WIN_F = [(-22.5, -15.5, 3.2, 11.2), (-12.5, -6.0, 3.2, 11.2), (6.0, 12.5, 3.2, 11.2), (15.5, 22.5, 3.2, 11.2)]
WIN_S = [(8.0, 14.0, 4.2, 10.2), (24.0, 30.0, 4.2, 10.2)]  # laterais (u = y)
SVC_DOOR = (31.0, 35.0, FZ, FZ + 7.6)  # porta de servico na lateral oeste (-x), u = y
WIN_B = [(-18.0, -12.0, 9.0, 13.0), (-3.0, 3.0, 9.0, 13.0), (12.0, 18.0, 9.0, 13.0)]


def structure(B):
    est = B.part(PFX + "Estrutura")
    B.ex(est, "conc_d", X0 - 0.4, X1 + 0.4, Y0 - 0.4, Y1 + 0.4, -1.6, -0.1)  # fundacao enterrada
    B.ex(est, "conc2", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, 0.0, FZ - 0.25)  # contrapiso
    va.wall(B, est, "cream", 0, X0, X1, Y0, Y0 + 1, 0.0, TOP, holes=WIN_F + [DOOR])
    va.wall(B, est, "cream", 0, X0, X1, Y1 - 1, Y1, 0.0, TOP, holes=WIN_B)
    va.wall(B, est, "cream", 1, Y0 + 1, Y1 - 1, X0, X0 + 1, 0.0, TOP, holes=WIN_S + [SVC_DOOR])
    va.wall(B, est, "cream", 1, Y0 + 1, Y1 - 1, X1 - 1, X1, 0.0, TOP, holes=WIN_S)
    B.ex(est, "conc2", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, CZ, SZ)  # laje/forro
    # embasamento de concreto (1.5) saliente 0.4, 2 tons no topo
    for face, fp, u0, u1, gaps in (("-y", Y0, X0 - 0.4, X1 + 0.4, [(DOOR[0] - 0.4, DOOR[1] + 0.4)]),
                                   ("+y", Y1, X0 - 0.4, X1 + 0.4, []),
                                   ("-x", X0, Y0 + 0.12, Y1 - 0.12, [(SVC_DOOR[0] - 0.4, SVC_DOOR[1] + 0.4)]),
                                   ("+x", X1, Y0 + 0.12, Y1 - 0.12, [])):
        side = face in ("-x", "+x")  # laterais um pouco mais baixas: sem faces coplanares nos cantos
        for a, b in va.sub_intervals([(u0, u1)], gaps):
            ztop = 1.22 if side else 1.25
            B.fb(est, "conc", face, fp, a, b, -0.09, 0.37 if side else 0.4, -0.08, ztop, exact=True)
            B.fb(est, "conc2", face, fp, a - 0.04, b + 0.04, -0.07, 0.45 if side else 0.48, ztop,
                 ztop + 0.25, exact=True)
    # colisao
    coll("Piso", X0, X1, Y0, Y1, -1.0, FZ)
    coll("Laje", X0, X1, Y0, Y1, CZ, TOP)
    coll("ParedeFrente_E", X0, DOOR[0], Y0, Y0 + 1, FZ, TOP)
    coll("ParedeFrente_D", DOOR[1], X1, Y0, Y0 + 1, FZ, TOP)
    coll("ParedeFrente_Bandeira", DOOR[0], DOOR[1], Y0, Y0 + 1, DOOR[3], TOP)
    coll("ParedeFundos", X0, X1, Y1 - 1, Y1, FZ, TOP)
    coll("ParedeOeste", X0, X0 + 1, Y0, Y1, FZ, TOP)
    coll("ParedeLeste", X1 - 1, X1, Y0, Y1, FZ, TOP)


# ============================================================================= fachada principal
def facade(B):
    fac = B.part(PFX + "Fachada")
    z_b0, z_b1 = 1.5, TOP - 0.9
    sign = (-5.4, 5.4, 11.3, 16.2)
    skips = [(w[0] - 0.4, w[1] + 0.4, w[2] - 0.7, w[3] + 2.4) for w in WIN_F]
    skips += [(DOOR[0] - 0.75, DOOR[1] + 0.75, 0, DOOR[3] + 0.6), sign]
    skips += [(X0 - 0.5, X0 + 2.0, 0, TOP), (X1 - 2.0, X1 + 0.5, 0, TOP)]
    pil = (-14.0, -4.6, 4.6, 14.0)
    skips += [(u - 0.7, u + 0.7, 0, z_b1) for u in pil]
    va.brick_face(B, fac, "-y", Y0, X0, X1, z_b0, z_b1, skips)
    for u in pil:
        va.pilaster(B, fac, "-y", Y0, u, z_b0, z_b1 if abs(u) > 6 else sign[2] - 0.05, w=1.2, proud=0.4)
    for cx in (X0, X1):
        va.quoin(B, fac, cx, Y0, -1 if cx < 0 else 1, -1, z_b0, z_b1)
    for w in WIN_F:
        va.window(B, fac, "-y", Y0, *w, cols=4, rows=3, style=STYLE)
        va.awning(B, fac, "-y", Y0, w[0] - 0.4, w[1] + 0.4, w[3] + 3.2, steps=7, style=STYLE)
    open_door(B, fac)
    # letreiro: placa de madeira + moldura de latao + "SHOP" pixel + luminarias pescoco-de-ganso
    B.fb(fac, "brass", "-y", Y0, sign[0], sign[1], -0.06, 0.22, sign[2] + 0.1, sign[3] - 0.1, j=0.01)
    B.fb(fac, "wood_d", "-y", Y0, sign[0] + 0.25, sign[1] - 0.25, -0.06, 0.42, sign[2] + 0.35, sign[3] - 0.35, j=0.01)
    va.text(B, fac, "cream", "-y", Y0 - 0.42, 0.0, sign[2] + 1.05, "SHOP", 0.66, -0.08, 0.14)
    for sx in (-1, 1):
        x = sx * 4.2
        B.bx(fac, "black", x - 0.12, x + 0.12, Y0 - 1.8, Y0 + 0.05, sign[3] + 0.2, sign[3] + 0.42, j=0.01)
        B.bx(fac, "black", x - 0.12, x + 0.12, Y0 - 1.8, Y0 - 1.56, sign[3] - 0.25, sign[3] + 0.42, j=0.01)
        B.bx(fac, "brass", x - 0.4, x + 0.4, Y0 - 2.1, Y0 - 1.3, sign[3] - 0.6, sign[3] - 0.2, j=0.01)
        B.bx(fac, "lamp", x - 0.25, x + 0.25, Y0 - 1.95, Y0 - 1.45, sign[3] - 0.75, sign[3] - 0.55, j=0.01)
        B.light(f"Sign_Spot_{'E' if sx < 0 else 'D'}", "SpotLight", (x, Y0 - 1.7, sign[3] - 0.8), color="#FFD9A0",
                brightness=2.0, rng=14, face="Bottom", angle=70)
    va.cornice(B, fac, (X0, X1, Y0, Y1), TOP - 0.9)


def open_door(B, p):
    """Porta dupla ABERTA: batente, bandeira com vidro e as duas folhas giradas 90 graus para dentro."""
    u0, u1, z0, zt = DOOR
    zd = z0 + 6.8
    w, w2 = "wood_d", "wood_d2"
    B.fb(p, w, "-y", Y0, u0 - 0.35, u0 + 0.05, -0.98, 0.25, z0 - 0.02, zt + 0.35, exact=True)
    B.fb(p, w, "-y", Y0, u1 - 0.05, u1 + 0.35, -0.98, 0.25, z0 - 0.02, zt + 0.35, exact=True)
    B.fb(p, w, "-y", Y0, u0 + 0.05, u1 - 0.05, -0.94, -0.26, zd, zd + 0.35, exact=True)
    B.fb(p, w, "-y", Y0, u0 + 0.05, u1 - 0.05, -0.94, 0.25, zt - 0.05, zt + 0.35, exact=True)
    B.fb(p, "glass", "-y", Y0, u0 + 0.1, u1 - 0.1, -0.62, -0.56, zd + 0.3, zt, j=0.01)
    for uu in (-1.1, 1.1):
        B.fb(p, "olive_d", "-y", Y0, uu - 0.1, uu + 0.1, -0.7, -0.5, zd + 0.33, zt - 0.02, j=0.01)
    B.fb(p, "conc", "-y", Y0, u0 - 0.2, u1 + 0.2, -0.98, 0.9, z0 - 0.3, z0 + 0.06, j=0.01)  # soleira
    lw = (u1 - u0) / 2
    for sx, ua in ((-1, u0), (1, u1)):
        xin = ua - sx * 0.05
        xa, xb = sorted((xin, xin - sx * 0.32))
        y0, y1 = Y0 + 1.0, Y0 + 1.0 + lw - 0.1
        B.bx(p, w2, xa, xb, y0, y1, z0 + 0.15, zd - 0.05, j=0.015)
        xf = xb if sx < 0 else xa  # face interna da folha (voltada para o vao)
        d = -sx  # normal da face interna

        def leaf(k, n0, n1, ya, yb, za, zb):
            a, b = sorted((xf + d * n0, xf + d * n1))
            B.ex(p, k, a, b, ya, yb, za, zb)

        leaf("glass", -0.1, 0.04, y0 + 0.45, y1 - 0.45, z0 + 3.4, zd - 0.6)
        leaf(w, -0.05, 0.1, y0 + 0.4, y1 - 0.4, z0 + 0.9, z0 + 2.9)
        leaf("brass", -0.05, 0.07, y0 + 0.05, y1 - 0.05, z0 + 0.2, z0 + 0.6)
        leaf("brass", -0.05, 0.3, y1 - 0.6, y1 - 0.35, z0 + 3.0, z0 + 4.4)
    B.light("Door_Spot", "SpotLight", (0.0, Y0 - 1.2, zt + 0.6), brightness=1.6, rng=14, shadows=True, face="Bottom")


# ============================================================================= laterais e fundos
def sides(B):
    lat = B.part(PFX + "FachadaLateral")
    fun = B.part(PFX + "Fundos")
    z_b0, z_b1 = 1.5, TOP - 0.9
    corner = [(Y0 - 0.5, Y0 + 2.0, 0, TOP), (Y1 - 2.0, Y1 + 0.5, 0, TOP)]
    for face, fp in (("-x", X0), ("+x", X1)):
        skips = [(w[0] - 0.4, w[1] + 0.4, w[2] - 0.7, w[3] + 2.4) for w in WIN_S] + corner
        skips += [(20 - 0.7, 20 + 0.7, 0, z_b1)]
        if face == "-x":
            skips.append((SVC_DOOR[0] - 0.6, SVC_DOOR[1] + 0.6, 0, SVC_DOOR[3] + 1.0))
        va.brick_face(B, lat, face, fp, Y0, Y1, z_b0, z_b1, skips, phase=0.5)
        va.pilaster(B, lat, face, fp, 20.0, z_b0, z_b1)
        for w in WIN_S:
            va.window(B, lat, face, fp, *w, cols=3, rows=3, box=(face == "+x"), style=STYLE)
    for cy in (Y0, Y1):
        for cx in (X0, X1):
            if cy == Y1:
                va.quoin(B, fun, cx, cy, -1 if cx < 0 else 1, 1, z_b0, z_b1)
    # fundos
    skips = [(w[0] - 0.4, w[1] + 0.4, w[2] - 0.7, w[3] + 2.4) for w in WIN_B]
    skips += [(X0 - 0.5, X0 + 2.0, 0, TOP), (X1 - 2.0, X1 + 0.5, 0, TOP)]
    va.brick_face(B, fun, "+y", Y1, X0, X1, z_b0, z_b1, skips, phase=0.3)
    for w in WIN_B:
        va.window(B, fun, "+y", Y1, *w, cols=3, rows=2, box=False, style=STYLE)
    service_side(B, lat)
    # calha e tubo de descida nos 4 cantos de fundo
    for cx, sx in ((X0, -1), (X1, 1)):
        x = cx + sx * 0.5
        B.bx(fun, "steel", x - 0.3, x + 0.3, Y1 + 0.1, Y1 + 0.7, 0.3, TOP - 1.0, j=0.02)
        B.bx(fun, "steel", x - 0.45, x + 0.45, Y1 - 0.05, Y1 + 0.85, TOP - 1.3, TOP - 0.8, j=0.02)
        for zz in (4.0, 9.0, 14.0):
            B.bx(fun, "black", x - 0.4, x + 0.4, Y1 - 0.05, Y1 + 0.8, zz, zz + 0.25, j=0.01)
        B.bx(fun, "steel", x - 0.35, x + 0.35, Y1 + 0.1, Y1 + 1.3, 0.05, 0.5, j=0.02)


def service_side(B, p):
    """Lateral oeste: porta de servico fechada, toldinho, caixotes, barris, ar-condicionado e medidor."""
    u0, u1, z0, zt = SVC_DOOR
    face, fp = "-x", X0
    B.fb(p, "wood_d", face, fp, u0 - 0.35, u0 + 0.05, -0.98, 0.25, z0 - 0.02, zt + 0.35, exact=True)
    B.fb(p, "wood_d", face, fp, u1 - 0.05, u1 + 0.35, -0.98, 0.25, z0 - 0.02, zt + 0.35, exact=True)
    B.fb(p, "wood_d", face, fp, u0 + 0.05, u1 - 0.05, -0.98, 0.25, zt - 0.05, zt + 0.35, exact=True)
    B.fb(p, "olive", face, fp, u0 + 0.05, u1 - 0.05, -0.95, -0.55, z0, zt - 0.05, j=0.015)
    for zz in (z0 + 1.0, z0 + 3.4, z0 + 5.8):
        B.fb(p, "olive_d", face, fp, u0 + 0.3, u1 - 0.3, -0.6, -0.4, zz, zz + 1.6, j=0.015)
    B.fb(p, "brass", face, fp, u1 - 0.9, u1 - 0.6, -0.6, -0.25, z0 + 3.6, z0 + 4.3, j=0.01)
    B.fb(p, "conc", face, fp, u0 - 0.4, u1 + 0.4, -0.98, 1.4, z0 - 0.4, z0 + 0.04, j=0.01)
    va.awning(B, p, face, fp, u0 - 0.5, u1 + 0.5, zt + 2.0, steps=5, style=STYLE)
    rng = B.rng
    # caixotes empilhados (3 tons) e barris com aros
    for i, (cy, h0) in enumerate(((26.0, 0.0), (28.4, 0.0), (27.2, 2.3))):
        x0 = X0 - 3.2 - (0.2 if i == 2 else 0.0)
        B.bx(p, "wood_l", x0, x0 + 2.2, cy - 1.1, cy + 1.1, h0, h0 + 2.2, j=0.02)
        for zz in (h0 + 0.15, h0 + 1.75):
            B.bx(p, "wood_d2", x0 - 0.06, x0 + 2.26, cy - 1.16, cy + 1.16, zz, zz + 0.3, j=0.02)
        B.bx(p, "wood_d2", x0 - 0.07, x0 + 2.27, cy - 0.15, cy + 0.15, h0 + 0.3, h0 + 1.9, j=0.02)
    for cy in (21.5, 23.6):
        cx = X0 - 2.1
        B.disc(p, "barrel", cx, cy, 0.95, 0.0, 2.8)
        for zz in (0.35, 1.3, 2.25):
            B.disc(p, "iron", cx, cy, 1.0, zz, zz + 0.22)
        B.disc(p, "wood_d", cx, cy, 0.8, 2.78, 2.9)
    # ar-condicionado com suporte e grade
    y = 12.0 if rng.random() < 2 else 12.0
    B.fb(p, "steel", face, fp, y - 1.6, y + 1.6, -0.06, 1.6, 12.0, 14.0, j=0.02)
    for k in range(5):
        B.fb(p, "conc_d", face, fp, y - 1.4 + k * 0.6, y - 1.1 + k * 0.6, 1.55, 1.7, 12.3, 13.7, j=0.01)
    for yy in (y - 1.2, y + 1.2):
        B.fb(p, "black", face, fp, yy - 0.1, yy + 0.1, -0.06, 1.5, 11.6, 12.05, j=0.01)
    B.fb(p, "conc2", face, fp, 37.0, 38.4, -0.06, 0.5, 3.0, 5.0, j=0.02)  # caixa do medidor
    B.fb(p, "glass", face, fp, 37.3, 38.1, 0.45, 0.6, 3.8, 4.6, j=0.01)
    B.light("Svc_Lamp", "PointLight", (X0 - 1.0, (u0 + u1) / 2, zt + 0.8), color="#FFC27A", brightness=0.8, rng=12)
    coll("Caixotes", X0 - 3.5, X0, 25.0, 29.6, 0.0, 4.6)
    coll("Barris", X0 - 3.1, X0, 20.5, 24.6, 0.0, 2.9)


# ============================================================================= telhado
def roof(B):
    tel = B.part(PFX + "Telhado")
    # manta e ralos
    B.ex(tel, "roof", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, SZ, SZ + 0.15)
    for x in (-21.0, -10.5, 10.5, 21.0):  # emendas da manta
        B.bx(tel, "roof2", x - 0.2, x + 0.2, Y0 + 1.0, Y1 - 1.0, SZ + 0.1, SZ + 0.22, j=0.01)
    for x0, y0 in ((-8.0, 22.0), (2.0, 22.0)):  # claraboias com moldura
        B.bx(tel, "conc2", x0, x0 + 6.0, y0, y0 + 8.0, SZ, SZ + 0.9, j=0.02)
        B.bx(tel, "glass", x0 + 0.4, x0 + 5.6, y0 + 0.4, y0 + 7.6, SZ + 0.85, SZ + 1.15, j=0.01)
        B.bx(tel, "steel", x0 + 2.9, x0 + 3.1, y0 + 0.3, y0 + 7.7, SZ + 1.1, SZ + 1.25, j=0.01)
    for x, y in ((-20.0, 10.0), (20.0, 10.0), (18.0, 18.0)):  # respiros
        B.bx(tel, "steel", x - 0.5, x + 0.5, y - 0.5, y + 0.5, SZ, SZ + 1.6, j=0.02)
        B.bx(tel, "steel", x - 0.8, x + 0.8, y - 0.8, y + 0.8, SZ + 1.5, SZ + 1.8, j=0.02)
    for x in (-16, 16):
        B.bx(tel, "black", x - 0.4, x + 0.4, 30.0, 30.8, SZ + 0.1, SZ + 0.25, j=0.01)
    # casa de maquinas
    B.bx(tel, "cream2", 10.0, 18.0, 26.0, 34.0, SZ, SZ + 4.0, j=0.03)
    B.bx(tel, "conc2", 9.6, 18.4, 25.6, 34.4, SZ + 4.0, SZ + 4.5, j=0.03)
    B.bx(tel, "olive", 12.5, 15.5, 25.7, 26.1, SZ + 0.1, SZ + 3.4, j=0.02)
    # caixa d'agua em pernas
    for x in (-18.0, -14.0):
        for y in (26.0, 30.0):
            B.bx(tel, "iron", x - 0.2, x + 0.2, y - 0.2, y + 0.2, SZ, SZ + 3.0, j=0.02)
    B.disc(tel, "wood_l2", -16.0, 28.0, 2.6, SZ + 3.0, SZ + 7.0)
    for zz in (SZ + 3.6, SZ + 5.0, SZ + 6.4):
        B.disc(tel, "iron", -16.0, 28.0, 2.66, zz, zz + 0.2)
    B.disc(tel, "wood_d", -16.0, 28.0, 2.0, SZ + 7.0, SZ + 7.6)
    giant_bottle(B, tel, 0.0, 10.0, SZ, k=1.5)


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
    va.text(B, p, "purple_d", "-y", cy - 3.08 * k - 0.02 * k, cx, z0 + 2.25 * k, "P", 0.36 * k, -0.06 * k, 0.06 * k)
    for dx in (-1.9 * k, -1.4 * k):
        B.bx(p, "paper", cx + dx, cx + dx + 0.3 * k, cy - 2.65 * k, cy - 2.4 * k, z0 + 3.9 * k, z0 + 5.0 * k, j=0.01)
    # bolhas saindo do gargalo
    for i, (dx, dz, r) in enumerate(((0.3 * k, 10.2 * k, 0.3 * k), (-0.4 * k, 11.0 * k, 0.22 * k), (0.1 * k, 11.8 * k, 0.16 * k))):
        B.bx(p, "p_pink", cx + dx - r, cx + dx + r, cy - r, cy + r, z0 + dz - r, z0 + dz + r, j=0.01)
        B.bx(p, "glass", cx + dx - 0.04 * k, cx + dx + 0.04 * k, cy - 0.04 * k, cy + 0.04 * k, z0 + dz - r - 0.75 * k + 0.05 * k,
             z0 + dz - r + 0.02 * k, j=0.005)
    B.light("Bottle_Glow", "PointLight", (cx, cy - 3.6 * k, z0 + 4.0 * k), color="#B57CFF", brightness=1.4, rng=24)
    coll("Garrafa", cx - 3.6 * k, cx + 3.6 * k, cy - 3.6 * k, cy + 3.6 * k, z0, z0 + 9.4 * k)


# ============================================================================= calcada e entorno
def sidewalk(B):
    cal = B.part(PFX + "Calcada")
    ya, yb = -10.0, Y0 - 0.4
    xa, xb = -30.0, 30.0
    y = ya
    while y < yb - 0.1:
        x = xa
        while x < xb - 0.1:
            k = "conc" if B.rng.random() < 0.6 else "conc2"
            B.ex(cal, k, x + 0.05, min(x + 4, xb) - 0.05, y + 0.05, min(y + 4, yb) - 0.05, -0.2, 0.3)
            x += 4.0
        y += 4.0
    B.ex(cal, "conc_d", xa, xb, ya, yb, -0.45, -0.1)  # base que une as placas
    B.ex(cal, "conc_d", xa, xb, ya - 0.6, ya, -0.3, 0.35)  # meio-fio
    B.ex(cal, "conc_d", xa - 0.6, xa, ya - 0.6, yb, -0.3, 0.35)
    B.ex(cal, "conc_d", xb, xb + 0.6, ya - 0.6, yb, -0.3, 0.35)
    B.bx(cal, "conc", DOOR[0] - 0.6, DOOR[1] + 0.6, Y0 - 1.9, Y0 - 0.38, 0.25, 0.75, j=0.02)  # degrau
    coll("Calcada", xa - 0.6, xb + 0.6, ya - 0.6, Y0, -1.0, 0.3)
    coll("Degrau", DOOR[0] - 0.6, DOOR[1] + 0.6, Y0 - 1.9, Y0, 0.0, 0.75)
    deco = B.part(PFX + "Entorno")
    for sx in (-1, 1):
        # poste retro
        x, y = sx * 27.5, -7.5
        B.bx(deco, "iron", x - 0.5, x + 0.5, y - 0.5, y + 0.5, 0.25, 1.0, j=0.02)
        B.bx(deco, "iron", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 0.9, 11.0, j=0.02)
        B.bx(deco, "iron", x - 0.6, x + 0.6, y - 0.6, y + 0.6, 10.9, 11.2, j=0.02)
        B.bx(deco, "lamp", x - 0.45, x + 0.45, y - 0.45, y + 0.45, 11.15, 12.4, j=0.02)
        B.bx(deco, "iron", x - 0.6, x + 0.6, y - 0.6, y + 0.6, 12.35, 12.65, j=0.02)
        B.bx(deco, "iron", x - 0.15, x + 0.15, y - 0.15, y + 0.15, 12.6, 13.2, j=0.02)
        B.light(f"Poste_{'E' if sx < 0 else 'D'}", "PointLight", (x, y, 11.8), color="#FFD27A", brightness=1.2, rng=20,
                night_only=True)
        coll(f"Poste_{sx}", x - 0.5, x + 0.5, y - 0.5, y + 0.5, 0.0, 13.0)
        # banco de praca
        bx0 = sx * 18.0
        for k in range(4):
            B.bx(deco, "wood_l" if k % 2 else "wood_l2", bx0 - 3.0, bx0 + 3.0, -6.2 + k * 0.55, -5.8 + k * 0.55, 2.0,
                 2.3, j=0.02)
        for k in range(3):
            B.bx(deco, "wood_l2", bx0 - 3.0, bx0 + 3.0, -4.3, -4.0, 2.8 + k * 0.6, 3.25 + k * 0.6, j=0.02)
        for xx in (bx0 - 2.4, bx0 + 2.4):
            B.bx(deco, "iron", xx - 0.15, xx + 0.15, -6.3, -5.9, 0.25, 2.05, j=0.02)
            B.bx(deco, "iron", xx - 0.15, xx + 0.15, -4.4, -3.95, 0.25, 4.3, j=0.02)
            B.bx(deco, "iron", xx - 0.15, xx + 0.15, -6.3, -4.0, 1.85, 2.05, j=0.02)
        coll(f"Banco_{sx}", bx0 - 3.0, bx0 + 3.0, -6.3, -3.9, 0.0, 2.3)
        # vasos grandes ao lado da porta
        x = sx * 5.6
        planter(B, deco, x, -1.4, 0.3)
    # cavalete com "OFERTAS" (lousa) na calcada
    x, y = -9.0, -3.0
    for xx in (x - 1.9, x + 1.9):
        B.bx(deco, "wood_d", xx - 0.15, xx + 0.15, y - 0.15, y + 0.15, 0.25, 3.6, j=0.02)
    B.bx(deco, "wood_d", x - 2.0, x + 2.0, y - 0.15, y + 0.15, 0.8, 3.4, j=0.02)
    B.bx(deco, "chalk", x - 1.8, x + 1.8, y - 0.22, y - 0.1, 0.95, 3.25, j=0.01)
    va.text(B, deco, "chalkw", "-y", y - 0.22, x, 2.3, "OFERTAS", 0.1, -0.04, 0.03)
    va.text(B, deco, "p_gold", "-y", y - 0.22, x, 1.4, "EM BREVE", 0.1, -0.04, 0.03)


def planter(B, p, x, y, z0):
    B.bx(p, "conc_d", x - 1.1, x + 1.1, y - 1.1, y + 1.1, z0, z0 + 0.35, j=0.02)
    B.bx(p, "conc", x - 0.95, x + 0.95, y - 0.95, y + 0.95, z0 + 0.3, z0 + 1.9, j=0.02)
    B.bx(p, "conc2", x - 1.05, x + 1.05, y - 1.05, y + 1.05, z0 + 1.85, z0 + 2.15, j=0.02)
    B.bx(p, "soil", x - 0.8, x + 0.8, y - 0.8, y + 0.8, z0 + 1.9, z0 + 2.2, j=0.02)
    for i, (dx, dy, h) in enumerate(((0, 0, 3.4), (-0.4, 0.3, 2.6), (0.45, -0.25, 2.9), (0.2, 0.5, 2.2))):
        k = ("leaf1", "leaf2", "leaf3")[i % 3]
        B.bx(p, k, x + dx - 0.45, x + dx + 0.45, y + dy - 0.45, y + dy + 0.45, z0 + 2.1, z0 + 2.1 + h * 0.55, j=0.02)
        B.bx(p, k, x + dx - 0.7, x + dx + 0.7, y + dy - 0.3, y + dy + 0.3, z0 + 1.9 + h * 0.5, z0 + 2.1 + h * 0.7,
             j=0.02)
    B.bx(p, "fl_yel", x + 0.2, x + 0.5, y - 0.6, y - 0.3, z0 + 2.15, z0 + 2.6, j=0.01)


# ============================================================================= interior
def interior(B):
    piso = B.part(PFX + "Piso")
    ip = B.part(PFX + "Interior")
    potion = (-12.0, 12.0, 27.0, 39.0)
    va.herringbone_floor(B, piso, (X0 + 1, X1 - 1, Y0 + 1, Y1 - 1), FZ - 0.25, FZ, keys=("wood_l", "wood_l2"),
                         unit=0.7, holes=[potion])
    va.checker_floor(B, piso, potion, FZ - 0.25, FZ, keys=("tile_d", "cream"), tile=1.5,
                     hidden=[(-11.2, 11.2, 29.2, 31.6)])
    # rodape escuro no limite do xadrez
    B.bx(piso, "wood_d", potion[0] - 0.2, potion[1] + 0.2, potion[2] - 0.2, potion[2] + 0.1, FZ - 0.26, FZ + 0.04,
         j=0.01)
    # paredes internas: lambri + friso + cimalha
    door_skip = (DOOR[0] - 0.4, DOOR[1] + 0.4, FZ, DOOR[3] + 0.4)
    va.wainscot(B, ip, "+y", Y0 + 1, X0 + 1, X1 - 1, FZ, skips=WIN_F + [door_skip], height=3.4,
                crown=(CZ - 1.0, CZ - 0.02))
    va.wainscot(B, ip, "-y", Y1 - 1, X0 + 1, X1 - 1, FZ, skips=WIN_B, height=3.4, crown=(CZ - 1.0, CZ - 0.02))
    va.wainscot(B, ip, "+x", X0 + 1, Y0 + 1.4, Y1 - 1.4, FZ, skips=WIN_S + [SVC_DOOR], height=3.4,
                crown=(CZ - 1.0, CZ - 0.02))
    va.wainscot(B, ip, "-x", X1 - 1, Y0 + 1.4, Y1 - 1.4, FZ, skips=WIN_S, height=3.4, crown=(CZ - 1.0, CZ - 0.02))
    # vigas do forro (a cada 6.5) com ripas
    x = X0 + 4.5
    while x < X1 - 3:
        B.bx(ip, "wood_d", x - 0.5, x + 0.5, Y0 + 1.0, Y1 - 1.0, CZ - 1.0, CZ + 0.05, j=0.02)
        x += 6.5
    for y in (8.0, 20.0, 32.0):
        B.bx(ip, "wood_d2", X0 + 1.0, X1 - 1.0, y - 0.25, y + 0.25, CZ - 0.5, CZ + 0.04, j=0.02)
    potion_counter(B)
    sectors(B)
    entrance(B)
    lights(B)


def bottle(B, p, cx, cy, z0, key, s=1.0, tall=False):
    """Frasco voxel: corpo colorido, ombro, gargalo de vidro, rolha. Penetra a base 0.05."""
    h = (1.3 if tall else 0.9) * s
    r = 0.36 * s
    B.bx(p, key, cx - r, cx + r, cy - r, cy + r, z0 - 0.05, z0 + h, j=0.01)
    B.bx(p, key, cx - r * 0.65, cx + r * 0.65, cy - r * 0.65, cy + r * 0.65, z0 + h - 0.02, z0 + h + 0.18 * s, j=0.01)
    B.bx(p, "glass", cx - 0.14 * s, cx + 0.14 * s, cy - 0.14 * s, cy + 0.14 * s, z0 + h + 0.1 * s, z0 + h + 0.5 * s,
         j=0.01)
    B.bx(p, "cork", cx - 0.12 * s, cx + 0.12 * s, cy - 0.12 * s, cy + 0.12 * s, z0 + h + 0.45 * s, z0 + h + 0.68 * s,
         j=0.01)


def potion_counter(B):
    bal = B.part(PFX + "Balcao")
    rng = B.rng
    cy0, cy1, ct = 29.2, 31.6, FZ + 3.3  # frente do balcao, fundo, tampo
    xa, xb = -11.0, 11.0
    # corpo: ripas verticais 2 tons, rodape de latao, tampo de marmore com borda
    B.bx(bal, "wood_d2", xa + 0.2, xb - 0.2, cy0 + 0.25, cy1, FZ - 0.05, ct - 0.25, j=0.02)
    x = xa + 0.25
    i = 0
    while x < xb - 0.3:
        B.ex(bal, "wood_l" if i % 2 else "wood_l2", x, min(x + 0.55, xb - 0.25), cy0 + 0.05, cy0 + 0.3, FZ + 0.45,
             ct - 0.3)
        x += 0.6
        i += 1
    B.bx(bal, "brass", xa + 0.15, xb - 0.15, cy0 - 0.02, cy0 + 0.4, FZ - 0.05, FZ + 0.45, j=0.01)
    B.bx(bal, "marble", xa - 0.2, xb + 0.2, cy0 - 0.35, cy1 + 0.1, ct - 0.3, ct, j=0.02)
    B.bx(bal, "marble_v", xa - 0.25, xb + 0.25, cy0 - 0.4, cy1 + 0.15, ct - 0.42, ct - 0.25, j=0.02)
    # painel frontal roxo com "POCOES"
    B.bx(bal, "purple", -4.0, 4.0, cy0 - 0.12, cy0 + 0.1, FZ + 1.0, ct - 0.7, j=0.01)
    va.text(B, bal, "p_gold", "-y", cy0 - 0.12, 0.0, FZ + 1.3, "POCOES", 0.22, -0.06, 0.06)
    # caixa registradora, balanca, frascos no tampo
    B.bx(bal, "iron", 6.0, 8.0, cy0 + 0.6, cy1 - 0.3, ct - 0.05, ct + 0.9, j=0.02)
    B.bx(bal, "brass", 6.2, 7.8, cy0 + 0.4, cy0 + 1.2, ct + 0.85, ct + 1.25, j=0.02)
    B.bx(bal, "p_green", 6.4, 7.6, cy0 + 0.5, cy0 + 0.66, ct + 0.3, ct + 0.7, j=0.01)
    B.bx(bal, "brass", -8.5, -6.5, cy0 + 0.5, cy0 + 2.0, ct - 0.05, ct + 0.2, j=0.02)
    B.bx(bal, "brass", -7.6, -7.4, cy0 + 1.1, cy0 + 1.3, ct + 0.15, ct + 1.6, j=0.01)
    B.bx(bal, "brass", -8.8, -6.2, cy0 + 1.1, cy0 + 1.3, ct + 1.5, ct + 1.7, j=0.01)
    for xx in (-8.6, -6.4):
        B.bx(bal, "brass", xx - 0.4, xx + 0.4, cy0 + 0.8, cy0 + 1.6, ct + 0.6, ct + 0.75, j=0.01)
        B.bx(bal, "brass", xx - 0.03, xx + 0.03, cy0 + 1.17, cy0 + 1.23, ct + 0.7, ct + 1.55, j=0.005)
    for i, xx in enumerate((-3.0, -1.6, 1.4, 2.8)):
        bottle(B, bal, xx, cy0 + 0.9, ct, POTIONS[i % len(POTIONS)], s=1.0, tall=(i % 2 == 0))
    coll("BalcaoPocoes", xa - 0.25, xb + 0.25, cy0 - 0.4, cy1 + 0.15, FZ, ct)
    # estante dos fundos: montantes, 4 prateleiras, frascos em 3 delas, coroamento com "POCOES"
    sy0, sy1 = 36.4, Y1 - 1.0
    sa, sb = -12.0, 12.0
    for x in (sa, -4.0, 4.0, sb):
        B.bx(bal, "wood_d", x - 0.3, x + 0.3, sy0, sy1 + 0.05, FZ - 0.05, FZ + 10.5, j=0.02)
    B.bx(bal, "wood_d2", sa, sb, sy1 - 0.3, sy1 + 0.04, FZ - 0.05, FZ + 10.5, j=0.02)
    shelves = (FZ + 0.6, FZ + 3.0, FZ + 5.4, FZ + 7.8)
    for z in shelves:
        B.bx(bal, "wood_l2", sa + 0.1, sb - 0.1, sy0 - 0.15, sy1, z - 0.25, z, j=0.02)
    for z in shelves[1:]:
        x = sa + 0.9
        while x < sb - 0.6:
            if abs(x - (-4.0)) > 0.75 and abs(x - 4.0) > 0.75:
                tall = rng.random() < 0.35
                bottle(B, bal, x, (sy0 + sy1) / 2, z, POTIONS[rng.randrange(len(POTIONS))], s=rng.uniform(0.85, 1.1),
                       tall=tall)
            x += rng.uniform(1.05, 1.35)
    B.bx(bal, "wood_d", sa - 0.4, sb + 0.4, sy0 - 0.4, sy1 + 0.05, FZ + 10.4, FZ + 11.0, j=0.02)
    B.bx(bal, "purple", -5.5, 5.5, sy0 - 0.5, sy0 - 0.25, FZ + 11.0, FZ + 12.8, j=0.01)
    B.bx(bal, "brass", -5.7, 5.7, sy0 - 0.45, sy0 - 0.2, FZ + 10.9, FZ + 12.95, j=0.01)
    va.text(B, bal, "cream", "-y", sy0 - 0.5, 0.0, FZ + 11.35, "POCOES", 0.22, -0.06, 0.06)
    coll("EstantePocoes", sa - 0.4, sb + 0.4, sy0 - 0.4, Y1, FZ, FZ + 11.0)
    # caldeirao borbulhante ao lado do balcao
    cx, cy = 14.0, 33.0
    B.disc(bal, "iron", cx, cy, 1.6, FZ + 0.4, FZ + 2.4)
    B.disc(bal, "iron", cx, cy, 1.8, FZ + 2.3, FZ + 2.6)
    B.disc(bal, "p_green", cx, cy, 1.45, FZ + 2.4, FZ + 2.7)
    for dx, dy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
        B.bx(bal, "iron", cx + dx - 0.25, cx + dx + 0.25, cy + dy - 0.25, cy + dy + 0.25, FZ - 0.05, FZ + 0.5, j=0.01)
    for dx, dy, dz in ((0.4, -0.3, 2.85), (-0.5, 0.4, 3.2), (0.1, 0.2, 3.6)):
        B.bx(bal, "p_green", cx + dx - 0.18, cx + dx + 0.18, cy + dy - 0.18, cy + dy + 0.18, FZ + dz - 0.18,
             FZ + dz + 0.18, j=0.01)
    B.light("Caldeirao", "PointLight", (cx, cy, FZ + 3.2), color="#7CFF8A", brightness=0.9, rng=9)
    coll("Caldeirao", cx - 1.8, cx + 1.8, cy - 1.8, cy + 1.8, FZ, FZ + 2.6)


def sectors(B):
    """Setores vazios para produtos futuros, cada um com placa 'EM BREVE'."""
    st = B.part(PFX + "Setores")
    # A) estante de parede (oeste): 3 prateleiras vazias com etiquetas em branco
    xw = X0 + 1.0
    ya, yb = 5.0, 21.0
    for y in (ya, (ya + yb) / 2, yb):
        B.bx(st, "wood_d", xw - 0.05, xw + 1.9, y - 0.3, y + 0.3, FZ - 0.05, FZ + 9.0, j=0.02)
    B.bx(st, "wood_d2", xw - 0.05, xw + 0.3, ya, yb, FZ + 3.4, FZ + 9.0, j=0.02)
    for z in (FZ + 0.5, FZ + 3.2, FZ + 5.6, FZ + 8.0):
        B.bx(st, "wood_l2", xw + 0.25, xw + 1.85, ya + 0.3, yb - 0.3, z - 0.22, z, j=0.02)
        y = ya + 1.2
        while y < yb - 0.8:
            if abs(y - (ya + yb) / 2) > 0.8:
                B.bx(st, "paper", xw + 1.8, xw + 1.92, y - 0.35, y + 0.35, z - 0.2, z + 0.02, j=0.005)
            y += 2.4
    sign_board(B, st, "+x", xw + 0.3, (ya + yb) / 2, FZ + 9.4)
    coll("EstanteOeste", xw, xw + 1.95, ya - 0.3, yb + 0.3, FZ, FZ + 9.0)
    # B) vitrines de vidro (leste): base de madeira, quadro, vidro, 2 prateleiras de vidro, ocas
    xe = X1 - 1.0
    for y0, y1 in ((5.0, 12.0), (14.0, 21.0)):
        B.bx(st, "wood_d2", xe - 2.6, xe + 0.05, y0, y1, FZ - 0.05, FZ + 2.6, j=0.02)
        B.bx(st, "brass", xe - 2.7, xe + 0.05, y0 - 0.1, y1 + 0.1, FZ + 2.55, FZ + 2.8, j=0.01)
        for yy in (y0, y1):
            for xx in (xe - 2.5, xe - 0.2):
                B.bx(st, "brass", xx - 0.12, xx + 0.12, yy - 0.12, yy + 0.12, FZ + 2.7, FZ + 6.6, j=0.01)
        B.bx(st, "brass", xe - 2.7, xe + 0.05, y0 - 0.15, y1 + 0.15, FZ + 6.5, FZ + 6.8, j=0.01)
        B.bx(st, "glass", xe - 2.55, xe - 2.45, y0 + 0.1, y1 - 0.1, FZ + 2.75, FZ + 6.55, j=0.01)
        for yy in (y0 + 0.02, y1 - 0.02):
            B.bx(st, "glass", xe - 2.4, xe - 0.25, yy - 0.05, yy + 0.05, FZ + 2.75, FZ + 6.55, j=0.01)
        for z in (FZ + 4.1, FZ + 5.4):
            B.bx(st, "glass", xe - 2.5, xe - 0.15, y0 + 0.04, y1 - 0.04, z, z + 0.08, j=0.01)
        ym = (y0 + y1) / 2
        B.bx(st, "black", xe - 2.68, xe - 2.5, ym - 0.3, ym + 0.3, FZ + 1.7, FZ + 2.1, j=0.005)  # fechadura
        coll(f"Vitrine_{int(y0)}", xe - 2.7, xe, y0 - 0.15, y1 + 0.15, FZ, FZ + 6.8)
    sign_board(B, st, "-x", xe - 0.3, 13.0, FZ + 8.4)
    # C) duas gondolas centrais de 3 degraus (vazias)
    for gx in (-8.0, 8.0):
        gy = 15.0
        B.bx(st, "wood_d", gx - 3.4, gx + 3.4, gy - 1.6, gy + 1.6, FZ - 0.05, FZ + 0.5, j=0.02)
        B.bx(st, "wood_l", gx - 3.2, gx + 3.2, gy - 1.4, gy + 1.4, FZ + 0.45, FZ + 2.0, j=0.02)
        B.bx(st, "wood_l2", gx - 3.3, gx + 3.3, gy - 1.5, gy + 1.5, FZ + 1.95, FZ + 2.2, j=0.02)
        B.bx(st, "wood_l", gx - 2.6, gx + 2.6, gy - 0.8, gy + 0.8, FZ + 2.15, FZ + 3.0, j=0.02)
        B.bx(st, "wood_l2", gx - 2.7, gx + 2.7, gy - 0.9, gy + 0.9, FZ + 2.95, FZ + 3.15, j=0.02)
        B.bx(st, "wood_l", gx - 1.6, gx + 1.6, gy - 0.4, gy + 0.4, FZ + 3.1, FZ + 3.9, j=0.02)
        for sx in (-1, 1):
            B.bx(st, "purple", gx - 3.45, gx + 3.45, gy + sx * 1.62 - 0.1, gy + sx * 1.62 + 0.1, FZ + 0.1, FZ + 0.4,
                 j=0.01)
        B.bx(st, "iron", gx - 0.1, gx + 0.1, gy - 0.1, gy + 0.1, FZ + 3.85, FZ + 5.4, j=0.01)
        hw = va.text_width("EM BREVE", 0.12) / 2 + 0.3
        B.bx(st, "chalk", gx - hw, gx + hw, gy - 0.12, gy + 0.12, FZ + 5.3, FZ + 6.5, j=0.01)
        B.bx(st, "wood_d", gx - hw - 0.15, gx + hw + 0.15, gy - 0.08, gy + 0.08, FZ + 5.15, FZ + 6.65, j=0.01)
        va.text(B, st, "chalkw", "-y", gy - 0.12, gx, FZ + 5.6, "EM BREVE", 0.12, -0.04, 0.03)
        va.text(B, st, "chalkw", "+y", gy + 0.12, gx, FZ + 5.6, "EM BREVE", 0.12, -0.04, 0.03)
        coll(f"Gondola_{int(gx)}", gx - 3.4, gx + 3.4, gy - 1.6, gy + 1.6, FZ, FZ + 3.9)
    # D) balcoes vazios nos cantos dos fundos
    for xa, xb in ((-24.0, -15.0), (17.0, 24.0)):
        y0, y1 = 28.5, 31.0
        B.bx(st, "wood_d2", xa, xb, y0 + 0.2, y1, FZ - 0.05, FZ + 3.0, j=0.02)
        x = xa + 0.1
        i = 0
        while x < xb - 0.3:
            B.ex(st, "wood_l" if i % 2 else "wood_l2", x, min(x + 0.55, xb - 0.1), y0 + 0.0, y0 + 0.25, FZ + 0.4,
                 FZ + 2.75)
            x += 0.6
            i += 1
        B.bx(st, "marble", xa - 0.2, xb + 0.2, y0 - 0.3, y1 + 0.1, FZ + 2.95, FZ + 3.3, j=0.02)
        B.bx(st, "brass", xa, xb, y0 - 0.05, y0 + 0.3, FZ - 0.05, FZ + 0.4, j=0.01)
        sign_board(B, st, "-y", y0 - 0.3, (xa + xb) / 2, FZ + 4.0, standing=True)
        coll(f"BalcaoVazio_{int(xa)}", xa - 0.2, xb + 0.2, y0 - 0.3, y1 + 0.1, FZ, FZ + 3.3)


def sign_board(B, p, face, fp, u, z0, standing=False):
    """Plaquinha de madeira com 'EM BREVE' (cartaz pendurado na parede ou de pe sobre balcao)."""
    w = va.text_width("EM BREVE", 0.1) + 0.6
    if standing:
        y = fp + 0.6
        B.bx(p, "wood_d", u - 0.1, u + 0.1, y - 0.1, y + 0.1, z0 - 0.75, z0 + 0.1, j=0.01)
        B.bx(p, "wood_d", u - w / 2, u + w / 2, y - 0.15, y + 0.15, z0, z0 + 1.2, j=0.01)
        va.text(B, p, "cream", "-y", y - 0.15, u, z0 + 0.3, "EM BREVE", 0.1, -0.04, 0.03)
        return
    B.fb(p, "wood_d", face, fp, u - w / 2, u + w / 2, -0.06, 0.25, z0, z0 + 1.4, j=0.01)
    B.fb(p, "brass", face, fp, u - w / 2 - 0.1, u + w / 2 + 0.1, -0.06, 0.15, z0 - 0.1, z0 + 1.5, j=0.01)
    va.text(B, p, "cream", face, fp + (0.25 if face in ("+x", "+y") else -0.25), u, z0 + 0.4, "EM BREVE", 0.1, -0.04,
            0.03)


def entrance(B):
    dec = B.part(PFX + "Decoracao")
    # tapete de entrada roxo com borda dourada
    B.bx(dec, "rug2", -4.2, 4.2, 1.8, 7.6, FZ - 0.04, FZ + 0.06, j=0.01)
    B.bx(dec, "rug", -3.9, 3.9, 2.1, 7.3, FZ + 0.02, FZ + 0.1, j=0.01)
    # plantas em vasos dos dois lados da entrada (dentro)
    for sx in (-1, 1):
        planter(B, dec, sx * 7.5, 3.0, FZ)
    # lousa de precos (em branco) e relogio na parede da frente (lado de dentro)
    B.fb(dec, "wood_d", "+y", Y0 + 1, 15.0, 21.0, -0.06, 0.2, 12.2, 15.0, j=0.01)
    B.fb(dec, "chalk", "+y", Y0 + 1, 15.3, 20.7, 0.1, 0.25, 12.45, 14.75, j=0.01)
    va.text(B, dec, "chalkw", "+y", Y0 + 1.25, 18.0, 13.9, "PRECOS", 0.12, -0.04, 0.03)
    for k in range(3):
        B.fb(dec, "chalkw", "+y", Y0 + 1, 15.8, 19.2 - k * 0.6, 0.2, 0.28, 13.4 - k * 0.3, 13.48 - k * 0.3, j=0.005)
    B.fb(dec, "brass", "+y", Y0 + 1, -18.6, -17.0, -0.06, 0.2, 12.6, 14.2, j=0.01)
    B.fb(dec, "cream", "+y", Y0 + 1, -18.4, -17.2, 0.1, 0.26, 12.8, 14.0, j=0.01)
    B.fb(dec, "black", "+y", Y0 + 1, -17.85, -17.75, 0.2, 0.3, 13.35, 13.9, j=0.005)
    # quadros na parede dos fundos (frascos pintados)
    for i, x in enumerate((-21.0, 21.0)):
        B.fb(dec, "wood_d", "-y", Y1 - 1, x - 1.8, x + 1.8, -0.06, 0.2, 7.5, 11.0, j=0.01)
        B.fb(dec, "paper", "-y", Y1 - 1, x - 1.5, x + 1.5, 0.1, 0.25, 7.8, 10.7, j=0.01)
        bkey = ("p_red", "p_blue")[i]
        B.fb(dec, bkey, "-y", Y1 - 1, x - 0.5, x + 0.5, 0.2, 0.3, 8.2, 9.4, j=0.005)
        B.fb(dec, "glass", "-y", Y1 - 1, x - 0.2, x + 0.2, 0.2, 0.3, 9.35, 10.1, j=0.005)
    # cesta de compras empilhada ao lado da porta
    for k in range(3):
        z = FZ + k * 0.5
        B.bx(dec, "purple", 4.6, 6.4, 6.0, 7.4, z - 0.02, z + 0.55, j=0.01)
        B.bx(dec, "purple_d", 4.7, 6.3, 6.1, 7.3, z + 0.5, z + 0.6, j=0.01)
    coll("Vasos_In", -8.6, -6.4, 1.9, 4.1, FZ, FZ + 2.2)
    coll("Vasos_In2", 6.4, 8.6, 1.9, 4.1, FZ, FZ + 2.2)


def lights(B):
    il = B.part(PFX + "Iluminacao")
    # pendentes de latao sobre o salao (2 fileiras) e sobre o balcao
    pts = [(x, y) for x in (-13.0, 0.0, 13.0) for y in (10.0, 20.0)] + [(-6.0, 30.4), (6.0, 30.4)]
    for i, (x, y) in enumerate(pts):
        drop = 4.5 if y > 25 else 3.6
        B.bx(il, "black", x - 0.06, x + 0.06, y - 0.06, y + 0.06, CZ - drop, CZ + 0.05, j=0.005)
        B.bx(il, "brass", x - 0.7, x + 0.7, y - 0.7, y + 0.7, CZ - drop - 0.6, CZ - drop + 0.05, j=0.01)
        B.bx(il, "lamp", x - 0.35, x + 0.35, y - 0.35, y + 0.35, CZ - drop - 0.95, CZ - drop - 0.55, j=0.01)
        B.bx(il, "brass", x - 0.25, x + 0.25, y - 0.25, y + 0.25, CZ - 0.12, CZ + 0.05, j=0.01)
        B.light(f"Pendente_{i:02d}", "PointLight", (x, y, CZ - drop - 1.2), color="#FFD9A0", brightness=1.3, rng=18)
    # fita de luz nas prateleiras de pocoes
    for z in (FZ + 3.0, FZ + 5.4, FZ + 7.8):
        B.bx(il, "lamp", -11.6, 11.6, 36.3, 36.5, z - 0.32, z - 0.24, j=0.005)
    B.light("Estante_Glow", "PointLight", (0.0, 35.5, FZ + 6.0), color="#C9A0FF", brightness=1.1, rng=12)
    B.light("Vitrines", "PointLight", (X1 - 2.5, 13.0, FZ + 5.0), color="#FFE7C2", brightness=0.8, rng=12)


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


def build():
    COLL.clear()
    col = _collection()
    B = va.Builder(PAL, no_studs=NO_STUDS, alpha=ALPHA, seed=41, mat_prefix="M_LM_lj_")
    structure(B)
    facade(B)
    sides(B)
    roof(B)
    sidewalk(B)
    interior(B)
    objs = B.finish(col, origin=ANCHOR, scale=S)
    for o in objs:
        o.rotation_euler = (0.0, 0.0, -math.pi / 2)
    bpy.context.view_layer.update()
    # luzes e colisao em coordenadas do Studio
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
            "prompt_OpenShop": [round(v, 3) for v in to_studio(0.0, 29.2 - 1.5, FZ + 3.0)],
            "safe_zone": {"center": [round(v, 3) for v in to_studio(0.0, 15.0, 11.0)], "size": [56.0, 26.0, 64.0]}}
    json.dump({"lights": lights_out, "meta": meta}, open(os.path.join(OUT, "loja_lights.json"), "w"), indent=1)
    json.dump(col_out, open(os.path.join(OUT, "loja_collision.json"), "w"), indent=1)
    return objs
