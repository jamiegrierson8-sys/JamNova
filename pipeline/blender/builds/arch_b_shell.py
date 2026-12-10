"""Scene B of the three architectural experiments (C82), "Pop Block Studio": the SHELL.

A bright, graphic creator studio in the spirit of a simulator hub: stacked cobalt-and-yellow
block pillars, a warm white wall over a sky-blue wainscot, a teal diamond floor with a navy
border. This asset is the floor slab, the two thick walls (with their openings cut) and the
three block pillars; the trims, the arch, the window, the stage and the skyline are the fit
(`arch_b_fit`), drawn in the same coordinates.

Coordinates (C82 frame): origin on the floor's top at the middle of the open front edge; floor
x -14..14, y 0..24; the back wall's inside face at y = 24, the left wall's at x = -14.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, UP, box, chamfer, jp, kit, ngon, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "arch-study", "arch-b-shell-v1", "ARCHBS", 26.0
TEXTURE = 1024
CREAM, COBALT, YELLOW, CORAL, AQUA, TEAL, NAVY, SKY = (H.X[i] for i in range(8))

STAGE_Z = 1.0                                   # the stage's top (the fit's): the desk stands on it
ATTACH = {"Desk": dict(at=(6.0, 24.0, STAGE_Z), yaw=0.0, note="desk back edge on the wall; desk faces -Y; on the stage, 1.0 high")}
WITH = [dict(slug="desk-tier-05-v3", at=(6.0, 21.95, STAGE_Z))]
WEIGHTS = {"Tile?": 1.25, "Border": 1.0, "Pinstripe": 1.2, "FloorBase": 0.2, "Wall_In": 1.0, "Wall_Out": 0.12, "Landing": 0.3, "Pier*": 0.9}
INFO = dict(name="Arch study B: Pop Block Studio, shell", category="architecture study",
            notes="C82 experiment. Floor, walls and block pillars; the fit (arch-b-fit-v1) shares the origin.")
VIEWS = [("third person", (0.45, -0.82, 0.40)), ("overview, front right", (0.78, -0.62, 0.62)),
         ("entrance", (0.95, 0.05, 0.22)), ("window", (0.25, -0.95, 0.12)), ("from above", (0.30, -0.35, 1.0))]
CENTRE, RADIUS = (0.0, 12.0, 9.0), 22.0

# the openings, shared with the fit (the fit's frames fill them)
DOOR_Y, DOOR_W, DOOR_SPRING, BAND = 11.0, 8.0, 8.5, 1.8      # arched doorway in the left wall: middle, width, springing, band
WIN_X, WIN_Z, WIN_R = -5.9, 12.5, 4.4                         # round window in the back wall: middle and the frame's outer radius
LOW, HIGH = 6.6, 10.2                                         # the wainscot's top: along the walls, and behind the stage
STAGE_X = (-1.2, 13.4)                                        # where the wainscot rises behind the stage


def bx(x0, x1, y0, y1, z0, z1, w=0.0):
    b = box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)
    return chamfer(b, width=w) if w else b


def tb(cell, z0, z1, a=None, b=None, top=0.08):
    """A block's own fall of light: darker at its foot, lighter at its top (cobalt kept deep)."""
    deep = cell == COBALT
    return kit.tone(cell, z0, z1, (0.14 if deep else 0.25) if a is None else a, (0.66 if deep else 0.85) if b is None else b, top)


def door_outline(half, z0, steps=9):
    """The arched opening (in the left wall's plane: p(y, z)), `half` its half-width."""
    pts = [(DOOR_Y - half, z0), (DOOR_Y + half, z0)]
    pts += [(DOOR_Y + half * math.cos(math.pi * k / steps), DOOR_SPRING + half * math.sin(math.pi * k / steps)) for k in range(steps + 1)]
    return pts


def win_outline(r):
    return [(WIN_X + r * math.cos(math.radians(15 + 30 * k)), WIN_Z + r * math.sin(math.radians(15 + 30 * k))) for k in range(12)]


LEFT = Frame((-14.0, 0.0, 0.0), (1, 0, 0))       # p(y, z, out into the room)
BACK = Frame((0.0, 24.0, 0.0), (0, -1, 0))       # p(x, z, out into the room)


def make():
    c = H.Asset(MOD)
    # the floor: a thick slab, its two open edges on show
    # (a top slab and a base under it, so the unseen underside takes almost no texture)
    floor(c)
    c.add("FloorBase", tb(NAVY, -1.5, 0.0), bx(-14.6, 13.94, 0.13, 24.6, -1.5, -0.35, w=0.12))
    c.add("Landing", tb(TEAL, -1.5, 0.0), bx(-19.6, -15.9, DOOR_Y - 5.0, DOOR_Y + 5.0, -1.5, 0.0, w=0.15))
    # the walls: an inside skin (what the camera sees) and an outside skin (the house's other face), as one L each
    inner = prism(UP, [(-15.0, 0.06), (-14.0, 0.06), (-14.0, 24.0), (14.05, 24.0), (14.05, 25.0), (-15.0, 25.0)], -1.45, 20.0)
    outer = prism(UP, [(-16.0, 0.1), (-15.0, 0.1), (-15.0, 25.0), (13.9, 25.0), (13.9, 26.0), (-16.0, 26.0)], -1.4, 19.9)   # (the skins meet back to back: no sliver between them)
    holes = lambda: [prism(LEFT, door_outline(DOOR_W / 2 + BAND - 0.3, 0.2), -2.6, 0.6), prism(BACK, win_outline(WIN_R - 0.3), -2.6, 0.6)]
    for name, wall in (("Wall_In", inner), ("Wall_Out", outer)):
        for hole in holes():
            wall = H.cut(wall, hole)
        c.add(name, tb(CREAM, 0.0, 20.0), wall)
    # the block pillars: the corner one, and a pier finishing each wall at the open side
    corner(c)
    pier(c, "PierL", -14.95, 0.6, 2.3, 2.0)
    pier(c, "PierR", 14.8, 25.0, 1.8, 2.3)
    return c.done()


TILE = 4.8                                       # the diamonds' size along x and y
FIELD = (-11.95, 11.95, 2.05, 21.95)             # inside the navy border (1.7) and the yellow pinstripe (0.35)


def clip(poly, x0, x1, y0, y1):
    """A convex outline clipped to a rectangle (Sutherland-Hodgman)."""
    for axis, lim, keep in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        out = []
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            ina, inb = (a[axis] - lim) * keep >= 0, (b[axis] - lim) * keep >= 0
            if ina:
                out.append(a)
            if ina != inb:
                t = (lim - a[axis]) / (b[axis] - a[axis])
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        poly = out
        if not poly:
            return []
    return poly


def floor(c):
    """The floor's top as geometry: a navy border, a yellow pinstripe, and the field cut into diamonds
    of two colours, each tile its own piece (its own island in the texture)."""
    z0, z1 = -0.4, 0.0
    x0, x1, y0, y1 = FIELD
    c.add("Border", kit.flat(NAVY, 0.5), H.ring(UP, H.rect(-0.3, 12.3, 28.6, 24.6), H.rect(0.0, 12.0, 24.6, 20.6), z0, z1))
    c.add("Pinstripe", kit.flat(YELLOW, 0.6), H.ring(UP, H.rect(0.0, 12.0, 24.6, 20.6), H.rect(0.0, 12.0, x1 - x0, y1 - y0), z0, z1 + 0.05))   # (a hair proud: never in one plane with its neighbours)
    s = TILE
    for u in range(int(math.floor((x0 + y0) / s)) - 1, int(math.ceil((x1 + y1) / s)) + 1):
        for v in range(int(math.floor((x0 - y1) / s)) - 1, int(math.ceil((x1 - y0) / s)) + 1):
            dia = [((a + b) / 2, (a - b) / 2) for a, b in ((u * s, v * s), ((u + 1) * s, v * s), ((u + 1) * s, (v + 1) * s), (u * s, (v + 1) * s))]
            dia = clip(dia, x0, x1, y0, y1)
            if len(dia) < 3 or abs(0.5 * sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(dia, dia[1:] + dia[:1]))) < 0.02:
                continue
            if 0.5 * sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(dia, dia[1:] + dia[:1])) < 0:
                dia.reverse()
            sand = (u + v) % 2 == 0
            c.add("TileA" if sand else "TileB", kit.flat(AQUA if sand else TEAL, 0.6), prism(UP, dia, z0, z1))


# tiers: (foot, top, how far it steps in, colour)
TIERS = [(2.0, 2.6, 0.30, YELLOW), (2.6, 7.4, 0.55, COBALT), (7.4, 8.0, 0.35, YELLOW), (8.0, 13.4, 0.72, COBALT),
         (13.4, 14.0, 0.52, YELLOW), (14.0, 19.6, 0.85, COBALT), (19.6, 21.0, 0.30, YELLOW), (21.0, 23.6, 0.70, COBALT),
         (23.6, 24.4, 0.40, YELLOW), (24.4, 25.3, 1.15, COBALT)]


def corner(c):
    """The corner pillar: a square stack against both walls, stepping in on its two free sides;
    above the wall top it takes the walls' whole thickness and becomes a tower."""
    p0 = 3.8
    c.add("Pillar", tb(COBALT, -0.3, 2.0), bx(-14.4, -14.0 + p0, 24.0 - p0, 24.4, -0.3, 2.0, w=0.16))
    for z0, z1, s, cell in TIERS:
        above = z0 >= 19.5
        x0, y1 = (-16.0 - 0.4 + s, 26.0 + 0.4 - s) if above else (-14.4, 24.4)
        c.add("Pillar", tb(cell, z0, z1), bx(x0, -14.0 + p0 - s, 24.0 - p0 + s, y1, z0, z1, w=0.16 if cell is COBALT else 0.12))


def pier(c, name, cx, cy, hx, hy):
    """A free-standing stack finishing a wall at the open side: it steps in on every side."""
    c.add(name, tb(COBALT, -1.8, 2.0), bx(cx - hx, cx + hx, cy - hy, cy + hy, -1.72, 2.0, w=0.18))
    for z0, z1, s, cell in TIERS:
        s = min(s, 0.8) if z0 < 19.5 else s * 0.85
        c.add(name, tb(cell, z0, z1), bx(cx - hx + s, cx + hx - s, cy - hy + s, cy + hy - s, z0, z1, w=0.16 if cell is COBALT else 0.12))


# --------------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N
    x, y, z = P[..., 0], P[..., 1], P[..., 2]

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    def rgb(h):
        return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])

    up = N[..., 2] > 0.7
    # the floor: big two-tone diamonds inside a navy border with a yellow pinstripe
    # (each colour is its own piece of geometry, so every colour edge lies on a polygon edge: crisp at any texel density)
    floor = part("Tile?", "Border", "Pinstripe")
    top = floor & up & (z > -0.05)
    s = TILE
    u, v = np.floor((x + y) / s), np.floor((x - y) / s)
    put(part("TileA") & up, rgb("#F2C285"))
    put(part("TileB") & up, rgb("#FF8A3D"))
    edge = np.minimum.reduce([y, 14.0 - x, 24.0 - y, x + 14.0])
    put(part("Border") & up, rgb("#1B2456"))
    put(part("Pinstripe") & up, rgb("#FFC72C"))
    # each diamond a soft cushion of light: lighter towards its upper-left edge, so the field reads as tiles, not print
    fu, fv = (x + y) / s - u, (x - y) / s - v
    tile = top & (edge >= 2.05)
    if tile.any():
        rim = np.minimum.reduce([fu, 1 - fu, fv, 1 - fv])[tile]
        k = 1.0 + 0.07 * np.clip(1 - rim / 0.10, 0, 1) * (fu[tile] > 0.5) - 0.05 * np.clip(1 - rim / 0.08, 0, 1) * (fu[tile] <= 0.5)
        p.colour[tile] = np.clip(p.colour[tile] * k[:, None], 0, 1)
    side = (part("Tile?", "Border", "Pinstripe", "FloorBase", "Landing") & ~top & ~(part("Landing") & up))
    put(side, rgb("#1B2456") * (0.72 + 0.35 * np.clip((z[side] + 1.5) / 1.5, 0, 1))[:, None])
    land = part("Landing") & up
    put(land, rgb("#FF8A3D"))
    # the walls: warm white above, sky blue below the dado (higher behind the stage)
    walls = part("Wall_In", "Wall_Out")
    behind = (x > STAGE_X[0]) & (x < STAGE_X[1]) & (y > 23.5)
    line = np.where(behind, HIGH, LOW)
    lower = walls & (z < line)
    cream = rgb("#FFF3DC")
    put(walls & ~lower, cream * (0.95 + 0.06 * np.clip((z - line) / 9.0, 0, 1))[..., None][walls & ~lower])
    sky = rgb("#4A8CF2")
    put(lower, sky * (0.80 + 0.22 * np.clip(z / np.maximum(line, 1e-3), 0, 1))[..., None][lower])
    # behind the stage a sunburst: broad rays of a lighter blue fanning up from the desk's place
    fan = lower & behind & (y < 24.2)
    if fan.any():
        a = np.degrees(np.arctan2(z[fan] - 0.0, x[fan] - 6.0))
        ray = (np.abs(((a - 90.0) / 14.0 + 0.5) % 1.0 - 0.5) < 0.24)
        p.colour[fan] = np.where(ray[:, None], p.colour[fan] * 1.16 + 0.03, p.colour[fan])
    # the wainscot as oversized blocks: broad soft joints in running bond, quiet
    if lower.any():
        along = np.where(np.abs(N[..., 0]) > 0.5, y, x)[lower]
        zz = z[lower]
        row = np.floor(zz / 2.2)
        off = (row % 2) * 2.0
        dx = np.abs(((along + off) % 4.0) - 2.0) - 2.0
        dz = np.abs((zz % 2.2) - 1.1) - 1.1
        joint = np.clip(1 - np.minimum(-dx, -dz) / 0.06, 0, 1)
        p.colour[lower] = p.colour[lower] * (1 - 0.16 * joint)[:, None]
    # painted shadow from the fit (another asset): under the cornice, on the floor along the skirting and round the stage
    wall_in = part("Wall_In")
    under = wall_in & (z < 17.0)
    p.colour[under] *= (1 - 0.22 * np.clip(1 - (17.0 - z[under]) / 2.5, 0, 1))[:, None]
    near = top & (edge < 3.5)
    if near.any():
        wall_d = np.minimum(24.0 - y, x + 14.0)[near]
        p.colour[near] *= (1 - 0.30 * np.clip(1 - (wall_d - 0.9) / 1.6, 0, 1) * (wall_d > 0.85))[:, None]
    st = top & (y > 15.0) & (x > -3.0)
    if st.any():
        X, Y = x[st], y[st]
        # distance outside the stage's lower step (a rounded rectangle x -1.6..13.7, front y 17.8, corners r 3.6)
        cx = np.clip(X, -1.6 + 3.6, 13.7 - 3.6)
        cy = np.maximum(Y, 17.8 + 3.6)
        d = np.where(Y > 21.4, np.maximum(-1.6 - X, X - 13.7), np.hypot(X - cx, Y - cy) - 3.6)
        p.colour[st] *= (1 - 0.32 * np.clip(1 - d / 1.4, 0, 1) * (d > -0.05))[:, None]
    # the ring's pink glow on the floor round the stage (the Neon is the fit's)
    if st.any():
        glow = np.clip(1 - np.maximum(d, 0) / 2.2, 0, 1) ** 1.6 * (d > -0.05)
        p.colour[st] = p.colour[st] + (glow * 0.58)[:, None] * (np.array([1.0, 0.33, 0.62]) - p.colour[st])
    H.jobs(p, c, "colour")

    # light and shadow: the colours are the light; painted occlusion kept broad and clean (smoothed, never speckled)
    soften(p, 6)
    blocks = part("Pillar", "Pier*")
    p.occlude(0.42, gamma=1.5, mask=p.mask & ~top)
    p.occlude(0.30, gamma=2.0, mask=top)
    p.light(amount=0.10, sky=0.05, mask=blocks)
    p.edges(0.05, 0.30, mask=blocks | part("FloorBase", "Landing") | (part("Border") & ((y < 0.6) | (x > 13.4))))


def soften(p, r):
    """The baked occlusion blurred within each island (a box blur of r texels, weighted by the mask),
    so big flat surfaces carry soft shadow without the bake's grain."""
    m = p.mask.astype(np.float64)
    a = p.ao * m

    def blur(img):
        for axis in (0, 1):
            c = np.cumsum(np.pad(img, [(r + 1, r) if i == axis else (0, 0) for i in range(2)]), axis=axis)
            img = (np.take(c, range(2 * r + 1, c.shape[axis]), axis=axis) - np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis=axis))
        return img
    w = blur(m)
    p.ao = np.where(p.mask & (w > 1e-6), blur(a) / np.maximum(w, 1e-6), p.ao)
