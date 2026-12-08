"""Tier 8, the steampunk camera (after the user's picture of a rangefinder rebuilt in wood, copper and steel).

In order of importance: the great dish of the flash with its lit bulb; the copper pipe looped over the
top; the lens of stepped steel, copper and wood rings; then the body's bands of wood, black leatherette
and worn steel, the battery grip on its struts, the keys on their ring, the cap hanging by the lens,
and on the back a pressure gauge and a maker's plate.

Its richness is in its materials, and those are painted: wood grain, leatherette, spun and brushed
metal, verdigris in copper's hollows, grime in steel's. The gauge's face, the plate's lettering and
all the glass are pictures. Everything is one mesh; the bulb is painted lit.
"""
import math

import numpy as np
from mathutils import Vector

import camera_tiers_v10 as c10
import jamnova_paint as jp
from camera_tiers_v10 import FA, FF, FK, FX, UP, Frame, bench, box, cutrect, disc, kit, knob, lathe, ngon, prism, rect, ribbed, ring, stud

N = 8
WOOD, WOODD, LEATHER, COPPER, STEELW, DISH, GLASSD, BULB, FACE = (0, 2), (1, 1), (2, 1), (4, 2), (1, 2), (2, 2), (6, 2), (0, 1), (3, 2)   # camera_v10_t08_art.py
BX, CY, BW = 0.36, -0.11, 1.78               # half the body's depth, its middle across, its width
BH = 1.28                                    # the top deck
LY, LZ = -0.12, 0.54                         # the lens axis
GLASS = 0.235
_DN = Vector((0.80, 0.18, 0.42)).normalized()
_DU = (Vector((0, 0, 1)) - _DN.z * _DN).normalized()
DC = Vector((0.10, 0.70, 2.22))
DF = Frame(tuple(DC), tuple(_DN), up=tuple(_DU))          # the flash dish: its middle, the way it faces
DISH_R = 0.77
_QS = DC - 0.45 * _DU - 0.12 * _DN                                     # where the back of the dish meets its mount, low down
_QN = (-0.414 * _DU - 0.910 * _DN).normalized()                       # and the way the dish's back faces there
QF = Frame(tuple(_QS), tuple(_QN), up=tuple((_DN - _DN.dot(_QN) * _QN).normalized()))
GAUGE = (-0.10, 0.52, 0.24)                  # the gauge on the back: across (FK), height, the radius of its face
PLATE = (0.50, 0.36, 0.46, 0.20)             # the maker's plate on the back: across (FK), height, width, height
FINDER = (-0.40, 1.07, 0.42, 0.13)           # the viewfinder's glass on the front
PORT = (0.34, 1.07, 0.075)                   # the round window beside it
EYE = (0.40, 1.07, 0.085)                    # the eyepiece on the back (FK)
_CA = math.radians(20.0)
CF = Frame((0.62, 0.50, 0.27), (math.cos(_CA), math.sin(_CA), 0.0))     # the lens cap, hanging beside the lens

WEIGHTS = {"Lens_Glass": 2.6, "Gauge_Face": 2.6, "Plate": 2.4, "Finder": 2.0, "Porthole": 1.6, "Eye_Glass": 1.6, "Bulb": 1.6, "Rivets": 0.6,
           "Keys": 0.8, "Dish": 1.1}


def plan(grow=0.0):
    """The body's plan: a long box with round ends, grown by `grow`."""
    return c10.rrect(0.0, CY, BX * 2 + 2 * grow, BW + 2 * grow, 0.30 + grow, steps=5)


def camera():
    c = c10.Cam(N, 3.1)
    add = c.add
    tone = lambda cell, z0, z1, a, b, top=0.08: kit.tone(cell, z0, z1, a, b, top)                                 # noqa: E731
    P_WOOD, P_WOODD = tone(WOOD, 0.0, 1.3, 0.42, 0.76), kit.flat(WOODD, 0.6, top=0.2)
    P_STEEL, P_COPPER = tone(STEELW, 0.0, 1.3, 0.12, 0.38, 0.04), tone(COPPER, 0.0, 3.0, 0.34, 0.64, 0.08)
    P_GLASS = kit.flat(GLASSD, 0.5)
    rivets = lambda fr, d, spots, r=0.032: add("Rivets", kit.flat(STEELW, 0.60), *[stud(fr, x, y, r, d) for x, y in spots])   # noqa: E731

    # the body: wood at the foot, black leatherette, wood again above, a strap of steel at each join
    add("Base", tone(WOOD, 0.0, 0.2, 0.34, 0.62), kit.chamfer(prism(UP, plan(0.02), 0.0, 0.17), width=0.03, where=kit.at(UP, 0.0)))
    leather = c.body("Leather", prism(UP, plan(), 0.15, 0.86), tone(LEATHER, 0.15, 0.86, 0.35, 0.75, 0.0))
    add("Straps", P_STEEL, prism(UP, plan(0.035), 0.16, 0.225), prism(UP, plan(0.035), 0.815, 0.885))
    top = c.body("Top", kit.chamfer(prism(UP, plan(0.02), 0.87, BH), width=0.045, where=kit.at(UP, BH)), tone(WOOD, 0.87, BH, 0.46, 0.78))
    for fr in (FX, FK):
        rivets(fr, BX + 0.035, [(sy * 0.60 + (CY if fr is FX else -CY), z) for sy in (-1, 1) for z in (0.193, 0.85)])

    # the front: the viewfinder in its steel frame, a round window, a wood plaque
    x, z, w, h = FINDER
    top.seat("Finder_Frame", FX, BX + 0.02, cutrect(x, z, w + 0.14, h + 0.13, 0.03), P_STEEL, slots=[rect(x, z, w + 0.02, h + 0.02)], depth=0.05, sdepth=0.05)
    add("Finder", P_GLASS, prism(FX, rect(x, z, w, h), BX - 0.013, BX + 0.012))
    x, z, r = PORT
    add("Port_Ring", P_COPPER, lathe(FX, x, z, [(r + 0.045, BX), (r + 0.045, BX + 0.06), (r + 0.02, BX + 0.08), (r + 0.005, BX + 0.08), (r, BX + 0.05)], sides=16))
    add("Porthole", P_GLASS, disc(FX, x, z, BX + 0.04, BX + 0.058, r, 16))
    leather.seat("Plaque", FX, BX, cutrect(0.52, 0.66, 0.24, 0.26, 0.05), tone(WOOD, 0.5, 0.8, 0.50, 0.80), depth=0.03, proud=0.03)
    rivets(FX, BX + 0.03, [(0.52, 0.66)], r=0.034)

    # the lens: stepped rings of steel, copper and wood; the glass one dome, painted
    bt = lambda cell, lo, hi: kit.tone(cell, LZ - 0.5, LZ + 0.5, lo, hi, 0.0)                                   # noqa: E731
    d = BX
    add("Lens_Steel", bt(STEELW, 0.10, 0.48), lathe(FX, LY, LZ, [(0.50, d - 0.02), (0.50, d + 0.09), (0.47, d + 0.13), (0.44, d + 0.13), (0.44, d + 0.27)], sides=32))
    add("Lens_Copper", bt(COPPER, 0.26, 0.70), ribbed(FX, LY, LZ, 0.425, 22, d + 0.25, d + 0.44, depth=0.03, inner=0.14))
    add("Lens_Wood", bt(WOOD, 0.30, 0.80), lathe(FX, LY, LZ, [(0.36, d + 0.42), (0.36, d + 0.56)], sides=32))
    add("Lens_Copper", bt(COPPER, 0.26, 0.70), lathe(FX, LY, LZ, [(0.385, d + 0.54), (0.385, d + 0.59), (0.365, d + 0.61)], sides=32))
    f = d + 0.59
    add("Lens_Wood", bt(WOOD, 0.30, 0.80), lathe(FX, LY, LZ, [(0.34, f), (0.36, f + 0.03), (0.36, f + 0.15), (0.33, f + 0.18), (0.275, f + 0.18), (0.245, f + 0.13), (0.245, f + 0.09)], sides=32))
    g = GLASS
    add("Lens_Glass", P_GLASS, lathe(FX, LY, LZ, [(g, f + 0.095), (g, f + 0.115), (g * 0.80, f + 0.142), (0.0, f + 0.155)], sides=28))

    # the cap, hanging beside the lens on its arm
    add("Cap_Rim", P_COPPER, lathe(CF, 0.0, 0.0, [(0.26, -0.03), (0.26, 0.03), (0.245, 0.045)], sides=24))
    add("Cap_Face", tone(WOOD, 0.0, 0.55, 0.45, 0.78), lathe(CF, 0.0, 0.0, [(0.215, 0.04), (0.215, 0.058), (0.20, 0.068)], sides=24))
    add("Cap_Rim", P_COPPER, kit.pipe(kit.fillet([(d + 0.20, LY + 0.40, 0.42), (d + 0.24, 0.50, 0.56), tuple(CF.p(0.0, 0.25, 0.0))], 0.05, steps=3), 0.028, sides=6))

    # the top: the wind knob, the shutter button, the lever, the copper pipe looped over it all
    add("Knob", P_WOODD, ribbed(UP, 0.0, -0.68, 0.25, 18, BH, BH + 0.16, depth=0.03, inner=0.10))
    add("Knob_Cap", tone(WOOD, BH, BH + 0.25, 0.48, 0.76, 0.12), lathe(UP, 0.0, -0.68, [(0.20, BH - 0.01), (0.20, BH + 0.19), (0.17, BH + 0.215)], sides=20))
    add("Button", P_STEEL, lathe(UP, 0.08, -0.36, [(0.105, BH), (0.105, BH + 0.07), (0.085, BH + 0.09)], sides=14), knob(UP, 0.08, -0.36, BH + 0.09, 0.055, 0.045, 10))
    add("Lever", P_STEEL, bench.plate(UP, [(0.12, 0.20), (0.33, 0.24), (0.33, 0.30), (0.12, 0.34)], BH - 0.01, BH + 0.04, 0.012))
    rivets(UP, BH + 0.04, [(0.17, 0.27)], r=0.04)
    px, pa, pb, pr = -0.04, -0.18, 0.20, 0.085
    path = kit.fillet([(px, pa, BH - 0.02), (px, pa, 2.24), (px, pb, 2.24), (px, pb, BH - 0.02)], 0.17, steps=7)
    add("Pipe", kit.tone(COPPER, BH, 2.35, 0.36, 0.64, 0.0), kit.pipe(path, pr, sides=14))
    for y in (pa, pb):
        add("Copper", P_COPPER, lathe(UP, px, y, [(0.135, BH - 0.01), (0.135, BH + 0.09), (0.11, BH + 0.12)], sides=14))
    add("Ferrule", P_WOODD, lathe(UP, px, pa, [(0.105, BH + 0.13), (0.125, BH + 0.15), (0.125, BH + 0.25), (0.105, BH + 0.27)], sides=14))
    add("Copper", P_COPPER, lathe(UP, px, pa, [(0.10, BH + 0.30), (0.115, BH + 0.315), (0.115, BH + 0.365), (0.10, BH + 0.38)], sides=14))

    # the flash: a short, fat copper collar on the deck, the spun dish standing on it, the bulb in its holder
    add("Post", P_COPPER, lathe(UP, 0.06, 0.58, [(0.20, BH - 0.01), (0.20, BH + 0.06), (0.165, BH + 0.09), (0.165, BH + 0.24), (0.19, BH + 0.26), (0.19, BH + 0.31),
                                                (0.15, BH + 0.35)], sides=18),
        kit.pipe([(0.06, 0.58, BH + 0.28), tuple(_QS + 0.12 * _QN)], 0.12, sides=14),
        lathe(QF, 0.0, 0.0, [(0.17, -0.03), (0.17, 0.09), (0.125, 0.15)], sides=16),
        lathe(DF, 0.0, 0.0, [(0.09, -0.27), (0.14, -0.24), (0.14, -0.17)], sides=14))
    R = DISH_R
    add("Dish", kit.flat(DISH, 0.42), lathe(DF, 0.0, 0.0, [(0.12, -0.21), (0.34, -0.17), (0.56, -0.07), (0.71, 0.07), (R, 0.17), (R, 0.205), (R - 0.04, 0.205),
                                                       (0.67, 0.10), (0.52, -0.02), (0.32, -0.11), (0.12, -0.15)], sides=28))
    add("Holder", P_COPPER, lathe(DF, 0.0, 0.0, [(0.075, -0.15), (0.075, -0.02), (0.055, 0.0)], sides=14))
    add("Bulb", kit.flat(BULB, 0.6), lathe(DF, 0.0, 0.0, [(0.05, -0.01), (0.11, 0.05), (0.13, 0.12), (0.10, 0.19), (0.0, 0.235)], sides=14))

    # the battery grip on its two struts: steel foot and cap, wood between
    add("Grip_Wood", tone(WOOD, 0.14, 0.86, 0.40, 0.74), box(-0.22, 0.22, 0.92, 1.30, 0.14, 0.86, c=0.05, e=0.0))
    add("Grip_Steel", P_STEEL, box(-0.25, 0.25, 0.89, 1.33, 0.0, 0.17, c=0.06, e=0.0, bottom=0.03), box(-0.25, 0.25, 0.89, 1.33, 0.83, 1.02, c=0.06, e=0.0, top=0.05))
    add("Button", kit.flat(WOODD, 0.8), knob(UP, 0.05, 1.05, 1.02, 0.075, 0.05, 12))
    add("Button", P_STEEL, knob(UP, -0.10, 1.20, 1.02, 0.05, 0.035, 10))
    for z in (0.36, 0.68):
        add("Struts", P_COPPER, lathe(FF, 0.0, z, [(0.06, 0.70), (0.06, 0.93)], sides=14), lathe(FF, 0.0, z, [(0.08, 0.80), (0.09, 0.815), (0.09, 0.855), (0.08, 0.87)], sides=14))

    # the keys, on a ring through a lug at the other end
    add("Lug", kit.flat(LEATHER, 0.7), kit.pipe(kit.fillet([(0.0, -0.95, 0.99), (0.0, -1.17, 0.99), (0.0, -1.17, 0.81), (0.0, -0.95, 0.81)], 0.08, steps=4), 0.035, sides=8))
    ry, rz, rr = -1.20, 0.72, 0.13
    add("Keys", P_STEEL, kit.pipe([(0.0, ry + rr * math.sin(2 * math.pi * k / 16), rz + rr * math.cos(2 * math.pi * k / 16)) for k in range(17)], 0.02, sides=6))
    blade = [(-0.03, -0.44), (0.0, -0.47), (0.03, -0.44), (0.03, -0.40), (0.05, -0.38), (0.05, -0.34), (0.03, -0.32), (0.03, -0.28), (0.05, -0.26),
             (0.05, -0.22), (0.03, -0.20), (0.03, -0.165), (-0.03, -0.165)]
    for k, turn in enumerate((13.0, -11.0)):
        a = math.radians(turn)
        fr = Frame((0.0, ry, rz - rr + 0.03), (1, 0, 0), up=(0.0, math.sin(a), math.cos(a)))
        d0 = 0.012 - 0.04 * k
        add("Keys", P_STEEL, ring(fr, ngon(0.0, -0.09, 0.09, 8), ngon(0.0, -0.09, 0.04, 8), d0, d0 + 0.028), prism(fr, blade, d0 + 0.005, d0 + 0.023))   # the blade thinner than the bow

    # the back: a pressure gauge (its face a picture), the maker's plate, the eyepiece
    x, z, r = GAUGE
    add("Bezel", P_COPPER, lathe(FK, x, z, [(r + 0.07, BX - 0.01), (r + 0.07, BX + 0.05), (r + 0.04, BX + 0.085), (r + 0.01, BX + 0.085), (r, BX + 0.04)], sides=24))
    add("Gauge_Face", kit.flat(FACE, 0.7), disc(FK, x, z, BX + 0.03, BX + 0.048, r, 24))
    x, z, w, h = PLATE
    add("Plate", kit.flat(COPPER, 0.8), bench.plate(FK, cutrect(x, z, w, h, 0.03), BX - 0.01, BX + 0.025, 0.008))
    x, z, r = EYE
    add("Eyepiece", P_STEEL, lathe(FK, x, z, [(r + 0.05, BX + 0.01), (r + 0.05, BX + 0.10), (r + 0.02, BX + 0.12), (r + 0.005, BX + 0.12), (r, BX + 0.08)], sides=16))
    add("Eye_Glass", P_GLASS, disc(FK, x, z, BX + 0.07, BX + 0.088, r, 16))
    return c.done()


# --------------------------------------------------------------------------- painted materials
def wood(p, mask, axis=1, seed=3, lines=9.0, strength=1.0):
    """Painted wood: long streaks along `axis`, darker growth lines that run with it and wander a
    little, slow change of tone."""
    stretch = np.ones(3)
    stretch[axis] = 0.08
    q = p.P[mask] * stretch
    across = q[:, (axis + 1) % 3] + q[:, (axis + 2) % 3]
    field = across * lines + jp.noise(q, 0.22, seed) * 1.3
    line = 1.0 - jp.smooth(0.0, 0.34, np.abs((field % 1.0) - 0.5) * 2.0)
    line = line * (0.45 + 0.55 * jp.noise(q, 0.12, seed + 3))                    # some lines strong, some faint
    streak = jp.noise(q, 0.040, seed + 1) - 0.5
    slow = jp.noise(q, 0.50, seed + 2) - 0.5
    c = p.colour[mask] * (1.0 + strength * (0.20 * streak + 0.26 * slow))[:, None]
    c = c * (1.0 - strength * 0.50 * line[:, None] * np.array([0.85, 1.0, 1.1]))
    p.colour[mask] = np.clip(c, 0.0, 1.0)


def leather(p, mask, seed=4):
    """Painted leatherette: a fine, soft mottle, with a few pale flecks where its grain catches light."""
    P = p.P[mask]
    fine = jp.noise(P, 0.028, seed) * 0.6 + jp.noise(P + 0.37, 0.060, seed + 2) * 0.4
    slow = jp.noise(P, 0.5, seed + 1)
    c = p.colour[mask] * (0.80 + 0.36 * fine)[:, None] * (0.90 + 0.20 * slow)[:, None]
    p.colour[mask] = 1.0 - (1.0 - c) * (1.0 - 0.10 * jp.smooth(0.62, 0.80, fine)[:, None] * np.array([0.95, 0.92, 1.0]))


def turned(p, mask, fr, cx=0.0, cy=0.0, amount=0.12, cell=0.018, seed=8):
    """Turning marks: fine rings about an axis (the frame's normal through cx, cy)."""
    x, y, d = p.plane(fr)
    q = np.stack([np.hypot(x[mask] - cx, y[mask] - cy), d[mask] * 1.0, np.zeros(int(mask.sum()))], axis=1)
    n = jp.noise(q, cell, seed) - 0.5
    p.colour[mask] = np.clip(p.colour[mask] * (1.0 + 2.0 * amount * n)[:, None], 0.0, 1.0)


def brushed(p, mask, axis=2, amount=0.10, seed=9):
    """Brushing: fine streaks running along `axis`."""
    stretch = np.ones(3)
    stretch[axis] = 0.06
    n = jp.noise(p.P[mask] * stretch, 0.03, seed) - 0.5
    p.colour[mask] = np.clip(p.colour[mask] * (1.0 + 2.0 * amount * n)[:, None], 0.0, 1.0)


def gloss(p, mask, direction, power=14.0, amount=0.5, colour=(1.0, 0.95, 0.85)):
    """A painted highlight on polished metal: brightest where the surface faces `direction`."""
    d = np.array(direction, dtype=np.float64)
    d /= np.linalg.norm(d)
    k = np.clip(p.N[mask] @ d, 0.0, 1.0) ** power
    p.colour[mask] = 1.0 - (1.0 - p.colour[mask]) * (1.0 - np.array(colour) * (amount * k)[:, None])


def patina(p, mask, colour=(0.38, 0.74, 0.62), amount=0.55, cell=0.11, seed=6):
    """Verdigris: only in hollows, and there only in patches."""
    hollow = jp.smooth(0.18, 0.55, 1.0 - p.ao[mask] ** 0.6)
    k = hollow * jp.smooth(0.30, 0.62, jp.noise(p.P[mask], cell, seed)) * amount
    p.colour[mask] = jp.mix(p.colour[mask], np.array(colour) * (0.55 + 0.45 * jp.luma(p.colour[mask]))[:, None], k)


def bounce(p, mask, colour=(1.0, 0.62, 0.34), amount=0.22):
    """Warm light thrown up from below onto whatever faces down."""
    p.add(mask, colour, amount * np.clip(-p.N[..., 2], 0.0, 1.0) ** 1.2)


def paint(p):
    art = lambda name: c10.art(N, name)                                                                        # noqa: E731
    body_wood = p.part("Base", "Top", "Plaque")
    other_wood = p.part("Knob_Cap", "Lens_Wood", "Grip_Wood", "Cap_Face")
    dark_wood = p.part("Knob", "Ferrule")
    hide = p.part("Leather")
    copper = p.part("Pipe", "Copper", "Lens_Copper", "Post", "Struts", "Bezel", "Cap_Rim", "Port_Ring", "Holder")
    steel = p.part("Straps", "Finder_Frame", "Lens_Steel", "Keys", "Grip_Steel", "Lever", "Rivets", "Eyepiece", "Button")
    dish, plate, face, bulb = p.part("Dish"), p.part("Plate"), p.part("Gauge_Face"), p.part("Bulb")
    glass = p.part("Lens_Glass", "Finder", "Porthole", "Eye_Glass")
    flat = glass | face | bulb | plate

    # what each thing is made of
    wood(p, body_wood, axis=1, seed=3)
    wood(p, p.part("Grip_Wood"), axis=2, seed=12)
    wood(p, p.part("Knob_Cap", "Cap_Face"), axis=1, seed=14, lines=7.0)
    wood(p, p.part("Lens_Wood"), axis=0, seed=16, lines=10.0, strength=0.8)
    wood(p, dark_wood, axis=2, seed=18, strength=0.6)
    leather(p, hide)
    grip_panel = p.part("Grip_Wood") & p.facing(FF.n, 0.9) & (np.abs(p.P[..., 0]) < 0.14) & (np.abs(p.P[..., 2] - 0.50) < 0.26)   # a leatherette panel let into the grip
    p.colour[grip_panel] = np.array((0.105, 0.10, 0.11))
    leather(p, grip_panel, seed=21)
    p.vary(copper, 0.12, 0.16, seed=9, warm=0.10)
    p.vary(steel, 0.10, 0.22, seed=5, warm=0.10)
    brushed(p, p.part("Straps"), axis=1, amount=0.10)
    brushed(p, p.part("Grip_Steel", "Keys", "Finder_Frame", "Lever"), axis=2, amount=0.09)
    turned(p, p.part("Lens_Steel"), FX, LY, LZ, 0.14)
    x, y, depth = p.plane(DF)
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    rim = dish & (r > DISH_R - 0.055) & (depth > 0.14)                                                         # the rolled rim
    bowl = dish & ~rim & ((p.N @ np.array(_DN)) > 0.05)                                                        # the inside; it is painted after the shading
    back = dish & ~rim & ~bowl
    turned(p, back, DF, 0.0, 0.0, 0.10, cell=0.024)
    p.vary(back, 0.10, 0.22, seed=31, warm=0.08)
    p.tint(rim, (0.50, 0.51, 0.58), 1.0)

    # then light and shadow
    shaded = ~flat & ~bowl
    p.occlude(0.80, tint=(0.26, 0.20, 0.26), mask=shaded)
    p.occlude(0.45, tint=(0.44, 0.30, 0.18), gamma=0.55, mask=steel | rim)                                     # grime gathers in steel's hollows
    patina(p, copper)
    p.light(amount=0.20, mask=shaded)
    p.light(amount=0.30, sky=0.0, mask=copper)                                                                 # metal turns darker away from the light than wood does
    p.light(amount=0.16, sky=0.0, mask=steel)
    bounce(p, shaded, amount=0.14)
    key, low = (0.35, -0.45, 0.82), (0.55, -0.83, 0.10)                                                        # polished copper: light from above, and along upright runs from the side
    for direction, power, amount, colour in ((key, 4.0, 0.40, (1.0, 0.74, 0.46)), (low, 4.0, 0.36, (1.0, 0.74, 0.46)),
                                             (key, 28.0, 0.75, (1.0, 0.95, 0.82)), (low, 28.0, 0.65, (1.0, 0.95, 0.82)), ((-0.5, 0.6, 0.62), 14.0, 0.22, (1.0, 0.86, 0.66))):
        gloss(p, copper, direction, power, amount, colour)
    gloss(p, steel, key, 12.0, 0.16, (1.0, 1.0, 1.0))
    gloss(p, hide, key, 3.0, 0.05, (0.9, 0.9, 1.0))
    gloss(p, body_wood | other_wood, key, 6.0, 0.10, (1.0, 0.85, 0.6))                                         # the wood is varnished
    for direction, power, amount in (((-0.75, -0.25, 0.60), 2.0, 0.50), ((-0.75, -0.25, 0.60), 12.0, 0.40), ((-0.6, 0.6, 0.5), 3.0, 0.28)):
        gloss(p, back, direction, power, amount, (0.96, 0.97, 1.0))                                            # the dish's back: brushed steel with light on it
    p.edges(0.020, 0.34, mask=steel, wear=0.5, cell=0.16)
    p.edges(0.030, 0.40, mask=back | rim, wear=0.6, cell=0.2)                                                  # worn, bright edges on steel
    p.edges(0.022, 0.50, mask=copper, colour=(1.0, 0.90, 0.72))
    p.edges(0.030, 0.30, mask=body_wood | other_wood | dark_wood, colour=(1.0, 0.82, 0.60), wear=0.6, cell=0.2)
    p.edges(0.026, 0.14, mask=hide)

    # the inside of the dish: bright spun steel, a strong soft reflection across it, its lower half deeper, a little scuffing
    p.colour[bowl] = np.array((0.58, 0.60, 0.68)) + np.array((0.22, 0.22, 0.19)) * jp.smooth(0.08, 0.72, r[bowl])[:, None]
    turned(p, bowl, DF, 0.0, 0.0, 0.05, cell=0.024)
    a = math.radians(122.0)
    across = x * math.cos(a) + y * math.sin(a)                                                                 # runs from lower right to upper left of the bowl
    p.tint(bowl, (0.52, 0.54, 0.66), jp.smooth(0.10, -0.62, across))
    p.add(bowl, (1.0, 1.0, 0.98), 0.90 * np.exp(-((across - 0.26) / 0.20) ** 2))
    p.add(bowl, (1.0, 1.0, 1.0), 0.50 * np.exp(-((across + 0.34) / 0.045) ** 2) * jp.smooth(0.15, 0.4, r))     # a thin second light low down
    fan = np.abs(np.cos(ang - a)) ** 8                                                                         # spun metal's bow-tie of light
    p.add(bowl, (1.0, 0.99, 0.96), 0.30 * fan * jp.smooth(0.10, 0.45, r))
    patch = jp.smooth(0.52, 0.74, jp.noise(p.P[bowl], 0.24, 40))                                               # controlled scuffing: a few dulled patches,
    arcs = jp.smooth(0.70, 0.80, jp.noise(np.stack([r[bowl], ang[bowl] * 0.10, np.zeros(int(bowl.sum()))], axis=1), 0.012, 41))   # fine wipe marks round the bowl in them
    c = p.colour[bowl] * (1.0 - 0.10 * patch)[:, None]
    p.colour[bowl] = 1.0 - (1.0 - c) * (1.0 - 0.28 * (arcs * patch)[:, None])
    p.occlude(0.40, tint=(0.36, 0.34, 0.46), mask=bowl)
    band = bowl & (np.abs(y + 0.02) < 0.045)                                                                   # the strap across the bowl, and its pins
    p.tint(band, (0.42, 0.42, 0.48), 1.0)
    p.add(bowl & (np.abs(y - 0.035) < 0.012), (1.0, 1.0, 1.0), 0.45)
    for sx in (-1, 1):
        pin = bowl & (np.hypot(x - sx * 0.60, y + 0.02) < 0.035)
        p.colour[pin] = np.array((0.86, 0.84, 0.80))

    # glass, the gauge, the plate, the lit bulb
    p.colour[glass | bulb | face] = p.base[glass | bulb | face]
    p.decal(p.part("Lens_Glass"), FX, LY, LZ, GLASS * 2, GLASS * 2, art("lens"))
    fx, fz, fw, fh = FINDER
    p.decal(p.part("Finder"), FX, fx, fz, fw, fh, art("finder"))
    p.decal(p.part("Porthole"), FX, PORT[0], PORT[1], PORT[2] * 2, PORT[2] * 2, art("porthole"))
    p.decal(p.part("Eye_Glass"), FK, EYE[0], EYE[1], EYE[2] * 2, EYE[2] * 2, art("porthole"))
    p.decal(face, FK, GAUGE[0], GAUGE[1], GAUGE[2] * 2, GAUGE[2] * 2, art("gauge"))
    p.occlude(0.5, tint=(0.40, 0.28, 0.20), mask=face)
    px, pz, pw, ph = PLATE
    p.decal(plate & p.facing(FK.n, 0.9), FK, px, pz, pw, ph, art("plate"))
    p.occlude(0.5, tint=(0.36, 0.24, 0.20), mask=plate)
    p.decal(bulb, DF, 0.0, 0.0, 0.27, 0.27, art("bulb"))
    p.spill(bulb, (1.0, 0.70, 0.28), radius=0.24, amount=0.75, onto=dish | p.part("Holder"))
