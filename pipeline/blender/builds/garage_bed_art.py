# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches and pictures of the garage bed (C83): raw pallet pine, a cheap ticked mattress, the
tomato-red duvet, a cream pillow, a mustard crate, three old books, pizza-box cardboard, cheese and
crust, black plastic, the purple energy can, a white cable; and the printed things: the pizza
brand (CRUST FUND), the can (SUBFUEL), the clock's blinking 12:00, the books' spines."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import props_artlib as A

BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"


def text(d, xy, s, font, fill, anchor="mm"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


def lid_logo(w=900, h=900):
    """The pizza lid's print: a big red disc with a coin-pizza and CRUST FUND in white."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    red, white, yellow = (214, 58, 44, 255), (250, 244, 230, 255), (246, 196, 60, 255)
    d.ellipse((90, 70, w - 90, h - 110), fill=red)
    # the coin-pizza: a yellow disc with three pepperoni, a dollar-ish bar through it
    cx, cy, r = w // 2, int(h * 0.40), int(w * 0.17)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=yellow)
    for ax, ay in ((-0.38, -0.3), (0.35, -0.2), (-0.05, 0.38)):
        rr = int(r * 0.22)
        px, py = int(cx + ax * r), int(cy + ay * r)
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=red)
    text(d, (cx, int(h * 0.63)), "CRUST", ImageFont.truetype(BLACK, 120), white)
    text(d, (cx, int(h * 0.745)), "FUND", ImageFont.truetype(BLACK, 96), white)
    return img


def box_band(w=1200, h=160):
    """The band round a pizza box's sides: red, the name in white."""
    img = Image.new("RGBA", (w, h), (214, 58, 44, 255))
    d = ImageDraw.Draw(img)
    text(d, (w // 2, h // 2 + 4), "CRUST FUND  PIZZA", ImageFont.truetype(BLACK, 92), (250, 244, 230, 255))
    return img


def can_label(w=800, h=400):
    """SUBFUEL: the subscriber's energy drink, wrapped round the can (two repeats). Transparent where
    the purple can shows; a lime bolt and the name running up the can in white."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    lime, white = (140, 226, 70, 255), (250, 250, 250, 255)
    f = ImageFont.truetype(IMPACT, 104)
    for k in range(2):
        ox = k * w // 2
        bolt = [(ox + 120, 50), (ox + 50, 215), (ox + 100, 215), (ox + 40, 360), (ox + 170, 175), (ox + 115, 175), (ox + 165, 50)]
        d.polygon(bolt, fill=lime)
        layer = Image.new("RGBA", (h, 200), (0, 0, 0, 0))
        text(ImageDraw.Draw(layer), (h // 2, 100), "SUBFUEL", f, white)
        img.alpha_composite(layer.rotate(90, expand=True), (ox + 180, 0))
    return img


def clock_face(w=400, h=200):
    """The cheap clock's display, never set: 12:00 in fat red segments on black."""
    img = Image.new("RGBA", (w, h), (24, 18, 22, 255))
    d = ImageDraw.Draw(img)
    text(d, (w // 2, h // 2 + 6), "12:00", ImageFont.truetype(BLACK, 128), (255, 70, 50, 255))
    return img


def spines(w=900, h=300):
    """The books' spines, one band each, bottom to top: HOW TO GO VIRAL, a dictionary, a maths book."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BLACK, 62)
    text(d, (w // 2, int(h * 0.80)), "GO VIRAL!", f, (255, 214, 70, 255))
    text(d, (w // 2, int(h * 0.47)), "DICTIONARY", ImageFont.truetype(BLACK, 48), (240, 236, 226, 255))
    text(d, (w // 2, int(h * 0.15)), "MATHS 2", ImageFont.truetype(BLACK, 44), (240, 236, 226, 255))
    return img


def phone_screen(w=240, h=440):
    """A dark phone screen with one big crack."""
    img = Image.new("RGBA", (w, h), (30, 34, 48, 255))
    d = ImageDraw.Draw(img)
    pts = [(40, 60), (110, 170), (90, 250), (170, 330), (200, 420)]
    d.line(pts, fill=(170, 186, 210, 255), width=10)
    d.line([(110, 170), (210, 140)], fill=(170, 186, 210, 255), width=8)
    d.line([(90, 250), (20, 300)], fill=(170, 186, 210, 255), width=7)
    return img


if __name__ == "__main__":
    A.begin("garage-room", "garage-bed-v1")
    A.atlas({
        "X0": ((150, 108, 62), (224, 184, 124)),      # raw pallet pine, paler and greyer than the room's timber
        "X1": ((150, 164, 186), (214, 224, 236)),     # the mattress: pale blue-grey ticking
        "X2": ((128, 30, 30), (228, 76, 60)),         # the duvet: tomato red (#E0473A)
        "X3": ((206, 192, 156), (252, 244, 220)),     # the pillow: warm cream
        "X4": ((176, 112, 22), (248, 192, 70)),       # the crate: mustard (#E8B23A)
        "X5": ((26, 92, 104), (60, 160, 164)),        # book: teal
        "X6": ((150, 62, 30), (226, 112, 58)),        # book: brick orange
        "X7": ((30, 40, 84), (64, 82, 150)),          # book: navy
        "X8": ((150, 112, 66), (218, 176, 118)),      # pizza-box cardboard (#C49A62)
        "X9": ((220, 150, 40), (252, 214, 96)),       # cheese
        "X10": ((168, 104, 46), (226, 160, 86)),      # crust
        "X11": ((30, 30, 38), (74, 76, 90)),          # black plastic: the clock, the phone
        "X12": ((84, 28, 112), (176, 74, 210)),       # the energy can: purple
        "X13": ((180, 182, 190), (246, 246, 248)),    # white cable
    })
    A.save("lid-logo", lid_logo(), reduce=False)
    A.save("box-band", box_band(), reduce=False)
    A.save("can-label", can_label(), reduce=False)
    A.save("clock-face", clock_face(), reduce=False)
    A.save("spines", spines(), reduce=False)
    A.save("phone-screen", phone_screen(), reduce=False)
