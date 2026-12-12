"""JamNova paint: a kit-built asset painted down to one mesh with one texture of its own.

The kit builds an asset as many parts coloured from a swatch atlas (its own, or a shared one). That is the editable
source and stays as it is. This module makes the finished article from it (C62):

    p = Painter(parts, "CAM09v10", swatches=atlas_image, scale=2 / 3)
    p.occlude(); p.light(); p.edges()                  # painted shadow, light and caught edges
    p.decal(p.part("Screen"), FK, cx, cz, w, h, picture)    # a picture laid on by projection
    main, neon = p.finish(folder, "camera-tier-09-v10", split={"Neon": ["Pipe"]})

The parts are joined (copies; the source is untouched), faces buried inside other parts are
removed, the whole is unwrapped into one texture, occlusion is baked, and every texel then knows
where on the surface it lies, which way it faces, which part it belongs to and what colour the
kit gave it. Painting is array arithmetic on those facts, in the colours as they should look.
Positions are handed over in the build script's own units (`scale` is the build's scale), so a
picture is placed with the same drawing planes and numbers that placed the geometry.

It stands on `jamnova_bake` (join, unwrap, bake, Canvas, export) and adds no bake of its own.
"""
import contextlib
import fnmatch
import hashlib
import inspect
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

import jamnova_bake as bake
from jamnova_workshop import Workshop

_PICTURES = {}


def picture(path):
    """A PNG as an array (h, w, 4), row 0 at the bottom, values as they should look. Read again
    whenever the file changes."""
    stamp = os.path.getmtime(path)
    if _PICTURES.get(path, (None,))[0] != stamp:
        image = bpy.data.images.load(path, check_existing=True)
        image.reload()
        image.colorspace_settings.name = "sRGB"
        _PICTURES[path] = (stamp, bake.pixels(image).astype(np.float64).copy())
    return _PICTURES[path][1]


def sample(img, u, v):
    """Bilinear lookup of an (h, w, c) array at UVs (clamped to the image)."""
    h, w = img.shape[:2]
    x, y = np.clip(u * w - 0.5, 0, w - 1), np.clip(v * h - 0.5, 0, h - 1)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
    fx, fy = (x - x0)[..., None], (y - y0)[..., None]
    return (img[y0, x0] * (1 - fx) + img[y0, x1] * fx) * (1 - fy) + (img[y1, x0] * (1 - fx) + img[y1, x1] * fx) * fy


def smooth(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    """a towards b by t. t may be one number, one per texel beside colours per texel, or one per
    texel beside two plain colours."""
    a, b, t = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64), np.asarray(t, dtype=np.float64)
    nd = max(a.ndim, b.ndim)
    return a + (b - a) * (t[..., None] if t.ndim and (t.ndim == nd - 1 or (nd == 1 and t.shape[-1] != 1)) else t)


def luma(c):
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def noise(p, cell, seed=0):
    """Smooth value noise 0..1 over positions (.., 3), one blob per `cell` of distance."""
    rng = np.random.default_rng(seed)
    table = rng.random((32, 32, 32))
    q = p / cell
    i = np.floor(q).astype(int)
    f = q - i
    f = f * f * (3 - 2 * f)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * table[(i[..., 0] + dx) % 32, (i[..., 1] + dy) % 32, (i[..., 2] + dz) % 32]
    return out


_SKY = [(math.sqrt(1 - z * z) * math.cos(2.39996 * k), math.sqrt(1 - z * z) * math.sin(2.39996 * k), z)
        for k, z in ((k, (k + 0.5) / 32) for k in range(32))]                     # 32 directions over a hemisphere


def _shows(tree, face, lift):
    """Whether any ray from just inside a face's corners and edges gets away without meeting
    the mesh: the face can be seen from somewhere."""
    n = face.normal
    if n.length < 0.5:
        return True                                        # no area to speak of: leave it be
    t = n.orthogonal().normalized()
    b = n.cross(t)
    centre = face.calc_center_median()
    for loop in face.loops:
        corner, middle = loop.vert.co, (loop.vert.co + loop.link_loop_next.vert.co) / 2
        for start in (corner.lerp(centre, 0.03), middle.lerp(centre, 0.03), corner.lerp(centre, 0.12), middle.lerp(centre, 0.12)):
            origin = start + n * lift
            for x, y, z in _SKY:
                if tree.ray_cast(origin, t * x + b * y + n * z)[0] is None:
                    return True
    return False


SMOOTH_EDGE = 65.0      # with edges="shading": a smooth edge sharper than this still reads as an edge


def _hard_edges(mesh, bm, tolerance=2.0):
    """Indices (as in `bm`, made from `mesh`) of the edges across which the shading breaks: at
    either end, the two faces' corner normals differ by more than `tolerance` degrees. Hard
    edges, flat-shaded faces and split custom normals all count; a smoothly shaded facet does not."""
    n = len(mesh.loops)
    normal = np.empty(n * 3, dtype=np.float32)
    mesh.corner_normals.foreach_get("vector", normal)
    normal = normal.reshape(-1, 3)
    vert = np.empty(n, dtype=np.int32)
    mesh.loops.foreach_get("vertex_index", vert)
    start = np.empty(len(mesh.polygons), dtype=np.int32)
    total = np.empty(len(mesh.polygons), dtype=np.int32)
    mesh.polygons.foreach_get("loop_start", start)
    mesh.polygons.foreach_get("loop_total", total)
    poly = np.repeat(np.arange(len(mesh.polygons)), total)
    corner = {(int(f), int(v)): i for i, (f, v) in enumerate(zip(poly, vert))}
    cos = math.cos(math.radians(tolerance))
    hard = set()
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        f, g = e.link_faces[0].index, e.link_faces[1].index
        for v in e.verts:
            a, b = corner.get((f, v.index)), corner.get((g, v.index))
            if a is None or b is None or float(normal[a] @ normal[b]) < cos:
                hard.add(e.index)
                break
    return hard


class Painter:
    def __init__(self, parts, name, swatches, size=1024, scale=1.0, weights=None, angle=66.0, margin=0.004, samples=32,
                 cull=True, edge_angle=28.0, clear=(), edges="angle"):
        """`parts` are the kit's objects; `swatches` the image their UVs point into. `weights`
        gives parts more (or less) room in the texture: {"Screen*": 2.5, "Rivets": 0.6}.
        `clear` names parts that will be see-through in the game (a pane of glass, given its
        own mesh by `finish(split=...)`): they hide nothing and cast no painted shadow, so what
        lies behind them is kept and is lit as if they were not there.

        `edges` decides which edges `edges()`, `chip()` and the like treat as standing out.
        "angle" (the default, every approved asset's): any convex edge whose faces meet more than
        `edge_angle` degrees apart. "shading" (C108): the same, but only where the shading breaks
        across the edge (a hard edge, split normals); a smooth edge counts only past
        `SMOOTH_EDGE` degrees. So the facets of an economical round form (12 sides are 30 degrees
        apart) are not outlined, and every deliberate hard edge still is."""
        if edges not in ("angle", "shading"):
            raise ValueError(f"edges is 'angle' or 'shading', not {edges!r}")
        self.edge_mode = edges
        self.name, self.size, self.scale = name, size, scale
        self.names = [ob.name.split("_", 1)[1] if "_" in ob.name else ob.name for ob in parts]
        self._clear = [i for i, n in enumerate(self.names) if any(fnmatch.fnmatch(n, c) for c in clear)]
        for old in [o for o in bpy.data.objects if o.name == name or o.name.startswith(name + "_") and o.get("jn_painted")]:
            if old not in parts:
                bpy.data.objects.remove(old, do_unlink=True)
        whole = self.ob = bake._join(parts, name)
        mesh = whole.data
        mesh.uv_layers.active.name = "src"
        layer = mesh.uv_layers.new(name="paint")
        mesh.uv_layers.active = layer
        layer.active_render = True
        self.culled = 0
        if cull:
            self._unwrap(weights, angle, margin)
            with self._unseen():
                buried = self._buried(samples)
            self.culled = self._remove(buried)
        self.report = self._unwrap(weights, angle, margin)
        with self._unseen():
            self.ao = bake.pixels(bake.bake(whole, None, size, maps=("ao",), samples=samples)["ao"])[..., 0].astype(np.float64)
        cv = self.canvas = bake.Canvas(whole, size)
        r = cv._raster
        self.mask = cv.mask
        tri = np.where(r.mask, r.tri, 0)
        self.poly = np.where(r.mask, r.polys[tri], -1)
        source = self._source()
        self.id = np.where(r.mask, source[np.maximum(self.poly, 0)], -1)
        self.ao[np.isin(self.id, self._clear)] = 1.0
        self.P = cv.position.astype(np.float64) / scale
        self.N = cv.normal.astype(np.float64)
        uv = np.empty(len(mesh.loops) * 2, dtype=np.float32)
        mesh.uv_layers["src"].uv.foreach_get("vector", uv)
        src = (uv.reshape(-1, 2)[r.loops[tri]] * r.bary[..., None]).sum(axis=2)
        self.base = sample(bake.pixels(swatches).astype(np.float64)[..., :3], src[..., 0], src[..., 1])
        self.colour = self.base.copy()
        self.edge = self._edges(math.radians(edge_angle), shading=edges == "shading")

    # ------------------------------------------------------------------ making the mesh
    def _source(self):
        mesh = self.ob.data
        out = np.empty(len(mesh.polygons), dtype=np.int32)
        mesh.attributes[bake._SOURCE].data.foreach_get("value", out)
        return out

    def _of_vertex(self):
        """The part each vertex came from."""
        mesh = self.ob.data
        loops = np.empty(len(mesh.loops), dtype=np.int32)
        mesh.loops.foreach_get("vertex_index", loops)
        totals = np.empty(len(mesh.polygons), dtype=np.int32)
        mesh.polygons.foreach_get("loop_total", totals)
        of_vertex = np.zeros(len(mesh.vertices), dtype=np.int32)
        of_vertex[loops] = np.repeat(self._source(), totals)
        return of_vertex

    @contextlib.contextmanager
    def _unseen(self):
        """While this lasts the `clear` parts are shrunk to specks where they stand, so they
        stop no ray; the mesh keeps its faces, its unwrap and its size."""
        mesh = self.ob.data
        if not self._clear:
            yield
            return
        kept = bake._positions(mesh)
        co, of_vertex = kept.copy(), self._of_vertex()
        for i in self._clear:
            mine = of_vertex == i
            if mine.any():
                centre = co[mine].mean(axis=0)
                co[mine] = centre + (co[mine] - centre) * 1.0e-4
        mesh.vertices.foreach_set("co", co.astype(np.float32).ravel())
        mesh.update()
        try:
            yield
        finally:
            mesh.vertices.foreach_set("co", kept.astype(np.float32).ravel())
            mesh.update()

    def _unwrap(self, weights, angle, margin):
        mesh = self.ob.data
        kept = None
        if weights:
            of_vertex = self._of_vertex()
            co = bake._positions(mesh)
            kept = co.copy()
            for i, name in enumerate(self.names):
                factor = next((f for pattern, f in weights.items() if fnmatch.fnmatch(name, pattern)), 1.0)
                mine = of_vertex == i
                if factor != 1.0 and mine.any():
                    centre = co[mine].mean(axis=0)
                    co[mine] = centre + (co[mine] - centre) * factor
            mesh.vertices.foreach_set("co", co.astype(np.float32).ravel())
            mesh.update()
        try:
            key = _uv_key(mesh, angle, margin)
            if not _uv_restore(self.ob, key):
                bake.unwrap(self.ob, "angle", angle=angle, margin=margin)
                with Workshop(self.ob) as shop:                # pack again by true outline: pieces nest, and far less is wasted
                    shop.run(lambda: bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION",
                                                             margin=margin, shape_method="CONCAVE"), self.ob, edit=True)
                _uv_store(mesh, key)
            return bake.uv_report(self.ob)
        finally:
            if kept is not None:
                mesh.vertices.foreach_set("co", kept.astype(np.float32).ravel())
                mesh.update()

    def _buried(self, samples):
        """The faces that cannot be seen: those buried inside other parts (one flag per face).
        A face counts only if no light reaches any of it, asked twice. First by its texels:
        occlusion is baked with no limit of distance, so a face shut inside a large hollow
        counts as buried however far its walls are, and a face with one lit texel stays. Then
        by rays cast from just inside its corners and edges, which find the sliver narrower
        than a texel where a part runs into its neighbour. So a face that shows as little as
        the floor of a seam round a fitted plate stays whole: a game draws nothing where a face
        is missing, and the seam would be a slit to look through. (C67: judged by the face's
        average light, such faces went, and the slits showed in Roblox.)"""
        size, rays = 1024, max(8, samples // 2)
        ao = bake.pixels(bake.bake(self.ob, None, size, maps=("ao",), samples=rays, ao_distance=1.0e4)["ao"])[..., 0]
        r = bake._Raster(self.ob.data, size)
        polys = r.polys[r.tri[r.mask]]
        count = len(self.ob.data.polygons)
        lit = np.bincount(polys, weights=(ao[r.mask] > 0.5 / rays), minlength=count)      # texels that at least one ray left
        dark = lit < 1
        dark[np.isin(self._source(), self._clear)] = False
        if not dark.any():
            return dark
        bm = bmesh.new()
        bm.from_mesh(self.ob.data)
        bm.faces.ensure_lookup_table()
        tree = BVHTree.FromBMesh(bm)
        lift = max(self.ob.dimensions[:]) * 1.0e-5                # start each ray a hair off the face
        for i in np.nonzero(dark)[0]:
            dark[i] = not _shows(tree, bm.faces[i], lift)
        bm.free()
        return dark

    def _remove(self, dark):
        """Delete the flagged faces. Returns how many."""
        if not dark.any():
            return 0
        bm = bmesh.new()
        bm.from_mesh(self.ob.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(dark)[0]], context="FACES")
        bm.to_mesh(self.ob.data)
        self.ob.data.update()
        bm.free()
        return int(dark.sum())

    def _edges(self, threshold, shading=False):
        """For every texel, how far it lies from the nearest edge of its own face that sticks
        out (in the build's units; infinite where its face has none). With `shading`, an edge
        sticks out only where the shading breaks across it, or past `SMOOTH_EDGE` degrees."""
        bm = bmesh.new()
        bm.from_mesh(self.ob.data)
        if shading:
            bm.verts.index_update(); bm.edges.index_update(); bm.faces.index_update()
        hard = _hard_edges(self.ob.data, bm) if shading else None
        smooth_limit = math.radians(SMOOTH_EDGE)
        segments = {}
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0.0) > threshold:
                if shading and e.index not in hard and e.calc_face_angle(0.0) <= smooth_limit:
                    continue
                a, b = (np.array(v.co) / self.scale for v in e.verts)
                for f in e.link_faces:
                    segments.setdefault(f.index, []).append((a, b))
        bm.free()
        out = np.full(self.mask.size, np.inf)
        flat = np.nonzero(self.mask.ravel())[0]
        pid = self.poly.ravel()[flat]
        order = np.argsort(pid, kind="stable")
        flat, pid = flat[order], pid[order]
        P = self.P.reshape(-1, 3)
        faces = np.array(sorted(segments))
        starts, ends = np.searchsorted(pid, faces), np.searchsorted(pid, faces, side="right")
        for f, s, e in zip(faces, starts, ends):
            if s == e:
                continue
            idx = flat[s:e]
            p = P[idx]
            best = np.full(len(idx), np.inf)
            for a, b in segments[int(f)]:
                ab = b - a
                t = np.clip(((p - a) @ ab) / max(float(ab @ ab), 1e-12), 0.0, 1.0)
                best = np.minimum(best, np.linalg.norm(p - (a + t[:, None] * ab), axis=1))
            out[idx] = best
        return out.reshape(self.mask.shape)

    # ------------------------------------------------------------------ choosing texels
    def part(self, *patterns):
        """The texels of the parts whose names match (shell patterns: "Lens_*")."""
        ids = [i for i, n in enumerate(self.names) if any(fnmatch.fnmatch(n, p) for p in patterns)]
        if not ids:
            raise KeyError(f"no part matches {patterns}; parts are {sorted(set(self.names))}")
        return np.isin(self.id, ids)

    def plane(self, fr):
        """Positions in a kit drawing plane: across, up, and out of the surface."""
        rel = self.P - np.array(fr.o)
        return rel @ np.array(fr.r), rel @ np.array(fr.u), rel @ np.array(fr.n)

    def facing(self, direction, cos=0.7):
        d = np.array(direction, dtype=np.float64)
        return self.mask & ((self.N @ (d / np.linalg.norm(d))) > cos)

    def on(self, fr, depth, tol=0.03, cos=0.7):
        """Texels on the face at `depth` of a drawing plane, facing out of it."""
        return self.facing(fr.n, cos) & (np.abs(self.plane(fr)[2] - depth) < tol)

    # ------------------------------------------------------------------ painting
    def fill(self, mask, colour, amount=1.0):
        self.colour[mask] = mix(self.colour[mask], np.array(bake.rgb(colour) if isinstance(colour, str) else colour), amount)

    def tint(self, mask, colour, amount):
        """Multiply towards a colour."""
        c = np.array(bake.rgb(colour) if isinstance(colour, str) else colour)
        a = np.asarray(amount, dtype=np.float64)
        a = a[mask] if a.ndim == 2 else a
        self.colour[mask] = self.colour[mask] * mix(np.ones(3), c, a if np.ndim(a) == 0 else a[:, None])

    def add(self, mask, colour, amount):
        """Lighten with a colour (screen), by an amount that may vary per texel."""
        c = np.array(bake.rgb(colour) if isinstance(colour, str) else colour)
        a = np.asarray(amount, dtype=np.float64)
        a = (a[mask] if a.ndim == 2 else np.full(int(mask.sum()), float(a)))[:, None]
        self.colour[mask] = 1.0 - (1.0 - self.colour[mask]) * (1.0 - c * a)

    def occlude(self, amount=0.75, tint=(0.30, 0.26, 0.42), gamma=1.0, mask=None):
        """Painted shadow where parts meet and in hollows: the colour goes towards a darker,
        cooler version of itself, not towards grey."""
        m = self.mask if mask is None else mask
        dark = (1.0 - self.ao[m] ** gamma) * amount
        self.colour[m] = self.colour[m] * mix(np.ones(3), np.array(tint), dark[:, None])

    def light(self, direction=(0.45, -0.35, 0.82), amount=0.22, sky=0.10, mask=None):
        """Painted light: faces turned to the key light are lifted, faces turned away and
        undersides are lowered. Gentle, so the game's own light still models the form."""
        m = self.mask if mask is None else mask
        d = np.array(direction, dtype=np.float64)
        d /= np.linalg.norm(d)
        k = self.N[m] @ d
        up = self.N[m][:, 2]
        gain = 1.0 + amount * k + sky * up
        self.colour[m] = np.clip(self.colour[m] * gain[:, None], 0.0, 1.0)

    def edges(self, width=0.035, amount=0.35, mask=None, colour=(1.0, 0.97, 0.90), up=0.5, wear=0.0, cell=0.25, seed=1):
        """A caught, lighter line along every edge that sticks out, strongest on edges that
        face up. `wear` breaks it up and widens it in patches (chipped paint on worn metal)."""
        m = (self.mask if mask is None else mask) & np.isfinite(self.edge)
        d = self.edge[m]
        w = np.full(d.shape, width)
        if wear:
            n = noise(self.P[m], cell, seed)
            w = width * (1.0 + wear * 2.5 * smooth(0.45, 0.85, n))
        line = 1.0 - smooth(w * 0.35, w, d)
        line = line * (1.0 - up + up * np.clip(0.55 + 0.45 * self.N[m][:, 2], 0.0, 1.0))
        self.colour[m] = 1.0 - (1.0 - self.colour[m]) * (1.0 - np.array(colour) * (amount * line)[:, None])

    def vary(self, mask, amount=0.06, cell=0.3, seed=7, warm=0.0):
        """Slow patches a little lighter and darker, so a large plain surface is not one flat
        colour; `warm` also shifts the lighter patches towards warm and the darker to cool."""
        n = noise(self.P[mask], cell, seed) - 0.5
        gain = 1.0 + 2.0 * amount * n
        c = self.colour[mask] * gain[:, None]
        if warm:
            c = c * (1.0 + warm * n[:, None] * np.array([1.0, 0.2, -1.0]))
        self.colour[mask] = np.clip(c, 0.0, 1.0)

    def chip(self, mask, colour, width=0.05, cell=0.10, seed=5, scatter=0.0, amount=1.0):
        """Paint worn through to what is beneath (`colour`): along edges that stick out, in
        broken patches; `scatter` (0..0.2) adds a few flecks away from the edges."""
        c = np.array(bake.rgb(colour) if isinstance(colour, str) else colour)
        n = noise(self.P[mask], cell, seed)
        reach = width * 1.8 * smooth(0.40, 0.80, n)
        worn = 1.0 - smooth(reach * 0.6, np.maximum(reach, 1e-6), np.where(np.isfinite(self.edge[mask]), self.edge[mask], 1e9))
        worn = np.where(reach > 1e-6, worn, 0.0)
        if scatter:
            worn = np.maximum(worn, smooth(1.0 - scatter, 1.0 - scatter * 0.6, noise(self.P[mask], cell * 0.45, seed + 11)))
        self.colour[mask] = mix(self.colour[mask], c, (worn * amount))

    def sheen(self, mask, direction, at, width, amount=0.25, colour=(1.0, 1.0, 1.0)):
        """A painted reflection: a soft light band across a surface, lying at `at` along
        `direction` (the build's units) and `width` wide."""
        d = np.array(direction, dtype=np.float64)
        d /= np.linalg.norm(d)
        band = np.exp(-(((self.P[mask] @ d) - at) / width) ** 2)
        self.colour[mask] = 1.0 - (1.0 - self.colour[mask]) * (1.0 - np.array(colour) * (amount * band)[:, None])

    def gradient(self, mask, axis, lo, hi, dark=0.85, bright=1.1):
        """Darker at one end of a part and lighter at the other, along an axis (0, 1 or 2) or a direction."""
        d = np.zeros(3)
        if isinstance(axis, int):
            d[axis] = 1.0
        else:
            d = np.array(axis, dtype=np.float64) / np.linalg.norm(axis)
        t = smooth(lo, hi, self.P[mask] @ d)
        self.colour[mask] = np.clip(self.colour[mask] * (dark + (bright - dark) * t)[:, None], 0.0, 1.0)

    def decal(self, mask, fr, cx, cy, w, h, image, amount=1.0, mode="over", turn=0.0):
        """Lay a picture on the texels of `mask` by projection through a drawing plane: its
        middle at (cx, cy) of the plane, w by h in the build's units. `image` is (h, w, 4) or a
        path; its alpha says where it covers. mode "over", "multiply" or "add"."""
        img = picture(image) if isinstance(image, str) else image
        x, y, _ = self.plane(fr)
        x, y = x[mask] - cx, y[mask] - cy
        if turn:
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            x, y = x * c + y * s, -x * s + y * c
        u, v = x / w + 0.5, y / h + 0.5
        inside = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
        px = sample(img, u, v)
        a = (px[:, 3] * amount * inside)[:, None]
        old = self.colour[mask]
        if mode == "over":
            new = old * (1 - a) + px[:, :3] * a
        elif mode == "multiply":
            new = old * (1 - a + px[:, :3] * a)
        else:
            new = 1.0 - (1.0 - old) * (1.0 - px[:, :3] * a)
        self.colour[mask] = new
        covered = np.zeros(self.mask.shape, dtype=bool)
        covered[mask] = inside & (px[:, 3] > 0.5)
        return covered

    def spill(self, sources, colour, radius=0.35, amount=0.6, points=500, seed=3, onto=None):
        """Painted glow: light from the texels of `sources` falling on what is near and faces
        them. Sources themselves are left alone."""
        rng = np.random.default_rng(seed)
        idx = np.nonzero(sources.ravel())[0]
        if not len(idx):
            return
        pts = self.P.reshape(-1, 3)[rng.choice(idx, min(points, len(idx)), replace=False)]
        m = (self.mask if onto is None else onto) & ~sources
        lo, hi = pts.min(axis=0) - radius * 3, pts.max(axis=0) + radius * 3
        m &= ((self.P >= lo) & (self.P <= hi)).all(axis=2)
        where = np.nonzero(m.ravel())[0]
        P, N = self.P.reshape(-1, 3)[where], self.N.reshape(-1, 3)[where]
        got = np.zeros(len(where))
        for s in range(0, len(where), 6000):
            d = pts[None, :, :] - P[s:s + 6000, None, :]
            dist = np.linalg.norm(d, axis=2)
            cosine = np.clip((d * N[s:s + 6000, None, :]).sum(axis=2) / np.maximum(dist, 1e-6), 0.0, 1.0)
            got[s:s + 6000] = ((0.35 + 0.65 * cosine) / (1.0 + (dist / radius) ** 2) ** 1.5).max(axis=1)
        c = np.array(bake.rgb(colour) if isinstance(colour, str) else colour)
        flat = self.colour.reshape(-1, 3)
        flat[where] = 1.0 - (1.0 - flat[where]) * (1.0 - c * (amount * got)[:, None])

    # ------------------------------------------------------------------ the finished article
    def finish(self, folder, slug, out=None, split=None, collection=None, roughness=0.6):
        """Write the texture (`<slug>.png` in `folder`), give the mesh a material carrying it and
        only the painted UVs, and return the object(s): the main mesh, then one for each entry
        of `split` ({"Neon": ["Pipe*"]} takes those parts out into `<name>_Neon`)."""
        array = np.clip(self.canvas.bleed(self.colour, 16), 0.0, 1.0)
        size = self.size
        if out and out != size:
            k = size // out
            array = array.reshape(out, k, out, k, 3).mean(axis=(1, 3))
            size = out
        rgba = np.ones((size, size, 4), dtype=np.float32)
        rgba[..., :3] = array
        image = bake._new_image(f"{slug}-texture", size, False)
        image.pixels.foreach_set(rgba.ravel())
        self.texture = bake.save(image, os.path.join(folder, f"{slug}.png"))
        image.pack()
        mat = bake.material(f"JamNova_{slug}", colour=image, roughness=roughness)
        mesh = self.ob.data
        mesh.uv_layers.remove(mesh.uv_layers["src"])
        bake.assign(self.ob, mat)
        source = self._source()
        objects = [self.ob]
        for label, patterns in (split or {}).items():
            ids = [i for i, n in enumerate(self.names) if any(fnmatch.fnmatch(n, p) for p in patterns)]
            take = np.isin(source, ids)
            piece = bpy.data.objects.new(f"{self.name}_{label}", mesh.copy())
            piece.matrix_world = self.ob.matrix_world.copy()
            for ob, drop in ((piece, ~take), (self.ob, take)):
                bm = bmesh.new()
                bm.from_mesh(ob.data)
                bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(drop)[0]], context="FACES")
                bm.to_mesh(ob.data)
                bm.free()
            source = source[~take]
            objects.append(piece)
        for ob in objects:
            if bake._SOURCE in ob.data.attributes:
                ob.data.attributes.remove(ob.data.attributes[bake._SOURCE])
            ob["jn_painted"] = True
            bake._place(ob, ob.name, collection)
        return objects


# --------------------------------------------------------------------------- materials
# What a surface is made of, painted: each takes a Painter and the texels to work on. They go on
# with the colour, before light and shadow (`gloss`, `streaks` and `bounce` are light: after).
# All were first written for one camera of `camera-tiers-v10` and proved there; the cameras keep
# their own copies, so the collection reproduces exactly whatever changes here.
def _along(axis, squeeze):
    stretch = np.ones(3)
    stretch[axis] = squeeze
    return stretch


def wood(p, mask, axis=1, seed=3, lines=9.0, strength=1.0):
    """Wood: long streaks along `axis`, darker growth lines that run with it and wander a little,
    a slow change of tone."""
    q = p.P[mask] * _along(axis, 0.08)
    across = q[:, (axis + 1) % 3] + q[:, (axis + 2) % 3]
    field = across * lines + noise(q, 0.22, seed) * 1.3
    line = 1.0 - smooth(0.0, 0.34, np.abs((field % 1.0) - 0.5) * 2.0)
    line = line * (0.45 + 0.55 * noise(q, 0.12, seed + 3))                       # some lines strong, some faint
    streak, slow = noise(q, 0.040, seed + 1) - 0.5, noise(q, 0.50, seed + 2) - 0.5
    c = p.colour[mask] * (1.0 + strength * (0.20 * streak + 0.26 * slow))[:, None]
    p.colour[mask] = np.clip(c * (1.0 - strength * 0.50 * line[:, None] * np.array([0.85, 1.0, 1.1])), 0.0, 1.0)


def leather(p, mask, seed=4):
    """Leatherette: a fine, soft mottle, with a few pale flecks where its grain catches light."""
    P = p.P[mask]
    fine = noise(P, 0.028, seed) * 0.6 + noise(P + 0.37, 0.060, seed + 2) * 0.4
    c = p.colour[mask] * (0.80 + 0.36 * fine)[:, None] * (0.90 + 0.20 * noise(P, 0.5, seed + 1))[:, None]
    p.colour[mask] = 1.0 - (1.0 - c) * (1.0 - 0.10 * smooth(0.62, 0.80, fine)[:, None] * np.array([0.95, 0.92, 1.0]))


def brushed(p, mask, axis=2, amount=0.10, seed=9):
    """Brushed metal: fine streaks running along `axis`."""
    n = noise(p.P[mask] * _along(axis, 0.06), 0.03, seed) - 0.5
    p.colour[mask] = np.clip(p.colour[mask] * (1.0 + 2.0 * amount * n)[:, None], 0.0, 1.0)


def turned(p, mask, fr, cx=0.0, cy=0.0, amount=0.12, cell=0.018, seed=8):
    """Turning marks: fine rings about an axis (the drawing plane's normal through cx, cy)."""
    x, y, d = p.plane(fr)
    q = np.stack([np.hypot(x[mask] - cx, y[mask] - cy), d[mask], np.zeros(int(mask.sum()))], axis=1)
    p.colour[mask] = np.clip(p.colour[mask] * (1.0 + 2.0 * amount * (noise(q, cell, seed) - 0.5))[:, None], 0.0, 1.0)


def ribs(p, mask, axis=2, pitch=0.10, colour=(0.42, 0.48, 0.60), amount=0.75, lo=None, hi=None):
    """Ribbed rubber: dark grooves across `axis`, one every `pitch`, fading out towards lo and hi."""
    z = p.P[..., axis]
    k = (np.sin(z * (2 * np.pi / pitch)) > 0.25).astype(np.float64)
    if lo is not None:
        k = k * smooth(lo, lo + pitch * 0.8, z)
    if hi is not None:
        k = k * (1.0 - smooth(hi - pitch * 0.8, hi, z))
    p.tint(mask, colour, amount * k)


def patina(p, mask, colour=(0.38, 0.74, 0.62), amount=0.55, cell=0.11, seed=6):
    """Verdigris, grime, rust: a colour that gathers only in hollows, and there only in patches."""
    hollow = smooth(0.18, 0.55, 1.0 - p.ao[mask] ** 0.6)
    k = hollow * smooth(0.30, 0.62, noise(p.P[mask], cell, seed)) * amount
    p.colour[mask] = mix(p.colour[mask], np.array(colour) * (0.55 + 0.45 * luma(p.colour[mask]))[:, None], k)


def seam(p, mask, coord, at, width=0.020, depth=0.62):
    """A panel seam with no geometry: a dark groove where `coord` (one number per texel, such as
    `p.P[..., 0]`) passes `at`, and a caught light line beside it."""
    d = coord - at
    m = mask & (np.abs(d) < width * 4)
    groove = 1.0 - smooth(width * 0.45, width, np.abs(d[m]))
    lip = np.exp(-((d[m] - width * 1.7) / (width * 0.6)) ** 2)
    c = p.colour[m] * (1.0 - depth * groove)[:, None]
    p.colour[m] = 1.0 - (1.0 - c) * (1.0 - 0.6 * depth * lip[:, None])


def gloss(p, mask, direction, power=14.0, amount=0.5, colour=(1.0, 0.95, 0.85)):
    """A highlight on polished metal or gloss plastic: brightest where the surface faces `direction`."""
    d = np.array(direction, dtype=np.float64)
    k = np.clip(p.N[mask] @ (d / np.linalg.norm(d)), 0.0, 1.0) ** power
    p.colour[mask] = 1.0 - (1.0 - p.colour[mask]) * (1.0 - np.array(colour) * (amount * k)[:, None])


def streaks(p, mask, fr, cx, cy, bands):
    """Reflections round a turned part, as polished metal and gloss plastic are drawn: bands of
    light (amount > 0) and dark (< 0) at angles round its axis. bands: [(angle, width, amount)]."""
    x, y, _ = p.plane(fr)
    ang = np.degrees(np.arctan2(y[mask] - cy, x[mask] - cx))
    c = p.colour[mask]
    for at, width, amount in bands:
        k = np.exp(-(((ang - at + 180.0) % 360.0 - 180.0) / width) ** 2)[:, None]
        c = 1.0 - (1.0 - c) * (1.0 - amount * k) if amount > 0 else c * (1.0 + amount * k)
    p.colour[mask] = c


def bounce(p, mask, colour=(1.0, 0.60, 0.30), amount=0.25):
    """Warm light thrown up from below onto whatever faces down."""
    p.add(mask, colour, amount * np.clip(-p.N[..., 2], 0.0, 1.0) ** 1.2)


# ---------------------------------------------------------------------- the unwrap cache
# Packing by true outline (CONCAVE) is most of a painted build's time and gives the same UVs for
# the same surface every time. So the packed UVs are kept on disk under a key made of everything
# they depend on: the mesh exactly as it is unwrapped (vertex positions after `weights`, every
# face as its cycle of vertices, hidden faces and vertices, seams), the angle and margin, the
# Blender build, and the source of the code that unwraps and packs. Any change to one of those is
# a new key; nothing is ever looked up by name.
#
# A join gives the same vertices in the same order every time, but not always its faces and
# corners in the same order (the finished texture and GLB do not depend on that order). So faces
# are put in a canonical order, each by its cycle of vertices starting from the lowest, and the
# UVs are stored per canonical corner: a hit gives every corner of every face the UV a fresh
# unwrap gives it, whatever order the join chose. A mesh with two faces on the same cycle of
# vertices cannot be keyed that way and is never cached. On a hit the mesh goes through the same
# edit-mode round trip as on a miss and takes the stored selection, so everything after the
# unwrap sees the same mesh either way (tests/test_uvcache.py).
# Off unless asked for (C100, C101): Blender's packing is not always repeatable (desk tier 5 packs
# one of two ways for the same input, with or without the cache), and a cache would fix whichever
# came first; its measured saving is small (TOOLKIT, "Not yet tested").
#   unset or JAMNOVA_UV_CACHE=off   do not use it (the default)
#   JAMNOVA_UV_CACHE=on             use assets/generated/uv-cache;   JAMNOVA_UV_CACHE=DIR   keep it in DIR
UV_CACHE_FORMAT = 2


def _uv_cache_dir():
    where = os.environ.get("JAMNOVA_UV_CACHE", "")
    if where.lower() in ("", "off", "0", "no"):
        return None
    if where.lower() in ("on", "1", "yes"):
        return os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                            "assets", "generated", "uv-cache")
    return where


def _code_fingerprint():
    from jamnova_workshop import Workshop as W
    parts = [inspect.getsource(f) for f in (Painter._unwrap, bake.unwrap, W, _canonical, _uv_key, _uv_store, _uv_restore)]
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def _get(collection, attr, dtype, width=1):
    a = np.empty(len(collection) * width, dtype=dtype)
    collection.foreach_get(attr, a)
    return a


def _canonical(mesh):
    """(faces in canonical order as vertex cycles, corner indices in canonical order, edge order by
    vertex pair) or None when two faces share a cycle of vertices."""
    corner_vert = _get(mesh.loops, "vertex_index", np.int64)
    starts = _get(mesh.polygons, "loop_start", np.int64)
    totals = _get(mesh.polygons, "loop_total", np.int64)
    cycles, corners = [], []
    for start, total in zip(starts.tolist(), totals.tolist()):
        verts = corner_vert[start:start + total].tolist()
        r = verts.index(min(verts))
        cycles.append(tuple(verts[r:] + verts[:r]))
        corners.append([start + (r + j) % total for j in range(total)])
    order = sorted(range(len(cycles)), key=cycles.__getitem__)
    if any(cycles[a] == cycles[b] for a, b in zip(order, order[1:])):
        return None
    edge_verts = np.sort(_get(mesh.edges, "vertices", np.int64, 2).reshape(-1, 2), axis=1)
    edge_order = np.lexsort((edge_verts[:, 1], edge_verts[:, 0]))
    return ([cycles[i] for i in order], order, np.array([c for i in order for c in corners[i]], dtype=np.int64),
            edge_verts[edge_order], edge_order)


def _uv_key(mesh, angle, margin):
    """The key the packed UVs of `mesh` are kept under, or None if it cannot be cached."""
    canon = _canonical(mesh)
    if canon is None:
        return None
    cycles, order, _, edges, edge_order = canon
    h = hashlib.sha256()
    h.update(f"format {UV_CACHE_FORMAT}|blender {bpy.app.version_string} {bpy.app.build_hash!r}|angle {angle!r}|margin {margin!r}|".encode())
    h.update(_code_fingerprint().encode())
    h.update(_get(mesh.vertices, "co", np.float32, 3).tobytes())
    h.update(_get(mesh.vertices, "hide", bool).tobytes())
    h.update(repr(cycles).encode())
    h.update(_get(mesh.polygons, "hide", bool)[order].tobytes())
    h.update(edges.tobytes())
    h.update(_get(mesh.edges, "use_seam", bool)[edge_order].tobytes())
    return h.hexdigest()


def _uv_store(mesh, key):
    folder = _uv_cache_dir()
    if folder is None or key is None:
        return
    _, order, corners, _, edge_order = _canonical(mesh)
    os.makedirs(folder, exist_ok=True)
    uv = _get(mesh.uv_layers.active.uv, "vector", np.float32, 2).reshape(-1, 2)
    data = dict(uv=uv[corners], vertices=_get(mesh.vertices, "select", bool),
                edges=_get(mesh.edges, "select", bool)[edge_order], polygons=_get(mesh.polygons, "select", bool)[order])
    tmp = os.path.join(folder, f".{key}.{os.getpid()}.npz")
    with open(tmp, "wb") as fh:
        np.savez(fh, **data)
    os.replace(tmp, os.path.join(folder, key + ".npz"))


def _uv_restore(ob, key):
    folder = _uv_cache_dir()
    path = os.path.join(folder, key + ".npz") if folder and key else None
    if not path or not os.path.exists(path):
        return False
    mesh = ob.data
    try:
        with np.load(path) as f:
            data = {k: f[k] for k in f.files}
    except Exception:
        return False                                          # unreadable: unwrap it again
    want = dict(uv=(len(mesh.loops), 2), vertices=(len(mesh.vertices),), edges=(len(mesh.edges),), polygons=(len(mesh.polygons),))
    if any(k not in data or data[k].shape != shape for k, shape in want.items()):
        return False
    _, order, corners, _, edge_order = _canonical(mesh)
    with Workshop(ob) as shop:                                 # the same edit-mode round trip a fresh unwrap makes
        shop.run(lambda: None, ob, edit=True)
    uv = np.empty((len(mesh.loops), 2), dtype=np.float32)
    uv[corners] = data["uv"]
    mesh.uv_layers.active.uv.foreach_set("vector", uv.ravel())
    mesh.vertices.foreach_set("select", data["vertices"])
    edges = np.empty(len(mesh.edges), dtype=bool)
    edges[edge_order] = data["edges"]
    mesh.edges.foreach_set("select", edges)
    polys = np.empty(len(mesh.polygons), dtype=bool)
    polys[order] = data["polygons"]
    mesh.polygons.foreach_set("select", polys)
    mesh.update()
    return True
