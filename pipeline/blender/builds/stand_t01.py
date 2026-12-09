"""Camera stand tier 1 (C77): the make-do stand for the disposable camera.

No tripod yet: a three-legged wooden stool with three library books stacked on it, and on the top
book a cradle made of what was in the drawer: a folded piece of cardboard taped down as a back
stop with two clothes pegs on it, and a pencil taped across the front so the camera cannot slide.

What matters, in order: the stool and the leaning stack of coloured books (the silhouette, and the
joke), the cardboard, tape and pegs (how it is held), the pine (it goes with the first desk).

The camera looks along +X. It sits on the top book between the pencil and the cardboard; its
bottom centre is at ATTACH["Camera"]. The stand does not include the camera.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import UP, Frame, box, chamfer, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-01-v1", "STAND01", 4.6
RED, BLUE, GREEN, PAGES, CARD, TAPE, YELLOW, PINK = (H.X[i] for i in range(8))
SEAT = 2.62                                                      # the top of the stool
BOOKS = [(1.80, 1.36, 0.36, 7.0, RED, (0.02, 0.0)), (1.56, 1.22, 0.28, -11.0, BLUE, (-0.05, 0.04)), (1.40, 1.50, 0.38, 3.0, GREEN, (0.0, -0.02))]   # across x, across y, thick, turn, colour, offset
LAP = 0.008                                                      # each book sinks this far into what it lies on
TOP = SEAT - LAP + sum(b[2] - LAP for b in BOOKS) + LAP
ATTACH = {"Camera": dict(at=(0.0, 0.0, TOP), yaw=0.0, note="the camera's bottom centre; it looks along +X")}
WITH = [dict(slug="camera-tier-01-v10", attach="Camera")]
WEIGHTS = {"Covers": 1.2, "Pages": 0.8, "Card": 1.2, "Legs": 0.7, "Rungs": 0.6}
INFO = dict(tier=1, name="Make-do stand", category="camera stand", camera="camera-tier-01-v10",
            notes="A stool and three books; the camera sits on the top book between a taped pencil and a cardboard back stop.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.5, -0.4, 1.3))]
VIEWS_WITH = VIEWS


def turned(cx, cy, w, h, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]


def make():
    c = H.Asset(MOD)
    add = c.add
    pine, pine_d = c.t(H.PINE, 0.30, 0.82), c.t(H.PINE, 0.14, 0.56)

    # the stool: a round seat on three splayed, tapered legs with rungs
    add("Seat", pine, lathe(UP, 0, 0, [(0.98, SEAT - 0.22), (1.06, SEAT - 0.16), (1.06, SEAT - 0.05), (1.00, SEAT), (0.0, SEAT)], sides=24))
    feet = []
    for k in range(3):
        a = math.radians(90 + 120 * k)
        top, foot = (0.62 * math.cos(a), 0.62 * math.sin(a), SEAT - 0.18), (1.12 * math.cos(a), 1.12 * math.sin(a), 0.0)
        d = [foot[i] - top[i] for i in range(3)]
        n = math.sqrt(sum(v * v for v in d))
        fr = Frame(top, tuple(v / n for v in d))
        add("Legs", pine_d, lathe(fr, 0, 0, [(0.15, -0.04), (0.15, 0.25), (0.11, n * 0.55), (0.085, n + 0.02)], sides=8))
        feet.append((top, foot))
    for k in range(3):                                                   # rungs, each a little lower than the last
        (t0, f0), (t1, f1) = feet[k], feet[(k + 1) % 3]
        z = 0.78 + 0.16 * k
        p = lambda t, f: tuple(t[i] + (f[i] - t[i]) * (t[2] - z) / t[2] for i in range(3))   # noqa: E731
        add("Rungs", pine_d, v1.rod(p(t0, f0), p(t1, f1), 0.06, sides=6))

    # the books: hard covers, a spine, pale pages; stacked askew
    z = SEAT - LAP
    for i, (w, d, th, turn, cell, (ox, oy)) in enumerate(BOOKS):
        cover = c.t(cell, 0.40, 0.90)
        add("Pages", c.t(PAGES, 0.45, 0.95), prism(UP, turned(ox + 0.005, oy, w - 0.13, d - 0.12, turn), z + 0.035, z + th - 0.035))
        add("Covers", cover, chamfer(prism(UP, turned(ox, oy, w, d, turn), z, z + 0.045), width=0.012), chamfer(prism(UP, turned(ox, oy, w, d, turn), z + th - 0.045, z + th), width=0.012))
        a = math.radians(turn)                                           # the spine: along the book's -x edge
        sx, sy = ox - (w / 2 - 0.05) * math.cos(a), oy - (w / 2 - 0.05) * math.sin(a)
        add("Covers", cover, prism(UP, turned(sx, sy, 0.07, d - 0.03, turn), z + 0.03, z + th - 0.03))
        if i == 1:                                                       # a bookmark ribbon hanging out of the blue one
            add("Ribbon", c.t(YELLOW, 0.5, 0.95), prism(Frame((0.60, -d / 2 - 0.02, z + th * 0.5), (0, -1, 0)), [(-0.05, 0.0), (0.05, 0.0), (0.07, -0.42), (0.0, -0.36), (-0.07, -0.44)], -0.02, 0.006))
        z += th - LAP

    # the cradle on the top book: a pencil across the front, a folded card behind, tape and pegs
    add("Pencil", c.t(YELLOW, 0.45, 0.90), v1.rod((0.43, -0.62, TOP + 0.048), (0.43, 0.50, TOP + 0.048), 0.058, sides=6))
    add("Eraser", c.t(PINK, 0.5, 0.9), v1.rod((0.43, 0.56, TOP + 0.048), (0.43, 0.68, TOP + 0.048), 0.056, sides=8))
    add("Ferrule", c.t(H.STEEL, 0.5, 0.95), v1.rod((0.43, 0.49, TOP + 0.048), (0.43, 0.57, TOP + 0.048), 0.062, sides=8))
    add("PencilTip", c.t(H.PINE, 0.5, 0.9), lathe(Frame((0.43, -0.62, TOP + 0.048), (0, -1, 0)), 0, 0, [(0.058, -0.01), (0.012, 0.15), (0.0, 0.16)], sides=6))
    tape = c.t(TAPE, 0.45, 0.95)
    for y in (-0.38, 0.30):
        add("Tape", tape, prism(Frame((0.43, y, 0), (0, -1, 0)), [(-0.28, TOP - 0.004), (-0.28, TOP + 0.012), (-0.07, TOP + 0.014), (-0.05, TOP + 0.10), (0.0, TOP + 0.118), (0.05, TOP + 0.10), (0.07, TOP + 0.014), (0.26, TOP + 0.012), (0.26, TOP - 0.004)], -0.09, 0.09))
    card = c.t(CARD, 0.40, 0.90)
    add("Card", card, box(-0.92, -0.40, -0.62, 0.62, TOP - 0.004, TOP + 0.035, e=0.0))                     # the flap that lies on the book
    add("Card", card, prism(Frame((-0.42, 0, 0), (0, -1, 0)), [(-0.035, TOP + 0.03), (0.0, TOP + 0.03), (0.03, TOP + 0.80), (-0.005, TOP + 0.80)], -0.60, 0.60))   # the back stop, leaning a little
    for y in (-0.36, 0.36):
        add("Tape", tape, box(-1.02, -0.52, y - 0.10, y + 0.10, TOP + 0.03, TOP + 0.048, e=0.0))
        # a clothes peg on the top edge: two wooden jaws and a wire spring
        for sx in (-1, 1):
            add("Pegs", pine, chamfer(prism(Frame((-0.405, y, 0), (0, -1, 0)), [(sx * 0.02, TOP + 0.56), (sx * 0.055, TOP + 0.56), (sx * 0.085, TOP + 0.98), (sx * 0.035, TOP + 0.98)], -0.05, 0.05), width=0.008))
        add("Spring", c.t(H.STEEL, 0.45, 0.95), v1.rod((-0.50, y, TOP + 0.80), (-0.31, y, TOP + 0.80), 0.03, sides=6))
    return c.done()


def paint(p, c):
    H.wood(p, H.part(p, "Seat"), axis=0, seed=3)
    H.wood(p, H.part(p, "Legs", "Rungs"), axis=2, seed=5, lines=3.5)
    H.wood(p, H.part(p, "Pegs"), axis=2, seed=8, lines=4.0)
    pages = H.part(p, "Pages")
    jp.ribs(p, pages & ~p.facing((0, 0, 1), 0.5), axis=2, pitch=0.035, colour=(0.62, 0.58, 0.48), amount=0.5)      # the leaves, seen edge on
    p.vary(H.part(p, "Covers"), 0.05, 0.25, seed=4)
    card = H.part(p, "Card")
    p.vary(card, 0.04, 0.4, seed=6, warm=0.05)
    jp.ribs(p, card & (p.facing((0, 1, 0), 0.8) | p.facing((0, -1, 0), 0.8)), axis=0, pitch=0.022, colour=(0.45, 0.32, 0.18), amount=0.6)   # the corrugations at its cut edges
    jp.brushed(p, H.part(p, "Tape"), axis=1, amount=0.10)
    covers = H.part(p, "Covers") & p.facing((0, 0, 1), 0.8)
    if covers.any():                                                     # a pale title block on each cover's top, where it shows
        z, x, y = p.P[..., 2], p.P[..., 0], p.P[..., 1]
        zz = SEAT - LAP
        for w, d, th, turn, cell, (ox, oy) in BOOKS:
            zz += th
            a = math.radians(turn)
            u = (x - ox) * math.cos(a) + (y - oy) * math.sin(a)
            v = -(x - ox) * math.sin(a) + (y - oy) * math.cos(a)
            zz_next = zz - LAP
            frame = covers & (np.abs(z - zz) < 0.02) & (np.abs(u) < w / 2 - 0.12) & (np.abs(v) < d / 2 - 0.12) & ((np.abs(u) > w / 2 - 0.16) | (np.abs(v) > d / 2 - 0.16))
            p.tint(frame, (1.0, 0.86, 0.45), 0.7)
            zz = zz_next
    H.jobs(p, c, "colour")
    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    p.edges(0.015, 0.25, mask=H.part(p, "Ferrule", "Spring", "Tape"))
