"""Integra a loja de dois andares no mapa e exporta (headless).

blender -b mapa_arthur_studs.blend -P scripts/loja2_integrar.py -- MapV3_LM_Loja2_25.fbx v3_loja2_manifest.json
Oculta (nao apaga) a loja antiga COL_Map_V2_LM_Loja, constroi COL_Map_V2_LM_Loja2, salva o .blend e exporta por material.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import loja_2andares as L2  # noqa: E402
import loja_export as E  # noqa: E402

a = sys.argv[sys.argv.index("--") + 1:]
old = bpy.data.collections.get("COL_Map_V2_LM_Loja")
if old:
    old.hide_viewport = True
    old.hide_render = True
objs, _B = L2.build()
bpy.ops.wm.save_mainfile()
E.COL = L2.COL_NAME
print("EXPORTED", E.run(a[0], a[1]), len(objs))
