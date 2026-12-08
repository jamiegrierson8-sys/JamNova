# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 3, the bridge camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t03_art.py
"""
import numpy as np
from PIL import Image

import camera_v10_artlib as A

T = 3


def lens():
    """Purple glass, as the concept paints it: a dark heart, violet depth, one broad lilac reflection
    on the lit side with a hard inner edge, a pool of blue opposite, two glints."""
    im = A.lens(512, deep=(10, 6, 36), body=(66, 36, 164), bloom=(120, 70, 220), rim=(12, 10, 30), flare=(70, 110, 255),
                rings=(), pupil=0.22)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r, ang = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    a = np.asarray(im).astype(float)
    pool = np.exp(-(((x - 0.30) / 0.42) ** 2 + ((y + 0.34) / 0.36) ** 2)) * (1 - A.smooth(0.70, 0.90, r))       # blue, low on the far side
    a[..., :3] += (np.array((40, 80, 235)) - a[..., :3]) * (0.60 * pool)[..., None]
    wedge = A.smooth(96, 104, ang) * (1 - A.smooth(168, 184, ang)) * A.smooth(0.24, 0.30, r) * (1 - A.smooth(0.78, 0.86, r))
    a[..., :3] += (np.array((214, 150, 255)) - a[..., :3]) * (0.62 * wedge * (0.55 + 0.45 * A.smooth(0.3, 0.8, r)))[..., None]
    ring = np.exp(-((r - 0.90) / 0.035) ** 2) * (0.25 + 0.5 * A.smooth(-0.5, 0.9, (-x + y) / 1.414))             # the glass's own edge catches light
    a[..., :3] += (np.array((150, 130, 255)) - a[..., :3]) * ring[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def zigzag(size=256):
    """Our mark, bold enough to read small: one stroke like a pulse."""
    im = A.new(size, size)
    return A.line(im, [(0.10, 0.28), (0.40, 0.66), (0.57, 0.40), (0.90, 0.78)], (255, 255, 255, 255), 0.135)


def screen(w=400, h=204):
    """The display: a cold mountain morning (blue ranges, snow, a pale sun), framing corners, a battery."""
    im = A.landscape(w, h, sky=((70, 160, 250), (176, 224, 255)), sun=(255, 255, 250), far=(64, 118, 206), near=(34, 72, 160),
                     ground=(24, 96, 156), snow=(255, 255, 255))
    ui = A.new(w, h)
    white = (255, 255, 255, 235)
    for sx in (-1, 1):                                                   # framing corners
        for sy in (-1, 1):
            cx, cy = 0.5 + sx * 0.17, 0.5 + sy * 0.20
            A.line(ui, [(cx, cy), (cx - sx * 0.05, cy)], white, 0.009)
            A.line(ui, [(cx, cy), (cx, cy - sy * 0.09)], white, 0.009)
    A.rounded(ui, 0.045, 0.80, 0.135, 0.91, 0.012, white)                # a battery, top left
    A.rounded(ui, 0.135, 0.83, 0.148, 0.88, 0.004, white)
    A.rounded(ui, 0.056, 0.822, 0.106, 0.888, 0.006, (40, 90, 170, 255))
    A.disc(ui, 0.93, 0.86, 0.022, (255, 80, 70, 255))                    # a record dot, top right
    A.over(im, ui)
    return A.screen_gloss(im, 0.20)


def flash(w=256, h=112):
    """The flash's window: dark smoked glass over a ribbed reflector, a pale streak across it."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((20, 20, 30), (58, 60, 84), A.smooth(0.0, 1.0, y))
    c *= (0.92 + 0.08 * np.cos(x * 18 * 2 * np.pi))[..., None]
    streak = np.exp(-(((x - y * 0.5) - 0.22) / 0.07) ** 2) * 0.55 + np.exp(-(((x - y * 0.5) - 0.36) / 0.025) ** 2) * 0.35
    c = c + (np.array((200, 206, 240)) - c) * streak[..., None]
    return A.from_array(c)


def finder(w=128, h=80):
    """The viewfinder's glass: dark, a violet coat, one glint."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((10, 10, 22), (60, 48, 120), A.smooth(0.0, 1.0, y * 0.7 + x * 0.3))
    streak = np.exp(-(((x - y * 0.5) - 0.18) / 0.06) ** 2) * 0.6
    c = c + (np.array((220, 220, 255)) - c) * streak[..., None]
    return A.from_array(c)


def dial_top(size=192):
    """The mode dial's top: a brushed dark disc, marks round it, one red."""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r, a = np.hypot(x, y), np.arctan2(y, x)
    c = A.lerp((46, 48, 64), (96, 100, 128), A.smooth(-1.0, 1.0, np.cos(2 * a + 0.9)))        # two soft fans of light, as turned metal has
    c = A.lerp(c, (26, 26, 36), A.smooth(0.80, 0.88, r))
    alpha = (1 - A.smooth(0.97, 1.0, r)) * 255
    im = A.from_array(c, alpha)
    for k in range(10):
        t = np.pi / 2 + k * 2 * np.pi / 10
        p0 = (0.5 + 0.27 * np.cos(t), 0.5 + 0.27 * np.sin(t))
        p1 = (0.5 + 0.36 * np.cos(t), 0.5 + 0.36 * np.sin(t))
        A.line(im, [p0, p1], (240, 60, 54, 255) if k == 0 else (214, 218, 234, 255), 0.030)
    return im


def button(size=192):
    """The shutter button from above: black gloss, a crescent of sky on the lit side, one glint."""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    side = (-x * 0.75 + y * 0.66)                                         # towards the light (the grip side, the back)
    c = A.lerp((34, 36, 52), (10, 10, 18), A.smooth(0.0, 1.0, r))
    cres = np.exp(-((r - 0.62) / 0.13) ** 2) * A.smooth(0.25, 0.95, side)
    c = c + (np.array((190, 196, 240)) - c) * (0.85 * cres)[..., None]
    back = np.exp(-((r - 0.80) / 0.07) ** 2) * A.smooth(0.5, 1.0, -side)
    c = c + (np.array((110, 96, 200)) - c) * (0.5 * back)[..., None]
    glint = 1 - A.smooth(0.07, 0.11, np.hypot(x + 0.26, y - 0.24))
    c = c + (255 - c) * glint[..., None]
    return A.from_array(c, (1 - A.smooth(0.97, 1.0, r)) * 255)


def seam(w=32, h=256):
    """A moulding line: a dark stroke with a lighter lip beside it."""
    im = A.new(w, h)
    x, y = A.grid(im)
    dark = np.exp(-((x - 0.42) / 0.16) ** 2)
    light = np.exp(-((x - 0.80) / 0.12) ** 2) * 0.5
    c = np.zeros((*x.shape, 3)) + np.array((8, 8, 14))
    c = c + (np.array((120, 124, 160)) - c) * (light / np.maximum(dark + light, 1e-6))[..., None]
    return A.from_array(c, np.clip(dark * 230 + light * 150, 0, 255))


if __name__ == "__main__":
    A.atlas(T, {(6, 3): ((20, 20, 30), (64, 66, 90)),          # GRAPHITE the body: a blue-black
                (5, 3): ((14, 14, 22), (50, 52, 72)),          # RUBBER   the zoom ring, the dial's edge, the eyecup
                (5, 1): ((8, 8, 14), (38, 40, 56)),            # BLACK    the display's bezel, the lens's throat
                (6, 1): ((160, 12, 30), (234, 38, 44)),        # RED      shoulders, the flash housing, the foot
                (4, 3): ((150, 154, 178), (252, 253, 255)),    # ALU      the lens's bright ring
                (7, 2): ((44, 46, 64), (128, 134, 164))})      # STEEL    the hot shoe, button collars
    A.save(T, "lens", lens())
    A.save(T, "screen", screen())
    A.save(T, "flash", flash())
    A.save(T, "finder", finder())
    A.save(T, "dial", dial_top())
    A.save(T, "seam", seam())
    A.save(T, "button", button())
    A.save(T, "zigzag", zigzag())
