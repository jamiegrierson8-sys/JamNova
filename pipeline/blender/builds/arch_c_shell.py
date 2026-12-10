"""Architectural experiment C (C82), "The Loft Garage": the SHELL. A converted garage loft, hard and
angular, low-key with saturated accents: deep plum brick walls on a concrete base course, a
blue-grey slab with bold painted markings, and two oversized signal-orange steel portal frames
(their columns here, their rafters in the fit) with one bay of cross-bracing on the open side.

Scene coordinates shared with `arch_c_fit` (one pivot in Roblox): origin on the floor's top at the
middle of the open front edge; floor x -14..14, y 0..24; back wall's inside face y = 24, left
wall's x = -14. The fit (window, shutter, rafters, duct, neon, copings) is drawn in the same
coordinates; what it shades on the shell (under the duct, round the neon) is painted here by hand.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, box, chamfer, cut, jp, prism, rect

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "arch-study", "arch-c-shell-v1", "ARCHCS", 23.0
TEXTURE = 1024
BRICK, MORTAR, CONC, FLOOR, STEEL, BACK = (H.X[i] for i in range(6))

# ----------------------------------------------------------------- the plan (shared with the fit)
WALL_IN, WALL_OUT = 1.2, 2.4          # the brick skin, and the whole wall, thick
LEFT_TOP = 18.0                       # the left wall's top (flat)
def BACK_TOP(x):                      # the back wall's top: a monopitch rising to the open right
    return 18.6 + (x + 16.4) * (4.0 / 28.0)
def RAFTER(x):                        # the rafters' underside (in the fit)
    return 15.5 + (x + 14.0) * (4.0 / 28.0)
FRAMES = (3.0, 15.0)                  # the portal frames' planes (y)
COLS_X = (-13.0, 12.8)                # the columns' centres (x): against the left wall, on the open side
CD, CF, TF, TW = 2.2, 2.0, 0.55, 0.45  # column depth (x), flange width (y), flange and web thickness
DOOR = (5.0, 13.0, 12.5)              # the shutter's opening in the left wall: y from, y to, head
WIN = (-12.4, 0.4, 6.2, 14.6)         # the window's opening in the back wall: x0, x1, z0, z1
DUCT_Z = (16.2, 18.0)                 # the duct along the back wall (in the fit): its underside and top
NEON_Z = 14.42                        # the neon line under the window's lintel (in the fit)
LAMPS_X, LAMP_Z = (-9.5, 7.0), 12.2   # pendant lamps hung from the back rafter (in the fit): x, the shade's mouth

ATTACH = {"Desk": dict(at=(6.0, 24.0, 0.0), yaw=0.0, note="desk back edge on the wall; desk faces -Y")}
WITH = [dict(slug="desk-tier-05-v3", at=(6.0, 21.95, 0.0))]
WEIGHTS = {"Floor": 1.15, "Brick_*": 1.0, "Base": 0.8, "Pier*": 0.7, "Steel_*": 0.75, "Plate*": 0.6,
           "Brace*": 0.6, "WallBack_*": 0.06, "Slab": 0.12}
INFO = dict(name="Loft garage shell (experiment C)", category="architecture study",
            notes="Floor, walls, piers, steel columns and bracing of scene C. Same pivot as arch-c-fit-v1. "
                  "Desk place x -1..13, y 16..24 at floor level (z 0).")
CENTRE, RADIUS = (0.0, 12.0, 8.0), 24.0
VIEWS = [("third person", (0.28, -1.0, 0.42)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("entrance", (1.0, -0.15, 0.30)), ("back wall", (0.05, -1.0, 0.18)), ("from above", (0.2, -0.4, 1.6))]


def bx(x0, x1, y0, y1, z0, z1, w=0.0):
    b = box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)
    return chamfer(b, width=w) if w else b


FRONT = Frame((0, 0, 0), (0, -1, 0))          # p(x, z, d) with d = -y
SIDE = Frame((0, 0, 0), (1, 0, 0))            # p(y, z, d) with d = x


def ibeam_col(xc, yc, z0, z1):
    """A column: flanges facing +-x (one against the wall), the web in the frame's plane."""
    x0, x1, y0, y1 = xc - CD / 2, xc + CD / 2, yc - CF / 2, yc + CF / 2
    o = [(x0, y0), (x0 + TF, y0), (x0 + TF, yc - TW / 2), (x1 - TF, yc - TW / 2), (x1 - TF, y0), (x1, y0),
         (x1, y1), (x1 - TF, y1), (x1 - TF, yc + TW / 2), (x0 + TF, yc + TW / 2), (x0 + TF, y1), (x0, y1)]
    return prism(H.UP, H.ccw(o), z0, z1)


def hexbolt(fr, x, y, d, r=0.2, h=0.16):
    return prism(fr, H.ngon(x, y, r, 6), d, d + h)


def make():
    c = H.Asset(MOD)
    floor(c)
    walls(c)
    steel(c)
    return c.done()


# --------------------------------------------------------------------------- floor
def floor(c):
    # the slab's top course: the floor itself, with a threshold tongue out under the shutter
    o = [(-14.3, 0.0), (14.0, 0.0), (14.0, 24.3), (-14.3, 24.3), (-14.3, DOOR[1]), (-18.2, DOOR[1]), (-18.2, DOOR[0]), (-14.3, DOOR[0])]
    c.add("Floor", c.t(FLOOR, 0.45, 0.85), chamfer(prism(H.UP, H.ccw(o), -0.8, 0.0), width=0.12, where=H.at(H.UP, 0.0)))
    # under it, a step wider: the slab's body, a plinth the floor's top course sits in (its underside buried)
    o = [(-16.9, -0.35), (14.35, -0.35), (14.35, 26.9), (-16.9, 26.9), (-16.9, DOOR[1] + 0.35), (-18.55, DOOR[1] + 0.35), (-18.55, DOOR[0] - 0.35), (-16.9, DOOR[0] - 0.35)]
    c.add("Slab", c.t(BACK, 0.2, 0.4), prism(H.UP, H.ccw(o), -1.5, -0.5))


# --------------------------------------------------------------------------- walls, base course, piers
def walls(c):
    brick = c.t(BRICK, 0.4, 0.9)
    dark = c.t(BACK, 0.3, 0.5)
    x0, x1, z1, z2 = WIN
    # the back wall: a brick skin and the wall behind it, both cut for the window
    top = [(-16.6, -0.5), (13.6, -0.5), (13.6, BACK_TOP(13.6)), (-16.6, BACK_TOP(-16.6))]
    skin = prism(FRONT, H.ccw(top), -(24.0 + WALL_IN + 0.2), -24.0)
    skin = cut(skin, bx(x0, x1, 23.0, 26.0, z1, z2))
    c.add("Brick_Back", brick, skin)
    top2 = [(-16.4, -0.5), (13.3, -0.5), (13.3, BACK_TOP(13.3) - 0.25), (-16.4, BACK_TOP(-16.4) - 0.25)]
    back = prism(FRONT, H.ccw(top2), -(24.0 + WALL_OUT), -(24.0 + WALL_IN - 0.2))
    back = cut(back, bx(x0 + 0.1, x1 - 0.1, 24.5, 27.5, z1 + 0.1, z2 - 0.1))     # a little smaller: the skin's back face stays buried
    c.add("WallBack_B", dark, back)
    # the left wall: the same, cut for the shutter
    y0, y1, zh = DOOR
    skin = bx(-14.0 - WALL_IN - 0.2, -14.0, 0.4, 24.6, -0.5, LEFT_TOP)
    skin = cut(skin, bx(-17.0, -13.0, y0, y1, -1.0, zh))
    c.add("Brick_Left", brick, skin)
    back = bx(-14.0 - WALL_OUT, -14.0 - WALL_IN, 0.7, 24.6, -0.5, LEFT_TOP - 0.25)
    back = cut(back, bx(-18.0, -14.5, y0 + 0.1, y1 - 0.1, -1.0, zh - 0.1))
    c.add("WallBack_L", dark, back)
    # the concrete base course: one L, standing proud of the brick, chamfered along its top
    o = [(-14.45, 24.3), (-14.45, y1 + 1.3), (-13.6, y1 + 1.3), (-13.6, 23.6), (12.6, 23.6), (12.6, 24.3)]
    base = prism(H.UP, H.ccw(o), -0.2, 2.4)
    base = chamfer(base, width=0.22, where=H.at(H.UP, 2.4))
    c.add("Base", c.t(CONC, 0.35, 0.75), base)
    # piers where the walls stop at the open sides: brick, proud of the wall and taller than it, on a
    # concrete plinth and under a heavy concrete cap
    for name, (x0p, x1p, y0p, y1p, top) in (("F", (-16.9, -13.3, 0.35, 1.95, LEFT_TOP + 0.9)), ("B", (12.3, 13.9, 23.3, 26.9, BACK_TOP(13.9) + 0.4))):
        c.add("Brick_Pier" + name, brick, bx(x0p, x1p, y0p, y1p, -0.5, top))
        c.add("Pier_Plinth", c.t(CONC, 0.35, 0.75), chamfer(bx(x0p - 0.2, x1p + 0.2, y0p - 0.2, y1p + 0.2, -0.2, 2.6), width=0.2, where=H.at(H.UP, 2.6)))
        cap = chamfer(bx(x0p - 0.25, x1p + 0.25, y0p - 0.25, y1p + 0.25, top - 0.2, top + 1.0), width=0.22)
        c.add("Pier_Cap", c.t(CONC, 0.45, 0.95), cap)


# --------------------------------------------------------------------------- steel: columns and bracing
def steel(c):
    orange = c.t(STEEL, 0.45, 0.9)
    for yc in FRAMES:
        for xc in COLS_X:
            top = RAFTER(xc + CD / 2) + 0.3
            c.add("Steel_Col", orange, ibeam_col(xc, yc, 0.3, top))
            # a base plate and four chunky bolts
            c.add("Plate", c.t(STEEL, 0.3, 0.6), chamfer(bx(xc - 1.45, xc + 1.45, yc - 1.45, yc + 1.45, 0.0, 0.32), width=0.08, where=H.at(H.UP, 0.32)))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    c.add("Plate_Bolt", c.t(STEEL, 0.2, 0.5), hexbolt(H.UP, xc + sx * 1.1, yc + sy * 1.1, 0.30, r=0.2, h=0.22))
    # cross-bracing in the open bay: two flat bars, one behind the other, crossing at a boss
    xc = COLS_X[1]
    ya, yb = FRAMES[0] + 0.3, FRAMES[1] - 0.3
    za, zb = 1.0, 16.6
    for k, (p0, p1) in enumerate((((ya, za), (yb, zb)), ((ya, zb), (yb, za)))):
        d0 = xc - 0.3 if k == 0 else xc
        c.add("Brace", orange, prism(SIDE, H.ccw(H.band([p0, p1], 1.05)), d0, d0 + 0.3))
    ym, zm = (ya + yb) / 2, (za + zb) / 2
    for s in (-1, 1):
        fr = Frame((xc, 0, 0), (s, 0, 0))
        c.add("Brace_Boss", c.t(STEEL, 0.3, 0.7), prism(fr, H.ccw([(s * ym + dx, zm + dz) for dx, dz in H.ngon(0, 0, 0.8, 8)]), 0.3, 0.48))
        for a in range(4):
            ang = math.pi / 4 + a * math.pi / 2
            c.add("Plate_Bolt", c.t(STEEL, 0.2, 0.5), hexbolt(fr, s * ym + 0.46 * math.cos(ang), zm + 0.46 * math.sin(ang), 0.48, r=0.15, h=0.14))


# --------------------------------------------------------------------------- paint
def hash2(a, b, seed=0):
    h = np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453
    return h - np.floor(h)


def bricks(P, N, length=3.0, course=1.25, joint=0.13):
    """Oversized running bond on every brick face: (brick id hash, height within brick 0..1, mortar 0..1)."""
    horiz = np.where(np.abs(N[:, 1]) > np.abs(N[:, 0]), P[:, 0], P[:, 1])
    z = P[:, 2]
    row = np.floor(z / course)
    u = horiz / length + 0.5 * (row % 2)
    col = np.floor(u)
    fu, fz = (u - col) * length, (z / course - row) * course
    m = np.minimum(np.minimum(fu, length - fu), np.minimum(fz, course - fz))
    mortar = 1.0 - jp.smooth(joint * 0.5, joint * 0.5 + 0.03, m)
    return hash2(row, col), fz / course, mortar


def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    # ---- brick: deep plum, each brick its own value, dark recessed mortar, a warm caught top edge
    br = part("Brick_*")
    if br.any():
        Q, M = P[br], N[br]
        hid, h, mortar = bricks(Q, M)
        dark, light = np.array([0.19, 0.07, 0.17]), np.array([0.34, 0.13, 0.29])
        t = 0.40 + 0.38 * hid + 0.10 * (jp.noise(Q, 1.6, 3) - 0.5)
        col = dark[None] + (light - dark)[None] * t[:, None]
        col *= (0.85 + 0.30 * jp.smooth(0.0, 18.0, Q[:, 2]))[:, None]           # darker at the foot, lighter high up
        top = jp.smooth(0.72, 0.92, h) * (1 - mortar)                            # the brick's top edge catches the light
        col = col + top[:, None] * np.array([0.13, 0.06, 0.04])
        bot = (1 - jp.smooth(0.0, 0.22, h)) * (1 - mortar)
        col = col * (1 - 0.22 * bot)[:, None]
        col = col * (1 - mortar)[:, None] + np.array([0.12, 0.055, 0.11])[None] * mortar[:, None]
        put(br, col)
        # the reveals and ends: a touch darker
        walls_ = part("Brick_Back", "Brick_Left")
        side = walls_ & ((np.abs(N[..., 0]) > 0.5) & (P[..., 0] > -14.5) | (np.abs(N[..., 1]) > 0.5) & (P[..., 1] < 23.9))
        p.tint(side, np.array([0.75, 0.7, 0.85]), 1.0)
    # ---- concrete: cool light blue-grey, calm, a few shutter marks
    conc = part("Base", "Pier_*")
    p.vary(conc, 0.05, 1.2, seed=4)
    if conc.any():
        Q = P[conc]
        lines = np.abs(((Q[:, 2] + 0.2) % 2.4) - 1.2) > 1.13
        put(conc, p.colour[conc] * (1 - 0.10 * lines)[:, None])
    p.gradient(conc, 2, 0.0, 20.0, dark=0.82, bright=1.08)
    # ---- the floor: blue-grey concrete, saw cuts, markings
    fl = part("Floor")
    p.vary(fl, 0.05, 3.5, seed=6, warm=0.0)
    p.vary(fl, 0.025, 0.8, seed=8)
    if fl.any():
        Q, M = P[fl], N[fl]
        x, y = Q[:, 0], Q[:, 1]
        topf = M[:, 2] > 0.9
        col = p.colour[fl].copy()

        def paint_on(mask, colour, amount=0.92):
            nonlocal col
            m = mask & topf
            wear = 0.82 + 0.18 * jp.noise(Q[m], 0.35, 21)
            col[m] = col[m] * (1 - amount * wear)[:, None] + np.array(colour)[None] * (amount * wear)[:, None]

        # saw cuts every 7 studs
        for xc in (-7.0, 0.0, 7.0):
            g = np.abs(x - xc) < 0.06
            col[g & topf] *= 0.62
        for yc in (7.0, 14.0, 21.0):
            g = np.abs(y - yc) < 0.06
            col[g & topf] *= 0.62
        # the window's light falling on the floor, its mullions as a grid of shadow
        wx0, wx1, wz0, wz1 = -11.5, -0.5, 7.1, 13.7
        dirx, diry, dirz = 0.30, -0.62, -0.72
        zs = (24.0 - y) / -diry * -dirz                                         # the height on the window plane this floor point sees
        xs = x - dirx * (zs / -dirz)
        inside = (xs > wx0) & (xs < wx1) & (zs > wz0) & (zs < wz1)
        cx = (xs - wx0) / ((wx1 - wx0) / 4.0)
        cz = (zs - wz0) / ((wz1 - wz0) / 3.0)
        bars = (np.abs(cx - np.round(cx)) < 0.12) | (np.abs(cz - np.round(cz)) < 0.17)
        edge = np.minimum.reduce([xs - wx0, wx1 - xs, zs - wz0, wz1 - zs])
        lit = inside & ~bars & topf
        soft = jp.smooth(0.0, 0.6, edge)
        col[lit] = col[lit] + (np.array([0.20, 0.15, 0.07])[None] * soft[lit][:, None])
        # warm pools under the pendant lamps
        for lx in LAMPS_X:
            r = np.hypot(x - lx, (y - FRAMES[1]) * 1.1)
            g = np.exp(-(r / 3.6) ** 2) * topf
            col = col + g[:, None] * np.array([0.22, 0.14, 0.05])
        # the painted marks: a box round the desk place with a hazard edge in front
        bx0, bx1, by0, by1 = -1.0, 12.6, 16.6, 23.55
        wl = 0.42
        ring_ = (x > bx0) & (x < bx1) & (y > by0) & (y < by1) & ~((x > bx0 + wl) & (x < bx1 - wl) & (y > by0 + wl) & (y < by1 - wl))
        paint_on(ring_, (0.98, 0.78, 0.12))
        hz = (x > bx0 + wl) & (x < bx1 - wl) & (y > by0 + wl + 0.15) & (y < by0 + wl + 1.35)
        stripe = ((x + y) / 1.2) % 1.0 < 0.5
        paint_on(hz & stripe, (0.98, 0.78, 0.12))
        paint_on(hz & ~stripe, (0.07, 0.06, 0.09), 0.85)
        # corner ticks inside the box (white L marks)
        for cxk, cyk, sx, sy in ((bx0 + 1.0, by1 - 1.0, 1, -1), (bx1 - 1.0, by1 - 1.0, -1, -1)):
            a = (np.abs(x - cxk) < 0.18) & ((y - cyk) * sy > 0) & ((y - cyk) * sy < 1.6)
            b = (np.abs(y - cyk) < 0.18) & ((x - cxk) * sx > 0) & ((x - cxk) * sx < 1.6)
            paint_on(a | b, (0.92, 0.94, 0.96), 0.85)
        # a lane from the shutter: two yellow lines and white chevrons pointing in
        y0, y1 = DOOR[0] + 0.6, DOOR[1] - 0.6
        lane = ((np.abs(y - y0) < 0.2) | (np.abs(y - y1) < 0.2)) & (x > -14.3) & (x < -3.0)
        paint_on(lane, (0.98, 0.78, 0.12))
        ym = (y0 + y1) / 2
        for k in range(2):
            xk = -12.0 + 2.8 * k
            v = (np.abs((x - xk) - 0.55 * np.abs(y - ym)) < 0.32) & (np.abs(y - ym) < 2.4)
            paint_on(v, (0.92, 0.94, 0.96), 0.80)
        # the threshold tongue: black and yellow hazard stripes
        th = x < -14.25
        stripe = ((y - x) / 1.1) % 1.0 < 0.5
        paint_on(th & stripe, (0.98, 0.78, 0.12), 0.95)
        paint_on(th & ~stripe, (0.07, 0.06, 0.09), 0.9)
        # the bay number, stencilled big on the floor
        put(fl, col)
        num = fl & (P[..., 2] > -0.01) & (N[..., 2] > 0.9)
        p.decal(num, H.UP, 5.2, 10.6, 6.6, 4.4, c.art("bay-number"), amount=0.9)
        # the slab's edges: light top lip, darker down the face
        sides = fl & (N[..., 2] < 0.5)
        p.gradient(sides, 2, -0.5, 0.0, dark=0.7, bright=1.0)
    # ---- steel: signal orange
    st = part("Steel_*", "Brace", "Plate")
    p.vary(st, 0.03, 2.0, seed=11, warm=0.02)
    p.gradient(st, 2, 0.0, 19.0, dark=0.74, bright=1.06)
    bolts = part("Plate_Bolt", "Brace_Boss")
    p.tint(bolts, np.array([0.55, 0.42, 0.40]), 1.0)
    H.jobs(p, c, "colour")

    # ---- light and shadow
    p.occlude(0.85, tint=(0.36, 0.30, 0.55), gamma=1.1)
    p.light(direction=(0.35, -0.55, 0.76), amount=0.18, sky=0.12)
    # warm light on what faces up (flange tops, base course top, brick tops are painted above)
    up = (N[..., 2] > 0.85) & part("Steel_*", "Base", "Pier_*", "Plate", "Brace")
    p.add(up, np.array([1.0, 0.72, 0.38]), 0.22)
    p.edges(0.10, 0.40, mask=part("Steel_*", "Brace", "Plate", "Base", "Pier_*", "Floor"), colour=(1.0, 0.82, 0.6))
    # the fit's shadows on the shell: under the duct, under the shutter housing, behind the window lintel
    br = part("Brick_*", "Base")
    if br.any():
        Q = P[br]
        k = np.ones(len(Q))
        back = Q[:, 1] > 23.5
        under = back & (Q[:, 0] < 12.2) & (Q[:, 2] < DUCT_Z[0])
        k *= 1 - 0.55 * np.where(under, np.exp(-(DUCT_Z[0] - Q[:, 2]) / 1.3), 0.0)
        left = Q[:, 0] < -13.5
        house = left & (Q[:, 1] > DOOR[0] - 1.5) & (Q[:, 1] < DOOR[1] + 1.5) & (Q[:, 2] > DOOR[2]) & (Q[:, 2] < DOOR[2] + 4.5)
        k *= 1 - 0.35 * house
        lint = back & (Q[:, 0] > WIN[0] - 1.0) & (Q[:, 0] < WIN[1] + 1.0) & (Q[:, 2] > WIN[3]) & (Q[:, 2] < WIN[3] + 1.4)
        k *= 1 - 0.3 * lint
        p.colour[br] = p.colour[br] * k[:, None] * 1.0 + p.colour[br] * (1 - k)[:, None] * np.array([0.25, 0.3, 0.6])[None]
    # the corner: deeper
    corner = np.hypot(np.clip(P[..., 0] + 14.0, 0, None), np.clip(24.0 - P[..., 1], 0, None))
    cm = p.mask & ~part("Slab", "WallBack_*")
    p.colour[cm] = p.colour[cm] * (1 - 0.28 * np.exp(-corner[cm] / 3.5))[:, None]
    # the neon's cyan light painted onto the brick round the window head
    near = part("Brick_Back", "Base", "Brick_PierB", "Floor")
    if near.any():
        Q = P[near]
        dx = np.maximum(0, np.maximum(WIN[0] - 1.0 - Q[:, 0], Q[:, 0] - (WIN[1] + 1.0)))
        d = np.hypot(dx, (Q[:, 2] - NEON_Z) * 1.0)
        g = np.exp(-d / 2.4) * (Q[:, 1] > 23.0) * (1.0 - 0.6 * (Q[:, 2] > NEON_Z + 1.4))
        cyan = np.array([0.25, 0.95, 1.0])
        p.colour[near] = 1 - (1 - p.colour[near]) * (1 - cyan[None] * (0.7 * g)[:, None])
