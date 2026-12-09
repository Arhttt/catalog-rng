"""Detalhes de grama no Mapa V2 inteiro: tufos, flores, moitinhas e pedrinhas (estilo Studs).

Roda no Blender (MCP): runpy.run_path(path). Nao altera nenhuma malha existente: (re)cria apenas
`COL_Map_V2_Details` com MeshParts por regiao (cada um < 20k tris). Varre por raycast as faces de
grama (M_Barrier_Grass*) do terreno e dos topos de penhasco; pula caminhos, areia, agua, construcoes,
pracas, arvores, a mina e bordas/degraus (so pontos planos num raio de ~2.4 studs). Os detalhes
aparecem em manchas naturais (ruido de valor): campinas ricas, canteiros de flores e trechos ralos.
No Studio: CanCollide=false, CastShadow=false (decoracao).
"""

import importlib
import math
import random
import sys

import bmesh
import bpy
from mathutils import Vector

KIT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\stud-world-art-modeling\scripts"
if KIT not in sys.path:
    sys.path.insert(0, KIT)
import stud_pro_kit as kit  # noqa: E402

importlib.reload(kit)

S = 1.1  # 1 stud = 1.1 unidades do mapa
STEP = 5.0  # studs entre amostras
TILE = 200.0  # studs por MeshPart
COL_NAME = "COL_Map_V2_Details"
GROUND = ("SM_MapV2_Terrain", "SM_MapV2_Mtn_")
PAL = {
    "leaf": ("63B847", 0.56), "leaf_d": ("468C32", 0.58), "leaf_l": ("7CCB52", 0.55),
    "flower_y": ("F5D33B", 0.6), "flower_p": ("C77DFF", 0.6), "white": ("F0F2F5", 0.5),
    "flower_r": ("E8575A", 0.6), "flower_o": ("F29A3A", 0.6),
    "rock_1": ("8E9097", 0.8), "rock_2": ("797B83", 0.82), "rock_3": ("686A72", 0.84),
}
FLOWERS = ("flower_y", "flower_p", "white", "flower_r", "flower_o")
RNG = random.Random(7)


def _vnoise(seed):
    def h(ix, iy):
        n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1.0

    def f(x, y):
        ix, iy = math.floor(x), math.floor(y)
        fx, fy = x - ix, y - iy
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = h(ix, iy) + (h(ix + 1, iy) - h(ix, iy)) * sx
        b = h(ix, iy + 1) + (h(ix + 1, iy + 1) - h(ix, iy + 1)) * sx
        return a + (b - a) * sy
    return f


N_RICH, N_FLOWER, N_COLOR = _vnoise(31), _vnoise(32), _vnoise(33)


class Chunk:
    """Malha de um MeshPart; desenha em studs relativos ao centro do tile."""

    def __init__(self, name, cx, cy):
        self.name, self.cx, self.cy = name, cx, cy
        self.bm, self.keys, self.used = bmesh.new(), [], {}

    def _plane(self, axis, sign, v, ext):
        """Plano unico na vizinhanca (celulas de 4 studs): empurra a face para fora ate nao coincidir
        (< 2 mm) com outra face paralela de mesmo sentido ali perto. Para fora = mantem o contato."""
        cells = [(axis, sign, i, j) for i in range(math.floor(ext[0][0] / 4), math.floor(ext[0][1] / 4) + 1)
                 for j in range(math.floor(ext[1][0] / 4), math.floor(ext[1][1] / 4) + 1)]
        nv = v
        for k in range(300):
            if k:
                nv = v + sign * RNG.uniform(0.004, 0.012 * (1 + k / 25))
            b = round(nv * S / 0.001)
            if all(b + d not in self.used.get(c, ()) for c in cells for d in (-2, -1, 0, 1, 2)):
                for c in cells:
                    self.used.setdefault(c, set()).add(b)
                return nv
        return nv

    def box(self, key, x0, x1, y0, y1, z0, z1):
        if key not in self.keys:
            self.keys.append(key)
        idx = self.keys.index(key)
        ex, ey, ez = (x0, x1), (y0, y1), (z0, z1)
        x0, x1 = self._plane(0, -1, x0, (ey, ez)), self._plane(0, 1, x1, (ey, ez))
        y0, y1 = self._plane(1, -1, y0, (ex, ez)), self._plane(1, 1, y1, (ex, ez))
        z0, z1 = self._plane(2, -1, z0, (ex, ey)), self._plane(2, 1, z1, (ex, ey))
        vs = [self.bm.verts.new(((x - self.cx) * S, (y - self.cy) * S, z * S))
              for x, y, z in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                              (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            self.bm.faces.new(tuple(vs[i] for i in q)).material_index = idx


def _ring(n, rmin, rmax):
    """n pontos em anel com angulos espacados: pecas do mesmo grupo nunca se sobrepoem (sem z-fight)."""
    a0 = RNG.uniform(0, math.tau)
    return [((rmin + (rmax - rmin) * RNG.random()) * math.cos(a0 + k * math.tau / n + RNG.uniform(-0.25, 0.25)),
             (rmin + (rmax - rmin) * RNG.random()) * math.sin(a0 + k * math.tau / n + RNG.uniform(-0.25, 0.25)))
            for k in range(n)]


def tufts(c, x, y, z):
    n = RNG.randint(2, 4)
    for k, (dx, dy) in enumerate(_ring(n, 0.45, 1.0)):
        w = RNG.uniform(0.13, 0.17)
        c.box(RNG.choice(("leaf", "leaf", "leaf_d", "leaf_l")), x + dx - w, x + dx + w, y + dy - w, y + dy + w,
              z - 0.3 - 0.11 * k - RNG.uniform(0, 0.05), z + RNG.uniform(0.7, 1.4) + 0.17 * k)


def flowers(c, x, y, z, fam):
    for k, (dx, dy) in enumerate(_ring(RNG.randint(2, 4), 0.75, 1.3)):
        fx, fy, h = x + dx, y + dy, RNG.uniform(0.8, 1.5) + 0.13 * k
        c.box("leaf_d", fx - 0.09, fx + 0.09, fy - 0.09, fy + 0.09, z - 0.3 - 0.07 * k, z + h)  # caule
        hs = RNG.uniform(0.24, 0.3)
        c.box(fam if RNG.random() < 0.8 else "white", fx - hs, fx + hs, fy - hs, fy + hs,
              z + h - 0.12, z + h + 2 * hs - 0.1)  # flor


def bush(c, x, y, z, r):
    c.box("leaf_d", x - r, x + r, y - r * 0.8, y + r * 0.8, z - 0.4, z + r * 0.9)
    for k, (dx, dy) in enumerate(_ring(3, r * 0.45, r * 0.6)):
        s = r * (0.46 + 0.07 * k)
        c.box("leaf" if k != 1 else "leaf_l", x + dx - s, x + dx + s, y + dy - s, y + dy + s,
              z - 0.5 - 0.09 * k, z + r * 0.9 + s * (0.5 + 0.1 * k))
    if RNG.random() < 0.6:
        fam = RNG.choice(FLOWERS)
        fz = z + r * 0.9 + r * 0.46 * 0.5  # sobre o 1o bloco
        dx, dy = _ring(1, r * 0.45, r * 0.6)[0]
        c.box(fam, x + dx - 0.22, x + dx + 0.22, y + dy - 0.22, y + dy + 0.22, fz - 0.25, fz + 0.3)


def pebbles(c, x, y, z):
    for k, (dx, dy) in enumerate(_ring(RNG.randint(1, 3), 0.3, 1.2)):
        s = RNG.uniform(0.35, 0.8)
        c.box(RNG.choice(("rock_1", "rock_2", "rock_3")), x + dx - s, x + dx + s * RNG.uniform(0.8, 1.3),
              y + dy - s, y + dy + s, z - 0.35 - 0.06 * k, z + s * RNG.uniform(0.4, 0.8))


def _probe(sc, dg, x, y):
    """Topo de grama em (x, y) studs: (z_studs, normal) ou None se bloqueado/nao-grama."""
    o = Vector((x * S, y * S, 600.0))
    for _ in range(8):
        hit, loc, nrm, fi, ob, _m = sc.ray_cast(dg, o, Vector((0.0, 0.0, -1.0)))
        if not hit:
            return None
        if ob.display_type in ("WIRE", "BOUNDS") or ob.hide_render:
            o = loc - Vector((0.0, 0.0, 0.01))
            continue
        if not ob.name.startswith(GROUND) or nrm.z < 0.95:
            return None
        me = ob.evaluated_get(dg).data
        mi = me.polygons[fi].material_index if fi < len(me.polygons) else 0
        mat = ob.material_slots[mi].material if mi < len(ob.material_slots) else None
        if mat is None or not mat.name.startswith("M_Barrier_Grass"):
            return None
        return loc.z / S
    return None


def build():
    root = bpy.context.scene.collection
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        col = bpy.data.collections.new(COL_NAME)
        root.children.link(col)
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    RNG.seed(7)
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ground = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(GROUND)]
    pts = [o.matrix_world @ Vector(cn) for o in ground for cn in o.bound_box]
    x0, x1 = min(p.x for p in pts) / S, max(p.x for p in pts) / S
    y0, y1 = min(p.y for p in pts) / S, max(p.y for p in pts) / S
    chunks, stats = {}, {"amostras": 0, "grama": 0, "tufos": 0, "flores": 0, "moitas": 0, "pedras": 0}
    nx, ny = int((x1 - x0) / STEP), int((y1 - y0) / STEP)
    for i in range(nx):
        for j in range(ny):
            x = x0 + (i + 0.5) * STEP + RNG.uniform(-1.6, 1.6)
            y = y0 + (j + 0.5) * STEP + RNG.uniform(-1.6, 1.6)
            u = RNG.random()
            stats["amostras"] += 1
            z = _probe(sc, dg, x, y)
            if z is None:
                continue
            flat = True
            for dx, dy in ((2.4, 0.0), (-2.4, 0.0), (0.0, 2.4), (0.0, -2.4),  # cruz + diagonais (quinas em L)
                           (1.75, 1.75), (-1.75, 1.75), (1.75, -1.75), (-1.75, -1.75)):
                zz = _probe(sc, dg, x + dx, y + dy)
                if zz is None or abs(zz - z) > 0.05:
                    flat = False
                    break
            if not flat:
                continue
            stats["grama"] += 1
            rich = 0.5 + 0.5 * N_RICH(x / 45.0, y / 45.0)
            pb = 0.004 + 0.03 * rich
            pf = 0.02 + 0.12 * max(0.0, N_FLOWER(x / 22.0, y / 22.0))
            pp = 0.006 + 0.02 * (1.0 - rich)
            pt = 0.06 + 0.3 * rich * rich
            key = (math.floor((x - x0) / TILE), math.floor((y - y0) / TILE))
            if key not in chunks:
                cx, cy = x0 + (key[0] + 0.5) * TILE, y0 + (key[1] + 0.5) * TILE
                chunks[key] = Chunk(f"SM_MapV2_Details_{key[0]}_{key[1]}", cx, cy)
            c = chunks[key]
            if u < pb:
                bush(c, x, y, z, RNG.uniform(1.1, 1.7))
                stats["moitas"] += 1
            elif u < pb + pf:
                fam = FLOWERS[int((N_COLOR(x / 30.0, y / 30.0) + 1.0) * 2.499) % len(FLOWERS)]
                flowers(c, x, y, z, fam)
                stats["flores"] += 1
            elif u < pb + pf + pp:
                pebbles(c, x, y, z)
                stats["pedras"] += 1
            elif u < pb + pf + pp + pt:
                tufts(c, x, y, z)
                stats["tufos"] += 1
    out = {}
    for key, c in sorted(chunks.items()):
        if not c.bm.verts:
            c.bm.free()
            continue
        mats = [kit.get_or_create_material("M_LM_" + k, *PAL[k]) for k in c.keys]
        ob = kit.finalize_bmesh_object(col, c.name, c.bm, mats, location=(c.cx * S, c.cy * S, 0.0))
        ob["roblox_can_collide"] = False
        ob["roblox_cast_shadow"] = False
        out[ob.name] = len(ob.data.polygons) * 2
    print(stats)
    return out


RESULT = build()
print(len(RESULT), "MeshParts;", sum(RESULT.values()), "tris; max", max(RESULT.values()) if RESULT else 0)
