"""Tier 2, the compact camera (after the user's concept sheet, "TIER 2 - COMPACT CAMERA").

A pocket digital camera drawn fat and friendly. In order of importance: the stepped silver lens
barrel, as tall as the body, with deep blue glass; the glossy blue shell with its white band and
mountain mark; the display on the back, showing the picture it is about to take.

Its construction is its own: one rounded shell, a lens turned in three steps, silver buttons. The
two-tone shell, its seams, the band, the mark and the display are painted, not built.
"""
import math

import numpy as np

import camera_tiers_v10 as c10
from camera_tiers_v10 import ALU, FA, FK, FX, GLASS, GRAPHITE, NAVY, UP, WHITE, kit, lathe, rect, rrect

N = 2
BLUE, SILVER, DEEP, FLASH = NAVY, ALU, GRAPHITE, WHITE          # this camera's cells (camera_v10_t02_art.py)
LY, LZ, GLASS_R = 0.30, 0.58, 0.30                              # the lens: its axis and its glass
FLY, FLZ, FLW, FLH = 0.80, 1.14, 0.32, 0.16                     # the flash
SX, SZ, SW, SH = -0.20, 0.64, 1.16, 0.78                        # the display, on the back
CAP = -0.92                                                     # where the end caps' seams run (and at +0.92)
BUTTONS = ((0.0, -0.62), (0.0, -0.17))                          # the two buttons on top (x, y)

WEIGHTS = {"Screen": 2.2, "Lens_Glass": 2.2, "Flash": 2.0, "Lens_Flange": 1.3, "Lens_Throat": 1.3}


def pillow(fr, cx, cy, w, h, r, d0, d1, e0=0.0, e1=0.0, steps=3, corner=5):
    """A block with round corners whose back (e0) and front (e1) edges are rounded over as well."""
    sec = lambda i, d: (rrect(cx, cy, w - 2 * i, h - 2 * i, max(r - i, 0.012), corner), d)                    # noqa: E731
    out = []
    for k in range(steps + 1) if e0 else ():
        a = math.pi / 2 * k / steps
        out.append(sec(e0 * (1 - math.sin(a)), d0 + e0 * (1 - math.cos(a))))
    out += [] if e0 else [sec(0.0, d0)]
    for k in range(steps + 1) if e1 else ():
        a = math.pi / 2 * (1 - k / steps)
        out.append(sec(e1 * (1 - math.sin(a)), d1 - e1 * (1 - math.cos(a))))
    out += [] if e1 else [sec(0.0, d1)]
    return kit.loft(fr, out, soft=True)


def step(r, d0, d1, to, lip=0.045):
    """One step of the barrel: a wall of radius r from d0 to d1, its front edge rounded over, its
    face running in to radius `to`."""
    arc = [(r - lip * (1 - math.cos(math.radians(a))), d1 - lip + lip * math.sin(math.radians(a))) for a in (0, 30, 60, 90)]
    return [(r, d0)] + arc + [(to, d1)]


def camera():
    c = c10.Cam(N, 1.44)
    add = c.add
    P_BLUE, P_DEEP = c.t(BLUE, 0.04, 0.54), c.t(DEEP, 0.25, 0.75)
    bt = lambda lo, hi: kit.tone(SILVER, LZ - 0.6, LZ + 0.6, lo, hi, 0.0)                                      # noqa: E731
    P_SIL = c.t(SILVER, 0.08, 0.46)

    body = c.body("Body", pillow(FX, 0.0, 0.66, 2.16, 1.32, 0.18, -0.31, 0.31, e0=0.07, e1=0.07), P_BLUE)

    # the lens: three silver steps, a dark throat, a dome of glass
    add("Lens_Flange", bt(0.02, 0.40), lathe(FX, LY, LZ, step(0.55, 0.29, 0.385, 0.435, lip=0.05), sides=36, soft=True))
    add("Lens_Barrel", bt(0.10, 0.50), lathe(FX, LY, LZ, step(0.445, 0.36, 0.50, 0.355) + [(0.345, 0.488), (0.343, 0.38)], sides=36, soft=True))
    add("Lens_Throat", kit.flat(DEEP, 0.35), lathe(FX, LY, LZ, [(0.349, 0.38), (0.349, 0.470), (GLASS_R, 0.428)], sides=36))
    add("Lens_Glass", kit.flat(GLASS, 0.5), lathe(FX, LY, LZ, [(GLASS_R, 0.38), (GLASS_R, 0.424), (0.25, 0.452), (0.14, 0.472), (0.0, 0.48)], sides=24, soft=True))

    # the front: the flash, a silver bar; the grip nub on the end
    body.seat("Flash", FX, 0.31, rrect(FLY, FLZ, FLW, FLH, 0.035, 3), kit.flat(FLASH, 0.8), depth=0.04, proud=-0.014)
    add("Trim", P_SIL, pillow(FX, -0.60, 1.06, 0.54, 0.14, 0.068, 0.29, 0.348, e1=0.026, corner=4))
    add("Trim", P_SIL, pillow(FA, 0.0, 0.74, 0.17, 0.40, 0.083, 1.05, 1.14, e1=0.032, corner=4))

    # the top: two silver buttons, a dark panel with the power key
    for (bx, by), r, top in zip(BUTTONS, (0.205, 0.185), (1.44, 1.42)):
        add("Buttons", P_SIL, lathe(UP, bx, by, [(r, 1.28), (r, top - 0.045), (r - 0.012, top - 0.018), (r - 0.04, top), (0.0, top)], sides=28, soft=True))
    body.seat("Top_Panel", UP, 1.32, rrect(0.0, 0.52, 0.30, 0.62, 0.07, 3), P_DEEP, depth=0.035, proud=-0.012)
    add("Power", c.t(BLUE, 0.10, 0.60), pillow(UP, 0.0, 0.52, 0.12, 0.34, 0.058, 1.29, 1.326, e1=0.016, corner=3))

    # the back: the display in its dark frame, a round pad and two keys beside it
    body.seat("Screen_Bezel", FK, 0.31, rrect(SX, SZ, SW + 0.20, SH + 0.20, 0.08, 3), P_DEEP, slots=[rect(SX, SZ, SW + 0.02, SH + 0.02)], depth=0.05, sdepth=0.035)
    add("Screen", kit.flat(GLASS, 0.5), kit.prism(FK, rect(SX, SZ, SW, SH), 0.287, 0.305))
    add("Buttons", P_SIL, lathe(FK, 0.78, 0.50, [(0.17, 0.30), (0.17, 0.338), (0.158, 0.352), (0.10, 0.352), (0.092, 0.344), (0.085, 0.344)], sides=24, soft=True),
        lathe(FK, 0.78, 0.50, [(0.085, 0.30), (0.085, 0.362), (0.07, 0.372), (0.0, 0.372)], sides=16, soft=True),
        *[lathe(FK, bx, 0.92, [(0.07, 0.30), (0.07, 0.345), (0.058, 0.357), (0.0, 0.357)], sides=16, soft=True) for bx in (0.67, 0.89)])
    return c.done()


def turned(p, mask, x, y, amount=0.5, shade=0.25):
    """Turned metal seen along its axis: bright sectors where the light strikes across it, a dark
    sector opposite. x and y are positions across the axis, measured from it."""
    ang = np.degrees(np.arctan2(y, x))
    lobe = lambda at, width: np.exp(-(((ang - at + 180.0) % 360.0 - 180.0) / width) ** 2)                      # noqa: E731
    bright = lobe(126, 26) + 0.60 * lobe(-50, 20) + 0.28 * lobe(30, 10)
    dark = lobe(-126, 34) + 0.80 * lobe(64, 18) + 0.45 * lobe(-8, 13) + 0.35 * lobe(176, 12)
    p.tint(mask, (0.46, 0.48, 0.70), shade * dark)
    p.add(mask, (1.0, 1.0, 1.0), amount * bright)


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    sm = c10.jp.smooth
    col = p.colour
    body, glass, flash, screen = p.part("Body"), p.part("Lens_Glass"), p.part("Flash"), p.part("Screen")
    silver = p.part("Lens_Flange", "Lens_Barrel", "Buttons", "Trim")
    lit = glass | flash | screen
    X, Y, Z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up = np.clip(p.N[..., 2], 0.0, 1.0)
    upright = np.abs(p.N[..., 2]) < 0.7
    line = lambda d, w: 1.0 - sm(w * 0.5, w, np.abs(d))                                                         # noqa: E731

    # colour first. The shell is two blues: a lighter cap above a seam that steps down once
    seam = 0.84 - 0.07 * sm(-0.44, -0.30, Y) * (X > 0)
    upper = body & (Z > seam)
    col[upper] = np.clip(col[upper] * np.array((1.22, 1.20, 1.05)) + np.array((0.02, 0.04, 0.0)), 0.0, 1.0)
    band_z = 0.105 + 0.052 * (Y + 1.08)                                             # the white band at the foot, rising to the right
    band = body & (Z > band_z) & (Z < band_z + 0.105) & ((np.abs(Y) > -CAP) | (X > -0.26))   # across the front, round both end caps to their seams
    edge = sm(0.0, 0.008, Z - band_z) * sm(0.0, 0.008, band_z + 0.105 - Z)
    white = np.array((0.93, 0.95, 1.0)) * (0.90 + 0.10 * sm(band_z, band_z + 0.105, Z))[..., None]
    col[band] = col[band] + (white[band] - col[band]) * edge[band][:, None]
    p.decal(body & p.facing(FX.n), FX, -0.585, 0.50, 0.58, 0.58, art("mark"))
    for cy_, cz_, r_ in ((-0.20, 1.07, 0.048), (0.54, 1.17, 0.024)):                # two painted windows: the sensor, the lamp
        d = np.hypot(Y - cy_, Z - cz_)
        spot = body & p.facing(FX.n) & (d < r_ * 1.6)
        col[spot] = col[spot] * (1 - 0.85 * (1 - sm(r_ * 0.86, r_, d[spot])))[:, None] + np.array((0.03, 0.05, 0.16)) * (0.85 * (1 - sm(r_ * 0.86, r_, d[spot])))[:, None]
        p.add(spot, (0.55, 0.75, 1.0), 0.8 * (1 - sm(r_ * 0.16, r_ * 0.30, np.hypot(Y - cy_ + r_ * 0.3, Z - cz_ - r_ * 0.3))))
        p.add(spot, (0.50, 0.72, 1.0), 0.45 * np.exp(-((d - r_ * 1.12) / (r_ * 0.14)) ** 2) * sm(-0.2, 0.9, (cy_ - Y + Z - cz_) / (r_ * 1.5)))

    # light and shadow: glossy moulded plastic, polished metal
    p.occlude(0.78, tint=(0.16, 0.20, 0.50))
    p.light(amount=0.20)
    p.add(body, (0.30, 0.62, 1.0), 0.26 * up ** 2)                                  # the sky on what looks up
    seams = body & upright                                                          # the seams, painted: a dark line and a light one under it
    p.tint(seams, (0.30, 0.36, 0.62), line(Z - seam, 0.011))
    p.add(seams, (0.45, 0.72, 1.0), 0.40 * line(Z - seam + 0.016, 0.010))
    cap = seams & (Z < seam - 0.01) & (np.abs(X) > 0.2)
    p.tint(cap, (0.30, 0.36, 0.62), line(np.abs(Y) + CAP, 0.011))
    p.add(cap, (0.45, 0.72, 1.0), 0.35 * line(np.abs(Y) + CAP + 0.016, 0.010))
    front = body & p.facing(FX.n)
    p.sheen(front, (0.0, 1.0, -0.8), -1.30, 0.22, 0.20, (0.60, 0.82, 1.0))          # soft reflections across the gloss
    p.sheen(front, (0.0, 1.0, -0.8), -0.96, 0.05, 0.12, (0.60, 0.82, 1.0))
    p.sheen(body & p.facing(FK.n), (0.0, -1.0, -0.8), -1.25, 0.20, 0.14, (0.60, 0.82, 1.0))
    p.edges(0.035, 0.42, mask=body | p.part("Power"), colour=(0.55, 0.80, 1.0))
    p.edges(0.030, 0.30, mask=p.part("Screen_Bezel", "Top_Panel", "Lens_Throat"), colour=(0.45, 0.62, 1.0))

    lens = p.part("Lens_Flange", "Lens_Barrel")
    ax = p.facing(FX.n, 0.45)
    turned(p, lens & ax, Y - LY, Z - LZ, 0.62, 0.80)
    turned(p, lens & ~ax, Y - LY, Z - LZ, 0.40, 0.50)                               # the barrel's walls: the same light, quieter
    p.tint(lens & ~ax, (0.42, 0.56, 0.95), 0.30 * sm(0.2, -0.9, p.N[..., 2]))       # the shell's blue in their undersides
    tops = p.part("Buttons") & p.facing(UP.n, 0.45)
    for bx, by in BUTTONS:
        near = tops & (np.hypot(X - bx, Y - by) < 0.22)
        turned(p, near, Y - by, bx - X, 0.50, 0.55)
    pad = p.part("Buttons") & p.facing(FK.n, 0.45)
    turned(p, pad & (np.hypot(Y + 0.78, Z - 0.50) < 0.2), -(Y + 0.78), Z - 0.50, 0.45, 0.45)
    p.edges(0.026, 0.50, mask=silver, colour=(1.0, 1.0, 1.0))
    r = np.hypot(Y - LY, Z - LZ)
    throat = p.part("Lens_Throat")
    p.gradient(throat, (0.0, 1.0, -1.0), LY - LZ - 0.4, LY - LZ + 0.4, 0.70, 1.7)     # the throat: dark, a little sky in its lower right
    p.add(throat, (0.40, 0.62, 1.0), 0.55 * np.exp(-((r - GLASS_R - 0.026) / 0.007) ** 2))   # one fine ring turned into it

    # what is glass or lit is painted as itself
    col[lit] = p.base[lit]
    p.decal(glass, FX, LY, LZ, GLASS_R * 2, GLASS_R * 2, art("lens"))
    p.decal(flash, FX, FLY, FLZ, FLW, FLH, art("flash"))
    p.decal(screen & p.facing(FK.n), FK, SX, SZ, SW, SH, art("screen"))
    p.occlude(0.40, tint=(0.10, 0.20, 0.55), mask=glass)
    p.occlude(0.30, tint=(0.85, 0.45, 0.15), mask=flash)

    # the display's light on its frame, the flash's on the shell
    p.spill(screen, (0.50, 0.75, 1.0), radius=0.07, amount=0.30, onto=p.part("Screen_Bezel"))
    p.spill(flash, (1.0, 0.80, 0.45), radius=0.06, amount=0.35, onto=body)
