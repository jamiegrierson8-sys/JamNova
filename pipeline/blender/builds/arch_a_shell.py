"""Architectural study A, "The Clubhouse" (C82): the SHELL. A creator's den built by hand from big
lumber, as if a kid with a huge budget for timber and none for a carpenter built it.

This asset is the floor (wide warm planks on a slab with chunky honey sill beams at its open
edges), the two walls (wide teal planks with a jagged skyline, nailed in front of a dark core),
and the timber frame standing in front of them: leaning posts, massive top plates lapped over
each other with chamfered ends, knee braces, oversized pegs and a few giant bolts, patch boards,
the mustard skirting and post caps. The window, the door and the lean-to roof are the FIT
(`arch_a_fit`), drawn in the same coordinates; the openings they fill are cut here.

Coordinates (C82 common frame): studs, z up; origin on the floor's top at the middle of the open
front edge; floor x -14..14, y 0..24; back wall inside face y = 24, left wall inside face x = -14.
"""
import math
import random
import sys

from mathutils import Vector

import numpy as np

import props_v1 as H
from props_v1 import Frame, box, jp, kit, lathe, prism, rect

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "arch-study", "arch-a-shell-v1", "ARCHAS", 21.0
TEXTURE = 1024
HONEY, TEAL, MUSTARD, TOMATO, IRON, FLOOR, CORE, SKY, PATCH, ROOFT = (H.X[i] for i in range(10))

# ------------------------------------------------------------------ shared with the fit
BACK = Frame((0.0, 24.0, 0.0), (0, -1, 0))       # p(x, z, d): d out of the back wall into the room (-Y)
LEFT = Frame((-14.0, 0.0, 0.0), (1, 0, 0))       # p(y, z, d): d out of the left wall into the room (+X)
WIN_X, WIN_Z, WIN_TURN = -7.4, 9.2, 22.5 + 7.0   # the octagonal window: centre on the back wall, turn of its octagon (degrees)
WIN_HOLE = 4.05                                  # the hole cut through the wall (the fit's liner, 4.2 outside, covers its edge)
# the door's opening in the left wall, (y, z): crooked, its lintel falling towards the back
DOOR = [(7.4, 0.0), (14.6, 0.0), (14.85, 12.1), (7.1, 12.6)]
DOOR_HOLE = [(6.85, -0.6), (15.15, -0.6), (15.4, 12.65), (6.55, 13.15)]
CORE_HOLE = [(6.75, -0.7), (15.25, -0.7), (15.5, 12.75), (6.45, 13.25)]   # the core's, a little larger: its cut is not in the boards' plane
# the back wall's posts (x, y, lean dx at the top, width x, depth y, top z): the fit's roof plate sits on them
POSTS_BACK = [(-13.3, 23.6, 0.0, 2.2, 2.8, 21.6), (-1.95, 23.72, 1.4, 1.6, 2.35, 21.4), (14.0, 24.4, -1.4, 2.0, 3.3, 23.3)]
# the left wall's posts (x, y, lean dy at the top, width x, depth y, top z)
POSTS_LEFT = [(-14.6, 0.3, -1.1, 2.2, 2.2, 17.9), (-14.5, 18.0, 1.1, 1.7, 1.6, 17.5)]
PB, PL = (15.15, 16.05), (14.05, 15.1)           # the top plates' centre heights at their two ends (x -15.9..15.9; y -1.9..25.3)


def tilted(o, n, deg):
    """A drawing plane on a wall at o, looking out along n, its up turned deg from vertical within the wall."""
    a = math.radians(deg)
    side = (1, 0, 0) if abs(n[1]) > 0.5 else (0, 1, 0)
    return Frame(o, n, up=(side[0] * math.sin(a), side[1] * math.sin(a), math.cos(a)))


# patch boards over cracks: (plane, width, height, the crack's line in the plane, running out past the board)
PATCHES = [(tilted((-9.6, 24.0, 2.6), (0, -1, 0), -6), 4.6, 1.6,
            [(-2.8, 0.15), (-2.1, -0.2), (-1.0, 0.2), (0.2, -0.15), (1.3, 0.2), (2.3, -0.1), (2.8, 0.25), (3.45, -0.05)]),
           (tilted((-14.0, 20.6, 6.6), (1, 0, 0), 14), 1.6, 4.6,
            [(-0.1, -3.5), (0.15, -2.9), (-0.2, -2.0), (0.2, -0.8), (-0.15, 0.4), (0.2, 1.5), (-0.1, 2.4), (0.25, 2.9), (-0.05, 3.5)])]


def plate_back(x):
    return PB[0] + (PB[1] - PB[0]) * (x + 15.9) / 31.8


def plate_left(y):
    return PL[0] + (PL[1] - PL[0]) * (y + 1.9) / 27.2

WEIGHTS = {"Core*": 0.08, "Floor_Slab": 0.12, "Board*": 1.0, "Plank*": 1.0, "Post*": 0.7, "Plate*": 0.7, "Brace*": 0.7,
           "Sill*": 0.6, "Skirt*": 0.8, "Cap*": 0.6, "Patch*": 1.2, "Nail": 1.0, "Peg*": 1.2, "Bolt*": 1.2}
ATTACH = {"Desk": dict(at=(6.0, 24.0, 0.0), yaw=0.0, note="desk back edge on the wall; desk faces -Y")}
WITH = [dict(slug="desk-tier-05-v3", at=(6.0, 21.95, 0.0))]
INFO = dict(name="Architectural study A: the Clubhouse, shell", category="architecture study",
            notes="Placed with arch-a-fit-v1 at one pivot. Floor top at z = 0; the desk place x -1..13, y 16..24 is clear.")
VIEWS = [("third person", (0.42, -0.85, 0.48)), ("overview, front right", (1.0, -0.95, 0.85)), ("from the right", (1.6, -0.15, 0.45)),
         ("front", (0.0, -1.6, 0.55)), ("left wall", (1.4, -0.9, 0.5)), ("from above", (0.25, -0.45, 1.6))]
CENTRE, RADIUS = (0.0, 12.0, 9.0), 21.0


# ------------------------------------------------------------------ timber
def timber(p0, p1, w, h, up=(0, 0, 1), end=0.25, ends=(True, True)):
    """A square-sawn timber along the line p0 -> p1: w across, h in the `up` direction, each end
    chamfered all round by `end` (big lumber with its arrises knocked off at the cut)."""
    p0, p1 = Vector(p0), Vector(p1)
    n = p1 - p0
    length = n.length
    n.normalize()
    u = Vector(up) - Vector(up).dot(n) * n
    u.normalize()
    fr = Frame(tuple(p0), tuple(n), up=tuple(u))
    full, small = rect(0, 0, w, h), rect(0, 0, w - 2 * end, h - 2 * end)
    sections = [(small if ends[0] else full, 0.0), (full, end if ends[0] else 0.0)]
    sections += [(full, length - end if ends[1] else length), (small if ends[1] else full, length)]
    if not ends[0]:
        sections = sections[1:]
    if not ends[1]:
        sections = sections[:-1]
    return kit.loft(fr, sections)


def peg(fr, x, y, d, r=0.42, out=0.6, sides=8):
    """An oversized wooden peg driven through a joint, its head standing `out` proud of the face at depth d."""
    return lathe(fr, x, y, [(r, d - 0.3), (r, d + out - 0.08), (r * 0.7, d + out)], sides=sides)


def bolt(fr, x, y, d, r=0.44):
    """A giant bolt: a square washer and a hex head."""
    washer = prism(fr, [(x + r * 1.45 * math.cos(a), y + r * 1.45 * math.sin(a)) for a in (math.pi / 4 + k * math.pi / 2 for k in range(4))], d - 0.1, d + 0.12)
    head = lathe(fr, x, y, [(r, d + 0.05), (r, d + 0.34), (r * 0.78, d + 0.42)], sides=6)
    return washer, head


def board(fr, x0, x1, z0, h0, h1, d0, d1, peak=None):
    """A wide wall board standing in a wall's drawing plane, x0..x1 across, its top cut on a slant
    from h0 to h1 (or to a point at `peak`)."""
    top = [(x1, h1), (peak[0], peak[1]), (x0, h0)] if peak else [(x1, h1), (x0, h0)]
    return prism(fr, [(x0, z0), (x1, z0)] + top, d0, d1)


# ------------------------------------------------------------------ the asset
def make():
    c = H.Asset(MOD)
    rnd = random.Random(82)
    floor(c, rnd)
    walls(c, rnd)
    frame(c)
    trims(c)
    return c.done()


def floor(c, rnd):
    # the slab under everything, its top hidden under the planks
    c.add("Floor_Slab", kit.flat(CORE, 0.55), box(-15.8, 13.9, -0.25, 25.8, -1.45, -0.30, e=0.0))
    # chunky honey sill beams at the two open edges, crossing at the corner, ends chamfered
    honey = c.t(HONEY, 0.38, 0.62, top=0.08)
    c.add("Sill_Front", honey, timber((-16.6, -0.35, -1.02), (16.0, -0.35, -1.02), 1.3, 1.36, up=(0, 0, 1), end=0.3))
    c.add("Sill_Right", honey, timber((14.35, 26.4, -0.98), (14.35, -1.7, -0.98), 1.25, 1.16, up=(0, 0, 1), end=0.3))
    # wide planks along y: staggered butt joints, a little up and down, ragged front ends
    xs, x = [], -14.7
    while x < 13.8:
        w = rnd.uniform(2.15, 2.6)
        x1 = min(x + w, 13.85)
        if 13.85 - x1 < 1.2:
            x1 = 13.85
        xs.append((x, x1))
        x = x1 + 0.12
    for i, (x0, x1) in enumerate(xs):
        y0 = -rnd.uniform(0.36, 0.7)              # (clear of the slab's front face at -0.25)
        cuts = [y0]
        y = y0
        while True:
            y += rnd.uniform(7.5, 13.0) if len(cuts) > 1 else rnd.uniform(4.0, 12.0)
            if y > 22.0:
                break
            cuts.append(y)
        cuts.append(24.6)
        for k, (ya, yb) in enumerate(zip(cuts, cuts[1:])):
            top = (0.0, 0.07, 0.035)[(i + 2 * k) % 3]
            ya2 = ya + (0.12 if k else 0.0)
            c.add("Plank", kit.flat(FLOOR, rnd.choice((0.34, 0.45, 0.55, 0.65)) + rnd.uniform(-0.02, 0.02)), box(x0, x1, ya2, yb, -0.36, top, e=0.0))


def walls(c, rnd):
    teal = c.t(TEAL, 0.10, 0.86, top=0.06)
    # the dark cores the boards are nailed to (seen only between boards and from outside)
    c.add("Core_Back", kit.flat(CORE, 0.5), H.cut(box(-15.75, 13.8, 24.62, 25.7, -0.32, 17.2, e=0.0), prism(BACK, octagon(WIN_HOLE + 0.1, WIN_X, WIN_Z, WIN_TURN), -3.0, 1.0)))
    c.add("Core_Left", kit.flat(CORE, 0.5), H.cut(box(-15.6, -14.62, -0.5, 25.55, -0.33, 16.2, e=0.0), prism(LEFT, CORE_HOLE, -3.0, 1.0)))
    # back wall boards, left to right
    x = -14.6
    k = 0
    while x < 13.2:
        w = rnd.uniform(2.1, 2.9)
        x1 = min(x + w, 13.4)                                   # the last ends inside the leaning end post
        base = 18.2 + 1.3 * math.sin(k * 1.7) + rnd.uniform(-0.8, 1.1) + (1.8 if k in (3, 9) else 0.0)
        slant = rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.4)
        d1 = (0.0, 0.11, -0.06, 0.05)[k % 4]
        peak = ((x + x1) / 2, base + 1.2) if k in (5, 11) else None
        b = board(BACK, x, x1, -0.25, base - slant / 2, base + slant / 2, -0.66, d1, peak)
        if x1 > WIN_X - WIN_HOLE - 0.1 and x < WIN_X + WIN_HOLE + 0.1:
            b = H.cut(b, prism(BACK, octagon(WIN_HOLE, WIN_X, WIN_Z, WIN_TURN), -3.0, 1.0))
        c.add("Board_Back", teal, b)
        x, k = x1 + 0.14, k + 1
    # left wall boards, front to back
    y, k = -0.3, 0
    while y < 24.4:
        w = rnd.uniform(2.1, 2.9)
        y1 = min(y + w, 24.4)
        base = 16.5 + 0.1 * y + 1.0 * math.sin(k * 2.3) + rnd.uniform(-0.6, 0.9) + (1.6 if k == 6 else 0.0)
        slant = rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.4)
        d1 = (0.05, -0.06, 0.1, 0.0)[k % 4]
        peak = ((y + y1) / 2, base + 1.1) if k in (3, 9) else None
        b = board(LEFT, y, y1, -0.25, base - slant / 2, base + slant / 2, -0.66, d1, peak)
        if y1 > DOOR_HOLE[0][0] - 0.1 and y < DOOR_HOLE[2][0] + 0.1:
            b = H.cut(b, prism(LEFT, DOOR_HOLE, -3.0, 1.0))
        c.add("Board_Left", teal, b)
        y, k = y1 + 0.14, k + 1


def octagon(r, cx, cy, turn):
    return [(cx + r * math.cos(math.radians(turn) + k * math.pi / 4), cy + r * math.sin(math.radians(turn) + k * math.pi / 4)) for k in range(8)]


def post_at(post, z, axis=0):
    """Where a leaning post's centre is at height z (x for the back wall's posts, y for the left's)."""
    a, b, lean, w, d, top = post
    return (a if axis == 0 else b) + lean * (z + 0.3) / (top + 0.3)


def frame(c):
    honey = c.t(HONEY, 0.30, 0.78, top=0.16)
    iron = kit.flat(IRON, 0.45, top=0.15)
    pegc = c.t(HONEY, 0.45, 0.85)
    # posts, each leaning its own few degrees; the left wall's front one finishes the wall at the open front
    for x, y, lean, w, d, top in POSTS_BACK:
        c.add("Post", honey, timber((x, y, -0.3), (x + lean, y + 0.05, top), w, d, up=(0, 1, 0), end=0.28))
    for x, y, lean, w, d, top in POSTS_LEFT:
        c.add("Post", honey, timber((x, y, -0.3), (x - 0.05, y + lean, top), w, d, up=(0, 1, 0), end=0.3))
    # top plates, lapped over each other at the corner, both running past it, neither quite level
    c.add("Plate_Back", honey, timber((-15.9, 23.4, PB[0]), (15.9, 23.4, PB[1]), 1.4, 1.7, end=0.32))
    c.add("Plate_Left", honey, timber((-13.4, -1.9, PL[0]), (-13.4, 25.3, PL[1]), 1.4, 1.7, end=0.32))
    # knee braces from the posts up into the plates, a peg through every joint with a plate
    corner, mid, end = POSTS_BACK
    front, lmid = POSTS_LEFT
    for post, side, zf, run in ((mid, 1, 11.4, 3.3), (end, -1, 11.6, 3.3)):
        x0 = post_at(post, zf) + side * (post[3] / 2 - 0.25)
        x1 = x0 + side * run
        c.add("Brace", honey, timber((x0, 23.45, zf), (x1, 23.45, plate_back(x1) - 0.35), 0.95, 0.95, end=0.22))
        c.add("Peg", pegc, peg(BACK, x1 - side * 0.35, plate_back(x1), 1.3))
        c.add("Bolt", iron, *bolt(BACK, post_at(post, zf + 0.2), zf + 0.2, 24.0 - (post[1] - post[4] / 2)))
    for post, side, zf, run in ((corner, -1, 10.9, 2.3), (front, 1, 10.6, 3.0)):
        y0 = (post[1] + side * (post[4] / 2 - 0.25)) if post is corner else post_at(post, zf, 1) + side * (post[4] / 2 - 0.25)
        y1 = y0 + side * run
        c.add("Brace", honey, timber((-13.4, y0, zf), (-13.4, y1, plate_left(y1) - 0.35), 0.95, 0.95, end=0.22))
        c.add("Peg", pegc, peg(LEFT, y1 - side * 0.35, plate_left(y1), 1.3))
    c.add("Bolt", iron, *bolt(LEFT, post_at(front, 10.8, 1), 10.8, front[0] + front[3] / 2 + 14.0))
    for post in (corner, mid, end):
        x = post_at(post, plate_back(post[0]))
        c.add("Peg", pegc, peg(BACK, x, plate_back(x) + 0.15, 1.3))
    for post in (front, lmid):
        y = post_at(post, plate_left(post[1]), 1)
        c.add("Peg", pegc, peg(LEFT, y, plate_left(y) + 0.15, 1.3))
    # patch boards nailed on where something went wrong
    # two scrap boards nailed flat over cracks in the wall (the crack is painted, running out past both ends)
    for fr, w, h, crack in PATCHES:
        c.add("Patch_Bare", c.t(PATCH, 0.35, 0.75), prism(fr, rect(0, 0, w, h), -0.1, 0.22))
        for sx in (-1, 1):
            for sy in (-1, 1):
                c.add("Nail", kit.flat(IRON, 0.45, top=0.15), H.stud(fr, sx * (w / 2 - 0.35), sy * (h / 2 - 0.32), 0.17, 0.22, sides=6))
    c.add("Patch_Mustard", c.t(MUSTARD, 0.35, 0.7), prism(Frame((-14.0, 3.6, 5.2), (1, 0, 0), up=(0, math.sin(math.radians(-8)), math.cos(math.radians(-8)))),
                                                             rect(0, 0, 3.1, 0.95), -0.1, 0.3))


def trims(c):
    mustard = c.t(MUSTARD, 0.36, 0.62, top=0.12)
    # chunky skirting, each length a little out of true; none behind the desk
    for fr, a, b, tilt in [(LEFT, 1.45, 6.2, 0.10), (LEFT, 15.95, 22.15, -0.12), (BACK, -12.15, -2.8, 0.14)]:
        c.add("Skirt", mustard, prism(fr, [(a, -0.25), (b, -0.25), (b, 1.2 + tilt), (a, 1.2 - tilt)], -0.18, 0.5))
    # mustard caps on the left wall's posts
    for post, s in zip(POSTS_LEFT, (2.7, 2.2)):
        fr = Frame((post[0] - 0.05, post[1] + post[2], post[5] - 0.15), (0, 0, 1), up=(0, 1, 0))
        c.add("Cap", mustard, kit.loft(fr, [(rect(0, 0, s, s), 0.0), (rect(0, 0, s, s), 0.55), (rect(0, 0, s * 0.45, s * 0.45), 1.25)]))


# ------------------------------------------------------------------ paint
def paint(p, c):
    P = p.P
    x, y, z = P[..., 0], P[..., 1], P[..., 2]

    def part(*names):
        return H.part(p, *names)

    def put(mask, col):
        p.colour[mask] = np.clip(col, 0.0, 1.0)

    timber_ = part("Post", "Plate_*", "Brace", "Sill_*", "Peg")
    boards = part("Board_*")
    planks = part("Plank")
    # timber: broad, calm grain along each piece's length
    H.wood(p, timber_ & part("Post"), axis=2, seed=3, lines=0.9, strength=0.32)
    H.wood(p, part("Plate_Back", "Sill_Front"), axis=0, seed=4, lines=0.9, strength=0.32)
    H.wood(p, part("Plate_Left", "Sill_Right"), axis=1, seed=5, lines=0.9, strength=0.32)
    H.wood(p, part("Brace"), axis=2, seed=6, lines=0.9, strength=0.25)
    p.vary(timber_, 0.05, 2.0, seed=7, warm=0.05)
    # boards: painted teal, the grain showing faintly through, each board its own shade
    H.wood(p, boards, axis=2, seed=8, lines=0.6, strength=0.16)
    if boards.any():
        B = P[boards]
        board_id = np.where(np.abs(p.N[boards][:, 0]) > 0.5, np.floor(B[:, 1] / 2.2), np.floor(B[:, 0] / 2.2))
        shade_ = 1.0 + 0.07 * np.sin(board_id * 2.7)
        dark_floor = 0.72 + 0.28 * np.clip(B[:, 2] / 7.0, 0, 1)          # darker towards the floor: the dark anchor
        put(boards, p.colour[boards] * (shade_ * dark_floor)[:, None])
    # planks: warm, quiet grain along y; seams by geometry
    H.wood(p, planks, axis=1, seed=9, lines=0.55, strength=0.28)
    p.vary(planks, 0.04, 3.0, seed=10, warm=0.04)
    # the painted rug: a big octagon of teal with a mustard band, under the player
    rug = planks & (p.N[..., 2] > 0.5)
    if rug.any():
        R = P[rug]
        dx, dy = R[:, 0] + 2.6, R[:, 1] - 9.4
        a = math.radians(22.5)
        oct_r = np.max(np.stack([np.abs(dx * math.cos(a * k * 2) + dy * math.sin(a * k * 2)) for k in range(4)]), axis=0)
        col = p.colour[rug].copy()
        teal_paint = np.array([0.03, 0.42, 0.47]) * (0.9 + 0.2 * jp.noise(R, 1.5, 31))[:, None]
        band = (oct_r > 5.7) & (oct_r < 6.6)
        inner = oct_r <= 5.7
        sq1 = np.maximum(np.abs(dx), np.abs(dy))
        sq2 = np.maximum(np.abs(dx + dy), np.abs(dx - dy)) / math.sqrt(2)
        star = inner & ((sq1 < 2.2) | (sq2 < 2.2))                         # an eight-point star: two squares, one turned
        col[inner] = teal_paint[inner]
        col[band] = np.array([0.98, 0.68, 0.08]) * (0.92 + 0.16 * jp.noise(R[band], 1.2, 32))[:, None]
        col[star] = np.array([1.0, 0.77, 0.14])
        # worn where feet go: the paint thins towards the middle
        wear = np.clip(1.0 - oct_r / 6.0, 0, 1) * jp.noise(R, 0.5, 33)
        col = col * (1 - 0.15 * wear[:, None]) + p.colour[rug] * 0.15 * wear[:, None]
        put(rug, col)
    p.vary(part("Patch_*"), 0.05, 1.0, seed=11, warm=0.05)
    H.wood(p, part("Patch_Bare"), axis=0, seed=12, lines=1.4, strength=0.35)
    H.jobs(p, c, "colour")

    # light and shadow
    p.occlude(0.78, tint=(0.18, 0.22, 0.42), mask=p.mask)
    p.light(direction=(0.45, -0.35, 0.82), amount=0.30, sky=0.1, mask=p.mask)
    down = (p.N[..., 2] < -0.5) & (timber_ | part("Cap", "Patch_*"))
    p.tint(down, np.array([0.55, 0.42, 0.50]), 0.35)                         # the undersides of timbers in their own shade
    # sun catching the tops: the jagged board tops and the top faces of every timber
    up_ = p.N[..., 2] > 0.6
    warm = np.array([1.0, 0.86, 0.55])
    p.add(up_ & (boards | timber_ | part("Cap", "Skirt", "Patch_*")), warm, 0.16)
    p.edges(0.16, 0.45, mask=boards | timber_ | part("Cap", "Skirt", "Patch_*", "Sill_*"), colour=(1.0, 0.88, 0.6), up=0.8)
    p.edges(0.10, 0.20, mask=planks, colour=(1.0, 0.90, 0.70), up=0.9)
    # what the fit casts on the shell, painted by hand: under the roof, round the window and the door
    if boards.any():
        b = boards & (y > 23.0)
        roof_shadow = np.clip((P[b][:, 2] - 15.5) / 4.0, 0, 1)
        put(b, p.colour[b] * (1 - 0.35 * roof_shadow)[:, None])
    near_win = boards & (y > 23.0)
    if near_win.any():
        Q = P[near_win]
        r = np.hypot(Q[:, 0] - WIN_X, Q[:, 2] - WIN_Z)
        put(near_win, p.colour[near_win] * (1 - 0.35 * np.clip(1 - (r - 5.0) / 1.0, 0, 1) * (r > 4.9))[:, None])
    near_door = (boards | part("Skirt")) & (x < -13.0)
    if near_door.any():
        Q = P[near_door]
        dy_ = np.minimum(np.abs(Q[:, 1] - 6.0), np.abs(Q[:, 1] - 16.0))
        inside = (Q[:, 1] > 5.0) & (Q[:, 1] < 17.0) & (Q[:, 2] > 13.6)
        k = np.clip(1 - (dy_ - 0.0) / 1.0, 0, 1) * (Q[:, 2] < 14.5)
        k = np.maximum(k, inside * np.clip(1 - (Q[:, 2] - 14.2) / 1.0, 0, 1))
        put(near_door, p.colour[near_door] * (1 - 0.38 * k)[:, None])
    # the floor darker where it meets the walls, lighter in the middle of the room
    if planks.any():
        Q = P[planks]
        wall = np.minimum(Q[:, 0] + 14.0, 24.0 - Q[:, 1])
        k = 0.62 + 0.38 * np.clip(wall / 4.5, 0, 1) ** 0.8                     # occlusion along both walls
        bay = np.clip((Q[:, 0] + 1.5) / 1.5, 0, 1) * np.clip((13.5 - Q[:, 0]) / 1.5, 0, 1) * np.clip((Q[:, 1] - 15.5) / 2.5, 0, 1)
        k = k * (1 - 0.20 * bay)                                               # under the desk bay
        pool = np.exp(-((Q[:, 0] - 3.0) ** 2 + (Q[:, 1] - 1.0) ** 2) / (2 * 9.0 ** 2))
        k = k * (0.92 + 0.30 * pool)                                           # a broad pool of light towards the open front
        k = k * np.where(np.abs(p.N[planks][:, 2]) < 0.5, 0.62, 1.0)           # plank edges dark: deep gaps
        put(planks, p.colour[planks] * k[:, None])
    # the cracks under the patch boards, and the patches' shadow on the boards
    for fr, w, h, crack in PATCHES:
        m = boards & p.facing(tuple(fr.n), 0.7)
        if not m.any():
            continue
        D = P[m] - np.array(fr.o)
        u, v = D @ np.array(fr.r), D @ np.array(fr.u)
        dist = np.full(u.shape, 1e9)
        for (ax, ay), (bx, by) in zip(crack, crack[1:]):
            ex, ey = bx - ax, by - ay
            t = np.clip(((u - ax) * ex + (v - ay) * ey) / (ex * ex + ey * ey), 0, 1)
            dist = np.minimum(dist, np.hypot(u - ax - t * ex, v - ay - t * ey))
        out = np.hypot(np.maximum(np.abs(u) - w / 2, 0), np.maximum(np.abs(v) - h / 2, 0))
        col = p.colour[m] * (1 - 0.5 * np.clip(1 - out / 0.5, 0, 1) * (out > 0))[:, None]
        col[dist < 0.2] = np.array([0.03, 0.07, 0.09])
        col[(dist >= 0.2) & (dist < 0.36)] *= 0.55
        put(m, col)
    # iron: dark, a cold catch on the top edge
    iron = part("Bolt", "Nail")
    p.edges(0.06, 0.4, mask=iron, colour=(0.75, 0.8, 0.9))
    H.jobs(p, c, "lit")
