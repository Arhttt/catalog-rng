"""Binary Roblox .rbxm -> Blender 5.3 importer (1 unit = 1 stud).

Usage (headless):
  python .agents/skills/blender-core/scripts/run_in_blender.py assets/scripts/import_rbxm_to_blender.py -- --rbxm "C:\\path\\model.rbxm" --out "assets/blend/map/out.blend"
"""

import argparse
import json
import math
import os
import struct
import sys
from collections import defaultdict

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

# Bit-exact 24 axis-aligned Roblox CFrame rotation matrices (from rojo-rbx/rbx-dom)
ROT_IDS = {
    0x02: ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
    0x03: ((1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, 1.0, 0.0)),
    0x05: ((1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, -1.0)),
    0x06: ((1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0)),
    0x07: ((0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, -1.0)),
    0x09: ((0.0, 0.0, 1.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    0x0A: ((0.0, -1.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)),
    0x0C: ((0.0, 0.0, -1.0), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0)),
    0x0D: ((0.0, 1.0, 0.0), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)),
    0x0E: ((0.0, 0.0, -1.0), (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)),
    0x10: ((0.0, -1.0, 0.0), (0.0, 0.0, -1.0), (1.0, 0.0, 0.0)),
    0x11: ((0.0, 0.0, 1.0), (0.0, -1.0, 0.0), (1.0, 0.0, 0.0)),
    0x14: ((-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, -1.0)),
    0x15: ((-1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0)),
    0x17: ((-1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0)),
    0x18: ((-1.0, 0.0, 0.0), (0.0, 0.0, -1.0), (0.0, -1.0, 0.0)),
    0x19: ((0.0, 1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, 1.0)),
    0x1B: ((0.0, 0.0, -1.0), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0)),
    0x1C: ((0.0, -1.0, 0.0), (-1.0, 0.0, 0.0), (0.0, 0.0, -1.0)),
    0x1E: ((0.0, 0.0, 1.0), (-1.0, 0.0, 0.0), (0.0, -1.0, 0.0)),
    0x1F: ((0.0, 1.0, 0.0), (0.0, 0.0, -1.0), (-1.0, 0.0, 0.0)),
    0x20: ((0.0, 0.0, 1.0), (0.0, 1.0, 0.0), (-1.0, 0.0, 0.0)),
    0x22: ((0.0, -1.0, 0.0), (0.0, 0.0, 1.0), (-1.0, 0.0, 0.0)),
    0x23: ((0.0, 0.0, -1.0), (0.0, -1.0, 0.0), (-1.0, 0.0, 0.0)),
}

BASEPART_CLASSES = {
    "Part",
    "MeshPart",
    "WedgePart",
    "CornerWedgePart",
    "TrussPart",
    "UnionOperation",
    "SpawnLocation",
    "Seat",
    "VehicleSeat",
}


def _lz4_decompress(src):
    out = bytearray()
    i, n = 0, len(src)
    while i < n:
        token = src[i]
        i += 1
        ll = token >> 4
        if ll == 15:
            while True:
                b = src[i]
                i += 1
                ll += b
                if b != 255:
                    break
        out.extend(src[i:i + ll])
        i += ll
        if i >= n:
            break
        off = src[i] | (src[i + 1] << 8)
        i += 2
        ml = (token & 15) + 4
        if (token & 15) == 15:
            while True:
                b = src[i]
                i += 1
                ml += b
                if b != 255:
                    break
        start = len(out) - off
        if off >= ml:
            out.extend(out[start:start + ml])
        else:
            for k in range(ml):
                out.append(out[start + (k % off)])
    return bytes(out)


def _untransform_i32(raw, n):
    res = []
    for i in range(n):
        v = (raw[i] << 24) | (raw[n + i] << 16) | (raw[2 * n + i] << 8) | raw[3 * n + i]
        res.append((v >> 1) ^ -(v & 1))
    return res


def _untransform_u32(raw, n):
    return [(raw[i] << 24) | (raw[n + i] << 16) | (raw[2 * n + i] << 8) | raw[3 * n + i] for i in range(n)]


def _untransform_f32(raw, n):
    res = []
    for i in range(n):
        v = (raw[i] << 24) | (raw[n + i] << 16) | (raw[2 * n + i] << 8) | raw[3 * n + i]
        u = ((v >> 1) | ((v & 1) << 31)) & 0xFFFFFFFF
        res.append(struct.unpack("<f", struct.pack("<I", u))[0])
    return res


def _read_referents(raw, n):
    out, acc = [], 0
    for d in _untransform_i32(raw, n):
        acc += d
        out.append(acc)
    return out


def parse_rbxm(rbxm_path):
    """Decode binary .rbxm and return (inst_class, props, parents)."""
    with open(rbxm_path, "rb") as f:
        data = f.read()
    if not data.startswith(b"<roblox!"):
        raise ValueError(f"{rbxm_path!r} is not a binary Roblox .rbxm file")

    pos = 32
    types = {}
    inst_class = {}
    props = defaultdict(dict)
    parents = {}

    while pos < len(data):
        cname = data[pos:pos + 4]
        clen, ulen, _ = struct.unpack_from("<III", data, pos + 4)
        pos += 16
        if clen == 0:
            body = data[pos:pos + ulen]
            pos += ulen
        else:
            if data[pos:pos + 4] == b"\x28\xb5\x2f\xfd":
                raise RuntimeError("Zstd compressed .rbxm chunks require zstandard; unexpected chunk")
            body = _lz4_decompress(data[pos:pos + clen])
            pos += clen

        if cname == b"INST":
            tid = struct.unpack_from("<I", body, 0)[0]
            slen = struct.unpack_from("<I", body, 4)[0]
            cls = body[8:8 + slen].decode("utf-8", "replace")
            o = 8 + slen + 1
            cnt = struct.unpack_from("<I", body, o)[0]
            o += 4
            refs = _read_referents(body[o:o + 4 * cnt], cnt)
            types[tid] = (cls, refs)
            for r in refs:
                inst_class[r] = cls
        elif cname == b"PROP":
            tid = struct.unpack_from("<I", body, 0)[0]
            slen = struct.unpack_from("<I", body, 4)[0]
            pname = body[8:8 + slen].decode("utf-8", "replace")
            o = 8 + slen
            ptype = body[o]
            o += 1
            _, refs = types[tid]
            n = len(refs)

            if pname == "Name" and ptype == 0x01:
                for r in refs:
                    l = struct.unpack_from("<I", body, o)[0]
                    o += 4
                    props[r]["Name"] = body[o:o + l].decode("utf-8", "replace")
                    o += l
            elif pname in ("size", "Size") and ptype in (0x0C, 0x0E):
                xs = _untransform_f32(body[o:o + 4 * n], n)
                o += 4 * n
                ys = _untransform_f32(body[o:o + 4 * n], n)
                o += 4 * n
                zs = _untransform_f32(body[o:o + 4 * n], n)
                for r, x, y, z in zip(refs, xs, ys, zs):
                    props[r]["Size"] = (x, y, z)
            elif pname == "CFrame" and ptype == 0x10:
                ro = o
                rots = []
                for _ in range(n):
                    rid = body[ro]
                    ro += 1
                    if rid == 0:
                        m = struct.unpack_from("<9f", body, ro)
                        ro += 36
                        rots.append(((m[0], m[1], m[2]), (m[3], m[4], m[5]), (m[6], m[7], m[8])))
                    else:
                        rots.append(ROT_IDS.get(rid, ROT_IDS[0x02]))
                xs = _untransform_f32(body[ro:ro + 4 * n], n)
                ro += 4 * n
                ys = _untransform_f32(body[ro:ro + 4 * n], n)
                ro += 4 * n
                zs = _untransform_f32(body[ro:ro + 4 * n], n)
                for r, rot, x, y, z in zip(refs, rots, xs, ys, zs):
                    props[r]["Pos"] = (x, y, z)
                    props[r]["Rot"] = rot
            elif pname == "Color3uint8" and ptype == 0x1A:
                rs, gs, bs = body[o:o + n], body[o + n:o + 2 * n], body[o + 2 * n:o + 3 * n]
                for r, cr, cg, cb in zip(refs, rs, gs, bs):
                    props[r]["Color"] = (cr, cg, cb)
            elif pname == "Transparency" and ptype == 0x04:
                ts = _untransform_f32(body[o:o + 4 * n], n)
                for r, t in zip(refs, ts):
                    props[r]["Transparency"] = t
            elif pname in ("Material", "shape", "TopSurface") and ptype == 0x12:
                vals = _untransform_u32(body[o:o + 4 * n], n)
                for r, v in zip(refs, vals):
                    props[r][pname] = v
            elif pname == "Anchored" and ptype == 0x02:
                for r, b in zip(refs, body[o:o + n]):
                    props[r]["Anchored"] = bool(b)
        elif cname == b"PRNT":
            cnt = struct.unpack_from("<I", body, 1)[0]
            o = 5
            children = _read_referents(body[o:o + 4 * cnt], cnt)
            o += 4 * cnt
            pars = _read_referents(body[o:o + 4 * cnt], cnt)
            for c, p in zip(children, pars):
                parents[c] = p
        elif cname == b"END\x00":
            break

    return inst_class, props, parents


def _rbx_to_blender(wx, wy, wz):
    # Pure +90 deg rotation around X (det = +1): Roblox +Y up, -Z forward -> Blender +Z up, +Y forward
    return Vector((wx, -wz, wy))


def _transform_point(pos, rot, lx, ly, lz):
    wx = pos[0] + rot[0][0] * lx + rot[0][1] * ly + rot[0][2] * lz
    wy = pos[1] + rot[1][0] * lx + rot[1][1] * ly + rot[1][2] * lz
    wz = pos[2] + rot[2][0] * lx + rot[2][1] * ly + rot[2][2] * lz
    return _rbx_to_blender(wx, wy, wz)


def _add_primitive_to_bm(bm, prim_kind, size, pos, rot):
    sx, sy, sz = max(size[0], 1e-3), max(size[1], 1e-3), max(size[2], 1e-3)
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5

    if prim_kind == "Cylinder":
        # Roblox cylinders align along local X axis
        segs = 16
        ring_neg, ring_pos = [], []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            vy = hy * math.cos(a)
            vz = hz * math.sin(a)
            ring_neg.append(bm.verts.new(_transform_point(pos, rot, -hx, vy, vz)))
            ring_pos.append(bm.verts.new(_transform_point(pos, rot, hx, vy, vz)))
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((ring_neg[s], ring_neg[sn], ring_pos[sn], ring_pos[s]))
        bm.faces.new(tuple(reversed(ring_neg)))
        bm.faces.new(tuple(ring_pos))
        return

    if prim_kind == "Ball":
        segs, rings = 12, 8
        v_bot = bm.verts.new(_transform_point(pos, rot, 0.0, -hy, 0.0))
        v_top = bm.verts.new(_transform_point(pos, rot, 0.0, hy, 0.0))
        lat_rings = []
        for r in range(1, rings):
            phi = math.pi * r / rings - math.pi * 0.5
            vy = hy * math.sin(phi)
            rad = math.cos(phi)
            ring = []
            for s in range(segs):
                theta = 2.0 * math.pi * s / segs
                ring.append(bm.verts.new(_transform_point(pos, rot, hx * rad * math.cos(theta), vy, hz * rad * math.sin(theta))))
            lat_rings.append(ring)
        for s in range(segs):
            sn = (s + 1) % segs
            bm.faces.new((v_bot, lat_rings[0][sn], lat_rings[0][s]))
            bm.faces.new((v_top, lat_rings[-1][s], lat_rings[-1][sn]))
        for r in range(len(lat_rings) - 1):
            r0, r1 = lat_rings[r], lat_rings[r + 1]
            for s in range(segs):
                sn = (s + 1) % segs
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
        return

    if prim_kind == "Wedge":
        # Wedge rises from (-Y, -Z) up to (+Y, +Z)
        v0 = bm.verts.new(_transform_point(pos, rot, -hx, -hy, -hz))
        v1 = bm.verts.new(_transform_point(pos, rot, hx, -hy, -hz))
        v2 = bm.verts.new(_transform_point(pos, rot, hx, -hy, hz))
        v3 = bm.verts.new(_transform_point(pos, rot, -hx, -hy, hz))
        v4 = bm.verts.new(_transform_point(pos, rot, -hx, hy, hz))
        v5 = bm.verts.new(_transform_point(pos, rot, hx, hy, hz))
        bm.faces.new((v0, v3, v2, v1))  # bottom
        bm.faces.new((v3, v4, v5, v2))  # back (+Z)
        bm.faces.new((v0, v1, v5, v4))  # slope
        bm.faces.new((v0, v4, v3))      # left
        bm.faces.new((v1, v2, v5))      # right
        return

    if prim_kind == "CornerWedge":
        v0 = bm.verts.new(_transform_point(pos, rot, -hx, -hy, -hz))
        v1 = bm.verts.new(_transform_point(pos, rot, hx, -hy, -hz))
        v2 = bm.verts.new(_transform_point(pos, rot, hx, -hy, hz))
        v3 = bm.verts.new(_transform_point(pos, rot, -hx, -hy, hz))
        va = bm.verts.new(_transform_point(pos, rot, hx, hy, -hz))
        bm.faces.new((v0, v3, v2, v1))
        bm.faces.new((v0, v1, va))
        bm.faces.new((v1, v2, va))
        bm.faces.new((v2, v3, va))
        bm.faces.new((v3, v0, va))
        return

    # Default Block / Proxy box
    corners = [
        (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
        (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
    ]
    vs = [bm.verts.new(_transform_point(pos, rot, cx, cy, cz)) for cx, cy, cz in corners]
    for quad in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new(tuple(vs[idx] for idx in quad))


def _srgb_byte_to_linear(c):
    s = max(0.0, min(1.0, c / 255.0))
    return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4


def _classify_material(mat_id):
    if mat_id == 272:
        return "SmoothPlastic"
    if mat_id == 288:
        return "Neon"
    if mat_id in (1088, 1072, 1040, 1056):
        return "Metal"
    if mat_id == 1568:
        return "Glass"
    return "Plastic"


def _make_material(name, rgb, alpha, mat_bucket, is_studs=False):
    mat = bpy.data.materials.get(name)
    if mat is not None:
        return mat
    mat = bpy.data.materials.new(name)
    rl, gl, bl = (_srgb_byte_to_linear(c) for c in rgb)
    mat.diffuse_color = (rl, gl, bl, alpha)

    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return mat

    bsdf.inputs["Base Color"].default_value = (rl, gl, bl, 1.0)
    if alpha < 0.99:
        bsdf.inputs["Alpha"].default_value = alpha

    if mat_bucket == "SmoothPlastic":
        bsdf.inputs["Roughness"].default_value = 0.25
    elif mat_bucket == "Metal":
        bsdf.inputs["Metallic"].default_value = 0.85
        bsdf.inputs["Roughness"].default_value = 0.30
    elif mat_bucket == "Neon":
        bsdf.inputs["Roughness"].default_value = 0.20
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (rl, gl, bl, 1.0)
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = 2.5
    elif mat_bucket == "Glass":
        bsdf.inputs["Roughness"].default_value = 0.08
    else:
        bsdf.inputs["Roughness"].default_value = 0.45

    if is_studs:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        frac = nt.nodes.new("ShaderNodeVectorMath")
        frac.operation = "FRACTION"
        # Chebyshev square distance: max(|u - 0.5|, |v - 0.5|) -> modern beveled square stud
        sub_c = nt.nodes.new("ShaderNodeVectorMath")
        sub_c.operation = "SUBTRACT"
        sub_c.inputs[1].default_value = (0.5, 0.5, 0.0)
        abs_uv = nt.nodes.new("ShaderNodeVectorMath")
        abs_uv.operation = "ABSOLUTE"
        sep_uv = nt.nodes.new("ShaderNodeSeparateXYZ")
        sq_dist = nt.nodes.new("ShaderNodeMath")
        sq_dist.operation = "MAXIMUM"
        mrange = nt.nodes.new("ShaderNodeMapRange")
        mrange.clamp = True
        mrange.interpolation_type = "LINEAR"
        mrange.inputs["From Min"].default_value = 0.25
        mrange.inputs["From Max"].default_value = 0.34
        mrange.inputs["To Min"].default_value = 1.0
        mrange.inputs["To Max"].default_value = 0.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.42
        bump.inputs["Distance"].default_value = 0.14

        nt.links.new(tc.outputs["UV"], frac.inputs[0])
        nt.links.new(frac.outputs["Vector"], sub_c.inputs[0])
        nt.links.new(sub_c.outputs["Vector"], abs_uv.inputs[0])
        nt.links.new(abs_uv.outputs["Vector"], sep_uv.inputs["Vector"])
        nt.links.new(sep_uv.outputs["X"], sq_dist.inputs[0])
        nt.links.new(sep_uv.outputs["Y"], sq_dist.inputs[1])
        nt.links.new(sq_dist.outputs["Value"], mrange.inputs["Value"])
        nt.links.new(mrange.outputs["Result"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def _apply_stud_uv_box_bm(bm):
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            p = loop.vert.co
            if ax >= ay and ax >= az:
                loop[uv_layer].uv = (p.y, p.z)
            elif ay >= ax and ay >= az:
                loop[uv_layer].uv = (p.x, p.z)
            else:
                loop[uv_layer].uv = (p.x, p.y)


def _clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        bpy.data.meshes.remove(me)
    for ma in list(bpy.data.materials):
        bpy.data.materials.remove(ma)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)


def _make_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def _create_r6_ref(col, pos_blender):
    bx, by, bz = pos_blender.x, pos_blender.y, pos_blender.z + 0.5
    parts = [
        ("REF_R6_LeftLeg", (1.0, 1.0, 2.0), (bx - 0.5, by, bz + 1.0)),
        ("REF_R6_RightLeg", (1.0, 1.0, 2.0), (bx + 0.5, by, bz + 1.0)),
        ("REF_R6_Torso", (2.0, 1.0, 2.0), (bx, by, bz + 3.0)),
        ("REF_R6_LeftArm", (1.0, 1.0, 2.0), (bx - 1.5, by, bz + 3.0)),
        ("REF_R6_RightArm", (1.0, 1.0, 2.0), (bx + 1.5, by, bz + 3.0)),
        ("REF_R6_Head", (1.2, 1.2, 1.0), (bx, by, bz + 4.5)),
    ]
    for nm, (sx, sy, sz), (cx, cy, cz) in parts:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x = v.co.x * sx + cx
            v.co.y = v.co.y * sy + cy
            v.co.z = v.co.z * sz + cz
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nm, me)
        ob.display_type = "WIRE"
        ob.hide_render = True
        col.objects.link(ob)


def import_rbxm_to_blend(rbxm_path, out_blend):
    inst_class, props, _ = parse_rbxm(rbxm_path)

    _clear_scene()
    scene = bpy.context.scene
    scene.unit_settings.system = "NONE"
    scene.unit_settings.scale_length = 1.0

    col_ref = _make_collection("COL_Reference")
    col_studs = _make_collection("COL_Map_Studs")
    col_smooth = _make_collection("COL_Map_Smooth")
    col_proxies = _make_collection("COL_Map_MeshProxies")
    col_invis = _make_collection("COL_Map_Invisible")

    groups = defaultdict(list)  # (group_kind, mat_bucket, rgb, alpha_bucket) -> list of (prim_kind, size, pos, rot)
    spawn_blender = Vector((0.0, 0.0, 0.0))
    counts = {"parts_imported": 0, "stud_parts": 0, "mesh_proxies": 0, "invisible_parts": 0}
    min_b = [float("inf")] * 3
    max_b = [float("-inf")] * 3

    for r, cls in inst_class.items():
        if cls not in BASEPART_CLASSES:
            continue
        p = props[r]
        if "Pos" not in p or "Size" not in p:
            continue
        pos = p["Pos"]
        rot = p.get("Rot", ROT_IDS[0x02])
        size = p["Size"]
        rgb = p.get("Color", (163, 162, 165))
        trans = float(p.get("Transparency", 0.0))
        mat_bucket = _classify_material(p.get("Material", 256))

        pb = _rbx_to_blender(*pos)
        for i in range(3):
            min_b[i] = min(min_b[i], pb[i])
            max_b[i] = max(max_b[i], pb[i])

        if cls == "SpawnLocation":
            spawn_blender = pb

        if cls in ("MeshPart", "UnionOperation"):
            prim_kind = "Block"
            gkind = "PROXY_MeshPart" if cls == "MeshPart" else "PROXY_Union"
            counts["mesh_proxies"] += 1
        else:
            if cls == "WedgePart":
                prim_kind = "Wedge"
            elif cls == "CornerWedgePart":
                prim_kind = "CornerWedge"
            else:
                sh = p.get("shape", 1)
                prim_kind = {0: "Ball", 1: "Block", 2: "Cylinder", 3: "Wedge", 4: "CornerWedge"}.get(sh, "Block")

            if trans >= 0.99:
                gkind = "INVIS"
                counts["invisible_parts"] += 1
            elif cls == "Part" and p.get("TopSurface", 0) == 3:
                gkind = "STUDS"
                counts["stud_parts"] += 1
            else:
                gkind = "SMOOTH"

        alpha_bucket = round(max(0.05, 1.0 - trans), 2) if trans < 0.99 else 0.0
        groups[(gkind, mat_bucket, rgb, alpha_bucket)].append((prim_kind, size, pos, rot))
        counts["parts_imported"] += 1

    _create_r6_ref(col_ref, spawn_blender)

    total_tris = 0
    total_objects = 0

    for (gkind, mat_bucket, rgb, alpha_bucket), items in groups.items():
        bm = bmesh.new()
        for prim_kind, size, pos, rot in items:
            _add_primitive_to_bm(bm, prim_kind, size, pos, rot)

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        hex_col = f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"

        if gkind == "STUDS":
            _apply_stud_uv_box_bm(bm)
            name = f"SM_Studs_{mat_bucket}_{hex_col}"
            col = col_studs
            mat = _make_material(f"M_Studs_{mat_bucket}_{hex_col}", rgb, alpha_bucket, mat_bucket, is_studs=True)
        elif gkind == "SMOOTH":
            name = f"SM_Smooth_{mat_bucket}_{hex_col}_{int(alpha_bucket * 100)}"
            col = col_smooth
            mat = _make_material(f"M_{mat_bucket}_{hex_col}_{int(alpha_bucket * 100)}", rgb, alpha_bucket, mat_bucket, is_studs=False)
        elif gkind in ("PROXY_MeshPart", "PROXY_Union"):
            name = f"{gkind}_{hex_col}_{int(alpha_bucket * 100)}"
            col = col_proxies
            mat = _make_material(f"M_Proxy_{hex_col}_{int(alpha_bucket * 100)}", rgb, alpha_bucket, "Plastic", is_studs=False)
        else:
            name = "COL_InvisibleColliders"
            col = col_invis
            mat = None

        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        if mat is not None:
            me.materials.append(mat)
        me.calc_loop_triangles()
        total_tris += len(me.loop_triangles)

        ob = bpy.data.objects.new(name, me)
        if gkind == "INVIS":
            ob.display_type = "WIRE"
            ob.hide_viewport = True
            ob.hide_render = True
        col.objects.link(ob)
        total_objects += 1

    # Add lighting & overview camera
    sun_data = bpy.data.lights.new("SUN_Map", type="SUN")
    sun_data.energy = 3.5
    sun_obj = bpy.data.objects.new("SUN_Map", sun_data)
    sun_obj.rotation_euler = Euler((math.radians(45.0), math.radians(15.0), math.radians(35.0)), "XYZ")
    scene.collection.objects.link(sun_obj)

    center = Vector(((min_b[0] + max_b[0]) * 0.5, (min_b[1] + max_b[1]) * 0.5, (min_b[2] + max_b[2]) * 0.5))
    cam_data = bpy.data.cameras.new("CAM_MapOverview")
    cam_data.clip_end = 5000.0
    cam_obj = bpy.data.objects.new("CAM_MapOverview", cam_data)
    cam_obj.location = Vector((480.0, -480.0, 320.0))
    direction = center - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    out_abs = os.path.abspath(out_blend)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)

    return {
        "rbxm": os.path.abspath(rbxm_path),
        "out": out_abs,
        "objects": total_objects,
        "tris": total_tris,
        "map_center_blender": [round(center.x, 2), round(center.y, 2), round(center.z, 2)],
        "spawn_blender": [round(spawn_blender.x, 2), round(spawn_blender.y, 2), round(spawn_blender.z, 2)],
        **counts,
    }


def _parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rbxm", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    result = import_rbxm_to_blend(args.rbxm, args.out)
    print(json.dumps(result))
