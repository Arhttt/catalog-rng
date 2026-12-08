"""export_r6_hangout_to_roblox.py — Exporta as 9 Actions de r6_hangout_locomotion.blend para Luau (Rojo/Roblox).

Usa a inversa matemática exata da convenção Arczi/Motor6D C0 de build_r6_hangout_locomotion.py
e gera src/ReplicatedStorage/Utility/HangoutLocomotionClips.luau (--!strict) pronto para:
  1. KeyframeSequenceProvider:RegisterKeyframeSequence(...) via BuildKeyframeSequence / PopulateFolder
  2. Fallback direto em Motor6D.Transform (ApplyToMotors) em servidores publicados
"""

import json
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

REPO_ROOT = r"C:\Users\Administrator\Documents\workspace\Jogos do Roblox\Catalog RNG"
PACK_BLEND_PATH = os.path.join(REPO_ROOT, "assets", "blend", "animations", "r6_hangout_locomotion.blend")
OUT_LUAU_PATH = os.path.join(REPO_ROOT, "src", "ReplicatedStorage", "Utility", "HangoutLocomotionClips.luau")

_T_RBX_TO_BLEND = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))

_RBX_C0_ROTS: dict[str, Matrix] = {
    "Torso": Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))),
    "Head": Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))),
    "Right Arm": Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))),
    "Left Arm": Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))),
    "Right Leg": Matrix(((0, 0, 1), (0, 1, 0), (-1, 0, 0))),
    "Left Leg": Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))),
}

# (blender_bone_name, roblox_pose_name)
EXPORT_BONES: list[tuple[str, str]] = [
    ("Torso", "Torso"),
    ("Head", "Head"),
    ("RightArm", "Right Arm"),
    ("LeftArm", "Left Arm"),
    ("RightLeg", "Right Leg"),
    ("LeftLeg", "Left Leg"),
]

EXPORT_CLIPS: list[tuple[str, int, int, bool, str]] = [
    ("Walk_Hangout", 1, 31, True, "Movement"),
    ("Run_Hangout", 1, 21, True, "Movement"),
    ("Jump_Hangout", 1, 14, False, "Action"),
    ("Fall_Hangout", 1, 41, True, "Action"),
    ("Land_Hangout", 1, 15, False, "Action"),
    ("Dash_Front", 1, 15, False, "Action4"),
    ("Dash_Back", 1, 15, False, "Action4"),
    ("Dash_Left", 1, 15, False, "Action4"),
    ("Dash_Right", 1, 15, False, "Action4"),
]


def _fmt(v: float) -> str:
    if abs(v) < 0.00005:
        v = 0.0
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" or s == "" else s


def export_clips() -> dict:
    if os.path.normcase(bpy.data.filepath) != os.path.normcase(PACK_BLEND_PATH):
        bpy.ops.wm.open_mainfile(filepath=PACK_BLEND_PATH)

    scene = bpy.context.scene
    fps = float(scene.render.fps or 30)
    arm_obj = bpy.data.objects["R6_Rig"]
    arm_obj.animation_data_create()
    arm_obj.animation_data.use_nla = False

    clips_out: list[tuple[str, float, bool, str, list[list[float]]]] = []
    stats: dict[str, dict] = {}

    for clip_name, f0, f1, looped, priority in EXPORT_CLIPS:
        act = bpy.data.actions[clip_name]
        arm_obj.animation_data.action = act
        slot = next(iter(arm_obj.animation_data.action_suitable_slots), None) or (act.slots[0] if act.slots else None)
        arm_obj.animation_data.action_slot = slot

        duration = round((f1 - f0) / fps, 4)
        rows: list[list[float]] = []
        prev_quats: dict[str, Quaternion] = {}

        for f in range(f0, f1 + 1):
            scene.frame_set(f)
            bpy.context.view_layer.update()
            t_sec = (f - f0) / fps
            row: list[float] = [t_sec]

            for b_name, rbx_name in EXPORT_BONES:
                pb = arm_obj.pose.bones[b_name]
                rest_rot = pb.bone.matrix_local.to_3x3()
                b_rot = rest_rot @ pb.rotation_quaternion.to_matrix() @ rest_rot.inverted()
                b_pos = rest_rot @ pb.location

                char_rot = _T_RBX_TO_BLEND.transposed() @ b_rot @ _T_RBX_TO_BLEND
                char_pos = _T_RBX_TO_BLEND.transposed() @ b_pos

                c0 = _RBX_C0_ROTS[rbx_name]
                rot_m = c0.transposed() @ char_rot @ c0
                pos_m = c0.transposed() @ char_pos
                q_m = rot_m.to_quaternion().normalized()
                if rbx_name in prev_quats and q_m.dot(prev_quats[rbx_name]) < 0.0:
                    q_m = -q_m
                prev_quats[rbx_name] = q_m.copy()

                row.extend([pos_m.x, pos_m.y, pos_m.z, q_m.x, q_m.y, q_m.z, q_m.w])

            rows.append(row)

        clips_out.append((clip_name, duration, looped, priority, rows))
        stats[clip_name] = {
            "frames": len(rows),
            "duration": duration,
            "looped": looped,
            "priority": priority,
        }

    lines: list[str] = [
        "--!strict",
        "-- HangoutLocomotionClips.luau",
        "-- Exportado automaticamente de assets/blend/animations/r6_hangout_locomotion.blend (30 fps).",
        "-- Nao edite manualmente; regenere via assets/scripts/export_r6_hangout_to_roblox.py.",
        "",
        "export type FrameRow = { number }",
        "export type ClipData = {",
        "\tDuration: number,",
        "\tFPS: number,",
        "\tLooped: boolean,",
        "\tPriority: string,",
        "\tFrames: { FrameRow },",
        "}",
        "",
        "local HangoutLocomotionClips = {}",
        "",
        "HangoutLocomotionClips.CLIP_NAMES = {",
    ]
    for clip_name, *_ in clips_out:
        lines.append(f'\t"{clip_name}",')
    lines.append("}")
    lines.append("")
    lines.append("HangoutLocomotionClips.Clips = ({")

    for clip_name, duration, looped, priority, rows in clips_out:
        lines.append(f"\t{clip_name} = {{")
        lines.append(f"\t\tDuration = {_fmt(duration)},")
        lines.append(f"\t\tFPS = {int(fps)},")
        lines.append(f"\t\tLooped = {'true' if looped else 'false'},")
        lines.append(f'\t\tPriority = "{priority}",')
        lines.append("\t\tFrames = {")
        for row in rows:
            nums = ", ".join(_fmt(v) for v in row)
            lines.append(f"\t\t\t{{ {nums} }},")
        lines.append("\t\t},")
        lines.append("\t},")

    lines.extend([
        "} :: any) :: { [string]: ClipData }",
        "",
        "local function rowToCF(row: FrameRow, offset: number): CFrame",
        "\treturn CFrame.new(",
        "\t\trow[offset],",
        "\t\trow[offset + 1],",
        "\t\trow[offset + 2],",
        "\t\trow[offset + 3],",
        "\t\trow[offset + 4],",
        "\t\trow[offset + 5],",
        "\t\trow[offset + 6]",
        "\t)",
        "end",
        "",
        "local function makePose(name: string, cf: CFrame, weight: number, parent: Instance): Pose",
        '\tlocal p = Instance.new("Pose")',
        "\tp.Name = name",
        "\tp.CFrame = cf",
        "\tp.Weight = weight",
        "\tp.EasingStyle = Enum.PoseEasingStyle.Linear",
        "\tp.EasingDirection = Enum.PoseEasingDirection.In",
        "\tp.Parent = parent",
        "\treturn p",
        "end",
        "",
        "function HangoutLocomotionClips.BuildKeyframeSequence(clipName: string): KeyframeSequence?",
        "\tlocal clip = HangoutLocomotionClips.Clips[clipName]",
        "\tif not clip then return nil end",
        "",
        '\tlocal seq = Instance.new("KeyframeSequence")',
        "\tseq.Name = clipName",
        "\tseq.Loop = clip.Looped",
        '\tif clip.Priority == "Action4" then',
        "\t\tseq.Priority = Enum.AnimationPriority.Action4",
        '\telseif clip.Priority == "Action" then',
        "\t\tseq.Priority = Enum.AnimationPriority.Action",
        "\telse",
        "\t\tseq.Priority = Enum.AnimationPriority.Movement",
        "\tend",
        "",
        "\tfor i, row in ipairs(clip.Frames) do",
        '\t\tlocal kf = Instance.new("Keyframe")',
        '\t\tkf.Name = "KF_" .. tostring(i)',
        "\t\tkf.Time = row[1]",
        '\t\tlocal hrp = makePose("HumanoidRootPart", CFrame.identity, 0, kf)',
        '\t\tlocal torso = makePose("Torso", rowToCF(row, 2), 1, hrp)',
        '\t\tmakePose("Head", rowToCF(row, 9), 1, torso)',
        '\t\tmakePose("Right Arm", rowToCF(row, 16), 1, torso)',
        '\t\tmakePose("Left Arm", rowToCF(row, 23), 1, torso)',
        '\t\tmakePose("Right Leg", rowToCF(row, 30), 1, torso)',
        '\t\tmakePose("Left Leg", rowToCF(row, 37), 1, torso)',
        "\t\tkf.Parent = seq",
        "\tend",
        "\treturn seq",
        "end",
        "",
        "function HangoutLocomotionClips.PopulateFolder(parent: Instance): Folder",
        '\tlocal existing = parent:FindFirstChild("HangoutLocomotionR6")',
        "\tif existing then existing:Destroy() end",
        "",
        '\tlocal folder = Instance.new("Folder")',
        '\tfolder.Name = "HangoutLocomotionR6"',
        "\tfor _, clipName in ipairs(HangoutLocomotionClips.CLIP_NAMES) do",
        "\t\tlocal seq = HangoutLocomotionClips.BuildKeyframeSequence(clipName)",
        "\t\tif seq then seq.Parent = folder end",
        "\tend",
        "\tfolder.Parent = parent",
        "\treturn folder",
        "end",
        "",
        "local MOTOR_OFFSETS: { { Name: string, Offset: number } } = {",
        '\t{ Name = "Neck", Offset = 9 },',
        '\t{ Name = "Right Shoulder", Offset = 16 },',
        '\t{ Name = "Left Shoulder", Offset = 23 },',
        '\t{ Name = "Right Hip", Offset = 30 },',
        '\t{ Name = "Left Hip", Offset = 37 },',
        "}",
        "",
        "function HangoutLocomotionClips.ApplyToMotors(",
        "\tclipName: string,",
        "\ttimeSec: number,",
        "\tmotors: { [string]: Motor6D },",
        "\trootJoint: Motor6D?,",
        "\tcurrentTransforms: { [string]: CFrame },",
        "\talpha: number",
        "): boolean",
        "\tlocal clip = HangoutLocomotionClips.Clips[clipName]",
        "\tif not clip or #clip.Frames == 0 then return false end",
        "",
        "\tlocal frames = clip.Frames",
        "\tlocal n = #frames",
        "\tlocal dur = math.max(1e-4, clip.Duration)",
        "\tlocal t = if clip.Looped then (timeSec % dur) else math.clamp(timeSec, 0, dur)",
        "",
        "\tlocal lo = 1",
        "\tlocal hi = 1",
        "\tlocal frac = 0",
        "\tif n > 1 then",
        "\t\tfor i = 1, n - 1 do",
        "\t\t\tif t <= frames[i + 1][1] or i == n - 1 then",
        "\t\t\t\tlo = i",
        "\t\t\t\thi = i + 1",
        "\t\t\t\tlocal span = math.max(1e-5, frames[hi][1] - frames[lo][1])",
        "\t\t\t\tfrac = math.clamp((t - frames[lo][1]) / span, 0, 1)",
        "\t\t\t\tbreak",
        "\t\t\tend",
        "\t\tend",
        "\tend",
        "",
        "\tlocal rowA = frames[lo]",
        "\tlocal rowB = frames[hi]",
        "\tlocal kBlend = math.clamp(alpha, 0, 1)",
        "",
        "\tlocal rj = rootJoint or motors.RootJoint",
        "\tif rj and rj.Parent then",
        "\t\tlocal target = rowToCF(rowA, 2):Lerp(rowToCF(rowB, 2), frac)",
        "\t\tlocal prev = currentTransforms.RootJoint or rj.Transform",
        "\t\tlocal nextCF = prev:Lerp(target, kBlend)",
        "\t\tcurrentTransforms.RootJoint = nextCF",
        "\t\trj.Transform = nextCF",
        "\tend",
        "",
        "\tfor _, mInfo in ipairs(MOTOR_OFFSETS) do",
        "\t\tlocal m = motors[mInfo.Name]",
        "\t\tif m and m.Parent then",
        "\t\t\tlocal target = rowToCF(rowA, mInfo.Offset):Lerp(rowToCF(rowB, mInfo.Offset), frac)",
        "\t\t\tlocal prev = currentTransforms[mInfo.Name] or m.Transform",
        "\t\t\tlocal nextCF = prev:Lerp(target, kBlend)",
        "\t\t\tcurrentTransforms[mInfo.Name] = nextCF",
        "\t\t\tm.Transform = nextCF",
        "\t\tend",
        "\tend",
        "\treturn true",
        "end",
        "",
        "return HangoutLocomotionClips",
        "",
    ])

    os.makedirs(os.path.dirname(OUT_LUAU_PATH), exist_ok=True)
    content = "\n".join(lines)
    with open(OUT_LUAU_PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)

    return {
        "out_path": OUT_LUAU_PATH,
        "bytes": os.path.getsize(OUT_LUAU_PATH),
        "clips": stats,
    }


if __name__ == "__main__":
    print(json.dumps(export_clips(), indent=2))
