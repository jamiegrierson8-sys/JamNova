"""Counter set tier 4 (C77): the Scandinavian kitchen units.

Six modules in one asset, each its own mesh, sharing one texture: matt white slab fronts with
thin black bar handles, white carcasses on a recessed black plinth, a pale oak worktop in full
staves with a square edge, and two rows of white tiles laid in a plain grid along the wall.

    Straight  x = 0    two doors; a stoneware crock of oak spoons and a pot of herbs at the back of the worktop
    Drawers   x = 6    a bank of three drawers
    Sink      x = 12   a white ceramic sink let into the oak, a tall black tap, grooves routed for a drainer
    Prep      x = 18   a drawer over two doors; a pale stone slab let into the worktop for pastry and chopping
    Corner    x = 24   2.6 x 2.6, the inside corner of an L
    End       x = 30   1.3 wide, an open oak-lined niche: cookbooks, bowls, folded linen

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a wall shelf: an oak board on two black brackets with a vase, two bowls and a plant,
drawn apart at x = -5 at the height it hangs (its back on the wall).
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-04-v1", "COUNTER04", 5.5
WHITE, OAK, BLK, TILE, STONE, CERAMIC, GREEN, SAGE, BLUE, CLAY, MARBLE, LINEN = (H.X[i] for i in range(12))
TOP, UNDER, EDGE = 3.20, 3.02, -2.62                             # the worktop's top and underside, its front edge
FACE, FRONT = -2.50, -2.57                                       # the carcass's front, the fronts' front
F0, F1 = 0.44, 2.94                                              # the fronts, bottom to top
ROW = 0.41
WALL = TOP + 2 * ROW                                             # the top of the tiles
S = 2.62 / 8                                                     # one stave of the oak top
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
BOWL = (X["Sink"] - 0.72, -1.28, 2.0, 1.7)                       # the sink's bowl: middle, width, depth
SLAB = (X["Prep"], -1.06, 2.9, 1.6)                              # the pastry stone
CL = X["Corner"] - 1.3                                           # the corner's second wall
RX, SHELF = -5.0, 4.62                                           # the wall shelf: its middle, its top
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(SLAB[0], SLAB[1], TOP + 0.016), yaw=0.0, note="COUNTER04_Prep: a chopping board (2.6 x 1.7), on the stone slab"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], 2.40), yaw=0.0, note="COUNTER04_Sink: the bowl's floor (1.95 x 1.65 inside)"),
          "Drainer": dict(at=(X["Sink"] + 1.15, -1.35, TOP), yaw=0.0, note="COUNTER04_Sink: the routed drainer (1.2 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.45, TOP), yaw=0.0, note="COUNTER04_Straight: the free front of its worktop (4.0 x 1.9)")}
WEIGHTS = {"*_Top*": 1.3, "*_Door": 1.3, "*_Slab": 1.2, "Sink_Bowl": 0.8, "*Back": 0.2, "*_Upstand*": 0.9, "End_Carcass": 0.8, "*_Carcass": 0.4, "*_Plinth": 0.2,
           "Wall_*": 1.0}
INFO = dict(tier=4, name="Scandinavian kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "The main mesh COUNTER04 is a wall shelf (2.0 wide, its top at 4.62) with a vase, bowls and a plant: hang it above a unit.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]


def nose(x0, x1, back, k=0.022):
    """The front of a worktop from `back` forward: a square edge, barely eased."""
    pts = [(back, UNDER), (back, TOP), (EDGE + k, TOP), (EDGE, TOP - k), (EDGE, UNDER + k), (EDGE + k, UNDER), (FACE, UNDER)]
    return prism(FX, pts, x0, x1)


def bar(x0, x1, y, z, t=0.045):
    """A thin square bar handle, level, standing off a front at depth y on two posts."""
    return [box(x0, x1, y - 0.17, y - 0.17 + t, z - t / 2, z + t / 2, e=0.0)] + \
           [box(px - 0.02, px + 0.02, y - 0.135, y + 0.01, z - 0.011, z + 0.011, e=0.0) for px in (x0 + 0.16, x1 - 0.16)]


def vbar(z0, z1, y, x, t=0.045):
    """The same, upright."""
    return [box(x - t / 2, x + t / 2, y - 0.17, y - 0.17 + t, z0, z1, e=0.0)] + \
           [box(x - 0.011, x + 0.011, y - 0.135, y + 0.01, pz - 0.02, pz + 0.02, e=0.0) for pz in (z0 + 0.14, z1 - 0.14)]


def leaf(bx, by, s, turn):
    """A pointed leaf from its stalk end (bx, by): size s, turned `turn` degrees from straight up."""
    a = math.radians(turn)
    co, si = math.cos(a), math.sin(a)
    pts = [(0.0, 0.0), (0.28, 0.26), (0.40, 0.62), (0.28, 0.92), (0.0, 1.24), (-0.28, 0.92), (-0.40, 0.62), (-0.28, 0.26)]
    return [(bx + s * (x * co - y * si), by + s * (x * si + y * co)) for x, y in pts]


def bowl(x, y, z, r, h):
    return lathe(UP, x, y, [(0.0, z), (r * 0.5, z), (r * 0.94, z + h * 0.85), (r, z + h), (r * 0.9, z + h), (r * 0.46, z + h * 0.3), (0.0, z + h * 0.25)], sides=14)


def make():
    c = H.Asset(MOD)
    add = c.add
    white, oak, black = c.t(WHITE, 0.55, 0.95), c.t(OAK, 0.45, 0.92), c.t(BLK, 0.30, 0.75)
    tile, stone, ceramic = c.t(TILE, 0.60, 0.98), c.t(STONE, 0.50, 0.95), c.t(CERAMIC, 0.55, 0.98)
    green, steel = c.t(GREEN, 0.40, 0.95), c.t(H.STEEL, 0.45, 1.0)
    c.walls = []

    def shell(L, cx, w, top=True, carcass=True, back=-6 * S):
        """What every module has: plinth, carcass, worktop, tiles."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Plinth", black, box(x0 + 0.05, x1 - 0.05, -2.34, -0.05, 0.0, 0.37, e=0.0))
        if carcass:
            add(f"{L}_Carcass", white, box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0))
        if top:
            add(f"{L}_Top", oak, box(x0, x1, back, 0.0, UNDER, TOP, e=0.0))
        add(f"{L}_TopNose", oak, nose(x0, x1, back))
        add(f"{L}_Upstand", tile, box(x0, x1, -0.144, -0.09, TOP, WALL, e=0.0))
        add(f"{L}_UpstandBack", tile, box(x0, x1, -0.09, -0.03, TOP, WALL, e=0.0))      # the wall side: its own part, with little texture
        c.walls.append((f"{L}_Upstand", 0, x0, w / (10 if w > 3 else 3)))
        return x0, x1

    def front(L, x0, x1, z0, z1):
        add(f"{L}_Door", white, chamfer(box(x0, x1, FRONT, FACE + 0.03, z0, z1, e=0.0), width=0.02))

    def doors(L, cx, z0, z1):
        front(L, cx - 1.95, cx - 0.03, z0, z1)
        front(L, cx + 0.03, cx + 1.95, z0, z1)
        for sx in (-1, 1):
            add(f"{L}_Handle", black, *vbar(z1 - 1.10, z1 - 0.16, FRONT, cx + sx * 0.22))

    def drawer(L, cx, z0, z1):
        front(L, cx - 1.95, cx + 1.95, z0, z1)
        add(f"{L}_Handle", black, *bar(cx - 0.85, cx + 0.85, FRONT, z1 - 0.17))

    # Straight: two doors; at the back of the worktop a crock of oak spoons and a pot of herbs
    cx = X["Straight"]
    shell("Straight", cx, 4.0)
    doors("Straight", cx, F0, F1)
    kx, ky, z = cx - 1.42, -0.52, TOP - 0.01
    add("Straight_Crock", stone, lathe(UP, kx, ky, [(0.0, z), (0.24, z), (0.27, z + 0.05), (0.27, z + 0.52), (0.24, z + 0.56), (0.21, z + 0.56), (0.21, z + 0.40), (0.0, z + 0.40)], sides=16))
    for i, (dx, dy, lean, head) in enumerate(((-0.07, 0.03, -0.10, "spoon"), (0.06, 0.06, 0.12, "spoon"), (0.02, -0.07, 0.03, "flat"))):
        a, b = (kx + dx, ky + dy, z + 0.38), (kx + dx + lean, ky + dy + 0.03, z + 0.98)
        add("Straight_Tool", oak, v1.rod(a, b, 0.026, sides=6))
        if head == "spoon":
            add("Straight_Tool", oak, lathe(UP, b[0], b[1], [(0.0, b[2] - 0.05), (0.07, b[2]), (0.085, b[2] + 0.10), (0.05, b[2] + 0.19), (0.0, b[2] + 0.21)], sides=8))
        else:
            add("Straight_Tool", oak, box(b[0] - 0.08, b[0] + 0.08, b[1] - 0.02, b[1] + 0.02, b[2] - 0.03, b[2] + 0.24, e=0.0))
    hx, hy = cx + 1.38, -0.50
    add("Straight_Pot", stone, lathe(UP, hx, hy, [(0.0, z), (0.17, z), (0.23, z + 0.36), (0.25, z + 0.38), (0.21, z + 0.38), (0.19, z + 0.33), (0.0, z + 0.33)], sides=14))
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        fr = Frame((hx, hy, z + 0.29), (-math.sin(a), math.cos(a), 0.0))
        add("Straight_Leaf", green, prism(fr, leaf(0.0, 0.0, 0.30 + 0.04 * (k % 3), (-1) ** k * (20 + 9 * (k % 3))), -0.012, 0.012))

    # Drawers: a shallow drawer over two deep ones
    cx = X["Drawers"]
    shell("Drawers", cx, 4.0)
    for z0, z1 in ((2.32, F1), (1.38, 2.27), (F0, 1.33)):
        drawer("Drawers", cx, z0, z1)

    # Sink: a white ceramic bowl let into the oak, cut through the top and into the slab below; a tall black tap
    cx = X["Sink"]
    x0, x1 = shell("Sink", cx, 4.0, top=False, carcass=False, back=-7 * S)
    bx, by, bw, bd = BOWL
    hole = kit.rrect(bx, by, bw, bd, 0.14, 3)
    top = c.body("Sink_Top", box(x0, x1, -7 * S, 0.0, UNDER, TOP, e=0.0), oak, floor=ceramic)
    top.pocket(UP, TOP, hole, depth=0.30)
    slab = c.body("Sink_Bowl", box(x0, x1, FACE, 0.0, 2.30, UNDER, e=0.0), white, floor=ceramic)
    slab.pocket(UP, UNDER, hole, depth=0.65)
    add("Sink_Carcass", white, box(x0, x1, FACE, 0.0, 0.34, 2.30, e=0.0))
    add("Sink_Rim", ceramic, H.ring(UP, kit.rrect(bx, by, bw + 0.16, bd + 0.16, 0.18, 3), kit.rrect(bx, by, bw - 0.03, bd - 0.03, 0.12, 3), TOP - 0.03, TOP + 0.035))
    add("Sink_Plug", steel, lathe(UP, bx, by, [(0.14, 2.36), (0.14, 2.40), (0.0, 2.40)], sides=12))
    tx, ty = bx, -0.23
    add("Sink_Tap", black, lathe(UP, tx, ty, [(0.10, TOP - 0.01), (0.10, TOP + 0.05), (0.07, TOP + 0.08), (0.07, TOP + 0.30), (0.0, TOP + 0.30)], sides=12))
    arc = [(ty, TOP + 0.26), (ty, TOP + 0.82)] + [(-0.60 + 0.37 * math.cos(a), TOP + 0.82 + 0.37 * math.sin(a)) for a in np.linspace(0.35, math.pi - 0.2, 6)] + [(-0.975, TOP + 0.66)]
    for a, b in zip(arc[:-1], arc[1:]):
        add("Sink_Tap", black, v1.rod((tx, a[0], a[1]), (tx, b[0], b[1]), 0.048, sides=8))
    add("Sink_Tap", black, v1.rod((tx + 0.05, ty, TOP + 0.20), (tx + 0.34, ty - 0.02, TOP + 0.27), 0.028, sides=6))
    doors("Sink", cx, F0, F1)

    # Prep: a drawer over two doors; a pale stone slab let into the worktop
    cx = X["Prep"]
    x0, x1 = shell("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", box(x0, x1, -6 * S, 0.0, UNDER, TOP, e=0.0), oak)
    top.seat("Prep_Slab", UP, TOP, kit.rrect(SLAB[0], SLAB[1], SLAB[2], SLAB[3], 0.05, 2), c.t(MARBLE, 0.55, 0.98), depth=0.06, proud=0.016)
    drawer("Prep", cx, 2.32, F1)
    doors("Prep", cx, F0, 2.27)

    # Corner: a square of worktop in the angle of two walls; plain white where its neighbours stand
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", black, box(x0 + 0.05, x1 - 0.26, -2.34, -0.05, 0.0, 0.37, e=0.0))
    add("Corner_Carcass", white, box(x0, x1, -2.6, 0.0, 0.34, UNDER, e=0.0))
    add("Corner_Top", oak, box(x0, x1, -2.6, 0.0, UNDER, TOP, e=0.0))
    add("Corner_Upstand", tile, box(x0, x1, -0.144, -0.09, TOP, WALL, e=0.0))
    add("Corner_UpstandBack", tile, box(x0, x1, -0.09, -0.03, TOP, WALL, e=0.0))
    add("Corner_UpstandL", tile, box(x0 + 0.09, x0 + 0.144, -2.6, -0.144, TOP, WALL, e=0.0))
    add("Corner_UpstandLBack", tile, box(x0 + 0.03, x0 + 0.09, -2.6, -0.144, TOP, WALL, e=0.0))
    c.walls += [("Corner_Upstand", 0, x0, 2.6 / 6), ("Corner_UpstandL", 1, -2.6, 2.6 / 6)]

    # End: an open niche lined with oak; cookbooks, a stack of bowls, folded linen
    cx = X["End"]
    x0, x1 = shell("End", cx, 1.3, carcass=False)
    body = c.body("End_Carcass", box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0), white, floor=oak)
    body.pocket(FA, -FACE, rect(cx, (F0 + F1) / 2, 1.14, F1 - F0), depth=2.30)
    for z in (1.25, 2.10):
        add("End_Shelf", oak, box(cx - 0.60, cx + 0.60, FACE + 0.03, -0.17, z, z + 0.06, e=0.0))
    for i, (bx0, w, h, d, cell) in enumerate(((-0.50, 0.17, 0.74, 1.30, SAGE), (-0.325, 0.21, 0.66, 1.42, CLAY), (-0.11, 0.15, 0.70, 1.36, BLUE))):
        add(f"End_Book{i + 1}", c.t(cell, 0.40, 0.90), box(cx + bx0, cx + bx0 + w, FACE + 0.10 + 0.03 * i, FACE + 0.10 + d, F0, F0 + h, e=0.0))
    z = 1.30
    for i, (r, h, cell) in enumerate(((0.44, 0.22, STONE), (0.40, 0.20, SAGE), (0.36, 0.20, STONE))):
        add(f"End_Bowl{i + 1}", c.t(cell, 0.45, 0.95), bowl(cx + 0.02, -1.92, z, r, h))
        z += h * 0.62
    for i in range(3):
        add("End_Linen", c.t(LINEN, 0.5, 0.95), chamfer(box(cx - 0.42 + 0.03 * i, cx + 0.42 - 0.03 * i, FACE + 0.10 + 0.03 * i, FACE + 0.86 - 0.03 * i, 2.15 + 0.13 * i, 2.29 + 0.13 * i, e=0.0), width=0.03))

    # the main mesh, apart from the modules: an oak wall shelf on two black brackets; a vase, two bowls, a plant
    add("Wall_Shelf", oak, chamfer(box(RX - 1.0, RX + 1.0, -0.54, 0.0, SHELF - 0.085, SHELF, e=0.0), width=0.018))
    for sx in (-1, 1):
        x = RX + sx * 0.72
        pts = [(-0.012, SHELF - 0.50), (-0.012, SHELF - 0.075), (-0.47, SHELF - 0.075), (-0.47, SHELF - 0.115), (-0.055, SHELF - 0.115), (-0.055, SHELF - 0.50)]
        add("Wall_Bracket", black, prism(FX, pts, x - 0.02, x + 0.02))
    z = SHELF - 0.01
    add("Wall_Vase", stone, lathe(UP, RX - 0.66, -0.27, [(0.0, z), (0.13, z), (0.21, z + 0.20), (0.22, z + 0.38), (0.12, z + 0.62), (0.085, z + 0.78), (0.11, z + 0.84), (0.07, z + 0.84), (0.05, z + 0.70), (0.0, z + 0.70)], sides=16))
    add("Wall_Bowl1", c.t(CLAY, 0.45, 0.95), bowl(RX - 0.06, -0.27, z, 0.25, 0.15))
    add("Wall_Bowl2", stone, bowl(RX - 0.06, -0.27, z + 0.09, 0.22, 0.14))
    px, py = RX + 0.62, -0.28
    add("Wall_Pot", stone, lathe(UP, px, py, [(0.0, z), (0.15, z), (0.20, z + 0.30), (0.22, z + 0.32), (0.18, z + 0.32), (0.16, z + 0.27), (0.0, z + 0.27)], sides=14))
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.2
        fr = Frame((px, py, z + 0.23), (-math.sin(a), math.cos(a), 0.0))
        add("Wall_Leaf", green, prism(fr, leaf(0.0, 0.0, 0.30 + 0.05 * (k % 3), (-1) ** k * (22 + 10 * (k % 3))), -0.012, 0.012))
    pts = [(px - 0.08, py - 0.10, z + 0.30), (px - 0.06, -0.575, z + 0.12), (px - 0.02, -0.575, z - 0.22), (px - 0.10, -0.575, z - 0.55), (px - 0.04, -0.575, z - 0.86)]
    for a, b in zip(pts[:-1], pts[1:]):
        add("Wall_Stem", green, v1.rod(a, b, 0.018, sides=5))
    for i, (xx, _, zz) in enumerate(pts[1:]):
        d = 0.548 + 0.032 * (i % 2)
        add("Wall_Leaf", green, prism(FA, leaf(xx, zz + 0.01, 0.27 + 0.04 * (i % 2), 180 + (-1) ** i * 40), d, d + 0.02))
    return c.done()


def tiles(p, mask, u, v, pu, pv, seed=1.0):
    """White glazed tiles laid in a plain grid."""
    if not mask.any():
        return
    i, j = np.floor(u / pu), np.floor(v / pv)
    fu, fv = u / pu - i, v / pv - j
    tone = 0.985 + 0.03 * ((np.sin(i * 12.9898 + j * 78.233 + seed) * 43758.5453) % 1.0) + 0.035 * (fv - 0.5)
    col = np.array([0.955, 0.955, 0.94])[None, :] * tone[:, None]
    line = (np.minimum(fu, 1 - fu) * pu < 0.013) | (np.minimum(fv, 1 - fv) * pv < 0.013)
    p.colour[mask] = np.clip(np.where(line[:, None], np.array([0.76, 0.76, 0.74]), col), 0, 1)


def specks(p, mask, seed=12):
    """Stoneware: off-white with a few dark specks."""
    if not mask.any():
        return
    P = p.P[mask]
    n = jp.noise(P, 0.045, seed)
    col = p.colour[mask] * (0.97 + 0.05 * jp.noise(P, 0.4, 3))[:, None]
    col[n > 0.83] = col[n > 0.83] * 0.74
    p.colour[mask] = np.clip(col, 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, front = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)

    # pale oak: the tops in full staves along the run; shelves, the niche's lining, the wall shelf, the spoons
    tops = H.part(p, "*_Top*")
    H.wood(p, tops, axis=0, seed=2, lines=3.0, strength=0.22)
    for k in range(1, 8):
        jp.seam(p, tops & up, y, -k * S, width=0.007, depth=0.16)
    H.wood(p, H.part(p, "End_Shelf", "Wall_Shelf"), axis=0, seed=4, lines=3.0, strength=0.22)
    H.wood(p, H.part(p, "Straight_Tool"), axis=2, seed=6, lines=3.0, strength=0.20)
    niche = H.part(p, "End_Carcass") & (np.abs(x - X["End"]) < 0.58) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > FACE + 0.02)
    H.wood(p, niche, axis=1, seed=8, lines=3.0, strength=0.20)
    # matt white: carcasses and fronts
    p.vary(H.part(p, "*_Door", "*_Carcass") & ~niche, 0.012, 1.2, seed=3)
    # tiles in a plain grid, two rows
    for group, axis, u0, pitch in c.walls:
        m = H.part(p, group) & (z > TOP) & (z < WALL + 0.02) & p.facing((0, -1, 0) if axis == 0 else (1, 0, 0), 0.7)
        tiles(p, m, p.P[m][:, axis] - u0, z[m] - TOP, pitch, ROW)
    # the sink: white ceramic, a soft shade as it deepens; grooves routed in the oak beside it; the plughole
    bx, by, bw, bd = BOWL
    inbowl = (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01)
    cer = (H.part(p, "Sink_Top", "Sink_Bowl") & inbowl & (z < TOP - 0.005)) | H.part(p, "Sink_Rim")
    p.fill(cer, (0.985, 0.98, 0.965))
    deep = cer & (z < TOP - 0.03)
    if deep.any():
        p.colour[deep] = p.colour[deep] * (0.94 + 0.06 * np.clip((z[deep] - 2.37) / 0.80, 0, 1))[:, None]
    oaktop = H.part(p, "Sink_Top") & up & (z > TOP - 0.01)
    for k in range(5):
        gx = X["Sink"] + 0.72 + 0.22 * k
        groove = oaktop & (np.abs(x - gx) < 0.022) & (y > -2.15) & (y < -0.55)
        p.tint(groove, (0.62, 0.50, 0.36), 0.75)
        p.tint(oaktop & (np.abs(x - gx - 0.03) < 0.008) & (y > -2.15) & (y < -0.55), (1.0, 1.0, 1.0), 0.25)
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.075 ** 2), (0.10, 0.10, 0.12))
    # the pastry stone: pale, with a few soft grey veins
    slab = H.part(p, "Prep_Slab")
    if slab.any():
        P = p.P[slab]
        v1_ = jp.noise(P * np.array([1.0, 2.2, 1.0]) + np.array([0.6 * P[:, 1], 0 * P[:, 1], 0 * P[:, 1]]).T, 0.9, 5)
        vein = np.clip(1 - np.abs(v1_ - 0.5) / 0.022, 0, 1) * 0.16 + np.clip(1 - np.abs(v1_ - 0.68) / 0.012, 0, 1) * 0.10
        tone = 0.975 + 0.04 * jp.noise(P, 1.1, 9)
        p.colour[slab] = np.clip(np.array([0.93, 0.93, 0.92])[None, :] * (tone - vein)[:, None], 0, 1)
    # stoneware, books, linen, leaves
    specks(p, H.part(p, "Straight_Crock", "Straight_Pot", "Wall_Vase", "Wall_Bowl2", "Wall_Pot", "End_Bowl1", "End_Bowl3"))
    books = H.part(p, "End_Book1", "End_Book2", "End_Book3")
    p.fill(books & (up | p.facing((0, 1, 0), 0.7)), (0.93, 0.91, 0.84))
    p.tint(books & front & (z > F0 + 0.44) & (z < F0 + 0.52), (0.97, 0.95, 0.88), 0.85)
    linen = H.part(p, "End_Linen")
    if linen.any():
        P = p.P[linen]
        p.colour[linen] = np.clip(p.colour[linen] * (0.96 + 0.07 * jp.noise(P * np.array([8.0, 1.0, 1.0]), 0.03, 3))[:, None], 0, 1)
    p.vary(H.part(p, "Straight_Leaf", "Wall_Leaf"), 0.08, 0.22, seed=6)
    for pot, (qx, qy, r, zz) in (("Straight_Pot", (X["Straight"] + 1.38, -0.50, 0.185, TOP + 0.28)), ("Wall_Pot", (RX + 0.62, -0.28, 0.155, SHELF + 0.22))):
        p.fill(H.part(p, pot) & up & (np.hypot(x - qx, y - qy) < r) & (z > zz), (0.20, 0.15, 0.11))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.68, light=0.16, edge=0.08)
    p.tint(deep, (0.975, 0.97, 0.955), 0.40)                             # the white bowl lights itself: lift what the shading took
    p.edges(0.016, 0.30, mask=H.part(p, "*_Handle", "Sink_Tap", "Wall_Bracket"))
