# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 10, the inferno desk: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t10_art.py
"""
import math

import numpy as np
from PIL import ImageDraw

import desk_v3_artlib as A

T = 10
EMBER, GOLD, HOT, CRIMSON, DEEP = (255, 120, 24), (255, 190, 60), (255, 240, 170), (220, 40, 30), (26, 6, 8)
PANEL = (20, 6, 8)


def flame(im, cx, cy, s, colour=EMBER, core=HOT):
    """Our flame mark: a leaning tongue with a smaller one inside (cx, cy its foot; s its height, as a share of the width)."""
    w, h = im.size
    k = s * w / h                                                     # the height as a share of the picture's height
    outer = [(0.0, 0.0), (-0.30, 0.10), (-0.42, 0.34), (-0.30, 0.56), (-0.20, 0.44), (-0.10, 0.80), (0.06, 1.0), (0.04, 0.74), (0.26, 0.56), (0.40, 0.30), (0.28, 0.08)]
    inner = [(0.0, 0.04), (-0.16, 0.14), (-0.20, 0.30), (-0.06, 0.46), (0.02, 0.60), (0.12, 0.40), (0.20, 0.24), (0.13, 0.10)]
    A.poly(im, [(cx + x * s, cy + y * k) for x, y in outer], A.rgba(colour))
    A.poly(im, [(cx + x * s, cy + y * k) for x, y in inner], A.rgba(core))
    return im


def arc(im, cx, cy, r, a0, a1, colour, width):
    """A stroke round part of a circle (angles in degrees, counter-clockwise from the right)."""
    w, h = im.size
    ImageDraw.Draw(im).arc(((cx - r) * w, (1 - cy) * h - r * w, (cx + r) * w, (1 - cy) * h + r * w), -a1, -a0, fill=A.rgba(colour), width=max(1, round(width * w)))
    return im


def heat(w, h):
    """The ground every screen stands on: black-red, hotter towards the bottom."""
    return A.ui(w, h, (40, 8, 8), (96, 22, 6))


def main(w=520, h=306):
    """The big screen: a volcano at night behind two panels of readings, our flame in a ring of gauges."""
    im = A.landscape(w, h, sky=((30, 5, 12), (236, 96, 22)), sun=(255, 232, 150), far=(112, 26, 22), near=(20, 8, 14), ground=(222, 84, 10), snow=(255, 206, 90))
    glow = A.new(w, h)
    A.poly(glow, [(0.0, 0.0), (0.0, 0.16), (0.35, 0.22), (0.7, 0.12), (1.0, 0.19), (1.0, 0.0)], (255, 200, 90, 90))
    A.over(im, A.blur(glow, 6))
    A.rounded(im, 0.0, 0.925, 1.0, 1.0, 0.0, A.rgba(PANEL, 215))
    flame(im, 0.035, 0.938, 0.030)
    A.line(im, [(0.07, 0.962), (0.24, 0.962)], A.rgba(GOLD), 0.010)
    for i, c in enumerate((CRIMSON, EMBER, GOLD)):
        A.disc(im, 0.93 + i * 0.022, 0.962, 0.007, A.rgba(c))
    A.window(im, 0.025, 0.10, 0.27, 0.88, fill=PANEL, alpha=205, r=0.010)
    A.line(im, [(0.045, 0.83), (0.17, 0.83)], A.rgba(HOT), 0.012)
    A.bars(im, 0.045, 0.50, 0.25, 0.77, 8, colours=(CRIMSON, GOLD), seed=5)
    A.lines(im, 0.045, 0.14, 0.25, 0.44, 5, colours=(EMBER, GOLD, CRIMSON), width=0.011, seed=3, indent=False)
    A.window(im, 0.73, 0.10, 0.975, 0.88, fill=PANEL, alpha=205, r=0.010)
    A.plot(im, 0.75, 0.52, 0.955, 0.80, colour=GOLD, seed=8, width=0.007, fill=False)
    A.tiles(im, 0.75, 0.14, 0.955, 0.44, 4, 3, (EMBER, CRIMSON, GOLD), seed=2, lit=0.7)
    # the ring of gauges with the flame in it
    A.disc(im, 0.5, 0.50, 0.150, A.rgba(PANEL, 200))
    arc(im, 0.5, 0.50, 0.142, 200, 520, (90, 22, 12), 0.016)
    arc(im, 0.5, 0.50, 0.142, 210, 470, EMBER, 0.016)
    arc(im, 0.5, 0.50, 0.112, -30, 150, GOLD, 0.008)
    arc(im, 0.5, 0.50, 0.112, 190, 300, CRIMSON, 0.008)
    flame(im, 0.5, 0.385, 0.135)
    return A.screen_done(im, gloss=0.10, vignette=0.30)


def side(w=230, h=360, kind=0):
    """An upright screen of readings: a dial and a list (kind 0), or a wave and bars (kind 1)."""
    im = heat(w, h)
    A.rounded(im, 0.0, 0.93, 1.0, 1.0, 0.0, A.rgba(PANEL, 230))
    A.line(im, [(0.08, 0.965), (0.46, 0.965)], A.rgba(GOLD), 0.024)
    A.disc(im, 0.90, 0.965, 0.018, A.rgba(CRIMSON))
    if kind == 0:
        A.window(im, 0.06, 0.50, 0.94, 0.90, fill=PANEL, alpha=220, r=0.02)
        for r, c in ((0.30, (110, 26, 12)), (0.21, (140, 36, 12)), (0.12, (180, 52, 14))):
            arc(im, 0.5, 0.70, r, 0, 360, c, 0.012)
        arc(im, 0.5, 0.70, 0.30, 40, 150, EMBER, 0.022)
        A.poly(im, [(0.5, 0.70), (0.76, 0.795), (0.70, 0.83)], A.rgba(GOLD, 200))
        A.disc(im, 0.62, 0.74, 0.022, A.rgba(HOT))
        A.disc(im, 0.36, 0.66, 0.016, A.rgba(CRIMSON))
        A.window(im, 0.06, 0.05, 0.94, 0.46, fill=PANEL, alpha=220, r=0.02)
        A.lines(im, 0.12, 0.09, 0.88, 0.42, 6, colours=(EMBER, GOLD, CRIMSON), width=0.024, seed=6, indent=False, min_len=0.4)
    else:
        A.window(im, 0.06, 0.56, 0.94, 0.90, fill=PANEL, alpha=220, r=0.02)
        A.wave(im, 0.11, 0.60, 0.89, 0.86, colour=EMBER, n=20, seed=4)
        A.window(im, 0.06, 0.24, 0.94, 0.52, fill=PANEL, alpha=220, r=0.02)
        A.bars(im, 0.11, 0.27, 0.89, 0.49, 9, colours=(CRIMSON, GOLD), seed=9)
        A.window(im, 0.06, 0.05, 0.94, 0.20, fill=PANEL, alpha=220, r=0.02)
        flame(im, 0.17, 0.075, 0.10)
        A.line(im, [(0.30, 0.15), (0.84, 0.15)], A.rgba(GOLD), 0.022)
        A.line(im, [(0.30, 0.095), (0.66, 0.095)], A.rgba(EMBER), 0.022)
    return A.screen_done(im, gloss=0.10, vignette=0.30)


def crest(w=360, h=120):
    """The screen above: a spectrum of heat, a ring, three readings."""
    im = heat(w, h)
    A.bars(im, 0.20, 0.14, 0.80, 0.86, 26, colours=(CRIMSON, HOT), seed=7, gap=0.35)
    A.donut(im, 0.10, 0.5, 0.060, colours=(EMBER, GOLD, CRIMSON), back=(40, 8, 8))
    for i, c in enumerate((GOLD, EMBER, CRIMSON)):
        A.line(im, [(0.85, 0.72 - i * 0.22), (0.95, 0.72 - i * 0.22)], A.rgba(c), 0.016)
    return A.screen_done(im, gloss=0.08, vignette=0.25)


def lava(w, h, seed=3, cell=0.16, dark=(150, 26, 4), mid=EMBER, hot=HOT):
    """Molten rock seen from above: bright seams between slowly cooling plates."""
    rng = np.random.default_rng(seed)
    im = A.new(w, h)
    x, y = A.grid(im)
    aspect = h / w
    n = max(6, int(1.0 / cell * 1.0 / cell * aspect))
    px, py = rng.random(n), rng.random(n) * aspect
    d = np.sqrt((x[..., None] - px) ** 2 + (y[..., None] * aspect - py) ** 2)
    d.sort(axis=2)
    edge = d[..., 1] - d[..., 0]                                       # small along the seams between plates
    seam = 1.0 - A.smooth(0.0, cell * 0.30, edge)
    c = A.lerp(dark, mid, A.smooth(0.0, 0.7, seam))
    c = A.lerp(c, np.broadcast_to(np.array(hot, dtype=float), c.shape), A.smooth(0.65, 1.0, seam))
    return A.from_array(c)


def mat(w=464, h=152):
    """The mat: polished obsidian, a violet sheen across it, our flame faint in one corner."""
    im = A.ui(w, h, (26, 20, 44), (10, 8, 18))
    x, y = A.grid(im)
    a = np.asarray(im).astype(float)
    sheen = np.exp(-(((x * 0.8 + y * 0.5) - 0.62) / 0.13) ** 2) * 0.16 + np.exp(-(((x * 0.8 + y * 0.5) - 0.28) / 0.05) ** 2) * 0.09
    a[..., :3] += (np.array([150, 120, 255]) - a[..., :3]) * sheen[..., None]
    im = A.from_array(a[..., :3])
    mark = A.new(w, h)
    flame(mark, 0.925, 0.16, 0.085, colour=(120, 40, 20), core=(190, 80, 30))
    return A.over(im, mark)


if __name__ == "__main__":
    A.atlas(T, {"X0": ((214, 60, 0), (255, 170, 36)),           # LAVA      molten orange
                "X1": ((255, 176, 40), (255, 250, 206)),        # HOT       the yellow-white cores
                "X2": ((9, 8, 18), (58, 48, 96)),               # OBSIDIAN  black glass, violet where it catches light
                "X3": ((24, 20, 26), (92, 80, 88)),             # BASALT    the rock
                "X4": ((46, 18, 14), (132, 62, 40)),            # CRUST     rock that has been hot: red-brown
                "X5": ((50, 46, 54), (128, 118, 124))})         # ASH       paler rock for tops
    A.save(T, "main", main())
    A.save(T, "side-l", side(kind=0))
    A.save(T, "side-r", side(kind=1))
    A.save(T, "crest", crest())
    A.save(T, "keys", A.keys(640, 220, layout="tkl", cap=((30, 24, 30), (66, 56, 62)), gap=(40, 10, 4), legend=(255, 176, 60), lit_legends=True,
                             glow=[(255, 84, 10), (255, 176, 40), (255, 110, 16), (255, 190, 60), (255, 84, 10)],
                             accent=(190, 60, 20), accents=[(0, 0), (3, 12), (4, 13), (5, 9), (5, 10), (5, 11)]))
    A.save(T, "keyglow", A.blur(lava(320, 110, seed=4, cell=0.24, dark=(196, 46, 4), hot=(255, 206, 110)), 5))
    A.save(T, "lava", lava(256, 256, seed=7, cell=0.20))
    A.save(T, "mat", mat())
