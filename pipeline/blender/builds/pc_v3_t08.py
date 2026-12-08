"""Tier 8, the exotic open-frame PC (after the user's eighth picture).

No case at all: the machine hangs in the open between two side frames of angled struts, like an
engine in a show car. In order of importance: the frames themselves, a bent strut of deep red lacquer
bolted over brushed steel and dark beams, standing on splayed legs; the three red ring fans along the
top and the big card below them; the cooler with our crown lit on its cap, its two sleeved hoses and
the combed red-and-black cables. Nothing is box-like: every strut leans, and the foot is wider than
the head.

The struts lie in layers, each bolted over the next, so no two faces share a plane. The red light
leaves as NeonA. There is no glass. Fans' blades, the boards, the wall's back and the supply are
pictures; the crown on the steel shields is ours (the picture's own maker's mark is not drawn).
"""
import numpy as np
from mathutils import Vector

import pc_tiers_v3 as K
import pc_v3_parts as P
from pc_tiers_v3 import FA, FF, FK, FX, UP, band, box, chamfer, cutrect, kit, prism, rect, ring

N = 8
GLOW, LACQUER, SLEEVE, BRUSHED = K.X[0], K.X[1], K.X[2], K.X[3]
Z_TOP = 3.64
HALF = 0.86                                               # half the deck's width: the frames stand outside it
DECK = (0.70, 0.92)                                       # the deck's underside and top
TRAY = 0.30                                               # the board's wall (y), 0.06 thick
BOARD = (-0.30, 1.80, 2.00, 1.60)                         # x, z, width, height
PUMP, RAM = (-0.45, 2.12), (0.34, 2.08)
GPU = (-1.25, 0.95, 1.02, 1.72, 0.78)                     # x0, x1, z0, z1, and how far its face stands from the middle (-y)
GPU_FANS, GPU_R = (-0.80, -0.15, 0.50), 0.275
RAD = (-1.30, 1.34, 2.60, 3.32)                           # the radiator: x0, x1, z0, z1
FANS, FAN_Z = (-0.90, -0.18, 0.54), 2.96
KINK = (-1.66, 2.42)                                      # where the red strut bends

NEON = {"A": (255, 30, 50)}                               # the colour of its Neon mesh in Roblox
WEIGHTS = {"FanDisc": 1.5, "Board": 1.2, "Red*": 1.25, "Steel_Shield": 1.3, "Pump_Cap": 1.5, "Lit_Ram": 1.3, "Gpu": 1.2, "Bolts": 0.7}


def beam(a, b, w, ea=None, eb=None):
    """A straight strut from a to b, w wide, as an outline; its ends are cut square, or along the
    directions ea and eb (a strut cut upright where it meets the next)."""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    n = Vector((-t.y, t.x))

    def end(q, e):
        e = Vector(e).normalized() if e else n
        e = e if e.dot(n) > 0 else -e
        k = (w / 2) / max(abs(e.dot(n)), 0.3)
        return tuple(q + e * k), tuple(q - e * k)
    a0, a1 = end(a, ea)
    b0, b1 = end(b, eb)
    return [a0, a1, b1, b0] if (b - a).cross(n) > 0 else [a1, a0, b0, b1]


def window(a, b, w, t0=0.22, t1=0.78, share=0.36):
    """A strut with a long window let through it: its outline and the window's, point for point."""
    a, b = Vector(a), Vector(b)
    return beam(a, b, w), beam(a + (b - a) * t0, a + (b - a) * t1, w * share)


def lean(bm, top, k):
    """Shear a solid along x, so it leans: nothing moves at height `top`, the foot moves k for each unit below it."""
    for v in bm.verts:
        v.co.x += k * (top - v.co.z)
    bm.normal_update()
    return bm


def pc():
    c = K.PC(N, Z_TOP)
    add = c.add
    P_RED, P_STEEL, P_FRAME = c.t(LACQUER, 0.40, 0.92), c.t(BRUSHED, 0.16, 0.60), c.t(K.GRAPHITE, 0.15, 0.62)
    P_BLACK, P_GRAPH, P_GLOW = c.t(K.BLACK, 0.40, 0.85), c.t(K.GRAPHITE, 0.30, 0.75), kit.flat(GLOW, 0.75)
    bolts = lambda fr, d, spots, r=0.05: add("Bolts", kit.flat(K.STEEL, 0.85), *[K.bolt(fr, x, y, d, r) for x, y in spots])    # noqa: E731

    # ---- the two side frames: the same struts on both sides, in layers, each bolted over the next
    for fr, s in ((FA, 1), (FF, -1)):
        m = lambda x, z: (s * x, z)                                                                                 # noqa: E731
        up = (0, 1)
        # dark beams make the loop: along the top, down the front, down the back
        add("Frame_Top", P_FRAME, chamfer(prism(fr, beam(m(-1.27, 3.50), m(1.30, 3.38), 0.24, up, up), 0.82, 0.92), width=0.02))
        add("Frame_Front", P_FRAME, chamfer(prism(fr, beam(m(1.27, 3.43), m(1.58, 2.42), 0.26, None, (s * 0.46, -0.48)), 0.79, 0.89), width=0.02))
        add("Frame_Rear", P_FRAME, chamfer(prism(fr, beam(m(-1.29, 3.50), m(-1.78, 1.06), 0.20), 0.76, 0.855), width=0.02))
        # brushed steel along the foot, with a line of light let into it, and a shield at the front that carries the crown
        low = c.body("Steel_Beam", chamfer(prism(fr, beam(m(-1.82, 1.02), m(1.30, 0.90), 0.30, up, up), 0.80, 0.90), width=0.02), P_STEEL)
        z_at = lambda x: 1.02 - 0.12 * (x + 1.82) / 3.12                                                            # noqa: E731
        pts = [m(x, z_at(x)) for x in (-0.20, 0.86)][::s]
        low.pocket(fr, 0.90, band(pts, 0.105), 0.035)
        add("NeonA", P_GLOW, prism(fr, band(pts, 0.055), 0.875, 0.904))
        shield = K.ccw([m(0.98, 1.04), m(1.56, 0.84), m(1.88, 2.18), (m(1.42, 2.66)), m(0.90, 2.02)])
        add("Steel_Shield", P_STEEL, K.bench.plate(fr, shield, 0.84, 0.95, 0.022))
        c.picture("colour", "Steel_Shield", fr, s * 1.36, 1.74, 0.50, 0.50, "crown", depth=0.95, tol=0.01, cos=0.9, amount=0.85)
        glow = [m(1.60, 1.24), m(1.74, 1.86)][::s]
        add("NeonA", P_GLOW, prism(fr, band(glow, 0.060), 0.94, 0.962))
        # the red strut, bent: two arms with windows through them, the upper bolted over the lower
        for a, b, d0, d1 in (((-0.93, 3.46), KINK, 0.89, 1.00), (KINK, (-0.76, 0.98), 0.86, 0.97)):
            outer, inner = window(m(*a), m(*b), 0.38)
            add("Red_Arm", P_RED, chamfer(ring(fr, outer, inner, d0, d1), width=0.022))
        bolts(fr, 1.00, [m(*KINK), m(-0.99, 3.36)], r=0.062)
        bolts(fr, 0.97, [m(-0.82, 1.08)], r=0.062)
        bolts(fr, 0.92, [m(0.60, 3.41), m(-0.20, 3.45)], r=0.042)
        bolts(fr, 0.95, [m(1.06, 1.14), m(1.50, 0.98), m(1.74, 2.12), m(1.02, 2.00)], r=0.045)
        bolts(fr, 0.90, [m(-1.66, 1.01), m(-0.40, 0.965)], r=0.042)
        bolts(fr, 0.89, [m(1.36, 3.14)], r=0.042)
    # rails across, tying the two frames together
    rail = lambda x, z, y, r=0.07: K.v1.rod((x, -y, z), (x, y, z), r, sides=6)                                      # noqa: E731
    add("Frame_Rails", P_FRAME, rail(-1.27, 3.50, 0.90), rail(1.45, 3.02, 0.87), rail(*KINK, 0.94, 0.075), rail(1.56, 1.36, 0.92))

    add("NeonA", P_GLOW, K.v1.rod((1.56, -0.56, 1.36), (1.56, 0.56, 1.36), 0.088, sides=6))                           # the front rail carries a bar of light
    # ---- the deck everything stands on, and the legs: loops that splay sideways and lean out fore and aft
    add("Deck", c.t(K.GRAPHITE, 0.12, 0.50), box(-1.58, 1.42, -HALF, HALF, *DECK, e=0.02))
    nose = [(-0.50, 0.83), (0.50, 0.83), (0.63, 1.00), (0.50, 1.17), (-0.50, 1.17), (-0.63, 1.00)]                    # a steel plate on the deck's nose, a chevron of light on it
    add("Steel_Nose", P_STEEL, K.bench.plate(FX, nose, 1.40, 1.47, 0.02))
    add("NeonA", P_GLOW, prism(FX, band([(-0.34, 1.06), (0.0, 0.93), (0.34, 1.06)], 0.055), 1.46, 1.482))
    bolts(FX, 1.47, [(-0.50, 1.00), (0.50, 1.00)], r=0.04)
    outer = [(-1.12, 0.0), (1.12, 0.0), (0.84, 0.84), (-0.84, 0.84)]
    inner = [(-0.79, 0.20), (0.79, 0.20), (0.645, 0.64), (-0.645, 0.64)]
    add("Steel_Leg", P_STEEL, chamfer(lean(ring(FX, outer, inner, 0.86, 1.16), 0.84, 0.42), width=0.03))
    add("Red_Leg", P_RED, chamfer(lean(ring(FX, outer, inner, -1.40, -1.10), 0.84, -0.42), width=0.03))

    # ---- the wall that carries the board, and what stands on it
    add("Tray", P_GRAPH, box(-1.45, 1.36, TRAY, TRAY + 0.06, DECK[1] - 0.02, 3.28, e=0.0))
    c.picture("colour", "Tray", FF, 0.045, 2.09, 2.81, 2.38, "tray-back", depth=TRAY + 0.06)
    d = -TRAY
    P.board(c, FA, *BOARD, d)
    top = d + 0.04
    add("Covers", c.t(K.GRAPHITE, 0.45, 0.92), prism(FA, cutrect(-1.08, 2.22, 0.30, 0.66, 0.07), top, top + 0.32),             # over the sockets
        prism(FA, cutrect(-0.42, 2.515, 0.78, 0.11, 0.04), top, top + 0.20))
    add("NeonA", P_GLOW, prism(FA, rect(-1.08, 2.22, 0.045, 0.46), top + 0.31, top + 0.332))
    for k in range(3):                                                                                              # small lit bars low on the wall
        add("NeonA", P_GLOW, prism(FA, rect(-1.375, 1.16 + 0.14 * k, 0.09, 0.07), d - 0.01, d + 0.03))
    P.pump(c, FA, *PUMP, top, r=0.30, out=0.30, pic="cap", paint=c.t(BRUSHED, 0.30, 0.80))
    add("Steel_Manifold", P_STEEL, box(PUMP[0] + 0.24, PUMP[0] + 0.44, -0.02, TRAY - 0.03, 1.94, 2.30, e=0.02))
    P.memory(c, FA, *RAM, top, n=4, pitch=0.115, h=0.92, t=0.07, out=0.30, pic="ram")

    # the card: standing proud on a bracket, three dark fans, slashes of light
    gx0, gx1, gz0, gz1, gd = GPU
    card = c.body("Gpu", box(gx0, gx1, -gd, -gd + 0.30, gz0, gz1, e=0.03), c.t(K.GRAPHITE, 0.28, 0.70))
    for x in GPU_FANS:
        P.well_fan(c, card, FA, gd, x, (gz0 + gz1) / 2, r=GPU_R, depth=0.08, pic="fan-gpu", light=None)
    c.picture("colour", "Gpu", FA, (gx0 + gx1) / 2, (gz0 + gz1) / 2, gx1 - gx0, gz1 - gz0, "gpu", depth=gd, tol=0.02, cos=0.9)
    for x in (-0.475, 0.175):
        add("NeonA", P_GLOW, prism(FA, [(x - 0.13, gz1 - 0.115), (x + 0.07, gz1 - 0.115), (x + 0.13, gz1 - 0.065), (x - 0.07, gz1 - 0.065)], gd - 0.01, gd + 0.014),
            prism(FA, [(x - 0.07, gz0 + 0.065), (x + 0.13, gz0 + 0.065), (x + 0.07, gz0 + 0.115), (x - 0.13, gz0 + 0.115)], gd - 0.01, gd + 0.014))
    add("NeonA", P_GLOW, prism(UP, rect(-0.15, -gd + 0.15, 1.60, 0.06), gz1 - 0.02, gz1 + 0.012))
    add("Steel_Bracket", P_STEEL, box(-1.37, gx0 + 0.02, -gd - 0.03, -gd + 0.34, gz0 - 0.04, gz1 + 0.05, e=0.02))                  # the card's end plate, and two arms back to the wall
    add("Frame_Arms", P_FRAME, *[box(-1.35, -1.27, -gd + 0.33, TRAY + 0.01, z, z + 0.10, e=0.015) for z in (gz0 + 0.02, gz1 - 0.12)])
    add("Covers", P_BLACK, box(-0.70, 0.30, -gd + 0.29, TRAY - 0.03, gz0 + 0.03, gz0 + 0.08, e=0.0))                          # the riser's ribbon, card to board

    # the radiator along the top, its three fans facing out, the tank the hoses climb into
    rx0, rx1, rz0, rz1 = RAD
    add("Rad", P_BLACK, box(rx0, rx1, -0.20, TRAY + 0.01, rz0, rz1, e=0.02))
    c.picture("colour", "Rad", UP, (rx0 + rx1) / 2, (-0.20 + TRAY + 0.01) / 2, rx1 - rx0, TRAY + 0.21, "rad-top", depth=rz1)
    for x in FANS:
        P.fan(c, FA, x, FAN_Z, 0.20, half=0.34, depth=0.22, pic="fan")
    add("Rad_Tank", P_BLACK, box(0.91, rx1 - 0.02, -0.42, -0.19, rz0 - 0.02, rz1 - 0.02, e=0.02))
    hose = c.t(K.RUBBER, 0.55, 1.0)
    mx = PUMP[0] + 0.34
    for z, x1, y in ((2.20, 1.02, -0.335), (2.04, 1.22, -0.275)):                                                   # the upper hose turns up first, so the two nest
        P.tube(c, "Hoses", hose, [(mx, 0.0, z), (mx, y, z), (x1, y, z), (x1, y, rz0)], 0.058, radius=0.26, fit=c.t(BRUSHED, 0.35, 0.90))

    # cables: a combed loom on the wall beside the board, and the card's own, down into the deck
    red, black = c.t(SLEEVE, 0.40, 0.95), c.t(K.BLACK, 0.5, 0.95)
    P.bundle(c, "Cables", [red, black], [(0.98, TRAY + 0.03, 2.42), (0.98, 0.13, 2.28), (0.98, 0.13, 1.36), (0.98, TRAY + 0.03, 1.22)], 6, 0.07, r=0.03,
             spread=(1, 0, 0), radius=0.10)
    add("Combs", P_BLACK, box(0.77, 1.19, 0.08, 0.18, 1.79, 1.85, e=0.0))
    P.bundle(c, "Cables", [black, red], [(gx1 - 0.05, -0.63, 1.45), (1.17, -0.63, 1.45), (1.17, -0.63, DECK[1] - 0.02)], 4, 0.075, r=0.031,
             spread=(0, 0, 0), nest=[(0, 0, 1), (1, 0, 1), (1, 0, 0)])

    # ---- behind the wall: the supply, and its cables climbing to their openings
    add("Psu", P_GRAPH, box(-1.36, -0.04, TRAY + 0.05, 0.76, DECK[1] - 0.02, 1.70, e=0.02))
    c.picture("colour", "Psu", FF, 0.70, 1.31, 1.32, 0.78, "psu", depth=0.76)
    c.picture("colour", "Psu", FK, -0.555, 1.31, 0.41, 0.78, "psu-rear", depth=1.36)
    P.bundle(c, "Cables", [red, black], [(-0.62, 0.52, 1.68), (-0.62, 0.52, 2.24), (-0.62, TRAY + 0.03, 2.42)], 6, 0.07, r=0.03, spread=(1, 0, 0), radius=0.12)
    P.bundle(c, "Cables", [black, red], [(-0.06, 0.50, 1.30), (0.84, 0.50, 1.30), (1.00, TRAY + 0.03, 1.30)], 5, 0.07, r=0.03, spread=(0, 0, 1), radius=0.12)
    return c.done()


def paint(p, c):
    jp = K.jp
    red, steel = p.part("Red*"), p.part("Steel*", "Fittings")
    dark = p.part("Frame*", "Deck", "Tray", "Rad*", "Psu")
    bolts = p.part("Bolts")

    # colour first
    p.vary(red, 0.035, 0.6, warm=0.03)
    p.vary(dark, 0.05, 0.5)
    jp.brushed(p, steel, axis=0, amount=0.09)
    K.jobs(p, c, "colour")

    # light and shadow
    K.shade(p, occlusion=0.70, light=0.22, edge=0.22)
    p.edges(0.020, 0.30, mask=red, colour=(1.0, 0.62, 0.56))                                # lacquer: a bright line on every fold
    for at, width, amount in ((0.55, 0.18, 0.17), (-0.35, 0.09, 0.10), (1.75, 0.22, 0.13)):   # and slanted reflections across it
        p.sheen(red, (0.64, 0.0, 0.77), at, width, amount, colour=(1.0, 0.72, 0.66))
    jp.gloss(p, red, (0.35, -0.55, 0.75), power=6.0, amount=0.12, colour=(1.0, 0.78, 0.72))
    p.edges(0.020, 0.30, mask=steel, colour=(0.95, 0.97, 1.0))
    p.sheen(steel, (0.64, 0.0, 0.77), 1.55, 0.30, 0.14)
    jp.gloss(p, bolts, (0.4, -0.4, 0.8), power=4.0, amount=0.30)

    # what is lit is painted lit
    lit = K.lit(p)
    p.colour[lit] = p.base[lit]
    K.jobs(p, c, "lit")
    gx0, gx1, gz0, gz1, gd = GPU                                                            # the card's fans are not lit, but are laid on here with the lit ones: `K.lit` clears every fan
    x, z, dd = p.plane(FA)
    for fx in GPU_FANS:
        m = p.part("FanDisc") & p.facing(FA.n, 0.3) & (np.hypot(x - fx, z - (gz0 + gz1) / 2) < GPU_R + 0.01) & (np.abs(dd - (gd - 0.06)) < 0.05)
        p.decal(m, FA, fx, (gz0 + gz1) / 2, 2 * GPU_R, 2 * GPU_R, c.art("fan-gpu"))
        p.occlude(0.35, mask=m)
    neon = p.part("NeonA")
    p.add(neon, (1.0, 0.78, 0.66), 0.22 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near
    glow = neon | p.part("Lit_Ram") | (p.part("FanDisc") & (p.P[..., 2] > 2.5))
    wall = ~(lit | p.part("Pump_Cap"))
    frames = red | steel | p.part("Frame*")
    p.spill(glow, (1.0, 0.16, 0.12), radius=0.30, amount=0.45, onto=wall & ~frames, points=900)
    p.spill(glow, (1.0, 0.16, 0.12), radius=0.10, amount=0.30, onto=wall & frames, points=900)
