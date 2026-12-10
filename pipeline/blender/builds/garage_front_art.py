# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the converted garage's front wall (C83), the hand-made door sign (marker on a bit
of box, taped on) and the home-made lightning bolt printed on the hoodie."""
import math

from PIL import Image, ImageDraw, ImageFont

import props_artlib as A

MARKER = "/System/Library/Fonts/Supplemental/MarkerFelt.ttc"
BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


def fit(d, text, font_path, width, start, index=0):
    size = start
    while size > 8:
        f = ImageFont.truetype(font_path, size, index=index)
        b = d.textbbox((0, 0), text, font=f)
        if b[2] - b[0] <= width:
            return f, b
        size -= 2
    return f, b


def door_sign(w=1020, h=690):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # the box's printed fold line and a faint flap edge, then the marker
    d.rectangle([0, int(h * 0.86), w, int(h * 0.88)], fill=(150, 112, 66, 120))
    lines = [("STUDIO", (206, 44, 36, 255), 0.84, 0.05, 300),
             ("DO NOT DISTURB", (28, 26, 30, 255), 0.88, 0.47, 140),
             ("(THAT MEANS YOU MUM)", (28, 26, 30, 255), 0.7, 0.71, 90)]
    for text, col, share, top, start in lines:
        f, b = fit(d, text, MARKER, int(w * share), start, index=1)
        x = (w - (b[2] - b[0])) / 2 - b[0]
        d.text((x, h * top - b[1]), text, font=f, fill=col, stroke_width=2, stroke_fill=col)
    # underline STUDIO twice, wobbly
    for k, yy in enumerate((0.43, 0.455)):
        pts = [(w * 0.16 + i * w * 0.68 / 12, h * yy + 6 * math.sin(i * 1.3 + k)) for i in range(13)]
        d.line(pts, fill=(206, 44, 36, 255), width=9)
    # tape at the top corners
    for cx, a in ((70, 30), (w - 70, -30)):
        tape = Image.new("RGBA", (220, 70), (214, 214, 206, 190))
        tape = tape.rotate(a, expand=True)
        img.alpha_composite(tape, (int(cx - tape.width / 2), -10))
    return img


def bolt(w=400, h=400):
    """A chunky lightning bolt in a circle: someone's first logo, screen-printed in plum and white."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([20, 20, w - 20, h - 20], fill=(110, 63, 107, 255))
    pts = [(0.58, 0.12), (0.30, 0.55), (0.48, 0.55), (0.38, 0.90), (0.72, 0.42), (0.53, 0.42), (0.66, 0.12)]
    d.polygon([(x * w, y * h) for x, y in pts], fill=(250, 244, 230, 255))
    return img


if __name__ == "__main__":
    A.begin("garage-room", "garage-front-v1")
    A.atlas({
        "X0": ((86, 46, 82), (124, 72, 118)),        # plum wallpaper (#6E3F6B)
        "X1": ((214, 208, 194), (246, 242, 232)),    # warm white trim (#F2EEE4)
        "X2": ((196, 186, 160), (232, 222, 198)),    # cream weatherboard outside
        "X3": ((44, 118, 114), (76, 158, 152)),      # dusty teal door (#3F8F8C)
        "X4": ((170, 128, 80), (210, 166, 110)),     # cardboard (#C49A62)
        "X5": ((160, 130, 64), (214, 182, 106)),     # brass-ish hinges, hook, handle
        "X6": ((210, 150, 44), (240, 188, 70)),      # mustard hoodie (#E8B23A)
    })
    A.save("door-sign", door_sign(), reduce=False)
    A.save("bolt", bolt(), reduce=False)
