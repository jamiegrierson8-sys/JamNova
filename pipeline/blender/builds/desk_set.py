"""JamNova desk set: ten assets built as one family (textured on request, one shared atlas).

    gaming-desk, gaming-chair, gaming-pc (the tower, gaming_pc.py), monitor, keyboard, mouse,
    headset, wall-shelf, desk-lamp, speaker

Run in the live Blender (started with `bin/jamnova blender`):

    import sys, importlib
    sys.path.insert(0, "<JamNova>/pipeline/blender/builds")
    import desk_set; importlib.reload(desk_set)
    desk_set.build_all()          # every asset at the origin in its own collection, then laid out
    desk_set.lineup()             # the same assets again, each on its own, in a row in front of the scene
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
def mirror(poly):
    """The outline mirrored in x, still counter-clockwise."""
    return [(-x, y) for x, y in reversed(poly)]


def corners(points, segs=3):
    """An outline from (x, y, radius) corners: `round_poly` with a radius for each corner, so a long
    flowing curve and a tight end can share one outline. A radius of 0 keeps the corner."""
    out, n = [], len(points)
    for i in range(n):
        p, r = Vector(points[i][:2]), points[i][2]
        d1 = (Vector(points[i - 1][:2]) - p).normalized()
        d2 = (Vector(points[(i + 1) % n][:2]) - p).normalized()
        theta = d1.angle(d2)
        if r <= 0 or theta > math.pi - 1e-3:
            out.append((p.x, p.y))
            continue
        turn = (math.pi - theta) * (1.0 if d2.x * d1.y - d2.y * d1.x >= 0 else -1.0)
        c = p + (d1 + d2).normalized() * (r / math.sin(theta / 2))
        start = p + d1 * (r / math.tan(theta / 2))
        a0 = math.atan2(start.y - c.y, start.x - c.x)
        steps = max(1, round(segs * abs(turn) / (math.pi / 2)))
        out.extend((c.x + r * math.cos(a0 + turn * k / steps), c.y + r * math.sin(a0 + turn * k / steps)) for k in range(steps + 1))
    return out


def wedge(fr, outline, d0, low, high):
    """A prism whose front face tilts: it passes through the (height, depth) pairs `low` and `high`."""
    (y0, da), (y1, db) = low, high
    k = (db - da) / (y1 - y0)
    bm = prism(fr, outline, d0, max(da, db) + abs(k) * 4.0)
    return kit.trim(bm, Frame(fr.p(0, y0, da), fr.n - fr.u * k, up=fr.u), 0.0)


def above(fr, d):
    """Edge test: both ends lie in front of depth d of frame fr."""
    return lambda e: all((v.co - fr.o).dot(fr.n) > d for v in e.verts)


def chair():
    """About 3.3 x 3.0 x 5.3. A racing seat after the user's reference (chair-rgb-grey-white): one flowing
    winged back with the head built in, deep side bolsters with a light strip along their inner edge,
    white chevrons and stripes, a head slot, a bucket seat, arched armrests, a five-star base.
    Upholstery rims are rolled over in three steps, so they shade as one curve; the hard parts (base,
    posts, hinge) keep the set's single chamfer."""
    a = Asset("gaming-chair", "Chair")
    add = a.add
    roll = kit.bevel
    both = (lambda q: q, mirror)

    # ---- star base: one sloping leg and one caster with a pale hub, five places
    leg = Piece.of(chamfer(loft(R, [(rrect(0, 0.56, 0.52, 0.36, 0.07, segs=1), 0.10), (rrect(0, 0.37, 0.38, 0.24, 0.06, segs=1), 1.46)]),
                           width=0.06), CAPS)
    wheel = Piece.of(lathe(F, 1.28, 0.20, [(0.13, -0.17), (0.20, -0.12), (0.20, 0.12), (0.13, 0.17)]), RUBBER)
    hubcap = [Piece.of(stud(fr, x, 0.20, 0.10, 0.165), WHITE) for fr, x in ((F, 1.28), (B, -1.28))]
    for k in range(5):
        m = turned(90 + 72 * k)
        add("Shell", None, leg.placed(m))
        add("Rubber", None, wheel.placed(m))
        add("Trim", None, *[cap.placed(m) for cap in hubcap])
    add("Shell", CAPS, lathe(UP, 0, 0, [(0.34, 0.30), (0.46, 0.40), (0.46, 0.70), (0.34, 0.80), (0.34, 0.86)]))
    add("Metal", ALU, lathe(UP, 0, 0, [(0.22, 0.80), (0.22, 1.26), (0.34, 1.38), (0.34, 1.50)]))
    add("Shell", CAPS, collar(UP, 0, 0, 0.22, 1.02, 0.18, 0.06))

    # ---- seat: pan, a cushion with a rolled rim, a bolster down each side that rises towards the back,
    #      a light strip inside each bolster and a white outline on the centre
    add("Shell", CAPS, chamfer(prism(UP, rrect(0, 0.05, 1.6, 1.6, 0.12, segs=1), 1.42, 1.64), width=0.07))
    plan = round_poly([(-1.14, -1.22), (1.14, -1.22), (1.06, 0.98), (-1.06, 0.98)], 0.26, segs=4)
    c0 = (0, -0.12)
    add("Shell", CAPS, chamfer(loft(UP, [(scaled(plan, 0.80, about=c0), 1.50), (scaled(plan, 0.96, about=c0), 1.66),
                                         (scaled(plan, 0.96, about=c0), 1.73)]), width=0.04, where=at(UP, 1.50)))
    cushion = prism(UP, plan, 1.70, 2.08)
    roll(cushion, 0.16, 3, at(UP, 2.08))
    roll(cushion, 0.04, 3, at(UP, 1.70))
    add("Fabric", FABRIC, cushion)
    side = corners([(0.68, -1.25, 0.16), (1.18, -1.25, 0.20), (1.10, 0.72, 0.13), (0.68, 0.72, 0.13)], 4)
    for flip in both:
        bolster = wedge(UP, flip(side), 1.66, (-1.20, 2.14), (0.70, 2.42))
        roll(bolster, 0.12, 3, above(UP, 1.9))
        roll(bolster, 0.04, 3, at(UP, 1.66))
        add("Fabric", FABRIC, bolster)
    lit = corners([(0.54, -0.55, 0.06), (0.71, -0.55, 0.06), (0.71, 0.62, 0.0), (0.54, 0.62, 0.0)], 2)
    seat_glow = along((0, 1, 0), 0.62, -0.55, 0.52, 1.0, facing=(0, 0, 1))
    for flip in both:
        add("Glow", None, Piece.of(chamfer(prism(UP, flip(lit), 1.95, 2.15), width=0.03, where=at(UP, 2.15)), seat_glow))
    add("Trim", WHITE, chamfer(ring(UP, rrect(0, -0.30, 0.78, 1.24, 0.12), rrect(0, -0.30, 0.50, 0.96, 0.05), 2.05, 2.12),
                                width=0.02, where=at(UP, 2.12)))

    # ---- backrest, leaning back: p(x, height along the back, depth forwards)
    lean = math.radians(11)
    up, out = (0, math.sin(lean), math.cos(lean)), (0, -math.cos(lean), math.sin(lean))
    BK = Frame((0, 0.80, 2.02), out, up=up)
    BB = Frame((0, 0.80, 2.02), tuple(-v for v in out), up=up)      # the same plane seen from behind
    half = [(0.74, 0.00), (0.98, 0.26), (1.00, 0.80), (0.90, 1.30), (0.98, 1.72), (1.24, 2.10), (1.26, 2.46), (1.02, 2.80),
            (0.74, 2.96), (0.72, 3.16), (0.56, 3.32)]                # hip, waist, shoulder wing, neck, head
    shape = corners([(x, y, 0.20) for x, y in half] + [(-x, y, 0.20) for x, y in reversed(half)], 5)
    mid = (0, 1.66)
    shell = prism(BK, shape, -0.30, 0.06)
    roll(shell, 0.14, 3, at(BK, -0.30))
    roll(shell, 0.04, 3, at(BK, 0.06))
    add("Shell", CAPS, shell)
    bed = prism(BK, scaled(shape, 0.95, about=mid), 0.04, 0.30)       # the centre panel and the head, one surface
    roll(bed, 0.10, 3, at(BK, 0.30))
    add("Fabric", FABRIC, bed)

    # side bolsters from hip to shoulder, standing further forward at the shoulder
    inner = [(0.78, 2.80), (0.75, 2.50), (0.72, 2.08), (0.62, 1.64), (0.58, 1.20), (0.60, 0.60), (0.68, 0.06)]   # top to bottom
    outer = scaled(half[:8], 0.985, about=mid)                       # hip to shoulder, just inside the shell's rim
    wing = corners([(*outer[0], 0.0)] + [(x, y, 0.19) for x, y in outer[1:-1]] + [(*outer[-1], 0.12), (*inner[0], 0.12)]
                   + [(x, y, 0.15) for x, y in inner[1:-1]] + [(*inner[-1], 0.0)], 4)
    for flip in both:
        bolster = wedge(BK, flip(wing), 0.03, (0.30, 0.47), (2.40, 0.58))
        roll(bolster, 0.10, 3, above(BK, 0.2))
        add("Fabric", FABRIC, bolster)

    def edge(y):                                                    # where the bolster's inner edge is at height y
        pts = inner[::-1]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if y0 <= y <= y1:
                return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        return pts[-1][0] if y > pts[-1][1] else pts[0][0]

    # a light strip in the valley along each bolster, cyan at the shoulder running to violet at the seat
    hs = (0.06, 0.60, 1.20, 1.64, 2.08, 2.50, 2.70)
    strip = corners([(edge(hs[0]) - 0.14, hs[0], 0.0)] + [(edge(y) + 0.03, y, 0.0) for y in hs]
                    + [(edge(hs[-1]) - 0.14, hs[-1], 0.05)] + [(edge(y) - 0.14, y, 0.15) for y in reversed(hs[1:-1])], 3)
    back_glow = along(BK.u, BK.p(0, hs[-1]).dot(BK.u), BK.p(0, hs[0]).dot(BK.u), 0.0, 0.52, facing=BK.n)
    for flip in both:
        add("Glow", None, Piece.of(chamfer(prism(BK, flip(strip), 0.20, 0.385), width=0.03, where=at(BK, 0.385)), back_glow))

    # white on the centre panel: two bands across the upper back, a stripe each side of the lumbar
    def vee(y, t, w, flat=0.14, rise=0.14):                         # a band that is lower in the middle
        return [(-w, y + rise), (-flat, y), (flat, y), (w, y + rise), (w, y + rise + t), (flat, y + t), (-flat, y + t), (-w, y + rise + t)]

    for y, w in ((1.84, 0.44), (2.10, 0.47)):
        add("Trim", WHITE, plate(BK, vee(y, 0.16, w), 0.27, 0.345, 0.02))
    stripe = [(0.13, 0.34), (0.33, 0.34), (0.40, 1.85), (0.19, 1.73)]
    for flip in both:
        add("Trim", WHITE, plate(BK, flip(stripe), 0.27, 0.345, 0.02))

    # head: a slot in a moulded surround, and a plain mark where the reference has a brand logo
    bezel = corners([(-0.30, 2.50, 0.05), (0.30, 2.50, 0.05), (0.44, 2.66, 0.05), (0.40, 2.82, 0.05), (-0.40, 2.82, 0.05),
                     (-0.44, 2.66, 0.05)], 2)
    hole = [(-0.20, 2.57), (0.20, 2.57), (0.31, 2.67), (0.29, 2.75), (-0.29, 2.75), (-0.31, 2.67)]
    add("Shell", None, slotted(BK, bezel, 0.26, 0.40, [hole], 0.035, cell=CAPS, depth=0.07))
    add("Trim", WHITE, plate(BK, vee(2.875, 0.13, 0.24, flat=0.08, rise=0.08), 0.27, 0.345, 0.02))

    # ---- the back of the shell, which is what the gameplay camera sees: a slate spine with a grab
    #      slot and a light bar down it (as on Desk V2)
    add("Frame", None, slotted(BB, rrect(0, 1.70, 0.84, 2.50, 0.20), 0.24, 0.38, [rrect(0, 2.62, 0.50, 0.19, 0.08, segs=1)], 0.045, depth=0.05))
    add("Glow", None, light_bar(BB, 0, 1.42, 0.15, 1.60, 0.34, 0.435, vertical=True))

    # ---- each side: a hinge cover with a recline boss, and an armrest (bracket, leaning post, arched pad)
    for fr, s in ((R, 1), (L, -1)):
        add("Shell", CAPS, chamfer(prism(fr, rrect(s * 0.84, 2.06, 0.58, 1.02, 0.20), 1.04, 1.25), width=0.06, where=at(fr, 1.25)))
        add("Metal", STEEL, lathe(fr, s * 0.84, 1.98, [(0.20, 1.21), (0.20, 1.33), (0.15, 1.38), (0.0, 1.38)]))
        add("Shell", CAPS, chamfer(prism(UP, rrect(s * 1.22, 0.26, 0.60, 0.40, 0.06, segs=1), 1.50, 1.72), width=0.05))
        post = [(0.10, 1.56, 0.06), (0.42, 1.56, 0.06), (0.36, 2.10, 0.25), (0.02, 2.70, 0.0), (-0.34, 2.70, 0.0), (-0.08, 2.06, 0.25)]
        add("Shell", CAPS, chamfer(prism(fr, corners([(s * y, z, r) for y, z, r in post], 3), 1.26, 1.54), width=0.06))
        pad = [(-1.02, 2.58, 0.10), (-0.45, 2.67, 0.6), (0.44, 2.67, 0.10), (0.44, 2.89, 0.10), (-0.45, 2.91, 0.6), (-1.02, 2.80, 0.10)]
        rest = prism(fr, corners([(s * y, z, r) for y, z, r in pad], 3), 1.15, 1.63)
        roll(rest, 0.09, 3, lambda e, fr=fr: at(fr, 1.15)(e) or at(fr, 1.63)(e))
        add("Rubber", RUBBER, rest)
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
    """2.6 x 0.95 x 0.42. A wedge case with a light belt, a slate top frame, and 67 flat-topped,
    hard-edged keycaps in a staggered 65 % layout with sculpted rows."""
    a = Asset("keyboard", "Keyboard")
    add = a.add
    U = 0.15                                                       # one key unit
    W, D = 16 * U + 0.20, 5 * U + 0.20
    tilt = math.radians(5)
    hf = 0.15                                                      # height of the case at its front edge
    hb = hf + D * math.tan(tilt)
    K = Frame((0, 0, (hf + hb) / 2), (0, -math.sin(tilt), math.cos(tilt)), up=(0, math.cos(tilt), math.sin(tilt)))   # the tilted top

    # ---- case: a wedge with a cut lower edge, belted by the set's light bar
    body = cutrect(0, 0, W, D, 0.06)
    case = kit.trim(loft(UP, [(cutrect(0, 0, W - 0.10, D - 0.10, 0.04), 0.0), (body, 0.05), (body, hb + 0.1)]), K, 0.0)
    add("Case", CAPS, chamfer(case, width=0.028, where=lambda e: all(v.co.z > 0.06 for v in e.verts)))
    add("Glow", None, belt(cutrect(0, 0, W + 0.06, D + 0.06, 0.085), cutrect(0, 0, W - 0.2, D - 0.2, 0.02), 0.055, 0.105, phase=0.6))
    add("Metal", STEEL, plate(B, rrect(0, 0.165, 0.34, 0.11, 0.03, segs=1), D / 2 - 0.02, D / 2 + 0.035, 0.018))   # cable port

    # ---- top frame around a dark deck
    add("Frame", FRAMES, chamfer(ring(K, cutrect(0, 0, W - 0.03, D - 0.03, 0.05), cutrect(0, 0, 16 * U + 0.03, 5 * U + 0.03, 0.02),
                                      -0.02, 0.05), width=0.022, where=at(K, 0.05)))
    add("Deck", DARK, prism(K, rect(0, 0, 16 * U + 0.08, 5 * U + 0.08), -0.02, 0.014))

    # ---- keys: flat tops, a defined rim facet, a slightly tapered skirt, every edge hard
    def cap(x, y, w, h):
        bw, bd = w * U - 0.018, U - 0.018
        sections = [(cutrect(x, y, bw, bd, 0.014), 0.004), (cutrect(x, y, bw, bd, 0.014), 0.04),
                    (cutrect(x, y, bw - 0.02, bd - 0.02, 0.014), h - 0.012), (cutrect(x, y, bw - 0.042, bd - 0.042, 0.012), h)]
        return Piece.of(kit.crease(loft(K, sections), lambda e: True))

    rows = [                                                       # front row first; widths in units
        ([1.25, 1.25, 1.25, 6.25, 1, 1, 1, 1, 1, 1], 0.128),
        ([2.25] + [1] * 10 + [1.75, 1, 1], 0.112),
        ([1.75] + [1] * 11 + [2.25, 1], 0.106),
        ([1.5] + [1] * 12 + [1.5, 1], 0.114),
        ([1] * 13 + [2, 0], 0.130),                                # 0: the knob's place
    ]
    for r, (widths, h) in enumerate(rows):
        x, y = -8 * U, (r - 2) * U
        for i, w in enumerate(widths):
            cx = x + w * U / 2
            x += (w or 1) * U
            if not w:
                add("Metal", ALU, lathe(K, cx + U / 2, y, [(0.066, 0.0), (0.066, 0.035), (0.054, 0.045), (0.054, 0.135), (0.044, 0.15), (0.0, 0.15)]))
                continue
            if (r, i) in ((4, 0), (2, 12)):                        # escape and enter
                name, cell = "Keys_Glow", MAGENTA
            elif w == 6.25 or (r > 0 and 1 <= i <= (10, 10, 11, 12, 12)[r]):   # space and the alpha block
                name, cell = "Keys_Light", KEY_LIGHT
            else:
                name, cell = "Keys_Accent", ACCENT                 # modifiers, arrows, the right-hand column
            add(name, cell, cap(cx, y, w, h))
    return a


# --------------------------------------------------------------------------- mouse
def spline(keys, d):
    """Catmull-Rom through rows of (d, a, b, ...): the values at d."""
    i = next((k for k in range(len(keys) - 1) if keys[k + 1][0] >= d), len(keys) - 2)
    p0, p1, p2, p3 = keys[max(i - 1, 0)], keys[i], keys[i + 1], keys[min(i + 2, len(keys) - 1)]
    span = p2[0] - p1[0]
    t = min(1.0, max(0.0, (d - p1[0]) / span))
    out = []
    for j in range(1, len(p1)):
        m1 = (p2[j] - p0[j]) / (p2[0] - p0[0]) * span
        m2 = (p3[j] - p1[j]) / (p3[0] - p1[0]) * span
        out.append((2 * t ** 3 - 3 * t * t + 1) * p1[j] + (t ** 3 - 2 * t * t + t) * m1 + (3 * t * t - 2 * t ** 3) * p2[j] + (t ** 3 - t * t) * m2)
    return out


def lines(bm, n, idx):
    """Mark the lengthwise edges of a loft that run through the given section points hard."""
    bm.verts.ensure_lookup_table()
    for k in range(len(bm.verts) // n - 1):
        for i in idx:
            edge = bm.edges.get((bm.verts[k * n + i], bm.verts[(k + 1) * n + i]))
            if edge:
                edge.smooth = False
    return bm


def mouse():
    """0.66 x 1.0 x 0.42, buttons towards +Y. A dark chassis with a thumb ledge, a palm cover and two
    button plates that overhang it along a hard shoulder line, a lit seam, a wheel in the channel."""
    a = Asset("mouse", "Mouse")
    add = a.add
    z0, drop, lip, g = 0.05, 0.025, 0.022, 0.05
    keys = ((-0.50, 0.36, 0.17, 0.10), (-0.44, 0.50, 0.26, 0.15), (-0.30, 0.61, 0.34, 0.20), (-0.12, 0.62, 0.37, 0.215),
            (0.10, 0.545, 0.335, 0.20), (0.30, 0.565, 0.27, 0.17), (0.43, 0.54, 0.21, 0.14), (0.50, 0.49, 0.17, 0.115))   # d, width, height, shoulder
    T = (1.0, 0.74, 0.45, 0.0, -0.45, -0.74, -1.0)
    rise = ((0.0, 1.0), (0.45, 0.95), (0.74, 0.55), (1.0, 0.0))     # a nearly flat top, then a slope down to the shoulder line
    M = B                                                          # p(x towards the thumb side (-X), z, depth towards +Y)

    def crown(d, t, lower=0.0):
        w, h, hs = spline(keys, d)
        f = next(f0 + (f1 - f0) * (abs(t) - t0) / (t1 - t0) for (t0, f0), (t1, f1) in zip(rise, rise[1:]) if abs(t) <= t1 + 1e-9)
        return (0.43 * w * t, z0 + hs + (h - hs) * f - (lower if abs(t) < 1 else 0.0))

    def chassis(d):
        w, h, hs = spline(keys, d)
        ledge = 0.075 * max(0.0, 1 - ((d - 0.04) / 0.30) ** 2)       # the thumb rest
        return ([(0.45 * w, z0), (0.50 * w + ledge, z0 + 0.38 * hs), (0.475 * w, z0 + 0.72 * hs)] + [crown(d, t, drop) for t in T]
                + [(-0.475 * w, z0 + 0.72 * hs), (-0.50 * w, z0 + 0.38 * hs), (-0.45 * w, z0)])

    def cover(d, sink=0.0, tuck=0.0):
        w, h, hs = spline(keys, d)
        xs, zs = 0.43 * w + lip - tuck, z0 + hs
        top = [(x, z - sink) for x, z in (crown(d, t) for t in T[1:-1])]
        return [(xs, zs - lip - sink), (xs, zs + 0.004 - sink)] + top + [(-xs, zs + 0.004 - sink), (-xs, zs - lip - sink)]

    def button(d, side):
        w, h, hs = spline(keys, d)
        xs, zs = 0.43 * w + lip, z0 + hs
        tg = g / (0.43 * w)
        pts = [(xs, zs - lip), (xs, zs + 0.004), crown(d, 0.74), crown(d, 0.45), crown(d, tg), (g, zs - lip)]
        return pts if side > 0 else mirror(pts)

    ds = (-0.50, -0.47, -0.40, -0.30, -0.18, -0.05, 0.08, 0.20, 0.32, 0.42, 0.48, 0.50)
    add("Body", CAPS, lines(loft(M, [(chassis(d), d) for d in ds], soft=True), 13, (1, 3, 9, 11)))
    add("Cover", FRAMES, lines(loft(M, [(cover(d), d) for d in (-0.485, -0.46, -0.40, -0.30, -0.20, -0.10, -0.02)], soft=True), 9, (1, 3, 5, 7)))
    for side in (1, -1):
        add("Buttons", FRAMES, lines(loft(M, [(button(d, side), d) for d in (0.02, 0.10, 0.20, 0.30, 0.38, 0.45, 0.495, 0.512)], soft=True),
                                     6, (1, 3) if side > 0 else (2, 4)))
    add("Glow", along((1, 0, 0), -0.30, 0.30, 0.1, 0.9), loft(M, [(cover(d, sink=0.004, tuck=0.008), d) for d in (-0.035, 0.035)], soft=True))

    # ---- in the channel: a wheel and a mode button; on the thumb side: two side buttons
    wz = z0 + spline(keys, 0.26)[1] - drop - 0.012
    add("Metal", ALU, lathe(R, 0.26, wz, [(0.05, -0.04), (0.086, -0.027), (0.086, 0.027), (0.05, 0.04)]))
    add("Accent", ACCENT, chamfer(prism(UP, rect(0, 0.085, 0.07, 0.11), 0.30, z0 + spline(keys, 0.085)[1] + 0.012), width=0.015))
    for cx in (0.085, -0.105):
        add("Accent", ACCENT, chamfer(prism(L, rrect(cx, 0.205, 0.17, 0.066, 0.02, segs=1), 0.24, 0.318), width=0.016, where=at(L, 0.318)))

    # ---- underneath: a glide plate and the set's light belt as an underglow
    plan = [(0.45 * spline(keys, d)[0], d) for d in ds] + [(-0.45 * spline(keys, d)[0], d) for d in reversed(ds)]
    add("Body", RUBBER, prism(UP, scaled(plan, 0.95), 0.0, z0 + 0.02))
    add("Glow", None, belt(scaled(plan, 1.08), scaled(plan, 0.80), 0.028, 0.072, phase=0.3, width=0.014))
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
    wide = rrect(0, 0, 0.95, 0.90, 0.13, segs=1)
    cabinet = loft(UP, [(rrect(0, 0, 0.87, 0.82, 0.11, segs=1), 0.085), (wide, 0.16), (wide, 1.43), (rrect(0, 0, 0.87, 0.82, 0.11, segs=1), 1.52)])
    add("Shell", CAPS, chamfer(cabinet, width=0.05, where=lambda e: at(UP, 0.085)(e) or at(UP, 1.52)(e)))
    add("Glow", None, belt(rrect(0, 0, 1.015, 0.965, 0.15, segs=1), rrect(0, 0, 0.80, 0.75, 0.08, segs=1), 0.205, 0.275, phase=0.15))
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
    drop_lineup(slug)
    report = make().build(scale)
    place(slug, *LAYOUT[slug])
    if "JamNova_lineup" in bpy.data.collections:
        lineup()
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


# --------------------------------------------------------------------------- the asset lineup
LINEUP = ("gaming-desk", "gaming-chair", "gaming-pc", "monitor", "wall-shelf", "speaker", "desk-lamp", "headset", "keyboard", "mouse")
LINEUP_AT = (0.0, -14.0)                      # centre of the row: it runs along X, in front of the desk scene
LINEUP_GAP = 1.5                              # clear floor between neighbours


def drop_lineup(slug=None):
    """Remove the row's copies (all of them, or one asset's: they would keep its old meshes alive through a rebuild)."""
    col = bpy.data.collections.get("JamNova_lineup")
    for ob in list(col.objects) if col else ():
        if slug is None or ob.get("jn_slug") == slug:
            bpy.data.objects.remove(ob, do_unlink=True)


def lineup():
    """A second composition beside the desk scene: every asset on its own, in one row on the floor, front
    towards -Y, the desk first. View only: the same meshes again in `JamNova_lineup`, never exported.
    The desk scene is not touched; hide either collection in the outliner to look at the other alone."""
    col = bpy.data.collections.get("JamNova_lineup")
    if col is None:
        col = bpy.data.collections.new("JamNova_lineup")
        bpy.context.scene.collection.children.link(col)
    drop_lineup()
    row, x = [], 0.0
    for slug in LINEUP:
        if f"JamNova_{slug}" not in bpy.data.collections:
            continue
        pts = [common._home(ob) @ Vector(c) for ob in objects(slug) for c in ob.bound_box]
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        row.append((slug, x - lo[0], -(lo[1] + hi[1]) / 2, -lo[2]))
        x += hi[0] - lo[0] + LINEUP_GAP
    shift = LINEUP_AT[0] - (x - LINEUP_GAP) / 2
    for slug, dx, dy, dz in row:
        m = Matrix.Translation((dx + shift, dy + LINEUP_AT[1], dz))
        for ob in objects(slug):
            twin = bpy.data.objects.new(ob.name + "_Row", ob.data)
            twin["jn_slug"] = slug
            twin.matrix_world = m @ common._home(ob)
            col.objects.link(twin)
    bpy.context.view_layer.update()
    return [slug for slug, *_ in row]


def build_all():
    totals = {slug: build(slug) for slug in MAKERS}
    layout()
    lineup()
    return totals


def export_all():
    return [export_raw(slug) for slug in MAKERS]
