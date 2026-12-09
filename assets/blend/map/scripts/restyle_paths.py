"""Troca o visual dos caminhos ja colocados (cascalho -> calcamento irregular) sem refazer o mapa.

Le as celulas e alturas de cada caminho existente (topo dos blocos de cascalho), apaga o objeto e
regera com gravel_paths.build (estilo novo de pedras). O traçado fica igual; so o caminho do Cafe e
refeito ate o pe da escadaria nova (o predio cresceu 1.75x e a escadaria avancou).
Rode dentro do Blender (MCP), depois de place_cafe_gb.py.
"""

import importlib
import math
import os
import sys

import bpy
import mathutils

_HERE = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\blend\map\scripts"
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import gravel_paths as gp  # noqa: E402

importlib.reload(gp)

_src = open(os.path.join(_HERE, "place_landmarks.py"), encoding="utf-8").read()
_src = _src.replace("RESULT = place()", "RESULT = {\"landmarks\": {}}")
PL = {"__file__": os.path.join(_HERE, "place_landmarks.py"), "__name__": "place_landmarks_lib"}
exec(compile(_src, PL["__file__"], "exec"), PL)

# nome -> semente de grama/pedrinhas (a paginacao das pedras usa a semente tambem)
TARGETS = {"SM_MapV2_FountainPlaza": 31, "SM_MapV2_Library_Path": 41, "SM_MapV2_Museum_Path": 58,
           "SM_MapV2_Cafe_Path": 75, "SM_MapV2_Mine_Apron": 97, "SM_MapV2_Mine_Path": 98}
TUFT = {"SM_MapV2_Mine_Apron": 0.16}  # pedra + rejunte dobram os tris: patio da mina fica abaixo de 20k
OLD = ("M_LM_gravel_tan", "M_LM_gravel_l", "M_LM_gravel_grey", "M_LM_gravel_dk", "M_LM_gravel_moss")


def read_cells(ob):
    """(i, j) -> altura do chao, a partir do topo de cada bloco de cascalho (top = z + 0.12 + 0.006 v)."""
    mw = ob.matrix_world
    names = [m.name if m else "" for m in ob.data.materials]
    out = {}
    for f in ob.data.polygons:
        if names[f.material_index] not in OLD and not names[f.material_index].startswith("M_LM_paver"):
            continue
        n = mw.to_3x3() @ f.normal
        if n.z < 0.99:
            continue
        xs = [(mw @ ob.data.vertices[k].co) for k in f.vertices]
        w = max(p.x for p in xs) - min(p.x for p in xs)
        if not 1.85 < w < 2.2:
            continue
        c = mw @ f.center
        i, j = math.floor(c.x / gp.CELL), math.floor(c.y / gp.CELL)
        v = (i % 3) * 3 + j % 3
        z = c.z - 0.12 - 0.006 * v
        out[(i, j)] = min(out.get((i, j), 1e9), z)
    return out


def cafe_cells(owned):
    """Caminho novo do Cafe: do pe da escadaria (fundacao atual) ate a borda da praca."""
    pc = {"__file__": os.path.join(_HERE, "place_cafe_gb.py"), "__name__": "place_cafe_lib"}
    src = open(pc["__file__"], encoding="utf-8").read().replace("RESULT = place_cafe()", "RESULT = {}")
    exec(compile(src, pc["__file__"], "exec"), pc)
    anchor = bpy.data.objects["LM_Cafe_MapAnchor"]
    rm = mathutils.Matrix.Rotation(anchor.rotation_euler.z, 4, "Z")
    m = mathutils.Matrix.Translation((anchor.location.x, anchor.location.y, 0)) @ rm
    import json
    data = json.load(open(os.path.join(PL["OUT"], "landmark_placements.json"), encoding="utf-8"))
    n = data["landmarks"]["Cafe"]["steps"]
    y0 = pc["FP"][2] - PL["MARGIN"]
    foot = m @ mathutils.Vector((pc["DOOR_X"], y0 - n * PL["STEP_D"] - 1.0, 0))
    fx, fy = PL["FOUNTAIN"][0], PL["FOUNTAIN"][1]
    dx, dy = fx - foot.x, fy - foot.y
    d = math.hypot(dx, dy)
    end = (fx - dx / d * (PL["PLAZA_IN"] + 3.0), fy - dy / d * (PL["PLAZA_IN"] + 3.0))
    return gp.path_cells((foot.x, foot.y), end, seed=75, owned=owned)


def restyle():
    obs = {nm: bpy.data.objects.get(nm) for nm in TARGETS}
    cells = {nm: read_cells(ob) for nm, ob in obs.items() if ob is not None}
    cols = {nm: ob.users_collection[0] for nm, ob in obs.items() if ob is not None}
    for ob in obs.values():
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    terr = PL["_terrain"]()
    others = set().union(*(set(c) for nm, c in cells.items() if nm != "SM_MapV2_Cafe_Path"))
    new_cafe = cafe_cells(others)
    zc = {}
    for c in new_cafe:
        g = PL["_ground"](dg, terr, *gp.centre(*c))
        if g is not None:
            zc[c] = g
    cells["SM_MapV2_Cafe_Path"] = zc
    allc = set().union(*(set(c) for c in cells.values()))
    out = {}
    for nm, zs in cells.items():
        ob = gp.build(cols[nm], PL["kit"], nm, set(zs), lambda x, y, zs=zs: zs.get(
            (math.floor(x / gp.CELL), math.floor(y / gp.CELL))), allc, TARGETS[nm], tuft=TUFT.get(nm, 0.22))
        if ob is not None:
            out[nm] = (len(zs), sum(len(p.vertices) - 2 for p in ob.data.polygons))
    return out


RESULT = restyle()
print(RESULT)
