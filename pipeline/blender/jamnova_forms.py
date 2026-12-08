"""JamNova forms: modelled surfaces, beside the kit.

The kit (`jamnova_kit.py`) draws a part as a primitive: a prism, a turned shape, a box, and an asset as primitives
pushed into each other. That reads as an assembly. This module is the other half, asked for by C48: forms modelled as
one surface, whose features are made out of that surface and not set on it.

LEGACY EXPERIMENT (C48 to C50; judged by C49). Kept unchanged so that the form studies and camera versions 6 to 8
still rebuild. New work uses `jamnova_surface.py`, `jamnova_organic.py` and `jamnova_bake.py` (art/TOOLKIT.md).
Nothing here changes the kit; `builds/form_studies.py` shows each technique on a study piece. Everything returns a bmesh, so a form goes into `kit.Piece.of(...)` and is built, painted
and exported exactly as a kit part is.

    loops, sweep, shell,    a surface made of connected edge loops: from rings of points, along a path, or through
    quad_ball               cross-sections (profile-based construction; custom vertices and faces); an all-quad ball
    superellipse, resample  the sections those take: a box that is not a box, an outline with a given point count
    sculpt, bulge, ridge    move the surface itself: a brow, a cheekbone, a swelling, as part of one mesh
    slice, region,          add an edge loop where a feature must start; pick faces of a surface by where they are;
    to_circle               make a picked patch's border round
    recess                  inset a patch and push it in or out: a socket, a panel, a vent, a tooth, a boss, with its
                            wall and floor still part of the surface (inset and extrusion)
    tagger                  name what was made (vent, panel, socket) so paint follows the feature, not a guess
    tunnel                  join two holes through a form (bridging)
    weld                    boolean union of two solids, cleaned, with the seam turned into a fillet: a boss that
                            runs into its plate instead of standing on it
    subdivide, relax        Catmull-Clark with held (creased) edges; smoothing of chosen vertices only
    drape                   a poured or draped layer as one surface, its drips part of its hem

Added for C49 (the skull and chocolate cameras, sixth version; no verdict of its own, see art/REFERENCES.md). C49: "choose the appropriate
modelling technique for each individual form", so these serve looks first and are for the forms that gain from them:

    polar, rounded          a drawn outline as a silhouette: distance from a centre at any angle; corners eased
    caster                  where a ray meets a finished surface, so separate parts (teeth, a strap) are fitted to it
    to_outline              make a picked patch's border follow a drawn outline (a socket, a nose), not only a circle
    columns, pour           a poured layer with a rounded shoulder, a bead at its hem and drop-ended drips
    glaze_ring              the same over a ring (a doughnut): glaze from an inner to an outer hem, both beaded
    loops(wrap=True)        a surface whose last ring joins its first (a ring, a torus)

Added for C50 (the method draft, `jamnova_method.py`):

    seam                    a panel line cut into a smooth shell: two panels of one surface, told apart by a groove
"""
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import jamnova_kit as kit


# --------------------------------------------------------------------------- surfaces of connected loops
def loops(rings, start="cap", end="cap", wrap=False):
    """A closed-round surface through rings of points. Every ring becomes an edge loop round the form and every
    column an edge loop along it. Rings have one point count; a ring of a single point is a pole (the surface closes
    onto it in a fan). start / end: "cap" (a flat face over the ring), "open", or ignored at a pole; wrap joins
    the last ring to the first."""
    bm = bmesh.new()
    made = [[bm.verts.new(Vector(p)) for p in ring] for ring in rings]
    n = max(len(r) for r in made)
    assert all(len(r) in (1, n) for r in made), "every ring needs the same number of points (or one, for a pole)"
    for a, b in zip(made, made[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    if wrap:                                                    # the last ring joins the first: a closed tube of rings
        a, b = made[-1], made[0]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
        start = end = "open"
    if start == "cap" and len(made[0]) > 2:
        bm.faces.new(made[0])
    if end == "cap" and len(made[-1]) > 2:
        bm.faces.new(made[-1])
    closed = all(e.is_manifold for e in bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if closed and bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return bm


def resample(outline, count, turn=0.0):
    """A closed 2D outline as `count` points evenly spaced along its length, starting `turn` (0..1) of the way round."""
    pts = [Vector((x, y)) for x, y in outline]
    seg = [(pts[(i + 1) % len(pts)] - p).length for i, p in enumerate(pts)]
    total, out = sum(seg), []
    for k in range(count):
        d = ((k / count + turn) % 1.0) * total
        i = 0
        while d > seg[i] and i < len(seg) - 1:
            d -= seg[i]
            i += 1
        out.append(tuple(pts[i].lerp(pts[(i + 1) % len(pts)], d / seg[i] if seg[i] else 0.0)))
    return out


def superellipse(cx, cy, w, h, power=4.0, count=24, turn=0.0):
    """A section between an ellipse (power 2) and a rectangle (power 8 and up): the rounded box a casing is cut from.
    Sections of one `count` line up point for point, so a casing lofted through them does not twist."""
    out = []
    for k in range(count):
        t = 2 * math.pi * (k + 0.5) / count + math.radians(turn)
        c, s = math.cos(t), math.sin(t)
        out.append((cx + w / 2 * math.copysign(abs(c) ** (2 / power), c), cy + h / 2 * math.copysign(abs(s) ** (2 / power), s)))
    return out


def shell(fr, sections, start="cap", end="cap"):
    """Profile-based construction: a form through cross-sections [(outline, depth), ...] in a kit Frame. Unlike
    `kit.loft` the sections are meant to differ in size, roundness and position, the ends can close onto a pole
    (give `((x, y), depth)`: a single point), and the result is a surface to go on working on."""
    rings = []
    for outline, d in sections:
        if isinstance(outline[0], (int, float)):
            rings.append([fr.p(outline[0], outline[1], d)])
        else:
            rings.append([fr.p(x, y, d) for x, y in outline])
    return loops(rings, start, end)


def sweep(path, section, start="cap", end="cap", up=(0, 0, 1)):
    """A section carried along a 3D path without twisting. section(i, t) gives the 2D outline at point i, t (0..1) of
    the way along, as (across, up) pairs (or one pair, for a pole): so it can swell, flatten and taper on the way."""
    pts = [Vector(p) for p in path]
    lengths = [0.0]
    for a, b in zip(pts, pts[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    tangents = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    ref = Vector(up) if abs(tangents[0].dot(Vector(up))) < 0.9 else Vector((1, 0, 0))
    n2 = (ref - ref.dot(tangents[0]) * tangents[0]).normalized()
    rings = []
    for i, (p, t) in enumerate(zip(pts, tangents)):
        if i:
            n2 = tangents[i - 1].rotation_difference(t) @ n2
            n2 = (n2 - n2.dot(t) * t).normalized()
        n1 = n2.cross(t)
        sec = section(i, lengths[i] / lengths[-1])
        if isinstance(sec[0], (int, float)):
            sec = [sec]
        rings.append([p + n1 * a + n2 * b for a, b in sec])
    return loops(rings, start, end)


def quad_ball(cuts=6):
    """A unit ball made of six grids, no poles: an even all-quad surface to sculpt an organic form from (a skull, a
    boulder, a head). Each cube face has cuts + 1 faces a side."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        c = [math.copysign(1.0, a) if abs(a) > 1 - 1e-6 else math.tan(a * math.pi / 4) for a in v.co]      # equal angles, not equal steps
        v.co = Vector(c).normalized()
    bm.normal_update()
    return bm


# --------------------------------------------------------------------------- moving the surface itself
def _fall(d, radius):
    """1 at the middle, 0 at the radius, level at both: features run into the surface without an edge."""
    return 0.0 if d >= radius else 0.5 + 0.5 * math.cos(math.pi * d / radius)


def bulge(centre, radius, vector):
    """A field: push everything within `radius` of a point by `vector`, fading out (a cheekbone, a dent)."""
    c, v = Vector(centre), Vector(vector)
    return lambda co: v * _fall((co - c).length, radius)


def ridge(a, b, radius, vector):
    """A field: the same along a line from a to b (a brow, a rib, a groove)."""
    a, b, v = Vector(a), Vector(b), Vector(vector)
    ab = b - a

    def field(co):
        t = max(0.0, min(1.0, (co - a).dot(ab) / ab.length_squared))
        return v * _fall((co - (a + ab * t)).length, radius)
    return field


def sculpt(bm, *fields, where=None):
    """Move each vertex by the sum of the fields at its place. One mesh, so what is raised or sunk stays connected."""
    moves = [(v, sum((f(v.co) for f in fields), Vector())) for v in bm.verts if where is None or where(v.co)]
    for v, m in moves:
        v.co += m
    bm.normal_update()
    return bm


def warp(bm, fn):
    """Replace each vertex's position by fn(position): a taper, a flattening, a lean of the whole form."""
    for v in bm.verts:
        v.co = Vector(fn(v.co.copy()))
    bm.normal_update()
    return bm


# --------------------------------------------------------------------------- patches of a surface
def region(bm, test):
    """The faces whose middle (and normal) pass test(centre, normal)."""
    bm.normal_update()
    return [f for f in bm.faces if test(f.calc_center_median(), f.normal)]


def _border(faces):
    inside = set(faces)
    return [e for f in faces for e in f.edges if sum(g in inside for g in e.link_faces) == 1]


def to_circle(bm, faces, centre, normal, radius, inner=0.55):
    """Make a patch's border a circle about `centre` in the plane across `normal` (each border vertex keeps its
    height along the normal, so the circle lies on the surface). Vertices inside the patch are drawn in with it."""
    c, n = Vector(centre), Vector(normal).normalized()
    rim = {v for e in _border(faces) for v in e.verts}
    for v in {v for f in faces for v in f.verts}:
        d = v.co - c
        h = d.dot(n)
        flat = d - n * h
        if flat.length < 1e-9:
            continue
        v.co = c + n * h + flat.normalized() * (radius if v in rim else min(flat.length, radius * inner))
    bm.normal_update()
    return bm


def polar(outline, centre=(0.0, 0.0)):
    """A drawn closed outline as a function angle -> distance from `centre` (which must lie inside it): the way a
    silhouette drawn as points is handed to something that shapes a surface."""
    c = Vector(centre)
    pts = [Vector(p) - c for p in outline]

    def radius(angle):
        d = Vector((math.cos(angle), math.sin(angle)))
        best = None
        for a, b in zip(pts, pts[1:] + pts[:1]):
            e = b - a
            den = d.x * e.y - d.y * e.x
            if abs(den) < 1e-12:
                continue
            t = (a.x * e.y - a.y * e.x) / den
            u = (a.x * d.y - a.y * d.x) / den
            if t > 0 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t > best):
                best = t
        return best or 0.0
    return radius


def rounded(points, passes=2):
    """A closed outline with its corners cut (Chaikin): a drawn polygon turned into a soft silhouette."""
    pts = [Vector(p) for p in points]
    for _ in range(passes):
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            out += [a.lerp(b, 0.25), a.lerp(b, 0.75)]
        pts = out
    return [tuple(p) for p in pts]


def caster(bm):
    """A finished surface as a function (origin, direction) -> the point hit (None if missed): for fitting other
    parts to a modelled form (a strap round a cranium, a part seated on it)."""
    tree = BVHTree.FromBMesh(bm)

    def hit(origin, direction):
        return tree.ray_cast(Vector(origin), Vector(direction).normalized())[0]
    return hit


def to_outline(bm, faces, centre, normal, up, radius, inner=0.55):
    """Make a patch's border follow a drawn outline: radius(angle) is the outline's distance from `centre`, angle
    measured in the plane across `normal` from the direction to the right of `up`. Each border vertex keeps its
    height along the normal; vertices inside the patch are drawn in. (`to_circle` with a shape.)"""
    c, n = Vector(centre), Vector(normal).normalized()
    v_up = (Vector(up) - n * Vector(up).dot(n)).normalized()
    v_right = v_up.cross(n)
    rim = {v for e in _border(faces) for v in e.verts}
    for v in {v for f in faces for v in f.verts}:
        d = v.co - c
        h = d.dot(n)
        flat = d - n * h
        if flat.length < 1e-9:
            continue
        r = radius(math.atan2(flat.dot(v_up), flat.dot(v_right)))
        v.co = c + n * h + flat.normalized() * (r if v in rim else min(flat.length, r * inner))
    bm.normal_update()
    return bm


def slice(bm, point, normal, merge=0.006):
    """Add an edge loop where a plane cuts the form: features then start and stop exactly where they are wanted,
    because `region` has faces that end there."""
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=Vector(point), plane_no=Vector(normal), clear_inner=False, clear_outer=False)
    # a cut that passes a hair from an existing vertex leaves an edge too short to inset from
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=merge)
    bmesh.ops.dissolve_degenerate(bm, dist=merge / 2, edges=bm.edges[:])
    bm.normal_update()
    return bm


def recess(bm, faces, inset=0.04, depth=0.05, taper=0.0, flat=False):
    """Inset a patch, then push what is inside the inset in (depth > 0) or out (depth < 0) along the surface. The
    first inset leaves a border loop that holds the form's shading; the second makes the wall, leaning by `taper`.
    Returns (floor faces, wall faces, border faces): all still part of the one surface."""
    faces = [f for f in faces if f.is_valid]
    bm.normal_update()
    border = bmesh.ops.inset_region(bm, faces=faces, thickness=inset, depth=0.0, use_even_offset=True, use_boundary=True)["faces"] if inset else []
    wall = bmesh.ops.inset_region(bm, faces=faces, thickness=max(taper, 1e-4), depth=-depth, use_even_offset=True, use_boundary=True)["faces"]
    if flat:                                                    # a level floor: every floor vertex at the mean depth
        n = sum((f.normal * f.calc_area() for f in faces), Vector()).normalized()
        vs = {v for f in faces for v in f.verts}
        mean = sum(v.co.dot(n) for v in vs) / len(vs)
        for v in vs:
            v.co += n * (mean - v.co.dot(n))
    bm.normal_update()
    return faces, wall, border


def tagger(bm, **groups):
    """Name what was made, for painting: tagger(bm, vent=faces, panel=faces) gives point -> name of the group whose
    face is nearest (None for the rest of the surface). Call it once the form is finished; a paint function then
    colours a recess by what it is, not by guessing where it ended up."""
    bm.faces.ensure_lookup_table()
    bm.faces.index_update()
    name = {f.index: key for key, faces in groups.items() for f in faces if f.is_valid}
    tree = BVHTree.FromBMesh(bm)
    return lambda point: name.get(tree.find_nearest(Vector(point))[2])


def tunnel(bm, faces_a, faces_b):
    """Join two patches by a tunnel: both patches are removed and their borders bridged (a slot for a handle, a
    port through a casing). The patches need borders of one edge count."""
    ea, eb = _border(faces_a), _border(faces_b)
    assert len(ea) == len(eb), f"borders differ: {len(ea)} and {len(eb)} edges"
    bmesh.ops.delete(bm, geom=list(faces_a) + list(faces_b), context="FACES_ONLY")
    bmesh.ops.bridge_loops(bm, edges=[e for e in ea + eb if e.is_valid])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


# --------------------------------------------------------------------------- one solid out of two
def weld(a, b, radius=0.06, segs=3):
    """Boolean union with cleanup, then the seam between the two made into a fillet of `radius`: a boss, a neck or a
    grip that runs into the body it grows from. (Joining two overlapping solids into one object does not do this:
    the crease stays, and so do the hidden faces.) A radius of 0 leaves the seam as a crease."""
    a.faces.ensure_lookup_table()
    b.faces.ensure_lookup_table()
    ta, tb = BVHTree.FromBMesh(a), BVHTree.FromBMesh(b)
    out = kit.fuse(a, b)                                        # exact union; coplanar leftovers dissolved, n-gons split
    bmesh.ops.remove_doubles(out, verts=out.verts[:], dist=1e-4)
    out.normal_update()
    if not radius:
        return out

    def of_a(f):
        c = f.calc_center_median()
        da, db = ta.find_nearest(c), tb.find_nearest(c)
        return (da[3] if da[0] else 1e9) <= (db[3] if db[0] else 1e9)
    side = {f: of_a(f) for f in out.faces}
    seam = [e for e in out.edges if len(e.link_faces) == 2 and side[e.link_faces[0]] != side[e.link_faces[1]]]
    if seam:
        bmesh.ops.bevel(out, geom=seam, offset=radius, offset_type="OFFSET", segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        bmesh.ops.remove_doubles(out, verts=out.verts[:], dist=2e-4)
        bmesh.ops.dissolve_degenerate(out, dist=2e-4, edges=out.edges[:])
    out.normal_update()
    return out


# --------------------------------------------------------------------------- subdivision, controlled
def subdivide(bm, levels=1, hold=None):
    """Catmull-Clark subdivision of a coarse cage. hold(edge) gives 0..1 for how firmly an edge keeps its corner
    (1: stays sharp; 0.5: a tight round; 0 or None: fully rounded): that is the control."""
    if hold is not None:
        layer = bm.edges.layers.float.get("crease_edge") or bm.edges.layers.float.new("crease_edge")
        for e in bm.edges:
            e[layer] = float(hold(e) or 0.0)
    mesh = bpy.data.meshes.new("_jn_cage")
    bm.to_mesh(mesh)
    bm.free()
    ob = bpy.data.objects.new("_jn_cage", mesh)
    bpy.context.scene.collection.objects.link(ob)
    mod = ob.modifiers.new("sub", "SUBSURF")
    mod.subdivision_type = "CATMULL_CLARK"
    mod.levels = mod.render_levels = levels
    bpy.context.view_layer.update()
    out = bmesh.new()
    out.from_object(ob, bpy.context.evaluated_depsgraph_get())
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.meshes.remove(mesh)
    layer = out.edges.layers.float.get("crease_edge")
    if layer:
        out.edges.layers.float.remove(layer)
    out.normal_update()
    return out


def relax(bm, factor=0.5, repeat=2, where=None):
    """Smooth chosen vertices only (where(position)); the rest of the form, and its hard features, stay put."""
    verts = [v for v in bm.verts if where is None or where(v.co)]
    for _ in range(repeat):
        bmesh.ops.smooth_vert(bm, verts=verts, factor=factor, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    return bm


# --------------------------------------------------------------------------- a poured layer
def drape(outline, top, hem, thick=0.06, rows=3, inner=0.8, under=0.03):
    """A poured or draped layer (icing, glaze, lava, slime, cloth) as one continuous surface over a block whose plan
    is `outline` (closed, evenly spaced points: see `resample`) and whose top is at `top`. hem[i] is how far down the
    side the layer reaches at point i, so drips are columns of the layer's own hem, not pieces hung under it. The
    layer stands `thick` proud of the block and tucks back into the wall along the hem."""
    n = len(outline)
    assert len(hem) == n
    pts = [Vector((x, y)) for x, y in outline]
    cx, cy = sum(p.x for p in pts) / n, sum(p.y for p in pts) / n
    area = sum(pts[i].x * pts[(i + 1) % n].y - pts[(i + 1) % n].x * pts[i].y for i in range(n))
    out = []
    for i in range(n):                                          # the outward direction at each point
        t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        out.append(Vector((t.y, -t.x)) * (1 if area > 0 else -1))

    def ring(off, z, k=1.0):
        return [(cx + (p.x - cx) * k + o.x * off, cy + (p.y - cy) * k + o.y * off, z(i) if callable(z) else z) for i, (p, o) in enumerate(zip(pts, out))]
    rings = [ring(0.0, top + thick, inner)]                      # the level top (capped), then its edge
    rings.append(ring(0.0, top + thick))
    rings.append(ring(thick * 0.72, top + thick * 0.70))        # the shoulder, round
    rings.append(ring(thick, top + thick * 0.05))
    for j in range(1, rows + 1):                                # down the side: each column to its own length
        rings.append(ring(thick, lambda i, j=j: top - hem[i] * j / rows))
    rings.append(ring(thick * 0.70, lambda i: top - hem[i] - thick * 0.50))      # the hem, round
    rings.append(ring(-under, lambda i: top - hem[i] - thick * 0.62))            # tucked into the wall
    rings.append([(cx, cy, top - min(hem) * 0.5)])              # closed inside the block, out of sight
    return loops(rings)


def drips(n, base, items, wave=0.0, phase=0.0, soften=1):
    """Hem lengths for `drape`: `base` all round (with a slow wave), plus drips given as (column, half width in
    columns, extra length). A drip is a rounded tongue: full length in its middle, quickly shorter at its sides."""
    hem = [base * (1 + wave * math.sin(phase + 2 * math.pi * 3 * i / n)) for i in range(n)]
    for col, half, extra in items:
        for d in range(-half, half + 1):
            u = d / (half + 0.5)
            hem[(col + d) % n] += extra * math.sqrt(max(0.0, 1 - u ** 4))
    for _ in range(soften):                                     # round the corners where a drip leaves the hem
        hem = [0.25 * hem[i - 1] + 0.5 * hem[i] + 0.25 * hem[(i + 1) % n] for i in range(n)]
    return hem


def respace(path, step):
    """A 3D polyline as points an even `step` apart (so what is made per segment, teeth or ribs, comes out even)."""
    pts = [Vector(p) for p in path]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    count = max(2, round(total / step))
    out, i, done = [pts[0]], 0, 0.0
    for k in range(1, count):
        want = total * k / count
        while done + (pts[i + 1] - pts[i]).length < want:
            done += (pts[i + 1] - pts[i]).length
            i += 1
        out.append(pts[i].lerp(pts[i + 1], (want - done) / (pts[i + 1] - pts[i]).length))
    return out + [pts[-1]]


# --------------------------------------------------------------------------- a poured layer, second take (C49)
def columns(outline, step, runs, keep=True):
    """Where the columns of a poured layer stand along a closed outline, and how each hangs. The outline's own
    points are kept (so its corners stay round), long sides get a column every `step`, and each run in `runs`
    (position 0..1 of the way round, half width, extra length) gets a fan of columns of its own, so its tip is round
    however coarse the rest is. Returns (points, extra length per column, swell 0..1 per column)."""
    pts = [Vector((x, y)) for x, y in outline]
    seg = [(pts[(i + 1) % len(pts)] - q).length for i, q in enumerate(pts)]
    total = sum(seg)
    at, acc = [], 0.0
    for i, ln in enumerate(seg):
        if keep:
            at.append(acc)
        k = max(1, round(ln / step)) if ln > step * 1.5 else 1
        for j in range(1 if keep else 0, k):
            at.append(acc + ln * j / k)
        acc += ln
    fans = (0.0, 0.55, 0.90, 1.08, 1.50)
    for where, half, _extra in runs:
        a0 = (where % 1.0) * total
        at = [a for a in at if min(abs(a - a0), total - abs(a - a0)) > half * 1.75]
        at += [(a0 + sgn * u * half) % total for u in fans for sgn in ((1,) if u == 0 else (1, -1))]
    at.sort()

    def point(a):
        i = 0
        while a > seg[i] and i < len(seg) - 1:
            a -= seg[i]
            i += 1
        return tuple(pts[i].lerp(pts[(i + 1) % len(pts)], a / seg[i] if seg[i] else 0.0))
    extra, swell = [], []
    for a in at:
        e = w = 0.0
        for where, half, length in runs:
            a0 = (where % 1.0) * total
            u = min(abs(a - a0), total - abs(a - a0)) / half
            if u <= 1.0:                                        # a tongue with a round tip: straight sides, half a circle below
                e = max(e, length - half * (1 - math.sqrt(1 - u * u)))
                w = max(w, 1 - u * u)
            elif u < 1.6:                                       # the hollow where it leaves the hem
                e = max(e, 0.5 * half * (1 - (u - 1.0) / 0.6) ** 2)
        extra.append(e)
        swell.append(w)
    return [point(a) for a in at], extra, swell


def pour(points, top, hem, swell=None, thick=0.08, edge=0.5, bead=1.25, drop=1.45, rows=2, inner=0.8, under=0.03, dome=0.0):
    """A poured layer over a block, as one surface: a level (or slightly domed) top, a shoulder rounded over the
    block's edge, a skirt whose every column hangs to its own hem[i], and a lip: the layer is thickest in a bead just
    above its hem and rolls under into the wall, as glaze and icing do. Where swell[i] is high (the middle of a run)
    the bead is fatter, up to `drop` times, so a drip ends in a drop. `points` are the block's plan (see `columns`)."""
    n = len(points)
    swell = swell or [0.0] * n
    assert len(hem) == n and len(swell) == n
    pts = [Vector(q) for q in points]
    cx, cy = sum(q.x for q in pts) / n, sum(q.y for q in pts) / n
    area = sum(pts[i].x * pts[(i + 1) % n].y - pts[(i + 1) % n].x * pts[i].y for i in range(n))
    out = []
    for i in range(n):
        t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        out.append(Vector((t.y, -t.x)) * (1 if area > 0 else -1))
    T, re = thick, edge * thick
    rho = re + T

    def ring(off, z, k=1.0):
        return [(cx + (q.x - cx) * k + o.x * (off(i) if callable(off) else off), cy + (q.y - cy) * k + o.y * (off(i) if callable(off) else off), z(i) if callable(z) else z)
                for i, (q, o) in enumerate(zip(pts, out))]
    fat = [1 + (drop - 1) * w for w in swell]                   # how much fatter the lip is in this column
    lip = [1.15 * T * f for f in fat]                           # the height the bead takes
    low = [top - max(h, re + lip[i] * 1.1) for i, h in enumerate(hem)]            # where each column ends
    rings = [ring(-re, top + T + dome, inner)]
    for a in (0.0, 35.0, 65.0, 90.0):                           # over the edge
        r = math.radians(a)
        rings.append(ring(-re + rho * math.sin(r), top - re + rho * math.cos(r) + (dome * 0.0)))
    for j in range(1, rows + 1):                                # down the side, swelling towards a drop
        f = j / rows
        rings.append(ring(lambda i, f=f: T * (1 + (fat[i] - 1) * f * f * 0.6), lambda i, f=f: (top - re) + (low[i] + lip[i] - (top - re)) * f))
    rings.append(ring(lambda i: T * fat[i] * bead, lambda i: low[i] + lip[i] * 0.52))            # the bead
    rings.append(ring(lambda i: T * fat[i] * bead * 0.86, lambda i: low[i] + lip[i] * 0.16))
    rings.append(ring(lambda i: T * fat[i] * 0.42, lambda i: low[i]))                             # rolled under
    rings.append(ring(-under, lambda i: low[i] + lip[i] * 0.30))                                  # into the wall
    rings.append([(cx, cy, top - min(hem) * 0.5)])
    return loops(rings)


def glaze_ring(centre, big, small, angles, outer, inner, thick=0.07, bead=1.25, drop=1.4, swell=None, steps=6, squash=1.0):
    """Glaze over a ring doughnut, as one surface. The dough is a torus about `centre` (ring radius `big`, tube
    radius `small`, `squash` its height against its width). For each column (an angle round the ring) the glaze
    runs over the top of the tube from inner[i] to outer[i]: tube angles in degrees, 90 the top, 0 the outside,
    180 the hole. Both hems end in a bead rolled under into the dough."""
    n = len(angles)
    swell = swell or [0.0] * n
    c = Vector(centre)

    def at(i, psi, t):
        a, q = angles[i], math.radians(psi)
        r = big + (small + t) * math.cos(q)
        return (c.x + r * math.cos(a), c.y + r * math.sin(a), c.z + (small + t) * squash * math.sin(q))
    T = thick
    fat = [1 + (drop - 1) * w for w in swell]
    lip = [math.degrees(1.15 * T * f / small) for f in fat]     # the bead's height, as a tube angle
    rings = [[at(i, inner[i] - 3.0, -0.07) for i in range(n)],  # rolled under steeply: a lip lying along the dough would fight it
             [at(i, inner[i], T * 0.62) for i in range(n)],
             [at(i, inner[i] - 7.0, T * bead * 0.9) for i in range(n)]]
    for j in range(steps + 1):
        f = j / steps
        rings.append([at(i, (inner[i] - 14.0) + ((outer[i] + lip[i]) - (inner[i] - 14.0)) * f, T * (1 + (fat[i] - 1) * f * f * 0.6)) for i in range(n)])
    rings += [[at(i, outer[i] + lip[i] * 0.52, T * fat[i] * bead) for i in range(n)],
              [at(i, outer[i] + lip[i] * 0.16, T * fat[i] * bead * 0.86) for i in range(n)],
              [at(i, outer[i], T * fat[i] * 0.62) for i in range(n)],
              [at(i, outer[i] + lip[i] * 0.12, -0.07) for i in range(n)]]
    return loops(rings, wrap=True)


# --------------------------------------------------------------------------- panel separation on a smooth shell (C50)
def seam(bm, edges, width, depth):
    """Cut a panel line along edges of a finished surface: the edges are opened to `width` and the middle of the
    cut pressed in by `depth`, so two panels of one smooth shell are told apart by a groove and not by setting a
    second piece on the first (C50: "a smooth, organic outer shell with defined panel separation"). Use it after
    subdivision, on closed loops or on paths that end at the shell's edge. Returns the groove's faces, for paint."""
    out = bmesh.ops.bevel(bm, geom=list(edges), offset=width, offset_type="WIDTH", segments=2, profile=0.5,
                          affect="EDGES", clamp_overlap=True)
    faces = set(out["faces"])
    bm.normal_update()
    middle = [v for v in out["verts"] if all(f in faces for f in v.link_faces)]
    for v, n in [(v, v.normal.copy()) for v in middle]:
        v.co -= n * depth
    bm.normal_update()
    return list(faces)
