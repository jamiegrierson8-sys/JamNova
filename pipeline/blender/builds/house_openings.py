"""The house's openings (C77): one SET of painted trim modules sharing one texture. A window with
its glass and its flower box, the front door with its two coral leaves, a cased doorway between
rooms, a wall lantern, and (the main mesh) a doormat.

Every module is drawn in a wall 1.0 thick whose centre plane is y = 0 and whose OUTSIDE is -Y
(art/production/creator-house/STANDARDS.md, House). They stand side by side along x, 12 studs
apart; each leaves as its own mesh and is placed in Roblox by its `place` point (INFO["modules"]).
The lantern has no Neon mesh: its panes, like the door's lights, glow by paint only.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "house", "house-openings-v1", "HOUSEA", 10.5
TEXTURE = 1024
GLASS = 0.55
TRIM, HONEY, CORAL, BRASS, IRON, LAMP, PANE, STONE, COIR, LEAF, PCORAL, PBUTTER, PWHITE, SOIL, EYE = (H.X[i] for i in range(15))

# where each module is drawn: (x, the height of its opening's bottom edge)
XM = -8.0                       # the doormat
XW, ZW = 0.0, 4.0               # the window (its sill is 4 above the floor in the house)
XD = 12.0                       # the front door
XC = 24.0                       # the cased doorway
XB, ZB = 36.0, 4.0              # the flower box (the window's origin, at its own x)
XL, YL, ZL = 48.0, -0.5, 6.0    # the lantern: the middle of its wall plate, on the wall's outside face
ARM = 0.66                      # the lantern's axis, out from the wall
HX, HY = 2.70, 0.62             # the leaves' hinges: either side of the door's middle, on the inside casing's face
LEAF_Z = (0.14, 7.48)

MOVING = {
    "Window": dict(parts=["Win_*"], place=(XW, 0.0, ZW), note="opening 8.0 x 6.0; middle of the opening's bottom edge on the wall's centre plane"),
    "WindowGlass": dict(parts=["WinGlass_*"], glass=True, of="Window", note="the panes: one thin two-faced sheet at y = 0"),
    "WindowBox": dict(parts=["Box_*"], place=(XB, 0.0, ZB), note="hangs under the window's outside sill; the same origin as the window"),
    "FrontDoor": dict(parts=["Door_*"], place=(XD, 0.0, 0.0), note="opening 6.0 x 9.0; middle of the threshold on the wall's centre plane"),
    "LeafL": dict(parts=["LeafL_*"], of="FrontDoor", at=(XD - HX, HY, 0.0), axis=(0, 0, 1), open=100, range=(0, 100), note="the leaf at -x; swings inwards (+Y)"),
    "LeafR": dict(parts=["LeafR_*"], of="FrontDoor", at=(XD + HX, HY, 0.0), axis=(0, 0, -1), open=100, range=(0, 100), note="the leaf at +x; swings inwards (+Y)"),
    "Doorway": dict(parts=["Case_*"], place=(XC, 0.0, 0.0), note="opening 8.0 x 10.0; middle of the opening's bottom edge on the wall's centre plane"),
    "Lantern": dict(parts=["Lamp_*"], place=(XL, YL, ZL), note="middle of the wall plate on the wall face; stands out to -Y; glows by paint only"),
}
WEIGHTS = {"Win_Liner": 0.4, "Win_*": 0.7, "WinGlass_*": 0.4, "Box_Body": 0.9, "Box_Rim": 0.9, "Box_*": 1.25, "Door_Liner": 0.4, "Door_Light": 1.0, "Door_*": 0.7,
           "LeafL_*": 1.5, "LeafR_*": 1.5, "Case_Jamb": 0.4, "Case_*": 0.6, "Lamp_*": 2.2, "Mat*": 1.3}
INFO = dict(name="House openings kit", category="house trim",
            notes="A set. The main mesh HOUSEA is the doormat (4.0 x 2.4, 0.1 thick): its middle is at (-8, 0, 0) in the asset's coordinates, "
                  "underside at z = 0. The lantern's panes and the doors' lights are painted lit: no Neon mesh. WindowGlass is see-through (0.55).",
            modules={
                "Window": "opening 8.0 wide x 6.0 high in a wall 1.0 thick; origin (0, 0, 4): middle of the opening's bottom edge, wall centre plane",
                "WindowGlass": "belongs to Window (same origin); a see-through sheet at y = 0",
                "WindowBox": "7.1 wide, under the window's outside sill; origin (36, 0, 4): the window's origin",
                "FrontDoor": "opening 6.0 wide x 9.0 high; origin (12, 0, 0): middle of the threshold, wall centre plane",
                "LeafL / LeafR": "belong to FrontDoor; hinged on vertical axes at x = 12 -/+ 2.70, y = 0.62; open inwards (+Y), 0 to 100 degrees",
                "Doorway": "opening 8.0 wide x 10.0 high; origin (24, 0, 0): middle of the opening's bottom edge, wall centre plane",
                "Lantern": "1.1 wide, 2.2 tall; origin (48, -0.5, 6): middle of its wall plate on the wall's outside face",
            })
VIEWS = [("window and door, outside", (-0.25, -1.6, 0.25)), ("outside, from the right", (0.9, -1.3, 0.35)),
         ("inside", (0.3, 1.6, 0.3)), ("inside, from the side", (-1.0, 1.2, 0.4))]
CENTRE, RADIUS = (5.5, 0.0, 4.6), 12.5

FLOWERS = []                    # (centre, radius) of every flower head, for its paint


def bx(x0, x1, y0, y1, z0, z1, w=0.0):
    b = box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)
    return chamfer(b, width=w) if w else b


def out(ox, oy=0.0, oz=0.0):
    """The outside face's drawing plane at a module: p(x, z, depth towards -Y)."""
    return Frame((ox, oy, oz), (0, -1, 0))


def back(ox, oz=0.0):
    """The inside face's: p(-x, z, depth towards +Y)."""
    return Frame((ox, 0, oz), (0, 1, 0))


def up(ox, oy, oz):
    return Frame((ox, oy, oz), (0, 0, 1), up=(0, 1, 0))


def make():
    c = H.Asset(MOD)
    del FLOWERS[:]
    doormat(c)
    window(c, XW, ZW)
    flowerbox(c, XB, ZB)
    frontdoor(c, XD)
    doorway(c, XC)
    lantern(c)
    return c.done()


# --------------------------------------------------------------------------- the doormat (the main mesh)
def doormat(c):
    # a coral tray 4.0 x 2.4 with the coir standing out of it
    c.add("Mat_Border", c.t(CORAL, 0.45, 0.85), bx(XM - 2.0, XM + 2.0, -1.2, 1.2, 0.0, 0.06, w=0.02))
    c.add("Mat", c.t(COIR, 0.35, 0.80), bx(XM - 1.74, XM + 1.74, -0.94, 0.94, 0.01, 0.115, w=0.02))


# --------------------------------------------------------------------------- the window
def window(c, ox, oz):
    F = out(ox, 0, oz)
    white, shade = c.t(TRIM, 0.66, 0.96), c.t(TRIM, 0.52, 0.88)

    def b(x0, x1, y0, y1, z0, z1, w=0.0):
        return bx(ox + x0, ox + x1, y0, y1, oz + z0, oz + z1, w)

    # what lines the opening, and the sash that holds the glass
    c.add("Win_Liner", shade, ring(F, rect(0, 3, 7.98, 5.98), rect(0, 3, 7.40, 5.40), -0.49, 0.49))
    c.add("Win_Sash", white, ring(F, rect(0, 3, 7.44, 5.44), rect(0, 3, 6.88, 4.88), -0.16, 0.16))
    # (every step in depth is 0.05 or more: the inspection takes nearer parallel faces of a set this wide for one plane)
    c.add("Win_Bars", white, b(-0.16, 0.16, -0.21, 0.21, 0.29, 5.71),
          b(-1.855, -1.735, -0.11, 0.11, 0.55, 5.45), b(1.735, 1.855, -0.11, 0.11, 0.55, 5.45),
          b(-3.45, 3.45, -0.06, 0.06, 2.94, 3.06))
    c.add("WinGlass_Pane", c.t(PANE, 0.45, 0.85), b(-3.46, 3.46, -0.012, 0.012, 0.54, 5.46))
    # outside: casings, a head with a drip cap, a sill that stands out
    for sx in (-1, 1):
        c.add("Win_Casing", white, b(sx * 3.62, sx * 4.12, -0.62, -0.48, 0.15, 5.63, w=0.03))
        c.add("Win_Inner", white, b(sx * 3.62, sx * 4.12, 0.48, 0.62, 0.15, 5.63, w=0.03))
    c.add("Win_Casing", white, b(-4.20, 4.20, -0.66, -0.47, 5.62, 6.12, w=0.03))
    c.add("Win_Cap", white, b(-4.34, 4.34, -0.84, -0.46, 6.10, 6.23, w=0.03))
    c.add("Win_Sill", white, b(-4.42, 4.42, -1.00, -0.40, -0.12, 0.16, w=0.04))
    # inside: casings, a plain head, a stool and its apron
    c.add("Win_Inner", white, b(-4.20, 4.20, 0.47, 0.66, 5.62, 6.12, w=0.03))
    c.add("Win_Stool", white, b(-4.36, 4.36, 0.40, 0.90, -0.06, 0.16, w=0.04))
    c.add("Win_Apron", white, b(-4.12, 4.12, 0.46, 0.60, -0.50, 0.0, w=0.03))


# --------------------------------------------------------------------------- the flower box
def star(r, n=6, inner=0.80, turn=0.0):
    return [(r * (1.0 if k % 2 == 0 else inner) * math.cos(turn + math.pi * k / n), r * (1.0 if k % 2 == 0 else inner) * math.sin(turn + math.pi * k / n))
            for k in range(2 * n)]


def scaled(outline, s):
    return [(x * s, y * s) for x, y in outline]


def facing(pos, n, a=(1.0, 0.0, 0.0)):
    """A drawing plane at `pos` looking along `n`, its up as near `a` as it can be."""
    n = np.array(n, dtype=float)
    n /= np.linalg.norm(n)
    u = np.array(a, dtype=float) - np.dot(a, n) * n
    return Frame(tuple(pos), tuple(n), up=tuple(u / np.linalg.norm(u)))


def flower(c, kind, pos, n, r, turn=0.0):
    fr = facing(pos, n)
    petals, eye = {"A": (PCORAL, "Box_EyeA"), "B": (PBUTTER, "Box_EyeB"), "C": (PWHITE, "Box_EyeA")}[kind]
    o = star(r, turn=turn)
    c.add("Box_Petal" + kind, kit.flat(petals, 0.72), kit.loft(fr, [(scaled(o, 0.16), -0.34 * r), (o, 0.0), (scaled(o, 0.90), 0.15 * r)]))
    c.add(eye, kit.flat(PBUTTER if eye == "Box_EyeA" else EYE, 0.75), lathe(fr, 0, 0, [(0.36 * r, 0.08 * r), (0.31 * r, 0.27 * r), (0.0, 0.34 * r)], sides=6))
    FLOWERS.append((tuple(fr.p(0, 0, 0.1 * r)), r))


def flowerbox(c, ox, oz):
    honey, dark = c.t(HONEY, 0.50, 0.88), c.t(HONEY, 0.22, 0.60)

    def b(x0, x1, y0, y1, z0, z1, w=0.0):
        return bx(ox + x0, ox + x1, y0, y1, oz + z0, oz + z1, w)

    c.add("Box_Body", honey, b(-3.50, 3.50, -1.60, -0.49, -1.22, -0.30, w=0.05))
    c.add("Box_Rim", honey, ring(up(ox, -1.05, oz), rect(0, 0, 7.14, 1.14), rect(0, 0, 6.62, 0.70), -0.34, -0.20))
    c.add("Box_Soil", c.t(SOIL, 0.30, 0.70), b(-3.33, 3.33, -1.42, -0.68, -0.32, -0.26))
    for x in (-2.3, 2.3):
        c.add("Box_Batten", dark, b(x - 0.20, x + 0.20, -1.665, -1.58, -1.25, -0.33, w=0.025))
        c.add("Box_Bracket", dark, prism(Frame((ox + x - 0.12, 0, oz), (1, 0, 0)), [(-0.49, -1.21), (-0.49, -1.98), (-1.34, -1.21)], 0.0, 0.24))
    # mounds of leaves along the trough
    green = [c.t(LEAF, 0.30, 0.62), c.t(LEAF, 0.50, 0.86)]
    for i, (x, y, z, r) in enumerate([(-2.85, -1.10, -0.12, 0.40), (-1.95, -1.22, -0.06, 0.44), (-0.95, -1.08, -0.10, 0.42), (0.0, -1.22, -0.04, 0.46),
                                      (1.0, -1.08, -0.10, 0.42), (1.95, -1.22, -0.06, 0.44), (2.85, -1.10, -0.12, 0.40)]):
        c.add("Box_Mound", green[i % 2], lathe(up(ox + x, y, oz + z), 0, 0, [(0.0, -0.55 * r), (0.78 * r, -0.28 * r), (r, 0.12 * r), (0.70 * r, 0.62 * r), (0.0, 0.88 * r)], sides=7, soft=True))
    # the flowers: a front row leaning out over the rim, a taller row behind
    kinds = "ABCACBACBACB"
    k = 0
    for i in range(7):
        x = -2.85 + i * 0.95
        flower(c, kinds[k], (ox + x, -1.50, oz + 0.02 + 0.06 * (i % 2)), (0.18 * (i % 3 - 1), -0.80, 0.60), 0.33, turn=0.5 * i)
        k += 1
    for i in range(5):
        x = -2.20 + i * 1.10
        flower(c, kinds[k], (ox + x, -1.20, oz + 0.50 + 0.07 * ((i + 1) % 2)), (0.15 * (1 - i % 3), -0.62, 0.78), 0.31, turn=0.4 + 0.7 * i)
        k += 1
    # leaves trailing down the front
    for i, (x, lean, long, z) in enumerate([(-3.05, -0.25, 0.62, -0.18), (-2.72, 0.2, 0.44, -0.24), (-1.45, -0.1, 0.70, -0.16), (-1.10, 0.3, 0.46, -0.24), (-0.35, -0.3, 0.52, -0.22),
                                             (0.45, 0.15, 0.72, -0.16), (0.80, -0.2, 0.44, -0.25), (1.40, 0.3, 0.56, -0.20), (2.75, -0.2, 0.66, -0.17), (3.08, 0.25, 0.46, -0.24)]):
        tilt = 0.20 + 0.05 * (i % 3)                                # off the box's face: no leaf lies in its plane, or in another leaf's
        fr = facing((ox + x, -1.63, oz + z), (0.35 * lean, -math.cos(tilt), math.sin(tilt)), a=(math.sin(lean), 0, math.cos(lean)))
        c.add("Box_Leaf", green[(i + 1) % 2], prism(fr, [(0.0, 0.14), (0.15, 0.02), (0.20, -0.22), (0.0, -long), (-0.20, -0.22), (-0.15, 0.02)], -0.035, 0.035))


# --------------------------------------------------------------------------- the front door
def frontdoor(c, ox):
    F = out(ox)
    white, shade = c.t(TRIM, 0.66, 0.96), c.t(TRIM, 0.52, 0.88)

    def b(x0, x1, y0, y1, z0, z1, w=0.0):
        return bx(ox + x0, ox + x1, y0, y1, z0, z1, w)

    c.add("Door_Liner", shade, prism(F, [(-2.99, 0.06), (-2.70, 0.06), (-2.70, 8.70), (2.70, 8.70), (2.70, 0.06), (2.99, 0.06), (2.99, 8.99), (-2.99, 8.99)], -0.49, 0.49))
    c.add("Door_Threshold", c.t(STONE, 0.45, 0.85), b(-2.94, 2.94, -0.80, 0.44, -0.06, 0.12, w=0.03))
    # the transom: a bar over the leaves and a light above it
    c.add("Door_Transom", white, b(-2.71, 2.71, -0.40, 0.40, 7.50, 7.74))
    c.add("Door_Transom", white, ring(F, rect(0, 8.22, 5.42, 0.98), rect(0, 8.22, 5.06, 0.66), -0.14, 0.14))
    c.add("Door_Transom", white, b(-0.90, -0.80, -0.09, 0.09, 7.88, 8.56), b(0.80, 0.90, -0.09, 0.09, 7.88, 8.56))
    c.add("Door_Light", kit.flat(LAMP, 0.6), b(-2.54, 2.54, -0.025, 0.025, 7.88, 8.56))
    # casings: outside with a head and a cap, inside plain
    for sx in (-1, 1):
        c.add("Door_Casing", white, b(sx * 2.62, sx * 3.12, -0.62, -0.48, 0.0, 8.63, w=0.03))
        c.add("Door_Inner", white, b(sx * 2.72, sx * 3.22, 0.48, 0.62, 0.0, 8.73, w=0.03))
    c.add("Door_Casing", white, b(-3.22, 3.22, -0.67, -0.47, 8.62, 9.12, w=0.03))
    c.add("Door_Cap", white, b(-3.38, 3.38, -0.88, -0.46, 9.10, 9.27, w=0.035))
    c.add("Door_Inner", white, b(-3.30, 3.30, 0.47, 0.66, 8.72, 9.22, w=0.03))
    leaf(c, "LeafL", ox, -2.69, -0.01, -0.22)
    leaf(c, "LeafR", ox, 0.01, 2.69, 0.22)


def leaf(c, name, ox, x0, x1, xh):
    """One door leaf, x0..x1 about the door's middle: stiles and rails, a sunk panel with a raised
    field below, a nine-pane light above, a brass kick plate outside and a handle each side at xh."""
    F, B = out(ox), back(ox)
    coral, deep, brass = c.t(CORAL, 0.52, 0.80), c.t(CORAL, 0.34, 0.62), c.t(BRASS, 0.35, 0.95)
    y0, y1 = 0.20, 0.48
    z0, z1 = LEAF_Z
    cx = (x0 + x1) / 2
    w = x1 - x0 - 0.80                                              # between the stiles
    body = c.body(name + "_Body", chamfer(box(ox + x0, ox + x1, y0, y1, z0, z1, e=0.0), width=0.025), coral, floor=deep)
    pw, ph = (w - 0.20) / 3, (3.13 - 0.20) / 3                     # a pane: the bars between them are the leaf's own face
    panes = [(cx + (i - 1) * (pw + 0.10), 3.90 + ph / 2 + j * (ph + 0.10)) for i in range(3) for j in range(3)]
    for fr, face, sx in ((F, -y0, 1), (B, y1, -1)):
        body.pocket(fr, face, rect(sx * cx, 2.225, w, 2.35), depth=0.07)
        for px, pz in panes:
            body.pocket(fr, face, rect(sx * px, pz, pw, ph), depth=0.07)

    def b(xa, xb, ya, yb, za, zb, wd=0.0):
        return bx(ox + xa, ox + xb, ya, yb, za, zb, wd)

    for side in (0, 1):                                             # outside, then inside
        def y(d):                                                   # a depth below this face
            return y0 + d if side == 0 else y1 - d
        c.add(name + "_Field", coral, b(cx - w / 2 + 0.15, cx + w / 2 - 0.15, y(0.01), y(0.11), 1.20, 3.25, wd=0.05))
        for px, pz in panes:
            c.add(name + "_Light", kit.flat(LAMP, 0.6), b(px - pw / 2 - 0.01, px + pw / 2 + 0.01, y(0.05), y(0.10), pz - ph / 2 - 0.01, pz + ph / 2 + 0.01))
    c.add(name + "_Kick", brass, b(x0 + 0.14, x1 - 0.14, y0 - 0.05, y0 + 0.01, 0.28, 0.84))
    # the handles: a brass plate and a knob, outside and inside
    c.add(name + "_Handle", brass, prism(F, kit.rrect(xh, 3.65, 0.22, 0.46, 0.07, 2), -y0 - 0.01, -y0 + 0.05),
          lathe(F, xh, 3.70, [(0.05, -y0 + 0.03), (0.05, -y0 + 0.13), (0.115, -y0 + 0.16), (0.125, -y0 + 0.21), (0.085, -y0 + 0.26), (0.0, -y0 + 0.27)], sides=8))
    c.add(name + "_Handle", brass, prism(B, kit.rrect(-xh, 3.65, 0.22, 0.46, 0.07, 2), y1 - 0.01, y1 + 0.05),
          lathe(B, -xh, 3.70, [(0.05, y1 + 0.03), (0.05, y1 + 0.11), (0.115, y1 + 0.14), (0.125, y1 + 0.18), (0.085, y1 + 0.22), (0.0, y1 + 0.23)], sides=8))


# --------------------------------------------------------------------------- the cased doorway
def doorway(c, ox):
    F = out(ox)
    white, shade = c.t(TRIM, 0.66, 0.96), c.t(TRIM, 0.52, 0.88)

    def b(x0, x1, y0, y1, z0, z1, w=0.0):
        return bx(ox + x0, ox + x1, y0, y1, z0, z1, w)

    c.add("Case_Jamb", shade, prism(F, [(-3.99, 0.0), (-3.72, 0.0), (-3.72, 9.72), (3.72, 9.72), (3.72, 0.0), (3.99, 0.0), (3.99, 9.99), (-3.99, 9.99)], -0.49, 0.49))
    for s in (-1, 1):                                               # the two faces of the wall, alike
        for sx in (-1, 1):
            c.add("Case_Casing", white, b(sx * 3.76, sx * 4.30, s * 0.47, s * 0.62, 0.98, 9.77, w=0.03))
            c.add("Case_Plinth", white, b(sx * 3.74, sx * 4.36, s * 0.46, s * 0.70, 0.0, 1.0, w=0.035))
        c.add("Case_Head", white, b(-4.40, 4.40, s * 0.465, s * 0.67, 9.76, 10.26, w=0.03))
        c.add("Case_Cap", white, b(-4.50, 4.50, s * 0.455, s * 0.76, 10.24, 10.38, w=0.03))


# --------------------------------------------------------------------------- the lantern
def lantern(c):
    F, U = out(XL, YL, ZL), up(XL, YL - ARM, ZL)
    iron, brass = c.t(IRON, 0.10, 0.55), c.t(BRASS, 0.05, 0.55)

    def at(d, z):                                                   # a point out from the wall on the lantern's middle plane
        return (XL, YL - d, ZL + z)

    c.add("Lamp_Plate", iron, chamfer(prism(F, kit.rrect(0, 0, 0.56, 1.40, 0.14, 2), -0.01, 0.07), width=0.02))
    c.add("Lamp_Arm", iron, v1.rod(at(0.03, 0.50), at(0.30, 1.00), 0.055, sides=6), v1.rod(at(0.30, 1.00), at(ARM + 0.04, 1.00), 0.055, sides=6),
          lathe(Frame(at(0.30, 0.92), (0, 0, 1), up=(0, 1, 0)), 0, 0, [(0.0, 0.0), (0.085, 0.04), (0.085, 0.12), (0.0, 0.16)], sides=6),
          v1.rod(at(ARM, 0.76), at(ARM, 1.03), 0.04, sides=6))
    c.add("Lamp_Roof", iron, kit.loft(U, [(rect(0, 0, 1.10, 1.10), 0.25), (rect(0, 0, 1.10, 1.10), 0.33), (rect(0, 0, 0.30, 0.30), 0.66)]))
    c.add("Lamp_Brass", brass, lathe(U, 0, 0, [(0.11, 0.63), (0.14, 0.70), (0.10, 0.78), (0.0, 0.81)], sides=8))
    c.add("Lamp_Panes", kit.flat(LAMP, 0.7), kit.loft(U, [(rect(0, 0, 0.58, 0.58), -0.70), (rect(0, 0, 0.84, 0.84), 0.27)]))
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.add("Lamp_Brass", brass, kit.loft(U, [(rect(sx * 0.285, sy * 0.285, 0.12, 0.12), -0.71), (rect(sx * 0.415, sy * 0.415, 0.12, 0.12), 0.27)]))
    c.add("Lamp_Brass", brass, kit.loft(U, [(rect(0, 0, 0.40, 0.40), -0.90), (rect(0, 0, 0.74, 0.74), -0.77), (rect(0, 0, 0.74, 0.74), -0.69)]),
          lathe(U, 0, 0, [(0.0, -1.13), (0.07, -1.07), (0.115, -0.99), (0.08, -0.92), (0.13, -0.89)], sides=8))


# --------------------------------------------------------------------------- paint
def paint(p, c):
    P = p.P
    x, y, z = P[..., 0], P[..., 1], P[..., 2]

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    # white painted timber: smooth, a breath of warm and cool
    white = part("Win_*", "Door_Liner", "Door_Casing", "Door_Inner", "Door_Cap", "Door_Transom", "Case_*")
    p.vary(white, 0.012, 1.6, seed=3, warm=0.02)
    # the window's glass: very pale blue, lighter low down, two slanted streaks
    glass = part("WinGlass_*")
    if glass.any():
        G = P[glass]
        t = (G[:, 0] - XW) + 0.85 * (G[:, 2] - ZW)
        streak = np.clip(1 - np.abs(t - 0.4) / 0.55, 0, 1) * 0.5 + np.clip(1 - np.abs(t - 1.7) / 0.18, 0, 1) * 0.4 + np.clip(1 - np.abs(t + 3.0) / 0.3, 0, 1) * 0.35
        col = np.array([0.78, 0.88, 0.95])[None, :] * (1.04 - 0.10 * np.clip((G[:, 2] - ZW) / 6.0, 0, 1))[:, None]
        put(glass, col + streak[:, None] * np.array([0.16, 0.10, 0.05]))
    # the doors: coral paint, a touch lighter towards the top
    coral = part("Leaf?_Body", "Leaf?_Field")
    p.vary(coral, 0.025, 1.3, seed=5, warm=0.04)
    p.gradient(coral, 2, 0.2, 7.4, dark=0.94, bright=1.05)
    brass = part("Leaf?_Kick", "Leaf?_Handle", "Lamp_Brass")
    jp.brushed(p, part("Leaf?_Kick"), axis=0, amount=0.07)
    jp.gloss(p, brass, (0.3, -0.6, 0.75), power=10.0, amount=0.35)
    stone = part("Door_Threshold")
    p.vary(stone, 0.05, 0.5, seed=6, warm=0.03)
    if stone.any():
        speck = jp.noise(P[stone], 0.05, 12)
        put(stone, p.colour[stone] * (1.0 - 0.10 * (speck > 0.72))[:, None] * (1.0 + 0.08 * (speck < 0.2))[:, None])
    # the flower box: honey timber in two planks, soil, leaves of many greens, petals deeper at the heart
    timber = part("Box_Body", "Box_Rim", "Box_Batten", "Box_Bracket")
    p.vary(timber, 0.035, 0.9, seed=7, warm=0.04)
    H.wood(p, part("Box_Body", "Box_Rim"), axis=0, seed=4, lines=1.6, strength=0.22)
    jp.seam(p, part("Box_Body") & (np.abs(p.N[..., 2]) < 0.5), z, ZB - 0.78, width=0.016, depth=0.40)
    soil = part("Box_Soil")
    if soil.any():
        put(soil, p.colour[soil] * (0.80 + 0.45 * jp.noise(P[soil], 0.07, 9))[:, None])
    green = part("Box_Mound", "Box_Leaf")
    p.vary(green, 0.12, 0.45, seed=8, warm=0.10)
    mound = part("Box_Mound")
    if mound.any():                                                   # leafy facets, not a smooth ball
        n = jp.noise(P[mound], 0.13, 21)
        put(mound, p.colour[mound] * (0.86 + 0.30 * (n > 0.52))[:, None])
    leaves = part("Box_Leaf")
    if leaves.any():                                                  # a paler midrib would be lost at this size: a lighter tip instead
        put(leaves, p.colour[leaves] * (0.92 + 0.22 * np.clip((ZB - 0.25 - P[leaves][:, 2]) / 0.6, 0, 1))[:, None])
    petals = part("Box_Petal?")
    if petals.any() and FLOWERS:
        Q = P[petals]
        cen, rad = np.array([f[0] for f in FLOWERS]), np.array([f[1] for f in FLOWERS])
        d = (np.linalg.norm(Q[:, None, :] - cen[None, :, :], axis=2) / rad[None, :]).min(axis=1)
        put(petals, p.colour[petals] * (0.74 + 0.36 * np.clip((d - 0.25) / 0.6, 0, 1))[:, None])
    # the doormat: coir, a coral border, a sun
    mat = part("Mat")
    if mat.any():
        M = P[mat]
        fibre = 0.86 + 0.20 * jp.noise(M * np.array([1.0, 3.0, 1.0]), 0.035, 14) + 0.08 * jp.noise(M, 0.4, 15)
        col = p.colour[mat] * fibre[:, None]
        dx, dy = M[:, 0] - XM, M[:, 1]
        r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
        sun = (r < 0.36) | ((r > 0.47) & (r < 0.80) & (np.abs(((a / (2 * np.pi) * 10 + 0.5) % 1.0) - 0.5) < 0.19))
        sun &= M[:, 2] > 0.10
        col[sun] = np.array([0.80, 0.30, 0.22]) * fibre[sun][:, None]
        put(mat, col)
    p.vary(part("Mat_Border"), 0.05, 0.12, seed=16)
    iron = part("Lamp_Plate", "Lamp_Arm", "Lamp_Roof")
    p.vary(iron, 0.05, 0.3, seed=17)
    H.jobs(p, c, "colour")

    # light and shadow: the doorway alike on both faces, so its light comes from straight above
    case = part("Case_*")
    H.shade(p, occlusion=0.72, light=0.20, edge=0.10, mask=p.mask & ~white)
    H.shade(p, occlusion=0.50, light=0.18, edge=0.0, mask=white & ~case)
    if case.any():
        p.occlude(0.50, mask=case)
        p.light(direction=(0.0, 0.0, 1.0), amount=0.16, mask=case)
    p.edges(0.02, 0.25, mask=brass)

    # what glows, by paint: the doors' lights, the transom, the lantern's panes
    lights = part("Leaf?_Light", "Door_Light")
    if lights.any():
        L = P[lights]
        d = np.hypot((L[:, 0] - XD) / 3.2, (L[:, 2] - 5.4) / 3.6)
        g = np.clip(1.0 - d, 0, 1) ** 1.2
        col = np.array([1.0, 0.70, 0.34])[None, :] * (1 - g)[:, None] + np.array([1.0, 0.94, 0.72])[None, :] * g[:, None]
        t = (L[:, 0] - XD) + 0.8 * L[:, 2]
        col = col + (np.clip(1 - np.abs(((t + 0.3) % 1.9) - 0.5) / 0.12, 0, 1) * 0.10)[:, None]
        put(lights, col)
    panes = part("Lamp_Panes")
    if panes.any():
        L = P[panes]
        h = np.clip((L[:, 2] - (ZL - 0.70)) / 0.97, 0, 1)
        side = np.maximum(np.abs(L[:, 0] - XL), np.abs(L[:, 1] - (YL - ARM)))
        half = 0.29 + 0.13 * h
        across = np.where(np.abs(L[:, 0] - XL) > np.abs(L[:, 1] - (YL - ARM)), L[:, 1] - (YL - ARM), L[:, 0] - XL) / half
        g = np.clip(1.0 - np.hypot(across * 0.9, (h - 0.42) * 1.9), 0, 1)
        col = np.array([1.0, 0.62, 0.22])[None, :] * (1 - g)[:, None] + np.array([1.0, 0.97, 0.80])[None, :] * g[:, None]
        bar = np.abs(h - 0.50) < 0.04                                     # one glazing bar round the middle, painted
        col[bar & (side > 0.2)] = np.array([0.26, 0.17, 0.09])
        put(panes, col)
    H.jobs(p, c, "lit")
    rest = p.mask & ~(lights | panes)
    p.spill(lights, (1.0, 0.72, 0.38), radius=0.30, amount=0.32, onto=rest & part("Leaf?_*", "Door_Transom"), points=500)
    p.spill(panes, (1.0, 0.70, 0.32), radius=0.55, amount=0.42, onto=rest & part("Lamp_Plate", "Lamp_Arm", "Lamp_Roof"), points=300)
    p.spill(panes, (1.0, 0.62, 0.25), radius=0.40, amount=0.20, onto=rest & part("Lamp_Brass"), points=300)
