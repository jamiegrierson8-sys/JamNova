"""What the PCs of the third version share: the parts a PC is made of, each drawn in a drawing plane
that looks out of it, and each saying how it is to be painted (`PC.job`, `PC.picture`), so a part's
geometry and its picture are placed by the same numbers.

    fan        a fan in a square frame: the blades are a picture on a disc, the ring of light is geometry
    well_fan   a fan sunk into a body (a graphics card's)
    board      a circuit board: a plate carrying a picture
    memory     a bank of memory sticks with lit tops
    pump       a round or eight-sided block with a lit ring and a picture on its cap
    tube       a round pipe along a path, with a fitting at each end
    bundle     sleeved cables lying side by side along a path
    tank       an upright glass reservoir of lit fluid between two caps
"""
import math

import numpy as np
from mathutils import Vector

import pc_tiers_v3 as K
from pc_tiers_v3 import Frame, kit, lathe, ngon, prism, rect, ring


def _glow(light):
    """The swatch of a light's group: the PC's first light, or its second for groups named ...B."""
    return kit.flat(K.X[1] if light.split("_")[0].endswith("B") else K.X[0], 0.8)


def _upright(n):
    n = Vector(n).normalized()
    return (0, 0, 1) if abs(n.z) < 0.9 else (1, 0, 0)


def fan(c, fr, cx, cy, d, half=0.37, depth=0.22, r=None, pic="fan", light="NeonA", frame=None, group="Fan", sides=24, cut=0.26):
    """A fan whose face looks out of `fr`: a square frame from depth d to d + depth with a round
    opening, the rotor a picture on a disc inside it, a hub standing off the disc, and (with
    `light`) a ring of light round the opening, in that group."""
    r = r or half * 0.87
    frame = frame or c.t(K.BLACK, 0.50, 0.90)
    c.add(group, frame, ring(fr, kit.cut_ngon(half, half * cut, sides, cx, cy), ngon(cx, cy, r, sides), d, d + depth))
    face = d + depth * 0.50
    c.add("FanDisc", kit.flat(K.DARK, 0.5), prism(fr, ngon(cx, cy, r + 0.006, sides), d + 0.012, face))
    c.add("FanDisc", kit.flat(K.DARK, 0.9), lathe(fr, cx, cy, [(r * 0.25, face - 0.01), (r * 0.25, face + depth * 0.22), (r * 0.17, face + depth * 0.30),
                                                             (0.0, face + depth * 0.30)], sides=12))
    if light:
        c.add(light, _glow(light), ring(fr, ngon(cx, cy, r + 0.034, sides), ngon(cx, cy, r - 0.018, sides), d + depth - 0.03, d + depth + 0.012))

    def lay(p):
        mask = p.part("FanDisc") & p.facing(tuple(fr.n), 0.3) & (np.abs(p.plane(fr)[2] - (face + depth * 0.15)) < depth * 0.3)
        x, y, _ = p.plane(fr)
        mask &= np.hypot(x - cx, y - cy) < r + 0.01
        p.decal(mask, fr, cx, cy, 2 * r, 2 * r, c.art(pic))
        p.occlude(0.45, mask=mask)                                   # the frame's shadow on the rotor's rim
    c.job("lit" if light else "colour", lay)


def well_fan(c, body, fr, face, cx, cy, r, depth=0.07, pic="fan", light="NeonA", sides=24):
    """A fan sunk into a body's face (a graphics card's shroud): a round well, the rotor a picture on its floor."""
    body.pocket(fr, face, ngon(cx, cy, r, sides), depth)
    floor = face - depth
    c.add("FanDisc", kit.flat(K.DARK, 0.5), prism(fr, ngon(cx, cy, r - 0.004, sides), floor - 0.012, floor + 0.012))
    c.add("FanDisc", kit.flat(K.DARK, 0.9), lathe(fr, cx, cy, [(r * 0.25, floor), (r * 0.25, floor + depth * 0.45), (r * 0.17, floor + depth * 0.62),
                                                             (0.0, floor + depth * 0.62)], sides=12))
    if light:
        c.add(light, _glow(light), ring(fr, ngon(cx, cy, r + 0.030, sides), ngon(cx, cy, r - 0.012, sides), face - 0.03, face + 0.010))

    def lay(p):
        x, y, dd = p.plane(fr)
        mask = p.part("FanDisc") & p.facing(tuple(fr.n), 0.3) & (np.abs(dd - (floor + depth * 0.3)) < depth * 0.45) & (np.hypot(x - cx, y - cy) < r + 0.01)
        p.decal(mask, fr, cx, cy, 2 * r, 2 * r, c.art(pic))
        p.occlude(0.45, mask=mask)
    c.job("lit" if light else "colour", lay)


def board(c, fr, cx, cy, w, h, d, t=0.04, pic="board", group="Board", paint=None):
    """A circuit board lying on the face at depth d: a plate, its components a picture."""
    c.add(group, paint or c.t(K.PCB, 0.30, 0.75), prism(fr, rect(cx, cy, w, h), d, d + t))
    c.picture("colour", group, fr, cx, cy, w, h, pic, depth=d + t)


def memory(c, fr, cx, cy, d, n=4, pitch=0.10, h=1.0, t=0.06, out=0.30, light="Lit_Ram", paint=None, pic=None):
    """A bank of memory sticks standing off the board, each with a bar of light along its top
    (the edge that faces out). With `pic`, a picture of light running along the bars is laid on."""
    paint = paint or c.t(K.GRAPHITE, 0.30, 0.75)
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * pitch
        c.add("Ram", paint, prism(fr, rect(x, cy, t, h), d, d + out))
        c.add(light, _glow(light), prism(fr, rect(x, cy, t * 0.62, h * 0.93), d + out - 0.03, d + out + 0.030))
    if pic:
        c.picture("lit", light, fr, cx, cy, n * pitch, h * 0.93, pic, cos=-1.0)


def pump(c, fr, cx, cy, d, r=0.26, out=0.26, sides=8, pic="pump", light="NeonA", paint=None, turn=22.5):
    """A cooling block on the board: a low drum (eight-sided unless told otherwise) with a ring of
    light round its cap and a picture on the cap."""
    paint = paint or c.t(K.GRAPHITE, 0.35, 0.80)
    spin = Frame(tuple(fr.p(cx, cy, 0.0)), tuple(fr.n), up=tuple(Vector(fr.u) * math.cos(math.radians(turn)) + Vector(fr.r) * math.sin(math.radians(turn))))
    c.add("Pump", paint, lathe(spin, 0, 0, [(r * 1.08, d), (r * 1.08, d + out * 0.35), (r, d + out * 0.45), (r, d + out - 0.03), (r - 0.03, d + out)], sides=sides))
    c.add("Pump_Cap", kit.flat(K.BLACK, 0.5), lathe(spin, 0, 0, [(r * 0.80, d + out - 0.01), (r * 0.80, d + out + 0.02)], sides=sides))
    if light:
        c.add(light, _glow(light), ring(spin, ngon(0, 0, r * 0.93, sides), ngon(0, 0, r * 0.78, sides), d + out - 0.02, d + out + 0.012))
    if pic:
        c.picture("lit", "Pump_Cap", fr, cx, cy, r * 1.6, r * 1.6, pic, depth=d + out + 0.02)


def fitting(p0, p1, r, sides=10, length=0.12):
    """A collar round the end of a tube at p0, the tube running towards p1."""
    n = (Vector(p1) - Vector(p0)).normalized()
    fr = Frame(tuple(p0), tuple(n), up=_upright(n))
    return lathe(fr, 0, 0, [(r + 0.035, -0.02), (r + 0.035, length * 0.55), (r + 0.018, length * 0.7), (r + 0.018, length)], sides=sides)


def tube(c, group, paint, path, r, radius=0.25, sides=10, steps=5, fit=None, soft=True):
    """A round pipe along a path whose corners are rounded; `fit` is the paint of a fitting at each end (none without)."""
    pts = kit.fillet(path, radius, steps=steps)
    bm = kit.pipe(pts, r, sides=sides)
    c.add(group, paint, K.common.soft(bm) if soft else bm)
    if fit is not None:
        c.add("Fittings", fit, fitting(path[0], path[1], r, sides), fitting(path[-1], path[-2], r, sides))


def bundle(c, group, paints, path, n, pitch, r=0.03, spread=(0, 0, 1), nest=None, radius=0.18, sides=6):
    """Sleeved cables side by side along a path. `spread` is the direction they lie across; with
    `nest` (one corner's inside direction per inner point) each runs its own distance round the
    bends, so the bends nest as a combed loom's do."""
    for i in range(n):
        o = (i - (n - 1) / 2) * pitch
        pts = []
        for k, q in enumerate(path):
            q = Vector(q) + Vector(spread) * o
            if nest and nest[k] is not None:
                q = q + Vector(nest[k]) * o
            pts.append(tuple(q))
        c.add(group, paints[i % len(paints)], K.common.soft(kit.pipe(kit.fillet(pts, radius, steps=4), r, sides=sides)))


def tank(c, x, y, z0, z1, r, cap=None, light="Lit_Fluid", cap_h=0.16, sides=20, fluid=None):
    """An upright reservoir: a tube of lit fluid between two caps. Its fluid stays in the main mesh,
    painted lit (bubbles, a level, the glass's own reflections: `tank_paint`)."""
    cap = cap or c.t(K.STEEL, 0.35, 0.85)
    capper = lambda a, b: lathe(K.UP, x, y, [(r + 0.02, a), (r + 0.07, a + 0.03), (r + 0.07, b - 0.03), (r + 0.02, b)], sides=sides)   # noqa: E731
    c.add("Tank_Caps", cap, capper(z0, z0 + cap_h), capper(z1 - cap_h, z1))
    c.add(light, fluid or kit.tone(K.X[0], z0, z1, 0.25, 1.0, 0.0), lathe(K.UP, x, y, [(r, z0 + cap_h - 0.01), (r, z1 - cap_h + 0.01)], sides=sides))


def tank_paint(p, c, x, y, z0, z1, r, light="Lit_Fluid", level=0.80, pic="fluid", turns=(-60.0, 120.0), deep=0.70, shine=1.15):
    """Paint a tank's fluid: deeper at the foot, a surface line at `level`, clear glass above it,
    bubbles and the tube's reflection from two sides."""
    fluid = p.part(light) & (np.hypot(p.P[..., 0] - x, p.P[..., 1] - y) < r + 0.02) & (p.P[..., 2] > z0) & (p.P[..., 2] < z1)
    p.gradient(fluid, 2, z0, z1, deep, shine)
    for turn in turns:
        fr = K.radial(x, y, turn)
        p.decal(fluid & p.facing(fr.n, 0.0), fr, 0.0, (z0 + z1) / 2, r * 2, z1 - z0, c.art(pic), 0.85)
    top = z0 + (z1 - z0) * level
    above = fluid & (p.P[..., 2] > top)
    p.colour[above] = p.colour[above] * 0.30 + np.array((0.06, 0.07, 0.10)) * 0.70
    line = fluid & (np.abs(p.P[..., 2] - top) < 0.018)
    p.add(line, (1.0, 1.0, 1.0), 0.75)
    return fluid
