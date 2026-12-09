"""Real or Cake: the phone. A midnight-blue smartphone lying on its back, its home screen lit (an
invented one: a sunset wallpaper, a weather card, twenty plain icons, a dock), and the two halves a
knife makes of it: red velvet sponge round a band of cream cheese, under near-black fondant.

One cuttable, made as the foods are (`cut_v1`): one solid lofted up z, the top of the phone to +y,
cut once across its length (the plane's normal is y; the halves are still set apart along x to be
painted). The side buttons are on the top half and go whole with P2. The inside is `cake_mug.cake`.
"""
import sys

import numpy as np

import cut_v1 as cut
import food_shapes as S
import props_v1 as H
from props_v1 import UP, box, jp, kit
from cake_mug import cake

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-phone-v1", "CAKEPHONE", 0.14
TEXTURE, PAINT = 512, 1024
CASE, SPONGE, GLASS_, KEY = H.X[0], H.X[1], H.X[2], H.X[3]
CUT = cut.Cut(cut.slabs((0, 0, 0), (0, 1, 0), [0.001]))
MOVING = CUT.moving(size=0.8, gap=1.2)
WEIGHTS = {"P?_Cut": 3.0}
INFO = dict(name="Phone (real or cake)", category="real or cake, choppable", cut=CUT.info(),
            notes="CAKEPHONE is the whole phone (the real object and the uncut cake alike); CAKEPHONE_P1 (the lower half) and _P2 (the upper half, with the side buttons) are its halves, in place. Inside: red velvet sponge, cream cheese.")
VIEWS = [("whole and halves", (-0.4, -1.1, 1.1)), ("from the right", (1.0, -0.8, 1.0)), ("from above", (0.0, -0.3, 1.6))]
W, L, T = 0.80, 1.60, 0.14
SX, SY, SR = 0.365, 0.765, 0.085                       # the screen: half its width, half its length, its corner
NIGHT, FRAME = np.array([0.075, 0.085, 0.13]), np.array([0.30, 0.34, 0.46])
COLS, ROWS = (-0.255, -0.085, 0.085, 0.255), (0.425, 0.255, 0.085, -0.085, -0.255)
ICONS = [(0.20, 0.78, 0.36), (0.20, 0.56, 0.98), (0.98, 0.30, 0.30), (1.0, 0.72, 0.10), (0.62, 0.36, 0.96), (0.98, 0.45, 0.75), (0.10, 0.80, 0.80), (1.0, 0.50, 0.15)]
BANDS = [(0.054, (0.68, 0.06, 0.10), "sponge"), (0.088, (1.0, 0.97, 0.90), "fill"), (9.0, (0.68, 0.06, 0.10), "sponge")]


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    ring = lambda s: kit.rrect(0, 0, W - 2 * s, L - 2 * s, 0.11 - s, 4)
    CUT.add(c, "Body", c.t(CASE, 0.3, 0.95), kit.loft(UP, [(ring(0.014), 0.0), (ring(0.0), 0.016), (ring(0.0), T - 0.016), (ring(0.012), T)]), kit.flat(SPONGE, 0.7))
    CUT.keep(c, "Power", c.t(KEY, 0.3, 0.95), box(W / 2 - 0.012, W / 2 + 0.014, 0.24, 0.40, 0.048, 0.092, e=0.006), piece=2)
    CUT.keep(c, "Volume", c.t(KEY, 0.3, 0.95), box(-W / 2 - 0.014, -W / 2 + 0.012, 0.30, 0.55, 0.048, 0.092, e=0.006), piece=2)
    return c.done()


def rbox(x, y, cx, cy, hx, hy, r):
    """Distance to a round-cornered box (negative inside)."""
    qx, qy = np.abs(x - cx) - (hx - r), np.abs(y - cy) - (hy - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def glyph(k, u, v):
    """A plain white sign for icon k, on u, v from -1 to 1."""
    r = np.hypot(u, v)
    return [r < 0.52,
            (r < 0.58) & (r > 0.34),
            (u > -0.36) & (np.abs(v) < (0.50 - u) * 0.62),
            (np.abs(u) < 0.52) & ((np.abs(v - 0.36) < 0.10) | (np.abs(v) < 0.10) | (np.abs(v + 0.36) < 0.10)),
            ((np.abs(u) < 0.13) & (np.abs(v) < 0.52)) | ((np.abs(v) < 0.13) & (np.abs(u) < 0.52)),
            np.abs(u) + np.abs(v) < 0.60,
            ((np.abs(u) < 0.52) & (np.abs(v - 0.08) < 0.34)) | ((np.abs(u + 0.20) + np.abs(v + 0.30)) < 0.26)][k % 7]


def icon(col, x, y, cx, cy, k, h=0.0625):
    d = rbox(x, y, cx, cy, h, h, 0.022)
    col = S.mix(col, col * 0.55, 0.6 * S.smooth(0.016, 0.0, d - 0.004) * (y < cy + 0.05))        # a soft shadow below
    rgb = np.array(ICONS[(k * 3 + k // 4) % len(ICONS)])
    face = rgb[None, :] * (0.90 + 0.22 * np.clip((y - cy) / h, -1, 1) * 0.5 + 0.11)[:, None]
    col = S.mix(col, face, S.smooth(0.004, -0.004, d))
    sign = glyph(k, (x - cx) / h, (y - cy) / h) & (d < -0.008)
    return np.where(sign[:, None], np.array([1.0, 1.0, 0.98]), col)


def screen(P):
    x, y = P[:, 0], P[:, 1]
    t = np.clip((y + SY) / (2 * SY), 0, 1)
    col = S.mix(np.tile(np.array([0.10, 0.08, 0.36]), (len(P), 1)), (0.80, 0.20, 0.52), S.smooth(0.05, 0.60, t))    # the wallpaper: dusk
    col = S.mix(col, (1.0, 0.62, 0.22), S.smooth(0.55, 1.0, t))
    for k, (base, amp, tone) in enumerate([(-0.30, 0.05, (0.20, 0.08, 0.40)), (-0.48, 0.04, (0.12, 0.05, 0.30))]):   # two ranges of hills
        hill = base + amp * np.sin(x * (9.0 + 4 * k) + 1.0 + 2 * k)
        col = S.mix(col, tone, S.smooth(hill + 0.006, hill - 0.006, y))
    card = rbox(x, y, 0.0, 0.615, 0.325, 0.085, 0.035)                                               # a weather card
    col = S.mix(col, (1.0, 1.0, 1.0), 0.30 * S.smooth(0.004, -0.004, card))
    col = S.mix(col, (1.0, 0.84, 0.20), S.smooth(0.050, 0.043, np.hypot(x + 0.215, y - 0.615)))
    for by, bw in ((0.645, 0.20), (0.595, 0.13)):
        col = S.mix(col, (1.0, 1.0, 1.0), 0.95 * S.smooth(0.003, -0.003, rbox(x, y, -0.10 + bw / 2 + 0.0, by, bw / 2, 0.014, 0.012)))
    for k in range(3):                                                                               # three days ahead
        col = S.mix(col, (1.0, 1.0, 1.0), 0.85 * S.smooth(0.003, -0.003, rbox(x, y, 0.19 + 0.045 * k, 0.60 + 0.012 * k, 0.012, 0.025 + 0.012 * k, 0.008)))
    n = 0
    for cy in ROWS:
        for cx in COLS:
            col = icon(col, x, y, cx, cy, n)
            n += 1
    for k in range(3):                                                                               # which page
        col = S.mix(col, (1.0, 1.0, 1.0), (0.95 if k == 0 else 0.45) * S.smooth(0.013, 0.009, np.hypot(x - 0.045 * (k - 1), y + 0.40)))
    dock = rbox(x, y, 0.0, -0.625, 0.335, 0.095, 0.045)
    col = S.mix(col, (1.0, 1.0, 1.0), 0.32 * S.smooth(0.004, -0.004, dock))
    for i, cx in enumerate(COLS):
        col = icon(col, x, y, cx, -0.625, 21 + i * 2)
    col = S.mix(col, (1.0, 1.0, 1.0), 0.95 * S.smooth(0.003, -0.003, rbox(x, y, -0.25, 0.728, 0.05, 0.012, 0.010)))   # the status bar
    for k in range(3):
        col = S.mix(col, (1.0, 1.0, 1.0), 0.95 * S.smooth(0.003, -0.003, rbox(x, y, 0.17 + 0.022 * k, 0.722 + 0.004 * k, 0.007, 0.008 + 0.004 * k, 0.004)))
    col = S.mix(col, (1.0, 1.0, 1.0), 0.95 * S.smooth(0.003, -0.003, rbox(x, y, 0.275, 0.728, 0.028, 0.012, 0.006)))
    col = S.mix(col, (0.02, 0.02, 0.03), S.smooth(0.017, 0.013, np.hypot(x, y - 0.728)))             # the camera
    col = S.mix(col, (1.0, 1.0, 1.0), 0.10 * S.smooth(0.10, 0.0, np.abs(x * 0.8 + y * 0.6 - 0.25)))  # light across the glass
    return np.clip(col, 0, 1)


def skin(P, N):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    col = np.tile(NIGHT, (len(P), 1))
    side = np.abs(N[:, 2]) < 0.6
    band = S.mix(np.tile(FRAME, (len(P), 1)), (0.62, 0.68, 0.82), np.exp(-((z - 0.095) / 0.018) ** 2))   # the metal frame and the light along it
    col = np.where(side[:, None], band, col)
    top = (N[:, 2] > 0.6) & (z > T - 0.02)
    lit = top & (rbox(x, y, 0, 0, SX, SY, SR) < 0)
    col = np.where((top & ~lit)[:, None], np.array([0.02, 0.02, 0.03]), col)
    if lit.any():
        col[lit] = screen(P[lit])
    return col, lit


def inside(P):
    z = P[:, 2]
    depth = CUT.depth(P)
    dark = np.where((z > T / 2)[:, None], np.array([0.03, 0.03, 0.05]), NIGHT * 0.9)
    return cake(P, depth, BANDS, dark, skin_t=0.013, coat_t=0.008, crumb=(0.68, 0.06, 0.10), wave=0.003)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    keys = H.part(p, "W_Power", "P?_Power", "W_Volume", "P?_Volume")
    cuts = H.part(p, "P?_Cut")
    col, lit = skin(p.P[body], p.N[body])
    p.colour[body] = col
    if keys.any():
        p.colour[keys] = np.array([0.52, 0.58, 0.74])
    p.colour[cuts] = inside(p.P[cuts])
    dull = body.copy()
    dull[body] = ~lit                                                          # the screen gives its own light
    p.light(amount=0.14, mask=dull | keys)
    p.occlude(0.40, mask=dull | keys)
    p.light(amount=0.04, mask=cuts)
