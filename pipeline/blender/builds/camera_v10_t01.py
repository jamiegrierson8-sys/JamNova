"""Tier 1, the disposable camera (after the user's concept sheet, "TIER 1 - DISPOSABLE CAMERA").

A chunky single-use film camera, soft at every corner like a moulded toy. In order of importance:
the yellow front with its red sweep; the big lit flash in its black housing; the black lens ring with
purple glass. No display: it is a film camera, and says so with a frame of film on its back.

The construction is its own: a black shell, a yellow front clipped over it, a flash housing sunk into
the front corner, so the back is one shell. The sweep, the black end of the front and every mark are painted, not built.
"""
import math

import numpy as np

import camera_tiers_v10 as c10
from camera_tiers_v10 import BLACK, FK, FX, GLASS, RED, UP, WHITE, YELLOW, kit, lathe, rrect

N = 1
INK, FLASH = BLACK, WHITE                                 # this camera's cells (camera_v10_t01_art.py)
LY, LZ, LENS_R, GLASS_R = 0.0, 0.47, 0.37, 0.235          # the lens: its axis, its ring, its glass
SWEEP = (2.244, -0.30, 1.967, 0.14)                      # the red sweep on the front: an arc's centre (y, z), its radius, its width
HY, HZ, HW, HH = 0.655, 1.035, 0.75, 0.52                  # the flash housing, seen from the front
DOOR = (-0.24, 0.52)
FY, FZ = -0.33, 0.99                                       # the viewfinder, on the front                                      # the film door's middle, on the back

WEIGHTS = {"Front": 1.5, "Flash": 2.2, "Lens_Glass": 2.4, "Finder_Glass": 2.0, "Door": 1.3}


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


def camera():
    c = c10.Cam(N, 1.36)
    add = c.add
    P_INK, P_INK_UP = c.t(INK, 0.10, 0.48), c.t(INK, 0.22, 0.60)
    P_YEL, P_GLASS = c.t(YELLOW, 0.30, 0.95), kit.flat(GLASS, 0.5)

    # the shell, the yellow front clipped over it, and the flash housing sunk into the corner
    body = c.body("Body", pillow(FX, 0.0, 0.61, 2.00, 1.18, 0.15, -0.36, 0.20, e0=0.08), P_INK)
    c.body("Front", pillow(FX, 0.0, 0.61, 2.04, 1.22, 0.17, 0.02, 0.36, e1=0.07), P_YEL)
    housing = c.body("Housing", pillow(FX, HY, HZ, HW, HH, 0.10, -0.02, 0.47, e0=0.09, e1=0.06), P_INK)
    housing.seat("Flash", FX, 0.47, rrect(HY, HZ, 0.54, 0.34, 0.05, 3), kit.flat(FLASH, 0.8), depth=0.05, proud=-0.022)
    add("Grip", c.t(YELLOW, 0.36, 1.0), pillow(FX, -0.74, 0.45, 0.40, 0.70, 0.07, 0.33, 0.39, e1=0.026, corner=3))

    # the lens: one fat black ring, a throat, a dome of glass
    lip = [(LENS_R - 0.05 * (1 - math.cos(math.radians(a))), 0.48 + 0.05 * math.sin(math.radians(a))) for a in (0, 30, 60, 90)]
    add("Lens_Ring", c.t(INK, 0.06, 0.48), lathe(FX, LY, LZ, [(LENS_R - 0.012, 0.33), (LENS_R, 0.36)] + lip + [(GLASS_R + 0.05, 0.53), (GLASS_R, 0.44)], sides=32, soft=True))
    add("Lens_Glass", P_GLASS, lathe(FX, LY, LZ, [(GLASS_R, 0.40), (GLASS_R, 0.438), (0.20, 0.464), (0.11, 0.479), (0.0, 0.484)], sides=24, soft=True))

    # the viewfinder: a little black frame on the front, an eyepiece on the back
    finder = c.body("Finder", pillow(FX, FY, FZ, 0.36, 0.24, 0.05, 0.30, 0.425, e1=0.03, corner=3), P_INK)
    finder.seat("Finder_Glass", FX, 0.425, rrect(FY, FZ, 0.24, 0.13, 0.03, 3), P_GLASS, depth=0.04, proud=-0.016)
    eye = c.body("Finder", pillow(FK, 0.29, 1.02, 0.30, 0.20, 0.04, 0.30, 0.40, e1=0.025, corner=3), P_INK)
    eye.seat("Finder_Glass", FK, 0.40, rrect(0.29, 1.02, 0.18, 0.10, 0.02, 3), P_GLASS, depth=0.035, proud=-0.014)

    # the top: the wind dial, the shutter button on its plinth
    add("Dial", P_INK_UP, lathe(UP, -0.08, -0.58, [(0.27, 1.14), (0.27, 1.295), (0.262, 1.322), (0.240, 1.340), (0.205, 1.345), (0.19, 1.345),
                                                   (0.18, 1.36), (0.0, 1.36)], sides=28, soft=True))
    add("Button", P_INK, pillow(UP, -0.04, -0.10, 0.26, 0.30, 0.05, 1.16, 1.262, e1=0.02, corner=3))
    add("Button", P_INK_UP, lathe(UP, -0.04, -0.10, [(0.085, 1.25), (0.085, 1.288), (0.07, 1.30), (0.0, 1.30)], sides=16, soft=True))

    # the back: the film door, proud of the shell by a hair
    body.seat("Door", FK, 0.36, rrect(DOOR[0], DOOR[1], 1.30, 0.80, 0.07, 3), c.t(INK, 0.16, 0.54), depth=0.04, proud=0.014)
    return c.done()


def ramp(p, source, z, sideways=0.4):
    """The colour a part has at each height: read off its upright faces, so another surface can be
    painted to match it exactly."""
    m = source & (np.abs(p.N[..., 2]) < sideways)
    zs, cs = p.P[..., 2][m], p.base[m]
    edges = np.linspace(zs.min(), zs.max(), 25)
    k = np.clip(np.digitize(zs, edges) - 1, 0, 23)
    mean = np.array([cs[k == i].mean(axis=0) if (k == i).any() else np.full(3, np.nan) for i in range(24)])
    mid = (edges[:-1] + edges[1:]) / 2
    ok = np.isfinite(mean[:, 0])
    return np.stack([np.interp(z, mid[ok], mean[ok, j]) for j in range(3)], axis=-1)


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    sm = c10.jp.smooth
    front, glass, flash = p.part("Front"), p.part("Lens_Glass"), p.part("Flash")
    panes = p.part("Finder_Glass")
    lit = glass | flash | panes
    y, z, _ = p.plane(FX)

    # colour first. The sweep: right of an arc the front is black like the shell, with a red band along the arc
    cy, cz, radius, width = SWEEP
    s = radius - np.hypot(y - cy, z - cz)                                           # 0 on the arc, growing to the right
    s = np.where((z > 0.79) & (y > 0.30), 1.0, s)                                   # behind the flash housing the front is black too
    aa = 0.004
    red = np.array((0.80, 0.07, 0.20)) + np.array((0.20, 0.20, 0.13)) * sm(0.0, 1.22, z)[..., None]
    ink = ramp(p, p.part("Body"), z)
    col = p.colour
    col[front] = c10.jp.mix(col[front], red[front], sm(-aa, aa, s[front]))
    col[front] = c10.jp.mix(col[front], ink[front], sm(width - aa, width + aa, s[front]))
    dark = (front & (s > width)) | p.part("Body", "Housing", "Dial", "Button", "Finder", "Lens_Ring", "Door")
    yellow = (front & (s < 0)) | p.part("Grip")
    p.gradient(yellow, 2, 0.0, 1.22, 0.94, 1.04)

    # light and shadow: soft moulded plastic
    p.occlude(0.78)
    p.light(amount=0.20)
    up = np.clip(p.N[..., 2], 0.0, 1.0)
    p.tint(dark, (0.56, 0.55, 0.62), 1.0 - up)                                      # black plastic: its sides stay deep
    p.add(dark, (0.34, 0.32, 0.70), 0.42 * up ** 1.5)                               # the sky on black plastic: violet on what looks up
    p.add(yellow, (1.0, 0.95, 0.55), 0.30 * up ** 2)
    p.sheen(yellow & p.facing(FX.n), (0.0, 1.0, -0.75), -0.92, 0.20, 0.16, (1.0, 0.98, 0.80))   # a soft reflection across the front
    p.sheen(yellow & p.facing(FX.n), (0.0, 1.0, -0.75), -0.62, 0.05, 0.10, (1.0, 0.98, 0.80))
    p.edges(0.035, 0.40, mask=yellow, colour=(1.0, 0.97, 0.72))
    p.edges(0.032, 0.40, mask=dark, colour=(0.62, 0.60, 1.0))
    dial = p.part("Dial") & (np.abs(p.N[..., 2]) < 0.5)                             # the dial's milled edge, painted
    turn = np.arctan2(p.P[..., 1] + 0.58, p.P[..., 0] + 0.08)
    p.tint(dial, (0.50, 0.48, 0.62), 0.5 + 0.5 * np.cos(turn * 40))
    bx, bz, _ = p.plane(FK)                                                         # thumb grooves on the back, beside the door
    zone = p.part("Body") & p.facing(FK.n, 0.9) & (np.abs(bx - 0.72) < 0.15) & (np.abs(bz - 0.50) < 0.24)
    phase = ((bx - 0.57) / 0.06) % 1.0
    ends = sm(0.24, 0.21, np.abs(bz - 0.50))
    p.tint(zone, (0.40, 0.38, 0.52), ends * sm(0.0, 0.08, phase) * sm(0.50, 0.42, phase))
    p.add(zone, (0.55, 0.53, 0.95), 0.30 * ends * sm(0.50, 0.58, phase) * sm(0.78, 0.66, phase))
    p.decal(front & p.facing(FX.n), FX, 0.76, 0.25, 0.30, 0.30, art("count"), 0.95)   # the printed marks, over the shading so they stay white
    p.decal(p.part("Door") & p.facing(FK.n), FK, DOOR[0], DOOR[1], 0.66, 0.44, art("film"), 0.90)
    shell = p.part("Body") & (np.abs(p.N[..., 0]) < 0.5)                            # the shell's parting line, round its middle
    px = p.P[..., 0] + 0.12
    p.tint(shell, (0.30, 0.28, 0.42), 1.0 - sm(0.004, 0.009, np.abs(px)))
    p.add(shell, (0.50, 0.48, 0.90), 0.18 * (1.0 - sm(0.004, 0.009, np.abs(px + 0.014))))
    r = np.hypot(y - LY, z - LZ)                                                    # the lens ring, painted as turned plastic
    ring = p.part("Lens_Ring")
    face = ring & p.facing(FX.n, 0.5)
    ang = np.degrees(np.arctan2(z - LZ, y - LY))
    sweep = np.exp(-(((ang - 128 + 180) % 360 - 180) / 34.0) ** 2) + 0.5 * np.exp(-(((ang + 52 + 180) % 360 - 180) / 26.0) ** 2)
    p.add(face, (0.50, 0.48, 0.86), 0.42 * sweep)
    arc = lambda at, half: sm(half, half - 14.0, np.abs((ang - at + 180.0) % 360.0 - 180.0))                   # noqa: E731
    gloss = np.exp(-((r - (LENS_R - 0.042)) / 0.017) ** 2)                          # the gloss: one crisp arc where the light strikes, a short one opposite
    p.add(ring, (0.88, 0.86, 1.0), gloss * (1.0 * arc(128, 50) + 0.40 * arc(-52, 26)))
    throat = ring & (r < GLASS_R + 0.045)
    p.tint(throat, (0.35, 0.33, 0.50), 0.75)
    p.add(throat, (0.55, 0.50, 0.95), 0.5 * np.exp(-((r - GLASS_R - 0.028) / 0.008) ** 2))    # one fine ring inside the throat

    # what is glass or lit is painted as itself: no shadow falls across it
    p.colour[lit] = p.base[lit]
    p.decal(glass, FX, LY, LZ, GLASS_R * 2, GLASS_R * 2, art("lens"))
    p.decal(flash, FX, HY, HZ, 0.54, 0.34, art("flash"))
    p.decal(panes & p.facing(FX.n), FX, FY, FZ, 0.24, 0.13, art("pane"))
    p.decal(panes & p.facing(FK.n), FK, 0.29, 1.02, 0.18, 0.10, art("pane"))
    p.occlude(0.45, tint=(0.30, 0.20, 0.55), mask=glass | panes)
    p.occlude(0.35, tint=(0.85, 0.45, 0.15), mask=flash)

    # and the flash's light falls on its own frame
    p.spill(flash, (1.0, 0.78, 0.42), radius=0.10, amount=0.42, onto=p.part("Housing"))
