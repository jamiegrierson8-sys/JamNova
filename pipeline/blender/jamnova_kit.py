"""JamNova modelling kit: the shared helpers that build every approved asset.

Use from a build script or the Blender MCP:

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender")
    import jamnova_kit as kit; importlib.reload(kit)

What the kit does well is seated, assembled hardware:

- outlines pushed, turned or run along a path (`prism`, `ring`, `loft`, `trim`, `lathe`, `pipe`,
  `rotor`), with sides chosen for the form (`sides`);
- edges treated one by one (`edge`, `chamfer`, `bevel`, with `where=`);
- parts that sit in the body and are fastened to it (`cut`, `seat`, `sunk`, `shadow_gap`,
  `bar_handle`);
- gradient-atlas colouring (`write_atlas`, `tone`, `flat`, `values`) and readings (`audit`,
  `coplanar`).

It makes whole closed solids facing outwards (Roblox culls back faces), split into objects by
intended Roblox colour, transparency and animation. Units are studs.

It cannot change a surface once it is made. Designed shells, organic forms, unwrapping, baking
and hero textures are in the modules beside it: `jamnova_surface.py`, `jamnova_organic.py`,
`jamnova_bake.py`, `jamnova_paint.py` (art/TOOLKIT.md). A surface from those goes into an asset here through
`Surface.piece()`.

The defaults in this file (10 sides, the 40-degree sharp rule, one-segment chamfers, grey with no
UVs unless `uv=` is passed, `block`, `collar`, `stud`, `TARGETS`, `RANGES`, `EDGES`) are the
settings the approved assets were built with, kept so that those assets rebuild exactly. They are
not art direction. Art direction is in art/GUIDE.md, and where a comment in this file reads as a
rule, the guide decides. The figures from `audit` are evidence to look at, never targets.

Run the self-test with:  blender -b --factory-startup --python jamnova_kit.py -- --selftest
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

SIDES = 10                    # legacy default (the moulded-toy assets); new work chooses with `sides()`
SHARP = math.radians(40)      # edges steeper than this stay sharp; 10-gon sides (36 deg) shade round
CREASE = math.radians(15)     # a turned or lofted profile that bends more than this gets a hard ring there
GREY = 0.5                    # sRGB value of the single neutral material
CHAMFER = 0.12                # moulded toy: chamfer width as a share of the piece's middle dimension

# Edge treatment by how a part is made, as a share of the ASSET's longest dimension (`edge`).
# Starting values read off the approved hard-surface benchmark; change them per asset.
EDGES = {"cut": 0.0, "machined": 0.006, "folded": 0.012, "feature": 0.024}

# The moulded-toy ranges (quartiles over 177 KayKit models, art/archive/studies/MODELS.md).
TARGETS = {
    "raw_hard": (0.0, 0.20, "share of feature edges left as raw 90-degree corners"),
    "bevel_of_piece": (0.08, 0.20, "chamfer width / middle dimension of the piece it is on"),
    "tertiary_share": (0.0, 0.40, "share of pieces smaller than 0.15 of the longest dimension"),
    "flat_edges": (0.0, 0.21, "share of edge length that only subdivides a flat face"),
    "smooth": (0.95, 1.0, "share of faces smooth-shaded"),
}

# Where each approach sits, for `audit(objects, approach=...)`. Readings, not pass marks: a figure
# outside its range earns a question, not a fix. Sources: art/archive/studies/ROBLOX_GAMES.md for the
# faceted and part-built ranges; three gaming PCs for hard-surface (inflated 0.28, stripped 0.84,
# the approved benchmark 0.48).
_RAW = "share of feature edges left as raw 90-degree corners"
_BEV = "chamfer width / middle dimension of the piece it is on"
RANGES = {
    "moulded-toy": TARGETS,
    "hard-surface": {
        "raw_hard": (0.35, 0.75, _RAW, "what are all the bevels for? (inflated)", "does it look finished? (stripped)"),
        "bevel_of_piece": (0.0, 0.08, _BEV, "", "wide chamfers read as moulded"),
    },
    "part-built": {
        "raw_hard": (0.65, 1.0, _RAW, "a part-built thing is mostly raw corners", ""),
        "bevel_of_piece": (0.0, 0.05, _BEV, "", "wide chamfers read as moulded"),
    },
    "faceted": {
        "raw_hard": (0.65, 1.0, _RAW, "built and mineral things are mostly raw corners", ""),
        "bevel_of_piece": (0.0, 0.05, _BEV, "", "wide chamfers read as moulded"),
    },
}


# --------------------------------------------------------------------------- 2D outlines (counter-clockwise)
def inset(poly, d):
    """Offset a convex polygon inwards by d."""
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        a = p0 + Vector((-e1.y, e1.x)) * d
        b = p1 + Vector((-e2.y, e2.x)) * d
        t = ((b.x - a.x) * e2.y - (b.y - a.y) * e2.x) / (e1.x * e2.y - e1.y * e2.x)
        out.append((a.x + e1.x * t, a.y + e1.y * t))
    return out


def round_poly(poly, r, segs=3):
    """Round the corners of a counter-clockwise polygon (segs chords per 90 degrees). Inward
    (reflex) corners are rounded too, so a waisted silhouette can be drawn as one outline."""
    out = []
    n = len(poly)
    for i in range(n):
        p = Vector(poly[i])
        d1 = (Vector(poly[i - 1]) - p).normalized()
        d2 = (Vector(poly[(i + 1) % n]) - p).normalized()
        theta = d1.angle(d2)
        if theta > math.pi - 1e-3:
            out.append((p.x, p.y))
            continue
        turn = (math.pi - theta) * (1.0 if d2.x * d1.y - d2.y * d1.x >= 0 else -1.0)
        c = p + (d1 + d2).normalized() * (r / math.sin(theta / 2))
        start = p + d1 * (r / math.tan(theta / 2))
        a0 = math.atan2(start.y - c.y, start.x - c.x)
        steps = max(1, round(segs * abs(turn) / (math.pi / 2)))
        for k in range(steps + 1):
            a = a0 + turn * k / steps
            out.append((c.x + r * math.cos(a), c.y + r * math.sin(a)))
    return out


def rect(cx, cy, w, h):
    return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]


def rrect(cx, cy, w, h, r, segs=3):
    return round_poly(rect(cx, cy, w, h), r, segs)


def ngon(cx, cy, r, sides=SIDES):
    return [(cx + r * math.cos(2 * math.pi * k / sides), cy + r * math.sin(2 * math.pi * k / sides))
            for k in range(sides)]


SEEN = 40.0     # pixels per stud at which desk equipment is usually seen from the player's camera


def sides(radius, role="part", seen=SEEN, error=None):
    """A starting number of sides for a round form of this radius (built size, studs), from how far
    its outline may miss a true circle where players see it (C107, C108). Then look, and change it.

    A polygon of n sides misses its circle by r(1 - cos(pi / n)) at the outline; smooth shading
    and the paint hide the facets everywhere else. `seen` is how many pixels a stud covers at the
    distance the part is usually seen (40: desk equipment from the third-person camera; more for
    what is seen close, fewer for a room's furniture across the floor). `error` is the miss allowed,
    in pixels: 0.6 for a "part", 0.35 for a "hero" form (a lit ring or opening, the signature, a
    large outline seen edge-on). Floors: 12 for a hero, 8 for a part, 6 below 0.03 studs; a
    "fastener" is a hexagon. The count is rounded up to an even number.

    It is a judgement, not a rule: give more where the outline leads the design or the part is
    seen close, fewer where it is half hidden or seen face-on. Parts that meet share a count, so
    their edges line up (a ring follows the grille it sits on). The demonstration (C107): the
    rocket microphone's 40-sided parts were within a twentieth of a pixel of a circle at play
    size; at 20 sides, a quarter of a pixel, and no one could tell them apart.
    Returned before C108 (no build used it): 24 or 16 for a hero, 16, 12 or 8 for a part.
    """
    if role == "fastener":
        return 6
    hero = role == "hero"
    allowed = (error if error is not None else 0.35 if hero else 0.6) / max(float(seen), 1e-6)
    floor = 12 if hero else 8 if radius >= 0.03 else 6
    if radius <= allowed:
        return floor
    n = math.ceil(math.pi / math.acos(1.0 - allowed / radius))
    return max(floor, n + n % 2)


def cutrect(cx, cy, w, h, c):
    """A rectangle with its corners cut at 45 degrees: a planar motif for plates, windows and panels."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]


def cut_ngon(half, c, n, cx=0.0, cy=0.0):
    """A square of half-side `half` with its corners cut by c, drawn with n points in the order of
    `ngon`: the outer outline of a `ring` whose inner outline is a circle (a square frame round a
    round opening). With n = 24, c = half * (1 - tan 30 degrees) keeps every side straight."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        ca, sa = abs(math.cos(a)), abs(math.sin(a))
        r = min(half / max(ca, sa), (2 * half - c) / (ca + sa))
        out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def slanted(cx, cy, length, height):
    """A slot whose ends are cut at 45 degrees (louvres, vents)."""
    h = height / 2
    return [(cx - length / 2 - h, cy - h), (cx + length / 2 - h, cy - h), (cx + length / 2 + h, cy + h), (cx - length / 2 + h, cy + h)]


def spoke(cx, cy, angle, r0, r1, w):
    """A flat bar from r0 to r1 out of a centre (guards, struts, wheel spokes)."""
    c, s = math.cos(angle), math.sin(angle)
    return [(cx + r * c - o * s, cy + r * s + o * c) for r, o in ((r0, -w / 2), (r1, -w / 2), (r1, w / 2), (r0, w / 2))]


def scaled(outline, sx, sy=None, about=None, shift=(0.0, 0.0)):
    """The same outline scaled about a point and shifted: the sections of a taper, bulge or lean."""
    sy = sx if sy is None else sy
    if about is None:
        about = (sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline))
    return [(about[0] + (x - about[0]) * sx + shift[0], about[1] + (y - about[1]) * sy + shift[1]) for x, y in outline]


def bezier(p0, p1, p2, p3, steps):
    """Points and unit tangents along a cubic Bezier in 2D."""
    p0, p1, p2, p3 = (Vector(p) for p in (p0, p1, p2, p3))
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        point = u ** 3 * p0 + 3 * u * u * t * p1 + 3 * u * t * t * p2 + t ** 3 * p3
        tangent = 3 * u * u * (p1 - p0) + 6 * u * t * (p2 - p1) + 3 * t * t * (p3 - p2)
        out.append((point, tangent.normalized()))
    return out


# --------------------------------------------------------------------------- drawing planes
class Frame:
    """A drawing plane: x runs to the viewer's right, y up, d out of the surface."""

    def __init__(self, origin, normal, up=(0, 0, 1)):
        self.o = Vector(origin)
        self.n = Vector(normal).normalized()
        self.u = Vector(up).normalized()
        self.r = self.u.cross(self.n).normalized()

    def p(self, x, y, d=0.0):
        return self.o + self.r * x + self.u * y + self.n * d


UP = Frame((0, 0, 0), (0, 0, 1), up=(0, 1, 0))     # p(x, y, z)


# --------------------------------------------------------------------------- pieces
class Piece:
    """Plain vertex and face lists, so a part can be modelled once, then moved, copied and merged."""

    def __init__(self, verts, faces, swatch=None, sharp=(), soft=False):
        self.verts, self.faces = verts, faces
        self.soft = soft              # cushions and padding: no edge of this piece is ever marked hard
        self.sharp = sharp            # vertex-index pairs of edges a builder marked hard (lathe creases)
        # Only used when textures were asked for: (column, row) in a gradient atlas, or a function
        # (position, face normal, face centre) -> (u, v) for strips, rings and screens.
        self.swatch = swatch

    @classmethod
    def of(cls, bm, swatch=None, soft=False):
        bm.verts.index_update()
        piece = cls([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], swatch,
                    [] if soft else [(e.verts[0].index, e.verts[1].index) for e in bm.edges if not e.smooth], soft)
        bm.free()
        return piece

    def placed(self, matrix):
        """The piece moved by a matrix. A painted mapping moves with it; note that the normal it is
        then handed is not unit length when the matrix scales (a 2/3 scale hands over 1.5 n).
        The kit's own mappings (`tone`, `flat`) normalise it; do the same in yours before
        comparing it with anything."""
        swatch = self.swatch
        if callable(swatch):                      # keep a painted mapping attached to the part as it moves
            inv, rot, local = matrix.inverted(), matrix.to_3x3().inverted(), swatch
            swatch = lambda co, n, c: local(inv @ co, rot @ n, inv @ c)
        return Piece([matrix @ v for v in self.verts], self.faces, swatch, self.sharp, self.soft)

    def painted(self, swatch):
        return Piece(self.verts, self.faces, swatch, self.sharp, self.soft)


def to_bm(pieces):
    bm = bmesh.new()
    for piece in pieces:
        vs = [bm.verts.new(v) for v in piece.verts]
        for f in piece.faces:
            bm.faces.new([vs[i] for i in f])
        for a, b in piece.sharp:
            edge = bm.edges.get((vs[a], vs[b]))
            if edge:
                edge.smooth = False
    return bm


def placement(pos, normal, scale=1.0):
    """Matrix that stands a part modelled along +Z at pos, facing normal."""
    rot = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
    return Matrix.Translation(Vector(pos)) @ rot.to_matrix().to_4x4() @ Matrix.Scale(scale, 4)


def solid(bm):
    """Make closed shells face outwards whatever order their faces were built in."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return bm


# --------------------------------------------------------------------------- solids
def loft(fr, sections, soft=False):
    """A closed solid through cross-sections [(outline, depth), ...] with equal point counts.

    Two sections make a prism; give them different outlines (see `scaled`) and the box tapers,
    steps or leans. Do that for a reason (a wedge, a batter, a prow): a plain prism is a
    legitimate shape, and bulging the main masses is what made the first PC read as inflated.
    """
    bm = bmesh.new()
    rings = [[bm.verts.new(fr.p(x, y, d)) for x, y in outline] for outline, d in sections]
    n = len(rings[0])
    assert all(len(r) == n for r in rings), "every section needs the same number of points"
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    # A wall that turns between sections gets a hard ring there, all the way round or not at all:
    # left to the 40-degree rule a belly comes out sharp on one side and soft on the other.
    for k in range(1, len(rings) - 1) if not soft else ():
        turns = []
        for i in range(n):
            a, b = rings[k][i].co - rings[k - 1][i].co, rings[k + 1][i].co - rings[k][i].co
            if a.length > 1e-9 and b.length > 1e-9:
                turns.append(a.angle(b))
        if turns and sum(turns) / len(turns) > CREASE:
            for i in range(n):
                edge = bm.edges.get((rings[k][i], rings[k][(i + 1) % n]))
                if edge:
                    edge.smooth = False
    return solid(bm)


def crease(bm, where):
    """Mark the edges that pass a test as hard (after a boolean, which forgets the marks)."""
    for e in bm.edges:
        if where(e):
            e.smooth = False
    return bm


def trim(bm, fr, d):
    """Slice a closed solid with the plane at depth d of frame fr, keep what lies behind it and
    cap the cut: a wedge or a sloped top on any prism."""
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    made = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=fr.p(0, 0, d), plane_no=fr.n, clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in made["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    return solid(bm)


def prism(fr, outline, d0, d1):
    return loft(fr, [(outline, d0), (outline, d1)])


def ring(fr, outer, inner, d0, d1):
    """A closed ring between two outlines with the same number of points."""
    assert len(outer) == len(inner)
    bm = bmesh.new()
    ob, of, ib, if_ = ([bm.verts.new(fr.p(x, y, d)) for x, y in line] for line in (outer, inner) for d in (d0, d1))
    n = len(outer)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob[i], ob[j], of[j], of[i]))
        bm.faces.new((ib[i], ib[j], if_[j], if_[i]))
        bm.faces.new((of[i], of[j], if_[j], if_[i]))
        bm.faces.new((ob[i], ob[j], ib[j], ib[i]))
    return solid(bm)


def lathe(fr, cx, cy, profile, sides=SIDES, soft=False):
    """A turned solid: profile is [(radius, depth), ...] along the frame's normal.

    A radius of 0 at either end closes it to a point; otherwise it is capped flat. Use it for
    what turns, flows or is pressed (wheels, knobs, pumps, fittings, feet, buttons, screws). A
    plain cylinder is two profile points; add a lip, a step or a recessed face where the real
    part has one. Pass `sides=` (see `sides`): the default of 10 is the moulded-toy assets'.
    """
    bm = bmesh.new()
    rows = []
    for r, d in profile:
        if r <= 1e-9:
            rows.append([bm.verts.new(fr.p(cx, cy, d))])
        else:
            rows.append([bm.verts.new(fr.p(x, y, d)) for x, y in ngon(cx, cy, r, sides)])
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    for row in (rows[0], rows[-1]):
        if len(row) > 1:
            bm.faces.new(row)
    # Hard rings where the profile bends: with only the 40-degree rule a 36-degree flare is smoothed
    # into its neighbours and the turned shape goes soft.
    # A flat cap counts as a stretch of profile running to the axis, so its rim is tested too: a
    # 35-degree flare under a foot used to melt into the cap.
    points = [(0.0, profile[0][1])] + [tuple(p) for p in profile] + [(0.0, profile[-1][1])]
    for i in range(len(profile)) if not soft else ():
        if len(rows[i]) == 1:
            continue
        a = Vector((points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]))
        b = Vector((points[i + 2][0] - points[i + 1][0], points[i + 2][1] - points[i + 1][1]))
        if a.length > 1e-9 and b.length > 1e-9 and a.angle(b) > CREASE:
            for k in range(sides):
                edge = bm.edges.get((rows[i][k], rows[i][(k + 1) % sides]))
                if edge:
                    edge.smooth = False
    return solid(bm)


def collar(fr, cx, cy, r, d, width, proud):
    """A chamfered band around a round form at depth d (a fitting, a hoop, a nut). A real part, not
    a cover for every joint: banding every joint is part of what reads as toy-like."""
    c = min(proud, width / 2) * 0.6
    return lathe(fr, cx, cy, [(r - 0.02, d - width / 2), (r + proud - c, d - width / 2), (r + proud, d - width / 2 + c),
                              (r + proud, d + width / 2 - c), (r + proud - c, d + width / 2), (r - 0.02, d + width / 2)])


def stud(fr, cx, cy, r, d, height=None):
    """A low dome (rivet, button, bolt head) sitting on the surface at depth d, sunk slightly into it."""
    h = r * 0.7 if height is None else height
    return lathe(fr, cx, cy, [(r, d - h * 0.3), (r, d + h * 0.35), (r * 0.62, d + h), (0, d + h)])


def tube(path, r, y):
    """A tube of SIDES sides swept along a path of (point, tangent) pairs in the X-Z plane at depth y."""
    bm = bmesh.new()
    rings = []
    for point, tangent in path:
        centre = Vector((point.x, y, point.y))
        n1 = Vector((tangent.y, 0.0, -tangent.x))
        n2 = Vector((0.0, 1.0, 0.0))
        rings.append([bm.verts.new(centre + r * (math.cos(2 * math.pi * k / SIDES) * n1
                                                 + math.sin(2 * math.pi * k / SIDES) * n2))
                      for k in range(SIDES)])
    for a, b in zip(rings, rings[1:]):
        for k in range(SIDES):
            j = (k + 1) % SIDES
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    return solid(bm)


def fillet(points, radius, steps=4):
    """Round the corners of a 3D polyline: each inner corner becomes an arc of `steps` segments."""
    pts = [Vector(p) for p in points]
    out = [pts[0]]
    for i, (a, b, c) in enumerate(zip(pts, pts[1:], pts[2:])):
        u1, u2 = (a - b).normalized(), (c - b).normalized()
        theta = u1.angle(u2)
        if theta > math.pi - 1e-3:
            out.append(b)
            continue
        # an end stretch can be used up entirely; a stretch between two corners is shared
        room1 = (0.98 if i == 0 else 0.49) * (a - b).length
        room2 = (0.98 if i == len(pts) - 3 else 0.49) * (c - b).length
        d = min(radius / math.tan(theta / 2), room1, room2)
        r = d * math.tan(theta / 2)
        centre = b + (u1 + u2).normalized() * (r / math.sin(theta / 2))
        v1, v2 = b + u1 * d - centre, b + u2 * d - centre
        phi = v1.angle(v2)
        for k in range(steps + 1):
            t = k / steps
            out.append(centre + (math.sin((1 - t) * phi) * v1 + math.sin(t * phi) * v2) / math.sin(phi))
    out.append(pts[-1])
    return out


def pipe(points, r, sides=SIDES):
    """A round bar along any 3D polyline (handles, arms, rails, cables). Round the corners first
    with `fillet`; the section is carried along without twisting."""
    pts = [Vector(p) for p in points]
    tangents = []
    for i in range(len(pts)):
        tangents.append((pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized())
    ref = Vector((0, 1, 0)) if abs(tangents[0].y) < 0.9 else Vector((1, 0, 0))
    n1 = (ref - ref.dot(tangents[0]) * tangents[0]).normalized()
    bm = bmesh.new()
    rings = []
    for i, (p, t) in enumerate(zip(pts, tangents)):
        if i:
            n1 = tangents[i - 1].rotation_difference(t) @ n1
            n1 = (n1 - n1.dot(t) * t).normalized()
        n2 = t.cross(n1)
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * k / sides) * n1 + math.sin(2 * math.pi * k / sides) * n2))
                      for k in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    return solid(bm)


# --------------------------------------------------------------------------- edges
def at(fr, d, tol=1e-4):
    """Edge test: both ends lie on the plane at depth d of frame fr."""
    return lambda e: all(abs((v.co - fr.o).dot(fr.n) - d) < tol for v in e.verts)


def on_circles(fr, d, centres, r, tol=0.02):
    """Edge test: both ends lie at depth d on a circle of radius r around one of the centres."""
    def test(e):
        for v in e.verts:
            rel = v.co - fr.o
            x, y = rel.dot(fr.r), rel.dot(fr.u)
            if abs(rel.dot(fr.n) - d) > 1e-4 or min(abs(math.hypot(x - cx, y - cy) - r) for cx, cy in centres) > tol:
                return False
        return True
    return test


def bevel(bm, width, segs=2, where=None):
    """Round the hard edges with a multi-segment bevel (hero rims; `chamfer` is the default tool)."""
    bm.normal_update()
    edges = [e for e in bm.edges
             if e.is_manifold and e.calc_face_angle(0.0) > SHARP and (where is None or where(e))]
    if edges:
        made = bmesh.ops.bevel(bm, geom=edges, offset=width, offset_type="OFFSET", segments=segs,
                               profile=0.5, affect="EDGES", clamp_overlap=True)
        if segs == 1:
            # A chamfer is a facet with two defined borders, whatever its angle. Left to the
            # 40-degree rule, chamfers on tapered or bellied parts (35 degrees) melted into their
            # neighbours while those on square parts (45) stayed crisp: keycaps came out as blobs.
            strip = set(made["faces"])
            for f in strip:
                for e in f.edges:
                    if any(g not in strip for g in e.link_faces):
                        e.smooth = False
        # where a clamped bevel meets a rounded corner it leaves zero-length edges and zero-area
        # faces; prep would delete those and shift the normals around them
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-4)
        bmesh.ops.dissolve_degenerate(bm, dist=2e-4, edges=bm.edges[:])
    return bm


def chamfer(bm, share=CHAMFER, width=None, where=None):
    """A flat 45-degree chamfer: a facet with two hard borders.

    With `width` and usually `where`, the chosen edges of this piece get a chamfer of that width:
    the normal use (see `edge` for a width chosen by how the part is made). With neither, EVERY
    hard edge gets one wide chamfer of `share` of the piece's middle dimension: the moulded-toy
    treatment (KayKit median 0.11), which makes a part look moulded rather than cut and, applied
    to a whole asset, bubbly. Use that form only in that approach.
    """
    extent = sorted(max(v.co[i] for v in bm.verts) - min(v.co[i] for v in bm.verts) for i in range(3))
    if width is None:
        width = min(share * (extent[1] or extent[2]), 0.38 * (extent[0] or extent[1]))
    return bevel(bm, width, 1, where)


def block(fr, outline, d0, d1, share=CHAMFER, taper=1.0):
    """The moulded-toy box: a prism (optionally tapered towards the front) with every hard edge
    chamfered. In the other approaches use `prism` and then `edge` on the edges that earn it."""
    sections = [(outline, d0), (scaled(outline, taper) if taper != 1.0 else outline, d1)]
    return chamfer(loft(fr, sections), share)


def edge(bm, made, size, where=None):
    """Edge treatment chosen by how the part is made; `size` is the asset's longest dimension.

    "cut" (sawn, part-built, masonry): raw, nothing happens. "machined" (plates, trims, bars)
    and "folded" (sheet-metal corners): a narrow flat chamfer that catches a line of light.
    "feature": the one wider designed chamfer on a main mass, such as round a lid. "moulded"
    (plastic, padding): the wide per-piece chamfer of the moulded-toy approach. Pass `where`
    unless the whole piece really is made that way. Widths come from EDGES and are a start.
    """
    if made == "moulded":
        return chamfer(bm, where=where)
    width = EDGES[made] * size
    return bevel(bm, width, 1, where) if width else bm


def slab(fr, outline, d0, d1, front=0.0, back=0.0, segs=2):
    """A prism with its front and / or back rim rounded by a multi-segment bevel."""
    bm = prism(fr, outline, d0, d1)
    if front:
        bevel(bm, front, segs, at(fr, d1))
    if back:
        bevel(bm, back, segs, at(fr, d0))
    return bm


def _enum(struct, prop, want):
    ids = [i.identifier for i in struct.bl_rna.properties[prop].enum_items]
    return want if want in ids else ids[0]


def _boolean(bm, tool_bm, operation):
    def temp(source, name):
        mesh = bpy.data.meshes.new(name)
        source.to_mesh(mesh)
        source.free()
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    target, tool = temp(bm, "_jn_target"), temp(tool_bm, "_jn_tool")
    mod = target.modifiers.new("bool", "BOOLEAN")
    mod.operation = _enum(bpy.types.BooleanModifier, "operation", operation)
    mod.solver = _enum(bpy.types.BooleanModifier, "solver", "EXACT")
    mod.object = tool
    bpy.context.view_layer.update()
    out = bmesh.new()
    out.from_object(target, bpy.context.evaluated_depsgraph_get())
    bmesh.ops.dissolve_limit(out, angle_limit=math.radians(0.5), verts=out.verts[:], edges=out.edges[:])
    # The dissolve leaves a face that had holes cut in it as one "keyhole" polygon. Bevelling the
    # rim of such a face can fill the holes back in (it covered two roof fans of the PC), so split
    # every many-sided face into convex ones first.
    bmesh.ops.connect_verts_concave(out, faces=[f for f in out.faces if len(f.verts) > 4])
    for ob in (target, tool):
        mesh = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(mesh)
    return out


def cut(bm, cutter):
    """Boolean difference of closed solids (wells, openings). Flat leftovers are dissolved."""
    return _boolean(bm, cutter, "DIFFERENCE")


def fuse(bm, other):
    """Boolean union: makes one connected piece out of solids that overlap (a rotor: hub plus blades)."""
    return _boolean(bm, other, "UNION")


# --------------------------------------------------------------------------- parts that sit in, not on
def plate(fr, outline, d0, d1, width):
    """A plate standing a little out of a surface: a prism with its front rim chamfered."""
    return bevel(prism(fr, outline, d0, d1), width, 1, at(fr, d1)) if width else prism(fr, outline, d0, d1)


def seat(fr, outline, face, depth=0.04, proud=0.015, gap=0.02, width=0.012):
    """A pocket and the plate that sits in it: returns (cutter, plate).

    Cut the host with the cutter (in the same boolean as its other openings; cutters must not
    touch) and add the plate as its own piece: it stands `proud` of the host's `face`, with a
    real seam of `gap` all round, so it reads as fitted rather than stuck on. `outline` must be
    convex. Paint or shade the pocket's floor dark where the asset is coloured.
    """
    return prism(fr, inset(outline, -gap), face - depth, face + 1.0), plate(fr, outline, face - depth + 0.005, face + proud, width)


def sunk(fr, outline, d0, d1, slots, width=0.012, paint=None, dark=None, depth=0.035):
    """A plate with slots sunk into its face (vents, ports, grilles), as ONE piece.

    The slot rims take the same small chamfer as the plate's front rim. There is no separate
    floor to z-fight: when the asset is coloured, pass `paint` and `dark`, both mappings
    (position, normal, face centre) -> (u, v), and floors and walls of the slots take `dark`.
    The plate must be thicker than the slots are deep, plus 0.03 of clearance to whatever it
    lies on. Slots must not touch each other; leave more than two chamfer widths between them.
    """
    cutter = to_bm([Piece.of(prism(fr, s, d1 - depth, d1 + 0.1)) for s in slots])
    bm = bevel(cut(prism(fr, outline, d0, d1), cutter), width, 1, at(fr, d1))
    if paint is None:
        return Piece.of(bm)
    boxes = [(min(q[0] for q in s) - 1e-3, max(q[0] for q in s) + 1e-3, min(q[1] for q in s) - 1e-3, max(q[1] for q in s) + 1e-3)
             for s in slots]

    def uv(co, n, c):
        rel = c - fr.o
        x, y, d = rel.dot(fr.r), rel.dot(fr.u), rel.dot(fr.n)
        if d < d1 - width * 0.75 and any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in boxes):
            return dark(co, n, c)
        return paint(co, n, c)
    return Piece.of(bm, uv)


def shadow_gap(fr, outline, d0, d1, back=0.035, wall=0.14):
    """A recessed band between a body and its lid or base: build it dark and stop the body short
    of the lid by d1 - d0. The lid then reads as a lid without overhanging."""
    return ring(fr, inset(outline, back), inset(outline, back + wall), d0, d1)


def bar_handle(fr, x0, x1, y, height, thick, tab, d0, d1):
    """A flat bar bent as a bolted handle is: a tab at each end lying on the surface at height y, a
    45-degree leg, the grip. Drawn in the frame's x-y plane, extruded from d0 to d1. Put a
    mount under each tab (`seat`) and a bolt through it: an attachment shows how it is fixed."""
    w = thick * math.sqrt(2)
    a0, a1 = x0 + tab, x1 - tab
    outline = [(x0, y), (a0 + w - thick, y), (a0 + w + height - 2 * thick, y + height - thick),
               (a1 - w - height + 2 * thick, y + height - thick), (a1 - w + thick, y), (x1, y),
               (x1, y + thick), (a1, y + thick), (a1 - height + thick, y + height), (a0 + height - thick, y + height),
               (a0, y + thick), (x0, y + thick)]
    return prism(fr, outline, d0, d1)


def rotor(blades=7, r0=0.08, r1=0.25, sweep=0.75, z=0.066, thick=0.02, pitch=0.024,
          chords=((0.0, 0.026), (0.3, 0.042), (0.65, 0.056), (1.0, 0.050)), hub=None, hub_sides=16):
    """A fan, propeller or turbine wheel along +Z as ONE piece: swept, pitched blades fused to a
    turned hub. `chords` is [(position along the blade 0-1, half chord)]; the sweep grows with
    the square of the position. About half the disc should be blade: more reads as a blob, less
    as a spider. Give blades, hub and housing three different values when it is coloured."""
    bm = bmesh.new()
    for blade in range(blades):
        base = 2 * math.pi * blade / blades
        rows = []
        for t, half in chords:
            r = r0 + (r1 - r0) * t
            mid = base - sweep * t * t
            row = []
            for side in (1, -1):
                a = mid + side * half / r
                for up in (1, -1):
                    row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z + side * pitch + up * thick / 2)))
            rows.append(row)
        for a, c in zip(rows, rows[1:]):
            bm.faces.new((a[0], a[2], c[2], c[0]))
            bm.faces.new((a[1], c[1], c[3], a[3]))
            bm.faces.new((a[0], c[0], c[1], a[1]))
            bm.faces.new((a[2], a[3], c[3], c[2]))
        bm.faces.new((rows[0][0], rows[0][1], rows[0][3], rows[0][2]))
        bm.faces.new((rows[-1][0], rows[-1][2], rows[-1][3], rows[-1][1]))
    if hub is None:
        hub = [(r0 * 1.19, z - 0.036), (r0 * 1.19, z + 0.034), (r0, z + 0.052), (0.0, z + 0.052)]
    return fuse(lathe(UP, 0, 0, hub, sides=hub_sides), solid(bm))


# --------------------------------------------------------------------------- scene
def box_uv(bm, scale=0.25):
    """Plain box-mapped UVs (4 studs per tile). Opt-in: only when the user asked for textures."""
    layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        axis = max(range(3), key=lambda i: abs(f.normal[i]))
        i, j = ((1, 2), (0, 2), (0, 1))[axis]
        for loop in f.loops:
            loop[layer].uv = (loop.vert.co[i] * scale, loop.vert.co[j] * scale)


TOP_LIGHT = 0.3               # how much a face's upward tilt, rather than its height, picks the light end


def hex_rgb(colour):
    colour = colour.lstrip("#")
    return tuple(int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4))


def write_atlas(path, cells, regions=(), size=1024, grid=(8, 4), spare="#808080"):
    """Opt-in: paint a gradient atlas and save it as a PNG.

    cells:   {(col, row): (top hex, bottom hex[, highlight])}. Each cell is a vertical gradient,
             light at the top; `highlight` (0-0.2) paints a soft bright band just under the top,
             so the upper rims of a piece catch a painted glint, and the foot is slightly darkened.
    regions: [((u0, v0, u1, v1), painter)] for anything drawn (spectrum strips, screens);
             painter(x, y) takes 0-1 numpy grids across the region and returns an (h, w, 3) array.
    Colours are sRGB values as you would pick them.
    """
    import numpy as np
    img = np.ones((size, size, 4), np.float32)
    img[..., :3] = hex_rgb(spare)
    cols, rows = grid
    cw, ch = size // cols, size // rows
    t = ((np.arange(ch) + 0.5) / ch)[:, None]
    for (c, r), spec in cells.items():
        top, bottom = np.array(hex_rgb(spec[0])), np.array(hex_rgb(spec[1]))
        ease = t * t * (3 - 2 * t)
        colour = bottom + (top - bottom) * ease
        if len(spec) > 2 and spec[2]:
            colour = colour + spec[2] * np.exp(-((t - 0.90) / 0.045) ** 2)
        colour = colour * (1 - 0.18 * np.exp(-(t / 0.07) ** 2))
        img[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw, :3] = np.clip(colour, 0, 1)[:, None, :]
    for (u0, v0, u1, v1), painter in regions:
        x0, x1, y0, y1 = round(u0 * size), round(u1 * size), round(v0 * size), round(v1 * size)
        xs, ys = (np.arange(x1 - x0) + 0.5) / (x1 - x0), (np.arange(y1 - y0) + 0.5) / (y1 - y0)
        img[y0:y1, x0:x1, :3] = np.clip(painter(*np.meshgrid(xs, ys)), 0, 1)
    name = os.path.basename(path)
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    image = bpy.data.images.new(name, size, size, alpha=False)
    image.pixels.foreach_set(img.ravel())
    image.filepath_raw = path
    image.file_format = "PNG"
    image.save()
    return image


def atlas_material(name, image):
    """Opt-in: one material showing the atlas, for every textured part of an asset."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    tex = next((n for n in nodes if n.type == "TEX_IMAGE"), None) or nodes.new("ShaderNodeTexImage")
    tex.image = image
    links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    for sock in bsdf.inputs:
        if sock.identifier == "Roughness":
            sock.default_value = 0.6
        elif sock.identifier == "Metallic":
            sock.default_value = 0.0
    mat.use_backface_culling = True
    return mat


def flat_material(name, colour, alpha=1.0):
    """Opt-in: a plain colour, optionally see-through (glass)."""
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    rgb = tuple(c ** 2.2 for c in hex_rgb(colour))
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    values = {"Base Color": (*rgb, 1.0), "Roughness": 0.2, "Metallic": 0.0, "Alpha": alpha}
    for sock in bsdf.inputs:
        if sock.identifier in values:
            sock.default_value = values[sock.identifier]
    mat.diffuse_color = (*rgb, alpha)
    mat.use_backface_culling = True
    if alpha < 1.0:
        for prop, value in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
            try:
                setattr(mat, prop, value)
            except (AttributeError, TypeError):
                pass
    return mat


def swatch_uv(bm, cell, faces=None, grid=(8, 4), margin=0.07, axis=2, top_light=0.0):
    """Opt-in, only when the user asked for a textured asset: map a whole piece into one cell of
    a gradient atlas, the way the reference models are mapped.

    `cell` is (column, row) counted from the bottom-left of a `grid` of vertical gradients
    (light at the top of each cell). V follows the piece's height along `axis`, so its top takes
    the light end and its base the dark end; U is the cell's centre, because only V matters.
    `margin` keeps the UVs off the cell's edges so neighbouring colours never bleed in.
    `top_light` (0-1) lets faces that point up take a lighter stretch than faces that point
    down at the same height: a painted top light. `cell` may instead be a function
    (position, face normal, face centre) -> (u, v) for strips, rings and screens.
    """
    layer = bm.loops.layers.uv.active or bm.loops.layers.uv.new("UVMap")
    faces = bm.faces[:] if faces is None else faces
    heights = [v.co[axis] for f in faces for v in f.verts]
    lo = min(heights)
    span = (max(heights) - lo) or 1.0
    cols, rows = grid
    for f in faces:
        centre = f.calc_center_median()
        for loop in f.loops:
            if callable(cell):
                loop[layer].uv = cell(loop.vert.co, f.normal, centre)
                continue
            t = (loop.vert.co[axis] - lo) / span
            t = t * (1 - top_light) + top_light * (0.5 + 0.5 * f.normal[axis])
            loop[layer].uv = ((cell[0] + 0.5) / cols, (cell[1] + margin + t * (1 - 2 * margin)) / rows)
    return bm


def cell_uv(cell, t, grid=(8, 4), margin=0.07):
    """The point a share t (0 dark end, 1 light end) up a cell of a gradient atlas."""
    t = min(max(t, 0.0), 1.0)
    return ((cell[0] + 0.5) / grid[0], (cell[1] + margin + (1 - 2 * margin) * t) / grid[1])


def tone(cell, lo, hi, a=0.45, b=0.85, top=0.10, axis=2, grid=(8, 4)):
    """Opt-in mapping: a NARROW stretch (a to b) of a gradient swatch between two heights.

    A plane then keeps one value and neighbouring parts differ by a step, which separates
    them better than a full gradient inside each. Give `lo` and `hi` as the whole asset's
    extent and every piece mapped this way shares one fall of light. `top` lifts faces that
    look up. Gradient strength runs against size: a narrow stretch on a large panel, a wide
    one (0 to 1) on small turned metal.
    """
    def uv(co, n, c):
        h = min(max((co[axis] - lo) / ((hi - lo) or 1.0), 0.0), 1.0)
        return cell_uv(cell, a + (b - a) * h + top * n.normalized()[axis], grid)
    return uv


def flat(cell, t, top=0.0, axis=2, grid=(8, 4)):
    """Opt-in mapping: one value of a swatch for the whole piece (`top` lifts faces that look up)."""
    return lambda co, n, c: cell_uv(cell, t + top * n.normalized()[axis], grid)


def values(objects, close=0.035, share=0.03):
    """How light each object is, as flat colour: {name: (value 0-1, share of area)}, and the
    pairs of sizeable opaque objects whose values are within `close` of each other.

    Run it on the first look at any coloured asset. Neighbouring parts must differ in value,
    not only in hue (a moving part, its centre and its housing take three values), and four
    assets in a row were first built with their main parts merged into one dark mass. Pairs
    that do not touch, or are meant to match, can be ignored: this is a reading.
    The value is a mean per object: an object that holds pieces of different values, or
    dark inner faces, reads blurred. Use it to find merged masses, then judge by eye.
    Returns (table, near).
    """
    import numpy as np
    cache, table = {}, {}

    def luma(rgb):
        return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

    for ob in objects:
        if ob.type != "MESH" or not ob.data.polygons:
            continue
        mesh = ob.data
        mat = mesh.materials[0] if mesh.materials else None
        tree = mat.node_tree if mat else None
        bsdf = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if tree else None
        tex = next((n for n in tree.nodes if n.type == "TEX_IMAGE" and n.image), None) if tree else None
        alpha = bsdf.inputs["Alpha"].default_value if bsdf else 1.0
        areas = np.array([p.area for p in mesh.polygons]) * abs(ob.matrix_world.to_3x3().determinant()) ** (2 / 3)
        if tex and mesh.uv_layers:
            image = tex.image
            if image.name not in cache:
                w, h = image.size
                cache[image.name] = np.array(image.pixels[:], np.float32).reshape(h, w, -1)
            px = cache[image.name]
            h, w = px.shape[:2]
            uvs = mesh.uv_layers[0].data
            lum = np.empty(len(mesh.polygons))
            for p in mesh.polygons:
                u = sum(uvs[i].uv.x for i in p.loop_indices) / p.loop_total
                v = sum(uvs[i].uv.y for i in p.loop_indices) / p.loop_total
                lum[p.index] = luma(px[min(int(v * h), h - 1) % h, min(int(u * w), w - 1) % w])
            value = float((lum * areas).sum() / areas.sum())
        else:
            colour = bsdf.inputs["Base Color"].default_value if bsdf else (GREY ** 2.2,) * 3
            value = luma([c ** (1 / 2.2) for c in colour[:3]])
        table[ob.name] = (round(value, 3), float(areas.sum()), alpha < 1.0 or "glow" in ob.name.lower() or "screen" in ob.name.lower())
    total = sum(a for _, a, _ in table.values()) or 1.0
    solid_ = sorted((v, n) for n, (v, a, special) in table.items() if not special and a / total >= share)
    near = [(a[1], b[1], round(b[0] - a[0], 3)) for a, b in zip(solid_, solid_[1:]) if b[0] - a[0] < close]
    return {n: (v, round(a / total, 3)) for n, (v, a, _) in table.items()}, near


def grey_material():
    """The one material: neutral grey, opaque, back faces hidden as they are in Roblox."""
    mat = bpy.data.materials.get("JamNova_Grey") or bpy.data.materials.new("JamNova_Grey")
    if mat.node_tree is None:
        mat.use_nodes = True
    linear = GREY ** 2.2
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    values = {"Base Color": (linear, linear, linear, 1.0), "Roughness": 0.7, "Metallic": 0.0, "Alpha": 1.0}
    for sock in bsdf.inputs:
        if sock.identifier in values:
            sock.default_value = values[sock.identifier]
    mat.diffuse_color = (linear, linear, linear, 1.0)
    mat.use_backface_culling = True
    return mat


def to_mesh(name, pieces, uv=False):
    """Merge pieces into one mesh: smooth faces, hard edges marked sharp. Returns (mesh, triangles).

    No UVs by default (texturing is opt-in). `uv=True` box-maps; `uv="swatch"` maps each piece
    into its own `Piece.swatch` cell of a gradient atlas.
    """
    bm = to_bm(pieces)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    soft, start = set(), 0
    for piece in pieces:
        if piece.soft:
            soft.update(e for f in bm.faces[start:start + len(piece.faces)] for e in f.edges)
        start += len(piece.faces)
    if uv == "swatch":
        bm.faces.ensure_lookup_table()
        start = 0
        for piece in pieces:
            assert piece.swatch is not None, f"{name}: every piece needs a swatch cell"
            swatch_uv(bm, piece.swatch, bm.faces[start:start + len(piece.faces)], top_light=TOP_LIGHT)
            start += len(piece.faces)
    elif uv:
        box_uv(bm)
    # Faces left by booleans can have corners in a straight line; an exporter's ear-clipping then
    # makes zero-area triangles there, which prep deletes. Split those faces ourselves, safely
    # (after the UVs, which are assigned by each piece's own run of faces).
    big = [f for f in bm.faces if len(f.verts) > 4]
    if big:
        bmesh.ops.triangulate(bm, faces=big, ngon_method="BEAUTY")
        bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if e.is_manifold and e.calc_face_angle(0.0) > SHARP and e not in soft:
            e.smooth = False                      # edges a builder already marked hard stay hard
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    bm.free()
    return mesh, tris


def bake_weighted_normals(objects):
    """Face-area weighted normals, baked into the mesh: flat faces stay flat, chamfers carry the curve."""
    for ob in objects:
        mod = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
        mod.keep_sharp = True
        mod.weight = 50
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in objects:
        old = ob.data
        new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        ob.modifiers.clear()
        for user in [o for o in bpy.data.objects if o.data is old]:
            user.data = new
        name = old.name
        bpy.data.meshes.remove(old)
        new.name = name


def build_objects(collection_name, groups, instances=None, uv=False, material=None, materials=None):
    """Turn {object name: [pieces or bmeshes]} into grey objects in a collection of their own.

    `groups` is the split by intended Roblox colour / transparency. `instances` is
    {base name: (pieces, [matrices])} for animated parts: one shared mesh, one object per matrix.
    Only this collection is rebuilt. Returns {object name: triangles}. Objects get the grey
    material and no UVs; `uv=True` or `uv="swatch"`, `material` (for every object) and
    `materials` ({object name: material}) only when the user asked for textures or colour.
    """
    col = bpy.data.collections.get(collection_name)
    if col is None:
        col = bpy.data.collections.new(collection_name)
        bpy.context.scene.collection.children.link(col)
    for ob in list(col.objects):
        mesh = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if mesh and mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    mat, report, unique = material or grey_material(), {}, []
    materials = materials or {}

    def pieces_of(items):
        return [i if isinstance(i, Piece) else Piece.of(i) for i in items]

    assert not uv or uv == "swatch" or uv is True

    for name, items in groups.items():
        own = materials.get(name)
        mesh, tris = to_mesh(name, pieces_of(items), False if own else uv)
        mesh.materials.append(own or mat)
        ob = bpy.data.objects.new(name, mesh)
        col.objects.link(ob)
        unique.append(ob)
        report[name] = tris
    for base, (items, matrices) in (instances or {}).items():
        mesh, tris = to_mesh(base, pieces_of(items), uv)
        mesh.materials.append(mat)
        for i, m in enumerate(matrices, 1):
            ob = bpy.data.objects.new(f"{base}_{i:02d}", mesh)
            ob.matrix_world = m
            col.objects.link(ob)
            if i == 1:
                unique.append(ob)
            report[ob.name] = tris
    bake_weighted_normals(unique)
    bpy.context.view_layer.update()
    return report


def coplanar(objects, gap=0.012, min_area=0.004):
    """Find z-fighting before the user does: faces of different pieces that face the same way, lie
    within `gap` of the same plane, really overlap, and are not buried inside a solid.
    Returns [(object a, object b, where, gap, overlap area)], largest overlap first.
    """
    from collections import defaultdict
    from mathutils.bvhtree import BVHTree
    faces, verts, polys = [], [], []
    for ob in objects:
        if ob.type != "MESH":
            continue
        mesh, mw = ob.data, ob.matrix_world
        rot = mw.to_3x3()
        island = _islands(mesh)
        base = len(verts)
        verts.extend(mw @ v.co for v in mesh.vertices)
        for poly in mesh.polygons:
            polys.append([base + i for i in poly.vertices])
            n = (rot @ poly.normal).normalized()
            pts = [verts[base + i] for i in poly.vertices]
            faces.append((ob.name, island[poly.index], n, sum(p.dot(n) for p in pts) / len(pts), pts))
    if not faces:
        return []
    tree = BVHTree.FromPolygons(verts, polys)
    buckets = defaultdict(list)
    for f in faces:
        n = f[2]
        buckets[(round(n.x * 20), round(n.y * 20), round(n.z * 20), math.floor(f[3] / gap))].append(f)

    def clip(subject, clipper):                      # Sutherland-Hodgman, both convex, counter-clockwise in 2D
        out = subject
        for k in range(len(clipper)):
            a, b = clipper[k], clipper[(k + 1) % len(clipper)]
            side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])      # noqa: E731
            src, out = out, []
            for m in range(len(src)):
                p, q = src[m], src[(m + 1) % len(src)]
                sp, sq = side(p), side(q)
                if sp >= 0:
                    out.append(p)
                if (sp >= 0) != (sq >= 0):
                    t = sp / (sp - sq)
                    out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            if not out:
                break
        return out

    def area(poly):
        return 0.5 * sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1]
                         for k in range(len(poly)))

    found = {}
    for (nx, ny, nz, k), group in buckets.items():
        near = group + buckets.get((nx, ny, nz, k + 1), [])
        for i, a in enumerate(group):
            for b in near[i + 1:]:
                if (a[0], a[1]) == (b[0], b[1]) or a[2].dot(b[2]) < 0.999 or abs(a[3] - b[3]) > gap:
                    continue
                n = a[2]
                u = n.orthogonal().normalized()
                v = n.cross(u)
                pa, pb = [(p.dot(u), p.dot(v)) for p in a[4]], [(p.dot(u), p.dot(v)) for p in b[4]]
                if area(pa) < 0:
                    pa.reverse()
                if area(pb) < 0:
                    pb.reverse()
                over = clip(pa, pb)
                size = area(over) if len(over) > 2 else 0.0
                if size < 1e-5:
                    continue
                cu, cv = sum(p[0] for p in over) / len(over), sum(p[1] for p in over) / len(over)
                front = max(a[3], b[3])
                point = u * cu + v * cv + n * (front + 0.002)
                # Buried inside a closed solid? Along a ray, every solid the point is outside of is
                # entered and left (front face, back face); one it is inside is only left.
                inside, origin = 0, point
                for _ in range(64):
                    hit = tree.ray_cast(origin, n, 100.0)
                    if hit[0] is None:
                        break
                    inside += 1 if hit[1].dot(n) > 0 else -1
                    origin = hit[0] + n * 1e-4
                if inside > 0:
                    continue
                key = (a[0], a[1], b[0], b[1])
                entry = found.setdefault(key, [a[0], b[0], tuple(round(c, 2) for c in point), round(abs(a[3] - b[3]), 4), 0.0])
                entry[4] += size
    out = [tuple(e[:4]) + (round(e[4], 4),) for e in found.values() if e[4] >= min_area]
    return sorted(out, key=lambda e: -e[4])


def _islands(mesh):
    """Connected-piece id for every polygon of a mesh."""
    parent = list(range(len(mesh.vertices)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for e in mesh.edges:
        a, b = root(e.vertices[0]), root(e.vertices[1])
        if a != b:
            parent[a] = b
    return [root(p.vertices[0]) for p in mesh.polygons]


def audit(objects, approach="moulded-toy"):
    """Measure objects the way the references were measured and compare with the ranges for the
    approach the asset is built in (RANGES: "moulded-toy", "hard-surface", "part-built", "faceted").

    Returns (figures, [notes]). The figures find faults; they do not prove quality, and a figure
    outside its range is a question to answer, not a number to chase (hidden bevels to lower
    a raw-corner share, or stripping to raise it, both made assets worse). The default approach
    is the moulded-toy one, for the modules of the assets approved in it: pass yours.
    Run it on the collection before export; the same figures come from `bin/jamnova measure`.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import measure_models
    m = measure_models.measure(list(objects))
    figures = {
        "raw_hard": m["raw_hard"],
        "bevel_of_piece": m["bevel"]["of_piece_median"],
        "tertiary_share": round(m["tiers"][2] / m["islands"], 2),
        "flat_edges": m["edge_mix"]["flat"],
        "smooth": m["smooth"],
        "tris": m["tris"], "pieces": m["islands"], "tiers": m["tiers"], "strip_turn": m["bevel"]["turn_median"],
    }
    warnings = []
    for key, spec in RANGES[approach].items():
        lo, hi, what = spec[:3]
        if lo <= figures[key] <= hi:
            continue
        ask = (spec[3] if figures[key] < lo else spec[4]) if len(spec) > 3 else ""
        label = "references" if approach == "moulded-toy" else f"{approach} sits at"
        warnings.append(f"{key} = {figures[key]} ({label} {lo}-{hi}): {what}" + (f". Ask: {ask}" if ask else ""))
    return figures, warnings


# --------------------------------------------------------------------------- self-test (no files written)
def _selftest():
    made = []

    def check(name, bm):
        vol = bm.calc_volume(signed=True)
        open_edges = sum(1 for e in bm.edges if not e.is_manifold)
        assert vol > 0 and open_edges == 0, (name, vol, open_edges)
        made.append(Piece.of(bm))

    box = rrect(0, 0, 1.0, 0.6, 0.05, segs=1)
    check("block", block(UP, rect(0, 0, 1.0, 0.6), 0.0, 0.5))
    check("tapered block", block(UP, rect(2, 0, 1.0, 0.6), 0.0, 0.5, taper=0.8))
    check("loft", chamfer(loft(UP, [(box, 0.0), (scaled(box, 1.15), 0.3), (scaled(box, 0.9, shift=(0.05, 0)), 0.6)])))
    check("lathe", chamfer(lathe(UP, 0, 2, [(0.30, 0.0), (0.30, 0.10), (0.20, 0.16), (0.20, 0.60), (0.28, 0.75), (0.28, 0.85)])))
    check("lathe to a point", lathe(UP, 2, 2, [(0.0, 0.0), (0.3, 0.2), (0.3, 0.5), (0.0, 0.7)]))
    check("collar", collar(UP, 0, 2, 0.20, 0.40, 0.08, 0.04))
    check("stud", stud(UP, 0.3, 0.1, 0.06, 0.5))
    check("ring", chamfer(ring(UP, ngon(4, 0, 0.4), ngon(4, 0, 0.3), 0.0, 0.15)))
    check("slab", slab(UP, rrect(4, 2, 1, 0.6, 0.1), 0, 0.3, front=0.06, back=0.03))
    check("cut", cut(prism(UP, rect(6, 0, 1, 1), 0, 0.3), prism(UP, ngon(6, 0, 0.25), 0.1, 0.5)))
    # the helpers added with the hard-surface benchmark
    check("edge, machined", edge(prism(UP, rect(8, 0, 1, 1), 0, 0.3), "machined", 3.0, at(UP, 0.3)))
    assert len(edge(prism(UP, rect(8, 0, 1, 1), 0, 0.3), "cut", 3.0).faces) == 6, "a cut edge stays raw"
    check("ring: square frame, round opening", ring(UP, cut_ngon(0.37, 0.37 * (1 - math.tan(math.radians(30))), 24), ngon(0, 0, 0.31, 24), 0, 0.12))
    cutter, seated = seat(UP, cutrect(8, 2, 0.6, 0.4, 0.05), 0.3)
    check("seat: host", cut(prism(UP, rect(8, 2, 1, 1), 0, 0.3), cutter))
    check("seat: plate", seated)
    check("sunk", to_bm([sunk(UP, rect(10, 0, 0.6, 0.8), 0.0, 0.08, [slanted(10, y, 0.2, 0.08) for y in (-0.2, 0.0, 0.2)])]))
    check("shadow gap", shadow_gap(UP, rect(10, 2, 1, 1), 0.3, 0.34))
    check("bar handle", bar_handle(Frame((0, 0, 0), (0, -1, 0)), 0.0, 1.5, 0.0, 0.21, 0.07, 0.13, -0.06, 0.06))
    check("rotor", rotor())
    check("spoke", prism(UP, spoke(12, 0, 0.6, 0.05, 0.3, 0.05), 0, 0.03))
    # C108: from the outline's miss at play distance (before: 24, 12, 12, 8, 6; no build called it)
    assert (sides(0.21, "hero"), sides(0.065), sides(0.04), sides(0.02), sides(0.03, "fastener")) == (12, 8, 8, 6, 6)
    assert sides(0.53, "hero") == 18 and sides(0.53, "hero", seen=120) > 18
    scaled_n = Vector((0, 0, 1.5))                # what a piece placed at 2/3 scale hands over
    assert tone((0, 3), 0, 3)(Vector((0, 0, 3)), scaled_n, None) == tone((0, 3), 0, 3)(Vector((0, 0, 3)), Vector((0, 0, 1)), None)
    assert abs(tone((2, 1), 0.0, 2.0, 0.3, 0.5, top=0.0)(Vector((0, 0, 1)), Vector((1, 0, 0)), None)[1] - cell_uv((2, 1), 0.4)[1]) < 1e-9
    report = build_objects("_jn_selftest", {"Body": made[:6], "Trim": made[6:]})
    col = bpy.data.collections["_jn_selftest"]
    figures, warnings = audit(col.objects)
    for approach in RANGES:
        audit(col.objects, approach)
    table, near = values(col.objects)
    assert all(abs(v - GREY) < 0.01 for v, _ in table.values()) and len(near) == 1, (table, near)
    assert all(o.data.has_custom_normals for o in col.objects)
    assert not any(o.data.uv_layers for o in col.objects), "UVs must be opt-in"
    low = Piece.of(block(UP, rect(0, 0, 1, 1), 0.0, 1.0), swatch=(6, 2))
    high = Piece.of(block(UP, rect(0, 0, 0.5, 0.5), 0.9, 2.0), swatch=(2, 3))
    mesh, _ = to_mesh("_jn_probe", [low, high], uv="swatch")
    uvs = [d.uv for d in mesh.uv_layers[0].data]
    in_cell = lambda uv, c: c[0] / 8 < uv.x < (c[0] + 1) / 8 and c[1] / 4 < uv.y < (c[1] + 1) / 4
    assert all(in_cell(uv, (6, 2)) or in_cell(uv, (2, 3)) for uv in uvs)
    by_height = sorted(((mesh.vertices[l.vertex_index].co.z, uvs[l.index].y) for l in mesh.loops if in_cell(uvs[l.index], (6, 2))))
    assert by_height[-1][1] > by_height[0][1]
    bpy.data.meshes.remove(mesh)
    print("[jamnova_kit] self-test ok:", report, figures)
    for w in warnings:
        print("  note:", w)


if __name__ == "__main__" and "--selftest" in sys.argv:
    _selftest()
