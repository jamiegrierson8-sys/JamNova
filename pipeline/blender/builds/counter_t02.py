"""Counter set tier 2 (C77): the rented flat's kitchen units.

Six modules in one asset, each its own mesh, sharing one texture: white flat-pack carcasses and
slab doors with brushed steel bar handles, a grey laminate worktop with a square edge, a grey
kickboard and two courses of white brick-bond tiles along the wall.

    Straight  x = 0    a two-door cupboard
    Drawers   x = 6    a bank of three drawers (the worktop's edge is chipped here)
    Sink      x = 12   an inset steel sink with a drainer and one mixer tap
    Prep      x = 18   a drawer over two doors; a beech chopping board on the worktop
    Corner    x = 24   2.6 x 2.6, the inside corner of an L
    End       x = 30   1.3 wide, open shelves with a teal crate, a stack of plates and two mugs

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a wall clock, drawn apart at x = -5 at the height it hangs.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, box, chamfer, jp, kit, lathe, prism, rect, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-02-v1", "COUNTER02", 5.2
CARCASS, DOOR, LAM, TEAL, TILE, PLINTH, BEECH = (H.X[i] for i in range(7))
TOP, UNDER, NOSE = 3.20, 3.02, -2.66                             # the worktop's top and underside, its front edge
FACE, FRONT = -2.50, -2.57                                       # the carcass's front, the doors' front
F0, F1 = 0.44, 2.94                                              # the fronts, bottom to top
WALL = 4.02                                                      # the top of the tiles
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
BOWL = (X["Sink"] - 0.72, -1.28, 2.0, 1.7)                       # the sink's bowl: middle, width, depth
TRAY = (X["Sink"], -1.2175, 3.7, 2.075)                          # the pressed steel round it, with the drainer
TAP = (X["Sink"] - 0.72, -0.31)
BOARD = (X["Prep"], -1.06, 2.7, 1.75)                            # the chopping board
CL = X["Corner"] - 1.3                                           # the corner's second wall
CLOCK = (-5.0, 4.55, 0.62)                                       # the wall clock: x, z, radius
CHIP = (X["Drawers"] + 1.15, 0.16)                               # the chip in the worktop's edge: x, half its length
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(BOARD[0], BOARD[1], TOP + 0.06), yaw=0.0, note="COUNTER02_Prep: on the beech chopping board (2.7 x 1.75)"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], 2.40), yaw=0.0, note="COUNTER02_Sink: the bowl's floor (1.95 x 1.65 inside)"),
          "Drainer": dict(at=(X["Sink"] + 1.10, -1.25, TOP + 0.035), yaw=0.0, note="COUNTER02_Sink: the ribbed drainer (1.3 x 1.8)"),
          "Work": dict(at=(X["Straight"], -1.35, TOP), yaw=0.0, note="COUNTER02_Straight: the middle of its worktop")}
WEIGHTS = {"*_Top*": 1.3, "*_Door": 1.3, "*_Board": 1.2, "Sink_Tray": 1.1, "Sink_Bowl": 0.9, "*Back": 0.2, "*_Upstand*": 1.0, "End_Carcass": 0.8, "*_Carcass": 0.45, "*_Plinth": 0.25,
           "*_Handle": 0.7, "Clock": 1.3}
INFO = dict(tier=2, name="Rented flat's kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "The main mesh COUNTER02 is a wall clock, drawn 5 studs to the left of the origin at the height it hangs (its middle 4.55 above the floor).")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]


def nose(x0, x1, back=-1.95):
    """The front of a worktop from `back` forward: a square edge, eased top and bottom."""
    pts = [(back, UNDER), (back, TOP), (NOSE + 0.03, TOP), (NOSE, TOP - 0.03), (NOSE, UNDER + 0.03), (NOSE + 0.03, UNDER), (FACE, UNDER)]
    return prism(FX, pts, x0, x1)


def mirror(p, mask):
    """Polished steel, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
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
    white, white_in, door = c.t(CARCASS, 0.45, 0.95), c.t(CARCASS, 0.42, 0.90), c.t(DOOR, 0.50, 0.98)
    lam, plinth, tile = c.t(LAM, 0.30, 0.72), c.t(PLINTH, 0.30, 0.75), c.t(TILE, 0.55, 0.98)
    beech, chrome, steel, teal = c.t(BEECH, 0.45, 0.95), c.t(H.STEEL, 0.45, 1.0), c.t(H.ALU, 0.45, 0.95), c.t(TEAL, 0.40, 0.95)
    c.walls = []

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
        c.walls.append((f"{L}_Upstand", 0, x0, w / (8 if w > 3 else 4)))
        return x0, x1

    def bar(L, cx, cz, upright, half=0.46):
        """A brushed steel bar handle on two posts, upright or level."""
        a, b = (0.04, half) if upright else (half, 0.04)
        add(f"{L}_Handle", steel, chamfer(box(cx - a, cx + a, FRONT - 0.135, FRONT - 0.08, cz - b, cz + b, e=0.0), width=0.015))
        for s in (-1, 1):
            px, pz = (cx, cz + s * (half - 0.12)) if upright else (cx + s * (half - 0.12), cz)
            add(f"{L}_Handle", steel, box(px - 0.03, px + 0.03, FRONT - 0.09, FRONT + 0.01, pz - 0.03, pz + 0.03, e=0.0))

    def front(L, x0, x1, z0, z1):
        add(f"{L}_Door", door, chamfer(box(x0, x1, FRONT, FACE + 0.03, z0, z1, e=0.0), width=0.02))

    def doors(L, cx, z0, z1):
        front(L, cx - 1.95, cx - 0.03, z0, z1)
        front(L, cx + 0.03, cx + 1.95, z0, z1)
        for s in (-1, 1):
            bar(L, cx + s * 0.24, z1 - 0.66, True)

    # Straight: two doors
    cx = X["Straight"]
    shell("Straight", cx, 4.0)
    doors("Straight", cx, F0, F1)

    # Drawers: a shallow drawer over two deep ones
    cx = X["Drawers"]
    shell("Drawers", cx, 4.0)
    for z0, z1 in ((2.32, F1), (1.38, 2.27), (F0, 1.33)):
        front("Drawers", cx - 1.95, cx + 1.95, z0, z1)
        bar("Drawers", cx, z1 - 0.20, False, half=0.60)

    # Sink: a pressed steel sink and drainer let into the laminate, one mixer tap
    cx = X["Sink"]
    x0, x1 = shell("Sink", cx, 4.0, top=False, carcass=False)
    bx, by, bw, bd = BOWL
    hole = kit.rrect(bx, by, bw, bd, 0.22, 4)
    top = c.body("Sink_Top", box(x0, x1, -2.30, 0.0, UNDER, TOP, e=0.0), lam, floor=steel)
    top.pocket(UP, TOP, hole, depth=0.30)
    add("Sink_TopNose", lam, nose(x0, x1, back=-2.30))
    add("Sink_Tray", steel, H.ring(UP, kit.rrect(TRAY[0], TRAY[1], TRAY[2], TRAY[3], 0.12, 4), hole, TOP, TOP + 0.035))
    slab = c.body("Sink_Bowl", box(x0, x1, FACE, 0.0, 2.30, UNDER, e=0.0), white, floor=steel)
    slab.pocket(UP, UNDER, hole, depth=0.65)
    add("Sink_Carcass", white, box(x0, x1, FACE, 0.0, 0.34, 2.30, e=0.0))
    add("Sink_Plug", chrome, lathe(UP, bx, by, [(0.14, 2.36), (0.14, 2.40), (0.0, 2.40)], sides=12))
    tx, ty = TAP
    add("Sink_Tap", chrome, lathe(UP, tx, ty, [(0.11, TOP + 0.02), (0.11, TOP + 0.09), (0.07, TOP + 0.13), (0.07, TOP + 0.62), (0.0, TOP + 0.62)], sides=12))
    path = [(ty, TOP + 0.55), (ty - 0.10, TOP + 0.96), (ty - 0.40, TOP + 1.10), (ty - 0.68, TOP + 1.00), (ty - 0.76, TOP + 0.82)]
    for (ya, za), (yb, zb) in zip(path, path[1:]):
        add("Sink_Tap", chrome, v1.rod((tx, ya, za), (tx, yb, zb), 0.05, sides=8))
    add("Sink_TapLever", chrome, v1.rod((tx + 0.05, ty, TOP + 0.44), (tx + 0.34, ty, TOP + 0.56), 0.032, sides=6))
    doors("Sink", cx, F0, F1)

    # Prep: a drawer over two doors; a beech chopping board on the worktop
    cx = X["Prep"]
    x0, x1 = shell("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", box(x0, x1, -1.95, 0.0, UNDER, TOP, e=0.0), lam)
    top.seat("Prep_Board", UP, TOP, kit.rrect(BOARD[0], BOARD[1], BOARD[2], BOARD[3], 0.12, 3), beech, depth=0.02, proud=0.06)
    add("Prep_TopNose", lam, nose(x0, x1))
    front("Prep", cx - 1.95, cx + 1.95, 2.32, F1)
    bar("Prep", cx, F1 - 0.20, False, half=0.60)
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

    # End: open shelves; a teal crate, a stack of plates, two mugs
    cx = X["End"]
    x0, x1 = shell("End", cx, 1.3, carcass=False)
    body = c.body("End_Carcass", box(x0, x1, FACE, 0.0, 0.34, UNDER, e=0.0), white, floor=white_in)
    body.pocket(FA, -FACE, rect(cx, (F0 + F1) / 2, 1.14, F1 - F0), depth=2.30)
    for z in (1.25, 2.10):
        add("End_Shelf", white, box(cx - 0.60, cx + 0.60, FACE + 0.03, -0.17, z, z + 0.06, e=0.0))
    add("End_Crate", teal, chamfer(box(cx - 0.46, cx + 0.46, FACE + 0.10, FACE + 1.30, F0, F0 + 0.60, e=0.0), width=0.03))
    for i in range(5):
        z = 1.31 + i * 0.062
        add("End_Plates", c.t(H.WHITE, 0.6, 1.0), lathe(UP, cx, -1.96, [(0.0, z), (0.27, z), (0.43, z + 0.042), (0.43, z + 0.062), (0.0, z + 0.062)], sides=14))
    z = 2.16
    for dx, dy, name, paint in ((-0.26, -2.12, "End_MugTeal", teal), (0.20, -1.86, "End_Mug", c.t(H.WHITE, 0.6, 1.0))):
        add(name, paint, lathe(UP, cx + dx, dy, [(0.0, z), (0.16, z), (0.18, z + 0.36), (0.15, z + 0.36), (0.14, z + 0.07), (0.0, z + 0.07)], sides=12))
        add(name, paint, chamfer(box(cx + dx + 0.15, cx + dx + 0.29, dy - 0.03, dy + 0.03, z + 0.09, z + 0.29, e=0.0), width=0.02))

    # the main mesh, apart from the modules: a wall clock
    kx, kz, kr = CLOCK
    add("Clock", teal, lathe(FA, kx, kz, [(kr, 0.0), (kr, 0.12), (kr - 0.05, 0.16), (kr - 0.10, 0.16), (kr - 0.12, 0.10), (0.0, 0.10)], sides=28))
    add("ClockCap", c.t(H.BLACK, 0.3, 0.7), lathe(FA, kx, kz, [(0.05, 0.09), (0.05, 0.13), (0.0, 0.135)], sides=10))
    return c.done()


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, fwd = p.facing((0, 0, 1), 0.7), p.facing((0, -1, 0), 0.7)

    # laminate: a calm mid grey with a soft cloud and a few pale flecks; one chip in its edge shows the chipboard
    tops = H.part(p, "*_Top*")
    if tops.any():
        P = p.P[tops]
        cloud = 0.975 + 0.04 * jp.noise(P, 0.45, 3)
        fleck = (jp.noise(P, 0.045, 12) > 0.90)
        col = p.colour[tops] * cloud[:, None]
        col = np.where(fleck[:, None], 1 - (1 - col) * 0.80, col)
        p.colour[tops] = np.clip(col, 0, 1)
    kx_, half = CHIP
    edge = H.part(p, "Drawers_TopNose") & (y < NOSE + 0.07)
    d = ((x - kx_) / half) ** 2 + ((z - TOP) / 0.085) ** 2 + 0.5 * jp.noise(p.P, 0.05, 4)
    p.fill(edge & (d < 1.0), (0.66, 0.52, 0.36))
    p.fill(edge & (d < 0.55), (0.52, 0.40, 0.27))
    # white: clean slab doors, carcass sides a breath greyer; the open shelves a little shaded inside
    p.vary(H.part(p, "End_Carcass", "*_Door"), 0.012, 1.2, seed=3)
    inside = H.part(p, "End_Carcass") & (np.abs(x - X["End"]) < 0.58) & (z > F0 - 0.01) & (z < F1 + 0.01) & (y > FACE + 0.02)
    p.tint(inside, (0.80, 0.80, 0.80), 0.15)
    # tiles: white, brick bond, two courses, pale grey grout
    white, grout = np.array([0.95, 0.955, 0.95]), np.array([0.70, 0.71, 0.72])
    for group, axis, u0, pitch in c.walls:
        m = H.part(p, group) & (z > TOP) & (z < WALL - 0.02) & p.facing((0, -1, 0) if axis == 0 else (1, 0, 0), 0.7)
        if not m.any():
            continue
        v = (z[m] - TOP) / 0.41
        j = np.floor(v)
        u = (p.P[m][:, axis] - u0) / pitch + 0.5 * (j % 2)
        i = np.floor(u)
        fu, fv = u - i, v - j
        col = white[None, :] * (0.965 + 0.04 * fv + 0.035 * np.sin(i * 12.9898 + j * 78.233))[:, None]
        line = (np.minimum(fu, 1 - fu) * pitch < 0.016) | (np.minimum(fv, 1 - fv) * 0.41 < 0.016)
        p.colour[m] = np.clip(np.where(line[:, None], grout, col), 0, 1)
    # the sink: brushed steel, the bowl darker as it deepens, a ribbed drainer, the plughole
    bx, by, bw, bd = BOWL
    bowl = (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01)
    steel = H.part(p, "Sink_Tray") | (H.part(p, "Sink_Top", "Sink_Bowl") & bowl & (z < TOP - 0.005))
    p.fill(steel, (0.80, 0.82, 0.85))
    jp.brushed(p, steel, axis=0, amount=0.07)
    deep = steel & bowl & (z < TOP - 0.01)
    if deep.any():
        p.colour[deep] = p.colour[deep] * (0.72 + 0.28 * np.clip((z[deep] - 2.37) / 0.83, 0, 1))[:, None]
    drain = H.part(p, "Sink_Tray") & up & (x > X["Sink"] + 0.50) & (x < X["Sink"] + 1.70) & (y > -2.10) & (y < -0.40)
    jp.ribs(p, drain, axis=1, pitch=0.17, colour=(0.50, 0.53, 0.58), amount=0.55)
    mirror(p, H.part(p, "Sink_Tap", "Sink_TapLever", "Sink_Plug"))
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.075 ** 2), (0.10, 0.10, 0.12))
    handles = H.part(p, "*_Handle")
    p.fill(handles, (0.70, 0.72, 0.75))
    p.tint(handles & fwd, (0.88, 0.90, 0.93), 0.5)
    # the chopping board: pale beech in staves, a hanging hole at one end
    board = H.part(p, "Prep_Board")
    H.wood(p, board, axis=0, seed=6, lines=2.2, strength=0.35)
    for k in range(1, 5):
        jp.seam(p, board & up, y, BOARD[1] - BOARD[3] / 2 + k * BOARD[3] / 5, width=0.008, depth=0.16)
    p.fill(board & up & ((x - (BOARD[0] + BOARD[2] / 2 - 0.22)) ** 2 + (y - BOARD[1]) ** 2 < 0.07 ** 2), (0.42, 0.44, 0.47))
    # the crate: slots along its sides; a paler rim
    crate = H.part(p, "End_Crate")
    slots = crate & fwd & (z > F0 + 0.14) & (z < F0 + 0.42) & (np.abs(((x - X["End"]) / 0.115) % 1.0 - 0.5) < 0.22)
    p.fill(slots, (0.03, 0.22, 0.24))
    p.tint(crate & (z > F0 + 0.50), (1.0, 1.0, 1.0), 0.18)
    # the clock: a white face, twelve ticks, two black hands at ten past ten and a red second hand
    kx, kz, kr = CLOCK
    face = H.part(p, "Clock") & fwd & ((x - kx) ** 2 + (z - kz) ** 2 < (kr - 0.115) ** 2)
    if face.any():
        P = p.P[face]
        dx, dz = P[:, 0] - kx, P[:, 2] - kz
        r, a = np.hypot(dx, dz), np.arctan2(dx, dz)
        col = np.tile(np.array([0.96, 0.96, 0.94]), (len(P), 1))
        tick = (np.abs(((a / (2 * np.pi) * 12 + 0.5) % 1.0) - 0.5) < 0.05) & (r > 0.38) & (r < 0.47)
        col[tick] = np.array([0.14, 0.14, 0.16])
        for ang, length, width, colour in ((-60, 0.26, 0.030, (0.12, 0.12, 0.14)), (60, 0.38, 0.022, (0.12, 0.12, 0.14)), (190, 0.40, 0.010, (0.85, 0.16, 0.14))):
            t = math.radians(ang)
            along, across = dx * math.sin(t) + dz * math.cos(t), dx * math.cos(t) - dz * math.sin(t)
            col[(np.abs(across) < width) & (along > -0.05) & (along < length)] = np.array(colour)
        p.colour[face] = col
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.16, edge=0.10)
    p.edges(0.02, 0.28, mask=H.part(p, "Sink_Tap", "Sink_TapLever", "*_Handle"))
