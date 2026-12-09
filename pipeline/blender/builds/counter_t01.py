"""Counter set tier 1 (C77): the hand-me-down kitchen units.

Six modules in one asset, each its own mesh, sharing one texture: cream carcasses, butter-cream
slab doors with a routed line and round wooden knobs, a pine-effect laminate worktop with a
rolled front edge, a dark kickboard and two rows of mint and white tiles along the wall.

    Straight  x = 0    a two-door cupboard
    Drawers   x = 6    a bank of three drawers (one knob has been replaced with a red one)
    Sink      x = 12   a pressed steel sink top with a bowl, a ribbed drainer and two pillar taps
    Prep      x = 18   a drawer over two doors; a butcher's block let into the worktop
    Corner    x = 24   2.6 x 2.6, the inside corner of an L
    End       x = 30   1.3 wide, open shelves with cookbooks, a bowl and tea towels

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a peg rail with a gingham tea towel, drawn apart at x = -5 at the height it hangs.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-01-v1", "COUNTER01", 4.9
CREAM, DOOR, LAM, MINT, TILE, PLINTH, RED, BLUE, MUSTARD = (H.X[i] for i in range(9))
TOP, UNDER, NOSE = 3.20, 3.02, -2.66                             # the worktop's top and underside, its rolled edge
FACE, FRONT = -2.50, -2.57                                       # the carcass's front, the doors' front
F0, F1 = 0.44, 2.94                                              # the fronts, bottom to top
WALL = 4.02                                                      # the top of the tiles
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
BOWL = (X["Sink"] - 0.72, -1.28, 2.0, 1.7)                       # the sink's bowl: middle, width, depth
BLOCK = (X["Prep"], -1.33, 2.9, 1.9)                             # the butcher's block
CL = X["Corner"] - 1.3                                           # the corner's second wall
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(BLOCK[0], BLOCK[1], TOP + 0.016), yaw=0.0, note="COUNTER01_Prep: a chopping board (2.6 x 1.7), on the butcher's block"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], 2.40), yaw=0.0, note="COUNTER01_Sink: the bowl's floor (1.95 x 1.65 inside)"),
          "Drainer": dict(at=(X["Sink"] + 1.15, -1.35, TOP), yaw=0.0, note="COUNTER01_Sink: the ribbed drainer (1.4 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.35, TOP), yaw=0.0, note="COUNTER01_Straight: the middle of its worktop")}
WEIGHTS = {"*_Top": 1.25, "*_Door": 1.25, "*_Block": 1.2, "*_Upstand*": 1.1, "*_Knob*": 1.0, "End_Side": 0.9, "End_Carcass": 0.7, "*_Side": 0.5,
           "*_Carcass": 0.3, "*_Plinth": 0.3, "Towel": 1.3}
INFO = dict(tier=1, name="Hand-me-down kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "The main mesh COUNTER01 is a peg rail with a tea towel, drawn 5 studs to the left of the origin at wall height: place it by hand.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]


def worktop(x0, x1):
    """The laminate top: square at the back, rolled over at the front."""
    pts = [(0.0, UNDER), (0.0, TOP)]
    for i in range(7):
        a = math.radians(90 + 180 * i / 6)
        pts.append((NOSE + 0.09 + 0.09 * math.cos(a), (TOP + UNDER) / 2 + 0.09 * math.sin(a)))
    return prism(FX, pts, x0, x1)


def gingham(p, mask, a, b, pitch=0.14):
    """The first chair's red gingham, on the texels of `mask`, woven along coordinates a and b."""
    if not mask.any():
        return
    P = p.P[mask]
    u = (np.floor(P[:, a] / pitch + 0.25) % 2).astype(bool)
    v = (np.floor(P[:, b] / pitch) % 2).astype(bool)
    cream, pink, red = np.array([0.97, 0.94, 0.86]), np.array([0.93, 0.50, 0.44]), np.array([0.80, 0.16, 0.14])
    col = np.where((u & v)[:, None], red, np.where((u | v)[:, None], pink, cream))
    p.colour[mask] = np.clip(col * (0.94 + 0.10 * jp.noise(P * np.array([1.0, 6.0, 1.0]), 0.02, 3))[:, None], 0, 1)


def mirror(p, mask):
    """Chrome, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.55, t)
    lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def make():
    c = H.Asset(MOD)
    add = c.add
    cream, cream_in, door = c.t(CREAM, 0.40, 0.95), c.t(CREAM, 0.25, 0.80), c.t(DOOR, 0.40, 0.95)
    lam, plinth, tile = c.t(LAM, 0.45, 0.90), c.t(PLINTH, 0.25, 0.70), c.t(TILE, 0.55, 0.98)
    wood, chrome, steel = c.t(H.OAK, 0.40, 0.95), c.t(H.STEEL, 0.45, 1.0), c.t(H.ALU, 0.45, 0.95)
    c.fronts, c.walls = [], []

    def shell(L, cx, w, top=True, carcass=True):
        """What every module has: kickboard, carcass, two finished sides, worktop, tiles."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Plinth", plinth, box(x0 + 0.02, x1 - 0.02, -2.34, -0.03, 0.0, 0.36, e=0.0))
        if carcass:
            add(f"{L}_Carcass", cream, box(x0 + 0.012, x1 - 0.012, FACE, -0.012, 0.34, UNDER + 0.01, e=0.0))
        for xa, xb in ((x0 + 0.004, x0 + 0.044), (x1 - 0.044, x1 - 0.004)):
            add(f"{L}_Side", cream, box(xa, xb, FACE - 0.006, -0.006, 0.33, UNDER + 0.006, e=0.0))
        if top:
            add(f"{L}_Top", lam, worktop(x0, x1))
        add(f"{L}_Upstand", tile, chamfer(box(x0 + 0.003, x1 - 0.003, -0.144, -0.004, TOP - 0.01, WALL, e=0.0), width=0.02))
        n = 10 if w > 3 else 4
        c.walls.append((f"{L}_Upstand", 0, x0, w / n))
        return x0, x1

    def front(L, x0, x1, z0, z1, knobs, inset=0.20, red=None):
        add(f"{L}_Door", door, chamfer(box(x0, x1, FRONT, FACE + 0.006, z0, z1, e=0.0), width=0.025))
        c.fronts.append((L, x0, x1, z0, z1, inset))
        for i, (kx, kz) in enumerate(knobs):
            name, paint = (f"{L}_KnobRed", c.t(RED, 0.45, 0.95)) if red == i else (f"{L}_Knob", wood)
            add(name, paint, lathe(FA, kx, kz, [(0.05, -FRONT - 0.005), (0.05, -FRONT + 0.05), (0.095, -FRONT + 0.08), (0.095, -FRONT + 0.125), (0.06, -FRONT + 0.15), (0.0, -FRONT + 0.15)], sides=10))

    def doors(L, cx, z0, z1):
        front(L, cx - 1.95, cx - 0.03, z0, z1, [(cx - 0.26, z1 - 0.45)])
        front(L, cx + 0.03, cx + 1.95, z0, z1, [(cx + 0.26, z1 - 0.45)])

    # Straight: two doors
    cx = X["Straight"]
    shell("Straight", cx, 4.0)
    doors("Straight", cx, F0, F1)

    # Drawers: a shallow drawer over two deep ones
    cx = X["Drawers"]
    shell("Drawers", cx, 4.0)
    for i, (z0, z1) in enumerate(((2.32, F1), (1.38, 2.27), (F0, 1.33))):
        front("Drawers", cx - 1.95, cx + 1.95, z0, z1, [(cx - 1.0, (z0 + z1) / 2), (cx + 1.0, (z0 + z1) / 2)], inset=0.14, red=1 if i == 1 else None)

    # Sink: one pressed steel top, the bowl cut through it and into the carcass; a drainer; two pillar taps
    cx = X["Sink"]
    x0, x1 = shell("Sink", cx, 4.0, top=False, carcass=False)
    bx, by, bw, bd = BOWL
    top = c.body("Sink_Top", worktop(x0, x1), steel, floor=steel)
    top.pocket(UP, TOP, kit.rrect(bx, by, bw, bd, 0.22, 4), depth=0.30)
    body = c.body("Sink_Carcass", box(x0 + 0.012, x1 - 0.012, FACE, -0.012, 0.34, UNDER + 0.01, e=0.0), cream, floor=steel)
    body.pocket(UP, UNDER + 0.01, kit.rrect(bx, by, bw - 0.03, bd - 0.03, 0.21, 4), depth=0.66)
    add("Sink_Plug", chrome, lathe(UP, bx, by, [(0.14, 2.36), (0.14, 2.39), (0.0, 2.39)], sides=12))
    for i, tx in enumerate((bx - 0.45, bx + 0.45)):
        add("Sink_Tap", chrome, lathe(UP, tx, -0.30, [(0.105, TOP - 0.01), (0.105, TOP + 0.05), (0.062, TOP + 0.10), (0.062, TOP + 0.54), (0.0, TOP + 0.54)], sides=10))
        add("Sink_Tap", chrome, v1.rod((tx, -0.30, TOP + 0.40), (tx, -0.78, TOP + 0.36), 0.05, sides=8))
        add("Sink_Tap", chrome, lathe(Frame((tx, -0.75, TOP + 0.39), (0, 0, -1)), 0, 0, [(0.052, 0.0), (0.06, 0.15), (0.0, 0.15)], sides=8))
        add("Sink_TapHead", chrome, lathe(UP, tx, -0.30, [(0.03, TOP + 0.52), (0.09, TOP + 0.56), (0.09, TOP + 0.62), (0.05, TOP + 0.65), (0.0, TOP + 0.65)], sides=10))
        add("Sink_Tap", chrome, v1.rod((tx - 0.15, -0.30, TOP + 0.59), (tx + 0.15, -0.30, TOP + 0.59), 0.028, sides=6))
    doors("Sink", cx, F0, F1)

    # Prep: a drawer over two doors; a butcher's block let into the worktop
    cx = X["Prep"]
    x0, x1 = shell("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", worktop(x0, x1), lam)
    top.seat("Prep_Block", UP, TOP, kit.rrect(BLOCK[0], BLOCK[1], BLOCK[2], BLOCK[3], 0.06, 2), wood, depth=0.06, proud=0.016)
    front("Prep", cx - 1.95, cx + 1.95, 2.32, F1, [(cx - 1.0, 2.63), (cx + 1.0, 2.63)], inset=0.14)
    doors("Prep", cx, F0, 2.27)

    # Corner: a square of worktop in the angle of two walls; plain panels where its neighbours stand
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", plinth, box(x0 + 0.02, x1 - 0.26, -2.34, -0.03, 0.0, 0.36, e=0.0))
    add("Corner_Carcass", cream, box(x0 + 0.012, x1 - 0.012, -2.588, -0.012, 0.34, UNDER + 0.01, e=0.0))
    add("Corner_Side", cream, box(x0 + 0.02, x1 - 0.03, -2.596, -2.556, 0.33, UNDER + 0.006, e=0.0))
    add("Corner_Side", cream, box(x1 - 0.044, x1 - 0.004, -2.59, -0.006, 0.33, UNDER + 0.004, e=0.0))
    add("Corner_Top", lam, box(x0, x1, -2.6, 0.0, UNDER, TOP, e=0.0))
    add("Corner_Post", lam, chamfer(box(x1 - 0.01, x1 + 0.06, NOSE, -2.59, UNDER + 0.01, TOP - 0.004, e=0.0), width=0.02))
    add("Corner_Upstand", tile, chamfer(box(x0 + 0.003, x1 - 0.003, -0.144, -0.004, TOP - 0.01, WALL, e=0.0), width=0.02))
    add("Corner_UpstandL", tile, chamfer(box(x0 + 0.004, x0 + 0.144, -2.597, -0.10, TOP - 0.01, WALL - 0.005, e=0.0), width=0.02))
    c.walls += [("Corner_Upstand", 0, x0, 2.6 / 6), ("Corner_UpstandL", 1, -2.6, 2.6 / 6)]

    # End: open shelves; cookbooks, a mixing bowl, folded tea towels
    cx = X["End"]
    x0, x1 = shell("End", cx, 1.3, carcass=False)
    body = c.body("End_Carcass", box(x0 + 0.012, x1 - 0.012, FACE, -0.012, 0.34, UNDER + 0.01, e=0.0), cream, floor=cream_in)
    body.pocket(FA, -FACE, rect(cx, (F0 + F1) / 2, 1.14, F1 - F0), depth=2.30)
    for z in (1.25, 2.10):
        add("End_Shelf", lam, box(cx - 0.58, cx + 0.58, FACE + 0.03, -0.19, z, z + 0.06, e=0.0))
    for i, (bx0, w, h, d, cell) in enumerate(((-0.50, 0.17, 0.74, 1.30, BLUE), (-0.325, 0.21, 0.66, 1.42, MUSTARD), (-0.11, 0.15, 0.70, 1.36, RED))):
        add(f"End_Book{i + 1}", c.t(cell, 0.40, 0.90), chamfer(box(cx + bx0, cx + bx0 + w, FACE + 0.10, FACE + 0.10 + d, F0 - 0.01, F0 + h, e=0.0), width=0.012))
    z = 1.30
    add("End_Bowl", c.t(MINT, 0.40, 0.95), lathe(UP, cx + 0.04, -1.90, [(0.0, z), (0.24, z), (0.44, z + 0.36), (0.47, z + 0.40), (0.43, z + 0.40), (0.22, z + 0.10), (0.0, z + 0.08)], sides=14))
    for i in range(2):
        add("End_Towels", c.t(H.WHITE, 0.6, 1.0), chamfer(box(cx - 0.40 + 0.03 * i, cx + 0.40 - 0.02 * i, FACE + 0.10 + 0.03 * i, FACE + 0.82, 2.15 + 0.13 * i, 2.29 + 0.13 * i, e=0.0), width=0.03))

    # the main mesh, apart from the modules: a peg rail on the wall and a tea towel
    rx = -5.0
    add("Rail", c.t(H.PINE, 0.45, 0.90), chamfer(box(rx - 0.85, rx + 0.85, -0.10, 0.0, 4.52, 4.84, e=0.0), width=0.03))
    for dx in (-0.55, 0.0, 0.55):
        add("Peg", wood, lathe(FA, rx + dx, 4.68, [(0.055, 0.09), (0.045, 0.30), (0.08, 0.33), (0.08, 0.39), (0.0, 0.41)], sides=10))
    add("Towel", c.t(H.WHITE, 0.6, 1.0), prism(FA, [(rx - 0.36, 3.50), (rx + 0.36, 3.50), (rx + 0.36, 4.36), (rx + 0.13, 4.76), (rx - 0.13, 4.76), (rx - 0.36, 4.36)], 0.092, 0.15))
    add("Towel", c.t(H.WHITE, 0.6, 1.0), prism(FA, [(rx - 0.345, 3.78), (rx + 0.345, 3.78), (rx + 0.345, 4.34), (rx + 0.12, 4.72), (rx - 0.12, 4.72), (rx - 0.345, 4.34)], 0.14, 0.20))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up = p.facing((0, 0, 1), 0.7)

    # laminate: a calm pine print in boards 0.65 wide
    tops = (H.part(p, "*_Top", "Corner_Post", "End_Shelf") & ~H.part(p, "Sink_Top"))
    H.wood(p, tops, axis=0, seed=2, lines=2.2, strength=0.45)
    for yk in (-0.65, -1.30, -1.95):
        jp.seam(p, tops & up, y, yk, width=0.010, depth=0.22)
    # paint: cream carcasses, butter doors with a routed line
    p.vary(H.part(p, "*_Carcass", "*_Side", "*_Door"), 0.02, 1.1, seed=3, warm=0.05)
    for L, x0, x1, z0, z1, inset in c.fronts:
        m = H.part(p, f"{L}_Door") & (x > x0 - 0.01) & (x < x1 + 0.01) & (z > z0 - 0.01) & (z < z1 + 0.01) & p.facing((0, -1, 0), 0.7)
        if m.any():
            d = np.minimum(np.minimum(x[m] - x0, x1 - x[m]), np.minimum(z[m] - z0, z1 - z[m]))
            groove, lip = np.exp(-((d - inset) / 0.014) ** 2), np.exp(-((d - inset - 0.032) / 0.012) ** 2)
            col = p.colour[m] * (1 - 0.34 * groove)[:, None]
            p.colour[m] = 1 - (1 - col) * (1 - 0.12 * lip)[:, None]
    inside = H.part(p, "End_Carcass") & (np.abs(x - X["End"]) < 0.58) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > FACE + 0.02)
    p.tint(inside, (0.80, 0.70, 0.52), 0.25)
    # tiles: mint and white, two rows
    white, mint, grout = np.array([0.95, 0.95, 0.91]), np.array([0.63, 0.85, 0.75]), np.array([0.78, 0.77, 0.71])
    for group, axis, u0, pitch in c.walls:
        m = H.part(p, group) & (z > TOP) & (z < WALL - 0.02) & p.facing((0, -1, 0) if axis == 0 else (1, 0, 0), 0.7)
        if not m.any():
            continue
        u, v = (p.P[m][:, axis] - u0) / pitch, (z[m] - TOP) / 0.40
        i, j = np.floor(u), np.floor(v)
        fu, fv = u - i, v - j
        col = np.where(((i + j) % 2 == 0)[:, None], mint, white)
        col = col * (0.97 + 0.05 * fv + 0.03 * np.sin(i * 12.9898 + j * 78.233))[:, None]
        line = (np.minimum(fu, 1 - fu) * pitch < 0.016) | (np.minimum(fv, 1 - fv) * 0.40 < 0.016)
        p.colour[m] = np.clip(np.where(line[:, None], grout, col), 0, 1)
    # the steel sink top: brushed, the bowl darker as it deepens, a ribbed drainer, the plughole
    bx, by, bw, bd = BOWL
    bowl = (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01)
    steel = H.part(p, "Sink_Top") | (H.part(p, "Sink_Carcass") & bowl & (z > 2.3))
    p.fill(steel, (0.80, 0.82, 0.85))
    jp.brushed(p, steel, axis=0, amount=0.07)
    deep = steel & bowl & (z < TOP - 0.01)
    if deep.any():
        p.colour[deep] = p.colour[deep] * (0.74 + 0.26 * np.clip((z[deep] - 2.37) / 0.83, 0, 1))[:, None]
    drain = H.part(p, "Sink_Top") & up & (x > X["Sink"] + 0.45) & (x < X["Sink"] + 1.85) & (y > -2.20) & (y < -0.50)
    jp.ribs(p, drain, axis=1, pitch=0.17, colour=(0.50, 0.53, 0.58), amount=0.55)
    mirror(p, H.part(p, "Sink_Tap", "Sink_TapHead", "Sink_Plug"))
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.075 ** 2), (0.10, 0.10, 0.12))
    head = H.part(p, "Sink_TapHead") & up & (z > TOP + 0.64)
    p.fill(head & (x < bx), (0.82, 0.16, 0.14))
    p.fill(head & (x > bx), (0.16, 0.38, 0.78))
    # the butcher's block: end grain in small squares
    block = H.part(p, "Prep_Block")
    if block.any():
        P = p.P[block]
        i, j = np.floor(P[:, 0] / 0.24), np.floor(P[:, 1] / 0.24 + 0.5 * (np.floor(P[:, 0] / 0.24) % 2))
        tone = 0.86 + 0.20 * (np.sin(i * 12.9898 + j * 78.233) * 43758.5453 % 1.0)
        fu, fv = P[:, 0] / 0.24 - i, (P[:, 1] / 0.24 + 0.5 * (i % 2)) % 1.0
        line = (np.minimum(fu, 1 - fu) < 0.035) | (np.minimum(fv, 1 - fv) < 0.035)
        col = np.array([0.84, 0.63, 0.38])[None, :] * tone[:, None] * (0.95 + 0.10 * jp.noise(P, 0.04, 5))[:, None]
        p.colour[block] = np.clip(np.where(line[:, None], col * 0.80, col), 0, 1)
    # knobs, pegs and the rail: wood
    H.wood(p, H.part(p, "Rail"), axis=0, seed=4, lines=2.4, strength=0.45)
    # what stands on the end shelves: books with pale page edges and a band on the spine, gingham
    books = H.part(p, "End_Book1", "End_Book2", "End_Book3")
    p.fill(books & (up | p.facing((0, 1, 0), 0.7)), (0.93, 0.90, 0.80))
    p.tint(books & p.facing((0, -1, 0), 0.7) & (z > F0 + 0.42) & (z < F0 + 0.54), (0.97, 0.94, 0.84), 0.85)
    gingham(p, H.part(p, "End_Towels"), 0, 1)
    gingham(p, H.part(p, "Towel"), 0, 2)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    p.edges(0.02, 0.28, mask=H.part(p, "Sink_Tap", "Sink_TapHead"))
