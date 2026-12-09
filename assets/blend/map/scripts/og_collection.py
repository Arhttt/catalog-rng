"""Sala da Colecao OG (ala esquerda da Biblioteca): itens historicos do Roblox em voxel.

Ala: x -44.5..-26 (parede do salao em x -26 com passagem y 14..40), y 11.5..42.5, piso z=1,
lareira na parede oeste (y 22.5..31.5, consolo ate z 7.7), janelas z 4..10.
"""

import og_items as og

lb = og.lb
X0, X1, Y0, Y1 = -44.5, -26.0, 11.5, 42.5
XC = (X0 + X1) / 2
TOWER_W, TOWER_D = 3.3, 2.2
FRONT = {"-y": (0, 1, 0), "+y": (0, -1, 0), "-x": (1, 0, 0), "+x": (-1, 0, 0)}


def _slot(slots, item, kind, x, y, z, face, s):
    """Lugar de um item REAL do catalogo (inserido no Studio). kind: 'head' (z = base da cabeca) ou 'rest'."""
    slots.append({"item": item, "kind": kind, "pos": (x, y, z), "front": FRONT[face], "scale": round(s, 3)})


# ----------------------------------------------------------------------------- texto em pixels (exato)
def text(p, key, face, fp, uc, z0, txt, px, n0, n1, font):
    """Texto 3x5 com caixas exatas (sem empurrao); espelha em +y/-x para ler da esquerda p/ direita."""
    total = (sum(len(font[c][0]) for c in txt) + len(txt) - 1) * px
    flip = face in ("+y", "-x")
    u = uc + total / 2 if flip else uc - total / 2
    for c in txt:
        rows = font[c]
        wd = len(rows[0])
        for r, row in enumerate(rows):
            k = 0
            while k < wd:
                if row[k] != "1":
                    k += 1
                    continue
                e = k
                while e < wd and row[e] == "1":
                    e += 1
                ua, ub = (u - e * px, u - k * px) if flip else (u + k * px, u + e * px)
                zz = z0 + (4 - r) * px
                _fb(p, key, face, fp, ua, ub, n0, n1, zz, zz + px)
                k = e
        u += -(wd + 1) * px if flip else (wd + 1) * px


def _fb(p, key, face, fp, u0, u1, n0, n1, z0, z1, exact=True):
    if face == "-y":
        p.box(key, u0, u1, fp - n1, fp - n0, z0, z1, exact=exact)
    elif face == "+y":
        p.box(key, u0, u1, fp + n0, fp + n1, z0, z1, exact=exact)
    elif face == "-x":
        p.box(key, fp - n1, fp - n0, u0, u1, z0, z1, exact=exact)
    else:
        p.box(key, fp + n0, fp + n1, u0, u1, z0, z1, exact=exact)


def _label(p, x, y, face, name, a_half, b_front, z0, z1, font, key="slate2"):
    """Plaquinha escura com nome dourado na frente (-b) de um objeto."""
    lb(p, key, x, y, face, -a_half, a_half, b_front - 0.25, b_front + 0.1, z0, z1, exact=True)
    px = min(0.09, (2 * a_half - 0.2) / (4 * len(name) - 1))
    fx, fy = og._loc(x, y, face, 0.0, b_front - 0.25)
    fdir = {"+y": "-y", "-y": "+y", "+x": "-x", "-x": "+x"}[face]  # frente = oposto do fundo
    fp = fy if fdir in ("-y", "+y") else fx
    uc = fx if fdir in ("-y", "+y") else fy
    text(p, "gold", fdir, fp, uc, (z0 + z1) / 2 - 2.5 * px, name, px, -0.02, 0.06, font)


# ----------------------------------------------------------------------------- moveis
def _pedestal(p, x, y, face, name, font, h=3.7):
    lb(p, "stone_d", x, y, face, -1.45, 1.45, -1.45, 1.45, 1.0, 1.35)
    lb(p, "slate1", x, y, face, -1.3, 1.3, -1.3, 1.3, 1.35, h)
    lb(p, "gold", x, y, face, -1.38, 1.38, -1.38, 1.38, h - 0.5, h - 0.3)
    lb(p, "stone_l", x, y, face, -1.45, 1.45, -1.45, 1.45, h, h + 0.3)
    _label(p, x, y, face, name, 1.2, -1.35, 2.0, 2.75, font)
    return h + 0.3


def _tower(p, x, y, face, title, items, font, back="velvet"):
    """Estante-vitrine com armario na base e 3 nichos iluminados."""
    hw, hb = TOWER_W / 2, TOWER_D / 2
    lb(p, "wood", x, y, face, -hw - 0.05, hw + 0.05, -hb - 0.08, hb, 1.0, 1.35)
    for sg in (-1, 1):
        a0, a1 = sorted((sg * (hw - 0.3), sg * hw))
        lb(p, "wood", x, y, face, a0, a1, -hb, hb, 1.3, 12.6)
    lb(p, back, x, y, face, -hw + 0.25, hw - 0.25, hb - 0.2, hb, 1.3, 12.6)
    lb(p, "wood_m", x, y, face, -hw + 0.3, hw - 0.3, -hb, hb - 0.2, 1.3, 3.6)  # armario
    lb(p, "wood", x, y, face, -0.04, 0.04, -hb - 0.08, -hb + 0.1, 1.5, 3.4)
    for sg in (-1, 1):
        lb(p, "wood_l", x, y, face, sg * 0.75 - 0.5, sg * 0.75 + 0.5, -hb - 0.08, -hb + 0.1, 1.7, 3.2)
        lb(p, "gold", x, y, face, sg * 0.22 - 0.08, sg * 0.22 + 0.08, -hb - 0.2, -hb + 0.1, 2.35, 2.6)
    levels = (3.6, 6.6, 9.6, 12.35)
    for k, s0 in enumerate(levels):
        lb(p, "wood_l", x, y, face, -hw + 0.25, hw - 0.25, -hb, hb - 0.15, s0, s0 + 0.25)
        lb(p, "gold", x, y, face, -hw + 0.3, hw - 0.3, -hb - 0.08, -hb + 0.06, s0 + 0.04, s0 + 0.2)
        if k:  # fita de luz sob a prateleira de cima
            lb(p, "lamp", x, y, face, -hw + 0.35, hw - 0.35, -hb + 0.1, -hb + 0.35, s0 - 0.12, s0 + 0.02)
    lb(p, "wood_m", x, y, face, -hw - 0.15, hw + 0.15, -hb - 0.15, hb, 12.6, 12.95)
    lb(p, "wood", x, y, face, -hw - 0.25, hw + 0.25, -hb - 0.25, hb, 12.95, 13.2)
    _label(p, x, y, face, title, hw - 0.25, -hb - 0.2, 12.63, 13.17, font, key="slate1")
    tags = ("r_rare", "r_epic", "r_legend")
    for k, fn in enumerate(items):
        zt = levels[k] + 0.25
        ix, iy = og._loc(x, y, face, 0.0, -0.15)
        fn(p, ix, iy, face, zt)
        lb(p, tags[k], x, y, face, -0.18, 0.18, -hb - 0.18, -hb + 0.02, zt - 0.02, zt + 0.16)


def _credenza(p, xa, xb, y, face, items, font):
    """Aparador baixo sob a janela, com os itens em cima."""
    xc, hw = (xa + xb) / 2, (xb - xa) / 2
    hb = 0.9
    lb(p, "wood", xc, y, face, -hw, hw, -hb, hb, 1.0, 1.3)
    lb(p, "wood_m", xc, y, face, -hw + 0.1, hw - 0.1, -hb + 0.05, hb, 1.3, 3.4)
    n = len(items)
    for k in range(n):
        a = -hw + (k + 0.5) * 2 * hw / n
        lb(p, "wood_l", xc, y, face, a - hw / n + 0.25, a + hw / n - 0.25, -hb - 0.06, -hb + 0.1, 1.6, 3.1)
        lb(p, "gold", xc, y, face, a - 0.12, a + 0.12, -hb - 0.18, -hb + 0.05, 2.7, 2.9)
    lb(p, "wood_l", xc, y, face, -hw - 0.15, hw + 0.15, -hb - 0.15, hb, 3.4, 3.7)
    lb(p, "velvet", xc, y, face, -hw + 0.2, hw - 0.2, -hb + 0.1, hb - 0.15, 3.68, 3.76)
    tags = ("r_uncommon", "r_mythic", "r_godly")
    for k, fn in enumerate(items):
        a = -hw + (k + 0.5) * 2 * hw / n
        ix, iy = og._loc(xc, y, face, a, 0.0)
        fn(p, ix, iy, face, 3.74)
        lb(p, tags[k], xc, y, face, a - 0.18, a + 0.18, -hb - 0.25, -hb - 0.05, 3.55, 3.72)


def _window_seat(p, y0, y1):
    p.box("wood_m", X0, X0 + 1.6, y0, y1, 1.0, 2.4)
    p.box("wood_l", X0, X0 + 1.75, y0 - 0.1, y1 + 0.1, 2.35, 2.55)
    p.box("velvet", X0 + 0.05, X0 + 1.5, y0 + 0.1, y1 - 0.1, 2.5, 2.85)
    p.box("purple", X0 + 0.05, X0 + 0.55, y0 + 0.3, y0 + 1.5, 2.8, 3.9)
    p.box("blue", X0 + 0.05, X0 + 0.55, y1 - 1.5, y1 - 0.3, 2.8, 3.9)


# ----------------------------------------------------------------------------- paredes especiais
def _portrait_frame(p):
    """Moldura do quadro do BRksthur sobre a lareira (tela = objeto SM_LM_Library_OwnerPortrait)."""
    fp, u0, u1, z0, z1, bw = X0, 23.8, 30.2, 9.2, 13.2, 0.55
    _fb(p, "wood", "+x", fp, u0 - 0.2, u1 + 0.2, -0.05, 0.2, z0 - 0.2, z1 + 0.2, exact=False)
    for a, b, c, d in ((u0 - bw, u1 + bw, z1, z1 + bw), (u0 - bw, u1 + bw, z0 - bw, z0),
                       (u0 - bw, u0, z0, z1), (u1, u1 + bw, z0, z1)):
        _fb(p, "gold", "+x", fp, a, b, -0.05, 0.75, c, d, exact=False)
    for uu in (u0 - bw / 2, u1 + bw / 2):
        for zz in (z0 - bw / 2, z1 + bw / 2):
            _fb(p, "r_legend", "+x", fp, uu - 0.38, uu + 0.38, 0.6, 0.95, zz - 0.38, zz + 0.38, exact=False)
    uc, zt = (u0 + u1) / 2, z1 + bw
    _fb(p, "gold", "+x", fp, uc - 0.9, uc + 0.9, 0.0, 0.6, zt - 0.05, zt + 0.35, exact=False)
    for du, top in ((-0.75, 0.75), (0.0, 1.0), (0.75, 0.75)):
        _fb(p, "gold", "+x", fp, uc + du - 0.15, uc + du + 0.15, 0.1, 0.5, zt + 0.3, zt + top, exact=False)
    for du, key in ((-0.45, "r_rare"), (0.0, "r_mythic"), (0.45, "r_uncommon")):
        _fb(p, key, "+x", fp, uc + du - 0.12, uc + du + 0.12, 0.5, 0.72, zt + 0.05, zt + 0.28, exact=False)
    for uu in (u0 + 1.0, u1 - 1.0):  # luminarias de quadro
        _fb(p, "iron", "+x", fp, uu - 0.08, uu + 0.08, 0.6, 1.5, zt - 0.1, zt + 0.08, exact=False)
        _fb(p, "gold", "+x", fp, uu - 0.6, uu + 0.6, 1.3, 1.65, zt - 0.3, zt - 0.05, exact=False)
        _fb(p, "lamp", "+x", fp, uu - 0.5, uu + 0.5, 1.35, 1.6, zt - 0.4, zt - 0.27, exact=False)


def _mantel(p, font):
    # plaquinha com o nome do dono em pe sobre o consolo
    p.box("wood_m", -43.3, -42.3, 24.6, 29.4, 7.65, 7.9)
    p.box("slate1", -43.0, -42.6, 24.8, 29.2, 7.85, 8.75, exact=True)
    text(p, "gold", "+x", -42.6, 27.0, 8.02, "BRKSTHUR", 0.11, -0.02, 0.06, font)
    for yy in (23.2, 30.8):  # castical
        p.box("gold", -43.4, -42.8, yy - 0.3, yy + 0.3, 7.65, 7.85)
        p.box("gold", -43.2, -43.0, yy - 0.1, yy + 0.1, 7.8, 8.6)
        p.box("white", -43.25, -42.95, yy - 0.15, yy + 0.15, 8.55, 9.3)
        p.box("lamp", -43.15, -43.05, yy - 0.05, yy + 0.05, 9.25, 9.55)


def _entrance_sign(p, font):
    """Placa 'COLECAO OG' e cortinas no lado do salao (parede x -26..-24.5)."""
    fp = -24.5
    p.box("wood", fp, fp + 0.4, 15.5, 38.5, 12.3, 15.6, exact=True)
    for z0, z1 in ((12.1, 12.4), (15.5, 15.8)):
        p.box("gold", fp, fp + 0.55, 15.3, 38.7, z0, z1)
    for y0, y1 in ((15.3, 15.6), (38.4, 38.7)):
        p.box("gold", fp, fp + 0.55, y0, y1, 12.3, 15.6)
    text(p, "gold", "+x", fp + 0.4, 27.0, 12.65, "COLECAO OG", 0.55, -0.02, 0.1, font)
    for ya, yb in ((13.2, 14.6), (39.4, 40.8)):
        for k in range(4):  # dobras
            y0 = ya + k * (yb - ya) / 4
            p.box("velvet" if k % 2 == 0 else "cred", fp, fp + (0.7 if k % 2 == 0 else 0.55), y0, y0 + (yb - ya) / 4 + 0.02,
                  1.0, 12.2)
        p.box("gold", fp, fp + 0.85, ya - 0.05, yb + 0.05, 4.8, 5.2)
    p.box("velvet", fp, fp + 0.8, 13.2, 40.8, 11.1, 12.25)
    p.box("gold", fp, fp + 0.85, 13.2, 40.8, 10.95, 11.15)


def _beams_and_spots(p, targets):
    for yb in (20.6, 33.4):  # sem viga no meio: passaria pela moldura do quadro
        p.box("timber", X0, X1, yb - 0.35, yb + 0.35, 13.25, 14.0)
    for tx, ty in targets:
        yb = min((20.6, 33.4), key=lambda v: abs(v - ty))
        p.box("iron", tx - 0.3, tx + 0.3, yb - 0.3, yb + 0.3, 12.5, 13.3)
        p.box("lamp", tx - 0.22, tx + 0.22, yb - 0.22, yb + 0.22, 12.38, 12.52)


# ----------------------------------------------------------------------------- montagem
def build(p, rng, extras):
    font, voxel_disc = extras["font"], extras["voxel_disc"]
    # passadeira da entrada ate a lareira
    p.box("velvet", -41.3, X1, 25.6, 28.4, 1.1, 1.22)
    for y0, y1 in ((25.3, 25.6), (28.4, 28.7)):
        p.box("gold", -41.3, X1, y0, y1, 1.1, 1.24)
    for k in range(6):
        gx = -40.0 + 2.6 * k
        p.box("gold", gx - 0.3, gx + 0.3, 26.7, 27.3, 1.15, 1.3)
    # estatua do Noob no centro, acenando para quem entra
    voxel_disc(p, "stone_l", XC, 27.0, 2.3, 1.0, 1.5)
    voxel_disc(p, "gold", XC, 27.0, 2.05, 1.45, 1.62)
    voxel_disc(p, "slate1", XC, 27.0, 1.85, 1.55, 1.9)
    og.noob_statue(p, XC, 27.0, "-x", 1.88)
    p.box("stone_l", XC + 2.0, XC + 2.45, 25.9, 28.1, 1.0, 2.5, exact=True)
    text(p, "gold", "+x", XC + 2.45, 27.0, 1.65, "NOOB", 0.12, -0.02, 0.06, font)
    # bustos herois
    busts = ((XC - 4.05, 20.6, "-y", "DOMINUS"), (XC + 4.05, 20.6, "-y", "VALKYRIE"),
             (XC - 4.05, 33.4, "+y", "FEDORA"), (XC + 4.05, 33.4, "+y", "DOMINO"))
    slots = []
    for bx, by, face, name in busts:
        top = _pedestal(p, bx, by, face, name, font)
        if name == "DOMINO":  # item real: Domino Crown
            _slot(slots, "Domino Crown", "rest", bx, by, og.cushion(p, bx, by, face, top), face, 1.0)
            continue
        hz = og.bust_form(p, bx, by, face, top)
        og.head(p, bx, by, face, hz, decal=name != "DOMINUS")
        if name == "DOMINUS":
            og.dominus(p, bx, by, face, hz)
        elif name == "VALKYRIE":
            _slot(slots, "Valkyrie Helm", "head", bx, by, hz, face, 1.0)
        else:
            _slot(slots, "Purple Sparkle Time Fedora", "head", bx, by, hz, face, 1.0)

    # estantes tematicas nos cantos (frente para dentro da sala)
    def real_head(item, s=0.75):
        """Cabeca classica num suporte; o acessorio real e encaixado nela no Studio."""
        def f(p_, x, y, face, z):
            hz = og.stand(p_, x, y, face, z, 0.7)
            og.head(p_, x, y, face, hz, s=s)
            _slot(slots, item, "head", x, y, hz, face, s)
        return f

    def real_rest(item, s=0.85):
        """Suporte dourado; o item real fica apoiado no topo."""
        def f(p_, x, y, face, z):
            _slot(slots, item, "rest", x, y, og.stand(p_, x, y, face, z, 0.8), face, s)
        return f

    tx0, tx1 = X0 + TOWER_W / 2, X1 - TOWER_W / 2
    ys, yn = Y0 + TOWER_D / 2, Y1 - TOWER_D / 2
    _tower(p, tx0, ys, "-y", "DOMINUS", [real_head("Dominus Frigidus"), real_head("Dominus Infernus"),
                                         real_head("Dominus Astra")], font)
    _tower(p, tx1, ys, "-y", "FEDORAS", [real_rest("Red Sparkle Time Fedora"), real_rest("Green Sparkle Time Fedora"),
                                         real_rest("Blue Sparkle Time Fedora")], font, back="slate1")
    _tower(p, tx0, yn, "+y", "CLASSICOS", [real_rest("Builders Club Hard Hat"), real_rest("Classic ROBLOX Fedora"),
                                           real_head("Clockwork's Shades")], font, back="slate1")
    _tower(p, tx1, yn, "+y", "GEARS", [lambda p_, x, y, f, z: og.bloxy_cola(p_, x, y, f, z, 0.9),
                                       lambda p_, x, y, f, z: og.gravity_coil(p_, x, y, f, z, 0.9),
                                       lambda p_, x, y, f, z: og.tix(p_, x, y, f, z, 0.85)], font)
    # aparadores sob as janelas sul e norte
    ca, cb = X0 + TOWER_W + 0.2, X1 - TOWER_W - 0.2
    _credenza(p, ca, cb, Y0 + 0.9, "-y", [og.witches_brew, og.rainbow_carpet, og.bloxy_trophy], font)

    def pal(p_, x, y, face, z):
        hz = og.stand(p_, x, y, face, z, 0.8)
        og.head(p_, x, y, face, hz, s=0.85)
        og.pal_hair(p_, x, y, face, hz, s=0.85)

    _credenza(p, ca, cb, Y1 - 0.9, "+y", [og.linked_sword, og.headless, pal], font)
    # parede oeste: armas classicas, assentos nas janelas, quadro do dono
    og.ban_hammer(p, X0 + 0.42, 21.4, "-x", 4.3, 0.95)
    og.rocket_launcher(p, X0 + 0.42, 32.75, "-x", 4.3, 0.95)
    _window_seat(p, 14.2, 19.8)
    _window_seat(p, 34.2, 39.8)
    _portrait_frame(p)
    _mantel(p, font)
    _entrance_sign(p, font)
    targets = [(bx, by) for bx, by, _, _ in busts] + [(XC, 20.6), (XC, 33.4)]
    _beams_and_spots(p, targets)
    # luzes para recriar no Studio (local, studs/1.1)
    lights = [{"name": f"Spot_Bust_{n}", "type": "SpotLight", "pos": (bx, by, 12.3), "target": (bx, by, 6.0)}
              for bx, by, _, n in busts]
    for k, yb in enumerate((20.6, 33.4), start=1):
        lights.append({"name": f"Spot_Noob_{k}", "type": "SpotLight", "pos": (XC, yb, 12.3), "target": (XC, 27.0, 5.0)})
    lights.append({"name": "Spot_OwnerPortrait", "type": "SpotLight", "pos": (X0 + 1.5, 27.0, 13.8),
                   "target": (X0, 27.0, 11.2)})
    for k, (x, y) in enumerate(((tx0, ys), (tx1, ys), (tx0, yn), (tx1, yn)), start=1):
        lights.append({"name": f"Point_Tower_{k:02d}", "type": "PointLight", "pos": (x, y, 8.0)})
    return lights, slots
