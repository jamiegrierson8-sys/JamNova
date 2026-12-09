# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 9, the laboratory units: its swatch atlas, the recipe screen on the wall and the marks of the weighing plate.

    cd pipeline/blender/builds && uv run -q counter_t09_art.py
"""
from PIL import Image, ImageDraw

import props_artlib as A
from oven_t09_art import CYAN, DIM, ICE, K, arc, bloom, digit

TEAL, INK = (18, 128, 158), (40, 66, 84)


def recipe(w=2.30, h=1.30):
    """The recipe screen: a dish as a ring of shares with the minutes in it, a title, five steps (three done), the progress along the foot."""
    im = Image.new("RGBA", (int(w * K), int(h * K)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W, H_ = im.size
    d.rounded_rectangle((8, 8, W - 9, H_ - 9), radius=26, outline=CYAN + (255,), width=3)
    cx, cy, r = 104, 132, 66
    for a0, a1, col, wd in ((-90, 40, CYAN, 14), (48, 130, ICE, 14), (138, 200, DIM, 14), (208, 262, CYAN, 14)):
        arc(d, cx, cy, r, a0, a1, col + (255,), wd)
    arc(d, cx, cy, r - 22, 0, 360, DIM + (255,), 3)
    for i, ch in enumerate("35"):
        digit(d, cx - 30 + i * 34, cy - 22, 26, 44, 7, ch, ICE + (255,))
    for i, (ln, col) in enumerate(((92, ICE), (64, DIM), (78, DIM))):
        d.rounded_rectangle((cx - 46, 222 + i * 18, cx - 46 + ln, 230 + i * 18), radius=4, fill=col + (255,))
    d.rounded_rectangle((206, 30, 420, 50), radius=8, fill=ICE + (255,))                 # the title, as a block
    d.rounded_rectangle((432, 34, 520, 46), radius=6, fill=DIM + (255,))
    for i, ln in enumerate((230, 178, 250, 150, 206)):                                   # the steps
        y = 86 + i * 36
        done = i < 3
        if done:
            d.ellipse((206, y - 10, 226, y + 10), fill=CYAN + (255,))
        else:
            d.ellipse((206, y - 10, 226, y + 10), outline=CYAN + (255,), width=3)
        d.rounded_rectangle((240, y - 6, 240 + ln, y + 6), radius=6, fill=(DIM if done else ICE) + (255,))
        d.rounded_rectangle((506, y - 6, 530, y + 6), radius=6, fill=(DIM if done else CYAN) + (255,))
    for i in range(6):                                                                   # where the cook is
        x = 206 + i * 56
        d.rounded_rectangle((x, 272, x + 44, 282), radius=5, fill=(CYAN if i < 3 else DIM) + (255,))
    return bloom(im, 2.5, 0.6)


def scale(w=2.90, h=1.60):
    """The weighing plate: corner marks, a ring to aim at, the weight in figures at its front edge."""
    im = Image.new("RGBA", (int(w * K), int(h * K)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    W, H_ = im.size
    m, n = 26, 58
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        x0, y0 = (m if sx > 0 else W - m), (m if sy > 0 else H_ - m)
        d.line((x0, y0, x0 + sx * n, y0), fill=TEAL + (255,), width=6)
        d.line((x0, y0, x0, y0 + sy * n), fill=TEAL + (255,), width=6)
    cx, cy = W // 2, H_ // 2 - 14
    for a in range(0, 360, 20):
        arc(d, cx, cy, 128, a, a + 12, INK + (150,), 4)
    arc(d, cx, cy, 60, 0, 360, INK + (110,), 3)
    d.line((cx - 16, cy, cx + 16, cy), fill=INK + (170,), width=3)
    d.line((cx, cy - 16, cx, cy + 16), fill=INK + (170,), width=3)
    d.rounded_rectangle((cx - 110, H_ - 76, cx + 110, H_ - 22), radius=20, fill=(14, 22, 30, 255))      # the read-out, a dark pill
    for i, ch in enumerate("250"):
        digit(d, cx - 66 + i * 34, H_ - 68, 24, 38, 6, ch, CYAN + (255,))
    d.rounded_rectangle((cx + 46, H_ - 44, cx + 60, H_ - 30), radius=3, outline=ICE + (255,), width=3)
    d.ellipse((cx - 92, H_ - 56, cx - 78, H_ - 42), fill=CYAN + (255,))
    return im


if __name__ == "__main__":
    A.begin("counters", "counter-tier-09-v1")
    A.atlas({"X0": ((166, 176, 188), (242, 245, 249)),      # SHELL   white gloss
             "X1": ((118, 128, 140), (206, 212, 220)),      # SEAM    pale grey
             "X2": ((10, 13, 18), (58, 68, 82)),            # GRAPH   graphite glass: the worktops, the screen
             "X3": ((20, 150, 190), (110, 244, 255)),       # CYAN    the energy colour
             "X4": ((170, 236, 250), (245, 254, 255)),      # HOT     its white-hot core
             "X5": ((150, 180, 198), (232, 243, 248)),      # ICE     pale glass: the wall panel, the basin, the plates
             "X6": ((96, 104, 114), (226, 232, 238)),       # METAL   satin metal
             "X7": ((16, 20, 26), (64, 72, 84)),            # DARK    the plinth
             "X8": ((170, 196, 208), (240, 248, 250))})     # JAR     jars and tubes, coloured by what is in them
    A.save("recipe", recipe(), reduce=False)
    A.save("scale", scale(), reduce=False)
