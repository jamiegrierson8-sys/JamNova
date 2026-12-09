"""Counter set tier 5 (C77): the creator's kitchen units.

The kitchen of someone who now earns from cooking videos. Six modules in one asset, each its own
mesh, sharing one texture: deep teal shaker doors with copper knobs and cup pulls, a thick
butcher-block worktop, three rows of cream square tiles, and on top of the tiles a butcher-block
ledge with a warm strip of light under it that washes the tiles.

    Straight  x = 0    a two-door cupboard; three cream canisters with copper lids on the ledge
    Drawers   x = 6    a bank of three drawers; a pot of basil and a pepper mill on the ledge
    Sink      x = 12   a cream apron-front sink with a copper swan-neck tap; a drainer routed into the block
    Prep      x = 18   a drawer over two doors; an end-grain walnut block let into the worktop; a phone
                       on a small tripod at the back, filming the board; cookbooks on the ledge
    Corner    x = 24   2.6 x 2.6, the inside corner of an L
    End       x = 30   1.3 wide, open shelves with cookbooks, a copper pot and cream bowls

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a wall piece drawn apart at x = -5 at the height it hangs: a clapperboard used as the
kitchen's recipe slate, five chalk stars on it.

The paint helpers at the bottom (`copper`, `butcher`, `tiles`, `shaker`) are shared by the oven,
fridge and island of this tier, which import this module for them.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-05-v1", "COUNTER05", 5.9
TEAL, BLOCK, COPPER, CREAM, DARK, LED, SLATE, MUSTARD, BRICK, GREEN = (H.X[i] for i in range(10))
TOP, UNDER, NOSE = 3.20, 2.96, -2.66                             # the worktop's top and underside, its front edge
FACE, FRONT = -2.50, -2.57                                       # the carcass's front, the doors' front
F0, F1 = 0.44, 2.88                                              # the fronts, bottom to top
ROW, ROWS = 0.40, 3                                              # a tile, and how many rows
WALL = TOP + ROW * ROWS                                          # the top of the tiles: the ledge lies on them
LEDGE, LEDGE_Y = WALL + 0.10, -0.46                              # the ledge's top and its front edge
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
SINK = (X["Sink"] - 0.72, -1.43, 1.95, 1.85)                     # the bowl: middle, width, depth
BLOCKP = (X["Prep"], -1.06, 2.9, 1.6)                            # the walnut block
CL = X["Corner"] - 1.3                                           # the corner's second wall
SIGN = (-5.0, 5.0)                                               # the slate's middle
PHONE = (X["Prep"] + 1.60, -0.36, TOP + 0.70)                    # the phone's middle
PHONE_N = (-0.30, -0.92, 0.24)                                   # the way its screen looks
MOVING = {"Straight": dict(parts=["Straight*", "Lit_Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*", "Lit_Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*", "Lit_Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*", "Lit_Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*", "Lit_Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*", "Lit_End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(BLOCKP[0], BLOCKP[1], TOP + 0.016), yaw=0.0, note="COUNTER05_Prep: a chopping board (2.6 x 1.7), on the walnut block"),
          "Bowl": dict(at=(SINK[0], SINK[1], 2.40), yaw=0.0, note="COUNTER05_Sink: the bowl's floor (1.95 x 1.85 inside)"),
          "Drainer": dict(at=(X["Sink"] + 1.15, -1.35, TOP), yaw=0.0, note="COUNTER05_Sink: the routed drainer (1.4 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.35, TOP), yaw=0.0, note="COUNTER05_Straight: the middle of its worktop")}
WEIGHTS = {"*_Top*": 1.3, "*_Door": 1.3, "*_Panel": 1.2, "*_Drawer": 1.3, "Prep_Block": 1.2, "Sink_Basin": 1.0, "*Back": 0.2, "*_Upstand*": 1.0, "*_Ledge*": 0.7,
           "End_Carcass": 0.8, "*_Carcass": 0.45, "*_Plinth": 0.25, "Slate": 1.5, "SlateFrame": 0.9, "Clapper": 1.3}
INFO = dict(tier=5, name="Creator's kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20; tiles and a lit ledge to 4.50",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "Every module carries its strip of light under the ledge (painted lit). The main mesh COUNTER05 is a wall piece, a clapperboard recipe slate "
                  "2.4 x 1.9, drawn 5 studs to the left of the origin with its middle 5.0 above the floor.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]


def slab(x0, x1, back=0.0, nose=NOSE):
    """A length of worktop from `back` forward: a thick block, its front edge eased."""
    e = 0.035
    pts = [(back, UNDER), (back, TOP), (nose + e, TOP), (nose, TOP - e), (nose, UNDER + e), (nose + e, UNDER), (FACE, UNDER)]
    return prism(FX, pts, x0, x1)


def cup(x, z, y=FRONT, w=0.62):
    """A cup pull: a copper hood on a drawer front, open underneath."""
    pts = [(y + 0.012, z + 0.10), (y - 0.09, z + 0.10), (y - 0.14, z + 0.05), (y - 0.14, z - 0.06), (y - 0.115, z - 0.06), (y - 0.115, z + 0.03), (y - 0.08, z + 0.07), (y + 0.012, z + 0.07)]
    return prism(FX, pts, x - w / 2, x + w / 2)


def knob(x, z, d=-FRONT, r=0.105):
    """A round copper knob on a door, standing out of depth d."""
    return lathe(FA, x, z, [(r * 0.55, d - 0.006), (r * 0.42, d + 0.07), (r, d + 0.10), (r, d + 0.135), (r * 0.6, d + 0.165), (0.0, d + 0.17)], sides=10)


def frame(x0, x1, z0, z1, fw, d0, d1):
    """A shaker front's frame: a rectangle with a rectangular hole, between two depths towards -Y."""
    cx, cz, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    return H.ring(FA, rect(cx, cz, w, h), rect(cx, cz, w - 2 * fw, h - 2 * fw), d0, d1)


def canister(x, y, z, r, h):
    return lathe(UP, x, y, [(0.0, z), (r, z), (r * 1.04, z + h * 0.5), (r, z + h), (0.0, z + h)], sides=12)


def lid(x, y, z, r):
    return lathe(UP, x, y, [(r * 1.08, z - 0.01), (r * 1.08, z + 0.05), (r * 0.5, z + 0.08), (0.05, z + 0.09), (0.05, z + 0.14), (0.0, z + 0.15)], sides=12)


def leaf(bx, by, s, turn):
    """A pointed leaf from its stalk end (bx, by): size s, turned `turn` degrees from straight up."""
    a = math.radians(turn)
    co, si = math.cos(a), math.sin(a)
    pts = [(0.0, 0.0), (0.28, 0.26), (0.40, 0.62), (0.28, 0.92), (0.0, 1.24), (-0.28, 0.92), (-0.40, 0.62), (-0.28, 0.26)]
    return [(bx + s * (x * co - y * si), by + s * (x * si + y * co)) for x, y in pts]


def make():
    c = H.Asset(MOD)
    add = c.add
    teal, panel, inside = c.t(TEAL, 0.42, 0.95), c.t(TEAL, 0.30, 0.82), c.t(TEAL, 0.15, 0.60)
    block, copper_, cream = c.t(BLOCK, 0.45, 0.92), c.t(COPPER, 0.40, 0.98), c.t(CREAM, 0.50, 0.98)
    dark, slate = c.t(DARK, 0.25, 0.70), c.t(SLATE, 0.35, 0.80)
    led = kit.flat(LED, 0.95)
    c.fronts, c.walls = [], []

    def wall(L, x0, x1, n):
        """The tiles behind a module, the ledge on top of them, the strip of light under the ledge."""
        a, b = x0 + 0.009, x1 - 0.009                                    # a hair short of the module's ends: no end face in one plane with the worktop's or the ledge's
        add(f"{L}_Upstand", cream, box(a, b, -0.144, -0.09, TOP, WALL, e=0.0))
        add(f"{L}_UpstandBack", cream, box(a, b, -0.09, -0.03, TOP, WALL, e=0.0))        # the wall side: its own part, with little texture
        add(f"{L}_Ledge", block, box(x0, x1, LEDGE_Y, -0.02, WALL, LEDGE, e=0.0))
        add(f"Lit_{L}Strip", led, box(x0 + 0.06, x1 - 0.06, -0.44, -0.36, WALL - 0.075, WALL + 0.01, e=0.0))
        c.walls.append((f"{L}_Upstand", 0, x0, (x1 - x0) / n))

    def shell(L, cx, w, top=True, carcass=True):
        """What every module has: kickboard, carcass, worktop, tiles and ledge."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Plinth", dark, box(x0 + 0.05, x1 - 0.05, -2.34, -0.05, 0.0, 0.37, e=0.0))
        if carcass:
            add(f"{L}_Carcass", teal, box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0))
        if top:
            add(f"{L}_Top", block, slab(x0, x1))
        wall(L, x0, x1, 10 if w > 3 else 3)
        return x0, x1

    def door(L, x0, x1, z0, z1, fw=0.27):
        """A shaker door: a frame standing proud of its panel."""
        add(f"{L}_Door", teal, frame(x0, x1, z0, z1, fw, -FACE - 0.03, -FRONT))
        add(f"{L}_Panel", panel, box(x0 + fw - 0.012, x1 - fw + 0.012, FRONT + 0.04, FACE + 0.02, z0 + fw - 0.012, z1 - fw + 0.012, e=0.0))
        c.fronts.append((L, x0, x1, z0, z1, fw))

    def drawer(L, x0, x1, z0, z1):
        """A plain drawer front with a cup pull."""
        add(f"{L}_Drawer", teal, chamfer(box(x0, x1, FRONT, FACE + 0.03, z0, z1, e=0.0), width=0.022))
        add(f"{L}_Pull", copper_, cup((x0 + x1) / 2, (z0 + z1) / 2 + 0.02))

    def doors(L, cx, z0, z1):
        door(L, cx - 1.95, cx - 0.03, z0, z1)
        door(L, cx + 0.03, cx + 1.95, z0, z1)
        for sx in (-1, 1):
            add(f"{L}_Pull", copper_, knob(cx + sx * 0.165, z1 - 0.50))

    # Straight: two doors; three canisters on the ledge
    cx = X["Straight"]
    shell("Straight", cx, 4.0)
    doors("Straight", cx, F0, F1)
    for i, (dx, r, h) in enumerate(((-1.42, 0.17, 0.50), (-0.98, 0.15, 0.42), (-0.60, 0.13, 0.34))):
        add("Straight_Jar", cream, canister(cx + dx, -0.25, LEDGE - 0.01, r, h))
        add("Straight_JarLid", copper_, lid(cx + dx, -0.25, LEDGE - 0.01 + h, r))

    # Drawers: a shallow drawer over two deep ones; basil and a pepper mill on the ledge
    cx = X["Drawers"]
    shell("Drawers", cx, 4.0)
    for z0, z1 in ((2.32, F1), (1.40, 2.27), (F0, 1.35)):
        drawer("Drawers", cx - 1.95, cx + 1.95, z0, z1)
    px, py, z = cx + 1.25, -0.25, LEDGE - 0.01
    add("Drawers_Pot", copper_, lathe(UP, px, py, [(0.0, z), (0.12, z), (0.17, z + 0.27), (0.185, z + 0.30), (0.14, z + 0.30), (0.13, z + 0.24), (0.0, z + 0.24)], sides=12))
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        fr = Frame((px, py, z + 0.22), (-math.sin(a), math.cos(a), 0.0))
        add("Drawers_Leaf", c.t(GREEN, 0.40, 0.95), prism(fr, leaf(0.0, 0.0, 0.26 + 0.04 * (k % 3), (-1) ** k * (20 + 12 * (k % 3))), -0.012, 0.012))
    mx = cx + 0.72
    add("Drawers_Mill", block, lathe(UP, mx, py, [(0.0, z), (0.10, z), (0.11, z + 0.05), (0.07, z + 0.20), (0.095, z + 0.36), (0.075, z + 0.44), (0.0, z + 0.44)], sides=10))
    add("Drawers_MillCap", copper_, lathe(UP, mx, py, [(0.08, z + 0.43), (0.085, z + 0.48), (0.03, z + 0.51), (0.03, z + 0.56), (0.0, z + 0.57)], sides=10))

    # Sink: a cream apron-front basin set into the block; a swan-neck tap; the block left and right of it, a strip behind
    cx = X["Sink"]
    x0, x1 = shell("Sink", cx, 4.0, top=False, carcass=False)
    bx, by, bw, bd = SINK
    s0, s1 = bx - 1.10, bx + 1.10                                       # the basin's outside
    add("Sink_Top", block, slab(x0, s0 + 0.012), slab(s1 - 0.012, x1))
    add("Sink_TopBack", block, box(s0 + 0.012, s1 - 0.012, -0.37, 0.0, UNDER, TOP, e=0.0))
    basin = c.body("Sink_Basin", chamfer(box(s0, s1, NOSE + 0.02, -0.36, 2.26, TOP - 0.05, e=0.0), width=0.04), cream, floor=cream)
    basin.pocket(UP, TOP - 0.05, kit.rrect(bx, by, bw, bd, 0.16, 3), depth=TOP - 0.05 - 2.40)
    carcass = c.body("Sink_Carcass", box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0), teal)             # one box; the basin drops into a well in its top
    carcass.pocket(UP, UNDER, rect(bx, (FACE - 0.36) / 2, s1 - s0 - 0.06, -0.36 - FACE - 0.06), depth=UNDER - 2.29)
    add("Sink_Plug", copper_, lathe(UP, bx, by, [(0.14, 2.38), (0.14, 2.43), (0.0, 2.43)], sides=12))
    ty = -0.19
    add("Sink_Tap", copper_, lathe(UP, bx, ty, [(0.13, TOP - 0.03), (0.13, TOP + 0.05), (0.075, TOP + 0.10), (0.06, TOP + 0.30), (0.0, TOP + 0.30)], sides=10))
    neck = [(ty, TOP + 0.25), (ty, TOP + 0.80), (ty - 0.10, TOP + 0.96), (ty - 0.30, TOP + 1.04), (ty - 0.52, TOP + 0.98), (ty - 0.64, TOP + 0.84), (ty - 0.66, TOP + 0.66)]
    for a, b in zip(neck[:-1], neck[1:]):
        add("Sink_Tap", copper_, v1.rod((bx, a[0], a[1]), (bx, b[0], b[1]), 0.05, sides=8))
    add("Sink_Tap", copper_, lathe(Frame((bx, ty - 0.66, TOP + 0.70), (0, 0, -1)), 0, 0, [(0.052, 0.0), (0.065, 0.10), (0.0, 0.10)], sides=8))
    for sx in (-1, 1):
        hx = bx + sx * 0.36
        add("Sink_Tap", copper_, lathe(UP, hx, ty, [(0.085, TOP - 0.03), (0.085, TOP + 0.04), (0.05, TOP + 0.08), (0.05, TOP + 0.20), (0.07, TOP + 0.23), (0.0, TOP + 0.27)], sides=8))
        add("Sink_TapLever", copper_, v1.rod((hx, ty, TOP + 0.21), (hx + sx * 0.02, ty - 0.24, TOP + 0.27), 0.03, sides=6))
        add("Sink_TapEnd", cream, lathe(Frame((hx + sx * 0.02, ty - 0.22, TOP + 0.265), (0, -1, 0.25)), 0, 0, [(0.042, 0.0), (0.048, 0.07), (0.0, 0.09)], sides=8))
    door("Sink", cx - 1.95, cx - 0.03, F0, 2.20)
    door("Sink", cx + 0.03, cx + 1.95, F0, 2.20)
    for sx in (-1, 1):
        add("Sink_Pull", copper_, knob(cx + sx * 0.165, 2.20 - 0.50))

    # Prep: a drawer over two doors; a walnut end-grain block in the worktop; a phone on a tripod; cookbooks on the ledge
    cx = X["Prep"]
    x0, x1 = shell("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0), block)
    top.seat("Prep_Block", UP, TOP, kit.rrect(BLOCKP[0], BLOCKP[1], BLOCKP[2], BLOCKP[3], 0.06, 2), c.t(H.WALNUT, 0.45, 0.90), depth=0.06, proud=0.016)
    add("Prep_TopNose", block, slab(x0, x1, back=-1.95))
    drawer("Prep", cx - 1.95, cx + 1.95, 2.32, F1)
    doors("Prep", cx, F0, 2.27)
    ox, oy, oz = PHONE
    fr = Frame(PHONE, PHONE_N)
    add("Prep_Phone", dark, chamfer(prism(fr, kit.rrect(0, 0, 0.44, 0.80, 0.06, 2), -0.035, 0.03), width=0.012))
    add("Lit_PrepScreen", kit.flat(LED, 0.5), prism(fr, kit.rrect(0, 0, 0.37, 0.72, 0.04, 2), 0.02, 0.048))
    hub = (ox + 0.03, oy + 0.10, TOP + 0.40)
    add("Prep_Tripod", dark, v1.rod(hub, (ox + 0.012, oy + 0.035, oz - 0.10), 0.035, sides=6), lathe(UP, hub[0], hub[1], [(0.0, hub[2] - 0.06), (0.06, hub[2] - 0.04), (0.06, hub[2] + 0.04), (0.0, hub[2] + 0.06)], sides=8))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        add("Prep_Tripod", dark, v1.rod(hub, (hub[0] + 0.25 * math.cos(a), hub[1] + 0.21 * math.sin(a), TOP - 0.01), 0.024, sides=5))
    for i, (w, h, cell) in enumerate(((0.11, 0.56, BRICK), (0.14, 0.62, CREAM), (0.10, 0.50, MUSTARD), (0.12, 0.58, TEAL))):
        bx0 = cx - 1.70 + sum(v[0] + 0.012 for v in ((0.11,), (0.14,), (0.10,), (0.12,))[:i])
        add(f"Prep_Book{i + 1}", c.t(cell, 0.45, 0.92), box(bx0, bx0 + w, -0.42, -0.08, LEDGE - 0.01, LEDGE + h, e=0.0))

    # Corner: a square of worktop in the angle of two walls, tiles and ledge on both
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", dark, box(x0 + 0.05, x1 - 0.26, -2.34, -0.05, 0.0, 0.37, e=0.0))
    add("Corner_Carcass", teal, box(x0, x1, -2.6, 0.0, 0.34, UNDER, e=0.0))
    add("Corner_Top", block, box(x0, x1, -2.6, 0.0, UNDER, TOP, e=0.0))
    wall("Corner", x0, x1, 6)
    add("Corner_UpstandL", cream, box(x0 + 0.09, x0 + 0.144, -2.591, -0.144, TOP, WALL, e=0.0))
    add("Corner_UpstandLBack", cream, box(x0 + 0.03, x0 + 0.09, -2.591, -0.144, TOP, WALL, e=0.0))
    add("Corner_LedgeL", block, box(x0 + 0.02, x0 - LEDGE_Y, -2.6, LEDGE_Y, WALL, LEDGE, e=0.0))
    add("Lit_CornerStripL", led, box(x0 + 0.36, x0 + 0.44, -2.54, -0.50, WALL - 0.075, WALL + 0.01, e=0.0))
    c.walls.append(("Corner_UpstandL", 1, -2.6, 2.6 / 6))

    # End: open shelves; cookbooks standing, a copper pot, a stack of cream bowls
    cx = X["End"]
    x0, x1 = shell("End", cx, 1.3, carcass=False)
    body = c.body("End_Carcass", box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0), teal, floor=inside)
    body.pocket(FA, -FACE, rect(cx, (F0 + F1) / 2, 1.14, F1 - F0), depth=2.30)
    for z in (1.22, 2.06):
        add("End_Shelf", block, box(cx - 0.60, cx + 0.60, FACE + 0.03, -0.17, z, z + 0.06, e=0.0))
    z = F0 - 0.01                                                        # the bottom: a copper pot with two ears
    add("End_Pot", copper_, lathe(UP, cx, FACE + 0.56, [(0.0, z), (0.36, z), (0.40, z + 0.06), (0.40, z + 0.46), (0.43, z + 0.48), (0.43, z + 0.52), (0.0, z + 0.52)], sides=16))
    add("End_PotLid", copper_, lathe(UP, cx, FACE + 0.56, [(0.41, z + 0.51), (0.41, z + 0.54), (0.20, z + 0.61), (0.06, z + 0.62), (0.06, z + 0.67), (0.0, z + 0.68)], sides=16))
    z = 1.27                                                             # the middle: five cream bowls in a stack
    prof = [(0.0, z)]
    for i in range(4):
        z0 = z + i * 0.085
        prof += [(0.17, z0), (0.40, z0 + 0.15), (0.40, z0 + 0.175), (0.33, z0 + 0.145)]
    prof += [(0.15, z + 0.345), (0.0, z + 0.345)]
    add("End_Bowls", cream, lathe(UP, cx, FACE + 0.56, prof, sides=16))
    for i, (w, h, cell) in enumerate(((0.13, 0.60, MUSTARD), (0.11, 0.52, BRICK), (0.15, 0.64, CREAM), (0.12, 0.56, GREEN), (0.13, 0.60, COPPER), (0.11, 0.50, CREAM))):      # the top: cookbooks, spines out
        bx0 = cx - 0.46 + sum(v + 0.012 for v in (0.13, 0.11, 0.15, 0.12, 0.13, 0.11)[:i])
        add(f"End_Book{i + 1}", c.t(cell, 0.45, 0.92), box(bx0, bx0 + w, FACE + 0.10, FACE + 0.62, 2.11, 2.12 + h, e=0.0))

    # the main mesh, apart from the modules: a clapperboard used as the recipe slate
    sx, sz = SIGN
    add("SlateFrame", block, frame(sx - 1.20, sx + 1.20, sz - 0.86, sz + 0.56, 0.11, 0.0, 0.10))
    add("Slate", slate, box(sx - 1.10, sx + 1.10, -0.06, -0.012, sz - 0.76, sz + 0.46, e=0.0))
    add("Clapper", cream, box(sx - 1.20, sx + 1.20, -0.115, -0.012, sz + 0.555, sz + 0.76, e=0.0))        # the fixed bar, on the frame
    a = math.radians(11)                                                 # the stick, lifted a little on its hinge at the left
    co, si = math.cos(a), math.sin(a)
    hx, hz = sx - 1.14, sz + 0.80
    stick = [(hx + x * co - z * si, hz + x * si + z * co) for x, z in ((-0.06, -0.04), (2.34, -0.04), (2.34, 0.16), (-0.06, 0.16))]
    add("Clapper", cream, prism(FA, stick, 0.03, 0.135))
    add("ClapperPin", copper_, lathe(FA, hx + 0.02, hz + 0.05, [(0.075, 0.12), (0.075, 0.155), (0.04, 0.17), (0.0, 0.17)], sides=10))
    c.clap = (hx, hz, co, si)
    c.picture("colour", "Slate", FA, sx, sz - 0.15, 2.20, 1.22, "recipe", depth=0.06, tol=0.01, cos=0.9)
    return c.done()


# ---------------------------------------------------------------- paint shared by the four assets of tier 5

CU = (np.array([0.30, 0.10, 0.05]), np.array([0.78, 0.37, 0.18]), np.array([0.99, 0.74, 0.52]))     # copper: its shadow, itself, its shine


def copper(p, mask):
    """Polished copper, painted by what it mirrors: a pale sky above, the warm room below, a dark line between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.55, t)
    lo, mid, hi = CU
    a, b = np.clip(t / 0.6, 0, 1)[:, None], np.clip((t - 0.6) / 0.4, 0, 1)[:, None]
    p.colour[mask] = (lo * (1 - a) + mid * a) * (1 - b) + hi * b


def plate(p, mask, z0, z1):
    """A flat upright copper plate: sky in its upper half, a dark line, the floor's warmth below."""
    if not mask.any():
        return
    v = np.clip((p.P[mask][:, 2] - z0) / (z1 - z0), 0, 1)
    t = np.where(v > 0.55, 0.62 + 0.38 * (v - 0.55) / 0.45, np.where(v > 0.42, 0.22 + 0.40 * (v - 0.42) / 0.13, 0.60 - 0.38 * v / 0.42))
    lo, mid, hi = CU
    a, b = np.clip(t / 0.6, 0, 1)[:, None], np.clip((t - 0.6) / 0.4, 0, 1)[:, None]
    p.colour[mask] = (lo * (1 - a) + mid * a) * (1 - b) + hi * b


def _hash(*k):
    s = sum(v * q for v, q in zip(k, (12.9898, 78.233, 37.719)))
    return (np.sin(s) * 43758.5453) % 1.0


def butcher(p, mask, along=0, across=1, stave=0.26, length=1.7, seed=0.0):
    """Butcher block: staves side by side, each of short lengths butted end to end, every length a tone of its own."""
    if not mask.any():
        return
    P = p.P[mask]
    j = np.floor(P[:, across] / stave)
    u = P[:, along] / length + _hash(j, seed)
    i = np.floor(u)
    h = _hash(i, j, seed)
    col = p.colour[mask] * (0.88 + 0.22 * h)[:, None]
    col[:, 0] *= 1.0 + 0.05 * (_hash(j, i, 3.0 + seed) - 0.5)
    q = P.copy()
    q[:, along] *= 0.07                                                  # the grain: drawn out along each length
    col *= (0.93 + 0.14 * jp.noise(q, 0.022, 5))[:, None]
    fv, fu = P[:, across] / stave - j, u - i
    line = (np.minimum(fv, 1 - fv) * stave < 0.007) | (np.minimum(fu, 1 - fu) * length < 0.007)
    col[line] *= 0.70
    p.colour[mask] = np.clip(col, 0, 1)


def endgrain(p, mask, cell=0.24):
    """An end-grain block: small squares, laid like bricks, rings faintly in each."""
    if not mask.any():
        return
    P = p.P[mask]
    i = np.floor(P[:, 0] / cell)
    v = P[:, 1] / cell + 0.5 * (i % 2)
    j = np.floor(v)
    fu, fv = P[:, 0] / cell - i, v - j
    tone = 0.82 + 0.36 * _hash(i, j)
    r = np.hypot(fu - 0.5 - 0.6 * (_hash(j, i) - 0.5), fv - 0.5)
    rings = 0.94 + 0.06 * np.sin(r * 38.0)
    col = p.colour[mask] * (tone * rings)[:, None]
    line = (np.minimum(fu, 1 - fu) < 0.035) | (np.minimum(fv, 1 - fv) < 0.035)
    col[line] *= 0.72
    p.colour[mask] = np.clip(col, 0, 1)


def tiles(p, mask, axis, u0, pitch, z0=TOP, row=ROW, seed=0.0):
    """Cream square tiles: each a shade of its own, a soft glaze, sand-coloured grout."""
    if not mask.any():
        return
    P = p.P[mask]
    u, v = (P[:, axis] - u0) / pitch, (P[:, 2] - z0) / row
    i, j = np.floor(u), np.floor(v)
    fu, fv = u - i, v - j
    col = p.colour[mask] * (0.93 + 0.10 * _hash(i, j, seed))[:, None]
    col = 1 - (1 - col) * (1 - 0.22 * np.clip(1 - np.hypot(fu - 0.30, fv - 0.72) / 0.45, 0, 1) ** 2)[:, None]       # a soft highlight, up and to the left
    edge = np.minimum(np.minimum(fu, 1 - fu) * pitch, np.minimum(fv, 1 - fv) * row)
    col *= (0.90 + 0.10 * np.clip(edge / 0.05, 0, 1))[:, None]                                                     # the glaze rolls off at the edges
    grout = edge < 0.02
    col[grout] = np.array([0.66, 0.58, 0.46])
    p.colour[mask] = np.clip(col, 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)

    # the block: worktops and ledges in staves along the run; the frame of the slate
    tops = H.part(p, "*_Top*", "*_Ledge*", "End_Shelf")
    butcher(p, tops & ~p.facing((1, 0, 0), 0.7) & ~p.facing((-1, 0, 0), 0.7))
    butcher(p, H.part(p, "Corner_LedgeL"), along=1, across=0)
    butcher(p, H.part(p, "SlateFrame"), along=0, across=2, stave=0.11, length=1.3)
    H.wood(p, H.part(p, "Drawers_Mill"), axis=2, seed=4, lines=3.0, strength=0.25)
    endgrain(p, H.part(p, "Prep_Block"))
    drain = H.part(p, "Sink_Top") & up & (x > X["Sink"] + 0.50) & (x < X["Sink"] + 1.80) & (y > -2.25) & (y < -0.55)        # five grooves routed into the block
    if drain.any():
        g = np.abs(((x[drain] - X["Sink"] - 0.50) / 0.26) % 1.0 - 0.5)
        col = p.colour[drain]
        col[g < 0.11] *= 0.62
        col[(g > 0.11) & (g < 0.17)] = 1 - (1 - col[(g > 0.11) & (g < 0.17)]) * 0.80
        p.colour[drain] = col
    # teal paint: even, a touch deeper in the panels
    paintwork = H.part(p, "*_Carcass*", "*_Door", "*_Panel", "*_Drawer")
    p.vary(paintwork, 0.025, 1.1, seed=3)
    inside = H.part(p, "End_Carcass") & (np.abs(x - X["End"]) < 0.58) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > FACE + 0.02)
    p.tint(inside, (0.55, 0.70, 0.70), 0.30)
    # tiles
    for group, axis, u0, pitch in c.walls:
        tiles(p, H.part(p, group) & p.facing((0, -1, 0) if axis == 0 else (1, 0, 0), 0.7), axis, u0, pitch)
    # the basin: cream ceramic, greyer and cooler as it deepens; a copper waste
    bx, by, bw, bd = SINK
    basin = H.part(p, "Sink_Basin")
    p.vary(basin, 0.015, 0.9, seed=6)
    deep = basin & (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01) & (z < TOP - 0.06)
    if deep.any():
        p.colour[deep] = p.colour[deep] * (0.80 + 0.20 * np.clip((z[deep] - 2.40) / 0.70, 0, 1))[:, None]
    # copper
    copper(p, H.part(p, "*_Pull", "*_JarLid", "Drawers_Pot", "Drawers_MillCap", "Sink_Tap", "Sink_TapLever", "Sink_Plug", "End_Pot", "End_PotLid", "ClapperPin"))
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.07 ** 2), (0.10, 0.08, 0.07))
    p.fill(H.part(p, "Drawers_Pot") & up & (np.hypot(x - X["Drawers"] - 1.25, y + 0.25) < 0.135), (0.20, 0.14, 0.10))
    # ceramics and books
    jars = H.part(p, "Straight_Jar")
    if jars.any():                                                       # a teal band round each canister
        zz = z[jars] - LEDGE
        col = p.colour[jars]
        col[(zz > 0.10) & (zz < 0.17)] = np.array([0.10, 0.36, 0.40])
        p.colour[jars] = col
    bowls = H.part(p, "End_Bowls")
    p.tint(bowls & (np.hypot(x - X["End"], y - (FACE + 0.56)) > 0.375), (0.16, 0.46, 0.50), 0.75)
    books = H.part(p, "Prep_Book*", "End_Book*")
    p.fill(books & up, (0.93, 0.90, 0.82))
    spine = books & fwd
    if spine.any():                                                      # a pale band and a small mark on each spine
        zz = z[spine]
        base = np.where(zz > 4.0, LEDGE, 2.11)
        col = p.colour[spine]
        band = (zz - base > 0.34) & (zz - base < 0.40)
        col[band] = col[band] * 0.3 + np.array([0.96, 0.92, 0.80]) * 0.7
        p.colour[spine] = col
    p.vary(H.part(p, "Drawers_Leaf"), 0.09, 0.2, seed=6)
    # the phone: a dark case; a lens ring on its back
    # the slate: chalk dust; the clapper's bars in slanted stripes
    slate_ = H.part(p, "Slate")
    if slate_.any():
        P = p.P[slate_]
        p.colour[slate_] = np.clip(p.colour[slate_] * (0.90 + 0.25 * jp.noise(P, 0.5, 4))[:, None] + 0.03 * jp.noise(P, 0.12, 9)[:, None], 0, 1)
    clap = H.part(p, "Clapper") & fwd
    if clap.any():
        hx, hz, co, si = c.clap
        P = p.P[clap]
        stick = P[:, 2] > SIGN[1] + 0.762 + (P[:, 0] - hx) * 0.0
        dx, dz = P[:, 0] - hx, P[:, 2] - hz
        u_s, v_s = dx * co + dz * si, -dx * si + dz * co                 # along and across the lifted stick
        on_stick = (v_s > -0.045) & (v_s < 0.165) & stick
        s = np.where(on_stick, u_s + 0.9 * v_s, P[:, 0] - (SIGN[0] - 1.2) - 0.9 * (P[:, 2] - SIGN[1] - 0.555))
        dark_ = (s / 0.30) % 1.0 < 0.5
        p.colour[clap] = np.where(dark_[:, None], np.array([0.10, 0.11, 0.12]), np.array([0.95, 0.93, 0.86]))
    p.fill(H.part(p, "Clapper") & ~fwd, (0.12, 0.12, 0.13))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    p.edges(0.02, 0.28, mask=H.part(p, "*_Pull", "Sink_Tap", "Sink_TapLever", "*_JarLid", "End_Pot", "End_PotLid"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    screen = H.part(p, "Lit_PrepScreen")
    if screen.any():                                                     # what the phone sees: the board from above, a carrot on it, a red dot recording
        fr = Frame(PHONE, PHONE_N)
        P = p.P[screen] - np.array(fr.o)
        u, v = P @ np.array(fr.r), P @ np.array(fr.u)
        col = np.tile(np.array([0.13, 0.30, 0.33]), (len(u), 1))
        col[(np.abs(u) < 0.13) & (np.abs(v + 0.05) < 0.20)] = np.array([0.86, 0.62, 0.36])
        col[(np.abs(u - 0.01 - 0.3 * (v + 0.05)) < 0.028) & (np.abs(v + 0.05) < 0.13)] = np.array([0.98, 0.50, 0.12])
        col[np.hypot(u + 0.11, v - 0.28) < 0.032] = np.array([1.0, 0.16, 0.14])
        col[(np.abs(v + 0.30) < 0.012) & (np.abs(u) < 0.10)] = np.array([0.95, 0.95, 0.92])
        p.colour[screen] = col
    H.jobs(p, c, "lit")
    rest = ~lit
    strips = H.part(p, "Lit_*Strip*")
    p.spill(strips, (1.0, 0.68, 0.30), radius=1.3, amount=0.62, onto=rest & H.part(p, "*_Upstand*", "*_Top*", "Sink_Tap", "Prep_Phone", "Prep_Tripod", "*_Ledge*"), points=600)
