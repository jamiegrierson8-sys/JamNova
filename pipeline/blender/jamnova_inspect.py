"""JamNova inspect: defects of a finished mesh that a turntable picture in Blender does not show
but a game engine does (C67).

    import jamnova_inspect as ji
    r = ji.inspect(objects, texture=1024)      # everything below, as one dict
    print(ji.text(r))

    ji.overlaps(objects)     surfaces lying in (nearly) the same plane, facing the same way: these
                             flicker in a game ("Z-fighting"), because the depth buffer cannot tell
                             which is in front
    ji.exposed(objects)      back faces that can be seen from outside. A game draws one side of a
                             face only, so these are holes: an open end, a face turned inside out,
                             a missing face, a part that does not close against its neighbour
    ji.texels(objects, n)    how many texels each connected piece gets per unit of surface, and
                             how much of the texture is used
    ji.floating(objects)     pieces that touch nothing

Each returns plain numbers and places, in the objects' own units; none changes anything. What is
a defect is for the caller to say: an asset may want an open back, or a label proud of a surface
by a hair. `inspect` applies the tolerances given to it and lists what exceeds them.

A piece is a set of faces joined through shared corners (after welding by position): what one kit
part becomes once joined into a mesh, or what is left of it after buried faces are removed.
"""
import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


# --------------------------------------------------------------------------- the mesh as arrays
class Soup:
    """All triangles of some mesh objects, in world space."""

    def __init__(self, objects):
        tris, uvs, owner = [], [], []
        for k, ob in enumerate(objects):
            mesh = ob.data
            mesh.calc_loop_triangles()
            n = len(mesh.loop_triangles)
            if not n:
                continue
            co = np.empty(len(mesh.vertices) * 3, dtype=np.float64)
            mesh.vertices.foreach_get("co", co)
            m = np.array(ob.matrix_world)
            co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            vi = np.empty(n * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get("vertices", vi)
            tris.append(co[vi.reshape(-1, 3)])
            li = np.empty(n * 3, dtype=np.int32)
            mesh.loop_triangles.foreach_get("loops", li)
            layer = next((l for l in mesh.uv_layers if l.active_render), mesh.uv_layers.active)
            if layer is not None:
                uv = np.empty(len(mesh.loops) * 2, dtype=np.float64)
                layer.uv.foreach_get("vector", uv)
                uvs.append(uv.reshape(-1, 2)[li.reshape(-1, 3)])
            else:
                uvs.append(np.zeros((n, 3, 2)))
            owner.append(np.full(n, k, dtype=np.int32))
        self.names = [ob.name for ob in objects]
        self.T = np.concatenate(tris) if tris else np.zeros((0, 3, 3))
        self.UV = np.concatenate(uvs) if uvs else np.zeros((0, 3, 2))
        self.owner = np.concatenate(owner) if owner else np.zeros(0, dtype=np.int32)
        cross = np.cross(self.T[:, 1] - self.T[:, 0], self.T[:, 2] - self.T[:, 0])
        length = np.linalg.norm(cross, axis=1)
        self.area = length / 2
        self.N = cross / np.maximum(length, 1e-30)[:, None]
        self.lo, self.hi = (self.T.reshape(-1, 3).min(axis=0), self.T.reshape(-1, 3).max(axis=0)) if len(self.T) else (np.zeros(3), np.zeros(3))
        self.size = float(np.linalg.norm(self.hi - self.lo))
        # corners welded by position, and the pieces they join the triangles into
        _, self.weld = np.unique(np.round(self.T.reshape(-1, 3) / max(self.size * 1e-6, 1e-12)).astype(np.int64), axis=0, return_inverse=True)
        self.weld = self.weld.reshape(-1, 3)
        self.piece = self._pieces()
        self._tree = None

    def _pieces(self):
        parent = np.arange(int(self.weld.max()) + 1 if len(self.weld) else 0)

        def find(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for a, b, c in self.weld.tolist():
            ra, rb, rc = find(a), find(b), find(c)
            parent[rb] = ra
            parent[rc] = ra
        root = np.array([find(a) for a in self.weld[:, 0].tolist()], dtype=np.int64) if len(self.weld) else np.zeros(0, dtype=np.int64)
        _, piece = np.unique(root, return_inverse=True)
        return piece

    @property
    def tree(self):
        if self._tree is None:
            flat = self.T.reshape(-1, 3)
            self._tree = BVHTree.FromPolygons([Vector(v) for v in flat.tolist()], [(i, i + 1, i + 2) for i in range(0, len(flat), 3)])
        return self._tree

    def points(self, spacing, most=48, seed=11):
        """Points spread over every triangle (about one per spacing squared): positions, and the
        triangle and share of area each stands for."""
        rng = np.random.default_rng(seed)
        count = np.clip(np.ceil(self.area / (spacing * spacing)).astype(int), 1, most)
        tri = np.repeat(np.arange(len(self.T)), count)
        r1, r2 = np.sqrt(rng.random(len(tri))), rng.random(len(tri))
        w = np.stack([1 - r1, r1 * (1 - r2), r1 * r2], axis=1)
        return (self.T[tri] * w[..., None]).sum(axis=1), tri, (self.area / count)[tri]

    def where(self, point):
        """A place in words a person can find: its position as fractions of the bounding box."""
        f = (np.asarray(point) - self.lo) / np.maximum(self.hi - self.lo, 1e-12)
        return "x %.2f, y %.2f, z %.2f of the box" % tuple(f)


def _soup(objects):
    return objects if isinstance(objects, Soup) else Soup(list(objects))


# --------------------------------------------------------------------------- overlapping surfaces
def overlaps(objects, gap=None, cos=0.9986, spacing=None):
    """Surfaces that face the same way, lie parallel (within 3 degrees: `cos`) and are within
    `gap` of one another (default: 1/1500 of the asset's size), which a depth buffer may not
    separate. Surfaces that cross at a real angle are not this: they are close only along a
    line. Returns the pairs of pieces involved, largest shared area first: {"pieces", "area",
    "gap" (smallest, median), "at", "normal", "triangles" (the closest two, as indices into
    Soup.T)}.

    Measured in Roblox Studio (C67): two faces 0.0005 studs apart draw cleanly from 14 and from
    40 studs; faces in the same plane flicker at any distance. The default leaves a margin."""
    s = _soup(objects)
    gap = s.size / 1500 if gap is None else gap
    spacing = s.size / 220 if spacing is None else spacing
    P, tri, share = s.points(spacing)
    corners = [set(c) for c in s.weld.tolist()]
    found = {}
    tree = s.tree
    for p, f, a in zip(P.tolist(), tri.tolist(), share.tolist()):
        nf = s.N[f]
        best = None
        for co, _n, g, dist in tree.find_nearest_range(Vector(p), gap):
            if g == f or s.area[g] <= 0 or corners[f] & corners[g] or float(nf @ s.N[g]) < cos:
                continue
            d = np.array(co) - p
            along = float(d @ s.N[g])
            if np.linalg.norm(d - along * s.N[g]) > gap * 0.05 + s.size * 1e-5:   # only what lies squarely under or over the point
                continue
            if best is None or dist < best[1]:
                best = (g, dist)
        if best:
            key = tuple(sorted((int(s.piece[f]), int(s.piece[best[0]]))))
            e = found.setdefault(key, {"area": 0.0, "gaps": [], "points": [], "normal": nf, "faces": (f, best[0])})
            if best[1] < min(e["gaps"], default=np.inf):
                e["faces"] = (f, best[0])
            e["area"] += a
            e["gaps"].append(best[1])
            e["points"].append(p)
    out = []
    for key, e in found.items():
        pts = np.array(e["points"])
        at = pts[np.argmin(np.linalg.norm(pts - pts.mean(axis=0), axis=1))]      # a point on the surfaces, the most central
        out.append({"pieces": key, "area": e["area"] / 2 if key[0] != key[1] else e["area"], "gap": (float(min(e["gaps"])), float(np.median(e["gaps"]))),
                    "at": at.tolist(), "where": s.where(at), "normal": [round(float(v), 2) for v in e["normal"]], "triangles": e["faces"]})
    return sorted(out, key=lambda e: -e["area"])


# --------------------------------------------------------------------------- back faces in view
def directions(n=42):
    """n directions spread evenly over the sphere."""
    k = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * k / n)
    theta = np.pi * (1 + 5 ** 0.5) * k
    return np.stack([np.cos(theta) * np.sin(phi), np.sin(theta) * np.sin(phi), np.cos(phi)], axis=1)


def exposed(objects, views=42, resolution=140, above=None):
    """Back faces seen from outside, looking from `views` directions all round (`above`: only
    directions at least that far above the horizon, -1..1, for an asset whose underside is never
    seen). A game shows nothing there. Returns {"share": back-face share of everything seen,
    "through": the share where the eye then meets no front face at all (open to the far side),
    "worst": [(direction, share)], "places": [{"piece", "share", "at", "seen_from"}]}."""
    s = _soup(objects)
    tree = s.tree
    centre, radius = (s.lo + s.hi) / 2, s.size / 2 * 1.02
    dirs = directions(views)
    if above is not None:
        dirs = dirs[dirs[:, 2] >= above]
    step = 2 * radius / resolution
    grid = (np.arange(resolution) + 0.5) * step - radius
    seen = back = through = 0
    per_view, places = [], {}
    for d in dirs:                                        # d points from the object to the eye
        up = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.95 else np.array([1.0, 0.0, 0.0])
        right = np.cross(up, d)
        right /= np.linalg.norm(right)
        up = np.cross(d, right)
        look = Vector((-d).tolist())
        origin = centre + d * radius * 1.5
        s_view = b_view = 0
        for x in grid.tolist():
            base = origin + right * x
            for y in grid.tolist():
                o = Vector((base + up * y).tolist())
                co, _n, idx, _dist = tree.ray_cast(o, look)
                if co is None:
                    continue
                s_view += 1
                if float(s.N[idx] @ d) >= -1e-6:
                    continue
                b_view += 1                                # a back face is the first thing met
                first, first_at = idx, co
                while co is not None and float(s.N[idx] @ d) < -1e-6:
                    co, _n, idx, _dist = tree.ray_cast(co + look * (s.size * 1e-5), look)
                if co is None:
                    through += 1
                e = places.setdefault(int(s.piece[first]), {"count": 0, "points": [], "from": {}})
                e["count"] += 1
                e["points"].append(list(first_at))
                e["from"][tuple(np.round(d, 2).tolist())] = e["from"].get(tuple(np.round(d, 2).tolist()), 0) + 1
        seen += s_view
        back += b_view
        per_view.append((tuple(np.round(d, 2).tolist()), b_view / max(s_view, 1)))
    out = []
    for piece, e in places.items():
        at = np.mean(e["points"], axis=0)
        out.append({"piece": piece, "share": e["count"] / max(seen, 1), "at": at.tolist(), "where": s.where(at),
                    "seen_from": max(e["from"], key=e["from"].get), "views": len(e["from"])})
    return {"share": back / max(seen, 1), "through": through / max(seen, 1), "pixel": step,
            "worst": sorted(per_view, key=lambda v: -v[1])[:5], "places": sorted(out, key=lambda e: -e["share"])}


# --------------------------------------------------------------------------- room in the texture
def texels(objects, texture=1024):
    """Texels per unit of length for each piece, and what the texture is spent on. Returns
    {"density": the asset's typical figure (median by surface area), "low", "high" (10th and 90th
    percentiles by area), "used": share of the texture covered by faces, "area": surface area,
    "pieces": [{"piece", "density", "area", "share" of the surface, "at"}] thinnest first}."""
    s = _soup(objects)
    e1, e2 = s.UV[:, 1] - s.UV[:, 0], s.UV[:, 2] - s.UV[:, 0]
    uv_area = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    ok = s.area > 0
    density = np.where(ok, texture * np.sqrt(uv_area / np.maximum(s.area, 1e-30)), 0.0)
    order = np.argsort(density[ok])
    cum = np.cumsum(s.area[ok][order]) / max(float(s.area[ok].sum()), 1e-30)
    at = lambda q: float(density[ok][order][min(np.searchsorted(cum, q), len(order) - 1)]) if len(order) else 0.0   # noqa: E731
    pieces = []
    for piece in range(int(s.piece.max()) + 1 if len(s.piece) else 0):
        m = s.piece == piece
        a = float(s.area[m].sum())
        if a <= 0:
            continue
        mid = (s.T[m].mean(axis=1) * s.area[m][:, None]).sum(axis=0) / a
        pieces.append({"piece": piece, "density": texture * math.sqrt(float(uv_area[m].sum()) / a), "area": a, "share": a / float(s.area.sum()),
                       "at": mid.tolist(), "where": s.where(mid)})
    return {"density": at(0.5), "low": at(0.1), "high": at(0.9), "used": float(uv_area.sum()), "area": float(s.area.sum()),
            "texture": texture, "pieces": sorted(pieces, key=lambda e: e["density"])}


# --------------------------------------------------------------------------- pieces touching nothing
def floating(objects, reach=None):
    """Pieces that neither cross another piece nor come within `reach` (default 1/150 of the
    asset's size) of one, so hang in the air: [{"piece", "area", "at"}]. Glass a hair off its
    frame is not this."""
    s = _soup(objects)
    reach = s.size / 150 if reach is None else reach
    tree = s.tree
    touching = set()
    for a, b in tree.overlap(tree):
        if s.piece[a] != s.piece[b]:
            touching.add(int(s.piece[a]))
            touching.add(int(s.piece[b]))
    P, tri, _share = s.points(reach * 3, most=12)
    owner = s.piece[tri]
    for p, piece in zip(P.tolist(), owner.tolist()):       # near counts both ways: a small part by a large one holds both
        if piece in touching:
            continue
        other = next((int(s.piece[g]) for _c, _n, g, _d in tree.find_nearest_range(Vector(p), reach) if s.piece[g] != piece), None)
        if other is not None:
            touching.update((piece, other))
    out = []
    for piece in range(int(s.piece.max()) + 1 if len(s.piece) else 0):
        if piece not in touching:
            m = np.nonzero(s.piece == piece)[0]
            mid = s.T[m].reshape(-1, 3).mean(axis=0)
            out.append({"piece": piece, "area": float(s.area[m].sum()), "at": mid.tolist(), "where": s.where(mid)})
    return out


# --------------------------------------------------------------------------- which part is that
def owners(parts, point, reach):
    """The names of the objects among `parts` (the editable source of a joined mesh) whose
    surface passes within `reach` of a point, nearest first."""
    out = []
    for ob in parts:
        inv = ob.matrix_world.inverted()
        ok, co, _n, _i = ob.closest_point_on_mesh(inv @ Vector(point))
        if ok:
            d = (ob.matrix_world @ co - Vector(point)).length
            if d <= reach:
                out.append((d, ob.name))
    return [n for _d, n in sorted(out)]


# --------------------------------------------------------------------------- a picture of it
def picture(objects, path, views=None, size=360, marks=None, per_row=3, centre=None, radius=None):
    """The asset as a game would draw it, one side of every face only, as a sheet of plain
    shaded views: front faces grey, BACK FACES RED (a hole in the game), and `marks` (points,
    such as the places `overlaps` found) as magenta dots where they are in view. For looking
    at, where the numbers above cannot judge: is that opening meant, does that gap show.
    `centre` and `radius` look closely at one place."""
    import bpy
    s = _soup(objects)
    tree = s.tree
    views = views or [("front", (1, -0.55, 0.38)), ("front, far side", (1, 0.8, 0.55)), ("back", (-1, -0.5, 0.45)),
                      ("back, far side", (-1, 0.7, 0.5)), ("top", (0.15, -0.1, 1)), ("underneath", (0.3, -0.2, -1))]
    centre = (s.lo + s.hi) / 2 if centre is None else np.asarray(centre, dtype=np.float64)
    radius, far = (s.size / 2 * 1.02 if radius is None else radius), s.size * 1.5
    light = np.array([0.35, -0.45, 0.82])
    light /= np.linalg.norm(light)
    tiles = []
    for _label, d in views:
        d = np.array(d, dtype=np.float64)
        d /= np.linalg.norm(d)
        up = np.array([0.0, 0.0, 1.0]) if abs(d[2]) < 0.95 else np.array([1.0, 0.0, 0.0])
        right = np.cross(up, d)
        right /= np.linalg.norm(right)
        up = np.cross(d, right)
        look = Vector((-d).tolist())
        origin = centre + d * far
        img = np.ones((size, size, 3)) * 0.93
        step = 2 * radius / size
        for iy in range(size):
            for ix in range(size):
                o = origin + right * ((ix + 0.5) * step - radius) + up * ((iy + 0.5) * step - radius)
                co, _n, idx, _dist = tree.ray_cast(Vector(o.tolist()), look)
                if co is None:
                    continue
                n = s.N[idx]
                if float(n @ d) < -1e-6:
                    img[iy, ix] = (0.95, 0.10, 0.10)
                else:
                    img[iy, ix] = 0.25 + 0.6 * max(float(n @ light), 0.0) + 0.1 * float(n @ d)
        for m in (marks or []):
            rel = np.asarray(m) - centre
            co, _n, _idx, dist = tree.ray_cast(Vector((np.asarray(m) + d * far).tolist()), look)
            if co is not None and abs(dist - far) > s.size * 0.004:
                continue                                   # hidden behind something from here
            ix, iy = int((rel @ right + radius) / step), int((rel @ up + radius) / step)
            if 0 <= ix < size and 0 <= iy < size:
                img[max(iy - 2, 0):iy + 3, max(ix - 2, 0):ix + 3] = (0.95, 0.10, 0.85)
        tiles.append(img)
    rows = [tiles[i:i + per_row] for i in range(0, len(tiles), per_row)]
    for row in rows:
        row += [np.ones((size, size, 3))] * (per_row - len(row))
    sheet = np.concatenate([np.concatenate(row, axis=1) for row in rows[::-1]], axis=0)
    h, w = sheet.shape[:2]
    image = bpy.data.images.new("jn_inspect", w, h, alpha=False)
    image.pixels.foreach_set(np.concatenate([sheet, np.ones((h, w, 1))], axis=2).astype(np.float32).ravel())
    image.filepath_raw, image.file_format = path, "PNG"
    image.save()
    bpy.data.images.remove(image)
    return path


# --------------------------------------------------------------------------- everything at once
def inspect(objects, texture=1024, gap=None, overlap_area=None, back_share=0.0002, thin=0.5, above=None, views=42, resolution=140):
    """Run every check and list what exceeds the tolerances given:
    gap, overlap_area   parallel surfaces closer than `gap` (default 1/1500 of the asset's
                        size) over more than `overlap_area` (default: a square 1/200 of its
                        size on a side)
    back_share          back faces making up more than this share of everything seen from all
                        round, for any one piece
    thin                pieces with less than this fraction of the asset's typical texel density
                        (and at least 1% of its surface)
    Returns {"overlaps", "exposed", "texels", "floating", "findings": [text]}. No findings is
    not a finished asset: it has still to be looked at (`picture`, and in the game itself)."""
    s = _soup(objects)
    overlap_area = (s.size / 200) ** 2 if overlap_area is None else overlap_area
    r = {"size": s.size, "triangles": len(s.T), "pieces": int(s.piece.max()) + 1 if len(s.piece) else 0,
         "overlaps": overlaps(s, gap), "exposed": exposed(s, views, resolution, above), "texels": texels(s, texture), "floating": floating(s)}
    notes = []
    for o in r["overlaps"]:
        if o["area"] > overlap_area:
            notes.append("surfaces in one plane: %.4f of area, %.4f apart, facing %s, at %s" % (o["area"], o["gap"][1], o["normal"], o["where"]))
    for e in r["exposed"]["places"]:
        if e["share"] > back_share:
            notes.append("back faces in view: %.3f%% of what is seen, from %d directions (most from %s), at %s" % (e["share"] * 100, e["views"], e["seen_from"], e["where"]))
    t = r["texels"]
    for e in t["pieces"]:
        if e["density"] < t["density"] * thin and e["share"] >= 0.01:
            notes.append("thin texture: %.0f texels per unit against %.0f typical, on %.1f%% of the surface, at %s" % (e["density"], t["density"], e["share"] * 100, e["where"]))
    for e in r["floating"]:
        notes.append("a piece touching nothing: area %.4f at %s" % (e["area"], e["where"]))
    r["findings"] = notes
    return r


def text(r, name=""):
    t, x = r["texels"], r["exposed"]
    lines = ["%s: %d triangles in %d pieces, size %.3f" % (name or "asset", r["triangles"], r["pieces"], r["size"]),
             "  texture: %.0f texels per unit typical (10th to 90th percentile %.0f to %.0f), %.0f%% of the texture used" % (t["density"], t["low"], t["high"], t["used"] * 100),
             "  back faces: %.3f%% of what is seen (%.3f%% open to the far side); pairs of surfaces in one plane: %d; pieces touching nothing: %d" % (x["share"] * 100, x["through"] * 100, len(r["overlaps"]), len(r["floating"]))]
    return "\n".join(lines + ["  - " + n for n in r["findings"]])
