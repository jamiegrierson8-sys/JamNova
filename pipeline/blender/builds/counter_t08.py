"""Counter set tier 8 (C77): the units of the penthouse show kitchen.

Three materials and a line of light: black marble with a few broad white veins and a thread of gold
beside them, fluted walnut fronts, polished gold. The marble is the worktop and a tall splash under
a gold cap; a warm line of light runs where the splash meets the top, another under the worktop's
edge over a gold finger rail, a third in the plinth.

    Straight  x = 0    a lit wine wall: fifteen bottles lying neck-out on gold shelves in a walnut niche
    Drawers   x = 6    three fluted drawers, parted by gold lines
    Sink      x = 12   a gold bowl let into the marble, a tall gold arc tap, gold lines inlaid as the drainer
    Prep      x = 18   a slab of white marble framed in gold, let into the black
    Corner    x = 24   2.6 x 2.6, the inside corner of an L; a gold bucket with a bottle on ice
    End       x = 30   1.3 wide: the marble turns down both its ends to the floor (a waterfall, whichever
                       end stands free); between the falls a lit niche with a decanter, coupes and plates

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The End is
the same at both ends, so either may stand free. The main mesh is a wall piece, drawn apart at x = -5 at the height it
hangs: a gold arch with a back-lit bar in it.

The painting helpers at the foot of this file (`marble`, `gold`, `flutes`, `shade8` and the like)
are shared by the tier's oven, fridge and island, which import them.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-08-v1", "COUNTER08", 6.8
MARBLE, WALNUT, GOLD, BRONZE, BLK, LIGHT, CREAM, CAVITY, BOTTLE, AMBER, DISPLAY, PETAL, GREEN, WINE = (H.X[i] for i in range(14))
TOP, UNDER, EDGE = 3.20, 2.96, -2.62                             # the worktop's top and underside, its front edge
FACE = -2.50                                                     # the carcass's front
YV, YC = -2.53, -2.59                                            # a fluted front: its valleys and its crowns
F0, F1 = 0.46, 2.72                                              # the fronts, bottom to top
RAIL0, RAIL1 = 2.76, 2.925                                       # the gold finger rail
WALL = TOP + 1.0                                                 # the top of the marble splash
BACK = -1.965                                                    # where a worktop's front piece begins
PITCH = 0.1625                                                   # one flute
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
BOWL = (X["Sink"] - 0.72, -1.28, 2.0, 1.7)                       # the sink's bowl: middle, width, depth
SLAB = (X["Prep"], -1.06, 2.9, 1.6)                              # the white marble slab
CL = X["Corner"] - 1.3                                           # the corner's second wall
ROWS = (0.50, 1.24, 1.98)                                        # what the bottles lie on
BOTTLES = (-1.40, -0.70, 0.0, 0.70, 1.40)
AX, A0, AR, SPRING = -5.0, 4.30, 1.20, 5.45                      # the arch: its middle, its foot, its radius, where it springs
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(SLAB[0], SLAB[1], TOP + 0.03), yaw=0.0, note="COUNTER08_Prep: a chopping board (2.6 x 1.7), on the white marble slab"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], 2.40), yaw=0.0, note="COUNTER08_Sink: the bowl's floor (1.95 x 1.65 inside)"),
          "Drainer": dict(at=(X["Sink"] + 1.15, -1.35, TOP), yaw=0.0, note="COUNTER08_Sink: the drainer of inlaid gold lines (1.2 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.45, TOP), yaw=0.0, note="COUNTER08_Straight: the free front of its worktop (4.0 x 1.9)")}
WEIGHTS = {"*_MarbTop*": 1.3, "*_WalFlute": 1.25, "*_MarbUpstand*": 0.9, "*Back": 0.15, "*_WalCarcass": 0.4, "End_WalCarcass": 0.7, "Straight_WalCarcass": 0.7,
           "*_Plinth": 0.2, "*_GoldRail": 0.8, "Straight_Bottle": 0.45, "Straight_GoldFoil": 0.6, "Bar_*": 1.1, "Bar_LitGlow": 1.4, "End_MarbFall": 1.0, "Prep_Slab": 1.2}
INFO = dict(tier=8, name="Penthouse kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "The End's marble runs down both its ends to the floor, so either end may stand free. "
                  "The main mesh COUNTER08 is a wall piece, a gold arch with a back-lit bar (2.4 wide, from 4.30 to 6.65): hang it above a unit.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]


# --------------------------------------------------------------------------- shapes the tier shares
def sbox(a, b, y0, y1, z0, z1):
    """A box whose x limits may come in either order."""
    return box(min(a, b), max(a, b), min(y0, y1), max(y0, y1), z0, z1, e=0.0)


def nose(x0, x1, back=BACK, k=0.03, under=UNDER, edge=EDGE, face=FACE, top=TOP):
    """The front of a marble top from `back` forward: a thick square edge, eased."""
    pts = [(back, under), (back, top), (edge + k, top), (edge, top - k), (edge, under + k), (edge + k, under), (face, under)]
    return prism(FX, pts, x0, x1)


def fluted(x0, x1, z0, z1, yb, yv, yc, pitch=PITCH):
    """A reeded panel from x0 to x1: round ribs standing from `yv` (the valleys) to `yc` (the crowns), its back at `yb`.
    It faces -Y when yc < yb and +Y when yc > yb."""
    n = max(1, round((x1 - x0) / pitch))
    w = (x1 - x0) / n
    ys = yc + (yv - yc) * 0.22
    run = []
    for i in range(n):
        a = x0 + i * w
        run += [(a, yv), (a + 0.20 * w, ys), (a + 0.50 * w, yc), (a + 0.80 * w, ys)]
    run.append((x1, yv))
    pts = [(x0, yb)] + run + [(x1, yb)] if yc < yb else [(x1, yb)] + run[::-1] + [(x0, yb)]
    return prism(UP, pts, z0, z1)


def bottle(x, y, z, r, h, neck=0.042, sides=8):
    """A standing bottle: a body, a shoulder, a neck with a lip."""
    return lathe(UP, x, y, [(0.0, z), (r * 0.92, z), (r, z + 0.04), (r, z + h * 0.55), (r * 0.82, z + h * 0.66), (neck, z + h * 0.79),
                            (neck, z + h * 0.95), (neck * 1.35, z + h * 0.96), (neck * 1.35, z + h), (0.0, z + h)], sides=sides)


def coupe(x, y, z, s=1.0, sides=10):
    """A champagne coupe: a foot, a stem, a shallow bowl."""
    return lathe(UP, x, y, [(0.0, z), (0.10 * s, z), (0.10 * s, z + 0.015), (0.016, z + 0.035), (0.016, z + 0.21 * s), (0.13 * s, z + 0.29 * s),
                            (0.15 * s, z + 0.36 * s), (0.13 * s, z + 0.36 * s), (0.0, z + 0.30 * s)], sides=sides)


def arch(cx, z0, r, spring, n=12):
    """An arched outline: two feet, then the half circle from the right foot's side to the left's."""
    return [(cx - r, z0), (cx + r, z0)] + [(cx + r * math.cos(a), spring + r * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]


def make():
    c = H.Asset(MOD)
    add = c.add
    marble_, walnut, gold_ = c.t(MARBLE, 0.35, 0.80), c.t(WALNUT, 0.40, 0.92), c.t(GOLD, 0.45, 0.95)
    dark, blk, light = c.t(WALNUT, 0.12, 0.42), c.t(BLK, 0.30, 0.70), kit.flat(LIGHT, 0.85)
    cream, green, amber = c.t(CREAM, 0.55, 0.98), c.t(BOTTLE, 0.35, 0.85), c.t(AMBER, 0.45, 0.95)

    def shell(L, cx, w, top=True, carcass=True, back=BACK, cut=0.0):                # cut: how far the cabinet stops short at each end
        """What every module has: plinth, carcass, marble top and splash, the gold rail and cap, three lines of light."""
        xa, x1 = cx - w / 2, cx + w / 2
        x0, xr = xa + cut, x1 - cut                                 # where the cabinet ends (the End's waterfalls stand beyond it)
        add(f"{L}_Plinth", blk, box(x0 + 0.05, xr - 0.05, -2.34, -0.05, 0.0, 0.40, e=0.0))
        add(f"{L}_LitKick", light, box(x0 + 0.07, xr - 0.07, -2.372, -2.33, 0.30, 0.372, e=0.0))
        if carcass:
            add(f"{L}_WalCarcass", dark, box(x0, xr, FACE, 0.0, 0.38, UNDER, e=0.0))
        if top:
            add(f"{L}_MarbTop", marble_, box(x0, xr, back, 0.0, UNDER, TOP, e=0.0))
        add(f"{L}_MarbTopNose", marble_, nose(x0, xr, back))
        add(f"{L}_GoldRail", gold_, box(x0 + 0.024, xr - 0.024, -2.565, FACE + 0.03, RAIL0, RAIL1, e=0.0))
        add(f"{L}_LitEdge", light, box(x0 + 0.012, xr - 0.012, -2.60, -2.52, RAIL1 - 0.01, UNDER + 0.012, e=0.0))
        add(f"{L}_MarbUpstand", marble_, box(xa, x1, -0.144, -0.09, TOP, WALL, e=0.0))
        add(f"{L}_UpstandBack", marble_, box(xa, x1, -0.09, -0.03, TOP, WALL, e=0.0))
        add(f"{L}_GoldCap", gold_, box(xa + 0.012, x1 - 0.012, -0.175, -0.018, WALL - 0.012, WALL + 0.055, e=0.0))
        add(f"{L}_LitWash", light, box(xa + 0.012, x1 - 0.012, -0.205, -0.13, TOP - 0.012, TOP + 0.032, e=0.0))
        return xa, x1

    def front(L, cx, lines=()):
        """A fluted walnut front the width of a module, with gold lines across it where drawers part."""
        add(f"{L}_WalFlute", walnut, fluted(cx - 1.95, cx + 1.95, F0, F1, FACE + 0.03, YV, YC))
        for z in lines:
            add(f"{L}_GoldLine", gold_, box(cx - 1.962, cx + 1.962, YC - 0.014, FACE + 0.02, z - 0.022, z + 0.022, e=0.0))

    # Straight: a wine wall. A walnut niche, two gold shelves, fifteen bottles lying neck-out, a line of light down each side
    cx = X["Straight"]
    x0, x1 = shell("Straight", cx, 4.0, carcass=False)
    body = c.body("Straight_WalCarcass", box(x0, x1, FACE, 0.0, 0.38, UNDER, e=0.0), dark, floor=c.t(WALNUT, 0.30, 0.70))
    body.pocket(FA, -FACE, rect(cx, (ROWS[0] + F1) / 2, 3.60, F1 - ROWS[0]), depth=1.50)
    for z in ROWS[1:]:
        add("Straight_GoldShelf", gold_, box(cx - 1.812, cx + 1.812, FACE + 0.03, -0.988, z - 0.05, z, e=0.0))
    for sx in (-1, 1):
        add("Straight_LitSide", light, sbox(cx + sx * 1.812, cx + sx * 1.76, FACE + 0.06, FACE + 0.13, ROWS[0] + 0.012, F1 - 0.012))
    for z in ROWS:
        for bx in BOTTLES:
            zc = z + 0.205
            add("Straight_Bottle", green, lathe(FA, cx + bx, zc, [(0.215, 0.98), (0.215, 1.93), (0.19, 2.04), (0.08, 2.20), (0.07, 2.26), (0.0, 2.26)], sides=10))
            add("Straight_GoldFoil", gold_, lathe(FA, cx + bx, zc, [(0.088, 2.19), (0.088, 2.39), (0.06, 2.415), (0.0, 2.415)], sides=10))

    # Drawers: one fluted front, parted into three drawers by gold lines
    cx = X["Drawers"]
    shell("Drawers", cx, 4.0)
    front("Drawers", cx, lines=(1.22, 1.98))

    # Sink: a gold bowl let into the marble, cut through the top and into the slab below; a tall gold arc tap
    cx = X["Sink"]
    x0, x1 = shell("Sink", cx, 4.0, top=False, carcass=False, back=-2.29)
    bx, by, bw, bd = BOWL
    hole = kit.rrect(bx, by, bw, bd, 0.14, 3)
    top = c.body("Sink_MarbTop", box(x0, x1, -2.29, 0.0, UNDER, TOP, e=0.0), marble_, floor=gold_)
    top.pocket(UP, TOP, hole, depth=0.34, out=0.02)
    slab = c.body("Sink_GoldBowl", box(x0, x1, FACE, 0.0, 2.30, UNDER, e=0.0), dark, floor=gold_)
    slab.pocket(UP, UNDER, hole, depth=0.59, out=0.02)
    add("Sink_WalCarcass", dark, box(x0, x1, FACE, 0.0, 0.38, 2.30, e=0.0))
    add("Sink_GoldRim", gold_, H.ring(UP, kit.rrect(bx, by, bw + 0.18, bd + 0.18, 0.19, 3), kit.rrect(bx, by, bw - 0.03, bd - 0.03, 0.12, 3), TOP - 0.03, TOP + 0.03))
    add("Sink_GoldPlug", gold_, lathe(UP, bx, by, [(0.15, 2.36), (0.15, 2.40), (0.0, 2.40)], sides=12))
    tx, ty = bx, -0.27
    add("Sink_GoldTap", gold_, lathe(UP, tx, ty, [(0.13, TOP - 0.01), (0.13, TOP + 0.05), (0.075, TOP + 0.09), (0.075, TOP + 0.30), (0.0, TOP + 0.30)], sides=12))
    arc = [(ty, TOP + 0.26), (ty, TOP + 1.05)] + [(-0.66 + 0.39 * math.cos(a), TOP + 1.05 + 0.39 * math.sin(a)) for a in np.linspace(0.3, math.pi - 0.15, 7)] + [(-1.05, TOP + 0.84)]
    for a, b in zip(arc[:-1], arc[1:]):
        add("Sink_GoldTap", gold_, v1.rod((tx, a[0], a[1]), (tx, b[0], b[1]), 0.052, sides=8))
    add("Sink_GoldTap", gold_, v1.rod((tx + 0.06, ty, TOP + 0.20), (tx + 0.40, ty - 0.02, TOP + 0.30), 0.03, sides=6))
    front("Sink", cx)

    # Prep: a slab of white marble in a gold frame, let into the black; a drawer over two doors
    cx = X["Prep"]
    x0, x1 = shell("Prep", cx, 4.0, top=False)
    top = c.body("Prep_MarbTop", box(x0, x1, BACK, 0.0, UNDER, TOP, e=0.0), marble_)
    top.seat("Prep_Slab", UP, TOP, kit.rrect(SLAB[0], SLAB[1], SLAB[2], SLAB[3], 0.05, 2), cream, depth=0.06, proud=0.03)
    add("Prep_GoldInlay", gold_, H.ring(UP, kit.rrect(SLAB[0], SLAB[1], SLAB[2] + 0.12, SLAB[3] + 0.12, 0.08, 2), kit.rrect(SLAB[0], SLAB[1], SLAB[2] - 0.03, SLAB[3] - 0.03, 0.04, 2), TOP - 0.03, TOP + 0.016))
    front("Prep", cx, lines=(1.98,))

    # Corner: a square of marble in the angle of two walls; a gold bucket, a bottle on ice
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", blk, box(x0 + 0.05, x1 - 0.26, -2.34, -0.05, 0.0, 0.40, e=0.0))
    add("Corner_WalCarcass", dark, box(x0, x1, -2.6, 0.0, 0.38, UNDER, e=0.0))
    add("Corner_MarbTop", marble_, box(x0, x1, -2.6, 0.0, UNDER, TOP, e=0.0))
    add("Corner_MarbUpstand", marble_, box(x0, x1, -0.144, -0.09, TOP, WALL, e=0.0))
    add("Corner_UpstandBack", marble_, box(x0, x1, -0.09, -0.03, TOP, WALL, e=0.0))
    add("Corner_MarbUpstandL", marble_, box(x0 + 0.09, x0 + 0.144, -2.6, -0.144, TOP, WALL, e=0.0))
    add("Corner_UpstandLBack", marble_, box(x0 + 0.03, x0 + 0.09, -2.6, -0.144, TOP, WALL, e=0.0))
    add("Corner_GoldCap", gold_, box(x0 + 0.042, x1 - 0.012, -0.175, -0.018, WALL - 0.012, WALL + 0.055, e=0.0))
    add("Corner_GoldCapL", gold_, box(x0 + 0.018, x0 + 0.175, -2.588, -0.175, WALL - 0.012, WALL + 0.055, e=0.0))
    add("Corner_LitWash", light, box(x0 + 0.20, x1 - 0.012, -0.205, -0.13, TOP - 0.012, TOP + 0.032, e=0.0))
    add("Corner_LitWashL", light, box(x0 + 0.13, x0 + 0.205, -2.588, -0.20, TOP - 0.012, TOP + 0.032, e=0.0))
    kx, ky, z = x0 + 1.02, -1.02, TOP - 0.01
    add("Corner_GoldBucket", gold_, lathe(UP, kx, ky, [(0.0, z), (0.29, z), (0.32, z + 0.04), (0.42, z + 0.62), (0.46, z + 0.64), (0.46, z + 0.68), (0.40, z + 0.68), (0.385, z + 0.58), (0.0, z + 0.58)], sides=16))
    add("Corner_Ice", c.t(PETAL, 0.6, 0.98), lathe(UP, kx, ky, [(0.40, z + 0.56), (0.38, z + 0.66), (0.22, z + 0.73), (0.0, z + 0.74)], sides=10))
    fr = Frame((kx + 0.02, ky, z + 0.50), (0.34, -0.20, 0.92))
    add("Corner_Bottle", green, lathe(fr, 0, 0, [(0.13, -0.22), (0.13, 0.34), (0.055, 0.56), (0.048, 0.70), (0.0, 0.70)], sides=10))
    add("Corner_GoldFoil", gold_, lathe(fr, 0, 0, [(0.062, 0.54), (0.060, 0.86), (0.045, 0.89), (0.0, 0.89)], sides=10))

    # End: the marble turns down both ends to the floor; between the falls a lit niche of gold shelves with a decanter, coupes and plates
    cx = X["End"]
    x0, x1 = shell("End", cx, 1.3, carcass=False, cut=0.15)
    add("End_MarbFall", marble_, box(x1 - 0.16, x1 + 0.012, EDGE - 0.012, -0.012, 0.0, TOP + 0.012, e=0.0))
    add("End_MarbFall", marble_, box(x0 - 0.012, x0 + 0.16, EDGE - 0.012, -0.012, 0.0, TOP + 0.012, e=0.0))
    nx = cx
    body = c.body("End_WalCarcass", box(x0 + 0.15, x1 - 0.15, FACE, 0.0, 0.38, UNDER, e=0.0), dark, floor=c.t(WALNUT, 0.30, 0.70))
    body.pocket(FA, -FACE, rect(nx, (0.50 + F1) / 2, 0.84, F1 - 0.50), depth=2.20)
    for z in (1.26, 2.02):
        add("End_GoldShelf", gold_, box(nx - 0.432, nx + 0.432, FACE + 0.03, -0.288, z - 0.045, z, e=0.0))
    for sx in (-1, 1):
        add("End_LitSide", light, sbox(nx + sx * 0.432, nx + sx * 0.385, FACE + 0.06, FACE + 0.12, 0.512, F1 - 0.012))
    z = 0.49                                                         # on the niche's floor: a stack of black plates edged with gold
    for i in range(5):
        add("End_Plate", c.t(BLK, 0.5, 0.9), lathe(UP, nx, -1.95, [(0.0, z + 0.05 * i), (0.19, z + 0.05 * i), (0.34, z + 0.05 * i + 0.035), (0.34, z + 0.05 * i + 0.055), (0.0, z + 0.05 * i + 0.055)], sides=14))
    z = 1.25                                                         # on the first shelf: a decanter of amber
    add("End_Decanter", amber, lathe(UP, nx, -1.95, [(0.0, z), (0.24, z), (0.27, z + 0.05), (0.27, z + 0.22), (0.07, z + 0.40), (0.055, z + 0.52), (0.085, z + 0.55), (0.0, z + 0.55)], sides=12))
    add("End_GoldStopper", gold_, lathe(UP, nx, -1.95, [(0.05, z + 0.53), (0.095, z + 0.60), (0.06, z + 0.67), (0.0, z + 0.68)], sides=8))
    z = 2.01                                                         # on the second: two coupes
    for dx, dy in ((-0.19, -2.05), (0.19, -1.78)):
        add("End_Coupe", c.t(PETAL, 0.6, 0.98), coupe(nx + dx, dy, z, 1.15))

    # the main mesh, apart from the modules: a gold arch on the wall, a back-lit bar in it
    outer, inner = arch(AX, A0, AR, SPRING), arch(AX, A0 + 0.13, AR - 0.13, SPRING)
    add("Bar_GoldArch", gold_, H.ring(FA, outer, inner, 0.0, 0.36))
    add("Bar_LitGlow", kit.flat(AMBER, 0.9), prism(FA, arch(AX, A0 + 0.118, AR - 0.118, SPRING), 0.02, 0.075))
    add("Bar_GoldShelf", gold_, box(AX - AR + 0.118, AX + AR - 0.118, -0.34, -0.06, SPRING - 0.03, SPRING + 0.02, e=0.0))
    zs, zh = A0 + 0.12, SPRING + 0.01
    cells = dict(g=green, a=amber, k=c.t(BLK, 0.4, 0.9), w=c.t(WINE, 0.4, 0.9), c=cream)
    for i, (dx, r, h, k, zz) in enumerate(((-0.80, 0.105, 0.86, "g", zs), (-0.44, 0.17, 0.56, "a", zs), (-0.06, 0.12, 0.82, "k", zs), (0.34, 0.14, 0.66, "w", zs), (0.76, 0.115, 0.78, "a", zs),
                                           (-0.50, 0.11, 0.70, "a", zh), (-0.08, 0.125, 0.88, "g", zh))):
        add(f"Bar_Bottle{k.upper()}", cells[k], bottle(AX + dx, -0.20, zz, r, h))
        add("Bar_GoldTop", gold_, lathe(UP, AX + dx, -0.20, [(0.06, zz + h * 0.93), (0.06, zz + h + 0.02), (0.0, zz + h + 0.02)], sides=8))
    for dx in (0.34, 0.70):
        add("Bar_Coupe", c.t(PETAL, 0.6, 0.98), coupe(AX + dx, -0.20, zh, 1.05))
    return c.done()


# --------------------------------------------------------------------------- painting the tier shares
def _hash(i, k=0.0):
    return (np.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def marble(p, mask, seed=0.0, polish=True):
    """Black marble: a few broad white veins, each with a thin branch and (one in two) a thread of gold beside it; a
    hairline now and then across them. The veins are planes through space, so they run over an edge and on down a side."""
    if not mask.any():
        return
    P = p.P[mask]
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    w = 0.42 * np.sin(0.83 * y + 0.55 * z + 1.3 + seed) + 0.20 * np.sin(1.9 * x + 1.2 * z + 2.0 * seed) + 0.09 * np.sin(4.1 * y - 2.3 * x)
    t = 0.74 * x + 0.56 * y + 0.38 * z + w + 7.0 * seed
    per = 2.5
    i = np.floor(t / per)
    f = t - (i + 0.5) * per                                        # how far from the vein's middle
    h = _hash(i, 1.0)
    wid = 0.030 + 0.050 * h
    vein = np.clip(1 - np.abs(f) / wid, 0, 1) ** 1.2
    halo = np.clip(1 - np.abs(f) / (wid * 6), 0, 1) ** 2
    f2 = f - 0.42 - 0.26 * np.sin(0.9 * (x - y) + i * 1.7)
    branch = np.clip(1 - np.abs(f2) / 0.013, 0, 1) * 0.8
    t2 = -0.50 * x + 0.80 * y + 0.33 * z + 0.30 * np.sin(1.1 * x + 0.9 * y + seed + 2.0)
    j = np.floor(t2 / 2.1)
    g = t2 - (j + 0.5) * 2.1
    hair = np.clip(1 - np.abs(g) / 0.009, 0, 1) * 0.5 * (_hash(j, 3.0) > 0.4)
    f3 = f + 0.15 + 0.05 * np.sin(2.0 * y + x)
    au = np.clip(1 - np.abs(f3) / 0.015, 0, 1) * (_hash(i, 5.0) > 0.45)
    white = np.clip(vein + branch + hair, 0, 1)[:, None]
    col = p.colour[mask] + (0.07 * halo)[:, None] * np.array([0.85, 0.88, 1.0])
    if polish:                                                     # a broad band of sky lying across what looks up
        up = np.clip(p.N[mask][:, 2], 0, 1)
        band = np.clip(1 - np.abs(((0.55 * x + y) % 5.2) - 2.6) / 1.3, 0, 1) ** 2
        col = col + (0.055 * band * up)[:, None] * np.array([0.80, 0.90, 1.0])
    col = col * (1 - white) + np.array([0.94, 0.93, 0.89]) * white
    col = col * (1 - au[:, None]) + np.array([0.94, 0.70, 0.25]) * au[:, None]
    p.colour[mask] = np.clip(col, 0, 1)


def calacatta(p, mask, seed=0.0):
    """White marble: warm white with a few soft grey veins and one of gold."""
    if not mask.any():
        return
    P = p.P[mask]
    x, y = P[:, 0], P[:, 1]
    t = 0.80 * x + 0.60 * y + 0.30 * np.sin(1.3 * y + 0.7 * x + seed)
    i = np.floor(t / 0.9)
    f = t - (i + 0.5) * 0.9
    vein = np.clip(1 - np.abs(f) / (0.02 + 0.03 * _hash(i, 2.0)), 0, 1) * 0.30
    cloud = np.clip(1 - np.abs(f) / 0.25, 0, 1) ** 2 * 0.06
    au = np.clip(1 - np.abs(f + 0.07) / 0.010, 0, 1) * (_hash(i, 7.0) > 0.6)
    col = np.array([0.95, 0.94, 0.90])[None, :] * (1 - vein - cloud)[:, None]
    col = col * (1 - au[:, None]) + np.array([0.90, 0.68, 0.26]) * au[:, None]
    p.colour[mask] = np.clip(col, 0, 1)


def gold(p, mask, k=1.0):
    """Polished gold: its colour is what it reflects, so it is painted in bands by the way a surface faces and where it is."""
    if not mask.any():
        return
    P, N = p.P[mask], p.N[mask]
    t = 0.95 * N[:, 2] + 0.55 * N[:, 0] - 0.40 * N[:, 1] + 0.40 * (0.7 * P[:, 0] + 1.1 * P[:, 2] + 0.4 * P[:, 1])
    s = 0.5 + 0.5 * np.sin(2.7 * t)
    s = s * s * (3 - 2 * s)
    dark, mid, hi = np.array([0.56, 0.36, 0.08]), np.array([0.93, 0.68, 0.20]), np.array([1.0, 0.94, 0.66])
    col = dark + (mid - dark) * np.clip(0.30 + 0.85 * s, 0, 1)[:, None]
    col = col + (hi - mid) * np.clip((s - 0.74) / 0.26, 0, 1)[:, None] * k
    p.colour[mask] = np.clip(col, 0, 1)


def flutes(p, mask, coord, x0, pitch=PITCH):
    """Reeds told by light: each rib bright on its crown and one flank, dark in the valley beside it."""
    if not mask.any():
        return
    u = ((coord[mask] - x0) / pitch) % 1.0
    s = np.sin(np.pi * u) ** 0.8
    k = 0.70 + 0.38 * s
    spec = np.exp(-((u - 0.36) / 0.075) ** 2) * 0.07
    p.colour[mask] = np.clip(p.colour[mask] * k[:, None] + spec[:, None] * np.array([1.0, 0.86, 0.66]), 0, 1)


def walnut(p, mask, axis=2, seed=2):
    H.wood(p, mask, axis=axis, seed=seed, lines=2.4, strength=0.30)


def gloss(p, mask, amount=0.45, power=9.0, light=(-0.42, -0.62, 0.66), colour=(1.0, 0.98, 0.92)):
    """A soft highlight where a round thing faces the light."""
    if not mask.any():
        return
    l = np.array(light) / np.linalg.norm(light)
    h = np.clip(p.N[mask] @ l, 0, 1) ** power
    p.colour[mask] = np.clip(p.colour[mask] + (amount * h)[:, None] * np.array(colour), 0, 1)


def shade8(p, occlusion=0.66, light=0.15, edge=0.07):
    """Light and shadow for the tier: the shadow falls warm (the shared one falls violet, which greys gold and walnut)."""
    p.occlude(occlusion, tint=(0.26, 0.19, 0.16), mask=p.mask)
    p.light(amount=light, mask=p.mask)
    if edge:
        p.edges(0.020, edge, mask=p.mask)


def glow(p, mask, colour=(1.0, 0.86, 0.56)):
    """What is lit shows its own colour, whatever shadow fell on it."""
    p.fill(mask, colour)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, front = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)

    # walnut: carcasses and niches plain, the fronts reeded
    wal = H.part(p, "*_Wal*")
    walnut(p, wal)
    for L in ("Drawers", "Sink", "Prep"):
        flutes(p, H.part(p, f"{L}_WalFlute"), x, X[L] - 1.95, 3.9 / 24)
    sink = H.part(p, "Sink_WalFlute") & (np.abs(x - X["Sink"]) < 0.012)          # the sink's two doors part in a valley
    p.tint(sink, (0.10, 0.06, 0.04), 0.7)
    # black marble: tops, splash and the End's waterfall; the white slab
    for i, L in enumerate(("Straight", "Drawers", "Sink", "Prep", "Corner", "End")):
        marble(p, H.part(p, f"{L}_Marb*", f"{L}_UpstandBack", f"{L}_UpstandLBack"), seed=0.37 * i)
    calacatta(p, H.part(p, "Prep_Slab"))
    # the sink: gold inside; the drainer is five gold lines let into the marble
    bx, by, bw, bd = BOWL
    inbowl = (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01)
    bowl = H.part(p, "Sink_MarbTop", "Sink_GoldBowl") & inbowl & (z < TOP - 0.005)
    marbtop = H.part(p, "Sink_MarbTop") & up & (z > TOP - 0.01)
    lines = np.zeros_like(marbtop)
    for k in range(5):
        lines |= marbtop & (np.abs(x - (X["Sink"] + 0.72 + 0.22 * k)) < 0.016) & (y > -2.15) & (y < -0.55)
    gold(p, H.part(p, "*_Gold*") | bowl | lines)
    p.fill(H.part(p, "Sink_GoldPlug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.08 ** 2), (0.16, 0.10, 0.04))
    # glass: bottles, the decanter, crystal
    bottles = H.part(p, "Straight_Bottle", "Corner_Bottle", "Bar_Bottle*", "End_Decanter")
    gloss(p, bottles, 0.40, 10.0)
    gloss(p, H.part(p, "Corner_GoldBucket", "*_GoldFoil", "Sink_GoldTap"), 0.30, 14.0)
    crystal = H.part(p, "*_Coupe", "Corner_Ice")
    p.vary(crystal, 0.04, 0.12, seed=4)
    gloss(p, crystal, 0.25, 6.0)
    plates = H.part(p, "End_Plate")
    gold(p, plates & (np.hypot(x - X["End"], y + 1.95) > 0.315))   # a gold edge to every plate
    H.jobs(p, c, "colour")

    shade8(p)
    p.edges(0.016, 0.26, mask=H.part(p, "*_GoldRail", "*_GoldLine", "*_GoldCap*", "Bar_GoldArch", "*_GoldShelf", "Sink_GoldTap", "Sink_GoldRim", "Prep_GoldInlay"))

    lit = H.part(p, "*_Lit*")
    glow(p, lit & ~H.part(p, "Bar_LitGlow"))
    back = H.part(p, "Bar_LitGlow")                                   # the bar's back: amber onyx with the light behind it
    if back.any():
        P = p.P[back]
        d = np.hypot((P[:, 0] - AX) / 1.2, (P[:, 2] - 5.25) / 1.3)
        t = 0.8 * P[:, 0] + 0.6 * P[:, 2] + 0.25 * np.sin(2.2 * P[:, 2] + P[:, 0])
        vein = np.clip(1 - np.abs((t % 0.8) - 0.4) / 0.05, 0, 1) * 0.16
        k = np.clip(d, 0, 1)[:, None] ** 1.6
        col = np.array([1.0, 0.86, 0.50])[None, :] * (1 - k) + np.array([0.93, 0.50, 0.14])[None, :] * k - vein[:, None] * np.array([0.10, 0.26, 0.30])
        p.colour[back] = np.clip(col, 0, 1)
    rest = ~lit
    warm = (1.0, 0.80, 0.48)
    p.spill(H.part(p, "*_LitWash*"), warm, radius=0.60, amount=0.36, onto=rest & H.part(p, "*_MarbUpstand*", "*_MarbTop", "*_GoldCap*", "Sink_GoldTap", "Corner_GoldBucket", "Corner_Bottle", "Corner_Ice"), points=500)
    p.spill(H.part(p, "*_LitEdge"), warm, radius=0.55, amount=0.50, onto=rest & H.part(p, "*_GoldRail", "*_WalFlute", "*_WalCarcass", "*_GoldLine"), points=500)
    p.spill(H.part(p, "*_LitKick"), warm, radius=0.40, amount=0.45, onto=rest & H.part(p, "*_Plinth", "*_WalFlute", "*_WalCarcass"), points=400)
    p.spill(H.part(p, "Straight_LitSide"), warm, radius=2.0, amount=0.50, onto=rest & H.part(p, "Straight_WalCarcass", "Straight_Bottle", "Straight_GoldFoil", "Straight_GoldShelf"), points=400)
    p.spill(H.part(p, "End_LitSide"), warm, radius=1.2, amount=0.55, onto=rest & H.part(p, "End_WalCarcass", "End_Plate", "End_Decanter", "End_Coupe", "End_GoldShelf", "End_GoldStopper"), points=300)
    p.spill(back, (1.0, 0.74, 0.36), radius=0.9, amount=0.45, onto=rest & H.part(p, "Bar_*"), points=400)
