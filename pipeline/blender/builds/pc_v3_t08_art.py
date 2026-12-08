# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 8, the exotic open-frame PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t08_art.py
"""
import numpy as np

import pc_v3_artlib as A

T = 8
RED, HOT, EMBER, DEEP = (255, 36, 40), (255, 150, 110), (255, 84, 48), (120, 8, 14)
STEEL, PLATE = (150, 156, 170), (64, 68, 80)


def cap(size=176):
    """The cooler's cap: black glass, our crown lit on it."""
    im = A.new(size, size, (9, 7, 9))
    glow = A.new(size, size)
    A.paste(glow, A.crown(256, RED), 0.5, 0.5, 0.66)
    A.over(im, A.blur(glow, 7))
    A.paste(im, A.crown(256, (255, 196, 170)), 0.5, 0.5, 0.60)
    return A.screen_gloss(im, 0.14)


def gpu(w=616, h=196):
    """The card's face between its fans: a dark shroud, lighter angled plates, slashes of light."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((18, 18, 22), (46, 46, 54), A.smooth(0.0, 1.0, y)))
    for x0 in (0.335, 0.630):                                         # angled plates between the fans
        A.poly(im, [(x0 - 0.030, 1.0), (x0 + 0.030, 1.0), (x0 + 0.012, 0.60), (x0 + 0.030, 0.40), (x0 + 0.030, 0.0), (x0 - 0.030, 0.0), (x0 - 0.012, 0.40),
                    (x0 - 0.030, 0.60)], (*PLATE, 255))
    A.poly(im, [(0.0, 0.0), (0.045, 0.0), (0.030, 0.5), (0.045, 1.0), (0.0, 1.0)], (*PLATE, 255))
    A.poly(im, [(0.925, 0.0), (1.0, 0.0), (1.0, 1.0), (0.925, 1.0), (0.955, 0.5)], (*PLATE, 255))
    A.line(im, [(0.05, 0.035), (0.92, 0.035)], (92, 96, 110, 255), 0.004)
    return im


def tray_back(w=550, h=476):
    """The back of the board's wall, which an open frame shows: pressed channels, openings with
    rubber lips, a drive on its sled, tie points. No cables: those are built."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((20, 21, 26), (50, 52, 62), A.smooth(0.0, 1.0, y)))
    for x0, y0, x1, y1 in ((0.06, 0.60, 0.13, 0.92), (0.30, 0.66, 0.37, 0.92), (0.72, 0.52, 0.79, 0.90), (0.20, 0.44, 0.52, 0.49)):   # openings
        A.rounded(im, x0 - 0.008, y0 - 0.008, x1 + 0.008, y1 + 0.008, 0.02, (70, 72, 84, 255))
        A.rounded(im, x0, y0, x1, y1, 0.016, (5, 5, 8, 255))
    A.rounded(im, 0.40, 0.56, 0.68, 0.90, 0.02, (14, 14, 18, 255))                 # the cut-out behind the cooler
    A.rounded(im, 0.415, 0.585, 0.665, 0.875, 0.015, (34, 36, 46, 255))
    for cx, cy in ((0.44, 0.61), (0.64, 0.61), (0.44, 0.85), (0.64, 0.85)):
        A.paste(im, A.bolt(64, STEEL), cx, cy, 0.03)
    A.rounded(im, 0.80, 0.10, 0.96, 0.44, 0.012, (86, 90, 104, 255))               # a drive on its sled
    A.rounded(im, 0.815, 0.13, 0.945, 0.41, 0.010, (26, 26, 32, 255))
    A.line(im, [(0.83, 0.37), (0.93, 0.37)], (*RED, 255), 0.006)
    A.paste(im, A.crown(128, (120, 124, 138)), 0.88, 0.25, 0.07)
    for cy in (0.97, 0.03):                                                       # the pressed rim
        A.line(im, [(0.02, cy), (0.98, cy)], (78, 80, 94, 255), 0.004)
    for cx, cy in ((0.03, 0.05), (0.97, 0.05), (0.03, 0.95), (0.97, 0.95), (0.56, 0.47), (0.86, 0.94)):
        A.paste(im, A.bolt(64, STEEL), cx, cy, 0.028)
    return im


def psu(w=424, h=250, fan=None):
    """The supply's side: its fan behind a mesh, a painted band, a plate."""
    im = A.behind_mesh(w, h, [(fan, 0.36, 0.5, 0.50)], cell=0.045, web=(40, 42, 52))
    A.poly(im, [(0.70, 0.0), (1.0, 0.0), (1.0, 1.0), (0.76, 1.0)], (30, 31, 38, 255))
    A.poly(im, [(0.70, 0.0), (0.735, 0.0), (0.795, 1.0), (0.76, 1.0)], (*RED, 255))
    A.paste(im, A.crown(128, (150, 154, 168)), 0.885, 0.52, 0.12)
    return im


def psu_rear(w=132, h=250):
    """The supply's end: holes, the socket, a red switch."""
    im = A.new(w, h, (34, 35, 42))
    A.over(im, A.hexmesh(w, h, cell=0.16, web=(46, 48, 58), clear=False))
    A.rounded(im, 0.14, 0.06, 0.86, 0.40, 0.04, (34, 35, 42, 255))
    A.rounded(im, 0.20, 0.10, 0.62, 0.36, 0.03, (6, 6, 9, 255))
    A.rounded(im, 0.68, 0.16, 0.82, 0.30, 0.02, (*RED, 255))
    return im


def rad_top(w=516, h=102):
    """The radiator from above: a black frame round fine fins."""
    im = A.new(w, h)
    x, y = A.grid(im)
    fins = 0.5 + 0.5 * np.sin(x * 2 * np.pi * 64)
    c = A.lerp((8, 8, 11), (52, 54, 64), fins * (0.6 + 0.4 * y))
    inside = (x > 0.035) & (x < 0.965) & (y > 0.16) & (y < 0.84)
    c = np.where(inside[..., None], c, np.array((26, 27, 33.0)))
    return A.from_array(c)


if __name__ == "__main__":
    A.atlas(T, {"X0": ((236, 10, 18), (255, 80, 60)),          # GLOW    the red light
                "X1": ((84, 2, 10), (212, 14, 28)),            # LACQUER deep red lacquer
                "X2": ((128, 8, 16), (236, 44, 44)),            # SLEEVE  red cable sleeving
                "X3": ((54, 58, 70), (202, 208, 222))})         # BRUSHED the frame's bright steel
    A.save(T, "fan", A.fan(256, ring=(RED, EMBER), blade=((54, 8, 10), (255, 132, 96)), cap=(40, 30, 32), blades=9))
    fan_dark = A.fan(192, lit=False, blade=((58, 60, 70), (196, 200, 214)), blades=11, cap=(186, 190, 202))
    A.save(T, "fan-gpu", fan_dark)
    A.save(T, "board", A.pcb(480, 384, base=((12, 10, 12), (30, 26, 30)), trace=(58, 40, 44), pad=(140, 130, 136), accent=RED, seed=8,
                             slots=[(0.05, 0.035, 0.80, 0.085)], sockets=[(0.425, 0.70, 0.30)],
                             clear=[(0.70, 0.37, 0.94, 0.98), (0.02, 0.54, 0.20, 0.98), (0.22, 0.90, 0.64, 1.0)]))
    A.save(T, "ram", A.sweep(64, 256, [HOT, RED, EMBER, RED], upright=True))
    A.save(T, "cap", cap())
    A.save(T, "gpu", gpu())
    A.save(T, "crown", A.crown(256, (52, 54, 64)))
    A.save(T, "tray-back", tray_back())
    A.save(T, "psu", psu(fan=fan_dark))
    A.save(T, "psu-rear", psu_rear())
    A.save(T, "rad-top", rad_top())
