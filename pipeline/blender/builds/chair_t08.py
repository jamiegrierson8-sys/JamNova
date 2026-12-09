"""Chair tier 8 (C77): the buttoned leather wing chair that goes with the luxury desk.

The desk is an executive's partner desk: figured walnut, burr panels, green leather inside a line
of brass. Its chair is the other half of that room: a deep-buttoned wing chair in OXBLOOD hide
(the red that sits opposite the desk's green, as in every club that ever had both), on the desk's
own walnut and brass.

What matters, in order: the silhouette (a high camel back between two flared wings, fat rolled
arms); the diamond buttoning with its brass buttons, which is what a player remembers; the brass
nail heads running along every edge of the leather; then the walnut: scroll facings on the arms,
a moulded seat rail, a turned swivel column on four cabriole feet with brass ball castors.

The seat is a T cushion: its ears wrap in front of the arms, so the seat slides under the desk
while the arms stop short of its edge.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import FF, UP, Frame, chamfer, jp, kit, lathe, prism, soft

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-08-v1", "CHAIR08", 5.6
OX, BURL, WELT = H.X[0], H.X[1], H.X[2]

# the seat
Y0, Y1, YEAR = -1.30, 1.47, 0.96                                # the cushion: back edge, front edge, where its ears begin
SX, EX = 1.40, 2.00                                             # half-widths: between the arms, across the ears
DECK, CUSH = 1.54, 2.08                                         # the top of the deck; the top of the cushion's edge
# the arms: a wall and a roll, seen from the front
AX0, AX1, AZ0 = 1.36, 2.02, 1.28                                # inner wall, outer wall, foot
RC, RR = (1.70, 2.40), 0.44                                     # the roll: centre (x, z), radius (its top is at 2.84)
AY0, AY1 = -1.80, 0.86                                          # an arm from back to front
# the back: a leaning plane; s runs up it from its foot
LEAN = math.radians(9.0)
BK = Frame((0.0, -1.30, 1.50), (0.0, math.cos(LEAN), math.sin(LEAN)), up=(0.0, -math.sin(LEAN), math.cos(LEAN)))
BW, BT = 1.92, 0.52                                             # the back's half-width and thickness
PX, PY, S0 = 0.64, 0.44, 0.92                                   # the buttoning: a diamond's width, half its height, the first row
RB = Frame(tuple(BK.p(0.0, 0.0, -BT)), tuple(-BK.n), up=tuple(BK.u))       # the back's rear face, seen from behind
FRONT = dict(fr=BK, px=PX, py=PY, s0=S0, xmax=1.60, smin=-0.10, smax=3.34, rise=0.175, step=4)
REAR = dict(fr=RB, px=0.80, py=0.56, s0=0.66, xmax=1.22, smin=0.10, smax=3.26, rise=0.125, step=4)      # larger, calmer diamonds behind
# the wings
FLARE = math.radians(7.0)
WING_T = 0.48
# the swivel
HUB = (0.0, -0.18)
FOOT_R = 2.22

WEIGHTS = {"Tuft": 1.35, "TuftRear": 1.1, "Cushion": 1.15, "Back": 0.95, "Wing": 1.0, "Arm": 1.0, "Face": 1.3, "Boss": 1.3, "Plinth": 0.8, "Under": 0.3, "Legs": 0.7, "Column": 0.6,
           "Deck": 0.6, "Gold_Buttons": 0.6, "Gold_Feet": 0.7, "Piping": 0.7}
ATTACH = {"Seat": dict(at=(0.0, 0.10, 2.14), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=8, name="Buttoned wing chair", category="chair", desk="desk-tier-08-v3",
            notes="Oxblood buttoned leather, brass nails and buttons, walnut scroll arms and a swivel on four cabriole feet with ball castors.")
WITH = [dict(slug="desk-tier-08-v3", at=(0.0, 3.52, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front left", (-0.75, 1.0, 0.45)), ("back right", (0.8, -1.0, 0.5)), ("side", (1.0, 0.05, 0.25)), ("front", (0.0, 1.0, 0.3)), ("back", (0.0, -1.0, 0.35)), ("above", (0.25, 0.6, 1.3))]


# --------------------------------------------------------------------------- outlines
def arm_outline(sx):
    """An arm from the front, in world (x, z): a wall, rolled over outwards at the top."""
    pts = [(AX0, AZ0), (AX1, AZ0), (AX1, 2.06)]
    for k in range(13):
        a = math.radians(-46 + 272 * k / 12)
        pts.append((RC[0] + RR * math.cos(a), RC[1] + RR * math.sin(a)))
    pts.append((AX0, 2.06))
    return [(sx * x, z) for x, z in pts]


def seat_outline(grow=0.0):
    """The T cushion in plan."""
    g = grow
    return soft.corners([(-SX - g, Y0 - g, 0.16), (SX + g, Y0 - g, 0.16), (SX + g, YEAR - g, 0.05), (EX + g, YEAR - g, 0.12), (EX + g, Y1 + g, 0.30),
                         (-EX - g, Y1 + g, 0.30), (-EX - g, YEAR - g, 0.12), (-SX - g, YEAR - g, 0.05)], segs=3)


def back_top(x):
    """The camel back: how high the back stands (s) at x."""
    return 3.42 + 0.56 * max(0.0, 1.0 - (x / BW) ** 2) ** 0.9


def back_outline(inset=0.0, foot=-0.45):
    n = 16
    top = [(BW - inset - 2 * (BW - inset) * i / n) for i in range(n + 1)]
    return [(-(BW - inset), foot), (BW - inset, foot), (BW - inset, 3.10)] + [(x, back_top(x * BW / (BW - inset)) - inset) for x in top] + [(-(BW - inset), 3.10)]


def wing_rear(z):
    """Where a wing's rear edge lies at height z, along the wing: just proud of the back's rear face,
    so a wing wraps the back's side as the side panel of a real chair does."""
    return -(z - 1.50) * math.tan(LEAN) - BT / math.cos(LEAN) - 0.04


def wing_outline():
    """A wing from the side, in (along it forwards, z)."""
    front = [(1.00, 2.45), (1.13, 2.85), (1.20, 3.30), (1.14, 3.78), (0.95, 4.22), (0.62, 4.60), (0.16, 4.86), (-0.30, 4.98)]
    return [(wing_rear(2.45), 2.45)] + front + [(wing_rear(5.0), 5.0), (wing_rear(3.7), 3.7)]


def wing_frame(sx):
    c, s = math.cos(FLARE), math.sin(FLARE)
    return Frame((sx * 1.50, -1.30, 0.0), (sx * c, -s, 0.0))


def lattice(t, x, s):
    """Where a point of a buttoned panel `t` lies among its diamonds: (a, b), whole numbers on the pleats."""
    return x / t["px"] + (s - t["s0"]) / (2 * t["py"]), x / t["px"] - (s - t["s0"]) / (2 * t["py"])


def buttons(t):
    out = []
    for k in range(12):
        for m in range(-6, 7):
            x, s = m * t["px"] / 2, t["s0"] + k * t["py"]
            if (m - k) % 2 == 0 and abs(x) < t["xmax"] - 0.28 and s < t["smax"] - 0.22:
                out.append((x, s))
    return out


def tuft_depth(t, a, b):
    """How far the buttoned hide stands off its face at lattice point (a, b)."""
    x, s = t["px"] * (a + b) / 2, t["s0"] + t["py"] * (a - b)
    sa, sb = abs(math.sin(math.pi * a)), abs(math.sin(math.pi * b))
    full = 0.012 + t["rise"] * (0.80 * (sa * sb) ** 0.55 + 0.20 * max(sa, sb) ** 0.8)
    f = max(0.0, min(1.0, (t["xmax"] - abs(x)) / 0.22, (t["smax"] - s) / 0.22, (s - t["smin"]) / 0.22))
    return -0.12 + (full + 0.12) * f * f * (3 - 2 * f)


def tuft(t):
    """A buttoned panel as a kit Piece: one sheet drawn ON the diamonds, `step` faces to a diamond's
    side, so every pleat is a fold of its own (the pleats are hard edges, the hide swells between).
    Its border sinks under the face it is on."""
    step, fr = t["step"], t["fr"]
    lo, hi = -9 * step, 9 * step
    index, verts, faces = {}, [], []

    def at(i, j):
        a, b = i / step, j / step
        return t["px"] * (a + b) / 2, t["s0"] + t["py"] * (a - b)

    def v(i, j):
        if (i, j) not in index:
            x, s = at(i, j)
            index[(i, j)] = len(verts)
            verts.append(fr.p(x, s, tuft_depth(t, i / step, j / step)))
        return index[(i, j)]

    for i in range(lo, hi):
        for j in range(lo, hi):
            x, s = at(i + 0.5, j + 0.5)
            if abs(x) < t["xmax"] + 0.06 and t["smin"] - 0.12 < s < t["smax"] + 0.08:
                faces.append([v(i, j), v(i, j + 1), v(i + 1, j + 1), v(i + 1, j)])
    sharp = set()
    for (i, j), k in index.items():
        for di, dj in ((1, 0), (0, 1)):
            if (i + di, j + dj) in index and ((dj == 0 and j % step == 0) or (di == 0 and i % step == 0)):
                sharp.add((k, index[(i + di, j + dj)]))
    return kit.Piece(verts, faces, None, sorted(sharp), True)


def seat():
    """The T cushion: one moulded pad, domed, its edge rolled over all round."""
    def half(y):
        return SX + 0.03 if y < YEAR else EX

    def top(x, y):
        d = min(half(y) - abs(x), y - Y0, Y1 - y)
        if y >= YEAR and abs(x) > SX:                                   # an ear: its rear edge is an edge too
            d = min(d, y - YEAR + 0.02)
        e = float(soft.smoothstep(0.0, 0.34, d))
        return CUSH - 0.11 + 0.11 * e ** 0.6 + 0.07 * float(soft.smoothstep(0.0, 1.1, d))
    ys = [Y0, Y0 + 0.14, -0.80, -0.25, 0.30, 0.70, YEAR - 0.05, YEAR + 0.05, 1.16, Y1 - 0.14, Y1]
    ts = [-1.0, -0.93, -0.74, -0.40, 0.0, 0.40, 0.74, 0.93, 1.0]
    rows = [(y, [(t * half(y), top(t * half(y), y)) for t in ts]) for y in ys]
    return soft.moulded(UP, rows, DECK - 0.02, levels=1)


# --------------------------------------------------------------------------- the chair
def make():
    c = H.Asset(MOD)
    add = c.add
    hide, hide_d = c.t(OX, 0.30, 0.82), c.t(OX, 0.20, 0.66)
    walnut, walnut_d, walnut_l = c.t(H.WALNUT, 0.34, 0.86), c.t(H.WALNUT, 0.18, 0.62), c.t(H.WALNUT, 0.50, 0.95)
    brass, brass_d = c.t(H.GOLD, 0.38, 0.92), c.t(H.GOLD, 0.22, 0.66)
    c.nails, c.creases = [], []

    # ---- the swivel: a turned column on four cabriole feet, each on a brass ball
    hx, hy = HUB
    add("Column", walnut_d, lathe(UP, hx, hy, [(0.70, 0.99), (0.70, 0.90), (0.46, 0.84), (0.33, 0.74), (0.33, 0.66), (0.44, 0.56), (0.50, 0.46), (0.42, 0.36), (0.0, 0.34)], sides=16))
    add("Gold_Collar", brass, lathe(UP, hx, hy, [(0.30, 0.775), (0.40, 0.79), (0.40, 0.835), (0.30, 0.85)], sides=16))
    for q in range(4):
        a = math.radians(45 + 90 * q)
        fr = Frame((hx, hy, 0.0), (math.cos(a), math.sin(a), 0.0))
        secs = []
        for r, zc, w, h in ((0.26, 0.58, 0.30, 0.40), (0.60, 0.72, 0.38, 0.50), (0.95, 0.76, 0.38, 0.42), (1.30, 0.66, 0.30, 0.32), (1.65, 0.52, 0.23, 0.25),
                            (1.98, 0.43, 0.20, 0.22), (FOOT_R + 0.06, 0.42, 0.22, 0.22)):
            secs.append((H.cutrect(0.0, zc, w, h, min(w, h) * 0.28), r))
        add("Legs", walnut, kit.loft(fr, secs))
        fx, fy = hx + FOOT_R * math.cos(a), hy + FOOT_R * math.sin(a)
        add("Gold_Feet", brass, lathe(UP, fx, fy, [(0.13, 0.29), (0.20, 0.32), (0.20, 0.39), (0.15, 0.47), (0.15, 0.55), (0.0, 0.55)], sides=16, soft=True))
        add("Gold_Balls", c.t(H.GOLD, 0.08, 0.42), lathe(UP, fx, fy, [(0.0, 0.0), (0.095, 0.017), (0.158, 0.08), (0.178, 0.17), (0.158, 0.26), (0.095, 0.323), (0.0, 0.34)], sides=16, soft=True))

    # ---- the seat rail: moulded walnut, with a brass line let into it
    rail = kit.rrect(0.0, -0.20, 4.20, 3.34, 0.26, 3)
    add("Plinth", walnut, chamfer(prism(UP, rail, 1.04, 1.30), width=0.05))
    add("Under", walnut_d, chamfer(prism(UP, kit.rrect(0.0, -0.20, 3.76, 2.90, 0.22, 3), 0.92, 1.05), width=0.04))
    add("Gold_Line", brass_d, kit.ring(UP, soft.offset(soft.ccw(rail), -0.018), soft.offset(soft.ccw(rail), 0.10), 1.135, 1.195))

    # ---- the deck under the cushion (leather, seen at the front under the ears)
    add("Deck", hide_d, chamfer(prism(UP, seat_outline(-0.06), 1.26, DECK), width=0.03))
    zn = 1.375
    c.nails.append([(x, Y1 - 0.06, zn) for x in np.linspace(-EX + 0.30, EX - 0.30, 24)])

    # ---- the arms: leather rolled over outwards, faced with a walnut scroll
    for sx in (-1, 1):
        o = arm_outline(sx)
        arm = soft.cushion(FF, [(-x, z) for x, z in o], AY0, AY1, back=0.03, front=0.06, bulge=0.0, n=26, levels=1)
        c.soft("Arm", hide, arm)
        face = soft.offset(soft.ccw([(-x, z) for x, z in o]), 0.075)
        add("Face", c.t(BURL, 0.30, 0.85), chamfer(prism(FF, face, AY1 - 0.04, AY1 + 0.075), width=0.025))
        cx, cz = -sx * RC[0], RC[1]
        add("Boss", walnut_l, lathe(FF, cx, cz, [(0.33, AY1 + 0.05), (0.33, AY1 + 0.105), (0.29, AY1 + 0.135), (0.20, AY1 + 0.135), (0.17, AY1 + 0.115), (0.0, AY1 + 0.115)], sides=20))
        add("Gold_Stud", brass, lathe(FF, cx, cz, [(0.10, AY1 + 0.10), (0.10, AY1 + 0.15), (0.06, AY1 + 0.185), (0.0, AY1 + 0.195)], sides=10))
        # nails: round the arm just behind its front, and along the foot of its outer wall
        ring_ = [(x, AY1 - 0.14, z) for x, z in soft.resample(o, 60)]
        c.nails.append(ring_ + ring_[:1])
        c.nails.append([(sx * AX1, y, AZ0 + 0.11) for y in np.linspace(AY0 + 0.10, AY1 - 0.22, 24)])

    # ---- the back: a leaning slab with rolled edges, buttoned in front and (larger, calmer) behind,
    # which is the side a player sees most; a line of nails runs round the rear
    c.soft("Back", hide, soft.cushion(BK, back_outline(), -BT, -0.02, back=0.07, front=0.16, bulge=0.0, n=38, levels=1))
    nx = 1.36                                                                   # (the wings wrap the back's sides: this much of its rear shows)
    arch = [(nx - 2 * nx * i / 20, back_top(nx - 2 * nx * i / 20) - 0.17) for i in range(21)]
    line = soft.resample([(-nx, 0.0), (nx, 0.0)] + arch, 90)
    c.nails.append([tuple(BK.p(x, s_, -BT)) for x, s_ in line + line[:1]])
    c.nails.append([tuple(BK.p(x, back_top(x) - 0.21, -0.02)) for x in np.linspace(-1.40, 1.40, 40)])       # and under the top roll in front
    add("Tuft", hide, tuft(FRONT))
    add("TuftRear", hide, tuft(REAR))
    for t, d in ((FRONT, 0.070), (REAR, 0.060)):
        for x, s_ in buttons(t):
            add("Gold_Buttons", brass, lathe(t["fr"], x, s_, [(0.066, -0.02), (0.066, d - 0.030), (0.042, d - 0.006), (0.0, d)], sides=8))

    # ---- the wings: flared, rolled at the front edge
    for sx in (-1, 1):
        fr, o = wing_frame(sx), wing_outline()
        c.soft("Wing", hide, soft.cushion(fr, o if sx > 0 else [(-a, z) for a, z in o], 0.0, WING_T, back=0.12, front=0.12, bulge=0.0, n=30, levels=1))
        inner = soft.resample(soft.offset(soft.ccw(o), 0.20), 60)
        front = [(a, z) for a, z in inner if a > wing_rear(z) + 0.30]
        front.sort(key=lambda q: q[1])
        c.nails.append([tuple(fr.p(a if sx > 0 else -a, z, WING_T)) for a, z in front])

    # ---- the seat: a fat T cushion, piped round its top and bottom edges where they show
    cushion = seat()
    c.soft("Cushion", hide, cushion)
    on = soft.tree(cushion)
    path = [(x, y) for x, y in soft.resample(soft.ccw(seat_outline(-0.03)), 90) if abs(x) > SX + 0.10 or y > Y1 - 0.20]
    path.sort(key=lambda q: math.atan2(q[0], q[1] + 0.6))                       # from the left ear round the front to the right
    c.pipes = []
    for z, up in ((CUSH - 0.06, 0.8), (DECK + 0.07, -0.55)):
        guesses = []
        for x, y in path:
            ox, oy = (math.copysign(1.0, x) if abs(x) > EX - 0.25 else 0.0), (1.0 if y > Y1 - 0.25 else 0.0)
            k = math.hypot(ox, oy) or 1.0
            guesses.append(((x, y, z), (ox / k, oy / k, up)))
        pipe, line = soft.piping(soft.lay(on, guesses), 0.032, 0.026, 0.008, sides=8)
        c.soft("Piping", c.t(WELT, 0.45, 0.95), pipe)
        c.pipes.append(line)
    return c.done()


# --------------------------------------------------------------------------- paint
def nails(p, mask, line, pitch=0.118, r=0.040):
    """A row of brass nail heads along a line on the leather: a domed head, lit from above, and the
    dent it makes in the hide."""
    idx, d, along = soft.near_line(p, mask, np.array(line, dtype=float), r * 1.9)
    if not len(idx):
        return
    ph = np.mod(along, pitch) - pitch / 2
    rr = np.sqrt(d * d + ph * ph) / r
    c = p.colour[idx[:, 0], idx[:, 1]]
    dent = np.clip(1.0 - np.abs(rr - 1.25) / 0.45, 0, 1)
    c = c * (1 - 0.45 * dent[:, None])
    head = np.clip((1.0 - rr) / 0.18, 0, 1)
    dome = np.clip(1.0 - rr * rr, 0, 1)
    brass = np.array([0.60, 0.38, 0.10])[None, :] * (0.50 + 0.80 * dome)[:, None] + np.array([1.0, 0.86, 0.50])[None, :] * (np.clip((0.40 - rr) / 0.3, 0, 1) * 0.60)[:, None]
    p.colour[idx[:, 0], idx[:, 1]] = np.clip(c * (1 - head[:, None]) + brass * head[:, None], 0, 1)


def paint(p, c):
    part = lambda *n: H.part(p, *n)                                           # noqa: E731
    leather = part("Arm", "Back", "Tuft", "TuftRear", "Wing", "Cushion", "Deck")
    piping = part("Piping")
    wood = part("Column", "Legs", "Plinth", "Under", "Face", "Boss")
    gold = part("Gold_*")

    # ---- the hide: a slow change of tone, lighter where it is stretched over a roll (pull-up leather)
    if leather.any():
        P, N = p.P[leather], p.N[leather]
        slow = jp.noise(P, 0.9, 4) - 0.5
        p.colour[leather] = np.clip(p.colour[leather] * (1.0 + 0.16 * slow)[:, None], 0, 1)
    for name, t in (("Tuft", FRONT), ("TuftRear", REAR)):                     # the buttoning: pleats pulled from button to button, each puff lighter on its crown
        m = part(name)
        if not m.any():
            continue
        x, s, d = p.plane(t["fr"])
        a, b = lattice(t, x[m], s[m])
        sa, sb = np.abs(np.sin(np.pi * a)), np.abs(np.sin(np.pi * b))
        da, db = np.abs(a - np.round(a)), np.abs(b - np.round(b))
        w = 0.030
        pleat = np.maximum(np.exp(-(da / w) ** 2) * (0.30 + 0.70 * (1 - sb) ** 1.5), np.exp(-(db / w) ** 2) * (0.30 + 0.70 * (1 - sa) ** 1.5))
        pit = np.exp(-((da * da + db * db) / 0.11 ** 2))                       # the hollow each button sits in
        crown = (sa * sb) ** 1.4
        k = np.clip(1.0 - 0.55 * pleat - 0.40 * pit + 0.24 * crown, 0.25, 1.4)
        p.colour[m] = np.clip(p.colour[m] * k[:, None] + np.array([0.10, 0.03, 0.02])[None, :] * (0.6 * crown)[:, None], 0, 1)
    for line in getattr(c, "nails", []):
        nails(p, leather, line)
    for line in getattr(c, "pipes", []):                                       # a row of stitches beside each welt
        soft.stitches(p, part("Cushion"), line, 0.050, pitch=0.045, width=0.007, colour=(0.30, 0.06, 0.07), amount=0.6)

    # ---- the walnut: quiet figure; the facings burr; a scroll cut into each boss
    H.wood(p, part("Plinth", "Under"), axis=0, seed=3, lines=2.2)
    H.wood(p, part("Legs", "Column"), axis=2, seed=5, lines=3.0, strength=0.4)
    face = part("Face", "Boss")
    if face.any():
        P = p.P[face]
        burr = jp.noise(P, 0.07, 12) * 0.6 + jp.noise(P, 0.025, 13) * 0.4
        eyes = np.clip((jp.noise(P, 0.045, 14) - 0.70) / 0.12, 0, 1)
        p.colour[face] = np.clip(p.colour[face] * (0.86 + 0.28 * burr)[:, None] * (1 - 0.30 * eyes)[:, None], 0, 1)
        for sx in (-1, 1):                                                     # the volute: a groove winding in to the stud
            dx, dz = P[:, 0] - sx * RC[0], P[:, 2] - RC[1]
            r, th = np.hypot(dx, dz), np.arctan2(dz, sx * dx)
            near = (r < 0.335) & (r > 0.10) & (P[:, 1] > AY1 + 0.08)
            turn = (r - 0.115) / 0.062 - th / (2 * np.pi)
            groove = np.exp(-(((turn - np.round(turn)) * 0.062) / 0.011) ** 2) * near
            lip = np.exp(-(((turn - np.round(turn)) * 0.062 - 0.016) / 0.010) ** 2) * near
            col = p.colour[face]
            col = col * (1 - 0.62 * groove[:, None]) + np.array([0.25, 0.14, 0.05])[None, :] * (0.5 * lip)[:, None]
            p.colour[face] = np.clip(col, 0, 1)
            wall = (P[:, 1] < AY1 + 0.08) & (np.abs(P[:, 0]) > 0)              # the post below the scroll: a reeded panel
            post = wall & (dz < -0.46) & (np.sign(P[:, 0]) == sx)
            reed = 0.5 + 0.5 * np.cos((np.abs(P[:, 0]) - (AX0 + AX1) / 2) * 2 * np.pi / 0.11)
            col = p.colour[face]
            p.colour[face] = np.where(post[:, None], col * (0.80 + 0.26 * reed)[:, None], col)
    H.jobs(p, c, "colour")

    # ---- light and shadow: deep where the hide is pulled in, soft everywhere else
    H.shade(p, occlusion=0.80, light=0.22, edge=0.0)
    p.edges(0.020, 0.16, mask=wood)
    p.edges(0.014, 0.16, mask=gold)
    # leather is told by its light: one broad sheen, one narrower window of it
    jp.gloss(p, leather | piping, (-0.35, 0.50, 0.78), power=4.0, amount=0.13, colour=(1.0, 0.66, 0.60))
    jp.gloss(p, leather | piping, (-0.30, 0.42, 0.85), power=26.0, amount=0.40, colour=(1.0, 0.78, 0.72))
    jp.gloss(p, leather, (0.40, -0.60, 0.69), power=14.0, amount=0.24, colour=(1.0, 0.74, 0.68))      # and one for the back, which is what a player sees
    jp.gloss(p, wood, (-0.35, 0.50, 0.78), power=12.0, amount=0.14, colour=(1.0, 0.90, 0.70))
    jp.gloss(p, gold, (-0.30, 0.45, 0.84), power=3.0, amount=0.30, colour=(1.0, 0.94, 0.72))
    jp.gloss(p, gold, (0.40, -0.50, 0.76), power=4.0, amount=0.20, colour=(1.0, 0.94, 0.72))
