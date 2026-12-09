"""Terraco (rooftop) do Cafe Grao & Brasa + escada de incendio externa.

Deck no topo DZ=16.2 (x -19..19, y 1..31); casinha da escada em x -20..-9.4, y 26.2..32 (porta x -19..-15);
portao da escada de incendio na mureta direita (y 13.2..15.8).
"""

import math

G = None
I = None
DZ = PZ = 0.0


def build(c):
    global G, I, DZ, PZ
    import cafe_grao_brasa as g
    import cafe_gb_interior as it
    G, I, DZ, PZ = g, it, g.DZ, g.PZ
    deck(c)
    parapet(c)
    pergola(c)
    string_lights(c)
    furniture(c)
    greenery(c)
    extras(c)
    fire_escape(c)


# ============================================================================= deck e guarda-corpo
def deck(c):
    p, rng = c.p["Terraco"], c.rng
    holes = [(-20.0, -9.25, 26.05, 32.0), (-16.05, -14.95, 2.55, 3.65)]
    x = -19.0
    while x < 18.95:
        a, b = x + 0.05, min(x + 0.95, 18.98)
        y = 1.0 + rng.uniform(-4.0, 0.0)
        while y < 31.0:
            ln = rng.uniform(5.0, 9.0)
            y0, y1 = max(y, 1.02) + 0.05, min(y + ln, 30.98) - 0.05
            if y1 - y0 > 0.4:
                key = "gb_wood_d2" if rng.random() < 0.62 else "gb_wood_l2"
                for p0, p1, q0, q1 in I.rect_minus(a, b, y0, y1, holes, g=0.05):
                    if p1 - p0 > 0.2 and q1 - q0 > 0.3:
                        G.ex(p, key, p0, p1, q0, q1, DZ - 0.25, DZ)
            y += ln
        x += 1.0
    # ralo (grelha) no canto frontal esquerdo + caimento visual (tabuas vizinhas mais escuras)
    G.bx(p, "gb_black", -16.0, -15.0, 2.6, 3.6, DZ - 0.3, DZ - 0.06, j=0.01)
    for k in range(4):
        G.bx(p, "gb_steel", -15.9 + k * 0.25, -15.78 + k * 0.25, 2.7, 3.5, DZ - 0.1, DZ - 0.03, j=0.005)


def parapet(c):
    p, rl = c.p["Terraco"], c.p["Terraco_Gradil"]
    # face interna da mureta em tijolo (1.5 stud acima do deck)
    G.brick_face(c, p, "+y", 1.0, -19.0, 19.0, DZ, PZ - 0.02, [], ground=0)
    G.brick_face(c, p, "+x", -19.0, 1.22, 26.02, DZ, PZ - 0.02, [], ground=0)
    G.brick_face(c, p, "-x", 19.0, 1.22, 30.78, DZ, PZ - 0.02, [(13.2, 15.8, 0, 30)], ground=0)
    G.brick_face(c, p, "-y", 31.0, -9.4, 19.0, DZ, PZ - 0.02, [], ground=0)
    G.bx(p, "gb_black", 18.9, 20.6, 13.2, 15.8, DZ - 0.2, DZ + 0.02, j=0.01)  # soleira do portao
    # gradil: barras a cada 0.6, trilho inferior, corrimao de madeira
    zb, zt = PZ + 0.18, PZ + 2.2
    runs = (("x", 0.5, -19.9, -2.3), ("x", 0.5, 2.5, 19.9), ("y", -19.5, 0.5, 26.0), ("y", 19.5, 0.5, 13.2),
            ("y", 19.5, 15.8, 31.5), ("x", 31.5, -9.2, 19.9))
    for axis, n, u0, u1 in runs:
        def box(key, a0, a1, w0, w1, z0, z1, j=0.01):
            if axis == "x":
                G.bx(rl, key, a0, a1, n + w0, n + w1, z0, z1, j=j)
            else:
                G.bx(rl, key, n + w0, n + w1, a0, a1, z0, z1, j=j)
        box("gb_black", u0, u1, -0.1, 0.1, zb - 0.05, zb + 0.15)
        box("gb_black", u0, u1, -0.08, 0.08, zt - 0.2, zt - 0.05)
        box("gb_wood_l", u0 - 0.1, u1 + 0.1, -0.28, 0.28, zt - 0.08, zt + 0.22)
        u = u0 + 0.3
        while u < u1 - 0.1:
            box("gb_black", u - 0.07, u + 0.07, -0.07, 0.07, zb + 0.1, zt - 0.1, j=0.005)
            u += 0.6
        posts = [u0 + 4.0 * k for k in range(int((u1 - u0) // 4.0) + 1)]
        if u1 - posts[-1] > 1.0:
            posts.append(u1)
        for u in posts:
            box("gb_black", u - 0.17, u + 0.17, -0.17, 0.17, PZ + 0.1, zt + 0.05)
            box("gb_brass", u - 0.2, u + 0.2, -0.2, 0.2, zt + 0.2, zt + 0.35)
    # guarda-corpo interno da casinha (borda do vao da escada) so fora do vao da porta (x -19..-15):
    # o patamar no topo da escada sai direto pela porta para o deck
    for x in (-14.85, -12.7, -10.6):
        G.bx(rl, "gb_black", x - 0.08, x + 0.08, 27.4, 27.56, DZ - 0.05, DZ + 3.2, j=0.01)
    G.bx(rl, "gb_black", -14.95, -10.5, 27.38, 27.58, DZ + 3.1, DZ + 3.3, j=0.01)
    G.bx(rl, "gb_black", -14.95, -10.5, 27.42, 27.54, DZ + 1.5, DZ + 1.62, j=0.01)


# ============================================================================= pergola e varal
def pergola(c):
    p, rng = c.p["Terraco"], c.rng
    bx = G.bx
    zt = DZ + 7.2
    cols = ((-8.7, 16.3), (4.8, 16.3), (18.2, 16.3), (-8.7, 25.6), (4.8, 29.9), (18.2, 29.9))
    for x, y in cols:
        bx(p, "gb_conc", x - 0.7, x + 0.7, y - 0.7, y + 0.7, DZ - 0.05, DZ + 0.5)
        bx(p, "gb_wood_d", x - 0.5, x + 0.5, y - 0.5, y + 0.5, DZ + 0.4, zt + 0.8)
        bx(p, "gb_black", x - 0.56, x + 0.56, y - 0.56, y + 0.56, DZ + 0.6, DZ + 0.8, j=0.01)
    for y in (16.3, 29.9):
        bx(p, "gb_wood_d", -9.15, 18.9, y - 0.4, y + 0.4, zt, zt + 0.8)
        bx(p, "gb_wood_d2", -9.2, -8.9, y - 0.42, y + 0.42, zt - 0.3, zt)
    for x in (-8.7, 4.8, 18.2):
        bx(p, "gb_wood_d2", x - 0.35, x + 0.35, 15.4, 30.8, zt + 0.75, zt + 1.35)
    y = 15.8
    while y < 30.6:  # ripas no topo
        bx(p, "gb_wood_l2", -9.15, 18.9, y - 0.15, y + 0.15, zt + 1.3, zt + 1.6, j=0.015)
        y += 1.0
    # trepadeira nos pilares e sobre as ripas + flores penduradas
    for x, y in cols:
        z = DZ + 0.8
        side = 0
        while z < zt + 0.5:
            dx, dy = ((0.5, 0), (0, 0.5), (-0.5, 0), (0, -0.5))[side % 4]
            bx(p, G.LEAVES[side % 3], x + dx - 0.35, x + dx + 0.35, y + dy - 0.35, y + dy + 0.35, z, z + 0.7, j=0.02)
            z += rng.uniform(0.5, 0.9)
            side += rng.choice((1, 1, 2))
    for _k in range(55):
        x = rng.uniform(-8.5, 18.5)
        y = rng.choice((rng.uniform(15.8, 17.0), rng.uniform(29.2, 30.6), rng.uniform(16.0, 30.5)))
        w = rng.uniform(0.6, 1.6)
        zh = zt + 1.75 + rng.uniform(0.0, 0.2)
        bx(p, G.LEAVES[_k % 3], x - w / 2, x + w / 2, y - 0.4, y + 0.4, zt + 1.45, zh, j=0.02)
        if _k % 3 == 0:
            n = rng.randint(2, 4)
            for s in range(n):
                zz = zt + 1.3 - (s + 1) * 0.45
                bx(p, G.LEAVES[(s + 1) % 3], x - 0.18, x + 0.18, y - 0.18, y + 0.18, zz, zz + 0.5, j=0.01)
            fl = rng.choice(("gb_lav", "gb_fl_red", "gb_fl_wht", "gb_fl_yel"))
            zz = zt + 1.3 - n * 0.45 - 0.3
            bx(p, fl, x - 0.22, x + 0.22, y - 0.22, y + 0.22, zz, zz + 0.35, j=0.01)


def string_lights(c):
    """Varal de luzes em zigue-zague entre postes e a viga da pergola (fio escalonado + lampadas neon)."""
    p, fx = c.p["Terraco_Gradil"], c.p["Iluminacao"]
    bx = G.bx
    poles = (-16.6, -5.5, 5.5, 16.6)
    zp = DZ + 7.0
    for x in poles:
        bx(p, "gb_black", x - 0.17, x + 0.17, 1.6, 1.94, DZ - 0.1, zp + 0.5)
        bx(p, "gb_brass", x - 0.22, x + 0.22, 1.55, 1.99, zp + 0.45, zp + 0.6, j=0.01)
    zbeam = DZ + 7.2
    pts = [(-16.6, 1.77, zp), (-11.0, 16.0, zbeam), (-5.5, 1.77, zp), (0.0, 16.0, zbeam), (5.5, 1.77, zp),
           (11.0, 16.0, zbeam), (16.6, 1.77, zp)]
    nb = 0
    for (xa, ya, za), (xb, yb, zb) in zip(pts, pts[1:]):
        n = 40
        prev = (xa, ya, za)
        for s in range(1, n + 1):
            t = s / n
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            z = za + (zb - za) * t - 0.75 * 4 * t * (1 - t)
            px, py, pz = prev
            zl, zh = min(z, pz) - 0.06, max(z, pz) + 0.06
            bx(p, "gb_black", min(px, x) - 0.05, max(px, x) + 0.05, min(py, y) - 0.05, max(py, y) + 0.05, zl, zh, j=0.02)
            if s < n and s % 4 == 2:
                bx(fx, "gb_black", x - 0.1, x + 0.1, y - 0.1, y + 0.1, z - 0.3, z, j=0.005)
                bx(fx, "gb_neon", x - 0.2, x + 0.2, y - 0.2, y + 0.2, z - 0.68, z - 0.26, j=0.005)
                if nb % 3 == 0:
                    c.light(f"String_{nb:02d}", "PointLight", (x, y, z - 0.5), color="#FFD27A", brightness=0.35, rng=7)
                nb += 1
            prev = (x, y, z)


# ============================================================================= mobiliario
def umbrella_table(c, p, x, y):
    bx = G.bx
    I.round_table(p, x, y, z=DZ, top="gb_wood_l", r=1.45)
    for face, (dx, dy) in (("-x", (-2.2, 0.0)), ("+x", (2.2, 0.0)), ("-y", (0.0, -2.2))):
        I.bistro_chair(p, x + dx, y + dy, face, z=DZ, seat="gb_wood_l", frame="gb_black")
    zc = DZ + 5.0
    bx(p, "gb_black", x - 0.1, x + 0.1, y - 0.1, y + 0.1, DZ + 2.9, zc + 1.6, j=0.01)
    sw = 0.66  # listras oliva/creme alinhadas entre os degraus da copa
    for k in range(6):
        r = 3.3 - 0.48 * k
        i = math.floor((3.3 - r) / sw + 1e-6)
        while -3.3 + i * sw < r - 0.01:
            a, b = max(-3.3 + i * sw, -r), min(-3.3 + (i + 1) * sw, r)
            key = "gb_olive" if i % 2 == 0 else "gb_cream"
            if b - a > 0.05:
                bx(p, key, x + a, x + b, y - r, y + r, zc + k * 0.22, zc + k * 0.22 + 0.26, j=0.015)
            i += 1
    for s in range(4):  # franja
        for k in range(9):
            u = -3.3 + k * 0.733
            key = "gb_olive" if (k % 2 == 0) == (s < 2) else "gb_cream"
            drop = 0.5 if k % 2 == 0 else 0.3
            if s == 0:
                bx(p, key, x + u, x + u + 0.7, y - 3.3, y - 3.15, zc - drop, zc + 0.05, j=0.01)
            elif s == 1:
                bx(p, key, x + u, x + u + 0.7, y + 3.15, y + 3.3, zc - drop, zc + 0.05, j=0.01)
            elif s == 2:
                bx(p, key, x - 3.3, x - 3.15, y + u, y + u + 0.7, zc - drop, zc + 0.05, j=0.01)
            else:
                bx(p, key, x + 3.15, x + 3.3, y + u, y + u + 0.7, zc - drop, zc + 0.05, j=0.01)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):  # varetas
        bx(p, "gb_black", x + min(0, dx * 3.1) - 0.04, x + max(0, dx * 3.1) + 0.04,
           y + min(0, dy * 3.1) - 0.04, y + max(0, dy * 3.1) + 0.04, zc - 0.12, zc + 0.02, j=0.005)
    bx(p, "gb_brass", x - 0.2, x + 0.2, y - 0.2, y + 0.2, zc + 1.2, zc + 1.7, j=0.01)
    I.cup_set(p, x + 0.4, y - 0.3, DZ + 3.0)
    I.cup_set(p, x - 0.5, y + 0.4, DZ + 3.0)


def furniture(c):
    p, rng = c.p["Terraco"], c.rng
    bx = G.bx
    for x, y in ((-12.5, 8.0), (-1.5, 9.5), (9.5, 7.5)):
        umbrella_table(c, p, x, y)
    # bar em pe voltado para a vista lateral
    bx(p, "gb_wood_d", 17.2, 18.85, 3.0, 12.6, DZ - 0.05, DZ + 3.2)
    y = 3.05
    while y < 12.5:
        G.fb(p, "gb_wood_l2", "-x", 17.2, y, y + 0.4, -0.06, 0.15, DZ + 0.3, DZ + 3.1, exact=True)
        y += 0.5
    bx(p, "gb_wood_l", 16.8, 18.9, 2.85, 12.75, DZ + 3.15, DZ + 3.45)
    bx(p, "gb_brass", 16.55, 16.7, 3.1, 12.5, DZ + 0.6, DZ + 0.75, j=0.01)
    for yy in (3.3, 12.3):
        bx(p, "gb_brass", 16.6, 17.25, yy - 0.07, yy + 0.07, DZ + 0.6, DZ + 0.75, j=0.01)
    for y in (4.2, 6.6, 9.0, 11.4):
        I.high_stool(p, 15.8, y, z=DZ, seat="gb_wood_l", h=2.9)
    I.cup_set(p, 17.6, 5.0, DZ + 3.45)
    I.cup_set(p, 17.7, 9.6, DZ + 3.45)
    I.plant_pot(c, p, 18.2, 11.8, DZ + 3.45, r=0.3, h=0.45, kind="succulent")
    # sofa de paletes com almofadas + mesa de centro sob a pergola
    x0, x1, y0, y1 = -8.2, 2.0, 28.0, 30.75
    for layer in range(2):
        z = DZ + layer * 0.75
        for xb in (x0 + 0.2, (x0 + x1) / 2 - 0.3, x1 - 0.8):
            for yb in (y0 + 0.1, (y0 + y1) / 2 - 0.3, y1 - 0.7):
                bx(p, "gb_wood_l2", xb, xb + 0.6, yb, yb + 0.6, z, z + 0.45, j=0.01)
        yy = y0
        while yy < y1 - 0.1:
            bx(p, "gb_wood_l", x0, x1, yy, min(yy + 0.45, y1), z + 0.42, z + 0.6, j=0.01)
            yy += 0.55
    bx(p, "gb_wood_l2", x0, x1, y1 - 0.45, y1, DZ + 1.5, DZ + 3.6)
    for k, (key, w) in enumerate((("gb_olive", 3.2), ("gb_cream", 3.2), ("gb_olive", 3.2))):
        xa = x0 + 0.1 + k * 3.35
        bx(p, key, xa, xa + w, y0 + 0.1, y1 - 0.45, DZ + 1.45, DZ + 2.05, j=0.02)
    for k, key in enumerate(("gb_mustard", "gb_brick3", "gb_cream2", "gb_olive_d", "gb_mustard")):
        xa = x0 + 0.4 + k * 1.95
        bx(p, key, xa, xa + 1.35, y1 - 1.0, y1 - 0.45, DZ + 2.0, DZ + 3.3, j=0.02)
    bx(p, "gb_olive_d", -8.4, 2.2, 23.6, 27.4, DZ - 0.02, DZ + 0.06)  # tapete externo listrado
    for k in range(5):
        bx(p, "gb_cream", -8.2 + k * 2.1, -7.3 + k * 2.1, 23.8, 27.2, DZ + 0.02, DZ + 0.14, j=0.01)
    for xb in (-5.3, -2.0):
        for yb in (24.5, 26.1):
            bx(p, "gb_wood_l2", xb, xb + 0.5, yb, yb + 0.5, DZ, DZ + 1.0, j=0.01)
    bx(p, "gb_wood_l", -5.5, -1.3, 24.3, 26.8, DZ + 0.95, DZ + 1.25)
    bx(p, "gb_black", -4.4, -2.6, 25.0, 26.0, DZ + 1.22, DZ + 1.32, j=0.01)
    for k, xx in enumerate((-4.1, -3.6, -3.1)):
        bx(p, "gb_cream", xx - 0.15, xx + 0.15, 25.3, 25.6, DZ + 1.3, DZ + 1.55 + k * 0.15, j=0.01)
        bx(p, "gb_neon", xx - 0.04, xx + 0.04, 25.41, 25.49, DZ + 1.53 + k * 0.15, DZ + 1.7 + k * 0.15, j=0.005)
    I.cup_set(p, -2.0, 25.2, DZ + 1.25)
    c.light("Lounge_Candles", "PointLight", (-3.6, 25.45, DZ + 1.9), color="#FFB46B", brightness=0.3, rng=5)
    # aquecedor tipo cogumelo
    x, y = 3.4, 25.4
    G.disc(p, "gb_black", x, y, 0.85, DZ - 0.02, DZ + 0.5)
    G.disc(p, "gb_steel", x, y, 0.45, DZ + 0.45, DZ + 2.9)
    bx(p, "gb_steel", x - 0.12, x + 0.12, y - 0.12, y + 0.12, DZ + 2.85, DZ + 5.6)
    G.disc(p, "gb_heat", x, y, 0.28, DZ + 5.55, DZ + 6.2)
    for dx, dy in ((0.32, 0), (-0.32, 0), (0, 0.32), (0, -0.32)):
        bx(p, "gb_black", x + dx - 0.04, x + dx + 0.04, y + dy - 0.04, y + dy + 0.04, DZ + 5.5, DZ + 6.25, j=0.005)
    G.disc(p, "gb_steel", x, y, 1.5, DZ + 6.2, DZ + 6.42)
    G.disc(p, "gb_steel", x, y, 1.0, DZ + 6.38, DZ + 6.6)
    bx(p, "gb_brass", x - 0.15, x + 0.15, y - 0.15, y + 0.15, DZ + 6.55, DZ + 6.9, j=0.01)
    c.light("Patio_Heater", "PointLight", (x, y, DZ + 5.8), color="#FF8A3D", brightness=0.8, rng=8)
    _ = rng


# ============================================================================= verde
def herbs(c, p, x0, x1, y0, y1, z):
    rng = c.rng
    axis_x = (x1 - x0) > (y1 - y0)
    u0, u1 = (x0, x1) if axis_x else (y0, y1)
    a = u0 + 0.2
    while a < u1 - 0.5:
        w = rng.uniform(0.6, 1.1)
        b = min(a + w, u1 - 0.2)
        kind = rng.randrange(4)
        h = rng.uniform(0.4, 0.9)
        if axis_x:
            box = (a, b, y0 + 0.2, y1 - 0.2)
        else:
            box = (x0 + 0.2, x1 - 0.2, a, b)
        G.bx(p, G.LEAVES[kind % 3], box[0], box[1], box[2], box[3], z, z + h, j=0.02)
        mx, my = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
        if kind == 0:  # lavanda: espigas roxas
            for dx in (-0.2, 0.15):
                G.bx(p, "gb_leaf3", mx + dx - 0.04, mx + dx + 0.04, my - 0.04, my + 0.04, z + h - 0.1, z + h + 0.45, j=0.005)
                G.bx(p, "gb_lav", mx + dx - 0.09, mx + dx + 0.09, my - 0.09, my + 0.09, z + h + 0.35, z + h + 0.75, j=0.005)
        elif kind == 1:  # florzinhas
            G.bx(p, G.FLOWERS[rng.randrange(3)], mx - 0.15, mx + 0.15, my - 0.15, my + 0.15, z + h - 0.05, z + h + 0.2,
                 j=0.005)
        a = b + 0.05


def planter(c, p, x0, x1, y0, y1, h=1.2):
    G.bx(p, "gb_wood_d2", x0, x1, y0, y1, DZ - 0.05, DZ + h)
    G.bx(p, "gb_wood_d", x0 - 0.08, x1 + 0.08, y0 - 0.08, y1 + 0.08, DZ + h - 0.12, DZ + h + 0.08, j=0.01)
    G.bx(p, "gb_soil", x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15, DZ + h - 0.2, DZ + h + 0.1, j=0.01)
    herbs(c, p, x0, x1, y0, y1, DZ + h + 0.05)


def pot_tree(c, p, x, y, fruit=None):
    bx, rng = G.bx, c.rng
    G.disc(p, "gb_brick3", x, y, 0.85, DZ - 0.02, DZ + 1.6)
    G.disc(p, "gb_brick1", x, y, 0.95, DZ + 1.4, DZ + 1.75)
    bx(p, "gb_soil", x - 0.6, x + 0.6, y - 0.6, y + 0.6, DZ + 1.6, DZ + 1.82, j=0.01)
    bx(p, "gb_wood_d", x - 0.15, x + 0.15, y - 0.15, y + 0.15, DZ + 1.7, DZ + 4.0)
    for k, (w, z0) in enumerate(((0.95, 3.6), (1.15, 4.2), (0.85, 5.0), (0.45, 5.6))):
        bx(p, G.LEAVES[k % 3], x - w, x + w, y - w * 0.9, y + w * 0.9, DZ + z0, DZ + z0 + 0.75, j=0.02)
    if fruit:
        for _k in range(6):
            fx, fy, fz = rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9), rng.uniform(0, 1.3)
            bx(p, fruit, x + fx - 0.15, x + fx + 0.15, y + fy - 0.15, y + fy + 0.15, DZ + 4.0 + fz, DZ + 4.3 + fz, j=0.01)


def greenery(c):
    p = c.p["Terraco"]
    bx, rng = G.bx, c.rng
    planter(c, p, -18.85, -17.4, 3.0, 22.0)  # termina antes da porta da casinha (saida da escada livre)
    planter(c, p, -16.8, 16.8, 1.2, 2.4, h=1.0)
    pot_tree(c, p, -18.0, 2.0, fruit="gb_fl_yel")
    pot_tree(c, p, 18.0, 2.0)
    pot_tree(c, p, 16.8, 18.4)
    # horta em caixotes
    for k in range(3):
        x0 = 6.0 + k * 3.8
        x1 = x0 + 3.4
        y0, y1 = 27.8, 30.6
        bx(p, "gb_wood_l", x0, x1, y0, y1, DZ - 0.02, DZ + 0.2)
        for z in (DZ + 0.2, DZ + 0.75):
            for (a0, a1, b0, b1) in ((x0, x1, y0, y0 + 0.15), (x0, x1, y1 - 0.15, y1), (x0, x0 + 0.15, y0, y1),
                                     (x1 - 0.15, x1, y0, y1)):
                bx(p, "gb_wood_l" if k % 2 else "gb_wood_l2", a0, a1, b0, b1, z, z + 0.45, j=0.01)
        for xx in (x0 + 0.05, x1 - 0.2):
            for yy in (y0 + 0.05, y1 - 0.2):
                bx(p, "gb_wood_d2", xx, xx + 0.15, yy, yy + 0.15, DZ, DZ + 1.3, j=0.01)
        bx(p, "gb_soil", x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15, DZ + 0.15, DZ + 1.0, j=0.01)
        xx = x0 + 0.5
        while xx < x1 - 0.4:
            yy = y0 + 0.6
            while yy < y1 - 0.4:
                if k == 0:  # alface
                    bx(p, "gb_leaf2", xx - 0.32, xx + 0.32, yy - 0.32, yy + 0.32, DZ + 0.95, DZ + 1.35, j=0.01)
                    bx(p, "gb_leaf1", xx - 0.18, xx + 0.18, yy - 0.18, yy + 0.18, DZ + 1.3, DZ + 1.5, j=0.01)
                elif k == 1:  # tomate
                    bx(p, "gb_leaf3", xx - 0.06, xx + 0.06, yy - 0.06, yy + 0.06, DZ + 0.95, DZ + 2.4, j=0.005)
                    bx(p, "gb_leaf1", xx - 0.3, xx + 0.3, yy - 0.3, yy + 0.3, DZ + 1.6, DZ + 2.0, j=0.01)
                    bx(p, "gb_fl_red", xx + 0.15, xx + 0.4, yy - 0.12, yy + 0.12, DZ + 1.35, DZ + 1.6, j=0.01)
                else:  # cenoura
                    bx(p, "gb_brick3", xx - 0.1, xx + 0.1, yy - 0.1, yy + 0.1, DZ + 0.92, DZ + 1.05, j=0.005)
                    bx(p, "gb_leaf2", xx - 0.15, xx + 0.15, yy - 0.06, yy + 0.06, DZ + 1.0, DZ + 1.5, j=0.005)
                yy += 0.9
            xx += 0.95
        bx(p, "gb_wood_l2", x0 + 0.3, x0 + 0.38, y0 - 0.02, y0 + 0.06, DZ + 0.9, DZ + 1.8, j=0.005)
        bx(p, "gb_cream", x0 + 0.2, x0 + 0.5, y0 - 0.06, y0 + 0.02, DZ + 1.5, DZ + 1.75, j=0.005)
    _ = rng


# ============================================================================= extras
def extras(c):
    p, rng = c.p["Terraco"], c.rng
    bx = G.bx
    # porta da casinha (aberta) + arandela + quadro-negro Happy Hour
    G.fb(p, "gb_wood_d", "-y", 26.2, -19.0, -18.75, -1.05, 0.3, DZ - 0.02, DZ + 7.05, j=0.01)
    G.fb(p, "gb_wood_d", "-y", 26.2, -15.25, -15.0, -1.05, 0.3, DZ - 0.02, DZ + 7.05, j=0.01)
    G.fb(p, "gb_wood_d", "-y", 26.2, -19.0, -15.0, -1.04, 0.31, DZ + 6.75, DZ + 7.3, j=0.01)
    bx(p, "gb_olive", -15.3, -15.05, 22.3, 26.1, DZ + 0.05, DZ + 6.7)
    bx(p, "gb_glass", -15.33, -15.02, 22.8, 25.6, DZ + 3.8, DZ + 6.2, j=0.01)
    bx(p, "gb_brass", -15.45, -15.28, 22.6, 22.75, DZ + 3.2, DZ + 3.4, j=0.01)
    G.fb(p, "gb_black", "-y", 26.2, -13.95, -13.55, 0.0, 0.3, DZ + 7.4, DZ + 8.0, j=0.01)
    G.fb(p, "gb_lamp", "-y", 26.2, -14.0, -13.5, 0.25, 0.7, DZ + 7.0, DZ + 7.45, j=0.01)
    c.light("Stairhouse_Lamp", "PointLight", (-13.75, 25.4, DZ + 7.2), brightness=0.8, rng=10)
    x0, x1, z0, z1 = -14.6, -10.0, DZ + 2.2, DZ + 5.4
    G.fb(p, "gb_wood_d", "-y", 26.2, x0, x1, 0.05, 0.3, z0, z1, j=0.01)
    G.fb(p, "gb_chalk", "-y", 26.2, x0 + 0.2, x1 - 0.2, 0.2, 0.4, z0 + 0.2, z1 - 0.2, j=0.01)
    fp = 26.2 - 0.4
    G.text(p, "gb_chalkw", "-y", fp, (x0 + x1) / 2, z1 - 1.0, "HAPPY HOUR", 0.105, -0.02, 0.04, pz=0.12)
    G.text(p, "gb_mustard", "-y", fp, (x0 + x1) / 2, z0 + 1.15, "17H-19H", 0.14, -0.02, 0.04)
    for k in range(4):
        G.ex(p, "gb_chalkw", x0 + 0.6 + k * 0.9, x0 + 0.85 + k * 0.9, fp - 0.04, fp + 0.02, z0 + 0.5, z0 + 0.58)
    # caixa d'agua sobre a casinha, escada marinheiro, respiro
    zr = 24.95
    bx(p, "gb_black", -18.0, -13.4, 27.4, 31.0, zr, zr + 0.4)
    bx(p, "gb_cream2", -18.2, -13.2, 27.2, 31.2, zr + 0.35, zr + 3.4)
    for zz in (zr + 1.0, zr + 2.3):
        bx(p, "gb_black", -18.25, -13.15, 27.15, 31.25, zz, zz + 0.18, j=0.01)
    bx(p, "gb_cream", -17.9, -13.5, 27.5, 30.9, zr + 3.35, zr + 3.65, j=0.01)
    bx(p, "gb_black", -16.0, -15.4, 28.9, 29.5, zr + 3.6, zr + 3.9, j=0.01)
    for yy in (27.8, 28.8):
        bx(p, "gb_black", -9.4, -9.25, yy - 0.06, yy + 0.06, DZ + 0.5, zr + 0.4, j=0.005)
    z = DZ + 1.0
    while z < zr:
        bx(p, "gb_black", -9.35, -9.2, 27.75, 28.85, z, z + 0.1, j=0.005)
        z += 0.9
    bx(p, "gb_steel", -11.5, -11.0, 30.0, 30.5, zr - 0.1, zr + 1.6)
    bx(p, "gb_steel", -11.7, -10.8, 29.8, 30.7, zr + 1.55, zr + 1.8)
    # claraboia
    bx(p, "gb_brick1", 8.0, 12.0, 20.8, 24.6, DZ - 0.05, DZ + 0.9)
    bx(p, "gb_conc", 7.85, 12.15, 20.65, 24.75, DZ + 0.85, DZ + 1.05, j=0.01)
    bx(p, "gb_glass", 8.2, 11.8, 21.0, 24.4, DZ + 1.0, DZ + 1.4, j=0.01)
    bx(p, "gb_glass", 8.8, 11.2, 21.6, 23.8, DZ + 1.35, DZ + 1.75, j=0.01)
    bx(p, "gb_olive", 9.92, 10.08, 21.0, 24.4, DZ + 1.0, DZ + 1.8, j=0.01)
    bx(p, "gb_olive", 8.2, 11.8, 22.62, 22.78, DZ + 1.0, DZ + 1.6, j=0.01)
    _ = rng


# ============================================================================= escada de incendio
def fire_escape(c):
    """Escada metalica externa: lance A (chao -> patamar sobre a porta de servico), lance B (-> terraco)."""
    p = c.p["Terraco_Gradil"]
    bx = G.bx
    # lance A: x 20.7..23.0, sobe +y de y=16 (z 0.3) ate o patamar (z 8.85)
    zl = 8.85
    for k in range(9):
        top = 0.3 + (zl - 0.3) * (k + 1) / 9
        y0, y1 = 16.0 + k, 17.0 + k
        bx(p, "gb_black", 20.85, 22.85, y0, y1 + 0.05, top - 0.12, top)
        for xs in (20.7, 22.88):
            bx(p, "gb_black", xs, xs + 0.15, y0 - 0.05, y1 + 0.05, top - 0.95, top + 0.05)
        bx(p, "gb_black", 22.9, 23.05, y0, y1 + 0.05, top + 2.9, top + 3.08, j=0.01)
        bx(p, "gb_black", 22.92, 23.03, y0 + 0.4, y0 + 0.52, top, top + 3.0, j=0.005)
    # patamar sobre a porta de servico
    bx(p, "gb_black", 20.5, 25.6, 25.0, 30.8, zl - 0.2, zl)
    for x in (21.0, 22.0, 23.0, 24.0, 25.0):
        bx(p, "gb_conc_d", x - 0.3, x + 0.3, 25.1, 30.7, zl - 0.06, zl + 0.07, j=0.01)
    for (x, y) in ((25.4, 25.2), (25.4, 29.6)):
        bx(p, "gb_black", x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.2, zl - 0.15)
        bx(p, "gb_conc", x - 0.35, x + 0.35, y - 0.35, y + 0.35, 0.15, 0.45)
    for y in (26.0, 29.8):
        bx(p, "gb_black", 20.15, 20.55, y - 0.1, y + 0.1, zl - 1.0, zl - 0.15, j=0.01)
    _rail(p, (25.5, 25.62), (25.0, 30.8), zl)
    _rail(p, (20.5, 25.6), (30.68, 30.8), zl)
    # lance B: x 23.2..25.5, sobe -y de y=25 (patamar) ate y=17 (z 16.2)
    n = 8
    for k in range(n):
        top = zl + (DZ - zl) * (k + 1) / n
        y0, y1 = 24.0 - k, 25.0 - k
        bx(p, "gb_black", 23.35, 25.35, y0 - 0.05, y1, top - 0.12, top)
        for xs in (23.2, 25.38):
            bx(p, "gb_black", xs, xs + 0.15, y0 - 0.05, y1 + 0.05, top - 0.95, top + 0.05)
        bx(p, "gb_black", 25.4, 25.55, y0 - 0.05, y1, top + 2.9, top + 3.08, j=0.01)
        bx(p, "gb_black", 25.42, 25.53, y0 + 0.4, y0 + 0.52, top, top + 3.0, j=0.005)
    # plataforma no nivel do terraco, ligada ao portao
    bx(p, "gb_black", 20.4, 25.6, 13.0, 17.05, DZ - 0.2, DZ)
    for x in (21.0, 22.0, 23.0, 24.0, 25.0):
        bx(p, "gb_conc_d", x - 0.3, x + 0.3, 13.1, 16.95, DZ - 0.06, DZ + 0.07, j=0.01)
    for (x, y) in ((25.4, 13.2), (25.4, 16.8)):
        bx(p, "gb_black", x - 0.15, x + 0.15, y - 0.15, y + 0.15, 0.2, DZ - 0.15)
        bx(p, "gb_conc", x - 0.35, x + 0.35, y - 0.35, y + 0.35, 0.15, 0.45)
    _rail(p, (25.5, 25.62), (13.0, 17.05), DZ)
    _rail(p, (20.8, 25.6), (12.95, 13.07), DZ)
    for zz in (4.0, 11.0):
        bx(p, "gb_black", 25.3, 25.5, 13.2, 16.8, zz, zz + 0.2, j=0.01)  # travamento
    # placa SAIDA no portao
    bx(p, "gb_olive", 19.35, 19.65, 13.9, 15.1, PZ + 2.4, PZ + 3.0, j=0.01)
    G.text(p, "gb_cream", "+x", 19.65, 14.5, PZ + 2.55, "SAIDA", 0.06, -0.02, 0.03)
    # ar-condicionado na lateral direita
    q = c.p["FachadaLateral"]
    bx(q, "gb_cream2", 20.1, 21.6, 10.6, 13.0, 11.0, 12.8)
    for k in range(6):
        bx(q, "gb_black", 21.55, 21.65, 10.8 + k * 0.36, 11.0 + k * 0.36, 11.2, 12.6, j=0.005)
    bx(q, "gb_black", 20.1, 21.7, 10.8, 10.95, 10.6, 11.05, j=0.01)
    bx(q, "gb_black", 20.1, 21.7, 12.65, 12.8, 10.6, 11.05, j=0.01)
    bx(q, "gb_steel", 20.15, 20.35, 12.5, 12.7, 3.0, 11.0, j=0.005)
    _ = math


def _rail(p, xr, yr, z):
    x0, x1 = xr
    y0, y1 = yr
    G.bx(p, "gb_black", x0, x1, y0, y1, z + 3.0, z + 3.18, j=0.01)
    G.bx(p, "gb_black", x0, x1, y0, y1, z + 1.5, z + 1.6, j=0.01)
    if (x1 - x0) > (y1 - y0):
        u = x0 + 0.1
        while u < x1:
            G.bx(p, "gb_black", u, u + 0.12, y0, y1, z, z + 3.05, j=0.005)
            u += 1.0
    else:
        u = y0 + 0.1
        while u < y1:
            G.bx(p, "gb_black", x0, x1, u, u + 0.12, z, z + 3.05, j=0.005)
            u += 1.0
