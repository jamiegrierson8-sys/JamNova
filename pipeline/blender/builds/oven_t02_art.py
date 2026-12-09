# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 2, the rented flat's cooker: its swatch atlas and the clock's display.

    cd pipeline/blender/builds && uv run -q oven_t02_art.py
"""
from PIL import Image, ImageDraw

import props_artlib as A

SEG = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg", "5": "acdfg", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def clock(text="18:30", w=640, h=176):
    """A seven-segment display: teal digits on near-black."""
    im = Image.new("RGBA", (w, h), (6, 20, 22, 255))
    d = ImageDraw.Draw(im)
    on, off = (120, 255, 226, 255), (14, 44, 46, 255)
    dw, dh, t, gap = 84, 120, 16, 30
    total = 4 * dw + 3 * gap + 40
    x, y0 = (w - total) // 2, (h - dh) // 2
    for ch in text:
        if ch == ":":
            for cy in (y0 + dh * 0.32, y0 + dh * 0.68):
                d.ellipse([x + 4, cy - 9, x + 22, cy + 9], fill=on)
            x += 40
            continue
        m = dh // 2
        seg = {"a": [x + t, y0, x + dw - t, y0 + t], "g": [x + t, y0 + m - t // 2, x + dw - t, y0 + m + t // 2], "d": [x + t, y0 + dh - t, x + dw - t, y0 + dh],
               "f": [x, y0 + t // 2, x + t, y0 + m - 2], "b": [x + dw - t, y0 + t // 2, x + dw, y0 + m - 2],
               "e": [x, y0 + m + 2, x + t, y0 + dh - t // 2], "c": [x + dw - t, y0 + m + 2, x + dw, y0 + dh - t // 2]}
        for k, r in seg.items():
            d.rounded_rectangle(r, radius=5, fill=on if k in SEG[ch] else off)
        x += dw + gap
    return im.resize((w // 2, h // 2), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("ovens", "oven-tier-02-v1")
    A.atlas({"X0": ((170, 176, 186), (250, 251, 252)),      # ENAMEL      the white box
             "X1": ((30, 32, 38), (98, 102, 112)),          # CAVITY      dark grey oven enamel
             "X2": ((6, 8, 12), (56, 62, 76)),              # BLACKGLASS  the door and the hob
             "X3": ((236, 170, 70), (255, 240, 190)),       # BULB        the oven's light
             "X4": ((10, 60, 60), (120, 255, 226)),         # CLOCK       the display
             "X5": ((14, 104, 106), (84, 198, 194))})       # TEAL        the tea towel's stripes
    A.save("clock", clock(), reduce=False)
