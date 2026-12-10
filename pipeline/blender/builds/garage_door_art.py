# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the converted garage's door (C83): warm pine, the leaf's cream-grey, dark-grey
steel, black rubber, the opener's light plastic, the red release cord, the towel's blue, cardboard,
paper, sky, the leaf's outside, light galvanised plate; and two pictures: the note that says the
door is never opened, and the cardboard taped where the trick shot broke a pane."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import props_artlib as A

MARKER = "/System/Library/Fonts/Supplemental/MarkerFelt.ttc"
HAND = "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"


def font(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except OSError:
        return ImageFont.truetype(path, size)


def centred(d, text, f, cx, y, fill, angle=0):
    box = d.textbbox((0, 0), text, font=f)
    d.text((cx - (box[2] - box[0]) / 2 - box[0], y - box[1]), text, font=f, fill=fill)


def tape(img, cx, cy, w, h, angle, colour=(236, 226, 190, 200)):
    t = Image.new("RGBA", (int(w), int(h)), colour)
    t = t.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))


def note(w=1360, h=992):
    """A sheet of printer paper, marker on it, four bits of tape."""
    img = Image.new("RGBA", (w, h), (246, 244, 236, 255))
    d = ImageDraw.Draw(img)
    big = font(MARKER, 210, 1)
    mid = font(MARKER, 150, 1)
    small = font(HAND, 74)
    ink, red = (34, 36, 48, 255), (214, 52, 44, 255)
    centred(d, "STUDIO", big, w / 2, 70, ink)
    centred(d, "DO NOT OPEN", mid, w / 2, 340, red)
    d.line([(w * 0.2, 545), (w * 0.8, 532)], fill=red, width=16)
    centred(d, "(this door has not opened", small, w / 2, 620, ink)
    centred(d, "since 2019. leave it.)", small, w / 2, 720, ink)
    for cx, cy, a in ((70, 60, 38), (w - 70, 60, -35), (70, h - 60, -40), (w - 70, h - 60, 36)):
        tape(img, cx, cy, 230, 76, a)
    return img


def cardboard(w=1856, h=806):
    """A flattened box taped over a broken pane: two strips of brown tape, and the reason in marker."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (40, 34, 30, 235)
    f = font(MARKER, 150, 1)
    f2 = font(MARKER, 104, 1)
    centred(d, "TRICK SHOT #47", f, w / 2 + 30, 170, ink)
    centred(d, "(fail)", f2, w / 2 + 380, 400, (196, 50, 40, 235))
    # a fold line of the old box down the middle-left, faint
    d.line([(w * 0.31, 0), (w * 0.31, h)], fill=(120, 84, 46, 70), width=10)
    tan = (196, 150, 86, 225)
    for cx, cy, a, L in ((w * 0.5, 40, 1.5, w * 1.05), (w * 0.5, h - 44, -1.0, w * 1.05), (60, h / 2, 90, h * 1.1), (w - 60, h / 2, 88, h * 1.1)):
        tape(img, cx, cy, L, 92, a, tan)
    return img


if __name__ == "__main__":
    A.begin("garage-room", "garage-door-v1")
    A.atlas({
        "X0": ((150, 92, 46), (222, 154, 88)),        # warm pine (#C98A4B)
        "X1": ((176, 168, 148), (236, 230, 212)),     # the leaf: cream-grey (#D9D2BE)
        "X2": ((48, 52, 62), (98, 104, 120)),         # dark-grey steel (#4A4F5C)
        "X3": ((28, 28, 32), (62, 62, 68)),           # rubber
        "X4": ((128, 122, 114), (192, 186, 176)),     # the opener's warm light-grey plastic
        "X5": ((176, 44, 34), (244, 96, 76)),         # the red release (#E0473A)
        "X6": ((30, 86, 176), (76, 146, 236)),        # the towel (#2F7BE0)
        "X7": ((160, 120, 72), (214, 172, 112)),      # cardboard (#C49A62)
        "X8": ((218, 214, 204), (250, 248, 242)),     # paper, the opener's lens
        "X9": ((120, 170, 216), (204, 232, 250)),     # sky in the windows
        "X10": ((120, 114, 100), (170, 164, 148)),    # the leaf's outside
        "X11": ((84, 90, 102), (150, 156, 170)),      # galvanised plate: brackets, straps, bolts
    })
    A.save("note", note())
    A.save("cardboard", cardboard())
