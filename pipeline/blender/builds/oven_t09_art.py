# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 9, the pod oven: its swatch atlas, the touch band over the door and the hologram read-out.

    cd pipeline/blender/builds && uv run -q oven_t09_art.py
"""
import math

from PIL import Image, ImageDraw, ImageFilter

import props_artlib as A

K = 240                                                     # pixels a stud
CYAN, ICE, DIM = (70, 232, 252), (224, 252, 255), (24, 96, 122)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abfgcd"}


def digit(d, x, y, w, h, t, ch, colour):
    """A seven-segment figure with its top left at (x, y), in pixels."""
    hh = h / 2
    bars = {"a": (x + t, y, x + w - t, y + t), "g": (x + t, y + hh - t / 2, x + w - t, y + hh + t / 2), "d": (x + t, y + h - t, x + w - t, y + h),
            "f": (x, y + t * 0.6, x + t, y + hh - t * 0.3), "b": (x + w - t, y + t * 0.6, x + w, y + hh - t * 0.3),
            "e": (x, y + hh + t * 0.3, x + t, y + h - t * 0.6), "c": (x + w - t, y + hh + t * 0.3, x + w, y + h - t * 0.6)}
    for s in SEG[ch]:
        d.rounded_rectangle(bars[s], radius=t * 0.3, fill=colour)


def arc(d, cx, cy, r, a0, a1, colour, width):
    d.arc((cx - r, cy - r, cx + r, cy + r), a0, a1, fill=colour, width=width)


def bloom(im, r=3.0, amount=0.7):
    """What is bright spreads a little: the look of light."""
    soft = im.filter(ImageFilter.GaussianBlur(r))
    return Image.alpha_composite(Image.blend(Image.new("RGBA", im.size, (0, 0, 0, 0)), soft, amount), im)


def panel(w=2.90, h=0.30):
    """The touch band: a power ring, the temperature in big figures, a row of mode marks, the time as a bar."""
    im = Image.new("RGBA", (int(w * K), int(h * K)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    H_ = im.size[1]
    cy = H_ // 2
    arc(d, 46, cy, 20, -60, 240, CYAN + (255,), 5)                                      # power
    d.line((46, cy - 24, 46, cy - 6), fill=CYAN + (255,), width=5)
    for i, ch in enumerate("180"):
        digit(d, 250 + i * 40, cy - 24, 28, 48, 7, ch, ICE + (255,))
    d.ellipse((374, cy - 24, 386, cy - 12), outline=ICE + (255,), width=4)              # degrees
    for i in range(5):                                                                  # modes: one lit
        x = 110 + i * 24
        d.rounded_rectangle((x, cy - 9, x + 14, cy + 9), radius=4, fill=(CYAN if i == 1 else DIM) + (255,))
    d.rounded_rectangle((430, cy - 5, 640, cy + 5), radius=5, fill=DIM + (255,))        # time left
    d.rounded_rectangle((430, cy - 5, 568, cy + 5), radius=5, fill=CYAN + (255,))
    d.ellipse((560, cy - 10, 580, cy + 10), fill=ICE + (255,))
    for i in range(3):
        d.ellipse((652 + i * 14, cy - 4, 660 + i * 14, cy + 4), fill=(ICE if i == 0 else DIM) + (255,))
    return bloom(im, 2.5, 0.6)


def holo(w=2.20, h=1.00):
    """The read-out that stands over the hob: a core-temperature dial, a rising curve, the four zones as rings."""
    im = Image.new("RGBA", (int(w * K), int(h * K)), (6, 40, 66, 150))
    d = ImageDraw.Draw(im)
    W, H_ = im.size
    for y in range(0, H_, 6):                                                           # scan lines
        d.line((0, y, W, y), fill=(10, 66, 100, 150), width=2)
    d.rounded_rectangle((5, 5, W - 6, H_ - 6), radius=22, outline=CYAN + (230,), width=4)
    for sx, sy in ((14, 14), (W - 15, 14), (14, H_ - 15), (W - 15, H_ - 15)):
        d.ellipse((sx - 5, sy - 5, sx + 5, sy + 5), fill=ICE + (255,))
    cx, cy, r = 122, H_ // 2 + 6, 78                                                    # the dial
    arc(d, cx, cy, r, 0, 360, DIM + (255,), 10)
    arc(d, cx, cy, r, 135, 135 + 250, CYAN + (255,), 14)
    arc(d, cx, cy, r - 24, 135, 135 + 180, ICE + (255,), 5)
    for i, ch in enumerate("72"):
        digit(d, cx - 36 + i * 40, cy - 28, 30, 56, 8, ch, ICE + (255,))
    pts = [(250 + i * 8, H_ - 60 - 95 * (1 - math.exp(-i / 9.0)) - 6 * math.sin(i * 0.9)) for i in range(28)]      # the curve
    d.polygon(pts + [(pts[-1][0], H_ - 46), (250, H_ - 46)], fill=(40, 190, 230, 90))
    d.line(pts, fill=CYAN + (255,), width=6, joint="curve")
    d.ellipse((pts[-1][0] - 9, pts[-1][1] - 9, pts[-1][0] + 9, pts[-1][1] + 9), fill=ICE + (255,))
    d.line((250, H_ - 46, 470, H_ - 46), fill=ICE + (220,), width=3)
    for i in range(4):
        d.rounded_rectangle((250 + i * 58, 30, 250 + i * 58 + 44, 40), radius=5, fill=(CYAN if i < 3 else DIM) + (255,))
    for i, (zx, zy) in enumerate([(492, 76), (492, 164)]):                               # two zones: one on
        arc(d, zx, zy, 30, 0, 360, (CYAN if i == 0 else DIM) + (255,), 7)
        arc(d, zx, zy, 15, 0, 360, (ICE if i == 0 else DIM) + (255,), 4)
    return bloom(im, 3.0, 0.7)


if __name__ == "__main__":
    A.begin("ovens", "oven-tier-09-v1")
    A.atlas({"X0": ((166, 176, 188), (242, 245, 249)),      # SHELL   white gloss
             "X1": ((118, 128, 140), (206, 212, 220)),      # SEAM    pale grey: the emitter's rail, runners
             "X2": ((10, 13, 18), (58, 68, 82)),            # GRAPH   graphite glass
             "X3": ((20, 150, 190), (110, 244, 255)),       # CYAN    the energy colour
             "X4": ((170, 236, 250), (245, 254, 255)),      # HOT     its white-hot core
             "X5": ((44, 60, 78), (140, 172, 194)),         # LINER   the chamber
             "X6": ((96, 104, 114), (226, 232, 238)),       # METAL   satin metal
             "X7": ((16, 20, 26), (64, 72, 84)),            # DARK    the plinth
             "X8": ((3, 18, 34), (12, 52, 84))})            # HOLO    the pane's own colour
    A.save("panel", panel(), reduce=False)
    A.save("holo", holo(), reduce=False)
