# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Room extras (rugs, armchair, tables, lamp, cabinet, awards): the swatch atlas and the milestone card.
Everything else drawn on the pieces is painted by position in `room_extras.paint`.

    cd pipeline/blender/builds && uv run -q room_extras_art.py
"""
from PIL import Image, ImageDraw, ImageFont

import props_artlib as A


def font(size):
    for path in ("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def card():
    """The framed milestone card: invented wording, no real mark."""
    w, h = 336, 520
    im = Image.new("RGB", (w, h), (252, 246, 232))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, w - 15, h - 15), outline=(28, 140, 146), width=7)
    d.ellipse((w // 2 - 62, 44, w // 2 + 62, 168), fill=(240, 108, 86))
    d.polygon([(w // 2 - 24, 72), (w // 2 - 24, 140), (w // 2 + 38, 106)], fill=(252, 246, 232))
    f = font(124)
    d.text((w // 2, 262), "100K", font=f, fill=(240, 108, 86), anchor="mm")
    d.rectangle((60, 336, w - 60, 344), fill=(240, 186, 60))
    d.text((w // 2, 392), "JAM CREW", font=font(50), fill=(28, 140, 146), anchor="mm")
    d.text((w // 2, 452), "high five club", font=font(30), fill=(110, 96, 86), anchor="mm")
    A.save("card", im, reduce=False)


if __name__ == "__main__":
    A.begin("furnishings", "room-extras-v1")
    A.atlas({"X0": ((176, 58, 46), (252, 124, 98)),         # CORAL    the sofa's coral
             "X1": ((204, 196, 182), (253, 249, 240)),      # CREAM
             "X2": ((12, 96, 106), (78, 196, 194)),         # TEAL
             "X3": ((170, 132, 84), (242, 214, 164)),       # BIRCH
             "X4": ((98, 130, 100), (188, 214, 186)),       # SAGE
             "X5": ((190, 128, 22), (252, 208, 88)),        # MUSTARD
             "X6": ((70, 76, 88), (198, 204, 214)),         # METAL    stands
             "X7": ((246, 216, 150), (255, 252, 234)),      # WARM     lit shades
             "X8": ((30, 88, 56), (124, 196, 112)),         # FOREST   leaves
             "X9": ((150, 78, 48), (228, 144, 100)),        # TERRA    pots
             "X10": ((142, 84, 40), (232, 166, 98)),        # HONEY    warm wood
             "X11": ((98, 52, 196), (116, 226, 255)),       # GEM      violet to cyan
             "X12": ((118, 126, 142), (240, 244, 250)),     # SILVER
             "X13": ((172, 114, 20), (255, 224, 112)),      # GOLDEN
             "X14": ((34, 74, 170), (96, 160, 250))})       # BLUE     game boxes
    card()
