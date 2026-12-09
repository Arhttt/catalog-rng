"""Landmarks HANGOUT (Biblioteca, Museu das Raridades, Cafe) em estilo Studs.

Roda dentro do Blender (MCP): exec(open(path, encoding="utf-8").read()).
Constroi na area de showcase (ao lado da fonte/terreno), sem tocar no mapa.
Coordenadas de desenho em studs; S converte para unidades do mapa (1.1 = 1 stud).
Frente de cada predio voltada para -Y. Predios OCOS: portas abertas, pe-direito
>= 9 studs, escadas de 1 stud de degrau para R6 (5 studs de altura).
"""

import importlib
import json
import os
import random
import sys

import bmesh
import bpy

KIT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\stud-world-art-modeling\scripts"
if KIT not in sys.path:
    sys.path.insert(0, KIT)
import stud_pro_kit as kit  # noqa: E402

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import og_items  # noqa: E402
import og_collection  # noqa: E402
import library_interior  # noqa: E402
import museum_trex  # noqa: E402
import cafe_grao_brasa  # noqa: E402
import museum_pro  # noqa: E402
import library_pro  # noqa: E402

importlib.reload(kit)
importlib.reload(og_items)
importlib.reload(og_collection)
importlib.reload(library_interior)
importlib.reload(museum_trex)
importlib.reload(cafe_grao_brasa)
importlib.reload(museum_pro)
importlib.reload(library_pro)

S = 1.1
T = 1.5  # espessura das paredes (studs)
GROUND_Z = -1.5
ROW_Y = 118.0
RNG = random.Random(11)
NG = bpy.data.node_groups.get("NG_StudBump1x1") or kit.get_or_create_stud_node_group()

PAL = {
    "stone_l": ("A3A2A5", 0.66), "stone_m": ("8A8990", 0.68), "stone_d": ("6B6A70", 0.72),
    "glass": ("B4D2E4", 0.12), "white": ("F0F2F5", 0.5), "white2": ("E7E7EC", 0.5),
    "iron": ("2A2E36", 0.42), "gold": ("EBB434", 0.32), "yellow": ("F2D03B", 0.45),
    "lamp": ("FFE9A8", 0.3), "red": ("D9383A", 0.48), "blue": ("3888E8", 0.48),
    "purple": ("8A46D9", 0.45), "leaf": ("63B847", 0.56), "leaf_d": ("468C32", 0.58),
    "terra": ("B5643C", 0.7), "snow": ("F7F9FC", 0.6), "orange": ("F08A24", 0.5),
    "neon_p": ("FF6FB5", 0.3), "neon_b": ("5AD1FF", 0.3), "cyan": ("6FE8FF", 0.2),
    "timber": ("2B211C", 0.74), "wood": ("43332A", 0.7), "wood_m": ("564236", 0.68),
    "wood_l": ("7A5C45", 0.66), "roof_m": ("957977", 0.62), "roof_d": ("6E5A5B", 0.66),
    "roof_l": ("AA8E8C", 0.6), "frame": ("1B2A35", 0.5),
    "brick": ("E2DCBC", 0.64), "brick_d": ("D3BE96", 0.66), "column": ("DFDFDE", 0.55),
    "slate1": ("20313E", 0.58), "slate2": ("2A4253", 0.58), "slate3": ("3A5068", 0.56),
    "cwall": ("958988", 0.66), "cwall_d": ("776C6A", 0.7), "cpink": ("E9DADA", 0.6),
    "cred": ("965555", 0.6), "roof_e": ("111111", 0.6), "roof_t": ("D3BE96", 0.64),
    "awn_w": ("F0F2F5", 0.55), "coffee": ("5A3A22", 0.5), "tred": ("D9383A", 0.5),
    "r_common": ("B0B4BA", 0.5), "r_uncommon": ("5BD15B", 0.45), "r_rare": ("3C8DFF", 0.4),
    "r_epic": ("A64DFF", 0.4), "r_legend": ("FFC234", 0.3), "r_mythic": ("FF4D6A", 0.35),
    "r_godly": ("00FFF0", 0.25), "r_imposs": ("FF2080", 0.25),
    "dom": ("17161C", 0.35), "silver": ("C9CED6", 0.25), "ice": ("9FE3FF", 0.3),
    "rb_yellow": ("F5CD30", 0.5), "rb_blue": ("0D69AC", 0.5), "rb_green": ("A4BD47", 0.55),
    "bone": ("E6D8B4", 0.62), "bone_d": ("B39A72", 0.68), "velvet": ("8C1F2E", 0.7),
}
NO_STUDS = {"glass", "gold", "lamp", "iron", "neon_p", "neon_b", "cyan", "r_legend", "r_godly", "r_imposs", "dom", "silver", "ice",
            "rb_yellow", "rb_blue", "rb_green", "bone", "bone_d"}
_MATS: dict = {}
_PLANES: dict = {}
_BUCKET = 0.001  # studs (1.1 mm > eps 1 mm do qa_check)

FONT = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"], "I": ["111", "010", "010", "010", "111"],
    "L": ["100", "100", "100", "100", "111"], "O": ["010", "101", "101", "101", "010"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "G": ["011", "100", "101", "101", "011"], "R": ["110", "101", "110", "101", "101"],
    "K": ["101", "101", "110", "101", "101"], "H": ["101", "101", "111", "101", "101"],
    "D": ["110", "101", "101", "101", "110"], "N": ["101", "111", "111", "101", "101"],
    "V": ["101", "101", "101", "101", "010"], "Y": ["101", "101", "010", "010", "010"],
    " ": ["000", "000", "000", "000", "000"],
}
BOOK_COLS = ("red", "blue", "leaf_d", "yellow", "purple", "wood_l", "cred", "slate2", "white", "orange")


def mat(key):
    if key not in _MATS:
        hx, rough = PAL[key]
        _MATS[key] = kit.get_or_create_material(
            "M_LM_" + key, hx, roughness=rough, stud_ng=None if key in NO_STUDS else NG
        )
    return _MATS[key]


def _uniq(axis, sign, v, jit=0.2):
    """Expande o limite para fora com um offset unico por plano (zero faces coplanares)."""
    used = _PLANES.setdefault((axis, sign), set())
    nv = v
    for k in range(800):
        hi = jit if k < 400 else jit * (1.0 + 2.0 * (k - 400) / 400)  # plano saturado: amplia a busca
        nv = v + sign * RNG.uniform(0.006, hi)
        b = round(nv / _BUCKET)
        if b not in used and b - 1 not in used and b + 1 not in used:
            used.add(b)
            return nv
    return nv


class Part:
    def __init__(self, name):
        self.name, self.bm, self.keys = name, bmesh.new(), []

    def box(self, key, x0, x1, y0, y1, z0, z1, exact=False, jit=0.2):
        if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        if key not in self.keys:
            self.keys.append(key)
        idx = self.keys.index(key)
        if exact:
            for ax, sg, v in ((0, -1, x0), (0, 1, x1), (1, -1, y0), (1, 1, y1), (2, -1, z0), (2, 1, z1)):
                _PLANES.setdefault((ax, sg), set()).add(round(v / _BUCKET))
            kit._add_box(self.bm, x0, x1, y0, y1, z0, z1, idx)
        else:
            kit._add_box(self.bm, _uniq(0, -1, x0, jit), _uniq(0, 1, x1, jit), _uniq(1, -1, y0, jit),
                         _uniq(1, 1, y1, jit), _uniq(2, -1, z0, jit), _uniq(2, 1, z1, jit), idx)

    def fbox(self, key, face, fp, u0, u1, n0, n1, z0, z1):
        """Caixa relativa a uma fachada: u ao longo da parede, n para fora do plano fp."""
        if face == "-y":
            self.box(key, u0, u1, fp - n1, fp - n0, z0, z1)
        elif face == "+y":
            self.box(key, u0, u1, fp + n0, fp + n1, z0, z1)
        elif face == "-x":
            self.box(key, fp - n1, fp - n0, u0, u1, z0, z1)
        else:
            self.box(key, fp + n0, fp + n1, u0, u1, z0, z1)

    def finish(self, col, origin):
        if not self.bm.verts:
            self.bm.free()
            return None
        bmesh.ops.scale(self.bm, vec=(S, S, S), verts=self.bm.verts)
        return kit.finalize_bmesh_object(col, self.name, self.bm, [mat(k) for k in self.keys], location=origin)


# ============================================================================= helpers
def wall(p, key, axis, u0, u1, t0, t1, z0, z1, holes=()):
    """Parede oca com aberturas reais (portas/janelas). axis 0: corre em X; 1: corre em Y."""
    hs = [(max(u0, a), min(u1, b), max(z0, c), min(z1, d)) for a, b, c, d in holes if b > u0 and a < u1]
    cuts = sorted({u0, u1} | {c for h in hs for c in (h[0], h[1]) if u0 < c < u1})
    for ua, ub in zip(cuts, cuts[1:]):
        mid = (ua + ub) / 2
        z = z0
        segs = []
        for za, zb in sorted((h[2], h[3]) for h in hs if h[0] < mid < h[1]):
            if za > z:
                segs.append((z, za))
            z = max(z, zb)
        if z < z1:
            segs.append((z, z1))
        for za, zb in segs:
            if axis == 0:
                p.box(key, ua, ub, t0, t1, za, zb, exact=True)
            else:
                p.box(key, t0, t1, ua, ub, za, zb, exact=True)


def opening(p, face, fp, ua, ub, za, zb, frame="white", glass=True, mull=False, sill="wood_l", head=True):
    """Moldura + vidro recuado para um buraco feito por wall(). fp = plano externo da parede."""
    if glass:
        p.fbox("glass", face, fp, ua, ub, -0.9, -0.6, za, zb)
        if mull:
            uc = (ua + ub) / 2
            p.fbox(frame, face, fp, uc - 0.2, uc + 0.2, -1.0, -0.45, za, zb)
            zm = za + (zb - za) * 0.6
            p.fbox(frame, face, fp, ua, ub, -1.0, -0.45, zm - 0.2, zm + 0.2)
    p.fbox(frame, face, fp, ua - 0.7, ua + 0.05, -0.3, 0.4, za - 0.05, zb + 0.05)
    p.fbox(frame, face, fp, ub - 0.05, ub + 0.7, -0.3, 0.4, za - 0.05, zb + 0.05)
    if head:
        p.fbox(frame, face, fp, ua - 0.7, ub + 0.7, -0.3, 0.45, zb - 0.05, zb + 0.7)
    if sill and za > 1.5:
        p.fbox(sill, face, fp, ua - 1.0, ub + 1.0, -0.3, 0.9, za - 0.7, za + 0.05)


def window(p, face, fp, uc, w, z0, h, frame="white", arch=0, sill="wood_l"):
    """Janela aplicada em superficie solida (sem buraco)."""
    u0, u1, t = uc - w / 2, uc + w / 2, 0.7
    p.fbox("glass", face, fp, u0 + t - 0.1, u1 - t + 0.1, -0.3, 0.12, z0 + t - 0.1, z0 + h - t + 0.1)
    p.fbox(frame, face, fp, u0, u0 + t, -0.2, 0.45, z0, z0 + h)
    p.fbox(frame, face, fp, u1 - t, u1, -0.2, 0.45, z0, z0 + h)
    p.fbox(frame, face, fp, u0, u1, -0.2, 0.45, z0 + h - t, z0 + h)
    p.fbox(frame, face, fp, u0, u1, -0.2, 0.45, z0, z0 + t)
    p.fbox(frame, face, fp, uc - 0.2, uc + 0.2, -0.1, 0.3, z0 + t, z0 + h - t)
    for k in range(1, arch + 1):
        ins = k * w / (2 * (arch + 1))
        p.fbox(frame, face, fp, u0 + ins, u1 - ins, -0.2, 0.45, z0 + h - 0.3 + (k - 1) * 0.9, z0 + h + k * 0.9)
    if sill:
        p.fbox(sill, face, fp, u0 - 0.5, u1 + 0.5, -0.2, 1.0, z0 - 0.6, z0 + 0.1)


def flowerbox(p, face, fp, ua, ub, z):
    p.fbox("wood_m", face, fp, ua, ub, -0.2, 1.7, z - 1.6, z)
    p.fbox("leaf_d", face, fp, ua + 0.2, ub - 0.2, 0.3, 1.5, z - 0.2, z + 0.5)
    cols = ("red", "yellow", "purple", "white")
    n = max(2, int((ub - ua) // 1.6))
    for i in range(n):
        uu = ua + 0.5 + i * (ub - ua - 1.0) / max(1, n - 1)
        p.fbox(cols[i % 4], face, fp, uu - 0.35, uu + 0.35, 0.5, 1.3, z + 0.2, z + 0.9)


def text(p, key, face, fp, uc, z0, txt, px=0.8, n0=-0.1, n1=0.4):
    widths = [len(FONT[c][0]) for c in txt]
    u = uc - (sum(widths) + len(txt) - 1) * px / 2
    for c in txt:
        rows = FONT[c]
        for r, row in enumerate(rows):
            for k, ch in enumerate(row):
                if ch == "1":
                    p.fbox(key, face, fp, u + k * px, u + (k + 1) * px, n0, n1, z0 + (4 - r) * px, z0 + (5 - r) * px)
        u += (len(rows[0]) + 1) * px


def gable_roof(p, xc, half0, z0, zpk, y0, y1, step=2.25, thick=4.2, cols=("roof_d", "roof_m", "roof_l"),
               infill=None, cap=True):
    """Telhado A stepped (cumeeira em Y). infill=(part, key, [(ya, yb, holes), ...]) fecha as empenas."""
    n = max(2, round((zpk - z0) / step))
    for i in range(n):
        za, zb = z0 + i * step, z0 + (i + 1) * step
        w = half0 - (half0 - 1.6) * i / (n - 1)
        key = cols[0] if i == 0 else cols[1 + (i % 2)]
        if w <= thick + 0.8:
            p.box(key, xc - w, xc + w, y0, y1, za, zb)
        else:
            p.box(key, xc - w, xc - w + thick, y0, y1, za, zb)
            p.box(key, xc + w - thick, xc + w, y0, y1, za, zb)
            if infill is not None:
                ip, ik, ends = infill
                for ya, yb, holes in ends:
                    wall(ip, ik, 0, xc - w + thick - 0.3, xc + w - thick + 0.3, ya, yb, za, zb, holes)
    top = z0 + n * step
    if cap:
        p.box(cols[0], xc - 2.0, xc + 2.0, y0 - 0.4, y1 + 0.4, top - 0.2, top + 1.1)
    return top


def hip_roof(p, x0, x1, y0, y1, z0, n, step, dx, dy, cols):
    for i in range(n):
        key = cols[0] if i == 0 else cols[1 + (i % 2)]
        p.box(key, x0 + i * dx, x1 - i * dx, y0 + i * dy, y1 - i * dy, z0 + i * step, z0 + (i + 1) * step)
    return z0 + n * step


def band(p, key, x0, x1, y0, y1, z0, z1, out=0.3):
    p.fbox(key, "-y", y0, x0 - out, x1 + out, -0.2, out, z0, z1)
    p.fbox(key, "+y", y1, x0 - out, x1 + out, -0.2, out, z0, z1)
    p.fbox(key, "-x", x0, y0, y1, -0.2, out, z0, z1)
    p.fbox(key, "+x", x1, y0, y1, -0.2, out, z0, z1)


def stripe_ring(p, keys, x0, x1, y0, y1, z0, z1, w=2.0, out=0.35):
    i = 0
    for face, fp, u0, u1 in (("-y", y0, x0, x1), ("+y", y1, x0, x1), ("-x", x0, y0, y1), ("+x", x1, y0, y1)):
        u = u0
        while u < u1 - 0.1:
            p.fbox(keys[i % len(keys)], face, fp, u, min(u + w, u1), -0.2, out, z0, z1)
            u += w
            i += 1


def posts(p, key, face, fp, us, z0, z1, w=1.6, n1=0.4):
    for u in us:
        p.fbox(key, face, fp, u - w / 2, u + w / 2, -0.6, n1, z0, z1)


def lamp_post(p, x, y, h=10.0, z=0.0):
    p.box("stone_d", x - 0.9, x + 0.9, y - 0.9, y + 0.9, z, z + 0.8)
    p.box("iron", x - 0.35, x + 0.35, y - 0.35, y + 0.35, z + 0.6, z + h + 0.2)
    p.box("iron", x - 0.8, x + 0.8, y - 0.8, y + 0.8, z + h, z + h + 0.5)
    p.box("lamp", x - 0.7, x + 0.7, y - 0.7, y + 0.7, z + h + 0.4, z + h + 1.9)
    p.box("iron", x - 0.95, x + 0.95, y - 0.95, y + 0.95, z + h + 1.8, z + h + 2.4)
    p.box("iron", x - 0.3, x + 0.3, y - 0.3, y + 0.3, z + h + 2.3, z + h + 2.9)


def pendant(p, x, y, zc, length=4.0, shade="gold"):
    """Luminaria pendurada no teto zc (cabo penetra o teto)."""
    p.box("iron", x - 0.15, x + 0.15, y - 0.15, y + 0.15, zc - length, zc + 0.15)
    p.box(shade, x - 0.9, x + 0.9, y - 0.9, y + 0.9, zc - length - 1.0, zc - length + 0.1)
    p.box("lamp", x - 0.5, x + 0.5, y - 0.5, y + 0.5, zc - length - 1.5, zc - length - 0.9)


def bush(p, x, y, r=2.0, z=0.0, flowers=True):
    p.box("leaf_d", x - r, x + r, y - r * 0.8, y + r * 0.8, z, z + r * 1.1)
    p.box("leaf", x - r * 0.75, x + r * 0.6, y - r * 0.6, y + r * 0.7, z + r * 0.9, z + r * 1.7)
    p.box("leaf", x - r * 0.2, x + r * 0.9, y - r * 0.9, y + r * 0.4, z + r * 0.5, z + r * 1.4)
    if flowers:
        p.box("yellow", x - r * 0.5, x - r * 0.2, y - r * 0.95, y - r * 0.6, z + r * 1.0, z + r * 1.3)
        p.box("red", x + r * 0.3, x + r * 0.6, y - r * 1.0, y - r * 0.7, z + r * 0.7, z + r * 1.0)


def potted_plant(p, x, y, z=1.0, r=1.2):
    p.box("terra", x - r, x + r, y - r, y + r, z, z + 2.0)
    p.box("terra", x - r - 0.2, x + r + 0.2, y - r - 0.2, y + r + 0.2, z + 1.6, z + 2.2)
    bush(p, x, y, r=r * 1.2, z=z + 2.0, flowers=False)


def beanbag(p, x, y, z, key):
    p.box(key, x - 2, x + 2, y - 2, y + 2, z, z + 1.6)
    p.box(key, x - 1.5, x + 1.5, y - 1.2, y + 2.2, z + 1.4, z + 2.8)


def chair(p, x, y, z, face, seat="wood_m", cushion="cred"):
    """Cadeira com encosto do lado `face` ('-x','+x','-y','+y')."""
    p.box(seat, x - 0.8, x + 0.8, y - 0.8, y + 0.8, z, z + 2.0)
    p.box(cushion, x - 0.7, x + 0.7, y - 0.7, y + 0.7, z + 1.9, z + 2.3)
    bx = {"-x": (x - 0.8, x - 0.3, y - 0.8, y + 0.8), "+x": (x + 0.3, x + 0.8, y - 0.8, y + 0.8),
          "-y": (x - 0.8, x + 0.8, y - 0.8, y - 0.3), "+y": (x - 0.8, x + 0.8, y + 0.3, y + 0.8)}[face]
    p.box(seat, bx[0], bx[1], bx[2], bx[3], z + 2.0, z + 5.0)


def table(p, x, y, z, hw=1.8, hd=1.8, top="tred", rim="cred", h=3.6):
    p.box("iron", x - 0.9, x + 0.9, y - 0.9, y + 0.9, z, z + 0.4)
    p.box("iron", x - 0.3, x + 0.3, y - 0.3, y + 0.3, z + 0.3, z + h)
    p.box(rim, x - hw - 0.15, x + hw + 0.15, y - hd - 0.15, y + hd + 0.15, z + h - 0.1, z + h + 0.3)
    p.box(top, x - hw, x + hw, y - hd, y + hd, z + h, z + h + 0.6)


def stool(p, x, y, z, seat="tred", h=2.6):
    p.box("iron", x - 0.25, x + 0.25, y - 0.25, y + 0.25, z, z + h)
    p.box("iron", x - 0.7, x + 0.7, y - 0.7, y + 0.7, z, z + 0.3)
    p.box(seat, x - 0.9, x + 0.9, y - 0.9, y + 0.9, z + h - 0.2, z + h + 0.4)


def umbrella(p, x, y, z, a="cred", b="awn_w", r=4.5):
    p.box("iron", x - 0.2, x + 0.2, y - 0.2, y + 0.2, z, z + 8.2)
    xs = -r
    j = 0
    while xs < r - 0.01:
        p.box(a if j % 2 else b, x + xs, x + xs + 1.5, y - r, y + r, z + 6.0, z + 6.6)
        xs += 1.5
        j += 1
    p.box(b, x - r * 0.66, x + r * 0.66, y - r * 0.66, y + r * 0.66, z + 6.5, z + 7.3)
    p.box(a, x - r * 0.33, x + r * 0.33, y - r * 0.33, y + r * 0.33, z + 7.2, z + 7.9)
    p.box("gold", x - 0.4, x + 0.4, y - 0.4, y + 0.4, z + 7.8, z + 8.5)


def string_lights(p, pts, z, keys=("lamp",)):
    """Varal reto entre pontos alinhados a X ou Y (postes devem existir nas pontas)."""
    k = 0
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        if abs(ya - yb) < 1e-6:
            p.box("iron", min(xa, xb), max(xa, xb), ya - 0.1, ya + 0.1, z - 0.1, z + 0.1)
            x = min(xa, xb) + 2.0
            while x < max(xa, xb) - 1.0:
                p.box(keys[k % len(keys)], x - 0.3, x + 0.3, ya - 0.3, ya + 0.3, z - 0.8, z)
                x += 2.6
                k += 1
        else:
            p.box("iron", xa - 0.1, xa + 0.1, min(ya, yb), max(ya, yb), z - 0.1, z + 0.1)
            y = min(ya, yb) + 2.0
            while y < max(ya, yb) - 1.0:
                p.box(keys[k % len(keys)], xa - 0.3, xa + 0.3, y - 0.3, y + 0.3, z - 0.8, z)
                y += 2.6
                k += 1


def light_pole(p, x, y, z, h):
    p.box("iron", x - 0.35, x + 0.35, y - 0.35, y + 0.35, z, z + h)
    p.box("iron", x - 0.6, x + 0.6, y - 0.6, y + 0.6, z + h - 0.2, z + h + 0.4)


# ============================================================================= BIBLIOTECA
def build_library(col, origin):
    """Biblioteca em nivel pro (library_pro.py): mesmo lote, mesma silhueta, interior/slots OG mantidos."""
    return library_pro.build(globals(), col, origin)



# ============================================================================= MUSEU DAS RARIDADES
def museum_plant(p, x, y, tall=False):
    p.box("terra", x - 1.3, x + 1.3, y - 1.3, y + 1.3, 0.9, 3.0)
    p.box("cwall_d", x - 1.5, x + 1.5, y - 1.5, y + 1.5, 2.8, 3.3)
    p.box("coffee", x - 1.1, x + 1.1, y - 1.1, y + 1.1, 3.0, 3.4)
    if tall:
        p.box("wood", x - 0.25, x + 0.25, y - 0.25, y + 0.25, 3.3, 8.5)
        bush(p, x + 0.5, y - 0.3, r=1.3, z=5.0, flowers=False)
        bush(p, x, y, r=2.2, z=7.2, flowers=False)
    else:
        bush(p, x, y, r=1.6, z=3.2, flowers=False)
        for dx, dy in ((-0.7, 0.4), (0.6, -0.5), (0.1, 0.8)):
            p.box("leaf", x + dx - 0.2, x + dx + 0.2, y + dy - 0.2, y + dy + 0.2, 4.5, 6.6)


def stanchion(p, x, y):
    p.box("gold", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.9, 4.0)
    p.box("gold", x - 0.5, x + 0.5, y - 0.5, y + 0.5, 4.0, 4.5)
    p.box("gold", x - 0.6, x + 0.6, y - 0.6, y + 0.6, 0.9, 1.2)


FACE_N = {"-y": (0, -1, 0), "+y": (0, 1, 0), "-x": (-1, 0, 0), "+x": (1, 0, 0)}


def _face_pt(face, fp, u, n, z):
    if face == "-y":
        return (u, fp - n, z)
    if face == "+y":
        return (u, fp + n, z)
    if face == "-x":
        return (fp - n, u, z)
    return (fp + n, u, z)


def canvas_obj(col, origin, name, face, fp, u0, u1, n0, n1, z0, z1):
    """Tela do quadro: caixa fina; a face voltada para a sala tem UV 0-1 (nao espelhado) para o print."""
    bm = bmesh.new()
    vs = {}
    for a, u in enumerate((u0, u1)):
        for b, n in enumerate((n0, n1)):
            for c, z in enumerate((z0, z1)):
                x, y, zz = _face_pt(face, fp, u, n, z)
                vs[(a, b, c)] = bm.verts.new((x * S, y * S, zz * S))
    for q in (((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
              ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
              ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))):
        bm.faces.new([vs[k] for k in q])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    uv = bm.loops.layers.uv.new("UVMap")
    fn = FACE_N[face]
    flip = face in ("+y", "-x")  # direita do observador = -u
    inv = {id(v): k for k, v in vs.items()}
    for f in bm.faces:
        front = f.normal.dot(fn) > 0.9
        idx = [inv[id(lp.vert)] for lp in f.loops]
        var = [q for q in range(3) if len({k[q] for k in idx}) > 1]  # 2 eixos que variam na face
        for lp, k in zip(f.loops, idx):
            if front:
                lp[uv].uv = ((1 - k[0]) if flip else k[0], k[2])
            else:  # laterais: mini-ilha valida no canto (escondida pela moldura)
                lp[uv].uv = (0.02 * k[var[0]], 0.02 * k[var[1]])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(kit.get_or_create_material("M_LM_Museum_Canvas", "F0F2F5", roughness=0.6, stud_ng=None))
    ob = bpy.data.objects.new(name, me)
    ob.location = origin
    ob["PrintSlot"] = name[-2:]
    col.objects.link(ob)
    return ob


def gallery_frame(p, col, origin, slot, face, fp, cx, z0, cw, ch, spot=True, bw=0.6):
    u0, u1, z1 = cx - cw / 2, cx + cw / 2, z0 + ch
    p.fbox("wood", face, fp, u0 - 0.2, u1 + 0.2, -0.05, 0.2, z0 - 0.2, z1 + 0.2)  # +ate 0.2 de _uniq
    p.fbox("gold", face, fp, u0 - bw, u1 + bw, -0.05, 0.8, z1, z1 + bw)
    p.fbox("gold", face, fp, u0 - bw, u1 + bw, -0.05, 0.8, z0 - bw, z0)
    p.fbox("gold", face, fp, u0 - bw, u0, -0.05, 0.8, z0, z1)
    p.fbox("gold", face, fp, u1, u1 + bw, -0.05, 0.8, z0, z1)
    p.fbox("gold", face, fp, cx - 1.2, cx + 1.2, -0.05, 0.35, z0 - bw - 1.2, z0 - bw - 0.4)
    p.fbox("frame", face, fp, cx - 1.0, cx + 1.0, 0.3, 0.4, z0 - bw - 1.1, z0 - bw - 0.5)
    if spot:
        zt = z1 + bw
        p.fbox("iron", face, fp, cx - 0.15, cx + 0.15, -0.05, 2.0, zt + 0.6, zt + 0.9)
        p.fbox("iron", face, fp, cx - 0.6, cx + 0.6, 1.6, 2.6, zt + 0.2, zt + 1.0)
        p.fbox("lamp", face, fp, cx - 0.4, cx + 0.4, 1.8, 2.4, zt + 0.05, zt + 0.25)
    return canvas_obj(col, origin, f"SM_LM_Museum_Canvas_{slot:02d}", face, fp, u0 - 0.1, u1 + 0.1,
                      0.52, 0.62, z0 - 0.1, z1 + 0.1)


def expo_panel(p, x0, x1, y0, y1, z1):
    """Painel solto de exposicao (parede baixa escura com capa dourada)."""
    p.box("slate2", x0, x1, y0, y1, 0.9, z1)
    p.box("gold", x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, z1, z1 + 0.4)
    p.box("stone_d", x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 0.9, 1.5)


def museum_collision(col, origin):
    """Caixa invisivel na area das cordas: o jogador nao entra entre as costelas nem pula na plataforma."""
    bm = bmesh.new()
    kit._add_box(bm, -21 * S, 21 * S, 15 * S, 35 * S, 1.05 * S, 11.5 * S, 0)
    ob = kit.finalize_bmesh_object(col, "SM_LM_Museum_TRex_Collision", bm, [mat("iron")], location=origin)
    ob.display_type = "WIRE"
    ob.hide_render = True
    return ob


def write_lights(filename, lights):
    """Luzes (coordenadas locais em unidades do mapa) -> JSON em studs para recriar no Studio."""
    def st(v):
        return [round(c * S, 3) for c in v]

    out = []
    for lt in lights:
        d = dict(lt)
        for k in ("pos", "target"):
            if k in d:
                d[k] = st(d[k])
        out.append(d)
    path = os.path.join(_HERE, "..", "..", "..", "fbx", "map", filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"color": "#FFE9A8", "lights": out}, f, indent=1)


def write_og_slots(filename, slots, origin):
    """Lugares dos itens REAIS do catalogo para o Studio: posicoes em studs relativas a origem da Biblioteca."""
    out = [dict(sl, pos=[round(c * S, 3) for c in sl["pos"]]) for sl in slots]
    path = os.path.join(_HERE, "..", "..", "..", "fbx", "map", filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"landmark": "Library", "origin_blender": [round(c, 3) for c in origin], "axes": "Blender (Z up)",
                   "head_note": "head: pos = centro-base da cabeca classica (largura 1.76*scale studs)",
                   "slots": out}, f, indent=1)


def write_museum_lights(spots, pendants):
    """Luzes para recriar no Studio. Posicoes em studs, eixos do Blender (Z para cima), relativas a origem."""
    def st(v):
        return [round(c * S, 3) for c in v]

    lights = [{"name": f"Spot_Canvas_{slot:02d}", "type": "SpotLight", "pos": st(a), "target": st(b)}
              for slot, a, b in spots]
    lights += [{"name": f"Pendant_{i:02d}", "type": "PointLight", "pos": st((x, y, 19.4))}
               for i, (x, y) in enumerate(pendants, start=1)]
    path = os.path.join(_HERE, "..", "..", "..", "fbx", "map", "museum_lights.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"color": "#FFE9A8", "lights": lights}, f, indent=1)


def build_museum(col, origin):
    """Museu das Raridades em nivel pro (museum_pro.py + museum_pro_interior.py)."""
    return museum_pro.build(globals(), col, origin)


def build_museum_legacy(col, origin):
    sh, rf, tr = Part("SM_LM_Museum_Shell"), Part("SM_LM_Museum_Roof"), Part("SM_LM_Museum_Trim")
    it, pr = Part("SM_LM_Museum_Interior"), Part("SM_LM_Museum_Props")
    sh.box("stone_m", -40, 40, 0, 50, 0, 1, exact=True)
    band(tr, "stone_d", -40, 40, 0, 50, 0, 1.2, out=0.35)

    def bays(u0, u1, skip=None):
        out, u = [], u0 + 1.25
        while u + 5.5 <= u1 - 1.0:
            if not (skip and u < skip[1] and u + 5.5 > skip[0]):
                out.append((u, u + 5.5, 2.5, 14.5))
            u += 7.0
        return out

    fb = bays(-40, 40, skip=(-7, 7))
    sb = bays(T, 50 - T)
    # terreo: vitrine (caixilhos escuros + vidro) ; superior: tijolo creme
    wall(sh, "frame", 0, -40, 40, 0, T, 1, 16, fb + [(-5, 5, 1, 12)])
    wall(sh, "frame", 1, T, 50 - T, -40, -40 + T, 1, 16, sb)
    wall(sh, "frame", 1, T, 50 - T, 40 - T, 40, 1, 16, sb)
    uw = [(-37.5, -32.5), (-28.5, -23.5), (-16.5, -11.5), (11.5, 16.5), (23.5, 28.5), (32.5, 37.5)]
    wall(sh, "brick", 0, -40, 40, 0, T, 16, 26, [(a, b, 18, 24) for a, b in uw])
    sw = [(15, 20, 18, 24), (30, 35, 18, 24)]
    wall(sh, "brick", 1, T, 50 - T, -40, -40 + T, 16, 26, sw)
    wall(sh, "brick", 1, T, 50 - T, 40 - T, 40, 16, 26, sw)
    wall(sh, "brick", 0, -40, 40, 50 - T, 50, 1, 26, [(-36, -30, 18, 24), (30, 36, 18, 24)])
    for face, fp, bl in (("-y", 0, fb), ("-x", -40, sb), ("+x", 40, sb)):
        for a, b, c, d in bl:
            tr.fbox("glass", face, fp, a, b, -0.9, -0.6, c, d)
            tr.fbox("frame", face, fp, a, b, -1.0, -0.45, 10.6, 11.0)
            tr.fbox("frame", face, fp, (a + b) / 2 - 0.15, (a + b) / 2 + 0.15, -1.0, -0.45, c, d)
    for a, b in uw:
        opening(tr, "-y", 0, a, b, 18, 24, frame="white2", mull=True, sill="stone_l")
    for a, b, c, d in sw:
        opening(tr, "-x", -40, a, b, c, d, frame="white2", mull=True, sill="stone_l")
        opening(tr, "+x", 40, a, b, c, d, frame="white2", mull=True, sill="stone_l")
    for a, b in ((-36, -30), (30, 36)):
        opening(tr, "+y", 50, a, b, 18, 24, frame="white2", mull=True, sill="stone_l")
    band(tr, "slate2", -40, 40, 0, 50, 15.4, 16.8, out=0.6)
    band(tr, "brick_d", -40, 40, 0, 50, 16.8, 17.3, out=0.15)
    band(tr, "frame", -40, 40, 0, 50, 25.2, 26.4, out=0.5)
    for x0 in (-22.6, 17.4, -31.9, 29.1):  # ripas de madeira entre janelas
        wdt = 5.2 if abs(x0) > 20 and abs(x0) < 25 or x0 in (-22.6, 17.4) else 2.8
        k = 0
        while k * 1.4 < wdt:
            tr.fbox("wood_m", "-y", 0, x0 + k * 1.4, x0 + k * 1.4 + 0.6, -0.1, 0.4, 17.4, 25.2)
            k += 1
    # cobertura em anel (ardosia) + tambor com janelas + cupula escalonada
    cols = ("frame", "slate1", "slate2", "slate1")
    for k in range(4):
        ox0, ox1, oy0, oy1 = -42 + 3 * k, 42 - 3 * k, -2 + 3 * k, 52 - 3 * k
        z0 = 26 + 2 * k
        key = cols[k]
        rf.box(key, ox0, ox1, oy0, 8, z0, z0 + 2)
        rf.box(key, ox0, ox1, 42, oy1, z0, z0 + 2)
        rf.box(key, ox0, -17, 8, 42, z0, z0 + 2)
        rf.box(key, 17, ox1, 8, 42, z0, z0 + 2)
    dwx = [(-10, -6, 35, 39), (-2, 2, 35, 39), (6, 10, 35, 39)]
    dwy = [(14, 18, 35, 39), (23, 27, 35, 39), (32, 36, 35, 39)]
    wall(sh, "brick", 0, -17, 17, 8, 8 + T, 26, 41, dwx)
    wall(sh, "brick", 0, -17, 17, 42 - T, 42, 26, 41, dwx)
    wall(sh, "brick", 1, 8 + T, 42 - T, -17, -17 + T, 26, 41, dwy)
    wall(sh, "brick", 1, 8 + T, 42 - T, 17 - T, 17, 26, 41, dwy)
    for a, b, c, d in dwx:
        opening(tr, "-y", 8, a, b, c, d, frame="white2", sill=None)
        opening(tr, "+y", 42, a, b, c, d, frame="white2", sill=None)
    for a, b, c, d in dwy:
        opening(tr, "-x", -17, a, b, c, d, frame="white2", sill=None)
        opening(tr, "+x", 17, a, b, c, d, frame="white2", sill=None)
    band(tr, "frame", -17, 17, 8, 42, 40.4, 41.6, out=0.5)
    top = hip_roof(rf, -18.5, 18.5, 6.5, 43.5, 41, 8, 2.0, 2.1, 2.1, ("frame", "slate1", "slate2"))
    rf.box("gold", -1.6, 1.6, 23.4, 26.6, top - 0.2, top + 2.4)
    rf.box("cyan", -1.2, 1.2, 23.8, 26.2, top + 0.4, top + 1.8)
    rf.box("gold", -1.9, 1.9, 23.1, 26.9, top + 2.3, top + 2.9)
    rf.box("gold", -0.3, 0.3, 24.7, 25.3, top + 2.8, top + 5.5)
    rf.box("gold", -0.7, 0.7, 24.3, 25.7, top + 5.2, top + 6.4)
    # torre (essencia) na quina oeste
    sh.box("brick", -52, -40.0, -2, 12, 0, 40)
    band(tr, "frame", -52, -40, -2, 12, 15.4, 16.6, out=0.4)
    band(tr, "frame", -52, -40, -2, 12, 39.2, 40.4, out=0.5)
    for z in (5, 19, 29):
        window(tr, "-y", -2, -46, 4, z, 6.5, frame="white2", arch=1 if z == 29 else 0, sill="stone_l")
        window(tr, "-x", -52, 5, 4, z, 6.5, frame="white2", arch=1 if z == 29 else 0, sill="stone_l")
    ttop = hip_roof(rf, -53.5, -38.5, -3.5, 13.5, 40.2, 6, 2.0, 1.15, 1.25, ("frame", "slate1", "slate2"))
    rf.box("gold", -46.6, -45.4, 4.4, 5.6, ttop - 0.2, ttop + 3.5)
    rf.box("gold", -47.1, -44.9, 3.9, 6.1, ttop + 3.1, ttop + 4.6)
    # portico classico + letreiro MUSEU
    pr.box("stone_m", -11, 11, -8, 0.4, 0, 1.0)
    pr.box("stone_l", -9.5, 9.5, -10, -7.8, 0, 0.5)
    for x in (-7.5, -2.5, 2.5, 7.5):
        tr.box("stone_l", x - 1.3, x + 1.3, -7, -4.2, 0.9, 2.0)
        tr.box("column", x - 0.9, x + 0.9, -6.5, -4.7, 1.8, 15.2)
        tr.box("stone_l", x - 1.3, x + 1.3, -7, -4.2, 14.4, 15.4)
    tr.box("brick", -10.5, 10.5, -7.4, 0.6, 15.2, 19.8)
    tr.fbox("slate2", "-y", -7.4, -9.6, 9.6, -0.2, 0.3, 15.5, 19.6)
    text(tr, "gold", "-y", -7.4, 0, 15.75, "MUSEU", px=0.75, n0=0.2, n1=0.55)
    for i, hw in enumerate((10.5, 7.8, 5.1, 2.4)):
        tr.box("brick", -hw, hw, -7.0, 0.6, 19.6 + i * 1.3, 21.1 + i * 1.3)
    tr.fbox("gold", "-y", -7.0, -1.2, 1.2, -0.2, 0.4, 21.0, 23.2)
    # ---------- interior: T-Rex de ossos e parede de quadros (prints dos amigos)
    canvases = []
    spots = []
    it.box("velvet", -3, 3, 1.6, 11.5, 0.95, 1.1)  # tapete da entrada
    for a in (-3.3, 3):
        it.box("gold", a, a + 0.3, 1.6, 11.5, 0.95, 1.12)
    # plataforma de escavacao + T-Rex
    it.box("gold", -19.2, 19.2, 16.8, 33.2, 0.9, 1.3)
    it.box("stone_d", -19, 19, 17, 33, 0.9, 2.0)
    it.box("brick_d", -18.2, 18.2, 17.8, 32.2, 2.0, 2.6)
    for rx, ry, rs in ((-15, 30, 1.0), (13, 20, 0.8), (-9, 19.5, 0.6), (16, 30.5, 0.7)):
        it.box("stone_m", rx - rs, rx + rs, ry - rs, ry + rs, 2.5, 2.6 + rs)
    bm_t, keys_t, _ = museum_trex.build_trex(S, 0, 25, 2.6)
    canvases.append(kit.finalize_bmesh_object(col, "SM_LM_Museum_TRex", bm_t, [mat(k) for k in keys_t], location=origin))
    # cordas de veludo
    for py in (15, 35):
        for px in (-21, -10.5, 0, 10.5, 21):
            stanchion(it, px, py)
    for px in (-21, 21):
        stanchion(it, px, 25)
    for a, b, c, d in ((-21, 21, 14.88, 15.12), (-21, 21, 34.88, 35.12), (-21.12, -20.88, 15, 35), (20.88, 21.12, 15, 35)):
        it.box("velvet", a, b, c, d, 3.0, 3.4)
    # placa informativa do T-Rex
    it.box("iron", -0.25, 0.25, 12.3, 12.7, 0.9, 3.6)
    it.box("gold", -2.2, 2.2, 12.05, 12.9, 3.4, 5.6)
    it.box("slate2", -1.9, 1.9, 11.85, 12.1, 3.7, 5.3)
    for w, zl in ((1.5, 4.8), (0.8, 4.35), (1.2, 3.9)):
        it.box("white", -1.5, w, 11.75, 11.9, zl, zl + 0.2)
    # quadros espalhados pelo museu (telas = objetos separados com UV 0-1 para os prints)
    wb, wf = 50 - T, T
    expo_panel(it, -27.5, -26.5, 17, 33, 13)
    expo_panel(it, 26.5, 27.5, 17, 33, 13)
    for slot, (face, fp, cx, z0, cw, ch, spot) in enumerate((
        ("-y", wb, -24, 6.5, 8.0, 4.5, True),     # fundo, grande a esquerda
        ("-y", wb, -7, 13.0, 5.6, 3.15, False),   # fundo, pequeno alto
        ("-y", wb, 10, 7.5, 7.2, 4.05, True),     # fundo, medio
        ("-y", wb, 23, 17.5, 6.4, 3.6, False),    # fundo, alto entre as janelas
        ("+y", wf, -20, 17.0, 5.6, 3.15, False),  # frente, acima das vitrines
        ("+y", wf, 0, 16.8, 8.0, 4.5, True),      # frente, acima da porta
        ("+y", wf, 20, 18.2, 5.0, 2.8, False),    # frente, pequeno
        ("-x", -27.5, 25, 5.5, 7.2, 4.05, True),  # painel esquerdo
        ("+x", 27.5, 22, 6.5, 6.4, 3.6, True),    # painel direito
    ), start=1):
        canvases.append(gallery_frame(it, col, origin, slot, face, fp, cx, z0, cw, ch, spot=spot))
        if spot:
            lamp = _face_pt(face, fp, cx, 2.1, z0 + ch + 0.6)
            spots.append((slot, lamp, _face_pt(face, fp, cx, 0.6, z0 + ch / 2)))
    for bx0 in (-16, 8):  # bancos virados para a galeria
        it.box("wood_m", bx0, bx0 + 8, 39.5, 41.3, 2.0, 2.6)
        for lx in (bx0 + 0.5, bx0 + 6.9):
            it.box("iron", lx, lx + 0.6, 39.7, 41.1, 0.9, 2.1)
    # plantas em vaso (altas nos cantos, baixas nas laterais e na entrada)
    for px, py in ((-35, 4), (35, 4), (-35, 46), (35, 46)):
        museum_plant(it, px, py, tall=True)
    for px, py in ((-36, 25), (36, 25), (-8, 3.5), (8, 3.5)):
        museum_plant(it, px, py, tall=False)
    # luminarias pendentes
    pendants = ((-28, 4), (28, 4), (-30, 42), (30, 42), (-30, 25), (30, 25))
    for px, py in pendants:
        pendant(it, px, py, 26.0, length=5.0)
    canvases.append(museum_collision(col, origin))
    write_museum_lights(spots, pendants)
    # ---------- fora: estatuas de coroa e cartola, mastros, postes, jardineiras
    for sx, kind in ((-26, 4), (26, 2)):
        pr.box("stone_l", sx - 3, sx + 3, -13, -7, 0, 3)
        pr.box("stone_d", sx - 3.4, sx + 3.4, -13.4, -6.6, 3, 3.6)
        if kind == 4:
            for a, b, c, d in ((-2.6, 2.6, -12.6, -11.8), (-2.6, 2.6, -8.2, -7.4), (-2.6, -1.8, -12.6, -7.4), (1.8, 2.6, -12.6, -7.4)):
                pr.box("gold", sx + a, sx + b, c, d, 3.5, 6.0)
            for dx, dy in ((-2.2, -12.2), (2.2, -12.2), (-2.2, -7.8), (2.2, -7.8), (0, -12.2), (0, -7.8), (-2.2, -10), (2.2, -10)):
                pr.box("gold", sx + dx - 0.4, sx + dx + 0.4, dy - 0.4, dy + 0.4, 5.9, 7.6)
            pr.box("red", sx - 0.6, sx + 0.6, -12.9, -12.5, 4.2, 5.2)
            pr.box("blue", sx - 2.0, sx - 1.2, -12.9, -12.5, 4.4, 5.0)
            pr.box("r_uncommon", sx + 1.2, sx + 2.0, -12.9, -12.5, 4.4, 5.0)
        else:
            pr.box("iron", sx - 3, sx + 3, -13, -7, 3.5, 4.1)
            pr.box("iron", sx - 2, sx + 2, -12, -8, 4.0, 10.0)
            pr.box("r_rare", sx - 2.1, sx + 2.1, -12.1, -7.9, 4.6, 5.6)
    for fx, fk in ((-37, "r_legend"), (37, "r_epic")):
        pr.box("stone_d", fx - 0.8, fx + 0.8, -5.8, -4.2, 0, 0.8)
        pr.box("iron", fx - 0.25, fx + 0.25, -5.25, -4.75, 0.6, 22)
        pr.box("gold", fx - 0.5, fx + 0.5, -5.5, -4.5, 21.8, 22.6)
        sgn = 1 if fx < 0 else -1
        pr.box(fk, min(fx, fx + sgn * 6), max(fx, fx + sgn * 6), -5.15, -4.85, 16.5, 21.0)
    lamp_post(pr, -13, -9)
    lamp_post(pr, 13, -9)
    for x in (-33, -19, 19, 33):
        pr.box("stone_m", x - 2.5, x + 2.5, -3.5, -0.5, 0, 1.6)
        bush(pr, x, -2, r=1.8, z=1.5)
    return [p.finish(col, origin) for p in (sh, rf, tr, it, pr)] + canvases


# ============================================================================= CAFE HANGOUT
def build_cafe(col, origin):
    """Cafe Grao & Brasa (cafe_grao_brasa.py): tijolo aparente, madeira escura, oliva e latao."""
    return cafe_grao_brasa.build(globals(), col, origin)


# ============================================================================= pedestais + montagem
def plinth(col, name, cx, cy, w, d):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    kit._add_box(bm, cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, GROUND_Z - 4.4, GROUND_Z)
    kit._apply_packed_uv_01(bm)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials["M_MtnShowcase_PlinthLight"])
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def r6_ref(col, name, x, y):
    src = bpy.data.objects["SM_Showcase_FountainR6Ref"]
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    ob = bpy.data.objects.new(name, src.data)
    ob.location = (x, y, GROUND_Z)
    col.objects.link(ob)
    return ob


def ensure_col(name, parent):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in parent.children:
        parent.children.link(c)
    return c


# semente por landmark: editar um nao reembaralha os offsets (_uniq) dos outros
SEEDS = {"Library": 11, "Museum": 12, "Cafe": 11}


def build_all(only=None):
    root = ensure_col("COL_Showcase_Landmarks", bpy.context.scene.collection)
    out = {}
    # (nome, builder, centro X do pedestal, largura, deslocamento da origem em X/Y em unidades)
    specs = (
        ("Library", build_library, 2205.0, 170.0, 0.0, -26.0),
        ("Museum", build_museum, 2425.0, 150.0, 6.0, -20.0),
        ("Cafe", build_cafe, 2640.0, 140.0, 0.0, -11.0),
    )
    for nm, fn, cx, pw, ox, oy in specs:
        if only and nm not in only:
            continue
        _PLANES.clear()
        RNG.seed(SEEDS[nm])
        col = ensure_col("COL_Showcase_" + nm, root)
        for o in list(col.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        origin = (cx + ox, ROW_Y + oy, GROUND_Z)
        objs = [o for o in fn(col, origin) if o is not None]
        plinth(col, f"SM_Showcase_{nm}Plinth", cx, ROW_Y, pw, 130.0)
        r6_ref(col, f"SM_Showcase_{nm}R6Ref", cx + ox + 9.0, ROW_Y - 56.0)
        out[nm] = {o.name: len(o.data.polygons) * 2 for o in objs}
    return out


RESULT = build_all()
print(RESULT)
