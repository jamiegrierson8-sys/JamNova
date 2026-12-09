"""Chair tier 2 (benchmark build): the student's first proper desk chair, for the student desk.

The student desk is a trestle desk with mint drawers and a pinboard. Its chair is the cheap,
cheerful swivel task chair every student room has: a teal fabric seat and a separate curved back
pad, a light grey plastic frame (back shell, seat pan, five-star base), one dark stalk up the
back with its hand wheel, a rubber bellows over the gas lift, a height lever. No arms.

What a player remembers: the back shell, which is what is seen from behind at the desk, carries
the stickers of a term (a smiling sun, a star label, a coral dot) in the desk's own colours.

What matters, in order: the silhouette (pad, stalk, bellows, star base), the teal against the
light grey, the stickers.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import props_v1 as H
from props_v1 import UP, FX, Frame, box, chamfer, jp, kit, lathe, prism, rect, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-02-bench", "CHAIR02B", 4.9
TEAL, PLASTIC, DARKP, CORAL = H.X[0], H.X[1], H.X[2], H.X[3]

SEAT_Z = 2.10                                                   # the cushion's edge; its dome stands 0.05 over it
SY0, SY1, SW = -1.08, 1.26, 2.50                                # the seat: back edge, front edge, width
LEAN = math.radians(9.0)                                        # the back leans away from the sitter
BY, BZ = -1.30, 3.80                                            # the middle of the back, on the plane pad and shell meet at
PAD_W, PAD_H, SHELL_W, SHELL_H = 2.24, 1.86, 2.40, 2.02
LEGS = [270.0 + 72.0 * k for k in range(5)]                     # one leg straight back, under the stalk
SWIVEL = [25.0, -70.0, 140.0, 60.0, -15.0]                      # the castors point where they were last pushed
REACH = 1.52                                                    # where a castor's stem meets its leg

WEIGHTS = {"Shell": 1.5, "Pad": 1.4, "Seat": 1.4, "Base": 0.9, "Castor*": 0.6, "Mech": 0.6}
ATTACH = {"Seat": dict(at=(0.0, 0.08, 2.15), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=2, name="Student task chair", category="chair", desk="desk-tier-02-v3",
            notes="Teal fabric swivel chair on a light grey frame; a term's stickers on the back shell.")
WITH = [dict(slug="desk-tier-02-v3", at=(0.25, 2.41, 0.0))]            # in the knee space between trestle and pedestal; the seat's front 0.4 under the top's edge
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)),
         ("front", (0.0, 1.0, 0.3)), ("back", (0.05, -1.0, 0.35)), ("above", (0.25, 0.6, 1.3))]

B_UP = (0.0, -math.sin(LEAN), math.cos(LEAN))
BF = Frame((0.0, BY, BZ), (0.0, math.cos(LEAN), math.sin(LEAN)), up=B_UP)            # the back seen by the sitter
BB = Frame((0.0, BY, BZ), (0.0, -math.cos(LEAN), -math.sin(LEAN)), up=B_UP)          # the back seen from behind


def half(s, w, h, r):
    """Half the width of a round-cornered panel w by h at height s from its middle."""
    e = abs(s) - (h / 2 - r)
    return w / 2 if e <= 0 else w / 2 - r + math.sqrt(max(r * r - e * e, 0.0))


def panel(w, h, r, depth, n=11, m=11):
    """Rows for `soft.moulded`: a round-cornered panel whose face is depth(x / halfwidth, s / halfheight)."""
    rows = []
    for i in range(n):
        s = -h / 2 + h * (0.5 - 0.5 * math.cos(math.pi * i / (n - 1)))
        hw = half(s, w, h, r)
        rows.append((s, [(hw * (2 * j / (m - 1) - 1), depth(2 * j / (m - 1) - 1, 2 * s / h)) for j in range(m)]))
    return rows


def stalk_line():
    """The stalk's middle line in (y, z): out from under the seat, round a bend, up behind the back."""
    def y_at(z):                                                 # 0.24 behind the back's plane
        return BY - (z - BZ) * math.tan(LEAN) - 0.24 / math.cos(LEAN)
    z0 = 1.63
    k = (y_at(z0), z0)
    a, t = (-0.30, z0), (y_at(3.72), 3.72)
    p0, p1 = (k[0] + 0.42, z0), (k[0] + (t[0] - k[0]) * 0.2, z0 + (3.72 - z0) * 0.2)
    bend = [((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * k[0] + u * u * p1[0], (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * k[1] + u * u * p1[1]) for u in (i / 6 for i in range(1, 6))]
    return [a, p0] + bend + [p1, t]


def make():
    c = H.Asset(MOD)
    add = c.add
    grey, grey_d, grey_l = c.t(PLASTIC, 0.28, 0.80), c.t(PLASTIC, 0.12, 0.55), c.t(PLASTIC, 0.42, 0.90)
    dark, dark_l, rubber = c.t(DARKP, 0.25, 0.75), c.t(DARKP, 0.50, 0.95), c.t(H.RUBBER, 0.30, 0.95)
    teal = c.t(TEAL, 0.30, 0.82)

    # ---- the five-star base: a hub, five arched legs, a castor under each
    add("Base", grey, lathe(UP, 0, 0, [(0.27, 0.40), (0.34, 0.46), (0.34, 0.68), (0.25, 0.80), (0.25, 0.84)], sides=20))
    add("Base", grey_d, lathe(UP, 0, 0, [(0.20, 0.82), (0.20, 0.92), (0.17, 0.95)], sides=16))            # the column's collar
    for a, sw in zip(LEGS, SWIVEL):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        fr = Frame((0, 0, 0), (ca, sa, 0.0))
        secs = [(kit.rrect(0, 0.60, 0.44, 0.36, 0.09, 2), 0.20), (kit.rrect(0, 0.59, 0.40, 0.31, 0.09, 2), 0.80),
                (kit.rrect(0, 0.55, 0.34, 0.24, 0.08, 2), REACH - 0.15), (kit.rrect(0, 0.535, 0.32, 0.21, 0.07, 2), REACH + 0.12),
                (kit.rrect(0, 0.52, 0.22, 0.14, 0.05, 2), REACH + 0.20)]
        add("Base", grey, kit.loft(fr, secs))
        spine = [(kit.rrect(0, 0.775 - 0.115 * (r - 0.3) / (REACH - 0.3), 0.15 - 0.03 * (r - 0.3) / (REACH - 0.3), 0.07, 0.03, 2), r) for r in (0.30, 0.80, REACH - 0.15, REACH + 0.06)]
        add("Base", grey_l, kit.loft(fr, spine))                         # the moulded rib along its top
        # the castor: a stem, a hood, twin wheels on one axle
        sx, sy = ca * REACH, sa * REACH
        add("CastorStem", dark_l, lathe(UP, sx, sy, [(0.10, 0.42), (0.10, 0.45)], sides=10), lathe(UP, sx, sy, [(0.06, 0.30), (0.06, 0.46)], sides=8))
        t = math.radians(a + sw)
        tx, ty = math.cos(t), math.sin(t)                              # the way the castor trails
        wx, wy = sx + tx * 0.09, sy + ty * 0.09
        ax = Frame((wx, wy, 0.20), (-ty, tx, 0.0))                     # along the axle
        hood = H.arc(0, 0, 0.25, -8, 188, steps=10)
        add("CastorHood", dark_l, chamfer(prism(ax, hood, -0.062, 0.062), width=0.02))
        for sd in (-1, 1):
            add("CastorWheel", rubber, lathe(ax, 0, 0, [(0.12, sd * 0.055), (0.20, sd * 0.060), (0.20, sd * 0.140), (0.155, sd * 0.160), (0.0, sd * 0.160)][::sd], sides=14))
            add("CastorCap", grey_d, lathe(ax, 0, 0, [(0.08, sd * 0.155), (0.08, sd * 0.178), (0.0, sd * 0.18)][::sd], sides=10))

    # ---- the gas lift: a rubber bellows, the bright piston showing above it
    pleats, z0, z1 = 6, 0.93, 1.42
    prof = [(0.17, z0)]
    for i in range(pleats):
        za, zb = z0 + (z1 - z0) * i / pleats, z0 + (z1 - z0) * (i + 1) / pleats
        prof += [(0.245, za + (zb - za) * 0.5), (0.175, zb)]
    add("Bellows", rubber, lathe(UP, 0, 0, prof, sides=18, soft=False))
    add("Piston", c.t(H.STEEL, 0.45, 0.95), lathe(UP, 0, 0, [(0.105, 1.40), (0.105, 1.52)], sides=14))

    # ---- under the seat: the mechanism, the lever and its paddle
    add("Mech", dark, chamfer(box(-0.44, 0.44, -0.62, 0.46, 1.49, 1.66, e=0.0), width=0.04))
    add("Mech", dark_l, lathe(UP, 0, 0, [(0.20, 1.45), (0.24, 1.50)], sides=14))
    add("Lever", dark_l, v1.rod((0.36, 0.14, 1.565), (1.34, 0.14, 1.625), 0.035, sides=8))
    paddle = Frame((1.30, 0.14, 1.622), (-0.061, 0.0, 0.998), up=(0, 1, 0))
    add("Paddle", c.t(CORAL, 0.45, 0.95), chamfer(prism(paddle, kit.rrect(0.17, 0.0, 0.46, 0.26, 0.10, 3), -0.045, 0.045), width=0.018))

    # ---- the seat: a plastic pan and the cushion on it, its front rolled over
    yc, sd = (SY0 + SY1) / 2, SY1 - SY0
    pan = [(kit.rrect(0, yc - 0.06, 1.70, 1.62, 0.40, 4), 1.60), (kit.rrect(0, yc, SW - 0.10, sd - 0.10, 0.50, 4), 1.74),
           (kit.rrect(0, yc, SW + 0.02, sd + 0.02, 0.55, 4), 1.80), (kit.rrect(0, yc, SW - 0.10, sd - 0.10, 0.50, 4), 1.86)]
    add("Pan", grey, kit.loft(UP, pan, soft=True))
    c.soft("Seat", teal, soft.cushion(UP, kit.rrect(0, yc, SW, sd, 0.55, 5), 1.81, SEAT_Z, back=0.07, front=0.20, bulge=0.06, n=36, levels=1, convex=True))

    # ---- the back: a curved pad in a plastic shell, on one stalk
    pad = panel(PAD_W, PAD_H, 0.50, lambda u, v: 0.21 + 0.13 * u * u - 0.03 * v * v)
    c.soft("Pad", teal, soft.moulded(BF, pad, -0.03, wall=(0.80, 0.25), levels=1))
    shell = panel(SHELL_W, SHELL_H, 0.56, lambda u, v: 0.21 - 0.14 * u * u - 0.03 * v * v)
    c.soft("Shell", grey_l, soft.moulded(BB, shell, -0.035, wall=(0.70, 0.2), levels=1))
    add("Stalk", dark, chamfer(prism(FX, H.band(stalk_line(), 0.15), -0.23, 0.23), width=0.035))
    # where the stalk enters the shell: a sleeve, and the hand wheel that sets the back's height
    add("Sleeve", grey, chamfer(prism(BB, kit.rrect(0, -0.46, 0.66, 0.92, 0.14, 3), 0.10, 0.345), width=0.045))
    add("Wheel", dark_l, H.ribbed(BB, 0, -0.50, 0.21, 10, 0.34, 0.47, depth=0.03, inner=0.08))
    add("Wheel", grey_d, lathe(BB, 0, -0.50, [(0.10, 0.46), (0.10, 0.49), (0.0, 0.495)], sides=10))

    c.picture("colour", "Shell", BB, 0.35, 0.38, 1.50, 1.125, "stickers", cos=0.45)
    return c.done()


def paint(p, c):
    fabric = H.part(p, "Seat", "Pad")
    soft.twill(p, fabric, seed=11)
    pad = H.part(p, "Pad")
    if pad.any():                                                         # two sewn channels across the back pad
        s = p.plane(BF)[1]
        for at in (-0.30, 0.32):
            jp.seam(p, pad, s, at, width=0.022, depth=0.55)
    seat = H.part(p, "Seat")
    if seat.any():                                                        # the cover's seam round the cushion's side
        jp.seam(p, seat & ~p.facing((0, 0, 1), 0.55), p.P[..., 2], 1.92, width=0.016, depth=0.6)
    H.jobs(p, c, "colour")
    base = H.part(p, "Base")                                              # pale plastic near the floor: its shadow kept gentle and clean
    H.shade(p, occlusion=0.75, light=0.22, edge=0.10, mask=p.mask & ~base)
    H.shade(p, occlusion=0.55, light=0.22, edge=0.10, mask=base)
    shell = H.part(p, "Shell")
    if shell.any():                                                       # the broad sheen of moulded plastic
        p.sheen(shell & p.facing((0, -1, 0), 0.3), (0.35, 0.0, 1.0), 4.35, 0.5, amount=0.10)
    metal = H.part(p, "Piston")
    if metal.any():
        p.edges(0.02, 0.2, mask=metal)
