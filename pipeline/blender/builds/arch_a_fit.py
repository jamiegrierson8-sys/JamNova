"""Architectural study A, "The Clubhouse" (C82): the FIT. What fills the shell's openings and what
stands above head height, drawn in the shell's coordinates (`arch_a_shell`) at the same pivot:

- the window: a big octagon, turned a little off true, in a thick mustard frame with a chunky
  honey cross, its glass painted as sky;
- the entrance: an oversized tomato-red plank door (MOVING, on its hinge) with charcoal iron
  straps and a ring pull, in a crooked mustard frame whose lintel falls towards the back;
- the lean-to roof: a plate on the back wall's posts, exposed rafters with chamfered tails
  projecting over the room, a purlin on struts, and a few wide cooler-teal roof boards with
  sky between them (a roofline, not a ceiling).
"""
import math
import random
import sys

import numpy as np
from mathutils import Vector

import arch_a_shell as S
import props_v1 as H
from props_v1 import Frame, jp, kit, lathe, prism, rect, ring
from arch_a_shell import BACK, LEFT, DOOR, HONEY, TEAL, MUSTARD, TOMATO, IRON, SKY, ROOFT, timber, octagon

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "arch-study", "arch-a-fit-v1", "ARCHAF", 24.0
TEXTURE = 1024

# the door leaf: in the left wall's drawing plane, hinged on its front edge, swinging into the room
HINGE = (-14.32, 7.42, 0.0)
LEAF_D = (-1.05, -0.42)                 # the leaf's depth in the wall (LEFT frame d), room face at -0.42
SLOPE = 0.42                            # the roof's fall towards the room, per stud
MOVING = {"Door": dict(parts=["Leaf_*"], at=HINGE, axis=(0, 0, -1), open=75, range=(0, 95),
                       note="the plank door; hinged at its front edge, opens into the room (+X)")}
WEIGHTS = {"Win_Frame": 1.4, "Win_Cross": 1.3, "Win_Liner": 0.5, "Win_Pane": 1.2, "Door_*": 1.2, "Leaf_*": 1.5,
           "Roof_Board": 0.45, "Sign": 3.0, "Sign_Rod": 0.5, "Roof_Rafter": 0.8, "Roof_Plate": 0.6, "Roof_Purlin": 0.8, "Roof_Strut": 0.7}
INFO = dict(name="Architectural study A: the Clubhouse, fit", category="architecture study",
            notes="Placed with arch-a-shell-v1 at one pivot. The door is a moving part (Door): hinge axis vertical at (-14.32, 7.42).")
WITH = [dict(slug="desk-tier-05-v3", at=(6.0, 21.95, 0.0))]
VIEWS = S.VIEWS
CENTRE, RADIUS = S.CENTRE, S.RADIUS


def make():
    c = H.Asset(MOD)
    window(c)
    door(c)
    roof(c)
    sign(c)
    return c.done()


# ------------------------------------------------------------------ the name board
SIGN = Frame((-7.6, 23.5, 18.15), (0, -1, 0), up=(math.sin(math.radians(2.5)), 0, math.cos(math.radians(2.5))))


def sign(c):
    """A scrap board hung from the roof plate on two iron rods, CLUBHOUSE painted on it by hand."""
    c.add("Sign", c.t(H.X[8], 0.45, 0.80), prism(SIGN, rect(0, 0, 8.6, 2.0), -0.35, 0.0))
    for sx in (-3.2, 3.2):
        p0 = SIGN.p(sx, 0.7, -0.17)
        c.add("Sign_Rod", kit.flat(IRON, 0.4, top=0.1), H.v1.rod(tuple(p0), (p0.x, p0.y, 21.0), 0.1, sides=6))
    c.picture("colour", "Sign", SIGN, 0.0, 0.0, 8.6, 2.0, "sign", depth=0.0, tol=0.06)


# ------------------------------------------------------------------ the window
def window(c):
    mustard = c.t(MUSTARD, 0.40, 0.66, top=0.12)
    x, z, t = S.WIN_X, S.WIN_Z, S.WIN_TURN
    c.add("Win_Frame", mustard, ring(BACK, octagon(5.0, x, z, t), octagon(3.5, x, z, t), -0.4, 1.15))
    c.add("Win_Liner", c.t(MUSTARD, 0.20, 0.40), ring(BACK, octagon(4.2, x, z, t), octagon(3.7, x, z, t), -1.9, -0.3))
    c.add("Win_Pane", kit.flat(SKY, 0.6), prism(BACK, octagon(3.85, x, z, t), -1.02, -0.92))
    honey = c.t(HONEY, 0.40, 0.75, top=0.1)
    for a in (t - 22.5, t + 67.5):                        # a chunky cross, square to the octagon's flats
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        bar = [(x + u * ca - v * sa, z + u * sa + v * ca) for u, v in ((-3.85, -0.5), (3.85, -0.5), (3.85, 0.5), (-3.85, 0.5))]
        c.add("Win_Cross", honey, prism(BACK, bar, -1.12 if a == t - 22.5 else -1.06, -0.48 if a == t - 22.5 else -0.58))


# ------------------------------------------------------------------ the door
def lintel_z(y):
    """The underside of the crooked lintel at y (it falls towards the back)."""
    (ya, za), (yb, zb) = DOOR[3], DOOR[2]
    return za + (zb - za) * (y - ya) / (yb - ya)


def door(c):
    mustard = c.t(MUSTARD, 0.38, 0.66, top=0.12)
    # jambs: their inner faces on the opening's edges, the whole wall deep and 0.7 proud of it
    (y0b, _), (y1b, _), (y1t, z1t), (y0t, z0t) = DOOR
    c.add("Door_Jamb", mustard, timber((-14.75, y0b - 0.68, -0.05), (-14.75, y0t - 0.68, z0t + 0.95), 1.36, 3.0, up=(1, 0, 0), end=0.2))
    c.add("Door_Jamb", mustard, timber((-14.75, y1b + 0.68, -0.05), (-14.75, y1t + 0.68, z1t + 0.95), 1.36, 3.0, up=(1, 0, 0), end=0.2))
    # the lintel, crooked, running well past both jambs
    ya, yb = y0t - 2.5, y1t + 2.6
    c.add("Door_Lintel", mustard, timber((-14.6, ya, lintel_z(ya) + 0.85), (-14.6, yb, lintel_z(yb) + 0.85), 3.6, 1.7, up=(0, 0, 1), end=0.32))
    # a honey threshold to step over
    c.add("Door_Sill", c.t(HONEY, 0.42, 0.70, top=0.1), timber((-16.0, (y0b + y1b) / 2, 0.0), (-13.0, (y0b + y1b) / 2, 0.0), 8.6, 0.55, up=(0, 0, 1), end=0.15))
    leaf(c)


def leaf(c):
    red = c.t(TOMATO, 0.40, 0.70, top=0.08)
    iron = kit.flat(IRON, 0.42, top=0.15)
    d0, d1 = LEAF_D
    ys = [7.52, 9.33, 11.14, 12.95, 14.72]               # four wide planks
    rnd = random.Random(5)
    for i, (ya, yb) in enumerate(zip(ys, ys[1:])):
        a, b = ya + 0.06, yb - 0.06
        # the left edge follows the leaning jamb; the top follows the lintel
        if i == 0:
            a_top = a - 0.28
        else:
            a_top = a
        b_top = b + (0.22 if i == 3 else 0.0)
        out = [(a, 0.32), (b, 0.32), (b_top, lintel_z(b_top) - 0.12), (a_top, lintel_z(a_top) - 0.12)]
        c.add("Leaf_Plank", red, prism(LEFT, out, d0, d1 + (0.0, 0.07, 0.0, 0.05)[i] + rnd.uniform(-0.01, 0.01)))
    # strap hinges: iron straps with pointed ends, knuckles on the hinge line, bolts along them
    room = d1 + 0.07
    for zc in (2.1, 6.2, 10.3):
        strap = [(7.42, zc - 0.36), (12.6, zc - 0.36), (13.4, zc), (12.6, zc + 0.36), (7.42, zc + 0.36)]   # its end in the knuckle
        c.add("Leaf_Strap", iron, prism(LEFT, strap, room - 0.1, room + 0.12))
        c.add("Leaf_Knuckle", iron, lathe(Frame(HINGE, (0, 0, 1), up=(0, 1, 0)), 0, 0, [(0.26, zc - 0.55), (0.26, zc + 0.55)], sides=8))
        for yb_ in (8.2, 10.0, 11.8):
            c.add("Leaf_Bolt", iron, H.stud(LEFT, yb_, zc, 0.15, room + 0.11, sides=6))
    # a big ring pull on a square plate
    c.add("Leaf_Pull", iron, prism(LEFT, [(13.55, 5.7), (13.95, 6.1), (13.55, 6.5), (13.15, 6.1)], room - 0.05, room + 0.19))
    c.add("Leaf_Pull", iron, ring(LEFT, octagon(0.72, 13.55, 5.25, 22.5), octagon(0.48, 13.55, 5.25, 22.5), room + 0.08, room + 0.26))


# ------------------------------------------------------------------ the lean-to roof
def roof(c):
    honey = c.t(HONEY, 0.30, 0.80, top=0.18)
    # the roof plate on the back wall's posts, crossing above the boards
    zp = 21.45
    c.add("Roof_Plate", honey, timber((-15.7, 24.55, zp), (16.1, 24.55, zp + 0.3), 1.6, 1.5, end=0.32))

    def plate_top(x):
        return zp + 0.3 * (x + 15.7) / 31.8 + 0.75

    # rafters: falling towards the room at SLOPE, tails projecting past the roof boards
    xs = [-13.35, -10.05, -6.7, -3.35, 0.05, 3.35, 6.7, 10.0, 13.25]
    yaw = [0.6, -0.9, 0.4, -0.5, 1.0, -0.3, 0.7, -1.0, 0.3]
    for x, yw in zip(xs, yaw):
        zb = plate_top(0.0) - 0.12                         # the rafter's underside where it crosses the plate
        zc = zb + 0.65

        def zat(y):
            return zc + SLOPE * (y - 24.55)
        dx = math.tan(math.radians(yw)) * 6.0
        c.add("Roof_Rafter", honey, timber((x - dx * 0.45, 27.3, zat(27.3)), (x + dx, 15.2, zat(15.2)), 0.95, 1.3, up=(0, -SLOPE, 1), end=0.28))
    # the purlin under the rafters, on struts from the back plate
    yq = 18.2
    zq = plate_top(0.0) - 0.12 + SLOPE * (yq - 24.55) - 0.55     # its centre: its top just inside the rafters
    c.add("Roof_Purlin", honey, timber((-15.3, yq, zq + 0.05), (15.7, yq, zq - 0.05), 1.3, 1.3, end=0.3))
    for x in (-12.9, -1.95, 13.6):
        c.add("Roof_Strut", honey, timber((x, 22.9, 15.4), (x, yq + 0.25, zq - 0.25), 0.9, 0.9, end=0.2))
    # roof boards across the rafters, gaps of sky between them, each a little out of true
    n = Vector((0.0, -SLOPE, 1.0)).normalized()
    u = Vector((0.0, 1.0, SLOPE)).normalized()
    top0 = plate_top(0.0) - 0.12 + 1.3                  # the rafters' top surface at y 24.55
    fr = Frame((0.0, 24.55, top0), tuple(n), up=tuple(u))
    rows = [(-8.0, -5.25, -14.9, 15.2, 0.35), (-5.0, -2.1, -15.3, 14.6, -0.3), (-1.85, 1.0, -14.6, 15.5, 0.25), (1.25, 3.0, -15.1, 15.0, -0.3)]
    for s0, s1, xa, xb, turn in rows:
        a = math.radians(turn)
        cx, cy = (xa + xb) / 2, (s0 + s1) / 2
        pts = [(cx + (px - cx) * math.cos(a) - (py - cy) * math.sin(a), cy + (px - cx) * math.sin(a) + (py - cy) * math.cos(a)) for px, py in rect(cx, cy, xb - xa, s1 - s0)]
        c.add("Roof_Board", c.t(ROOFT, 0.35, 0.75, top=0.2), prism(fr, pts, -0.06, 0.42))


# ------------------------------------------------------------------ paint
def paint(p, c):
    P = p.P
    x, y, z = P[..., 0], P[..., 1], P[..., 2]

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    mustard = part("Win_Frame", "Win_Liner", "Door_Jamb", "Door_Lintel")
    timber_ = part("Win_Cross", "Door_Sill", "Roof_Plate", "Roof_Rafter", "Roof_Purlin", "Roof_Strut")
    red = part("Leaf_Plank")
    iron = part("Leaf_Strap", "Leaf_Knuckle", "Leaf_Bolt", "Leaf_Pull", "Sign_Rod")
    boards = part("Roof_Board")
    signb = part("Sign")
    H.wood(p, signb, axis=0, seed=14, lines=1.6, strength=0.3)
    p.vary(mustard, 0.04, 1.5, seed=3, warm=0.04)
    H.wood(p, mustard, axis=2, seed=4, lines=0.8, strength=0.12)
    H.wood(p, part("Roof_Rafter", "Roof_Strut"), axis=1, seed=5, lines=0.9, strength=0.3)
    H.wood(p, part("Roof_Plate", "Roof_Purlin"), axis=0, seed=6, lines=0.9, strength=0.3)
    H.wood(p, part("Win_Cross", "Door_Sill"), axis=2, seed=7, lines=1.0, strength=0.25)
    p.vary(timber_, 0.05, 2.0, seed=8, warm=0.05)
    # the door: red paint over vertical planks, the grain just showing
    H.wood(p, red, axis=2, seed=9, lines=0.9, strength=0.18)
    p.vary(red, 0.04, 1.2, seed=10, warm=0.04)
    p.vary(iron, 0.08, 0.4, seed=11)
    H.wood(p, boards, axis=0, seed=12, lines=0.7, strength=0.22)
    p.vary(boards, 0.05, 2.0, seed=13)
    # the glass: sky, lighter towards the horizon, with two slanted streaks of shine
    pane = part("Win_Pane")
    if pane.any():
        G = P[pane]
        h = np.clip((G[:, 2] - (S.WIN_Z - 4.0)) / 8.0, 0, 1)
        col = np.array([0.56, 0.80, 0.95])[None, :] * (1 - h)[:, None] + np.array([0.30, 0.62, 0.90])[None, :] * h[:, None]
        t = (G[:, 0] - S.WIN_X) + 0.9 * (G[:, 2] - S.WIN_Z)
        streak = np.clip(1 - np.abs(t + 0.6) / 0.75, 0, 1) * 0.55 + np.clip(1 - np.abs(t - 1.6) / 0.28, 0, 1) * 0.45
        put(pane, col + streak[:, None] * np.array([0.38, 0.30, 0.18]))
    H.jobs(p, c, "colour")

    p.occlude(0.78, tint=(0.18, 0.22, 0.42), mask=p.mask & ~pane)
    p.light(direction=(0.45, -0.35, 0.82), amount=0.30, sky=0.1, mask=p.mask & ~pane)
    down = (p.N[..., 2] < -0.5) & (timber_ | mustard | signb)
    p.tint(down, np.array([0.55, 0.42, 0.50]), 0.35)                         # the undersides of timbers in their own shade
    up_ = p.N[..., 2] > 0.6
    p.add(up_ & (mustard | timber_ | red | boards | signb), np.array([1.0, 0.86, 0.55]), 0.14)
    p.edges(0.14, 0.45, mask=mustard | timber_ | red | boards | signb, colour=(1.0, 0.88, 0.6), up=0.8)
    p.edges(0.05, 0.40, mask=iron, colour=(0.75, 0.8, 0.9))
    # what the wall casts: the roof's undersides darker towards the back wall
    under = (timber_ | boards) & (p.N[..., 2] < -0.3) & part("Roof_*")
    if under.any():
        put(under, p.colour[under] * (0.72 + 0.18 * np.clip((24.0 - P[under][:, 1]) / 8.0, 0, 1))[:, None])
    H.jobs(p, c, "lit")
