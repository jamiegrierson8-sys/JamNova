"""The RGB racing chair, version 4 (C76): one final refinement of version 3 (`chair_v3.py`, kept
exactly as committed and still in the test place).

    Blender -b --factory-startup --python pipeline/blender/builds/chair_v4.py -- [--source] [--fast] [--inspect] [--export]

What changes, and why (C76: "visible geometric artefacts around the shoulders"; "the upholstery
construction, surface transitions and material definition could also be more sophisticated"):

- The back's front is moulded in one piece (`moulded`). Version 3 built the head and the two
  bolsters as separate cushions; where they met at the shoulders the head's lower edge showed
  through as a jagged dark fringe, in Blender and plainly in Roblox. Now one surface carries the
  bolsters, sweeps them down over the shoulders into a raised rim round the head, and dips into a
  valley that holds the fabric insert. Nothing meets at the shoulders: there is no seam to fail.
- The seat is moulded the same way: side bolsters, a waterfall front and the insert's valley in
  one surface, in place of a tub with three cushions on it.
- The fabric inserts are their own moulded panels, sewn in: a leather welt (piping laid on the
  surfaces, as the light strips are) runs round each one, with a double row of stitches beside it.
- The back insert's lime chevrons are sewn, not printed: the insert is quilted into channels along
  chevron lines (its rows follow the chevrons, so the grooves are crisp on a light grid), and a
  lime cord lies in each channel.
- Material definition: a fine twill weave on the fabric, leather grain with soft creases where the
  bolsters bend, stitching, a twisted lime cord; the texture is written at 2048 (painted at 4096) so
  a stitch is several texels long, and the chair is three painted meshes sharing it (upholstery,
  hardware, light) so each stays under Roblox's 20,000 triangles.
- The light strips, their rainbow, the glow mask, the colours and the silhouette are version 3's.

Authored in studs, facing +y, z up, the column at the origin.
"""
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.dirname(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import chair_v3 as V3                     # noqa: E402  (version 3: its helpers, read only)
import desk_tiers_v3 as D                 # noqa: E402
import jamnova_surface as js              # noqa: E402
from chair_v3 import (BACK_HALF, BB, BK, FRONT, SL, SR, UP, Frame, ccw, chamfer, common, corners, cushion, hide, jp,   # noqa: E402
                      kit, lathe, lay, offset, piping, prism, rainbow, ring, rrect, strip_param, tree, v1)
from chair_v3 import (DARK, FABRIC, GUNMETAL, LEATHER, LED, LIME, PAD, PLASTIC, RUBBER, SLATE, STEEL)   # noqa: E402

SLUG, PREFIX = "gaming-chair-v4", "CHAIRv4"
TEXTURES = os.path.join(common.ROOT, "assets", "textures", SLUG)
TOP = 5.45

WEIGHTS = {"Led*": 1.5, "Pillow": 1.4, "Lumbar": 1.3, "Insert": 1.35, "Cord*": 1.6, "Welt*": 1.2, "BackPad": 1.15, "SeatPad": 1.1,
           "SeatInsert": 1.15, "Shell": 0.8, "Panel": 0.9, "Pan": 0.3, "Mech": 0.5, "Leg": 0.6, "Castor*": 0.7, "Wheel": 0.7, "Shroud": 0.7}
HARDWARE = ["Hinge", "Boss", "Lever", "Mech", "Knob", "ArmBracket", "Sleeve", "Post", "Button", "PadBase", "ArmPad", "Collar", "Piston",
            "Shroud", "Hub", "Leg", "Stem", "Castor", "Wheel", "WheelHub", "Pan"]


# --------------------------------------------------------------------------- shapes
def smoothstep(e0, e1, x):
    t = np.clip((np.asarray(x, dtype=float) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def smax(a, b, k):
    """The larger of a and b, blended over k where they are close: two rims meeting without a mitre."""
    h = min(max(0.5 + 0.5 * (a - b) / k, 0.0), 1.0)
    return b + (a - b) * h + k * h * (1 - h)


def span(poly, s):
    """Half the width of a symmetric outline at height s (its right-hand crossing)."""
    xs = [x0 + (x1 - x0) * (s - y0) / (y1 - y0) for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1])
          if (y0 - s) * (y1 - s) <= 0 and y1 != y0]
    return max(abs(x) for x in xs)                               # either side: a coarse corner may miss one crossing


def clustered(a, b, n, ends=0.5):
    """n + 1 values from a to b, gathered towards both ends (0 even, 1 a full cosine)."""
    t = np.linspace(0.0, 1.0, n + 1)
    return a + (b - a) * ((1.0 - ends) * t + ends * (1.0 - np.cos(np.pi * t)) / 2.0)


def moulded(fr, rows, d0, wall=(0.82, 0.3), levels=1):
    """Upholstery moulded in one piece. `rows` give its front surface row by row, each
    (s, [(x, depth), ...]) with the same count, in the plane of frame fr; the back is flat at d0 and
    the sides are walls through rings at the fractions `wall` of the height (so smoothing rounds
    the top edge tightly and the bottom one loosely). Smoothed `levels` times. Unlike `cushion`, the
    front can be any shape: ridges, valleys, channels, a rim, all in one continuous surface."""
    n, m = len(rows), len(rows[0][1])
    pts, faces = [], []

    def add(x, s, d):
        pts.append(tuple(fr.p(x, s, d)))
        return len(pts) - 1

    F = [[add(x, s, d) for x, d in xs] for s, xs in rows]
    B = [[add(x, s, d0) for x, _ in xs] for s, xs in rows]
    for i in range(n - 1):
        for j in range(m - 1):
            faces.append([F[i][j], F[i][j + 1], F[i + 1][j + 1], F[i + 1][j]])
            faces.append([B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]])
    per = ([(0, j) for j in range(m - 1)] + [(i, m - 1) for i in range(n - 1)] + [(n - 1, j) for j in range(m - 1, 0, -1)]
           + [(i, 0) for i in range(n - 1, 0, -1)])
    loops = [[F[i][j] for i, j in per]]
    for f in wall:
        loops.append([add(rows[i][1][j][0], rows[i][0], d0 + f * (rows[i][1][j][1] - d0)) for i, j in per])
    loops.append([B[i][j] for i, j in per])
    k = len(per)
    for a, b in zip(loops, loops[1:]):
        for q in range(k):
            faces.append([a[q], a[(q + 1) % k], b[(q + 1) % k], b[q]])
    s = js.Surface.from_data(pts, faces)
    s.face_outwards()
    if levels:
        s.subdivide(levels)
    return s


def bump(t, crest=0.45, edge=0.52):
    """A bolster across its width (t 0 at its inner edge, 1 at its outer): rising from the valley
    to its crest, then rolling over to its outer edge at `edge` of its height."""
    t = np.asarray(t, dtype=float)
    up = np.sin(np.pi / 2 * np.clip(t / crest, 0, 1)) ** 1.25
    u = np.clip((t - crest) / (1.0 - crest), 0, 1)
    down = edge + (1.0 - edge) * np.cos(np.pi / 2 * u) ** 0.85
    return np.where(t <= crest, up, down)


# --------------------------------------------------------------------------- the back's moulding
INNER = [(0.06, 0.62), (0.55, 0.57), (1.10, 0.57), (1.70, 0.66), (2.32, 0.80), (2.70, 0.70)]     # (along, half width) of the bolsters' inner edge
OUTLINE = ccw(offset(V3.back_outline(), 0.03))                                                     # the moulding sits just inside the shell's rim
S_LO, S_HI = min(y for _, y in OUTLINE) + 0.004, max(y for _, y in OUTLINE) - 0.004
INSERT_TOP = 2.50


def hw(s):
    return span(OUTLINE, s)


def ci(s):
    """The bolsters' inner edge; over the head it becomes the inside of the head's raised rim."""
    a = float(np.interp(s, [p[0] for p in INNER], [p[1] for p in INNER]))
    rim = hw(s) - 0.15
    k = float(smoothstep(2.62, 2.92, s))
    return min(a * (1 - k) + rim * k, hw(s) - 0.10)


def valley(s):
    """The floor between the bolsters: low under the fabric insert, rising through the neck to the head."""
    return 0.10 + 0.14 * float(smoothstep(2.50, 2.84, s))


def crest(s):
    """How far forward the bolsters stand: lower at the foot, full along the back, sweeping down
    over the shoulders to the head's rim."""
    return 0.62 - 0.15 * (1 - float(smoothstep(0.03, 0.50, s))) - 0.26 * float(smoothstep(2.08, 2.82, s))


HEAD_RIM = 0.16


def edge_distance(x, s):
    """How far (x, s) lies inside the moulding's outline."""
    p = np.array([abs(x), s])
    best = 1e9
    for (x0, y0), (x1, y1) in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
        a, b = np.array([x0, y0]), np.array([x1, y1])
        t = np.clip(np.dot(p - a, b - a) / max(np.dot(b - a, b - a), 1e-12), 0, 1)
        best = min(best, float(np.linalg.norm(p - (a + t * (b - a)))))
    return best


def back_rows(n=54, kc=7, kb=10):
    rows = []
    for s in clustered(S_LO, S_HI, n, 0.55):
        h, c, v, H = hw(s), ci(s), valley(s), crest(s)
        head = float(smoothstep(2.60, 2.95, s))
        centre = [c * k / kc for k in range(kc)]
        band = list(clustered(c, h, kb, 0.6))
        right = []
        for x in centre:
            right.append((x, v + 0.035 * head * (1 - (x / c) ** 2)))
        for x in band:
            t = (x - c) / (h - c)
            right.append((x, v + (H - v) * float(bump(t))))
        if head > 0:                                               # the head's rim: a band of even width all round its outline
            vh = valley(S_HI)
            rim = []
            for x, d in right:
                t = 1.0 - edge_distance(x, s) / HEAD_RIM
                dome = 0.035 * max(0.0, 1 - (x / 0.62) ** 2) * max(0.0, 1 - ((s - 3.05) / 0.45) ** 2)
                rim.append((x, d * (1 - head) + head * (vh + dome + (crest(S_HI) - vh) * float(bump(max(t, 0.0)))) if t > 0 else d * (1 - head) + head * (vh + dome)))
            right = rim
        row = [(-x, d) for x, d in reversed(right[1:])] + right
        rows.append((float(s), row))
    return rows


# the back insert's chevrons: (height of the centre, half width), the lowest the widest
CHEVRONS = [(1.82, 0.54), (1.39, 0.585), (0.965, 0.63)]
DROP = 0.1425


def chevron_drop(x, s_lin):
    """How far the rows of the insert dip at x: flat across the middle, down at the ends, as the
    chevrons run; nothing near the insert's ends."""
    h = float(np.interp(s_lin, [c[0] for c in reversed(CHEVRONS)], [c[1] for c in reversed(CHEVRONS)]))
    a = abs(x)
    k = np.clip((a - 0.55 * h) / (0.45 * h), 0, 1)              # straight down, as a sewn chevron runs
    return -DROP * k * float(smoothstep(0.45, 0.85, s_lin) * (1 - smoothstep(2.0, 2.40, s_lin)))


def insert_rows(cols=16):
    base = list(np.arange(0.10, INSERT_TOP + 1e-6, 0.075))
    for s, _ in CHEVRONS:
        base += [s + o for o in (-0.055, -0.03, -0.012, 0.0, 0.012, 0.03, 0.055)]
    base = sorted(base)
    keep = [base[0]]
    for s in base[1:]:
        if s - keep[-1] > 0.007:
            keep.append(s)
    rows = []
    for s_lin in keep:
        c = ci(s_lin) - 0.02
        row = []
        ends = roll(s_lin, 0.10, INSERT_TOP, 0.16)
        for u in clustered(-1.0, 1.0, cols, 0.45):
            x = float(u) * c
            groove = sum(0.036 * math.exp(-((s_lin - sc) / 0.022) ** 2) for sc, _ in CHEVRONS)
            puff = 0.018 * min(1.0, min(abs(s_lin - sc) for sc, _ in CHEVRONS) / 0.12)   # each channel filled between its seams
            d = valley(s_lin) + 0.02 + (0.09 + 0.05 * (1 - u * u) + puff) * roll(float(u), -1.0, 1.0, 0.28) * ends - groove
            row.append((x, s_lin + chevron_drop(x, s_lin), d))
        rows.append(row)
    return rows


def roll(v, a, b, w):
    """A cushion's edge rolling over: 1 inside, falling smoothly to 0.35 at a and b over the width w."""
    k = min(float(smoothstep(a, a + w, v)), 1.0 - float(smoothstep(b - w, b, v)))
    return 0.35 + 0.65 * math.sin(math.pi / 2 * k) ** 0.8


def insert_surface(fr, rows, d0):
    """The insert: rows of (x, s, depth), a little warped along the chevrons, built as `moulded`
    builds, with each point keeping its own s."""
    n, m = len(rows), len(rows[0])
    pts, faces = [], []

    def add(x, s, d):
        pts.append(tuple(fr.p(x, s, d)))
        return len(pts) - 1

    F = [[add(x, s, d) for x, s, d in r] for r in rows]
    B = [[add(x, s, d0) for x, s, _ in r] for r in rows]
    for i in range(n - 1):
        for j in range(m - 1):
            faces.append([F[i][j], F[i][j + 1], F[i + 1][j + 1], F[i + 1][j]])
            faces.append([B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1]])
    per = ([(0, j) for j in range(m - 1)] + [(i, m - 1) for i in range(n - 1)] + [(n - 1, j) for j in range(m - 1, 0, -1)]
           + [(i, 0) for i in range(n - 1, 0, -1)])
    loops = [[F[i][j] for i, j in per]]
    for f in (0.7, 0.3):
        loops.append([add(rows[i][j][0], rows[i][j][1], d0 + f * (rows[i][j][2] - d0)) for i, j in per])
    loops.append([B[i][j] for i, j in per])
    k = len(per)
    for a, b in zip(loops, loops[1:]):
        for q in range(k):
            faces.append([a[q], a[(q + 1) % k], b[(q + 1) % k], b[q]])
    s = js.Surface.from_data(pts, faces)
    s.face_outwards()
    s.subdivide(1)
    return s


# --------------------------------------------------------------------------- the seat's moulding
SEAT_O = ccw(rrect(0, 0.04, 2.24, 1.98, 0.34))
SEAT_CI = 0.62
SEAT_FRONT = 0.84                                                # where the seat's insert ends and the leather waterfall begins


def seat_valley(y):
    return 1.93 - 0.08 * float(smoothstep(0.80, 1.04, y))


def seat_crest(y):
    return float(np.interp(y, [-0.95, -0.30, 0.55, 1.02], [2.36, 2.29, 2.25, 2.06]))


def seat_rows(n=34, kc=4, kb=10):
    lo, hi = min(p[1] for p in SEAT_O) + 0.004, max(p[1] for p in SEAT_O) - 0.004
    rows = []
    for y in clustered(lo, hi, n, 0.55):
        h, v, H = span(SEAT_O, y), seat_valley(y), seat_crest(y)
        c = min(SEAT_CI, h - 0.12)
        right = [(c * k / kc, v) for k in range(kc)]
        for x in clustered(c, h, kb, 0.6):
            t = (x - c) / (h - c)
            right.append((float(x), v + (H - v) * float(bump(t, crest=0.42, edge=0.45))))
        rows.append((float(y), [(-x, d) for x, d in reversed(right[1:])] + right))
    return rows


SEAT_CHANNELS = (-0.30, 0.22)                                    # the seat insert's quilting, across it


def seat_insert_rows(cols=14):
    ys = list(np.linspace(-0.86, SEAT_FRONT, 22))
    for g in SEAT_CHANNELS:
        ys += [g + o for o in (-0.05, -0.026, -0.01, 0.0, 0.01, 0.026, 0.05)]
    ys = sorted(ys)
    keep = [ys[0]]
    for y in ys[1:]:
        if y - keep[-1] > 0.007:
            keep.append(y)
    rows = []
    for y in keep:
        c = SEAT_CI - 0.02
        groove = sum(0.03 * math.exp(-((y - g) / 0.02) ** 2) for g in SEAT_CHANNELS)
        ends = roll(y, -0.86, SEAT_FRONT, 0.16)
        rows.append((float(y), [(float(u) * c, seat_valley(y) + (0.08 + 0.05 * (1 - u * u)) * roll(float(u), -1.0, 1.0, 0.28) * ends - groove)
                                for u in clustered(-1.0, 1.0, cols, 0.45)]))
    return rows


# --------------------------------------------------------------------------- the chair
class Chair(v1.Thing):
    """The chair being drawn; it keeps painting jobs, the light strips' and the sewn lines' centres."""

    def __init__(self):
        super().__init__(SLUG, PREFIX, TOP)
        self._jobs, self.strips, self.sewn, self.cords = {"colour": [], "lit": []}, {}, {}, {}

    def job(self, stage, fn):
        self._jobs[stage].append(fn)

    def picture(self, stage, group, fr, cx, cy, w, h, name, cos=0.5, amount=1.0, near=None):
        def put(p):
            mask = p.part(group) & p.facing(tuple(fr.n), cos)
            if near is not None:
                x, y, _ = p.plane(fr)
                mask &= (np.abs(x - cx) < w * 0.6) & (np.abs(y - cy) < h * 0.6)
            p.decal(mask, fr, cx, cy, w, h, os.path.join(TEXTURES, "art", f"{name}.png"), amount)
        self.job(stage, put)


def welt_path_back():
    """The welt round the back insert: up one side along the bolster's inner edge, across the top,
    down the other side (x, s)."""
    side = [(ci(s) - 0.012, float(s)) for s in np.linspace(0.12, INSERT_TOP - 0.10, 26)]
    top = INSERT_TOP + 0.006
    c_top = ci(INSERT_TOP) - 0.012
    arc = [(c_top - 0.09 + 0.09 * math.cos(a), top - 0.09 + 0.09 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)[1:]]
    across = [(float(x), top) for x in np.linspace(c_top - 0.12, -(c_top - 0.12), 12)]
    right = side + arc
    return right + across + [(-x, s) for x, s in reversed(right)]


def chair():
    c = Chair()
    add = c.add
    leather, leather_d = c.t(LEATHER, 0.30, 0.85), c.t(LEATHER, 0.20, 0.70)
    fabric = c.t(FABRIC, 0.35, 0.85)
    plastic, plastic_d = c.t(PLASTIC, 0.30, 0.80), c.t(PLASTIC, 0.15, 0.60)
    slate, steel = c.t(SLATE, 0.35, 0.85), c.t(STEEL, 0.45, 0.95)
    pad, rubber = c.t(PAD, 0.30, 0.85), kit.flat(RUBBER, 0.55)
    led, lime = kit.flat(LED, 0.9), c.t(LIME, 0.40, 0.85)

    # ---- the back: version 3's leather shell behind, and in front one moulding carrying the
    # bolsters, the shoulders and the head's rim, with a quilted fabric insert in its valley
    outline = V3.back_outline()
    shell = cushion(BK, outline, -0.30, 0.04, back=0.16, front=0.04, bulge=0.0, n=40)
    add("Shell", leather_d, shell.piece())
    back = moulded(BK, back_rows(), -0.02)
    add("BackPad", leather, back.piece())
    insert = insert_surface(BK, insert_rows(), 0.04)
    add("Insert", fabric, insert.piece())

    on_back = tree(back, insert)
    # the welt round the insert, sewn where it meets the bolsters
    g = [(BK.p(-x, s, 0.8), BK.n) for x, s in welt_path_back()]
    w, line = piping(lay(on_back, g), 0.024, 0.019, 0.007, sides=10)
    add("Welt", leather_d, w.piece())
    c.sewn["Welt"] = line
    # a lime cord in each chevron channel
    on_insert = tree(insert)
    for k, (sc, half) in enumerate(CHEVRONS):
        xs = np.linspace(-(ci(sc) - 0.05), ci(sc) - 0.05, 30)
        g = [(BK.p(float(x), sc + chevron_drop(float(x), sc), 0.6), BK.n) for x in xs]
        cord, line = piping(lay(on_insert, g), 0.013, 0.011, 0.003, sides=8)
        add(f"Cord{k}", lime, cord.piece())
        c.cords[f"Cord{k}"] = line

    # harness slots in the head, inside its rim
    for side in (1, -1):
        x, s = -side * 0.56, 2.92
        (pt, nrm), = lay(on_back, [(BK.p(x, s, 0.5), BK.n)])
        d = (pt - BK.o).dot(BK.n)
        add("Grommet", plastic, chamfer(ring(BK, rrect(x, s, 0.20, 0.34, 0.08), rrect(x, s, 0.10, 0.24, 0.045), d - 0.08, d + 0.035),
                                        width=0.015, where=D.at(BK, d + 0.035)))
        add("Slot", kit.flat(DARK, 0.5), prism(BK, rrect(x, s, 0.12, 0.26, 0.05), d - 0.10, d - 0.015))

    # head pillow and lumbar cushion, loose leather pads with our mark
    pillow = cushion(BK, rrect(0, 2.99, 0.84, 0.50, 0.20), 0.14, 0.52, back=0.08, front=0.14, bulge=0.06, n=34, convex=True)
    add("Pillow", leather, pillow.piece())
    c.picture("lit", "Pillow", BK, 0.0, 2.99, 0.36, 0.30, "mark", cos=0.6, near=True)
    lumbar = cushion(BK, rrect(0, 0.66, 1.20, 0.60, 0.26), 0.12, 0.54, back=0.10, front=0.18, bulge=0.07, n=34, convex=True)
    add("Lumbar", leather, lumbar.piece())
    c.picture("lit", "Lumbar", BK, 0.0, 0.70, 0.42, 0.36, "mark", cos=0.6, near=True)
    rear = [p for p in offset(outline, 0.20) if 0.30 < p[1] < 3.30]
    panel = cushion(BB, rear, 0.22, 0.37, back=0.02, front=0.07, bulge=0.02, n=30)
    add("Panel", leather, panel.piece())
    c.picture("lit", "Panel", BB, 0.0, 2.05, 0.95, 0.95, "emboss", cos=0.6, amount=0.8, near=True)

    # the light strips, as version 3 lays them: round the shell's rim behind, up the bolsters in front
    sh = tree(shell)
    for side in (1, -1):
        g = [(BK.p(-side * (V3.half_width(s) - 0.02), s, -0.20), (Vector((side, 0, 0)) * 0.55 - BK.n * 0.84)) for s in np.linspace(0.22, 2.50, 34)]
        bm, line = piping(lay(sh, g), 0.045, 0.028, 0.010, sides=10)
        name = "LedRear" + ("R" if side > 0 else "L")
        add(name, led, bm.piece())
        c.strips[name] = line
    for side in (1, -1):
        g = []
        for s in np.linspace(0.16, 2.50, 40):
            x = -side * (V3.half_width(s) - 0.15 - 0.06 * max(0.0, (s - 2.25) / 0.25))
            g.append((BK.p(x, s, 0.40), (BK.n * 0.86 + Vector((side, 0, 0)) * 0.50)))
        bm, line = piping(lay(on_back, g), 0.055, 0.034, 0.016, sides=12)
        name = "LedBack" + ("R" if side > 0 else "L")
        add(name, led, bm.piece())
        c.strips[name] = line

    # ---- the seat: one moulding with its bolsters and a waterfall front, a fabric insert sewn in
    add("Pan", plastic_d, chamfer(prism(UP, rrect(0, 0.05, 1.86, 1.80, 0.20), 1.46, 1.58), width=0.04))
    seat = moulded(UP, seat_rows(), 1.54, wall=(0.74, 0.35))
    add("SeatPad", leather, seat.piece())
    sins = moulded(UP, seat_insert_rows(), 1.72, wall=(0.6, 0.25))
    add("SeatInsert", fabric, sins.piece())
    on_seat = tree(seat, sins)
    # the welt round the seat's insert: along both sides and across its front
    xw, yf, r = SEAT_CI - 0.012, SEAT_FRONT + 0.008, 0.09
    right = [(xw, float(y)) for y in np.linspace(-0.84, yf - r, 22)]
    right += [(xw - r + r * math.cos(a), yf - r + r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)[1:]]
    path = right + [(float(x), yf) for x in np.linspace(xw - r - 0.05, -(xw - r - 0.05), 10)] + [(-x, y) for x, y in reversed(right)]
    w, line = piping(lay(on_seat, [((x, y, 2.6), (0, 0, 1)) for x, y in path]), 0.024, 0.019, 0.007, sides=10)
    add("WeltSeat", leather_d, w.piece())
    c.sewn["WeltSeat"] = line
    for side in (1, -1):
        g = []
        for y in np.linspace(-0.80, 0.86, 26):
            g.append(((side * 0.98, y, 2.20), (side * 0.62, 0.0, 0.78)))
        for k, a in enumerate(np.linspace(0.15, 1.15, 10)):
            v = Vector((side * 0.55, math.sin(a), math.cos(a) * 0.8)).normalized()
            g.append(((side * 0.98, 0.92 + 0.10 * math.sin(a), 2.06 - 0.28 * (1 - math.cos(a)) - 0.12 * k / 9), v))
        bm, line = piping(lay(on_seat, g), 0.055, 0.034, 0.016, sides=12)
        name = "LedSeat" + ("R" if side > 0 else "L")
        add(name, led, bm.piece())
        c.strips[name] = line

    # ---- hinge covers, the recline lever, the mechanism: version 3's
    cover = [(-1.20, 1.98, 0.20), (-0.88, 2.34, 0.18), (-0.30, 1.88, 0.10), (-0.30, 1.60, 0.08), (-0.92, 1.56, 0.20)]
    for side, fr in ((1, SR), (-1, SL)):
        o = ccw(corners([(x if side > 0 else -x, z, r) for x, z, r in cover], 5))
        add("Hinge", plastic, kit.loft(fr, [(o, 1.10), (o, 1.205), (offset(o, 0.035), 1.24)]))
        cx = -0.88 if side > 0 else 0.88
        add("Hinge", plastic_d, ring(fr, kit.ngon(cx, 1.98, 0.20, 24), kit.ngon(cx, 1.98, 0.15, 24), 1.21, 1.275))
        add("Boss", c.t(GUNMETAL, 0.25, 0.65), lathe(fr, cx, 1.98, [(0.14, 1.19), (0.14, 1.245), (0.11, 1.26), (0.04, 1.26), (0.04, 1.28), (0.0, 1.28)], sides=20))
    lever = [(-0.70, 1.76, 0.0), (-0.50, 1.84, 0.04), (-0.38, 1.92, 0.03), (-0.34, 2.02, 0.03), (-0.54, 1.95, 0.04), (-0.74, 1.86, 0.0)]
    add("Lever", slate, chamfer(prism(SR, corners(lever, 2), 1.23, 1.30), width=0.02))
    add("Mech", plastic_d, chamfer(D.box(-0.50, 0.50, -0.55, 0.50, 1.30, 1.48, e=0.0), width=0.04))
    add("Knob", plastic, lathe(FRONT, 0.0, 1.38, [(0.10, 0.48), (0.12, 0.52), (0.12, 0.62), (0.09, 0.66), (0.0, 0.66)], sides=16))
    paddle = [(0.30, 1.36, 0.0), (0.62, 1.40, 0.04), (0.84, 1.34, 0.05), (0.86, 1.42, 0.03), (0.62, 1.48, 0.04), (0.30, 1.46, 0.0)]
    add("Lever", slate, chamfer(prism(FRONT, corners([(-x, z, r) for x, z, r in paddle], 2), 0.22, 0.32), width=0.015))

    # ---- arms: a bracket, a tapered moulded sleeve, the post, a button, a soft pad
    for side in (1, -1):
        X = side * 1.41
        add("ArmBracket", plastic_d, chamfer(D.box(min(side * 0.46, X), max(side * 0.46, X), -0.32, 0.20, 1.30, 1.46, e=0.0), width=0.035))
        lo_, mid_, hi_ = rrect(X, -0.06, 0.27, 0.50, 0.08), rrect(X, -0.06, 0.25, 0.47, 0.075), rrect(X, -0.06, 0.22, 0.42, 0.065)
        add("Sleeve", plastic, chamfer(kit.loft(UP, [(lo_, 1.32), (mid_, 1.50), (hi_, 2.38)]), width=0.03))
        add("Post", slate, chamfer(D.box(X - 0.085, X + 0.085, -0.22, 0.10, 2.32, 2.66, e=0.0), width=0.025))
        add("Button", slate, chamfer(D.box(X - 0.055, X + 0.055, 0.135, 0.20, 2.12, 2.30, e=0.0), width=0.018))
        add("PadBase", plastic_d, chamfer(D.box(X - 0.17, X + 0.17, -0.58, 0.45, 2.62, 2.68, e=0.0), width=0.02))
        p_ = cushion(UP, rrect(X, -0.06, 0.44, 1.16, 0.19), 2.665, 2.80, back=0.02, front=0.06, bulge=0.012, n=24)
        add("ArmPad", pad, p_.piece())

    # ---- the column and the base: version 3's, a little rounder
    add("Collar", plastic_d, lathe(UP, 0, 0, [(0.17, 1.22), (0.20, 1.26), (0.20, 1.32), (0.0, 1.32)], sides=24))
    add("Piston", steel, lathe(UP, 0, 0, [(0.095, 1.00), (0.095, 1.24), (0.0, 1.24)], sides=20))
    add("Shroud", plastic, lathe(UP, 0, 0, [(0.205, 0.56), (0.205, 0.74), (0.19, 0.77), (0.17, 0.77), (0.17, 0.92), (0.155, 0.95),
                                             (0.135, 0.95), (0.135, 1.06), (0.0, 1.06)], sides=24))
    add("Hub", plastic, lathe(UP, 0, 0, [(0.30, 0.34), (0.34, 0.38), (0.34, 0.54), (0.28, 0.60), (0.0, 0.60)], sides=24))
    for k in range(5):
        a = math.radians(90 + 72 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        fr = Frame((0, 0, 0), d, up=(0, 0, 1))
        leg = kit.loft(fr, [(rrect(0, 0.46, 0.42, 0.26, 0.07), 0.18), (rrect(0, 0.42, 0.33, 0.21, 0.06), 0.95), (rrect(0, 0.40, 0.30, 0.19, 0.06), 1.30)])
        add("Leg", plastic, chamfer(leg, width=0.035))
        tip = d * 1.34
        add("Leg", plastic, lathe(UP, tip.x, tip.y, [(0.14, 0.29), (0.155, 0.34), (0.155, 0.46), (0.12, 0.51), (0.0, 0.51)], sides=18))
        add("Stem", steel, lathe(UP, tip.x, tip.y, [(0.035, 0.24), (0.035, 0.31), (0.0, 0.31)], sides=8))
        o = d * 1.42
        ax = Frame((o.x, o.y, 0.0), Vector((-d.y, d.x, 0)), up=(0, 0, 1))
        hood = corners([(-0.17, 0.14, 0.0), (-0.17, 0.20, 0.09), (0.0, 0.29, 0.10), (0.17, 0.20, 0.09), (0.17, 0.14, 0.0)], 3)
        add("Castor", plastic_d, chamfer(prism(ax, ccw(hood), -0.07, 0.07), width=0.02))
        for s in (1, -1):
            add("Wheel", rubber, lathe(ax, 0.0, 0.15, [(0.0, s * 0.065), (0.13, s * 0.065), (0.15, s * 0.085), (0.15, s * 0.155), (0.12, s * 0.175), (0.0, s * 0.175)], sides=18))
            add("WheelHub", kit.flat(GUNMETAL, 0.7), lathe(ax, 0.0, 0.15, [(0.06, s * 0.17), (0.06, s * 0.185), (0.0, s * 0.185)], sides=8))
    return c.done()


# --------------------------------------------------------------------------- painting
STRIP_HUE = V3.STRIP_HUE


def near_line(p, mask, line, reach):
    """For the texels of `mask` within `reach` of a polyline: their indices, distance from it and
    how far along it they lie (studs)."""
    C = np.asarray(line[0] if isinstance(line, tuple) else line)
    lo, hi = C.min(axis=0) - reach, C.max(axis=0) + reach
    m = mask & ((p.P >= lo) & (p.P <= hi)).all(axis=2)
    idx = np.argwhere(m)
    if not len(idx):
        return idx, np.zeros(0), np.zeros(0)
    P = p.P[m]
    A, Bp = C[:-1], C[1:]
    AB = Bp - A
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(AB, axis=1))])
    best, along = np.full(len(P), np.inf), np.zeros(len(P))
    for k in range(len(A)):
        t = np.clip(((P - A[k]) @ AB[k]) / max(float(AB[k] @ AB[k]), 1e-12), 0, 1)
        d = np.linalg.norm(P - (A[k] + t[:, None] * AB[k]), axis=1)
        better = d < best
        best[better], along[better] = d[better], L[k] + t[better] * (L[k + 1] - L[k])
    keep = best < reach
    return idx[keep], best[keep], along[keep]


def stitches(p, mask, line, at, pitch=0.034, duty=0.58, width=0.0055, colour=(0.30, 0.31, 0.35), amount=0.85):
    """A row of stitches `at` this far beside a sewn line, on the texels of `mask`: short dashes of
    thread with a hair of shadow where each enters the leather."""
    idx, d, s = near_line(p, mask, line, at + width * 4)
    if not len(idx):
        return
    ph = np.mod(s / pitch, 1.0)
    dash = smoothstep(0.0, 0.08, ph) * (1 - smoothstep(duty - 0.08, duty, ph))
    across = np.exp(-((d - at) / width) ** 2)
    k = (dash * across)[:, None]
    hole = (np.exp(-((ph - duty - 0.04) / 0.03) ** 2) * across * 0.5)[:, None]
    c = p.colour[idx[:, 0], idx[:, 1]]
    c = c * (1 - 0.35 * hole)
    p.colour[idx[:, 0], idx[:, 1]] = c * (1 - amount * k) + np.array(colour) * amount * k


def twill(p, mask, seed=11):
    """Woven fabric: a fine diagonal twill and a soft heather, a weave the eye reads at arm's length
    and that settles into an even charcoal further off."""
    if not mask.any():
        return
    P = p.P[mask]
    u = (P[:, 0] + P[:, 1]) * 0.7071
    v = P[:, 2] + (P[:, 1] - P[:, 0]) * 0.35
    rib = 0.5 + 0.5 * np.sin((u * 1.0 + v * 0.55) * 2 * np.pi / 0.026)
    cross = 0.5 + 0.5 * np.sin((v - u * 0.3) * 2 * np.pi / 0.019)
    heather = jp.noise(P, 0.012, seed) * 0.5 + jp.noise(P, 0.11, seed + 1) * 0.5
    k = 0.86 + 0.10 * rib + 0.05 * cross + 0.10 * (heather - 0.5)
    p.colour[mask] *= k[:, None]


def creases(p, mask, fr, seed=21, amount=0.10):
    """Soft creases where leather bends: across the bolsters' inner flanks, faint and irregular,
    gathered where the bolster rises from the valley."""
    if not mask.any():
        return
    x, s, d = p.plane(fr)
    a, sv, dv = np.abs(x[mask]), s[mask], d[mask]
    P = p.P[mask]
    rise = np.clip((dv - 0.14) / 0.25, 0, 1) * np.clip((0.66 - dv) / 0.2, 0, 1)
    wob = jp.noise(P, 0.18, seed) - 0.5
    phase = (sv + 0.22 * wob + 0.25 * a) / 0.11
    line = np.exp(-((np.mod(phase, 1.0) - 0.5) / 0.09) ** 2)
    patch = smoothstep(0.45, 0.75, jp.noise(P, 0.35, seed + 1))
    k = rise * patch * amount
    c = p.colour[mask]
    c = c * (1 - k * line)[:, None]
    lip = np.exp(-((np.mod(phase + 0.18, 1.0) - 0.5) / 0.08) ** 2)
    p.colour[mask] = 1 - (1 - c) * (1 - 0.6 * (k * lip)[:, None])


def cord(p, name, line):
    """A twisted cord: lime, with the twist's strands running round it as light and dark bands."""
    idx, d, along = near_line(p, p.part(name), line, 0.05)
    if not len(idx):
        return
    twist = 0.5 + 0.5 * np.sin((along / 0.020 + d / 0.010) * 2 * np.pi)
    p.colour[idx[:, 0], idx[:, 1]] *= (0.74 + 0.40 * twist)[:, None]


def paint(p, c):
    has = lambda *n: D.has(p, *n)                                             # noqa: E731
    part = lambda *n: D.part(p, *n)                                           # noqa: E731
    leather = part("Shell", "Panel", "BackPad", "Pillow", "Lumbar", "SeatPad", "Welt*")
    fabric = part("Insert", "SeatInsert")
    cords = part("Cord*")
    hard = part("Hinge", "Lever", "Mech", "Knob", "ArmBracket", "Sleeve", "Post", "Button", "PadBase", "Collar", "Shroud", "Hub", "Leg", "Castor", "Grommet", "Pan")
    metal = part("Boss", "Piston", "Stem", "WheelHub")
    leds = part("Led*")

    # what each surface is made of
    hide(p, leather, seed=4)
    creases(p, part("BackPad"), BK)
    twill(p, fabric)
    p.vary(hard, 0.035, 0.5, seed=5)
    jp.brushed(p, part("Piston"), axis=2, amount=0.12)
    hide(p, part("ArmPad"), seed=9)
    jp.ribs(p, part("Shroud") & (np.abs(p.N[..., 2]) < 0.4), axis=2, pitch=0.045, colour=(0.55, 0.58, 0.66), amount=0.45, lo=0.58, hi=0.74)
    jp.ribs(p, part("Sleeve") & (np.abs(p.N[..., 2]) < 0.5), axis=2, pitch=0.05, colour=(0.30, 0.31, 0.36), amount=0.35, lo=1.50, hi=1.80)
    for name, line in c.cords.items():
        cord(p, name, line)
    # stitches: a double row on the leather beside every welt, a row round the shell's rim
    beside = part("BackPad", "SeatPad")
    for name, line in c.sewn.items():
        stitches(p, beside, line, 0.042)
        stitches(p, beside, line, 0.060)
    _, _, d = p.plane(BK)
    jp.seam(p, part("Shell"), d, -0.04, width=0.010, depth=0.35)
    for line in c.cords.values():                           # the channels' stitching, a lime thread each side of the cord
        stitches(p, fabric, line, 0.024, pitch=0.026, width=0.0045, colour=(0.52, 0.80, 0.16), amount=0.7)
    jobs(p, c, "colour")

    # light and shadow: soft things get shadow and a broad sheen, never a caught outline
    p.occlude(0.80, mask=p.mask)
    p.light(amount=0.26, mask=p.mask)
    p.edges(0.016, 0.10, mask=hard | metal)
    jp.gloss(p, leather | part("ArmPad"), (-0.35, 0.55, 0.75), power=6.0, amount=0.15, colour=(0.80, 0.86, 1.0))
    jp.gloss(p, leather, (-0.30, 0.50, 0.81), power=40.0, amount=0.24, colour=(0.90, 0.94, 1.0))
    jp.gloss(p, part("Welt*"), (-0.30, 0.50, 0.81), power=14.0, amount=0.18, colour=(0.90, 0.94, 1.0))
    jp.gloss(p, cords, (-0.30, 0.50, 0.81), power=8.0, amount=0.25, colour=(0.95, 1.0, 0.85))
    jp.gloss(p, hard, (-0.35, 0.55, 0.75), power=10.0, amount=0.10, colour=(0.85, 0.90, 1.0))
    jp.gloss(p, metal, (-0.35, 0.55, 0.75), power=4.0, amount=0.45, colour=(1.0, 1.0, 1.0))

    # the light strips: version 3's painting, unchanged
    lit = leds
    for name, line in c.strips.items():
        if not has(name):
            continue
        m, t, s, length, across, out = strip_param(p, name, line)
        h0, h1 = STRIP_HUE[name]
        hue = rainbow(h0 + (h1 - h0) * t)
        pitch, row = 0.048, 0.016
        dots = np.zeros_like(s)
        for k, off in ((-1, 0.0), (1, 0.5)):
            ds = (np.mod(s / pitch + off, 1.0) - 0.5) * pitch
            dots = np.maximum(dots, np.exp(-(ds ** 2 + (across - k * row) ** 2) / 0.0105 ** 2))
        face = np.clip((out - 0.15) / 0.6, 0, 1)
        dots *= face
        col = hue * (0.62 + 0.22 * face + 0.16 * dots)[:, None] + (1.0 - hue) * (0.08 + 0.55 * dots ** 2)[:, None]
        p.colour[m] = np.clip(col, 0, 1)
        for a in np.linspace(0, 1, 7)[:-1]:
            seg = np.zeros_like(p.mask)
            sel = (t >= a) & (t < a + 1 / 6)
            idx = np.argwhere(m)[sel]
            seg[idx[:, 0], idx[:, 1]] = True
            colour = tuple(rainbow(np.array([h0 + (h1 - h0) * (a + 1 / 12)]))[0])
            p.spill(seg, colour, radius=0.11, amount=0.32, onto=(leather | fabric) & ~lit, points=200)
    jobs(p, c, "lit")
    p.glow = lit


def jobs(p, c, stage):
    for fn in c._jobs[stage]:
        fn(p)


def glow_mask(p, out):
    a = p.canvas.bleed(p.glow.astype(np.float64)[..., None], 16)[..., 0]
    k = p.size // out
    a = a.reshape(out, k, out, k).mean(axis=(1, 3))
    rgba = np.ones((out, out, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(a, 0, 1)[..., None]
    image = D.bake._new_image(f"{SLUG}-glow", out, False)
    image.pixels.foreach_set(rgba.ravel())
    return D.bake.save(image, os.path.join(TEXTURES, f"{SLUG}-glow.png"))


# --------------------------------------------------------------------------- building, finishing, export, pictures
def atlas():
    image = bpy.data.images.load(os.path.join(TEXTURES, f"{SLUG}-atlas.png"), check_existing=True)
    image.reload()
    return image


def build():
    thing = chair()
    a = thing.a
    groups = {f"{a.prefix}_{name}": list(pieces) for name, pieces in a.groups.items()}
    mat = bpy.data.materials.get("JamNova_ChairV4") or kit.atlas_material("JamNova_ChairV4", atlas())
    report = kit.build_objects(a.collection, groups, {}, uv="swatch", material=mat, materials={})
    bpy.context.view_layer.update()
    return sum(report.values())


def objects():
    return list(bpy.data.collections[f"JamNova_{SLUG}"].objects)


def finish(size=4096, out=2048, samples=32):
    thing = chair()
    p = jp.Painter(objects(), PREFIX, atlas(), size=size, scale=1.0, weights=WEIGHTS, samples=samples, margin=D.MARGIN)
    paint(p, thing)
    glow_mask(p, out)
    made = p.finish(TEXTURES, SLUG, out=out, split={"Light": ["Led*"], "Base": HARDWARE, "Seat": ["SeatPad", "SeatInsert", "WeltSeat"], "Back": ["BackPad", "Welt", "Grommet", "Slot"]}, collection=f"JamNova_{SLUG}-final")
    bpy.context.view_layer.update()
    return made, p


def final():
    return list(bpy.data.collections[f"JamNova_{SLUG}-final"].objects)


def export():
    path = os.path.join(common.ROOT, "assets", "generated", "blender", SLUG, f"{SLUG}.glb")
    return D.bake.export_glb(final(), path, tangents=False)


VIEWS = V3.VIEWS


def look(path, views=None, size=640, source=False, light="FLAT", per_row=3, radius=None, centre=None):
    import jamnova_session as jss
    views = views or VIEWS
    obs = objects() if source else final()
    pts = np.array([o.matrix_world @ Vector(cn) for o in obs for cn in o.bound_box])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    radius = radius or float(np.linalg.norm(hi - lo)) / 2 * 0.86
    scratch = os.path.join(os.path.dirname(path), "_shots")
    os.makedirs(scratch, exist_ok=True)
    got = jss._shots(obs, [d for _, d in views], "material", size, Vector(centre) if centre else (lo + hi) / 2, radius, scratch, light=light)
    rows = [got[i:i + per_row] for i in range(0, len(got), per_row)]
    return jss._sheet(rows, [[v[0] for v in views[i:i + per_row]] for i in range(0, len(views), per_row)], path)


def closes(out, source=False):
    """Close views: the upholstery and lights, the shoulders (version 3's fault), the seat, the
    rear panel, the mechanism and base."""
    look(f"{out}/chair-close.png", views=[("upholstery and lights", (-0.7, 1.2, 0.5)), ("seat and arm", (0.9, 1.0, 0.7))],
         radius=1.6, centre=(0.0, -0.2, 3.0), per_row=2, light="STUDIO", source=source)
    sh = tuple(BK.p(-0.95, 2.62, 0.35))
    look(f"{out}/chair-shoulder.png", views=[("shoulder, front", (-0.4, 1.0, 0.35)), ("shoulder, side", (-1.0, 0.5, 0.4)), ("shoulder, above", (-0.3, 0.6, 1.0))],
         radius=0.75, centre=sh, light="STUDIO", source=source)
    look(f"{out}/chair-close-2.png", views=[("rear panel", (0.45, -1.2, 0.35)), ("recline and arm mechanism", (1.3, -0.2, 0.15)), ("column and base", (0.8, 1.0, 0.45))],
         radius=1.25, centre=(0.55, -0.55, 1.7), light="STUDIO", source=source)


if __name__ == "__main__" and "--" in sys.argv:
    flags = sys.argv[sys.argv.index("--") + 1:]
    out = os.path.join(common.ROOT, "assets", "generated", "chair-v4-run")
    os.makedirs(out, exist_ok=True)
    t = time.time()
    tris = build()
    print(f"chair: source {tris} triangles, {len(objects())} parts, {time.time() - t:.0f}s", flush=True)
    if "--source" in flags:
        look(f"{out}/source.png", source=True, light="STUDIO")
        closes(out, source=True)
    else:
        fast = "--fast" in flags
        made, p = finish(size=1024 if fast else 4096, out=1024 if fast else 2048, samples=8 if fast else 32)
        print("chair: final " + ", ".join(f"{o.name} {D.triangles([o])}" for o in made) + f", {time.time() - t:.0f}s", flush=True)
        look(f"{out}/chair.png")
        look(f"{out}/chair-studio.png", light="STUDIO")
        closes(out)
        if "--inspect" in flags:
            import jamnova_inspect as ji
            r = ji.inspect(made)
            print(ji.text(r, SLUG), flush=True)
        if "--export" in flags:
            print(export(), flush=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(common.ROOT, "assets", "blender", f"{SLUG}.blend"))
