"""The converted garage (C83), its FRONT: the front gable wall into the house, its door opening with
a substantial white frame, the cheap hollow interior door swung right back against the wall (a
hand-made sign on it for whoever is outside), wallpaper and skirting matching the shell, a light
switch, and a coat hook by the door with the owner's own unsold merch hoodie on it.

Room coordinates and pivot shared with `garage_shell` (the wall lies in y -1..0). Separate so a
camera can look into the room from the front.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, chamfer, cut, jp, prism

import garage_shell as S

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-front-v1", "GARFR", 20.0
TEXTURE = 1024
PAPER, TRIM, EXT, DOOR, CARD, BRASS, HOOD = (H.X[i] for i in range(7))

OPEN = (4.0, 10.0, 10.0)                 # the door opening: x0, x1, head
LEAF = (-1.95, 3.92, 0.46, 0.70)         # the leaf swung back flat: x0, x1, y0, y1
CAS_W, CAS_P = 0.75, 0.4                 # casing width and how proud it stands

WITH = S.WITH
WEIGHTS = {"Paper": 1.0, "Ext": 0.3, "Skirt*": 1.1, "Door_*": 1.3, "Leaf*": 1.4, "Sign*": 5.0, "Hood*": 2.0,
           "Hook*": 1.0, "Switch*": 1.0, "Hinge*": 0.6, "Handle*": 1.0}
INFO = dict(name="Converted garage: front wall", category="architecture",
            notes="Front gable wall, house door (open, swung back), switch and coat hook of the starter recording room (C83). "
                  "Same pivot as garage-shell-v1.")
CENTRE, RADIUS = (0.0, 0.0, 9.0), 17.0
VIEWS = [("from inside", (0.1, 1.0, 0.18)), ("from inside, left", (-0.7, 1.0, 0.3)), ("from inside, right", (0.8, 1.0, 0.2)),
         ("outside", (0.3, -1.0, 0.25)), ("from above", (0.2, 0.6, 1.2))]

FRONT, SIDE = S.FRONT, S.SIDE
INF = Frame((0, 0, 0), (0, 1, 0))         # looking from the room at the front wall: p(-x, z, d) with d = y


def bx(x0, x1, y0, y1, z0, z1, top=0.0):
    return S.bx(x0, x1, y0, y1, z0, z1, top)


def make():
    c = H.Asset(MOD)
    wall(c)
    frame(c)
    leaf(c)
    things(c)
    return c.done()


def wall(c):
    x0, x1, zh = OPEN
    for name, (ya, yb), w in (("Paper", (-0.5, 0.0), c.t(PAPER, 0.4, 0.9)), ("Ext", (-1.0, -0.5), c.t(EXT, 0.4, 0.9))):
        s = bx(-14.0, 14.0, ya, yb, -0.5, 21.0)
        s = cut(s, S.roof_cutter())
        s = cut(s, bx(x0, x1, -2.0, 1.0, -1.0, zh))
        c.add(name, w, s)
    # the skirting, chunky as the shell's, running from corner to corner and dying into the door casing
    w = c.t(TRIM, 0.6, 0.95)
    for xa, xb in ((-13.0, x0 - CAS_W + 0.05), (x1 + CAS_W - 0.05, 13.0)):
        c.add("Skirt", w, chamfer(bx(xa, xb, -0.05, S.SKIRT_P + 0.02, -0.05, S.SKIRT_H), width=0.16, where=H.at(H.UP, S.SKIRT_H)))


def frame(c):
    """The door's frame: lining in the reveal, a broad casing on the room side with a heavy head, a
    narrower one outside, and a threshold."""
    x0, x1, zh = OPEN
    w = c.t(TRIM, 0.6, 0.95)
    c.add("Door_Lining", w, bx(x0 - 0.05, x0 + 0.14, -1.1, 0.08, 0.0, zh + 0.05), bx(x1 - 0.14, x1 + 0.05, -1.1, 0.08, 0.0, zh + 0.05),
          bx(x0 + 0.08, x1 - 0.08, -1.04, 0.13, zh - 0.14, zh + 0.05))
    # the stop bead the closed door would shut against
    c.add("Door_Stop", w, bx(x0 + 0.1, x0 + 0.3, -0.62, -0.38, 0.05, zh - 0.1), bx(x1 - 0.3, x1 - 0.1, -0.62, -0.38, 0.05, zh - 0.1),
          bx(x0 + 0.2, x1 - 0.2, -0.67, -0.33, zh - 0.3, zh - 0.1))
    # room side: jambs and a prouder head with a cap and a little plinth block at each foot
    c.add("Door_Casing", w, bx(x0 - CAS_W, x0 - 0.03, 0.0, CAS_P, 0.4, zh + 0.05), bx(x1 + 0.03, x1 + CAS_W, 0.0, CAS_P, 0.4, zh + 0.05))
    c.add("Door_Head", w, bx(x0 - CAS_W - 0.18, x1 + CAS_W + 0.18, 0.0, CAS_P + 0.1, zh, zh + 0.85, top=0.14))
    for xa, xb in ((x0 - CAS_W - 0.06, x0 + 0.22), (x1 - 0.22, x1 + CAS_W + 0.06)):
        c.add("Door_Plinth", w, bx(xa, xb, 0.0, CAS_P + 0.03, -0.16, 1.25, top=0.06))
    # outside: a plain narrower casing
    c.add("Door_Out", w, bx(x0 - 0.5, x0 - 0.03, -1.3, -1.0, -0.08, zh + 0.03), bx(x1 + 0.03, x1 + 0.5, -1.3, -1.0, -0.08, zh + 0.03),
          bx(x0 - 0.62, x1 + 0.62, -1.36, -1.0, zh, zh + 0.5))
    # a timber threshold strip
    c.add("Door_Sill", c.t(DOOR, 0.3, 0.6), bx(x0 + 0.1, x1 - 0.1, -1.05, 0.15, -0.1, 0.08, top=0.04))


def leaf(c):
    """A hollow interior door, swung right round and lying back against the wall, its corridor side to the room."""
    lx0, lx1, ly0, ly1 = LEAF
    w = c.t(DOOR, 0.5, 0.9)
    c.add("Leaf", w, chamfer(bx(lx0, lx1, ly0, ly1, 0.05, 9.85), width=0.04))
    # three hinges bridging the casing's edge and the leaf
    for z in (1.0, 5.0, 8.8):
        c.add("Hinge", c.t(BRASS, 0.5, 0.9), bx(lx1 - 0.08, OPEN[0] + 0.06, CAS_P - 0.12, ly0 + 0.08, z - 0.35, z + 0.35))
        c.add("Hinge", c.t(BRASS, 0.5, 0.9), H.lathe(H.UP, lx1 + 0.04, CAS_P + 0.02, [(0.07, z - 0.38), (0.07, z + 0.38)], sides=6))
    # a lever handle on the side we see, by the free edge: a rose and a lever
    hx, hz = lx0 + 0.45, 4.55
    c.add("Handle", c.t(BRASS, 0.5, 0.95), H.lathe(INF, -hx, hz, [(0.17, ly1 - 0.01), (0.17, ly1 + 0.06), (0.12, ly1 + 0.08), (0.06, ly1 + 0.08), (0.06, ly1 + 0.28)], sides=8))
    c.add("Handle", c.t(BRASS, 0.5, 0.95), bx(hx - 0.04, hx + 0.62, ly1 + 0.18, ly1 + 0.32, hz - 0.06, hz + 0.06))
    # the sign: a piece of cardboard taped on, a little askew
    sx, sz, sw, sh = (lx0 + lx1) / 2 + 0.15, 6.7, 3.4, 2.3
    a = math.radians(-3.0)
    o = [(sx + dx * math.cos(a) - dz * math.sin(a), sz + dx * math.sin(a) + dz * math.cos(a)) for dx, dz in
         ((-sw / 2, -sh / 2), (sw / 2, -sh / 2), (sw / 2, sh / 2), (-sw / 2, sh / 2))]
    c.add("Sign", c.t(CARD, 0.5, 0.9), prism(INF, H.ccw([(-x, z) for x, z in o]), ly1 - 0.01, ly1 + 0.05))


def things(c):
    w = c.t(TRIM, 0.6, 0.95)
    # the light switch, right of the door
    c.add("Switch", w, bx(11.05, 11.65, -0.02, 0.1, 4.55, 5.15, top=0.03))
    c.add("Switch", c.t(TRIM, 0.4, 0.8), bx(11.25, 11.45, 0.08, 0.16, 4.72, 4.98))
    # a coat hook on a small board above where the laundry basket stands, and the hoodie hanging from it
    hx, hz = -11.95, 8.2
    c.add("Hook_Board", c.t(DOOR, 0.4, 0.8), bx(hx - 0.45, hx + 0.45, -0.02, 0.16, hz - 0.2, hz + 0.45, top=0.04))
    c.add("Hook", c.t(BRASS, 0.5, 0.9), H.lathe(INF, -hx, hz, [(0.07, 0.12), (0.07, 0.55)], sides=6),
          H.lathe(INF, -hx, hz + 0.08, [(0.09, 0.5), (0.09, 0.62)], sides=6))
    hoodie(c, hx, hz)


def hoodie(c, hx, hz):
    """A hoodie hung by its hood: a few big faceted folds. The body hangs flat to the wall, the hood
    bunched over the hook, the sleeves down the sides."""
    col = c.t(HOOD, 0.5, 0.9)
    yb = -0.04                                    # its back pressed into the wall
    # the body: a loft from the shoulders down, bulging out over the middle and flaring a little at the hem
    def ring_(half_w, depth, z):
        return [(hx - half_w, yb), (hx - half_w * 0.55, yb + depth * 0.9), (hx, yb + depth), (hx + half_w * 0.6, yb + depth * 0.85),
                (hx + half_w, yb), (hx + half_w * 0.2, yb - 0.0 + 0.001), (hx - half_w * 0.3, yb + 0.002)]
    secs = [(ring_(0.42, 0.34, hz - 0.45), hz - 0.45), (ring_(0.86, 0.42, hz - 1.0), hz - 1.0), (ring_(0.92, 0.55, hz - 2.0), hz - 2.0), (ring_(0.88, 0.42, hz - 3.15), hz - 3.15),
            (ring_(0.86, 0.3, hz - 3.45), hz - 3.45)]
    body = H.kit.loft(H.UP, [(H.ccw(o), z) for o, z in secs[::-1]])
    c.add("Hood_Body", col, body)
    # the hood, bunched over the hook
    hood = [(hx - 0.55, yb - 0.05), (hx - 0.42, yb + 0.5), (hx + 0.1, yb + 0.66), (hx + 0.5, yb + 0.42), (hx + 0.58, yb - 0.05)]
    c.add("Hood_Hood", col, H.kit.loft(H.UP, [(H.ccw([(x * 0.9 + hx * 0.1, y * 0.85 + yb * 0.15) for x, y in hood]), hz - 1.15),
                                            (H.ccw(hood), hz - 0.4), (H.ccw([(x * 0.7 + hx * 0.3, y * 0.75 + yb * 0.25) for x, y in hood]), hz + 0.28)]))
    # sleeves down the sides, angled a touch
    for s in (-1, 1):
        x0 = hx + s * 0.8
        sl = [(H.ccw([(x0 - s * 0.12 + dx, yb + dy) for dx, dy in ((-0.25, -0.1), (0.25, -0.1), (0.22, 0.38), (-0.2, 0.4))]), hz - 0.85),
              (H.ccw([(x0 - s * 0.04 + dx, yb + dy) for dx, dy in ((-0.22, -0.1), (0.22, -0.1), (0.2, 0.34), (-0.18, 0.36))]), hz - 3.35)]
        c.add("Hood_Sleeve", col, H.kit.loft(H.UP, sl[::-1]))
    # the pocket: a slab across the belly
    c.add("Hood_Pocket", col, H.kit.loft(H.UP, [(H.ccw([(hx - 0.6, yb + 0.3), (hx + 0.6, yb + 0.3), (hx + 0.5, yb + 0.6), (hx - 0.5, yb + 0.62)]), hz - 3.0),
                                              (H.ccw([(hx - 0.48, yb + 0.35), (hx + 0.48, yb + 0.35), (hx + 0.4, yb + 0.61), (hx - 0.4, yb + 0.63)]), hz - 2.35)]))


# --------------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    pa = part("Paper")
    inside = pa & (N[..., 1] > 0.7) & (P[..., 1] > -0.1)
    S.paper(p, inside)
    p.fill(pa & ~inside, np.array([0.86, 0.80, 0.74]))
    ex = part("Ext")
    p.fill(ex, np.array([0.86, 0.82, 0.70]))
    if ex.any():
        Q = P[ex]
        h = ((Q[:, 2] + 0.5) / 1.3) % 1.0
        put(ex, p.colour[ex] * (0.86 + 0.16 * jp.smooth(0.0, 0.9, 1.0 - h))[:, None])
        p.gradient(ex, 2, 0.0, 14.0, dark=0.85, bright=1.04)
    whites = part("Skirt", "Door_Lining", "Door_Stop", "Door_Casing", "Door_Head", "Door_Plinth", "Door_Out", "Switch")
    S.trim(p, whites)
    # the leaf: a cheap flush door in a dusty teal, a bit scuffed at kicking height, one punched dent taped over
    lf = part("Leaf")
    p.fill(lf, np.array([0.247, 0.561, 0.549]))
    p.vary(lf, 0.03, 1.5, seed=17)
    if lf.any():
        Q = P[lf]
        face = N[lf][:, 1] > 0.7
        col = p.colour[lf].copy()
        scuff = face & (Q[:, 2] < 1.2) & (jp.noise(Q, 0.35, 5) > 0.62)
        col[scuff] = col[scuff] * 0.86 + 0.05
        # the dent: a dark hole at fist height with two strips of silver tape crossed over it
        dx, dz = Q[:, 0] - (LEAF[0] + 1.6), Q[:, 2] - 3.6
        hole = face & (np.hypot(dx, dz * 1.2) < 0.32 + 0.05 * np.sin(np.arctan2(dz, dx) * 5))
        col[hole] = np.array([0.12, 0.16, 0.16])
        ca, sa = math.cos(0.6), math.sin(0.6)
        t1 = face & (np.abs(dx * sa - dz * ca) < 0.13) & (np.abs(dx * ca + dz * sa) < 0.62)
        t2 = face & (np.abs(dx * sa + dz * ca) < 0.13) & (np.abs(dx * ca - dz * sa) < 0.58)
        col[t1 | t2] = np.array([0.74, 0.76, 0.78]) + 0.05 * (jp.noise(Q[t1 | t2], 0.08, 3)[:, None] - 0.5)
        put(lf, col)
    p.fill(part("Door_Sill", "Hook_Board"), np.array([0.70, 0.48, 0.28]))
    H.wood(p, part("Door_Sill", "Hook_Board"), axis=0, seed=4, lines=2.0, strength=0.4)
    p.fill(part("Hinge", "Handle", "Hook"), np.array([0.78, 0.66, 0.36]))
    p.fill(part("Switch") & (P[..., 1] > 0.09), np.array([0.92, 0.91, 0.88]))
    # the sign
    sg = part("Sign")
    p.fill(sg, np.array([0.769, 0.604, 0.384]))
    p.decal(sg & (N[..., 1] > 0.7), INF, -((LEAF[0] + LEAF[1]) / 2 + 0.15), 6.7, 3.5, 2.4, c.art("door-sign"), amount=1.0, turn=3.0)
    # the hoodie: mustard merch with a home-made lightning logo
    hd = part("Hood_*")
    p.fill(hd, np.array([0.91, 0.70, 0.23]))
    p.vary(hd, 0.04, 0.6, seed=2)
    body = part("Hood_Body") & (N[..., 1] > 0.5)
    p.decal(body, INF, 11.95, 8.2 - 2.0, 1.3, 1.3, c.art("bolt"), amount=1.0)
    # the hood's opening, a shadowed hollow facing out, and two drawstrings hanging from it
    ho = part("Hood_Hood")
    if ho.any():
        Q = P[ho]
        opening = (N[ho][:, 1] > 0.4) & (np.hypot((Q[:, 0] + 11.9) / 0.3, (Q[:, 2] - 7.95) / 0.42) < 1.0)
        col = p.colour[ho].copy()
        col[opening] = col[opening] * np.array([0.55, 0.45, 0.4])
        put(ho, col)
    if hd.any():
        Q = P[hd]
        face = N[hd][:, 1] > 0.4
        s_ = face & (Q[:, 2] > 6.15) & (Q[:, 2] < 7.4) & ((np.abs(Q[:, 0] + 11.75) < 0.035) | (np.abs(Q[:, 0] + 12.12) < 0.035))
        col = p.colour[hd].copy()
        col[s_] = np.array([0.96, 0.93, 0.86])
        put(hd, col)
    H.jobs(p, c, "colour")

    # ---- light and shadow
    p.occlude(0.42, tint=(0.62, 0.52, 0.50), gamma=1.0)
    p.light(direction=(0.25, 0.45, 0.86), amount=0.12, sky=0.08, mask=p.mask & ~pa)
    S.wall_light(p, inside)
    S.corners(p, inside)
    # the leaf shades the paper behind it
    if inside.any():
        Q = P[inside]
        behind = (Q[:, 0] > LEAF[0] - 0.4) & (Q[:, 0] < LEAF[1]) & (Q[:, 2] < 10.0)
        put(inside, p.colour[inside] * (1 - 0.3 * behind)[:, None])
        # and a soft shadow beside its free edge
        near = (Q[:, 0] < LEAF[0]) & (Q[:, 0] > LEAF[0] - 0.9) & (Q[:, 2] < 10.0)
        put(inside, p.colour[inside] * (1 - 0.15 * near * np.exp(-(LEAF[0] - Q[:, 0]) / 0.35))[:, None])
    # hoodie folds: lighter on the bulges
    if hd.any():
        Q, M = P[hd], N[hd]
        put(hd, p.colour[hd] * (0.85 + 0.2 * np.clip(M[:, 1], 0, 1) + 0.05 * np.clip(M[:, 2], 0, 1))[:, None])
