"""JamNova clay: forms that are shaped rather than assembled.

The kit seats solids in each other; `jamnova_surface` works features into one designed surface.
Neither makes a form whose surface flows: a grip that swells where the palm sits, a padded case,
a horn, a root, a creature. This module does it the way a sculptor does: block the mass out of
simple volumes, fuse them into one even skin, then push, pull, smooth and cut that skin with
brushes that have a place, a size and a falloff.

The result is dense (tens of thousands of faces). It is a source, not an asset:
`jamnova_bake` turns it into a light mesh that carries the detail in a normal map.

I model without seeing, so a brush is a call with numbers and every call is repeatable:

    ball, ellipsoid, capsule,   volumes to block out with
    limb                        a chain of capsules along a path
    Clay(parts, detail)         fuse volumes (and any Surface or kit solid) into one skin
    add, cut, slice, remesh     more mass fused on; mass taken away; a flat cut right through;
                                an even skin again

    grab                        move a region with a soft edge: the big moves (pull, lean, swell)
    inflate, draw               swell or sink along the surface's own direction, or along one
    flatten                     press towards a plane: a designed flat on a soft form
    smooth                      relax a region or the whole form
    ridge, crease, pinch        a raised or cut line along a path; tighten it
    trace                       turn rough points into a path that hugs the skin
    noise                       irregularity, for things that grew or weathered
    taper, bend, twist          the whole form, or part of it, along an axis
    only=, facing=              limit any of these to part of the form, or to the skin that
                                faces one way (a brush otherwise reaches the far side of a
                                thin form too)
    symmetry=                   mirror every brush across a plane; `symmetrize` makes it exact

    check                       closed, one skin, volume, counts, how even the skin is
    object                      the dense result as a Blender object
    Clay.of, write              take an existing object's mesh as clay, points as they are, to go
                                on shaping it; put the result back in place

Units are studs. `detail` is the size of the skin's faces: about a fiftieth of the form's size
keeps brushes smooth without making the mesh heavy.
Tests: pipeline/blender/tests/test_organic.py.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

import jamnova_kit as kit
from jamnova_workshop import Workshop

EPS = 1e-12


# ---------------------------------------------------------------------- volumes to block out with
def ball(centre, radius, rounds=4):
    """A sphere. `rounds` is how finely it is faceted before fusing (4 is plenty)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=rounds, radius=radius)
    bmesh.ops.translate(bm, vec=Vector(centre), verts=bm.verts[:])
    return bm


def ellipsoid(centre, radii, rotation=(0.0, 0.0, 0.0), rounds=4):
    """A sphere stretched to three radii, then turned (degrees about x, y, z)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=rounds, radius=1.0)
    turn = Euler([math.radians(a) for a in rotation]).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(centre)) @ turn @ Matrix.Diagonal((*radii, 1.0)),
                        verts=bm.verts[:])
    return bm


def capsule(a, b, radius, radius_b=None, rounds=3):
    """A rounded rod from a to b; give `radius_b` for one that tapers."""
    points = []
    for centre, r in ((a, radius), (b, radius if radius_b is None else radius_b)):
        sphere = ball(centre, r, rounds)
        points.extend(v.co.copy() for v in sphere.verts)
        sphere.free()
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    hull = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    inside = [g for g in hull["geom_interior"] if isinstance(g, bmesh.types.BMVert)]
    if inside:
        bmesh.ops.delete(bm, geom=inside, context="VERTS")
    kit.solid(bm)
    return bm


def limb(points, radii, rounds=3):
    """Capsules end to end along a path, one radius per point: a handle, a branch, a tail.
    The pieces overlap; `Clay` fuses them."""
    if len(points) != len(radii) or len(points) < 2:
        raise ValueError("a limb needs at least two points and one radius for each")
    bm = bmesh.new()
    for (a, ra), (b, rb) in zip(zip(points, radii), zip(points[1:], radii[1:])):
        _take(bm, capsule(a, b, ra, rb, rounds))
    return bm


def _take(bm, other):
    """Move another bmesh's geometry into bm."""
    made = {v: bm.verts.new(v.co) for v in other.verts}
    for f in other.faces:
        bm.faces.new([made[v] for v in f.verts])
    other.free()


def _as_bmesh(part):
    if isinstance(part, bmesh.types.BMesh):
        return part.copy()
    if isinstance(part, Clay):
        return part._bmesh()
    if hasattr(part, "bm"):                        # a jamnova_surface.Surface
        return part.bm.copy()
    if isinstance(part, kit.Piece):
        return kit.to_bm([part])
    if isinstance(part, bpy.types.Mesh):
        bm = bmesh.new()
        bm.from_mesh(part)
        return bm
    raise TypeError(f"cannot make clay from {type(part).__name__}")


def _joined(parts):
    if not isinstance(parts, (list, tuple)):
        parts = [parts]
    bm = bmesh.new()
    for part in parts:
        _take(bm, _as_bmesh(part))
    mesh = bpy.data.meshes.new("_jn_clay")
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def _evaluated(mesh, setup, others=()):
    """The mesh after one modifier, as a new mesh. `setup(object)` adds the modifier; `others`
    are objects the modifier refers to."""
    ob = bpy.data.objects.new("_jn_clay", mesh)
    try:
        setup(ob)
        with Workshop(ob, *others) as shop:
            return shop.evaluated(ob)
    finally:
        bpy.data.objects.remove(ob, do_unlink=True)


def _fused(mesh, detail):
    """One even skin round everything the mesh encloses (overlapping volumes become one)."""
    def setup(ob):
        mod = ob.modifiers.new("skin", "REMESH")
        mod.mode = "VOXEL"
        mod.voxel_size = detail
        mod.adaptivity = 0.0
        mod.use_smooth_shade = True

    out = _evaluated(mesh, setup)
    if len(out.polygons) == 0:
        bpy.data.meshes.remove(out)
        raise ValueError(f"nothing left at detail {detail}: the form is thinner than the skin's faces")
    # The remesher leaves a few points almost on top of each other. They make faces with no
    # area, which later steps (normals, retopology) trip over, so they are merged.
    bm = bmesh.new()
    bm.from_mesh(out)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=detail * 0.02)
    bmesh.ops.dissolve_degenerate(bm, dist=detail * 0.002, edges=bm.edges[:])
    bm.to_mesh(out)
    bm.free()
    return out


# ---------------------------------------------------------------------- the clay
class Clay:
    """A dense skin that is shaped with brushes. `parts` are volumes from this module, Surfaces,
    kit solids or meshes; they are fused into one skin whose faces are about `detail` across.

    The clay is held as arrays (`co`, the points, is the one brushes move). Nothing of it is
    kept in the Blender file until `object` is called."""

    def __init__(self, parts, detail=0.05, symmetry=None, plane=0.0, smooth=0):
        self.detail = float(detail)
        self.axis = None if symmetry is None else "XYZ".index(symmetry.upper())
        self.plane = float(plane)
        self.home = None                      # the object this clay was taken from, if any
        self._refuse(_joined(parts))
        if smooth:
            self.smooth(repeat=smooth)

    @classmethod
    def of(cls, obj, detail=None):
        """An existing object (or its name) as clay, to go on shaping it. Its points are taken
        exactly as they are: no new skin is made, so nothing already shaped is lost. `detail`
        and the symmetry are those the object was made with when a clay made it; otherwise
        `detail` is the mesh's own average edge. A clay holds only the form: UVs and other data
        on the mesh are not kept. Coordinates are the object's own."""
        ob = bpy.data.objects[obj] if isinstance(obj, str) else obj
        if ob.type != "MESH":
            raise ValueError(f"{ob.name} is not a mesh")
        kept = ob.get("jn_clay")
        kept = kept.to_dict() if kept is not None else {}
        clay = cls.__new__(cls)
        clay.axis = "XYZ".index(kept["symmetry"]) if kept.get("symmetry") else None
        clay.plane = float(kept.get("plane", 0.0))
        clay.home = ob.name
        clay._adopt(ob.data.copy())
        if detail is None:
            detail = kept.get("detail") or float(np.linalg.norm(clay.co[clay._edges[:, 0]] - clay.co[clay._edges[:, 1]], axis=1).mean())
        clay.detail = float(detail)
        return clay

    # ------------------------------------------------------------------ the skin as arrays
    def _adopt(self, mesh):
        """Take a mesh as the skin: it is read into arrays and removed."""
        n = len(mesh.vertices)
        co = np.empty(n * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", co)
        self.co = co.reshape(n, 3).astype(np.float64)
        e = np.empty(len(mesh.edges) * 2, dtype=np.int32)
        mesh.edges.foreach_get("vertices", e)
        self._edges = e.reshape(-1, 2)
        mesh.calc_loop_triangles()
        t = np.empty(len(mesh.loop_triangles) * 3, dtype=np.int32)
        mesh.loop_triangles.foreach_get("vertices", t)
        self._tris = t.reshape(-1, 3)
        self._corners = np.empty(len(mesh.loops), dtype=np.int32)       # every face's points, end to end
        mesh.loops.foreach_get("vertex_index", self._corners)
        self._starts = np.empty(len(mesh.polygons), dtype=np.int32)     # where each face begins in them
        mesh.polygons.foreach_get("loop_start", self._starts)
        self._degree = np.maximum(np.bincount(self._edges.ravel(), minlength=n), 1)
        bpy.data.meshes.remove(mesh)

    def _refuse(self, mesh):
        """Fuse a working mesh into one even skin, take that as the clay, remove the mesh."""
        try:
            self._adopt(_fused(mesh, self.detail))
        finally:
            bpy.data.meshes.remove(mesh)

    def _mesh(self, name="_jn_clay"):
        """The skin as a new Blender mesh, which the caller owns."""
        mesh = bpy.data.meshes.new(name)
        mesh.vertices.add(len(self.co))
        mesh.vertices.foreach_set("co", self.co.astype(np.float32).ravel())
        mesh.loops.add(len(self._corners))
        mesh.loops.foreach_set("vertex_index", self._corners)
        mesh.polygons.add(len(self._starts))
        mesh.polygons.foreach_set("loop_start", self._starts)
        mesh.polygons.foreach_set("use_smooth", np.ones(len(self._starts), dtype=bool))
        mesh.update(calc_edges=True)
        return mesh

    def _bmesh(self):
        mesh = self._mesh()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
        return bm

    def normals(self):
        """The direction the skin faces at every point."""
        p, t = self.co, self._tris
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        vn = np.empty_like(p)
        for a in range(3):
            vn[:, a] = np.bincount(t.ravel(), weights=np.repeat(fn[:, a], 3), minlength=len(p))
        return vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), EPS)

    # ------------------------------------------------------------------ how a brush is limited
    @staticmethod
    def _falloff(distance, radius, falloff):
        x = np.clip(distance / radius, 0.0, 1.0)
        if callable(falloff):
            w = falloff(x)
        elif falloff == "smooth":
            w = (1.0 - x * x) ** 2
        elif falloff == "round":
            w = np.sqrt(1.0 - x * x)
        elif falloff == "sharp":
            w = (1.0 - x) ** 2
        elif falloff == "linear":
            w = 1.0 - x
        elif falloff == "flat":
            w = np.ones_like(x)
        else:
            raise ValueError('falloff is "smooth", "round", "sharp", "linear", "flat" or a function of 0..1')
        return np.where(distance < radius, w, 0.0)

    def _limit(self, w, only, facing):
        """`only` limits a brush to part of the form: weights (one per point), or a test given
        every point's position and normal as arrays, returning weights or True/False for each.
        `facing` (a direction) limits it to the skin that faces that way, fading out towards
        the silhouette. Without it a brush reaches everything inside its radius, the far side
        of a thin form included."""
        if facing is not None:
            facing = np.array(facing, dtype=float)
            facing /= max(float(np.linalg.norm(facing)), EPS)
            x = np.clip((self.normals() @ facing) / 0.35, 0.0, 1.0)
            w = w * (x * x * (3.0 - 2.0 * x))
        if only is None:
            return w
        if callable(only):
            only = only(self.co, self.normals())
        return w * np.asarray(only, dtype=float)

    def _flip(self, kind, value):
        if value is None:
            return None
        value = np.array(value, dtype=float)
        if kind == "point":
            value[..., self.axis] = 2.0 * self.plane - value[..., self.axis]
        else:
            value[..., self.axis] = -value[..., self.axis]
        return value

    def _stroke(self, dab, *args):
        """Apply a brush, and its mirror image if the clay is symmetric. `dab(*values)` returns
        (weights, displacement); args are ("point" | "vector", value) pairs. Where the two
        images overlap they are blended, so a stroke on the mirror plane is not doubled."""
        values = [None if v is None else np.array(v, dtype=float) for _, v in args]
        w, d = dab(*values)
        if self.axis is not None:
            w2, d2 = dab(*[self._flip(kind, v) for kind, v in args])
            d = (d + d2) * (np.maximum(w, w2) / np.maximum(w + w2, EPS))[:, None]
        self.co = self.co + d
        return self

    def _distance(self, at):
        return np.linalg.norm(self.co - at, axis=1)

    def _path_distance(self, path):
        """Distance from every point to a polyline, and the nearest point on it."""
        path = np.asarray(path, dtype=float)
        if len(path) == 1:
            return self._distance(path[0]), np.broadcast_to(path[0], self.co.shape).copy()
        best = np.full(len(self.co), np.inf)
        nearest = np.zeros_like(self.co)
        for a, b in zip(path[:-1], path[1:]):
            ab = b - a
            t = np.clip(((self.co - a) @ ab) / max(float(ab @ ab), EPS), 0.0, 1.0)
            q = a + t[:, None] * ab
            d = np.linalg.norm(self.co - q, axis=1)
            closer = d < best
            best[closer] = d[closer]
            nearest[closer] = q[closer]
        return best, nearest

    def trace(self, points, spacing=None):
        """A path that hugs the skin: the line through `points`, divided into steps of about
        `spacing` (default: twice the detail), each moved to the nearest point of the skin.
        Rough points held near the form are enough; strokes along the result keep an even
        depth, where a path floating off the skin would not."""
        points = np.asarray(points, dtype=float)
        step = float(spacing) if spacing is not None else 2.0 * self.detail
        dense = [points[0]]
        for a, b in zip(points[:-1], points[1:]):
            count = max(int(math.ceil(float(np.linalg.norm(b - a)) / step)), 1)
            dense.extend(a + (b - a) * (i / count) for i in range(1, count + 1))
        on_skin = []
        for p in dense:
            q = self.co[int(np.argmin(((self.co - p) ** 2).sum(axis=1)))]
            if not on_skin or float(np.linalg.norm(q - on_skin[-1])) > 1e-9:
                on_skin.append(q.copy())
        return np.array(on_skin)

    # ------------------------------------------------------------------ brushes
    def grab(self, at, radius, by, falloff="smooth", only=None, facing=None):
        """Move the region round `at` by a vector, fading to nothing at `radius`."""
        def dab(at, by, facing):
            w = self._limit(self._falloff(self._distance(at), radius, falloff), only, facing)
            return w, w[:, None] * by
        return self._stroke(dab, ("point", at), ("vector", by), ("vector", facing))

    def inflate(self, at, radius, amount, falloff="smooth", only=None, facing=None):
        """Swell (or, with a negative amount, sink) along the skin's own direction."""
        normals = self.normals()

        def dab(at, facing):
            w = self._limit(self._falloff(self._distance(at), radius, falloff), only, facing)
            return w, (w * amount)[:, None] * normals
        return self._stroke(dab, ("point", at), ("vector", facing))

    def draw(self, at, radius, amount, direction=None, falloff="smooth", only=None, facing=None):
        """Raise or sink a region along one direction (default: the way the region faces as a
        whole), which keeps a bump from ballooning sideways."""
        normals = self.normals()

        def dab(at, direction, facing):
            w = self._limit(self._falloff(self._distance(at), radius, falloff), only, facing)
            if direction is None:
                direction = (w[:, None] * normals).sum(axis=0)
            direction = direction / max(float(np.linalg.norm(direction)), EPS)
            return w, (w * amount)[:, None] * direction
        return self._stroke(dab, ("point", at), ("vector", direction), ("vector", facing))

    def flatten(self, at, radius, normal=None, through=None, strength=1.0, falloff="smooth", only=None, facing=None):
        """Press the region round `at` towards a plane. By default the plane is the region's
        own: it faces the way the region faces as a whole and passes through its middle, so
        bumps come down and hollows come up. Give `normal` and `through` (a point on the
        plane) for a designed flat."""
        normals = self.normals()

        def dab(at, normal, through, facing):
            w = self._limit(self._falloff(self._distance(at), radius, falloff), only, facing)
            if normal is None:
                normal = (w[:, None] * normals).sum(axis=0)
            normal = normal / max(float(np.linalg.norm(normal)), EPS)
            if through is None:
                through = (w[:, None] * self.co).sum(axis=0) / max(float(w.sum()), EPS)
            height = (self.co - through) @ normal
            return w, -(w * strength * height)[:, None] * normal
        return self._stroke(dab, ("point", at), ("vector", normal), ("point", through), ("vector", facing))

    def ridge(self, path, radius, height, falloff="smooth", only=None, facing=None):
        """A raised line along a path of points lying on or near the skin."""
        normals = self.normals()

        def dab(path, facing):
            w = self._limit(self._falloff(self._path_distance(path)[0], radius, falloff), only, facing)
            return w, (w * height)[:, None] * normals
        return self._stroke(dab, ("point", path), ("vector", facing))

    def crease(self, path, radius, depth, falloff="sharp", only=None, facing=None):
        """A cut line along a path: a fold, a seam, a groove for a finger."""
        return self.ridge(path, radius, -depth, falloff, only, facing)

    def pinch(self, path, radius, strength=0.5, falloff="smooth", only=None, facing=None):
        """Draw the skin towards a path (0 to 1): tightens a ridge or a crease into a line."""
        def dab(path, facing):
            distance, nearest = self._path_distance(path)
            w = self._limit(self._falloff(distance, radius, falloff), only, facing)
            return w, (w * strength)[:, None] * (nearest - self.co)
        return self._stroke(dab, ("point", path), ("vector", facing))

    def smooth(self, at=None, radius=None, strength=0.5, repeat=4, keep_volume=False, falloff="smooth",
               only=None, facing=None):
        """Relax the skin: round `at` within `radius`, or everywhere. Each pass moves a point
        part of the way to the middle of its neighbours, which flattens lumps of any size and
        shrinks the form a little. `keep_volume` follows each pass with one that pushes back
        out: fine roughness goes, the broad shape and the volume stay."""
        if at is None:
            w = self._limit(np.ones(len(self.co)), only, facing)
        else:
            at = np.array(at, dtype=float)
            w = self._limit(self._falloff(self._distance(at), radius, falloff), only, facing)
            if self.axis is not None:
                other = self._falloff(self._distance(self._flip("point", at)), radius, falloff)
                w = np.maximum(w, self._limit(other, only, self._flip("vector", facing)))
        e0, e1, n = self._edges[:, 0], self._edges[:, 1], len(self.co)

        def step(amount):
            mean = np.empty_like(self.co)
            for a in range(3):
                mean[:, a] = (np.bincount(e0, weights=self.co[e1, a], minlength=n)
                              + np.bincount(e1, weights=self.co[e0, a], minlength=n))
            mean /= self._degree[:, None]
            self.co = self.co + (w * amount)[:, None] * (mean - self.co)

        for _ in range(repeat):
            step(strength)
            if keep_volume:
                step(-strength / (1.0 - 0.1 * strength))      # Taubin's second pass
        return self

    def noise(self, scale, amount, seed=0, octaves=3, only=None):
        """Irregularity along the skin's own direction: lumps about `scale` across, up to
        `amount` high. The same seed gives the same result."""
        field = np.zeros(len(self.co))
        size, gain, total = float(scale), 1.0, 0.0
        for octave in range(octaves):
            field += gain * _value_noise(self.co / size, seed + 101 * octave)
            total += gain
            size, gain = size / 2.0, gain / 2.0
        w = self._limit(np.ones(len(self.co)), only, None)
        self.co = self.co + (w * amount * field / total)[:, None] * self.normals()
        return self

    # ------------------------------------------------------------------ the form as a whole
    def _along(self, a, b):
        a, b = np.array(a, dtype=float), np.array(b, dtype=float)
        axis = b - a
        length = float(np.linalg.norm(axis))
        if length < 1e-9:
            raise ValueError("the two ends are the same point")
        axis /= length
        return a, axis, length, (self.co - a) @ axis

    def taper(self, a, b, to, start=1.0, only=None):
        """Scale cross-sections about the line from a to b: by `start` at a and by `to` at b,
        changing evenly between (and holding beyond the ends)."""
        a, axis, length, s = self._along(a, b)
        k = start + (to - start) * np.clip(s / length, 0.0, 1.0)
        across = (self.co - a) - s[:, None] * axis
        moved = a + s[:, None] * axis + across * k[:, None]
        w = self._limit(np.ones(len(self.co)), only, None)
        self.co = self.co + w[:, None] * (moved - self.co)
        return self

    def twist(self, a, b, degrees, only=None):
        """Turn cross-sections about the line from a to b: not at all at a, by `degrees` at b."""
        a, axis, length, s = self._along(a, b)
        angle = math.radians(degrees) * np.clip(s / length, 0.0, 1.0)
        across = (self.co - a) - s[:, None] * axis
        cos, sin = np.cos(angle)[:, None], np.sin(angle)[:, None]
        turned = across * cos + np.cross(axis, across) * sin
        moved = a + s[:, None] * axis + turned
        w = self._limit(np.ones(len(self.co)), only, None)
        self.co = self.co + w[:, None] * (moved - self.co)
        return self

    def bend(self, a, b, degrees, towards, only=None):
        """Bend the stretch from a to b into an arc of `degrees`, curling towards a direction.
        What lies before a stays; what lies beyond b carries on straight from the arc's end."""
        a, axis, length, s = self._along(a, b)
        side = np.array(towards, dtype=float)
        side -= (side @ axis) * axis
        norm = float(np.linalg.norm(side))
        if norm < 1e-9:
            raise ValueError("`towards` must not run along the line from a to b")
        side /= norm
        theta = math.radians(degrees)
        if abs(theta) < 1e-9:
            return self
        radius = length / theta
        rel = self.co - a
        u = rel @ side
        third = rel - s[:, None] * axis - u[:, None] * side
        phi = np.clip(s, 0.0, length) / radius
        over = np.maximum(s - length, 0.0)
        reach = radius - u
        along = reach * np.sin(phi) + over * np.cos(phi)
        across = radius - reach * np.cos(phi) + over * np.sin(phi)
        bent = a + along[:, None] * axis + across[:, None] * side + third
        moved = np.where((s > 0.0)[:, None], bent, self.co)
        w = self._limit(np.ones(len(self.co)), only, None)
        self.co = self.co + w[:, None] * (moved - self.co)
        return self

    # ------------------------------------------------------------------ mass
    def remesh(self, detail=None, smooth=0):
        """A fresh, even skin over the form as it stands (after heavy grabbing the faces are
        stretched and brushes turn lumpy). A new `detail` also changes how fine the skin is."""
        if detail is not None:
            self.detail = float(detail)
        self._refuse(self._mesh())
        if smooth:
            self.smooth(repeat=smooth)
        return self

    def add(self, parts, smooth=0):
        """Fuse more volumes onto the form."""
        self._refuse(_joined([self] + (list(parts) if isinstance(parts, (list, tuple)) else [parts])))
        if smooth:
            self.smooth(repeat=smooth)
        return self

    def cut(self, parts, smooth=0):
        """Take volumes away from the form."""
        loose = _joined(parts)
        try:
            tool_mesh = _fused(loose, self.detail)
        finally:
            bpy.data.meshes.remove(loose)
        tool = bpy.data.objects.new("_jn_clay_tool", tool_mesh)
        mine = self._mesh()

        def setup(ob):
            mod = ob.modifiers.new("cut", "BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.object = tool
            solvers = {i.identifier for i in mod.bl_rna.properties["solver"].enum_items}
            mod.solver = "MANIFOLD" if "MANIFOLD" in solvers else "EXACT"

        try:
            carved = _evaluated(mine, setup, others=(tool,))
        finally:
            bpy.data.objects.remove(tool, do_unlink=True)
            bpy.data.meshes.remove(tool_mesh)
            bpy.data.meshes.remove(mine)
        self._refuse(carved)
        if smooth:
            self.smooth(repeat=smooth)
        return self

    def slice(self, point, normal, smooth=0):
        """Cut the form with a plane and close it: everything on the side `normal` points to
        goes, leaving a designed flat (a base to stand on, a face that meets another part).
        A brush cannot do this: `flatten` moves whatever skin it reaches, wherever it is."""
        bm = self._bmesh()
        cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector(point),
                                     plane_no=Vector(normal).normalized(), clear_outer=True, dist=1e-7)
        rim = [g for g in cut["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
        if rim:
            bmesh.ops.edgeloop_fill(bm, edges=rim)
        mesh = bpy.data.meshes.new("_jn_clay")
        bm.to_mesh(mesh)
        bm.free()
        self._refuse(mesh)
        if smooth:
            self.smooth(repeat=smooth)
        return self

    def symmetrize(self, keep=1):
        """Make the form exactly symmetric: the half on the `keep` side of the mirror plane
        (1 positive, -1 negative) replaces the other."""
        if self.axis is None:
            raise ValueError("this clay has no mirror plane; give symmetry= when making it")
        from jamnova_surface import Surface
        half = Surface(self._bmesh())
        half.mirror("XYZ"[self.axis], self.plane, keep)
        mesh = bpy.data.meshes.new("_jn_clay")
        half.bm.to_mesh(mesh)
        half.bm.free()
        self._adopt(mesh)
        return self

    # ------------------------------------------------------------------ checking and output
    def check(self):
        """What state the clay is in. `sound` is True for one closed skin facing outwards."""
        bm = self._bmesh()
        open_edges = sum(1 for e in bm.edges if not e.is_manifold)
        volume = bm.calc_volume(signed=True)
        bm.free()
        lengths = np.linalg.norm(self.co[self._edges[:, 0]] - self.co[self._edges[:, 1]], axis=1)
        skins = _skins(len(self.co), self._edges)
        closed = open_edges == 0 and len(self.co) > 0
        return {
            "points": len(self.co), "faces": len(self._starts), "triangles": len(self._tris),
            "closed": closed, "skins": skins, "volume": volume, "faces_outwards": volume > 0,
            "low": tuple(float(v) for v in self.co.min(axis=0)), "high": tuple(float(v) for v in self.co.max(axis=0)),
            "edge_mean": float(lengths.mean()), "edge_spread": float(lengths.std() / max(lengths.mean(), EPS)),
            "sound": closed and skins == 1 and volume > 0 and bool(np.isfinite(self.co).all()),
        }

    def object(self, name, collection=None, material=None):
        """The dense form as an object (a copy; the clay can still be worked). An object of the
        same name in the collection is replaced."""
        col = bpy.context.scene.collection
        if collection is not None:
            col = bpy.data.collections.get(collection)
            if col is None:
                col = bpy.data.collections.new(collection)
                bpy.context.scene.collection.children.link(col)
        old = col.objects.get(name)
        if old is not None:
            data = old.data
            bpy.data.objects.remove(old, do_unlink=True)
            if data is not None and data.users == 0:
                bpy.data.meshes.remove(data)
        ob = bpy.data.objects.new(name, self._mesh(name))
        col.objects.link(ob)
        if material is not None:
            ob.data.materials.append(material)
        self._remember(ob)
        bpy.context.view_layer.update()
        return ob

    def write(self, obj=None):
        """Put the clay back into the object it was taken from (or `obj`), in place: the
        object, its position, parent, materials, modifiers and properties stay, and only its
        form is replaced. Returns the object. The clay can still be worked."""
        if obj is None and self.home is None:
            raise ValueError("this clay was not taken from an object: say which to write to, or use object()")
        target = obj if obj is not None else self.home
        ob = bpy.data.objects[target] if isinstance(target, str) else target
        old, new = ob.data, self._mesh("_jn_clay")
        for material in old.materials:
            new.materials.append(material)
        name = old.name
        for user in [o for o in bpy.data.objects if o.data is old]:
            user.data = new
        bpy.data.meshes.remove(old)
        new.name = name
        self._remember(ob)
        bpy.context.view_layer.update()
        return ob

    def _remember(self, ob):
        ob["jn_clay"] = {"detail": self.detail, "symmetry": "" if self.axis is None else "XYZ"[self.axis], "plane": self.plane}
        self.home = ob.name


# ---------------------------------------------------------------------- helpers
def _skins(count, edges):
    """How many separate pieces the points form."""
    label = np.arange(count)
    while True:
        low = np.minimum(label[edges[:, 0]], label[edges[:, 1]])
        fresh = label.copy()
        np.minimum.at(fresh, edges[:, 0], low)
        np.minimum.at(fresh, edges[:, 1], low)
        fresh = fresh[fresh]                           # jump to the label's own label
        if np.array_equal(fresh, label):
            return int(len(np.unique(label)))
        label = fresh


def _hash(ix, iy, iz, seed):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    h = h ^ (h >> 16)
    return (h & 0xFFFFFF).astype(np.float64) / float(0xFFFFFF) * 2.0 - 1.0


def _value_noise(p, seed):
    """Smooth noise in -1..1 on a unit lattice, for arrays of points."""
    base = np.floor(p).astype(np.int64)
    f = p - base
    f = f * f * (3.0 - 2.0 * f)
    out = np.zeros(len(p))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                weight = (np.where(dx, f[:, 0], 1 - f[:, 0]) * np.where(dy, f[:, 1], 1 - f[:, 1])
                          * np.where(dz, f[:, 2], 1 - f[:, 2]))
                out += weight * _hash(base[:, 0] + dx, base[:, 1] + dy, base[:, 2] + dz, seed)
    return out
