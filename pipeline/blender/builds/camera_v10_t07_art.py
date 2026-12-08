# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 7, the security camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t07_art.py
"""
import numpy as np
from PIL import Image

import camera_v10_artlib as A

T = 7


def lens():
    """The lens: near-black glass with violet depth; on one side a large, soft, warm reflection
    (amber at its edge, pale at its heart), a cool glow low on the other, two glints."""
    im = A.lens(512, deep=(4, 3, 12), body=(30, 18, 78), bloom=(88, 60, 200), rim=(7, 7, 18), flare=(120, 110, 255),
                glint=(255, 250, 228), rings=(0.86, 0.62), pupil=0.36, light=(-0.55, 0.45))
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    a = np.asarray(im).astype(float)
    inside = 1 - A.smooth(0.80, 0.92, r)
    # the warm reflection: a broad soft shape hugging the left of the dome, fading towards the middle
    d = np.hypot((x + 0.50) / 0.42, (y - 0.06) / 0.62)
    warm = np.exp(-d ** 2.2) * inside
    amber = A.lerp((255, 246, 214), (255, 176, 70), A.smooth(0.15, 1.0, d))
    k = (0.92 * warm)[..., None]
    a[..., :3] = a[..., :3] * (1 - k) + amber * k
    halo = np.exp(-(d / 1.7) ** 2) * inside * (1 - warm)
    a[..., :3] += np.array((210, 110, 40)) * (0.30 * halo)[..., None]
    # the cool glow low on the right
    cool = np.exp(-(((x - 0.40) / 0.32) ** 2 + ((y + 0.42) / 0.24) ** 2)) * (1 - A.smooth(0.72, 0.88, r))
    a[..., :3] += np.array((70, 60, 235)) * (0.65 * cool)[..., None]
    # a thin light line just inside the edge, lit side only
    edge = np.exp(-((r - 0.94) / 0.020) ** 2) * A.smooth(-0.3, 0.9, (-x + y) / 1.414)
    a[..., :3] += np.array((255, 226, 190)) * (0.55 * edge)[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    shine = A.new(512, 512)                                                            # the glints go on last, over the warm light
    sx, sy = A.grid(shine)
    sx, sy = sx * 2 - 1, sy * 2 - 1
    g = np.maximum(1 - A.smooth(0.070, 0.090, np.hypot(sx + 0.31, sy - 0.253)), (1 - A.smooth(0.030, 0.042, np.hypot(sx + 0.187, sy - 0.024))) * 0.9)
    im.alpha_composite(A.from_array(np.full((*g.shape, 3), 255.0), g * 255))
    return im


def bars(w=320, h=272):
    """The rear panel: green bars lit on dark glass, each with its own glow."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((10, 18, 14), (22, 34, 28), A.smooth(0.0, 1.0, y)))
    glow = A.new(w, h)
    n = 7
    for k in range(n):
        y0 = 0.10 + k * 0.118
        length = (0.80, 0.80, 0.80, 0.80, 0.62, 0.80, 0.44)[k]
        A.rounded(glow, 0.10, y0, 0.10 + length, y0 + 0.068, 0.012, (96, 255, 56, 255))
    A.over(im, A.blur(glow, 7))
    A.over(im, A.blur(glow, 2))
    A.over(im, glow)
    core = A.new(w, h)
    for k in range(n):
        y0 = 0.10 + k * 0.118
        length = (0.80, 0.80, 0.80, 0.80, 0.62, 0.80, 0.44)[k]
        A.rounded(core, 0.12, y0 + 0.036, 0.08 + length, y0 + 0.056, 0.006, (214, 255, 170, 255))
    A.over(im, core)
    a = np.asarray(im).astype(float)
    a[..., :3] *= (0.92 + 0.08 * (np.floor(y * h / 2) % 2))[..., None]
    vign = A.smooth(0.0, 0.10, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    a[..., :3] *= (0.62 + 0.38 * vign)[..., None]
    return A.screen_gloss(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"), 0.14)


def name(w=320, h=96):
    """Our own lettering for the body's side, pressed in: dark letters with a light lower lip."""
    im = A.new(w, h)
    A.text(im, (w / 2 + 1.2, h / 2 + 2.0), "SENTRY", 60, (170, 246, 250, 200))
    A.text(im, (w / 2, h / 2), "SENTRY", 60, (6, 58, 84, 255))
    return im


def lamp(size=96):
    """The green lamp seen square on: a lit dome with a hot heart and a glint."""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = A.lerp((236, 255, 190), (70, 232, 40), A.smooth(0.0, 0.85, r))
    c = A.lerp(c, (24, 120, 20), A.smooth(0.80, 1.0, r))
    g = 1 - A.smooth(0.10, 0.18, np.hypot(x + 0.30, y - 0.34))
    c = c + (255 - c) * g[..., None]
    return A.from_array(c)


def stencil(w=320, h=128):
    """The marking on the visor's top: our own number, stencilled, between two teal lines."""
    im = A.new(w, h)
    A.rounded(im, 0.02, 0.82, 0.98, 0.94, 0.01, (34, 170, 196, 255))
    A.rounded(im, 0.02, 0.06, 0.98, 0.18, 0.01, (34, 170, 196, 255))
    A.text(im, (w / 2, h / 2), "CAM 07", 56, (78, 80, 108, 240))
    return im


def chevrons(w=288, h=192):
    """Two teal chevrons for the visor's top, pointing the way the camera looks (to the right)."""
    im = A.new(w, h)
    for k, alpha in ((0, 255), (1, 255)):
        x0 = 0.10 + 0.40 * k
        A.poly(im, [(x0, 0.08), (x0 + 0.16, 0.08), (x0 + 0.40, 0.50), (x0 + 0.16, 0.92), (x0, 0.92), (x0 + 0.24, 0.50)], (30, 172, 198, alpha))
    return im


def vents(w=256, h=192):
    """Pressed slots for the visor's top: dark, each with a lit lip on its far edge."""
    im = A.new(w, h)
    for k in range(4):
        y0 = 0.10 + k * 0.215
        A.rounded(im, 0.06, y0 - 0.030, 0.94, y0 + 0.095, 0.05, (255, 255, 255, 200))
        A.rounded(im, 0.06, y0, 0.94, y0 + 0.125, 0.05, (70, 70, 100, 255))
        A.rounded(im, 0.09, y0 + 0.055, 0.91, y0 + 0.112, 0.03, (38, 36, 60, 255))
    return im


if __name__ == "__main__":
    A.atlas(T, {(0, 2): ((8, 112, 152), (92, 226, 240)),      # TEAL    the body
                (1, 1): ((6, 84, 116), (54, 182, 204)),        # TEALD   the yoke and the body's front collar: a deeper teal
                (1, 2): ((124, 122, 160), (238, 238, 246)),    # HOOD    the pale visor
                (2, 2): ((104, 100, 140), (232, 230, 242)),    # RIM     the lens's thick silver rim
                (3, 2): ((70, 60, 70), (158, 142, 140)),       # BARREL  the grey-brown barrel behind it
                (4, 2): ((46, 46, 62), (138, 138, 160)),       # MOUNT   the bracket's cool dark steel
                (6, 2): ((8, 16, 12), (22, 36, 28)),           # DEEP    dark glass
                (0, 1): ((60, 226, 40), (196, 255, 130)),      # LAMP    the lit green
                (2, 1): ((16, 16, 26), (64, 62, 82))})         # JOINT   the near-black knuckle and cable
    A.save(T, "lens", lens())
    A.save(T, "bars", bars())
    A.save(T, "name", name())
    A.save(T, "lamp", lamp())
    A.save(T, "stencil", stencil())
    A.save(T, "chevrons", chevrons())
    A.save(T, "vents", vents())
