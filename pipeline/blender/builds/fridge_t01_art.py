# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 1, the hand-me-down fridge: its swatch atlas and the child's drawing on its door.

    cd pipeline/blender/builds && uv run -q fridge_t01_art.py
"""
import math
import random

from PIL import Image, ImageDraw

import props_artlib as A


def drawing(w=384, h=480):
    """A child's crayon drawing: a sun, a house with a red roof, somebody waving, grass."""
    im = Image.new("RGBA", (w, h), (250, 247, 236, 255))
    d = ImageDraw.Draw(im)
    rnd = random.Random(7)

    def crayon(points, colour, width=9):
        pts = [(x * w + rnd.uniform(-2, 2), y * h + rnd.uniform(-2, 2)) for x, y in points]
        d.line(pts, fill=colour, width=width, joint="curve")

    for k in range(26):                                             # grass: scribbled strokes
        x = 0.03 + k * 0.037
        crayon([(x, 0.95), (x + rnd.uniform(-0.02, 0.03), 0.83 + rnd.uniform(0, 0.05))], (70, 170, 80, 255), 11)
    cx, cy, r = 0.78, 0.17, 0.085                                   # the sun
    d.ellipse([(cx - r) * w, cy * h - r * w, (cx + r) * w, cy * h + r * w], fill=(250, 200, 50, 255))
    for k in range(9):
        a = k * 2 * math.pi / 9
        crayon([(cx + 0.115 * math.cos(a), cy + 0.115 * math.sin(a) * w / h), (cx + 0.175 * math.cos(a), cy + 0.175 * math.sin(a) * w / h)], (245, 170, 40, 255), 8)
    crayon([(0.12, 0.84), (0.12, 0.52), (0.52, 0.52), (0.52, 0.84), (0.12, 0.84)], (60, 90, 190, 255), 10)        # the house
    d.polygon([(0.07 * w, 0.52 * h), (0.32 * w, 0.31 * h), (0.57 * w, 0.52 * h)], fill=(225, 70, 60, 255))
    crayon([(0.27, 0.84), (0.27, 0.66), (0.38, 0.66), (0.38, 0.84)], (150, 90, 50, 255), 9)
    d.rectangle([0.165 * w, 0.585 * h, 0.235 * w, 0.655 * h], fill=(250, 220, 90, 255), outline=(60, 90, 190, 255), width=5)
    hx, hy = 0.76, 0.56                                              # somebody waving
    d.ellipse([(hx - 0.055) * w, hy * h - 0.055 * w, (hx + 0.055) * w, hy * h + 0.055 * w], outline=(40, 40, 50, 255), width=8)
    crayon([(hx, hy + 0.045), (hx, hy + 0.20)], (40, 40, 50, 255), 8)
    crayon([(hx, hy + 0.20), (hx - 0.06, hy + 0.30)], (40, 40, 50, 255), 8)
    crayon([(hx, hy + 0.20), (hx + 0.06, hy + 0.30)], (40, 40, 50, 255), 8)
    crayon([(hx - 0.09, hy + 0.14), (hx, hy + 0.09), (hx + 0.10, hy + 0.01)], (40, 40, 50, 255), 8)
    crayon([(hx - 0.022, hy + 0.012), (hx, hy + 0.022), (hx + 0.022, hy + 0.012)], (220, 60, 80, 255), 6)
    return im.resize((w // 2, h // 2), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-01-v1")
    A.atlas({"X0": ((186, 168, 128), (252, 242, 214)),      # CREAM    the enamel (the oven's)
             "X1": ((186, 198, 206), (250, 252, 252)),      # LINER    the white inside
             "X2": ((236, 170, 70), (255, 240, 190)),       # BULB     the lamp
             "X3": ((150, 24, 20), (238, 72, 58)),          # RED      a magnet, the badge's enamel
             "X4": ((116, 168, 212), (224, 242, 254)),      # ICE      the ice tray, frost
             "X5": ((142, 186, 166), (228, 246, 234)),      # CRISPER  the salad drawer's pale green
             "X6": ((214, 150, 20), (255, 214, 70)),        # YELLOW   a magnet
             "X7": ((28, 74, 140), (76, 150, 220)),         # BLUE     a magnet
             "X8": ((90, 90, 96), (172, 172, 178))})        # GASKET   the door seal
    A.save("drawing", drawing(), reduce=False)
