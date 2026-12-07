# /// script
# dependencies = ["pillow"]
# ///
"""Paint the nine atlases of the desk tiers (C43): one per new tier, each the approved desk setup's atlas
(read, never rewritten) with three swatches every tier shares repainted, a few per-tier swatches, and that
tier's monitor screens painted in (C42/C43: "Use painted textures for monitor screen content instead of
geometry"). Layout and sizes of the screens: `desk_tiers_layout.py`.

    uv run pipeline/blender/builds/desk_tiers_atlas.py

    every tier   (3, 3) -> WALNUT   (7, 3) -> PINE   (0, 1) -> GOLD
    tier 8       (7, 1) -> green leather
    tier 9       (7, 1) -> cyan; the spectrum strip runs cyan to violet
    tier 10      (6, 1) -> lava; (0, 3) -> obsidian; the spectrum strip runs red to yellow

Screens are drawn in shares of their own width and height, four times oversize, and scaled down. Flat
shapes, rounded corners, no painted glints.
"""
import math
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import desk_tiers_layout as layout  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SRC = os.path.join(ROOT, "assets", "textures", "desk-setup-v4", "desk-setup-v4-atlas.png")
OUT = os.path.join(ROOT, "assets", "textures", "desk-tiers", "desk-tier-{:02d}-atlas.png")
SS = 4
TEMPLATE = (6, 1)                                # red: a saturated swatch with the family's highlight band
SHARED = {(3, 3): ((38, 22, 16), (116, 74, 48)), (7, 3): ((150, 110, 64), (238, 202, 148)), (0, 1): ((112, 72, 12), (255, 216, 100))}
OWN = {8: {(7, 1): ((14, 40, 32), (56, 110, 88))},
       9: {(7, 1): ((0, 66, 92), (100, 240, 255))},
       10: {(6, 1): ((112, 14, 0), (255, 172, 44)), (0, 3): ((12, 10, 18), (72, 58, 88))}}
SPECTRUM = {9: ((60, 240, 255), (90, 140, 255), (190, 90, 255)), 10: ((255, 60, 16), (255, 146, 28), (255, 222, 96))}

DUSK = dict(bg0=(36, 32, 78), bg1=(13, 13, 34), card=(43, 40, 92), bar=(56, 52, 112), track=(66, 60, 132), a1=(158, 126, 248),
            a2=(84, 202, 208), a3=(238, 98, 198), white=(236, 238, 250), dim=(130, 132, 192), warn=(250, 128, 150))
PAPER = dict(bg0=(234, 238, 246), bg1=(214, 220, 236), card=(255, 255, 255), bar=(52, 60, 86), track=(204, 210, 226), a1=(72, 120, 230),
             a2=(60, 180, 150), a3=(240, 150, 60), white=(74, 82, 108), dim=(160, 168, 190), warn=(230, 90, 90))
GOLD = dict(bg0=(28, 23, 18), bg1=(10, 8, 8), card=(46, 37, 28), bar=(62, 50, 36), track=(84, 68, 46), a1=(236, 190, 92),
            a2=(240, 232, 210), a3=(96, 190, 140), white=(246, 238, 218), dim=(150, 128, 96), warn=(214, 88, 76))
CYBER = dict(bg0=(8, 22, 40), bg1=(4, 6, 16), card=(12, 36, 60), bar=(16, 50, 80), track=(22, 62, 96), a1=(80, 236, 255),
             a2=(170, 110, 255), a3=(240, 90, 220), white=(220, 250, 255), dim=(70, 132, 172), warn=(255, 96, 150))
LAVA = dict(bg0=(44, 11, 6), bg1=(10, 4, 4), card=(66, 20, 10), bar=(90, 28, 12), track=(112, 38, 14), a1=(255, 140, 30),
            a2=(255, 214, 90), a3=(230, 50, 30), white=(255, 236, 210), dim=(176, 92, 60), warn=(255, 80, 40), emblem="flame")
THEME = {1: DUSK, 2: PAPER, 3: DUSK, 5: DUSK, 6: DUSK, 7: DUSK, 8: GOLD, 9: CYBER, 10: LAVA}


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    """A screen, or a part of one: x runs right and y down, both 0 to 1; radii and widths are shares of the screen's height."""

    def __init__(self, pw, ph, P, parent=None, box=None):
        if parent is None:
            self.im = Image.new("RGB", (pw * SS, ph * SS))
            self.d = ImageDraw.Draw(self.im)
            self.box, self.unit = (0, 0, pw * SS, ph * SS), ph * SS
            for j in range(ph * SS):
                self.d.line([(0, j), (pw * SS, j)], fill=mix(P["bg0"], P["bg1"], (j / (ph * SS - 1)) ** 0.8))
        else:
            self.im, self.d, self.unit, self.box = parent.im, parent.d, parent.unit, box

    def pt(self, x, y):
        x0, y0, x1, y1 = self.box
        return (x0 + x * (x1 - x0), y0 + y * (y1 - y0))

    def view(self, x0, y0, x1, y1):
        return Canvas(0, 0, None, self, self.pt(x0, y0) + self.pt(x1, y1))

    def R(self, x0, y0, x1, y1, fill, r=0.0):
        a, b = self.pt(x0, y0), self.pt(x1, y1)
        self.d.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=min(r * self.unit, (b[0] - a[0]) / 2, (b[1] - a[1]) / 2), fill=fill)

    def dot(self, x, y, r, fill):
        p, r = self.pt(x, y), r * self.unit
        self.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)

    def poly(self, pts, fill):
        self.d.polygon([self.pt(*p) for p in pts], fill=fill)

    def line(self, pts, w, fill):
        self.d.line([self.pt(*p) for p in pts], fill=fill, width=max(1, round(w * self.unit)), joint="curve")

    def arc(self, x, y, r0, r1, a0, a1, c0, c1=None, caps=True):
        """A ring from angle a0 to a1 (degrees, counter-clockwise from the right), graded c0 to c1, round ends."""
        c1, (px, py), u = c1 or c0, self.pt(x, y), self.unit
        n = max(2, int(abs(a1 - a0) / 3))
        for k in range(n):
            ta, tb = math.radians(a0 + (a1 - a0) * k / n), math.radians(a0 + (a1 - a0) * (k + 1.06) / n)
            self.d.polygon([(px + r * u * math.cos(t), py - r * u * math.sin(t)) for r, t in ((r0, ta), (r1, ta), (r1, tb), (r0, tb))],
                           fill=mix(c0, c1, k / (n - 1)))
        if caps:
            rm, rc = (r0 + r1) / 2 * u, (r1 - r0) / 2 * u
            for a, col in ((a0, c0), (a1, c1)):
                cx, cy = px + rm * math.cos(math.radians(a)), py - rm * math.sin(math.radians(a))
                self.d.ellipse([cx - rc, cy - rc, cx + rc, cy + rc], fill=col)

    def rows(self, x0, y0, x1, y1, n, P, lead=None):
        """A list: n rows, each a marker and two bars of text."""
        step = (y1 - y0) / n
        for k in range(n):
            y, ln = y0 + step * (k + 0.5), (0.82, 0.60, 0.90, 0.52, 0.74, 0.66)[k % 6]
            self.R(x0, y - step * 0.22, x0 + (x1 - x0) * 0.12, y + step * 0.22, (lead or (P["a1"], P["a2"]))[k % 2], 0.012)
            self.R(x0 + (x1 - x0) * 0.2, y - step * 0.2, x0 + (x1 - x0) * (0.2 + 0.8 * ln), y - step * 0.02, P["white"], 0.02)
            self.R(x0 + (x1 - x0) * 0.2, y + step * 0.08, x0 + (x1 - x0) * (0.2 + 0.5 * ln), y + step * 0.2, P["dim"], 0.02)


# --------------------------------------------------------------------------- what the screens show
def scene(c, P):
    """A game view: a dusk sky, a low sun, two ranges of hills."""
    for k in range(10):
        c.R(0, k * 0.072, 1, (k + 1) * 0.072 + 0.01, mix((58, 50, 130), (220, 124, 170), k / 9))
    c.dot(0.68, 0.44, 0.12, (255, 214, 150))
    c.poly([(0, 0.74), (0, 0.50), (0.16, 0.36), (0.30, 0.52), (0.44, 0.40), (0.60, 0.58), (0.78, 0.44), (1, 0.60), (1, 0.74)], (74, 54, 124))
    c.poly([(0, 1), (0, 0.68), (0.2, 0.60), (0.45, 0.72), (0.7, 0.62), (1, 0.74), (1, 1)], (34, 28, 70))


def retro(c, P):
    grey, navy, ink = (196, 198, 204), (22, 34, 120), (88, 92, 104)
    c.R(0, 0, 1, 1, (0, 124, 128))
    for k in range(4):
        c.R(0.04, 0.07 + 0.19 * k, 0.11, 0.17 + 0.19 * k, ((250, 220, 110), (236, 238, 250), (120, 190, 250), (250, 150, 130))[k], 0.012)
        c.R(0.025, 0.185 + 0.19 * k, 0.125, 0.21 + 0.19 * k, (236, 238, 250))
    c.R(0.24, 0.10, 0.94, 0.80, grey)
    c.R(0.25, 0.115, 0.93, 0.205, navy)
    c.R(0.27, 0.14, 0.50, 0.18, (236, 238, 250))
    c.R(0.885, 0.13, 0.92, 0.19, grey)
    c.R(0.26, 0.23, 0.92, 0.78, (252, 252, 252))
    c.R(0.29, 0.28, 0.52, 0.56, (120, 190, 250))
    c.poly([(0.29, 0.56), (0.37, 0.40), (0.44, 0.50), (0.48, 0.44), (0.52, 0.56)], (70, 150, 110))
    for k, ln in enumerate((0.30, 0.26, 0.32, 0.20)):
        c.R(0.56, 0.30 + 0.07 * k, 0.56 + ln, 0.335 + 0.07 * k, ink)
    for k, ln in enumerate((0.58, 0.50, 0.54)):
        c.R(0.29, 0.62 + 0.05 * k, 0.29 + ln, 0.645 + 0.05 * k, ink)
    c.R(0, 0.88, 1, 1, grey)
    c.R(0.012, 0.90, 0.14, 0.98, (60, 150, 90))
    c.R(0.16, 0.90, 0.40, 0.98, (224, 226, 232))
    c.R(0.86, 0.90, 0.988, 0.98, (224, 226, 232))


def docs(c, P):
    c.R(0, 0, 1, 0.115, P["bar"])
    for k, col in enumerate((P["warn"], P["a3"], P["a2"])):
        c.dot(0.035 + 0.035 * k, 0.057, 0.022, col)
    c.R(0.20, 0.03, 0.80, 0.085, (86, 96, 128), 0.03)
    c.R(0, 0.115, 0.17, 1, (222, 227, 240))
    for k in range(5):
        c.R(0.03, 0.19 + 0.12 * k, 0.14, 0.24 + 0.12 * k, P["a1"] if k == 1 else P["dim"], 0.02)
    c.R(0.23, 0.18, 0.95, 1.0, P["card"], 0.02)
    c.R(0.28, 0.25, 0.66, 0.32, P["white"], 0.02)
    for k, ln in enumerate((0.60, 0.54, 0.62, 0.40)):
        c.R(0.28, 0.40 + 0.075 * k, 0.28 + ln * 0.62, 0.435 + 0.075 * k, P["dim"], 0.015)
    c.R(0.70, 0.38, 0.90, 0.68, P["a1"], 0.02)
    c.dot(0.76, 0.47, 0.035, (255, 230, 150))
    c.poly([(0.70, 0.68), (0.78, 0.54), (0.84, 0.62), (0.87, 0.58), (0.90, 0.68)], P["a2"])
    for k, ln in enumerate((0.92, 0.80, 0.88)):
        c.R(0.28, 0.76 + 0.075 * k, 0.28 + ln * 0.66, 0.795 + 0.075 * k, P["dim"], 0.015)


def game(c, P):
    scene(c, P)
    c.R(0.492, 0.44, 0.508, 0.56, P["white"])
    c.R(0.455, 0.49, 0.545, 0.51, P["white"])
    c.R(0.03, 0.06, 0.24, 0.15, P["card"], 0.03)
    c.R(0.05, 0.085, 0.17, 0.125, P["white"], 0.02)
    c.dot(0.90, 0.20, 0.14, P["card"])
    c.dot(0.90, 0.20, 0.11, P["bar"])
    c.dot(0.915, 0.17, 0.025, P["a2"])
    c.poly([(0.885, 0.235), (0.90, 0.19), (0.915, 0.235)], P["white"])
    c.R(0.03, 0.84, 0.33, 0.95, P["card"], 0.03)
    c.R(0.045, 0.865, 0.25, 0.925, P["a3"], 0.02)
    for k in range(3):
        c.R(0.76 + 0.075 * k, 0.86, 0.82 + 0.075 * k, 0.94, P["a1"] if k < 2 else P["card"], 0.02)


def chat(c, P):
    c.R(0.03, 0.03, 0.97, 0.15, P["bar"], 0.04)
    c.dot(0.10, 0.09, 0.04, P["a1"])
    c.R(0.18, 0.065, 0.50, 0.095, P["white"], 0.02)
    c.dot(0.91, 0.09, 0.022, P["a2"])
    for k in range(4):
        mine = k % 2 == 1
        x0, y = (0.30 if mine else 0.04), 0.20 + 0.165 * k
        c.R(x0, y, x0 + 0.66, y + 0.135, mix(P["a1"], P["bg1"], 0.45) if mine else P["card"], 0.05)
        c.R(x0 + 0.04, y + 0.03, x0 + (0.50, 0.40, 0.56, 0.36)[k], y + 0.058, P["white"], 0.02)
        c.R(x0 + 0.04, y + 0.08, x0 + (0.34, 0.52, 0.28, 0.48)[k], y + 0.108, P["white"], 0.02)
    c.R(0.03, 0.87, 0.97, 0.97, P["bar"], 0.05)
    c.R(0.08, 0.905, 0.50, 0.935, P["dim"], 0.02)
    c.dot(0.91, 0.92, 0.03, P["a2"])


def stream(c, P):
    v = c.view(0.025, 0.07, 0.60, 0.66)
    scene(v, P)
    c.R(0.04, 0.10, 0.13, 0.17, (230, 60, 70), 0.03)
    c.dot(0.058, 0.135, 0.016, P["white"])
    c.R(0.63, 0.07, 0.975, 0.93, P["card"], 0.03)
    c.rows(0.65, 0.10, 0.955, 0.90, 6, P, (P["a1"], P["a2"]))
    for k, (x0, x1) in enumerate(((0.025, 0.20), (0.22, 0.395))):
        c.R(x0, 0.70, x1, 0.93, P["card"], 0.03)
        for j in range(3):
            c.R(x0 + 0.015, 0.735 + 0.063 * j, x1 - 0.015 - 0.03 * j, 0.775 + 0.063 * j, (P["a1"] if j == k else P["bar"]), 0.02)
    c.R(0.415, 0.70, 0.60, 0.93, P["card"], 0.03)
    for k, s in enumerate((0.7, 0.9, 0.5, 0.8, 0.35)):
        x = 0.435 + 0.031 * k
        c.R(x, 0.73, x + 0.018, 0.90, P["bar"], 0.01)
        c.R(x, 0.90 - 0.17 * s, x + 0.018, 0.90, P["warn"] if s > 0.85 else P["a2"], 0.01)


def timeline(c, P):
    v = c.view(0.025, 0.05, 0.50, 0.55)
    scene(v, P)
    c.R(0.53, 0.05, 0.975, 0.55, P["card"], 0.03)
    for k, s in enumerate((0.7, 0.4, 0.85, 0.55)):
        y = 0.12 + 0.105 * k
        c.R(0.56, y, 0.68, y + 0.035, P["dim"], 0.02)
        c.R(0.71, y + 0.008, 0.95, y + 0.027, P["bar"], 0.01)
        c.R(0.71, y + 0.008, 0.71 + 0.24 * s, y + 0.027, P["a1"], 0.01)
        c.dot(0.71 + 0.24 * s, y + 0.0175, 0.02, P["white"])
    clips = (((0.03, 0.30, 0), (0.32, 0.62, 1), (0.66, 0.95, 0)), ((0.10, 0.44, 2), (0.50, 0.80, 2)), ((0.03, 0.22, 1), (0.26, 0.58, 0), (0.70, 0.90, 1)),
             ((0.16, 0.86, 3),))
    for k, row in enumerate(clips):
        y = 0.61 + 0.092 * k
        c.R(0.025, y, 0.975, y + 0.075, P["card"], 0.015)
        for x0, x1, col in row:
            c.R(x0, y + 0.01, x1, y + 0.065, (P["a1"], P["a2"], P["a3"], mix(P["a1"], P["bg1"], 0.4))[col], 0.02)
    c.R(0.455, 0.585, 0.463, 0.985, P["white"])
    c.poly([(0.44, 0.575), (0.478, 0.575), (0.459, 0.615)], P["white"])


def tools(c, P):
    cols = ((250, 110, 110), (250, 190, 90), (120, 220, 130), (90, 200, 230), (150, 120, 250), (240, 110, 210))
    for k, col in enumerate(cols):
        c.arc(0.5, 0.20, 0.085, 0.15, 60 * k, 60 * k + 61, col, caps=False)
    c.dot(0.5, 0.20, 0.055, P["white"])
    for k in range(8):
        x, y = 0.10 + 0.21 * (k % 4), 0.41 + 0.085 * (k // 4)
        c.R(x, y, x + 0.17, y + 0.065, (cols + (P["white"], P["dim"]))[k], 0.02)
    for k, s in enumerate((0.75, 0.4, 0.6)):
        y = 0.63 + 0.075 * k
        c.R(0.10, y, 0.90, y + 0.02, P["bar"], 0.01)
        c.R(0.10, y, 0.10 + 0.8 * s, y + 0.02, P["a1"], 0.01)
        c.dot(0.10 + 0.8 * s, y + 0.01, 0.022, P["white"])
    c.R(0.08, 0.87, 0.92, 0.95, P["card"], 0.04)
    c.R(0.56, 0.885, 0.88, 0.935, P["a2"], 0.03)


def bins(c, P):
    c.R(0.06, 0.03, 0.94, 0.10, P["bar"], 0.03)
    c.R(0.12, 0.052, 0.50, 0.078, P["white"], 0.02)
    for k in range(8):
        x, y = 0.06 + 0.46 * (k % 2), 0.135 + 0.175 * (k // 2)
        c.R(x, y, x + 0.42, y + 0.15, P["card"], 0.025)
        c.R(x + 0.03, y + 0.015, x + 0.39, y + 0.105, (P["a1"], P["a2"], P["a3"], mix(P["a1"], P["bg1"], 0.4))[(k * 3 + k // 2) % 4], 0.02)
        c.R(x + 0.03, y + 0.118, x + 0.27, y + 0.138, P["dim"], 0.01)
    c.R(0.06, 0.86, 0.94, 0.96, P["card"], 0.04)
    c.R(0.12, 0.895, 0.60, 0.925, P["dim"], 0.02)
    c.dot(0.86, 0.91, 0.03, P["a2"])


def map_(c, P):
    c.R(0.02, 0.05, 0.70, 0.95, P["card"], 0.03)
    for k in range(1, 6):
        c.R(0.02 + 0.113 * k, 0.05, 0.023 + 0.113 * k, 0.95, P["bar"])
    for k in range(1, 4):
        c.R(0.02, 0.05 + 0.225 * k, 0.70, 0.057 + 0.225 * k, P["bar"])
    c.line([(0.07, 0.80), (0.20, 0.62), (0.31, 0.68), (0.44, 0.36), (0.58, 0.30), (0.65, 0.16)], 0.03, P["a2"])
    for x, y, col in ((0.07, 0.80, P["white"]), (0.44, 0.36, P["a3"]), (0.65, 0.16, P["a1"])):
        c.dot(x, y, 0.045, col)
    c.R(0.73, 0.05, 0.98, 0.95, P["card"], 0.03)
    c.rows(0.75, 0.10, 0.96, 0.90, 4, P)


def stats(c, P):
    c.R(0.02, 0.05, 0.36, 0.95, P["card"], 0.03)
    c.arc(0.19, 0.44, 0.17, 0.27, 0, 360, P["track"], caps=False)
    c.arc(0.19, 0.44, 0.17, 0.27, -40, 190, P["a3"], P["a1"])
    c.dot(0.19, 0.44, 0.07, P["white"])
    c.R(0.09, 0.82, 0.29, 0.87, P["white"], 0.02)
    c.R(0.39, 0.05, 0.98, 0.95, P["card"], 0.03)
    pts = [(0.42, 0.70), (0.50, 0.58), (0.57, 0.64), (0.65, 0.40), (0.73, 0.48), (0.81, 0.26), (0.88, 0.34), (0.95, 0.18)]
    c.poly(pts + [(0.95, 0.84), (0.42, 0.84)], mix(P["a2"], P["card"], 0.72))
    c.line(pts, 0.03, P["a2"])
    c.R(0.42, 0.84, 0.95, 0.86, P["white"])


def perf(c, P):
    for k, (s, col) in enumerate(((200, P["a1"]), (120, P["a2"]), (250, P["a3"]))):
        x = 0.085 + 0.155 * k
        c.R(x - 0.07, 0.07, x + 0.07, 0.93, P["card"], 0.05)
        c.arc(x, 0.44, 0.16, 0.26, 0, 360, P["track"], caps=False)
        c.arc(x, 0.44, 0.16, 0.26, 225 - s, 225, col)
        c.R(x - 0.04, 0.79, x + 0.04, 0.85, P["white"], 0.03)
    c.R(0.49, 0.07, 0.985, 0.93, P["card"], 0.05)
    for k in range(22):
        s = 0.30 + 0.55 * abs(math.sin(k * 1.37 + 0.6))
        x = 0.505 + 0.0214 * k
        c.R(x, 0.84 - 0.66 * s, x + 0.013, 0.84, P["a2"] if k % 5 else P["a1"], 0.02)


def finance(c, P):
    c.R(0.02, 0.05, 0.70, 0.95, P["card"], 0.03)
    for k in range(1, 4):
        c.R(0.04, 0.05 + 0.225 * k, 0.68, 0.056 + 0.225 * k, P["bar"])
    y = 0.66
    for k in range(17):
        d = (0.10, -0.05, 0.08, 0.06, -0.09, 0.07, 0.11, -0.04, 0.05, -0.08, 0.09, 0.10, -0.06, 0.07, 0.04, -0.05, 0.12)[k] * 0.9
        x, y1 = 0.055 + 0.037 * k, y - d
        up = d > 0
        c.R(x + 0.009, min(y, y1) - 0.05, x + 0.013, max(y, y1) + 0.05, P["dim"])
        c.R(x, min(y, y1), x + 0.022, max(y, y1) + 0.012, P["a1"] if up else P["warn"], 0.008)
        y = min(0.84, max(0.20, y1))
    c.R(0.04, 0.09, 0.24, 0.15, P["white"], 0.03)
    c.R(0.73, 0.05, 0.98, 0.95, P["card"], 0.03)
    c.rows(0.75, 0.10, 0.96, 0.90, 5, P, (P["a3"], P["warn"]))


def ticker(c, P):
    c.R(0.06, 0.03, 0.94, 0.11, P["bar"], 0.03)
    c.R(0.12, 0.055, 0.52, 0.085, P["white"], 0.02)
    for k in range(6):
        y, up = 0.145 + 0.135 * k, k % 3 != 1
        c.R(0.06, y, 0.94, y + 0.115, P["card"], 0.025)
        c.R(0.11, y + 0.03, 0.36, y + 0.055, P["white"], 0.015)
        c.R(0.11, y + 0.07, 0.28, y + 0.088, P["dim"], 0.01)
        s = (1, -1)[not up]
        c.line([(0.44, y + 0.058 + 0.025 * s), (0.54, y + 0.058), (0.62, y + 0.058 + 0.012 * s), (0.72, y + 0.058 - 0.025 * s)], 0.022, P["a3"] if up else P["warn"])
        c.poly([(0.80, y + 0.058 + 0.02 * s), (0.88, y + 0.058 + 0.02 * s), (0.84, y + 0.058 - 0.022 * s)], P["a3"] if up else P["warn"])


def clock(c, P):
    c.arc(0.5, 0.25, 0.115, 0.135, 0, 360, P["a1"], caps=False)
    for k in range(12):
        a = math.radians(30 * k)
        c.dot(0.5 + 0.215 * math.cos(a), 0.25 - 0.16 * math.sin(a), 0.012 if k % 3 else 0.02, P["white"])
    c.line([(0.5, 0.25), (0.5, 0.165)], 0.022, P["white"])
    c.line([(0.5, 0.25), (0.64, 0.285)], 0.016, P["a1"])
    c.dot(0.5, 0.25, 0.02, P["a1"])
    c.R(0.20, 0.46, 0.80, 0.53, P["card"], 0.035)
    c.R(0.30, 0.482, 0.70, 0.508, P["white"], 0.015)
    for k in range(20):
        x, y = 0.14 + 0.155 * (k % 5), 0.60 + 0.085 * (k // 5)
        c.R(x, y, x + 0.105, y + 0.06, P["a1"] if k == 8 else P["card"], 0.02)
        c.dot(x + 0.052, y + 0.03, 0.01, P["bg1"] if k == 8 else P["dim"])


def hud(c, P):
    c.R(0.02, 0.04, 0.98, 0.12, P["card"], 0.04)
    c.R(0.04, 0.062, 0.22, 0.098, P["a1"], 0.02)
    for k in range(3):
        c.R(0.80 + 0.055 * k, 0.062, 0.84 + 0.055 * k, 0.098, (P["a2"], P["a1"], P["warn"])[k], 0.02)
    c.R(0.40, 0.068, 0.60, 0.092, P["dim"], 0.015)
    ar = c.unit * 1.0 / (c.box[2] - c.box[0])                                 # one height, as a share of the width
    cx, cy = 0.5, 0.55
    c.arc(cx, cy, 0.30, 0.335, 0, 360, P["track"], caps=False)
    c.arc(cx, cy, 0.30, 0.335, 20, 250, P["a1"], P["a2"])
    c.arc(cx, cy, 0.235, 0.255, 200, 400, P["a2"], P["a3"])
    if P.get("emblem") == "flame":
        f = lambda pts: [(cx + x * ar, cy + y) for x, y in pts]                 # noqa: E731
        c.poly(f([(-0.13, 0.12), (-0.15, 0.0), (-0.08, -0.07), (-0.07, 0.0), (-0.01, -0.19), (0.07, -0.05), (0.10, -0.11), (0.15, 0.02), (0.12, 0.12)]), P["a1"])
        c.poly(f([(-0.06, 0.12), (-0.07, 0.05), (-0.01, -0.06), (0.05, 0.04), (0.06, 0.12)]), P["a2"])
    else:
        hexa = [(cx + 0.15 * ar * math.cos(math.radians(60 * k)), cy + 0.15 * math.sin(math.radians(60 * k))) for k in range(6)]
        c.poly(hexa, P["a1"])
        c.poly([(cx + (x - cx) * 0.6, cy + (y - cy) * 0.6) for x, y in hexa], P["bg1"])
        c.dot(cx, cy, 0.04, P["a2"])
    for sx in (0, 1):
        x0 = 0.03 if sx == 0 else 0.76
        c.R(x0, 0.18, x0 + 0.21, 0.92, P["card"], 0.03)
        if sx == 0:
            for k, s in enumerate((0.8, 0.55, 0.9, 0.4, 0.7)):
                y = 0.25 + 0.13 * k
                c.R(x0 + 0.02, y, x0 + 0.19, y + 0.05, P["bar"], 0.02)
                c.R(x0 + 0.02, y, x0 + 0.02 + 0.17 * s, y + 0.05, P["a1"] if k % 2 else P["a2"], 0.02)
        else:
            c.rows(x0 + 0.02, 0.22, x0 + 0.19, 0.88, 4, P)


def radar(c, P):
    c.R(0.06, 0.03, 0.94, 0.10, P["card"], 0.03)
    c.R(0.12, 0.05, 0.46, 0.08, P["a1"], 0.02)
    cx, cy = 0.5, 0.36
    for r in (0.20, 0.135, 0.07):
        c.arc(cx, cy, r - 0.006, r + 0.006, 0, 360, P["track"], caps=False)
    c.arc(cx, cy, 0.0, 0.20, 30, 80, mix(P["a1"], P["bg1"], 0.55), caps=False)
    c.arc(cx, cy, 0.19, 0.21, 0, 360, P["a1"], caps=False)
    for x, y, col in ((0.62, 0.30, P["a2"]), (0.36, 0.42, P["white"]), (0.56, 0.47, P["a3"])):
        c.dot(x, y, 0.016, col)
    c.dot(cx, cy, 0.014, P["a1"])
    c.R(0.06, 0.63, 0.94, 0.96, P["card"], 0.03)
    c.rows(0.11, 0.66, 0.89, 0.94, 3, P)


def wave(c, P):
    c.R(0.06, 0.03, 0.94, 0.10, P["card"], 0.03)
    c.R(0.12, 0.05, 0.40, 0.08, P["white"], 0.02)
    c.dot(0.86, 0.065, 0.016, P["warn"])
    c.R(0.06, 0.14, 0.94, 0.56, P["card"], 0.03)
    for k in range(13):
        s = 0.05 + 0.15 * abs(math.sin(k * 0.9 + 0.4)) * (1 - abs(k - 6) / 9)
        x = 0.115 + 0.061 * k
        c.R(x, 0.35 - s, x + 0.036, 0.35 + s, P["a1"] if k % 3 else P["a2"], 0.02)
    for k, s in enumerate((0.8, 0.5, 0.65)):
        y = 0.63 + 0.10 * k
        c.R(0.08, y, 0.92, y + 0.07, P["card"], 0.03)
        c.R(0.11, y + 0.02, 0.11 + 0.78 * s, y + 0.05, (P["a2"], P["a1"], P["a3"])[k], 0.02)
    c.R(0.24, 0.93, 0.76, 0.96, P["dim"], 0.015)


def bars(c, P):
    c.R(0.012, 0.10, 0.15, 0.90, P["card"], 0.06)
    c.arc(0.081, 0.50, 0.17, 0.27, 0, 360, P["track"], caps=False)
    c.arc(0.081, 0.50, 0.17, 0.27, -30, 200, P["a1"], P["a2"])
    c.R(0.165, 0.10, 0.835, 0.90, P["card"], 0.06)
    for k in range(30):
        s = 0.22 + 0.60 * abs(math.sin(k * 0.71 + 1.1)) * (0.6 + 0.4 * abs(math.cos(k * 0.23)))
        x = 0.18 + 0.0215 * k
        c.R(x, 0.82 - 0.64 * s, x + 0.014, 0.82, P["a2"] if k % 4 == 0 else P["a1"], 0.03)
    c.R(0.85, 0.10, 0.988, 0.90, P["card"], 0.06)
    for k, col in enumerate((P["a1"], P["a2"], P["a3"])):
        c.R(0.865, 0.20 + 0.22 * k, 0.972, 0.34 + 0.22 * k, col, 0.05)


APPS = {"retro": retro, "docs": docs, "game": game, "chat": chat, "stream": stream, "timeline": timeline, "tools": tools, "bins": bins,
        "map": map_, "stats": stats, "perf": perf, "finance": finance, "ticker": ticker, "clock": clock, "hud": hud, "radar": radar,
        "wave": wave, "bars": bars}


# --------------------------------------------------------------------------- swatches and the strip
def box(cell):
    return cell[0] * 128, layout.SIZE - (cell[1] + 1) * 256, 128, 256      # image rows run down, atlas rows up


def repaint(im, share, cell, dark, light):
    px = im.load()
    x0, y0, w, h = box(cell)
    for j in range(h):
        colour = mix(dark, light, share[j])
        for i in range(w):
            px[x0 + i, y0 + j] = colour


def strip(im, stops):
    """The light lines' strip (the upper half of row 0), its hues replaced: the family's bright band down the middle is kept."""
    px = im.load()
    for x in range(layout.SIZE):
        t = x / (layout.SIZE - 1) * (len(stops) - 1)
        k = min(int(t), len(stops) - 2)
        hue = mix(stops[k], stops[k + 1], t - k)
        for y in range(768, 896):
            s = min(1.0, max(0.0, (max(px[x, y]) - 179) / 76))
            px[x, y] = mix(tuple(round(v * 0.70) for v in hue), tuple(round(v + (255 - v) * 0.30) for v in hue), s)


def main():
    base = Image.open(SRC).convert("RGB")
    bp = base.load()
    x0, y0, w, h = box(TEMPLATE)
    luma = [0.2126 * bp[x0 + w // 2, y0 + j][0] + 0.7152 * bp[x0 + w // 2, y0 + j][1] + 0.0722 * bp[x0 + w // 2, y0 + j][2] for j in range(h)]
    share = [(v - min(luma)) / (max(luma) - min(luma)) for v in luma]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    for tier, screens in layout.SCREENS.items():
        im = base.copy()
        for cell, (dark, light) in {**SHARED, **OWN.get(tier, {})}.items():
            repaint(im, share, cell, dark, light)
        if tier in SPECTRUM:
            strip(im, SPECTRUM[tier])
        ImageDraw.Draw(im).rectangle([0, 896, 1023, 1023], fill=(10, 10, 16))            # the old painted screen: not this set's
        for key, (_, _, app) in screens.items():
            x, y, pw, ph = layout.pixels(tier, key)
            c = Canvas(pw, ph, THEME[tier])
            APPS[app](c, THEME[tier])
            im.paste(c.im.resize((pw, ph), Image.LANCZOS), (x, y))
        im.save(OUT.format(tier))
        print(OUT.format(tier), {k: layout.pixels(tier, k) for k in screens})


if __name__ == "__main__":
    main()
