"""The converted garage, stripped back (C84): the POSTERS v2, three things only, built beside v1:

- the BANNER over the garage door, a plain warm-white bedsheet hand-painted "ROAD TO 1,000,000
  SUBSCRIBERS" in tomato red and dark slate, with the progress bar whose sliver is "3 (one is mum)";
- the GREEN SCREEN behind the desk, a lime bedsheet on three nails, as v1;
- DREAM BIG, a pigeon on a wheelie bin at sunset, on the front wall by the house door, two tapes.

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
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-posters-v2", "GARPO2", 16.0
TEXTURE = 1024
SHEET, LIME, PAPER, TAPE, NAIL, BACK_C = (H.X[i] for i in range(6))

# the walls' inside faces as drawing planes: p(across, up, out of the wall)
BACKW = Frame((0, 24, 0), (0, -1, 0))      # across = x
LEFTW = Frame((-13, 0, 0), (1, 0, 0))      # across = y
RIGHTW = Frame((13, 0, 0), (-1, 0, 0))     # across = -y
FRONTW = Frame((0, 0, 0), (0, 1, 0))       # across = -x

T, OFF = 0.05, 0.02                         # paper thickness; how far a sheet stands off its wall

# the pictures (in the art script) and where they lie: (frame, across centre, up centre, width, height)
BANNER_NAILS = ((-8.85, 14.95), (0.85, 15.05))       # centred over the garage door (x = -4); roof line z 14 at the eaves
BANNER_PIC = (-4.0, 13.33, 9.6, 2.76)    # under the y = 18 tie beam as the gameplay camera sees it (z 14.77)
DREAM = (7.0, 6.2, 3.6, 4.6)               # front wall slot F1: x -8.8..-5.2, z 3.9..8.5
GREEN_NAILS = ((5.35, 10.45), (8.75, 10.3), (12.15, 10.45))

WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
WEIGHTS = {"Banner": 1.45, "Dream": 1.2, "Green": 0.35, "Back*": 0.05, "Tape": 0.35, "Nail*": 0.2}
INFO = dict(name="Garage posters (stripped back)", category="architecture: garage room",
            notes="Banner, green screen and DREAM BIG of the stripped-back garage (C84), in room coordinates; "
                  "same pivot as garage-shell-v1.")
CENTRE, RADIUS = (0.0, 12.0, 8.0), 19.0
VIEWS = [("gameplay camera", (4.0, -19.2, 5.0)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("front wall", (0.12, 1.0, 0.12)),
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
    dream(c)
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


# --------------------------------------------------------------------------- DREAM BIG
def dream(c):
    """Taped along the top only; the bottom stands a little off the wall."""
    ca, cz, w, h = DREAM
    turn = -0.8
    sheet(c, "Dream", FRONTW, flat_grid(ca, cz, w, h, nx=1, nz=3, turn=turn,
                                        lift=lambda u, v: 0.12 * v ** 2), c.t(PAPER, 0.6, 0.7))
    for a, z, sx, sz in corners(ca, cz, w, h, turn)[:2]:
        tape(c, FRONTW, a, z, 45 * sx * sz + turn, OFF + T - 0.005)


# --------------------------------------------------------------------------- paint
WARM_SHADOW = (0.52, 0.42, 0.36)


def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    # ---- the banner: a plain warm-white sheet, then the lettering
    bn = part("Banner")
    if bn.any():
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
    ca, cz, w, h = DREAM
    p.decal(part("Dream"), FRONTW, ca, cz, w, h, c.art("dream"), turn=-0.8)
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
