"""Cuttable assets (C77): a whole thing, and the pieces a knife makes of it, that are the same thing.

The method, whatever the asset (an apple, a loaf, a shoe that is secretly cake):

1. Model the WHOLE once, as closed solids.
2. Say where the knife goes: each piece is the part of the whole inside a few planes (`slabs`,
   `wedges`, or any list of half-spaces). The pieces are cut FROM the whole's own mesh, so they
   reassemble into it exactly, and both keep the same points beside every cut.
3. The inside is a SOLID picture: a colour for every point in space (`inside(P)` in the asset's
   paint), not a picture per face. Whatever plane cuts it, both sides of the cut match, the
   core lines up from piece to piece, and nothing has to be drawn twice.
4. The outside is painted by position too, with every piece told where it lies in the whole
   (`props_v1` paints moving parts apart and puts them back), so whole and pieces carry the same
   skin, texel for texel as near as the texture allows.

    cut = Cut(slabs((0, 0, 0), (1, 0, 0), [-0.3, -0.1, 0.1, 0.3]))
    cut.add(c, "Body", skin_paint, lathe(...), flesh_paint)     # W_Body; P1_Body .. P5_Body; P1_Cut .. P5_Cut
    cut.keep(c, "Stem", paint, rod, piece=3)                    # W_Stem and P3_Stem: it goes with piece 3
    MOVING = cut.moving(size=1.2)                               # for the asset module: one mesh a piece

Parts are named `W_<group>` (the whole: it stays the main mesh), `P<k>_<group>` (piece k's share
of the outside) and `P<k>_Cut` (its cut faces). `cut.info()` gives the planes and the order of
the pieces for the manifest.
"""
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import jamnova_kit as kit


# --------------------------------------------------------------------------- where the knife goes
def slabs(origin, axis, at):
    """Parallel cuts across `axis` at the distances `at` from `origin`: len(at) + 1 pieces, in order along the axis."""
    o, a = Vector(origin), Vector(axis).normalized()
    at = sorted(at)
    out = []
    for k in range(len(at) + 1):
        region = []
        if k > 0:
            region.append((tuple(o + a * at[k - 1]), tuple(a)))
        if k < len(at):
            region.append((tuple(o + a * at[k]), tuple(-a)))
        out.append(region)
    return out


def wedges(origin, axis, n, start=0.0, ref=(1, 0, 0)):
    """n equal wedges round `axis` through `origin` (n of 3 or more), the first starting at angle `start` (degrees) from `ref`."""
    import math
    o, a = Vector(origin), Vector(axis).normalized()
    r = Vector(ref) - a * a.dot(Vector(ref))
    r.normalize()
    s = a.cross(r)
    out = []
    for k in range(n):
        t0, t1 = math.radians(start + 360.0 * k / n), math.radians(start + 360.0 * (k + 1) / n)
        n0 = -r * math.sin(t0) + s * math.cos(t0)           # kept side: turning on from t0
        n1 = r * math.sin(t1) - s * math.cos(t1)            # kept side: before t1
        out.append([(tuple(o), tuple(n0)), (tuple(o), tuple(n1))])
    return out


def both(regions, plane):
    """Cut every region again by one more plane (point, normal): each becomes two, the +normal side first."""
    co, no = plane
    return [r + [(co, tuple(s * v for v in no))] for r in regions for s in (1.0, -1.0)]


# --------------------------------------------------------------------------- cutting
def _bm(solid):
    if isinstance(solid, bmesh.types.BMesh):
        return solid
    if isinstance(solid, kit.Piece):
        return kit.to_bm([solid])
    if hasattr(solid, "piece"):                       # a Surface
        return kit.to_bm([solid.piece()])
    return kit.to_bm(list(solid))


def _score(bm, co, no):
    """Cut edges into the mesh along a plane, removing nothing."""
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=Vector(co), plane_no=Vector(no))


def _clip(bm, co, no, cap, tag):
    """Keep what lies on the +no side of the plane and close the cut; the new faces get `tag` in layer `cap`."""
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=Vector(co), plane_no=Vector(no), clear_inner=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and len(e.link_faces) == 1]
    if not edges:
        return
    for e in edges:
        e.smooth = False
    made = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    for f in made["geom"]:
        if isinstance(f, bmesh.types.BMFace):
            f[cap] = tag
            f.smooth = True
            if f.normal.dot(Vector(no)) > 0:              # a cut face looks out of the piece: against the kept side
                f.normal_flip()


def _piece(bm, faces, swatch):
    """Those faces as a kit Piece whose hard edges are exactly the marked ones."""
    verts, index, out = [], {}, []
    for f in faces:
        ids = []
        for v in f.verts:
            if v not in index:
                index[v] = len(verts)
                verts.append(v.co.copy())
            ids.append(index[v])
        out.append(ids)
    keep = set(faces)
    sharp = [(index[e.verts[0]], index[e.verts[1]]) for e in bm.edges
             if not e.smooth and e.verts[0] in index and e.verts[1] in index and any(f in keep for f in e.link_faces)]
    return kit.Piece(verts, out, swatch, sharp, True)


def _bary(p, a, b, c):
    """Weights of triangle a, b, c at the point of it nearest p (clamped to the triangle)."""
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-18:
        return (1.0, 0.0, 0.0)
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    u, v, w = max(0.0, 1 - v - w), max(0.0, v), max(0.0, w)
    t = u + v + w
    return (u / t, v / t, w / t)


class Cut:
    def __init__(self, regions, strip=0.012):
        """`regions`: one list of half-spaces [(point, normal towards the kept side), ...] per piece, in
        the order the knife frees them. `strip`: a narrow band of faces is left beside every cut, on the
        whole as on the pieces, so that the outside is shaded alike on both and no seam shows."""
        self.regions, self.strip = regions, strip
        self.trees = []

    def planes(self):
        seen, out = set(), []
        for region in self.regions:
            for co, no in region:
                d = Vector(no).normalized()
                key = tuple(round(v, 5) for v in (d if (d.x, d.y, d.z) > (0, 0, 0) else -d)) + (round(abs(d.dot(Vector(co))), 5),)
                if key not in seen:
                    seen.add(key)
                    out.append((co, tuple(d)))
        return out

    def match_normals(self, whole, pieces, reach=None):
        """Give the pieces' outside the WHOLE's shading: every corner of a piece that is not on a cut
        face takes the normal the whole has at that point. Cut apart from the whole, a piece would
        otherwise shade its last row of faces alone, and a faint line would show at every cut."""
        mesh = whole.data
        mesh.calc_loop_triangles()
        co = [whole.matrix_world @ v.co for v in mesh.vertices]
        normals = [Vector(c.vector) for c in mesh.corner_normals]
        tris = [(tuple(t.vertices), tuple(t.loops)) for t in mesh.loop_triangles]
        tree = BVHTree.FromPolygons(co, [t[0] for t in tris])
        planes = [(Vector(c), Vector(n).normalized()) for c, n in self.planes()]
        for ob in pieces:
            m = ob.data
            own = [Vector(c.vector) for c in m.corner_normals]
            out = [tuple(n) for n in own]
            for poly in m.polygons:
                centre, fn = ob.matrix_world @ poly.center, poly.normal
                if any(abs((centre - c).dot(n)) < 1e-4 and abs(fn.dot(n)) > 0.999 for c, n in planes):
                    continue                                                    # a cut face keeps its own flat shading
                for li in poly.loop_indices:
                    p = ob.matrix_world @ m.vertices[m.loops[li].vertex_index].co
                    if reach is not None and min(abs((p - c).dot(n)) for c, n in planes) > reach:
                        continue
                    hit, _, index, dist = tree.find_nearest(p + (centre - p) * 0.04)     # a little inside its own face: the whole has that face too
                    if hit is None or dist > 0.02:
                        continue
                    (a, b, c3), (la, lb, lc) = tris[index]
                    w = _bary(p, co[a], co[b], co[c3])
                    n = normals[la] * w[0] + normals[lb] * w[1] + normals[lc] * w[2]
                    if n.length > 1e-6 and n.normalized().dot(own[li]) > 0.5:
                        out[li] = tuple(n.normalized())
            m.normals_split_custom_set(out)
            m.update()

    def _scored(self, solid):
        bm = _bm(solid)
        for co, no in self.planes():
            n = Vector(no).normalized()
            for off in (-self.strip, self.strip):
                _score(bm, Vector(co) + n * off, n)
        return bm

    def add(self, c, group, paint, solid, inside):
        """Add a solid that the knife goes through: the whole as `W_<group>`, each piece's outside as
        `P<k>_<group>` and its cut faces as `P<k>_Cut` (painted `inside`, a kit paint)."""
        base = self._scored(solid)
        tmp = base.copy()
        self.trees.append(BVHTree.FromBMesh(tmp))
        tmp.free()
        for k, region in enumerate(self.regions, 1):
            bm = base.copy()
            cap = bm.faces.layers.int.new("cap")
            for j, (co, no) in enumerate(region, 1):
                _clip(bm, co, Vector(no).normalized(), cap, j)
            if not bm.faces:
                bm.free()
                continue
            bm.normal_update()
            outside = [f for f in bm.faces if f[cap] == 0]
            cuts = [f for f in bm.faces if f[cap] != 0]
            if outside:
                c.add(f"P{k}_{group}", paint, _piece(bm, outside, None))
            if cuts:
                c.add(f"P{k}_Cut", inside, _piece(bm, cuts, None))
            bm.free()
        c.add(f"W_{group}", paint, _whole(base))

    def keep(self, c, group, paint, solid, piece):
        """Add a solid no cut goes through (a stem, a leaf, a lid): it is part of the whole and of one piece."""
        for name in (f"W_{group}", f"P{piece}_{group}"):
            c.add(name, paint, _whole(_bm(solid).copy()))

    def depth(self, P):
        """How far below the whole's skin each point lies (0 at the surface), for rinds, peel and icing."""
        P = np.asarray(P, dtype=float)
        out = np.full(len(P), np.inf)
        for tree in self.trees:
            d = np.array([tree.find_nearest(Vector(q))[3] for q in P])
            out = np.minimum(out, d)
        return out

    def moving(self, size, direction=(1.0, 0.0, 0.0), gap=1.0, first=1.25):
        """The asset module's MOVING: each piece a mesh of its own, set `gap` sizes apart while it is painted."""
        d = Vector(direction).normalized()
        return {f"P{k}": dict(parts=[f"P{k}_*"], shift=tuple(d * size * (first + gap * (k - 1))), note="cut piece %d of %d: in place it completes the whole" % (k, len(self.regions)))
                for k in range(1, len(self.regions) + 1)}

    def info(self):
        return {"pieces": len(self.regions),
                "order": "P1 is freed first; show the whole mesh until the first cut, then the pieces in its place",
                "planes": [{"point": [round(v, 4) for v in co], "normal": [round(v, 4) for v in no]} for co, no in self.planes()]}


def _whole(bm):
    bm.verts.index_update()
    piece = kit.Piece([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], None,
                      [(e.verts[0].index, e.verts[1].index) for e in bm.edges if not e.smooth], True)
    bm.free()
    return piece
