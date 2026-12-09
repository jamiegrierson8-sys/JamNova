"""Counter set tier 3 (C77): the diner kitchen's units.

Six modules in one asset, each its own mesh, sharing one texture: white enamel carcasses, mint
pressed-steel doors with cherry-red bar pulls on chrome posts, a cherry-red laminate worktop with
a ribbed chrome edge, a black kickboard and two rows of black and white tiles under a cherry cap.

    Straight  x = 0    a two-door cupboard
    Drawers   x = 6    a bank of three drawers
    Sink      x = 12   a pressed steel sink top with a bowl, a ribbed drainer and two pillar taps; a louvred panel over two doors
    Prep      x = 18   a drawer over two doors; a maple block let into the worktop
    Corner    x = 24   2.6 x 2.6, the inside corner of an L
    End       x = 30   1.3 wide, open shelves with squeeze bottles, a napkin box, plates and towels

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a wall sign, a cherry arrow that says EAT in a row of lamps, drawn apart at x = -5 at the
height it hangs.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-03-v1", "COUNTER03", 5.6
CARCASS, DOOR, LAM, CHERRY, TILE, PLINTH, MUSTARD, BULB = (H.X[i] for i in range(8))
TOP, UNDER, NOSE = 3.20, 3.02, -2.66                             # the worktop's top and underside, its rolled edge
FACE, FRONT = -2.50, -2.57                                       # the carcass's front, the doors' front
F0, F1 = 0.44, 2.94                                              # the fronts, bottom to top
WALL, ROW = 4.02, 0.38                                           # the top of the tiles, a tile's height
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
BOWL = (X["Sink"] - 0.72, -1.28, 2.0, 1.7)                       # the sink's bowl: middle, width, depth
BLOCK = (X["Prep"], -1.06, 2.9, 1.6)                             # the maple block
CL = X["Corner"] - 1.3                                           # the corner's second wall
SIGN = (-5.0, 5.0)                                               # the sign's middle
ARROW = [(-1.05, -0.36), (0.55, -0.36), (0.55, -0.56), (1.10, 0.0), (0.55, 0.56), (0.55, 0.36), (-1.05, 0.36)]
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(BLOCK[0], BLOCK[1], TOP + 0.016), yaw=0.0, note="COUNTER03_Prep: a chopping board (2.6 x 1.7), on the maple block"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], 2.40), yaw=0.0, note="COUNTER03_Sink: the bowl's floor (1.95 x 1.65 inside)"),
          "Drainer": dict(at=(X["Sink"] + 1.15, -1.35, TOP), yaw=0.0, note="COUNTER03_Sink: the ribbed drainer (1.4 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.35, TOP), yaw=0.0, note="COUNTER03_Straight: the middle of its worktop")}
WEIGHTS = {"*_Top*": 1.3, "*_Door": 1.3, "*_Block": 1.2, "Sink_Bowl": 0.9, "*Back": 0.2, "*_Upstand*": 1.0, "End_Carcass": 0.8, "*_Carcass": 0.45, "*_Plinth": 0.25,
           "Sign": 1.5, "SignBack": 0.5}
INFO = dict(tier=3, name="Diner kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "The main mesh COUNTER03 is a wall sign (an arrow that says EAT), 2.3 x 1.2, drawn 5 studs to the left of the origin with its middle 5.0 above the floor.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]


def nose(x0, x1, back=-1.95):
    """The front of a worktop from `back` forward, rolled over at its edge."""
    pts = [(back, UNDER), (back, TOP)]
    for i in range(7):
        a = math.radians(90 + 180 * i / 6)
        pts.append((NOSE + 0.09 + 0.09 * math.cos(a), (TOP + UNDER) / 2 + 0.09 * math.sin(a)))
    pts.append((FACE, UNDER))                                    # so that the part of the underside that lies on the carcass is a face of its own, and goes
    return prism(FX, pts, x0, x1)


def squeeze(x, y, z, h=0.62):
    k = h / 0.68
    return lathe(UP, x, y, [(0.0, z), (0.11, z), (0.12, z + 0.44 * k), (0.07, z + 0.52 * k), (0.03, z + 0.68 * k), (0.0, z + 0.68 * k)], sides=10)


def mirror(p, mask):
    """Chrome, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n = p.N[mask]
    t = np.clip(0.50 + 0.55 * n[:, 2] - 0.20 * np.abs(n[:, 0]) + 0.12 * (-n[:, 1]), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.55, t)
    lo, hi = np.array([0.30, 0.33, 0.38]), np.array([0.97, 0.98, 1.0])
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def check(p, mask, a, b, pa, pb, a0=0.0, b0=0.0, dark=(0.09, 0.09, 0.10), light=(0.96, 0.96, 0.93)):
    """Black and white squares on the texels of `mask`, along coordinates a and b."""
    if not mask.any():
        return
    P = p.P[mask]
    i, j = np.floor((P[:, a] - a0) / pa), np.floor((P[:, b] - b0) / pb)
    p.colour[mask] = np.where(((i + j) % 2 == 0)[:, None], np.array(dark), np.array(light))


def make():
    c = H.Asset(MOD)
    add = c.add
    white, white_in, door = c.t(CARCASS, 0.40, 0.95), c.t(CARCASS, 0.25, 0.80), c.t(DOOR, 0.40, 0.95)
    lam, plinth, tile = c.t(LAM, 0.45, 0.90), c.t(PLINTH, 0.25, 0.70), c.t(TILE, 0.55, 0.98)
    chrome, steel, cherry = c.t(H.STEEL, 0.45, 1.0), c.t(H.ALU, 0.45, 0.95), c.t(CHERRY, 0.45, 0.95)
    c.fronts, c.walls, c.vents = [], [], []

    # How the parts of a module meet: parts either meet exactly, face to face, or stand clear of one another.
    # The worktop is two pieces (a slab, and its rolled front from y = -1.95) so that the slab's underside is
    # wholly covered and takes no texture.
    def shell(L, cx, w, top=True, carcass=True):
        """What every module has: kickboard, carcass, worktop, tiles."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Plinth", plinth, box(x0 + 0.05, x1 - 0.05, -2.34, -0.05, 0.0, 0.37, e=0.0))
        if carcass:
            add(f"{L}_Carcass", white, box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0))
        if top:
            add(f"{L}_Top", lam, box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0))
            add(f"{L}_TopNose", lam, nose(x0, x1))
        add(f"{L}_Upstand", tile, box(x0, x1, -0.144, -0.09, TOP, WALL, e=0.0))
        add(f"{L}_UpstandBack", tile, box(x0, x1, -0.09, -0.03, TOP, WALL, e=0.0))      # the wall side: its own part, with little texture
        n = 10 if w > 3 else 4
        c.walls.append((f"{L}_Upstand", 0, x0, w / n))
        return x0, x1

    def pull(L, a, b):
        """A cherry bar on two chrome posts, from a to b (x, z) on a front."""
        (ax, az), (bx, bz) = a, b
        n = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / n, (bz - az) / n
        for px, pz in (a, b):
            add(f"{L}_Post", chrome, lathe(FA, px, pz, [(0.052, -FRONT - 0.005), (0.038, -FRONT + 0.08), (0.0, -FRONT + 0.08)], sides=8))
        yr = FRONT - 0.07
        add(f"{L}_Pull", cherry, v1.rod((ax - 0.10 * ux, yr, az - 0.10 * uz), (bx + 0.10 * ux, yr, bz + 0.10 * uz), 0.044, sides=8))

    def front(L, x0, x1, z0, z1, pulls, inset=0.16):
        add(f"{L}_Door", door, chamfer(box(x0, x1, FRONT, FACE + 0.03, z0, z1, e=0.0), width=0.025))
        c.fronts.append((L, x0, x1, z0, z1, inset))
        for a, b in pulls:
            pull(L, a, b)

    def doors(L, cx, z0, z1):
        front(L, cx - 1.95, cx - 0.03, z0, z1, [((cx - 0.27, z1 - 0.82), (cx - 0.27, z1 - 0.34))])
        front(L, cx + 0.03, cx + 1.95, z0, z1, [((cx + 0.27, z1 - 0.82), (cx + 0.27, z1 - 0.34))])

    # Straight: two doors
    cx = X["Straight"]
    shell("Straight", cx, 4.0)
    doors("Straight", cx, F0, F1)

    # Drawers: a shallow drawer over two deep ones
    cx = X["Drawers"]
    shell("Drawers", cx, 4.0)
    for z0, z1 in ((2.32, F1), (1.38, 2.27), (F0, 1.33)):
        front("Drawers", cx - 1.95, cx + 1.95, z0, z1, [((cx - 0.50, (z0 + z1) / 2), (cx + 0.50, (z0 + z1) / 2))], inset=0.13)

    # Sink: a pressed steel top, the bowl cut through it and into the slab below; a drainer; two pillar taps
    cx = X["Sink"]
    x0, x1 = shell("Sink", cx, 4.0, top=False, carcass=False)
    bx, by, bw, bd = BOWL
    hole = kit.rrect(bx, by, bw, bd, 0.22, 4)
    top = c.body("Sink_Top", box(x0, x1, -2.30, 0.0, UNDER, TOP, e=0.0), steel, floor=steel)
    top.pocket(UP, TOP, hole, depth=0.30)
    add("Sink_TopNose", steel, nose(x0, x1, back=-2.30))
    slab = c.body("Sink_Bowl", box(x0, x1, FACE, 0.0, 2.30, UNDER, e=0.0), white, floor=steel)
    slab.pocket(UP, UNDER, hole, depth=0.65)
    add("Sink_Carcass", white, box(x0, x1, FACE, 0.0, 0.34, 2.30, e=0.0))
    add("Sink_Plug", chrome, lathe(UP, bx, by, [(0.14, 2.36), (0.14, 2.40), (0.0, 2.40)], sides=12))
    for i, tx in enumerate((bx - 0.45, bx + 0.45)):
        add("Sink_Tap", chrome, lathe(UP, tx, -0.27, [(0.10, TOP - 0.03), (0.10, TOP + 0.05), (0.062, TOP + 0.10), (0.062, TOP + 0.54), (0.0, TOP + 0.54)], sides=10))
        add("Sink_Tap", chrome, v1.rod((tx, -0.27, TOP + 0.40), (tx, -0.80, TOP + 0.36), 0.05, sides=8))
        add("Sink_Tap", chrome, lathe(Frame((tx, -0.77, TOP + 0.39), (0, 0, -1)), 0, 0, [(0.052, 0.0), (0.06, 0.15), (0.0, 0.15)], sides=8))
        add("Sink_TapHead", chrome, lathe(UP, tx, -0.27, [(0.03, TOP + 0.52), (0.09, TOP + 0.56), (0.09, TOP + 0.62), (0.05, TOP + 0.65), (0.0, TOP + 0.65)], sides=10))
        add("Sink_Tap", chrome, v1.rod((tx - 0.15, -0.27, TOP + 0.59), (tx + 0.15, -0.27, TOP + 0.59), 0.028, sides=6))
    front("Sink", cx - 1.95, cx + 1.95, 2.32, F1, [], inset=0.13)          # a louvred panel where a drawer cannot be
    c.vents.append((cx, 2.32, F1))
    doors("Sink", cx, F0, 2.27)

    # Prep: a drawer over two doors; a maple block let into the worktop
    cx = X["Prep"]
    x0, x1 = shell("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0), lam)
    top.seat("Prep_Block", UP, TOP, kit.rrect(BLOCK[0], BLOCK[1], BLOCK[2], BLOCK[3], 0.06, 2), c.t(H.PINE, 0.5, 0.95), depth=0.06, proud=0.016)
    add("Prep_TopNose", lam, nose(x0, x1))
    front("Prep", cx - 1.95, cx + 1.95, 2.32, F1, [((cx - 0.50, 2.63), (cx + 0.50, 2.63))], inset=0.13)
    doors("Prep", cx, F0, 2.27)

    # Corner: a square of worktop in the angle of two walls; plain white where its neighbours stand
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", plinth, box(x0 + 0.05, x1 - 0.26, -2.34, -0.05, 0.0, 0.37, e=0.0))
    add("Corner_Carcass", white, box(x0, x1, -2.6, 0.0, 0.34, UNDER, e=0.0))
    add("Corner_Top", lam, box(x0, x1, -2.6, 0.0, UNDER, TOP, e=0.0))
    add("Corner_Upstand", tile, box(x0, x1, -0.144, -0.09, TOP, WALL, e=0.0))
    add("Corner_UpstandBack", tile, box(x0, x1, -0.09, -0.03, TOP, WALL, e=0.0))
    add("Corner_UpstandL", tile, box(x0 + 0.09, x0 + 0.144, -2.6, -0.144, TOP, WALL, e=0.0))
    add("Corner_UpstandLBack", tile, box(x0 + 0.03, x0 + 0.09, -2.6, -0.144, TOP, WALL, e=0.0))
    c.walls += [("Corner_Upstand", 0, x0, 2.6 / 6), ("Corner_UpstandL", 1, -2.6, 2.6 / 6)]

    # End: open shelves; squeeze bottles and a napkin box, a stack of plates, folded towels
    cx = X["End"]
    x0, x1 = shell("End", cx, 1.3, carcass=False)
    body = c.body("End_Carcass", box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0), white, floor=white_in)
    body.pocket(FA, -FACE, rect(cx, (F0 + F1) / 2, 1.14, F1 - F0), depth=2.30)
    for z in (1.25, 2.10):
        add("End_Shelf", white, box(cx - 0.60, cx + 0.60, FACE + 0.03, -0.17, z, z + 0.06, e=0.0))
    add("End_Ketchup", cherry, squeeze(cx - 0.33, FACE + 0.30, F0 - 0.01))
    add("End_Mustard", c.t(MUSTARD, 0.45, 0.95), squeeze(cx - 0.05, FACE + 0.36, F0 - 0.01))
    add("End_Napkins", chrome, chamfer(box(cx + 0.13, cx + 0.47, FACE + 0.14, FACE + 0.50, F0 - 0.01, F0 + 0.50, e=0.0), width=0.03))
    z = 1.30
    prof = [(0.0, z)]
    for i in range(5):                                                   # five plates in a stack
        z0 = z + i * 0.07
        prof += [(0.20, z0), (0.42, z0 + 0.05), (0.42, z0 + 0.075), (0.30, z0 + 0.06)]
    prof += [(0.18, z + 0.34), (0.0, z + 0.34)]
    add("End_Plates", c.t(TILE, 0.55, 0.98), lathe(UP, cx, FACE + 0.56, prof, sides=16))
    for i in range(2):
        add("End_Towels", c.t(TILE, 0.6, 1.0), chamfer(box(cx - 0.40 + 0.03 * i, cx + 0.40 - 0.03 * i, FACE + 0.10 + 0.03 * i, FACE + 0.82 - 0.03 * i, 2.15 + 0.14 * i, 2.30 + 0.14 * i, e=0.0), width=0.03))

    # the main mesh, apart from the modules: a wall sign, a cherry arrow in a chrome edge with two rows of lamps
    sx, sz = SIGN
    arrow = [(sx + x, sz + z) for x, z in ARROW]
    add("SignBack", chrome, chamfer(prism(FA, kit.scaled(arrow, 1.07, 1.11, about=(sx, sz)), 0.0, 0.075), width=0.02))
    add("Sign", cherry, prism(FA, arrow, 0.05, 0.12))
    for sgn in (-1, 1):
        for i in range(6):
            add("Lit_Bulb", kit.flat(BULB, 0.95), lathe(FA, sx - 0.92 + i * 0.27, sz + sgn * 0.285, [(0.042, 0.11), (0.042, 0.135), (0.0, 0.155)], sides=8))
    c.picture("colour", "Sign", FA, sx + 0.025, sz, 2.15, 1.12, "eat", depth=0.12, tol=0.01, cos=0.9)
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)

    # laminate: cherry red, even; its rolled front edge is ribbed chrome
    tops = H.part(p, "*_Top*") & ~H.part(p, "Sink_Top*")
    p.vary(tops, 0.02, 1.2, seed=2)
    edge = H.part(p, "*_TopNose") & ~H.part(p, "Sink_TopNose") & (y < NOSE + 0.095)
    mirror(p, edge)
    if edge.any():
        rib = np.abs(((z[edge] - UNDER) / 0.06) % 1.0 - 0.5) < 0.16
        col = p.colour[edge]
        col[rib] *= 0.62
        p.colour[edge] = col
    # paint: white carcasses, mint doors with a pressed line
    p.vary(H.part(p, "End_Carcass", "*_Door"), 0.02, 1.1, seed=3)
    for L, x0, x1, z0, z1, inset in c.fronts:
        m = H.part(p, f"{L}_Door") & (x > x0 - 0.01) & (x < x1 + 0.01) & (z > z0 - 0.01) & (z < z1 + 0.01) & fwd
        if m.any():
            d = np.minimum(np.minimum(x[m] - x0, x1 - x[m]), np.minimum(z[m] - z0, z1 - z[m]))
            groove, lip = np.exp(-((d - inset) / 0.014) ** 2), np.exp(-((d - inset - 0.032) / 0.012) ** 2)
            col = p.colour[m] * (1 - 0.30 * groove)[:, None]
            p.colour[m] = 1 - (1 - col) * (1 - 0.16 * lip)[:, None]
    for cx, z0, z1 in c.vents:                                           # louvres on the panel over the sink's doors
        m = H.part(p, "Sink_Door") & fwd & (np.abs(x - cx) < 1.45) & (z > z0 + 0.16) & (z < z1 - 0.16)
        if m.any():
            v = ((z[m] - z0 - 0.16) / 0.075) % 1.0
            col = p.colour[m]
            p.colour[m] = np.clip(col * (0.55 + 0.60 * v)[:, None], 0, 1)
    inside = H.part(p, "End_Carcass") & (np.abs(x - X["End"]) < 0.58) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > FACE + 0.02)
    p.tint(inside, (0.62, 0.74, 0.72), 0.25)
    # tiles: black and white, two rows, under a cherry cap
    black, whitec, grout = np.array([0.10, 0.10, 0.11]), np.array([0.95, 0.95, 0.92]), np.array([0.52, 0.52, 0.50])
    for group, axis, u0, pitch in c.walls:
        g = H.part(p, group)
        p.fill(g & (z > TOP + 2 * ROW - 0.004), (0.80, 0.11, 0.15))
        m = g & (z > TOP) & (z < TOP + 2 * ROW - 0.004) & p.facing((0, -1, 0) if axis == 0 else (1, 0, 0), 0.7)
        if not m.any():
            continue
        u, v = (p.P[m][:, axis] - u0) / pitch, (z[m] - TOP) / ROW
        i, j = np.floor(u), np.floor(v)
        fu, fv = u - i, v - j
        col = np.where(((i + j) % 2 == 0)[:, None], black, whitec)
        line = (np.minimum(fu, 1 - fu) * pitch < 0.012) | (np.minimum(fv, 1 - fv) * ROW < 0.012)
        p.colour[m] = np.clip(np.where(line[:, None], grout, col), 0, 1)
    # the steel sink top: brushed, the bowl darker as it deepens, a ribbed drainer, the plughole
    bx, by, bw, bd = BOWL
    bowl = (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01)
    steel = H.part(p, "Sink_Top*") | (H.part(p, "Sink_Bowl") & bowl)
    p.fill(steel, (0.80, 0.82, 0.85))
    jp.brushed(p, steel, axis=0, amount=0.07)
    deep = steel & bowl & (z < TOP - 0.01)
    if deep.any():
        p.colour[deep] = p.colour[deep] * (0.74 + 0.26 * np.clip((z[deep] - 2.37) / 0.83, 0, 1))[:, None]
    jp.seam(p, H.part(p, "Sink_Top*") & up, y, -2.30, width=0.014, depth=0.22)
    drain = H.part(p, "Sink_Top") & up & (x > X["Sink"] + 0.45) & (x < X["Sink"] + 1.85) & (y > -2.20) & (y < -0.50)
    jp.ribs(p, drain, axis=1, pitch=0.17, colour=(0.50, 0.53, 0.58), amount=0.55)
    mirror(p, H.part(p, "Sink_Tap", "Sink_TapHead", "Sink_Plug", "*_Post", "End_Napkins", "SignBack"))
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.075 ** 2), (0.10, 0.10, 0.12))
    head = H.part(p, "Sink_TapHead") & up & (z > TOP + 0.64)
    p.fill(head & (x < bx), (0.82, 0.12, 0.14))
    p.fill(head & (x > bx), (0.16, 0.38, 0.78))
    # the maple block: end grain in small squares
    block = H.part(p, "Prep_Block")
    if block.any():
        P = p.P[block]
        i, j = np.floor(P[:, 0] / 0.24), np.floor(P[:, 1] / 0.24 + 0.5 * (np.floor(P[:, 0] / 0.24) % 2))
        tone = 0.90 + 0.14 * (np.sin(i * 12.9898 + j * 78.233) * 43758.5453 % 1.0)
        fu, fv = P[:, 0] / 0.24 - i, (P[:, 1] / 0.24 + 0.5 * (i % 2)) % 1.0
        line = (np.minimum(fu, 1 - fu) < 0.035) | (np.minimum(fv, 1 - fv) < 0.035)
        col = np.array([0.93, 0.80, 0.58])[None, :] * tone[:, None]
        p.colour[block] = np.clip(np.where(line[:, None], col * 0.84, col), 0, 1)
    # what stands on the end shelves
    p.fill(H.part(p, "End_Ketchup", "End_Mustard") & (z > F0 + 0.46), (0.93, 0.92, 0.88))              # pale spouts
    nap = H.part(p, "End_Napkins")
    p.fill(nap & fwd & (np.abs(z - (F0 + 0.36)) < 0.035) & (np.abs(x - X["End"] - 0.30) < 0.13), (0.10, 0.10, 0.12))
    plates = H.part(p, "End_Plates")
    if plates.any():
        r = np.hypot(x - X["End"], y - (FACE + 0.56))
        p.tint(plates & (r > 0.385), (0.42, 0.78, 0.68), 0.75)                                         # a mint rim
    check(p, H.part(p, "End_Towels"), 0, 1, 0.13, 0.13, dark=(0.80, 0.12, 0.16), light=(0.97, 0.95, 0.90))
    # the sign: a cream line round the arrow's face
    sign = H.part(p, "Sign") & fwd
    if sign.any():
        P = p.P[sign]
        dx, dz = P[:, 0] - SIGN[0], P[:, 2] - SIGN[1]
        body_ = (dx < 0.55) & (np.abs(np.abs(dz) - 0.325) < 0.0)                                       # (the lamps mark the edges; no line)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    p.edges(0.02, 0.28, mask=H.part(p, "Sink_Tap", "Sink_TapHead", "*_Post", "SignBack"))

    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    p.spill(H.part(p, "Lit_Bulb"), (1.0, 0.80, 0.45), radius=0.30, amount=0.45, onto=~lit & H.part(p, "Sign"), points=200)
