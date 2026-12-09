"""Island tier 8 (C77): the waterfall island, the showpiece of the penthouse kitchen.

One slab of black marble, 7.9 x 3.5, that turns down both ends and runs to the floor, its white
veins and its thread of gold carried over the edge and on down. Between the two falls a block of
fluted walnut under a gold finger rail; in the middle of the front a lit recess with a gold shelf;
at the back the top sails out as a bar over a gold foot rail. Lines of warm light under the top,
front and back, and in the plinth. On the top, a white orchid in a black bowl.

What matters, in order: the marble going over the ends (the idea, and the silhouette: a bridge), the
gold and the light against the black and the walnut (the tier), the orchid (life, and a point of white).

Free-standing, finished all round; the origin is the middle of its footprint. The front is at -Y.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1
import counter_t08 as K8
from counter_t08 import MARBLE, WALNUT, GOLD, BLK, LIGHT, CREAM, PETAL, GREEN, WINE, fluted, sbox

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-08-v1", "ISLAND08", 4.75
TOP, UNDER, HX, HY = 3.20, 2.96, 3.95, 1.75                      # the top's height, its underside, half its size
FALL = 0.20                                                      # the marble's thickness where it runs down the ends
BX, Y0, Y1 = HX - FALL + 0.012, -1.45, 0.55                      # the block: half its length, its front and its back
F0, F1 = 0.46, 2.72
RAIL0, RAIL1 = 2.76, 2.925
NICHE, NSHELF = 0.75, 1.62                                       # half the recess's width; the top of its shelf
FX0, FX1 = 0.80, 3.70                                            # a front panel, from the recess to the fall
POT = (0.0, 0.35)
STEMS = [[(0.03, 0.33, 3.60), (0.08, 0.31, 4.05), (0.20, 0.28, 4.40), (0.40, 0.24, 4.60), (0.62, 0.20, 4.58)],
         [(-0.03, 0.37, 3.60), (-0.09, 0.40, 3.98), (-0.23, 0.44, 4.28), (-0.43, 0.47, 4.40), (-0.60, 0.50, 4.33)]]


def _blossoms():
    out = []
    for s, pts in enumerate(STEMS):
        sx = 1 if s == 0 else -1
        for i, t in enumerate((2.0, 2.5, 3.0, 3.5, 4.0)):
            a, b = pts[int(t)], pts[min(int(t) + 1, 4)]
            f = t - int(t)
            side = (-1) ** i
            out.append((a[0] + (b[0] - a[0]) * f + 0.02 * side, a[1] + (b[1] - a[1]) * f - 0.07 - 0.02 * i, a[2] + (b[2] - a[2]) * f + 0.10 * side - 0.03, sx, i))
    return out


BLOSSOMS = _blossoms()
ATTACH = {"Work1": dict(at=(-2.40, 0.0, TOP), yaw=0.0, note="the work place left of the orchid; 3.0 x 3.2 clear"),
          "Work2": dict(at=(2.40, 0.0, TOP), yaw=0.0, note="the work place right of the orchid; 3.0 x 3.2 clear"),
          "Shelf": dict(at=(0.0, -0.80, NSHELF), yaw=0.0, note="the gold shelf in the lit recess; 1.4 wide, 1.2 deep, 1.0 clear")}
WEIGHTS = {"MarbTop": 1.3, "MarbFall": 1.1, "WalFlute": 1.2, "WalFluteBack": 0.9, "WalBlock": 0.5, "Plinth": 0.2, "GoldRail*": 0.8, "Blossom": 1.0, "Pot": 0.9, "Book*": 0.7}
INFO = dict(tier=8, name="Waterfall marble island", category="island", slot="8.0 x 3.6; top at 3.20",
            notes="7.9 x 3.5, finished all round: the marble top runs down both ends to the floor. Fluted fronts and a lit recess to -Y (nothing opens); "
                  "a bar 1.2 deep to +Y with a gold foot rail. An orchid stands in the middle of the top (to 4.7).")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.15, -0.6, 1.3)), ("back", (0.6, 1.0, 0.25)), ("back low", (-0.7, 1.0, 0.08)), ("end", (1.0, -0.12, 0.3))]


def leaf(s, turn):
    """A strap leaf from its foot at the frame's origin: size s, leaning `turn` degrees from upright."""
    a = math.radians(turn)
    co, si = math.cos(a), math.sin(a)
    pts = [(0.0, 0.0), (0.16, 0.20), (0.20, 0.55), (0.12, 0.88), (0.0, 1.0), (-0.12, 0.88), (-0.20, 0.55), (-0.16, 0.20)]
    return [(s * (x * co - y * si), s * (x * si + y * co)) for x, y in pts]


def make():
    c = H.Asset(MOD)
    add = c.add
    marble_, walnut, gold_ = c.t(MARBLE, 0.35, 0.80), c.t(WALNUT, 0.40, 0.92), c.t(GOLD, 0.45, 0.95)
    dark, blk, light = c.t(WALNUT, 0.12, 0.42), c.t(BLK, 0.30, 0.70), kit.flat(LIGHT, 0.85)

    # the marble: one top, and a fall at each end standing a hair inside it (the line of the mitre)
    add("MarbTop", marble_, chamfer(box(-HX, HX, -HY, HY, UNDER, TOP, e=0.0), width=0.03))
    for sx in (-1, 1):
        add("MarbFall", marble_, sbox(sx * (HX - 0.012), sx * (HX - FALL), -HY + 0.012, HY - 0.012, 0.0, UNDER + 0.012))
    # the block between the falls on a recessed plinth; a recess in the middle of the front
    add("Plinth", blk, box(-HX + FALL, HX - FALL, Y0 + 0.14, Y1 - 0.10, 0.0, 0.40, e=0.0))
    block = c.body("WalBlock", box(-BX, BX, Y0, Y1, 0.38, UNDER, e=0.0), dark, floor=c.t(WALNUT, 0.30, 0.70))
    block.pocket(FA, -Y0, rect(0, (F0 + F1) / 2, 2 * NICHE, F1 - F0), depth=1.60, out=0.02)
    add("GoldShelf", gold_, box(-NICHE - 0.012, NICHE + 0.012, Y0 + 0.03, Y0 + 1.612, NSHELF - 0.05, NSHELF, e=0.0))
    for sx in (-1, 1):
        add("LitSide", light, sbox(sx * (NICHE + 0.012), sx * (NICHE - 0.04), Y0 + 0.06, Y0 + 0.13, F0 + 0.012, F1 - 0.012))
    # the front: a fluted panel either side of the recess, the gold rail over them, light under the top
    for sx in (-1, 1):
        a, b = sorted((sx * FX0, sx * FX1))
        add("WalFlute", walnut, fluted(a, b, F0, F1, Y0 + 0.03, Y0 - 0.03, Y0 - 0.09, pitch=(FX1 - FX0) / 18))
    add("GoldRail", gold_, box(-BX + 0.012, BX - 0.012, Y0 - 0.065, Y0 + 0.03, RAIL0, RAIL1, e=0.0))
    add("LitEdge", light, box(-BX + 0.012, BX - 0.012, Y0 - 0.10, Y0 - 0.02, RAIL1 - 0.01, UNDER + 0.012, e=0.0))
    add("LitKick", light, box(-BX + 0.012, BX - 0.012, Y0 + 0.108, Y0 + 0.15, 0.30, 0.372, e=0.0))
    # the back: one long fluted wall under the bar, light washing down it, a gold foot rail on three arms
    add("WalFluteBack", walnut, fluted(-FX1, FX1, F0, RAIL1, Y1 - 0.03, Y1 + 0.03, Y1 + 0.09, pitch=2 * FX1 / 46))
    add("LitBack", light, box(-BX + 0.012, BX - 0.012, Y1 + 0.02, Y1 + 0.10, RAIL1 - 0.01, UNDER + 0.012, e=0.0))
    add("LitKickBack", light, box(-BX + 0.012, BX - 0.012, Y1 - 0.11, Y1 - 0.068, 0.30, 0.372, e=0.0))
    add("GoldFoot", gold_, v1.rod((-BX - 0.02, 1.18, 0.66), (BX + 0.02, 1.18, 0.66), 0.062, sides=8))
    for ax in (-2.2, 0.0, 2.2):
        add("GoldFoot", gold_, v1.rod((ax, Y1 + 0.02, 0.66), (ax, 1.18, 0.66), 0.036, sides=6))

    # in the recess, under the shelf: three big books lying flat and a gold sphere on them
    z = F0 - 0.01
    for i, (w, d, h, cell) in enumerate(((1.10, 0.86, 0.15, BLK), (0.98, 0.78, 0.13, WINE), (0.86, 0.70, 0.12, CREAM))):
        add(f"Book{i + 1}", c.t(cell, 0.40, 0.90), box(-0.10 - w / 2, -0.10 + w / 2, Y0 + 0.14 + 0.03 * i, Y0 + 0.14 + 0.03 * i + d, z, z + h, e=0.0))
        z += h - 0.01
    add("GoldBall", gold_, lathe(UP, 0.05, Y0 + 0.55, [(0.0, z), (0.10, z + 0.02), (0.16, z + 0.10), (0.17, z + 0.17), (0.14, z + 0.27), (0.08, z + 0.32), (0.0, z + 0.34)], sides=12))

    # on the top: a white orchid in a black bowl with a gold lip
    px, py = POT
    z = TOP - 0.01
    add("Pot", c.t(BLK, 0.45, 0.95), lathe(UP, px, py, [(0.0, z), (0.19, z), (0.27, z + 0.10), (0.29, z + 0.24), (0.22, z + 0.38), (0.19, z + 0.42), (0.15, z + 0.42), (0.15, z + 0.39), (0.0, z + 0.39)], sides=14))
    for k, (turn, s) in enumerate(((62, 0.62), (-66, 0.58), (38, 0.50), (-34, 0.46))):
        a = 0.5 + 0.9 * k
        fr = Frame((px, py, z + 0.37), (-math.sin(a), math.cos(a), 0.0))
        add("Leaf", c.t(GREEN, 0.40, 0.95), prism(fr, leaf(s, turn), -0.014, 0.014))
    for pts in STEMS:
        for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):                   # alternate lengths stand a hair aside, so no two share a plane at a bend
            dy = 0.009 * (k % 2)
            add("Stem", c.t(GREEN, 0.35, 0.80), v1.rod((a[0], a[1] + dy, a[2]), (b[0], b[1] + dy, b[2]), 0.018, sides=5))
    for bx, by, bz, sx, i in BLOSSOMS:
        fr = Frame((bx, by, bz), (0.22 * sx, -0.95, 0.22))
        r = 0.20 - 0.014 * i
        star = [((r if k % 2 == 0 else r * 0.70) * math.cos(math.radians(36 * k + 18 * i)), (r if k % 2 == 0 else r * 0.70) * math.sin(math.radians(36 * k + 18 * i))) for k in range(10)]
        add("Blossom", c.t(PETAL, 0.75, 1.0), prism(fr, star, -0.010, 0.010))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up = p.facing((0, 0, 1), 0.7)

    # the marble, top and falls as one stone; a hairline of gold let into the top, all the way round
    mar = H.part(p, "MarbTop", "MarbFall")
    K8.marble(p, mar, seed=1.9)
    line = H.part(p, "MarbTop") & up & (np.abs(np.maximum(np.abs(x) - (HX - 0.16), np.abs(y) - (HY - 0.16))) < 0.011)
    # walnut: the block plain, the fronts reeded
    wal = H.part(p, "Wal*")
    K8.walnut(p, wal)
    fr = H.part(p, "WalFlute")
    w = (FX1 - FX0) / 18
    K8.flutes(p, fr & (x > 0), x, FX0, w)
    K8.flutes(p, fr & (x < 0), x, -FX1, w)
    K8.flutes(p, H.part(p, "WalFluteBack"), x, -FX1, 2 * FX1 / 46)
    # gold; the pot's lip, the page edges of the books
    pot = H.part(p, "Pot")
    K8.gold(p, H.part(p, "Gold*") | line | (pot & (z > TOP + 0.36) & (np.hypot(x - POT[0], y - POT[1]) > 0.14)))
    p.fill(pot & up & (np.hypot(x - POT[0], y - POT[1]) < 0.15), (0.16, 0.11, 0.07))
    K8.gloss(p, pot & (z < TOP + 0.36), 0.30, 9.0)
    K8.gloss(p, H.part(p, "GoldBall", "GoldFoot"), 0.30, 14.0)
    books = H.part(p, "Book1", "Book2", "Book3")
    p.fill(books & (p.facing((1, 0, 0), 0.7) | p.facing((0, 1, 0), 0.7) | p.facing((-1, 0, 0), 0.7)), (0.92, 0.88, 0.76))
    K8.gold(p, books & p.facing((0, -1, 0), 0.7) & (np.abs(x + 0.10) < 0.30))        # a gold title block on each spine
    # the orchid: white petals, a blush and a gold eye at the heart of each flower; leaves paler along the rib
    bl = H.part(p, "Blossom")
    if bl.any():
        P = p.P[bl]
        d = np.full(len(P), 9.0)
        for bx, by, bz, _, _ in BLOSSOMS:
            d = np.minimum(d, np.sqrt((P[:, 0] - bx) ** 2 + (P[:, 1] - by) ** 2 + (P[:, 2] - bz) ** 2))
        col = np.array([0.99, 0.985, 0.975])[None, :] * (0.94 + 0.06 * np.clip(d / 0.15, 0, 1))[:, None]
        blush = np.clip(1 - d / 0.06, 0, 1)[:, None] * 0.6
        col = col * (1 - 0.8 * blush) + np.array([0.86, 0.34, 0.56]) * 0.8 * blush
        eye = (d < 0.026)[:, None]
        p.colour[bl] = np.clip(np.where(eye, np.array([0.98, 0.78, 0.22]), col), 0, 1)
    p.vary(H.part(p, "Leaf"), 0.07, 0.3, seed=6)
    H.jobs(p, c, "colour")

    K8.shade8(p)
    p.edges(0.016, 0.26, mask=H.part(p, "GoldRail", "GoldShelf", "GoldFoot"))
    p.tint(bl, (1.0, 1.0, 1.0), 0.35)                                 # the flowers stay white in each other's shadow

    lit = H.part(p, "Lit*")
    K8.glow(p, lit)
    rest = ~lit
    warm = (1.0, 0.80, 0.48)
    p.spill(H.part(p, "LitEdge"), warm, radius=0.55, amount=0.50, onto=rest & H.part(p, "GoldRail", "WalFlute", "WalBlock"), points=500)
    p.spill(H.part(p, "LitBack"), warm, radius=1.3, amount=0.50, onto=rest & H.part(p, "WalFluteBack", "MarbFall"), points=500)
    p.spill(H.part(p, "LitKick", "LitKickBack"), warm, radius=0.40, amount=0.45, onto=rest & H.part(p, "Plinth", "WalFlute", "WalFluteBack", "WalBlock", "MarbFall"), points=400)
    p.spill(H.part(p, "LitSide"), warm, radius=1.5, amount=0.55, onto=rest & H.part(p, "WalBlock", "GoldShelf", "Book*", "GoldBall"), points=300)
