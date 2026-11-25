"""
build_ban_hammer_r6_combo.py — Reprodução fiel frame-a-frame da animação de referência:
  "Heavy HAMMER Swing - Combo Animation (Maya)" (https://www.youtube.com/watch?v=lK85_AmRruk)
aplicada ao Rig R6 clássico (com rosto frontal em -Y) + Roblox Gear Ban Hammer (10468797).

Correção Anatômica (Personagem olhando para -Y, Cima em +Z):
  - Lado DIREITO anatômico do personagem = -X (RightArm em X=-1.5, RightLeg em X=-0.5, WeaponGrip em X=-1.30).
  - Lado ESQUERDO anatômico do personagem = +X (LeftArm em X=+1.5, LeftLeg em X=+0.5).
  - Mão DIREITA (RightArm) é a mão principal dominante no cabo (s = 0.0, mais próxima da cabeça do martelo),
    enquanto a Mão ESQUERDA (LeftArm) apoia na base do cabo (s = -0.86, próxima ao pommel).

Uso no Blender:
  blender --background --factory-startup --python assets/scripts/build_ban_hammer_r6_combo.py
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
    """Rosto clássico do Roblox na face FRONTAL (-Y) da cabeça R6."""
    bm = bmesh.new()
    front_y = -0.585
    for ex in (-0.21, 0.21):
        xf = Matrix.Translation(Vector((ex, front_y, 4.72))) @ Matrix.Diagonal((0.12, 0.04, 0.17, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    smile_segs = [
        (-0.22, 4.44, 0.14, 0.06, math.radians(-26)),
        (0.00,  4.39, 0.26, 0.06, 0.0),
        (0.22,  4.44, 0.14, 0.06, math.radians(26)),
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


def add_cyl(bm, center: Vector, r1: float, r2: float, depth: float, segs: int, mat_idx: int, rot_euler=(0.0, 0.0, 0.0)):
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


def create_roblox_ban_hammer_mesh(mats: dict):
    """
    Ban Hammer clássico do Roblox Gear (AssetModelId 10468797 / Tex 10605252):
    - Origem (0, 0, 0) próxima à base do cabo (igual ao vídeo Maya e ao Tool.Grip do Roblox),
      evitando sobra longa de cabo batendo na barriga/pernas!
    - Pommel curto em Z = -0.42; cabo preto de Z = -0.38 até Z = +1.85;
      haste superior slate-blue até Z = +3.25; cabeça pesada centrada em Z = +4.02.
    """
    bm = bmesh.new()
    # 0 = grip_black, 1 = slate_blue, 2 = charcoal
    add_cyl(bm, Vector((0, 0, 0.74)), 0.155, 0.155, 2.24, 14, 0)
    add_cyl(bm, Vector((0, 0, -0.44)), 0.12, 0.20, 0.16, 14, 2)
    add_cyl(bm, Vector((0, 0, 2.55)), 0.145, 0.145, 1.40, 14, 1)
    add_cyl(bm, Vector((0, 0, 3.25)), 0.24, 0.24, 0.22, 14, 2)

    rot_strike = (math.pi * 0.5, 0.0, 0.0)
    add_cyl(bm, Vector((0, 0, 4.02)), 0.88, 0.88, 2.34, 20, 1, rot_euler=rot_strike)
    add_cyl(bm, Vector((0, 0, 4.02)), 0.94, 0.94, 0.82, 20, 2, rot_euler=rot_strike)
    for sy in (-1.22, 1.22):
        add_cyl(bm, Vector((0, sy, 4.02)), 0.96, 0.96, 0.24, 20, 2, rot_euler=rot_strike)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    apply_box_uvs(bm, 0.35)

    me = bpy.data.meshes.new("Gear_BanHammer_10468797")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("Gear_BanHammer_10468797", me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mats["grip"])
    obj.data.materials.append(mats["slate"])
    obj.data.materials.append(mats["charcoal"])
    return obj


def build_r6_armature():
    """
    Constrói Armature R6 (5.0 studs, frente em -Y, cima em +Z).
    Como Forward = (0, -1, 0) e Up = (0, 0, +1), o lado DIREITO anatômico é -X e o ESQUERDO é +X!
    """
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
    # RightArm no lado DIREITO anatômico (-X) e LeftArm no lado ESQUERDO anatômico (+X)
    arm_r = add_bone("RightArm", (-1.25, 0, 3.75), (-1.25, 0, 2.05), parent=torso, roll_align=(0, -1, 0))
    add_bone("LeftArm", (1.25, 0, 3.75), (1.25, 0, 2.05), parent=torso, roll_align=(0, -1, 0))
    add_bone("RightLeg", (-0.5, 0, 2.0), (-0.5, 0, 0.0), parent=root, roll_align=(0, -1, 0))
    add_bone("LeftLeg", (0.5, 0, 2.0), (0.5, 0, 0.0), parent=root, roll_align=(0, -1, 0))
    # WeaponGrip na MÃO DIREITA (-1.30, 0, 2.15)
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


def aim_bone_y_world(pb, bname: str, y_dir_world: Vector, z_hint_world: Vector, prev_quats: dict, frame: int):
    bpy.context.view_layer.update()
    bone = pb[bname]
    bone.rotation_mode = "QUATERNION"

    y_axis = y_dir_world.normalized()
    z_vec = z_hint_world.normalized()
    if abs(y_axis.dot(z_vec)) > 0.98:
        z_vec = Vector((0.0, 0.0, 1.0)) if abs(y_axis.z) < 0.8 else Vector((1.0, 0.0, 0.0))

    x_axis = y_axis.cross(z_vec).normalized()
    z_axis = x_axis.cross(y_axis).normalized()
    target_rot = Matrix((x_axis, y_axis, z_axis)).transposed().to_4x4()

    bone.matrix = Matrix.Translation(bone.head) @ target_rot
    bpy.context.view_layer.update()

    q = bone.rotation_quaternion.copy()
    set_bone_quat_continuous(pb, bname, q, prev_quats, frame)


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp_tuple(a: tuple, b: tuple, alpha: float) -> tuple:
    return tuple(a[i] + (b[i] - a[i]) * alpha for i in range(len(a)))


def eval_keyframe_table(table: list[tuple[int, dict]], frame: int) -> dict:
    if frame <= table[0][0]:
        return table[0][1]
    if frame >= table[-1][0]:
        return table[-1][1]
    for i in range(len(table) - 1):
        f0, p0 = table[i]
        f1, p1 = table[i + 1]
        if f0 <= frame <= f1:
            raw_t = (frame - f0) / max(1, (f1 - f0))
            alpha = smoothstep(raw_t)
            out = {}
            for k in p0:
                v0, v1 = p0[k], p1[k]
                if isinstance(v0, (int, float)):
                    out[k] = v0 + (v1 - v0) * alpha
                else:
                    out[k] = lerp_tuple(v0, v1, alpha)
            return out
    return table[-1][1]


def reset_pose_bones(arm_obj):
    for bone in arm_obj.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.location = Vector((0.0, 0.0, 0.0))
        bone.rotation_quaternion = Quaternion((1.0, 0.0, 0.0, 0.0))
    bpy.context.view_layer.update()


def bake_two_hand_action(arm_obj, name: str, table: list[tuple[int, dict]], f_start: int, f_end: int):
    """
    Avalia a tabela de poses da animação Maya a 30 FPS:
      - Mão DIREITA (RightArm, em -X) segura o grip principal do Ban Hammer (`grip_world`, s=0.0).
      - Mão ESQUERDA (LeftArm, em +X) segura a parte inferior do cabo (`h_r - shaft_world * 0.86`).
    """
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()
    reset_pose_bones(arm_obj)
    act = bpy.data.actions.new(name=name)
    act.use_fake_user = True
    arm_obj.animation_data.action = act

    pb = arm_obj.pose.bones
    prev_quats: dict[str, Quaternion] = {}

    for f in range(f_start, f_end + 1):
        p = eval_keyframe_table(table, f)
        root_loc = p["root_loc"]
        root_yaw = float(p["root_yaw"])
        torso_r = p["torso"]
        head_r = p["head"]
        leg_r = p["leg_r"]
        leg_l = p["leg_l"]

        pb["HumanoidRootPart"].location = world_loc_to_bone_loc(pb["HumanoidRootPart"], root_loc)
        pb["HumanoidRootPart"].keyframe_insert(data_path="location", frame=f)
        set_bone_quat_continuous(pb, "HumanoidRootPart", Quaternion((1.0, 0.0, 0.0, 0.0)), prev_quats, f)

        q_torso = world_rot_to_bone_quat(pb["Torso"], torso_r[0], torso_r[1], root_yaw + torso_r[2])
        set_bone_quat_continuous(pb, "Torso", q_torso, prev_quats, f)

        q_head = world_rot_to_bone_quat(pb["Head"], head_r[0], head_r[1], head_r[2])
        set_bone_quat_continuous(pb, "Head", q_head, prev_quats, f)

        q_legr = world_rot_to_bone_quat(pb["RightLeg"], leg_r[0], leg_r[1], root_yaw + leg_r[2])
        set_bone_quat_continuous(pb, "RightLeg", q_legr, prev_quats, f)

        q_legl = world_rot_to_bone_quat(pb["LeftLeg"], leg_l[0], leg_l[1], root_yaw + leg_l[2])
        set_bone_quat_continuous(pb, "LeftLeg", q_legl, prev_quats, f)

        bpy.context.view_layer.update()

        yaw_rad = math.radians(root_yaw)
        rz = Matrix.Rotation(yaw_rad, 3, "Z")
        char_fwd = rz @ Vector((0.0, -1.0, 0.0))

        grip_world = Vector(root_loc) + (rz @ Vector(p["grip_rel"]))
        shaft_world = (rz @ Vector(p["shaft_rel"])).normalized()
        strike_world = (rz @ Vector(p["strike_rel"])).normalized()

        # 1. IK Mão DIREITA PRINCIPAL (RightArm: braço estendido longe da barriga rumo a grip_world!)
        s_r = pb["RightArm"].head.copy()
        dir_r = (grip_world - s_r).normalized()
        aim_bone_y_world(pb, "RightArm", dir_r, char_fwd, prev_quats, f)

        # 2. Orienta o Ban Hammer (WeaponGrip) na Mão Direita
        aim_bone_y_world(pb, "WeaponGrip", shaft_world, strike_world, prev_quats, f)

        # 3. IK Mão ESQUERDA (LeftArm: acompanha o cabo a +0.95 studs à frente ou abre em contrapeso natural quando o martelo vai longe à direita)
        h_r = pb["WeaponGrip"].head.copy()
        left_grip_on_shaft = h_r + shaft_world * 0.95
        s_l = pb["LeftArm"].head.copy()
        vec_to_shaft = left_grip_on_shaft - s_l
        if vec_to_shaft.length <= 2.35:
            dir_l = vec_to_shaft.normalized()
        else:
            # Quando o braço direito abre largo para a direita, o braço esquerdo abre em guarda/contrapeso natural longe da barriga
            counter_target = s_l + (rz @ Vector((0.65, -0.95, -0.55)))
            dir_l = (left_grip_on_shaft.lerp(counter_target, 0.55) - s_l).normalized()
        aim_bone_y_world(pb, "LeftArm", dir_l, char_fwd, prev_quats, f)

    track = arm_obj.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, act)
    track.mute = True
    return act


def shift_table_frames(table: list[tuple[int, dict]], offset: int) -> list[tuple[int, dict]]:
    return [(max(1, f + offset), p) for f, p in table]


def build_combo_animation(arm_obj):
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 172

    # =========================================================================
    # COREOGRAFIA EXATA DO VÍDEO MAYA (yt_sheet_1 #01..#24 / yt_sheet_2 #25..#48)
    # Lado DIREITO do personagem = -X | Lado ESQUERDO do personagem = +X | Frente = -Y
    # Mão Direita (RightArm, -X) é a mão principal segurando o cabo;
    # Cabeça do martelo começa baixa no lado DIREITO (-X) do personagem!
    # =========================================================================
    idle_0 = {
        "root_loc": (0.0, 0.0, 0.0),
        "root_yaw": 0.0,
        "torso": (8.0, -6.0, 18.0),
        "head": (-6.0, 4.0, -16.0),
        "leg_r": (10.0, 6.0, 0.0),
        "leg_l": (-12.0, -6.0, 0.0),
        # Mão Direita (-X) afastada ao lado do quadril direito (LONGE da barriga!), martelo pendendo à direita-trás (#01)
        "grip_rel": (-1.35, -0.55, 2.15),
        "shaft_rel": (-0.76, 0.42, -0.49),
        "strike_rel": (0.0, -0.82, -0.57),
    }

    maya_full = [
        (1, idle_0),

        # === HIT 1: Varrida Horizontal Larga (Braços Estendidos Longe do Corpo!) + Chute Contrapeso ===
        # #02 (0.25s, f=8): Wind-up abrindo o braço direito BEM LARGO para fora/trás (-X = -1.95)
        (8, {
            "root_loc": (0.0, 0.12, -0.06),
            "root_yaw": 18.0,
            "torso": (12.0, -14.0, 28.0),
            "head": (-8.0, 8.0, -24.0),
            "leg_r": (18.0, 8.0, 0.0),
            "leg_l": (-22.0, -10.0, 0.0),
            "grip_rel": (-1.95, 0.15, 2.85),
            "shaft_rel": (-0.86, 0.45, -0.22),
            "strike_rel": (-0.35, -0.88, -0.30),
        }),
        # #02.5 (0.38s, f=12): Braço estendido TODO PARA FRENTE na altura do ombro (Y = -2.10, Z = 3.55, longe da barriga!)
        (12, {
            "root_loc": (0.0, -0.15, -0.08),
            "root_yaw": -22.0,
            "torso": (16.0, 0.0, -14.0),
            "head": (-10.0, 0.0, 10.0),
            "leg_r": (-16.0, 6.0, 0.0),
            "leg_l": (12.0, -6.0, 0.0),
            "grip_rel": (-0.45, -2.10, 3.55),
            "shaft_rel": (-0.05, -0.99, -0.08),
            "strike_rel": (0.98, -0.05, 0.15),
        }),
        # #03 (0.50s, f=16): Varrida larga passando para a esquerda com braços esticados à frente
        (16, {
            "root_loc": (0.0, -0.28, -0.08),
            "root_yaw": -68.0,
            "torso": (14.0, 10.0, -26.0),
            "head": (-10.0, -6.0, 20.0),
            "leg_r": (-22.0, 6.0, 0.0),
            "leg_l": (18.0, -8.0, 0.0),
            "grip_rel": (0.65, -1.85, 3.25),
            "shaft_rel": (0.72, -0.62, -0.30),
            "strike_rel": (0.62, 0.72, 0.0),
        }),
        # #04 (0.75s, f=23): Puxão centrífugo largo + Chute alto da perna esquerda (#04/#28)
        (23, {
            "root_loc": (0.0, -0.35, -0.04),
            "root_yaw": -128.0,
            "torso": (-16.0, -26.0, -18.0),
            "head": (10.0, 14.0, 12.0),
            "leg_r": (12.0, 6.0, 0.0),
            "leg_l": (-82.0, 18.0, 0.0),
            "grip_rel": (0.85, -1.55, 2.75),
            "shaft_rel": (0.78, -0.45, -0.42),
            "strike_rel": (0.0, -0.75, 0.66),
        }),
        # #05 (1.00s, f=31): Giro 360° com braços projetados à frente
        (31, {
            "root_loc": (0.0, -0.40, -0.18),
            "root_yaw": -245.0,
            "torso": (24.0, 8.0, -22.0),
            "head": (-16.0, -4.0, 16.0),
            "leg_r": (-26.0, 8.0, 0.0),
            "leg_l": (22.0, -8.0, 0.0),
            "grip_rel": (0.45, -1.65, 2.60),
            "shaft_rel": (0.65, -0.62, -0.44),
            "strike_rel": (0.0, -0.70, 0.71),
        }),
        # #06 (1.25s, f=38): Fecha o giro subindo as mãos pela frente
        (38, {
            "root_loc": (0.0, -0.42, -0.10),
            "root_yaw": -348.0,
            "torso": (14.0, 12.0, -16.0),
            "head": (-10.0, -8.0, 12.0),
            "leg_r": (-18.0, 6.0, 0.0),
            "leg_l": (16.0, -8.0, 0.0),
            "grip_rel": (0.35, -1.65, 3.10),
            "shaft_rel": (0.55, -0.60, 0.58),
            "strike_rel": (0.0, -0.76, 0.65),
        }),
        # #07 (1.50s, f=46): PUXADA ALTA ACIMA DA CABEÇA! Mãos erguidas lá em cima em Z = 4.95 (#07/#31)
        (46, {
            "root_loc": (0.0, -0.40, 0.04),
            "root_yaw": -360.0,
            "torso": (-18.0, 12.0, 12.0),
            "head": (-14.0, -6.0, -10.0),
            "leg_r": (14.0, 6.0, 0.0),
            "leg_l": (-32.0, -16.0, 0.0),
            "grip_rel": (-0.65, -0.95, 4.95),
            "shaft_rel": (0.14, -0.10, 0.98),
            "strike_rel": (0.0, -0.98, -0.18),
        }),

        # === HIT 2: Giro por Trás + Salto com Mãos no Alto + Marretada Fincada no Chão (#08..#16) ===
        (54, {
            "root_loc": (0.0, -0.45, -0.06),
            "root_yaw": -300.0,
            "torso": (-12.0, -14.0, 24.0),
            "head": (8.0, 8.0, -18.0),
            "leg_r": (-18.0, 6.0, 0.0),
            "leg_l": (22.0, -6.0, 0.0),
            "grip_rel": (-1.35, -0.45, 4.25),
            "shaft_rel": (-0.45, 0.78, -0.42),
            "strike_rel": (0.0, -0.48, -0.88),
        }),
        (61, {
            "root_loc": (0.0, -0.58, -0.14),
            "root_yaw": -195.0,
            "torso": (18.0, 10.0, 28.0),
            "head": (-12.0, -6.0, -22.0),
            "leg_r": (24.0, 6.0, 0.0),
            "leg_l": (-26.0, -6.0, 0.0),
            "grip_rel": (-1.55, -0.55, 2.75),
            "shaft_rel": (-0.72, 0.58, -0.38),
            "strike_rel": (0.0, -0.55, -0.83),
        }),
        (69, {
            "root_loc": (0.0, -0.78, -0.18),
            "root_yaw": -65.0,
            "torso": (24.0, -8.0, 26.0),
            "head": (-16.0, 4.0, -22.0),
            "leg_r": (-34.0, 6.0, 0.0),
            "leg_l": (36.0, -6.0, 0.0),
            "grip_rel": (-1.45, -0.65, 2.65),
            "shaft_rel": (-0.75, 0.58, -0.32),
            "strike_rel": (0.0, -0.50, -0.86),
        }),
        # #11 (2.50s, f=76): SALTO subindo os braços para o alto!
        (76, {
            "root_loc": (0.0, -0.95, 0.72),
            "root_yaw": -12.0,
            "torso": (-8.0, 14.0, 18.0),
            "head": (6.0, -8.0, -14.0),
            "leg_r": (-28.0, 6.0, 0.0),
            "leg_l": (-38.0, -6.0, 0.0),
            "grip_rel": (-1.05, -0.95, 4.35),
            "shaft_rel": (-0.55, 0.25, 0.80),
            "strike_rel": (0.0, -0.93, 0.36),
        }),
        # #12 (2.75s, f=83): No alto do salto com as MÃOS ERGUIDAS ACIMA DA CABEÇA (Z = 5.15!)
        (83, {
            "root_loc": (0.0, -1.10, 1.15),
            "root_yaw": 0.0,
            "torso": (-14.0, 10.0, 10.0),
            "head": (10.0, -6.0, -8.0),
            "leg_r": (-44.0, 8.0, 0.0),
            "leg_l": (-48.0, -8.0, 0.0),
            "grip_rel": (-0.45, -0.65, 5.15),
            "shaft_rel": (-0.25, 0.35, 0.90),
            "strike_rel": (0.0, -0.92, 0.39),
        }),
        # #13 (3.00s, f=91): Ápice da marretada aérea com braços esticados lá no alto (Z = 5.25!)
        (91, {
            "root_loc": (0.0, -1.22, 0.42),
            "root_yaw": 0.0,
            "torso": (34.0, 0.0, 0.0),
            "head": (-18.0, 0.0, 0.0),
            "leg_r": (-32.0, 6.0, 0.0),
            "leg_l": (-28.0, -6.0, 0.0),
            "grip_rel": (-0.25, -1.15, 5.25),
            "shaft_rel": (0.0, -0.25, 0.97),
            "strike_rel": (0.0, -0.97, -0.22),
        }),
        # #13.5 (3.12s, f=94): Braços estendidos TODO PARA FRENTE descendo o martelo (Y = -2.15)
        (94, {
            "root_loc": (0.0, -1.28, 0.02),
            "root_yaw": 0.0,
            "torso": (42.0, 0.0, 0.0),
            "head": (-22.0, 0.0, 0.0),
            "leg_r": (-28.0, 6.0, 0.0),
            "leg_l": (-24.0, -6.0, 0.0),
            "grip_rel": (-0.25, -2.15, 3.20),
            "shaft_rel": (0.0, -0.96, 0.25),
            "strike_rel": (0.0, 0.25, 0.96),
        }),
        # #14 (3.25s, f=98): IMPACTO NO CHÃO! Braços esticados para baixo/frente dos joelhos (Y = -1.95, Z = 1.65)
        (98, {
            "root_loc": (0.0, -1.32, -0.24),
            "root_yaw": 0.0,
            "torso": (48.0, 0.0, 0.0),
            "head": (-24.0, 0.0, 0.0),
            "leg_r": (-28.0, 6.0, 0.0),
            "leg_l": (-28.0, -6.0, 0.0),
            "grip_rel": (-0.25, -1.95, 1.65),
            "shaft_rel": (0.0, -0.95, -0.31),
            "strike_rel": (0.0, -0.31, 0.95),
        }),
        # #15 (3.50s, f=106): Pausa pesada com o martelo fincado no chão à frente
        (106, {
            "root_loc": (0.0, -1.32, -0.22),
            "root_yaw": 0.0,
            "torso": (45.0, 0.0, 0.0),
            "head": (-20.0, 0.0, 0.0),
            "leg_r": (-26.0, 6.0, 0.0),
            "leg_l": (-26.0, -6.0, 0.0),
            "grip_rel": (-0.25, -1.92, 1.68),
            "shaft_rel": (0.0, -0.95, -0.31),
            "strike_rel": (0.0, -0.31, 0.95),
        }),
        # #16 (3.75s, f=113): Fim da pausa no chão
        (113, {
            "root_loc": (0.0, -1.30, -0.24),
            "root_yaw": 0.0,
            "torso": (44.0, -4.0, -6.0),
            "head": (-18.0, 2.0, 4.0),
            "leg_r": (-28.0, 6.0, 0.0),
            "leg_l": (-28.0, -6.0, 0.0),
            "grip_rel": (-0.15, -1.90, 1.65),
            "shaft_rel": (0.12, -0.94, -0.31),
            "strike_rel": (0.0, -0.31, 0.95),
        }),

        # === HIT 3: Arrasto no Chão + Arrancada Uppercut Lá no Alto com Chute + Recuperação (#17..#24) ===
        (121, {
            "root_loc": (0.0, -1.18, -0.22),
            "root_yaw": -12.0,
            "torso": (32.0, -16.0, -22.0),
            "head": (-16.0, 10.0, 18.0),
            "leg_r": (-24.0, 8.0, 0.0),
            "leg_l": (-20.0, -8.0, 0.0),
            "grip_rel": (0.35, -1.80, 1.85),
            "shaft_rel": (0.42, -0.82, -0.38),
            "strike_rel": (0.0, -0.42, 0.91),
        }),
        (128, {
            "root_loc": (0.0, -1.02, -0.18),
            "root_yaw": -24.0,
            "torso": (18.0, -26.0, -34.0),
            "head": (-12.0, 16.0, 26.0),
            "leg_r": (-28.0, 10.0, 0.0),
            "leg_l": (-14.0, -10.0, 0.0),
            "grip_rel": (0.55, -1.65, 2.25),
            "shaft_rel": (0.56, -0.68, -0.47),
            "strike_rel": (0.0, -0.56, 0.83),
        }),
        # #19 (4.50s, f=136): ARRANCADA EXPLOSIVA (mãos subindo alto em Z=4.45) + CHUTE ALTO DA PERNA DIREITA!
        (136, {
            "root_loc": (0.0, -0.75, 0.04),
            "root_yaw": 16.0,
            "torso": (-28.0, 22.0, 22.0),
            "head": (16.0, -12.0, -18.0),
            "leg_r": (-84.0, -14.0, 0.0),
            "leg_l": (12.0, -4.0, 0.0),
            "grip_rel": (-0.85, -1.35, 4.45),
            "shaft_rel": (-0.52, -0.58, 0.62),
            "strike_rel": (0.0, 0.66, 0.75),
        }),
        # #20 (4.75s, f=143): Mãos ERGUIDAS LÁ NO ALTO (Z = 5.10!) equilibrando numa perna só (#20/#44)
        (143, {
            "root_loc": (0.0, -0.55, 0.06),
            "root_yaw": 24.0,
            "torso": (-22.0, 14.0, 18.0),
            "head": (14.0, -8.0, -14.0),
            "leg_r": (-66.0, -12.0, 0.0),
            "leg_l": (10.0, -4.0, 0.0),
            "grip_rel": (-0.75, -0.85, 5.10),
            "shaft_rel": (-0.26, -0.22, 0.94),
            "strike_rel": (0.0, -0.93, -0.35),
        }),
        # #21 (5.00s, f=151): Pés pousam em base larga amortecendo o peso ao lado direito (-X = -1.45)
        (151, {
            "root_loc": (0.0, -0.30, -0.18),
            "root_yaw": 10.0,
            "torso": (14.0, -12.0, 18.0),
            "head": (-10.0, 6.0, -16.0),
            "leg_r": (-22.0, 12.0, 0.0),
            "leg_l": (-22.0, -12.0, 0.0),
            "grip_rel": (-1.45, -0.75, 2.75),
            "shaft_rel": (-0.76, 0.22, 0.61),
            "strike_rel": (0.0, -0.94, 0.34),
        }),
        # #22 (5.25s, f=159): Amortecendo o peso do martelo ao lado do quadril direito
        (159, {
            "root_loc": (0.0, -0.12, -0.06),
            "root_yaw": 4.0,
            "torso": (10.0, -8.0, 18.0),
            "head": (-6.0, 4.0, -16.0),
            "leg_r": (8.0, 6.0, 0.0),
            "leg_l": (-10.0, -6.0, 0.0),
            "grip_rel": (-1.38, -0.60, 2.22),
            "shaft_rel": (-0.80, 0.36, -0.47),
            "strike_rel": (0.0, -0.82, -0.57),
        }),
        (172, idle_0),
    ]

    hit1_table = [entry for entry in maya_full if entry[0] <= 46] + [(54, idle_0)]
    hit2_table = [(1, maya_full[7][1])] + shift_table_frames([e for e in maya_full if 54 <= e[0] <= 113], -48)
    hit3_table = [(1, maya_full[16][1])] + shift_table_frames([e for e in maya_full if e[0] >= 121], -114)

    bake_two_hand_action(arm_obj, "M1_1_SpinSweepKick", hit1_table, 1, 54)
    bake_two_hand_action(arm_obj, "M1_2_JumpOverheadSlam", hit2_table, 1, 66)
    bake_two_hand_action(arm_obj, "M1_3_GroundDragUppercut", hit3_table, 1, 58)
    full_act = bake_two_hand_action(arm_obj, "Combo_Maya_Full", maya_full, 1, 172)

    arm_obj.animation_data.action = full_act


def main():
    clear_scene()

    mats = {
        "r6_skin": make_mat("R6_SkinYellow", (0.96, 0.80, 0.19, 1.0), metallic=0.0, roughness=0.62),
        "r6_face": make_mat("R6_FaceDark", (0.06, 0.06, 0.08, 1.0), metallic=0.0, roughness=0.45),
        "r6_torso": make_mat("R6_TorsoGreen", (0.16, 0.56, 0.27, 1.0), metallic=0.0, roughness=0.65),
        "r6_legs": make_mat("R6_LegsBlue", (0.10, 0.44, 0.82, 1.0), metallic=0.0, roughness=0.65),
        "grip": make_mat("BanHammer_GripBlack", (0.05, 0.05, 0.07, 1.0), metallic=0.1, roughness=0.75),
        "slate": make_mat("BanHammer_SlateBlue", (0.17, 0.24, 0.32, 1.0), metallic=0.68, roughness=0.36),
        "charcoal": make_mat("BanHammer_Charcoal", (0.21, 0.22, 0.24, 1.0), metallic=0.78, roughness=0.30),
    }

    arm = build_r6_armature()

    head = create_box_mesh("R6_Head", (1.15, 1.15, 1.15), (0, 0, 4.58), mats["r6_skin"], bevel=0.14)
    face = create_r6_face_mesh(mats["r6_face"])
    torso = create_box_mesh("R6_Torso", (2.0, 1.0, 2.0), (0, 0, 3.0), mats["r6_torso"], bevel=0.03)
    # RightArm em X = -1.5 (direito anatômico) e LeftArm em X = +1.5 (esquerdo anatômico)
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

    # Ban Hammer preso na MÃO DIREITA (-1.30, 0.0, 2.15)
    hammer = create_roblox_ban_hammer_mesh(mats)
    hammer.location = (-1.30, 0.0, 2.15)
    hammer.rotation_euler = Euler((math.radians(90), 0.0, 0.0), "XYZ")
    bpy.context.view_layer.objects.active = hammer
    hammer.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    parent_to_bone(hammer, arm, "WeaponGrip")

    build_combo_animation(arm)

    out_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blend", "animations")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(out_dir, "ban_hammer_combo.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[build_ban_hammer_r6_combo] Saved: {blend_path}")


if __name__ == "__main__":
    main()
