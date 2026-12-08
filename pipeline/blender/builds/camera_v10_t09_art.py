# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 9, the radioactive camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t09_art.py
"""
import numpy as np
from PIL import Image, ImageDraw

import camera_v10_artlib as A

T = 9
TOXIC, HOT, DEEP = (140, 240, 20), (226, 255, 110), (18, 44, 8)


def lens():
    """The lens: green depth, a lit yellow-green heart carrying the sign, a dark ring round it."""
    im = A.lens(512, deep=(6, 30, 4), body=(40, 150, 10), bloom=(170, 255, 60), rim=(8, 22, 6), flare=(230, 255, 150), pupil=0.05, rings=(0.86,))
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    a = np.asarray(im).astype(float)
    heart = A.lerp((255, 255, 170), (206, 255, 48), A.smooth(0.0, 0.66, r))            # the lit heart, brightest in the middle
    k = (1 - A.smooth(0.64, 0.68, r))[..., None]
    a[..., :3] = a[..., :3] * (1 - k) + heart * k
    ring = np.exp(-((r - 0.71) / 0.03) ** 2)[..., None]                                # the dark ring round it
    a[..., :3] = a[..., :3] * (1 - 0.85 * ring) + np.array((10, 40, 6)) * 0.85 * ring
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    sign = A.trefoil(256, (26, 58, 10)).resize((int(im.size[0] * 0.60),) * 2, Image.LANCZOS)
    im.alpha_composite(sign, ((im.size[0] - sign.size[0]) // 2,) * 2)
    shine = A.new(512, 512)                                                            # glass over all of it: a crescent and a glint
    sx, sy = A.grid(shine)
    sx, sy = sx * 2 - 1, sy * 2 - 1
    sr = np.hypot(sx, sy)
    cres = np.exp(-((sr - 0.80) / 0.07) ** 2) * A.smooth(0.2, 0.9, (-sx + sy) / 1.414) * 200
    glint = (1 - A.smooth(0.05, 0.075, np.hypot(sx + 0.40, sy - 0.46))) * 255
    alpha = np.maximum(cres, glint)
    im.alpha_composite(A.from_array(np.full((*sr.shape, 3), 255.0), alpha))
    return im


def sign():
    """The sign for the tank: dark blades on a lighter, soft-edged disc."""
    im = A.new(256, 256)
    x, y = A.grid(im)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    im = A.from_array(np.full((*r.shape, 3), 1.0) * np.array((232, 255, 120)), (1 - A.smooth(0.72, 1.0, r)) * 200)
    t = A.trefoil(256, (34, 70, 12)).resize((int(im.size[0] * 0.80),) * 2, Image.LANCZOS)
    im.alpha_composite(t, ((im.size[0] - t.size[0]) // 2,) * 2)
    return im


def stripes(w, h, period):
    im = A.bands(w, h, [(255, 172, 8), (30, 26, 30)], 45.0, period)
    x, y = A.grid(im)
    a = np.asarray(im).astype(float)
    a[..., :3] *= (0.86 + 0.20 * A.smooth(0.0, 1.0, y))[..., None]                     # lighter towards the top
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def screen():
    """The readout: a dose history in bars, a level line, the sign, a count. Dark green glass."""
    w, h = 368, 224
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((4, 26, 8), (10, 54, 16), A.smooth(0.0, 1.0, y)))
    glow = A.new(w, h)
    heights = (0.18, 0.26, 0.22, 0.34, 0.30, 0.46, 0.58, 0.74)
    for k, hg in enumerate(heights):
        col = (255, 214, 60, 255) if hg > 0.7 else (150, 255, 60, 255)
        A.rounded(glow, 0.07 + 0.072 * k, 0.16, 0.07 + 0.072 * k + 0.046, 0.16 + hg * 0.62, 0.008, col)
    A.line(glow, [(0.06, 0.12), (0.64, 0.12)], (150, 255, 60, 255), 0.008)
    A.line(glow, [(0.06, 0.66), (0.64, 0.66)], (255, 110, 60, 200), 0.006)                # the limit line
    t = A.trefoil(96, (255, 214, 60)).resize((int(w * A.SS * 0.21),) * 2, Image.LANCZOS)
    glow.alpha_composite(t, (int(w * A.SS * 0.725), int(h * A.SS * 0.10)))
    A.text(glow, (w * 0.83, h * 0.66), "4.2", 44, (150, 255, 60, 255))
    A.text(glow, (w * 0.83, h * 0.86), "RAD", 22, (150, 255, 60, 200))
    A.over(im, A.blur(glow, 5))                                                        # the marks' own light on the glass
    A.over(im, glow)
    a = np.asarray(im).astype(float)
    a[..., :3] *= (0.90 + 0.10 * (np.floor(y * h / 2) % 2))[..., None]                 # scan lines
    return A.screen_gloss(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"), 0.12)


def window(w=256, h=160):
    """A lit window: bright fluid behind glass, two hot cores, a streak across."""
    im = A.new(w, h)
    x, y = A.grid(im)
    c = A.lerp((70, 200, 10), (190, 255, 60), A.smooth(0.0, 1.0, y))
    for cx in (0.32, 0.68):
        core = np.exp(-(((x - cx) / 0.13) ** 2 + ((y - 0.5) / 0.30) ** 2))
        c = c + (np.array((250, 255, 170)) - c) * (0.85 * core)[..., None]
    c = c * (0.78 + 0.22 * A.smooth(0.0, 0.18, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y))))[..., None]
    streak = np.exp(-(((x - y * 0.4) - 0.16) / 0.06) ** 2)
    c = c + (255 - c) * (0.55 * streak)[..., None]
    return A.from_array(c)


def fluid():
    """Over the tank's fluid: rising bubbles and the tube's own reflection, on a clear ground."""
    w, h = 256, 448
    im = A.new(w, h)
    rng = np.random.default_rng(4)
    d = ImageDraw.Draw(im)
    for _ in range(26):
        bx, by, br = rng.uniform(0.12, 0.88), rng.uniform(0.05, 0.95), rng.uniform(0.012, 0.04)
        W, H = im.size
        d.ellipse(((bx - br) * W, by * H - br * W, (bx + br) * W, by * H + br * W), outline=(245, 255, 190, 210), width=max(2, int(br * W * 0.28)))
        d.ellipse(((bx - br * 0.5) * W, by * H - br * 0.6 * W, (bx - br * 0.1) * W, by * H - br * 0.2 * W), fill=(255, 255, 230, 230))
    x, y = A.grid(im)
    streak = np.exp(-((x - 0.20) / 0.05) ** 2) * 150 + np.exp(-((x - 0.84) / 0.03) ** 2) * 80
    im.alpha_composite(A.from_array(np.full((*x.shape, 3), 255.0), streak * A.smooth(0.02, 0.12, y) * (1 - A.smooth(0.88, 0.98, y))))
    return im


if __name__ == "__main__":
    A.atlas(T, {(0, 2): ((92, 226, 0), (192, 255, 52)),        # TOXIC  the lit fluid
                (2, 2): ((170, 255, 44), (224, 255, 132)),     # HOT    its bright core
                (6, 2): ((10, 34, 10), (34, 82, 20)),          # DEEP   dark glass
                (4, 2): ((92, 44, 26), (212, 124, 70)),        # COPPER rings, the dial, fittings
                (1, 1): ((40, 31, 30), (124, 100, 88)),       # WORN   armour plate: a warm, worn iron
                (3, 2): ((84, 34, 30), (186, 96, 80)),         # RUST   the clamp over the lens
                (0, 1): ((236, 150, 0), (255, 216, 30)),       # YELLOW hazard yellow, deeper at the foot
                (2, 1): ((60, 54, 54), (188, 178, 170))})      # IRON   bare metal: rivets, the lens's front ring
    A.save(T, "lens", lens())
    A.save(T, "sign", sign())
    A.save(T, "stripes", stripes(256, 424, 0.62))
    A.save(T, "stripes-small", stripes(128, 448, 0.9))
    A.save(T, "screen", screen())
    A.save(T, "window", window())
    A.save(T, "fluid", fluid())
