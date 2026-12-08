# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 1, the starter desk: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t01_art.py
"""
import desk_v3_artlib as A

T = 1
TEAL, CREAM, GREY = (38, 150, 160), (236, 228, 204), (150, 146, 132)


def screen(w=360, h=280):
    """An old desktop: a teal ground, a grey bar, two windows and a column of icons."""
    im = A.ui(w, h, (56, 176, 180), (28, 128, 144))
    A.rounded(im, 0.0, 0.0, 1.0, 0.09, 0.0, (190, 188, 176, 255))
    A.rounded(im, 0.015, 0.014, 0.16, 0.076, 0.004, (150, 146, 132, 255))
    A.rounded(im, 0.84, 0.02, 0.98, 0.07, 0.004, (150, 146, 132, 255))
    for i, c in enumerate(((255, 214, 90), (255, 255, 255), (120, 200, 255), (255, 140, 120))):
        A.rounded(im, 0.045, 0.80 - i * 0.165, 0.125, 0.92 - i * 0.165, 0.008, A.rgba(c))
        A.line(im, [(0.05, 0.775 - i * 0.165), (0.12, 0.775 - i * 0.165)], (240, 250, 250, 255), 0.012)
    A.window(im, 0.22, 0.30, 0.74, 0.90, fill=(244, 244, 238), alpha=255, bar=(30, 60, 150), border=(120, 118, 108), dots=False, r=0.004)
    A.lines(im, 0.25, 0.34, 0.71, 0.80, 7, colours=((60, 60, 70), (110, 110, 120)), width=0.012, seed=4)
    A.window(im, 0.50, 0.14, 0.95, 0.58, fill=(250, 250, 246), alpha=255, bar=(30, 60, 150), border=(120, 118, 108), dots=False, r=0.004)
    A.bars(im, 0.54, 0.18, 0.91, 0.47, 7, colours=((255, 150, 60), (230, 70, 90)), seed=3)
    return A.screen_done(im, gloss=0.16, vignette=0.34)


def mat(w=220, h=180):
    """A foam mat: blue, a lighter wave across one corner."""
    im = A.ui(w, h, (46, 110, 190), (30, 84, 160))
    A.poly(im, [(0.0, 0.0), (0.62, 0.0), (0.30, 0.26), (0.0, 0.36)], (72, 150, 220, 255))
    A.poly(im, [(0.0, 0.0), (0.36, 0.0), (0.16, 0.14), (0.0, 0.20)], (120, 190, 240, 255))
    return im


def note(w=96, h=96):
    """A sticky note with three scribbled lines."""
    im = A.ui(w, h, (255, 232, 120), (250, 208, 84))
    A.lines(im, 0.14, 0.22, 0.86, 0.80, 3, colours=((90, 80, 60),), width=0.035, seed=2, indent=False, min_len=0.5)
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((28, 80, 150), (70, 150, 220)),          # MAT    the blue foam mat
                "X1": ((170, 36, 30), (250, 96, 70)),           # RED    the lamp
                "X2": ((126, 120, 104), (196, 190, 172)),       # KEYGREY the darker keys and trim
                "X3": ((236, 180, 60), (255, 244, 190)),        # BULB   the lamp's light
                "X4": ((40, 104, 150), (236, 240, 244))})       # MUG    blue below, white above
    A.save(T, "screen", screen())
    A.save(T, "keys", A.keys(560, 216, layout="tkl", cap=((196, 186, 160), (238, 230, 206)), gap=(92, 86, 72), legend=(110, 104, 92),
                             accent=(160, 154, 136), accents=[(0, 0), (1, 13), (2, 0), (2, 13), (3, 0), (3, 12), (4, 0), (4, 11), (5, 0), (5, 1), (5, 2), (5, 4), (5, 5), (5, 6), (5, 7)]))
    A.save(T, "mat", mat())
    A.save(T, "note", note())
