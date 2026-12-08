# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 8, the steampunk camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t08_art.py
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import camera_v10_artlib as A

T = 8


def lens():
    """The lens: old pale-blue glass, deep in the middle, a window's reflection, a warm ghost of
    the copper round it."""
    im = A.lens(384, deep=(6, 12, 22), body=(52, 96, 130), bloom=(150, 206, 235), rim=(14, 18, 26), flare=(255, 190, 120),
                glint=(255, 252, 240), rings=(0.82, 0.56), pupil=0.30, light=(-0.50, 0.50))
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    a = np.asarray(im).astype(float)
    # a window's reflection: a pale slanted pane with a glazing bar
    u, v = (x + 0.30) * 0.94 + (y - 0.30) * 0.34, -(x + 0.30) * 0.34 + (y - 0.30) * 0.94
    pane = (1 - A.smooth(0.17, 0.20, np.abs(u))) * (1 - A.smooth(0.22, 0.25, np.abs(v))) * A.smooth(0.012, 0.03, np.abs(u)) * (1 - A.smooth(0.74, 0.84, r))
    k = (0.62 * pane)[..., None]
    a[..., :3] = a[..., :3] * (1 - k) + np.array((226, 244, 255)) * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def finder(w=224, h=80):
    """The viewfinder's window: smoky glass, lighter at the top, a slanted reflection."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((22, 30, 40), (70, 100, 120), A.smooth(0.0, 1.0, y))
    streak = np.exp(-(((x - y * 0.25) - 0.30) / 0.07) ** 2) * 0.55 + np.exp(-(((x - y * 0.25) - 0.46) / 0.025) ** 2) * 0.4
    c = c + (np.array((235, 246, 255)) - c) * streak[..., None]
    edge = A.smooth(0.0, 0.12, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    c = c * (0.55 + 0.45 * edge)[..., None]
    return A.from_array(c)


def porthole(size=128):
    """A small round window: dark glass, a warm glow behind, a glint."""
    im = A.lens(size, deep=(20, 10, 6), body=(120, 62, 20), bloom=(255, 170, 70), rim=(18, 12, 10), flare=(255, 210, 140), rings=(0.80,), pupil=0.22)
    return im


def gauge(size=384):
    """The dial on the back: a cream face gone a little brown at the edge, bold ticks, a red arc
    at the top of the range, a blued needle, our own number."""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    face = A.lerp((250, 238, 206), (214, 186, 136), A.smooth(0.35, 1.0, r))
    blot = np.exp(-(((x - 0.35) / 0.5) ** 2 + ((y + 0.45) / 0.35) ** 2))                # an old stain
    face = face * (1 - 0.10 * blot)[..., None]
    im = A.from_array(face, (1 - A.smooth(0.985, 1.0, r)) * 255)
    d = ImageDraw.Draw(im)
    W = im.size[0]
    c = W / 2
    ink = (52, 36, 26, 255)
    a0, a1 = 220.0, -40.0                                                               # the scale, from lower left over the top to lower right
    for k in range(21):
        a = math.radians(a0 + (a1 - a0) * k / 20)
        long = k % 5 == 0
        r0, r1 = (0.62 if long else 0.70), 0.82
        d.line((c + math.cos(a) * r0 * c, c - math.sin(a) * r0 * c, c + math.cos(a) * r1 * c, c - math.sin(a) * r1 * c), fill=ink, width=int(W * (0.030 if long else 0.016)))
    d.arc((c - 0.86 * c, c - 0.86 * c, c + 0.86 * c, c + 0.86 * c), 360 - 220, 360 + 40, fill=ink, width=int(W * 0.014))   # Pillow: clockwise from 3 o'clock
    d.arc((c - 0.76 * c, c - 0.76 * c, c + 0.76 * c, c + 0.76 * c), 360 - 25, 360 + 40, fill=(196, 52, 30, 255), width=int(W * 0.06))
    for k, label in zip((0, 5, 10, 15, 20), ("0", "2", "4", "6", "8")):
        a = math.radians(a0 + (a1 - a0) * k / 20)
        A.text(im, ((c + math.cos(a) * 0.46 * c) / A.SS, (c - math.sin(a) * 0.46 * c) / A.SS), label, int(size * 0.105), ink)
    A.text(im, (size / 2, size * 0.73), "No. 8", int(size * 0.085), (120, 70, 40, 255))
    a = math.radians(a0 + (a1 - a0) * 0.70)                                             # the needle, well up the scale
    tip, tail = (c + math.cos(a) * 0.74 * c, c - math.sin(a) * 0.74 * c), (c - math.cos(a) * 0.20 * c, c + math.sin(a) * 0.20 * c)
    nx, ny = math.sin(a) * 0.035 * c, math.cos(a) * 0.035 * c
    d.polygon((tip, (c + nx, c + ny), tail, (c - nx, c - ny)), fill=(30, 44, 78, 255))
    d.ellipse((c - 0.10 * c, c - 0.10 * c, c + 0.10 * c, c + 0.10 * c), fill=(196, 120, 60, 255))
    d.ellipse((c - 0.05 * c, c - 0.07 * c, c + 0.01 * c, c - 0.01 * c), fill=(255, 214, 160, 255))
    # glass over it: a soft crescent of light on the upper left
    sx, sy = A.grid(im)
    sx, sy = sx * 2 - 1, sy * 2 - 1
    sr = np.hypot(sx, sy)
    cres = np.exp(-((sr - 0.70) / 0.12) ** 2) * A.smooth(0.3, 0.95, (-sx + sy) / 1.414) * 120
    im.alpha_composite(A.from_array(np.full((*sr.shape, 3), 255.0), cres * (sr < 0.98)))
    return im


def plate(w=224, h=96):
    """The maker's plate (our own): pressed lettering on copper, a border line, two pins."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((176, 98, 52), (238, 160, 96), A.smooth(0.0, 1.0, y + 0.25 * np.sin(x * 9)))
    im = A.from_array(c)
    d = ImageDraw.Draw(im)
    W, H = im.size
    d.rounded_rectangle((W * 0.035, H * 0.09, W * 0.965, H * 0.91), radius=H * 0.10, outline=(96, 48, 26, 255), width=int(H * 0.035))
    A.text(im, (w / 2 + 0.8, h * 0.40 + 1.2), "JAMNOVA", 30, (255, 208, 150, 210))
    A.text(im, (w / 2, h * 0.40), "JAMNOVA", 30, (84, 40, 22, 255))
    A.text(im, (w / 2 + 0.6, h * 0.72 + 1.0), "OPTICAL  No. 8", 17, (255, 208, 150, 200))
    A.text(im, (w / 2, h * 0.72), "OPTICAL  No. 8", 17, (84, 40, 22, 255))
    for px in (0.08, 0.92):
        A.disc(im, px, 0.5, 0.018, (90, 46, 26, 255))
        A.disc(im, px - 0.004, 0.53, 0.008, (255, 214, 160, 255))
    return im


def bulb(size=128):
    """The flash bulb seen from in front: lit glass, a white-hot heart, the coil of its filament."""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = A.lerp((255, 252, 226), (255, 196, 84), A.smooth(0.0, 0.9, r))
    c = A.lerp(c, (222, 120, 30), A.smooth(0.82, 1.0, r))
    im = A.from_array(c)
    d = ImageDraw.Draw(im)
    W = im.size[0]
    pts = [((0.5 + 0.20 * (k / 24 - 0.5) * 2) * W, (0.5 + 0.07 * math.sin(k * math.pi)) * W - (0.06 * W if k % 2 else -0.06 * W)) for k in range(25)]
    d.line(pts, fill=(255, 132, 30, 255), width=int(W * 0.03), joint="curve")
    g = 1 - A.smooth(0.10, 0.18, np.hypot(x + 0.36, y - 0.40))
    im.alpha_composite(A.from_array(np.full((*r.shape, 3), 255.0), g * 255))
    return im


if __name__ == "__main__":
    A.atlas(T, {(0, 2): ((44, 19, 12), (130, 66, 34)),         # WOOD     red-brown, as the picture's
                (1, 1): ((26, 14, 10), (78, 44, 26)),          # WOODD    the darker wood of knob rims and ferrules
                (2, 1): ((17, 16, 18), (50, 48, 52)),          # LEATHER  black leatherette
                (4, 2): ((92, 38, 18), (228, 126, 66)),      # COPPER   pipe, rings, post
                (1, 2): ((56, 58, 66), (198, 198, 198)),       # STEELW   worn steel: straps, frames, keys
                (2, 2): ((66, 70, 80), (204, 206, 210)),      # DISH     the flash dish's spun bowl
                (6, 2): ((8, 14, 22), (40, 60, 80)),           # GLASSD   dark glass
                (0, 1): ((255, 190, 84), (255, 246, 204)),     # BULB     the lit bulb
                (3, 2): ((186, 164, 124), (246, 234, 200))})   # FACE     the gauge's cream face
    A.save(T, "lens", lens())
    A.save(T, "finder", finder())
    A.save(T, "porthole", porthole())
    A.save(T, "gauge", gauge())
    A.save(T, "plate", plate())
    A.save(T, "bulb", bulb())
