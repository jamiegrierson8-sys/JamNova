# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 2, the student's task chair: its swatch atlas and the stickers on its back shell.

    cd pipeline/blender/builds && uv run -q chair_t02_art.py
"""
import math

from PIL import Image, ImageDraw

import props_artlib as A

SS = A.SS
WHITE = (252, 252, 250, 255)


def _turned(points, cx, cy, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in points]


def _star(r, k=0.46, n=5):
    return [(math.sin(math.pi * i / n) * (r if i % 2 == 0 else r * k), -math.cos(math.pi * i / n) * (r if i % 2 == 0 else r * k)) for i in range(2 * n)]


def _fat(d, pts, colour, grow):
    """A polygon with its corners rounded by a stroke of its own colour (a die-cut sticker's edge)."""
    d.polygon(pts, fill=colour)
    d.line(pts + pts[:1], fill=colour, width=int(grow * 2), joint="curve")
    for x, y in pts:
        d.ellipse([x - grow, y - grow, x + grow, y + grow], fill=colour)


def stickers(w=288, h=256):
    """Three die-cut stickers, each with its white edge: a yellow star, a smiling face, a blue bolt."""
    W, H = w * SS, h * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = W / 288.0
    # the star, the largest, tipped a little
    star = _turned(_star(70 * u), 104 * u, 150 * u, -12)
    _fat(d, star, WHITE, 13 * u)
    _fat(d, star, (255, 205, 60, 255), 3 * u)
    d.polygon(_turned(_star(34 * u), 98 * u, 144 * u, -12), fill=(255, 232, 130, 255))
    # the face: a coral disc with two eyes and a smile
    cx, cy, r = 214 * u, 84 * u, 44 * u
    d.ellipse([cx - r - 9 * u, cy - r - 9 * u, cx + r + 9 * u, cy + r + 9 * u], fill=WHITE)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 128, 104, 255))
    for sx in (-1, 1):
        d.ellipse([cx + sx * 16 * u - 6 * u, cy - 16 * u, cx + sx * 16 * u + 6 * u, cy - 1 * u], fill=(70, 40, 50, 255))
    d.arc([cx - 24 * u, cy - 20 * u, cx + 24 * u, cy + 26 * u], 25, 155, fill=(70, 40, 50, 255), width=int(6 * u))
    # the bolt, on a blue lozenge
    bx, by = 204 * u, 196 * u
    loz = _turned([(-52 * u, -26 * u), (52 * u, -26 * u), (52 * u, 26 * u), (-52 * u, 26 * u)], bx, by, 9)
    _fat(d, loz, WHITE, 14 * u)
    _fat(d, loz, (72, 132, 226, 255), 5 * u)
    bolt = [(10, -24), (-22, 4), (-3, 4), (-12, 24), (22, -6), (3, -6)]
    d.polygon(_turned([(x * u * 1.05, y * u * 1.05) for x, y in bolt], bx, by, 9), fill=(255, 226, 96, 255))
    return im


if __name__ == "__main__":
    A.begin("chairs", "chair-tier-02-v1")
    A.atlas({"X0": ((16, 110, 108), (78, 204, 186)),         # TEAL   the fabric: the desk's mint, a tone deeper
             "X1": ((204, 70, 58), (255, 150, 126)),         # CORAL  the knobs, as the desk's
             "X2": ((150, 156, 168), (238, 240, 246))})      # GREY   the pale plastic frame
    A.save("stickers", stickers())
