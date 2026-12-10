# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the converted garage's shell v2 (C84): plum paper, warm white trim, the blue-grey
painted floor, cream weatherboard, dark steel, the slab, the slate-blue curtain, the window's sky;
and the street seen through the left window."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import props_artlib as A


def street(w=840, h=600):
    """Looking out of the left window on a sunny afternoon: sky, two big clouds, the neighbour's
    cream house with its window and roof edge, a pine fence and a hedge."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    px = np.zeros((h, w, 4), dtype=np.uint8)
    t = np.linspace(0, 1, h)[:, None]
    top, low = np.array([86, 160, 236]), np.array([196, 228, 250])
    px[..., :3] = (top * (1 - t) + low * t)[:, None, :].astype(np.uint8)[:, 0][:, None, :]
    px[..., 3] = 255
    img = Image.fromarray(px, "RGBA")
    d = ImageDraw.Draw(img)
    # clouds: soft white heaps
    cl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(cl)
    for cx, cy, s in ((180, 120, 1.0), (640, 70, 0.8)):
        for dx, dy, r in ((-70, 18, 46), (-20, -10, 62), (44, 4, 52), (92, 22, 36), (10, 28, 48)):
            dc.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=(255, 255, 255, 240))
        dc.ellipse([cx - 110 * s, cy + 20 * s, cx + 130 * s, cy + 60 * s], fill=(235, 242, 252, 240))
    cl = cl.filter(ImageFilter.GaussianBlur(2))
    img.alpha_composite(cl)
    d = ImageDraw.Draw(img)
    # the neighbour's house: a cream gable end with a dark roof edge and one window
    hx0, hx1, hy = 470, 840, 250
    d.polygon([(hx0 - 30, hy + 10), (hx0 + 175, hy - 120), (hx1 + 60, hy + 10)], fill=(150, 72, 58, 255))
    d.polygon([(hx0, hy + 8), (hx0 + 175, hy - 100), (hx1 + 40, hy + 8)], fill=(238, 222, 186, 255))
    d.rectangle([hx0, hy, hx1, h], fill=(238, 222, 186, 255))
    d.rectangle([hx0, hy, hx1, hy + 18], fill=(214, 196, 160, 255))
    d.rectangle([hx0 + 110, hy + 60, hx0 + 240, hy + 170], fill=(250, 250, 246, 255))
    d.rectangle([hx0 + 124, hy + 74, hx0 + 226, hy + 156], fill=(120, 170, 206, 255))
    d.polygon([(hx0 + 124, hy + 74), (hx0 + 170, hy + 74), (hx0 + 124, hy + 120)], fill=(170, 206, 232, 255))
    # a round tree behind the fence, left
    for cx, cy, r, col in ((120, 330, 120, (78, 150, 70)), (210, 300, 95, (92, 170, 80)), (60, 360, 80, (70, 140, 66))):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    d.ellipse([150, 230, 230, 300], fill=(126, 196, 96, 255))
    # the fence: pine boards, each its own shade, sunlit
    fy = 400
    for i, x in enumerate(range(-10, w, 46)):
        v = 0.92 + 0.1 * ((i * 37) % 7) / 7
        col = tuple(int(c * v) for c in (214, 156, 92)) + (255,)
        d.polygon([(x, fy + 14), (x + 21, fy), (x + 42, fy + 14), (x + 42, h), (x, h)], fill=col)
        d.rectangle([x + 38, fy + 14, x + 44, h], fill=(170, 112, 62, 255))
    d.rectangle([0, fy + 70, w, fy + 86], fill=(186, 128, 74, 255))
    # the hedge at the foot
    for i in range(18):
        cx = i * 52 + 10
        d.ellipse([cx - 50, 520, cx + 50, 640], fill=(66, 132, 62, 255) if i % 2 else (74, 146, 68, 255))
    return img


if __name__ == "__main__":
    A.begin("garage-room", "garage-shell-v2")
    A.atlas({
        "X0": ((80, 56, 81), (100, 72, 101)),         # plum wallpaper (#5C425D)
        "X1": ((214, 208, 194), (246, 242, 232)),    # warm white trim (#F2EEE4)
        "X2": ((98, 106, 132), (134, 142, 168)),     # painted concrete floor (#7A84A0)
        "X3": ((196, 186, 160), (232, 222, 198)),    # cream weatherboard outside
        "X4": ((56, 60, 72), (96, 102, 116)),        # dark steel brackets (#4A4F5C)
        "X5": ((80, 80, 86), (120, 120, 126)),       # the slab
        "X6": ((70, 88, 126), (100, 120, 162)),      # slate-blue curtain (#5A6E9A)
        "X7": ((150, 200, 240), (220, 236, 250)),    # sky in the window
    })
    A.save("street", street(), reduce=False)
