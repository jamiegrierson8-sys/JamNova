# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 5, the camcorder: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t05_art.py
"""
import numpy as np
from PIL import Image, ImageDraw

import camera_v10_artlib as A

T = 5
ORANGE = (255, 132, 30)
INK = (44, 48, 60)


def circle(im, r=0.985):
    """Keep a picture's round middle; clear its corners."""
    x, y = A.grid(im)
    a = np.asarray(im).copy()
    a[..., 3] = (a[..., 3] * (1 - A.smooth(r - 0.03, r, np.hypot(x * 2 - 1, y * 2 - 1)))).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def lens():
    """The family's purple glass, with one more coating ring and a warm spark for the zoom."""
    im = A.lens(512, rings=(0.80, 0.62, 0.42), pupil=0.22, flare=(255, 170, 90))
    return im


def screen():
    """What the flip-out display shows: the view, and over it the marks of a recording."""
    w, h = 400, 312
    im = A.landscape(w, h, sky=((70, 150, 250), (190, 232, 255)), far=(92, 130, 210), near=(52, 84, 160), ground=(84, 190, 120))
    marks = A.new(w, h)
    white = (255, 255, 255, 255)
    for sx in (-1, 1):                                                               # the framing brackets
        for sy in (-1, 1):
            cx, cy = 0.5 + sx * 0.26, 0.5 + sy * 0.24
            A.line(marks, [(cx, cy - sy * 0.09), (cx, cy), (cx - sx * 0.07, cy)], (255, 255, 255, 220), 0.010)
    A.line(marks, [(0.47, 0.5), (0.53, 0.5)], (255, 255, 255, 200), 0.007)
    A.line(marks, [(0.5, 0.46), (0.5, 0.54)], (255, 255, 255, 200), 0.007)
    A.disc(marks, 0.085, 0.885, 0.030, (255, 60, 50, 255))                           # recording
    A.text(marks, (w * 0.215, h * 0.118), "REC", 27, white)
    A.text(marks, (w * 0.70, h * 0.118), "00:12:47", 24, white)
    A.rounded(marks, 0.065, 0.075, 0.185, 0.165, 0.012, white)                       # the battery
    A.rounded(marks, 0.185, 0.100, 0.200, 0.140, 0.004, white)
    A.rounded(marks, 0.075, 0.088, 0.175, 0.152, 0.006, (30, 40, 60, 255))
    for k in range(3):
        A.rounded(marks, 0.082 + 0.031 * k, 0.096, 0.106 + 0.031 * k, 0.144, 0.003, (120, 255, 110, 255))
    A.text(marks, (w * 0.80, h * 0.885), "HD", 26, white)
    for k in range(7):                                                               # the sound level
        A.rounded(marks, 0.40 + 0.030 * k, 0.085, 0.422 + 0.030 * k, 0.105 + (0.05, 0.08, 0.06, 0.10, 0.07, 0.04, 0.02)[k], 0.003,
                  (255, 200, 70, 255) if k == 3 else (255, 255, 255, 230))
    shade = A.blur(marks, 2.5)                                                       # a soft dark edge so the marks read on a light sky
    a = np.asarray(shade).copy()
    a[..., :3] = 10
    a[..., 3] = (a[..., 3] * 0.7).astype(np.uint8)
    A.over(im, Image.fromarray(a, "RGBA"))
    A.over(im, marks)
    x, y = A.grid(im)
    a = np.asarray(im).astype(float)
    edge = A.smooth(0.0, 0.10, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    a[..., :3] *= (0.80 + 0.20 * edge)[..., None]                                    # a little darker into the corners
    return A.screen_gloss(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"), 0.18)


def bay():
    """The panel the screen folds onto: four round keys with their signs, a speaker, two long keys."""
    w, h = 432, 264
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((20, 22, 28), (40, 43, 54), A.smooth(0.0, 1.0, y)))
    d = ImageDraw.Draw(im)
    W, H = im.size
    for k in range(4):                                                               # the keys
        cx, cy, r = 0.16 + 0.225 * k, 0.66, 0.078
        A.disc(im, cx, cy - 0.012, r * 1.06, (8, 8, 12, 255))
        A.disc(im, cx, cy, r, (150, 156, 170, 255))
        A.disc(im, cx, cy + 0.006, r * 0.86, (206, 211, 222, 255))
        px, py, s = cx * W, (1 - cy) * H - 0.006 * W, r * W * 0.42
        if k == 0:
            d.polygon([(px - s * 0.7, py - s), (px - s * 0.7, py + s), (px + s, py)], fill=(*INK, 255))
        elif k == 1:
            d.rectangle((px - s * 0.8, py - s, px - s * 0.2, py + s), fill=(*INK, 255))
            d.rectangle((px + s * 0.2, py - s, px + s * 0.8, py + s), fill=(*INK, 255))
        elif k == 2:
            d.rectangle((px - s * 0.8, py - s * 0.8, px + s * 0.8, py + s * 0.8), fill=(*INK, 255))
        else:
            d.ellipse((px - s * 0.9, py - s * 0.9, px + s * 0.9, py + s * 0.9), fill=(230, 50, 44, 255))
    A.rounded(im, 0.07, 0.10, 0.44, 0.36, 0.03, (10, 10, 14, 255))                    # the speaker
    for i in range(9):
        for j in range(4):
            A.disc(im, 0.105 + 0.0375 * i + (0.018 if j % 2 else 0.0), 0.135 + 0.048 * j * (w / h) * 0.75, 0.0095, (74, 78, 92, 255))
    for k, word in enumerate(("MENU", "DISP")):                                     # the long keys
        x0 = 0.52 + 0.225 * k
        A.rounded(im, x0, 0.17, x0 + 0.19, 0.31, 0.03, (150, 156, 170, 255))
        A.rounded(im, x0 + 0.006, 0.19, x0 + 0.184, 0.31, 0.027, (206, 211, 222, 255))
        A.text(im, ((x0 + 0.095) * w, h - 0.245 * w * 0.985), word, 19, (*INK, 255))
    A.line(im, [(0.52, 0.42), (0.93, 0.42)], (*ORANGE, 255), 0.008)
    return im


def label():
    """The battery's label."""
    w, h = 248, 280
    im = A.new(w, h)
    A.rounded(im, 0.10, 0.12, 0.90, 1.0, 0.04, (58, 60, 70, 255))
    A.rounded(im, 0.10, 0.80, 0.90, 1.0, 0.04, (*ORANGE, 255))
    A.rounded(im, 0.10, 0.80, 0.90, 0.88, 0.0, (*ORANGE, 255))
    A.text(im, (w * 0.5, h * 0.44), "7.2V", 54, (232, 234, 240, 255))
    A.text(im, (w * 0.5, h * 0.64), "Li-ion", 26, (170, 174, 186, 255))
    for k in range(4):
        A.rounded(im, 0.22 + 0.15 * k, 0.20, 0.33 + 0.15 * k, 0.26, 0.01, (120, 255, 110, 255) if k < 3 else (96, 100, 112, 255))
    return im


def panel():
    """The back of the screen's lid: our mark pressed in, the orange tag of the reference."""
    w, h = 420, 370
    im = A.new(w, h)
    mark = A.mountain_mark(256, (120, 126, 142)).resize((int(w * A.SS * 0.34),) * 2, Image.LANCZOS)
    light = A.mountain_mark(256, (255, 255, 255)).resize(mark.size, Image.LANCZOS)
    im.alpha_composite(light, (int(w * A.SS * 0.075), int(h * A.SS * 0.065) + 3 * A.SS))
    im.alpha_composite(mark, (int(w * A.SS * 0.075), int(h * A.SS * 0.065)))
    A.rounded(im, 0.60, 0.115, 0.90, 0.235, 0.022, (196, 84, 10, 255))
    A.rounded(im, 0.60, 0.125, 0.90, 0.245, 0.022, (*ORANGE, 255))
    A.text(im, (w * 0.75, h - 0.185 * w), "20x", 30, (255, 255, 255, 255))
    A.text(im, (w * 0.20, h - 0.175 * w), "HD", 34, (120, 126, 142, 255))
    return im


def strap():
    """The hand strap: stitching along both edges, an orange tag carrying our mark."""
    w, h = 560, 350
    im = A.new(w, h)
    d = ImageDraw.Draw(im)
    W, H = im.size
    for yy in (0.12, 0.88):
        for k in range(26):
            x0 = 0.05 + 0.035 * k
            d.rounded_rectangle((x0 * W, yy * H - 0.011 * H, (x0 + 0.022) * W, yy * H + 0.011 * H), radius=0.01 * H, fill=(150, 154, 168, 255))
    d.rounded_rectangle((0.335 * W, 0.305 * H, 0.665 * W, 0.715 * H), radius=0.03 * W, fill=(190, 80, 8, 255))
    d.rounded_rectangle((0.335 * W, 0.285 * H, 0.665 * W, 0.695 * H), radius=0.03 * W, fill=(*ORANGE, 255))
    mark = A.mountain_mark(256, (255, 255, 255)).resize((int(W * 0.22),) * 2, Image.LANCZOS)
    im.alpha_composite(mark, (int(W * 0.39), int(H * 0.49 - W * 0.11)))
    return im


def eyepiece():
    return circle(A.lens(160, deep=(4, 6, 14), body=(24, 40, 96), bloom=(90, 120, 230), rim=(8, 8, 12), rings=(0.7,), pupil=0.30))


def dial():
    """The mode dial's face: brushed metal, an orange pointer, four marks."""
    im = A.new(192, 192)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r, ang = np.hypot(x, y), np.arctan2(y, x)
    v = 0.52 + 0.16 * np.cos(2 * (ang - 2.0)) + 0.05 * np.cos(r * 60)              # brushed in rings, lit across
    c = v[..., None] * np.array((236, 240, 255.0))
    c = np.where((r < 0.30)[..., None], np.array((40, 43, 54.0)), c)
    im = A.from_array(c)
    A.poly(im, [(0.5, 0.97), (0.40, 0.72), (0.60, 0.72)], (*ORANGE, 255))
    for k, a in enumerate((200, 250, 290, 340)):
        px, py = 0.5 + 0.34 * np.cos(np.radians(a)), 0.5 + 0.34 * np.sin(np.radians(a))
        A.disc(im, px, py, 0.045, (*INK, 255) if k else (230, 50, 44, 255))
    A.disc(im, 0.5, 0.5, 0.07, (*ORANGE, 255))
    return circle(im)


def key():
    """The record key's face: orange, lit from the upper left, a white ring and dot."""
    im = A.new(160, 160)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = A.lerp((255, 176, 70), (232, 96, 10), A.smooth(-0.9, 0.9, (x - y) / 1.414))
    c = A.lerp(c, np.array((176, 64, 4)), A.smooth(0.80, 1.0, r))
    ring = np.exp(-((r - 0.52) / 0.07) ** 2)
    c = c + (255 - c) * (0.95 * ring)[..., None]
    c = c + (255 - c) * (1 - A.smooth(0.16, 0.22, r))[..., None]
    return circle(A.from_array(c))


def wt():
    """The zoom rocker's letters."""
    w, h = 160, 80
    im = A.new(w, h)
    A.text(im, (w * 0.22, h * 0.5), "W", 46, (*INK, 255))
    A.text(im, (w * 0.80, h * 0.5), "T", 46, (*INK, 255))
    A.line(im, [(0.42, 0.25), (0.60, 0.25)], (*INK, 255), 0.03)
    return im


def zoom():
    """Lettering for the barrel."""
    w, h = 360, 72
    im = A.new(w, h)
    A.text(im, (w * 0.5, h * 0.5), "20x  ZOOM", 40, (*INK, 255))
    return im


if __name__ == "__main__":
    A.atlas(T, {(4, 3): ((70, 76, 94), (196, 201, 216)),       # SILVER   the barrel, the collar, the lid
                (6, 3): ((30, 33, 44), (98, 104, 124)),        # GRAPHITE the body
                (5, 1): ((10, 10, 14), (60, 60, 70)),          # BLACK    the hood, the finder, the battery
                (5, 3): ((14, 14, 18), (70, 70, 80)),          # RUBBER   the zoom ring, the eyecup, the strap
                (0, 1): ((222, 88, 12), (255, 170, 56)),       # ORANGE   the accent
                (6, 1): ((170, 16, 22), (255, 86, 70)),        # RED      the record light
                (6, 2): ((8, 12, 24), (30, 40, 70))})          # DEEP     glass before its picture
    A.save(T, "lens", lens())
    A.save(T, "screen", screen())
    A.save(T, "bay", bay())
    A.save(T, "label", label())
    A.save(T, "panel", panel())
    A.save(T, "strap", strap())
    A.save(T, "eyepiece", eyepiece())
    A.save(T, "zoom", zoom())
    A.save(T, "dial", dial())
    A.save(T, "key", key())
    A.save(T, "wt", wt())
