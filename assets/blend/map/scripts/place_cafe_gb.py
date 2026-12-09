"""Recoloca o Cafe Grao & Brasa no mapa sem mexer nos outros landmarks.

Reaproveita a ancora LM_Cafe_MapAnchor (mesma posicao, rotacao e altura), troca os filhos antigos por
duplicatas linkadas do showcase novo e refaz a fundacao no tamanho do lote novo (mesma frente e mesma
escadaria, entao o caminho de cascalho continua encaixando). Rode dentro do Blender (MCP).
"""

import json
import math
import os

import bpy
import mathutils

_HERE = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\blend\map\scripts"
_src = open(os.path.join(_HERE, "place_landmarks.py"), encoding="utf-8").read()
_src = _src.replace("RESULT = place()", "RESULT = {\"landmarks\": {}}")
PL = {"__file__": os.path.join(_HERE, "place_landmarks.py"), "__name__": "place_landmarks_lib"}
exec(compile(_src, PL["__file__"], "exec"), PL)

NM = "Cafe"
SRC_ORIGIN = (2640.0, 107.0, -1.5)
K = 1.75  # crescimento do cafe (CAFE_S 1.925 / 1.1), centrado na mesma ancora
FP = (-33.0 * K, 33.0 * K, -27.0 * K, 38.0 * K)  # lote 40x32 + calcada, escalado junto com o predio
DOOR_X = 0.0


def foundation_fixed(col, dg, terr, anchor):
    """Igual a place_landmarks.foundation, mas com a altura da ancora existente (nao reamostra o topo)."""
    kit, mats, box, ground = PL["kit"], PL["_mats"], PL["_box"], PL["_ground"]
    margin, bury, step_h, step_d = PL["MARGIN"], PL["BURY"], PL["STEP_H"], PL["STEP_D"]
    x0, x1, y0, y1 = FP[0] - margin, FP[1] + margin, FP[2] - margin, FP[3] + margin
    rm = mathutils.Matrix.Rotation(anchor.rotation_euler.z, 4, "Z")
    flat = mathutils.Matrix.Translation((anchor.location.x, anchor.location.y, 0)) @ rm
    zs = PL["_sample"](dg, terr, flat, x0, x1, y0, y1)
    oz = anchor.location.z
    top, bot = oz - bury, min(zs) - 1.5
    m = mathutils.Matrix.Translation((anchor.location.x, anchor.location.y, oz)) @ rm
    t, b = top - oz, bot - oz
    import bmesh
    bm = bmesh.new()
    box(bm, m, x0, x1, y0, y1, b, t, 0)
    for a0, a1, c0, c1 in ((x0 - 0.4, x1 + 0.4, y0 - 0.4, y0 + 0.6), (x0 - 0.4, x1 + 0.4, y1 - 0.6, y1 + 0.4),
                           (x0 - 0.4, x0 + 0.6, y0 + 0.62, y1 - 0.62), (x1 - 0.6, x1 + 0.4, y0 + 0.62, y1 - 0.62)):
        box(bm, m, a0, a1, c0, c1, t - 0.85, t - 0.25, 1)
    for cx in (x0, x1):
        for cy in (y0, y1):
            box(bm, m, cx - 1.1, cx + 1.1, cy - 1.1, cy + 1.1, b + 0.3, t - 0.9, 1)
    sw = min(40.0, (x1 - x0) - 8.0)
    front = [ground(dg, terr, *(flat @ mathutils.Vector((DOOR_X + u, y0 - 3.0, 0))).xy) for u in (-sw / 2, 0, sw / 2)]
    g = min(z for z in front if z is not None)
    n = max(1, math.ceil((top - g) / step_h))
    h = (top - g) / (n + 0.25)
    for k in range(1, n + 1):
        box(bm, m, DOOR_X - sw / 2 - k * 0.6, DOOR_X + sw / 2 + k * 0.6, y0 - k * step_d, y0 - (k - 1) * step_d + 0.3,
            g - oz - 1.0 - 0.013 * k, t - k * h, 2 if k % 2 else 0)
    kit.finalize_bmesh_object(col, f"SM_MapV2_{NM}_Foundation", bm, mats(["stone_m", "stone_d", "stone_l"]))
    return n


def place_cafe():
    anchor = bpy.data.objects[f"LM_{NM}_MapAnchor"]
    col = anchor.users_collection[0]
    old = [o for o in col.objects if o.parent == anchor or o.name == f"SM_MapV2_{NM}_Foundation"]
    removed = sorted(o.name for o in old)
    for o in old:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    nsteps = foundation_fixed(col, dg, PL["_terrain"](), anchor)
    meshes = []
    for o in sorted(bpy.data.collections[f"COL_Showcase_{NM}"].objects, key=lambda o: o.name):
        if o.type != "MESH" or "Plinth" in o.name or "R6Ref" in o.name:
            continue
        dup = o.copy()
        dup.name = o.name.replace("SM_LM_", "SM_MapV2_LM_")
        col.objects.link(dup)
        dup.parent = anchor
        dup.matrix_parent_inverse.identity()
        dup.location = mathutils.Vector(o.location) - mathutils.Vector(SRC_ORIGIN)
        meshes.append(dup.name)
    path = os.path.join(PL["OUT"], "landmark_placements.json")
    data = json.load(open(path, encoding="utf-8"))
    entry = data["landmarks"][NM]
    entry.update({"objects": meshes, "steps": nsteps, "lights": "cafe_lights.json",
                  "footprint_local": list(FP), "name": "Cafe"})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return {"removed": removed, "added": meshes, "steps": nsteps}


RESULT = place_cafe()
print(RESULT)
