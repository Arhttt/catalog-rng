"""Interior da Biblioteca (salao, mezanino e sala da colecao) em estilo voxel/studs - versao pro.

Mesmo layout da versao anterior (cada movel na mesma posicao; corredores e fluxo iguais), refeito com
detalhe: estantes com laterais, rodape, cornija em 3 camadas, prateleiras recuadas e placa de categoria;
livros como lombadas de 0.2/0.4 com alturas 1.2-2.0 em tons sobrios (faixas douradas, livros inclinados,
pilhas deitadas, vaos, aparadores e objetos), escadas deslizantes com trilho; piso espinha-de-peixe +
ladrilho na entrada; lambri, frisos e sanca; vigas de teto com misulas e rosetas; balcao, mesas e
cantos de leitura completos; detalhes de vida; luz em camadas registrada em LIGHTS.

Coordenadas em studs no espaco local da Biblioteca (salao x -24.5..24.5, y 1.5..58.5, piso z=1;
mezanino y 40..58.5 em z=11; sala da colecao x -44.5..-27.5, y 11.5..42.5).
Cada parte e um LegacyPart (library_pro): p.box(key, x0, x1, y0, y1, z0, z1, exact=False), p.B e p.p.
"""

import math

import og_collection
import voxel_arch_kit as va

MEZ_Y, MEZ_Z = 40.0, 11.0
RWIN_Y = [(y, y + 4.0) for y in (4.0, 14.0, 24.0, 34.0, 44.0, 52.0)]
LWIN_Y = [(4.0, 9.0), (48.0, 53.0)]
SOBER = ("bk_bordo", "bk_verde", "bk_navy", "bk_marrom", "bk_mostarda", "bk_creme", "bk_vinho", "bk_oliva",
         "bk_cinza")
ACCENT = ("red", "blue", "leaf_d", "yellow", "purple", "orange")
LIGHTS: list = []


def light(name, kind, pos, color="#FFC98A", brightness=1.0, rng=12.0, shadows=False, layer="interior", **kw):
    d = {"name": name, "type": kind, "pos": list(pos), "color": color, "brightness": brightness, "range": rng,
         "shadows": shadows, "layer": layer}
    d.update(kw)
    LIGHTS.append(d)


# ----------------------------------------------------------------------------- helpers de orientacao
def _loc(x, y, face, a, b):
    """Frame local: `b` aponta para o encosto (`face`), `a` e lateral."""
    if face == "+y":
        return x + a, y + b
    if face == "-y":
        return x - a, y - b
    if face == "+x":
        return x + b, y - a
    return x - b, y + a


def _lbox(p, key, x, y, face, a0, a1, b0, b1, z0, z1):
    pts = [_loc(x, y, face, a, b) for a in (a0, a1) for b in (b0, b1)]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    p.box(key, min(xs), max(xs), min(ys), max(ys), z0, z1)


def _abox(p, axis, key, a0, a1, n0, n1, z0, z1):
    """Caixa com eixo longo `axis` ('x' ou 'y') e profundidade n."""
    if axis == "x":
        p.box(key, a0, a1, min(n0, n1), max(n0, n1), z0, z1)
    else:
        p.box(key, min(n0, n1), max(n0, n1), a0, a1, z0, z1)


def _face(axis, sgn):
    return ("-y" if sgn < 0 else "+y") if axis == "x" else ("-x" if sgn < 0 else "+x")


def plaque(p, face, fp, uc, z0, txt, px=0.16, key="wood", text_key="bk_creme", maxw=None):
    """Placa de categoria: prancha escura, moldura dourada e letras em relevo (penetram a prancha)."""
    B, q = p.B, p.p
    w = va.text_width(txt, px)
    if maxw is not None and w + 0.8 > maxw:
        px = max(0.1, (maxw - 0.8) / (w / px))
        w = va.text_width(txt, px)
    h = 5 * px + 0.5
    u0, u1 = uc - w / 2 - 0.4, uc + w / 2 + 0.4
    B.fb(q, key, face, fp, u0, u1, -0.3, 0.1, z0, z0 + h, j=0.01)
    for a, b, za, zb in ((u0, u1, z0, z0 + 0.12), (u0, u1, z0 + h - 0.12, z0 + h), (u0, u0 + 0.12, z0, z0 + h),
                         (u1 - 0.12, u1, z0, z0 + h)):
        B.fb(q, "lb_gold", face, fp, a, b, -0.05, 0.18, za, zb, j=0.01)
    va.text(B, q, text_key, face, fp, uc, z0 + 0.25, txt, px, 0.05, 0.17)
    return h


# ----------------------------------------------------------------------------- livros
def _heights(lh):
    hmax = min(2.0, lh - 0.3)
    hs = [h for h in (1.2, 1.4, 1.6, 1.8, 2.0) if h <= hmax + 1e-6]
    return hs or [max(0.6, hmax)]


def _color(rng):
    return SOBER[rng.randrange(len(SOBER))] if rng.random() < 0.9 else ACCENT[rng.randrange(len(ACCENT))]


def _shelf_decor(bk, rng, axis, a, nf, sg, zb, lh):
    """Objeto entre as lombadas (globo, vaso, relogio, busto ou aparador). Retorna a largura usada."""
    kind = rng.choice(("globe", "vase", "clock", "bust", "plant"))
    n0 = nf + sg * 0.25
    n1 = nf + sg * 1.05
    h = min(1.6, lh - 0.4)
    if kind == "globe":
        _abox(bk, axis, "wood_m", a + 0.2, a + 0.8, n0, n1, zb, zb + 0.2)
        _abox(bk, axis, "lb_gold", a + 0.45, a + 0.55, nf + sg * 0.55, nf + sg * 0.75, zb + 0.2, zb + 0.5)
        _abox(bk, axis, "bk_navy", a + 0.1, a + 0.9, nf + sg * 0.3, nf + sg * 1.0, zb + 0.5, zb + 1.2)
        _abox(bk, axis, "bk_verde", a + 0.25, a + 0.6, nf + sg * 0.27, nf + sg * 0.6, zb + 0.65, zb + 0.95)
    elif kind == "vase":
        _abox(bk, axis, "lb_terra", a + 0.2, a + 0.8, n0, n1, zb, zb + h * 0.55)
        _abox(bk, axis, "lb_terra_d", a + 0.3, a + 0.7, nf + sg * 0.35, nf + sg * 0.95, zb + h * 0.5, zb + h * 0.75)
        _abox(bk, axis, "lb_leaf2", a + 0.15, a + 0.85, nf + sg * 0.3, nf + sg * 1.0, zb + h * 0.7, zb + h * 0.95)
    elif kind == "clock":
        _abox(bk, axis, "wood", a + 0.1, a + 0.9, n0, n1, zb, zb + 1.0)
        _abox(bk, axis, "bk_creme", a + 0.25, a + 0.75, nf + sg * 0.18, nf + sg * 0.3, zb + 0.3, zb + 0.8)
        _abox(bk, axis, "lb_iron", a + 0.47, a + 0.53, nf + sg * 0.14, nf + sg * 0.22, zb + 0.5, zb + 0.75)
        _abox(bk, axis, "lb_gold", a + 0.3, a + 0.7, n0, n1, zb + 1.0, zb + 1.15)
    elif kind == "bust":
        _abox(bk, axis, "lb_stone_l", a + 0.15, a + 0.85, n0, n1, zb, zb + 0.3)
        _abox(bk, axis, "lb_stone1", a + 0.25, a + 0.75, nf + sg * 0.35, nf + sg * 0.95, zb + 0.3, zb + 0.7)
        _abox(bk, axis, "lb_stone_l", a + 0.3, a + 0.7, nf + sg * 0.4, nf + sg * 0.9, zb + 0.7, zb + min(1.3, h))
    else:
        _abox(bk, axis, "lb_terra", a + 0.25, a + 0.75, n0, nf + sg * 0.8, zb, zb + 0.5)
        for k in range(3):
            _abox(bk, axis, ("lb_leaf1", "lb_leaf2", "lb_leaf3")[k], a + 0.1 + 0.25 * k, a + 0.4 + 0.25 * k,
                  nf + sg * 0.3, nf + sg * 0.85, zb + 0.45, zb + 0.75 + 0.2 * k)
    return 1.0


def books_row(bk, rng, axis, a0, a1, nf, nb, zb, lh):
    """Lombadas viradas para nf (frente) com fundo ate nb. Larguras 0.2/0.4, series da mesma cor fundidas
    (com faixas douradas por volume), recuos 0/0.2, livros inclinados, pilhas deitadas, vaos e objetos."""
    sg = 1 if nb > nf else -1
    depth = min(abs(nb - nf) - 0.05, 1.2)
    hs = _heights(lh)
    a = a0
    while a < a1 - 0.2:
        r = rng.random()
        room = a1 - a
        if r < 0.05 and room > 1.0:  # vao com aparador de ferro
            _abox(bk, axis, "lb_iron", a + 0.45, a + 0.6, nf + sg * 0.2, nf + sg * (depth - 0.1), zb, zb + 1.0)
            _abox(bk, axis, "lb_iron", a + 0.45, a + 0.95, nf + sg * 0.2, nf + sg * (depth - 0.1), zb - 0.02, zb + 0.06)
            a += 0.6
            continue
        if r < 0.09 and room > 1.8:  # pilha deitada
            for k in range(rng.choice((2, 3, 4))):
                if zb + 0.3 * (k + 1) > zb + lh - 0.35:
                    break
                ins = 0.05 * k
                _abox(bk, axis, _color(rng), a + 0.05 + ins, a + 1.55 - ins, nf + sg * (0.2 + ins), nf + sg * (depth - ins),
                      zb + 0.3 * k, zb + 0.3 * (k + 1) - 0.02)
            a += 1.7
            continue
        if r < 0.12 and room > 1.3 and lh > 1.5:
            a += _shelf_decor(bk, rng, axis, a, nf, sg, zb, lh) + 0.1
            continue
        if r < 0.17 and room > 1.0:  # livro inclinado apoiado no vizinho (2 caixas em degrau)
            h = rng.choice(hs)
            key = _color(rng)
            _abox(bk, axis, key, a + 0.4, a + 0.8, nf + sg * 0.2, nf + sg * depth, zb, zb + h * 0.5)
            _abox(bk, axis, key, a + 0.2, a + 0.6, nf + sg * 0.2, nf + sg * depth, zb + h * 0.42, zb + h * 0.92)
            a += 0.85
            continue
        n = rng.choice((1, 1, 1, 1, 2, 3, 4))
        w = rng.choice((0.2, 0.4, 0.4))
        if a + n * w > a1:
            n, w = 1, 0.2
            if a + w > a1:
                break
        h = rng.choice(hs)
        key = _color(rng)
        sb = rng.choice((0.0, 0.0, 0.2))
        f = nf + sg * (0.15 + sb)
        _abox(bk, axis, key, a, a + n * w - 0.03, f, nf + sg * (0.15 + depth), zb, zb + h)
        if n > 1 or rng.random() < 0.3:
            zz = zb + h * rng.choice((0.7, 0.8))
            for v in range(n):
                _abox(bk, axis, "lb_gold", a + v * w + 0.03, a + (v + 1) * w - 0.06, f - sg * 0.04, f + sg * 0.1,
                      zz, zz + 0.12)
        a += n * w + 0.03


# ----------------------------------------------------------------------------- estantes
def shelf(sp, bk, rng, axis, a0, a1, n0, n1, z0, z1, levels=4, faces=(-1, 1), bay=4.0, labels=None):
    """Estante ao longo de `axis`; faces -1/+1 = lado de n0/n1 com livros. Rodape, laterais com friso,
    fundo (no centro se dupla, atras se simples), prateleiras recuadas 0.15, cornija 3 camadas e placas."""
    single = len(faces) == 1
    if single:
        back = (n1 - 0.3, n1) if faces[0] < 0 else (n0, n0 + 0.3)
    else:
        nm = (n0 + n1) / 2
        back = (nm - 0.15, nm + 0.15)
    _abox(sp, axis, "wood", a0 - 0.2, a1 + 0.2, n0 - 0.15, n1 + 0.15, z0, z0 + 0.6)
    _abox(sp, axis, "wood", a0, a1, back[0], back[1], z0 + 0.5, z1 - 0.4)
    _abox(sp, axis, "wood_m", a0 - 0.15, a1 + 0.15, n0 - 0.15, n1 + 0.15, z1 - 0.65, z1 - 0.3)
    _abox(sp, axis, "wood_l", a0 - 0.35, a1 + 0.35, n0 - 0.35, n1 + 0.35, z1 - 0.35, z1 - 0.05)
    _abox(sp, axis, "wood", a0 - 0.25, a1 + 0.25, n0 - 0.25, n1 + 0.25, z1 - 0.1, z1 + 0.2)
    nb = max(1, round((a1 - a0) / bay))
    bw = (a1 - a0) / nb
    for i in range(nb + 1):
        aa = a0 + i * bw
        _abox(sp, axis, "wood", aa - 0.25, aa + 0.25, n0, n1, z0 + 0.5, z1 - 0.55)
        for f in faces:
            fn = n0 if f < 0 else n1
            _abox(sp, axis, "wood_l", aa - 0.15, aa + 0.15, fn - f * 0.06, fn + f * 0.08, z0 + 0.6, z1 - 0.65)
    lh = (z1 - z0 - 1.2) / levels
    for lv in range(1, levels):
        z = z0 + 0.6 + lv * lh
        _abox(sp, axis, "wood_m", a0, a1, n0 + 0.15, n1 - 0.15, z - 0.15, z + 0.15)
    for f in faces:
        nf = n0 if f < 0 else n1
        nbk = back[0] if f < 0 else back[1]
        for i in range(nb):
            for lv in range(levels):
                zb = z0 + 0.6 + lv * lh + (0.15 if lv else 0.0)
                books_row(bk, rng, axis, a0 + i * bw + 0.3, a0 + (i + 1) * bw - 0.3, nf, nbk, zb, lh - 0.15)
        if labels and labels.get(f):
            plaque(sp, _face(axis, f), nf, (a0 + a1) / 2, z1 + 0.2, labels[f], maxw=a1 - a0 - 0.4)
    return lh


def rolling_ladder(p, axis, face_sgn, nfront, a_rail0, a_rail1, a_lad, z0, z_rail, dist=2.0):
    """Trilho de latao com suportes + escada deslizante encostada (degraus em 45 graus aproximados),
    ganchos no trilho e rodinhas no pe. face_sgn = lado da frente da estante (-1: n diminui)."""
    out = face_sgn
    _abox(p, axis, "lb_gold", a_rail0, a_rail1, nfront + out * 0.25, nfront + out * 0.45, z_rail, z_rail + 0.25)
    a = a_rail0 + 0.5
    while a < a_rail1:
        _abox(p, axis, "lb_gold_d", a - 0.1, a + 0.1, nfront - out * 0.05, nfront + out * 0.4, z_rail - 0.2, z_rail + 0.3)
        a += 5.0
    n = int((z_rail - z0) / 0.97)
    for k in range(n):
        z = z0 + k * 0.97
        nn = nfront + out * (dist - k * dist / n)
        for la in (a_lad - 1.0, a_lad + 0.65):
            _abox(p, axis, "wood_l", la, la + 0.35, nn, nn + out * 0.4, z, z + 1.07)
        if k % 2 == 1:
            _abox(p, axis, "wood_m", a_lad - 1.0, a_lad + 1.0, nn + out * 0.05, nn + out * 0.35, z + 0.4, z + 0.62)
    for la in (a_lad - 1.05, a_lad + 0.6):
        _abox(p, axis, "lb_iron", la, la + 0.45, nfront + out * (dist - 0.1), nfront + out * (dist + 0.5), z0, z0 + 0.4)
        _abox(p, axis, "lb_gold", la, la + 0.45, nfront + out * 0.2, nfront + out * 0.55, z_rail - 0.1, z_rail + 0.4)


# ----------------------------------------------------------------------------- moveis
def lib_chair(p, x, y, z, face, wood="wood_m", cushion="velvet"):
    for a in (-0.6, 0.6):
        for b in (-0.6, 0.6):
            _lbox(p, wood, x, y, face, a - 0.18, a + 0.18, b - 0.18, b + 0.18, z, z + 1.8)
    _lbox(p, wood, x, y, face, -0.75, 0.75, -0.65, -0.45, z + 0.6, z + 0.85)  # travessa
    _lbox(p, wood, x, y, face, -0.85, 0.85, -0.85, 0.85, z + 1.8, z + 2.1)
    _lbox(p, cushion, x, y, face, -0.7, 0.7, -0.75, 0.55, z + 2.1, z + 2.35)
    _lbox(p, wood, x, y, face, -0.85, 0.85, 0.55, 0.85, z + 2.1, z + 4.3)
    _lbox(p, "wood_l", x, y, face, -0.95, 0.95, 0.5, 0.9, z + 4.3, z + 4.6)
    _lbox(p, cushion, x, y, face, -0.55, 0.55, 0.4, 0.7, z + 2.6, z + 3.9)
    for a in (-0.3, 0.3):
        _lbox(p, "lb_gold", x, y, face, a - 0.08, a + 0.08, 0.32, 0.45, z + 3.2, z + 3.36)  # botoes


def armchair(p, x, y, z, face, key="velvet", cushion="cred", throw=None):
    for a in (-1.3, 1.3):
        for b in (-1.3, 1.3):
            _lbox(p, "wood", x, y, face, a - 0.2, a + 0.2, b - 0.2, b + 0.2, z, z + 0.6)
    _lbox(p, key, x, y, face, -1.6, 1.6, -1.6, 1.6, z + 0.6, z + 1.9)
    _lbox(p, cushion, x, y, face, -1.1, 1.1, -1.4, 0.9, z + 1.9, z + 2.35)
    _lbox(p, key, x, y, face, -1.6, 1.6, 0.9, 1.6, z + 1.9, z + 4.7)
    _lbox(p, key, x, y, face, -1.3, 1.3, 1.0, 1.7, z + 4.6, z + 5.2)
    for a0, a1 in ((-1.6, -1.1), (1.1, 1.6)):
        _lbox(p, key, x, y, face, a0, a1, -1.6, 0.9, z + 1.9, z + 3.1)
        _lbox(p, "gold", x, y, face, a0 + 0.1, a1 - 0.1, -1.7, -1.55, z + 2.3, z + 2.7)
    if throw:  # manta dobrada sobre o braco
        _lbox(p, throw, x, y, face, 1.05, 1.7, -1.2, 0.6, z + 3.0, z + 3.3)
        _lbox(p, throw, x, y, face, 1.6, 1.75, -1.2, 0.6, z + 2.0, z + 3.3)
        for b in (-0.9, -0.3, 0.3):
            _lbox(p, "bk_creme", x, y, face, 1.62, 1.78, b, b + 0.25, z + 2.0, z + 3.2)


def sofa(p, x, y, z, face, w=8.0, key="velvet", cushion="cred"):
    hw = w / 2
    for a in (-hw + 0.4, hw - 0.4):
        for b in (-1.4, 1.4):
            _lbox(p, "wood", x, y, face, a - 0.2, a + 0.2, b - 0.2, b + 0.2, z, z + 0.6)
    _lbox(p, key, x, y, face, -hw, hw, -1.7, 1.7, z + 0.6, z + 1.9)
    n = max(2, int(w // 3))
    cw = (w - 1.4) / n
    for i in range(n):
        a = -hw + 0.7 + i * cw
        _lbox(p, cushion, x, y, face, a + 0.08, a + cw - 0.08, -1.5, 0.9, z + 1.9, z + 2.4)
        _lbox(p, cushion, x, y, face, a + 0.15, a + cw - 0.15, 0.7, 1.0, z + 2.4, z + 4.2)
    _lbox(p, key, x, y, face, -hw, hw, 0.95, 1.7, z + 1.9, z + 4.8)
    for a0, a1 in ((-hw, -hw + 0.7), (hw - 0.7, hw)):
        _lbox(p, key, x, y, face, a0, a1, -1.7, 0.95, z + 1.9, z + 3.2)


def banker_lamp(p, x, y, z, name=None):
    """Luminaria de banqueiro (cupula verde) + SpotLight para baixo."""
    p.box("gold", x - 0.5, x + 0.5, y - 0.35, y + 0.35, z, z + 0.25)
    p.box("gold", x - 0.1, x + 0.1, y - 0.1, y + 0.1, z + 0.25, z + 1.3)
    p.box("leaf_d", x - 0.9, x + 0.9, y - 0.45, y + 0.45, z + 1.2, z + 1.75)
    p.box("lamp", x - 0.75, x + 0.75, y - 0.3, y + 0.3, z + 1.0, z + 1.22)
    p.box("gold", x + 0.25, x + 0.35, y + 0.2, y + 0.3, z + 0.6, z + 1.2)  # cordinha
    if name:
        light(name, "SpotLight", (x, y, z + 1.0), color="#FFC27A", brightness=0.9, rng=8.0, angle=70,
              target=[x, y, z - 2.0])


def open_book(p, x, y, z, cover="cred", axis="x"):
    if axis == "x":
        p.box(cover, x - 1.1, x + 1.1, y - 0.75, y + 0.75, z, z + 0.12)
        p.box("white", x - 1.0, x - 0.05, y - 0.65, y + 0.65, z + 0.12, z + 0.32)
        p.box("white2", x + 0.05, x + 1.0, y - 0.65, y + 0.65, z + 0.12, z + 0.3)
    else:
        p.box(cover, x - 0.75, x + 0.75, y - 1.1, y + 1.1, z, z + 0.12)
        p.box("white", x - 0.65, x + 0.65, y - 1.0, y - 0.05, z + 0.12, z + 0.32)
        p.box("white2", x - 0.65, x + 0.65, y + 0.05, y + 1.0, z + 0.12, z + 0.3)


def book_stack(p, rng, cols, x, y, z, n=3):
    for k in range(n):
        hw, hd = 0.75 - 0.05 * k, 0.55 - 0.03 * k
        p.box(rng.choice(cols), x - hw, x + hw, y - hd, y + hd, z - 0.02 + 0.33 * k, z + 0.33 * (k + 1))


def mug(p, x, y, z):
    p.box("white", x - 0.3, x + 0.3, y - 0.3, y + 0.3, z - 0.05, z + 0.55)
    p.box("coffee", x - 0.2, x + 0.2, y - 0.2, y + 0.2, z + 0.45, z + 0.56)
    p.box("white", x + 0.25, x + 0.45, y - 0.08, y + 0.08, z + 0.12, z + 0.42)


def glasses(p, x, y, z):
    for dx in (-0.35, 0.15):
        p.box("lb_iron", x + dx, x + dx + 0.3, y - 0.12, y + 0.12, z, z + 0.08)
    p.box("lb_iron", x - 0.08, x + 0.2, y - 0.04, y + 0.04, z, z + 0.08)


def notebook(p, x, y, z, key="bk_navy"):
    p.box(key, x - 0.55, x + 0.55, y - 0.75, y + 0.75, z, z + 0.12)
    p.box("lb_paper", x - 0.5, x + 0.5, y - 0.7, y + 0.7, z + 0.1, z + 0.16)
    p.box("lb_iron", x - 0.05, x + 0.05, y - 0.5, y + 0.5, z + 0.15, z + 0.22)  # lapis


def reading_table(p, rng, cols, xc, y0, y1, z=1.0, h=3.4, lamps=None, name="T"):
    top = z + h
    p.box("wood_l", xc - 2.2, xc + 2.2, y0, y1, top - 0.45, top)
    p.box("wood_m", xc - 2.0, xc + 2.0, y0 + 0.2, y1 - 0.2, top - 0.9, top - 0.45)
    p.box("lb_gold", xc - 2.25, xc + 2.25, y0 - 0.05, y1 + 0.05, top - 0.5, top - 0.38)  # friso do tampo
    for lx in (xc - 1.7, xc + 1.7):
        for ly in (y0 + 0.6, y1 - 0.6):
            p.box("wood", lx - 0.3, lx + 0.3, ly - 0.3, ly + 0.3, z, top - 0.9)
            p.box("wood_m", lx - 0.4, lx + 0.4, ly - 0.4, ly + 0.4, z, z + 0.35)
    p.box("wood", xc - 0.15, xc + 0.15, y0 + 0.6, y1 - 0.6, z + 0.8, z + 1.2)
    for ly in (y0 + 0.6, y1 - 0.6):  # travessas ligando os pes
        p.box("wood", xc - 1.7, xc + 1.7, ly - 0.15, ly + 0.15, z + 0.8, z + 1.2)
    lp = lamps or p
    y, k = y0 + 3.0, 0
    while y < y1 - 2.0:
        banker_lamp(lp, xc, y, top, name=f"Banker_{name}_{k}")
        y += 6.0
        k += 1
    for k, yy in enumerate((y0 + 1.8, y0 + 6.0, y0 + 10.2, y0 + 14.4)):
        if yy < y1 - 1.0:
            side = 1.0 if k % 2 == 0 else -1.0
            if k % 2 == 0:
                open_book(p, xc + side, yy, top, cover=rng.choice(cols), axis="y")
                glasses(p, xc + side - 0.1, yy + 1.5, top)
            else:
                book_stack(p, rng, cols, xc - 1.1, yy, top, n=rng.choice((2, 3, 4)))
                notebook(p, xc + 1.1, yy, top, key=rng.choice(SOBER))
            if k in (1, 2):
                mug(p, xc - side * 1.5, yy + 1.2, top)


def chandelier(p, x, y, z, top):
    p.box("iron", x - 0.12, x + 0.12, y - 0.12, y + 0.12, z + 3.0, top)
    for zz in range(int(z + 3.5), int(top) - 1, 3):
        p.box("gold", x - 0.25, x + 0.25, y - 0.25, y + 0.25, zz, zz + 0.4)
    p.box("gold", x - 0.6, x + 0.6, y - 0.6, y + 0.6, z + 1.0, z + 3.0)
    p.box("gold", x - 0.9, x + 0.9, y - 0.9, y + 0.9, z + 0.4, z + 1.0)
    p.box("gold", x - 0.3, x + 0.3, y - 0.3, y + 0.3, z - 0.5, z + 0.4)
    p.box("cyan", x - 0.2, x + 0.2, y - 0.2, y + 0.2, z - 1.0, z - 0.5)
    for r, zr, n in ((3.6, z + 1.0, 8), (2.0, z + 2.5, 6)):
        for i in range(n):
            th = 2 * math.pi * i / n
            c, s = math.cos(th), math.sin(th)
            rr = 0.7
            while rr < r:  # braco continuo, curvando para cima ate o copo
                ax, ay, az = x + rr * c, y + rr * s, zr - 0.5 + 0.5 * (rr / r) ** 2
                p.box("gold", ax - 0.17, ax + 0.17, ay - 0.17, ay + 0.17, az - 0.15, az + 0.2)
                rr += 0.25
            cx, cy = x + r * c, y + r * s
            p.box("gold", cx - 0.35, cx + 0.35, cy - 0.35, cy + 0.35, zr - 0.1, zr + 0.25)
            p.box("white", cx - 0.17, cx + 0.17, cy - 0.17, cy + 0.17, zr + 0.25, zr + 1.0)
            p.box("lamp", cx - 0.1, cx + 0.1, cy - 0.1, cy + 0.1, zr + 1.0, zr + 1.4)


def floor_lamp(p, x, y, z, shade="awn_w", name=None):
    p.box("iron", x - 0.6, x + 0.6, y - 0.6, y + 0.6, z, z + 0.3)
    p.box("gold", x - 0.12, x + 0.12, y - 0.12, y + 0.12, z + 0.3, z + 6.4)
    p.box(shade, x - 0.9, x + 0.9, y - 0.9, y + 0.9, z + 6.0, z + 7.3)
    p.box("lamp", x - 0.6, x + 0.6, y - 0.6, y + 0.6, z + 5.8, z + 6.05)
    if name:
        light(name, "PointLight", (x, y, z + 5.6), color="#FFC27A", brightness=0.7, rng=11.0)


def sconce(p, axis_face, fp, u, z, name=None, brightness=0.55):
    """Arandela na parede: axis_face '+x','-x','+y' ou '-y' (sentido para dentro da sala)."""
    sg = 1 if axis_face[0] == "+" else -1

    def b(key, u0, u1, n0, n1, z0, z1):
        na, nb_ = sorted((fp + sg * n0, fp + sg * n1))
        if axis_face[1] == "x":
            p.box(key, na, nb_, u0, u1, z0, z1)
        else:
            p.box(key, u0, u1, na, nb_, z0, z1)

    b("gold", u - 0.4, u + 0.4, -0.05, 0.25, z - 0.6, z + 0.6)
    b("gold", u - 0.12, u + 0.12, 0.2, 0.9, z - 0.1, z + 0.15)
    b("gold", u - 0.35, u + 0.35, 0.7, 1.4, z + 0.1, z + 0.35)
    b("white", u - 0.15, u + 0.15, 0.9, 1.2, z + 0.35, z + 1.0)
    b("lamp", u - 0.1, u + 0.1, 0.95, 1.15, z + 1.0, z + 1.35)
    if name:
        pos = (fp + sg * 1.6, u, z + 1.0) if axis_face[1] == "x" else (u, fp + sg * 1.6, z + 1.0)
        light(name, "PointLight", pos, color="#FFC27A", brightness=brightness, rng=10.0)


def spiral_stair(p, cx, cy, z0, z1, r=4.0, n=14, end_deg=90.0):
    rise = (z1 - z0) / n
    dth = math.radians(360.0 / n) * 0.92
    p.box("stone_d", cx - 1.2, cx + 1.2, cy - 1.2, cy + 1.2, z0, z0 + 0.4)
    p.box("iron", cx - 0.45, cx + 0.45, cy - 0.45, cy + 0.45, z0, z1 + 3.6)
    p.box("gold", cx - 0.7, cx + 0.7, cy - 0.7, cy + 0.7, z1 + 3.5, z1 + 4.1)
    for k in range(n):
        th = math.radians(end_deg) - (n - 1 - k) * dth
        zt = z0 + (k + 1) * rise
        c, s = math.cos(th), math.sin(th)
        rad = 0.9
        while rad <= r:
            hw = max(0.4, rad * dth * 0.55)
            x, y = cx + rad * c, cy + rad * s
            p.box("wood_l" if k % 2 else "wood_m", x - hw, x + hw, y - hw, y + hw, zt - 0.35, zt)
            rad += 0.7
        bx, by = cx + (r + 0.2) * c, cy + (r + 0.2) * s
        p.box("wood", bx - 0.15, bx + 0.15, by - 0.15, by + 0.15, zt, zt + 3.2)
        p.box("wood_m", bx - 0.3, bx + 0.3, by - 0.3, by + 0.3, zt + 3.0, zt + 3.4)
        if k < n - 1:  # corrimao continuo ate o proximo balaustre
            for f in (0.25, 0.5, 0.75):
                mx, my = cx + (r + 0.2) * math.cos(th + dth * f), cy + (r + 0.2) * math.sin(th + dth * f)
                p.box("wood_m", mx - 0.3, mx + 0.3, my - 0.3, my + 0.3, zt + 3.0 + rise * f, zt + 3.4 + rise * f)


def voxel_disc(p, key, cx, cy, r, z0, z1, step=1.0):
    y = -r + step / 2
    while y < r:
        hw = math.sqrt(max(0.0, r * r - y * y))
        if hw > 0.3:
            p.box(key, cx - hw, cx + hw, cy + y - step / 2, cy + y + step / 2 + 0.01, z0, z1)
        y += step


def potted(p, x, y, z, r=1.0, tall=False):
    p.box("lb_terra", x - r, x + r, y - r, y + r, z, z + 1.6)
    p.box("lb_terra_d", x - r - 0.2, x + r + 0.2, y - r - 0.2, y + r + 0.2, z + 1.4, z + 1.8)
    p.box("lb_soil", x - r + 0.15, x + r - 0.15, y - r + 0.15, y + r - 0.15, z + 1.6, z + 1.85)
    if tall:
        p.box("wood", x - 0.2, x + 0.2, y - 0.2, y + 0.2, z + 1.8, z + 5.5)
        for k, (dx, dy, dz, s) in enumerate(((0, 0, 5.0, 1.6), (0.6, -0.4, 3.6, 1.0), (-0.6, 0.5, 4.2, 1.1))):
            p.box(("lb_leaf1", "lb_leaf2", "lb_leaf3")[k], x + dx - s, x + dx + s, y + dy - s, y + dy + s, z + dz,
                  z + dz + s * 1.1)
    else:
        for k, (dx, dy, h) in enumerate(((-0.4, 0.3, 1.6), (0.4, -0.3, 2.2), (0.1, 0.4, 2.8), (-0.3, -0.4, 1.9))):
            p.box(("lb_leaf1", "lb_leaf2", "lb_leaf3", "lb_leaf2")[k], x + dx - 0.35, x + dx + 0.35, y + dy - 0.35,
                  y + dy + 0.35, z + 1.7, z + 1.7 + h)


# ----------------------------------------------------------------------------- casca interna
def _floors(fl):
    """Espinha-de-peixe 2 tons no salao, ladrilho 2x2 na entrada, tabuas desencontradas na ala."""
    B, q = fl.B, fl.p
    tile = (-8.0, 8.0, 1.55, 9.5)
    va.herringbone_floor(B, q, (-24.47, 24.47, 1.55, 58.45), 0.97, 1.12, keys=("wood_l", "wood_m"), unit=1.0,
                         holes=[tile])
    va.checker_floor(B, q, tile, 0.97, 1.12, keys=("lb_stone_l", "lb_stone2"), tile=2.0)
    fl.box("wood_m", -25.97, -24.55, 14.05, 39.95, 0.95, 1.12, exact=True)
    rng = B.rng
    y, k = 11.5, 0
    while y < 42.4:
        x = -44.45
        while x < -27.6:
            ln = rng.choice((4.0, 5.0, 6.0, 7.0)) - (2.0 if x == -44.45 and k % 2 else 0.0)
            xb = min(x + ln, -27.55)
            if xb - x > 0.4:
                fl.box(("wood_l", "wood_m")[rng.random() < 0.5], x + 0.03, xb - 0.03, y + 0.03, min(y + 1.72, 42.47),
                       0.95, 1.12, exact=True)
            x = xb
        y += 1.75
        k += 1


def _walls(wp):
    """Lambri, frisos verticais, sanca e vigas de teto com misulas e rosetas."""
    B, q = wp.B, wp.p
    keys, trim = ("wood_m", "wood_l"), "lb_gold"
    va.wainscot(B, q, "+y", 1.5, -24.4, 24.4, 1.0, skips=[(-5.3, 5.3, 1.0, 15.0), (-21.3, -12.7, 4.0, 12.0),
                                                          (12.7, 21.3, 4.0, 12.0)], height=3.0, keys=keys, trim=trim,
                crown=(18.0, 18.6))
    va.wainscot(B, q, "+x", -24.5, 1.6, 9.8, 1.0, height=3.0, keys=keys, trim=trim)
    va.wainscot(B, q, "-y", 58.5, -22.4, -7.7, 1.0, height=3.0, keys=keys, trim=trim)
    va.wainscot(B, q, "-y", 58.5, 7.7, 22.4, 1.0, height=3.0, keys=keys, trim=trim)
    for a, b in ((-24.4, -12.2), (12.2, 24.4)):
        va.wainscot(B, q, "-y", 58.5, a, b, MEZ_Z, skips=[(-20.3, -13.7, 13.0, 18.0), (13.7, 20.3, 13.0, 18.0)],
                    height=3.0, keys=keys, trim=trim, crown=(18.0, 18.6))
    for face, fp, segs in (("+x", -24.5, [(1.6, 13.8), (40.2, 58.4)]), ("-x", 24.5, [(1.6, 58.4)])):
        for a, b in segs:
            B.fb(q, "wood_m", face, fp, a, b, -0.06, 0.22, 18.0, 18.35, j=0.01)
            B.fb(q, "wood_l", face, fp, a, b, -0.06, 0.34, 18.3, 18.6, j=0.01)
    # frisos verticais (quebram a parede acima do lambri)
    for u in (-23.0, -11.5, -7.0, 7.0, 11.5, 23.0):
        B.fb(q, "wood_m", "+y", 1.5, u - 0.25, u + 0.25, -0.06, 0.2, 4.3, 18.05, j=0.01)
    for u in (3.0, 8.5):
        B.fb(q, "wood_m", "+x", -24.5, u - 0.25, u + 0.25, -0.06, 0.2, 11.2, 18.05, j=0.01)
    # vigas de teto (tirantes) com misulas em degraus; rosetas nas vigas dos lustres
    for yc in (6.0, 14.0, 22.0, 30.0, 38.0, 48.0):
        wp.box("wood", -24.6, 24.6, yc - 0.6, yc + 0.6, 18.7, 20.05)
        wp.box("wood_m", -24.6, 24.6, yc - 0.7, yc + 0.7, 18.55, 18.75)
        for sx in (-1, 1):
            wins = RWIN_Y if sx > 0 else LWIN_Y
            if any(a - 0.8 < yc < b + 0.8 for a, b in wins):
                continue  # misula nao invade o vao da janela alta
            for k, (d, zb) in enumerate(((1.2, 17.6), (2.2, 18.1))):
                xa, xb = sorted((sx * 24.6, sx * (24.5 - d)))
                wp.box("wood", xa, xb, yc - 0.45, yc + 0.45, zb, 18.6)
        if yc in (14.0, 30.0):
            wp.box("lb_gold", -1.0, 1.0, yc - 0.7, yc + 0.7, 18.35, 18.6)
            wp.box("lb_gold", -0.7, 0.7, yc - 1.0, yc + 1.0, 18.35, 18.6)
            wp.box("lb_gold_d", -0.4, 0.4, yc - 0.4, yc + 0.4, 18.15, 18.4)


# ----------------------------------------------------------------------------- areas
def _entrance(bal, dec, lit, rng, cols):
    # tapete central com borda e losangos
    dec.box("velvet", -2.5, 2.5, 2.0, 44.0, 1.1, 1.25)
    for a, b in ((-2.8, -2.5), (2.5, 2.8)):
        dec.box("gold", a, b, 2.0, 44.0, 1.1, 1.27)
    for yy in range(5, 43, 4):
        dec.box("gold", -0.6, 0.6, yy - 0.6, yy + 0.6, 1.2, 1.3)
        dec.box("r_legend", -0.3, 0.3, yy - 0.3, yy + 0.3, 1.25, 1.33)
    # balcao de emprestimo (L): rodape, frente em almofadas, tampo com friso, carimbo, sino, fichario
    bal.box("wood", 8, 18, 6, 8.4, 1.0, 4.0)
    bal.box("wood", 16, 18.4, 8.4, 13, 1.0, 4.0)
    bal.box("wood_m", 7.8, 18.2, 5.8, 6.2, 1.0, 1.5)
    for px in (8.5, 10.9, 13.3, 15.7):
        bal.box("wood_m", px, px + 1.9, 5.8, 6.05, 1.6, 3.5)
        bal.box("wood_l", px + 0.3, px + 1.6, 5.7, 5.9, 1.9, 3.2)
        bal.box("gold", px + 0.8, px + 1.1, 5.6, 5.75, 2.4, 2.7)
    for py in (8.9, 10.9):
        bal.box("wood_m", 18.35, 18.6, py, py + 1.6, 1.6, 3.5)
        bal.box("wood_l", 18.5, 18.7, py + 0.3, py + 1.3, 1.9, 3.2)
    bal.box("wood_l", 7.7, 18.7, 5.6, 8.7, 4.0, 4.4)
    bal.box("wood_l", 15.7, 18.7, 8.7, 13.3, 4.0, 4.4)
    bal.box("gold", 7.6, 18.8, 5.5, 5.7, 4.0, 4.15)
    plaque(bal, "-y", 5.8, 13.2, 3.45, "EMPRESTIMOS", px=0.11)
    bal.box("gold", 9.6, 10.2, 6.8, 7.4, 4.4, 4.5)  # sineta
    bal.box("gold", 9.7, 10.1, 6.9, 7.3, 4.5, 4.85)
    bal.box("gold", 9.85, 9.95, 7.05, 7.15, 4.85, 5.05)
    banker_lamp(bal, 15.5, 7.2, 4.4, name="Banker_Balcao")
    open_book(bal, 12.6, 7.2, 4.4, cover="coffee")  # livro de registro
    bal.box("lb_iron", 11.6, 11.7, 6.7, 7.7, 4.72, 4.8)  # caneta
    bal.box("iron", 17.0, 17.6, 9.6, 10.2, 4.4, 4.6)  # carimbo
    bal.box("wood_m", 17.2, 17.4, 9.8, 10.0, 4.6, 5.3)
    bal.box("red", 17.1, 17.5, 9.7, 10.1, 5.3, 5.6)
    bal.box("lb_iron", 16.2, 16.8, 9.6, 10.2, 4.4, 4.52)  # almofada de tinta
    # fichario de fichas sobre o balcao (gavetinhas com puxador)
    bal.box("wood", 8.0, 10.0, 7.6, 8.6, 4.4, 5.8)
    for ci in range(2):
        for ri in range(2):
            dx, dz = 8.15 + ci * 0.95, 4.55 + ri * 0.62
            bal.box("wood_l", dx, dx + 0.8, 7.45, 7.62, dz, dz + 0.52)
            bal.box("gold", dx + 0.3, dx + 0.5, 7.38, 7.5, dz + 0.2, dz + 0.32)
    # pilha de devolvidos com etiqueta
    book_stack(bal, rng, SOBER, 17.2, 12.0, 4.4, n=4)
    bal.box("lb_paper", 16.75, 17.65, 11.4, 11.5, 4.6, 5.1)
    lib_chair(bal, 12.5, 10.6, 1.0, "+y")
    # carrinho de devolucao
    bal.box("wood_m", 19.2, 22.0, 3.0, 5.0, 1.6, 1.9)
    bal.box("wood_m", 19.2, 22.0, 3.0, 5.0, 3.4, 3.7)
    for wx in (19.4, 21.4):
        for wy in (3.2, 4.4):
            bal.box("iron", wx, wx + 0.4, wy, wy + 0.4, 1.0, 1.7)
    bal.box("wood", 19.2, 19.5, 3.0, 5.0, 1.6, 5.0)
    bal.box("gold", 18.9, 19.5, 3.8, 4.2, 4.6, 4.9)
    books_row(bal, rng, "x", 19.6, 21.9, 3.2, 4.8, 1.87, 1.5)
    books_row(bal, rng, "x", 19.6, 21.9, 3.2, 4.8, 3.67, 1.5)
    # lixeira ao lado do balcao
    bal.box("lb_iron", 18.9, 19.9, 13.6, 14.6, 1.0, 2.6)
    bal.box("lb_zinc", 18.8, 20.0, 13.5, 14.7, 2.5, 2.7)
    # fichario (catalogo antigo) sob a janela esquerda
    dec.box("wood", -22.2, -13.8, 1.6, 4.8, 0.9, 1.4)
    dec.box("wood_m", -22, -14, 1.6, 4.6, 1.4, 3.5)
    dec.box("wood", -22.2, -13.8, 1.6, 4.8, 3.5, 3.9)
    for ci in range(8):
        for ri in range(3):
            dx, dz = -21.8 + ci * 0.97, 1.55 + ri * 0.66
            dec.box("wood_l", dx, dx + 0.85, 4.6, 4.72, dz, dz + 0.56)
            dec.box("gold", dx + 0.32, dx + 0.53, 4.62, 5.0, dz + 0.18, dz + 0.32)
            dec.box("lb_paper", dx + 0.2, dx + 0.65, 4.66, 4.76, dz + 0.36, dz + 0.5)  # etiqueta
    banker_lamp(lit, -15.5, 3.2, 3.9, name="Banker_Fichario")
    plaque(dec, "-y", 4.6, -18.0, 3.95, "CATALOGO", px=0.12)
    # vitrine de livros raros
    dec.box("wood", -11.2, -8.8, 5.8, 8.2, 1.0, 3.8)
    dec.box("wood_l", -11.4, -8.6, 5.6, 8.4, 3.8, 4.1)
    dec.box("velvet", -10.7, -9.3, 6.3, 7.7, 4.1, 4.4)
    open_book(dec, -10.0, 7.0, 4.4, cover="coffee", axis="y")
    for a, b, c, d in ((-11.3, -8.7, 5.7, 5.85), (-11.3, -8.7, 8.15, 8.3), (-11.3, -11.15, 5.7, 8.3), (-8.85, -8.7, 5.7, 8.3)):
        dec.box("glass", a, b, c, d, 4.1, 6.4)
    dec.box("glass", -11.3, -8.7, 5.7, 8.3, 6.4, 6.55)
    dec.box("gold", -11.4, -8.6, 5.6, 8.4, 6.55, 6.75)
    # globo
    dec.box("wood_m", -19.6, -18.4, 7.4, 8.6, 0.9, 1.3)
    dec.box("wood_m", -19.15, -18.85, 7.85, 8.15, 1.3, 4.3)
    dec.box("blue", -20.5, -17.5, 6.5, 9.5, 4.3, 7.3)
    dec.box("blue", -20.0, -18.0, 6.0, 10.0, 4.8, 6.8)
    dec.box("blue", -21.0, -17.0, 7.0, 9.0, 4.8, 6.8)
    dec.box("leaf", -21.05, -19.8, 7.2, 8.6, 5.2, 6.6)
    dec.box("leaf", -18.6, -17.4, 6.2, 7.6, 5.6, 6.5)
    dec.box("leaf", -19.6, -18.2, 9.4, 10.05, 4.9, 6.0)
    dec.box("gold", -21.2, -16.8, 7.85, 8.15, 4.0, 4.4)
    dec.box("gold", -21.2, -20.9, 7.85, 8.15, 4.0, 7.6)
    dec.box("gold", -17.1, -16.8, 7.85, 8.15, 4.0, 7.6)
    dec.box("gold", -21.2, -16.8, 7.85, 8.15, 7.3, 7.6)


def _front_wall_life(dec):
    """Parede da entrada por dentro: mapa emoldurado, SILENCIO, quadro de avisos, relogio, SAIDA, extintor,
    vasos ao lado da porta."""
    B, q = dec.B, dec.p
    # mapa antigo (esquerda da porta)
    B.fb(q, "wood", "+y", 1.5, -12.3, -6.3, -0.06, 0.3, 5.6, 10.4, j=0.01)
    B.fb(q, "lb_page", "+y", 1.5, -11.9, -6.7, 0.2, 0.36, 6.0, 10.0, j=0.01)
    for a, b, za, zb, k in ((-11.4, -9.6, 7.8, 9.4, "lb_leaf2"), (-9.2, -7.4, 6.4, 8.2, "lb_leaf3"),
                            (-11.0, -10.0, 6.4, 7.2, "bk_navy"), (-8.2, -7.2, 8.8, 9.6, "bk_mostarda")):
        B.fb(q, k, "+y", 1.5, a, b, 0.3, 0.42, za, zb, j=0.01)
    B.fb(q, "red", "+y", 1.5, -9.6, -9.3, 0.3, 0.46, 8.4, 8.7, j=0.01)
    plaque(dec, "+y", 1.5, -9.3, 11.0, "SILENCIO", px=0.16)
    # quadro de avisos (direita da porta) + relogio acima
    B.fb(q, "wood", "+y", 1.5, 6.3, 12.3, -0.06, 0.3, 5.6, 9.6, j=0.01)
    B.fb(q, "lb_cork", "+y", 1.5, 6.6, 12.0, 0.2, 0.36, 5.9, 9.3, j=0.01)
    for a, b, za, zb, k in ((6.9, 8.3, 7.4, 9.0, "lb_paper"), (8.6, 9.8, 6.2, 7.8, "lb_sg_yel"),
                            (10.1, 11.7, 7.2, 8.9, "lb_paper"), (6.9, 8.0, 6.1, 7.0, "lb_sg_blue")):
        B.fb(q, k, "+y", 1.5, a, b, 0.3, 0.42, za, zb, j=0.01)
        B.fb(q, "red", "+y", 1.5, (a + b) / 2 - 0.1, (a + b) / 2 + 0.1, 0.38, 0.5, zb - 0.3, zb - 0.1, j=0.01)
    B.fb(q, "wood", "+y", 1.5, 10.4, 12.2, -0.06, 0.3, 11.0, 12.8, j=0.01)
    B.fb(q, "wood", "+y", 1.5, 10.7, 11.9, -0.06, 0.3, 10.7, 13.1, j=0.01)
    B.fb(q, "bk_creme", "+y", 1.5, 10.7, 11.9, 0.2, 0.36, 11.3, 12.5, j=0.01)
    B.fb(q, "lb_iron", "+y", 1.5, 11.25, 11.35, 0.3, 0.44, 11.9, 12.4, j=0.01)
    B.fb(q, "lb_iron", "+y", 1.5, 11.3, 11.7, 0.3, 0.44, 11.85, 11.95, j=0.01)
    # SAIDA sobre a porta (placa verde)
    B.fb(q, "lb_green_sign", "+y", 1.5, -1.6, 1.6, -0.06, 0.3, 15.6, 16.6, j=0.01)
    va.text(B, q, "lb_paper", "+y", 1.5, 0.0, 15.82, "SAIDA", 0.12, 0.2, 0.36)
    # extintor discreto
    B.fb(q, "lb_iron", "+y", 1.5, 6.6, 7.4, -0.06, 0.25, 3.2, 3.4, j=0.01)
    dec.box("red", 6.65, 7.35, 1.75, 2.45, 1.4, 3.3)
    dec.box("lb_iron", 6.85, 7.15, 1.95, 2.25, 3.3, 3.7)
    dec.box("lb_iron", 7.15, 7.6, 2.0, 2.2, 3.5, 3.65)
    # vasos ao lado da porta
    potted(dec, -7.0, 3.4, 1.0, r=0.9, tall=True)
    light("Window_Glow_W", "PointLight", (-17.0, 3.5, 8.0), color="#FFB866", brightness=0.6, rng=10.0, night_only=True)
    light("Window_Glow_E", "PointLight", (17.0, 3.5, 8.0), color="#FFB866", brightness=0.6, rng=10.0, night_only=True)


def _reading_hall(lei, lit, rng, cols):
    for t, xc in enumerate((-16.0, -6.5)):
        reading_table(lei, rng, cols, xc, 12.0, 30.0, lamps=lit, name=str(t))
        for cy in (14.0, 18.0, 22.0, 26.0):
            lib_chair(lei, xc - 2.6, cy, 1.0, "-x")
            lib_chair(lei, xc + 2.6, cy, 1.0, "+x")
    # tapete sob as mesas de leitura (borda + campo)
    lei.box("bk_verde", -21.5, -1.0, 10.5, 31.5, 1.1, 1.2)
    lei.box("bk_oliva", -20.8, -1.7, 11.2, 30.8, 1.12, 1.22)
    for yc in (14.0, 30.0):
        chandelier(lit, 0, yc, 15.0, 18.6)
        light(f"Chandelier_{int(yc)}", "PointLight", (0.0, yc, 15.5), color="#FFC27A", brightness=1.6, rng=30.0,
              shadows=True)


def _stacks(es, books, rng):
    """3 estantes-corredor (dupla face) + estantes de parede, placas de categoria e escadas deslizantes."""
    bk_c, bk_w = books
    cats = ((17.0, "HISTORIA", "CIENCIAS"), (24.0, "FILOSOFIA", "GEOGRAFIA"), (31.0, "MISTERIO", "FANTASIA"))
    for yc, la, lb in cats:
        shelf(es, bk_c, rng, "x", 8.0, 20.0, yc - 1.1, yc + 1.1, 1.0, 9.0, levels=3, bay=4.0, labels={-1: la, 1: lb})
        es.box("wood", 7.4, 8.0, yc - 1.4, yc + 1.4, 1.0, 9.4)  # cabeceira
        es.box("wood_m", 7.25, 7.45, yc - 1.2, yc + 1.2, 1.3, 9.1)
        es.box("slate2", 7.1, 7.3, yc - 0.8, yc + 0.8, 6.0, 7.4)
        es.box("gold", 7.05, 7.3, yc - 0.9, yc + 0.9, 7.4, 7.6)
        es.box("white", 7.0, 7.15, yc - 0.5, yc + 0.5, 6.5, 6.9)
    # estantes de parede (direita inteira, esquerda nos trechos sem passagem)
    shelf(es, bk_w, rng, "y", 2.0, 39.0, 22.5, 24.5, 1.0, 11.0, levels=4, faces=(-1,), bay=5.0,
          labels={-1: "LITERATURA"})
    shelf(es, bk_w, rng, "y", 41.5, 58.0, 22.5, 24.5, 1.0, 9.6, levels=3, faces=(-1,), bay=5.0, labels={-1: "POESIA"})
    shelf(es, bk_w, rng, "y", 10.0, 13.0, -24.5, -22.5, 1.0, 11.0, levels=4, faces=(1,), bay=3.0,
          labels={1: "MAPAS"})
    shelf(es, bk_w, rng, "y", 41.5, 58.0, -24.5, -22.5, 1.0, 9.6, levels=3, faces=(1,), bay=5.0, labels={1: "ARTES"})
    # easter egg: livro dourado puxado para fora na estante da direita
    es.box("gold", 21.2, 23.2, 20.2, 20.8, 6.1, 8.0)
    es.box("lamp", 21.1, 21.25, 20.3, 20.7, 6.6, 7.6)
    # escada deslizante no trilho da estante alta da direita (mesma posicao de antes)
    rolling_ladder(es, "y", -1, 22.5, 2.0, 39.0, 12.5, 1.0, 10.4, dist=2.0)
    # arandelas entre estantes (corredores ficam um pouco mais escuros que as mesas)
    for yy in (11.0, 21.0, 31.0):
        sconce(es, "-x", 24.5, yy, 12.0, name=f"Sconce_E_{int(yy)}", brightness=0.45)
    sconce(es, "+x", -24.5, 11.5, 12.0, name="Sconce_W_11", brightness=0.45)
    for xx in (-9.0, 9.0):
        sconce(es, "+y", 1.5, xx, 13.0, name=f"Sconce_Front_{int(xx)}", brightness=0.5)


def _fireplace_corner(lei, dec, lit, mz, rng, cols):
    # colunas do mezanino (com base e capitel)
    for xc in (-12.0, -4.0, 4.0, 12.0):
        mz.box("wood", xc - 0.6, xc + 0.6, 40.2, 41.4, 1.8, 9.2)
        mz.box("wood_m", xc - 0.9, xc + 0.9, 39.9, 41.7, 1.0, 1.8)
        mz.box("wood_l", xc - 0.9, xc + 0.9, 39.9, 41.7, 9.2, 10.0)
        mz.box("wood_l", xc - 0.75, xc + 0.75, 40.05, 41.55, 8.8, 9.25)
        for zz in (3.0, 6.0):
            mz.box("wood_m", xc - 0.7, xc + 0.7, 40.1, 41.5, zz, zz + 0.25)
    # lareira de pedra
    for a, b in ((-6.5, -3.6), (3.6, 6.5)):  # pilares (boca aberta no meio)
        dec.box("stone_m", a, b, 55.4, 58.5, 0.9, 9.6)
        for zz in (2.6, 4.4, 6.2):
            dec.box("stone_l", a - 0.1, b + 0.1, 55.25, 55.5, zz, zz + 0.25)
    dec.box("stone_m", -3.6, 3.6, 55.4, 58.5, 5.6, 9.6)
    dec.box("stone_m", -3.6, 3.6, 57.6, 58.5, 0.9, 5.6)
    dec.box("stone_d", -7.5, 7.5, 53.2, 58.5, 0.9, 1.5)
    dec.box("stone_d", -6.8, 6.8, 55.1, 55.5, 0.9, 1.6)
    dec.box("iron", -3.6, 3.6, 57.0, 57.6, 1.5, 5.6)  # fundo da fornalha
    for a, b in ((-3.6, -3.3), (3.3, 3.6)):
        dec.box("iron", a, b, 55.6, 57.6, 1.5, 5.6)
    dec.box("iron", -3.6, 3.6, 55.6, 57.6, 5.3, 5.6)
    dec.box("stone_l", -4.2, 4.2, 55.2, 55.5, 5.6, 6.3)
    dec.box("stone_l", -0.6, 0.6, 55.1, 55.45, 5.5, 6.6)  # pedra-chave
    for lx in (-2.2, 0.2):
        dec.box("wood", lx, lx + 2.0, 55.8, 56.6, 1.5, 2.1)
    dec.box("wood", -1.0, 1.0, 56.2, 57.0, 2.0, 2.6)
    dec.box("orange", -2.4, 2.4, 55.6, 56.9, 2.1, 3.6)
    dec.box("yellow", -1.5, 1.5, 55.5, 56.6, 2.4, 4.3)
    dec.box("lamp", -0.7, 0.7, 55.45, 56.3, 2.6, 4.8)
    light("Fireplace_Hall", "PointLight", (0.0, 54.8, 3.0), color="#FF9A3C", brightness=1.5, rng=18.0, shadows=True)
    dec.box("wood_l", -7.5, 7.5, 54.8, 58.5, 7.6, 8.2)  # consolo
    dec.box("wood_m", -7.2, 7.2, 55.2, 58.5, 7.3, 7.6)
    for cx_ in (-5.5, 5.5):
        dec.box("gold", cx_ - 0.35, cx_ + 0.35, 56.0, 56.7, 8.2, 8.4)
        dec.box("white", cx_ - 0.15, cx_ + 0.15, 56.2, 56.5, 8.4, 9.2)
        dec.box("lamp", cx_ - 0.08, cx_ + 0.08, 56.28, 56.42, 9.2, 9.5)
    dec.box("wood", -1.0, 1.0, 56.3, 57.3, 8.2, 9.6)  # relogio
    dec.box("white", -0.7, 0.7, 56.15, 56.3, 8.5, 9.3)
    dec.box("iron", -0.05, 0.05, 56.1, 56.15, 8.9, 9.25)
    book_stack(dec, rng, SOBER, 3.0, 56.6, 8.2, n=3)
    # grade da lareira, atiçador e cesto de lenha
    for gx in (-3.4, -2.2, -1.0, 0.2, 1.4, 2.6):
        dec.box("iron", gx, gx + 0.15, 54.6, 54.75, 1.5, 3.6)
    dec.box("iron", -3.4, 2.75, 54.6, 54.75, 3.5, 3.7)
    dec.box("iron", 6.9, 7.1, 54.4, 54.6, 1.5, 4.6)
    dec.box("iron", 6.7, 7.3, 54.3, 54.7, 1.5, 1.7)
    dec.box("wood_m", -8.9, -7.1, 54.0, 55.6, 1.0, 2.2)
    for k in range(3):
        dec.box("lb_logend", -8.8 + 0.55 * k, -8.35 + 0.55 * k, 54.1, 55.5, 2.1, 2.55)
    _lounge(lei, dec, lit, rng, cols)


def _pouf(p, x, y, key):
    p.box(key, x - 1.1, x + 1.1, y - 1.1, y + 1.1, 1.0, 2.3)
    p.box(key, x - 0.8, x + 0.8, y - 0.8, y + 0.8, 2.3, 2.6)
    p.box("gold", x - 0.2, x + 0.2, y - 0.2, y + 0.2, 2.6, 2.75)


def _side_table(p, x, y):
    p.box("wood_m", x - 1.1, x + 1.1, y - 1.1, y + 1.1, 1.0, 2.9)
    p.box("wood_l", x - 1.4, x + 1.4, y - 1.4, y + 1.4, 2.9, 3.25)
    p.box("wood", x - 1.0, x + 1.0, y - 1.15, y + 1.15, 1.6, 1.8)


def _lounge(lei, dec, lit, rng, cols):
    """Sala de estar sob o mezanino: sofa em U na lareira + 2 cantos de leitura (~16 lugares)."""
    dec.box("cred", -21.0, 21.0, 42.3, 53.0, 1.1, 1.25)
    dec.box("velvet", -20.3, 20.3, 43.0, 52.3, 1.12, 1.28)
    dec.box("brick_d", -8.0, 8.0, 46.8, 52.3, 1.14, 1.3)
    for gx, gy in ((-14.0, 44.2), (14.0, 44.2), (-14.0, 51.0), (14.0, 51.0), (0.0, 43.8)):
        dec.box("gold", gx - 0.45, gx + 0.45, gy - 0.45, gy + 0.45, 1.16, 1.32)
    sofa(lei, 0.0, 44.6, 1.0, "-y", w=12.0)
    sofa(lei, -10.2, 49.6, 1.0, "-x", w=9.0)
    sofa(lei, 10.2, 49.6, 1.0, "+x", w=9.0)
    for px, key in ((-5.6, "purple"), (5.6, "blue")):
        _pouf(lei, px, 51.6, key)
    lei.box("wood_m", -3.0, 3.0, 48.4, 51.0, 1.0, 2.6)
    lei.box("wood_l", -3.3, 3.3, 48.1, 51.3, 2.6, 3.0)
    lei.box("white", -0.6, 0.6, 49.1, 50.3, 3.0, 4.0)  # bule
    lei.box("white", 0.6, 1.2, 49.5, 49.9, 3.4, 3.7)
    lei.box("white", -0.3, 0.3, 49.4, 50.0, 4.0, 4.3)
    for tx, ty in ((-1.8, 48.9), (1.8, 50.7), (-2.4, 50.6), (2.4, 48.7)):
        lei.box("white", tx - 0.3, tx + 0.3, ty - 0.3, ty + 0.3, 2.95, 3.55)
        lei.box("coffee", tx - 0.2, tx + 0.2, ty - 0.2, ty + 0.2, 3.4, 3.56)
    # gato dormindo perto do fogo
    dec.box("orange", 1.6, 3.4, 53.4, 54.4, 1.3, 2.0)
    dec.box("orange", 3.1, 3.9, 53.5, 54.3, 1.3, 2.2)
    dec.box("orange", 3.2, 3.45, 53.55, 53.8, 2.2, 2.5)
    dec.box("orange", 3.2, 3.45, 54.0, 54.25, 2.2, 2.5)
    dec.box("white", 3.85, 4.0, 53.7, 54.1, 1.4, 1.8)
    dec.box("orange", 0.6, 1.7, 54.2, 54.6, 1.3, 1.6)
    dec.box("white", 0.4, 0.7, 54.2, 54.6, 1.3, 1.6)
    # cantos de leitura: 2 poltronas frente a frente + mesinha, manta, luminaria de piso
    for sx, key, cush, throw in ((-17.0, "velvet", "cred", "bk_verde"), (17.0, "slate3", "awn_w", "bk_bordo")):
        armchair(lei, sx, 45.2, 1.0, "-y", key=key, cushion=cush, throw=throw)
        armchair(lei, sx, 54.4, 1.0, "+y", key=key, cushion=cush)
        _side_table(lei, sx, 49.8)
    banker_lamp(lit, -17.0, 49.8, 3.25, name="Banker_Lounge")
    book_stack(lei, rng, SOBER, 17.0, 49.8, 3.25, n=3)
    mug(lei, 17.8, 50.6, 3.25)
    for k, (lx, ly) in enumerate(((-13.4, 44.0), (13.4, 44.0), (-13.4, 55.6), (13.4, 55.6))):
        floor_lamp(lit, lx, ly, 1.0, name=f"FloorLamp_{k}")
    lei.box("wood", 20.2, 21.6, 48.6, 51.0, 1.0, 4.0)  # porta-revistas
    for k, mk in enumerate(("red", "blue", "yellow", "leaf_d")):
        lei.box(mk, 19.95, 20.25, 48.8 + 0.55 * k, 49.15 + 0.55 * k, 2.0 + 0.3 * (k % 2), 3.8)


def _kids_corner(up, rng):
    """Area infantil (mezanino esquerdo): estante baixa com capas de frente, tapete colorido, placa."""
    x0 = -24.5
    for y0, y1 in ((41.5, 45.2), (53.6, 58.3)):
        up.box("wood_m", x0, x0 + 1.6, y0, y1, MEZ_Z, MEZ_Z + 0.4)
        up.box("wood_l", x0, x0 + 1.4, y0, y1, MEZ_Z + 0.4, MEZ_Z + 0.6)
        up.box("wood", x0, x0 + 0.3, y0, y1, MEZ_Z + 0.4, MEZ_Z + 1.9)
        for yy in (y0, y1 - 0.3):
            up.box("wood", x0, x0 + 1.6, yy, yy + 0.3, MEZ_Z, MEZ_Z + 1.9)
        up.box("wood_l", x0, x0 + 0.9, y0 + 0.3, y1 - 0.3, MEZ_Z + 1.0, MEZ_Z + 1.15)  # degrau p/ capas
        y = y0 + 0.5
        while y < y1 - 1.4:
            key = rng.choice(("red", "blue", "yellow", "leaf_d", "orange", "purple"))
            up.box(key, x0 + 0.3, x0 + 0.75, y, y + 1.1, MEZ_Z + 0.55, MEZ_Z + 1.85)
            up.box(rng.choice(("white", "yellow", "lb_sg_red")), x0 + 0.72, x0 + 0.8, y + 0.3, y + 0.8,
                   MEZ_Z + 1.0, MEZ_Z + 1.5)
            y += 1.3
    plaque(up, "+x", x0 + 0.3, 44.5, MEZ_Z + 2.0, "INFANTIL", px=0.14)
    for k, (key, r) in enumerate((("lb_sg_blue", 5.0), ("lb_sg_yel", 4.0), ("lb_sg_red", 3.0), ("lb_sg_grn", 2.0))):
        voxel_disc(up, key, -18.5, 51.0, r, MEZ_Z + 0.03 + 0.03 * k, MEZ_Z + 0.18 + 0.03 * k)


def _mezzanine(up, bk_m, lit, rng, extras):
    up.box("wood_m", -24.5, 24.5, MEZ_Y, 58.5, 10.0, MEZ_Z)
    up.box("wood", -24.5, 24.5, MEZ_Y - 0.3, MEZ_Y + 0.3, 9.5, MEZ_Z - 0.05)
    up.box("gold", -24.5, 24.5, MEZ_Y - 0.4, MEZ_Y - 0.25, 10.2, 10.45)
    for bx_ in (-21.0, -14.0, -7.0, 7.0, 14.0, 21.0):
        up.box("wood", bx_ - 0.4, bx_ + 0.4, MEZ_Y + 0.3, 55.2, 9.3, 10.0)
    # piso do mezanino em tabuas (sobre a laje)
    x = -24.4
    while x < 24.3:
        up.box(("wood_l", "wood_m")[int(round((x + 24.4) / 1.5)) % 2], x + 0.03, min(x + 1.47, 24.4), MEZ_Y + 0.45,
               58.45, MEZ_Z - 0.02, MEZ_Z + 0.06, exact=True)
        x += 1.5
    # balaustrada (vao para a escada em caracol): balaustres torneados em degraus
    x = -24.0
    while x <= 24.01:
        if not (-21.2 < x < -16.8):
            up.box("wood_l", x - 0.18, x + 0.18, MEZ_Y + 0.05, MEZ_Y + 0.45, MEZ_Z, 14.0)
            up.box("wood_m", x - 0.28, x + 0.28, MEZ_Y - 0.05, MEZ_Y + 0.55, MEZ_Z + 1.2, MEZ_Z + 1.6)
        x += 1.2
    for a, b in ((-24.5, -21.2), (-16.8, 24.5)):
        up.box("wood_m", a, b, MEZ_Y - 0.05, MEZ_Y + 0.55, 14.0, 14.5)
        up.box("wood_l", a, b, MEZ_Y - 0.15, MEZ_Y + 0.65, 14.45, 14.65)
        up.box("wood_m", a, b, MEZ_Y + 0.05, MEZ_Y + 0.45, MEZ_Z, MEZ_Z + 0.4)
    for px in (-21.4, -16.6):
        up.box("wood", px - 0.35, px + 0.35, MEZ_Y - 0.1, MEZ_Y + 0.6, MEZ_Z, 15.0)
        up.box("gold", px - 0.45, px + 0.45, MEZ_Y - 0.2, MEZ_Y + 0.7, 15.0, 15.5)
    # estante alta do fundo + escada deslizante + easter eggs
    shelf(up, bk_m, rng, "x", -12.0, 12.0, 56.4, 58.5, MEZ_Z, 19.5, levels=4, faces=(-1,), bay=4.0,
          labels={-1: "CLASSICOS"})
    rolling_ladder(up, "x", -1, 56.4, -12.0, 12.0, -6.0, MEZ_Z, 18.6, dist=2.0)
    up.box("gold", -0.3, 0.3, 55.5, 57.4, 15.2, 17.0)
    up.box("lamp", -0.35, 0.35, 55.4, 55.55, 16.6, 17.1)
    up.box("bone", 9.6, 11.2, 56.9, 58.0, 19.65, 20.65)
    up.box("bone", 11.0, 12.0, 57.05, 57.85, 19.75, 20.45)
    up.box("bone_d", 9.8, 11.8, 57.0, 57.9, 19.6, 19.95)
    up.box("iron", 10.0, 10.4, 56.85, 57.0, 20.15, 20.45)
    up.box("white", 11.3, 11.45, 56.95, 57.1, 19.95, 20.15)
    # sofa olhando para o salao + luminarias
    sofa(up, 0, 43.4, MEZ_Z, "+y", w=8.0, key="slate3", cushion="awn_w")
    for k, lx in enumerate((-6.0, 6.0)):
        floor_lamp(lit, lx, 43.4, MEZ_Z, name=f"FloorLamp_Mez_{k}")
    # area infantil (esquerda): pufes, tapete redondo colorido, estante baixa
    _kids_corner(up, rng)
    for bx_, by_, k in ((-21.0, 47.5, "cpink"), (-15.0, 48.5, "blue"), (-19.0, 55.0, "r_rare")):
        extras["beanbag"](up, bx_, by_, MEZ_Z, k)
    book_stack(up, rng, ACCENT, -16.5, 52.5, MEZ_Z + 0.2, n=4)
    # xadrez (direita)
    up.box("wood", 16.4, 17.6, 46.4, 47.6, MEZ_Z, MEZ_Z + 2.6)
    up.box("wood_l", 15.0, 19.0, 45.0, 49.0, MEZ_Z + 2.6, MEZ_Z + 3.0)
    for i in range(8):
        for j in range(8):
            up.box("white" if (i + j) % 2 == 0 else "iron", 15.4 + 0.4 * i, 15.8 + 0.4 * i, 45.4 + 0.4 * j,
                   45.8 + 0.4 * j, MEZ_Z + 3.0, MEZ_Z + 3.08)
    for (i, j, k, h) in ((0, 1, "white2", 0.5), (2, 1, "white2", 0.5), (3, 0, "white2", 0.9), (4, 0, "white2", 1.0),
                         (5, 6, "slate1", 0.5), (3, 7, "slate1", 0.9), (4, 7, "slate1", 1.0), (6, 5, "slate1", 0.5)):
        px, py = 15.6 + 0.4 * i, 45.6 + 0.4 * j
        up.box(k, px - 0.13, px + 0.13, py - 0.13, py + 0.13, MEZ_Z + 3.08, MEZ_Z + 3.08 + h)
    lib_chair(up, 13.9, 47.0, MEZ_Z, "-x")
    lib_chair(up, 20.1, 47.0, MEZ_Z, "+x")
    # telescopio apontando para a janela do fundo
    for lx, ly in ((16.0, 54.2), (18.0, 54.2), (17.0, 56.0)):
        up.box("iron", lx - 0.15, lx + 0.15, ly - 0.15, ly + 0.15, MEZ_Z, MEZ_Z + 4.0)
    up.box("iron", 16.5, 17.5, 54.4, 55.4, MEZ_Z + 3.8, MEZ_Z + 4.4)
    for k in range(5):
        r_ = 0.5 - 0.04 * k - (0.07 if k % 2 else 0.0)
        up.box("gold" if k % 2 == 0 else "slate2", 17.0 - r_, 17.0 + r_, 53.6 + 0.8 * k, 54.5 + 0.8 * k,
               MEZ_Z + 4.0 + 0.45 * k, MEZ_Z + 4.0 + 0.45 * k + 2 * r_)
    up.box("glass", 16.55, 17.45, 57.6, 57.75, MEZ_Z + 5.9, MEZ_Z + 6.8)
    for px, py in ((-23.0, 42.5), (23.0, 42.5)):
        extras["potted_plant"](up, px, py, z=MEZ_Z)
    for xx in (-9.0, 9.0):
        sconce(lit, "-y", 58.5, xx, 20.5, name=f"Sconce_Mez_{int(xx)}")


def build(P, rng, cols, extras):
    """P: dict de LegacyPart por subpasta (Piso, Paredes, Estantes, Livros_Corredores, Livros_Parede,
    Livros_Mezanino, Leitura, Balcao, Decoracao, Iluminacao, Mezanino, Colecao). Retorna (luzes, slots OG)."""
    LIGHTS.clear()
    _floors(P["Piso"])
    _walls(P["Paredes"])
    _entrance(P["Balcao"], P["Decoracao"], P["Iluminacao"], rng, cols)
    _front_wall_life(P["Decoracao"])
    _reading_hall(P["Leitura"], P["Iluminacao"], rng, cols)
    _stacks(P["Estantes"], (P["Livros_Corredores"], P["Livros_Parede"]), rng)
    _fireplace_corner(P["Leitura"], P["Decoracao"], P["Iluminacao"], P["Mezanino"], rng, cols)
    spiral_stair(P["Mezanino"], -19.0, 36.0, 1.0, MEZ_Z)
    _mezzanine(P["Mezanino"], P["Livros_Mezanino"], P["Iluminacao"], rng, extras)
    og_lights, og_slots = og_collection.build(P["Colecao"], rng, dict(extras, voxel_disc=voxel_disc))
    return list(og_lights) + list(LIGHTS), og_slots
