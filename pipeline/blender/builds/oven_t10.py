"""Oven tier 10 (C77): the cosmic kitchen's oven, a small captive sun.

A block of midnight-indigo enamel sown with stars, its whole front one great gold porthole. Behind
the bulging glass burns a sun: the chamber is lit by a star held on a gold stem in a crown of
rays, and the rack stands in its light. The hob is a slab of polished night stone; its four rings
are orbits, each with a core of star-fire. At the back, over a low arched console with a lit dial
and four gold knobs, stands an armillary: three gold rings in gimbals round a second small sun,
with a planet riding each ring.

What matters, in order: the gold porthole with the sun in it (what it is, from across the room),
the armillary (the silhouette, and the tier), the star-sown indigo and the orbit rings (the
kitchen it belongs to), the door that opens onto a chamber of light (the game's use of it).

The front is at -Y, the back flat against the wall at y = 0; 3.8 wide in the 4.0 slot; the hob
level with the worktops at 3.20; 6.9 to the armillary's star. The door hinges at its right edge.

This module also holds what the four assets of the tier share: the cells' names, gold painted
by what it mirrors, the star field, the inlaid constellation line, moons and their phases.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "ovens", "oven-tier-10-v1", "OVEN10", 7.0
INDIGO, GOLDC, NIGHT, FIRE, EMBER, ICE, LINER, MOON, TEAL, CORAL, GLASSC, METEOR, SHADOW = (H.X[i] for i in range(13))
NEON = {"A": (255, 190, 80)}
TOP, UNDER, NOSE = 3.20, 3.02, -2.66                             # the tier's worktops: top, underside, front edge
LZ = 1.60                                                        # the height at which the constellation line crosses every join
HW = 1.90
B, F = 2.42, 2.50                                                # the body's front and the fascia's face, as depths towards -Y
CZ, R = 1.66, 1.18                                               # the porthole: its middle, the opening's radius
C0, C1, CW, CD = 0.46, 2.87, 2.70, 2.12                          # the chamber: floor, roof, width, depth from the body's front
RACK = 1.42
SUN = (0.0, -0.70, 2.12)                                         # the star in the chamber
HINGE = (1.49, -2.59, 0.0)
RINGS = [(-0.90, -1.98), (0.90, -1.98), (-0.90, -1.06), (0.90, -1.06)]
ARM = (0.0, -0.46, 5.46)                                         # the armillary's middle
MOVING = {"Door": dict(parts=["Door*", "Lit_DoorSun"], at=HINGE, axis=(0, 0, 1), open=95, range=(0, 100), note="the porthole; hinged on the right, swings out")}
ATTACH = {"Tray": dict(at=(0.0, -B + 1.10, RACK + 0.03), yaw=0.0, note="a tray's middle, on the rack"),
          "Food": dict(at=(0.0, -B + 1.10, RACK + 0.06), yaw=0.0, note="food standing on the rack"),
          **{f"Pan{i + 1}": dict(at=(x, y, TOP + 0.04), yaw=0.0, note="on an orbit ring") for i, (x, y) in enumerate(RINGS)}}
WEIGHTS = {"Body": 0.9, "Fascia": 1.2, "Door": 1.1, "Lit_DoorSun": 1.5, "Door_Liner": 0.5, "Hob": 1.1, "Console": 1.3, "Lit_Dial": 1.6, "Knobs": 1.2,
           "Rack": 0.4, "Runners": 0.4, "Ring*": 0.8, "Plinth": 0.25, "Rays": 0.7}
INFO = dict(tier=10, name="Captive-sun oven", category="oven", slot="4.0 x 2.6; hob at 3.20; armillary to 6.9",
            notes="OVEN10_Door (a round porthole) turns about the vertical axis at its right edge (0 to 100 degrees). The chamber is 2.7 wide, 2.1 deep, "
                  "2.41 high behind a round opening 2.36 across. OVEN10_NeonGlowA is the star in the chamber, the cores of the four rings and the armillary's sun.")
VIEWS = [("front left", (-0.7, -1.0, 0.45)), ("front right", (0.8, -1.0, 0.35)), ("above", (-0.2, -0.6, 1.3)), ("side", (1.0, -0.25, 0.3))]


# --------------------------------------------------------------------------- shapes the tier shares
def circle(cx, cz, r, n=40, start=0.0):
    return [(cx + r * math.cos(start + 2 * math.pi * k / n), cz + r * math.sin(start + 2 * math.pi * k / n)) for k in range(n)]


def ball(centre, r, sides=12, n=6):
    """A sphere."""
    fr = Frame(centre, (0, 0, 1), up=(0, 1, 0))
    return lathe(fr, 0, 0, [(r * math.sin(math.pi * t / n), -r * math.cos(math.pi * t / n)) for t in range(n + 1)], sides=sides, soft=True)


def star(cx, cz, r, points=4, waist=0.36, turn=0.0):
    """A star's outline, counter-clockwise."""
    out = []
    for k in range(2 * points):
        a = math.radians(turn) + math.pi / 2 + math.pi * k / points
        q = r if k % 2 == 0 else r * waist
        out.append((cx + q * math.cos(a), cz + q * math.sin(a)))
    return out


def crescent(cx, cz, r, turn=0.0, fat=0.62, n=10):
    """A crescent moon's outline, counter-clockwise: horns to the right before it is turned."""
    a0 = math.radians(62)
    outer = [(r * math.cos(a), r * math.sin(a)) for a in (a0 + (2 * math.pi - 2 * a0) * k / n for k in range(n + 1))]
    tip0, tip1 = outer[0], outer[-1]
    ox = fat * r                                                 # the inner arc's middle bulges this far back from the horns' chord
    inner = []
    for k in range(1, n):
        t = k / n
        zz = tip1[1] + (tip0[1] - tip1[1]) * t
        xx = tip1[0] - ox * math.sin(math.pi * t)
        inner.append((xx, zz))
    pts = outer + inner
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return [(cx + x * c - z * s, cz + x * s + z * c) for x, z in pts]


def shoulders(hw, z0, z1, rt, rb, n=10):
    """A front outline with small bottom corners and big round shoulders, counter-clockwise."""
    out = []
    for cx, cz, r, a0 in ((-hw + rb, z0 + rb, rb, 180), (hw - rb, z0 + rb, rb, 270), (hw - rt, z1 - rt, rt, 0), (-hw + rt, z1 - rt, rt, 90)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def pointer(cx, cy, r, turn, w=0.02):
    """A hand: a bar from the middle to radius r, turned `turn` degrees clockwise from straight up."""
    a = math.radians(turn)
    u, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a))
    q = [(-w, -0.05), (w, -0.05), (w * 0.5, r), (-w * 0.5, r)]
    return [(cx + x * s[0] + y * u[0], cy + x * s[1] + y * u[1]) for x, y in q]


# --------------------------------------------------------------------------- paint the tier shares
G0, G1, G2 = np.array([0.30, 0.15, 0.02]), np.array([0.90, 0.62, 0.13]), np.array([1.0, 0.94, 0.62])
STAR = np.array([1.0, 0.95, 0.80])


def _frac(a):
    return a - np.floor(a)


def _rnd(i, j, k):
    return _frac(np.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453)


def goldmix(t):
    t = np.clip(t, 0, 1)[:, None]
    return np.where(t < 0.5, G0 + (G1 - G0) * (t / 0.5), G1 + (G2 - G1) * ((t - 0.5) / 0.5))


def gold(p, mask):
    """Polished gold, painted by what it mirrors: sky above, a dark horizon, the floor's warmth below; slow bright streaks across what is flat."""
    if not mask.any():
        return
    n, P = p.N[mask], p.P[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.62, t)
    s = 0.5 + 0.5 * np.sin((P[:, 0] * 1.0 + P[:, 2] * 1.7 + P[:, 1] * 0.9) * 2.6)
    flat = np.abs(n).max(axis=1) > 0.97
    t = np.where(flat, np.clip(t * 0.75 + 0.45 * s ** 3 + 0.12, 0, 1), t)
    p.colour[mask] = goldmix(t)


def nebula(p, mask, seed=3, amount=0.16):
    """A breath of lighter blue drifting through the indigo."""
    if not mask.any():
        return
    P = p.P[mask]
    m = np.clip((jp.noise(P, 1.7, seed) - 0.45) / 0.40, 0, 1) * amount
    col = p.colour[mask]
    p.colour[mask] = col + (np.array([0.09, 0.26, 0.60]) - col) * m[:, None]


def starfield(p, mask, cell=0.56, density=0.50, seed=1, size=1.0, colour=STAR):
    """A calm star field on the faces of `mask`: at most one star to a cell, most of them small, a few with four rays."""
    if not mask.any():
        return
    P, N = p.P[mask], p.N[mask]
    ax = np.argmax(np.abs(N), axis=1)
    u = np.where(ax == 0, P[:, 1], P[:, 0])
    v = np.where(ax == 2, P[:, 1], P[:, 2])
    k = seed + 17.0 * ax
    i, j = np.floor(u / cell), np.floor(v / cell)
    r1, r2, r3, r4 = (_rnd(i + 0.37 * q, j - 0.21 * q, k + q) for q in range(4))
    du, dv = u - (i + 0.24 + 0.52 * r1) * cell, v - (j + 0.24 + 0.52 * r2) * cell
    rad = cell * (0.024 + 0.056 * r3 ** 3) * size
    d = np.hypot(du, dv)
    a = np.exp(-(d / rad) ** 2 * 1.6)
    cross = np.exp(-(dv / (rad * 0.30)) ** 2) * np.clip(1 - np.abs(du) / (rad * 4.0), 0, 1) + np.exp(-(du / (rad * 0.30)) ** 2) * np.clip(1 - np.abs(dv) / (rad * 4.0), 0, 1)
    a = np.clip(a + np.where(r3 > 0.84, 0.9 * cross, 0.0), 0, 1) * (r4 < density)
    col = p.colour[mask]
    p.colour[mask] = col * (1 - a[:, None]) + np.asarray(colour)[None, :] * a[:, None]


def spark(p, mask, u, v, cx, cz, r, colour=None):
    """A four-rayed gold star at (cx, cz) on the texels of `mask` (u and v are whole arrays)."""
    near = mask & (np.abs(u - cx) < r) & (np.abs(v - cz) < r)
    if not near.any():
        return
    du, dv = np.abs(u[near] - cx) / r, np.abs(v[near] - cz) / r
    a = np.clip((1.0 - (du ** 0.55 + dv ** 0.55)) / 0.10, 0, 1)
    core = np.clip(1 - np.hypot(du, dv) / 0.30, 0, 1)
    col = p.colour[near]
    g = goldmix(0.62 + 0.38 * core) if colour is None else np.asarray(colour)[None, :] * np.ones((len(du), 1))
    p.colour[near] = col * (1 - a[:, None]) + g * a[:, None]


def inlay(p, mask, u, v, pts, w=0.020, nodes=0.11, ends=False):
    """A gold line let into the surface along the points (u and v are whole arrays), a star at each bend."""
    if not mask.any():
        return
    U, V = u[mask], v[mask]
    d = np.full(U.shape, 9.0)
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        ex, ez = bx - ax, bz - az
        t = np.clip(((U - ax) * ex + (V - az) * ez) / (ex * ex + ez * ez), 0, 1)
        d = np.minimum(d, np.hypot(U - ax - t * ex, V - az - t * ez))
    line = np.clip((w - d) / 0.008 + 0.5, 0, 1)
    shadow = np.exp(-((d - w - 0.010) / 0.009) ** 2) * 0.40
    col = p.colour[mask] * (1 - shadow[:, None])
    g = goldmix(0.58 + 0.30 * np.sin((U * 1.3 + V) * 5.0))
    p.colour[mask] = col * (1 - line[:, None]) + g * line[:, None]
    if nodes:
        for cx, cz in (pts if ends else pts[1:-1]):
            spark(p, mask, u, v, cx, cz, nodes)


def moon(p, mask, u, v, cx, cz, r, phase, rim=True):
    """A moon at (cx, cz): phase 0 new, 0.25 first quarter (lit on the right), 0.5 full, 0.75 last quarter."""
    near = mask & (np.hypot(u - cx, v - cz) < r + 0.03)
    if not near.any():
        return
    U, V = u[near] - cx, v[near] - cz
    d = np.hypot(U, V)
    xt = math.cos(2 * math.pi * phase) * np.sqrt(np.clip(r * r - V * V, 0, None))
    lit = (U > xt) if phase <= 0.5 else (U < -xt)
    maria = jp.noise(np.stack([U * 3.0 + cx, V * 3.0 + cz, np.zeros_like(U)], axis=1), 0.35, 5)
    pearl = np.array([0.97, 0.94, 0.84])[None, :] * (1.0 - 0.16 * (maria > 0.62))[:, None]
    dark = np.array([0.07, 0.10, 0.24])[None, :] * np.ones((len(U), 1))
    col = p.colour[near]
    inside = d < r
    col[inside] = np.where(lit[inside][:, None], pearl[inside], dark[inside])
    if rim:
        edge = np.abs(d - r) < 0.014
        col[edge] = goldmix(np.full(int(edge.sum()), 0.70))
    p.colour[near] = col


def night(p, mask, seed=4):
    """Polished night stone: near black, a faint cloud in it, a dust of gold."""
    if not mask.any():
        return
    P = p.P[mask]
    col = np.array([0.035, 0.045, 0.105])[None, :] * (0.85 + 0.5 * jp.noise(P, 0.9, seed))[:, None]
    fleck = jp.noise(P, 0.030, seed + 7)
    col = np.where((fleck > 0.885)[:, None], col * 0.4 + np.array([0.95, 0.72, 0.28]) * 0.6, col)
    p.colour[mask] = np.clip(col, 0, 1)


def enamel(p, mask, seed=1, cell=0.56, density=0.50):
    """The tier's enamel: deep indigo, a drift of lighter blue, a few stars."""
    p.vary(mask, 0.02, 1.2, seed=seed + 2)
    nebula(p, mask, seed=seed + 3)
    starfield(p, mask, cell=cell, density=density, seed=seed)


# --------------------------------------------------------------------------- the oven
def make():
    c = H.Asset(MOD)
    add = c.add
    indigo, gold_, stone = c.t(INDIGO, 0.22, 0.72), c.t(GOLDC, 0.45, 0.95), c.t(NIGHT, 0.40, 0.90)
    fire, ember, dark = kit.flat(FIRE, 0.95), c.t(EMBER, 0.35, 0.85), c.t(SHADOW, 0.3, 0.8)
    f = F

    # the body on a recessed plinth; the chamber cut into its front; a fascia with a round opening over it
    add("Plinth", dark, box(-HW + 0.05, HW - 0.05, -2.34, -0.05, 0.0, 0.37, e=0.0))
    body = c.body("Body", chamfer(box(-HW, HW, -B, 0.0, 0.34, 3.04, e=0.0), width=0.02), indigo, floor=ember)
    body.pocket(FA, B, rect(0, (C0 + C1) / 2, CW, C1 - C0), depth=CD)
    hx, hu, hd = HW, 3.04 - CZ, CZ - 0.34                        # the fascia: a plate from the body's edges in to the round opening
    cu, cd = math.atan2(hu, hx), math.atan2(hd, hx)
    angles = sorted({round(2 * math.pi * k / 48, 6) for k in range(48)} | {round(a, 6) for a in (cu, math.pi - cu, math.pi + cd, 2 * math.pi - cd)})

    def reach(a):
        return min(hx / max(abs(math.cos(a)), 1e-9), (hu if math.sin(a) > 0 else hd) / max(abs(math.sin(a)), 1e-9))

    outer = [(reach(a) * math.cos(a), CZ + reach(a) * math.sin(a)) for a in angles]
    inner = [(R * math.cos(a), CZ + R * math.sin(a)) for a in angles]
    add("Fascia", indigo, ring(FA, outer, inner, B - 0.01, f))
    add("Bezel", gold_, ring(FA, circle(0, CZ, R + 0.10, 48), circle(0, CZ, R - 0.02, 48), f - 0.012, f + 0.028))
    add("Skirt", gold_, chamfer(box(-HW + 0.012, HW - 0.012, -f - 0.055, -B + 0.03, 0.322, 0.425, e=0.0), width=0.012))

    # the chamber: runners and a gold rack; on the back wall a crown of rays, and on a stem before it the star
    for sx in (-1, 1):
        add("Runners", ember, box(sx * CW / 2 - 0.07, sx * CW / 2 + 0.07, -B + 0.17, -B + CD - 0.10, RACK - 0.07, RACK - 0.02, e=0.0))
    y0, y1, rx = -B + 0.20, -B + CD - 0.16, CW / 2 - 0.03
    for y in (y0, y1):
        add("Rack", gold_, v1.rod((-rx, y, RACK), (rx, y, RACK), 0.03, sides=6))
    for i in range(11):
        x = -rx + 0.12 + i * (2 * rx - 0.24) / 10
        add("Rack", gold_, v1.rod((x, y0, RACK - 0.024), (x, y1, RACK - 0.024), 0.022 if i not in (0, 10) else 0.03, sides=6))
    back = B - CD                                                # the back wall, as a depth towards -Y
    add("Rays", gold_, prism(FA, star(SUN[0], SUN[2], 0.74, points=12, waist=0.60), back - 0.012, back + 0.035))
    add("Rays", gold_, v1.rod((SUN[0], -back + 0.01, SUN[2]), (SUN[0], SUN[1], SUN[2]), 0.055, sides=8))
    add("Axle", gold_, v1.rod((-CW / 2 - 0.012, SUN[1], SUN[2]), (CW / 2 + 0.012, SUN[1], SUN[2]), 0.034, sides=8))      # the star turns on a gold axle from wall to wall
    for sx in (-1, 1):
        add("Axle", gold_, lathe(Frame((sx * (CW / 2 + 0.012), SUN[1], SUN[2]), (-sx, 0, 0)), 0, 0, [(0.11, 0.0), (0.11, 0.05), (0.06, 0.09), (0.0, 0.09)], sides=10))
    add("NeonA_Sun", fire, ball(SUN, 0.30, sides=14, n=7))

    # the hob: night stone with a gold front; four orbit rings, each with a core of star-fire
    add("Hob", stone, chamfer(box(-HW - 0.03, HW + 0.03, NOSE + 0.02, -0.012, UNDER, TOP, e=0.0), width=0.03))
    for i, (x, y) in enumerate(RINGS):
        add("RingOuter", gold_, ring(UP, circle(x, y, 0.42, 28), circle(x, y, 0.355, 28), TOP - 0.012, TOP + 0.032))
        add("RingInner", gold_, ring(UP, circle(x, y, 0.255, 20), circle(x, y, 0.215, 20), TOP - 0.012, TOP + 0.022))
        add("NeonA_Core", fire, lathe(UP, x, y, [(0.125, TOP - 0.012), (0.125, TOP + 0.022), (0.0, TOP + 0.034)], sides=12))
        a = math.radians((40, 150, 250, 320)[i])
        add("Bead", c.t((TEAL, CORAL, MOON, CORAL)[i], 0.45, 0.95), ball((x + 0.3875 * math.cos(a), y + 0.3875 * math.sin(a), TOP + 0.045), 0.055, sides=8, n=4))

    # the console: a low arch of enamel behind the hob; a lit dial in a gold ring, four gold knobs
    add("Console", indigo, chamfer(prism(FA, shoulders(1.84, TOP - 0.05, 4.02, 0.50, 0.06), 0.006, 0.60), width=0.03))
    add("Lit_Dial", fire, lathe(FA, 0.0, 3.60, [(0.30, 0.59), (0.30, 0.628), (0.0, 0.628)], sides=28))
    add("DialRing", gold_, ring(FA, circle(0, 3.60, 0.37, 28), circle(0, 3.60, 0.285, 28), 0.59, 0.655))
    add("Hand", dark, prism(FA, pointer(0.0, 3.60, 0.235, 48, 0.024), 0.62, 0.645))
    add("DialRing", gold_, lathe(FA, 0.0, 3.60, [(0.045, 0.62), (0.045, 0.66), (0.0, 0.668)], sides=10))
    for x in (-1.30, -0.80, 0.80, 1.30):
        add("Knobs", gold_, lathe(FA, x, 3.56, [(0.105, 0.59), (0.105, 0.63), (0.135, 0.65), (0.135, 0.70), (0.09, 0.735), (0.0, 0.735)], sides=8))

    # the armillary: a meridian ring on a pedestal, two rings in gimbals inside it, a sun at the middle, a planet on each ring
    ax, ay, az = ARM
    add("Pedestal", gold_, lathe(UP, ax, ay, [(0.20, 3.98), (0.20, 4.05), (0.09, 4.11), (0.06, 4.20), (0.11, 4.24), (0.11, 4.30), (0.0, 4.30)], sides=14))
    f0 = Frame(ARM, (0, -1, 0))
    add("Ring1", gold_, ring(f0, circle(0, 0, 1.22, 44), circle(0, 0, 1.12, 44), -0.045, 0.045))
    t2 = math.radians(20)
    n2, r2 = (math.sin(t2), -math.cos(t2), 0.0), (math.cos(t2), math.sin(t2), 0.0)
    f2 = Frame(ARM, n2)
    add("Ring2", gold_, ring(f2, circle(0, 0, 0.985, 40), circle(0, 0, 0.895, 40), -0.04, 0.04))
    for s in (-1, 1):
        add("Pins", gold_, v1.rod((ax, ay, az + s * 0.93), (ax, ay, az + s * 1.15), 0.032, sides=6))
    ph = math.radians(25)
    w = (math.sin(ph) * n2[0], math.sin(ph) * n2[1], math.cos(ph))
    n3 = (r2[1] * w[2] - r2[2] * w[1], r2[2] * w[0] - r2[0] * w[2], r2[0] * w[1] - r2[1] * w[0])
    f3 = Frame(ARM, n3, up=w)
    add("Ring3", gold_, ring(f3, circle(0, 0, 0.765, 36), circle(0, 0, 0.685, 36), -0.035, 0.035))
    for s in (-1, 1):
        add("Pins", gold_, v1.rod((ax + s * 0.72 * r2[0], ay + s * 0.72 * r2[1], az), (ax + s * 0.92 * r2[0], ay + s * 0.92 * r2[1], az), 0.03, sides=6))
    add("Pins", gold_, v1.rod((ax - 0.70 * r2[0], ay - 0.70 * r2[1], az), (ax + 0.70 * r2[0], ay + 0.70 * r2[1], az), 0.02, sides=6))
    add("NeonA_Orb", fire, ball(ARM, 0.20, sides=12, n=6))
    for fr, rad, deg, cell, size in ((f0, 1.17, 138, MOON, 0.085), (f2, 0.94, 52, TEAL, 0.125), (f3, 0.725, 205, CORAL, 0.10)):
        a = math.radians(deg)
        add("Planet", c.t(cell, 0.45, 0.95), ball(tuple(fr.p(rad * math.cos(a), rad * math.sin(a), 0.0)), size, sides=10, n=5))
    add("Finial", gold_, prism(f0, star(0.0, 1.22 + 0.15, 0.20, points=4, waist=0.34), -0.03, 0.03))

    # the door: a gold rim round a bulging pane with the sun in it; twelve studs, a grip, two hinge knuckles
    d0 = f - 0.006
    add("Door", gold_, lathe(FA, 0, CZ, [(1.02, d0), (1.36, d0), (1.36, d0 + 0.10), (1.31, d0 + 0.16), (1.14, d0 + 0.16), (1.08, d0 + 0.11), (1.02, d0 + 0.11)], sides=48))
    add("Door_Liner", ember, lathe(FA, 0, CZ, [(1.15, f - 0.06), (1.15, d0 + 0.01), (0.95, d0 + 0.01)], sides=40))
    add("Lit_DoorSun", fire, lathe(FA, 0, CZ, [(1.095, d0 + 0.09), (1.04, d0 + 0.15), (0.82, d0 + 0.21), (0.48, d0 + 0.25), (0.0, d0 + 0.265)], sides=40, soft=True))
    for k in range(12):
        a = 2 * math.pi * (k + 0.5) / 12
        add("Door_Studs", gold_, kit.stud(FA, 1.225 * math.cos(a), CZ + 1.225 * math.sin(a), 0.045, d0 + 0.16))
    for z in (CZ - 0.34, CZ + 0.34):
        add("Door_Grip", gold_, lathe(FA, -1.225, z, [(0.05, d0 + 0.15), (0.05, d0 + 0.285), (0.0, d0 + 0.285)], sides=8))
    add("Door_Grip", gold_, v1.rod((-1.225, -d0 - 0.265, CZ - 0.46), (-1.225, -d0 - 0.265, CZ + 0.46), 0.046, sides=10))
    for z in (CZ - 0.40, CZ + 0.40):
        add("Door_Hinge", gold_, lathe(UP, HINGE[0], HINGE[1], [(0.07, z - 0.15), (0.07, z + 0.15), (0.0, z + 0.15)], sides=10))
        add("Door_Hinge", gold_, box(1.27, HINGE[0], -d0 - 0.13, -d0 - 0.045, z - 0.11, z + 0.11, e=0.0))
    add("Hinge", gold_, lathe(UP, HINGE[0], HINGE[1], [(0.06, CZ - 0.22), (0.06, CZ + 0.22), (0.0, CZ + 0.22)], sides=10))
    add("Hinge", gold_, box(HINGE[0], HW - 0.04, -f - 0.07, -f + 0.02, CZ - 0.18, CZ + 0.18, e=0.0))
    return c.done()


def sunface(p, mask, cx, cz, r):
    """The sun seen through the pane: white-gold at its heart, amber, a deep red limb; rays turning in it; a streak of glass."""
    if not mask.any():
        return
    P = p.P[mask]
    dx, dz = P[:, 0] - cx, P[:, 2] - cz
    q, a = np.hypot(dx, dz) / r, np.arctan2(dz, dx)
    stops = [(0.0, (1.0, 0.98, 0.84)), (0.30, (1.0, 0.88, 0.42)), (0.58, (1.0, 0.62, 0.14)), (0.84, (0.86, 0.30, 0.05)), (1.0, (0.40, 0.10, 0.03))]
    col = np.zeros((len(q), 3))
    for (q0, c0), (q1, c1) in zip(stops[:-1], stops[1:]):
        m = (q >= q0) & (q <= q1 + 1e-6)
        t = ((q[m] - q0) / (q1 - q0))[:, None]
        col[m] = np.array(c0)[None, :] * (1 - t) + np.array(c1)[None, :] * t
    ray = 0.5 + 0.5 * np.sin(a * 14 + q * 5.0)
    col *= (1.0 + 0.16 * (ray - 0.5) * np.clip(q * 1.6, 0, 1))[:, None]
    gran = jp.noise(P, 0.10, 9)
    col *= (0.95 + 0.10 * gran)[:, None]
    t = dx + 0.8 * dz
    streak = np.clip(1 - np.abs(t - 0.85) / 0.11, 0, 1) * 0.30 + np.clip(1 - np.abs(t - 1.12) / 0.04, 0, 1) * 0.22
    streak *= (q > 0.35) & (q < 0.97)
    p.colour[mask] = np.clip(col + streak[:, None] * np.array([1.0, 0.96, 0.86]), 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    fwd, up = p.facing((0, -1, 0), 0.8), p.facing((0, 0, 1), 0.7)
    inside = H.part(p, "Body") & (np.abs(x) < CW / 2 + 0.02) & (z > C0 - 0.02) & (z < C1 + 0.02) & (y > -B + 0.03)
    shell = (H.part(p, "Body") & ~inside) | H.part(p, "Fascia", "Console")
    chamber = inside | H.part(p, "Runners")

    # the enamel, its stars; the constellation line arrives at each edge of the front and ends in a star at the porthole
    enamel(p, shell, seed=1)
    fas = H.part(p, "Fascia") & fwd
    for s in (-1, 1):
        inlay(p, fas, x, z, [(s * 2.0, LZ), (s * 1.45, LZ)], nodes=0.0)
    q = np.hypot(x, z - CZ)
    tick = fas & (q > 1.43) & (q < 1.53) & (np.abs(_frac(np.arctan2(z - CZ, x) / (2 * np.pi) * 36 + 0.5) - 0.5) < 0.11)
    tick &= (np.abs(z - LZ) > 0.10) | (np.abs(x) < 1.0)
    if tick.any():
        p.colour[tick] = goldmix(np.full(int(tick.sum()), 0.66))
    con = H.part(p, "Console") & fwd                             # an orbit round each knob, a star between each pair
    for kx in (-1.30, -0.80, 0.80, 1.30):
        d = np.hypot(x - kx, z - 3.56)
        m = con & (np.abs(d - 0.20) < 0.011)
        if m.any():
            p.colour[m] = goldmix(np.full(int(m.sum()), 0.62))
    for kx in (-1.05, 1.05):
        spark(p, con, x, z, kx, 3.86, 0.085)
    # the chamber: lit by its star, hottest about it, ember-dark in its corners
    if chamber.any():
        P = p.P[chamber]
        d = np.sqrt((P[:, 0] - SUN[0]) ** 2 + (P[:, 1] - SUN[1]) ** 2 + (P[:, 2] - SUN[2]) ** 2)
        g = np.clip(1 - d / 3.0, 0, 1) ** 1.25
        cold, hot = np.array([0.40, 0.12, 0.03]), np.array([1.0, 0.84, 0.40])
        p.colour[chamber] = np.clip(cold[None, :] * (1 - g[:, None]) + hot[None, :] * g[:, None], 0, 1)
    # night stone on top, its front edge gold; a halo of warmth and a fine orbit round each ring
    hob = H.part(p, "Hob")
    night(p, hob)
    gold(p, hob & (y < NOSE + 0.06) & ~up)
    top = hob & up
    for (rx, ry) in RINGS:
        d = np.hypot(x - rx, y - ry)
        m = top & (np.abs(d - 0.56) < 0.010)
        if m.any():
            p.colour[m] = goldmix(np.full(int(m.sum()), 0.60))
        m = top & (d < 0.36)
        if m.any():
            g = (np.clip(1 - d[m] / 0.36, 0, 1) ** 1.3 * 0.75)[:, None]
            p.colour[m] = p.colour[m] * (1 - g) + np.array([1.0, 0.66, 0.20])[None, :] * g
    # planets and beads: a band of weather on each
    for name, tint in (("Planet", (1.0, 0.98, 0.9)), ("Bead", (1.0, 0.98, 0.9))):
        m = H.part(p, name)
        if m.any():
            band = 0.5 + 0.5 * np.sin(z[m] * 60.0 + x[m] * 9.0)
            p.colour[m] = np.clip(p.colour[m] * (0.86 + 0.26 * band)[:, None], 0, 1)
    gold(p, H.part(p, "Bezel", "Skirt", "Rack", "Rays", "Axle", "RingOuter", "RingInner", "DialRing", "Knobs", "Pedestal", "Ring1", "Ring2", "Ring3", "Pins", "Finial",
                   "Door", "Door_Studs", "Door_Grip", "Door_Hinge", "Hinge"))
    rays = H.part(p, "Rays") & fwd                               # the crown of rays takes the star's light
    if rays.any():
        d = np.hypot(x[rays] - SUN[0], z[rays] - SUN[2])
        p.colour[rays] = goldmix(np.clip(0.98 - 0.55 * d / 0.74, 0, 1))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.66, light=0.18, edge=0.08)
    p.edges(0.02, 0.30, mask=H.part(p, "Bezel", "Rack", "RingOuter", "RingInner", "DialRing", "Knobs", "Pedestal", "Ring1", "Ring2", "Ring3", "Pins", "Finial",
                                    "Door", "Door_Studs", "Door_Grip", "Door_Hinge", "Hinge"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    sunface(p, H.part(p, "Lit_DoorSun"), 0.0, CZ, 1.10)
    back = H.part(p, "Door_Liner")                               # the pane from behind: the same sun, dimmer
    if back.any():
        was = p.colour[back].mean(axis=1, keepdims=True)
        sunface(p, back, 0.0, CZ, 1.15)
        p.colour[back] = np.clip(p.colour[back] * (0.45 + 0.9 * was), 0, 1)
    dial = H.part(p, "Lit_Dial") & fwd                           # the dial: amber, a scale of dark ticks round three quarters of it
    if dial.any():
        dx, dz = x[dial], z[dial] - 3.60
        r, a = np.hypot(dx, dz), np.degrees(np.arctan2(dx, dz))
        col = np.array([1.0, 0.80, 0.36])[None, :] * (1.0 - 0.25 * r / 0.30)[:, None] + 0.12
        mark = (np.abs(a) < 138) & (r > 0.215) & (r < 0.275) & (np.abs(_frac(a / 23.0 + 0.5) - 0.5) < 0.13)
        col[mark] = np.array([0.20, 0.07, 0.02])
        hot = (a > 92) & (a < 138) & (r > 0.165) & (r < 0.20)
        col[hot] = np.array([0.85, 0.16, 0.05])
        p.colour[dial] = np.clip(col, 0, 1)
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "NeonA_Sun"), (1.0, 0.80, 0.42), radius=1.4, amount=0.55, onto=rest & (chamber | H.part(p, "Rack", "Rays", "Axle")), points=300)
    p.spill(H.part(p, "NeonA_Core"), (1.0, 0.70, 0.26), radius=0.34, amount=0.55, onto=rest & H.part(p, "RingInner", "RingOuter", "Bead"), points=300)
    p.spill(H.part(p, "NeonA_Orb"), (1.0, 0.76, 0.34), radius=0.9, amount=0.45, onto=rest & H.part(p, "Ring3", "Ring2", "Pins", "Planet"), points=200)
    p.spill(H.part(p, "Lit_Dial"), (1.0, 0.70, 0.30), radius=0.30, amount=0.40, onto=rest & H.part(p, "Console", "DialRing"), points=100)
