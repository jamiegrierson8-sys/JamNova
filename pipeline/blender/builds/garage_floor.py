"""The converted garage (C83): what lies ON THE FLOOR. A children's road-map play mat used as the
rug, one corner curling up; a bright blue laundry basket overflowing, a sock on its rim, a T-shirt
that missed; the "STUDIO LIGHT", a cheap clip-on lamp gaffer-taped to the top of a mop stood in
its bucket and aimed at the desk; three cheap power strips daisy-chained from the wall socket to
the desk; two cans of SUBFUEL, a crushed COLA-ISH and a packet of BAG O' AIR round the rug.

Room coordinates shared by every garage asset (one pivot): origin on the floor's top at the middle
of the front wall's inside face; x right, y back, z up; right wall inside x = 13.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Matrix, Vector

import props_v1 as H
from props_v1 import Frame, box, chamfer, cut, jp, prism

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "garage-room", "garage-floor-v1", "GARFL", 7.0
TEXTURE = 1024
(MAT, BACKING, BASKET, HOODIE, TEE, JEANS, MUSTARD, SOCK, BUCKET, HANDLE, STRINGS, LAMP, TAPE, STRIP,
 CABLE, SUBFUEL, COLA, CRISPS) = (H.X[i] for i in range(18))

NEON = {"A": (1.0, 0.86, 0.6)}
WITH = [dict(slug="desk-tier-01-v3", at=(8.6, 22.3, 0.0))]
WEIGHTS = {"Rug": 0.75, "Basket": 1.0, "Cloth_*": 1.0, "Sock": 1.4, "Bucket*": 1.2, "Mop_*": 1.2, "Lamp*": 1.8,
           "Tape*": 1.6, "Strip*": 1.6, "Plug*": 1.4, "Cable*": 0.8, "Can*": 2.4, "Crisps": 2.0}
INFO = dict(name="Garage floor things (C83)", category="garage room",
            notes="Rug, laundry basket, the mop-and-lamp studio light, power strips, cans and crisps, in room "
                  "coordinates (the garage's shared pivot). Rug x -5..3, y 8..15; basket x -12.5..-9.5, y 1.5..4; "
                  "studio light at (12.35, 20.8); power strips from the socket at (13, 19, 1.2) to (11.5, 22.5).")
CENTRE, RADIUS = (0.0, 12.0, 2.0), 15.5
VIEWS = [("gameplay camera", (0.20, -0.96, 0.25)), ("overview, front right", (1.0, -0.95, 0.85)),
         ("from the front", (0.0, -1.0, 0.35)), ("from above", (0.1, -0.2, 1.6))]

# ----------------------------------------------------------------------- the plan
RUG_X, RUG_Y, RUG_T = (-5.0, 3.0), (8.0, 15.0), 0.08
CURL_AT, CURL_R = 1.8, 0.8          # the curl: from this far in along the corner's diagonal, round this radius
BASKET_C, BASKET_Z = (-11.0, 2.75), 1.7
BUCKET_C = (12.35, 20.8)
SOCKET = (13.0, 19.0, 1.2)
LAMP_AIM = (8.6, 19.6, 3.6)          # where the chair's sitter's face is


def bx(x0, x1, y0, y1, z0, z1):
    return box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, e=0.0)


def turned_rect(cx, cy, w, d, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]


def moved(bm, m):
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return bm


def hard(bm):
    for e in bm.edges:
        e.smooth = False
    return bm


def quilt(top, bot, alternate=False):
    """A closed faceted solid from two grids of points: top surface, bottom surface and a strip joining
    their borders, each quad split into two triangles (alternating if asked)."""
    R, C = len(top), len(top[0])
    bm = bmesh.new()
    T = [[bm.verts.new(top[i][j]) for j in range(C)] for i in range(R)]
    B = [[bm.verts.new(bot[i][j]) for j in range(C)] for i in range(R)]

    def quad(a, b, c, d, alt):
        if alt:
            bm.faces.new((a, b, c))
            bm.faces.new((a, c, d))
        else:
            bm.faces.new((a, b, d))
            bm.faces.new((b, c, d))
    for i in range(R - 1):
        for j in range(C - 1):
            alt = bool((i + j) % 2) if alternate else False
            quad(T[i][j], T[i][j + 1], T[i + 1][j + 1], T[i + 1][j], alt)
            quad(B[i][j], B[i + 1][j], B[i + 1][j + 1], B[i][j + 1], not alt)
    ring = [(0, j) for j in range(C)] + [(i, C - 1) for i in range(1, R)] + \
           [(R - 1, j) for j in range(C - 2, -1, -1)] + [(i, 0) for i in range(R - 2, 0, -1)]
    for k in range(len(ring)):
        (a0, a1), (b0, b1) = ring[k], ring[(k + 1) % len(ring)]
        bm.faces.new((T[a0][a1], B[a0][a1], B[b0][b1], T[b0][b1]))
    H.kit.solid(bm)
    return hard(bm)


def offset_down(top, t):
    R, C = len(top), len(top[0])
    V = [[Vector(p) for p in row] for row in top]
    out = []
    for i in range(R):
        row = []
        for j in range(C):
            du = V[i][min(j + 1, C - 1)] - V[i][max(j - 1, 0)]
            dv = V[min(i + 1, R - 1)][j] - V[max(i - 1, 0)][j]
            n = dv.cross(du)
            if n.z < 0:
                n = -n
            n.normalize()
            row.append(tuple(V[i][j] - n * t))
        out.append(row)
    return out


def lump(cx, cy, w, d, deg, z0, h, peak=(0.5, 0.5), nu=5, nv=4, seed=0.0, base=0.0):
    """A heap of crumpled cloth: a faceted dome over a rectangle, its top pushed about."""
    co, si = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    top, bot = [], []
    for i in range(nv + 1):
        rt, rb = [], []
        v = i / nv
        for j in range(nu + 1):
            u = j / nu
            lx, ly = (u - 0.5) * w, (v - 0.5) * d
            x, y = cx + lx * co - ly * si, cy + lx * si + ly * co
            edge = min(u, 1 - u, v, 1 - v) < 1e-6
            r = math.hypot((u - peak[0]) / 0.55, (v - peak[1]) / 0.55)
            dome = max(0.0, 1.0 - r * r) ** 0.6
            jig = 0.12 * math.sin(5.1 * u + 3.3 * v + seed) * math.sin(2.7 * u - 4.1 * v + 2 * seed)
            zt = z0 + base + (0.04 if edge else h * (dome + jig * dome + 0.12))
            rt.append((x, y, zt))
            rb.append((x, y, z0))
        top.append(rt)
        bot.append(rb)
    return quilt(top, bot)


def tshirt(c, name, cell, cx, cy, deg, z0, s, h, seed):
    """A crumpled T-shirt: its body and two sleeves, three faceted lumps overlapping."""
    co, si = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def at(lx, ly):
        return cx + (lx * co - ly * si) * s, cy + (lx * si + ly * co) * s
    x, y = at(0.0, -0.1)
    c.add(name, cell, lump(x, y, 1.0 * s, 1.15 * s, deg, z0, h, peak=(0.45, 0.55), nu=4, nv=4, seed=seed))
    for k, side in enumerate((-1, 1)):                      # each sleeve's flat underside a little lower, out of the body's plane
        x, y = at(side * 0.62, 0.32)
        c.add(name, cell, lump(x, y, 0.5 * s, 0.38 * s, deg + side * 28.0, z0 - 0.12 * (k + 1), h * 0.7 + 0.14 * (k + 1), nu=3, nv=3, seed=seed + side))


def make():
    c = H.Asset(MOD)
    rug(c)
    laundry(c)
    studio_light(c)
    power(c)
    litter(c)
    return c.done()


# ----------------------------------------------------------------------- the rug
DIAG = (-1 / math.sqrt(2.0), 1 / math.sqrt(2.0))      # inwards from the curled corner


def diag_q(x, y):
    return ((RUG_X[1] - x) + (y - RUG_Y[0])) / math.sqrt(2.0)


def curl(x, y, z):
    """The front-right corner rolled up round a cylinder lying across the diagonal (its axis CURL_R
    above the floor at CURL_AT in): a point `z` up in the mat's thickness goes round at radius R - z."""
    q = diag_q(x, y)
    if q >= CURL_AT:
        return (x, y, z)
    phi = (CURL_AT - q) / CURL_R
    qn = CURL_AT - (CURL_R - z) * math.sin(phi)
    zn = CURL_R - (CURL_R - z) * math.cos(phi)
    return (x + (qn - q) * DIAG[0], y + (qn - q) * DIAG[1], zn)


def rug(c):
    """One faceted sheet whose rows run across the curled corner's diagonal (lines of equal q), so the
    curl is made of clean strips parallel to its axis and the flat rest is a few long facets."""
    x0, x1 = RUG_X
    y0, y1 = RUG_Y
    w, h = x1 - x0, y1 - y0
    corners = sorted([w / math.sqrt(2.0), h / math.sqrt(2.0)])
    far = (w + h) / math.sqrt(2.0)
    qs = [0.1, 0.35, 0.6, 0.85, 1.1, 1.35, 1.58, CURL_AT, 3.0] + corners + [7.5, 9.0, far - 0.05]
    qs = sorted(set(round(q, 4) for q in qs))
    m = 6
    top, bot = [], []
    for q in qs:
        k = q * math.sqrt(2.0)
        A = (x1 - max(0.0, k - h), min(y0 + k, y1))
        B = (max(x1 - k, x0), y0 + max(0.0, k - w))
        rt, rb = [], []
        for j in range(m + 1):
            t = j / m
            x, y = B[0] + (A[0] - B[0]) * t, B[1] + (A[1] - B[1]) * t
            rt.append(curl(x, y, RUG_T))
            rb.append(curl(x, y, 0.0))
        top.append(rt)
        bot.append(rb)
    c.add("Rug", c.t(MAT, 0.5, 0.8), quilt(top, bot))


# ----------------------------------------------------------------------- the laundry
def basket_loft(x0, x1, y0, y1, grow, z0, z1):
    lo = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    hi = [(x0 - grow, y0 - grow), (x1 + grow, y0 - grow), (x1 + grow, y1 + grow), (x0 - grow, y1 + grow)]
    return H.kit.loft(H.UP, [(lo, z0), (hi, z1)])


def laundry(c):
    cx, cy = BASKET_C
    Z = BASKET_Z
    b = basket_loft(cx - 1.25, cx + 1.25, cy - 1.0, cy + 1.0, 0.25, 0.0, Z)
    b = chamfer(b, width=0.08, where=lambda e: all(v.co.z < 0.01 for v in e.verts))
    b = cut(b, basket_loft(cx - 1.13, cx + 1.13, cy - 0.88, cy + 0.88, 0.25 * 1.0, 0.12, Z + 0.4 * 1.0))
    holes = []
    for zc in (0.55, 1.05):                                  # front and back: two rows of five slots
        for k in range(5):
            xa = cx - 1.05 + k * 0.46
            holes.append(bx(xa, xa + 0.26, cy - 2.0, cy + 2.0, zc - 0.17, zc + 0.17))
    b = cut(b, H.bench.pieces(*holes))
    holes = []
    for zc in (0.55, 1.05):                                  # the ends: two rows of three, and a hand hole
        for k in range(3):
            ya = cy - 0.62 + k * 0.46
            holes.append(bx(cx - 2.0, cx + 2.0, ya, ya + 0.26, zc - 0.17, zc + 0.17))
    holes.append(bx(cx - 2.0, cx + 2.0, cy - 0.45, cy + 0.45, 1.26, 1.46))      # the hand hole, its top clear of the rim
    b = cut(b, H.bench.pieces(*holes))
    c.add("Basket", c.t(BASKET, 0.4, 0.85), b)
    # the rim: a thick rolled lip
    o = [(cx - 1.56, cy - 1.31), (cx + 1.56, cy - 1.31), (cx + 1.56, cy + 1.31), (cx - 1.56, cy + 1.31)]
    i = [(cx - 1.36, cy - 1.11), (cx + 1.36, cy - 1.11), (cx + 1.36, cy + 1.11), (cx - 1.36, cy + 1.11)]
    rim = H.ring(H.UP, o, i, Z - 0.16, Z + 0.04)
    c.add("Basket", c.t(BASKET, 0.4, 0.85), rim)
    # the heap: a grey hoodie, a white T-shirt on it, a pair of jeans over the front
    c.add("Cloth_Hoodie", c.t(HOODIE, 0.4, 0.8), lump(cx - 0.15, cy + 0.1, 2.5, 1.95, 4.0, 1.15, 0.72, peak=(0.35, 0.6), nu=6, nv=4, seed=1.0))
    c.add("Cloth_Hoodie", c.t(HOODIE, 0.4, 0.8), lump(cx - 0.55, cy + 1.05, 0.95, 0.75, -10.0, 1.6, 0.36, nu=4, nv=3, seed=6.0))
    tshirt(c, "Cloth_Tee", c.t(TEE, 0.45, 0.85), cx + 0.45, cy - 0.05, -18.0, 1.85, 1.15, 0.3, 2.5)
    # the jeans' leg over the front rim and hanging down outside: a strip along a path, its top the
    # outer side (up on the heap, outwards where it hangs)
    path = [(cy + 0.2, 1.75), (cy - 0.55, 1.95), (cy - 1.22, Z + 0.2), (cy - 1.46, Z - 0.12), (cy - 1.52, 1.05), (cy - 1.46, 0.6)]
    xs = (cx - 0.95, cx - 0.6, cx - 0.28)
    top, bot = [], []
    for k, (y, z) in enumerate(path):
        y0_, z0_ = path[max(k - 1, 0)]
        y1_, z1_ = path[min(k + 1, len(path) - 1)]
        ty, tz = y1_ - y0_, z1_ - z0_
        L = math.hypot(ty, tz)
        ny, nz = tz / L, -ty / L
        sag = 0.07 * math.sin(k * 1.9)
        top.append([(x + 0.06 * k * (j - 1), y, z + sag * (j == 1)) for j, x in enumerate(xs)])
        bot.append([(x + 0.06 * k * (j - 1), y - 0.14 * ny, z - 0.14 * nz) for j, x in enumerate(xs)])
    c.add("Cloth_Jeans", c.t(JEANS, 0.4, 0.8), quilt(top, bot))
    # a sock over the rim at the room-side end
    sx = cx + 1.46
    sock = [(sx - 0.45, cy + 0.55, Z - 0.05), (sx - 0.1, cy + 0.5, Z + 0.13), (sx + 0.12, cy + 0.48, Z + 0.1),
            (sx + 0.2, cy + 0.45, Z - 0.35), (sx + 0.2, cy + 0.42, Z - 0.75), (sx + 0.38, cy + 0.38, Z - 0.92)]
    c.add("Sock", c.t(SOCK, 0.5, 0.9), H.kit.pipe(H.kit.fillet(sock, 0.12, steps=2), 0.1, sides=7))
    # the T-shirt that missed, on the floor beside the basket
    tshirt(c, "Cloth_Floor", c.t(MUSTARD, 0.45, 0.85), -8.95, 2.55, 74.0, 0.0, 1.25, 0.22, 4.0)


# ----------------------------------------------------------------------- the studio light
HANDLE_TOP = (BUCKET_C[0] + 0.18, BUCKET_C[1] + 0.04, 6.0)


def on_handle(z):
    t = (z - 0.75) / (HANDLE_TOP[2] - 0.75)
    return Vector((BUCKET_C[0] + (HANDLE_TOP[0] - BUCKET_C[0]) * t, BUCKET_C[1] + (HANDLE_TOP[1] - BUCKET_C[1]) * t, z))


def lamp_frame():
    """The shade's drawing plane: its back at the origin, looking at the sitter's face."""
    cc = on_handle(5.45)
    back = Vector((cc.x + 0.22, cc.y + 0.02, 6.35))
    return Frame(tuple(back), tuple((Vector(LAMP_AIM) - back).normalized()))


def studio_light(c):
    bx_, by_ = BUCKET_C
    up = H.UP
    # the bucket: yellow, its water grey
    bucket = H.lathe(up, bx_, by_, [(0.0, 0.0), (0.5, 0.0), (0.58, 1.02), (0.63, 1.04), (0.63, 1.12), (0.55, 1.12),
                                    (0.47, 0.12), (0.0, 0.12)], sides=10)
    c.add("Bucket", c.t(BUCKET, 0.4, 0.85), bucket)
    c.add("Bucket_Water", c.t(STRINGS, 0.2, 0.35), H.lathe(up, bx_, by_, [(0.53, 0.72), (0.53, 0.78)], sides=10))
    # the bucket's wire handle, down on its side
    hp = [(bx_ - 0.6, by_ - 0.02, 0.92), (bx_ - 0.75, by_ - 0.3, 0.6), (bx_ - 0.45, by_ - 0.68, 0.45), (bx_ + 0.05, by_ - 0.75, 0.6), (bx_ + 0.3, by_ - 0.56, 0.92)]
    c.add("Bucket_Handle", c.t(CABLE, 0.3, 0.6), H.kit.pipe(H.kit.fillet(hp, 0.2, steps=2), 0.035, sides=6))
    # the mop: its head a lump in the water, a few strings over the rim, the handle standing up
    c.add("Mop_Head", c.t(STRINGS, 0.4, 0.8), lump(bx_, by_, 0.7, 0.7, 20.0, 0.7, 0.45, nu=4, nv=4, seed=3.0))
    for a, drop in ((200, 0.5), (235, 0.62), (265, 0.42)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = [(bx_ + 0.25 * ca, by_ + 0.25 * sa, 0.95), (bx_ + 0.6 * ca, by_ + 0.6 * sa, 1.2), (bx_ + 0.72 * ca, by_ + 0.72 * sa, 1.05),
               (bx_ + 0.76 * ca, by_ + 0.76 * sa, 1.05 - drop)]
        c.add("Mop_Strings", c.t(STRINGS, 0.4, 0.8), H.kit.pipe(H.kit.fillet(pts, 0.1, steps=2), 0.07, sides=5))
    top = HANDLE_TOP
    handle = [(bx_, by_, 0.75), top]
    c.add("Mop_Handle", c.t(HANDLE, 0.3, 0.85), H.kit.pipe(handle, 0.09, sides=6))
    tip = Vector(top) + (Vector(top) - Vector((bx_, by_, 0.75))).normalized() * 0.16
    c.add("Mop_Cap", c.t(CABLE, 0.3, 0.6), H.kit.pipe([top, tuple(tip)], 0.11, sides=6))
    # the lamp: a spring clamp on the handle's top, a short arm, a cone shade aimed at the desk's sitter
    axis = (Vector(top) - Vector((bx_, by_, 0.75))).normalized()
    clamp_c = on_handle(5.45)
    c.add("Lamp_Clamp", c.t(LAMP, 0.4, 0.8), chamfer(bx(clamp_c.x - 0.13, clamp_c.x + 0.3, clamp_c.y - 0.16, clamp_c.y + 0.16, 5.15, 5.85), width=0.04))
    fr = lamp_frame()
    back = Vector(fr.o)
    # (the fourth wrap of tape goes round the arm's foot too)
    aim = Vector(fr.n)
    arm = [(clamp_c.x + 0.22, clamp_c.y, 5.8), (clamp_c.x + 0.34, clamp_c.y + 0.04, 6.02), tuple(back - aim * 0.24), tuple(back)]   # into the shade along its axis
    c.add("Lamp_Arm", c.t(LAMP, 0.3, 0.7), H.kit.pipe(H.kit.fillet(arm, 0.12, steps=2), 0.06, sides=6))
    c.add("Lamp_Shade", c.t(LAMP, 0.45, 0.95), H.lathe(fr, 0, 0, [(0.0, -0.1), (0.2, -0.08), (0.26, 0.14), (0.56, 0.72),
                                                                    (0.6, 0.76), (0.54, 0.74), (0.24, 0.18), (0.0, 0.16)], sides=8))
    c.add("NeonA_Bulb", c.t(LAMP, 0.9, 1.0), H.lathe(fr, 0, 0, [(0.0, 0.12), (0.16, 0.14), (0.28, 0.34), (0.24, 0.46), (0.0, 0.5)], sides=8))
    # gaffer tape: far too much of it, round the clamp and the handle, one end hanging loose
    for k, z in enumerate((5.2, 5.45, 5.72, 5.95)):
        p0 = on_handle(z)
        c.add("Tape", c.t(TAPE, 0.4, 0.85), H.lathe(Frame(tuple(p0 + Vector((0.1, 0, 0))), tuple((axis + Vector((0.0, 0.25 * (k - 1), 0.0))).normalized())), 0, 0,
                                                     [(0.25, -0.1), (0.28, -0.08), (0.28, 0.08), (0.25, 0.1)], sides=8))
    tail = on_handle(5.22) + Vector((-0.16, -0.18, 0.0))
    c.add("Tape", c.t(TAPE, 0.4, 0.85), prism(H.UP, turned_rect(tail.x, tail.y - 0.02, 0.14, 0.04, 40.0), 4.75, 5.2))
    # the lamp's cable: down the handle, over the rim, across the floor to the last power strip
    cab = [tuple(back + Vector((0.0, 0.14, -0.02))), (clamp_c.x + 0.22, clamp_c.y + 0.3, 5.5), (bx_ + 0.12, by_ + 0.16, 3.0),
           (bx_ + 0.1, by_ + 0.16, 2.0), (bx_ - 0.35, by_ + 0.5, 1.2), (bx_ - 0.46, by_ + 0.62, 0.9), (bx_ - 0.55, by_ + 0.75, 0.05),
           (11.75, 22.3, 0.05), (strip_point(2, 0.15)[0] + 0.3, strip_point(2, 0.15)[1] + 0.05, 0.08),
           (strip_point(2, 0.15)[0] + 0.12, strip_point(2, 0.15)[1], 0.4)]
    c.add("Cable_Lamp", c.t(CABLE, 0.3, 0.6), H.kit.pipe(H.kit.fillet(cab, 0.25, steps=2), 0.045, sides=6))


# ----------------------------------------------------------------------- the power strips
STRIPS = [((12.0, 19.45), 0.5, 1.5, 56.0), ((11.12, 20.9), 0.5, 1.5, 3.0), ((11.3, 22.75), 0.5, 1.5, -10.0)]


def strip_point(k, along):
    """A point on strip k's centre line, `along` from its middle towards its far end."""
    (cx, cy), w, L, deg = STRIPS[k]
    a = math.radians(deg)
    return (cx - along * math.sin(a), cy + along * math.cos(a))


def strip_end(k, sign):
    (cx, cy), w, L, deg = STRIPS[k]
    a = math.radians(deg)
    return (cx - sign * L / 2 * math.sin(a), cy + sign * L / 2 * math.cos(a))


def power(c):
    """Three cheap strips, each plugged into the one before, from the socket to under the desk."""
    for k, ((cx, cy), w, L, deg) in enumerate(STRIPS):
        body = prism(H.UP, turned_rect(cx, cy, w, L, deg), 0.0, 0.2)
        c.add("Strip", c.t(STRIP, 0.5, 0.9), chamfer(body, width=0.05, where=lambda e: all(v.co.z > 0.19 for v in e.verts)))
        # its switch, glowing red, at the far end; a plug in one of its sockets
        sx, sy = strip_point(k, L / 2 - 0.2)
        c.add("Lit_Switch", c.t(STRIP, 0.3, 0.4), prism(H.UP, turned_rect(sx, sy, 0.22, 0.16, deg), 0.18, 0.27))
        px, py = strip_point(k, 0.15)
        c.add("Plug", c.t(CABLE, 0.3, 0.6), chamfer(prism(H.UP, turned_rect(px, py, 0.3, 0.3, deg), 0.18, 0.46), width=0.04))
    # the socket's plug, and its lead down to the first strip
    sx, sy, sz = SOCKET
    c.add("Plug", c.t(CABLE, 0.3, 0.6), chamfer(bx(sx - 0.24, sx - 0.01, sy - 0.16, sy + 0.16, sz - 0.16, sz + 0.16), width=0.04))
    e = strip_end(0, -1)
    lead = [(sx - 0.24, sy, sz - 0.05), (sx - 0.38, sy, sz - 0.2), (sx - 0.4, sy - 0.05, 0.05), (e[0] + 0.25, e[1] - 0.25, 0.05), (e[0], e[1], 0.08)]
    c.add("Cable", c.t(CABLE, 0.3, 0.6), H.kit.pipe(H.kit.fillet(lead, 0.18, steps=2), 0.05, sides=6))
    # each strip's lead runs from its plug in the strip before to its own near end
    for k in range(2):
        px, py = strip_point(k, 0.15)
        e = strip_end(k + 1, -1)
        lead = [(px, py, 0.4), (px - 0.25, py + 0.1, 0.25), (px - 0.4, py + 0.25, 0.05), (e[0] - 0.2, e[1] - 0.2, 0.05), (e[0], e[1], 0.08)]
        c.add("Cable", c.t(CABLE, 0.3, 0.6), H.kit.pipe(H.kit.fillet(lead, 0.15, steps=2), 0.05, sides=6))


# ----------------------------------------------------------------------- cans and crisps
CANS = [("SUBFUEL", (-4.75, 14.55), 35.0, "lying"), ("SUBFUEL", (-3.7, 14.1), -60.0, "lying"), ("COLA", (2.55, 14.55), 0.0, "crushed")]
CAN_R, CAN_L = 0.18, 0.55


def can_frame(k):
    name, (x, y), deg, how = CANS[k]
    z0 = RUG_T if (RUG_X[0] < x < RUG_X[1] and RUG_Y[0] < y < RUG_Y[1]) else 0.0
    if how == "lying":
        a = math.radians(deg)
        d = Vector((math.cos(a), math.sin(a), 0.0))
        o = Vector((x, y, z0 + CAN_R - 0.01)) - d * CAN_L / 2
        return Frame(tuple(o), tuple(d)), z0
    return Frame((x, y, z0), (0, 0, 1), up=(0, 1, 0)), z0


def litter(c):
    for k, (name, (x, y), deg, how) in enumerate(CANS):
        fr, z0 = can_frame(k)
        cell = SUBFUEL if name == "SUBFUEL" else COLA
        if how == "lying":
            prof = [(0.13, 0.0), (CAN_R, 0.06), (CAN_R, CAN_L - 0.07), (0.13, CAN_L)]
        else:   # crushed in the middle, a little shorter
            prof = [(0.13, 0.0), (CAN_R, 0.05), (CAN_R, 0.16), (0.11, 0.26), (CAN_R * 1.05, 0.34), (CAN_R, 0.42), (0.13, 0.47)]
        c.add(f"Can_{k}", c.t(cell, 0.4, 0.85), H.lathe(fr, 0, 0, prof, sides=8))
    # the crisp packet, flat and crumpled, on the rug
    c.add("Crisps", c.t(CRISPS, 0.45, 0.85), lump(1.55, 14.1, 0.85, 1.1, -24.0, RUG_T - 0.01, 0.16, peak=(0.5, 0.45), nu=3, nv=4, seed=5.0, base=0.02))


# ----------------------------------------------------------------------- paint
def paint(p, c):
    P, N = p.P, p.N

    def part(*names):
        return H.part(p, *names)

    def screen(mask, colour, amt):
        p.colour[mask] = 1.0 - (1.0 - p.colour[mask]) * (1.0 - np.array(colour)[None] * np.asarray(amt)[:, None])

    # the rug: the play mat's picture on its top, laid from above (the curl takes it with it: drawn by
    # where each texel lay before the corner rolled up)
    rug = part("Rug")
    if rug.any():
        Q, M = P[rug], N[rug]
        q = ((RUG_X[1] - Q[:, 0]) + (Q[:, 1] - RUG_Y[0])) / math.sqrt(2.0)
        dvec = np.array([DIAG[0], DIAG[1], 0.0])
        # where each texel lay before the corner rolled up: on the curl, its angle round the axis
        phi = np.arctan2(CURL_AT - q, CURL_R - Q[:, 2])
        on_curl = q < CURL_AT - 1e-4
        q0 = np.where(on_curl, CURL_AT - phi * CURL_R, q)
        flat = Q[:, :2] + (q0 - q)[:, None] * dvec[None, :2]
        img = jp.picture(c.art("rug"))
        u = (flat[:, 0] - RUG_X[0]) / (RUG_X[1] - RUG_X[0])
        v = (flat[:, 1] - RUG_Y[0]) / (RUG_Y[1] - RUG_Y[0])
        px = jp.sample(img, np.clip(u, 0, 1), np.clip(v, 0, 1))[:, :3]
        # the mat's printed side: up on the flat, towards the curl's axis on the curl
        to_axis = (CURL_AT - q)[:, None] * dvec[None] + (CURL_R - Q[:, 2])[:, None] * np.array([0, 0, 1.0])[None]
        printed = np.where(on_curl, np.einsum("ij,ij->i", M, to_axis) > 0.0, M[:, 2] > -0.5)
        backing = np.array([0.80, 0.77, 0.70])[None] * (0.92 + 0.08 * jp.noise(Q, 0.5, 3))[:, None]
        p.colour[rug] = np.where(printed[:, None], px, backing)
    p.vary(rug, 0.04, 1.5, seed=2)
    # the basket's inside a step darker; cloth with soft value changes
    bk = part("Basket")
    inside = bk & (np.abs(P[..., 0] - BASKET_C[0]) < 1.35) & (np.abs(P[..., 1] - BASKET_C[1]) < 1.1) & (P[..., 2] < BASKET_Z - 0.05)
    p.tint(inside, np.array([0.55, 0.62, 0.85]), 0.5)
    for name, s in (("Cloth_*", 3), ("Mop_Head", 5), ("Mop_Strings", 6)):
        p.vary(part(name), 0.06, 0.4, seed=s)
    # the sock: two red stripes round its cuff
    so = part("Sock")
    if so.any():
        Q = P[so]
        cuff = (Q[:, 0] < BASKET_C[0] + 1.25) & (((Q[:, 0] - (BASKET_C[0] + 1.06)) % 0.16) < 0.07)
        sub = p.colour[so]
        sub[cuff] = np.array([0.86, 0.22, 0.2])
        heel = Q[:, 2] < BASKET_Z - 0.82
        sub[heel] = sub[heel] * 0.82
        p.colour[so] = sub
    # the hoodie's pocket and the T-shirt's print: a couple of big shapes, painted
    tee = part("Cloth_Floor") & (N[..., 2] > 0.5)
    if tee.any():
        Q = P[tee]
        dot = np.hypot(Q[:, 0] + 8.95, Q[:, 1] - 2.55) < 0.28
        sub = p.colour[tee]
        sub[dot] = np.array([0.95, 0.93, 0.86])
        p.colour[tee] = sub
    # water: dirty, flat
    p.tint(part("Bucket_Water"), np.array([0.6, 0.62, 0.5]), 0.6)
    # the cans' labels, wrapped round them
    for k, (name, _, _, how) in enumerate(CANS):
        m = part(f"Can_{k}")
        if not m.any():
            continue
        fr, z0 = can_frame(k)
        x, y, d = p.plane(fr)
        xm, ym, dm = x[m], y[m], d[m]
        ang = 1.0 - (np.arctan2(ym, xm) / (2 * np.pi)) % 1.0       # round the can the way it reads
        length = 0.47 if how == "crushed" else CAN_L
        v = (dm - 0.06) / (length - 0.13)
        img = jp.picture(c.art("subfuel" if name == "SUBFUEL" else "colaish"))
        px = jp.sample(img, ang, np.clip(v, 0, 1))
        a = (px[:, 3] * ((v > 0) & (v < 1)))[:, None]
        sub = p.colour[m] * (1 - a) + px[:, :3] * a
        rim = (v <= 0) | (v >= 1)
        sub[rim] = np.array([0.74, 0.76, 0.8])
        p.colour[m] = sub
    # the crisp packet's print, from above
    cr = part("Crisps") & (N[..., 2] > 0.3)
    if cr.any():
        p.decal(cr, H.UP, 1.55, 14.1, 0.85, 1.1, c.art("crisps"), turn=-24.0)
    H.jobs(p, c, "colour")

    # ---- light and shadow: soft, warm-neutral, no outlines
    p.occlude(0.45, tint=(0.42, 0.36, 0.4), gamma=1.0)
    p.light(direction=(0.45, -0.4, 0.8), amount=0.16, sky=0.1)
    KEY = np.array([0.42, -0.5, 0.76])
    KEY = KEY / np.linalg.norm(KEY)
    for name, lit_c, shade_c, amt in (("Cloth_*", (1.0, 0.95, 0.85), (0.55, 0.5, 0.62), 0.6), ("Mop_Head", (1.0, 0.95, 0.85), (0.55, 0.5, 0.5), 0.5),
                                      ("Crisps", (1.0, 0.85, 0.5), (0.6, 0.3, 0.2), 0.5), ("Lamp_*", (1.0, 1.0, 0.95), (0.6, 0.6, 0.66), 0.5),
                                      ("Bucket", (1.0, 0.95, 0.8), (0.6, 0.45, 0.3), 0.35), ("Basket", (0.9, 0.95, 1.0), (0.4, 0.45, 0.7), 0.35)):
        m = part(name)
        if not m.any():
            continue
        k = N[m] @ KEY
        t = np.clip((k - 0.55) / 0.35, -1.0, 1.0)
        lo, hi = np.clip(-t, 0, 1)[:, None], np.clip(t, 0, 1)[:, None]
        col = p.colour[m]
        col = col * (1 - amt * lo) + col * np.array(shade_c)[None] * (amt * lo)
        col = 1.0 - (1.0 - col) * (1.0 - np.array(lit_c)[None] * (0.4 * amt * hi))
        p.colour[m] = col
    p.edges(0.03, 0.1, mask=part("Basket"), colour=(0.85, 0.92, 1.0))
    # the lit things: the strips' red switches, the lamp's warm inside and its light on the mop and tape
    sw = part("Lit_Switch")
    p.fill(sw, np.array([1.0, 0.28, 0.2]))
    p.add(sw & (N[..., 2] > 0.5), np.array([1.0, 0.7, 0.6]), 0.4)
    shade = part("Lamp_Shade")
    if shade.any():
        fr = lamp_frame()
        x, y, d = p.plane(fr)
        R, U = np.array(fr.r), np.array(fr.u)
        inner = shade & (((N @ R) * x + (N @ U) * y) < 0) & (d > 0.1)
        p.fill(inner, np.array([1.0, 0.93, 0.74]))
        g = np.clip(d / 0.76, 0, 1)
        p.tint(inner, np.array([1.0, 0.8, 0.55]), np.where(inner, 0.35 * (1 - g), 0.0))
        # its warm light thrown back onto the handle's top, the clamp and the tape
        near = part("Mop_Handle", "Lamp_Clamp", "Lamp_Arm", "Tape")
        if near.any():
            Q = P[near]
            dist = np.linalg.norm(Q - np.array(fr.o)[None], axis=1)
            k = np.exp(-(dist / 0.6) ** 2) * 0.35
            p.colour[near] = 1.0 - (1.0 - p.colour[near]) * (1.0 - np.array([1.0, 0.85, 0.55])[None] * k[:, None])
    bulb = part("NeonA_*")
    p.fill(bulb, np.array([1.0, 0.86, 0.6]))
