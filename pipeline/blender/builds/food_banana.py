"""The banana (C77, cuttable foods): a ripe banana lying on its side, and the five lengths a knife
makes of it.

Four cuts across the length. The banana is bowed, so each cut is square to the banana where it
falls: the four planes fan out from the middle of the bow. P1 is the tip end, freed first; P5
keeps the stem. The inside is a solid picture (`inside`): cream flesh with the faint three-part
centre and its specks of seed, the pale inside of the peel and the yellow skin edge on.

Faces: the bow's outside is to the front (-y), the stem to the left (-x); it lies on z = 0.
1.9 long, far larger than life, as the game's hands and boards are.
"""
import math
import sys

import bmesh
import numpy as np
from mathutils import Vector

import cut_v1 as cut
import props_v1 as H
from props_v1 import jp, kit

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "foods", "food-banana-v1", "FOODBANANA", 0.44
TEXTURE, PAINT = 512, 1024
PEEL, FLESH, TIP, GREEN = H.X[0], H.X[1], H.X[2], H.X[3]

R, PHI, ZC = 1.45, 0.696, 0.205                      # the bow: its radius, half its angle; the height of the centre line
CY = R * (1 + math.cos(PHI)) / 2                     # the bow's centre, so the banana is centred on y = 0
TH0 = math.radians(-54.0)                            # five soft ridges; a flat between two of them is underneath
RAD = [(0.0, 0.050), (0.05, 0.052), (0.09, 0.072), (0.15, 0.130), (0.24, 0.182), (0.38, 0.210), (0.55, 0.214), (0.72, 0.196),
       (0.85, 0.158), (0.93, 0.108), (0.975, 0.062), (1.0, 0.036)]
AT = [0.27, 0.44, 0.61, 0.78]                        # where the knife goes, as shares of the length from the stem


def _phi(t):
    return -PHI + 2 * PHI * t


def _tangent(t):
    return (math.cos(_phi(t)), math.sin(_phi(t)), 0.0)


def _regions():
    c = (0.0, CY, 0.0)
    cuts = [None] + AT + [None]
    out = []
    for k in range(5, 0, -1):                        # from the tip back to the stem
        lo, hi = cuts[k - 1], cuts[k]
        region = []
        if lo is not None:
            region.append((c, _tangent(lo)))
        if hi is not None:
            region.append((c, tuple(-v for v in _tangent(hi))))
        out.append(region)
    return out


CUT = cut.Cut(_regions())
MOVING = CUT.moving(size=0.62, direction=(0.0, -1.0, 0.0), gap=1.0, first=1.2)
WEIGHTS = {"P?_Cut": 1.6}
INFO = dict(name="Banana", category="food, choppable", cut=CUT.info(),
            notes="FOODBANANA is the whole banana; FOODBANANA_P1..P5 are its lengths, in place. P1 is the tip, P5 keeps the stem.")
VIEWS = [("whole and pieces", (-0.4, -1.3, 0.8)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.4, 1.6))]


def _radius(t):
    return float(np.interp(t, [a for a, _ in RAD], [b for _, b in RAD]))


def _ridge(t):
    return 0.075 * float(np.clip((t - 0.06) / 0.14, 0.25, 1.0)) * float(np.clip((1.0 - t) / 0.08, 0.3, 1.0))


def body(sides=20):
    """The banana as one closed solid: rings along the bow, a flat cut end on the stem, a blunt tip."""
    ts = sorted(set([round(v, 4) for v in np.linspace(0, 1, 27)] + [a for a, _ in RAD]))
    bm = bmesh.new()
    rings = []
    for t in ts:
        phi = _phi(t)
        centre = Vector((R * math.sin(phi), CY - R * math.cos(phi), ZC))
        er = Vector((math.sin(phi), -math.cos(phi), 0.0))
        r, a = _radius(t), _ridge(t)
        ring = []
        for i in range(sides):
            th = 2 * math.pi * i / sides
            rr = r * (1 + a * math.cos(5 * (th - TH0)))
            ring.append(bm.verts.new(centre + er * (rr * math.cos(th)) + Vector((0, 0, 1)) * (rr * math.sin(th))))
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(sides):
            bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i]))
    for ring, t, out in ((rings[0], 0.0, -0.004), (rings[-1], 1.0, 0.022)):
        phi = _phi(t)
        centre = Vector((R * math.sin(phi), CY - R * math.cos(phi), ZC)) + Vector(_tangent(t)) * out
        pole = bm.verts.new(centre)
        for i in range(sides):
            bm.faces.new((ring[i], ring[(i + 1) % sides], pole))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = True
    for i in range(sides):                                       # the stem's cut end is a crisp disc
        e = bm.edges.get((rings[0][i], rings[0][(i + 1) % sides]))
        if e:
            e.smooth = False
    return bm


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(PEEL, 0.35, 0.95), body(), kit.flat(FLESH, 0.8))
    return c.done()


def local(P):
    """Where each point lies in the banana: t along it (0 stem, 1 tip), its angle round the centre line, its distance from it."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    phi = np.arctan2(x, CY - y)
    t = (phi + PHI) / (2 * PHI)
    rho = np.hypot(x, CY - y) - R
    h = z - ZC
    return t, np.arctan2(h, rho), np.hypot(rho, h)


def skin(P, N):
    t, th, d = local(P)
    yellow = np.array([0.99, 0.80, 0.16])
    col = np.tile(yellow, (len(P), 1)) * (0.95 + 0.10 * jp.noise(np.stack([t * 0.5, th * 0.12, d * 0], axis=1), 0.05, 4))[:, None]
    ridge = np.clip((np.cos(5 * (th - TH0)) - 0.72) / 0.28, 0, 1)                       # the ridges: a darker, greener line along each
    col = col * (1 - 0.16 * ridge[:, None]) + np.array([0.70, 0.62, 0.10]) * (0.10 * ridge)[:, None]
    under = np.clip(-np.sin(th) - 0.2, 0, 1)                                            # deeper yellow underneath
    col = col * (1 - 0.18 * under[:, None]) + np.array([0.86, 0.60, 0.08]) * (0.12 * under)[:, None]
    neck = np.clip((0.25 - t) / 0.15, 0, 1) ** 1.2                                      # green in the neck
    col = col * (1 - 0.60 * neck[:, None]) + np.array([0.60, 0.72, 0.16]) * (0.60 * neck)[:, None]
    stem = np.clip((0.085 - t) / 0.03, 0, 1)                                            # the woody stem
    col = col * (1 - 0.75 * stem[:, None]) + np.array([0.50, 0.44, 0.16]) * (0.75 * stem)[:, None]
    end = np.clip((0.012 - t) / 0.01, 0, 1)                                             # where it was broken from the hand
    col = col * (1 - end[:, None]) + np.array([0.30, 0.20, 0.09]) * end[:, None]
    tip = np.clip((t - 0.925) / 0.05, 0, 1) ** 1.5                                      # the brown tip
    col = col * (1 - 0.92 * tip[:, None]) + np.array([0.26, 0.16, 0.07]) * (0.92 * tip)[:, None]
    fl = jp.noise(P, 0.028, 21)                                                         # a few freckles of ripeness, more towards the tip
    fleck = np.clip((fl - (0.915 - 0.05 * np.clip((t - 0.3) / 0.6, 0, 1))) / 0.03, 0, 1) * (t > 0.2) * (t < 0.93)
    col = col * (1 - 0.55 * fleck[:, None]) + np.array([0.42, 0.26, 0.09]) * (0.55 * fleck)[:, None]
    dth = np.angle(np.exp(1j * (th - math.radians(38))))                                # one soft bruise where it was set down too hard
    bruise = np.exp(-(((t - 0.64) / 0.035) ** 2 + (dth / 0.33) ** 2))
    col = col * (1 - 0.42 * bruise[:, None]) + np.array([0.56, 0.36, 0.12]) * (0.42 * bruise)[:, None]
    L = np.array([-0.42, -0.50, 0.76])
    lit = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
    col = col + (0.07 * lit ** 3 + 0.10 * lit ** 14)[:, None] * (1 - tip)[:, None]                 # a soft sheen along the top, no hard window: the peel is waxy, not glassy
    return np.clip(col, 0, 1)


def inside(P):
    """The banana cut open, at any points P inside it."""
    t, th, d = local(P)
    depth = CUT.depth(P)
    q = d / np.maximum(d + depth, 1e-6)                                                 # 0 on the centre line, 1 at the skin
    flesh = np.array([1.0, 0.955, 0.76]) * (0.985 + 0.03 * (jp.noise(P, 0.03, 3) - 0.5))[:, None]
    col = flesh * (1 - 0.05 * np.clip(1 - q / 0.6, 0, 1))[:, None]
    arms = np.zeros(len(P))                                                             # the three-part centre: three faint seams
    for a in (90, 210, 330):
        da = np.angle(np.exp(1j * (th - math.radians(a))))
        arms = np.maximum(arms, np.exp(-(da * np.maximum(d, 0.004) / 0.011) ** 2) * (np.cos(da) > 0))
    arms = arms * np.clip((0.62 - q) / 0.12, 0, 1)
    col = col * (1 - 0.30 * arms[:, None]) + np.array([0.92, 0.82, 0.56]) * (0.30 * arms)[:, None]
    seeds = np.zeros(len(P))                                                            # specks of seed beside the seams
    for a in (90, 210, 330):
        for s in (-1, 1):
            cx, cy = 0.062 * math.cos(math.radians(a + 26 * s)), 0.062 * math.sin(math.radians(a + 26 * s))
            seeds = np.maximum(seeds, np.clip(1.3 - np.hypot(d * np.cos(th) - cx, d * np.sin(th) - cy) / 0.011, 0, 1))
    col = col * (1 - 0.75 * seeds[:, None]) + np.array([0.42, 0.28, 0.14]) * (0.75 * seeds)[:, None]
    ring = np.exp(-((depth - 0.040) / 0.007) ** 2)                                      # the line between flesh and peel
    col = col * (1 - 0.22 * ring[:, None]) + np.array([0.86, 0.74, 0.40]) * (0.22 * ring)[:, None]
    peel = np.clip((0.036 - depth) / 0.006, 0, 1)                                       # the peel's pale inside
    col = col * (1 - peel[:, None]) + np.array([0.99, 0.93, 0.66]) * peel[:, None]
    rind = np.clip((0.013 - depth) / 0.004, 0, 1)                                       # the yellow skin, seen edge on
    col = col * (1 - rind[:, None]) + np.array([0.93, 0.72, 0.10]) * rind[:, None]
    return np.clip(col, 0, 1)


def paint(p, c):
    body_ = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    p.colour[body_] = skin(p.P[body_], p.N[body_])
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.16, mask=body_)
    p.light(amount=0.06, mask=cuts)
