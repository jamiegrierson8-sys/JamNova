"""Recording-room furnishings, the wall pieces (C77): one SET of painted modules sharing a texture.

What hangs on the walls of a young creator's first proper room, in the house's colours. Every piece
is drawn on the wall plane y = 0 and stands out to -Y; its origin is the middle of its bottom edge
on the wall (the curtains': the middle of the window opening's bottom edge). z is up; studs.

    (main mesh)  x = 0    a coat hook with a headset hanging on it, 1.2 wide, 1.45 tall
    Foam         x = 8    six acoustic foam tiles, 6.0 x 4.0, ridged, charcoal with coral, mustard and teal
    Shelf        x = 20   a wall shelf 6.0 wide and 1.05 deep: a plant, a speaker, a robot, two awards, a blob
    Posters      x = 32   three framed posters, 6.3 wide and 3.2 tall together
    Board        x = 44   a whiteboard with a week's plan, 4.6 x 3.0, a pen tray under it
    Clock        x = 54   a wall clock, 1.9 across
    Bunting      x = 66   a string of nine fabric flags, 10.2 long, 2.1 tall
    Curtains     x = 82   a pair of curtains drawn open on a rod 10.6 long, for a window opening 8 x 6
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "furnishings", "room-recording-wall-v1", "ROOMB", 7.6
CREAM, WHITE, HONEY, TEAL, CORAL, MUSTARD, LEAF, CHAR, GOLDY, SILVER = (H.X[i] for i in range(10))
HX, FMX, SX, PX, BX, CX, UX, KX = 0.0, 8.0, 20.0, 32.0, 44.0, 54.0, 66.0, 82.0
ZS = 0.73                                                    # the shelf's top
MOVING = {"Foam": dict(parts=["Foam_*"], place=(FMX, 0.0, 0.0)),
          "Shelf": dict(parts=["Shelf_*"], place=(SX, 0.0, 0.0)),
          "Posters": dict(parts=["Post_*"], place=(PX, 0.0, 0.0)),
          "Board": dict(parts=["Board_*"], place=(BX, 0.0, 0.0)),
          "Clock": dict(parts=["Clock_*"], place=(CX, 0.0, 0.0)),
          "Bunting": dict(parts=["Bunt_*"], place=(UX, 0.0, 0.0)),
          "Curtains": dict(parts=["Curt_*"], place=(KX, 0.0, 0.0))}
WEIGHTS = {"*_Back": 0.08, "Post_Art*": 1.7, "Board_Face": 1.5, "Clock_Body": 1.4, "Curt_Panel": 0.42, "Foam_Tile*": 0.75, "Shelf_Board": 0.8, "Shelf_Speaker": 1.3,
           "Shelf_Robot*": 1.5, "Shelf_Award*": 1.6, "Shelf_Blob": 1.5, "Bunt_Flag*": 0.9, "Cup": 1.4, "Plate": 1.2}
INFO = dict(name="Recording-room furnishings: wall pieces", category="furnishings",
            modules="Every origin is on the wall plane at the middle of the piece's bottom edge; hang heights are of that origin above the floor. "
                    "Foam: 6.0 x 4.0, 0.42 deep; hang at 4.5 (beside or behind the desk, on the side walls). "
                    "Shelf: 6.0 wide, 1.05 deep, its things reach 2.0; hang at 6.0. "
                    "Posters: 6.3 wide, 3.2 tall; hang at 5.5. "
                    "Board: 4.6 x 3.0, the pen tray 0.36 deep; hang at 4.0. "
                    "Clock: 1.9 across; hang at 9.5. "
                    "Bunting: 10.2 long, the pins at 2.0 above the origin, the lowest flag's tip at the origin; hang at 10.5. "
                    "Curtains: for the house's window opening (8 wide, 6 high, sill 4.0 above the floor): origin at the middle of the opening's bottom edge "
                    "on the inside wall face; rod 10.6 long at 6.75 above the sill and 0.55 from the wall; each curtain covers 0.65 of the opening's width "
                    "and hangs to 0.6 below the sill. "
                    "Hook (the main mesh): 1.2 wide, 1.45 tall, 0.7 deep; hang at 4.5 by the door.",
            notes="A set: every module is its own mesh sharing one texture. The awards are invented: a gold star on a column and a silver frame with a star; "
                  "no real platform's mark. The posters are original designs: a sun over hills, three arches, a ringed planet.")
VIEWS = [("front left", (-0.55, -1.0, 0.45)), ("front right", (0.55, -1.0, 0.45)), ("above", (0.2, -0.45, 1.3))]
POSTERS = ((-2.25, 0.45, 1.7, 2.3, 1), (0.0, 0.0, 2.3, 3.2, 0), (2.25, 0.35, 1.7, 2.3, 2))       # (centre x, bottom z, width, height, which picture)
FW = 0.13                                                    # a poster frame's width
NOTES = ((0, 1.50, 0), (1, 1.62, 1), (1, 0.92, 2), (2, 1.30, 0), (3, 1.58, 2), (4, 1.42, 1), (4, 0.76, 0), (5, 1.56, 3), (6, 1.20, 1))    # (column, bottom z, colour)
FOAM = ((CHAR, CORAL, CHAR), (MUSTARD, CHAR, TEAL))          # rows from the bottom


def tn(cell, z0, z1, a, b):
    return kit.tone(cell, z0, z1, a, b, 0.10)


def rot(pts, cx, cy, deg):
    a = math.radians(deg)
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in pts]


def star(cx, cy, r, inner=0.45):
    out = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        q = r if k % 2 == 0 else r * inner
        out.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return out


def sag(x):
    """The bunting's string: pinned at 2.0, hanging 0.9 lower in the middle."""
    return 2.0 - 0.9 * (1.0 - ((x - UX) / 5.0) ** 2)


# --------------------------------------------------------------------------- the coat hook and headset (the main mesh)
def hook(c):
    add, x = c.add, HX
    add("Plate", tn(HONEY, 0.9, 1.5, 0.42, 0.72), chamfer(prism(FA, kit.rrect(x, 1.20, 1.0, 0.5, 0.12, 3), 0.0, 0.10), width=0.025))
    add("Peg", tn(HONEY, 0.9, 1.5, 0.52, 0.80), lathe(FA, x, 1.20, [(0.07, 0.09), (0.06, 0.50), (0.11, 0.53), (0.11, 0.60), (0.0, 0.63)], sides=10))
    R, cz, y = 0.52, 0.80, -0.36
    arc = [(x + R, y, 0.50)] + [(x + R * math.cos(t), y, cz + R * math.sin(t)) for t in np.linspace(0, math.pi, 13)] + [(x - R, y, 0.50)]
    add("Band", tn(CHAR, 0.3, 1.4, 0.35, 0.70), kit.pipe(arc, 0.065, sides=8))
    add("BandPad", tn(CREAM, 1.1, 1.4, 0.50, 0.80), kit.pipe([(x + (R - 0.05) * math.cos(t), y, cz + (R - 0.05) * math.sin(t)) for t in np.linspace(0.6, math.pi - 0.6, 9)], 0.075, sides=8))
    for s in (-1, 1):
        fr = Frame((x + s * R, y, 0.35), (-s, 0.0, 0.0), up=(0, 0, 1))
        add("Cup", tn(CORAL, 0.0, 0.7, 0.42, 0.80), lathe(fr, 0, 0, [(0.0, -0.12), (0.28, -0.12), (0.34, -0.05), (0.34, 0.06), (0.0, 0.06)], sides=14))
        add("CupPad", tn(CREAM, 0.0, 0.7, 0.45, 0.82), lathe(fr, 0, 0, [(0.0, 0.05), (0.31, 0.05), (0.31, 0.13), (0.24, 0.17), (0.12, 0.17), (0.10, 0.11), (0.0, 0.11)], sides=14))


# --------------------------------------------------------------------------- acoustic foam
def foam(c):
    add, x = c.add, FMX
    add("Foam_Back", tn(CHAR, 0, 4, 0.20, 0.35), box(x - 3.0, x + 3.0, -0.03, 0.0, 0.0, 4.0, e=0.0))
    n, size = 4, 1.94
    w = size / n
    for j in range(2):
        for i in range(3):
            cell = FOAM[j][i]
            x0, z0 = x - 3.0 + 2.0 * i + 0.03, 2.0 * j + 0.03
            paint = tn(cell, 0, 4, 0.36, 0.66) if cell != CHAR else tn(cell, 0, 4, 0.42, 0.72)
            if (i + j) % 2 == 0:                                         # ridges running up
                pts = [(x0, -0.03), (x0, -0.10)]
                for k in range(n):
                    pts += [(x0 + (k + 0.5) * w, -0.42), (x0 + (k + 1) * w, -0.10)]
                pts.append((x0 + size, -0.03))
                add(f"Foam_Tile{j}{i}", paint, prism(UP, pts, z0, z0 + size))
            else:                                                        # ridges running across
                pts = [(-0.03, z0), (-0.10, z0)]
                for k in range(n):
                    pts += [(-0.42, z0 + (k + 0.5) * w), (-0.10, z0 + (k + 1) * w)]
                pts.append((-0.03, z0 + size))
                add(f"Foam_Tile{j}{i}", paint, prism(FX, pts, x0, x0 + size))


# --------------------------------------------------------------------------- the shelf and what stands on it
def shelf(c):
    add, x = c.add, SX
    oak = tn(HONEY, 0, 0.8, 0.45, 0.75)
    add("Shelf_Board", oak, box(x - 3.0, x + 3.0, -1.05, 0.0, 0.55, ZS, e=0.03))
    for bx in (-2.1, 2.1):
        add("Shelf_Bracket", tn(WHITE, 0, 0.6, 0.50, 0.85), prism(FX, [(0.0, 0.0), (0.0, 0.55), (-0.90, 0.55), (-0.90, 0.45), (-0.12, 0.0)], x + bx - 0.07, x + bx + 0.07))
    z = ZS - 0.01
    # a trailing plant
    px, py = x - 2.5, -0.55
    add("Shelf_Pot", tn(CREAM, z, z + 0.6, 0.50, 0.86), lathe(UP, px, py, [(0.0, z), (0.24, z), (0.32, z + 0.50), (0.27, z + 0.50), (0.26, z + 0.44), (0.0, z + 0.44)], sides=12))
    bush = [(0.0, z + 0.40)] + [(0.40 * math.sin(t), z + 0.70 - 0.30 * math.cos(t)) for t in np.linspace(0.5, math.pi - 0.25, 7)] + [(0.0, z + 1.0)]
    add("Shelf_Bush", tn(LEAF, z + 0.3, z + 1.1, 0.35, 0.82), lathe(UP, px, py, bush, sides=12, soft=True))
    leaf = [(0.0, 0.15), (0.13, 0.05), (0.10, -0.09), (0.0, -0.19), (-0.10, -0.09), (-0.13, 0.05)]
    for k, (dx, low) in enumerate(((-0.22, 0.12), (0.20, 0.34))):
        yv = 1.10 + 0.07 * k
        pts = [(px + dx * 0.5, py - 0.1, z + 0.62), (px + dx, -0.98, z + 0.60), (px + dx, -yv, z + 0.30), (px + dx, -yv, low)]
        add("Shelf_Vine", tn(LEAF, 0, 1.5, 0.25, 0.60), kit.pipe(kit.fillet(pts, 0.12, 3), 0.03, sides=6))
        for i in range(2):
            lz = z + 0.02 - i * 0.36 - 0.1 * k
            lx = px + dx + (0.11 if (i + k) % 2 else -0.11)
            add("Shelf_VineLeaf", tn(LEAF, 0, 1.5, 0.45, 0.92), prism(FA, rot([(lx + a, lz + b) for a, b in leaf], lx, lz, 35 if (i + k) % 2 else -35),
                                                                     yv - 0.032 + 0.018 * ((i + k) % 2), yv + 0.012 + 0.018 * ((i + k) % 2)))
    # a small speaker
    add("Shelf_Speaker", tn(CHAR, z, z + 1.1, 0.34, 0.66), chamfer(box(x - 1.95, x - 1.17, -0.86, -0.14, z, z + 1.10, e=0.0), width=0.05))
    # a robot of blocks
    rx, ry = x - 0.55, -0.55
    add("Shelf_RobotLegs", tn(CHAR, z, z + 0.3, 0.40, 0.70), box(rx - 0.19, rx - 0.05, ry - 0.10, ry + 0.10, z, z + 0.16, e=0.0), box(rx + 0.05, rx + 0.19, ry - 0.10, ry + 0.10, z, z + 0.16, e=0.0))
    add("Shelf_RobotBody", tn(CREAM, z, z + 0.7, 0.48, 0.84), chamfer(box(rx - 0.23, rx + 0.23, ry - 0.16, ry + 0.16, z + 0.15, z + 0.58, e=0.0), width=0.04))
    add("Shelf_RobotArms", tn(CORAL, z, z + 0.7, 0.45, 0.80), box(rx - 0.33, rx - 0.22, ry - 0.07, ry + 0.07, z + 0.24, z + 0.54, e=0.0), box(rx + 0.22, rx + 0.33, ry - 0.07, ry + 0.07, z + 0.24, z + 0.54, e=0.0))
    add("Shelf_RobotHead", tn(TEAL, z + 0.5, z + 1.0, 0.45, 0.82), chamfer(box(rx - 0.27, rx + 0.27, ry - 0.19, ry + 0.19, z + 0.57, z + 0.95, e=0.0), width=0.05))
    add("Shelf_RobotAerial", tn(CORAL, z + 0.9, z + 1.2, 0.50, 0.90), lathe(UP, rx, ry, [(0.025, z + 0.94), (0.025, z + 1.06), (0.065, z + 1.09), (0.065, z + 1.15), (0.0, z + 1.19)], sides=8))
    # two awards: a gold star on a column; a silver frame with a star
    ax, ay = x + 0.42, -0.55
    add("Shelf_AwardBase", tn(CHAR, z, z + 0.3, 0.30, 0.62), box(ax - 0.27, ax + 0.27, ay - 0.20, ay + 0.20, z, z + 0.16, e=0.03), box(x + 1.42 - 0.44, x + 1.42 + 0.44, ay - 0.17, ay + 0.17, z, z + 0.14, e=0.03))
    add("Shelf_AwardGold", tn(GOLDY, z, z + 1.3, 0.35, 0.90), lathe(UP, ax, ay, [(0.14, z + 0.15), (0.06, z + 0.26), (0.05, z + 0.62), (0.11, z + 0.70), (0.0, z + 0.76)], sides=10),
        chamfer(prism(FA, star(ax, z + 0.88, 0.37), -ay - 0.065, -ay + 0.065), width=0.02))
    sx = x + 1.42
    add("Shelf_AwardSilver", tn(SILVER, z, z + 1.0, 0.40, 0.92), chamfer(prism(FA, kit.rrect(sx, z + 0.53, 0.78, 0.80, 0.14, 3), -ay - 0.05, -ay + 0.05), width=0.02))
    add("Shelf_AwardStar", tn(GOLDY, z, z + 1.0, 0.45, 0.92), prism(FA, star(sx, z + 0.55, 0.20), -ay + 0.045, -ay + 0.085))
    # a blob with two ears
    gx, gy = x + 2.45, -0.55
    blob = [(0.0, z)] + [(0.30 * math.sin(t), z + 0.27 - 0.28 * math.cos(t)) for t in np.linspace(0.45, math.pi - 0.15, 8)] + [(0.0, z + 0.56)]
    add("Shelf_Blob", tn(MUSTARD, z, z + 0.8, 0.45, 0.86), lathe(UP, gx, gy, blob, sides=12, soft=True))
    for s in (-1, 1):
        add("Shelf_BlobEar", tn(MUSTARD, z, z + 0.8, 0.40, 0.80), lathe(UP, gx + s * 0.15, gy, [(0.075, z + 0.44), (0.06, z + 0.62), (0.0, z + 0.74)], sides=8))


# --------------------------------------------------------------------------- three posters
def posters(c):
    add, x = c.add, PX
    for cx, z0, w, h, k in POSTERS:
        cx, zc = x + cx, z0 + h / 2
        cell, a, b = ((HONEY, 0.42, 0.72), (CHAR, 0.32, 0.62), (CHAR, 0.32, 0.62))[k]
        add(f"Post_Frame{k}", tn(cell, z0, z0 + h, a, b), ring(FA, rect(cx, zc, w, h), rect(cx, zc, w - 2 * FW, h - 2 * FW), 0.0, 0.13))
        add(f"Post_Art{k}", tn(CREAM, z0, z0 + h, 0.70, 0.80), box(cx - w / 2 + FW, cx + w / 2 - FW, -0.07, -0.03, z0 + FW, z0 + h - FW, e=0.0))
        add(f"Post_B{k}_Back", tn(CHAR, z0, z0 + h, 0.30, 0.40), box(cx - w / 2 + FW, cx + w / 2 - FW, -0.03, 0.0, z0 + FW, z0 + h - FW, e=0.0))


# --------------------------------------------------------------------------- the whiteboard
def board(c):
    add, x = c.add, BX
    fw = 0.14
    add("Board_Frame", tn(HONEY, 0, 3, 0.42, 0.72), ring(FA, rect(x, 1.5, 4.6, 3.0), rect(x, 1.5, 4.6 - 2 * fw, 3.0 - 2 * fw), 0.0, 0.12))
    add("Board_Face", tn(WHITE, 0, 3, 0.74, 0.86), box(x - 2.3 + fw, x + 2.3 - fw, -0.06, -0.03, fw, 3.0 - fw, e=0.0))
    add("Board_Face_Back", tn(CHAR, 0, 3, 0.30, 0.40), box(x - 2.3 + fw, x + 2.3 - fw, -0.03, 0.0, fw, 3.0 - fw, e=0.0))
    add("Board_Tray", tn(HONEY, 0, 0.3, 0.50, 0.78), box(x - 1.5, x + 1.5, -0.36, -0.11, 0.02, 0.10, e=0.02))
    for i, (cell, x0) in enumerate(((CORAL, -1.25), (TEAL, -0.55), (CHAR, 0.15))):
        add(f"Board_Pen{i}", tn(cell, 0, 0.3, 0.45, 0.85), v1.rod((x + x0, -0.24 - 0.02 * i, 0.145), (x + x0 + 0.58, -0.24 - 0.02 * i, 0.145), 0.05, sides=8))
    add("Board_Wiper", tn(CHAR, 0, 0.4, 0.40, 0.75), chamfer(box(x + 0.92, x + 1.36, -0.33, -0.15, 0.09, 0.27, e=0.0), width=0.03))
    c.magnets = []
    for col, z0, k in NOTES[::2]:
        mx, mz = x - 2.0 + (col + 0.5) * 4.0 / 7 + (0.03 if col % 2 else -0.03), z0 + 0.40
        add("Board_Magnet", tn((CORAL, TEAL, MUSTARD, CORAL)[k], 0, 3, 0.50, 0.90), lathe(FA, mx, mz, [(0.075, 0.055), (0.075, 0.10), (0.05, 0.12), (0.0, 0.12)], sides=10))


# --------------------------------------------------------------------------- the clock
def clock(c):
    add, x, zc = c.add, CX, 0.95
    add("Clock_Body", tn(HONEY, 0, 1.9, 0.42, 0.74), lathe(FA, x, zc, [(0.95, 0.0), (0.95, 0.10), (0.90, 0.17), (0.80, 0.17), (0.78, 0.09), (0.0, 0.09)], sides=24))
    dark = tn(CHAR, 0, 1.9, 0.25, 0.55)
    add("Clock_Hour", dark, prism(FA, rot(kit.rrect(x, zc + 0.17, 0.085, 0.50, 0.03, 2), x, zc, 58), 0.08, 0.108))
    add("Clock_Minute", dark, prism(FA, rot(kit.rrect(x, zc + 0.26, 0.065, 0.72, 0.025, 2), x, zc, -62), 0.08, 0.124))
    add("Clock_Second", tn(CORAL, 0, 1.9, 0.50, 0.85), prism(FA, rot(rect(x, zc + 0.20, 0.028, 0.86), x, zc, 172), 0.08, 0.140))
    add("Clock_Cap", tn(CORAL, 0, 1.9, 0.50, 0.90), lathe(FA, x, zc, [(0.065, 0.08), (0.065, 0.150), (0.0, 0.165)], sides=10))


# --------------------------------------------------------------------------- the bunting
def bunting(c):
    add, x = c.add, UX
    xs = np.linspace(x - 5.0, x + 5.0, 25)
    add("Bunt_String", tn(CREAM, 0, 2.1, 0.45, 0.70), kit.pipe([(a, -0.07, sag(a)) for a in xs], 0.03, sides=6))
    for s in (-1, 1):
        add("Bunt_Pin", tn(CORAL, 1.8, 2.2, 0.50, 0.88), lathe(FA, x + s * 5.0, 2.0, [(0.10, 0.0), (0.10, 0.07), (0.055, 0.125), (0.0, 0.13)], sides=10))
    cells = (CORAL, MUSTARD, TEAL, CREAM)
    for k in range(9):
        xc = x + (k - 4) * 1.05
        tri = [(xc - 0.43, sag(xc - 0.43)), (xc + 0.43, sag(xc + 0.43)), (xc, sag(xc) - 1.10)]      # the top edge lies inside the string
        cell = cells[k % 4]
        add(f"Bunt_Flag{k % 4}", tn(cell, 0, 2.1, 0.45, 0.80), prism(FA, tri, 0.05, 0.09))


# --------------------------------------------------------------------------- the curtains
def curtains(c):
    add, x = c.add, KX
    yr, zr = -0.55, 6.75
    add("Curt_Rod", tn(HONEY, 6.5, 7.0, 0.42, 0.75), v1.rod((x - 5.25, yr, zr), (x + 5.25, yr, zr), 0.07, sides=8))
    for s in (-1, 1):
        ball = [(0.0, 0.0)] + [(0.15 * math.sin(t), 0.15 - 0.15 * math.cos(t)) for t in np.linspace(0.5, math.pi - 0.3, 6)] + [(0.0, 0.30)]
        add("Curt_Finial", tn(CORAL, 6.5, 7.0, 0.48, 0.88), lathe(Frame((x + s * 5.22, yr, zr), (s, 0.0, 0.0), up=(0, 0, 1)), 0, 0, ball, sides=10, soft=True))
        add("Curt_Bracket", tn(HONEY, 6.5, 7.0, 0.36, 0.62), v1.rod((x + s * 5.12, -0.02, zr), (x + s * 5.12, yr - 0.01, zr), 0.05, sides=8),
            lathe(FA, x + s * 5.12, zr, [(0.16, 0.0), (0.16, 0.05), (0.0, 0.05)], sides=10))
        x0, x1 = (x + s * 3.35, x + s * 5.02)
        a, b = min(x0, x1), max(x0, x1)
        us = np.linspace(a, b, 33)
        wave = [yr + 0.11 * math.sin(2 * math.pi * (u - a) / ((b - a) / 4.0)) for u in us]
        pts = [(u, w - 0.035) for u, w in zip(us, wave)] + [(u, w + 0.035) for u, w in zip(us[::-1], wave[::-1])]
        add("Curt_Panel", tn(MUSTARD, -0.6, 6.7, 0.44, 0.72), prism(UP, pts, -0.60, 6.70))


def make():
    c = H.Asset(MOD)
    hook(c)
    foam(c)
    shelf(c)
    posters(c)
    board(c)
    clock(c)
    bunting(c)
    curtains(c)
    return c.done()


# --------------------------------------------------------------------------- paint
TEALC, CORALC, MUSTC, CREAMC = np.array([0.16, 0.50, 0.53]), np.array([0.87, 0.36, 0.28]), np.array([0.92, 0.70, 0.24]), np.array([0.96, 0.92, 0.82])
DEEP, INK = np.array([0.07, 0.25, 0.29]), np.array([0.16, 0.16, 0.19])


def art_sun(u, v):
    """A sun going down behind teal hills (u, v in studs from the picture's middle; 2.04 x 2.94)."""
    col = jp.mix(np.array([0.99, 0.80, 0.56]), np.array([0.98, 0.93, 0.80]), np.clip((v + 0.3) / 1.6, 0, 1)[:, None])
    sun = np.hypot(u, v - 0.30) < 0.62
    stripe = ((v - 0.30) < -0.05) & (((v - 0.30) * -1.0) % 0.20 < 0.065)
    col[sun & ~stripe] = CORALC
    col[sun & ~stripe & (np.hypot(u, v - 0.30) < 0.40)] = np.array([0.95, 0.52, 0.30])
    col[v < -0.45 + 0.22 * np.sin(u * 2.4 + 1.0)] = np.array([0.28, 0.63, 0.62])
    col[v < -0.80 + 0.18 * np.sin(u * 3.1 + 3.6)] = TEALC
    col[v < -1.12 + 0.10 * np.sin(u * 4.0 + 0.5)] = DEEP
    for bx, bz in ((-0.62, 1.05), (-0.36, 0.92), (0.58, 1.12)):
        bird = (np.abs(v - bz - 0.35 * np.abs(u - bx)) < 0.022) & (np.abs(u - bx) < 0.12)
        col[bird] = DEEP
    return col


def art_arches(u, v):
    """Three arches, one inside the other (1.44 x 2.04)."""
    col = np.tile(CREAMC, (len(u), 1))
    r = np.where(v > -0.25, np.hypot(u, v + 0.25), np.abs(u))
    inside = v > -0.80
    for r0, r1, colour in ((0.46, 0.60, TEALC), (0.27, 0.41, MUSTC), (0.08, 0.22, CORALC)):
        col[inside & (r > r0) & (r < r1)] = colour
    col[np.hypot(u - 0.42, v - 0.72) < 0.13] = CORALC
    for k in range(5):
        col[np.hypot(u + 0.5 - 0.25 * k, v + 0.92) < 0.035] = TEALC
    return col


def art_planet(u, v):
    """A ringed planet in a deep teal sky (1.44 x 2.04)."""
    col = np.tile(DEEP, (len(u), 1))
    for sx, sz, r in ((-0.52, 0.80, 0.035), (0.45, 0.62, 0.028), (0.55, -0.55, 0.035), (-0.40, -0.72, 0.028), (0.10, 0.88, 0.022), (-0.58, -0.10, 0.022), (0.30, -0.86, 0.025)):
        col[np.hypot(u - sx, v - sz) < r] = CREAMC
    a = math.radians(-20)
    p, q = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
    e = (p / 0.66) ** 2 + (q / 0.17) ** 2
    planet = np.hypot(u, v) < 0.40
    ringm = (e > 0.62) & (e < 1.0)
    col[ringm & (q > 0)] = CREAMC                                          # the far half of the ring, behind the planet
    col[planet] = MUSTC
    col[planet & (np.abs(q + 0.12) < 0.05)] = CORALC
    col[planet & (np.abs(q - 0.14) < 0.035)] = np.array([0.97, 0.84, 0.50])
    col[ringm & (q <= 0)] = CREAMC
    return col


def paint(p, c):
    part = lambda *names: H.part(p, *names)                               # noqa: E731
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, front = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)
    H.wood(p, part("Plate", "Shelf_Board", "Post_Frame0", "Board_Frame", "Board_Tray", "Curt_Rod", "Clock_Body"), axis=0, seed=6, lines=1.8, strength=0.38)
    p.fill(part("*_Back"), (0.22, 0.21, 0.22))
    p.vary(part("Foam_Tile*"), 0.045, 0.06, seed=4)
    p.vary(part("Cup", "CupPad", "BandPad", "Shelf_Bush", "Shelf_Blob"), 0.03, 0.06, seed=2)
    # the posters
    for cx, z0, w, h, k in POSTERS:
        m = part(f"Post_Art{k}") & front
        if m.any():
            u, v = x[m] - (PX + cx), z[m] - (z0 + h / 2)
            p.colour[m] = np.clip((art_sun, art_arches, art_planet)[k](u, v), 0, 1)
    # the whiteboard: a week in seven columns, a title, notes held by magnets
    face = part("Board_Face") & front
    if face.any():
        u, v = x[face] - BX, z[face]
        col = np.tile(np.array([0.97, 0.97, 0.95]), (len(u), 1))
        grey = np.array([0.74, 0.76, 0.78])
        cw = 4.0 / 7
        k = np.floor((u + 2.0) / cw)
        fu = (u + 2.0) - k * cw
        grid = (np.abs(u) < 2.0) & (v > 0.34) & (v < 2.34)
        col[grid & ((fu < 0.012) | (fu > cw - 0.012)) | ((np.abs(u) < 2.0) & (np.abs(v - 2.05) < 0.012))] = grey
        head = grid & (v > 2.12) & (v < 2.26) & (fu > 0.12) & (fu < cw - 0.12)
        col[head & (k < 5)] = TEALC
        col[head & (k >= 5)] = CORALC
        col[(u > -2.0) & (u < -0.85) & (v > 2.50) & (v < 2.72)] = CORALC
        for u0, u1, vz in ((-0.65, 0.55, 2.66), (-0.65, 0.15, 2.55)):
            col[(u > u0) & (u < u1) & (np.abs(v - vz) < 0.022)] = INK
        tick = (np.abs((v - 2.52) - np.abs(u - 1.78) * 1.0) < 0.03) & (u > 1.68) & (u < 2.0) & (v < 2.78)
        col[tick] = np.array([0.35, 0.62, 0.36])
        tints = (np.array([0.99, 0.86, 0.42]), np.array([0.98, 0.66, 0.58]), np.array([0.62, 0.86, 0.84]), np.array([0.80, 0.90, 0.62]))
        for cl, z0, t in NOTES:
            cu = -2.0 + (cl + 0.5) * cw + (0.03 if cl % 2 else -0.03)
            note = (np.abs(u - cu) < 0.215) & (v > z0) & (v < z0 + 0.46)
            col[note] = tints[t]
            col[note & (v < z0 + 0.035)] = tints[t] * 0.86
            for i, frac in enumerate((0.30, 0.22, 0.27)):
                col[(np.abs(u - cu + 0.03 * i) < frac * 0.5) & (np.abs(v - (z0 + 0.30 - 0.085 * i)) < 0.014)] = INK * 1.6
        p.colour[face] = np.clip(col, 0, 1)
    p.tint(part("Board_Pen*") & (x < BX + 0.4) & (((x - BX + 1.25) % 0.70) > 0.48), CREAMC, 0.9)
    # the clock's face
    body = part("Clock_Body") & front
    if body.any():
        u, v = x[body] - CX, z[body] - 0.95
        r, ang = np.hypot(u, v), np.degrees(np.arctan2(u, v)) % 360.0
        col = p.colour[body]
        dial = r < 0.785
        col[dial] = np.array([0.97, 0.94, 0.86])
        d30 = np.minimum(ang % 30.0, 30.0 - ang % 30.0)
        d90 = np.minimum(ang % 90.0, 90.0 - ang % 90.0)
        ticks = dial & (r > 0.60) & (r < 0.71) & (np.radians(d30) * r < 0.018)
        big = dial & (r > 0.54) & (r < 0.72) & (np.radians(d90) * r < 0.034)
        col[ticks] = INK
        col[big] = CORALC
        p.colour[body] = col
    # the shelf's things
    sp = part("Shelf_Speaker") & front
    if sp.any():
        u, v = x[sp] - (SX - 1.56), z[sp] - ZS
        col = p.colour[sp]
        for cz, r in ((0.36, 0.25), (0.82, 0.12)):
            d = np.hypot(u, v - cz)
            col[d < r] = np.array([0.12, 0.12, 0.14])
            col[(d < r * 0.86) & (d > r * 0.34)] = np.array([0.26, 0.27, 0.30])
            col[d < r * 0.30] = MUSTC
        p.colour[sp] = col
    headm = part("Shelf_RobotHead") & front
    for s in (-1, 1):
        d = np.hypot(x - (SX - 0.55 + s * 0.12), z - (ZS + 0.78))
        p.fill(headm & (d < 0.07), (0.97, 0.96, 0.92))
        p.fill(headm & (d < 0.032), INK)
    p.fill(headm & (np.abs(x - (SX - 0.55)) < 0.10) & (np.abs(z - (ZS + 0.645)) < 0.014), INK)
    bodym = part("Shelf_RobotBody") & front
    p.fill(bodym & (np.abs(x - (SX - 0.55)) < 0.12) & (np.abs(z - (ZS + 0.40)) < 0.09), TEALC)
    p.fill(bodym & (np.hypot(x - (SX - 0.60), z - (ZS + 0.40)) < 0.035), MUSTC)
    silver = part("Shelf_AwardSilver") & front
    if silver.any():
        u, v = np.abs(x[silver] - (SX + 1.42)), np.abs(z[silver] - (ZS + 0.52))
        inner = (u < 0.29) & (v < 0.30)
        col = p.colour[silver]
        col[inner] = DEEP * 1.25
        p.colour[silver] = col
    blobm = part("Shelf_Blob") & front
    for s in (-1, 1):
        p.fill(blobm & (np.hypot(x - (SX + 2.45 + s * 0.10), z - (ZS + 0.33)) < 0.035), INK)
    p.tint(part("Shelf_Pot") & (np.abs(z - (ZS + 0.25)) < 0.06), CORALC, 0.88)
    p.fill(part("Shelf_AwardBase") & front & (np.abs(z - (ZS + 0.07)) < 0.035) & ((np.abs(x - (SX + 0.42)) < 0.16) | (np.abs(x - (SX + 1.42)) < 0.28)), (0.86, 0.68, 0.30))
    # bunting: a stitched band along the top of each flag
    flags = part("Bunt_Flag*")
    if flags.any():
        top = z[flags] > (sag(x[flags]) - 0.10)
        col = p.colour[flags]
        col[top] = np.clip(col[top] * 1.12 + 0.04, 0, 1)
        p.colour[flags] = col
    # curtains: a cream hem with a coral line, a deeper heading
    panel = part("Curt_Panel")
    p.tint(panel & (z < -0.05), CREAMC, 0.92)
    p.tint(panel & (z > 0.02) & (z < 0.14), CORALC, 0.90)
    p.tint(panel & (z > 6.42), np.array([0.70, 0.48, 0.12]), 0.55)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.72, light=0.18, edge=0.10)
    p.edges(0.02, 0.22, mask=part("Shelf_AwardGold", "Shelf_AwardSilver", "Shelf_AwardStar"))
