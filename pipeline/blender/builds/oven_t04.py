"""Oven tier 4 (C77): the built-in oven of the Scandinavian kitchen.

Not a cooker standing between cupboards any more: a black glass oven built into a white housing
under the same pale oak worktop as the units, a flush black induction hob let into the oak, and
behind it a wall of white tiles up to a slim white hood with a warm light under it. An oak ledge
on the hood carries two stoneware jars; a black rail on the tiles carries an oak spoon, a spatula
and a paddle board. Everything is quiet: white, oak, a little black.

What matters, in order: the black glass door and hob in white and oak (what it is, from across the
room), the tiled wall and the lit hood (the silhouette, and the step up from a cooker), the door
that really opens onto a graphite cavity with a rack and a lamp (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; it fills the 4.0 slot (3.96 wide) so
the worktop runs on from the units either side. The hob is level with the worktops at 3.20.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-04-v1", "OVEN04", 6.8
WHITE, OAK, BLK, GLASSK, CAVITY, TILE, BULB, STONE, DISPLAY, GREEN = (H.X[i] for i in range(10))
HW, TOP, UNDER = 1.98, 3.20, 3.02
FACE, FRONT, EDGE = -2.50, -2.57, -2.62                         # the carcass's front, the fronts' front, the worktop's edge
S = 2.62 / 8                                                    # one stave of the oak top
BACK = -7 * S                                                   # where the top's front piece begins
C0, C1, CW, CD = 0.98, 2.46, 3.0, 2.20                          # the cavity: floor, roof, width, depth from the carcass front
D0, D1 = -FACE - 0.006, -FACE + 0.09                            # the door: its back and its face, as depths towards -Y
HINGE = (0.0, -2.54, 0.88)
RACK = 1.50
ZONES = [(-0.80, -1.72, 0.42), (0.80, -1.72, 0.34), (-0.80, -0.88, 0.34), (0.80, -0.88, 0.42)]
HOB = (0.0, -1.30, 3.24, 1.80)                                  # the glass: middle, width, depth
ROW = 0.41                                                      # a row of tiles
PANEL = TOP + 6 * ROW                                           # the top of the tiled wall
HOOD0, HOOD1 = PANEL - 0.04, PANEL + 0.38
RAIL = 4.74
MOVING = {"Door": dict(parts=["Door*"], at=HINGE, axis=(1, 0, 0), open=84, range=(0, 84), note="drops forward and down")}
ATTACH = {"Tray": dict(at=(0.0, FACE + 1.15, RACK + 0.03), yaw=0.0, note="a tray's middle, on the rack"),
          "Food": dict(at=(0.0, FACE + 1.15, RACK + 0.06), yaw=0.0, note="food standing on the rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, TOP + 0.03), yaw=0.0, note="on a cooking zone of the hob") for i, (x, y, r) in enumerate(ZONES)}}
WEIGHTS = {"Body": 0.5, "Leaf": 0.9, "Pot": 0.9, "Door": 1.3, "Panel": 1.4, "Lit_Display": 2.0, "Hob": 1.3, "Top": 1.2, "TopNose": 1.2, "Drawer": 1.1, "Splash": 0.55, "SplashBack": 0.15,
           "Hood": 0.6, "Ledge": 0.8, "Jar": 1.0, "Rack": 0.5, "Runners": 0.5, "Plinth": 0.3, "Tool": 1.0}
INFO = dict(tier=4, name="Built-in oven and induction hob", category="oven", slot="4.0 x 2.6; hob at 3.20; tiled wall and hood to 6.8",
            notes="OVEN04_Door turns about the x axis at its bottom edge (0 to 84 degrees). The cavity is 3.0 wide, 2.2 deep, 1.48 high. "
                  "Four cooking zones on the hob.")
VIEWS = [("front left", (-0.7, -1.0, 0.45)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.15, 0.3))]


def nose(x0, x1, back=BACK, k=0.022):
    """The front of the worktop from `back` forward: a square edge, barely eased."""
    pts = [(back, UNDER), (back, TOP), (EDGE + k, TOP), (EDGE, TOP - k), (EDGE, UNDER + k), (EDGE + k, UNDER), (FACE, UNDER)]
    return prism(FX, pts, x0, x1)


def bar(x0, x1, y, z, t=0.045, posts=None, along="x"):
    """A thin square bar handle standing off a front at depth y (its own front at y - 0.17), on two posts."""
    out = []
    if along == "x":
        out.append(box(x0, x1, y - 0.17, y - 0.17 + t, z - t / 2, z + t / 2, e=0.0))
        for px in posts or (x0 + 0.14, x1 - 0.14):
            out.append(box(px - 0.02, px + 0.02, y - 0.135, y + 0.01, z - 0.011, z + 0.011, e=0.0))
    else:                                                           # x0, x1 are then the bar's bottom and top, y its depth, z its x
        out.append(box(z - t / 2, z + t / 2, y - 0.17, y - 0.17 + t, x0, x1, e=0.0))
        for pz in posts or (x0 + 0.14, x1 - 0.14):
            out.append(box(z - 0.011, z + 0.011, y - 0.135, y + 0.01, pz - 0.02, pz + 0.02, e=0.0))
    return out


def leaf(bx, by, s, turn):
    """A pointed leaf from its stalk end (bx, by): size s, turned `turn` degrees from straight up."""
    a = math.radians(turn)
    co, si = math.cos(a), math.sin(a)
    pts = [(0.0, 0.0), (0.28, 0.26), (0.40, 0.62), (0.28, 0.92), (0.0, 1.24), (-0.28, 0.92), (-0.40, 0.62), (-0.28, 0.26)]
    return [(bx + s * (x * co - y * si), by + s * (x * si + y * co)) for x, y in pts]


def make():
    c = H.Asset(MOD)
    add = c.add
    white, oak, black = c.t(WHITE, 0.55, 0.95), c.t(OAK, 0.45, 0.92), c.t(BLK, 0.30, 0.75)
    glass, dark, tile = c.t(GLASSK, 0.30, 0.80), c.t(CAVITY, 0.35, 0.80), c.t(TILE, 0.60, 0.98)
    steel, stone = c.t(H.STEEL, 0.45, 1.0), c.t(STONE, 0.50, 0.95)

    # the housing: a white carcass on a recessed black plinth, the cavity cut into its front
    add("Plinth", black, box(-HW + 0.05, HW - 0.05, -2.34, -0.05, 0.0, 0.37, e=0.0))
    body = c.body("Body", box(-HW, HW, FACE, 0.0, 0.34, UNDER, e=0.0), white)
    body.pocket(FA, -FACE, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)

    # the oak worktop with the induction glass let into it
    top = c.body("Top", box(-HW, HW, BACK, 0.0, UNDER, TOP, e=0.0), oak)
    top.seat("Hob", UP, TOP, kit.rrect(HOB[0], HOB[1], HOB[2], HOB[3], 0.07, 3), glass, depth=0.05, proud=0.012)
    add("TopNose", oak, nose(-HW, HW))

    # the control strip: black glass, a clock, two knobs in steel rings
    add("Panel", glass, chamfer(box(-HW + 0.02, HW - 0.02, FRONT, FACE + 0.03, 2.60, 2.96, e=0.0), width=0.018))
    add("Lit_Display", kit.flat(DISPLAY, 0.9), box(-0.40, 0.40, FRONT - 0.012, FRONT + 0.01, 2.68, 2.88, e=0.0))
    for sx in (-1, 1):
        add("KnobRing", steel, lathe(FA, sx * 1.30, 2.78, [(0.155, -FRONT - 0.005), (0.155, -FRONT + 0.022), (0.0, -FRONT + 0.022)], sides=20))
        add("Knob", black, lathe(FA, sx * 1.30, 2.78, [(0.125, -FRONT + 0.01), (0.125, -FRONT + 0.085), (0.105, -FRONT + 0.105), (0.0, -FRONT + 0.105)], sides=20))
        add("Pointer", c.t(H.WHITE, 0.7, 1.0), box(sx * 1.30 - 0.012, sx * 1.30 + 0.012, FRONT - 0.118, FRONT - 0.09, 2.80, 2.895, e=0.0))

    # the warming drawer under the door
    add("Drawer", white, chamfer(box(-HW + 0.02, HW - 0.02, FRONT, FACE + 0.03, 0.44, 0.80, e=0.0), width=0.02))
    add("Handle", black, *bar(-0.85, 0.85, FRONT, 0.66))

    # the cavity: three pairs of runners, a wire rack, a fan grille in the back wall, a lamp
    for sx in (-1, 1):
        for z in (1.18, RACK - 0.07, 1.90):
            add("Runners", dark, box(sx * CW / 2 - 0.06, sx * CW / 2 + 0.06, FACE + 0.15, FACE + CD - 0.10, z, z + 0.05, e=0.0))
    y0, y1, rx = FACE + 0.20, FACE + CD - 0.16, CW / 2 - 0.03
    for y in (y0, y1):
        add("Rack", steel, v1.rod((-rx, y, RACK), (rx, y, RACK), 0.03, sides=6))
    for i in range(11):
        x = -rx + 0.12 + i * (2 * rx - 0.24) / 10
        add("Rack", steel, v1.rod((x, y0, RACK - 0.02), (x, y1, RACK - 0.02), 0.022 if i not in (0, 10) else 0.03, sides=6))
    add("Vent", dark, lathe(FA, 0.0, 1.78, [(0.46, -FACE - CD - 0.01), (0.46, -FACE - CD + 0.035), (0.40, -FACE - CD + 0.05), (0.0, -FACE - CD + 0.05)], sides=20))
    add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(FA, 1.15, C1 - 0.28, [(0.11, -FACE - CD - 0.02), (0.11, -FACE - CD + 0.04), (0.07, -FACE - CD + 0.09), (0.0, -FACE - CD + 0.10)], sides=10))

    # the door: one sheet of black glass, hinged along its bottom edge; a thin black bar across the top
    add("Door", glass, chamfer(prism(FA, kit.rrect(0, 1.71, 3.90, 1.70, 0.03, 2), D0, D1), width=0.02))
    add("Door_Liner", dark, chamfer(prism(FA, kit.rrect(0, (C0 + C1) / 2, CW - 0.10, C1 - C0 - 0.10, 0.05, 2), D0 - 0.05, D0 + 0.01), width=0.02))
    add("Door_Handle", black, *bar(-1.50, 1.50, -D1, 2.36, posts=(-1.28, 1.28)))

    # the tiled wall behind the hob, up to the hood
    add("Splash", tile, box(-HW, HW, -0.144, -0.09, TOP, PANEL, e=0.0))
    add("SplashBack", tile, box(-HW, HW, -0.09, -0.03, TOP, PANEL, e=0.0))
    # a black rail on the tiles: an oak spoon, a spatula, a paddle board
    for sx in (-1, 1):
        add("Rail", black, box(sx * 1.34 - 0.02, sx * 1.34 + 0.02, -0.29, -0.13, RAIL - 0.02, RAIL + 0.02, e=0.0))
    add("Rail", black, v1.rod((-1.48, -0.27, RAIL), (1.48, -0.27, RAIL), 0.026, sides=8))
    ya, yb = -0.245, -0.195                                         # the tools hang flat, just clear of the tiles
    spoon = [(-0.035, RAIL + 0.05), (-0.035, RAIL - 0.62)] + [(0.115 * math.sin(a), RAIL - 0.77 - 0.15 * math.cos(a)) for a in np.linspace(-2.6, 2.6, 9)] + [(0.035, RAIL - 0.62), (0.035, RAIL + 0.05)]
    add("Tool_Spoon", oak, prism(FA, [(x - 0.95, z) for x, z in spoon], -yb, -ya))
    spat = [(-0.035, RAIL + 0.05), (-0.035, RAIL - 0.55), (-0.12, RAIL - 0.62), (-0.12, RAIL - 0.98), (0.12, RAIL - 0.94), (0.12, RAIL - 0.62), (0.035, RAIL - 0.55), (0.035, RAIL + 0.05)]
    add("Tool_Spatula", oak, prism(FA, [(x - 0.45, z) for x, z in spat], -yb, -ya))
    board = [(-0.07, RAIL + 0.06), (-0.07, RAIL - 0.26), (-0.30, RAIL - 0.36), (-0.33, RAIL - 0.44), (-0.33, RAIL - 1.12), (-0.27, RAIL - 1.18), (0.27, RAIL - 1.18), (0.33, RAIL - 1.12), (0.33, RAIL - 0.44), (0.30, RAIL - 0.36), (0.07, RAIL - 0.26), (0.07, RAIL + 0.06)]
    add("Tool_Board", oak, chamfer(prism(FA, [(x + 0.72, z) for x, z in board], -yb + 0.005, -ya + 0.02), width=0.012))

    # the hood: a slim white box, dark underneath with a strip of light; an oak ledge on top with two jars
    add("Hood", white, chamfer(box(-1.76, 1.76, -1.46, -0.06, HOOD0, HOOD1, e=0.0), width=0.03))
    add("HoodFilter", dark, box(-1.56, 1.56, -1.26, -0.30, HOOD0 - 0.02, HOOD0 + 0.02, e=0.0))
    add("Lit_Hood", kit.flat(BULB, 0.95), box(-1.40, 1.40, -1.39, -1.31, HOOD0 - 0.014, HOOD0 + 0.02, e=0.0))
    add("Ledge", oak, chamfer(box(-1.81, 1.81, -1.51, 0.0, HOOD1 - 0.01, HOOD1 + 0.065, e=0.0), width=0.02))
    z = HOOD1 + 0.055
    for jx, r, h in ((-1.20, 0.27, 0.56), (-0.57, 0.21, 0.40)):
        add("Jar", stone, lathe(UP, jx, -0.75, [(0.0, z), (r * 0.9, z), (r, z + 0.05), (r, z + h - 0.05), (r * 0.94, z + h), (0.0, z + h)], sides=18))
        add("JarLid", oak, lathe(UP, jx, -0.75, [(r * 0.98, z + h - 0.01), (r * 0.98, z + h + 0.06), (r * 0.80, z + h + 0.085), (0.0, z + h + 0.085)], sides=18))
        add("JarKnob", oak, lathe(UP, jx, -0.75, [(0.05, z + h + 0.075), (0.065, z + h + 0.14), (0.0, z + h + 0.15)], sides=10))
    # and a pot of herbs at the other end
    hx, hy = 1.05, -0.75
    add("Pot", stone, lathe(UP, hx, hy, [(0.0, z), (0.17, z), (0.23, z + 0.36), (0.25, z + 0.38), (0.21, z + 0.38), (0.19, z + 0.33), (0.0, z + 0.33)], sides=14))
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        fr = Frame((hx, hy, z + 0.29), (-math.sin(a), math.cos(a), 0.0))
        add("Leaf", c.t(GREEN, 0.40, 0.95), prism(fr, leaf(0.0, 0.0, 0.30 + 0.04 * (k % 3), (-1) ** k * (20 + 9 * (k % 3))), -0.012, 0.012))
    c.picture("lit", "Lit_Display", FA, 0.0, 2.78, 0.80, 0.20, "display", depth=-FRONT + 0.012, tol=0.008, cos=0.9)
    return c.done()


def tiles(p, mask, u, v, pu, pv, seed=1.0):
    """White glazed tiles laid in a plain grid: `u`, `v` positions over the texels of `mask`, pitches pu and pv."""
    if not mask.any():
        return
    i, j = np.floor(u / pu), np.floor(v / pv)
    fu, fv = u / pu - i, v / pv - j
    tone = 0.985 + 0.03 * ((np.sin(i * 12.9898 + j * 78.233 + seed) * 43758.5453) % 1.0) + 0.035 * (fv - 0.5)
    col = np.array([0.955, 0.955, 0.94])[None, :] * tone[:, None]
    line = (np.minimum(fu, 1 - fu) * pu < 0.013) | (np.minimum(fv, 1 - fv) * pv < 0.013)
    p.colour[mask] = np.clip(np.where(line[:, None], np.array([0.76, 0.76, 0.74]), col), 0, 1)


def oak_top(p, mask, up, y, seed=2):
    """Pale oak in full staves along x, a fine line between them."""
    H.wood(p, mask, axis=0, seed=seed, lines=3.0, strength=0.22)
    for k in range(1, 8):
        jp.seam(p, mask & up, y, -k * S, width=0.007, depth=0.16)


def glassy(p, mask, base=(0.055, 0.06, 0.07), k=0.16):
    """Black glass: nearly black, with a broad soft band of sky across it."""
    if not mask.any():
        return
    P = p.P[mask]
    t = P[:, 0] * 0.55 + P[:, 2] * 0.8 + P[:, 1] * 0.5
    band = np.clip(1 - np.abs((t % 2.6) - 1.3) / 0.55, 0, 1) ** 2
    p.colour[mask] = np.clip(np.array(base)[None, :] + (k * band)[:, None] * np.array([0.75, 0.86, 1.0])[None, :], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, front = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)
    body = H.part(p, "Body")
    inside = body & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > FACE + 0.03)
    liner = inside | H.part(p, "Door_Liner", "Runners", "Vent")

    # matt white: the housing, the drawer, the hood
    p.vary((body & ~inside) | H.part(p, "Drawer", "Hood"), 0.012, 1.2, seed=3)
    # pale oak: the top in staves, the ledge, the tools and lids
    oak_top(p, H.part(p, "Top", "TopNose"), up, y)
    H.wood(p, H.part(p, "Ledge"), axis=0, seed=5, lines=3.0, strength=0.22)
    H.wood(p, H.part(p, "Tool_*"), axis=2, seed=7, lines=2.2, strength=0.36)
    p.tint(H.part(p, "Tool_Board"), (0.93, 0.84, 0.70), 0.35)
    H.wood(p, H.part(p, "JarLid", "JarKnob"), axis=0, seed=9, lines=2.2, strength=0.30)
    # the tiled wall
    m = H.part(p, "Splash") & front
    tiles(p, m, x[m] + HW, z[m] - TOP, 2 * HW / 10, ROW)
    # black glass: the hob with its four zones and touch marks, the control strip, the door with its window
    glassy(p, H.part(p, "Hob", "Panel", "Door"))
    hob = H.part(p, "Hob") & up
    grey = np.array([0.50, 0.52, 0.55])
    for zx, zy, r in ZONES:
        d = np.hypot(x - zx, y - zy)
        ringm = hob & ((np.abs(d - r) < 0.011) | ((d < 0.07) & ((np.abs(x - zx) < 0.008) | (np.abs(y - zy) < 0.008))))
        p.fill(ringm, grey)
    for i, gx in enumerate((-1.05, -0.35, 0.35, 1.05)):             # touch marks along the front: minus, a dot, plus
        yy = y + 2.09
        minus = (np.abs(x - gx + 0.17) < 0.05) & (np.abs(yy) < 0.009)
        dot = np.hypot(x - gx, yy) < 0.022
        plus = ((np.abs(x - gx - 0.17) < 0.05) & (np.abs(yy) < 0.009)) | ((np.abs(x - gx - 0.17) < 0.009) & (np.abs(yy) < 0.05))
        p.fill(hob & (minus | dot | plus), grey * (1.25 if i == 0 else 1.0))
    door = H.part(p, "Door") & front
    if door.any():
        P = p.P[door]
        rx_, rz_ = np.abs(P[:, 0]) - 1.52, np.abs(P[:, 2] - 1.62) - 0.52
        d = np.minimum(np.maximum(rx_, rz_), 0) + np.hypot(np.maximum(rx_, 0), np.maximum(rz_, 0)) - 0.10      # a rounded window
        win = np.clip(-d / 0.03, 0, 1)
        depth = np.clip((P[:, 2] - 1.0) / 1.3, 0, 1)
        inner = np.array([0.10, 0.105, 0.12])[None, :] + depth[:, None] * np.array([0.05, 0.04, 0.03])[None, :]
        rack = (np.abs(P[:, 2] - RACK) < 0.012) * 0.10                # the rack, seen dimly through the glass
        t = P[:, 0] + 0.9 * P[:, 2]
        streak = np.clip(1 - np.abs(t - 1.0) / 0.20, 0, 1) * 0.16 + np.clip(1 - np.abs(t - 1.5) / 0.07, 0, 1) * 0.12
        col = p.colour[door] * (1 - win[:, None]) + (inner + rack[:, None] + streak[:, None] * np.array([0.75, 0.88, 1.0])[None, :]) * win[:, None]
        edge = np.clip(1 - np.abs(d) / 0.012, 0, 1) * 0.10            # a faint line round the window
        p.colour[door] = np.clip(col + edge[:, None], 0, 1)
    # the cavity: graphite enamel, a little lighter towards the door
    p.vary(liner, 0.02, 0.6, seed=4)
    vent = H.part(p, "Vent") & front                                  # the fan grille: slots across a disc
    if vent.any():
        P = p.P[vent]
        d = np.hypot(P[:, 0], P[:, 2] - 1.78)
        slot = (np.abs(((P[:, 2] - 1.78) / 0.085) % 1.0 - 0.5) < 0.2) & (d < 0.36)
        col = p.colour[vent]
        col[slot] *= 0.35
        p.colour[vent] = col
    # stoneware: off-white with a few dark specks
    jar = H.part(p, "Jar", "Pot")
    if jar.any():
        P = p.P[jar]
        n = jp.noise(P, 0.045, 12)
        col = p.colour[jar] * (0.97 + 0.05 * jp.noise(P, 0.4, 3))[:, None]
        col[n > 0.83] = col[n > 0.83] * 0.72
        p.colour[jar] = np.clip(col, 0, 1)
    leaves = H.part(p, "Leaf")
    p.vary(leaves, 0.07, 0.25, seed=6)
    # the hood's underside: a grille of fine slots
    filt = H.part(p, "HoodFilter") & p.facing((0, 0, -1), 0.7)
    jp.ribs(p, filt, axis=0, pitch=0.11, colour=(0.05, 0.05, 0.06), amount=0.7)
    jp.brushed(p, H.part(p, "KnobRing", "Rack"), axis=0, amount=0.06)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.68, light=0.16, edge=0.08)
    p.edges(0.016, 0.30, mask=H.part(p, "Handle", "Door_Handle", "Rail", "Knob", "KnobRing", "Rack"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.80, 0.45), radius=2.4, amount=0.50, onto=rest & (liner | H.part(p, "Rack")), points=300)
    p.spill(H.part(p, "Lit_Hood"), (1.0, 0.86, 0.60), radius=2.6, amount=0.42, onto=rest & H.part(p, "Splash", "Tool_*", "Rail", "HoodFilter"), points=300)
    p.spill(H.part(p, "Lit_Display"), (1.0, 0.82, 0.55), radius=0.30, amount=0.35, onto=rest & H.part(p, "Panel"), points=100)
