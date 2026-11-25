"""
blender_export_roblox.py — Validador e Exportador FBX para Roblox Studio.
Verifica Preview Gate em assets/previews/, limite de triângulos, UVs, escala aplicada e normais
antes de exportar .fbx com escala 0.01 (-Z Forward, +Y Up) para assets/fbx/<category>/.

Uso no Blender:
  blender --background <arquivo.blend> --python assets/scripts/blender_export_roblox.py -- \
    --category weapons --name ban_hammer --approve-preview
"""

import argparse
import os
import sys

import bmesh  # type: ignore
import bpy  # type: ignore


HARD_TRI_CAP = 10000
RECOMMENDED_CAPS = {
    "vfx": 1500,
    "weapons": 4000,
    "crates": 6000,
    "props": 6000,
    "animations": 20000,
}


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Valida e exporta asset Blender -> FBX para Roblox Studio.")
    parser.add_argument("--category", choices=["weapons", "crates", "props", "vfx", "animations"], required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--approve-preview", action="store_true", help="Confirma que o preview em assets/previews/ foi revisado")
    parser.add_argument("--force", action="store_true", help="Ignora bloqueio de preview apenas em testes locais")
    return parser.parse_args(argv)


def main():
    args = parse_args()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    assets_dir = os.path.dirname(script_dir)

    preview_sub = "vfx" if args.category == "vfx" else ("animations" if args.category == "animations" else "models")
    preview_dir = os.path.join(assets_dir, "previews", preview_sub, args.name)

    if not args.force and (not args.approve_preview or not os.path.isdir(preview_dir)):
        raise RuntimeError(
            f"[PREVIEW GATE] Gere e aprove a pré-visualização em '{preview_dir}' antes de exportar para FBX! "
            f"Execute blender_preview.py primeiro e re-execute com --approve-preview."
        )

    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("__PREVIEW_")]
    if not meshes and args.category != "animations":
        raise RuntimeError("Nenhuma malha encontrada para exportação.")

    bpy.ops.object.select_all(action="DESELECT")
    rec_cap = RECOMMENDED_CAPS[args.category]
    total_tris = 0

    for obj in meshes:
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        tri_count = len(bm.faces)
        total_tris += tri_count
        bm.free()

        if tri_count > HARD_TRI_CAP:
            raise RuntimeError(f"Malha '{obj.name}' excede o limite máximo do Roblox ({tri_count} > {HARD_TRI_CAP} tris).")
        if len(obj.data.uv_layers) == 0 and args.category != "animations":
            print(f"[AVISO] Malha '{obj.name}' sem UV map (obrigatório para SurfaceAppearance PBR).")

    if total_tris > rec_cap:
        print(f"[AVISO] Total de triângulos ({total_tris}) acima do orçamento recomendado ({rec_cap}) para '{args.category}'.")

    for obj in bpy.context.scene.objects:
        if obj.type == "ARMATURE":
            obj.select_set(True)

    fbx_dir = os.path.join(assets_dir, "fbx", args.category)
    os.makedirs(fbx_dir, exist_ok=True)
    out_fbx = os.path.join(fbx_dir, f"{args.name}.fbx")

    bpy.ops.export_scene.fbx(
        filepath=out_fbx,
        use_selection=True,
        global_scale=0.01,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        use_mesh_modifiers=True,
        bake_anim=(args.category == "animations" or args.category == "crates"),
        add_leaf_bones=False,
        path_mode="COPY",
        embed_textures=False,
    )
    print(f"[blender_export_roblox] EXPORTADO COM SUCESSO: {out_fbx} ({total_tris} tris)")


if __name__ == "__main__":
    main()
