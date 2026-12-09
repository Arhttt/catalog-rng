"""Recoloca o Museu (versao pro) no mapa sem mexer nos outros landmarks.

Mesma ancora LM_Museum_MapAnchor (posicao, rotacao 62 graus e altura), mesma fundacao e mesmo caminho: o lote
novo cabe no footprint antigo (-59, 46, -15, 57), entao so os filhos da ancora sao trocados por duplicatas
linkadas do showcase COL_Showcase_Museum. o.copy() preserva PrintSlot das telas e o display wire/hide_render
da colisao do T-Rex. Rode dentro do Blender (MCP) depois de build_all(only={"Museum"}).
"""

import json
import os

import bpy
import mathutils

NM = "Museum"
SRC_ORIGIN = (2431.0, 98.0, -1.5)
FP = (-59.0, 46.0, -15.0, 57.0)
OUT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\fbx\map"


def place_museum():
    anchor = bpy.data.objects[f"LM_{NM}_MapAnchor"]
    col = anchor.users_collection[0]
    old = [o for o in col.objects if o.parent == anchor]
    removed = sorted(o.name for o in old)
    old_meshes = {o.data for o in old if o.type == "MESH"}
    for o in old:
        bpy.data.objects.remove(o, do_unlink=True)
    for me in old_meshes:  # malhas proprias da versao antiga (as novas sao linkadas ao showcase)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    added = []
    for o in sorted(bpy.data.collections[f"COL_Showcase_{NM}"].objects, key=lambda o: o.name):
        if o.type != "MESH" or "Plinth" in o.name or "R6Ref" in o.name:
            continue
        dup = o.copy()
        dup.name = o.name.replace("SM_LM_", "SM_MapV2_LM_")
        col.objects.link(dup)
        dup.parent = anchor
        dup.matrix_parent_inverse.identity()
        dup.location = mathutils.Vector(o.location) - mathutils.Vector(SRC_ORIGIN)
        added.append(dup.name)
    path = os.path.join(OUT, "landmark_placements.json")
    data = json.load(open(path, encoding="utf-8"))
    entry = data["landmarks"][NM]
    entry.update({"objects": added, "lights": "museum_lights.json", "footprint_local": list(FP),
                  "name": "Museu"})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return {"removed": removed, "added": added}


RESULT = place_museum()
print(RESULT)
