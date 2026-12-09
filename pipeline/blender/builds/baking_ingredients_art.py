# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Baking, ingredients and mixtures: the swatch atlas and four invented labels (pictures, no words).

    cd pipeline/blender/builds && uv run -q baking_ingredients_art.py
"""
from PIL import Image, ImageDraw

import props_artlib as A

CREAM, CORAL, TEAL, INK = (252, 244, 220, 255), (214, 78, 60, 255), (40, 150, 150, 255), (44, 40, 48, 255)


def wheat(s=512):
    """The flour sack's label: a cream panel in a teal line, an ear of wheat."""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, s - 6, s - 6], radius=70, fill=CREAM, outline=TEAL, width=22)
    d.rounded_rectangle([44, 44, s - 44, s - 44], radius=44, outline=(238, 200, 150, 255), width=6)
    stem, grain = (176, 120, 30, 255), (236, 176, 52, 255)
    cx = s // 2
    d.line([(cx, s * 0.88), (cx, s * 0.24)], fill=stem, width=14)
    for k in range(4):                                             # the grains, in pairs up the stem
        y = s * (0.68 - 0.13 * k)
        for side in (-1, 1):
            leaf = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
            ImageDraw.Draw(leaf).ellipse([40, 10, 110, 140], fill=grain, outline=stem, width=6)
            leaf = leaf.rotate(-36 * side, resample=Image.BICUBIC)
            im.alpha_composite(leaf, (int(cx + side * 52 - 75), int(y - 75)))
    d.ellipse([cx - 32, s * 0.11, cx + 32, s * 0.11 + 112], fill=grain, outline=stem, width=6)
    for side in (-1, 1):                                           # two leaves at the foot
        d.line([(cx, s * 0.86), (cx + side * 96, s * 0.74)], fill=stem, width=12)
    return im.resize((s // 2, s // 2), Image.LANCZOS)


def cube(d, cx, cy, r):
    top, left, right, line = (255, 255, 255, 255), (206, 220, 234, 255), (168, 190, 214, 255), (120, 146, 176, 255)
    h = r * 0.5
    d.polygon([(cx, cy - r), (cx + r, cy - h), (cx, cy), (cx - r, cy - h)], fill=top, outline=line)
    d.polygon([(cx - r, cy - h), (cx, cy), (cx, cy + r), (cx - r, cy + h)], fill=left, outline=line)
    d.polygon([(cx + r, cy - h), (cx, cy), (cx, cy + r), (cx + r, cy + h)], fill=right, outline=line)
    d.line([(cx - r, cy - h), (cx, cy), (cx + r, cy - h)], fill=line, width=5)
    d.line([(cx, cy), (cx, cy + r)], fill=line, width=5)


def cubes(s=512):
    """The sugar bag's label: a cream disc in a coral ring, three sugar cubes."""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 6, s - 6, s - 6], fill=CREAM, outline=CORAL, width=26)
    cube(d, s * 0.50, s * 0.36, 82)
    cube(d, s * 0.34, s * 0.60, 82)
    cube(d, s * 0.66, s * 0.60, 82)
    return im.resize((s // 2, s // 2), Image.LANCZOS)


def drop(s=512):
    """The milk carton's mark: a teal disc with a white drop."""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 6, s - 6, s - 6], fill=TEAL, outline=(250, 252, 255, 255), width=20)
    cx, cy, r = s * 0.5, s * 0.60, s * 0.20
    white = (255, 255, 255, 255)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=white)
    d.polygon([(cx, s * 0.14), (cx + r * 0.93, cy - r * 0.38), (cx - r * 0.93, cy - r * 0.38)], fill=white)
    d.arc([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62], 20, 100, fill=(150, 214, 214, 255), width=14)
    return im.resize((s // 2, s // 2), Image.LANCZOS)


def choc(s=512):
    """The chocolate wrapper's mark: a cream oval in a gold line, a little bar of four squares."""
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 40, s - 6, s - 40], fill=CREAM, outline=(222, 170, 60, 255), width=22)
    brown, light, dark = (112, 62, 34, 255), (156, 98, 60, 255), (70, 36, 20, 255)
    for i in range(2):
        for j in range(2):
            x0, y0 = s * 0.30 + i * s * 0.205, s * 0.30 + j * s * 0.205
            d.rounded_rectangle([x0, y0, x0 + s * 0.19, y0 + s * 0.19], radius=16, fill=brown, outline=dark, width=6)
            d.rounded_rectangle([x0 + 24, y0 + 24, x0 + s * 0.19 - 24, y0 + s * 0.19 - 24], radius=8, outline=light, width=6)
    return im.resize((s // 2, s // 2), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("baking", "baking-ingredients-v1")
    A.atlas({"X0": ((150, 110, 66), (230, 194, 144)),       # KRAFT   the flour sack's paper
             "X1": ((198, 192, 182), (255, 253, 246)),      # FLOUR   flour, sugar, egg white
             "X2": ((190, 172, 134), (252, 244, 220)),      # CREAM   parchment, china, labels
             "X3": ((170, 46, 36), (250, 108, 84)),         # CORAL
             "X4": ((20, 98, 106), (84, 190, 184)),         # TEAL
             "X5": ((170, 112, 76), (244, 200, 162)),       # SHELL   brown eggs
             "X6": ((210, 122, 16), (255, 204, 56)),        # YOLK
             "X7": ((204, 156, 56), (255, 232, 128)),       # BUTTER
             "X8": ((54, 28, 16), (136, 82, 48)),           # CHOC
             "X9": ((188, 158, 116), (250, 234, 200)),      # DOUGH   bread dough
             "X10": ((146, 98, 54), (226, 178, 116)),       # COOKIE  cookie dough
             "X11": ((202, 152, 70), (255, 226, 146)),      # BATTER  cake batter
             "X12": ((96, 110, 126), (186, 200, 210)),      # PULP    the egg carton
             "X13": ((176, 190, 206), (250, 252, 255)),     # PAPER   the milk carton, the sugar bag
             "X14": ((30, 30, 36), (86, 82, 92))})          # INK
    for name, im in (("wheat", wheat()), ("cubes", cubes()), ("drop", drop()), ("choc", choc())):
        A.save(name, im, reduce=False)
