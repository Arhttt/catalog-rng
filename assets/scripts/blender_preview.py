"""
blender_preview.py — Sistema automático de Staging / Pré-visualização (Etapa 5).
Gera renders multi-ângulo + boneco R15 de escala + Wireframe + Face Orientation (normais)
+ relatório JSON de QA para modelos 3D, ou sequência animada em fundo escuro neutro para VFX/Animações.

Uso no Blender:
  blender --background <arquivo.blend> --python assets/scripts/blender_preview.py -- \
    --mode model --name ban_hammer [--frames 12] [--turntable] [--engine auto]
"""

import argparse
import json
import math
import os
import subprocess
import sys

import bmesh  # type: ignore
import bpy  # type: ignore
from mathutils import Vector  # type: ignore

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False


TRI_LIMITS = {
    "vfx": 1500,
    "weapon": 4000,
    "prop": 6000,
    "hard_cap": 10000,
}


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Renderiza preview de staging no Blender para Roblox Studio.")
    parser.add_argument("--mode", choices=["model", "vfx", "anim"], default="model")
    parser.add_argument("--name", required=True, help="Nome do asset (ex: ban_hammer)")
    parser.add_argument("--frames", type=int, default=8, help="Quantidade de frames em modos vfx/anim")
    parser.add_argument("--turntable", action="store_true", help="Gera também sequência/MP4 turntable 360")
    parser.add_argument("--budget", choices=["vfx", "weapon", "prop"], default="weapon")
    parser.add_argument("--engine", choices=["auto", "eevee", "cycles"], default="auto")
    parser.add_argument("--out-root", default=None, help="Diretório raiz de saída (padrão: assets/previews)")
    return parser.parse_args(argv)


def enable_nodes_safe(datablock):
    if getattr(datablock, "node_tree", None) is None and hasattr(datablock, "use_nodes"):
        try:
            datablock.use_nodes = True
        except Exception:
            pass


def export_preview_glb(out_dir: str) -> str:
    """Exporta o asset limpo (meshes, empties/attachments e armatures) em preview.glb para o Viewport 3D."""
    glb_path = os.path.join(out_dir, "preview.glb")
    selected_any = None
    for obj in bpy.context.scene.objects:
        keep = (not obj.name.startswith("__PREVIEW_")) and (obj.type in {"MESH", "EMPTY", "ARMATURE"})
        obj.select_set(keep)
        if keep and selected_any is None:
            selected_any = obj

    if selected_any is not None and bpy.context.view_layer:
        bpy.context.view_layer.objects.active = selected_any

    try:
        bpy.ops.export_scene.gltf(
            filepath=glb_path,
            export_format="GLB",
            use_selection=True,
            export_yup=True,
            export_materials="EXPORT",
            export_animations=True,
            export_animation_mode="ACTIONS",
        )
    except TypeError:
        bpy.ops.export_scene.gltf(
            filepath=glb_path,
            export_format="GLB",
            use_selection=True,
            export_yup=True,
            export_materials="EXPORT",
            export_animations=True,
        )
    print(f"[blender_preview] GLB: {glb_path}")
    return glb_path


def update_preview_catalog(previews_root: str):
    """Atualiza assets/previews/catalog.json com todos os previews disponíveis para o Viewport Web."""
    entries = []
    mode_map = [("models", "model"), ("vfx", "vfx"), ("animations", "anim")]
    for mode_dir, mode_key in mode_map:
        full_mode_dir = os.path.join(previews_root, mode_dir)
        if not os.path.isdir(full_mode_dir):
            continue
        for asset_name in sorted(os.listdir(full_mode_dir)):
            asset_dir = os.path.join(full_mode_dir, asset_name)
            if not os.path.isdir(asset_dir):
                continue
            has_glb = os.path.exists(os.path.join(asset_dir, "preview.glb"))
            has_manifest = os.path.exists(os.path.join(asset_dir, "manifest.json"))
            if not (has_glb or has_manifest):
                continue
            sheet_name = f"{asset_name}_review_sheet.png" if mode_key == "model" else f"{asset_name}_{mode_key}_sheet.png"
            has_sheet = os.path.exists(os.path.join(asset_dir, sheet_name))
            has_qa = os.path.exists(os.path.join(asset_dir, "qa_report.json"))
            entries.append({
                "id": f"{mode_key}/{asset_name}",
                "name": asset_name,
                "mode": mode_key,
                "glb": f"/{mode_dir}/{asset_name}/preview.glb" if has_glb else None,
                "qa": f"/{mode_dir}/{asset_name}/qa_report.json" if has_qa else None,
                "sheet": f"/{mode_dir}/{asset_name}/{sheet_name}" if has_sheet else None,
            })
    catalog_path = os.path.join(previews_root, "catalog.json")
    with open(catalog_path, "w", encoding="utf-8") as f:
        json.dump({"assets": entries}, f, indent=2)
    print(f"[blender_preview] CATALOG: {catalog_path} ({len(entries)} item(s))")


def ensure_output_dir(mode: str, name: str, out_root: str | None) -> str:
    sub = {"model": "models", "vfx": "vfx", "anim": "animations"}[mode]
    if out_root is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        assets_dir = os.path.dirname(script_dir)
        out_root = os.path.join(assets_dir, "previews")
    target = os.path.join(out_root, sub, name)
    os.makedirs(target, exist_ok=True)
    return target


def collect_mesh_objects():
    return [obj for obj in bpy.context.scene.objects if obj.type == "MESH" and not obj.name.startswith("__PREVIEW_")]


def analyze_geometry(mesh_objects, budget_key: str) -> dict:
    total_tris = 0
    non_manifold_edges = 0
    missing_uv = []
    unapplied_scale = []
    pbr_textures = []
    min_pt = Vector((1e9, 1e9, 1e9))
    max_pt = Vector((-1e9, -1e9, -1e9))

    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objects:
        if (abs(obj.scale.x - 1.0) > 0.01) or (abs(obj.scale.y - 1.0) > 0.01) or (abs(obj.scale.z - 1.0) > 0.01):
            unapplied_scale.append(obj.name)

        eval_obj = obj.evaluated_get(depsgraph)
        me = eval_obj.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        total_tris += len(bm.faces)
        for edge in bm.edges:
            if not edge.is_manifold:
                non_manifold_edges += 1
        bm.free()

        if len(obj.data.uv_layers) == 0:
            missing_uv.append(obj.name)

        for corner in obj.bound_box:
            wp = obj.matrix_world @ Vector(corner)
            min_pt.x = min(min_pt.x, wp.x)
            min_pt.y = min(min_pt.y, wp.y)
            min_pt.z = min(min_pt.z, wp.z)
            max_pt.x = max(max_pt.x, wp.x)
            max_pt.y = max(max_pt.y, wp.y)
            max_pt.z = max(max_pt.z, wp.z)

        for slot in obj.material_slots:
            if slot.material and slot.material.node_tree:
                for node in slot.material.node_tree.nodes:
                    if node.type == "TEX_IMAGE" and node.image:
                        pbr_textures.append(node.image.name)
        eval_obj.to_mesh_clear()

    dims = max_pt - min_pt if mesh_objects else Vector((0, 0, 0))
    budget = TRI_LIMITS.get(budget_key, 4000)
    return {
        "mesh_count": len(mesh_objects),
        "total_triangles": total_tris,
        "recommended_budget": budget,
        "hard_cap": TRI_LIMITS["hard_cap"],
        "budget_ok": total_tris <= budget,
        "hard_cap_ok": total_tris <= TRI_LIMITS["hard_cap"],
        "non_manifold_edges": non_manifold_edges,
        "missing_uv_meshes": missing_uv,
        "unapplied_scale_meshes": unapplied_scale,
        "pbr_textures_detected": sorted(set(pbr_textures)),
        "bounds_size_blender_units": [round(dims.x, 3), round(dims.y, 3), round(dims.z, 3)],
        "bounds_center": [round((min_pt.x + max_pt.x) * 0.5, 3), round((min_pt.y + max_pt.y) * 0.5, 3), round((min_pt.z + max_pt.z) * 0.5, 3)],
        "bounds_min": [round(min_pt.x, 3), round(min_pt.y, 3), round(min_pt.z, 3)],
        "bounds_max": [round(max_pt.x, 3), round(max_pt.y, 3), round(max_pt.z, 3)],
    }


def spawn_r15_reference(offset_x: float, base_z: float) -> list:
    """Cria um manequim R15 simplificado (5.0 unidades/studs de altura) para validar escala."""
    parts = [
        ("Torso", (0, 0, base_z + 3.0), (1.0, 0.5, 1.0)),
        ("Head", (0, 0, base_z + 4.45), (0.62, 0.62, 0.62)),
        ("LegL", (-0.52, 0, base_z + 1.0), (0.45, 0.45, 1.0)),
        ("LegR", (0.52, 0, base_z + 1.0), (0.45, 0.45, 1.0)),
        ("ArmL", (-1.52, 0, base_z + 3.0), (0.45, 0.45, 1.0)),
        ("ArmR", (1.52, 0, base_z + 3.0), (0.45, 0.45, 1.0)),
    ]
    mat = bpy.data.materials.new("__PREVIEW_R15_Mat")
    enable_nodes_safe(mat)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.28, 0.62, 0.95, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.55

    created = []
    for suffix, loc, scale in parts:
        bpy.ops.mesh.primitive_cube_add(size=2.0, location=(loc[0] + offset_x, loc[1], loc[2]))
        obj = bpy.context.active_object
        obj.name = f"__PREVIEW_R15_{suffix}"
        obj.scale = (scale[0] * 0.5, scale[1] * 0.5, scale[2])
        obj.data.materials.append(mat)
        created.append(obj)
    return created


def spawn_studio_floor(base_z: float):
    bpy.ops.mesh.primitive_plane_add(size=60.0, location=(0.0, 0.0, base_z - 0.005))
    floor = bpy.context.active_object
    floor.name = "__PREVIEW_Floor"
    mat = bpy.data.materials.new("__PREVIEW_Floor_Mat")
    enable_nodes_safe(mat)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.045, 0.052, 0.075, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.88
    floor.data.materials.append(mat)
    return floor


def setup_studio_scene(dark_bg: bool, engine_choice: str = "auto"):
    scene = bpy.context.scene
    enum_ids = [item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    if engine_choice == "cycles":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = 24
    else:
        if "BLENDER_EEVEE_NEXT" in enum_ids:
            scene.render.engine = "BLENDER_EEVEE_NEXT"
        elif "BLENDER_EEVEE" in enum_ids:
            scene.render.engine = "BLENDER_EEVEE"
        else:
            scene.render.engine = "CYCLES"
            scene.cycles.device = "CPU"
            scene.cycles.samples = 24

    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    if not scene.world:
        scene.world = bpy.data.worlds.new("__PREVIEW_World")
    enable_nodes_safe(scene.world)
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.03, 0.035, 0.06, 1.0) if dark_bg else (0.08, 0.095, 0.14, 1.0)
        bg.inputs[1].default_value = 1.0

    # Iluminação 3 pontos
    lights = [
        ("__PREVIEW_Key", "AREA", (6, -7, 9), 520.0, (1.0, 0.96, 0.9)),
        ("__PREVIEW_Fill", "AREA", (-7, -5, 5), 240.0, (0.72, 0.84, 1.0)),
        ("__PREVIEW_Rim", "AREA", (0, 7, 7), 340.0, (0.88, 0.94, 1.0)),
    ]
    created = []
    for name, ltype, loc, energy, col in lights:
        ldata = bpy.data.lights.new(name=name, type=ltype)
        ldata.energy = energy
        ldata.color = col
        if hasattr(ldata, "size"):
            ldata.size = 4.0
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.location = loc
        direction = Vector((0.0, 0.0, 2.5)) - Vector(loc)
        lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(lobj)
        created.append(lobj)

    cam_data = bpy.data.cameras.new("__PREVIEW_Cam")
    cam_data.lens = 45
    cam_obj = bpy.data.objects.new("__PREVIEW_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    return cam_obj, created


def render_still_safe(scene, filepath: str):
    scene.render.filepath = filepath
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError as err:
        if scene.render.engine != "CYCLES":
            print(f"[blender_preview] EEVEE headless fallback -> CYCLES CPU ({err})")
            scene.render.engine = "CYCLES"
            scene.cycles.device = "CPU"
            scene.cycles.samples = 24
            bpy.ops.render.render(write_still=True)
        else:
            raise


def aim_camera(cam_obj, target: Vector, cam_pos: Vector):
    cam_obj.location = cam_pos
    direction = target - cam_pos
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def build_contact_sheet(images_with_labels: list[tuple[str, str]], out_path: str):
    if not HAS_PIL or not images_with_labels:
        return False
    cols = 3
    rows = math.ceil(len(images_with_labels) / cols)
    cell = 512
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (18, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, (label, img_path) in enumerate(images_with_labels):
        if not os.path.exists(img_path):
            continue
        im = Image.open(img_path).convert("RGBA")
        im.thumbnail((cell - 16, cell - 40), Image.Resampling.LANCZOS)
        c, r = idx % cols, idx // cols
        px = c * cell + (cell - im.width) // 2
        py = r * cell + (cell - 28 - im.height) // 2
        sheet.alpha_composite(im, (px, py))
        draw.text((c * cell + 14, r * cell + cell - 26), label, fill=(235, 240, 255, 255))
    sheet.save(out_path, "PNG")
    return True


def create_emission_material(name: str, rgba: tuple[float, float, float, float], strength: float = 1.0):
    mat = bpy.data.materials.new(name)
    enable_nodes_safe(mat)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = rgba
    emit.inputs["Strength"].default_value = strength
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def create_face_orientation_material():
    mat = bpy.data.materials.new("__PREVIEW_FaceOrient_Mat")
    enable_nodes_safe(mat)
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    front_emit = nt.nodes.new("ShaderNodeEmission")
    front_emit.inputs["Color"].default_value = (0.08, 0.35, 0.95, 1.0)
    front_emit.inputs["Strength"].default_value = 1.0

    back_emit = nt.nodes.new("ShaderNodeEmission")
    back_emit.inputs["Color"].default_value = (0.95, 0.10, 0.10, 1.0)
    back_emit.inputs["Strength"].default_value = 1.0

    nt.links.new(geom.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(front_emit.outputs["Emission"], mix.inputs[1])
    nt.links.new(back_emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def render_headless_wireframe(scene, meshes, out_path: str):
    clay_mat = bpy.data.materials.new("__PREVIEW_WireClay_Mat")
    enable_nodes_safe(clay_mat)
    bsdf = clay_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.10, 0.12, 0.18, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.85

    wire_mat = create_emission_material("__PREVIEW_WireGlow_Mat", (0.12, 0.92, 1.0, 1.0), strength=2.5)

    orig_hidden = {obj: obj.hide_render for obj in meshes}
    wire_dups = []

    for idx, obj in enumerate(meshes):
        obj.hide_render = True
        dup = obj.copy()
        dup.data = obj.data.copy()
        dup.name = f"__PREVIEW_Wire_{idx}"
        dup.hide_render = False
        scene.collection.objects.link(dup)

        dup.data.materials.clear()
        dup.data.materials.append(clay_mat)
        dup.data.materials.append(wire_mat)
        for poly in dup.data.polygons:
            poly.material_index = 0

        mod = dup.modifiers.new(name="__PREVIEW_Wireframe", type="WIREFRAME")
        mod.use_replace = False
        mod.thickness = 0.012
        mod.material_offset = 1
        mod.use_even_offset = True
        wire_dups.append(dup)

    render_still_safe(scene, out_path)

    for dup in wire_dups:
        me = dup.data
        bpy.data.objects.remove(dup, do_unlink=True)
        bpy.data.meshes.remove(me, do_unlink=True)
    for obj, was_hidden in orig_hidden.items():
        obj.hide_render = was_hidden


def render_headless_face_orientation(scene, meshes, out_path: str):
    face_mat = create_face_orientation_material()
    saved = []

    for obj in meshes:
        mats = [slot.material for slot in obj.material_slots]
        poly_idx = [p.material_index for p in obj.data.polygons]
        saved.append((obj, mats, poly_idx))

        obj.data.materials.clear()
        obj.data.materials.append(face_mat)
        for p in obj.data.polygons:
            p.material_index = 0

    render_still_safe(scene, out_path)

    for obj, mats, poly_idx in saved:
        obj.data.materials.clear()
        for m in mats:
            obj.data.materials.append(m)
        for p, idx in zip(obj.data.polygons, poly_idx):
            p.material_index = idx


def render_model_mode(args, out_dir: str):
    meshes = collect_mesh_objects()
    qa = analyze_geometry(meshes, args.budget)
    qa_path = os.path.join(out_dir, "qa_report.json")
    with open(qa_path, "w", encoding="utf-8") as f:
        json.dump(qa, f, indent=2)

    glb_path = export_preview_glb(out_dir)

    center = Vector(qa["bounds_center"])
    dims = Vector(qa["bounds_size_blender_units"])
    radius = max(2.2, dims.length * 0.65)
    min_z = qa["bounds_min"][2]

    cam, temp_objs = setup_studio_scene(dark_bg=False, engine_choice=args.engine)
    floor = spawn_studio_floor(min_z)
    temp_objs.append(floor)

    r15_offset_x = max(dims.x * 0.75 + 2.4, 3.3)
    r15_objs = spawn_r15_reference(offset_x=r15_offset_x, base_z=min_z)
    temp_objs.extend(r15_objs)

    scene = bpy.context.scene
    rendered = []

    # 1. Front + R15 Scale (enquadramento combinado entre asset e boneco R15)
    combined_height = max(dims.z, 5.0)
    combined_span = dims.x * 0.5 + r15_offset_x + 2.0
    front_target = Vector(((center.x + r15_offset_x) * 0.5, center.y, min_z + combined_height * 0.48))
    front_dist = max(combined_span, combined_height) * 1.9 + 2.2
    aim_camera(cam, front_target, Vector((front_target.x, center.y - front_dist, front_target.z + 0.35)))
    front_path = os.path.join(out_dir, "front.png")
    render_still_safe(scene, front_path)
    rendered.append(("Front + R15 Scale", front_path))

    # Esconder manequim R15 nas demais vistas
    for obj in r15_objs:
        obj.hide_render = True

    hero_cam_pos = Vector((center.x + radius * 1.55, center.y - radius * 1.55, center.z + radius * 0.65))
    solo_views = [
        ("Side", "side.png", Vector((center.x + radius * 2.1, center.y, center.z + 0.35)), center),
        ("3/4 Hero", "three_quarter.png", hero_cam_pos, center),
        ("Close-Up", "closeup.png", Vector((center.x + radius * 0.78, center.y - radius * 0.92, center.z + dims.z * 0.25)), Vector((center.x, center.y, center.z + dims.z * 0.22))),
    ]
    for label, fname, cam_pos, tgt in solo_views:
        aim_camera(cam, tgt, cam_pos)
        fpath = os.path.join(out_dir, fname)
        render_still_safe(scene, fpath)
        rendered.append((label, fpath))

    # Passagens Wireframe e Face Orientation (100% headless)
    floor.hide_render = True
    aim_camera(cam, center, hero_cam_pos)

    wire_path = os.path.join(out_dir, "wireframe.png")
    render_headless_wireframe(scene, meshes, wire_path)
    rendered.append(("Wireframe", wire_path))

    face_path = os.path.join(out_dir, "face_orientation.png")
    render_headless_face_orientation(scene, meshes, face_path)
    rendered.append(("Face Orientation", face_path))

    floor.hide_render = False

    if args.turntable:
        tt_dir = os.path.join(out_dir, "turntable_frames")
        os.makedirs(tt_dir, exist_ok=True)
        steps = max(8, args.frames)
        for i in range(steps):
            ang = (i / steps) * math.pi * 2.0
            pos = Vector((center.x + math.cos(ang) * radius * 2.0, center.y + math.sin(ang) * radius * 2.0, center.z + radius * 0.65))
            aim_camera(cam, center, pos)
            render_still_safe(scene, os.path.join(tt_dir, f"frame_{i:03d}.png"))

    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({"name": args.name, "mode": args.mode, "glb": glb_path, "qa": qa, "views": rendered}, f, indent=2)

    sheet_path = os.path.join(out_dir, f"{args.name}_review_sheet.png")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sheet_script = os.path.join(script_dir, "make_review_sheet.py")
    if os.path.exists(sheet_script):
        res = subprocess.run([sys.executable if HAS_PIL else "python", sheet_script, out_dir], check=False)
        if res.returncode != 0 and HAS_PIL:
            build_contact_sheet(rendered, sheet_path)
    elif HAS_PIL:
        build_contact_sheet(rendered, sheet_path)

    print(f"[blender_preview] MODEL QA: {qa}")
    print(f"[blender_preview] SHEET: {sheet_path}")


def render_sequence_mode(args, out_dir: str):
    meshes = collect_mesh_objects()
    qa = analyze_geometry(meshes, "vfx" if args.mode == "vfx" else "prop")
    qa_path = os.path.join(out_dir, "qa_report.json")
    with open(qa_path, "w", encoding="utf-8") as f:
        json.dump(qa, f, indent=2)

    glb_path = export_preview_glb(out_dir)

    center = Vector(qa["bounds_center"])
    radius = max(3.5, Vector(qa["bounds_size_blender_units"]).length * 0.7)

    cam, _ = setup_studio_scene(dark_bg=True, engine_choice=args.engine)
    aim_camera(cam, center, Vector((center.x + radius * 1.4, center.y - radius * 1.6, center.z + radius * 0.7)))

    scene = bpy.context.scene
    f_start = scene.frame_start
    f_end = max(f_start + 1, scene.frame_end)
    count = max(4, args.frames)
    rendered = []
    for idx in range(count):
        frac = idx / max(1, count - 1)
        frame = int(round(f_start + frac * (f_end - f_start)))
        scene.frame_set(frame)
        fpath = os.path.join(out_dir, f"frame_{idx:03d}_f{frame}.png")
        render_still_safe(scene, fpath)
        rendered.append((f"Frame {frame}", fpath))

    manifest_path = os.path.join(out_dir, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({"name": args.name, "mode": args.mode, "glb": glb_path, "qa": qa, "views": rendered}, f, indent=2)

    sheet_path = os.path.join(out_dir, f"{args.name}_{args.mode}_sheet.png")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    sheet_script = os.path.join(script_dir, "make_review_sheet.py")
    if os.path.exists(sheet_script):
        res = subprocess.run([sys.executable if HAS_PIL else "python", sheet_script, out_dir], check=False)
        if res.returncode != 0 and HAS_PIL:
            build_contact_sheet(rendered, sheet_path)
    elif HAS_PIL:
        build_contact_sheet(rendered, sheet_path)
    print(f"[blender_preview] SEQUENCE SHEET: {sheet_path}")


def main():
    args = parse_args()
    out_dir = ensure_output_dir(args.mode, args.name, args.out_root)
    if args.mode == "model":
        render_model_mode(args, out_dir)
    else:
        render_sequence_mode(args, out_dir)
    previews_root = os.path.dirname(os.path.dirname(out_dir))
    update_preview_catalog(previews_root)


if __name__ == "__main__":
    main()
