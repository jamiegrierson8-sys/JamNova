"""Island tier 3 (C77): the diner counter.

A serving counter with round corners: a cherry-red laminate top inside a ribbed chrome edge, a
mint enamel body on a black kick with a band of black and white checker round its foot. The
cook's side (-Y) has two doors with cherry pulls either side of an open bay with a shelf; the
customers' side (+Y) is a panel of quilted cream vinyl with cherry buttons in a chrome frame.
On the top, in the middle: a cherry pie on a cake stand, a chrome napkin box, ketchup and
mustard, which leaves a work place either side.

What matters, in order: the red top in its chrome edge over mint and checker (the diner, from
across the room), the quilted panel and the pie (what a player remembers), the two work places.

The origin is the middle of its footprint on the floor: 7.87 x 3.47, top at 3.20. Finished all round.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FF, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-03-v1", "ISLAND03", 3.81
MINT, LAM, CHERRY, VINYL, PLINTH, CRUST, MUSTARD = (H.X[i] for i in range(7))
TOP, HX, HY = 3.20, 3.90, 1.70                                   # the top's height and half its size
BX, BY = 3.55, 1.35                                              # half the body's size
BAND = (0.34, 0.80)                                              # the checker band
BAY = (0.80, 2.72, 0.80)                                         # the open bay: floor, roof, half its width
SHELF = 1.86                                                     # the top of the bay's shelf
QUILT = (3.10, 0.94, 2.84)                                       # the vinyl panel: half its width, bottom, top
PIE = (0.0, 0.42)
ATTACH = {"Work1": dict(at=(-2.40, 0.0, TOP), yaw=0.0, note="the work place left of the middle; 3.0 x 3.2 clear"),
          "Work2": dict(at=(2.40, 0.0, TOP), yaw=0.0, note="the work place right of the middle; 3.0 x 3.2 clear"),
          "Shelf": dict(at=(0.0, -0.45, BAY[0]), yaw=0.0, note="the floor of the open bay; 1.6 wide, 1.9 deep, 0.95 clear"),
          "Shelf2": dict(at=(0.0, -0.45, SHELF), yaw=0.0, note="the bay's shelf; 1.6 wide, 1.9 deep, 0.85 clear")}
WEIGHTS = {"Top": 1.2, "Edge": 1.1, "Body": 1.0, "Quilt": 1.3, "Door": 1.2, "Band": 1.1, "Kick": 0.3, "Pie": 1.5, "Stand": 0.9, "BayShelf": 0.5}
INFO = dict(tier=3, name="Diner counter", category="island", slot="8.0 x 3.6; top at 3.20",
            notes="7.87 x 3.47, finished all round; the doors face -Y (they do not open), the quilted panel faces +Y.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.15, -0.6, 1.3)), ("back", (0.5, 1.0, 0.35)), ("end", (1.0, -0.12, 0.3))]


def squeeze(x, y, z, h=0.62):
    k = h / 0.68
    return lathe(UP, x, y, [(0.0, z), (0.11, z), (0.12, z + 0.44 * k), (0.07, z + 0.52 * k), (0.03, z + 0.68 * k), (0.0, z + 0.68 * k)], sides=10)


def make():
    c = H.Asset(MOD)
    add = c.add
    mint, lam, cherry = c.t(MINT, 0.40, 0.95), c.t(LAM, 0.45, 0.90), c.t(CHERRY, 0.45, 0.95)
    chrome, white, black = c.t(H.STEEL, 0.45, 1.0), c.t(VINYL, 0.50, 0.98), c.t(PLINTH, 0.25, 0.70)

    # the top: red laminate with round corners, in a ribbed chrome edge that stands a little proud of it
    add("Top", lam, chamfer(prism(UP, kit.rrect(0, 0, 2 * HX, 2 * HY, 0.55, 8), 3.07, TOP), width=0.025))
    add("Edge", chrome, H.ring(UP, kit.rrect(0, 0, 2 * HX + 0.07, 2 * HY + 0.07, 0.585, 8), kit.rrect(0, 0, 2 * BX - 0.20, 2 * BY - 0.20, 0.25, 8), 2.94, 3.11))
    # the body: mint enamel with an open bay in the cook's side; a checker band round its foot, a black kick
    body = c.body("Body", chamfer(prism(UP, kit.rrect(0, 0, 2 * BX, 2 * BY, 0.32, 6), 0.30, 3.085), width=0.03), mint, floor=white)
    body.pocket(FA, BY, rect(0, (BAY[0] - 0.03 + BAY[1]) / 2, 2 * BAY[2], BAY[1] - BAY[0] + 0.03), depth=2.0)
    add("Band", white, prism(UP, kit.rrect(0, 0, 2 * BX + 0.06, 2 * BY + 0.06, 0.35, 6), 0.32, BAND[1]))
    add("Kick", black, prism(UP, kit.rrect(0, 0, 2 * BX - 0.26, 2 * BY - 0.26, 0.22, 4), 0.0, 0.345))
    add("BayShelf", white, box(-BAY[2] - 0.03, BAY[2] + 0.03, -BY + 0.05, -BY + 2.02, SHELF - 0.06, SHELF, e=0.0))
    # two doors on the cook's side, each with a cherry pull on chrome posts
    f = BY + 0.045                                                       # the doors' front, as a depth towards -Y
    for sx in (-1, 1):
        add("Door", mint, chamfer(box(sx * 2.06 - 1.04, sx * 2.06 + 1.04, -f, -BY + 0.03, 0.92, 2.86, e=0.0), width=0.025))
        px = sx * 1.26
        for pz in (2.02, 2.52):
            add("Post", chrome, lathe(FA, px, pz, [(0.052, f - 0.005), (0.038, f + 0.08), (0.0, f + 0.08)], sides=8))
        add("Pull", cherry, v1.rod((px, -f - 0.07, 1.92), (px, -f - 0.07, 2.62), 0.044, sides=8))
    # the customers' side: a quilted vinyl panel
    add("Quilt", white, chamfer(box(-QUILT[0], QUILT[0], BY - 0.03, BY + 0.07, QUILT[1], QUILT[2], e=0.0), width=0.03))

    # on the top, in the middle: a cherry pie on a cake stand, a napkin box, ketchup and mustard
    px, py = PIE
    add("Stand", white, lathe(UP, px, py, [(0.0, TOP - 0.01), (0.30, TOP - 0.01), (0.30, TOP + 0.03), (0.07, TOP + 0.08), (0.07, TOP + 0.26), (0.62, TOP + 0.33), (0.62, TOP + 0.37), (0.0, TOP + 0.37)], sides=24))
    add("Pie", c.t(CRUST, 0.5, 0.95), lathe(UP, px, py, [(0.0, TOP + 0.36), (0.47, TOP + 0.36), (0.53, TOP + 0.48), (0.49, TOP + 0.505), (0.41, TOP + 0.48), (0.0, TOP + 0.56)], sides=24))
    add("Napkins", chrome, chamfer(box(-0.24, 0.24, -1.06, -0.74, TOP - 0.01, TOP + 0.50, e=0.0), width=0.03))
    add("NapkinTip", c.t(VINYL, 0.7, 1.0), prism(FA, [(-0.15, TOP + 0.26), (0.15, TOP + 0.26), (0.10, TOP + 0.34), (-0.10, TOP + 0.34)], 1.04, 1.085))
    add("Ketchup", cherry, squeeze(-0.56, -0.86, TOP - 0.01))
    add("Mustard", c.t(MUSTARD, 0.45, 0.95), squeeze(0.56, -0.86, TOP - 0.01))
    return c.done()


def mirror(p, mask):
    """Chrome, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.55, t)
    lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def band(p, mask, z0, z1):
    """A flat upright chrome plate: sky in its upper half, a dark horizon, the floor's glow below."""
    if not mask.any():
        return
    v = np.clip((p.P[mask][:, 2] - z0) / (z1 - z0), 0, 1)
    t = np.where(v > 0.52, 0.72 + 0.28 * (v - 0.52) / 0.48, np.where(v > 0.40, 0.18 + 0.54 * (v - 0.40) / 0.12, 0.62 - 0.44 * v / 0.40))
    lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd, aft = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7), p.facing((0, 1, 0), 0.7)
    side = np.abs(p.N[..., 2]) < 0.5

    # the top: cherry laminate; its edge ribbed chrome
    p.vary(H.part(p, "Top"), 0.02, 1.2, seed=2)
    edge = H.part(p, "Edge")
    band(p, edge & side, 2.94, 3.11)
    mirror(p, edge & ~side)
    if (edge & side).any():
        m = edge & side
        rib = np.abs(((z[m] - 2.94) / 0.0425) % 1.0 - 0.5) < 0.17
        col = p.colour[m]
        col[rib] *= 0.50
        p.colour[m] = col
    # the body: mint, the bay white inside; three chrome speed lines on each end
    body = H.part(p, "Body")
    bay = body & (np.abs(x) < BAY[2] + 0.01) & (y < -BY + 2.02) & (y > -BY + 0.02) & (z < BAY[1] + 0.01)
    p.vary(body & ~bay, 0.02, 1.1, seed=3)
    p.tint(bay, (0.70, 0.80, 0.78), 0.22)
    ends = body & (np.abs(p.N[..., 0]) > 0.8)
    for zk in (1.72, 1.90, 2.08):
        p.fill(ends & (np.abs(z - zk) < 0.036), (0.93, 0.95, 0.98))
        p.tint(ends & (np.abs(z - zk + 0.05) < 0.014), (0.20, 0.30, 0.28), 0.35)
    for sx in (-1, 1):                                                   # the doors: a pressed line
        x0, x1, z0, z1 = sx * 2.06 - 1.04, sx * 2.06 + 1.04, 0.92, 2.86
        m = H.part(p, "Door") & (x > x0 - 0.01) & (x < x1 + 0.01) & fwd
        if m.any():
            d = np.minimum(np.minimum(x[m] - x0, x1 - x[m]), np.minimum(z[m] - z0, z1 - z[m]))
            groove, lip = np.exp(-((d - 0.16) / 0.014) ** 2), np.exp(-((d - 0.192) / 0.012) ** 2)
            col = p.colour[m] * (1 - 0.30 * groove)[:, None]
            p.colour[m] = 1 - (1 - col) * (1 - 0.16 * lip)[:, None]
    # the checker band: two rows, running round the body
    b = H.part(p, "Band") & side
    if b.any():
        P, N = p.P[b], p.N[b]
        u = np.where(np.abs(N[:, 1]) >= np.abs(N[:, 0]), P[:, 0], P[:, 1] + 0.115)
        i, j = np.floor(u / 0.23), np.floor((P[:, 2] - BAND[0]) / 0.23)
        p.colour[b] = np.where(((i + j) % 2 == 0)[:, None], np.array([0.09, 0.09, 0.10]), np.array([0.96, 0.96, 0.93]))
    p.fill(H.part(p, "Band") & up, (0.80, 0.82, 0.86))
    # the quilted panel: cream vinyl in diamonds, a cherry button where the seams cross, a chrome frame
    q = H.part(p, "Quilt")
    qa = q & aft
    if qa.any():
        P = p.P[qa]
        u, v = (P[:, 0] + (P[:, 2] - QUILT[1])) / 0.475, (P[:, 0] - (P[:, 2] - QUILT[1])) / 0.475
        fu, fv = np.abs(u - np.round(u)), np.abs(v - np.round(v))
        d = np.minimum(fu, fv)
        puff = 0.74 + 0.30 * np.clip(d / 0.5, 0, 1) ** 0.5 * 1.42
        col = np.array([0.95, 0.92, 0.84])[None, :] * np.clip(puff, 0, 1.04)[:, None]
        col[(np.hypot(fu, fv) * 0.475 < 0.07)] = np.array([0.80, 0.11, 0.15])
        frame = (np.abs(P[:, 0]) > QUILT[0] - 0.11) | (P[:, 2] < QUILT[1] + 0.11) | (P[:, 2] > QUILT[2] - 0.11)
        p.colour[qa] = np.clip(col, 0, 1)
        m = np.zeros(p.P.shape[:-1], bool)
        m[qa] = frame
        band(p, m, QUILT[1], QUILT[2])
    mirror(p, q & ~aft)
    # the pie: a golden rim, cherry filling under a lattice
    pie = H.part(p, "Pie")
    if pie.any():
        P = p.P[pie]
        r = np.hypot(P[:, 0] - PIE[0], P[:, 1] - PIE[1])
        lat = (np.abs(((P[:, 0] + P[:, 1]) / 0.20) % 1.0 - 0.5) < 0.19) | (np.abs(((P[:, 0] - P[:, 1]) / 0.20) % 1.0 - 0.5) < 0.19)
        crust = np.array([0.90, 0.68, 0.36])[None, :] * (0.92 + 0.14 * jp.noise(P, 0.08, 4))[:, None]
        col = np.where(((r > 0.40) | lat)[:, None], crust, np.array([0.66, 0.07, 0.12])[None, :])
        col[r > 0.47] *= 0.90
        p.colour[pie] = np.clip(col, 0, 1)
    # chrome and what stands on the top
    mirror(p, H.part(p, "Post", "Napkins"))
    band(p, H.part(p, "Napkins") & (fwd | aft), TOP, TOP + 0.50)
    p.fill(H.part(p, "Napkins") & fwd & (np.abs(z - (TOP + 0.25)) < 0.04) & (np.abs(x) < 0.17), (0.10, 0.10, 0.12))
    p.fill(H.part(p, "Ketchup", "Mustard") & (z > TOP + 0.47), (0.93, 0.92, 0.88))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    p.edges(0.02, 0.28, mask=H.part(p, "Post", "Napkins", "Edge"))
