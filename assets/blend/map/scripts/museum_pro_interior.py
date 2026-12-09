"""Interior do Museu das Raridades (chamado por museum_pro.build). Mesmo salao e mesmo fluxo do original:

  entrada/recepcao (y 1.5..13, piso xadrez) -> passadeira -> plataforma de escavacao com o T-Rex
  (x +-19, y 17..33, cordas de veludo em x +-21, y 15..35) -> alas laterais atras dos paineis x +-27
  (oeste RARIDADES: vitrines de cristais; leste CLASSICOS: pedestais escalonados) -> galeria dos fundos
  (quadros 01-04 e bancos). As 9 telas, o T-Rex e a colisao mantem nomes e posicoes do original.
"""

import math

import bmesh
import voxel_arch_kit as va

T = 1.5
FZ = 1.0
CEIL = 26.0
XI0, XI1, YI0, YI1 = -38.5, 38.5, 1.5, 48.5  # faces internas das paredes
FRONT_BAYS = [(-38.75, -33.25), (-31.75, -26.25), (-24.75, -19.25), (-17.75, -12.25),
              (12.25, 17.75), (19.25, 24.75), (26.25, 31.75), (33.25, 38.75)]
SIDE_BAYS = [(2.75, 8.25), (9.75, 15.25), (16.75, 22.25), (23.75, 29.25), (30.75, 36.25), (37.75, 43.25)]
UP_WIN = [(-37.5, -32.5), (-28.5, -23.5), (-16.5, -11.5), (11.5, 16.5), (23.5, 28.5), (32.5, 37.5)]
SIDE_WIN = [(15.0, 20.0), (30.0, 35.0)]
BACK_WIN = [(-36.0, -30.0), (30.0, 36.0)]
DRUM_I = (-15.5, 15.5, 9.5, 40.5)  # faces internas do lanternim
DRUM_WX = [(-10.0, -6.0), (-2.0, 2.0), (6.0, 10.0)]
DRUM_WY = [(14.0, 18.0), (23.0, 27.0), (32.0, 36.0)]

PAL_IN = {
    "mu_teal": ("2B5F63", 0.7), "mu_teal2": ("255458", 0.72), "mu_teal3": ("32696D", 0.7),
    "mu_marble1": ("EEEDEA", 0.2), "mu_marble2": ("D9D6CF", 0.22), "mu_marble_d": ("2E3238", 0.2),
    "mu_wood_h": ("9A7352", 0.6), "mu_wood_h2": ("84603F", 0.62),
    "mu_sand": ("D9C48E", 0.9), "mu_sand2": ("CDB57C", 0.9), "mu_sand_d": ("B89C64", 0.92),
    "mu_bone": ("E6D8B4", 0.62), "mu_bone_d": ("B39A72", 0.68), "mu_orange": ("F08A24", 0.5),
    "mu_silver": ("C9CED6", 0.25), "mu_paper": ("F2EEE2", 0.8), "mu_screen": ("1F2B33", 0.2),
}
NO_STUDS_IN = {"mu_marble1", "mu_marble2", "mu_marble_d", "mu_bone", "mu_bone_d", "mu_silver", "mu_paper", "mu_screen",
               "mu_orange", "mu_teal", "mu_teal2", "mu_teal3"}

# (face, plano, centro u, z0, largura, altura) - identico ao gallery_frame original
SLOTS = (("-y", 48.5, -24, 6.5, 8.0, 4.5), ("-y", 48.5, -7, 13.0, 5.6, 3.15), ("-y", 48.5, 10, 7.5, 7.2, 4.05),
         ("-y", 48.5, 23, 17.5, 6.4, 3.6), ("+y", 1.5, -20, 17.0, 5.6, 3.15), ("+y", 1.5, 0, 16.8, 8.0, 4.5),
         ("+y", 1.5, 20, 18.2, 5.0, 2.8), ("-x", -27.5, 25, 5.5, 7.2, 4.05), ("+x", 27.5, 22, 6.5, 6.4, 3.6))
COLLISION = (-21.0, 21.0, 15.0, 35.0, 1.05, 11.5)


def _pt(face, fp, u, n, z):
    return {"-y": (u, fp - n, z), "+y": (u, fp + n, z), "-x": (fp - n, u, z), "+x": (fp + n, u, z)}[face]


def _box_face(face, fp, u0, u1, n0, n1, z0, z1):
    a = {"-y": (u0, u1, fp - n1, fp - n0), "+y": (u0, u1, fp + n0, fp + n1),
         "-x": (fp - n1, fp - n0, u0, u1), "+x": (fp + n0, fp + n1, u0, u1)}[face]
    return (a[0], a[1], a[2], a[3], z0, z1)


# ============================================================================= contrato (telas, T-Rex, colisao)
def reserve(c):
    """Registra as telas e a colisao (objetos fora do Builder) e devolve quem os cria no fim."""
    c.B.palette.update(PAL_IN)
    c.B.no_studs |= NO_STUDS_IN
    for face, fp, cx, z0, cw, ch in SLOTS:
        c.reg_box(_box_face(face, fp, cx - cw / 2 - 0.1, cx + cw / 2 + 0.1, 0.52, 0.62, z0 - 0.1, z0 + ch + 0.1))
    c.reg_box(COLLISION)

    def make(col, origin):
        ns, S = c.ns, c.ns["S"]
        out = []
        for slot, (face, fp, cx, z0, cw, ch) in enumerate(SLOTS, start=1):
            out.append(ns["canvas_obj"](col, origin, f"SM_LM_Museum_Canvas_{slot:02d}", face, fp, cx - cw / 2 - 0.1,
                                        cx + cw / 2 + 0.1, 0.52, 0.62, z0 - 0.1, z0 + ch + 0.1))
        bm_t, keys_t, _ = ns["museum_trex"].build_trex(S, 0, 25, 2.6)
        out.append(ns["kit"].finalize_bmesh_object(col, "SM_LM_Museum_TRex", bm_t, [ns["mat"](k) for k in keys_t],
                                                   location=origin))
        out.append(ns["museum_collision"](col, origin))
        return out
    return make


# ============================================================================= pisos
def stone_grid(c, p, area, z0, z1, keys, tile=3.0, origin=(0.0, 0.0), hidden=()):
    a0, a1, b0, b1 = area
    x = origin[0] + math.floor((a0 - origin[0]) / tile) * tile
    while x < a1 - 0.05:
        y = origin[1] + math.floor((b0 - origin[1]) / tile) * tile
        while y < b1 - 0.05:
            xa, xb, ya, yb = max(x, a0) + 0.04, min(x + tile, a1) - 0.04, max(y, b0) + 0.04, min(y + tile, b1) - 0.04
            if xb - xa > 0.25 and yb - ya > 0.25 and not any(h[0] <= xa and xb <= h[1] and h[2] <= ya and yb <= h[3]
                                                             for h in hidden):
                c.B.ex(p, keys[c.rng.randrange(len(keys))], xa, xb, ya, yb, z0, z1)
            y += tile
        x += tile


def floors(c):
    B, p, pw = c.B, c.part("Interior_Piso"), c.part("Interior_PisoMadeira")
    z0, z1 = 0.78, FZ
    va.checker_floor(B, p, (XI0 + 0.03, XI1 - 0.03, YI0 + 0.03, 13.0), z0, z1, keys=("mu_marble1", "mu_marble_d"),
                     tile=2.0, origin=(-1.0, 1.0), hidden=[(-3.1, 3.1, 1.5, 11.6)])
    stone_grid(c, p, (-27.45, 27.45, 13.05, 35.95), z0, z1, ("mu_marble1", "mu_marble2", "mu_marble2"), tile=3.0,
               origin=(-1.5, 13.0), hidden=[(-19.7, 19.7, 16.3, 33.7)])
    for room in ((XI0 + 0.03, -27.55, 13.05, YI1 - 0.03), (27.55, XI1 - 0.03, 13.05, YI1 - 0.03),
                 (-27.42, 27.42, 36.05, YI1 - 0.03)):
        va.herringbone_floor(B, pw, room, z0, z1, keys=("mu_wood_h", "mu_wood_h2"), unit=0.75)
    # filetes de latao entre as zonas
    B.bx(p, "mu_gold", XI0 + 0.02, XI1 - 0.02, 12.96, 13.09, 0.9, 1.04, j=0.01)
    for s in (-1, 1):
        B.bx(p, "mu_gold", *sorted((s * 27.44, s * 27.56)), 13.09, 48.45, 0.9, 1.04, j=0.01)
    B.bx(p, "mu_gold", -27.44, 27.44, 35.94, 36.06, 0.9, 1.04, j=0.01)
    # passadeira vermelha da entrada (mesma do original) com bordas douradas
    B.bx(p, "mu_velvet", -3.0, 3.0, 1.55, 11.5, 0.95, 1.1, j=0.01)
    for a in (-3.2, 2.9):
        B.bx(p, "mu_gold", a, a + 0.3, 1.55, 11.5, 0.95, 1.13, j=0.01)
    B.bx(p, "mu_velvet_d", -2.4, 2.4, 2.0, 11.0, 1.05, 1.15, j=0.01)


# ============================================================================= paredes internas
def wall_skin(c, face, fp, u0, u1, openings, lam_skips, top=24.4):
    """Lambri de madeira ate 4.5 (kit), reboco verde-azulado em paineis, friso dourado (trilho de quadros)."""
    B, p = c.B, c.part("Interior_Paredes")
    va.wainscot(B, p, face, fp, u0, u1, FZ, skips=lam_skips, height=3.5, keys=("mu_wood", "mu_wood_m"), trim="mu_gold")
    holes = [(a - 0.1, b + 0.1, z0 - 0.1, z1 + 0.1) for a, b, z0, z1 in openings]
    for a0, a1, b0, b1 in va.rect_minus(u0 + 0.02, u1 - 0.02, 4.85, top, holes):
        if a1 - a0 > 0.25 and b1 - b0 > 0.25:
            B.fb(p, "mu_teal", face, fp, a0, a1, -0.06, 0.05, b0, b1, j=0.02)
    for a, b in va.sub_intervals([(u0 + 0.02, u1 - 0.02)], [(h[0], h[1]) for h in openings if h[2] < 16.3 < h[3]]):
        B.fb(p, "mu_gold", face, fp, a, b, -0.06, 0.18, 16.0, 16.18, j=0.01)
        B.fb(p, "mu_teal2", face, fp, a, b, -0.06, 0.12, 14.9, 15.2, j=0.01)


def crown(c, runs, z0, layers):
    """Sanca/cimalha interna em camadas; runs = (face, fp, u0, u1, side) - laterais encolhem por n
    nas quinas internas (nunca sobrepoe a corrida da frente/fundo)."""
    B, p = c.B, c.part("Interior_Paredes")
    z = z0
    for h, n, key in layers:
        for face, fp, u0, u1, side in runs:
            a, b = (u0 + n + 0.01, u1 - n - 0.01) if side else (u0, u1)
            B.fb(p, key, face, fp, a, b, -0.09, n, z, z + h, exact=True)
        z += h - 0.05


def walls(c):
    lam_front = [(a, b, 2.5, 14.5) for a, b in FRONT_BAYS] + [(-11.0, 11.0, FZ, 13.6)]
    open_front = lam_front + [(a, b, 17.6, 24.1) for a, b in UP_WIN]
    wall_skin(c, "+y", YI0, XI0, XI1, open_front, lam_front)
    lam_side = [(a, b, 2.5, 14.5) for a, b in SIDE_BAYS]
    open_side = lam_side + [(a, b, 17.6, 24.1) for a, b in SIDE_WIN]
    wall_skin(c, "+x", XI0, YI0 + 0.25, YI1 - 0.25, open_side, lam_side)
    wall_skin(c, "-x", XI1, YI0 + 0.25, YI1 - 0.25, open_side, lam_side)
    wall_skin(c, "-y", YI1, XI0, XI1, [(a, b, 17.6, 24.1) for a, b in BACK_WIN], [])
    runs = [("+y", YI0, XI0, XI1, False), ("-y", YI1, XI0, XI1, False), ("+x", XI0, YI0, YI1, True),
            ("-x", XI1, YI0, YI1, True)]
    crown(c, runs, 24.4, ((0.45, 0.3, "mu_white"), (0.65, 0.6, "mu_white2"), (0.7, 0.95, "mu_white")))
    B, p = c.B, c.part("Interior_Paredes")
    # peitoris internos das vitrines e das janelas altas
    for face, fp, bays in (("+y", YI0, FRONT_BAYS), ("+x", XI0, SIDE_BAYS), ("-x", XI1, SIDE_BAYS)):
        for a, b in bays:
            B.fb(p, "mu_wood_m", face, fp, a - 0.15, b + 0.15, -0.06, 0.45, 2.25, 2.5, j=0.01)
    for face, fp, wins in (("+y", YI0, UP_WIN), ("+x", XI0, SIDE_WIN), ("-x", XI1, SIDE_WIN), ("-y", YI1, BACK_WIN)):
        for a, b in wins:
            B.fb(p, "mu_white", face, fp, a - 0.3, b + 0.3, -0.06, 0.55, 17.6, 18.02, j=0.01)
            for s0, s1 in ((a - 0.45, a + 0.02), (b - 0.02, b + 0.45)):
                B.fb(p, "mu_white2", face, fp, s0, s1, -0.06, 0.22, 17.95, 24.35, j=0.01)
    # portal interno da porta principal (guarnicao + cimalha)
    for s in (-1, 1):
        B.fb(p, "mu_white", "+y", YI0, *sorted((s * 5.0, s * 5.85)), -0.06, 0.38, FZ, 12.9, j=0.01)
    B.fb(p, "mu_white", "+y", YI0, -5.85, 5.85, -0.06, 0.4, 12.0, 13.0, j=0.01)
    B.fb(p, "mu_white2", "+y", YI0, -6.3, 6.3, -0.06, 0.6, 12.95, 13.45, j=0.01)
    # lanternim por dentro: reboco, cimalha, vigas e medalhao do forro
    dx0, dx1, dy0, dy1 = DRUM_I
    for face, fp, u0, u1, wins in (("+y", dy0, dx0, dx1, DRUM_WX), ("-y", dy1, dx0, dx1, DRUM_WX),
                                   ("+x", dx0, dy0 + 0.2, dy1 - 0.2, DRUM_WY), ("-x", dx1, dy0 + 0.2, dy1 - 0.2, DRUM_WY)):
        holes = [(a - 0.2, b + 0.2, 34.8, 39.2) for a, b in wins]
        for a0, a1, b0, b1 in va.rect_minus(u0 + 0.02, u1 - 0.02, CEIL + 0.3, 39.6, holes):
            if a1 - a0 > 0.25 and b1 - b0 > 0.25:
                B.fb(p, "mu_teal2", face, fp, a0, a1, -0.06, 0.05, b0, b1, j=0.02)
        B.fb(p, "mu_gold", face, fp, u0 + 0.6, u1 - 0.6, -0.06, 0.22, 33.6, 33.8, j=0.01)
        for a, b in wins:
            B.fb(p, "mu_white", face, fp, a - 0.3, b + 0.3, -0.06, 0.5, 34.6, 35.02, j=0.01)
    crown(c, [("+y", dy0, dx0, dx1, False), ("-y", dy1, dx0, dx1, False), ("+x", dx0, dy0, dy1, True),
              ("-x", dx1, dy0, dy1, True)], 39.6, ((0.45, 0.3, "mu_white"), (0.55, 0.55, "mu_white2"), (0.6, 0.85, "mu_white")))


# ============================================================================= teto em caixotoes
def ceiling(c):
    B, p = c.B, c.part("Interior_Teto")
    xs = [XI0, -31.5, -24.5, -17.0, -8.5, 0.0, 8.5, 17.0, 24.5, 31.5, XI1]
    ys = [YI0, 8.0, 15.0, 22.0, 29.0, 36.0, 42.0, YI1]
    hole = (-17.0, 17.0, 8.0, 42.0)

    def in_hole(xa, xb, ya, yb):
        return xa >= hole[0] - 0.01 and xb <= hole[1] + 0.01 and ya >= hole[2] - 0.01 and yb <= hole[3] + 0.01
    for xa, xb in zip(xs, xs[1:]):
        for ya, yb in zip(ys, ys[1:]):
            if in_hole(xa, xb, ya, yb):
                continue
            ca0, ca1 = xa + (0.95 if xa == XI0 else 0.45), xb - (0.95 if xb == XI1 else 0.45)
            cb0, cb1 = ya + (0.95 if ya == YI0 else 0.45), yb - (0.95 if yb == YI1 else 0.45)
            B.bx(p, "mu_white2", ca0, ca1, cb0, cb1, CEIL - 0.2, CEIL + 0.05, j=0.01)
            for q in ((ca0, ca1, cb0, cb0 + 0.45), (ca0, ca1, cb1 - 0.45, cb1), (ca0, ca0 + 0.45, cb0 + 0.45, cb1 - 0.45),
                      (ca1 - 0.45, ca1, cb0 + 0.45, cb1 - 0.45)):
                B.bx(p, "mu_white", *q, CEIL - 0.6, CEIL - 0.1, j=0.01)
            mx, my = (ca0 + ca1) / 2, (cb0 + cb1) / 2
            B.disc(p, "mu_cream3", mx, my, 0.9, CEIL - 0.45, CEIL - 0.15)
            B.disc(p, "mu_gold", mx, my, 0.45, CEIL - 0.7, CEIL - 0.4)
    # vigas (todas as linhas internas da grade, fora do vao do lanternim)
    for x in xs[1:-1]:
        for ya, yb in zip(ys, ys[1:]):
            if hole[0] - 0.01 <= x <= hole[1] + 0.01 and ya >= hole[2] - 0.01 and yb <= hole[3] + 0.01:
                if abs(abs(x) - 17.0) > 0.01:
                    continue
            w = 0.8 if abs(abs(x) - 17.0) > 0.01 else 1.3
            B.bx(p, "mu_white", x - w / 2, x + w / 2, ya - 0.4, yb + 0.4, CEIL - (1.2 if w < 1 else 1.7), CEIL + 0.05, j=0.02)
    for y in ys[1:-1]:
        for xa, xb in zip(xs, xs[1:]):
            if in_hole(xa, xb, y - 0.01, y + 0.01) and abs(y - 8.0) > 0.01 and abs(y - 42.0) > 0.01:
                continue
            w = 0.8 if y not in (8.0, 42.0) else 1.3
            B.bx(p, "mu_white", xa - 0.4, xb + 0.4, y - w / 2, y + w / 2, CEIL - (1.15 if w < 1 else 1.65), CEIL + 0.05,
                 j=0.02)
    # anel do vao do lanternim: filete dourado e denticulos
    for a0, a1, b0, b1 in ((-17.9, 17.9, 7.1, 7.4), (-17.9, 17.9, 42.6, 42.9), (-17.9, -17.6, 7.4, 42.6), (17.6, 17.9, 7.4, 42.6)):
        B.bx(p, "mu_gold", a0, a1, b0, b1, CEIL - 1.85, CEIL - 1.6, j=0.01)
    # forro do lanternim: vigas em cruz e medalhao central
    dx0, dx1, dy0, dy1 = DRUM_I
    top = 41.0
    for x in (-7.75, 0.0, 7.75):
        B.bx(p, "mu_white", x - 0.45, x + 0.45, dy0 + 0.6, dy1 - 0.6, top - 0.8, top + 0.05, j=0.02)
    for y in (17.25, 25.0, 32.75):
        B.bx(p, "mu_white", dx0 + 0.6, dx1 - 0.6, y - 0.45, y + 0.45, top - 0.75, top + 0.05, j=0.02)
    B.disc(p, "mu_gold", 0.0, 25.0, 2.0, top - 1.1, top - 0.7)
    B.disc(p, "mu_cream3", 0.0, 25.0, 1.3, top - 1.35, top - 1.0)


# ============================================================================= plataforma do T-Rex
def platform(c):
    B, p, rng = c.B, c.part("Interior"), c.rng
    mp = c.mp
    B.bx(p, "mu_stone3", -19.6, 19.6, 16.4, 33.6, 0.8, 1.4, j=0.02)
    B.bx(p, "mu_stone2", -19.0, 19.0, 17.0, 33.0, 1.3, 2.2, j=0.02)
    for face, fp, u0, u1 in (("-y", 17.0, -19.4, 19.4), ("+y", 33.0, -19.4, 19.4), ("-x", -19.0, 17.2, 32.8),
                             ("+x", 19.0, 17.2, 32.8)):
        mp.ashlar(c, p, face, fp, u0, u1, 1.4, 2.25, bw=2.0, bh=0.45, keys=mp.STONE, proud=0.15, dark="mu_stone3")
    for q in ((-19.4, 19.4, 16.6, 17.0), (-19.4, 19.4, 33.0, 33.4), (-19.4, -19.0, 17.0, 33.0), (19.0, 19.4, 17.0, 33.0)):
        B.bx(p, "mu_gold", *q, 2.15, 2.4, j=0.01)
    B.bx(p, "mu_sand", -18.6, 18.6, 17.4, 32.6, 2.0, 2.6, j=0.0)
    for _ in range(26):  # manchas de areia/terra (variacao de tom), longe das patas
        w, d = rng.uniform(1.0, 3.2), rng.uniform(0.8, 2.4)
        x, y = rng.uniform(-18.0, 18.0 - w), rng.uniform(17.8, 32.2 - d)
        B.bx(p, ("mu_sand2", "mu_sand_d")[rng.randrange(2)], x, x + w, y, y + d, 2.5, 2.66, j=0.01)
    for rx, ry, rs in ((-15, 30.5, 1.0), (13, 19.3, 0.8), (-9, 19.3, 0.6), (16, 31.0, 0.7), (-17.2, 23.0, 0.7)):
        B.bx(p, "mu_stone2", rx - rs, rx + rs, ry - rs * 0.8, ry + rs * 0.8, 2.5, 2.6 + rs, j=0.02)
        B.bx(p, "mu_stone1", rx - rs * 0.6, rx + rs * 0.4, ry - rs * 0.5, ry + rs * 0.6, 2.55 + rs, 2.9 + rs, j=0.02)
    # quadricula de escavacao com estacas, barbante, ossos meio enterrados e ferramentas (canto frente-esq.)
    gx0, gx1, gy0, gy1 = -16.5, -8.5, 17.9, 20.6
    for x in (gx0, (gx0 + gx1) / 2, gx1):
        for y in (gy0, gy1):
            B.bx(p, "mu_wood_l", x - 0.12, x + 0.12, y - 0.12, y + 0.12, 2.3, 3.3, j=0.01)
            B.bx(p, "mu_red", x - 0.04, x + 0.35, y - 0.03, y + 0.03, 2.95, 3.3, j=0.005)
    for y in (gy0, gy1):
        B.bx(p, "mu_paper", gx0, gx1, y - 0.04, y + 0.04, 3.0, 3.07, j=0.005)
    for x in (gx0, (gx0 + gx1) / 2, gx1):
        B.bx(p, "mu_paper", x - 0.04, x + 0.04, gy0, gy1, 3.07, 3.14, j=0.005)
    for (x, y, w, d) in ((-15.4, 18.8, 1.8, 0.4), (-12.0, 19.4, 0.5, 0.5), (-11.2, 18.4, 1.2, 0.35), (-14.1, 19.8, 0.4, 0.4)):
        B.bx(p, "mu_bone", x, x + w, y, y + d, 2.45, 2.85, j=0.01)
        B.bx(p, "mu_bone_d", x + 0.1, x + w - 0.1, y - 0.05, y + d + 0.05, 2.45, 2.7, j=0.01)
    B.bx(p, "mu_wood_m", -9.9, -8.9, 19.0, 19.25, 2.55, 2.7, j=0.005)  # pincel
    B.bx(p, "mu_black", -8.95, -8.6, 18.95, 19.3, 2.55, 2.75, j=0.005)
    B.bx(p, "mu_silver", -13.2, -12.6, 20.0, 20.4, 2.55, 2.65, j=0.005)  # colher de pedreiro
    B.bx(p, "mu_wood_m", -12.65, -12.0, 20.12, 20.28, 2.6, 2.75, j=0.005)
    B.disc(p, "mu_navy2", -6.5, 19.0, 0.55, 2.55, 3.4)  # balde
    B.disc(p, "mu_sand_d", -6.5, 19.0, 0.42, 3.2, 3.45)
    # postes e cordas de veludo (mesmas posicoes) em catenaria
    posts = [(x, y) for y in (15.0, 35.0) for x in (-21.0, -10.5, 0.0, 10.5, 21.0)] + [(-21.0, 25.0), (21.0, 25.0)]
    for x, y in posts:
        B.disc(p, "mu_gold_d", x, y, 0.6, 0.95, 1.25)
        B.bx(p, "mu_gold", x - 0.2, x + 0.2, y - 0.2, y + 0.2, 1.2, 3.95, j=0.01)
        B.bx(p, "mu_gold_d", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 3.4, 3.6, j=0.01)
        B.disc(p, "mu_gold", x, y, 0.45, 3.9, 4.45)
    spans = []
    for y in (15.0, 35.0):
        xs = (-21.0, -10.5, 0.0, 10.5, 21.0)
        spans += [((a, y), (b, y)) for a, b in zip(xs, xs[1:])]
    for x in (-21.0, 21.0):
        spans += [((x, 15.0), (x, 25.0)), ((x, 25.0), (x, 35.0))]
    for (xa, ya), (xb, yb) in spans:
        prev = None
        n = 12
        for s in range(n + 1):
            t = s / n
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            z = 3.75 - 0.7 * 4 * t * (1 - t)
            if prev is not None:
                px, py, pz = prev
                B.bx(p, "mu_velvet", min(px, x) - 0.12, max(px, x) + 0.12, min(py, y) - 0.12, max(py, y) + 0.12,
                     min(z, pz) - 0.12, max(z, pz) + 0.12, j=0.01)
            prev = (x, y, z)
    lectern(c, p, 0.0, 12.5)


def lectern(c, p, x, y):
    """Placa informativa do T-Rex (mesmo lugar): pe de pedra, poste marinho, prancha inclinada em degraus."""
    B = c.B
    B.bx(p, "mu_stone1", x - 1.0, x + 1.0, y - 0.7, y + 0.7, 0.95, 1.35, j=0.01)
    B.bx(p, "mu_navy", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 1.3, 3.7, j=0.01)
    B.bx(p, "mu_gold_d", x - 2.4, x + 2.4, y - 0.35, y + 0.15, 3.4, 5.9, j=0.01)
    B.bx(p, "mu_gold_d", x - 2.4, x + 2.4, y - 0.15, y + 0.45, 5.85, 6.25, j=0.01)
    B.bx(p, "mu_navy", x - 2.2, x + 2.2, y - 0.5, y - 0.2, 3.6, 5.75, j=0.01)
    fp = y - 0.5
    va.text(B, p, "mu_gold", "-y", fp, x, 4.65, "T-REX", 0.17, -0.05, 0.06)
    va.text(B, p, "mu_white", "-y", fp, x, 4.05, "PALEONTOLOGIA", 0.072, -0.05, 0.05)
    B.fb(p, "mu_white2", "-y", fp, x - 1.7, x + 1.7, -0.05, 0.04, 3.75, 3.83, j=0.005)
    c.light("Spot_TRex_Placa", "SpotLight", (x, y - 3.0, 9.0), "spot", brightness=1.2, rng=12, angle=35,
            target=[x, y, 4.6])


# ============================================================================= paineis, quadros, portais
def expo_panels(c):
    B, p = c.B, c.part("Interior")
    for s in (-1, 1):
        a, b = sorted((s * 26.5, s * 27.5))
        B.bx(p, "mu_navy2", a, b, 17.0, 33.0, 0.9, 13.0, j=0.02)
        B.bx(p, "mu_wood", a - 0.2, b + 0.2, 16.8, 33.2, 0.9, 2.0, j=0.02)
        B.bx(p, "mu_gold", a - 0.15, b + 0.15, 16.85, 33.15, 1.95, 2.12, j=0.01)
        B.bx(p, "mu_navy_d", a - 0.25, b + 0.25, 16.75, 33.25, 12.95, 13.35, j=0.02)
        B.bx(p, "mu_gold", a - 0.3, b + 0.3, 16.7, 33.3, 13.3, 13.55, j=0.01)
        for y in (17.0, 33.0):  # testeiras das pontas
            B.bx(p, "mu_white", a - 0.1, b + 0.1, y - 0.25, y + 0.25, 2.0, 12.95, j=0.01)
    # painel oeste (face para o T-Rex): 3 nichos com fosseis
    fp = -26.5
    for k, yc in enumerate((20.5, 25.0, 29.5)):
        B.fb(p, "mu_gold", "+x", fp, yc - 1.7, yc + 1.7, -0.06, 0.3, 6.0, 9.8, j=0.01)
        B.fb(p, "mu_teal2", "+x", fp, yc - 1.4, yc + 1.4, 0.2, 0.36, 6.3, 9.5, j=0.01)
        B.fb(p, "mu_gold_d", "+x", fp, yc - 1.5, yc + 1.5, -0.06, 0.9, 5.7, 6.05, j=0.01)
        if k == 0:  # garra
            for i in range(3):
                B.fb(p, "mu_bone", "+x", fp, yc - 0.9 + i * 0.7, yc - 0.6 + i * 0.7, 0.3, 0.7, 6.05, 7.6 + 0.3 * i, j=0.01)
                B.fb(p, "mu_bone_d", "+x", fp, yc - 0.85 + i * 0.7, yc - 0.65 + i * 0.7, 0.3, 0.62, 7.5 + 0.3 * i, 8.4 + 0.2 * i, j=0.01)
        elif k == 1:  # cranio pequeno
            B.fb(p, "mu_bone", "+x", fp, yc - 1.1, yc + 1.0, 0.3, 0.95, 6.05, 7.4, j=0.01)
            B.fb(p, "mu_bone", "+x", fp, yc - 0.8, yc + 0.6, 0.3, 0.9, 7.35, 8.3, j=0.01)
            B.fb(p, "mu_black", "+x", fp, yc + 0.0, yc + 0.35, 0.85, 1.0, 7.6, 7.95, j=0.005)
            for i in range(4):
                B.fb(p, "mu_white2", "+x", fp, yc - 0.9 + i * 0.45, yc - 0.7 + i * 0.45, 0.85, 1.0, 6.05, 6.45, j=0.005)
        else:  # vertebra
            B.fb(p, "mu_bone", "+x", fp, yc - 0.5, yc + 0.5, 0.3, 0.8, 6.05, 7.4, j=0.01)
            B.fb(p, "mu_bone_d", "+x", fp, yc - 0.2, yc + 0.2, 0.3, 0.7, 7.35, 8.9, j=0.01)
            B.fb(p, "mu_bone", "+x", fp, yc - 1.2, yc + 1.2, 0.3, 0.6, 6.9, 7.3, j=0.01)
    # painel leste (face para o T-Rex): escada de raridade
    fp = 26.5
    tiers = ("mu_r_common", "mu_r_uncommon", "mu_r_rare", "mu_r_epic", "mu_r_legend", "mu_r_mythic", "mu_r_godly",
             "mu_r_imposs")
    B.fb(p, "mu_gold", "-x", fp, 18.6, 31.4, -0.06, 0.2, 4.6, 11.4, j=0.01)
    B.fb(p, "mu_navy_d", "-x", fp, 18.85, 31.15, 0.1, 0.3, 4.85, 11.15, j=0.01)
    for i, key in enumerate(tiers):
        u = 30.5 - i * 1.45
        B.fb(p, key, "-x", fp, u - 1.15, u, 0.2, 0.5, 5.2, 5.9 + i * 0.6, j=0.01)
    va.text(B, p, "mu_gold", "-x", fp, 25.0, 11.75, "RARIDADE", 0.13, -0.05, 0.06)


def frame(c, slot, face, fp, cx, z0, cw, ch):
    """Moldura dourada escalonada (3 planos), fundo de madeira, plaquinha e luminaria de quadro."""
    B, p, pl = c.B, c.part("Interior"), c.part("Iluminacao")
    u0, u1, z1, bw = cx - cw / 2, cx + cw / 2, z0 + ch, 0.6
    B.fb(p, "mu_wood", face, fp, u0 - 0.3, u1 + 0.3, -0.06, 0.45, z0 - 0.3, z1 + 0.3, j=0.02)
    for q in ((u0 - bw, u1 + bw, z1, z1 + bw), (u0 - bw, u1 + bw, z0 - bw, z0), (u0 - bw, u0, z0, z1), (u1, u1 + bw, z0, z1)):
        B.fb(p, "mu_gold", face, fp, q[0], q[1], -0.05, 0.8, q[2], q[3], j=0.01)
    o = bw + 0.3
    for q in ((u0 - o, u1 + o, z1 + bw - 0.05, z1 + o), (u0 - o, u1 + o, z0 - o, z0 - bw + 0.05),
              (u0 - o, u0 - bw + 0.05, z0 - bw, z1 + bw), (u1 + bw - 0.05, u1 + o, z0 - bw, z1 + bw)):
        B.fb(p, "mu_gold_d", face, fp, q[0], q[1], -0.05, 0.55, q[2], q[3], j=0.01)
    for q in ((u0 - 0.15, u1 + 0.15, z1, z1 + 0.15), (u0 - 0.15, u1 + 0.15, z0 - 0.15, z0)):  # filete interno
        B.fb(p, "mu_gold_d", face, fp, q[0], q[1], 0.75, 0.92, q[2], q[3], j=0.005)
    zp = z0 - o - 1.1
    B.fb(p, "mu_gold", face, fp, cx - 1.3, cx + 1.3, -0.05, 0.3, zp, zp + 0.85, j=0.01)
    B.fb(p, "mu_navy", face, fp, cx - 1.1, cx + 1.1, 0.2, 0.36, zp + 0.12, zp + 0.73, j=0.005)
    for k, w in enumerate((1.6, 1.1)):
        B.fb(p, "mu_white", face, fp, cx - w / 2, cx + w / 2, 0.3, 0.4, zp + 0.48 - k * 0.24, zp + 0.58 - k * 0.24, j=0.005)
    zt = z1 + o
    B.fb(pl, "mu_gold_d", face, fp, cx - 0.4, cx + 0.4, -0.05, 0.25, zt - 0.1, zt + 0.5, j=0.01)
    B.fb(pl, "mu_gold_d", face, fp, cx - 0.1, cx + 0.1, 0.2, 1.9, zt + 0.25, zt + 0.45, j=0.01)
    hw = min(2.2, cw / 2 - 0.3)
    B.fb(pl, "mu_gold_d", face, fp, cx - hw, cx + hw, 1.6, 2.4, zt + 0.05, zt + 0.5, j=0.01)
    B.fb(pl, "mu_lamp", face, fp, cx - hw + 0.15, cx + hw - 0.15, 1.75, 2.25, zt - 0.08, zt + 0.1, j=0.01)
    c.light(f"Spot_Canvas_{slot:02d}", "SpotLight", _pt(face, fp, cx, 2.0, zt), "spot", brightness=1.4, rng=10,
            angle=60, target=list(_pt(face, fp, cx, 0.6, z0 + ch / 2)))


def frames(c):
    for slot, (face, fp, cx, z0, cw, ch) in enumerate(SLOTS, start=1):
        frame(c, slot, face, fp, cx, z0, cw, ch)


def room_portal(c, x0, x1, title):
    """Portal com guarnicao na entrada de cada ala (y 15.3..16.7, alinhado ao pilar entre vaos)."""
    B, p = c.B, c.part("Interior")
    y0, y1 = 15.3, 16.7
    for a, b in ((x0, x0 + 1.1), (x1 - 1.1, x1)):
        B.bx(p, "mu_navy2", a, b, y0, y1, FZ - 0.05, 14.5, j=0.02)
        B.bx(p, "mu_white", a - 0.2, b + 0.2, y0 - 0.2, y1 + 0.2, FZ - 0.05, 1.9, j=0.02)
        B.bx(p, "mu_white", a - 0.12, b + 0.12, y0 - 0.12, y1 + 0.12, 13.8, 14.55, j=0.02)
    B.bx(p, "mu_navy2", x0, x1, y0, y1, 14.5, 16.6, j=0.02)
    B.bx(p, "mu_white", x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 16.5, 16.95, j=0.02)
    B.bx(p, "mu_white2", x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, 14.4, 14.65, j=0.02)
    xc = (x0 + x1) / 2
    for face, fp in (("-y", y0), ("+y", y1)):
        B.fb(p, "mu_gold", face, fp, xc - 3.4, xc + 3.4, -0.06, 0.2, 14.75, 16.35, j=0.01)
        va.text(B, p, "mu_navy_d", face, fp - 0.2 if face == "-y" else fp + 0.2, xc, 15.15, title, 0.15, -0.05, 0.06)


def back_sign(c):
    B, p = c.B, c.part("Interior")
    fp = YI1
    B.fb(p, "mu_gold", "-y", fp, -4.4, 4.4, -0.06, 0.22, 17.9, 20.4, j=0.01)
    B.fb(p, "mu_navy", "-y", fp, -4.1, 4.1, 0.1, 0.35, 18.15, 20.15, j=0.01)
    va.text(B, p, "mu_gold", "-y", fp - 0.35, 0.0, 18.65, "GALERIA", 0.2, -0.06, 0.07)


# ============================================================================= exposicoes das alas
def vitrine(c, x, y, face, key, label):
    """Vitrine de cristal: armario marinho, tampo de marmore, caixa de vidro oca, cristal da raridade."""
    B, p = c.B, c.part("Exposicao")
    B.bx(p, "mu_navy_d", x - 1.6, x + 1.6, y - 1.6, y + 1.6, 0.95, 1.4, j=0.01)
    B.bx(p, "mu_navy2", x - 1.45, x + 1.45, y - 1.45, y + 1.45, 1.35, 3.65, j=0.01)
    B.bx(p, "mu_gold", x - 1.52, x + 1.52, y - 1.52, y + 1.52, 3.55, 3.75, j=0.01)
    B.bx(p, "mu_marble1", x - 1.65, x + 1.65, y - 1.65, y + 1.65, 3.7, 4.0, j=0.01)
    fp = x + 1.45 if face == "+x" else x - 1.45
    B.fb(p, "mu_gold_d", face, fp, y - 1.2, y + 1.2, -0.06, 0.12, 2.0, 3.1, j=0.01)
    va.text(B, p, "mu_navy_d", face, fp + (0.12 if face == "+x" else -0.12), y, 2.35, label, 0.065, -0.04, 0.04)
    g = 1.45
    for q in ((x - g, x + g, y - g, y - g + 0.1), (x - g, x + g, y + g - 0.1, y + g), (x - g, x - g + 0.1, y - g + 0.1, y + g - 0.1),
              (x + g - 0.1, x + g, y - g + 0.1, y + g - 0.1)):
        B.bx(p, "mu_glass", *q, 3.98, 7.55, j=0.005)
    B.bx(p, "mu_glass", x - g, x + g, y - g, y + g, 7.5, 7.6, j=0.005)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.bx(p, "mu_gold", x + sx * g - 0.12, x + sx * g + 0.12, y + sy * g - 0.12, y + sy * g + 0.12, 3.95, 7.7, j=0.005)
    B.bx(p, "mu_gold", x - g - 0.1, x + g + 0.1, y - g - 0.1, y + g + 0.1, 7.6, 7.75, j=0.005)
    B.bx(p, "mu_marble2", x - 0.7, x + 0.7, y - 0.7, y + 0.7, 3.95, 4.45, j=0.01)
    B.bx(p, "mu_velvet", x - 0.5, x + 0.5, y - 0.5, y + 0.5, 4.4, 4.7, j=0.01)
    for k, (w, h) in enumerate(((0.35, 0.3), (0.6, 0.35), (0.75, 0.5), (0.6, 0.35), (0.38, 0.3), (0.18, 0.25))):
        z = 4.65 + sum(hh for _, hh in ((0.35, 0.3), (0.6, 0.35), (0.75, 0.5), (0.6, 0.35), (0.38, 0.3))[:k])
        B.bx(p, key, x - w, x + w, y - w * 0.7, y + w * 0.7, z - 0.03, z + h, j=0.005)
    B.bx(p, "mu_white2", x - 0.12, x + 0.12, y - 0.55, y - 0.4, 5.2, 5.9, j=0.005)  # brilho
    c.light(f"Spot_Vitrine_{label}", "SpotLight", (x, y, CEIL - 0.7), "spot", brightness=1.6, rng=26, angle=25,
            target=[x, y, 5.5])
    spot_can(c, x, y)


def pedestal(c, x, y, face, label, item):
    """Pedestal escalonado de marmore com almofada de veludo, peca classica e plaquinha."""
    B, p = c.B, c.part("Exposicao")
    B.bx(p, "mu_stone2", x - 1.7, x + 1.7, y - 1.7, y + 1.7, 0.95, 1.5, j=0.01)
    B.bx(p, "mu_marble2", x - 1.5, x + 1.5, y - 1.5, y + 1.5, 1.45, 1.8, j=0.01)
    B.bx(p, "mu_marble1", x - 1.25, x + 1.25, y - 1.25, y + 1.25, 1.75, 4.2, j=0.01)
    B.bx(p, "mu_gold", x - 1.3, x + 1.3, y - 1.3, y + 1.3, 3.75, 3.9, j=0.01)
    B.bx(p, "mu_marble2", x - 1.5, x + 1.5, y - 1.5, y + 1.5, 4.15, 4.55, j=0.01)
    B.bx(p, "mu_velvet", x - 1.0, x + 1.0, y - 1.0, y + 1.0, 4.5, 4.8, j=0.01)
    fp = x - 1.25 if face == "-x" else x + 1.25
    B.fb(p, "mu_gold_d", face, fp, y - 1.0, y + 1.0, -0.06, 0.12, 2.3, 3.3, j=0.01)
    va.text(B, p, "mu_navy_d", face, fp - 0.12 if face == "-x" else fp + 0.12, y, 2.6, label, 0.07, -0.04, 0.04)
    z = 4.75
    if item == "hat":
        B.bx(p, "mu_iron", x - 0.9, x + 0.9, y - 0.9, y + 0.9, z, z + 0.2, j=0.01)
        B.bx(p, "mu_iron", x - 0.6, x + 0.6, y - 0.6, y + 0.6, z + 0.15, z + 1.9, j=0.01)
        B.bx(p, "mu_r_rare", x - 0.65, x + 0.65, y - 0.65, y + 0.65, z + 0.25, z + 0.6, j=0.01)
        B.bx(p, "mu_iron", x - 0.66, x + 0.66, y - 0.66, y + 0.66, z + 1.75, z + 1.95, j=0.01)
    elif item == "crown":
        for q in ((-0.8, 0.8, -0.8, -0.55), (-0.8, 0.8, 0.55, 0.8), (-0.8, -0.55, -0.55, 0.55), (0.55, 0.8, -0.55, 0.55)):
            B.bx(p, "mu_gold", x + q[0], x + q[1], y + q[2], y + q[3], z, z + 0.8, j=0.01)
        for dx, dy in ((-0.67, -0.67), (0.67, -0.67), (-0.67, 0.67), (0.67, 0.67), (0, -0.67), (0, 0.67), (-0.67, 0), (0.67, 0)):
            B.bx(p, "mu_gold", x + dx - 0.15, x + dx + 0.15, y + dy - 0.15, y + dy + 0.15, z + 0.75, z + 1.35, j=0.01)
        B.bx(p, "mu_red", x - 0.95, x - 0.75, y - 0.2, y + 0.2, z + 0.25, z + 0.6, j=0.005)
        B.bx(p, "mu_r_rare", x + 0.75, x + 0.95, y - 0.2, y + 0.2, z + 0.25, z + 0.6, j=0.005)
    elif item == "cone":
        for k, (w, h, key) in enumerate(((0.9, 0.2, "mu_orange"), (0.65, 0.6, "mu_orange"), (0.52, 0.4, "mu_white2"),
                                          (0.4, 0.55, "mu_orange"), (0.28, 0.35, "mu_white2"), (0.16, 0.35, "mu_orange"))):
            zz = z + sum(hh for _, hh, _k in ((0.9, 0.2, ""), (0.65, 0.6, ""), (0.52, 0.4, ""), (0.4, 0.55, ""),
                                               (0.28, 0.35, ""))[:k])
            B.bx(p, key, x - w, x + w, y - w, y + w, zz - 0.03, zz + h, j=0.005)
    else:  # espada em pe no suporte
        B.bx(p, "mu_gold_d", x - 0.55, x + 0.55, y - 0.35, y + 0.35, z, z + 0.4, j=0.01)
        B.bx(p, "mu_wood_m", x - 0.15, x + 0.15, y - 0.15, y + 0.15, z + 0.35, z + 1.3, j=0.005)
        B.bx(p, "mu_gold", x - 0.2, x + 0.2, y - 0.2, y + 0.2, z + 0.3, z + 0.5, j=0.005)
        B.bx(p, "mu_gold", x - 0.15, x + 0.15, y - 0.75, y + 0.75, z + 1.25, z + 1.5, j=0.005)
        B.bx(p, "mu_silver", x - 0.08, x + 0.08, y - 0.25, y + 0.25, z + 1.45, z + 4.0, j=0.005)
        B.bx(p, "mu_silver", x - 0.07, x + 0.07, y - 0.15, y + 0.15, z + 3.95, z + 4.35, j=0.005)
        B.bx(p, "mu_white2", x - 0.1, x + 0.1, y - 0.04, y + 0.04, z + 1.6, z + 3.8, j=0.005)
    c.light(f"Spot_Pedestal_{label}", "SpotLight", (x, y, CEIL - 0.7), "spot", brightness=1.6, rng=26, angle=25,
            target=[x, y, 5.6])
    spot_can(c, x, y)


def spot_can(c, x, y):
    pl = c.part("Iluminacao")
    c.B.bx(pl, "mu_iron", x - 0.5, x + 0.5, y - 0.5, y + 0.5, CEIL - 0.85, CEIL - 0.1, j=0.01)
    c.B.bx(pl, "mu_lamp", x - 0.32, x + 0.32, y - 0.32, y + 0.32, CEIL - 0.95, CEIL - 0.8, j=0.005)


def exhibits(c):
    west = (("mu_r_rare", "RARO"), ("mu_r_epic", "EPICO"), ("mu_r_legend", "LENDARIO"), ("mu_r_mythic", "MITICO"))
    east = (("CARTOLA", "hat"), ("COROA", "crown"), ("CONE", "cone"), ("ESPADA", "sword"))
    for y, (key, label) in zip((19.0, 31.5, 36.5, 41.0), west):
        vitrine(c, -33.0, y, "+x", key, label)
    for y, (label, item) in zip((19.0, 31.5, 36.5, 41.0), east):
        pedestal(c, 33.0, y, "-x", label, item)


# ============================================================================= mobiliario e servico
def bench(c, p, x, y, along, back):
    """Banco de museu: estrutura de madeira, assento de veludo capitone, pes dourados. along = 'x'|'y'."""
    B = c.B
    L, D = 4.0, 1.0
    if along == "x":
        a0, a1, b0, b1 = x - L, x + L, y - D, y + D
    else:
        a0, a1, b0, b1 = x - D, x + D, y - L, y + L
    for fx in (a0 + 0.3, a1 - 0.6):
        for fy in (b0 + 0.3, b1 - 0.6):
            B.bx(p, "mu_gold_d", fx, fx + 0.3, fy, fy + 0.3, 0.95, 1.6, j=0.01)
    B.bx(p, "mu_wood", a0, a1, b0, b1, 1.55, 2.1, j=0.01)
    B.bx(p, "mu_velvet", a0 + 0.12, a1 - 0.12, b0 + 0.12, b1 - 0.12, 2.05, 2.55, j=0.01)
    n = 6
    for k in range(n):  # botoes do capitone
        t = (k + 0.5) / n
        bxx = a0 + (a1 - a0) * t if along == "x" else (a0 + a1) / 2
        byy = b0 + (b1 - b0) * t if along == "y" else (b0 + b1) / 2
        B.bx(p, "mu_velvet_d", bxx - 0.12, bxx + 0.12, byy - 0.12, byy + 0.12, 2.5, 2.6, j=0.005)
    _ = back


def museum_plant(c, x, y, tall):
    B, p = c.B, c.part("Mobiliario")
    rng = c.rng
    B.bx(p, "mu_terra", x - 1.2, x + 1.2, y - 1.2, y + 1.2, 0.95, 2.9, j=0.01)
    B.bx(p, "mu_cream_d", x - 1.45, x + 1.45, y - 1.45, y + 1.45, 2.75, 3.25, j=0.01)
    B.bx(p, "mu_terra", x - 1.35, x + 1.35, y - 1.35, y + 1.35, 1.0, 1.35, j=0.01)
    B.bx(p, "mu_soil", x - 1.15, x + 1.15, y - 1.15, y + 1.15, 3.0, 3.4, j=0.01)
    if tall:
        B.bx(p, "mu_wood", x - 0.25, x + 0.25, y - 0.25, y + 0.25, 3.3, 8.6, j=0.01)
        for (dx, dy, z, r) in ((0.5, -0.3, 5.0, 1.3), (0.0, 0.0, 7.2, 2.2), (-0.4, 0.3, 9.0, 1.5)):
            B.bx(p, "mu_leaf2", x + dx - r, x + dx + r, y + dy - r * 0.8, y + dy + r * 0.8, z, z + r * 1.0, j=0.02)
            B.bx(p, "mu_leaf1", x + dx - r * 0.7, x + dx + r * 0.6, y + dy - r * 0.6, y + dy + r * 0.7, z + r * 0.8,
                 z + r * 1.5, j=0.02)
    else:
        B.bx(p, "mu_leaf2", x - 1.6, x + 1.6, y - 1.3, y + 1.3, 3.2, 4.9, j=0.02)
        B.bx(p, "mu_leaf1", x - 1.2, x + 1.0, y - 1.0, y + 1.1, 4.7, 5.9, j=0.02)
        for _ in range(4):
            dx, dy = rng.uniform(-0.9, 0.7), rng.uniform(-0.8, 0.8)
            B.bx(p, "mu_leaf3", x + dx - 0.2, x + dx + 0.2, y + dy - 0.2, y + dy + 0.2, 5.5, rng.uniform(6.4, 7.0), j=0.01)


def reception(c):
    """Recepcao a leste da passadeira: balcao marinho com ripas, tampo de marmore, painel BEM-VINDO."""
    B, p = c.B, c.part("Mobiliario")
    x0, x1, y0, y1 = 12.5, 15.0, 4.0, 11.0
    B.bx(p, "mu_navy_d", x0, x1, y0, y1, 0.95, 1.4, j=0.01)
    B.bx(p, "mu_navy2", x0 + 0.1, x1, y0 + 0.1, y1 - 0.1, 1.35, 4.1, j=0.01)
    y = y0 + 0.35
    k = 0
    while y < y1 - 0.5:  # ripas verticais na frente
        B.bx(p, ("mu_wood_m", "mu_wood_l")[k % 2], x0 - 0.12, x0 + 0.15, y, y + 0.45, 1.5, 3.8, j=0.005)
        y += 0.6
        k += 1
    B.bx(p, "mu_gold", x0 - 0.2, x1 + 0.05, y0 - 0.05, y1 + 0.05, 3.95, 4.1, j=0.005)
    B.bx(p, "mu_marble1", x0 - 0.35, x1 + 0.1, y0 - 0.2, y1 + 0.2, 4.05, 4.35, j=0.01)
    B.bx(p, "mu_marble2", x0 - 0.5, x0 + 0.6, y0 + 0.5, y1 - 0.5, 4.3, 4.6, j=0.01)  # ressalto
    B.bx(p, "mu_screen", x0 + 1.0, x0 + 1.2, 6.2, 8.0, 4.6, 5.8, j=0.005)  # monitor
    B.bx(p, "mu_r_godly", x0 + 0.95, x0 + 1.02, 6.4, 7.8, 4.8, 5.6, j=0.005)
    B.bx(p, "mu_iron", x0 + 1.1, x0 + 1.4, 6.9, 7.3, 4.3, 4.65, j=0.005)
    B.disc(p, "mu_gold", x0 - 0.05, 9.6, 0.3, 4.55, 4.85)  # campainha
    for k, z in enumerate((4.55, 4.65, 4.75)):  # folhetos
        B.bx(p, ("mu_paper", "mu_r_rare", "mu_paper")[k], x0 - 0.3, x0 + 0.5, 4.7, 5.6, z, z + 0.1, j=0.003)
    B.bx(p, "mu_wood", 16.4, 17.6, 7.0, 8.2, 0.95, 2.6, j=0.01)  # banqueta do atendente
    B.bx(p, "mu_velvet", 16.3, 17.7, 6.9, 8.3, 2.55, 2.9, j=0.01)
    # painel de fundo
    B.bx(p, "mu_navy", 19.0, 19.6, 3.5, 11.5, 0.95, 9.0, j=0.02)
    B.bx(p, "mu_gold", 18.85, 19.75, 3.35, 11.65, 8.9, 9.25, j=0.01)
    B.bx(p, "mu_wood", 18.85, 19.75, 3.35, 11.65, 0.95, 1.7, j=0.01)
    va.text(B, p, "mu_gold", "-x", 18.95, 7.5, 6.6, "BEM-VINDO", 0.17, -0.05, 0.08)
    for k, (w, h) in enumerate(((0.3, 0.9), (0.9, 0.3), (0.6, 0.6))):  # estrela de raridade
        B.fb(p, "mu_r_legend", "-x", 19.0, 7.5 - w, 7.5 + w, -0.06, 0.15 + 0.04 * k, 3.6 + 1.0 - h, 3.6 + 1.0 + h, j=0.005)
    c.light("Spot_Recepcao", "SpotLight", (15.0, 7.5, CEIL - 0.7), "spot", brightness=1.2, rng=26, angle=50,
            target=[17.5, 7.5, 5.0])
    spot_can(c, 15.0, 7.5)


def map_board(c):
    """Totem MAPA no saguao oeste: planta do salao em cores por ala e 'voce esta aqui'."""
    B, p = c.B, c.part("Mobiliario")
    x, y = -13.5, 8.2
    for lx in (x - 2.4, x + 2.1):
        B.bx(p, "mu_navy_d", lx, lx + 0.3, y - 0.6, y + 0.6, 0.95, 1.3, j=0.01)
        B.bx(p, "mu_gold_d", lx, lx + 0.3, y - 0.15, y + 0.15, 1.25, 3.0, j=0.01)
    B.bx(p, "mu_gold", x - 2.6, x + 2.6, y - 0.25, y + 0.25, 2.9, 8.4, j=0.01)
    B.bx(p, "mu_navy", x - 2.35, x + 2.35, y - 0.4, y + 0.2, 3.15, 8.15, j=0.01)
    fp = y - 0.4
    va.text(B, p, "mu_gold", "-y", fp, x, 7.25, "MAPA", 0.15, -0.05, 0.06)
    mx, mz, s = x, 3.55, 0.05  # planta: 80x50 -> 4.0 x 2.5
    B.fb(p, "mu_cream3", "-y", fp, mx - 2.0, mx + 2.0, -0.05, 0.05, mz, mz + 2.5 + 0.6, j=0.005)  # contorno + torre
    B.fb(p, "mu_navy_d", "-y", fp, mx - 1.9, mx + 1.9, -0.05, 0.08, mz + 0.1, mz + 2.4, j=0.005)
    for (a, b, za, zb, key) in ((-0.95, 0.95, 0.85, 1.65, "mu_sand"), (-1.9, -1.35, 0.6, 2.4, "mu_r_epic"),
                                (1.35, 1.9, 0.6, 2.4, "mu_r_rare"), (-1.9, 1.9, 1.9, 2.4, "mu_r_uncommon"),
                                (-1.9, 1.9, 0.1, 0.6, "mu_marble1")):
        B.fb(p, key, "-y", fp, mx + a, mx + b, -0.05, 0.11, mz + za, mz + zb, j=0.005)
    B.fb(p, "mu_red", "-y", fp, mx - 0.12, mx + 0.12, -0.05, 0.15, mz + 0.2, mz + 0.45, j=0.003)
    va.text(B, p, "mu_white", "-y", fp, x, 6.6, "VOCE ESTA AQUI", 0.05, -0.05, 0.05)
    B.fb(p, "mu_red", "-y", fp, x - 1.9, x - 1.7, -0.05, 0.08, 6.6, 6.85, j=0.003)


def extinguisher(c, face, fp, u):
    B, p = c.B, c.part("Mobiliario")
    B.fb(p, "mu_iron", face, fp, u - 0.35, u + 0.35, -0.06, 0.2, 2.8, 4.0, j=0.005)
    cx, cy, _ = _pt(face, fp, u, 0.6, 0)
    B.disc(p, "mu_red", cx, cy, 0.38, 2.3, 4.4)
    B.bx(p, "mu_black", cx - 0.15, cx + 0.15, cy - 0.15, cy + 0.15, 4.35, 4.8, j=0.005)
    B.fb(p, "mu_black", face, fp, u + 0.15, u + 0.3, 0.75, 1.1, 3.0, 4.6, j=0.005)
    B.fb(p, "mu_red", face, fp, u - 0.55, u + 0.55, -0.06, 0.12, 5.2, 6.1, j=0.005)
    va.text(B, p, "mu_white", face, _pt(face, fp, u, 0.12, 0)[1] if face in ("-y", "+y") else _pt(face, fp, u, 0.12, 0)[0],
            u, 5.45, "FOGO", 0.08, -0.04, 0.04)


def exit_sign(c):
    """Placa SAIDA em bandeira (dupla face) ao lado da porta, iluminada."""
    B, p = c.B, c.part("Mobiliario")
    x = 7.2
    B.bx(p, "mu_iron", x - 0.1, x + 0.1, 1.45, 2.0, 13.3, 13.5, j=0.005)
    B.bx(p, "mu_green", x - 0.15, x + 0.15, 1.9, 4.6, 12.4, 13.45, j=0.005)
    for face, fp in (("-x", x - 0.15), ("+x", x + 0.15)):
        va.text(B, p, "mu_white2", face, fp, 3.25, 12.6, "SAIDA", 0.13, -0.04, 0.04)
    c.light("Exit_Sign", "PointLight", (x, 3.2, 12.9), "arandela", color="#7CFFA0", brightness=0.3, rng=6)


def furniture(c):
    p = c.part("Mobiliario")
    for bx0 in (-12.0, 12.0):  # bancos da galeria (mesmas posicoes do original)
        bench(c, p, bx0, 40.4, "x", "+y")
    bench(c, p, -33.0, 25.0, "y", "-x")
    bench(c, p, 33.0, 25.0, "y", "+x")
    for px, py in ((-35, 4), (35, 4), (-35, 46), (35, 46)):
        museum_plant(c, px, py, True)
    for px, py in ((-36, 25), (36, 25), (-8, 3.5), (8, 3.5)):
        museum_plant(c, px, py, False)
    reception(c)
    map_board(c)
    extinguisher(c, "+x", XI0, 9.0)
    extinguisher(c, "-x", XI1, 9.0)
    extinguisher(c, "-y", YI1, 3.5)
    exit_sign(c)


# ============================================================================= iluminacao
def pendant(c, x, y, zc=CEIL, length=5.0):
    B, p = c.B, c.part("Iluminacao")
    B.bx(p, "mu_gold_d", x - 0.5, x + 0.5, y - 0.5, y + 0.5, zc - 0.3, zc + 0.05, j=0.01)
    z = zc - 0.25
    k = 0
    while z > zc - length + 0.1:  # corrente de elos alternados
        w = (0.12, 0.25) if k % 2 == 0 else (0.25, 0.12)
        B.bx(p, "mu_iron", x - w[0], x + w[0], y - w[1], y + w[1], z - 0.42, z + 0.02, j=0.005)
        z -= 0.38
        k += 1
    zb = z
    B.bx(p, "mu_gold", x - 0.5, x + 0.5, y - 0.5, y + 0.5, zb - 0.35, zb + 0.06, j=0.01)
    B.bx(p, "mu_gold", x - 0.95, x + 0.95, y - 0.95, y + 0.95, zb - 0.9, zb - 0.3, j=0.01)
    B.bx(p, "mu_gold_d", x - 1.15, x + 1.15, y - 1.15, y + 1.15, zb - 1.15, zb - 0.85, j=0.01)
    B.bx(p, "mu_lamp", x - 0.75, x + 0.75, y - 0.75, y + 0.75, zb - 1.45, zb - 1.1, j=0.01)
    return zb - 1.4


def chandelier(c, x, y, ztop):
    """Lustre do lanternim (sobre o T-Rex): corrente, haste, 2 aneis de bracos com lampadas."""
    B, p = c.B, c.part("Iluminacao")
    B.disc(p, "mu_gold_d", x, y, 0.8, ztop - 1.45, ztop - 1.0)
    z = ztop - 1.4
    k = 0
    while z > 34.0:
        w = (0.15, 0.3) if k % 2 == 0 else (0.3, 0.15)
        B.bx(p, "mu_iron", x - w[0], x + w[0], y - w[1], y + w[1], z - 0.5, z + 0.03, j=0.005)
        z -= 0.45
        k += 1
    B.bx(p, "mu_gold", x - 0.3, x + 0.3, y - 0.3, y + 0.3, 30.2, z + 0.05, j=0.01)
    B.disc(p, "mu_gold_d", x, y, 0.7, 29.6, 30.3)
    for zr, r, n_arm in ((31.0, 3.2, 8), (33.0, 1.9, 4)):
        for q in ((x - r, x + r, y - r, y - r + 0.3), (x - r, x + r, y + r - 0.3, y + r), (x - r, x - r + 0.3, y - r + 0.3, y + r - 0.3),
                  (x + r - 0.3, x + r, y - r + 0.3, y + r - 0.3)):
            B.bx(p, "mu_gold", *q, zr, zr + 0.3, j=0.01)
        B.bx(p, "mu_gold_d", x - r + 0.15, x + r - 0.15, y - 0.12, y + 0.12, zr + 0.05, zr + 0.25, j=0.005)
        B.bx(p, "mu_gold_d", x - 0.12, x + 0.12, y - r + 0.15, y + r - 0.15, zr + 0.05, zr + 0.25, j=0.005)
        pts = [(x - r, y - r), (x + r, y - r), (x - r, y + r), (x + r, y + r), (x, y - r), (x, y + r), (x - r, y), (x + r, y)]
        for (lx, ly) in pts[:n_arm]:
            B.bx(p, "mu_gold_d", lx - 0.25, lx + 0.25, ly - 0.25, ly + 0.25, zr + 0.25, zr + 0.55, j=0.005)
            B.bx(p, "mu_lamp", lx - 0.18, lx + 0.18, ly - 0.18, ly + 0.18, zr + 0.5, zr + 1.05, j=0.005)
    c.light("Chandelier", "PointLight", (x, y, 31.8), "teto", brightness=2.5, rng=42, shadows=True)


def sconce_in(c, face, fp, u, z=11.5):
    B, p = c.B, c.part("Iluminacao")
    B.fb(p, "mu_gold_d", face, fp, u - 0.4, u + 0.4, -0.06, 0.2, z - 0.7, z + 0.5, j=0.01)
    B.fb(p, "mu_gold_d", face, fp, u - 0.1, u + 0.1, 0.15, 0.8, z - 0.25, z - 0.05, j=0.005)
    B.fb(p, "mu_gold", face, fp, u - 0.45, u + 0.45, 0.55, 1.25, z - 0.3, z + 0.1, j=0.005)
    B.fb(p, "mu_lamp", face, fp, u - 0.35, u + 0.35, 0.62, 1.18, z + 0.05, z + 0.7, j=0.005)
    c.light(f"Sconce_{face[1]}{face[0]}_{int(u)}", "PointLight", _pt(face, fp, u, 0.9, z + 0.4), "arandela",
            brightness=0.6, rng=12)


def lighting(c):
    for i, (x, y) in enumerate(((-28, 4), (28, 4), (-30, 42), (30, 42), (-30, 25), (30, 25)), start=1):
        zl = pendant(c, x, y)
        c.light(f"Pendant_{i:02d}", "PointLight", (x, y, zl), "teto", brightness=1.2, rng=22)
    chandelier(c, 0.0, 25.0, 41.0 - 0.7)
    for face, fp in (("+x", XI0), ("-x", XI1)):
        for u in (23.0, 37.0):
            sconce_in(c, face, fp, u)
    for u in (-18.0, 18.0):
        sconce_in(c, "-y", YI1, u, z=14.2)
    # T-Rex: 4 spots no anel do vao do lanternim
    for i, (x, y) in enumerate(((-16.0, 9.0), (16.0, 9.0), (-16.0, 41.0), (16.0, 41.0)), start=1):
        pl = c.part("Iluminacao")
        c.B.bx(pl, "mu_iron", x - 0.5, x + 0.5, y - 0.5, y + 0.5, CEIL - 2.4, CEIL - 1.6, j=0.01)
        c.B.bx(pl, "mu_lamp", x - 0.32, x + 0.32, y - 0.32, y + 0.32, CEIL - 2.5, CEIL - 2.35, j=0.005)
        c.light(f"Spot_TRex_{i}", "SpotLight", (x, y, CEIL - 2.5), "spot", brightness=2.2, rng=40, angle=40, shadows=True,
                target=[0.0, 25.0, 12.0])
    # luz de janela (dia): SurfaceLights nos grupos de vitrines e nas janelas do lanternim
    for name, pos, face, size in (("Window_Front_W", (-25.75, 0.9, 8.5), "-y", (27.0, 12.0)),
                                  ("Window_Front_E", (25.75, 0.9, 8.5), "-y", (27.0, 12.0)),
                                  ("Window_West", (-39.1, 23.0, 8.5), "-x", (41.0, 12.0)),
                                  ("Window_East", (39.1, 23.0, 8.5), "+x", (41.0, 12.0)),
                                  ("Window_Drum", (0.0, 25.0, 37.0), "up", (31.0, 31.0))):
        c.light(name, "SurfaceLight", pos, "janela", color="#DDEBFF", brightness=0.8, rng=18, face_out=face,
                size=list(size), day_only=True)


# ============================================================================= montagem
def build(c):
    import sys
    c.mp = sys.modules[c.__class__.__module__]
    floors(c)
    walls(c)
    ceiling(c)
    platform(c)
    expo_panels(c)
    frames(c)
    room_portal(c, XI0, -27.5, "RARIDADES")
    room_portal(c, 27.5, XI1, "CLASSICOS")
    back_sign(c)
    exhibits(c)
    furniture(c)
    lighting(c)
    _ = bmesh
