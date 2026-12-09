"""The vlogging room's furnishings, the WALL set (C77): one SET of painted modules sharing a texture.

What hangs on a creator's wall, in sage, white, birch, coral, warm yellow and deep green. What a
player remembers is the sign: a speech bubble with a heart in it, in one line of pink light.

Modules (each its own mesh and Model; `place` is its origin: on the wall plane y = 0, at the middle
of the piece's bottom edge; every piece stands out to -Y):

    LedSign   Sign_*    a dark board 4.6 x 3.8 with a bubble and a heart in tube (Neon: ROOMD_NeonGlowA)
    Panels    Pan_*     eleven felt hexagons, 6.4 x 3.7, deep green and yellow, one coral
    Shelf     Shelf_*   a birch shelf 7 wide on two brackets: a plant, three products, a star award, books, a photo
    WallArt   Art_*     three framed pictures, 5.0 x 3.5 in all
    Plant     Plant_*   a trailing plant in a hanging pot on a bracket, 4.5 high
    (main mesh)         headphones on a wooden peg

z up; studs. A module's bottom is at z = 0; INFO says how high above the floor it hangs.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "furnishings", "room-vlog-wall-v1", "ROOMD", 4.5
TEXTURE = 1024
BLUE, CORAL, YELLOW, CREAM, BIRCH, SAGE, KRAFT, WARM, METAL, FOREST, TERRA, PINK = (H.X[i] for i in range(12))

HX, LX, AX, SX, WX, PX = 0.0, 10.0, 21.0, 33.0, 45.0, 55.0          # where each is drawn along x
NEON = {"A": (255, 96, 132)}
MOVING = {"LedSign": dict(parts=["Sign_*"], place=(LX, 0.0, 0.0)),
          "Panels": dict(parts=["Pan_*"], place=(AX, 0.0, 0.0)),
          "Shelf": dict(parts=["Shelf_*"], place=(SX, 0.0, 0.0)),
          "WallArt": dict(parts=["Art_*"], place=(WX, 0.0, 0.0)),
          "Plant": dict(parts=["Plant_*"], place=(PX, 0.0, 0.0))}
SHELF_Z = 0.78
ATTACH = {"Shelf1": dict(at=(SX - 0.35, -0.48, SHELF_Z), yaw=0.0, note="a free place on the shelf (Shelf), between the products and the award: 0.6 wide"),
          "Shelf2": dict(at=(SX + 1.25, -0.48, SHELF_Z), yaw=0.0, note="a free place on the shelf, between the award and the books: 0.6 wide")}
WEIGHTS = {"Head*": 1.7, "Sign_Board": 0.9, "Sign_*": 0.8, "Pan_*": 0.75, "Shelf_Plank": 0.7, "Shelf_Bracket": 0.6, "Shelf_*": 1.5,
           "Art_Pic*": 1.9, "Art_*": 0.9, "Plant_Leaf*": 0.8, "Plant_*": 0.8}
INFO = dict(name="Vlogging room: wall pieces", category="studio furnishings",
            modules="LedSign: 4.6 wide, 3.8 high, 0.3 off the wall; hang its bottom 6.0 above the floor, beside the backdrop or over the sofa. "
                    "Panels: 6.4 wide, 3.7 high, up to 0.34 thick; bottom 5.0 above the floor, behind where the microphone is used. "
                    "Shelf: 7.0 wide, 0.95 deep, 2.3 high with what stands on it; bottom (the brackets' feet) 5.2 above the floor. "
                    "WallArt: 5.0 wide, 3.5 high, 0.14 thick; bottom 5.0 above the floor. "
                    "Plant: 1.5 wide, 4.5 high, 1.85 off the wall; origin 3.8 above the floor (the lowest leaf hangs about 0.2 above the origin), in a corner or beside the window. "
                    "Main (the headphones on a peg): 2.0 wide, 2.2 high, 1.2 off the wall; bottom 3.4 above the floor, by the door or the filming table.",
            notes="A set: every module is its own mesh sharing one texture. ROOMD_NeonGlowA (the sign's tube) belongs to LedSign: put it in that Model. "
                  "The board carries the tube's light in paint, so the sign reads with or without the Neon mesh. The pictures are the run's own designs: no words, no marks.")
VIEWS = [("front left", (-0.5, -1.0, 0.35)), ("front right", (0.5, -1.0, 0.35)), ("left end", (-1.0, -0.6, 0.3)), ("above", (0.2, -0.6, 1.2))]


def tn(cell, z0, z1, a, b):
    return kit.tone(cell, z0, z1, a, b, 0.10)


def tilted(origin, normal):
    n = np.array(normal, dtype=float)
    n /= np.linalg.norm(n)
    u = np.array([0.0, 0.0, 1.0]) - n[2] * n
    u /= np.linalg.norm(u)
    return Frame(tuple(origin), tuple(n), up=tuple(u))


def star(cx, cy, r, inner=0.46):
    out = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        q = r if k % 2 == 0 else r * inner
        out.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return out


# --------------------------------------------------------------------------- the headphones on a peg (the main mesh)
def headphones(c):
    add, x = c.add, HX
    dark = tn(H.GRAPHITE, 0, 2.3, 0.30, 0.75)
    cz, r0, r1 = 1.34, 0.76, 0.86                                     # the band's arc: its centre's height, inner and outer radius
    add("HeadPlate", tn(SAGE, 1.6, 2.4, 0.4, 0.8), lathe(FA, x, 2.0, [(0.23, 0.0), (0.23, 0.06), (0.19, 0.09), (0.0, 0.09)], sides=14))
    add("HeadPeg", tn(BIRCH, 1.8, 2.3, 0.4, 0.8), v1.rod((x, -0.05, 1.98), (x, -0.98, 2.07), 0.095, sides=10),
        lathe(tilted((x, -0.92, 2.064), (0.0, -0.995, 0.098)), 0, 0, [(0.14, 0.0), (0.14, 0.10), (0.10, 0.14), (0.0, 0.14)], sides=10))
    arc = [(x + r1 * math.cos(a), cz + r1 * math.sin(a)) for a in np.linspace(math.radians(-8), math.radians(188), 15)]
    arc += [(x + r0 * math.cos(a), cz + r0 * math.sin(a)) for a in np.linspace(math.radians(188), math.radians(-8), 15)]
    add("HeadBand", dark, prism(FA, arc, 0.48, 0.74))
    pad = [(x + (r0 + 0.02) * math.cos(a), cz + (r0 + 0.02) * math.sin(a)) for a in np.linspace(math.radians(50), math.radians(130), 9)]
    pad += [(x + (r0 - 0.07) * math.cos(a), cz + (r0 - 0.07) * math.sin(a)) for a in np.linspace(math.radians(130), math.radians(50), 9)]
    add("HeadPad", tn(YELLOW, 1.8, 2.3, 0.45, 0.85), prism(FA, pad, 0.45, 0.77))
    for s in (-1, 1):
        a, b = sorted((x + s * 0.74, x + s * 0.90))
        add("HeadYoke", tn(METAL, 0.8, 1.5, 0.4, 0.8), box(a, b, -0.68, -0.54, 0.74, 1.34, e=0.03))
        shell = [(0.50, 0.56), (0.57, 0.62), (0.57, 0.80), (0.47, 0.93), (0.22, 0.98), (0.0, 0.98)]
        cush = [(0.40, 0.42), (0.50, 0.44), (0.535, 0.50), (0.535, 0.60)]
        if s < 0:
            shell, cush = [(r, -d) for r, d in shell[::-1]], [(r, -d) for r, d in cush[::-1]]
        add("HeadCup", tn(CORAL, 0.0, 1.3, 0.42, 0.80), lathe(FX, -0.61, 0.62, [(r, x + d) for r, d in shell], sides=16))
        add("HeadCushion", tn(CREAM, 0.0, 1.3, 0.45, 0.85), lathe(FX, -0.61, 0.62, [(r, x + d) for r, d in cush], sides=16))


# --------------------------------------------------------------------------- the LED sign
SIGN_Z, TUBE = 1.9, 0.22                                             # the board's middle; the tube's depth off the wall


def bubble_path():
    w, h, r, cx, cz = 3.5, 2.2, 0.55, LX, SIGN_Z + 0.22
    pts = [(-0.30, -h / 2)]

    def corner(ox, oz, a0):
        for k in range(1, 5):
            a = math.radians(a0 + 90 * k / 5)
            pts.append((ox + r * math.cos(a), oz + r * math.sin(a)))
    pts.append((w / 2 - r, -h / 2))
    corner(w / 2 - r, -h / 2 + r, -90)
    pts.append((w / 2, h / 2 - r))
    corner(w / 2 - r, h / 2 - r, 0)
    pts.append((-w / 2 + r, h / 2))
    corner(-w / 2 + r, h / 2 - r, 90)
    pts.append((-w / 2, -h / 2 + r))
    corner(-w / 2 + r, -h / 2 + r, 180)
    pts += [(-w / 2 + r, -h / 2), (-1.02, -h / 2), (-1.22, -h / 2 - 0.52)]                       # the tail
    return [(cx + a, cz + b) for a, b in pts]


def heart_path():
    out = []
    for k in range(22):
        t = 2 * math.pi * k / 22
        out.append((LX + 0.050 * 16 * math.sin(t) ** 3, SIGN_Z + 0.27 + 0.050 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
    return out


BUBBLE, HEART = bubble_path(), heart_path()


def sign(c):
    add, x = c.add, LX
    add("Sign_Board", tn(H.GRAPHITE, 0, 3.8, 0.16, 0.42), chamfer(prism(FA, kit.rrect(x, SIGN_Z, 4.6, 3.8, 0.40, 4), 0.07, 0.17), width=0.025))
    for sx in (-1.95, 1.95):
        for sz in (0.38, 3.42):
            add("Sign_Studs", tn(METAL, 0, 3.8, 0.5, 0.9), lathe(FA, x + sx, sz, [(0.07, 0.0), (0.07, 0.19), (0.11, 0.20), (0.11, 0.235), (0.0, 0.25)], sides=10))
    for name, path in (("NeonA_Bubble", BUBBLE), ("NeonA_Heart", HEART)):
        n = len(path)
        for k in range(n):
            (ax, az), (bx, bz) = path[k], path[(k + 1) % n]
            add(name, kit.flat(PINK, 0.9), v1.rod((ax, -TUBE, az), (bx, -TUBE, bz), 0.062, sides=6))


# --------------------------------------------------------------------------- the acoustic panels
HEX_R = 0.74
HEXES = [(-1.92, 0), (-0.64, 0), (0.64, 0), (-2.56, 1), (-1.28, 1), (0.0, 1), (1.28, 1), (2.56, 1), (-0.64, 2), (0.64, 2), (1.92, 2)]
HEX_COL = "GYGYGCGYGGY"                                              # green, yellow, one coral


def panels(c):
    add, x = c.add, AX
    cells = {"G": FOREST, "Y": YELLOW, "C": CORAL}
    for k, (hx, row) in enumerate(HEXES):
        z = HEX_R + row * 1.5 * HEX_R
        cls = int(round((hx + 2.56) / 1.28)) % 3 if row == 1 else (int(round((hx + 1.92) / 1.28)) + 2) % 3      # no two neighbours alike
        back, front = 0.012 * cls, 0.20 + 0.07 * cls
        outline = [(x + hx + (HEX_R + 0.012) * math.cos(math.radians(30 + 60 * i)), z + (HEX_R + 0.012) * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
        cell = cells[HEX_COL[k]]
        add(f"Pan_{HEX_COL[k]}{k}", tn(cell, 0, 3.7, 0.36, 0.66), chamfer(prism(FA, outline, back, front), width=0.07))


# --------------------------------------------------------------------------- the shelf
def shelf(c):
    add, x, top = c.add, SX, SHELF_Z
    z = top - 0.01
    add("Shelf_Plank", tn(BIRCH, 0, 0.8, 0.45, 0.72), box(x - 3.5, x + 3.5, -0.95, 0.0, top - 0.17, top, e=0.03, top=0.025))
    for sx in (-2.45, 2.45):
        add("Shelf_Bracket", tn(CREAM, 0, 0.8, 0.45, 0.85), prism(FX, [(0.0, 0.0), (-0.12, 0.0), (-0.84, top - 0.30), (-0.84, top - 0.17), (0.0, top - 0.17)], x + sx - 0.07, x + sx + 0.07))
    # a plant in a pot
    px = x - 2.85
    add("Shelf_Pot", tn(TERRA, top, top + 0.6, 0.45, 0.8), lathe(UP, px, -0.48, [(0.21, z), (0.30, z + 0.44), (0.335, z + 0.44), (0.335, z + 0.53), (0.25, z + 0.53), (0.0, z + 0.50)], sides=12))
    for k in range(6):
        a = math.radians(60 * k + 15)
        lean = 0.28 if k % 2 else 0.12
        h = (0.95, 0.70, 1.05, 0.78, 0.88, 0.64)[k]
        o = (px + 0.10 * math.cos(a), -0.48 + 0.10 * math.sin(a), z + 0.46)
        tip = (px + (0.10 + lean) * math.cos(a), -0.48 + (0.10 + lean) * math.sin(a), z + 0.46 + h)
        f = Frame(o, (-math.sin(a), math.cos(a), 0.0), up=tuple((np.array(tip) - np.array(o)) / np.linalg.norm(np.array(tip) - np.array(o))))
        add("Shelf_Blade", tn(FOREST, top + 0.4, top + 1.6, 0.40, 0.85), prism(f, [(-0.075, 0.0), (0.075, 0.0), (0.11, h * 0.55), (0.0, h), (-0.11, h * 0.55)], -0.016, 0.016))
    # three products: a bottle, a jar, a carton
    bx = x - 1.98
    add("Shelf_Bottle", tn(CREAM, top, top + 0.9, 0.5, 0.9), lathe(UP, bx, -0.50, [(0.17, z), (0.17, z + 0.50), (0.12, z + 0.62), (0.075, z + 0.66), (0.075, z + 0.72)], sides=12))
    add("Shelf_Cap", tn(CORAL, top, top + 0.9, 0.5, 0.85), lathe(UP, bx, -0.50, [(0.095, z + 0.70), (0.095, z + 0.86), (0.0, z + 0.86)], sides=12))
    jx = x - 1.42
    add("Shelf_Jar", tn(SAGE, top, top + 0.6, 0.45, 0.85), lathe(UP, jx, -0.42, [(0.23, z), (0.25, z + 0.04), (0.25, z + 0.36), (0.22, z + 0.40)], sides=14))
    add("Shelf_Lid", tn(YELLOW, top, top + 0.6, 0.5, 0.85), lathe(UP, jx, -0.42, [(0.265, z + 0.38), (0.265, z + 0.49), (0.0, z + 0.49)], sides=14))
    add("Shelf_Carton", tn(CORAL, top, top + 0.8, 0.45, 0.8), box(x - 1.07, x - 0.75, -0.66, -0.34, z, z + 0.70, e=0.025))
    # the award: a gold star on a stem (the house's star again)
    ax = x + 0.45
    add("Shelf_AwardBase", tn(H.WALNUT, top, top + 0.3, 0.35, 0.8), lathe(UP, ax, -0.48, [(0.30, z), (0.30, z + 0.10), (0.24, z + 0.16), (0.0, z + 0.16)], sides=16))
    gold, gold_l = tn(H.GOLD, top, top + 1.3, 0.35, 0.80), tn(H.GOLD, top, top + 1.3, 0.55, 0.95)
    add("Shelf_Award", gold, lathe(UP, ax, -0.48, [(0.10, z + 0.14), (0.05, z + 0.24), (0.05, z + 0.70)], sides=10))
    add("Shelf_Award", gold_l, chamfer(prism(FA, star(ax, z + 0.86, 0.44), 0.40, 0.56), width=0.03))
    # books and a photo
    books = [(1.90, 0.16, 0.86, CORAL), (2.07, 0.13, 0.76, BLUE), (2.22, 0.18, 0.92, CREAM), (2.41, 0.14, 0.70, YELLOW)]
    for k, (bx0, w, h, cell) in enumerate(books):
        add(f"Shelf_Book{k}", tn(cell, top, top + 1.0, 0.42, 0.78), box(x + bx0, x + bx0 + w, -0.74 + 0.02 * k, -0.10 - 0.012 * k, z + 0.001 * k, z + h, e=0.015))
    f = tilted((x + 3.05, -0.36, z + 0.38), (0.0, -0.97, 0.24))
    add("Shelf_Photo", tn(BIRCH, top, top + 0.9, 0.35, 0.7), prism(f, rect(0, 0, 0.62, 0.80), -0.04, 0.04))
    add("Shelf_PhotoPic", tn(CREAM, top, top + 0.9, 0.55, 0.9), prism(f, rect(0, 0, 0.48, 0.66), 0.0, 0.055))
    add("Shelf_Photo", tn(BIRCH, top, top + 0.9, 0.3, 0.6), prism(FX, [(-0.34, z), (-0.20, z), (-0.27, z + 0.42), (-0.345, z + 0.42)], x + 3.0, x + 3.1))


# --------------------------------------------------------------------------- the wall art
PICS = {"A": (WX - 1.20, 1.75, 2.5, 3.5, BIRCH), "B": (WX + 1.50, 2.70, 2.1, 1.6, CREAM), "C": (WX + 1.50, 0.80, 2.1, 1.6, CORAL)}      # centre x, z, width, height, frame


def art(c):
    add = c.add
    for k, (cx, cz, w, h, cell) in PICS.items():
        add("Art_Frame" + k, tn(cell, cz - h / 2, cz + h / 2, 0.40, 0.78), chamfer(ring(FA, rect(cx, cz, w, h), rect(cx, cz, w - 0.34, h - 0.34), 0.0, 0.14), width=0.025))
        add("Art_Pic" + k, kit.flat(CREAM, 0.8), prism(FA, rect(cx, cz, w - 0.30, h - 0.30), 0.012, 0.07))


# --------------------------------------------------------------------------- the trailing plant
POT = (PX, -1.15)
LEAF = [(0.0, 0.0), (0.085, 0.03), (0.145, 0.13), (0.115, 0.27), (0.0, 0.45), (-0.115, 0.27), (-0.145, 0.13), (-0.085, 0.03)]      # a heart-shaped leaf, pointed


def leaf(c, name, paint, at, normal, turn, size):
    cs, sn = math.cos(turn), math.sin(turn)
    f = tilted(at, normal)
    c.add(name, paint, prism(f, [((a * cs - b * sn) * size, (a * sn + b * cs) * size) for a, b in LEAF], -0.013, 0.013))


def plant(c):
    add, x = c.add, PX
    white = tn(CREAM, 2.4, 4.5, 0.45, 0.85)
    add("Plant_Plate", white, box(x - 0.20, x + 0.20, -0.07, 0.0, 3.62, 4.50, e=0.05))
    add("Plant_Arm", white, v1.rod((x, -0.03, 4.34), (x, -1.26, 4.34), 0.055, sides=8), v1.rod((x, -0.03, 3.74), (x, -0.92, 4.32), 0.045, sides=8),
        lathe(UP, x, POT[1], [(0.085, 4.24), (0.085, 4.42), (0.0, 4.44)], sides=8))
    for k in range(3):                                                # three cords from the hook to the pot's rim
        a = math.radians(90 + 120 * k)
        add("Plant_Cord", tn(KRAFT, 2.9, 4.4, 0.4, 0.8), v1.rod((x, POT[1], 4.30), (x + 0.47 * math.cos(a), POT[1] + 0.47 * math.sin(a), 2.96), 0.022, sides=5))
    add("Plant_Pot", tn(CREAM, 2.4, 3.1, 0.42, 0.86), lathe(UP, x, POT[1], [(0.0, 2.44), (0.30, 2.44), (0.44, 2.54), (0.50, 3.00), (0.455, 3.00), (0.44, 2.93), (0.0, 2.93)], sides=14))
    green, green_l, green_d = tn(FOREST, 0, 3.6, 0.42, 0.74), tn(FOREST, 0, 3.6, 0.62, 0.92), tn(FOREST, 0, 3.6, 0.22, 0.52)
    rng = np.random.default_rng(11)
    for k in range(9):                                                # a mound of leaves in the pot
        a = math.radians(40 * k + 10)
        r = 0.20 + 0.14 * (k % 2)
        at = (x + r * math.cos(a), POT[1] + r * math.sin(a), 2.90 + 0.05 * (k % 3))
        leaf(c, "Plant_Leaf", (green, green_l)[k % 2], at, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.75), rng.uniform(-0.5, 0.5), 1.25)
    lengths = (2.58, 2.1, 1.5, 2.4, 1.15, 1.85, 2.25)
    for v, L in enumerate(lengths):                                   # the vines: over the rim and down
        a0 = math.radians(205 + 47 * v)
        pts = [(x + 0.36 * math.cos(a0), POT[1] + 0.36 * math.sin(a0), 2.97), (x + 0.53 * math.cos(a0), POT[1] + 0.53 * math.sin(a0), 3.0)]
        n = int(L / 0.33)
        for k in range(1, n + 1):
            a = a0 + 0.10 * math.sin(k * 1.3 + v) + 0.05 * (-1) ** k              # the zigzag keeps two lengths of vine from lying in one line
            r = 0.56 + 0.07 * math.sin(k * 0.9 + v * 2.0)
            pts.append((x + r * math.cos(a), POT[1] + r * math.sin(a), 3.0 - L * k / n))
        for p0, p1 in zip(pts, pts[1:]):
            add("Plant_Vine", green_d, v1.rod(p0, p1, 0.02, sides=4))
        for k, q in enumerate(pts[1:]):
            a = math.atan2(q[1] - POT[1], q[0] - x)
            side = 1 if k % 2 else -1
            n_ = (math.cos(a) + 0.25 * side * -math.sin(a), math.sin(a) + 0.25 * side * math.cos(a), 0.30)
            leaf(c, "Plant_Leaf", (green, green_l, green)[(k + v) % 3], q, n_, math.pi + side * 0.75 + rng.uniform(-0.3, 0.3), (1.1 - 0.35 * k / len(pts)) * rng.uniform(0.8, 1.15))


def make():
    c = H.Asset(MOD)
    headphones(c)
    sign(c)
    panels(c)
    shelf(c)
    art(c)
    plant(c)
    return c.done()


# --------------------------------------------------------------------------- paint
def put(p, mask, sel, colour, amount=1.0):
    col = p.colour[mask]
    t = np.asarray(sel, dtype=float)[:, None] * amount
    p.colour[mask] = np.clip(col * (1 - t) + np.array(colour) * t, 0, 1)


def to_path(x, z, path):
    """Each point's distance to a closed line of points."""
    best = np.full(x.shape, 1e9)
    n = len(path)
    for k in range(n):
        (ax, az), (bx, bz) = path[k], path[(k + 1) % n]
        dx, dz = bx - ax, bz - az
        t = np.clip(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1)
        best = np.minimum(best, np.hypot(x - ax - t * dx, z - az - t * dz))
    return best


CREAM_C, CORAL_C, YELLOW_C = np.array([0.98, 0.96, 0.90]), np.array([0.93, 0.42, 0.34]), np.array([0.99, 0.80, 0.30])
BLUE_C, FOREST_C, SAGE_C = np.array([0.20, 0.42, 0.86]), np.array([0.22, 0.52, 0.34]), np.array([0.62, 0.76, 0.62])


def pictures(p):
    front = lambda m: p.N[m][:, 1] < -0.6                               # noqa: E731
    # A: evening over the hills (tall)
    m = H.part(p, "Art_PicA")
    if m.any():
        cx, cz, w, h, _ = PICS["A"]
        u, v = (p.P[m][:, 0] - cx) / (w - 0.3), (p.P[m][:, 2] - cz) / (h - 0.3)      # -0.5..0.5
        col = jp.mix(YELLOW_C, CORAL_C, np.clip((v + 0.05) / 0.55, 0, 1)[:, None])
        col = np.where((np.hypot(u * (w - 0.3), (v - 0.12) * (h - 0.3)) < 0.55)[:, None], CREAM_C, col)
        for k, (base, amp, freq, ph, c_) in enumerate(((-0.08, 0.05, 7.0, 0.4, SAGE_C), (-0.20, 0.06, 5.0, 2.0, FOREST_C), (-0.34, 0.04, 9.0, 1.0, np.array([0.13, 0.33, 0.24])))):
            col = np.where((v < base + amp * np.sin(u * freq + ph))[:, None], c_, col)
        p.colour[m] = np.where(front(m)[:, None], col, p.colour[m])
    # B: shapes
    m = H.part(p, "Art_PicB")
    if m.any():
        cx, cz, w, h, _ = PICS["B"]
        u, v = p.P[m][:, 0] - cx, p.P[m][:, 2] - cz
        col = np.tile(CREAM_C, (len(u), 1))
        col = np.where((np.hypot(u + 0.42, v - 0.10) < 0.38)[:, None], BLUE_C, col)
        col = np.where(((np.hypot(u - 0.30, v + 0.20) < 0.40) & (v > -0.20))[:, None], CORAL_C, col)
        col = np.where(((v > -0.45) & (v < -0.20) & (np.abs(u - 0.30) < 0.40))[:, None], YELLOW_C, col)
        col = np.where(((np.abs(u + 0.42) < (0.02 + (-0.22 - v) * 0.9)) & (v < -0.22) & (v > -0.50))[:, None], FOREST_C, col)
        p.colour[m] = np.where(front(m)[:, None], col, p.colour[m])
    # C: a leaf
    m = H.part(p, "Art_PicC")
    if m.any():
        cx, cz, w, h, _ = PICS["C"]
        u, v = p.P[m][:, 0] - cx, p.P[m][:, 2] - cz
        col = np.tile(np.array([0.99, 0.90, 0.72]), (len(u), 1))
        a = math.radians(-28)
        s, t = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
        blade = (np.abs(t) < 0.34 * np.sqrt(np.clip(1 - (s / 0.74) ** 2, 0, 1)))
        veins = (np.abs(t) < 0.014) | ((np.modf((s + np.abs(t) * 0.8) / 0.19 + 10)[0] < 0.14) & (np.abs(t) > 0.03))
        col = np.where(blade[:, None], FOREST_C, col)
        col = np.where((blade & veins)[:, None], SAGE_C, col)
        col = np.where(((np.abs(t) < 0.016) & (s < -0.70) & (s > -0.98))[:, None], FOREST_C, col)
        p.colour[m] = np.where(front(m)[:, None], col, p.colour[m])


def paint(p, c):
    part = lambda *names: H.part(p, *names)                           # noqa: E731
    X, Y, Z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    # ---- the sign: the tube's light on the board
    board = part("Sign_Board")
    glow = None
    if board.any():
        P = p.P[board]
        d = np.minimum(to_path(P[:, 0], P[:, 2], BUBBLE), to_path(P[:, 0], P[:, 2], HEART))
        facing = p.N[board][:, 1] < -0.6
        halo = np.exp(-(d / 0.20) ** 1.4) * facing
        p.vary(board, 0.03, 1.0, seed=3)
        glow = (board, halo)
    # ---- the panels: felt
    felt = part("Pan_*")
    p.vary(felt, 0.035, 0.5, seed=5)
    if felt.any():
        n = jp.noise(p.P[felt] * 1.0, 0.035, 9) - 0.5
        p.colour[felt] = np.clip(p.colour[felt] * (1.0 + 0.07 * n[:, None]), 0, 1)
    # ---- the shelf
    H.wood(p, part("Shelf_Plank"), axis=0, seed=4, lines=1.5, strength=0.34)
    H.wood(p, part("Shelf_Photo"), axis=2, seed=2, lines=1.6, strength=0.25)
    for name, zc, hh, col in (("Shelf_Bottle", SHELF_Z + 0.26, 0.13, CORAL_C), ("Shelf_Jar", SHELF_Z + 0.20, 0.09, CREAM_C)):
        m = part(name)
        put(p, m, (np.abs(p.P[m][:, 2] - zc) < hh) & (p.N[m][:, 1] < 0.1), col)
        put(p, m, (np.abs(p.P[m][:, 2] - zc) < hh * 0.35) & (p.N[m][:, 1] < -0.55), np.array([0.99, 0.80, 0.30]) if name == "Shelf_Bottle" else SAGE_C * 0.8)
    m = part("Shelf_Carton")
    put(p, m, (p.N[m][:, 1] < -0.6) & (np.hypot(p.P[m][:, 0] - (SX - 0.91), p.P[m][:, 2] - (SHELF_Z + 0.42)) < 0.10), CREAM_C)
    put(p, m, (p.P[m][:, 2] > SHELF_Z + 0.58) & (np.abs(p.N[m][:, 2]) < 0.5), CREAM_C)
    for k in range(4):                                                # the books: a band on each spine, pages on top
        m = part(f"Shelf_Book{k}")
        if m.any():
            put(p, m, (p.N[m][:, 1] < -0.6) & (np.abs(np.modf((p.P[m][:, 2] - SHELF_Z) / 0.26)[0] - 0.75) < 0.12), (CREAM_C, YELLOW_C, CORAL_C, BLUE_C)[k], 0.9)
            put(p, m, p.N[m][:, 2] > 0.6, (0.95, 0.94, 0.90), 0.85)
    m = part("Shelf_PhotoPic")
    if m.any():                                                       # the photo: a sun over water
        P = p.P[m]
        u, v = P[:, 0] - (SX + 3.05), P[:, 2] - (SHELF_Z + 0.41)
        col = jp.mix(np.array([0.55, 0.78, 0.95]), np.array([0.99, 0.86, 0.62]), np.clip((0.2 - v) / 0.4, 0, 1)[:, None])
        col = np.where((np.hypot(u, v - 0.02) < 0.11)[:, None], np.array([1.0, 0.95, 0.78]), col)
        col = np.where((v < -0.10)[:, None], BLUE_C * 0.9 + 0.08, col)
        p.colour[m] = np.where((p.N[m][:, 1] < -0.5)[:, None], col, p.colour[m])
    pot = part("Shelf_Pot")
    put(p, pot, (p.P[pot][:, 2] > SHELF_Z + 0.50) & (p.N[pot][:, 2] > 0.5), (0.25, 0.17, 0.12))
    # ---- the pictures
    H.wood(p, part("Art_FrameA"), axis=2, seed=7, lines=1.5, strength=0.30)
    pictures(p)
    # ---- the plant: a band on the pot, soil, lighter leaf tips
    pp = part("Plant_Pot")
    put(p, pp, (np.abs(p.P[pp][:, 2] - 2.80) < 0.07) & (p.N[pp][:, 2] < 0.5), CORAL_C)
    put(p, pp, (np.abs(p.P[pp][:, 2] - 2.67) < 0.022) & (p.N[pp][:, 2] < 0.5), YELLOW_C)
    put(p, pp, (p.P[pp][:, 2] > 2.90) & (p.N[pp][:, 2] > 0.5) & (np.hypot(p.P[pp][:, 0] - PX, p.P[pp][:, 1] - POT[1]) < 0.45), (0.25, 0.17, 0.12))
    p.vary(part("Plant_Leaf", "Shelf_Blade"), 0.05, 0.25, seed=6)
    # ---- the headphones: a seam round each cup
    cup = part("HeadCup")
    if cup.any():
        r = np.hypot(p.P[cup][:, 1] + 0.61, p.P[cup][:, 2] - 0.62)
        put(p, cup, (np.abs(p.P[cup][:, 0] - HX) > 0.955) & (r < 0.19), CREAM_C, 0.9)
        put(p, cup, (np.abs(p.P[cup][:, 0] - HX) > 0.955) & (r < 0.09), CORAL_C, 0.9)
    cu = part("HeadCushion")
    if cu.any():                                                      # the hollow of each ear cushion
        r = np.hypot(p.P[cu][:, 1] + 0.61, p.P[cu][:, 2] - 0.62)
        put(p, cu, (np.abs(p.N[cu][:, 0]) > 0.7) & (r < 0.27), (0.30, 0.31, 0.36), 0.8)
    H.wood(p, part("HeadPeg"), axis=1, seed=3, lines=1.6, strength=0.3)
    H.jobs(p, c, "colour")
    lit = H.lit(p)
    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.colour[lit] = p.base[lit]
    if glow is not None:                                              # after the shading: light is not shaded
        m, halo = glow
        col = p.colour[m]
        hot = np.array([1.0, 0.42, 0.56])
        p.colour[m] = np.clip(col + (hot * 0.85)[None, :] * halo[:, None], 0, 1)
    H.jobs(p, c, "lit")


# for judging each module alone: {label: (source parts, finished meshes)}
LOOKS = {"head": (["Head*"], [""]), "sign": (["Sign_*", "NeonA*"], ["LedSign", "NeonGlowA"]), "panels": (["Pan_*"], ["Panels"]),
         "shelf": (["Shelf_*"], ["Shelf"]), "art": (["Art_*"], ["WallArt"]), "plant": (["Plant_*"], ["Plant"])}
