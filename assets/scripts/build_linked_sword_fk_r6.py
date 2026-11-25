r"""
build_linked_sword_fk_r6.py — Animação R6 FK pura da Linked Sword (método do tutorial):
  - 5 poses por golpe (Guard -> Anticipation -> Contact -> Follow-Through -> Recovery)
  - Timing real de combate Roblox: 0.46s (14f @ 30fps) por M1, 0.60s (18f) no Finisher
  - Pés firmes no chão, zero clipping de braço no torso, paridade exata Blender <-> Roblox R6
  - Gera:
      1) assets/blend/animations/linked_sword_fk_r6.blend (para preview 3D no site)
      2) src/ReplicatedStorage/Utility/MixamoSwordM1Anims.luau (KeyframeSequences R6 exatas pro Studio)

Uso no Blender:
  blender --background --factory-startup --python assets/scripts/build_linked_sword_fk_r6.py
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


def world_rot_to_bone_quat(pose_bone, pitch_x: float, roll_y: float, yaw_z: float) -> Quaternion:
    world_mat = (
        Matrix.Rotation(math.radians(yaw_z), 3, "Z")
        @ Matrix.Rotation(math.radians(pitch_x), 3, "X")
        @ Matrix.Rotation(math.radians(roll_y), 3, "Y")
    )
    rest = pose_bone.bone.matrix_local.to_3x3()
    local_mat = rest.inverted() @ world_mat @ rest
    return local_mat.to_quaternion()


def set_bone_quat_continuous(pb, bname: str, q: Quaternion, prev_quats: dict, frame: int):
    prev_q = prev_quats.get(bname)
    if prev_q is not None and q.dot(prev_q) < 0.0:
        q = -q
    pb[bname].rotation_mode = "QUATERNION"
    pb[bname].rotation_quaternion = q
    prev_quats[bname] = q.copy()
    pb[bname].keyframe_insert(data_path="rotation_quaternion", frame=frame)


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def lerp_tuple(a, b, alpha):
    return tuple(a[i] + (b[i] - a[i]) * alpha for i in range(len(a)))


def eval_table(table, frame):
    if frame <= table[0][0]:
        return table[0][1]
    if frame >= table[-1][0]:
        return table[-1][1]
    for i in range(len(table) - 1):
        f0, p0, _ = table[i]
        f1, p1, ease = table[i + 1]
        if f0 <= frame <= f1:
            t = (frame - f0) / max(1, f1 - f0)
            a = ease_out_cubic(t) if ease == "snap" else smoothstep(t)
            return {
                k: (p0[k] + (p1[k] - p0[k]) * a if isinstance(p0[k], (int, float)) else lerp_tuple(p0[k], p1[k], a))
                for k in p0
            }
    return table[-1][1]


def pose(dz=0.0, torso=(0, 0, 0), head=(0, 0, 0), arm_r=(0, 0, 0), arm_l=(0, 0, 0), leg_r=(0, 0, 0), leg_l=(0, 0, 0)):
    return {
        "dz": dz,
        "torso": torso,
        "head": head,
        "arm_r": arm_r,
        "arm_l": arm_l,
        "leg_r": leg_r,
        "leg_l": leg_l,
    }


# 5 poses-chave por golpe (FK puro, pés firmes, 0.46s por M1, 0.60s no Finisher)
GUARD = pose(
    dz=-0.03,
    torso=(-4.0, 0.0, 10.0),
    head=(3.0, 0.0, -10.0),
    arm_r=(-26.0, 22.0, 0.0),
    arm_l=(-20.0, -12.0, 8.0),
    leg_r=(-6.0, 4.0, -4.0),
    leg_l=(8.0, -4.0, 4.0),
)

M1_1 = [
    (0, GUARD, "smooth"),
    (3, pose(-0.06, (-6, 0, 28), (4, 0, -24), (-82, 66, -12), (-32, -16, 12), (-8, 4, -4), (10, -4, 4)), "smooth"),
    (6, pose(-0.07, (-10, 0, -26), (6, 0, 24), (-88, -28, 24), (-8, -18, -8), (8, 4, 4), (-10, -4, -4)), "snap"),
    (9, pose(-0.07, (-12, 0, -32), (6, 0, 28), (-84, -34, 28), (-6, -20, -10), (8, 4, 4), (-10, -4, -4)), "smooth"),
    (14, GUARD, "smooth"),
]

M1_2 = [
    (0, M1_1[3][1], "smooth"),
    (3, pose(-0.07, (-10, 0, -34), (5, 0, 30), (-86, -36, 28), (-8, -18, -8), (8, 4, 4), (-10, -4, -4)), "smooth"),
    (6, pose(-0.06, (-10, 0, 26), (5, 0, -24), (-86, 68, -22), (-30, -16, 12), (-8, 4, -4), (10, -4, 4)), "snap"),
    (9, pose(-0.06, (-10, 0, 30), (5, 0, -26), (-82, 72, -24), (-32, -18, 12), (-8, 4, -4), (10, -4, 4)), "smooth"),
    (14, GUARD, "smooth"),
]

M1_3 = [
    (0, M1_2[3][1], "smooth"),
    (3, pose(-0.12, (-14, 0, 22), (8, 0, -18), (-28, 46, -10), (-24, -14, 10), (-12, 5, -4), (14, -5, 4)), "smooth"),
    (6, pose(0.02, (4, 0, -22), (-2, 0, 20), (-140, -20, 18), (-8, -16, -6), (8, 4, 4), (-10, -4, -4)), "snap"),
    (9, pose(0.02, (6, 0, -26), (-3, 0, 22), (-146, -24, 20), (-6, -18, -8), (8, 4, 4), (-10, -4, -4)), "smooth"),
    (14, GUARD, "smooth"),
]

M1_4 = [
    (0, M1_3[3][1], "smooth"),
    (4, pose(0.06, (10, 0, 12), (-6, 0, -10), (-164, 10, 0), (-44, -14, 10), (-10, 4, -4), (14, -4, 4)), "smooth"),
    (8, pose(-0.14, (-18, 0, -20), (10, 0, 18), (-48, -12, 12), (10, -20, -8), (14, 5, 4), (-16, -5, -4)), "snap"),
    (12, pose(-0.14, (-20, 0, -22), (12, 0, 20), (-44, -14, 14), (12, -22, -10), (14, 5, 4), (-16, -5, -4)), "smooth"),
    (18, GUARD, "smooth"),
]


def bake_clip(arm_obj, name: str, table):
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()
    act = bpy.data.actions.new(name=name)
    act.use_fake_user = True
    arm_obj.animation_data.action = act
    pb = arm_obj.pose.bones
    prev_quats = {}
    f_end = table[-1][0]
    for f in range(0, f_end + 1):
        p = eval_table(table, f)
        pb["HumanoidRootPart"].location = Vector((0.0, p["dz"], 0.0))
        pb["HumanoidRootPart"].keyframe_insert(data_path="location", frame=f + 1)
        set_bone_quat_continuous(pb, "HumanoidRootPart", Quaternion((1, 0, 0, 0)), prev_quats, f + 1)
        for bname, key in (
            ("Torso", "torso"),
            ("Head", "head"),
            ("RightArm", "arm_r"),
            ("LeftArm", "arm_l"),
            ("RightLeg", "leg_r"),
            ("LeftLeg", "leg_l"),
        ):
            r = p[key]
            q = world_rot_to_bone_quat(pb[bname], r[0], r[1], r[2])
            set_bone_quat_continuous(pb, bname, q, prev_quats, f + 1)
        set_bone_quat_continuous(pb, "WeaponGrip", Quaternion((1, 0, 0, 0)), prev_quats, f + 1)
    return act


def main():
    clear_scene()
    # Dummy cinza limpo (como recomendado no vídeo para enxergar claramente a silhueta/pose!)
    mats = {
        "r6_skin": make_mat("Dummy_LightGray", (0.72, 0.74, 0.78, 1.0), metallic=0.0, roughness=0.65),
        "r6_face": make_mat("Dummy_Face", (0.12, 0.13, 0.16, 1.0), metallic=0.0, roughness=0.50),
        "r6_torso": make_mat("Dummy_MidGray", (0.38, 0.40, 0.45, 1.0), metallic=0.0, roughness=0.65),
        "r6_legs": make_mat("Dummy_DarkGray", (0.26, 0.28, 0.32, 1.0), metallic=0.0, roughness=0.68),
        "sword_grip": make_mat("LinkedSword_Grip", (0.28, 0.34, 0.44, 1.0), metallic=0.12, roughness=0.72),
        "sword_gold": make_mat("LinkedSword_Gold", (0.92, 0.72, 0.14, 1.0), metallic=0.82, roughness=0.28),
        "sword_blade": make_mat("LinkedSword_Blade", (0.82, 0.85, 0.90, 1.0), metallic=0.88, roughness=0.20),
    }

    arm = build_r6_armature()
    for obj, bname in (
        (create_box_mesh("R6_Head", (1.15, 1.15, 1.15), (0, 0, 4.58), mats["r6_skin"], bevel=0.14), "Head"),
        (create_r6_face_mesh(mats["r6_face"]), "Head"),
        (create_box_mesh("R6_Torso", (2.0, 1.0, 2.0), (0, 0, 3.0), mats["r6_torso"], bevel=0.03), "Torso"),
        (create_box_mesh("R6_RightArm", (1.0, 1.0, 2.0), (-1.5, 0, 3.0), mats["r6_skin"], bevel=0.03), "RightArm"),
        (create_box_mesh("R6_LeftArm", (1.0, 1.0, 2.0), (1.5, 0, 3.0), mats["r6_skin"], bevel=0.03), "LeftArm"),
        (create_box_mesh("R6_RightLeg", (1.0, 1.0, 2.0), (-0.5, 0, 1.0), mats["r6_legs"], bevel=0.03), "RightLeg"),
        (create_box_mesh("R6_LeftLeg", (1.0, 1.0, 2.0), (0.5, 0, 1.0), mats["r6_legs"], bevel=0.03), "LeftLeg"),
    ):
        parent_to_bone(obj, arm, bname)

    sword = create_linked_sword_mesh(mats)
    sword.location = (-1.30, 0.0, 2.15)
    sword.rotation_euler = Euler((math.radians(90), 0.0, 0.0), "XYZ")
    bpy.context.view_layer.objects.active = sword
    sword.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    parent_to_bone(sword, arm, "WeaponGrip")

    bake_clip(arm, "FK_Sword_M1_1", M1_1)
    bake_clip(arm, "FK_Sword_M1_2", M1_2)
    bake_clip(arm, "FK_Sword_M1_3", M1_3)
    bake_clip(arm, "FK_Sword_M1_4", M1_4)

    # Full combo showcase (encadeado: 0..48 frames = 1.6s)
    full = [
        (0, GUARD, "smooth"),
        (3, M1_1[1][1], "smooth"), (6, M1_1[2][1], "snap"), (9, M1_1[3][1], "smooth"),
        (12, M1_2[1][1], "smooth"), (15, M1_2[2][1], "snap"), (18, M1_2[3][1], "smooth"),
        (21, M1_3[1][1], "smooth"), (24, M1_3[2][1], "snap"), (27, M1_3[3][1], "smooth"),
        (31, M1_4[1][1], "smooth"), (35, M1_4[2][1], "snap"), (40, M1_4[3][1], "smooth"),
        (48, GUARD, "smooth"),
    ]
    full_act = bake_clip(arm, "FK_Sword_FullCombo", full)
    arm.animation_data.action = full_act
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 49
    bpy.context.scene.render.fps = 30

    proj_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out_dir = os.path.join(proj_root, "assets", "blend", "animations")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(out_dir, "linked_sword_fk_r6.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[build_linked_sword_fk_r6] Saved: {blend_path}")

    # Exporta os 4 clipes FK exatos para src/ReplicatedStorage/Utility/MixamoSwordM1Anims.luau
    luau = [
        "--!strict",
        "-- MixamoSwordM1Anims.luau",
        "-- 4 golpes M1 FK puros da Linked Sword (0.46s/golpe, 0.60s Finisher) com paridade exata Blender <-> Roblox R6.",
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
        "local CLIPS: { { { any } } } = {",
    ]
    for clip_table in (M1_1, M1_2, M1_3, M1_4):
        luau.append("\t{")
        for f in range(0, clip_table[-1][0] + 1):
            p = eval_table(clip_table, f)
            t, h, ra, la, rl, ll = p["torso"], p["head"], p["arm_r"], p["arm_l"], p["leg_r"], p["leg_l"]
            luau.append(
                f"\t\t{{{f}, {round(p['dz'], 3)}, {{{round(t[0],1)},{round(t[1],1)},{round(t[2],1)}}}, "
                f"{{{round(h[0],1)},{round(h[1],1)},{round(h[2],1)}}}, "
                f"{{{round(ra[0],1)},{round(ra[1],1)},{round(ra[2],1)}}}, "
                f"{{{round(la[0],1)},{round(la[1],1)},{round(la[2],1)}}}, "
                f"{{{round(rl[0],1)},{round(rl[1],1)},{round(rl[2],1)}}}, "
                f"{{{round(ll[0],1)},{round(ll[1],1)},{round(ll[2],1)}}}}},"
            )
        luau.append("\t},")
    luau += [
        "}",
        "",
        "local cachedIds: { string }? = nil",
        "",
        "local function buildClip(name: string, frames: { { any } }): string?",
        "\tlocal kfs = Instance.new(\"KeyframeSequence\")",
        "\tkfs.Name = name",
        "\tkfs.Loop = false",
        "\tkfs.Priority = Enum.AnimationPriority.Action3",
        "\tfor _, fr in ipairs(frames) do",
        "\t\tlocal kf = Instance.new(\"Keyframe\")",
        "\t\tkf.Name = \"KF_\" .. tostring(fr[1])",
        "\t\tkf.Time = (fr[1] :: number) / 30",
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
        "\tfor i, frames in ipairs(CLIPS) do",
        "\t\tlocal id = buildClip(\"FK_Sword_M1_\" .. tostring(i), frames)",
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
        fp.write("\n".join(luau) + "\n")
    print(f"[build_linked_sword_fk_r6] Saved Luau: {luau_path}")


if __name__ == "__main__":
    main()
