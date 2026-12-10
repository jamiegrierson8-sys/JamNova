"""The converted garage (C83): its cheap storage. A boltless grey steel shelving unit along the right
wall, its shelves bowed under what they hold (a mop bucket, a tin of green-screen paint, the
Christmas box, a box of cables with an extension lead hanging out, two hundred unsold shirts, a box
for trophies there are none of), and a stack of three boxes against the garage door, the top one
"DO NOT CRUSH" and crushed. Boxes are cheap faceted shapes; every label is painted.

Room coordinates shared by every asset of the room (one pivot): origin on the floor's top at the
middle of the front wall's inside face; the right wall's inside face is x = 13; the garage door's
leaf stands at y 23.0 (its panels to 22.9).
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, box, chamfer, jp, lathe, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-storage-v1", "GARST", 8.0
TEXTURE = 1024
POST, DECK, CARD, CARD_OLD, TIN, BUCKET, SHIRT, LEAD, BLACK, PAPER, LIME, TAPE = (H.X[i] for i in range(12))

# ----------------------------------------------------------------- the plan
UX = (10.5, 12.62)              # the unit's front (toward the room) and back (clear of the skirting, 0.3 proud of x = 13)
DXC = -0.27                     # what stands on it, drawn for a unit 0.27 further back, moved forward with it
UY = (2.6, 8.9)                 # its ends
SHELVES = (0.45, 2.55, 4.65, 6.75)
SAG = (0.02, 0.13, 0.08, 0.0)   # how far each shelf bows at its middle
TOP = 6.85                      # the posts' tops
PW, PT = 0.3, 0.06              # post flange width and thickness

FRONT = Frame((0, 0, 0), (0, -1, 0))      # p(x, z, d) with d = -y
SIDE = Frame((0, 0, 0), (1, 0, 0))        # p(y, z, d) with d = x
ROOM = Frame((0, 0, 0), (-1, 0, 0))       # p(-y, z, d) with d = -x: the unit's front, as the room sees it

WEIGHTS = {"Box_*": 1.3, "Flap*": 0.8, "Post*": 0.6, "Beam*": 0.7, "Deck*": 0.6, "Foot": 0.3, "Bucket*": 1.0,
           "Tin*": 1.2, "Shirt": 1.5, "Lead*": 0.8, "Plug": 0.6}
INFO = dict(name="Garage storage (converted garage)", category="furniture",
            notes="Boltless shelving on the right wall and a stack of boxes against the garage door, starter garage room "
                  "(C83). Room coordinates, same pivot as garage-shell-v1.")
WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
CENTRE, RADIUS = (1.0, 12.5, 4.0), 14.5
VIEWS = [("gameplay camera", (4.0, -19.2, 5.0)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("shelves, from the room", (-1.0, -0.35, 0.3)), ("boxes, from the room", (0.35, -1.0, 0.35)),
         ("from above", (0.2, -0.4, 1.6))]


def bx(x0, x1, y0, y1, z0, z1, w=0.0, where=None):
    b = box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)
    return chamfer(b, width=w, where=where) if w else b


def sag(y, k):
    """How far shelf k has dropped at y: nothing at the posts, SAG[k] in the middle."""
    t = (y - (UY[0] + UY[1]) / 2) / ((UY[1] - UY[0]) / 2)
    return SAG[k] * max(0.0, 1.0 - t * t)


def bowed(z0, z1, k, x0, x1, ya=None, yb=None, n=8):
    """A bar or plate running along y (from ya to yb) between the posts, bowed by shelf k's load."""
    ya, yb = UY[0] if ya is None else ya, UY[1] if yb is None else yb
    ys = [ya + (yb - ya) * i / n for i in range(n + 1)]
    o = [(y, z1 - sag(y, k)) for y in ys] + [(y, z0 - sag(y, k)) for y in reversed(ys)]
    return prism(SIDE, H.ccw(o), x0, x1)


def sweep3(profile, path):
    """A closed tube along a 3D path: a cable."""
    import bmesh
    from mathutils import Vector
    bm = bmesh.new()
    pts = [Vector(p) for p in path]
    rings = []
    a = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if a is None:                                   # the first frame, then carried along without twisting
            ref = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
            a = t.cross(ref).normalized()
        else:
            a = (a - t * a.dot(t)).normalized()
        b = t.cross(a).normalized()
        rings.append([bm.verts.new(p + a * s + b * u) for s, u in profile])
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    k = len(profile)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    return H.kit.solid(bm)


def carton(x0, x1, y0, y1, z0, z1, turn=0.0, crush=None, toward=(-1, 0)):
    """A cardboard box: a block, turned `turn` degrees about its middle, its edges lightly broken.
    `crush` = (drop, bulge): the top sinks by `drop` on the side `toward` points to, and the sides bow out by `bulge`."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hd = (x1 - x0) / 2, (y1 - y0) / 2
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))

    def outline(grow=0.0, lean=0.0):
        pts = [(-hw - grow, -hd - grow), (hw + grow, -hd - grow), (hw + grow, hd + grow), (-hw - grow, hd + grow)]
        return [(cx + lean + a * c - b * s, cy + a * s + b * c) for a, b in pts]
    if not crush:
        bm = H.kit.loft(H.UP, [(outline(), z0), (outline(), z1)])
        return chamfer(bm, width=0.05)
    drop, bulge = crush
    import bmesh
    from mathutils import Vector
    bm = H.kit.loft(H.UP, [(outline(), z0), (outline(bulge, 0.04), z0 + (z1 - z0) * 0.5), (outline(0.0, 0.08), z1)])
    for v in bm.verts:
        if v.co.z > z1 - 1e-4:
            along = (v.co.x - cx) * toward[0] + (v.co.y - cy) * toward[1]
            t = 0.5 + along / (2 * max(hw, hd))          # 1 on the side it is crushed toward
            v.co.z -= drop * t + 0.05 * (1.0 if v.co.x > cx else 0.0)
    bm.normal_update()
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3 and not _planar(f)])
    return H.kit.solid(bm)


def _planar(f):
    n = f.normal
    p0 = f.verts[0].co
    return all(abs((v.co - p0).dot(n)) < 1e-4 for v in f.verts)


def flap(fr, hinge, out, length, d0, d1, t=0.035):
    """A cardboard flap hinged along an edge, standing open: a thin band in a drawing plane."""
    (a, b), (u, v) = hinge, out
    return prism(fr, H.ccw(H.band([(a, b), (a + u * length, b + v * length)], t)), d0, d1)


def make():
    c = H.Asset(MOD)
    shelving(c)
    contents(c)
    stack(c)
    return c.done()


# --------------------------------------------------------------------------- the shelving unit
def shelving(c):
    post = c.t(POST, 0.4, 0.8)
    deck = c.t(DECK, 0.45, 0.85)
    x0, x1 = UX
    y0, y1 = UY
    # four angle posts, their flanges on the outside faces, a black plastic foot under each
    for px, sx in ((x0, 1), (x1, -1)):
        for py, sy in ((y0, 1), (y1, -1)):
            o = [(px, py), (px + sx * PW, py), (px + sx * PW, py + sy * PT), (px + sx * PT, py + sy * PT),
                 (px + sx * PT, py + sy * PW), (px, py + sy * PW)]
            c.add("Post", post, prism(H.UP, H.ccw(o), 0.06, TOP))
            c.add("Foot", c.t(BLACK, 0.3, 0.5), bx(px - sx * 0.04, px + sx * (PW + 0.04), py - sy * 0.04, py + sy * (PW + 0.04), 0.0, 0.08))
    # four shelves: long beams front and back (bowed), short beams at the ends, all inside the posts'
    # angles, and a deck sunk a little below the beams' tops
    for k, z in enumerate(SHELVES):
        c.add("Beam", post, bowed(z - 0.26, z, k, x0 + PT + 0.01, x0 + PT + 0.08, y0 + 0.03, y1 - 0.03))
        c.add("Beam", post, bowed(z - 0.26, z, k, x1 - PT - 0.08, x1 - PT - 0.01, y0 + 0.03, y1 - 0.03))
        for yy, sy in ((y0, 1), (y1, -1)):
            a, b = sorted((yy + sy * (PT + 0.01), yy + sy * (PT + 0.08)))
            c.add("Beam", post, bx(x0 + 0.03, x1 - 0.03, a, b, z - 0.29, z - 0.03))
        c.add("Deck", deck, bowed(z - 0.2, z - 0.04, k, x0 + 0.15, x1 - 0.15, y0 + 0.15, y1 - 0.15))


def on(k, y):
    """The top of shelf k's deck at y."""
    return SHELVES[k] - 0.04 - sag(y, k)


# --------------------------------------------------------------------------- what is on it
def contents(c):
    def add(name, paint, bm):
        for v in bm.verts:
            v.co.x += DXC
        c.add(name, paint, bm)

    x0, x1 = UX
    # shelf 1: the mop bucket (its mop is the studio light) and a tin of green-screen paint
    bz = on(0, 3.75) - 0.02
    add("Bucket", c.t(BUCKET, 0.35, 0.85), lathe(H.UP, 11.75, 3.75, [(0.5, bz), (0.66, bz + 1.0), (0.6, bz + 1.0), (0.46, bz + 0.12)], sides=8))
    rim = bz + 0.97
    hand = []
    for a in range(0, 181, 30):                       # the handle, flopped over toward the room
        h = 0.5 * math.sin(math.radians(a))
        hand.append((11.75 - h * 0.85, 3.75 + 0.64 * math.cos(math.radians(a)), rim + h * 0.5))
    add("Bucket_Handle", c.t(POST, 0.3, 0.5), sweep3([(-0.03, -0.03), (0.03, -0.03), (0.03, 0.03), (-0.03, 0.03)], hand))
    tz = on(0, 5.4) - 0.02
    add("Tin", c.t(TIN, 0.35, 0.85), lathe(H.UP, 11.65, 5.4, [(0.4, tz), (0.42, tz + 0.06), (0.42, tz + 0.62), (0.44, tz + 0.66), (0.4, tz + 0.7)], sides=8))
    add("Tin_Lid", c.t(LIME, 0.45, 0.8), lathe(H.UP, 11.65, 5.4, [(0.36, tz + 0.68), (0.36, tz + 0.74)], sides=8))
    # shelf 2: the Christmas box with its flaps up, and the cables box with an extension lead hanging out
    z = on(1, 4.3) - 0.03
    add("Box_Xmas", c.t(CARD, 0.45, 0.8), carton(11.03, 12.72, 3.0, 5.55, z, z + 1.25, turn=-2.0))
    for hinge, out, d0, d1 in (((11.06, z + 1.25), (-0.55, 0.84), -5.5, -3.06), ((12.67, z + 1.25), (0.35, 0.94), -5.5, -3.06)):
        add("Flap", c.t(CARD, 0.5, 0.85), flap(FRONT, hinge, out, 0.62, d0, d1))
    z = on(1, 7.2) - 0.03
    add("Box_Cables", c.t(CARD_OLD, 0.45, 0.8), carton(11.0, 12.62, 5.85, 8.55, z, z + 1.4, turn=1.5))
    top = z + 1.4
    lead = [(11.6, 7.45, top - 0.2), (11.25, 7.48, top + 0.1), (10.86, 7.5, top + 0.02), (10.6, 7.55, top - 0.5),
            (10.55, 7.65, 2.3), (10.6, 7.9, 1.7), (10.64, 8.1, 2.15), (10.68, 8.22, 3.2), (10.85, 8.3, top - 0.05),
            (11.2, 8.3, top + 0.08), (11.55, 8.25, top - 0.2)]
    sides = [(0.06 * math.cos(a), 0.06 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]
    add("Lead", c.t(LEAD, 0.4, 0.85), sweep3(sides, lead))
    # shelf 3: two hundred shirts, one of them on top
    z = on(2, 4.3) - 0.03
    add("Box_Merch", c.t(CARD, 0.45, 0.8), carton(10.95, 12.75, 3.0, 5.7, z, z + 1.0, turn=0.0))
    sz = z + 1.0
    add("Shirt", c.t(SHIRT, 0.45, 0.85), chamfer(bx(10.85, 11.95, 3.85, 4.95, sz - 0.02, sz + 0.16), width=0.05))
    # the top shelf: the box for the trophies
    z = on(3, 6.6) - 0.02
    add("Box_Trophies", c.t(CARD_OLD, 0.5, 0.85), carton(11.05, 12.7, 5.5, 7.6, z, z + 1.0, turn=-3.0))


# --------------------------------------------------------------------------- the stack by the door
def stack(c):
    c.add("Box_Mum", c.t(CARD_OLD, 0.4, 0.75), carton(-10.45, -7.4, 21.1, 22.8, 0.0, 1.9))
    c.add("Box_Eggs", c.t(CARD, 0.45, 0.8), carton(-10.15, -7.75, 21.25, 22.7, 1.88, 3.35, turn=4.0))
    # its flaps open toward the wall and the left, out of the way of the box on top
    c.add("Flap", c.t(CARD, 0.5, 0.85), flap(FRONT, (-10.1, 3.35), (-0.55, 0.84), 0.6, -22.55, -21.4))
    c.add("Flap", c.t(CARD, 0.5, 0.85), flap(SIDE, (22.6, 3.35), (0.28, 0.96), 0.55, -9.9, -8.0))
    c.add("Box_Crush", c.t(CARD, 0.5, 0.85), carton(-9.55, -7.95, 21.35, 22.45, 3.33, 4.5, turn=-6.0, crush=(0.45, 0.12), toward=(0, -1)))


# --------------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N
    x, y, z = P[..., 0], P[..., 1], P[..., 2]

    def part(*names):
        return H.part(p, *names)

    # ---- steel: calm, a little lighter high; the posts' keyhole slots
    steel = part("Post", "Beam", "Deck")
    p.vary(steel, 0.03, 1.5, seed=3)
    # the posts' slots: short and narrow, down the middle of each flange's outer face
    posts = part("Post")
    if posts.any():
        slot = np.zeros(posts.shape, dtype=bool)
        rung = np.abs(((z + 0.1) % 0.5) - 0.25) < 0.1
        for px, sx in ((UX[0], 1), (UX[1], -1)):
            for py, sy in ((UY[0], 1), (UY[1], -1)):
                near = (np.abs(x - (px + sx * PW / 2)) < PW) & (np.abs(y - (py + sy * PW / 2)) < PW)
                a = near & (np.abs(N[..., 0]) > 0.7) & (np.abs(y - (py + sy * PW * 0.55)) < 0.035)
                b = near & (np.abs(N[..., 1]) > 0.7) & (np.abs(x - (px + sx * PW * 0.55)) < 0.035)
                slot |= a | b
        slot &= posts & rung
        p.colour[slot] = p.colour[slot] * 0.55
    # ---- cardboard: each box its own value, soft patches, tape across the tops
    boxes = part("Box_*", "Flap")
    p.vary(boxes, 0.05, 0.5, seed=8, warm=0.04)
    tops = boxes & (N[..., 2] > 0.7)
    for name, axis in (("Box_Xmas", None), ("Box_Cables", 0), ("Box_Merch", 0), ("Box_Trophies", 0), ("Box_Mum", 0), ("Box_Eggs", None), ("Box_Crush", 1)):
        m = part(name)
        if not m.any() or axis is None:
            continue
        Q = P[m]
        mid = np.median(Q[:, 1 - axis]) if axis in (0, 1) else 0
        band = np.abs(P[..., 1 - axis] - mid) < 0.22
        strip = m & band & ((N[..., 2] > 0.7) | (np.abs(N[..., axis]) > 0.7) & (z > np.max(Q[:, 2]) - 0.35))
        p.tint(strip, np.array([0.86, 0.72, 0.5]), 0.6)
        p.add(strip, np.array([1.0, 0.95, 0.8]), 0.18)
    # ---- the paint tin: lime run down its side from the lid
    tin = part("Tin")
    if tin.any():
        Q = P[tin]
        a = np.arctan2(Q[:, 1] - 5.4, Q[:, 0] - (11.65 + DXC))
        tz = np.max(Q[:, 2])
        run = (np.abs(a - math.pi) < 0.32) & (Q[:, 2] > tz - 0.15 - 0.4 * np.clip(1 - np.abs(a - math.pi) / 0.32, 0, 1))
        run |= (np.abs(a - 2.6) < 0.12) & (Q[:, 2] > tz - 0.3)
        col = p.colour[tin]
        col[run] = np.array([0.48, 0.83, 0.29])
        p.colour[tin] = col
    # ---- labels: marker on the boxes, the tin's label, the shirt's print
    H.jobs(p, c, "colour")
    room = N[..., 0] < -0.9
    p.decal(part("Box_Xmas") & room, ROOM, -4.27, on(1, 4.3) + 0.6, 2.2, 0.95, c.art("xmas"), turn=0)
    p.decal(part("Box_Cables") & room, ROOM, -6.65, on(1, 7.2) + 0.62, 1.55, 0.68, c.art("cables"))
    p.decal(part("Box_Merch") & room, ROOM, -4.35, on(2, 4.3) + 0.5, 2.2, 1.0, c.art("merch"))
    p.decal(part("Box_Trophies") & room, ROOM, -6.55, on(3, 6.6) + 0.5, 1.95, 0.85, c.art("trophies"), turn=0)
    p.decal(part("Tin") & (N[..., 0] < -0.3), ROOM, -5.4, on(0, 5.4) + 0.33, 0.8, 0.42, c.art("tin"))
    p.decal(part("Shirt") & (N[..., 2] > 0.8), H.UP, 11.4 + DXC, 4.4, 0.95, 0.95, c.art("shirt"), turn=90)
    front = N[..., 1] < -0.85
    p.decal(part("Box_Mum") & front, FRONT, -8.92, 1.0, 2.8, 1.3, c.art("mum"))
    p.decal(part("Box_Eggs") & (N[..., 1] < -0.6), FRONT, -8.95, 2.62, 2.2, 1.05, c.art("eggs"), turn=4.0)
    p.decal(part("Box_Crush") & (N[..., 1] < -0.4), FRONT, -8.75, 3.78, 1.45, 0.6, c.art("crush"), turn=-6.0)

    # ---- light and shadow: soft, warm-neutral; lighter high, darker low
    p.occlude(0.45, tint=(0.46, 0.38, 0.36), gamma=1.0)
    p.light(direction=(-0.35, -0.55, 0.76), amount=0.16, sky=0.1)
    p.edges(0.025, 0.1, mask=part("Beam", "Post"), colour=(0.9, 0.94, 1.0), up=0.8)
    # under each shelf: the deck's shadow on what stands below
    shelved = part("Bucket*", "Tin*", "Box_Xmas", "Box_Cables", "Box_Merch", "Box_Trophies", "Shirt", "Lead")
    if shelved.any():
        Q = P[shelved]
        k = np.ones(len(Q))
        for zs in SHELVES[1:]:
            below = (Q[:, 2] < zs) & (Q[:, 2] > zs - 0.9)
            k *= 1 - 0.22 * below * np.exp(-(zs - Q[:, 2]) / 0.35)
        p.colour[shelved] = p.colour[shelved] * k[:, None]
