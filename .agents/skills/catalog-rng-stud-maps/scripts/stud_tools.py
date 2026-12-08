"""Stud-style map utilities for Blender 5.3 (Catalog RNG / Roblox).

Supports both live MCP execution (`import stud_tools`) and headless CLI:
  blender -b -P stud_tools.py -- --cmd setup --mode studs
  blender -b f.blend -P stud_tools.py -- --cmd uv_box --objects SM_Wall --studs-per-tile 1.0 --save out.blend
  blender -b -P stud_tools.py -- --cmd highpoly_tile --grid 2 --save assets/blend/map/stud_tile.blend
  blender -b f.blend -P stud_tools.py -- --cmd top_studs --object LP_StudTile --spacing 1.0 --save out.blend
"""

import argparse
import json
import math
import sys

import bmesh
import bpy
from mathutils import Vector


def _ensure_collection(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def _link_only_to(ob, col):
    for c in list(ob.users_collection):
        c.objects.unlink(ob)
    col.objects.link(ob)


def _create_box_mesh(name, size_xyz, center_xyz, col, display_type="WIRE"):
    sx, sy, sz = size_xyz
    cx, cy, cz = center_xyz
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * sx + cx
        v.co.y = v.co.y * sy + cy
        v.co.z = v.co.z * sz + cz

    old = bpy.data.objects.get(name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.display_type = display_type
    ob.hide_render = True
    col.objects.link(ob)
    return ob


def setup_stud_scene(mode="studs", add_r6_ref=True):
    """Configure units for stud modeling ('studs' = 1 unit/stud, 'metric' = 0.28 m/stud) + R6 ref."""
    scene = bpy.context.scene
    mode_norm = str(mode).strip().lower()
    if mode_norm == "studs":
        scene.unit_settings.system = "NONE"
        scene.unit_settings.scale_length = 1.0
        unit_scale = 1.0
    elif mode_norm == "metric":
        scene.unit_settings.system = "METRIC"
        scene.unit_settings.scale_length = 1.0
        unit_scale = 0.28
    else:
        raise ValueError(f"Unsupported mode {mode!r}; expected 'studs' or 'metric'")

    created = []
    if add_r6_ref:
        col = _ensure_collection("COL_Reference")
        u = unit_scale
        # Standard R6 proportions: 5 studs tall (legs 2, torso 2, head 1), 4 studs wide
        parts = [
            ("REF_R6_LeftLeg", (1.0 * u, 1.0 * u, 2.0 * u), (-0.5 * u, 0.0, 1.0 * u)),
            ("REF_R6_RightLeg", (1.0 * u, 1.0 * u, 2.0 * u), (0.5 * u, 0.0, 1.0 * u)),
            ("REF_R6_Torso", (2.0 * u, 1.0 * u, 2.0 * u), (0.0, 0.0, 3.0 * u)),
            ("REF_R6_LeftArm", (1.0 * u, 1.0 * u, 2.0 * u), (-1.5 * u, 0.0, 3.0 * u)),
            ("REF_R6_RightArm", (1.0 * u, 1.0 * u, 2.0 * u), (1.5 * u, 0.0, 3.0 * u)),
            ("REF_R6_Head", (1.2 * u, 1.2 * u, 1.0 * u), (0.0, 0.0, 4.5 * u)),
        ]
        for pname, size_xyz, center_xyz in parts:
            _create_box_mesh(pname, size_xyz, center_xyz, col, display_type="WIRE")
            created.append(pname)

    return {
        "mode": mode_norm,
        "unit_system": scene.unit_settings.system,
        "stud_in_blender_units": unit_scale,
        "r6_height_units": round(5.0 * unit_scale, 4),
        "r6_ref_objects": created,
    }


def apply_stud_uv_box(objects=None, studs_per_tile=1.0, uv_layer_name="UVMap", unit_scale=1.0):
    """Apply distortion-free 1:1 stud box UV projection so 1.0 UV unit == studs_per_tile studs."""
    if studs_per_tile <= 0 or unit_scale <= 0:
        raise ValueError("studs_per_tile and unit_scale must be > 0")

    if objects:
        targets = [bpy.data.objects[n] for n in objects if n in bpy.data.objects and bpy.data.objects[n].type == "MESH"]
    else:
        targets = [o for o in bpy.context.selected_objects if o.type == "MESH"]

    tile_len = float(studs_per_tile) * float(unit_scale)
    report = {}

    for ob in targets:
        me = ob.data
        unapplied = (
            any(abs(s - 1.0) > 1e-4 for s in ob.scale)
            or any(abs(r) > 1e-4 for r in ob.rotation_euler)
        )
        bm = bmesh.new()
        bm.from_mesh(me)
        uv_layer = bm.loops.layers.uv.get(uv_layer_name) or bm.loops.layers.uv.new(uv_layer_name)

        rot_scale = ob.matrix_world.to_3x3()
        for f in bm.faces:
            n = (rot_scale @ f.normal)
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for loop in f.loops:
                p = ob.matrix_world @ loop.vert.co
                if ax >= ay and ax >= az:
                    u, v = p.y / tile_len, p.z / tile_len
                elif ay >= ax and ay >= az:
                    u, v = p.x / tile_len, p.z / tile_len
                else:
                    u, v = p.x / tile_len, p.y / tile_len
                loop[uv_layer].uv = (u, v)

        bm.to_mesh(me)
        bm.free()
        if uv_layer_name in me.uv_layers:
            me.uv_layers.active = me.uv_layers[uv_layer_name]
        me.update()
        report[ob.name] = {
            "faces": len(me.polygons),
            "uv_layer": uv_layer_name,
            "studs_per_tile": studs_per_tile,
            "unapplied_transform_warning": unapplied,
        }

    return {"objects": report, "count": len(report)}


def _add_beveled_stud(bm, cx, cy, z_base, radius, height, bevel_w, segments):
    """Build one clean cylindrical stud with a top bevel ring inside `bm`."""
    bw = min(bevel_w, radius * 0.35, height * 0.45)
    r_inner = max(radius - bw, radius * 0.2)
    z_mid = z_base + max(height - bw, height * 0.5)
    z_top = z_base + height

    rings = []
    for z, r in ((z_base, radius), (z_mid, radius), (z_top, r_inner)):
        ring = []
        for s in range(segments):
            ang = 2.0 * math.pi * s / segments
            ring.append(bm.verts.new((cx + math.cos(ang) * r, cy + math.sin(ang) * r, z)))
        rings.append(ring)

    for r0, r1 in ((rings[0], rings[1]), (rings[1], rings[2])):
        for s in range(segments):
            sn = (s + 1) % segments
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.smooth = True

    top_center = bm.verts.new((cx, cy, z_top))
    for s in range(segments):
        sn = (s + 1) % segments
        f = bm.faces.new((rings[2][s], rings[2][sn], top_center))
        f.smooth = False


def create_stud_tile_highpoly(
    grid_n=2,
    stud_diameter=0.64,
    stud_height=0.18,
    bevel_width=0.025,
    base_thickness=0.25,
    name="HP_StudTile",
    low_name="LP_StudTile",
    unit_scale=1.0,
):
    """Create a tileable grid_n x grid_n high-poly stud tile + matching UV'd LP plane for baking."""
    if grid_n < 1:
        raise ValueError("grid_n must be >= 1")

    col = _ensure_collection("COL_Map_Geo")
    u = float(unit_scale)
    span = float(grid_n) * u
    half = span * 0.5
    radius = float(stud_diameter) * 0.5 * u
    height = float(stud_height) * u
    bevel_w = float(bevel_width) * u
    thick = float(base_thickness) * u

    bm = bmesh.new()
    # Base slab from -half..+half in XY, -thick..0 in Z
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= span
        v.co.y *= span
        v.co.z = (v.co.z - 0.5) * thick

    for i in range(grid_n):
        for j in range(grid_n):
            cx = ((i + 0.5) - grid_n * 0.5) * u
            cy = ((j + 0.5) - grid_n * 0.5) * u
            _add_beveled_stud(bm, cx, cy, 0.0, radius, height, bevel_w, segments=24)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    for existing in (name, low_name):
        old = bpy.data.objects.get(existing)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)

    me_hp = bpy.data.meshes.new(name)
    bm.to_mesh(me_hp)
    bm.free()
    me_hp.calc_loop_triangles()
    ob_hp = bpy.data.objects.new(name, me_hp)
    col.objects.link(ob_hp)

    # Low-poly bake target plane at Z=0 with exact 0..1 UVs
    bm_lp = bmesh.new()
    v0 = bm_lp.verts.new((-half, -half, 0.0))
    v1 = bm_lp.verts.new((half, -half, 0.0))
    v2 = bm_lp.verts.new((half, half, 0.0))
    v3 = bm_lp.verts.new((-half, half, 0.0))
    f_lp = bm_lp.faces.new((v0, v1, v2, v3))
    uv_layer = bm_lp.loops.layers.uv.new("UVMap")
    uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
    for loop, uv in zip(f_lp.loops, uvs):
        loop[uv_layer].uv = uv

    me_lp = bpy.data.meshes.new(low_name)
    bm_lp.to_mesh(me_lp)
    bm_lp.free()
    me_lp.calc_loop_triangles()
    ob_lp = bpy.data.objects.new(low_name, me_lp)
    col.objects.link(ob_lp)

    return {
        "highpoly": ob_hp.name,
        "lowpoly": ob_lp.name,
        "grid": f"{grid_n}x{grid_n}",
        "studs_count": grid_n * grid_n,
        "hp_tris": len(me_hp.loop_triangles),
        "lp_tris": len(me_lp.loop_triangles),
    }


def _point_in_poly_2d(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def _dist_point_segment_2d(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - bx, py - by)
    t = c1 / c2
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def _min_edge_distance_2d(px, py, poly):
    best = float("inf")
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        d = _dist_point_segment_2d(px, py, ax, ay, bx, by)
        if d < best:
            best = d
    return best


def generate_top_studs_mesh(
    obj_name,
    spacing=1.0,
    stud_diameter=0.64,
    stud_height=0.18,
    bevel_width=0.02,
    segments=12,
    out_name=None,
):
    """Populate 3D studs onto upward-facing horizontal surfaces of `obj_name` aligned to grid."""
    src = bpy.data.objects.get(obj_name)
    if src is None or src.type != "MESH":
        raise ValueError(f"Mesh object {obj_name!r} not found")
    if spacing <= 0:
        raise ValueError("spacing must be > 0")

    dg = bpy.context.evaluated_depsgraph_get()
    ob_eval = src.evaluated_get(dg)
    me_eval = ob_eval.to_mesh()

    radius = float(stud_diameter) * 0.5
    margin = float(stud_diameter) * 0.48
    mw = ob_eval.matrix_world
    rot = mw.to_3x3()

    centers = []
    seen = set()

    try:
        for poly in me_eval.polygons:
            n_world = (rot @ poly.normal).normalized()
            if n_world.z <= 0.95:
                continue
            pts_w = [mw @ me_eval.vertices[vi].co for vi in poly.vertices]
            poly_2d = [(p.x, p.y) for p in pts_w]
            xs = [p[0] for p in poly_2d]
            ys = [p[1] for p in poly_2d]
            z_plane = sum(p.z for p in pts_w) / len(pts_w)

            gx0 = math.floor(min(xs) / spacing)
            gx1 = math.floor(max(xs) / spacing)
            gy0 = math.floor(min(ys) / spacing)
            gy1 = math.floor(max(ys) / spacing)

            for gx in range(gx0, gx1 + 1):
                cx = (gx + 0.5) * spacing
                for gy in range(gy0, gy1 + 1):
                    cy = (gy + 0.5) * spacing
                    if _point_in_poly_2d(cx, cy, poly_2d) and _min_edge_distance_2d(cx, cy, poly_2d) >= margin:
                        key = (round(cx, 4), round(cy, 4), round(z_plane, 4))
                        if key not in seen:
                            seen.add(key)
                            centers.append((cx, cy, z_plane))
    finally:
        ob_eval.to_mesh_clear()

    bm = bmesh.new()
    for cx, cy, z in centers:
        _add_beveled_stud(bm, cx, cy, z, radius, float(stud_height), float(bevel_width), segments=int(segments))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    target_name = out_name or f"SM_{src.name}_Studs"
    old = bpy.data.objects.get(target_name)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)

    me_out = bpy.data.meshes.new(target_name)
    bm.to_mesh(me_out)
    bm.free()
    me_out.calc_loop_triangles()

    ob_out = bpy.data.objects.new(target_name, me_out)
    target_col = src.users_collection[0] if src.users_collection else _ensure_collection("COL_Map_Geo")
    target_col.objects.link(ob_out)

    return {
        "source": src.name,
        "output": ob_out.name,
        "studs_count": len(centers),
        "verts": len(me_out.vertices),
        "tris": len(me_out.loop_triangles),
    }


def _parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cmd", required=True, choices=["setup", "uv_box", "highpoly_tile", "top_studs"])
    p.add_argument("--mode", default="studs", choices=["studs", "metric"])
    p.add_argument("--no-r6-ref", action="store_true")
    p.add_argument("--objects", nargs="+")
    p.add_argument("--object")
    p.add_argument("--studs-per-tile", type=float, default=1.0)
    p.add_argument("--unit-scale", type=float, default=1.0)
    p.add_argument("--grid", type=int, default=2)
    p.add_argument("--spacing", type=float, default=1.0)
    p.add_argument("--stud-diameter", type=float, default=0.64)
    p.add_argument("--stud-height", type=float, default=0.18)
    p.add_argument("--segments", type=int, default=12)
    p.add_argument("--out-name")
    p.add_argument("--save")
    return p.parse_args(argv)


def main():
    args = _parse_args()
    if args.cmd == "setup":
        res = setup_stud_scene(mode=args.mode, add_r6_ref=not args.no_r6_ref)
    elif args.cmd == "uv_box":
        res = apply_stud_uv_box(objects=args.objects, studs_per_tile=args.studs_per_tile, unit_scale=args.unit_scale)
    elif args.cmd == "highpoly_tile":
        res = create_stud_tile_highpoly(
            grid_n=args.grid,
            stud_diameter=args.stud_diameter,
            stud_height=args.stud_height,
            unit_scale=args.unit_scale,
        )
    else:
        res = generate_top_studs_mesh(
            obj_name=args.object,
            spacing=args.spacing,
            stud_diameter=args.stud_diameter,
            stud_height=args.stud_height,
            segments=args.segments,
            out_name=args.out_name,
        )

    if args.save:
        bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(args.save))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
