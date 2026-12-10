"""Hero A (C93): restrained wooden furniture. A chest of three drawers in honey teak.

The study's furniture pack showed ordinary objects made exceptional by proportion and by a
material that is drawn rather than generated; the benchmark desks, that one idea should
organise everything. The idea here is a cabinetmaker's: the three drawer fronts are cut in
order from one figured board, so one cathedral of grain runs unbroken from the top drawer to
the bottom. Everything else is kept quiet so that it can be seen: a thick, soft-edged top,
graduated drawers, plain splayed legs, small dark turned knobs. No theme, no colour but the
wood's.

What matters, in order: the stance (a compact chest under a thick top, lifted on splayed legs),
the continuous figure across the fronts, the rhythm of the knobs and the dark gaps.

Wall furniture: the origin is on the floor at the middle of the back edge (the wall is y = 0);
the front faces -Y.
"""
import math
import sys

import numpy as np

import jamnova_soft as F
import jamnova_material as M
import props_v1 as H
from props_v1 import FA, UP, Frame, box, jp, js, kit

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "c93-heroes", "c93-hero-a-chest-v1", "C93A", 3.3
TEAK, FIGURE, WALNUT, CASE = H.X[0], H.X[1], H.X[2], H.X[3]

W, D = 3.40, 1.62                    # the carcass: width, depth (its back is on the wall, y = 0)
SIDE = 0.13                          # the sides' thickness, as the front shows it
LEG = 0.60                           # the carcass's underside
TOP0, TOP1, OVER = 3.02, 3.28, 0.10  # the top slab: underside, top, overhang at the front and sides
GAP = 0.035                          # round each drawer front
PROUD = 0.03                         # how far the fronts stand out of the carcass
OPEN0, OPEN1 = LEG + 0.15, TOP0 - 0.07          # the drawer opening, bottom and top
SHARES = (0.25, 0.33, 0.42)          # the drawers, top to bottom: graduated enough to see
KNOB_X = 0.86

WEIGHTS = {"Front*": 1.5, "Top": 1.2, "Knob*": 0.9, "Side*": 1.0, "Leg*": 0.8, "Div*": 0.25, "Back": 0.5, "Inside*": 0.25, "Bottom": 0.15}
ATTACH = {"Top": dict(at=(0.0, -D / 2, TOP1), yaw=0.0, note="the top, for things set on it")}
INFO = dict(name="Honey chest", category="furniture",
            notes="A chest of three graduated drawers in honey teak; one figured board runs across the three fronts.")
VIEWS = [("front left", (-0.75, -1.0, 0.42)), ("front", (0.0, -1.0, 0.18)), ("side", (1.0, -0.12, 0.22)),
         ("front right, low", (0.85, -1.0, 0.06)), ("above", (0.25, -0.75, 1.3)), ("back left", (-0.8, 1.0, 0.45))]


def drawers():
    """(bottom, top) of each drawer front, top drawer first."""
    room = (OPEN1 - OPEN0) - GAP * (len(SHARES) + 1)
    out, z = [], OPEN1 - GAP
    for share in SHARES:
        h = room * share / sum(SHARES)
        out.append((z - h, z))
        z -= h + GAP
    return out


def rounded(fr, outline, d0, d1, face=0.04, back=0.0, segs=3):
    """A panel of `outline` in plane `fr` from depth d0 to d1 whose face (at d1) is rounded off by
    `face` all round, and its back by `back`: wood worked soft, as the study's stylised sets are."""
    s = js.Surface.loft([[tuple(fr.p(x, y, d0)) for x, y in outline], [tuple(fr.p(x, y, d1)) for x, y in outline]], caps=True)
    s.sharp_by_angle(40)
    n = tuple(fr.n)
    s.bevel(s.edges(border_of=s.faces(facing=n)), face, segments=segs, shade="soft")
    if back:
        s.bevel(s.edges(border_of=s.faces(facing=tuple(-v for v in n))), back, segments=1, shade="soft")
    return s


def leg_axis(x, y):
    """Which way a leg runs from the carcass to the floor: down, splayed out from the middle."""
    splay = math.radians(7.0)
    out = np.array([np.sign(x), 0.55 * np.sign(y + D / 2), 0.0])
    out /= np.linalg.norm(out)
    v = np.array([out[0] * math.sin(splay), out[1] * math.sin(splay), -math.cos(splay)])
    return v / np.linalg.norm(v)


LEGS = [(sx * (W / 2 - 0.30), y) for sx in (-1, 1) for y in (-D + 0.30, -0.40)]


def make():
    c = H.Asset(MOD)
    add = c.add
    body, dark, inside = c.t(CASE, 0.34, 0.52, top=0.10), c.t(CASE, 0.10, 0.18), c.t(CASE, 0.04, 0.10)    # a darker case frames the fronts
    face = c.t(FIGURE, 0.38, 0.56)

    # the top: a thick slab, its upper edge rounded right off, its lower edge eased
    plan = kit.rrect(0.0, -(D + OVER) / 2, W + 2 * OVER, D + OVER, 0.07, 3)
    c.soft("Top", c.t(CASE, 0.44, 0.60, top=0.06), rounded(UP, plan, TOP0, TOP1, face=0.10, back=0.03, segs=3))

    # the carcass: two sides, rails round the opening, a back; dark dividers and an inside behind the gaps
    for sx in (-1, 1):
        x0, x1 = sorted((sx * W / 2, sx * (W / 2 - SIDE)))
        side = kit.rrect((x0 + x1) / 2, -D / 2, x1 - x0, D, 0.045, 2)
        c.soft(f"Side{'L' if sx < 0 else 'R'}", body, rounded(UP, side, LEG, TOP0 + 0.01, face=0.0, back=0.0, segs=1))
    add("Rails", body, box(-W / 2 + SIDE - 0.01, W / 2 - SIDE + 0.01, -D, -D + 0.10, OPEN1, TOP0 + 0.01, e=0.0))
    add("Rails", body, box(-W / 2 + SIDE - 0.01, W / 2 - SIDE + 0.01, -D, -D + 0.10, LEG + 0.008, OPEN0, e=0.0))
    add("Bottom", dark, box(-W / 2 + SIDE - 0.01, W / 2 - SIDE + 0.01, -D + 0.05, -0.03, LEG + 0.016, LEG + 0.05, e=0.0))
    add("Back", c.t(CASE, 0.20, 0.32), box(-W / 2 + 0.02, W / 2 - 0.02, -0.075, -0.012, LEG + 0.02, TOP0, e=0.0))   # rebated between the sides
    add("Inside", inside, box(-W / 2 + SIDE, W / 2 - SIDE, -D + 0.18, -0.06, OPEN0, OPEN1, e=0.0))
    spans = drawers()
    for (z0, z1), (z2, z3) in zip(spans, spans[1:]):
        add("Div", dark, box(-W / 2 + SIDE, W / 2 - SIDE, -D + 0.06, -D + 0.20, z3 + 0.004, z0 - 0.004, e=0.0))

    # the drawer fronts: proud of the carcass, their faces rounded soft; two turned knobs each
    d_back, d_face = D - 0.10, D + PROUD
    for i, (z0, z1) in enumerate(spans):
        outline = kit.rrect(0.0, (z0 + z1) / 2, W - 2 * SIDE - 2 * GAP, z1 - z0, 0.03, 2)
        c.soft(f"Front{i}", face, rounded(FA, outline, d_back, d_face, face=0.045, segs=3))
        zc = (z0 + z1) / 2
        for sx in (-1, 1):
            prof = [(0.05, d_face - 0.01), (0.05, d_face + 0.05), (0.095, d_face + 0.085), (0.112, d_face + 0.115),
                    (0.098, d_face + 0.142), (0.058, d_face + 0.157), (0.0, d_face + 0.161)]
            add(f"Knob{i}", c.t(WALNUT, 0.35, 0.75), kit.lathe(FA, sx * KNOB_X, zc, prof, sides=16, soft=True))

    # the legs: round, tapered, splayed a little out from the middle, into a dark foot
    for k, (x, y) in enumerate(LEGS):
        n = leg_axis(x, y)
        length = (LEG + 0.03) / -n[2]
        fr = Frame((x, y, LEG + 0.03), tuple(n), up=(0.0, 1.0, 0.0))
        prof = [(0.0, -0.001), (0.128, 0.0), (0.124, 0.06), (0.080, length - 0.07), (0.076, length - 0.012), (0.064, length)]
        add(f"Leg{k}", c.t(CASE, 0.24, 0.42), kit.lathe(fr, 0.0, 0.0, prof, sides=14, soft=True))
    return c.done()


def paint(p, c):
    """The wood is drawn (`jamnova_material.carved`), each board with its own grain; the three fronts
    share one field, the cathedral, so their figure runs on across the gaps."""
    fronts = H.part(p, "Front*")
    if fronts.any():
        field = M.cathedral(p.P[fronts], pith=(-2.2, -D, 1.86), along=(1, 0, 0), across=(0, 0, 1), slope=0.17)
        M.carved(p, fronts, axis=0, field=field, pitch=0.085, stroke=0.010, knots=0.0, seed=11, tone=0.08,
                 contrast=0.36, lip=0.06, breaks=0.3)
    finish = dict(lip=0.05, contrast=0.36, breaks=0.6)            # a smooth furniture finish: grain in the wood, not cut in it
    M.carved(p, H.part(p, "Top"), axis=0, pitch=0.17, knots=0.03, seed=3, **finish)
    for name, seed in (("SideL", 5), ("SideR", 6)):
        M.carved(p, H.part(p, name), axis=2, pitch=0.18, knots=0.03, seed=seed, **finish)
    M.carved(p, H.part(p, "Rails", "Back", "Div", "Inside"), axis=0, pitch=0.16, knots=0.0, seed=7, **finish)
    for k, (x, y) in enumerate(LEGS):
        M.carved(p, H.part(p, f"Leg{k}"), axis=tuple(leg_axis(x, y)), pitch=0.10, knots=0.0, seed=20 + k, **finish)
    for i in range(3):                                        # each front a polished panel: lit at its middle, deeper at its edges
        m = H.part(p, f"Front{i}")
        P = p.P[m]
        lo, hi = P.min(axis=0), P.max(axis=0)
        mid, half = (lo + hi) / 2, np.maximum((hi - lo) / 2, 1e-6)
        d = np.clip(np.hypot((P[:, 0] - mid[0]) / half[0], (P[:, 2] - mid[2]) / half[2]) / 1.2, 0.0, 1.0)
        p.colour[m] = np.clip(p.colour[m] * (1.07 - 0.20 * d ** 2.5)[:, None], 0.0, 1.0)
    H.jobs(p, c, "colour")
    p.occlude(0.72)
    M.ramp(p, p.mask, amount=0.24, sky=0.10, warm=0.09, shift=0.03, pale=0.05)
    jp.gloss(p, H.part(p, "Knob*"), M.KEY, power=10.0, amount=0.35, colour=(1.0, 0.92, 0.80))   # polished, so they read as knobs
    p.edges(0.02, 0.10)
