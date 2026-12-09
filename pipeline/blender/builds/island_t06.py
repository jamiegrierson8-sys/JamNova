"""Island tier 6 (C77): the chef's pass.

The table where a restaurant kitchen hands its plates over, brought home: a long brushed-steel top
on square legs, a bank of three orange enamel drawers in its middle and open steel shelves either
side of it, stacked with white plates. Over it stands a steel goalpost carrying four orange heat
lamps, lit, their warm light pooling on the steel below, and between the lamps hang the order
tickets. A maple board is let into the left work place; a stack of plates and a brass bell wait
at the pass.

What matters, in order: the four lit lamps on their rail over a steel table (the silhouette and
the idea, from across the room), the orange drawers and lamps on steel (the kitchen it belongs to),
the two clear work places under the lamps.

The origin is the middle of its footprint on the floor: 7.93 x 3.5, top at 3.20, the rail's top at
5.95. Finished all round; the drawers face -Y, the pass (plates, bell, tickets) is towards +Y.
"""
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-06-v1", "ISLAND06", 5.95
METAL, ENAMEL, IRON, TILE, MAPLE, EMBER, BRASS = (H.X[i] for i in range(7))
TOP, UNDER, HX, HY = 3.20, 3.06, 3.86, 1.75                      # the top's height and underside, half its size
BX, BY = 1.25, 1.50                                              # the drawer block: half its width and depth
FRONT = -BY - 0.07                                               # the drawers' face
LOWER, UPPER = 0.80, 1.92                                        # the open shelves
LEG = (3.60, 1.50)
POST, RAILY, RAIL = 3.905, 0.45, 5.80                            # the goalpost: its posts' middle in x, its y, the rail's underside
LAMPS = (-2.40, -0.80, 0.80, 2.40)
RIM, APEX = 4.74, 5.17                                           # a shade's rim, the inside of its crown
BOARD = (-2.40, 0.0, 2.70, 2.40)                                 # the maple board
STACK, BELL = (-0.36, 1.05), (0.46, 1.28)
PLATES = [(-3.05, -0.85, 6), (-2.08, -0.85, 4), (-3.05, 0.85, 5), (-2.08, 0.85, 7)]      # on the upper left shelf
TICKETS = [(-1.84, 0.42), (-1.60, 0.56), (-1.36, 0.36), (-0.22, 0.50), (0.02, 0.38), (0.26, 0.58), (1.38, 0.40), (1.62, 0.52), (1.86, 0.44)]
POT, BOWLS = (2.02, -0.60), (3.02, -0.78)
ATTACH = {"Work1": dict(at=(-2.40, 0.0, TOP + 0.012), yaw=0.0, note="the left work place, on the maple board (2.7 x 2.4); 2.9 x 3.2 clear, 1.4 under the lamps"),
          "Work2": dict(at=(2.40, 0.0, TOP), yaw=0.0, note="the right work place, on steel; 2.9 x 3.2 clear, 1.4 under the lamps"),
          "Shelf": dict(at=(2.75, 0.0, UPPER), yaw=0.0, note="the upper right shelf's free end; 1.7 wide, 3.0 deep, 0.9 clear")}
WEIGHTS = {"Top": 1.3, "Board": 1.2, "Drawer": 1.4, "Shade": 1.1, "Lit_Lamp": 0.9, "Ticket": 1.3, "Block": 0.5, "Shelf": 0.45, "Skirt": 0.6, "Legs": 0.5, "Post": 0.6, "Rail": 0.6,
           "Plates": 0.6, "TopPlates": 1.0, "Bell": 1.0, "Plinth": 0.2, "Bin": 0.8, "BinLid": 0.8, "Pans": 0.6, "Pot": 0.7, "Bowls": 0.7, "Towels": 0.8}
INFO = dict(tier=6, name="Chef's pass with heat lamps", category="island", slot="8.0 x 3.6; top at 3.20; the lamp rail to 5.95",
            notes="7.93 x 3.5, finished all round: three enamel drawers to -Y (they do not open), open shelves either side, the pass to +Y. A goalpost at y = 0.45 carries four "
                  "heat lamps (painted lit; their rims at 4.74, the bulbs to 4.63) and the order tickets. Work1 is on a maple board 0.012 proud of the steel.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.15, -0.6, 1.3)), ("back", (0.6, 1.0, 0.25)), ("end", (1.0, -0.12, 0.3))]

LO, HI = np.array([0.33, 0.34, 0.36]), np.array([0.93, 0.94, 0.95])
PAPER, SIGNAL = np.array([0.96, 0.95, 0.90]), np.array([0.93, 0.40, 0.10])


def stack(x, y, z, r, n, step=0.07, sides=12):
    """n plates in a stack on z, radius r: a saw edge, one tooth a plate."""
    prof = [(0.0, z), (r * 0.60, z)]
    for i in range(n):
        prof += [(r, z + (i + 0.55) * step), (r * 0.80, z + (i + 1) * step)]
    prof[-1] = (r, z + n * step)                                 # the top plate's rim, then its well
    prof += [(r * 0.62, z + n * step - 0.03), (0.0, z + n * step - 0.03)]
    return lathe(UP, x, y, prof, sides=sides)


def make():
    c = H.Asset(MOD)
    add = c.add
    t = lambda cell, a, b: kit.tone(cell, 0.0, 3.4, a, b)       # tones over the table's own height
    steel, steel2, iron = t(METAL, 0.45, 0.95), t(METAL, 0.30, 0.80), t(IRON, 0.25, 0.75)
    orange, white, maple = t(ENAMEL, 0.45, 0.95), t(TILE, 0.55, 0.98), t(MAPLE, 0.50, 0.95)
    high = kit.flat(METAL, 0.72)

    # the top: a steel slab with its edge turned down all round; a maple board let into the left work place
    top = c.body("Top", chamfer(box(-HX, HX, -HY, HY, UNDER, TOP, e=0.0), width=0.022), steel, floor=steel2)
    bx, by, bw, bd = BOARD
    top.seat("Board", UP, TOP, kit.rrect(bx, by, bw, bd, 0.07, 2), maple, depth=0.06, proud=0.012)
    add("Skirt", steel, H.ring(UP, rect(0, 0, 2 * HX - 0.06, 2 * HY - 0.06), rect(0, 0, 2 * HX - 0.20, 2 * HY - 0.20), 2.88, UNDER + 0.01))
    lx, ly = LEG
    for sx in (-1, 1):
        for sy in (-1, 1):
            add("Legs", steel, box(sx * lx - 0.055, sx * lx + 0.055, sy * ly - 0.055, sy * ly + 0.055, 0.0, UNDER + 0.01, e=0.0))

    # the middle: a block of three enamel drawers on a recessed plinth, each with a steel bar across it
    add("Plinth", iron, box(-BX + 0.10, BX - 0.10, -BY + 0.12, BY - 0.12, 0.0, 0.41, e=0.0))
    add("Block", steel, box(-BX, BX, -BY, BY, 0.40, UNDER + 0.01, e=0.0))
    for z0, z1 in ((2.16, 2.96), (1.32, 2.11), (0.48, 1.27)):
        add("Drawer", orange, chamfer(box(-BX + 0.05, BX - 0.05, FRONT, -BY + 0.03, z0, z1, e=0.0), width=0.022))
        zb = z1 - 0.20
        add("Handle", steel, v1.rod((-0.98, FRONT - 0.11, zb), (0.98, FRONT - 0.11, zb), 0.038, sides=8))
        for sx in (-1, 1):
            add("Handle", steel, box(sx * 0.80 - 0.035, sx * 0.80 + 0.035, FRONT - 0.11, FRONT + 0.01, zb - 0.03, zb + 0.03, e=0.0))

    # open shelves either side of the block, two a side
    for sx in (-1, 1):
        a, b = sorted((sx * (BX - 0.01), sx * 3.70))
        for zs in (LOWER, UPPER):
            add("Shelf", steel2, box(a, b, -1.60, 1.60, zs - 0.06, zs, e=0.0))
    # upper left: the plates. Lower left: two ingredient bins and a stack of pans
    for px, py, n in PLATES:
        add("Plates", white, stack(px, py, UPPER - 0.01, 0.40, n))
    z = LOWER - 0.01
    for a in (-3.46, -2.50):
        add("Bin", white, chamfer(box(a, a + 0.80, -1.36, 0.0, z, z + 0.86, e=0.0), width=0.03))
        add("BinLid", orange, chamfer(box(a - 0.03, a + 0.83, -1.39, 0.03, z + 0.85, z + 0.95, e=0.0), width=0.025))
    a, b, y0, y1 = -3.30, -2.14, 0.34, 1.30
    add("Pans", steel, box(a + 0.04, b - 0.04, y0 + 0.04, y1 - 0.04, z, z + 0.42, e=0.0))
    for k in range(3):
        zr = z + 0.40 + 0.11 * k
        add("Pans", steel, chamfer(box(a, b, y0, y1, zr, zr + 0.04, e=0.0), width=0.012))
        if k < 2:
            add("Pans", steel, box(a + 0.04, b - 0.04, y0 + 0.04, y1 - 0.04, zr + 0.03, zr + 0.12, e=0.0))
    # lower right: a stockpot, nested mixing bowls, more plates. Upper right: folded towels; the rest is free
    px, py = POT
    add("Pot", steel, lathe(UP, px, py, [(0.0, z), (0.50, z), (0.50, z + 0.80), (0.54, z + 0.82), (0.54, z + 0.86), (0.36, z + 0.93), (0.07, z + 0.95), (0.07, z + 1.0), (0.0, z + 1.01)], sides=14))
    for s2 in (-1, 1):
        u, v = sorted((px + s2 * 0.48, px + s2 * 0.64))
        add("Pot", steel, box(u, v, py - 0.13, py + 0.13, z + 0.62, z + 0.67, e=0.0))
    px, py = BOWLS
    prof = [(0.0, z), (0.20, z)]
    for i in range(3):
        prof += [(0.42 + 0.03 * i, z + 0.30 + 0.07 * i), (0.40 + 0.03 * i, z + 0.335 + 0.07 * i)]
    prof += [(0.30, z + 0.22), (0.0, z + 0.20)]
    add("Bowls", steel, lathe(UP, px, py, prof, sides=14))
    add("Plates", white, stack(2.85, 0.80, z, 0.40, 6))
    for i in range(3):
        add("Towels", white, chamfer(box(1.42 + 0.03 * i, 2.22 - 0.03 * i, -1.36 + 0.03 * i, -0.50 - 0.03 * i, UPPER - 0.01 + 0.14 * i, UPPER + 0.14 + 0.14 * i, e=0.0), width=0.03))

    # the goalpost: two posts from the floor up past the top's ends, a rail between them, a gusset in each corner
    for sx in (-1, 1):
        add("Post", steel, box(sx * POST - 0.06, sx * POST + 0.06, RAILY - 0.06, RAILY + 0.06, 0.0, 5.95, e=0.0))
        tri = [(sx * 3.85, 5.24), (sx * 3.85, RAIL + 0.01), (sx * 3.28, RAIL + 0.01)]
        add("Gusset", high, prism(FA, tri if sx > 0 else tri[::-1], -RAILY - 0.025, -RAILY + 0.025))
    add("Rail", high, box(-POST, POST, RAILY - 0.05, RAILY + 0.05, RAIL, RAIL + 0.10, e=0.0))
    # four heat lamps on black cords: an enamel shade, the bulb showing under its rim
    for i, x in enumerate(LAMPS):
        add("Cord", kit.flat(IRON, 0.4), v1.rod((x, RAILY, RAIL + 0.01), (x, RAILY, APEX + 0.10), 0.022, sides=5))
        add("Shade", kit.flat(ENAMEL, 0.78), lathe(UP, x, RAILY, [(0.0, APEX), (0.08, APEX), (0.385, RIM + 0.035), (0.43, RIM), (0.43, RIM + 0.045), (0.12, APEX + 0.06), (0.09, APEX + 0.14), (0.0, APEX + 0.14)], sides=12))
        add("Lit_Lamp", kit.flat(EMBER, 0.75), lathe(UP, x, RAILY, [(0.0, 4.63), (0.14, 4.66), (0.22, 4.76), (0.17, 4.96), (0.07, APEX + 0.01), (0.0, APEX + 0.01)], sides=10))
    # the order tickets, hanging from the rail between the lamps
    for x, long in TICKETS:
        add("Ticket", kit.flat(TILE, 0.9), box(x - 0.095, x + 0.095, RAILY - 0.012, RAILY + 0.012, RAIL + 0.01 - long, RAIL + 0.01, e=0.0))

    # at the pass: a stack of plates and a brass bell
    add("TopPlates", white, stack(STACK[0], STACK[1], TOP - 0.01, 0.38, 5, sides=14))
    bx, by = BELL
    z = TOP - 0.01
    add("Bell", t(BRASS, 0.5, 0.95), lathe(UP, bx, by, [(0.0, z), (0.19, z), (0.19, z + 0.035), (0.16, z + 0.05), (0.13, z + 0.13), (0.06, z + 0.17), (0.03, z + 0.18), (0.03, z + 0.22), (0.0, z + 0.225)], sides=12))
    return c.done()


def steel(p, mask, grain=0, lift=0.0):
    """Brushed stainless, painted by what it mirrors: tops bright, undersides dark, sides a step down; a fine brush along `grain`."""
    if not mask.any():
        return
    n = p.N[mask]
    t = 0.50 + 0.12 * np.clip(n[:, 2], 0, 1) - 0.34 * np.clip(-n[:, 2], 0, 1) - 0.12 * np.abs(n[:, 0]) + lift
    p.colour[mask] = LO[None, :] + (HI - LO)[None, :] * np.clip(t, 0, 1)[:, None]
    jp.brushed(p, mask, axis=grain, amount=0.014)


def sheen(p, mask, u, bands=((0.22, 0.13, 0.13), (0.72, 0.10, 0.10), (0.46, 0.07, -0.11))):
    """Soft reflections on a steel plate: light and dark bands across u (0 to 1, one number per texel), each (middle, width, amount)."""
    if not mask.any():
        return
    k = sum(amt * np.exp(-((u[mask] - m) / w) ** 2) for m, w, amt in bands)
    p.colour[mask] = np.clip(p.colour[mask] * (1 + k)[:, None], 0, 1)


def glint(p, mask, s, bars):
    """Crisp reflections on a steel top: bars across s (one number per texel), each (middle, half width, amount), their edges sharp."""
    if not mask.any():
        return
    k = sum(amt * np.clip((hw - np.abs(s[mask] - m)) / 0.025, 0, 1) for m, hw, amt in bars)
    p.colour[mask] = np.clip(p.colour[mask] * (1 + k)[:, None], 0, 1)


def streak(p, mask, cx, cy, amount=0.24):
    """A round thing's wall: a bright streak down it and a dark one beside it, as a cylinder shows."""
    if not mask.any():
        return
    P = p.P[mask]
    a = np.arctan2(P[:, 1] - cy, P[:, 0] - cx)
    k = amount * np.exp(-((a + 2.0) / 0.35) ** 2) - 0.6 * amount * np.exp(-((a + 1.1) / 0.3) ** 2) + 0.5 * amount * np.exp(-((a - 1.3) / 0.3) ** 2)
    p.colour[mask] = np.clip(p.colour[mask] * (1 + k)[:, None], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, down = p.facing((0, 0, 1), 0.7), p.facing((0, 0, -1), 0.3)
    fwd, back = p.facing((0, -1, 0), 0.7), p.facing((0, 1, 0), 0.7)

    # steel, by what it mirrors; long soft reflections across the top, upright ones down the block and the posts
    metal = H.part(p, "Top", "Skirt", "Legs", "Shelf", "Block", "Post", "Rail", "Gusset", "Handle", "Pans", "Pot", "Bowls")
    steel(p, metal)
    top = H.part(p, "Top") & up
    sheen(p, top, np.clip((y + HY) / (2 * HY), 0, 1), bands=((0.16, 0.12, 0.08), (0.52, 0.16, -0.11), (0.90, 0.07, 0.06)))
    glint(p, top, x + 0.6 * y, ((-3.55, 0.10, 0.12), (-0.55, 0.20, 0.15), (-0.12, 0.045, 0.12), (1.50, 0.30, -0.09), (2.70, 0.16, 0.14), (3.05, 0.04, 0.12)))
    if top.any():                                                         # a pressed line round the top, as a pass's marine edge
        d = np.minimum(HX - np.abs(x[top]), HY - np.abs(y[top]))
        groove, lip = np.exp(-((d - 0.15) / 0.014) ** 2), np.exp(-((d - 0.115) / 0.014) ** 2)
        col = p.colour[top] * (1 - 0.30 * groove)[:, None]
        p.colour[top] = 1 - (1 - col) * (1 - 0.30 * lip)[:, None]
    skirt = H.part(p, "Skirt", "Top") & (fwd | back) & (z < TOP - 0.01)
    sheen(p, skirt, np.clip((x + HX) / (2 * HX), 0, 1), bands=((0.12, 0.05, 0.14), (0.36, 0.08, -0.10), (0.58, 0.04, 0.12), (0.84, 0.07, 0.10)))
    blockb = H.part(p, "Block") & back
    sheen(p, blockb, np.clip((x + BX) / (2 * BX), 0, 1))
    if blockb.any():                                                      # the block's back: a pressed panel
        d = np.minimum(BX - np.abs(x[blockb]), np.minimum(z[blockb] - 0.40, UNDER - 0.18 - z[blockb]))
        groove, lip = np.exp(-((d - 0.16) / 0.016) ** 2), np.exp(-((d - 0.195) / 0.013) ** 2)
        col = p.colour[blockb] * (1 - 0.34 * groove)[:, None]
        p.colour[blockb] = 1 - (1 - col) * (1 - 0.22 * lip)[:, None]
    post = H.part(p, "Post")
    sheen(p, post & (fwd | back), np.clip(z / 5.95, 0, 1), bands=((0.30, 0.10, 0.10), (0.62, 0.05, -0.10), (0.80, 0.06, 0.10)))
    rail = H.part(p, "Rail") & (fwd | back)
    sheen(p, rail, np.clip((x + HX) / (2 * HX), 0, 1), bands=((0.20, 0.06, 0.14), (0.50, 0.10, -0.12), (0.72, 0.05, 0.14)))
    p.fill(H.part(p, "Legs", "Post") & (z < 0.075), (0.10, 0.10, 0.11))    # rubber feet
    streak(p, H.part(p, "Pot"), *POT)
    streak(p, H.part(p, "Bowls"), *BOWLS)
    pans = H.part(p, "Pans") & up
    p.tint(pans & (x > -3.20) & (x < -2.24) & (y > 0.44) & (y < 1.20) & (z > LOWER + 0.60), (0.36, 0.37, 0.40), 0.8)        # the top pan is empty: dark inside
    # orange enamel: clean, one soft slanting reflection across the drawers; each shade a bright streak
    drawer = H.part(p, "Drawer")
    p.vary(drawer | H.part(p, "BinLid"), 0.02, 1.1, seed=3)
    face = drawer & fwd
    if face.any():
        s = x[face] + 0.8 * z[face]
        k = 0.17 * np.exp(-((s - 1.25) / 0.34) ** 2) + 0.11 * np.exp(-((s - 2.15) / 0.10) ** 2)
        p.colour[face] = 1 - (1 - p.colour[face]) * (1 - k)[:, None]
    shade = H.part(p, "Shade")
    for lx in LAMPS:
        m = shade & (np.abs(x - lx) < 0.5) & ~down
        if m.any():
            a = np.arctan2(y[m] - RAILY, x[m] - lx)
            k = 0.30 * np.exp(-((a + 2.0) / 0.32) ** 2) + 0.16 * np.exp(-((a - 1.2) / 0.3) ** 2)
            p.colour[m] = 1 - (1 - p.colour[m]) * (1 - k)[:, None]
    p.fill(shade & (z > APEX + 0.07), (0.80, 0.81, 0.83))                 # a steel cap on each shade
    # maple: the board in long staves
    board = H.part(p, "Board")
    H.wood(p, board, axis=0, seed=2, lines=3.0, strength=0.20)
    for k in range(1, 6):
        jp.seam(p, board & up, y, BOARD[1] - BOARD[3] / 2 + k * BOARD[3] / 6, width=0.007, depth=0.16)
    # white things: plates (the stack at the pass has an orange line), bins with a label, striped towels
    p.vary(H.part(p, "Plates", "TopPlates", "Bin"), 0.012, 0.8, seed=5)
    r = np.hypot(x - STACK[0], y - STACK[1])
    p.tint(H.part(p, "TopPlates") & up & (r > 0.30) & (r < 0.335), SIGNAL, 0.9)
    for px, py, n in PLATES + [(2.85, 0.80, 6)]:                         # the top plate of each stack: an orange line
        zt = (UPPER if (px, py, n) in PLATES else LOWER) + n * 0.07 - 0.03
        r = np.hypot(x - px, y - py)
        p.tint(H.part(p, "Plates") & (z > zt) & up & (r > 0.325) & (r < 0.36), SIGNAL, 0.9)
    for a in (-3.46, -2.50):
        p.tint(H.part(p, "Bin") & fwd & (np.abs(z - (LOWER + 0.44)) < 0.11) & (np.abs(x - (a + 0.40)) < 0.24), SIGNAL, 0.9)
    towels = H.part(p, "Towels")
    if towels.any():
        stripe = np.abs(((y[towels] + 0.93) / 0.22) % 1.0 - 0.5) < 0.12
        col = p.colour[towels]
        col[stripe] = SIGNAL
        p.colour[towels] = col
    # the tickets: white slips, an orange head, lines of writing
    slips = H.part(p, "Ticket")
    for tx, long in TICKETS:
        m = slips & (np.abs(x - tx) < 0.11)
        if not m.any():
            continue
        d = RAIL - z[m]
        col = np.tile(PAPER, (int(m.sum()), 1))
        col[(d > 0.03) & (d < 0.085)] = SIGNAL
        line = (d > 0.12) & (d < long - 0.05) & (((d - 0.12) / 0.055) % 1.0 < 0.34) & (np.abs(x[m] - tx + 0.012) < 0.062)
        col[line] = np.array([0.38, 0.39, 0.42])
        p.colour[m] = col
    bell = H.part(p, "Bell")
    streak(p, bell, *BELL, amount=0.34)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    p.edges(0.02, 0.26, mask=H.part(p, "Top", "Skirt", "Legs", "Post", "Rail", "Gusset", "Handle", "Pans", "Pot", "Bowls", "Shelf", "Bell"))

    # the lamps: each bulb white-hot at its face, amber up its neck; their light on the shades' insides and in pools on the top
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    bulb = H.part(p, "Lit_Lamp")
    if bulb.any():
        k = np.clip((z[bulb] - 4.63) / 0.34, 0, 1)
        hot, amber = np.array([1.0, 0.95, 0.74]), np.array([1.0, 0.56, 0.14])
        p.colour[bulb] = hot[None, :] * (1 - k[:, None]) + amber[None, :] * k[:, None]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(bulb, (1.0, 0.62, 0.22), radius=0.75, amount=0.95, onto=rest & shade & down, points=200)
    p.spill(bulb, (1.0, 0.62, 0.24), radius=2.3, amount=0.62, onto=rest & (H.part(p, "Top", "Board", "TopPlates", "Bell") | (slips & (z < 5.45))), points=300)
    pool = rest & H.part(p, "Top", "Board") & up                          # the pools, painted outright: one under each lamp
    if pool.any():
        k = np.zeros(int(pool.sum()))
        for lx in LAMPS:
            k = np.maximum(k, np.exp(-(np.hypot(x[pool] - lx, y[pool] - RAILY) / 0.64) ** 2))
        col = p.colour[pool]
        warm = np.clip(col * 0.42 + np.array([0.70, 0.50, 0.26])[None, :], 0, 1)
        p.colour[pool] = col + (warm - col) * (0.62 * k)[:, None]
    p.tint(rest & shade & ~down & (z < RIM + 0.05), (1.0, 0.84, 0.46), 0.55)   # each shade's rim catches its own light
