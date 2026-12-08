# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 3, the modern gaming desk: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t03_art.py
"""
import numpy as np

import camera_v10_artlib as C
import desk_v3_artlib as A

T = 3
RED, HOT, WHITE, INK = (255, 44, 40), (255, 150, 130), (236, 238, 244), (12, 12, 16)


def screen(w=448, h=260):
    """A racing game at dusk: a red sky, a road running to the horizon, a small interface."""
    im = A.ui(w, h, (96, 16, 44), (255, 126, 70))
    x, y = A.grid(im)
    sky = A.lerp((255, 150, 84), (70, 14, 52), A.smooth(0.42, 1.0, y))
    im = A.from_array(sky)
    glow = A.new(w, h)
    A.disc(glow, 0.5, 0.47, 0.20, (255, 226, 150, 160))
    A.over(im, A.blur(glow, w * 0.05))
    A.disc(im, 0.5, 0.47, 0.085, (255, 236, 170, 255))
    A.poly(im, [(0.0, 0.42), (0.14, 0.56), (0.26, 0.47), (0.38, 0.60), (0.47, 0.44), (0.0, 0.44)], (76, 20, 60, 255))
    A.poly(im, [(1.0, 0.42), (0.90, 0.58), (0.78, 0.48), (0.66, 0.57), (0.55, 0.44), (1.0, 0.44)], (76, 20, 60, 255))
    A.poly(im, [(0.0, 0.0), (0.0, 0.44), (1.0, 0.44), (1.0, 0.0)], (30, 12, 34, 255))                    # the ground
    A.poly(im, [(0.16, 0.0), (0.47, 0.44), (0.53, 0.44), (0.84, 0.0)], (58, 30, 62, 255))                 # the road
    for a, b, wd in ((0.0, 0.10, 0.030), (0.16, 0.24, 0.020), (0.29, 0.34, 0.012), (0.38, 0.41, 0.007)):  # its centre line
        A.poly(im, [(0.5 - wd, a), (0.5 - wd * (1 - (b - a) * 1.6), b), (0.5 + wd * (1 - (b - a) * 1.6), b), (0.5 + wd, a)], (255, 230, 190, 255))
    for s in (-1, 1):                                                                                      # red kerbs
        A.line(im, [(0.5 + s * 0.345, 0.0), (0.5 + s * 0.032, 0.44)], (255, 60, 50, 255), 0.012)
    A.rounded(im, 0.03, 0.88, 0.25, 0.94, 0.008, (12, 8, 20, 190))                                         # lap and position
    A.line(im, [(0.05, 0.91), (0.11, 0.91)], A.rgba(WHITE), 0.016)
    A.line(im, [(0.14, 0.91), (0.22, 0.91)], A.rgba(RED), 0.016)
    A.disc(im, 0.885, 0.20, 0.105, (12, 8, 20, 200))                                                       # the speed dial
    W, H = im.size
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    r = 0.085 * W
    cx, cy = 0.885 * W, (1 - 0.20) * H
    d.arc((cx - r, cy - r, cx + r, cy + r), 150, 330, fill=A.rgba(WHITE), width=max(2, int(0.010 * W)))
    d.arc((cx - r, cy - r, cx + r, cy + r), 330, 390, fill=A.rgba(RED), width=max(2, int(0.010 * W)))
    A.line(im, [(0.885, 0.20), (0.935, 0.265)], A.rgba(RED), 0.010)
    A.disc(im, 0.885, 0.20, 0.016, A.rgba(WHITE))
    A.rounded(im, 0.03, 0.05, 0.19, 0.20, 0.008, (12, 8, 20, 190))                                         # the map
    A.line(im, [(0.05, 0.08), (0.09, 0.16), (0.14, 0.12), (0.17, 0.17)], A.rgba(WHITE), 0.008)
    A.disc(im, 0.09, 0.16, 0.010, A.rgba(RED))
    return A.screen_done(im, gloss=0.10, vignette=0.22)


def mat(w=768, h=224):
    """The long mat: black cloth, a slash of red chevrons towards the right, our pulse mark at the left."""
    im = A.ui(w, h, (26, 26, 32), (17, 17, 22))
    for i, a in enumerate((230, 150, 80)):
        x0 = 0.80 + i * 0.045
        A.poly(im, [(x0, 0.0), (x0 + 0.018, 0.0), (x0 + 0.090, 0.5), (x0 + 0.018, 1.0), (x0, 1.0), (x0 + 0.072, 0.5)], (176, 24, 28, a))
    A.paste(im, C.zigzag_mark(256, (200, 28, 30)), 0.075, 0.5, 0.085)
    A.line(im, [(0.14, 0.5), (0.30, 0.5)], (60, 60, 72, 255), 0.004)
    return im


def speaker(w=140, h=224):
    """A small speaker's face: a tweeter over a woofer with a red surround, in a dark baffle."""
    im = A.ui(w, h, (40, 41, 50), (22, 22, 28))
    A.rounded(im, 0.06, 0.03, 0.94, 0.97, 0.05, (16, 16, 21, 255))
    for cx, cy, r, ring in ((0.5, 0.36, 0.33, RED), (0.5, 0.80, 0.14, (120, 122, 136))):
        A.disc(im, cx, cy, r, A.rgba(ring))
        A.disc(im, cx, cy, r * 0.86, (10, 10, 14, 255))
        cone = A.new(w, h)
        A.disc(cone, cx - r * 0.12, cy + r * 0.08, r * 0.62, (70, 72, 86, 255))
        A.over(im, A.blur(cone, w * r * 0.10))
        A.disc(im, cx, cy, r * 0.30, (34, 35, 44, 255))
        A.disc(im, cx - r * 0.08, cy + r * 0.05, r * 0.12, (120, 122, 140, 255))
    return im


def panel(w=768, h=144):
    """The modesty panel: a honeycomb of black steel with red light behind it, brightest in the middle."""
    return A.hexmesh(w, h, cell=0.022, web=(26, 27, 34), hole=(6, 5, 8), lights=[(0.5, 0.5, 0.30, RED, 0.95), (0.16, 0.5, 0.12, RED, 0.5), (0.84, 0.5, 0.12, RED, 0.5)],
                     ambient=((120, 14, 18), 0.35))


def vents(w=512, h=40):
    """The slotted plate along the subframe's front."""
    im = A.ui(w, h, (40, 41, 50), (30, 31, 38))
    A.over(im, A.slats(w, h, 44, share=0.46, upright=True, lip=(84, 86, 100)))
    for x0 in (0.0, 0.335, 0.665):                         # three runs of slots, plain steel between
        A.rounded(im, x0 + 0.315 if x0 < 0.6 else 0.98, 0.0, x0 + 0.345 if x0 < 0.6 else 1.0, 1.0, 0.0, (36, 37, 45, 255))
    A.rounded(im, 0.0, 0.0, 0.02, 1.0, 0.0, (36, 37, 45, 255))
    return im


def can(w=96, h=160):
    """The drink can's label: red, a white slash, our pulse mark."""
    im = A.ui(w, h, (236, 40, 38), (176, 18, 24))
    A.poly(im, [(0.0, 0.18), (1.0, 0.52), (1.0, 0.70), (0.0, 0.36)], A.rgba(WHITE))
    A.paste(im, C.zigzag_mark(128, INK), 0.5, 0.445, 0.50)
    return im


def chevrons(w=192, h=192):
    """White marks painted on the carbon at one end of the top: three chevrons and a bar."""
    im = A.new(w, h)
    for i in range(3):
        x0 = 0.10 + i * 0.22
        A.poly(im, [(x0, 0.30), (x0 + 0.10, 0.30), (x0 + 0.26, 0.60), (x0 + 0.10, 0.90), (x0, 0.90), (x0 + 0.16, 0.60)], (232, 234, 240, 235 - i * 60))
    A.rounded(im, 0.10, 0.10, 0.74, 0.17, 0.01, (220, 34, 34, 255))
    return im


def kbglow(w=300, h=116):
    """What lies under the keys: red light where there are keys, the dark plate where there are none."""
    im = A.keys(w, h, layout="tkl", cap=((236, 26, 30), (236, 26, 30)), gap=(16, 14, 18), legend=None, glow=(236, 26, 30), row_gap=0.0, key_gap=0.0, round_=0.0)
    return A.blur(im, 1.2)


if __name__ == "__main__":
    A.atlas(T, {"X0": ((132, 10, 16), (252, 52, 44)),           # RED    racing-red painted steel
                "X1": ((230, 22, 30), (255, 132, 116)),         # GLOW   the red light
                "X2": ((13, 14, 18), (46, 48, 58)),             # CARBON the top
                "X3": ((120, 10, 14), (226, 36, 34))})          # CLOTH  red cloth and stitching (mat rim, headset pads)
    A.save(T, "screen", screen())
    A.save(T, "keys", A.keys(600, 232, layout="tkl", cap=((22, 22, 28), (50, 51, 62)), gap=(20, 16, 20), legend=(255, 96, 84), glow=(236, 26, 30),
                             accent=WHITE, accents=[(2, 2), (3, 1), (3, 2), (3, 3)], lit_legends=True))
    A.save(T, "kbglow", kbglow())
    A.save(T, "mat", mat())
    A.save(T, "speaker", speaker())
    A.save(T, "panel", panel())
    A.save(T, "vents", vents())
    A.save(T, "can", can())
    A.save(T, "chevrons", chevrons())
