"""Tier 9, the cyber desk (after the ninth desk of the earlier collection).

Not furniture: technology, and heavy. Three thick plates of deep navy metal over a spine: a centre
plate with a scooped front, and two wings swept forward round the seat, parted from it by rails of
light. Each plate has a bevelled top, an upright band with the light lines let into it, a lip, a
deep chamfer below and a keel hanging under it. Under the centre stands the reactor, the first
thing seen below the desk: a white-hot column inside containment rings and three armoured blades,
hoops of light level between the rings, on a wide stepped pad, crowned where the spine plugs in.
Each wing tip stands on a pylon: an emitter housing under the wing and another on a floor pad,
joined by three struts, the beam showing between them. In order of importance: the holograms (a
wide curved pane over a projector rail, a band above it, an upright pane on each wing: glass,
framed in light, their interfaces painted as light, a ring and a core of real light in the wide
one); the reactor and the pylons; then the light lines, the instruments let into the wings, the lit
keyboard and mouse, a drone on a thread over one wing and a globe of rings over the other.

Cold plasma: cyan leads (NeonA) and its hot cores are near white (NeonB); violet is a rare painted
mark. The panes leave as glass (`G_Glass*`): each is a thin closed slab in two parts (near face and
edge; far face), so that it is seen from both sides and its far side costs little texture. The
equipment is `G_...`; so are the reactor's and the pylons' metal, which are painted with the
equipment because the furniture's texture was the starved one.
"""
import math

import bmesh
import numpy as np
from mathutils import Vector

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import FA, FK, FX, TOP, UP, Frame, box, ccw, chamfer, cutrect, kit, lathe, ngon, prism, rect, ring

N = 9
GLOW, HOT, HULL, PLATE, HOLO, MAT, KEY, VIO = (D.X[i] for i in range(8))
NEON = {"A": (40, 225, 255), "B": (215, 248, 255)}               # the colours of its Neon meshes in Roblox: cyan, and its white-hot cores
GLASS = 0.3                                                       # the panes' Transparency in Roblox
FLOATING_BARE = 4                                                 # without the panes, the frames, clips, threads and dial of light that hang on them touch nothing
WEIGHTS = {"G_Glass_F*": 1.2, "G_Glass_B*": 0.4, "G_Keys": 1.5, "G_Lit_Console": 1.4, "G_Lit_Gauge": 1.4, "G_Mat": 0.8, "G_Bracket": 0.7,
           "*Belly": 0.55, "*Keel": 0.45, "Spine*": 0.5, "G_Core*": 0.65, "G_Pad*": 0.4, "G_Pylon*": 0.55, "Vent*": 1.3,
           "Neon?_Edge": 1.0, "Neon?_Trace": 1.0, "Neon?_Thread": 0.8, "Neon?_Frame": 0.8, "NeonB_Beam": 0.7, "Neon?_Globe": 0.6,     # thin lights: enough texels to stay lit in a preview
           "NeonA_Winglet": 0.7, "NeonA_Proj": 0.7, "NeonB_Rail": 0.7, "NeonA_Hoop": 0.6}

CENTRE = [(-3.2, -1.5), (-2.6, -1.95), (-1.5, -1.95), (-1.2, -1.65), (1.2, -1.65), (1.5, -1.95), (2.6, -1.95), (3.2, -1.5), (3.2, 1.2), (2.6, 1.75), (-2.6, 1.75), (-3.2, 1.2)]
WING = [(3.45, -1.5), (3.95, -2.0), (6.1, -2.45), (6.8, -1.9), (6.8, -0.7), (5.6, 0.95), (4.6, 1.75), (4.0, 1.75), (3.45, 1.2)]      # the right wing
KEEL_C = [(-2.5, -1.05), (2.5, -1.05), (2.9, -0.6), (2.9, 0.9), (2.4, 1.4), (-2.4, 1.4), (-2.9, 0.9), (-2.9, -0.6)]               # the keels under them
KEEL_W = [(3.9, -1.45), (4.2, -1.7), (6.0, -2.05), (6.45, -1.7), (6.45, -0.8), (5.4, 0.65), (4.5, 1.35), (4.1, 1.35), (3.9, 1.0)]
CORE = (0.0, 0.25)                                               # the reactor's axis; the spine runs into its crown
SPINE = [(-0.25, 1.96), (-0.02, 1.68), (0.52, 1.68), (0.75, 1.96), (0.52, 2.24), (-0.02, 2.24)]                                    # its section (y, z)
TIP = (5.6, -1.05)                                               # where a wing's pylon stands
MAIN = dict(x=0.0, y=1.22, w=6.2, h=2.4, lift=0.42, bend=40.0, n=5)
SIDE = dict(x=4.45, y=0.60, yaw=32.0, w=1.7, h=2.6, lift=0.46)


def edge(a, b):
    """The drawing plane that looks out of the edge a to b of an outline drawn counter-clockwise:
    its frame, the depth of the edge's face in it, and where the edge's middle lies across it."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    k = math.hypot(dx, dy)
    n = (dy / k, -dx / k)
    fr = Frame((0, 0, 0), (n[0], n[1], 0.0))
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return fr, a[0] * n[0] + a[1] * n[1], mid[0] * fr.r.x + mid[1] * fr.r.y, k


def sheets(c, tag, fr, outline, t=0.012):
    """A pane of light, a thin closed slab in two parts so that its far side costs little texture: the near face
    with the edge all round, and the far face."""
    back = Frame(tuple(fr.o), tuple(-fr.n))
    near = prism(fr, outline, -t, t)
    near.normal_update()
    n = Vector(fr.n)
    bmesh.ops.delete(near, geom=[f for f in near.faces if f.normal.dot(n) < -0.9], context="FACES")
    c.add("G_Glass_F" + tag, kit.flat(HOLO, 0.6), near)
    c.add("G_Glass_B" + tag, kit.flat(HOLO, 0.6), D.pane(back, [(-x, y) for x, y in outline][::-1], t))


def holo(c, tags, fr, cx, cy, w, h, name):
    """Lay a hologram's picture on both sheets of a pane (the far one shows it from behind)."""
    def lay(p):
        for tag in tags:
            for g in ("G_Glass_F" + tag, "G_Glass_B" + tag):
                if D.has(p, g):
                    m = p.part(g)
                    p.colour[m] = p.base[m]
                    p.decal(m, fr, cx, cy, w, h, c.art(name))
    c.job("lit", lay)


def offset(poly, d):
    """An outline drawn counter-clockwise, moved inwards by d (mitred; it may be concave)."""
    out, n = [], len(poly)
    for i in range(n):
        (x0, y0), (x1, y1), (x2, y2) = poly[i - 1], poly[i], poly[(i + 1) % n]
        k1, k2 = math.hypot(x1 - x0, y1 - y0), math.hypot(x2 - x1, y2 - y1)
        n1, n2 = (-(y1 - y0) / k1, (x1 - x0) / k1), (-(y2 - y1) / k2, (x2 - x1) / k2)
        m = d / max(1.0 + n1[0] * n2[0] + n1[1] * n2[1], 0.3)
        out.append((x1 + (n1[0] + n2[0]) * m, y1 + (n1[1] + n2[1]) * m))
    return out


def arc_band(x, y, radius, a0, a1, half, steps=10):
    """The plan of a bar that follows the wide pane's curve: between two arcs `half` either side of it."""
    pts = []
    for r in (radius + half, radius - half):
        row = [(x + r * math.sin(math.radians(a0 + (a1 - a0) * i / steps)), y - radius + r * math.cos(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]
        pts += row if r > radius else row[::-1]
    return ccw(pts)


def corner(e, up, ox, oz, arm=0.34, t=0.07):
    """An L-shaped bracket round a pane's corner at (ox, oz): e and up say which corner (+1/-1)."""
    return ccw([(ox, oz), (ox - e * arm, oz), (ox - e * arm, oz - up * t), (ox - e * t, oz - up * t), (ox - e * t, oz - up * arm), (ox, oz - up * arm)])


def thread(c, group, paint, x, y, z0, z1, r=0.034):
    """A thread of light that holds something up."""
    c.add(group, paint, lathe(UP, x, y, [(0.0, z0), (r, z0), (r, z1), (0.0, z1)], sides=5))       # five sides: none lies along a pane or a bar


def scaled(poly, k, about=None):
    cx, cy = about or (sum(x for x, _ in poly) / len(poly), sum(y for _, y in poly) / len(poly))
    return [(cx + (x - cx) * k, cy + (y - cy) * k) for x, y in poly]


def mirror(poly):
    return [(-x, y) for x, y in poly][::-1]


def desk():
    c = D.Desk(N, 6.7)
    add = c.add
    hull, hull_d, plate = c.t(HULL, 0.30, 0.95), c.t(HULL, 0.05, 0.60), c.t(PLATE, 0.25, 0.90)
    cyan, hot, vio = kit.flat(GLOW, 0.75), kit.flat(HOT, 0.8), kit.flat(VIO, 0.7)
    cx0, cy0 = CORE
    zl = TOP - 0.16                                                                                     # where the light lines run in a plate's band

    # ---- the three plates. In section, from the top: a bevel, an upright band (the light lines are let into it), a lip
    # that stands a little proud, a deep chamfer, and a keel hanging under the middle.
    def slab(tag, outline, keel):
        o = lambda d: offset(outline, d)                                                                # noqa: E731
        skin = c.body(tag, kit.loft(UP, [(o(0.0), TOP - 0.27), (o(0.0), TOP - 0.085), (o(0.085), TOP)]), hull)
        # (the belly is a shell open at the top, inside the skin: no texture is spent on a face nobody can see)
        belly = kit.loft(UP, [(o(0.24), TOP - 0.46), (o(-0.035), TOP - 0.30), (o(-0.035), TOP - 0.235), (o(0.03), TOP - 0.235)])
        belly.normal_update()
        bmesh.ops.delete(belly, geom=[f for f in belly.faces if len(f.verts) > 4 and f.normal.z > 0.9], context="FACES")
        add(tag + "Belly", hull_d, belly)
        add(tag + "Keel", hull_d, kit.loft(UP, [(scaled(keel, 0.72), TOP - 0.82), (keel, TOP - 0.60), (keel, TOP - 0.45)]))
        return skin

    centre = slab("Centre", CENTRE, KEEL_C)
    for x in (-2.05, 2.05):
        centre.line("NeonA_Edge", FA, 1.95, x, zl, 1.02, 0.08, cyan)
    centre.line("NeonA_Edge", FA, 1.65, 0.0, zl, 2.2, 0.08, cyan)
    centre.line("NeonA_Edge", D.FF, 1.75, 0.0, zl, 4.6, 0.08, cyan)
    add("NeonA_Under", cyan, box(-1.0, 1.0, -1.52, -1.44, TOP - 0.50, TOP - 0.40, e=0.0))               # light under the scoop
    # an inlaid panel under the hologram, a trace of light either side of it
    centre.seat("PanelC", UP, TOP, cutrect(0.0, 0.40, 3.4, 0.46, 0.10), plate, depth=0.03, proud=0.012)
    for s in (1, -1):
        centre.line("NeonA_Trace", UP, TOP, s * 2.36, 0.40, 0.90, 0.09, cyan)
    for s in (1, -1):
        outline, keel = (WING, KEEL_W) if s == 1 else (mirror(WING), mirror(KEEL_W))
        tag = "R" if s == 1 else "L"
        wing = slab("Wing" + tag, outline, keel)
        a, b = (WING[1], WING[2]) if s == 1 else ((-WING[2][0], WING[2][1]), (-WING[1][0], WING[1][1]))
        fr, face, mid, length = edge(a, b)
        wing.line("NeonA_Edge", fr, face, mid, zl, length - 0.5, 0.08, cyan)                            # along the swept front edge
        a, b = (WING[4], WING[5]) if s == 1 else ((-WING[5][0], WING[5][1]), (-WING[4][0], WING[4][1]))
        fr, face, mid, length = edge(a, b)
        wing.line("NeonA_Edge", fr, face, mid, zl, length - 0.5, 0.08, cyan)                            # along the back of the tip
        # let into its top: a vent of mesh with light under it, an armour plate at the tip, an instrument panel, traces of light
        wing.seat("Vent" + tag, UP, TOP, cutrect(s * 4.95, -1.02, 1.30, 0.75, 0.12), kit.flat(D.DARK, 0.8), depth=0.03, proud=-0.012)
        c.picture("lit", "Vent" + tag, UP, s * 4.95, -1.02, 1.30 * s, 0.75, "vent", depth=TOP - 0.012)
        tip = [(5.98, -2.02), (6.40, -1.74), (6.40, -1.00), (5.98, -1.00)]
        wing.seat("Armour", UP, TOP, tip if s == 1 else mirror(tip), plate, depth=0.03, proud=0.025)
        wing.seat("Panel" + tag, UP, TOP, cutrect(s * 5.25, -0.18, 1.0, 0.50, 0.08), plate, depth=0.03, proud=0.012)
        gx_ = s * 4.95
        add("G_Lit_Gauge", kit.flat(D.DARK, 0.8), lathe(UP, gx_, -0.18, [(0.19, TOP), (0.19, TOP + 0.045), (0.0, TOP + 0.045)], sides=16))
        c.picture("lit", "G_Lit_Gauge", UP, gx_, -0.18, 0.38, 0.38, "gauge", depth=TOP + 0.045)
        for x, dz in ((5.29, 0.0), (5.61, 0.03)):                                                       # two cells of plasma (of two heights)
            add("Cell", plate, lathe(UP, s * x, -0.18, [(0.14, TOP), (0.14, TOP + 0.08), (0.0, TOP + 0.08)], sides=10))
            add("NeonA_Cell", cyan, lathe(UP, s * x, -0.18, [(0.0, TOP + 0.07), (0.095, TOP + 0.07), (0.095, TOP + 0.27 + dz), (0.0, TOP + 0.27 + dz)], sides=10))
            add("Cell", plate, lathe(UP, s * x, -0.18, [(0.0, TOP + 0.26 + dz), (0.14, TOP + 0.26 + dz), (0.14, TOP + 0.33 + dz), (0.09, TOP + 0.37 + dz), (0.0, TOP + 0.37 + dz)], sides=10))
        wing.line("NeonA_Trace", UP, TOP, s * 3.74, -0.10, 0.09, 2.0, cyan)                             # beside the rail
        for x in (5.0, 5.5):
            wing.line("NeonA_Trace", UP, TOP, s * x, -0.535, 0.09, 0.13, cyan)                          # panel to vent
        wing.line("NeonA_Trace", UP, TOP, s * 5.79, -1.20, 0.26, 0.09, cyan)                            # vent to armour
        # a winglet standing on the tip, a line of light up its leading edge
        fo = Frame((0, 0, 0), (s, 0, 0))                                                                # looks out of the tip: p(s * y, z, depth outwards)
        fin = [(-2.00, TOP - 0.04), (-0.74, TOP - 0.04), (-0.94, TOP + 0.52), (-1.50, TOP + 0.76)]
        add("Winglet", hull, chamfer(prism(fo, ccw([(y * s, z) for y, z in fin]), 6.48, 6.69), width=0.03))
        add("NeonA_Winglet", cyan, prism(fo, ccw([(y * s, z) for y, z in [(-1.86, TOP + 0.10), (-1.74, TOP + 0.10), (-1.42, TOP + 0.60), (-1.50, TOP + 0.65)]]), 6.66, 6.705))
        # the rail of light that parts the wing from the centre, a hotter line along its middle, capped at each end
        add("NeonA_Rail", cyan, box(s * 3.325 - 0.14, s * 3.325 + 0.14, -1.22, 1.00, TOP - 0.40, TOP - 0.04, e=0.0))
        add("NeonB_Rail", hot, box(s * 3.325 - 0.03, s * 3.325 + 0.03, -1.20, 0.98, TOP - 0.10, TOP - 0.025, e=0.0))
        for y0, y1 in ((-1.46, -1.20), (0.98, 1.20)):
            add("Caps", plate, box(s * 3.325 - 0.23, s * 3.325 + 0.23, y0, y1, TOP - 0.48, TOP + 0.03, e=0.03))

    # ---- the spine under them: a heavy beam into the reactor's crown, ribbed, a band of light in each rib
    mid = (0.25, 1.96)
    add("Spine", hull_d, chamfer(prism(FX, SPINE, -5.3, 5.3), width=0.03))
    for s in (1, -1):
        add("NeonA_Spine", cyan, prism(FX if s == 1 else FK, [(s * (y - mid[0]) * 0.6 + s * mid[0], (z - mid[1]) * 0.6 + mid[1]) for y, z in SPINE][::s], 5.29, 5.33))
        for x in (1.75, 3.325, 4.75):
            add("SpineRib", hull, chamfer(prism(FX, scaled(SPINE, 1.15, mid), s * x - 0.13, s * x + 0.13), width=0.02))
            add("NeonA_Spine", cyan, prism(FX, scaled(SPINE, 1.22, mid), s * x - 0.03, s * x + 0.03))

    # ---- the reactor: a wide pad, a white-hot column, two containment rings and a crown, three armoured blades, two level hoops of light
    add("G_PadCore", hull_d, lathe(UP, cx0, cy0, [(2.15, 0.0), (2.15, 0.12), (1.85, 0.26), (1.30, 0.26), (1.12, 0.44), (0.0, 0.44)], sides=6))
    add("NeonA_Core", cyan, ring(UP, ngon(cx0, cy0, 1.62, 6), ngon(cx0, cy0, 1.44, 6), 0.24, 0.285))
    add("NeonB_Core", hot, lathe(UP, cx0, cy0, [(0.30, 0.74), (0.30, 1.66)], sides=12))
    add("G_CoreCap", plate, lathe(UP, cx0, cy0, [(0.64, 0.42), (0.64, 0.60), (0.42, 0.80), (0.0, 0.80)], sides=16))
    add("G_CoreCap", plate, lathe(UP, cx0, cy0, [(0.42, 1.60), (0.66, 1.70), (1.05, 1.84), (1.05, 2.34), (0.0, 2.34)], sides=16))
    for r, z0, z1 in ((1.20, 0.84, 1.06), (1.34, 1.22, 1.46)):
        add("G_CoreRing", plate, chamfer(ring(UP, ngon(cx0, cy0, r, 16), ngon(cx0, cy0, r - 0.30, 16), z0, z1), width=0.03))
    add("NeonB_Core", hot, ring(UP, ngon(cx0, cy0, 1.358, 16), ngon(cx0, cy0, 1.28, 16), 1.32, 1.36))
    add("NeonA_Core", cyan, ring(UP, ngon(cx0, cy0, 1.075, 16), ngon(cx0, cy0, 0.98, 16), 2.00, 2.06))  # a band round the crown
    blade = [(0.95, 0.24), (1.58, 0.24), (1.50, 0.84), (1.64, 1.34), (1.56, 1.70), (1.30, 2.36), (0.95, 2.36)]
    for k in range(3):
        a = math.radians(30 + 120 * k)                                                                  # one faces the seat
        fr = Frame((cx0, cy0, 0.0), (-math.sin(a), math.cos(a), 0.0))                                   # its plane holds the axis: p(outwards, up, across)
        add("G_CoreBlade", hull, chamfer(prism(fr, blade, -0.09, 0.09), width=0.03))
        add("NeonA_Core", cyan, prism(fr, rect(1.30, 0.62, 0.06, 0.36), -0.103, 0.103))                 # a slit of light through its foot
    for z in (1.14, 1.56):
        add("NeonA_Hoop", cyan, ring(UP, ngon(cx0, cy0, 1.50, 24), ngon(cx0, cy0, 1.42, 24), z - 0.03, z + 0.03))

    # ---- the wing tips: a pylon each. An emitter housing under the wing and another on a floor pad, three struts between
    # them, and the beam showing through
    for s in (1, -1):
        x, y = s * TIP[0], TIP[1]
        add("G_PadTip", hull_d, lathe(UP, x, y, [(1.0, 0.0), (1.0, 0.10), (0.82, 0.22), (0.56, 0.22), (0.50, 0.36), (0.0, 0.36)], sides=6))
        add("NeonA_Pylon", cyan, ring(UP, ngon(x, y, 0.76, 6), ngon(x, y, 0.64, 6), 0.20, 0.245))
        add("G_PylonLow", hull, lathe(UP, x, y, [(0.47, 0.33), (0.47, 0.62), (0.34, 0.86), (0.22, 0.86), (0.22, 0.78), (0.0, 0.78)], sides=6))
        add("G_PylonHigh", hull, lathe(UP, x, y, [(0.0, 1.80), (0.22, 1.80), (0.22, 1.72), (0.34, 1.72), (0.52, 2.00), (0.52, 2.30), (0.0, 2.30)], sides=6))
        add("NeonA_Pylon", cyan, ring(UP, ngon(x, y, 0.495, 6), ngon(x, y, 0.40, 6), 0.44, 0.50))
        add("NeonA_Pylon", cyan, ring(UP, ngon(x, y, 0.545, 6), ngon(x, y, 0.45, 6), 2.10, 2.16))
        add("NeonB_Beam", hot, lathe(UP, x, y, [(0.0, 0.77), (0.10, 0.77), (0.10, 1.81), (0.0, 1.81)], sides=8))
        for z in (1.06, 1.47):
            add("NeonA_Pylon", cyan, ring(UP, ngon(x, y, 0.36, 12), ngon(x, y, 0.27, 12), z, z + 0.05))
        strut = [(0.28, 0.72), (0.44, 0.72), (0.38, 1.29), (0.44, 1.86), (0.28, 1.86)]
        for k in range(3):
            a = math.radians(30 + 120 * k)
            fr = Frame((x, y, 0.0), (-math.sin(a), math.cos(a), 0.0))
            add("G_PylonStrut", plate, chamfer(prism(fr, strut, -0.04, 0.04), width=0.015))

    # ---- the wide hologram: a curved projector rail on the centre plate, the pane over it framed in light
    m = MAIN
    seg, step = m["w"] / m["n"], m["bend"] / (m["n"] - 1)
    radius = seg / 2 / math.tan(math.radians(step) / 2)
    half = m["bend"] / 2 + step / 2                                                                      # the angle of the pane's ends
    cz = m["lift"] + m["h"] / 2
    add("Projector", hull, chamfer(prism(UP, arc_band(m["x"], m["y"], radius, -half - 1.2, half + 1.2, 0.20), TOP - 0.01, TOP + 0.13), width=0.025))
    add("NeonA_Proj", cyan, prism(UP, arc_band(m["x"], m["y"], radius, -half + 1.0, half - 1.0, 0.035), TOP + 0.11, TOP + 0.148))
    for i in range(m["n"]):
        k = i - (m["n"] - 1) / 2
        a = math.radians(k * step)
        fr = P.face(m["x"] + radius * math.sin(a), m["y"] - radius * (1 - math.cos(a)), TOP, k * step)
        hh = m["h"] - (0.06 if i % 2 else 0.0)                                                          # every other leaf a little shorter: no two edges in one plane
        sheets(c, f"_M{i}", fr, rect(0, cz, seg + 0.004, hh))
        holo(c, [f"_M{i}"], fr, -k * seg, cz, m["w"], m["h"], "holo-main")
        for up in (1, -1):                                                                              # a bar of light along its head and its foot
            add("NeonA_Frame", cyan, prism(fr, rect(0, cz + up * hh / 2, seg - 0.03, 0.05), -0.028, 0.028))
        if i in (0, m["n"] - 1):                                                                        # brackets at the pane's four corners, a thread under each end
            e = -1 if i == 0 else 1
            for up in (1, -1):
                add("G_Bracket", plate, prism(fr, corner(e, up, e * (seg / 2 + 0.035), cz + up * (m["h"] / 2 + 0.04), arm=0.40, t=0.09), -0.045, 0.045))
            tx, ty, _ = fr.p(e * (seg / 2 - 0.10), 0, 0)
            thread(c, "NeonB_Thread", hot, tx, ty, TOP + 0.12, TOP + m["lift"] - 0.035, r=0.028)        # (it ends inside the bracket, under the bar of light)
    # in the middle leaf, the dial's inner ring and its core are real light, standing through the pane
    fr0 = P.face(m["x"], m["y"], TOP, 0.0)
    zd = m["lift"] + 0.44 * m["h"]
    add("NeonA_Frame", cyan, ring(fr0, ngon(0, zd, 0.545, 24), ngon(0, zd, 0.49, 24), -0.03, 0.03))
    add("NeonB_Frame", hot, prism(fr0, ngon(0, zd, 0.19, 6), -0.03, 0.03))
    # the band above it, on two threads between their bars of light
    sz = m["lift"] + m["h"] + 0.26 + 0.33
    sheets(c, "_S", fr0, cutrect(0, sz, 3.8, 0.66, 0.10))
    holo(c, ["_S"], fr0, 0, sz, 3.8, 0.66, "holo-strip")
    for up in (1, -1):
        add("NeonA_Frame", cyan, prism(fr0, rect(0, sz + up * 0.33, 3.56, 0.05), -0.028, 0.028))
    for x in (-0.44, 0.44):
        thread(c, "NeonB_Thread", hot, m["x"] + x, m["y"], TOP + m["lift"] + m["h"] + 0.005, TOP + sz - 0.335, r=0.022)
    for e in (-1, 1):                                                                                   # a clip at each end of the band
        add("G_Bracket", plate, prism(fr0, cutrect(e * 1.90, sz, 0.10, 0.54, 0.03), -0.045, 0.045))

    # ---- an upright hologram on each wing, on a thread over a puck of its own
    for s in (1, -1):
        d = SIDE
        fr = P.face(s * d["x"], d["y"], TOP, s * d["yaw"])
        zc = d["lift"] + d["h"] / 2
        tag = "_R" if s == 1 else "_L"
        sheets(c, tag, fr, cutrect(0, zc, d["w"], d["h"], 0.12))
        holo(c, [tag], fr, 0, zc, d["w"], d["h"], "holo-feed" if s == 1 else "holo-radar")
        for up in (1, -1):
            add("NeonA_Frame", cyan, prism(fr, rect(0, zc + up * d["h"] / 2, d["w"] - 0.30, 0.05), -0.028, 0.028))
        add("G_Bracket", plate, prism(fr, cutrect(0, d["lift"], 0.34, 0.12, 0.03), -0.045, 0.045))     # the clip the thread holds it by
        px, py = s * d["x"], d["y"]
        add("Puck", plate, lathe(UP, px, py, [(0.60, TOP - 0.01), (0.60, TOP + 0.05), (0.46, TOP + 0.12), (0.0, TOP + 0.12)], sides=6))
        add("NeonA_Puck", cyan, ring(UP, ngon(px, py, 0.40, 6), ngon(px, py, 0.31, 6), TOP + 0.10, TOP + 0.138))
        thread(c, "NeonB_Thread", hot, px, py, TOP + 0.11, TOP + d["lift"] - 0.035, r=0.03)

    # ---- on the centre plate: a hard pad, the keyboard, the mouse, a touch console
    ft = P.top(0.55, -0.78, TOP - 0.01)                                                                 # (its rim of light stays on the flat of the plate, clear of the bevel)
    add("G_Mat", c.t(MAT, 0.35, 0.80), prism(ft, cutrect(0, 0, 4.9, 1.46, 0.22), 0.0, 0.045))
    c.picture("colour", "G_Mat", ft, 0, 0, 4.9, 1.46, "mat", depth=0.045, tol=0.01, cos=0.8)
    add("NeonA_Mat", cyan, prism(ft, cutrect(0, 0, 4.98, 1.54, 0.25), 0.0, 0.026))
    kz = TOP + 0.025
    kb = P.keyboard(c, -0.10, -0.80, kz, w=3.5, d=1.14, layout="75", glow="kbglow", case=hull, caps=kit.flat(KEY, 0.55), front=0.09, back=0.22, key=0.08)
    for s in (1, -1):                                                                                   # the keyboard's cut wings, a violet line in each
        cheek = [(1.72, -0.50), (2.04, -0.30), (2.04, 0.36), (1.72, 0.55)]
        add("G_Kb", plate, chamfer(prism(kb["top"], cheek if s == 1 else mirror(cheek), 0.0, 0.15), width=0.02))
        add("G_Lit_KbWing", vio, prism(kb["top"], rect(s * 1.90, 0.03, 0.06, 0.52), 0.13, 0.172))
    # the mouse: dark, a ring of light round its tail, a lit wheel, the split between its buttons glowing, two fins edged in light
    mx, my, myaw = 2.42, -0.82, -6.0
    P.mouse(c, mx, my, kz, yaw=myaw, body=hull, accent=cyan, wheel=hot, light="NeonA_Mouse")
    fs, ftm = P.side(mx, my, kz, myaw), P.top(mx, my, kz, myaw)
    for a in (-0.235, 0.235):
        add("G_MouseFin", plate, prism(fs, ccw([(-0.46, 0.03), (-0.06, 0.03), (-0.18, 0.24), (-0.54, 0.36)]), a - 0.018, a + 0.018))
        add("NeonA_MouseFin", cyan, prism(fs, ccw([(-0.525, 0.33), (-0.19, 0.218), (-0.175, 0.25), (-0.545, 0.375)]), a - 0.032, a + 0.032))

    def split(p):
        if D.has(p, "G_Mouse"):
            px, py, _ = p.plane(ftm)
            line = p.part("G_Mouse") & (np.abs(px) < 0.011) & (py > 0.01)
            p.colour[line] = (0.45, 0.93, 1.0)
    c.job("lit", split)
    cxs, cys, cyaw = -2.50, -0.60, -16.0
    fs, ftc = P.side(cxs, cys, TOP - 0.01, cyaw), P.top(cxs, cys, TOP - 0.01, cyaw)
    rise = lambda v: 0.12 + (v + 0.42) * (0.30 / 0.84)                                                  # noqa: E731  the console's sloping face
    add("Console", hull, chamfer(prism(fs, ccw([(-0.42, 0.0), (0.42, 0.0), (0.42, rise(0.42)), (-0.42, rise(-0.42))]), -0.56, 0.56), width=0.02))
    add("G_Lit_Console", kit.flat(D.DARK, 0.8), prism(fs, ccw([(-0.35, rise(-0.35) - 0.01), (0.35, rise(0.35) - 0.01), (0.35, rise(0.35) + 0.016), (-0.35, rise(-0.35) + 0.016)]), -0.49, 0.49))
    c.picture("lit", "G_Lit_Console", ftc, 0, 0, 0.98, 0.70, "console", cos=0.6)

    # ---- over the wings' outer corners: a small drone holding station on a thread of light, and a globe of light
    dx, dy, dz = -6.05, -0.25, TOP + 1.62
    for x in (dx, -dx):
        add("Puck", plate, lathe(UP, x, dy, [(0.26, TOP - 0.01), (0.26, TOP + 0.04), (0.16, TOP + 0.09), (0.0, TOP + 0.09)], sides=6))
    thread(c, "NeonB_Thread", hot, dx, dy, TOP + 0.08, dz - 0.06, r=0.028)
    add("Drone", plate, lathe(UP, dx, dy, [(0.10, dz - 0.10), (0.36, dz + 0.02), (0.38, dz + 0.09), (0.20, dz + 0.20), (0.0, dz + 0.22)], sides=8))
    add("NeonA_Drone", cyan, ring(UP, ngon(dx, dy, 0.392, 8), ngon(dx, dy, 0.30, 8), dz + 0.035, dz + 0.075))
    for a in (30, 150, 270):
        fr = Frame((dx, dy, 0.0), (-math.sin(math.radians(a)), math.cos(math.radians(a)), 0.0))
        add("Drone", hull, prism(fr, [(0.30, dz + 0.04), (0.56, dz + 0.10), (0.56, dz + 0.16), (0.24, dz + 0.16)], -0.02, 0.02))
    gx, gz, gr = -dx, TOP + 1.05, 0.42
    thread(c, "NeonB_Thread", hot, gx, dy, TOP + 0.08, gz, r=0.028)
    add("NeonB_Globe", hot, lathe(UP, gx, dy, [(0.012, gz - 0.15), (0.12, gz), (0.012, gz + 0.15)], sides=6))
    for i, nrm in enumerate(((0.0, 0.0, 1.0), (1.0, 0.25, 0.0), (-0.25, 1.0, 0.0), (0.7, 0.7, 0.75))):
        r = gr - 0.012 * i
        add("NeonA_Globe", cyan, ring(Frame((gx, dy, gz), nrm, up=(0, 0, 1) if abs(nrm[2]) < 0.9 else (0, 1, 0)), ngon(0, 0, r, 16), ngon(0, 0, r - 0.034, 16), -0.016, 0.016))
    return c.done()


def paint(p, c):
    jp = D.jp
    metal = D.part(p, "Centre*", "Wing*", "Spine*", "G_Core*", "G_Pad*", "G_Pylon*", "Caps", "Armour", "Panel*", "Projector", "Puck", "Console", "Drone", "Cell", "G_Bracket", "G_Kb", "G_Mouse*")
    skins = D.part(p, "Centre", "WingR", "WingL")
    glassy = D.part(p, "G_Glass*")
    up = p.facing((0, 0, 1), 0.8)

    # what things are made of: deep navy metal told by broad, soft changes of tone (lighter towards the back, where the
    # holograms stand), a faint brushing along the desk, a few panel seams. No light line round anything.
    p.vary(metal, 0.035, 1.2, seed=4)
    jp.brushed(p, skins & up, axis=0, amount=0.04)
    p.gradient(skins & up, 1, -2.4, 1.8, dark=0.86, bright=1.16)
    for x in (-1.45, 1.45):
        jp.seam(p, D.part(p, "Centre") & up, p.P[..., 0], x, width=0.012, depth=0.5)
    for s in (1, -1):
        jp.seam(p, D.part(p, "Wing" + ("R" if s == 1 else "L")) & up, p.P[..., 0] * s - 0.42 * p.P[..., 1], 5.78, width=0.012, depth=0.5)
    D.jobs(p, c, "colour")

    # light and shadow; the edges all but silent
    D.shade(p, occlusion=0.75, light=0.24, edge=0.0)
    p.edges(0.012, 0.05, mask=metal, colour=(0.75, 0.90, 1.0))

    # what is lit
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")

    # and its light on the metal near it: close halos from the lines, a wide fall from the reactor and the pylons' beams, a little from the panes
    rest = ~(lit | glassy) & ~D.part(p, "Vent*")
    cyan, hot = D.part(p, "NeonA*"), D.part(p, "NeonB*")
    p.spill(cyan, (0.20, 0.90, 1.0), radius=0.20, amount=0.42, onto=rest, points=1800)
    p.spill(hot, (0.70, 0.95, 1.0), radius=0.22, amount=0.40, onto=rest, points=600, seed=5)
    p.spill(D.part(p, "NeonB_Core", "NeonA_Hoop", "NeonA_Core"), (0.30, 0.92, 1.0), radius=0.7, amount=0.30, onto=rest & D.part(p, "G_Core*", "G_PadCore", "Spine*", "Centre?e*"), points=800, seed=7)
    p.spill(D.part(p, "NeonB_Beam", "NeonA_Pylon"), (0.30, 0.92, 1.0), radius=0.4, amount=0.30, onto=rest & D.part(p, "G_Pylon*", "G_PadTip", "Wing?Keel"), points=400, seed=8)
    if glassy.any():                                                                                   # the holograms light the deck and the keys below them
        p.spill(glassy, (0.25, 0.70, 1.0), radius=0.8, amount=0.12, onto=rest & (up | D.part(p, "Projector")), points=700, seed=9)
    if D.has(p, "G_Lit_Kb"):
        p.spill(p.part("G_Lit_Kb"), (0.40, 0.80, 1.0), radius=0.16, amount=0.50, onto=rest & D.part(p, "G_Keys", "G_Kb", "G_Mat"), points=500, seed=10)
    if D.has(p, "G_Lit_KbWing"):
        p.spill(p.part("G_Lit_KbWing"), (0.62, 0.40, 1.0), radius=0.12, amount=0.45, onto=rest & D.part(p, "G_Kb"), points=100, seed=11)
