"""The converted garage (C84, stripped back): its storage, v2 beside v1. The same boltless grey steel
shelving unit along the right wall, its shelves still bowing a little, holding three things only: a
plain cardboard box, a tomato-red plastic storage box with its lid, and a slate-blue one. The stack
of boxes by the garage door is gone.

Room coordinates shared by every asset of the room (one pivot): origin on the floor's top at the
middle of the front wall's inside face; the right wall's inside face is x = 13 (its skirting 0.3 proud).
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, box, chamfer, jp, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-storage-v2", "GARST2", 8.0
TEXTURE = 1024
POST, DECK, CARD, RED, SLATE, BLACK = (H.X[i] for i in range(6))

# ----------------------------------------------------------------- the plan
UX = (10.5, 12.62)              # the unit's front (toward the room) and back (clear of the skirting)
UY = (2.6, 8.9)                 # its ends
SHELVES = (0.45, 2.55, 4.65, 6.75)
SAG = (0.0, 0.08, 0.05, 0.03)   # how far each shelf bows at its middle
TOP = 6.85                      # the posts' tops
PW, PT = 0.3, 0.06              # post flange width and thickness

FRONT = Frame((0, 0, 0), (0, -1, 0))      # p(x, z, d) with d = -y
SIDE = Frame((0, 0, 0), (1, 0, 0))        # p(y, z, d) with d = x

WEIGHTS = {"Box_*": 1.3, "Lid_*": 1.2, "Post*": 0.6, "Beam*": 0.7, "Deck*": 0.6, "Foot": 0.3}
INFO = dict(name="Garage storage v2 (converted garage, stripped back)", category="furniture",
            notes="Boltless shelving on the right wall with three boxes, starter garage room (C84). Room coordinates, "
                  "same pivot as garage-shell-v1.")
WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
CENTRE, RADIUS = (11.5, 5.75, 3.8), 5.6
VIEWS = [("from the room", (-1.0, -0.35, 0.3)), ("gameplay camera", (4.0, -19.2, 5.0)),
         ("overview, front right", (1.0, -0.95, 0.85)), ("from the front", (-0.4, -1.0, 0.25)),
         ("from above", (-0.4, -0.3, 1.6))]


def bx(x0, x1, y0, y1, z0, z1, w=0.0, where=None):
    b = box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)
    return chamfer(b, width=w, where=where) if w else b


def sag(y, k):
    """How far shelf k has dropped at y: nothing at the posts, SAG[k] in the middle."""
    t = (y - (UY[0] + UY[1]) / 2) / ((UY[1] - UY[0]) / 2)
    return SAG[k] * max(0.0, 1.0 - t * t)


def bowed(z0, z1, k, x0, x1, ya=None, yb=None, n=8):
    """A bar or plate running along y (from ya to yb) between the posts, bowed by shelf k's load."""
    ya, yb = UY[0] if ya is None else ya, UY[1] if yb is None else yb
    ys = [ya + (yb - ya) * i / n for i in range(n + 1)]
    o = [(y, z1 - sag(y, k)) for y in ys] + [(y, z0 - sag(y, k)) for y in reversed(ys)]
    return prism(SIDE, H.ccw(o), x0, x1)


def carton(x0, x1, y0, y1, z0, z1, turn=0.0):
    """A plain cardboard box: a block turned `turn` degrees about its middle, its edges lightly broken."""
    return chamfer(H.kit.loft(H.UP, [(_turned(x0, x1, y0, y1, turn), z0), (_turned(x0, x1, y0, y1, turn), z1)]), width=0.05)


def _turned(x0, x1, y0, y1, turn, grow=0.0):
    cx, cy, hw, hd = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + grow, (y1 - y0) / 2 + grow
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [(cx + a * c - b * s, cy + a * s + b * c) for a, b in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]


def tub(c, name, paint, lid, x0, x1, y0, y1, z0, h):
    """A plastic storage box: a tub a little narrower at its foot, and a lid overhanging it with a lip."""
    foot = [(x0 + 0.1, y0 + 0.1), (x1 - 0.1, y0 + 0.1), (x1 - 0.1, y1 - 0.1), (x0 + 0.1, y1 - 0.1)]
    rim = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    c.add("Box_" + name, paint, chamfer(H.kit.loft(H.UP, [(foot, z0), (rim, z0 + h)]), width=0.06))
    o = [(x0 - 0.07, y0 - 0.07), (x1 + 0.07, y0 - 0.07), (x1 + 0.07, y1 + 0.07), (x0 - 0.07, y1 + 0.07)]
    c.add("Lid_" + name, lid, chamfer(prism(H.UP, o, z0 + h - 0.1, z0 + h + 0.1), width=0.05))
    # the lid's raised middle: one step, as a moulded lid has
    m = [(x0 + 0.3, y0 + 0.3), (x1 - 0.3, y0 + 0.3), (x1 - 0.3, y1 - 0.3), (x0 + 0.3, y1 - 0.3)]
    c.add("Lid_" + name, lid, chamfer(prism(H.UP, m, z0 + h + 0.05, z0 + h + 0.18), width=0.05))


def make():
    c = H.Asset(MOD)
    shelving(c)
    contents(c)
    return c.done()


# --------------------------------------------------------------------------- the shelving unit
def shelving(c):
    post = c.t(POST, 0.4, 0.8)
    deck = c.t(DECK, 0.45, 0.85)
    x0, x1 = UX
    y0, y1 = UY
    # four angle posts, their flanges on the outside faces, a black plastic foot under each
    for px, sx in ((x0, 1), (x1, -1)):
        for py, sy in ((y0, 1), (y1, -1)):
            o = [(px, py), (px + sx * PW, py), (px + sx * PW, py + sy * PT), (px + sx * PT, py + sy * PT),
                 (px + sx * PT, py + sy * PW), (px, py + sy * PW)]
            c.add("Post", post, prism(H.UP, H.ccw(o), 0.06, TOP))
            c.add("Foot", c.t(BLACK, 0.3, 0.5), bx(px - sx * 0.04, px + sx * (PW + 0.04), py - sy * 0.04, py + sy * (PW + 0.04), 0.0, 0.08))
    # four shelves: long beams front and back (bowed), short beams at the ends, all inside the posts'
    # angles, and a deck sunk a little below the beams' tops
    for k, z in enumerate(SHELVES):
        c.add("Beam", post, bowed(z - 0.26, z, k, x0 + PT + 0.01, x0 + PT + 0.08, y0 + 0.03, y1 - 0.03))
        c.add("Beam", post, bowed(z - 0.26, z, k, x1 - PT - 0.08, x1 - PT - 0.01, y0 + 0.03, y1 - 0.03))
        for yy, sy in ((y0, 1), (y1, -1)):
            a, b = sorted((yy + sy * (PT + 0.01), yy + sy * (PT + 0.08)))
            c.add("Beam", post, bx(x0 + 0.03, x1 - 0.03, a, b, z - 0.29, z - 0.03))
        c.add("Deck", deck, bowed(z - 0.2, z - 0.04, k, x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15))


def on(k, y):
    """The top of shelf k's deck at y."""
    return SHELVES[k] - 0.04 - sag(y, k)


# --------------------------------------------------------------------------- the three things on it
def contents(c):
    # the red box up top, the cardboard box in the middle, the slate box low; the bottom shelf left empty
    tub(c, "Red", c.t(RED, 0.4, 0.8), c.t(RED, 0.5, 0.9), 10.78, 12.32, 3.3, 6.1, on(3, 4.7) - 0.03, 0.95)
    carton_z = on(2, 4.4) - 0.03
    c.add("Box_Card", c.t(CARD, 0.45, 0.8), carton(10.8, 12.3, 3.25, 5.55, carton_z, carton_z + 1.15, turn=2.0))
    tub(c, "Slate", c.t(SLATE, 0.4, 0.8), c.t(SLATE, 0.5, 0.9), 10.74, 12.36, 4.7, 7.9, on(1, 6.3) - 0.03, 1.2)


# --------------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N
    x, y, z = P[..., 0], P[..., 1], P[..., 2]

    def part(*names):
        return H.part(p, *names)

    # ---- steel: calm, a little lighter high
    steel = part("Post", "Beam", "Deck")
    p.vary(steel, 0.03, 1.5, seed=3)
    # the posts' slots: short and narrow, down the middle of each flange's outer face
    posts = part("Post")
    if posts.any():
        slot = np.zeros(posts.shape, dtype=bool)
        rung = np.abs(((z + 0.1) % 0.5) - 0.25) < 0.1
        for px, sx in ((UX[0], 1), (UX[1], -1)):
            for py, sy in ((UY[0], 1), (UY[1], -1)):
                near = (np.abs(x - (px + sx * PW / 2)) < PW) & (np.abs(y - (py + sy * PW / 2)) < PW)
                a = near & (np.abs(N[..., 0]) > 0.7) & (np.abs(y - (py + sy * PW * 0.55)) < 0.035)
                b = near & (np.abs(N[..., 1]) > 0.7) & (np.abs(x - (px + sx * PW * 0.55)) < 0.035)
                slot |= a | b
        slot &= posts & rung
        p.colour[slot] = p.colour[slot] * 0.7
    # ---- the cardboard box: soft patches, a strip of tape across its top a barely-there step lighter
    card = part("Box_Card")
    p.vary(card, 0.04, 0.5, seed=8, warm=0.03)
    if card.any():
        tape = card & (np.abs(y - 4.4) < 0.2) & ((N[..., 2] > 0.7) | ((N[..., 0] < -0.7) & (z > on(2, 4.4) + 0.85)))
        p.tint(tape, np.array([0.95, 0.88, 0.76]), 1.0)
        p.add(tape, np.array([1.0, 0.96, 0.85]), 0.1)
    # ---- the plastic boxes: a broad soft sheen
    plastic = part("Box_Red", "Box_Slate", "Lid_*")
    p.vary(plastic, 0.02, 1.0, seed=5)
    H.jobs(p, c, "colour")

    # ---- light and shadow: soft, warm-neutral; lighter high, darker low
    p.occlude(0.45, tint=(0.46, 0.38, 0.36), gamma=1.0)
    p.light(direction=(-0.35, -0.55, 0.76), amount=0.16, sky=0.1)
    p.edges(0.025, 0.05, mask=part("Beam", "Post"), colour=(0.9, 0.94, 1.0), up=0.8)
    # under each shelf: the deck's shadow on what stands below
    shelved = part("Box_*", "Lid_*")
    if shelved.any():
        Q = P[shelved]
        k = np.ones(len(Q))
        for zs in SHELVES[1:]:
            below = (Q[:, 2] < zs) & (Q[:, 2] > zs - 0.9)
            k *= 1 - 0.2 * below * np.exp(-(zs - Q[:, 2]) / 0.35)
        p.colour[shelved] = p.colour[shelved] * k[:, None]
