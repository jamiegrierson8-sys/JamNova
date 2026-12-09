"""Kitchenware set A (C77): the gameplay tools and cookware.

Fourteen modules and a main mesh in one asset, each its own mesh, sharing one texture. One family:
warm cream enamel with coral-red handles, knobs and trim, pale beech, steel painted by what it
mirrors, dark non-stick bakeware and a little teal. Tier-neutral, a little oversized and chunky
(a hand is one stud wide), nothing thinner than 0.06.

    Board       x = 0    chopping board 2.6 x 1.7, one end dipped in coral        gameplay
    Knife       x = 4    chef's knife 1.9 long                                    gameplay (held)
    Bowl        x = 8    mixing bowl 1.86 across                                  gameplay (filled)
    Whisk       x = 12   balloon whisk                                            gameplay (held)
    Spatula     x = 16   slotted turner                                           gameplay (held)
    Spoon       x = 20   wooden spoon                                             gameplay (held)
    RollingPin  x = 24   rolling pin 2.64 long, lying along x                     gameplay (held)
    FryingPan   x = 28   frying pan 1.8 across                                    gameplay (held, filled)
    Saucepan    x = 32   saucepan 1.26 across                                     gameplay (held, filled)
    Lid         x = 36   the saucepan's lid                                       gameplay (lifts off)
    Tray        x = 40   baking tray 2.4 x 1.4                                    gameplay (carried, filled)
    Tin         x = 44   round cake tin 1.56 across                               gameplay (filled)
    Jug         x = 48   measuring jug                                            gameplay (held, filled)
    Scales      x = 52   kitchen scales with a pan                                gameplay (weighing)
    main        x = -4   an oven glove in the first chair's red gingham           decorative

Each stands or lies where it would on a worktop, its placement point the middle of its base at
z = 0. A held tool lies along y with its handle to -Y; its `Grip_` point is where the hand goes and
looks from the handle towards the working end (+Y).
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "kitchenware", "kitchenware-tools-v1", "KWAREA", 1.0
CREAM, CORAL, BEECH, TEAL, NONSTICK, METAL, DIAL = (H.X[i] for i in range(7))
PITCH = 4.0
ORDER = ["Board", "Knife", "Bowl", "Whisk", "Spatula", "Spoon", "RollingPin", "FryingPan", "Saucepan", "Lid", "Tray", "Tin", "Jug", "Scales"]
X = {name: i * PITCH for i, name in enumerate(ORDER)}
MITT = -PITCH
MOVING = {name: dict(parts=[name + "_*"], place=(X[name], 0.0, 0.0)) for name in ORDER}

WHISK_A, WHISK_D = Vector((X["Whisk"], -1.0, 0.10)), Vector((0.0, 1.94, 0.30)).normalized()      # the whisk leans on its balloon
SCALE_Y = 0.06                                                    # the scales' body is drawn this far back so that its base is centred
SLOPE_O = (X["Scales"], -0.26 + SCALE_Y, 0.41)                    # the middle of the scales' sloping face
SLOPE_N, SLOPE_U = (0.0, -0.5039, 0.8638), (0.0, 0.8638, 0.5039)  # its normal, and up along it
DISH = (X["Scales"], 0.26 + SCALE_Y)

GRIP = "the hand's place; looks from the handle towards the working end (+Y)"
ATTACH = {
    "On_Board": dict(at=(X["Board"] - 0.15, 0.0, 0.18), yaw=0.0, note="KWAREA_Board: the middle of the bare wood, where food is cut"),
    "Grip_Knife": dict(at=(X["Knife"], -0.55, 0.085), yaw=180.0, note="KWAREA_Knife: " + GRIP + "; the edge is on the -x side"),
    "In_Bowl": dict(at=(X["Bowl"], 0.0, 0.13), yaw=0.0, note="KWAREA_Bowl: the bowl's floor (0.9 across; 1.7 across at the rim, 0.9 deep)"),
    "Grip_Whisk": dict(at=tuple(WHISK_A + WHISK_D * 0.36), yaw=180.0, note="KWAREA_Whisk: " + GRIP + "; the whisk leans up 9 degrees"),
    "Grip_Spatula": dict(at=(X["Spatula"], -0.62, 0.09), yaw=180.0, note="KWAREA_Spatula: " + GRIP),
    "Grip_Spoon": dict(at=(X["Spoon"], -0.60, 0.075), yaw=180.0, note="KWAREA_Spoon: " + GRIP),
    "Grip_RollingPin": dict(at=(X["RollingPin"], 0.0, 0.23), yaw=90.0, note="KWAREA_RollingPin: the middle of the barrel, on its axis (the pin lies along x; a handle at each end, 1.1 from here)"),
    "Grip_FryingPan": dict(at=(X["FryingPan"], -1.50, 0.27), yaw=180.0, note="KWAREA_FryingPan: " + GRIP),
    "In_FryingPan": dict(at=(X["FryingPan"], 0.0, 0.075), yaw=0.0, note="KWAREA_FryingPan: the pan's floor (1.3 across)"),
    "Grip_Saucepan": dict(at=(X["Saucepan"], -1.20, 0.63), yaw=180.0, note="KWAREA_Saucepan: " + GRIP),
    "In_Saucepan": dict(at=(X["Saucepan"], 0.0, 0.085), yaw=0.0, note="KWAREA_Saucepan: the pan's floor (1.06 across, 0.68 deep)"),
    "Lid": dict(at=(X["Saucepan"], 0.0, 0.77), yaw=0.0, note="KWAREA_Saucepan: where KWAREA_Lid's placement point goes when the lid is on"),
    "Grip_Lid": dict(at=(X["Lid"], 0.0, 0.42), yaw=0.0, note="KWAREA_Lid: the top of the knob"),
    "On_Tray": dict(at=(X["Tray"], 0.0, 0.066), yaw=0.0, note="KWAREA_Tray: the tray's floor (2.24 x 1.24)"),
    "In_Tin": dict(at=(X["Tin"], 0.0, 0.07), yaw=0.0, note="KWAREA_Tin: the tin's floor (1.38 across, 0.56 deep)"),
    "Grip_Jug": dict(at=(X["Jug"], -0.68, 0.51), yaw=180.0, note="KWAREA_Jug: the handle; the spout is at +Y"),
    "In_Jug": dict(at=(X["Jug"], 0.0, 0.085), yaw=0.0, note="KWAREA_Jug: the jug's floor (0.6 across, 0.8 deep)"),
    "On_Scales": dict(at=(DISH[0], DISH[1], 0.80), yaw=0.0, note="KWAREA_Scales: the middle of the weighing pan (1.0 across inside)"),
}
WEIGHTS = {"Board_*": 0.8, "Tray_*": 0.8, "Scales_Dial": 2.2, "Knife_*": 1.4, "Whisk_*": 1.2, "Spatula_*": 1.3, "Spoon_*": 1.3, "Mitt*": 1.2, "Jug_*": 1.2, "Lid_*": 1.1}
INFO = dict(name="Kitchenware: tools and cookware", category="kitchenware",
            gameplay="Board, Knife, Bowl, Whisk, Spatula, Spoon, RollingPin, FryingPan, Saucepan, Lid, Tray, Tin, Jug, Scales",
            decorative="the main mesh KWAREA (an oven glove)",
            notes="Fourteen modules, each its own mesh with its placement point at the middle of its base. Held tools lie along y, handle to -Y. "
                  "The board is 2.6 x 1.7 (the Prep counter's Board point), the tray 2.4 x 1.4 (an oven's Tray point); the frying pan and the saucepan "
                  "stand on a hob ring by their placement points; KWAREA_Lid sits on the saucepan's Lid point.")
VIEWS = [("front", (-0.1, -1.0, 0.7)), ("above", (0.0, -0.3, 1.2))]


def along(p0, d):
    """A frame at p0 whose depth runs along d (as `v1.rod` makes it)."""
    n = Vector(d).normalized()
    a = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    right = a.cross(n).normalized()
    return Frame(tuple(p0), tuple(n), up=tuple(n.cross(right)))


def sweep(points, r, sides=6):
    """One round bar through a run of points, capped: a wire or a handle in a single piece (rods laid end to end
    leave coincident surfaces where two of them run nearly straight on)."""
    pts = [Vector(q) for q in points]
    tans = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    ref = Vector((1, 0, 0)) if abs(tans[0].x) < 0.9 else Vector((0, 0, 1))
    u = (ref - tans[0] * ref.dot(tans[0])).normalized()
    bm = bmesh.new()
    rings = []
    for q, t in zip(pts, tans):
        u = (u - t * u.dot(t)).normalized()
        w = t.cross(u)
        rings.append([bm.verts.new(q + (u * math.cos(2 * math.pi * k / sides) + w * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)])
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(sides):
            bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bm.normal_update()
    return bm


def gingham(p, mask, a, b, pitch=0.12):
    """The first chair's red gingham, woven along coordinates a and b."""
    if not mask.any():
        return
    P = p.P[mask]
    u = (np.floor(P[:, a] / pitch + 0.25) % 2).astype(bool)
    v = (np.floor(P[:, b] / pitch) % 2).astype(bool)
    cream, pink, red = np.array([0.97, 0.94, 0.86]), np.array([0.93, 0.50, 0.44]), np.array([0.80, 0.16, 0.14])
    p.colour[mask] = np.where((u & v)[:, None], red, np.where((u | v)[:, None], pink, cream))


def mirror(p, mask, lo=(0.34, 0.37, 0.43), hi=(0.97, 0.98, 1.0)):
    """Steel, painted by what it mirrors: the sky above, the room below, a dark horizon between."""
    if not mask.any():
        return
    n, P = p.N[mask], p.P[mask]
    t = np.clip(0.42 + 0.40 * n[:, 2] - 0.14 * np.abs(n[:, 0]) + 0.10 * (-n[:, 1]) + 0.07 * np.sin(2.1 * (1.7 * P[:, 0] + 2.3 * P[:, 1])), 0, 1)
    t = np.where(np.abs(n[:, 2] + 0.15) < 0.22, t * 0.62, t)
    lo, hi = np.array(lo), np.array(hi)
    p.colour[mask] = lo[None, :] + (hi - lo)[None, :] * t[:, None]


def make():
    c = H.Asset(MOD)
    add = c.add
    cream, coral, beech, teal = c.t(CREAM, 0.45, 0.95), c.t(CORAL, 0.45, 0.95), c.t(BEECH, 0.45, 0.95), c.t(TEAL, 0.45, 0.95)
    dark, metal, dial = c.t(NONSTICK, 0.40, 0.90), c.t(METAL, 0.45, 1.0), c.t(DIAL, 0.6, 1.0)

    # Board: a slab of beech, one short end dipped in coral paint
    cx = X["Board"]
    add("Board_Wood", beech, kit.slab(UP, kit.rrect(cx - 0.045, 0.0, 2.49, 1.68, 0.19, 4), 0.0, 0.18, front=0.035, back=0.035))
    end = [(0.78, -0.85), (1.10, -0.85)] + [(1.10 + 0.20 * math.cos(math.radians(a)), -0.65 + 0.20 * math.sin(math.radians(a))) for a in (-60, -30)] + [(1.30, -0.65), (1.30, 0.65)]
    end += [(1.10 + 0.20 * math.cos(math.radians(a)), 0.65 + 0.20 * math.sin(math.radians(a))) for a in (30, 60)] + [(1.10, 0.85), (0.78, 0.85)]
    add("Board_Dip", coral, kit.slab(UP, [(cx + a, b) for a, b in end], 0.014, 0.194, front=0.035))

    # Knife: a coral handle, a steel bolster, a broad blade lying flat with its edge to -x
    cx = X["Knife"]
    add("Knife_Handle", coral, kit.slab(UP, kit.rrect(cx, -0.55, 0.22, 0.82, 0.07, 3), 0.0, 0.17, front=0.03, back=0.03))
    add("Knife_Bolster", metal, box(cx - 0.125, cx + 0.125, -0.18, -0.06, 0.012, 0.158, e=0.0))
    blade = [(0.115, -0.10), (0.115, 0.52), (0.07, 0.80), (-0.02, 0.95), (-0.14, 0.84), (-0.26, 0.56), (-0.31, 0.20), (-0.31, -0.10)]
    add("Knife_Blade", metal, prism(UP, [(cx + a, b) for a, b in blade], 0.055, 0.115))

    # Bowl: cream enamel, a coral rim and band
    cx = X["Bowl"]
    add("Bowl_Body", cream, lathe(UP, cx, 0.0, [(0.0, 0.04), (0.44, 0.04), (0.52, 0.09), (0.72, 0.38), (0.86, 0.73), (0.90, 0.90), (0.93, 0.95), (0.93, 0.99),
                                                 (0.86, 0.99), (0.82, 0.75), (0.67, 0.40), (0.47, 0.15), (0.0, 0.12)], sides=20))
    add("Bowl_Foot", coral, lathe(UP, cx, 0.0, [(0.43, 0.0), (0.46, 0.03), (0.46, 0.065)], sides=20))

    # Whisk: a coral handle, a steel collar, three loops of wire; it leans on its balloon
    A, d = WHISK_A, WHISK_D
    fr = along(A, d)
    add("Whisk_Handle", coral, lathe(fr, 0, 0, [(0.0, 0.0), (0.07, 0.0), (0.10, 0.05), (0.10, 0.58), (0.085, 0.78), (0.085, 0.80)], sides=10))
    add("Whisk_Collar", metal, lathe(fr, 0, 0, [(0.075, 0.76), (0.075, 0.93), (0.05, 0.97)], sides=10))
    e1 = Vector((1, 0, 0))
    e2 = d.cross(e1).normalized()
    s0, K = 0.90, 8
    for j, (lw, rw) in enumerate(((1.05, 0.36), (0.975, 0.33), (0.90, 0.30))):            # nested, as a real whisk's are
        side = e1 * math.cos(math.radians(60 * j)) + e2 * math.sin(math.radians(60 * j))
        pts = []
        for k in range(-K, K + 1):
            th = 0.2 + (math.pi - 0.2) * (K - abs(k)) / K                                    # out along one side, round the tip, back along the other;
                                                                                             # the ends enter the collar from its sides, apart from one another
            rad = rw * math.sin(th) * (0.6 + 0.4 * th / math.pi)
            pts.append(A + d * (s0 + lw * (1 - math.cos(th)) / 2) + side * (rad if k < 0 else -rad))
        add("Whisk_Wire", metal, sweep(pts, 0.032, sides=6))

    # Spatula: a coral handle, a steel neck, a teal slotted blade lying flat
    cx = X["Spatula"]
    add("Spatula_Handle", coral, lathe(along((cx, -1.0, 0.09), (0, 1, 0)), 0, 0, [(0.0, 0.0), (0.07, 0.0), (0.09, 0.05), (0.09, 0.70), (0.07, 0.80)], sides=10))
    add("Spatula_Neck", metal, v1.rod((cx, -0.24, 0.09), (cx, 0.22, 0.042), 0.036, sides=6))
    add("Spatula_Blade", teal, kit.slab(UP, [(cx - 0.20, 0.15), (cx + 0.20, 0.15), (cx + 0.30, 0.30), (cx + 0.30, 0.95), (cx - 0.30, 0.95), (cx - 0.30, 0.30)], 0.0, 0.07, front=0.02))

    # Spoon: beech, the end of the handle dipped in coral
    cx = X["Spoon"]
    add("Spoon_Dip", coral, lathe(along((cx, -1.0, 0.08), (0, 1, 0)), 0, 0, [(0.0, 0.0), (0.055, 0.0), (0.08, 0.04), (0.08, 0.40)], sides=10))
    add("Spoon_Wood", beech, lathe(along((cx, -0.64, 0.08), (0, 1, 0)), 0, 0, [(0.07, 0.0), (0.07, 0.70), (0.058, 1.12)], sides=10))
    add("Spoon_Wood", beech, lathe(UP, cx, 0.68, [(0.0, 0.0), (0.15, 0.0), (0.27, 0.07), (0.30, 0.16), (0.25, 0.16), (0.14, 0.075), (0.0, 0.065)], sides=16))

    # Rolling pin: a beech barrel between two coral handles, lying along x
    cx, zc = X["RollingPin"], 0.23
    add("RollingPin_Barrel", beech, lathe(FX, 0.0, zc, [(0.20, cx - 0.78), (0.23, cx - 0.72), (0.23, cx + 0.72), (0.20, cx + 0.78)], sides=14))
    add("RollingPin_Handle", coral, lathe(FX, 0.0, zc, [(0.0, cx - 1.32), (0.09, cx - 1.29), (0.11, cx - 1.20), (0.085, cx - 1.0), (0.085, cx - 0.76)], sides=10))
    add("RollingPin_Handle", coral, lathe(FX, 0.0, zc, [(0.085, cx + 0.76), (0.085, cx + 1.0), (0.11, cx + 1.20), (0.09, cx + 1.29), (0.0, cx + 1.32)], sides=10))

    # Frying pan: cream enamel outside, dark inside; a steel bracket and a coral handle
    cx = X["FryingPan"]
    add("FryingPan_Body", cream, lathe(UP, cx, 0.0, [(0.0, 0.0), (0.62, 0.0), (0.70, 0.04), (0.86, 0.27), (0.90, 0.30), (0.83, 0.30), (0.66, 0.08), (0.0, 0.07)], sides=20))
    add("FryingPan_Bracket", metal, box(cx - 0.09, cx + 0.09, -1.04, -0.80, 0.17, 0.26, e=0.0))
    add("FryingPan_Handle", coral, lathe(along((cx, -0.98, 0.215), (0, -1, 0.10)), 0, 0, [(0.07, 0.0), (0.095, 0.10), (0.10, 0.85), (0.07, 0.98), (0.0, 1.0)], sides=10))

    # Saucepan and its lid (two modules)
    cx = X["Saucepan"]
    add("Saucepan_Body", cream, lathe(UP, cx, 0.0, [(0.0, 0.0), (0.52, 0.0), (0.58, 0.05), (0.60, 0.70), (0.63, 0.74), (0.63, 0.77), (0.55, 0.77), (0.53, 0.09), (0.0, 0.08)], sides=18))
    add("Saucepan_Bracket", metal, box(cx - 0.08, cx + 0.08, -0.76, -0.56, 0.55, 0.64, e=0.0))
    add("Saucepan_Handle", coral, lathe(along((cx, -0.71, 0.595), (0, -1, 0.06)), 0, 0, [(0.065, 0.0), (0.09, 0.10), (0.095, 0.80), (0.07, 0.92), (0.0, 0.94)], sides=10))
    cx = X["Lid"]
    add("Lid_Dome", cream, lathe(UP, cx, 0.0, [(0.0, 0.0), (0.66, 0.0), (0.66, 0.05), (0.58, 0.10), (0.32, 0.19), (0.10, 0.22), (0.0, 0.22)], sides=18))
    add("Lid_Knob", coral, lathe(UP, cx, 0.0, [(0.055, 0.20), (0.055, 0.28), (0.13, 0.32), (0.13, 0.38), (0.08, 0.42), (0.0, 0.42)], sides=10))

    # Baking tray: dark non-stick, a coral silicone grip on each short end
    cx = X["Tray"]
    tray = c.body("Tray_Body", prism(UP, kit.rrect(cx, 0.0, 2.4, 1.4, 0.14, 3), 0.0, 0.15), dark, floor=dark)
    tray.pocket(UP, 0.15, kit.rrect(cx, 0.0, 2.24, 1.24, 0.09, 3), depth=0.085)
    for s in (-1, 1):
        x0, x1 = sorted((cx + s * 1.235, cx + s * 1.10))
        add("Tray_Grip", coral, chamfer(box(x0, x1, -0.32, 0.32, 0.10, 0.185, e=0.0), width=0.02))

    # Cake tin: dark non-stick, a steel clasp
    cx = X["Tin"]
    add("Tin_Body", dark, lathe(UP, cx, 0.0, [(0.0, 0.0), (0.73, 0.0), (0.75, 0.02), (0.75, 0.58), (0.78, 0.60), (0.78, 0.63), (0.69, 0.63), (0.69, 0.07), (0.0, 0.07)], sides=20))
    add("Tin_Clasp", metal, box(cx - 0.10, cx + 0.10, -0.80, -0.72, 0.20, 0.44, e=0.0))
    add("Tin_Clasp", metal, box(cx - 0.04, cx + 0.04, -0.85, -0.79, 0.24, 0.40, e=0.0))

    # Measuring jug: teal enamel, a pinched spout to +Y, a coral handle to -Y
    cx = X["Jug"]
    jug = lathe(UP, cx, 0.0, [(0.0, 0.0), (0.30, 0.0), (0.34, 0.04), (0.37, 0.80), (0.40, 0.88), (0.40, 0.90), (0.33, 0.90), (0.325, 0.78), (0.30, 0.09), (0.0, 0.08)], sides=16)
    for v in jug.verts:
        r = math.hypot(v.co.x - cx, v.co.y)
        if r > 0.2 and v.co.z > 0.75:
            ang = abs(math.degrees(math.atan2(v.co.x - cx, v.co.y)))          # from +Y
            pull = (0.15 if ang < 5 else 0.04 if ang < 30 else 0.0) * (1.0 if v.co.z > 0.85 else 0.35)
            v.co.y += pull
    add("Jug_Body", teal, jug)
    add("Jug_Handle", coral, sweep([(cx, -0.33, 0.74), (cx, -0.60, 0.74), (cx, -0.68, 0.66), (cx, -0.68, 0.36), (cx, -0.61, 0.27), (cx, -0.31, 0.20)], 0.06, sides=8))

    # Scales: a cream body with a dial on its sloping face, a steel pan on a post
    cx, oy = X["Scales"], SCALE_Y
    add("Scales_Body", cream, chamfer(prism(FX, [(-0.62 + oy, 0.0), (0.50 + oy, 0.0), (0.50 + oy, 0.62), (0.10 + oy, 0.62), (-0.62 + oy, 0.20)], cx - 0.60, cx + 0.60), width=0.04))
    add("Scales_Dial", dial, lathe(Frame(SLOPE_O, SLOPE_N, up=SLOPE_U), 0, 0, [(0.33, -0.02), (0.33, 0.04), (0.28, 0.04), (0.28, 0.02), (0.0, 0.02)], sides=18))
    add("Scales_Post", metal, lathe(UP, DISH[0], DISH[1], [(0.11, 0.60), (0.11, 0.635), (0.08, 0.66), (0.08, 0.76)], sides=10))
    add("Scales_Pan", metal, lathe(UP, DISH[0], DISH[1], [(0.0, 0.74), (0.16, 0.74), (0.50, 0.86), (0.56, 0.92), (0.56, 0.95), (0.50, 0.95), (0.18, 0.80), (0.0, 0.79)], sides=18))

    # the main mesh: an oven glove
    mx = MITT
    body = [(-0.36, -0.45), (0.36, -0.45), (0.38, 0.30), (0.33, 0.52), (0.20, 0.67), (0.0, 0.72), (-0.20, 0.67), (-0.33, 0.52), (-0.38, 0.30)]
    thumb = [(0.30, -0.20), (0.50, -0.12), (0.62, 0.06), (0.60, 0.24), (0.48, 0.30), (0.36, 0.22)]
    add("Mitt", cream, kit.slab(UP, [(mx + a, b) for a, b in body], 0.012, 0.17, front=0.05))
    add("Mitt", cream, kit.slab(UP, [(mx + a, b) for a, b in thumb], 0.022, 0.15, front=0.04))
    add("MittCuff", cream, kit.slab(UP, kit.rrect(mx, -0.58, 0.80, 0.30, 0.05, 2), 0.0, 0.19, front=0.03))
    return c.done()


def inner(p, mask, cx, cy, rim):
    """The inside of a turned vessel: what faces its axis, and its floor."""
    rx, ry = p.P[..., 0] - cx, p.P[..., 1] - cy
    rr = np.maximum(np.hypot(rx, ry), 1e-6)
    return mask & (((p.N[..., 0] * rx + p.N[..., 1] * ry) / rr < -0.25) | ((p.N[..., 2] > 0.5) & (p.P[..., 2] < rim - 0.05)))


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    up, down = p.facing((0, 0, 1), 0.7), p.facing((0, 0, -1), 0.7)
    CORAL_C, CREAM_C = (0.90, 0.33, 0.27), (0.97, 0.93, 0.82)

    # wood
    cx = X["Board"]
    board = H.part(p, "Board_Wood")
    H.wood(p, board, axis=0, seed=2, lines=2.2, strength=0.40)
    p.fill(board & (x > cx + 0.735) & (x <= cx + 0.78), CREAM_C)
    H.wood(p, H.part(p, "Spoon_Wood"), axis=1, seed=5, lines=3.0, strength=0.35)
    H.wood(p, H.part(p, "RollingPin_Barrel"), axis=0, seed=7, lines=2.6, strength=0.35)

    # steel
    steel = H.part(p, "Knife_Blade", "Knife_Bolster", "Whisk_Wire", "Whisk_Collar", "Spatula_Neck", "FryingPan_Bracket", "Saucepan_Bracket", "Tin_Clasp", "Scales_Post", "Scales_Pan")
    mirror(p, steel)
    cx = X["Knife"]
    blade = H.part(p, "Knife_Blade")
    edge = np.interp(y, [-0.10, 0.20, 0.56, 0.84, 0.95], [-0.31, -0.31, -0.26, -0.14, -0.02])
    p.tint(blade, (0.56, 0.60, 0.68), 0.42)                                  # the flat of the blade: a mid steel, so the ground edge shows
    p.tint(H.part(p, "Scales_Pan"), (0.60, 0.64, 0.72), 0.34)
    p.fill(blade & (x - cx < edge + 0.055), (0.97, 0.98, 1.0))
    p.tint(blade & (x - cx >= edge + 0.055) & (x - cx < edge + 0.07), (0.42, 0.45, 0.52), 0.55)
    handle = H.part(p, "Knife_Handle") & up
    for ry in (-0.78, -0.34):
        p.fill(handle & ((x - cx) ** 2 + (y - ry) ** 2 < 0.045 ** 2), (0.86, 0.88, 0.92))
    for name, by in (("FryingPan", -0.92), ("Saucepan", -0.66)):
        m = H.part(p, name + "_Bracket") & up
        p.fill(m & ((np.abs(x - X[name]) - 0.045) ** 2 + (y - by) ** 2 < 0.022 ** 2), (0.42, 0.45, 0.52))

    # the bowl: a coral rim and band outside, a paler inside
    cx = X["Bowl"]
    bowl = H.part(p, "Bowl_Body")
    ins = inner(p, bowl, cx, 0.0, 0.99)
    p.fill(ins, (0.99, 0.97, 0.90))
    p.fill(bowl & ~ins & (z > 0.925), CORAL_C)
    p.fill(bowl & ~ins & (z > 0.67) & (z < 0.79), CORAL_C)

    # the frying pan: dark inside with a faint spiral, a steel rim
    cx = X["FryingPan"]
    pan = H.part(p, "FryingPan_Body")
    ins = inner(p, pan, cx, 0.0, 0.30)
    r = np.hypot(x - cx, y)
    tone = 1.0 + 0.10 * np.sin(r * 52.0)
    p.colour[ins] = np.clip(np.array([0.20, 0.21, 0.26])[None, :] * tone[ins][:, None], 0, 1)
    p.fill(pan & up & (z > 0.29), (0.64, 0.67, 0.73))
    p.fill(pan & ~ins & (z > 0.215) & (z < 0.29) & ~up, CORAL_C)

    # the saucepan: steel inside, a coral band under the rim; its lid: a coral line round the edge, steel underneath
    cx = X["Saucepan"]
    pan = H.part(p, "Saucepan_Body")
    ins = inner(p, pan, cx, 0.0, 0.77)
    p.fill(ins, (0.80, 0.82, 0.86))
    jp.brushed(p, ins, axis=2, amount=0.05)
    p.fill(pan & up & (z > 0.76), (0.66, 0.69, 0.75))
    p.fill(pan & ~ins & (z > 0.58) & (z < 0.69), CORAL_C)
    cx = X["Lid"]
    lid = H.part(p, "Lid_Dome")
    r = np.hypot(x - cx, y)
    nz = p.N[..., 2]
    p.fill(lid & (r > 0.50) & (nz > 0.25) & (nz < 0.93), CORAL_C)
    p.fill(lid & (np.abs(nz) <= 0.25), (0.80, 0.82, 0.86))
    p.fill(lid & down, (0.74, 0.76, 0.80))

    # bakeware: a lighter floor with pressed ridges; the tin's rolled rim
    cx = X["Tray"]
    tray = H.part(p, "Tray_Body")
    floor = tray & up & (z < 0.10)
    p.tint(floor, (0.42, 0.44, 0.50), 0.55)
    jp.ribs(p, floor & (np.abs(x - cx) < 0.98) & (np.abs(y) < 0.50), axis=0, pitch=0.22, colour=(0.20, 0.21, 0.26), amount=0.55)
    p.tint(tray & up & (z > 0.14), (0.50, 0.52, 0.58), 0.6)
    cx = X["Tin"]
    tin = H.part(p, "Tin_Body")
    ins = inner(p, tin, cx, 0.0, 0.63)
    p.tint(ins & up, (0.42, 0.44, 0.50), 0.5)
    p.tint(tin & (z > 0.585), (0.56, 0.58, 0.64), 0.7)
    p.tint(tin & ~ins & (np.abs(z - 0.10) < 0.022), (0.50, 0.52, 0.58), 0.6)

    # the jug: cream inside, white measures on both flanks
    cx = X["Jug"]
    jug = H.part(p, "Jug_Body")
    ins = inner(p, jug, cx, 0.0, 0.90)
    p.fill(ins, CREAM_C)
    p.fill(jug & up & (z > 0.89), CREAM_C)
    flank = jug & ~ins & (np.abs(x - cx) > 0.22) & (z < 0.80)
    for k, zk in enumerate((0.20, 0.30, 0.40, 0.50, 0.60, 0.70)):
        p.fill(flank & (np.abs(z - zk) < 0.014) & (np.abs(y) < (0.15 if k % 2 == 0 else 0.08)), (0.97, 0.96, 0.90))

    # the spatula's slots
    cx = X["Spatula"]
    sp = H.part(p, "Spatula_Blade") & (up | down)
    for sx in (-0.15, 0.0, 0.15):
        dy = np.clip(np.abs(y - 0.62) - 0.19, 0, None)
        p.fill(sp & (np.hypot(x - cx - sx, dy) < 0.032), (0.06, 0.22, 0.24))

    # the scales: a coral band round the foot; the dial
    cx = X["Scales"]
    body = H.part(p, "Scales_Body")
    p.fill(body & (z > 0.04) & (z < 0.12) & ~up & ~down, CORAL_C)
    d = H.part(p, "Scales_Dial")
    if d.any():
        q = p.P[d] - np.array(SLOPE_O)
        u, v = q[:, 0], q @ np.array(SLOPE_U)
        r, a = np.hypot(u, v), np.degrees(np.arctan2(v, u))
        col = np.tile(np.array([0.98, 0.97, 0.93]), (len(r), 1))
        near = np.abs((a + 15.0) % 30.0 - 15.0)                                # degrees to the nearest of twelve marks
        col[(r > 0.20) & (r < 0.262) & (np.radians(near) * r < 0.013)] = (0.16, 0.17, 0.22)
        col[(r > 0.235) & (r < 0.262) & (np.radians(np.abs((a + 7.5) % 15.0 - 7.5)) * r < 0.008)] = (0.16, 0.17, 0.22)
        na = np.radians(62.0)
        t = u * math.cos(na) + v * math.sin(na)
        off = np.abs(-u * math.sin(na) + v * math.cos(na))
        col[(t > -0.05) & (t < 0.22) & (off < 0.020 * (1.15 - t / 0.25))] = CORAL_C
        col[r < 0.045] = (0.16, 0.17, 0.22)
        face = r < 0.279
        p.colour[d] = np.where(face[:, None], col, p.colour[d])
        bez = np.zeros_like(d)
        bez[d] = ~face
        mirror(p, bez)

    # the oven glove: red gingham, a ribbed cream cuff
    gingham(p, H.part(p, "Mitt"), 0, 1)
    cuff = H.part(p, "MittCuff")
    p.fill(cuff, CREAM_C)
    jp.ribs(p, cuff & up, axis=0, pitch=0.08, colour=(0.78, 0.72, 0.58), amount=0.5)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.70, light=0.18, edge=0.10)
    p.edges(0.02, 0.25, mask=steel)
