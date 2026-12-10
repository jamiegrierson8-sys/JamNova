# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The pictures of the stripped-back garage shelf things (C84): the marker on the home-made play button
award, the tomato-red cover of GET FAMOUS BY TUESDAY, the trophy's plaque. Bold and few."""
import math

import numpy as np
from PIL import Image, ImageDraw

import garage_posters_v2_art as G
import props_artlib as A
from garage_posters_v2_art import CONDENSED, IMPACT, MARKER, brush_line, centred, done, new, s, text, width

G.PX = 360          # these things are small and get far more texels a stud than the posters

INK = (44, 50, 72)              # dark slate ink
RED = (224, 71, 58)             # tomato #E0473A
WARM = (242, 238, 228)          # warm white #F2EEE4


def award(W=1.5, H=1.2):
    rng = np.random.default_rng(2)
    img = new(W, H)
    d = ImageDraw.Draw(img)
    # a fat play triangle of our own, coloured in with red marker on the foil
    cx, cy = W / 2 + 0.04, H - 0.78
    pts = [(cx - 0.2, cy - 0.25), (cx + 0.27, cy), (cx - 0.2, cy + 0.25)]
    d.polygon([(s(x), s(y)) for x, y in pts], fill=RED + (255,))
    brush_line(d, pts + [pts[0]], RED, 0.06, rng, 0.006)
    cap = 0.17
    while width("100 SUBS SOON", MARKER, cap, 0.01) > W - 0.12:
        cap -= 0.005
    centred(img, "100 SUBS SOON", MARKER, cap, W / 2, H - 0.11, INK, track=0.01, rng=rng, wobble=0.004, turn=2.0)
    return done(img)


def book(W=1.2, H=1.62):
    img = new(W, H, RED + (255,))
    text(img, "GET", IMPACT, 0.22, 0.1, 0.34, INK)
    cap = 0.4
    while width("FAMOUS", IMPACT, cap, 0.01) > W - 0.16:
        cap -= 0.01
    text(img, "FAMOUS", IMPACT, cap, 0.08, 0.38 + cap + 0.02, WARM, track=0.01)
    text(img, "BY", IMPACT, 0.22, 0.1, 0.38 + cap + 0.3, INK)
    cap2 = 0.4
    while width("TUESDAY", IMPACT, cap2, 0.01) > W - 0.16:
        cap2 -= 0.01
    text(img, "TUESDAY", IMPACT, cap2, 0.08, 0.38 + cap + 0.36 + cap2, WARM, track=0.01)
    centred(img, "A 3-DAY PLAN", CONDENSED, 0.06, W / 2, H - 0.1, WARM, track=0.01)
    return done(img)


def plaque(W=0.48, H=0.17):
    img = new(W, H)
    centred(img, "PARTICIPANT", IMPACT, 0.07, W / 2, H / 2 + 0.035, INK, track=0.006)
    return done(img)


if __name__ == "__main__":
    A.begin("garage-room", "garage-shelf-things-v2")
    A.atlas({
        "X0": ((170, 126, 78), (204, 162, 108)),       # cardboard (#C49A62)
        "X1": ((168, 176, 190), (228, 234, 242)),      # tin foil
        "X2": ((190, 56, 44), (232, 82, 66)),          # the book's tomato-red cover (#E0473A)
        "X3": ((226, 220, 206), (244, 240, 230)),      # pages, warm white
        "X4": ((196, 140, 40), (242, 200, 86)),        # gold plastic
        "X5": ((222, 218, 208), (244, 240, 230)),      # the base, warm white
        "X6": ((58, 66, 92), (86, 98, 130)),           # the plinth, slate
    })
    A.save("award", award(), reduce=False)
    A.save("book", book(), reduce=False)
    A.save("plaque", plaque(), reduce=False)
