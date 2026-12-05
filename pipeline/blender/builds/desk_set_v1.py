"""JamNova desk set: ten assets built as one family (textured on request, one shared atlas).

    gaming-desk, gaming-chair, gaming-pc (the tower, gaming_pc.py), monitor, keyboard, mouse,
    headset, wall-shelf, desk-lamp, speaker

Run in the live Blender (started with `bin/jamnova blender`):

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import desk_set; importlib.reload(desk_set)
    desk_set.build_all()          # every asset at the origin in its own collection, then laid out
    desk_set.export_all()         # raw GLBs for `jamnova prep`

Units are studs beside a 5-stud character. Every asset is built at the origin, front towards -Y,
base on the floor; `layout()` only moves them for the family view.
"""
import importlib
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import desk_set_common as common  # noqa: E402

importlib.reload(common)
from desk_set_common import *  # noqa: E402,F401,F403
from desk_set_common import kit  # noqa: E402
import gaming_pc  # noqa: E402

importlib.reload(gaming_pc)

DESK_TOP = 2.9
MAT_TOP = 2.95


def turned(angle, x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(angle), 4, "Z")


# --------------------------------------------------------------------------- desk (hero)
def desk():
    """9.0 x 3.8 x 2.95. A plank top on a dark carcass with three drawers, splayed graphite legs."""
    a = Asset("gaming-desk", "Desk")
    add = a.add
    W, D, top0 = 9.0, 3.8, 2.56

    # ---- top: four planks with stepped ends, chamfered so the joints read as grooves
    for i in range(4):
        y = -D / 2 + D / 4 * (i + 0.5)
        plank = prism(UP, rrect(0, y, W - (0.14 if i % 2 else 0.0), D / 4, 0.07, segs=1), top0, DESK_TOP)
        add("Wood_Light" if i % 2 else "Wood_Mid", WOOD2 if i % 2 else WOOD, chamfer(plank, width=0.05))

    # ---- desk mat, off-centre with the monitor
    add("Mat", MAT, chamfer(prism(UP, rrect(-0.4, -0.80, 5.6, 1.9, 0.20), DESK_TOP - 0.03, MAT_TOP), width=0.03, where=at(UP, MAT_TOP)))

    # ---- carcass under the top: drawer fronts with chunky pulls, a light bar under the lip
    add("Wood_Dark", WOOD_DARK, chamfer(prism(UP, rrect(0, 0, 8.2, 3.4, 0.10, segs=1), 1.86, top0 + 0.03), width=0.07, where=at(UP, 1.86)))
    for x in (-2.72, 0.0, 2.72):
        add("Wood_Light", WOOD2, plate(F, rrect(x, 2.14, 2.48, 0.46, 0.08), 1.66, 1.79, 0.045))
        add("Metal", ALU, pipe(fillet([(x - 0.48, -1.74, 2.14), (x - 0.48, -2.02, 2.14), (x + 0.48, -2.02, 2.14), (x + 0.48, -1.74, 2.14)],
                                      0.12, 4), 0.085),
            *[collar(F, x + o, 2.14, 0.085, 1.81, 0.06, 0.045) for o in (-0.48, 0.48)])
    add("Glow", None, light_bar(F, 0, 2.485, 7.6, 0.14, 1.66, 1.78))
    for fr in (R, L):
        add("Wood_Light", WOOD2, plate(fr, rrect(0, 2.20, 2.7, 0.50, 0.08), 4.06, 4.17, 0.045))

    # ---- four tapered legs that splay outwards, on the set's feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            leg = loft(UP, [(rrect(sx * 3.82, sy * 1.40, 0.48, 0.48, 0.08, segs=1), 0.20),
                            (rrect(sx * 3.50, sy * 1.14, 0.78, 0.78, 0.10, segs=1), 1.98)])
            add("Frame", CAPS, chamfer(leg, width=0.075))
            add("Metal", None, foot(sx * 3.82, sy * 1.40, 1.08))
        # a stretcher between each pair of legs
        add("Frame", CAPS, chamfer(prism(UP, rrect(sx * 3.72, 0, 0.28, 2.7, 0.06, segs=1), 0.62, 0.90), width=0.06))

    # ---- between the legs: a slotted modesty panel at the back, a round footrest at the front
    add("Frame", None, slotted(F, rrect(0, 1.44, 7.1, 0.84, 0.12), -1.30, -1.19,
                               [rrect(x, z, 1.7, 0.15, 0.06, segs=1) for x in (-2.1, 0.0, 2.1) for z in (1.30, 1.58)], 0.04))
    add("Metal", STEEL, pipe([(-3.70, -0.95, 0.76), (3.70, -0.95, 0.76)], 0.12))
    add("Metal", ALU, collar(R, -0.95, 0.76, 0.12, 3.52, 0.12, 0.06), collar(L, 0.95, 0.76, 0.12, 3.52, 0.12, 0.06))

    # ---- two cable grommets at the back of the top
    for x in (-1.7, 0.7):
        add("Metal", STEEL, lathe(UP, x, 1.50, [(0.21, DESK_TOP - 0.03), (0.21, DESK_TOP + 0.03), (0.17, DESK_TOP + 0.055),
                                                (0.12, DESK_TOP + 0.055), (0.12, DESK_TOP + 0.02), (0.0, DESK_TOP + 0.02)]))
    return a


# --------------------------------------------------------------------------- chair (hero)
def chair():
    """About 3.3 x 3.0 x 5.1. A racing seat on a five-star base; its back is dressed for the camera."""
    a = Asset("gaming-chair", "Chair")
    add = a.add

    # ---- star base: one leg and one caster, five places
    leg = Piece.of(chamfer(loft(R, [(rrect(0, 0.46, 0.50, 0.32, 0.07, segs=1), 0.10), (rrect(0, 0.39, 0.36, 0.24, 0.06, segs=1), 1.44)]),
                           width=0.06), ALU)
    wheel = Piece.of(lathe(F, 1.28, 0.20, [(0.13, -0.17), (0.20, -0.12), (0.20, 0.12), (0.13, 0.17)]), RUBBER)
    hubcap = [Piece.of(stud(fr, x, 0.20, 0.08, 0.165), ACCENT) for fr, x in ((F, 1.28), (B, -1.28))]
    for k in range(5):
        m = turned(90 + 72 * k)
        add("Metal", None, leg.placed(m))
        add("Rubber", None, wheel.placed(m))
        add("Accent", None, *[cap.placed(m) for cap in hubcap])
    add("Metal", ALU, lathe(UP, 0, 0, [(0.36, 0.26), (0.44, 0.33), (0.44, 0.56), (0.30, 0.68), (0.30, 0.76)]))
    add("Shell", CAPS, lathe(UP, 0, 0, [(0.22, 0.70), (0.22, 1.26), (0.34, 1.38), (0.34, 1.50)]))
    add("Metal", ALU, collar(UP, 0, 0, 0.22, 0.92, 0.16, 0.06))

    # ---- seat: mechanism plate, a soft cushion, two raised bolsters
    add("Shell", CAPS, chamfer(prism(UP, rrect(0, 0.05, 1.6, 1.6, 0.12, segs=1), 1.42, 1.64), width=0.07))
    seat = rrect(0, -0.05, 2.2, 2.2, 0.32)
    c0 = (0, -0.05)
    add("Fabric", FABRIC, soft(loft(UP, [(scaled(seat, 0.86, about=c0), 1.54), (scaled(seat, 0.96, about=c0), 1.64), (seat, 1.76),
                                         (seat, 1.96), (scaled(seat, 0.95, about=c0), 2.05), (scaled(seat, 0.86, about=c0), 2.10)],
                                    soft=True)))
    for sx in (-1, 1):
        bolster = rrect(sx * 0.88, -0.10, 0.50, 2.0, 0.20)
        cb = (sx * 0.88, -0.10)
        add("Accent", ACCENT, soft(loft(UP, [(bolster, 1.98), (bolster, 2.16), (scaled(bolster, 0.90, 0.97, about=cb), 2.24),
                                             (scaled(bolster, 0.70, 0.92, about=cb), 2.275)], soft=True)))

    # ---- backrest, leaning back: hard shell, cushion, a raised border, two pillows
    lean = math.radians(9)
    up, out = (0, math.sin(lean), math.cos(lean)), (0, -math.cos(lean), math.sin(lean))
    BK = Frame((0, 0.82, 2.00), out, up=up)                         # p(x, height along the back, depth forwards)
    BB = Frame((0, 0.82, 2.00), tuple(-v for v in out), up=up)      # the same plane seen from behind
    shape = round_poly([(-0.92, 0), (0.92, 0), (1.00, 0.85), (1.22, 1.75), (1.20, 2.55), (0.86, 3.10),
                        (-0.86, 3.10), (-1.20, 2.55), (-1.22, 1.75), (-1.00, 0.85)], 0.16)
    mid = (0, 1.55)
    shell = loft(BK, [(scaled(shape, 0.88, 0.94, about=mid), -0.30), (shape, -0.17), (shape, 0.02)])
    add("Shell", CAPS, chamfer(shell, width=0.05, where=at(BK, 0.02)))
    add("Fabric", FABRIC, soft(loft(BK, [(scaled(shape, 0.985, about=mid), 0.0), (scaled(shape, 0.985, about=mid), 0.13),
                                         (scaled(shape, 0.95, about=mid), 0.21), (scaled(shape, 0.88, about=mid), 0.25)], soft=True)))
    border = ring(BK, scaled(shape, 0.975, about=mid), scaled(shape, 0.66, 0.84, about=mid), 0.12, 0.34)
    add("Accent", ACCENT, soft(bevel(border, 0.05, 2)))
    for h, w, t in ((2.58, 0.95, 0.50), (0.74, 1.10, 0.46)):                # headrest, lumbar
        pillow = rrect(0, h, w, t, 0.19)
        add("Pillows", PAD, soft(loft(BK, [(pillow, 0.20), (pillow, 0.36), (scaled(pillow, 0.93, 0.88, about=(0, h)), 0.43),
                                           (scaled(pillow, 0.78, 0.66, about=(0, h)), 0.46)], soft=True)))

    # ---- the back of the shell, which is what the gameplay camera sees: a slate spine with a grab
    #      slot and a light bar down it
    add("Frame", None, slotted(BB, rrect(0, 1.62, 0.92, 2.36, 0.22), 0.24, 0.38, [rrect(0, 2.46, 0.52, 0.19, 0.08, segs=1)], 0.045, depth=0.05))
    add("Glow", None, light_bar(BB, 0, 1.38, 0.15, 1.50, 0.34, 0.435, vertical=True))

    # ---- hinge wings and recline bosses each side
    for fr, s in ((R, 1), (L, -1)):
        add("Metal", STEEL, chamfer(prism(fr, rrect(s * 0.84, 2.10, 0.58, 1.10, 0.16), 0.98, 1.20), width=0.06, where=at(fr, 1.20)))
        add("Metal", ALU, lathe(fr, s * 0.84, 1.98, [(0.25, 1.16), (0.25, 1.30), (0.19, 1.36), (0.0, 1.36)]))

    # ---- armrests: bracket, tapered post, soft pad
    for sx in (-1, 1):
        x = sx * 1.44
        add("Metal", STEEL, chamfer(prism(UP, rrect(sx * 1.20, -0.10, 0.62, 0.40, 0.06, segs=1), 1.50, 1.70), width=0.05))
        post = loft(UP, [(rrect(x, -0.10, 0.26, 0.38, 0.05, segs=1), 1.52), (rrect(x, -0.10, 0.20, 0.30, 0.05, segs=1), 2.64)])
        add("Metal", STEEL, chamfer(post, width=0.045))
        pad = rrect(x, -0.22, 0.46, 1.34, 0.17)
        cp = (x, -0.22)
        add("Rubber", RUBBER, soft(loft(UP, [(scaled(pad, 0.90, 0.96, about=cp), 2.60), (pad, 2.67), (pad, 2.75),
                                             (scaled(pad, 0.86, 0.95, about=cp), 2.815)], soft=True)))
    return a


# --------------------------------------------------------------------------- monitor
def monitor():
    """3.4 x 1.4 x 2.6. A chunky panel with a bulged back on a cut-corner base."""
    a = Asset("monitor", "Monitor")
    add = a.add
    W, H, zc = 3.4, 1.95, 1.62
    face = rrect(0, zc, W, H, 0.14)
    c = (0, zc)

    # ---- panel: a back that bulges, a bezel with a fat chin, the screen sunk into it
    back = loft(F, [(scaled(face, 0.62, about=c), -0.30), (scaled(face, 0.90, about=c), -0.17), (face, -0.04), (face, 0.06)])
    add("Shell", CAPS, chamfer(back, width=0.05, where=at(F, -0.30)))
    bezel = ring(F, rrect(0, zc, W + 0.07, H + 0.07, 0.16), rrect(0, zc + 0.05, W - 0.26, H - 0.36, 0.07), 0.02, 0.15)   # overhangs the back
    add("Bezel", SHELL, chamfer(bezel, width=0.05, where=at(F, 0.15)))
    add("Screen", screen_uv(F, 0, zc + 0.05, MON_SCR_W, MON_SCR_H, SCREEN_MON),
        prism(F, rrect(0, zc + 0.05, MON_SCR_W, MON_SCR_H, 0.08), 0.0, 0.10))
    add("Glow", None, light_bar(F, 0, zc - H / 2 + 0.115, 1.10, 0.10, 0.11, 0.185))

    # ---- the back: mount boss between two slotted plates
    add("Metal", STEEL, lathe(B, 0, 1.50, [(0.50, 0.24), (0.50, 0.34), (0.40, 0.42), (0.0, 0.42)]))
    add("Metal", None, io_plate(B, -0.76, zc, 0.30), io_plate(B, 0.76, zc, 0.30))

    # ---- stand: tapered neck, a cut-corner base belted by a light bar
    neck = loft(UP, [(rrect(0, 0.32, 0.66, 0.24, 0.05, segs=1), 0.10), (rrect(0, 0.30, 0.46, 0.20, 0.05, segs=1), 1.55)])
    add("Metal", ALU, chamfer(neck, width=0.05))
    plan = [(-0.90, -0.25), (-0.62, -0.55), (0.62, -0.55), (0.90, -0.25), (0.90, 0.50), (-0.90, 0.50)]
    body = round_poly(inset(plan, 0.03), 0.08)
    base = loft(UP, [(round_poly(inset(plan, 0.07), 0.08), 0.0), (body, 0.05), (body, 0.12), (round_poly(inset(plan, 0.08), 0.08), 0.18)])
    add("Shell", CAPS, chamfer(base, width=0.05, where=at(UP, 0.18)))
    add("Glow", None, belt(round_poly(plan, 0.10), round_poly(inset(plan, 0.12), 0.06), 0.06, 0.115, phase=0.2, centre=(0, -0.02)))
    add("Metal", ALU, collar(UP, 0, 0.32, 0.30, 0.20, 0.07, 0.05))
    return a


# --------------------------------------------------------------------------- keyboard
def keyboard():
    """2.3 x 0.86 x 0.3. A belted case, a raised rim and forty-odd chunky keycaps."""
    a = Asset("keyboard", "Keyboard")
    add = a.add
    W, D = 2.3, 0.86
    body = rrect(0, 0, W - 0.07, D - 0.07, 0.10)
    case = loft(UP, [(rrect(0, 0, W - 0.13, D - 0.13, 0.10), 0.0), (body, 0.045), (body, 0.12), (rrect(0, 0, W - 0.10, D - 0.10, 0.10), 0.15)])
    add("Case", CAPS, case)
    add("Glow", None, belt(rrect(0, 0, W, D, 0.12), rrect(0, 0, W - 0.2, D - 0.2, 0.06), 0.055, 0.105, phase=0.6))
    rim = ring(UP, rrect(0, 0, W - 0.08, D - 0.08, 0.10), rrect(0, 0, W - 0.24, D - 0.24, 0.05), 0.13, 0.215)
    add("Frame", FRAMES, chamfer(rim, width=0.035, where=at(UP, 0.215)))
    add("Deck", DARK, prism(UP, rrect(0, 0, W - 0.22, D - 0.22, 0.05), 0.13, 0.17))

    # ---- keys: one cap, many places; modifiers in the accent colour, two in magenta
    pitch, x0, y0 = 0.16, -0.88, -0.24

    def cap(x, y, w=0.135):
        return Piece.of(block(UP, rect(x, y, w, 0.135), 0.155, 0.285, taper=0.84))

    for row in range(4):
        for col in range(12):
            x, y = x0 + col * pitch, y0 + row * pitch
            if (row, col) == (3, 11) or (row == 0 and 3 < col <= 7):
                continue                                              # the knob; the space bar's span
            if row == 0 and col == 3:
                add("Keys_Light", KEY_LIGHT, cap(x0 + 5 * pitch, y, 5 * pitch - 0.025))
            elif (row, col) in ((3, 0), (1, 11)):
                add("Keys_Glow", MAGENTA, cap(x, y))
            elif col in (0, 11) or row == 0:
                add("Keys_Accent", ACCENT, cap(x, y))
            else:
                add("Keys_Light", KEY_LIGHT, cap(x, y))
    add("Metal", ALU, lathe(UP, x0 + 11 * pitch, y0 + 3 * pitch, [(0.07, 0.16), (0.078, 0.27), (0.06, 0.305), (0.0, 0.305)]))
    return a


# --------------------------------------------------------------------------- mouse
def arch(w, h, z0=0.0, n=6):
    """A D-shaped section in (x, z): flat underneath, elliptical on top."""
    return [(w / 2 * math.cos(math.pi * k / n), z0 + h * math.sin(math.pi * k / n)) for k in range(n + 1)]


def mouse():
    """0.62 x 0.96 x 0.37. A humped shell, two-tone, a light spine and an underglow."""
    a = Asset("mouse", "Mouse")
    add = a.add
    z0 = 0.05
    keys = ((-0.475, 0.26, 0.08), (-0.43, 0.42, 0.17), (-0.30, 0.56, 0.27), (-0.12, 0.60, 0.315), (0.08, 0.58, 0.30),
            (0.30, 0.53, 0.24), (0.44, 0.45, 0.17), (0.50, 0.30, 0.09))

    def at_depth(d):                                               # width and height of the body at depth d (front positive)
        for (d0, w0, h0), (d1, w1, h1) in zip(keys, keys[1:]):
            if d0 <= d <= d1:
                t = (d - d0) / (d1 - d0)
                return w0 + (w1 - w0) * t, h0 + (h1 - h0) * t
        return keys[-1][1:]

    def shell(ds, grow=0.0):
        return loft(F, [(arch(at_depth(d)[0] + grow * 2, at_depth(d)[1] + grow, z0), d) for d in ds], soft=True)

    def strip(ds, w, proud):
        lift = 0.03                                               # keep the strip's underside off the shells' undersides
        return loft(F, [(rect(0, z0 + lift + (at_depth(d)[1] + proud - lift) / 2, w, at_depth(d)[1] + proud - lift), d) for d in ds])

    add("Shell", CAPS, soft(shell((-0.475, -0.43, -0.30, -0.12, 0.0))))
    add("Buttons", FRAMES, soft(shell((0.0, 0.08, 0.30, 0.44, 0.50), grow=0.012)))
    add("Glow", along((0, 1, 0), -0.02, 0.44, 0.1, 0.9), strip((-0.45, -0.43, -0.30, -0.12, 0.0), 0.11, 0.022))
    add("Shell", DARK, strip((0.0, 0.08, 0.30, 0.44, 0.50, 0.525), 0.11, 0.035))
    add("Metal", ALU, lathe(R, -0.21, z0 + 0.275, [(0.05, -0.08), (0.085, -0.06), (0.085, 0.06), (0.05, 0.08)]))
    plan = [(0.28 * math.cos(2 * math.pi * k / 10), 0.455 * math.sin(2 * math.pi * k / 10)) for k in range(10)]
    add("Shell", RUBBER, prism(UP, scaled(plan, 0.93), 0.0, z0 + 0.02))
    add("Glow", None, belt(scaled(plan, 1.04), scaled(plan, 0.80), 0.03, 0.075, phase=0.3, width=0.014))
    return a


# --------------------------------------------------------------------------- headset on its stand
def headset():
    """1.3 x 0.9 x 2.1. The headset hangs on a turned stand."""
    a = Asset("headset", "Headset")
    add = a.add
    cz, rad = 1.42, 0.56

    # ---- stand: belted base, post, a roller the band rests on
    add("Shell", CAPS, lathe(UP, 0, 0, [(0.36, 0.0), (0.42, 0.05), (0.42, 0.11), (0.30, 0.19), (0.13, 0.24), (0.13, 0.30)]))
    add("Glow", None, belt(ngon(0, 0, 0.46), ngon(0, 0, 0.36), 0.058, 0.104, phase=0.45))
    add("Metal", ALU, pipe([(0, 0, 0.26), (0, 0, 1.76)], 0.10))
    add("Shell", CAPS, lathe(F, 0, 1.77, [(0.09, -0.23), (0.13, -0.19), (0.13, 0.19), (0.09, 0.23)]))

    # ---- band with a padded crown
    arc = lambda a0, a1, n: [(rad * math.cos(math.radians(a0 + (a1 - a0) * k / n)), 0,                      # noqa: E731
                              cz + rad * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    add("Metal", STEEL, pipe(arc(8, 172, 10), 0.07))
    add("Fabric", FABRIC, soft(pipe(arc(48, 132, 6), 0.105)))

    # ---- ear cups: yoke, shell, cushion, light ring, cap
    for fr, s in ((R, 1), (L, -1)):
        add("Metal", ALU, chamfer(prism(fr, rrect(0, 1.38, 0.17, 0.42, 0.05, segs=1), 0.49, 0.60), width=0.03))
        add("Fabric", FABRIC, soft(lathe(fr, 0, 1.20, [(0.22, 0.345), (0.285, 0.375), (0.285, 0.47), (0.22, 0.47)], soft=True)))
        add("Shell", SHELL, lathe(fr, 0, 1.20, [(0.31, 0.45), (0.31, 0.55), (0.25, 0.615), (0.0, 0.615)]))
        add("Glow", around(fr, 0, 1.20, phase=0.25 * s), chamfer(ring(fr, ngon(0, 1.20, 0.215), ngon(0, 1.20, 0.135), 0.59, 0.65),
                                                               width=0.02, where=at(fr, 0.65)))
        add("Metal", ALU, stud(fr, 0, 1.20, 0.10, 0.615, 0.05))

    # ---- microphone on the left cup
    add("Shell", CAPS, pipe(fillet([(-0.50, -0.16, 1.16), (-0.50, -0.46, 1.00), (-0.50, -0.72, 1.00)], 0.12, 3), 0.042))
    add("Rubber", RUBBER, lathe(F, -0.50, 1.00, [(0.05, 0.66), (0.085, 0.70), (0.085, 0.80), (0.055, 0.84), (0.0, 0.84)]))
    return a


# --------------------------------------------------------------------------- wall shelf
def shelf():
    """5.0 x 1.3 x 2.6, back against the wall (+Y). Two boards on cut-corner uprights."""
    a = Asset("wall-shelf", "Shelf")
    add = a.add
    side = [(0.65, 0.0), (0.65, 2.60), (-0.42, 2.60), (-0.62, 2.40), (-0.62, 0.34), (-0.28, 0.0)]     # (y, z)
    for s in (1, -1):
        upright = cut(prism(R, side, s * 1.78, s * 2.02), prism(R, rrect(0.02, 1.19, 0.52, 0.78, 0.14), s * 1.6, s * 2.2))
        add("Frame", CAPS, chamfer(upright, width=0.05))
    for z, name, cell in ((0.30, "Wood_Mid", WOOD), (1.86, "Wood_Light", WOOD2)):
        add(name, cell, chamfer(prism(UP, rrect(0, -0.02, 5.0, 1.30, 0.08, segs=1), z, z + 0.22), width=0.055))
        add("Glow", None, light_bar(F, 0, z - 0.05, 3.3, 0.12, 0.47, 0.585))
    add("Frame", None, slotted(F, rrect(0, 1.19, 3.7, 0.92, 0.12), -0.61, -0.50,
                               [rrect(x, z, 0.62, 0.14, 0.06, segs=1) for x in (-1.2, -0.4, 0.4, 1.2) for z in (1.03, 1.35)], 0.04))
    for fr in (R, L):
        add("Metal", ALU, stud(fr, 0.0, 0.41, 0.08, 2.02), stud(fr, 0.0, 1.97, 0.08, 2.02))
    return a


# --------------------------------------------------------------------------- desk lamp
def lamp():
    """0.95 x 1.6 x 2.3. A belted base, two arms on turned knuckles, a shade with a lit lens."""
    a = Asset("desk-lamp", "Lamp")
    add = a.add
    add("Shell", CAPS, lathe(UP, 0, 0, [(0.40, 0.0), (0.46, 0.05), (0.46, 0.115), (0.34, 0.20), (0.16, 0.25), (0.16, 0.31)]))
    add("Glow", None, belt(ngon(0, 0, 0.50), ngon(0, 0, 0.40), 0.06, 0.106, phase=0.8))
    add("Glow", CYAN, stud(UP, 0, -0.30, 0.065, 0.20))
    elbow, head = (0, 0.42, 1.30), (0, -0.30, 2.12)
    add("Metal", ALU, pipe([(0, 0.02, 0.27), elbow], 0.09), pipe([elbow, head], 0.09))
    for _, y, z in (elbow, head):
        add("Shell", CAPS, lathe(R, y, z, [(0.10, -0.17), (0.15, -0.13), (0.15, 0.13), (0.10, 0.17)]))
    aim = Vector((0, -0.55, -0.835)).normalized()
    S = Frame(head, aim, up=Vector((0, 0.835, -0.55)).normalized())
    add("Shell", SHELL, lathe(S, 0, 0, [(0.13, -0.10), (0.18, 0.02), (0.40, 0.42), (0.42, 0.50), (0.42, 0.56)]))
    add("Metal", ALU, collar(S, 0, 0, 0.42, 0.53, 0.09, 0.035))
    add("Lens", LAMP, lathe(S, 0, 0, [(0.36, 0.50), (0.36, 0.585), (0.30, 0.612), (0.0, 0.612)]))
    return a


# --------------------------------------------------------------------------- speaker (one asset, placed twice)
def speaker():
    """0.98 x 0.93 x 1.52. A bellied cabinet, a slate baffle, a ringed woofer."""
    a = Asset("speaker", "Speaker")
    add = a.add
    wide = rrect(0, 0, 0.95, 0.90, 0.12)
    cabinet = loft(UP, [(rrect(0, 0, 0.88, 0.83, 0.11), 0.085), (wide, 0.20), (wide, 1.38), (rrect(0, 0, 0.87, 0.82, 0.11), 1.52)])
    add("Shell", CAPS, chamfer(cabinet, width=0.05, where=lambda e: at(UP, 0.085)(e) or at(UP, 1.52)(e)))
    add("Glow", None, belt(rrect(0, 0, 1.015, 0.965, 0.14), rrect(0, 0, 0.80, 0.75, 0.08), 0.205, 0.275, phase=0.15))
    for x in (-0.30, 0.30):
        for y in (-0.27, 0.27):
            add("Metal", None, foot(x, y, 0.42))

    # ---- baffle with two wells cut through it; woofer dish with a light ring and a cap; tweeter dome
    wells = kit.to_bm([Piece.of(prism(F, ngon(0, 0.60, 0.275), 0.3, 0.7)), Piece.of(prism(F, ngon(0, 1.17, 0.14), 0.3, 0.7))])
    baffle = cut(prism(F, rrect(0, 0.86, 0.78, 1.14, 0.10), 0.42, 0.505), wells)
    add("Frame", FRAMES, chamfer(baffle, width=0.035, where=at(F, 0.505)))
    add("Rubber", RUBBER, lathe(F, 0, 0.60, [(0.23, 0.44), (0.23, 0.485), (0.11, 0.462), (0.0, 0.462)]))
    add("Glow", around(F, 0, 0.60, phase=0.4), chamfer(ring(F, ngon(0, 0.60, 0.268), ngon(0, 0.60, 0.215), 0.44, 0.51),
                                                        width=0.018, where=at(F, 0.51)))
    add("Metal", ALU, stud(F, 0, 0.60, 0.10, 0.462, 0.05), stud(F, 0, 1.17, 0.105, 0.455, 0.06))

    # ---- back: the set's slotted plate
    add("Metal", None, io_plate(B, 0, 0.86, 0.45, w=0.34, h=0.64))
    return a


# --------------------------------------------------------------------------- the family
MAKERS = {
    "gaming-desk": (desk, 1.0),
    "gaming-chair": (chair, 1.0),
    "gaming-pc": (gaming_pc.make, gaming_pc.SCALE),
    "monitor": (monitor, 1.0),
    "keyboard": (keyboard, 1.0),
    "mouse": (mouse, 1.0),
    "headset": (headset, 1.0),
    "wall-shelf": (shelf, 1.0),
    "desk-lamp": (lamp, 1.0),
    "speaker": (speaker, 1.0),
}
LAYOUT = {                                    # position, turn (degrees about Z) for the family view
    "gaming-desk": ((0, 0, 0), 0),
    "gaming-chair": ((-0.5, -3.7, 0), 195),
    "gaming-pc": ((3.38, 0.75, DESK_TOP), 0),
    "monitor": ((-0.5, 0.80, DESK_TOP), 0),
    "keyboard": ((-0.5, -0.95, MAT_TOP), 0),
    "mouse": ((1.25, -0.90, MAT_TOP), 0),
    "headset": ((-3.75, -0.55, DESK_TOP), 20),
    "wall-shelf": ((0, 1.35, 5.75), 0),
    "desk-lamp": ((-3.85, 1.25, DESK_TOP), -35),
    "speaker": ((-2.75, 1.15, DESK_TOP), -12),
}
SECOND_SPEAKER = ((1.75, 1.15, DESK_TOP), 12)


def drop_copies():
    """Remove the view-only second speaker (it would keep the old speaker meshes alive through a rebuild)."""
    col = bpy.data.collections.get("JamNova_layout-copies")
    for ob in list(col.objects) if col else ():
        bpy.data.objects.remove(ob, do_unlink=True)


def build(slug):
    make, scale = MAKERS[slug]
    if slug == "speaker":
        drop_copies()
    report = make().build(scale)
    place(slug, *LAYOUT[slug])
    return sum(report.values())


def layout():
    for slug, (pos, turn) in LAYOUT.items():
        if f"JamNova_{slug}" in bpy.data.collections:
            place(slug, pos, turn)
    # the second speaker is the same meshes again, in a collection of its own (view only, never exported)
    col = bpy.data.collections.get("JamNova_layout-copies")
    if col is None:
        col = bpy.data.collections.new("JamNova_layout-copies")
        bpy.context.scene.collection.children.link(col)
    drop_copies()
    if "JamNova_speaker" in bpy.data.collections:
        m = Matrix.Translation(SECOND_SPEAKER[0]) @ Matrix.Rotation(math.radians(SECOND_SPEAKER[1]), 4, "Z")
        for ob in objects("speaker"):
            twin = bpy.data.objects.new(ob.name + "_B", ob.data)
            twin.matrix_world = m @ common._home(ob)
            col.objects.link(twin)
    bpy.context.view_layer.update()


def build_all():
    totals = {slug: build(slug) for slug in MAKERS}
    layout()
    return totals


def export_all():
    return [export_raw(slug) for slug in MAKERS]
