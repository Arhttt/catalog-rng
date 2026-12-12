"""Biblioteca V2 "PUBLIC LIBRARY" (Catalog RNG) - substitui a Biblioteca de enxaimel no mesmo lote, em escala final 1:1.

Referencia: biblioteca publica Beaux-Arts americana em estilo brinquedo voxel (igual ao Cafe V2): pedra creme lisa,
base de tijolo vermelho com janelinhas de porao gradeadas, portico central com 6 colunas lisas e frontao, friso
"PUBLIC LIBRARY" entre dois livros abertos, faixas vermelha/azul, janelas em arco nos 2 andares com peitoril liso,
platibanda lisa, telhado de cobre verde em aguas baixas com claraboia longa, leoes deitados e lampioes em postes.

Ficha (desenho em studs = studs do Studio; frente voltada para -y; z = 0 no chao da praca):
  predio 64 x 44 (x -32..32, y 8..52). Piso do terreo FZ 6 (base de tijolo 0..5 + faixa de pedra 5..6).
  Laje do 1o andar 19.4..20 (vazio do salao x -11..11, y 12..47 = pe-direito duplo); forro/terraco 32..33;
  cornija 32..33.5, platibanda ate 35.5 + capa 36. Telhado de cobre em 4 degraus (33..37.8) com claraboia.
  Portico x -17..17, y 3..8: 6 colunas (diametro 2.5) em x +-5.25, +-11.25, +-15.5; entablamento 29.5..34;
  frontao em 7 degraus ate ~41. Porta de bronze 8 x 11 (x -4..4, z 6..17) + bandeira em arco ate 21.
  Escadaria x -10..10, y -9..3: 8 degraus de 0.75 x 1.5 (sobe 6 = o piso). Rampa invisivel de colisao.
  Interior: salao central de pe-direito duplo sob a claraboia (mesas compridas, lustre, estantes do chao ao
  teto no fundo e na frente), mezanino em volta (guarda-corpo), escada interna de 14 degraus 1.0 x 1.43;
  alas com fileiras de estantes atras das janelas (o interior aceso aparece de fora); Sala da Colecao na ala
  leste do terreo (x 18..31, y 31..51) com as 12 vagas do library_og_items antigo.
Pecas repetidas (janelas, colunas, estantes, mesas, cadeiras, bancos, postes, lampioes, leoes) sao PROTOTIPOS
exportados uma vez e instanciados no Studio pelas posicoes de biblioteca_v2_placements.json.

Mapa: mesma ancora LM_Library_MapAnchor (Blender (-1388, -372, 16.793), rotacao 158 graus).
  Studio (pos) = Blender / 1.1 com eixos (x, z, -y). Sem o x1.3 no Studio para este landmark (escala 1).
Uso (MCP):      import biblioteca_v2 as L; L.build(dev=True)   # dev: na origem, escala 1, sem rotacao
                L.build()                                      # no mapa (COL_Map_V2_LM_BibliotecaV2) + JSONs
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
COL_NAME = "COL_Map_V2_LM_BibliotecaV2"
PROTO_COL = "COL_BibliotecaV2_Protos"
INST_COL = "COL_BibliotecaV2_Inst"
PFX = "SM_MapV2_LM_BibliotecaV2_"
PPFX = "SM_BibliotecaV2_Proto_"
S = 1.1
THETA = math.radians(158.0)
ANCHOR = (-1388.0, -372.0, 16.793)  # Blender (LM_Library_MapAnchor)
STUDIO0 = (ANCHOR[0] / S, ANCHOR[2] / S, -ANCHOR[1] / S)  # ancora no Studio

X0, X1, Y0, Y1 = -32.0, 32.0, 8.0, 52.0
FZ, SL0, SL1, RZ0, RZ1 = 6.0, 17.4, 18.0, 28.0, 29.0  # terreo 12, 1o andar 10 (rev. 2: mais baixo)
PAR1, PAV_TOP = 31.0, 32.0  # platibanda das alas recuadas / dos blocos salientes
VOID = (-11.0, 11.0, 12.0, 47.0)  # vazio do salao (pe-direito duplo)
SKY = (-6.0, 6.0, 15.0, 45.0)  # poco de luz (furo no forro)
SKY_BAND = (-6.0, 6.0, 12.0, 48.0)  # faixa de vidro continua no telhado
PORT = (-17.0, 17.0, 3.0, 8.0)  # portico (podio)
COLS_X = (-15.5, -11.25, -5.25, 5.25, 11.25, 15.5)
COL_Y, COL_R = 5.0, 1.25
ENT0, ENT1 = 27.0, 31.5  # entablamento do portico
STAIR = (-10.0, 10.0, -9.0, 3.0)  # escadaria externa
ST_N, ST_RISE, ST_RUN = 8, 0.75, 1.5
CHEEK = (10.0, 14.5, -3.0, 3.0)  # blocos laterais altos (topo = FZ) com lampioes; espelhado em -x
PED = (10.0, 15.8, -13.4, -3.2, 4.2)  # pedestais dos leoes (x0, x1, y0, y1, topo); espelhado
DOOR = (-4.0, 4.0, FZ, 15.5)
FAN_TOP = 18.5
IST = (-10.5, 9.5, 43.5, 47.0, 12)  # escada interna (x0, x1, y0, y1, degraus de 1.0)
LAND = (9.5, 11.0, 43.5, 47.0)
COLL_ROOM = (18.0, 31.0, 34.0, 51.0)  # Sala da Colecao
CH_Z = 22.5  # aro do lustre
# predio deslocado dentro do lote (desenho = predio; lote = fundacao antiga): libera a vista da cachoeira e
# deixa a praca encostar no topo da escadaria larga da fundacao (lote x -20.5..16.9 em y -17.9)
SHIFT = (5.0, 6.0)
LOT = (-52.8, 49.2, -17.9, 66.5)  # topo da fundacao do mapa, coordenadas do lote
FOUND = (LOT[0] - SHIFT[0], LOT[1] - SHIFT[0], LOT[2] - SHIFT[1], LOT[3] - SHIFT[1])
PLAZA = (-27.0, 29.0, FOUND[2] + 1.6, 3.0)
PLAZA_STEP = (-27.0, 29.0, FOUND[2], FOUND[2] + 1.6)  # degrau baixo ate o topo da escadaria antiga
GZ0, GZ1 = -0.6, 0.0
SAFE = (-37.0, 39.0, FOUND[2] - 1.0, 58.0)  # zona segura PvP (predio + escadaria + praca)

WIN_W = 4.6  # janelas largas em arco (rev. 2)
WG_Z, WG_H = 7.5, 8.0  # janela do terreo (base, altura com arco)
WU_Z, WU_H = 19.5, 6.5  # janela do 1o andar
FACE_FP = {"-y": Y0, "+y": Y1, "-x": X0, "+x": X1}
OUTS = {"-y": -1.0, "+y": 1.0, "-x": -1.0, "+x": 1.0}
_SIDE = ((8.0, 15.5, 1.2, (11.75,), ()), (15.5, 24.5, 0.0, (20.0,), ()), (24.5, 35.5, 0.8, (30.0,), ()),
         (35.5, 44.5, 0.0, (40.0,), ()), (44.5, 52.0, 1.2, (48.25,), ()))
# segmentos de fachada: (face, u0, u1, saliencia, janelas, arcos cegos). Saliencia > 0 = bloco avancado.
SEGS = (
    ("-y", -32.0, -24.5, 1.2, (-28.25,), ()), ("-y", -24.5, -17.0, 0.0, (-20.75,), ()),
    ("-y", -17.0, 17.0, 0.0, (-13.2, 13.2), ()),
    ("-y", 17.0, 24.5, 0.0, (20.75,), ()), ("-y", 24.5, 32.0, 1.2, (28.25,), ()),
    ("+y", -32.0, -24.5, 1.2, (-28.25,), ()), ("+y", -24.5, -17.0, 0.0, (-20.75,), ()),
    ("+y", -17.0, 17.0, 1.0, (-12.0, 12.0), (0.0,)),
    ("+y", 17.0, 24.5, 0.0, (20.75,), ()), ("+y", 24.5, 32.0, 1.2, (28.25,), ()),
) + tuple(("-x",) + t for t in _SIDE) + tuple(("+x",) + t for t in _SIDE)

PAL = {
    "cr1": ("E8DCC0", 0.75), "cr2": ("D9C8A2", 0.76), "cr3": ("C4AF86", 0.78), "crd": ("A8916A", 0.8),
    "br1": ("A8432F", 0.8), "br2": ("8E3626", 0.82), "br3": ("B04A34", 0.8),
    "cu1": ("5E9A84", 0.55), "cu2": ("4E846F", 0.57), "cu3": ("6FAE97", 0.55), "cud": ("3F6B5A", 0.6),
    "sky": ("2C3540", 0.15), "glass": ("E4E8E5", 0.05),
    "wd1": ("5A3A24", 0.7), "wd2": ("6E4A2E", 0.68), "wd3": ("3E2718", 0.72),
    "fl1": ("8A5E3A", 0.7), "fl2": ("7A5032", 0.72), "fl3": ("966842", 0.7),
    "m1": ("EDE6D6", 0.5), "m2": ("8C7B68", 0.5),
    "brz": ("8C6A3A", 0.35), "brz2": ("6E5230", 0.4), "blk": ("232323", 0.5), "blk2": ("343434", 0.5),
    "ban_r": ("9E2B2B", 0.8), "ban_b": ("2B3A67", 0.8), "txt": ("3A3530", 0.8),
    "lamp": ("FFC870", 0.3), "shade": ("2F6B3A", 0.45), "gold": ("D4A62A", 0.3),
    "bk1": ("7A2630", 0.8), "bk2": ("2F5A3A", 0.8), "bk3": ("2B3A67", 0.8), "bk4": ("6B4428", 0.8),
    "bk5": ("B8913A", 0.8), "bk6": ("D9CDB0", 0.8), "bk7": ("5A2340", 0.8), "bk8": ("55653A", 0.8),
    "bk9": ("8E3626", 0.8),
    "ln1": ("D9D2C0", 0.85), "ln2": ("C7BFAC", 0.86), "ln3": ("B5AD99", 0.87),
    "bust": ("ECE7DC", 0.6), "velvet": ("7A2030", 0.9), "rug": ("7A3B32", 0.95), "rug2": ("C9A26B", 0.95),
    "pv1": ("C9C6BF", 0.9), "pv2": ("BDB9B1", 0.9), "pv3": ("B0ABA2", 0.9), "pv_d": ("9A958C", 0.92),
    "st1": ("8E8A82", 0.92), "st2": ("7A766F", 0.93), "st3": ("9C978E", 0.9),
    "gm": ("56963A", 0.8), "gs": ("63A643", 0.78), "gd": ("498430", 0.82),  # = M_Barrier_Grass* do mapa
    "gt1": ("7FAE3A", 0.7), "gt2": ("9DC24B", 0.7), "soil": ("4B3424", 0.95),
    "fo": ("F29A3A", 0.6), "fp": ("E889C8", 0.6), "fr": ("E8575A", 0.6), "fy": ("F5D33B", 0.6), "fw": ("F0F2F5", 0.6),
    "ol1": ("244218", 0.8), "ol2": ("345E22", 0.8), "ol3": ("4B7D2D", 0.78), "ol4": ("659938", 0.75),
    "ol5": ("82B544", 0.72), "ob1": ("3B281B", 0.85), "ob2": ("593C27", 0.85), "ob3": ("724F34", 0.85),
    "rack": ("2F7A4A", 0.5),
}
STUDS = {"pv1", "pv2", "pv3", "gm", "gs", "gd"}  # regra 4: studs so no chao
NO_STUDS = set(PAL) - STUDS
ALPHA = {"glass": 0.2, "sky": 0.75}
BOOKS = ("bk1", "bk2", "bk3", "bk4", "bk5", "bk6", "bk7", "bk8", "bk9")
BR = {"bricks": ("br1", "br2", "br3"), "brick_dark": "br2"}

COLL = []  # (nome, x0, x1, y0, y1, z0, z1)
RAMPS = []  # (nome, x0, x1, y0, y1, z_ini, z_fim, eixo)  rampa sobe de *0 para *1 no eixo
PLACE = []  # (prototipo, x, y, z, psi_graus)
LIGHTS = []  # (nome, tipo, pos, cor, brilho, alcance, extra)
SLOTS = []  # vagas da colecao (formato do library_og_items.json)


def coll(name, x0, x1, y0, y1, z0, z1):
    COLL.append((name, min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)))


def ramp(name, x0, x1, y0, y1, z0, z1, axis):
    RAMPS.append((name, x0, x1, y0, y1, z0, z1, axis))


def lt(name, kind, pos, color="#FFC870", br=1.0, rng=14.0, **kw):
    LIGHTS.append((name, kind, pos, color, br, rng, kw))


def rot2(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def psi_for(lx, ly):
    """Rotacao do prototipo (frente = -y local) para olhar na direcao (lx, ly)."""
    return round(math.degrees(math.atan2(lx, -ly)), 3)


FACE_PSI = {"-y": 0.0, "+y": 180.0, "-x": -90.0, "+x": 90.0}


def to_studio(x, y, z):
    x, y = x + SHIFT[0], y + SHIFT[1]
    c, s = math.cos(THETA), math.sin(THETA)
    return (STUDIO0[0] + (c * x - s * y), STUDIO0[1] + z, STUDIO0[2] - (s * x + c * y))


def dir_studio(lx, ly):
    c, s = math.cos(THETA), math.sin(THETA)
    return (c * lx - s * ly, 0.0, -(s * lx + c * ly))


def coll_wall(name, axis, u0, u1, t0, t1, z0, z1, holes=()):
    for a0, a1, b0, b1 in va.rect_minus(u0, u1, z0, z1, holes):
        if axis == 0:
            coll(name, a0, a1, t0, t1, b0, b1)
        else:
            coll(name, t0, t1, a0, a1, b0, b1)


# ============================================================================= aberturas por fachada
def seg_geom(seg):
    """(fp_externo, u0, u1 com o canto envolvido) de um segmento de fachada."""
    face, u0, u1, pr = seg[0], seg[1], seg[2], seg[3]
    fp = FACE_FP[face] + OUTS[face] * pr
    if pr > 0 and face in ("-y", "+y"):  # blocos de canto da frente/fundo envolvem o canto da lateral
        if u0 <= X0:
            u0 -= 1.2
        if u1 >= X1:
            u1 += 1.2
    return fp, u0, u1


def win_list():
    """[(face, fp_externo, u, z0, h, w)] de todas as janelas instanciadas."""
    out = []
    for seg in SEGS:
        fp = seg_geom(seg)[0]
        for u in seg[4]:
            out.append((seg[0], fp, u, WG_Z, WG_H, WIN_W))
            out.append((seg[0], fp, u, WU_Z, WU_H, WIN_W))
    return out


def holes_for(face, u0=-1e9, u1=1e9):
    hs = [(u - w / 2, u + w / 2, z0, z0 + h) for f, _fp, u, z0, h, w in win_list() if f == face and u0 < u < u1]
    if face == "-y" and u0 < 0 < u1:
        hs.append((DOOR[0], DOOR[1], DOOR[2], FAN_TOP))
    return hs


# ============================================================================= estrutura
def structure(B):
    est = B.part(PFX + "Estrutura")
    walls = ((0, X0, X1, Y0, Y0 + 1, "-y"), (0, X0, X1, Y1 - 1, Y1, "+y"),
             (1, Y0 + 1, Y1 - 1, X0, X0 + 1, "-x"), (1, Y0 + 1, Y1 - 1, X1 - 1, X1, "+x"))
    for axis, u0, u1, t0, t1, face in walls:
        va.wall(B, est, "cr1", axis, u0, u1, t0, t1, 0.0, PAR1, holes_for(face))
    coll_wall("ParedeFrente", 0, X0, X1, Y0, Y0 + 1, 0.0, PAR1, [(DOOR[0], DOOR[1], DOOR[2], FAN_TOP)])
    coll_wall("ParedeFundos", 0, X0, X1, Y1 - 1, Y1, 0.0, PAR1)
    coll_wall("ParedeOeste", 1, Y0 + 1, Y1 - 1, X0, X0 + 1, 0.0, PAR1)
    coll_wall("ParedeLeste", 1, Y0 + 1, Y1 - 1, X1 - 1, X1, 0.0, PAR1)
    # blocos salientes (cantos, centro das laterais e do fundo): casca com os mesmos vaos das janelas
    sal = B.part(PFX + "Fachada_Blocos")
    for seg in SEGS:
        face, pr = seg[0], seg[3]
        if pr <= 0:
            continue
        fp, u0, u1 = seg_geom(seg)
        base = FACE_FP[face]
        t0, t1 = sorted((base, fp))
        axis = 0 if face in ("-y", "+y") else 1
        hs = holes_for(face, seg[1], seg[2])
        va.wall(B, sal, "br2", axis, u0, u1, t0, t1, 0.0, 5.0, hs)
        va.wall(B, sal, "cr1", axis, u0, u1, t0, t1, 5.0, PAV_TOP, hs)
        coll_wall("Bloco", axis, u0, u1, t0, t1, 0.0, PAV_TOP, hs)
    ix0, ix1, iy0, iy1 = X0 + 1, X1 - 1, Y0 + 1, Y1 - 1
    B.ex(est, "st2", ix0, ix1, iy0, iy1, 0.0, FZ - 0.3)  # enchimento sob o piso
    coll("Piso", ix0, ix1, iy0, iy1, 0.0, FZ)
    for a0, a1, b0, b1 in va.rect_minus(ix0, ix1, iy0, iy1, [VOID]):
        B.ex(est, "cr2", a0, a1, b0, b1, SL0, SL1 - 0.3)
        coll("Laje", a0, a1, b0, b1, SL0, SL1)
    for a0, a1, b0, b1 in va.rect_minus(ix0, ix1, iy0, iy1, [SKY]):
        B.ex(est, "cr2", a0, a1, b0, b1, RZ0, RZ1)
    coll("Forro", ix0, ix1, iy0, iy1, RZ0, RZ1 + 1.0)


def planks(B, p, area, z0, z1, holes=(), keys=("fl1", "fl2", "fl3")):
    """Tabuas de 1 x 6 ao longo de x, emendas desencontradas, junta 0.08."""
    a0, a1, b0, b1 = area
    y, row = b0, 0
    while y < b1 - 0.1:
        x = a0 - (3.0 if row % 2 else 0.0) - (1.5 if row % 3 == 2 else 0.0)
        while x < a1 - 0.1:
            xa, xb, ya, yb = max(x, a0) + 0.04, min(x + 6.0, a1) - 0.04, y + 0.04, min(y + 1.0, b1) - 0.04
            for q in va.rect_minus(xa, xb, ya, yb, holes, g=0.04):
                if q[1] - q[0] > 0.3 and q[3] - q[2] > 0.3:
                    B.ex(p, keys[B.rng.randrange(3)], q[0], q[1], q[2], q[3], z0, z1)
            x += 6.0
        y += 1.0
        row += 1


def floors(B):
    pis = B.part(PFX + "Interior_Piso")
    ix0, ix1, iy0, iy1 = X0 + 1, X1 - 1, Y0 + 1, Y1 - 1
    hall = (-11.0, 11.0, iy0, iy1)
    va.checker_floor(B, pis, hall, FZ - 0.3, FZ, keys=("m1", "m2"), tile=2.0, origin=(-11.0, iy0))
    planks(B, pis, (ix0, ix1, iy0, iy1), FZ - 0.3, FZ, holes=[hall])
    # tapete vermelho da porta ate as mesas
    B.bx(pis, "rug", -3.0, 3.0, 9.4, 16.0, FZ - 0.05, FZ + 0.08, j=0.01)
    B.bx(pis, "rug2", -2.6, 2.6, 9.8, 15.6, FZ + 0.03, FZ + 0.1, j=0.01)
    up = B.part(PFX + "Interior_PisoSup")
    planks(B, up, (ix0, ix1, iy0, iy1), SL1 - 0.3, SL1, holes=[VOID])


# ============================================================================= fachada
def pil(B, p, face, fp, u, z0, z1, w=1.2, proud=0.35, key="cr2"):
    """Pilastra lisa com base e capitel em 2 degraus."""
    B.fb(p, key, face, fp, u - w / 2, u + w / 2, -0.06, proud, z0, z1, exact=False)
    B.fb(p, "cr3", face, fp, u - w / 2 - 0.15, u + w / 2 + 0.15, -0.06, proud + 0.15, z0, z0 + 0.6, exact=False)
    B.fb(p, "cr3", face, fp, u - w / 2 - 0.12, u + w / 2 + 0.12, -0.06, proud + 0.12, z1 - 0.9, z1 - 0.5,
         exact=False)
    B.fb(p, "cr2", face, fp, u - w / 2 - 0.3, u + w / 2 + 0.3, -0.06, proud + 0.3, z1 - 0.55, z1, exact=False)


def arch_rows(w, n=6):
    """Arco de volta inteira em n fiadas: [(dz0, dz1 a partir do topo, meia-abertura)]."""
    r = w / 2
    rows = []
    for k in range(n):
        za, zb = k * r / n, (k + 1) * r / n
        y = r - (za + zb) / 2
        rows.append((za, zb, math.sqrt(max(r * r - y * y, 0.0))))
    return rows


def arch_frame(B, p, face, fp, u, z0, h, w, key="cr3", n0=-0.06, n1=0.3, blind=False):
    """Moldura em arco (ombreiras + arco em degraus + pedra-chave); blind = arco cego com painel escuro."""
    hw = w / 2
    zs = z0 + h - hw
    if blind:
        B.fb(p, "crd", face, fp, u - hw, u + hw, -0.06, 0.04, z0, zs, exact=False)
        for za, zb, op in arch_rows(w):
            B.fb(p, "crd", face, fp, u - op, u + op, -0.06, 0.04, z0 + h - zb, z0 + h - za, exact=False)
    B.fb(p, key, face, fp, u - hw - 0.5, u - hw + 0.02, n0, n1, z0 - 0.1, zs + 0.05, exact=False)
    B.fb(p, key, face, fp, u + hw - 0.02, u + hw + 0.5, n0, n1, z0 - 0.1, zs + 0.05, exact=False)
    for za, zb, op in arch_rows(w):
        a, b = op - 0.05, min(op + 0.5, hw + 0.5)
        B.fb(p, key, face, fp, u - b, u - a, n0, n1, z0 + h - zb, z0 + h - za + 0.05, exact=False)
        B.fb(p, key, face, fp, u + a, u + b, n0, n1, z0 + h - zb, z0 + h - za + 0.05, exact=False)
    B.fb(p, "cr2", face, fp, u - 0.95, u + 0.95, n0 + 0.02, n1 + 0.15, z0 + h - 0.45, z0 + h + 0.6, exact=False)


def facade(B):
    fac = B.part(PFX + "Fachada")
    base = B.part(PFX + "Fachada_Base")
    for seg in SEGS:
        face, su0, su1, pr, wins, blinds = seg
        fp, u0, u1 = seg_geom(seg)
        front_center = face == "-y" and su0 <= PORT[0] and su1 >= PORT[1]
        # base de tijolo + janelinhas de porao gradeadas
        if not front_center:
            skips = [(u - 1.2, u + 1.2, 1.3, 3.7) for u in wins]
            va.brick_face(B, base, face, fp, u0 + 0.19, u1 - 0.12, 0.03, 5.0, skips=skips, proud=0.15, ground=1.8,
                          style=BR)
            for u in wins:
                B.fb(base, "blk", face, fp, u - 1.1, u + 1.1, -0.06, 0.05, 1.4, 3.6, exact=False)
                B.fb(base, "cr3", face, fp, u - 1.3, u + 1.3, -0.06, 0.3, 1.1, 1.45, exact=False)
                for k in range(4):
                    uu = u - 0.75 + k * 0.5
                    B.fb(base, "blk2", face, fp, uu - 0.07, uu + 0.07, 0.0, 0.18, 1.4, 3.6, j=0.01)
        ext = 0.35 if pr > 0 else 0.0
        if not front_center:
            B.fb(fac, "cr3", face, fp, u0 - ext, u1 + ext, -0.08, 0.35, 5.0, FZ, exact=False)  # embasamento
            B.fb(fac, "cr2", face, fp, u0 - ext, u1 + ext, -0.08, 0.4, SL0 - 0.4, SL0 + 0.45, exact=False)  # faixa
            # pilastras entre as aberturas (e nas bordas, se o segmento for largo)
            items = sorted(list(wins) + list(blinds))
            pu = [(a + b) / 2 for a, b in zip(items, items[1:])]
            if su1 - su0 >= 9.0:
                pu += [su0 + 0.7, su1 - 0.7]
            for u in pu:
                pil(B, fac, face, fp, u, FZ, SL0 - 0.4)
                pil(B, fac, face, fp, u, SL0 + 0.45, RZ0)
            for u in blinds:
                for z0, h in ((WG_Z, WG_H), (WU_Z, WU_H)):
                    arch_frame(B, fac, face, fp, u, z0, h, WIN_W, blind=True)
            # cornija em 3 degraus + capa da platibanda
            top = PAV_TOP if pr > 0 else PAR1
            for (h, n), key, z in (((0.5, 0.35), "cr2", RZ0), ((0.5, 0.6), "cr3", RZ0 + 0.45),
                                   ((0.6, 0.9), "cr2", RZ0 + 0.9)):
                e = n if pr > 0 else 0.0
                B.fb(fac, key, face, fp, u0 - e, u1 + e, -0.09, n, z, z + h, exact=False)
            B.fb(fac, "cr2", face, fp, u0 - ext, u1 + ext, -0.09, 0.3, top - 0.05, top + 0.55, exact=False)
    # capa da platibanda por dentro (anel) - o telhado aparece por cima
    for a0, a1, b0, b1 in ((X0, X1, Y0, Y0 + 1.4), (X0, X1, Y1 - 1.4, Y1), (X0, X0 + 1.4, Y0 + 1.4, Y1 - 1.4),
                           (X1 - 1.4, X1, Y0 + 1.4, Y1 - 1.4)):
        B.bx(fac, "cr3", a0 + 0.1, a1 - 0.1, b0 + 0.1, b1 - 0.1, PAR1 - 0.05, PAR1 + 0.3, j=0.02)


# ============================================================================= portico, porta, faixas, texto
def book_icon(B, p, face, fp, uc, zc, key="txt", n0=-0.06, n1=0.12, s=0.3):
    """Livro aberto pixel (11 x 6 px)."""
    rows = ["01110001110", "10001010001", "10001010001", "10001010001", "11111011111", "00000100000"]
    for r, row in enumerate(rows):
        z = zc + (2.5 - r) * s
        k0 = None
        for i, bit in enumerate(row + "0"):
            if bit == "1" and k0 is None:
                k0 = i
            elif bit != "1" and k0 is not None:
                a, b = uc + (k0 - 5.5) * s, uc + (i - 5.5) * s
                B.fb(p, key, face, fp, a + 0.01, b - 0.01, n0, n1, z + 0.01, z + s - 0.01, exact=True)
                k0 = None


def portico(B):
    por = B.part(PFX + "Portico")
    x0, x1, y0, y1 = PORT
    B.ex(por, "cr3", x0, x1, y0, y1, 0.0, FZ - 0.4)  # podio
    B.bx(por, "cr2", x0 - 0.3, x1 + 0.3, y0 - 0.3, y1, FZ - 0.4, FZ, j=0.02)  # beiral do podio
    coll("Podio", x0, x1, y0, y1, 0.0, FZ)
    for x in COLS_X:
        PLACE.append(("Coluna", x, COL_Y, FZ, 0.0))
        coll("Coluna", x - COL_R, x + COL_R, COL_Y - COL_R, COL_Y + COL_R, FZ, ENT0)
    # entablamento: arquitrave, friso com texto, cornija
    B.ex(por, "cr2", x0 - 0.5, x1 + 0.5, y0 + 0.5, Y0, ENT0, ENT0 + 1.0)
    B.ex(por, "cr1", x0 - 0.5, x1 + 0.5, y0 + 0.5, Y0, ENT0 + 1.0, ENT1 - 1.0)
    B.ex(por, "cr3", x0 - 0.9, x1 + 0.9, y0 + 0.1, Y0, ENT1 - 1.0, ENT1 - 0.45)
    B.ex(por, "cr2", x0 - 1.2, x1 + 1.2, y0 - 0.2, Y0, ENT1 - 0.45, ENT1)
    B.bx(por, "cr3", x0 - 0.6, x1 + 0.6, y0 + 0.3, y0 + 0.62, ENT0 + 0.95, ENT0 + 1.15, j=0.02)  # filete
    coll("Entablamento", x0 - 1.2, x1 + 1.2, y0 - 0.2, Y0 + 0.5, ENT0, ENT1)
    fy = y0 + 0.5
    va.text(B, por, "txt", "-y", fy, 0.0, ENT0 + 1.35, "PUBLIC LIBRARY", 0.4, -0.06, 0.1)
    for uc in (-14.2, 14.2):
        book_icon(B, por, "-y", fy, uc, ENT0 + 2.2, s=0.36)
    # frontao triangular "liso": 16 fiadas de 0.5, tympano recuado, moldura inclinada saliente, cobre em cima
    hw0, n_r, rise = x1 + 1.2, 16, 0.5
    for i in range(n_r):
        z = ENT1 + i * rise
        hw = hw0 * (1.0 - (i + 1) / (n_r + 1))
        if hw > 1.7:
            B.bx(por, "cr1", -hw + 1.5, hw - 1.5, y0 + 1.0, Y0 + 4.0, z, z + rise, j=0.02)
        for sg in (-1, 1):
            a, b = sorted((sg * (hw - 1.6), sg * (hw + 0.45)))
            B.bx(por, "cr2", a, b, y0 - 0.2, Y0 + 4.2, z - 0.02, z + rise + 0.02, j=0.02)
            c, d = sorted((sg * (hw - 0.2), sg * (hw + 0.5)))
            B.bx(por, "cu1" if i % 2 else "cu2", c, d, y0 + 0.4, Y0 + 4.1, z + rise - 0.05, z + rise + 0.15,
                 j=0.02)
    zt = ENT1 + n_r * rise
    B.bx(por, "cr2", -0.9, 0.9, y0 - 0.2, Y0 + 4.2, zt - 0.05, zt + 0.5, j=0.02)
    book_icon(B, por, "-y", y0 + 1.0, 0.0, ENT1 + 2.3, key="crd", s=0.42)  # medalhao no tympano
    # teto do portico (soffit) com caixotoes
    B.ex(por, "cr2", x0 - 0.5, x1 + 0.5, y0 + 0.5, Y0, ENT0 - 0.3, ENT0)
    # porta de bronze 8 x 11 com bandeira em arco
    dx0, dx1, dz0, dz1 = DOOR
    m = (dx0 + dx1) / 2
    B.fb(por, "cr2", "-y", Y0, dx0 - 0.9, dx0 + 0.05, -0.06, 0.4, dz0, FAN_TOP + 0.4, exact=False)
    B.fb(por, "cr2", "-y", Y0, dx1 - 0.05, dx1 + 0.9, -0.06, 0.4, dz0, FAN_TOP + 0.4, exact=False)
    B.fb(por, "cr2", "-y", Y0, dx0 - 0.9, dx1 + 0.9, -0.06, 0.55, FAN_TOP + 0.35, FAN_TOP + 1.2, exact=False)
    B.fb(por, "cr3", "-y", Y0, m - 0.7, m + 0.7, 0.5, 0.75, FAN_TOP - 0.2, FAN_TOP + 1.4, j=0.02)  # pedra-chave
    for a, b in ((dx0, m - 0.04), (m + 0.04, dx1)):
        B.fb(por, "brz2", "-y", Y0, a, b, -0.8, -0.5, dz0, dz1, exact=False)
        for za, zb in ((dz0 + 0.8, dz0 + 4.8), (dz0 + 5.6, dz1 - 0.8)):
            B.fb(por, "brz", "-y", Y0, a + 0.5, b - 0.5, -0.55, -0.35, za, zb, j=0.015)
        hx = b - 0.45 if a < m else a + 0.45
        B.fb(por, "gold", "-y", Y0, hx - 0.12, hx + 0.12, -0.4, -0.15, dz0 + 4.8, dz0 + 6.4, j=0.01)
    B.fb(por, "brz", "-y", Y0, dx0, dx1, -0.85, -0.45, dz1 - 0.05, dz1 + 0.4, exact=False)
    B.fb(por, "glass", "-y", Y0, dx0, dx1, -0.65, -0.58, dz1 + 0.4, FAN_TOP, exact=False)
    rows = ((0.0, 0.8), (0.8, 1.6), (1.6, 2.4))  # arco em degraus (infill creme nos cantos)
    for k, (za, zb) in enumerate(rows):
        w = (2.4, 1.3, 0.5)[k]
        B.fb(por, "cr1", "-y", Y0, dx0, dx0 + w, -1.0, -0.04, FAN_TOP - zb, FAN_TOP - za, exact=False)
        B.fb(por, "cr1", "-y", Y0, dx1 - w, dx1, -1.0, -0.04, FAN_TOP - zb, FAN_TOP - za, exact=False)
    for k in range(1, 4):  # raios da bandeira
        u = dx0 + k * 2.0
        B.fb(por, "brz", "-y", Y0, u - 0.1, u + 0.1, -0.7, -0.5, dz1 + 0.4, FAN_TOP - 0.3, j=0.01)
    B.fb(por, "cr3", "-y", Y0, dx0 - 0.6, dx1 + 0.6, -0.06, 0.6, dz0 - 0.05, dz0 + 0.25, j=0.02)  # soleira
    # faixas vermelha e azul, largas, penduradas na frente das colunas (ponta em V)
    for xc, key in ((-8.25, "ban_r"), (8.25, "ban_b")):
        yb = COL_Y - COL_R - 0.45
        zb = ENT0 - 10.0
        B.bx(por, "brz2", xc - 2.6, xc + 2.6, yb - 0.25, yb + 0.25, ENT0 - 0.6, ENT0 + 0.1, j=0.02)
        B.bx(por, key, xc - 2.2, xc + 2.2, yb - 0.1, yb + 0.1, zb, ENT0 - 0.4, j=0.02)
        for k, w in enumerate((1.6, 1.0, 0.45)):
            zt = zb - k * 0.6
            B.bx(por, key, xc - 2.2, xc - 2.2 + w, yb - 0.1, yb + 0.1, zt - 0.65, zt + 0.05, j=0.02)
            B.bx(por, key, xc + 2.2 - w, xc + 2.2, yb - 0.1, yb + 0.1, zt - 0.65, zt + 0.05, j=0.02)
        book_icon(B, por, "-y", yb - 0.1, xc, ENT0 - 4.6, key="cr1", n0=-0.02, n1=0.08, s=0.3)
        B.bx(por, "gold", xc - 2.25, xc + 2.25, yb - 0.14, yb + 0.14, ENT0 - 2.2, ENT0 - 1.9, j=0.01)


def stairs(B):
    esc = B.part(PFX + "Escadaria")
    sx0, sx1, sy0, sy1 = STAIR
    for i in range(ST_N):
        ya = sy0 + i * ST_RUN
        top = (i + 1) * ST_RISE
        B.ex(esc, ("cr2", "cr3")[i % 2], sx0, sx1, ya, sy1, top - ST_RISE if i else 0.0, top)
        B.bx(esc, "cr1", sx0 - 0.05, sx1 + 0.05, ya - 0.12, ya + 0.35, top - 0.12, top + 0.06, j=0.01)  # bocel
    ramp("Escadaria", sx0, sx1, sy0, sy1, 0.0, FZ, "y")
    for sg in (-1, 1):
        a0, a1 = sorted((sg * CHEEK[0], sg * CHEEK[1]))
        B.ex(esc, "cr3", a0, a1, CHEEK[2], CHEEK[3], 0.0, FZ - 0.3)
        B.bx(esc, "cr2", a0 - 0.25, a1 + 0.25, CHEEK[2] - 0.25, CHEEK[3], FZ - 0.3, FZ + 0.2, j=0.02)
        coll("Escadaria_Lado", a0, a1, CHEEK[2], CHEEK[3], 0.0, FZ + 0.2)
        PLACE.append(("Lampiao", sg * 12.25, 0.0, FZ + 0.2, 0.0))
        LIGHTS.append((f"Lampiao_{'O' if sg < 0 else 'L'}", "PointLight", (sg * 12.25, 0.0, FZ + 5.0), "#FFC870",
                       1.5, 18.0, {}))
        b0, b1 = sorted((sg * PED[0], sg * PED[1]))
        B.ex(esc, "cr3", b0, b1, PED[2], PED[3], 0.0, PED[4] - 0.3)
        B.ex(esc, "cr2", b0 - 0.25, b1 + 0.25, PED[2] - 0.25, PED[3] + 0.25, PED[4] - 0.3, PED[4])
        B.ex(esc, "cr3", b0 + 0.3, b1 - 0.3, PED[3], CHEEK[2], 0.0, 1.8)  # degrau entre pedestal e bloco
        coll("Pedestal", b0, b1, PED[2], PED[3], 0.0, PED[4])
        PLACE.append(("Leao", (b0 + b1) / 2, (PED[2] + PED[3]) / 2, PED[4], 0.0))
        # corrimao preto grosso (degraus de 45 graus em voxel) apoiado nos degraus
        x = sg * 6.5
        for i in range(ST_N):
            ya = sy0 + i * ST_RUN
            top = (i + 1) * ST_RISE
            B.bx(esc, "blk", x - 0.3, x + 0.3, ya - 0.05, ya + ST_RUN + 0.05, top + 2.4, top + 3.2, j=0.01)
            B.bx(esc, "blk2", x - 0.14, x + 0.14, ya + 0.6, ya + 0.88, top - 0.1, top + 2.45, j=0.01)
        B.bx(esc, "blk", x - 0.3, x + 0.3, sy0 - 0.5, sy0 + 0.1, ST_RISE - 0.1, ST_RISE + 3.2, j=0.01)
        B.bx(esc, "blk", x - 0.3, x + 0.3, sy1 - 0.1, sy1 + 1.2, FZ + 2.4, FZ + 3.2, j=0.01)
        B.bx(esc, "blk2", x - 0.14, x + 0.14, sy1 + 0.7, sy1 + 1.0, FZ - 0.1, FZ + 2.45, j=0.01)


# ============================================================================= telhado de cobre + claraboia
def roof(B):
    """Cobre em 2 aguas baixas (degraus) com costuras + faixa continua de vidro escuro no meio."""
    tel = B.part(PFX + "Telhado")
    bx0, bx1, by0, by1 = SKY_BAND
    curb = (bx0 - 0.6, bx1 + 0.6, by0 - 0.6, by1 + 0.6)
    z = RZ1
    for i, (ins, h) in enumerate(((1.0, 2.3), (5.5, 1.5))):
        a = (X0 + ins, X1 - ins, Y0 + ins, Y1 - ins)
        for q in va.rect_minus(*a, [curb]):
            B.ex(tel, ("cu2", "cu1")[i], q[0], q[1], q[2], q[3], z, z + h)
        n = a[0] + 1.25
        while n < a[1] - 0.5:  # costuras ao longo de y
            if not (curb[0] - 0.3 < n < curb[1] + 0.3):
                for yy0, yy1 in ((a[2] + 0.1, a[2] + 4.3), (a[3] - 4.3, a[3] - 0.1)) if i == 0 else ((a[2] + 0.1,
                                                                                                    a[3] - 0.1),):
                    B.bx(tel, "cu3", n - 0.09, n + 0.09, yy0, yy1, z + h - 0.06, z + h + 0.1, j=0.01)
            n += 2.5
        if i == 0:
            nn = a[2] + 5.0
            while nn < a[3] - 4.5:
                for xx0, xx1 in ((a[0] + 0.1, a[0] + 4.3), (a[1] - 4.3, a[1] - 0.1)):
                    B.bx(tel, "cu3", xx0, xx1, nn - 0.09, nn + 0.09, z + h - 0.06, z + h + 0.1, j=0.01)
                nn += 2.5
        z += h
    ztop = z
    for q in va.rect_minus(*curb, [SKY_BAND]):  # mureta baixa de cobre escuro
        B.ex(tel, "cud", q[0], q[1], q[2], q[3], RZ1, ztop + 0.25)
    for q in va.rect_minus(*SKY_BAND, [SKY]):  # fundos do poco de luz sob o vidro
        B.ex(tel, "cr2", q[0], q[1], q[2], q[3], RZ1, ztop + 0.05)
    for k, w in enumerate((bx1, bx1 - 2.0, bx1 - 4.0)):  # vidro em 3 degraus baixos (2 aguas)
        za = ztop + 0.05 + k * 0.32
        B.ex(tel, "sky", -w, w, by0, by1, za, za + 0.32)
        y = by0 + 2.5
        while y < by1 - 1.0:
            B.bx(tel, "cud", -w, w, y - 0.08, y + 0.08, za + 0.3, za + 0.4, j=0.01)
            y += 2.5
    B.bx(tel, "cud", -0.25, 0.25, by0, by1, ztop + 1.0, ztop + 1.2, j=0.01)  # cumeeira
    coll("Telhado", X0 + 1.0, X1 - 1.0, Y0 + 1.0, Y1 - 1.0, RZ1, ztop + 0.6)


# ============================================================================= interior
def rail_x(B, p, x0, x1, y, z, key="wd3"):
    B.bx(p, key, x0, x1, y - 0.25, y + 0.25, z + 2.9, z + 3.3, j=0.01)
    B.bx(p, key, x0, x1, y - 0.15, y + 0.15, z, z + 0.35, j=0.01)
    x = x0 + 0.3
    while x < x1 - 0.2:
        B.bx(p, "wd2", x - 0.1, x + 0.1, y - 0.1, y + 0.1, z + 0.3, z + 2.95, j=0.01)
        x += 0.6
    coll("GuardaCorpo", x0, x1, y - 0.3, y + 0.3, z, z + 3.4)


def rail_y(B, p, y0, y1, x, z, key="wd3"):
    B.bx(p, key, x - 0.25, x + 0.25, y0, y1, z + 2.9, z + 3.3, j=0.01)
    B.bx(p, key, x - 0.15, x + 0.15, y0, y1, z, z + 0.35, j=0.01)
    y = y0 + 0.3
    while y < y1 - 0.2:
        B.bx(p, "wd2", x - 0.1, x + 0.1, y - 0.1, y + 0.1, z + 0.3, z + 2.95, j=0.01)
        y += 0.6
    coll("GuardaCorpo", x - 0.3, x + 0.3, y0, y1, z, z + 3.4)


def interior(B):
    itr = B.part(PFX + "Interior")
    vx0, vx1, vy0, vy1 = VOID
    # faixa (testeira) da borda do mezanino + pilares sob ela
    for a0, a1, b0, b1 in ((vx0 - 0.3, vx0 + 0.02, vy0, vy1), (vx1 - 0.02, vx1 + 0.3, vy0, vy1),
                           (vx0, vx1, vy0 - 0.3, vy0 + 0.02), (vx0, vx1, vy1 - 0.02, vy1 + 0.3)):
        B.bx(itr, "cr3", a0, a1, b0, b1, SL0 - 0.7, SL1 + 0.1, j=0.02)
    for x in (vx0, vx1):
        for y in (vy0, 20.0, 28.0, 36.0, vy1):
            B.bx(itr, "cr2", x - 0.6, x + 0.6, y - 0.6, y + 0.6, FZ, SL0 - 0.6, j=0.02)
            B.bx(itr, "cr3", x - 0.8, x + 0.8, y - 0.8, y + 0.8, SL0 - 1.3, SL0 - 0.5, j=0.02)
            B.bx(itr, "cr3", x - 0.8, x + 0.8, y - 0.8, y + 0.8, FZ, FZ + 0.6, j=0.02)
            coll("Pilar", x - 0.6, x + 0.6, y - 0.6, y + 0.6, FZ, SL0)
    for y in (vy0, vy1):
        for x in (-4.0, 4.0):
            if y == vy1 and x > 0:
                continue  # escada passa ali
            B.bx(itr, "cr2", x - 0.6, x + 0.6, y - 0.6, y + 0.6, FZ, SL0 - 0.6, j=0.02)
            coll("Pilar", x - 0.6, x + 0.6, y - 0.6, y + 0.6, FZ, SL0)
    # guarda-corpo do mezanino
    rail_y(B, itr, vy0, vy1, vx0 + 0.3, SL1)
    rail_y(B, itr, vy0, IST[2], vx1 - 0.3, SL1)
    rail_x(B, itr, vx0, vx1, vy0 + 0.3, SL1)
    rail_x(B, itr, vx0, -1.0, vy1 - 0.3, SL1)
    # escada interna (12 degraus 1.0 x 1.67), solida, com rampa de colisao
    x0, x1, y0, y1, n = IST
    run = (x1 - x0) / n
    for i in range(n):
        xa = x0 + i * run
        top = FZ + (i + 1) * (SL1 - FZ) / n
        B.ex(itr, ("wd1", "wd2")[i % 2], xa, x1, y0, y1, FZ if i == 0 else top - 1.0, top)
        B.bx(itr, "wd3", xa - 0.1, xa + 0.3, y0 - 0.05, y1 + 0.05, top - 0.15, top + 0.05, j=0.01)
    B.ex(itr, "wd1", LAND[0], LAND[1], LAND[2], LAND[3], FZ, SL1)
    coll("Escada_Patamar", LAND[0], LAND[1], LAND[2], LAND[3], FZ, SL1)
    ramp("EscadaInterna", x0, x1, y0, y1, FZ, SL1, "x")
    for i in range(n):  # corrimao do lado aberto
        xa = x0 + i * run
        top = FZ + (i + 1) * (SL1 - FZ) / n
        B.bx(itr, "wd3", xa, xa + run + 0.05, y0 + 0.05, y0 + 0.45, top + 2.8, top + 3.2, j=0.01)
        B.bx(itr, "wd2", xa + 0.5, xa + 0.7, y0 + 0.15, y0 + 0.35, top - 0.1, top + 2.85, j=0.01)
    coll("Escada_Corrimao", x0, x1, y0, y0 + 0.5, FZ, SL1 + 3.2)
    # lustre do salao (pendurado nos caixilhos da claraboia)
    cx, cy = 0.0, 30.0
    B.bx(itr, "brz2", cx - 0.12, cx + 0.12, cy - 0.12, cy + 0.12, CH_Z + 0.4, RZ1 + 3.9, j=0.01)
    B.disc(itr, "brz", cx, cy, 3.0, CH_Z, CH_Z + 0.4, j=0.02)
    B.disc(itr, "brz2", cx, cy, 1.6, CH_Z - 0.4, CH_Z + 0.1, j=0.02)
    B.disc(itr, "brz", cx, cy, 1.8, CH_Z + 2.0, CH_Z + 2.3, j=0.02)
    for k in range(8):
        a = k * math.pi / 4
        lx, ly = cx + 2.6 * math.cos(a), cy + 2.6 * math.sin(a)
        B.bx(itr, "brz", lx - 0.2, lx + 0.2, ly - 0.2, ly + 0.2, CH_Z + 0.3, CH_Z + 0.7, j=0.01)
        B.bx(itr, "lamp", lx - 0.15, lx + 0.15, ly - 0.15, ly + 0.15, CH_Z + 0.6, CH_Z + 1.3, j=0.01)
        sx, sy = cx + 1.5 * math.cos(a), cy + 1.5 * math.sin(a)
        B.bx(itr, "brz2", sx - 0.08, sx + 0.08, sy - 0.08, sy + 0.08, CH_Z + 0.3, CH_Z + 2.1, j=0.01)
    LIGHTS.append(("Lustre", "PointLight", (cx, cy, CH_Z - 0.4), "#FFC870", 2.4, 34.0, {}))
    # mesas compridas com luminarias verdes + cadeiras
    for tx in (-5.5, 5.5):
        for ty in (19.5, 32.5):
            PLACE.append(("MesaLonga", tx, ty, FZ, 0.0))
            for dy in (-2.6, 0.0, 2.6):
                PLACE.append(("Cadeira", tx - 2.2, ty + dy, FZ, psi_for(1.0, 0.0)))
                PLACE.append(("Cadeira", tx + 2.2, ty + dy, FZ, psi_for(-1.0, 0.0)))
            LIGHTS.append((f"Mesa_{'O' if tx < 0 else 'L'}_{int(ty)}", "PointLight", (tx, ty, FZ + 4.2), "#FFD27A",
                           1.0, 12.0, {}))
    # balcao de atendimento perto da entrada (lado oeste)
    B.bx(itr, "wd1", -9.8, -6.2, 11.0, 12.6, FZ, FZ + 3.2, j=0.02)
    B.bx(itr, "wd3", -10.0, -6.0, 10.8, 12.8, FZ + 3.2, FZ + 3.5, j=0.02)
    B.bx(itr, "lamp", -9.4, -9.0, 11.6, 12.0, FZ + 3.5, FZ + 3.9, j=0.01)
    B.bx(itr, "shade", -9.6, -8.8, 11.4, 12.2, FZ + 3.85, FZ + 4.3, j=0.01)
    coll("Balcao", -10.0, -6.0, 10.8, 12.8, FZ, FZ + 3.5)
    shelves()
    collection_room(B)
    for nm, (x, y, z) in (("Ala_O_Frente", (-24.5, 18.0, FZ + 8.0)), ("Ala_L_Frente", (24.5, 18.0, FZ + 8.0)),
                          ("Ala_O_Fundos", (-24.5, 40.0, FZ + 8.0)), ("Ala_O_Sup_F", (-24.5, 18.0, SL1 + 7.0)),
                          ("Ala_L_Sup_F", (24.5, 18.0, SL1 + 7.0)), ("Ala_O_Sup_T", (-24.5, 40.0, SL1 + 7.0)),
                          ("Ala_L_Sup_T", (24.5, 40.0, SL1 + 7.0)), ("Galeria_O", (-14.0, 30.0, SL1 + 7.0)),
                          ("Galeria_L", (14.0, 30.0, SL1 + 7.0)), ("Salao_Entrada", (0.0, 13.0, FZ + 9.0))):
        LIGHTS.append((nm, "PointLight", (x, y, z), "#FFC870", 1.1, 22.0, {}))


def shelves():
    """Estantes instanciadas: paredes do salao (chao ao teto nos 2 niveis), uma estante atras de cada janela das
    alas (o interior aceso aparece de fora) e um pendente Neon no teto atras de cada janela."""
    for x in (-9.0, -3.0, 3.0, 9.0):  # fundo do salao
        PLACE.append(("EstanteParede", x, Y1 - 1.0, FZ, 0.0))
        PLACE.append(("EstanteParedeSup", x, Y1 - 1.0, SL1, 0.0))
    for x in (-7.5, 7.5):  # frente, dos lados da porta
        PLACE.append(("EstanteParede", x, Y0 + 1.0, FZ, 180.0))
    for x in (-6.8, 6.8):
        PLACE.append(("EstanteParedeSup", x, Y0 + 1.0, SL1, 180.0))
    for x, y in ((-14.0, 22.0), (-14.0, 34.0), (14.0, 22.0), (14.0, 34.0)):  # galerias do mezanino
        PLACE.append(("EstanteJanela", x, y, SL1, 90.0))
    PLACE.append(("EscadaRolar", -6.0, Y1 - 2.05, FZ, 0.0))
    cx0, cx1, cy0, cy1 = COLL_ROOM
    for face, _fp, u, z0, h, _w in win_list():
        if face == "-y" and abs(u) < PORT[1]:
            continue  # atras do portico: mostra o salao
        ground = z0 == WG_Z
        fz = FZ if ground else SL1
        fp = FACE_FP[face]
        inward = -OUTS[face]
        d = fp + inward * 3.5
        x, y = (u, d) if face in ("-y", "+y") else (d, u)
        in_coll = ground and cx0 - 4 < x < cx1 + 1 and cy0 - 1 < y < cy1 + 1
        corner_side = face in ("-x", "+x") and (u < 15.5 or u > 44.5)
        if not in_coll and not corner_side:
            PLACE.append(("EstanteJanela", x, y, fz, 0.0 if face in ("-y", "+y") else 90.0))
        pz = SL0 if ground else RZ0
        pd = fp + inward * 2.2
        px, py = (u, pd) if face in ("-y", "+y") else (pd, u)
        PLACE.append(("Pendente", px, py, pz, 0.0))


# ============================================================================= Sala da Colecao (12 vagas)
def _slot(item, kind, x, y, z, front, s):
    SLOTS.append({"item": item, "kind": kind, "pos": [round(x, 3), round(y, 3), round(z, 3)],
                  "front": list(front), "scale": round(s, 3)})


def head(B, p, x, y, z, s=1.0):
    """Cabeca classica de manequim (base em z, largura 1.76*s)."""
    r = 0.88 * s
    B.disc(p, "bust", x, y, r, z, z + 1.7 * s, j=0.01)
    B.bx(p, "bust", x - 0.45 * s, x + 0.45 * s, y - 0.45 * s, y + 0.45 * s, z - 0.5 * s, z + 0.05, j=0.01)


def collection_room(B):
    col = B.part(PFX + "Colecao")
    rx0, rx1, ry0, ry1 = COLL_ROOM
    # paredes da sala (com portas: para o salao em x 17..18 e para a ala da frente em y 30..31)
    wall_h = SL0
    va.wall(B, col, "cr1", 1, ry0 - 1.0, ry1, rx0 - 1.0, rx0, FZ, wall_h, [(37.5, 42.5, FZ, FZ + 8.5)])
    va.wall(B, col, "cr1", 0, rx0, rx1, ry0 - 1.0, ry0, FZ, wall_h, [(22.0, 27.0, FZ, FZ + 8.5)])
    coll_wall("Colecao_ParedeSalao", 1, ry0 - 1.0, ry1, rx0 - 1.0, rx0, FZ, wall_h, [(37.5, 42.5, FZ, FZ + 8.5)])
    coll_wall("Colecao_ParedeFrente", 0, rx0, rx1, ry0 - 1.0, ry0, FZ, wall_h, [(22.0, 27.0, FZ, FZ + 8.5)])
    for face, fp, a, b in (("-x", rx0 - 1.0, 37.5, 42.5), ("-y", ry0 - 1.0, 22.0, 27.0)):
        B.fb(col, "wd3", face, fp, a - 0.6, b + 0.6, -0.06, 0.3, FZ + 8.5, FZ + 9.2, exact=False)
        B.fb(col, "wd3", face, fp, a - 0.6, a + 0.02, -0.06, 0.3, FZ, FZ + 8.5, exact=False)
        B.fb(col, "wd3", face, fp, b - 0.02, b + 0.6, -0.06, 0.3, FZ, FZ + 8.5, exact=False)
        B.fb(col, "wd1", face, fp, a - 0.8, b + 0.8, 0.25, 0.45, FZ + 9.4, FZ + 11.0, j=0.02)
        va.text(B, col, "gold", face, fp + (-0.45 if face == "-x" else -0.45), (a + b) / 2, FZ + 9.7, "COLECAO",
                0.22, -0.06, 0.12)
    # lambri vinho nas paredes da sala
    B.bx(col, "velvet", rx0 + 0.02, rx1 - 0.02, ry1 - 0.3, ry1 + 0.02, FZ + 0.5, FZ + 4.0, j=0.02)
    B.bx(col, "rug", rx0 + 1.0, rx1 - 1.0, ry0 + 1.0, ry1 - 3.5, FZ - 0.05, FZ + 0.06, j=0.01)
    # 3 torres de 3 niveis contra o fundo
    towers = ((20.2, [("Dominus Frigidus", "head", 0.75), ("Dominus Infernus", "head", 0.75),
                      ("Dominus Astra", "head", 0.75)]),
              (24.5, [("Red Sparkle Time Fedora", "rest", 0.85), ("Green Sparkle Time Fedora", "rest", 0.85),
                      ("Blue Sparkle Time Fedora", "rest", 0.85)]),
              (28.8, [("Builders Club Hard Hat", "rest", 0.85), ("Classic ROBLOX Fedora", "rest", 0.85),
                      ("Clockwork's Shades", "head", 0.75)]))
    ty0, ty1 = ry1 - 2.4, ry1 - 0.2
    for tx, items in towers:
        B.bx(col, "wd3", tx - 1.75, tx + 1.75, ty0, ty1, FZ, FZ + 1.2, j=0.02)
        B.bx(col, "wd1", tx - 1.65, tx + 1.65, ty0 + 1.9, ty1, FZ + 1.2, FZ + 10.6, j=0.02)
        for sx in (-1, 1):
            B.bx(col, "wd3", tx + sx * 1.65 - 0.2, tx + sx * 1.65 + 0.2, ty0, ty1, FZ + 1.0, FZ + 10.8, j=0.02)
        B.bx(col, "wd3", tx - 1.85, tx + 1.85, ty0 - 0.1, ty1, FZ + 10.6, FZ + 11.1, j=0.02)
        B.bx(col, "gold", tx - 1.0, tx + 1.0, ty0 - 0.15, ty0 + 0.1, FZ + 10.7, FZ + 11.0, j=0.01)
        coll("Colecao_Torre", tx - 1.85, tx + 1.85, ty0, ty1, FZ, FZ + 11.1)
        for lvl, (item, kind, s) in enumerate(items):
            zl = FZ + 1.9 + lvl * 2.9
            B.bx(col, "wd2", tx - 1.5, tx + 1.5, ty0 + 0.05, ty1 - 0.05, zl - 0.25, zl + 0.15, j=0.02)
            B.bx(col, "gold", tx - 1.5, tx + 1.5, ty0, ty0 + 0.12, zl - 0.2, zl + 0.05, j=0.01)
            cy = ty0 + 1.0
            if kind == "head":
                head(B, col, tx, cy, zl + 0.6 * s + 0.15, s)
                _slot(item, kind, tx, cy, zl + 0.6 * s + 0.15, (0, -1, 0), s)
            else:
                B.bx(col, "velvet", tx - 0.8, tx + 0.8, cy - 0.7, cy + 0.7, zl + 0.1, zl + 0.45, j=0.01)
                _slot(item, kind, tx, cy, zl + 0.45, (0, -1, 0), s)
            LIGHTS.append((f"Spot_Torre_{int(tx * 10)}_{lvl}", "SpotLight", (tx, cy - 1.2, zl + 2.3), "#FFE9A8",
                           0.9, 6.0, {"target": [tx, cy, zl]}))
    # 3 bustos sobre pedestais no meio da sala
    for px, item, kind in ((20.2, "Valkyrie Helm", "head"), (24.5, "Purple Sparkle Time Fedora", "head"),
                           (28.8, "Domino Crown", "rest")):
        py = 42.0
        B.bx(col, "cr3", px - 1.2, px + 1.2, py - 1.2, py + 1.2, FZ, FZ + 0.6, j=0.02)
        B.bx(col, "cr1", px - 0.8, px + 0.8, py - 0.8, py + 0.8, FZ + 0.5, FZ + 3.2, j=0.02)
        B.bx(col, "cr2", px - 1.1, px + 1.1, py - 1.1, py + 1.1, FZ + 3.1, FZ + 3.6, j=0.02)
        B.bx(col, "gold", px - 0.6, px + 0.6, py - 0.85, py - 0.75, FZ + 1.6, FZ + 2.2, j=0.01)
        coll("Colecao_Pedestal", px - 1.2, px + 1.2, py - 1.2, py + 1.2, FZ, FZ + 3.6)
        if kind == "head":
            head(B, col, px, py, FZ + 4.28, 1.0)
            _slot(item, kind, px, py, FZ + 4.28, (0, -1, 0), 1.0)
        else:
            B.bx(col, "velvet", px - 0.9, px + 0.9, py - 0.9, py + 0.9, FZ + 3.55, FZ + 3.98, j=0.01)
            _slot(item, kind, px, py, FZ + 3.98, (0, -1, 0), 1.0)
        LIGHTS.append((f"Spot_Busto_{int(px * 10)}", "SpotLight", (px, py - 2.0, FZ + 10.5), "#FFE9A8", 1.0, 12.0,
                       {"target": [px, py, FZ + 4.5]}))


# ============================================================================= praca e entorno
def tiles(B, cal, area, skip, top=0.0):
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


def stair_block():
    return (-(PED[1] + 0.3), PED[1] + 0.3, PED[2] - 0.3, PORT[3])


def plaza(B):
    cal = B.part(PFX + "Calcada")
    sb = stair_block()
    for q in va.rect_minus(*PLAZA, [sb]):
        B.ex(cal, "pv_d", q[0], q[1], q[2], q[3], GZ0, -0.25)
    tiles(B, cal, PLAZA, [sb])
    coll("Praca", PLAZA[0], PLAZA[1], PLAZA[2], PLAZA[3], GZ0, 0.0)
    # degrau baixo ate o topo da escadaria larga da fundacao antiga (topo -1.16)
    B.ex(cal, "pv_d", PLAZA_STEP[0], PLAZA_STEP[1], PLAZA_STEP[2], PLAZA_STEP[3], -1.2, -0.85)
    tiles(B, cal, PLAZA_STEP, [], top=-0.55)
    coll("Praca_Degrau", PLAZA_STEP[0], PLAZA_STEP[1], PLAZA_STEP[2], PLAZA_STEP[3], -1.2, -0.55)
    for a0, a1 in ((PLAZA[0] - 0.6, PLAZA[0]), (PLAZA[1], PLAZA[1] + 0.6)):  # meio-fio
        B.bx(cal, "st3", a0, a1, PLAZA[2], PLAZA[3], GZ0, 0.12, j=0.02)
    # mosaico circular escuro no eixo da escadaria
    cx, cy, g = 0.0, -18.0, 0.8
    x = cx - 4.0
    while x < cx + 4.0:
        y = cy - 4.0
        while y < cy + 4.0:
            d = math.hypot(x + g / 2 - cx, y + g / 2 - cy)
            if d < 3.9 and not (2.2 < d < 2.8):
                key = ("st1", "st3")[int(d // 1.6) % 2]
                B.ex(cal, key, x + 0.06, x + g - 0.06, y + 0.06, y + g - 0.06, -0.08, 0.04)
            y += g
        x += g


def grass(B):
    gram = B.part(PFX + "Gramado")
    deco = B.part(PFX + "GramaDeco")
    holes = [PLAZA, PLAZA_STEP, (X0 - 1.25, X1 + 1.25, Y0 - 1.25, Y1 + 1.25), stair_block()]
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
    # borda irregular: dentes de 2 studs que avancam 0-4 sobre o barranco do mapa (laterais e fundo)
    for side in ("-x", "+x", "+y"):
        u = FOUND[2] + 4.0 if side != "+y" else FOUND[0] + 0.6
        u_end = FOUND[3] - 0.6 if side != "+y" else FOUND[1] - 0.6
        while u < u_end - 0.05:
            ub = min(u + 2.0, u_end)
            v = math.sin(u * 0.37 + ph[0]) + 0.6 * math.sin(u * 0.91 + ph[2])
            dep = 0.0 if v < -0.6 else (2.0 if v < 0.5 else 4.0)
            if B.rng.random() < 0.2:
                dep = B.rng.choice((0.0, 2.0, 4.0))
            if dep > 0:
                k, zt = tops[1 if v < 0.9 else 0]
                if side == "-x":
                    B.ex(gram, k, FOUND[0] - dep, FOUND[0] + 0.45, u, ub, GZ0 - 0.8, zt - 0.02)
                elif side == "+x":
                    B.ex(gram, k, FOUND[1] - 0.45, FOUND[1] + dep, u, ub, GZ0 - 0.8, zt - 0.02)
                else:
                    B.ex(gram, k, u, ub, FOUND[3] - 0.45, FOUND[3] + dep, GZ0 - 0.8, zt - 0.02)
            u = ub
    zb = GZ1 - 0.08
    nt = nf = tries = 0
    while (nt < 150 or nf < 50) and tries < 6000:
        tries += 1
        x = B.rng.uniform(FOUND[0] + 0.8, FOUND[1] - 0.8)
        y = B.rng.uniform(FOUND[2] + 0.8, FOUND[3] - 0.8)
        if any(h[0] - 0.8 < x < h[1] + 0.8 and h[2] - 0.8 < y < h[3] + 0.8 for h in holes):
            continue
        if B.rng.random() < 0.72 and nt < 150:
            for _ in range(B.rng.choice((2, 3, 3))):
                dx, dy, hh = B.rng.uniform(-0.3, 0.3), B.rng.uniform(-0.3, 0.3), B.rng.uniform(0.5, 1.25)
                B.bx(deco, ("gt1", "gt2")[B.rng.randrange(2)], x + dx - 0.07, x + dx + 0.07, y + dy - 0.07,
                     y + dy + 0.07, zb, GZ1 + hh, j=0.01)
            nt += 1
        elif nf < 50:
            fk = ("fo", "fp", "fr", "fy", "fw")[B.rng.randrange(5)]
            hh = B.rng.uniform(0.55, 0.85)
            B.bx(deco, "ol4", x - 0.05, x + 0.05, y - 0.05, y + 0.05, zb, GZ1 + hh, j=0.01)
            B.bx(deco, fk, x - 0.18, x + 0.18, y - 0.18, y + 0.18, GZ1 + hh - 0.05, GZ1 + hh + 0.28, j=0.01)
            nf += 1


def bush(B, p, x, y, s):
    """Moita composta (4-6 blocos deslocados em 3 verdes)."""
    rng = B.rng
    B.bx(p, "ol2", x - s, x + s, y - s * 0.8, y + s * 0.8, GZ1 - 0.1, GZ1 + s * 1.2, j=0.02)
    for _ in range(rng.choice((3, 4, 5))):
        dx, dy, r = rng.uniform(-s * 0.6, s * 0.6), rng.uniform(-s * 0.5, s * 0.5), s * rng.uniform(0.45, 0.7)
        z0 = GZ1 + s * rng.uniform(0.4, 0.9)
        B.bx(p, ("ol3", "ol4", "ol3")[rng.randrange(3)], x + dx - r, x + dx + r, y + dy - r, y + dy + r, z0,
             z0 + r * 1.3, j=0.02)
    if rng.random() < 0.4:
        B.bx(p, "ol5", x - s * 0.3, x + s * 0.2, y - s * 0.3, y + s * 0.25, GZ1 + s * 1.1, GZ1 + s * 1.4, j=0.02)


def flower_bed(B, p, cx, cy, rx, ry, seed_off=0.0):
    """Canteiro solto organico: terra em voxel 0.8, borda irregular, flores e folhas em cima (sem caixa)."""
    g = 0.8
    x = cx - rx - 1.0
    while x < cx + rx + 1.0:
        y = cy - ry - 1.0
        while y < cy + ry + 1.0:
            dx, dy = (x + g / 2 - cx) / rx, (y + g / 2 - cy) / ry
            wob = 0.18 * math.sin(x * 1.3 + y * 0.7 + seed_off) + 0.12 * math.sin(y * 2.1 - x * 0.5)
            d = dx * dx + dy * dy
            if d < 1.0 + wob:
                B.bx(p, "soil", x + 0.02, x + g - 0.02, y + 0.02, y + g - 0.02, GZ1 - 0.2, GZ1 + 0.12, j=0.01)
                r = B.rng.random()
                if r < 0.55:
                    fk = ("fr", "fy", "fp", "fw", "fo", "fr")[B.rng.randrange(6)]
                    hh = B.rng.uniform(0.5, 1.0)
                    B.bx(p, "ol3", x + 0.3, x + 0.5, y + 0.3, y + 0.5, GZ1 + 0.1, GZ1 + hh, j=0.01)
                    B.bx(p, fk, x + 0.15, x + 0.65, y + 0.15, y + 0.65, GZ1 + hh - 0.05, GZ1 + hh + 0.3, j=0.01)
                elif r < 0.8:
                    B.bx(p, ("ol4", "ol3")[B.rng.randrange(2)], x + 0.1, x + 0.7, y + 0.1, y + 0.7, GZ1 + 0.1,
                         GZ1 + B.rng.uniform(0.35, 0.6), j=0.01)
            y += g
        x += g


def stone_pot_tree(B, p, tx, ty):
    B.bx(p, "cr3", tx - 1.5, tx + 1.5, ty - 1.5, ty + 1.5, 0.0, 2.0, j=0.01)
    B.bx(p, "cr2", tx - 1.7, tx + 1.7, ty - 1.7, ty + 1.7, 1.9, 2.3, j=0.01)
    B.bx(p, "soil", tx - 1.3, tx + 1.3, ty - 1.3, ty + 1.3, 2.0, 2.4, j=0.01)
    B.bx(p, "ob2", tx - 0.4, tx + 0.4, ty - 0.4, ty + 0.4, 2.3, 7.6, j=0.01)
    for sg in (-1, 1):
        B.bx(p, "ob2", tx + sg * 0.35, tx + sg * 1.5, ty - 0.16, ty + 0.16, 5.6, 5.95, j=0.01)
    for cx, cy, cz, r in ((0.0, 0.0, 7.0, 2.5), (-1.6, 0.8, 6.4, 1.7), (1.5, -0.9, 6.6, 1.8), (0.4, 1.2, 8.6, 1.7),
                          (-0.6, -0.7, 9.1, 1.3), (0.2, 0.1, 10.1, 0.9)):
        x, y = tx + cx, ty + cy
        B.bx(p, "ol2", x - r * 0.8, x + r * 0.8, y - r * 0.8, y + r * 0.8, cz, cz + 0.5, j=0.02)
        B.disc(p, "ol3", x, y, r, cz + 0.4, cz + 1.5, j=0.02)
        B.bx(p, "ol4", x - r * 0.6, x + r * 0.6, y - r * 0.6, y + r * 0.6, cz + 1.45, cz + 1.9, j=0.02)
        B.bx(p, "ol5", x - r * 0.25, x + r * 0.3, y - r * 0.3, y + r * 0.2, cz + 1.85, cz + 2.1, j=0.02)
    coll("VasoArvore", tx - 1.7, tx + 1.7, ty - 1.7, ty + 1.7, 0.0, 2.3)


def surroundings(B):
    ent = B.part(PFX + "Entorno")
    rng = B.rng
    # moitas redondas em poucos grupos (sem cerca-viva), com flores entre elas
    groups = ((-22.0, 5.3), (22.5, 5.3), (-34.6, 14.0), (-34.6, 38.0), (34.6, 22.0), (34.6, 44.0), (-12.0, 54.8),
              (16.0, 54.8))
    for gx, gy in groups:
        for _ in range(rng.choice((2, 3, 3))):
            bush(B, ent, gx + rng.uniform(-2.2, 2.2), gy + rng.uniform(-0.6, 0.6), rng.uniform(1.0, 1.6))
    # canteiros soltos (forma organica, sem caixa)
    for cx, cy, rx, ry in ((-33.0, -14.0, 4.8, 3.4), (35.0, -12.0, 4.4, 3.2), (-29.0, 5.0, 3.0, 1.4),
                           (29.5, 5.0, 3.0, 1.4), (-36.0, 0.0, 2.8, 2.0), (36.0, 2.0, 3.0, 2.0)):
        flower_bed(B, ent, cx, cy, rx, ry, seed_off=cx)
    for tx, ty in ((-23.5, -19.0), (25.5, -19.0), (-23.5, -2.5), (25.5, -2.5)):
        stone_pot_tree(B, ent, tx, ty)
    for x, look in ((-18.5, (1.0, 0.0)), (20.5, (-1.0, 0.0))):
        PLACE.append(("Banco", x, -11.0, 0.0, psi_for(*look)))
    for x in (-25.5, 27.5):
        PLACE.append(("Poste", x, -21.0, 0.0, 0.0))
        LIGHTS.append((f"Poste_{'O' if x < 0 else 'L'}", "PointLight", (x, -21.0, 10.2), "#FFC870", 1.4, 20.0, {}))
    PLACE.append(("CaixaDevolucao", 18.0, -6.5, 0.0, 0.0))
    PLACE.append(("Bicicletario", -19.5, 1.6, 0.0, 0.0))


# ============================================================================= prototipos
def proto_window(B, p, h, width=WIN_W):
    """Janela em arco de volta inteira (frente -y; plano externo y=0; parede ate y=1; base z=0): arco em 6
    fiadas, caixilho de madeira escura em grade que acompanha o arco, moldura saliente, pedra-chave, peitoril
    liso e almofada embaixo."""
    w = width / 2
    zs = h - w
    for za, zb, op in arch_rows(width):
        B.bx(p, "cr1", -w, -op, 0.03, 0.97, h - zb, h - za, j=0.01)
        B.bx(p, "cr1", op, w, 0.03, 0.97, h - zb, h - za, j=0.01)
        B.bx(p, "wd3", -op - 0.05, -op + 0.3, 0.4, 0.75, h - zb, h - za + 0.05, j=0.01)
        B.bx(p, "wd3", op - 0.3, op + 0.05, 0.4, 0.75, h - zb, h - za + 0.05, j=0.01)
    B.bx(p, "wd3", -w + 0.02, -w + 0.32, 0.4, 0.75, 0.0, zs + 0.1, j=0.01)
    B.bx(p, "wd3", w - 0.32, w - 0.02, 0.4, 0.75, 0.0, zs + 0.1, j=0.01)
    B.bx(p, "wd3", -w + 0.02, w - 0.02, 0.4, 0.75, 0.0, 0.3, j=0.01)
    B.bx(p, "wd3", -w + 0.25, w - 0.25, 0.42, 0.73, zs - 0.15, zs + 0.12, j=0.01)  # travessa da bandeira
    B.bx(p, "wd1", -0.12, 0.12, 0.45, 0.7, 0.25, h - 0.25, j=0.01)
    for zz in (zs * 0.34, zs * 0.67):
        B.bx(p, "wd1", -w + 0.25, w - 0.25, 0.46, 0.69, zz - 0.1, zz + 0.1, j=0.01)
    for uu in (-w * 0.5, w * 0.5):
        B.bx(p, "wd1", uu - 0.09, uu + 0.09, 0.46, 0.69, 0.25, zs, j=0.01)
    B.bx(p, "glass", -w + 0.1, w - 0.1, 0.52, 0.6, 0.1, h - 0.15, j=0.01)
    arch_frame(B, p, "-y", 0.0, 0.0, 0.0, h, width, key="cr3")
    B.bx(p, "cr3", -w - 0.7, w + 0.7, -0.6, 0.45, -0.5, 0.05, j=0.01)  # peitoril liso
    B.bx(p, "cr2", -w - 0.45, w + 0.45, -0.4, 0.1, -0.9, -0.45, j=0.01)
    B.bx(p, "cr2", -w + 0.2, w - 0.2, -0.16, 0.05, -2.3, -0.85, j=0.01)  # almofada
    B.bx(p, "cr3", -w + 0.45, w - 0.45, -0.24, -0.1, -2.05, -1.1, j=0.01)


def proto_janela(B, p):
    proto_window(B, p, WG_H)


def proto_janela_sup(B, p):
    proto_window(B, p, WU_H)


def proto_pendente(B, p):
    """Pendente de bronze com lampada Neon (pendurado do teto: origem no teto, desce ate -2.9)."""
    B.bx(p, "brz2", -0.45, 0.45, -0.45, 0.45, -0.15, 0.1, j=0.01)
    B.bx(p, "brz", -0.07, 0.07, -0.07, 0.07, -2.15, -0.1, j=0.01)
    B.disc(p, "brz", 0.0, 0.0, 0.6, -2.45, -2.1, j=0.01)
    B.disc(p, "brz2", 0.0, 0.0, 0.35, -2.2, -1.95, j=0.01)
    B.disc(p, "lamp", 0.0, 0.0, 0.32, -2.9, -2.4, j=0.01)


def proto_estante_janela(B, p):
    proto_estante(B, p, 5.0, 7.0, 1.6, True)





def proto_coluna(B, p):
    h = ENT0 - FZ
    B.bx(p, "cr3", -1.7, 1.7, -1.7, 1.7, 0.0, 0.7, j=0.01)
    B.disc(p, "cr2", 0.0, 0.0, 1.5, 0.65, 1.1, j=0.01)
    B.disc(p, "cr1", 0.0, 0.0, COL_R, 1.0, h - 1.4, j=0.01)
    B.disc(p, "cr2", 0.0, 0.0, 1.45, h - 1.45, h - 0.75, j=0.01)
    B.bx(p, "cr3", -1.65, 1.65, -1.65, 1.65, h - 0.8, h, j=0.01)


def proto_leao(B, p):
    """Leao de pedra deitado (cabeca para -y), silhueta simples em voxel. Base em z=0. Escala 1.8."""
    k = 1.8

    def bx(key, *c):
        B.bx(p, key, *[v * k for v in c], j=0.01)

    bx("ln2", -1.5, 1.5, -2.9, 2.9, 0.0, 0.42)  # plinto
    bx("ln1", -1.0, 1.0, -0.4, 2.5, 0.4, 1.7)  # corpo
    bx("ln1", -1.1, 1.1, 1.2, 2.6, 0.4, 2.0)  # anca arredondada
    bx("ln2", -0.9, 0.9, 1.4, 2.4, 1.95, 2.25)
    for sx in (-1, 1):
        bx("ln2", sx * 0.95, sx * 1.2, 1.0, 2.4, 0.4, 1.3)  # coxas
        bx("ln1", sx * 0.5 - 0.3, sx * 0.5 + 0.3, -2.8, -0.9, 0.4, 0.85)  # patas da frente
        bx("ln2", sx * 0.5 - 0.3, sx * 0.5 + 0.3, -2.9, -2.65, 0.4, 0.7)  # dedos
        bx("ln3", sx * 0.7 - 0.15, sx * 0.7 + 0.15, -1.7, -1.35, 2.9, 3.35)  # orelhas
        bx("ln3", sx * 0.45 - 0.15, sx * 0.45 + 0.15, -2.36, -2.22, 2.3, 2.55)  # olhos
    bx("ln3", -1.4, 1.4, -1.6, -0.2, 0.6, 3.1)  # juba
    bx("ln3", -1.15, 1.15, -1.5, -0.4, 3.0, 3.45)
    bx("ln1", -0.85, 0.85, -2.3, -1.4, 1.3, 2.9)  # cara
    bx("ln2", -0.55, 0.55, -2.65, -2.1, 1.35, 2.05)  # focinho
    bx("ln3", -0.25, 0.25, -2.72, -2.55, 1.8, 2.05)  # nariz
    bx("ln2", 0.85, 1.15, 2.2, 2.9, 0.4, 0.7)  # rabo
    bx("ln2", 0.85, 1.15, 2.6, 2.9, 0.65, 1.4)
    bx("ln3", 0.8, 1.2, 2.5, 2.95, 1.35, 1.65)


def proto_lampiao(B, p):
    B.bx(p, "cr3", -0.75, 0.75, -0.75, 0.75, 0.0, 2.8, j=0.01)
    B.bx(p, "cr2", -0.95, 0.95, -0.95, 0.95, 2.7, 3.1, j=0.01)
    B.bx(p, "brz2", -0.45, 0.45, -0.45, 0.45, 3.0, 3.4, j=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.bx(p, "brz", sx * 0.5 - 0.1, sx * 0.5 + 0.1, sy * 0.5 - 0.1, sy * 0.5 + 0.1, 3.3, 5.3, j=0.01)
    B.bx(p, "lamp", -0.42, 0.42, -0.42, 0.42, 3.4, 5.2, j=0.01)
    B.bx(p, "brz", -0.75, 0.75, -0.75, 0.75, 5.2, 5.55, j=0.01)
    B.bx(p, "brz2", -0.45, 0.45, -0.45, 0.45, 5.5, 5.9, j=0.01)
    B.bx(p, "brz", -0.12, 0.12, -0.12, 0.12, 5.85, 6.3, j=0.01)


def proto_poste(B, p):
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


def proto_banco(B, p):
    """Banco de praca (madeira + pes de ferro), assento olhando -y."""
    for sx in (-1, 1):
        x = sx * 2.2
        B.bx(p, "blk", x - 0.2, x + 0.2, -0.8, 0.8, 0.0, 0.3, j=0.01)
        B.bx(p, "blk", x - 0.15, x + 0.15, -0.6, -0.3, 0.25, 1.75, j=0.01)
        B.bx(p, "blk", x - 0.15, x + 0.15, 0.45, 0.75, 0.25, 3.6, j=0.01)
        B.bx(p, "blk", x - 0.15, x + 0.15, -0.75, 0.75, 1.55, 1.75, j=0.01)
        B.bx(p, "blk", x - 0.15, x + 0.15, -0.7, 0.55, 2.5, 2.7, j=0.01)  # braco
        B.bx(p, "blk", x - 0.12, x + 0.12, -0.6, -0.38, 1.7, 2.55, j=0.01)
    for k, y in enumerate((-0.65, -0.2, 0.25)):
        B.bx(p, ("wd2", "wd1", "wd2")[k], -2.7, 2.7, y, y + 0.38, 1.7, 1.95, j=0.01)
    for k, z in enumerate((2.3, 2.85, 3.35)):
        B.bx(p, ("wd1", "wd2", "wd1")[k], -2.7, 2.7, 0.5, 0.75, z, z + 0.38, j=0.01)


def proto_estante(B, p, length=6.0, height=7.0, depth=1.6, double=True, levels=None):
    """Estante de madeira escura com lombadas agrupadas (frente -y; dupla face se double)."""
    rng = B.rng
    hl = length / 2
    d0, d1 = (-depth / 2, depth / 2) if double else (-depth, 0.0)
    B.bx(p, "wd3", -hl, hl, d0, d1, 0.0, 0.45, j=0.01)  # rodape
    B.bx(p, "wd1", -hl + 0.2, hl - 0.2, -0.08 if double else -0.18, 0.08 if double else 0.0, 0.4, height - 0.3,
         j=0.01)  # fundo
    for sx in (-1, 1):
        B.bx(p, "wd3", sx * hl - 0.22, sx * hl + 0.22, d0, d1, 0.0, height, j=0.01)
    B.bx(p, "wd3", -hl - 0.15, hl + 0.15, d0 - 0.15, d1 + (0.15 if double else 0.0), height - 0.4, height, j=0.01)
    B.bx(p, "wd2", -hl - 0.05, hl + 0.05, d0 - 0.05, d1 + (0.05 if double else 0.0), height - 0.7, height - 0.38,
         j=0.01)
    n = levels or max(3, int((height - 1.0) // 1.7))
    step = (height - 1.0) / n
    sides = ((-1, d0, 0.0),) + (((1, 0.0, d1),) if double else ())
    for i in range(n):
        z = 0.45 + i * step
        B.bx(p, "wd2", -hl + 0.2, hl - 0.2, d0, d1, z - 0.12, z + 0.05, j=0.01)  # prateleira
        for sg, a, b in sides:
            x = -hl + 0.25
            while x < hl - 0.4:
                if rng.random() < 0.06:  # vao
                    x += rng.uniform(0.4, 0.8)
                    continue
                run = min(rng.choice((0.25, 0.3, 0.35, 0.4)) * rng.choice((1, 2, 3)), hl - 0.25 - x)
                if run < 0.2:
                    break
                hh = min(step - 0.3, rng.uniform(0.95, 1.5))
                key = BOOKS[rng.randrange(len(BOOKS))]
                inset = rng.uniform(0.0, 0.15)
                if sg < 0:
                    B.bx(p, key, x, x + run - 0.03, a + 0.1 + inset, -0.06, z + 0.04, z + 0.04 + hh, j=0.01)
                else:
                    B.bx(p, key, x, x + run - 0.03, 0.06, b - 0.1 - inset, z + 0.04, z + 0.04 + hh, j=0.01)
                x += run
    # placa de categoria dourada
    B.bx(p, "gold", -0.6, 0.6, d0 - 0.18, d0 + 0.05, height - 0.65, height - 0.42, j=0.01)


def proto_estante_dupla(B, p):
    proto_estante(B, p, 6.0, 7.0, 1.6, True)


def proto_estante_parede(B, p):
    proto_estante(B, p, 6.0, SL0 - FZ - 0.6, 1.2, False)


def proto_estante_parede_sup(B, p):
    proto_estante(B, p, 6.0, RZ0 - SL1 - 0.6, 1.2, False)


def proto_mesa(B, p):
    """Mesa comprida (ao longo de y) com 2 luminarias verdes."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.bx(p, "wd3", sx * 0.95 - 0.2, sx * 0.95 + 0.2, sy * 3.6 - 0.2, sy * 3.6 + 0.2, 0.0, 2.55, j=0.01)
    B.bx(p, "wd2", -1.0, 1.0, -3.7, 3.7, 2.1, 2.5, j=0.01)
    B.bx(p, "wd1", -1.3, 1.3, -4.0, 4.0, 2.45, 2.85, j=0.01)
    B.bx(p, "shade", -0.9, 0.9, -1.1, 1.1, 2.8, 2.86, j=0.01)  # mata-borrao verde
    for y in (-2.0, 2.0):
        B.bx(p, "brz", -0.3, 0.3, y - 0.3, y + 0.3, 2.8, 3.0, j=0.01)
        B.bx(p, "brz", -0.08, 0.08, y - 0.08, y + 0.08, 2.95, 3.9, j=0.01)
        B.bx(p, "lamp", -0.45, 0.45, y - 0.2, y + 0.2, 3.65, 3.85, j=0.01)
        B.bx(p, "shade", -0.6, 0.6, y - 0.3, y + 0.3, 3.8, 4.25, j=0.01)
    for y, k in ((-1.2, "bk1"), (0.9, "bk3")):  # livros abertos/empilhados
        B.bx(p, k, -0.5, 0.3, y - 0.35, y + 0.35, 2.8, 3.1, j=0.01)
        B.bx(p, "bk6", -0.45, 0.25, y - 0.3, y + 0.3, 3.05, 3.2, j=0.01)


def proto_cadeira(B, p):
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.bx(p, "wd3", sx * 0.55 - 0.12, sx * 0.55 + 0.12, sy * 0.55 - 0.12, sy * 0.55 + 0.12, 0.0, 1.85, j=0.01)
    B.bx(p, "wd2", -0.75, 0.75, -0.75, 0.75, 1.8, 2.1, j=0.01)
    B.bx(p, "shade", -0.6, 0.6, -0.6, 0.6, 2.05, 2.18, j=0.01)
    for sx in (-1, 1):
        B.bx(p, "wd3", sx * 0.55 - 0.12, sx * 0.55 + 0.12, 0.43, 0.67, 2.05, 4.0, j=0.01)
    B.bx(p, "wd1", -0.75, 0.75, 0.4, 0.7, 3.3, 4.0, j=0.01)


def proto_escada_rolar(B, p):
    """Escada de biblioteca encostada na estante (frente -y), trilho no topo (altura da estante do terreo)."""
    kz = (SL0 - FZ - 0.9) / 11.25

    def bx(key, x0, x1, y0, y1, z0, z1):
        B.bx(p, key, x0, x1, y0, y1, z0 * kz, z1 * kz, j=0.01)

    bx("brz", -0.7, 0.7, 0.55, 0.85, 11.0, 11.25)
    for sx in (-1, 1):
        bx("wd2", sx * 0.55 - 0.1, sx * 0.55 + 0.1, -1.0, -0.6, 0.0, 1.6)
        bx("wd2", sx * 0.55 - 0.1, sx * 0.55 + 0.1, -0.7, -0.3, 1.5, 4.8)
        bx("wd2", sx * 0.55 - 0.1, sx * 0.55 + 0.1, -0.4, 0.0, 4.7, 8.0)
        bx("wd2", sx * 0.55 - 0.1, sx * 0.55 + 0.1, -0.1, 0.3, 7.9, 11.1)
        bx("wd2", sx * 0.55 - 0.1, sx * 0.55 + 0.1, 0.2, 0.75, 10.9, 11.2)
        bx("brz2", sx * 0.55 - 0.15, sx * 0.55 + 0.15, -1.05, -0.65, 0.0, 0.2)
    for k in range(10):
        z = 0.9 + k * 1.05
        yb = -0.95 + z * 0.098
        bx("wd1", -0.5, 0.5, yb - 0.1, yb + 0.2, z, z + 0.15)


def proto_caixa(B, p):
    """Caixa de devolucao de livros preta com icone de livro."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.bx(p, "blk", sx * 0.85 - 0.15, sx * 0.85 + 0.15, sy * 0.65 - 0.15, sy * 0.65 + 0.15, 0.0, 0.6, j=0.01)
    B.bx(p, "blk2", -1.1, 1.1, -0.9, 0.9, 0.5, 3.6, j=0.01)
    B.bx(p, "blk", -1.15, 1.15, -0.95, 0.95, 3.5, 3.85, j=0.01)
    B.bx(p, "blk", -0.95, 0.95, -0.75, 0.75, 3.8, 4.15, j=0.01)
    B.bx(p, "blk", -0.7, 0.7, -0.95, -0.85, 2.7, 3.1, j=0.01)  # boca
    B.bx(p, "gold", -0.6, 0.6, -0.97, -0.9, 2.8, 3.0, j=0.01)
    rows = ["0110110", "1001001", "1001001", "1111111"]
    for r, row in enumerate(rows):
        for i, bit in enumerate(row):
            if bit == "1":
                x, z = -0.7 + i * 0.2, 2.2 - r * 0.2
                B.bx(p, "fw", x + 0.01, x + 0.19, -0.97, -0.88, z, z + 0.18, j=0.005)


def proto_bicicletario(B, p):
    """Bicicletario verde de 3 argolas (ao longo de x)."""
    B.bx(p, "rack", -3.4, 3.4, -0.25, 0.25, 0.0, 0.2, j=0.01)
    for x in (-2.4, 0.0, 2.4):
        B.bx(p, "rack", x - 1.0, x - 0.75, -0.12, 0.12, 0.15, 2.4, j=0.01)
        B.bx(p, "rack", x + 0.75, x + 1.0, -0.12, 0.12, 0.15, 2.4, j=0.01)
        B.bx(p, "rack", x - 0.85, x + 0.85, -0.12, 0.12, 2.3, 2.6, j=0.01)
        B.bx(p, "rack", x - 0.9, -0.55 + x, -0.12, 0.12, 2.2, 2.5, j=0.01)


PROTOS = {
    "Janela": proto_janela, "JanelaSup": proto_janela_sup, "Pendente": proto_pendente,
    "EstanteJanela": proto_estante_janela, "Coluna": proto_coluna, "Leao": proto_leao,
    "Lampiao": proto_lampiao, "Poste": proto_poste, "Banco": proto_banco,
    "EstanteParede": proto_estante_parede, "EstanteParedeSup": proto_estante_parede_sup, "MesaLonga": proto_mesa,
    "Cadeira": proto_cadeira, "EscadaRolar": proto_escada_rolar, "CaixaDevolucao": proto_caixa,
    "Bicicletario": proto_bicicletario,
}
PROTO_COLL = {
    "Leao": [(-2.7, 2.7, -5.25, 5.25, 0.0, 6.2)],
    "EstanteJanela": [(-2.7, 2.7, -0.8, 0.8, 0.0, 7.0)],
    "Lampiao": [(-0.95, 0.95, -0.95, 0.95, 0.0, 6.0)],
    "Poste": [(-0.7, 0.7, -0.7, 0.7, 0.0, 10.6)],
    "Banco": [(-2.7, 2.7, -0.8, 0.8, 0.0, 1.95), (-2.7, 2.7, 0.45, 0.8, 1.95, 3.7)],
    "EstanteParede": [(-3.2, 3.2, -1.2, 0.0, 0.0, SL0 - FZ - 0.6)],
    "EstanteParedeSup": [(-3.2, 3.2, -1.2, 0.0, 0.0, RZ0 - SL1 - 0.6)],
    "MesaLonga": [(-1.3, 1.3, -4.0, 4.0, 0.0, 2.85)],
    "Cadeira": [(-0.75, 0.75, -0.75, 0.75, 0.0, 2.1)],
    "CaixaDevolucao": [(-1.15, 1.15, -0.95, 0.95, 0.0, 4.1)],
    "Bicicletario": [(-3.4, 3.4, -0.25, 0.25, 0.0, 2.6)],
}
PROTO_SEATS = {"Banco": [(-1.3, -0.2, 1.95, 0.0, -1.0, 2.2, 1.3), (1.3, -0.2, 1.95, 0.0, -1.0, 2.2, 1.3)],
               "Cadeira": [(0.0, 0.0, 2.1, 0.0, -1.0, 1.4, 1.4)]}


def windows_place():
    for face, fp, u, z0, h, _w in win_list():
        x, y = (u, fp) if face in ("-y", "+y") else (fp, u)
        PLACE.append(("Janela" if h == WG_H else "JanelaSup", x, y, z0, FACE_PSI[face]))


def proto_collisions():
    for pn, x, y, z, psi in PLACE:
        for bx0, bx1, by0, by1, bz0, bz1 in PROTO_COLL.get(pn, ()):
            pts = [rot2(a, b, psi) for a in (bx0, bx1) for b in (by0, by1)]
            coll(pn, x + min(q[0] for q in pts), x + max(q[0] for q in pts), y + min(q[1] for q in pts),
                 y + max(q[1] for q in pts), z + bz0, z + bz1)


# ============================================================================= build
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
    for lst in (COLL, RAMPS, PLACE, LIGHTS, SLOTS):
        lst.clear()
    for me in [m for m in bpy.data.meshes if (m.name.startswith(PFX) or m.name.startswith(PPFX)) and m.users == 0]:
        bpy.data.meshes.remove(me)
    parent = None if dev else "COL_Map_V2_Landmarks"
    col = _clear_col(COL_NAME + ("_Dev" if dev else ""), parent)
    inst = _clear_col(INST_COL + ("_Dev" if dev else ""), col.name)
    pcol = _clear_col(PROTO_COL + ("_Dev" if dev else ""), None, hidden=True)
    for m in [m for m in bpy.data.materials if m.name.startswith("M_LM_bv2_") and m.users == 0]:
        bpy.data.materials.remove(m)
    B = va.Builder(PAL, no_studs=NO_STUDS, alpha=ALPHA, seed=158, mat_prefix="M_LM_bv2_")
    structure(B)
    floors(B)
    facade(B)
    portico(B)
    stairs(B)
    roof(B)
    interior(B)
    plaza(B)
    grass(B)
    surroundings(B)
    windows_place()
    proto_collisions()
    scale = 1.0 if dev else S
    theta = 0.0 if dev else THETA
    if dev:
        origin = (0.0, 0.0, 0.0)
    else:
        off = Matrix.Rotation(theta, 4, "Z") @ Vector((SHIFT[0], SHIFT[1], 0.0)) * S
        origin = tuple(Vector(ANCHOR) + off)
    objs = B.finish(col, origin=origin, scale=scale)
    for o in objs:
        o.rotation_euler = (0.0, 0.0, theta)
    protos = {}
    for name, fn in PROTOS.items():
        PB = va.Builder(PAL, no_studs=NO_STUDS, alpha=ALPHA, seed=sum(map(ord, name)) % 997, mat_prefix="M_LM_bv2_")
        fn(PB, PB.part(PPFX + name))
        protos[name] = PB.finish(pcol, origin=(0.0, 0.0, 0.0), scale=scale)[0]
    a = Vector(origin)
    rz = Matrix.Rotation(theta, 4, "Z")
    for i, (pn, x, y, z, psi) in enumerate(PLACE):
        ob = bpy.data.objects.new(f"INST_BibliotecaV2_{pn}_{i:03d}", protos[pn].data)
        loc = a + (rz @ Vector((x, y, z))) * scale
        ob.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(theta + math.radians(psi), 4, "Z")
        inst.objects.link(ob)
    bpy.context.view_layer.update()
    if not dev:
        write_json()
    return objs, list(protos.values()), B


def write_json():
    c3 = round(math.degrees(THETA), 4)
    lights = []
    for nm, kind, pos, color, br, rng, kw in LIGHTS:
        e = {"name": nm, "type": kind, "pos": list(pos), "color": color, "brightness": br, "range": rng,
             "studio_pos": [round(v, 3) for v in to_studio(*pos)], "night_only": True}
        if "target" in kw:
            e["studio_target"] = [round(v, 3) for v in to_studio(*kw["target"])]
        lights.append(e)
    colls = []
    for name, x0, x1, y0, y1, z0, z1 in COLL:
        c = to_studio((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        colls.append({"name": "BibV2_Col_" + name, "center": [round(v, 3) for v in c],
                      "size": [round(x1 - x0, 3), round(z1 - z0, 3), round(y1 - y0, 3)], "yaw_deg": c3})
    for name, x0, x1, y0, y1, z0, z1, axis in RAMPS:
        run = (y1 - y0) if axis == "y" else (x1 - x0)
        rise = z1 - z0
        ang = math.degrees(math.atan2(rise, run))
        ln = math.hypot(run, rise)
        cz = (z0 + z1) / 2 - 0.5 / math.cos(math.radians(ang))
        c = to_studio((x0 + x1) / 2, (y0 + y1) / 2, cz)
        if axis == "y":  # sobe para +y do desenho = -Z local do Studio -> rotacao +ang em X
            size, rx, rzz = [round(x1 - x0, 3), 1.0, round(ln, 3)], ang, 0.0
        else:  # sobe para +x do desenho = +X local -> rotacao +ang em Z
            size, rx, rzz = [round(ln, 3), 1.0, round(y1 - y0, 3)], 0.0, ang
        colls.append({"name": "BibV2_Rampa_" + name, "center": [round(v, 3) for v in c], "size": size,
                      "yaw_deg": c3, "rx_deg": round(rx, 3), "rz_deg": round(rzz, 3)})
    seats = []
    for pn, x, y, z, psi in PLACE:
        for sx, sy, sz, lx, ly, w, d in PROTO_SEATS.get(pn, ()):
            ox, oy = rot2(sx, sy, psi)
            lx2, ly2 = rot2(lx, ly, psi)
            seats.append({"obj": pn, "pos": [round(v, 3) for v in to_studio(x + ox, y + oy, z + sz)],
                          "look": [round(v, 4) for v in dir_studio(lx2, ly2)], "w": w, "d": d})
    places = [{"proto": PPFX + pn, "draw": [round(x, 3), round(y, 3), round(z, 3)], "psi_deg": psi,
               "pos": [round(v, 3) for v in to_studio(x, y, z)], "yaw_deg": round(c3 + psi, 4)}
              for pn, x, y, z, psi in PLACE]
    meta = {"studio_origin": [round(v, 3) for v in STUDIO0], "shift": list(SHIFT), "theta_deg": c3,
            "rule": "studio = O + Rz(theta) * desenho, eixos Studio (x, z, -y); CFrame yaw = theta (+psi)",
            "safe_zone": {"center": [round(v, 3) for v in to_studio((SAFE[0] + SAFE[1]) / 2, (SAFE[2] + SAFE[3]) / 2,
                                                                    20.0)],
                          "size": [SAFE[1] - SAFE[0], 48.0, SAFE[3] - SAFE[2]], "yaw_deg": c3},
            "studio_scale": 1.0}
    og = {"landmark": "BibliotecaV2", "axes": "desenho (studs, z up); studio_pos ja convertido",
          "head_note": "head: pos = centro-base da cabeca classica (largura 1.76*scale studs)",
          "old_scale_note": "a sala antiga era x1.43 (1.1 x 1.3); aqui escala 1", "slots": []}
    try:
        old = json.load(open(os.path.join(OUT, "library_og_items.json"), encoding="utf-8"))["slots"]
        old_front = {o["item"]: o["front"][1] for o in old}
    except (OSError, KeyError):
        old_front = {}
    for s in SLOTS:
        e = dict(s)
        e["old_front_y"] = old_front.get(s["item"], -1)
        e["studio_pos"] = [round(v, 3) for v in to_studio(*s["pos"])]
        e["studio_front"] = [round(v, 4) for v in dir_studio(s["front"][0], s["front"][1])]
        og["slots"].append(e)
    w = os.path.join
    json.dump({"lights": lights, "meta": meta}, open(w(OUT, "biblioteca_v2_lights.json"), "w"), indent=1)
    json.dump(colls, open(w(OUT, "biblioteca_v2_collision.json"), "w"), indent=1)
    json.dump(seats, open(w(OUT, "v3_biblioteca_v2_seats.json"), "w"), indent=1)
    json.dump({"placements": places, "meta": meta}, open(w(OUT, "biblioteca_v2_placements.json"), "w"), indent=1)
    json.dump(og, open(w(OUT, "biblioteca_v2_og_items.json"), "w"), indent=1, ensure_ascii=False)


def qa(objs):
    sys.path.insert(0, os.path.abspath(os.path.join(_HERE, "..", "..", "..", "..", ".agents", "skills",
                                                    "blender-asset-qa", "scripts")))
    import qa_check
    importlib.reload(qa_check)
    return qa_check.run(objects=[o.name for o in objs], profile="roblox")


def stats(objs):
    return {o.name.replace(PFX, "").replace(PPFX, "P_"): sum(len(pl.vertices) - 2 for pl in o.data.polygons)
            for o in objs}
