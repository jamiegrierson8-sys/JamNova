"""Where a mesh's geometry goes, for consideration (C96, C97). Read only: it changes nothing.

    import jamnova_topo as TP
    r = TP.measure(objects, "name"); print(TP.text(r))     in a build, on finished objects
    TP.glb_counts(objects)                                  triangles and vertices as a GLB stores them
    bin/jamnova topo SLUG|FILE|DIR                          on exports

Every figure is read from the mesh, never estimated, and every one is a place to look, never a
verdict: geometry that serves a silhouette, the light, a boundary, a deformation or a technical
purpose (a cut that lets the painter drop a buried face) is right however it scores here.

- triangles; vertices as a GLB stores them (one per position, normal and UV) and as welded
  positions, so the split factor and its causes (hard edges, UV seams) can be seen;
- every manifold edge by the angle its faces turn through, and whether the shading breaks
  there (hard) or flows (smooth);
- `planar_tris`: the count if every region flat in shape *and* in shading (vertex normals on
  the face normal) were one face, never across a hard edge or a seam: what an exact pass on
  this very mesh could take, with nothing in the picture changing;
- `flat_as_built`: the count if every region flat in shape alone were one face: what a
  constructor that laid no rows inside flats could have left out (its normals, made on the
  leaner mesh, would then keep the flat flat). The gap between the two is the weighted normals;
- `loops`: whole edge loops `jamnova_lean.dissolve_loops` could remove within half a pixel at
  3 studs and 4 degrees of shading (`loops_tris`, the count after), measured on a welded copy
  that keeps hard edges and seams;
- `oversampled`: smooth edges whose neighbourhood could take half the segments with an
  outline error under half a pixel at 5 studs (close) or 20 (gameplay), for a 1080-line screen
  and Roblox's default 70-degree view: where density may exceed what is seen;
- density: triangles per square stud on flat and on curved surface;
- defects: zero-area faces, redundant vertices, non-manifold and wire edges.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

PLANAR = math.radians(0.05)        # coplanar to within float noise: merging these is exact
SHADE_FLAT = math.radians(0.25)    # a vertex normal this close to its face normal shades flat
FOV = math.radians(70.0)
LINES = 1080


def px_per_stud(distance):
    return LINES / (2.0 * distance * math.tan(FOV / 2.0))


def _bm(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    return bm


def _loop_normals(ob):
    me = ob.data
    out = [None] * len(me.loops)
    for i, ln in enumerate(me.corner_normals):
        out[i] = Vector(ln.vector)
    return out


def measure(objects, name=None):
    total = {"name": name, "meshes": [], "triangles": 0, "verts_stored": 0, "verts_welded": 0,
             "planar_tris": 0}
    for ob in objects:
        r = measure_one(ob)
        total["meshes"].append(r)
        for k in ("triangles", "verts_stored", "verts_welded", "planar_tris"):
            total[k] += r[k]
    for k in ("edges", "oversampled", "density", "defects", "split_causes"):
        acc = {}
        for r in total["meshes"]:
            for kk, v in r[k].items():
                acc[kk] = acc.get(kk, 0) + v
        total[k] = acc
    t = max(total["triangles"], 1)
    total["planar_saving"] = round(1 - total["planar_tris"] / t, 3)
    total["split_factor"] = round(total["verts_stored"] / max(total["verts_welded"], 1), 2)
    return total


def measure_one(ob):
    me = ob.data
    me.calc_loop_triangles()
    tris = len(me.loop_triangles)
    stored = len(me.vertices)
    lnorm = _loop_normals(ob)
    uv = me.uv_layers.active.data if me.uv_layers.active else None

    # weld positions (a GLB stores a vertex per position, normal and UV); keep corner data by loop
    bm = _bm(ob)
    bm.verts.ensure_lookup_table()
    before = len(bm.verts)
    # record per-face corner normals and uvs before welding (face indices survive remove_doubles)
    fdata = {}
    for f in bm.faces:
        ls = [me.polygons[f.index].loop_start + k for k in range(len(f.loops))]
        fdata[f.index] = [(lnorm[i], tuple(uv[i].uv) if uv else None) for i in ls]
    fid = bm.faces.layers.int.new("fid")
    for f in bm.faces:
        f[fid] = f.index
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    welded = len(bm.verts)
    bm.faces.ensure_lookup_table()
    bm.edges.ensure_lookup_table()

    # corner normal / uv at a welded vertex of a face
    def at(f, v):
        k = [l.vert for l in f.loops].index(v)
        return fdata[f[fid]][k]

    # split causes: distinct normals and distinct uvs per welded vertex
    n_keys, uv_keys, both = set(), set(), set()
    for f in bm.faces:
        for l in f.loops:
            n, u = at(f, l.vert)
            nk = (l.vert.index, round(n.x, 3), round(n.y, 3), round(n.z, 3))
            uk = (l.vert.index, None if u is None else (round(u[0], 5), round(u[1], 5)))
            n_keys.add(nk); uv_keys.add(uk); both.add(nk + uk[1:])

    edges = {"hard": 0, "smooth_flat": 0, "smooth_<5": 0, "smooth_5-15": 0, "smooth_15-40": 0,
             "smooth_>40": 0, "seam": 0}
    over = {"close": 0, "gameplay": 0, "curved_smooth": 0}
    flat_area = curved_area = 0.0
    flat_tris = curved_tris = 0
    hard_edges = set()
    pc, pg = px_per_stud(5.0), px_per_stud(20.0)
    for e in bm.edges:
        if not e.is_manifold:
            continue
        f1, f2 = e.link_faces
        ang = f1.normal.angle(f2.normal, 0.0)
        hard = any((at(f1, v)[0] - at(f2, v)[0]).length > 0.02 for v in e.verts)
        seam = uv is not None and any(
            abs(at(f1, v)[1][0] - at(f2, v)[1][0]) + abs(at(f1, v)[1][1] - at(f2, v)[1][1]) > 1e-5 for v in e.verts)
        if seam:
            edges["seam"] += 1
        if hard:
            edges["hard"] += 1
            hard_edges.add(e)
            continue
        if ang < PLANAR:
            edges["smooth_flat"] += 1
            continue
        d = math.degrees(ang)
        edges["smooth_<5" if d < 5 else "smooth_5-15" if d < 15 else "smooth_15-40" if d < 40 else "smooth_>40"] += 1
        # chord across the edge: the faces' widths perpendicular to it
        L = max(e.calc_length(), 1e-9)
        w = (f1.calc_area() + f2.calc_area()) / L        # sum of the two half-widths times 2 / 2
        sag2 = (2 * w) * (2 * ang) / 8.0                   # sagitta with half the segments
        over["curved_smooth"] += 1
        if sag2 * pc < 0.5:
            over["close"] += 1
        if sag2 * pg < 0.5:
            over["gameplay"] += 1
    for f in bm.faces:
        a = f.calc_area()
        t = len(f.verts) - 2
        curved = any((not e.is_manifold) or (e not in hard_edges and e.link_faces[0].normal.angle(
            e.link_faces[1].normal, 0.0) >= PLANAR) for e in f.edges if len(e.link_faces) == 2)
        if curved:
            curved_area += a; curved_tris += t
        else:
            flat_area += a; flat_tris += t

    defects = {"zero_area": sum(1 for f in bm.faces if f.calc_area() < 1e-9),
               "redundant_verts": max(0, stored - len(both)),
               "non_manifold": sum(1 for e in bm.edges if len(e.link_faces) > 2),
               "boundary": sum(1 for e in bm.edges if len(e.link_faces) == 1),
               "wire": sum(1 for e in bm.edges if not e.link_faces)}

    # planar merge that keeps shading and texture exactly
    for e in bm.edges:
        e.smooth = e not in hard_edges
        e.seam = False
    if uv is not None:
        # mark UV seams so dissolve never crosses them
        for e in bm.edges:
            if e.is_manifold:
                f1, f2 = e.link_faces
                if any(abs(at(f1, v)[1][0] - at(f2, v)[1][0]) + abs(at(f1, v)[1][1] - at(f2, v)[1][1]) > 1e-5
                       for v in e.verts):
                    e.seam = True
            else:
                e.seam = True
    # flat in shading too: a vertex whose normal leans off its face (a weighted or smoothed
    # normal on a flat strip of a curved shell) shapes the shading there, so it stays
    for f in bm.faces:
        for v in f.verts:
            if at(f, v)[0].angle(f.normal, 0.0) > SHADE_FLAT:
                for e in v.link_edges:
                    e.smooth = False
    bmesh.ops.dissolve_limit(bm, angle_limit=PLANAR, use_dissolve_boundaries=False,
                               verts=bm.verts[:], edges=bm.edges[:], delimit={"SHARP", "SEAM"})
    planar = sum(len(f.verts) - 2 for f in bm.faces)
    bm.free()
    return {"object": ob.name, "triangles": tris, "verts_stored": stored, "verts_welded": welded,
            "split_causes": {"by_normal": len(n_keys), "by_uv": len(uv_keys), "by_both": len(both)},
            "planar_tris": planar, "edges": edges, "oversampled": over,
            "density": {"flat_tris": flat_tris, "flat_area": round(flat_area, 3),
                        "curved_tris": curved_tris, "curved_area": round(curved_area, 3)},
            "defects": defects}


def summary(r):
    e, o, d = r["edges"], r["oversampled"], r["density"]
    smooth = sum(v for k, v in e.items() if k.startswith("smooth"))
    return ("%-28s tris %6d  verts %6d/%6d (x%.2f)  planar-merge %6d (-%2.0f%%)  hard %5d  smooth %5d "
            "(flat %4d, <5deg %4d)  oversampled close %4.0f%% gameplay %4.0f%%  tris/stud2 flat %.1f curved %.1f" % (
                (r["name"] or "")[:28], r["triangles"], r["verts_stored"], r["verts_welded"], r["split_factor"],
                r["planar_tris"], 100 * r["planar_saving"], e["hard"], smooth, e["smooth_flat"], e["smooth_<5"],
                100 * o["close"] / max(o["curved_smooth"], 1), 100 * o["gameplay"] / max(o["curved_smooth"], 1),
                d["flat_tris"] / max(d["flat_area"], 1e-9), d["curved_tris"] / max(d["curved_area"], 1e-9)))


def flat_as_built(ob):
    """Triangles if each region flat in shape alone (0.05 degrees) were one face, never across a
    hard edge or a seam: what a construction without rows inside flats would have made."""
    bm = _welded(ob)
    bmesh.ops.dissolve_limit(bm, angle_limit=PLANAR, use_dissolve_boundaries=False,
                             verts=bm.verts[:], edges=bm.edges[:], delimit={"SHARP", "SEAM"})
    n = sum(len(f.verts) - 2 for f in bm.faces)
    bm.free()
    return n


def loops_after(ob, tolerance=None, angle=4.0):
    """(triangles, faces fewer) if `jamnova_lean.dissolve_loops` ran on a welded copy, hard edges
    kept and UV seams ignored (a part is built before it is unwrapped)."""
    import jamnova_lean as L
    bm = _welded(ob)
    for e in bm.edges:              # the painter unwraps after the build: seams do not hold a loop there
        e.seam = False
    before = len(bm.faces)
    L.dissolve_loops(bm, tolerance, angle)
    n = sum(len(f.verts) - 2 for f in bm.faces)
    removed = before - len(bm.faces)
    bm.free()
    return n, removed


def _welded(ob):
    """A copy welded by position, hard edges (corner normals that differ) marked sharp and UV
    seams marked as seams: the mesh as a modeller would see it before export split it."""
    me = ob.data
    lnorm = _loop_normals(ob)
    uv = me.uv_layers.active.data if me.uv_layers.active else None
    bm = _bm(ob)
    fdata = {}
    for f in bm.faces:
        ls = [me.polygons[f.index].loop_start + k for k in range(len(f.loops))]
        fdata[f.index] = [(lnorm[i], tuple(uv[i].uv) if uv else None) for i in ls]
    fid = bm.faces.layers.int.new("fid")
    for f in bm.faces:
        f[fid] = f.index
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)

    def at(f, v):                       # a face keeps its corners in order through the weld
        return fdata[f[fid]][[l.vert for l in f.loops].index(v)]

    for e in bm.edges:
        e.smooth, e.seam = True, False
        if not e.is_manifold:
            continue
        f1, f2 = e.link_faces
        for v in e.verts:
            a, b = at(f1, v), at(f2, v)
            if (a[0] - b[0]).length > 0.02:
                e.smooth = False
            if uv and (abs(a[1][0] - b[1][0]) + abs(a[1][1] - b[1][1])) > 1e-5:
                e.seam = True
    bm.faces.layers.int.remove(fid)
    bm.normal_update()
    return bm


def glb_counts(objects):
    """Triangles and vertices as a GLB export of these objects stores them (read back from the
    file's own accessors), with what Blender counts beside them."""
    import struct
    import tempfile
    sel = [o for o in bpy.context.scene.objects if o.select_get()]
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objects:
        o.select_set(True)
    path = os.path.join(tempfile.mkdtemp(prefix="jn_topo_"), "count.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_normals=True, export_texcoords=True, export_materials="NONE")
    for o in objects:
        o.select_set(False)
    for o in sel:
        o.select_set(True)
    with open(path, "rb") as f:
        f.read(12)
        n, _kind = struct.unpack("<II", f.read(8))
        doc = json.loads(f.read(n))
    os.remove(path)
    acc = doc["accessors"]
    tris = verts = 0
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            verts += acc[prim["attributes"]["POSITION"]]["count"]
            tris += acc[prim["indices"]]["count"] // 3 if "indices" in prim else acc[prim["attributes"]["POSITION"]]["count"] // 3
    blender = sum(len(p.vertices) - 2 for o in objects for p in o.data.polygons)
    return {"triangles": tris, "vertices": verts, "blender_triangles": blender}


def text(r):
    """A short reading of `measure`: figures to consider, never findings to fix."""
    e, o = r["edges"], r["oversampled"]
    t = max(r["triangles"], 1)
    lines = ["%s: %d triangles, %d GLB vertices (x%.2f of positions: hard edges and seams split them)" % (
        r["name"], r["triangles"], r["verts_stored"], r["split_factor"])]
    lines.append("  flat in shape, as built: %d (-%.0f%%) if no rows lay inside flats; exactly flat now: %d (-%.0f%%)" % (
        r.get("flat_as_built", t), 100 * (1 - r.get("flat_as_built", t) / t), r["planar_tris"], 100 * r["planar_saving"]))
    if "loops_tris" in r:
        lines.append("  edge loops: %d (-%.0f%%) with loops dissolved within half a pixel at 3 studs"
                     " (on a painted export removed faces cut most loops: read the build's parts, --module)" % (
                         r["loops_tris"], 100 * (1 - r["loops_tris"] / t)))
    lines.append("  curved edges that might take half the density: %.0f%% close (5 studs), %.0f%% at gameplay (20)" % (
        100 * o["close"] / max(o["curved_smooth"], 1), 100 * o["gameplay"] / max(o["curved_smooth"], 1)))
    lines.append("  places to look, not verdicts: a cut, a row or a ring may serve the outline, the light, a boundary or the painter")
    return "\n".join(lines)


def measure_full(objects, name=None, loops=True):
    """`measure`, with `flat_as_built` and (if `loops`) `loops_tris` added."""
    r = measure(objects, name)
    r["flat_as_built"] = sum(flat_as_built(o) for o in objects)
    if loops:
        r["loops_tris"] = sum(loops_after(o)[0] for o in objects)
    return r
