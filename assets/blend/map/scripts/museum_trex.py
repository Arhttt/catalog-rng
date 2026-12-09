"""Esqueleto de T-Rex voxelizado (grade de 0.5 stud) para o Museu do Catalog RNG.

Ossos sao descritos como segmentos/volumes em unidades de stud (x = para a cabeca, z = para cima,
z=0 no topo da plataforma) e rasterizados numa grade de voxels. A malha final tem apenas as faces
expostas, sem arestas nao-manifold (cubos tocando so por aresta/quina sao corrigidos), com faces
coplanares dissolvidas por material e triangulada.
"""

import math

import bmesh

G = 0.5  # tamanho do voxel em studs
DIRS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


class Vox:
    def __init__(self):
        self.v = {}

    def put(self, x, y, z, key, force=False):
        c = (math.floor(x / G), math.floor(y / G), math.floor(z / G))
        if force or c not in self.v:
            self.v[c] = key

    def ball(self, x, y, z, r, key, force=False):
        n = int(math.ceil(r / G)) + 1
        ci, cj, ck = math.floor(x / G), math.floor(y / G), math.floor(z / G)
        rr = max(r, G * 0.5) ** 2
        for i in range(ci - n, ci + n + 1):
            for j in range(cj - n, cj + n + 1):
                for k in range(ck - n, ck + n + 1):
                    px, py, pz = (i + 0.5) * G, (j + 0.5) * G, (k + 0.5) * G
                    if (px - x) ** 2 + (py - y) ** 2 + (pz - z) ** 2 <= rr:
                        if force or (i, j, k) not in self.v:
                            self.v[(i, j, k)] = key

    def seg(self, a, b, r0, key, r1=None, force=False):
        r1 = r0 if r1 is None else r1
        d = math.dist(a, b)
        n = max(2, int(d / (G * 0.3)))
        for s in range(n + 1):
            t = s / n
            self.ball(*(a[q] + (b[q] - a[q]) * t for q in range(3)), r0 + (r1 - r0) * t, key, force)

    def poly(self, pts, r, key, force=False):
        for a, b in zip(pts, pts[1:]):
            self.seg(a, b, r, key, force=force)

    def carve(self, x0, x1, y0, y1, z0, z1, key=None):
        for i in range(math.floor(x0 / G), math.ceil(x1 / G)):
            for j in range(math.floor(y0 / G), math.ceil(y1 / G)):
                for k in range(math.floor(z0 / G), math.ceil(z1 / G)):
                    if (i, j, k) in self.v:
                        if key is None:
                            del self.v[(i, j, k)]
                        else:
                            self.v[(i, j, k)] = key


def _lerp_curve(pts, x):
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        if xa <= x <= xb:
            return za + (zb - za) * (x - xa) / (xb - xa)
    return pts[0][1] if x < pts[0][0] else pts[-1][1]


SPINE = ((-16.0, 10.2), (-12.0, 11.2), (-8.0, 12.2), (-4.0, 12.9), (0.0, 13.3), (4.0, 13.2), (7.5, 12.8),
         (8.8, 13.6), (9.8, 14.8), (10.6, 15.6))


def _bump(x, c, w):
    return max(0.0, 1.0 - abs(x - c) / w)


def _column(vx):
    """Vertebras robustas (centro + espinhos neurais + chevrons) do rabo ao pescoco."""
    x = -16.0
    while x < 10.4:
        z = _lerp_curve(SPINE, x)
        f = (x + 16.0) / 16.0
        r = 0.35 + 0.85 * f if x < 0 else 1.0
        x1, x2 = x + 1.0, x + 1.5
        vx.seg((x, 0, z), (x1, 0, _lerp_curve(SPINE, x1)), r, "bone")
        vx.seg((x1, 0, _lerp_curve(SPINE, x1)), (x2, 0, _lerp_curve(SPINE, x2)), r * 0.55, "bone_d")
        h = 0.4 + 1.3 * f if x < 0 else (1.7 - 0.08 * x if x < 7.5 else 0.8)
        if x > -14.5:
            vx.seg((x + 0.5, 0, z + r), (x + 0.1, 0, z + r + h), 0.35, "bone")
        if -14 < x < -1.5:
            vx.seg((x + 0.5, 0, z - r), (x, 0, z - r - (0.6 + 2.0 * (x + 14.0) / 12.5)), 0.3, "bone_d")
        x += 1.5


def _ribs(vx):
    for k in range(9):
        x0 = 0.5 + 0.9 * k
        depth = 4.0 + 3.0 * _bump(x0, 4.5, 4.5)
        top = _lerp_curve(SPINE, x0)
        for s in (-1, 1):
            pts = [(x0, s * 0.9, top), (x0 - 0.1, s * 2.9, top - 0.9), (x0 - 0.3, s * 3.6, top - 2.8),
                   (x0 - 0.5, s * 3.3, top - depth * 0.8), (x0 - 0.7, s * 2.0, top - depth)]
            vx.poly(pts, 0.3, "bone")
    for k in range(7):  # gastralia
        x0 = 1.6 + 0.9 * k
        zb = 13.2 - (4.0 + 3.0 * _bump(x0, 4.5, 4.5))
        vx.poly([(x0, -2.0, zb + 0.3), (x0 + 0.3, 0, zb - 0.3), (x0, 2.0, zb + 0.3)], 0.25, "bone_d")


def _pelvis(vx):
    for s in (-1, 1):
        for xi in range(-8, 8):
            x = xi * G + 0.25
            top = 11.0 + 4.0 * math.sqrt(max(0.0, 1 - ((x + 0.2) / 3.8) ** 2))
            vx.seg((x, s * 1.2, 10.8), (x, s * 1.2, top), 0.3, "bone")
        vx.seg((0.8, s * 1.0, 11.0), (3.0, s * 0.6, 4.8), 0.6, "bone")
        vx.seg((-1.0, s * 0.9, 11.0), (-3.6, s * 0.5, 7.0), 0.45, "bone")
    vx.seg((1.0, 0, 4.4), (5.0, 0, 4.4), 0.8, "bone_d")  # bota pubica


def _leg(vx, s, hip, knee, ankle, foot, toe_dx):
    y = s * 2.6
    vx.seg((hip[0], s * 1.8, hip[1]), (knee[0], y, knee[1]), 1.1, "bone", r1=0.95)
    vx.ball(hip[0], s * 1.8, hip[1], 1.2, "bone_d")
    vx.ball(knee[0], y, knee[1], 1.25, "bone_d")
    vx.seg((knee[0], y, knee[1]), (ankle[0], y, ankle[1]), 0.85, "bone", r1=0.65)
    vx.seg((knee[0], y + s * 0.8, knee[1] - 0.4), (ankle[0], y + s * 0.6, ankle[1] + 0.3), 0.35, "bone")
    vx.ball(ankle[0], y, ankle[1], 0.85, "bone_d")
    for oy in (-0.55, 0.0, 0.55):
        vx.seg((ankle[0], y + oy, ankle[1]), (foot[0], y + oy * 1.3, foot[1]), 0.42, "bone")
    for oy, ln in ((-1.0, 0.75), (0.0, 1.0), (1.0, 0.75)):
        tip = (foot[0] + toe_dx * ln, y + oy, 0.4)
        vx.seg((foot[0], y + oy * 0.6, foot[1]), tip, 0.45, "bone")
        vx.seg(tip, (tip[0] + 0.9, tip[1], 0.1), 0.3, "white", force=True)


def _arms(vx):
    for s in (-1, 1):
        vx.seg((6.4, s * 2.4, 13.0), (8.2, s * 2.8, 9.4), 0.45, "bone")
        vx.seg((8.4, s * 2.8, 9.4), (8.9, s * 2.7, 8.3), 0.3, "bone")
        vx.seg((8.9, s * 2.7, 8.3), (9.6, s * 2.6, 8.1), 0.25, "bone")
        for oy in (-0.2, 0.2):
            vx.seg((9.6, s * 2.6 + oy, 8.1), (10.1, s * 2.6 + oy, 7.8), 0.2, "white", force=True)


def _skull(vx):
    """Cranio grande e fundo (marca do T-Rex), boca aberta."""
    x0, x1 = 10.0, 19.5

    def wid(x):
        return 2.5 - 1.3 * min(1.0, max(0.0, (x - x0) / (x1 - x0)))

    xi = math.floor(x0 / G)
    while xi * G < x1:
        x = (xi + 0.5) * G
        u = min(1.0, max(0.0, (x - x0) / (x1 - x0)))
        top = 19.8 - 3.2 * u - (1.0 * (1 - u / 0.08) if u < 0.08 else 0.0)
        bot = 13.4 + 0.6 * u
        w = wid(x)
        z = bot
        while z < top:
            vx.seg((x, -w, z), (x, w, z), 0.25, "bone")
            z += G
        if 0.18 < u < 0.4:  # crista acima do olho
            vx.seg((x, -w + 0.3, top), (x, w - 0.3, top), 0.3, "bone_d")
        xi += 1
    for a, b, c, d in ((12.4, 13.3, 16.6, 17.6), (10.7, 11.6, 14.8, 16.4), (14.4, 16.2, 15.1, 16.3), (18.6, 19.2, 15.1, 15.6)):
        wi = wid(a) - 0.6
        vx.carve(a, b, -4.0, -wi, c, d)
        vx.carve(a, b, wi, 4.0, c, d)
        vx.carve(a, b, -wi - G, wi + G, c, d, key="iron")
    for k in range(16):  # mandibula profunda
        t = k / 15
        x = 10.3 + 8.9 * t
        ztop = 13.4 - 1.8 * t
        dep = 2.4 - 1.2 * t
        wj = 2.3 - 1.2 * t
        for s in (-1, 1):
            vx.seg((x, s * wj, ztop), (x, s * wj, ztop - dep), 0.35, "bone_d")
        if t > 0.85:
            vx.seg((x, -wj, ztop - dep * 0.5), (x, wj, ztop - dep * 0.5), 0.35, "bone_d")
        if k % 2 == 0 and 0.15 < t < 0.95:
            for s in (-1, 1):
                vx.seg((x, s * (wj - 0.15), ztop + 0.1), (x, s * (wj - 0.15), ztop + 0.8), 0.22, "white", force=True)
    for s in (-1, 1):
        vx.ball(10.5, s * 2.2, 13.2, 0.8, "bone_d")
    for k in range(13):  # dentes superiores grandes e irregulares
        x = 11.8 + 0.6 * k
        u = (x - x0) / (x1 - x0)
        w = wid(x) - 0.2
        ln = 1.3 if k % 3 != 1 else 0.7
        for s in (-1, 1):
            vx.seg((x, s * w, 13.4 + 0.6 * u), (x, s * w, 13.4 + 0.6 * u - ln), 0.22, "white", force=True)


def _supports(vx):
    for x, ztop in ((4.5, 6.6), (-9.0, 11.6), (9.6, 13.4)):
        z = 0.1
        while z < ztop:
            vx.put(x, 0.1, z, "iron", force=True)
            z += G


def _connect_islands(v):
    """Liga cada ilha solta de voxels a ilha principal com um caminho de 1 voxel (zero pecas flutuando)."""
    def components():
        seen, comps = set(), []
        for c in v:
            if c in seen:
                continue
            stack, comp = [c], []
            seen.add(c)
            while stack:
                e = stack.pop()
                comp.append(e)
                for d in DIRS:
                    f = (e[0] + d[0], e[1] + d[1], e[2] + d[2])
                    if f in v and f not in seen:
                        seen.add(f)
                        stack.append(f)
            comps.append(comp)
        return sorted(comps, key=len, reverse=True)

    for _ in range(50):
        comps = components()
        if len(comps) <= 1:
            return
        main, small = comps[0], comps[-1]
        a, b = min(((x, y) for x in small for y in main),
                   key=lambda ab: sum(abs(ab[0][q] - ab[1][q]) for q in range(3)))
        key = v[a]
        cur = list(a)
        for q in range(3):
            step = 1 if b[q] > cur[q] else -1
            while cur[q] != b[q]:
                cur[q] += step
                if tuple(cur) not in v:
                    v[tuple(cur)] = key


def _fix_manifold(v, max_iter=8):
    def adj(a, b):
        return sum(abs(a[q] - b[q]) for q in range(3)) == 1

    def comps(cells):
        cells, out = list(cells), []
        seen = set()
        for c in cells:
            if c in seen:
                continue
            stack, comp = [c], set()
            while stack:
                e = stack.pop()
                if e in seen:
                    continue
                seen.add(e)
                comp.add(e)
                stack.extend(f for f in cells if f not in seen and adj(e, f))
            out.append(comp)
        return out

    for _ in range(max_iter):
        changed = 0
        blocks = {(i + a, j + b, k + c) for (i, j, k) in v for a in (0, -1) for b in (0, -1) for c in (0, -1)}
        for bi, bj, bk in blocks:
            cells = [(bi + a, bj + b, bk + c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
            filled = [c for c in cells if c in v]
            empty = [c for c in cells if c not in v]
            if len(filled) < 2 or not empty:
                continue
            fc = comps(filled)
            if len(fc) > 1:
                best = max(empty, key=lambda e: sum(1 for comp in fc if any(adj(e, f) for f in comp)))
                v[best] = v[next(f for f in filled if adj(best, f))]
                changed += 1
                continue
            ec = comps(empty)
            if len(ec) > 1:
                for e in min(ec, key=len):
                    v[e] = v[next(f for f in filled if adj(e, f))] if any(adj(e, f) for f in filled) else v[filled[0]]
                changed += 1
        if not changed:
            return


def build_trex(scale, cx, cy, cz):
    """Retorna (bmesh, chaves de material na ordem dos indices, n de voxels)."""
    vx = Vox()
    _column(vx)
    _ribs(vx)
    _pelvis(vx)
    _leg(vx, 1, (0.4, 11.0), (3.0, 6.2), (1.0, 2.3), (2.2, 0.6), 3.0)
    _leg(vx, -1, (0.4, 11.0), (0.8, 6.0), (-2.6, 2.7), (-1.5, 0.6), 3.0)
    _arms(vx)
    _skull(vx)
    _supports(vx)
    v = vx.v
    _connect_islands(v)
    _fix_manifold(v)
    _connect_islands(v)

    keys = sorted({k for k in v.values()})
    bm = bmesh.new()
    verts = {}

    def vert(i, j, k):
        if (i, j, k) not in verts:
            verts[(i, j, k)] = bm.verts.new(((cx + i * G) * scale, (cy + j * G) * scale, (cz + k * G) * scale))
        return verts[(i, j, k)]

    quad = {
        (1, 0, 0): ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
        (-1, 0, 0): ((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)),
        (0, 1, 0): ((0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)),
        (0, -1, 0): ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)),
        (0, 0, 1): ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)),
        (0, 0, -1): ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
    }
    for (i, j, k), key in v.items():
        for d in DIRS:
            if (i + d[0], j + d[1], k + d[2]) not in v:
                f = bm.faces.new([vert(i + a, j + b, k + c) for a, b, c in quad[d]])
                f.material_index = keys.index(key)
    bm.faces.ensure_lookup_table()
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, use_dissolve_boundaries=False,
                             verts=bm.verts[:], edges=bm.edges[:], delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    return bm, keys, len(v)
