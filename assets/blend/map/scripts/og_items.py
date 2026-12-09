"""Itens OG historicos do Roblox em voxel (releitura em blocos para a Sala da Colecao da Biblioteca).

Todos os itens usam um frame local: `a` e lateral, `b` aponta para o fundo (`face`), frente = -b.
`jit` pequeno (0.05) no lugar do empurrao padrao de 0.2: detalhe fino nao some dentro da peca vizinha.
"""

J = 0.05  # empurrao maximo dos itens (studs)


def _loc(x, y, face, a, b):
    if face == "+y":
        return x + a, y + b
    if face == "-y":
        return x - a, y - b
    if face == "+x":
        return x + b, y - a
    return x - b, y + a


def lb(p, key, x, y, face, a0, a1, b0, b1, z0, z1, exact=False):
    pts = [_loc(x, y, face, a, b) for a in (a0, a1) for b in (b0, b1)]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    p.box(key, min(xs), max(xs), min(ys), max(ys), z0, z1, exact=exact, jit=J)


# ----------------------------------------------------------------------------- cabeca classica + suportes
def head(p, x, y, face, z, s=1.0, decal=True, key="rb_yellow"):
    """Cabeca R6 classica arredondada com o rosto 'Smile'. Retorna o topo."""
    w, d, h = 0.8 * s, 0.62 * s, 1.35 * s
    lb(p, key, x, y, face, -w, w, -d + 0.14 * s, d - 0.14 * s, z, z + h, exact=True)
    lb(p, key, x, y, face, -w + 0.14 * s, w - 0.14 * s, -d, d, z + 0.08 * s, z + h - 0.08 * s, exact=True)
    lb(p, key, x, y, face, -w + 0.2 * s, w - 0.2 * s, -d + 0.2 * s, d - 0.2 * s, z + h - 0.01, z + h + 0.1 * s, exact=True)
    if decal:
        f0, f1 = -d - 0.05, -d + 0.06
        for a0, a1 in ((-0.42, -0.24), (0.24, 0.42)):
            lb(p, "roof_e", x, y, face, a0 * s, a1 * s, f0, f1, z + 0.72 * s, z + 0.98 * s, exact=True)
        lb(p, "roof_e", x, y, face, -0.36 * s, 0.36 * s, f0, f1, z + 0.32 * s, z + 0.43 * s, exact=True)
        for a0, a1 in ((-0.48, -0.36), (0.36, 0.48)):
            lb(p, "roof_e", x, y, face, a0 * s, a1 * s, f0, f1, z + 0.4 * s, z + 0.56 * s, exact=True)
    return z + h


def bust_form(p, x, y, face, z, s=1.0, key="velvet"):
    """Ombros de manequim + pescoco dourado. Retorna a base da cabeca."""
    lb(p, key, x, y, face, -1.0 * s, 1.0 * s, -0.45 * s, 0.45 * s, z, z + 0.55 * s)
    lb(p, "gold", x, y, face, -0.3 * s, 0.3 * s, -0.3 * s, 0.3 * s, z + 0.5 * s, z + 0.82 * s)
    return z + 0.8 * s


def stand(p, x, y, face, z, s=1.0):
    """Suporte dourado baixo para itens sem cabeca. Retorna o topo."""
    lb(p, "gold", x, y, face, -0.55 * s, 0.55 * s, -0.45 * s, 0.45 * s, z, z + 0.12 * s)
    lb(p, "gold", x, y, face, -0.15 * s, 0.15 * s, -0.15 * s, 0.15 * s, z + 0.1 * s, z + 0.5 * s)
    lb(p, "gold", x, y, face, -0.35 * s, 0.35 * s, -0.3 * s, 0.3 * s, z + 0.48 * s, z + 0.6 * s)
    return z + 0.58 * s


# ----------------------------------------------------------------------------- chapeus de cabeca
def dominus(p, x, y, face, hz, s=1.0, col="dom", trim="gold", gem="r_legend"):
    """Capuz Dominus sobre uma cabeca (desenhe a cabeca com decal=False)."""
    w, d, h, t = 0.8 * s, 0.62 * s, 1.35 * s, 0.18 * s
    lb(p, col, x, y, face, -w - t, w + t, d - 0.1 * s, d + t, hz - 0.15 * s, hz + h + 0.25 * s)
    for sg in (-1, 1):
        a0, a1 = sorted((sg * w, sg * (w + t)))
        lb(p, col, x, y, face, a0, a1, -d - 0.12 * s, d + t, hz - 0.15 * s, hz + h + 0.2 * s)
        b0, b1 = sorted((sg * (w - 0.04 * s), sg * (w + t + 0.05 * s)))
        lb(p, trim, x, y, face, b0, b1, -d - 0.25 * s, -d - 0.05 * s, hz - 0.15 * s, hz + h + 0.25 * s)
    # capuz afunilando em camadas ate a ponta curvada para frente (silhueta de capuz, nao de caixa)
    for k, (dw, f0, z0, z1) in enumerate(((0.0, 0.12, -0.05, 0.3), (0.24, 0.02, 0.25, 0.6), (0.48, -0.1, 0.55, 0.9))):
        lb(p, col, x, y, face, -w - t + dw * s, w + t - dw * s, -d - f0 * s, d + t - 0.06 * k * s,
           hz + h + z0 * s, hz + h + z1 * s)
    lb(p, col, x, y, face, -0.24 * s, 0.24 * s, -d + 0.05 * s, d - 0.1 * s, hz + h + 0.85 * s, hz + h + 1.3 * s)
    lb(p, col, x, y, face, -0.13 * s, 0.13 * s, -d - 0.08 * s, -d + 0.35 * s, hz + h + 1.2 * s, hz + h + 1.5 * s)
    lb(p, trim, x, y, face, -w - t - 0.05 * s, w + t + 0.05 * s, -d - 0.25 * s, -d - 0.05 * s,
       hz + h + 0.05 * s, hz + h + 0.35 * s)
    lb(p, trim, x, y, face, -w - t + 0.19 * s, w + t - 0.19 * s, -d - 0.16 * s, -d + 0.02 * s,
       hz + h + 0.33 * s, hz + h + 0.55 * s)
    lb(p, gem, x, y, face, -0.15 * s, 0.15 * s, -d - 0.36 * s, -d - 0.15 * s, hz + h + 0.08 * s, hz + h + 0.4 * s)
    lb(p, col, x, y, face, -w - t - 0.1 * s, w + t + 0.1 * s, d - 0.05 * s, d + t + 0.12 * s, hz - 0.75 * s, hz + h)
    # rosto na sombra + olhos brilhando
    lb(p, "roof_e", x, y, face, -w + 0.02, w - 0.02, -d - 0.04 * s, -d + 0.2 * s, hz + 0.02, hz + h - 0.04, exact=True)
    for a0, a1 in ((-0.42, -0.2), (0.2, 0.42)):
        lb(p, "lamp", x, y, face, a0 * s, a1 * s, -d - 0.04 * s - 0.1, -d, hz + 0.7 * s, hz + 0.88 * s, exact=True)
    # capa sobre os ombros
    lb(p, col, x, y, face, -w - t - 0.25 * s, w + t + 0.25 * s, -d + 0.05 * s, d + t + 0.15 * s, hz - 0.55 * s, hz - 0.1 * s)


def valkyrie(p, x, y, face, hz, s=1.0, metal="silver", wing="white"):
    """Elmo Valkyrie: prata com aro dourado, protetor de nariz e asas brancas."""
    w, d, h = 0.8 * s, 0.62 * s, 1.35 * s
    lb(p, metal, x, y, face, -w - 0.08 * s, w + 0.08 * s, -d - 0.08 * s, d + 0.08 * s, hz + 1.0 * s, hz + h + 0.12 * s)
    lb(p, metal, x, y, face, -w + 0.1 * s, w - 0.1 * s, -d + 0.1 * s, d - 0.1 * s, hz + h + 0.1 * s, hz + h + 0.32 * s)
    lb(p, "gold", x, y, face, -w - 0.16 * s, w + 0.16 * s, -d - 0.16 * s, d + 0.16 * s, hz + 0.96 * s, hz + 1.12 * s)
    lb(p, "gold", x, y, face, -0.1 * s, 0.1 * s, -d - 0.22 * s, -d + 0.1 * s, hz + h - 0.05 * s, hz + h + 0.34 * s)
    lb(p, metal, x, y, face, -0.09 * s, 0.09 * s, -d - 0.16 * s, -d + 0.05, hz + 0.55 * s, hz + 1.0 * s)
    for sg in (-1, 1):
        for k in range(4):
            a0, a1 = sorted((sg * (w + 0.04 * s), sg * (w + (0.28 + 0.1 * k) * s)))
            lb(p, wing if k < 3 else "white2", x, y, face, a0, a1, (-0.3 + 0.22 * k) * s, (0.12 + 0.24 * k) * s,
               hz + (1.0 + 0.32 * k) * s, hz + (1.42 + 0.36 * k) * s)


def fedora(p, x, y, face, z, s=1.0, col="purple", band="roof_e", sparkle=True):
    """Fedora (Sparkle Time quando sparkle=True). `z` = base da aba."""
    lb(p, col, x, y, face, -1.25 * s, 1.25 * s, -1.05 * s, 1.05 * s, z, z + 0.14 * s)
    for sg in (-1, 1):
        a0, a1 = sorted((sg * 1.08 * s, sg * 1.3 * s))
        lb(p, col, x, y, face, a0, a1, -0.95 * s, 0.95 * s, z + 0.1 * s, z + 0.3 * s)
    lb(p, col, x, y, face, -0.75 * s, 0.75 * s, -0.62 * s, 0.62 * s, z + 0.12 * s, z + 0.85 * s)
    lb(p, band, x, y, face, -0.75 * s - 0.08, 0.75 * s + 0.08, -0.62 * s - 0.08, 0.62 * s + 0.08, z + 0.14 * s, z + 0.36 * s)
    lb(p, col, x, y, face, -0.6 * s, 0.6 * s, -0.42 * s, 0.5 * s, z + 0.84 * s, z + 0.98 * s)
    lb(p, col, x, y, face, -0.12 * s, 0.12 * s, -0.66 * s, -0.4 * s, z + 0.5 * s, z + 0.9 * s)  # pinca da frente
    if sparkle:
        for a, b, zz in ((0.75, -0.25, 0.62), (-0.75, 0.2, 0.5), (0.3, -0.62, 0.7), (-0.4, 0.62, 0.66)):
            ca, cb, cz = a * s + (0.08 if a > 0 else -0.08 if a < 0 else 0), b * s + (0.08 if b > 0 else -0.08), z + zz * s
            lb(p, "lamp", x, y, face, ca - 0.2 * s, ca + 0.2 * s, cb - 0.06 * s, cb + 0.06 * s, cz - 0.06 * s, cz + 0.06 * s)
            lb(p, "lamp", x, y, face, ca - 0.06 * s, ca + 0.06 * s, cb - 0.06 * s, cb + 0.06 * s, cz - 0.2 * s, cz + 0.2 * s)
            lb(p, "white", x, y, face, ca - 0.07 * s, ca + 0.07 * s, cb - 0.1 * s, cb + 0.1 * s, cz - 0.07 * s, cz + 0.07 * s)


def hardhat(p, x, y, face, z, s=1.0, col="rb_yellow"):
    """Capacete do Builders Club."""
    lb(p, col, x, y, face, -0.85 * s, 0.85 * s, -0.75 * s, 0.75 * s, z, z + 0.45 * s)
    lb(p, col, x, y, face, -0.68 * s, 0.68 * s, -0.6 * s, 0.6 * s, z + 0.43 * s, z + 0.75 * s)
    lb(p, col, x, y, face, -0.42 * s, 0.42 * s, -0.38 * s, 0.38 * s, z + 0.73 * s, z + 0.92 * s)
    lb(p, col, x, y, face, -0.13 * s, 0.13 * s, -0.8 * s, 0.8 * s, z + 0.4 * s, z + 1.0 * s)  # crista
    lb(p, col, x, y, face, -0.85 * s, 0.85 * s, -1.18 * s, -0.6 * s, z, z + 0.12 * s)  # aba
    lb(p, "roof_e", x, y, face, -0.2 * s, 0.2 * s, -0.75 * s - 0.1, -0.6 * s, z + 0.18 * s, z + 0.4 * s)


def shades(p, x, y, face, hz, s=1.0, lens="cyan"):
    """Clockwork's Shades sobre uma cabeca com decal."""
    w, d = 0.8 * s, 0.62 * s
    lb(p, "roof_e", x, y, face, -w - 0.02 * s, w + 0.02 * s, -d - 0.14 * s, -d + 0.04, hz + 0.95 * s, hz + 1.06 * s)
    for a0, a1 in ((-0.56, -0.08), (0.08, 0.56)):
        lb(p, lens, x, y, face, a0 * s, a1 * s, -d - 0.12 * s, -d + 0.04, hz + 0.64 * s, hz + 0.97 * s)
        lb(p, "roof_e", x, y, face, a0 * s, a1 * s, -d - 0.13 * s, -d + 0.04, hz + 0.6 * s, hz + 0.67 * s)
    for sg in (-1, 1):
        a0, a1 = sorted((sg * (w - 0.04 * s), sg * (w + 0.07 * s)))
        lb(p, "roof_e", x, y, face, a0, a1, -d - 0.1 * s, d * 0.6, hz + 0.9 * s, hz + 1.02 * s)


def pal_hair(p, x, y, face, hz, s=1.0, col="coffee"):
    w, d, h = 0.8 * s, 0.62 * s, 1.35 * s
    lb(p, col, x, y, face, -w - 0.08 * s, w + 0.08 * s, -d + 0.05 * s, d + 0.1 * s, hz + 0.95 * s, hz + h + 0.22 * s)
    lb(p, col, x, y, face, -w - 0.08 * s, w + 0.08 * s, d - 0.25 * s, d + 0.12 * s, hz + 0.3 * s, hz + h)
    for sg in (-1, 1):
        a0, a1 = sorted((sg * (w - 0.05 * s), sg * (w + 0.1 * s)))
        lb(p, col, x, y, face, a0, a1, -d + 0.05 * s, d + 0.1 * s, hz + 0.5 * s, hz + h)
    for k, zb in enumerate((1.02, 0.92, 1.08, 0.98)):  # franja em mechas
        a0 = -w + 0.05 * s + k * 0.4 * s
        lb(p, col, x, y, face, a0, a0 + 0.42 * s, -d - 0.12 * s, -d + 0.1 * s, hz + zb * s, hz + h + 0.12 * s)


# ----------------------------------------------------------------------------- itens soltos
def cushion(p, x, y, face, z, s=1.0):
    """Almofada de veludo com borlas douradas. Retorna o topo."""
    lb(p, "velvet", x, y, face, -1.1 * s, 1.1 * s, -1.1 * s, 1.1 * s, z, z + 0.45 * s)
    lb(p, "cred", x, y, face, -0.85 * s, 0.85 * s, -0.85 * s, 0.85 * s, z + 0.4 * s, z + 0.55 * s)
    for sa in (-1, 1):
        for sb in (-1, 1):
            lb(p, "gold", x, y, face, sa * 1.1 * s - 0.15 * s, sa * 1.1 * s + 0.15 * s, sb * 1.1 * s - 0.15 * s,
               sb * 1.1 * s + 0.15 * s, z + 0.05 * s, z + 0.4 * s)
    return z + 0.53 * s


def domino_crown(p, x, y, face, z, s=1.0):
    """Domino Crown sobre almofada de veludo."""
    cushion(p, x, y, face, z, s)
    z0, r, t = z + 0.42 * s, 0.8 * s, 0.14 * s
    lb(p, "velvet", x, y, face, -r + t, r - t, -r + t, r - t, z0, z0 + 0.45 * s)
    for sg in (-1, 1):
        b0, b1 = sorted((sg * (r - t), sg * r))
        lb(p, "dom", x, y, face, -r, r, b0, b1, z0, z0 + 0.65 * s)
        lb(p, "dom", x, y, face, b0, b1, -r + t, r - t, z0, z0 + 0.65 * s)
    for ka in (-1, 0, 1):
        for kb in (-1, 0, 1):
            if ka == 0 and kb == 0:
                continue
            ca, cb = ka * (r - t / 2), kb * (r - t / 2)
            top = z0 + (1.1 if ka and kb else 0.95) * s
            lb(p, "dom", x, y, face, ca - 0.12 * s, ca + 0.12 * s, cb - 0.12 * s, cb + 0.12 * s, z0 + 0.6 * s, top)
            lb(p, "white", x, y, face, ca - 0.08 * s, ca + 0.08 * s, cb - 0.08 * s, cb + 0.08 * s, top - 0.02, top + 0.14 * s)
    for side in ("-b", "+b", "-a", "+a"):  # pintas brancas nas paredes
        for u in (-0.45, 0.0, 0.45):
            n0, n1 = -r - 0.1, -r + 0.06
            if side in ("-b", "+b"):
                b0, b1 = (n0, n1) if side == "-b" else (-n1, -n0)
                lb(p, "white", x, y, face, u * s - 0.1 * s, u * s + 0.1 * s, b0, b1, z0 + 0.2 * s, z0 + 0.42 * s)
            else:
                a0, a1 = (n0, n1) if side == "-a" else (-n1, -n0)
                lb(p, "white", x, y, face, a0, a1, u * s - 0.1 * s, u * s + 0.1 * s, z0 + 0.2 * s, z0 + 0.42 * s)


def headless(p, x, y, face, z, s=1.0):
    """Easter egg: ombros e pescoco... sem cabeca. Abobora do Horseman ao lado."""
    hz = bust_form(p, x, y, face, z, s, key="dom")
    lb(p, "gold", x, y, face, -0.34 * s, 0.34 * s, -0.34 * s, 0.34 * s, hz - 0.02, hz + 0.06 * s)
    px = 1.45 * s
    lb(p, "orange", x, y, face, px - 0.45 * s, px + 0.45 * s, -0.4 * s, 0.4 * s, z, z + 0.7 * s)
    lb(p, "orange", x, y, face, px - 0.35 * s, px + 0.35 * s, -0.48 * s, 0.48 * s, z + 0.08 * s, z + 0.62 * s)
    lb(p, "leaf_d", x, y, face, px - 0.08 * s, px + 0.08 * s, -0.08 * s, 0.08 * s, z + 0.68 * s, z + 0.92 * s)
    for a0, a1, z0, z1 in ((-0.28, -0.1, 0.38, 0.52), (0.1, 0.28, 0.38, 0.52), (-0.25, 0.25, 0.16, 0.26)):
        lb(p, "lamp", x, y, face, px + a0 * s, px + a1 * s, -0.48 * s - 0.1, -0.4 * s, z + z0 * s, z + z1 * s)


def linked_sword(p, x, y, face, z, s=1.0):
    """Espada classica (Linked Sword) deitada em um suporte."""
    lb(p, "wood", x, y, face, -1.6 * s, 1.6 * s, -0.5 * s, 0.5 * s, z, z + 0.25 * s)
    zc = z + 0.95 * s
    for a in (-0.9, 0.7):
        lb(p, "gold", x, y, face, a * s - 0.1 * s, a * s + 0.1 * s, -0.1 * s, 0.1 * s, z + 0.2 * s, zc - 0.1 * s)
        lb(p, "gold", x, y, face, a * s - 0.12 * s, a * s + 0.12 * s, -0.25 * s, 0.25 * s, zc - 0.32 * s, zc - 0.16 * s)
    lb(p, "silver", x, y, face, -1.55 * s, 0.95 * s, -0.09 * s, 0.09 * s, zc - 0.2 * s, zc + 0.2 * s)
    lb(p, "silver", x, y, face, -1.8 * s, -1.5 * s, -0.07 * s, 0.07 * s, zc - 0.1 * s, zc + 0.1 * s)
    lb(p, "white", x, y, face, -1.45 * s, 0.85 * s, -0.12 * s, -0.04 * s, zc - 0.03 * s, zc + 0.05 * s)  # fio
    lb(p, "gold", x, y, face, 0.92 * s, 1.08 * s, -0.3 * s, 0.3 * s, zc - 0.45 * s, zc + 0.45 * s)
    lb(p, "cred", x, y, face, 1.05 * s, 1.68 * s, -0.12 * s, 0.12 * s, zc - 0.12 * s, zc + 0.12 * s)
    lb(p, "gold", x, y, face, 1.65 * s, 1.85 * s, -0.17 * s, 0.17 * s, zc - 0.17 * s, zc + 0.17 * s)


def ban_hammer(p, x, y, face, z, s=1.0):
    """Ban Hammer pendurado na parede (face = lado da parede)."""
    lb(p, "wood", x, y, face, -0.95 * s, 0.95 * s, 0.15, 0.42, z, z + 5.4 * s)
    lb(p, "gold", x, y, face, -1.05 * s, 1.05 * s, 0.1, 0.42, z - 0.15 * s, z + 0.1 * s)
    lb(p, "wood_l", x, y, face, -0.13 * s, 0.13 * s, -0.2, 0.18, z + 0.5 * s, z + 4.3 * s)
    for zz in (0.6, 2.4):
        lb(p, "gold", x, y, face, -0.18 * s, 0.18 * s, -0.25, 0.2, z + zz * s, z + (zz + 0.25) * s)
    lb(p, "iron", x, y, face, -0.3 * s, 0.3 * s, -0.12, 0.2, z + 1.4 * s, z + 1.6 * s)  # gancho
    lb(p, "slate2", x, y, face, -0.85 * s, 0.85 * s, -0.45, 0.2, z + 4.1 * s, z + 5.2 * s)
    for sg in (-1, 1):
        a0, a1 = sorted((sg * 0.82 * s, sg * 1.0 * s))
        lb(p, "silver", x, y, face, a0, a1, -0.4, 0.15, z + 4.05 * s, z + 5.25 * s)
    lb(p, "red", x, y, face, -0.35 * s, 0.35 * s, -0.55, -0.3, z + 4.45 * s, z + 4.85 * s)


def rocket_launcher(p, x, y, face, z, s=1.0):
    """Rocket Launcher classico pendurado na parede."""
    lb(p, "wood", x, y, face, -0.95 * s, 0.95 * s, 0.15, 0.42, z, z + 5.4 * s)
    lb(p, "gold", x, y, face, -1.05 * s, 1.05 * s, 0.1, 0.42, z - 0.15 * s, z + 0.1 * s)
    lb(p, "slate3", x, y, face, -0.38 * s, 0.38 * s, -0.5, 0.2, z + 0.6 * s, z + 4.6 * s)
    for zz in (0.6, 4.3):
        lb(p, "iron", x, y, face, -0.46 * s, 0.46 * s, -0.58, 0.2, z + zz * s, z + (zz + 0.32) * s)
    lb(p, "red", x, y, face, -0.2 * s, 0.2 * s, -0.32, 0.0, z + 4.6 * s, z + 5.05 * s)
    lb(p, "white", x, y, face, -0.12 * s, 0.12 * s, -0.26, -0.06, z + 5.0 * s, z + 5.2 * s)
    lb(p, "iron", x, y, face, -0.12 * s, 0.12 * s, -0.95, -0.45, z + 1.9 * s, z + 2.7 * s)  # punho
    lb(p, "iron", x, y, face, -0.15 * s, 0.15 * s, -0.8, -0.45, z + 3.2 * s, z + 3.8 * s)  # mira
    lb(p, "cyan", x, y, face, -0.08 * s, 0.08 * s, -0.86, -0.75, z + 3.45 * s, z + 3.7 * s)


def bloxy_cola(p, x, y, face, z, s=1.0):
    """Caixote com tres Bloxy Colas."""
    lb(p, "wood_l", x, y, face, -1.1 * s, 1.1 * s, -0.5 * s, 0.5 * s, z, z + 0.6 * s)
    lb(p, "wood", x, y, face, -1.15 * s, 1.15 * s, -0.55 * s, -0.42 * s, z + 0.15 * s, z + 0.35 * s)
    for a in (-0.7, 0.0, 0.7):
        bs, zb = 0.8 * s, z + 0.15 * s
        ac = a * s
        lb(p, "coffee", x, y, face, ac - 0.3 * bs, ac + 0.3 * bs, -0.3 * bs, 0.3 * bs, zb, zb + 1.35 * bs)
        lb(p, "red", x, y, face, ac - 0.3 * bs - 0.08, ac + 0.3 * bs + 0.08, -0.3 * bs - 0.08, 0.3 * bs + 0.08,
           zb + 0.65 * bs, zb + 1.15 * bs)
        lb(p, "white", x, y, face, ac - 0.3 * bs - 0.14, ac + 0.3 * bs + 0.14, -0.3 * bs - 0.14, 0.3 * bs + 0.14,
           zb + 0.83 * bs, zb + 0.96 * bs)
        lb(p, "coffee", x, y, face, ac - 0.18 * bs, ac + 0.18 * bs, -0.18 * bs, 0.18 * bs, zb + 1.3 * bs, zb + 1.6 * bs)
        lb(p, "coffee", x, y, face, ac - 0.1 * bs, ac + 0.1 * bs, -0.1 * bs, 0.1 * bs, zb + 1.55 * bs, zb + 2.0 * bs)
        lb(p, "red", x, y, face, ac - 0.14 * bs, ac + 0.14 * bs, -0.14 * bs, 0.14 * bs, zb + 1.95 * bs, zb + 2.1 * bs)


def tix(p, x, y, face, z, s=1.0):
    """Moeda Tix em pe num suporte + pilha de moedinhas."""
    lb(p, "wood", x, y, face, -0.8 * s, 0.8 * s, -0.45 * s, 0.45 * s, z, z + 0.2 * s)
    r, c = 0.9 * s, z + 0.25 * s + 0.9 * s
    rows = 8
    for k in range(rows):
        z0 = c - r + 2 * r * k / rows
        zm = z0 + r / rows - c
        hw = max(0.2 * s, (r * r - zm * zm) ** 0.5)
        lb(p, "gold", x, y, face, -hw, hw, -0.12 * s, 0.12 * s, z0 - 0.01, z0 + 2 * r / rows)
    for b0, b1 in ((-0.12 * s - 0.1, -0.12 * s + 0.04), (0.12 * s - 0.04, 0.12 * s + 0.1)):
        lb(p, "r_legend", x, y, face, -0.42 * s, 0.42 * s, b0, b1, c + 0.22 * s, c + 0.4 * s)
        lb(p, "r_legend", x, y, face, -0.12 * s, 0.12 * s, b0, b1, c - 0.45 * s, c + 0.3 * s)
    for k in range(4):
        oa = (0.04 if k % 2 else -0.04) * s
        lb(p, "gold", x, y, face, 0.95 * s + oa, 1.45 * s + oa, -0.25 * s, 0.25 * s, z + 0.13 * k * s, z + 0.13 * (k + 1) * s)


def gravity_coil(p, x, y, face, z, s=1.0, col="purple"):
    """Gravity Coil: mola de aneis quadrados + cabo."""
    z0 = stand(p, x, y, face, z, s * 0.9)
    r, t, n = 0.45 * s, 0.12 * s, 9
    for k in range(n):
        o = (0.04 if k % 2 else -0.04) * s
        zb, zt = z0 + 0.15 * s * k - 0.01, z0 + 0.15 * s * k + 0.16 * s
        lb(p, col, x, y, face, -r + o, r + o, -r, -r + t, zb, zt)
        lb(p, col, x, y, face, -r + o, r + o, r - t, r, zb, zt)
        lb(p, col, x, y, face, -r + o, -r + t + o, -r + t, r - t, zb, zt)
        lb(p, col, x, y, face, r - t + o, r + o, -r + t, r - t, zb, zt)
    zt = z0 + 0.15 * s * n
    lb(p, "iron", x, y, face, -r, r, -0.08 * s, 0.08 * s, zt - 0.05, zt + 0.1 * s)
    lb(p, "iron", x, y, face, -0.13 * s, 0.13 * s, -0.13 * s, 0.13 * s, zt + 0.05 * s, zt + 0.7 * s)
    lb(p, "lamp", x, y, face, -0.17 * s, 0.17 * s, -0.17 * s, 0.17 * s, zt + 0.65 * s, zt + 0.8 * s)


def witches_brew(p, x, y, face, z, s=1.0):
    """Caldeirao com pocao verde borbulhando + concha."""
    for a, b in ((-0.5, -0.4), (0.5, -0.4), (0.0, 0.5)):
        lb(p, "iron", x, y, face, a * s - 0.12 * s, a * s + 0.12 * s, b * s - 0.12 * s, b * s + 0.12 * s, z, z + 0.25 * s)
    lb(p, "iron", x, y, face, -0.6 * s, 0.6 * s, -0.6 * s, 0.6 * s, z + 0.2 * s, z + 0.4 * s)
    lb(p, "iron", x, y, face, -0.8 * s, 0.8 * s, -0.8 * s, 0.8 * s, z + 0.35 * s, z + 1.05 * s)
    r, t = 0.92 * s, 0.17 * s
    for sg in (-1, 1):
        b0, b1 = sorted((sg * (r - t), sg * r))
        lb(p, "iron", x, y, face, -r, r, b0, b1, z + 1.0 * s, z + 1.22 * s)
        lb(p, "iron", x, y, face, b0, b1, -r + t, r - t, z + 1.0 * s, z + 1.22 * s)
    lb(p, "leaf", x, y, face, -r + t, r - t, -r + t, r - t, z + 1.0 * s, z + 1.12 * s)
    for a, b, h in ((-0.3, -0.2, 0.22), (0.25, 0.25, 0.3), (0.35, -0.35, 0.16), (-0.2, 0.35, 0.18)):
        lb(p, "r_uncommon", x, y, face, a * s - 0.12 * s, a * s + 0.12 * s, b * s - 0.12 * s, b * s + 0.12 * s,
           z + 1.08 * s, z + (1.1 + h) * s)
    for k in range(4):  # concha inclinada em degraus
        lb(p, "wood_l", x, y, face, (0.1 + 0.18 * k) * s, (0.3 + 0.18 * k) * s, -0.08 * s, 0.08 * s,
           z + (0.95 + 0.25 * k) * s, z + (1.25 + 0.25 * k) * s)


def rainbow_carpet(p, x, y, face, z, s=1.0):
    """Rainbow Magic Carpet pairando sobre dois suportes."""
    for a in (-0.8, 0.8):
        lb(p, "gold", x, y, face, a * s - 0.12 * s, a * s + 0.12 * s, -0.12 * s, 0.12 * s, z, z + 0.42 * s)
    cols = ("red", "orange", "yellow", "leaf", "blue", "purple")
    zc = z + 0.4 * s
    for k, key in enumerate(cols):
        b0 = (-0.9 + 0.3 * k) * s
        lift = (0.06 if k in (2, 3) else 0.0) * s
        lb(p, key, x, y, face, -1.3 * s, 1.1 * s, b0, b0 + 0.3 * s, zc + lift, zc + 0.1 * s + lift)
    lb(p, "purple", x, y, face, 1.05 * s, 1.45 * s, -0.9 * s, 0.9 * s, zc, zc + 0.42 * s)  # rolo
    lb(p, "yellow", x, y, face, 1.1 * s, 1.4 * s, -0.95 * s, 0.95 * s, zc + 0.12 * s, zc + 0.3 * s)
    for k in range(6):
        b0 = (-0.85 + 0.3 * k) * s
        lb(p, "white", x, y, face, -1.45 * s, -1.25 * s, b0, b0 + 0.14 * s, zc + 0.01, zc + 0.08 * s)


def bloxy_trophy(p, x, y, face, z, s=1.0):
    """Trofeu dourado: bonequinho R6 erguendo uma estrela."""
    lb(p, "wood", x, y, face, -0.6 * s, 0.6 * s, -0.6 * s, 0.6 * s, z, z + 0.3 * s)
    lb(p, "dom", x, y, face, -0.45 * s, 0.45 * s, -0.45 * s, 0.45 * s, z + 0.28 * s, z + 0.75 * s)
    lb(p, "gold", x, y, face, -0.5 * s, 0.5 * s, -0.5 * s, 0.5 * s, z + 0.72 * s, z + 0.82 * s)
    f = z + 0.8 * s
    lb(p, "gold", x, y, face, -0.3 * s, -0.02 * s, -0.15 * s, 0.15 * s, f, f + 0.6 * s)
    lb(p, "gold", x, y, face, 0.02 * s, 0.3 * s, -0.15 * s, 0.15 * s, f, f + 0.6 * s)
    lb(p, "gold", x, y, face, -0.3 * s, 0.3 * s, -0.15 * s, 0.15 * s, f + 0.58 * s, f + 1.2 * s)
    lb(p, "gold", x, y, face, -0.55 * s, -0.28 * s, -0.15 * s, 0.15 * s, f + 0.6 * s, f + 1.2 * s)
    lb(p, "gold", x, y, face, 0.28 * s, 0.55 * s, -0.15 * s, 0.15 * s, f + 1.0 * s, f + 1.75 * s)
    lb(p, "gold", x, y, face, -0.25 * s, 0.25 * s, -0.2 * s, 0.2 * s, f + 1.18 * s, f + 1.6 * s)
    sx, sz = 0.42 * s, f + 1.9 * s
    lb(p, "lamp", x, y, face, sx - 0.28 * s, sx + 0.28 * s, -0.06 * s, 0.06 * s, sz - 0.08 * s, sz + 0.08 * s)
    lb(p, "lamp", x, y, face, sx - 0.08 * s, sx + 0.08 * s, -0.06 * s, 0.06 * s, sz - 0.25 * s, sz + 0.28 * s)


def noob_statue(p, x, y, face, z, s=1.0):
    """Estatua do Noob classico (R6) acenando."""
    lb(p, "rb_green", x, y, face, -0.9 * s, -0.02 * s, -0.45 * s, 0.45 * s, z, z + 1.85 * s)
    lb(p, "rb_green", x, y, face, 0.02 * s, 0.9 * s, -0.45 * s, 0.45 * s, z, z + 1.85 * s)
    lb(p, "rb_blue", x, y, face, -0.9 * s, 0.9 * s, -0.45 * s, 0.45 * s, z + 1.8 * s, z + 3.6 * s)
    lb(p, "rb_yellow", x, y, face, -1.78 * s, -0.86 * s, -0.45 * s, 0.45 * s, z + 1.8 * s, z + 3.6 * s)
    lb(p, "rb_yellow", x, y, face, 0.86 * s, 1.78 * s, -0.45 * s, 0.45 * s, z + 3.05 * s, z + 4.85 * s)
    lb(p, "rb_yellow", x, y, face, -0.3 * s, 0.3 * s, -0.3 * s, 0.3 * s, z + 3.55 * s, z + 3.75 * s)
    head(p, x, y, face, z + 3.7 * s, s * 1.1)
