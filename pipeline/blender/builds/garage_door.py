"""The converted garage (C83): the room's SIGNATURE, its garage door. A chunky pine frame round the
opening in the back wall, the closed sectional door in it (four sections of stepped panels, a row
of windows in the top one with one pane replaced by taped cardboard, a dent, a handle, a rubber
seal and a rolled towel as a draught excluder, a note that says it is never opened), and its
mechanism in dark-grey steel: tracks curving up under the tie beams, a torsion spring over the
header, and the electric opener hung from the tie beam with its rail and red release cord.

Room coordinates shared by every asset of the room (one pivot): origin on the floor's top at the
middle of the front wall's inside face; the back wall's inside face is y = 24; the opening is
x -11..3, z 0..10; tie beams at y = 12 and 18, underside z = 11.4.
"""
import math
import sys

import numpy as np

import props_v1 as H
from props_v1 import Frame, box, chamfer, jp, lathe, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-door-v1", "GARDR", 12.0
TEXTURE = 1024
PINE, DOOR, STEEL, RUBBER, PLASTIC, RED, TOWEL, CARD, PAPER, SKY, OUTSIDE, BRIGHT = (H.X[i] for i in range(12))

# ----------------------------------------------------------------- the plan
WALL = 24.0                               # the back wall's inside face
OPEN = (-11.0, 3.0, 10.0)                 # the opening: x from, x to, head
JAMB_W, JAMB_Y = 1.5, 23.3                # jamb width, its front face (0.7 proud)
HEAD_Y, HEAD_Z = 23.15, 11.55             # the header's front face and top
DOOR_X = (-11.15, 3.15)                   # the leaf, overlapping the jambs a little
DOOR_Y = (23.0, 23.28)                    # its front and back faces
SECTIONS = (0.14, 2.6, 5.07, 7.53, 10.0)  # the four sections' joints
COLS = (-9.22, -5.74, -2.26, 1.22)        # panel centres across the leaf
PANEL_W = 3.0
TRACK_Y, TRACK_R, TRACK_Z = 23.1, 1.3, 10.6   # vertical track centre (y), the curve's radius, horizontal centre (z)
TRACK_END = 13.0
TRACKS_X = (-11.38, 3.38)                 # the tracks' centres
SHAFT = (22.75, 10.85)                    # the torsion shaft (y, z)
CX = -4.0                                 # the door's centre line (the opener's)
CARRIAGE_Y = 21.65
BEAM_Z = 13.4                             # the tie beams' underside (the eaves raised two studs)
CORD_Z = 7.0

FRONT = Frame((0, 0, 0), (0, -1, 0))      # p(x, z, d) with d = -y
SIDE = Frame((0, 0, 0), (1, 0, 0))        # p(y, z, d) with d = x

WEIGHTS = {"Leaf": 1.0, "Panel*": 1.0, "Win*": 1.2, "Pane*": 1.4, "Card*": 2.2, "Note*": 3.0,
           "Jamb*": 0.9, "Head*": 0.9, "Cap*": 0.8, "Track*": 0.7, "Spring*": 0.6, "Opener*": 1.2, "Hanger": 0.6, "Strap": 0.6,
           "Lens": 1.0, "Towel*": 1.1, "Cord*": 1.0, "Handle*": 1.0}
INFO = dict(name="Garage door (converted garage)", category="architecture",
            notes="Back-wall garage door, frame and mechanism of the starter garage room (C83). Room coordinates, "
                  "same pivot as garage-shell-v1.")
WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
CENTRE, RADIUS = (-4.0, 18.5, 6.0), 11.5
VIEWS = [("gameplay camera", (4.0, -19.2, 5.0)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("door, square on", (0.0, -1.0, 0.08)), ("mechanism, from below left", (-0.55, -0.6, -0.35)),
         ("side", (1.0, -0.1, 0.15))]


def bx(x0, x1, y0, y1, z0, z1, w=0.0, where=None):
    b = box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)
    return chamfer(b, width=w, where=where) if w else b


def front_plate(x0, x1, z0, z1, y_front, y_back, w=0.0):
    """A plate in the door's plane: front face at y_front (toward the room), back at y_back."""
    b = prism(FRONT, H.rect((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0), -y_back, -y_front)
    return chamfer(b, width=w, where=H.at(FRONT, -y_front)) if w else b


def side_band(points, width, x0, x1):
    return prism(SIDE, H.ccw(H.band(points, width)), x0, x1)


def sweep(profile, path):
    """A closed tube: `profile` [(s, t)] (s along +x, t along the path's normal in the y-z plane)
    carried along `path` [(y, z)] at x = 0, then capped. The normal is the tangent turned toward
    the room: up the wall it points -y, along the ceiling it points down."""
    import bmesh
    from mathutils import Vector
    bm = bmesh.new()
    rings = []
    for i, (y, z) in enumerate(path):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, len(path) - 1)]
        ty, tz = b[0] - a[0], b[1] - a[1]
        n = math.hypot(ty, tz)
        ty, tz = ty / n, tz / n
        ny, nz = -tz, ty
        rings.append([bm.verts.new(Vector((s, y + t * ny, z + t * nz))) for s, t in profile])
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    k = len(profile)
    for a, b in zip(rings, rings[1:]):
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((a[i], a[j], b[j], b[i]))
    return H.kit.solid(bm)


def moved(bm, dx=0.0, dy=0.0, dz=0.0):
    for v in bm.verts:
        v.co.x += dx
        v.co.y += dy
        v.co.z += dz
    return bm


def turned(bm, angle, cx, cz):
    """Rotate about an axis along y through (cx, cz): a sheet taped on a little crooked."""
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    for v in bm.verts:
        x, z = v.co.x - cx, v.co.z - cz
        v.co.x, v.co.z = cx + x * c - z * s, cz + x * s + z * c
    return bm


def make():
    c = H.Asset(MOD)
    frame(c)
    leaf(c)
    mechanism(c)
    opener(c)
    floor_things(c)
    return c.done()


# --------------------------------------------------------------------------- the pine frame
def frame(c):
    pine = c.t(PINE, 0.45, 0.85)
    x0, x1, head = OPEN
    for name, (a, b) in (("Jamb_L", (x0 - JAMB_W, x0)), ("Jamb_R", (x1, x1 + JAMB_W))):
        j = bx(a, b, JAMB_Y, WALL, 0.0, head)
        c.add(name, pine, chamfer(j, width=0.12, where=lambda e: _vertical_front(e, JAMB_Y)))
    # the header: deeper than the jambs, its ends running past them and cut back underneath
    o = [(x0 - JAMB_W - 0.4, head + 0.42), (x0 - JAMB_W, head), (x1 + JAMB_W, head),
         (x1 + JAMB_W + 0.4, head + 0.42), (x1 + JAMB_W + 0.4, HEAD_Z), (x0 - JAMB_W - 0.4, HEAD_Z)]
    hd = prism(FRONT, H.ccw(o), -WALL, -HEAD_Y)
    c.add("Head", pine, chamfer(hd, width=0.1, where=H.at(FRONT, -HEAD_Y)))
    # a cap board on the header, standing further out: the frame's crown
    cap = bx(x0 - JAMB_W - 0.46, x1 + JAMB_W + 0.46, HEAD_Y - 0.28, WALL - 0.04, HEAD_Z - 0.02, HEAD_Z + 0.24)
    c.add("Cap", c.t(PINE, 0.6, 0.95), chamfer(cap, width=0.07, where=lambda e: all(v.co.z > HEAD_Z + 0.2 or v.co.y < HEAD_Y - 0.2 for v in e.verts) and any(v.co.y < HEAD_Y - 0.2 for v in e.verts)))
    # coach bolts through the jambs (two on each track bracket) and four on the header
    bolt = c.t(BRIGHT, 0.3, 0.6)
    for xc in TRACKS_X:
        jc = x0 - JAMB_W / 2 if xc < 0 else x1 + JAMB_W / 2
        for z in (1.4, 5.0, 8.6):
            for dz in (-0.17, 0.17):
                c.add("Bolt", bolt, prism(FRONT, H.ngon(jc + (-0.25 if xc < 0 else 0.25), z + dz, 0.08, 6), -(JAMB_Y + 0.02), -(JAMB_Y - 0.1)))
    for xb in (x0 - 0.6, -7.5, -0.5, x1 + 0.6):
        c.add("Bolt", bolt, prism(FRONT, H.ngon(xb, head + 1.05, 0.1, 6), -(HEAD_Y + 0.02), -(HEAD_Y - 0.08)))


def _vertical_front(e, y):
    a, b = (v.co for v in e.verts)
    return abs(a.y - y) < 1e-4 and abs(b.y - y) < 1e-4 and abs(a.x - b.x) < 1e-4


# --------------------------------------------------------------------------- the leaf
def leaf(c):
    door = c.t(DOOR, 0.5, 0.92)
    y0, y1 = DOOR_Y
    # one slab from a side profile: a V where each section meets the next
    o = [(y0, SECTIONS[0])]
    for z in SECTIONS[1:-1]:
        o += [(y0, z - 0.1), (y0 + 0.08, z), (y0, z + 0.1)]
    o += [(y0, SECTIONS[-1]), (y1, SECTIONS[-1]), (y1, SECTIONS[0])]
    c.add("Leaf", door, prism(SIDE, H.ccw(o), *DOOR_X))
    # the stepped panels: four to a section in the lower three, raised and bevelled
    for k in range(3):
        z0, z1 = SECTIONS[k] + 0.4, SECTIONS[k + 1] - 0.4
        for i, xc in enumerate(COLS):
            c.add(f"Panel_{k}{i}", door, front_plate(xc - PANEL_W / 2, xc + PANEL_W / 2, z0, z1, y0 - 0.1, y0 + 0.03, w=0.07))
    # the top section: a row of windows, each a raised surround round a sunk pane
    z0, z1 = SECTIONS[3] + 0.62, SECTIONS[4] - 0.55
    for i, xc in enumerate(COLS):
        w, h = PANEL_W - 0.2, z1 - z0
        outer = H.rect(xc, (z0 + z1) / 2, w, h)
        inner = H.rect(xc, (z0 + z1) / 2, w - 0.36, h - 0.34)
        ring = H.ring(FRONT, H.ccw(outer), H.ccw(inner), -(y0 + 0.03), -(y0 - 0.1))
        c.add(f"Win_{i}", door, ring)
        c.add(f"Pane_{i}", c.t(SKY, 0.3, 0.9), front_plate(xc - (w - 0.3) / 2, xc + (w - 0.3) / 2, z0 + 0.15, z1 - 0.15, y0 - 0.03, y0 + 0.02))
    # the cardboard where the fourth pane was: bigger than the hole, taped on a little crooked
    xc, zc = COLS[3], (z0 + z1) / 2
    cb = front_plate(xc - 1.52, xc + 1.38, zc - 0.66, zc + 0.6, y0 - 0.155, y0 - 0.095)
    c.add("Card", c.t(CARD, 0.5, 0.8), turned(cb, -3.5, xc, zc))
    # the note: "never opened"
    nc = (COLS[2], 6.32)
    note = front_plate(nc[0] - 0.85, nc[0] + 0.85, nc[1] - 0.62, nc[1] + 0.62, y0 - 0.145, y0 - 0.095)
    c.add("Note", c.t(PAPER, 0.6, 0.9), turned(note, 2.5, *nc))
    # the handle: a grab bar on two posts in the bottom section, on the centre line
    hz0, hz1 = 0.95, 1.95
    steel = c.t(STEEL, 0.35, 0.7)
    for z in (hz0, hz1):
        c.add("Handle", steel, front_plate(CX - 0.07, CX + 0.07, z - 0.07, z + 0.07, y0 - 0.26, y0 + 0.02))
    c.add("Handle", steel, front_plate(CX - 0.1, CX + 0.1, hz0 - 0.12, hz1 + 0.12, y0 - 0.36, y0 - 0.24, w=0.03))
    # a rubber seal along the foot, flared where it meets the floor
    o = [(y0 - 0.07, 0.0), (y1 + 0.04, 0.0), (y1 - 0.01, 0.2), (y0 + 0.02, 0.2)]
    c.add("Seal", c.t(RUBBER, 0.3, 0.6), prism(SIDE, H.ccw(o), DOOR_X[0] + 0.04, DOOR_X[1] - 0.04))
    # the outside of the leaf is the same leaf (its back face): nothing more out there


# --------------------------------------------------------------------------- tracks, straps, spring
def track_profile(sign):
    """A C channel 0.35 across and 0.36 deep, its slot facing the leaf (sign +1: the leaf is at +x)."""
    s, t, lip, web = 0.175, 0.18, 0.11, 0.09
    o = [(-s, -t), (s, -t), (s, -lip), (-s + web, -lip), (-s + web, lip), (s, lip), (s, t), (-s, t)]
    return [(sign * a, b) for a, b in o]


def mechanism(c):
    steel = c.t(STEEL, 0.35, 0.75)
    plate = c.t(BRIGHT, 0.25, 0.55)
    zc = TRACK_Z - TRACK_R                       # where the curve starts
    path = [(TRACK_Y, 0.05), (TRACK_Y, zc)]
    cy = TRACK_Y - TRACK_R
    for k in range(1, 7):
        a = math.radians(90.0 * k / 6)
        path.append((cy + TRACK_R * math.cos(a), zc + TRACK_R * math.sin(a)))
    path.append((TRACK_END, TRACK_Z))
    x0, x1, head = OPEN
    for xc in TRACKS_X:
        sign = 1 if xc < 0 else -1
        c.add("Track", steel, moved(sweep(track_profile(sign), path), dx=xc))
        outer = xc - sign * 0.175                # the face away from the leaf
        # brackets fixing the vertical track to the jamb
        jc = x0 - JAMB_W / 2 if xc < 0 else x1 + JAMB_W / 2
        for z in (1.4, 5.0, 8.6):
            a, b = sorted((jc - sign * 0.55, xc))
            c.add("Bracket", plate, bx(a, b, JAMB_Y - 0.07, JAMB_Y + 0.02, z - 0.3, z + 0.3))
        # straps hanging the horizontal track from the tie beams: straight down at y 18, raked at the end
        so = outer - sign * 0.07
        a, b = sorted((outer, so))
        c.add("Strap", plate, bx(a, b, 17.87, 18.13, TRACK_Z - 0.15, BEAM_Z + 0.03))
        c.add("Strap", plate, side_band([(12.3, BEAM_Z + 0.03), (13.08, TRACK_Z - 0.1)], 0.24, a, b))
        # a stop bolted through the end of the track
        c.add("Stop", plate, bx(a - 0.04, b + 0.04, TRACK_END + 0.05, TRACK_END + 0.32, TRACK_Z - 0.24, TRACK_Z + 0.24))
    # the torsion shaft over the header: end bearings, a centre bracket, drums, two springs
    sy, sz = SHAFT
    xa, xb = TRACKS_X[0] + 0.45, TRACKS_X[1] - 0.45
    c.add("Shaft", steel, lathe(SIDE, sy, sz, [(0.07, xa - 0.05), (0.07, xb + 0.05)], sides=6))
    for x in (xa + 0.12, xb - 0.12):
        c.add("Drum", plate, lathe(SIDE, sy, sz, [(0.18, x - 0.16), (0.32, x - 0.1), (0.3, x + 0.1), (0.2, x + 0.16)], sides=8))
    for x, z0 in ((xa - 0.05, 10.48), (xb + 0.05, 10.48), (CX, 10.62)):
        o = [(sy - 0.3, z0), (HEAD_Y + 0.02, z0), (HEAD_Y + 0.02, sz + 0.38), (sy - 0.3, sz + 0.2)]
        c.add("Bearing", plate, prism(SIDE, H.ccw(o), x - 0.04, x + 0.04))
    for x0s, x1s in ((CX - 0.12, CX - 3.2), (CX + 0.12, CX + 3.2)):
        d = 1 if x1s > x0s else -1
        n = 22
        prof = [(0.27, x0s), (0.27, x0s + d * 0.16)]
        for i in range(n * 2 + 1):
            prof.append((0.235 if i % 2 == 0 else 0.2, x0s + d * (0.2 + (abs(x1s - x0s) - 0.4) * i / (n * 2))))
        prof += [(0.25, x1s - d * 0.16), (0.25, x1s)]
        if d < 0:
            prof = prof[::-1]
        c.add("Spring", c.t(STEEL, 0.2, 0.5), lathe(SIDE, sy, sz, prof, sides=8))


# --------------------------------------------------------------------------- the opener
def opener(c):
    body = c.t(PLASTIC, 0.35, 0.7)
    steel = c.t(STEEL, 0.35, 0.75)
    plate = c.t(BRIGHT, 0.25, 0.55)
    y0, y1, z0, z1 = 11.55, 13.65, 9.72, 10.78
    c.add("Opener", body, chamfer(bx(CX - 0.85, CX + 0.85, y0, y1, z0, z1), width=0.14))
    c.add("Opener_Band", c.t(STEEL, 0.25, 0.4), bx(CX - 0.88, CX + 0.88, y0 - 0.03, y1 + 0.03, z0 + 0.28, z0 + 0.4))
    c.add("Lens", c.t(PAPER, 0.4, 0.8), chamfer(bx(CX - 0.34, CX + 0.34, y0 + 0.45, y0 + 1.05, z0 - 0.08, z0 + 0.02), width=0.04))
    # hung on two lengths of perforated strap, a little splayed, the way they were screwed up
    for x, lean in ((CX - 0.62, -0.22), (CX + 0.62, 0.12)):
        c.add("Hanger", plate, prism(FRONT, H.ccw(H.band([(x, z1 - 0.06), (x + lean, BEAM_Z + 0.03)], 0.16)), -12.07, -11.95))
    # the rail from the opener to the header, its bracket, the carriage and the arm to the leaf
    rz0, rz1 = 10.3, 10.48
    c.add("Rail", steel, bx(CX - 0.09, CX + 0.09, y1 - 0.05, HEAD_Y + 0.02, rz0, rz1))
    c.add("Rail_Bracket", plate, bx(CX - 0.26, CX + 0.26, HEAD_Y - 0.2, HEAD_Y + 0.02, rz0 - 0.1, rz1 + 0.08))
    c.add("Carriage", plate, chamfer(bx(CX - 0.17, CX + 0.17, CARRIAGE_Y - 0.38, CARRIAGE_Y + 0.38, rz0 - 0.12, rz1 + 0.06), width=0.04))
    y0d = DOOR_Y[0]
    c.add("Arm", steel, side_band([(CARRIAGE_Y + 0.05, rz0 - 0.08), (CARRIAGE_Y + 0.75, 9.98), (y0d - 0.08, 9.62)], 0.12, CX - 0.04, CX + 0.04))
    c.add("Arm_Bracket", plate, front_plate(CX - 0.18, CX + 0.18, 9.3, 9.85, y0d - 0.08, y0d + 0.02))
    # the red release cord, and its handle
    c.add("Cord", c.t(RED, 0.4, 0.7), bx(CX - 0.045, CX + 0.045, CARRIAGE_Y - 0.045, CARRIAGE_Y + 0.045, CORD_Z + 0.35, rz0 - 0.08))
    c.add("Cord_Handle", c.t(RED, 0.45, 0.85), lathe(H.UP, CX, CARRIAGE_Y, [(0.0, CORD_Z - 0.12), (0.15, CORD_Z - 0.05), (0.19, CORD_Z + 0.12),
                                                                          (0.15, CORD_Z + 0.3), (0.07, CORD_Z + 0.42)], sides=8))


# --------------------------------------------------------------------------- the towel
def floor_things(c):
    # a rolled towel along the seal: a squashed octagon, a little fatter in the middle
    y, r, h = DOOR_Y[0] - 0.47, 0.46, 0.68
    pts = []
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        pts.append((y + r * math.cos(a), h / 2 + (h / 2) * math.sin(a) / math.cos(math.radians(22.5))))
    pts = [(a, max(b, 0.0)) for a, b in pts]
    xs = (-6.7, -6.55, -2.8, 0.35, 0.5)
    sc = (0.88, 1.0, 1.04, 1.0, 0.88)
    secs = [([(y + (a - y) * s, b * (0.94 + 0.06 * s)) for a, b in pts], x) for x, s in zip(xs, sc)]
    c.add("Towel", c.t(TOWEL, 0.4, 0.8), H.kit.loft(SIDE, [(H.ccw(o), x) for o, x in secs]))
    # the loose end of the roll, lying out on the floor toward the room
    yf = y - r + 0.1
    o = [(yf + 0.12, 0.0), (yf - 0.42, 0.0), (yf - 0.44, 0.045), (yf + 0.02, 0.16)]
    c.add("Towel_End", c.t(TOWEL, 0.45, 0.8), prism(SIDE, H.ccw(o), -6.35, 0.15))


# --------------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    x, y, z = P[..., 0], P[..., 1], P[..., 2]

    # ---- pine: warm, calm grain running with each timber, a few knots
    jambs = part("Jamb_*")
    H.wood(p, jambs, axis=2, seed=3, lines=2.2, strength=0.45)
    heads = part("Head", "Cap")
    H.wood(p, heads, axis=0, seed=5, lines=2.2, strength=0.45)
    pine = jambs | heads
    for kx, kz, s in ((-11.9, 3.2, 1.0), (-11.6, 7.4, 0.8), (3.7, 2.1, 0.9), (3.9, 6.6, 1.1), (-6.0, 10.8, 1.0), (1.6, 10.6, 0.8)):
        d = np.hypot((x - kx) / 0.16, (z - kz) / 0.24) / s
        k = pine & (d < 2.4) & (N[..., 1] < -0.5)
        t = np.clip(1.0 - d[k] / 2.4, 0, 1)
        ring = 0.5 + 0.5 * np.cos(d[k] * 4.0)
        p.colour[k] = p.colour[k] * (1 - (0.35 * t ** 1.5 + 0.12 * ring * t))[:, None] + np.array([0.35, 0.17, 0.06]) * (0.35 * t ** 1.5)[:, None]

    # ---- the leaf: warm cream-grey; the second section a replacement, a step whiter and cooler
    leaf = part("Leaf", "Panel_*", "Win_*")
    p.vary(leaf, 0.025, 2.5, seed=4)
    sec2 = leaf & (z > SECTIONS[1] + 0.02) & (z < SECTIONS[2] - 0.02)
    p.tint(sec2, np.array([0.97, 1.0, 1.04]), 1.0)
    p.add(sec2, np.array([1.0, 1.0, 1.0]), 0.08)
    # the bevels of the raised panels: lit above, shaded below
    bev = part("Panel_*", "Win_*") & (N[..., 1] > -0.95) & (N[..., 1] < -0.2)
    up = bev & (N[..., 2] > 0.3)
    dn = bev & (N[..., 2] < -0.3)
    p.add(up, np.array([1.0, 0.97, 0.9]), 0.15)
    p.tint(dn, np.array([0.84, 0.8, 0.78]), 1.0)
    # a dent: the trick shot's other casualty, low on the right
    dx, dz = 1.05, 3.55
    r = np.hypot(x - dx, (z - dz) * 1.15)
    dent = part("Panel_1*") & (r < 0.72) & (N[..., 1] < -0.9)
    if dent.any():
        rr = r[dent] / 0.72
        ux, uz = (x[dent] - dx) / np.maximum(r[dent], 1e-6), (z[dent] - dz) * 1.15 / np.maximum(r[dent], 1e-6)
        facing = -0.6 * ux + 0.8 * uz                 # +1 on the upper-left wall of the hollow, which turns from the light
        slope = rr * (1 - jp.smooth(0.86, 1.0, rr))     # steepest just inside the rim, then the rim itself
        col = p.colour[dent] * (1 - 0.34 * slope * np.clip(facing, 0, 1))[:, None]
        lift = 0.34 * slope * np.clip(-facing, 0, 1)
        col = 1 - (1 - col) * (1 - lift[:, None] * np.array([1.0, 0.98, 0.92]))
        p.colour[dent] = col
    # a slow lean of light down the leaf, and the room's pool on its middle
    p.gradient(leaf, 2, 0.0, 10.0, dark=0.86, bright=1.04)

    # ---- the windows: daylight outside, a hedge, a glint
    panes = part("Pane_*")
    if panes.any():
        Q = P[panes]
        zl = (Q[:, 2] - 8.17) / (9.4 - 8.17)
        sky = jp.mix(np.array([0.98, 0.97, 0.88]), np.array([0.5, 0.76, 0.96]), np.clip(zl * 1.2, 0, 1)[:, None])
        hedge = (zl < 0.32 + 0.08 * np.sin(Q[:, 0] * 3.1) + 0.05 * np.sin(Q[:, 0] * 7.3))
        sky[hedge] = jp.mix(np.array([0.36, 0.62, 0.3]), np.array([0.5, 0.74, 0.36]), np.clip(zl[hedge] * 3, 0, 1)[:, None])
        glint = np.abs(((Q[:, 0] - COLS[0]) % 3.48) - 1.1 - zl * 0.5) < 0.12
        sky[glint] = 1 - (1 - sky[glint]) * 0.45
        p.colour[panes] = sky
    H.jobs(p, c, "colour")

    # ---- steel: flat dark grey, a touch lighter high up
    steel = part("Track", "Shaft", "Rail", "Arm", "Handle", "Opener_Band")
    p.vary(steel, 0.03, 1.5, seed=9)
    springs = part("Spring")
    if springs.any():
        Q = P[springs]
        oil = 0.5 + 0.5 * jp.noise(Q, 0.6, 12)
        p.colour[springs] = p.colour[springs] * (0.85 + 0.2 * oil)[:, None]
    # ---- the opener: light grey plastic, its lamp lens pale, a sticker on its side
    # the opener: a soft painted shadow on its lower half and underside, so it is not a white block
    op = part("Opener")
    if op.any():
        p.gradient(op, 2, 9.72, 10.78, dark=0.8, bright=1.0)
        p.tint(op & (N[..., 2] < -0.5), np.array([0.82, 0.78, 0.74]), 1.0)
    # the perforated straps: a row of holes
    straps = part("Strap", "Hanger")
    if straps.any():
        Q = P[straps]
        holes = np.abs(((Q[:, 2] + 0.05) % 0.28) - 0.14) < 0.045
        p.colour[straps] = p.colour[straps] * (1 - 0.4 * holes)[:, None]
    lens = part("Lens")
    p.add(lens & (N[..., 2] < -0.8), np.array([1.0, 0.95, 0.8]), 0.25)
    # ---- the towel: broad stripes round the roll, and the roll's spiral on its ends
    tw = part("Towel", "Towel_End")
    if tw.any():
        Q, M = P[tw], N[tw]
        col = p.colour[tw].copy()
        u = Q[:, 0]
        hem = np.minimum(np.abs(u + 6.15), np.abs(u + 0.05))
        mustard = hem < 0.16
        white = (hem > 0.22) & (hem < 0.32)
        col[white] = np.array([0.94, 0.93, 0.88])
        col[mustard] = np.array([0.91, 0.70, 0.23])
        ends = np.abs(M[:, 0]) > 0.6
        cy, cz = DOOR_Y[0] - 0.47, 0.34
        ang = np.arctan2(Q[:, 2] - cz, Q[:, 1] - cy)
        rad = np.hypot(Q[:, 1] - cy, (Q[:, 2] - cz) * 1.3)
        spiral = np.cos((rad / 0.09 - ang / (2 * np.pi)) * 2 * np.pi)
        col[ends] = col[ends] * (0.78 + 0.16 * spiral[ends])[:, None]
        p.colour[tw] = col
        p.vary(tw, 0.05, 0.3, seed=13)
    # ---- the note and the cardboard: their pictures
    p.vary(part("Card"), 0.05, 0.4, seed=17)
    face = N[..., 1] < -0.9
    xc, zc = COLS[3], (SECTIONS[3] + 0.62 + SECTIONS[4] - 0.55) / 2
    p.decal(part("Card") & face, FRONT, xc - 0.07, zc - 0.03, 2.9, 1.26, c.art("cardboard"), turn=-3.5)
    p.decal(part("Note") & face, FRONT, COLS[2], 6.32, 1.7, 1.24, c.art("note"), turn=2.5)

    # ---- light and shadow: soft, warm-neutral; light high, darker low
    p.occlude(0.45, tint=(0.46, 0.38, 0.36), gamma=1.0)
    p.light(direction=(0.25, -0.6, 0.76), amount=0.16, sky=0.1)
    pool = np.exp(-(((x - CX) / 9.0) ** 2 + ((z - 7.5) / 6.5) ** 2))
    room = p.mask & ~part("Pane_*")
    p.colour[room] = 1 - (1 - p.colour[room]) * (1 - (0.07 * pool[room])[:, None] * np.array([1.0, 0.92, 0.75]))
    # caught light, sparingly: the top edge of the timbers, the tracks' edges
    p.edges(0.03, 0.12, mask=part("Head", "Cap", "Jamb_*"), colour=(1.0, 0.86, 0.62), up=0.9)
    p.edges(0.025, 0.1, mask=part("Track", "Rail"), colour=(0.85, 0.9, 1.0), up=0.6)
    # the shadow of the leaf's foot on itself, and the mechanism's on the header
    foot = part("Leaf", "Panel_0*") & (z < 0.9)
    p.colour[foot] = p.colour[foot] * (0.82 + 0.18 * np.clip(z[foot] / 0.9, 0, 1))[:, None]
