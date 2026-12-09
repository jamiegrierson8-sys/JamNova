"""Real or Cake: the compact camera. Outside, a pocket camera of no real maker: a teal leatherette
body under a silver top plate, a black lens in a silver ring, a rubber grip, a flash and a finder
window, an orange shutter button, a mode dial, a screen on the back. Cut in two by one plane across
x, beside the lens, it is cake: chocolate sponge with two bands of orange curd and one of dark
ganache, a crumb coat and a skin of fondant in the camera's colours.

Made as the choppable foods are (`cut_v1`, `food_apple`): the whole mesh is the camera; P1 is the grip
half (-x: grip, shutter button), P2 the lens half (+x: lens, dial). It stands on z = 0, 1.3 wide, the
lens to -y.
"""
import math
import sys

import numpy as np

import cut_v1 as cut
import props_v1 as H
from props_v1 import UP, Frame, jp, kit, lathe, prism

from cake_burger import cake, mix

MOD = sys.modules[__name__]
FAMILY, SLUG, PREFIX, HEIGHT = "cakes", "cake-camera-v1", "CAKECAMERA", 0.875
TEXTURE, PAINT = 512, 1024
TEAL, SPONGE, DARK, SILVER = H.X[0], H.X[1], H.X[2], H.X[3]
CUT = cut.Cut(cut.slabs((0, 0, 0), (1, 0, 0), [0.001]))
MOVING = CUT.moving(size=0.8, direction=(0.0, -1.0, 0.0), gap=1.0, first=1.2)
WEIGHTS = {"P?_Cut": 1.5}
INFO = dict(name="Real or Cake: compact camera", category="real or cake, cuttable", cut=CUT.info(),
            notes="CAKECAMERA is the whole camera (the real object and the uncut cake alike); CAKECAMERA_P1 (grip) and P2 (lens) are its halves, in place. "
                  "Inside: chocolate sponge, orange curd, dark ganache.")
VIEWS = [("whole", (-0.7, -1.2, 0.6)), ("from the right", (1.2, -0.9, 0.6)), ("from above", (0.0, -0.5, 1.6))]
FAA = Frame((0, 0, 0), (0, -1, 0))                   # p(x, z, depth to -y)
W, D, PLATE = 1.30, 0.42, 0.665
LENS, DIAL, SHUTTER = (0.30, 0.36), (0.36, 0.0), (-0.42, 0.0)


def make():
    CUT.trees = []
    c = H.Asset(MOD)
    o = lambda dw: kit.rrect(0.0, 0.0, W - dw, D - dw, 0.09 - dw / 2, 3)
    body = kit.loft(UP, [(o(0.05), 0.0), (o(0.0), 0.03), (o(0.0), PLATE - 0.01), (o(0.04), PLATE + 0.02), (o(0.04), 0.775), (o(0.10), 0.80)])
    CUT.add(c, "Body", c.t(TEAL, 0.35, 0.95), body, kit.flat(SPONGE, 0.8))
    CUT.keep(c, "Lens", c.t(DARK, 0.3, 0.9), lathe(FAA, LENS[0], LENS[1], [(0.25, 0.19), (0.25, 0.27), (0.225, 0.285), (0.225, 0.37), (0.19, 0.385), (0.16, 0.34), (0.0, 0.325)], sides=16), piece=2)
    CUT.keep(c, "Grip", c.t(DARK, 0.3, 0.9), prism(UP, kit.rrect(-0.50, -0.215, 0.20, 0.14, 0.05, 3), 0.045, 0.63), piece=1)
    CUT.keep(c, "Shutter", c.t(DARK, 0.3, 0.9), lathe(UP, SHUTTER[0], SHUTTER[1], [(0.085, 0.78), (0.085, 0.835), (0.065, 0.85), (0.0, 0.85)], sides=12), piece=1)
    CUT.keep(c, "Dial", c.t(SILVER, 0.3, 0.9), lathe(UP, DIAL[0], DIAL[1], [(0.14, 0.78), (0.14, 0.86), (0.12, 0.875), (0.0, 0.875)], sides=16), piece=2)
    return c.done()


def box(a, b, ca, cb, wa, wb, soft=0.008):
    return np.clip((wa / 2 - np.abs(a - ca)) / soft, 0, 1) * np.clip((wb / 2 - np.abs(b - cb)) / soft, 0, 1)


def skin(P, N=None):
    """The body's outside at points P: leatherette, the silver plates, the windows in front, the screen behind."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    silver = np.array([0.68, 0.70, 0.75])
    col = np.array([0.03, 0.60, 0.58])[None, :] * (0.92 + 0.16 * jp.noise(P, 0.018, 6))[:, None]     # the grain of the leatherette
    brushed = silver[None, :] * (0.94 + 0.10 * jp.noise(P * np.array([0.06, 1.0, 1.0]), 0.012, 7))[:, None]
    plate = np.clip((z - PLATE + 0.012) / 0.006, 0, 1) + np.clip((0.032 - z) / 0.006, 0, 1)
    col = col * (1 - np.clip(plate, 0, 1)[:, None]) + brushed * np.clip(plate, 0, 1)[:, None]
    col = mix(col, (0.10, 0.12, 0.14), np.clip(1 - np.abs(z - PLATE + 0.012) / 0.007, 0, 1))        # the line under the top plate
    front, back = y < -0.19, y > 0.19
    col = mix(col, (0.25, 0.27, 0.30), box(x, z, -0.23, 0.555, 0.30, 0.135) * front)                # the flash in its frame
    flash = box(x, z, -0.23, 0.555, 0.26, 0.095) * front
    col = mix(col, np.array([0.93, 0.96, 1.0])[None, :] * (0.88 + 0.12 * (np.sin(x * 260) > 0))[:, None], flash)
    col = mix(col, (0.06, 0.07, 0.10), box(x, z, -0.005, 0.585, 0.085, 0.07) * front)               # the finder window
    col = mix(col, (0.95, 0.20, 0.12), np.clip((0.022 - np.hypot(x + 0.03, z - 0.47)) / 0.006, 0, 1) * front)     # a small lamp
    col = mix(col, (0.05, 0.05, 0.06), box(x, z, -0.16, 0.34, 0.74, 0.52) * back)                   # the screen in its frame
    glass = np.array([0.10, 0.16, 0.26])[None, :] * (1.0 + 1.4 * np.clip(1 - np.abs(x + z - 0.30) / 0.10, 0, 1))[:, None]
    col = mix(col, glass, box(x, z, -0.16, 0.34, 0.68, 0.46) * back)
    for bz in (0.20, 0.34, 0.48):                                                                   # three keys beside it
        col = mix(col, (0.84, 0.86, 0.90), np.clip((0.038 - np.hypot(x - 0.43, z - bz)) / 0.006, 0, 1) * back)
    if N is not None:
        L = np.array([-0.42, -0.50, 0.76])
        lit = np.clip(N @ (L / np.linalg.norm(L)), 0, 1)
        col = col + (0.07 * lit ** 3)[:, None]
    return np.clip(col, 0, 1)


def inside(P):
    curd = (1.0, 0.56, 0.04)
    return cake(P, CUT.depth(P), [(0.40, 0.22, 0.12)], [(0.20, 0.032, curd), (0.40, 0.034, (0.13, 0.06, 0.04)), (0.60, 0.032, curd)], skin(P), seed=29)


def paint(p, c):
    body = H.part(p, "W_Body", "P?_Body")
    lens = H.part(p, "W_Lens", "P?_Lens")
    grip = H.part(p, "W_Grip", "P?_Grip")
    shut = H.part(p, "W_Shutter", "P?_Shutter")
    dial = H.part(p, "W_Dial", "P?_Dial")
    cuts = H.part(p, "P?_Cut")
    out = body | lens | grip | shut | dial
    p.colour[body] = skin(p.P[body], p.N[body])
    P = p.P[lens]                                                                                   # the lens: a silver ring, a black barrel, deep glass
    rr, d = np.hypot(P[:, 0] - LENS[0], P[:, 2] - LENS[1]), -P[:, 1]
    col = np.tile(np.array([0.09, 0.09, 0.11]), (len(P), 1))
    col = mix(col, (0.68, 0.70, 0.75), np.clip((rr - 0.232) / 0.006, 0, 1))
    col = mix(col, (0.30, 0.31, 0.34), np.clip(1 - np.abs(d - 0.33) / 0.012, 0, 1) * (rr > 0.21))
    col = mix(col, (0.95, 0.50, 0.08), np.clip(1 - np.abs(rr - 0.205) / 0.008, 0, 1) * (d > 0.37))  # an orange ring on the front
    face = (rr < 0.165) & (d > 0.30)
    t = np.clip(rr / 0.165, 0, 1)
    deep = np.array([0.04, 0.05, 0.12])[None, :] * (1 - t[:, None]) + np.array([0.16, 0.22, 0.48])[None, :] * t[:, None]
    deep = mix(deep, (0.50, 0.30, 0.75), 0.6 * np.clip(1 - np.abs(rr - 0.10) / 0.02, 0, 1))
    deep = mix(deep, (1.0, 1.0, 1.0), np.clip((0.035 - np.hypot(P[:, 0] - LENS[0] + 0.06, P[:, 2] - LENS[1] - 0.07)) / 0.01, 0, 1))
    col[face] = deep[face]
    p.colour[lens] = col
    P = p.P[grip]
    p.colour[grip] = np.array([0.11, 0.12, 0.14])[None, :] * (0.80 + 0.35 * (np.sin(P[:, 2] * 150) > 0))[:, None]
    P = p.P[shut]
    p.colour[shut] = np.array([0.96, 0.36, 0.08])[None, :] * (0.85 + 0.15 * np.clip((P[:, 2] - 0.80) / 0.04, 0, 1))[:, None]
    P = p.P[dial]
    ang = np.arctan2(P[:, 1] - DIAL[1], P[:, 0] - DIAL[0])
    col = np.array([0.68, 0.70, 0.75])[None, :] * np.where(P[:, 2] < 0.858, 0.78 + 0.22 * (np.sin(ang * 16) > 0), 1.0)[:, None]
    col = mix(col, (0.95, 0.36, 0.08), np.clip((0.02 - np.hypot(P[:, 0] - DIAL[0] - 0.07, P[:, 1] - DIAL[1])) / 0.006, 0, 1))
    p.colour[dial] = col
    p.colour[cuts] = inside(p.P[cuts])
    p.light(amount=0.16, mask=out)
    p.occlude(0.5, mask=out)
    p.light(amount=0.06, mask=cuts)
