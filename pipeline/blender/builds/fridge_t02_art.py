# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 2, the rented flat's fridge: its swatch atlas and the takeaway menu on its door.

    cd pipeline/blender/builds && uv run -q fridge_t02_art.py
"""
import math
import random

from PIL import Image, ImageDraw

import props_artlib as A


def menu(w=420, h=600):
    """A takeaway flyer, no words: a red header with a white band, a pizza, rows of prices, a tear-off strip."""
    im = Image.new("RGBA", (w, h), (252, 248, 236, 255))
    d = ImageDraw.Draw(im)
    rnd = random.Random(5)
    d.rectangle([0, 0, w, 120], fill=(206, 44, 36, 255))
    d.rounded_rectangle([40, 34, w - 40, 62], radius=12, fill=(255, 244, 220, 255))
    d.rounded_rectangle([90, 78, w - 90, 96], radius=8, fill=(255, 206, 80, 255))
    cx, cy, r = w // 2, 235, 96                                       # the pizza
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(222, 160, 80, 255))
    d.ellipse([cx - r + 14, cy - r + 14, cx + r - 14, cy + r - 14], fill=(244, 196, 84, 255))
    for k in range(9):
        a, q = k * 2 * math.pi / 9 + 0.3, 30 + 34 * (k % 2)
        px, py = cx + q * math.cos(a), cy + q * math.sin(a)
        d.ellipse([px - 13, py - 13, px + 13, py + 13], fill=(196, 50, 40, 255))
    for k in range(6):
        a, q = k * 2 * math.pi / 6 + 1.0, 62
        px, py = cx + q * math.cos(a), cy + q * math.sin(a)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=(60, 110, 50, 255))
    for k in range(4):
        a = k * math.pi / 4
        d.line([cx - r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a)], fill=(200, 140, 60, 255), width=3)
    y = 356                                                            # rows: a dish, a dotted leader, a price
    for k in range(6):
        ln = rnd.randint(110, 190)
        d.rounded_rectangle([36, y, 36 + ln, y + 12], radius=5, fill=(70, 66, 70, 255))
        d.rounded_rectangle([w - 92, y, w - 40, y + 12], radius=5, fill=(206, 44, 36, 255))
        for xx in range(36 + ln + 14, w - 104, 12):
            d.ellipse([xx, y + 4, xx + 4, y + 8], fill=(150, 144, 140, 255))
        y += 30
    d.rectangle([0, h - 60, w, h], fill=(22, 120, 118, 255))            # the foot: a teal band with a white bar
    d.rounded_rectangle([60, h - 40, w - 60, h - 22], radius=8, fill=(240, 250, 246, 255))
    return im.resize((w // 2, h // 2), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-02-v1")
    A.atlas({"X0": ((170, 176, 186), (250, 251, 252)),      # ENAMEL   the white box (the cooker's)
             "X1": ((186, 198, 206), (250, 252, 252)),      # LINER    the white inside
             "X2": ((236, 180, 90), (255, 244, 204)),       # BULB     the lamp
             "X3": ((150, 24, 20), (238, 72, 58)),          # RED      a magnet
             "X4": ((116, 168, 212), (224, 242, 254)),      # ICE      the ice tray, frost
             "X5": ((170, 196, 206), (236, 246, 250)),      # CRISPER  the clear salad drawers
             "X6": ((222, 180, 30), (255, 232, 96)),        # YELLOW   the sticky note
             "X7": ((14, 104, 106), (84, 198, 194)),        # TEAL     a magnet, a frozen box
             "X8": ((150, 196, 190), (220, 242, 238))})     # SHELF    glass shelves
    A.save("menu", menu(), reduce=False)
