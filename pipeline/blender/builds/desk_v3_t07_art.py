# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 7, the elite battlestation: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t07_art.py
"""
import math

import numpy as np

import desk_v3_artlib as A
import pc_v3_artlib as PA              # (side_panel is not passed on by the desks' artlib)

T = 7
CYAN, VIOLET, MAGENTA = (40, 228, 255), (150, 92, 255), (255, 60, 200)
INK, PANEL = (10, 10, 22), (20, 20, 44)


def main(w=680, h=290):
    """The wide middle screen: a game in play, dusk over a far range, the interface in cyan and magenta."""
    im = A.game(w, h, sky=((255, 104, 196), (34, 26, 112)), sun=(255, 232, 150), far=(112, 60, 204), near=(44, 34, 124), ground=(20, 16, 56),
                hud=CYAN, accent=MAGENTA)
    return im


def tactical(w=420, h=270):
    """The right screen: a map. A grid, a coast of land, a route, a sweeping radar and its pings."""
    im = A.ui(w, h, (22, 20, 58), (10, 10, 26))
    for i in range(1, 12):
        A.line(im, [(i / 12, 0.0), (i / 12, 1.0)], (60, 64, 120, 90), 0.0025)
    for j in range(1, 8):
        A.line(im, [(0.0, j / 8), (1.0, j / 8)], (60, 64, 120, 90), 0.0025)
    A.poly(im, [(0.0, 0.0), (0.0, 0.52), (0.14, 0.60), (0.26, 0.46), (0.40, 0.50), (0.52, 0.30), (0.50, 0.12), (0.66, 0.0)], (60, 46, 150, 255))
    A.poly(im, [(0.0, 0.0), (0.0, 0.36), (0.12, 0.42), (0.22, 0.30), (0.34, 0.32), (0.40, 0.16), (0.44, 0.0)], (92, 66, 200, 255))
    A.poly(im, [(0.70, 1.0), (0.74, 0.80), (0.88, 0.72), (1.0, 0.78), (1.0, 1.0)], (60, 46, 150, 255))
    A.line(im, [(0.10, 0.20), (0.30, 0.40), (0.46, 0.44), (0.62, 0.62), (0.80, 0.58)], A.rgba(CYAN), 0.007)
    for x, y in ((0.10, 0.20), (0.46, 0.44), (0.80, 0.58)):
        A.disc(im, x, y, 0.016, A.rgba((255, 255, 255)))
        A.disc(im, x, y, 0.010, A.rgba(CYAN))
    cx, cy, r = 0.72, 0.36, 0.20
    A.disc(im, cx, cy, r, (10, 10, 30, 200))
    for k in (1.0, 0.66, 0.33):
        W, H = im.size
        from PIL import ImageDraw
        ImageDraw.Draw(im).ellipse(((cx - r * k) * W, (1 - cy) * H - r * k * W, (cx + r * k) * W, (1 - cy) * H + r * k * W), outline=A.rgba(MAGENTA, 200), width=3)
    sweep = A.new(w, h)
    A.poly(sweep, [(cx, cy)] + [(cx + r * math.cos(a), cy + r * math.sin(a) * w / h) for a in np.linspace(0.3, 1.2, 8)], A.rgba(MAGENTA, 110))
    A.over(im, sweep)
    for x, y in ((0.78, 0.44), (0.66, 0.30), (0.80, 0.24)):
        A.disc(im, x, y, 0.010, A.rgba((255, 230, 250)))
    A.window(im, 0.03, 0.80, 0.34, 0.95, fill=PANEL)
    A.lines(im, 0.05, 0.82, 0.32, 0.93, 2, colours=(CYAN, MAGENTA, (220, 220, 240)), width=0.012, seed=5, indent=False)
    return A.screen_done(im)


def system(w=620, h=200):
    """The top screen: the machine's readings. Three ring gauges, a spectrum, a line of load."""
    im = A.ui(w, h, (28, 22, 70), (12, 10, 30))
    A.window(im, 0.015, 0.08, 0.36, 0.92, fill=PANEL, r=0.008)
    for i, (c, s) in enumerate(((CYAN, 0.72), (VIOLET, 0.55), (MAGENTA, 0.84))):
        A.donut(im, 0.075 + i * 0.112, 0.56, 0.042, colours=(c, (48, 46, 84)), shares=(s, 1 - s), hole=0.62, back=PANEL)
        A.line(im, [(0.045 + i * 0.112, 0.20), (0.105 + i * 0.112, 0.20)], A.rgba(c), 0.008)
    A.window(im, 0.375, 0.08, 0.985, 0.92, fill=PANEL, r=0.008)
    n = 34
    for i in range(n):
        v = 0.18 + 0.82 * abs(math.sin(i * 0.45) * math.sin(i * 0.13 + 0.8))
        c = A.blend(A.blend(CYAN, VIOLET, min(1.0, 2 * i / n)), MAGENTA, max(0.0, 2 * i / n - 1))
        x0 = 0.395 + i * 0.57 / n
        A.rounded(im, x0, 0.16, x0 + 0.57 / n * 0.62, 0.16 + 0.62 * v, 0.002, A.rgba(c))
    return A.screen_done(im)


def console(w=200, h=120):
    im = A.ui(w, h, (26, 20, 64), (10, 10, 26))
    A.wave(im, 0.06, 0.16, 0.94, 0.84, colour=CYAN, n=26, seed=3)
    return A.screen_done(im, gloss=0.12, vignette=0.2)


def macro(w=288, h=208):
    """The console's macro keys: a dark field, four by three keys lit in the sweep's colours."""
    im = A.ui(w, h, (16, 16, 24), (8, 8, 14))
    cols, rows = 4, 3
    for j in range(rows):
        for i in range(cols):
            t = (i + (rows - 1 - j) * 0.6) / (cols + 1.2)
            c = A.blend(A.blend(CYAN, VIOLET, min(1.0, 2 * t)), MAGENTA, max(0.0, 2 * t - 1))
            x0, y0 = 0.04 + i * 0.235, 0.06 + j * 0.305
            A.rounded(im, x0, y0, x0 + 0.20, y0 + 0.25, 0.03, A.rgba(A.shade(c, 0.55)))
            A.rounded(im, x0 + 0.015, y0 + 0.05, x0 + 0.185, y0 + 0.235, 0.025, A.rgba(c))
            A.line(im, [(x0 + 0.07, y0 + 0.14), (x0 + 0.13, y0 + 0.14)], (255, 255, 255, 200), 0.014)
    return im


def mat(w=560, h=176):
    """The desk mat: near black, a faint honeycomb, our pulse mark at one end, a slanted band of the sweep."""
    im = A.hexmesh(w, h, cell=0.030, web=(30, 31, 44), hole=(17, 17, 25), wall=0.16)
    x, y = A.grid(im)
    a = np.asarray(im).astype(float)
    band = np.exp(-(((x * w / h - y * 0.9) - 2.55) / 0.10) ** 2) + 0.6 * np.exp(-(((x * w / h - y * 0.9) - 2.82) / 0.04) ** 2)
    t = np.clip(y, 0, 1)
    col = A.lerp(np.array(MAGENTA, float), np.array(CYAN, float), t)
    a[..., :3] += (col - a[..., :3]) * (0.55 * band)[..., None]
    im = A.from_array(a[..., :3])
    mark = C_mark(110, (86, 80, 150))
    A.paste(im, mark, 0.10, 0.5, 0.11)
    return im


def C_mark(size, colour):
    return A.zigzag_mark(size, colour)


def pad(w=192, h=124):
    """What is on the controller's face: a cross, four buttons, two small ones, a lit bar. Clear elsewhere."""
    im = A.new(w, h)
    A.rounded(im, 0.20, 0.62, 0.32, 0.70, 0.01, (40, 42, 56, 255))
    A.rounded(im, 0.24, 0.52, 0.28, 0.80, 0.01, (40, 42, 56, 255))
    for (x, y), c in zip(((0.74, 0.78), (0.80, 0.66), (0.68, 0.66), (0.74, 0.54)), (CYAN, MAGENTA, VIOLET, (255, 214, 90))):
        A.disc(im, x, y, 0.030, A.rgba(c))
    A.rounded(im, 0.42, 0.74, 0.47, 0.78, 0.006, (40, 42, 56, 255))
    A.rounded(im, 0.53, 0.74, 0.58, 0.78, 0.006, (40, 42, 56, 255))
    A.rounded(im, 0.40, 0.86, 0.60, 0.90, 0.008, A.rgba(CYAN))
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((0, 168, 232), (130, 246, 255)),         # GLOW   cyan, the main wing's light
                "X1": ((216, 26, 168), (255, 132, 236)),        # GLOW2  magenta, the return's light
                "X2": ((92, 48, 220), (184, 144, 255)),         # VIOLET where the two meet
                "X3": ((14, 14, 20), (48, 48, 62)),             # PAD    wrist rest, ear cushions
                "X4": ((50, 56, 76), (132, 142, 168)),          # ARMOUR the lighter plates
                "X5": ((15, 16, 22), (46, 48, 60)),             # TOPBLACK the top's matt black
                "X6": ((170, 176, 196), (250, 250, 255))})      # PADWHITE the controller
    fan_m = A.fan(256, ring=(MAGENTA, VIOLET), blade=((40, 18, 60), (255, 170, 240)))
    fan_c = A.fan(256, ring=(VIOLET, CYAN), blade=((20, 26, 66), (176, 224, 255)), turn=25)
    A.save(T, "main", main())
    A.save(T, "left", A.dash(430, 280, bg=((28, 24, 70), (12, 10, 30)), a=CYAN, b=MAGENTA, c=VIOLET, panel=PANEL, seed=4))
    A.save(T, "right", tactical())
    A.save(T, "top", system())
    A.save(T, "con", console())
    A.save(T, "macro", macro())
    A.save(T, "keys", A.keys(680, 204, layout="full", cap=((16, 16, 24), (40, 42, 58)), gap=(6, 6, 10), legend=(214, 240, 255), glow=[CYAN, VIOLET, MAGENTA],
                             accent=(70, 60, 130), accents=[(0, 0), (3, 12), (4, 13), (5, 9), (5, 10), (5, 11)], lit_legends=True))
    A.save(T, "kbglow", A.sweep(256, 64, [CYAN, VIOLET, MAGENTA]))
    A.save(T, "mat", mat())
    A.save(T, "pad", pad())
    A.save(T, "vent-cab", A.behind_mesh(360, 430, [(fan_m, 0.5, 0.71, 0.74), (fan_c, 0.5, 0.27, 0.74)], cell=0.055))
    A.save(T, "vent-top", A.hexmesh(232, 180, cell=0.085, lights=[(0.3, 0.5, 0.34, VIOLET, 0.95), (0.75, 0.5, 0.30, MAGENTA, 0.95)]))
    A.save(T, "vent-skirt", A.hexmesh(880, 160, cell=0.022, lights=[(0.14, 0.5, 0.16, CYAN, 0.95), (0.38, 0.5, 0.16, VIOLET, 0.95), (0.62, 0.5, 0.16, VIOLET, 0.95),
                                                                     (0.86, 0.5, 0.16, MAGENTA, 0.95)]))
    A.save(T, "vent-back", A.hexmesh(520, 160, cell=0.036, lights=[(0.25, 0.5, 0.26, VIOLET, 0.8), (0.75, 0.5, 0.26, VIOLET, 0.8)]))
    A.save(T, "bar", A.hexmesh(520, 56, cell=0.016, web=(34, 36, 48), lights=[(0.2, 0.5, 0.2, CYAN, 0.5), (0.5, 0.5, 0.2, VIOLET, 0.5), (0.8, 0.5, 0.2, MAGENTA, 0.5)]))
    A.save(T, "side", PA.side_panel(344, 468, vent=(0.16, 0.14, 0.84, 0.50, A.hexmesh(232, 168, cell=0.07, lights=[(0.5, 0.5, 0.4, MAGENTA, 0.6)]))))
