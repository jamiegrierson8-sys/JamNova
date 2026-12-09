"""Chair tier 1 (C77): the hand-me-down kitchen chair that goes with the starter desk.

The starter desk is a cheap pine table with a red lamp. Its chair came from the kitchen: honest
pine, tapered legs with a stretcher, a ladder back whose top rail has a heart cut through it (the
one thing a player remembers), and a red gingham cushion tied to the back posts.

What matters, in order: the heart rail and the ladder back (the silhouette), the gingham cushion
(the colour, and the lamp's red again), the pine.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, prism, rect, ring, soft, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-01-v1", "CHAIR01", 5.1
RED, CREAM = H.X[0], H.X[1]
SEAT = 1.92                                                     # the top of the seat board
W, D0, D1 = 2.36, -1.08, 1.12                                   # the seat: width, back edge, front edge
LX, LYF, LYB = 0.96, 0.90, -0.92                                # where the legs meet the seat
TOPZ = 5.0
WEIGHTS = {"Cushion": 1.5, "Rail": 1.2, "Seat": 0.9, "Legs": 0.7, "Stretch": 0.6}
ATTACH = {"Seat": dict(at=(0.0, 0.05, 2.12), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=1, name="Kitchen chair", category="chair", desk="desk-tier-01-v3",
            notes="Pine ladder-back with a heart rail and a tied gingham cushion.")
WITH = [dict(slug="desk-tier-01-v3", at=(0.0, 2.75, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)), ("above", (0.25, 0.6, 1.3))]


def rake(z):
    """How far back a back post leans at height z."""
    t = max(0.0, (z - SEAT) / (TOPZ - SEAT))
    return LYB - 0.34 * t ** 1.3


def heart(cx, cy, s):
    """A heart's outline, s across, about (cx, cy)."""
    out = []
    for k in range(48):
        t = 2 * math.pi * k / 48
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        out.append((cx - x * s / 32, cy + (y + 2.5) * s / 32))
    return out


def make():
    c = H.Asset(MOD)
    add = c.add
    pine, pine_d, pine_l = c.t(H.PINE, 0.30, 0.80), c.t(H.PINE, 0.14, 0.56), c.t(H.PINE, 0.42, 0.92)

    # the seat: a board with rounded front corners, dished a little by its chamfer
    add("Seat", pine, chamfer(prism(UP, kit.rrect(0, (D0 + D1) / 2, W, D1 - D0, 0.22, 3), SEAT - 0.17, SEAT), width=0.04))
    for sx in (-1, 1):                                                   # an apron under it
        add("Apron", pine_d, box(sx * LX - 0.05, sx * LX + 0.05, LYB, LYF, SEAT - 0.47, SEAT - 0.16, e=0.0))
    for y in (LYB, LYF):
        add("Apron", pine_d, box(-LX, LX, y - 0.05, y + 0.05, SEAT - 0.42, SEAT - 0.16, e=0.0))

    # legs: square, tapered to the floor, splayed a little
    for sx in (-1, 1):
        add("Legs", pine_d, chamfer(kit.loft(UP, [(rect(sx * (LX + 0.07), LYF + 0.07, 0.19, 0.19), 0.0), (rect(sx * LX, LYF, 0.30, 0.30), SEAT - 0.30), (rect(sx * LX, LYF, 0.30, 0.30), SEAT - 0.01)]), width=0.02))
        # a back leg and its post are one stick: down to the floor, up to the rail, leaning back
        secs = [(rect(sx * (LX + 0.05), LYB - 0.10, 0.20, 0.20), 0.0), (rect(sx * LX, LYB, 0.30, 0.30), SEAT - 0.30), (rect(sx * LX, LYB, 0.30, 0.30), SEAT + 0.05)]
        for z in (2.9, 3.8, 4.5, TOPZ - 0.08):
            w = 0.30 - 0.08 * (z - SEAT) / (TOPZ - SEAT)
            secs.append((rect(sx * LX, rake(z), w, w), z))
        add("Posts", pine_d, chamfer(kit.loft(UP, secs), width=0.02))
        add("Posts", pine_l, kit.lathe(UP, sx * LX, rake(TOPZ - 0.08), [(0.10, TOPZ - 0.10), (0.15, TOPZ - 0.03), (0.15, TOPZ + 0.04), (0.09, TOPZ + 0.11), (0.0, TOPZ + 0.12)], sides=10))
        add("Stretch", pine_d, box(sx * (LX + 0.03) - 0.055, sx * (LX + 0.03) + 0.055, LYB - 0.04, LYF + 0.03, 0.62, 0.80, e=0.015))
    add("Stretch", pine_d, box(-LX, LX, -0.065, 0.065, 0.64, 0.78, e=0.015))

    # the back: two plain slats and the heart rail, each bowed away from the sitter
    def slat(z0, z1, thick=0.10, bow=0.14):
        zm, n = (z0 + z1) / 2, 9
        xs = [-(LX - 0.02) + 2 * (LX - 0.02) * i / (n - 1) for i in range(n)]
        y = lambda x: rake(zm) - bow * (1 - (x / LX) ** 2)                 # noqa: E731
        outline = [(x, y(x) - thick / 2) for x in xs] + [(x, y(x) + thick / 2) for x in reversed(xs)]
        return chamfer(prism(UP, outline, z0, z1), width=0.018)
    add("Slats", pine, slat(2.72, 3.06), slat(3.42, 3.76))
    # the heart rail: flat, leaning with the posts; its outline and the heart are paired point for point
    zc, n = 4.47, 40
    lean = math.atan2(rake(4.2) - rake(4.8), 0.6)
    fr = Frame((0.0, rake(zc) - 0.02, zc), (0.0, math.cos(lean), math.sin(lean)), up=(0.0, -math.sin(lean), math.cos(lean)))
    hw = LX + 0.10
    plate = [(-hw, -0.30), (hw, -0.30)] + [(hw - 2 * hw * i / 12, 0.36 + 0.16 * (1 - (1 - 2 * i / 12) ** 2)) for i in range(13)]      # an arched top
    outer, inner = H.by_angle(plate, n), H.by_angle(heart(0.0, -0.02, 0.50), n)
    add("Rail", pine, chamfer(ring(fr, outer, inner, -0.06, 0.06), width=0.016))

    # the cushion: a soft pad on the seat, tied to the back posts
    pad = kit.rrect(0, 0.10, W - 0.34, 1.86, 0.30, 4)
    c.soft("Cushion", c.t(CREAM, 0.45, 0.95), soft.cushion(UP, pad, SEAT - 0.01, SEAT + 0.20, back=0.06, front=0.10, bulge=0.045, n=32, levels=1, convex=True))
    ribbon, ribbon_d = c.t(RED, 0.45, 0.90), c.t(RED, 0.30, 0.75)
    for sx in (-1, 1):
        x, y = sx * LX, rake(SEAT + 0.13)
        add("Ties", ribbon, ring(UP, rect(x, y, 0.36, 0.36), rect(x, y, 0.26, 0.26), SEAT + 0.09, SEAT + 0.17))
        add("Ties", ribbon, v1.rod((sx * (LX - 0.15), y + 0.15, SEAT + 0.13), (sx * (LX - 0.42), 0.10 - 0.86, SEAT + 0.10), 0.03, sides=6))
        # a bow behind the post: a knot, two loops, two tails
        fr = Frame((x, y - 0.17, SEAT + 0.13), (0, -1, 0))
        loop = [(-0.02, 0.03), (0.10, 0.11), (0.21, 0.10), (0.25, 0.0), (0.21, -0.09), (0.10, -0.10), (-0.02, -0.03)]
        add("Ties", ribbon, chamfer(prism(fr, loop, 0.0, 0.05), width=0.012), chamfer(prism(fr, [(-a, b) for a, b in reversed(loop)], -0.006, 0.044), width=0.012))
        add("Ties", ribbon_d, chamfer(prism(fr, rect(0, 0, 0.10, 0.12), -0.014, 0.075), width=0.012))
        for dx, dz, d in ((0.13, -0.38, 0.006), (-0.09, -0.44, 0.014)):
            add("Ties", ribbon_d, prism(fr, [(-0.035, -0.02), (0.035, -0.02), (dx + 0.06, dz), (dx - 0.01, dz + 0.05), (dx - 0.07, dz - 0.02)], d, d + 0.024))
    return c.done()


def paint(p, c):
    cushion = H.part(p, "Cushion")
    H.wood(p, H.part(p, "Seat"), axis=1, seed=3)
    H.wood(p, H.part(p, "Slats", "Rail", "Apron"), axis=0, seed=8)
    H.wood(p, H.part(p, "Legs", "Posts"), axis=2, seed=5, lines=3.5)
    H.wood(p, H.part(p, "Stretch"), axis=1, seed=6, lines=3.5)
    seat = H.part(p, "Seat") & p.facing((0, 0, 1), 0.8)
    for y in (-0.36, 0.38):                                               # three boards make the seat
        jp.seam(p, seat, p.P[..., 0], y, width=0.012, depth=0.40)
    if cushion.any():                                                     # gingham: red where two stripes cross, pink where one runs
        P = p.P[cushion]
        pitch = 0.30
        a = (np.floor(P[:, 0] / pitch + 0.25) % 2).astype(bool)
        b = (np.floor(P[:, 1] / pitch) % 2).astype(bool)
        cream, pink, red = np.array([0.97, 0.94, 0.86]), np.array([0.93, 0.50, 0.44]), np.array([0.80, 0.16, 0.14])
        col = np.where((a & b)[:, None], red, np.where((a | b)[:, None], pink, cream))
        thread = 0.94 + 0.10 * jp.noise(P * np.array([1.0, 6.0, 1.0]), 0.02, 3)       # the weave, faint
        p.colour[cushion] = np.clip(col * thread[:, None], 0, 1)
    H.jobs(p, c, "colour")
    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
