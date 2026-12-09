"""Island tier 1 (C77): the hand-me-down kitchen has no built island, so a sturdy second-hand
pine kitchen table does the job.

A thick boarded top at counter height on four square legs, two drawers in the front apron, a
slatted shelf below with a wicker basket of apples and a cream enamel stockpot, and a red
gingham runner (the first chair's cloth) across the middle, which leaves a work place either
side of it. One mark: the ring of a hot mug on the top.

What matters, in order: the table with its runner (what it is and whose kitchen), the two clear
work places, the shelf and what stands on it.

The origin is the middle of its footprint on the floor: 7.8 x 3.47 (the runner hangs a little
past the top's 3.4), top at 3.20. Finished all round; the drawers face -Y.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, box, chamfer, jp, kit, lathe, prism, rect

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-01-v1", "ISLAND01", 3.23
WICKER, CREAM, RED, GREEN, CLOTH = (H.X[i] for i in range(5))
TOP, HX, HY = 3.20, 3.90, 1.70                                   # the top's height and half its size
LX, LY, LEG = 3.45, 1.30, 0.42                                   # the legs' middles, their thickness
SHELF = 0.98                                                     # the top of the slats
RUN = 0.85                                                       # half the runner's width
BASKET, POT = (-1.75, 0.0), (2.05, 0.08)
RING = (2.95, 0.95, 0.17)                                        # the mug's ring: where, how big
ATTACH = {"Work1": dict(at=(-2.40, 0.0, TOP), yaw=0.0, note="the work place left of the runner; 3.0 x 3.4 clear"),
          "Work2": dict(at=(2.40, 0.0, TOP), yaw=0.0, note="the work place right of the runner; 3.0 x 3.4 clear"),
          "Shelf": dict(at=(0.15, 0.0, SHELF), yaw=0.0, note="the free middle of the lower shelf; 1.6 wide, 1.9 under the aprons")}
WEIGHTS = {"Top": 1.2, "Runner": 1.2, "TopUnder": 0.4, "Slat": 0.7, "Rail": 0.6, "Apron": 0.9, "Drawer": 1.2, "Apple": 0.8}
INFO = dict(tier=1, name="Pine kitchen table", category="island", slot="8.0 x 3.6; top at 3.20",
            notes="A table used as an island: 7.8 x 3.47, finished all round, drawers to -Y (they do not open).")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.15, -0.6, 1.3)), ("back low", (0.5, 1.0, 0.12)), ("end", (1.0, -0.12, 0.3))]


def apple(x, y, z0, r=0.19):
    k = r / 0.19
    return lathe(UP, x, y, [(0.0, z0), (0.12 * k, z0 + 0.02 * k), (0.19 * k, z0 + 0.15 * k), (0.17 * k, z0 + 0.27 * k), (0.06 * k, z0 + 0.33 * k), (0.0, z0 + 0.31 * k)], sides=9)


def make():
    c = H.Asset(MOD)
    add = c.add
    pine, pine_d = c.t(H.PINE, 0.36, 0.84), c.t(H.PINE, 0.24, 0.72)
    wicker, cream, red = c.t(WICKER, 0.40, 0.95), c.t(CREAM, 0.40, 0.95), c.t(RED, 0.45, 0.95)

    # the top: boards with a groove round the edge; its underside is a part of its own, with little texture
    add("Top", pine, chamfer(box(-HX, HX, -HY, HY, 3.06, TOP, e=0.0), width=0.03))
    add("TopUnder", pine_d, box(-HX, HX, -HY, HY, 2.98, 3.06, e=0.0))
    # four square legs, tapered below the shelf
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * LX, sy * LY
            add("Leg", pine, chamfer(kit.loft(UP, [(rect(x, y, 0.32, 0.32), 0.0), (rect(x, y, LEG, LEG), 0.72), (rect(x, y, LEG, LEG), 2.99)]), width=0.025))
    # aprons, set back from the legs' faces; two drawers in the front one
    for sy in (-1, 1):
        y = sy * (LY + LEG / 2 - 0.09)
        add("Apron", pine, box(-LX, LX, y - 0.05, y + 0.05, 2.42, 2.99, e=0.0))
    for sx in (-1, 1):
        x = sx * (LX + LEG / 2 - 0.09)
        add("Apron", pine, box(x - 0.05, x + 0.05, -LY, LY, 2.42, 2.99, e=0.0))
    front = -(LY + LEG / 2 - 0.04)                                       # the front apron's face
    for sx in (-1, 1):
        add("Drawer", pine, chamfer(box(sx * 2.15 - 0.90, sx * 2.15 + 0.90, front - 0.035, front + 0.03, 2.50, 2.92, e=0.0), width=0.02))
        d = -front + 0.035
        add("Knob", pine_d, lathe(FA, sx * 2.15, 2.71, [(0.05, d - 0.005), (0.05, d + 0.045), (0.10, d + 0.075), (0.10, d + 0.12), (0.06, d + 0.145), (0.0, d + 0.145)], sides=10))
    # the shelf: five long slats on a rail at each end and one in the middle
    for sx in (-1, 0, 1):
        add("Rail", pine_d, box(sx * LX - 0.07, sx * LX + 0.07, -LY, LY, 0.72 if sx else 0.78, 0.92, e=0.0))
    for i in range(5):
        y = (i - 2) * 0.50
        add("Slat", pine, chamfer(box(-LX - 0.05, LX + 0.05, y - 0.21, y + 0.21, 0.90, SHELF, e=0.0), width=0.015))
    # the runner: one strip of cloth over the top and down both sides
    a, b = HY + 0.035, HY - 0.01
    cloth = [(-a, 2.62), (-b, 2.62), (-b, TOP - 0.01), (b, TOP - 0.01), (b, 2.62), (a, 2.62), (a, TOP + 0.005), (a - 0.02, TOP + 0.025), (-a + 0.02, TOP + 0.025), (-a, TOP + 0.005)]
    add("Runner", c.t(CLOTH, 0.6, 1.0), prism(FX, cloth, -RUN, RUN))
    # on the shelf: a wicker basket of apples
    bx, by = BASKET
    basket = c.body("Basket", kit.loft(UP, [(kit.rrect(bx, by, 1.70, 1.10, 0.25, 3), SHELF - 0.02), (kit.rrect(bx, by, 1.96, 1.30, 0.30, 3), 1.66)]), wicker, floor=c.t(CLOTH, 0.5, 0.9))
    basket.pocket(UP, 1.66, kit.rrect(bx, by, 1.80, 1.14, 0.24, 3), depth=0.24)
    for i, (dx, dy, r, cell) in enumerate(((-0.52, -0.22, 0.20, RED), (-0.10, -0.26, 0.19, RED), (0.36, -0.20, 0.21, GREEN), (-0.34, 0.20, 0.19, RED), (0.10, 0.18, 0.20, RED), (0.54, 0.22, 0.18, RED))):
        add("Apple" if cell == RED else "AppleGreen", c.t(cell, 0.45, 0.95), apple(bx + dx, by + dy, 1.40, r))
    # and a cream enamel stockpot with a red rim
    px, py = POT
    add("Pot", cream, lathe(UP, px, py, [(0.0, SHELF - 0.02), (0.46, SHELF - 0.02), (0.50, 1.02), (0.50, 1.52), (0.535, 1.55), (0.535, 1.585), (0.0, 1.585)], sides=16))
    add("PotLid", cream, lathe(UP, px, py, [(0.50, 1.575), (0.50, 1.60), (0.44, 1.66), (0.18, 1.72), (0.0, 1.725)], sides=16))
    add("PotKnob", c.t(H.BLACK, 0.3, 0.7), lathe(UP, px, py, [(0.05, 1.70), (0.05, 1.76), (0.09, 1.79), (0.09, 1.82), (0.0, 1.83)], sides=10))
    for sx in (-1, 1):
        add("PotHandle", cream, chamfer(box(px + sx * 0.58 - 0.10, px + sx * 0.58 + 0.10, py - 0.13, py + 0.13, 1.40, 1.46, e=0.0), width=0.02))
    return c.done()


def gingham(p, mask, a, b, pitch):
    """The first chair's red gingham, on the texels of `mask`, woven along coordinates a and b."""
    if not mask.any():
        return
    P = p.P[mask]
    u = (np.floor(P[:, a] / pitch) % 2).astype(bool)
    v = (np.floor(P[:, b] / pitch + 0.5) % 2).astype(bool)
    cream, pink, red = np.array([0.97, 0.94, 0.86]), np.array([0.93, 0.50, 0.44]), np.array([0.80, 0.16, 0.14])
    col = np.where((u & v)[:, None], red, np.where((u | v)[:, None], pink, cream))
    p.colour[mask] = np.clip(col * (0.94 + 0.10 * jp.noise(P * np.array([1.0, 6.0, 1.0]), 0.02, 3))[:, None], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up = p.facing((0, 0, 1), 0.7)

    # pine: grain along each piece; the top in five boards with a cross board at each end
    top = H.part(p, "Top", "TopUnder")
    ends = top & (np.abs(x) > 3.52)
    H.wood(p, top & ~ends, axis=0, seed=2, lines=2.4, strength=0.50)
    H.wood(p, ends, axis=1, seed=5, lines=2.4, strength=0.50)
    for yk in (-1.02, -0.34, 0.34, 1.02):
        jp.seam(p, top & ~ends & up, y, yk, width=0.011, depth=0.32)
    for xk in (-3.52, 3.52):
        jp.seam(p, top & up, x, xk, width=0.012, depth=0.36)
    H.wood(p, H.part(p, "Leg"), axis=2, seed=7, lines=2.4, strength=0.45)
    aprons = H.part(p, "Apron", "Drawer")
    H.wood(p, aprons & (np.abs(x) < LX + 0.1) & (np.abs(y) > LY), axis=0, seed=9, lines=2.4, strength=0.45)
    H.wood(p, aprons & (np.abs(y) < LY), axis=1, seed=11, lines=2.4, strength=0.45)
    p.tint(H.part(p, "Drawer"), (1.0, 0.95, 0.82), 0.18)
    H.wood(p, H.part(p, "Slat"), axis=0, seed=13, lines=2.4, strength=0.45)
    H.wood(p, H.part(p, "Rail"), axis=1, seed=15, lines=2.4, strength=0.40)
    # one mark: the ring a hot mug left
    rx, ry, rr = RING
    d = np.abs(np.sqrt((x - rx) ** 2 + (y - ry) ** 2) - rr)
    ring = H.part(p, "Top") & up & (d < 0.03)
    if ring.any():
        k = (1 - d[ring] / 0.03) * (0.55 + 0.45 * jp.noise(p.P[ring], 0.12, 8))
        p.colour[ring] = p.colour[ring] * (1 - 0.30 * k)[:, None] + np.array([0.98, 0.93, 0.80])[None, :] * (0.12 * k)[:, None]
    # the runner: gingham, eight checks wide, with a plain hem
    cloth = H.part(p, "Runner")
    pitch = 2 * RUN / 8
    flat = cloth & (z > TOP - 0.02) & (np.abs(y) < HY + 0.02)
    gingham(p, flat, 0, 1, pitch)
    gingham(p, cloth & ~flat, 0, 2, pitch)
    hem = cloth & ((np.abs(x) > RUN - 0.05) | (z < 2.68))
    p.fill(hem, (0.95, 0.91, 0.82))
    p.fill(hem & (((np.abs(x) > RUN - 0.035) & (np.abs(x) < RUN - 0.022)) | ((z < 2.665) & (z > 2.652))), (0.80, 0.16, 0.14))
    # wicker: woven bands; the basket's cloth lining
    bx, by = BASKET
    basket = H.part(p, "Basket")
    lining = basket & (np.abs(x - bx) < 0.91) & (np.abs(y - by) < 0.58) & (z > 1.40) & (z < 1.655)
    weave = basket & ~lining
    if weave.any():
        P, N = p.P[weave], p.N[weave]
        along = np.where(np.abs(N[:, 1]) > np.abs(N[:, 0]), P[:, 0], P[:, 1])
        row = np.floor(P[:, 2] / 0.085)
        k = np.sin((along / 0.20 + 0.5 * (row % 2)) * 2 * np.pi)
        band = 0.5 + 0.5 * np.cos((P[:, 2] / 0.085) * 2 * np.pi)
        tone = 0.84 + 0.18 * (k > 0) - 0.22 * (band > 0.86)
        rim = P[:, 2] > 1.58
        tone = np.where(rim, 0.80 + 0.10 * np.sin(along / 0.07 * 2 * np.pi), tone)
        p.colour[weave] = np.clip(p.colour[weave] * tone[:, None], 0, 1)
    # apples: a pale cheek and a dark dimple
    apples = H.part(p, "Apple", "AppleGreen")
    p.vary(apples, 0.06, 0.25, seed=4, warm=0.10)
    # the pot: a red line round its rim and the lid's edge
    pot = H.part(p, "Pot", "PotLid", "PotHandle")
    p.fill(pot, (1.0, 0.96, 0.84))                                       # it stands in the table's shade: painted a little lighter than the cooker
    p.vary(pot, 0.02, 0.9, seed=3, warm=0.05)
    p.fill(H.part(p, "Pot") & (z > 1.545), (0.78, 0.15, 0.13))
    p.fill(H.part(p, "PotHandle") & (np.abs(x - POT[0]) > 0.64), (0.78, 0.15, 0.13))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.72, light=0.18, edge=0.12)
