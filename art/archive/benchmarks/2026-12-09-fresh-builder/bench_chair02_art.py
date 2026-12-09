# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 2 (benchmark build), the student's task chair: its swatch atlas and the stickers on its back.

    cd pipeline/blender/builds && uv run -q bench_chair02_art.py
"""
import math

from PIL import Image, ImageDraw

import props_artlib as A

YELLOW, CORAL, BLUE, MINT, INK, PAPER = (255, 208, 70), (246, 112, 92), (88, 142, 230), (150, 224, 204), (58, 64, 92), (252, 250, 244)


def star(cx, cy, r, turn=0.0, inner=0.46):
    return [(cx + (r if k % 2 == 0 else r * inner) * math.sin(turn + k * math.pi / 5), cy - (r if k % 2 == 0 else r * inner) * math.cos(turn + k * math.pi / 5)) for k in range(10)]


def stickers(w=1024, h=768):
    """Three stickers, overlapping as they were stuck on over a term: a smiling sun, a star, a small heart-less dot."""
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    def layer(draw_fn, turn=0.0, centre=None):
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        draw_fn(ImageDraw.Draw(lay))
        if turn:
            lay = lay.rotate(turn, resample=Image.BICUBIC, center=centre)
        im.alpha_composite(lay)

    u = w * S / 1024.0

    def blue(d):                                                  # a rounded label with a star, stuck on first
        d.rounded_rectangle((70 * u, 360 * u, 560 * u, 630 * u), 40 * u, fill=PAPER)
        d.rounded_rectangle((90 * u, 380 * u, 540 * u, 610 * u), 26 * u, fill=BLUE)
        d.polygon(star(205 * u, 495 * u, 82 * u, 0.2), fill=PAPER)
        for k in range(3):
            d.rounded_rectangle((320 * u, (432 + k * 50) * u, (500 - k * 40) * u, (458 + k * 50) * u), 13 * u, fill=PAPER)
    layer(blue, turn=-9, centre=(315 * u, 495 * u))

    def sun(d):                                                   # the one you see from across the room
        cx, cy, r = 610 * u, 320 * u, 250 * u
        d.ellipse((cx - r - 24 * u, cy - r - 24 * u, cx + r + 24 * u, cy + r + 24 * u), fill=PAPER)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW)
        d.ellipse((cx - r + 18 * u, cy - r + 18 * u, cx + r - 18 * u, cy + r - 18 * u), outline=(255, 232, 150), width=int(10 * u))
        for sx in (-1, 1):
            d.ellipse((cx + sx * 88 * u - 30 * u, cy - 95 * u, cx + sx * 88 * u + 30 * u, cy - 5 * u), fill=INK)
            d.ellipse((cx + sx * 150 * u - 34 * u, cy + 22 * u, cx + sx * 150 * u + 34 * u, cy + 66 * u), fill=(255, 150, 110))
        d.arc((cx - 120 * u, cy - 70 * u, cx + 120 * u, cy + 130 * u), 22, 158, fill=INK, width=int(26 * u))
    layer(sun, turn=8, centre=(610 * u, 320 * u))

    def dot(d):                                                   # a small coral one over the sun's rim
        cx, cy, r = 885 * u, 560 * u, 96 * u
        d.ellipse((cx - r - 16 * u, cy - r - 16 * u, cx + r + 16 * u, cy + r + 16 * u), fill=PAPER)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=CORAL)
        d.polygon(star(cx, cy, 62 * u, -0.3), fill=PAPER)
    layer(dot)
    return im.resize((w, h), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("chairs", "chair-tier-02-bench")
    A.atlas({"X0": ((8, 86, 100), (58, 196, 186)),         # TEAL     the fabric of the seat and the back pad
             "X1": ((146, 152, 164), (240, 242, 246)),      # PLASTIC  the light grey frame: shell, pan, base
             "X2": ((30, 32, 40), (92, 96, 110)),           # DARKP    the stalk, the mechanism, the castors
             "X3": ((176, 70, 54), (252, 132, 104))})       # CORAL    the lever's paddle
    A.save("stickers", stickers(), reduce=False)
