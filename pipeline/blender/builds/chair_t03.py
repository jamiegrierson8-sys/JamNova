"""Chair tier 3 (C77): the first gaming chair, the partner of the modern gaming desk.

Desk tier 3 is a black carbon top on racing-red Z legs. Its chair is the entry racing seat a
player is proud to have just bought: a one-piece black bucket shell, red cloth bolsters that
wing out a little at the shoulders, black cloth down the middle with an off-centre racing
stripe that runs from the front of the seat, up the back, over the head and down the shell
behind (the chair is seen from behind when it stands at its desk), two belt slots with red
grommets, fixed loop arms, and a black plastic star base whose castors have red hubs.

What matters, in order: the bucket silhouette (wings, narrow head, raised seat sides); black
and red in big plain areas; the stripe; then the loops and the red hubs. It is cloth and
plastic, not leather: no pillows, no quilting, no light. That is for the tiers above.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the column.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, lathe, prism, ring, soft

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-03-v1", "CHAIR03", 5.0
FABRIC, REDF, PLASTIC, REDP, PAD = H.X[0], H.X[1], H.X[2], H.X[3], H.X[4]
SEAT, ARM = 2.02, 2.80
LEAN = math.radians(11)
BK = Frame((0, -0.84, 1.78), (0, math.cos(LEAN), math.sin(LEAN)), up=(0, -math.sin(LEAN), math.cos(LEAN)))   # p(-x, along the back, forwards)
BB = Frame(BK.o, -BK.n, up=BK.u)                                   # the same plane from behind: p(x, along, backwards)
SR = Frame((0, 0, 0), (1, 0, 0))                                   # the right side: p(y, z, towards +x)
SL = Frame((0, 0, 0), (-1, 0, 0))                                  # the left side: p(-y, z, towards -x)
FRONT = Frame((0, 0, 0), (0, 1, 0))                                # the front: p(-x, z, towards +y)
STRIPES = ((-0.21, 0.105), (-0.035, 0.024))                        # the racing stripe: (middle, half width) in x, a broad one and a pin beside it

WEIGHTS = {"Centre": 1.3, "Head": 1.2, "Bolster*": 1.15, "SeatBolster*": 1.1, "SeatCentre": 1.2, "Shell": 1.0, "SeatTub": 0.6, "Pan": 0.5,
           "Mech": 0.4, "Leg": 0.6, "Castor": 0.6, "Wheel": 0.6, "Shroud": 0.6, "Loop": 0.9, "ArmPad": 0.9}
ATTACH = {"Seat": dict(at=(0.0, 0.05, SEAT), yaw=0.0, note="the sitter's hips, on the seat cushion; looks to +Y")}
INFO = dict(tier=3, name="Entry racing seat", category="chair", desk="desk-tier-03-v3",
            notes="Black bucket shell, red cloth bolsters, an off-centre racing stripe, fixed loop arms, star base on castors. No lights.")
WITH = [dict(slug="desk-tier-03-v3", at=(0.0, 2.42, 0.0))]
VIEWS = [("front left", (-0.8, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.45)), ("side", (1.0, 0.05, 0.22)),
         ("front", (0.0, 1.0, 0.30)), ("back", (-0.15, -1.0, 0.35)), ("above", (0.25, 0.6, 1.3))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]

# the back's outline, its right half: (half width, along the back, corner radius)
BACK_HALF = [(0.90, 0.00, 0.10), (0.88, 0.40, 0.5), (0.82, 1.00, 0.6), (0.90, 1.55, 0.5), (1.08, 2.05, 0.22), (1.08, 2.30, 0.16),
             (0.92, 2.52, 0.14), (0.70, 2.66, 0.14), (0.68, 2.92, 0.30), (0.54, 3.20, 0.18)]


def back_outline():
    pts = [(x, y, r) for x, y, r in BACK_HALF] + [(-x, y, r) for x, y, r in reversed(BACK_HALF)]
    return soft.ccw(soft.corners(pts, 4))


def half_width(s):
    """The back's half width at a height along it."""
    pts = [(y, x) for x, y, _ in BACK_HALF]
    for (y0, x0), (y1, x1) in zip(pts, pts[1:]):
        if y0 <= s <= y1:
            return x0 + (x1 - x0) * (s - y0) / (y1 - y0)
    return pts[-1][1] if s > pts[-1][0] else pts[0][1]


def loop_outline(sign, grow=0.0):
    """A fixed arm's loop in the side elevation (y, z): a rounded frame, leaning back with the seat.
    `sign` mirrors it for the left side's drawing plane; `grow` makes the hole (negative)."""
    cy, cz, w, h = -0.06, 2.10, 1.32 + 2 * grow, 1.24 + 2 * grow
    o = kit.rrect(cy, cz, w, h, 0.34 + grow, 4)
    o = [(y - 0.16 * (z - cz), z) for y, z in o]                  # the top leans back
    return [(sign * y, z) for y, z in o]


def make():
    c = H.Asset(MOD)
    add = c.add
    cloth, cloth_d = c.t(FABRIC, 0.38, 0.88), c.t(FABRIC, 0.22, 0.66)
    red = c.t(REDF, 0.35, 0.90)
    plastic, plastic_d = c.t(PLASTIC, 0.32, 0.82), c.t(PLASTIC, 0.15, 0.58)
    redp = c.t(REDP, 0.40, 0.90)
    steel, rubber = c.t(H.STEEL, 0.45, 0.95), kit.flat(H.RUBBER, 0.55)

    # ---- the back: a moulded shell, black cloth down the middle, red cloth bolsters, a head with two belt slots
    outline = back_outline()
    shell = soft.cushion(BK, outline, -0.26, 0.04, back=0.14, front=0.04, bulge=0.0, n=28)
    c.soft("Shell", plastic, shell)
    centre = soft.cushion(BK, soft.corners([(-0.58, 0.06, 0.1), (0.58, 0.06, 0.1), (0.62, 2.48, 0.12), (-0.62, 2.48, 0.12)], 3), 0.0, 0.17,
                          back=0.02, front=0.07, bulge=0.025, n=18)
    c.soft("Centre", cloth, centre)
    top = [(0.68, 2.44, 0.08), (0.70, 2.66, 0.14), (0.68, 2.92, 0.30), (0.54, 3.20, 0.18)]      # the head: the neck and up, between the wings
    head_o = soft.offset(soft.ccw(soft.corners(top + [(-x, y, r) for x, y, r in reversed(top)], 4)), 0.06)
    head = soft.cushion(BK, head_o, 0.0, 0.22, back=0.02, front=0.10, bulge=0.03, n=24)
    c.soft("Head", cloth, head)
    for side in (1, -1):
        inner = [(0.58, 2.57), (0.68, 2.14), (0.58, 1.60), (0.50, 1.05), (0.50, 0.55), (0.55, 0.06)]
        outer = [(half_width(s) - 0.03, s) for s in (0.06, 0.55, 1.05, 1.60, 2.00, 2.28, 2.50)]
        wing = soft.corners([(*outer[0], 0.08)] + [(x, y, 0.25) for x, y in outer[1:-1]] + [(*outer[-1], 0.16)] + [(x, y, 0.20) for x, y in inner], 3)
        wing = [(-side * x, y) for x, y in wing]                    # the frame's x runs to -x
        c.soft("Bolster" + ("R" if side > 0 else "L"), red, soft.cushion(BK, wing, -0.02, 0.44, back=0.03, front=0.14, bulge=0.05, n=24))

    # belt slots: a red grommet round a dark opening, seated on the head's cloth
    hb = soft.tree(head)
    for side in (1, -1):
        x, s = -side * 0.34, 2.88
        (pt, _), = soft.lay(hb, [(BK.p(x, s, 0.3), BK.n)])
        d = (pt - Vector(BK.o)).dot(Vector(BK.n))
        add("Grommet", redp, chamfer(ring(BK, kit.rrect(x, s, 0.24, 0.40, 0.10, 3), kit.rrect(x, s, 0.12, 0.28, 0.05, 3), d - 0.08, d + 0.035), width=0.015))
        add("Slot", kit.flat(H.DARK, 0.5), prism(BK, kit.rrect(x, s, 0.14, 0.30, 0.06, 3), d - 0.10, d - 0.02))
    c.picture("colour", "Shell", BB, 0.30, 2.14, 0.46, 0.46, "mark", cos=0.6)

    # ---- the seat: a cloth tub on a plastic pan, a flat cloth cushion, a red bolster rising at each side
    add("Pan", plastic_d, chamfer(prism(UP, kit.rrect(0, 0.05, 1.80, 1.76, 0.20, 3), 1.46, 1.58), width=0.04))
    c.soft("SeatTub", cloth_d, soft.cushion(UP, kit.rrect(0, 0.04, 2.12, 1.94, 0.32, 4), 1.54, 1.84, back=0.06, front=0.10, bulge=0.0, n=18))
    c.soft("SeatCentre", cloth, soft.cushion(UP, soft.corners([(-0.62, -0.86, 0.14), (0.62, -0.86, 0.14), (0.60, 1.00, 0.24), (-0.60, 1.00, 0.24)], 3),
                                             1.70, SEAT - 0.02, back=0.02, front=0.12, bulge=0.03, n=18))
    side_o = soft.corners([(-0.92, 1.62, 0.05), (1.02, 1.62, 0.10), (1.06, 2.00, 0.26), (0.60, 2.19, 0.6), (-0.30, 2.21, 0.8), (-0.92, 2.28, 0.12)], 4)
    for side in (1, -1):
        fr = SR if side > 0 else SL
        o = side_o if side > 0 else [(-y, z) for y, z in side_o]
        c.soft("SeatBolster" + ("R" if side > 0 else "L"), red, soft.cushion(fr, o, 0.54, 1.05, back=0.06, front=0.14, bulge=0.04, n=22))

    # ---- where the back meets the seat: a round hinge cover each side with a red ring, a recline lever on the right
    for side, fr in ((1, SR), (-1, SL)):
        cy = -0.84 * side
        add("Hinge", plastic, lathe(fr, cy, 1.90, [(0.27, 0.96), (0.27, 1.105), (0.24, 1.135), (0.0, 1.135)], sides=20))
        add("HingeRing", redp, lathe(fr, cy, 1.90, [(0.15, 1.12), (0.15, 1.155), (0.125, 1.17), (0.0, 1.17)], sides=16))
    lever = [(-0.62, 1.70, 0.0), (-0.42, 1.76, 0.04), (-0.26, 1.86, 0.03), (-0.22, 1.98, 0.03), (-0.44, 1.90, 0.04), (-0.66, 1.80, 0.0)]
    add("Lever", plastic, chamfer(prism(SR, soft.corners(lever, 2), 1.12, 1.19), width=0.02))

    # ---- under the seat: the mechanism and its height paddle
    add("Mech", plastic_d, chamfer(box(-0.46, 0.46, -0.52, 0.46, 1.30, 1.48, e=0.0), width=0.04))
    paddle = [(0.28, 1.36, 0.0), (0.60, 1.40, 0.04), (0.84, 1.34, 0.05), (0.86, 1.42, 0.03), (0.60, 1.48, 0.04), (0.28, 1.46, 0.0)]
    add("Lever", plastic, chamfer(prism(FRONT, soft.corners([(-x, z, r) for x, z, r in paddle], 2), 0.20, 0.30), width=0.015))

    # ---- the arms: one moulded loop each side on a bracket from under the seat, a thin cap on top
    n = 32
    for side, fr in ((1, SR), (-1, SL)):
        X = side * 1.30
        mid = (side * -0.06, 2.10)
        outer, inner = H.by_angle(loop_outline(side), n, centre=mid), H.by_angle(loop_outline(side, grow=-0.15), n, centre=mid)
        add("Loop", plastic, chamfer(ring(fr, outer, inner, 1.215, 1.385), width=0.035))
        add("Bracket", plastic_d, chamfer(box(min(side * 0.40, X), max(side * 0.40, X), -0.36, 0.26, 1.33, 1.50, e=0.0), width=0.035))
        c.soft("ArmPad", c.t(PAD, 0.35, 0.85), soft.cushion(UP, kit.rrect(X, -0.17, 0.30, 1.02, 0.13, 3), 2.69, 2.785, back=0.02, front=0.05, bulge=0.012, n=12))

    # ---- the column and the base: a ribbed shroud over the gas lift, a hub, five legs, castors with red hubs
    add("Collar", plastic_d, lathe(UP, 0, 0, [(0.17, 1.22), (0.20, 1.26), (0.20, 1.32), (0.0, 1.32)], sides=18))
    add("Piston", steel, lathe(UP, 0, 0, [(0.095, 1.00), (0.095, 1.24), (0.0, 1.24)], sides=14))
    add("Shroud", plastic, lathe(UP, 0, 0, [(0.205, 0.56), (0.205, 0.74), (0.19, 0.77), (0.17, 0.77), (0.17, 0.92), (0.155, 0.95),
                                             (0.135, 0.95), (0.135, 1.06), (0.0, 1.06)], sides=18))
    add("Hub", plastic, lathe(UP, 0, 0, [(0.30, 0.34), (0.34, 0.38), (0.34, 0.54), (0.28, 0.60), (0.0, 0.60)], sides=18))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        fr = Frame((0, 0, 0), d, up=(0, 0, 1))
        leg = kit.loft(fr, [(kit.rrect(0, 0.46, 0.40, 0.25, 0.07, 2), 0.18), (kit.rrect(0, 0.42, 0.32, 0.20, 0.06, 2), 0.95), (kit.rrect(0, 0.40, 0.29, 0.18, 0.06, 2), 1.30)])
        add("Leg", plastic, chamfer(leg, width=0.03))
        tip = d * 1.34
        add("Leg", plastic, lathe(UP, tip.x, tip.y, [(0.14, 0.29), (0.155, 0.34), (0.155, 0.46), (0.12, 0.51), (0.0, 0.51)], sides=12))
        add("Stem", steel, lathe(UP, tip.x, tip.y, [(0.035, 0.24), (0.035, 0.31), (0.0, 0.31)], sides=8))
        o = d * 1.42                                                 # the castor trails outwards; its axle runs across the leg
        ax = Frame((o.x, o.y, 0.0), Vector((-d.y, d.x, 0)), up=(0, 0, 1))
        hood = soft.corners([(-0.17, 0.14, 0.0), (-0.17, 0.20, 0.09), (0.0, 0.29, 0.10), (0.17, 0.20, 0.09), (0.17, 0.14, 0.0)], 3)
        add("Castor", plastic_d, chamfer(prism(ax, soft.ccw(hood), -0.07, 0.07), width=0.02))
        for s in (1, -1):
            add("Wheel", rubber, lathe(ax, 0.0, 0.15, [(0.0, s * 0.065), (0.13, s * 0.065), (0.15, s * 0.085), (0.15, s * 0.155), (0.12, s * 0.175), (0.0, s * 0.175)], sides=14))
            add("WheelHub", redp, lathe(ax, 0.0, 0.15, [(0.085, s * 0.17), (0.085, s * 0.19), (0.06, s * 0.20), (0.0, s * 0.20)], sides=10))
    return c.done()


def stripe(p, mask, colour=(0.84, 0.10, 0.09), soften=0.006):
    """The racing stripe on the texels of `mask`, by their x: sewn in, so it lines up from part to part."""
    if not mask.any():
        return
    x = p.P[mask][:, 0]
    k = np.zeros_like(x)
    for mid, half in STRIPES:
        k = np.maximum(k, np.clip((half - np.abs(x - mid)) / soften, 0, 1))
    p.colour[mask] = p.colour[mask] * (1 - k[:, None]) + np.array(colour) * k[:, None]


def paint(p, c):
    part = lambda *n: H.part(p, *n)                                           # noqa: E731
    black = part("Centre", "Head", "SeatCentre", "SeatTub")
    redc = part("Bolster*", "SeatBolster*")
    shell = part("Shell")
    hard = part("Shell", "Pan", "Hinge", "HingeRing", "Lever", "Mech", "Loop", "Bracket", "Collar", "Shroud", "Hub", "Leg", "Castor", "Grommet", "WheelHub")
    metal = part("Piston", "Stem")

    # what each surface is made of: the stripe is sewn into the cloth, and painted on the shell behind
    x, s, d = p.plane(BK)
    stripe(p, part("Centre", "Head", "SeatCentre"))
    behind = shell & (d < -0.10) & (s > 0.10)
    stripe(p, behind, colour=(0.86, 0.11, 0.10))
    soft.twill(p, black, seed=11)
    soft.weave(p, redc, seed=7)
    p.vary(hard, 0.035, 0.5, seed=5)
    soft.hide(p, part("ArmPad"), seed=9)
    jp.brushed(p, part("Piston"), axis=2, amount=0.12)
    if H.has(p, "Shroud"):
        jp.ribs(p, part("Shroud") & (np.abs(p.N[..., 2]) < 0.4), axis=2, pitch=0.045, colour=(0.55, 0.58, 0.66), amount=0.45, lo=0.58, hi=0.74)
    # seams where the stripe is let into the cloth, and where the centre meets the bolsters
    cloth = part("Centre", "Head", "SeatCentre")
    for mid, half in STRIPES[:1]:
        for edge in (mid - half, mid + half):
            jp.seam(p, cloth, p.P[..., 0], edge, width=0.007, depth=0.30)
    jp.seam(p, part("Centre"), np.abs(x), 0.535, width=0.010, depth=0.40)
    jp.seam(p, part("SeatCentre"), np.abs(p.P[..., 0]), 0.545, width=0.010, depth=0.40)
    H.jobs(p, c, "colour")

    # light and shadow: soft things get shadow and a gentle light, never a caught outline
    p.occlude(0.78, mask=p.mask)
    p.light(amount=0.25, mask=p.mask & ~redc)
    p.light(amount=0.34, mask=redc)
    p.edges(0.016, 0.10, mask=hard | metal)
    jp.gloss(p, redc, (-0.30, 0.45, 0.84), power=2.5, amount=0.10, colour=(1.0, 0.72, 0.62))        # cloth has no shine, only a soft fall of light over its roll
    jp.gloss(p, hard, (-0.35, 0.55, 0.75), power=10.0, amount=0.10, colour=(0.85, 0.90, 1.0))
    jp.gloss(p, shell, (0.30, -0.60, 0.74), power=7.0, amount=0.12, colour=(0.85, 0.90, 1.0))      # the moulded back catches the room behind it
    jp.gloss(p, metal, (-0.35, 0.55, 0.75), power=4.0, amount=0.45, colour=(1.0, 1.0, 1.0))
