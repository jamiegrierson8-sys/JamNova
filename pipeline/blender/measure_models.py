"""Measure how models are built: bevels, detail density, shading, construction (JamNova).

Headless:  blender -b --factory-startup --python measure_models.py -- --out stats.json file1.fbx file2.glb ...

Used two ways: on reference models, to learn what good work measures like, and on our own
exports, to compare against those numbers (`bin/jamnova measure`). Files are imported and read
only: nothing is saved or converted. Every figure is a ratio of the model's longest dimension
(L), so models of any scale compare directly.

Per model:
  dims, tris, parts            size, triangle count, object count
  islands, tiers               connected pieces and how many are primary (> 0.5 L across),
                               secondary (0.15-0.5 L) and tertiary (< 0.15 L)
  density                      triangles per L^2 of surface: how finely the surface is cut
  edge mix                     share of edge length that is flat (< 5 deg), curve (5-25),
                               soft (25-50), firm (50-75) and hard (> 75 deg)
  raw_hard                     share of the feature edges (> 25 deg) left as raw ~90 deg corners
  bevel                        chamfer strips: width / L and width / the middle dimension of the
                               piece they are on (median, upper quartile), and the angle each
                               strip turns, so one-segment and multi-segment bevels separate
  ring_sides                   the commonest side counts of round forms
  smooth, custom_normals       shading
"""
import argparse
import json
import math
import os
import sys
from collections import Counter

import bmesh
import bpy
from mathutils import Vector


def import_file(path):
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise ValueError(f"unsupported file type: {ext}")
    return [o for o in bpy.data.objects if o not in before]


def clear(objects):
    for o in objects:
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(data, bpy.types.Mesh) and data.users == 0:
            bpy.data.meshes.remove(data)


def pct(values, weights, q):
    pairs = sorted(zip(values, weights))
    total = sum(w for _, w in pairs)
    if not total:
        return 0.0
    run = 0.0
    for v, w in pairs:
        run += w
        if run >= total * q:
            return v
    return pairs[-1][0]


def measure(objects):
    meshes = [o for o in objects if o.type == "MESH"]
    bpy.context.view_layer.update()
    bm = bmesh.new()
    smooth = polys = 0
    custom = False
    for o in meshes:
        mesh = o.data
        polys += len(mesh.polygons)
        smooth += sum(1 for p in mesh.polygons if p.use_smooth)
        custom = custom or bool(getattr(mesh, "has_custom_normals", False))
        tmp = mesh.copy()
        tmp.transform(o.matrix_world)
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    # importers split vertices along hard edges and seams; weld so edges know both their faces
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    if sum(1 for f in bm.faces if len(f.verts) == 3) > 0.6 * len(bm.faces):
        # triangulated export (GLB): pair flat triangles back into quads so strips can be found
        bmesh.ops.join_triangles(bm, faces=bm.faces[:], angle_face_threshold=0.02, angle_shape_threshold=0.9)
    bm.normal_update()
    if not bm.faces:
        bm.free()
        return None

    lo = Vector((min(v.co[i] for v in bm.verts) for i in range(3)))
    hi = Vector((max(v.co[i] for v in bm.verts) for i in range(3)))
    dims = hi - lo
    L = max(dims) or 1.0
    area = sum(f.calc_area() for f in bm.faces)
    tris = sum(len(f.verts) - 2 for f in bm.faces)

    # ---- edges by dihedral angle
    bins = {"flat": 0.0, "curve": 0.0, "soft": 0.0, "firm": 0.0, "hard": 0.0}
    angle = {}
    peaks = Counter()
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        a = math.degrees(e.calc_face_angle(0.0))
        angle[e] = a
        length = e.calc_length()
        key = "flat" if a < 5 else "curve" if a < 25 else "soft" if a < 50 else "firm" if a < 75 else "hard"
        bins[key] += length
        if 12 <= a <= 62:
            peaks[round(360 / a)] += length
    total_len = sum(bins.values()) or 1.0
    feature = bins["soft"] + bins["firm"] + bins["hard"]

    # ---- connected pieces and their size tiers
    seen, sizes, piece = set(), [], {}
    for start in bm.faces:
        if start in seen:
            continue
        stack, verts, faces = [start], set(), []
        seen.add(start)
        while stack:
            f = stack.pop()
            faces.append(f)
            verts.update(f.verts)
            for edge in f.edges:
                for g in edge.link_faces:
                    if g not in seen:
                        seen.add(g)
                        stack.append(g)
        a = Vector((min(v.co[i] for v in verts) for i in range(3)))
        b = Vector((max(v.co[i] for v in verts) for i in range(3)))
        extent = sorted(b - a)
        sizes.append(extent[2] / L)
        for f in faces:
            piece[f] = extent[1] or extent[2]      # the piece's middle dimension: its "thickness" for bevel purposes
    sizes.sort(reverse=True)


    # ---- chamfer strips: quads whose two opposite edges both turn 15-75 degrees
    widths, turns, weights, relative = [], [], [], []
    for f in bm.faces:
        if len(f.verts) != 4:
            continue
        e = f.edges
        for a, b, c, d in ((e[0], e[2], e[1], e[3]), (e[1], e[3], e[0], e[2])):
            ta, tb = angle.get(a), angle.get(b)
            if ta is None or tb is None or not (15 <= ta <= 75 and 15 <= tb <= 75):
                continue
            width = (c.calc_length() + d.calc_length()) / 2
            length = (a.calc_length() + b.calc_length()) / 2
            if width > length * 1.5 or width > 0.2 * L:
                continue
            widths.append(width / L)
            relative.append(width / piece[f])
            turns.append((ta + tb) / 2)
            weights.append(length)
            break

    result = {
        "dims": [round(x, 3) for x in dims],
        "tris": tris,
        "parts": len(meshes),
        "islands": len(sizes),
        "tiers": [sum(1 for s in sizes if s > 0.5), sum(1 for s in sizes if 0.15 <= s <= 0.5),
                  sum(1 for s in sizes if s < 0.15)],
        "smallest_island": round(sizes[-1], 3),
        "density": round(tris / (area / (L * L)), 1),
        "edge_mix": {k: round(v / total_len, 3) for k, v in bins.items()},
        "raw_hard": round(bins["hard"] / feature, 3) if feature else 0.0,
        "bevel": {
            "strips": len(widths),
            "width_median": round(pct(widths, weights, 0.5), 4),
            "width_q75": round(pct(widths, weights, 0.75), 4),
            "of_piece_median": round(pct(relative, weights, 0.5), 3),
            "of_piece_q75": round(pct(relative, weights, 0.75), 3),
            "turn_median": round(pct(turns, weights, 0.5), 1),
        },
        "ring_sides": [n for n, _ in peaks.most_common(3)],
        "smooth": round(smooth / polys, 2) if polys else 0.0,
        "custom_normals": custom,
    }
    bm.free()
    return result


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(prog="measure_models")
    ap.add_argument("--out", required=True)
    ap.add_argument("files", nargs="+")
    args = ap.parse_args(argv)
    clear(list(bpy.data.objects))
    report, failed = {}, {}
    for path in args.files:
        name = os.path.basename(path)
        if name in report or name in failed:          # same file name in two folders
            name = os.path.join(os.path.basename(os.path.dirname(path)), name)
        try:
            objects = import_file(path)
            stats = measure(objects)
            clear(objects)
            if stats:
                report[name] = stats
        except Exception as exc:                      # one bad file should not stop a batch
            failed[name] = str(exc)
    with open(args.out, "w") as fh:
        json.dump({"models": report, "failed": failed}, fh, indent=1)
    print(f"[measure_models] {len(report)} measured, {len(failed)} failed -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
