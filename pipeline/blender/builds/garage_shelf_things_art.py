# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The pictures of the garage shelf things (C83): the marker on the home-made play button award, the
cover of GET FAMOUS BY TUESDAY, the piggy bank's label, snout and plaster, the trophy's plaque and its
price sticker. Bold and few, read from across the room."""
import math

import numpy as np
from PIL import Image, ImageDraw

import garage_posters_art as G
import props_artlib as A
from garage_posters_art import CONDENSED, IMPACT, MARKER, brush_line, centred, done, new, s, text, width

G.PX = 360          # these things are small and get far more texels a stud than the posters

INK = (30, 28, 36)
RED = (214, 44, 38)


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
    img = new(W, H, (234, 178, 52, 255))
    d = ImageDraw.Draw(img)
    # a red starburst behind the top corner
    cx, cy, r = W - 0.28, 0.3, 0.26
    pts = []
    for k in range(24):
        a = k * math.pi / 12
        rr = r if k % 2 == 0 else r * 0.72
        pts.append((s(cx + rr * math.cos(a)), s(cy + rr * math.sin(a))))
    d.polygon(pts, fill=(214, 52, 42, 255))
    centred(img, "NEW!", IMPACT, 0.11, cx, cy + 0.055, (250, 246, 236))
    text(img, "GET", IMPACT, 0.22, 0.1, 0.45, (214, 52, 42))
    cap = 0.4
    while width("FAMOUS", IMPACT, cap, 0.01) > W - 0.16:
        cap -= 0.01
    text(img, "FAMOUS", IMPACT, cap, 0.08, 0.5 + cap + 0.02, INK, track=0.01)
    text(img, "BY", IMPACT, 0.22, 0.1, 0.5 + cap + 0.3, (214, 52, 42))
    cap2 = 0.4
    while width("TUESDAY", IMPACT, cap2, 0.01) > W - 0.16:
        cap2 -= 0.01
    text(img, "TUESDAY", IMPACT, cap2, 0.08, 0.5 + cap + 0.36 + cap2, INK, track=0.01)
    centred(img, "A 3-DAY PLAN", CONDENSED, 0.06, W / 2, H - 0.08, INK, track=0.01)
    return done(img)


def pig_label(W=0.78, H=0.24):
    rng = np.random.default_rng(8)
    img = new(W, H)
    d = ImageDraw.Draw(img)
    d.polygon([(s(0.02), s(0.03)), (s(W - 0.01), s(0.0)), (s(W - 0.03), s(H - 0.02)), (s(0.0), s(H))], fill=(232, 214, 164, 255))
    centred(img, "STUDIO FUND", MARKER, 0.12, W / 2, H / 2 + 0.06, INK, track=0.005, rng=rng, wobble=0.002, turn=2.0)
    return done(img)


def plaster(W=0.6, H=0.6):
    """The plaster's pad and its holes, laid lengthways along the picture's x (turned on in the paint)."""
    img = new(W, H)
    d = ImageDraw.Draw(img)
    d.rectangle((s(W / 2 - 0.09), s(H / 2 - 0.065), s(W / 2 + 0.09), s(H / 2 + 0.065)), fill=(246, 230, 214, 255))
    for x in (-0.2, -0.15, 0.15, 0.2):
        for y in (-0.035, 0.035):
            r = 0.012
            d.ellipse((s(W / 2 + x - r), s(H / 2 + y - r), s(W / 2 + x + r), s(H / 2 + y + r)), fill=(176, 120, 86, 255))
    # and the crack running out from under it
    d.line([(s(W / 2 + 0.27), s(H / 2 - 0.02)), (s(W / 2 + 0.29), s(H / 2 + 0.03))], fill=(120, 40, 70, 255), width=s(0.012))
    return done(img)


def snout(W=0.44, H=0.44):
    img = new(W, H)
    d = ImageDraw.Draw(img)
    for sx in (-1, 1):
        x, y = W / 2 + sx * 0.07, H / 2 + 0.04
        d.ellipse((s(x - 0.035), s(y - 0.05), s(x + 0.035), s(y + 0.05)), fill=(150, 56, 86, 255))
    return done(img)


def plaque(W=0.48, H=0.17):
    img = new(W, H)
    centred(img, "PARTICIPANT", IMPACT, 0.07, W / 2, H / 2 + 0.035, INK, track=0.006)
    return done(img)


def sticker(W=0.16, H=0.16):
    img = new(W, H)
    d = ImageDraw.Draw(img)
    d.ellipse((s(0.01), s(0.01), s(W - 0.01), s(H - 0.01)), fill=(250, 120, 40, 255))
    centred(img, "0.99", CONDENSED, 0.04, W / 2, H / 2 + 0.02, (255, 255, 255))
    return done(img)


if __name__ == "__main__":
    A.begin("garage-room", "garage-shelf-things-v1")
    A.atlas({
        "X0": ((170, 126, 78), (204, 162, 108)),       # cardboard (#C49A62)
        "X1": ((168, 176, 190), (228, 234, 242)),      # tin foil
        "X2": ((214, 102, 138), (248, 148, 176)),      # the pink pig (#F08CA8)
        "X3": ((206, 158, 118), (236, 196, 156)),      # sticking plaster
        "X4": ((206, 150, 36), (244, 190, 66)),        # the book's mustard cover (#E8B23A)
        "X5": ((226, 214, 186), (246, 238, 216)),      # pages
        "X6": ((196, 136, 24), (252, 208, 72)),        # gold plastic
        "X7": ((212, 208, 202), (244, 242, 238)),      # fake marble
        "X8": ((40, 40, 50), (72, 72, 84)),            # the black plinth
    })
    A.save("award", award(), reduce=False)
    A.save("book", book(), reduce=False)
    A.save("pig-label", pig_label(), reduce=False)
    A.save("plaster", plaster(), reduce=False)
    A.save("snout", snout(), reduce=False)
    A.save("plaque", plaque(), reduce=False)
    A.save("sticker", sticker(), reduce=False)
