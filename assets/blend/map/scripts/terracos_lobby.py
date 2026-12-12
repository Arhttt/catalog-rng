"""Terreno do lobby em TERRACOS de voxel (referencia docs/referencias/lobby_terreno_ref.webp).

Tudo e calculado em coordenadas do Studio (X, Z, Y em studs) e convertido para o Blender com
b = 1.1 * (X, -Z, Y)  (mesma convencao do export_mapv2_delta: Studio = (x, z, -y) / 1.1).

Uso (MCP ao vivo):
    import sys, importlib; sys.path.insert(0, r"...\\assets\\blend\\map\\scripts")
    import terracos_lobby as T; importlib.reload(T)
    T.build()            # gera COL_Map_V3_Terracos (substitui a versao anterior desta colecao)
    T.collision_json()   # grava assets/fbx/map/v3_terracos_collision.json (caixas para colisao no Studio)

Niveis (Y do chao, studs): praia 1.6-4.6 | L1 8.6 (praca, vale, frente) | L2 20.6 (cafe, biblioteca, loja)
| L3 32.6 | L4 44.6 | L5 56.6 | L6 68.6 | bloco da cachoeira 66.6 / 76.6 / 86.6.
"""

import json
import math
import os

import bmesh
import bpy
import numpy as np

OUT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\fbx\map"
COL = "COL_Map_V3_Terracos"
CELL = 2.0
X0, X1 = -1570.0, -770.0
Z0, Z1 = -160.0, 640.0
NX = int((X1 - X0) / CELL)
NZ = int((Z1 - Z0) / CELL)
BOTTOM = -20.0
CHUNK = 80  # celulas por chunk (160 studs)
B = 1.1

L1, L2, L3, L4, L5, L6 = 8.6, 20.6, 32.6, 44.6, 56.6, 68.6
PLAZA = (-1184.0, 196.0)

# ---------------------------------------------------------------- materiais (sRGB, 3 tons por material)
PAL = {
    1: ("M_TR_grass_a", (112, 182, 70)), 2: ("M_TR_grass_b", (92, 160, 58)), 3: ("M_TR_grass_c", (74, 138, 48)),
    4: ("M_TR_stone_a", (176, 172, 162)), 5: ("M_TR_stone_b", (146, 142, 134)), 6: ("M_TR_stone_c", (116, 113, 108)),
    7: ("M_TR_sand_a", (238, 218, 166)), 8: ("M_TR_sand_b", (224, 200, 146)), 9: ("M_TR_sand_wet", (198, 172, 122)),
    10: ("M_TR_poolbed", (58, 92, 112)),
    11: ("M_TR_dirt_a", (146, 100, 62)), 12: ("M_TR_dirt_b", (122, 82, 50)), 13: ("M_TR_dirt_c", (98, 64, 40)),
    14: ("M_TR_rock", (104, 104, 110)), 15: ("M_TR_grass_lip", (80, 150, 52)),
    16: ("M_TR_water", (70, 160, 235)),
}
GRASS = (1, 2, 3)
STONE = (4, 5, 6)


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(code):
    name, rgb = PAL[code]
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = [_lin(v) for v in rgb] + [1.0]
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = 0.85
    m.diffuse_color = col
    if code == 16:
        bsdf.inputs["Alpha"].default_value = 0.7
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m


# ---------------------------------------------------------------- ruido
def value_noise(shape, scale_cells, seed):
    rng = np.random.default_rng(seed)
    gx = int(math.ceil(shape[0] / scale_cells)) + 2
    gz = int(math.ceil(shape[1] / scale_cells)) + 2
    g = rng.random((gx, gz))
    xi = np.arange(shape[0]) / scale_cells
    zi = np.arange(shape[1]) / scale_cells
    x0 = np.floor(xi).astype(int)
    z0 = np.floor(zi).astype(int)
    fx = xi - x0
    fz = zi - z0
    fx = fx * fx * (3 - 2 * fx)
    fz = fz * fz * (3 - 2 * fz)
    a = g[x0][:, z0]
    b = g[x0 + 1][:, z0]
    c = g[x0][:, z0 + 1]
    d = g[x0 + 1][:, z0 + 1]
    top = a * (1 - fx)[:, None] + b * fx[:, None]
    bot = c * (1 - fx)[:, None] + d * fx[:, None]
    return top * (1 - fz)[None, :] + bot * fz[None, :]


def cell_rand(seed):
    return np.random.default_rng(seed).random((NX, NZ))


# ---------------------------------------------------------------- campo de alturas
def seg_dist(px, pz, ax, az, bx, bz):
    vx, vz = bx - ax, bz - az
    L2_ = vx * vx + vz * vz
    t = np.clip(((px - ax) * vx + (pz - az) * vz) / L2_, 0, 1)
    return np.hypot(px - (ax + t * vx), pz - (az + t * vz))


PATHS = {
    "spawn": [(-1182, 140), (-1182, 14)],
    "museu": [(-1140, 168), (-1065, 152), (-1003, 138)],
    "cafe": [(-1128, 212), (-1050, 216), (-1004, 216)],
    "biblioteca": [(-1148, 242), (-1154, 300), (-1154, 329)],
    "loja": [(-1220, 238), (-1266, 268), (-1290, 293)],
    "pvp": [(-1230, 176), (-1300, 140), (-1350, 105)],
}


def fields():
    ii, jj = np.meshgrid(np.arange(NX), np.arange(NZ), indexing="ij")
    X = X0 + CELL * ii + CELL / 2
    Z = Z0 + CELL * jj + CELL / 2
    u = X + 1182.0

    # deslocamento das bordas (penhascos irregulares, em degraus de celula)
    nx_ = (value_noise((NX, NZ), 7, 11) - 0.5) * 20 + (value_noise((NX, NZ), 2, 15) - 0.5) * 5
    nz_ = (value_noise((NX, NZ), 7, 12) - 0.5) * 20 + (value_noise((NX, NZ), 2, 16) - 0.5) * 5
    Xd = X + np.round(nx_ / CELL) * CELL
    Zd = Z + np.round(nz_ / CELL) * CELL
    ud = Xd + 1182.0

    # contorno da ilha: superelipse + frente em parabola (praia)
    rn = (value_noise((NX, NZ), 10, 13) - 0.5) * 0.06
    se = (np.abs((X + 1170) / 388.0) ** 3.2 + np.abs((Z - 248) / 388.0) ** 3.2) + rn
    z_shore = -55 + 0.0010 * u * u
    island = (se <= 1.0) & (Z >= z_shore)

    # tigela de terracos (sobe para os lados e para o fundo)
    dz = np.maximum(Zd - PLAZA[1], 0)
    d = np.hypot(ud / 1.25, dz)
    th = np.arctan2(dz, ud)
    H = np.full((NX, NZ), L1)
    rng = np.random.default_rng(7)
    lob = (value_noise((NX, NZ), 22, 14) - 0.5) * 36  # lobos grandes: terracos se juntam e se separam
    for k, (lim, lv) in enumerate(((230, L2), (272, L3), (306, L4), (342, L5), (378, L6))):
        p1, p2 = rng.random(2) * 6.283
        off = 16 * np.sin(3 * th + p1) + 9 * np.sin(7 * th + p2) + lob
        H = np.where(d - off >= lim, lv, H)

    M = np.zeros((NX, NZ), np.uint8)  # 0 = grama (definida depois)
    lock = np.zeros((NX, NZ), bool)   # celulas que o talus/ruido nao podem mexer

    def setr(mask, h, mat=0, lk=True):
        nonlocal H, M, lock
        H = np.where(mask, h, H)
        if mat:
            M = np.where(mask, mat, M)
        if lk:
            lock |= mask

    # praia
    z_bt = 8 - 0.0004 * u * u
    beach = island & (Z < z_bt)
    t = np.clip((Z - z_shore) / np.maximum(z_bt - z_shore, 1e-3), 0, 0.999)
    hb = 1.6 + np.floor(t * 4)
    H = np.where(beach, hb, H)
    sn = value_noise((NX, NZ), 6, 21)
    sandm = np.where(t < 0.25, 9, np.where(sn > 0.5, 7, 8))
    M = np.where(beach, sandm, M)
    lock |= beach

    # zonas do patamar medio (L2) - max com a tigela
    cafe_z = (Xd >= -995) & (Zd >= 165) & (Zd <= 335)
    bib_z = (Xd >= -1150) & (Zd >= 330) & (Zd <= 480)
    loja_z = (Xd >= -1345) & (Xd <= -1225) & (Zd >= 316)
    H = np.where((cafe_z | bib_z | loja_z) & ~beach, np.maximum(H, L2), H)

    # vale da cachoeira (L1 ate o lago)
    setr((X >= -1225) & (X <= -1160) & (Z >= 250) & (Z <= 458), L1)

    # bloco da cachoeira com ombros em degraus
    a = np.abs(X + 1179)
    hwf = np.where(Z >= 543, 86.6, np.where(Z >= 503, 76.6, 66.6))
    back = Z >= 458
    for k, (lo, hi) in enumerate(((0, 40), (40, 58), (58, 76), (76, 94), (94, 112))):
        sh = back & (a >= lo) & (a < hi) & (hwf - 12 * k > H)
        H = np.where(sh, hwf - 12 * k, H)
    notch = back & (a < 21)
    setr(notch, hwf - 1.0, 10)
    lock |= back & (a < 40)

    # lago (bacia) + borda de pedra, canal ate a praca
    pool = (X >= -1208) & (X <= -1154) & (Z >= 404) & (Z <= 459)
    rim = (X >= -1212) & (X <= -1150) & (Z >= 400) & (Z <= 459) & ~pool
    setr(rim & (H <= L1 + 0.1), 10.6, 5)
    setr(pool, 6.6, 10)
    canal = (X >= -1187) & (X <= -1177) & (Z >= 248) & (Z < 404)
    bank = (X >= -1191) & (X <= -1173) & (Z >= 248) & (Z < 404) & ~canal
    setr(bank, L1, 6)
    setr(canal, 6.6, 10)

    # praca redonda
    r = np.hypot(X - PLAZA[0], Z - PLAZA[1])
    pn = cell_rand(31)
    plaza_m = np.where(r >= 54, 6, np.where(((np.floor(r / 6) % 2) == 0) & (pn > 0.25), 4, 5))
    setr(r <= 58, L1, 0)
    M = np.where(r <= 58, plaza_m, M)

    # pads das construcoes (alturas exatas do piso de cada uma)
    pads = [
        ((X >= -1147) & (X <= -1003) & (Z >= 331) & (Z <= 469), L2),   # biblioteca
        ((X >= -994) & (X <= -856) & (Z >= 181) & (Z <= 319), L2),     # cafe
        ((X >= -1326) & (X <= -1254) & (Z >= 316) & (Z <= 378), L2),   # loja
        ((X >= -1041) & (X <= -879) & (Z >= 3) & (Z <= 147), 8.0),     # museu (calcada 8.2-9.1 fica visivel)
        ((X >= -1420) & (X <= -1340) & (Z >= 190) & (Z <= 290), L1),   # frente da mina
    ]
    for m_, h_ in pads:
        setr(m_ & island, h_)

    # patio PvP + area do spawn (pedra)
    pvp = (X >= -1435) & (X <= -1345) & (Z >= 25) & (Z <= 115)
    setr(pvp, L1, 0)
    M = np.where(pvp, np.where((pn > 0.5) ^ (((ii + jj) // 3) % 2 == 0), 4, 5), M)
    M = np.where(pvp & ((X <= -1431) | (X >= -1349) | (Z <= 29) | (Z >= 111)), 6, M)
    spawn = (np.abs(X + 1182) <= 14) & (Z >= 32) & (Z <= 60)
    setr(spawn, L1, 0)
    M = np.where(spawn, np.where(pn > 0.5, 4, 5), M)

    # caminhos de pedra (largura 10-12, borda irregular)
    pathmask = np.zeros((NX, NZ), bool)
    wn = (value_noise((NX, NZ), 4, 41) - 0.5) * 4
    for pts in PATHS.values():
        dd = np.full((NX, NZ), 1e9)
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            dd = np.minimum(dd, seg_dist(X, Z, ax, az, bx, bz))
        pathmask |= dd <= 5.5 + wn
    pathmask &= island & ~beach & (r > 58) & ~canal & ~pool
    setr(pathmask, L1, 0)
    ptone = np.where(pn < 0.45, 4, np.where(pn < 0.8, 5, 6))
    M = np.where(pathmask, ptone, M)

    # escadas (degrau 1 stud, piso 2 studs)
    def stairs_z(xa, xb, za, zb, h_low):  # sobe no sentido +Z
        m_ = (X >= xa) & (X <= xb) & (Z >= za) & (Z < zb)
        h_ = h_low + 1 + np.floor((Z - za) / 2)
        setr(m_, h_, 0)
        M[...] = np.where(m_, np.where(pn > 0.5, 5, 6), M)

    def stairs_x_neg(xa, xb, za, zb, h_low):  # sobe no sentido +X (desce para -X)
        m_ = (X >= xa) & (X < xb) & (Z >= za) & (Z <= zb)
        h_ = h_low + 1 + np.floor((X - xa) / 2)
        setr(m_, h_, 0)
        M[...] = np.where(m_, np.where(pn > 0.5, 5, 6), M)

    # arco da entrada: praia (4.6) -> L1 (8.6)
    m_ = (np.abs(X + 1182) <= 8) & (Z >= 8) & (Z < 16)
    setr(m_, 4.6 + np.floor((Z - 8) / 2), 0)
    M = np.where(m_, np.where(pn > 0.5, 5, 6), M)
    # biblioteca: a escada propria comeca em 12.7 (X -1137) e sobe ate o piso 20.5 (X -1118).
    # Patamar 12.6 em frente + 4 degraus para o L1; sob a escada o terreno some (11.6).
    under_b = (X > -1156) & (X <= -1100) & (Z >= 358) & (Z <= 400)
    setr(under_b, 11.6, 5)
    land_b = (X >= -1163) & (X <= -1137) & (Z >= 340) & (Z <= 410) & ~under_b
    setr(land_b, 12.6, 5)
    stairs_z(-1163, -1145, 332, 340, L1)
    # cafe: bolso 14.6/13.6 sob a escadinha do cafe + patamar + 5 degraus
    pocket = seg_dist(X, Z, -982, 213, -953, 232) <= 6.5
    setr(pocket & (H > 13.6), 13.6, 5)
    land_c = (X >= -995) & (X <= -978) & (Z >= 205) & (Z <= 226)
    setr(land_c, 13.6, 5)
    stairs_x_neg(-1005, -995, 207, 224, L1)
    # loja: 12 degraus L1 -> L2
    stairs_z(-1297, -1283, 292, 316, L1)

    # fora da ilha
    H = np.where(island, H, np.nan)

    # grama em 3 tons (manchas) + talus irregular no pe dos penhascos
    gn = value_noise((NX, NZ), 5, 51) + (cell_rand(52) - 0.5) * 0.45
    gm = np.where(gn < 0.38, 3, np.where(gn < 0.66, 2, 1))
    grass = island & (M == 0)
    M = np.where(grass, gm, M)

    Hn = np.nan_to_num(H, nan=-999)
    nb = np.full((NX, NZ), -999.0)
    nb[1:, :] = np.maximum(nb[1:, :], Hn[:-1, :])
    nb[:-1, :] = np.maximum(nb[:-1, :], Hn[1:, :])
    nb[:, 1:] = np.maximum(nb[:, 1:], Hn[:, :-1])
    nb[:, :-1] = np.maximum(nb[:, :-1], Hn[:, 1:])
    drop = nb - Hn
    rr = cell_rand(61)
    near_path = np.zeros((NX, NZ), bool)
    pm = pathmask | lock
    for s in (-2, -1, 1, 2):
        near_path |= np.roll(pm, s, 0) | np.roll(pm, s, 1)
    can = grass & ~lock & ~near_path & (drop >= 6)
    H = np.where(can & (rr < 0.10), H + 2, np.where(can & (rr < 0.22), H + 1, H))
    can2 = grass & ~lock & ~near_path & (drop >= 12) & (rr > 0.9)
    H = np.where(can2, H + 6, H)

    H = despike(H, island, lock)
    island = island & (np.nan_to_num(H, nan=BOTTOM) > 0.5)
    H, island, M = fix_saddles(H, island, M, lock)
    H = np.where(island, H, np.nan)
    return {"X": X, "Z": Z, "H": H, "M": M, "island": island, "path": pathmask, "canal": canal, "pool": pool,
            "lock": lock}


def despike(H, island, lock, it=4):
    """Tira pilares e buracos de 1 celula (3+ vizinhos bem mais baixos/altos): vira a mediana dos vizinhos."""
    H = H.copy()
    for _ in range(it):
        Hn = np.where(island, np.nan_to_num(H, nan=BOTTOM), np.nan)
        P = np.pad(Hn, 1, constant_values=np.nan)
        nb = np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]])
        nbf = np.where(np.isnan(nb), BOTTOM, nb)
        lower = (nbf < Hn - 2.5).sum(0)
        higher = (nbf > Hn + 2.5).sum(0)
        med = np.sort(nbf, axis=0)[1:3].mean(0)
        med = np.round(med - 0.6) + 0.6
        fix = island & ~lock & ((lower >= 3) | (higher >= 3))
        if not fix.any():
            break
        H = np.where(fix, med, H)
    return H


def fix_saddles(H, island, M, lock, it=12):
    """Remove 'selas' 2x2 (as duas diagonais mais altas que as outras duas): geram paredes costas-com-costas
    numa aresta vertical (non-manifold / winding inconsistente). Sobe a celula baixa (ou poe na ilha)."""
    H = H.copy()
    island = island.copy()
    for _ in range(it):
        Hn = np.where(island, np.nan_to_num(H, nan=BOTTOM), BOTTOM)
        h00, h10, h01, h11 = Hn[:-1, :-1], Hn[1:, :-1], Hn[:-1, 1:], Hn[1:, 1:]
        changed = False
        for (hi_a, hi_b, lo_a, lo_b, sl) in (
            (h00, h11, h10, h01, (slice(1, None), slice(None, -1))),   # sobe h10
            (h10, h01, h00, h11, (slice(None, -1), slice(None, -1))),  # sobe h00
        ):
            top = np.minimum(hi_a, hi_b)
            bad = top > np.maximum(lo_a, lo_b) + 1e-3
            if not bad.any():
                continue
            changed = True
            tgt = np.zeros_like(Hn, bool)
            tgt[sl] = bad
            tgt &= ~lock | ~island
            newh = np.zeros_like(Hn)
            newh[sl] = top
            H = np.where(tgt, newh, H)
            M = np.where(tgt & ~island, 3, M)
            island = island | tgt
        if not changed:
            break
    return H, island, M


# ---------------------------------------------------------------- malha
class MeshAcc:
    def __init__(self):
        self.v = []
        self.f = []
        self.m = []

    def quad(self, pts, mat):
        n = len(self.v)
        self.v.extend(pts)
        self.f.append((n, n + 1, n + 2, n + 3))
        self.m.append(mat)

    def top(self, x0, x1, z0, z1, y, mat):
        self.quad([(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], mat)

    def bottom(self, x0, x1, z0, z1, y, mat):
        self.quad([(x1, y, z0), (x1, y, z1), (x0, y, z1), (x0, y, z0)], mat)

    def side_x(self, xe, z0, z1, y0, y1, sign, mat):
        p = [(xe, y0, z0), (xe, y1, z0), (xe, y1, z1), (xe, y0, z1)]
        self.quad(p if sign > 0 else p[::-1], mat)

    def side_z(self, ze, x0, x1, y0, y1, sign, mat):
        p = [(x0, y0, ze), (x1, y0, ze), (x1, y1, ze), (x0, y1, ze)]
        self.quad(p if sign > 0 else p[::-1], mat)

    def box(self, x0, x1, y0, y1, z0, z1, mat, skip=()):
        if "+y" not in skip:
            self.top(x0, x1, z0, z1, y1, mat)
        if "-y" not in skip:
            self.bottom(x0, x1, z0, z1, y0, mat)
        if "+x" not in skip:
            self.side_x(x1, z0, z1, y0, y1, 1, mat)
        if "-x" not in skip:
            self.side_x(x0, z0, z1, y0, y1, -1, mat)
        if "+z" not in skip:
            self.side_z(z1, x0, x1, y0, y1, 1, mat)
        if "-z" not in skip:
            self.side_z(z0, x0, x1, y0, y1, -1, mat)


def greedy(valid, key):
    """Retangulos maximos (i0, i1, j0, j1) de celulas validas com a mesma chave."""
    nx, nz = valid.shape
    used = ~valid.copy()
    out = []
    for i in range(nx):
        j = 0
        row_used = used[i]
        while j < nz:
            if row_used[j]:
                j += 1
                continue
            k = key[i, j]
            j1 = j + 1
            while j1 < nz and not used[i, j1] and key[i, j1] == k:
                j1 += 1
            i1 = i + 1
            while i1 < nx:
                seg_ok = (~used[i1, j:j1]).all() and (key[i1, j:j1] == k).all()
                if not seg_ok:
                    break
                i1 += 1
            used[i:i1, j:j1] = True
            out.append((i, i1, j, j1, k))
            j = j1
    return out


def band_mat(y_top, y, col_id):
    """Material da lateral no intervalo que comeca em y (descendo a partir do topo y_top)."""
    if y < -8:
        return 14
    b = int(math.floor((y_top - y) / 3.0))
    return 11 + (b + col_id) % 3


def side_bands(y_lo, y_hi, col_id, has_lip):
    """Divide a lateral [y_lo, y_hi] em faixas (y0, y1, mat): grama no topo, terra em 3 tons, rocha embaixo."""
    out = []
    if has_lip:
        y = y_hi - 1.3  # o topo fica escondido dentro da borda de grama
    else:
        g = max(y_lo, y_hi - 1.0)
        out.append((g, y_hi, 15))
        y = g
    b = 0
    while y > y_lo + 1e-6:
        if y > -8:
            step = 3.0 if (col_id + b) % 3 else 2.0
            y0 = max(y_lo, y - step, -8.0)
            mat = 11 + (b + col_id) % 3
        else:
            y0 = y_lo
            mat = 14
        out.append((y0, y, mat))
        y = y0
        b += 1
    return out


def build_mesh(F, cx_range, cz_range):
    X, Z, H, M, island = F["X"], F["Z"], F["H"], F["M"], F["island"]
    i0, i1 = cx_range
    j0, j1 = cz_range
    acc = MeshAcc()
    rr = np.random.default_rng(1000 + i0 * 7 + j0)
    Hn = np.nan_to_num(H, nan=-999.0)
    # topos
    sub_valid = island[i0:i1, j0:j1]
    key = (np.round(Hn[i0:i1, j0:j1] * 10).astype(np.int64) * 32 + M[i0:i1, j0:j1].astype(np.int64))
    for a, b, c, d, k in greedy(sub_valid, key):
        ia, ib, ja, jb = a + i0, b + i0, c + j0, d + j0
        y = Hn[ia, ja]
        acc.top(X0 + CELL * ia, X0 + CELL * ib, Z0 + CELL * ja, Z0 + CELL * jb, y, int(M[ia, ja]))
    # fundo (pedra), so por ilha
    for a, b, c, d, k in greedy(sub_valid, np.zeros_like(key)):
        acc.bottom(X0 + CELL * (a + i0), X0 + CELL * (b + i0), Z0 + CELL * (c + j0), Z0 + CELL * (d + j0), BOTTOM, 14)
    # laterais: para cada celula, olhar os 4 vizinhos; agrupar trechos iguais ao longo da borda
    for axis in (0, 1):
        for sign in (1, -1):
            # chave por celula: (h, h_vizinho) quando h > h_vizinho
            if axis == 0:
                nbH = np.full_like(Hn, -999.0)
                if sign > 0:
                    nbH[:-1, :] = Hn[1:, :]
                else:
                    nbH[1:, :] = Hn[:-1, :]
            else:
                nbH = np.full_like(Hn, -999.0)
                if sign > 0:
                    nbH[:, :-1] = Hn[:, 1:]
                else:
                    nbH[:, 1:] = Hn[:, :-1]
            lo = np.where(nbH <= -998, BOTTOM, nbH)
            need = island & (Hn > lo + 1e-3)
            sub = need[i0:i1, j0:j1]
            hk = np.round(Hn[i0:i1, j0:j1] * 10).astype(np.int64)
            lk = np.round(lo[i0:i1, j0:j1] * 10).astype(np.int64)
            beachy = np.isin(M[i0:i1, j0:j1], (7, 8, 9)).astype(np.int64)
            k2 = (hk * 100000 + (lk + 10000)) * 2 + beachy
            # trechos ao longo da direcao perpendicular ao eixo da normal, quebrados a cada 6 celulas
            if axis == 0:
                for ii in range(sub.shape[0]):
                    jj = 0
                    while jj < sub.shape[1]:
                        if not sub[ii, jj]:
                            jj += 1
                            continue
                        kk = k2[ii, jj]
                        je = jj + 1
                        while je < sub.shape[1] and sub[ii, je] and k2[ii, je] == kk and (je - jj) < 6:
                            je += 1
                        gi = ii + i0
                        xe = X0 + CELL * (gi + (1 if sign > 0 else 0))
                        za, zb = Z0 + CELL * (jj + j0), Z0 + CELL * (je + j0)
                        _emit_side(acc, rr, 0, sign, xe, za, zb, Hn[gi, jj + j0], lo[gi, jj + j0],
                                   bool(beachy[ii, jj]), gi * 31 + jj)
                        jj = je
            else:
                for jj in range(sub.shape[1]):
                    ii = 0
                    while ii < sub.shape[0]:
                        if not sub[ii, jj]:
                            ii += 1
                            continue
                        kk = k2[ii, jj]
                        ie = ii + 1
                        while ie < sub.shape[0] and sub[ie, jj] and k2[ie, jj] == kk and (ie - ii) < 6:
                            ie += 1
                        gj = jj + j0
                        ze = Z0 + CELL * (gj + (1 if sign > 0 else 0))
                        xa, xb = X0 + CELL * (ii + i0), X0 + CELL * (ie + i0)
                        _emit_side(acc, rr, 1, sign, ze, xa, xb, Hn[ii + i0, gj], lo[ii + i0, gj],
                                   bool(beachy[ii, jj]), gj * 17 + ii)
                        ii = ie
    return acc


def _emit_side(acc, rr, axis, sign, e, a, b, h, lo, beachy, col_id):
    drop = h - lo
    lip = (not beachy) and drop >= 3.0 and h > 4.0 and (b - a) - 2.2 >= 1.0
    if beachy:
        bands = [(lo, h, 9)]
    else:
        bands = side_bands(lo, h, col_id, lip)
    for y0, y1, mat in bands:
        if y1 - y0 < 1e-3:
            continue
        if axis == 0:
            acc.side_x(e, a, b, y0, y1, sign, mat)
        else:
            acc.side_z(e, a, b, y0, y1, sign, mat)
    if lip:
        # borda de grama em overhang: entra 0.3 no terreno, sai 1.0, topo 0.25 acima
        a2, b2 = a + 1.1, b - 1.1  # recuo nas pontas: cantos internos nao se sobrepoem
        if b2 - a2 < 1.0:
            return
        inn, out = e - 0.3 * sign, e + 0.9 * sign
        lo_, hi_ = (inn, out) if sign > 0 else (out, inn)
        y0, y1 = h - 1.3, h + 0.25
        if axis == 0:
            acc.box(lo_, hi_, y0, y1, a2, b2, 15)
        else:
            acc.box(a2, b2, y0, y1, lo_, hi_, 15)
        # dentes / cipos pendurados
        n = int((b2 - a2) // 2)
        for k in range(n):
            if rr.random() < 0.38:
                ta = a2 + 2 * k + 0.2
                tb = ta + (1.0 if rr.random() < 0.5 else 1.6)
                if tb > b2:
                    break
                depth = 1.0 + rr.integers(0, 3) * 1.0
                inn2, out2 = e - 0.25 * sign, e + 0.7 * sign
                l2, h2 = (inn2, out2) if sign > 0 else (out2, inn2)
                yy1 = y0 + 0.2
                yy0 = max(lo + 0.2, y0 - depth)
                if yy1 - yy0 < 0.5:
                    continue
                mat = 15 if rr.random() < 0.7 else 3
                if axis == 0:
                    acc.box(l2, h2, yy0, yy1, ta, tb, mat, skip=("+y",))
                else:
                    acc.box(ta, tb, yy0, yy1, l2, h2, mat, skip=("+y",))


def to_object(acc, name, col):
    verts = [(B * x, -B * z, B * y) for (x, y, z) in acc.v]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], acc.f)
    codes = sorted(set(acc.m))
    for c in codes:
        me.materials.append(material(c))
    idx = {c: i for i, c in enumerate(codes)}
    me.polygons.foreach_set("material_index", [idx[c] for c in acc.m])
    me.validate()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    weld_tjunctions(bm)
    uv_box(bm)
    bm.to_mesh(me)
    bm.free()
    me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def weld_tjunctions(bm, eps=1e-3):
    """Solda T-junctions: toda aresta de borda alinhada a um eixo ganha os vertices que estao no meio dela.
    Evita frestas (pixels piscando) entre retangulos vizinhos e pecas 'soltas' no QA."""
    from collections import defaultdict
    lines = [defaultdict(list) for _ in range(3)]
    for v in bm.verts:
        c = v.co
        for ax in range(3):
            k = tuple(round(c[i], 3) for i in range(3) if i != ax)
            lines[ax][k].append(v)
    for ax in range(3):
        for k in lines[ax]:
            lines[ax][k].sort(key=lambda v: v.co[ax])
    weld = {}
    for e in [e for e in bm.edges if e.is_boundary]:
        a, b = e.verts
        d = b.co - a.co
        ax = max(range(3), key=lambda i: abs(d[i]))
        if any(abs(d[i]) > eps for i in range(3) if i != ax):
            continue
        k = tuple(round(a.co[i], 3) for i in range(3) if i != ax)
        lo, hi = sorted((a.co[ax], b.co[ax]))
        mids = [v for v in lines[ax].get(k, ()) if lo + eps < v.co[ax] < hi - eps]
        if not mids:
            continue
        # divide do vertice 'a' em direcao a 'b', do mais perto para o mais longe
        mids.sort(key=lambda v: abs(v.co[ax] - a.co[ax]))
        cur_e, start = e, a
        for v in mids:
            seg = abs(b.co[ax] - start.co[ax])
            fac = abs(v.co[ax] - start.co[ax]) / seg
            _ne, nv = bmesh.utils.edge_split(cur_e, start, fac)
            weld[nv] = v
            cur_e = next(x for x in nv.link_edges if b in x.verts)
            start = nv
    if weld:
        bmesh.ops.weld_verts(bm, targetmap=weld)
    big = [f for f in bm.faces if len(f.verts) > 4]
    if big:
        bmesh.ops.triangulate(bm, faces=big)
    return len(weld)


def uv_box(bm):
    """Projecao em caixa normalizada pelo bbox do objeto (UV em 0-1). O visual vem de cor + MaterialVariant
    'Studs' (projecao do proprio Roblox), entao a UV so precisa ser valida."""
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    if not bm.verts:
        return
    mn = [min(v.co[i] for v in bm.verts) for i in range(3)]
    mx = [max(v.co[i] for v in bm.verts) for i in range(3)]
    rg = [max(mx[i] - mn[i], 1e-6) for i in range(3)]

    def nrm(p, i):
        return min(1.0, max(0.0, (p[i] - mn[i]) / rg[i]))

    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        a, b = [i for i in range(3) if i != ax]
        for lp in f.loops:
            p = lp.vert.co
            lp[uv].uv = (nrm(p, a), nrm(p, b))


def _collection():
    col = bpy.data.collections.get(COL)
    if col is None:
        col = bpy.data.collections.new(COL)
        bpy.context.scene.collection.children.link(col)
    for ob in list(col.objects):
        me = ob.data
        bpy.data.objects.remove(ob)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    return col


_F = None


def build():
    global _F
    _F = F = fields()
    col = _collection()
    made = []
    for ci in range(0, NX, CHUNK):
        for cj in range(0, NZ, CHUNK):
            if not F["island"][ci:ci + CHUNK, cj:cj + CHUNK].any():
                continue
            acc = build_mesh(F, (ci, min(NX, ci + CHUNK)), (cj, min(NZ, cj + CHUNK)))
            if not acc.f:
                continue
            made.append(to_object(acc, f"SM_MapV3_Terracos_{ci // CHUNK}_{cj // CHUNK}", col))
    # agua do canal (sem colisao)
    acc = MeshAcc()
    acc.box(-1187, -1177, 7.6, 8.1, 248, 404, 16)
    made.append(to_object(acc, "SM_MapV3_Terracos_AguaCanal", col))
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in made)
    return f"{len(made)} objetos, {tris} tris"


def collision_boxes(F=None):
    F = F or _F or fields()
    H = np.nan_to_num(F["H"], nan=-999.0)
    key = np.round(H * 10).astype(np.int64)
    rects = greedy(F["island"], key)
    out = []
    for a, b, c, d, k in rects:
        h = H[a, c]
        out.append([round(X0 + CELL * a, 2), round(Z0 + CELL * c, 2), round(X0 + CELL * b, 2),
                    round(Z0 + CELL * d, 2), round(float(h), 2)])
    return out


def collision_json(path=None):
    boxes = collision_boxes()
    path = path or os.path.join(OUT, "v3_terracos_collision.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"bottom": BOTTOM, "boxes": boxes}, f)
    return f"{len(boxes)} caixas -> {path}"


def height_at(x, z):
    F = _F or fields()
    i = int((x - X0) // CELL)
    j = int((z - Z0) // CELL)
    return float(F["H"][i, j])


# ---------------------------------------------------------------- exportacao (mesma convencao do export_mapv2_delta)
def export(prefix="MapV3_Terracos", manifest="v3_terracos_manifest.json", collection=COL, folder="Terrain",
           max_tris=140000, no_collide=True):
    """Exporta cada objeto da colecao separado por material (1 MeshPart por material), em FBX de <= max_tris.
    Grava o manifest com pos/tamanho/cor de cada peca (pos Roblox = (x, z, -y) / 1.1)."""
    import sys as _s
    _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import export_mapv2_delta as ex

    dg = bpy.context.evaluated_depsgraph_get()
    tmp = bpy.data.scenes.get("TMP_TerracosExport") or bpy.data.scenes.new("TMP_TerracosExport")
    for ob in list(tmp.collection.objects):
        bpy.data.objects.remove(ob)
    man, order = {}, []
    for o in sorted(bpy.data.collections[collection].all_objects, key=lambda o: o.name):
        if o.type != "MESH":
            continue
        for mat, bm, mn, mx in ex.split(o, dg):
            mname = mat.name if mat else "NoMat"
            pname = f"{o.name}__{mname}"
            c = (mn + mx) / 2
            tris = sum(len(f.verts) - 2 for f in bm.faces)
            bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
            color, transp = ex.mat_color(mat)
            sz = mx - mn
            man[pname] = {"src": o.name, "mat": mname, "tris": tris, "color": color, "transparency": transp,
                          "pos": [round(c.x, 3), round(c.z, 3), round(-c.y, 3)],
                          "size": [round(sz.x, 3), round(sz.z, 3), round(sz.y, 3)], "folder": folder,
                          "can_collide": not no_collide}
            nm = bpy.data.meshes.new(pname)
            bm.to_mesh(nm)
            bm.free()
            if mat:
                nm.materials.append(mat)
            no = bpy.data.objects.new(pname, nm)
            no.location = c
            tmp.collection.objects.link(no)
            order.append(pname)
    files, cur, ct = [], [], 0
    for k in order:
        if ct + man[k]["tris"] > max_tris and cur:
            files.append(cur)
            cur, ct = [], 0
        cur.append(k)
        ct += man[k]["tris"]
    if cur:
        files.append(cur)
    res = []
    win = bpy.context.window
    prev = win.scene
    win.scene = tmp
    try:
        for fi, ks in enumerate(files):
            fn = f"{prefix}_{fi + 1:02d}.fbx"
            sel = set(ks)
            for ob in tmp.objects:
                ob.select_set(ob.name in sel)
            for k in ks:
                man[k]["file"] = fn
            fp = os.path.join(OUT, fn)
            bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={"MESH"},
                                     apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                                     bake_anim=False, path_mode="STRIP", mesh_smooth_type="FACE")
            res.append((fn, len(ks), sum(man[k]["tris"] for k in ks), round(os.path.getsize(fp) / 1e6, 2)))
    finally:
        win.scene = prev
        for ob in list(tmp.collection.objects):
            me = ob.data
            bpy.data.objects.remove(ob)
            bpy.data.meshes.remove(me)
        bpy.data.scenes.remove(tmp)
    with open(os.path.join(OUT, manifest), "w", encoding="utf-8") as f:
        json.dump({"pieces": man, "files": [r[0] for r in res]}, f, indent=0)
    return res, len(man), max(v["tris"] for v in man.values())


def export_collision(fn="MapV3_TerracosColisao_01.fbx"):
    """Cada caixa do v3_terracos_collision.json vira um cubo separado (TC_0000...) num FBX. No Studio cada MeshPart
    e trocada por uma Part invisivel do mesmo tamanho/posicao (o HttpService do Studio nao le arquivos locais)."""
    d = json.load(open(os.path.join(OUT, "v3_terracos_collision.json")))
    bot = d["bottom"]
    tmp = bpy.data.scenes.new("TMP_TerrColl")
    for i, (x0, z0, x1, z1, h) in enumerate(d["boxes"]):
        nm = f"TC_{i:04d}"
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        # em studs (sem o fator 1.1 do Blender): o FBX chega no Studio em escala 1:1, como o split() do delta
        for v in bm.verts:
            v.co.x *= (x1 - x0)
            v.co.y *= (z1 - z0)
            v.co.z *= (h - bot)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nm, me)
        o.location = ((x0 + x1) / 2, -(z0 + z1) / 2, (bot + h) / 2)
        tmp.collection.objects.link(o)
    win = bpy.context.window
    prev = win.scene
    win.scene = tmp
    fp = os.path.join(OUT, fn)
    try:
        for o in tmp.objects:
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=fp, use_selection=True, object_types={"MESH"},
                                 apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                                 bake_anim=False, path_mode="STRIP", mesh_smooth_type="FACE")
    finally:
        win.scene = prev
        for o in list(tmp.collection.objects):
            me = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
        bpy.data.scenes.remove(tmp)
    return len(d["boxes"]), round(os.path.getsize(fp) / 1e6, 2)
