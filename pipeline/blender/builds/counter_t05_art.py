# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 5, the creator's kitchen units: the swatch atlas and the chalk on the recipe slate.

    cd pipeline/blender/builds && uv run -q counter_t05_art.py

`PALETTE` holds the colours the four assets of this tier share; the oven, fridge and island's art
scripts take them from here.
"""
import math

from PIL import Image, ImageDraw

import props_artlib as A

PALETTE = {"TEAL": ((8, 46, 54), (36, 122, 128)),           # deep teal paint
           "BLOCK": ((150, 94, 46), (238, 186, 122)),       # butcher block
           "COPPER": ((128, 58, 28), (250, 172, 112)),      # copper (painted by what it mirrors)
           "CREAM": ((198, 186, 158), (252, 244, 222)),     # cream tiles and ceramics
           "DARK": ((16, 18, 20), (72, 74, 78)),            # kickboards, cast iron, the phone
           "LED": ((244, 196, 120), (255, 246, 214))}       # the warm strips of light

W, H_, K = 2.20, 1.22, 220                                  # the slate's chalk, in studs; pixels a stud


def star(d, cx, cy, r, colour, width):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.line(pts + [pts[0]], fill=colour, width=width, joint="curve")


def recipe():
    """Chalk on the slate: the clapperboard's ruled boxes with tally marks, a whisk in a bowl, five stars."""
    S = 2
    im = Image.new("RGBA", (int(W * K) * S, int(H_ * K) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    chalk, warm = (240, 238, 228, 235), (250, 206, 120, 240)
    w, h = im.size
    t = 5 * S
    # the ruled boxes along the top: three cells; tallies in the first, a heart in the second, a clock in the third
    y0, y1 = int(0.06 * h), int(0.36 * h)
    d.line([(0.03 * w, y1), (0.97 * w, y1)], fill=chalk, width=t)
    for fx in (0.36, 0.67):
        d.line([(fx * w, y0), (fx * w, y1)], fill=chalk, width=t)
    for i in range(4):
        d.line([((0.08 + i * 0.05) * w, y0 + 0.05 * h), ((0.08 + i * 0.05) * w, y1 - 0.06 * h)], fill=chalk, width=t)
    d.line([(0.05 * w, y1 - 0.09 * h), (0.27 * w, y0 + 0.08 * h)], fill=chalk, width=t)
    cx, cy, r = 0.515 * w, 0.215 * h, 0.085 * h
    heart = []
    for k in range(40):
        a = 2 * math.pi * k / 40
        heart.append((cx + r * 1.15 * 16 * math.sin(a) ** 3 / 16, cy - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16))
    d.polygon(heart, fill=(236, 110, 96, 240))
    cx, cy, r = 0.82 * w, 0.21 * h, 0.10 * h
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=chalk, width=t)
    d.line([(cx, cy), (cx, cy - r * 0.62)], fill=chalk, width=t)
    d.line([(cx, cy), (cx + r * 0.48, cy + r * 0.2)], fill=chalk, width=t)
    # a bowl with a whisk standing in it
    bx, by, br = 0.20 * w, 0.66 * h, 0.15 * w
    d.arc([bx - br, by - br * 0.9, bx + br, by + br * 0.9], 0, 180, fill=chalk, width=t)
    d.line([(bx - br * 1.08, by), (bx + br * 1.08, by)], fill=chalk, width=t)
    d.line([(bx + 0.02 * w, by + 0.04 * h), (bx + 0.13 * w, by - 0.26 * h)], fill=chalk, width=t)
    for k in (-1, 0, 1):
        d.arc([bx - 0.05 * w + k * 0.012 * w, by - 0.02 * h, bx + 0.07 * w + k * 0.012 * w, by + 0.20 * h], 200, 340, fill=chalk, width=max(2, t // 2))
    # five stars, and a line under them
    for i in range(5):
        star(d, (0.47 + i * 0.105) * w, 0.62 * h, 0.085 * h, warm, t)
    d.line([(0.42 * w, 0.80 * h), (0.94 * w, 0.80 * h)], fill=chalk, width=t)
    d.line([(0.42 * w, 0.90 * h), (0.78 * w, 0.90 * h)], fill=chalk, width=t)
    return im.resize((w // S, h // S), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("counters", "counter-tier-05-v1")
    A.atlas({"X0": PALETTE["TEAL"], "X1": PALETTE["BLOCK"], "X2": PALETTE["COPPER"], "X3": PALETTE["CREAM"], "X4": PALETTE["DARK"], "X5": PALETTE["LED"],
             "X6": ((20, 24, 26), (70, 76, 78)),            # SLATE    the recipe slate
             "X7": ((204, 150, 30), (250, 212, 84)),        # MUSTARD  a cookbook
             "X8": ((150, 56, 40), (228, 120, 92)),         # BRICK    a cookbook
             "X9": ((40, 104, 52), (136, 200, 108))})       # GREEN    the basil, a cookbook
    A.save("recipe", recipe(), reduce=False)
