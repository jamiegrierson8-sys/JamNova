"""Chair tier 2 (C77): the student's first proper desk chair, for the flat-pack desk with mint drawers.

A cheap, cheerful swivel task chair: a teal fabric seat and a separate curved back pad on a pale
grey plastic frame, one back stalk, a gas lift in a rubber bellows, a five-star base on twin
castors. Coral, the desk's knob colour, is on its two controls (the height paddle, the back's
knob). What a player remembers is seen from where the player stands, behind it: three stickers
on the back shell.

What matters, in order: the teal seat and back (the colour, and the silhouette of pad over
stalk over star base), the stickers, the bellows and castors that say "it spins".

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, js, kit, lathe, prism, rect, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-02-v1", "CHAIR02", 4.7
TEAL, CORAL, GREY = H.X[0], H.X[1], H.X[2]
SEAT_Y = 0.08                                                   # the seat's middle stands a little forward of the column
PAN, TOPZ = 1.66, 2.07                                          # under the seat's shell; the cushion's top edge
B0, B1 = 2.70, 4.52                                             # the back pad, bottom and top
ARM = 1.46                                                      # the base: a castor's distance from the column
WEIGHTS = {"Cushion": 1.4, "Pad": 1.4, "Shell": 1.5, "Arms": 0.8, "Wheels": 0.5, "Hoods": 0.5, "Bellows": 1.0, "Mech": 0.5}
ATTACH = {"Seat": dict(at=(0.0, 0.10, 2.12), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=2, name="Student task chair", category="chair", desk="desk-tier-02-v3",
            notes="Teal fabric swivel chair on a five-star base; coral controls; stickers on the back shell.")
WITH = [dict(slug="desk-tier-02-v3", at=(0.25, 2.40, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)), ("back", (0.0, -1.0, 0.3)), ("above", (0.25, 0.6, 1.3)), ("low", (-0.9, -0.6, 0.12))]


def back_y(z):
    """Where the back pad's middle is at height z: it leans away from the sitter."""
    return -1.12 - 0.20 * (z - B0) / (B1 - B0)


def curved(hw, z0, z1, thick, bow, behind=0.0, nx=9, levels=1):
    """A pad bowed round the sitter: `hw` half its width, `thick` deep, its sides `bow` forward of
    its middle, standing `behind` the back's line. Rounded at every edge by one smoothing."""
    rings = []
    for t, f, g in ((0.0, 0.70, 0.45), (0.05, 0.90, 0.85), (0.20, 1.0, 1.0), (0.50, 1.0, 1.0), (0.80, 1.0, 1.0), (0.95, 0.90, 0.85), (1.0, 0.70, 0.45)):
        z = z0 + (z1 - z0) * t
        w, d = hw * f, thick * g
        xs = [-w + 2 * w * i / (nx - 1) for i in range(nx)]
        yc = lambda x: back_y(z) - behind + bow * (x / hw) ** 2                       # noqa: E731
        ring = [(x, yc(x) - d / 2, z) for x in xs] + [(x, yc(x) + d / 2, z) for x in reversed(xs)]
        rings.append(ring)
    s = js.Surface.loft(rings, caps=True)
    import bmesh
    bmesh.ops.triangulate(s.bm, faces=[f for f in s.bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    s.subdivide(levels)
    return s


def rounded(line, times=2):
    """A bent line with its corners cut (twice): the stalk is one pressed bar, not a row of welds."""
    for _ in range(times):
        out = [line[0]]
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            out += [(x0 * 0.75 + x1 * 0.25, y0 * 0.75 + y1 * 0.25), (x0 * 0.25 + x1 * 0.75, y0 * 0.25 + y1 * 0.75)]
        line = out + [line[-1]]
    return line


def make():
    c = H.Asset(MOD)
    add = c.add
    grey, grey_d = c.t(GREY, 0.30, 0.92), c.t(GREY, 0.10, 0.62)
    teal, coral = c.t(TEAL, 0.25, 0.95), c.t(CORAL, 0.35, 0.90)
    dark, rubber = c.t(H.GRAPHITE, 0.40, 0.90), c.t(H.RUBBER, 0.45, 1.0)

    # the base: five arms falling from the hub to twin castors
    add("Hub", grey_d, lathe(UP, 0, 0, [(0.27, 0.37), (0.36, 0.43), (0.36, 0.60), (0.25, 0.73), (0.0, 0.73)], sides=20))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        n = (math.cos(a), math.sin(a), 0.0)
        fr = Frame((0, 0, 0), n, up=(0, 0, 1))
        add("Arms", grey, chamfer(kit.loft(fr, [(rect(0, 0.535, 0.32, 0.23), 0.18), (rect(0, 0.49, 0.25, 0.18), 0.85), (rect(0, 0.43, 0.19, 0.14), ARM + 0.07)]), width=0.03))
        add("Hoods", dark, chamfer(prism(fr, rect(0, 0.295, 0.29, 0.15), ARM - 0.13, ARM + 0.12), width=0.03))
        axle = Frame((n[0] * ARM, n[1] * ARM, 0.165), (-n[1], n[0], 0.0))
        add("Wheels", rubber, lathe(axle, 0, 0, [(0.0, -0.135), (0.125, -0.135), (0.165, -0.105), (0.165, -0.035), (0.085, -0.03), (0.085, 0.03), (0.165, 0.035),
                                                  (0.165, 0.105), (0.125, 0.135), (0.0, 0.135)], sides=14))
        add("Caps", grey, lathe(axle, 0, 0, [(0.0, -0.162), (0.07, -0.162), (0.07, 0.162), (0.0, 0.162)], sides=10))

    # the gas lift, in its bellows
    folds, z0, z1 = 6, 0.70, 1.46
    prof = [(0.17, z0 - 0.02)]
    for i in range(folds):
        a, b = z0 + (z1 - z0) * i / folds, z0 + (z1 - z0) * (i + 1) / folds
        prof += [(0.245, a + (b - a) * 0.5), (0.17, b)]
    add("Bellows", dark, lathe(UP, 0, 0, prof + [(0.0, z1)], sides=18))
    add("Collar", grey_d, lathe(UP, 0, 0, [(0.21, z1 - 0.03), (0.21, z1 + 0.09), (0.0, z1 + 0.09)], sides=18))

    # the mechanism under the seat, and its paddle
    add("Mech", dark, box(-0.46, 0.46, -0.62, 0.52, 1.50, 1.70, e=0.04))
    add("Lever", c.t(H.STEEL, 0.40, 0.90), v1.rod((0.36, 0.14, 1.60), (1.22, 0.22, 1.555), 0.035, sides=8))
    add("Paddle", coral, chamfer(prism(UP, kit.rrect(1.34, 0.23, 0.34, 0.26, 0.08, 2), 1.515, 1.60), width=0.02))

    # the seat: a plastic shell and the cushion in it
    add("SeatShell", grey, chamfer(prism(UP, kit.rrect(0, SEAT_Y, 2.38, 2.28, 0.50, 4), PAN, PAN + 0.19), width=0.05))
    c.soft("Cushion", teal, soft.cushion(UP, kit.rrect(0, SEAT_Y, 2.30, 2.20, 0.46, 4), PAN + 0.13, TOPZ, back=0.07, front=0.12, bulge=0.05, n=36, levels=1, convex=True))

    # the stalk: one flat bar from the mechanism, round behind the seat and up the back
    line = rounded([(-0.40, 1.61), (-1.12, 1.61), (-1.56, 1.84), (-1.55, 2.70), (-1.42, 3.30)])
    add("Stalk", grey_d, chamfer(prism(FX, H.band(line, 0.14), -0.21, 0.21), width=0.03))
    add("Stalk", grey_d, chamfer(prism(FA, kit.rrect(0.0, 3.22, 0.66, 0.40, 0.10, 2), -back_y(3.22) + 0.20, -back_y(3.22) + 0.31), width=0.025))     # its plate on the shell
    add("Knob", coral, lathe(FA, 0.0, 2.50, [(0.075, 1.56), (0.075, 1.67), (0.17, 1.685), (0.17, 1.755), (0.13, 1.785), (0.0, 1.785)], sides=14))

    # the back: a plastic shell, and the pad that stands proud of it all round
    c.soft("Shell", grey, curved(0.93, B0 + 0.14, B1 - 0.14, 0.15, 0.13, behind=0.16, levels=1))
    c.soft("Pad", teal, curved(1.06, B0, B1, 0.27, 0.15, levels=1))
    c.picture("colour", "Shell", FA, 0.06, 3.87, 0.96, 0.853, "stickers", cos=0.55)
    return c.done()


def paint(p, c):
    fabric = H.part(p, "Cushion", "Pad")
    plastic = H.part(p, "SeatShell", "Shell", "Arms", "Hub", "Stalk", "Collar", "Caps")
    seat, pad = H.part(p, "Cushion"), H.part(p, "Pad")

    # what things are made of
    soft.weave(p, fabric, seed=7)
    p.vary(fabric, 0.035, 0.6, seed=5)
    for x in (-0.60, 0.60):                                               # the cushions are sewn in three panels
        jp.seam(p, seat & p.facing((0, 0, 1), 0.3), p.P[..., 0], x, width=0.014, depth=0.42)
        jp.seam(p, pad & p.facing((0, 1, 0), 0.2), p.P[..., 0], x * 0.93, width=0.014, depth=0.42)
    jp.seam(p, seat & ~p.facing((0, 0, 1), 0.75), p.P[..., 2], PAN + 0.27, width=0.012, depth=0.35)     # the seam round the cushion's side
    p.vary(plastic, 0.015, 0.9, seed=3)
    H.jobs(p, c, "colour")

    # light and shadow; plastic and cloth do not glint, the lever a little
    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.edges(0.018, 0.20, mask=H.part(p, "Lever"))
