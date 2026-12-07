# /// script
# dependencies = ["pillow"]
# ///
"""Paint the atlas of the desk setup's fourth version (C42): the third version's atlas (read, never
rewritten) with the two monitor screens painted into swatches this set does not use. Same layout.

    uv run pipeline/blender/builds/desk_setup_v4_atlas.py

    cells (2, 2) to (4, 2)  sky, burgundy, gold     -> DASH   the main monitor's dashboard, 384 x 256 px
    cells (2, 1) and (3, 1) the two old greys       -> FEED   the upright monitor's message feed, 256 x 256 px

C42: "switch to a painted / texture-based screen treatment rather than using extra geometry… The screen
content should feel like a graphic applied to the display surface." Each screen is drawn in the screen's
own units (so nothing is stretched on the model), four times oversize, and scaled down. The layout is
the third version's (a title bar, a ring gauge, bars, a list, a dock; a header, five messages, an entry
line), now with rounded corners, a graded arc and a graded background. No painted glint.
"""
import math
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SRC = os.path.join(ROOT, "assets", "textures", "desk-setup-v3", "desk-setup-v3-atlas.png")
OUT = os.path.join(ROOT, "assets", "textures", "desk-setup-v4", "desk-setup-v4-atlas.png")
DASH = (256, 256, 384, 256, 4.77, 2.20)          # x, y, width, height in pixels; the screen's size in authored units
FEED = (256, 512, 256, 256, 1.97, 3.04)
SS = 4

BG_TOP, BG_LOW = (36, 32, 78), (13, 13, 34)
CARD, BAR, TRACK, GRID = (43, 40, 92), (56, 52, 112), (66, 60, 132), (58, 54, 116)
VIOLET, VIOLET_D, MAGENTA, TEAL = (158, 126, 248), (98, 74, 194), (238, 98, 198), (84, 202, 208)
WHITE, DIM, PINK = (236, 238, 250), (130, 132, 192), (250, 128, 150)


class Canvas:
    """A screen drawn in its own units: the origin at its centre, y up."""

    def __init__(self, px_w, px_h, w, h):
        self.W, self.H, self.w, self.h = px_w * SS, px_h * SS, w, h
        self.im = Image.new("RGB", (self.W, self.H))
        self.d = ImageDraw.Draw(self.im)
        for j in range(self.H):                                       # the lit panel: lighter towards the top
            t = j / (self.H - 1)
            self.d.line([(0, j), (self.W, j)], fill=tuple(round(BG_TOP[k] + (BG_LOW[k] - BG_TOP[k]) * t ** 0.8) for k in range(3)))

    def px(self, x, y):
        return ((x / self.w + 0.5) * self.W, (0.5 - y / self.h) * self.H)

    def sx(self, v):
        return v / self.w * self.W

    def sy(self, v):
        return v / self.h * self.H

    def rrect(self, cx, cy, w, h, r, fill):
        x0, y0 = self.px(cx - w / 2, cy + h / 2)
        x1, y1 = self.px(cx + w / 2, cy - h / 2)
        self.d.rounded_rectangle([x0, y0, x1, y1], radius=min(self.sx(r), (x1 - x0) / 2, (y1 - y0) / 2), fill=fill)

    def dot(self, cx, cy, r, fill):
        x, y = self.px(cx, cy)
        self.d.ellipse([x - self.sx(r), y - self.sy(r), x + self.sx(r), y + self.sy(r)], fill=fill)

    def arc(self, cx, cy, r0, r1, a0, a1, c0, c1=None, caps=True):
        """A ring from angle a0 to a1 (degrees, counter-clockwise), graded from c0 to c1, with round ends."""
        c1 = c1 or c0
        n = max(2, int(abs(a1 - a0) / 2))
        for k in range(n):
            ta, tb = math.radians(a0 + (a1 - a0) * k / n), math.radians(a0 + (a1 - a0) * (k + 1.05) / n)
            col = tuple(round(c0[i] + (c1[i] - c0[i]) * k / (n - 1)) for i in range(3))
            pts = [self.px(cx + r * math.cos(t), cy + r * math.sin(t)) for r, t in ((r0, ta), (r1, ta), (r1, tb), (r0, tb))]
            self.d.polygon(pts, fill=col)
        if caps:
            rm, rc = (r0 + r1) / 2, (r1 - r0) / 2
            for a, col in ((a0, c0), (a1, c1)):
                self.dot(cx + rm * math.cos(math.radians(a)), cy + rm * math.sin(math.radians(a)), rc, col)

    def done(self, px_w, px_h):
        return self.im.resize((px_w, px_h), Image.LANCZOS)


def dashboard():
    x, y, pw, ph, w, h = DASH
    c = Canvas(pw, ph, w, h)
    c.rrect(0, 0.93, 4.6, 0.22, 0.07, BAR)
    for dx, col in ((-2.12, PINK), (-1.94, WHITE), (-1.76, TEAL)):
        c.dot(dx, 0.93, 0.05, col)
    c.rrect(0, 0.93, 1.0, 0.07, 0.035, DIM)
    c.rrect(1.95, 0.93, 0.5, 0.11, 0.055, VIOLET)
    for cx, cw in ((-1.52, 1.56), (0.12, 1.52), (1.63, 1.34)):
        c.rrect(cx, -0.05, cw, 1.42, 0.09, CARD)
    gx, gy = -1.52, 0.10
    c.arc(gx, gy, 0.31, 0.50, 0, 360, TRACK, caps=False)
    c.arc(gx, gy, 0.31, 0.50, 215, 300, TEAL)
    c.arc(gx, gy, 0.31, 0.50, -35, 195, MAGENTA, VIOLET)
    c.dot(gx, gy, 0.12, WHITE)
    c.rrect(-1.52, -0.57, 0.9, 0.075, 0.037, WHITE)
    for gv in (-0.22, 0.08, 0.38):
        c.rrect(0.12, gv, 1.3, 0.018, 0.0, GRID)
    for k, s in enumerate((0.45, 0.80, 0.60, 1.0, 0.70)):
        c.rrect(-0.36 + 0.24 * k, -0.52 + 0.52 * s, 0.17, 1.04 * s, 0.05, TEAL if k % 2 else VIOLET)
    c.rrect(0.12, -0.58, 1.3, 0.07, 0.035, WHITE)
    for k, (v, ln) in enumerate(((0.42, 0.80), (0.14, 0.58), (-0.14, 0.84), (-0.42, 0.50))):
        c.rrect(1.14, v, 0.14, 0.14, 0.035, TEAL if k == 1 else VIOLET)
        c.rrect(1.31 + ln / 2, v + 0.035, ln, 0.07, 0.035, WHITE)
        c.rrect(1.31 + ln * 0.3, v - 0.06, ln * 0.6, 0.045, 0.022, DIM)
    c.rrect(0, -0.94, 2.4, 0.22, 0.11, BAR)
    for k, col in enumerate((VIOLET, TEAL, WHITE, PINK, WHITE, VIOLET)):
        c.rrect(-0.80 + 0.32 * k, -0.94, 0.14, 0.13, 0.035, col)
    return x, y, c.done(pw, ph)


def feed():
    x, y, pw, ph, w, h = FEED
    c = Canvas(pw, ph, w, h)
    c.rrect(0, 1.31, 1.84, 0.30, 0.09, BAR)
    c.dot(-0.70, 1.31, 0.10, VIOLET)
    c.rrect(-0.22, 1.345, 0.6, 0.07, 0.035, WHITE)
    c.rrect(-0.32, 1.245, 0.4, 0.045, 0.022, DIM)
    c.dot(0.72, 1.31, 0.05, TEAL)
    for k, v in enumerate((0.85, 0.40, -0.05, -0.50, -0.95)):
        mine = k % 2 == 1
        bx = 0.25 if mine else -0.25
        c.rrect(bx, v, 1.3, 0.34, 0.11, VIOLET_D if mine else CARD)
        w0, w1 = ((0.9, 0.55), (0.7, 0.9), (0.8, 0.4), (0.95, 0.6), (0.6, 0.85))[k]
        c.rrect(bx - 0.53 + w0 / 2, v + 0.07, w0, 0.07, 0.035, WHITE)
        c.rrect(bx - 0.53 + w1 / 2, v - 0.07, w1, 0.07, 0.035, WHITE)
    c.rrect(0, -1.34, 1.84, 0.24, 0.12, BAR)
    c.rrect(-0.35, -1.34, 0.8, 0.06, 0.03, DIM)
    c.dot(0.72, -1.34, 0.07, TEAL)
    return x, y, c.done(pw, ph)


def main():
    im = Image.open(SRC).convert("RGB")
    for x, y, art in (dashboard(), feed()):
        im.paste(art, (x, y))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im.save(OUT)
    print(OUT, im.size)


if __name__ == "__main__":
    main()
