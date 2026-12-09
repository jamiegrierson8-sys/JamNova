# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 3, the diner units: the swatch atlas and the lettering of the wall sign.

    cd pipeline/blender/builds && uv run -q counter_t03_art.py
"""
from PIL import Image, ImageDraw

import props_artlib as A

W, H_, K = 2.15, 1.12, 240                                  # the sign's face in studs, pixels a stud


def eat():
    """EAT in cream block letters with a dark drop shadow, on a clear ground: laid over the red arrow."""
    im = Image.new("RGBA", (int(W * K), int(H_ * K)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def poly(pts, colour, dx=0.0, dz=0.0):
        d.polygon([((x + dx + 1.05) * K, (0.56 - z - dz) * K) for x, z in pts], fill=colour)

    def rect(x0, x1, z0, z1):
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

    letters = [rect(-0.82, -0.725, -0.19, 0.19), rect(-0.82, -0.52, 0.10, 0.19), rect(-0.82, -0.57, -0.045, 0.045), rect(-0.82, -0.52, -0.19, -0.10),      # E
               [(-0.43, -0.19), (-0.335, -0.19), (-0.205, 0.19), (-0.295, 0.19)], [(-0.07, -0.19), (-0.165, -0.19), (-0.295, 0.19), (-0.205, 0.19)], rect(-0.37, -0.13, -0.10, -0.02),   # A
               rect(0.02, 0.32, 0.10, 0.19), rect(0.122, 0.218, -0.19, 0.19)]                                                                           # T
    for pts in letters:
        poly(pts, (90, 8, 20, 255), 0.022, -0.022)
    for pts in letters:
        poly(pts, (252, 244, 220, 255))
    return im


if __name__ == "__main__":
    A.begin("counters", "counter-tier-03-v1")
    A.atlas({"X0": ((196, 192, 180), (250, 248, 238)),      # CARCASS  white enamel carcasses
             "X1": ((96, 168, 150), (188, 236, 218)),       # DOOR     mint doors and drawers (the cooker's enamel)
             "X2": ((112, 10, 26), (198, 34, 46)),          # LAM      cherry-red laminate
             "X3": ((150, 14, 30), (240, 56, 62)),          # CHERRY   pulls, the sign, a bottle
             "X4": ((200, 200, 192), (250, 250, 244)),      # TILE     white tiles, plates
             "X5": ((22, 22, 24), (76, 72, 72)),            # PLINTH   the kickboard, black tiles
             "X6": ((212, 152, 24), (252, 210, 70)),        # MUSTARD  a squeeze bottle
             "X7": ((236, 170, 70), (255, 240, 190))})      # BULB     the sign's lamps
    A.save("eat", eat(), reduce=False)
