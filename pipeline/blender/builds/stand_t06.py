"""Camera stand tier 6 (C77): the wooden portrait tripod for the instant camera.

The instant camera is cream enamel with a stripe of four colours, and it prints. Its stand is the
kind a seaside portrait photographer had: three honey-coloured wooden legs, each two slats that
close on a sliding lower slat under a brass wing-nut clamp and end in a brass shoe; a cream
enamel crown where they hinge, with the camera's own stripe running round it; a brass tilt head
with a turned wooden handle and a cream platform cut to this camera's base; a leather strap round
the legs so they cannot splay; and, between the two front legs, a cord with three fresh prints
pegged up to dry.

What matters, in order: the wooden tripod with its crown and stripe (the silhouette, and whose
stand it is), the prints on their cord (the thing a player remembers), the brass (its age and worth).

The camera looks along +X and sits on the platform, its bottom centre at ATTACH["Camera"]; its
print slot faces forward over the platform's open front edge. The stand does not include the camera.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-06-v1", "STAND06", 4.3
HONEY, CREAM, BRASS, LEATHER, PAPER, CORD, GRIP = (H.X[i] for i in range(7))
STRIPE = [(244, 74, 138), (126, 88, 236), (58, 142, 244), (40, 206, 182)]      # the camera's stripe: pink, violet, blue, teal
ZC = 4.20                                                        # the platform's top: the camera's underside
CAMX = 0.25                                                      # the camera's origin stands this far forward, so its base is centred on the column
ZT, R0, R1 = 3.30, 0.50, 2.02                                    # a leg's hinge (height, radius) and its foot's radius
LEN = math.hypot(R1 - R0, ZT)
ANGLES = (60.0, 180.0, 300.0)                                    # two legs forward, one back: the front stays open
S1, BW = 3.535, 0.046                                            # the crown's stripe: its top, a band's height
STRAP = 1.22                                                     # the strap's height
CORDZ, CORDY, SAG = 2.12, 0.40, 0.12                             # the cord: its height at the legs, where it levels out, how far it sags
PW, PH, PIC = 0.46, 0.56, 0.19                                   # a print: width, height, half its picture
PHOTOS = [(-0.53, 6.0, 0.0), (0.0, -4.0, 0.007), (0.53, 5.0, 0.0)]   # each print: where along the cord (y), how it hangs (degrees), how far forward
ATTACH = {"Camera": dict(at=(CAMX, 0.0, ZC), yaw=0.0, note="the camera's bottom centre; it looks along +X")}
WITH = [dict(slug="camera-tier-06-v10", attach="Camera")]
WEIGHTS = {"Photos": 3.0, "Crown": 1.5, "Platform": 0.9, "Legs": 0.9, "Strap": 1.2, "Brass_Shoes": 0.7, "Pegs": 1.2}
INFO = dict(tier=6, name="Portrait tripod", category="camera stand", camera="camera-tier-06-v10",
            notes="Wooden tripod with a cream crown carrying the camera's stripe, a brass tilt head and three prints on a cord.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.5, -0.4, 1.3))]
VIEWS_WITH = VIEWS


def leg(deg):
    """A leg's drawing frame: d runs down the leg from its hinge, y across it, -x outwards."""
    a = math.radians(deg)
    top, foot = Vector((R0 * math.cos(a), R0 * math.sin(a), ZT)), Vector((R1 * math.cos(a), R1 * math.sin(a), 0.0))
    return Frame(top, foot - top, up=(-math.sin(a), math.cos(a), 0.0))


def at_height(deg, z, out=0.0):
    """The point on a leg's centre line at height z, moved `out` away from the tripod's axis."""
    a = math.radians(deg)
    r = R0 + (R1 - R0) * (ZT - z) / ZT + out
    return (r * math.cos(a), r * math.sin(a), z)


def photo_frame(y, roll, dx):
    """A print hanging from the cord at y: the frame's origin is the middle of its top edge; it faces +X."""
    end = at_height(60.0, CORDZ)[1]
    z = CORDZ - SAG * min(1.0, (end - abs(y)) / (end - CORDY)) - 0.02
    s = math.sin(math.radians(roll))
    return Frame((0.585 + dx, y, z), (1, 0, 0), up=(0, s, math.cos(math.radians(roll))))


def make():
    c = H.Asset(MOD)
    add = c.add
    honey, honey_d = c.t(HONEY, 0.40, 0.90), c.t(HONEY, 0.22, 0.70)
    cream = c.t(CREAM, 0.40, 0.84)
    brass, brass_d = c.t(BRASS, 0.38, 0.90), c.t(BRASS, 0.22, 0.70)

    # the legs: two slats that close on a sliding lower slat; a brass clamp with a wing nut; a brass shoe
    for deg in ANGLES:
        fr = leg(deg)
        for sy in (-1, 1):
            add("Legs", honey, chamfer(kit.loft(fr, [(rect(0, sy * 0.21, 0.12, 0.15), -0.06), (rect(0, sy * 0.14, 0.11, 0.12), 0.56 * LEN)]), width=0.012))
        add("Legs", honey_d, chamfer(kit.loft(fr, [(rect(0, 0, 0.08, 0.17), 0.44 * LEN), (rect(0, 0, 0.07, 0.12), LEN - 0.13)]), width=0.012))
        add("Brass_Lug", brass_d, prism(fr, rect(0, 0, 0.15, 0.30), -0.16, 0.08))
        add("Brass_Bolt", brass, v1.rod(fr.p(0, -0.33, 0.0), fr.p(0, 0.33, 0.0), 0.045, sides=10))
        for sy in (-1, 1):                                                # the hinge bolt's nuts
            add("Brass_Nut", brass, lathe(Frame(fr.p(0, sy * 0.275, 0.0), fr.u * sy), 0, 0, [(0.078, 0.0), (0.078, 0.05), (0.05, 0.065), (0.0, 0.065)], sides=6))
        dc = 0.50 * LEN
        add("Brass_Clamp", brass, chamfer(prism(fr, rect(0, 0, 0.17, 0.48), dc - 0.06, dc + 0.06), width=0.015))
        o = fr.p(-0.08, 0, dc)
        add("Brass_Nut", brass, lathe(Frame(o, -fr.r), 0, 0, [(0.05, -0.01), (0.05, 0.065), (0.0, 0.065)], sides=10))
        wing = [(-0.03, 0.0), (-0.12, 0.035), (-0.145, 0.115), (-0.085, 0.125), (-0.035, 0.055), (0.035, 0.055), (0.085, 0.125), (0.145, 0.115), (0.12, 0.035), (0.03, 0.0)]
        add("Brass_Nut", brass, prism(Frame(o - fr.r * 0.045, fr.u, up=-fr.r), wing, -0.017, 0.017))
        add("Brass_Shoes", brass_d, lathe(fr, 0, 0, [(0.0, LEN - 0.38), (0.10, LEN - 0.38), (0.115, LEN - 0.36), (0.115, LEN - 0.17), (0.08, LEN - 0.12), (0.0, LEN)], sides=10))

    # the crown: cream enamel, the stripe round its side (painted), a brass cap
    add("Crown", cream, lathe(UP, 0, 0, [(0.0, 3.15), (0.30, 3.17), (0.57, 3.25), (0.62, 3.33), (0.62, 3.555), (0.56, 3.62), (0.0, 3.62)], sides=40))
    for z0 in (S1 - 4 * BW - 0.027, S1 + 0.002):                          # a brass band above and below the stripe
        add("Brass_Bands", brass, ring(UP, kit.ngon(0, 0, 0.648, 40), kit.ngon(0, 0, 0.60, 40), z0, z0 + 0.025))
    add("Brass_Head", brass, lathe(UP, 0, 0, [(0.44, 3.60), (0.44, 3.655), (0.21, 3.675), (0.21, 3.74), (0.13, 3.77), (0.13, 3.90), (0.25, 3.93), (0.25, 4.00), (0.0, 4.00)], sides=20))
    add("Brass_Knob", brass, lathe(Frame((0.0, -0.19, 3.71), (0, -1, 0)), 0, 0, [(0.045, -0.03), (0.045, 0.08), (0.085, 0.10), (0.085, 0.17), (0.06, 0.19), (0.0, 0.19)], sides=10))

    # the tilt head: a brass yoke, a barrel through it, a lock knob, a turned wooden handle
    side = Frame((0, 0, 0), (0, -1, 0))
    cheek = [(-0.17, 3.985), (0.17, 3.985), (0.17, 4.08), (0.10, 4.15), (-0.10, 4.15), (-0.17, 4.08)]
    add("Brass_Yoke", brass, chamfer(prism(side, cheek, 0.20, 0.28), width=0.012), chamfer(prism(side, cheek, -0.28, -0.20), width=0.012))
    add("Brass_Barrel", brass_d, v1.rod((0.0, -0.31, 4.07), (0.0, 0.31, 4.07), 0.07, sides=10))
    add("Brass_Block", brass_d, box(-0.30, 0.30, -0.19, 0.19, 4.03, ZC - 0.08, e=0.015))
    add("Brass_Knob", brass, lathe(Frame((0.0, -0.275, 4.07), (0, -1, 0)), 0, 0, [(0.05, 0.0), (0.05, 0.07), (0.14, 0.09), (0.14, 0.17), (0.11, 0.20), (0.0, 0.20)], sides=12))
    s, e = Vector((-0.26, 0.10, 4.065)), Vector((-1.68, 0.44, 3.50))
    d = (e - s).normalized()
    add("Brass_Stem", brass, v1.rod(s, s + d * 0.92, 0.04, sides=8))
    add("Brass_Stem", brass, lathe(Frame(s + d * 0.80, d), 0, 0, [(0.062, 0.0), (0.062, 0.09), (0.0, 0.09)], sides=10))
    add("Grip", c.t(GRIP, 0.40, 0.90), lathe(Frame(s + d * 0.86, d), 0, 0, [(0.05, 0.0), (0.078, 0.07), (0.088, 0.30), (0.068, 0.52), (0.09, 0.61), (0.07, 0.68), (0.0, 0.70)], sides=10))

    # the platform: cream, cut to the camera's base; a brass rail behind and at the sides, open in front for the print
    add("Platform", cream, chamfer(prism(UP, kit.rrect(-0.02, 0, 1.64, 1.74, 0.10, 3), ZC - 0.09, ZC), width=0.02))
    add("Brass_Rail", brass, box(-0.80, -0.735, -0.80, 0.80, ZC - 0.012, ZC + 0.075, e=0.012))
    for sy in (-1, 1):
        add("Brass_Rail", brass, box(-0.745, 0.12, sy * 0.82 - 0.03, sy * 0.82 + 0.03, ZC - 0.01, ZC + 0.07, e=0.012))
    add("Brass_Screw", brass, lathe(UP, 0.48, 0, [(0.0, 4.02), (0.13, 4.02), (0.15, 4.04), (0.15, 4.085), (0.05, 4.095), (0.05, ZC - 0.08)], sides=14))

    # the strap round the legs: across each leg's face, straight between them; a brass buckle in front
    inner, outer = [], []
    for deg in ANGLES:
        a = math.radians(deg)
        r = R0 + (R1 - R0) * (ZT - STRAP) / ZT + 0.028
        for k in (-1, 1):
            for line, rr in ((inner, r), (outer, r + 0.035)):
                line.append((rr * math.cos(a) - k * 0.115 * math.sin(a), rr * math.sin(a) + k * 0.115 * math.cos(a)))
    add("Strap", c.t(LEATHER, 0.40, 0.90), ring(UP, outer, inner, STRAP - 0.075, STRAP + 0.075))
    bx = (R0 + (R1 - R0) * (ZT - STRAP) / ZT + 0.063) * 0.5 - 0.115 * math.sin(math.radians(60))        # the strap's front run is at this x
    bf = Frame((bx + 0.012, 0.0, STRAP), (1, 0, 0))
    add("Brass_Buckle", brass, ring(bf, rect(0.20, 0, 0.26, 0.25), rect(0.20, 0, 0.16, 0.15), 0.0, 0.04))
    add("Brass_Buckle", brass, prism(bf, rect(0.20, 0, 0.20, 0.035), 0.012, 0.05))
    add("StrapEnd", c.t(LEATHER, 0.50, 0.95), prism(bf, [(-0.30, -0.065), (0.06, -0.065), (0.06, 0.065), (-0.30, 0.065), (-0.36, 0.0)], 0.004, 0.03))
    add("StrapLoop", c.t(LEATHER, 0.30, 0.75), prism(bf, rect(-0.16, 0, 0.07, 0.19), -0.005, 0.045))

    # the cord between the two front legs, and three prints pegged to it
    cord = c.t(CORD, 0.40, 0.90)
    pts = [at_height(300.0, CORDZ), (0.56, -CORDY, CORDZ - SAG), (0.56, CORDY, CORDZ - SAG), at_height(60.0, CORDZ)]
    for k, (a, b) in enumerate(zip(pts, pts[1:])):                        # the level run a little thinner, so no facets share a plane at the bends
        add("Cord", cord, v1.rod(a, b, 0.018 if k == 1 else 0.022, sides=6))
    for deg in (60.0, 300.0):                                             # two turns round each leg
        fr = leg(deg)
        dd = (ZT - CORDZ) / ZT * LEN
        add("Cord", cord, prism(fr, rect(0, 0, 0.15, 0.50), dd - 0.045, dd + 0.045))
    for spot in PHOTOS:
        pf = photo_frame(*spot)
        add("Photos", c.t(PAPER, 0.55, 0.98), prism(pf, rect(0, -PH / 2, PW, PH), -0.009, 0.009))
        add("Pegs", honey, chamfer(prism(pf, [(-0.04, 0.11), (0.04, 0.11), (0.033, -0.10), (-0.033, -0.10)], -0.05, 0.035), width=0.008))
    return c.done()


def pictures(p, mask):
    """What the three prints show: our own small pictures, drawn by position in each print's frame."""
    x = p.P[..., 0]
    front = mask & (p.N[..., 0] > 0.5)
    back = mask & (p.N[..., 0] < -0.5)
    for i, spot in enumerate(PHOTOS):
        fr = photo_frame(*spot)
        u, v, _ = p.plane(fr)
        p.fill(back & (np.abs(u) < PW / 2 - 0.035) & (v < -0.035) & (v > -PH + 0.035), (0.25, 0.24, 0.27))    # a print's dark back in its paper frame
        v = v + 0.04 + PIC                                               # measured from the picture's middle
        m = front & (np.abs(u) < PIC) & (np.abs(v) < PIC)
        if not m.any():
            continue
        uu, vv = u[m] * 0.148 / PIC, v[m] * 0.148 / PIC                  # the pictures are drawn on a square of half-side 0.148
        if i == 0:                                                       # a sun going down behind two hills
            col = np.array([1.0, 0.72, 0.46])[None, :] + (vv / 0.148)[:, None] * np.array([-0.06, -0.18, 0.10])[None, :]
            sun = np.hypot(uu - 0.03, vv - 0.01) < 0.062
            col[sun] = (1.0, 0.93, 0.50)
            hill = vv < -0.045 - 0.9 * (uu + 0.06) ** 2
            col[hill] = (0.24, 0.66, 0.52)
            hill2 = vv < -0.085 + 0.25 * (uu - 0.10)
            col[hill2] = (0.16, 0.52, 0.46)
        elif i == 1:                                                     # the stripe as a rainbow in a pale sky
            col = np.tile(np.array([0.80, 0.92, 0.98]), (len(uu), 1))
            r = np.hypot(uu, vv + 0.09)
            for k, rgb in enumerate(STRIPE):
                band = (r < 0.205 - 0.03 * k) & (r >= 0.175 - 0.03 * k) & (vv > -0.09)
                col[band] = np.array(rgb) / 255.0
            cloud = (np.hypot((uu + 0.115) / 1.5, vv + 0.095) < 0.035) | (np.hypot((uu - 0.115) / 1.5, vv + 0.095) < 0.035)
            col[cloud] = (1.0, 1.0, 1.0)
        else:                                                            # a heart on teal
            col = np.tile(np.array([0.18, 0.78, 0.72]), (len(uu), 1))
            a, b = uu / 0.085, (vv + 0.012) / 0.085
            heart = (a * a + b * b - 1) ** 3 - a * a * b ** 3 < 0
            col[heart] = (0.98, 0.34, 0.56)
        col = col * (0.90 + 0.14 * (vv / 0.148))[:, None]                # a print's soft fall of light
        p.colour[m] = np.clip(col, 0, 1)


def paint(p, c):
    z, nz = p.P[..., 2], p.N[..., 2]
    H.wood(p, H.part(p, "Legs"), axis=2, seed=5, lines=3.0, strength=0.45)
    H.wood(p, H.part(p, "Grip", "Pegs"), axis=0, seed=8, lines=4.0, strength=0.4)
    p.vary(H.part(p, "Crown", "Platform"), 0.02, 0.8, seed=3, warm=0.05)
    top = H.part(p, "Platform") & (nz > 0.7)                              # a cork pad where the camera sits
    px, py = np.abs(p.P[..., 0] + 0.02), np.abs(p.P[..., 1])
    pad = top & (np.maximum(px - 0.52, 0) ** 2 + np.maximum(py - 0.58, 0) ** 2 < 0.10 ** 2)
    p.fill(pad, (0.72, 0.58, 0.42))
    p.vary(pad, 0.06, 0.5, seed=9, warm=0.04)
    crown = H.part(p, "Crown")
    for k, rgb in enumerate(STRIPE):                                     # the camera's stripe, round the crown
        band = crown & (np.abs(nz) < 0.5) & (z <= S1 - k * BW) & (z > S1 - (k + 1) * BW)
        p.fill(band, tuple(v / 255.0 for v in rgb))
    strap = H.part(p, "Strap", "StrapEnd", "StrapLoop")
    p.vary(strap, 0.05, 0.25, seed=4, warm=0.05)
    band = H.part(p, "Strap") & (np.abs(nz) < 0.5)
    if band.any():                                                       # two rows of pale stitches
        ang = np.arctan2(p.P[..., 1], p.P[..., 0]) * 1.5
        dash = ((ang / 0.05) % 1.0) < 0.55
        row = (np.abs(np.abs(z - STRAP) - 0.052) < 0.007)
        p.fill(band & row & dash, (0.93, 0.84, 0.66), 0.85)
    brass = H.part(p, "Brass*")
    if brass.any():                                                      # polished: bright where it looks up, a darker flank
        k = np.clip(0.5 + 0.5 * nz[brass], 0, 1)
        p.colour[brass] = np.clip(p.colour[brass] * (0.80 + 0.22 * k)[:, None], 0, 1)
    jp.ribs(p, H.part(p, "Brass_Knob", "Brass_Screw") & (np.abs(nz) < 0.6) & (z > 3.9), axis=0, pitch=0.035, colour=(0.42, 0.28, 0.08), amount=0.45)
    pictures(p, H.part(p, "Photos"))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.edges(0.016, 0.34, mask=brass)
    jp.gloss(p, brass, (0.35, -0.40, 0.85), power=12.0, amount=0.22)
    jp.gloss(p, H.part(p, "Crown"), (0.35, -0.40, 0.85), power=18.0, amount=0.12, colour=(1.0, 1.0, 1.0))
