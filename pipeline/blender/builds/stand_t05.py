"""Camera stand tier 5 (C77): the video tripod on a wheeled dolly, for the camcorder.

The first stand that rolls, and the first that looks like it belongs to a studio: a tripod with
twin-tube legs and a mid-level spreader, a bowl under a heavy fluid head, a long pan bar reaching
back and down to the operator's hand, and all of it standing in the cups of a three-armed dolly on
twin castors with brake pedals. The camcorder's orange is on what a hand or a foot touches: the
pan bar's grip, the three pedals, the ring under each leg lock.

What matters, in order: the dolly and its wheels with the orange pedals (it rolls); the twin
tubes and the spreader (broadcast, not holiday); the head with its drums, its plate and the long
bar (the silhouette from behind, where the operator and the player stand).

The camera looks along +X; one leg stands under the lens, two behind. The sliding plate is sized
for the camcorder's body and sits under its middle, so the camera's own origin (the bottom centre
of its box, which includes its folded-out screen) is a little off the tripod's axis: that is
ATTACH["Camera"]. The stand does not include the camera.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import FA, FF, FK, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-05-v1", "STAND05", 4.5
ORANGE, GREEN, SILVER = H.X[0], H.X[1], H.X[2]
LEGS = (0.0, 120.0, 240.0)                                       # one leg under the lens
WHEEL, ARM0, ARM1 = 0.21, 0.54, 0.68                             # a wheel's radius; a dolly arm's underside and top
SWIVEL, TIP = 1.84, 1.98                                         # where a castor turns, and where an arm ends
FOOT_R, HING_R, HING_Z = 1.62, 0.36, 3.40                        # a leg: its foot's radius, its hinge
CLAMP = 1.66                                                     # how far down a leg its lock is
TILT = 4.00                                                      # the tilt axis
SEAT = 4.40                                                      # the top of the plate's pad: the camera stands here
HEADINGS = (97.0, 205.0, 322.0)                                  # which way each castor trails (it has just been turned)
BAR_A, BAR_B = Vector((-0.08, 0.63, 3.99)), Vector((-1.93, 0.90, 3.32))
CABLE = 240.0                                                    # the leg and arm the cable is clipped to
ATTACH = {"Camera": dict(at=(-0.12, -0.28, SEAT), yaw=0.0, note="the camera's bottom centre; it looks along +X. Its body's middle is then over the tripod's axis")}
WITH = [dict(slug="camera-tier-05-v10", attach="Camera")]
WEIGHTS = {"Head": 1.3, "Platform": 1.3, "Drum": 1.3, "Rosette": 1.2, "PanBase": 1.3, "Grip": 1.2, "Plate": 1.1, "Dolly": 0.9, "Wheels": 0.6, "Forks": 0.5,
           "Cable": 0.6, "Spreader": 0.7, "Lower": 0.7, "Feet": 0.6}
INFO = dict(tier=5, name="Studio tripod and dolly", category="camera stand", camera="camera-tier-05-v10",
            notes="A twin-tube video tripod with a fluid head and pan bar, on a three-armed dolly with braked castors. The plate is under the camcorder's body.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.5, -0.4, 1.3))]
VIEWS_WITH = VIEWS


def polar(r, a, z=0.0, off=0.0):
    """A point at radius r in direction a (degrees), `off` to the left of that direction."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return Vector((r * c - off * s, r * s + off * c, z))


def turned(a, pts, at=(0.0, 0.0)):
    """An outline given as (along, to the left) of direction a, about `at`."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(at[0] + u * c - w * s, at[1] + u * s + w * c) for u, w in pts]


def along(o, d):
    """A drawing plane at o whose depth runs along d (for what is turned about a leaning axis)."""
    d = Vector(d).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-6:
        side = Vector((1, 0, 0))
    return Frame(o, d, up=side.normalized())


def leg(a):
    """A leg: its hinge, its direction down, the direction across it, the direction out of its face, its length."""
    top, foot = polar(HING_R, a, HING_Z), polar(FOOT_R, a, ARM1 + 0.07)
    d = (foot - top).normalized()
    t = polar(1.0, a + 90.0)
    out = t.cross(d).normalized()
    if out.z < 0:
        out = -out
    return top, d, t, out, (foot - top).length


def castor(k):
    """A castor: where it turns, the way it trails, its axle's direction, its two wheels' middles."""
    s = polar(SWIVEL, LEGS[k])
    h = polar(1.0, HEADINGS[k])
    axle = polar(1.0, HEADINGS[k] + 90.0)
    mid = s + h * 0.12 + Vector((0, 0, WHEEL))
    return s, h, axle, (mid - axle * 0.082, mid + axle * 0.082)


def make():
    c = H.Asset(MOD)
    add = c.add
    alu, steel = c.t(SILVER, 0.42, 0.92), c.t(H.STEEL, 0.25, 0.74)
    gun, graph, black = c.t(H.GUNMETAL, 0.35, 0.85), c.t(H.GRAPHITE, 0.35, 0.90), c.t(H.BLACK, 0.40, 0.90)
    rubber, orange = c.t(H.RUBBER, 0.35, 0.85), c.t(ORANGE, 0.40, 0.95)
    tube = lambda a, b, r, sides=8: v1.tube(tuple(a), tuple(b), r, sides)             # noqa: E731

    # ---- the dolly: three arms from a hub, a cup for each leg, a braked twin castor under each tip
    add("Castings", gun, lathe(UP, 0, 0, [(0.40, ARM0 - 0.03), (0.44, ARM0 + 0.02), (0.44, ARM1 + 0.03), (0.37, ARM1 + 0.105), (0.0, ARM1 + 0.105)], sides=18))
    add("Knobs", black, lathe(UP, 0, 0, [(0.17, ARM1 + 0.095), (0.17, ARM1 + 0.175), (0.13, ARM1 + 0.215), (0.0, ARM1 + 0.215)], sides=10))
    for k, a in enumerate(LEGS):
        arm = turned(a, [(0.20, -0.17), (TIP, -0.125), (TIP, 0.125), (0.20, 0.17)])
        add("Dolly", gun, chamfer(prism(UP, arm, ARM0, ARM1), width=0.03))
        tip = polar(TIP, a)
        add("DollyHub", alu, lathe(UP, tip.x, tip.y, [(0.165, ARM0 - 0.012), (0.175, ARM0 + 0.02), (0.175, ARM1 - 0.01), (0.15, ARM1 + 0.016), (0.0, ARM1 + 0.016)], sides=12))
        cup = polar(FOOT_R, a)
        add("Cups", black, lathe(UP, cup.x, cup.y, [(0.19, ARM1 - 0.01), (0.21, ARM1 + 0.03), (0.21, ARM1 + 0.11), (0.165, ARM1 + 0.11), (0.15, ARM1 + 0.06), (0.0, ARM1 + 0.06)], sides=14))
        s, h, axle, wheels = castor(k)
        add("Forks", black, lathe(UP, s.x, s.y, [(0.085, 0.47), (0.085, ARM0 + 0.01)], sides=10))
        hd = HEADINGS[k]
        add("Forks", black, chamfer(prism(UP, turned(hd, [(-0.07, -0.028), (0.21, -0.028), (0.21, 0.028), (-0.07, 0.028)], (s.x, s.y)), 0.13, 0.47), width=0.01))
        add("Forks", black, chamfer(prism(UP, turned(hd, [(-0.09, -0.14), (0.24, -0.14), (0.31, -0.07), (0.31, 0.07), (0.24, 0.14), (-0.09, 0.14)], (s.x, s.y)), 0.445, 0.49), width=0.015))
        for w in wheels:
            add("Wheels", rubber, lathe(Frame(w, axle), 0, 0, [(0.0, -0.047), (0.14, -0.047), (WHEEL, -0.03), (WHEEL, 0.03), (0.14, 0.047), (0.0, 0.047)], sides=14))
        add("Axles", steel, v1.rod(tuple(wheels[0] - axle * 0.062), tuple(wheels[1] + axle * 0.062), 0.035, sides=8))
        # the brake: a pedal standing out behind the castor, its tip turned up for a toe
        fr = Frame((s.x, s.y, 0.0), axle)                                               # x runs against the trail, y is height
        add("Pedals", orange, chamfer(prism(fr, [(0.04, 0.42), (0.30, 0.42), (0.38, 0.52), (0.335, 0.55), (0.27, 0.472), (0.04, 0.472)], -0.105, 0.105), width=0.014))

    # ---- the tripod: twin tubes above, one below, a lock between; a spreader at the locks
    add("Castings", gun, lathe(UP, 0, 0, [(0.30, 3.29), (0.50, 3.37), (0.54, 3.58), (0.46, 3.63), (0.40, 3.52), (0.0, 3.52)], sides=18))       # the bowl
    add("Castings", gun, lathe(UP, 0, 0, [(0.20, 1.70), (0.225, 1.74), (0.225, 1.86), (0.17, 1.905), (0.0, 1.905)], sides=12))                # the spreader's hub
    add("Knobs", black, lathe(UP, 0, 0, [(0.095, 1.89), (0.095, 1.98), (0.065, 2.005), (0.0, 2.005)], sides=8))
    for a in LEGS:
        top, d, t, out, length = leg(a)
        fr = Frame(top, d, up=out)
        add("Crowns", graph, chamfer(prism(fr, rect(0, 0, 0.47, 0.17), -0.12, 0.21), width=0.025))
        add("Pins", steel, v1.rod(tuple(top - t * 0.265), tuple(top + t * 0.265), 0.05, sides=8))
        for sg in (-1, 1):
            add("Tubes", alu, tube(top + t * sg * 0.14 + d * 0.10, top + t * sg * 0.14 + d * (CLAMP + 0.02), 0.056))
        add("Crowns", graph, chamfer(prism(fr, kit.rrect(0, 0, 0.49, 0.21, 0.05, 2), CLAMP - 0.16, CLAMP + 0.16), width=0.02))
        knob = Frame(top + d * CLAMP, out, up=t)
        add("Accent", orange, lathe(knob, 0, 0, [(0.13, 0.09), (0.13, 0.125), (0.0, 0.125)], sides=12))
        add("Knobs", black, lathe(knob, 0, 0, [(0.098, 0.115), (0.098, 0.19), (0.07, 0.22), (0.0, 0.22)], sides=8))
        add("Lower", steel, tube(top + d * (CLAMP - 0.10), top + d * (length - 0.12), 0.07))
        add("Feet", rubber, lathe(Frame(top + d * (length - 0.26), d, up=t), 0, 0, [(0.082, 0.0), (0.125, 0.06), (0.125, 0.17), (0.085, 0.27), (0.0, 0.285)], sides=10))
        add("Spreader", steel, v1.rod(tuple(polar(0.10, a, 1.80)), tuple(top + d * CLAMP - out * 0.07), 0.045, sides=6))
    # the tie-down under the bowl: a stem and a ribbed handle
    add("Lower", steel, tube((0, 0, 3.34), (0, 0, 3.05), 0.05))
    grip = [(0.0, 2.84), (0.10, 2.84), (0.125, 2.87)]
    for i in range(3):
        z = 2.90 + i * 0.075
        grip += [(0.125, z), (0.105, z + 0.015), (0.105, z + 0.045), (0.125, z + 0.06)]
    add("Knobs", black, lathe(UP, 0, 0, grip + [(0.09, 3.14), (0.0, 3.14)], sides=10))

    # ---- the fluid head: a ball in the bowl, a marked pan base, the body, a drum on each side
    add("Ball", black, lathe(UP, 0, 0, [(0.445, 3.56), (0.445, 3.66), (0.40, 3.70), (0.0, 3.70)], sides=18))
    add("PanBase", alu, lathe(UP, 0, 0, [(0.41, 3.68), (0.41, 3.80), (0.37, 3.825), (0.0, 3.825)], sides=24))
    body = [(-0.34, 3.80), (0.34, 3.80), (0.40, 3.94), (0.34, 4.19), (-0.34, 4.19), (-0.42, 4.00)]
    add("Head", graph, chamfer(prism(FA, body, -0.33, 0.33), width=0.03))
    add("Drum", black, lathe(FA, 0.0, TILT, [(0.30, 0.32), (0.30, 0.44), (0.27, 0.47), (0.11, 0.47), (0.11, 0.515), (0.08, 0.54), (0.0, 0.54)], sides=20))   # the drag dial, on the screen's side
    add("Rosette", steel, lathe(FF, 0.0, TILT, [(0.30, 0.32), (0.30, 0.40), (0.24, 0.44), (0.24, 0.51), (0.0, 0.51)], sides=20))
    add("Clamp", gun, chamfer(box(-0.21, 0.07, 0.50, 0.74, 3.885, 4.095, e=0.0), width=0.03))
    add("Knobs", black, lathe(FF, 0.07, 3.99, [(0.085, 0.73), (0.085, 0.80), (0.055, 0.83), (0.0, 0.83)], sides=8))

    # the platform, the sliding plate sized for the camcorder's body, its lock, a lit level facing the operator
    add("Platform", gun, chamfer(box(-0.66, 0.62, -0.31, 0.31, 4.17, 4.31, e=0.0), width=0.025))
    add("Plate", alu, chamfer(box(-0.55, 0.50, -0.25, 0.25, 4.30, 4.385, e=0.0), width=0.015))
    add("Pad", rubber, box(-0.47, 0.42, -0.19, 0.19, 4.375, SEAT, e=0.0))
    add("Knobs", black, lathe(FF, -0.38, 4.24, [(0.07, 0.30), (0.07, 0.385), (0.045, 0.41), (0.0, 0.41)], sides=8))
    add("Bezel", alu, lathe(FK, 0.0, 4.24, [(0.092, 0.65), (0.092, 0.684), (0.066, 0.684), (0.066, 0.668), (0.0, 0.668)], sides=14))
    add("Lit_Bubble", kit.flat(GREEN, 0.9), lathe(FK, 0.0, 4.24, [(0.058, 0.66), (0.058, 0.675), (0.0, 0.675)], sides=14))

    # the pan bar: back and down from the rosette to an orange ribbed grip
    b = (BAR_B - BAR_A).normalized()
    add("Bar", steel, tube(BAR_A - b * 0.10, BAR_A + b * 1.26, 0.045))
    fr = along(BAR_A + b * 1.20, b)
    prof = [(0.0, 0.0), (0.07, 0.0), (0.092, 0.03)]
    for i in range(7):
        x = 0.05 + i * 0.095
        prof += [(0.092, x), (0.092, x + 0.055), (0.078, x + 0.065), (0.078, x + 0.085)]
    add("Grip", orange, lathe(fr, 0, 0, prof + [(0.092, 0.72), (0.105, 0.75), (0.105, 0.78), (0.0, 0.78)], sides=12))
    add("Feet", rubber, lathe(fr, 0, 0, [(0.09, 0.775), (0.09, 0.80), (0.06, 0.825), (0.0, 0.825)], sides=12))

    # ---- a cable: down the rear leg under a strap, along its dolly arm under two clips, into the hub
    top, d, t, out, length = leg(CABLE)
    side = 0.098
    path = [top + d * (CLAMP + 0.05) + t * side, top + d * (length - 0.40) + t * side, polar(1.36, CABLE, ARM1 + 0.034, off=0.07), polar(0.36, CABLE, ARM1 + 0.034, off=0.07)]
    add("Cable", c.t(H.BLACK, 0.30, 0.75), v1.common.soft(kit.pipe(kit.fillet(path, 0.16, steps=4), 0.032, sides=6)))
    fr = Frame(top + d * 2.22, d, up=out)
    sg = 1.0 if fr.r.dot(t) > 0 else -1.0
    add("Strap", rubber, prism(fr, kit.rrect(sg * 0.035, 0.0, 0.31, 0.205, 0.08, 3), -0.05, 0.05))
    for r in (1.12, 0.72):
        add("Clips", alu, chamfer(prism(UP, turned(CABLE, [(r - 0.045, -0.015), (r + 0.045, -0.015), (r + 0.045, 0.155), (r - 0.045, 0.155)]), ARM1 - 0.01, ARM1 + 0.09), width=0.012))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    nx, ny, nz = p.N[..., 0], p.N[..., 1], p.N[..., 2]
    metal = H.part(p, "Tubes", "Lower", "Bar", "Pins", "Axles", "Spreader", "Plate", "PanBase", "Rosette", "DollyHub", "Clips", "Bezel")

    # what things are made of
    tubes = H.part(p, "Tubes", "Lower", "Bar", "Spreader")                             # polished tube, painted by what it mirrors: a dark underside, a line of sky
    p.colour[tubes] = p.colour[tubes] * (0.80 + 0.20 * np.clip(nz[tubes] + 0.35, 0.0, 1.0))[:, None]
    jp.brushed(p, H.part(p, "Plate", "Clips"), axis=0, amount=0.08)
    p.vary(H.part(p, "Head", "Platform", "Crowns", "Castings", "Dolly", "Clamp"), 0.03, 0.6, seed=4)
    # the pan base: a mark every ten degrees, a long one every thirty
    base = H.part(p, "PanBase") & (np.abs(nz) < 0.3)
    if base.any():
        deg = np.degrees(np.arctan2(y, x))
        near = lambda step: np.abs((deg / step + 0.5) % 1.0 - 0.5) * step               # noqa: E731
        p.fill(base & (((near(10.0) < 0.9) & (z > 3.745)) | (near(30.0) < 1.3)) & (z > 3.70) & (z < 3.79), (0.10, 0.10, 0.13))
    # the drums: a knurled rim; the drag dial's face carries its steps and one orange index
    rim = H.part(p, "Drum", "Rosette") & (np.abs(ny) < 0.45)
    ang = np.degrees(np.arctan2(z - TILT, x))
    rad = np.hypot(z - TILT, x)
    knurl = rim & (((ang / 9.0) % 1.0) < 0.5)
    p.colour[knurl] = p.colour[knurl] * 0.62
    face = H.part(p, "Drum") & (ny < -0.8) & (rad > 0.135) & (rad < 0.255)
    step = np.abs((ang / 30.0 + 0.5) % 1.0 - 0.5) * 30.0
    p.fill(face & (step < 3.0) & (rad > 0.20), (0.72, 0.74, 0.80))
    p.fill(face & (np.abs(ang - 90.0) < 7.0), (1.0, 0.50, 0.10))
    # the platform: a scale along each side for the sliding plate
    side = H.part(p, "Platform") & (np.abs(ny) > 0.8) & (z > 4.25) & (z < 4.295) & (np.abs(x) < 0.52)
    p.fill(side & (((x / 0.08) % 1.0) < 0.22), (0.78, 0.80, 0.86))
    p.fill(side & (np.abs(x) < 0.012) & (z > 4.235), (1.0, 0.50, 0.10))
    # the dolly's arms: a channel down the middle of each
    top = H.part(p, "Dolly") & (nz > 0.8)
    for a in LEGS:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        u, w = x * ca + y * sa, -x * sa + y * ca
        groove = top & (u > 0.52) & (u < 1.34) & (np.abs(w) < 0.034)
        p.colour[groove] = p.colour[groove] * 0.55
    # the wheels: a grey hub in a black tyre
    wheels = H.part(p, "Wheels")
    for k in range(3):
        s, h, axle, mids = castor(k)
        for m in mids:
            rel = p.P - np.array(m)
            ax = rel @ np.array(axle)
            r = np.linalg.norm(rel - ax[..., None] * np.array(axle), axis=-1)
            mine = wheels & (np.abs(ax) < 0.06) & (r < 0.25)
            p.fill(mine & (r < 0.125) & (np.abs(ax) > 0.03), (0.58, 0.60, 0.66))
            p.fill(mine & (r < 0.045) & (np.abs(ax) > 0.03), (0.20, 0.21, 0.24))
    # the plate's pad: fine ribs across, so it reads as rubber and not as a hole
    jp.ribs(p, H.part(p, "Pad") & (nz > 0.8), axis=0, pitch=0.06, colour=(0.24, 0.25, 0.29), amount=0.35)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.75, light=0.22, edge=0.11)
    p.edges(0.016, 0.18, mask=metal)
    jp.gloss(p, H.part(p, "Tubes", "Lower", "Bar"), (0.25, -0.45, 0.85), power=10.0, amount=0.22)
    jp.gloss(p, H.part(p, "Grip", "Pedals", "Accent"), (0.2, -0.4, 0.9), power=8.0, amount=0.18)

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    p.spill(H.part(p, "Lit_Bubble"), (0.65, 1.0, 0.35), radius=0.22, amount=0.35, onto=~lit & H.part(p, "Platform", "Bezel", "Head"), points=60)
