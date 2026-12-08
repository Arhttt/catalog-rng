"""
r6_hangout_qa.py — Mathematical & Biomechanical QA Gate for Catalog RNG R6 Hangout Animations.

Tests evaluated poses on every frame in Blender 5.3:
  1. 3D SAT OBB x OBB anti-clipping across all R6 body parts + Back Accessory safe zone.
  2. Biomechanical joint limits (Head relative to Torso, Torso world tilt/twist, no flips).
  3. Limb socket anti-detachment distance (actual limb head vs Torso rest socket).
  4. Quaternion continuity (no flips / angular velocity snaps) & ground plane clearance.
  5. Seamless cycle verification via loop_check.py for looping actions.
"""

import math
import os
import sys

import bpy  # type: ignore
from bpy_extras import anim_utils  # type: ignore
from mathutils import Matrix, Quaternion, Vector  # type: ignore

_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
_LOOP_CHECK_DIR = os.path.join(_REPO_ROOT, ".agents", "skills", "blender-animation-r6", "scripts")
if _LOOP_CHECK_DIR not in sys.path:
    sys.path.insert(0, _LOOP_CHECK_DIR)

import loop_check  # type: ignore


# Rest geometry definitions matching build_r6_hangout_locomotion.py (5.0 studs total, front = -Y, up = +Z)
PART_REST_BOXES = {
    "Torso": (Vector((0.0, 0.0, 3.0)), Vector((1.0, 0.5, 1.0))),
    "Head": (Vector((0.0, 0.0, 4.58)), Vector((0.59, 0.575, 0.575))),
    "RightArm": (Vector((-1.5, 0.0, 3.0)), Vector((0.49, 0.49, 0.99))),
    "LeftArm": (Vector((1.5, 0.0, 3.0)), Vector((0.49, 0.49, 0.99))),
    "RightLeg": (Vector((-0.5, 0.0, 1.0)), Vector((0.48, 0.49, 0.99))),
    "LeftLeg": (Vector((0.5, 0.0, 1.0)), Vector((0.48, 0.49, 0.99))),
}

# Core OBBs for Torso collision checks: excludes shoulder/hip hinge seams so flush R6 shoulders
# and bent-knee hip tucks don't trigger false positives, while chest/belly clipping still fails.
PART_CORE_BOXES = {
    "Head": (Vector((0.0, 0.0, 4.65)), Vector((0.55, 0.54, 0.48))),
    "RightArm": (Vector((-1.5, 0.0, 2.66)), Vector((0.46, 0.46, 0.65))),
    "LeftArm": (Vector((1.5, 0.0, 2.66)), Vector((0.46, 0.46, 0.65))),
    "RightLeg": (Vector((-0.5, 0.0, 0.63)), Vector((0.45, 0.46, 0.62))),
    "LeftLeg": (Vector((0.5, 0.0, 0.63)), Vector((0.45, 0.46, 0.62))),
}

TORSO_CORE_BOX = (Vector((0.0, 0.0, 3.0)), Vector((0.90, 0.48, 0.95)))

# Back Accessory safe zone in Torso rest space (+Y is behind the character)
BACK_ACC_ZONE = (Vector((0.0, 0.95, 3.05)), Vector((0.85, 0.35, 0.80)))

# Exact Roblox R6 Motor6D C0 seam pivots
REST_SOCKETS = {
    "Head": Vector((0.0, 0.0, 4.0)),
    "RightArm": Vector((-1.0, 0.0, 3.5)),
    "LeftArm": Vector((1.0, 0.0, 3.5)),
    "RightLeg": Vector((-1.0, 0.0, 2.0)),
    "LeftLeg": Vector((1.0, 0.0, 2.0)),
}

NON_ADJACENT_PAIRS = [
    ("RightLeg", "LeftLeg"),
    ("RightArm", "LeftArm"),
    ("RightArm", "Head"),
    ("LeftArm", "Head"),
    ("RightArm", "RightLeg"),
    ("RightArm", "LeftLeg"),
    ("LeftArm", "LeftLeg"),
    ("LeftArm", "RightLeg"),
]

TORSO_CORE_PAIRS = ["Head", "RightArm", "LeftArm", "RightLeg", "LeftLeg"]


def obb_sat_penetration(box_a, box_b) -> float:
    """
    3D Separating Axis Theorem (15 axes) between two OBBs:
      box = (center: Vector, axes: (Vector, Vector, Vector), half_extents: Vector)
    Returns maximum penetration depth (> 0 if overlapping, 0.0 if separated).
    """
    ca, axes_a, ha = box_a
    cb, axes_b, hb = box_b
    delta = cb - ca

    test_axes = [axes_a[0], axes_a[1], axes_a[2], axes_b[0], axes_b[1], axes_b[2]]
    for ax_a in axes_a:
        for ax_b in axes_b:
            c = ax_a.cross(ax_b)
            if c.length_squared > 1e-8:
                test_axes.append(c.normalized())

    min_overlap = float("inf")
    for axis in test_axes:
        dist = abs(delta.dot(axis))
        ra = (
            ha.x * abs(axes_a[0].dot(axis))
            + ha.y * abs(axes_a[1].dot(axis))
            + ha.z * abs(axes_a[2].dot(axis))
        )
        rb = (
            hb.x * abs(axes_b[0].dot(axis))
            + hb.y * abs(axes_b[1].dot(axis))
            + hb.z * abs(axes_b[2].dot(axis))
        )
        overlap = (ra + rb) - dist
        if overlap <= 0.0:
            return 0.0
        if overlap < min_overlap:
            min_overlap = overlap
    return min_overlap if min_overlap < float("inf") else 0.0


def _part_world_matrix(arm_obj, bone_name: str) -> Matrix:
    pb = arm_obj.pose.bones[bone_name]
    return arm_obj.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()


def _make_obb(part_mat: Matrix, rest_center: Vector, half_extents: Vector):
    center = part_mat @ rest_center
    rot = part_mat.to_3x3()
    axes = (rot.col[0].normalized(), rot.col[1].normalized(), rot.col[2].normalized())
    return (center, axes, half_extents)


def _obb_min_z(obb) -> float:
    center, axes, half = obb
    extent_z = (
        abs(axes[0].z) * half.x
        + abs(axes[1].z) * half.y
        + abs(axes[2].z) * half.z
    )
    return center.z - extent_z


def _assign_action(arm_obj, action):
    arm_obj.animation_data_create()
    arm_obj.animation_data.action = action
    slot = next(iter(arm_obj.animation_data.action_suitable_slots), None)
    if slot is None:
        slot = action.slots.get(f"OB{arm_obj.name}") or action.slots.new(id_type="OBJECT", name=arm_obj.name)
    arm_obj.animation_data.action_slot = slot
    return slot


def _check_fcurve_quat_dots(action, slot) -> list[str]:
    issues = []
    cb = anim_utils.action_get_channelbag_for_slot(action, slot)
    if cb is None:
        return [f"Missing channelbag for slot {slot.name_display}"]

    by_bone: dict[str, dict[int, list[tuple[float, float]]]] = {}
    for fc in cb.fcurves:
        if fc.data_path.endswith(".rotation_quaternion"):
            pts = sorted((kp.co.x, kp.co.y) for kp in fc.keyframe_points)
            by_bone.setdefault(fc.data_path, {})[fc.array_index] = pts

    for path, comps in by_bone.items():
        if len(comps) < 4:
            continue
        frames = sorted({f for lst in comps.values() for f, _ in lst})
        prev_q = None
        for f in frames:
            vals = []
            for idx in range(4):
                fc = cb.fcurves.find(path, index=idx)
                vals.append(fc.evaluate(f) if fc else (1.0 if idx == 0 else 0.0))
            q = Quaternion(vals)
            if prev_q is not None and q.dot(prev_q) < -1e-4:
                issues.append(f"Quaternion sign flip in {path} at frame {f}")
                break
            prev_q = q
    return issues


def evaluate_clip_qa(
    arm_name: str,
    action_name: str,
    frame_start: int,
    frame_end: int,
    is_loop: bool,
    clip_kind: str,
    check_ground: bool = True,
) -> dict:
    """
    Runs the full 3-part automated QA gate on one R6 Action:
      1. OBB x OBB anti-clipping + Back Accessory safe zone
      2. Biomechanics (Head rel angles, Torso angles, Socket distance, Quat continuity, Grounding)
      3. loop_check.py for looping actions
    """
    scene = bpy.context.scene
    arm_obj = bpy.data.objects[arm_name]
    action = bpy.data.actions[action_name]
    slot = _assign_action(arm_obj, action)

    socket_limits = {
        "Head": 0.15,
        "RightArm": 0.40 if clip_kind == "Walk" else 0.75,
        "LeftArm": 0.40 if clip_kind == "Walk" else 0.75,
        "RightLeg": 1.00 if clip_kind == "Walk" else 1.65,
        "LeftLeg": 1.00 if clip_kind == "Walk" else 1.65,
    }
    clip_tol = 0.02
    back_tol = 0.03

    errors: list[str] = []
    warnings: list[str] = []

    max_non_adj_pen = 0.0
    max_torso_core_pen = 0.0
    max_back_acc_pen = 0.0
    worst_clip_detail = None

    max_head_pitch = 0.0
    max_head_yaw = 0.0
    max_head_roll = 0.0
    max_torso_pitch = 0.0
    max_torso_yaw = 0.0
    max_torso_roll = 0.0
    max_socket_dist = {b: 0.0 for b in REST_SOCKETS}
    max_step_deg = {pb.name: 0.0 for pb in arm_obj.pose.bones}
    min_foot_z = float("inf")

    prev_frame_quats: dict[str, Quaternion] = {}

    for f in range(frame_start, frame_end + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()

        part_mats = {b: _part_world_matrix(arm_obj, b) for b in PART_REST_BOXES}
        obbs = {b: _make_obb(part_mats[b], *PART_REST_BOXES[b]) for b in PART_REST_BOXES}
        core_obbs = {b: _make_obb(part_mats[b], *PART_CORE_BOXES[b]) for b in PART_CORE_BOXES}
        torso_core_obb = _make_obb(part_mats["Torso"], *TORSO_CORE_BOX)
        back_obb = _make_obb(part_mats["Torso"], *BACK_ACC_ZONE)

        # 1a. Non-adjacent OBB pairs
        for a, b in NON_ADJACENT_PAIRS:
            pen = obb_sat_penetration(obbs[a], obbs[b])
            if pen > max_non_adj_pen:
                max_non_adj_pen = pen
            if pen > clip_tol:
                detail = f"f{f}: {a} x {b} pen={pen:.3f}"
                if worst_clip_detail is None or pen > worst_clip_detail[0]:
                    worst_clip_detail = (pen, detail)
                errors.append(f"OBB clip {detail}")

        # 1b. Core limb vs Torso core
        for b in TORSO_CORE_PAIRS:
            pen = obb_sat_penetration(core_obbs[b], torso_core_obb)
            if pen > max_torso_core_pen:
                max_torso_core_pen = pen
            if pen > clip_tol:
                detail = f"f{f}: {b}_Core x Torso pen={pen:.3f}"
                if worst_clip_detail is None or pen > worst_clip_detail[0]:
                    worst_clip_detail = (pen, detail)
                errors.append(f"OBB torso clip {detail}")

        # 1c. Arms vs Back Accessory safe zone
        for b in ("RightArm", "LeftArm"):
            pen = obb_sat_penetration(obbs[b], back_obb)
            if pen > max_back_acc_pen:
                max_back_acc_pen = pen
            if pen > back_tol:
                errors.append(f"Back accessory zone intrusion f{f}: {b} pen={pen:.3f}")

        # 2a. Biomechanical Euler angles (YXZ order corresponds to Rz(yaw) @ Rx(pitch) @ Ry(roll))
        m_torso = part_mats["Torso"].to_3x3()
        t_eul = m_torso.to_euler("YXZ")
        tp, tr, ty = abs(math.degrees(t_eul.x)), abs(math.degrees(t_eul.y)), abs(math.degrees(t_eul.z))
        max_torso_pitch = max(max_torso_pitch, tp)
        max_torso_roll = max(max_torso_roll, tr)
        max_torso_yaw = max(max_torso_yaw, ty)
        if tp > 35.0 or tr > 28.0 or ty > 30.0:
            errors.append(f"Torso limit exceeded f{f}: pitch={tp:.1f}, roll={tr:.1f}, yaw={ty:.1f}")

        m_head_rel = m_torso.inverted() @ part_mats["Head"].to_3x3()
        h_eul = m_head_rel.to_euler("YXZ")
        hp, hr, hy = abs(math.degrees(h_eul.x)), abs(math.degrees(h_eul.y)), abs(math.degrees(h_eul.z))
        max_head_pitch = max(max_head_pitch, hp)
        max_head_roll = max(max_head_roll, hr)
        max_head_yaw = max(max_head_yaw, hy)
        if hp > 30.0 or hy > 40.0 or hr > 18.0:
            errors.append(f"Head limit exceeded f{f}: pitch={hp:.1f}, yaw={hy:.1f}, roll={hr:.1f}")

        # 2b. Limb socket detachment distance
        for b, rest_sock in REST_SOCKETS.items():
            actual_head = (arm_obj.matrix_world @ arm_obj.pose.bones[b].matrix).translation
            expected_sock = part_mats["Torso"] @ rest_sock
            dist = (actual_head - expected_sock).length
            if dist > max_socket_dist[b]:
                max_socket_dist[b] = dist
            lim = socket_limits.get(b, 0.45)
            if dist > lim:
                errors.append(f"Socket detachment f{f} {b}: {dist:.3f} > {lim:.2f}")

        # 2c. Per-frame quaternion continuity
        for pb in arm_obj.pose.bones:
            q = pb.matrix.to_quaternion()
            if pb.name in prev_frame_quats:
                ang = math.degrees(prev_frame_quats[pb.name].rotation_difference(q).angle)
                ang = min(ang, 360.0 - ang)
                if ang > max_step_deg[pb.name]:
                    max_step_deg[pb.name] = ang
                if ang > 45.0:
                    errors.append(f"Angular snap f{f} {pb.name}: {ang:.1f} deg/frame")
            prev_frame_quats[pb.name] = q

        # 2d. Ground clearance
        foot_z = min(_obb_min_z(obbs["RightLeg"]), _obb_min_z(obbs["LeftLeg"]))
        if foot_z < min_foot_z:
            min_foot_z = foot_z
        if check_ground and foot_z < -0.06:
            errors.append(f"Foot below ground f{f}: min_z={foot_z:.3f}")

    # 2e. Stored quaternion dot continuity
    errors.extend(_check_fcurve_quat_dots(action, slot))

    # 3. Loop check
    loop_res = None
    if is_loop:
        loop_res = loop_check.run(
            object=arm_name,
            action=action_name,
            frames=[frame_start, frame_end],
            tol_deg=0.8,
            tol_m=0.005,
        )
        if not loop_res.get("loops", False):
            errors.append(f"Loop seam pop: {loop_res.get('pops')}")
        if loop_res.get("hitches"):
            errors.append(f"Loop seam velocity hitch: {loop_res.get('hitches')}")

    # Deduplicate errors to keep report readable
    unique_errors = list(dict.fromkeys(errors))
    return {
        "action": action_name,
        "clip_kind": clip_kind,
        "frames": [frame_start, frame_end],
        "is_loop": is_loop,
        "pass": len(unique_errors) == 0,
        "error_count": len(unique_errors),
        "errors": unique_errors[:25],
        "warnings": warnings,
        "metrics": {
            "max_non_adj_pen_studs": round(max_non_adj_pen, 4),
            "max_torso_core_pen_studs": round(max_torso_core_pen, 4),
            "max_back_acc_pen_studs": round(max_back_acc_pen, 4),
            "max_torso_deg": {
                "pitch": round(max_torso_pitch, 2),
                "roll": round(max_torso_roll, 2),
                "yaw": round(max_torso_yaw, 2),
            },
            "max_head_rel_deg": {
                "pitch": round(max_head_pitch, 2),
                "roll": round(max_head_roll, 2),
                "yaw": round(max_head_yaw, 2),
            },
            "max_socket_dist_studs": {k: round(v, 4) for k, v in max_socket_dist.items()},
            "max_angular_step_deg": {k: round(v, 2) for k, v in max_step_deg.items()},
            "min_foot_z_studs": round(min_foot_z, 4),
            "loop_check": loop_res,
        },
    }
