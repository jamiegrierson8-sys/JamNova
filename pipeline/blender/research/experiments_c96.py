"""C96 research: controlled comparisons, the existing construction beside a proposed one, built
from the same inputs, drawn from the same angles in the same light.

    blender -b --python pipeline/blender/research/experiments_c96.py -- OUTDIR [names...]

Research only. It reads approved exports and imports the toolkit read-only; every proposed
construction lives in this file. It writes pictures and numbers to OUTDIR and nothing else.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(BL))
for p in (HERE, BL, os.path.join(BL, "builds")):
    if p not in sys.path:
        sys.path.insert(0, p)
import bmesh                    # noqa: E402
import bpy                      # noqa: E402
import numpy as np              # noqa: E402
from mathutils import Vector    # noqa: E402

import jamnova_kit as kit       # noqa: E402
import jamnova_soft as F        # noqa: E402
import topo_c96 as T            # noqa: E402

_src = open(os.path.join(BL, "ref_study.py")).read().rsplit("\nmain()", 1)[0]
R = {"__file__": os.path.join(BL, "ref_study.py"), "__name__": "ref_study"}
exec(compile(_src, "ref_study.py", "exec"), R)
shots, sheet = R["shots"], R["_sheet"]

OUT = sys.argv[sys.argv.index("--") + 1]
ONLY = sys.argv[sys.argv.index("--") + 2:]
SCRATCH = os.path.join(OUT, "_scratch")
os.makedirs(SCRATCH, exist_ok=True)
RESULTS = {}


# --------------------------------------------------------------------------- shared
def obj(name, thing):
    piece = thing if isinstance(thing, kit.Piece) else (thing.piece() if hasattr(thing, "piece") else kit.Piece.of(thing))
    mesh, _ = kit.to_mesh(name, [piece])
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    kit.bake_weighted_normals([ob])
    return ob


def tris(obs):
    return sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons)


def verts(obs):
    """Vertices a GLB would store: one per distinct position, normal and UV."""
    n = 0
    for o in obs:
        me = o.data
        uv = me.uv_layers.active.data if me.uv_layers.active else None
        keys = set()
        for i, l in enumerate(me.loops):
            nn = me.corner_normals[i].vector
            u = tuple(round(c, 5) for c in uv[i].uv) if uv else ()
            keys.add((l.vertex_index, round(nn.x, 3), round(nn.y, 3), round(nn.z, 3)) + u)
        n += len(keys)
    return n


def frame_of(obs):
    lo = np.min([np.array(o.matrix_world) @ np.array([*v, 1.0]) for o in obs for v in o.bound_box], axis=0)[:3]
    hi = np.max([np.array(o.matrix_world) @ np.array([*v, 1.0]) for o in obs for v in o.bound_box], axis=0)[:3]
    return (lo + hi) / 2.0, float(np.linalg.norm(hi - lo)) / 2.0 * 1.05


def diff(a, b):
    """Mean and 99th-percentile difference (0-255) over pixels either picture covers."""
    d = np.abs(a - b).max(axis=2) * 255.0
    cover = (np.abs(a - np.array(R["BACKDROP"])).max(axis=2) > 0.01) | (np.abs(b - np.array(R["BACKDROP"])).max(axis=2) > 0.01)
    d = d[cover] if cover.any() else d.ravel()
    return round(float(d.mean()), 2), round(float(np.percentile(d, 99)), 1)


def compare(tag, pairs, colour="SINGLE", light="STUDIO", views=("three_quarter",), size=480, close=None, small=96):
    """pairs: [(label, [objects]), ...] drawn in one frame: for each, the form close, its wire,
    and the form at gameplay size; then the differences from the first."""
    centre, radius = frame_of(pairs[0][1])
    if close:
        centre, radius = close
    rows, labels, nums = [], [], []
    base = None
    for label, obs in pairs:
        row, lab = [], []
        for v in views:
            img = shots(obs, [v], size, centre, radius, SCRATCH, colour, light)[0]
            row.append(img); lab.append("%s  %d tris" % (label, tris(obs)))
        row.append(shots(obs, [views[0]], size, centre, radius, SCRATCH, wire=True)[0]); lab.append("wire")
        tiny = shots(obs, [views[0]], small, centre, radius, SCRATCH, colour, light)[0]
        big = np.kron(tiny, np.ones((size // small, size // small, 1)))[:size, :size]
        row.append(big); lab.append("gameplay size (x%d)" % (size // small))
        if base is None:
            base = (row[0], tiny)
            d = (0.0, 0.0), (0.0, 0.0)
        else:
            d = diff(base[0], row[0]), diff(base[1], tiny)
        nums.append(dict(label=label, triangles=tris(obs), glb_vertices=verts(obs),
                         diff_close_mean_p99=d[0], diff_gameplay_mean_p99=d[1]))
        rows.append(row); labels.append(lab)
    sheet(rows, labels, os.path.join(OUT, tag + ".png"))
    RESULTS[tag] = nums
    for n in nums:
        print("EXP %-14s %-44s tris %6d  verts %6d  diff close %s gameplay %s" % (
            tag, n["label"], n["triangles"], n["glb_vertices"], n["diff_close_mean_p99"], n["diff_gameplay_mean_p99"]))


def clear():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)


# --------------------------------------------------------------------------- proposed constructions
def planar_merge(ob, angle=0.05):
    """EXACT: merge every flat region into one face and re-triangulate it. On a mesh as a GLB
    stores it (split at every hard edge and UV seam) nothing is merged across a seam or a hard
    edge, so the shading and the texture stay as they were. Removes the vertices inside flats."""
    # A bmesh round trip forgets custom normals. On a mesh split as a GLB stores it each vertex
    # has exactly one normal, and the merge only removes vertices inside flats, so every vertex
    # that survives keeps its own normal back. (A nearest-face transfer is not exact: at a hard
    # edge two faces lie on the same spot and it may pick the wrong one.)
    me = ob.data
    vn = [tuple(me.corner_normals[i].vector) for i in range(len(me.loops))]
    per_vert = [None] * len(me.vertices)
    for i, l in enumerate(me.loops):
        per_vert[l.vertex_index] = vn[i]
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.verts.layers.float_vector.new("jn_normal")
    for v in bm.verts:
        v[lay] = per_vert[v.index] or (0.0, 0.0, 1.0)
    bm.normal_update()
    for v in bm.verts:                     # flat in shading too, or the vertex stays (see topo_c96)
        if any(Vector(v[lay]).angle(f.normal, 0.0) > math.radians(0.25) for f in v.link_faces):
            for e in v.link_edges:
                e.smooth = False
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(angle), use_dissolve_boundaries=False,
                             verts=bm.verts[:], edges=bm.edges[:], delimit={"SEAM", "SHARP", "UV", "MATERIAL"})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.verts.index_update()
    for e in bm.edges:                     # the flags were only a fence for the merge
        e.smooth = True
    keep = [tuple(v[lay]) for v in bm.verts]
    bm.verts.layers.float_vector.remove(lay)
    bm.to_mesh(me)
    bm.free()
    me.normals_split_custom_set_from_vertices(keep)
    me.update()
    return ob


def simplify_path(points, tol, closed=False, keep=()):
    """Douglas-Peucker on a 3D path: keep a point only where leaving it out would move the line
    more than `tol` (a straight run needs only its ends; a bend keeps what it needs). `keep` are
    indices held regardless (where the section or the scale changes)."""
    P = [Vector(p) for p in points]
    n = len(P)
    hold = set(keep) | {0, n - 1}

    def rec(a, b):
        if b <= a + 1:
            return
        ab = P[b] - P[a]
        L = ab.length
        worst, at = -1.0, None
        for i in range(a + 1, b):
            ap = P[i] - P[a]
            d = (ap - ab * (ap.dot(ab) / (L * L))).length if L > 1e-12 else ap.length
            if d > worst:
                worst, at = d, i
        if worst > tol:
            hold.add(at)
            rec(a, at); rec(at, b)

    idx = sorted(hold)
    for a, b in zip(idx, idx[1:]):
        rec(a, b)
    if closed:                                   # a closed loop: also test the run back to the start
        rec(max(hold), n - 1)
    return [tuple(P[i]) for i in sorted(hold)]


def sides_for(radius, distance=3.0, error_px=0.5, fov=70.0, lines=1080):
    """Sides for a round of this radius so its outline is within `error_px` of a true circle
    seen from `distance` studs: the sagitta r(1 - cos(pi/n)) against the pixel size there."""
    stud_px = lines / (2.0 * distance * math.tan(math.radians(fov) / 2.0))
    e = error_px / stud_px
    if e >= radius:
        return 3
    return max(3, math.ceil(math.pi / math.acos(1.0 - e / radius)))


def rounded_rect_path(w, d, r, z=0.0, segs=3):
    out = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(segs + 1):
            a = math.radians(a0 + 90 * k / segs)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return out


# --------------------------------------------------------------------------- experiments
def e1_sweep():
    """Piping round a seat: the spline's points (levels 3) carry a ring each, straight runs too."""
    path = F.spline(rounded_rect_path(2.0, 2.0, 0.25, 0.4), closed=True, levels=3)
    t0 = time.time()
    a = obj("welt_now", F.sweep(path, F.circle(0.034, 5), closed=True))
    t1 = time.time()
    lean = simplify_path(path, 0.0015, closed=True)
    b = obj("welt_lean", F.sweep(lean, F.circle(0.034, 5), closed=True))
    t2 = time.time()
    seat = obj("seat", kit.slab(kit.UP, kit.rrect(0, 0, 2.0, 2.0, 0.25), 0.0, 0.4, front=0.06, segs=2))
    print("EXP e1 path points %d -> %d; build %.3fs / %.3fs" % (len(path), len(lean), t1 - t0, t2 - t1))
    c = (np.array((0.75, -0.75, 0.4)), 0.45)
    compare("e1-sweep-welt", [("existing: ring at every spline point", [a]), ("proposed: rings where the path bends", [b])], close=c)
    compare("e1-sweep-welt-whole", [("existing", [a, seat]), ("proposed", [b, seat])])
    clear()


def e2_pillow():
    """A boxed seat cushion at its defaults: the flat underside and band are subdivided with the
    top. Beside it the exact pass on the finished part, and the part as a constructor that left
    its flats ungridded would make it (lean_flats, below)."""
    s, _ = F.pillow(2.0, 2.0, 0.4, rounding=0.14, crown=0.10)
    a = obj("pillow_now", s)
    s2, _ = F.pillow(2.0, 2.0, 0.4, rounding=0.14, crown=0.10)
    b = planar_merge(obj("pillow_exact", s2))
    s3, _ = F.pillow(2.0, 2.0, 0.4, rounding=0.14, crown=0.10)
    c = lean_flats(obj("pillow_lean", s3))
    compare("e2-pillow", [("existing: pillow, levels 1", [a]), ("exact pass on the finished part", [b]),
                          ("flats not gridded (construction)", [c])], views=("three_quarter", "three_quarter_back"))
    clear()


def e3_rim():
    """A rounded rim: the kit's 2-segment bevel against `jamnova_lean.soft_chamfer` (one facet,
    soft borders, weighted normals; the packs' construction), with and without its `hold` ring,
    and the kit's machined chamfer. Same outline, same width."""
    import jamnova_lean as L
    ol = kit.rrect(0, 0, 2.0, 1.0, 0.2)
    a = obj("rim_bevel2", kit.slab(kit.UP, ol, 0.0, 0.12, front=0.04, segs=2))
    b = obj("rim_soft", L.soft_piece(L.soft_chamfer(kit.prism(kit.UP, ol, 0.0, 0.12), 0.04, kit.at(kit.UP, 0.12))))
    c = obj("rim_held", L.soft_piece(L.soft_chamfer(kit.prism(kit.UP, ol, 0.0, 0.12), 0.04, kit.at(kit.UP, 0.12), hold=0.03)))
    d = obj("rim_hard", kit.slab(kit.UP, ol, 0.0, 0.12, front=0.04, segs=1))
    close = (np.array((0.85, -0.35, 0.08)), 0.30)
    rows = [("existing: bevel, 2 segments", [a]), ("soft chamfer", [b]), ("soft chamfer, held", [c]),
            ("machined chamfer (hard borders)", [d])]
    compare("e3-rim", rows, close=close)
    compare("e3-rim-whole", rows)
    clear()


def e4_sides():
    """A knob of radius 0.15 at the side counts the kit's rules give and the screen rule gives."""
    rows = []
    for n in (8, 10, 12, 16, 24):
        ob = obj("knob%d" % n, kit.lathe(kit.UP, 0, 0, [(0.15, 0), (0.15, 0.08), (0.11, 0.12), (0, 0.12)], sides=n))
        rows.append(("%d sides" % n, [ob]))
    table = {}
    for r in (0.02, 0.05, 0.1, 0.15, 0.3, 0.6, 1.0, 2.0):
        table[r] = {d: sides_for(r, d) for d in (1.5, 3.0, 6.0, 20.0)}
    RESULTS["e4-sides-table"] = {str(k): v for k, v in table.items()}
    print("EXP e4 sides for 0.5 px (radius -> {distance: sides})", table)
    compare("e4-sides", rows, views=("top", "three_quarter"), close=(np.array((0, 0, 0.06)), 0.2))
    clear()


def _import(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before and o.type == "MESH"]


def e5_exact(slug, folder="assets/generated/blender"):
    """The exact planar pass on a finished, painted export: same texture, same normals."""
    path = os.path.join(ROOT, folder, slug, slug + ".glb")
    a = _import(path)
    b = _import(path)
    for o in b:
        o.location.x += 0.0
    t0 = time.time()
    for o in b:
        planar_merge(o)
    dt = time.time() - t0
    print("EXP e5 %s planar pass %.2fs" % (slug, dt))
    compare("e5-exact-" + slug, [("export as it is", a), ("flats merged, exactly", b)], colour="TEXTURE", light="STUDIO",
            views=("three_quarter", "three_quarter_back"))
    clear()


def e6_lossy(slug, folder="assets/roblox-ready", ratio=0.5):
    """For contrast: a general decimation of the same export, which is not exact."""
    path = os.path.join(ROOT, folder, slug, slug + ".glb")
    a = _import(path)
    b = _import(path)
    for o in b:
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio = ratio
        m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="d")
    c = _import(path)
    for o in c:
        planar_merge(o)
    compare("e6-lossy-" + slug, [("export as it is", a), ("flats merged, exactly", c), ("decimated to %d%%" % (ratio * 100), b)],
            colour="TEXTURE", light="STUDIO", views=("three_quarter",))
    clear()


def lean_flats(ob):
    """CONSTRUCTION: what a constructor would make if it put no rows inside a flat region:
    the part's flat regions (within 0.05 degrees, never across an edge the kit marked hard)
    merged before its normals are made, and the weighted normals then made as every build
    makes them. Stands in for a cushion or a moulded back that is not gridded where it is flat."""
    me = ob.data
    if "custom_normal" in me.attributes:
        me.attributes.remove(me.attributes["custom_normal"])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.05), use_dissolve_boundaries=False,
                             verts=bm.verts[:], edges=bm.edges[:], delimit={"SHARP"})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(me)
    bm.free()
    me.update()
    kit.bake_weighted_normals([ob])
    return ob


def e7_construction(name="chair_t05"):
    """An approved chair's source parts as built (nothing painted, nothing written), beside the
    same parts with their flat regions left ungridded."""
    import props_v1 as H
    mod = H.module(name)
    H.build(mod)
    a = H.objects(mod)
    b = []
    for o in a:
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        b.append(lean_flats(c))
    t0 = time.time()
    compare("e7-construction-" + name, [("existing construction", a), ("flats not gridded", b)],
            views=("three_quarter", "three_quarter_back"))
    biggest = sorted(zip(a, b), key=lambda xy: tris([xy[1]]) - tris([xy[0]]))[:2]
    for x, y in biggest:
        compare("e7-part-" + x.name, [("existing " + x.name, [x]), ("flats not gridded", [y])],
                views=("three_quarter", "three_quarter_back", "front"), size=400, small=80)
    per = []
    for x, y in zip(a, b):
        if tris([x]) != tris([y]):
            per.append((x.name, tris([x]), tris([y])))
    per.sort(key=lambda r: r[2] - r[1])
    RESULTS["e7-parts-" + name] = per
    for n, t, u in per[:10]:
        print("EXP e7 part %-28s %6d -> %6d" % (n, t, u))
    clear()


def lean_object(ob, flats=True, tolerance=None, angle=4.0):
    """C97: a built part's loops dissolved (and flats merged) before its normals are made again,
    as `jamnova_lean.lean` does inside a build."""
    import jamnova_lean as L
    me = ob.data
    if "custom_normal" in me.attributes:
        me.attributes.remove(me.attributes["custom_normal"])
    bm = bmesh.new()
    bm.from_mesh(me)
    L.lean(bm, tolerance, angle, flats)
    bm.to_mesh(me)
    bm.free()
    me.update()
    kit.bake_weighted_normals([ob])
    return ob


def e8_lean(name):
    import props_v1 as H
    mod = H.module(name)
    H.build(mod)
    a = H.objects(mod)
    b, t0 = [], time.time()
    for o in a:
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        b.append(lean_object(c))
    print("EXP e8 %s lean in %.1fs" % (name, time.time() - t0))
    compare("c97-lean-" + name, [("existing construction", a), ("lean: loops and flats", b)],
            views=("three_quarter", "three_quarter_back"))
    per = sorted(((x.name, tris([x]), tris([y])) for x, y in zip(a, b)), key=lambda r: r[2] - r[1])
    RESULTS["c97-lean-parts-" + name] = per
    for n, t, u in per[:8]:
        print("EXP e8 part %-28s %6d -> %6d" % (n, t, u))
    clear()


ALL = {"e1": e1_sweep, "e2": e2_pillow, "e3": e3_rim, "e4": e4_sides,
       "e5": lambda: [e5_exact(s) for s in ("c93-hero-b-tubchair-v1", "chair-tier-05-v1", "chair-tier-10-v1")],
       "e6": lambda: e6_lossy("gaming-chair-v4"),
       "e7": lambda: [e7_construction(n) for n in ("chair_t05", "chair_t10")],
       "e8": lambda: [e8_lean(n) for n in ("chair_t05", "chair_t10", "c93_hero_b")]}
for name, fn in ALL.items():
    if not ONLY or name in ONLY:
        clear()
        fn()
with open(os.path.join(OUT, "experiments.json"), "w") as f:
    json.dump(RESULTS, f, indent=1, default=str)
