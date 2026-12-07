"""JamNova surfaces: a body modelled as one surface, with its features worked into it.

The kit (`jamnova_kit.py`) makes closed solids and seats them in each other. That is right for
parts that are separate things. It cannot change a surface once it exists, so a body made with it
can only be a plain solid with parts on it. This module is the other half: an editable surface
whose recesses, lips, slopes, steps and bosses are made out of the surface itself, the way the
reference packs are modelled. It is an addition. Nothing in the kit changes, and a kit solid can
be handed in (`Surface(kit.prism(...))`) and handed back (`surface.piece()`).

I model without seeing, so everything is chosen by description, never by clicking:

    faces, edges, verts     pick by direction, position, a test, or a name given earlier
    loop, ring, edge_at     the edge loop or edge ring through an edge; the edge nearest a point
    tag, tagged             name a set of faces so later steps (and paint) can find it again

    box, from_data,         start a surface: a box with loops, hand-written points and faces,
    loft, grid              sections joined by quads, a patch from rows of points
    add_face, bridge,       custom construction: one face, a band between two loops, a cap,
    fill, weld, join        stitching patches together, taking in another surface

    extrude, inset          the two basic moves on a face
    recess, protrude, lip,  integrated features: a pocket with sloped walls, a boss or raised
    groove                  panel, a raised rim, a panel line cut along edges
    cut_plane, loop_cut,    new edge loops: where a plane crosses the surface, or across an edge
    slide                   ring at a chosen fraction; move a loop along the surface
    move, scale, rotate,    shape what is selected: translate, scale about a pivot, turn,
    shear, taper, flatten   lean or slope (shear), narrow progressively (taper), make planar
    mirror                  model one half, get both

    bevel                   chosen edges only, with a width and a shading each ("hard" reads
                            as machined, "soft" as moulded)
    sharp, soft,            per-edge shading: mark edges hard or smooth one by one, or start
    sharp_by_angle          from an angle and then correct the exceptions
    crease, subdivide       Catmull-Clark smoothing with chosen edges held firm
    carve, union            booleans with cleanup, for the cuts a surface move cannot make

    check                   closed, outward-facing, no stray or zero-area geometry; triangles
    mesh, object, piece     the result: a Blender mesh, an object, or a kit Piece
    of, write               open an existing object's geometry to work on it again; put the
                            result back in place (the object keeps its position, parent,
                            materials, modifiers and properties)

Names. A name given with `tag` stays with its faces through every later step; a face that is
cut gives it to each part; faces an operation makes (walls, bands, bevels) have none until
given one. Name the faces of a shell before working on it: "the face that points this way"
stops being one face as soon as features are added.

Handles. Faces, edges and points chosen earlier can stop being valid when the surface changes
(a loop cut invalidates every point). After an operation, use what it returned, a name, or
choose again.

Opening again. An object written by a surface keeps that surface beside its mesh (many-sided
faces whole, held edges, names), and `Surface.of` opens exactly that. If anything else has
changed the object's mesh since (an unwrap, a hand edit in the viewport), `of` opens the mesh
as it now is instead: what the object is wins. Any other mesh object opens too, whoever made
it; its UVs ride along, and faces an operation makes take their neighbours'. Coordinates are
the object's own.

Units are studs. Faces must end up facing outwards (Roblox culls back faces); `check` says so.
Tests: pipeline/blender/tests/test_surface.py, and test_session.py for opening again.
"""
import hashlib
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import jamnova_kit as kit

EPS = 1e-7
TAG_LAYER = "jn_tag"          # on a mesh made from a surface: a face attribute, 0 for unnamed,
                              # else an id from Surface.names
CREASE_LAYER = "crease_edge"  # the names Blender's subdivision reads creases from
POINT_CREASE_LAYER = "crease_vert"
HELD = "jn_surface"           # on an object written by a surface: the mesh that keeps the surface as
                              # it was being worked, so `Surface.of` can open it again exactly
WRITTEN = "jn_written"        # ... and the digest of the object's own mesh as the surface left it

BMVert, BMEdge, BMFace = bmesh.types.BMVert, bmesh.types.BMEdge, bmesh.types.BMFace


def _unique(items):
    seen, out = set(), []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out


def _verts_of(geom):
    """The vertices of any mix of vertices, edges and faces, each once, in order met."""
    out = []
    for g in geom:
        if isinstance(g, BMVert):
            out.append(g)
        else:
            out.extend(g.verts)
    return _unique(out)


def _area_normal(faces):
    n = Vector((0.0, 0.0, 0.0))
    for f in faces:
        n += f.normal * f.calc_area()
    if n.length < EPS:
        raise ValueError("these faces have no common direction (their normals cancel)")
    return n.normalized()


def _centroid(verts):
    c = Vector((0.0, 0.0, 0.0))
    for v in verts:
        c += v.co
    return c / max(len(verts), 1)


def _border(faces):
    """Edges on the outline of a set of faces."""
    region = set(faces)
    return _unique(e for f in faces for e in f.edges if sum(1 for g in e.link_faces if g in region) == 1)


class Surface:
    """An editable surface. Methods return the faces or edges they made, so steps can be chained."""

    def __init__(self, bm=None):
        self.bm = bm if bm is not None else bmesh.new()
        self.names = {}                       # tag name -> id stored in the face layer
        self.home = None                      # the object this surface was opened from, if any
        self._layers()

    def _layers(self):
        # Made once, before anything is chosen: adding a layer invalidates every reference
        # already held to that kind of element.
        edges, verts = self.bm.edges.layers.float, self.bm.verts.layers.float
        self._crease = edges.get(CREASE_LAYER) or edges.new(CREASE_LAYER)
        self._point_crease = verts.get(POINT_CREASE_LAYER) or verts.new(POINT_CREASE_LAYER)
        # Names. While a surface is edited a face's name id is kept in its material index,
        # which every Blender operator copies whole. (A face attribute would be the obvious
        # place, but bevel blends attributes of the faces it joins, and two ids blended are a
        # third name.) Through a modifier, and on the way out, the ids travel as the face
        # attribute TAG_LAYER instead, and the material index goes back to zero.
        layers = self.bm.faces.layers.int
        layer = layers.get(TAG_LAYER)
        if layer is not None:
            for f in self.bm.faces:
                f.material_index = f[layer]
            layers.remove(layer)

    @staticmethod
    def _names_to_attribute(bm):
        layers = bm.faces.layers.int
        layer = layers.get(TAG_LAYER) or layers.new(TAG_LAYER)
        for f in bm.faces:
            f[layer] = f.material_index
            f.material_index = 0

    # ------------------------------------------------------------------ starting a surface
    @classmethod
    def box(cls, size=(1.0, 1.0, 1.0), centre=(0.0, 0.0, 0.0), cuts=(0, 0, 0)):
        """A closed box of quads. `cuts` adds that many evenly spaced loops across x, y and z."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts[:])
        bmesh.ops.translate(bm, vec=Vector(centre), verts=bm.verts[:])
        surface = cls(bm)
        for axis in range(3):
            lo = centre[axis] - size[axis] / 2
            for i in range(1, cuts[axis] + 1):
                point, normal = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
                point[axis], normal[axis] = lo + size[axis] * i / (cuts[axis] + 1), 1.0
                surface.cut_plane(point, normal)
        return surface

    @classmethod
    def from_data(cls, points, faces):
        """Custom construction: points and the faces that join them (lists of point indices,
        anticlockwise seen from outside)."""
        bm = bmesh.new()
        verts = [bm.verts.new(Vector(p)) for p in points]
        for face in faces:
            bm.faces.new([verts[i] for i in face])
        bm.normal_update()
        return cls(bm)

    @classmethod
    def loft(cls, rings, caps=True, wrap=False):
        """Sections joined by quads. `rings` are lists of points with the same count and the same
        direction of travel; `caps` closes the two ends; `wrap` joins the last ring to the first."""
        count = len(rings[0])
        if any(len(r) != count for r in rings):
            raise ValueError("every ring needs the same number of points")
        bm = bmesh.new()
        rows = [[bm.verts.new(Vector(p)) for p in ring] for ring in rings]
        pairs = list(zip(rows, rows[1:])) + ([(rows[-1], rows[0])] if wrap else [])
        for a, b in pairs:
            for i in range(count):
                j = (i + 1) % count
                bm.faces.new((a[i], a[j], b[j], b[i]))
        if caps and not wrap:
            bm.faces.new(list(reversed(rows[0])))
            bm.faces.new(rows[-1])
        surface = cls(bm)
        surface.face_outwards()
        return surface

    @classmethod
    def grid(cls, rows):
        """An open patch from rows of points (each row the same length): custom surfaces."""
        count = len(rows[0])
        if any(len(r) != count for r in rows):
            raise ValueError("every row needs the same number of points")
        bm = bmesh.new()
        vs = [[bm.verts.new(Vector(p)) for p in row] for row in rows]
        for a, b in zip(vs, vs[1:]):
            for i in range(count - 1):
                bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        bm.normal_update()
        return cls(bm)

    @classmethod
    def of(cls, obj):
        """The geometry of an existing object (or its name), opened to work on again. Change
        it with any of the operations, then `write()` puts it back in place. An object a surface
        wrote opens as that surface was; any other mesh opens as it is. Coordinates are the
        object's own, whatever its position in the scene."""
        ob = _object(obj)
        if ob.type != "MESH":
            raise ValueError(f"{ob.name} is not a mesh")
        held = ob.get(HELD)
        current = isinstance(held, bpy.types.Mesh) and ob.get(WRITTEN) == digest(ob.data)
        bm = bmesh.new()
        bm.from_mesh(held if current else ob.data)
        if bm.faces.layers.int.get(TAG_LAYER) is None and any(f.material_index for f in bm.faces):
            bm.free()
            raise ValueError(f"{ob.name} carries several materials on one mesh. A surface keeps its names where "
                             "Blender keeps a face's material, so separate the object by material first.")
        surface = cls(bm)
        names = ob.get("jn_tags")
        surface.names = {name: int(ident) for name, ident in (names.to_dict() if names is not None else {}).items()}
        surface.home = ob.name
        return surface

    def copy(self):
        other = Surface(self.bm.copy())
        other.names = dict(self.names)
        other.home = self.home
        return other

    # ------------------------------------------------------------------ choosing
    def faces(self, facing=None, within=None, where=None, tag=None, angle=20.0):
        """Faces chosen by description; every condition given must hold.

        facing: a direction; the face's normal lies within `angle` degrees of it.
        within: ((x0, y0, z0), (x1, y1, z1)); the face's centre is inside (None leaves a bound open).
        where:  a test on the face.   tag: a name given with `tag()`.
        """
        self.bm.normal_update()
        want = Vector(facing).normalized() if facing is not None else None
        limit = math.cos(math.radians(angle))
        ident = self.names.get(tag, -1) if tag is not None else None
        out = []
        for f in self.bm.faces:
            if want is not None and f.normal.dot(want) < limit:
                continue
            if ident is not None and f.material_index != ident:
                continue
            if within is not None and not _inside(f.calc_center_median(), within):
                continue
            if where is not None and not where(f):
                continue
            out.append(f)
        return out

    def edges(self, of=None, border_of=None, within=None, along=None, sharper=None, where=None, angle=10.0):
        """Edges chosen by description; every condition given must hold.

        of: all edges of these faces.        border_of: only the outline of these faces.
        within: both ends inside a box.      along: parallel to a direction, within `angle` degrees.
        sharper: the two faces meet at more than this many degrees.   where: a test on the edge.
        """
        self.bm.normal_update()
        if border_of is not None:
            pool = _border(border_of)
        elif of is not None:
            pool = _unique(e for f in of for e in f.edges)
        else:
            pool = list(self.bm.edges)
        want = Vector(along).normalized() if along is not None else None
        limit = math.cos(math.radians(angle))
        out = []
        for e in pool:
            if within is not None and not all(_inside(v.co, within) for v in e.verts):
                continue
            if want is not None:
                d = e.verts[1].co - e.verts[0].co
                if d.length < EPS or abs(d.normalized().dot(want)) < limit:
                    continue
            if sharper is not None and (len(e.link_faces) != 2 or math.degrees(e.calc_face_angle(0.0)) <= sharper):
                continue
            if where is not None and not where(e):
                continue
            out.append(e)
        return out

    def verts(self, of=None, within=None, where=None):
        pool = _verts_of(of) if of is not None else list(self.bm.verts)
        return [v for v in pool
                if (within is None or _inside(v.co, within)) and (where is None or where(v))]

    def edge_at(self, point, along=None, angle=20.0):
        """The edge whose middle is nearest a point; with `along`, only edges running that way."""
        pool = self.edges(along=along, angle=angle) if along is not None else list(self.bm.edges)
        if not pool:
            raise ValueError("no edge runs that way")
        target = Vector(point)
        return min(pool, key=lambda e: ((e.verts[0].co + e.verts[1].co) / 2 - target).length)

    def ring(self, edge):
        """The edge ring through an edge: the edges facing each other across a band of quads."""
        return [e for e, _, _ in _ring(edge)]

    def loop(self, edge):
        """The edge loop through an edge: end to end through four-way corners."""
        def walk(v):
            out, e, seen = [], edge, {edge}
            while True:
                nxt = _continue_loop(v, e)
                if nxt is None or nxt in seen:
                    return out, nxt is edge
                out.append(nxt)
                seen.add(nxt)
                v, e = nxt.other_vert(v), nxt

        forward, closed = walk(edge.verts[1])
        if closed:
            return [edge] + forward
        backward, _ = walk(edge.verts[0])
        return list(reversed(backward)) + [edge] + forward

    def tag(self, faces, name):
        """Name these faces. A face has one name; naming it again replaces the first. The name
        stays with the faces through every later step, and a face that is cut gives it to each
        part. Faces an operation makes (walls, bands, bevels) start with no name."""
        ident = self.names.setdefault(name, len(self.names) + 1)
        for f in faces:
            f.material_index = ident
        return faces

    def tagged(self, name):
        return self.faces(tag=name)

    # ------------------------------------------------------------------ the two basic moves
    def extrude(self, faces, distance=None, by=None):
        """Pull a region of faces out (or in, with a negative distance) along its own direction,
        or by the vector `by`. Returns (the moved faces, the new side faces)."""
        faces = list(faces)
        self.bm.normal_update()
        vec = Vector(by) if by is not None else _area_normal(faces) * distance
        made = bmesh.ops.extrude_face_region(self.bm, geom=faces)["geom"]
        top = [g for g in made if isinstance(g, BMFace)]
        bmesh.ops.translate(self.bm, vec=vec, verts=[g for g in made if isinstance(g, BMVert)])
        # The operator leaves the faces it started from in place, inside the solid. The moved
        # faces are copies of them and keep their names.
        bmesh.ops.delete(self.bm, geom=[f for f in faces if f.is_valid], context="FACES")
        region = set(top)
        sides = _unique(g for e in _border(top) for g in e.link_faces if g not in region)
        _unnamed(sides)
        self.bm.normal_update()
        return top, sides

    def inset(self, faces, width, depth=0.0, each=False):
        """Shrink a region inside a new band of faces. `each` insets every face on its own.
        Returns (the inner faces, the band)."""
        faces = list(faces)
        if each:
            band = bmesh.ops.inset_individual(self.bm, faces=faces, thickness=width, depth=depth,
                                              use_even_offset=True)["faces"]
        else:
            band = bmesh.ops.inset_region(self.bm, faces=faces, thickness=width, depth=depth,
                                          use_even_offset=True, use_boundary=True)["faces"]
        _unnamed(band)
        self.bm.normal_update()
        return faces, band

    # ------------------------------------------------------------------ integrated features
    def recess(self, faces, depth, margin=0.0, slope=0.0):
        """A pocket made out of the surface. `margin` leaves a border of the old surface round it;
        `slope` is how far the walls lean in on the way down (0 gives upright walls).
        Returns (floor, walls, border)."""
        faces = list(faces)
        border = self.inset(faces, margin)[1] if margin > 0 else []
        if slope > 0:
            walls = self.inset(faces, slope, depth=-depth)[1]
        else:
            faces, walls = self.extrude(faces, -depth)
        return faces, walls, border

    def protrude(self, faces, height, margin=0.0, taper=0.0):
        """A boss or raised panel made out of the surface: the mirror image of `recess`.
        Returns (top, walls, border)."""
        faces = list(faces)
        border = self.inset(faces, margin)[1] if margin > 0 else []
        if taper > 0:
            walls = self.inset(faces, taper, depth=height)[1]
        else:
            faces, walls = self.extrude(faces, height)
        return faces, walls, border

    def lip(self, faces, width, height, margin=0.0):
        """A raised rim just inside the outline of a region (round a deck, a tray, an opening).
        Returns (inside, rim top, rim walls)."""
        faces = list(faces)
        if margin > 0:
            self.inset(faces, margin)
        inside, band = self.inset(faces, width)
        top, walls = self.extrude(band, height)
        return inside, top, walls

    def groove(self, edges, width, depth):
        """A panel line cut along edges: the split between two doors, a seam round a housing.
        Returns the groove's faces."""
        self.bm.normal_update()
        made = bmesh.ops.bevel(self.bm, geom=list(edges), offset=width / 2, offset_type="OFFSET", segments=2,
                               profile=0.5, affect="EDGES", clamp_overlap=True)
        strip = set(_unnamed(made["faces"]))
        middle = set(v for f in strip for v in f.verts if all(g in strip for g in v.link_faces))
        self.bm.normal_update()
        # Each middle point goes `depth` below every surface it sits on, so the groove is as deep
        # round a corner as along a flat (moving along the point's own normal would make it
        # shallower wherever the surface turns).
        moves = []
        for v in middle:
            planes = []
            for f in v.link_faces:
                if all(f.normal.dot(n) < 0.9998 for n in planes):
                    planes.append(f.normal.copy())
            moves.append((v, _clear_of(planes, -depth)))
        for v, by in moves:
            v.co += by
        self.bm.normal_update()
        # Hard lines run along the groove (its two borders and its middle). Across it, an edge
        # is hard only where the surface itself turns a corner.
        for e in _unique(e for f in strip for e in f.edges):
            across = all(g in strip for g in e.link_faces) and not all(v in middle for v in e.verts)
            e.smooth = across and (len(e.link_faces) != 2 or e.calc_face_angle(0.0) <= math.radians(30.0))
        return list(strip)

    # ------------------------------------------------------------------ edge loops
    def cut_plane(self, point, normal, faces=None):
        """A new edge loop wherever a plane crosses the surface (or only the given faces)."""
        if faces is None:
            geom = self.bm.verts[:] + self.bm.edges[:] + self.bm.faces[:]
        else:
            geom = _verts_of(faces) + _unique(e for f in faces for e in f.edges) + list(faces)
        made = bmesh.ops.bisect_plane(self.bm, geom=geom, plane_co=Vector(point),
                                      plane_no=Vector(normal).normalized(), dist=1e-6)
        self.bm.normal_update()
        return [g for g in made["geom_cut"] if isinstance(g, BMEdge)]

    def loop_cut(self, edge, at=0.5, towards=None):
        """Cut loops across the edge ring through `edge`.

        `at` is one fraction or several, each measured along every ring edge from one side to
        the other. With `towards` (a direction) fractions run from the end facing away from it
        to the end facing it; without, from `edge.verts[0]`'s side. Returns one list of edges
        per fraction, in the order given. Points chosen before the cut are no longer valid
        (edges and faces are); choose them again.
        """
        fractions = [at] if isinstance(at, (int, float)) else list(at)
        if any(not 0.0 < f < 1.0 for f in fractions):
            raise ValueError("a loop cut lies strictly between the two sides (0 < at < 1)")
        ring = _ring(edge)
        if towards is not None:
            a, b = ring[0][1], ring[0][2]
            if (b.co - a.co).dot(Vector(towards)) < 0:
                ring = [(e, b, a) for e, a, b in ring]
        # Blender's edge subdivision invalidates every point reference held from before it (it
        # adds and removes a vertex layer of its own), so the ring is remembered as positions
        # and the new points are found again by where they lie.
        ends = [(a.co.copy(), b.co.copy()) for _, a, b in ring]
        order = sorted(range(len(fractions)), key=lambda i: fractions[i])
        made = bmesh.ops.subdivide_edges(self.bm, edges=[e for e, _, _ in ring], cuts=len(fractions),
                                         use_grid_fill=True, use_only_quads=True)
        fresh = [g for g in made["geom_inner"] if isinstance(g, BMVert)]
        rows = [[] for _ in fractions]
        for a_co, b_co in ends:
            chain = _between(fresh, a_co, b_co)
            if len(chain) != len(fractions):
                raise RuntimeError("the cut did not divide every ring edge; is the ring made of quads?")
            for slot, v in zip(order, chain):
                v.co = a_co.lerp(b_co, fractions[slot])
                rows[slot].append(v)
        loops = []
        for row in rows:
            members = set(row)
            loops.append(_unique(e for v in row for e in v.link_edges if e.other_vert(v) in members))
        self.bm.normal_update()
        return loops

    def slide(self, loop, amount, towards):
        """Move a loop along the surface: each point travels along the edge leaving it most
        nearly `towards`, by `amount` of that edge's length (0 to 1)."""
        members, want = set(loop), Vector(towards).normalized()
        moves = []
        for v in _verts_of(loop):
            rails = [e for e in v.link_edges if e not in members]
            best, score = None, 1e-6
            for e in rails:
                d = e.other_vert(v).co - v.co
                s = d.normalized().dot(want) if d.length > EPS else -1.0
                if s > score:
                    best, score = e, s
            if best is not None:
                moves.append((v, v.co.lerp(best.other_vert(v).co, amount)))
        for v, co in moves:
            v.co = co
        self.bm.normal_update()
        return loop

    # ------------------------------------------------------------------ shaping what is chosen
    def move(self, geom, by):
        bmesh.ops.translate(self.bm, vec=Vector(by), verts=_verts_of(geom))
        self.bm.normal_update()

    def scale(self, geom, factor, pivot=None):
        """Scale about a pivot (default: the middle of what is chosen). `factor` is one number
        or one per axis."""
        vs = _verts_of(geom)
        centre = Vector(pivot) if pivot is not None else _centroid(vs)
        f = Vector((factor,) * 3) if isinstance(factor, (int, float)) else Vector(factor)
        for v in vs:
            d = v.co - centre
            v.co = centre + Vector((d.x * f.x, d.y * f.y, d.z * f.z))
        self.bm.normal_update()

    def rotate(self, geom, degrees, axis, pivot=None):
        vs = _verts_of(geom)
        centre = Vector(pivot) if pivot is not None else _centroid(vs)
        turn = Matrix.Rotation(math.radians(degrees), 3, Vector(axis).normalized())
        for v in vs:
            v.co = centre + turn @ (v.co - centre)
        self.bm.normal_update()

    def shear(self, geom, along, by):
        """Lean or slope: each point moves by `by`, scaled by how far it lies along `along`
        (nothing at the near end of what is chosen, all of `by` at the far end)."""
        vs = _verts_of(geom)
        axis = Vector(along).normalized()
        span = [v.co.dot(axis) for v in vs]
        lo, hi = min(span), max(span)
        if hi - lo < EPS:
            raise ValueError("what is chosen has no extent along that direction")
        offset = Vector(by)
        for v, s in zip(vs, span):
            v.co += offset * ((s - lo) / (hi - lo))
        self.bm.normal_update()

    def taper(self, geom, along, to, start=1.0, pivot=None, axes=None):
        """Narrow (or flare) progressively: cross-sections are scaled by `start` at the near end
        of what is chosen and by `to` at the far end, about the line through `pivot` (default:
        the middle) running `along`. `axes` restricts the scaling to one direction across."""
        vs = _verts_of(geom)
        axis = Vector(along).normalized()
        centre = Vector(pivot) if pivot is not None else _centroid(vs)
        span = [v.co.dot(axis) for v in vs]
        lo, hi = min(span), max(span)
        if hi - lo < EPS:
            raise ValueError("what is chosen has no extent along that direction")
        only = Vector(axes).normalized() if axes is not None else None
        for v, s in zip(vs, span):
            k = start + (to - start) * ((s - lo) / (hi - lo))
            d = v.co - centre
            lengthwise = axis * d.dot(axis)
            across = d - lengthwise
            if only is not None:
                part = only * across.dot(only)
                across = across - part + part * k
            else:
                across = across * k
            v.co = centre + lengthwise + across
        self.bm.normal_update()

    def flatten(self, geom, point, normal):
        """Put what is chosen onto a plane: a designed flat where a surface had drifted."""
        n, p = Vector(normal).normalized(), Vector(point)
        for v in _verts_of(geom):
            v.co -= n * (v.co - p).dot(n)
        self.bm.normal_update()

    def mirror(self, axis="X", plane=0.0, keep=1):
        """Model one half, get both. Everything on the far side of the plane is cut away, the
        kept half (`keep` = 1 for the positive side, -1 for the negative) is copied across and
        the two are welded along the plane. Earlier handles are no longer valid."""
        i = "XYZ".index(axis.upper())
        point, normal = [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]
        point[i], normal[i] = plane, 1.0
        bm = self.bm
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(point),
                               plane_no=Vector(normal), dist=1e-6, clear_outer=keep < 0, clear_inner=keep > 0)
        # faces lying in the plane would end up inside the finished form
        flat = [f for f in bm.faces if all(abs(v.co[i] - plane) < 1e-6 for v in f.verts)]
        if flat:
            bmesh.ops.delete(bm, geom=flat, context="FACES")
        copy = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]
        for v in (g for g in copy if isinstance(g, BMVert)):
            v.co[i] = 2 * plane - v.co[i]
        bmesh.ops.reverse_faces(bm, faces=[g for g in copy if isinstance(g, BMFace)])
        seam = [v for v in bm.verts if abs(v.co[i] - plane) < 1e-6]
        bmesh.ops.remove_doubles(bm, verts=seam, dist=1e-5)
        bm.normal_update()
        return self

    # ------------------------------------------------------------------ custom construction
    def add_face(self, points_or_verts):
        """One more face, from existing vertices or new points (anticlockwise from outside)."""
        vs = [p if isinstance(p, BMVert) else self.bm.verts.new(Vector(p)) for p in points_or_verts]
        face = self.bm.faces.new(vs)
        self.bm.normal_update()
        return face

    def bridge(self, loop_a, loop_b):
        """A band of faces between two open loops of edges (a neck, a tunnel, a joined gap)."""
        made = bmesh.ops.bridge_loops(self.bm, edges=list(loop_a) + list(loop_b))
        self.bm.normal_update()
        return _unnamed(made["faces"])

    def fill(self, loop):
        """Close an open loop of edges with a face."""
        made = bmesh.ops.edgeloop_fill(self.bm, edges=list(loop))
        self.bm.normal_update()
        return _unnamed(made["faces"])

    def open_borders(self):
        """Edges with a face on one side only: where an open surface still has to be closed."""
        return [e for e in self.bm.edges if len(e.link_faces) == 1]

    def weld(self, distance=1e-4, verts=None):
        """Merge points that coincide: stitches patches and halves into one surface."""
        bmesh.ops.remove_doubles(self.bm, verts=list(verts) if verts is not None else self.bm.verts[:], dist=distance)
        self.bm.normal_update()
        return self

    def join(self, other):
        """Take in another surface's geometry as it stands (no boolean). Tags keep their names."""
        remap = self._adopt_names(other)
        made = {}
        for v in other.bm.verts:
            made[v] = self.bm.verts.new(v.co)
        for f in other.bm.faces:
            face = self.bm.faces.new([made[v] for v in f.verts])
            face.smooth = f.smooth
            face.material_index = remap.get(f.material_index, 0)
        for e in other.bm.edges:
            mine = self.bm.edges.get((made[e.verts[0]], made[e.verts[1]]))
            if mine is not None:
                mine.smooth = e.smooth
        self.bm.normal_update()
        return self

    def _adopt_names(self, other):
        """Give the other surface's tag names ids in this surface's list. Returns {their id: ours}."""
        remap = {0: 0}
        for name, ident in other.names.items():
            remap[ident] = self.names.setdefault(name, len(self.names) + 1)
        return remap

    def face_outwards(self):
        """Make a closed surface face outwards whatever order it was built in."""
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        if self.bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(self.bm, faces=self.bm.faces[:])
        self.bm.normal_update()
        return self

    # ------------------------------------------------------------------ edges and shading
    def bevel(self, edges, width, segments=1, shade="hard", profile=0.5):
        """Bevel these edges only. `shade` says what the result is: "hard" keeps the bevel's two
        borders as hard lines (a chamfer that reads as cut or machined), "soft" shades across
        them (the same geometry reads as moulded). Returns the bevel's faces."""
        if shade not in ("hard", "soft"):
            raise ValueError('shade is "hard" or "soft"')
        made = bmesh.ops.bevel(self.bm, geom=list(edges), offset=width, offset_type="OFFSET", segments=segments,
                               profile=profile, affect="EDGES", clamp_overlap=True)
        strip = set(_unnamed(made["faces"]))
        for f in strip:
            for e in f.edges:
                inside = all(g in strip for g in e.link_faces)
                e.smooth = True if inside else shade == "soft"
        self.bm.normal_update()
        return list(strip)

    def sharp(self, edges):
        """These edges shade as hard lines."""
        for e in edges:
            e.smooth = False
        return edges

    def soft(self, edges):
        """These edges shade smoothly, whatever their angle."""
        for e in edges:
            e.smooth = True
        return edges

    def sharp_by_angle(self, degrees=30.0, faces=None):
        """A starting point for shading: every edge whose faces meet at more than `degrees` is
        hard, the rest smooth. Correct the exceptions with `sharp` and `soft` afterwards."""
        self.bm.normal_update()
        pool = _unique(e for f in faces for e in f.edges) if faces is not None else self.bm.edges
        for e in pool:
            if len(e.link_faces) == 2:
                e.smooth = math.degrees(e.calc_face_angle(0.0)) <= degrees
        return self

    def crease(self, geom, weight=1.0):
        """Hold these edges and points firm under `subdivide` (1 keeps them fully sharp). A held
        loop keeps its line and its plane but rounds its own corners; hold the corner points as
        well to keep them."""
        for g in geom:
            if isinstance(g, BMVert):
                g[self._point_crease] = weight
            else:
                g[self._crease] = weight
        return geom

    def subdivide(self, levels=1, hold=None):
        """Catmull-Clark smoothing. Edges and points in `hold`, and those creased earlier, stay
        firm. Tags and hard edges carry over; earlier handles are no longer valid."""
        if hold:
            self.crease(hold)
        for f in self.bm.faces:
            f.smooth = True
        mesh = bpy.data.meshes.new("_jn_subdivide")
        self._names_to_attribute(self.bm)
        self.bm.to_mesh(mesh)
        ob = bpy.data.objects.new("_jn_subdivide", mesh)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new("subdivide", "SUBSURF")
        mod.subdivision_type = "CATMULL_CLARK"
        mod.levels = mod.render_levels = levels
        bpy.context.view_layer.update()
        out = bmesh.new()
        out.from_object(ob, bpy.context.evaluated_depsgraph_get())
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(mesh)
        self.bm.free()
        self.bm = out
        self._layers()
        self.bm.normal_update()
        return self

    # ------------------------------------------------------------------ booleans
    def carve(self, cutter, tag=None):
        """Cut another closed surface out of this one (an opening a surface move cannot make).
        `tag` names the faces the cut leaves (those the cutter had not already named), so they
        can be chosen afterwards. The cutter is used up; earlier handles are no longer valid."""
        return self._boolean(cutter, "DIFFERENCE", tag)

    def union(self, other, tag=None):
        """Merge another closed surface into this one as a single skin. `tag` names the faces
        that came from the other surface. It is used up; earlier handles are no longer valid."""
        return self._boolean(other, "UNION", tag)

    def _boolean(self, other, operation, tag=None):
        if tag is not None:                       # names the other's faces that have no name yet
            other.tag([f for f in other.bm.faces if f.material_index == 0], tag)
        remap = self._adopt_names(other)
        for f in other.bm.faces:
            f.material_index = remap.get(f.material_index, 0)

        def temp(bm, name):
            mesh = bpy.data.meshes.new(name)
            bm.to_mesh(mesh)
            ob = bpy.data.objects.new(name, mesh)
            bpy.context.scene.collection.objects.link(ob)
            return ob

        self._names_to_attribute(self.bm)
        self._names_to_attribute(other.bm)
        target, tool = temp(self.bm, "_jn_target"), temp(other.bm, "_jn_tool")
        mod = target.modifiers.new("bool", "BOOLEAN")
        mod.operation = operation
        mod.solver = "EXACT"
        mod.object = tool
        bpy.context.view_layer.update()
        out = bmesh.new()
        out.from_object(target, bpy.context.evaluated_depsgraph_get())
        for ob in (target, tool):
            mesh = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            bpy.data.meshes.remove(mesh)
        self.bm.free()
        other.bm.free()
        self.bm = out
        self._layers()
        # Merge the flat leftovers a boolean makes, but never across a hard edge or between two
        # named regions; then split what is left with more than four sides into convex faces,
        # because a later bevel can fill a hole in a face that surrounds one.
        bmesh.ops.dissolve_limit(self.bm, angle_limit=math.radians(0.5), verts=self.bm.verts[:],
                                 edges=self.bm.edges[:], delimit={"MATERIAL", "SHARP"})
        bmesh.ops.connect_verts_concave(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 4])
        self.bm.normal_update()
        return self

    # ------------------------------------------------------------------ checking and output
    def clean(self, distance=2e-4):
        """Merge coincident points and remove zero-length edges and zero-area faces, which a
        clamped bevel can leave and which an exporter would turn into broken triangles."""
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts[:], dist=distance)
        bmesh.ops.dissolve_degenerate(self.bm, dist=distance, edges=self.bm.edges[:])
        self.bm.normal_update()
        return self

    def triangles(self):
        return sum(len(f.verts) - 2 for f in self.bm.faces)

    def check(self):
        """What state the surface is in. `sound` is True when it is one or more closed skins
        facing outwards with nothing stray or degenerate."""
        bm = self.bm
        bm.normal_update()
        open_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
        branching = sum(1 for e in bm.edges if len(e.link_faces) > 2)
        wires = sum(1 for e in bm.edges if not e.link_faces)
        loose = sum(1 for v in bm.verts if not v.link_edges)
        zero = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
        closed = bool(bm.faces) and not (open_edges or branching or wires or loose)
        volume = bm.calc_volume(signed=True) if closed else None
        quads = sum(1 for f in bm.faces if len(f.verts) == 4)
        return {
            "faces": len(bm.faces), "triangles": self.triangles(), "quad_share": round(quads / max(len(bm.faces), 1), 3),
            "open_edges": open_edges, "branching_edges": branching, "wire_edges": wires, "loose_points": loose,
            "zero_area_faces": zero, "closed": closed, "volume": volume,
            "faces_outwards": None if volume is None else volume > 0,
            "hard_edges": sum(1 for e in bm.edges if not e.smooth),
            "tags": {name: sum(1 for f in bm.faces if f.material_index == ident) for name, ident in self.names.items()},
            "sound": closed and zero == 0 and volume is not None and volume > 0,
        }

    def _finished(self):
        """A copy ready to leave: every face smooth (hard edges do the separating), and faces
        with more than four sides split, so an exporter cannot make zero-area triangles of them."""
        bm = self.bm.copy()
        for layers, name in ((bm.edges.layers.float, CREASE_LAYER), (bm.verts.layers.float, POINT_CREASE_LAYER)):
            layer = layers.get(name)              # modelling aids, not part of the result
            if layer is not None:
                layers.remove(layer)
        big = [f for f in bm.faces if len(f.verts) > 4]
        if big:
            bmesh.ops.triangulate(bm, faces=big, ngon_method="BEAUTY")
        for f in bm.faces:
            f.smooth = True
        self._names_to_attribute(bm)
        bm.normal_update()
        return bm

    def mesh(self, name):
        """A Blender mesh of the surface as it stands. The surface stays editable."""
        bm = self._finished()
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        return mesh

    def object(self, name, collection=None, material=None, weighted=True):
        """An object in a collection (made if missing; an object of the same name is replaced).
        `weighted` bakes face-area-weighted normals, which keep flats flat next to soft bevels."""
        col = _collection(collection)
        old = col.objects.get(name)
        if old is not None:
            data, held = old.data, old.get(HELD)
            bpy.data.objects.remove(old, do_unlink=True)
            for mesh in (data, held):
                if isinstance(mesh, bpy.types.Mesh) and mesh.users == 0:
                    bpy.data.meshes.remove(mesh)
        ob = bpy.data.objects.new(name, self.mesh(name))
        col.objects.link(ob)
        if material is not None:
            ob.data.materials.append(material)
        self._hold(ob, weighted)
        self.home = ob.name
        return ob

    def write(self, obj=None, weighted=None):
        """Put the surface back into the object it was opened from (or `obj`), in place: the
        object, its position, parent, materials, modifiers and properties stay as they are, and
        only its geometry is replaced. `weighted` as in `object`; left out, it stays as the
        object had it. Returns the object. The surface stays editable."""
        if obj is None and self.home is None:
            raise ValueError("this surface was not opened from an object: say which to write to, or use object()")
        ob = _object(obj if obj is not None else self.home)
        if weighted is None:
            weighted = bool(ob.get("jn_weighted", True))
        bm = self._finished()
        bm.to_mesh(ob.data)
        bm.free()
        _forget_normals(ob.data)
        ob.data.update()
        self._hold(ob, weighted)
        self.home = ob.name
        return ob

    def _hold(self, ob, weighted):
        """What every object written by a surface carries: baked normals, the names, and the
        surface as it stands beside the finished mesh, so `of` can open it again exactly."""
        if weighted:
            _weighted_normals(ob)
        held = ob.get(HELD)
        if not isinstance(held, bpy.types.Mesh):
            held = bpy.data.meshes.new(ob.name + ".surface")
        bm = self.bm.copy()
        self._names_to_attribute(bm)
        bm.to_mesh(held)
        bm.free()
        _forget_normals(held)
        ob[HELD] = held
        ob[WRITTEN] = digest(ob.data)
        ob["jn_tags"] = dict(self.names)
        ob["jn_weighted"] = bool(weighted)
        bpy.context.view_layer.update()

    def piece(self, swatch=None):
        """The surface as a kit Piece, to be assembled, coloured and exported with kit parts.
        Its hard edges are exactly the ones marked here; the kit's angle rule is not applied."""
        bm = self._finished()
        bm.verts.index_update()
        marked = [(e.verts[0].index, e.verts[1].index) for e in bm.edges if not e.smooth]
        piece = kit.Piece([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces],
                          swatch, marked, True)
        bm.free()
        return piece


# ---------------------------------------------------------------------- helpers
# How each kind of mesh attribute is read whole: (property, number type, values per element).
_READ = {"FLOAT": ("value", np.float32, 1), "INT": ("value", np.int32, 1), "INT8": ("value", np.int32, 1),
         "BOOLEAN": ("value", bool, 1), "FLOAT_VECTOR": ("vector", np.float32, 3), "FLOAT2": ("vector", np.float32, 2),
         "FLOAT_COLOR": ("color", np.float32, 4), "BYTE_COLOR": ("color", np.float32, 4),
         "INT16_2D": ("value", np.int32, 2), "INT32_2D": ("value", np.int32, 2), "QUATERNION": ("value", np.float32, 4)}


def digest(mesh):
    """A short code for everything a mesh holds: its points, edges, faces and every attribute
    on them (UVs, hard edges, names, baked normals). Two meshes with the same code are the same,
    point for point and in the same order. Materials are not part of it."""
    code = hashlib.sha1()
    starts = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("loop_start", starts)
    code.update(starts.tobytes())
    for attribute in sorted(mesh.attributes, key=lambda a: a.name):
        code.update(f"{attribute.name}|{attribute.domain}|{attribute.data_type}|{len(attribute.data)}".encode())
        how = _READ.get(attribute.data_type)
        if how is not None and len(attribute.data):
            prop, kind, width = how
            values = np.empty(len(attribute.data) * width, dtype=kind)
            attribute.data.foreach_get(prop, values)
            code.update(values.tobytes())
    return code.hexdigest()


def _object(obj):
    if isinstance(obj, str):
        found = bpy.data.objects.get(obj)
        if found is None:
            raise ValueError(f"there is no object named {obj!r}")
        return found
    return obj


def _forget_normals(mesh):
    """Drop the baked normals a mesh brought with it: after an edit they describe the old shape."""
    stale = mesh.attributes.get("custom_normal")
    if stale is not None:
        mesh.attributes.remove(stale)


def _weighted_normals(ob):
    """Face-area-weighted normals baked into the object's mesh exactly as the kit bakes them,
    through a stand-in, so the object's own modifiers are left alone. Every object that shares
    the mesh gets the baked one."""
    stand_in = bpy.data.objects.new("_jn_normals", ob.data)
    bpy.context.scene.collection.objects.link(stand_in)
    try:
        kit.bake_weighted_normals([stand_in])
    finally:
        bpy.data.objects.remove(stand_in, do_unlink=True)


def _unnamed(faces):
    """Faces an operation has just made carry no name (Blender would hand them a neighbour's)."""
    for f in faces:
        f.material_index = 0
    return faces


def _inside(co, box):
    lo, hi = box
    for i in range(3):
        if lo is not None and lo[i] is not None and co[i] < lo[i] - 1e-6:
            return False
        if hi is not None and hi[i] is not None and co[i] > hi[i] + 1e-6:
            return False
    return True


def _collection(name):
    if name is None:
        return bpy.context.scene.collection
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def _across(loop, a):
    """In the quad of `loop` (which lies on a ring edge whose near end is `a`): the facing edge,
    its near end and its far end."""
    p0, p1 = loop.vert, loop.link_loop_next.vert
    opp = loop.link_loop_next.link_loop_next
    p2, p3 = opp.vert, opp.link_loop_next.vert
    return (opp.edge, p3, p2) if a is p0 else (opp.edge, p2, p3) if a is p1 else None


def _ring(edge):
    """The edge ring through `edge` as (edge, near end, far end), the near ends all on one side."""
    start = (edge, edge.verts[0], edge.verts[1])
    ring, seen = [start], {edge}
    for first, loop in enumerate(edge.link_loops):
        e, a, b = start
        while loop is not None and len(loop.face.verts) == 4:
            step = _across(loop, a)
            if step is None or step[0] in seen:
                break
            e, a, b = step
            seen.add(e)
            if first == 0:
                ring.append((e, a, b))
            else:
                ring.insert(0, (e, a, b))
            here = loop.face
            loop = next((l for l in e.link_loops if l.face is not here), None)
    return ring


def _continue_loop(v, e):
    """The next edge of an edge loop arriving at `v` along `e`: straight on through a four-way
    corner (the edge that shares no face with `e`); otherwise the loop ends."""
    if len(v.link_edges) != 4:
        return None
    faces = set(e.link_faces)
    onward = [x for x in v.link_edges if x is not e and not faces.intersection(x.link_faces)]
    return onward[0] if len(onward) == 1 else None


def _between(points, a_co, b_co):
    """Those of `points` lying on the segment from a_co to b_co, in order from a_co."""
    span = b_co - a_co
    length2 = span.length_squared
    if length2 < EPS * EPS:
        return []
    tol = 1e-5 * max(math.sqrt(length2), 1.0)
    found = []
    for v in points:
        d = v.co - a_co
        t = d.dot(span) / length2
        if 1e-6 < t < 1.0 - 1e-6 and (d - span * t).length <= tol:
            found.append((t, v))
    found.sort(key=lambda item: item[0])
    return [v for _, v in found]


def _clear_of(normals, distance):
    """The shortest move that takes a point `distance` out of every plane with these normals
    (negative: into the surface). One plane gives a move along its normal; two or three give the
    move along their corner that reaches the distance from each."""
    a = np.array([tuple(n) for n in normals], dtype=float)
    move = np.linalg.lstsq(a, np.full(len(normals), float(distance)), rcond=None)[0]
    return Vector(move)
