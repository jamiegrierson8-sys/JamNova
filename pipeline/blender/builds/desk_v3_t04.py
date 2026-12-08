"""Tier 4, the pro gaming desk (after the approved `gaming-desk-v4` setup, the old tier 4).

The first desk that looks professional: warm oak on charcoal steel. In order of importance: the
thick butcher-block top held between two steel end caps, over a row of three oak drawers with a line
of violet light above them; the two screens floating on one clamped pole (a wide one for the game,
an upright one for chat) over an oak shelf that carries a pair of speakers; then the frame itself:
two trapezoid end frames, a foot rail, a cross-brace behind. Small things: a compact keyboard in
cream, charcoal and violet, a macro pad, a headset on a hook at the right end.

The violet light (under the top's front edge, under the shelf) leaves as NeonA. Screens, keyboard,
mouse, mat, pad, speakers, headset and the monitor pole are equipment (`G_...`).
"""
import math

import numpy as np

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import FA, FF, FX, TOP, UP, box, chamfer, cutrect, kit, lathe, ngon, prism, rect, ring, v1

N = 4
GLOW, INDIGO, PAD, CHAR = D.X[0], D.X[1], D.X[2], D.X[3]
NEON = {"A": (150, 84, 255)}
THICK = 0.34
Z0 = TOP - THICK                                                  # the underside of the top
XT, YT = 4.30, 1.95                                               # half the top
XF = (4.08, 4.38)                                                 # an end frame, across
CASE = (-4.09, 4.09, -1.80, 0.35, Z0 - 0.72, Z0 + 0.01)           # the drawer case
SH0, SH1, SHX, SHY = TOP + 0.42, TOP + 0.60, 3.9, (0.62, 1.72)    # the shelf
POLE = (1.38, 1.82)
MAIN = (-0.75, 1.30, 0.0, 3.70, 2.15, 0.30)                       # x, y, yaw, w, h, lift over the shelf
SIDE = (2.35, 1.15, 24.0, 1.75, 2.95, 0.22)
KB = (-0.30, -0.98)
STAVE, BLOCK = 0.26, 1.45                                         # the butcher block: a stave's width, a block's length
WEIGHTS = {"G_Screen*": 1.5, "G_Keys": 1.6, "G_Lit_Pad": 1.4, "G_Spk*": 1.1, "Frame": 0.8, "Case": 0.7, "Brace": 0.8, "Feet": 0.6, "Rail": 0.8, "Low": 0.8, "Gusset": 0.9,
           "G_Arm": 0.6, "Bracket": 0.6, "G_Mat": 0.8}


def _closed(r, d0, d1):
    return [(0.0, d0), (r, d0), (r, d1), (0.0, d1)]


def desk():
    c = D.Desk(N, 6.7)
    add = c.add
    oak, oak_l = c.t(D.OAK, 0.22, 0.74), c.t(D.OAK, 0.30, 0.82)
    char, char_l = c.t(CHAR, 0.12, 0.62), c.t(CHAR, 0.34, 0.82)
    steel, black = c.t(D.STEEL, 0.35, 0.90), c.t(D.BLACK, 0.45, 0.90)
    glow = kit.flat(GLOW, 0.8)

    # the top between its two end caps
    add("Top", oak, chamfer(prism(UP, rect(0, 0, 2 * XT, 2 * YT), Z0, TOP), width=0.035))
    for s in (-1, 1):
        x0, x1 = sorted((s * (XT - 0.02), s * (XT + 0.28)))
        add("Cap", char_l, box(x0, x1, -YT - 0.08, YT + 0.08, Z0 - 0.14, TOP + 0.035, e=0.03, top=0.03))
        for y in (-1.55, 0.0, 1.55):
            add("Bolts", steel, D.bolt(UP, s * (XT + 0.13), y, TOP + 0.035, r=0.055))

    # the end frames: a trapezoid of flat bar, wider at the top, on two adjustable feet
    outer = [(-1.45, 0.10), (1.45, 0.10), (1.80, Z0 + 0.01), (-1.80, Z0 + 0.01)]
    inner = [(-1.10, 0.42), (1.10, 0.42), (1.42, Z0 - 0.34), (-1.42, Z0 - 0.34)]
    for s in (-1, 1):
        d0, d1 = sorted((s * XF[0], s * XF[1]))
        add("Frame", char, chamfer(ring(FX, outer, inner, d0, d1), width=0.02))
        for y in (-1.15, 1.15):
            add("Feet", steel, lathe(UP, s * (XF[0] + XF[1]) / 2, y, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.05), (0.07, 0.07), (0.07, 0.115), (0.0, 0.115)], sides=10))
        fr = FX if s > 0 else D.FK
        add("Gusset", char_l, prism(FX, [(-1.13, 0.41), (1.13, 0.41), (1.20, 0.84), (-1.20, 0.84)], *sorted((s * 4.19, s * 4.27))))   # a slotted plate low in the frame
        c.picture("colour", "Gusset", fr, 0.0, 0.625, 1.70, 0.25, "slots", depth=4.27, tol=0.01, cos=0.9)
        for y, z in ((-1.28, 0.26), (1.28, 0.26), (-1.60, Z0 - 0.16), (1.60, Z0 - 0.16)):
            add("Bolts", steel, D.bolt(fr, s * y, z, XF[1], r=0.05))
    add("Rail", steel, v1.rod((-XF[1] + 0.03, -1.36, 0.62), (XF[1] - 0.03, -1.36, 0.62), 0.055, sides=10))
    # the cross-brace behind, tied to the frames' back bars
    for k, (za, zb, y0) in enumerate(((0.62, 2.20, 1.47), (2.20, 0.62, 1.44))):
        add("Brace", char, prism(FF, D.band([(-XF[0] - 0.05, za), (XF[0] + 0.05, zb)], 0.13), y0, y0 + 0.04))
    add("Brace", char_l, lathe(FF, 0.0, 1.41, [(0.0, 1.43), (0.17, 1.43), (0.17, 1.535), (0.0, 1.535)], sides=10))
    add("Bolts", steel, D.bolt(FF, 0.0, 1.41, 1.535, r=0.06))

    # a low oak shelf across the frames' bottom bars, and a subwoofer on it
    add("Low", oak, chamfer(prism(UP, rect(0, 0.60, 2 * XF[0] + 0.02, 0.96), 0.41, 0.55), width=0.025))
    fr = P.face(-2.55, 0.16, 0.54, 0.0)
    sub = c.body("G_Sub", chamfer(prism(fr, rect(0, 0.50, 1.24, 1.02), -0.86, 0.0), width=0.03), black, floor=kit.flat(D.DARK, 0.6))
    sub.pocket(fr, 0.0, ngon(-0.12, 0.52, 0.37, 18), 0.09)
    sub.pocket(fr, 0.0, D.rrect(0.44, 0.52, 0.13, 0.62, 0.06, steps=2), 0.09)
    add("G_SpkCone", c.t(D.GRAPHITE, 0.30, 0.90), lathe(fr, -0.12, 0.52, [(0.366, -0.095), (0.366, -0.018), (0.33, -0.014), (0.13, -0.07), (0.0, -0.07)], sides=18))
    add("G_SpkCap", kit.flat(PAD, 0.75), lathe(fr, -0.12, 0.52, [(0.125, -0.072), (0.10, -0.04), (0.055, -0.024), (0.0, -0.02)], sides=12))
    add("G_Lit_Led", kit.flat(GLOW, 0.95), prism(fr, rect(0.44, 0.94, 0.05, 0.05), -0.01, 0.012))

    # the drawer case under the front of the top: three oak fronts with bar pulls, the violet line above them
    x0, x1, y0, y1, z0, z1 = CASE
    case = c.body("Case", box(x0, x1, y0, y1, z0, z1, e=0.0), char)
    cz = (z0 + Z0) / 2 - 0.035
    for cx in (-2.76, 0.0, 2.76):
        case.seat("Drawer", FA, -y0, cutrect(cx, cz, 2.58, 0.50, 0.03), oak_l, depth=0.03, proud=0.04)
        yp = y0 - 0.04 - 0.105
        add("Pull", steel, v1.rod((cx - 0.72, yp, cz), (cx + 0.72, yp, cz), 0.036, sides=8))
        for sx in (-0.55, 0.55):
            add("Pull", steel, v1.rod((cx + sx, y0 - 0.02, cz), (cx + sx, yp, cz), 0.028, sides=6))
    c.picture("colour", "Case", FF, 0.0, (z0 + z1) / 2, x1 - x0, z1 - z0, "back", depth=y1, tol=0.01, cos=0.9)
    add("NeonA_Top", glow, box(-4.08, 4.08, y0 - 0.05, y0 + 0.01, Z0 - 0.075, Z0 + 0.01, e=0.0))

    # the shelf on three steel brackets, a line of light under its front edge
    add("Shelf", oak_l, chamfer(prism(UP, rect(0, (SHY[0] + SHY[1]) / 2, 2 * SHX, SHY[1] - SHY[0]), SH0, SH1), width=0.03))
    for x in (-3.25, 0.25, 3.25):
        add("Bracket", char, chamfer(prism(FX, [(0.74, TOP - 0.01), (1.60, TOP - 0.01), (1.52, SH0 + 0.01), (0.84, SH0 + 0.01)], x - 0.07, x + 0.07), width=0.015))
    add("NeonA_Shelf", glow, box(-SHX + 0.15, SHX - 0.15, SHY[0] + 0.05, SHY[0] + 0.115, SH0 - 0.05, SH0 + 0.01, e=0.0))

    # a small amplifier tucked under the shelf, in the violet light
    fr = P.face(-1.75, 0.80, TOP, 0.0)
    add("G_Amp", black, chamfer(prism(fr, rect(0, 0.135, 1.00, 0.29), -0.62, 0.0), width=0.02))
    add("G_Amp", steel, lathe(fr, 0.30, 0.15, [(0.085, -0.01), (0.085, 0.05), (0.07, 0.065), (0.0, 0.065)], sides=12))
    add("G_Lit_Amp", kit.flat(GLOW, 0.9), prism(fr, rect(-0.18, 0.15, 0.42, 0.05), -0.01, 0.012))

    # two screens on one pole clamped to the back of the top
    px, py = POLE
    add("G_Arm", char, box(px - 0.20, px + 0.20, 1.66, YT + 0.07, TOP - 0.36, TOP + 0.13, e=0.02))
    arm = c.t(D.GUNMETAL, 0.45, 0.95)
    mx, my, myaw, mw, mh, mlift = MAIN
    sx_, sy, syaw, sw, sh, slift = SIDE
    zm, zs = SH1 + mlift + mh / 2, SH1 + slift + sh / 2
    add("G_Arm", arm, lathe(UP, px, py, [(0.07, TOP + 0.12), (0.07, zs + 0.12), (0.0, zs + 0.12)], sides=10))
    for z in (zm, zs):
        add("G_Arm", black, lathe(UP, px, py, _closed(0.115, z - 0.09, z + 0.09), sides=10))
    m = P.monitor(c, mx, my, SH1, mw, mh, "game", yaw=myaw, lift=mlift, stand=None, tag="A", led=False)
    add("G_Lit_Led", kit.flat(GLOW, 0.95), prism(m["fr"], rect(mw / 2 - 0.14, mlift + 0.03, 0.05, 0.022), 0.02, 0.042))   # (the shared LED lies 0.006 off the bezel: a pair in one plane)
    add("G_Arm", black, chamfer(prism(m["fr"], rect(0, mlift + mh / 2, 0.52, 0.52), m["back"] - 0.05, m["back"] + 0.01), width=0.02))
    add("G_Arm", arm, v1.rod((px, py, zm), (mx, py, zm), 0.05, sides=8), v1.rod((mx, py + 0.02, zm), (mx, my + 0.23, zm), 0.06, sides=8))
    add("G_Arm", black, lathe(UP, mx, py, _closed(0.09, zm - 0.075, zm + 0.075), sides=10))
    s = P.monitor(c, sx_, sy, SH1, sw, sh, "chat", yaw=syaw, lift=slift, stand=None, tag="B", led=False)
    add("G_Lit_Led", kit.flat(GLOW, 0.95), prism(s["fr"], rect(sw / 2 - 0.14, slift + 0.03, 0.05, 0.022), 0.02, 0.042))
    add("G_Arm", black, chamfer(prism(s["fr"], rect(0, slift + sh / 2, 0.46, 0.46), s["back"] - 0.05, s["back"] + 0.01), width=0.02))
    a = math.radians(syaw)
    bx, by = math.sin(a), math.cos(a)                                # the way the upright screen's back looks
    hold, elbow = (sx_ + bx * 0.24, sy + by * 0.24, zs), (sx_ + bx * 0.56, sy + by * 0.56, zs)
    add("G_Arm", arm, v1.rod((px, py, zs), elbow, 0.05, sides=8), v1.rod(elbow, hold, 0.06, sides=8))
    add("G_Arm", black, lathe(UP, elbow[0], elbow[1], _closed(0.09, zs - 0.075, zs + 0.075), sides=10))

    # a pair of speakers on the shelf, turned in a little
    for x, yaw in ((-3.42, -14.0), (3.50, 12.0)):
        fr = P.face(x, 1.02, SH1, yaw)
        spk = c.body("G_Spk", chamfer(prism(fr, rect(0, 0.51, 0.64, 1.04), -0.58, 0.0), width=0.025), black, floor=kit.flat(D.DARK, 0.6))
        spk.pocket(fr, 0.0, ngon(0, 0.37, 0.225, 16), 0.075)
        add("G_SpkCone", c.t(D.GRAPHITE, 0.30, 0.90), lathe(fr, 0, 0.37, [(0.222, -0.08), (0.222, -0.016), (0.20, -0.012), (0.09, -0.058), (0.0, -0.058)], sides=16))
        add("G_SpkCap", kit.flat(PAD, 0.75), lathe(fr, 0, 0.37, [(0.085, -0.06), (0.07, -0.035), (0.04, -0.024), (0.0, -0.02)], sides=12))
        add("G_SpkCap", kit.flat(PAD, 0.75), lathe(fr, 0, 0.80, [(0.09, -0.01), (0.09, 0.012), (0.06, 0.016), (0.035, 0.034), (0.0, 0.04)], sides=12))
        add("G_Lit_Led", kit.flat(GLOW, 0.95), prism(fr, rect(0.22, 0.95, 0.045, 0.045), -0.01, 0.012))

    # keyboard, mouse and macro pad on a long indigo mat
    P.mat(c, 0.42, KB[1], TOP - 0.004, 5.70, 1.75, pic="mat", paint=c.t(INDIGO, 0.40, 0.80), r=0.12, t=0.034)
    zmat = TOP + 0.03
    P.keyboard(c, KB[0], KB[1], zmat - 0.01, w=2.84, d=1.08, layout="75", glow="kbglow", case=c.t(CHAR, 0.35, 0.85), caps=kit.flat(D.BLACK, 0.5), front=0.11, back=0.26)
    P.mouse(c, 2.20, KB[1] + 0.03, zmat - 0.006, yaw=-5, body=c.t(D.GRAPHITE, 0.45, 1.0), wheel=kit.flat(GLOW, 0.8), light="G_Lit_Mouse", accent=kit.flat(GLOW, 0.85))
    ft = P.top(-3.42, KB[1] + 0.02, TOP, 8.0)
    add("G_Pad", c.t(CHAR, 0.35, 0.85), chamfer(prism(ft, D.rrect(0, 0, 0.66, 0.66, 0.07, steps=2), -0.01, 0.10), width=0.015))
    add("G_Lit_Pad", kit.flat(D.DARK, 0.9), prism(ft, rect(0, 0, 0.52, 0.52), 0.09, 0.128))
    c.picture("lit", "G_Lit_Pad", ft, 0, 0, 0.52, 0.52, "pad", depth=0.128, tol=0.01, cos=0.8)

    # a headset on a hook at the right end
    hy, hz = -0.55, Z0 - 0.21
    add("Hook", steel, v1.rod((XF[1] - 0.01, hy, hz), (XT + 0.60, hy, hz), 0.035, sides=8))
    add("Hook", steel, lathe(FX, hy, hz, _closed(0.07, XT + 0.575, XT + 0.615), sides=8))
    xb0, xb1, zc = XT + 0.34, XT + 0.54, hz + 0.025 - 0.36
    arc = [(hy + r * math.cos(math.radians(t)), zc + r * math.sin(math.radians(t))) for r, ts in ((0.43, range(-8, 189, 14)), (0.36, range(188, -9, -14))) for t in ts]
    add("G_Headset", black, prism(FX, arc, xb0, xb1))
    for sgn in (-1, 1):
        fr = D.Frame(((xb0 + xb1) / 2, hy + sgn * 0.40, zc - 0.10), (0, sgn, 0))
        add("G_Headset", black, lathe(fr, 0, 0, [(0.0, -0.05), (0.20, -0.05), (0.20, 0.035), (0.15, 0.085), (0.0, 0.085)], sides=12))
        add("G_HeadsetPad", kit.flat(PAD, 0.7), lathe(fr, 0, 0, [(0.0, -0.115), (0.16, -0.115), (0.185, -0.095), (0.185, -0.045), (0.0, -0.045)], sides=12))
    return c.done()


def _hash(a, b=0.0):
    return np.modf(np.abs(np.sin(a * 12.9898 + b * 78.233) * 43758.5453))[0]


def butcher(p, mask):
    """A butcher-block top: staves side by side, each made of blocks end to end; every block a
    little lighter or darker than its neighbours, fine dark joints between them."""
    if not mask.any():
        return
    x, y = p.P[..., 0][mask], p.P[..., 1][mask]
    fy = (y + YT + 0.07) / STAVE
    i = np.floor(fy)
    fx = (x + _hash(i, 3.0) * BLOCK) / BLOCK
    j = np.floor(fx)
    tone = 1.0 + 0.24 * (_hash(i, j) - 0.5)
    warm = 1.0 + 0.10 * (_hash(j, i + 7.0) - 0.5)
    c = p.colour[mask] * tone[:, None] * np.stack([warm, np.ones_like(warm), 2.0 - warm], axis=1)
    dy = np.minimum(fy - i, 1.0 - (fy - i)) * STAVE
    dx = np.minimum(fx - j, 1.0 - (fx - j)) * BLOCK
    joint = np.maximum(1.0 - D.jp.smooth(0.004, 0.013, dy), 0.8 * (1.0 - D.jp.smooth(0.004, 0.012, dx)))
    p.colour[mask] = np.clip(c * (1.0 - 0.42 * joint[:, None]), 0.0, 1.0)


def paint(p, c):
    jp = D.jp
    top = D.part(p, "Top")
    coat = D.part(p, "Frame", "Cap", "Case", "Bracket", "Brace", "Gusset", "G_Kb", "G_Pad")
    bare = D.part(p, "Pull", "Rail", "Feet", "Hook", "Bolts", "G_Arm")

    # what things are made of
    D.wood(p, top, axis=0, seed=3, lines=3.2, strength=0.34)
    butcher(p, top)
    D.wood(p, D.part(p, "Shelf", "Low"), axis=0, seed=9, lines=2.4, strength=0.32)
    D.wood(p, D.part(p, "Drawer"), axis=0, seed=5, lines=3.0, strength=0.36)
    p.vary(coat, 0.035, 0.8, seed=2)
    jp.brushed(p, D.part(p, "Pull", "Rail"), axis=0, amount=0.07)
    jp.brushed(p, D.part(p, "G_Arm"), axis=2, amount=0.05)
    D.jobs(p, c, "colour")

    # light and shadow; only the bare metal catches a line
    D.shade(p, occlusion=0.74, light=0.21, edge=0.09)
    p.edges(0.018, 0.20, mask=bare, colour=(0.90, 0.92, 1.0))

    # what is lit
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    neon = D.part(p, "NeonA*")
    if neon.any():
        p.add(neon, (0.85, 0.80, 1.0), 0.30 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))
    rest = ~lit
    violet = (0.62, 0.36, 1.0)
    p.spill(D.part(p, "NeonA_Top"), violet, radius=0.55, amount=0.55, onto=rest & D.part(p, "Drawer", "Case", "Pull", "Top", "Cap", "Frame"), points=700)
    p.spill(D.part(p, "NeonA_Shelf"), violet, radius=0.62, amount=0.42, onto=rest & D.part(p, "Top", "Shelf", "Bracket", "G_Mat", "G_Amp"), points=700, seed=5)
    p.spill(D.part(p, "G_ScreenA"), (0.80, 0.50, 1.0), radius=1.1, amount=0.16, onto=rest & D.part(p, "Shelf", "G_Mon", "G_Spk", "G_Arm"), points=500, seed=7)
    p.spill(D.part(p, "G_ScreenB"), (0.60, 0.45, 1.0), radius=0.9, amount=0.14, onto=rest & D.part(p, "Shelf", "G_Mon", "G_Spk"), points=400, seed=8)
    p.spill(D.part(p, "G_Lit_Kb", "G_Lit_Pad", "G_Lit_Mouse"), violet, radius=0.22, amount=0.35, onto=rest & D.part(p, "G_Mat", "G_Kb", "G_Pad", "G_Mouse"), points=500, seed=9)
