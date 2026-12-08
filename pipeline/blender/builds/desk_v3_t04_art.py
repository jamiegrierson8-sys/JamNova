# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 4, the pro gaming desk: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t04_art.py
"""
import numpy as np
from PIL import Image

import desk_v3_artlib as A

T = 4
VIOLET, LILAC, PINK, CYAN, CREAM = (150, 84, 255), (204, 170, 255), (255, 96, 200), (96, 214, 255), (240, 232, 210)
MODS = [(0, k) for k in range(1, 15)] + [(1, 13), (2, 0), (2, 13), (3, 0), (4, 0), (4, 11), (5, 0), (5, 1), (5, 2), (5, 4), (5, 5)]
ACCENT = [(0, 0), (3, 12), (4, 12), (5, 6), (5, 7), (5, 8)]


def keys(w=600, h=228):
    """Cream letters, charcoal keys round them, violet for escape, enter and the arrows."""
    kw = dict(layout="75", row_gap=0.13, key_gap=0.10)
    light = A.keys(w, h, cap=((196, 184, 158), CREAM), gap=(10, 10, 16), legend=(96, 88, 110), accent=VIOLET, accents=ACCENT, **kw)
    dark = A.keys(w, h, cap=((30, 31, 40), (62, 64, 80)), gap=(10, 10, 16), legend=(200, 190, 230), seed=2, **kw)
    which = A.keys(w, h, cap=((255, 255, 255), (255, 255, 255)), gap=(255, 255, 255), legend=None, accent=(0, 0, 0), accents=MODS, **kw)
    k = (np.asarray(which.convert("L")).astype(float) < 128)[..., None]
    return Image.fromarray(np.where(k, np.asarray(dark), np.asarray(light)).astype(np.uint8), "RGBA")


def game(w=480, h=272):
    """The main screen: a game at dusk, violet hills under an orange sun, a small interface."""
    return A.game(w, h, sky=((255, 150, 110), (64, 40, 150)), sun=(255, 226, 150), far=(120, 72, 200), near=(58, 36, 128), ground=(34, 22, 84), hud=CYAN, accent=PINK)


def chat(w=272, h=472):
    """The upright screen: a column of messages."""
    return A.chat(w, h, bg=((44, 30, 92), (18, 13, 42)), colours=(PINK, CYAN, (255, 214, 110), LILAC), head=(84, 52, 170), n=13, seed=5)


def mat(w=570, h=175):
    """The desk mat: indigo felt, a stitched violet line inside its edge, our pulse mark in one corner."""
    im = A.ui(w, h, (46, 40, 86), (34, 30, 68))
    a = h / w
    A.rounded(im, 0.012, 0.012 / a * a + 0.03, 0.988, 0.97, 0.02, (120, 84, 220, 255))
    A.rounded(im, 0.0155, 0.045, 0.9845, 0.955, 0.018, (40, 35, 77, 255))
    mark = A.zigzag_mark(96, (96, 78, 170))
    A.paste(im, mark, 0.935, 0.24, 0.07)
    return im


def pad(w=150, h=150):
    """A macro pad: nine lit keys."""
    im = A.ui(w, h, (20, 20, 28), (12, 12, 18))
    A.tiles(im, 0.06, 0.06, 0.94, 0.94, 3, 3, (VIOLET, LILAC, PINK, CYAN, (255, 255, 255)), gap=0.22, r=0.16, seed=6, lit=1.0)
    return im


def back(w=560, h=96):
    """The back of the drawer case: a plain plate with two louvred vents and four screws."""
    im = A.ui(w, h, (58, 62, 76), (40, 43, 54))
    for cx in (0.26, 0.74):
        v = A.slats(150, 56, 5, lip=(104, 108, 124))
        A.paste(im, v, cx, 0.5, 0.26)
    for cx, cy in ((0.03, 0.2), (0.03, 0.8), (0.97, 0.2), (0.97, 0.8), (0.5, 0.2), (0.5, 0.8)):
        A.disc(im, cx, cy, 0.008, (130, 136, 150, 255))
    return im


if __name__ == "__main__":
    A.atlas(T, {"OAK": ((98, 56, 26), (208, 144, 80)),          # a warmer, deeper oak than the shared cell
                "X0": ((112, 48, 236), (198, 152, 255)),        # GLOW    the violet light
                "X1": ((22, 20, 46), (60, 54, 108)),            # INDIGO  the mat
                "X2": ((66, 40, 150), (132, 98, 214)),          # PAD     violet cushions and trim
                "X3": ((30, 32, 42), (78, 82, 98))})            # CHAR    powder-coated charcoal steel
    A.save(T, "keys", keys())
    A.save(T, "kbglow", A.sweep(256, 96, [VIOLET, PINK, VIOLET, CYAN]))
    A.save(T, "game", game())
    A.save(T, "chat", chat())
    A.save(T, "mat", mat())
    A.save(T, "pad", pad())
    A.save(T, "back", back())
    A.save(T, "slots", A.slats(340, 50, 6, lip=(96, 100, 118), share=0.55, upright=True))
