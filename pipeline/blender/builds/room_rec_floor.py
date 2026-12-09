"""Recording-room furnishings, the floor pieces (C77): one SET of painted modules sharing a texture.

A young creator's first proper room, in the house's colours: cream, white, honey oak, teal, coral
and a little mustard. Friendly and slightly chunky, like the desks and chairs.

    (main mesh)  x = 0    a stack of three board games with two dice and a pawn
    Rug          x = 14   14 x 10, cream with a teal border and three big diamonds; origin at its middle
    Bookcase     x = 30   5.0 wide, 1.4 deep, 8.05 tall (a trailing plant on top reaches 9.2); back at y = 0
    Bed          x = 43   5.0 wide, 9.0 long, headboard 4.2 tall against the wall at y = 0, foot to -Y
    FloorLamp    x = 55   an oak tripod with a drum shade painted lit, 6.9 tall; origin at the middle of its feet
    Plant        x = 63   a big-leaved plant in a cream pot, 5.0 tall; origin at the middle of the pot
    BeanBag      x = 72   a coral lounger 3.2 across and 2.65 tall, its back to +Y; origin at its middle
    Bedside      x = 80   2.0 wide, 1.6 deep, 2.14 tall, a small lamp painted lit on top; back at y = 0

Each is drawn at its own place along x. Pieces that stand against a wall have their backs at y = 0
and face -Y; the others have their origin under their middle. z is up; studs.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "furnishings", "room-recording-floor-v1", "ROOMA", 9.2
CREAM, WHITE, HONEY, TEAL, CORAL, MUSTARD, LEAF, TERRA, CHAR, WARM, SOIL, BLUE = (H.X[i] for i in range(12))      # (WARM, not GLOW: that name is a switch)
GX, RX, BX, DX, LX, PX, NX, TX = 0.0, 14.0, 30.0, 43.0, 55.0, 63.0, 72.0, 80.0
MOVING = {"Rug": dict(parts=["Rug_*"], place=(RX, 0.0, 0.0)),
          "Bookcase": dict(parts=["Case_*"], place=(BX, 0.0, 0.0)),
          "Bed": dict(parts=["Bed_*"], place=(DX, 0.0, 0.0)),
          "FloorLamp": dict(parts=["Lamp_*", "LitLamp*"], place=(LX, 0.0, 0.0)),
          "Plant": dict(parts=["Plant_*"], place=(PX, 0.0, 0.0)),
          "BeanBag": dict(parts=["Bag_*"], place=(NX, 0.0, 0.0)),
          "Bedside": dict(parts=["Side_*", "LitSide*"], place=(TX, 0.0, 0.0))}
WEIGHTS = {"Rug_Top": 0.55, "Rug_Under": 0.06, "Rug_Fringe": 0.4, "Case_Back": 0.10, "Case_Panel": 0.5, "Case_Side": 0.7, "Case_Book*": 1.25, "Case_Box*": 1.1, "Case_Photo": 1.6,
           "Case_Globe": 1.5, "Case_Rocket": 1.5, "Bed_Quilt": 0.9, "Bed_Frame": 0.5, "Bed_Mattress": 0.4, "Bed_Pillow": 1.0, "Bed_Head": 0.8, "Bed_Star": 1.3,
           "LitLampShade": 1.2, "Plant_Leaf*": 1.1, "Bag_Body": 0.9, "Side_*": 1.3, "LitSideShade": 1.5, "Game*": 1.6, "Die": 2.0, "Pawn": 1.6}
INFO = dict(name="Recording-room furnishings: floor pieces", category="furnishings",
            modules="Rug: 14.0 x 10.0 x 0.11 with its fringes, origin at its middle on the floor (lay it under the desk and chair). "
                    "Bookcase: 5.0 wide (top 5.2), 1.4 deep, 8.05 tall, plant on top to 9.2; origin at the middle of its back edge on the floor, front to -Y. "
                    "Bed: 5.0 wide, 9.0 long, headboard 4.2 tall, mattress top at 2.05; origin at the middle of the headboard's back on the floor; the foot is to -Y. "
                    "FloorLamp: feet on a circle of radius 1.15, shade 2.24 across, 6.9 tall; origin at the middle of its feet. "
                    "Plant: pot 1.84 across, leaves reach 2.0 from the middle, 5.0 tall; origin at the middle of the pot's foot. "
                    "BeanBag: 3.2 across, 2.65 tall, the seat faces -Y; origin at the middle of its foot. "
                    "Bedside: 2.0 wide, 1.6 deep, 2.14 to its top, the lamp to 3.62; origin at the middle of its back edge on the floor, front to -Y. "
                    "Games (the main mesh): 1.6 x 1.1, 1.12 tall; origin at the middle of its foot.",
            notes="A set: every module is its own mesh sharing one texture. The two lamp shades are painted lit and opaque (no Neon, no light).")
VIEWS = [("front left", (-0.55, -1.0, 0.45)), ("front right", (0.55, -1.0, 0.45)), ("above", (0.2, -0.45, 1.3))]


def tn(cell, z0, z1, a, b):
    """A cell toned over one module's own height."""
    return kit.tone(cell, z0, z1, a, b, 0.10)


def rot(pts, cx, cy, deg):
    a = math.radians(deg)
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in pts]


def ellipse(cx, cy, rx, ry, n=16):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def star(cx, cy, r, inner=0.5, turn=0.0):
    out = []
    for k in range(10):
        a = math.pi / 2 + turn + k * math.pi / 5
        q = r if k % 2 == 0 else r * inner
        out.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return out


BOOKS = (CORAL, MUSTARD, TEAL, BLUE, CREAM, LEAF)


# --------------------------------------------------------------------------- the board games (the main mesh)
def games(c):
    add, x = c.add, GX
    add("Game1", tn(TEAL, 0, 1.1, 0.35, 0.62), box(x - 0.80, x + 0.80, -0.55, 0.55, 0.0, 0.30, e=0.03))
    add("Game2", tn(CORAL, 0, 1.1, 0.45, 0.72), box(x - 0.70, x + 0.62, -0.46, 0.50, 0.29, 0.55, e=0.03))
    add("Game3", tn(MUSTARD, 0, 1.1, 0.50, 0.78), box(x - 0.50, x + 0.56, -0.42, 0.36, 0.54, 0.76, e=0.03))
    add("Die", tn(WHITE, 0.7, 1.0, 0.60, 0.92), chamfer(box(x - 0.30, x - 0.12, -0.20, -0.02, 0.75, 0.93, e=0.0), width=0.025),
        chamfer(box(x + 0.02, x + 0.20, 0.06, 0.24, 0.75, 0.93, e=0.0), width=0.025))
    add("Pawn", tn(TEAL, 0.7, 1.15, 0.45, 0.85), lathe(UP, x + 0.33, -0.22, [(0.0, 0.75), (0.09, 0.75), (0.10, 0.79), (0.045, 0.90), (0.04, 0.98), (0.075, 1.03),
                                                                         (0.075, 1.08), (0.0, 1.12)], sides=10))


# --------------------------------------------------------------------------- the rug
def rug(c):
    out = kit.rrect(RX, 0.0, 13.4, 10.0, 0.5, 4)
    c.add("Rug_Top", tn(CREAM, 0, 0.2, 0.62, 0.80), prism(UP, out, 0.03, 0.11))
    c.add("Rug_Under", tn(CHAR, 0, 0.2, 0.40, 0.50), prism(UP, out, 0.0, 0.03))
    n, pitch = 22, 0.4                                                     # a fringe at each short end, let into the rug's edge
    for s in (-1, 1):
        xe = RX + s * 6.7
        pts = [(xe - s * 0.06, -4.4), (xe, -4.4)]
        for k in range(n):
            y0 = -4.4 + k * pitch
            pts += [(xe + s * 0.30, y0 + 0.05), (xe + s * 0.30, y0 + pitch - 0.05), (xe, y0 + pitch)]
        pts.append((xe - s * 0.06, 4.4))
        c.add("Rug_Fringe", tn(CREAM, 0, 0.2, 0.55, 0.75), prism(UP, pts, 0.02, 0.07))


# --------------------------------------------------------------------------- the bookcase
def bookcase(c):
    add, x = c.add, BX
    oak, oak_d, oak_l = tn(HONEY, 0, 8, 0.42, 0.68), tn(HONEY, 0, 8, 0.28, 0.54), tn(HONEY, 0, 8, 0.50, 0.76)
    # Parts of the case meet exactly, face to face (sides, shelves, panel, back): none shares a plane with a neighbour over any area.
    for s in (-1, 1):
        a, b = sorted((x + s * 2.3, x + s * 2.5))
        add("Case_Side", oak, box(a, b, -1.40, 0.0, 0.0, 7.90, e=0.0))
    add("Case_Top", oak_l, box(x - 2.6, x + 2.6, -1.50, 0.0, 7.90, 8.05, e=0.03))
    add("Case_Back", tn(HONEY, 0, 8, 0.25, 0.45), box(x - 2.3, x + 2.3, -0.03, 0.0, 0.0, 7.90, e=0.0))
    add("Case_Panel", tn(WHITE, 0, 8, 0.55, 0.82), box(x - 2.3, x + 2.3, -0.10, -0.03, 0.0, 7.90, e=0.0))
    add("Case_Plinth", oak_d, box(x - 2.3, x + 2.3, -1.30, -0.10, 0.0, 0.34, e=0.0))
    tops = (0.48, 2.0, 3.5, 5.0, 6.5)
    for zt in tops:
        add("Case_Shelf", oak_l, box(x - 2.3, x + 2.3, -1.36, -0.10, zt - 0.14, zt, e=0.0))
    c.books = []

    def row(x0, zb, specs, k0=0):
        """Books standing side by side from x0: specs are (width, height, depth)."""
        for i, (w, h, d) in enumerate(specs):
            cell = BOOKS[(i * 5 + k0) % len(BOOKS)]
            add(f"Case_Book{BOOKS.index(cell)}", tn(cell, zb, zb + 1.4, 0.38, 0.86), box(x0, x0 + w, -0.16 - d, -0.16, zb - 0.01, zb + h, e=0.0))
            c.books.append((x0, x0 + w, zb, zb + h, -0.16 - d, 0))
            x0 += w
        return x0

    def flat(x0, x1, zb, thick, k0=0):
        """Books lying in a pile."""
        z = zb - 0.01
        for i, t in enumerate(thick):
            cell = BOOKS[(i * 2 + k0) % len(BOOKS)]
            add(f"Case_Book{BOOKS.index(cell)}", tn(cell, zb, zb + 1.4, 0.40, 0.86), box(x0 + 0.04 * i, x1 - 0.03 * i, -1.22 + 0.05 * i, -0.2 - 0.03 * i, z, z + t, e=0.0))
            c.books.append((x0 + 0.04 * i, x1 - 0.03 * i, z, z + t, -1.22 + 0.05 * i, 1))
            z += t - 0.004
        return z

    def crate(name, cell, x0, x1, zb, h, a=0.40, b=0.70):
        add(name, tn(cell, zb, zb + 1.4, a, b), box(x0, x1, -1.26, -0.18, zb - 0.01, zb + h, e=0.05))
        c.crates.append((name, (x0 + x1) / 2, zb + h - 0.30))

    c.crates = []
    # bay 0: two storage boxes and a pile of big books
    crate("Case_BoxTeal", TEAL, x - 2.2, x - 0.45, tops[0], 1.10)
    crate("Case_BoxMustard", MUSTARD, x - 0.35, x + 1.05, tops[0], 0.95, 0.48, 0.80)
    flat(x + 1.2, x + 2.22, tops[0], (0.24, 0.22, 0.18), 1)
    # bay 1: a long row of books, one leaning, a globe
    x1 = row(x - 2.26, tops[1], [(0.22, 1.10, 0.95), (0.18, 0.98, 0.90), (0.27, 1.20, 1.0), (0.20, 1.02, 0.92), (0.24, 1.14, 0.98), (0.17, 0.92, 0.86), (0.22, 1.08, 0.96),
                                 (0.30, 1.22, 1.02), (0.20, 1.0, 0.9), (0.24, 1.12, 0.97), (0.19, 0.95, 0.88), (0.26, 1.16, 1.0)], 0)
    lean = rot(rect(x1 + 0.13, tops[1] + 0.54, 0.22, 1.08), x1 + 0.24, tops[1], 14)
    add("Case_Book0", tn(CORAL, tops[1], tops[1] + 1.4, 0.40, 0.86), prism(FA, lean, 0.18, 1.08))
    gx, gz = x + 1.72, tops[1]
    add("Case_GlobeStand", oak_d, lathe(UP, gx, -0.72, [(0.0, gz - 0.01), (0.30, gz - 0.01), (0.30, gz + 0.06), (0.07, gz + 0.12), (0.06, gz + 0.30), (0.0, gz + 0.30)], sides=12))
    sphere = [(0.0, gz + 0.24)] + [(0.40 * math.sin(t), gz + 0.64 - 0.40 * math.cos(t)) for t in np.linspace(0.35, math.pi - 0.2, 8)] + [(0.0, gz + 1.04)]
    add("Case_Globe", tn(TEAL, gz, gz + 1.1, 0.45, 0.85), lathe(UP, gx, -0.72, sphere, sides=14, soft=True))
    # bay 2: a framed photo, a toy rocket, books, a mug
    z = tops[2]
    add("Case_Photo", tn(WHITE, z, z + 1, 0.60, 0.90), box(x - 2.15, x - 1.15, -0.62, -0.52, z - 0.01, z + 0.86, e=0.0))
    rx = x - 0.62
    add("Case_Rocket", tn(WHITE, z, z + 1.2, 0.60, 0.92), lathe(UP, rx, -0.75, [(0.0, z + 0.14), (0.17, z + 0.14), (0.22, z + 0.36), (0.22, z + 0.70), (0.15, z + 0.92),
                                                                             (0.0, z + 1.12)], sides=10, soft=True))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        fr = Frame((rx, -0.75, z), (-math.sin(a), math.cos(a), 0.0), up=(0, 0, 1))
        add("Case_RocketFin", tn(CORAL, z, z + 1.2, 0.45, 0.80), prism(fr, [(0.10, 0.36), (0.42, -0.01), (0.42, 0.20), (0.18, 0.62)], -0.03, 0.03))
    x1 = row(x + 0.05, z, [(0.24, 1.12, 0.96), (0.20, 1.0, 0.9), (0.26, 1.18, 1.0), (0.18, 0.94, 0.88), (0.22, 1.06, 0.95), (0.25, 1.15, 0.98), (0.20, 0.98, 0.9)], 2)
    add("Case_Mug", tn(MUSTARD, z, z + 0.6, 0.45, 0.85), lathe(UP, x + 1.92, -0.80, [(0.0, z - 0.01), (0.17, z - 0.01), (0.19, z + 0.42), (0.15, z + 0.42), (0.14, z + 0.10),
                                                                                  (0.0, z + 0.10)], sides=12))
    # bay 3: books, a cream box, a pile with a little cactus
    z = tops[3]
    row(x - 2.26, z, [(0.25, 1.14, 0.98), (0.20, 1.0, 0.9), (0.22, 1.08, 0.95), (0.28, 1.2, 1.0), (0.19, 0.96, 0.88), (0.23, 1.1, 0.96), (0.21, 1.02, 0.92)], 3)
    crate("Case_BoxCream", CREAM, x - 0.50, x + 0.95, z, 0.92, 0.50, 0.82)
    zt = flat(x + 1.12, x + 2.2, z, (0.22, 0.20), 4)
    add("Case_CactusPot", tn(TERRA, zt, zt + 0.4, 0.45, 0.80), lathe(UP, x + 1.66, -0.72, [(0.0, zt - 0.01), (0.15, zt - 0.01), (0.20, zt + 0.26), (0.0, zt + 0.26)], sides=10))
    add("Case_Cactus", tn(LEAF, zt, zt + 0.9, 0.35, 0.80), lathe(UP, x + 1.66, -0.72, [(0.0, zt + 0.22), (0.14, zt + 0.24), (0.17, zt + 0.50), (0.12, zt + 0.72), (0.0, zt + 0.80)],
                                                                 sides=8, soft=True))
    # bay 4: tall books, a coral box, three more
    z = tops[4]
    row(x - 2.26, z, [(0.26, 1.22, 1.0), (0.22, 1.12, 0.96), (0.20, 1.04, 0.9), (0.28, 1.26, 1.02), (0.22, 1.1, 0.95), (0.19, 0.98, 0.9), (0.24, 1.18, 1.0), (0.21, 1.06, 0.93)], 1)
    crate("Case_BoxCoral", CORAL, x - 0.15, x + 1.25, z, 0.84, 0.42, 0.72)
    row(x + 1.42, z, [(0.24, 1.10, 0.96), (0.20, 0.96, 0.9), (0.25, 1.16, 1.0)], 5)
    # on top: a trailing plant, its vines hanging down the front
    z, px, py = 8.05, x - 1.45, -0.80
    add("Case_Pot", tn(WHITE, z, z + 0.8, 0.60, 0.90), lathe(UP, px, py, [(0.0, z - 0.01), (0.36, z - 0.01), (0.46, z + 0.62), (0.40, z + 0.62), (0.39, z + 0.56), (0.0, z + 0.56)], sides=12))
    bush = [(0.0, z + 0.50)] + [(0.50 * math.sin(t), z + 0.86 - 0.34 * math.cos(t)) for t in np.linspace(0.5, math.pi - 0.25, 7)] + [(0.0, z + 1.20)]
    add("Case_Bush", tn(LEAF, z + 0.4, z + 1.3, 0.35, 0.80), lathe(UP, px, py, bush, sides=12, soft=True))
    leaf = [(0.0, 0.17), (0.15, 0.06), (0.11, -0.10), (0.0, -0.22), (-0.11, -0.10), (-0.15, 0.06)]
    for k, (dx, drop) in enumerate(((-0.42, 1.9), (0.02, 2.5), (0.44, 1.5))):
        pts = [(px + dx * 0.5, py - 0.2, z + 0.80), (px + dx, -1.38, z + 0.74), (px + dx, -1.555, z + 0.42), (px + dx + 0.03, -1.555, z - drop)]
        yv = 1.555 + 0.07 * k                                                # each vine hangs at a depth of its own, and its leaves at two
        pts = [(px + dx * 0.5, py - 0.2, z + 0.80), (px + dx, -1.38, z + 0.74), (px + dx, -yv, z + 0.42), (px + dx + 0.03, -yv, z - drop)]
        add("Case_Vine", tn(LEAF, z - 2.5, z + 1, 0.25, 0.60), kit.pipe(kit.fillet(pts, 0.14, 3), 0.035, sides=6))
        n = int(drop / 0.45)
        for i in range(n):
            lz = z + 0.2 - (i + 0.6) * (drop / n)
            lx = px + dx + (0.13 if (i + k) % 2 else -0.13)
            add("Case_VineLeaf", tn(LEAF, z - 2.5, z + 1, 0.40, 0.90), prism(FA, rot([(lx + a, lz + b) for a, b in leaf], lx, lz, 35 if (i + k) % 2 else -35),
                                                                          yv - 0.034 + 0.018 * ((i + k) % 2), yv + 0.012 + 0.018 * ((i + k) % 2)))


# --------------------------------------------------------------------------- the bed
def bed(c):
    add, x = c.add, DX
    oak, oak_d = tn(HONEY, 0, 4.2, 0.42, 0.70), tn(HONEY, 0, 4.2, 0.30, 0.56)

    def board(top, r, leg=0.5):
        pts = [(-2.5, 0.0), (-2.0, 0.0), (-2.0, leg), (2.0, leg), (2.0, 0.0), (2.5, 0.0), (2.5, top - r)]
        pts += [(2.5 - r + r * math.cos(t), top - r + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 6)[1:]]
        pts += [(-2.5 + r - r * math.sin(t), top - r + r * math.cos(t)) for t in np.linspace(0, math.pi / 2, 6)]
        return [(x + a, b) for a, b in pts]

    add("Bed_Head", oak, prism(FA, board(4.2, 0.8), 0.0, 0.30))
    add("Bed_Pad", tn(TEAL, 2.0, 4.0, 0.50, 0.82), chamfer(prism(FA, kit.rrect(x, 3.05, 3.7, 1.5, 0.4, 3), 0.29, 0.41), width=0.05))
    add("Bed_Foot", oak, prism(FA, board(2.1, 0.45), 8.74, 9.0))
    add("Bed_Frame", oak_d, box(x - 2.44, x + 2.44, -8.75, -0.29, 0.75, 1.35, e=0.0))
    add("Bed_Mattress", tn(WHITE, 1.3, 2.1, 0.55, 0.85), chamfer(box(x - 2.36, x + 2.36, -8.70, -0.32, 1.34, 2.05, e=0.0), width=0.10))
    add("Bed_Quilt", tn(TEAL, 1.1, 2.2, 0.36, 0.64), chamfer(box(x - 2.46, x + 2.46, -8.75, -2.70, 1.15, 2.14, e=0.0), width=0.10))
    add("Bed_Sheet", tn(WHITE, 1.4, 2.2, 0.62, 0.92), chamfer(box(x - 2.48, x + 2.48, -3.30, -2.55, 1.50, 2.19, e=0.0), width=0.07))
    for s in (-1, 1):
        a, b = sorted((x + s * 0.12, x + s * 2.2))
        add("Bed_Pillow", tn(WHITE, 2.0, 2.6, 0.62, 0.94), chamfer(box(a, b, -1.78, -0.46, 2.0, 2.52, e=0.0), width=0.15))
    add("Bed_Cushion", tn(MUSTARD, 2.2, 3.4, 0.48, 0.82), chamfer(prism(FA, rot(kit.rrect(x + 0.15, 2.92, 1.15, 1.15, 0.2, 2), x + 0.15, 2.92, 10), 1.62, 1.98), width=0.06))
    add("Bed_Throw", tn(MUSTARD, 1.2, 2.2, 0.44, 0.76), chamfer(box(x - 2.52, x + 2.52, -8.05, -6.65, 1.25, 2.20, e=0.0), width=0.06))
    add("Bed_Star", tn(CORAL, 2.1, 2.4, 0.50, 0.80), chamfer(prism(UP, star(x + 1.05, -4.7, 0.62, 0.55, 0.3), 2.12, 2.38), width=0.05))


# --------------------------------------------------------------------------- the floor lamp
def lamp(c):
    add, x = c.add, LX
    oak = tn(HONEY, 0, 4.6, 0.40, 0.72)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        add("Lamp_Leg", oak, v1.rod((x + 1.15 * math.cos(a), 1.15 * math.sin(a), 0.0), (x + 0.10 * math.cos(a), 0.10 * math.sin(a), 4.55), 0.09, sides=8))
    add("Lamp_Tray", tn(HONEY, 0, 4.6, 0.52, 0.78), lathe(UP, x, 0.0, [(0.0, 1.86), (0.74, 1.86), (0.76, 1.90), (0.76, 1.96), (0.0, 1.96)], sides=12))
    add("Lamp_Hub", tn(CHAR, 4.3, 5.2, 0.35, 0.70), lathe(UP, x, 0.0, [(0.0, 4.35), (0.22, 4.35), (0.27, 4.45), (0.27, 4.70), (0.12, 4.80), (0.07, 4.86), (0.07, 5.20), (0.0, 5.20)], sides=10))
    add("LitLampShade", tn(WARM, 5.0, 6.9, 0.35, 0.90), lathe(UP, x, 0.0, [(0.0, 5.12), (1.0, 5.12), (1.0, 5.0), (1.12, 5.0), (0.95, 6.9), (0.83, 6.9), (0.83, 6.78), (0.0, 6.78)], sides=18))
    add("Lamp_Cord", tn(CHAR, 4.2, 5.2, 0.30, 0.60), v1.rod((x + 0.55, -0.35, 4.42), (x + 0.55, -0.35, 5.13), 0.025, sides=6))
    add("Lamp_Bead", tn(CORAL, 4.2, 4.5, 0.50, 0.85), lathe(UP, x + 0.55, -0.35, [(0.0, 4.28), (0.07, 4.33), (0.07, 4.40), (0.0, 4.46)], sides=8, soft=True))


# --------------------------------------------------------------------------- the big plant
def plant(c):
    add, x = c.add, PX
    add("Plant_Pot", tn(CREAM, 0, 1.5, 0.50, 0.86), lathe(UP, x, 0.0, [(0.0, 0.0), (0.62, 0.0), (0.66, 0.08), (0.86, 1.35), (0.92, 1.38), (0.92, 1.52), (0.80, 1.52),
                                                                    (0.78, 1.40), (0.0, 1.40)], sides=14))
    add("Plant_Soil", tn(SOIL, 1.3, 1.5, 0.40, 0.60), lathe(UP, x, 0.0, [(0.0, 1.38), (0.80, 1.38), (0.80, 1.45), (0.0, 1.45)], sides=14))
    trunk = [(x, 0.0, 1.40), (x + 0.06, 0.03, 2.4), (x - 0.04, -0.03, 3.3), (x + 0.03, 0.0, 4.1)]
    add("Plant_Trunk", tn(SOIL, 1.4, 4.2, 0.45, 0.80), kit.pipe(trunk, 0.085, sides=8))
    c.leaves = []
    specs = [(1.75, 20, 1.55, 0.95, 25), (2.05, 150, 1.6, 1.0, 20), (2.4, 265, 1.65, 1.05, 28), (2.75, 60, 1.6, 1.0, 32), (3.1, 190, 1.5, 0.95, 36), (3.4, 320, 1.45, 0.9, 40),
             (3.7, 100, 1.3, 0.85, 48), (3.95, 230, 1.15, 0.75, 55), (4.05, 0, 0.95, 0.6, 80)]
    for i, (z, turn, length, width, lift) in enumerate(specs):
        t, e = math.radians(turn), math.radians(lift)
        out = np.array([math.cos(t), math.sin(t), 0.0])
        a = out * math.cos(e) + np.array([0, 0, 1.0]) * math.sin(e)             # along the leaf
        side = np.array([-math.sin(t), math.cos(t), 0.0])
        n = np.cross(side, a)                                                 # the leaf's upper face
        o = np.array([x + 0.02, 0.0, z])
        fr = Frame(tuple(o), tuple(n), up=tuple(a))
        L, W = length, width / 2
        pts = [(0.0, 0.0), (0.07, 0.16 * L), (0.75 * W, 0.34 * L), (W, 0.58 * L), (0.62 * W, 0.86 * L), (0.0, L), (-0.62 * W, 0.86 * L), (-W, 0.58 * L), (-0.75 * W, 0.34 * L),
               (-0.07, 0.16 * L)]
        add(f"Plant_Leaf{i}", tn(LEAF, 1.5, 5.0, 0.38, 0.84), prism(fr, pts, -0.03, 0.03))
        c.leaves.append((i, o, fr.r.copy(), a, L, W))


# --------------------------------------------------------------------------- the bean bag
def beanbag(c):
    x = NX
    sections = [(1.20, 1.20, 0.0, 0.0), (1.50, 1.50, 0.0, 0.22), (1.60, 1.60, 0.0, 0.60), (1.52, 1.46, 0.06, 1.0), (1.22, 1.02, 0.46, 1.45), (0.98, 0.72, 0.76, 1.95),
                (0.72, 0.46, 0.96, 2.40), (0.36, 0.22, 1.02, 2.65)]
    c.add("Bag_Body", tn(CORAL, 0, 2.65, 0.40, 0.78), kit.loft(UP, [(ellipse(x, cy, rx, ry), z) for rx, ry, cy, z in sections], soft=True))
    c.add("Bag_Knot", tn(CORAL, 2.5, 2.9, 0.30, 0.55), lathe(UP, x, 1.02, [(0.0, 2.60), (0.16, 2.62), (0.20, 2.72), (0.12, 2.82), (0.0, 2.84)], sides=8, soft=True))
    c.bag = sections


# --------------------------------------------------------------------------- the bedside table
def bedside(c):
    add, x = c.add, TX
    oak = tn(HONEY, 0, 2.2, 0.42, 0.72)
    white = tn(WHITE, 0.3, 2.0, 0.52, 0.84)
    body = c.body("Side_Body", box(x - 0.9, x + 0.9, -1.50, 0.0, 0.36, 2.0, e=0.0), white, floor=tn(CREAM, 0.3, 2.0, 0.35, 0.60))
    body.pocket(FA, 1.50, rect(x, 0.84, 1.56, 0.64), depth=1.30)
    add("Side_Top", oak, box(x - 1.0, x + 1.0, -1.60, 0.0, 2.0, 2.14, e=0.04))
    for sx in (-0.72, 0.72):
        for sy in (-1.32, -0.18):
            add("Side_Leg", oak, lathe(UP, x + sx, sy, [(0.0, 0.0), (0.07, 0.0), (0.12, 0.37), (0.0, 0.37)], sides=8))
    add("Side_Drawer", tn(TEAL, 1.2, 1.9, 0.45, 0.75), chamfer(box(x - 0.80, x + 0.80, -1.565, -1.49, 1.27, 1.90, e=0.0), width=0.02))
    add("Side_Knob", tn(CORAL, 1.4, 1.8, 0.45, 0.85), lathe(FA, x, 1.585, [(0.05, 1.555), (0.05, 1.61), (0.10, 1.64), (0.10, 1.69), (0.0, 1.72)], sides=10))
    add("Side_Book", tn(CORAL, 0.5, 0.8, 0.45, 0.80), box(x - 0.60, x + 0.25, -1.36, -0.40, 0.515, 0.67, e=0.0))
    add("Side_Book2", tn(BLUE, 0.5, 0.9, 0.45, 0.80), box(x - 0.52, x + 0.20, -1.30, -0.42, 0.665, 0.80, e=0.0))
    lx, ly = x - 0.42, -0.62
    add("Side_LampBase", tn(TEAL, 2.1, 3.0, 0.42, 0.84), lathe(UP, lx, ly, [(0.0, 2.13), (0.30, 2.13), (0.33, 2.20), (0.17, 2.50), (0.07, 2.80), (0.07, 3.02), (0.0, 3.02)], sides=12))
    add("LitSideShade", tn(WARM, 2.9, 3.65, 0.35, 0.90), lathe(UP, lx, ly, [(0.0, 2.99), (0.50, 2.99), (0.50, 2.92), (0.58, 2.92), (0.36, 3.62), (0.0, 3.62)], sides=14))
    add("Side_Clock", tn(CORAL, 2.1, 2.6, 0.45, 0.80), chamfer(box(x + 0.22, x + 0.74, -1.08, -0.82, 2.13, 2.56, e=0.0), width=0.05))
    add("Side_Mug", tn(MUSTARD, 2.1, 2.6, 0.45, 0.85), lathe(UP, x + 0.55, -0.40, [(0.0, 2.13), (0.15, 2.13), (0.17, 2.50), (0.13, 2.50), (0.12, 2.22), (0.0, 2.22)], sides=10))


def make():
    c = H.Asset(MOD)
    games(c)
    rug(c)
    bookcase(c)
    bed(c)
    lamp(c)
    plant(c)
    beanbag(c)
    bedside(c)
    return c.done()


# --------------------------------------------------------------------------- paint
TEALC, CORALC, MUSTC, CREAMC = np.array([0.16, 0.50, 0.53]), np.array([0.87, 0.36, 0.28]), np.array([0.90, 0.68, 0.22]), np.array([0.95, 0.91, 0.80])


def paint_rug(p):
    m = H.part(p, "Rug_Top") & p.facing((0, 0, 1), 0.7)
    if not m.any():
        return
    P = p.P[m]
    x, y = P[:, 0] - RX, P[:, 1]
    d = np.minimum(6.7 - np.abs(x), 5.0 - np.abs(y))
    col = np.tile(CREAMC, (len(x), 1))
    col[(d > 0.45) & (d < 1.20)] = TEALC
    col[(d > 1.42) & (d < 1.58)] = CORALC
    for cx, colour in ((-3.3, CORALC), (0.0, MUSTC), (3.3, CORALC)):
        v = np.abs(x - cx) / 1.45 + np.abs(y) / 2.35
        col[v < 1.0] = colour
        col[(v > 0.56) & (v < 0.70)] = CREAMC
        col[v < 0.26] = TEALC
    for cx in (-1.65, 1.65):
        for cy in (-1.75, 1.75):
            col[np.abs(x - cx) / 0.42 + np.abs(y - cy) / 0.42 < 1.0] = TEALC
    weave = 0.95 + 0.07 * jp.noise(P * np.array([1.0, 9.0, 1.0]), 0.06, 4) + 0.03 * jp.noise(P * np.array([9.0, 1.0, 1.0]), 0.06, 7)
    p.colour[m] = np.clip(col * weave[:, None], 0, 1)
    side = H.part(p, "Rug_Top") & ~m
    p.fill(side, TEALC * 0.85)
    fringe = H.part(p, "Rug_Fringe")
    if fringe.any():
        yy = p.P[fringe][:, 1]
        p.colour[fringe] = p.colour[fringe] * (0.90 + 0.10 * np.cos(yy / 0.4 * 2 * math.pi * 3))[:, None]


def paint_books(p, c):
    books = H.part(p, "Case_Book*")
    if not books.any():
        return
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, front = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)
    pages = np.array([0.94, 0.91, 0.82])
    for x0, x1, z0, z1, yf, lying in c.books:
        inside = books & (x > x0 - 0.004) & (x < x1 + 0.004) & (z > z0 - 0.004) & (z < z1 + 0.004)
        if lying:
            edge = inside & p.facing((1, 0, 0), 0.7)                          # the pile shows its pages at one end
            p.fill(edge, pages)
            band = inside & front & (x > x0 + 0.12) & (x < x0 + 0.22)
            p.tint(band, pages, 0.85)
        else:
            p.fill(inside & up, pages)
            h = z1 - z0
            band = inside & front & (z > z0 + 0.62 * h) & (z < z0 + 0.74 * h)
            p.tint(band, pages, 0.85)
            dot = inside & front & (np.abs(z - (z0 + 0.22 * h)) < 0.05) & (np.abs(x - (x0 + x1) / 2) < 0.05)
            p.tint(dot, pages, 0.7)


def leaf_paint(p, c):
    for i, o, r, a, L, W in c.leaves:
        m = H.part(p, f"Plant_Leaf{i}")
        if not m.any():
            continue
        q = p.P[m] - o[None, :]
        u, v = q @ np.array(r), q @ np.array(a)
        rib = np.exp(-(u / 0.035) ** 2)
        vein = np.exp(-(((v - np.abs(u) * 0.7) % 0.26 - 0.13) / 0.022) ** 2) * (np.abs(u) > 0.04) * (v > 0.12 * L)
        col = p.colour[m] * (0.90 + 0.16 * np.clip(v / L, 0, 1))[:, None]
        light = np.array([0.72, 0.88, 0.50])
        col = jp.mix(col, light, np.clip(0.75 * rib + 0.32 * vein, 0, 1)[:, None])
        p.colour[m] = np.clip(col, 0, 1)


def paint(p, c):
    part = lambda *names: H.part(p, *names)                               # noqa: E731
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, front = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)
    # wood
    H.wood(p, part("Case_Side", "Lamp_Leg", "Side_Leg", "Bed_Head", "Bed_Foot"), axis=2, seed=5, lines=1.8, strength=0.40)
    H.wood(p, part("Case_Top", "Case_Shelf", "Case_Plinth", "Bed_Frame", "Side_Top", "Lamp_Tray", "Case_GlobeStand"), axis=0, seed=8, lines=1.8, strength=0.40)
    head = part("Bed_Head") & front
    for xb in (-1.25, 0.0, 1.25):
        jp.seam(p, head, x, DX + xb, width=0.022, depth=0.35)
    # the board games: a lid line and a label band on each, pips on the dice
    for name, zl in (("Game1", 0.20), ("Game2", 0.46), ("Game3", 0.68)):
        g = part(name)
        jp.seam(p, g & ~up, z, zl, width=0.012, depth=0.35)
        p.tint(g & front & (np.abs(x - GX) < 0.34) & (z < zl - 0.04), CREAMC, 0.85)
    top = part("Game3") & up
    p.tint(top & (np.hypot(x - GX - 0.03, y + 0.03) < 0.22), CREAMC, 0.9)
    p.tint(top & (np.hypot(x - GX - 0.03, y + 0.03) < 0.12), CORALC, 0.9)
    die = part("Die")
    for dx, dy in ((-0.21, -0.11), (0.11, 0.15)):
        for ox, oy in ((0, 0), (-0.045, -0.045), (0.045, 0.045)):
            p.fill(die & up & (np.hypot(x - GX - dx - ox, y - dy - oy) < 0.017), (0.15, 0.15, 0.18))
        p.fill(die & front & (np.hypot(x - GX - dx, z - 0.84) < 0.02), (0.15, 0.15, 0.18))
    paint_rug(p)
    p.fill(part("Rug_Under"), (0.30, 0.28, 0.26))
    # the bookcase's things
    paint_books(p, c)
    for name, cx, cz in c.crates:
        g = part(name) & front
        slot = (np.abs(x - cx) < 0.26) & (np.abs(z - cz) < 0.075) | (np.hypot(np.abs(x - cx) - 0.26, z - cz) < 0.075)
        p.fill(g & slot, (0.16, 0.13, 0.12), 0.85)
        jp.seam(p, part(name) & ~up, z, cz + 0.18, width=0.014, depth=0.25)
    photo = part("Case_Photo") & front
    if photo.any():
        P = p.P[photo]
        u, v = P[:, 0] - (BX - 1.65), P[:, 2] - 3.5
        col = np.tile(np.array([0.99, 0.87, 0.62]), (len(u), 1))
        col[v < 0.36 + 0.07 * np.sin(u * 6.0)] = TEALC * 1.15
        col[v < 0.24 + 0.05 * np.sin(u * 5.0 + 2.0)] = np.array([0.35, 0.62, 0.36])
        col[np.hypot(u - 0.14, v - 0.56) < 0.13] = CORALC
        frame = (np.abs(u) > 0.41) | (v < 0.085) | (v > 0.775)
        col[frame] = np.array([0.97, 0.96, 0.93])
        p.colour[photo] = col
    globe = part("Case_Globe")
    if globe.any():
        P = p.P[globe]
        land = jp.noise(P * 1.0, 0.22, 11) > 0.56
        col = p.colour[globe]
        col[land] = jp.mix(col[land], np.array([0.50, 0.74, 0.36]), 0.9)
        p.colour[globe] = col
    rocket = part("Case_Rocket")
    p.tint(rocket & (z > 3.5 + 0.90), CORALC, 0.9)
    p.tint(rocket & front & (np.hypot(x - (BX - 0.62), z - 4.08) < 0.085), TEALC, 0.9)
    p.vary(part("Case_Bush", "Case_Cactus"), 0.07, 0.10, seed=5)
    p.tint(part("Case_Pot") & (np.abs(z - 8.36) < 0.07), CORALC, 0.85)
    # the bed
    quilt = part("Bed_Quilt")
    if quilt.any():
        P = p.P[quilt]
        u, v = P[:, 0] - DX, P[:, 1]
        a, b = (u + v) / 1.1, (u - v) / 1.1
        line = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))) * 1.1
        col = p.colour[quilt] * (1.0 - 0.20 * np.exp(-(line / 0.03) ** 2))[:, None]
        col = col * (1.0 + 0.05 * np.cos(a * 2 * math.pi) * np.cos(b * 2 * math.pi))[:, None]
        band = (v < -3.75) & (v > -4.35)
        col[band] = CREAMC * 0.97
        col[(v < -4.5) & (v > -4.62)] = CORALC
        p.colour[quilt] = np.clip(col, 0, 1)
    throw = part("Bed_Throw")
    for xs in (-2.05, -1.80, 1.80, 2.05):
        p.tint(throw & (np.abs(x - DX - xs) < 0.07), CREAMC, 0.9)
    p.tint(throw & (np.abs(np.abs(z - 1.42) - 0.0) < 0.05) & ~up, CREAMC, 0.9)
    pillow = part("Bed_Pillow")
    p.tint(pillow & (np.abs(np.abs(x - DX) - 1.16) > 0.86) & (np.abs(np.abs(x - DX) - 1.16) < 0.93), CORALC, 0.85)
    cushion = part("Bed_Cushion") & front
    p.tint(cushion & (np.hypot(x - DX - 0.15, z - 2.92) < 0.30), CREAMC, 0.9)
    p.tint(cushion & (np.hypot(x - DX - 0.15, z - 2.92) < 0.17), TEALC, 0.9)
    pad = part("Bed_Pad") & front
    for bx in (-1.1, 0.0, 1.1):
        p.tint(pad & (np.hypot(x - DX - bx, z - 3.05) < 0.07), np.array([0.07, 0.28, 0.31]), 0.8)
    p.vary(part("Bed_Pad", "Bed_Star", "Bed_Cushion", "Bed_Throw", "Bag_Body"), 0.03, 0.05, seed=3)
    star_m = part("Bed_Star") & up
    if star_m.any():
        r = np.hypot(x[star_m] - DX - 1.05, y[star_m] + 4.7)
        col = p.colour[star_m]
        p.colour[star_m] = jp.mix(col, np.array([1.0, 0.80, 0.70]), (0.55 * np.exp(-(r / 0.22) ** 2))[:, None])
    # the plant
    leaf_paint(p, c)
    p.tint(part("Plant_Pot") & (z > 0.62) & (z < 0.86), CORALC, 0.9)
    p.tint(part("Plant_Pot") & (z > 0.92) & (z < 0.98), TEALC, 0.9)
    p.vary(part("Plant_Soil"), 0.10, 0.07, seed=2)
    # the bean bag: seams from the top knot down
    bag = part("Bag_Body")
    if bag.any():
        P = p.P[bag]
        zz = P[:, 2]
        cy = np.interp(zz, [s[3] for s in c.bag], [s[2] for s in c.bag])
        ang = np.degrees(np.arctan2(P[:, 1] - cy, P[:, 0] - NX)) % 60.0
        r = np.hypot(P[:, 1] - cy, P[:, 0] - NX)
        dist = np.minimum(ang, 60.0 - ang) * math.pi / 180.0 * r
        seam = np.exp(-(dist / 0.022) ** 2) * (zz > 0.12)
        col = p.colour[bag] * (1.0 - 0.30 * seam)[:, None]
        p.colour[bag] = np.clip(col, 0, 1)
    # the bedside table
    drawer = part("Side_Drawer") & front
    if drawer.any():
        d = np.minimum(np.minimum(x[drawer] - (TX - 0.80), (TX + 0.80) - x[drawer]), np.minimum(z[drawer] - 1.27, 1.90 - z[drawer]))
        p.colour[drawer] = p.colour[drawer] * (1 - 0.30 * np.exp(-((d - 0.12) / 0.014) ** 2))[:, None]
    clock = part("Side_Clock") & front
    if clock.any():
        u, v = x[clock] - (TX + 0.48), z[clock] - 2.345
        r = np.hypot(u, v)
        col = p.colour[clock]
        col[r < 0.17] = np.array([0.97, 0.95, 0.88])
        hand = ((np.abs(u) < 0.014) & (v > 0) & (v < 0.12)) | ((np.abs(v - u * 0.5) < 0.014) & (u > 0) & (u < 0.09))
        col[hand & (r < 0.17)] = np.array([0.15, 0.15, 0.18])
        p.colour[clock] = col
    p.fill(part("Side_Book", "Side_Book2") & front, (0.94, 0.91, 0.82))
    p.fill(part("Case_Mug", "Side_Mug") & up & (z < 3.63) & ((np.hypot(x - (BX + 1.92), y + 0.80) < 0.14) | (np.hypot(x - (TX + 0.55), y + 0.40) < 0.12)), (0.36, 0.22, 0.14))
    # the lamp shades: lit from inside, warmest in the middle, a darker band at each rim
    shades = []
    for name, cx, cy, z0, z1 in (("LitLampShade", LX, 0.0, 5.0, 6.9), ("LitSideShade", TX - 0.42, -0.62, 2.92, 3.62)):
        m = part(name)
        if not m.any():
            continue
        P = p.P[m]
        t = np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1)
        glow = np.exp(-((t - 0.40) / 0.42) ** 2)
        col = jp.mix(np.array([0.98, 0.66, 0.30]), np.array([1.0, 0.94, 0.72]), glow[:, None])
        rim = (t < 0.06) | (t > 0.94)
        col[rim] = np.array([0.88, 0.52, 0.22])
        under = p.N[m][:, 2] < -0.7
        col[under] = np.array([1.0, 0.97, 0.84])
        p.colour[m] = col
        shades.append((m, col.copy()))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.72, light=0.18, edge=0.10)
    for m, col in shades:
        p.colour[m] = col
    lamp_m = part("LitLampShade")
    if lamp_m.any():
        p.spill(lamp_m, (1.0, 0.78, 0.42), radius=0.9, amount=0.40, onto=part("Lamp_Hub", "Lamp_Leg", "Lamp_Cord"))
    side_m = part("LitSideShade")
    if side_m.any():
        p.spill(side_m, (1.0, 0.78, 0.42), radius=0.7, amount=0.40, onto=part("Side_Top", "Side_LampBase", "Side_Clock", "Side_Mug"))
