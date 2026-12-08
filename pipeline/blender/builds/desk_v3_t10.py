"""Tier 10, the inferno desk (after the tenth desk of the earlier collection, redrawn).

Not furniture: a volcanic outcrop that has been made to serve as a desk. In order of importance:
the lava (two small volcanoes at the back corners whose craters overflow into channels across the
top, which pour off both ends and off the front; a triple fall under the middle; pools on the
floor; seams between the strata) and the heat it throws on every rock near it; the crown of
obsidian shards behind four screens that are themselves shards set in jagged rock; then the slab
of knapped obsidian, the basalt colonnades at its corners, and the things on it: a keyboard of
basalt with molten light between the keys, a mouse like a lava stone, a molten orb held in talons.

The orange lava leaves as NeonA, its yellow-white cores as NeonB. The orb and the embers lying on
the slab stay in the texture (painted molten). The screens, keyboard, mouse, mat, orb and
crystals are the equipment (`G_...`); everything else of rock is the furniture. The sparks above
the two craters (`NeonB_Spark`) float on purpose.
"""
import math

import bmesh
import numpy as np

import desk_tiers_v3 as D
import desk_v3_parts as P
from desk_tiers_v3 import FA, TOP, UP, band, chamfer, cutrect, kit, lathe, prism, ring

N = 10
LAVA, HOT, OBSIDIAN, BASALT, CRUST, ASH = (D.X[i] for i in range(6))
NEON = {"A": (255, 106, 16), "B": (255, 214, 110)}
FLOATING = 6                                                      # three embers rising over each crater touch nothing, on purpose
HEIGHT = 8.5
# one texture has to cover sixteen studs of rock: the slab's top and the things seen close get most of it, what is hidden or far gets little
WEIGHTS = {"G_Screen*": 1.5, "G_Keys": 1.5, "G_Lit_Kb": 0.5, "G_Mat": 0.8, "G_Mon": 0.5, "Slab": 1.0, "SlabUnder": 0.3, "Caps": 0.22, "Strata*": 0.7, "Columns": 0.5,
           "Spires": 0.45, "Fangs": 0.5, "Ridge": 0.3, "Ribs": 0.45, "Rim": 0.6, "Crust": 0.5, "Cone": 0.8, "Neon*": 0.15}
STEP = 0.016                                                 # the least two parallel faces may differ by on an asset this size

# the slab's top outline, counter-clockwise from the front left; the user sits in the scoop at the front
SQ = 0.94
SLAB = [(x * SQ, y) for x, y in
        [(-6.7, -1.0), (-6.0, -1.85), (-4.7, -2.05), (-3.4, -2.35), (-2.1, -2.15), (-1.35, -1.85), (1.35, -1.85), (2.1, -2.15), (3.6, -2.3), (4.9, -2.05),
         (6.1, -1.8), (6.8, -0.9), (6.95, 0.2), (6.5, 1.3), (5.7, 2.1), (3.9, 2.45), (1.4, 2.3), (-1.5, 2.35), (-4.1, 2.5), (-5.8, 2.0), (-6.6, 1.2), (-7.0, 0.1)]]
THICK = 0.62
CONES = ((-5.0, 1.42, 91), (4.98, 1.44, 95))                  # the two small volcanoes: x, y, seed
# lava channels in the top. The first two run from under the volcanoes off the ends; the others branch from them and run off the front
CH_L = [(-5.0, 1.20), (-5.2, 0.72), (-5.85, 0.36), (-6.95, 0.12)]
CH_R = [(4.98, 1.22), (5.15, 0.76), (5.8, 0.40), (6.92, 0.20)]
CH_FL = [(-5.2, 0.74), (-4.98, -0.35), (-4.45, -1.25), (-4.15, -2.56)]
CH_FR = [(5.15, 0.78), (5.25, -0.30), (4.65, -1.20), (4.6, -2.50)]
RIDGE = [(x * 0.86, z) for x, z in
         [(-5.0, -0.03), (-4.8, 0.7), (-4.4, 0.5), (-4.0, 1.5), (-3.5, 1.1), (-3.0, 2.4), (-2.5, 2.0), (-2.0, 3.3), (-1.4, 3.0), (-0.8, 3.9), (-0.2, 3.5), (0.5, 4.1),
          (1.1, 3.4), (1.8, 3.6), (2.3, 2.3), (2.9, 2.7), (3.4, 1.3), (3.9, 1.6), (4.3, 0.6), (4.7, 0.9), (5.0, -0.03)]]
KB = (-0.45, -0.62)
ORB = (4.0, -0.42, TOP + 0.88, 0.44)


# --------------------------------------------------------------------------- shapes of rock, glass and lava
def rock(cx, cy, rx, ry, n, seed, jitter=0.16, turn=0.0):
    """An irregular outline round (cx, cy), counter-clockwise."""
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n):
        a = turn + 2 * math.pi * (k + rng.uniform(-0.28, 0.28)) / n
        r = 1.0 + rng.uniform(-jitter, jitter)
        out.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    return out


def grow(poly, k, shift=(0.0, 0.0)):
    """The outline scaled about its middle, and moved."""
    cx, cy = sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
    return [(cx + (x - cx) * k + shift[0], cy + (y - cy) * k + shift[1]) for x, y in poly]


def inside(x, y, poly):
    """Is (x, y) inside the outline?"""
    hit, poly = False, [(q[0], q[1]) for q in poly]
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def longer(pts, start, end):
    """The line of points with its two ends moved outwards by so much (inwards if negative)."""
    a, b, y, z = (np.array(q, dtype=float) for q in (pts[0], pts[1], pts[-2], pts[-1]))
    return [tuple(a - (b - a) / np.linalg.norm(b - a) * start)] + list(pts[1:-1]) + [tuple(z + (z - y) / np.linalg.norm(z - y) * end)]


def gon(cx, cy, r, sides, turn=0.0):
    return [(cx + r * math.cos(turn + 2 * math.pi * k / sides), cy + r * math.sin(turn + 2 * math.pi * k / sides)) for k in range(sides)]


def oval(cx, cy, a, b, n=8):
    return [(cx + a * math.cos(2 * math.pi * (k + 0.5) / n), cy + b * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]


def facet(poly, seed, amp=0.07):
    """The outline with a point added in the middle of each long side, pushed in or out: the
    flakes struck off a knapped edge. The straight front where the user sits is left alone."""
    rng = np.random.default_rng(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        out.append((x0, y0))
        length = math.hypot(x1 - x0, y1 - y0)
        if length > 1.0 and not (abs(y0 - y1) < 1e-6 and abs(x0 + x1) < 1e-6):
            k = rng.uniform(-amp, amp) + 0.03
            out.append(((x0 + x1) / 2 + (y1 - y0) / length * k, (y0 + y1) / 2 - (x1 - x0) / length * k))
    return out


def stratum(poly, z0, z1, belly=1.06, top=0.93, shift=(0.0, 0.0), at=0.45):
    """A bed of rock: an outline that swells a little and draws in towards its top."""
    return kit.loft(UP, [(poly, z0), (grow(poly, belly), z0 + (z1 - z0) * at), (grow(poly, top, shift), z1)])


def blade(cx, cy, r, sides, turn, flat=0.58):
    """A shard's cross-section: a polygon squeezed to a blade and turned."""
    out = []
    for k in range(sides):
        a = 2 * math.pi * k / sides
        x, y = r * math.cos(a), r * flat * math.sin(a)
        out.append((cx + x * math.cos(turn) - y * math.sin(turn), cy + x * math.sin(turn) + y * math.cos(turn)))
    return out


def spire(cx, cy, z0, h, r, lean=(0.0, 0.0), sides=6, turn=0.3, flat=0.58):
    """A shard: a faceted blade that swells a little, leans and comes to a point."""
    return kit.loft(UP, [(blade(cx, cy, r, sides, turn, flat), z0), (blade(cx + lean[0] * 0.22, cy + lean[1] * 0.22, r * 1.04, sides, turn + 0.12, flat), z0 + h * 0.28),
                         (blade(cx + lean[0] * 0.62, cy + lean[1] * 0.62, r * 0.60, sides, turn + 0.22, flat), z0 + h * 0.68),
                         (blade(cx + lean[0], cy + lean[1], r * 0.05, sides, turn + 0.3, flat), z0 + h)])


def column(cx, cy, r, z0, h, turn):
    """A basalt column: six sides, its top a little broken."""
    return chamfer(prism(UP, gon(cx, cy, r, 6, turn), z0, h), width=min(0.05, r * 0.2), where=D.at(UP, h))


def colonnade(ox, oy, rot, hand, cells, s=0.50):
    """Basalt columns packed as they grow, on a honeycomb from (ox, oy): `cells` are (i, j, height).
    Returns (x, y, radius, floor level, height, turn); no two neighbours stand at one level."""
    a = (s * math.cos(rot), s * math.sin(rot))
    b = (s * math.cos(rot + hand * math.pi / 3), s * math.sin(rot + hand * math.pi / 3))
    return [(ox + a[0] * i + b[0] * j, oy + a[1] * i + b[1] * j, 0.300 + 0.012 * ((i * 3 + j * 5) % 3), STEP * ((i - j) % 3), h, rot + math.pi / 6) for i, j, h in cells]


def fall(cx, cy, z1, axis, sign, w, t=0.24, cross=0.0, z0=4 * STEP):
    """Lava falling from z1 to the floor: a stream thin along `axis` that swells and narrows on its
    way down, arcs out (towards `sign`) and spreads at its foot; and the hotter core that shows
    through its faces (and, with `cross`, past one edge)."""
    def sec(off, thick, wide, z, sway=0.0):
        return (oval(cx + sign * off, cy + sway, thick / 2, wide / 2), z) if axis == "x" else (oval(cx + sway, cy + sign * off, wide / 2, thick / 2), z)
    h, k = z1 - z0, cross * w
    way = ((0.22, 1.7, 1.5, 0.0, 0.0), (0.15, 1.05, 0.92, 0.16, 0.05), (0.12, 0.9, 1.06, 0.42, -0.06), (0.08, 0.95, 0.86, 0.70, 0.04), (0.03, 1.0, 0.96, 0.90, 0.0), (0.0, 1.05, 1.0, 1.0, 0.0))
    ribbon = kit.loft(UP, [sec(off, t * th, w * wd, z0 + h * f, sw * w) for off, th, wd, f, sw in way])
    core = kit.loft(UP, [sec(off, t * th + 0.05, w * wd * (0.5 if i else 0.6), z0 + STEP + (h - STEP - 0.03) * f, sw * w * 1.6 + k) for i, (off, th, wd, f, sw) in enumerate(way)])
    return ribbon, core


def pool(c, cx, cy, rx, ry, n, seed, rim, lava, hot, rim_h=0.15, rafts=()):
    """A pool of lava on the floor inside a rim of crust."""
    outer = rock(cx, cy, rx, ry, n, seed, jitter=0.12)
    c.add("Rim", rim, ring(UP, grow(outer, 1.14), grow(outer, 0.88), STEP, rim_h))
    c.add("NeonA_Pool", lava, prism(UP, grow(outer, 0.92), 2 * STEP, 0.085))
    c.add("NeonB_Pool", hot, prism(UP, rock(cx, cy, rx * 0.70, ry * 0.70, max(6, n - 2), seed + 1, jitter=0.10), 3 * STEP, 0.11))
    for i, (dx, dy, r) in enumerate(rafts):                # rafts of crust drifting on it
        c.add("Crust", rim, stratum(rock(cx + dx, cy + dy, r, r * 0.8, 6, seed + 3 + i), 5 * STEP, 0.195, top=0.7))
    return outer


def split(bm, test):
    """The faces that pass `test` taken out into a mesh of their own."""
    bm.normal_update()
    other = bm.copy()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if test(f)], context="FACES")
    bmesh.ops.delete(other, geom=[f for f in other.faces if not test(f)], context="FACES")
    return bm, other


def desk():
    c = D.Desk(N, HEIGHT)
    add = c.add
    obsidian, obsidian_hi = kit.flat(OBSIDIAN, 0.10, top=0.06), kit.flat(OBSIDIAN, 0.34, top=0.18)
    basalt, basalt_d, ash = kit.flat(BASALT, 0.25, top=0.30), kit.flat(BASALT, 0.12, top=0.26), kit.flat(ASH, 0.20, top=0.30)
    crust = kit.flat(CRUST, 0.30, top=0.25)
    lava, hot = kit.flat(LAVA, 0.62), kit.flat(HOT, 0.70)

    # ----------------------------------------------------------------- the slab: knapped obsidian, lava running in it
    outline = facet(SLAB, 1)

    def edge(k, dz, seed):
        rng = np.random.default_rng(seed)
        out = []
        for x, y in outline:
            d = math.hypot(x, y - 0.15)
            g = k + rng.uniform(-0.09, 0.09)
            out.append((x + x / d * g, y + (y - 0.15) / d * g))
        return out, TOP + dz
    channels = ((CH_L, 0.46, 0.0), (CH_R, 0.46, 0.0), (CH_FL, 0.32, 0.02), (CH_FR, 0.32, 0.02))
    bm = kit.loft(UP, [edge(-0.40, -THICK, 2), edge(0.17, -0.26, 3), (outline, TOP)])
    for pts, w, _ in channels:                              # one at a time: cutters that overlap, cut together, leave nothing
        bm = D.cut(bm, D.bench.pieces(prism(UP, band(longer(pts, 0.04, 0.0), w), TOP - 0.09, TOP + 0.3)))
    grooves, floor = [band(pts, w + 0.02) for pts, w, _ in channels], kit.flat(CRUST, 0.22)

    def slab_paint(co, n, c):                               # the channels' floors and walls are scorched rock, the rest black glass
        if TOP - 0.10 < c.z < TOP - 0.004 and any(inside(c.x, c.y, g) for g in grooves):
            return floor(co, n, c)
        return obsidian(co, n, c)
    bm, under = split(bm, lambda f: f.normal.z < -0.98)     # its flat underside is seen little: a part of its own, given less of the texture
    add("Slab", slab_paint, bm)
    add("SlabUnder", kit.flat(OBSIDIAN, 0.10), under)
    for i, (x, y, length, r) in enumerate(((-5.35, -1.42, 0.34, 0.15), (-3.55, -1.72, 0.52, 0.19), (-3.05, -1.78, 0.30, 0.14), (-2.45, -1.70, 0.44, 0.17), (-1.85, -1.50, 0.26, 0.13),
                                           (1.90, -1.50, 0.30, 0.14), (2.50, -1.70, 0.50, 0.18), (3.10, -1.74, 0.28, 0.14), (3.70, -1.66, 0.40, 0.17), (5.30, -1.36, 0.32, 0.15))):
        zt = TOP - THICK + 0.03 + 0.004 * i                    # teeth of glass hanging under its front edge
        add("Fangs", obsidian_hi, kit.loft(UP, [(blade(x + 0.03, y - 0.05, r * 0.06, 5, 0.4 * i, 0.7), zt - length), (blade(x + 0.01, y - 0.02, r * 0.62, 5, 0.4 * i, 0.7), zt - length * 0.5),
                                               (blade(x, y, r, 5, 0.4 * i, 0.7), zt)]))
    for pts, w, low in channels:
        add("NeonA_Flow", lava, prism(UP, band(pts, w - 0.05), TOP - 0.10 - low, TOP - 0.025 - low))
        core = longer(pts, -0.03, 0.025) if not low else longer([tuple(np.array(pts[0]) + (np.array(pts[1]) - np.array(pts[0])) * 0.30)] + pts[1:], 0.0, 0.025)
        add("NeonB_Flow", hot, prism(UP, band(core, w * 0.30), TOP - 0.06 - low, TOP - 0.005 - low))
    # where the channels leave the slab the lava falls: off both ends into pools, off the front in two thinner falls
    for (x, y), axis, sign, w, low, cross in ((CH_L[-1], "x", -1, 0.64, 0.0, -0.30), (CH_R[-1], "x", 1, 0.64, 0.0, -0.30), (CH_FL[-1], "y", -1, 0.40, 0.02, 0.0),
                                              (CH_FR[-1], "y", -1, 0.40, 0.02, 0.0)):
        ribbon, core = fall(x - (sign * 0.05 if axis == "x" else 0.0), y - (sign * 0.05 if axis == "y" else 0.0), TOP - 0.055 - low, axis, sign, w, cross=cross)
        add("NeonA_Fall", lava, ribbon)
        add("NeonB_Fall", hot, core)
    pool(c, CH_L[-1][0] - 0.16, CH_L[-1][1], 0.60, 0.85, 9, 11, crust, lava, hot, rafts=((-0.05, 0.64, 0.10), (0.08, -0.63, 0.09)))
    pool(c, CH_R[-1][0] + 0.16, CH_R[-1][1], 0.60, 0.86, 9, 14, crust, lava, hot, rafts=((0.05, -0.63, 0.10), (-0.08, 0.64, 0.09)))
    pool(c, CH_FL[-1][0], CH_FL[-1][1] - 0.14, 0.66, 0.50, 8, 17, crust, lava, hot, rim_h=0.12, rafts=((0.40, 0.14, 0.09),))
    pool(c, CH_FR[-1][0], CH_FR[-1][1] - 0.14, 0.64, 0.50, 8, 19, crust, lava, hot, rim_h=0.12, rafts=((-0.40, 0.14, 0.09),))

    # the two small volcanoes the channels rise from: a cone, a crater brim-full, and a stream down its front into the channel
    for (cx, cy, seed), ch in zip(CONES, (CH_L, CH_R)):
        base = rock(cx, cy, 0.80, 0.80, 10, seed, jitter=0.12)
        add("Cone", basalt, kit.loft(UP, [(base, TOP - 0.045), (grow(base, 0.84), TOP + 0.34), (grow(base, 0.62), TOP + 0.78), (grow(base, 0.42), TOP + 1.12)]))
        add("Cone", crust, ring(UP, grow(base, 0.46), grow(base, 0.26), TOP + 1.08, TOP + 1.22))
        add("NeonB_Crater", hot, prism(UP, grow(base, 0.31), TOP + 1.06, TOP + 1.17))
        fx = ch[1][0]
        add("NeonA_Vent", lava, kit.loft(UP, [(oval(fx, cy - 0.86, 0.14, 0.12, 6), TOP - 0.08), (oval(cx + (fx - cx) * 0.6, cy - 0.69, 0.12, 0.10, 6), TOP + 0.34),
                                             (oval(cx + (fx - cx) * 0.3, cy - 0.52, 0.11, 0.10, 6), TOP + 0.78), (oval(cx + (fx - cx) * 0.1, cy - 0.36, 0.10, 0.10, 6), TOP + 1.12),
                                             (oval(cx, cy - 0.22, 0.10, 0.13, 6), TOP + 1.25)]))
        for dx, dy, dz, r in ((0.05, 0.02, 1.75, 0.060), (-0.14, 0.08, 2.25, 0.045), (0.12, -0.05, 2.8, 0.032)):          # sparks rising: these float on purpose
            add("NeonB_Spark", hot, lathe(UP, cx + dx, cy + dy, [(0.0, TOP + dz - r * 1.4), (r, TOP + dz), (0.0, TOP + dz + r * 1.4)], sides=4, soft=False))

    # ----------------------------------------------------------------- what holds it up: two outcrops of strata with lava between the beds
    for sx, seed in ((-1, 30), (1, 40)):
        cx, cy, name = sx * 4.3, 0.30, "Strata" + ("L" if sx < 0 else "R")
        beds = [(1.95, 2.00, 0.0, 0.70, 9, basalt_d, (0.0, 0.0)), (1.62, 1.74, 0.82, 1.36, 7, basalt, (0.16, -0.12)), (1.38, 1.50, 1.48, 1.96, 8, basalt, (-0.12, 0.14)),
                (1.72, 1.72, 2.08, TOP - THICK + 0.05, 9, ash, (0.05, 0.0))]
        polys = [rock(cx + sx * dx, cy + dy, rx, ry, n, seed + i, jitter=0.22, turn=0.5 * i) for i, (rx, ry, z0, z1, n, paint, (dx, dy)) in enumerate(beds)]
        for i, (rx, ry, z0, z1, n, paint, _) in enumerate(beds):
            sides, caps = split(stratum(polys[i], z0, z1, belly=1.04, top=0.88, shift=(sx * 0.04, 0.03), at=0.35), lambda f: abs(f.normal.z) > 0.98)
            add(name, paint, sides)
            add("Caps", paint, caps)                             # its top and bottom are all but hidden by its neighbours: little of the texture
            if i:                                                # lava between the beds, a little inside the smaller of the two
                small = polys[i] if rx < beds[i - 1][0] else grow(polys[i - 1], 0.88)
                add("NeonA_Seam", lava, ring(UP, grow(small, 0.93), grow(small, 0.70), beds[i - 1][3] - 0.03, z0 + 0.03))
        for k, (dx, dy, r, h) in enumerate(((-1.75, -0.40, 0.44, 0.52), (0.20, -1.85, 0.38, 0.44), (-1.10, 1.70, 0.36, 0.40))):      # fallen boulders against its foot
            add(name, basalt if k % 2 else basalt_d, stratum(rock(cx + sx * dx, cy + dy, r, r * 0.85, 6, seed + 20 + k, jitter=0.22), STEP * (2 + k), h, top=0.6, at=0.4))
        for k, (dx, dy, h, r, lean) in enumerate(((1.80, -1.00, 1.55, 0.42, (0.32, -0.22)), (-1.25, -1.25, 1.30, 0.40, (-0.24, -0.36)), (-1.50, 0.95, 1.65, 0.40, (-0.18, 0.10)))):
            add(name, basalt, spire(cx + sx * dx, cy + dy, (0.040, 0.056, 0.100)[k], h, r, (sx * lean[0], lean[1]), sides=5, turn=0.9 * k + sx, flat=0.72))     # fins of rock leaning out of it
    # under the middle, at the back: two ribs of rock and three falls between them into the largest pool
    for sx, seed in ((-1, 50), (1, 53)):
        poly = rock(sx * 1.85, 1.62, 0.52, 0.56, 7, seed)
        add("Ribs", basalt, kit.loft(UP, [(grow(poly, 1.25), 5 * STEP), (grow(poly, 0.82, (sx * -0.10, 0.0)), 1.2), (grow(poly, 1.10, (sx * 0.04, 0.0)), TOP - THICK + 0.05)]))
    for x, w in ((-0.86, 0.34), (0.02, 0.78), (0.92, 0.26)):
        ribbon, core = fall(x, 1.72, TOP - THICK + 0.05, "y", -1, w)
        add("NeonA_Fall", lava, ribbon)
        add("NeonB_Fall", hot, core)
    pool(c, 0.0, 1.30, 1.95, 1.22, 12, 60, crust, lava, hot, rim_h=0.17, rafts=((-0.95, -0.50, 0.26), (1.05, -0.25, 0.20), (0.25, -0.68, 0.16)))

    # ----------------------------------------------------------------- basalt colonnades at the corners, the tallest with molten heads
    cols = (colonnade(-6.05, -1.60, math.radians(225), 1, ((0, 0, 3.70), (0, 1, 2.45), (0, -1, 3.25), (1, 0, 1.90), (1, -1, 1.40), (1, 1, 1.00), (2, 0, 0.45), (2, -1, 0.75),
                                                           (-1, 1, 2.62), (-1, 2, 1.50), (0, 2, 0.60)))
            + colonnade(6.00, -1.55, math.radians(315), -1, ((0, 0, 3.50), (0, 1, 2.60), (0, -1, 3.20), (1, 0, 1.60), (1, -1, 1.25), (1, 1, 0.80), (2, 0, 0.50), (2, -1, 0.90),
                                                             (-1, 1, 2.62), (0, 2, 0.45), (1, 2, 0.30)))
            + colonnade(-5.94, 1.70, math.radians(137), -1, ((0, 0, 3.50), (0, -1, 3.25), (0, 1, 2.20), (1, 0, 1.70), (1, -1, 2.30), (2, -1, 0.70), (1, 1, 0.90), (2, 0, 0.45)))
            + colonnade(5.83, 1.82, math.radians(43), 1, ((0, 0, 3.65), (0, -1, 3.10), (0, 1, 2.00), (1, 0, 1.85), (1, -1, 2.10), (2, -1, 0.85), (1, 1, 0.70), (2, 0, 0.50))))
    for i, (x, y, r, z0, h, turn) in enumerate(cols):
        add("Columns", basalt if i % 3 else basalt_d, column(x, y, r, z0, h, turn))
        if h > 3.0:
            add("NeonB_Head", hot, prism(UP, gon(x, y, r * 0.52, 6, turn), h - 0.04, h + 0.02))

    # ----------------------------------------------------------------- the ridge along the back and its crown of obsidian
    def skyline(sx, sz):
        return D.ccw([(x * sx, TOP - 0.03 + (z + 0.03) * sz) for x, z in RIDGE])
    add("Ridge", basalt, kit.loft(FA, [(skyline(0.90, 0.84), -2.22), (skyline(1.0, 1.0), -1.74), (skyline(0.95, 0.90), -1.25)]))
    for pts in ([(0.10, 0.15), (-0.25, 1.10), (0.15, 1.90), (-0.05, 2.70)], [(-1.90, 0.15), (-1.60, 0.80), (-1.92, 1.35)], [(1.80, 0.15), (2.05, 0.80), (1.75, 1.40)]):
        add("NeonA_Crack", lava, prism(FA, D.ccw(band([(x, TOP + z) for x, z in pts], 0.09)), -2.26, -2.20))        # fire in its back
    mains = [(-0.75, 2.05, 5.50, 0.60, (-0.10, 0.25)), (0.80, 2.08, 5.30, 0.60, (0.14, 0.25)), (-1.95, 2.02, 4.90, 0.62, (-0.38, 0.25)), (2.00, 2.04, 5.05, 0.62, (0.42, 0.25)),
             (-3.00, 1.98, 4.50, 0.62, (-0.70, 0.22)), (3.05, 1.98, 4.35, 0.62, (0.72, 0.22)), (-3.90, 1.95, 3.90, 0.56, (-1.00, 0.20)), (3.95, 1.93, 4.05, 0.56, (1.05, 0.20)),
             (0.02, 2.16, 4.30, 0.50, (0.02, 0.30))]
    crown = list(mains)
    for i, (x, y, h, r, lean) in enumerate(mains[:8]):          # each great shard has a lesser one beside it, and every other one a third in front
        s = -1 if x < 0 else 1
        crown.append((x + s * 0.50, y + 0.10, h * (0.50 + 0.05 * (i % 3)), r * 0.72, (lean[0] * 1.3 + s * 0.12, lean[1])))
        if i % 2 == 0:
            crown.append((x - s * 0.40, y - 0.34, h * 0.36, r * 0.60, (lean[0] * 0.6, -0.10)))
    for i, (x, y, h, r, lean) in enumerate(crown):
        add("Spires", obsidian_hi if i % 2 else kit.flat(OBSIDIAN, 0.24, top=0.15), spire(x, y, TOP - 0.06 - STEP * i, h, r, lean, turn=(0.25 if x < 0 else -0.25) + 0.12 * (i % 3 - 1)))
    # embers lying by the channels
    for (x, y, r), seed in zip(((-5.75, -0.45, 0.13), (5.90, -0.50, 0.12), (3.90, -1.85, 0.10), (-6.10, 0.85, 0.11), (-3.70, -1.70, 0.09)), range(70, 75)):
        add("Lit_Ember", lava, stratum(rock(x, y, r, r, 6, seed), TOP - 0.02, TOP + r * 1.1, top=0.5))

    # ----------------------------------------------------------------- the screens: shards set in jagged rock
    def shard(fr, tag, inner, outer, pic, stand, teeth):
        xs, ys = [q[0] for q in inner], [q[1] for q in inner]
        add("G_Mon", obsidian, prism(fr, grow(outer, 0.965), -0.26, 0.0))
        add("G_Frame", basalt, ring(fr, outer, inner, -0.03, 0.06))
        add("G_Screen" + tag, kit.flat(D.DARK, 0.6), prism(fr, grow(inner, 1.006), -0.012, 0.018))
        c.picture("lit", "G_Screen" + tag, fr, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys), pic, depth=0.018, tol=0.01, cos=0.9)
        for claw in stand:
            add("G_Stand", basalt_d, prism(fr, D.ccw(claw), -0.32, 0.03))
        for k, tooth in enumerate(teeth):
            add("G_Teeth", basalt_d if k % 2 else basalt, prism(fr, D.ccw(tooth), -0.20, 0.042))

    mirror = lambda poly: [(-x, y) for x, y in poly][::-1]                           # noqa: E731
    fm = P.face(0.0, 1.05, TOP, 0.0)
    shard(fm, "M", [(-2.05, 0.60), (1.95, 0.55), (2.15, 0.95), (2.10, 2.70), (1.55, 3.02), (-1.60, 2.98), (-2.12, 2.60), (-2.18, 1.00)],
          [(-2.35, 0.36), (2.20, 0.30), (2.50, 0.85), (2.42, 2.85), (1.75, 3.32), (-1.80, 3.25), (-2.45, 2.80), (-2.50, 0.90)], "main",
          [[(-1.65, -0.06), (-0.95, -0.06), (-1.05, 0.52), (-1.48, 0.44)], [(0.90, -0.06), (1.60, -0.06), (1.42, 0.42), (1.02, 0.50)]],
          [[(-2.47, 2.50), (-2.72, 3.52), (-1.95, 3.20)], [(2.44, 2.56), (1.92, 3.27), (2.70, 3.56)], [(-2.30, 0.52), (-1.86, 0.34), (-2.46, 0.03)], [(2.18, 0.46), (1.78, 0.31), (2.36, 0.02)]])
    add("NeonA_Bar", lava, prism(fm, [(-1.20, 0.435), (1.15, 0.41), (1.22, 0.465), (-1.26, 0.49)], 0.04, 0.078))
    shard(P.face(0.0, 1.13, TOP, 0.0), "T", [(-1.42, 3.42), (1.34, 3.42), (1.55, 3.78), (1.12, 4.34), (-1.02, 4.30), (-1.52, 3.86)],
          [(-1.65, 3.24), (1.55, 3.24), (1.85, 3.80), (1.28, 4.58), (-1.15, 4.52), (-1.82, 3.90)], "crest", [],
          [[(-1.22, 4.48), (-1.76, 4.00), (-1.88, 4.92)], [(1.32, 4.52), (1.98, 4.98), (1.80, 3.96)]])
    side_in = [(-0.88, 0.52), (0.84, 0.46), (0.96, 2.62), (0.50, 3.38), (-0.34, 3.14), (-0.94, 2.50)]
    side_out = [(-1.12, 0.28), (1.05, 0.20), (1.22, 2.72), (0.62, 3.72), (-0.42, 3.42), (-1.18, 2.62)]
    claw = [[(-0.55, -0.06), (0.50, -0.06), (0.30, 0.40), (-0.34, 0.36)]]
    side_teeth = [[(0.28, 3.56), (0.92, 3.22), (0.98, 4.18)], [(1.17, 1.60), (1.20, 2.30), (1.50, 2.12)], [(0.98, 0.42), (0.70, 0.22), (1.20, 0.0)]]
    shard(P.face(3.5, 0.72, TOP, 26.0), "R", side_in, side_out, "side-r", claw, side_teeth)
    shard(P.face(-3.5, 0.72, TOP, -26.0), "L", mirror(side_in), mirror(side_out), "side-l", claw, [mirror(t) for t in side_teeth])

    # ----------------------------------------------------------------- keyboard, mouse, mat
    kx, ky = KB
    mt = P.top(0.30, ky - 0.02, TOP - 0.015, 0.0)
    add("G_Mat", obsidian, prism(mt, cutrect(0, 0, 5.6, 1.9, 0.24), 0.0, 0.055))
    c.picture("colour", "G_Mat", mt, 0, 0, 5.6, 1.9, "mat", depth=0.055, tol=0.01, cos=0.8)
    add("NeonA_Mat", lava, ring(mt, cutrect(0, 0, 5.68, 1.98, 0.27), cutrect(0, 0, 5.50, 1.80, 0.21), -STEP, 0.035))
    z = TOP + 0.04 - 0.015
    w, d, front, back, margin = 3.6, 1.24, 0.12, 0.28, 0.07
    kb = P.keyboard(c, kx, ky, z, w=w, d=d, layout="tkl", pic="keys", lit=True, case=kit.flat(BASALT, 0.34, top=0.25), caps=kit.flat(BASALT, 0.22),
                    front=front, back=back, margin=margin, key=0.09)
    # the molten light under the keys. (The shared keyboard's own plate stands 0.012 over its case, which on an asset this
    # large counts as one plane with it; this one stands 0.03 over.)
    zc = lambda v: front + (back - front) * (v + d / 2) / d                          # noqa: E731
    wk, dk = kb["w"], kb["d"]
    add("G_Lit_Kb", kit.flat(D.DARK, 0.9), prism(kb["side"], D.ccw([(-dk / 2 - 0.01, zc(-dk / 2) - 0.02), (dk / 2 + 0.01, zc(dk / 2) - 0.02), (dk / 2 + 0.01, zc(dk / 2) + 0.03),
                                                                   (-dk / 2 - 0.01, zc(-dk / 2) + 0.03)]), -wk / 2 - 0.01, wk / 2 + 0.01))
    c.picture("lit", "G_Lit_Kb", kb["top"], 0, 0, wk + 0.02, dk + 0.02, "keyglow", cos=0.6)
    kt = P.top(kx, ky, z - 0.02, 0.0)
    for sx in (-1, 1):                                                               # jagged cheeks of rock at its ends
        cheek = [(sx * 1.78, -0.60), (sx * 1.78, 0.60), (sx * 2.02, 0.74), (sx * 2.20, 0.22), (sx * 2.06, -0.30), (sx * 2.14, -0.70)]
        add("G_KbRock", basalt, kit.loft(kt, [(D.ccw(cheek), 0.0), (grow(D.ccw(cheek), 0.90, (sx * -0.02, 0.0)), 0.34)]))
    P.mouse(c, 2.36, ky - 0.04, z, yaw=-6, body=kit.flat(OBSIDIAN, 0.16, top=0.12), accent=lava, wheel=hot, light="NeonA_Mouse")

    # ----------------------------------------------------------------- a molten orb held in three talons; a cluster of obsidian crystals
    ox, oy, oz, orad = ORB
    add("G_OrbBase", basalt, stratum(rock(ox, oy, 0.50, 0.50, 7, 80), TOP - 0.02, oz - orad + 0.08, top=0.62))
    for k in range(3):
        a = 0.85 + 2 * math.pi * k / 3
        ca, sa = math.cos(a), math.sin(a)
        add("G_Talons", obsidian_hi, kit.loft(UP, [(gon(ox + orad * ca, oy + orad * sa, 0.14, 4, a), TOP + 0.05), (gon(ox + orad * 1.26 * ca, oy + orad * 1.26 * sa, 0.12, 4, a), oz - 0.02),
                                                   (gon(ox + orad * 0.86 * ca, oy + orad * 0.86 * sa, 0.08, 4, a), oz + orad * 0.70),
                                                   (gon(ox + orad * 0.46 * ca, oy + orad * 0.46 * sa, 0.012, 4, a), oz + orad * 1.22)]))
    add("G_Lit_Orb", lava, lathe(UP, ox, oy, [(orad * math.sin(math.pi * t / 8), oz - orad * math.cos(math.pi * t / 8)) for t in range(0, 9)], sides=14, soft=True))
    for i, (dx, dy, h, r, lean) in enumerate(((0.0, 0.0, 1.25, 0.24, (-0.10, 0.05)), (0.26, -0.10, 0.80, 0.17, (0.16, -0.04)), (-0.24, -0.14, 0.60, 0.15, (-0.18, -0.08)),
                                              (0.06, 0.24, 0.48, 0.13, (0.05, 0.16)))):
        add("G_Crystals", obsidian_hi, spire(-3.55 + dx, -0.42 + dy, TOP - 0.02 - 0.016 * i, h, r, lean, sides=5, turn=1.1 * i, flat=0.8))
    add("G_Lit_Ember", lava, stratum(rock(-3.22, -0.80, 0.10, 0.10, 6, 90), TOP - 0.02, TOP + 0.11, top=0.5))
    return c.done()


# --------------------------------------------------------------------------- painting
def molten(p, mask, cell=0.16, seed=5, crustiness=0.55):
    """Lava that has begun to skin over: dark red plates with bright seams between them, the
    seams where a slow noise crosses its middle."""
    if not mask.any():
        return
    q = p.P[mask]
    n = D.jp.noise(q, cell, seed)
    seam = 1.0 - D.jp.smooth(0.0, 0.10, np.abs(n - 0.5) * 2.0)
    wide = 1.0 - D.jp.smooth(0.0, 0.34, np.abs(n - 0.5) * 2.0)
    plate = np.array([0.42, 0.07, 0.02]) * (0.75 + 0.5 * D.jp.noise(q, cell * 2.5, seed + 1))[:, None]
    glow = np.array([1.0, 0.42, 0.06])
    c = plate + (glow - plate) * np.clip(wide * (1.0 - crustiness) + seam, 0.0, 1.0)[:, None]
    p.colour[mask] = c + (np.array([1.0, 0.92, 0.62]) - c) * (seam ** 3)[:, None]


def veins(p, mask, strength, cell=0.55, seed=12, colour=(1.0, 0.42, 0.06)):
    """Cracks in rock with fire in them: thin lines where a noise crosses a level, shown only
    where `strength` (one number a texel, 0..1) lets them."""
    if not mask.any():
        return
    q = p.P[mask]
    n = D.jp.noise(q, cell, seed) + 0.25 * D.jp.noise(q, cell * 0.4, seed + 1)
    line = 1.0 - D.jp.smooth(0.0, 0.030, np.abs(n - 0.62))
    halo = 1.0 - D.jp.smooth(0.0, 0.13, np.abs(n - 0.62))
    k = np.clip(strength, 0.0, 1.0)
    c = p.colour[mask]
    c = 1.0 - (1.0 - c) * (1.0 - np.array(colour) * (0.40 * halo * k)[:, None])
    p.colour[mask] = c + (np.array([1.0, 0.78, 0.36]) - c) * (line * k)[:, None]


def paint(p, c):
    jp = D.jp
    z = p.P[..., 2]
    rock_ = D.part(p, "Strata*", "Caps", "Columns", "Ridge", "Ribs", "Rim", "Crust", "Cone", "G_Stand", "G_Frame", "G_Teeth", "G_KbRock", "G_OrbBase", "G_Kb")
    glassy = D.part(p, "Slab", "SlabUnder", "Spires", "Fangs", "G_Mon", "G_Talons", "G_Crystals", "G_Mouse", "G_Mat")
    slab_top = D.part(p, "Slab") & p.facing((0, 0, 1), 0.9)
    lava = D.part(p, "Neon*")
    hot = D.part(p, "NeonB*")
    molten_ = D.part(p, "Lit_Ember", "G_Lit_Orb", "G_Lit_Ember")
    keys = D.part(p, "G_Keys")

    # what things are made of. Rock: mottled, and the strata bedded (thin darker courses that wander a little)
    p.vary(rock_, 0.10, 0.55, seed=4, warm=0.05)
    p.vary(rock_, 0.05, 0.12, seed=9)
    beds = D.part(p, "Strata*", "Ribs", "Cone", "Ridge")
    if beds.any():
        q = p.P[beds]
        course = np.abs(((q[:, 2] * 4.6 + jp.noise(q, 0.9, 17) * 1.5) % 1.0) - 0.5) * 2.0
        p.colour[beds] = p.colour[beds] * (1.0 - 0.17 * (1.0 - jp.smooth(0.0, 0.22, course)))[:, None]
    # obsidian: black glass, violet-blue where it catches light
    p.vary(glassy, 0.05, 1.3, seed=6)
    jp.gloss(p, glassy & ~slab_top, (-0.45, -0.60, 0.66), power=5.0, amount=0.34, colour=(0.46, 0.44, 1.0))
    jp.gloss(p, glassy & ~slab_top, (0.70, -0.40, 0.30), power=9.0, amount=0.18, colour=(0.70, 0.52, 0.95))
    D.jobs(p, c, "colour")

    # light and shadow; rock and knapped glass are told by their facets, so the light is a little stronger and the edges quiet
    D.shade(p, occlusion=0.78, light=0.26, edge=0.0)
    p.colour[slab_top] = p.colour[slab_top] * 0.66                           # black glass: its top stays dark, and shows the sky in a few sharp bands
    for at, width, amount in ((-3.4, 0.55, 0.10), (-2.5, 0.10, 0.11), (0.3, 0.30, 0.06), (2.9, 0.75, 0.11), (4.0, 0.09, 0.10)):
        p.sheen(slab_top, (0.8, 0.55, 0.0), at, width, amount, colour=(0.50, 0.46, 1.0))
    p.edges(0.020, 0.20, mask=glassy, colour=(0.70, 0.68, 1.0))
    p.edges(0.020, 0.07, mask=rock_)

    # fire in the rock: a few glowing cracks low down, where the pools are, and under the slab
    low = D.part(p, "Strata*", "Ribs", "Rim", "Crust")
    veins(p, low, (1.0 - jp.smooth(0.10, 1.1, z[low])) * 0.65, cell=1.2, seed=12)
    stone = D.part(p, "G_Mouse")                                             # the mouse is a lava stone: fine cracks of fire in it
    veins(p, stone, np.full(int(stone.sum()), 0.42), cell=0.34, seed=41)
    under = D.part(p, "SlabUnder")
    veins(p, under, np.full(int(under.sum()), 0.6), cell=1.2, seed=31)

    # what is lit is painted lit
    lit = D.lit(p)
    p.colour[lit] = p.base[lit]
    D.jobs(p, c, "lit")
    if lava.any():                                                          # lava is hottest in its middle; in the game it is plain Neon
        e = np.where(np.isfinite(p.edge), p.edge, 1.0)
        orange = lava & ~hot
        p.colour[orange] = jp.mix(np.array([0.86, 0.20, 0.02]), np.array([1.0, 0.50, 0.08]), jp.smooth(0.0, 0.07, e[orange])[:, None])
        p.colour[hot] = jp.mix(np.array([1.0, 0.66, 0.18]), np.array([1.0, 0.93, 0.66]), jp.smooth(0.0, 0.05, e[hot])[:, None])
    molten(p, molten_, cell=0.15, seed=5, crustiness=0.40)

    # and its heat falls on everything near: orange close by, a wide red beyond. The mat's and the mouse's thin lines throw little
    small = D.part(p, "NeonA_Mat", "NeonA_Mouse", "NeonA_Bar", "NeonB_Spark")
    seams = D.part(p, "NeonA_Seam", "NeonA_Crack")
    fire = (lava & ~small & ~seams) | molten_
    rest = ~(lit | lava | molten_ | keys)
    p.spill(fire, (0.75, 0.10, 0.04), radius=1.1, amount=0.22, onto=rest, points=1200, seed=4)
    p.spill(fire, (1.0, 0.46, 0.08), radius=0.45, amount=0.85, onto=rest, points=2400, seed=3)
    p.spill(seams, (1.0, 0.40, 0.07), radius=0.24, amount=0.75, onto=rest, points=1600, seed=5)
    p.spill(small, (1.0, 0.42, 0.08), radius=0.16, amount=0.60, onto=rest, points=500, seed=6)
    jp.bounce(p, rest & D.part(p, "Slab", "SlabUnder", "Strata*", "Ribs") & (z < TOP - 0.1), colour=(1.0, 0.42, 0.10), amount=0.20)
    screens = D.part(p, "G_Screen*")
    p.spill(screens, (1.0, 0.45, 0.12), radius=0.6, amount=0.30, onto=rest & D.part(p, "G_Frame", "G_Teeth", "G_Stand", "G_Kb", "G_KbRock", "Slab", "G_Mat"), points=700, seed=8)
    glow = D.part(p, "G_Lit_Kb")
    p.spill(glow, (1.0, 0.40, 0.08), radius=0.10, amount=0.55, onto=keys | D.part(p, "G_Kb"), points=500, seed=9)
