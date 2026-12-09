"""Real or Cake: the game controller. Outside, a chunky blue gamepad of no real maker: two grips, two
thumbsticks, a cross pad, four coloured buttons, a light bar and two small keys. Cut in two by one
plane across x, between the grips, it is cake: red velvet sponge with two bands of cream-cheese
frosting, a crumb coat and a skin of blue fondant.

Made as the choppable foods are (`cut_v1`, `food_apple`): the whole mesh is the controller; P1 is the
left half (-x: a stick and the cross pad), P2 the right (+x: the buttons and a stick). It lies on
z = 0, 1.6 wide, the grips towards -y (the player).
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import props_v1 as H
from props_v1 import UP, Frame, jp, kit, lathe, prism

from cake_burger import cake, mix

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-controller-v1", "CAKECONTROLLER", 0.515
TEXTURE, PAINT = 512, 1024
BLUE, SPONGE, DARK = H.X[0], H.X[1], H.X[2]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.001]))
MOVING = CUT.moving(size=1.15, direction=(0.0, -1.0, 0.0), gap=1.0, first=1.2)
WEIGHTS = {"P?_Cut": 1.6}
INFO = dict(name="Real or Cake: game controller", category="real or cake, cuttable", cut=CUT.info(),
            notes="CAKECONTROLLER is the whole controller (the real object and the uncut cake alike); CAKECONTROLLER_P1 (left) and P2 (right) are its halves, in place. "
                  "Inside: red velvet sponge, cream-cheese frosting.")
VIEWS = [("whole", (-0.7, -1.0, 1.0)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.3, 1.6))]
FXX = Frame((0, 0, 0), (1, 0, 0))                    # p(y, z, x)
HALF = [(0.10, -0.30, 0.42, 0.38, 0.01), (0.26, -0.36, 0.41, 0.39, 0.005), (0.40, -0.60, 0.38, 0.40, 0.0), (0.58, -0.68, 0.34, 0.40, 0.0),
        (0.74, -0.60, 0.24, 0.30, 0.04), (0.80, -0.42, 0.10, 0.16, 0.10)]                # |x|, front, back, height, base
STICKS = [(-0.50, 0.10, 1), (0.30, -0.20, 2)]
PAD = (-0.30, -0.20)
BUTTONS = (0.50, 0.10)
BUTTON = [((0.115, 0.0), (0.95, 0.16, 0.20)), ((-0.115, 0.0), (1.0, 0.80, 0.08)), ((0.0, 0.115), (0.20, 0.80, 0.32)), ((0.0, -0.115), (1.0, 0.45, 0.72))]


def sec(yf, yb, h, z0, n=16, e=3.0):
    cy, cz, a, b = (yf + yb) / 2, z0 + h / 2, (yb - yf) / 2, h / 2
    out = []
    for k in range(n):
        co, si = math.cos(2 * math.pi * (k + 0.5) / n), math.sin(2 * math.pi * (k + 0.5) / n)
        out.append((cy + a * math.copysign(abs(co) ** (2 / e), co), cz + b * math.copysign(abs(si) ** (2 / e), si)))
    return out


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    rows = [(sec(*s[1:]), -s[0]) for s in reversed(HALF)] + [(sec(*s[1:]), s[0]) for s in HALF]
    CUT.add(c, "Body", c.t(BLUE, 0.35, 0.95), kit.loft(FXX, rows, soft=True), kit.flat(SPONGE, 0.8))
    stick = [(0.135, 0.33), (0.135, 0.405), (0.115, 0.415), (0.06, 0.42), (0.055, 0.45), (0.115, 0.46), (0.115, 0.50), (0.09, 0.515), (0.0, 0.515)]
    for x, y, k in STICKS:
        CUT.keep(c, "Stick", c.t(DARK, 0.3, 0.9), lathe(UP, x, y, stick, sides=12), piece=k)
    a, b = 0.045, 0.13
    cross = [(-a, -b), (a, -b), (a, -a), (b, -a), (b, a), (a, a), (a, b), (-a, b), (-a, a), (-b, a), (-b, -a), (-a, -a)]
    CUT.keep(c, "Pad", c.t(DARK, 0.3, 0.9), prism(UP, [(PAD[0] + u, PAD[1] + v) for u, v in cross], 0.33, 0.425), piece=1)
    for (dx, dy), _ in BUTTON:
        CUT.keep(c, "Buttons", c.t(DARK, 0.3, 0.9), lathe(UP, BUTTONS[0] + dx, BUTTONS[1] + dy, [(0.064, 0.33), (0.064, 0.42), (0.046, 0.437), (0.0, 0.437)], sides=10), piece=2)
    return c.done()


def skin(P, N=None):
    """The shell: bright blue above, navy below the seam, darker grips, a light bar and two small keys."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    col = np.tile(np.array([0.10, 0.40, 0.96]), (len(P), 1))
    col = mix(col, (0.05, 0.17, 0.50), np.clip((0.175 - z) / 0.012, 0, 1))                          # the lower shell
    col = mix(col, (0.03, 0.08, 0.24), np.clip(1 - np.abs(z - 0.178) / 0.008, 0, 1))                # the seam between them
    col = mix(col, (0.05, 0.17, 0.50), 0.75 * np.clip((-0.40 - y) / 0.03, 0, 1) * (z > 0.17))       # the ends of the grips
    top = z > 0.30
    bar = np.clip((0.16 - np.abs(x)) / 0.01, 0, 1) * np.clip((0.022 - np.abs(y - 0.30)) / 0.008, 0, 1) * top
    col = mix(col, (0.80, 0.97, 1.0), bar)                                                          # the light bar
    for sx in (-1, 1):                                                                              # two small keys
        key = np.clip((0.042 - np.abs(x - sx * 0.11)) / 0.008, 0, 1) * np.clip((0.018 - np.abs(y - 0.17)) / 0.008, 0, 1) * top
        col = mix(col, (0.86, 0.88, 0.92), key)
    for cx, cy, r in [(s[0], s[1], 0.165) for s in STICKS] + [(PAD[0], PAD[1], 0.175), (BUTTONS[0], BUTTONS[1], 0.215)]:
        d = np.hypot(x - cx, y - cy)                                                                # a sunk ring round every control
        col = mix(col, (0.05, 0.20, 0.60), 0.8 * np.clip(1 - np.abs(d - r) / 0.012, 0, 1) * top)
    if N is not None:
        L = np.array([-0.42, -0.50, 0.76])
        lit = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
        col = col + (0.10 * lit ** 3 + 0.16 * lit ** 16)[:, None]
    return np.clip(col, 0, 1)


def inside(P):
    cream = (1.0, 0.97, 0.90)
    return cake(P, CUT.depth(P), [(0.72, 0.08, 0.11)], [(0.14, 0.023, cream), (0.265, 0.023, cream)], skin(P), icing=0.022, coat=0.016, seed=17)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    stick = H.part(p, "W_Stick", "P?_Stick")
    pad = H.part(p, "W_Pad", "P?_Pad")
    btn = H.part(p, "W_Buttons", "P?_Buttons")
    cuts = H.part(p, "P?_Cut")
    out = body | stick | pad | btn
    p.colour[body] = skin(p.P[body], p.N[body])
    P = p.P[stick]
    col = np.tile(np.array([0.12, 0.12, 0.15]), (len(P), 1))
    col = mix(col, (0.30, 0.31, 0.36), np.clip((P[:, 2] - 0.49) / 0.01, 0, 1))                      # the thumb caps
    col = mix(col, (0.03, 0.03, 0.05), np.clip(1 - np.abs(P[:, 2] - 0.435) / 0.025, 0, 1))
    p.colour[stick] = col
    P = p.P[pad]
    col = np.tile(np.array([0.13, 0.13, 0.16]), (len(P), 1))
    d = np.maximum(np.abs(P[:, 0] - PAD[0]), np.abs(P[:, 1] - PAD[1]))
    col = mix(col, (0.42, 0.44, 0.50), np.clip(1 - np.abs(d - 0.095) / 0.012, 0, 1) * (P[:, 2] > 0.42))   # four ticks
    p.colour[pad] = col
    P = p.P[btn]
    col = np.zeros((len(P), 3))
    for (dx, dy), rgb in BUTTON:
        near = np.hypot(P[:, 0] - BUTTONS[0] - dx, P[:, 1] - BUTTONS[1] - dy) < 0.09
        col[near] = rgb
    col = col * (0.80 + 0.20 * np.clip((P[:, 2] - 0.40) / 0.03, 0, 1))[:, None]
    p.colour[btn] = col
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.16, mask=out)
    p.occlude(0.5, mask=out)
    p.light(amount=0.06, mask=cuts)
