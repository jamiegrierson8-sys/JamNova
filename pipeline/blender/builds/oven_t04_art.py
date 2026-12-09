# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 4, the Scandinavian built-in oven: its swatch atlas and the clock on its control strip.

    cd pipeline/blender/builds && uv run -q oven_t04_art.py
"""
from PIL import Image, ImageDraw

import props_artlib as A

SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}


def digit(d, x, y, w, h, t, ch, col):
    a, b = y + h / 2, y + h
    seg = {"a": (x + t, y, x + w - t, y + t), "g": (x + t, a - t / 2, x + w - t, a + t / 2), "d": (x + t, b - t, x + w - t, b),
           "f": (x, y + t, x + t, a - t / 2), "b": (x + w - t, y + t, x + w, a - t / 2),
           "e": (x, a + t / 2, x + t, b - t), "c": (x + w - t, a + t / 2, x + w, b - t)}
    for s in SEG[ch]:
        d.rounded_rectangle(seg[s], radius=t / 2, fill=col)


def display(w=640, h=160):
    """The oven's clock: warm white seven-segment figures on black glass, a small flame mark, a bar of heat."""
    im = Image.new("RGBA", (w, h), (10, 11, 14, 255))
    d = ImageDraw.Draw(im)
    col = (255, 232, 190, 255)
    x, dw, dh, t = 190, 52, 96, 12
    for i, ch in enumerate("1830"):
        digit(d, x + i * 68 + (22 if i > 1 else 0), 32, dw, dh, t, ch, col)
    for cy in (64, 100):
        d.ellipse([x + 2 * 68 + 1, cy - 6, x + 2 * 68 + 13, cy + 6], fill=col)
    for i in range(5):                                              # a bar of heat at the left: three of five lit
        d.rounded_rectangle([44 + i * 24, 96 - i * 12, 60 + i * 24, 128], radius=4, fill=col if i < 3 else (70, 62, 52, 255))
    d.ellipse([528, 56, 576, 104], outline=col, width=7)            # a ring: the fan is on
    d.ellipse([546, 74, 558, 86], fill=col)
    return im.resize((w // 2, h // 2), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("ovens", "oven-tier-04-v1")
    A.atlas({"X0": ((180, 182, 180), (250, 250, 246)),      # WHITE    matt white fronts and carcass
             "X1": ((172, 132, 86), (242, 210, 160)),       # OAK      pale oak
             "X2": ((12, 12, 14), (62, 62, 66)),            # BLK      handles, plinth
             "X3": ((6, 8, 10), (46, 50, 58)),              # GLASS    black glass: hob, door, control strip
             "X4": ((22, 24, 28), (86, 90, 98)),            # CAVITY   graphite enamel
             "X5": ((198, 200, 198), (250, 250, 247)),      # TILE     white wall tiles
             "X6": ((236, 170, 70), (255, 240, 190)),       # BULB     the oven lamp, the hood's light
             "X7": ((170, 168, 160), (240, 238, 230)),      # STONE    stoneware jars
             "X8": ((200, 120, 40), (255, 226, 170)),       # DISPLAY  the clock
             "X9": ((40, 100, 56), (138, 196, 112))})       # GREEN    the herbs
    A.save("display", display(), reduce=False)
