r"""
compile_r6_anim_clip.py — Pipeline data-driven Blender -> R6 (Catalog RNG).

Modos:
  1) --build-all-melee
     Gera combos multi-frame no Blender para as 6 famílias melee (Sword, Katana,
     Greatsword, Hammer, Daggers, Shield), executa passe anti-clipping lâmina x corpo
     R6 (run_blade_clearance_qa), salva 3 cenas .blend representativas para Preview Gate
     e compila módulos Luau compactos (--!strict) em src/ReplicatedStorage/Utility/GearAnimClips/.
  2) --source-json <clip.json> --clip-id <id> --family <AnimFamily>
     Ingere exportação JSON headless da Unreal Engine ([px,py,pz,qx,qy,qz,qw]),
     converte para espaço R6 + pulso virtual RightGearGrip e roda clearance QA.
  3) --source-fbx <anim.fbx> --clip-id <id> --family <AnimFamily>
     Ingere FBX Mixamo/Fab no Blender, realiza retargeting vetorial para R6 + RightGearGrip.

Uso no Blender:
  "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --factory-startup --python assets/scripts/compile_r6_anim_clip.py -- --build-all-melee
"""

import argparse
import json
import math
import os
import sys

import bmesh  # type: ignore
import bpy  # type: ignore
from mathutils import Euler, Matrix, Quaternion, Vector  # type: ignore


BLADE_LENGTHS = {
    "Sword": 4.2,
    "Katana": 4.4,
    "Greatsword": 5.2,
    "Hammer": 4.8,
    "Daggers": 3.2,
    "Shield": 4.2,
}


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Compila e valida animações R6 data-driven para Catalog RNG.")
    parser.add_argument("--build-all-melee", action="store_true", help="Gera todos os módulos melee R6 + 3 cenas de preview")
    parser.add_argument("--source-json", default=None, help="JSON headless exportado da Unreal Engine")
    parser.add_argument("--source-fbx", default=None, help="FBX Mixamo/Fab para retarget R6")
    parser.add_argument("--clip-id", default="custom_clip", help="Identificador do clipe único")
    parser.add_argument("--family", default="Sword", help="AnimFamily de destino")
    parser.add_argument("--duration", type=float, default=0.44, help="Duração base em segundos")
    parser.add_argument("--samples", type=int, default=13, help="Número de amostras no clipe compilado")
    parser.add_argument("--license", default="Catalog RNG Authorial FK (Blender-First)", help="Proveniência e licença")
    return parser.parse_args(argv)


# =============================================================================
# CONVENÇÕES MATEMÁTICAS R6 (Paridade exata Blender <-> GearAnimRegistry.luau)
# =============================================================================

def roblox_euler_matrix(pitch_x: float, roll_y: float, yaw_z: float) -> Matrix:
    """Mesma rotação de CFrame.fromEulerAnglesYXZ(-rad(pitchX), rad(yawZ), rad(rollY)) em Roblox."""
    rx = -math.radians(pitch_x)
    ry = math.radians(yaw_z)
    rz = math.radians(roll_y)
    # Ordem intrínseca Y -> X -> Z: M = R_y(ry) * R_x(rx) * R_z(rz)
    return (
        Matrix.Rotation(ry, 3, "Y")
        @ Matrix.Rotation(rx, 3, "X")
        @ Matrix.Rotation(rz, 3, "Z")
    )


def blender_pos_to_roblox(pos_b: tuple[float, float, float]) -> tuple[float, float, float]:
    """Converte deslocamento Blender (+X Esq, +Y Trás, +Z Cima) para Roblox (+X Dir, +Y Cima, +Z Trás)."""
    bx, by, bz = pos_b
    return (-bx, bz, by)


def roblox_pos_to_blender(pos_r: tuple[float, float, float]) -> Vector:
    rx, ry, rz = pos_r
    return Vector((-rx, rz, ry))


def wrap_deg(a: float) -> float:
    return ((a + 180.0) % 360.0) - 180.0


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_angle_deg(a: float, b: float, t: float, monotonic: bool = False) -> float:
    if monotonic:
        return a + (b - a) * t
    diff = wrap_deg(b - a)
    return a + diff * t


def lerp_vec3(a: tuple[float, float, float], b: tuple[float, float, float], t: float, spin_yaw: bool = False) -> tuple[float, float, float]:
    return (
        lerp_angle_deg(a[0], b[0], t, False),
        lerp_angle_deg(a[1], b[1], t, False),
        lerp_angle_deg(a[2], b[2], t, spin_yaw),
    )


def lerp_pos3(a: tuple[float, float, float], b: tuple[float, float, float], t: float) -> tuple[float, float, float]:
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))


def ease_val(t: float, kind: str) -> float:
    t = max(0.0, min(1.0, t))
    if kind == "snap":
        return 1.0 - (1.0 - t) ** 3
    if kind == "ease_in":
        return t * t * t
    if kind == "linear":
        return t
    return t * t * (3.0 - 2.0 * t)


# =============================================================================
# PASSE ANTI-CLIPPING LÂMINA x CORPO R6 (Cinemática Direta Exata em Espaço Roblox)
# =============================================================================

def point_in_obb(world_pt: Vector, box_cf: Matrix, box_pos: Vector, half_extents: Vector) -> float:
    """Retorna penetração positiva (>0) se o ponto estiver dentro do OBB, ou <= 0 se livre."""
    local = box_cf.transposed() @ (world_pt - box_pos)
    dx = half_extents.x - abs(local.x)
    dy = half_extents.y - abs(local.y)
    dz = half_extents.z - abs(local.z)
    if dx > 0.0 and dy > 0.0 and dz > 0.0:
        return min(dx, dy, dz)
    return -max(-dx, -dy, -dz, 0.0)


def eval_frame_penetration(frame: dict, blade_len: float, dual: bool = False) -> float:
    """Computa penetração máxima da lâmina contra Torso e Head R6 em coordenadas Roblox."""
    rx, ry, rz = frame["root"]
    root_pos = Vector((rx, ry, rz))
    m_torso = roblox_euler_matrix(*frame["torso"])
    m_head = roblox_euler_matrix(*frame["head"])
    m_rarm = roblox_euler_matrix(*frame["rArm"])
    m_larm = roblox_euler_matrix(*frame["lArm"])
    m_rwrist = roblox_euler_matrix(*frame["rWrist"])
    m_lwrist = roblox_euler_matrix(*frame["lWrist"])

    torso_pos = root_pos
    head_pos = torso_pos + (m_torso @ Vector((0.0, 1.5, 0.0)))
    head_rot = m_torso @ m_head

    torso_half = Vector((1.06, 1.06, 0.56))
    head_half = Vector((0.64, 0.64, 0.64))

    max_pen = 0.0

    # Arma Direita: ombro (+1.0, +0.5, 0) -> palma (+0.5, -1.5, 0) -> lâmina em -Z local
    r_shoulder = torso_pos + (m_torso @ Vector((1.0, 0.5, 0.0)))
    r_arm_rot = m_torso @ m_rarm
    r_grip_pos = r_shoulder + (r_arm_rot @ Vector((0.5, -1.5, 0.0)))
    r_grip_rot = r_arm_rot @ m_rwrist

    for s_idx in range(1, 9):
        dist = 0.65 + (blade_len - 0.65) * (s_idx / 8.0)
        pt = r_grip_pos + (r_grip_rot @ Vector((0.0, 0.0, -dist)))
        pen_t = point_in_obb(pt, m_torso, torso_pos, torso_half)
        pen_h = point_in_obb(pt, head_rot, head_pos, head_half)
        max_pen = max(max_pen, pen_t, pen_h)

    if dual:
        l_shoulder = torso_pos + (m_torso @ Vector((-1.0, 0.5, 0.0)))
        l_arm_rot = m_torso @ m_larm
        l_grip_pos = l_shoulder + (l_arm_rot @ Vector((-0.5, -1.5, 0.0)))
        l_grip_rot = l_arm_rot @ m_lwrist
        for s_idx in range(1, 9):
            dist = 0.65 + (blade_len - 0.65) * (s_idx / 8.0)
            pt = l_grip_pos + (l_grip_rot @ Vector((0.0, 0.0, -dist)))
            pen_t = point_in_obb(pt, m_torso, torso_pos, torso_half)
            pen_h = point_in_obb(pt, head_rot, head_pos, head_half)
            max_pen = max(max_pen, pen_t, pen_h)

    return max_pen


def run_blade_clearance_qa(frames: list[dict], family: str, clip_id: str) -> dict:
    """Mede e corrige frames onde a lâmina penetra Torso ou Head R6."""
    blade_len = BLADE_LENGTHS.get(family, 4.2)
    dual = family == "Daggers"

    before_count = 0
    max_pen_before = 0.0
    adjusted_indices = []

    for idx, fr in enumerate(frames):
        pen = eval_frame_penetration(fr, blade_len, dual)
        if pen > 0.02:
            before_count += 1
            max_pen_before = max(max_pen_before, pen)

            # Busca ajuste conservador abrindo ombro/pulso sem quebrar o arco
            orig_rarm = fr["rArm"]
            orig_rwrist = fr["rWrist"]
            orig_larm = fr["lArm"]
            orig_lwrist = fr["lWrist"]
            best_pen = pen
            best_state = (orig_rarm, orig_rwrist, orig_larm, orig_lwrist)

            for r_open in (6.0, 12.0, 18.0, 24.0, 30.0):
                for w_pitch in (0.0, -10.0, 12.0, -20.0):
                    for w_yaw in (0.0, -14.0, 14.0):
                        fr["rArm"] = (orig_rarm[0], orig_rarm[1] + r_open, orig_rarm[2])
                        fr["rWrist"] = (orig_rwrist[0] + w_pitch, orig_rwrist[1], orig_rwrist[2] + w_yaw)
                        if dual:
                            fr["lArm"] = (orig_larm[0], orig_larm[1] - r_open, orig_larm[2])
                            fr["lWrist"] = (orig_lwrist[0] + w_pitch, orig_lwrist[1], orig_lwrist[2] - w_yaw)
                        cur_pen = eval_frame_penetration(fr, blade_len, dual)
                        if cur_pen < best_pen:
                            best_pen = cur_pen
                            best_state = (fr["rArm"], fr["rWrist"], fr["lArm"], fr["lWrist"])
                        if cur_pen <= 0.0:
                            break
                    if best_pen <= 0.0:
                        break
                if best_pen <= 0.0:
                    break

            fr["rArm"], fr["rWrist"], fr["lArm"], fr["lWrist"] = best_state
            adjusted_indices.append(idx)

    after_count = 0
    max_pen_after = 0.0
    for fr in frames:
        pen = eval_frame_penetration(fr, blade_len, dual)
        if pen > 0.02:
            after_count += 1
            max_pen_after = max(max_pen_after, pen)

    return {
        "clip_id": clip_id,
        "family": family,
        "frame_count": len(frames),
        "blade_length_studs": blade_len,
        "blade_clip_frames_before": before_count,
        "blade_clip_frames_after": after_count,
        "max_penetration_before": round(max_pen_before, 4),
        "max_penetration_after": round(max_pen_after, 4),
        "adjusted_frame_indices": adjusted_indices,
    }


# =============================================================================
# GERADOR DE CURVAS MULTI-FRAME PARA AS 6 FAMÍLIAS MELEE R6
# =============================================================================

def pose_spec(
    root=(0.0, 0.0, 0.0),
    torso=(0.0, 0.0, 0.0),
    head=(0.0, 0.0, 0.0),
    rArm=(-24.0, 20.0, -10.0),
    lArm=(-16.0, -14.0, 10.0),
    rLeg=(5.0, 5.0, -4.0),
    lLeg=(-6.0, -5.0, 4.0),
    rWrist=(12.0, 0.0, 0.0),
    lWrist=(0.0, 0.0, 0.0),
):
    return {
        "root": root,
        "torso": torso,
        "head": head,
        "rArm": rArm,
        "lArm": lArm,
        "rLeg": rLeg,
        "lLeg": lLeg,
        "rWrist": rWrist,
        "lWrist": lWrist,
    }


def sample_keyframes(keyframes: list[tuple[float, dict, str]], num_samples: int, spin_yaw: bool = False) -> list[dict]:
    out = []
    for i in range(num_samples):
        t = i / max(1, num_samples - 1)
        if t <= keyframes[0][0]:
            p = keyframes[0][1]
            out.append({"t": round(t, 4), **{k: v for k, v in p.items()}})
            continue
        if t >= keyframes[-1][0]:
            p = keyframes[-1][1]
            out.append({"t": round(t, 4), **{k: v for k, v in p.items()}})
            continue
        for k_idx in range(len(keyframes) - 1):
            t0, p0, _ = keyframes[k_idx]
            t1, p1, ease_kind = keyframes[k_idx + 1]
            if t0 <= t <= t1:
                local_t = (t - t0) / max(1e-5, t1 - t0)
                a = ease_val(local_t, ease_kind)
                out.append({
                    "t": round(t, 4),
                    "root": lerp_pos3(p0["root"], p1["root"], a),
                    "torso": lerp_vec3(p0["torso"], p1["torso"], a, spin_yaw),
                    "head": lerp_vec3(p0["head"], p1["head"], a, False),
                    "rArm": lerp_vec3(p0["rArm"], p1["rArm"], a, False),
                    "lArm": lerp_vec3(p0["lArm"], p1["lArm"], a, False),
                    "rLeg": lerp_vec3(p0["rLeg"], p1["rLeg"], a, spin_yaw),
                    "lLeg": lerp_vec3(p0["lLeg"], p1["lLeg"], a, spin_yaw),
                    "rWrist": lerp_vec3(p0["rWrist"], p1["rWrist"], a, False),
                    "lWrist": lerp_vec3(p0["lWrist"], p1["lWrist"], a, False),
                })
                break
    return out


def make_clip(clip_id: str, family: str, duration: float, hit_frac: float, keyframes: list[tuple[float, dict, str]], num_samples: int = 12, allow_spin: bool = False, has_windup_sfx: bool = False) -> tuple[dict, dict]:
    frames = sample_keyframes(keyframes, num_samples, spin_yaw=allow_spin)
    qa = run_blade_clearance_qa(frames, family, clip_id)

    sfx_t = round(max(0.05, hit_frac - 0.14), 3)
    vfx_t = round(max(0.08, hit_frac - 0.06), 3)
    trail_off_t = round(min(0.92, hit_frac + 0.34), 3)

    cues = []
    if has_windup_sfx:
        cues.append({"T": 0.02, "Kind": "WindupSFX"})
    cues.append({"T": 0.04, "Kind": "TrailOn"})
    cues.append({"T": sfx_t, "Kind": "SwingSFX"})
    cues.append({"T": vfx_t, "Kind": "VFX"})
    cues.append({"T": trail_off_t, "Kind": "TrailOff"})
    cues.sort(key=lambda c: c["T"])

    clip_obj = {
        "Id": clip_id,
        "Duration": round(duration, 3),
        "HitTimeFrac": round(hit_frac, 3),
        "AllowSpin": allow_spin,
        "Cues": cues,
        "Frames": frames,
    }
    return clip_obj, qa


def build_melee_library() -> tuple[dict[str, list[dict]], list[dict]]:
    qa_list: list[dict] = []

    # 1) SWORD & KATANA
    sword_idle = pose_spec((0.0, 0.0, 0.0), (4, 0, 12), (-3, 0, -10), (-24, 20, -10), (-16, -14, 10), (5, 5, -4), (-6, -5, 4), (12, 0, 0))
    katana_idle = pose_spec((0.0, -0.02, 0.0), (5, 0, 18), (-4, 0, -16), (-28, 18, -14), (-22, -16, 12), (5, 5, -4), (-6, -5, 4), (10, 0, 0))

    sword_m1_1 = [
        (0.00, sword_idle, "smooth"),
        (0.14, pose_spec((0.0, -0.05, 0.07), (-6, 0, 32), (4, 0, -26), (-118, 52, -18), (-34, -20, 14), (-12, 5, -4), (14, -5, 4), (-16, 0, -14)), "smooth"),
        (0.28, pose_spec((0.0, -0.07, -0.06), (4, 0, 8), (-2, 0, -6), (-98, 18, 4), (-24, -20, 4), (4, 5, 0), (-4, -5, 0), (14, 0, 8)), "linear"),
        (0.42, pose_spec((0.0, -0.10, -0.22), (14, 0, -36), (-8, 0, 32), (-76, -18, 28), (-12, -20, 10), (16, 5, 4), (-18, -5, -4), (36, 0, 22)), "snap"),
        (0.68, pose_spec((0.0, -0.09, -0.24), (16, 0, -40), (-9, 0, 34), (-70, -16, 32), (-10, -22, 12), (16, 5, 4), (-18, -5, -4), (40, 0, 24)), "smooth"),
        (1.00, sword_idle, "smooth"),
    ]
    sword_m1_2 = [
        (0.00, pose_spec((0.0, -0.08, -0.16), (12, 0, -34), (-6, 0, 28), (-78, -16, 26), (-12, -20, 10), (12, 5, 4), (-14, -5, -4), (24, 0, 18)), "smooth"),
        (0.16, pose_spec((0.0, -0.06, 0.04), (10, 0, -40), (-4, 0, 34), (-84, -22, 34), (14, -20, -10), (10, 5, 4), (-12, -5, -4), (-18, 0, 24)), "smooth"),
        (0.40, pose_spec((0.0, -0.10, -0.24), (14, 0, 36), (-8, 0, -32), (-86, 68, -24), (-34, -22, 16), (-14, 5, -4), (16, -5, 4), (34, 0, -24)), "snap"),
        (0.68, pose_spec((0.0, -0.09, -0.26), (16, 0, 40), (-9, 0, -34), (-80, 74, -28), (-36, -24, 18), (-14, 5, -4), (16, -5, 4), (38, 0, -26)), "smooth"),
        (1.00, sword_idle, "smooth"),
    ]
    sword_m1_3 = [
        (0.00, sword_idle, "smooth"),
        (0.18, pose_spec((0.0, -0.14, 0.08), (16, 0, 28), (-8, 0, -24), (-26, 46, -14), (-26, -18, 12), (-16, 5, -4), (18, -5, 4), (-12, 0, 0)), "smooth"),
        (0.42, pose_spec((0.0, 0.04, -0.26), (-6, 0, -26), (4, 0, 22), (-142, -16, 22), (20, -20, -12), (14, 5, 4), (-16, -5, -4), (32, 0, 0)), "snap"),
        (0.68, pose_spec((0.0, 0.05, -0.26), (-8, 0, -28), (5, 0, 24), (-148, -12, 24), (24, -22, -14), (14, 5, 4), (-16, -5, -4), (34, 0, 0)), "smooth"),
        (1.00, sword_idle, "smooth"),
    ]
    sword_m1_4_spin = [
        (0.00, sword_idle, "smooth"),
        (0.14, pose_spec((0.0, -0.10, -0.10), (14, 6, -35), (-6, 0, 10), (-88, 44, -18), (18, -28, 12), (14, 6, -35), (-16, -6, -35), (34, 0, -18)), "smooth"),
        (0.50, pose_spec((0.0, -0.12, -0.26), (14, 6, 150), (-6, 0, -28), (-88, 48, -18), (18, -28, 12), (14, 6, 150), (-16, -6, 150), (42, 0, -18)), "linear"),
        (0.76, pose_spec((0.0, -0.10, -0.24), (14, 6, 340), (-6, 0, -14), (-88, 44, -18), (18, -28, 12), (14, 6, 340), (-16, -6, 340), (36, 0, -18)), "snap"),
        (1.00, pose_spec((0.0, 0.0, 0.0), (4, 0, 372), (-3, 0, -10), (-24, 20, -10), (-16, -14, 10), (5, 5, 356), (-6, -5, 364), (12, 0, 0)), "smooth"),
    ]
    sword_m2 = [
        (0.00, sword_idle, "smooth"),
        (0.28, pose_spec((0.0, 0.08, 0.12), (-14, 0, 22), (10, 0, -18), (-166, 20, -8), (-68, -22, 18), (-16, 5, -4), (20, -5, 4), (-18, 0, 0)), "smooth"),
        (0.50, pose_spec((0.0, -0.24, -0.34), (28, 0, -24), (-14, 0, 20), (-36, 10, 18), (32, -24, -14), (26, 6, 6), (-28, -6, -6), (56, 0, 0)), "snap"),
        (0.74, pose_spec((0.0, -0.24, -0.34), (28, 0, -24), (-14, 0, 20), (-36, 12, 18), (32, -24, -14), (26, 6, 6), (-28, -6, -6), (56, 0, 0)), "smooth"),
        (1.00, sword_idle, "smooth"),
    ]
    katana_m1_1 = [
        (0.00, katana_idle, "smooth"),
        (0.14, pose_spec((0.0, -0.08, 0.08), (12, 0, 38), (-6, 0, -32), (-34, 48, -24), (-44, -22, 18), (-14, 5, -4), (16, -5, 4), (-18, 0, -12)), "smooth"),
        (0.38, pose_spec((0.0, -0.10, -0.28), (16, 0, -40), (-8, 0, 34), (-86, -14, 30), (20, -22, -10), (16, 5, 4), (-18, -5, -4), (42, 0, 20)), "snap"),
        (0.68, pose_spec((0.0, -0.10, -0.28), (18, 0, -42), (-9, 0, 36), (-82, -10, 32), (22, -22, -10), (16, 5, 4), (-18, -5, -4), (44, 0, 22)), "smooth"),
        (1.00, katana_idle, "smooth"),
    ]

    # 2) GREATSWORD & HAMMER (apoio esquerdo controlado para R6 sem descolar ombro)
    heavy_idle = pose_spec((0.0, 0.0, 0.0), (3, 0, 22), (-2, 0, -20), (-136, 24, -14), (-26, -14, 14), (5, 5, -4), (-6, -5, 4), (-14, 0, -8))
    heavy_m1_1 = [
        (0.00, heavy_idle, "smooth"),
        (0.24, pose_spec((0.0, 0.02, 0.12), (-10, 0, 38), (6, 0, -32), (-126, 52, -18), (-82, -28, 22), (-14, 5, -4), (16, -5, 4), (-18, 0, -12)), "smooth"),
        (0.48, pose_spec((0.0, -0.14, -0.28), (18, 0, -34), (-10, 0, 30), (-74, -8, 26), (-76, 24, -20), (18, 6, 4), (-20, -6, -4), (42, 0, 18)), "snap"),
        (0.74, pose_spec((0.0, -0.14, -0.28), (20, 0, -36), (-11, 0, 32), (-70, -6, 28), (-74, 24, -20), (18, 6, 4), (-20, -6, -4), (44, 0, 18)), "smooth"),
        (1.00, heavy_idle, "smooth"),
    ]
    heavy_m1_2 = [
        (0.00, pose_spec((0.0, -0.10, -0.20), (14, 0, -34), (-6, 0, 30), (-78, -6, 28), (-76, 24, -20), (14, 5, 4), (-16, -5, -4), (24, 0, 16)), "smooth"),
        (0.22, pose_spec((0.0, -0.08, 0.06), (12, 0, -40), (-6, 0, 34), (-86, -16, 34), (-62, 28, -18), (12, 5, 4), (-14, -5, -4), (-16, 0, 22)), "smooth"),
        (0.48, pose_spec((0.0, -0.12, -0.28), (18, 0, 38), (-10, 0, -34), (-86, 66, -24), (-78, -22, 18), (-14, 5, -4), (16, -5, 4), (40, 0, -22)), "snap"),
        (0.74, pose_spec((0.0, -0.12, -0.28), (20, 0, 40), (-11, 0, -36), (-82, 70, -26), (-78, -24, 18), (-14, 5, -4), (16, -5, 4), (42, 0, -24)), "smooth"),
        (1.00, heavy_idle, "smooth"),
    ]
    heavy_m1_3 = [
        (0.00, heavy_idle, "smooth"),
        (0.24, pose_spec((0.0, -0.16, 0.10), (18, 0, 28), (-10, 0, -24), (-28, 46, -14), (-54, -22, 18), (-18, 5, -4), (20, -5, 4), (-14, 0, 0)), "smooth"),
        (0.48, pose_spec((0.0, 0.06, -0.28), (-8, 0, -26), (6, 0, 22), (-144, -10, 22), (-84, 18, -16), (16, 5, 4), (-18, -5, -4), (36, 0, 0)), "snap"),
        (0.74, pose_spec((0.0, 0.06, -0.28), (-10, 0, -28), (6, 0, 24), (-148, -8, 24), (-84, 18, -16), (16, 5, 4), (-18, -5, -4), (38, 0, 0)), "smooth"),
        (1.00, heavy_idle, "smooth"),
    ]
    heavy_cleave = [
        (0.00, heavy_idle, "smooth"),
        (0.28, pose_spec((0.0, 0.10, 0.14), (-16, 0, 16), (10, 0, -14), (-168, 22, -10), (-144, -22, 12), (-16, 5, -4), (20, -5, 4), (-18, 0, 0)), "smooth"),
        (0.50, pose_spec((0.0, -0.22, -0.34), (28, 0, -22), (-14, 0, 18), (-38, 12, 16), (-44, 18, -16), (26, 6, 4), (-28, -6, -4), (54, 0, 0)), "snap"),
        (0.76, pose_spec((0.0, -0.22, -0.34), (28, 0, -22), (-14, 0, 18), (-38, 14, 16), (-44, 18, -16), (26, 6, 4), (-28, -6, -4), (56, 0, 0)), "smooth"),
        (1.00, heavy_idle, "smooth"),
    ]

    # 3) DAGGERS (Dual-Wield)
    dag_idle = pose_spec((0.0, 0.0, 0.0), (8, 0, 12), (-5, 0, -10), (-34, 22, -16), (-34, -22, 16), (5, 5, -4), (-6, -5, 4), (12, 0, 0), (12, 0, 0))
    dag_m1_1 = [
        (0.00, dag_idle, "smooth"),
        (0.18, pose_spec((0.0, 0.0, 0.02), (8, 0, 30), (-4, 0, -26), (-78, 56, -16), (-32, -24, 16), (-12, 5, -4), (14, -5, 4), (-12, 0, 0)), "smooth"),
        (0.42, pose_spec((0.0, -0.08, -0.20), (14, 0, -32), (-8, 0, 28), (-92, -16, 28), (20, -22, -10), (14, 5, 4), (-16, -5, -4), (38, 0, 0)), "snap"),
        (0.70, pose_spec((0.0, -0.08, -0.20), (16, 0, -34), (-8, 0, 30), (-88, -14, 30), (22, -22, -10), (14, 5, 4), (-16, -5, -4), (40, 0, 0)), "smooth"),
        (1.00, dag_idle, "smooth"),
    ]
    dag_m1_2 = [
        (0.00, dag_idle, "smooth"),
        (0.18, pose_spec((0.0, 0.0, 0.02), (8, 0, -30), (-4, 0, 26), (-32, 24, -16), (-78, -56, 16), (12, 5, 4), (-14, -5, -4), (0, 0, 0), (-12, 0, 0)), "smooth"),
        (0.42, pose_spec((0.0, -0.08, -0.20), (14, 0, 32), (-8, 0, -28), (20, 22, 10), (-92, 16, -28), (-14, 5, -4), (16, -5, 4), (0, 0, 0), (38, 0, 0)), "snap"),
        (0.70, pose_spec((0.0, -0.08, -0.20), (16, 0, 34), (-8, 0, -30), (22, 22, 10), (-88, 14, -30), (-14, 5, -4), (16, -5, 4), (0, 0, 0), (40, 0, 0)), "smooth"),
        (1.00, dag_idle, "smooth"),
    ]
    dag_m1_3 = [
        (0.00, dag_idle, "smooth"),
        (0.20, pose_spec((0.0, -0.10, 0.08), (12, 0, 0), (-6, 0, 0), (-62, 68, -24), (-62, -68, 24), (-14, 6, -4), (16, -6, 4), (-12, 0, 0), (-12, 0, 0)), "smooth"),
        (0.44, pose_spec((0.0, -0.10, -0.28), (18, 0, 0), (-10, 0, 0), (-92, -16, 26), (-92, 16, -26), (18, 6, 4), (-20, -6, -4), (48, 0, 0), (48, 0, 0)), "snap"),
        (0.72, pose_spec((0.0, -0.10, -0.28), (18, 0, 0), (-10, 0, 0), (-90, -14, 28), (-90, 14, -28), (18, 6, 4), (-20, -6, -4), (48, 0, 0), (48, 0, 0)), "smooth"),
        (1.00, dag_idle, "smooth"),
    ]
    dag_m1_4_spin = [
        (0.00, dag_idle, "smooth"),
        (0.14, pose_spec((0.0, -0.10, -0.10), (16, 4, -45), (-8, 0, 12), (-88, 36, -18), (-88, -36, 18), (14, 6, -45), (-16, -6, -45), (38, 0, 0), (38, 0, 0)), "smooth"),
        (0.50, pose_spec((0.0, -0.12, -0.24), (16, 4, 150), (-8, 0, -28), (-88, 38, -18), (-88, -38, 18), (14, 6, 150), (-16, -6, 150), (42, 0, 0), (42, 0, 0)), "linear"),
        (0.76, pose_spec((0.0, -0.10, -0.22), (16, 4, 340), (-8, 0, -12), (-88, 36, -18), (-88, -36, 18), (14, 6, 340), (-16, -6, 340), (38, 0, 0), (38, 0, 0)), "snap"),
        (1.00, pose_spec((0.0, 0.0, 0.0), (8, 0, 372), (-5, 0, -10), (-34, 22, -16), (-34, -22, 16), (5, 5, 356), (-6, -5, 364), (12, 0, 0), (12, 0, 0)), "smooth"),
    ]

    # 4) SHIELD (Korblox Sword & Shield)
    shield_idle = pose_spec((0.0, 0.0, 0.0), (4, 0, -14), (-3, 0, 12), (-28, 16, -8), (-52, 18, 22), (5, 5, -4), (-6, -5, 4), (8, 0, 0))
    shield_bash_3 = [
        (0.00, shield_idle, "smooth"),
        (0.22, pose_spec((0.0, -0.06, 0.10), (8, 0, -34), (-4, 0, 28), (24, 28, -14), (-72, -36, 22), (-14, 6, -4), (16, -6, 4)), "smooth"),
        (0.44, pose_spec((0.0, -0.12, -0.34), (20, 0, 38), (-10, 0, -34), (32, 26, -12), (-104, 26, -18), (-16, 6, -4), (22, -6, 4), (0, 0, 0), (0, -18, 0)), "snap"),
        (0.72, pose_spec((0.0, -0.12, -0.34), (20, 0, 38), (-10, 0, -34), (32, 26, -12), (-104, 26, -18), (-16, 6, -4), (22, -6, 4), (0, 0, 0), (0, -18, 0)), "smooth"),
        (1.00, shield_idle, "smooth"),
    ]

    sword_clips: list[dict] = []
    heavy_clips: list[dict] = []
    dag_shield_clips: list[dict] = []

    specs = [
        # SwordClips (Sword + Katana)
        (sword_clips, "Sword_M1_1", "Sword", 0.40, 0.40, sword_m1_1, 12, False, False),
        (sword_clips, "Sword_M1_2", "Sword", 0.40, 0.38, sword_m1_2, 12, False, False),
        (sword_clips, "Sword_M1_3", "Sword", 0.40, 0.40, sword_m1_3, 12, False, False),
        (sword_clips, "Sword_M1_4", "Sword", 0.46, 0.50, sword_m1_4_spin, 16, True, False),
        (sword_clips, "Sword_M2", "Sword", 0.52, 0.48, sword_m2, 13, False, True),
        (sword_clips, "Katana_M1_1", "Katana", 0.38, 0.36, katana_m1_1, 12, False, False),
        (sword_clips, "Katana_M1_2", "Katana", 0.38, 0.38, sword_m1_2, 12, False, False),
        (sword_clips, "Katana_M1_3", "Katana", 0.38, 0.40, sword_m1_3, 12, False, False),
        (sword_clips, "Katana_M1_4", "Katana", 0.44, 0.50, sword_m1_4_spin, 16, True, False),
        (sword_clips, "Katana_M2", "Katana", 0.50, 0.48, sword_m2, 13, False, True),
        # HeavyClips (Greatsword + Hammer)
        (heavy_clips, "Heavy_M1_1", "Greatsword", 0.46, 0.46, heavy_m1_1, 12, False, True),
        (heavy_clips, "Heavy_M1_2", "Greatsword", 0.46, 0.46, heavy_m1_2, 12, False, True),
        (heavy_clips, "Heavy_M1_3", "Greatsword", 0.46, 0.46, heavy_m1_3, 12, False, True),
        (heavy_clips, "Heavy_M1_4", "Greatsword", 0.52, 0.48, heavy_cleave, 13, False, True),
        (heavy_clips, "Heavy_M2", "Hammer", 0.56, 0.48, heavy_cleave, 13, False, True),
        # DaggersAndShieldClips
        (dag_shield_clips, "Daggers_M1_1", "Daggers", 0.34, 0.40, dag_m1_1, 10, False, False),
        (dag_shield_clips, "Daggers_M1_2", "Daggers", 0.34, 0.40, dag_m1_2, 10, False, False),
        (dag_shield_clips, "Daggers_M1_3", "Daggers", 0.34, 0.42, dag_m1_3, 11, False, False),
        (dag_shield_clips, "Daggers_M1_4", "Daggers", 0.40, 0.50, dag_m1_4_spin, 15, True, False),
        (dag_shield_clips, "Daggers_M2", "Daggers", 0.48, 0.46, sword_m2, 12, False, True),
        (dag_shield_clips, "Shield_M1_1", "Shield", 0.40, 0.40, sword_m1_1, 12, False, False),
        (dag_shield_clips, "Shield_M1_2", "Shield", 0.40, 0.38, sword_m1_2, 12, False, False),
        (dag_shield_clips, "Shield_M1_3", "Shield", 0.42, 0.42, shield_bash_3, 12, False, True),
        (dag_shield_clips, "Shield_M1_4", "Shield", 0.46, 0.50, sword_m1_4_spin, 16, True, False),
        (dag_shield_clips, "Shield_M2", "Shield", 0.52, 0.46, shield_bash_3, 13, False, True),
    ]

    for bucket, cid, fam, dur, hfrac, kfs, ns, spin, wind in specs:
        c, qa = make_clip(cid, fam, dur, hfrac, kfs, ns, spin, wind)
        bucket.append(c)
        qa_list.append(qa)

    return {
        "SwordClips": sword_clips,
        "HeavyClips": heavy_clips,
        "DaggersAndShieldClips": dag_shield_clips,
    }, qa_list


# =============================================================================
# EMISSÃO DE MÓDULOS LUAU COMPACTOS (--!strict)
# =============================================================================

def fmt_f(v: float) -> str:
    r = round(v, 3)
    if abs(r) < 1e-4:
        return "0"
    if abs(r - round(r)) < 1e-4:
        return str(int(round(r)))
    return f"{r:.3f}".rstrip("0").rstrip(".")


def write_luau_clip_module(module_name: str, clips: list[dict], out_path: str):
    lines = [
        "--!strict",
        f"-- {module_name}.luau",
        "-- Clipes R6 data-driven compilados via assets/scripts/compile_r6_anim_clip.py (Preview Gate + Clearance QA).",
        "",
        'local ClipTypes = require(script.Parent:WaitForChild("ClipTypes"))',
        "",
        f"local {module_name}: {{ [string]: ClipTypes.ClipSpec }} = {{",
    ]

    for c in clips:
        lines.append(f'\t["{c["Id"]}"] = {{')
        lines.append(f'\t\tId = "{c["Id"]}",')
        lines.append(f'\t\tDuration = {fmt_f(c["Duration"])},')
        lines.append(f'\t\tHitTimeFrac = {fmt_f(c["HitTimeFrac"])},')
        lines.append(f'\t\tAllowSpin = {"true" if c["AllowSpin"] else "false"},')
        lines.append("\t\tCues = {")
        for cue in c["Cues"]:
            lines.append(f'\t\t\t{{ T = {fmt_f(cue["T"])}, Kind = "{cue["Kind"]}" }},')
        lines.append("\t\t},")
        lines.append("\t\tFrames = {")
        for fr in c["Frames"]:
            vals = [fr["t"]]
            for k in ("root", "torso", "head", "rArm", "lArm", "rLeg", "lLeg", "rWrist", "lWrist"):
                vals.extend(fr[k])
            row = ", ".join(fmt_f(v) for v in vals)
            lines.append(f"\t\t\t{{ {row} }},")
        lines.append("\t\t},")
        lines.append("\t},")

    lines.append("}")
    lines.append("")
    lines.append(f"return {module_name}")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fp:
        fp.write("\n".join(lines) + "\n")


# =============================================================================
# CONSTRUÇÃO DE CENAS .BLEND R6 PARA PREVIEW GATE (Blender-First)
# =============================================================================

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


def create_box_mesh(name: str, size: tuple[float, float, float], center: tuple[float, float, float], mat, bevel: float = 0.03):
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


def add_weapon_mesh(bm, blade_len: float):
    # Cabo + guarda + lâmina apontando em +Z antes da rotação de grip (-90 X -> -Y frente)
    def add_box(c, s, idx):
        res = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((s[0], s[1], s[2], 1.0)))
        vs = set(res["verts"])
        for f in bm.faces:
            if all(v in vs for v in f.verts):
                f.material_index = idx

    add_box((0, 0, -0.05), (0.18, 0.18, 0.90), 0)
    add_box((0, 0, 0.44), (0.28, 0.78, 0.16), 1)
    scale_w = 1.45 if blade_len >= 5.0 else (0.78 if blade_len <= 3.3 else 1.0)
    add_box((0, 0, 0.45 + blade_len * 0.5), (0.10 * scale_w, 0.28 * scale_w, blade_len), 2)


def create_weapon_obj(name: str, blade_len: float, mats: dict, loc: tuple[float, float, float]):
    bm = bmesh.new()
    add_weapon_mesh(bm, blade_len)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    apply_box_uvs(bm, 0.45)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mats["grip"])
    obj.data.materials.append(mats["gold"])
    obj.data.materials.append(mats["blade"])
    obj.location = Vector(loc)
    obj.rotation_euler = Euler((math.radians(90.0), 0.0, 0.0), "XYZ")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def build_r6_armature_with_wrists():
    arm_data = bpy.data.armatures.new("R6_Rig_Data")
    arm_obj = bpy.data.objects.new("R6_Rig", arm_data)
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
        b.align_roll(Vector(roll_align))
        return b

    root = add_bone("HumanoidRootPart", (0, 0, 0.0), (0, 0, 1.0))
    torso = add_bone("Torso", (0, 0, 2.0), (0, 0, 4.0), parent=root)
    add_bone("Head", (0, 0, 4.0), (0, 0, 5.0), parent=torso)
    arm_r = add_bone("RightArm", (-1.25, 0, 3.75), (-1.25, 0, 2.05), parent=torso)
    arm_l = add_bone("LeftArm", (1.25, 0, 3.75), (1.25, 0, 2.05), parent=torso)
    add_bone("RightLeg", (-0.5, 0, 2.0), (-0.5, 0, 0.0), parent=root)
    add_bone("LeftLeg", (0.5, 0, 2.0), (0.5, 0, 0.0), parent=root)
    add_bone("RightGearGrip", (-1.5, 0, 2.05), (-1.5, -1.0, 2.05), parent=arm_r, roll_align=(0, 0, 1))
    add_bone("LeftGearGrip", (1.5, 0, 2.05), (1.5, -1.0, 2.05), parent=arm_l, roll_align=(0, 0, 1))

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


def build_preview_blend(scene_name: str, clips_list: list[dict], blade_len: float, dual: bool, proj_root: str):
    clear_scene()
    mats = {
        "r6_skin": make_mat("Dummy_LightGray", (0.72, 0.74, 0.78, 1.0), metallic=0.0, roughness=0.65),
        "r6_face": make_mat("Dummy_Face", (0.12, 0.13, 0.16, 1.0), metallic=0.0, roughness=0.50),
        "r6_torso": make_mat("Dummy_MidGray", (0.38, 0.40, 0.45, 1.0), metallic=0.0, roughness=0.65),
        "r6_legs": make_mat("Dummy_DarkGray", (0.26, 0.28, 0.32, 1.0), metallic=0.0, roughness=0.68),
        "grip": make_mat("Weapon_Grip", (0.22, 0.25, 0.32, 1.0), metallic=0.15, roughness=0.68),
        "gold": make_mat("Weapon_Guard", (0.92, 0.72, 0.16, 1.0), metallic=0.82, roughness=0.28),
        "blade": make_mat("Weapon_Blade", (0.80, 0.86, 0.94, 1.0), metallic=0.88, roughness=0.20),
    }

    arm = build_r6_armature_with_wrists()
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

    r_wep = create_weapon_obj("Gear_Preview_R", blade_len, mats, (-1.5, 0.0, 2.05))
    parent_to_bone(r_wep, arm, "RightGearGrip")
    if dual:
        l_wep = create_weapon_obj("Gear_Preview_L", blade_len, mats, (1.5, 0.0, 2.05))
        parent_to_bone(l_wep, arm, "LeftGearGrip")

    arm.animation_data_create()
    act = bpy.data.actions.new(name=f"{scene_name}_Showcase")
    act.use_fake_user = True
    arm.animation_data.action = act

    pb = arm.pose.bones
    prev_quats: dict[str, Quaternion] = {}
    cur_f = 1

    for c in clips_list:
        for fr in c["Frames"]:
            rx, ry, rz = fr["root"]
            # Roblox (+X Dir, +Y Cima, +Z Trás) -> Blender bone HumanoidRootPart (eixo Y = +Z world)
            pb["HumanoidRootPart"].location = Vector((-rx, ry, rz))
            pb["HumanoidRootPart"].keyframe_insert(data_path="location", frame=cur_f)
            set_bone_quat_continuous(pb, "HumanoidRootPart", Quaternion((1, 0, 0, 0)), prev_quats, cur_f)

            for bname, key in (
                ("Torso", "torso"),
                ("Head", "head"),
                ("RightArm", "rArm"),
                ("LeftArm", "lArm"),
                ("RightLeg", "rLeg"),
                ("LeftLeg", "lLeg"),
                ("RightGearGrip", "rWrist"),
                ("LeftGearGrip", "lWrist"),
            ):
                r = fr[key]
                q = world_rot_to_bone_quat(pb[bname], r[0], r[1], r[2])
                set_bone_quat_continuous(pb, bname, q, prev_quats, cur_f)
            cur_f += 1

    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = max(2, cur_f - 1)
    bpy.context.scene.render.fps = 30

    out_dir = os.path.join(proj_root, "assets", "blend", "animations")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(out_dir, f"{scene_name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[compile_r6_anim_clip] Saved blend: {blend_path} ({cur_f - 1} frames)")


# =============================================================================
# INGESTÃO OPCIONAL DE JSON UNREAL HEADLESS / FBX MIXAMO-FAB
# =============================================================================

def quat_to_y_and_fwd(q_xyzw: list[float]) -> tuple[Vector, Vector]:
    q = Quaternion((q_xyzw[3], q_xyzw[0], q_xyzw[1], q_xyzw[2]))
    m = q.to_matrix()
    return m @ Vector((0, 0, 1)), m @ Vector((1, 0, 0))


def convert_unreal_json_to_r6(json_path: str, clip_id: str, family: str, duration: float, num_samples: int, license_note: str) -> tuple[dict, list[dict]]:
    """Converte saída JSON do export_clip.py da Unreal (world px,py,pz,qx,qy,qz,qw) para R6."""
    with open(json_path, "r", encoding="utf-8") as fp:
        raw = json.load(fp)
    src_frames = raw.get("frames", [])
    if not src_frames:
        raise RuntimeError(f"JSON sem frames: {json_path}")

    def ue_pos_to_roblox(p: list[float]) -> Vector:
        # UE (+X frente, +Y direita, +Z cima) -> Roblox (+X dir, +Y cima, -Z frente) em studs (~0.036)
        return Vector((p[1] * 0.036, p[2] * 0.036, -p[0] * 0.036))

    def mat_to_roblox_euler(y_dir: Vector, fwd_dir: Vector) -> tuple[float, float, float]:
        y = y_dir.normalized()
        fwd = fwd_dir.normalized()
        z_axis = -fwd  # +Z é trás em Roblox
        x_axis = y.cross(z_axis).normalized()
        if x_axis.length < 1e-4:
            x_axis = Vector((1, 0, 0))
        z_axis = x_axis.cross(y).normalized()
        m = Matrix((x_axis, y, z_axis)).transposed()
        e = m.to_euler("YXZ")
        return (round(math.degrees(-e.x), 2), round(math.degrees(e.z), 2), round(math.degrees(e.y), 2))

    r6_frames = []
    pelvis0 = ue_pos_to_roblox(src_frames[0]["world"]["pelvis"][:3])
    indices = [int(round(i * (len(src_frames) - 1) / max(1, num_samples - 1))) for i in range(num_samples)]

    for i, s_idx in enumerate(indices):
        w = src_frames[s_idx]["world"]
        p_pelvis = ue_pos_to_roblox(w["pelvis"][:3])
        p_neck = ue_pos_to_roblox(w["neck_01"][:3])
        p_head = ue_pos_to_roblox(w["head"][:3])
        p_rsh = ue_pos_to_roblox(w["upperarm_r"][:3])
        p_lsh = ue_pos_to_roblox(w["upperarm_l"][:3])
        p_rhand = ue_pos_to_roblox(w["hand_r"][:3])
        p_lhand = ue_pos_to_roblox(w["hand_l"][:3])
        p_rhip = ue_pos_to_roblox(w["thigh_r"][:3])
        p_rfoot = ue_pos_to_roblox(w["foot_r"][:3])
        p_lhip = ue_pos_to_roblox(w["thigh_l"][:3])
        p_lfoot = ue_pos_to_roblox(w["foot_l"][:3])

        up_torso = (p_neck - p_pelvis).normalized()
        right_vec = (p_rsh - p_lsh).normalized()
        fwd_torso = right_vec.cross(up_torso).normalized()

        # Pulso virtual RightGearGrip usando direção hand_r -> middle_01_r quando disponível
        rwrist_euler = (12.0, 0.0, 0.0)
        if "middle_01_r" in w:
            p_rmid = ue_pos_to_roblox(w["middle_01_r"][:3])
            arm_dir = (p_rhand - p_rsh).normalized()
            hand_dir = (p_rmid - p_rhand).normalized()
            if hand_dir.length > 0.1 and arm_dir.length > 0.1:
                pitch_delta = math.degrees(math.asin(max(-0.9, min(0.9, arm_dir.dot(hand_dir)))))
                rwrist_euler = (round(12.0 + pitch_delta * 0.5, 2), 0.0, 0.0)

        r6_frames.append({
            "t": round(i / max(1, num_samples - 1), 4),
            "root": (0.0, round(max(-0.4, min(0.6, p_pelvis.y - pelvis0.y)), 3), 0.0),
            "torso": mat_to_roblox_euler(up_torso, fwd_torso),
            "head": mat_to_roblox_euler((p_head - p_neck) + Vector((0, 0.3, 0)), fwd_torso),
            "rArm": mat_to_roblox_euler(p_rsh - p_rhand, fwd_torso),
            "lArm": mat_to_roblox_euler(p_lsh - p_lhand, fwd_torso),
            "rLeg": mat_to_roblox_euler(p_rhip - p_rfoot, fwd_torso),
            "lLeg": mat_to_roblox_euler(p_lhip - p_lfoot, fwd_torso),
            "rWrist": rwrist_euler,
            "lWrist": (0.0, 0.0, 0.0),
        })

    qa = run_blade_clearance_qa(r6_frames, family, clip_id)
    qa["provenance"] = {"source": os.path.basename(json_path), "license": license_note}
    clip = {
        "Id": clip_id,
        "Duration": duration,
        "HitTimeFrac": 0.42,
        "AllowSpin": False,
        "Cues": [
            {"T": 0.04, "Kind": "TrailOn"},
            {"T": 0.28, "Kind": "SwingSFX"},
            {"T": 0.36, "Kind": "VFX"},
            {"T": 0.76, "Kind": "TrailOff"},
        ],
        "Frames": r6_frames,
    }
    return clip, [qa]


def convert_fbx_to_r6(fbx_path: str, clip_id: str, family: str, duration: float, num_samples: int, license_note: str) -> tuple[dict, list[dict]]:
    """Ingere FBX Mixamo/Fab no Blender e converte por retarget vetorial para R6 + RightGearGrip + Clearance QA."""
    clear_scene()
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    src_arm = next((o for o in bpy.context.scene.objects if o.type == "ARMATURE"), None)
    if src_arm is None:
        raise RuntimeError(f"Nenhuma Armature encontrada em {fbx_path}")

    f_start, f_end = 1, 60
    if src_arm.animation_data and src_arm.animation_data.action:
        fr = src_arm.animation_data.action.frame_range
        f_start = max(1, int(round(fr[0])))
        f_end = max(f_start + 1, int(round(fr[1])))

    mpb = src_arm.pose.bones

    def find_b(names: tuple[str, ...]):
        for b in mpb:
            bl = b.name.lower()
            for cand in names:
                if bl == cand or bl.endswith(":" + cand) or bl.endswith(cand):
                    return b
        return None

    b_hips = find_b(("hips", "pelvis"))
    b_neck = find_b(("neck", "neck_01", "spine2", "spine_03", "spine1"))
    b_head = find_b(("head",))
    b_rsh = find_b(("rightarm", "upperarm_r"))
    b_lsh = find_b(("leftarm", "upperarm_l"))
    b_rhand = find_b(("righthand", "hand_r"))
    b_lhand = find_b(("lefthand", "hand_l"))
    b_rleg = find_b(("rightupleg", "thigh_r"))
    b_rfoot = find_b(("rightfoot", "foot_r"))
    b_lleg = find_b(("leftupleg", "thigh_l"))
    b_lfoot = find_b(("leftfoot", "foot_l"))
    if not all((b_hips, b_neck, b_head, b_rsh, b_lsh, b_rhand, b_lhand, b_rleg, b_rfoot, b_lleg, b_lfoot)):
        raise RuntimeError(f"Ossos humanos essenciais ausentes no FBX: {fbx_path}")

    def wp_roblox(pb_item, tail: bool = False) -> Vector:
        pt = src_arm.matrix_world @ (pb_item.tail if tail else pb_item.head)
        # Blender (+X Esq, +Y Trás, +Z Cima) -> Roblox (+X Dir, +Y Cima, +Z Trás)
        return Vector((-pt.x, pt.z, pt.y))

    def mat_to_roblox_euler(y_dir: Vector, fwd_dir: Vector) -> tuple[float, float, float]:
        y = y_dir.normalized()
        z_axis = -fwd_dir.normalized()
        x_axis = y.cross(z_axis).normalized()
        if x_axis.length < 1e-4:
            x_axis = Vector((1, 0, 0))
        z_axis = x_axis.cross(y).normalized()
        m = Matrix((x_axis, y, z_axis)).transposed()
        e = m.to_euler("YXZ")
        return (round(math.degrees(-e.x), 2), round(math.degrees(e.z), 2), round(math.degrees(e.y), 2))

    bpy.context.scene.frame_set(f_start)
    bpy.context.view_layer.update()
    hips_y0 = wp_roblox(b_hips).y
    leg_len = max(0.2, (wp_roblox(b_rleg) - wp_roblox(b_rfoot)).length)
    scale_to_r6 = 2.0 / leg_len

    r6_frames = []
    for i in range(num_samples):
        f = int(round(f_start + (f_end - f_start) * (i / max(1, num_samples - 1))))
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()

        p_hips = wp_roblox(b_hips)
        p_neck = wp_roblox(b_neck)
        p_head_t = wp_roblox(b_head, tail=True)
        p_rsh = wp_roblox(b_rsh)
        p_lsh = wp_roblox(b_lsh)
        p_rhand = wp_roblox(b_rhand)
        p_lhand = wp_roblox(b_lhand)
        p_rhip = wp_roblox(b_rleg)
        p_rfoot = wp_roblox(b_rfoot)
        p_lhip = wp_roblox(b_lleg)
        p_lfoot = wp_roblox(b_lfoot)

        up_torso = (p_neck - p_hips).normalized()
        right_vec = (p_rsh - p_lsh).normalized()
        fwd_torso = right_vec.cross(up_torso).normalized()

        r6_frames.append({
            "t": round(i / max(1, num_samples - 1), 4),
            "root": (0.0, round(max(-0.4, min(0.6, (p_hips.y - hips_y0) * scale_to_r6)), 3), 0.0),
            "torso": mat_to_roblox_euler(up_torso, fwd_torso),
            "head": mat_to_roblox_euler(p_head_t - p_neck, fwd_torso),
            "rArm": mat_to_roblox_euler(p_rsh - p_rhand, fwd_torso),
            "lArm": mat_to_roblox_euler(p_lsh - p_lhand, fwd_torso),
            "rLeg": mat_to_roblox_euler(p_rhip - p_rfoot, fwd_torso),
            "lLeg": mat_to_roblox_euler(p_lhip - p_lfoot, fwd_torso),
            "rWrist": (16.0, 0.0, 0.0),
            "lWrist": (0.0, 0.0, 0.0),
        })

    qa = run_blade_clearance_qa(r6_frames, family, clip_id)
    qa["provenance"] = {"source": os.path.basename(fbx_path), "license": license_note}
    clip = {
        "Id": clip_id,
        "Duration": duration,
        "HitTimeFrac": 0.42,
        "AllowSpin": False,
        "Cues": [
            {"T": 0.04, "Kind": "TrailOn"},
            {"T": 0.28, "Kind": "SwingSFX"},
            {"T": 0.36, "Kind": "VFX"},
            {"T": 0.76, "Kind": "TrailOff"},
        ],
        "Frames": r6_frames,
    }
    return clip, [qa]


def main():
    args = parse_args()
    proj_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    clips_dir = os.path.join(proj_root, "src", "ReplicatedStorage", "Utility", "GearAnimClips")

    if args.source_json:
        clip, qa_list = convert_unreal_json_to_r6(args.source_json, args.clip_id, args.family, args.duration, args.samples, args.license)
        out_mod = os.path.join(clips_dir, f"{args.clip_id}.luau")
        write_luau_clip_module(args.clip_id, [clip], out_mod)
        print(f"[compile_r6_anim_clip] JSON -> {out_mod} | QA: {qa_list[0]}")
        return

    if args.source_fbx:
        clip, qa_list = convert_fbx_to_r6(args.source_fbx, args.clip_id, args.family, args.duration, args.samples, args.license)
        out_mod = os.path.join(clips_dir, f"{args.clip_id}.luau")
        write_luau_clip_module(args.clip_id, [clip], out_mod)
        print(f"[compile_r6_anim_clip] FBX -> {out_mod} | QA: {qa_list[0]}")
        return

    if not args.build_all_melee:
        print("[compile_r6_anim_clip] Passe --build-all-melee ou --source-json <path>")
        return

    modules, qa_list = build_melee_library()

    for mod_name, clips in modules.items():
        out_path = os.path.join(clips_dir, f"{mod_name}.luau")
        write_luau_clip_module(mod_name, clips, out_path)
        size_kb = os.path.getsize(out_path) / 1024.0
        print(f"[compile_r6_anim_clip] Escrito {out_path} ({len(clips)} clipes, {size_kb:.1f} KB)")

    # Salva relatório consolidado de clearance QA e cria 3 cenas .blend para Preview Gate
    qa_summary_dir = os.path.join(proj_root, "assets", "previews", "animations")
    os.makedirs(qa_summary_dir, exist_ok=True)
    qa_out = os.path.join(qa_summary_dir, "melee_clearance_qa.json")
    with open(qa_out, "w", encoding="utf-8", newline="\n") as fp:
        json.dump(
            {
                "provenance": {
                    "pipeline": "compile_r6_anim_clip.py (YorusDevs X8L-mP92zcA R6 Adaptation)",
                    "license": "Catalog RNG Authorial FK + Blender-First R6 Clearance QA",
                    "rig": "R6_100_Percent",
                },
                "clips": qa_list,
                "total_clip_frames_before": sum(q["blade_clip_frames_before"] for q in qa_list),
                "total_clip_frames_after": sum(q["blade_clip_frames_after"] for q in qa_list),
            },
            fp,
            indent=2,
        )
    print(f"[compile_r6_anim_clip] QA Consolidado: {qa_out}")

    build_preview_blend("clip_sword_m1_r6", modules["SwordClips"][0:4], BLADE_LENGTHS["Sword"], False, proj_root)
    build_preview_blend("clip_greatsword_m1_r6", modules["HeavyClips"][0:4], BLADE_LENGTHS["Greatsword"], False, proj_root)
    build_preview_blend("clip_daggers_m1_r6", modules["DaggersAndShieldClips"][0:4], BLADE_LENGTHS["Daggers"], True, proj_root)


if __name__ == "__main__":
    main()
