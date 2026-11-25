"""
build_r6_locomotion.py — Animações autorais de Locomoção R6 (Correr, Andar e Idle)
no estilo Battlegrounds / Anime moderno para o Catalog RNG.

Convenção Anatômica R6 (Frente = -Y, Cima = +Z):
  - Lado DIREITO anatômico = -X (RightArm, RightLeg)
  - Lado ESQUERDO anatômico = +X (LeftArm, LeftLeg)
  - Pitch +X: inclina tronco (+Z) para frente (-Y); puxa braço/perna (-Z) para trás (+Y)
  - Pitch -X: puxa braço/perna (-Z) para frente (-Y)

Clips gerados (todos em loop perfeito, 30 FPS):
  1. Run_Loop    (24 frames = 0.80s) — Corrida atlética estilo Battlegrounds
  2. Walk_Loop   (32 frames = 1.07s) — Caminhada confiante com peso corporal
  3. Idle_Breath (48 frames = 1.60s) — Postura base respirando

Uso no Blender:
  blender --background --factory-startup --python assets/scripts/build_r6_locomotion.py
"""

import math
import os

import bmesh  # type: ignore
import bpy  # type: ignore
from mathutils import Matrix, Quaternion, Vector  # type: ignore


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name: str, rgba: tuple[float, float, float, float], metallic: float = 0.04, roughness: float = 0.62):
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
    """Rosto clássico do Roblox na face FRONTAL (-Y) da cabeça R6."""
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
    add_bone("RightArm", (-1.25, 0, 3.75), (-1.25, 0, 2.05), parent=torso, roll_align=(0, -1, 0))
    add_bone("LeftArm", (1.25, 0, 3.75), (1.25, 0, 2.05), parent=torso, roll_align=(0, -1, 0))
    add_bone("RightLeg", (-0.5, 0, 2.0), (-0.5, 0, 0.0), parent=root, roll_align=(0, -1, 0))
    add_bone("LeftLeg", (0.5, 0, 2.0), (0.5, 0, 0.0), parent=root, roll_align=(0, -1, 0))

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
    """Cria uma Action em loop perfeito (frame 1 == frame cycle_frames + 1) com continuidade de quaternion."""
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

    # Garante curvas suaves Bezier
    if hasattr(action, "fcurves"):
        for fc in action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"

    return action


def run_pose(phase: float) -> dict:
    """
    Reprodução fiel da referência "Ironveil Movement — DefaultRun" (R6, 18 frames @ 30fps = 0.60s):
    - Ciclo observado em F8..F16 (front.mp4):
      • Fases de Passagem / Contato (F9, F13, F16):
        - Compressão vertical profunda (personagem agacha baixo, bob_z mínimo)
        - Pernas sobem/encolhem forte no quadril (+Z) simulando joelho dobrado sob o tronco
        - Braços descem limpos ao lado do corpo; tronco inclina um pouco mais à frente
      • Fases de Voo / Extensão Máxima (F8, F11, F15):
        - Impulso elástico para cima (bob_z pico)
        - Perna da frente estende forte à frente (-66°) e perna de trás chuta atrás (+64°)
        - Braço oposto soca forte à frente (-72°) com leve rotação para fora/dentro; braço traseiro
          sobe alto para trás (+74°) abrindo levemente atrás do ombro (silhueta idêntica a F11/F15)
        - Tronco com inclinação frontal firme (+30° a +35°), contra-torção (±20° yaw) e banking (±9° roll)
        - Cabeça super estável, nivelada e olhando reto para frente (-26° counter-pitch)
    """
    s = math.sin(phase)
    c = math.cos(phase)
    s2 = math.sin(2.0 * phase)
    c2 = math.cos(2.0 * phase)

    # F8/F14 (s = +1): perna direita à frente, braço esquerdo à frente
    # F9/F13 (s = 0, c2 = +1): compressão/passagem baixa (pernas recolhidas no quadril!)
    # F11/F15 (s = -1): perna esquerda à frente, braço direito à frente
    # Squash/Flight: c2 = +1 nas passagens (s=0), c2 = -1 nos picos de extensão (|s|=1)
    squash = max(0.0, c2)          # 1.0 em F9/F13 (passagem baixa)
    flight = max(0.0, -c2)         # 1.0 em F11/F15 (voo/extensão)

    # Curva elástica de passada
    stride = s + 0.14 * math.sin(3.0 * phase)

    # Vertical bounce marcante (baixa bem em F9/F13, sobe elástico em F11/F15)
    bob_z = -0.10 + 0.34 * flight - 0.18 * squash - 0.03 * s2
    surge_y = -0.10 * flight + 0.08 * squash
    sway_x = -0.11 * s

    # Pernas: na passagem (squash), ambas sobem no quadril (+Z) dando o visual compacto de F9/F13;
    # na extensão (flight), a perna dianteira avança (-66°) e a traseira estende atrás (+64°).
    r_pass = max(0.0, c) ** 1.15
    l_pass = max(0.0, -c) ** 1.15

    r_leg_loc = (
        0.04 * r_pass,
        -0.20 * r_pass - 0.10 * max(0.0, s),
        0.38 * squash + 0.16 * r_pass - 0.04 * flight,
    )
    l_leg_loc = (
        -0.04 * l_pass,
        -0.20 * l_pass - 0.10 * max(0.0, -s),
        0.38 * squash + 0.16 * l_pass - 0.04 * flight,
    )

    r_leg_pitch = -66.0 * stride + 4.0
    l_leg_pitch = 66.0 * stride + 4.0
    r_leg_roll = 4.0 + 3.5 * c
    l_leg_roll = -4.0 + 3.5 * c
    r_leg_yaw = -6.0 * max(0.0, s)
    l_leg_yaw = 6.0 * max(0.0, -s)

    # Braços idênticos a F10-F11 / F14-F15:
    # Braço à frente soca alto (-72°) com deslocamento frontal; braço atrás abre alto (+74°) atrás do ombro!
    r_arm_fwd = max(0.0, -s)
    r_arm_bwd = max(0.0, s)
    l_arm_fwd = max(0.0, s)
    l_arm_bwd = max(0.0, -s)

    r_arm_loc = (
        0.10 * r_arm_fwd - 0.08 * r_arm_bwd,
        -0.24 * r_arm_fwd + 0.20 * r_arm_bwd,
        0.14 * r_arm_fwd + 0.04 * r_arm_bwd - 0.04 * squash,
    )
    l_arm_loc = (
        -0.10 * l_arm_fwd + 0.08 * l_arm_bwd,
        -0.24 * l_arm_fwd + 0.20 * l_arm_bwd,
        0.14 * l_arm_fwd + 0.04 * l_arm_bwd - 0.04 * squash,
    )

    r_arm_pitch = 73.0 * stride + 2.0
    l_arm_pitch = -73.0 * stride + 2.0
    r_arm_roll = 10.0 + 10.0 * r_arm_bwd + 4.0 * r_arm_fwd
    l_arm_roll = -10.0 - 10.0 * l_arm_bwd - 4.0 * l_arm_fwd
    r_arm_yaw = -16.0 * r_arm_fwd + 10.0 * r_arm_bwd
    l_arm_yaw = 16.0 * l_arm_fwd - 10.0 * l_arm_bwd

    # Tronco: inclina mais na compressão (+35°), abre leve no voo (+28°), contra-rotação firme (±20°)
    torso_pitch = 29.0 + 6.0 * squash
    torso_yaw = -20.0 * s
    torso_roll = 9.0 * s

    # Cabeça super estável e nivelada (igual ao sorriso reto em F8..F16)
    head_pitch = -24.0 - 4.0 * squash
    head_yaw = 15.0 * s
    head_roll = -7.0 * s
    head_loc = (0.0, -0.06, -0.02 + 0.03 * flight)

    return {
        "HumanoidRootPart": {"loc": (sway_x, surge_y, bob_z), "rot": (0.0, 0.0, 0.0)},
        "Torso": {"rot": (torso_pitch, torso_roll, torso_yaw)},
        "Head": {"loc": head_loc, "rot": (head_pitch, head_roll, head_yaw)},
        "RightLeg": {"loc": r_leg_loc, "rot": (r_leg_pitch, r_leg_roll, r_leg_yaw)},
        "LeftLeg": {"loc": l_leg_loc, "rot": (l_leg_pitch, l_leg_roll, l_leg_yaw)},
        "RightArm": {"loc": r_arm_loc, "rot": (r_arm_pitch, r_arm_roll, r_arm_yaw)},
        "LeftArm": {"loc": l_arm_loc, "rot": (l_arm_pitch, l_arm_roll, l_arm_yaw)},
    }


def walk_pose(phase: float) -> dict:
    """
    Caminhada R6 estilo Battlegrounds com micro-offsets de quadril/ombro:
    """
    s = math.sin(phase)
    c = math.cos(phase)
    c2 = math.cos(2.0 * phase)

    bob_z = 0.02 + 0.08 * (-c2)
    sway_x = -0.08 * s

    r_tuck = max(0.0, c) ** 1.4
    l_tuck = max(0.0, -c) ** 1.4

    r_leg_pitch = -30.0 * s + 1.5
    l_leg_pitch = 30.0 * s + 1.5

    r_arm_pitch = 24.0 * s + 2.0
    l_arm_pitch = -24.0 * s + 2.0
    r_arm_roll = 5.5 + 1.5 * (-s)
    l_arm_roll = -5.5 - 1.5 * s

    torso_pitch = 5.5 + 1.2 * (-c2)
    torso_yaw = -8.0 * s
    torso_roll = 3.2 * s

    head_pitch = -3.5 - 0.8 * (-c2)
    head_yaw = 5.5 * s
    head_roll = -2.0 * s

    return {
        "HumanoidRootPart": {"loc": (sway_x, 0.0, bob_z), "rot": (0.0, 0.0, 0.0)},
        "Torso": {"rot": (torso_pitch, torso_roll, torso_yaw)},
        "Head": {"rot": (head_pitch, head_roll, head_yaw)},
        "RightLeg": {"loc": (0.0, -0.07 * r_tuck, 0.12 * r_tuck), "rot": (r_leg_pitch, 1.5, 0.0)},
        "LeftLeg": {"loc": (0.0, -0.07 * l_tuck, 0.12 * l_tuck), "rot": (l_leg_pitch, -1.5, 0.0)},
        "RightArm": {"loc": (0.03 * max(0.0, -s), -0.07 * max(0.0, -s) + 0.05 * max(0.0, s), 0.04 * max(0.0, -s)), "rot": (r_arm_pitch, r_arm_roll, -5.0 * max(0.0, -s))},
        "LeftArm": {"loc": (-0.03 * max(0.0, s), -0.07 * max(0.0, s) + 0.05 * max(0.0, -s), 0.04 * max(0.0, s)), "rot": (l_arm_pitch, l_arm_roll, 5.0 * max(0.0, s))},
    }


def idle_pose(phase: float) -> dict:
    """Postura de combate/respiração relaxada em loop."""
    s = math.sin(phase)
    c = math.cos(phase)

    bob_z = 0.03 * s
    torso_pitch = 2.5 + 1.2 * s
    torso_yaw = -6.0 + 1.0 * c

    return {
        "HumanoidRootPart": {"loc": (0.0, 0.0, bob_z), "rot": (0.0, 0.0, 0.0)},
        "Torso": {"rot": (torso_pitch, 0.8 * c, torso_yaw)},
        "Head": {"rot": (-1.5 - 0.8 * s, -0.5 * c, 6.0 - 0.8 * c)},
        "RightLeg": {"rot": (4.0, 3.0, -4.0)},
        "LeftLeg": {"rot": (-4.0, -3.0, 4.0)},
        "RightArm": {"rot": (-4.0 + 2.5 * s, 7.0 + 1.5 * s, -4.0)},
        "LeftArm": {"rot": (3.0 - 2.5 * s, -7.0 - 1.5 * s, 4.0)},
    }


def main():
    clear_scene()

    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 24

    # Materiais R6 clássicos limpos
    mat_skin = make_mat("R6_Skin", (0.96, 0.84, 0.44, 1.0), metallic=0.02, roughness=0.55)
    mat_torso = make_mat("R6_Torso", (0.18, 0.46, 0.82, 1.0), metallic=0.05, roughness=0.58)
    mat_legs = make_mat("R6_Legs", (0.14, 0.17, 0.23, 1.0), metallic=0.05, roughness=0.65)
    mat_face = make_mat("R6_FaceInk", (0.06, 0.07, 0.09, 1.0), metallic=0.0, roughness=0.4)

    arm_obj = build_r6_armature()

    # Geometria R6 (5.0 studs, frente em -Y, direito em -X, esquerdo em +X)
    parts = [
        ("R6_Torso", (2.0, 1.0, 2.0), (0.0, 0.0, 3.0), mat_torso, "Torso"),
        ("R6_Head", (1.18, 1.15, 1.15), (0.0, 0.0, 4.58), mat_skin, "Head"),
        ("R6_RightArm", (0.98, 0.98, 1.98), (-1.5, 0.0, 3.0), mat_skin, "RightArm"),
        ("R6_LeftArm", (0.98, 0.98, 1.98), (1.5, 0.0, 3.0), mat_skin, "LeftArm"),
        ("R6_RightLeg", (0.96, 0.98, 1.98), (-0.5, 0.0, 1.0), mat_legs, "RightLeg"),
        ("R6_LeftLeg", (0.96, 0.98, 1.98), (0.5, 0.0, 1.0), mat_legs, "LeftLeg"),
    ]
    for name, size, center, mat, bone in parts:
        obj = create_box_mesh(name, size, center, mat, bevel=0.045)
        parent_to_bone(obj, arm_obj, bone)

    face_obj = create_r6_face_mesh(mat_face)
    parent_to_bone(face_obj, arm_obj, "Head")

    # Constrói as 3 Actions (deixa Run_Loop ativa por padrão no preview)
    build_action(arm_obj, "Idle_Breath", 48, idle_pose)
    build_action(arm_obj, "Walk_Loop", 32, walk_pose)
    run_action = build_action(arm_obj, "Run_Loop", 18, run_pose)
    arm_obj.animation_data.action = run_action

    scene.frame_start = 1
    scene.frame_end = 18
    scene.frame_set(1)

    out_path = os.path.abspath("assets/blend/animations/r6_locomotion.blend")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    print(f"[build_r6_locomotion] Saved {out_path} with actions: Run_Loop (18f), Walk_Loop (32f), Idle_Breath (48f)")


if __name__ == "__main__":
    main()
