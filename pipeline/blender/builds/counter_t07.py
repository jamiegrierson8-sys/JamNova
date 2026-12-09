"""Counter set tier 7 (C77): the units of the artisan kitchen, a grand country cook's kitchen.

Six modules in one asset, each its own mesh, sharing one texture: forest-green painted cupboards
made in frame (every door and drawer sits inside a green frame, with a fielded panel, brass
knobs, cup pulls and butt hinges), white marble worktops with a few broad grey veins, cream
glazed brick tiles under a green cap, and a brass rail along the tiles.

    Straight  x = 0    two doors; a copper pan, a ladle and a brass skimmer hang from the rail
    Drawers   x = 6    a bank of three drawers with cup pulls
    Sink      x = 12   a butler's sink of white ceramic, its apron proud of the doors, under a brass bridge tap; a drainer fluted into the marble
    Prep      x = 18   a drawer over two doors; an end-grain walnut block let into the marble
    Corner    x = 24   2.6 x 2.6, the inside corner of an L; a stoneware crock of wooden spoons
    End       x = 30   1.3 wide, open shelves: cream plates, a copper pot, folded linen

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a wall piece drawn apart at x = -5 at the height it hangs: an oak shelf on iron brackets
with stoneware jars and a pot of herbs on it, and three copper pans hanging from a brass rail.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-07-v1", "COUNTER07", 6.4
GREEN, MARBLE, BRASS, TILE, CERAMIC, COPPER, PLINTH, STONE, LINEN, HERB, IRON, WALNUT = (H.X[i] for i in range(12))
TOP, UNDER, NOSE = 3.20, 3.02, -2.66                             # the worktop's top and underside, its front edge
FRONT = -2.57                                                    # the face of the frames
F0, F1 = 0.44, 2.94                                              # the fronts, bottom to top
ROW, BRICK = 0.30, 0.50                                          # a tile's height and length
WALL = TOP + 3 * ROW                                             # the top of the tiles
RAIL = (3.88, -0.33)                                             # the brass rail: height, y
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
SX0, SX1, SY0, SY1, SZ0, SZ1 = X["Sink"] - 1.88, X["Sink"] + 0.42, -2.70, -0.62, 2.10, 3.14      # the ceramic sink
BOWL = ((SX0 + SX1) / 2, (SY0 + SY1) / 2, 1.96, 1.70)            # its bowl: middle, width, depth
BLOCK = (X["Prep"], -1.06, 2.9, 1.6)                             # the walnut block
CL = X["Corner"] - 1.3                                           # the corner's second wall
SHELF = (-5.0, 5.72)                                             # the wall shelf: its middle, its top
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(BLOCK[0], BLOCK[1], TOP + 0.016), yaw=0.0, note="COUNTER07_Prep: a chopping board (2.6 x 1.7), on the walnut block"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], 2.40), yaw=0.0, note="COUNTER07_Sink: the bowl's floor (1.96 x 1.70 inside)"),
          "Drainer": dict(at=(X["Sink"] + 1.20, -1.35, TOP), yaw=0.0, note="COUNTER07_Sink: the drainer fluted into the marble (1.4 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.35, TOP), yaw=0.0, note="COUNTER07_Straight: the middle of its worktop")}
WEIGHTS = {"*_Top*": 1.25, "*_Door": 1.35, "*_Block": 1.2, "*_Basin": 0.9, "*Back": 0.2, "*_Upstand*": 1.0, "End_Carcass": 0.9, "*_Carcass": 0.7, "*_Plinth": 0.25,
           "*_Side": 0.5, "*_Stile": 0.4, "Wall_Pan*": 1.2, "Wall_Shelf": 0.8}
INFO = dict(tier=7, name="Artisan kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "The sink's ceramic apron stands 0.13 proud of the doors. The main mesh COUNTER07 is a wall shelf with hanging copper pans, 2.7 wide, "
                  "drawn 5 studs to the left of the origin, its shelf 5.7 above the floor and its pans hanging down to 4.4.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]


def nose(x0, x1, back=-1.95):
    """The front of a worktop from `back` forward: a square marble edge, eased top and bottom."""
    pts = [(back, UNDER), (back, TOP), (NOSE + 0.035, TOP), (NOSE, TOP - 0.035), (NOSE, UNDER + 0.03), (NOSE + 0.03, UNDER), (FRONT, UNDER)]
    return prism(FX, pts, x0, x1)


def cup(x, z, w=0.46, d=0.12, h=0.15, yb=FRONT + 0.012):
    """A brass cup pull: a hood with a flat underside, on a front at depth yb."""
    out = [(yb, z), (yb - d, z)] + [(yb - d * math.cos(math.radians(a)), z + h * math.sin(math.radians(a))) for a in (25, 50, 72, 90)]
    out = H.ccw(out)
    cuts = [(0.35, -w / 2), (0.86, -w / 2 + 0.05), (1.0, -w / 2 + 0.13), (1.0, w / 2 - 0.13), (0.86, w / 2 - 0.05), (0.35, w / 2)]
    return kit.loft(FX, [(kit.scaled(out, s, about=(yb, z + 0.02)), x + dx) for s, dx in cuts])


def knob(x, z, f=-FRONT):
    return lathe(FA, x, z, [(0.036, f - 0.012), (0.030, f + 0.05), (0.072, f + 0.075), (0.072, f + 0.105), (0.042, f + 0.135), (0.0, f + 0.14)], sides=10)


def jar(x, y, z, r, h, sides=12):
    """A stoneware jar with a shoulder and a rolled lip."""
    return lathe(UP, x, y, [(0.0, z), (r * 0.86, z), (r, z + 0.10 * h), (r, z + 0.72 * h), (r * 0.74, z + 0.92 * h), (r * 0.80, z + h), (r * 0.60, z + h), (r * 0.56, z + 0.90 * h), (0.0, z + 0.90 * h)], sides=sides)


def pan_on_wall(cx, cz, r, depth, hook_z, hd=0.03):
    """A copper pan hanging flat on a wall, its tinned inside to the room, and its handle up to a rail at height hook_z."""
    body = lathe(FA, cx, cz, [(r, depth - 0.15), (r, depth), (r - 0.035, depth), (r - 0.05, depth - 0.11), (0.0, depth - 0.11)], sides=18)
    handle = box(cx - 0.045, cx + 0.045, -(depth - 0.02), -(depth - 0.02 - hd), cz + r - 0.03, hook_z + 0.04, e=0.0)
    return body, handle


def make():
    c = H.Asset(MOD)
    add = c.add
    green, green_in = c.t(GREEN, 0.40, 0.95), c.t(GREEN, 0.15, 0.55)
    marble, plinth, tile = c.t(MARBLE, 0.55, 0.98), c.t(PLINTH, 0.25, 0.70), c.t(TILE, 0.55, 0.98)
    brass, copper, ceramic = c.t(BRASS, 0.40, 1.0), c.t(COPPER, 0.40, 1.0), c.t(CERAMIC, 0.60, 0.98)
    stone, iron = c.t(STONE, 0.45, 0.95), c.t(IRON, 0.30, 0.80)
    c.fronts, c.walls = [], []
    f = -FRONT

    def shell(L, cx, w, top=True, carcass=True, rail=True):
        """What every module has: kickboard, framed carcass, marble top, tiles under a cap, the rail."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Plinth", plinth, box(x0 + 0.05, x1 - 0.05, -2.34, -0.05, 0.0, 0.37, e=0.0))
        body = c.body(f"{L}_Carcass", box(x0, x1, FRONT, 0.0, 0.34, UNDER + 0.01, e=0.0), green, floor=green_in) if carcass else None
        if top:
            add(f"{L}_Top", marble, box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0))
            add(f"{L}_TopNose", marble, nose(x0, x1))
        add(f"{L}_Upstand", tile, box(x0, x1, -0.144, -0.09, TOP - 0.01, WALL, e=0.0))
        add(f"{L}_UpstandBack", tile, box(x0, x1, -0.09, -0.03, TOP - 0.01, WALL, e=0.0))
        add(f"{L}_Cap", green, chamfer(box(x0, x1, -0.21, -0.03, WALL - 0.01, WALL + 0.08, e=0.0), width=0.02))
        c.walls.append((f"{L}_Upstand", 0, x0, BRICK))
        if rail:
            rz, ry = RAIL
            add(f"{L}_Rail", brass, v1.rod((x0, ry, rz), (x1, ry, rz), 0.028, sides=6))
            for px in (cx - w * 0.32, cx + w * 0.32):
                add(f"{L}_Rail", brass, lathe(FA, px, rz, [(0.07, 0.13), (0.07, 0.16), (0.032, 0.19), (0.032, -ry + 0.045), (0.0, -ry + 0.05)], sides=8))
        return x0, x1, body

    def front(L, body, x0, x1, z0, z1, kind):
        """A door or a drawer set into the frame."""
        body.seat(f"{L}_Door", FA, f, rect((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0), green, depth=0.06, proud=-0.012)
        c.fronts.append((L, x0, x1, z0, z1, 0.17 if kind != "drawer" else 0.13))
        if kind == "drawer":
            for px in ((x0 + x1) / 2,) if x1 - x0 < 2.4 else (x0 + (x1 - x0) * 0.27, x1 - (x1 - x0) * 0.27):
                add(f"{L}_Pull", brass, cup(px, (z0 + z1) / 2 - 0.06))
        else:                                                    # a door: a knob by its opening edge, two butt hinges on the other
            kx, hx = (x1 - 0.20, x0 - 0.012) if kind == "left" else (x0 + 0.20, x1 + 0.012)
            add(f"{L}_Knob", brass, knob(kx, z1 - 0.50))
            for hz in (z0 + 0.22, z1 - 0.42):
                add(f"{L}_Hinge", brass, v1.rod((hx, FRONT - 0.004, hz), (hx, FRONT - 0.004, hz + 0.20), 0.024, sides=6))

    def doors(L, body, cx, z0, z1, hw=1.86):
        front(L, body, cx - hw, cx - 0.05, z0, z1, "left")
        front(L, body, cx + 0.05, cx + hw, z0, z1, "right")

    # Straight: two doors; a copper pan, a ladle and a skimmer on the rail
    cx = X["Straight"]
    x0, x1, body = shell("Straight", cx, 4.0)
    doors("Straight", body, cx, F0, F1)
    rz = RAIL[0]
    pan, handle = pan_on_wall(cx - 0.75, 3.50, 0.22, 0.30, rz)
    add("Straight_HangPan", copper, pan)
    add("Straight_HangIron", iron, handle)
    add("Straight_HangLadle", copper, lathe(FA, cx + 0.05, 3.44, [(0.13, 0.17), (0.13, 0.27), (0.10, 0.27), (0.085, 0.20), (0.0, 0.20)], sides=12))
    add("Straight_HangIron", iron, box(cx + 0.05 - 0.03, cx + 0.05 + 0.03, -0.305, -0.28, 3.44 + 0.10, rz + 0.04, e=0.0))
    add("Straight_HangSkimmer", brass, lathe(FA, cx + 0.80, 3.46, [(0.15, 0.25), (0.15, 0.28), (0.0, 0.285)], sides=14))
    add("Straight_HangSkimmer", brass, box(cx + 0.80 - 0.028, cx + 0.80 + 0.028, -0.305, -0.28, 3.46 + 0.12, rz + 0.04, e=0.0))

    # Drawers: a shallow drawer over two deep ones
    cx = X["Drawers"]
    x0, x1, body = shell("Drawers", cx, 4.0)
    for z0, z1 in ((2.28, F1), (1.38, 2.18), (F0, 1.28)):
        front("Drawers", body, cx - 1.86, cx + 1.86, z0, z1, "drawer")

    # Sink: a butler's sink, its apron proud of the frame; the marble goes round it and is fluted to drain; a brass bridge tap
    cx = X["Sink"]
    x0, x1, _ = shell("Sink", cx, 4.0, top=False, carcass=False, rail=False)
    body = c.body("Sink_Carcass", box(x0, x1, FRONT, 0.0, 0.34, SZ0 + 0.02, e=0.0), green, floor=green_in)
    doors("Sink", body, cx, F0, SZ0 - 0.10)
    add("Sink_Stile", green, box(x0, SX0 + 0.01, FRONT, 0.0, SZ0 + 0.01, UNDER + 0.01, e=0.0))
    side = c.body("Sink_Side", box(SX1 - 0.01, x1, FRONT, 0.0, SZ0 + 0.01, UNDER + 0.01, e=0.0), green, floor=green_in)
    side.seat("Sink_Door", FA, f, rect((SX1 + x1) / 2 - 0.01, 2.60, x1 - SX1 - 0.22, 0.60), green, depth=0.06, proud=-0.012)
    c.fronts.append(("Sink", SX1 + 0.10, x1 - 0.12, 2.30, 2.90, 0.12))
    add("Sink_Pull", brass, cup((SX1 + x1) / 2 - 0.01, 2.54, w=0.40))
    bx, by, bw, bd = BOWL
    basin = c.body("Sink_Basin", chamfer(box(SX0, SX1, SY0, SY1, SZ0, SZ1, e=0.0), width=0.04), ceramic, floor=ceramic)
    basin.pocket(UP, SZ1, kit.rrect(bx, by, bw, bd, 0.22, 4), depth=SZ1 - 2.40)
    add("Sink_Plug", brass, lathe(UP, bx, by, [(0.14, 2.39), (0.14, 2.43), (0.0, 2.43)], sides=12))
    slab = [(x0, 0.0), (x0, -1.95), (SX0 + 0.01, -1.95), (SX0 + 0.01, SY1 - 0.01), (SX1 - 0.01, SY1 - 0.01), (SX1 - 0.01, -1.95), (x1, -1.95), (x1, 0.0)]
    add("Sink_Top", marble, prism(UP, slab, UNDER, TOP))
    add("Sink_TopNose", marble, nose(x0, SX0 + 0.01), nose(SX1 - 0.01, x1))
    ty = -0.33                                                    # the bridge tap: two pillars, a bridge, a swan neck
    for sx in (-1, 1):
        tx = bx + sx * 0.40
        add("Sink_Tap", brass, lathe(UP, tx, ty, [(0.10, TOP - 0.02), (0.10, TOP + 0.04), (0.06, TOP + 0.08), (0.06, TOP + 0.30), (0.085, TOP + 0.33), (0.085, TOP + 0.40), (0.0, TOP + 0.42)], sides=10))
        add("Sink_TapCross", brass, v1.rod((tx - 0.15, ty, TOP + 0.47), (tx + 0.15, ty, TOP + 0.47), 0.026, sides=6),
            v1.rod((tx, ty - 0.15, TOP + 0.47), (tx, ty + 0.15, TOP + 0.47), 0.026, sides=6))
        add("Sink_TapHead", ceramic, lathe(UP, tx, ty, [(0.05, TOP + 0.40), (0.062, TOP + 0.50), (0.0, TOP + 0.53)], sides=8))
    add("Sink_Tap", brass, v1.rod((bx - 0.40, ty, TOP + 0.22), (bx + 0.40, ty, TOP + 0.22), 0.045, sides=8))
    neck = [(ty, TOP + 0.20), (ty, TOP + 0.86), (ty - 0.12, TOP + 1.02), (ty - 0.34, TOP + 1.08), (ty - 0.54, TOP + 1.00), (ty - 0.62, TOP + 0.84)]
    for a, b in zip(neck[:-1], neck[1:]):
        add("Sink_Tap", brass, v1.rod((bx, a[0], a[1]), (bx, b[0], b[1]), 0.045, sides=8))
    for a in neck[1:-1]:
        add("Sink_Tap", brass, lathe(UP, bx, a[0], [(0.0, a[1] - 0.045), (0.045, a[1] - 0.02), (0.045, a[1] + 0.02), (0.0, a[1] + 0.045)], sides=8))

    # Prep: a drawer over two doors; an end-grain walnut block let into the marble
    cx = X["Prep"]
    x0, x1, body = shell("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0), marble)
    top.seat("Prep_Block", UP, TOP, kit.rrect(BLOCK[0], BLOCK[1], BLOCK[2], BLOCK[3], 0.06, 2), c.t(WALNUT, 0.5, 0.95), depth=0.06, proud=0.016)
    add("Prep_TopNose", marble, nose(x0, x1))
    front("Prep", body, cx - 1.86, cx + 1.86, 2.28, F1, "drawer")
    doors("Prep", body, cx, F0, 2.18)

    # Corner: a square of marble in the angle of two walls; plain green where its neighbours stand; a crock of spoons
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", plinth, box(x0 + 0.05, x1 - 0.26, -2.34, -0.05, 0.0, 0.37, e=0.0))
    add("Corner_Carcass", green, box(x0, x1, -2.6, 0.0, 0.34, UNDER + 0.01, e=0.0))
    add("Corner_Top", marble, box(x0, x1, -2.6, 0.0, UNDER, TOP, e=0.0))
    add("Corner_Upstand", tile, box(x0, x1, -0.144, -0.09, TOP - 0.01, WALL, e=0.0))
    add("Corner_UpstandBack", tile, box(x0, x1, -0.09, -0.03, TOP - 0.01, WALL, e=0.0))
    add("Corner_UpstandL", tile, box(x0 + 0.09, x0 + 0.144, -2.6, -0.143, TOP - 0.01, WALL, e=0.0))
    add("Corner_UpstandLBack", tile, box(x0 + 0.03, x0 + 0.09, -2.6, -0.143, TOP - 0.01, WALL, e=0.0))
    add("Corner_Cap", green, chamfer(box(x0 + 0.03, x1, -0.21, -0.03, WALL - 0.01, WALL + 0.08, e=0.0), width=0.02))
    add("Corner_Cap", green, chamfer(box(x0 + 0.03, x0 + 0.21, -2.6, -0.20, WALL - 0.01, WALL + 0.08, e=0.0), width=0.02))
    c.walls += [("Corner_Upstand", 0, x0, 2.6 / 5), ("Corner_UpstandL", 1, -2.6, 2.6 / 5)]
    kx, ky = x0 + 0.72, -0.72
    add("Corner_Crock", stone, lathe(UP, kx, ky, [(0.0, TOP - 0.01), (0.30, TOP - 0.01), (0.34, TOP + 0.08), (0.34, TOP + 0.56), (0.37, TOP + 0.60), (0.37, TOP + 0.66), (0.30, TOP + 0.66), (0.30, TOP + 0.50), (0.0, TOP + 0.50)], sides=16))
    for i, (dx, dy, lean, kind) in enumerate(((-0.10, 0.06, (-0.10, 0.06), "spoon"), (0.12, 0.08, (0.14, 0.10), "spoon"), (0.02, -0.12, (0.03, -0.14), "pin"), (-0.02, 0.14, (-0.02, 0.05), "whisk"))):
        a, b = (kx + dx, ky + dy, TOP + 0.48), (kx + dx + lean[0], ky + dy + lean[1], TOP + 1.12 + 0.05 * i)
        add("Corner_Spoons", c.t(H.OAK, 0.5, 0.95), v1.rod(a, b, 0.032, sides=6))
        if kind == "spoon":
            add("Corner_Spoons", c.t(H.OAK, 0.5, 0.95), lathe(Frame(b, (lean[0], lean[1], 0.64)), 0, 0, [(0.03, -0.03), (0.085, 0.05), (0.095, 0.14), (0.06, 0.22), (0.0, 0.24)], sides=8))
        elif kind == "whisk":
            add("Corner_Whisk", brass, lathe(Frame(b, (lean[0], lean[1], 0.64)), 0, 0, [(0.03, -0.03), (0.07, 0.06), (0.10, 0.18), (0.07, 0.28), (0.0, 0.31)], sides=8))

    # End: open shelves; cream plates, a copper pot, folded linen
    cx = X["End"]
    x0, x1, _ = shell("End", cx, 1.3, carcass=False, rail=False)
    body = c.body("End_Carcass", box(x0, x1, FRONT, 0.0, 0.34, UNDER + 0.01, e=0.0), green, floor=green_in)
    body.pocket(FA, f, rect(cx, (F0 + F1) / 2, 1.08, F1 - F0), depth=2.30)
    for z in (1.25, 2.10):
        add("End_Shelf", green, box(cx - 0.56, cx + 0.56, FRONT + 0.05, -0.25, z, z + 0.07, e=0.0))
    z = F0 - 0.01                                                 # a copper stockpot with a lid and two brass ears
    px, py = cx, FRONT + 0.55
    add("End_Pot", copper, lathe(UP, px, py, [(0.0, z), (0.36, z), (0.38, z + 0.04), (0.38, z + 0.50), (0.40, z + 0.52), (0.40, z + 0.56), (0.0, z + 0.56)], sides=16))
    add("End_Pot", copper, lathe(UP, px, py, [(0.39, z + 0.55), (0.39, z + 0.58), (0.20, z + 0.64), (0.0, z + 0.65)], sides=16))
    add("End_PotEars", brass, lathe(UP, px, py, [(0.05, z + 0.63), (0.075, z + 0.71), (0.0, z + 0.73)], sides=8))
    for sx in (-1, 1):
        add("End_PotEars", brass, chamfer(box(px + sx * 0.36 - 0.06, px + sx * 0.36 + 0.06, py - 0.09, py + 0.09, z + 0.36, z + 0.42, e=0.0), width=0.015))
    z = 1.31
    prof = [(0.0, z)]
    for i in range(6):                                            # six plates in a stack
        z0 = z + i * 0.065
        prof += [(0.20, z0), (0.40, z0 + 0.045), (0.40, z0 + 0.07), (0.29, z0 + 0.055)]
    prof += [(0.18, z + 0.375), (0.0, z + 0.375)]
    add("End_Plates", ceramic, lathe(UP, cx - 0.08, FRONT + 0.52, prof, sides=16))
    add("End_Bowl", stone, lathe(UP, cx + 0.05, FRONT + 1.35, [(0.0, z), (0.18, z), (0.34, z + 0.24), (0.36, z + 0.30), (0.31, z + 0.30), (0.16, z + 0.07), (0.0, z + 0.07)], sides=14))
    for i in range(3):
        add("End_Linen", c.t(LINEN, 0.5, 0.98), chamfer(box(cx - 0.42 + 0.03 * i, cx + 0.42 - 0.03 * i, FRONT + 0.12 + 0.03 * i, FRONT + 0.86 - 0.03 * i, 2.16 + 0.13 * i, 2.30 + 0.13 * i, e=0.0), width=0.03))

    # the main mesh, apart from the modules: an oak shelf on two iron brackets, jars and herbs on it, three copper pans under it
    sx, sz = SHELF
    oak = c.t(H.OAK, 0.50, 0.95)
    add("Wall_Shelf", oak, chamfer(box(sx - 1.35, sx + 1.35, -0.62, 0.0, sz - 0.11, sz, e=0.0), width=0.02))
    add("Wall_Board", oak, chamfer(box(sx - 1.20, sx + 1.20, -0.07, 0.0, sz - 0.62, sz - 0.10, e=0.0), width=0.015))
    for s in (-1, 1):
        bxk = sx + s * 1.05
        br = [(0.0, sz - 0.10), (0.56, sz - 0.10), (0.56, sz - 0.16), (0.14, sz - 0.50), (0.06, sz - 0.60), (0.0, sz - 0.60)]
        add("Wall_Bracket", iron, prism(FX, [(-a, b) for a, b in br][::-1], bxk - 0.035, bxk + 0.035))
    rz, ry = sz - 0.34, -0.40
    add("Wall_Rail", brass, v1.rod((sx - 1.05, ry, rz), (sx + 1.05, ry, rz), 0.028, sides=6))
    for i, (dx, r) in enumerate(((-0.62, 0.36), (0.10, 0.30), (0.70, 0.24))):
        pan, handle = pan_on_wall(sx + dx, rz - 0.20 - r, r, 0.33, rz, hd=0.05)
        add("Wall_Pan", copper, pan)
        add("Wall_PanIron", iron, handle)
    add("Wall_Jar", stone, jar(sx - 0.90, -0.30, sz - 0.01, 0.22, 0.52))
    add("Wall_Jar2", c.t(TILE, 0.5, 0.95), jar(sx - 0.36, -0.30, sz - 0.01, 0.17, 0.40))
    add("Wall_Lid", c.t(H.OAK, 0.4, 0.9), lathe(UP, sx - 0.90, -0.30, [(0.15, sz + 0.44), (0.15, sz + 0.50), (0.05, sz + 0.52), (0.05, sz + 0.57), (0.0, sz + 0.58)], sides=10),
        lathe(UP, sx - 0.36, -0.30, [(0.115, sz + 0.33), (0.115, sz + 0.38), (0.04, sz + 0.40), (0.04, sz + 0.44), (0.0, sz + 0.45)], sides=10))
    hx, hy = sx + 0.72, -0.30                                     # a terracotta pot of herbs
    add("Wall_Pot", c.t(COPPER, 0.30, 0.75), lathe(UP, hx, hy, [(0.0, sz - 0.01), (0.15, sz - 0.01), (0.21, sz + 0.26), (0.23, sz + 0.27), (0.23, sz + 0.33), (0.18, sz + 0.33), (0.17, sz + 0.26), (0.0, sz + 0.26)], sides=12))
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        tip = (hx + 0.20 * math.cos(a), hy + 0.16 * math.sin(a), sz + 0.56 + 0.07 * (k % 3))
        fr = Frame((hx + 0.06 * math.cos(a), hy + 0.06 * math.sin(a), sz + 0.24), (tip[0] - hx, tip[1] - hy, 0.9))
        add("Wall_Herb", c.t(HERB, 0.40, 0.95), lathe(fr, 0, 0, [(0.0, 0.0), (0.035, 0.08), (0.075, 0.24), (0.05, 0.36 + 0.03 * (k % 3)), (0.0, 0.42 + 0.03 * (k % 3))], sides=5))
    add("Wall_Book", c.t(COPPER, 0.25, 0.6), box(sx + 0.02, sx + 0.40, -0.50, -0.06, sz - 0.01, sz + 0.09, e=0.0))
    add("Wall_Book2", c.t(HERB, 0.25, 0.6), box(sx + 0.05, sx + 0.38, -0.47, -0.08, sz + 0.08, sz + 0.16, e=0.0))
    return c.done()


def metal(p, mask, lo, hi):
    """Polished metal, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.60, t)
    lo, hi = np.array(lo), np.array(hi)
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def brass(p, mask):
    metal(p, mask, (0.40, 0.25, 0.07), (1.0, 0.88, 0.50))


def copper(p, mask):
    metal(p, mask, (0.40, 0.15, 0.08), (1.0, 0.70, 0.50))


def marble(p, mask, seed=0):
    """White marble: a clouded white with a few broad, soft grey veins and one fine one, drawn across the slab."""
    if not mask.any():
        return
    P = p.P[mask]
    u = P[:, 0] * 0.62 + P[:, 1] * 0.90 + 0.30 * np.sin(P[:, 0] * 1.4 + seed) + 0.5 * (jp.noise(P, 1.3, 5 + seed) - 0.5)
    w = -P[:, 0] * 0.45 + P[:, 1] + 0.20 * np.sin(P[:, 1] * 2.1 + seed) + 0.3 * (jp.noise(P, 0.9, 7 + seed) - 0.5)
    broad = np.exp(-((((u / 2.3) % 1.0) - 0.5) / 0.040) ** 2)
    fine = np.exp(-((((w / 3.1) % 1.0) - 0.5) / 0.010) ** 2)
    a = np.clip(0.46 * broad + 0.32 * fine, 0, 0.55)
    cloud = 0.985 + 0.035 * (jp.noise(P, 1.6, 9) - 0.5)
    base = np.array([0.965, 0.962, 0.955])[None, :] * cloud[:, None]
    p.colour[mask] = np.clip(base * (1 - a[:, None]) + np.array([0.60, 0.63, 0.68])[None, :] * a[:, None], 0, 1)


def bricks(p, m, u, v, pitch, row):
    """Glazed cream brick tiles in running bond: each a breath lighter or darker, a caught light along its top."""
    j = np.floor(v / row)
    uu = u / pitch + 0.5 * (j % 2)
    i = np.floor(uu)
    fu, fv = uu - i, v / row - j
    tone = 0.955 + 0.07 * ((np.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1.0)
    col = np.array([0.95, 0.92, 0.82])[None, :] * tone[:, None]
    shine = np.exp(-((fv - 0.80) / 0.07) ** 2) * 0.10
    col = 1 - (1 - col) * (1 - shine[:, None])
    col = col * (1 - 0.10 * np.clip(1 - fv / 0.18, 0, 1))[:, None]
    line = (np.minimum(fu, 1 - fu) * pitch < 0.013) | (np.minimum(fv, 1 - fv) * row < 0.013)
    p.colour[m] = np.clip(np.where(line[:, None], np.array([0.62, 0.58, 0.50]), col), 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)

    # marble tops
    tops = H.part(p, "*_Top*")
    marble(p, tops, seed=2)
    drain = H.part(p, "Sink_Top*") & up & (x > SX1 + 0.12) & (x < X["Sink"] + 1.90) & (y > -2.25) & (y < -0.45)
    for k in range(6):                                            # the drainer: flutes cut into the marble, running to the sink
        gy = -2.05 + 0.29 * k
        p.tint(drain & (np.abs(y - gy) < 0.035), (0.70, 0.72, 0.76), 0.85)
        p.tint(drain & (np.abs(y - gy + 0.05) < 0.012), (1.0, 1.0, 1.0), 0.0)
        hl = drain & (np.abs(y - gy - 0.05) < 0.012)
        p.colour[hl] = 1 - (1 - p.colour[hl]) * 0.5
    # green paint: frames, doors with a fielded panel, caps, shelves
    greens = H.part(p, "*_Carcass", "*_Door", "*_Cap", "*_Side", "*_Stile", "End_Shelf")
    p.vary(greens, 0.03, 1.1, seed=3)
    for L, x0, x1, z0, z1, inset in c.fronts:
        m = H.part(p, f"{L}_Door") & (x > x0 - 0.01) & (x < x1 + 0.01) & (z > z0 - 0.01) & (z < z1 + 0.01) & fwd
        if m.any():
            d = np.minimum(np.minimum(x[m] - x0, x1 - x[m]), np.minimum(z[m] - z0, z1 - z[m]))
            groove = np.exp(-((d - inset) / 0.016) ** 2)
            bead = np.exp(-((d - inset - 0.040) / 0.014) ** 2)
            field = np.clip((d - inset - 0.06) / 0.05, 0, 1)
            lit_side = np.where((z1 - z[m] < inset + 0.02) | (x[m] - x0 < inset + 0.02), 1.25, 0.75)      # the groove is darker under the top rail
            col = p.colour[m] * (1 - 0.42 * groove * lit_side)[:, None] * (1 + 0.08 * field)[:, None]
            p.colour[m] = np.clip(1 - (1 - col) * (1 - 0.20 * bead)[:, None], 0, 1)
    inside = H.part(p, "End_Carcass") & (np.abs(x - X["End"]) < 0.55) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > FRONT + 0.03)
    p.tint(inside, (0.80, 0.90, 0.82), 0.20)
    # tiles
    for group, axis, u0, pitch in c.walls:
        m = H.part(p, group) & (z > TOP) & (z < WALL + 0.02) & p.facing((0, -1, 0) if axis == 0 else (1, 0, 0), 0.7)
        if m.any():
            bricks(p, m, p.P[m][:, axis] - u0, z[m] - TOP, pitch, ROW)
    # the sink: white ceramic, a soft shade as it deepens; the plughole
    cer = H.part(p, "Sink_Basin", "Sink_TapHead", "End_Plates")
    p.fill(cer, (0.975, 0.97, 0.955))
    bx, by, bw, bd = BOWL
    deep = H.part(p, "Sink_Basin") & (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01) & (z < SZ1 - 0.03)
    if deep.any():
        p.colour[deep] = p.colour[deep] * (0.93 + 0.07 * np.clip((z[deep] - 2.40) / 0.74, 0, 1))[:, None]
    apron = H.part(p, "Sink_Basin") & fwd                         # the apron: three shallow flutes
    if apron.any():
        dx = (x[apron] - bx)
        fl = np.zeros(dx.shape)
        for k in (-0.62, 0.0, 0.62):
            fl = np.maximum(fl, np.exp(-((dx - k) / 0.20) ** 6))
        fl = fl * (np.abs(z[apron] - (SZ0 + SZ1) / 2) < 0.34)
        edge = np.zeros(dx.shape)
        for k in (-0.62, 0.0, 0.62):
            edge = np.maximum(edge, np.exp(-((np.abs(dx - k) - 0.20) / 0.02) ** 2))
        edge = edge * (np.abs(z[apron] - (SZ0 + SZ1) / 2) < 0.34)
        p.colour[apron] = np.clip(p.colour[apron] * (1 - 0.05 * fl - 0.10 * edge)[:, None], 0, 1)
    plates = H.part(p, "End_Plates")
    if plates.any():
        r = np.hypot(x - (X["End"] - 0.08), y - (FRONT + 0.52))
        p.tint(plates & (r > 0.365), (0.30, 0.52, 0.40), 0.75)    # a green rim
    # metals
    brass(p, H.part(p, "*_Rail", "*_Knob", "*_Pull", "*_Hinge", "Sink_Tap", "Sink_TapCross", "Sink_Plug", "End_PotEars", "Straight_HangSkimmer", "Corner_Whisk"))
    cop = H.part(p, "Straight_HangPan", "Straight_HangLadle", "End_Pot", "Wall_Pan")
    copper(p, cop)
    tin = H.part(p, "Straight_HangPan", "Straight_HangLadle", "Wall_Pan") & fwd       # the tinned insides of the hanging pans
    for (px, pz, r) in c_pans(c):
        m = tin & ((x - px) ** 2 + (z - pz) ** 2 < (r - 0.04) ** 2)
        if m.any():
            rr = np.hypot(x[m] - px, z[m] - pz) / r
            g = 0.62 + 0.26 * np.clip((z[m] - pz) / r * 0.5 + 0.5, 0, 1) - 0.10 * rr
            p.colour[m] = np.clip(g[:, None] * np.array([1.0, 1.0, 1.02])[None, :], 0, 1)
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.075 ** 2), (0.10, 0.10, 0.12))
    skim = H.part(p, "Straight_HangSkimmer") & fwd
    if skim.any():                                                # the skimmer's holes
        dx, dz = x[skim] - (X["Straight"] + 0.80), z[skim] - 3.46
        hole = ((np.abs((dx / 0.07) % 1.0 - 0.5) < 0.22) & (np.abs((dz / 0.07) % 1.0 - 0.5) < 0.22) & (np.hypot(dx, dz) < 0.12))
        col = p.colour[skim]
        col[hole] = np.array([0.16, 0.12, 0.06])
        p.colour[skim] = col
    # the walnut block: end grain in small squares
    block = H.part(p, "Prep_Block")
    if block.any():
        P = p.P[block]
        i = np.floor(P[:, 0] / 0.24)
        j = np.floor(P[:, 1] / 0.24 + 0.5 * (i % 2))
        tone = 0.86 + 0.26 * ((np.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1.0)
        fu, fv = P[:, 0] / 0.24 - i, (P[:, 1] / 0.24 + 0.5 * (i % 2)) % 1.0
        line = (np.minimum(fu, 1 - fu) < 0.035) | (np.minimum(fv, 1 - fv) < 0.035)
        col = np.array([0.50, 0.33, 0.20])[None, :] * tone[:, None]
        p.colour[block] = np.clip(np.where(line[:, None], col * 0.80, col), 0, 1)
    # wood: the shelf, the spoons
    H.wood(p, H.part(p, "Wall_Shelf", "Wall_Board"), axis=0, seed=4, lines=3.0, strength=0.22)
    # stoneware: a darker dipped band at the shoulder, a few specks
    st = H.part(p, "Corner_Crock", "Wall_Jar", "Wall_Jar2", "End_Bowl")
    if st.any():
        P = p.P[st]
        n = jp.noise(P, 0.045, 12)
        col = p.colour[st] * (0.97 + 0.05 * jp.noise(P, 0.4, 3))[:, None]
        col[n > 0.84] = col[n > 0.84] * 0.76
        p.colour[st] = np.clip(col, 0, 1)
    p.tint(H.part(p, "Corner_Crock") & (z > TOP + 0.40), (0.55, 0.40, 0.26), 0.70)
    p.tint(H.part(p, "Wall_Jar") & (z > SHELF[1] + 0.33), (0.55, 0.40, 0.26), 0.70)
    p.tint(H.part(p, "Wall_Jar2") & (z > SHELF[1] + 0.25), (0.30, 0.48, 0.60), 0.75)
    # linen: a red stripe near each fold
    lin = H.part(p, "End_Linen")
    if lin.any():
        s = (np.abs(((x[lin] - X["End"]) / 0.28) % 1.0 - 0.5) < 0.09)
        col = p.colour[lin]
        col[s] = col[s] * 0.25 + np.array([0.70, 0.16, 0.14]) * 0.75
        p.colour[lin] = col
    books = H.part(p, "Wall_Book", "Wall_Book2")
    p.fill(books & (fwd | p.facing((1, 0, 0), 0.7)), (0.93, 0.90, 0.82))
    p.vary(H.part(p, "Wall_Herb"), 0.10, 0.15, seed=6)
    H.jobs(p, c, "colour")

    before = p.colour.copy()
    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    pale = tops | cer | H.part(p, "*_Upstand*", "End_Linen")
    k = p.colour[pale].sum(axis=-1) / np.maximum(before[pale].sum(axis=-1), 1e-4)
    p.colour[pale] = np.clip(before[pale] * k[:, None], 0, 1)             # shaded, not tinted
    p.edges(0.02, 0.28, mask=H.part(p, "*_Rail", "*_Knob", "*_Pull", "*_Hinge", "Sink_Tap", "Sink_TapCross", "End_PotEars", "Wall_Pan", "End_Pot"))


def c_pans(c):
    """The hanging pans' faces: (x, z, radius)."""
    sx, sz = SHELF
    rz = sz - 0.34
    return [(X["Straight"] - 0.75, 3.50, 0.22), (X["Straight"] + 0.05, 3.44, 0.13)] + [(sx + dx, rz - 0.20 - r, r) for dx, r in ((-0.62, 0.36), (0.10, 0.30), (0.70, 0.24))]
