"""
build_r15_locomotion.py — Animações realistas e articuladas de Locomoção em Rig R15
(joelhos dobrando no impulso/recuperação, cotovelos flexionados de velocista, cintura/quadril e pés)
para o Catalog RNG.

Convenção Anatômica R15 (Frente = -Y, Cima = +Z):
  - Lado DIREITO anatômico = -X | Lado ESQUERDO anatômico = +X
  - Pitch +X: inclina tronco (+Z) p/ frente (-Y); dobra joelho (-Z) p/ trás (+Y); puxa coxa/braço p/ trás (+Y)
  - Pitch -X: dobra cotovelo (-Z) p/ frente (-Y); levanta coxa/braço p/ frente (-Y)

Clips gerados (todos em loop perfeito, 30 FPS):
  1. Run_Loop    (18 frames = 0.60s) — Corrida atlética realista com joelhos, cotovelos e quadril
  2. Walk_Loop   (32 frames = 1.07s) — Caminhada natural com flexão de joelho e balanço suave
  3. Idle_Breath (48 frames = 1.60s) — Postura base articulada respirando

Uso no Blender:
  blender --background --factory-startup --python assets/scripts/build_r15_locomotion.py
"""

import math
import os

import bmesh  # type: ignore
import bpy  # type: ignore
from mathutils import Matrix, Quaternion, Vector  # type: ignore


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name: str, rgba: tuple[float, float, float, float], metallic: float = 0.04, roughness: float = 0.60):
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


def create_r15_face_mesh(mat):
    """Rosto clássico do Roblox na face FRONTAL (-Y) da cabeça R15."""
    bm = bmesh.new()
    front_y = -0.585
    for ex in (-0.21, 0.21):
        xf = Matrix.Translation(Vector((ex, front_y, 4.70))) @ Matrix.Diagonal((0.12, 0.04, 0.17, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    smile_segs = [
        (-0.22, 4.42, 0.14, 0.06, math.radians(-26)),
        (0.00, 4.37, 0.26, 0.06, 0.0),
        (0.22, 4.42, 0.14, 0.06, math.radians(26)),
    ]
    for sx, sz, sw, sh, ang in smile_segs:
        xf = Matrix.Translation(Vector((sx, front_y, sz))) @ Matrix.Rotation(ang, 4, "Y") @ Matrix.Diagonal((sw, 0.04, sh, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=xf)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    apply_box_uvs(bm)
    me = bpy.data.meshes.new("R15_Face")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("R15_Face", me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def build_r15_armature():
    """Rig R15 articulado (15 ossos reais: LowerTorso, UpperTorso, Head, Upper/LowerArms, Upper/LowerLegs, Feet)."""
    arm_data = bpy.data.armatures.new("R15_Rig_Data")
    arm_obj = bpy.data.objects.new("R15_Rig", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, roll_align=(0, -1, 0)):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent:
            b.parent = parent
            b.use_connect = False
        if roll_align is not None:
            b.align_roll(Vector(roll_align))
        return b

    root = add_bone("HumanoidRootPart", (0, 0, 0.0), (0, 0, 1.0))
    lower_torso = add_bone("LowerTorso", (0, 0, 2.00), (0, 0, 2.55), parent=root)
    upper_torso = add_bone("UpperTorso", (0, 0, 2.55), (0, 0, 3.95), parent=lower_torso)
    add_bone("Head", (0, 0, 3.95), (0, 0, 5.05), parent=upper_torso)

    # Braço Direito (-X)
    r_uarm = add_bone("RightUpperArm", (-1.42, 0, 3.78), (-1.42, 0, 2.95), parent=upper_torso)
    add_bone("RightLowerArm", (-1.42, 0, 2.95), (-1.42, 0, 2.02), parent=r_uarm)

    # Braço Esquerdo (+X)
    l_uarm = add_bone("LeftUpperArm", (1.42, 0, 3.78), (1.42, 0, 2.95), parent=upper_torso)
    add_bone("LeftLowerArm", (1.42, 0, 2.95), (1.42, 0, 2.02), parent=l_uarm)

    # Perna Direita (-X)
    r_uleg = add_bone("RightUpperLeg", (-0.50, 0, 2.00), (-0.50, 0, 1.08), parent=lower_torso)
    r_lleg = add_bone("RightLowerLeg", (-0.50, 0, 1.08), (-0.50, 0, 0.28), parent=r_uleg)
    add_bone("RightFoot", (-0.50, 0, 0.28), (-0.50, -0.55, 0.08), parent=r_lleg, roll_align=(0, 0, 1))

    # Perna Esquerda (+X)
    l_uleg = add_bone("LeftUpperLeg", (0.50, 0, 2.00), (0.50, 0, 1.08), parent=lower_torso)
    l_lleg = add_bone("LeftLowerLeg", (0.50, 0, 1.08), (0.50, 0, 0.28), parent=l_uleg)
    add_bone("LeftFoot", (0.50, 0, 0.28), (0.50, -0.55, 0.08), parent=l_lleg, roll_align=(0, 0, 1))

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


def world_loc_to_bone_loc(pose_bone, world_delta: tuple[float, float, float]) -> Vector:
    rest = pose_bone.bone.matrix_local.to_3x3()
    return rest.inverted() @ Vector(world_delta)


def build_action(arm_obj, action_name: str, cycle_frames: int, pose_fn):
    action = bpy.data.actions.new(name=action_name)
    action.use_fake_user = True
    if arm_obj.animation_data is None:
        arm_obj.animation_data_create()
    arm_obj.animation_data.action = action

    prev_quats: dict[str, Quaternion] = {}
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"

    for i in range(cycle_frames + 1):
        frame = 1 + i
        phase = (i % cycle_frames) / float(cycle_frames) * 2.0 * math.pi
        poses = pose_fn(phase)

        for bone_name, spec in poses.items():
            pb = arm_obj.pose.bones[bone_name]
            rot = spec.get("rot", (0.0, 0.0, 0.0))
            loc = spec.get("loc", None)

            q = world_rot_to_bone_quat(pb, rot[0], rot[1], rot[2])
            if bone_name in prev_quats and q.dot(prev_quats[bone_name]) < 0.0:
                q = -q
            prev_quats[bone_name] = q.copy()

            pb.rotation_quaternion = q
            pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
            if loc is not None:
                pb.location = world_loc_to_bone_loc(pb, loc)
                pb.keyframe_insert(data_path="location", frame=frame)

    if hasattr(action, "fcurves"):
        for fc in action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"

    return action


def sprint_leg_angles(p: float) -> tuple[float, float, float]:
    """
    Biomecânica real de corrida para uma perna na fase p (0..2pi):
      p=0       : Contato (coxa à frente, joelho amortecendo leve)
      p=pi/2    : Impulso / Toe-off (coxa para trás, joelho estendido, pé empurrando)
      p=pi      : Recuperação / Heel-kick (joelho DOBRADO até ~102° chutando atrás)
      p=3*pi/2  : High-Knee Drive (joelho alto à frente preparando a próxima pisada)
    Retorna (hip_pitch, knee_pitch_pos_back, foot_pitch).
    """
    # Coxa: -pitch = frente, +pitch = trás
    hip = -56.0 * math.cos(p + 0.35) + 4.0 * math.sin(2.0 * p) + 4.0

    # Joelho: SEMPRE >= 0 (+pitch dobra canela para trás +Y).
    # Pico de dobra (~100°) na recuperação (p ~ 1.15*pi), mínimo (~10°) no impulso/contato.
    knee_wave = 0.5 * (1.0 - math.cos(p - 0.55))
    knee = 10.0 + 92.0 * (knee_wave ** 1.35)

    # Pé: dorsiflexão no contato (-14°), plantarflexão forte no push-off (+34°)
    foot = 24.0 * math.sin(p) - 10.0 * math.cos(p)
    return hip, knee, foot


def run_pose(phase: float) -> dict:
    """Corrida atlética articulada R15 (18 frames = 0.60s)."""
    s = math.sin(phase)
    c = math.cos(phase)
    s2 = math.sin(2.0 * phase)
    c2 = math.cos(2.0 * phase)

    # Double-bob realista: abaixa na absorção do impacto, sobe no voo
    bob_z = 0.04 + 0.24 * (-c2) - 0.05 * s2
    surge_y = -0.10 * (-c2)
    sway_x = -0.09 * c

    r_hip, r_knee, r_foot = sprint_leg_angles(phase)
    l_hip, l_knee, l_foot = sprint_leg_angles(phase + math.pi)

    # Braços de velocista (opostos às pernas, cotovelo sempre dobrado para frente -pitch!)
    r_uarm_pitch = 56.0 * math.cos(phase + 0.35) + 6.0
    l_uarm_pitch = -56.0 * math.cos(phase + 0.35) + 6.0
    # Cotovelo dobra mais (-105°) quando o braço sobe à frente e abre um pouco (-72°) atrás
    r_elbow = -88.0 - 20.0 * max(0.0, -math.cos(phase + 0.35)) + 16.0 * max(0.0, math.cos(phase + 0.35))
    l_elbow = -88.0 - 20.0 * max(0.0, math.cos(phase + 0.35)) + 16.0 * max(0.0, -math.cos(phase + 0.35))

    r_uarm_roll = 12.0 + 4.0 * (-c)
    l_uarm_roll = -12.0 - 4.0 * c
    r_uarm_yaw = -16.0 * max(0.0, -c)
    l_uarm_yaw = 16.0 * max(0.0, c)

    # Pelve (LowerTorso) e Coluna/Peito (UpperTorso) com contra-torção natural
    pelvis_pitch = 12.0 + 2.5 * (-c2)
    pelvis_yaw = 10.0 * c
    pelvis_roll = -5.5 * c

    chest_pitch = 16.0 + 3.0 * (-c2)
    chest_yaw = -24.0 * c
    chest_roll = 8.0 * c

    # Cabeça focada à frente compensando pelve + peito
    head_pitch = -22.0 - 2.5 * (-c2)
    head_yaw = 14.0 * c
    head_roll = -2.5 * c

    return {
        "HumanoidRootPart": {"loc": (sway_x, surge_y, bob_z), "rot": (0.0, 0.0, 0.0)},
        "LowerTorso": {"rot": (pelvis_pitch, pelvis_roll, pelvis_yaw)},
        "UpperTorso": {"rot": (chest_pitch, chest_roll, chest_yaw)},
        "Head": {"rot": (head_pitch, head_roll, head_yaw)},
        "RightUpperLeg": {"rot": (r_hip, 3.0, 0.0)},
        "RightLowerLeg": {"rot": (r_knee, 0.0, 0.0)},
        "RightFoot": {"rot": (r_foot, 0.0, 0.0)},
        "LeftUpperLeg": {"rot": (l_hip, -3.0, 0.0)},
        "LeftLowerLeg": {"rot": (l_knee, 0.0, 0.0)},
        "LeftFoot": {"rot": (l_foot, 0.0, 0.0)},
        "RightUpperArm": {"rot": (r_uarm_pitch, r_uarm_roll, r_uarm_yaw)},
        "RightLowerArm": {"rot": (r_elbow, 0.0, 0.0)},
        "LeftUpperArm": {"rot": (l_uarm_pitch, l_uarm_roll, l_uarm_yaw)},
        "LeftLowerArm": {"rot": (l_elbow, 0.0, 0.0)},
    }


def walk_leg_angles(p: float) -> tuple[float, float, float]:
    hip = -28.0 * math.cos(p + 0.2) + 2.0
    knee_wave = 0.5 * (1.0 - math.cos(p - 0.65))
    knee = 4.0 + 46.0 * (knee_wave ** 1.5)
    foot = 14.0 * math.sin(p) - 6.0 * math.cos(p)
    return hip, knee, foot


def walk_pose(phase: float) -> dict:
    """Caminhada articulada natural R15 (32 frames = 1.07s)."""
    c = math.cos(phase)
    c2 = math.cos(2.0 * phase)

    bob_z = 0.01 + 0.07 * (-c2)
    sway_x = -0.07 * c

    r_hip, r_knee, r_foot = walk_leg_angles(phase)
    l_hip, l_knee, l_foot = walk_leg_angles(phase + math.pi)

    r_uarm_pitch = 22.0 * c + 2.0
    l_uarm_pitch = -22.0 * c + 2.0
    r_elbow = -18.0 - 14.0 * max(0.0, -c)
    l_elbow = -18.0 - 14.0 * max(0.0, c)

    return {
        "HumanoidRootPart": {"loc": (sway_x, 0.0, bob_z), "rot": (0.0, 0.0, 0.0)},
        "LowerTorso": {"rot": (2.5, -2.5 * c, 5.0 * c)},
        "UpperTorso": {"rot": (3.5 + 1.0 * (-c2), 3.0 * c, -10.0 * c)},
        "Head": {"rot": (-4.5, -1.0 * c, 5.0 * c)},
        "RightUpperLeg": {"rot": (r_hip, 1.5, 0.0)},
        "RightLowerLeg": {"rot": (r_knee, 0.0, 0.0)},
        "RightFoot": {"rot": (r_foot, 0.0, 0.0)},
        "LeftUpperLeg": {"rot": (l_hip, -1.5, 0.0)},
        "LeftLowerLeg": {"rot": (l_knee, 0.0, 0.0)},
        "LeftFoot": {"rot": (l_foot, 0.0, 0.0)},
        "RightUpperArm": {"rot": (r_uarm_pitch, 5.0, 0.0)},
        "RightLowerArm": {"rot": (r_elbow, 0.0, 0.0)},
        "LeftUpperArm": {"rot": (l_uarm_pitch, -5.0, 0.0)},
        "LeftLowerArm": {"rot": (l_elbow, 0.0, 0.0)},
    }


def idle_pose(phase: float) -> dict:
    """Respiração articulada em postura pronta (48 frames = 1.60s)."""
    s = math.sin(phase)
    c = math.cos(phase)

    return {
        "HumanoidRootPart": {"loc": (0.0, 0.0, 0.03 * s), "rot": (0.0, 0.0, 0.0)},
        "LowerTorso": {"rot": (2.0, 0.5 * c, -6.0)},
        "UpperTorso": {"rot": (2.5 + 1.5 * s, 0.8 * c, -4.0 + 1.0 * c)},
        "Head": {"rot": (-3.0 - 1.0 * s, -0.5 * c, 10.0 - 1.0 * c)},
        "RightUpperLeg": {"rot": (-8.0, 4.0, -5.0)},
        "RightLowerLeg": {"rot": (12.0, 0.0, 0.0)},
        "RightFoot": {"rot": (-4.0, 0.0, 0.0)},
        "LeftUpperLeg": {"rot": (6.0, -4.0, 5.0)},
        "LeftLowerLeg": {"rot": (8.0, 0.0, 0.0)},
        "LeftFoot": {"rot": (-10.0, 0.0, 0.0)},
        "RightUpperArm": {"rot": (6.0 + 2.0 * s, 9.0 + 1.5 * s, -4.0)},
        "RightLowerArm": {"rot": (-28.0 - 3.0 * s, 0.0, 0.0)},
        "LeftUpperArm": {"rot": (-4.0 - 2.0 * s, -9.0 - 1.5 * s, 4.0)},
        "LeftLowerArm": {"rot": (-24.0 - 3.0 * s, 0.0, 0.0)},
    }


def main():
    clear_scene()

    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 18

    mat_skin = make_mat("R15_Skin", (0.96, 0.84, 0.44, 1.0), metallic=0.02, roughness=0.55)
    mat_torso = make_mat("R15_Torso", (0.18, 0.46, 0.82, 1.0), metallic=0.05, roughness=0.56)
    mat_belt = make_mat("R15_Belt", (0.14, 0.34, 0.64, 1.0), metallic=0.08, roughness=0.60)
    mat_legs = make_mat("R15_Legs", (0.14, 0.17, 0.23, 1.0), metallic=0.05, roughness=0.64)
    mat_shoes = make_mat("R15_Shoes", (0.09, 0.11, 0.15, 1.0), metallic=0.08, roughness=0.52)
    mat_face = make_mat("R15_FaceInk", (0.06, 0.07, 0.09, 1.0), metallic=0.0, roughness=0.4)

    arm_obj = build_r15_armature()

    # Geometria R15 articulada (5.0 studs, segmentos limpos com bevel)
    parts = [
        ("R15_LowerTorso", (1.94, 0.98, 0.58), (0.0, 0.0, 2.28), mat_belt, "LowerTorso"),
        ("R15_UpperTorso", (2.00, 1.02, 1.42), (0.0, 0.0, 3.26), mat_torso, "UpperTorso"),
        ("R15_Head", (1.18, 1.15, 1.15), (0.0, 0.0, 4.56), mat_skin, "Head"),
        ("R15_RightUpperArm", (0.94, 0.94, 0.96), (-1.45, 0.0, 3.40), mat_skin, "RightUpperArm"),
        ("R15_RightLowerArm", (0.88, 0.88, 0.96), (-1.45, 0.0, 2.48), mat_skin, "RightLowerArm"),
        ("R15_LeftUpperArm", (0.94, 0.94, 0.96), (1.45, 0.0, 3.40), mat_skin, "LeftUpperArm"),
        ("R15_LeftLowerArm", (0.88, 0.88, 0.96), (1.45, 0.0, 2.48), mat_skin, "LeftLowerArm"),
        ("R15_RightUpperLeg", (0.94, 0.96, 0.98), (-0.50, 0.0, 1.54), mat_legs, "RightUpperLeg"),
        ("R15_RightLowerLeg", (0.88, 0.90, 0.86), (-0.50, 0.0, 0.68), mat_legs, "RightLowerLeg"),
        ("R15_RightFoot", (0.88, 1.08, 0.30), (-0.50, -0.06, 0.15), mat_shoes, "RightFoot"),
        ("R15_LeftUpperLeg", (0.94, 0.96, 0.98), (0.50, 0.0, 1.54), mat_legs, "LeftUpperLeg"),
        ("R15_LeftLowerLeg", (0.88, 0.90, 0.86), (0.50, 0.0, 0.68), mat_legs, "LeftLowerLeg"),
        ("R15_LeftFoot", (0.88, 1.08, 0.30), (0.50, -0.06, 0.15), mat_shoes, "LeftFoot"),
    ]
    for name, size, center, mat, bone in parts:
        obj = create_box_mesh(name, size, center, mat, bevel=0.04)
        parent_to_bone(obj, arm_obj, bone)

    face_obj = create_r15_face_mesh(mat_face)
    parent_to_bone(face_obj, arm_obj, "Head")

    build_action(arm_obj, "Idle_Breath", 48, idle_pose)
    build_action(arm_obj, "Walk_Loop", 32, walk_pose)
    run_action = build_action(arm_obj, "Run_Loop", 18, run_pose)
    arm_obj.animation_data.action = run_action

    scene.frame_start = 1
    scene.frame_end = 18
    scene.frame_set(1)

    out_path = os.path.abspath("assets/blend/animations/r15_locomotion.blend")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print(f"[build_r15_locomotion] Saved {out_path} with actions: Run_Loop (18f), Walk_Loop (32f), Idle_Breath (48f)")


if __name__ == "__main__":
    main()
