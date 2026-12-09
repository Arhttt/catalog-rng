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
import museum_trex  # noqa: E402

importlib.reload(kit)
importlib.reload(museum_trex)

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
    "bone": ("E6D8B4", 0.62), "bone_d": ("B39A72", 0.68), "velvet": ("8C1F2E", 0.7),
}
NO_STUDS = {"glass", "gold", "lamp", "iron", "neon_p", "neon_b", "cyan", "r_legend", "bone", "bone_d"}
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
}
BOOK_COLS = ("red", "blue", "leaf_d", "yellow", "purple", "wood_l", "cred", "slate2", "white", "orange")


def mat(key):
    if key not in _MATS:
        hx, rough = PAL[key]
        _MATS[key] = kit.get_or_create_material(
            "M_LM_" + key, hx, roughness=rough, stud_ng=None if key in NO_STUDS else NG
        )
    return _MATS[key]


def _uniq(axis, sign, v):
    """Expande o limite para fora com um offset unico por plano (zero faces coplanares)."""
    used = _PLANES.setdefault((axis, sign), set())
    nv = v
    for _ in range(800):
        nv = v + sign * RNG.uniform(0.006, 0.2)
        b = round(nv / _BUCKET)
        if b not in used and b - 1 not in used and b + 1 not in used:
            used.add(b)
            return nv
    return nv


class Part:
    def __init__(self, name):
        self.name, self.bm, self.keys = name, bmesh.new(), []

    def box(self, key, x0, x1, y0, y1, z0, z1, exact=False):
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
            kit._add_box(self.bm, _uniq(0, -1, x0), _uniq(0, 1, x1), _uniq(1, -1, y0), _uniq(1, 1, y1),
                         _uniq(2, -1, z0), _uniq(2, 1, z1), idx)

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
def shelf_run(sp, bp, side, xw, y0, y1, z0=1.0, z1=11.0, depth=2.0, bay=5.5, levels=4):
    xa, xb = (xw - depth, xw) if side > 0 else (xw, xw + depth)
    sp.box("wood_m", xa, xb, y0, y1, z0, z0 + 0.6)
    sp.box("wood_m", xa - 0.2, xb + 0.2, y0 - 0.2, y1 + 0.2, z1 - 0.6, z1)
    nb = max(1, round((y1 - y0) / bay))
    bw = (y1 - y0) / nb
    for i in range(nb + 1):
        yy = y0 + i * bw
        sp.box("wood", xa, xb, yy - 0.3, yy + 0.3, z0, z1)
    lh = (z1 - z0 - 1.2) / levels
    for lv in range(1, levels):
        z = z0 + 0.6 + lv * lh
        sp.box("wood_m", xa, xb, y0, y1, z - 0.2, z + 0.2)
    bx0, bx1 = (xa + 0.1, xb - 0.4) if side > 0 else (xa + 0.4, xb - 0.1)
    for i in range(nb):
        for lv in range(levels):
            zb = z0 + 0.6 + lv * lh + (0.2 if lv else 0.0)
            y = y0 + i * bw + 0.45
            while y < y0 + (i + 1) * bw - 1.0:
                w = RNG.choice((0.5, 0.6, 0.7, 0.8))
                h = lh * RNG.uniform(0.55, 0.85)
                if RNG.random() < 0.08:  # livro deitado/espaco
                    y += 0.9
                    continue
                bp.box(RNG.choice(BOOK_COLS), bx0, bx1, y, y + w, zb, zb + h)
                y += w + 0.08


def giant_book(p, x0, x1, y0, y1, z, cover):
    p.box(cover, x0, x1, y0, y1, z, z + 0.4)
    p.box(cover, x0, x1, y0, y1, z + 1.6, z + 2.0)
    p.box(cover, x1 - 0.5, x1, y0, y1, z + 0.3, z + 1.7)
    p.box("white", x0 + 0.2, x1 - 0.3, y0 + 0.4, y1 - 0.4, z + 0.3, z + 1.7)
    for yy in (y0 + 2.0, y1 - 2.5):
        p.box("gold", x1 - 0.1, x1 + 0.15, yy, yy + 0.5, z + 0.3, z + 1.7)


def build_library(col, origin):
    sh, rf, tr = Part("SM_LM_Library_Shell"), Part("SM_LM_Library_Roof"), Part("SM_LM_Library_Trim")
    it, bk, pr = Part("SM_LM_Library_Interior"), Part("SM_LM_Library_Books"), Part("SM_LM_Library_Props")
    # pisos (salao + ala de leitura infantil)
    sh.box("stone_m", -26, 26, 0, 60, 0, 1, exact=True)
    sh.box("stone_m", -46, -26, 10, 44, 0, 1, exact=True)
    band(tr, "stone_d", -26, 26, 0, 60, 0, 1.2, out=0.35)
    # paredes ocas com aberturas
    door = [(-5, 5, 1, 12), (-3.5, 3.5, 12, 13.5), (-2, 2, 13.5, 14.5)]
    fwin = [(-21, -13, 4, 12), (13, 21, 4, 12)]
    wall(sh, "wood", 0, -26, 26, 0, T, 1, 20, door + fwin)
    bwin = [(-20, -14, 13, 18), (14, 20, 13, 18)]
    wall(sh, "wood", 0, -26, 26, 60 - T, 60, 1, 20, bwin)
    lwin = [(4, 9, 13, 18), (48, 53, 13, 18)]
    wall(sh, "wood", 1, T, 60 - T, -26, -26 + T, 1, 20, lwin + [(14, 40, 1, 11), (16, 38, 11, 12)])
    rys = (4, 14, 24, 34, 44, 52)
    wall(sh, "wood", 1, T, 60 - T, 26 - T, 26, 1, 20, [(y, y + 4, 13, 18) for y in rys])
    # ala
    wall(sh, "wood", 0, -46, -26, 10, 10 + T, 1, 14, [(-41, -31, 4, 10)])
    wall(sh, "wood", 0, -46, -26, 44 - T, 44, 1, 14, [(-40, -32, 4, 10)])
    wall(sh, "wood", 1, 10 + T, 44 - T, -46, -46 + T, 1, 14, [(14, 20, 4, 10), (34, 40, 4, 10)])
    # molduras / vidros
    for a, b in ((-21, -13), (13, 21)):
        opening(tr, "-y", 0, a, b, 4, 12, frame="white", mull=True)
        flowerbox(tr, "-y", 0, a - 0.5, b + 0.5, 3.2)
    for a, b in ((-20, -14), (14, 20)):
        opening(tr, "+y", 60, a, b, 13, 18, frame="white", mull=True)
    for a, b in ((4, 9), (48, 53)):
        opening(tr, "-x", -26, a, b, 13, 18, frame="white", mull=True)
    for y in rys:
        opening(tr, "+x", 26, y, y + 4, 13, 18, frame="white", mull=True)
    opening(tr, "-y", 10, -41, -31, 4, 10, frame="white", mull=True)
    flowerbox(tr, "-y", 10, -41.5, -30.5, 3.2)
    opening(tr, "+y", 44, -40, -32, 4, 10, frame="white", mull=True)
    for a, b in ((14, 20), (34, 40)):
        opening(tr, "-x", -46, a, b, 4, 10, frame="white", mull=True)
    # porta em arco (aberta) + batente
    tr.fbox("timber", "-y", 0, -5.8, -4.95, -0.3, 0.5, 1, 12.1)
    tr.fbox("timber", "-y", 0, 4.95, 5.8, -0.3, 0.5, 1, 12.1)
    tr.fbox("timber", "-y", 0, -5.8, -3.45, -0.3, 0.5, 11.95, 13.6)
    tr.fbox("timber", "-y", 0, 3.45, 5.8, -0.3, 0.5, 11.95, 13.6)
    tr.fbox("timber", "-y", 0, -3.6, -1.95, -0.3, 0.5, 13.45, 14.6)
    tr.fbox("timber", "-y", 0, 1.95, 3.6, -0.3, 0.5, 13.45, 14.6)
    tr.fbox("timber", "-y", 0, -2.1, 2.1, -0.3, 0.5, 14.45, 15.3)
    # letreiro BIBLIOTECA
    tr.fbox("timber", "-y", 0, -17, 17, -0.2, 0.6, 15.5, 20.2)
    text(tr, "gold", "-y", 0, 0, 15.9, "BIBLIOTECA", px=0.8, n0=0.5, n1=0.85)
    # enxaimel
    posts(tr, "timber", "-y", 0, [-26, -10, 10, 26], 1.0, 20.3)
    posts(tr, "timber", "+y", 60, [-26, -10, 10, 26], 1.0, 20.3)
    posts(tr, "timber", "+x", 26, [0, 11, 21, 31, 41, 50, 60], 1.0, 20.3)
    posts(tr, "timber", "-x", -26, [0, 47, 60], 1.0, 20.3)
    posts(tr, "timber", "-y", 10, [-46, -28.5], 1.0, 14.3)
    posts(tr, "timber", "+y", 44, [-46, -28.5], 1.0, 14.3)
    band(tr, "timber", -26, 26, 0, 60, 19, 20.4, out=0.45)
    band(tr, "timber", -46, -26, 10, 44, 13, 14.4, out=0.45)
    # telhados A (malva) com empenas: rosacea na frente, oculo atras
    rose = [(-7, 7, 29, 37), (-5, 5, 27, 39), (-3, 3, 26, 40)]
    brose = [(-4, 4, 30, 36), (-2.5, 2.5, 29, 37)]
    top = gable_roof(rf, 0, 29, 20, 54, -3, 63, infill=(sh, "wood", [(0, T, rose), (60 - T, 60, brose)]))
    for face, fp, holes in (("-y", 0, rose), ("+y", 60, brose)):
        for a, b, c, d in holes:
            tr.fbox("glass", face, fp, a, b, -0.9, -0.6, c, d)
            tr.fbox("timber", face, fp, a - 0.6, a + 0.05, -0.3, 0.4, c, d)
            tr.fbox("timber", face, fp, b - 0.05, b + 0.6, -0.3, 0.4, c, d)
            tr.fbox("timber", face, fp, a - 0.6, b + 0.6, -0.3, 0.4, d - 0.05, d + 0.6)
            tr.fbox("timber", face, fp, a - 0.6, b + 0.6, -0.3, 0.4, c - 0.6, c + 0.05)
        zc = (holes[0][2] + holes[0][3]) / 2
        hw = holes[0][1]
        tr.fbox("timber", face, fp, -0.25, 0.25, -1.0, -0.45, holes[-1][2], holes[-1][3])
        tr.fbox("timber", face, fp, -hw, hw, -1.0, -0.45, zc - 0.25, zc + 0.25)
        tr.fbox("gold", face, fp, -1.0, 1.0, -1.1, -0.3, zc - 1.0, zc + 1.0)
    rf.box("gold", -0.6, 0.6, -3.8, -2.4, top, top + 3)
    rf.box("gold", -1.1, 1.1, -4.2, -2.0, top + 2.6, top + 4.3)
    gable_roof(rf, -36, 11.5, 14, 26, 8, 46, step=2.0, thick=3.6,
               infill=(sh, "wood", [(10, 10 + T, [(-38, -34, 16.5, 20.5)]), (44 - T, 44, [])]))
    opening(tr, "-y", 10, -38, -34, 16.5, 20.5, frame="timber", sill=None)
    # chamine + lareira da ala
    sh.box("stone_m", -49.5, -45.6, 24, 30, 0, 34)
    for zb in (14, 24):
        tr.box("stone_d", -49.9, -45.4, 23.6, 30.4, zb, zb + 1)
    tr.box("stone_d", -50.1, -45.3, 23.4, 30.6, 34, 35.4)
    tr.box("iron", -48.8, -46.3, 24.8, 29.2, 35.0, 35.8)
    it.box("stone_m", -44.6, -42, 23, 31, 0.9, 7)
    it.fbox("iron", "+x", -42, 25, 29, -1.2, 0.05, 0.9, 4.5)
    it.fbox("orange", "+x", -42, 25.6, 28.4, -1.0, -0.3, 0.9, 2.6)
    it.fbox("lamp", "+x", -42, 26.4, 27.6, -0.9, -0.4, 0.9, 1.8)
    it.box("wood_l", -44.6, -41.4, 22.5, 31.5, 7, 7.7)
    # ---------- interior do salao
    it.box("red", -9, 9, 5, 36, 0.9, 1.15)
    for a, b, c, d in ((-9, 9, 5, 5.6), (-9, 9, 35.4, 36), (-9, -8.4, 5, 36), (8.4, 9, 5, 36)):
        it.box("gold", a, b, c, d, 0.95, 1.2)
    for tx in (-12.0, 6.0):
        it.box("wood_l", tx - 3, tx + 3, 9, 29, 4.2, 4.8)
        for lx, ly in ((tx - 2.6, 9.4), (tx + 2.6, 9.4), (tx - 2.6, 28.6), (tx + 2.6, 28.6)):
            it.box("wood_m", lx - 0.4, lx + 0.4, ly - 0.4, ly + 0.4, 0.9, 4.3)
        for cy in (11, 15, 19, 23, 27):
            chair(it, tx - 4.0, cy, 1.0, "-x")
            chair(it, tx + 4.0, cy, 1.0, "+x")
        for ly in (13, 19, 25):
            it.box("gold", tx - 0.4, tx + 0.4, ly - 0.4, ly + 0.4, 4.7, 5.0)
            it.box("gold", tx - 0.12, tx + 0.12, ly - 0.12, ly + 0.12, 4.9, 6.4)
            it.box("leaf_d", tx - 0.9, tx + 0.9, ly - 0.45, ly + 0.45, 6.2, 6.9)
            it.box("lamp", tx - 0.6, tx + 0.6, ly - 0.3, ly + 0.3, 6.0, 6.3)
    # estantes
    shelf_run(it, bk, +1, 26 - T, 2, 57)
    shelf_run(it, bk, -1, -26 + T, 2, 13)
    shelf_run(it, bk, -1, -26 + T, 41, 57)
    for ly in (29.0, 31.4):  # escada de estante
        it.box("wood_l", 21.3, 21.8, ly, ly + 0.3, 0.9, 11.4)
    for z in (2.5, 4.0, 5.5, 7.0, 8.5, 10.0):
        it.box("wood_l", 21.3, 21.8, 29.0, 31.7, z, z + 0.25)
    # mezanino + escada
    it.box("wood_m", -24.5, 24.5, 40, 58.5, 10, 11)
    it.box("wood", -24.5, 24.5, 39.7, 40.3, 9.6, 10.8)
    for x in [x * 3.0 - 24.0 for x in range(13)] + [21.0, 24.0]:
        if 12.5 < x < 20.5:
            continue
        it.box("wood_l", x - 0.25, x + 0.25, 40.0, 40.5, 10.8, 14.2)
    it.box("wood_l", -24.5, 13.2, 39.9, 40.6, 13.8, 14.3)
    it.box("wood_l", 20.8, 24.5, 39.9, 40.6, 13.8, 14.3)
    for i in range(10):
        it.box("wood_m", 14, 20, 38 - 2 * i, 40 - 2 * i, 0.9, 11 - i)
        it.box("wood_l", 14.2, 19.8, 38 - 2 * i, 38.6 - 2 * i, 10.8 - i, 11.1 - i)
    # lareira principal sob o mezanino
    it.box("stone_m", -6, 6, 55.5, 58.6, 0.9, 9.5)
    it.fbox("iron", "-y", 55.5, -3.5, 3.5, -1.5, 0.05, 0.9, 5)
    it.fbox("orange", "-y", 55.5, -2.4, 2.4, -1.3, -0.4, 0.9, 3.0)
    it.fbox("lamp", "-y", 55.5, -1.2, 1.2, -1.2, -0.5, 0.9, 2.0)
    it.box("wood_l", -7, 7, 55, 58.6, 9.2, 9.9)
    for x in (-5, 5):
        it.box("lamp", x - 0.3, x + 0.3, 56.5, 57.1, 9.8, 10.05)
    for ax, face in ((-11, "+y"), (11, "+y")):
        it.box("cred", ax - 2.2, ax + 2.2, 47, 51, 0.9, 3.2)
        it.box("cred", ax - 2.2, ax + 2.2, 50.2, 51.2, 3.0, 7.0)
        it.box("wood", ax - 2.6, ax - 2.0, 47, 51.2, 0.9, 4.6)
        it.box("wood", ax + 2.0, ax + 2.6, 47, 51.2, 0.9, 4.6)
    # lustres
    for cy in (12.0, 28.0):
        it.box("iron", -0.15, 0.15, cy - 0.15, cy + 0.15, 26.3, 49.6)
        it.box("gold", -3, 3, cy - 3, cy - 2.6, 26, 26.6)
        it.box("gold", -3, 3, cy + 2.6, cy + 3, 26, 26.6)
        it.box("gold", -3, -2.6, cy - 3, cy + 3, 26, 26.6)
        it.box("gold", 2.6, 3, cy - 3, cy + 3, 26, 26.6)
        it.box("gold", -3, 3, cy - 0.15, cy + 0.15, 26.2, 26.5)
        it.box("gold", -0.15, 0.15, cy - 3, cy + 3, 26.2, 26.5)
        for dx, dy in ((-2.8, -2.8), (2.8, -2.8), (-2.8, 2.8), (2.8, 2.8)):
            it.box("lamp", dx - 0.3, dx + 0.3, cy + dy - 0.3, cy + dy + 0.3, 26.5, 27.6)
    # globo
    it.box("wood_m", -20.3, -19.7, 33.7, 34.3, 0.9, 4.6)
    it.box("wood_m", -21, -19, 33, 35, 0.9, 1.4)
    it.box("blue", -21.5, -18.5, 32.5, 35.5, 4.5, 7.5)
    it.box("blue", -21.0, -19.0, 32.0, 36.0, 5.0, 7.0)
    it.box("leaf", -21.7, -20.2, 33.3, 34.6, 5.4, 6.9)
    it.box("leaf", -19.4, -18.3, 32.8, 34.0, 5.8, 6.6)
    it.box("gold", -21.7, -18.3, 33.85, 34.15, 4.2, 7.9)
    # mezanino: puffs, sofa, mesinha, telescopio
    for bx_, by_, k in ((-16, 48, "cpink"), (-8, 52, "purple"), (-19, 54, "blue")):
        beanbag(it, bx_, by_, 11, k)
    it.box("wood_m", 2, 12, 54, 57.5, 11, 13)
    it.box("cred", 2.3, 11.7, 54.2, 56.6, 12.8, 13.6)
    it.box("cred", 2, 12, 56.5, 57.5, 13, 15.5)
    it.box("wood_l", 4, 10, 49, 52, 11, 12.6)
    it.box("iron", -4.5, -4.0, 54.5, 55.0, 11, 14)
    it.box("iron", -2.5, -2.0, 54.5, 55.0, 11, 14)
    it.box("iron", -3.5, -3.0, 56.0, 56.5, 11, 14)
    it.box("gold", -4.0, -2.5, 54.9, 56.1, 13.8, 15.2)
    it.box("gold", -3.7, -2.8, 55.6, 57.8, 14.8, 16.0)
    it.box("gold", -3.6, -2.9, 57.5, 58.4, 15.8, 16.8)
    lamp_post(it, 15, 56, h=4.0, z=11)
    potted_plant(it, -22, 43, z=11)
    potted_plant(it, 22, 43, z=11)
    # ala infantil
    it.box("yellow", -43, -29, 14, 40, 0.9, 1.15)
    for bx_, by_, k in ((-38, 18, "r_rare"), (-33, 22, "neon_p"), (-38, 36, "r_uncommon")):
        beanbag(it, bx_, by_, 1.0, k)
    for k, (cx_, cy_) in enumerate(((-34, 32), (-30, 35))):
        for j in range(4):
            it.box(BOOK_COLS[(j + k) % 10], cx_ - 1.5 + 0.2 * j, cx_ + 1.5 - 0.1 * j, cy_ - 1, cy_ + 1, 0.9 + 0.5 * j, 1.45 + 0.5 * j)
    # ---------- fora: escada de livros gigantes (sobe e senta no topo)
    covers = ("red", "blue", "leaf_d", "purple", "yellow", "orange")
    for k in range(6):
        giant_book(pr, 28 + 2.6 * k, 46, -16 + 0.5 * (k % 2), -2 - 0.5 * (k % 2), 2.0 * k, covers[k])
    beanbag(pr, 43.5, -9, 12.0, "cpink")
    pr.box("gold", 44.0, 44.6, -14.3, -13.7, 11.8, 15.2)
    pr.box("leaf_d", 43.3, 45.3, -15.0, -13.0, 15.0, 16.2)
    pr.box("lamp", 43.7, 44.9, -14.4, -13.6, 14.6, 15.1)
    # degraus, postes, banco, caixa de devolucao, arbustos
    pr.box("stone_m", -7, 7, -3, 0.4, 0, 1.0)
    pr.box("stone_l", -8, 8, -5, -2.8, 0, 0.5)
    lamp_post(pr, -11, -7)
    lamp_post(pr, 11, -7)
    pr.box("wood_l", -22, -16, -8.0, -6.4, 1.8, 2.3)
    pr.box("wood_l", -22, -16, -6.6, -6.0, 2.2, 4.4)
    for x in (-21.6, -17.0):
        pr.box("iron", x, x + 0.6, -7.9, -6.1, 0, 1.9)
    pr.box("blue", -26, -23.5, -6, -4, 0, 4.2)
    pr.box("blue", -26.2, -23.3, -6.2, -3.8, 4.0, 4.8)
    pr.box("white", -25.4, -24.1, -6.3, -6.0, 3.0, 3.3)
    for x, y in ((-30, -3), (-48, 6), (-48, 46), (30, 2), (28, 62)):
        bush(pr, x, y, r=2.2)
    return [p.finish(col, origin) for p in (sh, rf, tr, it, bk, pr)]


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
    sh, rf, tr = Part("SM_LM_Cafe_Shell"), Part("SM_LM_Cafe_Roof"), Part("SM_LM_Cafe_Trim")
    it, up, pr = Part("SM_LM_Cafe_Interior"), Part("SM_LM_Cafe_Upstairs"), Part("SM_LM_Cafe_Terrace")
    X0, X1, Y1 = -40, 40, 44
    sh.box("stone_d", X0, X1, 0, Y1, 0, 1, exact=True)
    # piso xadrez rosa/branco (terreo)
    for i, x in enumerate(range(-38, 38, 4)):
        for j, y in enumerate(range(2, 42, 4)):
            xa, xb = max(x, X0 + T), min(x + 4, X1 - T)
            ya, yb = max(y, T), min(y + 4, Y1 - T)
            sh.box("cpink" if (i + j) % 2 else "white", xa, xb, ya, yb, 1, 1.15, exact=True)
    for xa, xb in ((X0 + T, -38), (38, X1 - T)):
        sh.box("white", xa, xb, T, Y1 - T, 1, 1.15, exact=True)
    sh.box("white", -38, 38, T, 2, 1, 1.15, exact=True)
    sh.box("white", -38, 38, 42, Y1 - T, 1, 1.15, exact=True)
    # paredes de 2 andares (z 1..28)
    front = [(-37, -24, 3, 12), (-21, -8, 3, 12), (-5, 5, 1, 11), (8, 21, 3, 12), (24, 37, 3, 12),
             (-36, -24, 18, 25), (-18, -6, 18, 25), (-4, 4, 16, 24), (6, 18, 18, 25), (24, 36, 18, 25)]
    wall(sh, "cwall", 0, X0, X1, 0, T, 1, 28, front)
    back = [(33, 37, 1, 10), (-30, -20, 18, 25), (-12, -6, 18, 25)]
    wall(sh, "cwall", 0, X0, X1, Y1 - T, Y1, 1, 28, back)
    left = [(6, 16, 3, 12), (20, 30, 3, 12), (6, 16, 18, 25)]
    wall(sh, "cwall", 1, T, Y1 - T, X0, X0 + T, 1, 28, left)
    right = [(6, 16, 3, 12), (18, 24, 3, 12), (6, 16, 18, 25)]
    wall(sh, "cwall", 1, T, Y1 - T, X1 - T, X1, 1, 28, right)
    for a, b, c, d in front:
        if (a, b) == (-5, 5) or (a, b) == (-4, 4):
            continue
        opening(tr, "-y", 0, a, b, c, d, frame="frame" if c < 15 else "white", mull=True,
                sill="wood_m" if c < 15 else "white")
        if c > 15:
            flowerbox(tr, "-y", 0, a + 0.5, b - 0.5, c - 1.0)
    for a, b, c, d in back:
        if c > 1:
            opening(tr, "+y", Y1, a, b, c, d, frame="white", mull=True, sill="white")
    for a, b, c, d in left:
        opening(tr, "-x", X0, a, b, c, d, frame="frame" if c < 15 else "white", mull=True, sill="white")
    for a, b, c, d in right:
        opening(tr, "+x", X1, a, b, c, d, frame="frame" if c < 15 else "white", mull=True, sill="white")
    # batentes rosa das portas
    for a, b, d in ((-5, 5, 11), (-4, 4, 24)):
        zb = 1 if d == 11 else 16
        tr.fbox("cred", "-y", 0, a - 1.0, a + 0.05, -0.3, 0.5, zb, d + 0.05)
        tr.fbox("cred", "-y", 0, b - 0.05, b + 1.0, -0.3, 0.5, zb, d + 0.05)
        tr.fbox("cred", "-y", 0, a - 1.0, b + 1.0, -0.3, 0.55, d - 0.05, d + 1.0)
    tr.fbox("cred", "+y", Y1, 32.0, 33.05, -0.3, 0.5, 1, 10.05)
    tr.fbox("cred", "+y", Y1, 36.95, 38.0, -0.3, 0.5, 1, 10.05)
    tr.fbox("cred", "+y", Y1, 32.0, 38.0, -0.3, 0.55, 9.95, 11.0)
    # pilastras, frisos listrados rosa/vermelho
    for x, y in ((X0, 0), (X1, 0), (X0, Y1), (X1, Y1)):
        tr.box("cwall_d", x - 0.9, x + 0.9, y - 0.9, y + 0.9, 0.9, 28.4)
    stripe_ring(tr, ("cred", "cpink"), X0, X1, 0, Y1, 14.2, 15.9)
    stripe_ring(tr, ("cpink", "cred"), X0, X1, 0, Y1, 26.0, 28.0)
    # toldo listrado branco/rosa
    for i, x in enumerate(range(-38, 38, 2)):
        k = "awn_w" if i % 2 == 0 else "cpink"
        tr.box(k, x, x + 2, -2.4, 0.4, 13.2, 14.0)
        tr.box(k, x, x + 2, -4.6, -2.2, 12.5, 13.3)
        tr.box(k, x, x + 2, -6.6, -4.4, 11.8, 12.6)
        tr.box("cred" if i % 2 == 0 else "awn_w", x, x + 2, -6.9, -6.3, 10.8, 12.0)
    # varanda do 2o andar
    up.box("stone_l", -9, 9, -5, 0.4, 15, 16)
    for x in range(-9, 10, 2):
        up.box("awn_w", x - 0.25, x + 0.25, -5.0, -4.5, 15.8, 19.2)
    for y in (-3.0, -1.0):
        up.box("awn_w", -9.25, -8.75, y - 0.25, y + 0.25, 15.8, 19.2)
        up.box("awn_w", 8.75, 9.25, y - 0.25, y + 0.25, 15.8, 19.2)
    up.box("awn_w", -9.3, 9.3, -5.1, -4.4, 18.8, 19.4)
    up.box("awn_w", -9.3, -8.7, -5.1, 0.2, 18.8, 19.4)
    up.box("awn_w", 8.7, 9.3, -5.1, 0.2, 18.8, 19.4)
    table(up, -5.5, -2.5, 16, hw=1.2, hd=1.2)
    table(up, 5.5, -2.5, 16, hw=1.2, hd=1.2)
    # laje do 2o andar (buraco da escada) e laje do telhado (buraco da escada)
    sh.box("wood_m", X0 + T, X1 - T, T, 37, 15, 16, exact=True)
    sh.box("wood_m", X0 + T, -37, 37, Y1 - T, 15, 16, exact=True)
    sh.box("wood_m", -4, X1 - T, 37, Y1 - T, 15, 16, exact=True)
    sh.box("wood_l", X0 + T, X1 - T, T, 37, 16, 16.15, exact=True)
    sh.box("roof_t", X0, X1, 0, 37, 28, 29, exact=True)
    sh.box("roof_t", X0, 4, 37, Y1, 28, 29, exact=True)
    sh.box("roof_t", 33, X1, 37, Y1, 28, 29, exact=True)
    sh.box("roof_t", 4, 33, Y1 - T, Y1, 28, 29, exact=True)
    band(rf, "roof_e", X0, X1, 0, Y1, 28.6, 30.8, out=0.5)
    # escadas (degrau 1 stud) terreo->2o e 2o->terraco
    for i in range(15):
        xb = -2.0 - 2.2 * i
        it.box("wood_m", xb - 2.2, xb, 37.5, 42.5, 1.0, 2.0 + i)
        it.box("cpink", xb - 2.2, xb, 37.3, 37.6, 1.0 + i, 2.0 + i)
    for i in range(13):
        xa = 4.0 + 2.2 * i
        up.box("wood_m", xa, xa + 2.2, 37.5, 42.5, 16.0, 17.0 + i)
        up.box("cpink", xa, xa + 2.2, 37.3, 37.6, 16.0 + i, 17.0 + i)
    for x in range(-31, -3, 3):
        up.box("awn_w", x - 0.25, x + 0.25, 36.5, 37.0, 16.0, 19.2)
    up.box("awn_w", -31.3, -3.6, 36.4, 37.1, 18.8, 19.4)
    up.box("awn_w", -4.1, -3.5, 37.0, 42.5, 18.8, 19.4)
    for y in (38.5, 41.0):
        up.box("awn_w", -4.05, -3.55, y - 0.25, y + 0.25, 16.0, 19.2)
    for x in range(4, 34, 3):
        rf.box("awn_w", x - 0.25, x + 0.25, 36.5, 37.0, 29.0, 32.2)
    rf.box("awn_w", 3.6, 33.4, 36.4, 37.1, 31.8, 32.4)
    rf.box("awn_w", 3.5, 4.1, 37.0, 43.0, 31.8, 32.4)
    for y in (39.0, 42.0):
        rf.box("awn_w", 3.55, 4.05, y - 0.25, y + 0.25, 29.0, 32.2)
    # ---------- TERREO: balcao, cafeteira, bolos, banquetas, cabines, mesas
    it.box("wood_m", 6, 34, 27, 30, 1.0, 5.0)
    for k, x in enumerate(range(6, 34, 2)):
        it.fbox("cpink" if k % 2 else "cred", "-y", 27, x, x + 2, -0.2, 0.3, 1.4, 4.6)
    it.box("roof_t", 5.6, 34.4, 26.4, 30.4, 4.9, 5.5)
    it.box("wood_m", 32, 34, 30, 36, 1.0, 5.0)
    it.box("roof_t", 31.6, 34.4, 30, 36.4, 4.9, 5.5)
    it.box("iron", 25, 30, 28.2, 30.2, 5.4, 9.0)
    it.box("white2", 25.3, 29.7, 27.9, 28.4, 6.0, 8.6)
    for gx in (26.2, 28.8):
        it.box("gold", gx - 0.4, gx + 0.4, 27.4, 28.1, 6.6, 7.2)
        it.box("white", gx - 0.4, gx + 0.4, 27.2, 28.0, 5.4, 6.0)
    for cx in (10, 13.5):
        it.box("white", cx - 1.4, cx + 1.4, 27.2, 29.6, 5.4, 5.7)
        it.box("cpink", cx - 1.0, cx + 1.0, 27.6, 29.2, 5.6, 6.8)
        it.box("white", cx - 0.7, cx + 0.7, 27.9, 28.9, 6.7, 7.5)
        it.box("red", cx - 0.25, cx + 0.25, 28.15, 28.65, 7.4, 7.9)
    it.box("iron", 17, 19.5, 27.6, 29.6, 5.4, 7.0)
    it.box("neon_b", 17.2, 19.3, 27.4, 27.7, 6.1, 6.8)
    for x in range(8, 34, 4):
        stool(it, x, 24.5, 1.0, seat="tred", h=3.0)
    it.box("wood_m", 6, 32, 41, Y1 - T, 1.0, 12.0)
    for z in (4.5, 8.0, 11.4):
        it.box("wood_l", 6, 32, 40.4, Y1 - T, z - 0.3, z + 0.3)
    for k, x in enumerate(range(7, 31, 2)):
        for z in (4.8, 8.3):
            it.box(("white", "cpink", "coffee", "leaf")[(k + int(z)) % 4], x, x + 1.0, 40.8, 41.8, z, z + 1.4)
    it.fbox("roof_e", "-y", Y1 - T, 9, 29, -0.2, 0.4, 12.3, 14.8)
    text(it, "neon_p", "-y", Y1 - T, 13.5, 12.8, "CAFE", px=0.4, n0=0.3, n1=0.55)
    for k, z in enumerate((13.2, 13.8, 14.4)):
        it.fbox("roof_t", "-y", Y1 - T, 18.5, 27.5 - 2 * k, 0.3, 0.5, z - 0.12, z + 0.12)
    # cabines (booths) na parede esquerda
    for by in (3.5, 13.5, 23.5):
        for y0, yb0 in ((by, by), (by + 5.8, by + 7.4)):
            it.box("cpink", -38.5, -29.5, y0, y0 + 2.4, 1.0, 3.2)
            it.box("cred", -38.5, -29.5, yb0, yb0 + 0.8, 3.0, 7.0)
        it.box("iron", -34.6, -34.0, by + 3.9, by + 4.5, 1.0, 4.0)
        it.box("roof_t", -38.0, -30.5, by + 3.0, by + 5.4, 3.8, 4.4)
        pendant(it, -34.3, by + 4.2, 15.0, length=4.5, shade="cred")
    it.fbox("neon_p", "+x", X0 + T, 17.0, 18.0, -0.1, 0.3, 11.0, 13.5)
    it.fbox("neon_p", "+x", X0 + T, 16.5, 18.5, -0.1, 0.3, 12.0, 13.0)
    # mesas do salao
    for tx, ty in ((-20, 8), (-20, 20), (-8, 8), (-8, 20)):
        table(it, tx, ty, 1.0, top="tred")
        chair(it, tx - 3.0, ty, 1.0, "-x", seat="awn_w", cushion="cpink")
        chair(it, tx + 3.0, ty, 1.0, "+x", seat="awn_w", cushion="cpink")
        chair(it, tx, ty - 3.0, 1.0, "-y", seat="awn_w", cushion="cpink")
        chair(it, tx, ty + 3.0, 1.0, "+y", seat="awn_w", cushion="cpink")
        pendant(it, tx, ty, 15.0, length=4.0, shade="cred")
    for tx, ty in ((14, 12), (28, 12)):
        table(it, tx, ty, 1.0, hw=2.2, hd=2.2, top="roof_t", rim="coffee")
        for dx, dy in ((-3.6, 0), (3.6, 0), (0, -3.6), (0, 3.6)):
            stool(it, tx + dx, ty + dy, 1.0, seat="neon_p" if dx else "tred")
        pendant(it, tx, ty, 15.0, length=4.0, shade="gold")
    for px, py in ((37, 3.5), (37, 23.0), (-37, 35)):
        potted_plant(it, px, py, z=1.0)
    # ---------- 2o ANDAR: lounge, palco, fliperamas
    up.box("cpink", -37, -17, 3, 20, 16.0, 16.35)
    up.box("cred", -37, -21, 3, 6.5, 16.1, 18.2)
    up.box("cred", -37, -21, 3, 4.2, 18.0, 21.0)
    up.box("cred", -38.5, -35, 3, 18, 16.1, 18.2)
    up.box("cred", -38.5, -37.3, 3, 18, 18.0, 21.0)
    for cx_, cy_ in ((-31, 4.8), (-26, 4.8), (-36.6, 10), (-36.6, 15)):
        up.box("cpink", cx_ - 1.8, cx_ + 1.8, cy_ - 1.4, cy_ + 1.4, 18.0, 18.6)
    up.box("wood_l", -30, -24, 10, 15, 16.0, 17.8)
    up.box("coffee", -29.5, -24.5, 10.5, 14.5, 17.7, 18.0)
    beanbag(up, -18, 9, 16.1, "purple")
    beanbag(up, -14, 15, 16.1, "r_rare")
    beanbag(up, -20, 16, 16.1, "neon_p")
    for k, ay in enumerate((22.5, 27.0, 31.5)):
        ak = ("purple", "r_rare", "r_mythic")[k]
        up.box(ak, -38.5, -35.4, ay - 1.6, ay + 1.6, 16.0, 22.4)
        up.box(ak, -38.5, -34.6, ay - 1.6, ay + 1.6, 22.2, 23.6)
        up.fbox("neon_b", "+x", -35.4, ay - 1.1, ay + 1.1, -0.1, 0.2, 19.2, 21.4)
        up.box("iron", -35.4, -33.8, ay - 1.5, ay + 1.5, 18.0, 18.8)
        up.box("red", -34.6, -34.1, ay - 0.9, ay - 0.4, 18.7, 19.1)
        up.box("yellow", -34.6, -34.1, ay + 0.4, ay + 0.9, 18.7, 19.1)
    up.box("wood_l", 20, X1 - T, 22, 35.5, 16.0, 17.2)
    up.box("cred", 19.6, X1 - T, 21.6, 22.2, 16.0, 17.3)
    up.box("cred", 19.6, 20.2, 21.6, 35.5, 16.0, 17.3)
    up.box("iron", 28.8, 29.2, 28.3, 28.7, 17.0, 21.5)
    up.box("iron", 28.3, 29.7, 27.8, 29.2, 17.0, 17.4)
    up.box("iron", 28.6, 29.4, 28.1, 28.9, 21.3, 22.2)
    for sy in (23.5, 34.0):
        up.box("iron", 35.5, 38.5, sy - 1.4, sy + 1.4, 17.0, 22.0)
        up.box("stone_d", 35.4, 35.6, sy - 0.8, sy + 0.8, 19.8, 21.4)
        up.box("stone_d", 35.4, 35.6, sy - 0.5, sy + 0.5, 17.8, 18.8)
    for dy, dz in ((0, 0), (-1.2, 1.2), (1.2, 1.2), (-2.4, 2.4), (2.4, 2.4), (0, 2.4), (-1.2, 3.6), (1.2, 3.6), (0, 4.8)):
        up.fbox("neon_p", "-x", X1 - T, 28.4 + dy, 29.6 + dy, -0.1, 0.3, 19.0 + dz, 20.2 + dz)
    for tx, ty in ((-12, 7), (12, 7), (2, 25)):
        table(up, tx, ty, 16.0, hw=1.8, hd=1.8, top="roof_t", rim="coffee")
        for dx in (-3.0, 3.0):
            chair(up, tx + dx, ty, 16.0, "-x" if dx < 0 else "+x", seat="wood_m", cushion="cpink")
    for px, py in ((-12, 9), (30, 9), (14, 30)):
        pendant(up, px, py, 28.0, length=4.5, shade="cpink")
    potted_plant(up, 37, 18, z=16.0)
    potted_plant(up, -14, 33, z=16.0)
    # ---------- TERRACO NO TELHADO: pergolado inclinado (essencia), xicara gigante, letreiro
    RZ = 29.0
    for i, x in enumerate(range(-38, 38, 4)):
        rf.box("wood_l" if i % 2 else "wood_m", x, x + 4, 2, 36, RZ, RZ + 0.15)
    for px, py in ((-38, 24), (38, 24), (-38, 42), (38, 42), (-12, 42), (12, 42)):
        rf.box("roof_e", px - 0.5, px + 0.5, py - 0.5, py + 0.5, RZ, 36.4)
    rf.box("roof_t", -39.5, 39.5, 22.5, 44.5, 36.0, 36.8)
    rf.box("roof_t", -39.5, 39.5, 28.0, 44.5, 36.7, 37.6)
    rf.box("roof_t", -39.5, 39.5, 35.0, 44.5, 37.5, 38.4)
    rf.box("roof_e", -40, 40, 22.0, 23.0, 35.6, 37.0)
    rf.box("roof_e", -40, 40, 27.6, 28.4, 36.6, 37.8)
    rf.box("roof_e", -40, 40, 34.6, 35.4, 37.4, 38.6)
    rf.box("roof_e", -40, -39.2, 22.0, 45, 35.6, 38.6)
    rf.box("roof_e", 39.2, 40, 22.0, 45, 35.6, 38.6)
    rf.box("cred", -30, -6, 40.5, 43.5, RZ, 31.0)
    rf.box("cred", -30, -6, 42.5, 43.8, 30.8, 33.8)
    for cx_ in (-27, -21, -15, -9):
        rf.box("cpink", cx_ - 2.6, cx_ + 2.6, 40.7, 42.6, 30.8, 31.4)
    beanbag(rf, -28, 33, RZ, "r_epic")
    beanbag(rf, -16, 32, RZ, "cyan")
    rf.box("wood_l", -24, -18, 35, 38.5, RZ, 30.6)
    for tx, ty in ((-8, 10), (8, 12), (24, 14)):
        table(rf, tx, ty, RZ, hw=1.8, hd=1.8)
        for dx in (-3.4, 3.4):
            stool(rf, tx + dx, ty, RZ, seat="awn_w")
        umbrella(rf, tx, ty, RZ + 4.2, a="cred" if tx != 8 else "neon_p")
    for px, py in ((-38, 2.5), (38, 2.5)):
        light_pole(rf, px, py, RZ, 7.0)
    string_lights(rf, [(-38, 2.5), (38, 2.5)], RZ + 6.6, ("lamp", "neon_p", "lamp", "neon_b"))
    string_lights(rf, [(-38, 2.5), (-38, 23.5)], RZ + 6.6, ("lamp", "neon_p"))
    string_lights(rf, [(38, 2.5), (38, 23.5)], RZ + 6.6, ("lamp", "neon_b"))
    for px, py in ((36, 20), (-2, 33), (30, 33)):
        potted_plant(rf, px, py, z=RZ)
    # xicara gigante (marco visual)
    rf.box("awn_w", -38.5, -23.5, 1.0, 14.0, RZ, RZ + 0.8)
    rf.box("awn_w", -35, -27, 3.5, 11.5, RZ + 0.7, RZ + 1.6)
    rf.box("awn_w", -36, -26, 2.5, 12.5, RZ + 1.5, RZ + 10.0)
    rf.box("cred", -36.3, -25.7, 2.2, 12.8, RZ + 5.0, RZ + 6.6)
    rf.box("coffee", -35.2, -26.8, 3.3, 11.7, RZ + 9.6, RZ + 10.3)
    rf.box("awn_w", -26.3, -23.6, 6.6, 8.4, RZ + 3.0, RZ + 3.8)
    rf.box("awn_w", -26.3, -23.6, 6.6, 8.4, RZ + 7.0, RZ + 7.8)
    rf.box("awn_w", -24.4, -23.6, 6.6, 8.4, RZ + 3.0, RZ + 7.8)
    for k, (dx, z0) in enumerate(((0.0, 10.1), (0.8, 11.6), (0.0, 13.1), (-0.8, 14.6))):
        rf.box("awn_w", -31.8 + dx, -30.2 + dx, 6.8, 8.2, RZ + z0, RZ + z0 + 1.7)
    # letreiro CAFE no topo da fachada
    rf.box("roof_e", -9, 17, 0.0, 1.0, 30.4, 38.6)
    text(rf, "neon_p", "-y", 0.0, 4.0, 31.6, "CAFE", px=1.2, n0=0.2, n1=0.6)
    for x in (-7, 15):
        rf.box("iron", x - 0.4, x + 0.4, 0.6, 2.0, RZ, 31.0)
    # ---------- TERRACO DA FRENTE (deck, mesas vermelhas, guarda-sois, boneco de neve)
    for i, x in enumerate(range(-46, 46, 2)):
        pr.box("wood_l" if i % 2 else "wood_m", x, x + 2, -24, 0.3, 0, 0.9)
    for x in range(-46, 47, 4):
        if -6 < x < 6:
            continue
        pr.box("awn_w", x - 0.3, x + 0.3, -24.3, -23.7, 0.6, 4)
    for y in range(-24, 0, 4):
        for x in (-46, 46):
            pr.box("awn_w", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.6, 4)
    for z0 in (1.8, 3.2):
        pr.box("awn_w", -46.3, -5.7, -24.2, -23.8, z0, z0 + 0.45)
        pr.box("awn_w", 5.7, 46.3, -24.2, -23.8, z0, z0 + 0.45)
        for x in (-46, 46):
            pr.box("awn_w", x - 0.2, x + 0.2, -24.3, 0.0, z0, z0 + 0.45)
    for tx, ty, umb in ((-36, -16, True), (-24, -8, False), (-16, -18, False), (16, -18, False), (24, -8, False), (36, -16, True)):
        table(pr, tx, ty, 0.8, hw=2.0, hd=2.0)
        for dx in (-3.6, 3.6):
            stool(pr, tx + dx, ty, 0.8, seat="tred" if dx > 0 else "awn_w")
        if umb:
            umbrella(pr, tx, ty, 5.0)
    for px, py in ((-8, -3), (8, -3), (-43, -21), (43, -21)):
        potted_plant(pr, px, py, z=0.8)
    for px, py in ((-45, -23), (45, -23), (-45, -1.5), (45, -1.5)):
        light_pole(pr, px, py, 0.8, 13.2)
    string_lights(pr, [(-45, -23), (45, -23)], 13.6, ("lamp", "neon_p"))
    string_lights(pr, [(-45, -23), (-45, -1.5)], 13.6)
    string_lights(pr, [(45, -23), (45, -1.5)], 13.6)
    sx, sy = 39, -6
    pr.box("snow", sx - 2, sx + 2, sy - 2, sy + 2, 0.8, 4.4)
    pr.box("snow", sx - 1.5, sx + 1.5, sy - 1.5, sy + 1.5, 4.2, 6.8)
    pr.box("snow", sx - 1.1, sx + 1.1, sy - 1.1, sy + 1.1, 6.6, 8.6)
    pr.box("tred", sx - 1.3, sx + 1.3, sy - 1.3, sy + 1.3, 6.4, 7.0)
    pr.box("tred", sx + 0.4, sx + 1.0, sy - 1.6, sy - 1.2, 5.2, 6.8)
    pr.box("roof_e", sx - 1.4, sx + 1.4, sy - 1.4, sy + 1.4, 8.5, 8.8)
    pr.box("roof_e", sx - 0.9, sx + 0.9, sy - 0.9, sy + 0.9, 8.7, 10.2)
    pr.box("orange", sx - 0.2, sx + 0.2, sy - 2.6, sy - 1.0, 7.4, 7.8)
    for ex in (-0.5, 0.5):
        pr.box("roof_e", sx + ex - 0.18, sx + ex + 0.18, sy - 1.25, sy - 0.95, 8.0, 8.35)
    pr.box("roof_e", 8.5, 11.5, -8.4, -8.0, 1.3, 4.8)
    pr.box("wood_m", 8.3, 11.7, -8.6, -7.9, 4.6, 5.0)
    for x in (8.4, 11.2):
        pr.box("wood_m", x, x + 0.4, -8.6, -6.6, 0.8, 4.8)
    for z in (2.0, 2.8, 3.6):
        pr.box("roof_t", 9.0, 11.0, -8.55, -8.35, z, z + 0.3)
    return [p.finish(col, origin) for p in (sh, rf, tr, it, up, pr)]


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


def build_all():
    root = ensure_col("COL_Showcase_Landmarks", bpy.context.scene.collection)
    out = {}
    # (nome, builder, centro X do pedestal, largura, deslocamento da origem em X/Y em unidades)
    specs = (
        ("Library", build_library, 2205.0, 170.0, 0.0, -26.0),
        ("Museum", build_museum, 2425.0, 150.0, 6.0, -20.0),
        ("Cafe", build_cafe, 2640.0, 140.0, 0.0, -11.0),
    )
    for nm, fn, cx, pw, ox, oy in specs:
        _PLANES.clear()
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
