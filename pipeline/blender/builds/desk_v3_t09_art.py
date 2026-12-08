# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 9, the cyber desk: its swatch atlas and its pictures (the holograms, the keys, the vents).

    uv run pipeline/blender/builds/desk_v3_t09_art.py
"""
import math

import numpy as np
from PIL import ImageDraw

import desk_v3_artlib as A

T = 9
# cold plasma: cyan leads, its hot cores near white, a deeper blue seconds it; violet is a rare mark
CYAN, ICE, VIOLET, BLUE, WHITE = (70, 235, 255), (205, 250, 255), (160, 100, 255), (60, 140, 255), (250, 253, 255)
PINK = BLUE                                                          # (the second colour of the first round, now blue)
DEEP, MID = (2, 6, 34), (5, 22, 86)                              # a pane's own colour, bottom and top


def arc(im, cx, cy, r, a0, a1, colour, width):
    """Part of a circle (degrees, clockwise from the right, as Pillow counts); r and width as shares of the picture's width."""
    w, h = im.size
    ImageDraw.Draw(im).arc(((cx - r) * w, (1 - cy) * h - r * w, (cx + r) * w, (1 - cy) * h + r * w), a0, a1, fill=A.rgba(colour), width=max(1, round(width * w)))


def hexagon(im, cx, cy, r, colour, width=None, turn=0.0):
    w, h = im.size
    pts = [(cx + r * math.cos(math.radians(turn + 60 * k)), cy + r * math.sin(math.radians(turn + 60 * k)) * w / h) for k in range(6)]
    if width is None:
        A.poly(im, pts, A.rgba(colour))
    else:
        A.line(im, pts + pts[:1], A.rgba(colour), width)


def pane(w, h, aspect_glow=(0.5, 0.5, 0.45)):
    """A hologram's ground: deep blue light, brighter in the middle, fine scan lines, a bright frame with corner ticks."""
    im = A.ui(w, h, MID, DEEP, glow=(*aspect_glow, (14, 60, 170)))
    a = np.asarray(im).astype(float)
    rows = (np.arange(a.shape[0]) // (2 * A.SS)) % 2
    a[..., :3] *= (0.93 + 0.07 * rows)[:, None, None]
    im = A.from_array(a[..., :3])
    return im


def frame(im, colour=CYAN, m=0.012, tick=0.07, width=0.004):
    w, h = im.size
    my = m * w / h
    A.line(im, [(m, my), (1 - m, my), (1 - m, 1 - my), (m, 1 - my), (m, my)], A.rgba(colour, 150), width)
    ty = tick * w / h
    for sx, sy in ((0, 0), (1, 0), (1, 1), (0, 1)):
        x0, y0 = (m if sx == 0 else 1 - m), (my if sy == 0 else 1 - my)
        A.line(im, [(x0 + (tick if sx == 0 else -tick), y0), (x0, y0), (x0, y0 + (ty if sy == 0 else -ty))], A.rgba(WHITE), width * 2.2)
    return im


def glowed(im, r=2.5, amount=0.8):
    """Everything bright blooms a little: the look of projected light."""
    a = np.asarray(im).astype(float)
    b = np.asarray(A.blur(im, r)).astype(float)
    a[..., :3] = 255 - (255 - a[..., :3]) * (1 - amount * b[..., :3] / 255 * 0.5)
    return A.from_array(a[..., :3])


def main(w=780, h=302):
    """The wide screen: a reactor dial in the middle, readings left, charts right, a header."""
    im = pane(w, h)
    A.line(im, [(0.04, 0.90), (0.30, 0.90)], A.rgba(CYAN), 0.006)
    A.line(im, [(0.32, 0.90), (0.36, 0.90)], A.rgba(PINK), 0.006)
    A.line(im, [(0.70, 0.90), (0.96, 0.90)], A.rgba(ICE), 0.006)
    for i in range(6):
        A.rounded(im, 0.40 + i * 0.034, 0.885, 0.40 + i * 0.034 + 0.024, 0.915, 0.002, A.rgba(CYAN if i < 4 else (20, 70, 170)))
    # the dial
    cx, cy = 0.5, 0.44
    A.disc(im, cx, cy, 0.150, A.rgba((3, 12, 56), 225))
    arc(im, cx, cy, 0.150, 0, 360, (60, 150, 240), 0.004)
    arc(im, cx, cy, 0.132, 140, 400, CYAN, 0.016)
    arc(im, cx, cy, 0.108, -60, 150, ICE, 0.009)
    arc(im, cx, cy, 0.108, 170, 250, VIOLET, 0.010)
    arc(im, cx, cy, 0.084, 0, 360, CYAN, 0.006)
    hexagon(im, cx, cy, 0.060, ICE, width=0.006, turn=30)
    hexagon(im, cx, cy, 0.030, WHITE, turn=30)
    for k in range(24):
        a0 = math.radians(k * 15)
        r0, r1 = 0.158, 0.168 if k % 2 else 0.176
        A.line(im, [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0) * w / h), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0) * w / h)], A.rgba(ICE, 235), 0.003)
    # left: readings and a small plot
    A.window(im, 0.035, 0.46, 0.27, 0.82, fill=(4, 16, 66), alpha=185, r=0.006)
    A.lines(im, 0.05, 0.50, 0.255, 0.79, 6, colours=(CYAN, ICE, CYAN, WHITE), width=0.009, seed=5, indent=False, min_len=0.45)
    A.window(im, 0.035, 0.08, 0.27, 0.40, fill=(4, 16, 66), alpha=185, r=0.006)
    A.plot(im, 0.05, 0.11, 0.255, 0.37, colour=ICE, n=12, seed=9, width=0.008, fill=False)
    # right: bars, and a wave
    A.window(im, 0.73, 0.46, 0.965, 0.82, fill=(4, 16, 66), alpha=185, r=0.006)
    A.bars(im, 0.745, 0.49, 0.95, 0.79, 12, colours=(CYAN, ICE, CYAN, VIOLET), seed=4)
    A.window(im, 0.73, 0.08, 0.965, 0.40, fill=(4, 16, 66), alpha=185, r=0.006)
    A.wave(im, 0.745, 0.11, 0.95, 0.37, colour=CYAN, n=30, seed=3)
    # between: small hexes and tick rows
    for i, (x, y, c) in enumerate(((0.315, 0.66, CYAN), (0.345, 0.56, ICE), (0.315, 0.46, CYAN), (0.685, 0.66, CYAN), (0.655, 0.56, VIOLET), (0.685, 0.46, ICE))):
        hexagon(im, x, y, 0.016, c, width=0.005)
    A.lines(im, 0.30, 0.10, 0.42, 0.28, 3, colours=(ICE, CYAN), width=0.007, seed=2, indent=False)
    A.lines(im, 0.58, 0.10, 0.70, 0.28, 3, colours=(ICE, CYAN), width=0.007, seed=8, indent=False)
    return glowed(frame(im))


def strip(w=500, h=88):
    """The band above: a spectrum, a row of status tiles."""
    im = pane(w, h, (0.5, 0.5, 0.4))
    A.wave(im, 0.03, 0.14, 0.60, 0.86, colour=CYAN, n=58, seed=6)
    A.tiles(im, 0.64, 0.18, 0.86, 0.82, 5, 2, (CYAN, ICE, BLUE, CYAN, VIOLET), seed=3, lit=0.75, r=0.12)
    arc(im, 0.925, 0.5, 0.036, 0, 360, (70, 120, 220), 0.004)
    arc(im, 0.925, 0.5, 0.036, -90, 150, ICE, 0.012)
    return glowed(frame(im, m=0.008, tick=0.03, width=0.003), 2.0)


def radar(w=250, h=382):
    """The left pane, upright: a scanner with a sweep, then readings."""
    im = pane(w, h, (0.5, 0.66, 0.5))
    cx, cy = 0.5, 0.66
    A.disc(im, cx, cy, 0.36, A.rgba((3, 12, 56), 225))
    for r in (0.36, 0.25, 0.14):
        arc(im, cx, cy, r, 0, 360, CYAN, 0.009)
    A.line(im, [(cx - 0.36, cy), (cx + 0.36, cy)], A.rgba((80, 150, 240), 160), 0.004)
    A.line(im, [(cx, cy - 0.36 * w / h), (cx, cy + 0.36 * w / h)], A.rgba((80, 150, 240), 160), 0.004)
    ImageDraw.Draw(im).pieslice(((cx - 0.36) * im.size[0], (1 - cy) * im.size[1] - 0.36 * im.size[0], (cx + 0.36) * im.size[0], (1 - cy) * im.size[1] + 0.36 * im.size[0]), -70, -25, fill=A.rgba(CYAN, 120))
    A.line(im, [(cx, cy), (cx + 0.36 * math.cos(math.radians(25)), cy + 0.36 * math.sin(math.radians(25)) * w / h)], A.rgba(ICE), 0.010)
    for x, y, c in ((0.62, 0.74, WHITE), (0.36, 0.60, WHITE), (0.58, 0.56, CYAN), (0.30, 0.72, VIOLET)):
        A.disc(im, x, y, 0.022, A.rgba(c))
    A.window(im, 0.08, 0.06, 0.92, 0.36, fill=(4, 16, 66), alpha=185, r=0.02)
    A.lines(im, 0.13, 0.09, 0.87, 0.33, 5, colours=(CYAN, ICE, CYAN, WHITE), width=0.024, seed=4, indent=False, min_len=0.5)
    A.line(im, [(0.08, 0.93), (0.60, 0.93)], A.rgba(CYAN), 0.016)
    A.line(im, [(0.66, 0.93), (0.78, 0.93)], A.rgba(ICE), 0.016)
    return glowed(frame(im, m=0.03, tick=0.14, width=0.010), 2.0)


def feed(w=250, h=382):
    """The right pane, upright: a sound's wave, bars, lines of code."""
    im = pane(w, h, (0.5, 0.7, 0.5))
    A.line(im, [(0.08, 0.93), (0.50, 0.93)], A.rgba(CYAN), 0.016)
    A.line(im, [(0.56, 0.93), (0.70, 0.93)], A.rgba(VIOLET), 0.016)
    A.window(im, 0.08, 0.62, 0.92, 0.88, fill=(4, 16, 66), alpha=185, r=0.02)
    A.wave(im, 0.12, 0.65, 0.88, 0.85, colour=CYAN, n=26, seed=11)
    A.window(im, 0.08, 0.36, 0.92, 0.58, fill=(4, 16, 66), alpha=185, r=0.02)
    A.bars(im, 0.12, 0.385, 0.88, 0.56, 9, colours=(CYAN, ICE), seed=7)
    A.lines(im, 0.10, 0.06, 0.90, 0.32, 6, colours=(ICE, CYAN, WHITE, CYAN), width=0.024, seed=12, min_len=0.4)
    return glowed(frame(im, m=0.03, tick=0.14, width=0.010), 2.0)


def console(w=220, h=152):
    """The touch console's face: lit tiles, two dials."""
    im = A.ui(w, h, (6, 16, 56), (2, 5, 22))
    A.tiles(im, 0.05, 0.08, 0.62, 0.92, 4, 3, (CYAN, ICE, BLUE, CYAN, VIOLET), seed=5, lit=0.8, r=0.16, gap=0.22)
    for cy, c in ((0.70, CYAN), (0.30, ICE)):
        A.disc(im, 0.81, cy, 0.105, A.rgba((4, 12, 44)))
        arc(im, 0.81, cy, 0.105, 150, 330, c, 0.022)
        A.disc(im, 0.81, cy, 0.040, A.rgba(ICE))
    return glowed(im, 2.0, 0.7)


def gauge(w=128, h=128):
    """An instrument let into a wing: a round dial, its arc of light and a needle."""
    im = A.ui(w, h, (5, 14, 50), (2, 5, 22))
    A.disc(im, 0.5, 0.5, 0.47, A.rgba((2, 6, 26)))
    arc(im, 0.5, 0.5, 0.40, 0, 360, (16, 60, 130), 0.03)
    arc(im, 0.5, 0.5, 0.40, 150, 330, CYAN, 0.07)
    arc(im, 0.5, 0.5, 0.40, 340, 380, VIOLET, 0.07)
    A.line(im, [(0.5, 0.5), (0.5 + 0.30 * math.cos(math.radians(40)), 0.5 + 0.30 * math.sin(math.radians(40)))], A.rgba(WHITE), 0.05)
    A.disc(im, 0.5, 0.5, 0.09, A.rgba(ICE))
    return glowed(im, 2.0, 0.7)


def mat(w=560, h=184):
    """The hard pad under keyboard and mouse: a fine hex weave, darker than the plate, a faint line of light near its rim."""
    im = A.hexmesh(w, h, cell=0.030, web=(20, 50, 104), hole=(4, 9, 28), wall=0.16)
    m, my = 0.012, 0.012 * w / h
    A.line(im, [(m, my), (1 - m, my), (1 - m, 1 - my), (m, 1 - my), (m, my)], A.rgba(CYAN, 190), 0.004)
    x, y = A.grid(im)
    a = np.asarray(im).astype(float)
    a[..., :3] *= (0.80 + 0.35 * np.exp(-(((x - 0.36) / 0.30) ** 2)))[..., None]            # lighter where the keyboard's light falls
    return A.from_array(a[..., :3])


if __name__ == "__main__":
    A.atlas(T, {"X0": ((0, 165, 235), (130, 246, 255)),         # GLOW   cyan light (NeonA)
                "X1": ((170, 236, 255), (250, 253, 255)),       # HOT    the near-white cores of the light (NeonB)
                "X2": ((4, 7, 18), (22, 32, 66)),               # HULL   deep navy, nearly black
                "X3": ((9, 15, 34), (38, 54, 98)),              # PLATE  navy a step lighter, for inlaid panels and fittings
                "X4": ((2, 6, 34), (5, 22, 86)),                # HOLO   a pane's own colour
                "X5": ((4, 8, 24), (16, 32, 72)),               # MAT    the pad
                "X6": ((6, 10, 24), (24, 36, 70)),              # KEY    the keys' sides
                "X7": ((104, 40, 236), (190, 140, 255))})       # VIO    the rare violet mark
    A.save(T, "holo-main", main())
    A.save(T, "holo-strip", strip())
    A.save(T, "holo-radar", radar())
    A.save(T, "holo-feed", feed())
    A.save(T, "console", console())
    A.save(T, "gauge", gauge())
    A.save(T, "mat", mat())
    A.save(T, "keys", A.keys(600, 200, layout="75", cap=((8, 14, 34), (20, 32, 70)), gap=(2, 5, 14), legend=(170, 248, 255), accent=(120, 80, 235),
                             accents=[(0, 0), (3, 12), (5, 6), (5, 7)], glow=[(40, 225, 255), (70, 190, 255), (90, 160, 255)],
                             lit_legends=True, key_gap=0.16, row_gap=0.14))
    A.save(T, "kbglow", A.sweep(256, 96, [(70, 235, 255), (90, 200, 255), (110, 170, 255)]))
    A.save(T, "vent", A.hexmesh(260, 150, cell=0.07, web=(18, 28, 60), hole=(2, 4, 12), lights=[(0.30, 0.5, 0.30, CYAN, 0.95), (0.72, 0.5, 0.26, ICE, 0.8)]))
