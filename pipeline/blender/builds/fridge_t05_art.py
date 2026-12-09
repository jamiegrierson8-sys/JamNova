# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 5, the creator's French-door fridge: its swatch atlas and the card on its screen.

    cd pipeline/blender/builds && uv run -q fridge_t05_art.py
"""
import math

from PIL import Image, ImageDraw

import props_artlib as A
from counter_t05_art import PALETTE


def screen(w=430, h=580):
    """The door's screen, an interface of its own invention: a timer ring round a cooking pot, three steps of a
    recipe (two ticked), three round buttons. No words."""
    S = 3
    W_, H_ = w * S, h * S
    im = Image.new("RGBA", (W_, H_), (255, 240, 212, 255))
    d = ImageDraw.Draw(im)
    teal, orange, ink, pale = (22, 110, 116, 255), (244, 128, 44, 255), (70, 50, 40, 255), (236, 214, 176, 255)
    # a header band with three dots
    d.rectangle([0, 0, W_, int(0.11 * H_)], fill=teal)
    for i in range(3):
        cx = int((0.10 + i * 0.075) * W_)
        d.ellipse([cx - 9 * S, int(0.055 * H_) - 9 * S, cx + 9 * S, int(0.055 * H_) + 9 * S], fill=(255, 240, 212, 255))
    # the timer: a ring, three quarters run in orange
    cx, cy, r = W_ // 2, int(0.37 * H_), int(0.30 * W_)
    t = 16 * S
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=pale, width=t)
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, 180, fill=orange, width=t)
    ex, ey = cx + r * math.cos(math.radians(180)) + t / 2, cy
    d.ellipse([ex - t * 0.9, ey - t * 0.9, ex + t * 0.9, ey + t * 0.9], fill=orange)
    # the pot in the middle: a body, a lid, a knob, two ears, steam
    pw, ph = int(0.27 * W_), int(0.11 * H_)
    d.rounded_rectangle([cx - pw // 2, cy - ph // 4, cx + pw // 2, cy + ph * 3 // 4], radius=10 * S, fill=teal)
    d.rounded_rectangle([cx - pw // 2 - 8 * S, cy - ph // 4 - 9 * S, cx + pw // 2 + 8 * S, cy - ph // 4 + 3 * S], radius=5 * S, fill=ink)
    d.ellipse([cx - 9 * S, cy - ph // 4 - 22 * S, cx + 9 * S, cy - ph // 4 - 6 * S], fill=ink)
    for sx in (-1, 1):
        d.rounded_rectangle([cx + sx * (pw // 2 + 12 * S) - 9 * S, cy + 2 * S, cx + sx * (pw // 2 + 12 * S) + 9 * S, cy + 14 * S], radius=4 * S, fill=teal)
    for k in (-1, 0, 1):
        x0 = cx + k * 24 * S
        d.arc([x0 - 9 * S, cy - ph // 4 - 60 * S, x0 + 9 * S, cy - ph // 4 - 30 * S], 90, 270, fill=orange, width=4 * S)
    # three steps: a box each (two ticked), a bar of writing
    for i in range(3):
        y = int((0.665 + i * 0.075) * H_)
        bx = int(0.14 * W_)
        d.rounded_rectangle([bx - 11 * S, y - 11 * S, bx + 11 * S, y + 11 * S], radius=4 * S, fill=teal if i < 2 else None, outline=teal, width=4 * S)
        if i < 2:
            d.line([(bx - 6 * S, y), (bx - 1 * S, y + 6 * S), (bx + 7 * S, y - 6 * S)], fill=(255, 240, 212, 255), width=4 * S, joint="curve")
        d.rounded_rectangle([int(0.24 * W_), y - 6 * S, int((0.80 - 0.12 * (i % 2)) * W_), y + 6 * S], radius=6 * S, fill=ink if i == 2 else (176, 150, 124, 255))
    # three round buttons along the bottom
    for i, col in enumerate((teal, orange, teal)):
        cxb = int((0.26 + i * 0.24) * W_)
        rb = (21 if i == 1 else 15) * S
        d.ellipse([cxb - rb, int(0.92 * H_) - rb, cxb + rb, int(0.92 * H_) + rb], fill=col)
    return im.resize((w, h), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-05-v1")
    A.atlas({"X0": PALETTE["TEAL"], "X1": PALETTE["BLOCK"], "X2": PALETTE["COPPER"], "X3": PALETTE["CREAM"], "X4": PALETTE["DARK"], "X5": PALETTE["LED"],
             "X6": ((196, 192, 180), (252, 250, 240)),      # LINER    the cream inside
             "X7": ((150, 192, 202), (228, 246, 248)),      # SHELF    glass shelves
             "X8": ((120, 170, 212), (226, 242, 254)),      # FROST    freezer drawer, ice
             "X9": ((150, 56, 40), (228, 120, 92)),         # BRICK    a cookbook, a bottle
             "X10": ((204, 150, 30), (250, 212, 84)),       # MUSTARD  a cookbook, a bottle
             "X11": ((220, 190, 150), (255, 240, 212))})    # SCREEN   the screen's ground
    A.save("screen", screen(), reduce=False)
