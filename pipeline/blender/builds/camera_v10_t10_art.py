# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 10, the futuristic camera: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/camera_v10_t10_art.py
"""
import math

import numpy as np
from PIL import Image, ImageDraw

import camera_v10_artlib as A

T = 10
CYAN, ICE, PINK, HOTPINK, CREAM, NIGHT = (60, 214, 255), (190, 244, 255), (255, 92, 168), (255, 150, 200), (255, 232, 214), (16, 10, 40)


def lens():
    """The lens: deep blue glass, an iris of blades round a lit core, a ring of light, a pink counter-flare."""
    size = 512
    base = A.lens(size, deep=(4, 8, 34), body=(22, 70, 214), bloom=(90, 214, 255), rim=(6, 10, 28), flare=(255, 110, 210), pupil=0.20, rings=(0.84,))
    w = base.size[0]
    iris = A.new(size, size)
    d = ImageDraw.Draw(iris)
    c = w / 2
    for k in range(8):                                                           # the iris: eight blades, each a dark wedge with a lit edge
        a0 = math.radians(k * 45 + 8)
        a1 = a0 + math.radians(62)
        p0 = (c + 0.22 * c * math.cos(a0), c - 0.22 * c * math.sin(a0))
        p1 = (c + 0.56 * c * math.cos(a1), c - 0.56 * c * math.sin(a1))
        d.line([p0, p1], fill=(150, 232, 255, 150), width=max(2, w // 170))
    base.alpha_composite(A.blur(iris, 1.2))
    x, y = A.grid(base)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    a = np.asarray(base).astype(float)
    ring = np.exp(-((r - 0.60) / 0.035) ** 2)[..., None]                         # the ring of light round the iris
    a[..., :3] = a[..., :3] + (np.array(ICE) - a[..., :3]) * 0.80 * ring
    halo = np.exp(-((r - 0.60) / 0.12) ** 2)[..., None]
    a[..., :3] = a[..., :3] + np.array(CYAN) * 0.30 * halo
    core = np.exp(-(r / 0.13) ** 2)[..., None]                                   # the lit core
    a[..., :3] = a[..., :3] + (np.array((235, 252, 255)) - a[..., :3]) * 0.95 * core
    glow = np.exp(-(r / 0.30) ** 2)[..., None]
    a[..., :3] = a[..., :3] + np.array(CYAN) * 0.35 * glow
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    shine = A.new(size, size)                                                    # glass over it: a crescent and two glints
    sx, sy = A.grid(shine)
    sx, sy = sx * 2 - 1, sy * 2 - 1
    sr = np.hypot(sx, sy)
    cres = np.exp(-((sr - 0.78) / 0.07) ** 2) * A.smooth(0.25, 0.9, (-sx + sy) / 1.414) * 215
    glint = (1 - A.smooth(0.055, 0.08, np.hypot(sx + 0.36, sy - 0.42))) * 255
    small = (1 - A.smooth(0.02, 0.035, np.hypot(sx + 0.20, sy - 0.52))) * 230
    im.alpha_composite(A.from_array(np.full((*sr.shape, 3), 255.0), np.maximum(np.maximum(cres, glint), small)))
    return im


def _stars(im, n, seed, colour=(255, 255, 255)):
    rng = np.random.default_rng(seed)
    d = ImageDraw.Draw(im)
    W, H = im.size
    for _ in range(n):
        sx, sy, sr = rng.uniform(0, W), rng.uniform(0, H * 0.8), rng.uniform(0.6, 2.2) * A.SS
        d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(*colour, int(rng.uniform(120, 255))))


def screen():
    """The display: what the camera sees (a ringed planet over a far horizon) under a readout in pink and ice."""
    w, h = 448, 256
    im = A.new(w, h)
    x, y = A.grid(im)
    sky = A.lerp((30, 12, 70), (8, 6, 34), A.smooth(0.15, 1.0, y))
    sky = sky + (np.array((255, 70, 150)) - sky) * (0.75 * np.exp(-((y - 0.16) / 0.13) ** 2))[..., None]      # a band of pink light on the horizon
    im = A.from_array(sky)
    _stars(im, 46, 11)
    W, H = im.size
    px, py, pr = 0.37, 0.60, 0.20                                                # the planet
    asp = w / h
    rr = np.hypot((x - px) * asp, y - py) / (pr * asp)
    lit = np.clip(0.55 + 0.75 * (-(x - px) * asp * 0.7 + (y - py) * 0.7) / (pr * asp), 0.0, 1.0)
    planet = A.lerp((60, 16, 110), (255, 130, 190), lit)
    planet = planet + (np.array((255, 214, 230)) - planet) * (0.35 * (np.sin((y - py) * 70 + (x - px) * 8) > 0.55))[..., None]   # its bands
    im.alpha_composite(A.from_array(planet, (1 - A.smooth(0.97, 1.0, rr)) * 255))
    rings = A.new(w, h)                                                          # its ring, in front
    d = ImageDraw.Draw(rings)
    for k, (rx, col, wd) in enumerate(((0.36, (*ICE, 230), 5), (0.315, (*CYAN, 200), 3), (0.285, (255, 255, 255, 150), 2))):
        box = ((px - rx) * W, (1 - py) * H - rx * W * 0.20, (px + rx) * W, (1 - py) * H + rx * W * 0.20)
        d.arc(box, 0, 180, fill=col, width=wd * A.SS)
        d.arc(box, 180, 215, fill=col, width=wd * A.SS)
        d.arc(box, 325, 360, fill=col, width=wd * A.SS)
    rings = rings.rotate(-14, center=(px * W, (1 - py) * H), resample=Image.BICUBIC)
    im.alpha_composite(rings)
    A.poly(im, [(0, 0), (0, 0.13), (0.14, 0.17), (0.30, 0.10), (0.46, 0.16), (0.62, 0.09), (0.80, 0.15), (1, 0.10), (1, 0)], (12, 6, 30, 255))   # the near ridge
    hud = A.new(w, h)                                                            # the readout
    for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                        # focus brackets round the planet
        cx_, cy_ = px + sx_ * 0.17, py + sy_ * 0.29
        A.line(hud, [(cx_, cy_ - sy_ * 0.10), (cx_, cy_), (cx_ - sx_ * 0.06, cy_)], (*ICE, 255), 0.007)
    A.line(hud, [(px - 0.03, py), (px + 0.03, py)], (*ICE, 220), 0.005)
    A.line(hud, [(px, py - 0.05), (px, py + 0.05)], (*ICE, 220), 0.005)
    for k, hg in enumerate((0.10, 0.16, 0.26, 0.36, 0.30, 0.44, 0.34, 0.22, 0.14, 0.08)):                       # a histogram, right
        A.rounded(hud, 0.705 + 0.025 * k, 0.50, 0.705 + 0.025 * k + 0.017, 0.50 + hg * 0.66, 0.003, (*HOTPINK, 255))
    A.line(hud, [(0.70, 0.47), (0.955, 0.47)], (*CREAM, 230), 0.005)
    A.text(hud, (w * 0.83, h * 0.66), "8K", 40, (*CREAM, 255))
    A.text(hud, (w * 0.83, h * 0.82), "ISO 51K", 19, (*ICE, 255))
    A.rounded(hud, 0.045, 0.80, 0.215, 0.93, 0.012, (*PINK, 255))                # the mode tab
    A.text(hud, (w * 0.13, h * 0.135), "NOVA", 20, (30, 8, 50, 255))
    A.disc(hud, 0.925, 0.865, 0.022, (255, 60, 90, 255))                         # recording
    A.line(hud, [(0.045, 0.07), (0.60, 0.07)], (*ICE, 120), 0.012)               # the charge bar
    A.line(hud, [(0.045, 0.07), (0.50, 0.07)], (*CYAN, 255), 0.012)
    A.over(im, A.blur(hud, 5))
    A.over(im, hud)
    a = np.asarray(im).astype(float)
    a[..., :3] *= (0.93 + 0.07 * (np.floor(y * h / 2) % 2))[..., None]
    return A.screen_gloss(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"), 0.14)


def holo(back=False):
    """The finder: a sheet of pink light carrying a target and its figures."""
    w, h = 320, 192
    im = A.new(w, h)
    x, y = A.grid(im)
    g = A.lerp((255, 70, 150), (255, 150, 204), A.smooth(0.0, 1.0, y))
    g = g * (0.90 + 0.10 * ((np.floor(x * 16) + np.floor(y * 10)) % 2))[..., None]                              # a faint chequer of cells
    im = A.from_array(g)
    marks = A.new(w, h)
    col = (*CREAM, 255) if not back else (255, 190, 220, 255)
    d = ImageDraw.Draw(marks)
    W, H = marks.size
    cx_, cy_ = 0.40 * W, 0.50 * H
    for rr, wd in ((0.36, 4), (0.24, 3), (0.10, 3)):
        d.ellipse((cx_ - rr * H, cy_ - rr * H, cx_ + rr * H, cy_ + rr * H), outline=col, width=wd * A.SS)
    A.line(marks, [(0.40 - 0.26, 0.5), (0.40 - 0.09, 0.5)], col, 0.008)
    A.line(marks, [(0.40 + 0.09, 0.5), (0.40 + 0.26, 0.5)], col, 0.008)
    A.line(marks, [(0.40, 0.5 - 0.42), (0.40, 0.5 - 0.15)], col, 0.008)
    A.line(marks, [(0.40, 0.5 + 0.15), (0.40, 0.5 + 0.42)], col, 0.008)
    for k, ln in enumerate((0.20, 0.14, 0.18, 0.10, 0.16)):                      # figures, right
        A.line(marks, [(0.72, 0.78 - 0.13 * k), (0.72 + ln, 0.78 - 0.13 * k)], col, 0.016)
    A.line(marks, [(0.05, 0.10), (0.05, 0.90)], col, 0.006)
    if back:
        marks = marks.transpose(Image.FLIP_LEFT_RIGHT)
    A.over(im, A.blur(marks, 4))
    A.over(im, marks)
    a = np.asarray(im).astype(float)
    edge = A.smooth(0.0, 0.07, np.minimum(np.minimum(x, 1 - x) * (w / h), np.minimum(y, 1 - y)))
    a[..., :3] = a[..., :3] + (255 - a[..., :3]) * (0.55 * (1 - edge))[..., None]                               # brighter at its edge, like a lit sheet
    if back:
        a[..., :3] *= 0.94
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def cells():
    """The charge in the grip: five cells of light in a dark slot, the lowest spent."""
    w, h = 96, 352
    im = A.from_array(np.full((h * A.SS, w * A.SS, 3), 1.0) * np.array((8, 14, 26)))
    glow = A.new(w, h)
    for k in range(5):
        col = (*CYAN, 255) if k else (40, 70, 96, 255)
        A.rounded(glow, 0.16, 0.045 + 0.19 * k, 0.84, 0.045 + 0.19 * k + 0.15, 0.05, col)
        if k:
            A.rounded(glow, 0.24, 0.045 + 0.19 * k + 0.085, 0.76, 0.045 + 0.19 * k + 0.125, 0.03, (*ICE, 255))
    A.over(im, A.blur(glow, 6))
    A.over(im, glow)
    return im


def sensor():
    """The strip across the crown: dark glass, a row of small lights, one of them awake."""
    w, h = 288, 72
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((6, 10, 26), (26, 40, 84), A.smooth(0.0, 1.0, y)))
    glow = A.new(w, h)
    for k in range(7):
        A.disc(glow, 0.14 + 0.12 * k, 0.5, 0.030 if k != 4 else 0.046, (*CYAN, 255) if k != 4 else (*HOTPINK, 255))
    A.over(im, A.blur(glow, 5))
    A.over(im, glow)
    return A.screen_gloss(im, 0.20)


def eye():
    """A small second eye beside the lens: a dark glass with one point of light."""
    im = A.lens(160, deep=(4, 6, 20), body=(16, 40, 110), bloom=(80, 200, 255), rim=(4, 6, 14), flare=(255, 110, 210), pupil=0.30, rings=(0.78,))
    x, y = A.grid(im)
    r = np.hypot(x * 2 - 1, y * 2 - 1)
    a = np.asarray(im).astype(float)
    a[..., :3] = a[..., :3] + (np.array(HOTPINK) - a[..., :3]) * (0.9 * np.exp(-(r / 0.14) ** 2))[..., None]
    a[..., 3] = (1 - A.smooth(0.96, 1.0, r)) * 255
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")


def lettering(string="NOVA", w=256, h=80, colour=(236, 244, 255)):
    im = A.new(w, h)
    A.text(im, (w * 0.5, h * 0.44), string, int(h * 0.74), (*colour, 255))
    A.line(im, [(0.08, 0.10), (0.70, 0.10)], (*CYAN, 255), 0.018)
    A.line(im, [(0.78, 0.10), (0.92, 0.10)], (*PINK, 255), 0.018)
    return im


def panel(w=256, h=256, notch=True):
    """Seams drawn on the shell: a fine dark line with a light one beside it, as a moulded panel has."""
    im = A.new(w, h)
    pts = [(0.06, 0.06), (0.94, 0.06), (0.94, 0.70), (0.76, 0.94), (0.06, 0.94), (0.06, 0.06)] if notch else [(0.06, 0.06), (0.94, 0.06), (0.94, 0.94), (0.06, 0.94), (0.06, 0.06)]
    lite = A.new(w, h)
    A.line(lite, [(px + 0.012, py - 0.012) for px, py in pts], (255, 255, 255, 190), 0.012)
    A.over(im, lite)
    A.line(im, pts, (70, 84, 112, 235), 0.014)
    for bx, by in ((0.16, 0.16), (0.84, 0.16), (0.16, 0.84)):                    # flush fasteners at its corners
        A.disc(im, bx, by, 0.030, (104, 118, 146, 255))
        A.disc(im, bx - 0.006, by + 0.006, 0.014, (214, 224, 240, 255))
    return im


def marks(far=False, w=384, h=128):
    """Markings on the visor's cheeks: three chevrons, the model's number, a fine pink line under them."""
    im = A.new(w, h)
    ink, gold = (58, 72, 100, 255), (250, 190, 20, 255)
    for k in range(3):
        x0 = (0.06 + 0.075 * k) if not far else (0.94 - 0.075 * k)
        s = 1 if not far else -1
        A.poly(im, [(x0, 0.30), (x0 + s * 0.035, 0.30), (x0 + s * 0.085, 0.56), (x0 + s * 0.035, 0.82), (x0, 0.82), (x0 + s * 0.05, 0.56)], gold)
    A.text(im, (w * (0.62 if not far else 0.38), h * 0.43), "NX-10", int(h * 0.50), ink)
    A.line(im, [(0.34, 0.14), (0.94, 0.14)] if not far else [(0.06, 0.14), (0.66, 0.14)], (*PINK, 255), 0.030)
    return im


def stripe(w=768, h=48):
    """A fine line across the back above the display: pink, a yellow stop, then ice."""
    im = A.new(w, h)
    A.line(im, [(0.02, 0.5), (0.34, 0.5)], (*PINK, 255), 0.30)
    A.line(im, [(0.37, 0.5), (0.40, 0.5)], (250, 190, 20, 255), 0.30)
    A.line(im, [(0.43, 0.5), (0.98, 0.5)], (96, 190, 232, 255), 0.12)
    return im


def deck(w=384, h=192):
    """The visor's top: a service panel drawn in light lines on the slate, a grille of slots, two small lights."""
    im = A.new(w, h)
    edge, lite = (120, 168, 204, 255), (14, 20, 32, 255)
    A.line(im, [(0.04, 0.10), (0.96, 0.10), (0.96, 0.90), (0.04, 0.90), (0.04, 0.10)], lite, 0.022)
    A.line(im, [(0.05, 0.085), (0.95, 0.085)], edge, 0.010)
    for k in range(6):
        A.rounded(im, 0.14 + 0.085 * k, 0.28, 0.14 + 0.085 * k + 0.045, 0.72, 0.02, (8, 12, 22, 255))
        A.line(im, [(0.14 + 0.085 * k + 0.052, 0.30), (0.14 + 0.085 * k + 0.052, 0.70)], (96, 132, 168, 255), 0.008)
    glow = A.new(w, h)
    A.disc(glow, 0.80, 0.62, 0.035, (*CYAN, 255))
    A.disc(glow, 0.80, 0.38, 0.035, (*PINK, 255))
    A.over(im, A.blur(glow, 4))
    A.over(im, glow)
    return im


def vent():
    """Slots in the far side with light behind them."""
    w, h = 160, 256
    im = A.new(w, h)
    glow = A.new(w, h)
    for k in range(5):
        A.rounded(im, 0.12, 0.10 + 0.17 * k, 0.88, 0.10 + 0.17 * k + 0.10, 0.05, (10, 16, 30, 255))
        A.rounded(glow, 0.18, 0.10 + 0.17 * k + 0.012, 0.82, 0.10 + 0.17 * k + 0.045, 0.02, (*CYAN, 255))
    A.over(im, A.blur(glow, 3))
    A.over(im, glow)
    return im


def dial():
    """The control on the back: a dark wheel, an arc of light showing where it is set, a pink marker."""
    size = 192
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = np.hypot(x, y)
    c = A.lerp((20, 28, 44), (52, 66, 92), A.smooth(-1.0, 1.0, y))
    c = A.lerp(c, (8, 12, 22), A.smooth(0.46, 0.50, r) * (1 - A.smooth(0.74, 0.78, r)))
    ang = np.degrees(np.arctan2(y, x)) % 360
    arc = np.exp(-((r - 0.62) / 0.07) ** 2) * ((ang > 20) & (ang < 250))
    c = c + (np.array(ICE) - c) * np.clip(arc, 0, 1)[..., None]
    c = c + (np.array(CYAN)) * 0.25 * np.exp(-((r - 0.62) / 0.16) ** 2)[..., None] * ((ang > 20) & (ang < 250))[..., None]
    mark = np.exp(-(np.hypot(x - 0.62 * math.cos(math.radians(20)), y - 0.62 * math.sin(math.radians(20))) / 0.09) ** 2)
    c = c + (np.array(PINK) - c) * np.clip(mark * 1.4, 0, 1)[..., None]
    c = c + (255 - c) * (0.35 * np.exp(-(np.hypot(x + 0.14, y - 0.16) / 0.20) ** 2))[..., None]
    return A.from_array(c, (1 - A.smooth(0.95, 1.0, r)) * 255)


if __name__ == "__main__":
    A.atlas(T, {(0, 3): ((150, 164, 200), (246, 249, 255)),    # SHELL  white ceramic, cool in its shadow
                (2, 3): ((14, 22, 34), (62, 84, 104)),         # DARK   the chassis: a blue slate
                (2, 2): ((0, 190, 255), (120, 240, 255)),      # SKY    light: every lit seam, ring and cell
                (3, 2): ((214, 30, 120), (255, 150, 204)),     # MAGENTA the finder and what the displays draw in
                (0, 1): ((232, 150, 0), (255, 214, 40)),       # YELLOW frames, in the pack's manner
                (7, 2): ((84, 96, 116), (206, 216, 232)),      # STEEL  bare metal
                (1, 1): ((206, 92, 10), (255, 170, 50)),       # (1,1)  orange collars
                (6, 2): ((4, 8, 24), (24, 40, 92)),            # (6,2)  dark glass
                (5, 3): ((8, 10, 16), (44, 52, 66))})          # RUBBER
    A.save(T, "lens", lens())
    A.save(T, "screen", screen())
    A.save(T, "holo", holo())
    A.save(T, "holo-back", holo(True))
    A.save(T, "cells", cells())
    A.save(T, "sensor", sensor())
    A.save(T, "eye", eye())
    A.save(T, "lettering", lettering())
    A.save(T, "panel", panel())
    A.save(T, "panel-plain", panel(notch=False))
    A.save(T, "vent", vent())
    A.save(T, "dial", dial())
    A.save(T, "mode", dial())
    A.save(T, "marks", marks())
    A.save(T, "marks-far", marks(True))
    A.save(T, "stripe", stripe())
    A.save(T, "deck", deck())
