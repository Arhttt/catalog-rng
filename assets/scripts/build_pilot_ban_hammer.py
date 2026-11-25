"""
build_pilot_ban_hammer.py — Gera o Hero Asset piloto Ban Hammer (ban_hammer.blend) no Blender.
Cria malha manifold estilizada em escala 1:1 (studs), UVs box-projected, materiais PBR,
e contrato de Empties do Roblox (Handle, BladeBasePoint, BladeTipPoint, DmgPoint_1..3).

Uso no Blender:
  blender --background --factory-startup --python assets/scripts/build_pilot_ban_hammer.py
"""

import math
import os

import bmesh  # type: ignore
import bpy  # type: ignore
from mathutils import Matrix, Vector  # type: ignore


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def enable_nodes_safe(datablock):
    if hasattr(datablock, "use_nodes"):
        try:
            datablock.use_nodes = True
        except Exception:
            pass


def make_pbr_material(name: str, color: tuple, metallic: float, roughness: float, emission_color=None, emission_strength: float = 0.0):
    mat = bpy.data.materials.new(name)
    enable_nodes_safe(mat)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
        if emission_color and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = emission_color
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif emission_color and "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = emission_color
    return mat


def apply_box_uvs(bm, scale: float = 0.5):
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if ax >= ay and ax >= az:
                u, v = co.y * scale, co.z * scale
            elif ay >= ax and ay >= az:
                u, v = co.x * scale, co.z * scale
            else:
                u, v = co.x * scale, co.y * scale
            loop[uv_layer].uv = (u + 0.5, v + 0.5)


def finalize_bmesh_object(name: str, bm, materials: list):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    apply_box_uvs(bm)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    for poly in mesh.polygons:
        poly.use_smooth = False

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    for m in materials:
        obj.data.materials.append(m)
    obj.scale = (1.0, 1.0, 1.0)
    return obj


def add_cylinder_part(bm, center: Vector, radius_top: float, radius_bot: float, height: float, segments: int, mat_idx: int, rot_euler=(0.0, 0.0, 0.0)):
    rot = Matrix.Rotation(rot_euler[2], 4, "Z") @ Matrix.Rotation(rot_euler[1], 4, "Y") @ Matrix.Rotation(rot_euler[0], 4, "X")
    xf = Matrix.Translation(center) @ rot
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius_bot,
        radius2=radius_top,
        depth=height,
        matrix=xf,
    )
    verts_set = set(res["verts"])
    for f in bm.faces:
        if all(v in verts_set for v in f.verts):
            f.material_index = mat_idx


def add_beveled_box_part(bm, center: Vector, size: tuple[float, float, float], bevel_width: float, segments: int, mat_idx: int, rot_euler=(0.0, 0.0, 0.0)):
    rot = Matrix.Rotation(rot_euler[2], 4, "Z") @ Matrix.Rotation(rot_euler[1], 4, "Y") @ Matrix.Rotation(rot_euler[0], 4, "X")
    xf = Matrix.Translation(center) @ rot @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    verts_set = set(res["verts"])
    box_edges = [e for e in bm.edges if e.verts[0] in verts_set and e.verts[1] in verts_set]
    if bevel_width > 0.0 and box_edges:
        bmesh.ops.bevel(
            bm,
            geom=box_edges,
            offset=bevel_width,
            segments=segments,
            profile=0.5,
            affect="EDGES",
            clamp_overlap=True,
        )
    # Assign material index to newly created/beveled faces touching original/beveled vertices
    for f in bm.faces:
        if f.material_index == 0 and any(v in verts_set for v in f.verts):
            f.material_index = mat_idx
    # Fallback: tag via bounding center if mat_idx > 0
    if mat_idx > 0:
        for f in bm.faces:
            if any(v in verts_set for v in f.verts):
                f.material_index = mat_idx


def build_shaft(materials):
    bm = bmesh.new()
    # 0 = leather, 1 = dark steel, 2 = gold
    # Pommel base (Z = 0.0 .. 0.34)
    add_cylinder_part(bm, Vector((0, 0, 0.09)), 0.22, 0.14, 0.18, 12, 2)
    add_cylinder_part(bm, Vector((0, 0, 0.26)), 0.19, 0.24, 0.16, 12, 1)
    # Grip main pole (Z = 0.34 .. 3.45)
    add_cylinder_part(bm, Vector((0, 0, 1.90)), 0.135, 0.125, 3.12, 12, 1)
    # Leather wrap section (Z = 0.65 .. 2.35)
    add_cylinder_part(bm, Vector((0, 0, 1.50)), 0.155, 0.152, 1.65, 12, 0)
    # Gold grip guard rings
    for gz in (0.62, 1.48, 2.38, 3.12):
        add_cylinder_part(bm, Vector((0, 0, gz)), 0.185, 0.185, 0.10, 12, 2)
    # Reinforced neck collar below hammer head
    add_cylinder_part(bm, Vector((0, 0, 3.42)), 0.28, 0.20, 0.34, 8, 1)
    # Top finial spike above head (Z = 4.62 .. 4.92)
    add_cylinder_part(bm, Vector((0, 0, 4.68)), 0.04, 0.22, 0.34, 8, 2)
    return finalize_bmesh_object("BanHammer_Shaft", bm, [materials["leather"], materials["steel"], materials["gold"]])


def build_head(materials):
    bm = bmesh.new()
    # 0 = crimson, 1 = steel, 2 = gold
    # Core heavy octagonal-chamfered hammer block
    add_beveled_box_part(bm, Vector((0, 0, 3.98)), (1.96, 1.12, 1.16), 0.12, 2, 0)
    # Central dark steel armored belt wrap
    add_beveled_box_part(bm, Vector((0, 0, 3.98)), (0.76, 1.20, 1.24), 0.08, 2, 1)
    # Left and Right heavy strike plates
    for sx in (-1.04, 1.04):
        add_beveled_box_part(bm, Vector((sx, 0, 3.98)), (0.24, 1.24, 1.28), 0.07, 2, 1)
        add_beveled_box_part(bm, Vector((sx * 1.12, 0, 3.98)), (0.12, 1.04, 1.08), 0.04, 1, 2)

    # Top and bottom gold crest rails
    for cz in (4.58, 3.38):
        add_beveled_box_part(bm, Vector((0, 0, cz)), (1.42, 0.72, 0.10), 0.03, 1, 2)

    # Corner gold rivets on front & back faces
    for rx in (-0.64, 0.64):
        for ry in (-0.57, 0.57):
            for rz in (3.58, 4.38):
                add_cylinder_part(
                    bm,
                    Vector((rx, ry, rz)),
                    0.06,
                    0.06,
                    0.08,
                    8,
                    2,
                    rot_euler=(math.pi * 0.5, 0.0, 0.0),
                )

    return finalize_bmesh_object("BanHammer_Head", bm, [materials["crimson"], materials["steel"], materials["gold"]])


def build_emissive_trim(materials):
    bm = bmesh.new()
    # Front/back glowing ban-crest X-emblems + energy strike collars
    for sy in (-0.615, 0.615):
        add_beveled_box_part(bm, Vector((0, sy, 3.98)), (0.52, 0.05, 0.14), 0.015, 1, 0, rot_euler=(0.0, math.radians(45), 0.0))
        add_beveled_box_part(bm, Vector((0, sy, 3.98)), (0.52, 0.05, 0.14), 0.015, 1, 0, rot_euler=(0.0, math.radians(-45), 0.0))
    for sx in (-0.88, 0.88):
        add_beveled_box_part(bm, Vector((sx, 0, 3.98)), (0.07, 1.16, 1.20), 0.02, 1, 0)
    return finalize_bmesh_object("BanHammer_Emissive", bm, [materials["emissive"]])


def add_empty(name: str, loc: tuple[float, float, float]):
    emp = bpy.data.objects.new(name, None)
    emp.empty_display_type = "ARROWS"
    emp.empty_display_size = 0.25
    emp.location = loc
    bpy.context.scene.collection.objects.link(emp)
    return emp


def main():
    clear_scene()
    materials = {
        "steel": make_pbr_material("BanHammer_DarkSteel", (0.11, 0.12, 0.16, 1.0), metallic=0.88, roughness=0.30),
        "crimson": make_pbr_material("BanHammer_RoyalCrimson", (0.62, 0.07, 0.11, 1.0), metallic=0.65, roughness=0.28),
        "gold": make_pbr_material("BanHammer_BrushedGold", (0.92, 0.68, 0.20, 1.0), metallic=0.94, roughness=0.22),
        "leather": make_pbr_material("BanHammer_GripLeather", (0.16, 0.09, 0.07, 1.0), metallic=0.05, roughness=0.78),
        "emissive": make_pbr_material(
            "BanHammer_RunesGlow",
            (1.0, 0.32, 0.12, 1.0),
            metallic=0.1,
            roughness=0.2,
            emission_color=(1.0, 0.36, 0.10, 1.0),
            emission_strength=4.5,
        ),
    }

    build_shaft(materials)
    build_head(materials)
    build_emissive_trim(materials)

    # Contrato Roblox (Handle + VFX/RaycastHitbox Attachments)
    add_empty("Handle", (0.0, 0.0, 1.60))
    add_empty("BladeBasePoint", (0.0, 0.0, 3.35))
    add_empty("BladeTipPoint", (0.0, 0.0, 4.82))
    add_empty("DmgPoint_1", (-1.08, 0.0, 3.98))
    add_empty("DmgPoint_2", (0.0, 0.0, 3.98))
    add_empty("DmgPoint_3", (1.08, 0.0, 3.98))

    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blend", "weapons")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(out_dir, "ban_hammer.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[build_pilot_ban_hammer] Saved: {blend_path}")


if __name__ == "__main__":
    main()
