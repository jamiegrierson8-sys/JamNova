"""Island tier 5 (C77): the creator's island, with the overhead rig.

The bench the videos are made on. A thick butcher-block top on a deep teal base: three drawers
with copper cup pulls, open shelves in the middle (a copper pot, cream bowls, cookbooks), two
shaker doors; shaker panels on both ends and the back, where the top overhangs for stools. On
one end a copper rail with a striped tea towel, on the other copper hooks with a paddle board,
a small copper pan and a whisk. A warm strip of light runs under the top's front edge.

And the one thing a player remembers: a copper pole clamped to the back edge that rises and
reaches over the middle of the top, carrying a ring light with a phone clamped inside it,
looking straight down at a walnut board with two tomatoes and a knife: the top-down shot.

The origin is the middle of the footprint on the floor; the working side is -Y. 7.9 x 3.5.
Work1 and Work2 are the clear halves of the top, either side of the board.
"""
import math
import sys

import numpy as np

import counter_t05 as K5
import props_v1 as H
from props_v1 import FA, FK, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-05-v1", "ISLAND05", 6.5
TEAL, BLOCK, COPPER, CREAM, DARK, LED, RED, MUSTARD, BRICK, GREEN, BLADE = (H.X[i] for i in range(11))
TOP, UNDER, HX, HY = 3.20, 2.96, 3.95, 1.75
BX, Y0, Y1 = 3.60, -1.50, 0.95                                   # the base: half its length, its front and its back
FRONT = Y0 - 0.07                                                # the fronts stand this far forward
F0, F1 = 0.44, 2.88
NX = 1.15                                                        # half the width of the open shelves
SHELF = 1.62                                                     # the top of the middle shelf
RAILX, RAILZ = BX + 0.22, 2.58                                   # the rails on the ends
POLE, ARM, RING = HY - 0.12, 6.36, 5.74                          # the rig: its pole's y, its arm's height, the ring's underside
ATTACH = {"Work1": dict(at=(-2.40, 0.0, TOP), yaw=0.0, note="the left half of the top (2.6 x 3.3 clear)"),
          "Work2": dict(at=(2.40, 0.0, TOP), yaw=0.0, note="the right half of the top (2.6 x 3.3 clear)"),
          "Shelf": dict(at=(0.52, -0.70, SHELF + 0.012), yaw=0.0, note="the free half of the middle shelf; 1.1 wide, 1.2 clear")}
WEIGHTS = {"Top": 1.5, "Body": 0.7, "Door": 1.3, "Panel": 1.2, "Drawer": 1.3, "EndDoor": 0.9, "EndPanel": 0.9, "BackDoor": 0.7, "BackPanel": 0.7, "Plinth": 0.25,
           "Board": 1.2, "Towel": 1.2, "Paddle": 0.9, "Shelf": 0.6, "Lit_Ring": 1.5}
INFO = dict(tier=5, name="Creator's island and overhead rig", category="island", slot="8.0 x 3.6; top at 3.20; the rig reaches 6.45",
            notes="Finished all round; the top overhangs 0.8 at the back for stools. The rig's pole stands at the middle of the back edge and its ring light "
                  "(painted lit) hangs 2.5 above the middle of the top; Work1 and Work2 are clear of it.")
VIEWS = [("front left", (-0.7, -1.0, 0.55)), ("front right", (0.8, -1.0, 0.4)), ("back", (0.6, 1.0, 0.5)), ("above", (-0.2, -0.6, 1.3))]
FB = Frame((0.0, 0.0, 0.0), (0, 1, 0))                           # the back, looking from +Y


def circ(cx, cy, r, n=20):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def make():
    c = H.Asset(MOD)
    add = c.add
    teal, panel, inside = c.t(TEAL, 0.42, 0.95), c.t(TEAL, 0.30, 0.82), c.t(TEAL, 0.15, 0.60)
    block, copper_, cream, dark = c.t(BLOCK, 0.45, 0.92), c.t(COPPER, 0.40, 0.98), c.t(CREAM, 0.50, 0.98), c.t(DARK, 0.25, 0.70)
    walnut = c.t(H.WALNUT, 0.45, 0.90)
    f = -Y0

    # the base on its recessed plinth; the open shelves are cut into its front; the top
    add("Plinth", dark, box(-BX + 0.10, BX - 0.10, Y0 + 0.16, Y1 - 0.10, 0.0, 0.37, e=0.0))
    body = c.body("Body", box(-BX, BX, Y0, Y1, 0.34, UNDER, e=0.0), teal, floor=inside)
    body.pocket(FA, f, rect(0, (F0 + F1) / 2, 2 * NX, F1 - F0), depth=2.0)
    add("Top", block, chamfer(box(-HX, HX, -HY, HY, UNDER, TOP, e=0.0), width=0.035))
    add("Lit_Edge", kit.flat(LED, 0.95), box(-3.40, 3.40, -HY + 0.05, -HY + 0.12, UNDER - 0.035, UNDER + 0.01, e=0.0))

    def shaker(name, frame, depth, cx, cz, w, h, fw=0.27):
        add(f"{name}Door", teal, H.ring(frame, rect(cx, cz, w, h), rect(cx, cz, w - 2 * fw, h - 2 * fw), depth - 0.03, depth + 0.07))
        add(f"{name}Panel", panel, prism(frame, rect(cx, cz, w - 2 * fw + 0.024, h - 2 * fw + 0.024), depth - 0.02, depth + 0.03))

    # the front: three drawers, the shelves, two doors
    for z0, z1 in ((2.32, F1), (1.40, 2.27), (F0, 1.35)):
        add("Drawer", teal, chamfer(box(-BX + 0.05, -NX - 0.10, FRONT, Y0 + 0.03, z0, z1, e=0.0), width=0.022))
        add("Pull", copper_, K5.cup((-BX + 0.05 - NX - 0.10) / 2, (z0 + z1) / 2 + 0.02, y=FRONT, w=0.70))
    zc, zh = (F0 + F1) / 2, F1 - F0
    for x0, x1, kx in ((NX + 0.10, 2.37, 2.37 - 0.16), (2.43, BX - 0.05, 2.43 + 0.16)):
        shaker("", FA, f, (x0 + x1) / 2, zc, x1 - x0, zh)
        add("Pull", copper_, K5.knob(kx, F1 - 0.50, d=-FRONT))
    add("Shelf", block, box(-NX - 0.03, NX + 0.03, Y0 + 0.03, Y0 + 2.03, SHELF - 0.06, SHELF, e=0.0))
    # on the shelves: a copper pot and a stack of cream bowls below; cookbooks lying on the left of the middle shelf
    z, py = F0 - 0.01, Y0 + 0.62
    add("Pot", copper_, lathe(UP, -0.50, py, [(0.0, z), (0.40, z), (0.44, z + 0.06), (0.44, z + 0.52), (0.47, z + 0.54), (0.47, z + 0.58), (0.0, z + 0.58)], sides=16))
    add("PotLid", copper_, lathe(UP, -0.50, py, [(0.45, z + 0.57), (0.45, z + 0.60), (0.22, z + 0.68), (0.06, z + 0.69), (0.06, z + 0.74), (0.0, z + 0.75)], sides=16))
    for sx in (-1, 1):
        add("PotEar", copper_, chamfer(box(-0.50 + sx * 0.42, -0.50 + sx * 0.58, py - 0.10, py + 0.10, z + 0.40, z + 0.45, e=0.0), width=0.012))
    prof = [(0.0, z)]
    for i in range(4):
        z0 = z + i * 0.085
        prof += [(0.17, z0), (0.40, z0 + 0.15), (0.40, z0 + 0.175), (0.33, z0 + 0.145)]
    prof += [(0.15, z + 0.345), (0.0, z + 0.345)]
    add("Bowls", cream, lathe(UP, 0.55, py, prof, sides=16))
    z = SHELF - 0.01
    for i, (w, d, h, cell, dx) in enumerate(((0.92, 0.70, 0.14, BRICK, 0.0), (0.84, 0.64, 0.12, CREAM, 0.03), (0.78, 0.60, 0.13, MUSTARD, -0.02))):
        add(f"Book{i + 1}", c.t(cell, 0.45, 0.92), box(-0.56 + dx - w / 2, -0.56 + dx + w / 2, Y0 + 0.12 + abs(dx), Y0 + 0.12 + d, z, z + h, e=0.0))
        z += h - 0.01

    # the ends and the back: shaker panels
    cy, wy = (Y0 + Y1) / 2, Y1 - Y0 - 0.10
    shaker("End", FX, BX, cy, zc, wy, zh)
    shaker("End", FK, BX, -cy, zc, wy, zh)
    for bx in (-2.38, 0.0, 2.38):
        shaker("Back", FB, Y1, bx, zc, 2.28, zh)

    # the right end: a copper rail with a striped tea towel over it
    for sx in (-1, 1):
        x = sx * RAILX
        add("Rail", copper_, v1.rod((x, -1.05, RAILZ), (x, 0.50, RAILZ), 0.045, sides=8))
        for y in (-0.92, 0.37):
            add("Rail", copper_, v1.rod((x, y, RAILZ), (sx * (BX + 0.06), y, RAILZ), 0.035, sides=6))
    x = RAILX
    add("Towel", cream, box(x + 0.035, x + 0.075, -0.62, 0.06, 1.42, RAILZ + 0.03, e=0.0), box(x - 0.075, x - 0.035, -0.62, 0.06, 1.78, RAILZ + 0.03, e=0.0),
        chamfer(box(x - 0.085, x + 0.085, -0.63, 0.07, RAILZ + 0.02, RAILZ + 0.075, e=0.0), width=0.02))
    # the left end: hooks on the rail; a paddle board, a small copper pan, a whisk
    x = -RAILX
    for y in (-0.72, -0.18, 0.28):
        add("Hooks", copper_, v1.rod((x, y, RAILZ + 0.03), (x, y, RAILZ - 0.14), 0.016, sides=5))
    pad = [(-0.21, -1.02), (0.21, -1.02), (0.21, -0.36), (0.055, -0.22), (0.055, 0.0), (-0.055, 0.0), (-0.055, -0.22), (-0.21, -0.36)]
    add("Paddle", walnut, chamfer(prism(FK, [(0.72 + u, RAILZ - 0.10 + v) for u, v in pad], RAILX - 0.035, RAILX + 0.035), width=0.015))
    add("HangPan", copper_, v1.rod((x, -0.18, RAILZ - 0.10), (x, -0.18, RAILZ - 0.50), 0.026, sides=6),
        lathe(Frame((x + 0.09, -0.18, RAILZ - 0.80), (-1, 0, 0)), 0, 0, [(0.0, 0.0), (0.28, 0.0), (0.31, 0.03), (0.31, 0.19), (0.28, 0.19), (0.27, 0.05), (0.0, 0.05)], sides=14))
    add("WhiskGrip", block, v1.rod((x, 0.28, RAILZ - 0.10), (x, 0.28, RAILZ - 0.50), 0.035, sides=6))
    add("Whisk", copper_, lathe(Frame((x, 0.28, RAILZ - 0.48), (0, 0, -1)), 0, 0, [(0.03, 0.0), (0.06, 0.10), (0.10, 0.28), (0.09, 0.40), (0.0, 0.47)], sides=8))

    # the back: a copper foot rail for the stools
    add("FootRail", copper_, v1.rod((-3.30, Y1 + 0.34, 0.78), (3.30, Y1 + 0.34, 0.78), 0.05, sides=8))
    for bx in (-2.90, 0.0, 2.90):
        add("FootRail", copper_, v1.rod((bx, Y1 + 0.34, 0.78), (bx, Y1 + 0.06, 0.78), 0.035, sides=6))

    # on the top, under the rig: a walnut end-grain board, two tomatoes, a knife
    add("Board", walnut, chamfer(box(-0.95, 0.95, -0.72, 0.48, TOP - 0.01, TOP + 0.08, e=0.0), width=0.02))
    z = TOP + 0.07
    for tx, ty, r in ((-0.42, 0.08, 0.17), (-0.12, -0.20, 0.15)):
        add("Tomato", c.t(RED, 0.40, 0.95), lathe(UP, tx, ty, [(0.0, z), (r * 0.6, z + 0.005), (r, z + r * 0.62), (r * 0.86, z + r * 1.30), (r * 0.30, z + r * 1.55), (0.0, z + r * 1.50)], sides=12))
        add("TomatoTop", c.t(GREEN, 0.40, 0.95), lathe(UP, tx, ty, [(r * 0.42, z + r * 1.47), (r * 0.10, z + r * 1.58), (0.035, z + r * 1.80), (0.0, z + r * 1.82)], sides=6))
    blade = [(0.18, -0.34), (0.86, -0.36), (0.80, -0.26), (0.62, -0.20), (0.18, -0.20)]
    add("Knife", c.t(BLADE, 0.45, 0.98), prism(UP, blade, z, z + 0.022))
    add("KnifeGrip", dark, chamfer(box(-0.16, 0.19, -0.335, -0.215, z, z + 0.06, e=0.0), width=0.015))

    # the rig: a clamp on the back edge, a copper pole, an arm over the top, a ring light with a phone in it
    add("Clamp", dark, chamfer(box(-0.17, 0.17, HY - 0.30, HY + 0.045, UNDER - 0.06, TOP + 0.05, e=0.0), width=0.02))
    add("ClampScrew", copper_, lathe(UP, 0.0, POLE, [(0.11, TOP + 0.04), (0.11, TOP + 0.16), (0.075, TOP + 0.20), (0.0, TOP + 0.20)], sides=10))
    path = [(POLE, TOP + 0.10), (POLE, ARM - 0.36), (POLE - 0.10, ARM - 0.12), (POLE - 0.34, ARM), (0.0, ARM)]
    for a, b in zip(path[:-1], path[1:]):
        add("Pole", copper_, v1.rod((0.0, a[0], a[1]), (0.0, b[0], b[1]), 0.07, sides=8))
    add("Pole", copper_, lathe(Frame((0.0, 0.0, ARM), (0, -1, 0)), 0, 0, [(0.07, -0.02), (0.09, 0.0), (0.09, 0.05), (0.0, 0.07)], sides=8))
    add("PoleCollar", dark, lathe(UP, 0.0, POLE, [(0.10, 4.60), (0.10, 4.78), (0.0, 4.78)], sides=10), lathe(Frame((0.09, POLE, 4.69), (1, 0, 0)), 0, 0, [(0.05, -0.03), (0.05, 0.08), (0.0, 0.09)], sides=8))
    add("Drop", dark, v1.rod((0.0, 0.0, ARM + 0.02), (0.0, 0.0, RING + 0.14), 0.04, sides=8), lathe(UP, 0.0, 0.0, [(0.0, RING + 0.05), (0.11, RING + 0.05), (0.11, RING + 0.17), (0.05, RING + 0.20), (0.0, RING + 0.20)], sides=10))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        add("Spokes", dark, v1.rod((0.0, 0.0, RING + 0.10), (0.66 * math.cos(a), 0.66 * math.sin(a), RING + 0.08), 0.024, sides=5))
    add("Lit_Ring", kit.flat(LED, 0.97), H.ring(UP, circ(0, 0, 0.80), circ(0, 0, 0.56), RING, RING + 0.13))
    add("PhoneGrip", dark, box(-0.27, 0.27, -0.075, 0.075, RING - 0.01, RING + 0.06, e=0.0))
    add("Phone", dark, chamfer(box(-0.40, 0.40, -0.20, 0.20, RING - 0.06, RING, e=0.0), width=0.015))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)
    ends = p.facing((1, 0, 0), 0.7) | p.facing((-1, 0, 0), 0.7)

    # the block: staves along the island; end grain on its two ends
    top = H.part(p, "Top")
    K5.butcher(p, top & ~ends, stave=0.27, length=1.9)
    if (top & ends).any():
        m = top & ends
        P = p.P[m]
        j = np.floor(P[:, 1] / 0.27)
        col = p.colour[m] * (0.80 + 0.22 * K5._hash(j, 2.0))[:, None]
        col[np.minimum(P[:, 1] / 0.27 - j, 1 - (P[:, 1] / 0.27 - j)) * 0.27 < 0.007] *= 0.70
        p.colour[m] = np.clip(col, 0, 1)
    K5.butcher(p, H.part(p, "Shelf"), stave=0.26, length=1.3, seed=2.0)
    H.wood(p, H.part(p, "WhiskGrip"), axis=2, seed=4, lines=3.0, strength=0.25)
    K5.endgrain(p, H.part(p, "Board") & up, cell=0.22)
    H.wood(p, H.part(p, "Paddle"), axis=2, seed=7, lines=2.2, strength=0.30)
    # teal paint; the open shelves a shade lighter inside
    p.vary(H.part(p, "Body", "Door", "Panel", "Drawer", "EndDoor", "EndPanel", "BackDoor", "BackPanel"), 0.025, 1.1, seed=3)
    niche = H.part(p, "Body") & (np.abs(x) < NX + 0.01) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > Y0 + 0.02) & (y < Y0 + 2.02)
    p.tint(niche, (0.55, 0.70, 0.70), 0.30)
    # copper
    K5.copper(p, H.part(p, "Pull", "Pot", "PotLid", "PotEar", "Rail", "FootRail", "Hooks", "HangPan", "Whisk", "ClampScrew", "Pole"))
    # bowls with a teal rim; books with pale pages; the towel's stripes
    p.tint(H.part(p, "Bowls") & (np.hypot(x - 0.55, y - (Y0 + 0.62)) > 0.375), (0.16, 0.46, 0.50), 0.75)
    books = H.part(p, "Book*")
    p.fill(books & (ends | p.facing((0, 1, 0), 0.7)), (0.93, 0.90, 0.82))
    spine = books & fwd
    if spine.any():
        col = p.colour[spine]
        band = np.abs(x[spine] + 0.80) < 0.03
        col[band] = col[band] * 0.3 + np.array([0.96, 0.92, 0.80]) * 0.7
        p.colour[spine] = col
    towel = H.part(p, "Towel")
    if towel.any():
        P = p.P[towel]
        col = p.colour[towel]
        stripe = np.abs(((P[:, 1] + 0.62) / 0.17) % 1.0 - 0.5) < 0.13
        col[stripe] = np.array([0.12, 0.42, 0.46])
        hem = (P[:, 2] < 1.50) & (P[:, 0] > RAILX)
        col[hem] = np.array([0.80, 0.42, 0.22])
        p.colour[towel] = col
    # the tomatoes: a little paler where the light falls; the knife's blade with a bright edge
    tom = H.part(p, "Tomato")
    p.vary(tom, 0.03, 0.2, seed=5)
    knife = H.part(p, "Knife") & up
    if knife.any():
        P = p.P[knife]
        col = p.colour[knife]
        col[P[:, 1] < -0.335] = np.array([0.98, 0.98, 0.98])
        p.colour[knife] = col
    # the phone's back, seen from above: a lens in a copper ring
    phone = H.part(p, "Phone") & up
    if phone.any():
        r = np.hypot(x[phone] - 0.30, y[phone] - 0.11)
        col = p.colour[phone]
        col[r < 0.06] = np.array([0.80, 0.42, 0.22])
        col[r < 0.038] = np.array([0.04, 0.05, 0.07])
        p.colour[phone] = col
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    p.edges(0.02, 0.28, mask=H.part(p, "Pull", "Rail", "Pot", "PotLid", "Pole", "ClampScrew"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    rest = ~lit
    p.spill(H.part(p, "Lit_Ring"), (1.0, 0.84, 0.56), radius=3.3, amount=0.42, onto=rest & (H.part(p, "Top", "Board", "Tomato", "TomatoTop", "Knife", "KnifeGrip") & ~p.facing((0, 0, -1), 0.5)), points=300)
    p.spill(H.part(p, "Lit_Ring"), (1.0, 0.84, 0.56), radius=0.9, amount=0.40, onto=rest & H.part(p, "Spokes", "Drop", "Phone", "PhoneGrip"), points=200)
    p.spill(H.part(p, "Lit_Edge"), (1.0, 0.78, 0.42), radius=1.3, amount=0.50, onto=rest & H.part(p, "Door", "Panel", "Drawer", "Pull", "Body", "Top") & (y < Y0 + 0.05), points=300)
