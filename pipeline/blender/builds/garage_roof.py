"""The converted garage (C83), its ROOF: pine wall plates along the side walls, three tie beams, a
rafter every 3 studs, the ridge beam, the plywood ceiling boards seen between the rafters (darker
toward the eaves), the roof's outside (dark grey felt, a small overhang, white barge boards and
fascia), and one cheap fluorescent batten hung on two short chains from the middle tie beam, its
flex stapled along the beam to the right wall. The batten's diffuser is the one Neon part.

Room coordinates and pivot shared with `garage_shell` and `garage_front`. The batten's pool of light
on the floor is painted on the shell; its glow on the timbers is painted here.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import Frame, chamfer, jp, prism

import garage_shell as S

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-roof-v1", "GARRF", 21.0
TEXTURE = 1024
PINE, PLY, FELT, TRIM, LAMP, CHAIN, CABLE, NEONC = (H.X[i] for i in range(8))
NEON = {"A": (0.86, 0.93, 1.0)}

TIES = (6.0, 12.0, 18.0)
TIE_Z = 13.4
RAFTERS = (3.0, 6.0, 9.0, 12.0, 15.0, 18.0, 21.0)
RW = 0.5                                   # rafter width (y)
TAIL = 14.9                                # the rafters' tails and the fascia, x
OVER_Y = (-1.8, 25.8)                      # the covering's gable overhang
BX, BY, BZ = S.BATTEN                      # the batten's diffuser underside, centred under the middle tie
BLEN = 4.6

WITH = S.WITH
WEIGHTS = {"Tie*": 1.4, "Rafter*": 1.1, "Web*": 1.1, "Ridge*": 1.0, "Plate*": 0.9, "Ceiling*": 0.8, "Batten*": 1.8, "NeonA*": 0.6,
           "Chain*": 0.6, "Cable*": 0.6, "Staple*": 0.3, "Felt*": 0.25, "Barge*": 0.25, "Fascia*": 0.25}
INFO = dict(name="Converted garage: roof", category="architecture",
            notes="Timber roof, ceiling boards, roof covering and the batten light of the starter recording room (C83). "
                  "Same pivot as garage-shell-v1. The batten's diffuser is Neon.")
CENTRE, RADIUS = (0.0, 12.0, 14.0), 20.0
VIEWS = [("from below, front", (0.15, -1.0, -0.35)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("from below, side", (-1.0, -0.2, -0.45)), ("gameplay", (4.0, -19.2, 5.0)),
         ("end on", (0.0, -1.0, 0.02)), ("outside, back right", (0.8, 1.0, 0.45))]

FRONT = S.FRONT
SIDE = S.SIDE


def bx(x0, x1, y0, y1, z0, z1, top=0.0):
    return S.bx(x0, x1, y0, y1, z0, z1, top)


def slope_band(x0, x1, lo, hi, sign):
    """An outline (x, z) between two lines parallel to the roof on one side (sign -1 left, +1 right):
    from lo to hi above the inside roof line, between x0 and x1 (both >= 0, measured out from the ridge)."""
    def z(x, off):
        return S.roof_in(x) + off / S.COS
    pts = [(sign * x0, z(x0, lo)), (sign * x1, z(x1, lo)), (sign * x1, z(x1, hi)), (sign * x0, z(x0, hi))]
    return H.ccw(pts)


def rod(a, b, r, sides=6):
    """A plain rod from a to b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    up = (1, 0, 0) if abs(d.normalized().z) > 0.9 else (0, 0, 1)
    fr = Frame(a, d.normalized(), up=up)
    return H.lathe(fr, 0.0, 0.0, [(r, -0.01), (r, d.length + 0.01)], sides=sides)


def make():
    c = H.Asset(MOD)
    timbers(c)
    deck(c)
    batten(c)
    return c.done()


# --------------------------------------------------------------------------- the timbers
def timbers(c):
    pine = c.t(PINE, 0.5, 0.9)
    for s in (-1, 1):
        # the wall plate: a ledger along the top of the side wall, the tie beams rest on it
        x0, x1 = (-13.05, -12.4) if s < 0 else (12.4, 13.05)
        c.add("Plate", pine, bx(x0, x1, 0.0, 24.0, TIE_Z - 0.75, TIE_Z + 0.02))
        # rafters from the ridge beam to the tails, a plumb cut at the tail
        for y in RAFTERS:
            o = slope_band(0.28, TAIL, 0.0, S.RD + 0.02, s)
            c.add("Rafter", pine, prism(FRONT, o, -(y + RW / 2), -(y - RW / 2)))
    # tie beams across the room, their ends in the walls
    for y in TIES:
        c.add("Tie", pine, bx(-13.1, 13.1, y - 0.5, y + 0.5, TIE_Z, TIE_Z + 1.2))
    # each tie beam carries a king post up to the ridge and two struts out to the rafters: a plain garage truss
    for y in TIES:
        c.add("Web", pine, bx(-0.24, 0.24, y - 0.25, y + 0.25, TIE_Z + 1.15, S.RIDGE - 0.85))
        for s in (-1, 1):
            xa, za = s * 0.2, TIE_Z + 1.4
            xb = s * 6.6
            zb = S.roof_in(xb) + 0.1
            c.add("Web", pine, prism(FRONT, H.ccw(H.band([(xa, za), (xb, zb)], 0.5)), -(y + 0.22), -(y - 0.22)))
    # the ridge beam
    c.add("Ridge", pine, bx(-0.3, 0.3, 0.1, 23.9, S.RIDGE - 0.9, S.deck_under(0.0) + 0.02))


# --------------------------------------------------------------------------- ceiling and covering
def deck(c):
    ply = c.t(PLY, 0.5, 0.9)
    felt = c.t(FELT, 0.4, 0.8)
    white = c.t(TRIM, 0.6, 0.95)
    for s in (-1, 1):
        c.add("Ceiling", ply, prism(FRONT, slope_band(0.0, TAIL, S.RD, S.RD + S.PLY, s), -24.0, 0.0))
        # the felt covering: overhanging the gables and the eaves
        o = slope_band(0.0, TAIL + 0.25, S.RD + S.PLY - 0.02, S.RD + S.PLY + S.COVER, s)
        c.add("Felt", felt, prism(FRONT, o, -OVER_Y[1], -OVER_Y[0]))
        # the fascia along the rafter tails
        xf = s * (TAIL + 0.08)
        zl, zh = S.roof_in(TAIL) - 0.15, S.deck_top(TAIL + 0.16) - 0.01
        c.add("Fascia", white, bx(xf - 0.14, xf + 0.14, OVER_Y[0] + 0.25, OVER_Y[1] - 0.25, zl, zh))
        # barge boards under the covering's gable edges
        for y0, y1 in ((OVER_Y[0] + 0.1, OVER_Y[0] + 0.4), (OVER_Y[1] - 0.4, OVER_Y[1] - 0.1)):
            o = slope_band(0.0, TAIL + 0.05, S.RD + S.PLY - 0.75, S.RD + S.PLY + 0.0, s)
            c.add("Barge", white, prism(FRONT, o, -y1, -y0))
    # a ridge cap over the join
    capo = [(-0.7, S.deck_top(0.7) + S.COVER / S.COS - 0.05), (0.0, S.deck_top(0.0) + S.COVER / S.COS + 0.28),
            (0.7, S.deck_top(0.7) + S.COVER / S.COS - 0.05), (0.0, S.deck_top(0.0) + S.COVER / S.COS - 0.2)]
    c.add("Felt_Cap", felt, prism(FRONT, H.ccw(capo), -OVER_Y[1] - 0.05, -OVER_Y[0] + 0.05))


# --------------------------------------------------------------------------- the batten light
def batten(c):
    white = c.t(LAMP, 0.6, 0.95)
    hx = BLEN / 2
    zt = BZ + 0.22                               # the body's underside, where the diffuser hangs
    # the steel body: a shallow trough, chamfered along its top
    c.add("Batten", white, chamfer(bx(BX - hx, BX + hx, BY - 0.32, BY + 0.32, zt, zt + 0.3), width=0.08, where=H.at(H.UP, zt + 0.3)))
    # the opal diffuser under it, a faceted half round
    half = [(BY + 0.28 * math.cos(a), zt + 0.02 - 0.24 * math.sin(a)) for a in np.linspace(0.0, math.pi, 6)]
    c.add("NeonA_Diffuser", H.kit.flat(NEONC, 0.7), prism(SIDE, H.ccw(half), BX - hx + 0.12, BX + hx - 0.12))
    # end caps
    for s in (-1, 1):
        c.add("Batten_Cap", white, bx(BX + s * (hx - 0.16), BX + s * (hx + 0.08), BY - 0.38, BY + 0.38, BZ - 0.04, zt + 0.06))
    # two short chains up to eyes in the tie beam
    for xc in (BX - 1.5, BX + 1.5):
        z = zt + 0.28
        k = 0
        while z < TIE_Z + 0.05:
            fr = Frame((xc, BY, 0), (0, 1, 0) if k % 2 == 0 else (1, 0, 0))
            outer = H.rrect(0.0, z + 0.12, 0.16, 0.36, 0.07, steps=2)
            inner = H.rrect(0.0, z + 0.12, 0.07, 0.24, 0.03, steps=2)
            c.add("Chain", c.t(CHAIN, 0.5, 0.9), H.ring(fr, outer, inner, -0.025, 0.025))
            z += 0.26
            k += 1
    # the flex: up from the batten's end, along the side of the tie beam to the right wall, stapled
    yc = BY - 0.54
    pts = [(BX + hx - 0.3, BY - 0.25, zt + 0.25), (BX + hx + 0.3, yc, zt + 0.55), (BX + hx + 0.7, yc, TIE_Z + 0.45),
           (12.9, yc, TIE_Z + 0.45)]
    for a, b in zip(pts, pts[1:]):
        c.add("Cable", c.t(CABLE, 0.4, 0.8), rod(a, b, 0.055))
    for x in (9.2, 10.9, 12.5):
        c.add("Staple", c.t(CHAIN, 0.6, 0.9), bx(x - 0.04, x + 0.04, yc - 0.08, BY - 0.48, TIE_Z + 0.36, TIE_Z + 0.54))


# --------------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    pine = part("Plate", "Rafter", "Tie", "Ridge", "Web")
    p.fill(pine, np.array([0.788, 0.541, 0.294]))
    H.wood(p, pine & part("Tie", "Plate"), axis=0, seed=3, lines=2.2, strength=0.35)
    H.wood(p, part("Ridge"), axis=1, seed=5, lines=2.2, strength=0.35)
    rf = part("Rafter")
    if rf.any():
        # grain along the slope: wood() wants an axis, so give each rafter a gentle streak by its own position
        Q = P[rf]
        along = np.abs(Q[:, 0]) * S.COS + Q[:, 2] * (1 - S.COS)
        k = 0.95 + 0.07 * np.sin(along * 1.3 + Q[:, 1] * 0.9) + 0.04 * (jp.noise(Q, 0.6, 12) - 0.5)
        put(rf, p.colour[rf] * k[:, None])
    p.vary(pine, 0.04, 2.5, seed=9, warm=0.02)
    # each tie and rafter its own shade: cheap timber from different lengths
    if pine.any():
        Q = P[pine]
        key = np.round(Q[:, 1] / 3.0)
        h = np.sin(key * 12.9898) * 43758.5453
        h = h - np.floor(h)
        put(pine, p.colour[pine] * (0.94 + 0.1 * h)[:, None])
    # ceiling boards: pale plywood, sheets 8 wide with a faint change of tone between sheets, darker to the eaves
    ce = part("Ceiling")
    p.fill(ce, np.array([0.851, 0.698, 0.478]))
    if ce.any():
        Q = P[ce]
        sheet = np.floor(Q[:, 1] / 8.0) + 3 * np.floor(np.abs(Q[:, 0]) / 7.0)
        h = np.sin(sheet * 78.233) * 43758.5453
        h = h - np.floor(h)
        col = p.colour[ce] * (0.95 + 0.08 * h)[:, None]
        col = col * (0.62 + 0.38 * jp.smooth(13.5, 1.0, np.abs(Q[:, 0])))[:, None]
        put(ce, col)
        jp.wood(p, ce, axis=1, seed=7, lines=7.0, strength=0.1)
    # outside: dark grey felt in broad courses, white barge boards and fascia
    fe = part("Felt", "Felt_Cap")
    p.fill(fe, np.array([0.30, 0.31, 0.35]))
    if fe.any():
        Q = P[fe]
        course = ((S.RIDGE + 1.5 - Q[:, 2]) / (1.4 * (1 - S.COS) + 0.75)) % 1.0
        put(fe, p.colour[fe] * (0.9 + 0.14 * jp.smooth(0.0, 0.85, course))[:, None])
    p.vary(fe, 0.05, 3.0, seed=4)
    whites = part("Fascia", "Barge", "Batten", "Batten_Cap")
    p.fill(whites, np.array([0.949, 0.933, 0.894]))
    p.vary(whites, 0.02, 1.5, seed=13)
    p.fill(part("Chain", "Staple"), np.array([0.62, 0.63, 0.66]))
    p.fill(part("Cable"), np.array([0.93, 0.92, 0.88]))
    neon = part("NeonA*")
    p.fill(neon, np.array([0.88, 0.94, 1.0]))
    H.jobs(p, c, "colour")

    # ---- light and shadow
    rest = p.mask & ~neon
    p.occlude(0.45, tint=(0.62, 0.50, 0.44), gamma=1.0, mask=rest)
    # lit from below by the batten: undersides near it lighter, the high parts of the roof darker
    inner = part("Plate", "Rafter", "Tie", "Ridge", "Web", "Ceiling", "Batten*", "Chain", "Cable", "Staple")
    if inner.any():
        Q, M = P[inner], N[inner]
        r = np.linalg.norm(Q - np.array([BX, BY, BZ]), axis=1)
        glow = np.exp(-(r / 6.5) ** 2)
        down = np.clip(-M[:, 2], 0, 1)
        k = 0.78 + 0.22 * np.clip(1 - (Q[:, 2] - 13.0) / 9.0, 0, 1)
        col = p.colour[inner] * k[:, None]
        col = 1 - (1 - col) * (1 - np.array([0.55, 0.6, 0.66])[None] * (glow * (0.35 + 0.5 * down))[:, None])
        put(inner, col)
    # timbers: the tops of the tie beams and rafter undersides catch a little more
    p.light(direction=(0.2, -0.4, -0.9), amount=0.1, sky=0.0, mask=part("Tie", "Rafter", "Ridge", "Plate", "Web"))
    p.edges(0.03, 0.1, mask=part("Tie"), colour=(1.0, 0.9, 0.75))
    # outside: gentle sky light
    p.light(direction=(0.35, -0.55, 0.76), amount=0.14, sky=0.1, mask=part("Felt", "Felt_Cap", "Fascia", "Barge"))
    # the diffuser's own light on the batten's body and the chains
    p.spill(neon, (0.86, 0.93, 1.0), radius=0.8, amount=0.5, onto=part("Batten", "Batten_Cap", "Chain", "Tie"), points=600)
