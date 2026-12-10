"""Hero C (C93): extreme colour, on a theme other than lava. The pearl scallop throne.

One idea: a great scallop shell opened behind the seat like a fan, its ribs running out from
the hinge to a scalloped rim and leading the eye up the middle rib to a pearl at the crown.
Under it, a plump round cushion and a drum to sit on.

The colour is ordered, not a rainbow: coral pink leads (the shell, the most area and the
lightest mass), its complement teal holds the middle (cushion and drum, darker), and two small
accents finish it: gold on the piping, the band and the pearl's cup, and the pearl itself, the
palest and brightest thing there, where the ribs meet. Light shifts hue as the study found the
strongest stylised packs do: the coral goes to peach in light and to magenta and violet in
shade, the teal to blue.

Each part is built as it would be made: the shell as one thick ribbed sheet (`forms.shell`),
its growth lines drawn across the ribs as wood grain is drawn along a board (`material.carved`
with a field of distance from the hinge); the cushion as Hero B's (`forms.pillow`, `fabric`,
`sheen`); the drum and cup turned.

The sitter looks to +Y; the shell stands behind, at -Y. The origin is on the floor under the seat.
"""
import math
import sys

import numpy as np

import jamnova_soft as F
import jamnova_material as M
import props_v1 as H
from props_v1 import Frame, jp, kit

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "c93-heroes", "c93-hero-c-scallop-v1", "C93C", 5.15
CORAL, TEAL, GOLD, PEARL = H.X[0], H.X[1], H.X[2], H.X[3]

HINGE = np.array([0.0, -1.10, 1.36])     # where the two valves meet, at the back of the seat
OPEN = math.radians(14.0)                 # the upper valve leans back this far from upright
RIBS = 13
RIB = 0.12                                # the ribs' depth at the rim
LOBE = 0.12                               # how far each rib's end stands out of the rim
SHEET = 0.12
LIGHT = (-0.45, 0.35, 0.82)               # above and to the right as one faces the throne (it faces +Y)


class Valve:
    """One half of the shell: a domed, ribbed fan hinged at HINGE, opening along `out`, its
    hollow facing `inward`. `reach` from the hinge to the rim, `spread` its half angle."""

    def __init__(self, out, inward, reach, spread, dome, curl, side):
        self.out, self.inward = np.array(out, dtype=np.float64), np.array(inward, dtype=np.float64)
        self.across = np.cross(self.inward, self.out)
        self.reach, self.spread, self.dome, self.curl, self.side = reach, spread, dome, curl, side

    def __call__(self, u, v):
        theta = self.spread * (1.0 - 2.0 * u)
        r = R0 + v * (self.reach + LOBE * rib(u) ** 1.6 - R0)
        k = r / self.reach
        lift = -self.dome * math.sin(math.pi * min(k, 1.0)) + self.curl * k ** 4 + self.side * math.sin(theta) ** 2 * k
        lift += RIB * k * (rib(u) - 0.5)
        return tuple(HINGE + r * math.sin(theta) * self.across + r * math.cos(theta) * self.out + lift * self.inward)


R0 = 0.16
LOWER = Valve(out=(0.0, 1.0, 0.0), inward=(0.0, 0.0, 1.0), reach=2.50, spread=math.radians(62.0), dome=0.30,
              curl=0.46, side=0.30)
UPPER = Valve(out=(0.0, -math.sin(OPEN), math.cos(OPEN)), inward=(0.0, math.cos(OPEN), math.sin(OPEN)), reach=3.25,
              spread=math.radians(62.0), dome=0.40, curl=0.26, side=0.36)      # the back towers: a hero's scale
SEAT0, SEAT1 = 1.44, 1.96
STEM_Z = [0.0, 0.07, 0.15, 0.30, 0.52, 0.70, 0.86, 0.98]    # the stem's turned profile, height to radius
STEM_R = [1.10, 1.12, 1.02, 0.70, 0.50, 0.48, 0.62, 0.84]
CUSHION = (math.radians(43.0), 0.42, 1.92)   # the cushion's half angle, and its reach from the hinge, back and front

WEIGHTS = {"Back": 1.4, "Dish": 1.0, "Seat": 1.1, "Stem": 0.6, "Band": 0.4, "Piping*": 0.5, "Pearl": 0.6, "Cup": 0.4}
ATTACH = {"Seat": dict(at=(0.0, 0.15, 2.0), yaw=0.0, note="the sitter's hips; looks to +Y")}
INFO = dict(name="Pearl scallop throne", category="chair",
            notes="An opened coral scallop shell on a teal stem: a fan-shaped teal velvet cushion in the lower valve, gold piping, a pearl at the crown.")
VIEWS = [("front left", (-0.75, 1.0, 0.40)), ("front", (0.0, 1.0, 0.18)), ("side", (1.0, 0.05, 0.22)),
         ("back right", (0.8, -1.0, 0.45)), ("above", (0.25, 0.7, 1.3)), ("front right, low", (0.85, 1.0, 0.06))]


def rib(u):
    """0 in a groove, 1 on a crest: broad round crests and narrower grooves, the middle rib a crest."""
    phase = (u - 0.5) * RIBS
    return (0.5 + 0.5 * math.cos(2.0 * math.pi * phase)) ** 0.45


def crown():
    """Where the upper valve's middle rib ends: the pearl's place."""
    return np.array(UPPER(0.5, 1.0))


def cushion_plan(u, v):
    """The cushion follows the shell: a fan, narrow at the hinge, wide at the front."""
    half, back, front = CUSHION
    back = back + 0.55 * u * u                     # its back rounds towards the hinge
    theta, r = half * u, back + (v + 1.0) / 2.0 * (front - back)
    return r * math.sin(theta), HINGE[1] + r * math.cos(theta)


def make():
    c = H.Asset(MOD)
    add = c.add
    nu, nv = RIBS * 5, 10
    c.soft("Back", c.t(CORAL, 0.30, 0.92, top=0.06), F.shell(UPPER, nu, nv, SHEET, rim=0.5, both=True))
    c.soft("Dish", c.t(CORAL, 0.26, 0.58), F.shell(LOWER, nu, nv, SHEET, rim=0.5, both=True))

    half, back, front = CUSHION
    w, d = 2 * front * math.sin(half), front - back
    seat, seams = F.pillow(w, d, SEAT1 - SEAT0, plan=cushion_plan, rounding=0.14, crown=0.12, belly=0.035, seam=0.9,
                           inner=(3, 2), at=(0.0, 0.0, SEAT0), levels=1)
    c.soft("Seat", c.t(TEAL, 0.45, 0.70, top=0.10), seat)
    c.soft("Piping", c.t(GOLD, 0.45, 0.80), F.sweep(seams[1][::3], F.circle(0.036, 5), closed=True))

    # the stem: fluted with the shell's own ribs, its foot wide and lobed like the rim, its waist slim
    up = Frame((0.0, 0.05, 0.0), (0.0, 0.0, 1.0), up=(0.0, 1.0, 0.0))
    zs = np.linspace(0.0, 0.98, 15)
    n = RIBS * 5
    ring = [(math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)) for j in range(n)]

    def flute(i, s, j, a, b):                          # deepest at the foot, shallow at the waist
        depth = float(np.interp(zs[i], [0.0, 0.25, 0.60, 0.98], [0.10, 0.08, 0.035, 0.06]))
        f = 1.0 + depth * (rib(j / n) - 0.5)
        return a * f, b * f
    stem = F.sweep([(0.0, 0.05, z) for z in zs], ring, ends="flat", up=(0.0, 1.0, 0.0),
                   scale=[float(np.interp(z, STEM_Z, STEM_R)) for z in zs], shape=flute)
    stem.sharp([e for f in stem.bm.faces if len(f.verts) == n for e in f.edges])
    c.soft("Stem", c.t(TEAL, 0.08, 0.34), stem)
    add("Band", c.t(GOLD, 0.35, 0.75), kit.lathe(up, 0.0, 0.0, [(0.0, 0.60), (0.50, 0.60), (0.55, 0.63), (0.55, 0.69),
                                                             (0.50, 0.72), (0.0, 0.72)], sides=32, soft=True))

    # the pearl at the crown, in a small gold cup on the middle rib
    top = crown() - UPPER.out * 0.10                       # set down into the rim, not perched on it
    fr = Frame(tuple(top), tuple(UPPER.out), up=(0.0, 1.0, 0.0))
    add("Cup", c.t(GOLD, 0.40, 0.80), kit.lathe(fr, 0.0, 0.0, [(0.0, -0.05), (0.20, -0.05), (0.27, 0.02), (0.27, 0.06),
                                                            (0.23, 0.08), (0.0, 0.08)], sides=20, soft=True))
    pearl = [(0.33 * math.sin(math.pi * k / 12), 0.31 - 0.33 * math.cos(math.pi * k / 12)) for k in range(13)]
    add("Pearl", c.t(PEARL, 0.55, 0.95), kit.lathe(fr, 0.0, 0.0, pearl, sides=20, soft=True))
    return c.done()


def growth(P):
    """Distance from the hinge: the shell's growth lines lie on its multiples."""
    return np.linalg.norm(P - HINGE, axis=1)


def paint(p, c):
    """The shell's growth lines drawn across its ribs (`carved` along a field of distance from
    the hinge), velvet on the cushion, then light that shifts hue, and the turns of each form
    caught: the ribs' crests peach, their valleys deep; the velvet's rolls; the gold. Last, the
    pearl: pale, its colour turning with its surface, one bright point of light."""
    shell = H.part(p, "Back", "Dish")
    M.carved(p, shell, axis=0, field=growth(p.P[shell]), pitch=0.20, stroke=0.012, knots=0.0, seed=5, tone=0.05,
             contrast=0.24, lip=0.18, warm=0.0, breaks=0.35)
    seat = H.part(p, "Seat")
    M.fabric(p, seat, "velvet", seed=9)
    H.jobs(p, c, "colour")
    p.occlude(0.78)
    # light shifts each family's hue its own way: coral to peach and to magenta; teal stays teal in
    # light (a warm target would turn it green) and goes to blue in shade; gold and pearl barely move
    M.ramp(p, shell, light=LIGHT, amount=0.24, sky=0.12, shift=0.07, warm=0.08, rich=0.35, pale=0.10)
    M.ramp(p, H.part(p, "Seat", "Stem"), light=LIGHT, amount=0.24, sky=0.12, shift=0.05, warm=0.47, cool=0.62,
           rich=0.25, pale=0.08)
    M.ramp(p, H.part(p, "Piping", "Band", "Cup", "Pearl"), light=LIGHT, amount=0.22, sky=0.12, shift=0.02)
    M.sheen(p, shell, amount=0.30, lo=0.8, hi=6.0, colour=(1.0, 0.90, 0.78), deep=0.35, light=LIGHT)
    M.sheen(p, H.part(p, "Seat", "Piping"), amount=0.22, lo=0.7, hi=5.0, colour=(0.80, 1.0, 0.95), deep=0.2, light=LIGHT)
    gold = H.part(p, "Piping", "Band", "Cup")
    jp.gloss(p, gold, LIGHT, power=8.0, amount=0.45, colour=(1.0, 0.95, 0.75))
    pearl = H.part(p, "Pearl")
    N = p.N[pearl]
    turn = 0.5 + 0.5 * np.sin(3.0 * np.arctan2(N[:, 1], N[:, 0]) + 2.5 * N[:, 2])
    tint = np.array([1.0, 0.80, 0.92]) * turn[:, None] + np.array([0.78, 0.94, 1.0]) * (1.0 - turn[:, None])
    p.colour[pearl] = np.clip(p.colour[pearl] * (0.80 + 0.20 * tint), 0.0, 1.0)
    jp.gloss(p, pearl, LIGHT, power=28.0, amount=0.85, colour=(1.0, 1.0, 1.0))
    p.edges(0.02, 0.10, mask=H.part(p, "Stem", "Band", "Cup"))
