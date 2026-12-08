# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 6, the instant camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t06_art.py
"""
import numpy as np
from PIL import Image

import camera_v10_artlib as A

T = 6
STRIPE = [(244, 74, 138), (126, 88, 236), (58, 142, 244), (40, 206, 182)]      # our stripe: pink, violet, blue, teal
INK = (60, 54, 48)


def circle(im, r=0.985):
    x, y = A.grid(im)
    a = np.asarray(im).copy()
    a[..., 3] = (a[..., 3] * (1 - A.smooth(r - 0.03, r, np.hypot(x * 2 - 1, y * 2 - 1)))).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def stripe(upright):
    """The stripe's four bands, across the picture (upright) or up it. The first colour lies at
    low x, or low y, so the two pictures meet over an edge."""
    w, h = (128, 32) if upright else (32, 128)
    im = A.new(w, h)
    x, y = A.grid(im)
    t = x if upright else y
    k = np.minimum((t * len(STRIPE)).astype(int), len(STRIPE) - 1)
    return A.from_array(np.array(STRIPE, dtype=float)[k])


def lens():
    """The family's purple glass, a little warmer in its bloom."""
    return A.lens(512, rings=(0.78, 0.56), pupil=0.24, bloom=(170, 110, 255), flare=(110, 230, 255))


def flash():
    """The flash, lit: a ribbed reflector, the tube glowing across its middle."""
    w, h = 288, 152
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((246, 206, 120), (255, 246, 214), A.smooth(0.0, 1.0, y))
    c = c * (0.93 + 0.07 * np.cos(x * 11 * 2 * np.pi))[..., None]
    ends = 1 - A.smooth(0.34, 0.47, np.abs(x - 0.5))
    bloom = np.exp(-((y - 0.5) / 0.30) ** 2) * (0.55 + 0.45 * ends)
    c = c + (np.array((255, 244, 200)) - c) * (0.70 * bloom)[..., None]
    tube = np.exp(-((y - 0.5) / 0.11) ** 2) * ends
    c = c + (255 - c) * tube[..., None]
    edge = A.smooth(0.0, 0.10, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    c = c * (0.86 + 0.14 * edge)[..., None]
    return A.from_array(c)


def finder():
    """The finder's window: dark glass, sky caught across its top corner."""
    w, h = 160, 112
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((10, 14, 30), (46, 60, 120), A.smooth(0.0, 1.0, y))
    streak = np.exp(-(((x - y * 0.5) - 0.30) / 0.12) ** 2)
    c = c + (np.array((190, 215, 255)) - c) * (0.55 * streak)[..., None]
    return A.from_array(c)


def photo(w, h):
    """The picture on the print: an evening over the mountains."""
    return A.landscape(w, h, sky=((255, 120, 110), (255, 214, 130)), sun=(255, 246, 200), far=(170, 90, 150), near=(92, 58, 130),
                       ground=(60, 44, 96), snow=(255, 236, 226))


def print_():
    """The print coming out of the slot, seen from above: its wide lower border leads. Picture y
    runs from the outer end (0) to the end still inside the camera (1)."""
    w, h = 468, 288
    im = A.new(w, h)
    x, y = A.grid(im)
    paper = A.lerp((232, 228, 220), (255, 253, 248), A.smooth(0.0, 0.8, y))
    im = A.from_array(paper)
    pw, ph = int(w * 0.86), int(h * 0.74)
    ph_im = photo(pw, ph)                                          # its top towards the camera: upright seen from in front
    im.alpha_composite(ph_im, (int(w * 0.07) * A.SS, 0))
    x, y = A.grid(im)
    a = np.asarray(im).astype(float)
    inside = (np.abs(x - 0.5) < 0.43) & (y > 0.26)
    edge = np.minimum(0.43 - np.abs(x - 0.5), (y - 0.26) * (h / w))
    a[..., :3] *= np.where(inside, 0.80 + 0.20 * A.smooth(0.0, 0.02, edge), 1.0)[..., None]     # the picture sits a hair below its border
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return A.screen_gloss(im, 0.14)


def name():
    """The strip over the slot: our mark and plain lettering."""
    w, h = 736, 80
    im = A.new(w, h)
    A.text(im, (w * 0.5, h * 0.52), "I N S T A N T   C A M E R A", 34, (216, 210, 196, 255))
    mark = A.mountain_mark(256, (216, 210, 196)).resize((int(h * A.SS * 0.9),) * 2, Image.LANCZOS)
    im.alpha_composite(mark, (int(w * A.SS * 0.045), int(h * A.SS * 0.05)))
    for k, col in enumerate(STRIPE):
        A.rounded(im, 0.885 + 0.022 * k, 0.025, 0.903 + 0.022 * k, 0.085, 0.004, (*col, 255))
    return im


def button():
    """The shutter button's face: red, lit from the upper left."""
    im = A.new(160, 160)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = A.lerp((255, 96, 76), (188, 18, 26), A.smooth(-0.9, 0.9, (x - y) / 1.414))
    c = A.lerp(c, np.array((140, 8, 18)), A.smooth(0.78, 1.0, r))
    glint = np.exp(-(((x + 0.34) / 0.30) ** 2 + ((y - 0.40) / 0.16) ** 2))
    c = c + (255 - c) * (0.75 * glint)[..., None]
    return circle(A.from_array(c))


def knob():
    """The lighten-darken knob's face: a white wedge half and a tick."""
    im = A.new(128, 128)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = A.lerp((64, 64, 72), (22, 22, 26), A.smooth(-0.9, 0.9, (x - y) / 1.414))
    half = (x > 0) & (r < 0.62)
    c = np.where(half[..., None], np.array((236, 232, 222.0)), c)
    c = np.where(((np.abs(x) < 0.07) & (y > 0.62) & (r < 0.95))[..., None], np.array((255, 96, 76.0)), c)
    return circle(A.from_array(c))


def counter():
    """On the back: a round window with the count of prints left, lettering under it."""
    w, h = 300, 240
    im = A.new(w, h)
    A.disc(im, 0.30, 0.52, 0.215, (150, 132, 104, 255))
    A.disc(im, 0.30, 0.52, 0.185, (20, 20, 26, 255))
    A.text(im, (w * 0.30, h - 0.52 * w), "08", 60, (255, 196, 70, 255))
    glint = A.new(w, h)
    A.line(glint, [(0.19, 0.60), (0.28, 0.685)], (255, 255, 255, 120), 0.026)
    A.over(im, glint)
    A.text(im, (w * 0.775, h - 0.60 * w), "PRINTS", 27, (*INK, 215))
    A.text(im, (w * 0.775, h - 0.47 * w), "LEFT", 27, (*INK, 215))
    for k, col in enumerate(STRIPE):
        A.rounded(im, 0.60 + 0.092 * k, 0.335, 0.675 + 0.092 * k, 0.375, 0.008, (*col, 255))
    A.line(im, [(0.08, 0.20), (0.94, 0.20)], (*INK, 150), 0.008)
    return im


def mark():
    """Our mark, pressed into the cream."""
    im = A.new(256, 256)
    light = A.mountain_mark(256, (255, 255, 255))
    dark = A.mountain_mark(256, (150, 134, 106))
    im.alpha_composite(light, (0, 5 * A.SS))
    im.alpha_composite(dark, (0, 0))
    return im


if __name__ == "__main__":
    A.atlas(T, {(6, 2): ((186, 166, 132), (252, 244, 224)),    # CREAM    the shell
                (6, 3): ((28, 29, 36), (88, 90, 104)),         # CHARCOAL the base, the finder's tunnel
                (5, 1): ((10, 10, 14), (62, 62, 72)),          # BLACK    the lens ring, the knob
                (5, 3): ((14, 14, 18), (70, 70, 80)),          # RUBBER   the eyepiece
                (6, 1): ((170, 14, 22), (255, 86, 70)),        # RED      the shutter button
                (1, 2): ((200, 200, 206), (255, 255, 252)),    # WHITE    the print
                (4, 3): ((112, 116, 128), (240, 242, 246))})   # CHROME   the flash's frame, the lugs
    A.save(T, "stripe-upright", stripe(True))
    A.save(T, "stripe-flat", stripe(False))
    A.save(T, "lens", lens())
    A.save(T, "flash", flash())
    A.save(T, "finder", finder())
    A.save(T, "print", print_())
    A.save(T, "name", name())
    A.save(T, "button", button())
    A.save(T, "knob", knob())
    A.save(T, "counter", counter())
    A.save(T, "mark", mark())
