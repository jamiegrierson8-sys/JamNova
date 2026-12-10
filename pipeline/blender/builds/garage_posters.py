"""The converted garage (C83): the POSTERS, the room's personality on its walls. Paper and cloth only,
each a thin sheet a hair off its wall, taped, pinned or nailed:

- the BANNER over the garage door, an old bedsheet hand-painted "ROAD TO 1,000,000 SUBSCRIBERS!!!"
  with a progress bar whose sliver is "3 (one is mum)", hung from two nails and sagging into swags;
- THUMBNAIL FACE PRACTICE (left wall, by the bed's head): nine printouts of the same shocked face;
- ME: THE MOVIE (left wall, by the entrance): a home-made film poster, one pin gone, its corner curling;
- DREAM BIG (right wall, beside the desk): a pigeon on a wheelie bin against a sunset;
- COMING SOON (front wall): "THE BIGGEST CREATOR IN THE WORLD" printed on nine sheets and taped
  together, one of them upside down and one printed as the ink ran out;
- the GREEN SCREEN behind the desk: a lime bedsheet on three nails, one corner taped down.

Room coordinates shared by every garage asset: origin on the floor's top at the middle of the front
wall's inside face; x right, y back, z up; inside faces x = -13 and 13, y = 0 and 24. Each sheet is
drawn in its wall's plane: across (the viewer's right), up, and out of the wall (d). A sheet's front
and its back are separate parts so the texture goes to what is seen (`WEIGHTS`)."""
import math
import sys

import bmesh
import numpy as np

import props_v1 as H
from props_v1 import Frame, jp, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-posters-v1", "GARPO", 16.0
TEXTURE = 1024
SHEET, LIME, PAPER, TAPE, PIN_R, PIN_B, NAIL, BACK_C, PIN_Y = (H.X[i] for i in range(9))

# the walls' inside faces as drawing planes: p(across, up, out of the wall)
BACKW = Frame((0, 24, 0), (0, -1, 0))      # across = x
LEFTW = Frame((-13, 0, 0), (1, 0, 0))      # across = y
RIGHTW = Frame((13, 0, 0), (-1, 0, 0))     # across = -y
FRONTW = Frame((0, 0, 0), (0, 1, 0))       # across = -x

T, OFF = 0.05, 0.02                         # paper thickness; how far a sheet stands off its wall

# the pictures (in the art script) and where they lie: (frame, across centre, up centre, width, height)
BANNER_NAILS = ((-8.85, 14.95), (0.85, 15.05))       # centred over the garage door (x = -4); roof line z 14 at the eaves
BANNER_PIC = (-4.0, 13.33, 9.6, 2.76)    # under the y = 18 tie beam as the gameplay camera sees it (z 14.77)
THUMB = (20.55, 6.9, 4.8, 5.6)             # left wall, y 18.15..22.95
MOVIE = (5.0, 6.6, 3.8, 5.4)               # left wall, y 3.1..6.9
DREAM = (-20.2, 7.45, 3.6, 4.6)            # right wall, y 18.4..22.0
COMING = (7.0, 6.0)                         # front wall: the middle of the nine sheets (x = -7)
SHEET_W, SHEET_H, GAP = 2.55, 1.8, 0.03
COMING_TURN = [0.8, -0.6, 1.2, -1.0, 179.2, 0.5, 0.4, -1.3, 0.9]   # degrees; the fifth is upside down
GREEN_NAILS = ((5.35, 10.45), (8.75, 10.3), (12.15, 10.45))

WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
WEIGHTS = {"Banner": 1.45, "Thumb": 1.2, "Movie": 1.15, "Dream": 1.15, "Coming*": 1.15, "Green": 0.3,
           "Back*": 0.05, "Tape": 0.35, "Pin*": 0.3, "Nail*": 0.2}
INFO = dict(name="Garage posters", category="architecture: garage room",
            notes="Posters, banner and green screen of the converted garage (C83), in room coordinates; "
                  "same pivot as garage-shell-v1.")
CENTRE, RADIUS = (0.0, 12.0, 8.0), 19.0
VIEWS = [("gameplay camera", (4.0, -19.2, 5.0)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("left wall", (1.0, -0.12, 0.12)), ("right wall", (-1.0, -0.12, 0.12)), ("front wall", (0.12, 1.0, 0.12)),
         ("back wall", (0.0, -1.0, 0.1))]


# --------------------------------------------------------------------------- pieces
def sharp(bm):
    for e in bm.edges:
        e.smooth = False
    return bm


def sheet(c, name, fr, grid, paint, back_paint=None, thick=T):
    """A sheet of paper or cloth through `grid` (rows top to bottom of (across, up, d) points on its
    front); its back lies `thick` nearer the wall. The front is part `name`, the back and the rim
    `Back<name>`. Faceted, every edge hard."""
    bm = bmesh.new()
    lay = bm.faces.layers.int.new("front")
    R, C = len(grid), len(grid[0])
    F = [[bm.verts.new(fr.p(a, z, d)) for a, z, d in row] for row in grid]
    B = [[bm.verts.new(fr.p(a, z, d - thick)) for a, z, d in row] for row in grid]
    for i in range(R - 1):
        for j in range(C - 1):
            bm.faces.new((F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]))[lay] = 1
            bm.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
    ring = [(0, j) for j in range(C)] + [(i, C - 1) for i in range(1, R)] + \
           [(R - 1, j) for j in range(C - 2, -1, -1)] + [(i, 0) for i in range(R - 2, 0, -1)]
    for k in range(len(ring)):
        (i0, j0), (i1, j1) = ring[k], ring[(k + 1) % len(ring)]
        bm.faces.new((F[i0][j0], F[i1][j1], B[i1][j1], B[i0][j0]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) == 4 and f[lay] == 1 or
                                     len(f.verts) == 4 and abs(f.normal.dot(fr.n)) > 0.5], quad_method="FIXED")
    H.kit.solid(bm)
    sharp(bm)

    def keep(flag):
        b = bm.copy()
        layer = b.faces.layers.int["front"]
        bmesh.ops.delete(b, geom=[f for f in b.faces if f[layer] != flag], context="FACES")
        return b

    c.add(name, paint, keep(1))
    c.add("Back" + name, back_paint or c.t(BACK_C, 0.5, 0.6), keep(0))
    bm.free()


def flat_grid(ca, cz, w, h, nx=1, nz=1, d=OFF + T, turn=0.0, curl=None, lift=None):
    """A rectangle of paper w by h about (ca, cz), turned `turn` degrees. `curl` = (corner (sa, sz)
    as -1/+1, reach, rise): that corner lifts off the wall and rolls in. `lift(u, v)` adds a little
    to d (a sheet not quite flat)."""
    k, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    rows = []
    for i in range(nz + 1):
        v = i / nz
        row = []
        for j in range(nx + 1):
            u = j / nx
            x, z, dd = (u - 0.5) * w, (0.5 - v) * h, d
            if lift:
                dd += lift(u, v)
            if curl:
                (sa, sz), reach, rise = curl
                cx, cz_ = sa * w / 2, sz * h / 2
                t = max(0.0, 1.0 - math.hypot(x - cx, z - cz_) / reach)
                dd += rise * t * t
                x -= sa * rise * 0.55 * t ** 3                # the curl rolls back towards the middle
                z -= sz * rise * 0.55 * t ** 3
            row.append((ca + x * k - z * s, cz + x * s + z * k, dd))
        rows.append(row)
    return rows


def tape(c, fr, a, z, turn, d0, length=0.62, width=0.22):
    k, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    o = [(a + x * k - y * s, z + x * s + y * k) for x, y in ((-length / 2, -width / 2), (length / 2, -width / 2),
                                                            (length / 2, width / 2), (-length / 2, width / 2))]
    c.add("Tape", c.t(TAPE, 0.45, 0.75), sharp(prism(fr, o, d0, d0 + 0.045)))


def pin(c, fr, a, z, d0, cell):
    c.add("Pin", c.t(cell, 0.5, 0.8), sharp(prism(fr, H.ngon(a, z, 0.1, 6), d0 - 0.01, d0 + 0.08)))


def nail(c, fr, a, z, head):
    """A nail driven into the wall, its head standing `head` out."""
    c.add("Nail", c.t(NAIL, 0.3, 0.6), sharp(prism(fr, H.ngon(a, z, 0.035, 6), -0.15, head)))
    c.add("Nail", c.t(NAIL, 0.4, 0.7), sharp(prism(fr, H.ngon(a, z, 0.085, 6), head, head + 0.05)))


def corners(ca, cz, w, h, turn, inset=0.06):
    k, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    out = []
    for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        x, z = sx * (w / 2 - inset), sz * (h / 2 - inset)
        out.append((ca + x * k - z * s, cz + x * s + z * k, sx, sz))
    return out


def make():
    c = H.Asset(MOD)
    banner(c)
    green(c)
    posters(c)
    coming(c)
    return c.done()


# --------------------------------------------------------------------------- the banner
def banner(c):
    """A bedsheet on two nails: its top sags into a swag between them, and the slack rolls forward
    in a few broad folds that flatten towards the hem. The rows of the grid follow the folds."""
    (xl, zl), (xr, zr) = BANNER_NAILS
    xa, xb = xl - 0.32, xr + 0.32
    cols = 15
    vs = [0.0, 0.07, 0.16, 0.27, 0.42, 0.62, 0.82, 1.0]
    out = [0.0, 0.22, 0.04, 0.17, 0.03, 0.09, 0.02, 0.0]          # each row a ridge or a valley
    rows = []
    for v, o in zip(vs, out):
        row = []
        for j in range(cols):
            u = j / (cols - 1)
            x = xa + (xb - xa) * u
            t = min(max((x - xl) / (xr - xl), 0.0), 1.0)
            top = zl + (zr - zl) * t + 0.14 - 0.36 * math.sin(math.pi * t) ** 1.3
            if x < xl or x > xr:                                    # beyond a nail the corner flops a little
                top -= 0.5 * abs(x - (xl if x < xl else xr))
            bot = 11.93 + 0.04 * u - 0.07 * math.sin(math.pi * u)
            z = top + (bot - top) * v
            env = math.sin(math.pi * t) ** 0.9
            d = OFF + T + 0.02 + (o + 0.1 * (1 - v) ** 2) * env
            row.append((x, z, d))
        rows.append(row)
    sheet(c, "Banner", BACKW, rows, c.t(SHEET, 0.55, 0.65))
    for x, z in BANNER_NAILS:
        nail(c, BACKW, x, z, OFF + T + 0.05)


# --------------------------------------------------------------------------- the green screen
def green(c):
    """A lime bedsheet on three nails: two swags across its top, a pleat hanging from each nail,
    the bottom left corner taped to the wall and the bottom right hanging free and kicked out."""
    (x0, z0), (x1, z1), (x2, z2) = GREEN_NAILS
    xa, xb = x0 - 0.3, x2 + 0.3
    cols = 17
    vs = [0.0, 0.08, 0.18, 0.34, 0.55, 0.78, 1.0]
    out = [0.0, 0.16, 0.03, 0.1, 0.02, 0.04, 0.0]
    rows = []
    for v, o in zip(vs, out):
        row = []
        for j in range(cols):
            u = j / (cols - 1)
            x = xa + (xb - xa) * u
            if x <= x1:
                t = min(max((x - x0) / (x1 - x0), 0.0), 1.0)
                top = z0 + (z1 - z0) * t - 0.32 * math.sin(math.pi * t) ** 1.3
            else:
                t = min(max((x - x1) / (x2 - x1), 0.0), 1.0)
                top = z1 + (z2 - z1) * t - 0.32 * math.sin(math.pi * t) ** 1.3
            top += 0.14
            if x < x0 or x > x2:
                top -= 0.45 * abs(x - (x0 if x < x0 else x2))
            bot = 3.62 - 0.22 * u ** 3                                # the free corner hangs lower
            if u < 0.08:
                bot += 0.08
            z = top + (bot - top) * v
            swag = o * math.sin(math.pi * t) ** 0.9
            pleat = 0.0
            for xn in (x0, x1, x2):                                    # a pleat under each nail, growing as it falls
                pleat += 0.16 * v ** 0.8 * max(0.0, 1.0 - abs(x - xn) / 0.75)
            flare = 0.42 * max(0.0, (u - 0.7) / 0.3) ** 2 * v ** 2     # the free corner kicked out
            pin_ = 1.0 - max(0.0, 1.0 - math.hypot(u / 0.18, (1 - v) / 0.3))   # the taped corner held flat
            d = OFF + T + 0.015 + (swag + pleat + flare) * pin_
            row.append((x, z, d))
        rows.append(row)
    sheet(c, "Green", BACKW, rows, c.t(LIME, 0.5, 0.7))
    for x, z in GREEN_NAILS:
        nail(c, BACKW, x, z, OFF + T + 0.05)
    a, z = rows[-1][0][0], rows[-1][0][1]
    tape(c, BACKW, a + 0.12, z + 0.1, 42.0, OFF + T - 0.005, 0.7, 0.24)


# --------------------------------------------------------------------------- posters on the walls
def posters(c):
    # THUMBNAIL FACE PRACTICE: one big sheet, a taped corner each, hung a little crooked
    ca, cz, w, h = THUMB
    turn = -1.5
    sheet(c, "Thumb", LEFTW, flat_grid(ca, cz, w, h, turn=turn), c.t(PAPER, 0.6, 0.7))
    for a, z, sx, sz in corners(ca, cz, w, h, turn):
        tape(c, LEFTW, a, z, 45 * sx * sz + turn, OFF + T - 0.005)
    # ME: THE MOVIE: four pins, one gone, its corner curling off the wall
    ca, cz, w, h = MOVIE
    turn = 1.0
    sheet(c, "Movie", LEFTW, flat_grid(ca, cz, w, h, nx=4, nz=5, turn=turn, curl=((1, -1), 1.6, 0.55)), c.t(PAPER, 0.6, 0.7))
    for (a, z, sx, sz), cell in zip(corners(ca, cz, w, h, turn, inset=0.16), (PIN_R, PIN_Y, None, PIN_B)):
        if cell:
            pin(c, LEFTW, a, z, OFF + T, cell)
    # DREAM BIG: taped along the top only; the bottom stands a little off the wall
    ca, cz, w, h = DREAM
    turn = -0.8
    sheet(c, "Dream", RIGHTW, flat_grid(ca, cz, w, h, nx=1, nz=3, turn=turn,
                                        lift=lambda u, v: 0.12 * v ** 2), c.t(PAPER, 0.6, 0.7))
    for a, z, sx, sz in corners(ca, cz, w, h, turn)[:2]:
        tape(c, RIGHTW, a, z, 45 * sx * sz + turn, OFF + T - 0.005)


def coming(c):
    """Nine printed sheets taped into one poster on the front wall. Alternate sheets stand a sheet's
    thickness further out, so where they overlap they never share a plane; tape crosses the joins."""
    ca0, cz0 = COMING
    for k in range(9):
        r, col = divmod(k, 3)
        ca = ca0 + (col - 1) * (SHEET_W + GAP) + (0.04 if k == 4 else 0.0)
        cz = cz0 - (r - 1) * (SHEET_H + GAP) + (0.05 if col == 1 else -0.02 * col)
        d = OFF + T + (0.065 if (r + col) % 2 else 0.0)
        sheet(c, f"Coming{k + 1}", FRONTW, flat_grid(ca, cz, SHEET_W, SHEET_H, d=d, turn=COMING_TURN[k]),
              c.t(PAPER, 0.6, 0.7))
    # tape over the joins: where four sheets meet, and at the outer corners
    hw, hh = SHEET_W + GAP, SHEET_H + GAP
    for i in (-0.5, 0.5):
        for j in (-0.5, 0.5):
            tape(c, FRONTW, ca0 + i * hw, cz0 + j * hh, 40 + 30 * i * j, OFF + T + 0.055, 0.7, 0.24)
    for i in (-1.5, 1.5):
        for j in (-1.5, 1.5):
            tape(c, FRONTW, ca0 + i * hw - math.copysign(0.12, i), cz0 + j * hh - math.copysign(0.12, j),
                 45 * (1 if i * j > 0 else -1), OFF + T - 0.005, 0.6, 0.22)


# --------------------------------------------------------------------------- paint
WARM_SHADOW = (0.52, 0.42, 0.36)


def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    # ---- the banner: an old cream sheet with broad, faded blue stripes, then the lettering
    bn = part("Banner")
    if bn.any():
        x = P[bn][:, 0]
        stripe = (np.abs(((x + 0.2) / 1.5) % 1.0 - 0.5) < 0.17).astype(float)
        p.colour[bn] = jp.mix(p.colour[bn], np.array([0.80, 0.86, 0.92]), 0.55 * stripe[:, None])
        cx, cz, w, h = BANNER_PIC
        p.decal(bn, BACKW, cx, cz, w, h, c.art("banner"))
    # ---- the green screen: lime, the creases of a sheet kept folded in a cupboard
    gr = part("Green")
    if gr.any():
        Q = P[gr]
        k = np.zeros(len(Q))
        for xc in (7.1, 10.4):
            k += np.exp(-((Q[:, 0] - xc) / 0.05) ** 2)
        for zc in (6.9,):
            k += np.exp(-((Q[:, 2] - zc) / 0.05) ** 2)
        p.colour[gr] = p.colour[gr] * (1 + 0.05 * np.clip(k, 0, 1))[:, None]
        p.vary(gr, 0.04, 1.8, seed=12)
        # a soft shadow under each swag's slack, and the sheet darker as it falls away from the light
        (x0, z0), (x1, z1), (x2, z2) = GREEN_NAILS
        x = Q[:, 0]
        t = np.where(x <= x1, np.clip((x - x0) / (x1 - x0), 0, 1), np.clip((x - x1) / (x2 - x1), 0, 1))
        top = np.where(x <= x1, z0 + (z1 - z0) * t, z1 + (z2 - z1) * t) - 0.32 * np.sin(np.pi * t) ** 1.3 + 0.14
        below = top - Q[:, 2]
        sh = 0.2 * np.exp(-((below - 0.75) / 0.45) ** 2) * np.sin(np.pi * t) ** 0.8
        p.colour[gr] = p.colour[gr] * (1 - sh)[:, None]
        p.gradient(gr, 2, 3.4, 10.6, dark=0.84, bright=1.05)
    # ---- the posters: their pictures
    for name, fr, (ca, cz, w, h), turn in (("Thumb", LEFTW, THUMB, -1.5), ("Movie", LEFTW, MOVIE, 1.0),
                                          ("Dream", RIGHTW, DREAM, -0.8)):
        m = part(name)
        p.decal(m, fr, ca, cz, w, h, c.art(name.lower()), turn=turn)
    for k in range(9):
        r, col = divmod(k, 3)
        ca = COMING[0] + (col - 1) * (SHEET_W + GAP) + (0.04 if k == 4 else 0.0)
        cz = COMING[1] - (r - 1) * (SHEET_H + GAP) + (0.05 if col == 1 else -0.02 * col)
        p.decal(part(f"Coming{k + 1}"), FRONTW, ca, cz, SHEET_W, SHEET_H, c.art(f"coming-{k + 1}"), turn=COMING_TURN[k])
    # ---- tape: a touch of variation; pins and nails as they come
    p.vary(part("Tape"), 0.05, 0.4, seed=3, warm=0.02)
    H.jobs(p, c, "colour")

    # ---- light and shadow: soft, warm, broad. No edge lines on paper or cloth.
    p.occlude(0.4, tint=WARM_SHADOW, gamma=1.2)
    p.light(direction=(0.3, -0.5, 0.8), amount=0.12, sky=0.06)
    cloth = part("Banner", "Green")
    p.gradient(cloth, 2, 3.0, 15.0, dark=0.92, bright=1.04)
    # the sheets' folds: what faces down into a fold darkens a little more, what faces up catches light
    if cloth.any():
        up = N[cloth][:, 2]
        p.colour[cloth] = p.colour[cloth] * (1 + 0.10 * np.clip(up, -1, 1))[:, None]
    # the curling corner's underside is in its own shadow
    p.tint(part("BackMovie"), np.array([0.8, 0.76, 0.72]), 1.0)
    p.edges(0.02, 0.08, mask=part("Nail"), colour=(1.0, 0.95, 0.85))
