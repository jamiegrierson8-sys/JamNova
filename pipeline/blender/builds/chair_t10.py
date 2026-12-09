"""Chair tier 10 (C77): the inferno throne, for the inferno desk.

The desk is a volcanic outcrop made to serve as a desk; its chair is the seat of whoever rules
it. In order of importance: the BACK, a wall of hexagonal basalt columns like organ pipes, of
uneven heights, with lava glowing in every crack between them and a crown of black glass shards
fanning out of its top (the silhouette, front and back alike: a player at the desk is seen from
behind); the LAVA, which also wells out under the seat and falls from two molten embers down the
front of the arms into pools at their feet; then the obsidian seat block, the arms that end in
talons gripping the embers, and the ember-red cushions with a gold welt and the desk's flame in
gold, which say that it is still a chair.

The orange lava leaves as NeonA, its yellow-white hottest parts (the embers, the cores of the
falls and cracks, a few molten column heads) as NeonB. Nothing floats.

The sitter looks to +Y; the back is at -Y. The origin is on the floor under the middle of the seat.
"""
import math
import sys

import bmesh
import numpy as np

import desk_v3_t10 as T10          # the inferno desk (read only): its shapes of rock and its ways of painting fire
import props_v1 as H
from props_v1 import UP, Frame, chamfer, jp, kit, prism, ring, soft

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-10-v1", "CHAIR10", 8.5
LAVA, HOT, OBSIDIAN, BASALT, CRUST, ASH, EMBER = (H.X[i] for i in range(7))
NEON = {"A": (255, 106, 16), "B": (255, 214, 110)}
STEP = 0.016
# one texture covers a throne eight studs tall: what is hidden or barely seen (undersides, the seat block's top) gets little of it
WEIGHTS = {"Cushion*": 1.5, "Welt": 0.7, "Columns": 1.0, "Stubs": 0.7, "Spires": 0.7, "Block": 1.0, "BlockTop": 0.3, "Arms": 1.0, "Plinth": 0.6, "PlinthUnder": 0.1, "Talons": 0.6, "Rim": 0.4, "Neon*": 0.15}
ATTACH = {"Seat": dict(at=(0.0, 0.20, 2.04), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(tier=10, name="Inferno throne", category="chair", desk="desk-tier-10-v3",
            notes="Basalt columns with lava in the cracks, a crown of obsidian shards, embers held in talons. NeonGlowA is orange lava, NeonGlowB its yellow-white cores.")
WITH = [dict(slug="desk-tier-10-v3", at=(0.0, 2.95, 0.0))]
VIEWS_WITH = [("at the desk, from behind", (-0.6, -1.0, 0.55)), ("from the side", (1.0, -0.25, 0.3)), ("from the front", (0.7, 1.0, 0.5))]
VIEWS = [("front left", (-0.7, 1.0, 0.40)), ("back right", (0.75, -1.0, 0.45)), ("front", (0.0, 1.0, 0.18)), ("back", (0.0, -1.0, 0.22)), ("side", (1.0, 0.05, 0.22)), ("above", (0.25, 0.6, 1.3))]

# ----------------------------------------------------------------------------- the back: columns on a honeycomb
S, R = 0.60, 0.285                                                # the honeycomb's pitch and a column's radius: a crack of 0.10 is left between flats
Y0 = -1.35                                                        # the front row; the back row stands half a pitch aside and 0.52 behind
Y1 = Y0 - S * math.sin(math.pi / 3)
FRONT = {-3: 3.35, -2: 4.75, -1: 5.95, 0: 6.25, 1: 5.70, 2: 4.95, 3: 3.15}
BACK = {-3: 5.45, -2: 6.75, -1: 7.35, 0: 7.05, 1: 6.45, 2: 5.15}
COLS = [(i * S, Y0, h, (i % 3)) for i, h in FRONT.items()] + [((i + 0.5) * S, Y1, h, ((i + 1) % 3)) for i, h in BACK.items()]      # x, y, top, a number for small differences
CROWN = [(0.0, -1.62, 5.85, 2.62, 0.46, 0.04), (-0.62, -1.60, 5.60, 2.05, 0.37, -0.46), (0.62, -1.60, 5.45, 1.80, 0.37, 0.50), (-1.20, -1.62, 4.75, 1.85, 0.35, -0.62),
         (1.20, -1.62, 4.65, 1.60, 0.35, 0.66), (-1.76, -1.48, 2.95, 2.15, 0.33, -0.36), (1.76, -1.48, 2.90, 1.85, 0.33, 0.38)]              # x, y, foot, height, radius, lean in x
PAD = [(-1.10, -0.92), (1.10, -0.92), (1.20, 0.50), (1.12, 1.30), (0.70, 1.44), (-0.70, 1.44), (-1.12, 1.30), (-1.20, 0.50)]                # the seat cushion
BACKPAD = [(-0.82, 2.22), (0.82, 2.22), (0.88, 3.50), (0.60, 4.20), (0.0, 4.72), (-0.60, 4.20), (-0.88, 3.50)]                              # the back cushion, in its own plane
BACKFR = Frame((0.0, -1.08, 0.0), (0.0, 1.0, 0.0))
BLOCK = [(-1.50, -1.15), (-0.60, -1.30), (0.60, -1.30), (1.50, -1.15), (1.62, 0.20), (1.45, 1.25), (0.75, 1.58), (-0.75, 1.58), (-1.45, 1.25), (-1.62, 0.20)]
ARM = [(1.26, -1.22), (2.08, -1.18), (2.12, -0.30), (2.00, 0.46), (1.36, 0.52), (1.24, -0.35)]                                              # the right arm's foot
ORB = (1.66, 0.16, 2.82, 0.31)                                    # the right ember: x, y, z, radius
PLINTH = [(-1.62, -2.20), (1.62, -2.20), (2.12, -1.55), (2.14, 0.90), (1.78, 1.72), (0.90, 2.08), (-0.90, 2.08), (-1.78, 1.72), (-2.14, 0.90), (-2.12, -1.55)]


def mirror(poly):
    return [(-x, y) for x, y in poly][::-1]


def knapped(poly, k, seed, amp=0.05):
    """The outline scaled, each point struck a little in or out: the flakes of a knapped edge."""
    rng = np.random.default_rng(seed)
    return [(x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)) for x, y in T10.grow(poly, k)]


def plate(a, b, along, across, z0, z1):
    """Lava in the crack between two columns at a and b: a block across the line between them."""
    a, b = np.array(a), np.array(b)
    m, u = (a + b) / 2, (b - a) / np.linalg.norm(b - a)
    v = np.array([-u[1], u[0]])
    return prism(UP, [tuple(m + u * su * along + v * sv * across) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z0, z1)


def ember(ox, oy, oz, r, seed):
    """A lump of molten rock."""
    return kit.loft(UP, [(T10.rock(ox, oy, r * 0.50, r * 0.50, 7, seed, 0.10), oz - r), (T10.rock(ox, oy, r, r, 7, seed + 1, 0.12), oz - r * 0.35),
                         (T10.rock(ox, oy, r * 0.95, r * 0.95, 7, seed + 2, 0.12, turn=0.3), oz + r * 0.35), (T10.rock(ox, oy, r * 0.42, r * 0.42, 7, seed + 3, 0.10, turn=0.5), oz + r * 0.98)])


JOINTS = {1: 3.30, 2: 5.15, 3: 5.60, 5: 3.90, 7: 3.45, 8: 4.10, 10: 5.25, 12: 2.65}       # column number: the height at which it has broken across, and glows


def cracks():
    """The cracks between neighbouring columns: (i, j, how high the lava stands in it)."""
    out = []
    for i, (xa, ya, ta, _) in enumerate(COLS):
        for j, (xb, yb, tb, _) in enumerate(COLS[i + 1:], i + 1):
            if math.hypot(xb - xa, yb - ya) > S * 1.1:
                continue
            low, r = min(ta, tb), ((i * 7 + j * 3) % 5) / 4
            behind = ya < Y0 - 0.1 and yb < Y0 - 0.1                     # a crack in the back row is seen only from behind, whole: let its lava stand at any height
            rise = low * ((0.36 + 0.56 * r) if behind else (0.72 + 0.22 * r)) + 0.019 * (len(out) % 6)       # no two stand at one level
            for k in (i, j):                                             # nor level with the faces of a break in either column
                if k in JOINTS and abs(rise - JOINTS[k]) < 0.11:
                    rise = JOINTS[k] + 0.11 + 0.019 * (len(out) % 6)
            out.append((i, j, round(min(rise, low - 0.12), 3)))
    return out


def column(k):
    """Column k, as one or (if it has broken across, `JOINTS`) two lengths, the upper a little out of true. Each
    is cut round at the level of the lava in the cracks beside it: below that level the face against the lava is
    wholly buried, and the painter drops it; above it the face is seen and kept."""
    x, y, top, n = COLS[k]
    turn = math.pi / 6 + 0.03 * (n - 1)                                                 # a corner to the front, flats to the neighbours
    levels = sorted({rise for i, j, rise in cracks() if k in (i, j)})
    zj = JOINTS.get(k)
    lengths = [(x, y, 0.10 + 0.012 * k, top, turn)] if zj is None else [(x, y, 0.10 + 0.012 * k, zj - 0.035, turn), (x + 0.012 * (1 - n), y - 0.010, zj + 0.035, top, turn + 0.035 * (1 if k % 2 else -1))]
    out = []
    for cx, cy, za, zb, t in lengths:
        bm = T10.column(cx, cy, R, za, zb, t)
        for level in levels:
            if za + 0.06 < level < zb - 0.08:
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, level), plane_no=(0, 0, 1))
        out.append(bm)
    return out


def make():
    c = H.Asset(MOD)
    add = c.add
    obsidian, obsidian_hi = kit.flat(OBSIDIAN, 0.12, top=0.08), kit.flat(OBSIDIAN, 0.34, top=0.18)
    basalt, basalt_d, ash = kit.flat(BASALT, 0.27, top=0.30), kit.flat(BASALT, 0.13, top=0.26), kit.flat(ASH, 0.20, top=0.30)
    crust = kit.flat(CRUST, 0.30, top=0.25)
    lava, hot = kit.flat(LAVA, 0.62), kit.flat(HOT, 0.70)

    # ----------------------------------------------------------------- the plinth, and the lava that wells out under the seat
    plinth, under = T10.split(T10.stratum(PLINTH, 0.0, 0.42, belly=1.015, top=0.965, at=0.5), lambda f: f.normal.z < -0.98)
    add("Plinth", crust, plinth)
    add("PlinthUnder", kit.flat(CRUST, 0.12), under)
    add("NeonA_Seam", lava, ring(UP, T10.grow(BLOCK, 0.985), T10.grow(BLOCK, 0.70), 0.39, 0.50))
    add("NeonB_Seam", hot, ring(UP, T10.grow(BLOCK, 0.93), T10.grow(BLOCK, 0.72), 0.44, 0.53))

    # ----------------------------------------------------------------- the seat: a block of knapped obsidian
    block, top = T10.split(kit.loft(UP, [(knapped(BLOCK, 0.90, 1, 0.03), 0.47), (knapped(BLOCK, 1.05, 2, 0.07), 0.92), (knapped(BLOCK, 0.975, 3, 0.07), 1.38), (knapped(BLOCK, 1.0, 4, 0.04), 1.66),
                                         (T10.grow(BLOCK, 0.94), 1.78)]), lambda f: f.normal.z > 0.98)
    add("Block", obsidian, block)
    add("BlockTop", kit.flat(OBSIDIAN, 0.16), top)                 # all but a rim of it is under the cushion
    c.soft("CushionSeat", c.t(EMBER, 0.30, 0.95), soft.cushion(UP, PAD, 1.76, 1.985, back=0.06, front=0.11, bulge=0.05, n=32, levels=1, convex=True))
    add("Welt", c.t(H.GOLD, 0.40, 0.95), kit.loft(UP, [(T10.grow(PAD, 0.90), 1.782), (T10.grow(PAD, 1.035), 1.832), (T10.grow(PAD, 0.90), 1.882)]))
    c.soft("CushionBack", c.t(EMBER, 0.30, 0.95), soft.cushion(BACKFR, BACKPAD, 0.0, 0.22, back=0.05, front=0.10, bulge=0.05, n=32, levels=1))
    add("Welt", c.t(H.GOLD, 0.40, 0.95), kit.loft(BACKFR, [(H.ccw(T10.grow(BACKPAD, 0.88)), 0.034), (H.ccw(T10.grow(BACKPAD, 1.045)), 0.078), (H.ccw(T10.grow(BACKPAD, 0.88)), 0.122)]))
    c.picture("colour", "CushionBack", BACKFR, 0.0, 3.40, 1.04, 1.35, "flame", cos=0.55)

    # ----------------------------------------------------------------- the back: basalt columns, lava in the cracks, molten heads
    turn = math.pi / 6
    for k, (x, y, top, n) in enumerate(COLS):
        add("Columns", (basalt, basalt_d, ash)[(k * 2 + n) % 3] if top < 7.0 else basalt, *column(k))
        if k in JOINTS:
            add("NeonA_Joint", lava, prism(UP, T10.gon(x, y, R * 0.90, 6, turn), JOINTS[k] - 0.07, JOINTS[k] + 0.07))
        if top in (4.75, 4.95, 5.45, 5.15, 3.35, 3.15):               # the lower columns at the shoulders are molten at the head
            add("NeonB_Head", hot, prism(UP, T10.gon(x, y, R * 0.52, 6, turn), top - 0.04, top + 0.022))
    for i, j, rise in cracks():                                       # the lava fills a crack from mouth to mouth: a column face it stands against is wholly buried, never a sliver
        a, b = COLS[i][:2], COLS[j][:2]
        add("NeonA_Crack", lava, plate(a, b, 0.095, 0.150, 0.30 + STEP * ((i + j) % 4), rise))
        add("NeonB_Crack", hot, plate(a, b, 0.070, 0.170, 0.20 + 0.013 * ((i * 3 + j) % 7), rise * (0.24 + 0.11 * ((i + j) % 3))))
    # the crown: shards of black glass standing between the two rows, fanning out
    for k, (x, y, foot, h, r, lean) in enumerate(CROWN):
        add("Spires", obsidian_hi if k % 2 else kit.flat(OBSIDIAN, 0.24, top=0.15), T10.spire(x, y, foot, h, r, (lean, -0.04 if k % 2 else 0.05), sides=6, turn=0.10 * (1 if lean < 0 else -1), flat=0.55))

    # ----------------------------------------------------------------- the arms: basalt, an ember held in talons, lava falling from it
    for sx in (-1, 1):
        foot = ARM if sx > 0 else mirror(ARM)
        add("Arms", basalt, kit.loft(UP, [(knapped(foot, 1.0, 10 + sx, 0.02), 0.40 - STEP), (knapped(foot, 1.035, 12 + sx, 0.03), 1.45), (knapped(foot, 1.0, 14 + sx, 0.03), 2.30), (T10.grow(foot, 0.93), 2.55)]))
        ox, oy, oz, orad = sx * ORB[0], ORB[1], ORB[2], ORB[3]
        add("NeonB_Ember", hot, ember(ox, oy, oz, orad, 40 + sx))
        for k in range(3):                                          # three talons: two beside, one behind; the front is left open for the lava
            a = math.radians(30 + 120 * k)
            ca, sa = math.cos(a), math.sin(a)
            add("Talons", obsidian_hi, kit.loft(UP, [(T10.gon(ox + orad * 0.95 * ca, oy + orad * 0.95 * sa, 0.17, 4, a), 2.44 + 0.02 * k), (T10.gon(ox + orad * 1.24 * ca, oy + orad * 1.24 * sa, 0.15, 4, a), oz - 0.04),
                                                    (T10.gon(ox + orad * 0.90 * ca, oy + orad * 0.90 * sa, 0.10, 4, a), oz + orad * 0.72),
                                                    (T10.gon(ox + orad * 0.42 * ca, oy + orad * 0.42 * sa, 0.014, 4, a), oz + orad * 1.30)]))
        # fins of black glass along the arm's outer edge, falling towards the front (the sitter's arm lies inside them)
        for k, (y, h, r) in enumerate(((-0.92, 1.05, 0.30), (-0.50, 0.80, 0.26), (-0.14, 0.52, 0.21))):
            add("Spires", obsidian_hi if k % 2 else kit.flat(OBSIDIAN, 0.24, top=0.15), T10.spire(sx * 1.93, y, 2.36 - STEP * k, h, r, (sx * 0.10, -0.16), sides=5, turn=math.pi / 2 + sx * 0.25, flat=0.55))
        add("NeonA_Lip", lava, prism(UP, [(ox - 0.15, oy + 0.08), (ox + 0.15, oy + 0.08), (ox + 0.19, oy + 0.40), (ox - 0.19, oy + 0.40)], 2.42, 2.61))
        ribbon, core = T10.fall(ox, oy + 0.36, 2.595, "y", 1, 0.40, t=0.24, z0=0.43)
        add("NeonA_Fall", lava, ribbon)
        add("NeonB_Fall", hot, core)
        pool = T10.rock(ox - sx * 0.04, oy + 0.72, 0.42, 0.34, 8, 20 + sx, jitter=0.10)
        add("Rim", crust, ring(UP, T10.grow(pool, 1.15), T10.grow(pool, 0.88), 0.40, 0.56))
        add("NeonA_Pool", lava, prism(UP, T10.grow(pool, 0.92), 0.40 + STEP, 0.462))
        add("NeonB_Pool", hot, prism(UP, T10.rock(ox - sx * 0.04, oy + 0.72, 0.26, 0.20, 6, 30 + sx, jitter=0.10), 0.43, 0.482))
        # two broken stubs of column at the seat's front corner, the taller molten at the head
        for k, (x, y, r, top) in enumerate(((1.30, 1.72, 0.19, 0.88 + 0.07 * sx), (1.66, 1.50, 0.165, 0.63))):
            add("Stubs", basalt if k else basalt_d, T10.column(sx * x, y, r, 0.02 + STEP * k, top, 0.2 + 0.3 * k))
            if not k:
                add("NeonB_Head", hot, prism(UP, T10.gon(sx * x, y, r * 0.52, 6, 0.2), top - 0.04, top + 0.022))
    return c.done()


# --------------------------------------------------------------------------- painting
def joints(p, mask):
    """Basalt columns break across: two or three fine dark joints a column, each at its own heights."""
    if not mask.any():
        return
    q = p.P[mask]
    centres = np.array([(x, y) for x, y, _, _ in COLS])
    k = np.argmin(((q[:, None, :2] - centres[None, :, :]) ** 2).sum(axis=2), axis=1)
    line = np.zeros(len(q))
    for m, pitch in ((0, 1.9), (1, 2.6)):
        at = (q[:, 2] + (k * 0.731 + m * 0.37) % pitch) % pitch
        line = np.maximum(line, 1.0 - jp.smooth(0.0, 0.016, np.abs(at - pitch / 2)))
    p.colour[mask] = p.colour[mask] * (1.0 - 0.42 * line)[:, None]


def paint(p, c):
    z = p.P[..., 2]
    rock_ = H.part(p, "Columns", "Stubs", "Arms", "Plinth", "PlinthUnder", "Rim")
    glassy = H.part(p, "Block", "BlockTop", "Spires", "Talons")
    cushion = H.part(p, "Cushion*")
    welt = H.part(p, "Welt")
    lava, hot = H.part(p, "Neon*"), H.part(p, "NeonB*")

    # what things are made of. Rock: slow patches, the columns jointed
    p.vary(rock_, 0.10, 0.55, seed=4, warm=0.05)
    p.vary(rock_, 0.05, 0.12, seed=9)
    joints(p, H.part(p, "Columns"))
    # obsidian: black glass, violet-blue where it catches light
    p.vary(glassy, 0.05, 1.3, seed=6)
    jp.gloss(p, glassy, (-0.45, 0.60, 0.66), power=5.0, amount=0.34, colour=(0.46, 0.44, 1.0))
    jp.gloss(p, glassy, (0.70, -0.40, 0.30), power=9.0, amount=0.18, colour=(0.70, 0.52, 0.95))
    # the cushions: velvet, deeper in the middle of its nap, a sheen where it turns to the light
    if cushion.any():
        q = p.P[cushion]
        nap = 0.95 + 0.10 * jp.noise(q, 0.45, 21)
        p.colour[cushion] = np.clip(p.colour[cushion] * nap[:, None], 0, 1)
        jp.gloss(p, cushion, (-0.30, 0.55, 0.78), power=3.0, amount=0.16, colour=(1.0, 0.45, 0.30))
    H.jobs(p, c, "colour")

    # light and shadow; rock and knapped glass are told by their facets, so the light is a little stronger and the edges quiet
    H.shade(p, occlusion=0.78, light=0.26, edge=0.0)
    p.edges(0.020, 0.22, mask=glassy, colour=(0.70, 0.68, 1.0))
    p.edges(0.020, 0.08, mask=rock_)
    p.edges(0.014, 0.40, mask=welt, colour=(1.0, 0.95, 0.70))

    # fire in the rock: glowing cracks low in the plinth and the arms
    low = H.part(p, "Plinth", "Arms", "Rim")
    T10.veins(p, low, (1.0 - jp.smooth(0.25, 1.9, z[low])) * 0.55, cell=1.0, seed=12)

    # what is lit is painted lit: lava is hottest in its middle (in the game it is plain Neon)
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
    if lava.any():
        e = np.where(np.isfinite(p.edge), p.edge, 1.0)
        orange = lava & ~hot
        p.colour[orange] = jp.mix(np.array([0.86, 0.20, 0.02]), np.array([1.0, 0.50, 0.08]), jp.smooth(0.0, 0.07, e[orange])[:, None])
        p.colour[hot] = jp.mix(np.array([1.0, 0.66, 0.18]), np.array([1.0, 0.93, 0.66]), jp.smooth(0.0, 0.05, e[hot])[:, None])
        lump = H.part(p, "NeonB_Ember")                              # the embers: one heat, brightest above
        p.colour[lump] = jp.mix(np.array([1.0, 0.70, 0.22]), np.array([1.0, 0.95, 0.70]), np.clip(0.5 + 0.5 * p.N[lump][:, 2], 0, 1)[:, None])

    # and its heat falls on everything near: orange close by, a wide red beyond
    rest = ~(lit | lava)
    cracks = H.part(p, "NeonA_Crack", "NeonB_Crack")
    fire = lava & ~cracks
    p.spill(fire, (0.75, 0.10, 0.04), radius=1.0, amount=0.22, onto=rest & ~cushion, points=1000, seed=4)
    p.spill(fire, (1.0, 0.46, 0.08), radius=0.42, amount=0.85, onto=rest, points=2000, seed=3)
    p.spill(cracks, (1.0, 0.40, 0.07), radius=0.22, amount=0.80, onto=rest & H.part(p, "Columns", "Spires"), points=2400, seed=5)
    jp.bounce(p, rest & H.part(p, "Block", "Arms") & (z < 1.6), colour=(1.0, 0.42, 0.10), amount=0.22)
