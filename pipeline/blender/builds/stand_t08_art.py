# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 8, the clockwork pedestal: its swatch atlas and the face of its pressure gauge.

    cd pipeline/blender/builds && uv run -q stand_t08_art.py
"""
import math

from PIL import ImageDraw

import props_artlib as A


def gauge(size=320):
    """The dial: a cream face browned at its edge, bold ticks, a red arc at the top of the range,
    a dark needle well up the scale, our own number. (The camera's own gauge is its little sister.)"""
    im = A.new(size, size)
    x, y = A.grid(im)
    x, y = x * 2 - 1, y * 2 - 1
    r = (x * x + y * y) ** 0.5
    face = A.lerp((250, 240, 208), (212, 184, 132), A.smooth(0.30, 1.0, r))
    im = A.from_array(face, (1 - A.smooth(0.985, 1.0, r)) * 255)
    d = ImageDraw.Draw(im)
    W = im.size[0]
    c = W / 2
    ink = (46, 32, 24, 255)
    a0, a1 = 225.0, -45.0
    d.arc((c - 0.74 * c, c - 0.74 * c, c + 0.74 * c, c + 0.74 * c), 360 - 20, 360 + 45, fill=(200, 50, 30, 255), width=int(W * 0.075))
    for k in range(25):
        a = math.radians(a0 + (a1 - a0) * k / 24)
        long = k % 4 == 0
        r0, r1 = (0.58 if long else 0.70), 0.84
        d.line((c + math.cos(a) * r0 * c, c - math.sin(a) * r0 * c, c + math.cos(a) * r1 * c, c - math.sin(a) * r1 * c), fill=ink, width=int(W * (0.034 if long else 0.016)))
    d.arc((c - 0.88 * c, c - 0.88 * c, c + 0.88 * c, c + 0.88 * c), 360 - 225, 360 + 45, fill=ink, width=int(W * 0.016))
    A.text(im, (size / 2, size * 0.74), "No. 8", int(size * 0.10), (124, 70, 38, 255))
    a = math.radians(a0 + (a1 - a0) * 0.66)                                     # the needle
    tip, tail = (c + math.cos(a) * 0.72 * c, c - math.sin(a) * 0.72 * c), (c - math.cos(a) * 0.20 * c, c + math.sin(a) * 0.20 * c)
    d.line((tail[0] + W * 0.012, tail[1] + W * 0.016, tip[0] + W * 0.012, tip[1] + W * 0.016), fill=(120, 96, 66, 150), width=int(W * 0.036))   # its shadow
    d.line((*tail, *tip), fill=(26, 30, 44, 255), width=int(W * 0.036))
    d.ellipse((c - 0.10 * c, c - 0.10 * c, c + 0.10 * c, c + 0.10 * c), fill=(176, 122, 44, 255), outline=(70, 44, 16, 255), width=int(W * 0.012))
    return im


if __name__ == "__main__":
    A.begin("stands", "camera-stand-08-v1")
    A.atlas({"X0": ((104, 64, 16), (244, 194, 82)),        # BRASS    polished: rods, gears, bands, cradle
             "X1": ((66, 42, 14), (190, 138, 54)),         # CAST     cast brass, deeper: the claw feet, the bracket
             "X2": ((92, 38, 18), (228, 126, 66)),         # COPPER   the steam pipe (the camera's copper)
             "X3": ((26, 15, 10), (92, 52, 30)),           # WALNUT   the plinth, the crank's grip
             "X4": ((186, 164, 124), (246, 234, 200)),     # FACE     the gauge's cream face
             "X5": ((104, 20, 16), (216, 60, 42)),         # RED      the valve's hand wheel
             "X6": ((44, 46, 56), (176, 178, 186)),        # STEEL    the rising screw, the worm
             "X7": ((120, 150, 165), (232, 244, 250)),     # GLASS    the gauge's glass
             "X8": ((15, 22, 18), (44, 62, 50))})          # PAD      dark green leather under the camera
    A.save("gauge", gauge())
