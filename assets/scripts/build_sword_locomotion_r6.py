"""
build_sword_locomotion_r6.py — Pacote de locomoção R6 inspirado no
"Sword Animation Pack Right" (Bundle 77123023523467 / Short AtOdHDdspgY):
  - Sword_Idle: Postura firme de espadachim com braço direito aberto e espada em diagonal para fora/baixo.
  - Sword_Walk: Caminhada limpa carregando a espada ao lado direito sem atravessar a perna.
  - Sword_Run: Corrida anime inclinada para frente com o braço direito/espada puxados para trás-direita.
  - Sword_Jump: Salto ágil mantendo a espada segura para fora/trás.
  - Sword_Fall: Queda equilibrada no ar.
  - Sword_Locomotion_Showcase: Demonstração contínua (Idle -> Walk -> Run -> Jump -> Fall) para o Preview 3D.

Uso no Blender:
  blender --background --factory-startup --python assets/scripts/build_sword_locomotion_r6.py
"""

import math
import os

import bmesh  # type: ignore
import bpy  # type: ignore
from mathutils import Euler, Matrix, Quaternion, Vector  # type: ignore


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name: str, rgba: tuple[float, float, float, float], metallic: float = 0.05, roughness: float = 0.65):
    mat = bpy.data.materials.new(name)
    if getattr(mat, "node_tree", None) is None and hasattr(mat, "use_nodes"):
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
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


def create_box_mesh(name: str, size: tuple[float, float, float], center: tuple[float, float, float], mat, bevel: float = 0.04):
    bm = bmesh.new()
    xf = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    apply_box_uvs(bm)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def create_r6_face_mesh(mat):
    bm = bmesh.new()
    front_y = -0.585
    for ex in (-0.21, 0.21):
        xf = Matrix.Translation(Vector((ex, front_y, 4.72))) @ Matrix.Diagonal((0.12, 0.04, 0.17, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    smile_segs = [
        (-0.22, 4.44, 0.14, 0.06, math.radians(-26)),
        (0.00, 4.39, 0.26, 0.06, 0.0),
        (0.22, 4.44, 0.14, 0.06, math.radians(26)),
    ]
    for sx, sz, sw, sh, ang in smile_segs:
        xf = Matrix.Translation(Vector((sx, front_y, sz))) @ Matrix.Rotation(ang, 4, "Y") @ Matrix.Diagonal((sw, 0.04, sh, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=xf)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    apply_box_uvs(bm)
    me = bpy.data.meshes.new("R6_Face")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("R6_Face", me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_box_part(bm, center: Vector, size: tuple[float, float, float], mat_idx: int, rot_euler=(0.0, 0.0, 0.0)):
    rot = Matrix.Rotation(rot_euler[2], 4, "Z") @ Matrix.Rotation(rot_euler[1], 4, "Y") @ Matrix.Rotation(rot_euler[0], 4, "X")
    xf = Matrix.Translation(center) @ rot @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    verts_set = set(res["verts"])
    for f in bm.faces:
        if all(v in verts_set for v in f.verts):
            f.material_index = mat_idx


def add_cyl_part(bm, center: Vector, r1: float, r2: float, depth: float, segs: int, mat_idx: int, rot_euler=(0.0, 0.0, 0.0)):
    rot = Matrix.Rotation(rot_euler[2], 4, "Z") @ Matrix.Rotation(rot_euler[1], 4, "Y") @ Matrix.Rotation(rot_euler[0], 4, "X")
    xf = Matrix.Translation(center) @ rot
    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=r1,
        radius2=r2,
        depth=depth,
        matrix=xf,
    )
    verts_set = set(res["verts"])
    for f in bm.faces:
        if all(v in verts_set for v in f.verts):
            f.material_index = mat_idx


def create_linked_sword_mesh(mats: dict):
    bm = bmesh.new()
    add_cyl_part(bm, Vector((0, 0, -0.05)), 0.11, 0.11, 0.85, 12, 0)
    add_cyl_part(bm, Vector((0, 0, -0.56)), 0.16, 0.14, 0.22, 12, 1)
    add_box_part(bm, Vector((0, 0, 0.44)), (0.28, 0.42, 0.18), 1)
    add_box_part(bm, Vector((0, 0.36, 0.52)), (0.16, 0.42, 0.14), 1, rot_euler=(math.radians(24), 0.0, 0.0))
    add_box_part(bm, Vector((0, -0.36, 0.52)), (0.16, 0.42, 0.14), 1, rot_euler=(math.radians(-24), 0.0, 0.0))
    add_box_part(bm, Vector((0, 0, 1.80)), (0.09, 0.28, 2.55), 2)
    add_cyl_part(bm, Vector((0, 0, 3.35)), 0.14, 0.01, 0.58, 4, 2, rot_euler=(0.0, 0.0, math.radians(45)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    apply_box_uvs(bm, 0.45)

    me = bpy.data.meshes.new("Gear_LinkedSword")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("Gear_LinkedSword", me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mats["sword_grip"])
    obj.data.materials.append(mats["sword_gold"])
    obj.data.materials.append(mats["sword_blade"])
    return obj


def build_r6_armature():
    arm_data = bpy.data.armatures.new("R6_Rig_Data")
    arm_obj = bpy.data.objects.new("R6_Rig", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, roll_align=None):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent:
            b.parent = parent
            b.use_connect = False
        if roll_align is not None:
            b.align_roll(Vector(roll_align))
        return b

    root = add_bone("HumanoidRootPart", (0, 0, 0.0), (0, 0, 1.0), roll_align=(0, -1, 0))
    torso = add_bone("Torso", (0, 0, 2.0), (0, 0, 4.0), parent=root, roll_align=(0, -1, 0))
    add_bone("Head", (0, 0, 4.0), (0, 0, 5.0), parent=torso, roll_align=(0, -1, 0))
    arm_r = add_bone("RightArm", (-1.25, 0, 3.75), (-1.25, 0, 2.05), parent=torso, roll_align=(0, -1, 0))
    add_bone("LeftArm", (1.25, 0, 3.75), (1.25, 0, 2.05), parent=torso, roll_align=(0, -1, 0))
    add_bone("RightLeg", (-0.5, 0, 2.0), (-0.5, 0, 0.0), parent=root, roll_align=(0, -1, 0))
    add_bone("LeftLeg", (0.5, 0, 2.0), (0.5, 0, 0.0), parent=root, roll_align=(0, -1, 0))
    add_bone("WeaponGrip", (-1.30, 0, 2.15), (-1.30, -1.0, 2.15), parent=arm_r, roll_align=(0, 0, 1))

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


def parent_to_bone(obj, arm_obj, bone_name: str):
    obj.parent = arm_obj
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
    mod = obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj


def world_rot_to_bone_quat(pose_bone, pitch_x: float, roll_y: float, yaw_z: float) -> Quaternion:
    world_mat = (
        Matrix.Rotation(math.radians(yaw_z), 3, "Z")
        @ Matrix.Rotation(math.radians(pitch_x), 3, "X")
        @ Matrix.Rotation(math.radians(roll_y), 3, "Y")
    )
    rest = pose_bone.bone.matrix_local.to_3x3()
    local_mat = rest.inverted() @ world_mat @ rest
    return local_mat.to_quaternion()


def world_loc_to_bone_loc(pose_bone, loc_xyz: tuple[float, float, float]) -> Vector:
    rest = pose_bone.bone.matrix_local.to_3x3()
    return rest.inverted() @ Vector(loc_xyz)


def set_bone_quat_continuous(pb, bname: str, q: Quaternion, prev_quats: dict, frame: int):
    prev_q = prev_quats.get(bname)
    if prev_q is not None and q.dot(prev_q) < 0.0:
        q = -q
    pb[bname].rotation_mode = "QUATERNION"
    pb[bname].rotation_quaternion = q
    prev_quats[bname] = q.copy()
    pb[bname].keyframe_insert(data_path="rotation_quaternion", frame=frame)


def reset_pose_bones(arm_obj):
    for bone in arm_obj.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.location = Vector((0.0, 0.0, 0.0))
        bone.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    bpy.context.view_layer.update()


def bake_func_action(arm_obj, name: str, eval_fn, f_start: int, f_end: int):
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()
    reset_pose_bones(arm_obj)
    act = bpy.data.actions.new(name=name)
    act.use_fake_user = True
    arm_obj.animation_data.action = act

    pb = arm_obj.pose.bones
    prev_quats: dict[str, Quaternion] = {}

    for f in range(f_start, f_end + 1):
        p = eval_fn(f)
        root_loc = p["root_loc"]
        root_yaw = float(p.get("root_yaw", 0.0))

        pb["HumanoidRootPart"].location = world_loc_to_bone_loc(pb["HumanoidRootPart"], root_loc)
        pb["HumanoidRootPart"].keyframe_insert(data_path="location", frame=f)
        set_bone_quat_continuous(pb, "HumanoidRootPart", Quaternion((1.0, 0.0, 0.0, 0.0)), prev_quats, f)

        for bname, key, add_yaw in (
            ("Torso", "torso", True),
            ("Head", "head", False),
            ("RightArm", "arm_r", False),
            ("LeftArm", "arm_l", False),
            ("RightLeg", "leg_r", True),
            ("LeftLeg", "leg_l", True),
            ("WeaponGrip", "weapon", False),
        ):
            r = p[key]
            yaw = r[2] + (root_yaw if add_yaw else 0.0)
            q = world_rot_to_bone_quat(pb[bname], r[0], r[1], yaw)
            set_bone_quat_continuous(pb, bname, q, prev_quats, f)

    return act


def eval_idle(f: int):
    # Sword Animation Pack Right — Idle:
    # Base firme e aberta, tronco levemente girado, braço direito aberto para fora/trás
    # segurando a espada em diagonal baixa para o lado direito (igual ao Short).
    t = (f - 1) / 30.0
    breath = math.sin(t * math.tau)
    return {
        "root_loc": (0.0, 0.0, -0.04 - 0.03 * breath),
        "root_yaw": 8.0,
        "torso": (-3.0 - 1.5 * breath, 0.0, 0.0),
        "head": (2.0 + 1.0 * breath, 0.0, -8.0),
        "arm_r": (12.0 + 2.0 * breath, 26.0 + 2.0 * breath, -12.0),
        "arm_l": (-6.0 - 1.5 * breath, -12.0, 6.0),
        "leg_r": (-5.0, 6.0, -4.0),
        "leg_l": (6.0, -6.0, 4.0),
        "weapon": (18.0, 0.0, 0.0),
    }


def eval_walk(f: int):
    # Sword Animation Pack Right — Walk:
    # Passada limpa, braço direito firme carregando a espada ao lado direito-trás,
    # braço esquerdo balançando naturalmente em sincronia com as pernas.
    t = (f - 1) / 24.0
    s = math.sin(t * math.tau)
    c = math.cos(t * math.tau)
    bob = abs(s) * 0.08
    return {
        "root_loc": (0.0, 0.0, -0.05 + bob),
        "root_yaw": 4.0,
        "torso": (-8.0, 0.0, -5.0 * s),
        "head": (5.0, 0.0, -4.0 + 3.0 * s),
        "arm_r": (20.0 + 5.0 * s, 28.0, -14.0),
        "arm_l": (-26.0 * s, -10.0, 4.0),
        "leg_r": (-28.0 * s, 4.0, 0.0),
        "leg_l": (28.0 * s, -4.0, 0.0),
        "weapon": (22.0 + 3.0 * c, 0.0, 0.0),
    }


def eval_run(f: int):
    # Sword Animation Pack Right — Run (exatamente igual ao Short!):
    # Tronco inclinado para frente (~24°), braço direito puxado para trás-fora
    # arrastando a espada no ar atrás do corpo, braço esquerdo bombeando com energia!
    t = (f - 1) / 16.0
    s = math.sin(t * math.tau)
    bob = abs(s) * 0.14
    return {
        "root_loc": (0.0, 0.0, -0.14 + bob),
        "root_yaw": 0.0,
        "torso": (-24.0, 0.0, -8.0 * s),
        "head": (18.0, 0.0, 6.0 * s),
        "arm_r": (48.0 + 6.0 * s, 36.0, -18.0),
        "arm_l": (-46.0 * s - 12.0, -14.0, 8.0),
        "leg_r": (-46.0 * s, 4.0, 0.0),
        "leg_l": (46.0 * s, -4.0, 0.0),
        "weapon": (28.0, 0.0, 0.0),
    }


def eval_jump(f: int):
    # Salto ágil com espada puxada para trás-direita
    t = min(1.0, (f - 1) / 14.0)
    lift = math.sin(t * math.pi) * 0.35
    return {
        "root_loc": (0.0, 0.0, 0.05 + lift),
        "root_yaw": 6.0,
        "torso": (-12.0, 0.0, 0.0),
        "head": (8.0, 0.0, -6.0),
        "arm_r": (36.0, 34.0, -14.0),
        "arm_l": (-54.0, -18.0, 10.0),
        "leg_r": (-26.0, 5.0, 0.0),
        "leg_l": (22.0, -5.0, 0.0),
        "weapon": (22.0, 0.0, 0.0),
    }


def eval_fall(f: int):
    # Queda equilibrada no ar
    t = (f - 1) / 20.0
    s = math.sin(t * math.tau)
    return {
        "root_loc": (0.0, 0.0, 0.12 + 0.04 * s),
        "root_yaw": 6.0,
        "torso": (-8.0, 0.0, 0.0),
        "head": (10.0, 0.0, -6.0),
        "arm_r": (26.0 + 4.0 * s, 38.0, -16.0),
        "arm_l": (-34.0 - 4.0 * s, -22.0, 8.0),
        "leg_r": (-18.0 + 4.0 * s, 6.0, 0.0),
        "leg_l": (16.0 - 4.0 * s, -6.0, 0.0),
        "weapon": (20.0, 0.0, 0.0),
    }


def eval_showcase(f: int):
    # 1..30 Idle | 31..54 Walk | 55..86 Run (2 ciclos) | 87..102 Jump | 103..120 Fall
    if f <= 30:
        return eval_idle(f)
    if f <= 54:
        return eval_walk(f - 30)
    if f <= 86:
        return eval_run(f - 54)
    if f <= 102:
        return eval_jump(f - 86)
    return eval_fall(f - 102)


def main():
    clear_scene()

    mats = {
        "r6_skin": make_mat("R6_SkinYellow", (0.96, 0.80, 0.19, 1.0), metallic=0.0, roughness=0.62),
        "r6_face": make_mat("R6_FaceDark", (0.06, 0.06, 0.08, 1.0), metallic=0.0, roughness=0.45),
        "r6_torso": make_mat("R6_TorsoDark", (0.14, 0.15, 0.18, 1.0), metallic=0.05, roughness=0.65),
        "r6_legs": make_mat("R6_LegsDark", (0.10, 0.11, 0.14, 1.0), metallic=0.05, roughness=0.68),
        "sword_grip": make_mat("LinkedSword_Grip", (0.28, 0.34, 0.44, 1.0), metallic=0.12, roughness=0.72),
        "sword_gold": make_mat("LinkedSword_Gold", (0.92, 0.72, 0.14, 1.0), metallic=0.82, roughness=0.28),
        "sword_blade": make_mat("LinkedSword_Blade", (0.76, 0.79, 0.84, 1.0), metallic=0.88, roughness=0.22),
    }

    arm = build_r6_armature()

    head = create_box_mesh("R6_Head", (1.15, 1.15, 1.15), (0, 0, 4.58), mats["r6_skin"], bevel=0.14)
    face = create_r6_face_mesh(mats["r6_face"])
    torso = create_box_mesh("R6_Torso", (2.0, 1.0, 2.0), (0, 0, 3.0), mats["r6_torso"], bevel=0.03)
    arm_r = create_box_mesh("R6_RightArm", (1.0, 1.0, 2.0), (-1.5, 0, 3.0), mats["r6_skin"], bevel=0.03)
    arm_l = create_box_mesh("R6_LeftArm", (1.0, 1.0, 2.0), (1.5, 0, 3.0), mats["r6_skin"], bevel=0.03)
    leg_r = create_box_mesh("R6_RightLeg", (1.0, 1.0, 2.0), (-0.5, 0, 1.0), mats["r6_legs"], bevel=0.03)
    leg_l = create_box_mesh("R6_LeftLeg", (1.0, 1.0, 2.0), (0.5, 0, 1.0), mats["r6_legs"], bevel=0.03)

    parent_to_bone(head, arm, "Head")
    parent_to_bone(face, arm, "Head")
    parent_to_bone(torso, arm, "Torso")
    parent_to_bone(arm_r, arm, "RightArm")
    parent_to_bone(arm_l, arm, "LeftArm")
    parent_to_bone(leg_r, arm, "RightLeg")
    parent_to_bone(leg_l, arm, "LeftLeg")

    sword = create_linked_sword_mesh(mats)
    sword.location = (-1.30, 0.0, 2.15)
    sword.rotation_euler = Euler((math.radians(90), 0.0, 0.0), "XYZ")
    bpy.context.view_layer.objects.active = sword
    sword.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    parent_to_bone(sword, arm, "WeaponGrip")

    bake_func_action(arm, "Sword_Idle", eval_idle, 1, 31)
    bake_func_action(arm, "Sword_Walk", eval_walk, 1, 25)
    bake_func_action(arm, "Sword_Run", eval_run, 1, 17)
    bake_func_action(arm, "Sword_Jump", eval_jump, 1, 16)
    bake_func_action(arm, "Sword_Fall", eval_fall, 1, 21)
    showcase = bake_func_action(arm, "Sword_Locomotion_Showcase", eval_showcase, 1, 120)

    arm.animation_data.action = showcase
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 120
    bpy.context.scene.render.fps = 30

    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blend", "animations")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(out_dir, "sword_pack_right_r6.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[build_sword_locomotion_r6] Saved: {blend_path}")


if __name__ == "__main__":
    main()
