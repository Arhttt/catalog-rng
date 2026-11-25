r"""
retarget_mixamo_to_r6.py — Retargeting de animações Mixamo (.fbx) para o Rig R6 do Roblox + Linked Sword.
Gera:
  1) assets/blend/animations/mixamo_sword_combo_r6.blend (para preview 3D no site)
  2) src/ReplicatedStorage/Utility/MixamoSwordM1Anims.luau (KeyframeSequences R6 prontas pro Roblox!)

Uso no Blender:
  blender --background --factory-startup --python assets/scripts/retarget_mixamo_to_r6.py -- \
    --fbx "C:\Users\Administrator\Downloads\One Hand Sword Combo.fbx"
"""

import argparse
import math
import os
import sys

import bmesh  # type: ignore
import bpy  # type: ignore
from mathutils import Euler, Matrix, Quaternion, Vector  # type: ignore


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser()
    parser.add_argument("--fbx", required=True)
    parser.add_argument("--name", default="mixamo_sword_combo_r6")
    return parser.parse_args(argv)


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
    for sx, sz, sw, sh, ang in (
        (-0.22, 4.44, 0.14, 0.06, math.radians(-26)),
        (0.00, 4.39, 0.26, 0.06, 0.0),
        (0.22, 4.44, 0.14, 0.06, math.radians(26)),
    ):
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
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=xf)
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


def find_bone(pb, suffix: str):
    for b in pb:
        if b.name == suffix or b.name.endswith(":" + suffix) or b.name.lower().endswith(suffix.lower()):
            return b
    return None


def world_pos(arm_obj, pose_bone, use_tail=False) -> Vector:
    pt = pose_bone.tail if use_tail else pose_bone.head
    return arm_obj.matrix_world @ pt


def basis_from_y_and_fwd(y_dir: Vector, fwd_hint: Vector) -> Matrix:
    """Constrói matriz 3x3 com eixo Y = y_dir e eixo Z ~ fwd_hint (convenção dos ossos R6 no Blender)."""
    y = y_dir.normalized()
    z = fwd_hint.normalized()
    if abs(y.dot(z)) > 0.96:
        z = Vector((0.0, -1.0, 0.0)) if abs(y.y) < 0.8 else Vector((1.0, 0.0, 0.0))
    x = y.cross(z).normalized()
    z = x.cross(y).normalized()
    return Matrix((x, y, z)).transposed()


def set_bone_world_rot(arm_obj, pb, bname: str, world_rot_3x3: Matrix, prev_quats: dict, frame: int) -> Quaternion:
    """Define a rotação world_rot_3x3 (colunas = X, Y, Z do osso no mundo) no pose bone e retorna quaternion local."""
    bone = pb[bname]
    bone.rotation_mode = "QUATERNION"
    # Aplica via bone.matrix preservando a posição head atual
    bpy.context.view_layer.update()
    bone.matrix = Matrix.Translation(bone.head) @ world_rot_3x3.to_4x4()
    bpy.context.view_layer.update()
    q = bone.rotation_quaternion.copy()
    prev_q = prev_quats.get(bname)
    if prev_q is not None and q.dot(prev_q) < 0.0:
        q = -q
    bone.rotation_quaternion = q
    prev_quats[bname] = q.copy()
    bone.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    return q


def main():
    args = parse_args()
    clear_scene()

    # 1. Importa o FBX do Mixamo
    bpy.ops.import_scene.fbx(filepath=args.fbx)
    mixamo_arm = None
    mixamo_objs = list(bpy.context.scene.objects)
    for o in mixamo_objs:
        if o.type == "ARMATURE":
            mixamo_arm = o
            break
    if not mixamo_arm:
        raise RuntimeError("Nenhuma Armature encontrada no FBX!")

    # Descobre range de frames da ação importada
    f_start, f_end = 1, 60
    if mixamo_arm.animation_data and mixamo_arm.animation_data.action:
        fr = mixamo_arm.animation_data.action.frame_range
        f_start = max(1, int(round(fr[0])))
        f_end = max(f_start + 1, int(round(fr[1])))
    print(f"[retarget_mixamo_to_r6] Mixamo Armature: {mixamo_arm.name}, frames {f_start}..{f_end}")

    mpb = mixamo_arm.pose.bones
    b_hips = find_bone(mpb, "Hips")
    b_spine2 = find_bone(mpb, "Spine2") or find_bone(mpb, "Spine1") or find_bone(mpb, "Spine")
    b_neck = find_bone(mpb, "Neck") or b_spine2
    b_head = find_bone(mpb, "Head")
    b_rarm = find_bone(mpb, "RightArm")
    b_rhand = find_bone(mpb, "RightHand")
    b_larm = find_bone(mpb, "LeftArm")
    b_lhand = find_bone(mpb, "LeftHand")
    b_rleg = find_bone(mpb, "RightUpLeg")
    b_rfoot = find_bone(mpb, "RightFoot")
    b_lleg = find_bone(mpb, "LeftUpLeg")
    b_lfoot = find_bone(mpb, "LeftFoot")

    # 2. Cria nosso Rig R6 + Linked Sword
    mats = {
        "r6_skin": make_mat("R6_SkinYellow", (0.96, 0.80, 0.19, 1.0), metallic=0.0, roughness=0.62),
        "r6_face": make_mat("R6_FaceDark", (0.06, 0.06, 0.08, 1.0), metallic=0.0, roughness=0.45),
        "r6_torso": make_mat("R6_TorsoDark", (0.14, 0.15, 0.18, 1.0), metallic=0.05, roughness=0.65),
        "r6_legs": make_mat("R6_LegsDark", (0.10, 0.11, 0.14, 1.0), metallic=0.05, roughness=0.68),
        "sword_grip": make_mat("LinkedSword_Grip", (0.28, 0.34, 0.44, 1.0), metallic=0.12, roughness=0.72),
        "sword_gold": make_mat("LinkedSword_Gold", (0.92, 0.72, 0.14, 1.0), metallic=0.82, roughness=0.28),
        "sword_blade": make_mat("LinkedSword_Blade", (0.76, 0.79, 0.84, 1.0), metallic=0.88, roughness=0.22),
    }

    r6_arm = build_r6_armature()
    head = create_box_mesh("R6_Head", (1.15, 1.15, 1.15), (0, 0, 4.58), mats["r6_skin"], bevel=0.14)
    face = create_r6_face_mesh(mats["r6_face"])
    torso = create_box_mesh("R6_Torso", (2.0, 1.0, 2.0), (0, 0, 3.0), mats["r6_torso"], bevel=0.03)
    arm_r = create_box_mesh("R6_RightArm", (1.0, 1.0, 2.0), (-1.5, 0, 3.0), mats["r6_skin"], bevel=0.03)
    arm_l = create_box_mesh("R6_LeftArm", (1.0, 1.0, 2.0), (1.5, 0, 3.0), mats["r6_skin"], bevel=0.03)
    leg_r = create_box_mesh("R6_RightLeg", (1.0, 1.0, 2.0), (-0.5, 0, 1.0), mats["r6_legs"], bevel=0.03)
    leg_l = create_box_mesh("R6_LeftLeg", (1.0, 1.0, 2.0), (0.5, 0, 1.0), mats["r6_legs"], bevel=0.03)

    for obj, bname in (
        (head, "Head"), (face, "Head"), (torso, "Torso"),
        (arm_r, "RightArm"), (arm_l, "LeftArm"),
        (leg_r, "RightLeg"), (leg_l, "LeftLeg"),
    ):
        parent_to_bone(obj, r6_arm, bname)

    sword = create_linked_sword_mesh(mats)
    sword.location = (-1.30, 0.0, 2.15)
    sword.rotation_euler = Euler((math.radians(90), 0.0, 0.0), "XYZ")
    bpy.context.view_layer.objects.active = sword
    sword.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    parent_to_bone(sword, r6_arm, "WeaponGrip")

    # 3. Retargeting frame-a-frame
    r6_arm.animation_data_create()
    act = bpy.data.actions.new(name="Mixamo_OneHandSwordCombo")
    act.use_fake_user = True
    r6_arm.animation_data.action = act

    pb = r6_arm.pose.bones
    prev_quats: dict[str, Quaternion] = {}

    bpy.context.scene.frame_set(f_start)
    bpy.context.view_layer.update()
    hips_z0 = world_pos(mixamo_arm, b_hips).z
    # Escala aproximada Mixamo -> R6 (perna ~0.9m -> 2.0 studs)
    leg_len_m = max(0.2, (world_pos(mixamo_arm, b_rleg) - world_pos(mixamo_arm, b_rfoot)).length)
    scale_to_r6 = 2.0 / leg_len_m

    # Armazena dados convertidos para gerar o módulo Luau (R6 Motor6D.Transform!)
    luau_frames = []

    for f in range(f_start, f_end + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()

        p_hips = world_pos(mixamo_arm, b_hips)
        p_neck = world_pos(mixamo_arm, b_neck)
        p_head_t = world_pos(mixamo_arm, b_head, use_tail=True)
        p_rsh = world_pos(mixamo_arm, b_rarm)
        p_lsh = world_pos(mixamo_arm, b_larm)
        p_rhand = world_pos(mixamo_arm, b_rhand)
        p_lhand = world_pos(mixamo_arm, b_lhand)
        p_rhip = world_pos(mixamo_arm, b_rleg)
        p_rfoot = world_pos(mixamo_arm, b_rfoot)
        p_lhip = world_pos(mixamo_arm, b_lleg)
        p_lfoot = world_pos(mixamo_arm, b_lfoot)

        # Direção para frente do tronco = (LeftShoulder - RightShoulder) x Up
        up_torso = (p_neck - p_hips).normalized()
        left_vec = (p_lsh - p_rsh).normalized()
        fwd_torso = up_torso.cross(left_vec).normalized()

        # Root Z bounce (mantém X, Y no lugar para combate limpo no Roblox)
        dz = max(-0.6, min(0.8, (p_hips.z - hips_z0) * scale_to_r6))
        pb["HumanoidRootPart"].location = Vector((0.0, dz, 0.0))  # bone Y é +Z world!
        pb["HumanoidRootPart"].keyframe_insert(data_path="location", frame=f)
        pb["HumanoidRootPart"].rotation_mode = "QUATERNION"
        pb["HumanoidRootPart"].rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb["HumanoidRootPart"].keyframe_insert(data_path="rotation_quaternion", frame=f)

        # Torso (bone Y = up_torso, bone Z = fwd_torso)
        m_torso = basis_from_y_and_fwd(up_torso, fwd_torso)
        q_torso = set_bone_world_rot(r6_arm, pb, "Torso", m_torso, prev_quats, f)

        # Head
        up_head = (p_head_t - p_neck).normalized()
        m_head = basis_from_y_and_fwd(up_head, fwd_torso)
        q_head = set_bone_world_rot(r6_arm, pb, "Head", m_head, prev_quats, f)

        # RightArm (bone Y aponta do ombro para a mão!)
        dir_ra = (p_rhand - p_rsh).normalized()
        m_ra = basis_from_y_and_fwd(dir_ra, fwd_torso)
        q_ra = set_bone_world_rot(r6_arm, pb, "RightArm", m_ra, prev_quats, f)

        # LeftArm
        dir_la = (p_lhand - p_lsh).normalized()
        m_la = basis_from_y_and_fwd(dir_la, fwd_torso)
        q_la = set_bone_world_rot(r6_arm, pb, "LeftArm", m_la, prev_quats, f)

        # RightLeg
        dir_rl = (p_rfoot - p_rhip).normalized()
        m_rl = basis_from_y_and_fwd(dir_rl, fwd_torso)
        q_rl = set_bone_world_rot(r6_arm, pb, "RightLeg", m_rl, prev_quats, f)

        # LeftLeg
        dir_ll = (p_lfoot - p_lhip).normalized()
        m_ll = basis_from_y_and_fwd(dir_ll, fwd_torso)
        q_ll = set_bone_world_rot(r6_arm, pb, "LeftLeg", m_ll, prev_quats, f)

        # WeaponGrip fica reto na mão (identidade)
        pb["WeaponGrip"].rotation_mode = "QUATERNION"
        pb["WeaponGrip"].rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb["WeaponGrip"].keyframe_insert(data_path="rotation_quaternion", frame=f)

        # Converte matrizes locais dos ossos para Euler XYZ em graus (espaço Blender world) para exportar pro Luau
        def bone_local_euler_deg(bname: str):
            b = pb[bname]
            rest = b.bone.matrix_local.to_3x3()
            loc_mat = b.rotation_quaternion.to_matrix()
            w_mat = rest @ loc_mat @ rest.inverted()
            e = w_mat.to_euler("YXZ")
            # pitchX, rollY, yawZ em graus
            return (round(math.degrees(e.x), 1), round(math.degrees(e.y), 1), round(math.degrees(e.z), 1))

        luau_frames.append({
            "f": f - f_start,
            "dz": round(dz, 3),
            "Torso": bone_local_euler_deg("Torso"),
            "Head": bone_local_euler_deg("Head"),
            "RightArm": bone_local_euler_deg("RightArm"),
            "LeftArm": bone_local_euler_deg("LeftArm"),
            "RightLeg": bone_local_euler_deg("RightLeg"),
            "LeftLeg": bone_local_euler_deg("LeftLeg"),
        })

    # 4. Remove o boneco Mixamo original para deixar só o R6 + Espada limpos no preview!
    for o in mixamo_objs:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)

    bpy.context.scene.frame_start = f_start
    bpy.context.scene.frame_end = f_end
    bpy.context.scene.render.fps = 30

    proj_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out_dir = os.path.join(proj_root, "assets", "blend", "animations")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(out_dir, f"{args.name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[retarget_mixamo_to_r6] Saved blend: {blend_path}")

    # 5. Gera módulo Luau src/ReplicatedStorage/Utility/MixamoSwordM1Anims.luau
    # Divide o combo em 3 golpes (ou 4 se >= 80 frames) de forma uniforme
    total = len(luau_frames)
    num_hits = 4 if total >= 80 else 3
    step = max(1, total // num_hits)

    luau_lines = [
        "--!strict",
        "-- MixamoSwordM1Anims.luau",
        "-- Gerado automaticamente a partir de 'One Hand Sword Combo.fbx' (Mixamo -> R6).",
        "",
        "local KeyframeSequenceProvider = game:GetService(\"KeyframeSequenceProvider\")",
        "",
        "local MixamoSwordM1Anims = {}",
        "",
        "local C0_ROOT = CFrame.Angles(-math.pi / 2, 0, math.pi)",
        "local C0_NECK = CFrame.Angles(-math.pi / 2, 0, math.pi)",
        "local C0_RIGHT = CFrame.Angles(0, math.pi / 2, 0)",
        "local C0_LEFT = CFrame.Angles(0, -math.pi / 2, 0)",
        "",
        "local function fromBlenderEuler(pitchX: number, rollY: number, yawZ: number): CFrame",
        "\treturn CFrame.fromEulerAnglesYXZ(-math.rad(pitchX), math.rad(yawZ), math.rad(rollY))",
        "end",
        "",
        "local function toMotorCF(c0Rot: CFrame, e: { number }, posOffset: Vector3?): CFrame",
        "\tlocal rot = c0Rot:Inverse() * fromBlenderEuler(e[1], e[2], e[3]) * c0Rot",
        "\tif posOffset then",
        "\t\treturn CFrame.new(c0Rot:Inverse() * posOffset) * rot",
        "\tend",
        "\treturn rot",
        "end",
        "",
        "local function makePose(name: string, cf: CFrame): Pose",
        "\tlocal p = Instance.new(\"Pose\")",
        "\tp.Name = name",
        "\tp.CFrame = cf",
        "\tp.Weight = 1",
        "\tp.EasingStyle = Enum.PoseEasingStyle.Linear",
        "\tp.EasingDirection = Enum.PoseEasingDirection.InOut",
        "\treturn p",
        "end",
        "",
        "local FRAMES: { { any } } = {",
    ]
    # Amostra a cada 2 frames para manter o arquivo compacto e suave (15Hz interpolado linearmente)
    for idx in range(0, total, 2):
        fr = luau_frames[idx]
        luau_lines.append(
            f"\t{{{fr['f']}, {fr['dz']}, {{{fr['Torso'][0]},{fr['Torso'][1]},{fr['Torso'][2]}}}, "
            f"{{{fr['Head'][0]},{fr['Head'][1]},{fr['Head'][2]}}}, "
            f"{{{fr['RightArm'][0]},{fr['RightArm'][1]},{fr['RightArm'][2]}}}, "
            f"{{{fr['LeftArm'][0]},{fr['LeftArm'][1]},{fr['LeftArm'][2]}}}, "
            f"{{{fr['RightLeg'][0]},{fr['RightLeg'][1]},{fr['RightLeg'][2]}}}, "
            f"{{{fr['LeftLeg'][0]},{fr['LeftLeg'][1]},{fr['LeftLeg'][2]}}}}},"
        )
    luau_lines += [
        "}",
        "",
        "local cachedIds: { string }? = nil",
        "",
        "local function buildClip(name: string, startIdx: number, endIdx: number): string?",
        "\tlocal kfs = Instance.new(\"KeyframeSequence\")",
        "\tkfs.Name = name",
        "\tkfs.Loop = false",
        "\tkfs.Priority = Enum.AnimationPriority.Action3",
        "\tlocal baseFrame = FRAMES[startIdx][1] :: number",
        "\tfor i = startIdx, endIdx do",
        "\t\tlocal fr = FRAMES[i]",
        "\t\tlocal kf = Instance.new(\"Keyframe\")",
        "\t\tkf.Name = \"KF_\" .. tostring(i)",
        "\t\tkf.Time = ((fr[1] :: number) - baseFrame) / 30",
        "\t\tlocal hrp = makePose(\"HumanoidRootPart\", CFrame.identity)",
        "\t\tlocal torso = makePose(\"Torso\", toMotorCF(C0_ROOT, fr[3], Vector3.new(0, fr[2] :: number, 0)))",
        "\t\tlocal head = makePose(\"Head\", toMotorCF(C0_NECK, fr[4]))",
        "\t\tlocal ra = makePose(\"Right Arm\", toMotorCF(C0_RIGHT, fr[5]))",
        "\t\tlocal la = makePose(\"Left Arm\", toMotorCF(C0_LEFT, fr[6]))",
        "\t\tlocal rl = makePose(\"Right Leg\", toMotorCF(C0_RIGHT, fr[7]))",
        "\t\tlocal ll = makePose(\"Left Leg\", toMotorCF(C0_LEFT, fr[8]))",
        "\t\thead.Parent = torso",
        "\t\tra.Parent = torso",
        "\t\tla.Parent = torso",
        "\t\trl.Parent = torso",
        "\t\tll.Parent = torso",
        "\t\ttorso.Parent = hrp",
        "\t\thrp.Parent = kf",
        "\t\tkf.Parent = kfs",
        "\tend",
        "\tlocal ok, id = pcall(function()",
        "\t\treturn KeyframeSequenceProvider:RegisterKeyframeSequence(kfs)",
        "\tend)",
        "\tkfs:Destroy()",
        "\tif ok and type(id) == \"string\" and id ~= \"\" then",
        "\t\treturn id",
        "\tend",
        "\treturn nil",
        "end",
        "",
        "function MixamoSwordM1Anims.GetM1Ids(): { string }",
        "\tif cachedIds then return cachedIds end",
        "\tlocal out: { string } = {}",
        "\tlocal n = #FRAMES",
        f"\tlocal hits = {num_hits}",
        "\tlocal chunk = math.max(2, math.floor(n / hits))",
        "\tfor h = 1, hits do",
        "\t\tlocal s = (h - 1) * chunk + 1",
        "\t\tlocal e = if h == hits then n else math.min(n, h * chunk)",
        "\t\tlocal id = buildClip(\"MixamoSword_M1_\" .. tostring(h), s, e)",
        "\t\tif id then table.insert(out, id) end",
        "\tend",
        "\tcachedIds = out",
        "\treturn out",
        "end",
        "",
        "return MixamoSwordM1Anims",
    ]

    luau_path = os.path.join(proj_root, "src", "ReplicatedStorage", "Utility", "MixamoSwordM1Anims.luau")
    with open(luau_path, "w", encoding="utf-8") as fp:
        fp.write("\n".join(luau_lines) + "\n")
    print(f"[retarget_mixamo_to_r6] Saved Luau: {luau_path} ({total} frames -> {num_hits} M1 hits)")


if __name__ == "__main__":
    main()
