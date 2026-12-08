"""Tier 7, the security camera (after the user's picture of a stylised teal security camera).

In order of importance: the big glossy lens in its thick silver rim; the pale visor that overhangs
it; the teal body with a lit green lamp; the rear panel of lit green bars; then the jointed bracket
it stands on. The bracket and its round foot plate are part of the camera (they are what makes it a
security camera), turned so that it stands on the ground.

Everything is one mesh. The lamp, the bars and the lens are painted lit; the bars, the lettering
and the panel seams are pictures or paint, not geometry.
"""
import math

import numpy as np

import camera_tiers_v10 as c10
import jamnova_paint as jp
from camera_tiers_v10 import FA, FF, FK, FX, UP, bench, box, cutrect, disc, edged, kit, lathe, prism, rect, stud

N = 7
TEAL, TEALD, HOOD, RIM, BARREL, MOUNT, DEEP, LAMP, JOINT = (0, 2), (1, 1), (1, 2), (2, 2), (3, 2), (4, 2), (6, 2), (0, 1), (2, 1)   # camera_v10_t07_art.py
AZ = 1.54                                    # the lens axis, and the body's middle
X0, X1 = -1.20, 0.50                         # the body's back and front
BW, HW = 0.53, 0.635                         # half the body's width, half the visor's
TOP = AZ + 0.76                              # the visor's top
GLASS = 0.40                                 # the radius of the lens's glass
PIVOT = 0.84                                 # the height of the yoke's axle
LAMP_AT = (0.36, AZ - 0.24)                  # the lamp on each side (x, z)
NAME = (-0.30, AZ - 0.07, 0.86, 0.258)       # the lettering on each side: x, z, width, height
SEAMS = (0.20, -0.74)                        # panel seams round the body, at these x

WEIGHTS = {"Lens_Glass": 2.4, "Screen": 2.6, "Body": 1.5, "Hood": 1.3, "Lamp": 2.0, "Bolts": 0.6, "Cable": 0.6, "Stem": 0.7}


def camera():
    c = c10.Cam(N, TOP)
    add = c.add
    P_BODY = edged(kit.tone(TEAL, AZ - 0.5, AZ + 0.5, 0.50, 0.90, 0.06), TEAL, 1.0)
    P_TEALD = c.t(TEALD, 0.50, 1.0)
    P_HOOD = edged(kit.tone(HOOD, AZ + 0.1, TOP, 0.44, 0.62, 0.0), HOOD, 0.80)
    P_RIM = kit.tone(RIM, AZ - 0.6, AZ + 0.6, 0.30, 0.86, 0.0)
    P_BARREL = kit.tone(BARREL, AZ - 0.45, AZ + 0.45, 0.20, 0.95, 0.0)
    P_MOUNT, P_MOUNT_LT = c.t(MOUNT, 0.50, 1.0), kit.tone(MOUNT, 0.0, 0.9, 0.45, 1.0, 0.12)
    P_JOINT, P_BOLT = kit.flat(JOINT, 0.5, top=0.2), kit.flat(MOUNT, 0.35)
    bolts = lambda fr, d, spots, r=0.042: add("Bolts", P_BOLT, *[stud(fr, x, y, r, d, sides=8) for x, y in spots])   # noqa: E731

    # the body: a long box with its four long edges cut wide, as the picture's
    ends = lambda e: kit.at(FX, X0)(e) or kit.at(FX, X1)(e)                                                      # noqa: E731
    body = c.body("Body", kit.chamfer(prism(FX, cutrect(0.0, AZ, BW * 2, 0.92, 0.12), X0, X1), width=0.035, where=ends), P_BODY)
    body.seat("Screen_Bezel", FK, -X0, cutrect(0.0, AZ, 0.84, 0.70, 0.07), kit.tone(TEAL, AZ - 0.45, AZ + 0.45, 0.55, 1.0, 0.0),
              slots=[rect(0.0, AZ, 0.70, 0.56)], depth=0.065, sdepth=0.06)
    add("Screen", kit.flat(DEEP, 0.4), prism(FK, rect(0.0, AZ, 0.67, 0.53), -X0 - 0.043, -X0 - 0.015))
    for fr, sx in ((FA, 1), (FF, -1)):
        bolts(fr, BW, [(sx * -1.08, AZ - 0.24), (sx * -1.08, AZ + 0.22), (sx * 0.06, AZ - 0.24)])
        x, z = LAMP_AT
        add("Lamp_Bezel", P_BOLT, lathe(fr, sx * x, z, [(0.088, BW - 0.005), (0.088, BW + 0.012), (0.070, BW + 0.022)], sides=12))
        add("Lamp", kit.flat(LAMP, 0.6), lathe(fr, sx * x, z, [(0.062, BW), (0.062, BW + 0.018), (0.040, BW + 0.040), (0.0, BW + 0.048)], sides=12))

    # the visor: one folded sheet over the top, its skirts stepping down towards the lens, raked at the front
    z0, z1 = AZ + 0.34, AZ + 0.14                                                                                # the skirts' lower edge, back and front
    profile = [(-1.34, z0), (0.16, z0), (0.36, z1), (1.34, z1), (1.62, TOP - 0.06), (1.56, TOP), (-1.28, TOP), (-1.34, TOP - 0.06)]
    fold = lambda e: all(abs(v.co.z - TOP) < 1e-4 and abs(abs(v.co.y) - HW) < 1e-4 for v in e.verts)             # noqa: E731
    hood = kit.chamfer(prism(FA, profile, -HW, HW), width=0.09, where=fold)
    hood = kit.cut(hood, prism(FA, [(-2.0, 1.0), (2.2, 1.0), (2.2, TOP - 0.17), (-2.0, TOP - 0.17)], -HW + 0.06, HW - 0.06))
    add("Hood", P_HOOD, hood)
    add("Spacer", kit.flat(JOINT, 0.6), box(-1.10, 0.40, -0.42, 0.42, AZ + 0.44, TOP - 0.15, e=0.0))
    for fr, sx in ((FA, 1), (FF, -1)):
        bolts(fr, HW, [(sx * 1.14, z1 + 0.14), (sx * 0.56, z1 + 0.14), (sx * -0.06, z0 + 0.12), (sx * -1.16, z0 + 0.12)], r=0.045)

    bolts(UP, TOP, [(sx, sy * 0.44) for sx in (-1.14, 1.40) for sy in (-1, 1)], r=0.05)

    # the lens: a flange on the body, a plain barrel, the thick rim, one dome of glass (painted)
    add("Flange", P_TEALD, lathe(FX, 0.0, AZ, [(0.47, X1 - 0.01), (0.50, X1 + 0.02), (0.50, X1 + 0.08), (0.46, X1 + 0.10)], sides=32))
    add("Lens_Barrel", P_BARREL, lathe(FX, 0.0, AZ, [(0.43, X1 + 0.06), (0.43, 1.00)], sides=32))
    add("Lens_Rim", P_RIM, lathe(FX, 0.0, AZ, [(0.48, 0.93), (0.565, 0.98), (0.565, 1.26), (0.515, 1.34), (0.465, 1.34), (0.405, 1.26), (0.405, 1.20)], sides=32))
    g = GLASS
    add("Lens_Glass", kit.flat(DEEP, 0.3), lathe(FX, 0.0, AZ, [(g, 1.21), (g, 1.235), (g * 0.84, 1.272), (g * 0.50, 1.298), (0.0, 1.306)], sides=32))

    # the bracket: a round foot plate, a stem, a grooved drum, a dark knuckle on an axle, the teal yoke
    add("Foot", P_MOUNT_LT, lathe(UP, 0.0, 0.0, [(0.60, 0.0), (0.64, 0.035), (0.64, 0.075), (0.59, 0.12)], sides=28),
        lathe(UP, 0.0, 0.0, [(0.36, 0.10), (0.36, 0.165), (0.32, 0.195)], sides=24))
    bolts(UP, 0.12, [(0.48 * math.cos(math.radians(a)), 0.48 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)], r=0.06)
    add("Stem", P_MOUNT, lathe(UP, 0.0, 0.0, [(0.22, 0.17), (0.22, 0.40)], sides=20))
    add("Collar", P_MOUNT_LT, lathe(UP, 0.0, 0.0, [(0.29, 0.34), (0.335, 0.38), (0.335, 0.50), (0.30, 0.52), (0.30, 0.55), (0.335, 0.57),
                                                  (0.335, 0.62), (0.27, 0.67)], sides=24))
    add("Knuckle", P_JOINT, lathe(UP, 0.0, 0.0, [(0.19, 0.64), (0.24, 0.70), (0.24, PIVOT), (0.17, PIVOT + 0.10)], sides=16),
        lathe(FA, 0.0, PIVOT, [(0.15, -0.31), (0.15, 0.31)], sides=16))
    cheek = [(-0.12, PIVOT - 0.23), (0.12, PIVOT - 0.23), (0.25, PIVOT - 0.09), (0.36, AZ - 0.44), (-0.36, AZ - 0.44), (-0.25, PIVOT - 0.09)]
    for fr in (FA, FF):
        add("Yoke", P_TEALD, bench.plate(fr, cheek, 0.29, 0.40, 0.03))
        add("Pivot", kit.tone(TEAL, 0.5, 1.2, 0.5, 0.95, 0.0), lathe(fr, 0.0, PIVOT, [(0.21, 0.39), (0.21, 0.445), (0.185, 0.47)], sides=20))
        add("Pivot_Cap", kit.flat(RIM, 0.85), lathe(fr, 0.0, PIVOT, [(0.115, 0.465), (0.115, 0.49), (0.095, 0.505)], sides=14))
    add("Yoke", P_TEALD, box(-0.36, 0.36, -0.36, 0.36, AZ - 0.51, AZ - 0.43, e=0.0))               # its ends inside the cheeks, not in the plane of their faces
    path = kit.fillet([(-0.84, 0.0, AZ - 0.44), (-0.84, 0.0, 0.46), (-0.26, 0.0, 0.46)], 0.27, steps=6)           # the cable, from body to drum
    add("Cable", P_JOINT, kit.pipe(path, 0.055, sides=8))
    add("Gland", P_BOLT, disc(UP, -0.84, 0.0, AZ - 0.54, AZ - 0.45, 0.095, 10))
    return c.done()


# --------------------------------------------------------------------------- painting
def seam(p, mask, coord, at, width=0.020, depth=0.62):
    """A painted panel seam: a dark groove where `coord` passes `at`, a caught light line beside it."""
    d = coord - at
    m = mask & (np.abs(d) < width * 4)
    groove = 1.0 - jp.smooth(width * 0.45, width, np.abs(d[m]))
    lip = np.exp(-((d[m] - width * 1.7) / (width * 0.6)) ** 2)
    c = p.colour[m] * (1.0 - depth * groove)[:, None]
    p.colour[m] = 1.0 - (1.0 - c) * (1.0 - 0.6 * depth * lip[:, None])


def bounce(p, mask, colour=(1.0, 0.56, 0.26), amount=0.30):
    """Warm light thrown up from below onto whatever faces down: the picture's orange undersides."""
    p.add(mask, colour, amount * np.clip(-p.N[..., 2], 0.0, 1.0) ** 1.2)


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    x = p.P[..., 0]
    body, hood = p.part("Body"), p.part("Hood")
    teal = p.part("Body", "Yoke", "Pivot", "Flange", "Screen_Bezel")
    metal = p.part("Foot", "Stem", "Collar", "Bolts", "Lamp_Bezel", "Gland", "Pivot_Cap")
    rim, barrel = p.part("Lens_Rim"), p.part("Lens_Barrel")
    glass, screen, lamp = p.part("Lens_Glass"), p.part("Screen"), p.part("Lamp")
    lit = glass | screen | lamp
    side = p.facing(FA.n, 0.9) | p.facing(FF.n, 0.9)
    top = hood & p.facing((0, 0, 1), 0.9) & (p.P[..., 2] > TOP - 0.02)

    # colour first
    y, z = p.P[..., 1], p.P[..., 2]
    under = hood & (p.N[..., 2] < -0.5)
    lip = hood & (p.N[..., 0] > 0.5)                                                                           # the visor's raked front
    fold = hood & (np.abs(p.N[..., 1]) > 0.3) & (p.N[..., 2] > 0.3)                                            # and the fold along each side of its top
    p.vary(teal, 0.04, 0.5, warm=0.04)
    p.vary(hood, 0.03, 0.6, seed=3)
    p.vary(metal | rim | barrel, 0.06, 0.25, seed=5, warm=0.08)
    p.tint(body & (x > SEAMS[0]), (0.74, 0.90, 0.95), 1.0)                                                     # the body's front collar: a deeper teal
    for at in SEAMS:
        seam(p, body, x, at)
    cx, cz, w, h = NAME
    p.decal(body & p.facing(FA.n, 0.9), FA, cx, cz, w, h, art("name"))
    p.decal(body & p.facing(FF.n, 0.9), FF, -cx, cz, w, h, art("name"))
    p.gradient(body, (0.25, 0.0, 1.0), AZ - 0.55, AZ + 0.45, 0.90, 1.05)                                       # each surface carries its own fall of light
    skirts = hood & side
    p.gradient(skirts, 2, AZ + 0.14, TOP, 0.86, 1.06)
    p.tint(skirts, (0.90, 0.90, 1.0), jp.smooth(TOP - 0.1, AZ + 0.14, z))
    p.tint(top, (0.90, 0.92, 1.0), jp.smooth(0.9, -1.3, x))                                                    # the visor's top: cooler towards the back
    panel = (-1.02, 1.28, 0.36)                                                                                # a pressed panel in the top: back, front, half its width
    for at, sign in ((panel[0], -1.0), (panel[1], 1.0)):
        seam(p, top & (np.abs(y) < panel[2] + 0.02), sign * x, sign * at, 0.022, 0.26)
    for sign in (-1.0, 1.0):
        seam(p, top & (x > panel[0] - 0.02) & (x < panel[1] + 0.02), sign * y, panel[2], 0.022, 0.26)
    p.decal(top, UP, 0.76, 0.09, 0.42, 0.28, art("chevrons"))                                                   # drawn on it: which way it looks, its number, its vents
    p.decal(top, UP, -0.08, 0.09, 0.56, 0.224, art("stencil"))
    p.decal(top, UP, -0.74, 0.0, 0.30, 0.40, art("vents"), turn=90.0)

    # then light and shadow: violet in the hollows, a warm bounce from below, a bold caught line on every edge
    p.occlude(0.85, tint=(0.34, 0.25, 0.52))
    p.light(amount=0.22, sky=0.06)
    bounce(p, ~lit & ~hood, amount=0.55)
    bounce(p, hood, amount=0.20)
    p.add(under, (1.0, 0.58, 0.26), 0.55 * jp.smooth(0.55, 1.5, x))                                            # warm light gathers under the visor's lip
    inner = hood & (np.abs(y) < HW - 0.055) & (z < TOP - 0.16) & (np.abs(p.N[..., 1]) > 0.5)                   # and on the inside of its skirts
    p.add(inner, (1.0, 0.58, 0.26), 0.45 * jp.smooth(0.55, 1.5, x))
    p.add(barrel | rim, (1.0, 0.56, 0.24), 0.30 * jp.smooth(AZ + 0.05, AZ - 0.45, z))                          # and along the underside of the barrel and rim
    p.sheen(top, (0.10, 1.0, 0.0), -0.24, 0.17, 0.75)                                                          # the visor's gloss: one broad soft band of light down its length
    p.sheen(top, (0.10, 1.0, 0.0), 0.34, 0.035, 0.50)                                                          # and a narrow hard one beside it
    p.add(lip, (1.0, 1.0, 1.0), 0.55 * jp.smooth(AZ + 0.2, TOP, z))                                            # the raked lip and the folds catch the light
    p.add(fold, (1.0, 1.0, 1.0), 0.45)
    p.sheen(body & side, (1.0, 0.0, 0.55), -0.02 + AZ * 0.48 - 0.70, 0.16, 0.22)
    p.sheen(rim, (0.0, -0.5, 1.0), AZ * 0.894 + 0.40, 0.14, 0.45)                                              # the rim, lit from above on the show side
    p.edges(0.060, 0.85, mask=teal, colour=(0.86, 1.0, 1.0))                                                   # the bevels' caught edges, as the picture paints them
    p.edges(0.050, 0.80, mask=hood)
    p.edges(0.042, 0.62, mask=rim | barrel | metal)
    p.edges(0.030, 0.30, mask=~(teal | hood | rim | barrel | metal | lit))

    # what is lit is painted lit
    p.colour[lit] = p.base[lit]
    p.decal(glass, FX, 0.0, AZ, GLASS * 2, GLASS * 2, art("lens"))
    p.decal(screen & p.facing(FK.n), FK, 0.0, AZ, 0.67, 0.53, art("bars"))
    for fr, sx in ((FA, 1), (FF, -1)):
        p.decal(lamp & p.facing(fr.n, 0.0), fr, sx * LAMP_AT[0], LAMP_AT[1], 0.126, 0.126, art("lamp"))
    p.spill(lamp, (0.45, 1.0, 0.30), radius=0.10, amount=0.55, onto=body)
    p.spill(screen, (0.40, 1.0, 0.30), radius=0.14, amount=0.40, onto=p.part("Screen_Bezel", "Hood", "Spacer"))
