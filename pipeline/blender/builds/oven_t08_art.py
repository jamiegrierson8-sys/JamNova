# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 8, the double oven tower: its swatch atlas (the tier's shared cells) and the clock on its control strip.

    cd pipeline/blender/builds && uv run -q oven_t08_art.py
"""
from PIL import Image, ImageDraw

import props_artlib as A
from counter_t08_art import CELLS

SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}


def digit(d, x, y, w, h, t, ch, col):
    a, b = y + h / 2, y + h
    seg = {"a": (x + t, y, x + w - t, y + t), "g": (x + t, a - t / 2, x + w - t, a + t / 2), "d": (x + t, b - t, x + w - t, b),
           "f": (x, y + t, x + t, a - t / 2), "b": (x + w - t, y + t, x + w, a - t / 2),
           "e": (x, a + t / 2, x + t, b - t), "c": (x + w - t, a + t / 2, x + w, b - t)}
    for s in SEG[ch]:
        d.rounded_rectangle(seg[s], radius=t / 2, fill=col)


def display(w=720, h=160):
    """The clock: gold figures on black glass between two temperatures, one for each oven, each with a bar of heat."""
    im = Image.new("RGBA", (w, h), (9, 8, 8, 255))
    d = ImageDraw.Draw(im)
    col, dim = (255, 214, 130, 255), (86, 66, 34, 255)
    x, dw, dh, t = 246, 46, 92, 11
    for i, ch in enumerate("2015"):
        digit(d, x + i * 60 + (20 if i > 1 else 0), 34, dw, dh, t, ch, col)
    for cy in (64, 98):
        d.ellipse([x + 2 * 60, cy - 6, x + 2 * 60 + 12, cy + 6], fill=col)
    for side, lit in ((0, 4), (1, 2)):                            # a bar of heat for each oven
        x0 = 40 if side == 0 else 536
        for i in range(5):
            d.rounded_rectangle([x0 + i * 26, 104 - i * 13, x0 + i * 26 + 17, 128], radius=4, fill=col if i < lit else dim)
        d.ellipse([x0 + 138, 34, x0 + 158, 54], outline=col, width=5)
    return im.resize((w // 2, h // 2), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("ovens", "oven-tier-08-v1")
    A.atlas(CELLS)
    A.save("display", display(), reduce=False)
