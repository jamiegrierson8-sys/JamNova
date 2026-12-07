# /// script
# dependencies = ["pillow"]
# ///
"""Paint the atlases of the cameras' fourth collection (C46): one 1024 x 1024 atlas a tier.

    uv run pipeline/blender/builds/camera_tiers_v4_atlas.py

Each is the approved desk setup's atlas (read, never rewritten) in the same layout, with
  - the cells every tier shares repainted as in the desk collection (walnut, pine, gold),
  - six theme cells a tier, T1..T6 = (2, 1) (3, 1) (4, 1) (2, 2) (3, 2) (4, 2), painted in that tier's colours,
  - that tier's display content painted into the lower half of row 0, in four stretches of 256 x 128 px
    (S1..S4), which no part uses as a swatch. "Use painted textures for display content rather than geometry."
"""
import math
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SRC = os.path.join(ROOT, "assets", "textures", "desk-setup-v4", "desk-setup-v4-atlas.png")
OUT = os.path.join(ROOT, "assets", "textures", "camera-tiers-v4", "camera-tier-{:02d}-v4-atlas.png")
SIZE, SS = 1024, 4
TEMPLATE = (6, 1)                                # red: a saturated swatch with the family's highlight band
SHARED = {(3, 3): ((38, 22, 16), (116, 74, 48)), (7, 3): ((150, 110, 64), (238, 202, 148)), (0, 1): ((120, 76, 10), (255, 214, 92))}
T1, T2, T3, T4, T5, T6 = (2, 1), (3, 1), (4, 1), (2, 2), (3, 2), (4, 2)
THEME = {
    1: {T1: ((206, 128, 8), (255, 206, 56)), T2: ((176, 44, 16), (250, 110, 44)), T3: ((30, 32, 40), (92, 96, 110))},
    2: {T1: ((104, 110, 126), (208, 213, 226)), T2: ((34, 96, 190), (110, 190, 255)), T3: ((52, 56, 68), (128, 134, 150))},
    3: {T1: ((92, 54, 36), (170, 112, 78)), T2: ((196, 40, 36), (246, 92, 76)), T3: ((216, 140, 20), (255, 204, 70)), T4: ((34, 100, 190), (96, 170, 246)),
        T5: ((44, 140, 84), (110, 210, 140)), T6: ((226, 214, 190), (255, 250, 238))},
    4: {T1: ((112, 120, 138), (206, 214, 230)), T2: ((16, 150, 214), (150, 250, 255)), T3: ((34, 38, 50), (98, 104, 122)), T4: ((200, 208, 224), (252, 254, 255))},
    5: {T1: ((14, 54, 146), (58, 128, 236)), T2: ((40, 140, 214), (146, 224, 255)), T3: ((214, 70, 52), (255, 150, 112)), T4: ((176, 226, 246), (246, 253, 255)),
        T5: ((8, 26, 84), (30, 70, 152)), T6: ((20, 110, 190), (120, 220, 250))},
    6: {T1: ((96, 52, 28), (172, 104, 62)), T2: ((46, 24, 14), (104, 60, 36)), T3: ((184, 132, 72), (240, 200, 130)), T4: ((232, 206, 160), (255, 248, 226)),
        T5: ((214, 90, 136), (255, 170, 204)), T6: ((150, 12, 24), (236, 52, 56))},
    7: {T1: ((176, 166, 146), (246, 240, 222)), T2: ((132, 44, 228), (218, 156, 255)), T3: ((24, 20, 34), (74, 66, 96)), T4: ((54, 26, 104), (122, 72, 194)),
        T5: ((110, 104, 96), (176, 168, 154))},
    8: {T1: ((124, 14, 28), (222, 50, 60)), T2: ((12, 12, 16), (60, 60, 74)), T3: ((26, 64, 196), (104, 164, 255)), T4: ((206, 152, 36), (255, 238, 150)),
        T5: ((86, 10, 22), (150, 28, 40))},
    9: {T1: ((142, 36, 228), (226, 140, 255)), T2: ((16, 160, 220), (150, 250, 255)), T3: ((24, 22, 38), (80, 76, 108)), T4: ((214, 36, 176), (255, 140, 232)),
        T5: ((44, 40, 66), (118, 112, 150))},
    10: {T1: ((226, 62, 8), (255, 190, 48)), T2: ((255, 160, 26), (255, 242, 150)), T3: ((16, 14, 22), (66, 60, 82)), T4: ((140, 20, 8), (232, 70, 18)),
         T5: ((236, 104, 16), (255, 204, 92)), T6: ((40, 34, 48), (104, 94, 120))},
}
STRETCH = {"S1": (0, 896, 256, 128), "S2": (256, 896, 256, 128), "S3": (512, 896, 256, 128), "S4": (768, 896, 256, 128)}


def region(key):
    """The stretch as (u0, v0, u1, v1)."""
    x, y, w, h = STRETCH[key]
    return x / SIZE, 1 - (y + h) / SIZE, (x + w) / SIZE, 1 - y / SIZE


def mix(a, b, t):
    return tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3))


class Canvas:
    """A stretch being painted, supersampled; coordinates are shares of its width and height (y down)."""

    def __init__(self, w, h):
        self.w, self.h = w * SS, h * SS
        self.im = Image.new("RGB", (self.w, self.h))
        self.d = ImageDraw.Draw(self.im)

    def pt(self, x, y):
        return x * self.w, y * self.h

    def fall(self, top, bottom):
        for j in range(self.h):
            self.d.line([(0, j), (self.w, j)], fill=mix(top, bottom, j / (self.h - 1)))

    def rect(self, x0, y0, x1, y1, colour, r=0.0):
        self.d.rounded_rectangle([self.pt(x0, y0), self.pt(x1, y1)], radius=r * self.h, fill=colour)

    def disc(self, x, y, r, colour):
        (px, py), rr = self.pt(x, y), r * self.h
        self.d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=colour)

    def ring(self, x, y, r, t, colour, a0=0, a1=360):
        (px, py), rr = self.pt(x, y), r * self.h
        self.d.arc([px - rr, py - rr, px + rr, py + rr], a0, a1, fill=colour, width=max(1, round(t * self.h)))

    def poly(self, pts, colour):
        self.d.polygon([self.pt(x, y) for x, y in pts], fill=colour)

    def line(self, pts, colour, t):
        self.d.line([self.pt(x, y) for x, y in pts], fill=colour, width=max(1, round(t * self.h)), joint="curve")

    def brackets(self, colour, m=0.10, a=0.16, t=0.035):
        for x, sx in ((m, 1), (1 - m, -1)):
            for y, sy in ((m * 1.6, 1), (1 - m * 1.6, -1)):
                self.line([(x + sx * a * 0.5, y), (x, y), (x, y + sy * a)], colour, t)

    def done(self):
        return self.im.resize((self.w // SS, self.h // SS), Image.LANCZOS)


# --------------------------------------------------------------------------- what the displays show
def landscape(c, sky0, sky1, sun, far, near, sx=0.66, sy=0.42):
    c.fall(sky0, sky1)
    c.disc(sx, sy, 0.17, sun)
    c.poly([(0.0, 1.0), (0.0, 0.74), (0.20, 0.50), (0.36, 0.66), (0.52, 0.44), (0.74, 0.72), (1.0, 0.58), (1.0, 1.0)], far)
    c.poly([(0.0, 1.0), (0.0, 0.86), (0.30, 0.74), (0.56, 0.88), (0.80, 0.78), (1.0, 0.84), (1.0, 1.0)], near)


def lcd(c):
    """A compact's rear screen: the picture being framed, guides, a battery, a count."""
    landscape(c, (88, 170, 240), (196, 226, 250), (255, 240, 170), (70, 120, 150), (60, 150, 96))
    c.brackets((250, 250, 250))
    c.rect(0.80, 0.10, 0.93, 0.22, (250, 250, 250), 0.03)
    c.rect(0.815, 0.125, 0.89, 0.195, (80, 200, 110), 0.01)
    c.disc(0.10, 0.16, 0.05, (240, 70, 60))


def photo(c):
    """The print leaving the instant camera: a sunset over hills."""
    landscape(c, (86, 60, 150), (255, 150, 90), (255, 232, 150), (120, 60, 110), (56, 34, 78), sx=0.58, sy=0.50)


def counter(c):
    """The disposable's frame counter: a number wheel behind a window."""
    c.fall((238, 234, 220), (206, 200, 184))
    for k, x in enumerate((0.22, 0.50, 0.78)):
        c.rect(x - 0.035, 0.30, x + 0.035, 0.70, (40, 40, 48) if k == 1 else (150, 146, 136), 0.02)
    c.poly([(0.44, 0.92), (0.56, 0.92), (0.50, 0.78)], (220, 60, 40))


def hud(c, bg0, bg1, a, b, dim):
    """A technical readout: a target ring, level bars, a waveform."""
    c.fall(bg0, bg1)
    c.ring(0.30, 0.50, 0.30, 0.045, a)
    c.ring(0.30, 0.50, 0.18, 0.03, dim)
    c.ring(0.30, 0.50, 0.30, 0.09, b, 200, 290)
    c.disc(0.30, 0.50, 0.05, a)
    for k in range(9):
        s = 0.20 + 0.60 * abs(math.sin(k * 1.31 + 0.5))
        c.rect(0.56 + 0.045 * k, 0.62 - 0.40 * s, 0.585 + 0.045 * k, 0.62, a if k % 3 else b, 0.01)
    c.rect(0.56, 0.72, 0.95, 0.775, dim, 0.02)
    c.rect(0.56, 0.72, 0.82, 0.775, a, 0.02)
    c.rect(0.56, 0.84, 0.74, 0.895, dim, 0.02)


def play(c, bg0, bg1, a, b, dim):
    """A playback monitor: a play mark in a frame, a timeline under it."""
    c.fall(bg0, bg1)
    c.rect(0.06, 0.10, 0.94, 0.72, dim, 0.06)
    c.rect(0.08, 0.13, 0.92, 0.69, bg1, 0.05)
    c.disc(0.50, 0.41, 0.24, dim)
    c.poly([(0.455, 0.25), (0.455, 0.57), (0.59, 0.41)], a)
    c.rect(0.06, 0.82, 0.94, 0.88, dim, 0.02)
    c.rect(0.06, 0.82, 0.52, 0.88, b, 0.02)
    c.disc(0.52, 0.85, 0.06, a)


def waves(c):
    """The diving camera's gauge: depth as water rising in a tank, two waves, bubbles."""
    c.fall((10, 34, 96), (6, 18, 56))
    pts = [(x / 20, 0.52 + 0.07 * math.sin(x * 0.9)) for x in range(21)]
    c.poly(pts + [(1.0, 1.0), (0.0, 1.0)], (40, 150, 226))
    pts = [(x / 20, 0.68 + 0.05 * math.sin(x * 1.1 + 1.0)) for x in range(21)]
    c.poly(pts + [(1.0, 1.0), (0.0, 1.0)], (110, 214, 250))
    for x, y, r in ((0.16, 0.26, 0.06), (0.30, 0.14, 0.04), (0.74, 0.30, 0.07), (0.86, 0.16, 0.045)):
        c.ring(x, y, r, 0.025, (176, 232, 252))
    c.rect(0.44, 0.10, 0.56, 0.40, (246, 250, 255), 0.03)


def meter(c, bg0, bg1, a, b, dim, mark):
    """An exposure monitor: a row of level bars, a record lamp, the tier's mark."""
    c.fall(bg0, bg1)
    for k in range(12):
        s = 0.25 + 0.70 * abs(math.sin(k * 0.83 + 1.2))
        c.rect(0.07 + 0.048 * k, 0.86 - 0.52 * s, 0.10 + 0.048 * k, 0.86, a if s < 0.75 else b, 0.01)
    c.disc(0.88, 0.20, 0.07, b)
    mark(c, 0.80, 0.60, a)


def crown_mark(c, x, y, colour):
    c.poly([(x - 0.11, y + 0.14), (x - 0.13, y - 0.10), (x - 0.06, y + 0.02), (x, y - 0.16), (x + 0.06, y + 0.02), (x + 0.13, y - 0.10), (x + 0.11, y + 0.14)], colour)


def flame_mark(c, x, y, colour):
    c.poly([(x, y - 0.24), (x + 0.10, y - 0.02), (x + 0.07, y + 0.16), (x - 0.07, y + 0.16), (x - 0.11, y + 0.0), (x - 0.04, y - 0.08)], colour)


def skull_mark(c, x, y, colour):
    c.disc(x, y - 0.04, 0.13, colour)
    c.rect(x - 0.05, y + 0.02, x + 0.05, y + 0.17, colour, 0.02)


CYAN = dict(bg0=(8, 26, 46), bg1=(4, 8, 20), a=(96, 240, 255), b=(246, 252, 255), dim=(22, 70, 104))
NEON = dict(bg0=(26, 10, 52), bg1=(8, 4, 22), a=(96, 240, 255), b=(232, 110, 255), dim=(70, 36, 130))
BONE = dict(bg0=(28, 14, 52), bg1=(8, 4, 20), a=(206, 150, 255), b=(246, 240, 222), dim=(72, 40, 128))
ROYAL = dict(bg0=(30, 22, 12), bg1=(8, 6, 6), a=(250, 204, 96), b=(236, 60, 60), dim=(96, 72, 30))
LAVA = dict(bg0=(52, 12, 6), bg1=(12, 4, 4), a=(255, 150, 34), b=(255, 232, 130), dim=(120, 36, 12))
SHOWS = {
    1: {"S1": counter},
    2: {"S1": lcd},
    3: {"S1": photo},
    4: {"S1": lambda c: hud(c, **CYAN), "S2": lambda c: play(c, **CYAN)},
    5: {"S1": waves},
    7: {"S1": lambda c: meter(c, mark=skull_mark, **BONE)},
    8: {"S1": lambda c: meter(c, mark=crown_mark, **ROYAL)},
    9: {"S1": lambda c: play(c, **NEON), "S2": lambda c: hud(c, **NEON)},
    10: {"S1": lambda c: meter(c, mark=flame_mark, **LAVA)},
}


def box(cell):
    w, h = SIZE // 8, SIZE // 4
    return cell[0] * w, SIZE - (cell[1] + 1) * h, w, h      # image rows run down, atlas rows up


def repaint(im, share, cell, dark, light):
    px = im.load()
    x0, y0, w, h = box(cell)
    for j in range(h):
        colour = mix(dark, light, share[j])
        for i in range(w):
            px[x0 + i, y0 + j] = colour


def main():
    base = Image.open(SRC).convert("RGB")
    bp = base.load()
    x0, y0, w, h = box(TEMPLATE)
    luma = [0.2126 * bp[x0 + w // 2, y0 + j][0] + 0.7152 * bp[x0 + w // 2, y0 + j][1] + 0.0722 * bp[x0 + w // 2, y0 + j][2] for j in range(h)]
    share = [(v - min(luma)) / (max(luma) - min(luma)) for v in luma]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for tier, cells in THEME.items():
        im = base.copy()
        for cell, (dark, light) in {**SHARED, **cells}.items():
            repaint(im, share, cell, dark, light)
        for key, show in SHOWS.get(tier, {}).items():
            x, y, pw, ph = STRETCH[key]
            c = Canvas(pw, ph)
            show(c)
            im.paste(c.done(), (x, y))
        im.save(OUT.format(tier))
    print("painted", len(THEME), "atlases ->", os.path.dirname(OUT))


if __name__ == "__main__":
    main()
