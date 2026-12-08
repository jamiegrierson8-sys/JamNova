"""Tier 2, the student desk (after the second desk of the earlier collection).

A flat-pack desk somebody is proud of: what matters, in order, is the mint pedestal of three drawers
with coral knobs under a pale birch top; the pinboard with the lamp clipped to it and the riser of
books, cactus and a slim white monitor along the back, which give it a skyline of its own; then the
white trestle with its little shelf, the foot rail the old desk had, and the small tidy things: an
open notebook under the lamp, a pot of pencils, a white keyboard with a few coloured keys.

Nothing leaves as Neon. The computer and the small things on the desk are the equipment (`G_...`);
the desk, its riser, the pinboard and the lamp are the furniture.
"""
import numpy as np

import desk_tiers_v3 as D
import desk_v3_parts as P
import pc_v3_parts as PP
from desk_tiers_v3 import TOP, UP, box, ccw, chamfer, cutrect, kit, lathe, prism, rect, rrect, v1

N = 2
MINT, CORAL, CORK, GLOW, GREEN, YELLOW, BLUE, PAPER, BIRCH = (D.X[i] for i in range(9))
W, DEP, THICK = 7.2, 3.1, 0.16                                   # the top
Z0 = TOP - THICK
PED = (1.72, 3.36, -1.36, 1.26, 0.22)                            # the pedestal: x0, x1, y0, y1 and its underside
TX, SPREAD = -2.78, 0.56                                         # the trestle: its middle, and how far its feet stand out
BOARD = (-3.42, -1.86, TOP + 2.05)                               # the pinboard: x0, x1 and its top
RISER = (-1.62, 3.38, 0.50, 1.46, TOP + 0.60)                    # the riser: x0, x1, y0, y1 and its top
LAMP_X = -2.20
WEIGHTS = {"G_Screen": 1.7, "G_Keys": 1.6, "G_Page": 1.4, "Cork": 1.5, "Top": 1.0, "Drawer": 1.1, "Trestle": 0.7, "Castor": 0.5, "Rail": 0.5,
           "RiserLeg": 0.6, "G_Books": 0.8, "G_Phones": 0.8}


def desk():
    c = D.Desk(N, 5.8)
    add = c.add
    birch, white = c.t(BIRCH, 0.20, 0.76), c.t(D.WHITE, 0.42, 0.95)
    mint, mint_l, coral = c.t(MINT, 0.10, 0.55), c.t(MINT, 0.46, 0.96), c.t(CORAL, 0.35, 0.90)
    steel = c.t(D.STEEL, 0.40, 0.90)

    # the top: pale birch, round at the corners
    add("Top", birch, chamfer(prism(UP, rrect(0, 0, W, DEP, 0.24, steps=3), Z0, TOP), width=0.03))

    # the pedestal: three drawers, coral knobs, castors
    px0, px1, py0, py1, pz0 = PED
    ped = c.body("Ped", box(px0, px1, py0, py1, pz0, Z0 + 0.01, e=0.03), mint)
    cx, fw = (px0 + px1) / 2, px1 - px0 - 0.18
    for a, b in ((0.31, 1.25), (1.33, 2.00), (2.08, 2.71)):
        ped.seat("Drawer", D.FA, -py0, cutrect(cx, (a + b) / 2, fw, b - a, 0.035), mint_l, depth=0.03, proud=0.035)
        add("Knob", coral, lathe(D.FA, cx, (a + b) / 2, [(0.055, -py0 + 0.02), (0.055, -py0 + 0.09), (0.105, -py0 + 0.115), (0.105, -py0 + 0.155), (0.0, -py0 + 0.155)], sides=10))
    for x in (px0 + 0.22, px1 - 0.22):
        for y in (py0 + 0.24, py1 - 0.24):
            add("Castor", c.t(D.RUBBER, 0.5, 1.0), lathe(D.Frame((x - 0.05, y, 0.115), (1, 0, 0)), 0, 0, [(0.0, 0.0), (0.115, 0.0), (0.115, 0.10), (0.0, 0.10)], sides=10))
            add("Castor", steel, box(x - 0.085, x + 0.085, y - 0.07, y + 0.07, 0.15, pz0 + 0.012, e=0.0))

    # the trestle: two white A frames under a beam, a birch shelf across them, and the foot rail to the pedestal
    zt = Z0 - 0.12
    half = lambda z: SPREAD - (SPREAD - 0.10) * z / zt                                   # noqa: E731  a leg's middle at height z
    for y in (-1.10, 1.10):
        d0, d1 = -y - 0.09, -y + 0.09
        for s in (-1, 1):
            add("Trestle", white, chamfer(prism(D.FA, ccw([(TX + s * SPREAD - 0.09, 0.0), (TX + s * SPREAD + 0.09, 0.0), (TX + s * 0.10 + 0.09, zt), (TX + s * 0.10 - 0.09, zt)]), d0, d1), width=0.015))
        add("Trestle", white, prism(D.FA, rect(TX, 0.78, 2 * half(0.78), 0.14), d0 + 0.02, d1 - 0.02))
    add("Trestle", white, box(TX - 0.24, TX + 0.24, -1.26, 1.26, zt - 0.03, Z0 + 0.01, e=0.02))
    add("Shelf", birch, box(TX - half(0.88) - 0.02, TX + half(0.88) + 0.02, -1.14, 1.14, 0.842, 0.92, e=0.0))
    add("Rail", white, v1.rod((TX + 0.30, 1.10, 0.78), (px0 + 0.03, 1.10, 0.78), 0.05, sides=8))
    add("G_Books", c.t(BLUE, 0.3, 0.9), box(TX - 0.26, TX + 0.24, -0.70, 0.10, 0.912, 1.03, e=0.012))            # two books on the shelf
    add("G_Books", c.t(YELLOW, 0.3, 0.9), box(TX - 0.22, TX + 0.22, -0.62, 0.02, 1.022, 1.12, e=0.012))

    # the pinboard along the back, and the lamp clipped to its top
    bx0, bx1, bz1 = BOARD
    bcx, bw, bh = (bx0 + bx1) / 2, bx1 - bx0 - 0.20, bz1 - TOP - 0.22
    add("Board", white, box(bx0, bx1, 1.38, 1.50, TOP - 0.012, bz1, e=0.025))
    add("Cork", kit.flat(CORK, 0.6), prism(D.FA, rect(bcx, (TOP + bz1) / 2, bw, bh), -1.39, -1.362))
    c.picture("colour", "Cork", D.FA, bcx, (TOP + bz1) / 2, bw, bh, "board", depth=-1.362, tol=0.01, cos=0.9)
    add("Lamp", white, box(LAMP_X - 0.13, LAMP_X + 0.13, 1.31, 1.57, bz1 - 0.17, bz1 + 0.05, e=0.02))
    PP.tube(c, "Lamp", white, [(LAMP_X, 1.44, bz1 + 0.03), (LAMP_X, 1.44, bz1 + 0.52), (LAMP_X, 0.62, bz1 + 0.74), (LAMP_X, 0.20, bz1 + 0.40)], 0.038, radius=0.30, sides=6)
    hz = bz1 + 0.34
    add("Lamp", white, chamfer(prism(UP, rrect(LAMP_X, 0.20, 1.16, 0.34, 0.08, steps=2), hz, hz + 0.10), width=0.02))
    add("Lit_Lamp", kit.flat(GLOW, 0.95), prism(UP, rrect(LAMP_X, 0.20, 1.02, 0.20, 0.05, steps=2), hz - 0.018, hz + 0.01))

    # the riser along the back: a birch shelf on white ends
    rx0, rx1, ry0, ry1, rz = RISER
    add("Riser", birch, box(rx0, rx1, ry0, ry1, rz - 0.10, rz, e=0.03))
    for x in (rx0 + 0.03, 0.96, rx1 - 0.15):
        add("RiserLeg", white, box(x, x + 0.12, ry0 + 0.06, ry1 - 0.04, TOP - 0.012, rz - 0.09, e=0.0))

    # the monitor: slim, white-backed, on the riser
    m = P.monitor(c, 0.42, 0.86, rz - 0.008, 2.92, 1.74, "screen", lift=0.42, t=0.10, bezel=0.05, shell=white, trim=c.t(D.BLACK, 0.5, 0.9), metal=c.t(D.ALU, 0.35, 0.90), led=False)
    # (its own lamp: the shared one stands 0.006 off the bezel, which the inspection counts as one plane)
    add("G_Lit_Led", kit.flat(MINT, 0.95), prism(m["fr"], rect(2.92 / 2 - 0.14, 0.42 + 0.025, 0.05, 0.022), 0.02, 0.042))

    # on the riser: books held by a bookend, and a cactus in a coral pot
    x = rx0 + 0.15
    for wide, high, deep, far, cell in ((0.15, 0.86, 0.72, 1.32, CORAL), (0.12, 0.74, 0.78, 1.30, MINT), (0.17, 0.92, 0.70, 1.33, BLUE), (0.13, 0.80, 0.76, 1.31, YELLOW), (0.14, 0.70, 0.74, 1.29, CORK)):
        add("G_Books", c.t(cell, 0.25, 0.9), box(x, x + wide, deep, far, rz - 0.008, rz + high, e=0.0))
        x += wide - 0.004                                             # each a hair into the next: no face lies on another
    add("G_Books", c.t(MINT, 0.25, 0.9), chamfer(prism(D.FA, ccw([(x + 0.02, rz - 0.008), (x + 0.16, rz - 0.008), (x + 0.36, rz + 0.74), (x + 0.22, rz + 0.78)]), -1.275, -0.75), width=0.012))   # one leans
    add("G_Bookend", steel, box(rx0 + 0.07, rx0 + 0.16, 0.80, 1.24, rz - 0.008, rz + 0.62, e=0.0), box(rx0 + 0.07, rx0 + 0.50, 0.80, 1.24, rz - 0.008, rz + 0.012, e=0.0))
    kx, ky = 2.78, 0.98
    add("G_Pot", coral, lathe(UP, kx, ky, [(0.17, rz - 0.008), (0.23, rz + 0.30), (0.25, rz + 0.30), (0.25, rz + 0.36), (0.19, rz + 0.36), (0.19, rz + 0.33), (0.0, rz + 0.33)], sides=12))
    green = c.t(GREEN, 0.25, 0.95)
    add("G_Cactus", green, lathe(UP, kx, ky, [(0.15, rz + 0.32), (0.17, rz + 0.66), (0.15, rz + 0.86), (0.09, rz + 0.96), (0.0, rz + 0.99)], sides=10))
    add("G_Cactus", green, lathe(UP, kx + 0.20, ky, [(0.075, rz + 0.50), (0.085, rz + 0.66), (0.05, rz + 0.75), (0.0, rz + 0.77)], sides=8),
        v1.rod((kx + 0.10, ky, rz + 0.52), (kx + 0.21, ky, rz + 0.52), 0.06, sides=8))
    add("G_Flower", coral, lathe(UP, kx, ky, [(0.03, rz + 0.96), (0.085, rz + 1.02), (0.05, rz + 1.07), (0.0, rz + 1.07)], sides=8))
    # headphones on a little stand, between the monitor and the cactus
    hx, hy = 2.22, 1.02
    add("G_PhoneStand", white, lathe(UP, hx, hy, [(0.20, rz - 0.008), (0.20, rz + 0.04), (0.045, rz + 0.07), (0.045, rz + 0.80), (0.0, rz + 0.80)], sides=10))
    PP.tube(c, "G_Phones", coral, [(hx - 0.25, hy, rz + 0.36), (hx - 0.25, hy, rz + 0.84), (hx + 0.25, hy, rz + 0.84), (hx + 0.25, hy, rz + 0.36)], 0.04, radius=0.22, sides=6)
    for s_ in (-1, 1):
        add("G_Phones", white, lathe(D.Frame((hx + s_ * 0.18, hy, rz + 0.34), (s_, 0, 0)), 0, 0, [(0.0, 0.0), (0.13, 0.0), (0.16, 0.05), (0.16, 0.13), (0.11, 0.16), (0.0, 0.16)], sides=10))
    # under the riser: two books lying flat, and a pencil case
    add("G_Books", c.t(CORAL, 0.25, 0.9), box(2.18, 3.02, 0.62, 1.24, TOP - 0.008, TOP + 0.13, e=0.015))
    add("G_Books", c.t(PAPER, 0.25, 0.9), box(2.24, 2.96, 0.66, 1.20, TOP + 0.12, TOP + 0.22, e=0.015))
    add("G_Case", mint_l, chamfer(prism(UP, rrect(-0.62, 0.92, 1.10, 0.40, 0.12, steps=2), TOP - 0.008, TOP + 0.24), width=0.04))

    # keyboard, mouse and mat
    P.keyboard(c, 0.36, -0.80, TOP, w=2.78, d=1.00, layout="75", case=white, caps=kit.flat(D.WHITE, 0.80), front=0.09, back=0.22, key=0.075)
    P.mat(c, 2.64, -0.72, TOP, 1.56, 1.30, pic="mat", paint=c.t(MINT, 0.50, 0.95), r=0.14, yaw=3)
    P.mouse(c, 2.60, -0.74, TOP + 0.026, yaw=-5, body=white, wheel=kit.flat(CORAL, 0.6))

    # under the lamp: an open notebook and a pencil, a pot of pencils
    ft = P.top(-2.36, -0.50, TOP - 0.008, 10)
    add("G_Note", coral, chamfer(prism(ft, rrect(0, 0, 1.34, 0.94, 0.05, steps=2), 0.0, 0.055), width=0.012))
    add("G_Page", kit.flat(PAPER, 0.9), prism(ft, rect(0, 0, 1.24, 0.84), 0.04, 0.085))
    c.picture("colour", "G_Page", ft, 0, 0, 1.24, 0.84, "page", depth=0.085, tol=0.01, cos=0.9)
    add("G_Pencil", kit.flat(YELLOW, 0.7), v1.rod(tuple(ft.p(0.80, -0.36, 0.034)), tuple(ft.p(0.98, 0.42, 0.034)), 0.03, sides=6))
    ux, uy = -3.06, 0.86
    add("G_Cup", coral, lathe(UP, ux, uy, [(0.18, TOP - 0.008), (0.20, TOP + 0.44), (0.17, TOP + 0.44), (0.16, TOP + 0.10), (0.0, TOP + 0.10)], sides=12))
    for dx, dy, lx, ly, cell in ((-0.05, 0.03, -0.10, 0.04, YELLOW), (0.06, -0.04, 0.11, -0.03, MINT), (0.0, 0.07, 0.03, 0.11, BLUE), (-0.04, -0.06, -0.06, -0.10, PAPER)):
        add("G_Pencil", kit.flat(cell, 0.7), v1.rod((ux + dx, uy + dy, TOP + 0.14), (ux + dx + lx, uy + dy + ly, TOP + 0.80), 0.028, sides=6))
    return c.done()


def paint(p, c):
    jp = D.jp
    top = p.part("Top")
    birch = top | D.part(p, "Riser", "Shelf")
    mint = D.part(p, "Ped", "Drawer")
    white = D.part(p, "Trestle", "Rail", "Board", "Lamp", "RiserLeg", "G_Kb", "G_Mouse", "G_Mon")

    # what things are made of
    D.wood(p, birch, axis=0, seed=4, lines=2.0, strength=0.34)
    side = top & (np.abs(p.N[..., 2]) < 0.4)                                             # the top is plywood: its edge shows the layers
    jp.ribs(p, side, axis=2, pitch=0.054, colour=(0.60, 0.48, 0.36), amount=0.55)
    p.vary(mint, 0.03, 0.9, seed=5)
    p.vary(white, 0.02, 1.1, seed=2)
    if D.has(p, "G_Cactus"):
        cactus = p.part("G_Cactus")
        a = np.arctan2(p.P[..., 1] - 0.98, p.P[..., 0] - 2.78)
        p.tint(cactus, (0.55, 0.78, 0.50), 0.55 * (np.sin(a * 8) > 0.55))                # its ribs
    if D.has(p, "G_Books"):                                                              # books: pages show along their tops
        books = p.part("G_Books")
        p.fill(books & p.facing((0, 0, 1), 0.8) & (p.P[..., 2] > RISER[4] + 0.5), (0.96, 0.95, 0.92), 0.9)
        band = books & p.facing((0, -1, 0), 0.8) & (p.P[..., 2] > RISER[4] + 0.44) & (p.P[..., 2] < RISER[4] + 0.53)
        p.fill(band, (0.98, 0.97, 0.94), 0.75)                                           # and a label across each spine
    D.jobs(p, c, "colour")

    # light and shadow; wood, lacquer and plastic do not glint
    D.shade(p, occlusion=0.72, light=0.22, edge=0.08)
    p.edges(0.018, 0.16, mask=D.part(p, "Castor", "G_Stand", "G_Bookend"))

    # what is lit
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    rest = ~lit
    if D.has(p, "Lit_Lamp"):
        p.spill(p.part("Lit_Lamp"), (1.0, 0.90, 0.62), radius=1.6, amount=0.55, onto=rest & D.part(p, "Cork", "Board", "Lamp", "G_Cup", "G_Pencil"), points=500)
        # the pool it throws on the desk: the lamp stands too high for `spill` to draw one, so it is painted where it falls
        under = rest & D.part(p, "Top", "G_Note", "G_Page", "G_Pencil", "G_Cup") & (p.N[..., 2] > 0.5) & (p.P[..., 2] > TOP - 0.02)
        r2 = (p.P[..., 0] - (LAMP_X - 0.06)) ** 2 + (p.P[..., 1] + 0.16) ** 2
        p.add(under, (1.0, 0.86, 0.52), 0.42 * np.exp(-r2 / 0.95 ** 2))
    if D.has(p, "G_Screen"):
        p.spill(p.part("G_Screen"), (0.75, 0.92, 1.0), radius=1.0, amount=0.18, onto=rest & D.part(p, "G_Kb", "G_Keys", "Riser", "Top", "G_Stand"), points=500)
