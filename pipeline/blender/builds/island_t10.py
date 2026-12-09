"""Island tier 10 (C77): the cosmic kitchen's island, a meteorite that never landed.

A slab of meteorite hangs in the air: its top cut flat and polished to night stone, its cut edge
gilded, its underside left as it fell, a rough keel of dark rock narrowing to a point. Under the
point burns the core that holds it up: a small star gripped in a gold claw, on a landing stone of
night stone rimmed with gold. The star's light is painted up the keel (the rock's seams glow
where they are near it) and pooled on the stone. Round the slab, a hand below its top, runs a
slim gold orbit rail, slightly tilted, and on it rides one small ringed planet.

What matters, in order: the dark slab hanging over a point of light (what it is, from across the
room), the gold rail with its planet (the tier, and the kitchen it belongs to), the two work
places drawn on the top as orbits, clear of everything.

The origin is the middle of its footprint on the floor: 7.9 x 3.5, top at 3.20. Finished all round.
"""
import math
import sys

import numpy as np

import oven_t10 as O
import props_v1 as H
from counter_t10 import tail
from oven_t10 import FIRE, GOLDC, METEOR, NIGHT, TEAL, TOP, ball, circle
from props_v1 import UP, Frame, jp, kit, lathe, ring

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "counters", "island-tier-10-v1", "ISLAND10", 3.6
NEON = {"A": (255, 190, 80)}
A_, B_ = 3.74, 1.54                                              # the slab: half its length and depth
KEEL = 1.96                                                      # the keel's point: the slab hangs clear of the star
SHARDS = [(-1.10, 0.48, 1.60, 0.19, 0.30, (0.3, 0.2, 0.93)), (1.22, -0.42, 1.44, 0.15, 0.24, (-0.4, 0.1, 0.9)), (1.05, 0.62, 1.64, 0.12, 0.20, (0.1, -0.5, 0.86))]   # x, y, z, radius, half height, axis
FLOATING = 3                                                     # the three shards (the slab hangs too, a hand inside its rail, which touches nothing but its planet)
BAND = 3.02                                                      # the gilded cut edge runs from here to the top
CORE, CR = (0.0, 0.0, 1.10), 0.50                                # the star under the keel
PA, PB, PZ = 3.45, 1.50, 0.18                                    # the landing stone: an ellipse, its top
RA, RB, RZ, TILT = 3.90, 1.70, 2.84, math.radians(1.3)           # the orbit rail: half its size (to its middle), its height, its tilt
WORK = 2.40
PLANET = math.radians(-38)                                       # where the planet rides, as an angle round the rail
SHELF = (-2.15, 0.0)
ATTACH = {"Work1": dict(at=(-WORK, 0.0, TOP), yaw=0.0, note="the work place on the left, drawn as an orbit; 2.6 x 3.0 clear"),
          "Work2": dict(at=(WORK, 0.0, TOP), yaw=0.0, note="the work place on the right, drawn as an orbit; 2.6 x 3.0 clear"),
          "Shelf": dict(at=(SHELF[0], SHELF[1], PZ), yaw=0.0, note="on the landing stone under the slab, in the gold circle left of the core; 1.4 wide, 1.4 deep, 1.5 clear")}
WEIGHTS = {"Slab": 1.25, "Shard": 0.8, "Pad": 0.75, "Rail": 0.5, "Planet": 1.0}
INFO = dict(tier=10, name="Meteorite island", category="island", slot="8.0 x 3.6; top at 3.20",
            notes="7.9 x 3.5, finished all round: a slab of meteorite hanging over a star in a gold claw (three shards hang beside it), on a landing stone 6.9 x 3.0. Nothing opens. "
                  "ISLAND10_NeonGlowA is the star under the slab.")
VIEWS = [("front left", (-0.7, -1.0, 0.4)), ("front right", (0.8, -1.0, 0.25)), ("above", (-0.15, -0.6, 1.3)), ("low", (0.5, -1.0, 0.04)), ("end", (1.0, -0.2, 0.2)), ("back", (-0.6, 1.0, 0.3))]
N = 28


def _rnd(k, seed):
    v = math.sin(k * 127.1 + seed * 311.7) * 43758.5453
    return v - math.floor(v)


def blob(a, b, scale=1.0, rough=0.0, seed=0, e=4.0, n=N, dx=0.0, dy=0.0):
    """A rounded oblong (a superellipse), counter-clockwise; `rough` moves each point in or out."""
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        cs, sn = math.cos(t), math.sin(t)
        f = scale * (1.0 + rough * (2 * _rnd(k, seed) - 1))
        out.append((dx + a * math.copysign(abs(cs) ** (2 / e), cs) * f, dy + b * math.copysign(abs(sn) ** (2 / e), sn) * f))
    return out


def railpoint(fr, t, a=RA, b=RB):
    cs, sn = math.cos(t), math.sin(t)
    return fr.p(a * math.copysign(abs(cs) ** 0.5, cs), b * math.copysign(abs(sn) ** 0.5, sn), 0.0)


def make():
    c = H.Asset(MOD)
    add = c.add
    rock, stone, gold_ = c.t(METEOR, 0.30, 0.80), kit.flat(NIGHT, 0.5), kit.flat(GOLDC, 0.7)
    fire = kit.flat(FIRE, 0.95)

    # the slab: polished top, a cut edge, then the rock as it fell, narrowing to a point over the star
    add("Slab", rock, kit.loft(UP, [(blob(A_, B_, 0.07, 0.0, 9), KEEL), (blob(A_, B_, 0.30, 0.20, 8, dx=0.14), 2.10), (blob(A_, B_, 0.56, 0.15, 7, dx=-0.16, dy=0.06), 2.30),
                                    (blob(A_, B_, 0.78, 0.10, 6, dx=0.10), 2.50), (blob(A_, B_, 0.92, 0.06, 5), 2.68), (blob(A_, B_, 0.975, 0.03, 4), 2.86),
                                    (blob(A_, B_, 1.0), BAND), (blob(A_, B_, 1.0), TOP - 0.03), (blob(A_, B_, 0.992), TOP)]))
    # the star, in a gold claw on a foot; the landing stone under it
    add("Pad", stone, kit.loft(UP, [(blob(PA, PB, 1.0, e=2.0, n=36), 0.0), (blob(PA, PB, 1.0, e=2.0, n=36), PZ - 0.05), (blob(PA, PB, 0.988, e=2.0, n=36), PZ)]))
    add("Cradle", gold_, lathe(UP, 0, 0, [(0.66, PZ - 0.012), (0.66, PZ + 0.05), (0.42, PZ + 0.10), (0.25, PZ + 0.24), (0.25, PZ + 0.30), (0.36, PZ + 0.40), (0.30, PZ + 0.47), (0.0, PZ + 0.47)], sides=16))
    for k in range(4):
        a = math.pi / 4 + math.pi / 2 * k
        ca, sa = math.cos(a), math.sin(a)
        add("Prong", gold_, *tail((0.30 * ca, 0.30 * sa, PZ + 0.40), (0.86 * ca, 0.86 * sa, 0.86), (0.45 * ca, 0.45 * sa, CORE[2] + 0.20), 0.062, 0.034, n=5, sides=6))
        add("Prong", gold_, ball((0.45 * ca, 0.45 * sa, CORE[2] + 0.21), 0.062, sides=8, n=4))
    add("NeonA_Core", fire, ball(CORE, CR, sides=16, n=8))
    for sx, sy, sz, r, h, axis in SHARDS:                         # shards of the same rock, hanging in the star's light
        add("Shard", rock, lathe(Frame((sx, sy, sz), axis), 0, 0, [(0.0, -h), (r * 0.72, -h * 0.40), (r, h * 0.15), (r * 0.45, h * 0.70), (0.0, h)], sides=5))

    # the orbit rail: a slim gold band round the slab, a little tilted, touching nothing; one ringed planet rides it
    fr = Frame((0.0, 0.0, RZ), (math.sin(TILT), 0.0, math.cos(TILT)), up=(0, 1, 0))
    add("Rail", gold_, ring(fr, blob(RA + 0.05, RB + 0.05, n=44), blob(RA - 0.05, RB - 0.05, n=44), -0.034, 0.034))
    pc = railpoint(fr, PLANET, RA + 0.04, RB + 0.04)
    centre = (pc[0], pc[1], pc[2] + 0.03)
    add("Planet", c.t(TEAL, 0.45, 0.95), ball(centre, 0.20, sides=12, n=6))
    add("PlanetRing", gold_, ring(Frame(centre, (0.30, -0.42, 0.86), up=(0, 1, 0)), circle(0, 0, 0.345, 18), circle(0, 0, 0.245, 18), -0.012, 0.012))
    return c.done()


def _ellipse(x, y, a, b, e0):
    """The distance (about) of each texel from the ellipse of half-sizes a * e0, b * e0 round the middle."""
    e = np.hypot(x / a, y / b) + 1e-9
    g = np.hypot(x / (a * a), y / (b * b)) / e + 1e-9
    return np.abs(e - e0) / g


def _line(p, mask, d, w=0.011, t=0.62):
    m = mask & (d < w + 0.006)
    if m.any():
        a = np.clip((w - d[m]) / 0.006 + 0.5, 0, 1)[:, None]
        p.colour[m] = p.colour[m] * (1 - a) + O.goldmix(np.full(int(m.sum()), t)) * a


def paint(p, c):
    x, y, z = p.P[..., 0], p.P[..., 1], p.P[..., 2]
    slab, pad = H.part(p, "Slab"), H.part(p, "Pad")
    top = slab & (z > TOP - 0.004)
    band = slab & (z > BAND - 0.004) & ~top
    rock = (slab & ~top & ~band) | H.part(p, "Shard")
    dcore = np.sqrt((x - CORE[0]) ** 2 + (y - CORE[1]) ** 2 + (z - CORE[2]) ** 2)

    # the top: night stone; each work place an orbit with twelve marks; between them a sun and three small orbits, a planet on each
    O.night(p, top, seed=6)
    for wx in (-WORK, WORK):
        q = np.hypot(x - wx, y)
        _line(p, top, np.abs(q - 1.20))
        _line(p, top, np.abs(q - 1.27), w=0.005)
        a = np.arctan2(y, x - wx)
        tick = top & (q > 1.06) & (q < 1.16) & (np.abs(O._frac(a / (2 * np.pi) * 12 + 0.5) - 0.5) * 2 * np.pi / 12 * q < 0.013)
        if tick.any():
            p.colour[tick] = O.goldmix(np.full(int(tick.sum()), 0.66))
    q = np.hypot(x, y)
    for r in (0.34, 0.56, 0.80):
        _line(p, top, np.abs(q - r), w=0.007)
    O.spark(p, top, x, y, 0.0, 0.0, 0.26)
    for r, deg, col in ((0.34, 200, (0.96, 0.94, 0.86)), (0.56, 40, (0.36, 0.84, 0.80)), (0.80, 300, (0.96, 0.52, 0.34))):
        m = top & (np.hypot(x - r * math.cos(math.radians(deg)), y - r * math.sin(math.radians(deg))) < 0.055)
        p.fill(m, col)
    for sx, sy, r in ((-0.95, 1.22, 0.07), (1.02, -1.25, 0.08), (0.70, 1.30, 0.06), (-3.35, -0.75, 0.07), (3.40, 0.62, 0.08), (-0.80, -1.28, 0.06)):
        O.spark(p, top, x, y, sx, sy, r)
    O.gold(p, band)
    # the rock: dark, each facet a tone of its own, pitted; seams of gold
    if rock.any():
        P, Nn = p.P[rock], p.N[rock]
        facet = 0.74 + 0.42 * np.clip(Nn[:, 0] * -0.45 + Nn[:, 1] * -0.55 + Nn[:, 2] * 0.35 + 0.45, 0, 1)
        col = p.colour[rock] * (facet * (0.90 + 0.22 * jp.noise(P, 0.35, 3)))[:, None]
        pit = np.clip((jp.noise(P, 0.16, 12) - 0.66) / 0.10, 0, 1)[:, None]
        col = col * (1 - 0.45 * pit)
        seam = np.clip((0.011 - np.abs(jp.noise(P, 0.95, 21) - 0.5)) / 0.005, 0, 1)[:, None]
        col = col * (1 - seam) + O.goldmix(0.50 + 0.25 * jp.noise(P, 0.2, 5)) * seam
        p.colour[rock] = np.clip(col, 0, 1)
    # the landing stone: night stone, a gold rim; two orbits round the star, a gold circle where things stand
    O.night(p, pad, seed=9)
    ptop = pad & (z > PZ - 0.004)
    O.gold(p, pad & ~ptop)
    _line(p, ptop, _ellipse(x, y, PA, PB, 0.93), w=0.014)
    _line(p, ptop, _ellipse(x, y, PA, PB, 0.52), w=0.008)
    for cx in (SHELF[0], -SHELF[0]):
        _line(p, ptop, np.abs(np.hypot(x - cx, y - SHELF[1]) - 0.74), w=0.009)
    O.spark(p, ptop, x, y, -SHELF[0], SHELF[1], 0.20)
    planet = H.part(p, "Planet")
    if planet.any():
        band_ = 0.5 + 0.5 * np.sin(z[planet] * 46.0 + x[planet] * 7.0)
        p.colour[planet] = np.clip(p.colour[planet] * (0.80 + 0.36 * band_)[:, None], 0, 1)
    metal = H.part(p, "Cradle", "Prong", "Rail", "PlanetRing")
    O.gold(p, metal)
    H.jobs(p, c, "colour")

    H.shade(p, occlusion=0.66, light=0.18, edge=0.08)
    p.edges(0.02, 0.30, mask=metal)
    p.edges(0.03, 0.22, mask=rock, colour=(0.62, 0.66, 0.82))

    # the star's light: the keel is hot where it is near, its seams glow; a pool of light on the stone; the claw is lit from within
    hot, amber = np.array([1.0, 0.86, 0.48]), np.array([1.0, 0.56, 0.14])
    if rock.any():
        P = p.P[rock]
        g = np.clip(1 - (dcore[rock] - CR) / 2.3, 0, 1) ** 1.5
        seam = np.clip((0.018 - np.abs(jp.noise(P, 0.95, 21) - 0.5)) / 0.008, 0, 1) * np.clip(g * 2.2, 0, 1)
        col = p.colour[rock] + (amber * 0.85)[None, :] * (g ** 1.6)[:, None]
        col = col * (1 - seam[:, None]) + hot[None, :] * seam[:, None]
        p.colour[rock] = np.clip(col, 0, 1)
    if ptop.any():
        g = (np.clip(1 - np.hypot(x[ptop] / 1.9, y[ptop] / 1.25), 0, 1) ** 1.4 * 0.85)[:, None]
        p.colour[ptop] = np.clip(p.colour[ptop] * (1 - g) + (hot * 0.5 + amber * 0.5)[None, :] * g, 0, 1)
    claw = H.part(p, "Cradle", "Prong")
    if claw.any():
        g = (np.clip(1 - (dcore[claw] - CR) / 0.55, 0, 1) * 0.6)[:, None]
        p.colour[claw] = np.clip(p.colour[claw] * (1 - g) + hot[None, :] * g, 0, 1)
    lit = H.lit(p)
    p.colour[lit] = p.base[lit]
    H.jobs(p, c, "lit")
