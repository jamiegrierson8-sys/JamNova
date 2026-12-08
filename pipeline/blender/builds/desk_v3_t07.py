"""Tier 7, the elite battlestation (after the seventh desk of the earlier collection).

A command post, not a table. An L of matt black wraps round the seat, cut back where the player
sits; armour plates of blue gunmetal hold its corners; truss legs carry a lit hub each. What
matters, in order: the wall of screens (a curved one in the middle, one turned in at each side,
one leaning down from a mast above, all hung on a truss rail and arms); the light, cyan along the
main wing and magenta along the return, meeting in violet on the keys, the mat and the screens;
then the return's kit: a console with macro keys and dials, a headset on its stand, a controller
in its dock, a vent glowing in the top, and under it a cabinet with fans behind a honeycomb.

Cyan leaves as NeonA, magenta as NeonB. Screens, keys, mat, console, headset and controller are
`G_...` (the equipment's texture); the desk, the rig that carries the screens and the cabinet are
the furniture.
"""
import math

import numpy as np

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import FA, FK, FX, TOP, UP, Frame, arc, bench, box, ccw, chamfer, cutrect, kit, knob, lathe, ngon, prism, rect, ring, v1

N = 7
GLOW, GLOW2, VIOLET, PAD, ARMOUR, TOPBLACK, PADWHITE = (D.X[i] for i in range(7))
NEON = {"A": (40, 220, 255), "B": (255, 50, 200)}
THICK = 0.22
T0 = TOP - THICK                                                   # the underside of the top
S0 = 2.48                                                          # the underside of the frame under it
SEAT = -0.4                                                        # where the player sits (x): everything wraps round this
# The top, seen from above, counter-clockwise from its front left corner: a main wing cut back at
# the seat, and a return that comes down the player's right.
OUT = [(-6.0, -1.1), (-5.6, -1.5), (-2.6, -1.5), (-2.2, -1.15), (1.4, -1.15), (1.8, -1.5), (2.4, -1.5), (3.2, -2.3), (3.2, -4.3), (3.5, -4.6),
       (5.6, -4.6), (6.0, -4.2), (6.0, 1.3), (5.4, 1.9), (-5.4, 1.9), (-6.0, 1.3)]
SUB = [(-5.7, -1.0), (-5.5, -1.2), (-2.75, -1.2), (-2.35, -0.85), (1.55, -0.85), (1.95, -1.2), (2.3, -1.2), (3.5, -2.4), (3.5, -4.15), (3.65, -4.3),
       (5.5, -4.3), (5.7, -4.1), (5.7, 1.15), (5.25, 1.6), (-5.25, 1.6), (-5.7, 1.15)]
WING = [(-6.0, -1.1), (-5.6, -1.5), (-2.6, -1.5), (-2.2, -1.15), (1.4, -1.15), (1.8, -1.5), (6.0, -1.5), (6.0, 1.3), (5.4, 1.9), (-5.4, 1.9), (-6.0, 1.3)]
RETURN = [(2.43, -1.53), (3.2, -2.3), (3.2, -4.3), (3.5, -4.6), (5.6, -4.6), (6.0, -4.2), (6.0, -1.53)]   # a module of its own: a real joint between the two
SUB_WING = SUB[:6] + [(5.7, -1.2)] + SUB[12:]                      # the frame in two pieces as well (each a plain shape in the texture)
SUB_RETURN = [(2.32, -1.18), (3.5, -2.36), (3.5, -4.15), (3.65, -4.3), (5.5, -4.3), (5.68, -4.12), (5.68, -1.18)]
CYAN_EDGES = [(15, 0), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]      # (from, to) in OUT: the main wing's front and its left end
MAGENTA_EDGES = [(7, 8), (9, 10), (11, 12)]                        # the return's inner edge, its front, its long outer side
LEGS = (-5.5, 5.5)
CAB = (3.62, 5.62, -4.22, -2.50)                                   # the cabinet under the return's end: x0, x1, y0, y1
RAIL = (-4.6, 3.8, 1.62, 1.78)                                     # the truss rail the screens hang from: x0, x1, y0, y1
RZ = (TOP + 1.40, TOP + 1.85)                                      # its height
MON_Y, MON_LIFT, MON_H = 1.0, 0.60, 2.0                            # the curved middle screen
SIDE = (3.66, 0.0, 30.0, 2.9, 1.9, 0.65)                           # the side screens: distance from the seat's line, y, yaw, w, h, lift
CONSOLE = (4.9, -1.75)
HEADSET = (5.2, -3.05)
DOCK = (4.3, -3.75, 70.0)
WEIGHTS = {"G_Screen*": 1.4, "G_Keys": 1.6, "G_Macro": 1.4, "G_Pad": 1.2, "G_Mat": 0.8, "G_Lit_MatRim": 0.35, "Top": 1.0, "TopR": 1.0, "Under": 0.6, "Sub": 0.5, "SubR": 0.5,
           "Vent*": 1.1, "Cab": 0.85, "Spine": 0.6, "Beam": 0.55, "Skirt": 0.75, "Leg": 0.85, "Rig": 0.65, "HexBack": 0.5, "G_Mon": 0.65, "G_Stand": 0.8, "G_Kb": 0.85,
           "G_Console": 0.9, "Armour": 0.85, "G_Boom": 0.7}


def inward(outline, d):
    """A counter-clockwise outline moved in by d (its corners kept as corners)."""
    out, n = [], len(outline)
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = outline[i - 1], outline[i], outline[(i + 1) % n]
        l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
        n1, n2 = (-(by - ay) / l1, (bx - ax) / l1), (-(cy - by) / l2, (cx - bx) / l2)
        k = d / (1.0 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((bx + (n1[0] + n2[0]) * k, by + (n1[1] + n2[1]) * k))
    return out


def strip(a, b, z0, z1, out, inn, trim=0.14):
    """A strip along the edge a -> b of the top's outline, `out` beyond it and `inn` inside it (a
    negative `out` puts the whole strip inside the edge: the lights under the lip)."""
    (ax, ay), (bx, by) = a, b
    length = math.hypot(bx - ax, by - ay)
    tx, ty = (bx - ax) / length, (by - ay) / length
    nx, ny = ty, -tx                                               # out of the top, for an outline drawn counter-clockwise
    a2, b2 = (ax + tx * trim, ay + ty * trim), (bx - tx * trim, by - ty * trim)
    quad = [(a2[0] + nx * out, a2[1] + ny * out), (b2[0] + nx * out, b2[1] + ny * out), (b2[0] - nx * inn, b2[1] - ny * inn), (a2[0] - nx * inn, a2[1] - ny * inn)]
    return prism(UP, quad, z0, z1)


def slope(fs, v0, z0, v1_, z1):
    """The drawing plane of a slanted face that rises from (v0, z0) to (v1, z1) in the side
    elevation `fs`: p(across, up the slope, out of the face), its origin at the middle of the slope."""
    t = math.atan2(z1 - z0, v1_ - v0)
    away, up = fs.r, fs.u
    n = away * -math.sin(t) + up * math.cos(t)
    u = away * math.cos(t) + up * math.sin(t)
    return Frame(tuple(fs.p((v0 + v1_) / 2, (z0 + z1) / 2, 0.0)), tuple(n), up=tuple(u))


def panel(c, fr, cz, w, h, pic, tag, light, glow, t=0.11, bezel=0.05):
    """A flat screen in any drawing plane (the shared one stands upright; the top one leans): shell,
    raised bezel, screen with its picture, and on its back a boss with a hexagon of light."""
    shell, trim = c.t(D.BLACK, 0.45, 0.85), c.t(D.GRAPHITE, 0.40, 0.80)
    c.add("G_Mon", shell, chamfer(prism(fr, rect(0, cz, w, h), -t, -0.02), width=0.02))
    sw, sh = w - 2 * bezel, h - 2 * bezel
    c.add("G_Mon", trim, ring(fr, rect(0, cz, w, h), rect(0, cz, sw, sh), -0.03, 0.028))
    c.add("G_Screen" + tag, kit.flat(D.DARK, 0.6), prism(fr, rect(0, cz, sw + 0.01, sh + 0.01), -0.03, 0.008))
    c.picture("lit", "G_Screen" + tag, fr, 0, cz, sw, sh, pic, depth=0.008, tol=0.01, cos=0.9)
    back = -t - 0.10
    c.add("G_Mon", shell, chamfer(prism(fr, cutrect(0, cz, w * 0.50, h * 0.56, 0.08), back, -t + 0.01), width=0.03))
    hexlight(c, fr, 0.0, cz, back, light, glow)
    return back


def curved(c, x, y, z, w, h, pic, tag, bend=32.0, n=5, lift=0.6, t=0.11, bezel=0.05):
    """A wide curved screen drawn in plan, so that its panels share their corners exactly: `n`
    flat panels on an arc that turns `bend` degrees, one picture across them, the middle panel
    facing the user at (x, y). Returns the middle panel's drawing plane, its centre height and its back."""
    shell, trim = c.t(D.BLACK, 0.45, 0.85), c.t(D.GRAPHITE, 0.40, 0.80)
    step = math.radians(bend / (n - 1))
    chord = w / n
    R = chord / 2 / math.sin(step / 2)
    k = 1.0 / math.cos(step / 2)
    cy = y - R * math.cos(step / 2)                                 # the arc's centre is on the user's side

    def line(d):
        """The panels' corners, moved d back from the screen's face (forward if negative)."""
        return [(x + (R + d * k) * math.sin((i - n / 2) * step), cy + (R + d * k) * math.cos((i - n / 2) * step)) for i in range(n + 1)]

    def cutline(d, s0):
        """The same, but starting and ending s0 along the end panels."""
        v = line(d)
        cl = math.hypot(v[1][0] - v[0][0], v[1][1] - v[0][1])
        f = lambda a, b: (a[0] + (b[0] - a[0]) * s0 / cl, a[1] + (b[1] - a[1]) * s0 / cl)   # noqa: E731
        return [f(v[0], v[1])] + v[1:-1] + [f(v[-1], v[-2])]

    z0 = z + lift
    z1 = z0 + h
    c.add("G_Mon", shell, prism(UP, line(0.02) + line(t)[::-1], z0, z1))
    s0 = 0.02
    for za, zb in ((z1 - bezel, z1 + 0.02), (z0 - 0.02, z0 + bezel)):
        c.add("G_Mon", trim, prism(UP, cutline(-0.028, s0) + cutline(0.03, s0)[::-1], za, zb))
    fa, fb, ba, bb = cutline(-0.028, s0), cutline(-0.028, s0 + bezel), cutline(0.03, s0), cutline(0.03, s0 + bezel)
    for e in (0, -1):                                              # the bezel's two ends, between its top and bottom bars
        quad = [fa[e], fb[e], bb[e], ba[e]]
        c.add("G_Mon", trim, prism(UP, quad if e == 0 else quad[::-1], z0 + bezel, z1 - bezel))
    front, back_ = cutline(-0.008, s0 + bezel - 0.004), cutline(0.03, s0 + bezel - 0.004)
    mid = line(0.0)
    wide = n * chord - 2 * (s0 + bezel)
    for i in range(n):
        group = f"G_Screen{tag}c{i}"
        c.add(group, kit.flat(D.DARK, 0.6), prism(UP, [front[i], front[i + 1], back_[i + 1], back_[i]], z0 + bezel - 0.004, z1 - bezel + 0.004))
        am = (i + 0.5 - n / 2) * step
        fr = P.face((mid[i][0] + mid[i + 1][0]) / 2, (mid[i][1] + mid[i + 1][1]) / 2, z, math.degrees(am))
        c.picture("lit", group, fr, -(i + 0.5 - n / 2) * chord, lift + h / 2, wide, h - 2 * bezel, pic, depth=0.008, tol=0.01, cos=0.9)
    fr0 = P.face(x, y, z, 0.0)
    back = -t - 0.12
    c.add("G_Mon", shell, chamfer(prism(fr0, cutrect(0, lift + h / 2, w * 0.34, h * 0.56, 0.08), back, -t + 0.01), width=0.03))
    return fr0, lift + h / 2, back


def hexagon(cx, cy, r):
    """A hexagon standing on a point, counter-clockwise."""
    return [(cx + r * math.cos(math.radians(90 + 60 * k)), cy + r * math.sin(math.radians(90 + 60 * k))) for k in range(6)]


def microphone(c, cyan):
    """A microphone on a low arm from the front left corner, standing beside the keys (a high boom would cross the screens)."""
    add = c.add
    steel, shell = c.t(D.STEEL, 0.30, 0.85), c.t(D.BLACK, 0.45, 0.85)
    bx, by, z = -5.50, -1.12, TOP + 0.42
    mx, my = -3.74, -0.96
    add("G_Boom", steel, lathe(UP, bx, by, [(0.24, TOP + 0.016), (0.24, TOP + 0.08), (0.085, TOP + 0.13), (0.085, z), (0.0, z)], sides=10))
    add("G_Boom", shell, v1.rod((bx, by, z), (mx, my, z), 0.06, sides=8))
    add("G_Boom", shell, box(bx - 0.13, bx + 0.13, by - 0.13, by + 0.13, z - 0.10, z + 0.08, e=0.04))
    add("G_Boom", shell, box(mx - 0.13, mx + 0.13, my - 0.13, my + 0.13, z - 0.10, z + 0.08, e=0.04))
    zb = z + 0.07
    add("G_Mic", shell, lathe(UP, mx, my, [(0.15, zb), (0.15, zb + 0.42), (0.0, zb + 0.42)], sides=10))
    zh = zb + 0.41
    add("G_MicHead", c.t(D.STEEL, 0.20, 0.62), lathe(UP, mx, my, [(0.12, zh), (0.185, zh), (0.185, zh + 0.30), (0.13, zh + 0.42), (0.0, zh + 0.42)], sides=10))
    add("NeonA_Mic", cyan, ring(UP, ngon(mx, my, 0.205, 10), ngon(mx, my, 0.13, 10), zh - 0.05, zh + 0.012))


def hexlight(c, fr, x, y, back, light, glow, r=0.30):
    """A hexagon of light on the back of a screen, which is what the room behind the desk sees."""
    c.add(light, glow, ring(fr, ngon(x, y, r, 6), ngon(x, y, r - 0.075, 6), back - 0.022, back + 0.02))


def leg(c, x, light, glow, metal, armour):
    """A truss leg at one end of the main wing: a heavy foot, two posts, a cross of braces and a lit hub."""
    add = c.add
    add("Leg", metal, box(x - 0.22, x + 0.22, -1.30, 1.70, 0.0, 0.20, e=0.04, top=0.04))
    for y0, y1 in ((-1.16, -0.76), (1.16, 1.56)):
        add("Leg", metal, box(x - 0.16, x + 0.16, y0, y1, 0.19, T0 + 0.01, e=0.03))
    add("Leg", metal, prism(FX, ccw([(-0.80, 0.20), (-0.56, 0.20), (1.20, 2.24), (1.20, 2.46), (0.96, 2.46), (-0.80, 0.42)]), x - 0.075, x + 0.075))
    add("Leg", metal, prism(FX, ccw([(1.20, 0.20), (1.20, 0.42), (-0.56, 2.46), (-0.80, 2.46), (-0.80, 2.24), (0.96, 0.20)]), x - 0.05, x + 0.05))
    add("Armour", armour, chamfer(prism(FX, ngon(0.20, 1.33, 0.44, 6), x - 0.11, x + 0.11), width=0.025))
    add(light, glow, ring(FX, ngon(0.20, 1.33, 0.31, 6), ngon(0.20, 1.33, 0.21, 6), x + 0.09, x + 0.13))
    add(light, glow, ring(FK, ngon(-0.20, 1.33, 0.31, 6), ngon(-0.20, 1.33, 0.21, 6), -x + 0.09, -x + 0.13))
    add(light, glow, prism(FA, rect(x, 1.36, 0.08, 1.80), 1.14, 1.178))                    # a line of light down the front post


def desk():
    c = D.Desk(N, 7.0)
    add = c.add
    black, sub = c.t(TOPBLACK, 0.22, 0.62), c.t(D.GRAPHITE, 0.02, 0.34)
    metal, armour, steel = c.t(D.GRAPHITE, 0.16, 0.72), c.t(ARMOUR, 0.24, 0.74), c.t(D.STEEL, 0.30, 0.85)
    shell, dark = c.t(D.BLACK, 0.45, 0.85), kit.flat(D.DARK, 0.8)
    cyan, magenta, violet = kit.flat(GLOW, 0.78), kit.flat(GLOW2, 0.78), kit.flat(VIOLET, 0.78)

    # ---- the top and the frame under it
    add("Top", black, chamfer(prism(UP, WING, T0, TOP), width=0.035))
    top = c.body("TopR", chamfer(prism(UP, RETURN, T0, TOP), width=0.035), black)
    lo, li = inward(OUT, 0.02), inward(SUB, 0.04)                 # a liner round the frame, a strip to each edge: with it the top's whole underside is hidden, and costs no texture
    for i in range(len(OUT)):
        j = (i + 1) % len(OUT)
        add("Under", sub, prism(UP, [lo[i], lo[j], li[j], li[i]], T0 - 0.012, T0 + 0.01))
    add("Top", black, box(2.46, 5.985, -1.56, -1.47, T0 + 0.02, TOP - 0.06, e=0.0))            # the floor of the joint between the two modules
    add("Sub", sub, prism(UP, SUB_WING, S0, T0 + 0.004))
    add("SubR", sub, prism(UP, SUB_RETURN, S0 - 0.02, T0 + 0.004))
    for group, glow, edges in (("NeonA", cyan, CYAN_EDGES), ("NeonB", magenta, MAGENTA_EDGES)):
        for i, j in edges:
            add(group, glow, strip(OUT[i], OUT[j], T0 + 0.075, T0 + 0.145, 0.018, 0.05))                       # a line of light in the edge
            add(group, glow, strip(OUT[i], OUT[j], T0 - 0.035, T0 + 0.005, -0.085, 0.205, trim=0.28))          # and one under the lip
    top.seat("Vent_Top", UP, TOP, cutrect(3.92, -2.6, 0.8, 0.7, 0.08), dark, depth=0.04, proud=-0.012)
    c.picture("lit", "Vent_Top", UP, 3.92, -2.6, 0.8, 0.7, "vent-top", depth=TOP - 0.012)
    plates = [
        [(-5.92, 0.55), (-5.55, 0.55), (-5.55, 1.2), (-5.2, 1.52), (-4.2, 1.52), (-4.2, 1.82), (-5.38, 1.82), (-5.92, 1.28)],          # back left
        [(5.92, 0.55), (5.92, 1.28), (5.38, 1.82), (4.2, 1.82), (4.2, 1.52), (5.2, 1.52), (5.55, 1.2), (5.55, 0.55)],                  # back right
        [(-5.92, -1.06), (-5.56, -1.42), (-4.4, -1.42), (-4.4, -1.16), (-5.42, -1.16), (-5.62, -0.96), (-5.62, -0.3), (-5.92, -0.3)],  # front left
        [(3.62, -4.52), (5.56, -4.52), (5.92, -4.16), (5.92, -3.3), (5.62, -3.3), (5.62, -4.05), (5.42, -4.25), (3.62, -4.25)],        # the return's end
        [(1.95, -1.38), (2.38, -1.38), (3.08, -2.08), (3.08, -2.55), (3.42, -2.55), (3.42, -1.95), (2.55, -1.08), (1.95, -1.08)],      # the inner corner
    ]
    for outline in plates:
        add("Armour", armour, bench.plate(UP, outline, TOP - 0.01, TOP + 0.026, 0.012))
    for x, y in ((-5.74, 0.75), (-4.42, 1.67), (5.74, 0.75), (4.42, 1.67), (-5.76, -0.5), (-4.6, -1.29), (5.77, -3.5), (3.85, -4.385), (2.13, -1.23), (3.25, -2.38)):
        add("Bolts", steel, D.bolt(UP, x, y, TOP + 0.022, r=0.05, sides=6))

    # ---- what holds it up: a truss leg at each end, a beam between them, the cabinet, the cable spine
    leg(c, LEGS[0], "NeonA", cyan, metal, armour)
    leg(c, LEGS[1], "NeonB", magenta, metal, armour)
    add("Beam", metal, box(LEGS[0] + 0.1, LEGS[1] - 0.1, 1.25, 1.42, 0.50, 0.86, e=0.02))
    skirt = c.body("Skirt", chamfer(prism(FA, [(-5.4, 2.49), (-5.4, 1.72), (-4.8, 1.20), (4.8, 1.20), (5.4, 1.72), (5.4, 2.49)], -1.36, -1.27), width=0.02), c.t(D.GRAPHITE, 0.10, 0.50), floor=dark)
    skirt.seat("Vent_Skirt", FA, -1.27, cutrect(SEAT, 1.86, 4.4, 0.80, 0.10), dark, depth=0.03, proud=-0.010)   # a grille across the back wall, lit from behind
    c.picture("lit", "Vent_Skirt", FA, SEAT, 1.86, 4.4, 0.80, "vent-skirt", depth=-1.28)
    for sx in (-3.25, 2.45):                                                                                  # and towards the room behind, one each side of the spine
        skirt.seat("Vent_Back", D.FF, 1.36, cutrect(-sx, 1.86, 2.6, 0.80, 0.10), dark, depth=0.03, proud=-0.010)
        c.picture("lit", "Vent_Back", D.FF, -sx, 1.86, 2.6, 0.80, "vent-back", depth=1.35)
    x0, x1, y0, y1 = CAB
    cab = c.body("Cab", box(x0, x1, y0, y1, 0.15, S0 + 0.01, c=0.07, e=0.0), metal, floor=dark)
    add("Leg", sub, box(x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, 0.0, 0.16, e=0.02))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    cab.seat("Vent_Cab", FA, -y0, cutrect(cx, 1.33, 1.56, 1.90, 0.08), dark, depth=0.04, proud=-0.012)        # fans behind a honeycomb, towards the player
    c.picture("lit", "Vent_Cab", FA, cx, 1.33, 1.56, 1.90, "vent-cab", depth=-y0 - 0.012)
    for z in (0.74, 1.86):                                                                                   # two drawers on the side the seat is on
        cab.seat("Drawer", FK, -x0, cutrect(-cy, z, 1.44, 0.92, 0.05), c.t(ARMOUR, 0.20, 0.62), depth=0.03, proud=0.03)
        add("Pulls", steel, chamfer(prism(FK, rect(-cy, z + 0.26, 0.62, 0.07), -x0 + 0.02, -x0 + 0.10), width=0.012))
    cab.line("NeonB", FK, -x0, -cy, 1.30, 1.40, 0.085, magenta)
    c.picture("colour", "Cab", FX, cy, 1.33, y1 - y0, S0 - 0.15, "side", depth=x1, tol=0.02, cos=0.9)
    for k in range(11):                                                                                      # the cable spine: links from the frame to the floor
        z1 = S0 + 0.01 - k * 0.222
        wide = 0.36 if k % 2 == 0 else 0.29
        back = 0.012 * max(0, k - 6) ** 2
        add("Spine", metal if k % 2 == 0 else sub, box(SEAT - wide / 2, SEAT + wide / 2, 1.43 + back + (0.0 if k % 2 == 0 else 0.02), 1.64 + back + (0.0 if k % 2 == 0 else -0.03), z1 - 0.232, z1, e=0.03))
    add("Spine", sub, box(SEAT - 0.30, SEAT + 0.30, 1.45, 2.06, 0.0, 0.07, e=0.03))

    # ---- the rig the screens hang from: two posts clamped to the back edge, a truss rail, a mast, arms
    rx0, rx1, ry0, ry1 = RAIL
    for z0, z1 in ((RZ[0], RZ[0] + 0.07), (RZ[1] - 0.07, RZ[1])):
        add("Rig", metal, box(rx0, rx1, ry0, ry1, z0, z1, e=0.02))
    n = 14
    for i in range(n):
        xa, xb = rx0 + 0.1 + (rx1 - rx0 - 0.2) * i / n, rx0 + 0.1 + (rx1 - rx0 - 0.2) * (i + 1) / n
        xlo, xhi = (xa, xb) if i % 2 == 0 else (xb, xa)
        inset = 0.045 if i % 2 == 0 else 0.062
        add("Rig", metal, prism(FA, [(xlo - 0.04, RZ[0] + 0.06), (xlo + 0.04, RZ[0] + 0.06), (xhi + 0.04, RZ[1] - 0.06), (xhi - 0.04, RZ[1] - 0.06)], -ry1 + inset, -ry0 - inset))
    for px in (-4.3, 3.5):
        add("Rig", steel, lathe(UP, px, 1.70, [(0.068, TOP - 0.02), (0.068, RZ[1] + 0.03), (0.0, RZ[1] + 0.03)], sides=10))
        add("Rig", armour, box(px - 0.20, px + 0.20, 1.50, 1.97, T0 - 0.12, TOP + 0.07, e=0.025))
    add("Rig", metal, box(SEAT - 0.12, SEAT + 0.12, 1.60, 1.80, RZ[0] - 0.04, TOP + 3.70, e=0.025))             # the mast for the upper screen

    # hexagons of light on the rig's right, over the return (each a little nearer or farther than its neighbours)
    hx0, hz0, pitch = 4.55, TOP + 1.95, 0.72
    add("Rig", steel, lathe(UP, 3.5, 1.70, [(0.05, RZ[1]), (0.05, hz0 + 0.12), (0.0, hz0 + 0.12)], sides=8))
    add("Rig", metal, box(3.48, hx0 + 0.9, 1.757, 1.81, hz0 - 0.05, hz0 + 0.05, e=0.0))
    for i, j, glow in ((0, 0, violet), (1, 0, magenta), (0, 1, violet), (1, 1, magenta), (1, -1, cyan), (0, 2, magenta)):
        hxc, hzc = hx0 + (i + j / 2) * pitch, hz0 + j * pitch * 0.866
        off = ((i + 2 * j) % 3) * 0.013
        add("HexBack", shell, prism(FA, hexagon(hxc, hzc, 0.43), -1.76 - off, -1.68 - off))
        add("Lit_Hex", glow, prism(FA, hexagon(hxc, hzc, 0.345), -1.70 - off, -1.664 - off))

    # ---- the screens. The curved one in the middle
    fr0, mcz, mback = curved(c, SEAT, MON_Y, TOP, 4.6, MON_H, "main", "M", bend=32.0, n=5, lift=MON_LIFT)
    hexlight(c, fr0, 0.0, mcz, mback, "NeonA", cyan, r=0.34)
    zc = TOP + MON_LIFT + MON_H / 2
    add("Rig", metal, box(SEAT - 0.22, SEAT + 0.22, MON_Y + 0.20, ry0 + 0.03, zc - 0.16, zc + 0.16, e=0.02))
    # one turned in at each side, on a jointed arm from a post
    dist, sy, yaw, sw, sh, lift = SIDE
    for sign, pic, tag, light, glow, px in ((-1, "left", "L", "NeonA", cyan, -4.3), (1, "right", "R", "NeonB", magenta, 3.5)):
        fr = P.face(SEAT + sign * dist, sy, TOP, sign * yaw)
        back = panel(c, fr, lift + sh / 2, sw, sh, pic, tag, light, glow)
        z = TOP + lift + sh / 2
        a, b, e = Frame(fr.o, fr.n).p(0, 0, back - 0.02), (px, 1.66, z), (SEAT + sign * 4.50, 0.98, z)
        a = (a[0], a[1], z)
        add("Rig", steel, v1.rod(a, e, 0.055, sides=8), v1.rod(e, b, 0.055, sides=8))
        add("Rig", armour, lathe(UP, e[0], e[1], [(0.095, z - 0.10), (0.095, z + 0.10), (0.0, z + 0.10)], sides=8))
        add("Rig", armour, chamfer(prism(fr, rect(0, lift + sh / 2, 0.36, 0.36), back - 0.05, back + 0.012), width=0.02))
    # and one above, leaning down
    t = math.radians(12.0)
    up = Frame((SEAT, MON_Y + 0.12, TOP + MON_LIFT + MON_H + 0.14 + 0.675), (0, -math.cos(t), -math.sin(t)), up=(0, -math.sin(t), math.cos(t)))
    panel(c, up, 0.0, 4.2, 1.35, "top", "T", "NeonB", magenta)
    add("Rig", metal, box(SEAT - 0.20, SEAT + 0.20, MON_Y + 0.26, 1.63, up.o.z - 0.20, up.o.z + 0.20, e=0.02))

    # ---- on the main wing: mat, keyboard and rest, mouse, a sound bar under the screen, a can on its coaster
    P.mat(c, SEAT, -0.18, TOP, 5.6, 1.76, pic="mat", paint=c.t(D.FELT, 0.30, 0.70), r=0.08, edge=("G_Lit_MatRim", violet))
    c.job("lit", lambda p: sweep_x(p, "G_Lit_MatRim", SEAT - 2.85, SEAT + 2.85))
    P.keyboard(c, SEAT - 0.5, -0.10, TOP + 0.03, w=4.0, d=1.2, layout="full", pic="keys", lit=True, case=c.t(D.GRAPHITE, 0.12, 0.52), caps=kit.flat(D.BLACK, 0.6), front=0.10, back=0.26)
    add("G_Rest", c.t(PAD, 0.45, 0.95), chamfer(box(SEAT - 2.48, SEAT + 1.48, -1.02, -0.74, TOP + 0.02, TOP + 0.17, e=0.04), width=0.03, where=D.at(UP, TOP + 0.17)))
    P.mouse(c, SEAT + 2.20, -0.25, TOP + 0.03, yaw=-5, body=c.t(D.GRAPHITE, 0.55, 0.95), accent=cyan, wheel=kit.flat(D.RUBBER, 0.9), light="NeonA_Mouse")
    add("G_Bar", shell, box(SEAT - 1.30, SEAT + 1.30, 0.60, 0.88, TOP - 0.01, TOP + 0.33, c=0.05, e=0.0))
    add("G_BarFace", dark, prism(FA, rect(SEAT, TOP + 0.175, 2.36, 0.21), -0.61, -0.588))
    c.picture("lit", "G_BarFace", FA, SEAT, TOP + 0.175, 2.36, 0.21, "bar", depth=-0.588, tol=0.01, cos=0.9)
    microphone(c, cyan)
    add("G_Lit_Coaster", violet, prism(UP, ngon(3.05, -0.62, 0.32, 6), TOP - 0.01, TOP + 0.03))
    add("G_Can", c.t(VIOLET, 0.0, 1.0), lathe(UP, 3.05, -0.62, [(0.17, TOP + 0.02), (0.19, TOP + 0.06), (0.19, TOP + 0.70), (0.15, TOP + 0.77), (0.0, TOP + 0.77)], sides=12))
    add("G_CanTop", c.t(D.ALU, 0.5, 0.95), lathe(UP, 3.05, -0.62, [(0.135, TOP + 0.76), (0.135, TOP + 0.785), (0.0, TOP + 0.785)], sides=12))

    # ---- on the return: the console, the headset on its stand, the controller in its dock
    kx, ky = CONSOLE
    fs = P.side(kx, ky, TOP, 90.0)                                                          # it faces the seat: its low edge is towards -x
    add("G_Console", shell, chamfer(prism(fs, ccw([(-0.55, -0.01), (0.55, -0.01), (0.55, 0.56), (0.38, 0.64), (-0.55, 0.17)]), -0.85, 0.85), width=0.025))
    sl = slope(fs, -0.55, 0.17, 0.38, 0.64)
    add("G_Macro", dark, prism(sl, rect(-0.34, -0.06, 0.84, 0.60), -0.01, 0.032))
    c.picture("lit", "G_Macro", sl, -0.34, -0.06, 0.84, 0.60, "macro", depth=0.032, tol=0.01, cos=0.9)
    add("G_ScreenC", dark, prism(sl, rect(0.42, 0.14, 0.60, 0.34), -0.01, 0.02))
    c.picture("lit", "G_ScreenC", sl, 0.42, 0.14, 0.60, 0.34, "con", depth=0.02, tol=0.01, cos=0.9)
    for x in (0.27, 0.57):
        add("G_Dials", c.t(D.ALU, 0.35, 0.90), knob(sl, x, -0.24, -0.01, 0.10, 0.11, sides=12))
    add("NeonB_Console", magenta, prism(fs, rect(-0.552, 0.075, 0.03, 0.05), -0.74, 0.74))

    hx, hy = HEADSET
    hs = Frame((hx, hy, TOP), (-1, 0, 0))                                                   # p(across, up, towards the seat)
    add("G_Stand", steel, lathe(UP, hx, hy, [(0.42, TOP - 0.01), (0.42, TOP + 0.06), (0.32, TOP + 0.11), (0.075, TOP + 0.15), (0.075, TOP + 2.30), (0.0, TOP + 2.30)], sides=12))
    add("G_Stand", steel, chamfer(prism(hs, rect(0, 2.24, 0.62, 0.12), -0.15, 0.15), width=0.025))
    band = arc(0, 1.72, 0.64, -12, 192, 12) + arc(0, 1.72, 0.56, 192, -12, 12)
    add("G_Headset", shell, prism(hs, band, -0.10, 0.10))
    add("G_HeadPad", c.t(PAD, 0.45, 0.95), prism(hs, arc(0, 1.72, 0.565, 50, 130, 6) + arc(0, 1.72, 0.51, 130, 50, 6), -0.125, 0.125))
    for sign in (-1, 1):
        cup = Frame(tuple(hs.p(sign * 0.50, 1.56, 0.0)), tuple(hs.r * sign))
        add("G_Headset", shell, lathe(cup, 0, 0, [(0.28, 0.0), (0.34, 0.055), (0.34, 0.21), (0.265, 0.265), (0.0, 0.265)], sides=12))
        add("NeonB_Cup", magenta, ring(cup, ngon(0, 0, 0.23, 12), ngon(0, 0, 0.16, 12), 0.24, 0.282))
        pad = Frame(tuple(hs.p(sign * 0.515, 1.56, 0.0)), tuple(hs.r * -sign))
        add("G_HeadPad", c.t(PAD, 0.45, 0.95), lathe(pad, 0, 0, [(0.31, -0.03), (0.31, 0.07), (0.22, 0.105), (0.0, 0.105)], sides=12))

    dx, dy, dyaw = DOCK
    k = 1.25
    fd = P.side(dx, dy, TOP, dyaw)
    add("G_Dock", shell, chamfer(prism(fd, ccw([(-0.375, -0.01), (0.375, -0.01), (0.375, 0.425), (0.15, 0.475), (-0.375, 0.125)]), -0.52, 0.52), width=0.025))
    add("G_Lit_Dock", cyan, prism(fd, rect(-0.377, 0.055, 0.03, 0.05), -0.43, 0.43))
    sd = slope(fd, -0.375, 0.125, 0.15, 0.475)
    shape = [(-0.48, 0.12), (-0.44, -0.22), (-0.34, -0.32), (-0.22, -0.27), (-0.14, -0.08), (0.14, -0.08), (0.22, -0.27), (0.34, -0.32), (0.44, -0.22), (0.48, 0.12),
             (0.42, 0.25), (0.20, 0.31), (-0.20, 0.31), (-0.42, 0.25)]
    add("G_Pad", c.t(PADWHITE, 0.30, 0.95), chamfer(prism(sd, [(x * k, y * k) for x, y in shape], -0.01, 0.19), width=0.03, where=D.at(sd, 0.19)))
    c.picture("colour", "G_Pad", sd, 0.0, 0.0, 0.96 * k, 0.62 * k, "pad", depth=0.19, tol=0.01, cos=0.9)
    for x in (-0.24, 0.24):
        add("G_Sticks", kit.flat(D.RUBBER, 0.9), lathe(sd, x, 0.025, [(0.08, 0.18), (0.08, 0.235), (0.105, 0.255), (0.0, 0.255)], sides=10))
    return c.done()


def sweep_x(p, group, x0, x1):
    """Paint a lit part with the sweep, cyan to violet to magenta, across x."""
    if not D.has(p, group):
        return
    m = p.part(group)
    t = np.clip((p.P[..., 0][m] - x0) / (x1 - x0), 0.0, 1.0)
    stops = np.array([[0.16, 0.90, 1.0], [0.59, 0.36, 1.0], [1.0, 0.24, 0.78]])
    lo = stops[0] + (stops[1] - stops[0]) * np.clip(t * 2, 0, 1)[:, None]
    p.colour[m] = np.where((t > 0.5)[:, None], stops[1] + (stops[2] - stops[1]) * np.clip(t * 2 - 1, 0, 1)[:, None], lo)


def paint(p, c):
    jp = D.jp
    top = D.part(p, "Top", "TopR")
    armour = D.part(p, "Armour", "Bolts", "Pulls", "Drawer")
    metal = D.part(p, "Leg", "Beam", "Rig", "Cab", "Spine", "Skirt", "G_Stand", "G_Dials", "G_Kb")
    soft = D.part(p, "G_Rest", "G_HeadPad")

    # what things are made of
    p.vary(top, 0.035, 1.4, seed=3)
    up = p.facing((0, 0, 1), 0.8)
    jp.seam(p, top & up & (p.P[..., 1] > -1.0), p.P[..., 0], -3.42, width=0.012, depth=0.5)
    p.vary(armour, 0.025, 1.1, seed=5)                              # (no brushing: at this desk's size its streaks are finer than a texel, and turn to blotches)
    p.vary(metal, 0.02, 1.6, seed=6)
    if soft.any():                                                 # (no leather grain either, for the same reason: a soft, even surface)
        p.vary(soft, 0.03, 0.9, seed=4)
    can = D.part(p, "G_Can")
    if can.any():                                                  # the can: a pale band round its middle, dark at its foot
        z = p.P[..., 2] - TOP
        p.add(can, (1.0, 1.0, 1.0), 0.55 * jp.smooth(0.30, 0.32, z) * (1.0 - jp.smooth(0.46, 0.48, z)))
        p.add(can, (0.0, 0.0, 0.0), 0.45 * (1.0 - jp.smooth(0.10, 0.12, z)))
    D.jobs(p, c, "colour")

    # light and shadow; only the armour's edges catch any light
    D.shade(p, occlusion=0.74, light=0.20, edge=0.08)
    p.edges(0.018, 0.14, mask=armour, colour=(0.82, 0.92, 1.0))

    # what is lit
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    edge = np.where(np.isfinite(p.edge), p.edge, 1.0)
    for name, hot in (("NeonA*", (0.85, 1.0, 1.0)), ("NeonB*", (1.0, 0.86, 1.0))):
        m = D.part(p, name)
        if m.any():
            p.add(m, hot, 0.30 * (1.0 - jp.smooth(0.0, 0.03, edge)))

    hexes = D.part(p, "Lit_Hex")
    if hexes.any():                                                # a hexagon of light is brightest in its middle
        p.add(hexes, (1.0, 1.0, 1.0), 0.26 * jp.smooth(0.02, 0.30, edge))
    # and its light falls on what is near: cyan from the wing, magenta from the return, the screens' on the desk before them
    shown = D.part(p, "Vent*", "G_Macro", "G_BarFace", "G_Keys")
    rest = ~(lit | shown)
    a, b = D.part(p, "NeonA*", "G_Lit_Dock"), D.part(p, "NeonB*")
    for src, col, seed in ((a, (0.20, 0.88, 1.0), 3), (b, (1.0, 0.22, 0.80), 5)):
        p.spill(src, col, radius=0.42, amount=0.34, onto=rest, points=1400, seed=seed)
        p.spill(src, col, radius=0.11, amount=0.34, onto=rest, points=1400, seed=seed + 1)
    screens = D.part(p, "G_Screen*")
    p.spill(screens, (0.62, 0.50, 1.0), radius=1.0, amount=0.16, onto=rest & D.part(p, "Top", "TopR", "G_Mat", "G_Kb", "G_Rest", "G_Bar", "G_Mouse", "Armour"), points=900, seed=7)
    p.spill(D.part(p, "G_Lit_Kb", "G_Lit_MatRim"), (0.60, 0.40, 1.0), radius=0.16, amount=0.30, onto=rest & D.part(p, "G_Kb", "G_Mat", "Top", "G_Rest"), points=700, seed=9)
    p.spill(D.part(p, "Vent_Top"), (0.80, 0.34, 1.0), radius=0.30, amount=0.30, onto=rest & D.part(p, "TopR", "G_Stand", "G_Console"), points=300, seed=11)
    p.spill(D.part(p, "Vent_Cab"), (0.90, 0.36, 1.0), radius=0.35, amount=0.25, onto=rest & D.part(p, "Cab", "Leg", "Sub", "SubR"), points=300, seed=12)
    p.spill(D.part(p, "G_Lit_Coaster"), (0.62, 0.42, 1.0), radius=0.22, amount=0.32, onto=rest & D.part(p, "Top", "G_Can"), points=200, seed=15)
    p.spill(hexes, (0.86, 0.36, 1.0), radius=0.9, amount=0.22, onto=rest & D.part(p, "Top", "Armour", "Rig", "HexBack", "G_Mon"), points=500, seed=14)
    p.spill(D.part(p, "Vent_Skirt"), (0.62, 0.42, 1.0), radius=0.40, amount=0.25, onto=rest & D.part(p, "Skirt", "Sub", "Beam"), points=400, seed=13)
