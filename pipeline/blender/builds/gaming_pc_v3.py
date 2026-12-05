"""Procedural stylised gaming PC for Roblox (JamNova) — version 3, a refinement of version 2.

Run inside Blender:
    exec(compile(open("<JamNova>/pipeline/blender/builds/gaming_pc.py").read(), "gaming_pc.py", "exec"))

What version 3 keeps: the 3 x 2 x 3 stud tower, the footprint with the 45-degree screen corner,
the sandwich silhouette (cap and base overhanging a glass body), the layout of the parts.

What it changes (the user's refinement brief, 2026-12-04):
- Much larger, rounded bevels everywhere: rounded plan corners, multi-segment rim bevels,
  smooth shading with face-weighted normals so flat faces stay flat and edges read as round.
- Cap and base about 25 % thinner; four chunky rounded feet instead of the plinth.
- Layered exterior panels, a raised window frame, one continuous inset strip per window.
- Roof fans sit in wells, below the roof surface. One fan (housing, decorative ring, rotor
  with hub and curved blades) is modelled once and placed nine times.
- Interior: long layered graphics card, four RAM sticks with strips, CPU block with two curved
  tubes, three large heatsinks, PSU shroud. The display is a plain recessed screen in a
  rounded frame.

Technical rules (confirmed by the user for this asset; see art/ART_STYLE.md):
- Everything neutral grey: one material, no colour, texture, emission or transparency.
- Every cylinder has exactly 10 radial sides.
- Static geometry is joined by intended Roblox colour/material; glass, glow parts, the screen
  and the nine rotors (animated) stay separate objects. Rotors share one mesh.
- Units are studs. Every piece is a closed shell facing outwards (Roblox culls back faces).

Version 2 is kept as gaming_pc_v2.py.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

SLUG = "gaming-pc"
COLLECTION = "JamNova_gaming-pc"
SIDES = 10                    # radial sides of every cylinder
SHARP = math.radians(40)      # edges steeper than this stay sharp; 10-gon sides (36 deg) shade round
GREY = 0.5                    # sRGB value of the single neutral material

# --------------------------------------------------------------------------- dimensions
X0, X1, Y0, Y1 = -1.5, 1.5, -1.0, 1.0
CHAMFER = 0.75
FOOT = [(X0, Y0), (X1 - CHAMFER, Y0), (X1, Y0 + CHAMFER), (X1, Y1), (X0, Y1)]   # counter-clockwise
R_OUT = 0.24                  # plan corner radius of cap and base (v2: a 0.12 chamfer)
BODY_INSET = 0.08             # the glass body sits this far inside cap and base
WALL = 0.18
LINER = 0.015
Z_FOOT = 0.24                 # feet run up inside the base; 0.15 shows below it
Z_BASE0, Z_BASE1 = 0.15, 0.50         # base 0.35 thick (v2: 0.46)
Z_CAP0, Z_CAP1, Z_TOP = 2.715, 2.95, 3.0   # cap 0.285 thick with its roof panel (v2: 0.38)
ZC = (Z_BASE1 + Z_CAP0) / 2           # centre height of the glass zone
FACE_Y = -Y0 - BODY_INSET             # depth of the body's -Y face (0.92)
FACE_X = X1 - BODY_INSET              # depth of the body's +X face (1.42)

SIDE_WIN = (-0.34, 1.72, 1.895)       # centre, width, height of the opening in the -Y face
FRONT_WIN = (0.35, 0.72, 1.895)       # the same for the +X face (centre is a Y coordinate)
WIN_R = 0.12

FAN_R = 0.34                          # outer radius of the fan housing
Z_WELL = 2.81                         # floor of the roof wells: fans end 0.025 below the roof
ROOF_FANS = (-0.84, -0.08, 0.68)      # X of the three roof fans (Y = 0)
FRONT_FAN_SCALE = 0.80                # so each fan shows whole inside the window strip
FRONT_FANS = (ZC - 0.60, ZC, ZC + 0.60)  # Z of the three front fans
GPU_FANS = (-0.72, 0.0)               # X of the two fans on the graphics card
GPU_FAN_Z = 1.28
GPU_FAN_SCALE = 0.72


# --------------------------------------------------------------------------- 2D outlines
def inset(poly, d):
    """Offset a counter-clockwise convex polygon inwards by d."""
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
    """Round the corners of a counter-clockwise convex polygon (segs chords per 90 degrees)."""
    out = []
    n = len(poly)
    for i in range(n):
        p = Vector(poly[i])
        d1 = (Vector(poly[i - 1]) - p).normalized()
        d2 = (Vector(poly[(i + 1) % n]) - p).normalized()
        theta = d1.angle(d2)
        turn = math.pi - theta
        c = p + (d1 + d2).normalized() * (r / math.sin(theta / 2))
        start = p + d1 * (r / math.tan(theta / 2))
        a0 = math.atan2(start.y - c.y, start.x - c.x)
        steps = max(1, round(segs * turn / (math.pi / 2)))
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


BODY = inset(FOOT, BODY_INSET)
UP = Frame((0, 0, 0), (0, 0, 1), up=(0, 1, 0))     # p(x, y, z)
FA = Frame((0, 0, 0), (0, -1, 0))                  # the window side:  p(x, z, depth towards -Y)
FX = Frame((0, 0, 0), (1, 0, 0))                   # the fan front:    p(y, z, depth towards +X)
FK = Frame((0, 0, 0), (-1, 0, 0))                  # the back:         p(-y, z, depth towards -X)
FF = Frame((0, 0, 0), (0, 1, 0))                   # the far side:     p(-x, z, depth towards +Y)
FS = Frame(((BODY[1][0] + BODY[2][0]) / 2, (BODY[1][1] + BODY[2][1]) / 2, 0), (1, -1, 0))   # screen face
FIO = Frame(((FOOT[1][0] + FOOT[2][0]) / 2, (FOOT[1][1] + FOOT[2][1]) / 2, 0), (1, -1, 0))  # base, same corner


# --------------------------------------------------------------------------- solids
class Piece:
    """Plain vertex and face lists, so pieces can be moved, copied and merged cheaply."""

    def __init__(self, verts, faces):
        self.verts, self.faces = verts, faces

    @classmethod
    def of(cls, bm):
        bm.verts.index_update()
        piece = cls([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        return piece

    def placed(self, matrix):
        return Piece([matrix @ v for v in self.verts], self.faces)


def to_bm(pieces):
    bm = bmesh.new()
    for piece in pieces:
        vs = [bm.verts.new(v) for v in piece.verts]
        for f in piece.faces:
            bm.faces.new([vs[i] for i in f])
    return bm


def solid(bm):
    """Make closed shells face outwards whatever order their faces were built in."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return bm


def prism(fr, outline, d0, d1):
    bm = bmesh.new()
    a = [bm.verts.new(fr.p(x, y, d0)) for x, y in outline]
    b = [bm.verts.new(fr.p(x, y, d1)) for x, y in outline]
    bm.faces.new(a)
    bm.faces.new(b)
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    return solid(bm)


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
    """Round the hard edges (optionally only those passing `where`)."""
    bm.normal_update()
    edges = [e for e in bm.edges
             if e.is_manifold and e.calc_face_angle(0.0) > SHARP and (where is None or where(e))]
    if edges:
        bmesh.ops.bevel(bm, geom=edges, offset=width, offset_type="OFFSET", segments=segs,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
    return bm


def slab(fr, outline, d0, d1, front=0.0, back=0.0, segs=2):
    """A prism with its front and / or back rim rounded: the workhorse for plates and blocks."""
    bm = prism(fr, outline, d0, d1)
    if front:
        bevel(bm, front, segs, at(fr, d1))
    if back:
        bevel(bm, back, segs, at(fr, d0))
    return bm


def _enum(struct, prop, want):
    ids = [i.identifier for i in struct.bl_rna.properties[prop].enum_items]
    return want if want in ids else ids[0]


def cut(bm, cutter):
    """Boolean difference of closed solids (used for the fan wells and the window openings)."""
    def temp(source, name):
        mesh = bpy.data.meshes.new(name)
        source.to_mesh(mesh)
        source.free()
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(ob)
        return ob

    target, tool = temp(bm, "_jn_target"), temp(cutter, "_jn_cutter")
    mod = target.modifiers.new("cut", "BOOLEAN")
    mod.operation = _enum(bpy.types.BooleanModifier, "operation", "DIFFERENCE")
    mod.solver = _enum(bpy.types.BooleanModifier, "solver", "EXACT")
    mod.object = tool
    bpy.context.view_layer.update()
    out = bmesh.new()
    out.from_object(target, bpy.context.evaluated_depsgraph_get())
    # The boolean leaves stray vertices along straight edges and splits flat faces; a later bevel
    # turns those into zero-area slivers. Dissolve anything flatter than half a degree.
    bmesh.ops.dissolve_limit(out, angle_limit=math.radians(0.5), verts=out.verts[:], edges=out.edges[:])
    for ob in (target, tool):
        mesh = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(mesh)
    return out


def tube(path, r, y):
    """A 10-sided tube swept along a path of (point, tangent) pairs in the X-Z plane at depth y."""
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


def placement(pos, normal, scale=1.0):
    """Matrix that stands a part modelled along +Z at pos, facing normal."""
    rot = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
    return Matrix.Translation(Vector(pos)) @ rot.to_matrix().to_4x4() @ Matrix.Scale(scale, 4)


# --------------------------------------------------------------------------- the fan (modelled once)
def fan_housing():
    bm = ring(UP, ngon(0, 0, FAN_R), ngon(0, 0, 0.262), 0.0, 0.13)
    bevel(bm, 0.03, 2, lambda e: all(abs(v.co.z - 0.13) < 1e-4 and v.co.xy.length > 0.3 for v in e.verts))
    return Piece.of(bm)


def fan_ring():
    bm = ring(UP, ngon(0, 0, 0.33), ngon(0, 0, 0.272), 0.10, 0.165)
    bevel(bm, 0.018, 1, at(UP, 0.165))
    return Piece.of(bm)


def fan_rotor():
    """Hub plus five curved, pitched blades covering about half the disc."""
    r0, r1, sweep, zc, thick, pitch = 0.07, 0.245, 0.85, 0.065, 0.026, 0.02
    sections = ((0.0, 0.028), (0.34, 0.052), (0.68, 0.058), (1.0, 0.040))    # (along the blade, half chord)
    bm = bmesh.new()
    for blade in range(5):
        base = 2 * math.pi * blade / 5
        rows = []
        for t, half in sections:
            r = r0 + (r1 - r0) * t
            mid = base - sweep * t * t
            row = []
            for side in (1, -1):                       # leading edge (raised), trailing edge (lowered)
                a = mid + side * half / r
                for up in (1, -1):
                    row.append(bm.verts.new((r * math.cos(a), r * math.sin(a),
                                             zc + side * pitch + up * thick / 2)))
            rows.append(row)                           # leading top, leading bottom, trailing top, trailing bottom
        for a, c in zip(rows, rows[1:]):
            bm.faces.new((a[0], a[2], c[2], c[0]))
            bm.faces.new((a[1], c[1], c[3], a[3]))
            bm.faces.new((a[0], c[0], c[1], a[1]))
            bm.faces.new((a[2], a[3], c[3], c[2]))
        bm.faces.new((rows[0][0], rows[0][1], rows[0][3], rows[0][2]))
        bm.faces.new((rows[-1][0], rows[-1][2], rows[-1][3], rows[-1][1]))
    solid(bm)
    hub = slab(UP, ngon(0, 0, 0.095), 0.008, 0.125, front=0.03)
    return [Piece.of(bm), Piece.of(hub)]


# --------------------------------------------------------------------------- the model
def roof_wells():
    return to_bm([Piece.of(prism(UP, ngon(x, 0.0, FAN_R + 0.005), Z_WELL, Z_TOP + 0.2)) for x in ROOF_FANS])


def gpu_wells():
    return to_bm([Piece.of(prism(FA, ngon(x, GPU_FAN_Z, FAN_R * GPU_FAN_SCALE + 0.005), 0.23, 0.6)) for x in GPU_FANS])


def window_holes():
    (sx, sw, sh), (fy, fw, fh) = SIDE_WIN, FRONT_WIN
    return to_bm([Piece.of(prism(FA, rrect(sx, ZC, sw, sh, WIN_R), 0.5, 1.2)),
                  Piece.of(prism(FX, rrect(fy, ZC, fw, fh, WIN_R), 1.0, 1.7))])


def window_frame(fr, win, face):
    """Raised frame: 0.055 proud of the body, lipping 0.015 over the opening."""
    cx, w, h = win
    bm = ring(fr, rrect(cx, ZC, w + 0.26, h + 0.26, 0.20), rrect(cx, ZC, w - 0.03, h - 0.03, WIN_R - 0.015),
              face - 0.04, face + 0.055)
    return bevel(bm, 0.035, 2, at(fr, face + 0.055))


def window_strip(fr, win, face):
    """One continuous strip lining the opening, set back behind the frame and in front of the glass."""
    cx, w, h = win
    return ring(fr, rrect(cx, ZC, w + 0.04, h + 0.04, WIN_R + 0.02), rrect(cx, ZC, w - 0.20, h - 0.20, 0.03),
                face - 0.09, face - 0.02)


def window_glass(fr, win, face):
    cx, w, h = win
    return prism(fr, rect(cx, ZC, w + 0.06, h + 0.06), face - 0.12, face - 0.09)


def heatsink(cx, cz, w, h, ridges, vertical):
    """A rounded block on the motherboard with a few fat ridges."""
    out = [slab(FA, rrect(cx, cz, w, h, 0.06, segs=2), -0.67, -0.52, front=0.04)]
    span = (w if vertical else h) - 0.08
    step = span / ridges
    for i in range(ridges):
        o = -span / 2 + step * (i + 0.5)
        size = (step * 0.62, h - 0.07) if vertical else (w - 0.07, step * 0.62)
        centre = (cx + o, cz) if vertical else (cx, cz + o)
        out.append(slab(FA, rrect(centre[0], centre[1], size[0], size[1], min(size) * 0.3, segs=1),
                        -0.53, -0.44, front=0.03, segs=1))
    return out


def make_parts():
    """Returns ({object name: [pieces]}, rotor pieces, [rotor matrices])."""
    groups = {}

    def add(name, *items):
        for item in items:
            groups.setdefault(name, []).append(item if isinstance(item, Piece) else Piece.of(item))

    outline = round_poly(FOOT, R_OUT)

    # ---- Case: base, cap with recessed fan wells, raised roof panel
    base = prism(UP, outline, Z_BASE0, Z_BASE1)
    bevel(base, 0.11, 3, at(UP, Z_BASE0))
    bevel(base, 0.07, 2, at(UP, Z_BASE1))
    add("Case", base)

    cap = prism(UP, outline, Z_CAP0, Z_CAP1)
    bevel(cap, 0.14, 3, at(UP, Z_CAP1))
    bevel(cap, 0.06, 2, at(UP, Z_CAP0))
    add("Case", cut(cap, roof_wells()))
    panel = slab(UP, round_poly(inset(FOOT, 0.24), 0.14), Z_CAP1 - 0.02, Z_TOP, front=0.03)
    panel = cut(panel, roof_wells())
    add("Case", bevel(panel, 0.025, 2, on_circles(UP, Z_TOP, [(x, 0.0) for x in ROOF_FANS], FAN_R + 0.005)))

    # ---- Case: the body shell (rounded plan corners) with the two window openings
    shell = ring(UP, round_poly(BODY, R_OUT - BODY_INSET), round_poly(inset(BODY, WALL), 0.02),
                 Z_BASE1 - 0.06, Z_CAP0 + 0.06)
    add("Case", cut(shell, window_holes()))
    liner = ring(UP, round_poly(inset(BODY, WALL), 0.02), round_poly(inset(BODY, WALL + LINER), 0.02),
                 Z_BASE1, Z_CAP0)
    add("Case_Dark", cut(liner, window_holes()))
    floor = inset(BODY, WALL + 0.005)
    add("Case_Dark", prism(UP, floor, Z_BASE1 - 0.01, Z_BASE1 + 0.015), prism(UP, floor, Z_CAP0 - 0.015, Z_CAP0 + 0.01))

    # ---- windows: raised frame, continuous inset strip, glass
    for fr, win, face in ((FA, SIDE_WIN, FACE_Y), (FX, FRONT_WIN, FACE_X)):
        add("Case", window_frame(fr, win, face))
        add("Window_Strip", window_strip(fr, win, face))
        add("Glass", window_glass(fr, win, face))

    # ---- screen: rounded frame on the 45-degree face, plain recessed screen inside it
    frame = ring(FS, rrect(0, ZC, 0.84, 2.155, 0.20), rrect(0, ZC, 0.60, 1.915, 0.105), -0.04, 0.065)
    add("Case", bevel(frame, 0.035, 2, at(FS, 0.065)))
    add("Screen", prism(FS, rrect(0, ZC, 0.64, 1.955, 0.11), -0.02, 0.012))

    # ---- layered exterior panels: far side (+Y) and back (-X)
    add("Case", slab(FF, rrect(0, ZC, 2.36, 2.155, 0.20), 0.88, 0.96, front=0.03))
    add("Case", slab(FF, rrect(0.30, 1.25, 1.50, 0.90, 0.14), 0.94, 0.995, front=0.03))
    add("Case", slab(FK, rrect(0, ZC, 1.50, 2.155, 0.20), 1.38, 1.46, front=0.03))
    vent = ring(FK, ngon(0.20, 2.12, 0.33), ngon(0.20, 2.12, 0.21), 1.44, 1.495)
    add("Case", bevel(vent, 0.02, 1, at(FK, 1.495)))
    add("Case", slab(FK, ngon(0.20, 2.12, 0.11), 1.44, 1.495, front=0.02, segs=1))
    add("Case", slab(FK, rrect(-0.42, 2.12, 0.36, 0.66, 0.08), 1.44, 1.495, front=0.025))
    add("Case", slab(FK, rrect(0.0, 1.00, 1.10, 0.56, 0.12), 1.44, 1.495, front=0.025))

    # ---- front I/O on the base's angled face
    add("Case", slab(FIO, rrect(0, 0.335, 0.74, 0.17, 0.06), -0.03, 0.03, front=0.02))
    add("Case_Dark", *[prism(FIO, rrect(x, 0.335, 0.15, 0.08, 0.03), 0.02, 0.042) for x in (-0.22, -0.03)])
    add("Power_Button", slab(FIO, ngon(0.22, 0.335, 0.06), 0.02, 0.06, front=0.02, segs=1))

    # ---- four chunky rounded feet (one modelled, three copies), tucked under the base's rounded rim
    foot = Piece.of(slab(UP, ngon(0, 0, 0.30), 0.0, Z_FOOT, back=0.07, segs=3))
    for x, y in ((-1.14, -0.64), (-1.14, 0.64), (1.14, 0.64), (0.86, -0.38)):
        add("Feet", foot.placed(Matrix.Translation((x, y, 0))))

    # ---- fans: one asset, nine places
    housing, deco, rotor = fan_housing(), fan_ring(), fan_rotor()
    fans = [((x, 0.0, Z_WELL), (0, 0, 1), 1.0) for x in ROOF_FANS]
    fans += [((1.16, 0.35, z), (1, 0, 0), FRONT_FAN_SCALE) for z in FRONT_FANS]
    fans += [((-1.225, -0.20, 2.12), (1, 0, 0), 1.0)]
    fans += [(FA.p(x, GPU_FAN_Z, 0.23), (0, -1, 0), GPU_FAN_SCALE) for x in GPU_FANS]
    matrices = [placement(*fan) for fan in fans]
    for m in matrices:
        add("Fan_Housings", housing.placed(m))
        add("Fan_Rings", deco.placed(m))
    # mount plate behind the front fans
    add("Case_Dark", slab(FX, rrect(0.35, ZC, 0.76, 2.15, 0.08), 1.06, 1.16, front=0.03, back=0.04))

    # Everything inside is laid out for what the side window shows: X from -1.10 to 0.42 and Z up to 2.45
    # when seen square on. The corner behind the screen is cut off by the 45-degree wall.

    # ---- PSU shroud along the floor (its plan follows the angled wall)
    shroud = round_poly([(-1.22, -0.70), (0.62, -0.70), (1.04, -0.28), (1.04, 0.72), (-1.22, 0.72)], 0.08)
    add("PSU_Shroud", slab(UP, shroud, Z_BASE1 + 0.005, 0.94, front=0.07))

    # ---- motherboard, CPU block with a round pump cap and two fittings
    add("Motherboard", slab(FA, rrect(-0.10, 1.79, 2.20, 1.72, 0.08), -0.725, -0.66, front=0.03))
    add("CPU_Block", slab(FA, rrect(-0.62, 2.00, 0.48, 0.48, 0.10), -0.67, -0.44, front=0.06))
    add("CPU_Block", slab(FA, ngon(-0.62, 2.00, 0.20), -0.46, -0.37, front=0.03))
    k = 0.5523                                            # Bezier handle length for a quarter ellipse
    for z0, x1 in ((2.09, -0.12), (1.91, 0.14)):          # two tubes sweeping from the pump up to the roof
        x0, z1 = -0.62, 2.72
        add("CPU_Block", slab(FA, ngon(x0, z0, 0.09), -0.40, -0.25, front=0.02, segs=1))
        path = bezier((x0, z0), (x0 + k * (x1 - x0), z0), (x1, z1 - k * (z1 - z0)), (x1, z1), 10)
        add("Tubes", tube(path, 0.07, 0.33))
        add("Tubes", slab(UP, ngon(x1, 0.33, 0.105), 2.63, 2.70, back=0.02, segs=1))

    # ---- four RAM sticks with separate strips (one modelled, three copies)
    stick = Piece.of(slab(FA, rrect(0, 2.00, 0.11, 0.52, 0.03, segs=1), -0.67, -0.50, front=0.03))
    strip = Piece.of(prism(FA, rect(0, 2.00, 0.065, 0.42), -0.51, -0.465))
    for x in (-0.04, 0.095, 0.23, 0.365):
        add("RAM", stick.placed(Matrix.Translation((x, 0, 0))))
        add("RAM_Strips", strip.placed(Matrix.Translation((x, 0, 0))))

    # ---- three large heatsinks: beside the CPU, above it, and the chipset
    add("Heatsinks", *heatsink(-1.02, 2.15, 0.24, 0.86, 5, vertical=False))
    add("Heatsinks", *heatsink(-0.62, 2.47, 0.58, 0.28, 3, vertical=True))
    add("Heatsinks", *heatsink(0.73, 1.33, 0.46, 0.46, 2, vertical=True))

    # ---- graphics card: about two-thirds of the interior, layered, fans recessed in the cover
    body = slab(FA, rrect(-0.36, 1.27, 1.56, 0.70, 0.10), -0.14, 0.30, front=0.07, back=0.04)
    add("GPU", cut(body, gpu_wells()))
    cover = slab(FA, rrect(-0.36, 1.28, 1.40, 0.60, 0.12), 0.26, 0.37, front=0.04)
    add("GPU", cut(cover, gpu_wells()))
    add("GPU", slab(FA, rrect(-0.36, 1.63, 1.62, 0.14, 0.05), -0.17, 0.34, front=0.035, back=0.035))
    add("GPU_Accent", prism(FA, rrect(-0.36, 1.63, 1.30, 0.075, 0.03, segs=1), 0.32, 0.36))

    return groups, rotor, matrices


# --------------------------------------------------------------------------- scene
def box_uv(bm, scale=0.25):
    """Plain box-mapped UVs (4 studs per tile) so the parts are texture-ready."""
    layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        axis = max(range(3), key=lambda i: abs(f.normal[i]))
        i, j = ((1, 2), (0, 2), (0, 1))[axis]
        for loop in f.loops:
            loop[layer].uv = (loop.vert.co[i] * scale, loop.vert.co[j] * scale)


def grey_material():
    """The one material: neutral grey, opaque, back faces hidden as they are in Roblox."""
    mat = bpy.data.materials.get("JamNova_Grey") or bpy.data.materials.new("JamNova_Grey")
    try:
        mat.use_nodes = True
    except Exception:
        pass
    linear = GREY ** 2.2
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    values = {"Base Color": (linear, linear, linear, 1.0), "Roughness": 0.7, "Metallic": 0.0, "Alpha": 1.0}
    for sock in bsdf.inputs:
        if sock.identifier in values:
            sock.default_value = values[sock.identifier]
    mat.diffuse_color = (linear, linear, linear, 1.0)
    mat.use_backface_culling = True
    return mat


def to_mesh(name, pieces):
    """Merge pieces into one mesh: UVs, smooth faces, hard edges marked sharp."""
    bm = to_bm(pieces)
    bm.normal_update()
    box_uv(bm)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (e.is_manifold and e.calc_face_angle(0.0) > SHARP)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    bm.free()
    return mesh, tris


def bake_weighted_normals(objects):
    """Face-area weighted normals, baked into the mesh: flat faces stay flat, bevels carry the curve."""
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


def build():
    scene = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION)
    if col is None:
        col = bpy.data.collections.new(COLLECTION)
        scene.collection.children.link(col)
    for ob in list(col.objects):                      # rebuild only what this script made
        mesh = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if mesh and mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    groups, rotor, matrices = make_parts()
    mat = grey_material()
    report, unique = {}, []
    for name, pieces in groups.items():
        mesh, tris = to_mesh(name, pieces)
        mesh.materials.append(mat)
        ob = bpy.data.objects.new(name, mesh)
        col.objects.link(ob)
        unique.append(ob)
        report[name] = tris
    rotor_mesh, rotor_tris = to_mesh("Fan_Rotor", rotor)
    rotor_mesh.materials.append(mat)
    for i, m in enumerate(matrices, 1):               # animated parts: separate objects, one shared mesh
        ob = bpy.data.objects.new(f"Fan_Rotor_{i:02d}", rotor_mesh)
        ob.matrix_world = m
        col.objects.link(ob)
        if i == 1:
            unique.append(ob)
        report[ob.name] = rotor_tris
    bake_weighted_normals(unique)
    col.objects["Glass"].display_type = "WIRE"        # grey like everything else, so drawn as wire to show the interior
    for old in ("Case", "CaseDark", "Internals", "Metal", "White", "Glass", "GlowGreen", "GlowBlue", "Screen", "ScreenUI"):
        stale = bpy.data.materials.get(old)           # version 2's palette
        if stale and stale.users == 0:
            bpy.data.materials.remove(stale)
    bpy.context.view_layer.update()   # otherwise view_layer.objects still lists the removed objects as None
    return report


if __name__ == "__main__" or True:
    result = build()
    print("parts:", result)
    print("total triangles:", sum(result.values()))
