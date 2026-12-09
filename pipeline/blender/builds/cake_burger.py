"""Real or Cake: the hamburger (the joke in reverse). Outside, a burger: two buns, a patty, a slice
of cheese with its corners melting over, tomato, a frill of lettuce, sesame seeds. Cut in two by
one plane across x, it is plainly cake: vanilla sponge, whipped cream and a band of strawberry jam
under a thin skin of fondant in the burger's colours.

One cuttable asset, made as the choppable foods are (`cut_v1`, `food_apple`): the whole mesh is the
burger; P1 (the -x half) and P2 (the +x half) are the halves, in place. It stands on z = 0, 1.3 across.

`cake` and `mix` here are also used by the other four of this set (cake_duck, cake_controller,
cake_sneaker, cake_camera): the cake inside any of them is one solid picture of layers by height.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import props_v1 as H
from props_v1 import UP, jp, kit, lathe

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-burger-v1", "CAKEBURGER", 0.98
TEXTURE, PAINT = 512, 1024
BUN, SPONGE = H.X[0], H.X[1]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.0]))         # through the axis and two of the lathe's 28 edges: off them, slivers form at the poles
MOVING = CUT.moving(size=1.4, direction=(0.0, -1.0, 0.0), gap=1.0, first=1.2)
WEIGHTS = {"P?_Cut": 1.5}
INFO = dict(name="Real or Cake: hamburger", category="real or cake, cuttable", cut=CUT.info(),
            notes="CAKEBURGER is the whole burger (the real object and the uncut cake alike); CAKEBURGER_P1, P2 are its halves, in place. "
                  "Inside: vanilla sponge, whipped cream, strawberry jam.")
VIEWS = [("whole and halves", (-1.2, -0.9, 0.6)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
PROFILE = [(0.0, 0.0), (0.46, 0.0), (0.58, 0.05), (0.62, 0.14), (0.60, 0.235),            # the bottom bun
           (0.655, 0.25), (0.68, 0.33), (0.655, 0.41),                                     # the patty
           (0.66, 0.425), (0.66, 0.455),                                                   # the cheese (made square in `body`)
           (0.625, 0.465), (0.635, 0.525),                                                 # the tomato
           (0.70, 0.535), (0.735, 0.56), (0.64, 0.59),                                     # the lettuce (frilled in `body`)
           (0.655, 0.66), (0.63, 0.78), (0.52, 0.885), (0.31, 0.955), (0.0, 0.98)]         # the top bun
SEEDS = [(0.09 + 0.47 * math.sqrt((k + 0.5) / 24.0), k * 2.39996) for k in range(24)]


# --------------------------------------------------------------------------- the cake inside (shared by the set)
def mix(col, rgb, k):
    return col * (1 - k[:, None]) + np.asarray(rgb, dtype=float) * k[:, None]


def cake(P, depth, sponge, fills, skin, icing=0.028, coat=0.022, coat_rgb=(1.0, 0.96, 0.86), seed=3, sprinkles=False):
    """A cake cut open, at points P that lie `depth` under the skin: layers of sponge (the colours
    of `sponge`, in turn from the bottom) parted by `fills` [(height, half thickness, colour), ...],
    a crumb coat of buttercream and the fondant `skin` (a colour, or one per point) seen edge on."""
    z = P[:, 2] + 0.018 * (jp.noise(P, 0.11, seed) - 0.5)                       # the layers are not ruled
    index = np.zeros(len(P), dtype=int)
    for zc, _, _ in fills:
        index += z > zc
    col = np.asarray(sponge, dtype=float)[index % len(sponge)]
    col = col * (0.93 + 0.12 * jp.noise(P, 0.05, seed + 1))[:, None]            # the crumb: soft patches, then open pores
    pore = np.clip((jp.noise(P, 0.022, seed + 2) - 0.68) / 0.10, 0, 1)
    col = col * (1 - 0.17 * pore)[:, None]
    if sprinkles:
        for i, rgb in enumerate(((0.95, 0.20, 0.35), (0.20, 0.55, 0.95), (0.25, 0.78, 0.35), (1.0, 0.62, 0.10), (0.62, 0.30, 0.85))):
            col = mix(col, rgb, np.clip((jp.noise(P, 0.026, seed + 20 + i) - 0.875) / 0.02, 0, 1))
    for zc, half, rgb in fills:
        k = np.clip((half - np.abs(z - zc)) / 0.006, 0, 1)
        fill = np.asarray(rgb, dtype=float)[None, :] * (1.0 + 0.10 * np.clip((z - zc) / half, -1, 1))[:, None]
        crumb = np.clip((jp.noise(P, 0.02, seed + 5) - 0.80) / 0.04, 0, 1)[:, None]            # a few crumbs dragged through by the knife
        col = mix(col, np.clip(fill * (1 - 0.8 * crumb) + col * 0.8 * crumb, 0, 1), k)
    if coat > 0:
        col = mix(col, coat_rgb, np.clip((icing + coat - depth) / 0.005, 0, 1))
    col = mix(col, skin, np.clip((icing - depth) / 0.005, 0, 1))
    return np.clip(col, 0, 1)


# --------------------------------------------------------------------------- the burger
def body():
    bm = lathe(UP, 0, 0, PROFILE, sides=28)
    for v in bm.verts:
        x, y, z = v.co
        r = math.hypot(x, y)
        if r < 1e-6:
            continue
        th = math.atan2(y, x)
        if abs(z - 0.425) < 1e-4 or abs(z - 0.455) < 1e-4:                     # a square slice of cheese, its corners hanging
            a = th - math.radians(24)
            k = min(0.86, 0.655 / max(abs(math.cos(a)), abs(math.sin(a))))
            v.co = (x / r * k, y / r * k, z - 0.11 * min(1.0, max(0.0, (k - 0.69) / 0.15)))
        elif abs(z - 0.535) < 1e-4 or abs(z - 0.56) < 1e-4:                    # the lettuce's frill
            k = r + 0.045 * math.sin(7 * th + 0.8)
            v.co = (x / r * k, y / r * k, z + 0.022 * math.sin(5 * th + 2.0))
    bm.normal_update()
    return bm


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    CUT.add(c, "Body", c.t(BUN, 0.35, 0.95), body(), kit.flat(SPONGE, 0.8))
    return c.done()


def skin(P, N=None):
    """The burger's outside at points P."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r, th = np.hypot(x, y), np.arctan2(y, x)
    n = jp.noise(P, 0.06, 4)
    pale, brown, crown = np.array([0.96, 0.78, 0.44]), np.array([0.82, 0.50, 0.17]), np.array([0.66, 0.35, 0.10])
    t = np.clip((z - 0.60) / 0.22, 0, 1)                                       # the top bun: pale at its edge, baked on the crown
    col = pale[None, :] * (1 - t[:, None]) + brown[None, :] * t[:, None]
    col = mix(col, crown, 0.8 * np.clip((z - 0.80) / 0.16, 0, 1))
    low = z < 0.243                                                            # the bottom bun: pale underneath
    t = np.clip(z / 0.12, 0, 1)
    col[low] = (pale[None, :] * (1 - 0.7 * t[:, None]) + brown[None, :] * 0.7 * t[:, None])[low]
    col = col * (0.95 + 0.10 * n)[:, None]
    cheese = ((z >= 0.418) & (z < 0.46)) | ((r > 0.685) & (z > 0.28) & (z < 0.46))
    patty = (z >= 0.243) & (z < 0.418) & ~cheese
    lettuce = ((z >= 0.528) & (z < 0.588)) | ((r > 0.665) & (z > 0.49) & (z < 0.60))
    tomato = (z >= 0.46) & (z < 0.528) & ~lettuce & ~cheese
    char = jp.noise(P, 0.028, 8)
    col[patty] = (np.array([0.34, 0.17, 0.09])[None, :] * (0.70 + 0.60 * char)[:, None])[patty]
    col[cheese] = np.array([1.0, 0.70, 0.08])
    col[tomato] = (np.array([0.88, 0.12, 0.09])[None, :] * (0.92 + 0.16 * n)[:, None])[tomato]
    edge = np.clip((r - 0.67) / 0.07, 0, 1)                                    # lettuce: lighter at the frilled edge
    col[lettuce] = (np.array([0.30, 0.62, 0.14])[None, :] * (1 - edge[:, None]) + np.array([0.62, 0.86, 0.28])[None, :] * edge[:, None])[lettuce]
    for rr, a in SEEDS:                                                        # sesame seeds, pointing away from the crown
        u = (x - rr * math.cos(a)) * math.cos(a) + (y - rr * math.sin(a)) * math.sin(a)
        v = -(x - rr * math.cos(a)) * math.sin(a) + (y - rr * math.sin(a)) * math.cos(a)
        k = np.clip((1.0 - np.sqrt((u / 0.040) ** 2 + (v / 0.022) ** 2)) / 0.25, 0, 1) * (z > 0.64)
        col = mix(col, (1.0, 0.94, 0.74), k)
    if N is not None:
        L = np.array([-0.42, -0.50, 0.76])
        d = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
        col = col + (0.10 * d ** 4)[:, None] * ((z > 0.588) | cheese | tomato)[:, None]
    return np.clip(col, 0, 1)


def inside(P):
    """The burger cut open: sponge and cream."""
    white = (1.0, 0.98, 0.93)
    return cake(P, CUT.depth(P), [(1.0, 0.86, 0.50)], [(0.26, 0.042, white), (0.50, 0.036, (0.80, 0.07, 0.13)), (0.71, 0.042, white)], skin(P), coat=0.0)


def paint(p, c):
    body_ = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    p.colour[body_] = skin(p.P[body_], p.N[body_])
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.16, mask=body_)
    p.occlude(0.45, mask=body_)
    p.light(amount=0.06, mask=cuts)
