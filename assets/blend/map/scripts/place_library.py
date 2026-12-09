"""Recoloca a Biblioteca (versao pro) no mapa sem mexer nos outros landmarks.

Mesma ancora LM_Library_MapAnchor (posicao, rotacao 158 graus e altura), mesma fundacao e mesmo caminho: o lote
novo e o mesmo do antigo (-55, 51, -18, 70), entao so os filhos da ancora sao trocados por duplicatas linkadas do
showcase COL_Showcase_Library. o.copy() preserva o PrintSlot do retrato do dono. Rode dentro do Blender (MCP)
depois de build_all(only={"Library"}).
"""

import json
import os

import bpy
import mathutils

NM = "Library"
SRC_ORIGIN = (2205.0, 92.0, -1.5)
FP = (-55.0, 51.0, -18.0, 70.0)
OUT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\fbx\map"


def place_library():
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
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    entry = data["landmarks"][NM]
    entry.update({"objects": added, "lights": "library_lights.json", "og_items": "library_og_items.json",
                  "footprint_local": list(FP), "name": "Biblioteca"})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    write_manifest(added)
    return {"removed": removed, "added": added}


# subpastas do Model "Biblioteca" no Studio + colisao por malha (livros, luzes e miudezas sem colisao)
FOLDERS = [("Interior_Estantes_Livros", "Interior/Estantes"), ("Interior_Estantes", "Interior/Estantes"),
           ("Interior_Leitura", "Interior/Leitura"), ("Interior_Balcao", "Interior/Balcao"),
           ("Interior_Decoracao", "Interior/Decoracao"), ("Interior_Piso", "Interior"),
           ("Interior_Paredes", "Interior"), ("Interior_Mezanino", "Interior"), ("Interior_Colecao", "Interior"),
           ("Iluminacao", "Iluminacao"), ("Telhado", "Telhado"), ("Fachada", "Fachada"), ("Estrutura", "Estrutura"),
           ("Entorno", "Entorno"), ("OwnerPortrait", "Interior/Decoracao")]
NO_COLLIDE = ("Livros", "Iluminacao", "OwnerPortrait", "Telhado_Telhas")
BOX = ("Estrutura", "Telhado", "Interior_Piso")


def write_manifest(names):
    items = []
    for n in names:
        key = n.replace("SM_MapV2_LM_Library_", "")
        folder = next((f for pre, f in FOLDERS if key.startswith(pre)), "Estrutura")
        collide = not any(t in key for t in NO_COLLIDE)
        fid = "Box" if key.startswith(BOX) and "Telhas" not in key else ("Hull" if collide else "Box")
        items.append({"mesh": n, "folder": folder, "anchored": True, "can_collide": collide,
                      "can_query": collide, "collision_fidelity": fid})
    man = {"model": "Biblioteca", "anchor": f"LM_{NM}_MapAnchor", "backup": "mapa_arthur_studs_pre_library.blend",
           "parts": items}
    with open(os.path.join(OUT, "library_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(man, f, indent=2, ensure_ascii=False)


RESULT = place_library()
print(RESULT)
