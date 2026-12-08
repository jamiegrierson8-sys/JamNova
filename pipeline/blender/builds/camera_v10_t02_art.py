# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 2, the compact camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t02_art.py
"""
import math

import numpy as np
from PIL import Image

import camera_v10_artlib as A

T = 2
WHITE = (244, 247, 255)


def lens():
    """Blue glass: deep navy in the middle, a bright crescent of sky, two glints."""
    im = A.lens(512, deep=(4, 10, 40), body=(24, 72, 186), bloom=(96, 160, 255), rim=(6, 14, 48), flare=(160, 226, 255),
                rings=(0.78, 0.54), pupil=0.22)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    inside = 1 - A.smooth(0.74, 0.86, np.hypot(x, y))                               # the big soft crescent of sky, upper left
    away = A.smooth(0.62, 0.88, np.hypot(x - 0.26, y + 0.26))
    sky = A.from_array(np.full((*x.shape, 3), 1.0) * np.array((196, 226, 255)), inside * away * 165)
    im.alpha_composite(sky)
    glint = (1 - A.smooth(0.065, 0.09, np.hypot(x + 0.268, y - 0.297))) * 255          # and the glint, back on top of it
    im.alpha_composite(A.from_array(np.full((*x.shape, 3), 255.0), glint))
    return im


def flash(w=224, h=112):
    """The little flash, lit: a warm window with a hot heart and fine ribs."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((240, 150, 50), (255, 224, 140), A.smooth(0.0, 1.0, y))
    tri = np.abs(((y * 2.0) % 1.0) - 0.5) * 2.0
    inner = 1 - A.smooth(0.33, 0.37, np.abs(x - 0.5) + 0.05 * tri)
    c = c + (np.array((255, 232, 150)) - c) * (0.7 * inner)[..., None]
    core = np.exp(-(((x - 0.5) / 0.26) ** 2 + ((y - 0.52) / 0.34) ** 2))
    c = c + (np.array((255, 248, 204)) - c) * (0.9 * core)[..., None]
    c *= (0.975 + 0.025 * np.cos(x * 5 * 2 * math.pi))[..., None]
    rim = A.smooth(0.0, 0.14, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    c *= (0.84 + 0.16 * rim)[..., None]
    streak = np.exp(-(((x - y * 0.3) - 0.14) / 0.05) ** 2)
    c = c + (255 - c) * (0.35 * streak)[..., None]
    return A.from_array(c)


def screen(w=472, h=320):
    """The display: the picture it is about to take (mountains under a sun), with the little a
    compact shows over it: focus brackets, a battery, how many pictures are left."""
    im = A.landscape(w, h, sky=((70, 160, 250), (190, 232, 255)), sun=(255, 208, 64), far=(86, 128, 204), near=(40, 76, 156), ground=(30, 104, 150))
    ui = A.new(w, h)
    ink = (*WHITE, 235)
    for sx in (-1, 1):                                                              # focus brackets round the middle
        for sy in (-1, 1):
            cx, cy = 0.5 + sx * 0.13, 0.50 + sy * 0.17
            A.line(ui, [(cx, cy - sy * 0.07), (cx, cy), (cx - sx * 0.05, cy)], ink, 0.011)
    A.rounded(ui, 0.045, 0.855, 0.135, 0.935, 0.012, ink)                            # a battery, three parts full
    A.rounded(ui, 0.053, 0.868, 0.127, 0.922, 0.006, (0, 0, 0, 0))
    A.rounded(ui, 0.135, 0.875, 0.146, 0.915, 0.003, ink)
    for k in range(3):
        A.rounded(ui, 0.060 + k * 0.022, 0.876, 0.078 + k * 0.022, 0.914, 0.003, (150, 255, 170, 240))
    A.text(ui, (w * 0.90, h * 0.105), "128", 26, ink)
    A.disc(ui, 0.075, 0.105, 0.016, (255, 86, 86, 240))                             # the mode light
    A.text(ui, (w * 0.185, h * 0.895), "AUTO", 20, ink)
    shade = A.new(w, h)
    A.over(shade, A.blur(ui, 2))
    a = np.asarray(shade).astype(float)
    a[..., :3] = 20                                                                 # a soft dark edge so the marks read over the sky
    a[..., 3] *= 0.6
    A.over(im, Image.fromarray(a.astype(np.uint8), "RGBA"))
    A.over(im, ui)
    x, y = A.grid(im)
    c = np.asarray(im).astype(float)
    rim = A.smooth(0.0, 0.10, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    c[..., :3] *= (0.80 + 0.20 * rim)[..., None]                                    # darker at the frame, like a lit panel
    return A.screen_gloss(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGBA"), 0.16)


if __name__ == "__main__":
    A.atlas(T, {(7, 3): ((10, 52, 180), (40, 128, 246)),       # BLUE   the shell
                (4, 3): ((78, 82, 134), (232, 234, 250)),     # SILVER the lens barrel, the buttons: a cool silver
                (6, 3): ((6, 14, 58), (26, 52, 136)),          # DEEP   the display's frame, the lens's throat
                (5, 2): ((8, 22, 84), (64, 126, 238)),         # GLASS  blue glass
                (1, 2): ((244, 176, 84), (255, 244, 206))})    # FLASH  the lit window
    A.save(T, "lens", lens())
    A.save(T, "flash", flash())
    A.save(T, "screen", screen())
    A.save(T, "mark", A.mountain_mark(256, WHITE))
