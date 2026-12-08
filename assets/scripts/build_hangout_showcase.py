"""build_hangout_showcase.py — Cena showcase com as 9 animações R6 Hangout (Arczi + C0 real) lado a lado no Blender 5.3.

Uso dentro do Blender 5.3:
    import build_hangout_showcase as bhs
    bhs.build_showcase()

Abre assets/blend/animations/r6_hangout_locomotion.blend sem modificá-lo, clona 9 rigs R6
em 2 fileiras escalonadas com labels 3D e NLA tracks sincronizadas (frames 1..180 @ 30fps),
e salva em assets/blend/animations/r6_hangout_showcase.blend.
"""

import json
import math
import os

import bpy
from mathutils import Vector

PACK_BLEND_PATH = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\blend\animations\r6_hangout_locomotion.blend"
SHOWCASE_BLEND_PATH = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG\assets\blend\animations\r6_hangout_showcase.blend"

# Exatamente os frame ranges de build_r6_hangout_locomotion.ACTION_ORDER
SHOWCASE_LAYOUT: list[dict] = [
    {"action": "Walk_Hangout", "label": "WALK", "pos": (-12.0, 0.0, 0.0), "label_z": 6.15, "cyclic": True, "f0": 1, "f1": 31, "repeat": 6},
    {"action": "Run_Hangout", "label": "RUN", "pos": (-6.0, 0.0, 0.0), "label_z": 6.15, "cyclic": True, "f0": 1, "f1": 21, "repeat": 9},
    {"action": "Jump_Hangout", "label": "JUMP", "pos": (0.0, 0.0, 0.0), "label_z": 6.15, "cyclic": False, "f0": 1, "f1": 14, "starts": [1, 31, 61, 91, 121, 151]},
    {"action": "Fall_Hangout", "label": "FALL", "pos": (6.0, 0.0, 0.0), "label_z": 6.15, "cyclic": True, "f0": 1, "f1": 41, "repeat": 5},
    {"action": "Land_Hangout", "label": "LAND", "pos": (12.0, 0.0, 0.0), "label_z": 6.15, "cyclic": False, "f0": 1, "f1": 15, "starts": [1, 31, 61, 91, 121, 151]},
    {"action": "Dash_Front", "label": "DASH FRONT", "pos": (-9.0, 7.5, 0.0), "label_z": 6.65, "cyclic": False, "f0": 1, "f1": 15, "starts": [1, 31, 61, 91, 121, 151]},
    {"action": "Dash_Back", "label": "DASH BACK", "pos": (-3.0, 7.5, 0.0), "label_z": 6.65, "cyclic": False, "f0": 1, "f1": 15, "starts": [1, 31, 61, 91, 121, 151]},
    {"action": "Dash_Left", "label": "DASH LEFT", "pos": (3.0, 7.5, 0.0), "label_z": 6.65, "cyclic": False, "f0": 1, "f1": 15, "starts": [1, 31, 61, 91, 121, 151]},
    {"action": "Dash_Right", "label": "DASH RIGHT", "pos": (9.0, 7.5, 0.0), "label_z": 6.65, "cyclic": False, "f0": 1, "f1": 15, "starts": [1, 31, 61, 91, 121, 151]},
]


def _make_mat(name: str, rgba: tuple[float, float, float, float], roughness: float = 0.6, emission: float = 0.0) -> bpy.types.Material:
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Roughness"].default_value = roughness
        if emission > 0.0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = rgba
            bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def _create_showcase_ground(col_ref: bpy.types.Collection) -> None:
    # Remove pisos/marcadores antigos da cena single-rig
    for ob in list(bpy.data.objects):
        ln = ob.name.lower()
        if ln.startswith("ref_") and any(k in ln for k in ("ground", "floor", "front", "grid", "arrow")):
            bpy.data.objects.remove(ob, do_unlink=True)

    mesh = bpy.data.meshes.new("Showcase_Ground_Mesh")
    hx, hy = 18.0, 13.0
    cy = 3.5
    z0, z1 = -0.05, 0.0
    verts = [
        (-hx, cy - hy, z0), (hx, cy - hy, z0), (hx, cy + hy, z0), (-hx, cy + hy, z0),
        (-hx, cy - hy, z1), (hx, cy - hy, z1), (hx, cy + hy, z1), (-hx, cy + hy, z1),
    ]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new("REF_ShowcaseGround", mesh)
    ob.data.materials.append(_make_mat("Mat_Showcase_Ground", (0.14, 0.15, 0.17, 1.0), roughness=0.85))
    ob.hide_select = True
    col_ref.objects.link(ob)


def build_showcase() -> dict:
    bpy.ops.wm.open_mainfile(filepath=PACK_BLEND_PATH)
    scene = bpy.context.scene
    scene.render.fps = 30
    scene.render.fps_base = 1.0
    scene.frame_start = 1
    scene.frame_end = 180

    template_rig = bpy.data.objects["R6_Rig"]
    template_parts = [o for o in bpy.data.objects if o.parent == template_rig]

    col_showcase = bpy.data.collections.new("COL_Showcase")
    scene.collection.children.link(col_showcase)

    col_ref = bpy.data.collections.get("COL_Reference") or scene.collection
    _create_showcase_ground(col_ref)

    # Ajusta câmera e luzes da cena de referência de forma case-insensitive
    cam = next((o for o in bpy.data.objects if o.type == "CAMERA"), None)
    if cam is not None:
        cam.location = Vector((0.0, -25.0, 12.5))
        cam.data.lens = 38.0
        direction = Vector((0.0, 3.2, 2.8)) - cam.location
        cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    light_presets = [
        ((8.0, -14.0, 16.0), 1500.0, 18.0),
        ((-12.0, -10.0, 12.0), 750.0, 20.0),
        ((0.0, 18.0, 14.0), 950.0, 18.0),
    ]
    for idx, lo in enumerate(lights[:3]):
        loc, energy, size = light_presets[idx]
        lo.location = loc
        lo.data.energy = energy
        if hasattr(lo.data, "size"):
            lo.data.size = size

    label_mat = _make_mat("Mat_Showcase_Label", (0.94, 0.96, 0.99, 1.0), roughness=0.35, emission=0.45)
    created_rigs: list[tuple[str, bpy.types.Object]] = []

    for item in SHOWCASE_LAYOUT:
        act_name = item["action"]
        label = item["label"]
        pos = item["pos"]
        act = bpy.data.actions[act_name]
        act.use_fake_user = True
        act_slot = act.slots[0] if len(act.slots) > 0 else None

        rig_copy = template_rig.copy()
        rig_copy.data = template_rig.data.copy()
        rig_copy.name = f"R6_Rig_{act_name}"
        rig_copy.location = Vector(pos)
        col_showcase.objects.link(rig_copy)

        for pb in rig_copy.pose.bones:
            pb.location = Vector((0.0, 0.0, 0.0))
            pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
            pb.scale = Vector((1.0, 1.0, 1.0))

        rig_copy.animation_data_create()
        rig_copy.animation_data.action = None
        rig_copy.animation_data.use_nla = True
        for tr in list(rig_copy.animation_data.nla_tracks):
            rig_copy.animation_data.nla_tracks.remove(tr)

        track = rig_copy.animation_data.nla_tracks.new()
        track.name = act_name
        track.mute = False

        if item["cyclic"]:
            strip = track.strips.new(name=act_name, start=1, action=act)
            strip.action_frame_start = float(item["f0"])
            strip.action_frame_end = float(item["f1"])
            strip.repeat = float(item["repeat"])
            strip.extrapolation = "HOLD"
            strip.blend_type = "REPLACE"
            if act_slot is not None and hasattr(strip, "action_slot"):
                strip.action_slot = act_slot
        else:
            for s_idx, start_f in enumerate(item["starts"]):
                strip = track.strips.new(name=f"{act_name}_{s_idx+1}", start=start_f, action=act)
                strip.action_frame_start = float(item["f0"])
                strip.action_frame_end = float(item["f1"])
                strip.repeat = 1.0
                strip.extrapolation = "HOLD_FORWARD"
                strip.blend_type = "REPLACE"
                if act_slot is not None and hasattr(strip, "action_slot"):
                    strip.action_slot = act_slot

        # Clona todas as malhas R6 originais (incluindo R6_Face com olhos/sorriso)
        for part in template_parts:
            p_copy = part.copy()
            p_copy.data = part.data.copy()
            p_copy.name = f"{part.name}_{act_name}"
            p_copy.parent = rig_copy
            p_copy.matrix_parent_inverse.identity()
            for mod in p_copy.modifiers:
                if mod.type == "ARMATURE":
                    mod.object = rig_copy
            col_showcase.objects.link(p_copy)

        # Label 3D acima de cada personagem voltado para frente (-Y)
        txt_data = bpy.data.curves.new(name=f"Txt_{act_name}", type="FONT")
        txt_data.body = label
        txt_data.align_x = "CENTER"
        txt_data.size = 0.60
        txt_data.extrude = 0.03
        txt_ob = bpy.data.objects.new(f"Label_{act_name}", txt_data)
        txt_ob.location = Vector((pos[0], pos[1], item["label_z"]))
        txt_ob.rotation_euler = (math.radians(90.0), 0.0, 0.0)
        txt_ob.data.materials.append(label_mat)
        col_showcase.objects.link(txt_ob)

        created_rigs.append((act_name, rig_copy))

    # Remove template original após clonar os 9 rigs
    for part in template_parts:
        bpy.data.objects.remove(part, do_unlink=True)
    bpy.data.objects.remove(template_rig, do_unlink=True)
    for old_col_name in ("COL_Rig", "COL_Geo"):
        old_col = bpy.data.collections.get(old_col_name)
        if old_col is not None and len(old_col.objects) == 0:
            bpy.data.collections.remove(old_col)

    # Captura poses no frame 1 e frame 6 para provar movimento NLA real entre frames
    bones_chk = ("Torso", "LeftLeg", "RightArm")
    scene.frame_set(1)
    bpy.context.view_layer.update()
    f1_quats = {
        act_name: {b: r_ob.pose.bones[b].rotation_quaternion.copy() for b in bones_chk}
        for act_name, r_ob in created_rigs
    }

    scene.frame_set(6)
    bpy.context.view_layer.update()

    eval_check = {}
    for act_name, r_ob in created_rigs:
        deltas = {
            b: round(math.degrees(f1_quats[act_name][b].rotation_difference(r_ob.pose.bones[b].rotation_quaternion).angle), 2)
            for b in bones_chk
        }
        pose_mag = {
            b: round(math.degrees(r_ob.pose.bones[b].rotation_quaternion.angle), 2)
            for b in bones_chk
        }
        eval_check[act_name] = {
            "rig": r_ob.name,
            "pos": [round(v, 2) for v in r_ob.location],
            "nla_enabled": bool(r_ob.animation_data.use_nla),
            "nla_strips": len(r_ob.animation_data.nla_tracks[0].strips),
            "pose_deg_f6": pose_mag,
            "delta_f1_to_f6_deg": deltas,
            "animated": any(v > 0.5 for v in deltas.values()),
        }

    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = created_rigs[0][1]

    os.makedirs(os.path.dirname(SHOWCASE_BLEND_PATH), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=SHOWCASE_BLEND_PATH)
    return {
        "showcase_path": SHOWCASE_BLEND_PATH,
        "frame_range": [scene.frame_start, scene.frame_end],
        "fps": scene.render.fps,
        "all_animated": all(v["animated"] for v in eval_check.values()),
        "rigs": eval_check,
    }


if __name__ == "__main__":
    print(json.dumps(build_showcase(), indent=2))
