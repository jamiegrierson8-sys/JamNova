"""Tier 6, the creator studio (after the sixth desk of the earlier collection, which kept its screens
and lost its dull furniture).

The bright desk of the ten: white lacquer and pale oak, one warm orange. What matters, in order:
the two sculpted oak cheeks that carry a white top and, behind it, a bridge; the very wide curved
screen on the bridge with an edit under way, between two white speakers with orange cones; the
warm light under the bridge, falling on a wall of oak slats; then the tools of the trade laid out
on the top: a pen display with a painting on it, a white keyboard, a control surface with faders,
a jog wheel and lit pads, a camera on a small tripod, headphones on a stand, a plant.

The light under the bridge leaves as NeonA. Everything on the desk and on the bridge is `G_...`.
"""
import math

import numpy as np
from mathutils import Vector

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import FA, FX, TOP, UP, Frame, box, ccw, chamfer, cutrect, kit, lathe, ngon, prism, rect, ring, rrect, v1

N = 6
GLOW, ORANGE, MATG, LEAF, PALEOAK, LACQUER, CLAY = (D.X[i] for i in range(7))
NEON = {"A": (255, 150, 50)}

XW, CH = 5.50, 0.26                                              # half the width between the cheeks; a cheek's thickness
YF, YB = -2.00, 1.90                                             # the top's front and back
S0, S1 = TOP + 0.93, TOP + 1.07                                  # the bridge: its underside and its top
BY = 0.72                                                        # the bridge's front edge
PED = (3.66, XW + 0.01, -1.66, 1.80, 0.13, TOP - 0.19)                # a pedestal: x0, x1 (right-hand one), y0, y1, z0, z1
UNIT = (3.05, 4.55, 0.86, 1.92)                                  # a unit under the bridge: x0, x1 (right-hand one), y0, y1
MON = (0.0, 1.32)
SIDE = (3.52, 1.30, 24.0)
MW, MH, MLIFT = 5.4, 2.20, 0.48                                  # the curved screen
MIC = (-4.95, 0.20)
SUB = (0.95, 2.30, 0.50, 1.74, 1.36)                             # the subwoofer under the desk: x0, x1, y0, y1, height
SPK = ((-4.86, 1.26, -14.0, "L"), (4.86, 1.26, 14.0, "R"))
TAB = (-3.55, -1.00, -10.0, 2.05, 1.36, 0.05, 0.20)              # the pen display: x, y, yaw, w, d, front, back
CTL = (3.92, -0.98, 8.0, 1.90, 1.34, 0.07, 0.27)                 # the control surface
WEIGHTS = {"G_Screen*": 1.5, "G_Keys": 1.5, "G_Lit_Pads": 1.5, "G_CtlTop": 1.4, "G_Piano": 1.2, "G_Cone*": 1.2, "G_Bezel": 0.6, "G_Mon": 0.5, "G_Stand": 0.5,
           "G_Mat": 0.7, "G_Midi": 0.7, "G_Spk*": 0.75, "G_Tab": 0.6, "G_Ctl": 0.6,
           "Rack": 1.5, "UnitFace*": 1.5, "SubCone": 1.1, "Under": 0.3, "Back": 0.3, "WallBack": 0.3, "SlatBack": 0.4, "Plinth": 0.3, "Slides": 0.3, "Tray": 0.5,
           "Sub": 0.6, "Ped*": 0.6, "Cheek*": 0.75, "Top": 0.85, "Shelf": 0.85, "Unit*": 0.8, "Slats": 0.9}


def cheek_outline():
    """A cheek from the side (y, z): a foot, a waist under the top, a sweep up behind it to carry the bridge."""
    top, arm = S1 + 0.04, TOP + 0.06
    return rounded([((-1.98, 0.0), 0.12), ((2.10, 0.0), 0.12), ((2.10, top), 0.30), ((0.72, top), 0.30), ((0.20, TOP + 0.35), 0.90), ((-0.80, arm), 2.0),
                    ((-2.04, arm), 0.12), ((-2.22, TOP - 0.15), 0.10), ((-2.04, TOP - 0.43), 2.5), ((-1.70, 1.85), 1.6), ((-1.70, 0.85), 1.6),
                    ((-1.98, 0.24), 0.4)])


def rounded(corners, segs=6):
    """A counter-clockwise outline with each corner rounded to its own radius (as `kit.round_poly`, which takes one radius for all)."""
    out, n = [], len(corners)
    for i, (q, r) in enumerate(corners):
        p = Vector(q)
        d1, d2 = (Vector(corners[i - 1][0]) - p).normalized(), (Vector(corners[(i + 1) % n][0]) - p).normalized()
        theta = d1.angle(d2)
        turn = (math.pi - theta) * (1.0 if d2.x * d1.y - d2.y * d1.x >= 0 else -1.0)
        centre = p + (d1 + d2).normalized() * (r / math.sin(theta / 2))
        start = p + d1 * (r / math.tan(theta / 2))
        a0 = math.atan2(start.y - centre.y, start.x - centre.x)
        steps = max(1, round(segs * abs(turn) / (math.pi / 2)))
        out += [(centre.x + r * math.cos(a0 + turn * k / steps), centre.y + r * math.sin(a0 + turn * k / steps)) for k in range(steps + 1)]
    return out


def tilted(x, y, z, yaw, d, front, back):
    """The drawing plane of a wedge-shaped device's sloping top: p(across, up the slope, off the surface), from its middle."""
    ft = P.top(x, y, z, yaw)
    th = math.atan2(back - front, d)
    u, up = Vector(ft.u), Vector((0, 0, 1))
    return Frame(tuple(ft.p(0, 0, (front + back) / 2)), tuple(-math.sin(th) * u + math.cos(th) * up), up=tuple(math.cos(th) * u + math.sin(th) * up))


def wedge(x, y, z, yaw, w, d, front, back, e=0.02):
    fs = P.side(x, y, z, yaw)
    return chamfer(prism(fs, ccw([(-d / 2, 0.0), (d / 2, 0.0), (d / 2, back), (-d / 2, front)]), -w / 2, w / 2), width=e)


def desk():
    c = D.Desk(N, 7.0)
    add = c.add
    lac, lac_d = c.t(LACQUER, 0.38, 0.91), c.t(LACQUER, 0.22, 0.72)
    oak, oak_l = c.t(PALEOAK, 0.30, 0.86), c.t(PALEOAK, 0.42, 0.96)
    alu, steel = c.t(D.ALU, 0.35, 0.90), c.t(D.STEEL, 0.35, 0.90)
    dark, black = c.t(D.GRAPHITE, 0.30, 0.75), c.t(D.BLACK, 0.40, 0.90)
    orange, glow = c.t(ORANGE, 0.40, 0.95), kit.flat(GLOW, 0.8)

    # ---------------------------------------------------------------- the furniture
    for sx, name in ((-1, "CheekL"), (1, "CheekR")):
        x0, x1 = (XW, XW + CH) if sx > 0 else (-XW - CH, -XW)
        add(name, oak, kit.slab(FX, cheek_outline(), x0, x1, front=0.045, back=0.045, segs=2))
    add("Top", lac, box(-XW - 0.01, XW + 0.01, YF, YB, TOP - 0.06, TOP, e=0.0))                             # its back edge ends inside the wall
    add("Under", lac_d, box(-XW - 0.01, XW + 0.01, YF - 0.01, YB + 0.04, TOP - 0.20, TOP - 0.05, e=0.0))     # wider than the top, so the top keeps no hidden underside
    add("Lip", oak_l, chamfer(box(-XW - 0.01, XW + 0.01, YF - 0.09, YF + 0.04, TOP - 0.24, TOP + 0.014, e=0.0), width=0.025))
    add("Back", lac_d, box(-XW - 0.01, XW + 0.01, 1.78, 1.90, 1.25, TOP - 0.19, e=0.0))

    # the bridge: an oak plank from cheek to cheek, a groove of light under its front edge, a wall of slats behind
    add("Shelf", oak_l, chamfer(box(-XW - 0.01, XW + 0.01, BY, 2.0, S0, S1, e=0.0), width=0.03))
    add("WallBack", lac_d, box(-XW - 0.01, XW + 0.01, 1.885, 1.96, TOP - 0.06, S0 + 0.01, e=0.0))
    for x0, x1 in ((-UNIT[0] - 0.01, UNIT[0] + 0.01), (UNIT[1] - 0.01, XW + 0.01), (-XW - 0.01, -UNIT[1] + 0.01)):      # where the wall shows
        add("SlatBack", c.t(D.GRAPHITE, 0.25, 0.60), box(x0, x1, 1.86, 1.90, TOP - 0.01, S0 + 0.01, e=0.0))
        add("NeonA", glow, box(x0, x1, 1.725, 1.805, S0 - 0.075, S0 + 0.005, e=0.0))
        add("NeonA", glow, box(x0, x1, 1.735, 1.805, TOP - 0.006, TOP + 0.046, e=0.0))
        k0 = math.ceil((x0 + 0.075) / 0.17)
        for k in range(k0, int((x1 - 0.075) / 0.17) + 1):
            add("Slats", oak_l, box(k * 0.17 - 0.05, k * 0.17 + 0.05, 1.80, 1.87, TOP - 0.01, S0 + 0.01, e=0.0))
    for sx, tag in ((-1, "L"), (1, "R")):
        x0, x1 = (UNIT[0], UNIT[1]) if sx > 0 else (-UNIT[1], -UNIT[0])
        unit = c.body("Unit" + tag, box(x0, x1, UNIT[2], UNIT[3], TOP - 0.01, S0 + 0.01, e=0.02), lac)
        cx, cz = (x0 + x1) / 2, TOP + (S0 - TOP) / 2
        unit.seat("UnitFace" + tag, FA, -UNIT[2], cutrect(cx, cz, x1 - x0 - 0.16, S0 - TOP - 0.20, 0.02), kit.flat(D.DARK, 0.8), depth=0.04, proud=-0.014)
        c.picture("colour", "UnitFace" + tag, FA, cx, cz, x1 - x0 - 0.16, S0 - TOP - 0.20, "unit", depth=-UNIT[2] - 0.014, tol=0.01, cos=0.9)

    # two pedestals on dark plinths: drawers with oak fronts on the left, a bay of equipment on the right
    px0, px1, py0, py1, pz0, pz1 = PED
    left = c.body("PedL", box(-px1, -px0, py0, py1, pz0, pz1, e=0.02), lac)
    right = c.body("PedR", box(px0, px1, py0, py1, pz0, pz1, e=0.02), lac)
    cx, dh = (px0 + px1) / 2, (pz1 - pz0) / 3
    for i in range(3):
        cz = pz0 + dh * (i + 0.5)
        left.seat("Drawer", FA, -py0, cutrect(-cx, cz, px1 - px0 - 0.16, dh - 0.11, 0.02), oak_l, depth=0.035, proud=0.03)
        add("Pull", alu, chamfer(box(-cx - 0.40, -cx + 0.40, py0 - 0.105, py0 - 0.02, cz + 0.22, cz + 0.275, e=0.0), width=0.012))
    rw, rh = 1.56, pz1 - pz0 - 0.20                                                          # the bay keeps the picture's shape
    right.seat("Rack", FA, -py0, cutrect(cx, (pz0 + pz1) / 2, rw, rh, 0.02), kit.flat(D.DARK, 0.8), depth=0.05, proud=-0.02)
    c.picture("colour", "Rack", FA, cx, (pz0 + pz1) / 2, rw, rh, "rack", depth=-py0 - 0.02, tol=0.012, cos=0.9)
    for sx in (-1, 1):
        x0, x1 = (px0 + 0.08, px1 - 0.06) if sx > 0 else (-px1 + 0.06, -px0 - 0.08)
        add("Plinth", black, box(x0, x1, py0 + 0.10, py1 - 0.06, 0.0, pz0 + 0.01, e=0.0))

    # ---------------------------------------------------------------- on the bridge
    mx, my = MON
    curved(c, mx, my, S1 - 0.008, MW, MH, "timeline", 38.0, 9, MLIFT, alu, c.t(D.BLACK, 0.45, 0.85))
    bz = S1 - 0.008 + MLIFT + MH                                                             # a light bar hooked over the screen's top edge
    add("G_Bar", alu, chamfer(box(mx - 1.15, mx + 1.15, my - 0.22, my - 0.045, bz + 0.05, bz + 0.15, e=0.0), width=0.025))
    add("G_Bar", alu, box(mx - 0.16, mx + 0.16, my - 0.10, my + 0.17, bz - 0.035, bz + 0.10, e=0.0))
    add("G_Lit_Bar", glow, box(mx - 1.08, mx + 1.08, my - 0.19, my - 0.085, bz + 0.03, bz + 0.07, e=0.0))
    sx_, sy_, syaw = SIDE
    P.monitor(c, sx_, sy_, S1 - 0.008, 1.50, 2.62, "grade", yaw=syaw, lift=0.34, stand="arm", tag="S", shell=alu, metal=alu, led=False)
    for x, y, yaw, tag in SPK:
        speaker(c, x, y, S1 - 0.01, yaw, tag, lac, alu)
    plant(c, -3.32, 1.36, S1 - 0.01)

    # ---------------------------------------------------------------- on the top
    P.mat(c, 0.20, -1.10, TOP - 0.006, 5.3, 1.72, pic="mat", paint=c.t(MATG, 0.45, 0.75), r=0.08, t=0.036)
    P.keyboard(c, -0.35, -1.12, TOP + 0.024, w=3.05, d=1.08, layout="75", case=lac, caps=kit.flat(LACQUER, 0.80), front=0.09, back=0.22)
    P.mouse(c, 2.15, -1.16, TOP + 0.024, yaw=-5.0, body=lac, wheel=kit.flat(ORANGE, 0.75))

    # the pen display: a slim dark wedge, its screen a painting in progress, its pen lying across it
    tx, ty, tyaw, tw, td, tf, tb = TAB
    add("G_Tab", dark, wedge(tx, ty, TOP - 0.008, tyaw, tw, td, tf, tb))
    tt = tilted(tx, ty, TOP - 0.008, tyaw, td, tf, tb)
    add("G_Screen_T", kit.flat(D.DARK, 0.6), prism(tt, rect(0.06, 0.0, tw - 0.34, td - 0.20), -0.012, 0.015))
    c.picture("lit", "G_Screen_T", tt, 0.06, 0.0, tw - 0.34, td - 0.20, "tablet", depth=0.015, tol=0.01, cos=0.9)
    for i in range(4):                                                                       # its keys, down the left edge
        add("G_TabKeys", alu, prism(tt, rect(-tw / 2 + 0.11, 0.36 - i * 0.24, 0.10, 0.15), -0.01, 0.028))
    add("G_Pen", lac, v1.rod(tuple(tt.p(0.30, -0.42, 0.030)), tuple(tt.p(0.72, 0.30, 0.030)), 0.036, sides=6))         # lying in the screen a little, so no flat of it lies on it
    add("G_PenTip", orange, v1.rod(tuple(tt.p(0.245, -0.514, 0.020)), tuple(tt.p(0.31, -0.403, 0.022)), 0.014, sides=6))

    # the control surface: faders, a jog wheel, sixteen lit pads
    kx, ky, kyaw, kw, kd, kf, kb = CTL
    add("G_Ctl", alu, wedge(kx, ky, TOP - 0.008, kyaw, kw, kd, kf, kb, e=0.025))
    kt = tilted(kx, ky, TOP - 0.008, kyaw, kd, kf, kb)
    pw, pd = kw - 0.10, kd - 0.10                                                            # the picture on its top
    add("G_CtlTop", kit.flat(D.GRAPHITE, 0.6), prism(kt, rrect(0, 0, pw, pd, 0.04, steps=2), -0.01, 0.016))
    c.picture("colour", "G_CtlTop", kt, 0, 0, pw, pd, "surface", depth=0.016, tol=0.01, cos=0.9)
    at = lambda u, v: ((u - 0.5) * pw, (v - 0.5) * pd)                                       # noqa: E731  from the picture's 0..1 to the top
    for i in range(8):
        fx, fy = at(0.07 + i * 0.062, 0.26 + 0.40 * abs(math.sin(i * 1.3 + 0.5)))
        add("G_Faders", lathe_cap(kt, fx, fy))
    px_, py_ = at(0.79, 0.73)
    add("G_Lit_Pads", kit.flat(D.DARK, 0.8), prism(kt, rect(px_, py_, 0.56, 0.56), -0.01, 0.040))
    c.picture("lit", "G_Lit_Pads", kt, px_, py_, 0.56, 0.56, "pads", depth=0.040, tol=0.01, cos=0.9)
    jx, jy = at(0.79, 0.25)
    add("G_Jog", alu, lathe(kt, jx, jy, [(0.245, -0.01), (0.245, 0.062), (0.225, 0.082), (0.0, 0.082)], sides=24))
    add("G_JogDot", orange, lathe(kt, jx + 0.13, jy + 0.05, [(0.045, 0.06), (0.045, 0.100), (0.0, 0.100)], sides=8))
    for i in range(3):
        kx_, ky_ = at(0.64 + i * 0.058, 0.875)
        add("G_Knobs", alu, lathe(kt, kx_, ky_, [(0.042, -0.01), (0.042, 0.07), (0.032, 0.085), (0.0, 0.085)], sides=8))

    camera(c, 4.92, 0.30, TOP - 0.008, black, alu, steel)
    microphone(c, MIC[0], MIC[1], TOP - 0.008, lac, alu, black, orange)
    # a cup of coffee on an oak coaster
    ux, uy = -1.95, 0.12
    add("G_Cup", oak_l, lathe(UP, ux, uy, [(0.26, TOP - 0.008), (0.26, TOP + 0.03), (0.0, TOP + 0.03)], sides=18))
    add("G_Cup", lac, lathe(UP, ux, uy, [(0.15, TOP + 0.02), (0.19, TOP + 0.36), (0.165, TOP + 0.36), (0.155, TOP + 0.30), (0.0, TOP + 0.30)], sides=16))
    add("G_Coffee", kit.flat(D.WALNUT, 0.35), lathe(UP, ux, uy, [(0.158, TOP + 0.28), (0.158, TOP + 0.315), (0.0, TOP + 0.315)], sides=16))
    add("G_Cup", lac, chamfer(prism(FA, [(ux + 0.15, TOP + 0.10), (ux + 0.25, TOP + 0.10), (ux + 0.30, TOP + 0.15), (ux + 0.30, TOP + 0.25), (ux + 0.25, TOP + 0.30), (ux + 0.15, TOP + 0.30)],
                                    -uy - 0.03, -uy + 0.03), width=0.008))

    # a tray drawn out from under the top, and on it a music keyboard: white keys a picture, black keys standing
    tz = TOP - 0.62
    add("Tray", oak_l, chamfer(box(-2.80, 2.80, -2.92, -1.20, tz - 0.07, tz, e=0.0), width=0.02))
    for sx in (-1, 1):
        add("Slides", black, box(sx * 2.66 - 0.05, sx * 2.66 + 0.05, -1.95, -1.22, tz - 0.01, TOP - 0.19, e=0.0))
    kx0, kx1, ky0, ky1 = -2.50, 2.50, -2.84, -1.86
    add("G_Midi", alu, chamfer(box(kx0, kx1, ky0, ky1, tz - 0.01, tz + 0.17, e=0.0), width=0.025))
    wx0, wx1, wy0, wy1 = -1.72, 2.40, ky0 + 0.06, ky0 + 0.70                                   # the bed of keys
    add("G_Piano", kit.flat(LACQUER, 0.85), box(wx0, wx1, wy0, wy1, tz + 0.10, tz + 0.21, e=0.0))
    c.picture("colour", "G_Piano", UP, (wx0 + wx1) / 2, (wy0 + wy1) / 2, wx1 - wx0, wy1 - wy0, "piano", depth=tz + 0.21, tol=0.01, cos=0.9)
    whites = 28
    wk = (wx1 - wx0) / whites
    for i in range(whites - 1):
        if i % 7 in (0, 1, 3, 4, 5):
            bx = wx0 + (i + 1) * wk
            add("G_Sharps", kit.flat(D.BLACK, 0.5), chamfer(box(bx - 0.045, bx + 0.045, wy1 - 0.40, wy1 + 0.005, tz + 0.20, tz + 0.265, e=0.0), width=0.012))
    for i, wx in enumerate((-2.28, -2.08)):                                                  # two wheels and a row of knobs, left of the keys
        add("G_Wheels", kit.flat(ORANGE, 0.7) if i == 0 else alu, chamfer(box(wx - 0.055, wx + 0.055, wy0 + 0.04, wy0 + 0.40, tz + 0.16, tz + 0.215, e=0.0), width=0.015))
    for i in range(4):
        add("G_Knobs", alu, lathe(UP, -2.30 + i * 0.135, ky1 - 0.13, [(0.045, tz + 0.16), (0.045, tz + 0.235), (0.035, tz + 0.25), (0.0, tz + 0.25)], sides=8))

    # under the desk: a subwoofer, its cone towards the seat
    x0, x1, y0, y1, h = SUB
    sub = c.body("Sub", chamfer(box(x0, x1, y0, y1, 0.07, h, e=0.0), width=0.05), lac)
    scx, scz, r = (x0 + x1) / 2, 0.07 + (h - 0.07) / 2 + 0.03, 0.47
    sub.pocket(FA, -y0, ngon(scx, scz, r, 28), 0.20)
    add("SubCone", kit.flat(ORANGE, 0.6), lathe(FA, scx, scz, [(r + 0.014, -y0 - 0.21), (r + 0.014, -y0 - 0.05), (r - 0.07, -y0 - 0.015), (r - 0.115, -y0 - 0.05), (0.15, -y0 - 0.165),
                                                              (0.105, -y0 - 0.105), (0.0, -y0 - 0.085)], sides=28))
    c.picture("colour", "SubCone", FA, scx, scz, 2 * r, 2 * r, "cone", cos=0.15)
    add("SubRing", alu, ring(FA, ngon(scx, scz, r + 0.050, 28), ngon(scx, scz, r - 0.014, 28), -y0 - 0.01, -y0 + 0.016))
    add("Plinth", black, box(x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, 0.0, 0.08, e=0.0))
    headphones(c, -2.25, 1.22, TOP - 0.008, oak_l, alu, lac, orange)
    return c.done()


def curved(c, x, y, z, w, h, pic, bend, n, lift, shell, trim, t=0.11, bezel=0.05):
    """The wide curved screen: `n` flat panels on an arc, one picture across them. Each panel's
    front is one plate that covers its shell, with the screen standing a little off it, so that
    nothing shares a plane."""
    radius = w / math.radians(bend)
    half = math.radians(bend) / 2
    cz = lift + h / 2

    def at(a, d):                                                                            # a point of the arc, d towards the seat
        return x + (radius - d) * math.sin(a), y - radius + (radius - d) * math.cos(a)

    def strip(inset, d0, d1):
        """One layer of the screen from above: the same breaks as the screen's, its ends `inset` from the outer edge."""
        s = half - (bezel + 0.01) / radius
        breaks = [-half + inset / radius] + [-s + 2 * s * j / n for j in range(1, n)] + [half - inset / radius]
        return prism(UP, ccw([at(a, d1) for a in breaks] + [at(a, d0) for a in reversed(breaks)]), z + lift + inset, z + lift + h - inset)

    c.add("G_Mon", shell, strip(0.025, -t, -0.004))
    c.add("G_Bezel", trim, D.cut(strip(0.0, -0.012, 0.020), strip(bezel + 0.02, -0.03, 0.04)))        # a frame only: nothing hidden behind the screen
    c.add("G_ScreenM", kit.flat(D.DARK, 0.6), strip(bezel + 0.01, -0.008, 0.035))
    s = half - (bezel + 0.01) / radius
    chord = 2 * (radius - 0.035) * math.sin(s / n)
    for j in range(n):                                                                       # one picture, laid along the panels in turn
        k = j - (n - 1) / 2
        a = k * 2 * s / n
        (ax, ay), (bx, by) = at(a - s / n, 0.035), at(a + s / n, 0.035)
        fr = P.face((ax + bx) / 2, (ay + by) / 2, z, math.degrees(a))
        c.picture("lit", "G_ScreenM", fr, -k * chord, cz, n * chord, h - 2 * (bezel + 0.01), pic, depth=0.0, tol=0.006, cos=0.995)
    fr = P.face(x, y, z, 0.0)
    c.add("G_Mon", shell, chamfer(prism(fr, cutrect(0, cz, w * 0.34, h * 0.56, 0.08), -t - 0.12, -t + 0.01), width=0.03))
    c.add("G_Stand", shell, chamfer(prism(fr, rect(0, (cz + 0.04) / 2, 0.30, cz - 0.04), -t - 0.19, -t - 0.10), width=0.015))
    c.add("G_Stand", shell, chamfer(prism(fr, cutrect(0, 0.035, min(1.7, w * 0.32), 0.07, 0.02), -t - 0.46, 0.14), width=0.015))


def lathe_cap(fr, x, y):
    """A fader's cap: a small ridged block on the slope."""
    return chamfer(prism(fr, rect(x, y, 0.075, 0.13), -0.01, 0.068), width=0.012)


def speaker(c, x, y, z, yaw, tag, lac, alu):
    """A white studio speaker turned in towards the seat: an orange cone in a round well, a domed tweeter, a slot of a port."""
    fr = P.face(x, y, z, yaw)
    w, h, d = 0.94, 1.52, 0.96
    body = c.body("G_Spk" + tag, kit.slab(fr, rrect(0, h / 2, w, h, 0.10, 3), -d, 0.0, front=0.05, back=0.03, segs=2), lac)
    wz, tz, r = 0.55, 1.17, 0.31
    body.pocket(fr, 0.0, ngon(0, wz, r, 24), 0.14)
    body.pocket(fr, 0.0, ngon(0, tz, 0.135, 16), 0.07)
    body.pocket(fr, 0.0, rect(0, 0.115, 0.50, 0.07), 0.08)
    c.add("G_Cone" + tag, kit.flat(ORANGE, 0.6), lathe(fr, 0, wz, [(r + 0.014, -0.15), (r + 0.014, -0.035), (r - 0.045, -0.012), (r - 0.075, -0.035), (0.10, -0.115),
                                                                 (0.07, -0.075), (0.0, -0.06)], sides=24))
    c.picture("colour", "G_Cone" + tag, fr, 0, wz, 2 * r, 2 * r, "cone", cos=0.15)
    c.add("G_Tweet", c.t(D.GRAPHITE, 0.3, 0.8), lathe(fr, 0, tz, [(0.15, -0.08), (0.15, -0.04), (0.085, -0.03), (0.05, -0.008), (0.0, 0.0)], sides=16))
    c.add("G_SpkRing", alu, ring(fr, ngon(0, wz, r + 0.040, 24), ngon(0, wz, r - 0.012, 24), -0.01, 0.014))
    c.add("G_Lit_Led", kit.flat(GLOW, 0.95), prism(fr, rect(w / 2 - 0.10, 0.115, 0.045, 0.045), -0.01, 0.012))


def plant(c, x, y, z):
    """A snake plant in a clay pot: upright blades, each leaning its own way."""
    c.add("G_Pot", c.t(CLAY, 0.0, 1.0), lathe(UP, x, y, [(0.24, z), (0.31, z + 0.44), (0.27, z + 0.44), (0.25, z + 0.36), (0.0, z + 0.36)], sides=16))
    leaf = c.t(LEAF, 0.0, 1.0)
    for i, (dx, dy, lean, h, turn) in enumerate(((0.0, 0.0, (0.02, -0.04), 1.30, 20), (-0.10, 0.04, (-0.20, 0.02), 1.05, 100), (0.10, -0.03, (0.22, -0.06), 0.98, -40),
                                                 (0.02, 0.10, (0.06, 0.18), 0.86, 160), (-0.05, -0.10, (-0.10, -0.22), 0.78, 70),
                                                 (0.09, 0.07, (0.26, 0.14), 0.66, 115), (-0.11, -0.04, (-0.30, -0.10), 0.60, -15))):
        a = math.radians(turn)
        n = Vector((lean[0], lean[1], 1.0)).normalized()
        fr = Frame((x + dx, y + dy, z + 0.34), tuple(n), up=(math.cos(a), math.sin(a), 0.0))
        c.add("G_Leaves", leaf, kit.loft(fr, [(rect(0, 0, 0.13, 0.035), 0.0), (rect(0, 0, 0.20, 0.035), h * 0.45), (rect(0, 0, 0.13, 0.03), h * 0.80), (rect(0, 0, 0.02, 0.02), h)]))


def camera(c, x, y, z, black, alu, steel):
    """A small camera on a table tripod, looking at the seat."""
    hz = z + 0.52
    for a in (90, 210, 330):
        c.add("G_Tripod", steel, v1.rod((x, y, hz), (x + 0.30 * math.cos(math.radians(a)), y + 0.30 * math.sin(math.radians(a)), z), 0.032, sides=6))
    c.add("G_Tripod", steel, lathe(UP, x, y, [(0.075, hz - 0.06), (0.075, hz + 0.05), (0.0, hz + 0.05)], sides=8))
    c.add("G_Cam", black, chamfer(box(x - 0.30, x + 0.30, y - 0.14, y + 0.14, hz + 0.03, hz + 0.42, e=0.0), width=0.03))
    c.add("G_Cam", black, chamfer(box(x - 0.12, x + 0.10, y - 0.10, y + 0.10, hz + 0.41, hz + 0.50, e=0.0), width=0.02))     # the finder's hump
    c.add("G_CamTrim", alu, lathe(UP, x + 0.21, y, [(0.045, hz + 0.41), (0.045, hz + 0.455), (0.0, hz + 0.455)], sides=8))
    lz = hz + 0.225
    c.add("G_CamLens", black, lathe(FA, x - 0.03, lz, [(0.155, -y + 0.13), (0.155, -y + 0.30), (0.135, -y + 0.33), (0.0, -y + 0.33)], sides=18))
    c.picture("lit", "G_CamLens", FA, x - 0.03, lz, 0.25, 0.25, "lens", depth=-y + 0.33, tol=0.01, cos=0.9)


def microphone(c, x, y, z, lac, alu, black, orange):
    """A broadcast microphone on a short weighted stand, leaning towards the seat."""
    c.add("G_MicStand", black, lathe(UP, x, y, [(0.24, z), (0.24, z + 0.04), (0.20, z + 0.075), (0.0, z + 0.075)], sides=16))
    c.add("G_MicStem", alu, lathe(UP, x, y, [(0.035, z + 0.06), (0.035, z + 0.74), (0.0, z + 0.74)], sides=8))
    fr = Frame((x, y, z + 0.74), tuple(Vector((0.30, -0.50, 0.80)).normalized()))
    c.add("G_MicStem", alu, lathe(fr, 0, 0, [(0.178, -0.07), (0.178, 0.0), (0.0, 0.0)], sides=16))
    c.add("G_Mic", lac, lathe(fr, 0, 0, [(0.12, -0.32), (0.16, -0.28), (0.16, 0.14), (0.0, 0.14)], sides=16))
    c.add("G_MicRing", orange, lathe(fr, 0, 0, [(0.182, 0.11), (0.182, 0.19), (0.0, 0.19)], sides=16))
    c.add("G_MicGrille", c.t(D.GRAPHITE, 0.3, 0.8), lathe(fr, 0, 0, [(0.163, 0.16), (0.163, 0.50), (0.13, 0.59), (0.0, 0.62)], sides=16))


def headphones(c, x, y, z, wood, alu, lac, orange):
    """Headphones on a short oak stand, under the bridge."""
    c.add("G_HpStand", wood, lathe(UP, x, y, [(0.26, z), (0.26, z + 0.05), (0.21, z + 0.09), (0.0, z + 0.09)], sides=14))
    c.add("G_HpStand", alu, lathe(UP, x, y, [(0.04, z + 0.08), (0.04, z + 0.66), (0.0, z + 0.66)], sides=8))
    c.add("G_HpStand", wood, chamfer(box(x - 0.16, x + 0.16, y - 0.07, y + 0.07, z + 0.63, z + 0.72, e=0.0), width=0.02))
    zc, ro, ri = z + 0.37, 0.385, 0.335                                                      # the band: an arch over the stand's head
    outer = [(x + ro * math.cos(math.radians(a)), zc + ro * math.sin(math.radians(a))) for a in range(-10, 191, 20)]
    inner = [(x + ri * math.cos(math.radians(a)), zc + ri * math.sin(math.radians(a))) for a in range(-10, 191, 20)]
    c.add("G_Hp", lac, prism(FA, ccw(outer + inner[::-1]), -y - 0.055, -y + 0.055))
    for s in (-1, 1):
        cup = Frame((x + s * 0.30, y, zc - 0.10), (s, 0, 0))
        c.add("G_Hp", lac, lathe(cup, 0, 0, [(0.17, 0.0), (0.20, 0.03), (0.20, 0.12), (0.15, 0.16), (0.0, 0.16)], sides=16))
        c.add("G_HpPad", orange, lathe(cup, 0, 0, [(0.185, -0.045), (0.185, 0.01), (0.0, 0.01)], sides=16))


def paint(p, c):
    jp = D.jp
    lac = D.part(p, "Top", "Under", "Back", "WallBack", "PedL", "PedR", "UnitL", "UnitR", "Sub", "G_Cup", "G_Mic", "G_Spk*", "G_Kb", "G_Mouse", "G_Hp", "G_Pen")
    metal = D.part(p, "Pull", "SubRing", "G_Bar", "G_Midi", "G_Wheels", "G_MicStem", "G_Mon", "G_Stand", "G_Ctl", "G_Jog", "G_Knobs", "G_TabKeys", "G_SpkRing", "G_Tripod", "G_CamTrim")

    # what things are made of
    D.wood(p, D.part(p, "CheekL", "CheekR"), axis=1, seed=3, lines=1.8, strength=0.25)
    D.wood(p, D.part(p, "Shelf", "Lip", "Drawer", "Tray"), axis=0, seed=8, lines=2.6, strength=0.36)
    D.wood(p, D.part(p, "G_HpStand"), axis=0, seed=5, lines=5.0, strength=0.3)
    D.wood(p, D.part(p, "Slats"), axis=2, seed=11, lines=3.0, strength=0.30)
    p.vary(lac, 0.018, 1.2, seed=3, warm=0.05)
    p.vary(D.part(p, "G_Mat"), 0.03, 0.5, seed=4)
    jp.brushed(p, D.part(p, "G_Ctl", "Pull", "G_Mon", "G_Midi"), axis=0, amount=0.05)
    if D.has(p, "G_Jog"):
        kx, ky, kyaw, kw, kd, kf, kb = CTL
        kt = tilted(kx, ky, TOP - 0.008, kyaw, kd, kf, kb)
        jp.turned(p, p.part("G_Jog") & p.facing(tuple(kt.n), 0.8), kt, (0.79 - 0.5) * (kw - 0.10), (0.25 - 0.5) * (kd - 0.10), amount=0.10, cell=0.02)
    leaves = D.part(p, "G_Leaves")
    if leaves.any():                                                                         # lighter towards the tips, a pale edge
        p.gradient(leaves, 2, S1 + 0.3, S1 + 1.6, dark=0.78, bright=1.16)
    D.jobs(p, c, "colour")

    # light and shadow: quiet edges, a little more on metal; the lacquer takes a soft sheen from above
    p.occlude(0.70, tint=(0.52, 0.44, 0.42))                                                 # warm shadows: this is a bright, warm room
    p.light(amount=0.20)
    p.edges(0.020, 0.07)
    p.edges(0.018, 0.16, mask=metal, colour=(1.0, 0.98, 0.94))
    top = D.part(p, "Top") & p.facing((0, 0, 1), 0.9)
    p.sheen(top, (1.0, 0.55, 0.0), 0.6, 1.4, amount=0.07)
    p.sheen(top, (1.0, 0.55, 0.0), -3.4, 0.7, amount=0.05)

    # what is lit is painted lit, and its light falls on what is near
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    neon = D.part(p, "NeonA*")
    if neon.any():
        p.add(neon, (1.0, 0.95, 0.80), 0.35 * (1.0 - jp.smooth(0.0, 0.03, np.where(np.isfinite(p.edge), p.edge, 1.0))))
    rest = ~lit
    under = rest & D.part(p, "Top", "Slats", "SlatBack", "Shelf", "UnitL", "UnitR", "UnitFace*", "G_HpStand", "G_Hp", "G_HpPad", "CheekL", "CheekR")
    p.spill(neon, (1.0, 0.60, 0.20), radius=1.7, amount=0.85, onto=under, points=1200)
    screens = D.part(p, "G_ScreenM", "G_ScreenS")
    p.spill(screens, (1.0, 0.80, 0.62), radius=0.9, amount=0.16, onto=rest & D.part(p, "Shelf", "G_Mon", "G_Stand", "G_Spk*", "G_Leaves", "G_Pot"), points=700, seed=5)
    p.spill(D.part(p, "G_Screen_T"), (0.75, 0.88, 1.0), radius=0.35, amount=0.18, onto=rest & D.part(p, "G_Tab", "G_Pen", "Top"), points=300, seed=6)
    p.spill(D.part(p, "G_Lit_Bar"), (1.0, 0.80, 0.50), radius=0.5, amount=0.25, onto=rest & D.part(p, "G_Bar", "G_Mon", "G_Bezel"), points=300, seed=8)
    p.spill(D.part(p, "G_Lit_Pads"), (1.0, 0.70, 0.35), radius=0.22, amount=0.30, onto=rest & D.part(p, "G_CtlTop", "G_Jog", "G_Knobs", "G_Faders"), points=300, seed=7)
