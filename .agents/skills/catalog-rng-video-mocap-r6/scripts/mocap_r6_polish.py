"""Polish a mocap clip already retargeted onto an R6 rig: despike, R6 fake joint, foot plant, validation.

Run AFTER blender-animation-r6/scripts/retarget.py (use --in-place). Needs the source mocap armature
(BVH import) still in the scene, with the same frame range, because the fake joint reads its
elbow/knee and wrist/ankle positions. Only the four R6 limb bones are rewritten (location +
rotation_quaternion keys); Torso/Head/root keep the retarget result.
Units: 1 stud is estimated from the R6 shoulder pivots (2 studs apart) unless --stud is given.
Usage:
  blender -b f.blend -P mocap_r6_polish.py -- --source Mocap --target RIG_R6 [--frames 1 120]
      [--arm-slide 0.5] [--leg-slide 0.6] [--spike-deg 45] [--tip-min 50] [--tip-max 75]
      [--max-plant 0.35] [--stud 1.0] [--no-fake-joint] [--no-plant] [--save out.blend]
  MCP: import mocap_r6_polish; print(mocap_r6_polish.run(source="Mocap", target="RIG_R6"))
"""
import math
import os
import sys

import bpy
from bpy_extras import anim_utils
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "blender-animation-r6", "scripts"))
import _bpyx as bx  # noqa: E402
import retarget  # noqa: E402  (bone-name normalizer shared with the retarget step)

# R6 limb -> (source chain parts, side, length in studs from pivot to tip)
LIMBS = {
    "Right Arm": (("upperarm", "forearm", "hand"), "R", 1.5),
    "Left Arm": (("upperarm", "forearm", "hand"), "L", 1.5),
    "Right Leg": (("thigh", "shin", "foot"), "R", 2.0),
    "Left Leg": (("thigh", "shin", "foot"), "L", 2.0),
}
LEGS = ("Right Leg", "Left Leg")


def _find_bone(arm, name):
    want = name.lower().replace(" ", "")
    for b in arm.data.bones:
        if b.name.lower().replace(" ", "").replace("_", "") == want:
            return b.name
    return None


def _angle(a, b):
    d = min(1.0, abs(a.dot(b)))
    return math.degrees(2.0 * math.acos(d))


def _channelbag(ob):
    ad = ob.animation_data
    if not ad or not ad.action:
        raise ValueError(f"{ob.name} has no action: run retarget.py first")
    slot = ad.action_slot or ad.action.slots[0]
    return ad.action, anim_utils.action_ensure_channelbag_for_slot(ad.action, slot)


def despike(tgt, f0, f1, spike_deg):
    """Replace isolated one-frame rotation pops (out and back) with the neighbours' average."""
    _, cb = _channelbag(tgt)
    fixed = 0
    for pb in tgt.pose.bones:
        path = f'pose.bones["{pb.name}"].rotation_quaternion'
        fcs = [cb.fcurves.find(path, index=i) for i in range(4)]
        if not all(fcs):
            continue
        qs = [Quaternion([fc.evaluate(f) for fc in fcs]).normalized() for f in range(f0, f1 + 1)]
        for i in range(1, len(qs) - 1):
            a, b, c = _angle(qs[i - 1], qs[i]), _angle(qs[i], qs[i + 1]), _angle(qs[i - 1], qs[i + 1])
            if a > spike_deg and b > spike_deg and c < spike_deg * 0.5:
                q = qs[i - 1].slerp(qs[i + 1], 0.5)
                if q.dot(qs[i - 1]) < 0:
                    q.negate()
                qs[i] = q
                for k, fc in enumerate(fcs):
                    fc.keyframe_points.insert(f0 + i, q[k], options={"REPLACE", "FAST"})
                fixed += 1
        for fc in fcs:
            fc.update()
    return fixed


def _source_points(src, tgt, sparts, f):
    """Source joint positions for frame f, in the target armature's space."""
    to_t = tgt.matrix_world.inverted() @ src.matrix_world
    return {k: to_t @ src.pose.bones[b].head for k, b in sparts.items()}


def _segments(flags, min_len=3):
    segs, start = [], None
    for i, on in enumerate(flags + [False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            if i - start >= min_len:
                segs.append((start, i))
            start = None
    return segs


def run(source=None, target=None, frames=None, arm_slide=0.5, leg_slide=0.6, spike_deg=45.0,
        tip_min=50.0, tip_max=75.0, max_plant=0.35, stud=None, no_fake_joint=False, no_plant=False, **_):
    bx.object_mode()
    if not source or not target:
        raise ValueError("--source and --target are required")
    src, tgt = bpy.data.objects[source], bpy.data.objects[target]
    act, _ = _channelbag(tgt)
    f0, f1 = (int(frames[0]), int(frames[1])) if frames else (int(round(v)) for v in act.frame_range)
    sc = bpy.context.scene
    spikes = despike(tgt, f0, f1, spike_deg)

    sparts, _spine = retarget._parts(src)
    limbs = {}
    for r6, (chain, side, length) in LIMBS.items():
        tb = _find_bone(tgt, r6)
        keys = [(p, side) for p in chain]
        if tb and all(k in sparts for k in keys):
            limbs[tb] = (keys, length, arm_slide if "Arm" in r6 else leg_slide, r6 in LEGS)
    skipped = [n for n in LIMBS if not _find_bone(tgt, n) or _find_bone(tgt, n) not in limbs]
    if not limbs:
        raise ValueError("no R6 limb could be matched to the source chains (check bone names)")
    if stud is None:
        ra, la = _find_bone(tgt, "Right Arm"), _find_bone(tgt, "Left Arm")
        sc.frame_set(f0)
        stud = ((tgt.pose.bones[ra].matrix.translation - tgt.pose.bones[la].matrix.translation).length / 2.0
                if ra and la else 1.0) or 1.0
    hips_key = ("hips", "")
    top_key = ("neck", "") if ("neck", "") in sparts else ("head", "")

    # Pass 1: read the retargeted pose and the source joints for every frame.
    n = f1 - f0 + 1
    data = {tb: [] for tb in limbs}
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        pts = _source_points(src, tgt, sparts, f)
        w = 1.0
        if not no_fake_joint and hips_key in sparts and top_key in sparts:
            up = (pts[top_key] - pts[hips_key]).normalized()
            tilt = math.degrees(up.angle(Vector((0, 0, 1)), 0.0))
            w = max(0.0, min(1.0, (tip_max - tilt) / max(1e-3, tip_max - tip_min)))
        elif no_fake_joint:
            w = 0.0
        for tb, (keys, length, slide, _leg) in limbs.items():
            root, joint, tip = (pts[k] for k in keys)
            M = tgt.pose.bones[tb].matrix.copy()
            d_up = (joint - root).normalized()
            src_len = (tip - root).length or 1.0
            top_off = (joint - root) * (slide * w) * (length * stud / src_len)
            d_want = (tip - (root + (joint - root) * slide)).normalized()
            swing = Quaternion().slerp(d_up.rotation_difference(d_want), w)
            head = M.translation + top_off
            d_new = swing @ d_up
            data[tb].append({"M": M, "swing": swing, "head": head, "dir": d_new,
                             "tip": head + d_new * (length * stud)})

    # Pass 2: foot plant on the legs.
    corr = {tb: [Vector() for _ in range(n)] for tb in limbs}
    slide_before = slide_after = 0.0
    for tb, (_keys, length, _s, is_leg) in limbs.items():
        if not is_leg or no_plant:
            continue
        L = length * stud
        feet = [d["tip"] for d in data[tb]]
        floor = sorted(p.z for p in feet)[max(0, int(0.05 * n) - 1)]
        speed = [0.0] + [((feet[i] - feet[i - 1]) * Vector((1, 1, 0))).length for i in range(1, n)]
        contact = [feet[i].z < floor + 0.15 * L and speed[i] < 0.04 * L for i in range(n)]
        for a, b in _segments(contact):
            anchor = feet[a].copy()
            fade = max(1, min(3, (b - a) // 2))
            for i in range(a, b):
                d = (anchor - feet[i]) * Vector((1, 1, 0))
                slide_before = max(slide_before, d.length / stud)
                c = d.copy() if d.length <= max_plant * L else d.normalized() * (max_plant * L)
                c *= min(1.0, (i - a + 1) / fade, (b - i) / fade)
                corr[tb][i] = c
                slide_after = max(slide_after, (d - c).length / stud)
        for i in range(n):
            low = feet[i].z + corr[tb][i].z
            if low < floor:
                corr[tb][i].z += floor - low

    # Pass 3: write limb keys through pose_bone.matrix (Blender solves the local basis).
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        i = f - f0
        for tb in limbs:
            d, pb = data[tb][i], tgt.pose.bones[tb]
            pb.rotation_mode = "QUATERNION"
            rot = d["swing"].to_matrix() @ d["M"].to_3x3()
            M = Matrix.Translation(d["head"] + corr[tb][i]) @ rot.to_4x4()
            pb.matrix = M
            if i and pb.rotation_quaternion.dot(data[tb][i - 1].get("q", pb.rotation_quaternion)) < 0:
                pb.rotation_quaternion.negate()
            d["q"] = pb.rotation_quaternion.copy()
            pb.keyframe_insert("rotation_quaternion", frame=f, group=tb)
            pb.keyframe_insert("location", frame=f, group=tb)

    # Pass 4: validation on the final result.
    max_turn, flips, teleports = 0.0, [], []
    prev, prev_root = None, None
    root_name = _find_bone(tgt, "HumanoidRootPart") or _find_bone(tgt, "Torso")
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        cur = {pb.name: pb.matrix.to_quaternion() for pb in tgt.pose.bones}
        if prev:
            worst = max(_angle(cur[b], prev[b]) for b in cur)
            max_turn = max(max_turn, worst)
            if worst > 90.0:
                flips.append(f)
        if root_name:
            rp = tgt.pose.bones[root_name].matrix.translation.copy()
            if prev_root is not None and (rp - prev_root).length / stud > 0.5:
                teleports.append(f)
            prev_root = rp
        prev = cur
    ra = _find_bone(tgt, "Right Arm")
    hit_peak = None
    if ra in data:
        tips = [d["tip"] + corr[ra][i] for i, d in enumerate(data[ra])]
        sp = [(tips[i] - tips[i - 1]).length for i in range(1, n)]
        hit_peak = f0 + 1 + sp.index(max(sp)) if sp else None
    sc.frame_set(f0)
    ok = not flips and not teleports and slide_after < 0.25
    return {"ok": True, "pass": ok, "action": act.name, "frames": [f0, f1], "stud_units": round(stud, 4),
            "limbs": sorted(limbs), "skipped_limbs": skipped, "spikes_fixed": spikes,
            "foot_slide_studs_before": round(slide_before, 3), "foot_slide_studs_after": round(slide_after, 3),
            "max_turn_deg_per_frame": round(max_turn, 2), "flip_frames": flips[:20],
            "teleport_frames": teleports[:20], "hit_peak_frame": hit_peak}


if __name__ == "__main__":
    p = bx.parser(__doc__)
    p.add_argument("--source", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--frames", type=int, nargs=2, default=None)
    p.add_argument("--arm-slide", type=float, default=0.5)
    p.add_argument("--leg-slide", type=float, default=0.6)
    p.add_argument("--spike-deg", type=float, default=45.0)
    p.add_argument("--tip-min", type=float, default=50.0)
    p.add_argument("--tip-max", type=float, default=75.0)
    p.add_argument("--max-plant", type=float, default=0.35)
    p.add_argument("--stud", type=float, default=None)
    p.add_argument("--no-fake-joint", action="store_true")
    p.add_argument("--no-plant", action="store_true")
    p.add_argument("--save", default=None)
    bx.cli(run, p)
