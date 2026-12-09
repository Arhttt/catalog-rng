"""Caminhos organicos de calcamento (voxel) para o Mapa V2.

Estilo da calcada do Cafe: pedras de 2x2 celulas (4x4 studs) em cinza-pedra/concreto, com frestas
de rejunte. A paginacao nao e reta: amarracao desencontrada que gira 90 graus em manchas de ruido,
pedras partidas ao meio ao acaso e alturas levemente diferentes por pedra.

Grade alinhada ao mundo (blocos de CELL studs) rasterizada ao longo de uma curva suave:
largura com ruido, borda irregular com falhas, blocos soltos fora da borda, manchas de
cor (cascalho bege / pedra cinza / musgo), pedrinhas por cima e tufos de grama na borda.
Tudo fica conectado (blocos se sobrepoem 0.05; ilhas soltas ganham uma barra enterrada)
para passar no qa_check (zero floating / z-fighting).
"""

import math
import random

import bmesh
import bpy
import mathutils

CELL = 2.0
PAL = {
    "gravel_tan": ("A8927C", 0.93),
    "gravel_l": ("BFAE9A", 0.92),
    "gravel_grey": ("8D9095", 0.9),
    "gravel_dk": ("74757B", 0.92),
    "gravel_moss": ("7A8571", 0.94),
    "pebble": ("C4AB9B", 0.85),
    "grass_a": ("7FAE3A", 0.8),
    "grass_b": ("9DC24B", 0.8),
    "paver_a": ("8E8A84", 0.88),  # = gb_stone1 da calcada do cafe
    "paver_b": ("A19C93", 0.86),  # = gb_conc2
    "paver_c": ("B3AEA5", 0.85),  # = gb_conc
    "paver_d": ("77736D", 0.9),  # = gb_stone2
    "paver_moss": ("7E8A72", 0.92),
    "mortar": ("5E5A54", 0.95),
}
KEYS = list(PAL)


def materials(kit):
    ng = bpy.data.node_groups.get("NG_StudBump1x1")
    out = []
    for k in KEYS:
        m = kit.get_or_create_material("M_LM_" + k, PAL[k][0], roughness=PAL[k][1], stud_ng=ng if k.startswith(("gravel", "paver")) else None)
        rgb = kit._srgb_hex_to_linear(PAL[k][0])  # mantem a cor em dia se a paleta mudar
        m.diffuse_color = (*rgb, 1.0)
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None:
            bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        out.append(m)
    return out


def _h(i, j, s=0):
    n = ((i * 73856093) ^ (j * 19349663) ^ (s * 83492791)) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def _noise(x, y, s):
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _h(i, j, s), _h(i + 1, j, s), _h(i, j + 1, s), _h(i + 1, j + 1, s)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy


def centre(i, j):
    return (i + 0.5) * CELL, (j + 0.5) * CELL


def _color(i, j, seed):
    n = _noise(i / 4.5, j / 4.5, seed) * 0.75 + _noise(i / 1.7, j / 1.7, seed + 7) * 0.25
    r = _h(i, j, seed + 99)
    if r < 0.10:
        return KEYS.index("gravel_dk")
    if n < 0.34:
        return KEYS.index("gravel_grey")
    if n > 0.76:
        return KEYS.index("gravel_moss")
    return KEYS.index("gravel_l" if r > 0.62 else "gravel_tan")


def _paver(i, j, seed):
    """Id da pedra que contem a celula: amarracao desencontrada 2x2, girada 90 graus em manchas de ruido,
    com parte das pedras partidas ao meio (1x2)."""
    rot = _noise(i / 9.0, j / 9.0, seed + 21) > 0.58
    a, b = (j, i) if rot else (i, j)
    rb = b // 2
    off = rb % 2
    ra = (a + off) // 2
    half = (a + off) % 2 if _h(ra, rb, seed + 11 + rot) < 0.3 else 0
    return (rot, ra, rb, half)


def _paver_color(pid, seed):
    r = _h(pid[1] * 7 + pid[3], pid[2] * 5 + pid[0], seed + 13)
    if r < 0.45:
        return KEYS.index("paver_a")
    if r < 0.8:
        return KEYS.index("paver_b")
    if r < 0.9:
        return KEYS.index("paver_c")
    if r < 0.97:
        return KEYS.index("paver_d")
    return KEYS.index("paver_moss")


def _uniq(used, kind, v, sign):
    """Expande v para fora (sign) em passos de 3 mm ate nao repetir um plano ja usado (folhas de grama)."""
    while (kind, round(v / 0.003)) in used or (kind, round(v / 0.003) - 1) in used or (kind, round(v / 0.003) + 1) in used:
        v += 0.003 * sign
    used.add((kind, round(v / 0.003)))
    return v


def _box(bm, x0, x1, y0, y1, z0, z1, idx):
    vs = [bm.verts.new((x, y, z)) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        bm.faces.new([vs[k] for k in f]).material_index = idx


def _curve(a, b, bend, n=60):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    c = ((a[0] + b[0]) / 2 - dy * bend, (a[1] + b[1]) / 2 + dx * bend)
    pts = []
    for k in range(n + 1):
        t = k / n
        u = 1 - t
        pts.append((u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]))
    return pts, length


def _nearest(px, py, pts):
    best, bs, acc = 1e9, 0.0, 0.0
    for k in range(len(pts) - 1):
        ax, ay = pts[k]
        bx, by = pts[k + 1]
        dx, dy = bx - ax, by - ay
        seg = math.hypot(dx, dy) or 1e-6
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (seg * seg)))
        d = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
        if d < best:
            best, bs = d, acc + t * seg
        acc += seg
    return best, bs


def path_cells(start, end, seed, owned, half_w=5.8):
    """Celulas (i,j) de um caminho curvo de start ate end (end ja dentro da praca)."""
    rng = random.Random(seed)
    pts, _ = _curve(start, end, rng.uniform(-0.13, 0.13))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    pad = half_w + 7
    cells = set()
    for i in range(math.floor((min(xs) - pad) / CELL), math.ceil((max(xs) + pad) / CELL)):
        for j in range(math.floor((min(ys) - pad) / CELL), math.ceil((max(ys) + pad) / CELL)):
            if (i, j) in owned:
                continue
            cx, cy = centre(i, j)
            d, s = _nearest(cx, cy, pts)
            w = half_w + 1.6 * (_noise(s / 14.0, 0.5, seed) - 0.5) * 2
            edge = d + (_h(i, j, seed + 1) - 0.5) * 2.2
            if edge < w:
                if edge > w - 1.8 and _h(i, j, seed + 2) < 0.16:
                    continue  # falha na borda (grama aparecendo)
                cells.add((i, j))
            elif w + 1.0 < d < w + 4.5 and _h(i, j, seed + 3) < 0.07:
                cells.add((i, j))  # bloco solto fora do caminho
    return cells


def plaza_cells(fc, r_in, r_out, seed):
    cells = set()
    n = int((r_out + 4) / CELL) + 2
    ci, cj = math.floor(fc[0] / CELL), math.floor(fc[1] / CELL)
    for i in range(ci - n, ci + n + 1):
        for j in range(cj - n, cj + n + 1):
            cx, cy = centre(i, j)
            r = math.hypot(cx - fc[0], cy - fc[1])
            if r < r_in:
                continue
            a = math.atan2(cy - fc[1], cx - fc[0])
            ro = r_out + 2.4 * (_noise(a * 2.2 + 10, 0.3, seed) - 0.5) * 2 + (_h(i, j, seed + 1) - 0.5) * 2.0
            if r < ro:
                if r > ro - 1.8 and _h(i, j, seed + 2) < 0.14:
                    continue
                cells.add((i, j))
            elif r < ro + 3.5 and _h(i, j, seed + 3) < 0.07:
                cells.add((i, j))
    return cells


def _components(cells):
    left, comps = set(cells), []
    while left:
        stack = [left.pop()]
        comp = set(stack)
        while stack:
            i, j = stack.pop()
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    q = (i + di, j + dj)
                    if q in left:
                        left.remove(q)
                        comp.add(q)
                        stack.append(q)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    return comps


def build(col, kit, name, cells, ground, all_cells, seed, tuft=0.22):
    """Gera o objeto: blocos + pedrinhas + grama + barras enterradas ligando ilhas."""
    rng = random.Random(seed)
    z = {}
    for c in cells:
        g = ground(*centre(*c))
        if g is not None and g > 5.0:
            z[c] = g
    comps = _components(set(z))
    if not comps:
        return None
    main = comps[0]
    keep = set(main)
    bars = []
    for k, comp in enumerate(comps[1:]):
        a = next(iter(comp))
        b = min(main, key=lambda m: (m[0] - a[0]) ** 2 + (m[1] - a[1]) ** 2)
        corner = (b[0], a[1])
        if abs(z[a] - z[b]) > 0.05 or (corner in z and abs(z[corner] - z[a]) > 0.05) or (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 > 16:
            continue  # sem como ligar no mesmo nivel: descarta o bloco solto
        keep |= comp
        bars.append((a, corner, b, z[a] - 1.4 - 0.011 * k))
    bm = bmesh.new()
    used = set()
    for (i, j) in keep:  # reserva os planos laterais dos blocos antes de espalhar a grama
        cx, cy = centre(i, j)
        hb = CELL / 2 + 0.02 + 0.004 * ((i % 3) * 3 + j % 3)
        for kind, v in ((0, cx - hb), (1, cx + hb), (2, cy - hb), (3, cy + hb)):
            used.add((kind, round(v / 0.003)))
    for (i, j) in keep:
        cx, cy = centre(i, j)
        v = (i % 3) * 3 + j % 3  # unico na vizinhanca 3x3
        pid = _paver(i, j, seed)
        lift = (0.0, 0.03, 0.06)[int(_h(pid[1] * 3 + pid[3], pid[2] * 3 + pid[0], seed + 17) * 2.999)]
        top = z[(i, j)] + 0.12 + lift + 0.006 * v
        hb = CELL / 2 + 0.02 + 0.004 * v  # laterais tambem unicas por vizinho (sem faixas coplanares)
        # base de rejunte (continua entre vizinhos: o caminho segue uma peca so) + pedra recuada nas juntas
        base = top - lift - 0.17
        _box(bm, cx - hb, cx + hb, cy - hb, cy + hb, top - 2.6 - 0.012 * v, base, KEYS.index("mortar"))
        g = 0.08 + 0.003 * v
        ins = [g if _paver(i + di, j + dj, seed) != pid or (i + di, j + dj) not in keep else -0.02 - 0.004 * v
               for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1))]
        _box(bm, cx - CELL / 2 + ins[0], cx + CELL / 2 - ins[1], cy - CELL / 2 + ins[2], cy + CELL / 2 - ins[3],
             base - 0.05, top, _paver_color(pid, seed))
        # pedrinha solta por cima
        if _h(i, j, seed + 5) < 0.06:
            ox, oy = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)
            sx, sy = rng.uniform(0.28, 0.45), rng.uniform(0.2, 0.32)
            if rng.random() < 0.5:
                sx, sy = sy, sx
            _box(bm, cx + ox - sx, cx + ox + sx, cy + oy - sy, cy + oy + sy, top - 0.05, top + rng.uniform(0.2, 0.3),
                 KEYS.index("pebble"))
        # tufos de grama na borda que da para a grama
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (i + di, j + dj) in all_cells or _h(i * 3 + di, j * 3 + dj, seed + 6) > tuft:
                continue
            ex, ey = cx + di * CELL / 2, cy + dj * CELL / 2
            for _b in range(rng.randint(3, 6)):
                u = rng.uniform(-0.85, 0.85)
                bx, by = (ex, ey + u) if di else (ex + u, ey)
                t = rng.uniform(0.08, 0.13)
                off = rng.uniform(-0.1, t - 0.01)  # sempre encosta no bloco (sem ilha solta)
                bx += di * off
                by += dj * off
                hgt = rng.uniform(0.9, 2.3)
                x0, x1 = _uniq(used, 0, bx - t, -1), _uniq(used, 1, bx + t, 1)
                y0, y1 = _uniq(used, 2, by - t, -1), _uniq(used, 3, by + t, 1)
                z0 = _uniq(used, 4, z[(i, j)] - 0.4 - rng.uniform(0.0, 0.4), -1)
                _box(bm, x0, x1, y0, y1, z0, _uniq(used, 5, z[(i, j)] + hgt, 1),
                     KEYS.index("grass_a" if rng.random() < 0.55 else "grass_b"))
    for a, corner, b, zb in bars:
        for n, (p, q) in enumerate(((a, corner), (corner, b))):
            if p == q:
                continue
            (px, py), (qx, qy) = centre(*p), centre(*q)
            w, dz = 0.2 + 0.05 * n, 0.05 * n  # o "L" nao repete planos na junta
            _box(bm, min(px, qx) - w, max(px, qx) + w, min(py, qy) - w, max(py, qy) + w, zb + dz, zb + 0.3 + dz,
                 KEYS.index("mortar"))
    return kit.finalize_bmesh_object(col, name, bm, materials(kit))
