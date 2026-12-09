"""Camera stand tier 8 (C77): the clockwork pedestal for the steampunk camera.

An urn of brass rods on a dark walnut plinth with three cast claw feet. Inside the cage a steel
screw rises through a great toothed wheel; a worm turns the wheel, a spur wheel turns the worm,
and a hand crank with a walnut grip turns the spur wheel's pinion: wind it and the camera goes up.
A copper steam pipe climbs the far side, coils three times round the neck and ends at a pressure
gauge under glass with a red hand wheel and a relief whistle. At the top a brass bell carries the
cradle: a tray with a leather pad, a rail and three thumb-screws, cut away in front for the lens.

What matters, in order: the urn's outline (feet, belly of rods, neck, bell); the gear train on
the crank side and the gauge on the other (the two places that reward a close look); brass,
copper and walnut told apart at a distance.

The camera looks along +X and sits on the tray; its bottom centre is ATTACH["Camera"]. The stand
does not include the camera.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FA, FF, FK, FX, UP, Frame, box, chamfer, jp, kit, lathe, prism, rect, ring, v1

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "stands", "camera-stand-08-v1", "STAND08", 4.4
BRASS, CAST, COPPER, WALNUT, FACE, RED, STEEL, GLASSC, PAD = (H.X[i] for i in range(9))
ATT, AX = 4.20, 0.10                                         # the tray's top; how far forward of the column the camera's middle sits
GLASS = 0.75
ATTACH = {"Camera": dict(at=(AX, 0.0, ATT), yaw=0.0, note="the camera's bottom centre, on the tray's pad; it looks along +X")}
WITH = [dict(slug="camera-tier-08-v10", attach="Camera")]
WEIGHTS = {"Gauge_Face": 2.6, "Gear": 1.3, "Spur": 1.4, "Pinion": 1.3, "Gauge": 1.3, "Plinth": 0.9, "Rods": 0.8, "Rivets": 0.6, "Screw": 0.8}
INFO = dict(tier=8, name="Clockwork pedestal", category="camera stand", camera="camera-tier-08-v10",
            notes="An urn of brass rods on a walnut plinth with claw feet; a crank, worm and wheel raise its screw; a copper pipe coils to a pressure gauge. "
                  "The camera sits on the tray's pad against the back rail, held by three thumb-screws.")
VIEWS = [("front right", (1.0, -0.8, 0.45)), ("back left", (-0.9, 0.9, 0.5)), ("side", (0.1, -1.0, 0.25)), ("above", (0.5, -0.4, 1.3))]
VIEWS_WITH = VIEWS

FEET = (60.0, 180.0, 300.0)                                  # where the claw feet stand
RODS = [(0.90, 0.64), (0.925, 0.85), (0.93, 1.05), (0.90, 1.30), (0.82, 1.55), (0.69, 1.80), (0.54, 2.05), (0.42, 2.28), (0.36, 2.50)]   # the cage's outline: radius, height
WX, WZ = 0.69, 1.00                                          # the worm's shaft (it runs along Y)
PX, PZ = 0.426, 1.377                                        # the crank's shaft
GY, GZ, GR = 0.84, 3.70, 0.34                               # the gauge: across, height, its bezel's radius
TZ = 3.22                                                    # the height of the pipe's run to the gauge


def pol(r, deg, z):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a), z)


def cage(z):
    """The cage's radius at height z."""
    for (r0, z0), (r1, z1) in zip(RODS, RODS[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return RODS[-1][0]


def teeth(cx, cy, root, tip, n, inner, phase=0.0):
    """A gear's outline and the hole's, point for point (for `ring`)."""
    out, inn, w = [], [], 2 * math.pi / n
    for k in range(n):
        for f, rr in ((0.0, root), (0.16, tip), (0.50, tip), (0.66, root)):
            a = phase + (k + f) * w
            out.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
            inn.append((cx + inner * math.cos(a), cy + inner * math.sin(a)))
    return out, inn


def spokes(fr, cx, cy, n, r0, r1, w, d0, d1, phase=0.0):
    out = []
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        q = lambda r, s: (cx + u[0] * r + v[0] * s, cy + u[1] * r + v[1] * s)                                       # noqa: E731
        out.append(prism(fr, [q(r0, -w / 2), q(r1, -w / 2), q(r1, w / 2), q(r0, w / 2)], d0, d1))
    return out


def bar(fr, a, b, wa, wb, d0, d1, over=0.0):
    """A flat link from a to b in a drawing plane, wa wide at a and wb at b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    u, v = (dx / n, dy / n), (-dy / n, dx / n)
    q = lambda p, t, s: (p[0] + u[0] * t + v[0] * s, p[1] + u[1] * t + v[1] * s)                                    # noqa: E731
    return prism(fr, [q(a, -over, -wa / 2), q(b, over, -wb / 2), q(b, over, wb / 2), q(a, -over, wa / 2)], d0, d1)


def rivet(deg, r, z, size=0.03):
    a = math.radians(deg)
    return H.stud(Frame((0.0, 0.0, z), (math.cos(a), math.sin(a), 0.0)), 0.0, 0.0, size, r)


def coil():
    """The pipe's way round the neck: from the back left, closing in, three turns up to the gauge's side."""
    pts, n, total = [], 34, 1020.0
    for i in range(n + 1):
        t = i / n
        k = min(1.0, total * t / 120.0)
        k = k * k * (3 - 2 * k)
        pts.append(pol(0.52 + (0.31 - 0.52) * k, 150.0 + total * t, 2.56 + (TZ - 2.56) * t))
    return pts


def make():
    c = H.Asset(MOD)
    add = c.add
    brass, brass_hi = c.t(BRASS, 0.22, 0.76), c.t(BRASS, 0.42, 0.92)
    cast, steel, copper = c.t(CAST, 0.30, 0.88), c.t(STEEL, 0.30, 0.85), c.t(COPPER, 0.34, 0.86)
    walnut = c.t(WALNUT, 0.30, 0.90)
    soft = H.common.soft

    # the plinth: dark walnut, a brass band riveted round it, on three cast claw feet
    add("Plinth", walnut, lathe(UP, 0, 0, [(1.34, 0.26), (1.46, 0.32), (1.46, 0.50), (1.40, 0.57), (1.30, 0.60), (0.0, 0.60)], sides=32))
    add("Band", brass, ring(UP, kit.ngon(0, 0, 1.478, 32), kit.ngon(0, 0, 1.44, 32), 0.36, 0.46))
    add("Rivets", brass_hi, *[rivet(72 + 24 * k, 1.467, 0.41, 0.032) for k in range(15) if k % 5 != 4])
    for deg in FEET:
        a = math.radians(deg)
        e = (math.cos(a), math.sin(a))
        fr = Frame((0, 0, 0), (math.sin(a), -math.cos(a), 0.0))                                                     # the foot's own plane: across is outwards, up is up
        leg = [(1.36, 0.0), (1.80, 0.0), (1.85, 0.10), (1.75, 0.25), (1.66, 0.34), (1.71, 0.46), (1.65, 0.58), (1.50, 0.64), (1.36, 0.625), (1.30, 0.50), (1.30, 0.20)]
        add("Feet", cast, chamfer(prism(fr, leg, -0.14, 0.14), width=0.045))
        add("Rivets", brass_hi, H.stud(Frame((0, 0, 0), (e[0], e[1], 0.0)), 0.0, 0.47, 0.05, 1.70, sides=8))        # a boss on the knee
        for off in (-32.0, 0.0, 32.0):                                                                              # three toes spread from the ankle
            b = a + math.radians(off)
            s = (1.60 * e[0], 1.60 * e[1], 0.20)
            t = (s[0] + 0.36 * math.cos(b), s[1] + 0.36 * math.sin(b), 0.045)
            d = [t[i] - s[i] for i in range(3)]
            n = math.sqrt(sum(v * v for v in d))
            add("Toes", cast, lathe(Frame(s, tuple(v / n for v in d)), 0, 0, [(0.0, -0.05), (0.08, 0.0), (0.10, 0.12), (0.085, 0.25), (0.045, 0.35), (0.0, 0.385)], sides=8, soft=True))

    # the foot of the column: a brass ring, the bearing, the great wheel (the screw's nut) and the screw
    add("BaseRing", cast, lathe(UP, 0, 0, [(1.02, 0.59), (1.02, 0.66), (0.96, 0.70), (0.0, 0.70)], sides=28))
    add("Bearing", cast, lathe(UP, 0, 0, [(0.34, 0.69), (0.34, 0.75), (0.26, 0.80), (0.26, 0.94)], sides=16))
    out, inn = teeth(0, 0, 0.535, 0.60, 28, 0.44)
    add("Gear", brass_hi, ring(UP, out, inn, 0.95, 1.05), *spokes(UP, 0, 0, 5, 0.18, 0.45, 0.10, 0.965, 1.035, phase=0.3))
    add("Hub", brass, lathe(UP, 0, 0, [(0.20, 0.93), (0.20, 1.07), (0.15, 1.10), (0.15, 1.17), (0.13, 1.19), (0.0, 1.19)], sides=14))
    screw, z = [(0.09, 0.90)], 1.16
    while z < 2.36:
        screw += [(0.09, z), (0.12, z + 0.04), (0.12, z + 0.065)]
        z += 0.115
    add("Screw", steel, lathe(UP, 0, 0, screw + [(0.09, 2.45)], sides=8))

    # the cage: six rods drawn in from a wide belly to the neck, two riveted hoops
    for k in range(6):
        add("Rods", brass, soft(kit.pipe([pol(r, 60.0 * k, z) for r, z in RODS], 0.04, sides=6)))
    for z in (1.42, 2.05):
        r = cage(z)
        add("Band", brass, ring(UP, kit.ngon(0, 0, r + 0.055, 24), kit.ngon(0, 0, r - 0.03, 24), z - 0.045, z + 0.045))
        add("Rivets", brass_hi, *[rivet(60.0 * k, r + 0.051, z, 0.032) for k in range(6)])

    # the train: crank, pinion, spur wheel, worm, great wheel. A skeleton bracket on the plinth carries the two shafts.
    add("Bracket", cast, prism(FA, [(0.59, 0.585), (0.81, 0.585), (0.76, 1.02), (0.62, 1.02)], 0.88, 0.93),
        prism(FA, [(0.0, 0.585), (0.20, 0.585), (0.47, 1.33), (0.36, 1.40)], 0.88, 0.93),
        bar(FA, (WX, WZ), (PX, PZ), 0.12, 0.12, 0.887, 0.923),
        H.disc(FA, WX, WZ, 0.865, 0.945, 0.125, 14), H.disc(FA, PX, PZ, 0.865, 0.945, 0.105, 14),
        box(0.60, 0.78, 0.30, 0.40, 0.69, 1.10, e=0.015))                                                           # and a block for the worm's far end
    add("Rivets", brass_hi, H.bolt(FA, 0.70, 0.67, 0.93, r=0.035), H.bolt(FA, 0.10, 0.67, 0.93, r=0.035))
    add("Shafts", steel, v1.rod((WX, 0.43, WZ), (WX, -1.05, WZ), 0.04, sides=8), v1.rod((PX, -0.87, PZ), (PX, -1.16, PZ), 0.04, sides=8))
    worm, d = [(0.06, -0.25)], -0.22
    while d < 0.20:
        worm += [(0.075, d), (0.115, d + 0.022), (0.115, d + 0.045)]
        d += 0.075
    add("Worm", steel, lathe(FA, WX, WZ, worm + [(0.075, d), (0.06, d + 0.03)], sides=10))
    out, inn = teeth(WX, WZ, 0.30, 0.36, 20, 0.235)
    add("Spur", brass_hi, ring(FA, out, inn, 0.96, 1.03), *spokes(FA, WX, WZ, 4, 0.07, 0.245, 0.075, 0.972, 1.018, phase=0.5))
    add("Hub", brass, lathe(FA, WX, WZ, [(0.10, 0.95), (0.10, 1.045), (0.07, 1.065), (0.0, 1.065)], sides=12))
    out, inn = teeth(PX, PZ, 0.115, 0.165, 9, 0.035, phase=0.2)
    add("Pinion", brass_hi, ring(FA, out, inn, 0.952, 1.042))
    hx, hz = PX + 0.40 * math.cos(math.radians(150)), PZ + 0.40 * math.sin(math.radians(150))
    add("Crank", brass, bar(FA, (PX, PZ), (hx, hz), 0.15, 0.10, 1.085, 1.125, over=0.06), H.disc(FA, PX, PZ, 1.07, 1.145, 0.08, 12),
        lathe(FA, hx, hz, [(0.065, 1.075), (0.065, 1.15), (0.05, 1.165)], sides=10))
    add("Grip", walnut, lathe(FA, hx, hz, [(0.04, 1.155), (0.07, 1.18), (0.085, 1.30), (0.07, 1.47), (0.05, 1.505), (0.0, 1.515)], sides=10))

    # the neck: a turned walnut sleeve between brass collars, the lower one riveted where the rods gather
    add("Neck", brass, lathe(UP, 0, 0, [(0.30, 2.38), (0.44, 2.43), (0.44, 2.53), (0.37, 2.58), (0.295, 2.62), (0.295, 2.66), (0.0, 2.66)], sides=20),
        lathe(UP, 0, 0, [(0.295, 3.38), (0.295, 3.42), (0.33, 3.46), (0.33, 3.56), (0.28, 3.60), (0.0, 3.60)], sides=20))
    add("Sleeve", walnut, lathe(UP, 0, 0, [(0.27, 2.63), (0.27, 3.43)], sides=20))
    add("Rivets", brass_hi, *[rivet(30.0 + 60.0 * k, 0.436, 2.48, 0.03) for k in range(6)])

    # the steam pipe: out of the plinth at the back left, up outside the cage, three turns round the neck
    fx, fy, _ = pol(1.17, 150.0, 0.0)
    add("Fittings", brass, lathe(UP, fx, fy, [(0.11, 0.59), (0.11, 0.64), (0.085, 0.67), (0.085, 0.76)], sides=12))
    turns = coil()
    a_, b_ = pol(1.17, 150.0, 0.61), pol(1.17, 150.0, 1.55)
    m_ = tuple((b_[i] + turns[0][i]) / 2 for i in range(3))
    path = list(kit.fillet([a_, b_, m_], 0.22, steps=5)) + list(kit.fillet([m_, turns[0], turns[2]], 0.10, steps=4))[1:] + turns[3:]
    add("Pipe", copper, soft(kit.pipe(path, 0.05, sides=8)))
    add("Pipe", copper, v1.tube((0.0, 0.27, TZ), (0.0, GY, TZ), 0.05, 8))
    add("Fittings", brass, lathe(FF, 0.0, TZ, [(0.075, 0.30), (0.085, 0.32), (0.085, 0.40), (0.075, 0.42)], sides=10))        # a union where the run leaves the coil

    # the gauge: a hex cross on the run, the gauge above it under glass, a red hand wheel in front, a relief whistle at the end
    add("Fittings", brass, lathe(UP, 0.0, GY, [(0.085, TZ - 0.12), (0.10, TZ - 0.10), (0.10, TZ + 0.10), (0.085, TZ + 0.12)], sides=6),
        v1.rod((0.0, GY, TZ + 0.10), (0.0, GY, GZ - GR + 0.05), 0.05, sides=8),
        lathe(FF, 0.0, TZ, [(0.06, GY + 0.07), (0.06, GY + 0.17), (0.085, GY + 0.19), (0.085, GY + 0.24), (0.05, GY + 0.27), (0.05, GY + 0.31), (0.07, GY + 0.34), (0.045, GY + 0.34),
                           (0.04, GY + 0.30)], sides=10))
    add("Gauge", brass_hi, lathe(FX, GY, GZ, [(0.20, -0.07), (0.25, -0.05), (0.25, 0.045), (GR, 0.06), (GR, 0.095), (GR - 0.02, 0.115), (GR - 0.05, 0.115), (GR - 0.06, 0.07)], sides=24))
    add("Gauge_Face", kit.flat(FACE, 0.75), H.disc(FX, GY, GZ, 0.06, 0.082, GR - 0.07, 24))
    add("Gauge_Glass", kit.flat(GLASSC, 0.6), lathe(FX, GY, GZ, [(GR - 0.047, 0.098), (GR - 0.047, 0.112), (GR - 0.10, 0.135), (0.0, 0.15)], sides=20, soft=True))
    add("Shafts", steel, v1.rod((0.08, GY, TZ), (0.225, GY, TZ), 0.03, sides=8))
    add("Valve", c.t(RED, 0.35, 0.90), ring(FX, kit.ngon(GY, TZ, 0.118, 12), kit.ngon(GY, TZ, 0.078, 12), 0.17, 0.205),
        prism(FX, rect(GY, TZ, 0.18, 0.032), 0.181, 0.193), prism(FX, rect(GY, TZ, 0.032, 0.18), 0.158, 0.217), H.disc(FX, GY, TZ, 0.145, 0.232, 0.042, 10))

    # the top: a brass bell, and on it the cradle sized for the camera
    add("Bell", brass, lathe(UP, 0, 0, [(0.25, 3.57), (0.31, 3.62), (0.31, 3.68), (0.29, 3.74), (0.33, 3.90), (0.45, 4.04), (0.60, 4.10), (0.62, 4.12), (0.62, ATT - 0.05),
                                        (0.0, ATT - 0.05)], sides=24))
    add("Tray", brass, chamfer(prism(UP, kit.rrect(AX - 0.235, 0.055, 0.65, 1.77, 0.06, 3), ATT - 0.06, ATT), width=0.015))
    x0 = AX - 0.552                                                                                                 # the rail's back face
    add("Rails", brass, box(x0, AX - 0.478, -0.815, 0.925, ATT - 0.01, ATT + 0.09, e=0.012),                         # behind the camera
        box(x0 + 0.02, AX + 0.085, -0.822, -0.737, ATT - 0.022, ATT + 0.075, e=0.012),                               # the key end, round to the front corner
        box(x0 + 0.02, AX + 0.01, 0.846, 0.932, ATT - 0.034, ATT + 0.075, e=0.012),                                  # the grip end
        box(AX - 0.042, AX + 0.01, 0.60, 0.86, ATT - 0.046, ATT + 0.065, e=0.012))                                   # a toe in front of the grip
    for y in (-0.42, 0.52):                                                                                         # thumb-screws through the rail
        add("Thumbs", brass_hi, H.ribbed(FK, -y, ATT + 0.045, 0.075, 8, -x0 + 0.018, -x0 + 0.088, depth=0.014, inner=0.045),
            lathe(FK, -y, ATT + 0.045, [(0.05, -x0 + 0.07), (0.05, -x0 + 0.10), (0.03, -x0 + 0.115), (0.0, -x0 + 0.115)], sides=10))
        add("Shafts", steel, v1.rod((x0 + 0.06, y, ATT + 0.045), (x0 - 0.08, y, ATT + 0.045), 0.032, sides=8))
    tx = AX - 0.27
    add("Thumbs", brass_hi, H.ribbed(FF, -tx, ATT + 0.04, 0.07, 8, 0.95, 1.015, depth=0.014, inner=0.042),
        lathe(FF, -tx, ATT + 0.04, [(0.047, 0.997), (0.047, 1.027), (0.03, 1.04), (0.0, 1.04)], sides=10))
    add("Shafts", steel, v1.rod((tx, 0.87, ATT + 0.04), (tx, 1.01, ATT + 0.04), 0.03, sides=8))
    return c.done()


def polished(p, mask, lo=0.72, hi=0.40):
    """Polished metal is told by what it mirrors: bright where it looks up, a darker flank."""
    if mask.any():
        k = np.clip(0.5 + 0.5 * p.N[..., 2][mask], 0, 1)
        p.colour[mask] = np.clip(p.colour[mask] * (lo + hi * k)[:, None], 0, 1)


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    wood = H.part(p, "Plinth", "Grip", "Sleeve")
    H.wood(p, H.part(p, "Plinth"), axis=0, seed=3, lines=3.2, strength=0.55)
    H.wood(p, H.part(p, "Grip"), axis=1, seed=8, lines=5.0, strength=0.4)
    H.wood(p, H.part(p, "Sleeve"), axis=2, seed=12, lines=4.0, strength=0.5)
    brass = H.part(p, "Band", "Rivets", "Gear", "Hub", "Rods", "Spur", "Pinion", "Crank", "Neck", "Fittings", "Gauge", "Bell", "Tray", "Rails", "Thumbs")
    cast = H.part(p, "Feet", "Toes", "Bearing", "Bracket", "BaseRing")
    copper, steel = H.part(p, "Pipe"), H.part(p, "Screw", "Worm", "Shafts")
    p.vary(brass, 0.05, 0.35, seed=4, warm=0.06)
    p.vary(cast, 0.08, 0.22, seed=6, warm=0.08)
    p.vary(copper, 0.10, 0.18, seed=9, warm=0.10)
    polished(p, brass | copper, 0.72, 0.32)
    polished(p, steel, 0.70, 0.45)
    jp.turned(p, H.part(p, "Gear") & p.facing((0, 0, 1), 0.8), UP, 0.0, 0.0, 0.10)
    jp.turned(p, H.part(p, "Spur") & p.facing((0, -1, 0), 0.8), FA, WX, WZ, 0.10)
    jp.brushed(p, H.part(p, "Rails"), axis=1, amount=0.08)
    jp.turned(p, H.part(p, "Bell", "BaseRing") & p.facing((0, 0, 1), 0.8), UP, 0.0, 0.0, 0.08)
    pad = H.part(p, "Tray") & p.facing((0, 0, 1), 0.9) & (x > AX - 0.46) & (x < AX + 0.065) & (y > -0.72) & (y < 0.83)   # the leather the camera stands on
    p.colour[pad] = np.array((0.085, 0.13, 0.105))
    p.vary(pad, 0.10, 0.12, seed=11)
    hole = H.part(p, "Fittings") & p.facing((0, 1, 0), 0.9) & (y > GY + 0.28) & (np.hypot(x, z - TZ) < 0.047)          # the whistle's mouth
    p.colour[hole] = np.array((0.05, 0.035, 0.03))
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.75, light=0.22, edge=0.10)
    jp.patina(p, copper, amount=0.30)
    p.edges(0.016, 0.34, mask=brass | cast, colour=(1.0, 0.93, 0.70))
    p.edges(0.016, 0.40, mask=copper, colour=(1.0, 0.86, 0.68))
    p.edges(0.014, 0.30, mask=steel)
    key, low = (0.35, -0.40, 0.85), (0.55, -0.83, 0.10)
    jp.gloss(p, brass, key, power=9.0, amount=0.40)
    jp.gloss(p, brass, low, power=10.0, amount=0.22, colour=(1.0, 0.90, 0.62))                                        # upright rods and sleeves catch it from the side
    jp.gloss(p, cast, key, power=6.0, amount=0.22, colour=(1.0, 0.88, 0.60))
    jp.gloss(p, copper, key, power=8.0, amount=0.42, colour=(1.0, 0.80, 0.58))
    jp.gloss(p, copper, low, power=10.0, amount=0.35, colour=(1.0, 0.80, 0.58))
    jp.gloss(p, steel, key, power=10.0, amount=0.25, colour=(1.0, 1.0, 1.0))
    jp.gloss(p, wood, key, power=6.0, amount=0.10, colour=(1.0, 0.85, 0.6))                                           # varnished
    jp.gloss(p, H.part(p, "Valve"), key, power=8.0, amount=0.30, colour=(1.0, 0.9, 0.85))

    face = H.part(p, "Gauge_Face")                                                                                  # the dial is a picture, laid after the shading (the glass would shade it)
    if face.any():
        p.colour[face] = p.base[face]
        p.decal(face & p.facing((1, 0, 0), 0.5), FX, GY, GZ, (GR - 0.07) * 2, (GR - 0.07) * 2, c.art("gauge"))
        rim = face & (np.hypot(y - GY, z - GZ) > GR - 0.10)
        p.tint(rim, (0.45, 0.34, 0.22), 0.35)                                                                       # the bezel's shadow on its edge
    glass = H.part(p, "Gauge_Glass")
    if glass.any():                                                                                                 # a faint veil, and the window caught in it
        s = (y[glass] - GY) * 0.8 + (z[glass] - GZ) * 0.6
        g = np.broadcast_to(np.array((0.50, 0.58, 0.62)), (int(glass.sum()), 3)).copy()
        k = np.exp(-((s - 0.10) / 0.035) ** 2) * 0.85 + np.exp(-((s - 0.02) / 0.012) ** 2) * 0.5
        p.colour[glass] = 1.0 - (1.0 - g) * (1.0 - k[:, None] * np.array((0.95, 0.98, 1.0)))
