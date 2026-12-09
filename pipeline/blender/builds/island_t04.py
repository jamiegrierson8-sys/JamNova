"""Island tier 4 (C77): the island of the Scandinavian kitchen.

A white block of drawers and doors under a pale oak top that runs on past its back as a breakfast
bar, carried there by two thin black legs with a foot rail between them. The back and both ends
of the block are clad in upright oak slats over a dark board: the one rich surface in a quiet
kitchen, and what the island is remembered by. In the middle of the front an open oak niche holds
cookbooks and a stoneware casserole; on the top stands a bowl of lemons, the only strong colour.

What matters, in order: the oak top on the white block with its slatted back (what it is, from any
side), the two clear work places either side of the lemons, the niche and the bar.

The origin is the middle of its footprint on the floor: 7.9 x 3.5, top at 3.20. Finished all
round; the drawers and doors face -Y, the bar overhangs to +Y.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, lathe, rect

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-04-v1", "ISLAND04", 3.6
WHITE, OAK, BLK, STONE, LEMON, SAGE, BLUE, CLAY, SHADE = (H.X[i] for i in range(9))
TOP, UNDER, HX, HY = 3.20, 3.02, 3.95, 1.75                      # the top's height, the block's top, half the top's size
BX, Y0, Y1 = 3.60, -1.50, 0.70                                   # the block: half its length, its front and its back
FRONT = Y0 - 0.07                                                # the fronts' face
F0, F1 = 0.44, 2.94
S = 3.5 / 10                                                     # one stave of the top
NICHE, NSHELF = 0.75, 1.62                                       # half the niche's width; the top of its shelf
PITCH, SLAT = 0.24, 0.13
BOWL = (0.0, 0.42)
LEG = (3.78, 1.56)
ATTACH = {"Work1": dict(at=(-2.40, 0.0, TOP), yaw=0.0, note="the work place left of the bowl; 3.0 x 3.2 clear"),
          "Work2": dict(at=(2.40, 0.0, TOP), yaw=0.0, note="the work place right of the bowl; 3.0 x 3.2 clear"),
          "Shelf": dict(at=(0.0, -0.80, NSHELF), yaw=0.0, note="the shelf in the open niche; 1.4 wide, 1.4 deep, 1.2 clear")}
WEIGHTS = {"Top": 1.25, "TopUnder": 0.4, "Block": 0.6, "Door": 1.25, "Slat": 0.8, "Backing": 0.25, "Plinth": 0.25, "Lemon": 1.0, "Bowl": 1.0, "Leg": 0.6}
INFO = dict(tier=4, name="Slatted oak island", category="island", slot="8.0 x 3.6; top at 3.20",
            notes="7.9 x 3.5, finished all round: drawers, doors and an open niche to -Y (they do not open), a breakfast bar 0.95 deep to +Y on two legs.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.15, -0.6, 1.3)), ("back", (0.6, 1.0, 0.25)), ("back low", (-0.7, 1.0, 0.08)), ("end", (1.0, -0.12, 0.3))]


def bar(x0, x1, y, z, t=0.045):
    """A thin square bar handle, level, standing off a front at depth y on two posts."""
    return [box(x0, x1, y - 0.17, y - 0.17 + t, z - t / 2, z + t / 2, e=0.0)] + \
           [box(px - 0.02, px + 0.02, y - 0.135, y + 0.01, z - 0.011, z + 0.011, e=0.0) for px in (x0 + 0.16, x1 - 0.16)]


def vbar(z0, z1, y, x, t=0.045):
    """The same, upright."""
    return [box(x - t / 2, x + t / 2, y - 0.17, y - 0.17 + t, z0, z1, e=0.0)] + \
           [box(x - 0.011, x + 0.011, y - 0.135, y + 0.01, pz - 0.02, pz + 0.02, e=0.0) for pz in (z0 + 0.14, z1 - 0.14)]


def make():
    c = H.Asset(MOD)
    add = c.add
    white, oak, black = c.t(WHITE, 0.55, 0.95), c.t(OAK, 0.45, 0.92), c.t(BLK, 0.30, 0.75)
    stone, shade = c.t(STONE, 0.50, 0.95), c.t(SHADE, 0.35, 0.80)

    # the top: full oak staves, a square edge barely eased; its underside is a part of its own, with little texture
    add("Top", oak, chamfer(box(-HX, HX, -HY, HY, 3.05, TOP, e=0.0), width=0.022))
    add("TopUnder", oak, box(-HX + 0.012, HX - 0.012, -HY + 0.012, HY - 0.012, UNDER - 0.01, 3.06, e=0.0))
    # the block on its recessed plinth; an open niche in the middle of the front
    add("Plinth", black, box(-BX + 0.10, BX - 0.10, Y0 + 0.14, Y1 - 0.10, 0.0, 0.37, e=0.0))
    block = c.body("Block", box(-BX, BX, Y0, Y1, 0.34, UNDER, e=0.0), white, floor=oak)
    block.pocket(FA, -Y0, rect(0, (F0 + F1) / 2, 2 * NICHE, F1 - F0), depth=1.60)
    add("NicheShelf", oak, box(-NICHE - 0.012, NICHE + 0.012, Y0 + 0.03, Y0 + 1.612, NSHELF - 0.06, NSHELF, e=0.0))
    # the fronts: a bank of three drawers at each end, a door either side of the niche
    for sx in (-1, 1):
        a, b = sorted((sx * 2.02, sx * 3.57))
        for z0, z1 in ((2.32, F1), (1.38, 2.27), (F0, 1.33)):
            add("Door", white, chamfer(box(a, b, FRONT, Y0 + 0.03, z0, z1, e=0.0), width=0.02))
            add("Handle", black, *bar((a + b) / 2 - 0.50, (a + b) / 2 + 0.50, FRONT, z1 - 0.17))
        a, b = sorted((sx * 0.81, sx * 1.96))
        add("Door", white, chamfer(box(a, b, FRONT, Y0 + 0.03, F0, F1, e=0.0), width=0.02))
        add("Handle", black, *vbar(F1 - 1.10, F1 - 0.16, FRONT, sx * 1.02))
    # in the niche: three cookbooks lying flat and a stoneware casserole below; the shelf is left free
    z = F0 - 0.01
    for i, (w, d, h, cell, dx) in enumerate(((1.02, 0.80, 0.15, BLUE, 0.02), (0.92, 0.74, 0.13, CLAY, -0.01), (0.82, 0.68, 0.12, SAGE, 0.0))):
        add(f"Book{i + 1}", c.t(cell, 0.40, 0.90), box(-0.20 + dx - w / 2, -0.20 + dx + w / 2, Y0 + 0.12 + 0.03 * i, Y0 + 0.12 + 0.03 * i + d, z, z + h, e=0.0))
        z += h - 0.01
    px, py, z = 0.38, Y0 + 1.10, F0 - 0.01
    add("Casserole", stone, lathe(UP, px, py, [(0.0, z), (0.26, z), (0.30, z + 0.05), (0.30, z + 0.30), (0.33, z + 0.32), (0.33, z + 0.35), (0.0, z + 0.35)], sides=16))
    add("CasseroleLid", stone, lathe(UP, px, py, [(0.31, z + 0.34), (0.31, z + 0.37), (0.20, z + 0.43), (0.0, z + 0.45)], sides=16))
    add("CasseroleKnob", oak, lathe(UP, px, py, [(0.04, z + 0.44), (0.065, z + 0.50), (0.0, z + 0.52)], sides=10))

    # the cladding: upright oak slats over a dark board, on the back and on both ends
    add("Backing", shade, box(-BX - 0.045, BX + 0.045, Y1 - 0.01, Y1 + 0.045, 0.352, UNDER, e=0.0))
    n = int(2 * BX / PITCH)
    for i in range(n):
        x = -BX + PITCH / 2 + i * PITCH
        add("Slat", oak, box(x - SLAT / 2, x + SLAT / 2, Y1 + 0.035, Y1 + 0.10, 0.372, UNDER + 0.01, e=0.0))
    for sx in (-1, 1):
        a, b = sorted((sx * (BX - 0.01), sx * (BX + 0.045)))
        add("Backing", shade, box(a, b, Y0 + 0.02, Y1 - 0.02, 0.352, UNDER, e=0.0))
        m = int((Y1 - Y0 - 0.04) / PITCH)
        for i in range(m):
            y = Y0 + 0.02 + PITCH / 2 + i * PITCH
            a, b = sorted((sx * (BX + 0.035), sx * (BX + 0.10)))
            add("Slat", oak, box(a, b, y - SLAT / 2, y + SLAT / 2, 0.372, UNDER + 0.01, e=0.0))

    # the bar's legs and the foot rail between them
    lx, ly = LEG
    for sx in (-1, 1):
        add("Leg", black, box(sx * lx - 0.055, sx * lx + 0.055, ly - 0.055, ly + 0.055, 0.0, UNDER, e=0.0))
    add("Leg", black, box(-lx, lx, ly - 0.035, ly + 0.035, 0.74, 0.81, e=0.0))

    # on the top: a stoneware bowl of lemons
    bx, by = BOWL
    z = TOP - 0.01
    add("Bowl", stone, lathe(UP, bx, by, [(0.0, z), (0.30, z), (0.56, z + 0.20), (0.60, z + 0.26), (0.55, z + 0.26), (0.28, z + 0.07), (0.0, z + 0.06)], sides=18))
    for i, (dx, dy, dz, turn) in enumerate(((-0.24, -0.10, 0.10, 20), (0.16, -0.20, 0.10, 100), (0.22, 0.16, 0.11, 60), (-0.14, 0.22, 0.11, 150), (0.0, 0.0, 0.26, 80))):
        a = math.radians(turn)
        fr = H.Frame((bx + dx, by + dy, z + dz + 0.11), (math.cos(a), math.sin(a), 0.22))
        add("Lemon", c.t(LEMON, 0.45, 0.95), lathe(fr, 0, 0, [(0.0, -0.20), (0.04, -0.17), (0.115, -0.09), (0.135, 0.0), (0.115, 0.09), (0.04, 0.17), (0.0, 0.20)], sides=9))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up = p.facing((0, 0, 1), 0.7)

    # pale oak: the top in full staves along its length; the slats upright; the niche lined
    top = H.part(p, "Top", "TopUnder")
    H.wood(p, top, axis=0, seed=2, lines=3.0, strength=0.22)
    for k in range(-4, 5):
        jp.seam(p, top & up, y, k * S, width=0.007, depth=0.16)
    slats = H.part(p, "Slat")
    H.wood(p, slats, axis=2, seed=4, lines=3.0, strength=0.20)
    if slats.any():                                                      # each slat a shade of its own
        k = np.where(np.abs(y[slats] - Y1) < 0.2, np.floor((x[slats] + BX) / PITCH), 40 + np.floor((y[slats] - Y0) / PITCH) + 20 * (x[slats] > 0))
        tone = 0.95 + 0.09 * ((np.sin(k * 12.9898) * 43758.5453) % 1.0)
        p.colour[slats] = np.clip(p.colour[slats] * tone[:, None], 0, 1)
    niche = H.part(p, "Block") & (np.abs(x) < NICHE + 0.01) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > Y0 + 0.02) & (y < Y0 + 1.62)
    H.wood(p, niche, axis=1, seed=8, lines=3.0, strength=0.20)
    H.wood(p, H.part(p, "NicheShelf"), axis=0, seed=6, lines=3.0, strength=0.20)
    # matt white
    p.vary(H.part(p, "Door") | (H.part(p, "Block") & ~niche), 0.012, 1.2, seed=3)
    # stoneware with a few specks; books with pale page edges
    st = H.part(p, "Bowl", "Casserole", "CasseroleLid")
    if st.any():
        P = p.P[st]
        n = jp.noise(P, 0.045, 12)
        col = p.colour[st] * (0.97 + 0.05 * jp.noise(P, 0.4, 3))[:, None]
        col[n > 0.83] = col[n > 0.83] * 0.74
        p.colour[st] = np.clip(col, 0, 1)
    books = H.part(p, "Book1", "Book2", "Book3")
    p.fill(books & (p.facing((1, 0, 0), 0.7) | p.facing((0, 1, 0), 0.7) | p.facing((-1, 0, 0), 0.7)), (0.93, 0.91, 0.84))
    # lemons: a paler cheek, a green-brown point
    lem = H.part(p, "Lemon")
    p.vary(lem, 0.05, 0.2, seed=5)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.08)
    p.edges(0.016, 0.30, mask=H.part(p, "Handle", "Leg"))
