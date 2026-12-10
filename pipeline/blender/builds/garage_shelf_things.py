"""The converted garage (C83): the THINGS ON THE SHELVES of the right wall, real objects, two a shelf:

- upper shelf (top z = 9.6): a home-made "play button award", tin foil crumpled over a cardboard
  board with a play triangle drawn on in red marker, "100 SUBS SOON"; and a fat pink piggy bank,
  "STUDIO FUND", with a sticking plaster over a crack;
- lower shelf (top z = 7.0): a self-help book face out, "GET FAMOUS BY TUESDAY"; and a cheap gold
  plastic participation trophy on a fake marble base.

Room coordinates shared by every garage asset (origin on the floor at the middle of the front
wall's inside face; x right, y back, z up). The shelves' boards are x 11.7..13 (the wall at x = 13),
y 11..17; their usable tops x 11.8..12.9, y 11.2..16.8. The things face the room (-x)."""
import math
import random
import sys

import bmesh
import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import Frame, box, chamfer, jp, prism, rect

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-shelf-things-v1", "GARSO", 11.0
TEXTURE = 1024
CARD, FOIL, PIG, PLASTER, COVER, PAGES, GOLD, MARBLE, PLINTH = (H.X[i] for i in range(9))

UPPER, LOWER = 9.6, 7.0
SIDE = Frame((0, 0, 0), (-1, 0, 0))         # p(-y, z, d) with d = -x: the things' faces seen from the room
ENDS = Frame((0, 0, 0), (0, -1, 0))         # p(x, z, d) with d = -y

WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
WEIGHTS = {"Award": 1.6, "Foil": 1.3, "Book": 1.4, "Pig": 1.0, "Plaster": 1.0, "Trophy*": 0.9, "Plaque": 1.4}
INFO = dict(name="Garage shelf things", category="architecture: garage room",
            notes="Award, piggy bank, book and trophy on the right wall's shelves (C83), in room coordinates; "
                  "same pivot as garage-shell-v1.")
CENTRE, RADIUS = (12.35, 14.0, 8.9), 3.4
VIEWS = [("from the room", (-1.0, -0.15, 0.12)), ("gameplay camera", (-9.4, -13.2, 0.5)), ("from the door", (-0.7, -1.0, 0.35)),
         ("high", (-1.0, -0.3, 0.9))]


def sharp(bm):
    for e in bm.edges:
        e.smooth = False
    return bm


def lean(x0, y, z, deg):
    """A drawing plane leaning back against the wall: origin at the middle of a board's front bottom
    edge (x0, y, z); across = -y, up runs up the board, d out of its face."""
    t = math.radians(deg)
    return Frame((x0, y, z), (-math.cos(t), 0, math.sin(t)), up=(math.sin(t), 0, math.cos(t)))


def make():
    c = H.Asset(MOD)
    award(c)
    piggy(c)
    book(c)
    trophy(c)
    return c.done()


# --------------------------------------------------------------------------- the play button award
AW, AH, AT = 1.5, 1.2, 0.1
AWARD_AT = (12.54, 12.55, UPPER, 15.0)
FOIL_R = (0.0, 0.78, 1.22, 0.7)              # across, up, width, height on the board


def award(c):
    fr = lean(*AWARD_AT)
    c.add("Award", c.t(CARD, 0.45, 0.6), sharp(prism(fr, rect(0, AH / 2, AW, AH), -AT, 0.0)))
    # tin foil smoothed over a card: a few crumpled facets that catch the light
    rnd = random.Random(4)
    cx, cy, w, h = FOIL_R
    nx, nz = 7, 5
    bm = bmesh.new()
    Fv = [[bm.verts.new(fr.p(cx - w / 2 + w * j / nx + (rnd.uniform(-0.03, 0.03) if 0 < j < nx else 0),
                             cy + h / 2 - h * i / nz + (rnd.uniform(-0.03, 0.03) if 0 < i < nz else 0),
                             0.012 + (rnd.uniform(0.0, 0.07) if 0 < i < nz and 0 < j < nx else 0.004)))
           for j in range(nx + 1)] for i in range(nz + 1)]
    Bv = [[bm.verts.new(fr.p(cx - w / 2 + w * j / nx, cy + h / 2 - h * i / nz, -0.03)) for j in range(nx + 1)] for i in range(nz + 1)]
    for i in range(nz):
        for j in range(nx):
            bm.faces.new((Fv[i][j], Fv[i + 1][j], Fv[i + 1][j + 1]))
            bm.faces.new((Fv[i][j], Fv[i + 1][j + 1], Fv[i][j + 1]))
            bm.faces.new((Bv[i][j], Bv[i][j + 1], Bv[i + 1][j + 1], Bv[i + 1][j]))
    ring = [(0, j) for j in range(nx + 1)] + [(i, nx) for i in range(1, nz + 1)] + \
           [(nz, j) for j in range(nx - 1, -1, -1)] + [(i, 0) for i in range(nz - 1, 0, -1)]
    for k in range(len(ring)):
        (i0, j0), (i1, j1) = ring[k], ring[(k + 1) % len(ring)]
        bm.faces.new((Fv[i0][j0], Fv[i1][j1], Bv[i1][j1], Bv[i0][j0]))
    c.add("Foil", c.t(FOIL, 0.55, 0.75), sharp(H.kit.solid(bm)))


# --------------------------------------------------------------------------- the piggy bank
PIG_X, PIG_Y = 12.36, 15.95                 # the middle of its back end
PIG_R, PIG_L = 0.54, 1.06
PIG_Z = UPPER + 0.13 + PIG_R


def pig_frame():
    t = math.radians(22.5)                   # turned so its eight flats face square: one down, one to the room
    return Frame((PIG_X, PIG_Y, PIG_Z), (0, -1, 0), up=(math.sin(t), 0, math.cos(t)))


def piggy(c):
    fr = pig_frame()
    pink = c.t(PIG, 0.5, 0.75)
    prof = [(0.3, 0.0), (0.46, 0.1), (PIG_R, 0.3), (PIG_R, 0.72), (0.46, 0.96), (0.3, PIG_L)]
    c.add("Pig", pink, sharp(H.lathe(fr, 0, 0, prof, sides=8)))
    c.add("Pig", c.t(PIG, 0.55, 0.8), sharp(H.lathe(fr, 0, -0.04, [(0.21, PIG_L - 0.04), (0.21, PIG_L + 0.14)], sides=8)))   # snout
    for sx in (-1, 1):                       # legs
        for y in (PIG_Y - 0.25, PIG_Y - 0.8):
            c.add("Pig", c.t(PIG, 0.4, 0.55), sharp(prism(H.UP, H.ngon(PIG_X + sx * 0.27, y, 0.13, 6), UPPER - 0.01, PIG_Z - 0.3)))
    top = PIG_Z + PIG_R * math.cos(math.radians(22.5))
    for sx in (-1, 1):                       # ears
        x = PIG_X + sx * 0.26
        o = [(x - 0.15, top - 0.12), (x + 0.15, top - 0.12), (x + sx * 0.05, top + 0.22)]
        c.add("Pig", c.t(PIG, 0.45, 0.7), sharp(prism(ENDS, H.ccw(o), -(PIG_Y - 0.7), -(PIG_Y - 0.81))))
    c.add("Pig", pink, sharp(prism(ENDS, H.ngon(PIG_X, PIG_Z + 0.1, 0.07, 6), -(PIG_Y + 0.1), -(PIG_Y - 0.02))))     # tail
    # the sticking plaster over the crack in its flank, facing the room
    xs = PIG_X - 0.48 * math.cos(math.radians(22.5))
    k, s = math.cos(math.radians(-60)), math.sin(math.radians(-60))
    a0, z0, L, W = -(PIG_Y - 0.16), PIG_Z + 0.06, 0.5, 0.17
    o = [(a0 + x * k - y * s, z0 + x * s + y * k) for x, y in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))]
    c.add("Plaster", c.t(PLASTER, 0.5, 0.7), sharp(prism(SIDE, o, -xs - 0.035, -xs + 0.035)))


# --------------------------------------------------------------------------- the book
BW, BH, BT = 1.2, 1.62, 0.26
BOOK_AT = (12.44, 12.5, LOWER, 10.0)


def book(c):
    fr = lean(*BOOK_AT)
    cover = c.t(COVER, 0.5, 0.65)
    c.add("Book", cover, sharp(prism(fr, rect(0, BH / 2, BW, BH), -0.045, 0.0)))
    c.add("BookBack", cover, sharp(prism(fr, rect(0, BH / 2, BW, BH), -BT, -BT + 0.045)))
    c.add("BookBack", c.t(COVER, 0.4, 0.55), sharp(prism(fr, rect(-BW / 2 + 0.01, BH / 2, 0.06, BH - 0.02), -BT + 0.01, -0.01)))   # spine
    c.add("Pages", c.t(PAGES, 0.5, 0.7), sharp(prism(fr, rect(0.0, BH / 2, BW - 0.07, BH - 0.08), -BT + 0.03, -0.03)))


# --------------------------------------------------------------------------- the trophy
TX, TY = 12.36, 15.4


def trophy(c):
    base = chamfer(box(TX - 0.36, TX + 0.36, TY - 0.36, TY + 0.36, LOWER, LOWER + 0.32, e=0.0), width=0.05, where=H.at(H.UP, LOWER + 0.32))
    c.add("TrophyBase", c.t(MARBLE, 0.5, 0.7), sharp(base))
    c.add("TrophyPlinth", c.t(PLINTH, 0.4, 0.6), sharp(box(TX - 0.25, TX + 0.25, TY - 0.25, TY + 0.25, LOWER + 0.3, LOWER + 0.46, e=0.0)))
    gold = c.t(GOLD, 0.35, 0.8)
    z = LOWER + 0.44
    prof = [(0.2, z), (0.2, z + 0.08), (0.075, z + 0.16), (0.065, z + 0.42), (0.15, z + 0.5), (0.11, z + 0.56),
            (0.3, z + 0.68), (0.41, z + 0.95), (0.44, z + 1.22), (0.44, z + 1.26)]
    c.add("TrophyCup", gold, sharp(H.lathe(H.UP, TX, TY, prof, sides=8)))
    hf = Frame((TX, 0, 0), (-1, 0, 0))
    for sy in (-1, 1):                       # handles, a ring each side
        cy, cz = TY + sy * 0.4, z + 1.0
        pts = [(-(cy + sy * 0.2 * math.sin(math.radians(a))), cz + 0.2 * math.cos(math.radians(a))) for a in range(0, 181, 30)]
        c.add("TrophyCup", gold, sharp(prism(hf, H.ccw(H.band(pts, 0.07)), -0.04, 0.04)))
    c.add("Plaque", c.t(GOLD, 0.6, 0.7), sharp(box(TX - 0.39, TX - 0.35, TY - 0.24, TY + 0.24, LOWER + 0.08, LOWER + 0.25, e=0.0)))


# --------------------------------------------------------------------------- paint
WARM_SHADOW = (0.52, 0.42, 0.36)


def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    # the award: the foil's facets each their own value, bright and cool; then the marker on it
    fo = part("Foil")
    if fo.any():
        n = N[fo]
        k = 0.72 + 0.9 * np.clip(n @ np.array([-0.62, -0.5, 0.6]), -1, 1) ** 3 + 0.25 * (jp.noise(P[fo], 0.09, 5) - 0.5)
        p.colour[fo] = np.clip(np.array([0.70, 0.74, 0.80])[None] * k[:, None], 0, 1)
    aw = part("Award", "Foil")
    fr = lean(*AWARD_AT)
    p.decal(aw & p.facing(tuple(fr.n), 0.3), fr, 0.0, AH / 2, AW, AH, c.art("award"))
    # the book's cover
    fr = lean(*BOOK_AT)
    bk = part("Book")
    p.decal(bk & p.facing(tuple(fr.n), 0.5), fr, 0.0, BH / 2, BW, BH, c.art("book"))
    p.tint(part("Pages") & (p.plane(fr)[2] < -0.02), np.array([0.96, 0.95, 0.92]), 1.0)
    # the pig: its label, the crack under the plaster, the coin slot
    pg = part("Pig")
    side = pg & p.facing((-1, 0, 0), 0.5)
    p.decal(side, SIDE, -(PIG_Y - 0.58), PIG_Z - 0.05, 0.72, 0.22, c.art("pig-label"))
    p.decal(part("Plaster") & p.facing((-1, 0, 0), 0.5), SIDE, -(PIG_Y - 0.16), PIG_Z + 0.06, 0.6, 0.6, c.art("plaster"), turn=-60)
    top = pg & p.facing((0, 0, 1), 0.6)
    if top.any():
        Q = P[top]
        slot = (np.abs(Q[:, 0] - PIG_X) < 0.045) & (np.abs(Q[:, 1] - (PIG_Y - 0.5)) < 0.2)
        m = np.zeros_like(top)
        m[top] = slot
        p.colour[m] = p.colour[m] * 0.3
    sn = pg & p.facing((0, -1, 0), 0.9) & (P[..., 1] < PIG_Y - PIG_L - 0.1)
    p.decal(sn, ENDS, PIG_X, PIG_Z - 0.04, 0.44, 0.44, c.art("snout"))
    # the trophy: its plaque and the price sticker still on the base
    p.decal(part("Plaque") & p.facing((-1, 0, 0), 0.8), SIDE, -TY, LOWER + 0.165, 0.48, 0.17, c.art("plaque"))
    p.decal(part("TrophyBase") & p.facing((-1, 0, 0), 0.8), SIDE, -(TY + 0.27), LOWER + 0.06 + 0.09, 0.16, 0.16, c.art("sticker"))
    p.vary(part("TrophyBase"), 0.05, 0.15, seed=9)
    H.jobs(p, c, "colour")

    # light and shadow: soft and warm; a broad sheen on the gold and on the pig, no edge lines
    p.occlude(0.45, tint=WARM_SHADOW, gamma=1.1)
    p.light(direction=(-0.45, -0.35, 0.82), amount=0.16, sky=0.08)
    cup = part("TrophyCup")
    jp.gloss(p, cup, (-0.6, -0.3, 0.75), power=6.0, amount=0.45, colour=(1.0, 0.95, 0.75))
    p.gradient(cup, 2, LOWER + 0.4, LOWER + 1.7, dark=0.8, bright=1.08)
    jp.gloss(p, part("Pig"), (-0.6, -0.4, 0.7), power=5.0, amount=0.22, colour=(1.0, 0.92, 0.95))
    p.edges(0.02, 0.1, mask=part("TrophyCup"), colour=(1.0, 0.95, 0.8))
