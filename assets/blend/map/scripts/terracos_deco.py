"""Decoracao do lobby em terracos (Catalog RNG).

Prototipos voxel (grade de 0.5 stud, malha gulosa por fatia: sem faces coplanares sobrepostas) + posicoes calculadas
sobre o mapa de alturas do terracos_lobby. No Studio cada prototipo vira um Model em ServerStorage e as instancias
sao clones (mesma MeshId = instancing barato no mobile).

Uso no Blender:
    import terracos_deco as D
    D.build_protos()          # colecao COL_Map_V3_TerracosDeco (prototipos estacionados fora do mapa)
    D.export()                # MapV3_TerracosDeco_01.fbx + v3_terracos_deco_manifest.json
    D.placements_txt()        # lista compacta "tipo,x,y,z,yaw;" para o script de colocacao no Studio
"""

import json
import os

import bmesh
import bpy
import numpy as np

import terracos_lobby as TL

B = TL.B
COL = "COL_Map_V3_TerracosDeco"
VOX = 0.5
PARK = (-600.0, 0.0, -300.0)  # origem do prototipo i = PARK + (40*i, 0, 0)  (coords Studio)

PAL = {
    "trunk": (110, 78, 50), "trunk_d": (84, 58, 38),
    "leaf_a": (96, 178, 66), "leaf_b": (72, 150, 54), "leaf_c": (54, 122, 46), "leaf_l": (140, 206, 92),
    "pine_a": (58, 136, 76), "pine_b": (44, 112, 62), "pine_c": (34, 92, 52),
    "fl_r": (232, 82, 92), "fl_y": (250, 212, 72), "fl_w": (246, 244, 238), "fl_p": (172, 112, 222),
    "stem": (70, 140, 50),
    "wood": (176, 124, 76), "wood_d": (132, 92, 56),
    "stone_a": (176, 172, 162), "stone_b": (146, 142, 134), "stone_c": (116, 113, 108),
    "metal": (52, 54, 62), "lamp": (255, 214, 140),
    "cry_a": (168, 98, 240), "cry_b": (128, 68, 206), "cry_c": (214, 168, 255),
    "sign": (236, 196, 84),
}


def material(key):
    name = f"M_DC_{key}"
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = [TL._lin(v) for v in PAL[key]] + [1.0]
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = 0.85
    m.diffuse_color = col
    return m


# ------------------------------------------------------------------ prototipos (studs, origem = centro da base)
def _tree_a(f):
    f(-1, 1, 0, 7, -1, 1, "trunk")
    f(-1.5, 1.5, 0, 1, -1.5, 1.5, "trunk_d")
    f(-4.5, 4.5, 5, 6, -4.5, 4.5, "leaf_c")
    f(-6, 6, 6, 8.5, -6, 6, "leaf_b")
    f(-7, 7, 8.5, 11, -5, 5, "leaf_a")
    f(-5, 5, 8.5, 11, -7, 7, "leaf_a")
    f(-5.5, 5.5, 11, 13.5, -5.5, 5.5, "leaf_a")
    f(-3.5, 3.5, 13.5, 15.5, -3.5, 3.5, "leaf_l")
    f(6, 7, 7, 8.5, -2, 0, "leaf_b")     # pingos assimetricos
    f(-6, -5, 6.5, 8.5, 2, 4, "leaf_c")
    f(1, 3, 15.5, 16.5, -1, 1, "leaf_l")


def _tree_b(f):
    f(-0.5, 0.5, 0, 6, -0.5, 0.5, "trunk_d")
    f(-1, 1, 0, 1, -1, 1, "trunk")
    for k, (w, m) in enumerate(((5.5, "pine_c"), (4.5, "pine_b"), (3.5, "pine_a"), (2.5, "pine_b"), (1.5, "pine_a"))):
        y0 = 4 + 2.5 * k
        f(-w, w, y0, y0 + 2.5, -w, w, m)
    f(-0.5, 0.5, 16.5, 18, -0.5, 0.5, "pine_a")


def _bush(f):
    f(-2.5, 2.5, 0, 2.5, -2, 2, "leaf_b")
    f(-3, -1, 0, 1.5, 1, 3, "leaf_c")
    f(-1.5, 2, 2.5, 3.5, -1.5, 1.5, "leaf_a")
    f(1, 2, 3.5, 4, -0.5, 0.5, "leaf_l")


def _flowers(f):
    spots = ((-1.5, -1, "fl_r"), (0.5, -1.5, "fl_y"), (1.5, 0.5, "fl_w"), (-0.5, 1, "fl_p"), (-2, 1.5, "fl_y"),
             (2, -1, "fl_r"))
    for k, (x, z, c) in enumerate(spots):
        h = 1 + 0.5 * (k % 2)
        f(x, x + 0.5, 0, h, z, z + 0.5, "stem")
        f(x - 0.5, x + 1, h, h + 0.5, z - 0.5, z + 1, c)
    f(-2.5, 2.5, 0, 0.5, -2, 2, "leaf_b")


def _fence(f):  # 8 studs ao longo de X
    f(-4, -3, 0, 3.5, -0.5, 0.5, "wood_d")
    f(3, 4, 0, 3.5, -0.5, 0.5, "wood_d")
    f(-3, 3, 1, 1.5, -0.5, 0, "wood")
    f(-3, 3, 2.5, 3, -0.5, 0, "wood")


def _bench(f):  # frente em -Z
    f(-3, -2, 0, 1.5, -1, 1, "stone_c")
    f(2, 3, 0, 1.5, -1, 1, "stone_c")
    f(-3.5, 3.5, 1.5, 2, -1, 1, "wood")
    f(-3.5, 3.5, 2, 4, 0.5, 1, "wood_d")


def _lantern(f):
    f(-1, 1, 0, 0.5, -1, 1, "stone_c")
    f(-0.5, 0.5, 0.5, 7, -0.5, 0.5, "metal")
    f(-1, 1, 7, 7.5, -1, 1, "metal")
    f(-1, 1, 7.5, 9, -1, 1, "lamp")
    f(-1.5, 1.5, 9, 9.5, -1.5, 1.5, "metal")
    f(-0.5, 0.5, 9.5, 10, -0.5, 0.5, "metal")


def _rock_a(f):
    f(-3, 3, 0, 2.5, -2.5, 2, "stone_b")
    f(-2, 2.5, 2.5, 4, -2, 1.5, "stone_a")
    f(-4, -3, 0, 1.5, -1, 2.5, "stone_c")
    f(3, 3.5, 0, 1, -2, 0, "stone_c")


def _rock_b(f):
    f(-1.5, 1.5, 0, 1.5, -1, 1.5, "stone_b")
    f(-1, 1, 1.5, 2.5, -1, 1, "stone_a")
    f(1.5, 2, 0, 0.5, -0.5, 1, "stone_c")


def _crystal(f):
    f(-2, 2, 0, 1, -2, 2, "stone_c")
    f(-0.5, 0.5, 1, 7, -0.5, 0.5, "cry_a")
    f(-0.5, 0, 7, 8, -0.5, 0, "cry_c")
    f(1, 2, 1, 5, 0, 1, "cry_b")
    f(1, 1.5, 5, 6, 0.5, 1, "cry_c")
    f(-2, -1, 1, 4, -1.5, -0.5, "cry_b")
    f(-1.5, -1, 4, 5, -1.5, -1, "cry_c")


def _arch(f):  # vao de 16 studs ao longo de X
    for s in (-1, 1):
        x0, x1 = (8, 11) if s > 0 else (-11, -8)
        f(x0 - 0.5, x1 + 0.5, 0, 1.5, -2, 2, "stone_c")
        f(x0, x1, 1.5, 14, -1.5, 1.5, "stone_b")
        f(x0 - 0.5, x1 + 0.5, 13, 14, -2, 2, "stone_c")
    f(-12, 12, 14, 16, -2, 2, "wood_d")
    f(-12.5, 12.5, 16, 16.5, -2.5, 2.5, "wood")
    f(-6, 6, 16.5, 19.5, -0.5, 0.5, "wood")
    f(-5, 5, 17, 19, -1, -0.5, "sign")
    f(-1.5, 1.5, 19.5, 21, -0.5, 0.5, "wood_d")


PROTOS = [("tree_a", _tree_a), ("tree_b", _tree_b), ("bush", _bush), ("flowers", _flowers), ("fence", _fence),
          ("bench", _bench), ("lantern", _lantern), ("rock_a", _rock_a), ("rock_b", _rock_b), ("crystal", _crystal),
          ("arch", _arch)]


def voxelize(fn):
    boxes = []
    fn(lambda *a: boxes.append(a))
    lo = np.min([[b[0], b[2], b[4]] for b in boxes], 0)
    hi = np.max([[b[1], b[3], b[5]] for b in boxes], 0)
    n = np.round((hi - lo) / VOX).astype(int)
    keys = sorted({b[6] for b in boxes})
    V = np.zeros(n, np.int16)
    for x0, x1, y0, y1, z0, z1, m in boxes:
        i0, i1 = round((x0 - lo[0]) / VOX), round((x1 - lo[0]) / VOX)
        j0, j1 = round((y0 - lo[1]) / VOX), round((y1 - lo[1]) / VOX)
        k0, k1 = round((z0 - lo[2]) / VOX), round((z1 - lo[2]) / VOX)
        V[i0:i1, j0:j1, k0:k1] = keys.index(m) + 1
    return V, lo, keys


def greedy_faces(V):
    """Faces expostas, fundidas em retangulos por fatia e material. Retorna (axis, sign, layer, u0,u1,v0,v1, mat)."""
    out = []
    P = np.pad(V, 1)
    for ax in range(3):
        for sign in (-1, 1):
            nb = np.roll(P, -sign, axis=ax)
            exp = (P > 0) & (nb == 0)
            exp = exp[1:-1, 1:-1, 1:-1]
            Vc = V
            for layer in range(V.shape[ax]):
                sl = [slice(None)] * 3
                sl[ax] = layer
                mask = np.where(exp[tuple(sl)], Vc[tuple(sl)], 0)
                if not mask.any():
                    continue
                used = np.zeros(mask.shape, bool)
                nu, nv = mask.shape
                for u in range(nu):
                    for v in range(nv):
                        m = mask[u, v]
                        if m == 0 or used[u, v]:
                            continue
                        w = 1
                        while v + w < nv and mask[u, v + w] == m and not used[u, v + w]:
                            w += 1
                        h = 1
                        while u + h < nu and all(mask[u + h, v + t] == m and not used[u + h, v + t] for t in range(w)):
                            h += 1
                        used[u:u + h, v:v + w] = True
                        out.append((ax, sign, layer, u, u + h, v, v + w, int(m)))
    return out


def proto_object(name, fn, origin, col):
    V, lo, keys = voxelize(fn)
    bm = bmesh.new()
    vcache = {}

    def vert(p):
        k = tuple(round(c, 4) for c in p)
        if k not in vcache:
            # Studio (x, y, z) -> Blender (B*x, -B*z, B*y), relativo a origem do objeto
            vcache[k] = bm.verts.new((B * k[0], -B * k[2], B * k[1]))
        return vcache[k]

    mats = [material(k) for k in keys]
    for ax, sign, layer, u0, u1, v0, v1, m in greedy_faces(V):
        others = [a for a in range(3) if a != ax]
        cut = layer + (1 if sign > 0 else 0)

        def P(u, v):
            c = [0.0, 0.0, 0.0]
            c[ax] = lo[ax] + cut * VOX
            c[others[0]] = lo[others[0]] + u * VOX
            c[others[1]] = lo[others[1]] + v * VOX
            return c

        quad = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]
        # normal para fora (eixo ax, sentido sign). Studio->Blender e rotacao propria: a orientacao se mantem.
        a_, b_ = np.subtract(quad[1], quad[0]), np.subtract(quad[3], quad[0])
        if np.cross(a_, b_)[ax] * sign < 0:
            quad.reverse()
        f = bm.faces.new([vert(q) for q in quad])
        f.material_index = m - 1
    TL.weld_tjunctions(bm)
    TL.uv_box(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mt in mats:
        me.materials.append(mt)
    ob = bpy.data.objects.new(name, me)
    ob.location = (B * origin[0], -B * origin[2], B * origin[1])
    col.objects.link(ob)
    return ob


def build_protos():
    col = bpy.data.collections.get(COL)
    if col is None:
        col = bpy.data.collections.new(COL)
        bpy.context.scene.collection.children.link(col)
    for ob in list(col.objects):
        me = ob.data
        bpy.data.objects.remove(ob)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    tris = {}
    for i, (name, fn) in enumerate(PROTOS):
        org = (PARK[0] + 40 * i, PARK[1], PARK[2])
        ob = proto_object(f"SM_Deco_{name}", fn, org, col)
        tris[name] = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    return tris


def export():
    return TL.export(prefix="MapV3_TerracosDeco", manifest="v3_terracos_deco_manifest.json", collection=COL,
                     folder="Decoracao", max_tris=60000)


# ------------------------------------------------------------------ posicionamento
def _dilate(m, k):
    out = m.copy()
    for _ in range(k):
        o = out.copy()
        o[1:, :] |= out[:-1, :]
        o[:-1, :] |= out[1:, :]
        o[:, 1:] |= out[:, :-1]
        o[:, :-1] |= out[:, 1:]
        out = o
    return out


def _flat(H, k):
    """True onde a altura e igual em todo o quadrado (2k+1)^2."""
    Hn = np.nan_to_num(H, nan=-999)
    mn, mx = Hn.copy(), Hn.copy()
    for di in range(-k, k + 1):
        for dj in range(-k, k + 1):
            s = np.roll(np.roll(Hn, di, 0), dj, 1)
            mn = np.minimum(mn, s)
            mx = np.maximum(mx, s)
    return (mx - mn) < 0.05


def _rect(X, Z, x0, x1, z0, z1):
    return (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1)


def placements(seed=7):
    F = getattr(TL, "_F", None) or TL.fields()
    X, Z, H, M = F["X"], F["Z"], F["H"], F["M"]
    rng = np.random.default_rng(seed)
    grass = np.isin(M, (1, 2, 3)) & ~np.isnan(H)
    stone = np.isin(M, (4, 5, 6))
    near_stone = {k: _dilate(stone | F["canal"] | F["pool"], k) for k in (2, 3, 4, 5)}
    plaza_r = np.hypot(X - TL.PLAZA[0], Z - TL.PLAZA[1])
    excl = (
        _rect(X, Z, -1162, -983, 323, 487) | _rect(X, Z, -1002, -853, 176, 324) | _rect(X, Z, -1332, -1248, 288, 384)
        | _rect(X, Z, -1047, -873, -3, 153) | _rect(X, Z, -1500, -1334, 186, 330) | _rect(X, Z, -1442, -1338, 18, 122)
        | (np.hypot(X + 1182, Z - 46) < 32) | (plaza_r < 66) | (np.hypot(X + 1201, Z - 296) < 12)
        | (np.hypot(X + 1337, Z - 170) < 14) | _rect(X, Z, -1218, -1142, 240, 470) | (Z < 24)
    )
    Hn = np.nan_to_num(H, nan=-999)
    nbmax = Hn.copy()
    for s in (-1, 1):
        nbmax = np.maximum(nbmax, np.roll(Hn, s, 0))
        nbmax = np.maximum(nbmax, np.roll(Hn, s, 1))
    nbmin = Hn.copy()
    for s in (-1, 1):
        nbmin = np.minimum(nbmin, np.roll(Hn, s, 0))
        nbmin = np.minimum(nbmin, np.roll(Hn, s, 1))
    cliff_base = _dilate(nbmax - Hn >= 3, 1) & ~(nbmax - Hn >= 3)
    cliff_top = _dilate(Hn - nbmin >= 3, 2)
    flat2, flat1 = _flat(H, 2), _flat(H, 1)

    out = []
    taken = []

    def pick(mask, n, dmin, types, yaw90=True, against=None):
        idx = np.argwhere(mask)
        rng.shuffle(idx)
        got = 0
        pool = taken if against is None else against
        for i, j in idx:
            if got >= n:
                break
            x, z = float(X[i, j]), float(Z[i, j])
            if any((x - a) ** 2 + (z - b) ** 2 < (dmin + r) ** 2 for a, b, r in pool[-600:]):
                continue
            t = types[rng.integers(len(types))] if isinstance(types, list) else types
            yaw = int(rng.integers(4)) * 90 if yaw90 else int(rng.integers(360))
            out.append((t, x, float(H[i, j]), z, yaw))
            pool.append((x, z, dmin * 0.5))
            got += 1
        return got

    cnt = {}
    base = grass & ~excl & ~cliff_top
    cnt["arvores"] = pick(base & flat2 & ~near_stone[4], 150, 13, ["tree_a", "tree_a", "tree_a", "tree_b", "tree_b"])
    cnt["pedras"] = pick(grass & ~excl & cliff_base & flat1 & ~near_stone[3], 45, 16, ["rock_a", "rock_b"])
    cnt["cristais"] = pick(base & flat1 & (Hn >= 44) & ~near_stone[3], 16, 28, "crystal")
    cnt["arbustos"] = pick(grass & ~excl & flat1 & ~near_stone[2] & (near_stone[5] | _dilate(Hn - nbmin >= 3, 3)),
                           170, 8, "bush")
    cnt["flores"] = pick(grass & ~excl & flat1 & ~near_stone[2] & near_stone[4], 130, 6, "flowers", yaw90=False)

    # praca: bancos e lanternas entre as bocas dos caminhos
    mouths = []
    for pts in TL.PATHS.values():
        ax, az = pts[0]
        mouths.append(np.degrees(np.arctan2(az - TL.PLAZA[1], ax - TL.PLAZA[0])))
    mouths.append(90.0)  # canal (norte, +Z)
    mouths = sorted(m % 360 for m in mouths)
    px, pz = TL.PLAZA
    lamps = []
    for k, a in enumerate(mouths):
        b = mouths[(k + 1) % len(mouths)] + (360 if k == len(mouths) - 1 else 0)
        for s in (a + 9, b - 9):  # lanternas ladeando cada boca
            r = np.radians(s)
            lamps.append((px + 61 * np.cos(r), pz + 61 * np.sin(r)))
        gap = b - a
        nb = 1 if gap < 70 else 2
        for q in range(nb):
            ang = a + gap * (q + 1) / (nb + 1)
            r = np.radians(ang)
            x, z = px + 62.5 * np.cos(r), pz + 62.5 * np.sin(r)
            # frente do banco (-Z local) olhando o centro: yaw em graus (Studio, eixo Y)
            yaw = int(round(np.degrees(np.arctan2(x - px, z - pz)))) % 360
            out.append(("bench", round(x, 2), TL.L1, round(z, 2), yaw))
    lamps = [(x, z) for (x, z) in lamps]
    for x, z in lamps:
        out.append(("lantern", round(x, 2), TL.L1, round(z, 2), 0))
    cnt["bancos"] = sum(1 for o in out if o[0] == "bench")

    # lanternas ao longo dos caminhos (a cada ~34 studs, lado alternado, 8 studs do eixo)
    def h_at(x, z):
        i = int((x - TL.X0) // TL.CELL)
        j = int((z - TL.Z0) // TL.CELL)
        return float(Hn[i, j]), bool(grass[i, j] or stone[i, j]), bool(excl[i, j] and plaza_r[i, j] >= 66)

    nl = 0
    for name, pts in TL.PATHS.items():
        side = 1
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            L = float(np.hypot(bx - ax, bz - az))
            ux, uz = (bx - ax) / L, (bz - az) / L
            t = 26.0
            while t < L - 6:
                x, z = ax + ux * t - uz * 8.5 * side, az + uz * t + ux * 8.5 * side
                h, ok, bad = h_at(x, z)
                if ok and not bad and abs(h - h_at(ax + ux * t, az + uz * t)[0]) < 0.1:
                    out.append(("lantern", round(x, 2), h, round(z, 2), 0))
                    nl += 1
                side = -side
                t += 34.0
    cnt["lanternas"] = len(lamps) + nl

    # cercas baixas: margens do canal e laterais do caminho da praia (com aberturas)
    nf = 0
    for xf in (-1192.5, -1171.5):
        for z in np.arange(262, 398, 8):
            if int((z - 262) // 8) % 4 == 3:
                continue
            out.append(("fence", xf, TL.L1, float(z) + 4, 90))
            nf += 1
    for xf in (-1194.0, -1170.0):
        for z in np.arange(66, 130, 8):
            if int((z - 66) // 8) % 3 == 2:
                continue
            h, ok, _ = h_at(xf, z + 4)
            if ok:
                out.append(("fence", xf, h, float(z) + 4, 90))
                nf += 1
    cnt["cercas"] = nf

    # arco da entrada no topo da escada da praia
    out.append(("arch", -1182.0, TL.L1, 19.0, 0))
    return out, cnt


def placements_txt(seed=7):
    out, cnt = placements(seed)
    types = [p[0] for p in PROTOS]
    s = ";".join(f"{types.index(t)},{x:.1f},{y:.1f},{z:.1f},{yaw}" for t, x, y, z, yaw in out)
    with open(os.path.join(TL.OUT, "v3_terracos_deco_placements.json"), "w", encoding="utf-8") as f:
        json.dump({"types": types, "park": PARK, "items": out}, f, indent=0)
    return s, cnt
