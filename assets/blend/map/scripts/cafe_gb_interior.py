"""Interior do Cafe Grao & Brasa (piso, paredes, balcao, assentos, decoracao, escada, luminarias).

Sala interna x -19..19, y 1..31, piso FZ=1.2, forro CZ=15.2. Helpers geometricos vem de cafe_grao_brasa (G).
Planta: balcao em L ao fundo-direita (frente do lado longo em y=20.5, retorno com frente em x=13),
escada nos fundos-esquerda subindo para -x (x -19..-1, y 27.5..31), booth na parede direita,
balcao de janela na vitrine esquerda, mesa comunitaria e canto de leitura a esquerda.
"""

import math

G = None
FZ = CZ = 0.0

CHECK = ((1.3, 19.0, 19.5, 31.0), (12.3, 19.0, 12.5, 19.5))  # ladrilho hidraulico
STAIR = (-19.0, -1.0, 27.5, 31.0)


def build(c):
    global G, FZ, CZ
    import cafe_grao_brasa as g
    G, FZ, CZ = g, g.FZ, g.CZ
    floors(c)
    walls(c)
    ceiling(c)
    counter(c)
    back_bar(c)
    menu_board(c)
    seating(c)
    decor(c)
    stairs(c)
    fixtures(c)


# ============================================================================= utilitarios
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


def bistro_chair(p, x, y, face, z=None, seat="gb_wood_l", frame="gb_wood_d"):
    """Cadeira bistro (assento 2 studs, encosto curvo escalonado do lado `face`)."""
    z = FZ if z is None else z
    lb = G.lb
    for a in (-0.55, 0.45):
        for b in (-0.55, 0.45):
            lb(p, frame, x, y, face, a, a + 0.12, b, b + 0.12, z, z + 1.85)
    lb(p, frame, x, y, face, -0.6, 0.6, -0.6, 0.6, z + 0.7, z + 0.8)
    lb(p, seat, x, y, face, -0.75, 0.75, -0.55, 0.55, z + 1.8, z + 2.0)
    lb(p, seat, x, y, face, -0.55, 0.55, -0.75, 0.75, z + 1.8, z + 2.0)
    lb(p, frame, x, y, face, -0.8, 0.8, -0.6, 0.6, z + 1.75, z + 1.85)
    lb(p, frame, x, y, face, -0.6, -0.45, 0.45, 0.65, z + 1.9, z + 4.1)
    lb(p, frame, x, y, face, 0.45, 0.6, 0.45, 0.65, z + 1.9, z + 4.1)
    lb(p, frame, x, y, face, -0.65, 0.65, 0.5, 0.72, z + 3.75, z + 4.15)
    lb(p, frame, x, y, face, -0.5, 0.5, 0.42, 0.6, z + 3.8, z + 4.05)
    lb(p, frame, x, y, face, -0.55, 0.55, 0.5, 0.65, z + 2.85, z + 3.0)
    lb(p, frame, x, y, face, -0.06, 0.06, 0.52, 0.62, z + 2.0, z + 3.8)


def high_stool(p, x, y, z=None, seat="gb_olive", h=2.6):
    z = FZ if z is None else z
    G.disc(p, "gb_black", x, y, 0.75, z, z + 0.18)
    G.bx(p, "gb_black", x - 0.13, x + 0.13, y - 0.13, y + 0.13, z + 0.1, z + h - 0.15)
    G.disc(p, "gb_brass", x, y, 0.55, z + 0.9, z + 1.0)
    G.disc(p, "gb_black", x, y, 0.4, z + h - 0.3, z + h - 0.15)
    G.disc(p, seat, x, y, 0.72, z + h - 0.2, z + h + 0.15)
    G.disc(p, "gb_olive_d" if seat == "gb_olive" else "gb_wood_d", x, y, 0.62, z + h + 0.1, z + h + 0.2)


def banqueta(p, x, y, z=None, seat="gb_wood_d2"):
    z = FZ if z is None else z
    for dx in (-0.5, 0.38):
        for dy in (-0.5, 0.38):
            G.bx(p, "gb_black", x + dx, x + dx + 0.12, y + dy, y + dy + 0.12, z, z + 1.85)
    G.bx(p, "gb_black", x - 0.55, x + 0.55, y - 0.55, y + 0.55, z + 0.55, z + 0.65)
    G.bx(p, seat, x - 0.65, x + 0.65, y - 0.65, y + 0.65, z + 1.8, z + 2.02)
    G.bx(p, "gb_wood_d", x - 0.55, x + 0.55, y - 0.55, y + 0.55, z + 1.7, z + 1.82)


def round_table(p, x, y, z=None, top="gb_marble", r=1.25, h=3.0):
    z = FZ if z is None else z
    G.bx(p, "gb_black", x - 0.9, x + 0.9, y - 0.14, y + 0.14, z, z + 0.15)
    G.bx(p, "gb_black", x - 0.14, x + 0.14, y - 0.9, y + 0.9, z, z + 0.15)
    G.bx(p, "gb_black", x - 0.15, x + 0.15, y - 0.15, y + 0.15, z + 0.1, z + h - 0.2)
    G.disc(p, "gb_black", x, y, 0.45, z + h - 0.35, z + h - 0.2)
    G.disc(p, "gb_black", x, y, r - 0.08, z + h - 0.25, z + h - 0.15)
    G.disc(p, top, x, y, r, z + h - 0.2, z + h)


def cup_set(p, x, y, z, coffee=True):
    G.bx(p, "gb_cream", x - 0.32, x + 0.32, y - 0.32, y + 0.32, z, z + 0.06, j=0.01)
    G.bx(p, "gb_cream", x - 0.18, x + 0.18, y - 0.18, y + 0.18, z + 0.04, z + 0.36, j=0.01)
    G.bx(p, "gb_cream", x + 0.17, x + 0.3, y - 0.05, y + 0.05, z + 0.12, z + 0.28, j=0.01)
    if coffee:
        G.bx(p, "gb_bean", x - 0.13, x + 0.13, y - 0.13, y + 0.13, z + 0.3, z + 0.38, j=0.01)


def plate(p, x, y, z, food="gb_pastry"):
    G.disc(p, "gb_cream", x, y, 0.42, z, z + 0.06, j=0.01)
    if food:
        G.bx(p, food, x - 0.22, x + 0.18, y - 0.1, y + 0.12, z + 0.04, z + 0.22, j=0.01)
        G.bx(p, food, x - 0.3, x - 0.12, y - 0.2, y + 0.02, z + 0.04, z + 0.16, j=0.01)


def plant_pot(c, p, x, y, z, r=0.6, h=1.0, kind="bush", pot="gb_brick3"):
    G.bx(p, pot, x - r, x + r, y - r, y + r, z, z + h)
    G.bx(p, "gb_brick1" if pot == "gb_brick3" else "gb_wood_d", x - r - 0.08, x + r + 0.08, y - r - 0.08, y + r + 0.08,
         z + h - 0.2, z + h + 0.05)
    G.bx(p, "gb_soil", x - r + 0.1, x + r - 0.1, y - r + 0.1, y + r - 0.1, z + h - 0.15, z + h + 0.1, j=0.01)
    zt = z + h
    rng = c.rng
    if kind == "cactus":
        G.bx(p, "gb_leaf1", x - 0.22, x + 0.22, y - 0.22, y + 0.22, zt, zt + 1.4, j=0.01)
        G.bx(p, "gb_leaf1", x + 0.15, x + 0.5, y - 0.12, y + 0.12, zt + 0.6, zt + 0.8, j=0.01)
        G.bx(p, "gb_leaf1", x + 0.35, x + 0.55, y - 0.12, y + 0.12, zt + 0.6, zt + 1.15, j=0.01)
        G.bx(p, "gb_fl_red", x - 0.1, x + 0.1, y - 0.1, y + 0.1, zt + 1.35, zt + 1.55, j=0.01)
    elif kind == "succulent":
        for k in range(4):
            dx, dy = ((0.2, 0), (-0.2, 0), (0, 0.2), (0, -0.2))[k]
            G.bx(p, "gb_leaf2", x + dx - 0.18, x + dx + 0.18, y + dy - 0.18, y + dy + 0.18, zt, zt + 0.3, j=0.01)
        G.bx(p, "gb_leaf1", x - 0.12, x + 0.12, y - 0.12, y + 0.12, zt + 0.2, zt + 0.45, j=0.01)
    else:
        for k in range(5):
            w = r * rng.uniform(0.7, 1.2)
            G.bx(p, G.LEAVES[k % 3], x - w + rng.uniform(-0.2, 0.2), x + w, y - w, y + w + rng.uniform(-0.2, 0.2),
                 zt + k * r * 0.45, zt + k * r * 0.45 + r * 0.8)


def picture(c, p, face, fp, u0, u1, z0, z1, art):
    """Quadro com moldura e 'pintura' voxel simples."""
    G.fb(p, "gb_wood_d" if art != "cup" else "gb_brass", face, fp, u0, u1, -0.06, 0.18, z0, z1, j=0.015)
    G.fb(p, "gb_cream", face, fp, u0 + 0.2, u1 - 0.2, 0.1, 0.22, z0 + 0.2, z1 - 0.2, j=0.01)
    w, h = u1 - u0 - 0.4, z1 - z0 - 0.4
    a0, b0 = u0 + 0.2, z0 + 0.2
    sgn = 1 if face in ("-y", "+x") else -1

    def blk(k, fa, fb_, ga, gb):
        ua, ub = a0 + w * fa, a0 + w * fb_
        if sgn < 0:
            ua, ub = u1 - 0.2 - w * fb_, u1 - 0.2 - w * fa
        G.fb(p, k, face, fp, ua, ub, 0.18, 0.27, b0 + h * ga, b0 + h * gb, j=0.01)

    if art == "hills":
        blk("gb_paper3", 0.0, 1.0, 0.45, 1.0)
        blk("gb_leaf2", 0.0, 1.0, 0.0, 0.35)
        blk("gb_leaf1", 0.0, 0.55, 0.3, 0.55)
        blk("gb_leaf3", 0.45, 1.0, 0.25, 0.45)
        blk("gb_mustard", 0.7, 0.85, 0.72, 0.88)
        for f in (0.15, 0.3, 0.6, 0.8):
            blk("gb_fl_red", f, f + 0.05, 0.12, 0.18)
    elif art == "cup":
        blk("gb_olive", 0.0, 1.0, 0.0, 1.0)
        blk("gb_cream", 0.25, 0.7, 0.2, 0.6)
        blk("gb_cream", 0.7, 0.82, 0.3, 0.5)
        blk("gb_bean", 0.3, 0.65, 0.52, 0.6)
        for f in (0.35, 0.47, 0.58):
            blk("gb_steam", f, f + 0.05, 0.66, 0.9)
    elif art == "bean":
        blk("gb_mustard", 0.0, 1.0, 0.0, 1.0)
        blk("gb_bean", 0.3, 0.7, 0.2, 0.8)
        blk("gb_cake_c", 0.47, 0.53, 0.25, 0.75)
    else:  # cafezal
        blk("gb_cream2", 0.0, 1.0, 0.0, 1.0)
        for f in (0.1, 0.4, 0.7):
            blk("gb_leaf1", f, f + 0.2, 0.15, 0.75)
            blk("gb_fl_red", f + 0.05, f + 0.1, 0.4, 0.48)
            blk("gb_fl_red", f + 0.12, f + 0.17, 0.55, 0.62)
        blk("gb_soil", 0.0, 1.0, 0.0, 0.12)


def books_row(c, p, axis, a0, a1, n0, n1, zb, lh):
    rng = c.rng
    cols = ("gb_olive", "gb_brick1", "gb_brass", "gb_cream", "gb_blue", "gb_mustard", "gb_wood_d2", "gb_red",
            "gb_leaf3", "gb_paper3")
    a = a0
    while a < a1 - 0.3:
        if rng.random() < 0.07:
            a += 0.5
            continue
        w = rng.choice((0.25, 0.3, 0.35, 0.4))
        b = min(a + w, a1)
        hh = lh * rng.uniform(0.6, 0.92)
        if axis == "y":
            G.bx(p, rng.choice(cols), n0, n1, a, b, zb, zb + hh, j=0.01)
        else:
            G.bx(p, rng.choice(cols), a, b, n0, n1, zb, zb + hh, j=0.01)
        a = b + 0.03


# ============================================================================= piso
def floors(c):
    p, rng = c.p["Estrutura_Piso"], c.rng
    room = (-19.0, 19.0, 1.0, 31.0)
    holes = list(CHECK) + [STAIR]
    u = 0.5
    ox, oy = -19.0, 1.0
    for k in range(-140, 160):
        for m in range(-40, 40):
            for (i0, i1, j0, j1) in ((k + 4 * m, k + 4 * m + 4, k - 4 * m, k - 4 * m + 1),
                                     (k + 4 * m + 4, k + 4 * m + 5, k - 4 * m - 3, k - 4 * m + 1)):
                x0, x1, y0, y1 = ox + i0 * u + 0.03, ox + i1 * u - 0.03, oy + j0 * u + 0.03, oy + j1 * u - 0.03
                if x1 <= room[0] or x0 >= room[1] or y1 <= room[2] or y0 >= room[3]:
                    continue
                x0, x1, y0, y1 = max(x0, room[0]), min(x1, room[1]), max(y0, room[2]), min(y1, room[3])
                key = "gb_wood_l" if rng.random() < 0.55 else "gb_wood_l2"
                for a0, a1, b0, b1 in rect_minus(x0, x1, y0, y1, holes, g=0.03):
                    if a1 - a0 >= 0.18 and b1 - b0 >= 0.18:
                        G.ex(p, key, a0, a1, b0, b1, 0.97, FZ)
    # ladrilho hidraulico xadrez preto/creme (grade alinhada em x=1.3, y=12.5)
    hidden = [(2.1, 12.9, 20.6, 22.9), (13.1, 15.4, 13.1, 22.9), (1.5, 17.3, 29.1, 30.9)]
    for (a0, a1, b0, b1) in CHECK:
        i = 0
        x = 1.3 + math.floor((a0 - 1.3) + 1e-6)
        while x < a1 - 0.05:
            y = 12.5 + math.floor((b0 - 12.5) + 1e-6)
            while y < b1 - 0.05:
                xa, xb, ya, yb = max(x, a0) + 0.03, min(x + 1, a1) - 0.03, max(y, b0) + 0.03, min(y + 1, b1) - 0.03
                if xb - xa > 0.2 and yb - ya > 0.2 and not any(h[0] <= xa and xb <= h[1] and h[2] <= ya and yb <= h[3]
                                                               for h in hidden):
                    par = (round(x - 1.3) + round(y - 12.5)) % 2
                    G.ex(p, "gb_black" if par else "gb_cream", xa, xb, ya, yb, 0.97, FZ)
                y += 1.0
            x += 1.0
            i += 1


# ============================================================================= paredes internas
def lambri(c, p, face, fp, u0, u1, skips):
    rng = c.rng
    zt0 = FZ + 4.0
    u = u0
    while u < u1 - 0.3:
        a, b = u + 0.05, min(u + 0.95, u1 - 0.02)
        zt, gone = zt0, False
        for s in skips:
            if s[1] > a and s[0] < b:
                if s[2] <= FZ + 0.3:
                    gone = True
                else:
                    zt = min(zt, s[2])
        if not gone and zt - FZ > 0.5 and b - a > 0.25:
            G.fb(p, "gb_wood_d" if rng.random() < 0.6 else "gb_wood_d2", face, fp, a, b, -0.06, 0.15, FZ - 0.05, zt,
                 exact=True)
        u += 1.0
    for a, b in G._sub([(u0, u1)], [(s[0], s[1]) for s in skips if s[2] < zt0 + 0.5]):
        if b - a > 0.3:
            G.fb(p, "gb_brass", face, fp, a, b, -0.06, 0.24, zt0, zt0 + 0.16, j=0.01)
            G.fb(p, "gb_wood_d", face, fp, a, b, -0.06, 0.32, zt0 + 0.14, zt0 + 0.34, j=0.01)
    for a, b in G._sub([(u0, u1)], [(s[0], s[1]) for s in skips if s[3] > 14.4]):
        if b - a > 0.3:  # cimalha (crown molding)
            G.fb(p, "gb_wood_d", face, fp, a, b, -0.06, 0.22, 14.6, 14.95, j=0.01)
            G.fb(p, "gb_wood_d2", face, fp, a, b, -0.06, 0.34, 14.9, CZ + 0.03, j=0.01)


def walls(c):
    p = c.p["Decoracao"]
    lambri(c, p, "+y", 1.0, -19.0, 19.0, [(-2.6, 2.6, FZ, 12.0), (-14.1, -5.9, 2.92, 11.1), (5.9, 14.1, 2.92, 11.1)])
    lambri(c, p, "-y", 31.0, -1.0, 19.0, [(1.3, 19.0, FZ, 4.6)])
    lambri(c, p, "+x", -19.0, 1.0, 31.0, [(6.9, 11.1, 3.92, 10.1), (22.3, 25.7, FZ, 9.0), (27.3, 31.0, FZ, 20.0),
                                          (13.3, 21.3, FZ, 9.4)])
    lambri(c, p, "-x", 19.0, 1.0, 31.0, [(4.9, 9.1, 5.5, 10.6), (25.8, 29.7, FZ, 8.5), (13.1, 16.5, FZ, 9.0)])
    # parede de destaque em tijolo aparente atras do balcao
    G.brick_face(c, p, "-y", 31.0, 1.3, 19.0, FZ + 4.35, 14.55, [(4.4, 13.6, 6.2, 14.9)], proud=0.15, ground=0)
    # peitoris internos das janelas
    for u0, u1 in ((-14, -6), (6, 14)):
        G.fb(p, "gb_wood_d2", "+y", 1.0, u0 - 0.2, u1 + 0.2, -0.3, 0.35, 2.92, 3.08, j=0.01)
    G.fb(p, "gb_wood_d2", "+x", -19.0, 6.8, 11.2, -0.3, 0.35, 3.92, 4.08, j=0.01)
    G.fb(p, "gb_wood_d2", "-x", 19.0, 4.8, 9.2, -0.3, 0.35, 5.42, 5.58, j=0.01)
    # batentes internos das portas
    for a, b in ((-2.6, -2.0), (2.0, 2.6)):
        G.fb(p, "gb_wood_d", "+y", 1.0, a, b, -0.06, 0.25, FZ, 11.2, j=0.01)
    G.fb(p, "gb_wood_d", "+y", 1.0, -2.6, 2.6, -0.06, 0.25, 11.0, 11.5, j=0.01)


def ceiling(c):
    p = c.p["Estrutura"]
    for y in (3.0, 9.0, 15.0, 21.0, 27.0):
        G.bx(p, "gb_wood_d", -19.05, 19.05, y - 0.45, y + 0.45, 14.0, CZ + 0.05, j=0.02)
        G.bx(p, "gb_wood_d2", -19.05, 19.05, y - 0.5, y + 0.5, CZ - 0.25, CZ + 0.04, j=0.02)
    # ripas finas do forro entre vigas (quebram o plano)
    y = 1.5
    while y < 30.5:
        if all(abs(y - yb) > 0.8 for yb in (3.0, 9.0, 15.0, 21.0, 27.0)):
            x0 = -10.3 if y > 27.4 else -19.0
            G.bx(p, "gb_cream2", x0, 19.0, y - 0.12, y + 0.12, CZ - 0.12, CZ + 0.03, j=0.01)
        y += 1.5
    # trilhos de iluminacao
    for x in (-8.0, 7.5):
        G.bx(p, "gb_black", x - 0.15, x + 0.15, 2.0, 26.0, 13.75, 14.03, j=0.01)


# ============================================================================= balcao
def counter(c):
    p = c.p["Balcao"]
    bx, fb = G.bx, G.fb
    # corpo do L
    bx(p, "gb_wood_d", 2.0, 13.0, 20.5, 23.0, FZ - 0.05, 4.5)
    bx(p, "gb_wood_d", 13.0, 15.5, 13.0, 23.0, FZ - 0.05, 4.5)
    bx(p, "gb_marble", 1.75, 13.05, 20.25, 23.1, 4.45, 4.75, j=0.02)
    bx(p, "gb_marble", 12.75, 15.6, 12.75, 23.1, 4.45, 4.75, j=0.02)
    for (x0, x1, y0, y1) in ((3.0, 4.6, 20.4, 20.5), (6.5, 7.2, 20.8, 21.6), (9.0, 11.6, 20.3, 20.42),
                             (13.0, 13.2, 15.0, 17.5), (14.2, 14.35, 13.5, 16.0), (12.85, 13.0, 19.0, 21.5)):
        bx(p, "gb_marble_v", x0, x1, y0, y1, 4.72, 4.78, j=0.01)  # veios
    # frente de ripas verticais + rodape de latao
    u = 2.05
    k = 0
    while u < 12.9:
        fb(p, "gb_wood_d2" if k % 2 else "gb_wood_l2", "-y", 20.5, u, u + 0.4, -0.06, 0.16, FZ + 0.45, 4.42, exact=True)
        u += 0.5
        k += 1
    u = 13.05
    while u < 20.0:
        fb(p, "gb_wood_d2" if k % 2 else "gb_wood_l2", "-x", 13.0, u, u + 0.4, -0.06, 0.16, FZ + 0.45, 4.42, exact=True)
        u += 0.5
        k += 1
    u = 13.05
    while u < 15.4:
        fb(p, "gb_wood_d2" if k % 2 else "gb_wood_l2", "-y", 13.0, u, u + 0.4, -0.06, 0.16, FZ + 0.45, 4.42, exact=True)
        u += 0.5
        k += 1
    fb(p, "gb_brass", "-y", 20.5, 1.95, 13.0, -0.06, 0.24, FZ - 0.02, FZ + 0.42, j=0.01)
    fb(p, "gb_brass", "-x", 13.0, 12.95, 20.5, -0.06, 0.24, FZ - 0.02, FZ + 0.42, j=0.01)
    fb(p, "gb_brass", "-y", 13.0, 13.0, 15.55, -0.06, 0.24, FZ - 0.02, FZ + 0.42, j=0.01)
    fb(p, "gb_brass", "-y", 20.5, 1.95, 13.0, -0.06, 0.2, 4.35, 4.47, j=0.01)
    # lado do barista: portas de geladeira inox, gavetas, prateleira de xicaras
    for x in (3.0, 5.2):
        bx(p, "gb_steel", x, x + 2.0, 22.95, 23.12, FZ + 0.3, 3.9, j=0.01)
        bx(p, "gb_black", x + 1.6, x + 1.75, 23.1, 23.3, FZ + 1.2, 3.4, j=0.01)
    for z in (FZ + 0.4, FZ + 1.5):
        bx(p, "gb_wood_d2", 7.5, 12.8, 22.95, 23.12, z, z + 0.95, j=0.01)
        bx(p, "gb_brass", 9.8, 10.4, 23.1, 23.25, z + 0.4, z + 0.55, j=0.01)
    bx(p, "gb_black", 11.8, 12.8, 22.9, 24.0, FZ + 2.6, FZ + 3.2, j=0.01)  # knock box
    espresso_machine(c, p, 7.6, 11.4, 21.5, 22.9, 4.75)
    grinder(c, p, 5.9, 22.3, 4.75)
    # xicaras empilhadas, copos, jarras de leite
    for sx, n in ((12.2, 4), (12.75, 3)):
        for k in range(n):
            bx(p, "gb_cream", sx - 0.24, sx + 0.24, 22.05, 22.5, 4.75 + k * 0.34, 4.75 + k * 0.34 + 0.3, j=0.01)
            bx(p, "gb_cream2", sx - 0.28, sx + 0.28, 22.0, 22.55, 4.75 + k * 0.34 + 0.26, 4.75 + k * 0.34 + 0.32, j=0.01)
    for k in range(3):
        bx(p, "gb_glass", 12.0 + k * 0.32, 12.28 + k * 0.32, 21.35, 21.7, 4.75, 5.3, j=0.01)
    for x in (4.2, 4.85):
        bx(p, "gb_steel", x - 0.22, x + 0.22, 22.4, 22.85, 4.75, 5.4, j=0.01)
        bx(p, "gb_steel", x - 0.08, x + 0.08, 22.3, 22.42, 5.2, 5.38, j=0.01)
        bx(p, "gb_steel", x - 0.06, x + 0.06, 22.85, 23.0, 4.9, 5.3, j=0.01)
    # retorno: caixa/tablet, maquininha, pote de gorjeta, vitrine refrigerada
    bx(p, "gb_black", 13.9, 14.3, 13.9, 14.3, 4.75, 5.3, j=0.01)
    bx(p, "gb_black", 13.6, 14.6, 13.6, 14.6, 5.25, 5.4, j=0.01)
    bx(p, "gb_screen", 13.55, 13.7, 13.5, 14.7, 5.35, 6.2, j=0.01)
    for k, zz in enumerate((5.55, 5.8)):
        bx(p, "gb_ui", 13.5, 13.58, 13.7 + k * 0.3, 14.2 + k * 0.2, zz, zz + 0.15, j=0.01)
    bx(p, "gb_black", 13.5, 13.9, 15.0, 15.35, 4.75, 4.95, j=0.01)
    bx(p, "gb_screen", 13.48, 13.55, 15.05, 15.3, 4.9, 5.05, j=0.01)
    bx(p, "gb_glass", 13.3, 13.85, 15.8, 16.35, 4.75, 5.55, j=0.01)
    bx(p, "gb_brass", 13.42, 13.75, 15.92, 16.22, 4.77, 4.95, j=0.01)
    bx(p, "gb_leaf2", 13.45, 13.7, 15.95, 16.15, 4.93, 5.05, j=0.01)
    bx(p, "gb_cream", 13.26, 13.3, 15.9, 16.25, 5.1, 5.35, j=0.01)
    pastry_case(c, p, 13.15, 15.45, 16.8, 22.6, 4.75)


def espresso_machine(c, p, x0, x1, y0, y1, z):
    bx, rng = G.bx, c.rng
    bx(p, "gb_steel", x0, x1, y0, y1, z, z + 2.15, j=0.01)
    bx(p, "gb_olive", x0 + 0.15, x1 - 0.15, y0 - 0.12, y0 + 0.05, z + 0.3, z + 1.9, j=0.01)
    bx(p, "gb_brass", x0 + 0.15, x1 - 0.15, y0 - 0.16, y0 + 0.02, z + 1.9, z + 2.05, j=0.01)
    G.text(p, "gb_brass", "-y", y0 - 0.12, (x0 + x1) / 2, z + 0.75, "CAFÉ", 0.13, -0.02, 0.05)
    bx(p, "gb_steel", x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, z + 2.1, z + 2.25, j=0.01)
    for k in range(5):  # rail de aquecer xicaras + xicaras
        if k < 4:
            bx(p, "gb_cream", x0 + 0.35 + k * 0.85, x0 + 0.75 + k * 0.85, y0 + 0.35, y0 + 0.75, z + 2.22, z + 2.55, j=0.01)
    bx(p, "gb_steel", x0 + 0.1, x1 - 0.1, y1 - 0.08, y1 + 0.02, z + 2.2, z + 2.6, j=0.01)
    for gx in (x0 + 1.0, x1 - 1.0):
        bx(p, "gb_steel", gx - 0.35, gx + 0.35, y1 - 0.05, y1 + 0.45, z + 1.1, z + 1.55, j=0.01)  # grupo
        bx(p, "gb_steel", gx - 0.3, gx + 0.3, y1 + 0.05, y1 + 0.5, z + 0.82, z + 1.12, j=0.01)  # porta-filtro
        bx(p, "gb_black", gx - 0.1, gx + 0.1, y1 + 0.45, y1 + 1.35, z + 0.88, z + 1.05, j=0.01)
        bx(p, "gb_black", gx - 0.25, gx + 0.25, y1 - 0.05, y1 + 0.3, z + 1.62, z + 1.78, j=0.01)
    for gx in (x0 + 1.4, x1 - 1.4):  # manometros
        bx(p, "gb_brass", gx - 0.28, gx + 0.28, y1 - 0.05, y1 + 0.1, z + 1.65, z + 2.05, j=0.01)
        bx(p, "gb_cream", gx - 0.2, gx + 0.2, y1 + 0.05, y1 + 0.14, z + 1.72, z + 1.98, j=0.01)
        bx(p, "gb_black", gx - 0.02, gx + 0.15, y1 + 0.12, y1 + 0.16, z + 1.84, z + 1.88, j=0.01)
    for sx in (x0 - 0.12, x1 + 0.12):  # vaporizadores
        bx(p, "gb_steel", sx - 0.06, sx + 0.06, y1 - 0.2, y1 - 0.08, z + 0.5, z + 1.7, j=0.01)
        bx(p, "gb_black", sx - 0.12, sx + 0.12, y1 - 0.3, y1, z + 1.65, z + 1.95, j=0.01)
    bx(p, "gb_steel", x0 + 0.2, x1 - 0.2, y1 + 0.02, y1 + 0.75, z, z + 0.2, j=0.01)  # bandeja
    for k in range(6):
        bx(p, "gb_black", x0 + 0.35 + k * 0.55, x0 + 0.55 + k * 0.55, y1 + 0.1, y1 + 0.68, z + 0.18, z + 0.24, j=0.01)
    bx(p, "gb_cream", x0 + 0.8, x0 + 1.2, y1 + 0.2, y1 + 0.55, z + 0.22, z + 0.5, j=0.01)
    _ = rng


def grinder(c, p, x, y, z):
    bx = G.bx
    bx(p, "gb_black", x - 0.6, x + 0.6, y - 0.55, y + 0.55, z, z + 0.2, j=0.01)
    bx(p, "gb_black", x - 0.45, x + 0.45, y - 0.4, y + 0.45, z + 0.15, z + 1.9, j=0.01)
    bx(p, "gb_steel", x - 0.35, x + 0.35, y - 0.48, y - 0.38, z + 0.5, z + 1.6, j=0.01)
    bx(p, "gb_steel", x - 0.15, x + 0.15, y + 0.4, y + 0.75, z + 0.9, z + 1.1, j=0.01)
    bx(p, "gb_glass", x - 0.35, x + 0.35, y - 0.3, y + 0.35, z + 1.85, z + 2.3, j=0.01)
    bx(p, "gb_glass", x - 0.55, x + 0.55, y - 0.5, y + 0.55, z + 2.25, z + 3.0, j=0.01)
    bx(p, "gb_bean", x - 0.25, x + 0.25, y - 0.2, y + 0.25, z + 1.9, z + 2.35, j=0.01)
    bx(p, "gb_bean", x - 0.45, x + 0.45, y - 0.4, y + 0.45, z + 2.3, z + 2.75, j=0.01)
    bx(p, "gb_black", x - 0.6, x + 0.6, y - 0.55, y + 0.6, z + 2.95, z + 3.12, j=0.01)
    bx(p, "gb_brass", x - 0.1, x + 0.1, y - 0.1, y + 0.1, z + 3.1, z + 3.25, j=0.01)


def pastry_case(c, p, x0, x1, y0, y1, z):
    """Vitrine refrigerada: base inox, vidro, 3 prateleiras de doces voxel."""
    bx, rng = G.bx, c.rng
    bx(p, "gb_steel", x0, x1, y0, y1, z, z + 0.4, j=0.01)
    bx(p, "gb_black", x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, z + 3.25, z + 3.42, j=0.01)
    for (a, b) in ((y0, y0 + 0.12), (y1 - 0.12, y1)):
        for (c0, c1) in ((x0, x0 + 0.12), (x1 - 0.12, x1)):
            bx(p, "gb_black", c0, c1, a, b, z + 0.35, z + 3.3, j=0.01)
    bx(p, "gb_glass", x0 + 0.02, x0 + 0.1, y0 + 0.12, y1 - 0.12, z + 0.4, z + 3.25, j=0.01)
    bx(p, "gb_glass", x1 - 0.1, x1 - 0.02, y0 + 0.12, y1 - 0.12, z + 0.4, z + 3.25, j=0.01)
    bx(p, "gb_glass", x0 + 0.12, x1 - 0.12, y0 + 0.02, y0 + 0.1, z + 0.4, z + 3.25, j=0.01)
    bx(p, "gb_glass", x0 + 0.12, x1 - 0.12, y1 - 0.1, y1 - 0.02, z + 0.4, z + 3.25, j=0.01)
    shelves = (z + 0.4, z + 1.4, z + 2.35)
    for zs in shelves[1:]:
        bx(p, "gb_glass", x0 + 0.12, x1 - 0.12, y0 + 0.12, y1 - 0.12, zs - 0.06, zs, j=0.01)
        bx(p, "gb_steel", x0 + 0.12, x1 - 0.12, y0 + 0.12, y0 + 0.2, zs - 0.1, zs, j=0.01)
    xm = (x0 + x1) / 2
    for s, zs in enumerate(shelves):
        y = y0 + 0.5
        while y < y1 - 0.8:
            kind = (s + int(y * 1.7)) % 4
            if kind == 0:  # croissant (crescente escalonado)
                bx(p, "gb_pastry", xm - 0.35, xm + 0.35, y, y + 0.55, zs, zs + 0.32, j=0.01)
                bx(p, "gb_pastry", xm - 0.6, xm - 0.3, y + 0.1, y + 0.45, zs, zs + 0.22, j=0.01)
                bx(p, "gb_pastry", xm + 0.3, xm + 0.6, y + 0.1, y + 0.45, zs, zs + 0.22, j=0.01)
                bx(p, "gb_wood_l", xm - 0.2, xm + 0.2, y + 0.05, y + 0.5, zs + 0.3, zs + 0.38, j=0.01)
            elif kind == 1:  # fatia de bolo em camadas
                for kz, key in enumerate(("gb_cake_c", "gb_cream", "gb_cake_c", "gb_cake_p")):
                    bx(p, key, xm - 0.45, xm + 0.25, y, y + 0.6, zs + kz * 0.14, zs + kz * 0.14 + 0.15, j=0.01)
                bx(p, "gb_fl_red", xm - 0.2, xm, y + 0.2, y + 0.4, zs + 0.56, zs + 0.7, j=0.01)
            elif kind == 2:  # cookies
                for kk in range(3):
                    bx(p, "gb_wood_l", xm - 0.4, xm + 0.4, y, y + 0.6, zs + kk * 0.1, zs + kk * 0.1 + 0.09, j=0.01)
                bx(p, "gb_cake_c", xm - 0.15, xm, y + 0.15, y + 0.3, zs + 0.27, zs + 0.33, j=0.01)
                bx(p, "gb_cake_c", xm + 0.1, xm + 0.25, y + 0.35, y + 0.5, zs + 0.27, zs + 0.33, j=0.01)
            else:  # paes de queijo
                for dx, dy in ((-0.3, 0.0), (0.1, 0.05), (-0.1, 0.35), (0.3, 0.4)):
                    bx(p, "gb_mustard", xm + dx - 0.16, xm + dx + 0.16, y + dy, y + dy + 0.3, zs, zs + 0.26, j=0.01)
            y += 0.95
    c.light("Pastry_Case", "PointLight", (xm, (y0 + y1) / 2, z + 3.0), color="#FFE7C4", brightness=0.4, rng=5)
    _ = rng


def back_bar(c):
    """Bancada dos fundos, prateleiras flutuantes, geladeira, pia, coado; meia-parede do barista."""
    p, rng = c.p["Balcao"], c.rng
    bx, fb = G.bx, G.fb
    bx(p, "gb_wood_d2", 1.45, 17.4, 29.0, 31.05, FZ - 0.05, 4.4)
    bx(p, "gb_marble", 1.35, 17.5, 28.85, 31.05, 4.35, 4.6, j=0.02)
    x = 1.6
    while x < 17.0:  # portas dos armarios com puxador de latao
        bx(p, "gb_olive_d", x, x + 1.85, 28.88, 29.02, FZ + 0.3, 4.1, j=0.01)
        bx(p, "gb_brass", x + 1.5, x + 1.65, 28.8, 28.9, 3.2, 3.8, j=0.01)
        x += 2.0
    # pia e torneira
    bx(p, "gb_steel", 14.2, 16.2, 29.3, 30.6, 4.4, 4.64, j=0.01)
    bx(p, "gb_steel", 15.1, 15.3, 30.4, 30.6, 4.6, 5.8, j=0.01)
    bx(p, "gb_steel", 15.1, 15.3, 29.9, 30.6, 5.65, 5.85, j=0.01)
    # estacao de coado: chaleira pescoco-de-ganso, suporte, dripper, jarra
    bx(p, "gb_black", 2.2, 3.4, 29.5, 30.5, 4.6, 4.75, j=0.01)
    bx(p, "gb_glass", 2.4, 3.2, 29.65, 30.35, 4.72, 5.5, j=0.01)
    bx(p, "gb_bean", 2.5, 3.1, 29.75, 30.25, 4.74, 5.05, j=0.01)
    bx(p, "gb_cream", 2.35, 3.25, 29.6, 30.4, 5.5, 5.75, j=0.01)
    bx(p, "gb_cream", 2.55, 3.05, 29.8, 30.2, 5.75, 5.95, j=0.01)
    bx(p, "gb_black", 4.1, 4.9, 29.6, 30.4, 4.6, 5.5, j=0.01)
    bx(p, "gb_wood_d", 4.85, 5.0, 29.9, 30.1, 4.85, 5.4, j=0.01)
    bx(p, "gb_black", 3.55, 4.15, 29.95, 30.05, 5.2, 5.32, j=0.01)
    bx(p, "gb_black", 3.45, 3.6, 29.95, 30.05, 5.0, 5.3, j=0.01)
    # potes de graos e sacos de cafe
    for k, x in enumerate((6.0, 6.9, 7.8)):
        bx(p, "gb_glass", x - 0.35, x + 0.35, 29.7, 30.4, 4.6, 5.7, j=0.01)
        bx(p, "gb_bean" if k != 1 else "gb_wood_l2", x - 0.28, x + 0.28, 29.78, 30.32, 4.5, 5.3 - k * 0.15, j=0.01)
        bx(p, "gb_wood_d", x - 0.38, x + 0.38, 29.67, 30.43, 5.68, 5.82, j=0.01)
    for k, x in enumerate((9.2, 10.2, 11.2)):
        bx(p, ("gb_jute", "gb_olive", "gb_cream2")[k], x - 0.4, x + 0.4, 29.6, 30.3, 4.6, 5.9, j=0.01)
        bx(p, "gb_brass", x - 0.25, x + 0.25, 29.55, 29.62, 5.0, 5.35, j=0.01)
    # meia-parede (separa escada / area do barista)
    bx(p, "gb_wood_d", 1.0, 1.35, 25.5, 31.0, FZ - 0.05, 4.8)
    bx(p, "gb_marble", 0.9, 1.45, 25.4, 31.0, 4.75, 4.95, j=0.01)
    y = 25.55
    while y < 30.9:
        fb(p, "gb_wood_l2", "-x", 1.0, y, y + 0.4, -0.06, 0.14, FZ + 0.3, 4.7, exact=True)
        y += 0.5
    # geladeira vertical inox na faixa do barista
    bx(p, "gb_steel", 18.7, 18.98, 13.3, 16.4, FZ - 0.05, 9.0)
    bx(p, "gb_steel", 17.9, 18.75, 13.3, 13.55, FZ - 0.05, 9.0)
    bx(p, "gb_steel", 17.9, 18.75, 16.15, 16.4, FZ - 0.05, 9.0)
    bx(p, "gb_steel", 17.9, 18.75, 13.5, 16.2, FZ - 0.05, 3.0)
    bx(p, "gb_steel", 17.9, 18.75, 13.5, 16.2, 8.6, 9.0)
    for zz in (3.6, 5.0, 6.4, 7.8):
        bx(p, "gb_steel", 17.95, 18.72, 13.52, 16.18, zz - 0.08, zz, j=0.01)
    bx(p, "gb_black", 17.82, 17.92, 13.5, 13.62, 5.0, 7.5, j=0.01)
    bx(p, "gb_glass", 17.84, 17.92, 13.8, 16.2, 3.0, 8.6, j=0.01)
    for zz in (3.6, 5.0, 6.4, 7.8):
        for k in range(3):
            bx(p, ("gb_cream", "gb_fl_wht", "gb_olive")[k], 18.0, 18.6, 14.0 + k * 0.7, 14.5 + k * 0.7, zz, zz + 0.9,
               j=0.01)
    # prateleiras flutuantes na parede de tijolo
    for (x0, x1) in ((1.6, 4.3), (13.7, 18.7)):
        for z in (7.0, 9.3, 11.6, 13.6):
            bx(p, "gb_wood_l", x0, x1, 29.9, 30.9, z - 0.25, z, j=0.01)
            for xb in (x0 + 0.4, x1 - 0.4):
                bx(p, "gb_brass", xb - 0.06, xb + 0.06, 30.6, 30.9, z - 0.6, z - 0.2, j=0.01)
            xx = x0 + 0.3
            while xx < x1 - 0.5:
                kind = rng.randrange(5)
                if kind == 0:  # lata de cafe
                    key = rng.choice(("gb_olive", "gb_brass", "gb_cream", "gb_black", "gb_brick1"))
                    bx(p, key, xx, xx + 0.55, 30.15, 30.7, z, z + 0.75, j=0.01)
                    bx(p, "gb_steel", xx - 0.03, xx + 0.58, 30.12, 30.73, z + 0.72, z + 0.82, j=0.01)
                    xx += 0.7
                elif kind == 1:  # pote de vidro com graos
                    bx(p, "gb_glass", xx, xx + 0.6, 30.1, 30.7, z, z + 0.9, j=0.01)
                    bx(p, "gb_bean", xx + 0.06, xx + 0.54, 30.16, 30.64, z - 0.05, z + 0.6, j=0.01)
                    bx(p, "gb_wood_d", xx - 0.02, xx + 0.62, 30.08, 30.72, z + 0.88, z + 1.0, j=0.01)
                    xx += 0.75
                elif kind == 2:  # xicara decorativa
                    cup_set(p, xx + 0.32, 30.4, z, coffee=False)
                    xx += 0.75
                elif kind == 3:  # planta pendente
                    bx(p, "gb_brick3", xx, xx + 0.6, 30.1, 30.7, z, z + 0.5, j=0.01)
                    bx(p, "gb_leaf2", xx - 0.1, xx + 0.7, 30.0, 30.8, z + 0.45, z + 0.75, j=0.01)
                    for k in range(3):
                        dz = rng.uniform(0.6, 1.4)
                        bx(p, G.LEAVES[k % 3], xx + k * 0.25 - 0.05, xx + k * 0.25 + 0.15, 29.9, 30.05,
                           z - dz, z + 0.4, j=0.01)
                    xx += 0.85
                else:
                    xx += 0.35
    # placas penduradas: PEDIDOS / RETIRADA
    for (x, y, txt, w) in ((13.8, 15.0, "PEDIDOS", 2.6), (4.2, 21.0, "RETIRADA", 3.0)):
        for s in (-1, 1):
            bx(p, "gb_black", x + s * (w / 2 - 0.3) - 0.04, x + s * (w / 2 - 0.3) + 0.04, y - 0.04, y + 0.04, 12.2, 14.05,
               j=0.01)
        bx(p, "gb_wood_d", x - w / 2, x + w / 2, y - 0.12, y + 0.12, 11.3, 12.3, j=0.01)
        bx(p, "gb_brass", x - w / 2 - 0.08, x + w / 2 + 0.08, y - 0.1, y + 0.1, 11.22, 12.38, j=0.01)
        G.text(p, "gb_cream", "-y", y - 0.12, x, 11.55, txt, 0.09, -0.03, 0.04)
        G.text(p, "gb_cream", "+y", y + 0.12, x, 11.55, txt, 0.09, -0.03, 0.04)


def menu_board(c):
    """Lousa grande com moldura de madeira: cardapio com precos e pontilhado."""
    p = c.p["Decoracao"]
    bx = G.bx
    x0, x1, z0, z1 = 4.6, 13.4, 6.3, 14.75
    fpw = 31.0 - 0.15
    bx(p, "gb_wood_d", x0, x1, fpw - 0.32, 31.05, z0, z1, j=0.01)
    bx(p, "gb_chalk", x0 + 0.3, x1 - 0.3, fpw - 0.42, fpw - 0.2, z0 + 0.3, z1 - 0.3, j=0.01)
    bx(p, "gb_brass", x0 - 0.1, x1 + 0.1, fpw - 0.4, fpw - 0.05, z0 - 0.12, z0 + 0.05, j=0.01)
    fp = fpw - 0.42
    G.text(p, "gb_fl_yel", "-y", fp, (x0 + x1) / 2, z1 - 1.25, "CARDAPIO", 0.2, -0.02, 0.05)
    items = (("ESPRESSO", "6"), ("CAPPUCCINO", "9"), ("LATTE", "10"), ("MOCHA", "11"), ("COADO", "7"),
             ("CHAS", "6"), ("DOCES", "8"))
    z = z1 - 2.15
    for name, price in items:
        wn = G.text(p, "gb_chalkw", "-y", fp, x0 + 0.65, z, name, 0.12, -0.02, 0.05, pz=0.135, align="l")
        pr = "R$" + price
        wp = G.text(p, "gb_mustard", "-y", fp, x1 - 0.65, z, pr, 0.12, -0.02, 0.05, pz=0.135, align="r")
        d = x0 + 0.65 + wn + 0.25
        while d < x1 - 0.65 - wp - 0.25:
            G.ex(p, "gb_chalkw", d, d + 0.07, fp - 0.04, fp + 0.02, z + 0.02, z + 0.1)
            d += 0.3
        z -= 0.88
    # xicara desenhada no canto
    G.ex(p, "gb_chalkw", x1 - 1.35, x1 - 0.85, fp - 0.04, fp + 0.02, z0 + 0.36, z0 + 0.7)
    G.ex(p, "gb_chalkw", x1 - 0.87, x1 - 0.72, fp - 0.05, fp + 0.03, z0 + 0.44, z0 + 0.62)


# ============================================================================= assentos
def seating(c):
    p, rng = c.p["Assentos"], c.rng
    bx = G.bx
    # balcao de janela (vitrine esquerda) com banquetas altas
    bx(p, "gb_wood_d2", -14.6, -5.4, 1.0, 2.75, 4.45, 4.72)
    bx(p, "gb_brass", -14.62, -5.38, 2.7, 2.82, 4.42, 4.6, j=0.01)
    for x in (-13.8, -10.0, -6.2):
        bx(p, "gb_black", x - 0.1, x + 0.1, 1.0, 2.3, 4.1, 4.47, j=0.01)
        bx(p, "gb_black", x - 0.1, x + 0.1, 1.0, 1.25, 3.2, 4.47, j=0.01)
    for x in (-12.6, -10.0, -7.4):
        high_stool(p, x, 3.7)
    # booth na parede direita: estofado verde-oliva com botoes, mesas retangulares
    bx(p, "gb_wood_d", 16.55, 18.98, 1.5, 12.6, FZ - 0.05, FZ + 1.6)
    bx(p, "gb_brass", 16.45, 16.6, 1.5, 12.6, FZ, FZ + 0.3, j=0.01)
    for y0, y1 in ((1.6, 6.95), (7.15, 12.5)):
        bx(p, "gb_olive", 16.45, 18.4, y0, y1, FZ + 1.55, FZ + 2.05, j=0.02)
        bx(p, "gb_olive_d", 16.4, 16.55, y0 + 0.05, y1 - 0.05, FZ + 1.6, FZ + 1.95, j=0.01)
    bx(p, "gb_wood_d", 18.3, 18.98, 1.5, 12.6, FZ + 1.6, FZ + 4.7)
    bx(p, "gb_wood_d2", 18.2, 18.98, 1.45, 12.65, FZ + 4.6, FZ + 4.85)
    for y0, y1 in ((1.7, 6.9), (7.2, 12.4)):
        y = y0
        while y < y1 - 0.1:  # gomos verticais do encosto
            bx(p, "gb_olive" if int((y - y0) / 0.85) % 2 == 0 else "gb_olive_d", 17.9, 18.35, y, min(y + 0.85, y1),
               FZ + 2.0, FZ + 4.35, j=0.015)
            y += 0.85
        y = y0 + 0.42
        while y < y1 - 0.2:
            for zz in (FZ + 2.75, FZ + 3.6):
                bx(p, "gb_brass", 17.82, 17.92, y - 0.08, y + 0.08, zz - 0.08, zz + 0.08, j=0.01)
            y += 0.85
    for y0, y1, yc in ((2.3, 5.9, 4.1), (8.2, 11.8, 10.0)):
        bx(p, "gb_black", 14.9, 15.4, yc - 0.6, yc + 0.6, FZ, FZ + 0.15)
        bx(p, "gb_black", 15.05, 15.25, yc - 0.12, yc + 0.12, FZ + 0.1, FZ + 2.85)
        bx(p, "gb_wood_d2", 14.0, 16.3, y0, y1, FZ + 2.8, FZ + 3.0)
        bx(p, "gb_brass", 13.95, 16.35, y0 - 0.05, y1 + 0.05, FZ + 2.72, FZ + 2.82, j=0.01)
        bistro_chair(p, 12.75, yc, "-x")
    # 4 mesas redondas de 2 lugares (tampo de marmore)
    rounds = ((-15.6, 9.0), (-9.0, 9.6), (6.2, 7.8), (6.8, 14.6))
    for x, y in rounds:
        round_table(p, x, y)
        bistro_chair(p, x - 2.1, y, "-x")
        bistro_chair(p, x + 2.1, y, "+x")
    # mesa comunitaria longa com 8 banquetas
    x0, x1, y0, y1 = -12.2, -3.6, 15.3, 17.7
    for xl in (-11.3, -4.5):
        bx(p, "gb_black", xl - 0.15, xl + 0.15, y0 + 0.2, y1 - 0.2, FZ, FZ + 0.2)
        bx(p, "gb_black", xl - 0.15, xl + 0.15, y0 + 0.4, y0 + 0.6, FZ + 0.1, FZ + 2.8)
        bx(p, "gb_black", xl - 0.15, xl + 0.15, y1 - 0.6, y1 - 0.4, FZ + 0.1, FZ + 2.8)
    bx(p, "gb_black", -11.4, -4.4, 16.4, 16.6, FZ + 1.0, FZ + 1.15)
    for xl in (-11.3, -4.5):  # travessas ligando as pernas ao travessao
        bx(p, "gb_black", xl - 0.12, xl + 0.12, y0 + 0.45, y1 - 0.45, FZ + 0.98, FZ + 1.17, j=0.01)
    k = 0
    y = y0
    while y < y1 - 0.05:
        bx(p, "gb_wood_d2" if k % 2 else "gb_wood_l2", x0, x1, y, min(y + 0.6, y1), FZ + 2.75, FZ + 3.0, j=0.015)
        y += 0.6
        k += 1
    for x in (-11.0, -8.9, -6.8, -4.7):
        banqueta(p, x, 14.1)
        banqueta(p, x, 18.9)
    # canto de leitura: poltrona de couro, mesinha, tapete
    armchair(p, -16.2, 17.0, "-x")
    bx(p, "gb_rug", -18.0, -13.5, 13.6, 20.6, FZ - 0.02, FZ + 0.08)
    for (a0, a1, b0, b1) in ((-17.7, -13.8, 13.9, 14.1), (-17.7, -13.8, 20.1, 20.3), (-17.7, -17.5, 13.9, 20.3),
                             (-14.0, -13.8, 13.9, 20.3)):
        bx(p, "gb_cream2", a0, a1, b0, b1, FZ + 0.05, FZ + 0.12, j=0.01)
    for k in range(4):
        bx(p, "gb_mustard", -16.4 + k * 0.6, -16.15 + k * 0.6, 16.9, 17.15, FZ + 0.05, FZ + 0.12, j=0.01)
    bx(p, "gb_wood_d", -16.6, -15.4, 19.6, 20.6, FZ, FZ + 2.3)
    bx(p, "gb_wood_d2", -16.75, -15.25, 19.45, 20.75, FZ + 2.25, FZ + 2.45)
    cup_set(p, -15.8, 20.2, FZ + 2.45)
    _ = rng


def armchair(p, x, y, face):
    lb = G.lb
    for a in (-1.1, 0.95):
        for b in (-1.0, 0.85):
            lb(p, "gb_wood_d", x, y, face, a, a + 0.15, b, b + 0.15, FZ, FZ + 0.5)
    lb(p, "gb_leather", x, y, face, -1.2, 1.2, -1.1, 1.1, FZ + 0.45, FZ + 1.5)
    lb(p, "gb_leather", x, y, face, -0.95, 0.95, -1.05, 0.7, FZ + 1.45, FZ + 1.85)
    lb(p, "gb_leather", x, y, face, -1.2, 1.2, 0.7, 1.25, FZ + 1.4, FZ + 4.0)
    lb(p, "gb_leather", x, y, face, -1.05, 1.05, 0.65, 1.2, FZ + 3.9, FZ + 4.3)
    for s in (-1, 1):
        lb(p, "gb_leather", x, y, face, s * 0.95 - 0.25 if s > 0 else -1.35, s * 1.35 if s > 0 else -0.95, -1.1, 0.9,
           FZ + 1.4, FZ + 2.65)
        lb(p, "gb_wood_d2", x, y, face, s * 0.95 - 0.25 if s > 0 else -1.4, s * 1.4 if s > 0 else -0.95, -1.15, 0.95,
           FZ + 2.6, FZ + 2.75)
    for k in range(3):
        lb(p, "gb_wood_d2", x, y, face, -0.9 + k * 0.75, -0.75 + k * 0.75, 0.65, 0.72, FZ + 2.2, FZ + 2.35)


# ============================================================================= decoracao
def decor(c):
    p, rng = c.p["Decoracao"], c.rng
    bx, fb = G.bx, G.fb
    # estante de livros (canto de leitura)
    x0, x1, y0, y1 = -18.95, -17.95, 13.4, 21.2
    bx(p, "gb_wood_d", x0, x1, y0, y0 + 0.2, FZ, FZ + 8.0)
    bx(p, "gb_wood_d", x0, x1, y1 - 0.2, y1, FZ, FZ + 8.0)
    bx(p, "gb_wood_d2", x0, x1 + 0.05, y0, y1, FZ + 7.9, FZ + 8.15)
    for z in (FZ, FZ + 1.6, FZ + 3.2, FZ + 4.8, FZ + 6.4):
        bx(p, "gb_wood_d", x0, x1, y0 + 0.15, y1 - 0.15, z, z + 0.2, j=0.01)
        books_row(c, p, "y", y0 + 0.3, y1 - 0.3, x0 + 0.1, x1 - 0.08, z + 0.2, 1.35)
    # luminaria de piso
    G.disc(p, "gb_brass", -17.6, 14.6, 0.5, FZ, FZ + 0.2)
    bx(p, "gb_black", -17.7, -17.5, 14.5, 14.7, FZ + 0.15, FZ + 6.0)
    G.disc(p, "gb_cream", -17.6, 14.6, 0.75, FZ + 5.6, FZ + 6.5)
    G.disc(p, "gb_cream2", -17.6, 14.6, 0.55, FZ + 6.45, FZ + 6.75)
    bx(p, "gb_lamp", -17.8, -17.4, 14.4, 14.8, FZ + 5.4, FZ + 5.65, j=0.01)
    c.light("Reading_FloorLamp", "PointLight", (-17.6, 14.6, FZ + 5.3), brightness=0.8, rng=9)
    # livro aberto no braco da poltrona... e na mesa 1 / laptop na mesa 2 / xicaras
    bx(p, "gb_red", -15.95, -15.25, 8.6, 9.4, 4.2, 4.27, j=0.01)
    bx(p, "gb_paper", -15.9, -15.62, 8.65, 9.35, 4.25, 4.35, j=0.01)
    bx(p, "gb_paper", -15.58, -15.3, 8.65, 9.35, 4.25, 4.35, j=0.01)
    cup_set(p, -16.2, 9.4, 4.2)
    bx(p, "gb_steel", -9.4, -8.5, 9.1, 9.75, 4.2, 4.28, j=0.01)
    bx(p, "gb_black", -9.35, -8.55, 9.2, 9.65, 4.27, 4.3, j=0.01)
    bx(p, "gb_steel", -9.4, -8.5, 9.75, 9.83, 4.25, 4.9, j=0.01)
    bx(p, "gb_screen", -9.32, -8.58, 9.7, 9.76, 4.32, 4.84, j=0.01)
    cup_set(p, -8.3, 9.2, 4.2)
    for x, y in ((6.2, 7.8), (6.8, 14.6)):
        cup_set(p, x - 0.4, y - 0.3, 4.2)
        plate(p, x + 0.4, y + 0.3, 4.2)
    for x, y in ((15.1, 3.4), (15.1, 9.3)):
        cup_set(p, x, y, 4.2)
        plate(p, x + 0.4, y + 1.2, 4.2, food="gb_cake_c")
    for x in (-10.5, -7.6, -5.0):
        cup_set(p, x, 16.1, 4.25)
    plate(p, -8.8, 16.9, 4.25)
    plant_pot(c, p, -8.0, 16.5, 4.25, r=0.25, h=0.35, kind="succulent")
    plant_pot(c, p, -11.5, 1.9, 4.72, r=0.22, h=0.4, kind="cactus")
    plant_pot(c, p, -7.2, 1.9, 4.72, r=0.22, h=0.4, kind="succulent")
    # costela-de-adao no canto da vitrine
    monstera(c, p, -17.3, 2.9)
    # ficus perto da escada e samambaias penduradas
    plant_pot(c, p, -14.0, 25.0, FZ, r=0.8, h=1.4)
    for (x, y) in ((-10.0, 3.0), (10.0, 3.0), (-15.0, 9.0)):
        fern(c, p, x, y)
    # porta do banheiro (parede esquerda) com placa WC, extintor
    fb(p, "gb_wood_d", "+x", -19.0, 22.4, 25.6, -0.06, 0.2, FZ, 8.5, j=0.01)
    fb(p, "gb_wood_d2", "+x", -19.0, 22.7, 25.3, 0.1, 0.3, FZ, 8.2, j=0.01)
    for zz in (FZ + 0.6, FZ + 4.0):
        fb(p, "gb_wood_d", "+x", -19.0, 23.1, 24.9, 0.25, 0.36, zz, zz + 2.8, j=0.01)
    fb(p, "gb_brass", "+x", -19.0, 25.0, 25.15, 0.25, 0.55, 4.6, 4.8, j=0.01)
    fb(p, "gb_brass", "+x", -19.0, 23.4, 24.6, 0.25, 0.34, 6.4, 7.2, j=0.01)
    G.text(p, "gb_wood_d", "+x", -18.66, 24.0, 6.55, "WC", 0.1, -0.02, 0.04)
    fb(p, "gb_black", "+x", -19.0, 26.45, 26.95, -0.06, 0.25, 3.0, 3.3, j=0.01)
    bx(p, "gb_red", -18.6, -18.0, 26.4, 27.0, 2.2, 4.0, j=0.01)
    bx(p, "gb_black", -18.5, -18.1, 26.5, 26.9, 3.95, 4.3, j=0.01)
    bx(p, "gb_black", -18.55, -18.45, 26.95, 27.15, 3.0, 4.2, j=0.01)
    bx(p, "gb_cream", -18.0, -17.95, 26.5, 26.9, 2.8, 3.3, j=0.01)
    # lixeiras de reciclagem
    for k, key in enumerate(("gb_olive", "gb_blue", "gb_mustard")):
        x = -8.8 + k * 1.3
        bx(p, "gb_wood_d", x, x + 1.2, 25.4, 26.7, FZ, FZ + 2.6)
        bx(p, key, x - 0.03, x + 1.23, 25.37, 26.73, FZ + 2.55, FZ + 2.75)
        bx(p, "gb_black", x + 0.3, x + 0.9, 25.6, 26.1, FZ + 2.7, FZ + 2.78, j=0.01)
        bx(p, key, x + 0.25, x + 0.95, 25.33, 25.4, FZ + 1.4, FZ + 1.9, j=0.01)
    # cabideiro com casaco, chapeu e guarda-chuva
    x, y = -3.6, 2.6
    bx(p, "gb_black", x - 0.7, x + 0.7, y - 0.12, y + 0.12, FZ, FZ + 0.15)
    bx(p, "gb_black", x - 0.12, x + 0.12, y - 0.7, y + 0.7, FZ, FZ + 0.15)
    bx(p, "gb_wood_d", x - 0.13, x + 0.13, y - 0.13, y + 0.13, FZ + 0.1, FZ + 6.2)
    G.disc(p, "gb_brass", x, y, 0.2, FZ + 6.15, FZ + 6.4)
    for dx, dy in ((0.45, 0), (-0.45, 0), (0, 0.45), (0, -0.45)):
        bx(p, "gb_brass", x + min(0, dx) - 0.05, x + max(0, dx) + 0.05, y + min(0, dy) - 0.05, y + max(0, dy) + 0.05,
           FZ + 5.6, FZ + 5.72, j=0.01)
    bx(p, "gb_olive_d", x + 0.35, x + 0.75, y - 0.5, y + 0.5, FZ + 2.6, FZ + 5.7)
    bx(p, "gb_olive", x + 0.3, x + 0.8, y - 0.4, y + 0.4, FZ + 4.8, FZ + 5.75)
    bx(p, "gb_wood_d2", x - 0.75, x - 0.35, y - 0.3, y + 0.3, FZ + 5.3, FZ + 5.75)
    bx(p, "gb_black", x - 0.4, x - 0.26, y - 0.07, y + 0.07, FZ + 0.3, FZ + 5.65, j=0.01)
    bx(p, "gb_black", x - 0.5, x - 0.16, y - 0.2, y + 0.2, FZ + 1.5, FZ + 4.4, j=0.01)
    bx(p, "gb_wood_d", x - 0.42, x - 0.2, y - 0.07, y + 0.3, FZ + 5.6, FZ + 5.8, j=0.01)
    # relogio sobre a porta, quadro de avisos, quadros
    fb(p, "gb_black", "+y", 1.0, -0.85, 0.85, -0.06, 0.2, 12.1, 13.7, j=0.01)
    fb(p, "gb_black", "+y", 1.0, -1.05, 1.05, -0.06, 0.18, 12.4, 13.4, j=0.01)
    fb(p, "gb_cream", "+y", 1.0, -0.7, 0.7, 0.15, 0.25, 12.25, 13.55, j=0.01)
    fb(p, "gb_black", "+y", 1.0, -0.05, 0.05, 0.22, 0.3, 12.9, 13.4, j=0.01)
    fb(p, "gb_black", "+y", 1.0, -0.05, 0.45, 0.22, 0.3, 12.85, 12.95, j=0.01)
    fb(p, "gb_brass", "+y", 1.0, -0.08, 0.08, 0.26, 0.33, 12.82, 12.98, j=0.01)
    for k in range(12):
        a = k * math.pi / 6
        fb(p, "gb_black", "+y", 1.0, 0.55 * math.sin(a) - 0.03, 0.55 * math.sin(a) + 0.03, 0.22, 0.28,
           12.9 + 0.55 * math.cos(a) - 0.03, 12.9 + 0.55 * math.cos(a) + 0.03, j=0.005)
    fb(p, "gb_wood_d", "+y", 1.0, 14.9, 18.7, -0.06, 0.18, 6.0, 9.4, j=0.01)
    fb(p, "gb_cork", "+y", 1.0, 15.1, 18.5, 0.1, 0.22, 6.2, 9.2, j=0.01)
    G.text(p, "gb_wood_d", "+y", 1.22, 16.8, 8.8, "AVISOS", 0.07, -0.02, 0.03)
    for k in range(7):
        u = 15.25 + rng.uniform(0, 2.6)
        z = 6.35 + rng.uniform(0, 1.5)
        w, h = rng.uniform(0.5, 0.8), rng.uniform(0.5, 0.75)
        key = rng.choice(("gb_paper", "gb_paper2", "gb_paper3", "gb_cream"))
        fb(p, key, "+y", 1.0, u, min(u + w, 18.45), 0.2 + k * 0.01, 0.25 + k * 0.01, z, min(z + h, 8.65), j=0.005)
        fb(p, "gb_red", "+y", 1.0, u + w / 2 - 0.05, u + w / 2 + 0.05, 0.25, 0.33, min(z + h, 8.65) - 0.15,
           min(z + h, 8.65) - 0.05, j=0.005)
    picture(c, p, "+x", -19.0, 2.6, 5.2, 7.0, 10.0, "hills")
    picture(c, p, "+x", -19.0, 15.0, 19.6, 10.4, 13.6, "farm")
    picture(c, p, "-x", 19.0, 1.8, 4.6, 11.0, 13.8, "cup")
    picture(c, p, "-x", 19.0, 9.4, 12.2, 11.0, 13.8, "bean")
    picture(c, p, "-y", 31.0, -5.2, -2.8, 9.4, 12.2, "farm")
    picture(c, p, "-y", 31.0, -9.0, -6.6, 11.6, 14.2, "hills")
    picture(c, p, "+y", 1.0, -18.6, -15.4, 7.0, 10.0, "cup")


def monstera(c, p, x, y):
    rng = c.rng
    G.bx(p, "gb_cream2", x - 0.9, x + 0.9, y - 0.9, y + 0.9, FZ, FZ + 1.7)
    G.bx(p, "gb_olive_d", x - 0.95, x + 0.95, y - 0.95, y + 0.95, FZ + 0.6, FZ + 0.85)
    G.bx(p, "gb_soil", x - 0.75, x + 0.75, y - 0.75, y + 0.75, FZ + 1.5, FZ + 1.8, j=0.01)
    leaves = ((-1.1, -0.6, 3.2), (0.9, -0.8, 3.8), (-0.2, 1.0, 4.4), (1.2, 0.7, 2.7), (-1.0, 0.8, 5.0), (0.3, -1.1, 5.4))
    for k, (dx, dy, h) in enumerate(leaves):
        G.bx(p, "gb_leaf3", x + dx * 0.5 - 0.06, x + dx * 0.5 + 0.06, y + dy * 0.5 - 0.06, y + dy * 0.5 + 0.06,
             FZ + 1.7, FZ + h, j=0.01)
        cx, cy, cz = x + dx, y + dy, FZ + h
        key = G.LEAVES[k % 2]
        G.bx(p, key, cx - 0.7, cx - 0.06, cy - 0.55, cy + 0.55, cz - 0.08, cz + 0.06, j=0.01)
        G.bx(p, key, cx + 0.06, cx + 0.7, cy - 0.55, cy + 0.55, cz - 0.12, cz + 0.02, j=0.01)
        G.bx(p, "gb_leaf3", cx - 0.05, cx + 0.05, cy - 0.6, cy + 0.6, cz - 0.1, cz + 0.04, j=0.01)
        G.bx(p, key, cx - 0.4, cx + 0.4, cy + 0.5, cy + 0.85, cz - 0.15, cz, j=0.01)
    _ = rng


def fern(c, p, x, y):
    """Samambaia em cesto pendurada na viga."""
    rng = c.rng
    G.bx(p, "gb_black", x - 0.04, x + 0.04, y - 0.04, y + 0.04, 11.2, 14.05, j=0.01)
    G.bx(p, "gb_jute", x - 0.55, x + 0.55, y - 0.55, y + 0.55, 10.4, 11.3)
    G.bx(p, "gb_jute_d", x - 0.6, x + 0.6, y - 0.6, y + 0.6, 11.15, 11.3, j=0.01)
    G.bx(p, "gb_leaf2", x - 0.5, x + 0.5, y - 0.5, y + 0.5, 11.25, 11.7, j=0.01)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7)):
        for s in range(3):
            r0 = 0.4 + s * 0.4
            G.bx(p, G.LEAVES[s % 3], x + dx * r0 - 0.2, x + dx * r0 + 0.2, y + dy * r0 - 0.2, y + dy * r0 + 0.2,
                 11.5 - s * 0.45 - rng.uniform(0, 0.15), 11.75 - s * 0.35, j=0.01)


# ============================================================================= escada
def stairs(c):
    p, fx = c.p["Estrutura"], c.p["Iluminacao"]
    bx = G.bx
    for i in range(15):
        a, b = -1.0 - 1.2 * (i + 1), -1.0 - 1.2 * i
        bx(p, "gb_wood_d2", a, b, 27.5, 31.05, FZ - 0.05, FZ + i + 0.9, j=0.02)
        bx(p, "gb_wood_l", a, b + 0.12, 27.42, 31.05, FZ + i + 0.88, FZ + i + 1.0, j=0.01)
        bx(p, "gb_wood_d", a, b, 27.35, 27.5, FZ, FZ + i + 0.7, j=0.01)
        if i % 2 == 0:  # luz de degrau no espelho
            bx(fx, "gb_lamp", b - 0.04, b + 0.03, 28.2, 28.7, FZ + i + 0.25, FZ + i + 0.45, j=0.005)
            c.light(f"Step_{i:02d}", "PointLight", (b + 0.3, 28.45, FZ + i + 0.35), brightness=0.3, rng=4)
        # corrimao de ferro escalonado + balaustres; para antes dos ultimos degraus (x < -15), que saem
        # de lado pela porta da casinha (x -19..-15) para o terraco
        if a < -15.0:
            continue
        zr = FZ + i + 1.0 + 3.0
        bx(p, "gb_black", a, b + 0.05, 27.32, 27.52, zr, zr + 0.18, j=0.01)
        bx(p, "gb_black", (a + b) / 2 - 0.06, (a + b) / 2 + 0.06, 27.37, 27.47, FZ + i + 0.95, zr + 0.05, j=0.01)
        if i % 3 == 0 or i == 14:
            bx(p, "gb_black", a + 0.05, a + 0.25, 27.3, 27.54, FZ + i + 0.95, zr + 0.3, j=0.01)
        if i < 14:
            bx(p, "gb_black", a - 0.05, a + 0.05, 27.32, 27.52, zr - 1.0, zr + 0.18, j=0.01)


# ============================================================================= luminarias
def fixtures(c):
    p = c.p["Iluminacao"]
    bx = G.bx
    for k, x in enumerate((4.0, 7.5, 11.0)):  # pendentes de latao sobre o balcao
        y = 21.75
        bx(p, "gb_black", x - 0.04, x + 0.04, y - 0.04, y + 0.04, 10.55, CZ + 0.05, j=0.01)
        G.disc(p, "gb_brass", x, y, 0.3, 10.2, 10.6)
        G.disc(p, "gb_brass", x, y, 0.55, 9.8, 10.25)
        G.disc(p, "gb_brass", x, y, 0.8, 9.4, 9.85)
        G.disc(p, "gb_cream", x, y, 0.62, 9.3, 9.42, j=0.01)
        bx(p, "gb_lamp", x - 0.2, x + 0.2, y - 0.2, y + 0.2, 9.15, 9.35, j=0.01)
        c.light(f"Counter_Pendant_{k + 1}", "PointLight", (x, y, 9.0), brightness=1.2, rng=14, shadows=(k == 1))
    for k, x in enumerate((-11.4, -9.6, -7.9, -6.2, -4.4)):  # lampadas filamento
        y = 16.5
        zb = 9.8 + (0.45 if k % 2 else 0.0)
        bx(p, "gb_black", x - 0.04, x + 0.04, y - 0.04, y + 0.04, zb + 0.5, CZ + 0.05, j=0.01)
        bx(p, "gb_brass", x - 0.13, x + 0.13, y - 0.13, y + 0.13, zb + 0.35, zb + 0.6, j=0.01)
        bx(p, "gb_lamp", x - 0.18, x + 0.18, y - 0.18, y + 0.18, zb - 0.15, zb + 0.38, j=0.01)
        bx(p, "gb_neon", x - 0.05, x + 0.05, y - 0.05, y + 0.05, zb - 0.05, zb + 0.45, j=0.005)
        if k in (1, 3):
            c.light(f"Filament_{k + 1}", "PointLight", (x, y, zb), color="#FFB46B", brightness=0.7, rng=9,
                    shadows=(k == 1))
    for k, y in enumerate((3.6, 10.4)):  # arandelas do booth
        G.fb(p, "gb_brass", "-x", 19.0, y - 0.25, y + 0.25, -0.06, 0.12, 7.4, 8.2, j=0.01)
        G.fb(p, "gb_brass", "-x", 19.0, y - 0.06, y + 0.06, 0.1, 0.7, 7.8, 7.92, j=0.01)
        G.fb(p, "gb_cream", "-x", 19.0, y - 0.35, y + 0.35, 0.45, 1.05, 7.85, 8.45, j=0.01)
        G.fb(p, "gb_cream2", "-x", 19.0, y - 0.25, y + 0.25, 0.55, 0.95, 8.4, 8.6, j=0.01)
        G.fb(p, "gb_lamp", "-x", 19.0, y - 0.15, y + 0.15, 0.6, 0.9, 7.7, 7.88, j=0.01)
        c.light(f"Booth_Sconce_{k + 1}", "PointLight", (18.25, y, 7.9), brightness=0.8, rng=10)
    for x in (-8.0, 7.5):  # spots do trilho
        for k, y in enumerate((5.0, 12.0, 18.0, 24.0)):
            bx(p, "gb_black", x - 0.25, x + 0.25, y - 0.25, y + 0.25, 13.1, 13.78, j=0.01)
            G.disc(p, "gb_brass", x, y, 0.3, 13.0, 13.15, j=0.01)
            bx(p, "gb_lamp", x - 0.15, x + 0.15, y - 0.15, y + 0.15, 12.92, 13.02, j=0.01)
            if k in (1, 2):
                c.light(f"Track_{'L' if x < 0 else 'R'}_{k}", "SpotLight", (x, y, 12.9), brightness=0.8, rng=16,
                        angle=60, target=[x + (2.0 if x < 0 else -1.0), y, FZ])
    for x in (6.0, 12.0):  # spots do cardapio
        bx(p, "gb_black", x - 0.04, x + 0.04, 28.9, 28.98, 14.2, CZ + 0.05, j=0.01)
        bx(p, "gb_black", x - 0.25, x + 0.25, 28.7, 29.2, 13.6, 14.25, j=0.01)
        bx(p, "gb_lamp", x - 0.15, x + 0.15, 29.15, 29.25, 13.7, 14.1, j=0.01)
    c.light("Menu_Spot", "SpotLight", (9.0, 29.0, 14.0), brightness=1.0, rng=10, angle=70, target=[9.0, 31.0, 10.5])
