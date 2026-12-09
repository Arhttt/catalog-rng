"""Posiciona Biblioteca, Museu e Cafe no Mapa V2 (lobby) em volta da praca da fonte.

Nao destroi nada: cria `COL_Map_V2_Landmarks` com copias *linkadas* (mesma malha) dos
landmarks do showcase, uma ancora (Empty) por predio, fundacao de pedra com escadaria
voltada para a fonte e caminhos de pedra ate a praca. Gera `landmark_placements.json`.
Rodar no Blender via runpy (o showcase precisa existir: rode remodel_landmarks.py antes).
"""

import json
import math
import os
import random
import sys

import bmesh
import bpy
import mathutils

KIT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\.agents\skills\stud-world-art-modeling\scripts"
if KIT not in sys.path:
    sys.path.insert(0, KIT)
import stud_pro_kit as kit  # noqa: E402

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import importlib  # noqa: E402

import gravel_paths  # noqa: E402

importlib.reload(gravel_paths)

OUT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\fbx\map"
MAP_COL = "COL_Map_V2_Rounded"
FOUNTAIN = (-1301.0, -213.0)
PLAZA_IN, PLAZA_OUT = 24.8, 31.0  # anel de cascalho em volta do jardim da fonte (~23.6)

# nome: (origem do showcase, ancora XY no mapa, rotacao Z em graus, pegada local x0,x1,y0,y1, centro x da porta)
SPECS = {
    "Library": ((2205.0, 92.0, -1.5), (-1388.0, -372.0), 158.0, (-55, 51, -18, 70), -2.0),
    "Museum": ((2431.0, 98.0, -1.5), (-1482.0, -90.0), 62.0, (-59, 46, -15, 57), -6.0),
    "Cafe": ((2640.0, 107.0, -1.5), (-1130.0, -315.0), -120.0, (-51, 51, -27, 50), 0.0),
}
TREE_RELOCATIONS = {
    "SM_MapV2_MeadowTree_04": (-1225.0, -420.0),  # vacated Cafe site -> open cove left of waterfall
    "SM_MapV2_MeadowTree_12": (-1165.0, -105.0),  # vacated Cafe site -> left-front meadow
    "SM_MapV2_MeadowTree_03": (-1475.0, -245.0),  # vacated Library site -> right meadow above PotionShop
    "SM_MapV2_MeadowTree_14": (-1490.0, -365.0),  # behind Library roof -> clear right-back perimeter
    "SM_MapV2_MeadowTree_01": (-1545.0, -240.0),  # vacated Museum site -> right cliff edge
    "SM_MapV2_MeadowTree_10": (-1225.0, -110.0),  # vacated Museum site -> front-left lawn
}
MARGIN = 2.0  # borda da fundacao alem da pegada
BURY = 0.45  # topo da fundacao fica 0.45 abaixo da origem (base das paredes enterra 0.05)
STEP_D, STEP_H = 1.8, 0.9
RNG = random.Random(7)


def _col(name, parent):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        parent.children.link(c)
    return c


def _terrain():
    return {o.name for o in bpy.data.collections[MAP_COL].all_objects if "Terrain" in o.name}


def _ground(dg, terr, x, y):
    """Altura do terreno (atravessa props/predios ate achar o Terrain)."""
    z = 300.0
    for _ in range(32):
        hit, loc, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, mathutils.Vector((x, y, z)), mathutils.Vector((0, 0, -1)))
        if not hit:
            return None
        if ob.name in terr:
            return loc.z
        z = loc.z - 0.01
    return None


def _mats(keys):
    return [bpy.data.materials["M_LM_" + k] for k in keys]


def _box(bm, m, x0, x1, y0, y1, z0, z1, idx):
    """Caixa local; m = matriz da ancora (rotacao+translacao)."""
    vs = [bm.verts.new(m @ mathutils.Vector((x, y, z))) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)):
        face = bm.faces.new([vs[i] for i in f])
        face.material_index = idx


def _sample(dg, terr, m, x0, x1, y0, y1, n=24):
    zs = []
    for i in range(n + 1):
        for j in range(n + 1):
            p = m @ mathutils.Vector((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, 0))
            z = _ground(dg, terr, p.x, p.y)
            if z is not None:
                zs.append(z)
    return zs


def foundation(col, dg, terr, nm, anchor_xy, rot, fp, door_x):
    x0, x1, y0, y1 = fp[0] - MARGIN, fp[1] + MARGIN, fp[2] - MARGIN, fp[3] + MARGIN
    rm = mathutils.Matrix.Rotation(math.radians(rot), 4, "Z")
    flat = mathutils.Matrix.Translation((anchor_xy[0], anchor_xy[1], 0)) @ rm
    zs = _sample(dg, terr, flat, x0, x1, y0, y1)
    oz = max(zs) + BURY + 0.25  # origem do predio (piso) acima do ponto mais alto
    top, bot = oz - BURY, min(zs) - 1.5
    m = mathutils.Matrix.Translation((anchor_xy[0], anchor_xy[1], oz)) @ rm
    t, b = top - oz, bot - oz
    bm = bmesh.new()
    keys = ["stone_m", "stone_d", "stone_l"]
    _box(bm, m, x0, x1, y0, y1, b, t, 0)  # macico
    # rodape saliente (abaixo do topo, nao coplanar com o piso)
    for a0, a1, c0, c1 in ((x0 - 0.4, x1 + 0.4, y0 - 0.4, y0 + 0.6), (x0 - 0.4, x1 + 0.4, y1 - 0.6, y1 + 0.4),
                           (x0 - 0.4, x0 + 0.6, y0 + 0.62, y1 - 0.62), (x1 - 0.6, x1 + 0.4, y0 + 0.62, y1 - 0.62)):
        _box(bm, m, a0, a1, c0, c1, t - 0.85, t - 0.25, 1)
    # pilastras de canto
    for cx in (x0, x1):
        for cy in (y0, y1):
            _box(bm, m, cx - 1.1, cx + 1.1, cy - 1.1, cy + 1.1, b + 0.3, t - 0.9, 1)
    # escadaria frontal (-y local) ate o chao em frente a porta
    sw = min(40.0, (x1 - x0) - 8.0)
    front = [_ground(dg, terr, *(flat @ mathutils.Vector((door_x + u, y0 - 3.0, 0))).xy) for u in (-sw / 2, 0, sw / 2)]
    g = min(z for z in front if z is not None)
    n = max(1, math.ceil((top - g) / STEP_H))
    h = (top - g) / (n + 0.25)
    for k in range(1, n + 1):
        _box(bm, m, door_x - sw / 2 - k * 0.6, door_x + sw / 2 + k * 0.6, y0 - k * STEP_D, y0 - (k - 1) * STEP_D + 0.3,
             g - oz - 1.0 - 0.013 * k, t - k * h, 2 if k % 2 else 0)
    ob = kit.finalize_bmesh_object(col, f"SM_MapV2_{nm}_Foundation", bm, _mats(keys))
    foot = m @ mathutils.Vector((door_x, y0 - n * STEP_D - 1.0, 0))
    return oz, (foot.x, foot.y), n


def gravel(root, dg, terr, feet):
    """Praca + caminhos de cascalho organico (ver gravel_paths.py)."""
    gp = gravel_paths
    plaza = gp.plaza_cells(FOUNTAIN, PLAZA_IN, PLAZA_OUT, seed=31)
    owned = set(plaza)
    per = {}
    for k, (nm, (col, foot)) in enumerate(feet.items()):
        dx, dy = FOUNTAIN[0] - foot[0], FOUNTAIN[1] - foot[1]
        d = math.hypot(dx, dy)
        end = (FOUNTAIN[0] - dx / d * (PLAZA_IN + 3.0), FOUNTAIN[1] - dy / d * (PLAZA_IN + 3.0))
        cells = gp.path_cells(foot, end, seed=41 + k * 17, owned=owned)
        owned |= cells
        per[nm] = (col, cells, 41 + k * 17)
    ground = lambda x, y: _ground(dg, terr, x, y)  # noqa: E731
    gp.build(_col("COL_Map_V2_LM_Plaza", root), kit, "SM_MapV2_FountainPlaza", plaza, ground, owned, 31)
    for nm, (col, cells, seed) in per.items():
        gp.build(col, kit, f"SM_MapV2_{nm}_Path", cells, ground, owned, seed)


def relocate_trees(dg, terr):
    moved = {}
    for name, (tx, ty) in TREE_RELOCATIONS.items():
        ob = bpy.data.objects.get(name)
        if ob is None:
            continue
        z = _ground(dg, terr, tx, ty)
        if z is None:
            continue
        ob.location = (tx, ty, round(z - 0.3, 3))
        moved[name] = [round(tx, 1), round(ty, 1), round(z - 0.3, 3)]
    bpy.context.view_layer.update()
    return moved


def place():
    mapc = bpy.data.collections[MAP_COL]
    root = _col("COL_Map_V2_Landmarks", mapc)
    for o in list(root.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    dg = bpy.context.evaluated_depsgraph_get()
    terr = _terrain()
    moved_trees = relocate_trees(dg, terr)
    out = {"plaza": "SM_MapV2_FountainPlaza", "axes": "Blender (Z up, 1 un = 1 stud)", "relocated_trees": moved_trees, "landmarks": {}}
    feet = {}
    for nm, (src_origin, axy, rot, fp, door_x) in SPECS.items():
        col = _col(f"COL_Map_V2_LM_{nm}", root)
        oz, foot, nsteps = foundation(col, dg, terr, nm, axy, rot, fp, door_x)
        anchor = bpy.data.objects.new(f"LM_{nm}_MapAnchor", None)
        anchor.empty_display_type = "ARROWS"
        anchor.empty_display_size = 6
        anchor.location = (axy[0], axy[1], oz)
        anchor.rotation_euler = (0, 0, math.radians(rot))
        col.objects.link(anchor)
        meshes = []
        for o in bpy.data.collections[f"COL_Showcase_{nm}"].objects:
            if "Plinth" in o.name or "R6Ref" in o.name:
                continue
            dup = o.copy()  # malha compartilhada (linked duplicate)
            dup.name = o.name.replace("SM_LM_", "SM_MapV2_LM_")
            for k, v in o.items():
                dup[k] = v
            col.objects.link(dup)
            dup.parent = anchor
            dup.matrix_parent_inverse.identity()
            dup.location = mathutils.Vector(o.location) - mathutils.Vector(src_origin)
            meshes.append(dup.name)
        feet[nm] = (col, foot)
        out["landmarks"][nm] = {
            "anchor_position": [round(axy[0], 3), round(axy[1], 3), round(oz, 3)],
            "rotation_z_deg": rot,
            "showcase_origin": list(src_origin),
            "objects": meshes,
            "foundation": f"SM_MapV2_{nm}_Foundation",
            "path": f"SM_MapV2_{nm}_Path",
            "steps": nsteps,
        }
    gravel(root, dg, terr, feet)
    with open(os.path.join(OUT, "landmark_placements.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    return out


RESULT = place()
print(json.dumps(RESULT["landmarks"], indent=1))
