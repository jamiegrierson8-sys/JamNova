# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Desk tier 1, fourth version (C87), the door desk: its swatch atlas and pictures.

    cd pipeline/blender/builds && uv run -q desk_t01_v4_art.py
"""
from PIL import Image, ImageDraw

import props_artlib as A

PAPER, INK, RED, GREY = (232, 232, 224), (60, 62, 74), (226, 60, 44), (150, 152, 160)


def screen(w=448, h=344):
    """An invented channel page that is going badly: one grey video, a flat-lining chart, a sad face."""
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 44), fill=(52, 96, 190))                         # a title bar
    d.rectangle((14, 12, 150, 32), fill=(222, 232, 250))
    d.ellipse((w - 40, 10, w - 16, 34), fill=(255, 196, 36))
    d.rectangle((22, 66, 232, 196), fill=(96, 100, 116))                   # the one video: grey, with a play mark
    d.polygon(((108, 104), (108, 158), (156, 131)), fill=PAPER)
    d.rectangle((22, 206, 190, 220), fill=INK)
    d.rectangle((22, 230, 120, 240), fill=GREY)
    d.rectangle((256, 66, w - 22, 196), fill=(250, 250, 246), outline=GREY, width=3)      # views: a line that falls and stays down
    pts = [(268, 92), (300, 110), (322, 150), (350, 176), (380, 180), (w - 34, 180)]
    d.line(pts, fill=RED, width=7, joint="curve")
    cx, cy, r = 340, 262, 46                                               # a sad face
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 206, 60), outline=INK, width=5)
    d.ellipse((cx - 22, cy - 18, cx - 10, cy - 4), fill=INK)
    d.ellipse((cx + 10, cy - 18, cx + 22, cy - 4), fill=INK)
    d.arc((cx - 24, cy + 8, cx + 24, cy + 40), 200, 340, fill=INK, width=6)
    for i in range(3):                                                     # three bars for the count that is nearly nothing
        d.rectangle((22, 262 + i * 22, 22 + (150, 60, 20)[i], 276 + i * 22), fill=(GREY, GREY, RED)[i])
    return im


def keys(w=420, h=150):
    """Yellowed keys, some of them gone: dark holes where they were."""
    im = A.keys(w, h, layout="75", cap=((176, 166, 138), (232, 224, 198)), gap=(96, 90, 76), legend=(124, 116, 98), accent=(150, 152, 150),
                accents=[(0, 0)], key_gap=0.12)
    im = im.convert("RGB") if isinstance(im, Image.Image) else Image.fromarray(im)
    d = ImageDraw.Draw(im)
    cw, ch = w / 15.2, h / 6.0
    for row, col in ((1, 3), (2, 9), (2, 10), (4, 5), (3, 12)):
        x, y = 6 + col * cw, 3 + row * ch
        d.rectangle((x, y, x + cw - 2, y + ch - 2), fill=(44, 40, 36))
        d.rectangle((x + cw * 0.35, y + ch * 0.35, x + cw * 0.6, y + ch * 0.6), fill=(96, 88, 72))
    return im


if __name__ == "__main__":
    A.begin("desks", "desk-tier-01-v4")
    A.atlas({"X0": ((10, 112, 104), (44, 196, 172)),         # TEAL    the door's paint
             "X1": ((226, 150, 6), (255, 214, 48)),          # YELLOW  the crates
             "X2": ((150, 110, 70), (214, 172, 120)),        # CARD    pizza boxes, the scrap, the shim
             "X3": ((150, 156, 166), (226, 230, 236)),       # TAPE    silver tape
             "X4": ((96, 52, 160), (150, 96, 220)),          # PURPLE  a phone book
             "X5": ((214, 96, 20), (250, 150, 50))})         # ORANGE  a phone book
    A.save("screen", screen())
    A.save("keys", keys())
