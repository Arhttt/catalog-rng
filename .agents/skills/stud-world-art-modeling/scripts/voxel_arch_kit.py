"""voxel_arch_kit.py - kit de arquitetura voxel/stud profissional (Blender 5.3).

Extraido do Cafe Grao & Brasa (assets/blend/map/scripts/cafe_grao_brasa.py). Tudo e caixa alinhada a grade:
estrutura em 1 stud, detalhe em 0.2, so 90/45 graus (diagonais e curvas em degraus).

Uso (MCP execute_blender_code):
    import sys, importlib, bpy
    sys.path.insert(0, r"<repo>\\.agents\\skills\\stud-world-art-modeling\\scripts")
    import voxel_arch_kit as va; importlib.reload(va)
    B = va.Builder(palette={"brick1": "A0522D", ...}, no_studs={"glass"}, alpha={"glass": 0.4})
    p = B.part("SM_Shop_Fachada")
    va.brick_face(B, p, "-y", 0.0, -8, 8, 1.5, 10, skips=[...])
    ...
    objs = B.finish(col, origin=(0, 0, 0), scale=1.0, prefix="SM_")

Convencoes:
- face = lado para onde a parede OLHA ("-y" frente, "+y", "-x", "+x"); fp = plano externo da parede;
  u = coordenada ao longo da parede; n = distancia para fora do plano (negativo = para dentro).
- bx(): caixa com jitter anti z-fighting (registro espacial, ver _hit); ex(): caixa exata (registrada).
  Use ex para grades exatas (tijolos, pisos, texto) que tenham folga real entre si; bx para props/sobreposicoes.
- Detalhe deve PENETRAR a base (n0 = -0.06 nas faces) e nunca ficar com folga: QA reprova "floating".
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy

import stud_pro_kit as kit

_BK = 0.001  # balde de plano (unidades do desenho); exclusao +-2 baldes => >= 1.5 mm entre faces

# Fonte pixel 3x5 (M/N/W mais largas). Acentos: use "Ã" ou acrescente glifos de 8 linhas.
FONT = {
    "A": ["010", "101", "111", "101", "101"], "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"], "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"], "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"], "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"], "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"], "L": ["100", "100", "100", "100", "111"],
    "M": ["10001", "11011", "10101", "10001", "10001"], "N": ["1001", "1101", "1011", "1001", "1001"],
    "O": ["010", "101", "101", "101", "010"], "P": ["110", "101", "110", "100", "100"],
    "Q": ["010", "101", "101", "110", "011"], "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"], "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"], "V": ["101", "101", "101", "101", "010"],
    "W": ["10001", "10001", "10101", "11011", "10001"], "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"], "Z": ["111", "001", "010", "100", "111"],
    "Ã": ["011", "110", "000", "010", "101", "111", "101", "101"],
    "&": ["01100", "10010", "01101", "10010", "01101"], "$": ["011", "110", "010", "011", "110"],
    "-": ["000", "000", "111", "000", "000"], ".": ["0", "0", "0", "0", "1"], ":": ["0", "1", "0", "1", "0"],
    "0": ["111", "101", "101", "101", "111"], "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"], "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"], "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "110"],
    " ": ["00", "00", "00", "00", "00"],
}

# papeis -> chave da paleta (troque por predio). Toda funcao aceita style= para sobrescrever.
STYLE = {
    "bricks": ("brick1", "brick2", "brick3"), "brick_dark": "brick2", "trim": "cream", "trim2": "cream2",
    "frame": "olive", "frame_d": "olive_d", "glass": "glass", "sill": "conc", "sill2": "conc2", "metal": "black",
    "wood": "wood_d", "wood2": "wood_d2", "brass": "brass", "soil": "soil",
    "leaves": ("leaf1", "leaf2", "leaf3"), "flowers": ("fl_red", "fl_yel", "fl_wht"), "stripe": ("olive", "cream"),
}


def _st(style):
    s = dict(STYLE)
    s.update(style or {})
    return s


class Part:
    def __init__(self, name):
        self.name, self.bm, self.keys = name, bmesh.new(), []

    def add(self, key, b):
        if b[1] - b[0] < 1e-4 or b[3] - b[2] < 1e-4 or b[5] - b[4] < 1e-4:
            return
        if key not in self.keys:
            self.keys.append(key)
        kit._add_box(self.bm, *b, self.keys.index(key))


class Builder:
    """Partes (malhas) + registro anti z-fighting + luzes. Um Builder por predio."""

    def __init__(self, palette, no_studs=(), alpha=None, seed=27, mat_prefix="M_VA_"):
        self.palette = {k: (v if isinstance(v, tuple) else (v, 0.6)) for k, v in palette.items()}
        self.no_studs, self.alpha = set(no_studs), dict(alpha or {})
        self.rng, self._jr = random.Random(seed), random.Random(seed + 2674)
        self.reg, self.parts, self.lights, self.mat_prefix = {}, {}, [], mat_prefix

    # ---------------------------------------------------------------- partes / luzes
    def part(self, name):
        if name not in self.parts:
            self.parts[name] = Part(name)
        return self.parts[name]

    def light(self, name, kind, pos, color="#FFB46B", brightness=1.0, rng=12.0, shadows=False, **kw):
        d = {"name": name, "type": kind, "pos": list(pos), "color": color, "brightness": brightness,
             "range": rng, "shadows": shadows}
        d.update(kw)
        self.lights.append(d)

    # ---------------------------------------------------------------- registro de planos
    @staticmethod
    def _rect(axis, b):
        return (b[2], b[3], b[4], b[5]) if axis == 0 else (b[0], b[1], b[4], b[5]) if axis == 1 else tuple(b[:4])

    def _hit(self, axis, sign, v, r):
        k = round(v / _BK)
        for kk in range(k - 2, k + 3):
            for q in self.reg.get((axis, sign, kk), ()):
                if q[0] < r[1] and r[0] < q[1] and q[2] < r[3] and r[2] < q[3]:
                    return True
        return False

    def _add(self, axis, sign, v, r):
        self.reg.setdefault((axis, sign, round(v / _BK)), []).append(r)

    # ---------------------------------------------------------------- primitivas
    def bx(self, p, k, x0, x1, y0, y1, z0, z1, j=0.04):
        """Caixa com jitter para fora unico por plano, so contra caixas que de fato se sobrepoem."""
        b = [min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)]
        if b[1] - b[0] < 1e-4 or b[3] - b[2] < 1e-4 or b[5] - b[4] < 1e-4:
            return
        hi = max(j, 0.012)
        m = hi * 3 + 0.01
        pad = [b[0] - m, b[1] + m, b[2] - m, b[3] + m, b[4] - m, b[5] + m]
        out = list(b)
        for axis in range(3):
            r = self._rect(axis, pad)
            for side, sign in ((0, -1), (1, 1)):
                v = b[axis * 2 + side]
                nv = v + sign * self._jr.uniform(0.004, hi)
                for t in range(120):
                    if not self._hit(axis, sign, nv, r):
                        break
                    nv = v + sign * self._jr.uniform(0.004, hi * (1.0 + t / 20.0))
                self._add(axis, sign, nv, r)
                out[axis * 2 + side] = nv
        p.add(k, out)

    def ex(self, p, k, x0, x1, y0, y1, z0, z1):
        b = (x0, x1, y0, y1, z0, z1)
        for axis in range(3):
            r = self._rect(axis, b)
            self._add(axis, -1, b[axis * 2], r)
            self._add(axis, 1, b[axis * 2 + 1], r)
        p.add(k, b)

    def fb(self, p, k, face, fp, u0, u1, n0, n1, z0, z1, exact=False, j=0.04):
        """Caixa relativa a uma face: u ao longo da parede, n para fora do plano fp."""
        a = {"-y": (u0, u1, fp - n1, fp - n0), "+y": (u0, u1, fp + n0, fp + n1),
             "-x": (fp - n1, fp - n0, u0, u1), "+x": (fp + n0, fp + n1, u0, u1)}[face]
        (self.ex if exact else lambda *q: self.bx(*q, j=j))(p, k, a[0], a[1], a[2], a[3], z0, z1)

    def lb(self, p, k, cx, cy, face, a0, a1, b0, b1, z0, z1, j=0.04):
        """Caixa no frame local de um movel centrado em (cx, cy): b aponta para `face` (encosto)."""
        def loc(a, b):
            return {"+y": (cx + a, cy + b), "-y": (cx - a, cy - b), "+x": (cx + b, cy - a)}.get(face, (cx - b, cy + a))
        pts = [loc(a, b) for a in (a0, a1) for b in (b0, b1)]
        self.bx(p, k, min(q[0] for q in pts), max(q[0] for q in pts), min(q[1] for q in pts),
                max(q[1] for q in pts), z0, z1, j)

    def disc(self, p, k, cx, cy, r, z0, z1, j=0.03):
        """'Redondo' voxel: duas caixas cruzadas (octogono escalonado)."""
        self.bx(p, k, cx - r, cx + r, cy - r * 0.58, cy + r * 0.58, z0, z1, j)
        self.bx(p, k, cx - r * 0.58, cx + r * 0.58, cy - r, cy + r, z0, z1, j)

    # ---------------------------------------------------------------- saida
    def finish(self, col, origin=(0.0, 0.0, 0.0), scale=1.0):
        """Cria um objeto por parte (escala aplicada na malha, origem = ancora). Retorna os objetos."""
        stud_ng = bpy.data.node_groups.get("NG_StudBump1x1") or kit.get_or_create_stud_node_group()
        objs = []
        for name, p in self.parts.items():
            if not p.bm.verts:
                p.bm.free()
                continue
            if scale != 1.0:
                bmesh.ops.scale(p.bm, vec=(scale, scale, scale), verts=p.bm.verts)
            mats = []
            for key in p.keys:
                hx, rough = self.palette[key]
                mats.append(kit.get_or_create_material(self.mat_prefix + key, hx, roughness=rough,
                                                       stud_ng=None if key in self.no_studs else stud_ng))
            objs.append(kit.finalize_bmesh_object(col, name, p.bm, mats, location=origin))
        for key, a in self.alpha.items():
            mat = bpy.data.materials.get(self.mat_prefix + key)
            bsdf = mat and next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is not None:
                bsdf.inputs["Alpha"].default_value = a
                try:
                    mat.surface_render_method = "BLENDED"
                except (AttributeError, TypeError):
                    pass
        return objs


# ============================================================================= geometria 2D
def sub_intervals(segs, cuts):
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


def rect_minus(a0, a1, b0, b1, holes, g=0.0):
    """Retangulo menos retangulos -> pecas sem sobreposicao (corte guilhotina)."""
    pieces = [(a0, a1, b0, b1)]
    for h0, h1, k0, k1 in holes:
        h0, h1, k0, k1 = h0 - g, h1 + g, k0 - g, k1 + g
        nxt = []
        for p0, p1, q0, q1 in pieces:
            if h1 <= p0 or h0 >= p1 or k1 <= q0 or k0 >= q1:
                nxt.append((p0, p1, q0, q1))
                continue
            if h0 > p0:
                nxt.append((p0, h0, q0, q1))
            if h1 < p1:
                nxt.append((h1, p1, q0, q1))
            m0, m1 = max(p0, h0), min(p1, h1)
            if k0 > q0:
                nxt.append((m0, m1, q0, k0))
            if k1 < q1:
                nxt.append((m0, m1, k1, q1))
        pieces = nxt
    return pieces


def wall(B, p, key, axis, u0, u1, t0, t1, z0, z1, holes=()):
    """Parede macica com aberturas reais. axis 0 corre em X (t = y); axis 1 corre em Y (t = x).
    holes = (u0, u1, z0, z1). As divisoes internas ficam em inteiros/bordas de abertura: por isso
    brick_face desloca as juntas 0.03 (senao a ponta do tijolo fica coplanar com a divisao)."""
    hs = [(max(u0, a), min(u1, b), max(z0, c), min(z1, d)) for a, b, c, d in holes
          if b > u0 and a < u1 and d > z0 and c < z1]  # vao fora da faixa z nao corta (senao sobrepoe faixas)
    cuts = sorted({u0, u1} | {c for h in hs for c in (h[0], h[1]) if u0 < c < u1})
    for ua, ub in zip(cuts, cuts[1:]):
        mid, z, segs = (ua + ub) / 2, z0, []
        for za, zb in sorted((h[2], h[3]) for h in hs if h[0] < mid < h[1]):
            if za > z:
                segs.append((z, za))
            z = max(z, zb)
        if z < z1:
            segs.append((z, z1))
        for za, zb in segs:
            if axis == 0:
                B.ex(p, key, ua, ub, t0, t1, za, zb)
            else:
                B.ex(p, key, t0, t1, ua, ub, za, zb)


# ============================================================================= texto pixel
def glyph(ch):
    return FONT.get(ch, FONT[" "])


def text_width(txt, px):
    return (sum(len(glyph(c)[0]) for c in txt) + len(txt) - 1) * px


def text(B, p, k, face, fp, u, z0, txt, px, n0, n1, pz=None, align="c"):
    """Texto em pixels (runs horizontais fundidos), base em z0, lido de frente para `face`.
    n0 < 0 faz o texto penetrar a placa (obrigatorio para nao 'flutuar'). Retorna a largura."""
    pz = pz or px
    sgn = {"-y": 1, "+y": -1, "+x": 1, "-x": -1}[face]
    total = text_width(txt, px)
    start = u - sgn * total / 2 if align == "c" else (u if align == "l" else u - sgn * total)
    pos = 0.0
    for ch in txt:
        rows = glyph(ch)
        for r, row in enumerate(rows):
            zb, k0 = z0 + (len(rows) - 1 - r) * pz, None
            for i, bit in enumerate(row + "0"):
                if bit == "1" and k0 is None:
                    k0 = i
                elif bit != "1" and k0 is not None:
                    a, b = start + sgn * (pos + k0 * px), start + sgn * (pos + i * px)
                    B.fb(p, k, face, fp, min(a, b) + 0.01, max(a, b) - 0.01, n0, n1, zb + 0.01, zb + pz - 0.01,
                         exact=True)
                    k0 = None
        pos += (len(rows[0]) + 1) * px
    return total


# ============================================================================= alvenaria
def brick_face(B, p, face, fp, u0, u1, z0, z1, skips=(), proud=0.15, phase=0.0, ground=3.5, style=None):
    """Tijolos 1.9x0.9 em amarracao (junta recuada 0.1), 3 tons sorteados, mais escuros ate `ground`,
    7% salientes +0.05. skips = (u0, u1, z0, z1) sem tijolo (aberturas, pilastras, vergas)."""
    s, rng, z, k = _st(style), B.rng, z0, 0
    while z < z1 - 0.15:
        zt = min(z + 0.9, z1)
        cuts = [(q[0] - 0.1, q[1] + 0.1) for q in skips if q[2] < zt and q[3] > z]
        u = u0 - phase - (1.0 if k % 2 else 0.0) + 0.03
        while u < u1:
            for a, b in sub_intervals([(max(u, u0), min(u + 1.9, u1))], cuts):
                if b - a < 0.3:
                    continue
                key = s["brick_dark"] if (z < ground and rng.random() < 0.55) else s["bricks"][rng.randrange(3)]
                pr = proud + (0.05 if rng.random() < 0.07 else 0.0)
                B.fb(p, key, face, fp, a, b, -0.06, pr, z, zt, exact=True)
            u += 2.0
        z += 1.0
        k += 1


def pilaster(B, p, face, fp, uc, z0, z1, w=1.2, proud=0.4, style=None):
    """Pilastra de tijolo saliente (fiadas alternando 1 inteiro / 2 meios)."""
    s, k, z = _st(style), 0, z0
    while z < z1 - 0.15:
        zt, br = min(z + 0.9, z1), s["bricks"]
        if k % 2 == 0:
            B.fb(p, br[B.rng.randrange(3)], face, fp, uc - w / 2, uc + w / 2, -0.06, proud, z, zt, exact=True)
        else:
            B.fb(p, br[B.rng.randrange(3)], face, fp, uc - w / 2, uc - 0.05, -0.06, proud, z, zt, exact=True)
            B.fb(p, br[B.rng.randrange(3)], face, fp, uc + 0.05, uc + w / 2, -0.06, proud, z, zt, exact=True)
        z += 1.0
        k += 1


def soldier_lintel(B, p, face, fp, u0, u1, z0, keystone=True, style=None):
    """Verga de tijolos em soldado (1.9 de altura) com pedra-chave clara. Deixe skip ate z0+2.25."""
    s = _st(style)
    n = max(3, round((u1 - u0) / 1.0))
    w, mid = (u1 - u0) / n, n // 2
    for i in range(n):
        a, b = u0 + i * w + 0.05, u0 + (i + 1) * w - 0.05
        if keystone and i == mid and n % 2 == 1:
            B.fb(p, s["trim2"], face, fp, a - 0.05, b + 0.05, -0.06, 0.38, z0 - 0.1, z0 + 2.15, exact=True)
        else:
            B.fb(p, s["bricks"][B.rng.randrange(3)], face, fp, a, b, -0.06, 0.25, z0, z0 + 1.9, exact=True)


def quoin(B, p, cx, cy, sx, sy, z0, z1, style=None):
    """Cunhal de pedra clara alternado no canto (cx, cy); sx/sy = sentido para fora (+-1)."""
    s = _st(style)
    fa, fbb = ("-y" if sy < 0 else "+y"), ("-x" if sx < 0 else "+x")
    k, z = 0, z0
    while z < z1 - 0.2:
        zt = min(z + 0.9, z1)
        key = s["trim2"] if k % 2 == 0 else s["trim"]
        if k % 2 == 0:
            ua, ub = sorted((cx + sx * 0.4, cx - sx * 1.9)), sorted((cy - sy * 0.16, cy - sy * 1.1))
        else:
            ua, ub = sorted((cx - sx * 0.1, cx - sx * 1.05)), sorted((cy + sy * 0.4, cy - sy * 1.6))
        B.fb(p, key, fa, cy, ua[0], ua[1], -0.06, 0.4, z, zt, exact=True)
        B.fb(p, key, fbb, cx, ub[0], ub[1], -0.06, 0.4, z, zt, exact=True)
        z += 1.0
        k += 1


def cornice(B, p, rect, z0, layers=((0.4, 0.4), (0.5, 0.6), (0.47, 0.8)), keys=("conc", "conc2", "conc"),
            gaps=None, dentils=True):
    """Cornija escalonada em volta de rect=(x0,x1,y0,y1): camadas (altura, projecao), sobrepostas 0.05.
    Penetra 0.09 (mais fundo que os tijolos, -0.06) para nunca ficar coplanar com eles.
    gaps = {"+x": [(u0,u1)], ...} para portoes/escadas."""
    x0, x1, y0, y1 = rect
    gaps, z = gaps or {}, z0
    for (h, n), key in zip(layers, keys):
        for face, fp, u0, u1 in (("-y", y0, x0 - n, x1 + n), ("+y", y1, x0 - n, x1 + n),
                                 ("-x", x0, y0 + 0.08, y1 - 0.08), ("+x", x1, y0 + 0.08, y1 - 0.08)):
            for a, b in sub_intervals([(u0, u1)], gaps.get(face, [])):
                B.fb(p, key, face, fp, a, b, -0.09, n, z, z + h, exact=True)
        z += h - 0.05
    if dentils:
        u, (h0, n0), (h1, _n1) = x0 + 0.4, layers[0], layers[1]
        while u < x1 - 0.4:
            B.fb(p, keys[-1] + "", "-y", y0, u, u + 0.35, n0 + 0.1, n0 + 0.32, z0 + h0 + 0.05, z0 + h0 + h1 - 0.04, j=0.01)
            u += 0.7
    return z + 0.05


# ============================================================================= aberturas
def window(B, p, face, fp, u0, u1, z0, z1, cols=4, rows=3, lintel=True, sill=True, box=True, style=None):
    """Janela recuada 0.4 (buraco ja feito por wall()), esquadria em grade, vidro, guarnicao saliente,
    verga em soldado, peitoril em 2 camadas e floreira. Lembre do skip de tijolo ate z1+2.4."""
    s = _st(style)
    fr, frd = s["frame"], s["frame_d"]
    B.fb(p, fr, face, fp, u0 - 0.05, u0 + 0.3, -0.75, -0.4, z0 - 0.05, z1 + 0.05, exact=True)
    B.fb(p, fr, face, fp, u1 - 0.3, u1 + 0.05, -0.75, -0.4, z0 - 0.05, z1 + 0.05, exact=True)
    B.fb(p, fr, face, fp, u0 + 0.3, u1 - 0.3, -0.74, -0.41, z0 - 0.05, z0 + 0.3, exact=True)
    B.fb(p, fr, face, fp, u0 + 0.3, u1 - 0.3, -0.74, -0.41, z1 - 0.3, z1 + 0.05, exact=True)
    for i in range(1, cols):
        uc = u0 + (u1 - u0) * i / cols
        B.fb(p, frd, face, fp, uc - 0.15, uc + 0.15, -0.7, -0.45, z0 + 0.29, z1 - 0.29, exact=True)
    for i in range(1, rows):
        zc = z0 + (z1 - z0) * i / rows
        B.fb(p, frd, face, fp, u0 + 0.29, u1 - 0.29, -0.72, -0.47, zc - 0.15, zc + 0.15, exact=True)
    B.fb(p, s["glass"], face, fp, u0 + 0.1, u1 - 0.1, -0.62, -0.55, z0 + 0.1, z1 - 0.1, exact=True)
    B.fb(p, fr, face, fp, u0 - 0.35, u0 + 0.02, -0.06, 0.3, z0 - 0.02, z1 + 0.08, exact=True)
    B.fb(p, fr, face, fp, u1 - 0.02, u1 + 0.35, -0.06, 0.3, z0 - 0.02, z1 + 0.08, exact=True)
    if lintel:
        soldier_lintel(B, p, face, fp, u0 - 0.4, u1 + 0.4, z1 + 0.12, style=style)
    if sill:
        B.fb(p, s["sill"], face, fp, u0 - 0.5, u1 + 0.5, -0.38, 0.72, z0 - 0.5, z0 + 0.06, j=0.02)
        B.fb(p, s["sill2"], face, fp, u0 - 0.45, u1 + 0.45, 0.2, 0.62, z0 - 0.62, z0 - 0.45, j=0.02)
    if box:
        flowerbox(B, p, face, fp, u0 - 0.2, u1 + 0.2, z0, style=style)


def flowerbox(B, p, face, fp, u0, u1, zs, style=None):
    """Floreira sob o peitoril: caixa 2 tons, terra, folhas, flores, folhagem pendente, maos-francesas."""
    s, rng = _st(style), B.rng
    zb, zt = zs - 1.75, zs - 0.95
    B.fb(p, s["wood2"], face, fp, u0, u1, 0.05, 1.25, zb, zt, j=0.02)
    for zz in ((zb + 0.08, zb + 0.32), (zt - 0.3, zt - 0.06)):
        B.fb(p, s["wood"], face, fp, u0 - 0.05, u1 + 0.05, 1.2, 1.32, zz[0], zz[1], j=0.02)
    B.fb(p, s["soil"], face, fp, u0 + 0.15, u1 - 0.15, 0.2, 1.1, zt - 0.2, zt + 0.05, j=0.02)
    for uu in (u0 + 0.7, u1 - 0.7):
        B.fb(p, s["metal"], face, fp, uu - 0.12, uu + 0.12, -0.05, 0.2, zb - 0.8, zb + 0.1, j=0.02)
        B.fb(p, s["metal"], face, fp, uu - 0.12, uu + 0.12, -0.05, 1.0, zb - 0.15, zb + 0.02, j=0.02)
    u = u0 + 0.2
    while u < u1 - 0.4:
        b = min(u + rng.uniform(0.5, 0.9), u1 - 0.2)
        B.fb(p, s["leaves"][rng.randrange(2)], face, fp, u, b, 0.25, 1.15, zt, zt + rng.uniform(0.35, 0.65), j=0.02)
        if rng.random() < 0.8:
            um, n0 = (u + b) / 2 + rng.uniform(-0.15, 0.15), rng.uniform(0.75, 0.95)
            B.fb(p, s["flowers"][rng.randrange(3)], face, fp, um - 0.2, um + 0.2, n0, n0 + 0.4, zs - 0.05,
                 zs + rng.uniform(0.25, 0.5), j=0.02)
            B.fb(p, s["leaves"][1], face, fp, um - 0.08, um + 0.08, n0 + 0.12, n0 + 0.28, zt + 0.3, zs, j=0.02)
        if rng.random() < 0.35:
            B.fb(p, s["leaves"][2], face, fp, u + 0.1, u + 0.4, 1.25, 1.42, zb - rng.uniform(0.2, 0.7), zt - 0.1, j=0.02)
        u = b + 0.02


def door_double(B, p, face, fp, u0, u1, z0, zd, zt, number=None, style=None):
    """Porta dupla recuada: batente, montantes/travessas, almofada sobre painel de fundo (nunca
    almofada solta), vidro alto, chapa de chute, puxadores e bandeira (zd..zt) com numero opcional."""
    s = _st(style)
    w, w2, m = s["wood"], s["wood2"], (u0 + u1) / 2
    B.fb(p, w, face, fp, u0 - 0.05, u0 + 0.3, -0.95, -0.25, z0 - 0.02, zt + 0.05, exact=True)
    B.fb(p, w, face, fp, u1 - 0.3, u1 + 0.05, -0.95, -0.25, z0 - 0.02, zt + 0.05, exact=True)
    B.fb(p, w, face, fp, u0 + 0.3, u1 - 0.3, -0.94, -0.26, zd, zd + 0.35, exact=True)
    B.fb(p, w, face, fp, u0 + 0.3, u1 - 0.3, -0.94, -0.26, zt - 0.3, zt + 0.05, exact=True)
    st = 0.35
    for a, b in ((u0 + 0.3, m - 0.03), (m + 0.03, u1 - 0.3)):
        B.fb(p, w2, face, fp, a, a + st, -0.8, -0.45, z0, zd, j=0.015)
        B.fb(p, w2, face, fp, b - st, b, -0.8, -0.45, z0, zd, j=0.015)
        for za, zb_ in ((z0, z0 + 0.6), (z0 + 2.9, z0 + 3.3), (zd - 0.35, zd)):
            B.fb(p, w2, face, fp, a + st - 0.02, b - st + 0.02, -0.79, -0.46, za, zb_, j=0.015)
        B.fb(p, w2, face, fp, a + st - 0.02, b - st + 0.02, -0.66, -0.56, z0 + 0.55, z0 + 2.95, j=0.015)
        B.fb(p, w, face, fp, a + st + 0.1, b - st - 0.1, -0.7, -0.5, z0 + 0.75, z0 + 2.75, j=0.015)
        B.fb(p, s["glass"], face, fp, a + st, b - st, -0.66, -0.6, z0 + 3.25, zd - 0.3, j=0.01)
        B.fb(p, s["brass"], face, fp, a + 0.05, b - 0.05, -0.47, -0.4, z0 + 0.05, z0 + 0.45, j=0.01)
    for sg in (-1, 1):
        uh = m + sg * 0.35
        B.fb(p, s["brass"], face, fp, uh - 0.08, uh + 0.08, -0.48, -0.2, z0 + 2.6, z0 + 2.75, j=0.01)
        B.fb(p, s["brass"], face, fp, uh - 0.08, uh + 0.08, -0.48, -0.2, z0 + 4.25, z0 + 4.4, j=0.01)
        B.fb(p, s["brass"], face, fp, uh - 0.1, uh + 0.1, -0.24, -0.08, z0 + 2.6, z0 + 4.4, j=0.01)
    B.fb(p, s["glass"], face, fp, u0 + 0.25, u1 - 0.25, -0.62, -0.56, zd + 0.3, zt - 0.25, j=0.01)
    for uu in (m - 0.9, m + 0.9):
        B.fb(p, s["frame_d"], face, fp, uu - 0.1, uu + 0.1, -0.7, -0.5, zd + 0.33, zt - 0.28, j=0.01)
    if number:
        px = max(0.06, min(0.28, (zt - zd - 0.7) / 5 - 0.01))  # cabe na bandeira (entre as travessas)
        text(B, p, s["brass"], face, fp, m, zd + 0.4, str(number), px, -0.6, -0.48)


def awning(B, p, face, fp, u0, u1, zt, steps=9, style=None):
    """Toldo listrado em degraus (placas 0.24, avanco 0.5/queda 0.22 por degrau), franja alternada,
    trilho e escoras a 45 graus em degraus (sobrepostas: nunca com folga entre degraus)."""
    s = _st(style)
    c1, c2 = s["stripe"]
    i, u = 0, u0
    ze = zt - (steps - 1) * 0.22 - 0.24
    nf = (steps - 1) * 0.5 + 0.6
    while u < u1 - 0.05:
        b = min(u + 1.0, u1)
        key = c1 if i % 2 == 0 else c2
        for k in range(steps):
            B.fb(p, key, face, fp, u, b, k * 0.5 - 0.06, k * 0.5 + 0.6, zt - k * 0.22 - 0.24, zt - k * 0.22, j=0.015)
        half = (b - u) / 2
        for sgi in range(2):
            kk = key if sgi == 0 else (c2 if key == c1 else c1)
            B.fb(p, kk, face, fp, u + sgi * half + 0.02, u + (sgi + 1) * half - 0.02, nf - 0.2, nf - 0.02,
                 ze - (0.7 if sgi == 0 else 0.4), ze + 0.1, j=0.015)
        u, i = b, i + 1
    B.fb(p, s["frame_d"], face, fp, u0 - 0.05, u1 + 0.05, -0.06, 0.25, zt - 0.05, zt + 0.35, j=0.015)
    for uu in (u0 + 0.3, u1 - 0.3):
        B.fb(p, s["metal"], face, fp, uu - 0.1, uu + 0.1, -0.06, nf - 0.3, ze - 0.3, ze - 0.12, j=0.015)
        B.fb(p, s["metal"], face, fp, uu - 0.1, uu + 0.1, -0.06, 0.25, ze - 1.6, ze - 0.12, j=0.015)
        for k in range(4):
            B.fb(p, s["metal"], face, fp, uu - 0.08, uu + 0.08, 0.2 + k * 0.35, 0.6 + k * 0.35,
                 ze - 1.45 + k * 0.35, ze - 1.02 + k * 0.35, j=0.015)


# ============================================================================= interiores
def herringbone_floor(B, p, room, z0, z1, keys=("wood_l", "wood_l2"), unit=0.5, holes=(), origin=None):
    """Piso espinha-de-peixe 2 tons (tacos 4u x 1u, juntas 0.06), recortado por holes (balcao, escada).
    Lattice verificada sem sobreposicao: H=[k+4m,k+4m+4]x[k-4m,k-4m+1], V=[k+4m+4,k+4m+5]x[k-4m-3,k-4m+1]."""
    rx0, rx1, ry0, ry1 = room
    ox, oy = origin or (rx0, ry0)
    span = int(max(rx1 - rx0, ry1 - ry0) / unit) + 8
    for k in range(-span, span * 2):
        for m in range(-span // 4 - 2, span // 4 + 3):
            for (i0, i1, j0, j1) in ((k + 4 * m, k + 4 * m + 4, k - 4 * m, k - 4 * m + 1),
                                     (k + 4 * m + 4, k + 4 * m + 5, k - 4 * m - 3, k - 4 * m + 1)):
                x0, x1 = ox + i0 * unit + 0.03, ox + i1 * unit - 0.03
                y0, y1 = oy + j0 * unit + 0.03, oy + j1 * unit - 0.03
                if x1 <= rx0 or x0 >= rx1 or y1 <= ry0 or y0 >= ry1:
                    continue
                key = keys[0] if B.rng.random() < 0.55 else keys[1]
                for a0, a1, b0, b1 in rect_minus(max(x0, rx0), min(x1, rx1), max(y0, ry0), min(y1, ry1), holes, g=0.03):
                    if a1 - a0 >= 0.18 and b1 - b0 >= 0.18:
                        B.ex(p, key, a0, a1, b0, b1, z0, z1)


def checker_floor(B, p, area, z0, z1, keys=("black", "cream"), tile=1.0, origin=None, hidden=()):
    """Ladrilho xadrez com juntas 0.06; `hidden` pula ladrilhos cobertos (sob balcao) para poupar tris."""
    a0, a1, b0, b1 = area
    ox, oy = origin or (a0, b0)
    x = ox + math.floor((a0 - ox) / tile + 1e-6) * tile
    while x < a1 - 0.05:
        y = oy + math.floor((b0 - oy) / tile + 1e-6) * tile
        while y < b1 - 0.05:
            xa, xb, ya, yb = max(x, a0) + 0.03, min(x + tile, a1) - 0.03, max(y, b0) + 0.03, min(y + tile, b1) - 0.03
            if xb - xa > 0.2 and yb - ya > 0.2 and not any(h[0] <= xa and xb <= h[1] and h[2] <= ya and yb <= h[3]
                                                           for h in hidden):
                par = (round((x - ox) / tile) + round((y - oy) / tile)) % 2
                B.ex(p, keys[par], xa, xb, ya, yb, z0, z1)
            y += tile
        x += tile


def wainscot(B, p, face, fp, u0, u1, floor_z, skips=(), height=4.0, keys=("wood_d", "wood_d2"), trim="brass",
             crown=None):
    """Lambri de reguas verticais 0.9 (folga 0.1) ate `height`, friso de metal + chapim, cimalha opcional
    crown=(z0, z1). skips = (u0, u1, z0, z1): portas cortam tudo, janelas so rebaixam o lambri."""
    zt0, u = floor_z + height, u0
    while u < u1 - 0.3:
        a, b = u + 0.05, min(u + 0.95, u1 - 0.02)
        zt, gone = zt0, False
        for q in skips:
            if q[1] > a and q[0] < b:
                if q[2] <= floor_z + 0.3:
                    gone = True
                else:
                    zt = min(zt, q[2] - 0.08)
        if not gone and zt - floor_z > 0.5 and b - a > 0.25:
            B.fb(p, keys[0] if B.rng.random() < 0.6 else keys[1], face, fp, a, b, -0.06, 0.15, floor_z - 0.05, zt,
                 exact=True)
        u += 1.0
    for a, b in sub_intervals([(u0, u1)], [(q[0], q[1]) for q in skips if q[2] < zt0 + 0.5]):
        if b - a > 0.3:
            B.fb(p, trim, face, fp, a, b, -0.06, 0.24, zt0, zt0 + 0.16, j=0.01)
            B.fb(p, keys[0], face, fp, a, b, -0.06, 0.32, zt0 + 0.14, zt0 + 0.34, j=0.01)
    if crown:
        for a, b in sub_intervals([(u0, u1)], [(q[0], q[1]) for q in skips if q[3] > crown[0] - 0.2]):
            if b - a > 0.3:
                B.fb(p, keys[0], face, fp, a, b, -0.06, 0.22, crown[0], crown[0] + 0.35, j=0.01)
                B.fb(p, keys[1], face, fp, a, b, -0.06, 0.34, crown[0] + 0.3, crown[1], j=0.01)


# ============================================================================= props de ambiente
def string_lights(B, p_wire, p_bulbs, pts, sag=0.75, steps=40, every=4, light_every=3, bulb="neon",
                  wire="black", light_color="#FFD27A"):
    """Varal de lampadas entre pontos (x,y,z): fio em degraus pequenos (1 caixa por passo, jitter 0.02)
    com catenaria, lampada a cada `every` passos, PointLight a cada `light_every` lampadas."""
    nb = 0
    for (xa, ya, za), (xb, yb, zb) in zip(pts, pts[1:]):
        prev = (xa, ya, za)
        for s in range(1, steps + 1):
            t = s / steps
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            z = za + (zb - za) * t - sag * 4 * t * (1 - t)
            px, py, pz = prev
            B.bx(p_wire, wire, min(px, x) - 0.05, max(px, x) + 0.05, min(py, y) - 0.05, max(py, y) + 0.05,
                 min(z, pz) - 0.06, max(z, pz) + 0.06, j=0.02)
            if s < steps and s % every == every // 2:
                B.bx(p_bulbs, wire, x - 0.1, x + 0.1, y - 0.1, y + 0.1, z - 0.3, z, j=0.005)
                B.bx(p_bulbs, bulb, x - 0.2, x + 0.2, y - 0.2, y + 0.2, z - 0.68, z - 0.26, j=0.005)
                if nb % light_every == 0:
                    B.light(f"String_{nb:02d}", "PointLight", (x, y, z - 0.5), color=light_color, brightness=0.35, rng=7)
                nb += 1
            prev = (x, y, z)


def umbrella(B, p, x, y, z_top, radius=3.3, layers=6, style=None):
    """Guarda-sol escalonado com listras alinhadas entre camadas, franja alternada, varetas e ponteira."""
    s = _st(style)
    c1, c2 = s["stripe"]
    sw = radius / 5
    for k in range(layers):
        r = radius - 0.48 * k
        i = math.floor((radius - r) / sw + 1e-6)
        while -radius + i * sw < r - 0.01:
            a, b = max(-radius + i * sw, -r), min(-radius + (i + 1) * sw, r)
            if b - a > 0.05:
                B.bx(p, c1 if i % 2 == 0 else c2, x + a, x + b, y - r, y + r, z_top + k * 0.22,
                     z_top + k * 0.22 + 0.26, j=0.015)
            i += 1
    n = int(radius * 2 / 0.733)
    for side in range(4):
        for k in range(n):
            u = -radius + k * 0.733
            key = c1 if (k % 2 == 0) == (side < 2) else c2
            drop = 0.5 if k % 2 == 0 else 0.3
            if side < 2:
                yy = y - radius if side == 0 else y + radius - 0.15
                B.bx(p, key, x + u, x + u + 0.7, yy, yy + 0.15, z_top - drop, z_top + 0.05, j=0.01)
            else:
                xx = x - radius if side == 2 else x + radius - 0.15
                B.bx(p, key, xx, xx + 0.15, y + u, y + u + 0.7, z_top - drop, z_top + 0.05, j=0.01)
    B.bx(p, s["metal"], x - 0.1, x + 0.1, y - 0.1, y + 0.1, z_top - 2.1, z_top + 1.6, j=0.01)
    B.bx(p, s["brass"], x - 0.2, x + 0.2, y - 0.2, y + 0.2, z_top + layers * 0.22, z_top + layers * 0.22 + 0.45, j=0.01)


# ============================================================================= demo / smoke test
DEMO_PALETTE = {
    "brick1": "A0522D", "brick2": "8B4513", "brick3": "B5653A", "cream": "F3E5C8", "cream2": "E6D3AE",
    "olive": "556B2F", "olive_d": "3F5022", "glass": ("BFD9E6", 0.1), "conc": "B9B4AA", "conc2": "A39E94",
    "black": ("1E1E1E", 0.5), "wood_d": "4A3020", "wood_d2": "5C3A21", "wood_l": "C19A6B", "wood_l2": "A9825A",
    "brass": ("B8860B", 0.35), "soil": "4B3424", "leaf1": "5E8C3A", "leaf2": "47722B", "leaf3": "7FA65A",
    "fl_red": "C8443A", "fl_yel": "E8C547", "fl_wht": "F2EEE6", "neon": ("FFD27A", 0.3),
}


def demo(col_name="COL_VoxelArchKit_Demo", origin=(0.0, 0.0, 0.0)):
    """Lojinha 16x10 de 1 andar: prova todos os modulos. Retorna os objetos (rode o QA neles)."""
    col = bpy.data.collections.get(col_name) or bpy.data.collections.new(col_name)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    B = Builder(DEMO_PALETTE, no_studs={"glass", "brass", "black", "neon"}, alpha={"glass": 0.4})
    est, fac, piso = B.part("SM_VAK_Estrutura"), B.part("SM_VAK_Fachada"), B.part("SM_VAK_Piso")
    X0, X1, Y0, Y1, FZ, TOP = -10.0, 10.0, 0.0, 10.0, 1.0, 11.0
    B.ex(est, "conc", X0, X1, Y0, Y1, 0.0, FZ - 0.2)
    wins = ((-7.5, -4.0, 2.5, 6.5), (4.0, 7.5, 2.5, 6.5))
    door = (-1.6, 1.6, FZ, 7.6)
    wall(B, est, "cream", 0, X0, X1, Y0, Y0 + 1, FZ - 0.2, TOP, list(wins) + [door])
    wall(B, est, "cream", 0, X0, X1, Y1 - 1, Y1, FZ - 0.2, TOP)
    wall(B, est, "cream", 1, Y0 + 1, Y1 - 1, X0, X0 + 1, FZ - 0.2, TOP)
    wall(B, est, "cream", 1, Y0 + 1, Y1 - 1, X1 - 1, X1, FZ - 0.2, TOP)
    B.ex(est, "conc2", X0 + 1, X1 - 1, Y0 + 1, Y1 - 1, TOP - 0.6, TOP)
    # skips: janelas (moldura + verga ate z1+2.4), porta, placa, cunhais
    skips = [(w[0] - 0.4, w[1] + 0.4, w[2] - 0.7, w[3] + 2.4) for w in wins]
    skips += [(-2.0, 2.0, 0, 7.9), (-3.4, 3.4, 7.9, 10.0), (X0 - 0.5, X0 + 2.0, 0, 11), (X1 - 2.0, X1 + 0.5, 0, 11)]
    brick_face(B, fac, "-y", Y0, X0, X1, 1.0, TOP - 0.9, skips)
    for cx in (X0, X1):
        quoin(B, fac, cx, Y0, -1 if cx < 0 else 1, -1, 1.0, TOP - 0.9)
    for w in wins:
        window(B, fac, "-y", Y0, *w, cols=3)
    door_double(B, fac, "-y", Y0, door[0], door[1], FZ, 6.2, door[3], number=12)
    awning(B, fac, "-y", Y0, -8.0, -3.5, 9.6, steps=6)
    cornice(B, fac, (X0, X1, Y0, Y1), TOP - 0.9)
    B.fb(fac, "wood_d", "-y", Y0, -3.2, 3.2, -0.06, 0.3, 8.0, 9.85, j=0.01)  # placa (penetra a parede)
    B.fb(fac, "brass", "-y", Y0, -3.35, 3.35, -0.06, 0.2, 7.9, 9.95, j=0.01)
    text(B, fac, "cream", "-y", Y0 - 0.3, 0.0, 8.55, "CAFE", 0.16, -0.08, 0.05)
    herringbone_floor(B, piso, (X0 + 1, X1 - 1, Y0 + 1, Y1 - 1), FZ - 0.25, FZ, holes=[(-9.0, -4.0, 6.0, 9.0)])
    checker_floor(B, piso, (-9.0, -4.0, 6.0, 9.0), FZ - 0.25, FZ)
    wainscot(B, est, "+y", Y0 + 1, X0 + 1, X1 - 1, FZ, skips=list(wins) + [(door[0] - 0.3, door[1] + 0.3, FZ, 7.9)],
             height=1.4, crown=(TOP - 1.4, TOP - 0.62))
    B.light("Door_Spot", "SpotLight", (0.0, -1.0, 7.9), brightness=1.5, rng=12, shadows=True)
    return B.finish(col, origin=origin)


if __name__ == "__main__":
    print([o.name for o in demo()])
