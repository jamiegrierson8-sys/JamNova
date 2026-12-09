"""Counter set tier 6 (C77): the chef's steel tables.

Six modules in one asset, each its own mesh, sharing one texture: restaurant tables in brushed
stainless steel on square legs with black feet, under two rows of white wall tiles capped in steel.

    Straight  x = 0    an open prep table: a shelf underneath with nested gastronorm pans, a stockpot and an ingredient bin
    Drawers   x = 6    a bank of three steel drawers with folded pulls and label cards
    Sink      x = 12   a deep pot-wash bowl and a ribbed drainer; a tall pre-rinse tap, its sprung hose hanging from a hook; a bucket below
    Prep      x = 18   a refrigerated prep counter: a maple board let into the top, a cold rail of six tubs behind it, two doors and a read-out
    Corner    x = 24   2.6 x 2.6, the inside corner of an L
    End       x = 30   1.3 wide, an open rack: a pot, a stack of plates, towels and squeeze bottles

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a wall rack, drawn apart at x = -5 at the height it hangs: a steel shelf of mixing bowls,
spice tins and a pepper mill over a maple magnet strip of five knives.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-06-v1", "COUNTER06", 6.5
METAL, ENAMEL, IRON, TILE, MAPLE, SCREEN, FOOD = (H.X[i] for i in range(7))
TOP, UNDER, NOSE = 3.20, 3.06, -2.66                             # the worktop's top and underside, its front edge
FACE, FRONT = -2.50, -2.57                                       # a cabinet's front, its doors' front
F0, F1, LEGZ = 0.46, 2.96, 0.40                                  # the fronts, bottom to top; where a cabinet stands on its legs
WALL, ROW = 4.02, 0.36                                           # the top of the upstand, a tile's height
SHELF = 0.80                                                     # an open table's lower shelf
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
BOWL = (X["Sink"] - 0.72, -1.28, 2.0, 1.7)                       # the sink's bowl: middle, width, depth
DEEP = 2.20                                                      # its floor
TAP = (X["Sink"] - 0.72, -0.27)
BLOCK = (X["Prep"], -1.62, 2.9, 1.6)                             # the maple board
RAIL = (X["Prep"], -0.47, 3.60, 0.50)                            # the cold rail
CHILL = (X["Prep"] + 1.38, 2.66, 0.62, 0.26)                     # the prep counter's read-out: middle, width, height
CL = X["Corner"] - 1.3                                           # the corner's second wall
RACK = (-5.0, 5.55, 3.4, 0.86)                                   # the wall rack: middle, the shelf's top, width, depth
STRIP = 4.78                                                     # the knife strip's middle
KNIVES = [(-6.10, "chef"), (-5.55, "cleaver"), (-4.95, "bread"), (-4.42, "santoku"), (-3.95, "paring")]
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*", "Lit_Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(BLOCK[0], BLOCK[1], TOP + 0.016), yaw=0.0, note="COUNTER06_Prep: a chopping board (2.6 x 1.7), on the maple board"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], DEEP), yaw=0.0, note="COUNTER06_Sink: the bowl's floor (1.95 x 1.65 inside, 1.0 deep)"),
          "Drainer": dict(at=(X["Sink"] + 1.15, -1.35, TOP), yaw=0.0, note="COUNTER06_Sink: the ribbed drainer (1.4 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.35, TOP), yaw=0.0, note="COUNTER06_Straight: the middle of its worktop"),
          "Rack": dict(at=(RACK[0] + 1.25, -0.42, RACK[1]), yaw=0.0, note="COUNTER06 (the wall rack): the free end of its shelf")}
WEIGHTS = {"*_Top*": 1.3, "*_Door": 1.3, "Prep_Block": 1.2, "Prep_Tubs": 1.3, "Lit_PrepChill": 2.0, "Sink_Bowl": 0.8, "*Back": 0.2, "*_Upstand*": 1.0, "*_Carcass": 0.4, "*_Legs": 0.4,
           "*_Shelf": 0.5, "Corner_Plinth": 0.2, "Knife*": 1.4, "Strip": 1.0, "Rack*": 0.8, "Straight_Pans": 0.9, "Straight_Bin*": 0.9, "End_*": 0.8, "End_Top*": 1.3}
INFO = dict(tier=6, name="Chef's steel tables", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "The sink's pre-rinse tap rises to 5.55. The prep counter's read-out shows 4. "
                  "The main mesh COUNTER06 is a wall rack (a steel shelf over a magnet strip of knives), 3.4 wide, from 4.0 to 6.4 above the floor, drawn 5 studs to the left of the origin.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]

LO, HI = np.array([0.33, 0.34, 0.36]), np.array([0.93, 0.94, 0.95])
TUBS = [(0.86, 0.16, 0.10), (0.42, 0.68, 0.22), (0.98, 0.76, 0.22), (0.93, 0.90, 0.84), (0.36, 0.20, 0.36), (0.96, 0.50, 0.14)]      # tomato, lettuce, cheese, onion, olives, carrot
BLADES = dict(chef=[(-0.035, 0.0), (0.035, 0.0), (0.12, 0.10), (0.11, 0.42), (0.02, 0.74), (-0.035, 0.80)],
              cleaver=[(-0.04, 0.0), (0.04, 0.0), (0.20, 0.05), (0.20, 0.56), (-0.16, 0.56), (-0.16, 0.05)],
              bread=[(-0.035, 0.0), (0.035, 0.0), (0.07, 0.08), (0.07, 0.80), (0.0, 0.86), (-0.035, 0.80)],
              santoku=[(-0.035, 0.0), (0.035, 0.0), (0.11, 0.08), (0.11, 0.50), (0.03, 0.64), (-0.035, 0.64)],
              paring=[(-0.03, 0.0), (0.03, 0.0), (0.055, 0.06), (0.04, 0.34), (-0.03, 0.42)])


def nose(x0, x1, back=-1.95):
    """The front of a steel top from `back` forward: a square edge turned down."""
    pts = [(back, UNDER), (back, TOP), (NOSE + 0.03, TOP), (NOSE, TOP - 0.03), (NOSE, 2.90), (NOSE + 0.05, 2.90), (NOSE + 0.05, UNDER)]
    if back > FACE + 0.01:
        pts.append((FACE, UNDER))                                # so that the part of the underside that lies on a cabinet is a face of its own, and goes
    return prism(FX, pts, x0, x1)


def grip(x, y, z0, z1):
    """An upright steel bar on two posts with a thick sleeve round its middle; returns (bar pieces, sleeve)."""
    bar = [v1.rod((x, y - 0.13, z0), (x, y - 0.13, z1), 0.04, sides=8)] + \
          [box(x - 0.035, x + 0.035, y - 0.13, y + 0.01, pz - 0.035, pz + 0.035, e=0.0) for pz in (z0 + 0.10, z1 - 0.10)]
    return bar, v1.rod((x, y - 0.13, z0 + 0.20), (x, y - 0.13, z1 - 0.20), 0.06, sides=10)


def stack(x, y, z, r, n, step=0.07, sides=16):
    """n plates in a stack on z, radius r."""
    prof = [(0.0, z)]
    for i in range(n):
        z0 = z + i * step
        prof += [(r * 0.48, z0), (r, z0 + step * 0.7), (r, z0 + step * 1.05), (r * 0.72, z0 + step * 0.85)]
    prof += [(r * 0.45, z + n * step + 0.02), (0.0, z + n * step + 0.02)]
    return lathe(UP, x, y, prof, sides=sides)


def squeeze(x, y, z, h=0.62):
    k = h / 0.68
    return lathe(UP, x, y, [(0.0, z), (0.11, z), (0.12, z + 0.44 * k), (0.07, z + 0.52 * k), (0.03, z + 0.68 * k), (0.0, z + 0.68 * k)], sides=10)


def make():
    c = H.Asset(MOD)
    add = c.add
    t = lambda cell, a, b: kit.tone(cell, 0.0, 3.4, a, b)       # tones over a module's own height
    steel, steel2, iron = t(METAL, 0.45, 0.95), t(METAL, 0.30, 0.80), t(IRON, 0.25, 0.75)
    orange, tile, maple = t(ENAMEL, 0.45, 0.95), t(TILE, 0.55, 0.98), t(MAPLE, 0.50, 0.95)
    c.fronts, c.walls = [], []

    def upstand(L, x0, x1, n):
        add(f"{L}_Upstand", tile, box(x0 + 0.012, x1 - 0.012, -0.144, -0.09, TOP, WALL, e=0.0))             # a hair short of the table's ends: no face shares their plane
        add(f"{L}_UpstandBack", tile, box(x0 + 0.024, x1 - 0.024, -0.09, -0.03, TOP, WALL - 0.02, e=0.0))      # the wall side: its own part, with little texture
        c.walls.append((f"{L}_Upstand", 0, x0, (x1 - x0) / n))

    def legs(L, x0, x1, top):
        for x in (x0 + 0.10, x1 - 0.10):
            for y in (-2.38, -0.12):
                add(f"{L}_Legs", steel, box(x - 0.055, x + 0.055, y - 0.055, y + 0.055, 0.0, top, e=0.0))

    def table(L, cx, w, back=-1.95):
        """An open table: top, four legs to the floor, rails under the top, a lower shelf."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Top", steel, box(x0, x1, back, 0.0, UNDER, TOP, e=0.0))
        add(f"{L}_TopNose", steel, nose(x0, x1, back))
        legs(L, x0, x1, UNDER + 0.01)
        for y in (-2.385, -0.115):
            add(f"{L}_Legs", steel, box(x0 + 0.145, x1 - 0.145, y - 0.03, y + 0.03, 2.84, UNDER + 0.005, e=0.0))
        add(f"{L}_Shelf", steel2, box(x0 + 0.06, x1 - 0.06, -2.42, -0.08, SHELF - 0.06, SHELF, e=0.0))
        upstand(L, x0, x1, 10 if w > 3 else 4)
        return x0, x1

    def cabinet(L, cx, w, top=True):
        """A closed cabinet on four short legs under a steel top."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Carcass", steel, box(x0, x1, FACE, 0.0, LEGZ, UNDER, e=0.0))
        legs(L, x0, x1, LEGZ + 0.02)
        if top:
            add(f"{L}_Top", steel, box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0))
            add(f"{L}_TopNose", steel, nose(x0, x1))
        upstand(L, x0, x1, 10)
        return x0, x1

    def front(L, x0, x1, z0, z1, inset=0.14):
        add(f"{L}_Door", steel, chamfer(box(x0, x1, FRONT, FACE + 0.03, z0, z1, e=0.0), width=0.022))
        c.fronts.append((L, x0, x1, z0, z1, inset))

    # Straight: an open table; on its shelf nested gastronorm pans, a stockpot, an ingredient bin with an orange lid
    cx = X["Straight"]
    table("Straight", cx, 4.0)
    z = SHELF - 0.01
    a, b, y0, y1 = cx - 1.78, cx - 0.62, -2.05, -0.45
    add("Straight_Pans", steel, box(a + 0.04, b - 0.04, y0 + 0.04, y1 - 0.04, z, z + 0.42, e=0.0))
    for k in range(3):
        zr = z + 0.40 + 0.11 * k
        add("Straight_Pans", steel, chamfer(box(a, b, y0, y1, zr, zr + 0.04, e=0.0), width=0.012))
        if k < 2:
            add("Straight_Pans", steel, box(a + 0.04, b - 0.04, y0 + 0.04, y1 - 0.04, zr + 0.03, zr + 0.12, e=0.0))
    px, py = cx + 0.28, -1.25
    add("Straight_Pot", steel, lathe(UP, px, py, [(0.0, z), (0.50, z), (0.52, z + 0.03), (0.52, z + 0.84), (0.55, z + 0.86), (0.55, z + 0.89), (0.0, z + 0.89)], sides=18))
    add("Straight_Pot", steel, lathe(UP, px, py, [(0.53, z + 0.88), (0.53, z + 0.91), (0.36, z + 0.97), (0.07, z + 0.99), (0.07, z + 1.05), (0.0, z + 1.06)], sides=18))
    for sx in (-1, 1):
        u, v = sorted((px + sx * 0.50, px + sx * 0.66))
        add("Straight_Pot", steel, box(u, v, py - 0.14, py + 0.14, z + 0.66, z + 0.71, e=0.0))
    a, b = cx + 1.02, cx + 1.80
    add("Straight_Bin", tile, chamfer(box(a, b, -2.02, -0.62, z, z + 0.98, e=0.0), width=0.03))
    add("Straight_BinLid", orange, chamfer(box(a - 0.03, b + 0.03, -2.05, -0.59, z + 0.97, z + 1.08, e=0.0), width=0.025))

    # Drawers: three steel drawers, each with a folded pull along its top and a label card
    cx = X["Drawers"]
    x0, x1 = cabinet("Drawers", cx, 4.0)
    for z0, z1 in ((2.16, F1), (1.32, 2.11), (F0, 1.27)):
        front("Drawers", x0 + 0.05, x1 - 0.05, z0, z1, inset=0.0)
        add("Drawers_Pull", steel, chamfer(box(x0 + 0.30, x1 - 0.30, FRONT - 0.07, FRONT + 0.01, z1 - 0.15, z1 - 0.09, e=0.0), width=0.012))

    # Sink: a steel top with a deep bowl cut through it into a tub below; a drainer; a tall pre-rinse tap; a shelf with a bucket
    cx = X["Sink"]
    x0, x1 = cx - 2.0, cx + 2.0
    bx, by, bw, bd = BOWL
    hole = kit.rrect(bx, by, bw, bd, 0.22, 4)
    top = c.body("Sink_Top", box(x0, x1, -2.30, 0.0, UNDER, TOP, e=0.0), steel, floor=steel)
    top.pocket(UP, TOP, hole, depth=0.30)
    add("Sink_TopNose", steel, nose(x0, x1, back=-2.30))
    tub = c.body("Sink_Bowl", chamfer(box(bx - bw / 2 - 0.09, bx + bw / 2 + 0.09, by - bd / 2 - 0.09, by + bd / 2 + 0.09, DEEP - 0.09, UNDER, e=0.0), width=0.03), steel, floor=steel)
    tub.pocket(UP, UNDER, hole, depth=UNDER - DEEP)
    add("Sink_Plug", steel2, lathe(UP, bx, by, [(0.15, DEEP - 0.01), (0.15, DEEP + 0.03), (0.0, DEEP + 0.03)], sides=12))
    legs("Sink", x0, x1, UNDER + 0.01)
    add("Sink_Legs", steel, box(x0 + 0.145, x1 - 0.145, -2.42, -2.36, 2.56, UNDER + 0.005, e=0.0))          # the apron
    add("Sink_Shelf", steel2, box(x0 + 0.06, x1 - 0.06, -2.42, -0.08, SHELF - 0.06, SHELF, e=0.0))
    upstand("Sink", x0, x1, 10)
    tx, ty = TAP
    add("Sink_Tap", steel, lathe(UP, tx, ty, [(0.12, TOP - 0.01), (0.12, TOP + 0.06), (0.07, TOP + 0.12), (0.0, TOP + 0.12)], sides=12))
    add("Sink_Tap", steel, v1.rod((tx, ty, TOP + 0.05), (tx, ty, 5.16), 0.05, sides=10))
    for sx in (-1, 1):                                                   # two lever valves at its foot
        add("Sink_Tap", steel, v1.rod((tx, ty, TOP + 0.26), (tx + sx * 0.24, ty, TOP + 0.26), 0.04, sides=8))
        add("Sink_Lever", steel2, v1.rod((tx + sx * 0.24, ty, TOP + 0.26), (tx + sx * 0.30, ty - 0.26, TOP + 0.34), 0.03, sides=6))
    add("Sink_Tap", steel, v1.rod((tx, ty, 4.95), (tx, -0.045, 4.95), 0.03, sides=6))                           # a stay back to the wall
    add("Sink_Tap", steel, lathe(Frame((tx, -0.07, 4.95), (0, 1, 0)), 0, 0, [(0.0, 0.0), (0.09, 0.0), (0.09, 0.045), (0.0, 0.045)], sides=10))
    yc, zc, r = ty - 0.38, 5.16, 0.38                                    # the gooseneck
    arc = [(yc + r * math.cos(math.radians(a)), zc + r * math.sin(math.radians(a))) for a in range(0, 181, 30)]
    for (ya, za), (yb, zb) in zip(arc[:-1], arc[1:]):
        add("Sink_Tap", steel, v1.rod((tx, ya, za), (tx, yb, zb), 0.045, sides=8))
    hy = ty - 2 * r
    add("Sink_Hose", steel2, v1.rod((tx, hy, 5.17), (tx, hy, 4.42), 0.075, sides=10))                           # the spring
    add("Sink_Spray", c.t(IRON, 0.30, 0.80), v1.rod((tx, hy, 4.44), (tx, hy - 0.05, 4.08), 0.088, sides=10))    # the grip
    add("Sink_Nozzle", steel, lathe(Frame((tx, hy - 0.047, 4.10), (0, -0.14, -1)), 0, 0, [(0.0, 0.0), (0.06, 0.0), (0.11, 0.14), (0.11, 0.17), (0.0, 0.17)], sides=12))
    add("Sink_Lever", steel2, box(tx - 0.02, tx + 0.02, hy - 0.20, hy - 0.06, 4.20, 4.40, e=0.0))
    add("Sink_Tap", steel, v1.rod((tx, ty, 4.62), (tx, hy + 0.04, 4.62), 0.025, sides=6))                       # the hook the hose hangs in
    z = SHELF - 0.01
    add("Sink_Bucket", orange, lathe(UP, cx + 1.15, -1.25, [(0.0, z), (0.34, z), (0.45, z + 0.72), (0.47, z + 0.74), (0.47, z + 0.78), (0.41, z + 0.78), (0.32, z + 0.07), (0.0, z + 0.07)], sides=16))
    add("Sink_Bottle", tile, lathe(UP, cx + 0.32, -1.85, [(0.0, z), (0.15, z), (0.15, z + 0.42), (0.06, z + 0.52), (0.06, z + 0.60), (0.0, z + 0.60)], sides=10))
    add("Sink_BottleTop", orange, box(cx + 0.32 - 0.04, cx + 0.32 + 0.04, -2.05, -1.77, z + 0.58, z + 0.70, e=0.0))

    # Prep: a refrigerated prep counter. A maple board let into the top, a cold rail of six tubs behind it; a vent and a read-out over two doors
    cx = X["Prep"]
    x0, x1 = cabinet("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", box(x0, x1, FACE, 0.0, UNDER, TOP, e=0.0), steel, floor=steel2)
    top.seat("Prep_Block", UP, TOP, kit.rrect(BLOCK[0], BLOCK[1], BLOCK[2], BLOCK[3], 0.06, 2), maple, depth=0.06, proud=0.016)
    rx, ry, rw, rd = RAIL
    top.pocket(UP, TOP, rect(rx, ry, rw, rd), depth=0.10)
    add("Prep_TopNose", steel, nose(x0, x1, back=FACE))
    n = len(TUBS)
    for i in range(n):
        u = rx - rw / 2 + (i + 0.5) * rw / n
        add("Prep_Tubs", c.t(FOOD, 0.5, 0.9), chamfer(box(u - rw / n / 2 + 0.035, u + rw / n / 2 - 0.035, ry - rd / 2 + 0.035, ry + rd / 2 - 0.035, TOP - 0.11, TOP - 0.02, e=0.0), width=0.015))
    front("Prep", x0 + 0.05, x1 - 0.05, 2.40, F1, inset=0.0)             # the vent and the read-out
    dx, dz, dw, dh = CHILL
    add("Lit_PrepChill", kit.flat(SCREEN, 0.3), box(dx - dw / 2, dx + dw / 2, FRONT - 0.012, FRONT + 0.01, dz - dh / 2, dz + dh / 2, e=0.0))
    for sx in (-1, 1):
        u, v = sorted((cx + sx * 0.03, cx + sx * 1.95))
        front("Prep", u, v, F0, 2.35)
        bar, sleeve = grip(cx + sx * 0.26, FRONT, 1.42, 2.16)
        add("Prep_Handle", steel, *bar)
        add("Prep_Grip", orange, sleeve)

    # Corner: a square of steel top in the angle of two walls; plain where its neighbours stand
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", iron, box(x0 + 0.05, x1 - 0.26, -2.34, -0.05, 0.0, LEGZ + 0.01, e=0.0))
    add("Corner_Carcass", steel, box(x0, x1, -2.6, 0.0, LEGZ, UNDER, e=0.0))
    add("Corner_Top", steel, box(x0, x1, -2.6, 0.0, UNDER, TOP, e=0.0))
    add("Corner_Upstand", tile, box(x0, x1 - 0.012, -0.144, -0.09, TOP, WALL, e=0.0))
    add("Corner_UpstandBack", tile, box(x0, x1 - 0.024, -0.09, -0.03, TOP, WALL - 0.02, e=0.0))
    add("Corner_UpstandL", tile, box(x0 + 0.09, x0 + 0.144, -2.6 + 0.012, -0.144, TOP, WALL, e=0.0))
    add("Corner_UpstandLBack", tile, box(x0 + 0.03, x0 + 0.09, -2.6 + 0.024, -0.144, TOP, WALL - 0.02, e=0.0))
    c.walls += [("Corner_Upstand", 0, x0, 2.6 / 6), ("Corner_UpstandL", 1, -2.6, 2.6 / 6)]

    # End: an open rack; a pot below, a stack of plates, folded towels and two squeeze bottles
    cx = X["End"]
    x0, x1 = table("End", cx, 1.3)
    for zs in (1.45, 2.15):
        add("End_Shelf", steel2, box(x0 + 0.06, x1 - 0.06, -2.42, -0.08, zs - 0.06, zs, e=0.0))
    z = SHELF - 0.01
    add("End_Pot", steel, lathe(UP, cx, -1.30, [(0.0, z), (0.40, z), (0.42, z + 0.03), (0.42, z + 0.44), (0.45, z + 0.46), (0.45, z + 0.49), (0.38, z + 0.49), (0.36, z + 0.08), (0.0, z + 0.08)], sides=16))
    add("End_Plates", tile, stack(cx, -1.55, 1.44, 0.42, 6))
    add("End_Bowls", tile, lathe(UP, cx, -0.62, [(0.0, 1.44), (0.14, 1.44), (0.30, 1.62), (0.30, 1.66), (0.31, 1.70), (0.31, 1.74), (0.32, 1.78), (0.32, 1.82), (0.26, 1.82), (0.12, 1.66), (0.0, 1.66)], sides=14))
    for i in range(2):
        add("End_Towels", tile, chamfer(box(cx - 0.40 + 0.03 * i, cx + 0.40 - 0.03 * i, -2.34 + 0.03 * i, -1.50 - 0.03 * i, 2.14 + 0.14 * i, 2.29 + 0.14 * i, e=0.0), width=0.03))
    add("End_Sauce", orange, squeeze(cx - 0.22, -0.82, 2.14))
    add("End_Oil", c.t(MAPLE, 0.6, 0.95), squeeze(cx + 0.14, -0.60, 2.14))

    # the main mesh, apart from the modules: a wall rack. A steel shelf on two brackets, a maple magnet strip of knives under it
    rx, rz, rw, rd = RACK
    add("RackShelf", steel, chamfer(box(rx - rw / 2, rx + rw / 2, -rd, -0.006, rz - 0.06, rz, e=0.0), width=0.015))
    add("RackShelf", steel, box(rx - rw / 2 + 0.02, rx + rw / 2 - 0.02, -0.05, -0.008, rz - 0.01, rz + 0.16, e=0.0))        # an upstand at the wall
    for sx in (-1, 1):
        u, v = sorted((rx + sx * (rw / 2 - 0.22), rx + sx * (rw / 2 - 0.16)))
        add("RackBracket", steel2, prism(FX, [(-0.006, rz - 0.62), (-0.07, rz - 0.62), (-rd + 0.10, rz - 0.05), (-0.006, rz - 0.05)], u, v))
    z = rz - 0.01
    prof = [(0.0, z), (0.20, z)]
    for i in range(3):                                                   # three mixing bowls, nested
        prof += [(0.40 + 0.03 * i, z + 0.30 + 0.07 * i), (0.42 + 0.03 * i, z + 0.32 + 0.07 * i), (0.40 + 0.03 * i, z + 0.335 + 0.07 * i)]
    prof += [(0.30, z + 0.22), (0.0, z + 0.20)]
    add("RackBowls", steel, lathe(UP, rx - 1.10, -0.44, prof, sides=18))
    for i in range(3):
        u = rx - 0.28 + i * 0.36
        add("RackTins", tile, lathe(UP, u, -0.40, [(0.0, z), (0.14, z), (0.14, z + 0.34), (0.0, z + 0.34)], sides=12))
        add("RackTinLids", orange, lathe(UP, u, -0.40, [(0.15, z + 0.33), (0.15, z + 0.41), (0.13, z + 0.43), (0.0, z + 0.43)], sides=12))
    add("RackMill", maple, lathe(UP, rx + 0.78, -0.40, [(0.0, z), (0.13, z), (0.14, z + 0.10), (0.09, z + 0.34), (0.12, z + 0.56), (0.13, z + 0.66), (0.08, z + 0.78), (0.0, z + 0.80)], sides=12))
    add("Strip", maple, chamfer(box(rx - 1.48, rx + 1.48, -0.10, -0.006, STRIP - 0.10, STRIP + 0.10, e=0.0), width=0.015))
    for x, kind in KNIVES:                                               # blades up on the strip, handles hanging
        zb = STRIP - 0.22
        add("KnifeBlade", steel, prism(FA, [(x + u, zb + v) for u, v in BLADES[kind]], 0.094, 0.122))
        add("KnifeGrip", iron, chamfer(box(x - 0.055, x + 0.055, -0.145, -0.075, zb - (0.34 if kind == "paring" else 0.46), zb + 0.02, e=0.0), width=0.018))
    return c.done()


def steel(p, mask, grain=0, lift=0.0):
    """Brushed stainless, painted by what it mirrors: tops bright, undersides dark, sides a step down; a fine brush along `grain`."""
    if not mask.any():
        return
    n = p.N[mask]
    t = 0.50 + 0.12 * np.clip(n[:, 2], 0, 1) - 0.34 * np.clip(-n[:, 2], 0, 1) - 0.12 * np.abs(n[:, 0]) + lift
    p.colour[mask] = LO[None, :] + (HI - LO)[None, :] * np.clip(t, 0, 1)[:, None]
    jp.brushed(p, mask, axis=grain, amount=0.014)


def sheen(p, mask, u, bands=((0.22, 0.13, 0.13), (0.72, 0.10, 0.10), (0.46, 0.07, -0.11))):
    """Soft reflections on a steel plate: light and dark bands across u (0 to 1, one number per texel), each (middle, width, amount)."""
    if not mask.any():
        return
    k = sum(amt * np.exp(-((u[mask] - m) / w) ** 2) for m, w, amt in bands)
    p.colour[mask] = np.clip(p.colour[mask] * (1 + k)[:, None], 0, 1)


def glint(p, mask, s, bars):
    """Crisp reflections on a steel top: bars across s (one number per texel), each (middle, half width, amount), their edges sharp."""
    if not mask.any():
        return
    k = sum(amt * np.clip((hw - np.abs(s[mask] - m)) / 0.025, 0, 1) for m, hw, amt in bars)
    p.colour[mask] = np.clip(p.colour[mask] * (1 + k)[:, None], 0, 1)


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd", "-": "g", " ": ""}


def digits(p, mask, text, cx, cz, h, colour, off=None):
    """Seven-segment figures on the texels of `mask` (in the x-z plane): `text` centred on (cx, cz), each figure h tall. Unlit segments show faintly in `off`."""
    if not mask.any():
        return
    w, pitch, t = 0.50 * h, 0.74 * h, 0.13 * h
    x, z = p.P[mask][:, 0], p.P[mask][:, 2]
    seg = dict(a=(0, h / 2 - t / 2, w / 2, t / 2), g=(0, 0, w / 2, t / 2), d=(0, -h / 2 + t / 2, w / 2, t / 2), f=(-w / 2 + t / 2, h / 4, t / 2, h / 4), b=(w / 2 - t / 2, h / 4, t / 2, h / 4),
               e=(-w / 2 + t / 2, -h / 4, t / 2, h / 4), c=(w / 2 - t / 2, -h / 4, t / 2, h / 4))
    col = p.colour[mask]
    x0 = cx - pitch * (len(text) - 1) / 2
    for i, ch in enumerate(text):
        u, v = x - (x0 + i * pitch), z - cz
        for name, (sx, sz, hw, hh) in seg.items():
            m = (np.abs(u - sx) < hw * 0.92) & (np.abs(v - sz) < hh * 0.92)
            if name in SEG.get(ch, ""):
                col[m] = np.array(colour)
            elif off is not None:
                col[m] = np.array(off)
    p.colour[mask] = col


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)
    cell = (x + 2.0) / 6.0                                               # which module a texel belongs to, and where across it
    ux = np.clip((x - (np.floor(cell) * 6.0 - 2.0)) / 4.0, 0, 1)

    # steel, by what it mirrors; soft reflections down the fronts and across the tops
    metal = H.part(p, "*_Top*", "*_Legs", "*_Shelf", "*_Carcass", "*_Door", "Drawers_Pull", "Sink_Bowl", "Sink_Plug", "Sink_Tap", "Sink_Hose", "Sink_Nozzle", "Sink_Lever",
                   "Prep_Handle", "Straight_Pans", "Straight_Pot", "End_Pot", "RackShelf", "RackBracket", "RackBowls", "KnifeBlade")
    steel(p, metal)
    sheen(p, H.part(p, "*_Door", "Corner_Carcass") & fwd, ux, bands=((0.20, 0.12, 0.14), (0.68, 0.10, 0.10), (0.44, 0.07, -0.12), (0.90, 0.05, -0.08)))
    tops = H.part(p, "*_Top*") & up
    sheen(p, tops, np.clip((y - NOSE) / -NOSE, 0, 1), bands=((0.20, 0.16, 0.07), (0.62, 0.14, -0.10), (0.92, 0.08, -0.06)))
    ul = x - (np.floor(cell) * 6.0 - 2.0)
    glint(p, tops & (z > TOP - 0.01), ul + 0.6 * y, ((0.70, 0.20, 0.16), (1.12, 0.045, 0.12), (2.60, 0.28, -0.09), (3.30, 0.06, 0.12)))
    for name, (px, py) in (("Straight_Pot", (X["Straight"] + 0.28, -1.25)), ("End_Pot", (X["End"], -1.30)), ("RackBowls", (RACK[0] - 1.10, -0.44))):
        m = H.part(p, name)
        if m.any():                                                      # a round pot: a bright streak down it and a dark one beside it
            a = np.arctan2(y[m] - py, x[m] - px)
            k = 0.24 * np.exp(-((a + 2.0) / 0.35) ** 2) - 0.14 * np.exp(-((a + 1.1) / 0.3) ** 2)
            p.colour[m] = np.clip(p.colour[m] * (1 + k)[:, None], 0, 1)
    p.fill(H.part(p, "*_Legs") & (z < 0.075), (0.10, 0.10, 0.11))        # rubber feet
    # the fronts: a pressed line round a door; a dark slot under each drawer's pull and a label card; louvres over the prep counter's doors
    for L, x0, x1, z0, z1, inset in c.fronts:
        m = H.part(p, f"{L}_Door") & (x > x0 - 0.01) & (x < x1 + 0.01) & (z > z0 - 0.01) & (z < z1 + 0.01) & fwd
        if not m.any():
            continue
        if inset:
            d = np.minimum(np.minimum(x[m] - x0, x1 - x[m]), np.minimum(z[m] - z0, z1 - z[m]))
            groove, lip = np.exp(-((d - inset) / 0.016) ** 2), np.exp(-((d - inset - 0.034) / 0.013) ** 2)
            col = p.colour[m] * (1 - 0.34 * groove)[:, None]
            p.colour[m] = 1 - (1 - col) * (1 - 0.22 * lip)[:, None]
        elif L == "Drawers":
            col = p.colour[m]
            slot = (z[m] > z1 - 0.26) & (z[m] < z1 - 0.15) & (np.abs(x[m] - X["Drawers"]) < 1.70)
            col[slot] *= 0.42
            card = (np.abs(x[m] - (X["Drawers"] + 1.25)) < 0.30) & (np.abs(z[m] - (z0 + 0.26)) < 0.10)
            col[card] = np.array([0.95, 0.95, 0.92])
            col[card & (np.abs(z[m] - (z0 + 0.32)) < 0.025)] = np.array([0.93, 0.40, 0.10])
            col[card & (np.abs(z[m] - (z0 + 0.235)) < 0.012) & (np.abs(x[m] - (X["Drawers"] + 1.22)) < 0.2)] = np.array([0.45, 0.46, 0.48])
            p.colour[m] = col
        else:                                                            # the prep counter's vent
            vent = (x[m] > X["Prep"] - 1.75) & (x[m] < X["Prep"] + 0.85) & (z[m] > z0 + 0.10) & (z[m] < z1 - 0.10)
            v = ((z[m] - z0 - 0.10) / 0.072) % 1.0
            col = p.colour[m]
            col[vent] = np.clip(col[vent] * (0.38 + 0.68 * v[vent])[:, None], 0, 1)
            p.colour[m] = col
    # tiles: white, in two rows, half a tile out of step, under a steel cap
    whitec, grout = np.array([0.95, 0.96, 0.95]), np.array([0.62, 0.64, 0.66])
    for group, axis, u0, pitch in c.walls:
        g = H.part(p, group)
        cap = g & (z > TOP + 2 * ROW - 0.004)
        steel(p, cap)
        m = g & (z > TOP) & (z < TOP + 2 * ROW - 0.004) & p.facing((0, -1, 0) if axis == 0 else (1, 0, 0), 0.7)
        if not m.any():
            continue
        w2 = pitch * 2                                                   # tiles two units long
        j = np.floor((z[m] - TOP) / ROW)
        u, v = (p.P[m][:, axis] - u0) / w2 + 0.5 * (j % 2), (z[m] - TOP) / ROW
        fu, fv = u - np.floor(u), v - j
        tone = 0.985 + 0.03 * ((np.sin(np.floor(u) * 12.9898 + j * 78.233) * 43758.5453) % 1.0)
        line = (np.minimum(fu, 1 - fu) * w2 < 0.014) | (np.minimum(fv, 1 - fv) * ROW < 0.014)
        gloss = 0.05 * np.exp(-((fv - 0.78) / 0.10) ** 2)                # each tile catches a little light near its top edge
        p.colour[m] = np.clip(np.where(line[:, None], grout, whitec * tone[:, None] + gloss[:, None]), 0, 1)
    # the sink: the bowl darker as it deepens, a ribbed drainer, the plughole; the hose a spring
    bx, by, bw, bd = BOWL
    bowl = (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01)
    deep = (H.part(p, "Sink_Top") | H.part(p, "Sink_Bowl")) & bowl & (z < TOP - 0.01)
    if deep.any():
        p.colour[deep] = p.colour[deep] * (0.66 + 0.34 * np.clip((z[deep] - DEEP) / (TOP - DEEP), 0, 1))[:, None]
    jp.seam(p, H.part(p, "Sink_Top*") & up, y, -2.30, width=0.012, depth=0.18)
    drain = H.part(p, "Sink_Top") & up & (x > X["Sink"] + 0.45) & (x < X["Sink"] + 1.85) & (y > -2.20) & (y < -0.50)
    jp.ribs(p, drain, axis=1, pitch=0.17, colour=(0.50, 0.52, 0.56), amount=0.55)
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.08 ** 2), (0.08, 0.08, 0.10))
    jp.ribs(p, H.part(p, "Sink_Hose"), axis=2, pitch=0.075, colour=(0.30, 0.31, 0.34), amount=0.80)
    lever = H.part(p, "Sink_Lever") & (z < TOP + 0.5)
    p.fill(lever & (x < TAP[0]) & (y < TAP[1] - 0.16), (0.86, 0.16, 0.12))  # hot and cold
    p.fill(lever & (x > TAP[0]) & (y < TAP[1] - 0.16), (0.16, 0.42, 0.82))
    bucket = H.part(p, "Sink_Bucket")
    p.vary(bucket, 0.02, 0.8, seed=3)
    p.tint(bucket & (np.hypot(x - X["Sink"] - 1.15, y + 1.25) < 0.40) & (p.N[..., 2] > 0.3), (0.55, 0.50, 0.50), 0.5)
    # maple: the board in long staves, the knife strip, the mill
    block = H.part(p, "Prep_Block")
    H.wood(p, block | H.part(p, "Strip", "RackMill"), axis=0, seed=2, lines=3.0, strength=0.20)
    for k in range(1, 5):
        jp.seam(p, block & up, y, BLOCK[1] - BLOCK[3] / 2 + k * BLOCK[3] / 5, width=0.007, depth=0.16)
    # the cold rail: six tubs, each its own food, speckled as chopped things are
    tubs = H.part(p, "Prep_Tubs")
    if tubs.any():
        P = p.P[tubs]
        i = np.clip(np.floor((P[:, 0] - (RAIL[0] - RAIL[2] / 2)) / (RAIL[2] / len(TUBS))).astype(int), 0, len(TUBS) - 1)
        col = np.array(TUBS)[i]
        n = jp.noise(P, 0.05, 7)
        col = col * (0.82 + 0.34 * n)[:, None]
        p.colour[tubs] = np.clip(col, 0, 1)
    well = H.part(p, "Prep_Top") & (np.abs(x - RAIL[0]) < RAIL[2] / 2 + 0.005) & (np.abs(y - RAIL[1]) < RAIL[3] / 2 + 0.005) & (z < TOP - 0.01)
    p.tint(well, (0.30, 0.31, 0.34), 0.75)
    # what stands on the shelves
    pans = H.part(p, "Straight_Pans") & up
    a0, b0 = X["Straight"] - 1.78, X["Straight"] - 0.62
    p.tint(pans & (x > a0 + 0.10) & (x < b0 - 0.10) & (y > -1.95) & (y < -0.55) & (z > SHELF + 0.60), (0.36, 0.37, 0.40), 0.8)       # the top pan is empty: dark inside
    p.vary(H.part(p, "Straight_Bin"), 0.015, 0.8, seed=5)
    p.tint(H.part(p, "Straight_Bin") & fwd & (np.abs(z - (SHELF + 0.50)) < 0.11) & (np.abs(x - (X["Straight"] + 1.41)) < 0.24), (0.93, 0.42, 0.12), 0.9)     # its label
    plates = H.part(p, "End_Plates")
    if plates.any():
        r = np.hypot(x - X["End"], y + 1.55)
        p.tint(plates & (r > 0.385), (0.96, 0.52, 0.18), 0.8)                                            # an orange rim
    towels = H.part(p, "End_Towels")
    if towels.any():
        stripe = (np.abs(((x[towels] - X["End"]) / 0.20) % 1.0 - 0.5) < 0.12)
        col = p.colour[towels]
        col[stripe] = np.array([0.93, 0.40, 0.10])
        p.colour[towels] = col
    p.fill(H.part(p, "End_Sauce", "End_Oil") & (z > 2.14 + 0.46), (0.93, 0.92, 0.88))                   # pale spouts
    p.fill(H.part(p, "Sink_Bottle") & (np.abs(z - (SHELF + 0.24)) < 0.09), (0.30, 0.62, 0.86))          # a blue band: the cleaner
    # the knives: a brighter bevel along each edge, two rivets in each handle
    blade = H.part(p, "KnifeBlade") & fwd
    for kx, kind in KNIVES:
        m = blade & (np.abs(x - kx) < 0.25)
        if m.any():
            edge = np.max([u for u, v in BLADES[kind]])
            bev = (x[m] - kx) > edge - 0.045
            col = p.colour[m]
            col[bev] = np.clip(col[bev] * 1.22, 0, 1)
            col[~bev] *= 0.90
            p.colour[m] = col
        g = H.part(p, "KnifeGrip") & fwd & (np.abs(x - kx) < 0.07)
        for dz in (0.10, 0.28):
            p.fill(g & (np.hypot(x - kx, z - (STRIP - 0.22 - dz)) < 0.022), (0.78, 0.79, 0.80))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    p.edges(0.02, 0.26, mask=H.part(p, "*_Top*", "*_Legs", "*_Door", "Drawers_Pull", "Sink_Tap", "Sink_Nozzle", "Sink_Lever", "Prep_Handle", "Straight_Pans", "Straight_Pot", "End_Pot",
                                    "RackShelf", "RackBracket", "RackBowls", "*_Shelf"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    disp = H.part(p, "Lit_PrepChill") & fwd
    dx, dz, dw, dh = CHILL
    digits(p, disp, "4", dx - 0.04, dz, 0.17, (0.62, 0.92, 1.0), off=(0.05, 0.08, 0.10))
    p.fill(disp & (np.hypot(x - (dx + 0.07), z - (dz + 0.06)) < 0.017), (0.62, 0.92, 1.0))
    p.fill(disp & (np.hypot(x - (dx - 0.22), z - dz) < 0.022), (1.0, 0.56, 0.12))                        # a lamp: running
    H.jobs(p, c, "lit")
    p.spill(H.part(p, "Lit_PrepChill"), (0.55, 0.88, 1.0), radius=0.22, amount=0.30, onto=~lit & H.part(p, "Prep_Door"), points=80)
