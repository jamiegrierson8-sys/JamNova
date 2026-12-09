"""Island tier 9 (C77): the island of the food laboratory.

A long white slab with round ends that seems to hover: it stands clear of two slim white pylons
on a plate of light, its underside cut away so that only its thin edge shows. A sheet of graphite
glass is let into its top, the two work places marked on it in fine lines of light. Between the
pylons a reactor core, a rod of light in a stack of white rings, runs from a low floating shelf
up to the slab. In the middle of the top a white pod grows a head of green shoots: the food.

What matters, in order: the hovering slab on its two tulip pylons (the silhouette, with the glow
off), the core of light between them (the one glow it is remembered by), the two clear work
places and the pod of shoots between them.

The origin is the middle of its footprint on the floor: 7.9 x 3.5, top at 3.20. Finished all round.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import UP, box, chamfer, jp, kit, lathe, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-09-v1", "ISLAND09", 3.75
SHELL, SEAM, GRAPH, CYAN, HOT, GREEN, METAL, DARK, JAR = (H.X[i] for i in range(9))
NEON = {"A": (60, 228, 250)}
TOP, UNDER = 3.20, 2.86                                          # the slab: its top, its underside
SW, SD, SR = 7.90, 3.50, 0.62                                    # its length, depth, corner radius
GW, GD, GR = 7.20, 2.80, 0.36                                    # the glass let into it
GZ = TOP + 0.008                                                 # the glass's face
PX, PW, PD, PR = 2.95, 0.90, 2.50, 0.42                          # the pylons: where, their plan at the head
SHELF = 1.05                                                     # the shelf's top
WORK = 2.40
MARK = (1.25, 1.10)                                              # half the size of a work place's marks
CORE0, CORE1 = 1.16, 2.60                                        # the rod of light, bottom to top
RINGS = (1.42, 1.74, 2.06, 2.38)
JARS = {"A": (0.62, 0.86, 0.30), "B": (0.97, 0.66, 0.22), "C": (0.95, 0.42, 0.40)}
ATTACH = {"Work1": dict(at=(-WORK, 0.0, GZ), yaw=0.0, note="the work place left of the pod; 2.6 x 2.4 clear"),
          "Work2": dict(at=(WORK, 0.0, GZ), yaw=0.0, note="the work place right of the pod; 2.6 x 2.4 clear"),
          "Shelf": dict(at=(-1.45, 0.0, SHELF), yaw=0.0, note="the floating shelf, left of the core; 1.6 wide, 1.5 deep, 1.6 clear")}
WEIGHTS = {"Top": 1.2, "Top_Glass": 1.4, "Pylon": 1.0, "Shelf": 0.7, "Foot": 0.3, "Neck": 0.2, "Core_Ring": 0.6, "Core_Base": 0.6, "Core_Head": 0.5,
           "Pod": 0.9, "Gel": 0.5, "Sprout": 0.8}
INFO = dict(tier=9, name="Hovering laboratory island", category="island", slot="8.0 x 3.6; top at 3.20",
            notes="7.9 x 3.5, finished all round. ISLAND09_NeonGlowA is the plate of light under the slab, the rod of the core and the line under each pylon. "
                  "Nothing opens.")
VIEWS = [("front left", (-0.7, -1.0, 0.5)), ("front right", (0.8, -1.0, 0.3)), ("above", (-0.15, -0.6, 1.3)), ("back low", (-0.7, 1.0, 0.08)), ("end", (1.0, -0.12, 0.3))]
SPROUTS = [(0.0, 0.0, 0.30), (0.17, 0.04, 0.25), (-0.15, 0.09, 0.27), (0.05, -0.18, 0.24), (-0.08, -0.14, 0.21), (0.10, 0.19, 0.22), (-0.22, -0.05, 0.19),
           (0.26, -0.10, 0.18), (-0.05, 0.25, 0.19), (0.22, 0.20, 0.16), (-0.24, 0.19, 0.16), (0.16, -0.26, 0.16), (-0.19, -0.24, 0.15), (0.31, 0.06, 0.14)]


def jar(x, y, z, r=0.13, h=0.34, sides=12):
    return lathe(UP, x, y, [(0.0, z), (r, z), (r, z + h * 0.80), (r * 0.80, z + h * 0.86), (r * 0.86, z + h * 0.86), (r * 0.86, z + h), (0.0, z + h)], sides=sides)


def make():
    c = H.Asset(MOD)
    add = c.add
    shell, graph, dark = c.t(SHELL, 0.50, 0.97), kit.flat(GRAPH, 0.45), c.t(DARK, 0.30, 0.70)
    metal, cyan, green = kit.flat(METAL, 0.80), kit.flat(CYAN, 0.80), c.t(GREEN, 0.45, 0.95)

    # the slab: round-ended, its underside cut far back so its edge is thin; graphite glass let into its top
    out = kit.rrect(0.0, 0.0, SW, SD, SR, 6)
    k = lambda s: kit.scaled(out, s, about=(0.0, 0.0))
    slab = kit.loft(UP, [(kit.rrect(0.0, 0.0, SW - 0.90, SD - 0.90, SR - 0.20, 6), UNDER), (kit.rrect(0.0, 0.0, SW - 0.16, SD - 0.16, SR - 0.04, 6), 3.02),
                         (out, 3.07), (out, TOP - 0.035), (k(0.992), TOP)])
    top = c.body("Top", slab, shell)
    top.seat("Top_Glass", UP, TOP, kit.rrect(0.0, 0.0, GW, GD, GR, 5), graph, depth=0.03, proud=0.008)
    # the plate of light it hovers on
    add("NeonA_Under", cyan, prism(UP, kit.rrect(0.0, 0.0, SW - 1.30, SD - 1.30, 0.30, 5), 2.79, UNDER + 0.015))

    # two tulip pylons: slim at the floor, opening towards the slab; a dark neck carries the slab, a dark foot stands over a line of light
    for i, sx in enumerate((-1, 1)):
        head = kit.rrect(sx * PX, 0.0, PW, PD, PR, 5)
        s = lambda a, b=None: kit.scaled(head, a, b if b else a, about=(sx * PX, 0.0))
        add("Pylon", shell, kit.loft(UP, [(s(0.66, 0.62), 0.12), (s(0.60, 0.56), 0.50), (s(0.60, 0.58), 1.30), (s(0.72, 0.72), 2.10), (s(0.90, 0.90), 2.55), (s(1.0), 2.74), (s(0.97), 2.80)]))
        add("Neck", dark, prism(UP, s(0.60), 2.79, UNDER + 0.012))
        add("Foot", dark, prism(UP, s(0.52, 0.50), 0.0, 0.13))
        add("NeonA_Foot", cyan, prism(UP, s(0.57, 0.54), 0.035, 0.085))

    # the shelf that floats between them
    add("Shelf", shell, chamfer(box(-PX, PX, -0.80, 0.80, SHELF - 0.11, SHELF, e=0.0), width=0.025))
    # the core: a rod of light in a stack of white rings, from a foot on the floor through the shelf to the slab
    add("Core_Base", shell, lathe(UP, 0.0, 0.0, [(0.50, 0.0), (0.50, 0.07), (0.26, 0.26), (0.22, SHELF - 0.10), (0.0, SHELF - 0.10)], sides=16))
    add("Core_Base", shell, lathe(UP, 0.0, 0.0, [(0.46, SHELF - 0.01), (0.46, SHELF + 0.07), (0.30, SHELF + 0.15), (0.0, SHELF + 0.15)], sides=16))
    add("NeonA_Core", cyan, lathe(UP, 0.0, 0.0, [(0.17, CORE0), (0.17, CORE1), (0.0, CORE1)], sides=12))
    for zr in RINGS:
        add("Core_Ring", shell, lathe(UP, 0.0, 0.0, [(0.0, zr - 0.035), (0.33, zr - 0.035), (0.36, zr), (0.33, zr + 0.035), (0.0, zr + 0.035)], sides=16))
    add("Core_Head", shell, lathe(UP, 0.0, 0.0, [(0.0, CORE1 - 0.02), (0.30, CORE1 - 0.02), (0.46, CORE1 + 0.08), (0.46, 2.80), (0.0, 2.80)], sides=16))
    add("Neck", dark, lathe(UP, 0.0, 0.0, [(0.34, 2.79), (0.34, UNDER + 0.012), (0.0, UNDER + 0.012)], sides=16))
    # on the shelf, right of the core: two canisters and three specimen jars
    add("CanA", metal, lathe(UP, 1.30, 0.20, [(0.0, SHELF - 0.01), (0.21, SHELF - 0.01), (0.21, SHELF + 0.50), (0.17, SHELF + 0.54), (0.17, SHELF + 0.61), (0.0, SHELF + 0.61)], sides=14))
    add("CanB", metal, lathe(UP, 1.84, 0.30, [(0.0, SHELF - 0.01), (0.19, SHELF - 0.01), (0.19, SHELF + 0.33), (0.15, SHELF + 0.37), (0.15, SHELF + 0.43), (0.0, SHELF + 0.43)], sides=14))
    for i, kk in enumerate("ABC"):
        add(f"Jar{kk}", kit.flat(JAR, 0.80), jar(1.22 + i * 0.36, -0.36 - 0.06 * (i % 2), SHELF - 0.01))

    # on the top, between the work places: a white pod of nutrient gel with a head of green shoots
    z = TOP - 0.01
    add("Pod", shell, lathe(UP, 0.0, 0.0, [(0.0, z), (0.30, z), (0.46, z + 0.10), (0.50, z + 0.23), (0.44, z + 0.23), (0.42, z + 0.17), (0.0, z + 0.17)], sides=18))
    add("Gel", kit.flat(GRAPH, 0.6), lathe(UP, 0.0, 0.0, [(0.425, z + 0.16), (0.425, z + 0.195), (0.0, z + 0.195)], sides=18))
    for i, (dx, dy, h) in enumerate(SPROUTS):
        z0 = z + 0.185
        lean = 0.18 * math.hypot(dx, dy) / 0.3
        a = math.atan2(dy, dx)
        fr = H.Frame((dx, dy, z0), (lean * math.cos(a), lean * math.sin(a), 1.0))
        add("Sprout", green, lathe(fr, 0, 0, [(0.014, 0.0), (0.014, h * 0.55), (0.058, h * 0.80), (0.0, h)], sides=5))
    return c.done()


def gloss(p, mask, seed=3):
    """White gloss: even, with a soft band of the room's light across it."""
    p.vary(mask, 0.010, 1.4, seed=seed)
    p.sheen(mask, (0.25, 0.0, 1.0), 2.0, 0.55, amount=0.08)


def glassy(p, mask, axis=(0.8, 1.0, 0.0), period=2.9, base=(0.050, 0.060, 0.078)):
    """Graphite glass: near black, slanted streaks of the room across it (the counters' own)."""
    if not mask.any():
        return
    P = p.P[mask]
    t = (P[:, 0] * axis[0] + P[:, 1] * axis[1] + P[:, 2] * axis[2]) % period
    streak = np.clip(1 - np.abs(t - 1.0) / 0.50, 0, 1) * 0.075 + np.clip(1 - np.abs(t - 1.85) / 0.12, 0, 1) * 0.065
    p.colour[mask] = np.clip(np.array(base)[None, :] + streak[:, None] * np.array([0.75, 0.90, 1.0]), 0, 1)


def shade(p, occlusion=0.62, light=0.14, edge=0.07):
    """Light and shadow, the shadow cool and clean (the shared shade turns white lilac)."""
    p.occlude(occlusion, tint=(0.40, 0.47, 0.55))
    p.light(amount=light)
    p.edges(0.02, edge)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    nx, nz = p.N[..., 0], p.N[..., 2]
    up, upright = nz > 0.7, np.abs(nz) < 0.5
    cyan, line = np.array([0.24, 0.90, 0.99]), (0.40, 0.94, 1.0)
    slab, glass, pylon, shelf = H.part(p, "Top"), H.part(p, "Top_Glass"), H.part(p, "Pylon"), H.part(p, "Shelf")
    core = H.part(p, "Core_Base", "Core_Ring", "Core_Head")
    white = slab | pylon | shelf | core | H.part(p, "Pod")

    gloss(p, white)
    glassy(p, glass)
    tray = shelf & up & (np.abs(x) < PX - 0.50) & (np.abs(y) < 0.68)          # a sheet of the same glass lies in the shelf
    glassy(p, tray, period=2.3)
    for zs in (0.50, 2.55):                                                    # two fine seams round each pylon
        jp.seam(p, pylon, z, zs, width=0.008, depth=0.16)
    p.fill(H.part(p, "Foot", "Neck"), (0.09, 0.11, 0.13))
    steel = H.part(p, "CanA", "CanB")
    p.fill(steel, (0.84, 0.87, 0.90))
    for kk, (z0, z1, col) in (("A", (SHELF + 0.22, SHELF + 0.34, (0.30, 0.74, 0.92))), ("B", (SHELF + 0.13, SHELF + 0.23, JARS["A"]))):
        can = H.part(p, f"Can{kk}")
        p.fill(can & (z > z0) & (z < z1) & upright, col)
        p.fill(can & (z > SHELF + (0.52 if kk == "A" else 0.35)), (0.95, 0.96, 0.97))
    for kk, col in JARS.items():
        j = H.part(p, f"Jar{kk}")
        p.fill(j & (z < SHELF + 0.34 * 0.62), col)                            # what is in the jar
        p.fill(j & (z > SHELF + 0.34 * 0.78), (0.96, 0.97, 0.98))             # its cap
    p.fill(H.part(p, "Gel"), (0.07, 0.20, 0.24))
    sprout = H.part(p, "Sprout")
    if sprout.any():                                                          # pale stems, fresh green heads, each a shade of its own
        P = p.P[sprout]
        h = np.clip((P[:, 2] - (TOP + 0.18)) / 0.22, 0, 1)
        kq = np.floor(P[:, 0] * 9.0) + 7 * np.floor(P[:, 1] * 9.0)
        tone = 0.90 + 0.20 * ((np.sin(kq * 12.9898) * 43758.5453) % 1.0)
        col = np.array([0.80, 0.92, 0.62])[None, :] * (1 - h[:, None]) + np.array([0.36, 0.78, 0.26])[None, :] * h[:, None]
        p.colour[sprout] = np.clip(col * tone[:, None], 0, 1)
    H.jobs(p, c, "colour")

    shade(p)
    p.edges(0.016, 0.25, mask=steel)

    # light, painted: a hairline round the slab's edge, the marks of the two work places, a halo round the pod, a line up each pylon and along the shelf
    p.fill(slab & upright & (np.abs(z - 3.105) < 0.013), line)
    face = glass & up
    if face.any():
        P = p.P[face]
        col = p.colour[face]
        on = np.zeros(len(P), bool)
        hx, hy = MARK
        for cx in (-WORK, WORK):
            u, v = np.abs(P[:, 0] - cx), np.abs(P[:, 1])
            corner = ((np.abs(u - hx) < 0.016) & (v > hy - 0.34) & (v < hy + 0.016)) | ((np.abs(v - hy) < 0.016) & (u > hx - 0.34) & (u < hx + 0.016))
            cross = ((u < 0.014) & (v < 0.12)) | ((v < 0.014) & (u < 0.12))
            d = np.hypot(P[:, 0] - cx, P[:, 1])
            ang = np.degrees(np.arctan2(P[:, 1], P[:, 0] - cx)) % 30.0
            dial = (np.abs(d - 0.62) < 0.013) & (ang < 20.0)
            on |= corner | cross | dial
            col += (np.exp(-((d - 0.62) / 0.10) ** 2) * 0.10)[:, None] * cyan[None, :]
        d = np.hypot(P[:, 0], P[:, 1])
        halo = np.exp(-((d - 0.56) / 0.16) ** 2) * 0.55
        col = col * (1 - halo[:, None]) + halo[:, None] * cyan[None, :]
        on |= np.abs(d - 0.60) < 0.022
        col[on] = np.array(line)
        p.colour[face] = np.clip(col, 0, 1)
    end = pylon & (np.abs(nx) > 0.8) & (np.abs(x) > PX) & (np.abs(y) < 0.016) & (z > 0.62) & (z < 2.42)
    p.fill(end, line)
    p.fill(shelf & upright & (np.abs(z - (SHELF - 0.055)) < 0.014) & (np.abs(x) < PX - 0.45), line)
    foot = H.part(p, "Foot")
    p.fill(foot & upright, tuple(cyan), 0.55)

    neon = H.part(p, "NeonA_Under", "NeonA_Core", "NeonA_Foot")
    rest = ~neon
    p.spill(H.part(p, "NeonA_Core"), (0.30, 0.90, 1.0), radius=1.3, amount=0.60, onto=rest & (core | shelf | steel | H.part(p, "Jar*")), points=300)
    p.spill(H.part(p, "NeonA_Core"), (0.30, 0.90, 1.0), radius=2.6, amount=0.22, onto=rest & pylon & (np.abs(x) < PX), points=200)
    p.spill(H.part(p, "NeonA_Under"), (0.30, 0.90, 1.0), radius=0.55, amount=0.55, onto=rest & (slab | pylon | core | H.part(p, "Neck")), points=500)
    p.spill(H.part(p, "NeonA_Foot"), (0.30, 0.90, 1.0), radius=0.45, amount=0.50, onto=rest & (pylon | foot), points=200)
