"""Counter set tier 10 (C77): the cosmic kitchen's units.

Six modules in one asset, each its own mesh, sharing one texture: midnight-indigo enamel sown with
stars, a constellation inlaid in gold that runs from one module to the next (it crosses every
join at the same height, so any two neighbours meet), gold crescent pulls that make a full moon
of each pair of doors, a worktop of polished night stone with a gold edge, a gold rail at the
foot, and an upstand of stars under a gold cap.

    Straight  x = 0    a two-door cupboard
    Drawers   x = 6    a bank of three drawers
    Sink      x = 12   a gold crater bowl in the night stone, a comet-tail tap (three tails, one head), gold rays for a drainer; a panel over two doors
    Prep      x = 18   a drawer over two doors; a slab of moonstone let into the worktop
    Corner    x = 24   2.6 x 2.6, the inside corner of an L
    End       x = 30   1.3 wide, open shelves of star jars (lanterns of star-fire in gold) and a stack of pearl plates

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a wall clock, a gold sunburst round a dial of the moon's eight phases, drawn apart at
x = -5 at the height it hangs.
"""
import math
import sys

import numpy as np

import oven_t10 as O
import props_v1 as H
from oven_t10 import FIRE, GOLDC, INDIGO, LZ, MOON, NIGHT, NOSE, SHADOW, TOP, UNDER, ball, circle, crescent, pointer, star
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-10-v1", "COUNTER10", 6.2
NEON = {"A": (255, 190, 80)}
FACE, FRONT = -2.50, -2.57                                       # the carcass's front, the doors' front
F0, F1 = 0.44, 2.94                                              # the fronts, bottom to top
WALL, CAP = 3.90, 0.075                                          # the top of the upstand; its gold cap
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
BOWL = (X["Sink"] - 0.72, -1.28, 0.84)                           # the sink's bowl: middle, radius
BLOCK = (X["Prep"], -1.06, 2.9, 1.6)                             # the moonstone
CL = X["Corner"] - 1.3                                           # the corner's second wall
CLOCK = (-5.0, 5.0)                                              # the clock's middle
CRATERS = [(-0.95, 0.30, 0.26), (-0.30, -0.42, 0.15), (0.25, 0.28, 0.20), (0.95, -0.30, 0.24), (-1.12, -0.45, 0.10), (0.62, -0.50, 0.08), (-0.32, 0.50, 0.09), (1.15, 0.42, 0.11), (0.10, -0.18, 0.07)]   # on the moonstone: dx, dy, radius
PHASES = (0.5, 0.625, 0.75, 0.875, 0.0, 0.125, 0.25, 0.375)      # clockwise from the top
JARS = [(-0.28, 0.34, F0, 0.22, 0.62), (0.28, 0.44, F0, 0.165, 0.44), (-0.27, 0.36, 2.16, 0.18, 0.50), (0.26, 0.40, 2.16, 0.20, 0.60)]   # dx, in from the face, z, radius, height
LINES = {"Straight": [(-2.0, LZ), (-1.30, 1.98), (-0.62, 1.22), (0.35, 0.92), (1.08, 1.52), (2.0, LZ)],
         "Drawers": [(-2.0, LZ), (-1.32, 2.02), (-0.80, 1.52), (0.86, 1.50), (1.36, 2.06), (2.0, LZ)],
         "Sink": [(-2.0, LZ), (-1.38, 2.00), (-0.82, 1.20), (0.0, 0.86), (0.92, 1.26), (1.42, 1.96), (2.0, LZ)],
         "Prep": [(-2.0, LZ), (-1.45, 1.14), (-0.66, 0.82), (0.70, 1.30), (1.34, 0.92), (2.0, LZ)]}
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(BLOCK[0], BLOCK[1], TOP + 0.016), yaw=0.0, note="COUNTER10_Prep: a chopping board (2.6 x 1.7), on the moonstone"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], 2.40), yaw=0.0, note="COUNTER10_Sink: the bowl's floor (round, 1.65 across inside)"),
          "Drainer": dict(at=(X["Sink"] + 1.15, -1.35, TOP), yaw=0.0, note="COUNTER10_Sink: the rays beside the bowl (1.4 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.35, TOP), yaw=0.0, note="COUNTER10_Straight: the middle of its worktop")}
WEIGHTS = {"*_Top*": 1.2, "*_Door": 1.4, "*_Block": 1.2, "Sink_Bowl": 0.8, "*Back": 0.2, "*_Upstand*": 0.9, "End_Carcass": 0.8, "*_Carcass": 0.45, "*_Plinth": 0.2,
           "*_Rail": 0.35, "ClockFace": 2.0, "ClockRays": 0.8, "Neon*": 0.15}
INFO = dict(tier=10, name="Cosmic kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "The gold constellation crosses every join 1.60 above the floor. COUNTER10_NeonGlowA is the star jars on the end shelves. "
                  "The main mesh COUNTER10 is a wall clock (a gold sunburst, a dial of moon phases), 2.1 across, drawn 5 studs to the left of the origin with its middle 5.0 above the floor.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]


def nose(x0, x1, back=-1.95):
    """The front of a worktop from `back` forward, rolled over at its edge."""
    pts = [(back, UNDER), (back, TOP)]
    for i in range(7):
        a = math.radians(90 + 180 * i / 6)
        pts.append((NOSE + 0.09 + 0.09 * math.cos(a), (TOP + UNDER) / 2 + 0.09 * math.sin(a)))
    pts.append((FACE, UNDER))                                    # so that the part of the underside that lies on the carcass is a face of its own, and goes
    return prism(FX, pts, x0, x1)


def taper(a, b, r0, r1, sides=8):
    """A round bar from a to b that swells from r0 to r1."""
    a, b = np.array(a, float), np.array(b, float)
    n = b - a
    length = float(np.linalg.norm(n))
    n /= length
    ref = np.array([0.0, 0.0, 1.0]) if abs(n[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    right = np.cross(ref, n)
    right /= np.linalg.norm(right)
    return lathe(Frame(tuple(a), tuple(n), up=tuple(np.cross(n, right))), 0, 0, [(r0, 0.0), (r1, length)], sides=sides, soft=True)


def tail(p0, p1, p2, r0, r1, n=6, sides=8):
    """A comet's tail: a bar along the curve from p0 by p1 to p2, swelling as it goes."""
    p0, p1, p2 = (np.array(q, float) for q in (p0, p1, p2))
    pts = [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2 for t in (k / n for k in range(n + 1))]
    out = []
    for k in range(n):
        a, b = pts[k], pts[k + 1]
        ra, rb = r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n
        over = (b - a) / np.linalg.norm(b - a) * rb * 0.35
        out.append(taper(a, b + over, ra, rb, sides=sides))
    return out


def make():
    c = H.Asset(MOD)
    add = c.add
    indigo, inner, up_ = kit.tone(INDIGO, 0.34, UNDER, a=0.22, b=0.72), kit.tone(INDIGO, 0.34, UNDER, a=0.10, b=0.45), kit.tone(INDIGO, TOP, WALL, a=0.16, b=0.55)
    stone, gold_, dark = kit.flat(NIGHT, 0.5), kit.flat(GOLDC, 0.7), kit.flat(SHADOW, 0.5)
    pearl, fire = kit.flat(MOON, 0.9), kit.flat(FIRE, 0.95)
    c.fronts = []

    # How the parts of a module meet: parts either meet exactly, face to face, or one stands a little way into the other.
    # The worktop is two pieces (a slab, and its rolled front from y = -1.95) so that the slab's underside is
    # wholly covered and takes no texture.
    def shell(L, cx, w, top=True, carcass=True):
        """What every module has: kickboard, carcass, gold foot rail, worktop, upstand."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Plinth", dark, box(x0 + 0.05, x1 - 0.05, -2.34, -0.05, 0.0, 0.37, e=0.0))
        if carcass:
            add(f"{L}_Carcass", indigo, box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0))
        add(f"{L}_Rail", gold_, chamfer(box(x0 + 0.012, x1 - 0.012, FACE - 0.055, FACE + 0.03, 0.322, 0.425, e=0.0), width=0.012))
        if top:
            add(f"{L}_Top", stone, box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0))
            add(f"{L}_TopNose", stone, nose(x0, x1))
        add(f"{L}_Upstand", up_, box(x0, x1, -0.144, -0.09, TOP, WALL, e=0.0))
        add(f"{L}_UpstandBack", up_, box(x0, x1, -0.09, -0.03, TOP, WALL, e=0.0))        # the wall side: its own part, with little texture
        return x0, x1

    def front(L, x0, x1, z0, z1):
        add(f"{L}_Door", indigo, chamfer(box(x0, x1, FRONT, FACE + 0.03, z0, z1, e=0.0), width=0.025))
        c.fronts.append((L, x0, x1, z0, z1))

    def bar(L, cx, z, half=0.52):
        """A gold bar on two posts, ending in a bead at each end."""
        for px in (cx - half + 0.12, cx + half - 0.12):
            add(f"{L}_Post", gold_, lathe(FA, px, z, [(0.05, -FRONT - 0.005), (0.036, -FRONT + 0.08), (0.0, -FRONT + 0.08)], sides=8))
        yr = FRONT - 0.07
        add(f"{L}_Pull", gold_, v1.rod((cx - half, yr, z), (cx + half, yr, z), 0.04, sides=8))
        for px in (cx - half, cx + half):
            add(f"{L}_Pull", gold_, ball((px, yr, z), 0.065, sides=8, n=4))

    def doors(L, cx, z0, z1):
        """Two doors; their pulls are the two halves of a moon."""
        front(L, cx - 1.95, cx - 0.03, z0, z1)
        front(L, cx + 0.03, cx + 1.95, z0, z1)
        for s, turn in ((-1, 0), (1, 180)):
            add(f"{L}_Pull", gold_, chamfer(prism(FA, crescent(cx + s * 0.30, z1 - 0.50, 0.23, turn=turn), -FRONT - 0.012, -FRONT + 0.065), width=0.018))

    # Straight: two doors
    cx = X["Straight"]
    shell("Straight", cx, 4.0)
    doors("Straight", cx, F0, F1)

    # Drawers: a shallow drawer over two deep ones
    cx = X["Drawers"]
    shell("Drawers", cx, 4.0)
    for z0, z1 in ((2.32, F1), (1.38, 2.27), (F0, 1.33)):
        front("Drawers", cx - 1.95, cx + 1.95, z0, z1)
        bar("Drawers", cx, z1 - 0.20 if z1 - z0 > 0.7 else (z0 + z1) / 2)

    # Sink: a gold crater bowl cut through the night stone and into the slab below; a comet for a tap, a star to turn it
    cx = X["Sink"]
    x0, x1 = shell("Sink", cx, 4.0, top=False, carcass=False)
    bx, by, br = BOWL
    hole = circle(bx, by, br, 28)
    top = c.body("Sink_Top", box(x0, x1, -2.30, 0.0, UNDER, TOP, e=0.0), stone, floor=gold_)
    top.pocket(UP, TOP, hole, depth=0.30)
    add("Sink_TopNose", stone, nose(x0, x1, back=-2.30))
    slab = c.body("Sink_Bowl", box(x0, x1, FACE, 0.0, 2.30, UNDER, e=0.0), indigo, floor=gold_)
    slab.pocket(UP, UNDER, hole, depth=0.65)
    add("Sink_Carcass", indigo, box(x0, x1, FACE, 0.0, 0.34, 2.30, e=0.0))
    add("Sink_Lip", gold_, ring(UP, circle(bx, by, br + 0.11, 28), circle(bx, by, br - 0.02, 28), TOP - 0.012, TOP + 0.04))
    add("Sink_Plug", gold_, lathe(UP, bx, by, [(0.15, 2.36), (0.15, 2.40), (0.0, 2.40)], sides=12))
    head = (bx, -1.00, TOP + 0.74)
    add("Sink_Tap", gold_, lathe(UP, bx, -0.30, [(0.36, TOP - 0.012), (0.36, TOP + 0.03), (0.30, TOP + 0.05), (0.0, TOP + 0.05)], sides=16))
    add("Sink_Tap", gold_, *tail((bx, -0.30, TOP + 0.02), (bx, -0.24, TOP + 1.02), head, 0.045, 0.095))
    for s in (-1, 1):
        add("Sink_Tap", gold_, *tail((bx + s * 0.22, -0.26, TOP + 0.02), (bx + s * 0.20, -0.20, TOP + 0.78 + s * 0.05), (head[0], head[1], head[2] + s * 0.025), 0.022, 0.055 - s * 0.006, sides=6))
    add("Sink_Tap", gold_, ball(head, 0.135, sides=12, n=6))
    add("Sink_Tap", gold_, lathe(Frame((head[0], head[1] - 0.02, head[2] - 0.08), (0, 0, -1), up=(0, 1, 0)), 0, 0, [(0.065, 0.0), (0.05, 0.13), (0.0, 0.13)], sides=8))
    hx = bx + 0.62
    add("Sink_Turn", gold_, lathe(UP, hx, -0.34, [(0.09, TOP - 0.012), (0.09, TOP + 0.04), (0.045, TOP + 0.07), (0.045, TOP + 0.24), (0.0, TOP + 0.24)], sides=10))
    add("Sink_Turn", gold_, prism(UP, star(hx, -0.34, 0.17, points=4, waist=0.36, turn=45), TOP + 0.20, TOP + 0.26))
    front("Sink", cx - 1.95, cx + 1.95, 2.32, F1)                           # a panel where a drawer cannot be
    doors("Sink", cx, F0, 2.27)

    # Prep: a drawer over two doors; a slab of moonstone let into the worktop
    cx = X["Prep"]
    x0, x1 = shell("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0), stone)
    top.seat("Prep_Block", UP, TOP, kit.rrect(BLOCK[0], BLOCK[1], BLOCK[2], BLOCK[3], 0.20, 4), pearl, depth=0.06, proud=0.016)
    add("Prep_TopNose", stone, nose(x0, x1))
    front("Prep", cx - 1.95, cx + 1.95, 2.32, F1)
    bar("Prep", cx, 2.63)
    doors("Prep", cx, F0, 2.27)

    # Corner: a square of worktop in the angle of two walls; plain where its neighbours stand
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", dark, box(x0 + 0.05, x1 - 0.26, -2.34, -0.05, 0.0, 0.37, e=0.0))
    add("Corner_Carcass", indigo, box(x0, x1, -2.6, 0.0, 0.34, UNDER, e=0.0))
    add("Corner_Top", stone, box(x0, x1, -2.6, 0.0, UNDER, TOP, e=0.0))
    add("Corner_Upstand", up_, box(x0, x1, -0.144, -0.09, TOP, WALL, e=0.0))
    add("Corner_UpstandBack", up_, box(x0, x1, -0.09, -0.03, TOP, WALL, e=0.0))
    add("Corner_UpstandL", up_, box(x0 + 0.09, x0 + 0.144, -2.6, -0.144, TOP, WALL, e=0.0))
    add("Corner_UpstandLBack", up_, box(x0 + 0.03, x0 + 0.09, -2.6, -0.144, TOP, WALL, e=0.0))

    # End: open shelves edged in gold; star jars, and a stack of pearl plates
    cx = X["End"]
    x0, x1 = shell("End", cx, 1.3, carcass=False)
    body = c.body("End_Carcass", box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0), indigo, floor=inner)
    body.pocket(FA, -FACE, rect(cx, (F0 + F1) / 2, 1.14, F1 - F0), depth=2.30)
    for z in (1.25, 2.10):
        add("End_Shelf", indigo, box(cx - 0.60, cx + 0.60, FACE + 0.03, -0.17, z, z + 0.06, e=0.0))
        add("End_Edge", gold_, box(cx - 0.56, cx + 0.56, FACE + 0.012, FACE + 0.06, z - 0.014, z + 0.074, e=0.0))
    for dx, dy, z, r, h in JARS:
        jx, jy = cx + dx, FACE + dy
        add("End_JarFoot", gold_, lathe(UP, jx, jy, [(r + 0.025, z - 0.01), (r + 0.025, z + 0.05), (0.0, z + 0.05)], sides=12))
        add("NeonA_Jar", fire, lathe(UP, jx, jy, [(r, z + 0.04), (r, z + 0.66 * h), (r * 0.64, z + 0.84 * h), (0.0, z + 0.84 * h)], sides=12))
        add("End_JarLid", gold_, lathe(UP, jx, jy, [(r * 0.70, z + 0.82 * h), (r * 0.70, z + 0.93 * h), (r * 0.30, z + h), (0.0, z + h)], sides=12))
    z = 1.30
    prof = [(0.0, z)]
    for i in range(5):                                                   # five plates in a stack
        z0 = z + i * 0.07
        prof += [(0.20, z0), (0.42, z0 + 0.05), (0.42, z0 + 0.075), (0.30, z0 + 0.06)]
    prof += [(0.18, z + 0.34), (0.0, z + 0.34)]
    add("End_Plates", pearl, lathe(UP, cx, FACE + 0.56, prof, sides=16))

    # the main mesh, apart from the modules: a wall clock, a gold sunburst round a dial of the moon's phases
    sx, sz = CLOCK
    add("ClockRays", gold_, prism(FA, star(sx, sz, 1.05, points=12, waist=0.72), 0.0, 0.055))
    add("Clock", gold_, ring(FA, circle(sx, sz, 0.82, 36), circle(sx, sz, 0.64, 36), 0.03, 0.17))
    add("ClockFace", indigo, lathe(FA, sx, sz, [(0.66, 0.04), (0.66, 0.125), (0.0, 0.125)], sides=36))
    add("ClockHand", gold_, prism(FA, pointer(sx, sz, 0.40, 305, 0.030), 0.115, 0.150))
    add("ClockHand", gold_, prism(FA, pointer(sx, sz, 0.56, 62, 0.022), 0.14, 0.170))
    add("ClockHand", gold_, lathe(FA, sx, sz, [(0.07, 0.115), (0.07, 0.185), (0.0, 0.195)], sides=10))
    add("ClockMoon", pearl, ball((sx, -0.07, sz - 1.10), 0.10, sides=10, n=5))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)

    # night stone on top; its rolled front edge is gold
    tops = H.part(p, "*_Top*")
    O.night(p, tops, seed=4)
    O.gold(p, H.part(p, "*_TopNose") & (y < NOSE + 0.095))
    # enamel: indigo and stars; a fine gold line round each front; the constellation, from join to join
    doors = H.part(p, "*_Door")
    O.enamel(p, H.part(p, "*_Carcass", "Sink_Bowl", "End_Shelf") | doors, seed=7)
    for L, x0, x1, z0, z1 in c.fronts:
        m = H.part(p, f"{L}_Door") & (x > x0 - 0.01) & (x < x1 + 0.01) & (z > z0 - 0.01) & (z < z1 + 0.01) & fwd
        if m.any():
            d = np.minimum(np.minimum(x[m] - x0, x1 - x[m]), np.minimum(z[m] - z0, z1 - z[m]))
            line = np.clip((0.009 - np.abs(d - 0.10)) / 0.006 + 0.5, 0, 1)[:, None]
            p.colour[m] = p.colour[m] * (1 - line) + O.goldmix(0.55 + 0.25 * np.sin((x[m] + z[m]) * 3.0)) * line
    for L, pts in LINES.items():
        m = H.part(p, f"{L}_Door", f"{L}_Carcass") & fwd
        O.inlay(p, m, x, z, [(X[L] + dx, dz) for dx, dz in pts])
    # the upstand: a darker sky, smaller stars, under a gold cap
    ups = H.part(p, "*_Upstand*")
    p.vary(ups, 0.02, 1.2, seed=9)
    O.nebula(p, ups, seed=12, amount=0.12)
    O.starfield(p, ups & (z < WALL - CAP - 0.03), cell=0.34, density=0.55, seed=11, size=1.15)
    O.gold(p, ups & (z > WALL - CAP))
    # the crater bowl: gold, darker as it deepens, rings on its floor; the plughole; gold rays for a drainer
    bx, by, br = BOWL
    q = np.hypot(x - bx, y - by)
    bowl = (H.part(p, "Sink_Top") & (q < br + 0.01) & (z < TOP - 0.004)) | (H.part(p, "Sink_Bowl") & (q < br + 0.01) & (z > 2.30))
    O.gold(p, bowl)
    if bowl.any():
        depth = 0.62 + 0.38 * np.clip((z[bowl] - 2.37) / 0.83, 0, 1)
        ripple = np.where(z[bowl] < 2.39, 1.0 - 0.14 * (np.sin(q[bowl] * 30.0) > 0.55), 1.0)
        p.colour[bowl] = np.clip(p.colour[bowl] * (depth * ripple)[:, None], 0, 1)
    rays = H.part(p, "Sink_Top") & up & (x > bx + br + 0.22) & (y > -2.22) & (y < -0.42) & (z > TOP - 0.004)
    if rays.any():
        a, r = np.degrees(np.arctan2(y[rays] - by, x[rays] - bx)), q[rays]
        k = a / 7.5
        off = np.abs(k - np.round(k)) * np.radians(7.5) * r
        line = (np.clip((0.013 - off) / 0.008 + 0.5, 0, 1) * (np.abs(a) < 32) * (r < 2.62))[:, None]
        p.colour[rays] = p.colour[rays] * (1 - line) + O.goldmix(np.full(int(rays.sum()), 0.62)) * line
    # moonstone: pearl, its seas a little greyer, a gold line round it
    block = H.part(p, "Prep_Block")
    if block.any():
        P = p.P[block]
        col = np.array([0.74, 0.75, 0.76])[None, :] * (0.96 + 0.08 * jp.noise(P, 0.9, 5))[:, None]
        for dx, dy, r in CRATERS:                                       # craters: a darker floor, a rim lit on one side and shaded on the other
            ux, uy = P[:, 0] - BLOCK[0] - dx, P[:, 1] - BLOCK[1] - dy
            q = np.hypot(ux, uy)
            col[q < r] = col[q < r] * np.array([0.80, 0.83, 0.90])[None, :]
            rim = np.abs(q - r) < 0.016
            side = np.clip(0.5 + 0.5 * (ux[rim] * 0.6 + uy[rim] * 0.8) / r, 0, 1)[:, None]
            col[rim] = np.array([0.50, 0.53, 0.62])[None, :] * (1 - side) + np.array([0.96, 0.95, 0.90])[None, :] * side
        d = np.minimum(BLOCK[2] / 2 - np.abs(P[:, 0] - BLOCK[0]), BLOCK[3] / 2 - np.abs(P[:, 1] - BLOCK[1]))
        rim = (d < 0.05) & (P[:, 2] > TOP)
        col[rim] = O.goldmix(np.full(int(rim.sum()), 0.66))
        p.colour[block] = np.clip(col, 0, 1)
    # the end shelves: a deep sky inside
    inside = H.part(p, "End_Carcass") & (np.abs(x - X["End"]) < 0.58) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > FACE + 0.02)
    p.fill(inside, (0.035, 0.05, 0.16))
    O.starfield(p, inside, cell=0.30, density=0.45, seed=21, size=1.1)
    plates = H.part(p, "End_Plates")
    p.fill(plates, (0.95, 0.93, 0.86))
    rim = plates & (np.hypot(x - X["End"], y - (FACE + 0.56)) > 0.385)
    O.gold(p, rim)
    # the clock: a dial of dark sky, the eight phases on a gold orbit, twelve gold marks
    sx, sz = CLOCK
    face = H.part(p, "ClockFace")
    p.fill(face, (0.045, 0.07, 0.22))
    dial = face & fwd
    if dial.any():
        r = np.hypot(x[dial] - sx, z[dial] - sz)
        a = np.degrees(np.arctan2(x[dial] - sx, z[dial] - sz))
        col = p.colour[dial] * (1.25 - 0.55 * r / 0.66)[:, None]
        orbit = np.abs(r - 0.43) < 0.007
        mark = (r > 0.575) & (r < 0.625) & (np.abs(a / 30.0 - np.round(a / 30.0)) * np.radians(30) * r < 0.014)
        gilt = orbit | mark
        col[gilt] = O.goldmix(np.full(int(gilt.sum()), 0.66))
        p.colour[dial] = np.clip(col, 0, 1)
        for k, ph in enumerate(PHASES):
            t = math.pi / 2 - 2 * math.pi * k / 8
            O.moon(p, dial, x, z, sx + 0.43 * math.cos(t), sz + 0.43 * math.sin(t), 0.088, ph)
    p.fill(H.part(p, "ClockMoon"), (0.96, 0.94, 0.86))
    metal = H.part(p, "*_Rail", "*_Pull", "*_Post", "Sink_Lip", "Sink_Plug", "Sink_Tap", "Sink_Turn", "End_Edge", "End_JarFoot", "End_JarLid", "ClockRays", "Clock", "ClockHand")
    O.gold(p, metal)
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.08 ** 2), (0.10, 0.07, 0.03))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.66, light=0.16, edge=0.08)
    p.edges(0.02, 0.30, mask=H.part(p, "*_Pull", "*_Post", "Sink_Lip", "Sink_Tap", "Sink_Turn", "ClockRays", "Clock", "ClockHand"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    p.spill(H.part(p, "NeonA_Jar"), (1.0, 0.74, 0.32), radius=0.55, amount=0.60, onto=~lit & H.part(p, "End_Carcass", "End_Shelf", "End_Edge", "End_JarFoot", "End_JarLid", "End_Plates"), points=300)
