# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the converted garage's storage (C83): blue-grey steel, lighter steel decks,
cardboard new and old, tin, the mustard mop bucket, the red merch shirt, the orange extension lead,
black, paper, green-screen lime, tape; and the labels, in marker, that tell the story."""
from PIL import Image, ImageDraw, ImageFont

import props_artlib as A

MARKER = "/System/Library/Fonts/Supplemental/MarkerFelt.ttc"
BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
INK, RED = (36, 32, 34, 240), (200, 46, 38, 240)


def font(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except OSError:
        return ImageFont.truetype(path, size)


def lines(w, h, rows, bg=(0, 0, 0, 0), angle=0.0):
    """Rows of (text, size as a share of the height, colour), centred, in marker."""
    img = Image.new("RGBA", (w, h), bg)
    d = ImageDraw.Draw(img)
    sizes = [int(h * s) for _, s, _ in rows]
    total = sum(sizes) * 1.05
    y = (h - total) / 2
    for (text, _s, col), size in zip(rows, sizes):
        f = font(MARKER, size, 1)
        box = d.textbbox((0, 0), text, font=f)
        tw = box[2] - box[0]
        if tw > w * 0.94:
            f = font(MARKER, int(size * w * 0.94 / tw), 1)
            box = d.textbbox((0, 0), text, font=f)
            tw = box[2] - box[0]
        d.text(((w - tw) / 2 - box[0], y - box[1] + (size - (box[3] - box[1])) / 2), text, font=f, fill=col)
        y += size * 1.05
    if angle:
        img = img.rotate(angle, resample=Image.BICUBIC)
    return img


def tin_label(w=640, h=336):
    img = Image.new("RGBA", (w, h), (238, 236, 226, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, int(h * 0.62), w, h], fill=(123, 211, 74, 255))
    f = font(BLACK, int(h * 0.2))
    for text, y in (("CHROMA", 0.06), ("GREEN", 0.31)):
        box = d.textbbox((0, 0), text, font=f)
        d.text(((w - (box[2] - box[0])) / 2 - box[0], h * y - box[1]), text, font=f, fill=(40, 44, 52, 255))
    f2 = font(BLACK, int(h * 0.15))
    box = d.textbbox((0, 0), "1 COAT!", font=f2)
    d.text(((w - (box[2] - box[0])) / 2 - box[0], h * 0.7 - box[1]), "1 COAT!", font=f2, fill=(255, 255, 255, 255))
    return img


def shirt(w=640, h=640):
    """The print on the folded merch shirt: a mustard star and a word."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    import math
    cx, cy, R, r = w / 2, h * 0.58, w * 0.26, w * 0.11
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rad = R if k % 2 == 0 else r
        pts.append((cx + rad * math.cos(a), cy - rad * math.sin(a)))
    d.polygon(pts, fill=(240, 186, 64, 255))
    f = font(BLACK, int(h * 0.13))
    text = "LEGEND"
    box = d.textbbox((0, 0), text, font=f)
    d.text(((w - (box[2] - box[0])) / 2 - box[0], h * 0.12 - box[1]), text, font=f, fill=(250, 246, 236, 255))
    # the collar, a dark scoop at the top edge
    d.ellipse([w * 0.36, -h * 0.08, w * 0.64, h * 0.08], fill=(150, 34, 28, 255))
    return img


if __name__ == "__main__":
    A.begin("garage-room", "garage-storage-v1")
    A.atlas({
        "X0": ((92, 100, 116), (156, 164, 180)),      # boltless steel, blue-grey (#7E8798)
        "X1": ((128, 134, 148), (196, 202, 212)),     # the decks, a step lighter
        "X2": ((160, 120, 72), (214, 172, 112)),      # cardboard (#C49A62)
        "X3": ((136, 98, 58), (190, 146, 92)),        # older cardboard
        "X4": ((138, 144, 154), (210, 214, 220)),     # tin
        "X5": ((196, 138, 28), (246, 194, 72)),       # the mop bucket, mustard (#E8B23A)
        "X6": ((176, 44, 34), (240, 96, 76)),         # the merch shirt, tomato (#E0473A)
        "X7": ((206, 96, 30), (250, 152, 64)),        # the extension lead, orange
        "X8": ((26, 26, 30), (58, 58, 64)),           # black plastic: feet, plug
        "X9": ((218, 214, 204), (250, 248, 242)),     # paper
        "X10": ((92, 170, 56), (140, 220, 90)),       # green-screen lime (#7BD34A)
        "X11": ((170, 140, 96), (220, 196, 150)),     # brown tape
    })
    A.save("xmas", lines(880, 380, [("XMAS", 0.5, RED), ("(lights work?)", 0.24, INK)]))
    A.save("cables", lines(920, 400, [("CABLES??", 0.5, INK), ("do not untangle", 0.22, INK)]))
    A.save("merch", lines(960, 440, [("MERCH x200", 0.42, INK), ("(0 sold)", 0.3, RED)]))
    A.save("trophies", lines(780, 340, [("OLD TROPHIES", 0.42, INK), ("(none)", 0.3, INK)]))
    A.save("mum", lines(1120, 520, [("MUM'S STUFF", 0.4, INK), ("DO NOT TOUCH", 0.3, RED)]))
    A.save("eggs", lines(880, 420, [("EGG BOXES", 0.42, INK), ("(soundproofing)", 0.26, INK)]))
    A.save("crush", lines(600, 264, [("FRAGILE", 0.42, RED), ("DO NOT CRUSH", 0.3, INK)]))
    A.save("tin", tin_label(640, 336))
    A.save("shirt", shirt(640, 640))
