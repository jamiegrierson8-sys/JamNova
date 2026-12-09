"""Real or Cake: the book. A red clothbound hardback lying flat, gilt rules and a sun on its cover,
gilt bands on its spine, cream pages; and the two halves a knife makes of it: golden vanilla sponge
round a band of strawberry jam and a band of cream, under red fondant boards.

One cuttable, made as the foods are (`cut_v1`): one solid (boards, spine and page block lofted up
z), the spine to the front (-y), cut once across its length. The painted inside is `cake_mug.cake`.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import UP, jp, kit
from cake_mug import cake

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-book-v1", "CAKEBOOK", 0.35
TEXTURE, PAINT = 512, 1024
CLOTH, SPONGE, PAGE, GILT = H.X[0], H.X[1], H.X[2], H.X[3]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.001]))
MOVING = CUT.moving(size=1.5, gap=0.75)
WEIGHTS = {"P?_Cut": 1.6}
INFO = dict(name="Book (real or cake)", category="real or cake, choppable", cut=CUT.info(),
            notes="CAKEBOOK is the whole book (the real object and the uncut cake alike); CAKEBOOK_P1, _P2 are its halves, in place. Inside: vanilla sponge, strawberry jam, cream.")
VIEWS = [("whole and halves", (-0.5, -1.3, 0.8)), ("from the right", (1.2, -0.9, 0.7)), ("from above", (0.0, -0.4, 1.6))]
L, W, T, B = 1.5, 1.1, 0.35, 0.034                      # length (x), width (y), thickness, a board's thickness
RED, DARK, GOLD, PAPER = np.array([0.74, 0.09, 0.13]), np.array([0.45, 0.04, 0.09]), np.array([0.98, 0.78, 0.30]), np.array([0.97, 0.93, 0.82])
BANDS = [(0.145, (0.98, 0.80, 0.42), "sponge"), (0.172, (0.84, 0.07, 0.13), "fill"), (0.212, (1.0, 0.97, 0.90), "fill"), (9.0, (0.98, 0.80, 0.42), "sponge")]


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    board = kit.rrect(0, 0, L, W, 0.03, 2)
    pages = kit.rrect(0, -0.025, L - 0.08, W - 0.03, 0.012, 2)             # set in at three edges; the spine stands a little proud
    book = kit.loft(UP, [(board, 0.0), (board, B), (pages, B + 0.001), (pages, T - B - 0.001), (board, T - B), (board, T)])
    CUT.add(c, "Body", c.t(CLOTH, 0.3, 0.95), book, kit.flat(SPONGE, 0.7))
    return c.done()


def cover(P, top):
    """A board's face: cloth, a gilt double rule, a gilt sun in the middle, the groove of the hinge."""
    x, y = P[:, 0], P[:, 1]
    weave = jp.noise(np.stack([x * 6, y, P[:, 2]], axis=1), 0.012, 3) * 0.5 + jp.noise(np.stack([x, y * 6, P[:, 2]], axis=1), 0.012, 4) * 0.5
    col = np.tile(RED, (len(P), 1)) * (0.94 + 0.12 * weave)[:, None]
    col = S.mix(col, DARK, 0.7 * np.exp(-((y + W / 2 - 0.085) / 0.014) ** 2))                    # the hinge
    if not top:
        return col
    cy = 0.035                                                                                    # the panel sits clear of the hinge
    d = np.maximum(np.abs(x) - (L / 2 - 0.085), np.abs(y - cy) - (W / 2 - 0.125))                # rules: a box distance
    gold = np.maximum(np.exp(-(d / 0.009) ** 2), np.exp(-((d + 0.035) / 0.005) ** 2))
    r, th = np.hypot(x, y - cy), np.arctan2(y - cy, x)
    rays = (np.abs(((th / (2 * math.pi) * 12.0) % 1.0) - 0.5) < 0.22) & (r > 0.165) & (r < 0.255)
    sun = np.maximum(S.smooth(0.125, 0.117, r), rays.astype(float))
    sun = np.maximum(sun, np.exp(-((r - 0.29) / 0.006) ** 2))
    for sx in (-1, 1):                                                                            # a diamond at each end of the panel
        dd = np.abs(x - sx * 0.47) + np.abs(y - cy)
        sun = np.maximum(sun, S.smooth(0.062, 0.054, dd))
    g = np.clip(np.maximum(gold, sun), 0, 1)
    shine = 0.85 + 0.30 * jp.noise(P, 0.10, 8)
    return S.mix(col, GOLD[None, :] * shine[:, None], g)


def skin(P, N):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    col = np.tile(PAPER, (len(P), 1))
    leaves = jp.noise(np.stack([x * 0.02, y * 0.02, z], axis=1), 0.014, 5)                       # the leaves, edge on
    col = col * (0.86 + 0.16 * leaves)[:, None]
    col = S.mix(col, (0.80, 0.72, 0.56), 0.5 * S.smooth(0.03, 0.0, np.minimum(z - B, T - B - z)))  # shadow under the boards
    board = (z < B + 0.0006) | (z > T - B - 0.0006)
    col = np.where(board[:, None], cover(P, False), col)
    col = np.where((board & (N[:, 2] > 0.7))[:, None], cover(P, True), col)
    spine = (y < -W / 2 + 0.008) & ~board
    sp = np.tile(RED, (len(P), 1)) * (0.92 + 0.14 * jp.noise(P, 0.02, 3))[:, None]
    sp = sp * (0.82 + 0.18 * np.sin(np.clip((z - B) / (T - 2 * B), 0, 1) * math.pi))[:, None]     # the round of the spine
    bands = np.zeros(len(P))
    for bx in (-0.60, -0.54, 0.54, 0.60):
        bands = np.maximum(bands, S.smooth(0.011, 0.007, np.abs(x - bx)))
    bands = np.maximum(bands, ((np.abs(x) < 0.30) & (np.abs(z - T / 2) < 0.045)).astype(float))   # the title's gilt label
    bands = np.where((np.abs(x) < 0.27) & (np.abs(z - T / 2) < 0.022) & (((x + 0.27) % 0.09) < 0.06), 0.0, bands)   # with dark blocks for words
    sp = S.mix(sp, GOLD, bands)
    return np.where(spine[:, None], sp, col)


def inside(P):
    y, z = P[:, 1], P[:, 2]
    dr = np.minimum(np.minimum(z - B, T - B - z), y + W / 2 - 0.03)          # how far inside the red boards and spine
    dp = CUT.depth(P)                                                        # and inside the white of the page edges
    red = dr + 0.018 <= dp
    return cake(P, np.maximum(np.minimum(dr + 0.018, dp), 0), BANDS, np.where(red[:, None], RED * 0.97, PAPER * 0.98),
                skin_t=0.018, coat_t=0.012, crumb=(0.98, 0.80, 0.42))


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    cuts = H.part(p, "P?_Cut")
    p.colour[body] = skin(p.P[body], p.N[body])
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.12, mask=body)
    p.occlude(0.45, mask=body)
    p.light(amount=0.05, mask=cuts)
