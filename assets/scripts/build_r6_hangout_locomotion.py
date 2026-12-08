"""
build_r6_hangout_locomotion.py — Pack de Animações de Movimentação R6 (Estilo Hangout Fluido & Calmo)
para o projeto Catalog RNG (Blender 5.3 + MCP ao vivo).

Convenção Anatômica R6 (Frente = -Y, Cima = +Z, Direito = -X, Esquerdo = +X):
  - Pitch +X: inclina tronco (+Z) para frente (-Y); puxa braço/perna (-Z) para trás (+Y)
  - Pitch -X: puxa braço/perna (-Z) para frente (-Y)
  - Roll  +Y: abduz RightArm (-X) para fora; inclina tronco para direita (-X)
  - Yaw   +Z: gira frente (-Y) para esquerda (+X)

Saída:
  assets/blend/animations/r6_hangout_locomotion.blend (NÃO sobrescreve r6_locomotion.blend!)
"""

import math
import os
import sys

import bmesh  # type: ignore
import bpy  # type: ignore
from bpy_extras import anim_utils  # type: ignore
from mathutils import Matrix, Quaternion, Vector  # type: ignore

REPO_ROOT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG"
BLEND_OUT_PATH = os.path.join(REPO_ROOT, "assets", "blend", "animations", "r6_hangout_locomotion.blend")

PART_NAMES = ["R6_Torso", "R6_Head", "R6_RightArm", "R6_LeftArm", "R6_RightLeg", "R6_LeftLeg"]


def _get_or_create_collection(name: str, parent=None):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        if parent is None:
            bpy.context.scene.collection.children.link(col)
        else:
            parent.children.link(col)
    return col


def _link_exclusively(obj, collection):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)


def _make_mat(name: str, rgba: tuple[float, float, float, float], metallic: float = 0.04, roughness: float = 0.58):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def _apply_box_uvs(bm, scale: float = 0.5):
    uv_layer = bm.loops.layers.uv.verify()
    min_v = Vector((min(v.co.x for v in bm.verts), min(v.co.y for v in bm.verts), min(v.co.z for v in bm.verts)))
    max_v = Vector((max(v.co.x for v in bm.verts), max(v.co.y for v in bm.verts), max(v.co.z for v in bm.verts)))
    span = Vector((max(1e-4, max_v.x - min_v.x), max(1e-4, max_v.y - min_v.y), max(1e-4, max_v.z - min_v.z)))
    for face in bm.faces:
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            nx = (co.x - min_v.x) / span.x
            ny = (co.y - min_v.y) / span.y
            nz = (co.z - min_v.z) / span.z
            if ax >= ay and ax >= az:
                u, v = ny, nz
            elif ay >= ax and ay >= az:
                u, v = nx, nz
            else:
                u, v = nx, ny
            loop[uv_layer].uv = (0.05 + 0.90 * u, 0.05 + 0.90 * v)


def _pack_clean_uvs(obj):
    bpy.context.view_layer.objects.active = obj
    with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj], selected_editable_objects=[obj]):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.02)
        bpy.ops.object.mode_set(mode="OBJECT")


def _create_box_mesh(
    name: str,
    size: tuple[float, float, float],
    center: tuple[float, float, float],
    mat,
    collection,
    bevel: float = 0.045,
):
    bm = bmesh.new()
    xf = Matrix.Translation(Vector(center)) @ Matrix.Diagonal((size[0], size[1], size[2], 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=xf)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _apply_box_uvs(bm)

    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    _link_exclusively(obj, collection)
    obj.data.materials.append(mat)
    _pack_clean_uvs(obj)
    return obj


def _create_r6_face_mesh(mat, collection):
    """Rosto clássico na face FRONTAL (-Y) da cabeça R6 para orientação inequívoca."""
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
        xf = (
            Matrix.Translation(Vector((sx, front_y, sz)))
            @ Matrix.Rotation(ang, 4, "Y")
            @ Matrix.Diagonal((sw, 0.04, sh, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=xf)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _apply_box_uvs(bm)
    me = bpy.data.meshes.new("R6_Face_Mesh")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("R6_Face", me)
    _link_exclusively(obj, collection)
    obj.data.materials.append(mat)
    return obj


def _create_reference_floor(collection):
    """Cria piso de referência em Z=0 com grade sutil para verificar contato dos pés."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=16, y_segments=16, size=8.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    _apply_box_uvs(bm, scale=0.25)
    me = bpy.data.meshes.new("Ref_Ground_Mesh")
    bm.to_mesh(me)
    bm.free()

    obj = bpy.data.objects.new("Ref_Ground", me)
    _link_exclusively(obj, collection)

    mat = bpy.data.materials.new("Ref_Ground_Mat")
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.85
    checker = nt.nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 16.0
    checker.inputs["Color1"].default_value = (0.20, 0.22, 0.26, 1.0)
    checker.inputs["Color2"].default_value = (0.26, 0.29, 0.34, 1.0)
    texcoord = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(texcoord.outputs["Object"], checker.inputs["Vector"])
    nt.links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    obj.data.materials.append(mat)
    return obj


def _setup_lighting_and_camera(col_ref):
    # Remove default Cube/Light/Camera if present
    for name in ("Cube", "Light", "Camera"):
        ob = bpy.data.objects.get(name)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)

    def add_area_light(name, loc, rot_deg, energy, size):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = Vector(loc)
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        _link_exclusively(lobj, col_ref)
        return lobj

    add_area_light("Ref_KeyLight", (4.5, -5.5, 6.5), (52.0, 0.0, 38.0), 320.0, 5.0)
    add_area_light("Ref_FillLight", (-4.8, -4.0, 4.5), (60.0, 0.0, -48.0), 140.0, 6.0)
    add_area_light("Ref_RimLight", (0.0, 5.2, 5.8), (-55.0, 0.0, 0.0), 220.0, 4.5)

    cdata = bpy.data.cameras.new("Ref_Camera")
    cdata.lens = 45.0
    cobj = bpy.data.objects.new("Ref_Camera", cdata)
    cobj.location = Vector((5.8, -6.2, 3.6))
    direction = Vector((0.0, 0.0, 2.5)) - cobj.location
    cobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    _link_exclusively(cobj, col_ref)
    bpy.context.scene.camera = cobj


def setup_scene_and_r6_rig():
    """Constrói do zero as coleções, cenário de referência e Armature R6 oficial."""
    # Limpa apenas objetos antigos gerados por este pack se re-executado
    for ob in list(bpy.data.objects):
        if ob.name.lower().startswith(("r6_", "ref_")):
            bpy.data.objects.remove(ob, do_unlink=True)

    scene = bpy.context.scene
    scene.render.fps = 30
    scene.render.engine = "BLENDER_EEVEE"

    col_ref = _get_or_create_collection("COL_Reference")
    col_rig = _get_or_create_collection("COL_Rig")
    col_geo = _get_or_create_collection("COL_Geo")

    _setup_lighting_and_camera(col_ref)
    _create_reference_floor(col_ref)

    arm_data = bpy.data.armatures.new("R6_Rig_Data")
    arm_obj = bpy.data.objects.new("R6_Rig", arm_data)
    _link_exclusively(arm_obj, col_rig)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name, head, tail, parent=None, roll_align=(0, -1, 0)):
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent is not None:
            b.parent = parent
            b.use_connect = False
        b.align_roll(Vector(roll_align))
        return b

    root = add_bone("HumanoidRootPart", (0.0, 0.0, 3.0), (0.0, 0.0, 4.0))
    torso = add_bone("Torso", (0.0, 0.0, 3.0), (0.0, 0.0, 4.0), parent=root)
    add_bone("Head", (0.0, 0.0, 4.0), (0.0, 0.0, 5.0), parent=torso)
    add_bone("RightArm", (-1.0, 0.0, 3.5), (-1.0, 0.0, 2.0), parent=torso)
    add_bone("LeftArm", (1.0, 0.0, 3.5), (1.0, 0.0, 2.0), parent=torso)
    add_bone("RightLeg", (-1.0, 0.0, 2.0), (-1.0, 0.0, 0.0), parent=torso)
    add_bone("LeftLeg", (1.0, 0.0, 2.0), (1.0, 0.0, 0.0), parent=torso)

    bpy.ops.object.mode_set(mode="OBJECT")

    mat_skin = _make_mat("R6_Skin", (0.95, 0.82, 0.48, 1.0), metallic=0.02, roughness=0.55)
    mat_torso = _make_mat("R6_Torso", (0.22, 0.50, 0.78, 1.0), metallic=0.04, roughness=0.58)
    mat_legs = _make_mat("R6_Legs", (0.16, 0.19, 0.25, 1.0), metallic=0.04, roughness=0.64)
    mat_face = _make_mat("R6_FaceInk", (0.06, 0.07, 0.09, 1.0), metallic=0.0, roughness=0.40)

    def bind_to_bone(obj, bone_name: str):
        obj.parent = arm_obj
        vg = obj.vertex_groups.new(name=bone_name)
        vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
        mod = obj.modifiers.new(name="Armature", type="ARMATURE")
        mod.object = arm_obj

    parts = [
        ("R6_Torso", (2.0, 1.0, 2.0), (0.0, 0.0, 3.0), mat_torso, "Torso"),
        ("R6_Head", (1.18, 1.15, 1.15), (0.0, 0.0, 4.58), mat_skin, "Head"),
        ("R6_RightArm", (0.98, 0.98, 1.98), (-1.5, 0.0, 3.0), mat_skin, "RightArm"),
        ("R6_LeftArm", (0.98, 0.98, 1.98), (1.5, 0.0, 3.0), mat_skin, "LeftArm"),
        ("R6_RightLeg", (0.96, 0.98, 1.98), (-0.5, 0.0, 1.0), mat_legs, "RightLeg"),
        ("R6_LeftLeg", (0.96, 0.98, 1.98), (0.5, 0.0, 1.0), mat_legs, "LeftLeg"),
    ]
    for name, size, center, mat, bone in parts:
        obj = _create_box_mesh(name, size, center, mat, col_geo, bevel=0.045)
        bind_to_bone(obj, bone)

    face_obj = _create_r6_face_mesh(mat_face, col_geo)
    bind_to_bone(face_obj, "Head")

    arm_obj.display_type = "SOLID"
    return arm_obj


# =============================================================================
# CONVERSÃO EXATA ESPAÇO MUNDO/PERSONAGEM -> QUATERNION/LOC LOCAL BLENDER 5.3
# =============================================================================

def _euler_world_mat(pitch_x: float, roll_y: float, yaw_z: float) -> Matrix:
    """Mesma ordem de build_r6_locomotion.py: Rz(yaw) @ Rx(pitch) @ Ry(roll)."""
    return (
        Matrix.Rotation(math.radians(yaw_z), 3, "Z")
        @ Matrix.Rotation(math.radians(pitch_x), 3, "X")
        @ Matrix.Rotation(math.radians(roll_y), 3, "Y")
    )


def _create_or_replace_action(arm_obj, action_name: str, is_cyclic: bool):
    old = bpy.data.actions.get(action_name)
    if old is not None:
        bpy.data.actions.remove(old)
    action = bpy.data.actions.new(name=action_name)
    action.use_fake_user = True
    action.use_cyclic = is_cyclic
    arm_obj.animation_data_create()
    arm_obj.animation_data.action = action
    slot = next(iter(arm_obj.animation_data.action_suitable_slots), None)
    if slot is None:
        slot = action.slots.new(id_type="OBJECT", name=arm_obj.name)
    arm_obj.animation_data.action_slot = slot
    cb = anim_utils.action_ensure_channelbag_for_slot(action, slot)
    return action, cb


def _apply_smooth_bezier(cb):
    for fc in cb.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()


def _bake_pose_sequence(arm_obj, action_name: str, frame_start: int, frame_end: int, is_cyclic: bool, sample_fn):
    """
    Aplica poses desejadas em espaço de personagem (world-space relativo ao rig),
    convertendo automaticamente pela cadeia hierárquica R6 (Root -> Torso -> Membros).
    """
    scene = bpy.context.scene
    action, cb = _create_or_replace_action(arm_obj, action_name, is_cyclic)

    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"

    prev_quats: dict[str, Quaternion] = {}
    bone_order = ["HumanoidRootPart", "Torso", "Head", "RightArm", "LeftArm", "RightLeg", "LeftLeg"]

    total_span = max(1, frame_end - frame_start)

    for f in range(frame_start, frame_end + 1):
        scene.frame_set(f)
        if is_cyclic:
            idx = (f - frame_start) % total_span
            u = idx / float(total_span)
        else:
            u = (f - frame_start) / float(total_span)

        poses = sample_fn(u)
        world_rots: dict[str, Matrix] = {}

        for bname in bone_order:
            pb = arm_obj.pose.bones[bname]
            spec = poses.get(bname, {})
            rot_deg = spec.get("rot", (0.0, 0.0, 0.0))
            loc_world = spec.get("loc", (0.0, 0.0, 0.0))

            r_target = _euler_world_mat(rot_deg[0], rot_deg[1], rot_deg[2])
            world_rots[bname] = r_target

            r_parent = world_rots[pb.parent.name] if pb.parent else Matrix.Identity(3)
            rest_rot = pb.bone.matrix_local.to_3x3()

            # Converte rotação alvo do espaço do personagem para quaternion local do PoseBone
            r_rel_world = r_parent.inverted() @ r_target
            q = (rest_rot.inverted() @ r_rel_world @ rest_rot).to_quaternion()

            if bname in prev_quats and q.dot(prev_quats[bname]) < 0.0:
                q = -q
            prev_quats[bname] = q.copy()

            pb.rotation_quaternion = q
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f)

            # Converte deslocamento do espaço do personagem para espaço local do PoseBone
            loc_local = (r_parent @ rest_rot).inverted() @ Vector(loc_world)
            pb.location = loc_local
            pb.keyframe_insert(data_path="location", frame=f)

    _apply_smooth_bezier(cb)
    scene.frame_set(frame_start)
    return action


# =============================================================================
# EXTRATOR RBXM (Arczis Movement System.rbxm -> Curvas Autênticas R6 no Blender)
# =============================================================================

ARCZI_RBXM_PATH = r"c:\Users\Administrator\Downloads\Arczis Movement System.rbxm"

_RBX_C0_ROTS = {
    "Torso": Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))),
    "Head": Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))),
    "Right Arm": Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))),
    "Left Arm": Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))),
    "Right Leg": Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))),
    "Left Leg": Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))),
}

_RBX_TO_BLENDER_NAME = {
    "Torso": "Torso",
    "Head": "Head",
    "Right Arm": "RightArm",
    "Left Arm": "LeftArm",
    "Right Leg": "RightLeg",
    "Left Leg": "LeftLeg",
}

_T_RBX_TO_BLEND = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))


def _lz4_decompress(src: bytes) -> bytes:
    out = bytearray()
    i = 0
    n = len(src)
    while i < n:
        token = src[i]
        i += 1
        lit = token >> 4
        if lit == 15:
            while True:
                b = src[i]
                i += 1
                lit += b
                if b != 255:
                    break
        out.extend(src[i : i + lit])
        i += lit
        if i >= n:
            break
        off = src[i] | (src[i + 1] << 8)
        i += 2
        ml = (token & 0x0F) + 4
        if ml == 19:
            while True:
                b = src[i]
                i += 1
                ml += b
                if b != 255:
                    break
        start = len(out) - off
        for k in range(ml):
            out.append(out[start + k])
    return bytes(out)


def _extract_arczi_kfs(clip_name: str, rbxm_path: str = ARCZI_RBXM_PATH):
    """Lê um KeyframeSequence do .rbxm e retorna [(time_sec, {bone_name: (b_pos, b_rot_mat)})]."""
    import struct

    with open(rbxm_path, "rb") as f:
        data = f.read()

    def unzigzag(u: int) -> int:
        return (u >> 1) ^ -(u & 1)

    def dec_i32(buf: bytes, cnt: int):
        return [
            unzigzag((buf[i] << 24) | (buf[cnt + i] << 16) | (buf[2 * cnt + i] << 8) | buf[3 * cnt + i])
            for i in range(cnt)
        ]

    def dec_refs(buf: bytes, cnt: int):
        out = []
        acc = 0
        for v in dec_i32(buf, cnt):
            acc += v
            out.append(acc)
        return out

    def dec_f32(buf: bytes, cnt: int):
        res = []
        for i in range(cnt):
            v = (buf[i] << 24) | (buf[cnt + i] << 16) | (buf[2 * cnt + i] << 8) | buf[3 * cnt + i]
            u = ((v & 1) << 31) | (v >> 1)
            res.append(struct.unpack("<f", struct.pack("<I", u))[0])
        return res

    pos = 32
    classes = {}
    ref_class = {}
    props = {}
    parents = {}
    while pos + 16 <= len(data):
        ctype = data[pos : pos + 4]
        clen, ulen, _ = struct.unpack_from("<III", data, pos + 4)
        pos += 16
        raw = data[pos : pos + ulen] if clen == 0 else _lz4_decompress(data[pos : pos + clen])
        pos += ulen if clen == 0 else clen
        if ctype == b"INST":
            cid = struct.unpack_from("<I", raw, 0)[0]
            slen = struct.unpack_from("<I", raw, 4)[0]
            cname = raw[8 : 8 + slen].decode("utf-8", "replace")
            icnt = struct.unpack_from("<I", raw, 8 + slen + 1)[0]
            refs = dec_refs(raw[8 + slen + 5 :], icnt)
            classes[cid] = (cname, refs)
            for r in refs:
                ref_class[r] = cname
        elif ctype == b"PROP":
            cid = struct.unpack_from("<I", raw, 0)[0]
            slen = struct.unpack_from("<I", raw, 4)[0]
            pname = raw[8 : 8 + slen].decode("utf-8", "replace")
            ptype = raw[8 + slen]
            payload = raw[8 + slen + 1 :]
            _, refs = classes[cid]
            n = len(refs)
            if ptype == 1:
                p = 0
                for r in refs:
                    l = struct.unpack_from("<I", payload, p)[0]
                    p += 4
                    props[(r, pname)] = payload[p : p + l].decode("utf-8", "replace")
                    p += l
            elif ptype == 4:
                for r, v in zip(refs, dec_f32(payload, n)):
                    props[(r, pname)] = v
            elif ptype == 0x10:
                p = 0
                rots = []
                for _ in range(n):
                    oid = payload[p]
                    p += 1
                    if oid == 0:
                        mat = struct.unpack_from("<9f", payload, p)
                        p += 36
                        rots.append(Matrix((mat[0:3], mat[3:6], mat[6:9])))
                    else:
                        rots.append(Matrix.Identity(3))
                xs = dec_f32(payload[p : p + 4 * n], n)
                p += 4 * n
                ys = dec_f32(payload[p : p + 4 * n], n)
                p += 4 * n
                zs = dec_f32(payload[p : p + 4 * n], n)
                p += 4 * n
                for r, rot, x, y, z in zip(refs, rots, xs, ys, zs):
                    props[(r, pname)] = (Vector((x, y, z)), rot)
        elif ctype == b"PRNT":
            icnt = struct.unpack_from("<I", raw, 1)[0]
            for c, p in zip(dec_refs(raw[5 : 5 + 4 * icnt], icnt), dec_refs(raw[5 + 4 * icnt : 5 + 8 * icnt], icnt)):
                parents[c] = p
        elif ctype == b"END\x00":
            break

    children = {}
    for c, p in parents.items():
        children.setdefault(p, []).append(c)

    target_ks = None
    for cid, (cname, refs) in classes.items():
        if cname == "KeyframeSequence":
            for ks in refs:
                if props.get((ks, "Name")) == clip_name:
                    target_ks = ks
                    break
    if target_ks is None:
        raise ValueError(f"KeyframeSequence '{clip_name}' not found in {rbxm_path}")

    kfs = sorted(
        [c for c in children.get(target_ks, []) if ref_class.get(c) == "Keyframe"],
        key=lambda k: props.get((k, "Time"), 0.0),
    )

    samples = []
    for k in kfs:
        t = props.get((k, "Time"), 0.0)
        pose_map = {}
        stack = list(children.get(k, []))
        while stack:
            node = stack.pop()
            stack.extend(children.get(node, []))
            if ref_class.get(node) == "Pose":
                rbx_name = props.get((node, "Name"), "")
                cf = props.get((node, "CFrame"))
                if rbx_name in _RBX_C0_ROTS and cf:
                    pos_m, rot_m = cf
                    c0 = _RBX_C0_ROTS[rbx_name]
                    char_rot = c0 @ rot_m @ c0.transposed()
                    char_pos = c0 @ pos_m
                    b_rot = _T_RBX_TO_BLEND @ char_rot @ _T_RBX_TO_BLEND.transposed()
                    b_pos = _T_RBX_TO_BLEND @ char_pos
                    pose_map[_RBX_TO_BLENDER_NAME[rbx_name]] = (b_pos, b_rot.to_quaternion())
        samples.append((t, pose_map))
    return samples


def _sample_arczi_at(samples, u: float) -> dict[str, tuple[Vector, Quaternion]]:
    """Interpola cada osso independentemente entre os keyframes onde ele aparece (suporta keyframes esparsos)."""
    dur = max(1e-6, samples[-1][0] - samples[0][0])
    t_target = samples[0][0] + max(0.0, min(1.0, u)) * dur

    # Coleta todos os ossos presentes em qualquer keyframe
    all_bones = {b for _, pm in samples for b in pm.keys()}
    out = {}
    for bname in all_bones:
        b_keys = [(t, pm[bname]) for t, pm in samples if bname in pm]
        if len(b_keys) == 1:
            p0, q0 = b_keys[0][1]
            out[bname] = (p0.copy(), q0.copy())
            continue
        if t_target <= b_keys[0][0]:
            p0, q0 = b_keys[0][1]
            out[bname] = (p0.copy(), q0.copy())
            continue
        if t_target >= b_keys[-1][0]:
            p0, q0 = b_keys[-1][1]
            out[bname] = (p0.copy(), q0.copy())
            continue
        idx = 0
        while idx + 1 < len(b_keys) and b_keys[idx + 1][0] < t_target:
            idx += 1
        t0, (pos0, q0) = b_keys[idx]
        t1, (pos1, q1) = b_keys[idx + 1]
        alpha = (t_target - t0) / max(1e-6, t1 - t0)
        q1_adj = -q1 if q0.dot(q1) < 0.0 else q1
        out[bname] = (pos0.lerp(pos1, alpha), q0.slerp(q1_adj, alpha))
    return out


def _calibrate_ground_and_bake(
    arm_obj,
    action_name: str,
    frame_start: int,
    frame_end: int,
    is_cyclic: bool,
    sample_fn,
    target_min_z: float = -0.015,
    base_z_offset: float = 0.0,
    calibrate_ground: bool = True,
):
    """Faz bake inicial, mede min_foot_z e ajusta Torso Z uniformemente para plantar os pés no chão."""
    _bake_parent_relative_sequence(
        arm_obj,
        action_name=action_name,
        frame_start=frame_start,
        frame_end=frame_end,
        is_cyclic=is_cyclic,
        sample_fn=sample_fn,
        torso_z_offset=base_z_offset,
    )
    if not calibrate_ground:
        return bpy.data.actions[action_name]

    scene = bpy.context.scene
    last_eval = frame_end - 1 if is_cyclic else frame_end
    min_foot_z = float("inf")
    for f in range(frame_start, last_eval + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        for leg_name, rest_c, half in (
            ("RightLeg", Vector((-0.5, 0.0, 1.0)), Vector((0.48, 0.49, 0.99))),
            ("LeftLeg", Vector((0.5, 0.0, 1.0)), Vector((0.48, 0.49, 0.99))),
        ):
            pb = arm_obj.pose.bones[leg_name]
            pm = arm_obj.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()
            c = pm @ rest_c
            rot = pm.to_3x3()
            ext_z = (
                abs(rot.col[0].normalized().z) * half.x
                + abs(rot.col[1].normalized().z) * half.y
                + abs(rot.col[2].normalized().z) * half.z
            )
            min_foot_z = min(min_foot_z, c.z - ext_z)

    z_lift = base_z_offset + (target_min_z - min_foot_z)
    return _bake_parent_relative_sequence(
        arm_obj,
        action_name=action_name,
        frame_start=frame_start,
        frame_end=frame_end,
        is_cyclic=is_cyclic,
        sample_fn=sample_fn,
        torso_z_offset=z_lift,
    )


def _bake_parent_relative_sequence(
    arm_obj,
    action_name: str,
    frame_start: int,
    frame_end: int,
    is_cyclic: bool,
    sample_fn,
    torso_z_offset: float = 0.0,
):
    """
    Grava keyframes a partir de transformações já relativas ao pai (espaço Motor6D convertido p/ Blender).
    """
    scene = bpy.context.scene
    action, cb = _create_or_replace_action(arm_obj, action_name, is_cyclic)
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "QUATERNION"

    prev_quats: dict[str, Quaternion] = {}
    bone_order = ["HumanoidRootPart", "Torso", "Head", "RightArm", "LeftArm", "RightLeg", "LeftLeg"]
    total_span = max(1, frame_end - frame_start)

    # Pré-amostra todos os quadros; se cíclico, suaviza levemente a emenda (wrap periódico C1)
    sampled_frames = []
    for i in range(total_span + 1):
        u = ((i % total_span) / float(total_span)) if is_cyclic else (i / float(total_span))
        sampled_frames.append(sample_fn(u))

    if is_cyclic and total_span >= 6:
        # Suavização periódica leve na costura (proporcional à duração do ciclo) preservando f0 == fN exato
        n_cyc = total_span
        seam_rad = max(2, min(5, n_cyc // 7))
        passes = 3 if n_cyc >= 34 else 1
        w_peak = 0.44 if n_cyc >= 34 else 0.36
        buf = [sampled_frames[k] for k in range(n_cyc)]
        for _pass in range(passes):
            nxt = []
            for k in range(n_cyc):
                dist_seam = min(k, n_cyc - k)
                if dist_seam <= seam_rad:
                    w = max(0.05, w_peak * (1.0 - dist_seam / float(seam_rad + 1)))
                    p_prev = buf[(k - 1) % n_cyc]
                    p_curr = buf[k]
                    p_next = buf[(k + 1) % n_cyc]
                    blended = {}
                    for bname in bone_order:
                        pos0, q0 = p_prev.get(bname, (Vector((0, 0, 0)), Quaternion((1, 0, 0, 0))))
                        pos1, q1 = p_curr.get(bname, (Vector((0, 0, 0)), Quaternion((1, 0, 0, 0))))
                        pos2, q2 = p_next.get(bname, (Vector((0, 0, 0)), Quaternion((1, 0, 0, 0))))
                        q0a = -q0 if q1.dot(q0) < 0 else q0
                        q2a = -q2 if q1.dot(q2) < 0 else q2
                        q_avg = q0a.slerp(q2a, 0.5)
                        q_out = q1.slerp(-q_avg if q1.dot(q_avg) < 0 else q_avg, w)
                        pos_avg = 0.5 * (pos0 + pos2)
                        pos_out = pos1.lerp(pos_avg, w)
                        blended[bname] = (pos_out, q_out)
                    nxt.append(blended)
                else:
                    nxt.append(buf[k])
            buf = nxt
        sampled_frames = buf + [buf[0]]

    for i, f in enumerate(range(frame_start, frame_end + 1)):
        scene.frame_set(f)
        poses = sampled_frames[i]
        for bname in bone_order:
            pb = arm_obj.pose.bones[bname]
            b_pos, b_quat = poses.get(bname, (Vector((0.0, 0.0, 0.0)), Quaternion((1.0, 0.0, 0.0, 0.0))))
            if bname == "Torso" and torso_z_offset != 0.0:
                b_pos = Vector((b_pos.x, b_pos.y, b_pos.z + torso_z_offset))

            rest_rot = pb.bone.matrix_local.to_3x3()
            q_local = (rest_rot.inverted() @ b_quat.to_matrix() @ rest_rot).to_quaternion()
            if bname in prev_quats and q_local.dot(prev_quats[bname]) < 0.0:
                q_local = -q_local
            prev_quats[bname] = q_local.copy()

            pb.rotation_quaternion = q_local
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f)
            pb.location = rest_rot.inverted() @ b_pos
            pb.keyframe_insert(data_path="location", frame=f)

    _apply_smooth_bezier(cb)
    scene.frame_set(frame_start)
    return action


# =============================================================================
# ETAPA 1 — WALK_HANGOUT (30f @ 30fps = 1.000s, Loop, Priority = Movement)
# Baseada diretamente em "walk v2" do Arczis Movement System.rbxm com calibração de solo.
# =============================================================================

def _polish_walk_sample(raw_pose: dict[str, tuple[Vector, Quaternion]]) -> dict[str, tuple[Vector, Quaternion]]:
    """
    Preserva integralmente a marcha, o knee-tuck das pernas, o tronco e a cabeça do 'walk v2',
    corrigindo apenas o deslocamento dos braços que no arquivo original entravam no Torso/Pernas.
    """
    out = {k: (v[0].copy(), v[1].copy()) for k, v in raw_pose.items()}
    for bname, sign_x in (("RightArm", -1.0), ("LeftArm", 1.0)):
        if bname not in out:
            continue
        pos, quat = out[bname]
        # Mantém balanço frente/trás (pos.y), mas impede o braço de entrar no Torso (pos.x) ou afundar na coxa (pos.z)
        clean_x = sign_x * 0.045
        clean_y = pos.y * 0.75
        clean_z = max(-0.02, pos.z * 0.25)

        # Leve abdução natural (+5°/-5° roll) e suaviza yaw/roll extremo para nunca cruzar perna/tronco
        e = quat.to_euler("YXZ")
        pitch = e.x
        roll = e.y * 0.45 + math.radians(6.0 * sign_x * -1.0)
        # Note: sign_x = -1 (RightArm) precisa de roll positivo (+6°); sign_x = +1 (LeftArm) precisa de roll negativo (-6°)
        yaw = e.z * 0.35
        clean_mat = (
            Matrix.Rotation(yaw, 3, "Z")
            @ Matrix.Rotation(pitch, 3, "X")
            @ Matrix.Rotation(roll, 3, "Y")
        )
        out[bname] = (Vector((clean_x, clean_y, clean_z)), clean_mat.to_quaternion())
    return out


def build_walk_hangout(arm_obj):
    samples = _extract_arczi_kfs("walk v2")
    return _calibrate_ground_and_bake(
        arm_obj,
        action_name="Walk_Hangout",
        frame_start=1,
        frame_end=31,
        is_cyclic=True,
        sample_fn=lambda u: _polish_walk_sample(_sample_arczi_at(samples, u)),
        target_min_z=-0.015,
        calibrate_ground=True,
    )


# =============================================================================
# ETAPA 2 — RUN_HANGOUT (19f @ 30fps = 0.633s, Loop, Priority = Movement)
# Baseada diretamente em "run v2" do Arczis Movement System.rbxm.
# =============================================================================

def _polish_run_sample(raw_pose: dict[str, tuple[Vector, Quaternion]]) -> dict[str, tuple[Vector, Quaternion]]:
    """
    Preserva o tronco, cabeça e passadas com knee-tuck de 'run v2', mantendo os braços
    com balanço atlético natural mas fora do Torso, das coxas e da zona de Back Accessories.
    """
    out = {k: (v[0].copy(), v[1].copy()) for k, v in raw_pose.items()}
    for bname, sign_x in (("RightArm", -1.0), ("LeftArm", 1.0)):
        if bname not in out:
            continue
        pos, quat = out[bname]
        # Mantém ombro firme no encaixe lateral externo (evita braço entrando no tronco/costas)
        clean_x = sign_x * 0.08
        clean_y = max(-0.28, min(0.24, pos.y * 0.65))
        clean_z = max(-0.08, min(0.06, pos.z * 0.25))

        e = quat.to_euler("YXZ")
        # Contém pitch extremo (ex: -140°) para faixa atlética humana (-75°..+45°) e abduz levemente
        pitch = max(math.radians(-78.0), min(math.radians(46.0), e.x))
        roll_base = math.radians(11.0 * (-sign_x))  # +11° RightArm, -11° LeftArm
        roll = roll_base + e.y * 0.18
        yaw = max(math.radians(-18.0), min(math.radians(18.0), e.z * 0.28))
        clean_mat = (
            Matrix.Rotation(yaw, 3, "Z")
            @ Matrix.Rotation(pitch, 3, "X")
            @ Matrix.Rotation(roll, 3, "Y")
        )
        out[bname] = (Vector((clean_x, clean_y, clean_z)), clean_mat.to_quaternion())

    # Mantém joelhos apontando à frente e limita elevação (+Z) da coxa para a canela não entrar no Torso
    for lname, sign_x in (("RightLeg", -1.0), ("LeftLeg", 1.0)):
        if lname not in out:
            continue
        pos, quat = out[lname]
        e = quat.to_euler("YXZ")
        roll = max(math.radians(-10.0), min(math.radians(10.0), e.y * 0.5))
        yaw = max(math.radians(-14.0), min(math.radians(14.0), e.z * 0.45))
        clean_mat = (
            Matrix.Rotation(yaw, 3, "Z")
            @ Matrix.Rotation(e.x, 3, "X")
            @ Matrix.Rotation(roll, 3, "Y")
        )
        clean_x = pos.x * 0.45
        clean_z = min(-0.04, pos.z * 0.06 - 0.05) if pos.z > 0.1 else pos.z * 0.4
        clean_y = max(-0.48, pos.y * 0.45) if e.x > 0.35 else (pos.y * 0.60)
        out[lname] = (Vector((clean_x, clean_y, clean_z)), clean_mat.to_quaternion())
    return out


def build_run_hangout(arm_obj):
    samples = _extract_arczi_kfs("run v2")
    return _calibrate_ground_and_bake(
        arm_obj,
        action_name="Run_Hangout",
        frame_start=1,
        frame_end=21,  # 20 frames de ciclo (f1 == f21) @ 30fps = 0.667s
        is_cyclic=True,
        sample_fn=lambda u: _polish_run_sample(_sample_arczi_at(samples, u)),
        target_min_z=-0.015,
        calibrate_ground=True,
    )


# =============================================================================
# ETAPA 3 — JUMP PACK (Jump_Hangout, Fall_Hangout, Land_Hangout)
# Baseado em "jump", "fall" e "Land Anim" do Arczis Movement System.rbxm.
# =============================================================================

def _polish_air_sample(raw_pose: dict[str, tuple[Vector, Quaternion]], kind: str) -> dict[str, tuple[Vector, Quaternion]]:
    out = {k: (v[0].copy(), v[1].copy()) for k, v in raw_pose.items()}

    if "Torso" in out:
        tpos, tq = out["Torso"]
        te = tq.to_euler("YXZ")
        max_pitch = math.radians(24.0 if kind == "Land" else 20.0)
        tp = max(-max_pitch, min(max_pitch, te.x))
        tz = max(math.radians(-18.0), min(math.radians(18.0), te.z))
        ty = max(math.radians(-12.0), min(math.radians(12.0), te.y))
        tmat = Matrix.Rotation(tz, 3, "Z") @ Matrix.Rotation(tp, 3, "X") @ Matrix.Rotation(ty, 3, "Y")
        # Em Land, suaviza agachamento extremo (-1.16) para absorção hangout calma (-0.52)
        tz_pos = max(-0.52, tpos.z * 0.48) if kind == "Land" else tpos.z
        out["Torso"] = (Vector((tpos.x, tpos.y, tz_pos)), tmat.to_quaternion())

    if "Head" in out:
        hpos, hq = out["Head"]
        he = hq.to_euler("YXZ")
        hp = max(math.radians(-22.0), min(math.radians(20.0), he.x))
        hy = max(math.radians(-28.0), min(math.radians(28.0), he.z))
        hr = max(math.radians(-12.0), min(math.radians(12.0), he.y))
        hmat = Matrix.Rotation(hy, 3, "Z") @ Matrix.Rotation(hp, 3, "X") @ Matrix.Rotation(hr, 3, "Y")
        out["Head"] = (hpos, hmat.to_quaternion())

    for bname, sign_x in (("RightArm", -1.0), ("LeftArm", 1.0)):
        if bname not in out:
            continue
        pos, quat = out[bname]
        clean_x = sign_x * (0.11 if kind == "Fall" else 0.075)
        clean_y = max(-0.22, min(-0.02 if kind == "Fall" else 0.18, pos.y * 0.6))
        clean_z = max(-0.08, min(0.06, pos.z * 0.25))

        e = quat.to_euler("YXZ")
        max_arm_back = math.radians(-5.0 if kind == "Fall" else 32.0)
        pitch = max(math.radians(-62.0), min(max_arm_back, e.x))
        # Em Fall, mantém braços abertos de forma calma (20°..48°) sem debater
        base_abduct = 20.0 if kind == "Fall" else 11.0
        raw_roll_deg = math.degrees(e.y)
        if sign_x < 0:  # RightArm precisa roll > 0 para abduzir
            roll_deg = max(base_abduct, min(52.0, raw_roll_deg * 0.65 + 8.0))
        else:           # LeftArm precisa roll < 0 para abduzir
            roll_deg = min(-base_abduct, max(-52.0, raw_roll_deg * 0.65 - 8.0))
        yaw = max(math.radians(-18.0), min(math.radians(18.0), e.z * 0.35))
        clean_mat = (
            Matrix.Rotation(yaw, 3, "Z")
            @ Matrix.Rotation(pitch, 3, "X")
            @ Matrix.Rotation(math.radians(roll_deg), 3, "Y")
        )
        out[bname] = (Vector((clean_x, clean_y, clean_z)), clean_mat.to_quaternion())

    for lname, sign_x in (("RightLeg", -1.0), ("LeftLeg", 1.0)):
        if lname not in out:
            continue
        pos, quat = out[lname]
        e = quat.to_euler("YXZ")
        roll = max(math.radians(-10.0), min(math.radians(10.0), e.y * 0.55))
        yaw = max(math.radians(-12.0), min(math.radians(12.0), e.z * 0.5))
        clean_mat = (
            Matrix.Rotation(yaw, 3, "Z")
            @ Matrix.Rotation(e.x, 3, "X")
            @ Matrix.Rotation(roll, 3, "Y")
        )
        clean_x = pos.x * 0.45 + sign_x * 0.04
        clean_y = max(-0.55, min(0.25, pos.y * 0.65))
        clean_z = max(-0.08, min(0.32 if kind != "Land" else 0.34, pos.z * 0.45))
        out[lname] = (Vector((clean_x, clean_y, clean_z)), clean_mat.to_quaternion())
    return out


def build_jump_pack(arm_obj):
    jump_s = _extract_arczi_kfs("jump")
    fall_s = _extract_arczi_kfs("fall")
    land_s = _extract_arczi_kfs("Land Anim")

    jump_act = _calibrate_ground_and_bake(
        arm_obj,
        action_name="Jump_Hangout",
        frame_start=1,
        frame_end=14,
        is_cyclic=False,
        sample_fn=lambda u: _polish_air_sample(_sample_arczi_at(jump_s, u), "Jump"),
        target_min_z=-0.015,
        calibrate_ground=True,
    )
    fall_act = _calibrate_ground_and_bake(
        arm_obj,
        action_name="Fall_Hangout",
        frame_start=1,
        frame_end=41,  # 40 frames de ciclo (f1 == f41) @ 30fps = 1.333s
        is_cyclic=True,
        sample_fn=lambda u: _polish_air_sample(_sample_arczi_at(fall_s, u), "Fall"),
        target_min_z=0.18,
        base_z_offset=0.22,
        calibrate_ground=False,
    )
    land_act = _calibrate_ground_and_bake(
        arm_obj,
        action_name="Land_Hangout",
        frame_start=1,
        frame_end=15,
        is_cyclic=False,
        sample_fn=lambda u: _polish_air_sample(_sample_arczi_at(land_s, u), "Land"),
        target_min_z=-0.015,
        calibrate_ground=True,
    )
    return jump_act, fall_act, land_act


# =============================================================================
# ETAPA 4 — DASH 4 DIREÇÕES (Dash_Front, Dash_Back, Dash_Left, Dash_Right)
# 15 frames (1..15 = 14 intervalos @ 30fps = 0.467s), Non-loop, Priority = Action4.
# 6 beats humanos fluidos: Neutral -> Antecipação (contra-peso) -> Impulso -> Transição/Gather -> Absorção -> Recuperação
# com interpolação Catmull-Rom + overlap anatômico por osso (Torso lidera, Head/Arms seguem com arrasto orgânico).
# =============================================================================

_DASH_BONE_LAGS: dict[str, float] = {
    "HumanoidRootPart": 0.0,
    "Torso": 0.0,
    "RightLeg": -0.02,
    "LeftLeg": 0.02,
    "Head": 0.055,
    "RightArm": 0.08,
    "LeftArm": 0.085,
}


def _eul_q(pitch_x: float, roll_y: float, yaw_z: float) -> Quaternion:
    return (
        Matrix.Rotation(math.radians(yaw_z), 3, "Z")
        @ Matrix.Rotation(math.radians(pitch_x), 3, "X")
        @ Matrix.Rotation(math.radians(roll_y), 3, "Y")
    ).to_quaternion()


def _catmull_rom_vec(p_prev: Vector, p0: Vector, p1: Vector, p_next: Vector, t: float) -> Vector:
    """Spline cúbica suave para deslocamentos contínuos sem paradas secas nos keyframes."""
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p0)
        + (-p_prev + p1) * t
        + (2.0 * p_prev - 5.0 * p0 + 4.0 * p1 - p_next) * t2
        + (-p_prev + 3.0 * p0 - 3.0 * p1 + p_next) * t3
    )


def _sample_fluid_dash(
    keyframes: list[tuple[float, dict[str, tuple[Vector, Quaternion]]]],
    u: float,
    bone_lags: dict[str, float] | None = None,
) -> dict[str, tuple[Vector, Quaternion]]:
    """Interpola poses-chave com overlap orgânico por osso, Catmull-Rom e SLERP contínuo."""
    lags = bone_lags or _DASH_BONE_LAGS
    u_base = max(0.0, min(1.0, u))
    n = len(keyframes)
    bone_names = list(keyframes[0][1].keys())
    out: dict[str, tuple[Vector, Quaternion]] = {}

    for bname in bone_names:
        lag = lags.get(bname, 0.0)
        ub = max(0.0, min(1.0, u_base - lag * math.sin(math.pi * u_base)))

        if ub <= keyframes[0][0]:
            p0, q0 = keyframes[0][1][bname]
            out[bname] = (p0.copy(), q0.copy())
            continue
        if ub >= keyframes[-1][0]:
            p1, q1 = keyframes[-1][1][bname]
            out[bname] = (p1.copy(), q1.copy())
            continue

        idx = 0
        while idx + 1 < n and keyframes[idx + 1][0] < ub:
            idx += 1

        u0 = keyframes[idx][0]
        u1 = keyframes[idx + 1][0]
        t = (ub - u0) / max(1e-6, u1 - u0)
        # Curva sutil de ease cúbico sem zerar totalmente a tangente de passagem
        alpha = 0.65 * t + 0.35 * (t * t * (3.0 - 2.0 * t))

        p_prev = keyframes[max(0, idx - 1)][1][bname][0]
        p0, q0 = keyframes[idx][1][bname]
        p1, q1 = keyframes[idx + 1][1][bname]
        p_next = keyframes[min(n - 1, idx + 2)][1][bname][0]

        pos = _catmull_rom_vec(p_prev, p0, p1, p_next, t)
        q1_adj = -q1 if q0.dot(q1) < 0.0 else q1
        rot = q0.slerp(q1_adj, alpha)
        out[bname] = (pos, rot)

    return out


def _pose(
    torso=((0, 0, 0), (0, 0, 0)),
    head=((0, 0, 0), (0, 0, 0)),
    r_arm=((0, 0, 0), (0, 0, 0)),
    l_arm=((0, 0, 0), (0, 0, 0)),
    r_leg=((0, 0, 0), (0, 0, 0)),
    l_leg=((0, 0, 0), (0, 0, 0)),
) -> dict[str, tuple[Vector, Quaternion]]:
    return {
        "HumanoidRootPart": (Vector((0.0, 0.0, 0.0)), Quaternion((1.0, 0.0, 0.0, 0.0))),
        "Torso": (Vector(torso[0]), _eul_q(*torso[1])),
        "Head": (Vector(head[0]), _eul_q(*head[1])),
        "RightArm": (Vector(r_arm[0]), _eul_q(*r_arm[1])),
        "LeftArm": (Vector(l_arm[0]), _eul_q(*l_arm[1])),
        "RightLeg": (Vector(r_leg[0]), _eul_q(*r_leg[1])),
        "LeftLeg": (Vector(l_leg[0]), _eul_q(*l_leg[1])),
    }


def _dash_front_kfs():
    neutral = _pose(
        torso=((0.0, 0.0, 0.0), (2.0, 0.0, 0.0)),
        head=((0.0, 0.0, 0.0), (-1.5, 0.0, 0.0)),
        r_arm=((-0.05, 0.0, 0.0), (-2.0, 5.0, 0.0)),
        l_arm=((0.05, 0.0, 0.0), (2.0, -5.0, 0.0)),
        r_leg=((0.0, 0.0, 0.0), (0.0, 1.5, 0.0)),
        l_leg=((0.0, 0.0, 0.0), (0.0, -1.5, 0.0)),
    )
    coil = _pose(
        torso=((0.0, 0.07, -0.18), (12.0, 2.0, -6.0)),
        head=((0.0, 0.0, 0.0), (-7.0, -1.5, 5.0)),
        r_arm=((-0.07, 0.05, -0.02), (14.0, 11.0, -6.0)),
        l_arm=((0.07, -0.06, -0.02), (-18.0, -10.0, 6.0)),
        r_leg=((-0.03, -0.26, 0.16), (-18.0, 2.5, 2.0)),
        l_leg=((0.03, 0.14, -0.02), (16.0, -2.0, -3.0)),
    )
    burst = _pose(
        torso=((0.0, -0.20, -0.10), (25.5, 3.5, -13.0)),
        head=((0.0, 0.0, 0.0), (-15.0, -2.0, 11.0)),
        r_arm=((-0.10, 0.14, -0.02), (32.0, 18.0, -11.0)),
        l_arm=((0.08, -0.20, -0.03), (-48.0, -14.0, 15.0)),
        r_leg=((-0.04, -0.46, 0.14), (-46.0, 4.0, 4.0)),
        l_leg=((0.04, 0.20, -0.08), (40.0, -3.5, -5.0)),
    )
    glide_switch = _pose(
        torso=((0.0, -0.12, -0.06), (19.0, 1.5, -7.0)),
        head=((0.0, 0.0, 0.0), (-11.0, -1.0, 5.5)),
        r_arm=((-0.08, 0.06, -0.02), (18.0, 14.0, -6.0)),
        l_arm=((0.08, -0.14, -0.02), (-30.0, -12.0, 9.0)),
        r_leg=((-0.03, -0.32, 0.08), (-28.0, 3.0, 2.0)),
        l_leg=((0.03, -0.06, 0.10), (8.0, -3.0, -2.0)),
    )
    absorb = _pose(
        torso=((0.0, -0.03, -0.13), (11.0, -1.0, 2.0)),
        head=((0.0, 0.0, 0.0), (-6.0, 0.5, -1.5)),
        r_arm=((-0.06, -0.04, -0.01), (-8.0, 10.0, 2.0)),
        l_arm=((0.06, 0.04, -0.01), (10.0, -10.0, -2.0)),
        r_leg=((-0.02, -0.18, 0.06), (-18.0, 2.0, 1.0)),
        l_leg=((0.02, 0.04, 0.02), (6.0, -2.0, -1.0)),
    )
    return [(0.0, neutral), (0.13, coil), (0.30, burst), (0.54, glide_switch), (0.78, absorb), (1.0, neutral)]


def _dash_back_kfs():
    neutral = _dash_front_kfs()[0][1]
    coil = _pose(
        torso=((0.0, -0.06, -0.15), (12.0, -1.5, 4.0)),
        head=((0.0, 0.0, 0.0), (-7.0, 1.0, -3.0)),
        r_arm=((-0.07, -0.06, -0.01), (-18.0, 9.0, 6.0)),
        l_arm=((0.07, -0.04, -0.01), (-12.0, -9.0, -4.0)),
        r_leg=((-0.02, -0.18, 0.12), (-16.0, 2.0, 1.5)),
        l_leg=((0.02, 0.06, -0.01), (10.0, -2.0, -2.0)),
    )
    hop = _pose(
        torso=((0.0, 0.18, 0.04), (-7.5, -3.0, 9.5)),
        head=((0.0, 0.0, 0.0), (6.5, 2.0, -8.0)),
        r_arm=((-0.09, -0.18, -0.02), (-46.0, 14.0, 10.0)),
        l_arm=((0.09, -0.12, -0.02), (-32.0, -14.0, -8.0)),
        r_leg=((-0.03, -0.12, 0.14), (-14.0, 3.5, -2.0)),
        l_leg=((0.03, -0.34, 0.18), (-34.0, -3.5, 3.0)),
    )
    reach_back = _pose(
        torso=((0.0, 0.12, -0.04), (3.0, -2.0, 6.0)),
        head=((0.0, 0.0, 0.0), (-2.0, 1.0, -5.0)),
        r_arm=((-0.08, -0.10, -0.01), (-28.0, 12.0, 6.0)),
        l_arm=((0.08, -0.06, -0.01), (-18.0, -12.0, -5.0)),
        r_leg=((-0.03, 0.18, -0.02), (28.0, 3.0, -2.0)),
        l_leg=((0.03, -0.22, 0.08), (-20.0, -3.0, 2.0)),
    )
    absorb = _pose(
        torso=((0.0, 0.04, -0.13), (9.5, -1.0, 2.5)),
        head=((0.0, 0.0, 0.0), (-5.5, 0.5, -2.0)),
        r_arm=((-0.06, 0.04, -0.01), (10.0, 9.0, 2.0)),
        l_arm=((0.06, 0.02, -0.01), (6.0, -9.0, -2.0)),
        r_leg=((-0.02, 0.06, 0.02), (10.0, 2.0, -1.0)),
        l_leg=((0.02, -0.16, 0.06), (-14.0, -2.0, 1.0)),
    )
    return [(0.0, neutral), (0.13, coil), (0.30, hop), (0.54, reach_back), (0.78, absorb), (1.0, neutral)]


def _dash_side_kfs(sign: float):
    """sign=+1 -> Dash_Left (+X); sign=-1 -> Dash_Right (-X)."""
    neutral = _dash_front_kfs()[0][1]

    def mirror_pose(t_xy, t_rot, h_rot, lead_arm, trail_arm, lead_leg, trail_leg):
        if sign > 0:  # Left (+X)
            return _pose(
                torso=(t_xy, t_rot),
                head=((0.0, 0.0, 0.0), h_rot),
                l_arm=lead_arm,
                r_arm=trail_arm,
                l_leg=lead_leg,
                r_leg=trail_leg,
            )
        # Right (-X): espelho perfeito no eixo X
        return _pose(
            torso=((-t_xy[0], t_xy[1], t_xy[2]), (t_rot[0], -t_rot[1], -t_rot[2])),
            head=((0.0, 0.0, 0.0), (h_rot[0], -h_rot[1], -h_rot[2])),
            r_arm=((-lead_arm[0][0], lead_arm[0][1], lead_arm[0][2]), (lead_arm[1][0], -lead_arm[1][1], -lead_arm[1][2])),
            l_arm=((-trail_arm[0][0], trail_arm[0][1], trail_arm[0][2]), (trail_arm[1][0], -trail_arm[1][1], -trail_arm[1][2])),
            r_leg=((-lead_leg[0][0], lead_leg[0][1], lead_leg[0][2]), (lead_leg[1][0], -lead_leg[1][1], -lead_leg[1][2])),
            l_leg=((-trail_leg[0][0], trail_leg[0][1], trail_leg[0][2]), (trail_leg[1][0], -trail_leg[1][1], -trail_leg[1][2])),
        )

    # Contra-antecipação sutil na direção oposta antes de lançar lateralmente
    coil = mirror_pose(
        (-0.07, 0.02, -0.13), (8.0, -4.0, -2.5), (-4.0, 3.0, 2.0),
        ((0.06, 0.02, -0.01), (6.0, -9.0, 2.0)),
        ((-0.07, -0.05, -0.01), (-16.0, 10.0, -4.0)),
        ((0.04, -0.10, 0.08), (-10.0, -7.0, 2.0)),
        ((-0.02, 0.02, -0.02), (6.0, 5.0, -1.0)),
    )
    glide = mirror_pose(
        (0.16, -0.04, 0.04), (11.5, 21.0, 10.0), (-5.5, -13.5, -8.5),
        ((0.10, -0.10, -0.02), (-28.0, -26.0, 12.0)),
        ((-0.10, 0.06, -0.02), (18.0, 22.0, -7.0)),
        ((0.14, -0.22, 0.14), (-22.0, -22.0, 7.0)),
        ((-0.07, 0.06, -0.06), (10.0, 20.0, -3.0)),
    )
    gather = mirror_pose(
        (0.11, -0.02, -0.04), (9.0, 13.0, 5.5), (-4.0, -8.0, -4.5),
        ((0.08, -0.06, -0.01), (-16.0, -17.0, 6.0)),
        ((-0.08, 0.04, -0.01), (12.0, 15.0, -4.0)),
        ((0.09, -0.12, 0.03), (-12.0, -13.0, 4.0)),
        ((-0.04, -0.08, 0.10), (-14.0, 10.0, -2.0)),
    )
    absorb = mirror_pose(
        (0.03, 0.0, -0.11), (6.5, 4.0, 1.5), (-3.0, -2.5, -1.0),
        ((0.06, 0.02, -0.01), (4.0, -9.0, 1.5)),
        ((-0.06, -0.03, -0.01), (-8.0, 9.5, -2.0)),
        ((0.04, -0.08, 0.04), (-8.0, -6.0, 1.5)),
        ((-0.02, 0.0, 0.02), (2.0, 5.0, -1.0)),
    )
    return [(0.0, neutral), (0.13, coil), (0.30, glide), (0.54, gather), (0.78, absorb), (1.0, neutral)]


def build_dash_pack(arm_obj):
    df_kfs = _dash_front_kfs()
    db_kfs = _dash_back_kfs()
    dl_kfs = _dash_side_kfs(+1.0)
    dr_kfs = _dash_side_kfs(-1.0)

    df = _calibrate_ground_and_bake(
        arm_obj, "Dash_Front", 1, 15, False, lambda u: _sample_fluid_dash(df_kfs, u),
        target_min_z=-0.015, calibrate_ground=True,
    )
    db = _calibrate_ground_and_bake(
        arm_obj, "Dash_Back", 1, 15, False, lambda u: _sample_fluid_dash(db_kfs, u),
        target_min_z=-0.015, calibrate_ground=True,
    )
    dl = _calibrate_ground_and_bake(
        arm_obj, "Dash_Left", 1, 15, False, lambda u: _sample_fluid_dash(dl_kfs, u),
        target_min_z=-0.015, calibrate_ground=True,
    )
    dr = _calibrate_ground_and_bake(
        arm_obj, "Dash_Right", 1, 15, False, lambda u: _sample_fluid_dash(dr_kfs, u),
        target_min_z=-0.015, calibrate_ground=True,
    )
    return df, db, dl, dr


ACTION_ORDER = [
    ("Walk_Hangout", 1, 31, True, "Walk", "Movement", True),
    ("Run_Hangout", 1, 21, True, "Run", "Movement", True),
    ("Jump_Hangout", 1, 14, False, "Jump", "Action", True),
    ("Fall_Hangout", 1, 41, True, "Fall", "Action", False),
    ("Land_Hangout", 1, 15, False, "Land", "Action", True),
    ("Dash_Front", 1, 15, False, "Dash", "Action4", True),
    ("Dash_Back", 1, 15, False, "Dash", "Action4", True),
    ("Dash_Left", 1, 15, False, "Dash", "Action4", True),
    ("Dash_Right", 1, 15, False, "Dash", "Action4", True),
]


def finalize_nla_and_save(arm_obj, out_path: str = BLEND_OUT_PATH):
    """Empurra todas as 9 Actions aprovadas para trilhas NLA mutadas e salva o .blend final."""
    arm_obj.animation_data_create()
    arm_obj.animation_data.use_nla = False
    for tr in list(arm_obj.animation_data.nla_tracks):
        arm_obj.animation_data.nla_tracks.remove(tr)

    for act_name, f0, f1, *_ in ACTION_ORDER:
        act = bpy.data.actions[act_name]
        act.use_fake_user = True
        tr = arm_obj.animation_data.nla_tracks.new()
        tr.name = act_name
        strip = tr.strips.new(act_name, f0, act)
        strip.action_frame_start = f0
        strip.action_frame_end = f1
        if hasattr(strip, "action_slot") and act.slots:
            strip.action_slot = act.slots[0]
        tr.mute = True

    walk_act = bpy.data.actions["Walk_Hangout"]
    arm_obj.animation_data.action = walk_act
    slot = next(iter(arm_obj.animation_data.action_suitable_slots), None)
    if slot is None and walk_act.slots:
        slot = walk_act.slots[0]
    arm_obj.animation_data.action_slot = slot

    scene = bpy.context.scene
    scene.timeline_markers.clear()
    scene.frame_start = 1
    scene.frame_end = 30
    scene.frame_set(1)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_path)
    return out_path


def main():
    arm = setup_scene_and_r6_rig()
    build_walk_hangout(arm)
    build_run_hangout(arm)
    build_jump_pack(arm)
    build_dash_pack(arm)
    out = finalize_nla_and_save(arm)
    print(f"[build_r6_hangout_locomotion] Saved {out} with 9 Actions + NLA tracks.")


if __name__ == "__main__":
    main()
