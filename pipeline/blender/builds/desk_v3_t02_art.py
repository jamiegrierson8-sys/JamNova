# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 2, the student desk: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/desk_v3_t02_art.py
"""
import numpy as np

import desk_v3_artlib as A

T = 2
MINT, MINT_D, CORAL, YELLOW, BLUE, INK = (150, 224, 204), (84, 176, 158), (250, 120, 100), (255, 214, 96), (96, 150, 232), (62, 70, 96)


def screen(w=464, h=264):
    """Homework: an essay with a picture in it, a column of notes, a call in the corner; a soft sky behind."""
    im = A.ui(w, h, (156, 214, 236), (236, 200, 214))
    A.poly(im, [(0.0, 0.0), (0.0, 0.26), (0.24, 0.40), (0.52, 0.22), (0.78, 0.36), (1.0, 0.24), (1.0, 0.0)], (130, 196, 186, 255))
    A.rounded(im, 0.0, 0.0, 1.0, 0.085, 0.0, (250, 250, 255, 235))
    for i, c in enumerate((CORAL, MINT_D, YELLOW, BLUE, (200, 204, 216))):
        A.rounded(im, 0.39 + i * 0.047, 0.016, 0.39 + i * 0.047 + 0.034, 0.070, 0.008, A.rgba(c))
    A.window(im, 0.05, 0.14, 0.66, 0.95, fill=(253, 253, 255), alpha=255, bar=MINT_D, r=0.010)
    A.line(im, [(0.10, 0.80), (0.38, 0.80)], A.rgba(INK), 0.022)
    A.lines(im, 0.10, 0.60, 0.61, 0.76, 3, colours=((120, 128, 150), (150, 156, 176)), width=0.010, seed=3, indent=False, min_len=0.6)
    pic = A.landscape(120, 80, sky=((255, 150, 130), (255, 220, 170)), sun=(255, 250, 220), far=(190, 110, 150), near=(120, 80, 150), ground=(84, 150, 140))
    pw = int(0.20 * im.size[0])
    im.alpha_composite(pic.resize((pw, int(pw * 0.66))), (int(0.10 * im.size[0]), int(0.46 * im.size[1])))
    A.lines(im, 0.33, 0.34, 0.61, 0.56, 4, colours=((120, 128, 150), (150, 156, 176)), width=0.010, seed=5, indent=False, min_len=0.5)
    A.lines(im, 0.10, 0.18, 0.61, 0.30, 2, colours=((120, 128, 150), (150, 156, 176)), width=0.010, seed=6, indent=False, min_len=0.6)
    A.window(im, 0.70, 0.52, 0.96, 0.95, fill=(255, 246, 214), alpha=255, bar=YELLOW, r=0.010, dots=False)
    for i, c in enumerate((CORAL, MINT_D, BLUE, CORAL)):
        y = 0.80 - i * 0.075
        A.rounded(im, 0.725, y - 0.018, 0.752, y + 0.022, 0.004, A.rgba(c))
        A.line(im, [(0.775, y), (0.775 + 0.14 - 0.03 * (i % 2), y)], A.rgba((130, 120, 100)), 0.010)
    A.window(im, 0.70, 0.14, 0.96, 0.47, fill=(74, 84, 130), alpha=255, r=0.010)
    A.disc(im, 0.83, 0.335, 0.036, (255, 214, 180, 255))
    A.poly(im, [(0.765, 0.14), (0.79, 0.25), (0.87, 0.25), (0.895, 0.14)], A.rgba(CORAL))
    A.disc(im, 0.935, 0.435, 0.008, (120, 240, 150, 255))
    return A.screen_done(im, gloss=0.10, vignette=0.16)


def mat(w=248, h=208):
    """A soft mat: mint, a lighter hill across it and a coral corner."""
    im = A.ui(w, h, (170, 232, 214), (132, 208, 190))
    A.poly(im, [(0.0, 0.0), (0.0, 0.30), (0.30, 0.44), (0.62, 0.20), (1.0, 0.34), (1.0, 0.0)], (196, 242, 228, 255))
    A.poly(im, [(1.0, 1.0), (0.80, 1.0), (1.0, 0.74)], A.rgba(CORAL))
    return im


def board(w=300, h=396):
    """A cork pinboard: a timetable, a photo, a list and sticky notes, pinned."""
    im = A.new(w, h)
    x, y = A.grid(im)
    rng = np.random.default_rng(4)
    speck = rng.normal(0.0, 1.0, (im.size[1] // 6, im.size[0] // 6))
    speck = np.kron(speck, np.ones((6, 6)))[:im.size[1], :im.size[0]]
    im = A.blur(A.from_array(A.lerp((184, 132, 82), (204, 156, 102), A.smooth(-1.6, 1.6, speck + (y - 0.5) * 0.8))), 1.6)
    shadow = (70, 44, 24, 90)

    def paper(x0, y0, x1, y1, colour, pin=CORAL, r=0.012):
        A.rounded(im, x0 + 0.012, y0 - 0.012, x1 + 0.012, y1 - 0.012, r, shadow)
        A.rounded(im, x0, y0, x1, y1, r, A.rgba(colour))
        A.disc(im, (x0 + x1) / 2, y1 - 0.025, 0.020, A.rgba(A.shade(pin, 0.7)))
        A.disc(im, (x0 + x1) / 2 - 0.004, y1 - 0.022, 0.013, A.rgba(pin))

    paper(0.06, 0.60, 0.56, 0.95, (252, 252, 255), pin=BLUE)                       # the timetable
    A.rounded(im, 0.09, 0.855, 0.53, 0.895, 0.004, A.rgba(MINT_D))
    A.tiles(im, 0.09, 0.63, 0.53, 0.845, 5, 4, (CORAL, YELLOW, BLUE, MINT, (226, 230, 240)), gap=0.22, r=0.12, seed=7, lit=1.0)
    paper(0.62, 0.66, 0.94, 0.93, YELLOW, pin=CORAL)
    A.lines(im, 0.66, 0.70, 0.90, 0.86, 3, colours=((120, 96, 40),), width=0.014, seed=2, indent=False, min_len=0.55)
    paper(0.56, 0.33, 0.95, 0.60, (252, 252, 255), pin=MINT_D)                    # a photo
    pic = A.landscape(110, 70, sky=((110, 190, 255), (200, 236, 255)))
    pw = int(0.33 * im.size[0])
    im.alpha_composite(pic.resize((pw, int(pw * 0.60))), (int(0.59 * im.size[0]), int((1 - 0.545) * im.size[1])))
    paper(0.07, 0.30, 0.42, 0.54, A.rgba(CORAL)[:3], pin=YELLOW)
    A.lines(im, 0.11, 0.33, 0.38, 0.47, 3, colours=((120, 40, 34),), width=0.014, seed=9, indent=False, min_len=0.55)
    paper(0.10, 0.05, 0.50, 0.25, MINT, pin=CORAL)
    A.lines(im, 0.14, 0.08, 0.46, 0.185, 2, colours=((40, 110, 96),), width=0.014, seed=11, indent=False, min_len=0.6)
    paper(0.60, 0.06, 0.92, 0.27, (252, 252, 255), pin=BLUE)                       # a ticked list
    for i in range(3):
        yy = 0.20 - i * 0.05
        A.rounded(im, 0.64, yy - 0.014, 0.675, yy + 0.014, 0.003, A.rgba(MINT_D if i < 2 else (210, 214, 224)))
        A.line(im, [(0.70, yy), (0.87 - 0.04 * i, yy)], A.rgba((130, 136, 156)), 0.012)
    return im


def page(w=264, h=180):
    """An open notebook: two ruled pages, some writing, a highlighted line and a doodle."""
    im = A.ui(w, h, (253, 253, 255), (244, 244, 250))
    for i in range(9):
        yy = 0.12 + i * 0.09
        A.line(im, [(0.04, yy), (0.96, yy)], (196, 212, 236, 255), 0.003)
    A.rounded(im, 0.492, 0.0, 0.508, 1.0, 0.0, (206, 208, 220, 255))
    A.rounded(im, 0.08, 0.715, 0.34, 0.775, 0.004, (255, 232, 120, 255))
    A.lines(im, 0.07, 0.20, 0.45, 0.88, 7, colours=((70, 84, 140), (96, 108, 160)), width=0.010, seed=3, indent=False, min_len=0.45)
    A.lines(im, 0.55, 0.52, 0.93, 0.88, 4, colours=((70, 84, 140), (96, 108, 160)), width=0.010, seed=8, indent=False, min_len=0.45)
    A.plot(im, 0.57, 0.12, 0.92, 0.44, colour=CORAL, n=8, seed=5, width=0.010, fill=False)
    A.line(im, [(0.57, 0.12), (0.57, 0.44)], A.rgba(INK), 0.006)
    A.line(im, [(0.57, 0.12), (0.92, 0.12)], A.rgba(INK), 0.006)
    return im


def keys(w=576, h=210):
    """White keys; escape and enter coral, the arrows mint."""
    kw = dict(layout="75", cap=((206, 210, 222), (248, 249, 253)), gap=(134, 140, 156), legend=(142, 148, 166))
    im = A.keys(w, h, accent=CORAL, accents=[(0, 0), (3, 12)], **kw)
    alt = A.keys(w, h, accent=MINT_D, accents=[(4, 12), (5, 6), (5, 7), (5, 8), (0, 14)], **kw)
    W, H = im.size
    for x0, r in ((12 / 15, 5), (14 / 15, 4), (14 / 15, 0)):
        box_ = (int(x0 * W), int(r * H / 6), W, int((r + 1) * H / 6))
        im.paste(alt.crop(box_), box_[:2])
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((44, 128, 114), (184, 240, 222)),        # MINT    the drawers
                "X1": ((204, 70, 58), (255, 150, 126)),         # CORAL   knobs, a book, the pot
                "X2": ((150, 104, 62), (214, 170, 112)),        # CORK    the pinboard
                "X3": ((255, 232, 160), (255, 253, 236)),       # GLOW    the lamp's light
                "X4": ((36, 116, 70), (128, 212, 112)),         # GREEN   the cactus
                "X5": ((224, 164, 36), (255, 228, 112)),        # YELLOW  a book, a pencil
                "X6": ((52, 100, 184), (128, 178, 242)),        # BLUE    a book
                "X7": ((206, 208, 220), (252, 252, 255)),       # PAPER   pages
                "X8": ((186, 142, 90), (246, 212, 156))})       # BIRCH   the top and the shelves
    A.save(T, "screen", screen())
    A.save(T, "keys", keys())
    A.save(T, "mat", mat())
    A.save(T, "board", board())
    A.save(T, "page", page())
