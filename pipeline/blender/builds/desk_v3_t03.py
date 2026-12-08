"""Tier 3, the modern gaming desk (after the third desk of the earlier collection).

The first gaming desk of the ladder, and the partner of the red budget gaming PC. In order of
importance: the racing-red Z legs, which lean forward under a black top and give the desk its
silhouette; the red light (a line in the top's front edge, a line down each leg, a bar under the
monitor, the keyboard's backlight); then the black carbon top with its scooped front and cut corners,
and what stands on it: one screen with a racing game, a keyboard, a mouse, a long mat with a red
stitched rim, two small speakers, a headset on a hook, a can in the cup ring.

The red light leaves as NeonA. The equipment is `G_...`; the desk, the hook, the cup ring and the can
are the furniture.
"""
import math

import numpy as np

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import FA, FK, FX, TOP, UP, band, box, ccw, chamfer, cutrect, kit, lathe, ngon, prism, rect, ring

N = 3
RED, GLOW, CARBON, CLOTH = D.X[0], D.X[1], D.X[2], D.X[3]
NEON = {"A": (255, 40, 40)}                                        # the colour of its Neon mesh in Roblox
W, DEP, THICK = 8.4, 3.5, 0.26
X1, Y1 = W / 2, DEP / 2
Z0 = TOP - THICK
SCOOP = (1.55, 1.95, 1.48)                                         # the scoop: half-width at its floor, at its mouth, and its floor (y = -1.48)
LEG_X, LEG_T = 3.50, 0.36                                          # a leg's middle (x) and thickness
MON = (0.0, 0.92)
WEIGHTS = {"G_Pad*": 1.2, "G_Screen": 1.7, "G_Keys": 1.6, "G_Lit_Kb": 0.8, "G_Mat": 1.1, "G_Speaker": 1.2, "Top": 1.0, "Legs": 0.85, "Frame": 0.6, "Tray": 0.75,
           "Bar": 0.6, "Feet": 0.6, "G_Stand": 0.8}

# the Z of a leg, in the side elevation (y, z): the foot bar, the diagonal leaning forward, the bar under the top
LEG = [(-1.62, 0.10), (1.52, 0.10), (1.52, 0.42), (-1.00, 0.42), (1.22, 2.24), (1.22, 2.56), (-1.25, 2.56), (-1.25, 2.24), (0.60, 2.24), (-1.62, 0.42)]
LEG_LINE = [(-1.044, 0.638), (0.644, 2.022)]                         # the line of light down the diagonal


def top_outline():
    a, b, f = SCOOP
    c = 0.36
    return [(-X1 + c, -Y1), (-b, -Y1), (-a, -f), (a, -f), (b, -Y1), (X1 - c, -Y1), (X1, -Y1 + c), (X1, Y1 - c), (X1 - c, Y1), (-X1 + c, Y1), (-X1, Y1 - c), (-X1, -Y1 + c)]


def desk():
    c = D.Desk(N, 5.7)
    add = c.add
    carbon, black = c.t(CARBON, 0.20, 0.64), c.t(D.BLACK, 0.40, 0.90)
    red, steel = c.t(RED, 0.30, 0.92), c.t(D.GUNMETAL, 0.35, 0.90)
    glow = kit.flat(GLOW, 0.75)

    # the top: black carbon, cut corners, a scoop where the player sits; red light let into its front edge
    top = c.body("Top", chamfer(prism(UP, top_outline(), Z0, TOP), width=0.03), carbon)
    zl = Z0 + THICK / 2
    top.line("NeonA", FA, SCOOP[2], 0.0, zl, 2.74, 0.105, glow)
    for sx in (-1, 1):
        top.line("NeonA", FA, Y1, sx * 2.92, zl, 1.56, 0.105, glow)
    for fr in (FX, FK):                                                                   # a red steel rail let into each end
        top.seat("Trim", fr, X1, cutrect(0.0, zl, 2.30, 0.15, 0.03), red, depth=0.03, proud=0.03)

    # the subframe under it: a black box, a slotted plate along its front, a honeycomb panel at the back
    xin = LEG_X - LEG_T / 2 + 0.02
    add("Frame", black, box(-xin, xin, -1.14, 1.26, 2.54, Z0 + 0.01, e=0.02))
    c.picture("colour", "Frame", FA, 0.0, 2.635, 2 * xin - 0.3, 0.13, "vents", depth=1.14, tol=0.01, cos=0.9)
    add("Panel", black, box(-xin + 0.012, xin - 0.012, 1.04, 1.12, 1.36, 2.55, e=0.0))
    c.picture("lit", "Panel", FA, 0.0, 1.955, 2 * xin, 1.19, "panel", depth=-1.04, tol=0.01, cos=0.9)
    c.picture("lit", "Panel", D.FF, 0.0, 1.955, 2 * xin, 1.19, "panel", depth=1.12, tol=0.01, cos=0.9)
    add("Tray", black, box(-2.30, 2.30, 0.46, 1.05, 2.27, 2.55, e=0.02))                   # the cable tray, hung behind the frame's front
    add("Bar", steel, prism(FX, ngon(1.28, 0.26, 0.13, 6), -xin, xin))

    # the legs: red steel Zs that lean forward, a line of light down each, black feet
    for fr, sign in ((FX, 1), (FK, -1)):
        pts = ccw([(sign * y, z) for y, z in LEG])
        d0, d1 = LEG_X - LEG_T / 2, LEG_X + LEG_T / 2
        leg = c.body("Legs", chamfer(prism(fr, pts, d0, d1), width=0.022), red)
        line = [(sign * y, z) for y, z in LEG_LINE][::sign]
        leg.pocket(fr, d1, band(line, 0.15), 0.035)
        add("NeonA", glow, prism(fr, band(line, 0.085), d1 - 0.025, d1 + 0.004))
        for y0, y1 in ((-0.95, -0.25), (0.10, 0.80)):                                    # lightening slots in the bar under the top
            leg.pocket(fr, d1, ccw([(sign * y0, 2.34), (sign * y1, 2.34), (sign * (y1 + 0.12), 2.46), (sign * (y0 + 0.12), 2.46)]), 0.05)
        leg.pocket(fr, d1, ccw([(sign * 0.20, 0.20), (sign * 1.25, 0.20), (sign * 1.25, 0.32), (sign * 0.32, 0.32)]), 0.05)
        x = sign * LEG_X
        add("Feet", c.t(D.RUBBER, 0.5, 1.0), box(x - 0.25, x + 0.25, -1.68, -1.06, 0.0, 0.115, e=0.02), box(x - 0.25, x + 0.25, 0.96, 1.58, 0.0, 0.115, e=0.02))
        add("Bolts", steel, *[D.bolt(fr, sign * y, z, d1, r=0.045) for y, z in ((-1.12, 2.40), (1.07, 2.40), (-1.45, 0.26), (1.40, 0.26))])

    # the headset's hook at the left end, the cup ring at the right with a can in it
    ha, hb = -X1 - 0.36, -X1 + 0.12
    add("Hook", steel, chamfer(prism(FA, [(ha, Z0 - 0.14), (hb, Z0 - 0.14), (hb, Z0 + 0.01), (ha + 0.09, Z0 + 0.01), (ha + 0.09, Z0 + 0.11), (ha, Z0 + 0.11)], 0.23, 0.47), width=0.015))
    hx, hy, hr = -X1 - 0.13, -0.35, 0.42
    hz = Z0 + 0.03 - hr                                                                   # the band's centre: its crown rests on the hook
    arc = [(hx, hy + hr * math.cos(a), hz + hr * math.sin(a)) for a in np.linspace(math.radians(-18), math.radians(198), 13)]
    add("G_Headset", c.t(D.BLACK, 0.45, 0.95), D.common.soft(kit.pipe(arc, 0.05, sides=8)))
    for s in (-1, 1):
        cy_, cz_ = hy + s * (hr - 0.02), hz - 0.28
        out, inn = D.Frame((hx, cy_, cz_), (0, s, 0)), D.Frame((hx, cy_, cz_), (0, -s, 0))
        add("G_Headset", c.t(D.BLACK, 0.45, 0.95), lathe(out, 0, 0, [(0.32, -0.03), (0.32, 0.08), (0.25, 0.14), (0.0, 0.14)], sides=12))
        add("G_HeadsetRing", glow, ring(out, ngon(0, 0, 0.235, 12), ngon(0, 0, 0.17, 12), 0.10, 0.155))
        add("G_HeadsetPad", c.t(CLOTH, 0.30, 0.85), D.common.soft(lathe(inn, 0, 0, [(0.30, 0.02), (0.30, 0.10), (0.21, 0.15), (0.13, 0.10), (0.0, 0.10)], sides=12)))
    cx_, cy_ = X1 + 0.40, -0.55
    add("Cup", steel, box(X1 - 0.08, X1 + 0.16, cy_ - 0.11, cy_ + 0.11, Z0 - 0.04, Z0 + 0.05, e=0.012), ring(UP, ngon(cx_, cy_, 0.36, 16), ngon(cx_, cy_, 0.265, 16), Z0 + 0.015, Z0 + 0.085))
    add("Can", c.t(RED, 0.35, 0.95), lathe(UP, cx_, cy_, [(0.22, Z0 - 0.26), (0.27, Z0 - 0.20), (0.27, Z0 + 0.46), (0.245, Z0 + 0.50), (0.0, Z0 + 0.50)], sides=12))
    add("CanTop", c.t(D.STEEL, 0.45, 0.95), lathe(UP, cx_, cy_, [(0.235, Z0 + 0.48), (0.235, Z0 + 0.535), (0.20, Z0 + 0.56), (0.18, Z0 + 0.54), (0.0, Z0 + 0.54)], sides=12))
    c.picture("colour", "Can", FA, cx_, Z0 + 0.14, 0.56, 0.70, "can", cos=0.25)
    c.picture("colour", "Top", UP, 3.62, -0.98, 0.84, 0.84, "chevrons", depth=TOP, tol=0.01, cos=0.9)      # white marks painted on the carbon

    # the screen: one 27-inch panel on a V foot, a bar of red light under it and two behind
    mx, my = MON
    m = P.monitor(c, mx, my, TOP, 3.44, 2.02, "screen", lift=0.66, t=0.12, bezel=0.055, chin=0.07, stand=None)
    fr, back = m["fr"], m["back"]
    cz = 0.66 + 2.02 / 2
    add("G_Stand", steel, chamfer(prism(fr, rect(0, (cz + 0.03) / 2, 0.30, cz - 0.03), back - 0.09, back + 0.01), width=0.02))
    foot = [(-1.10, -0.50), (-0.84, -0.50), (0.0, 0.14), (0.84, -0.50), (1.10, -0.50), (0.17, 0.42), (-0.17, 0.42)]
    add("G_Stand", steel, chamfer(prism(P.top(mx, my, TOP - 0.012), ccw(foot), 0.0, 0.085), width=0.02))
    add("NeonA_Mon", glow, prism(fr, rect(0, 0.66 - 0.035, 2.6, 0.05), -0.10, -0.015))
    for sx in (-1, 1):
        add("NeonA_Mon", glow, prism(fr, rect(sx * 0.98, cz, 0.06, 1.16), back - 0.012, back + 0.02))

    # keyboard, mouse, mat
    P.mat(c, 0.0, -0.62, TOP - 0.01, 6.0, 1.78, pic="mat", t=0.04, r=0.10, paint=c.t(CARBON, 0.40, 0.70))
    add("G_MatRim", c.t(CLOTH, 0.35, 0.80), prism(P.top(0.0, -0.62, TOP - 0.03), D.rrect(0, 0, 6.06, 1.84, 0.13), 0.0, 0.046))      # its stitched red rim
    zm = TOP + 0.02
    P.keyboard(c, -0.55, -0.60, zm, w=3.12, d=1.12, layout="tkl", pic="keys", glow="kbglow", lit=True, case=c.t(D.BLACK, 0.50, 0.95), caps=kit.flat(D.BLACK, 0.5),
               front=0.10, back=0.26)
    P.mouse(c, 2.05, -0.62, zm, yaw=-5, body=c.t(D.BLACK, 0.50, 0.95), accent=glow, wheel=kit.flat(GLOW, 0.6), light="G_Lit_Mouse")

    # a game pad lying at the right end of the top
    gt = P.top(3.52, 0.10, TOP - 0.01, -24)
    k = 1.22
    pad = [(-0.42, 0.16), (-0.30, 0.27), (0.30, 0.27), (0.42, 0.16), (0.52, -0.22), (0.42, -0.36), (0.27, -0.32), (0.17, -0.07), (-0.17, -0.07), (-0.27, -0.32), (-0.42, -0.36), (-0.52, -0.22)]
    add("G_Pad", c.t(D.BLACK, 0.50, 0.95), chamfer(prism(gt, ccw([(x * k, y * k) for x, y in pad]), 0.0, 0.19), width=0.035))
    for px, py in ((-0.27, 0.10), (0.11, -0.01)):                                            # two sticks
        add("G_PadStick", c.t(D.RUBBER, 0.6, 1.0), lathe(gt, px * k, py * k, [(0.045, 0.17), (0.045, 0.25), (0.085, 0.26), (0.085, 0.29), (0.0, 0.29)], sides=10))
    for px, py in ((0.27, 0.16), (0.34, 0.09), (0.20, 0.09), (0.27, 0.02)):                   # four buttons
        add("G_PadKeys", kit.flat(GLOW, 0.55), lathe(gt, px * k, py * k, [(0.034, 0.18), (0.034, 0.215), (0.0, 0.215)], sides=8))
    cross = [(-0.12, 0.02), (-0.06, 0.02), (-0.06, 0.06), (-0.02, 0.06), (-0.02, 0.12), (-0.06, 0.12), (-0.06, 0.16), (-0.12, 0.16), (-0.12, 0.12), (-0.16, 0.12), (-0.16, 0.06), (-0.12, 0.06)]
    add("G_PadKeys", kit.flat(D.WHITE, 0.8), prism(gt, ccw([(x * k, y * k) for x, y in cross]), 0.18, 0.212))
    add("G_Lit_Pad", glow, prism(gt, rect(0, 0.27 * k + 0.012, 0.40 * k, 0.05), 0.07, 0.13))

    # two small speakers at the back corners, turned in
    for sx in (-1, 1):
        sf = P.face(sx * 3.30, 1.02, TOP - 0.01, sx * 24)
        add("G_Speaker", c.t(D.BLACK, 0.45, 0.90), chamfer(prism(sf, cutrect(0, 0.60, 0.74, 1.20, 0.05), -0.62, 0.0), width=0.025))
        add("G_SpeakerFace", kit.flat(D.DARK, 0.9), prism(sf, rect(0, 0.60, 0.62, 1.08), -0.01, 0.012))
        c.picture("colour", "G_SpeakerFace", sf, 0, 0.60, 0.62, 1.08, "speaker", depth=0.012, tol=0.01, cos=0.9)
    return c.done()


def weave(p, mask, cell=0.062, amount=0.12):
    """Carbon cloth under lacquer, painted: a twill of two threads, each lighter along its middle."""
    q = p.P[mask]
    u, v = q[:, 0] / cell, q[:, 1] / cell
    warp = ((np.floor(u) + np.floor(v)) % 4) < 2
    fu, fv = u - np.floor(u), v - np.floor(v)
    thread = np.where(warp, np.sin(np.pi * fv), np.sin(np.pi * fu)) - 0.55
    k = 1.0 + amount * thread * np.where(warp, 1.0, 0.55)
    p.colour[mask] = np.clip(p.colour[mask] * k[:, None], 0.0, 1.0)


def paint(p, c):
    jp = D.jp
    up = p.facing((0, 0, 1), 0.8)
    top = p.part("Top")
    legs = D.part(p, "Legs", "Trim")
    black = D.part(p, "Frame", "Panel", "Tray", "G_Mon", "G_Kb", "G_Speaker", "G_Mouse", "G_Pad")
    steel = D.part(p, "Bar", "Hook", "Cup", "Bolts", "G_Stand", "CanTop")

    # what things are made of
    weave(p, top & up)
    p.sheen(top & up, (1.0, 0.9, 0.0), 1.2, 1.6, amount=0.07, colour=(0.75, 0.82, 1.0))     # lacquer: a broad cool reflection across the carbon
    p.sheen(top & up, (1.0, 0.9, 0.0), -2.6, 0.5, amount=0.05, colour=(0.75, 0.82, 1.0))
    p.vary(legs, 0.035, 0.7, seed=4, warm=0.03)
    p.gradient(legs, 2, 0.1, 2.6, dark=0.90, bright=1.06)
    p.vary(black, 0.03, 0.6, seed=6)
    jp.brushed(p, steel, axis=0, amount=0.06)
    D.jobs(p, c, "colour")
    if D.has(p, "Tray"):                                                                   # the tray's sides are wire: fine upright slots
        tray = p.part("Tray") & ~up & ~p.facing((0, 0, -1), 0.8)
        jp.ribs(p, tray, axis=0, pitch=0.10, colour=(0.10, 0.10, 0.13), amount=0.7)

    # light and shadow; the red steel catches a little along its edges, nothing else is outlined
    D.shade(p, occlusion=0.74, light=0.20, edge=0.08)
    p.edges(0.018, 0.16, mask=legs | steel, colour=(1.0, 0.92, 0.90))

    # what is lit is painted lit
    lit = D.lit(p) | D.part(p, "G_HeadsetRing")
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    neon = D.part(p, "NeonA*", "G_Lit_Mouse", "G_HeadsetRing")
    if neon.any():
        p.add(neon, (1.0, 0.72, 0.62), 0.34 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))

    # and its light falls on what is near
    rest = ~(lit | D.part(p, "Panel"))
    redl = (1.0, 0.16, 0.14)
    if D.has(p, "NeonA_Mon"):
        p.spill(p.part("NeonA_Mon"), redl, radius=0.62, amount=0.34, onto=rest & D.part(p, "Top", "G_Mon", "G_Mat"), points=700)
    p.spill(D.part(p, "NeonA"), redl, radius=0.22, amount=0.42, onto=rest & D.part(p, "Top", "Legs", "Frame", "Feet", "Trim"), points=1100, seed=5)
    if D.has(p, "G_Lit_Kb"):
        p.spill(p.part("G_Lit_Kb"), redl, radius=0.20, amount=0.40, onto=rest & D.part(p, "G_Kb", "G_Mat"), points=600, seed=7)
    if D.has(p, "G_Lit_Mouse"):
        p.spill(p.part("G_Lit_Mouse"), redl, radius=0.22, amount=0.40, onto=rest & D.part(p, "G_Mat", "G_Mouse"), points=200, seed=8)
    if D.has(p, "Panel"):                                                                  # the panel's light on the floor bar and the tray under the desk
        p.spill(p.part("Panel"), redl, radius=0.8, amount=0.22, onto=rest & D.part(p, "Bar", "Tray", "Frame", "Legs"), points=500, seed=9)
    if D.has(p, "G_Screen"):
        p.spill(p.part("G_Screen"), (1.0, 0.62, 0.42), radius=1.0, amount=0.16, onto=rest & D.part(p, "G_Keys", "G_Kb", "G_Mat", "G_Mouse"), points=500, seed=11)
