# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 5, the streamer's chair: its swatch atlas and its mark (a hexagon, after the desk's
hexagonal light panels, half pink and half teal, with a play arrow in it).

    cd pipeline/blender/builds && uv run -q chair_t05_art.py
"""
import math

import props_artlib as A

PINK, TEAL, WHITE = (255, 84, 190), (70, 236, 222), (240, 240, 250)


def mark(left, right, size=256):
    """Our mark, embroidered: a hexagon ring in two colours and a play arrow. Clear ground."""
    im = A.new(size, size)
    hexagon = lambda r: [(0.5 + r * math.cos(math.radians(90 + 60 * k)), 0.5 + r * math.sin(math.radians(90 + 60 * k))) for k in range(6)]   # noqa: E731
    o = hexagon(0.46)
    A.poly(im, [o[0], o[1], o[2], o[3]], (*left, 255))
    A.poly(im, [o[3], o[4], o[5], o[0]], (*right, 255))
    A.poly(im, hexagon(0.345), (0, 0, 0, 0))
    A.poly(im, [(0.395, 0.30), (0.395, 0.70), (0.715, 0.50)], (*WHITE, 255))
    return im


if __name__ == "__main__":
    A.begin("chairs", "chair-tier-05-v1")
    A.atlas({"X0": ((12, 12, 18), (52, 52, 66)),            # LEATHER  black hide
             "X1": ((150, 14, 92), (244, 64, 166)),         # PINKL    pink hide: side panels, piping
             "X2": ((0, 108, 112), (44, 206, 198)),         # TEALL    teal hide
             "X3": ((8, 8, 12), (42, 42, 56)),              # PLASTIC  gloss black shell and hardware
             "X4": ((214, 24, 140), (255, 122, 214)),       # PINKG    the pink light (the desk's)
             "X5": ((0, 150, 150), (120, 255, 240))})       # TEALG    the teal light (the desk's)
    A.save("mark_front", mark(TEAL, PINK))                  # seen from the front, the chair's pink side is on the right
    A.save("mark_rear", mark(PINK, TEAL))
