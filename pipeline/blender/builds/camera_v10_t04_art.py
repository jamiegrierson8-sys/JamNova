# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 4, the reflex camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t04_art.py
"""
import math

import numpy as np
from PIL import Image

import camera_v10_artlib as A

T = 4


def lens():
    """The largest glass of the first four: deeper violet, a broad lilac reflection with a hard
    inner edge, a pool of blue opposite, a second faint element ring, two glints."""
    im = A.lens(640, deep=(8, 5, 32), body=(60, 32, 160), bloom=(118, 70, 224), rim=(10, 9, 28), flare=(70, 110, 255),
                rings=(0.58,), pupil=0.20)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r, ang = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    a = np.asarray(im).astype(float)
    pool = np.exp(-(((x - 0.30) / 0.44) ** 2 + ((y + 0.36) / 0.36) ** 2)) * (1 - A.smooth(0.70, 0.90, r))       # blue, low on the far side
    a[..., :3] += (np.array((36, 84, 240)) - a[..., :3]) * (0.62 * pool)[..., None]
    wedge = A.smooth(94, 102, ang) * (1 - A.smooth(170, 186, ang)) * A.smooth(0.22, 0.28, r) * (1 - A.smooth(0.80, 0.87, r))
    a[..., :3] += (np.array((220, 158, 255)) - a[..., :3]) * (0.64 * wedge * (0.55 + 0.45 * A.smooth(0.3, 0.8, r)))[..., None]
    ghost = np.exp(-((np.hypot(x - 0.26, y + 0.22) - 0.13) / 0.022) ** 2)                                        # a small ring of flare
    a[..., :3] += (np.array((150, 200, 255)) - a[..., :3]) * (0.40 * ghost)[..., None]
    ring = np.exp(-((r - 0.91) / 0.03) ** 2) * (0.25 + 0.55 * A.smooth(-0.5, 0.9, (-x + y) / 1.414))             # the glass's own edge catches light
    a[..., :3] += (np.array((156, 136, 255)) - a[..., :3]) * ring[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def screen(w=416, h=196):
    """The display: a green valley under a yellow sun, a framing box, an information strip."""
    im = A.landscape(w, h, sky=((84, 172, 255), (196, 232, 255)), sun=(255, 206, 64), far=(86, 120, 200), near=(44, 86, 150),
                     ground=(74, 178, 96), snow=(255, 255, 255))
    A.poly(im, [(0.45, 0.0), (0.62, 0.13), (0.80, 0.07), (1.0, 0.20), (1.0, 0.0)], (46, 140, 84, 255))             # a nearer hill
    ui = A.new(w, h)
    white, dim = (255, 255, 255, 240), (10, 14, 24, 150)
    A.rounded(ui, 0.0, 0.0, 1.0, 0.17, 0.0, dim)                                                                 # the strip
    for k, hgt in enumerate((0.04, 0.07, 0.10, 0.06, 0.09, 0.05)):                                               # an exposure scale
        A.rounded(ui, 0.36 + k * 0.05, 0.045, 0.385 + k * 0.05, 0.045 + hgt, 0.003, white)
    A.text(ui, (w * 0.12, h * 0.915), "F2.8", 20, white)
    A.text(ui, (w * 0.86, h * 0.915), "1/250", 20, white)
    for sx in (-1, 1):                                                                                           # the framing box
        for sy in (-1, 1):
            cx, cy = 0.5 + sx * 0.12, 0.56 + sy * 0.17
            A.line(ui, [(cx, cy), (cx - sx * 0.04, cy)], white, 0.008)
            A.line(ui, [(cx, cy), (cx, cy - sy * 0.08)], white, 0.008)
    A.rounded(ui, 0.875, 0.83, 0.955, 0.93, 0.010, white)                                                        # a battery, top right
    A.rounded(ui, 0.886, 0.85, 0.930, 0.91, 0.005, (60, 190, 90, 255))
    A.over(im, ui)
    return A.screen_gloss(im, 0.20)


def finder(w=128, h=72):
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((8, 8, 20), (58, 46, 120), A.smooth(0.0, 1.0, y * 0.7 + x * 0.3))
    streak = np.exp(-(((x - y * 0.5) - 0.18) / 0.06) ** 2) * 0.6
    c = c + (np.array((220, 220, 255)) - c) * streak[..., None]
    return A.from_array(c)


def dial_top(size=224, marks=12, red=0):
    """A dial's top: turned metal (two soft fans of light), marks round it, one red."""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    c = A.lerp((40, 42, 58), (104, 108, 138), A.smooth(-1.0, 1.0, np.cos(2 * a + 0.9)))
    c = A.lerp(c, (22, 22, 32), A.smooth(0.82, 0.90, r))
    c = A.lerp(c, (30, 30, 42), 1 - A.smooth(0.16, 0.20, r))                                                     # a boss in the middle
    im = A.from_array(c, (1 - A.smooth(0.97, 1.0, r)) * 255)
    for k in range(marks):
        t = math.pi / 2 + k * 2 * math.pi / marks
        p0 = (0.5 + 0.28 * math.cos(t), 0.5 + 0.28 * math.sin(t))
        p1 = (0.5 + 0.37 * math.cos(t), 0.5 + 0.37 * math.sin(t))
        A.line(im, [p0, p1], (240, 56, 50, 255) if k == red else (220, 224, 240, 255), 0.026)
    return im


def seam(w=32, h=256):
    """A moulding line: a dark stroke with a lighter lip beside it."""
    im = A.new(w, h)
    x, y = A.grid(im)
    dark = np.exp(-((x - 0.42) / 0.16) ** 2)
    light = np.exp(-((x - 0.80) / 0.12) ** 2) * 0.5
    c = np.zeros((*x.shape, 3)) + np.array((6, 6, 12))
    c = c + (np.array((130, 134, 170)) - c) * (light / np.maximum(dark + light, 1e-6))[..., None]
    return A.from_array(c, np.clip(dark * 230 + light * 150, 0, 255))


def engraving(size=512):
    """Round the lens's throat: fine white marks, as engraved figures read from a distance."""
    im = A.new(size, size)
    rng = np.random.default_rng(7)
    t = 158.0
    while t > 22.0:                                                          # an arc over the top, in words of uneven length
        length = rng.uniform(4.0, 13.0)
        pts = [(0.5 + 0.455 * math.cos(math.radians(t - length * k / 6)), 0.5 + 0.455 * math.sin(math.radians(t - length * k / 6))) for k in range(7)]
        A.line(im, pts, (226, 230, 246, 200), 0.012)
        t -= length + rng.uniform(4.0, 7.0)
    A.disc(im, 0.5, 0.045, 0.014, (226, 230, 246, 230))                       # the index dot, at the foot
    return im


def ridges(w=128, h=232, n=9):
    """The grip's pad: ridges across it, each a dark groove with a lit lip below."""
    im = A.new(w, h)
    x, y = A.grid(im)
    t = (y * n) % 1.0
    dark = np.exp(-((t - 0.50) / 0.14) ** 2)
    light = np.exp(-((t - 0.20) / 0.10) ** 2) * 0.55
    c = np.zeros((*x.shape, 3)) + np.array((4, 4, 10))
    c = c + (np.array((120, 126, 168)) - c) * (light / np.maximum(dark + light, 1e-6))[..., None]
    edge = A.smooth(0.0, 0.10, x) * (1 - A.smooth(0.90, 1.0, x)) * A.smooth(0.0, 0.04, y) * (1 - A.smooth(0.96, 1.0, y))
    return A.from_array(c, np.clip(dark * 215 + light * 150, 0, 255) * edge)


def pad(size=256):
    """The thumb pad on the back: four arrows round a middle key."""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = A.lerp((30, 32, 46), (74, 78, 104), A.smooth(-0.9, 0.9, (-x + y) / 1.414))
    c = A.lerp(c, (16, 16, 24), A.smooth(0.84, 0.92, r))
    im = A.from_array(c, (1 - A.smooth(0.97, 1.0, r)) * 255)
    for k in range(4):
        a = math.radians(90 * k)
        ca, sa = math.cos(a), math.sin(a)
        tri = [(0.5 + 0.36 * ca, 0.5 + 0.36 * sa), (0.5 + 0.27 * ca - 0.06 * sa, 0.5 + 0.27 * sa + 0.06 * ca), (0.5 + 0.27 * ca + 0.06 * sa, 0.5 + 0.27 * sa - 0.06 * ca)]
        A.poly(im, tri, (226, 230, 246, 255))
    A.disc(im, 0.5, 0.5, 0.16, (14, 14, 22, 255))
    A.disc(im, 0.5, 0.5, 0.125, (60, 64, 88, 255))
    return im


if __name__ == "__main__":
    A.atlas(T, {(6, 3): ((15, 15, 22), (58, 60, 86)),          # GRAPHITE the body: a blue-black, a shade lighter than its rubber
                (5, 3): ((13, 13, 20), (54, 56, 78)),          # RUBBER   the grip, the lens's rings, the eyecup
                (5, 1): ((6, 6, 12), (36, 38, 54)),            # BLACK    the display's bezel, the lens's throat
                (6, 1): ((170, 12, 30), (238, 40, 44)),        # RED      the one line round the grip
                (4, 3): ((150, 154, 178), (252, 253, 255)),    # ALU      the lens's bright ring, the shutter's collar
                (7, 2): ((56, 60, 82), (164, 170, 198))})      # STEEL    the hot shoe, strap lugs
    A.save(T, "lens", lens())
    A.save(T, "screen", screen())
    A.save(T, "finder", finder())
    A.save(T, "dial", dial_top())
    A.save(T, "dial-small", dial_top(160, 8, red=-1))
    A.save(T, "seam", seam())
    A.save(T, "engraving", engraving())
    A.save(T, "pad", pad())
    A.save(T, "ridges", ridges())
    A.save(T, "mark", A.mountain_mark(320, (255, 255, 255)))
