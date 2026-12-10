"""The converted garage (C83), its SHELL: the floor slab, the left, right and back walls with the
back gable, the garage-door opening and the left window, wallpaper inside and cheap weatherboard
outside, chunky white skirting, the window (white frame, sill, a childhood bedsheet pinned up as a
curtain, a painted view of the sunny street), the two wall shelves on the right wall, a socket.

Room coordinates shared with `garage_front` and `garage_roof` (one pivot in Roblox): origin on the
floor's top at the middle of the front wall's inside face; floor x -13..13, y 0..24; walls 1 thick.
The roof's batten light and the window are painted as light pools on the floor here.

The jokes are the decorator's: the last strip of paper on the gable ran out short of the roof, the
piece under the shelves was hung sideways, and one shelf bracket holds on with far too many screws
and a lot of filler.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, box, chamfer, cut, jp, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-shell-v1", "GARSH", 20.0
TEXTURE = 1024
PAPER, TRIM, FLOOR, EXT, STEEL, BACK, SHEET, PANE, PIN = (H.X[i] for i in range(9))

# ----------------------------------------------------------------- the plan (shared with front and roof)
HALF, DEPTH = 13.0, 24.0                 # inside faces x = +-13, back y = 24, front y = 0
EAVE, RIDGE = 14.0, 21.0
SLOPE = (RIDGE - EAVE) / HALF
COS = HALF / math.hypot(HALF, RIDGE - EAVE)
RD, PLY, COVER = 0.8, 0.15, 0.35          # rafter depth, ceiling board and roof covering thickness


def roof_in(x):
    """The inside roof line: the rafters' underside."""
    return RIDGE - SLOPE * abs(x)


def deck_under(x):
    return roof_in(x) + RD / COS


def deck_top(x):
    """The ceiling boards' top, where the covering sits; the gables are cut to it."""
    return roof_in(x) + (RD + PLY) / COS


GARAGE = (-11.0, 3.0, 10.0)              # the garage-door opening in the back wall: x0, x1, head
WIN = (10.0, 17.0, 4.5, 9.5)             # the left window: y0, y1, z0, z1
OPEN_Y = 12.8                            # the sheet covers the window's front part, y < OPEN_Y
SHELVES = (7.0, 9.6)                     # the shelves' tops
SHELF_Y = (11.0, 17.0)
BATTEN = (5.0, 12.0, 11.6)               # the roof's batten light (its diffuser's underside), over the walk to the desk
SUN = (0.75, 0.5)                        # floor point = window point + z * SUN (the low sun's slant)
SKIRT_H, SKIRT_P = 0.9, 0.3

ATTACH = {"Desk": dict(at=(8.6, 24.0, 0.0), yaw=0.0, note="tier 1 desk back on the wall")}
WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
WEIGHTS = {"Floor": 1.0, "Paper": 1.0, "Skirt*": 1.1, "Win_*": 1.3, "LitPane": 1.6, "Sheet*": 1.6,
           "Shelf*": 1.3, "Bracket*": 1.0, "Screw*": 0.6, "Socket*": 1.0, "Ext": 0.3, "Slab": 0.12, "Pin*": 0.5}
INFO = dict(name="Converted garage: shell", category="architecture",
            notes="Floor, walls, window, skirting and shelves of the starter recording room (C83). Same pivot as "
                  "garage-front-v1 and garage-roof-v1. Desk on the back wall at x 5.5..11.7.")
CENTRE, RADIUS = (0.0, 12.0, 8.0), 21.0
VIEWS = [("gameplay", (4.0, -19.2, 5.0)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("from the left front", (-0.8, -1.0, 0.5)), ("back wall", (0.05, -1.0, 0.12)),
         ("from above left", (-0.6, -0.35, 1.0)), ("outside, back right", (0.8, 1.0, 0.45))]

FRONT = Frame((0, 0, 0), (0, -1, 0))     # p(x, z, d) with d = -y
SIDE = Frame((0, 0, 0), (1, 0, 0))       # p(y, z, d) with d = x
LEFTF = Frame((0, 0, 0), (-1, 0, 0))     # p(-y, z, d) with d = -x


def bx(x0, x1, y0, y1, z0, z1, top=0.0):
    b = box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)
    return chamfer(b, width=top, where=H.at(H.UP, max(z0, z1))) if top else b


def roof_cutter(lo=-30.0, hi=30.0):
    """Everything above the covering's underside, across the whole depth."""
    o = [(-17.0, deck_top(-17.0)), (0.0, deck_top(0.0)), (17.0, deck_top(17.0)), (17.0, 32.0), (-17.0, 32.0)]
    return prism(FRONT, H.ccw(o), lo, hi)


def make():
    c = H.Asset(MOD)
    floor(c)
    walls(c)
    skirting(c)
    window(c)
    shelves(c)
    return c.done()


# --------------------------------------------------------------------------- floor
def floor(c):
    c.add("Floor", c.t(FLOOR, 0.4, 0.8), bx(-14.3, 14.3, -1.3, 25.3, -0.6, 0.0, top=0.1))
    c.add("Slab", c.t(BACK, 0.2, 0.4), bx(-14.6, 14.6, -1.6, 25.6, -1.2, -0.5))


# --------------------------------------------------------------------------- walls
def walls(c):
    """Two skins, each one U: the plastered inside that carries the paper, and the weatherboard outside."""
    y0, y1, z0, z1 = WIN
    gx0, gx1, gz = GARAGE
    inner = [(-13.5, 0.0), (-13.0, 0.0), (-13.0, 24.0), (13.0, 24.0), (13.0, 0.0), (13.5, 0.0), (13.5, 24.5), (-13.5, 24.5)]
    outer = [(-14.0, 0.0), (-13.5, 0.0), (-13.5, 24.5), (13.5, 24.5), (13.5, 0.0), (14.0, 0.0), (14.0, 25.0), (-14.0, 25.0)]
    for name, o, w in (("Paper", inner, c.t(PAPER, 0.4, 0.9)), ("Ext", outer, c.t(EXT, 0.4, 0.9))):
        s = prism(H.UP, H.ccw(o), -0.5, 21.0)
        s = cut(s, roof_cutter())
        s = cut(s, bx(-15.0, -12.0, y0, y1, z0, z1))
        s = cut(s, bx(gx0, gx1, 23.0, 26.0, -1.0, gz))
        c.add(name, w, s)


def skirting(c):
    """Chunky white skirting, its top chamfered; it stops at the garage door's jambs and at the front wall's skirting."""
    w = c.t(TRIM, 0.6, 0.95)
    p0 = 0.32                                    # the front wall's own skirting runs in front of y 0..0.32
    left = [(-13.1, p0), (-13.0 + SKIRT_P, p0), (-13.0 + SKIRT_P, 24.0 - SKIRT_P), (GARAGE[0] - 1.3, 24.0 - SKIRT_P),
            (GARAGE[0] - 1.3, 24.1), (-13.1, 24.1)]
    right = [(GARAGE[1] + 1.3, 24.0 - SKIRT_P), (13.0 - SKIRT_P, 24.0 - SKIRT_P), (13.0 - SKIRT_P, p0), (13.1, p0),
             (13.1, 24.1), (GARAGE[1] + 1.3, 24.1)]
    for o in (left, right):
        c.add("Skirt", w, chamfer(prism(H.UP, H.ccw(o), -0.05, SKIRT_H), width=0.16, where=H.at(H.UP, SKIRT_H)))


# --------------------------------------------------------------------------- the window
def window(c):
    y0, y1, z0, z1 = WIN
    white = c.t(TRIM, 0.6, 0.95)
    # the window board inside, and its apron
    c.add("Win_Board", white, chamfer(bx(-13.62, -12.28, y0 - 0.75, y1 + 0.75, z0 - 0.32, z0 + 0.05), width=0.07,
                                      where=lambda e: H.at(H.UP, z0 + 0.05)(e) and min(v.co.x for v in e.verts) > -12.3))
    c.add("Win_Apron", white, bx(-13.08, -12.8, y0 - 0.4, y1 + 0.4, z0 - 0.85, z0 - 0.3))
    # lining in the reveal
    c.add("Win_Lining", white, bx(-13.62, -12.9, y0 - 0.05, y0 + 0.12, z0, z1 + 0.02),
          bx(-13.62, -12.9, y1 - 0.12, y1 + 0.05, z0, z1 + 0.02), bx(-13.58, -12.86, y0 + 0.08, y1 - 0.08, z1 - 0.12, z1 + 0.05))
    # the casing: jambs, and a prouder head with a cap
    c.add("Win_Casing", white, bx(-13.1, -12.76, y0 - 0.68, y0, z0 + 0.0, z1 + 0.05), bx(-13.1, -12.76, y1, y1 + 0.68, z0, z1 + 0.05))
    c.add("Win_Head", white, bx(-13.1, -12.66, y0 - 0.85, y1 + 0.85, z1, z1 + 0.62, top=0.12))
    # the window itself: a cheap white frame set back in the reveal, two lights and a top opener over the back one
    fr = c.t(TRIM, 0.5, 0.85)
    c.add("Win_Frame", fr, bx(-13.9, -13.46, y0 + 0.08, y0 + 0.5, z0 - 0.02, z1), bx(-13.9, -13.46, y1 - 0.5, y1 - 0.08, z0 - 0.02, z1))
    c.add("Win_Frame", fr, bx(-13.84, -13.38, y0 + 0.3, y1 - 0.3, z1 - 0.5, z1 - 0.1), bx(-13.84, -13.38, y0 + 0.3, y1 - 0.3, z0 + 0.03, z0 + 0.42))
    ym = (y0 + y1) / 2 + 0.1
    c.add("Win_Mullion", fr, bx(-13.76, -13.54, ym - 0.17, ym + 0.17, z0 + 0.3, z1 - 0.3))
    c.add("Win_Transom", fr, bx(-13.66, -13.6, ym + 0.1, y1 - 0.4, 7.95, 8.25))
    c.add("LitPane", H.kit.flat(PANE, 0.7), bx(-13.8, -13.73, y0 + 0.4, y1 - 0.4, z0 + 0.3, z1 - 0.3))
    # outside: a sill
    c.add("Win_Sill", fr, bx(-14.4, -13.8, y0 - 0.3, y1 + 0.3, z0 - 0.3, z0 + 0.1, top=0.06))
    # the bedsheet: pinned to the head casing, hanging in big folds over the front light, gathered at the foot
    top_z, foot_z = z1 + 0.5, z0 + 0.02
    c.add("Sheet", c.t(SHEET, 0.5, 0.9), H.kit.loft(H.UP, [(fold(y0 - 0.68, OPEN_Y - 0.8, 0.36, 9, -12.38, seed=0.6), foot_z),
                                                          (fold(y0 - 0.68, OPEN_Y - 0.25, 0.3, 9, -12.43, seed=0.3), (foot_z + top_z) / 2),
                                                          (fold(y0 - 0.68, OPEN_Y + 0.15, 0.2, 9, -12.5, seed=0.0), top_z)]))
    # drawing pins through it into the head
    for y in (y0 - 0.55, (y0 + OPEN_Y) / 2 - 0.4, OPEN_Y - 0.05):
        c.add("Pin", c.t(PIN, 0.5, 0.9), H.lathe(LEFTF, -y, top_z - 0.22, [(0.02, 12.9), (0.02, 12.3), (0.09, 12.3), (0.09, 12.22), (0.0, 12.2)], sides=8))


def fold(ya, yb, amp, n, x, seed=0.0):
    """A plan outline of a hanging sheet: a zigzag of n folds from ya to yb standing at x (folds reach
    amp out and back), with its thickness behind it; counter-clockwise."""
    t = 0.07
    front = []
    for i in range(n + 1):
        y = ya + (yb - ya) * i / n
        a = amp * (0.75 + 0.25 * math.sin(i * 1.7 + seed * 5.0))
        front.append((x + (a if i % 2 else -a * 0.5), y))
    back = [(px - t, py) for px, py in front[::-1]]
    o = front + back
    return o if area(o) > 0 else o[::-1]


def area(o):
    return 0.5 * sum(o[i][0] * o[(i + 1) % len(o)][1] - o[(i + 1) % len(o)][0] * o[i][1] for i in range(len(o)))


# --------------------------------------------------------------------------- shelves, socket
def shelves(c):
    white = c.t(TRIM, 0.6, 0.95)
    steel = c.t(STEEL, 0.35, 0.8)
    wy0, wy1 = SHELF_Y
    for k, zt in enumerate(SHELVES):
        zb = zt - 0.35
        c.add("Shelf", white, chamfer(bx(11.7, 13.1, wy0, wy1, zb, zt), width=0.05,
                                       where=lambda e: H.at(H.UP, zt)(e) and max(v.co.x for v in e.verts) < 11.75))
        for yb in (wy0 + 0.9, wy1 - 0.9):
            heavy = k == 0 and yb > 14.0
            # a pressed-steel bracket: a plate on the wall and a deep gusset under the board
            plate_h = 1.55 if heavy else 1.25
            c.add("Bracket", steel, bx(12.86, 13.05, yb - (0.34 if heavy else 0.22), yb + (0.34 if heavy else 0.22), zb - plate_h, zb + 0.02))
            g = [(13.05, zb + 0.02), (11.95, zb + 0.02), (11.95, zb - 0.16), (12.86, zb - plate_h + 0.12), (13.05, zb - plate_h + 0.12)]
            c.add("Bracket", steel, prism(FRONT, H.ccw(g), -(yb + 0.11), -(yb - 0.11)))
            if heavy:
                pts = [(-0.22, -0.2), (0.22, -0.2), (-0.22, -0.55), (0.22, -0.55), (0.0, -0.8), (-0.22, -1.05), (0.22, -1.05),
                       (0.0, -1.32), (-0.2, -1.36), (0.21, -1.4)]
            else:
                pts = [(0.0, -0.35), (0.0, -1.0)]
            for dy, dz in pts:
                c.add("Screw", c.t(STEEL, 0.6, 0.95), H.bolt(LEFTF, -(yb + dy), zb + dz, -12.86, r=0.085, sides=6))
    # the wall socket
    c.add("Socket", white, bx(12.86, 13.05, 18.66, 19.34, 0.94, 1.52, top=0.04))


# --------------------------------------------------------------------------- paint
def hash1(a, seed=0):
    h = np.sin(a * 127.1 + seed * 74.7) * 43758.5453
    return h - np.floor(h)


def paper(p, mask, crooked=(), short=(), sideways=()):
    """Plum wallpaper, a dated tone-on-tone stripe 1.5 wide, on the texels of `mask` that face into the
    room (the wall's along-coordinate is y on a side wall and x on the front and back).
    crooked: [(axis, u0, u1, degrees)] strips hung askew; short: [(axis, u0, u1, z)] strips that stop at z
    (bare plaster above); sideways: [(axis, u0, u1, z0, z1)] a piece hung on its side."""
    if not mask.any():
        return
    P, N = p.P[mask], p.N[mask]
    side = np.abs(N[:, 0]) > np.abs(N[:, 1])
    axis = np.where(side, 1, 0)
    u = np.where(side, P[:, 1], P[:, 0])
    z = P[:, 2]
    w = 1.5
    uu = u.copy()
    for ax, u0, u1, deg in crooked:
        m = (axis == ax) & (u > u0) & (u < u1)
        uu[m] = u[m] + 0.35 + (z[m] - 6.0) * math.tan(math.radians(deg))
    vert = np.ones(len(u), dtype=bool)
    for ax, u0, u1, z0, z1 in sideways:
        m = (axis == ax) & (u > u0) & (u < u1) & (z > z0) & (z < z1)
        uu[m] = z[m] + 0.5
        vert[m] = False
    f = (uu / w) % 2.0
    band = (f < 1.0)
    base, dark = np.array([0.361, 0.259, 0.365]), np.array([0.329, 0.231, 0.333])   # #5C425D, #543B55
    col = np.where(band[:, None], dark[None], base[None])
    # the dark stripe carries a faint pair of pinlines; the light one a faint column of small diamonds
    g = (uu / w) % 1.0
    pin = band & ((np.abs(g - 0.32) < 0.025) | (np.abs(g - 0.68) < 0.025))
    col[pin] = col[pin] * 1.06
    zz = np.where(vert, z, u)
    dia = ~band & ((np.abs(g - 0.5) * 4.0 + np.abs(((zz / 0.75) % 1.0) - 0.5) * 2.2) < 0.32)
    col[dia] = col[dia] * 1.07 + 0.008
    # bare plaster where a strip ran out, with a torn top edge
    for ax, u0, u1, zs in short:
        torn = zs + 0.03 * np.sin(u * 5.3) + 0.012 * u
        m = (axis == ax) & (u > u0) & (u < u1) & (z > torn)
        col[m] = np.array([0.74, 0.67, 0.62])
        lip = (axis == ax) & (u > u0) & (u < u1) & (z > torn - 0.12) & (z <= torn)
        col[lip] = col[lip] * 0.88 + np.array([0.06, 0.05, 0.05])
    # the sideways piece is a shade off: a different roll
    for ax, u0, u1, z0, z1 in sideways:
        m = (axis == ax) & (u > u0) & (u < u1) & (z > z0) & (z < z1)
        col[m] = col[m] * np.array([1.05, 1.0, 1.04])
    p.colour[mask] = col


def trim(p, mask):
    """The warm white of the skirting, casings, boards and frames."""
    p.fill(mask, np.array([0.949, 0.933, 0.894]))
    p.vary(mask, 0.025, 1.5, seed=13, warm=0.01)


def wall_light(p, mask, batten=BATTEN):
    """Lighter high and near the batten, darker low; the corners deeper."""
    if not mask.any():
        return
    P = p.P[mask]
    k = 0.84 + 0.2 * jp.smooth(0.0, 11.0, P[:, 2])
    r = np.hypot(np.hypot(P[:, 0] - batten[0], P[:, 1] - batten[1]), P[:, 2] - batten[2])
    k = k + 0.12 * np.exp(-(r / 10.0) ** 2)
    p.colour[mask] = p.colour[mask] * k[:, None]


def corners(p, mask):
    """Room corners and the foot of the walls a step deeper, broad and soft."""
    if not mask.any():
        return
    P, N = p.P[mask], p.N[mask]
    dx = np.minimum(np.abs(P[:, 0] + 13.0), np.abs(P[:, 0] - 13.0))
    dy = np.minimum(np.abs(P[:, 1]), np.abs(P[:, 1] - 24.0))
    on_side = np.abs(N[:, 0]) > 0.7
    on_end = np.abs(N[:, 1]) > 0.7
    d = np.where(on_side, dy, np.where(on_end, dx, np.minimum(dx, dy)))
    k = 1 - 0.13 * np.exp(-d / 1.4)
    wall = on_side | on_end
    k = k - wall * 0.07 * np.exp(-np.maximum(P[:, 2] - SKIRT_H, 0) / 0.9)
    p.colour[mask] = p.colour[mask] * k[:, None]


def window_pool(x, y, amount=1.0):
    """How much of the low sun through the open part of the left window falls on the floor at (x, y)."""
    y0, y1, z0, z1 = WIN
    zw = (x + 13.0) / SUN[0]                  # the height on the window this floor point sees
    yw = y - zw * SUN[1]
    inside = (zw > z0 + 0.4) & (zw < z1 - 0.3) & (yw > OPEN_Y + 0.25) & (yw < y1 - 0.4)
    ym = (y0 + y1) / 2 + 0.1
    bars = (np.abs(yw - ym) < 0.18) | (np.abs(zw - 8.1) < 0.18) & (yw > ym)
    edge = np.minimum.reduce([zw - z0 - 0.4, z1 - 0.3 - zw, yw - OPEN_Y - 0.25, y1 - 0.4 - yw])
    return (inside & ~bars) * jp.smooth(0.0, 0.45, edge) * amount


def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    # ---- the paper and the plaster
    pa = part("Paper")
    inside = pa & ((N[..., 0] > 0.7) & (P[..., 0] < -12.9) | (N[..., 0] < -0.7) & (P[..., 0] > 12.9) | (N[..., 1] < -0.7) & (P[..., 1] > 23.9))
    paper(p, inside, crooked=[(0, 4.4, 7.4, 2.2)], short=[(0, 4.4, 7.4, 15.4)], sideways=[(1, 12.2, 15.6, 1.4, 4.9)])
    reveal = pa & ~inside
    p.fill(reveal, np.array([0.86, 0.80, 0.74]))
    # filler round the over-screwed bracket
    if inside.any():
        Q = P[inside]
        yb, zb = SHELF_Y[1] - 0.9, SHELVES[0] - 0.35
        col = p.colour[inside].copy()
        cover = np.zeros(len(Q))
        for dy, dz, ry, rz in ((-0.5, -0.4, 0.42, 0.3), (0.52, -0.75, 0.45, 0.36), (-0.45, -1.25, 0.4, 0.32), (0.4, -1.5, 0.3, 0.26),
                               (-0.78, -0.95, 0.14, 0.14), (0.8, -0.3, 0.13, 0.13), (0.0, -1.85, 0.16, 0.14), (-0.9, -1.6, 0.12, 0.12)):
            r = np.hypot((Q[:, 1] - yb - dy) / ry, (Q[:, 2] - zb - dz) / rz)
            cover = np.maximum(cover, jp.smooth(1.0, 0.75, r))
        cover *= (Q[:, 0] > 12.9)
        col = col * (1 - 0.85 * cover)[:, None] + np.array([0.86, 0.83, 0.78])[None] * (0.85 * cover)[:, None]
        put(inside, col)
    # ---- the outside: painted weatherboard, each board lighter at its foot where it laps out
    ex = part("Ext")
    p.fill(ex, np.array([0.86, 0.82, 0.70]))
    if ex.any():
        Q = P[ex]
        h = ((Q[:, 2] + 0.5) / 1.3) % 1.0
        put(ex, p.colour[ex] * (0.86 + 0.16 * jp.smooth(0.0, 0.9, 1.0 - h))[:, None])
        p.gradient(ex, 2, 0.0, 14.0, dark=0.85, bright=1.04)
    p.vary(ex, 0.03, 3.0, seed=21)
    # ---- the trims
    whites = part("Skirt", "Win_*", "Shelf", "Socket")
    trim(p, whites)
    # ---- the floor: painted concrete, soft patches, one old oil stain where the car stood
    fl = part("Floor")
    p.fill(fl, np.array([0.478, 0.518, 0.627]))
    p.vary(fl, 0.05, 4.0, seed=6)
    p.vary(fl, 0.025, 1.1, seed=8)
    if fl.any():
        Q = P[fl]
        x, y = Q[:, 0], Q[:, 1]
        col = p.colour[fl].copy()
        top = N[fl][:, 2] > 0.9
        # where the paint has worn to bare concrete along the old car tracks
        for xt in (-6.5, -1.0):
            wear = np.exp(-((x - xt) / 0.9) ** 2) * jp.smooth(9.0, 22.0, y) * (0.5 + 0.5 * jp.noise(Q, 0.8, 31))
            col = col * (1 - 0.25 * wear)[:, None] + np.array([0.62, 0.62, 0.62])[None] * (0.25 * wear)[:, None]
        # the oil stain: a dark soft blot with a darker heart, a little ragged
        r = np.hypot((x - 0.8) / 1.5, (y - 19.4) / 1.1) + 0.18 * (jp.noise(Q, 0.5, 41) - 0.5)
        stain = np.clip(1.2 - r, 0, 1) ** 0.8
        heart = np.clip(0.75 - r, 0, 1) / 0.75
        col = col * (1 - 0.42 * stain[:, None] - 0.18 * heart[:, None]) + np.array([0.05, 0.04, 0.09])[None] * (0.12 * stain)[:, None]
        # a few drops of plum paint by the right wall (someone painted a wall here once)
        for dx, dy, rr in ((12.1, 7.4, 0.14), (11.6, 8.1, 0.09), (12.4, 10.6, 0.11), (11.9, 12.5, 0.08)):
            d = np.hypot(x - dx, y - dy)
            col[d < rr] = np.array([0.43, 0.25, 0.42])
        col[~top] = col[~top] * 0.8
        put(fl, col)
    # ---- the slab outside, a darker concrete
    p.fill(part("Slab"), np.array([0.42, 0.42, 0.44]))
    # ---- steel brackets and screws, the socket's face
    st = part("Bracket", "Screw")
    p.fill(st, np.array([0.29, 0.31, 0.36]))
    p.fill(part("Screw"), np.array([0.74, 0.75, 0.78]))
    p.vary(st, 0.04, 0.8, seed=3)
    so = part("Socket")
    if so.any():
        Q = P[so]
        face = N[so][:, 0] < -0.7
        slot = face & (((np.abs(Q[:, 1] - 18.88) < 0.03) | (np.abs(Q[:, 1] - 19.12) < 0.03)) & (np.abs(Q[:, 2] - 1.27) < 0.07)
                       | (np.abs(Q[:, 1] - 19.0) < 0.03) & (np.abs(Q[:, 2] - 1.1) < 0.06))
        col = p.colour[so].copy()
        col[slot] = np.array([0.2, 0.18, 0.2])
        sw = face & (np.abs(Q[:, 1] - 19.0) < 0.09) & (np.abs(Q[:, 2] - 1.42) < 0.04)
        col[sw] = np.array([0.85, 0.25, 0.2])
        put(so, col)
    # ---- the sheet: a childhood bedsheet, mustard with big cream stars
    sh = part("Sheet")
    p.fill(sh, np.array([0.91, 0.70, 0.23]))
    p.decal(sh, SIDE, (WIN[0] - 0.75 + OPEN_Y) / 2, 7.25, 6.0, 6.0, c.art("sheet-print"), amount=1.0)
    if sh.any():
        Q = P[sh]
        fy = N[sh][:, 1]
        put(sh, p.colour[sh] * (0.9 + 0.16 * np.clip(fy * -1.0 + 0.3, -0.6, 1.0))[:, None])
    p.fill(part("Pin"), np.array([0.88, 0.28, 0.23]))
    # ---- the window: a sunny street painted on the glass
    pane = part("LitPane")
    p.fill(pane, np.array([0.7, 0.85, 0.97]))
    p.decal(pane & (N[..., 0] > 0.5), SIDE, (WIN[0] + WIN[1]) / 2, (WIN[2] + WIN[3]) / 2, 7.0, 5.0, c.art("street"), amount=1.0)
    H.jobs(p, c, "colour")

    # ---- light and shadow
    lit_free = p.mask & ~pane
    p.occlude(0.42, tint=(0.62, 0.52, 0.50), gamma=1.0, mask=lit_free)
    p.light(direction=(0.25, -0.45, 0.86), amount=0.12, sky=0.08, mask=lit_free & ~part("Floor", "Paper"))
    wall_light(p, inside)
    corners(p, inside | part("Floor"))
    # the floor: the batten's broad cool pool, and the low sun through the window
    fl = part("Floor")
    if fl.any():
        Q = P[fl]
        x, y = Q[:, 0], Q[:, 1]
        r = np.hypot(x - BATTEN[0], (y - BATTEN[1]) * 1.15)
        pool = np.exp(-(r / 7.5) ** 2)
        col = p.colour[fl] * (0.86 + 0.0 * pool)[:, None]
        col = 1 - (1 - col) * (1 - np.array([0.42, 0.45, 0.48])[None] * pool[:, None])
        sun = window_pool(x, y)
        col = 1 - (1 - col) * (1 - np.array([0.62, 0.48, 0.24])[None] * sun[:, None])
        put(fl, col)
    # the sun's patch reaches the skirting and wall opposite? no: it stays on the floor. Daylight on the reveal and sill
    near = part("Win_*", "Sheet")
    if near.any():
        Q = P[near]
        g = np.exp(-np.maximum(0, Q[:, 0] + 13.6) / 1.2) * (Q[:, 1] > OPEN_Y - 0.5)
        put(near, 1 - (1 - p.colour[near]) * (1 - np.array([0.35, 0.3, 0.18])[None] * (0.6 * g)[:, None]))
    # the sheet glows a little where the sun is behind it
    if sh.any():
        Q = P[sh]
        g = jp.smooth(WIN[2], WIN[3], Q[:, 2]) * (Q[:, 1] > WIN[0]) * 0.18
        put(sh, p.colour[sh] + g[:, None] * np.array([0.5, 0.4, 0.15])[None])
    # the shelves' boards cast a soft shadow on the paper under them
    if inside.any():
        Q = P[inside]
        k = np.ones(len(Q))
        for zt in SHELVES:
            along = jp.smooth(SHELF_Y[0] - 0.5, SHELF_Y[0] + 0.4, Q[:, 1]) * jp.smooth(SHELF_Y[1] + 0.5, SHELF_Y[1] - 0.4, Q[:, 1])
            under = (Q[:, 0] > 12.9) & (Q[:, 2] < zt - 0.35)
            k *= 1 - 0.2 * under * along * np.exp(-(zt - 0.35 - Q[:, 2]) / 0.6)
        put(inside, p.colour[inside] * k[:, None])
