"""Chair tier 5 (C77): the streamer's chair, to go with the streamer desk (walnut, a lighting truss,
pink and teal light).

The chair every stream has in shot. What matters, in order:

1. The silhouette: a tall bucket seat whose shoulders are two hard wings with a slot cut through
   each, a head pillow and a lumbar pillow strapped on.
2. The two colours of the stream, one a side: pink on the sitter's left (-X), teal on the right.
   They are in the side panels of the bolsters, the welts round the quilted panels, the stitching,
   the lining of the wings' slots, and a line of light down each edge of the back (NeonA pink,
   NeonB teal) that reads on camera in a dark room.
3. The upholstery: black hide moulded in one piece (bolsters, valley), with a diamond-quilted
   centre panel in the back and in the seat. The quilting is real: a lattice folded along its
   seams, and stitched in the side's colour.
4. Seen from behind (how a player sees it at the desk): the gloss shell, the light lines, the
   slots, a padded panel with our mark, the pillows' straps and buckles.
Then the hardware: padded arms on adjustable posts, a polished five-star base in the gunmetal
of the desk's truss, castors with hubs in the side's colour.

The sitter looks to +Y; the origin is on the floor under the middle of the seat.
"""
import math
import sys

import numpy as np
from mathutils import Vector

import props_v1 as H
from props_v1 import FK, FX, UP, Frame, box, chamfer, jp, js, kit, lathe, prism, rect, ring, soft

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-05-v1", "CHAIR05", 5.6
LEATHER, PINKL, TEALL, PLASTIC, PINKG, TEALG = (H.X[i] for i in range(6))
NEON = {"A": (255, 60, 170), "B": (50, 235, 220)}                  # the desk's pink and teal
PINK_HIDE, TEAL_HIDE = np.array([0.78, 0.10, 0.46]), np.array([0.04, 0.62, 0.60])
PINK_LIT, TEAL_LIT = np.array([1.0, 0.30, 0.72]), np.array([0.25, 0.95, 0.88])
WEIGHTS = {"Insert": 1.5, "SeatInsert": 1.4, "Pillow": 1.4, "Lumbar": 1.3, "RearPanel": 1.25, "BackPad": 1.2, "SeatPad": 1.15, "Welt*": 1.2,
           "Shell": 0.9, "Wing*": 1.0, "Pan": 0.3, "Mech": 0.4, "Leg": 0.7, "Castor": 0.6, "Wheel": 0.6, "Shroud": 0.6, "Neon*": 0.3}
ATTACH = {"Seat": dict(at=(0.0, 0.05, 2.07), yaw=0.0, note="the sitter's hips, on the quilted panel; looks to +Y")}
INFO = dict(tier=5, name="Streamer's bucket seat", category="chair", desk="desk-tier-05-v3",
            notes="Black hide, diamond-quilted panels, pink (-X) and teal (+X) side panels and welts, winged shoulders with slots. "
                  "CHAIR05_NeonGlowA (pink) and _NeonGlowB (teal) are the light lines down the back's edges: Material Neon.")
WITH = [dict(slug="desk-tier-05-v3", at=(0.0, 2.39, 0.0))]            # the seat front 0.4 under the scooped edge; the arms stop 0.15 short of it
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from behind, the teal side", (0.75, -1.0, 0.7))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)),
         ("front", (0.0, 1.0, 0.3)), ("back", (0.0, -1.0, 0.35)), ("above", (0.25, 0.6, 1.3))]

LEAN = math.radians(13)                                            # the back leans this far
BK = Frame((0, -0.95, 1.86), (0, math.cos(LEAN), math.sin(LEAN)), up=(0, -math.sin(LEAN), math.cos(LEAN)))   # p(-x, along the back, forwards)
BB = Frame(BK.o, -BK.n, up=BK.u)                                   # the same plane from behind: p(x, along, backwards)
sm = soft.smoothstep


# --------------------------------------------------------------------------- the back's outline
BODY = [(0.84, 0.00, 0.10), (0.90, 0.40, 0.5), (0.87, 1.00, 0.6), (0.92, 1.70, 0.5), (0.93, 2.40, 0.3), (0.86, 2.80, 0.2),
        (0.74, 3.04, 0.15), (0.73, 3.36, 0.26), (0.58, 3.68, 0.20)]          # (half width, along the back, corner radius)


def body_outline():
    return soft.ccw(soft.corners([(x, y, r) for x, y, r in BODY] + [(-x, y, r) for x, y, r in reversed(BODY)], 4))


def half(s):
    """The shell's half width at a height along the back."""
    return float(np.interp(s, [q[1] for q in BODY], [q[0] for q in BODY]))


def span(poly, s):
    """Half the width of a symmetric outline at height s."""
    xs = [x0 + (x1 - x0) * (s - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]) if (y0 - s) * (y1 - s) <= 0 and y1 != y0]
    return max(abs(x) for x in xs)


def chaikin(pts, times=2):
    """Corners cut twice over: a smooth line through a few points, its ends kept."""
    for _ in range(times):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        pts = out + [pts[-1]]
    return pts


# a shoulder wing's outer edge (half width, along the back): out from the shell, round, and back in
WING_S0 = 1.45
WING = chaikin([(half(WING_S0), WING_S0), (half(1.58) + 0.03, 1.58), (1.20, 1.84), (1.42, 2.20), (1.42, 2.60), (1.21, 2.90), (0.84, 3.05)])
SLOT = (1.12, 2.40)                                                 # the middle of the slot cut through a wing


def edge(s):
    """The back's silhouette: the shell's edge, then the wing's."""
    return half(s) if s <= WING_S0 else float(np.interp(s, [q[1] for q in WING], [q[0] for q in WING]))


# --------------------------------------------------------------------------- the back's moulding
PAD = soft.ccw(soft.offset(body_outline(), 0.03))                  # the upholstery sits just inside the shell's rim
S_LO, S_HI = min(y for _, y in PAD) + 0.004, max(y for _, y in PAD) - 0.004
VALLEY = 0.10                                                      # the floor between the bolsters, in front of the back's plane
CI = 0.46                                                          # the bolsters' inner edge


def hw(s):
    return span(PAD, s)


def ci(s):
    return min(CI, hw(s) - 0.20)


def crest(s):
    """How far forward the bolsters stand: lower at the foot, full along the back, lower round the head."""
    return 0.50 - 0.16 * (1 - float(sm(0.03, 0.50, s))) - 0.20 * float(sm(2.55, 3.05, s))


def back_rows(n=14, kc=3, kb=4):
    rows = []
    for s in soft.clustered(S_LO, S_HI, n, 0.5):
        h, c, top = hw(s), ci(s), crest(s) * soft.roll(float(s), S_LO, S_HI, 0.24)
        right = [(c * k / kc, VALLEY) for k in range(kc)]
        for x in soft.clustered(c, h, kb, 0.6):
            right.append((float(x), VALLEY + max(top - VALLEY, 0.02) * float(soft.bump((x - c) / (h - c)))))
        rows.append((float(s), [(-x, d) for x, d in reversed(right[1:])] + right))
    return rows


S_T = np.linspace(S_LO, S_HI, 240)
HW_T, CI_T = np.array([hw(s) for s in S_T]), np.array([ci(s) for s in S_T])
PANEL_T = 0.68                                                     # the side panel starts this far across a bolster

# the quilted panels: (x0, x1, s0, s1) and the lattice's pitch (a diamond is two pitches corner to corner)
PITCH = 0.17
QB = (-0.51, 0.51, 0.14, 0.14 + 15 * PITCH)                        # in the back's plane
QS = (-0.68, 0.68, -0.88, -0.88 + 10 * PITCH)                      # on the seat (x, y)


def quilt(fr, box_, base, low, high, under):
    """A diamond-quilted panel in frame fr: a lattice PITCH apart whose points are alternately a seam
    crossing (low) and a diamond's middle (high), each square folded along the seam through it, so
    the seams are true valleys running corner to corner. `base(x, s)` is the floor it lies on; it is
    closed behind at `under` below that."""
    x0, x1, s0, s1 = box_
    nx, ns = round((x1 - x0) / PITCH), round((s1 - s0) / PITCH)
    pts, faces = [], []

    def add(x, s, d):
        pts.append(tuple(fr.p(x, s, d)))
        return len(pts) - 1

    xs, ss = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)], [s0 + (s1 - s0) * j / ns for j in range(ns + 1)]
    F = [[add(x, s, base(x, s) + (high if (i + j) % 2 else low) * (0.5 if min(i, nx - i, j, ns - j) == 0 else 1.0))
          for i, x in enumerate(xs)] for j, s in enumerate(ss)]
    B = [[add(x, s, base(x, s) - under) for x in xs] for s in ss]
    for j in range(ns):
        for i in range(nx):
            a, b, c_, d = F[j][i], F[j][i + 1], F[j + 1][i + 1], F[j + 1][i]
            faces += [[a, b, c_], [a, c_, d]] if (i + j) % 2 == 0 else [[a, b, d], [b, c_, d]]
            faces.append([B[j][i], B[j + 1][i], B[j + 1][i + 1], B[j][i + 1]])
    per = [(0, i) for i in range(nx)] + [(j, nx) for j in range(ns)] + [(ns, i) for i in range(nx, 0, -1)] + [(j, 0) for j in range(ns, 0, -1)]
    k = len(per)
    for q in range(k):
        (j0, i0), (j1, i1) = per[q], per[(q + 1) % k]
        faces.append([F[j0][i0], F[j1][i1], B[j1][i1], B[j0][i0]])
    s = js.Surface.from_data(pts, faces)
    s.face_outwards()
    for f in s.bm.faces:
        f.smooth = True
    return s


# --------------------------------------------------------------------------- the seat's moulding
SEAT_O = soft.ccw(kit.rrect(0, 0.06, 2.30, 2.06, 0.36, 4))
SEAT_CI = 0.62


def seat_valley(y):
    return 1.99 - 0.09 * float(sm(0.80, 1.06, y))


def seat_crest(y):
    return float(np.interp(y, [-0.95, -0.30, 0.55, 1.05], [2.34, 2.27, 2.22, 2.03]))


def seat_rows(n=10, kc=3, kb=4):
    lo, hi = min(q[1] for q in SEAT_O) + 0.004, max(q[1] for q in SEAT_O) - 0.004
    rows = []
    for y in soft.clustered(lo, hi, n, 0.5):
        h, v, top = span(SEAT_O, y), seat_valley(y), seat_crest(y)
        c = min(SEAT_CI, h - 0.12)
        right = [(c * k / kc, v) for k in range(kc)]
        for x in soft.clustered(c, h, kb, 0.6):
            right.append((float(x), v + (top - v) * float(soft.bump((x - c) / (h - c), crest=0.42, edge=0.45))))
        rows.append((float(y), [(-x, d) for x, d in reversed(right[1:])] + right))
    return rows


Y_T = np.linspace(min(q[1] for q in SEAT_O) + 0.004, max(q[1] for q in SEAT_O) - 0.004, 120)
SHW_T = np.array([span(SEAT_O, y) for y in Y_T])


# --------------------------------------------------------------------------- the chair
def welt(c, name, paint, bvh, guesses):
    w, line = soft.piping(soft.lay(bvh, guesses), 0.027, 0.021, 0.007, sides=6)
    c.add(name, paint, w.piece())
    c.sewn[name] = line


def make():
    c = H.Asset(MOD)
    c.sewn = {}
    add = c.add
    hide_, hide_d = c.t(LEATHER, 0.34, 0.88), c.t(LEATHER, 0.22, 0.72)
    gloss, gloss_d = c.t(PLASTIC, 0.35, 0.90), c.t(PLASTIC, 0.15, 0.62)
    alu, steel, rubber = c.t(H.GUNMETAL, 0.40, 0.95), c.t(H.STEEL, 0.40, 0.90), kit.flat(H.RUBBER, 0.55)
    pink, teal = c.t(PINKL, 0.45, 0.95), c.t(TEALL, 0.45, 0.95)

    # ---- the back: a gloss shell behind, one moulding in front, a quilted panel in its valley
    outline = body_outline()
    shell = soft.cushion(BK, outline, -0.30, 0.04, back=0.16, front=0.04, bulge=0.0, n=30)
    c.soft("Shell", gloss, shell)
    back = soft.moulded(BK, back_rows(), -0.02, wall=(0.5,))
    c.soft("BackPad", hide_, back)
    insert = quilt(BK, QB, lambda x, s: VALLEY, 0.018, 0.095, 0.07)
    c.soft("Insert", hide_, insert)
    on_back = soft.tree(back, insert)
    for sg, name, paint in ((1, "WeltA", pink), (-1, "WeltB", teal)):          # +x of the back's plane is the sitter's left: pink
        xw, top, r = CI + 0.045, QB[3] - 0.015, 0.10
        path = [(xw, float(s)) for s in np.linspace(0.20, top - r, 13)]
        path += [(xw - r + r * math.cos(a), top - r + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 5)[1:]]
        path += [(float(x), top) for x in np.linspace(xw - r - 0.08, 0.0, 4)]
        welt(c, name, paint, on_back, [(BK.p(sg * x, s, 0.8), BK.n) for x, s in path])

    # the shoulder wings: hard shell, a slot cut through each
    n = 30
    plate = [(0.78, WING_S0 - 0.04)] + WING + [(0.78, 3.07)]
    slot = [(SLOT[0] + x * math.cos(0.20) - y * math.sin(0.20), SLOT[1] + x * math.sin(0.20) + y * math.cos(0.20)) for x, y in kit.rrect(0, 0, 0.19, 0.56, 0.09, 4)]
    for sg, name in ((1, "WingA"), (-1, "WingB")):
        o = [(sg * x, s) for x, s in H.by_angle(plate, n, centre=SLOT)]
        i = [(sg * x, s) for x, s in H.by_angle(slot, n, centre=SLOT)]
        add(name, gloss, chamfer(ring(BK, o, i, -0.27, 0.10), width=0.035))
        # the slot's lining is light: a ring set into it, a little back from both faces
        cx = sg * SLOT[0]
        add(f"Neon{name[-1]}_Slot", kit.flat(PINKG if sg > 0 else TEALG, 0.85),
            ring(BK, kit.scaled(i, 1.10, about=(cx, SLOT[1])), kit.scaled(i, 0.86, about=(cx, SLOT[1])), -0.245, 0.075))

    # the light lines: down the shell's edge and round the wing, set into the edge
    ss = list(np.linspace(0.30, WING_S0, 10)) + [q[1] for q in WING if WING_S0 < q[1] < 2.97]
    line2 = np.array([(edge(float(s)), float(s)) for s in ss])
    tan = np.gradient(line2, axis=0)
    tan /= np.linalg.norm(tan, axis=1)[:, None]
    for sg, name, cell in ((1, "NeonA_Line", PINKG), (-1, "NeonB_Line", TEALG)):
        on = [(BK.p(sg * x, s, -0.075), BK.r * (sg * ts) + BK.u * (-tx)) for (x, s), (tx, ts) in zip(line2, tan)]
        tube, _ = soft.piping(on, 0.042, 0.04, 0.012, sides=6, smooth_=1)
        add(name, kit.flat(cell, 0.85), tube.piece())

    # a padded panel behind, with our mark
    rear = [(0.60, 0.36, 0.16), (0.66, 2.20, 0.4), (0.50, 3.26, 0.20)]
    panel = soft.cushion(BB, soft.ccw(soft.corners(rear + [(-x, y, r) for x, y, r in reversed(rear)], 3)), 0.26, 0.365, back=0.02, front=0.07, bulge=0.02, n=18)
    c.soft("RearPanel", hide_, panel)
    c.picture("colour", "RearPanel", BB, 0.0, 2.02, 0.84, 0.84, "mark_rear", cos=0.6)

    # the pillows, each on its strap with a buckle behind
    pillow = soft.cushion(BK, kit.rrect(0, 3.14, 0.94, 0.56, 0.22, 3), 0.15, 0.52, back=0.08, front=0.14, bulge=0.06, n=16, convex=True)
    c.soft("Pillow", hide_, pillow)
    c.picture("colour", "Pillow", BK, 0.0, 3.14, 0.34, 0.34, "mark_front", cos=0.6)
    lumbar = soft.cushion(BK, kit.rrect(0, 0.74, 1.18, 0.62, 0.26, 3), 0.16, 0.60, back=0.10, front=0.18, bulge=0.07, n=16, convex=True)
    c.soft("Lumbar", hide_, lumbar)
    c.picture("colour", "Lumbar", BK, 0.0, 0.76, 0.36, 0.36, "mark_front", cos=0.6)
    for s_c, hx, front, inner, wide in ((3.14, half(3.14), 0.335, 0.22, 0.06), (0.74, half(0.74), 0.545, 0.40, 0.075)):
        fs = Frame(BK.p(0, s_c, 0), BK.u, up=BK.n)                              # across the back: p(x, forwards, along)
        o = kit.rrect(0, (front - 0.42) / 2, 2 * (hx + 0.04), front + 0.42, 0.10, 3)
        i = kit.rrect(0, (inner - 0.22) / 2, 2 * (hx - 0.11), inner + 0.22, 0.06, 3)
        add("Strap", hide_d, ring(fs, o, i, -wide, wide))
        add("Buckle", c.t(H.GUNMETAL, 0.35, 0.85), chamfer(prism(BB, rect(0, s_c, 0.24, 2 * wide + 0.06), 0.405, 0.452), width=0.015))
        add("Buckle", gloss_d, prism(BB, rect(0, s_c, 0.13, 2 * wide - 0.03), 0.41, 0.464))

    # ---- the seat: one moulding with bolsters and a waterfall front, a quilted panel sewn in
    add("Pan", gloss_d, chamfer(prism(UP, kit.rrect(0, 0.05, 1.90, 1.84, 0.20, 2), 1.47, 1.60), width=0.04))
    seat = soft.moulded(UP, seat_rows(), 1.56, wall=(0.5,))
    c.soft("SeatPad", hide_, seat)
    sins = quilt(UP, QS, lambda x, y: seat_valley(y), 0.015, 0.085, 0.16)
    c.soft("SeatInsert", hide_, sins)
    on_seat = soft.tree(seat, sins)
    for sg, name, paint in ((-1, "WeltSeatA", pink), (1, "WeltSeatB", teal)):
        xw, yf, r = SEAT_CI + 0.065, QS[3] + 0.012, 0.10
        path = [(xw, float(y)) for y in np.linspace(-0.84, yf - r, 9)]
        path += [(xw - r + r * math.cos(a), yf - r + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 5)[1:]]
        path += [(float(x), yf) for x in np.linspace(xw - r - 0.08, 0.0, 4)]
        welt(c, name, paint, on_seat, [((sg * x, y, 2.6), (0, 0, 1)) for x, y in path])

    # ---- where the back turns on the seat: a gloss cap each side, with a ring in the side's colour
    for fr, name in ((FX, "CapB"), (FK, "CapA")):
        cy = -0.90 if fr is FX else 0.90
        add("Hinge", gloss, lathe(fr, cy, 1.99, [(0.31, 0.80), (0.31, 1.13), (0.27, 1.18), (0.0, 1.18)], sides=20))
        add(name, gloss_d, lathe(fr, cy, 1.99, [(0.17, 1.16), (0.17, 1.215), (0.13, 1.235), (0.0, 1.235)], sides=16))
    lever = soft.corners([(-0.72, 1.74, 0.0), (-0.50, 1.80, 0.04), (-0.34, 1.90, 0.03), (-0.30, 2.02, 0.03), (-0.50, 1.93, 0.04), (-0.76, 1.84, 0.0)], 2)
    add("Lever", steel, chamfer(prism(FX, soft.ccw(lever), 1.16, 1.225), width=0.02))

    # ---- under the seat
    add("Mech", gloss_d, chamfer(box(-0.50, 0.50, -0.55, 0.50, 1.30, 1.485, e=0.0), width=0.04))
    add("Knob", gloss, lathe(H.FF, 0.0, 1.39, [(0.10, 0.48), (0.12, 0.52), (0.12, 0.62), (0.09, 0.66), (0.0, 0.66)], sides=12))

    # ---- arms: a bracket, a sleeve, the post with its button, a padded top that turns and slides
    for sx in (1, -1):
        X = sx * 1.40
        add("ArmBracket", gloss_d, chamfer(box(min(sx * 0.46, X), max(sx * 0.46, X), -0.32, 0.20, 1.33, 1.49, e=0.0), width=0.035))
        add("Sleeve", gloss, chamfer(kit.loft(UP, [(kit.rrect(X, -0.06, 0.28, 0.50, 0.08, 2), 1.34), (kit.rrect(X, -0.06, 0.25, 0.46, 0.07, 2), 1.55), (kit.rrect(X, -0.06, 0.22, 0.42, 0.065, 2), 2.36)]), width=0.03))
        add("Post", steel, chamfer(box(X - 0.085, X + 0.085, -0.22, 0.10, 2.30, 2.66, e=0.0), width=0.025))
        add("Button", pink if sx < 0 else teal, chamfer(box(min(X + sx * 0.10, X + sx * 0.155), max(X + sx * 0.10, X + sx * 0.155), -0.14, 0.02, 2.06, 2.24, e=0.0), width=0.015))
        add("PadBase", gloss_d, chamfer(box(X - 0.18, X + 0.18, -0.60, 0.47, 2.62, 2.685, e=0.0), width=0.02))
        c.soft("ArmPad", hide_, soft.cushion(UP, kit.rrect(X, -0.06, 0.46, 1.20, 0.19, 3), 2.67, 2.80, back=0.02, front=0.06, bulge=0.012, n=14))

    # ---- the column and the polished base
    add("Collar", gloss_d, lathe(UP, 0, 0, [(0.17, 1.22), (0.20, 1.26), (0.20, 1.32), (0.0, 1.32)], sides=16))
    add("Piston", steel, lathe(UP, 0, 0, [(0.095, 1.00), (0.095, 1.24), (0.0, 1.24)], sides=14))
    add("Shroud", gloss, lathe(UP, 0, 0, [(0.205, 0.56), (0.205, 0.74), (0.19, 0.77), (0.17, 0.77), (0.17, 0.92), (0.155, 0.95), (0.135, 0.95), (0.135, 1.06), (0.0, 1.06)], sides=16))
    add("Hub", alu, lathe(UP, 0, 0, [(0.34, 0.31), (0.39, 0.36), (0.39, 0.52), (0.30, 0.60), (0.0, 0.60)], sides=20))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        fr = Frame((0, 0, 0), d, up=(0, 0, 1))
        leg = kit.loft(fr, [(H.cutrect(0, 0.46, 0.40, 0.25, 0.07), 0.30), (H.cutrect(0, 0.42, 0.34, 0.20, 0.06), 0.95), (H.cutrect(0, 0.40, 0.30, 0.18, 0.055), 1.32)])
        add("Leg", alu, leg)
        tip = d * 1.36
        add("Leg", alu, lathe(UP, tip.x, tip.y, [(0.14, 0.29), (0.16, 0.34), (0.16, 0.46), (0.12, 0.51), (0.0, 0.51)], sides=12))
        o = d * 1.44
        ax = Frame((o.x, o.y, 0.0), Vector((-d.y, d.x, 0)), up=(0, 0, 1))
        hood = soft.corners([(-0.17, 0.14, 0.0), (-0.17, 0.20, 0.09), (0.0, 0.30, 0.10), (0.17, 0.20, 0.09), (0.17, 0.14, 0.0)], 2)
        add("Castor", gloss_d, chamfer(prism(ax, soft.ccw(hood), -0.075, 0.075), width=0.02))
        add("Castor", steel, lathe(UP, tip.x + d.x * 0.02, tip.y + d.y * 0.02, [(0.04, 0.27), (0.04, 0.31), (0.0, 0.31)], sides=6))
        for s in (1, -1):
            add("Wheel", rubber, lathe(ax, 0.0, 0.15, [(0.0, s * 0.065), (0.14, s * 0.065), (0.15, s * 0.09), (0.15, s * 0.155), (0.11, s * 0.178), (0.0, s * 0.178)], sides=10))
            add("WheelHub", pink if d.x < -0.1 else teal if d.x > 0.1 else steel, lathe(ax, 0.0, 0.15, [(0.07, s * 0.17), (0.07, s * 0.188), (0.0, s * 0.188)], sides=8))
    return c.done()


# --------------------------------------------------------------------------- painting
def quilting(p, mask, x, s, box_, sideways):
    """The quilting, painted on the lattice the panel was folded on: a dark seam with a row of
    stitches in the side's colour along it, and each diamond a little lighter towards its middle."""
    if not mask.any():
        return
    u, w = (x[mask] - box_[0]) / PITCH, (s[mask] - box_[2]) / PITCH
    k = PITCH / math.sqrt(2)                                       # one unit across a seam, in studs
    d1 = np.abs(np.mod(u + w + 1, 2) - 1)                          # 0 on the seams of one family, 1 midway between two
    d2 = np.abs(np.mod(u - w + 1, 2) - 1)
    col = p.colour[mask]
    col = col * (1 - 0.55 * np.exp(-(np.minimum(d1, d2) * k / 0.022) ** 2))[:, None]
    col = col * (0.84 + 0.40 * np.clip(d1 * d2, 0, 1) ** 0.8)[:, None]
    thread = np.where((sideways[mask] < 0)[:, None], PINK_LIT * 0.85, TEAL_LIT * 0.85)
    for d, along in ((d1, (u - w) * k), (d2, (u + w) * k)):
        near = np.exp(-((d * k) / 0.0085) ** 2)
        dash = (np.mod(along / 0.060, 1.0) < 0.60).astype(float)
        a = (0.78 * near * dash)[:, None]
        col = col * (1 - a) + thread * a
    p.colour[mask] = np.clip(col, 0, 1)


def side_panel(p, mask, across, along, lo, hi, sideways, facing):
    """A stripe of the side's colour along a bolster's crown, sewn in: from a seam (`across` 0, with
    a row of stitches on the black beside it) outwards to where the bolster rolls over to its side
    (`facing`, how squarely the surface looks out of the upholstery, falls below 0.3)."""
    run = mask & (along > lo) & (along < hi)
    across = across - 0.22 * (1 - soft.smoothstep(lo, lo + 0.45, along)) - 0.22 * soft.smoothstep(hi - 0.45, hi, along)      # the stripe runs out to a point at both ends
    m = run & (across > 0) & (facing > 0.30)
    if m.any():
        p.colour[m] = np.where((sideways[m] < 0)[:, None], PINK_HIDE, TEAL_HIDE)
    roll_ = run & (across > 0)
    if roll_.any():                                                # the outer seam, where the stripe meets the black of the side
        p.colour[roll_] *= (1 - 0.5 * np.exp(-((facing[roll_] - 0.30) / 0.045) ** 2))[:, None]
    near = run & (np.abs(across) < 0.09)
    if near.any():
        a, s = across[near], along[near]
        col = p.colour[near] * (1 - 0.55 * np.exp(-(a / 0.011) ** 2))[:, None]
        dash = (np.mod(s / 0.062, 1.0) < 0.58).astype(float)
        k = (0.8 * np.exp(-((a + 0.032) / 0.0085) ** 2) * dash)[:, None]             # the thread shows on the black side
        thread = np.where((sideways[near] < 0)[:, None], PINK_LIT * 0.85, TEAL_LIT * 0.85)
        p.colour[near] = np.clip(col * (1 - k) + thread * k, 0, 1)


def paint(p, c):
    part = lambda *n: H.part(p, *n)                                           # noqa: E731
    X = p.P[..., 0]                                                           # < 0: the pink side
    hide_all = part("BackPad", "SeatPad", "Insert", "SeatInsert", "Pillow", "Lumbar", "RearPanel", "ArmPad", "Strap", "Welt*")
    hard = part("Shell", "Wing*", "Hinge", "Cap*", "Mech", "Knob", "ArmBracket", "Sleeve", "PadBase", "Collar", "Shroud", "Castor", "Pan", "Button")
    metal = part("Leg", "Hub", "Piston", "Post", "Lever", "Buckle")
    bx, bs, bd = p.plane(BK)

    # ---- what each surface is made of
    back, seat = part("BackPad"), part("SeatPad")
    if back.any():
        h, ci_ = np.interp(bs, S_T, HW_T), np.interp(bs, S_T, CI_T)
        side_panel(p, back, np.abs(bx) - (ci_ + PANEL_T * (h - ci_)), bs, 0.22, 2.78, X, p.N @ np.array(BK.n))
    if seat.any():
        h = np.interp(p.P[..., 1], Y_T, SHW_T)
        ci_ = np.minimum(SEAT_CI, h - 0.12)
        side_panel(p, seat, np.abs(X) - (ci_ + PANEL_T * (h - ci_)), p.P[..., 1], -0.86, 0.90, X, p.N[..., 2])
    quilting(p, part("Insert"), bx, bs, QB, X)
    quilting(p, part("SeatInsert"), X, p.P[..., 1], QS, X)
    soft.hide(p, hide_all, seed=4)
    for name, line in c.sewn.items():                                         # a row of stitches on the black beside every welt
        soft.stitches(p, back | seat, line, 0.052, pitch=0.062, duty=0.58, width=0.0085,
                      colour=tuple(PINK_LIT * 0.92) if name.endswith("A") else tuple(TEAL_LIT * 0.92), amount=0.8)
    p.vary(hard, 0.03, 0.5, seed=5)
    jp.brushed(p, part("Piston", "Post"), axis=2, amount=0.10)
    jp.ribs(p, part("Shroud") & (np.abs(p.N[..., 2]) < 0.4), axis=2, pitch=0.045, colour=(0.50, 0.52, 0.62), amount=0.45, lo=0.58, hi=0.74)
    jp.seam(p, part("Shell"), bd, -0.05, width=0.010, depth=0.35)             # the shell is two mouldings
    cap = part("Cap*")                                                        # a ring in the side's colour on each hinge cap
    if cap.any():
        r = np.hypot(p.P[..., 1] + 0.90, p.P[..., 2] - 1.99)
        m = cap & (r > 0.085) & (r < 0.135) & (np.abs(p.N[..., 0]) > 0.7)
        p.colour[m] = np.where((X[m] < 0)[:, None], PINK_HIDE * 1.1, TEAL_HIDE * 1.2).clip(0, 1)
    H.jobs(p, c, "colour")

    # ---- light and shadow: soft things get shadow and a sheen, never a caught outline
    p.occlude(0.78, mask=p.mask)
    p.light(amount=0.25, mask=p.mask)
    p.edges(0.016, 0.12, mask=hard & ~part("Shell"))
    p.edges(0.020, 0.22, mask=metal)
    key = (-0.35, 0.55, 0.75)
    jp.gloss(p, hide_all, key, power=6.0, amount=0.14, colour=(0.80, 0.86, 1.0))
    jp.gloss(p, hide_all, (-0.30, 0.50, 0.81), power=36.0, amount=0.22, colour=(0.92, 0.94, 1.0))
    jp.gloss(p, part("Shell", "Wing*", "Hinge"), (0.35, -0.60, 0.72), power=12.0, amount=0.26, colour=(0.80, 0.86, 1.0))    # the shell shines from behind
    jp.gloss(p, hard, key, power=10.0, amount=0.12, colour=(0.85, 0.90, 1.0))
    jp.gloss(p, metal, key, power=5.0, amount=0.30, colour=(1.0, 1.0, 1.0))
    jp.gloss(p, part("Leg", "Hub"), (0.0, 0.0, 1.0), power=8.0, amount=0.22, colour=(0.90, 0.94, 1.0))        # the base is polished: its top faces shine

    # ---- what is lit: the light lines, the lining of the wings' slots, and their light on what is near
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    onto = ~lit & part("Shell", "Wing*", "BackPad", "RearPanel", "Strap", "Pillow", "Hinge", "SeatPad", "ArmPad")
    p.spill(part("NeonA*"), tuple(PINK_LIT), radius=0.42, amount=0.55, onto=onto, points=500)
    p.spill(part("NeonB*"), tuple(TEAL_LIT), radius=0.42, amount=0.55, onto=onto, points=500)
