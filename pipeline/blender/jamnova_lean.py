"""Economical topology: geometry where the form needs it, and none where it does not (C96, C97).

Added beside the kit, `jamnova_soft` and `jamnova_surface`, and changes nothing in them: every
approved asset builds exactly as before. Read TOOLKIT, "Economical topology", for when each
move is right and when it is not.

    import jamnova_lean as L

    L.loft(rings, caps=True, wrap=False, tolerance=None)   a loft keeping only the rings it needs
    L.sweep(path, section, ..., tolerance=None)             jamnova_soft.sweep, rings where the path asks
    L.dissolve_loops(surface_or_bm, tolerance=None, angle=4.0)
                                                            whole edge loops removed where the form
                                                            stays within tolerance of the original
    L.merge_flats(surface_or_bm)                            a flat region as one face (static parts)
    L.lean(surface, ...)                                    dissolve_loops then merge_flats: a soft
                                                            form's grid redistributed
    L.soft_chamfer(bm, width, where=None, hold=None)        one chamfer, left soft
    L.soft_piece(bm, corner=60, swatch=None)                a Piece whose only hard edges are
                                                            corners sharper than `corner`

Tolerances are distances in studs. `None` means "what half a pixel is at 3 studs" (about
0.002 studs) for Roblox's default 70-degree view on 1080 lines; `seen(distance, px)` gives
another. These are choices for the form in hand, not budgets.
"""
import math

import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

import jamnova_kit as kit
import jamnova_soft as F
import jamnova_surface as js


def seen(distance=3.0, px=0.5, fov=70.0, lines=1080):
    """How far, in studs, `px` pixels reach on a surface `distance` studs from the camera."""
    return px * 2.0 * distance * math.tan(math.radians(fov) / 2.0) / lines


def _bm(thing):
    return thing.bm if isinstance(thing, js.Surface) else thing


# --------------------------------------------------------------------------- rings
def keep_rings(rings, tolerance=None, closed=False, hold=()):
    """Indices of the rings a loft needs: a ring is left out where the surface between its
    neighbours, drawn straight, passes within `tolerance` of every one of its points (a
    Douglas-Peucker choice made on whole rings, so taper, twist and changes of section count
    as well as the path). `hold` are indices always kept (where a part must have a ring)."""
    tol = seen() if tolerance is None else tolerance
    R = np.asarray(rings, dtype=np.float64)                        # (n, m, 3)
    n = len(R)
    keep = {0, n - 1} | set(hold)

    def worst(a, b):
        idx, err = None, -1.0
        for i in range(a + 1, b):
            t = (i - a) / (b - a)                                     # by index first, then exactly
            A, B, P = R[a], R[b], R[i]
            ab = B - A
            L2 = np.einsum("ij,ij->i", ab, ab)
            s = np.where(L2 > 1e-18, np.einsum("ij,ij->i", P - A, ab) / np.maximum(L2, 1e-18), t)
            s = np.clip(s, 0.0, 1.0)
            d = np.linalg.norm(P - (A + ab * s[:, None]), axis=1).max()
            if d > err:
                idx, err = i, d
        return idx, err

    def rec(a, b):
        if b <= a + 1:
            return
        i, e = worst(a, b)
        if e > tol:
            keep.add(i)
            rec(a, i)
            rec(i, b)

    if closed and n > 3:                                             # anchor a closed loop at its far side
        far = int(np.argmax(np.linalg.norm(R.mean(axis=1) - R[0].mean(axis=0), axis=1)))
        keep.add(far)
    k = sorted(keep)
    for a, b in zip(k, k[1:]):
        rec(a, b)
    if closed:                                                       # the run back round to ring 0
        last = max(keep)
        ext = np.concatenate([R, R[:1]])
        R = ext
        rec(last, n)
        keep.discard(n)
    return sorted(i for i in keep if i < n)


def loft(rings, caps=True, wrap=False, tolerance=None, hold=()):
    """`Surface.loft` with only the rings the form needs (see `keep_rings`)."""
    k = keep_rings(rings, tolerance, closed=wrap, hold=hold)
    return js.Surface.loft([rings[i] for i in k], caps=caps, wrap=wrap)


def sweep(path, section, closed=False, ends="round", up=None, scale=None, shape=None, end_steps=3, tolerance=None):
    """`jamnova_soft.sweep`, keeping a ring only where the path, the taper or `shape` asks for
    one: a straight run carries rings at its ends and nothing between. The kept rings are the
    full sweep's own, so what remains is exact. A round end's dome keeps all its rings."""
    full = F.sweep(path, section, closed=closed, ends=ends, up=up, scale=scale, shape=shape, end_steps=end_steps)
    bm = full.bm
    bm.verts.ensure_lookup_table()
    m = _section_count(section)
    n = len(bm.verts) // m
    rings = [[tuple(bm.verts[i * m + j].co) for j in range(m)] for i in range(n)]
    dome = (end_steps + 1) if (not closed and ends == "round") else 0
    hold = list(range(dome)) + list(range(n - dome, n))
    bm.free()
    return loft(rings, caps=(not closed and ends in ("round", "flat")), wrap=closed, tolerance=tolerance, hold=hold)


def _section_count(section):
    if np.isscalar(section) or (len(section) == 2 and np.isscalar(section[0])):
        return 12
    return len(section)


# --------------------------------------------------------------------------- loops
def edge_loops(bm):
    """Every edge loop: chains of edges that run straight through vertices with four edges and
    four faces, as a skilled modeller would select them with alt-click. Each is (edges, closed)."""
    def regular(v):
        return len(v.link_edges) == 4 and len(v.link_faces) == 4

    def across(e, v):
        faces = set(e.link_faces)
        for o in v.link_edges:
            if o is not e and not (set(o.link_faces) & faces):
                return o
        return None

    seen_, out = set(), []
    for e0 in bm.edges:
        if e0 in seen_ or not e0.is_manifold:
            continue
        chain, closed = [e0], False
        seen_.add(e0)
        for side in (0, 1):
            e, v = e0, e0.verts[side]
            while regular(v):
                nxt = across(e, v)
                if nxt is None or not nxt.is_manifold:
                    break
                if nxt is e0:
                    closed = True
                    break
                if nxt in seen_:
                    break
                seen_.add(nxt)
                if side == 0:
                    chain.append(nxt)
                else:
                    chain.insert(0, nxt)
                e, v = nxt, nxt.other_vert(v)
            if closed:
                break
        out.append((chain, closed))
    return out


def corner_normals(bm):
    """Normals as the build's weighted normals make them, per face corner: each face weighted by
    its area, summed round a vertex only across smooth edges (a hard edge parts the fans).
    {(face, vert): normal}."""
    out = {}
    for v in bm.verts:
        faces = list(v.link_faces)
        group = {f: i for i, f in enumerate(faces)}
        parent = list(range(len(faces)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for e in v.link_edges:
            if e.smooth and len(e.link_faces) == 2:
                a, b = (group.get(f) for f in e.link_faces)
                if a is not None and b is not None:
                    parent[root(a)] = root(b)
        sums = {}
        for f, i in group.items():
            sums[root(i)] = sums.get(root(i), Vector()) + f.normal * f.calc_area()
        for f, i in group.items():
            n = sums[root(i)]
            out[(f, v)] = n.normalized() if n.length > 1e-12 else Vector(f.normal)
    return out


def area_normals(bm):
    """Vertex normals as the build's weighted normals make them (every face weighted by its area),
    which is what the finished part will shade with: {vert: normal}."""
    out = {}
    for v in bm.verts:
        n = Vector()
        for f in v.link_faces:
            n += f.normal * f.calc_area()
        out[v] = n.normalized() if n.length > 1e-12 else Vector(v.normal)
    return out


class _Original:
    """The surface as it was, to measure every removal against (so errors never accumulate)."""

    def __init__(self, bm):
        self.bm = bm.copy()
        # shading as the build makes it: n-gons cut as `kit.to_mesh` cuts them, quads kept, and
        # weighted normals made on that; only then is every face cut, for looking things up
        big = [f for f in self.bm.faces if len(f.verts) > 4]
        if big:
            made = bmesh.ops.triangulate(self.bm, faces=big, ngon_method="BEAUTY")
            for e in made["edges"]:
                e.smooth = True
        self.bm.normal_update()
        cn = corner_normals(self.bm)
        keep = {f: {v: cn[(f, v)] for v in f.verts} for f in self.bm.faces}
        made = bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 3])
        source = dict(made["face_map"])
        for e in made["edges"]:                                     # a new diagonal is never a hard edge
            e.smooth = True
        self.bm.normal_update()
        self.bm.faces.ensure_lookup_table()
        self.normal = [[keep[source.get(f, f)][v] for v in f.verts] for f in self.bm.faces]
        self.tree = BVHTree.FromBMesh(self.bm)

    def at(self, p):
        """(distance, shading normal) of the original surface nearest p."""
        co, _n, i, d = self.tree.find_nearest(p)
        f = self.bm.faces[i]
        w = poly_3d_calc([v.co for v in f.verts], co)
        n = sum((nn * k for nn, k in zip(self.normal[i], w)), Vector())
        return d, n.normalized()

    def free(self):
        self.bm.free()


def _loop_cost(chain, closed, orig, tol, ang, normals, samples=3):
    """A first, cheap estimate of how far the surface would move if this loop went: the straight
    edges that would replace each loop vertex's two cross edges, sampled, in distance and in
    shading normal, against the original. Inf where the loop may not go."""
    verts = set()
    for e in chain:
        if not e.smooth or e.seam or len(e.link_faces) != 2:
            return math.inf
        if any(f.material_index != e.link_faces[0].material_index for f in e.link_faces):
            return math.inf
        verts.update(e.verts)
    loop_edges = set(chain)
    worst = 0.0
    inner = 0
    for v in verts:
        if len(v.link_edges) != 4:
            continue                                                 # an end stays where it is
        cross = [e for e in v.link_edges if e not in loop_edges]
        if len(cross) != 2 or not (cross[0].smooth and cross[1].smooth):
            return math.inf
        inner += 1
        a, b = cross[0].other_vert(v), cross[1].other_vert(v)
        for k in range(1, samples + 1):
            t = k / (samples + 1)
            p = a.co.lerp(b.co, t)
            nrm = normals[a].lerp(normals[b], t).normalized()
            d, on = orig.at(p)
            worst = max(worst, d / tol, math.degrees(nrm.angle(on, 0.0)) / ang)
            if worst > 1.0:
                return worst
    return worst if inner else math.inf


def _key(co):
    return (round(co.x, 6), round(co.y, 6), round(co.z, 6))


def _shading_error(bm, near, orig, tol, ang):
    """The worst error, as a share of the tolerance, over the faces touching the points `near`
    (position keys) and the faces round them, with the mesh triangulated as `kit.to_mesh` does
    (n-gons by BEAUTY) and shaded as the build shades it (area-weighted normals), against the
    original surface: a few points across each face, in distance and in normal."""
    t = bm.copy()
    big = [f for f in t.faces if len(f.verts) > 4]
    if big:
        made = bmesh.ops.triangulate(t, faces=big, ngon_method="BEAUTY")
        for e in made["edges"]:
            e.smooth = True
    t.normal_update()
    faces = {f for f in t.faces if any(_key(v.co) in near for v in f.verts)}
    faces |= {g for f in list(faces) for v in f.verts for g in v.link_faces}
    cn = corner_normals(t)
    worst = 0.0
    for f in faces:
        cs = [v.co for v in f.verts]
        c = sum(cs, Vector()) / len(cs)
        # each point a little inside its own face: on a hard edge two faces of the original
        # lie at the same place, and only the one on this side is the right one
        points = [c] + [(c + q) / 2 for q in cs] + [((cs[i] + cs[(i + 1) % len(cs)]) / 2).lerp(c, 0.05) for i in range(len(cs))]
        for p in points:
            w = poly_3d_calc(cs, p)
            n = sum((cn[(f, v)] * k for v, k in zip(f.verts, w)), Vector()).normalized()
            d, on = orig.at(p)
            worst = max(worst, d / tol, math.degrees(n.angle(on, 0.0)) / ang)
            if worst > 1.0:
                t.free()
                return worst
    t.free()
    return worst


def _replace(thing, work):
    """Put the result back into `thing` (a Surface keeps its tags; a bmesh is refilled)."""
    if isinstance(thing, js.Surface):
        thing.bm.free()
        thing.bm = work
        thing._layers()
        thing.bm.normal_update()
        return
    import bpy
    mesh = bpy.data.meshes.new("_jn_lean")
    work.to_mesh(mesh)
    work.free()
    thing.clear()
    thing.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    thing.normal_update()


def dissolve_loops(thing, tolerance=None, angle=4.0, keep=None, report=False):
    """Remove whole edge loops wherever the form stays within `tolerance` studs of the original
    surface and its shading within `angle` degrees: rows across a surface that curves only the
    other way, intermediate rows on a gentle curve, the doubled rows a subdivision leaves, rings
    along a straight tube. Every removal is tried and measured against the original as the
    build will shade it (triangulated as the export does, area-weighted normals), so a support
    loop that holds a gradient near a turn stays, and errors never add up. Never crosses a hard
    edge, a seam or a material boundary. `keep(edge)` protects loops (a crease, a cut with a
    purpose). What is left is larger quads, and n-gons where a loop ended at a pole. Use before
    normals are made. Returns `thing` (a Surface keeps its tags)."""
    src = _bm(thing)
    tol = seen() if tolerance is None else tolerance
    src.normal_update()
    orig = _Original(src)
    work = src.copy()
    removed, refused = 0, set()

    def key(chain):
        return frozenset(_key(v.co) for e in chain for v in e.verts)

    try:
        while True:
            work.normal_update()
            work.edges.index_update()
            normals = area_normals(work)
            ranked = []
            for chain, closed in edge_loops(work):
                k = key(chain)
                if k in refused or (keep is not None and any(keep(e) for e in chain)):
                    continue
                c = _loop_cost(chain, closed, orig, tol, angle, normals)
                if c <= 1.0:
                    ranked.append((c, [e.index for e in chain], k))
            if not ranked:
                break
            ranked.sort(key=lambda r: r[0])
            took = False
            for _c, idx, k in ranked:
                trial = work.copy()
                trial.edges.ensure_lookup_table()
                chain = [trial.edges[i] for i in idx]
                inner = {v for e in chain for v in e.verts if len(v.link_edges) == 4}
                near = {_key(v.co) for e in chain for f in e.link_faces for v in f.verts}
                bmesh.ops.dissolve_edges(trial, edges=chain, use_verts=False, use_face_split=False)
                bmesh.ops.dissolve_verts(trial, verts=[v for v in inner if v.is_valid and len(v.link_edges) == 2])
                trial.normal_update()
                if _shading_error(trial, near, orig, tol, angle) <= 1.0:
                    work.free()
                    work = trial
                    removed += 1
                    took = True
                    break
                trial.free()
                refused.add(k)
            if not took:
                break
    finally:
        orig.free()
    _replace(thing, work)
    if report:
        print("dissolve_loops: %d loops removed, %d kept on trial" % (removed, len(refused)))
    return thing


def flat_regions(bm, angle=0.05):
    """Groups of faces lying flat together (within `angle` degrees), never across a hard edge, a
    seam or a material boundary."""
    lim = math.radians(angle)
    seen_, out = set(), []
    for f0 in bm.faces:
        if f0 in seen_:
            continue
        group, todo = [f0], [f0]
        seen_.add(f0)
        while todo:
            f = todo.pop()
            for e in f.edges:
                if not e.smooth or e.seam or len(e.link_faces) != 2:
                    continue
                g = e.link_faces[0] if e.link_faces[1] is f else e.link_faces[1]
                if g in seen_ or g.material_index != f.material_index or f0.normal.angle(g.normal, 0.0) > lim:
                    continue
                seen_.add(g)
                group.append(g)
                todo.append(g)
        out.append(group)
    return out


def merge_flats(thing, angle=0.05, tolerance=None, shading=4.0):
    """Each flat region (within `angle` degrees, never across a hard edge, a seam or a material
    boundary) as one face, where that leaves the shading as it was: every region is tried,
    triangulated as the export will triangulate it, and kept only if the shading stays within
    `shading` degrees of the original (a narrow flat strip on a curved shell, merged, spreads
    its neighbours' gradient along slivers, and is left alone). For static parts, before
    normals are made. Export triangulates a merged face into fans, which shade cleanly on a
    flat but paint and bake less evenly: leave flats gridded where texels must be even."""
    src = _bm(thing)
    src.normal_update()
    tol = seen() if tolerance is None else tolerance
    orig = _Original(src)
    work = src.copy()
    refused, merged = set(), 0
    try:
        while True:
            took = False
            work.faces.index_update()
            for group in flat_regions(work, angle):
                if len(group) < 2:
                    continue
                gs = set(group)
                if not any(all(g in gs for g in v.link_faces) for f in group for v in f.verts):
                    continue                                         # nothing to gain: no vertex inside
                k = frozenset(_key(v.co) for f in group for v in f.verts)
                if k in refused:
                    continue
                idx = [f.index for f in group]
                trial = work.copy()
                trial.faces.ensure_lookup_table()
                tg = {trial.faces[i] for i in idx}
                edges = [e for e in {e for f in tg for e in f.edges} if len(e.link_faces) == 2 and all(g in tg for g in e.link_faces)]
                bmesh.ops.dissolve_edges(trial, edges=edges, use_verts=True, use_face_split=False)
                trial.normal_update()
                if _shading_error(trial, k, orig, tol, shading) <= 1.0:
                    work.free()
                    work = trial
                    merged += 1
                    took = True
                    break
                trial.free()
                refused.add(k)
            if not took:
                break
    finally:
        orig.free()
    _replace(thing, work)
    return thing


def lean(thing, tolerance=None, angle=4.0, flats=True, keep=None):
    """A soft form's grid redistributed: loops dissolved where they add nothing (see
    `dissolve_loops`), then, if `flats`, flat regions merged where the shading allows (see
    `merge_flats`). For cushions, pads, mouldings, pillows and anything made by subdivision.
    `angle` is how far, in degrees, the shading may move anywhere on the part: 4 changed no
    picture we could see (C97); 2 keeps more, wider opens more and must be judged by looking.
    Returns the surface."""
    dissolve_loops(thing, tolerance, angle, keep)
    if flats:
        merge_flats(thing, tolerance=tolerance, shading=angle)
    return thing


# --------------------------------------------------------------------------- chamfers
def soft_chamfer(bm, width, where=None, hold=None):
    """One chamfer facet on the hard edges (chosen by `where(edge)`, as `kit.bevel`), with its
    borders left soft: shaded with weighted normals (every build makes them), the facet carries
    a rolled edge. The packs' rounded prop on one ring. Pair with `soft_piece`, which keeps the
    corners hard.

    `hold`: a ring set into each flat face beside the chamfer, that far in (studs), lying in its
    plane. Without it a large flat is cut into fans at export, a vertex on its edge may keep
    only a sliver of it, and there the chamfer's lean reaches into the flat along the sliver (a
    soft smudge near a corner). With it the lean stays within the ring and the flat is exactly
    flat beyond. It costs a ring of quads; the chamfer still splits nothing. Returns bm."""
    bm.normal_update()
    edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0.0) > kit.SHARP and (where is None or where(e))]
    if edges:
        made = bmesh.ops.bevel(bm, geom=edges, offset=width, offset_type="OFFSET", segments=1, profile=0.5,
                               affect="EDGES", clamp_overlap=True)
        if hold:
            strip = set(made["faces"])
            flats = {f for g in strip for e in g.edges for f in e.link_faces if f not in strip and len(f.verts) > 4}
            if flats:
                bmesh.ops.inset_individual(bm, faces=list(flats), thickness=hold, use_even_offset=True)
    for e in bm.edges:
        e.smooth = True
    bm.normal_update()
    return bm


def soft_piece(bm, corner=60.0, swatch=None):
    """A kit Piece whose hard edges are only the corners sharper than `corner` degrees, so a
    45-degree chamfer (or a 2-segment bevel's 22) stays soft and a 90-degree corner stays hard.
    The kit's 40-degree rule is not applied to it. Frees bm."""
    bm.normal_update()
    bm.verts.index_update()
    sharp = [(e.verts[0].index, e.verts[1].index) for e in bm.edges
             if e.is_manifold and e.calc_face_angle(0.0) > math.radians(corner)]
    piece = kit.Piece([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], swatch, sharp, True)
    bm.free()
    return piece
