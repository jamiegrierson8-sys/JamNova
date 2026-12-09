"""Counter set tier 9 (C77): the units of the food laboratory.

Six modules in one asset, each its own mesh, sharing one texture: seamless white gloss units with
flush touch fronts, standing on a dark recessed foot with a line of light along it, and carrying a
thin slab of graphite glass that seems to float: under it a deep channel runs the length of the
kitchen with a band of cyan light in it. A hairline of light divides the fronts; a pane of pale
glass with a lit line stands against the wall.

    Straight  x = 0    two short drawers over two doors
    Drawers   x = 6    a bank of three drawers
    Sink      x = 12   a white basin cut through the glass, a halo tap that leans over it, a slotted drying plate
    Prep      x = 18   a drawer over two doors; a weighing plate let into the glass, its weight in lit figures
    Corner    x = 24   2.6 x 2.6, the inside corner of an L
    End       x = 30   1.3 wide, an open lit sample rack: canisters, specimen jars, a rack of tubes

Each is drawn with its back on the wall at y = 0 and its front to -Y; its placement point is the
middle of the back edge of its box on the floor. The corner's is the wall corner itself: it is
drawn with a second wall on its left (x = 22.7), so its two open sides face -Y and +X. The main
mesh is a recipe screen for the wall, drawn apart at x = -5 at the height it hangs.

No part is Neon or glass (a set's would be one mesh for the whole strip): all the light is painted.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "counter-tier-09-v1", "COUNTER09", 5.8
SHELL, SEAM, GRAPH, CYAN, HOT, ICE, METAL, DARK, JAR = (H.X[i] for i in range(9))
TOP, SLAB, NOSE = 3.20, 3.06, -2.60                              # the glass: its top, its underside, its front edge
FACE, FRONT, CH = -2.50, -2.56, -2.40                            # the carcass's front, the fronts' face, the back of the channel of light
F0, F1, STEP = 0.44, 2.82, 2.78                                  # the fronts, bottom to top; the channel's floor
SZ0, SZ1 = 2.24, 2.29                                            # the hairline of light between the fronts
WALL = 3.95                                                      # the top of the wall panel
KICK = -2.30                                                     # the foot's front
X = dict(Straight=0.0, Drawers=6.0, Sink=12.0, Prep=18.0, Corner=24.0, End=30.0)
BOWL = (X["Sink"] - 0.72, -1.28, 2.0, 1.7)                       # the basin: middle, width, depth
DRAIN = (X["Sink"] + 1.15, -1.35, 1.30, 1.70)
PLATE = (X["Prep"], -1.06, 2.9, 1.6)                             # the weighing plate
TAP = (BOWL[0], -0.34, math.radians(28), 0.50, 0.44, 0.35)       # the tap: its foot, its lean, the ring's middle up its plane, outer and inner radius
CL = X["Corner"] - 1.3                                           # the corner's second wall
SCREEN = (-5.0, 5.0, 2.30, 1.30)                                 # the recipe screen: middle, size
MOVING = {"Straight": dict(parts=["Straight*"], place=(X["Straight"], 0, 0)),
          "Drawers": dict(parts=["Drawers*"], place=(X["Drawers"], 0, 0)),
          "Sink": dict(parts=["Sink*"], place=(X["Sink"], 0, 0)),
          "Prep": dict(parts=["Prep*"], place=(X["Prep"], 0, 0)),
          "Corner": dict(parts=["Corner*"], place=(CL, 0, 0)),
          "End": dict(parts=["End*"], place=(X["End"], 0, 0))}
ATTACH = {"Board": dict(at=(PLATE[0], PLATE[1], TOP + 0.016), yaw=0.0, note="COUNTER09_Prep: a chopping board (2.6 x 1.7), on the weighing plate"),
          "Bowl": dict(at=(BOWL[0], BOWL[1], 2.40), yaw=0.0, note="COUNTER09_Sink: the basin's floor (1.95 x 1.65 inside)"),
          "Drainer": dict(at=(DRAIN[0], DRAIN[1], TOP + 0.012), yaw=0.0, note="COUNTER09_Sink: the slotted drying plate (1.3 x 1.7)"),
          "Work": dict(at=(X["Straight"], -1.35, TOP), yaw=0.0, note="COUNTER09_Straight: the middle of its worktop")}
WEIGHTS = {"*_Top": 1.2, "*_Door": 1.3, "*_Plate": 1.2, "Sink_Drainer": 1.0, "*_Carcass": 0.5, "End_Carcass": 0.9, "Sink_Carcass": 0.7, "*Back": 0.2, "*_Upstand*": 0.9,
           "*_Plinth": 0.3, "Panel": 2.2, "PanelBack": 0.5, "End_Shelf": 0.5}
INFO = dict(tier=9, name="Laboratory kitchen units", category="counters", slot="modules 4.0 x 2.6 (corner 2.6 x 2.6, end 1.3 x 2.6); worktop at 3.20",
            notes="Six modules, each its own mesh with its own placement point. The corner's two open sides face -Y and +X (a wall on its left). "
                  "All light is painted: there is no Neon and no glass mesh. "
                  "The main mesh COUNTER09 is a recipe screen for the wall, 2.5 x 1.5, drawn 5 studs to the left of the origin with its middle 5.0 above the floor.")
VIEWS = [("front", (-0.2, -1.0, 0.45)), ("above", (0.0, -0.5, 1.2))]
JARS = {"A": (0.62, 0.86, 0.30), "B": (0.97, 0.66, 0.22), "C": (0.95, 0.42, 0.40), "D": (0.30, 0.74, 0.92)}


def carcass(x0, x1, top=SLAB):
    """A unit's body: a rounded belly at the foot, a channel cut along the top of its front."""
    pts = [(0.0, 0.34), (0.0, top), (CH, top), (CH, STEP), (FACE, STEP), (FACE, 0.46)]
    pts += [(FACE + 0.12 + 0.12 * math.cos(math.radians(a)), 0.46 + 0.12 * math.sin(math.radians(a))) for a in (210, 240, 270)]
    return prism(FX, pts, x0, x1)


def slab(x0, x1):
    """The glass top, its front edge eased; what lies on the carcass is a face of its own."""
    return prism(FX, [(0.0, SLAB), (0.0, TOP), (NOSE + 0.03, TOP), (NOSE, TOP - 0.03), (NOSE, SLAB + 0.03), (NOSE + 0.03, SLAB), (CH, SLAB)], x0, x1)


def jar(x, y, z, r=0.13, h=0.34, sides=12):
    return lathe(UP, x, y, [(0.0, z), (r, z), (r, z + h * 0.80), (r * 0.80, z + h * 0.86), (r * 0.86, z + h * 0.86), (r * 0.86, z + h), (0.0, z + h)], sides=sides)


def tap_frame():
    tx, ty, a = TAP[0], TAP[1], TAP[2]
    return Frame((tx, ty, TOP), (0.0, -math.cos(a), -math.sin(a)), up=(0.0, -math.sin(a), math.cos(a)))


def make():
    c = H.Asset(MOD)
    add = c.add
    shell, fronts = kit.tone(SHELL, 0.3, 3.1, 0.50, 0.92), kit.tone(SHELL, 0.4, 2.9, 0.60, 0.97)
    graph, dark, ice = kit.flat(GRAPH, 0.45, top=0.15), kit.tone(DARK, 0.0, 0.4, 0.30, 0.70), kit.tone(ICE, TOP, WALL, 0.55, 0.95)
    basin, metal, liner = kit.flat(ICE, 0.85), kit.flat(METAL, 0.80, top=0.15), kit.tone(ICE, 0.4, 2.8, 0.55, 0.95)
    glow, jar_p = kit.flat(CYAN, 0.80), kit.flat(JAR, 0.80)
    c.fronts = []

    # How the parts of a module meet: either exactly, face to face, or standing clear of one another.
    def shell_(L, cx, w, top=True, body=True):
        """What every module has: its foot, its body, the glass, the wall panel."""
        x0, x1 = cx - w / 2, cx + w / 2
        add(f"{L}_Plinth", dark, box(x0 + 0.03, x1 - 0.03, KICK, -0.05, 0.0, 0.37, e=0.0))
        if body:
            add(f"{L}_Carcass", shell, carcass(x0, x1))
        if top:
            add(f"{L}_Top", graph, slab(x0, x1))
        add(f"{L}_Upstand", ice, box(x0 + 0.012, x1 - 0.012, -0.13, -0.08, TOP, WALL, e=0.0))            # a fine joint between one module's panel and the next
        add(f"{L}_UpstandBack", ice, box(x0 + 0.012, x1 - 0.012, -0.08, -0.03, TOP, WALL, e=0.0))       # the wall side: its own part, with little texture
        return x0, x1

    def front(L, x0, x1, z0, z1, mark):
        add(f"{L}_Door", fronts, chamfer(box(x0, x1, FRONT, FACE + 0.03, z0, z1, e=0.0), width=0.02))
        c.fronts.append((L, x0, x1, z0, z1, mark))

    def doors(L, cx, z0, z1):
        front(L, cx - 1.975, cx - 0.025, z0, z1, (cx - 0.20, z1 - 0.12))
        front(L, cx + 0.025, cx + 1.975, z0, z1, (cx + 0.20, z1 - 0.12))

    def drawer(L, cx, z0, z1, x0=-1.975, x1=1.975):
        front(L, cx + x0, cx + x1, z0, z1, (cx + (x0 + x1) / 2, z1 - 0.10))

    # Straight: two short drawers over two doors
    cx = X["Straight"]
    shell_("Straight", cx, 4.0)
    drawer("Straight", cx, SZ1, F1, x1=-0.025)
    drawer("Straight", cx, SZ1, F1, x0=0.025)
    doors("Straight", cx, F0, SZ0)

    # Drawers: a shallow drawer over two deep ones
    cx = X["Drawers"]
    shell_("Drawers", cx, 4.0)
    for z0, z1 in ((SZ1, F1), (1.365, SZ0), (F0, 1.315)):
        drawer("Drawers", cx, z0, z1)

    # Sink: a white basin cut through the glass and into the unit; a halo tap leaning over it; a slotted drying plate
    cx = X["Sink"]
    x0, x1 = shell_("Sink", cx, 4.0, top=False, body=False)
    bx, by, bw, bd = BOWL
    hole = kit.rrect(bx, by, bw, bd, 0.30, 5)
    top = c.body("Sink_Top", slab(x0, x1), graph, floor=basin)
    top.pocket(UP, TOP, hole, depth=0.30)
    top.seat("Sink_Drainer", UP, TOP, kit.rrect(DRAIN[0], DRAIN[1], DRAIN[2], DRAIN[3], 0.14, 3), kit.flat(ICE, 0.80), depth=0.05, proud=0.012)
    unit = c.body("Sink_Carcass", carcass(x0, x1), shell, floor=basin)
    unit.pocket(UP, SLAB, hole, depth=0.69)
    add("Sink_Plug", metal, lathe(UP, bx, by, [(0.14, 2.36), (0.14, 2.40), (0.0, 2.40)], sides=12))
    tf, (_, ty, _, rc, ro, ri) = tap_frame(), TAP
    add("Sink_TapFoot", metal, lathe(UP, bx, ty, [(0.17, TOP - 0.02), (0.17, TOP + 0.04), (0.11, TOP + 0.09), (0.11, TOP + 0.16), (0.0, TOP + 0.16)], sides=14))
    add("Sink_Tap", metal, H.ring(tf, kit.ngon(0.0, rc, ro, 28), kit.ngon(0.0, rc, ri, 28), -0.05, 0.05))
    drawer("Sink", cx, SZ1, F1)                                           # a fixed panel where a drawer cannot be
    doors("Sink", cx, F0, SZ0)

    # Prep: a drawer over two doors; a weighing plate let into the glass
    cx = X["Prep"]
    x0, x1 = shell_("Prep", cx, 4.0, top=False)
    top = c.body("Prep_Top", slab(x0, x1), graph)
    top.seat("Prep_Plate", UP, TOP, kit.rrect(PLATE[0], PLATE[1], PLATE[2], PLATE[3], 0.16, 3), kit.flat(ICE, 0.88), depth=0.06, proud=0.016)
    c.picture("colour", "Prep_Plate", UP, PLATE[0], PLATE[1], PLATE[2], PLATE[3], "scale", depth=TOP + 0.016, tol=0.01, cos=0.9)
    drawer("Prep", cx, SZ1, F1)
    doors("Prep", cx, F0, SZ0)

    # Corner: a square of glass in the angle of two walls; plain white where its neighbours stand
    x0, x1 = CL, CL + 2.6
    add("Corner_Plinth", dark, box(x0 + 0.05, x1 - 0.30, KICK, -0.05, 0.0, 0.37, e=0.0))
    add("Corner_Carcass", shell, box(x0, x1, -2.6, 0.0, 0.34, SLAB, e=0.0))
    add("Corner_Top", graph, box(x0, x1, -2.6, 0.0, SLAB, TOP, e=0.0))
    add("Corner_Upstand", ice, box(x0, x1 - 0.012, -0.13, -0.08, TOP, WALL, e=0.0))
    add("Corner_UpstandBack", ice, box(x0, x1 - 0.012, -0.08, -0.03, TOP, WALL, e=0.0))
    add("Corner_UpstandL", ice, box(x0 + 0.08, x0 + 0.13, -2.588, -0.13, TOP, WALL, e=0.0))
    add("Corner_UpstandLBack", ice, box(x0 + 0.03, x0 + 0.08, -2.588, -0.13, TOP, WALL, e=0.0))

    # End: an open sample rack, lit from its roof: canisters below, specimen jars, a rack of tubes
    cx = X["End"]
    x0, x1 = shell_("End", cx, 1.3, body=False)
    body = c.body("End_Carcass", carcass(x0, x1), shell, floor=liner)
    body.pocket(FA, -FACE, [(cx - 0.55, 0.50), (cx + 0.55, 0.50), (cx + 0.55, 2.70), (cx - 0.55, 2.70)], depth=2.20)
    for z in (1.25, 2.00):
        add("End_Shelf", shell, box(cx - 0.60, cx + 0.60, FACE + 0.04, -0.26, z, z + 0.05, e=0.0))
    add("End_Glow", glow, box(cx - 0.50, cx + 0.50, FACE + 0.30, FACE + 0.42, 2.66, 2.72, e=0.0))
    add("End_Glow", glow, box(cx - 0.50, cx + 0.50, -0.34, -0.28, 0.56, 0.62, e=0.0))
    add("End_CanA", metal, lathe(UP, cx - 0.27, FACE + 0.36, [(0.0, 0.49), (0.19, 0.49), (0.19, 1.00), (0.15, 1.04), (0.15, 1.10), (0.0, 1.10)], sides=14))
    add("End_CanB", metal, lathe(UP, cx + 0.24, FACE + 0.44, [(0.0, 0.49), (0.21, 0.49), (0.21, 0.82), (0.17, 0.86), (0.17, 0.92), (0.0, 0.92)], sides=14))
    for i, k in enumerate("ABC"):
        add(f"End_Jar{k}", jar_p, jar(cx - 0.34 + i * 0.34, FACE + 0.30 + 0.05 * (i % 2), 1.29))
    add("End_Rack", shell, chamfer(box(cx - 0.44, cx + 0.44, FACE + 0.16, FACE + 0.44, 2.04, 2.16, e=0.0), width=0.02))
    for i, k in enumerate("DABCD"):
        add(f"End_Jar{k}", jar_p, lathe(UP, cx - 0.32 + i * 0.16, FACE + 0.30, [(0.048, 2.14), (0.048, 2.48), (0.0, 2.48)], sides=8))

    # the main mesh, apart from the modules: a recipe screen for the wall, graphite glass in a white surround
    sx, sz, sw, sh = SCREEN
    add("PanelBack", kit.tone(SHELL, sz - 0.8, sz + 0.8, 0.55, 0.95), chamfer(prism(FA, kit.rrect(sx, sz, sw + 0.22, sh + 0.22, 0.24, 5), 0.0, 0.07), width=0.02))
    add("Panel", kit.flat(GRAPH, 0.40), prism(FA, kit.rrect(sx, sz, sw, sh, 0.15, 5), 0.05, 0.115))
    c.picture("lit", "Panel", FA, sx, sz, sw, sh, "recipe", depth=0.115, tol=0.01, cos=0.9)
    return c.done()


def shade(p, occlusion=0.62, light=0.14, edge=0.07):
    """Light and shadow, the shadow cool and clean (the shared shade turns white lilac)."""
    p.occlude(occlusion, tint=(0.40, 0.47, 0.55))
    p.light(amount=light)
    p.edges(0.02, edge)


def glassy(p, mask, axis=(0.8, 1.0, 0.0), period=2.9, base=(0.050, 0.060, 0.078)):
    """Graphite glass: near black, slanted streaks of the room across it."""
    if not mask.any():
        return
    P = p.P[mask]
    t = (P[:, 0] * axis[0] + P[:, 1] * axis[1] + P[:, 2] * axis[2]) % period
    streak = np.clip(1 - np.abs(t - 1.0) / 0.50, 0, 1) * 0.075 + np.clip(1 - np.abs(t - 1.85) / 0.12, 0, 1) * 0.065
    p.colour[mask] = np.clip(np.array(base)[None, :] + streak[:, None] * np.array([0.75, 0.90, 1.0]), 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    nx, ny, nz = p.N[..., 0], p.N[..., 1], p.N[..., 2]
    up, down, fwd = nz > 0.7, nz < -0.7, ny < -0.7
    cyan, hot = np.array([0.24, 0.90, 0.99]), np.array([0.86, 0.99, 1.0])
    carc, doors, tops = H.part(p, "*_Carcass"), H.part(p, "*_Door"), H.part(p, "*_Top")
    plinth, upstand = H.part(p, "*_Plinth"), H.part(p, "*_Upstand*")

    # white gloss
    white = carc | doors | H.part(p, "PanelBack", "End_Shelf", "End_Rack")
    p.vary(white, 0.010, 1.4, seed=3)
    p.sheen(doors, (0.0, 0.0, 1.0), 1.75, 0.55, amount=0.07)
    slot = carc & fwd & (np.abs(y - FACE) < 0.012)                           # what shows of the body between the fronts
    p.fill(slot, (0.42, 0.48, 0.54))
    chan = carc & fwd & (np.abs(y - CH) < 0.012) & (z > STEP - 0.01)         # the back of the channel under the glass
    # graphite glass: the worktops, the screen
    glassy(p, tops & ~down)
    p.fill(tops & down, (0.05, 0.06, 0.08))
    glassy(p, H.part(p, "Panel"), axis=(1.0, 0.0, 0.7), period=9.0, base=(0.040, 0.050, 0.066))
    # the wall panel: pale glass, a little lighter towards its head
    p.vary(upstand, 0.012, 1.0, seed=4)
    # the basin, the drying plate, the tap
    bx, by, bw, bd = BOWL
    bowl = H.part(p, "Sink_Top", "Sink_Carcass") & (np.abs(x - bx) < bw / 2 + 0.01) & (np.abs(y - by) < bd / 2 + 0.01) & (z < TOP - 0.004) & (z > 2.30)
    p.fill(bowl, (0.90, 0.94, 0.96))
    drain = H.part(p, "Sink_Drainer") & up
    p.fill(H.part(p, "Sink_Drainer"), (0.84, 0.89, 0.92))
    jp.ribs(p, drain & (np.abs(x - DRAIN[0]) < DRAIN[2] / 2 - 0.14) & (np.abs(y - DRAIN[1]) < DRAIN[3] / 2 - 0.16), axis=1, pitch=0.17, colour=(0.36, 0.44, 0.50), amount=0.75)
    steel = H.part(p, "Sink_Tap", "Sink_TapFoot", "Sink_Plug", "End_CanA", "End_CanB")
    p.fill(steel, (0.84, 0.87, 0.90))
    p.fill(H.part(p, "Sink_Plug") & up & ((x - bx) ** 2 + (y - by) ** 2 < 0.075 ** 2), (0.10, 0.12, 0.14))
    p.fill(H.part(p, "Prep_Plate"), (0.87, 0.91, 0.94))
    # the sample rack: a pale inside; canisters with a band, jars and tubes by what they hold
    ex = X["End"]
    inside = H.part(p, "End_Carcass") & (np.abs(x - ex) < 0.56) & (z > 0.49) & (z < 2.71) & (y > FACE + 0.02)
    p.fill(inside, (0.80, 0.87, 0.91))
    for k, (zc, col) in (("A", (0.78, JARS["D"])), ("B", (0.68, JARS["A"]))):
        can = H.part(p, f"End_Can{k}")
        p.fill(can & (np.abs(z - zc) < 0.06) & (np.abs(nz) < 0.5), col)
        p.fill(can & (z > 0.84 + (0.16 if k == "A" else 0.0)), (0.95, 0.96, 0.97))
    for k, col in JARS.items():
        j = H.part(p, f"End_Jar{k}")
        if not j.any():
            continue
        tube = z > 2.0
        p.fill(j & ~tube & (z < 1.29 + 0.34 * 0.62), col)                    # what is in the jar
        p.fill(j & ~tube & (z > 1.29 + 0.34 * 0.80), (0.96, 0.97, 0.98))     # its cap
        p.fill(j & tube & (z < 2.40), col)
    p.fill(plinth, (0.09, 0.11, 0.13))
    H.jobs(p, c, "colour")

    shade(p)
    p.edges(0.016, 0.25, mask=steel)

    # light, painted: the band in the channel, the hairline between the fronts, the line along the foot, the line on the wall panel
    if chan.any():
        g = np.exp(-((z[chan] - 2.92) / 0.075) ** 2)
        p.colour[chan] = np.clip(0.55 * cyan[None, :] + g[:, None] * (hot - 0.55 * cyan)[None, :], 0, 1)
    p.fill((carc | doors) & up & (z > STEP - 0.02) & (z < 2.90) & (y < CH + 0.012), tuple(cyan), 0.55)       # it lies on the channel's floor
    p.fill(tops & down & (y < CH + 0.012), tuple(cyan), 0.55)                                               # and under the glass
    p.fill(slot & (z > SZ0 - 0.004) & (z < SZ1 + 0.004), (0.40, 0.94, 1.0))
    for L, x0, x1, z0, z1, (mx, mz) in c.fronts:                             # a touch mark on each front
        p.fill(H.part(p, f"{L}_Door") & fwd & (np.abs(x - mx) < 0.085) & (np.abs(z - mz) < 0.013), (0.40, 0.94, 1.0))
    wallface = plinth & (np.abs(nz) < 0.3)
    if wallface.any():
        g = np.exp(-((z[wallface] - 0.215) / 0.035) ** 4)
        halo = np.exp(-((z[wallface] - 0.215) / 0.13) ** 2) * 0.30
        col = p.colour[wallface] * (1 - halo[:, None]) + halo[:, None] * cyan[None, :]
        p.colour[wallface] = np.clip(col * (1 - g[:, None]) + g[:, None] * np.array([0.40, 0.94, 1.0])[None, :], 0, 1)
    face = upstand & ((ny < -0.7) | (nx > 0.7)) & (z > TOP)
    if face.any():
        g = np.exp(-((z[face] - (WALL - 0.10)) / 0.016) ** 4)
        halo = np.exp(-((z[face] - (WALL - 0.10)) / 0.09) ** 2) * 0.22
        col = p.colour[face] * (1 - halo[:, None]) + halo[:, None] * cyan[None, :]
        p.colour[face] = np.clip(col * (1 - g[:, None]) + g[:, None] * np.array([0.40, 0.94, 1.0])[None, :], 0, 1)
    tap = H.part(p, "Sink_Tap")                                              # the tap's inner rim is a ring of light
    if tap.any():
        fr = tap_frame()
        o, n, u = np.array(fr.o), np.array(fr.n), np.array(fr.u)
        d = p.P[tap] - (o + u * TAP[3])[None, :]
        rad = np.linalg.norm(d - (d @ n)[:, None] * n[None, :], axis=1)
        col = p.colour[tap]
        col[rad < TAP[5] + 0.006] = np.array([0.45, 0.95, 1.0])
        p.colour[tap] = col
    lit = H.lit(p) | H.part(p, "End_Glow")
    p.colour[lit] = p.base[lit]
    p.fill(H.part(p, "End_Glow"), (0.88, 0.98, 1.0))
    H.jobs(p, c, "lit")
    rack = inside | H.part(p, "End_Shelf", "End_Rack", "End_Can*", "End_Jar*")
    p.spill(H.part(p, "End_Glow"), (0.70, 0.95, 1.0), radius=1.3, amount=0.40, onto=rack & ~lit, points=300)
