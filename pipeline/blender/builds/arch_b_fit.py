"""Scene B of the three architectural experiments (C82), "Pop Block Studio": the FIT.

Everything with shape that dresses the shell (`arch_b_shell`), in the same coordinates: a thick
stepped skirting and a heavy dado that steps up over the stage, a three-step cornice with a
skyline of block merlons rising to a stepped crown over the stage, the arched doorway (coral
voussoirs, a big yellow keystone), the round window (a thick yellow ring with cobalt clamps),
and the low rounded stage the desk stands on, ringed with pink Neon.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, UP, box, chamfer, jp, kit, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "arch-study", "arch-b-fit-v1", "ARCHBF", 26.0
TEXTURE = 1024
CREAM, COBALT, YELLOW, CORAL, AQUA, TEAL, NAVY, SKY, PANE, PINK = (H.X[i] for i in range(10))

STAGE_Z = 1.0
NEON = {"A": (1.0, 0.33, 0.62)}
GLASS = 0.45
ATTACH = {"Desk": dict(at=(6.0, 24.0, STAGE_Z), yaw=0.0, note="desk back edge on the wall; desk faces -Y; on the stage, 1.0 high")}
WITH = [dict(slug="desk-tier-05-v3", at=(6.0, 21.95, STAGE_Z))]
WEIGHTS = {"Stage*": 1.3, "Arch*": 1.3, "Key*": 1.5, "Jamb*": 1.1, "Win_*": 1.3, "Medal*": 1.6, "Cornice*": 0.75, "Merlon*": 0.6,
           "Peak*": 0.8, "Skirt*": 0.8, "Dado*": 0.9, "Threshold": 0.6}
INFO = dict(name="Arch study B: Pop Block Studio, fit", category="architecture study",
            notes="C82 experiment. Trims, doorway, window, stage and skyline; the shell (arch-b-shell-v1) shares the origin. "
                  "The stage is 1.0 high (two steps of 0.5); its riser carries the pink Neon ring.")
VIEWS = [("third person", (0.45, -0.82, 0.40)), ("overview, front right", (0.78, -0.62, 0.62)),
         ("entrance", (0.95, 0.05, 0.22)), ("window", (0.25, -0.95, 0.12)), ("from above", (0.30, -0.35, 1.0))]
CENTRE, RADIUS = (0.0, 12.0, 9.0), 22.0

DOOR_Y, DOOR_W, DOOR_SPRING, BAND = 11.0, 8.0, 8.5, 1.8
WIN_X, WIN_Z, WIN_R = -5.9, 12.5, 4.4
LEFT = Frame((-14.0, 0.0, 0.0), (1, 0, 0))       # p(y, z, out into the room)
BACK = Frame((0.0, 24.0, 0.0), (0, -1, 0))       # p(x, z, out into the room)


def bx(x0, x1, y0, y1, z0, z1, w=0.0):
    b = box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)
    return chamfer(b, width=w) if w else b


def tb(cell, z0, z1, a=None, b=None, top=0.08):
    """A block's own fall of light: darker at its foot, lighter at its top (cobalt kept deep)."""
    deep = cell == COBALT
    return kit.tone(cell, z0, z1, (0.14 if deep else 0.25) if a is None else a, (0.66 if deep else 0.85) if b is None else b, top)


def on_back(c, name, cell, x0, x1, z0, z1, proj, w=0.12, back=0.2):
    c.add(name, tb(cell, z0, z1), bx(x0, x1, 24.0 - proj, 24.0 + back, z0, z1, w))


def on_left(c, name, cell, y0, y1, z0, z1, proj, w=0.12, back=0.2):
    c.add(name, tb(cell, z0, z1), bx(-14.0 - back, -14.0 + proj, y0, y1, z0, z1, w))


def make():
    c = H.Asset(MOD)
    skirting(c)
    dado(c)
    cornice(c)
    doorway(c)
    window(c)
    stage(c)
    return c.done()


# --------------------------------------------------------------------------- the trims
SKIRT = [(-0.2, 1.1, 1.0, 0.14), (1.1, 1.9, 0.55, 0.12)]      # (foot, top, how far it stands out, chamfer)


def skirting(c):
    for z0, z1, d, w in SKIRT:
        on_back(c, "Skirt", COBALT, -13.0, -1.3, z0, z1, d, w)
        for y0, y1 in ((1.0, 5.6), (16.4, 22.0)):
            on_left(c, "Skirt", COBALT, y0, y1, z0, z1, d, w)


def dado(c):
    """A heavy cobalt band with a yellow cap, stepping up over the stage so the desk stands in a frame of it."""
    for y0, y1 in ((1.0, 5.6), (16.4, 22.0)):
        on_left(c, "Dado", COBALT, y0, y1, 6.0, 7.2, 0.8)
        on_left(c, "DadoCap", YELLOW, y0, y1, 7.2, 7.5, 1.0, w=0.08)
    on_back(c, "Dado", COBALT, -13.0, -1.2, 6.0, 7.2, 0.8)
    on_back(c, "DadoCap", YELLOW, -13.0, -1.2, 7.2, 7.5, 1.0, w=0.08)
    on_back(c, "Dado", COBALT, -1.7, -0.7, 5.8, 11.4, 1.05, w=0.14, back=0.32)          # the step up: a block of its own
    on_back(c, "Dado", COBALT, -1.2, 14.2, 9.6, 10.8, 0.8)
    on_back(c, "DadoCap", YELLOW, -1.2, 14.2, 10.8, 11.1, 1.0, w=0.08)


CORNICE = [(17.0, 17.6, 0.5, YELLOW, 0.08), (17.6, 19.4, 1.1, COBALT, 0.14), (19.4, 20.4, 1.5, COBALT, 0.14)]


def cornice(c):
    """Three steps standing further out as they rise, the coping over the wall's whole thickness;
    on it a skyline of block merlons, rising over the stage to a stepped crown with a medallion."""
    for i, (z0, z1, d, cell, w) in enumerate(CORNICE):
        back = 2.4 if i == 2 else 0.2
        on_back(c, "Cornice", cell, -13.0, 14.2, z0, z1, d, w, back=back)
        on_left(c, "Cornice", cell, 1.0, 22.0, z0, z1, d, w, back=back)
    for i, x in enumerate((-9.1, -5.9, -2.7)):
        z1 = 22.6 if i % 2 else 21.8
        c.add("Merlon", tb(COBALT, 20.3, z1), bx(x - 1.0, x + 1.0, 23.2, 26.2, 20.3, z1, w=0.14))
    for i, y in enumerate((4.6, 7.8, 11.0, 14.2, 17.4)):
        z1 = 22.6 if i % 2 == 0 else 21.8
        c.add("Merlon", tb(COBALT, 20.3, z1), bx(-16.2, -13.2, y - 1.0, y + 1.0, 20.3, z1, w=0.14))
    # the crown over the stage
    for x0, x1, y0, z0, z1 in ((-0.6, 12.6, 23.0, 20.3, 22.0), (1.6, 10.4, 23.3, 21.9, 23.6), (3.6, 8.4, 23.6, 23.5, 25.3)):
        c.add("Peak", tb(COBALT, z0, z1), bx(x0, x1, y0, 26.2, z0, z1, w=0.16))
    disc = [(6.0 + 2.1 * math.cos(math.radians(22.5 + 45 * k)), 23.5 + 2.1 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    c.add("Medal", tb(YELLOW, 21.4, 25.6, 0.35, 0.9), chamfer(prism(BACK, disc, 0.2, 1.35), width=0.16))
    star = [(6.0 + (1.38 if k % 2 == 0 else 0.6) * math.cos(math.radians(90 + 36 * k)), 23.5 + (1.38 if k % 2 == 0 else 0.6) * math.sin(math.radians(90 + 36 * k)))
            for k in range(10)]
    c.add("MedalStar", tb(CORAL, 22.1, 24.9, 0.4, 0.9), chamfer(prism(BACK, star, 1.3, 1.55), width=0.05))


# --------------------------------------------------------------------------- the arched doorway
def lb(y0, y1, z0, z1, d0, d1, w):
    """A box in the left wall's plane: y along the wall, d out into the room (x = -14 + d)."""
    return bx(-14.0 + d0, -14.0 + d1, y0, y1, z0, z1, w)


def doorway(c):
    half = DOOR_W / 2
    for s in (-1, 1):
        yc = DOOR_Y + s * (half + BAND / 2)
        c.add("Jamb", tb(COBALT, -0.1, 2.2), lb(yc - 1.15, yc + 1.15, -0.1, 2.2, -2.85, 1.35, 0.16))
        for z0, z1 in ((2.2, 5.3), (5.3, 8.0)):
            c.add("Arch", tb(CORAL, z0, z1), lb(yc - 0.9, yc + 0.9, z0, z1, -2.7, 1.15, 0.14))
        c.add("Jamb", tb(YELLOW, 8.0, 8.5, 0.4, 0.9), lb(yc - 1.15, yc + 1.15, 8.0, DOOR_SPRING, -2.85, 1.45, 0.1))
    # voussoirs: nine 20-degree blocks with a hair of gap between them; the middle one is the keystone
    r0, r1, gap = half, half + BAND, 0.05
    for k in range(9):
        if k == 4:
            continue
        a0, a1 = math.radians(20 * k), math.radians(20 * (k + 1))

        def pt(r, a, side):
            g = gap / r * side
            return (DOOR_Y + r * math.cos(a + g), DOOR_SPRING + r * math.sin(a + g))
        outline = [pt(r0, a0, 1), pt(r1, a0, 1), pt(r1, a1, -1), pt(r0, a1, -1)]
        if k > 4:
            outline = [outline[i] for i in (0, 3, 2, 1)]
        if _area(outline) < 0:
            outline.reverse()
        c.add("Arch", tb(CORAL, DOOR_SPRING, DOOR_SPRING + r1), chamfer(prism(LEFT, outline, -2.7, 1.15), width=0.14))
    key = [(DOOR_Y - 0.68, DOOR_SPRING + 3.55), (DOOR_Y + 0.68, DOOR_SPRING + 3.55), (DOOR_Y + 1.6, DOOR_SPRING + 7.0), (DOOR_Y - 1.6, DOOR_SPRING + 7.0)]
    c.add("Key", tb(YELLOW, DOOR_SPRING + 3.5, DOOR_SPRING + 7.0, 0.3, 0.9), chamfer(prism(LEFT, key, -2.9, 1.7), width=0.16))
    c.add("Threshold", tb(COBALT, -0.3, 0.25), lb(DOOR_Y - half - 0.3, DOOR_Y + half + 0.3, -0.3, 0.25, -2.9, 0.8, 0.1))


def _area(o):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(o, o[1:] + o[:1]))


# --------------------------------------------------------------------------- the round window
def win_outline(r):
    return [(WIN_X + r * math.cos(math.radians(15 + 30 * k)), WIN_Z + r * math.sin(math.radians(15 + 30 * k))) for k in range(12)]


def window(c):
    c.add("Win_Ring", tb(YELLOW, WIN_Z - WIN_R, WIN_Z + WIN_R, 0.3, 0.9), chamfer(H.ring(BACK, win_outline(WIN_R), win_outline(3.0), -2.6, 0.9), width=0.18))
    # the cross of glazing bars, and four cobalt clamps on the ring
    c.add("Win_Bar", tb(COBALT, WIN_Z - 3.2, WIN_Z + 3.2), bx(WIN_X - 0.3, WIN_X + 0.3, 23.7, 24.5, WIN_Z - 3.15, WIN_Z + 3.15, w=0.08))
    c.add("Win_Bar", tb(COBALT, WIN_Z - 0.3, WIN_Z + 0.3), bx(WIN_X - 3.15, WIN_X + 3.15, 23.8, 24.4, WIN_Z - 0.3, WIN_Z + 0.3, w=0.08))
    for a in (0, 90, 180, 270):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cx, cz = WIN_X + 3.65 * ca, WIN_Z + 3.65 * sa
        hw, hr = 0.65, 0.72                       # half across the ring, half along the radius
        hx, hz = (hr, hw) if a in (0, 180) else (hw, hr)
        c.add("Win_Clamp", tb(COBALT, cz - hz, cz + hz), bx(cx - hx, cx + hx, 22.75, 23.6, cz - hz, cz + hz, w=0.12))
    c.add("WinGlass_Pane", tb(PANE, WIN_Z - 3, WIN_Z + 3, 0.3, 0.9), prism(BACK, win_outline(3.1), -1.02, -0.98))


# --------------------------------------------------------------------------- the stage
def pill(x0, x1, front, r, back=24.3, steps=4):
    """The stage's plan: straight back into the wall, square sides, round front corners (counter-clockwise)."""
    pts = [(x1, back), (x0, back)]
    pts += [(x0 + r + r * math.cos(math.radians(180 + 90 * k / steps)), front + r + r * math.sin(math.radians(180 + 90 * k / steps))) for k in range(steps + 1)]
    pts += [(x1 - r + r * math.cos(math.radians(270 + 90 * k / steps)), front + r + r * math.sin(math.radians(270 + 90 * k / steps))) for k in range(steps + 1)]
    return pts


def stage(c):
    c.add("StageLow", tb(YELLOW, -0.2, 0.5, 0.35, 0.85), chamfer(prism(UP, pill(-1.6, 13.7, 17.8, 3.6), -0.2, 0.5), width=0.12))
    c.add("StageTop", tb(NAVY, 0.45, 1.0, 0.4, 0.9), chamfer(prism(UP, pill(-1.0, 13.2, 18.4, 3.0), 0.45, 1.0), width=0.1))
    # the Neon ring: a strip round the top step's riser, open at the wall
    po, pi = pill(-1.09, 13.29, 18.31, 3.09), pill(-0.94, 13.14, 18.46, 2.94)
    strip = po[1:] + po[:1] + (pi[1:] + pi[:1])[::-1]
    c.add("NeonA_Ring", kit.flat(PINK, 0.6), prism(UP, strip, 0.54, 0.91))


# --------------------------------------------------------------------------- paint
def soften(p, r):
    """The baked occlusion blurred within each island (see arch_b_shell.soften)."""
    m = p.mask.astype(np.float64)
    a = p.ao * m

    def blur(img):
        for axis in (0, 1):
            c = np.cumsum(np.pad(img, [(r + 1, r) if i == axis else (0, 0) for i in range(2)]), axis=axis)
            img = (np.take(c, range(2 * r + 1, c.shape[axis]), axis=axis) - np.take(c, range(0, c.shape[axis] - 2 * r - 1), axis=axis))
        return img
    w = blur(m)
    p.ao = np.where(p.mask & (w > 1e-6), blur(a) / np.maximum(w, 1e-6), p.ao)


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
    # the stage: a navy top with a yellow rim line, a cobalt riser carrying the ring, a yellow lower step
    top = part("StageTop")
    face = top & up
    put(top & ~up, rgb("#2350D8") * (0.78 + 0.30 * np.clip((z - 0.45) / 0.55, 0, 1))[..., None][top & ~up])
    if face.any():
        X, Y = x[face], y[face]
        cx = np.clip(X, -1.0 + 3.0, 13.2 - 3.0)
        cy = np.maximum(Y, 18.4 + 3.0)
        d = np.where(Y > 21.4, np.minimum(X + 1.0, 13.2 - X), 3.0 - np.hypot(X - cx, Y - cy))   # in from the edge
        col = np.tile(rgb("#1B2456"), (len(X), 1)) * (1.0 + 0.25 * np.clip(1 - d / 2.5, 0, 1))[:, None]
        rim = (d > 0.22) & (d < 0.48)
        col[rim] = rgb("#FFC72C")
        p.colour[face] = col
    # the window's glass: pale sky, lighter low down, two slanted streaks
    glass = part("WinGlass_*")
    if glass.any():
        G = P[glass]
        t = (G[:, 0] - WIN_X) + 0.8 * (G[:, 2] - WIN_Z)
        streak = np.clip(1 - np.abs(t + 0.6) / 0.7, 0, 1) * 0.45 + np.clip(1 - np.abs(t - 1.6) / 0.25, 0, 1) * 0.35
        col = rgb("#BFE6FF")[None, :] * (1.04 - 0.12 * np.clip((G[:, 2] - WIN_Z + 3) / 6.0, 0, 1))[:, None]
        put(glass, col + streak[:, None] * np.array([0.14, 0.10, 0.06]))
    H.jobs(p, c, "colour")

    soften(p, 5)
    p.occlude(0.45, gamma=1.4, mask=p.mask & ~glass)
    p.light(amount=0.12, sky=0.06, mask=p.mask & ~glass)
    p.edges(0.045, 0.34, mask=p.mask & ~glass & ~part("Neon*"))
    ring = part("NeonA_*")
    put(ring, rgb("#FF54A0"))
    p.spill(ring, (1.0, 0.36, 0.66), radius=0.55, amount=0.55, onto=part("StageTop", "StageLow"), points=600)
