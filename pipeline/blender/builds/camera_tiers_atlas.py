# /// script
# dependencies = ["pillow"]
# ///
"""Paint the camera tiers' atlas: the PC tiers' atlas (read, never rewritten) with two swatches a
camera needs in place of two it never uses. Same layout, so every shared cell stays where it is.

    uv run pipeline/blender/builds/camera_tiers_atlas.py

    (0, 1) beige   -> YELLOW  the disposable camera's shell
    (5, 2) coolant -> GLASS   coated lens glass: deep navy up to a blue-violet sheen

Each new swatch borrows the fall of light of the red swatch beside it (its highlight band and its
darkening), so it reads as one of the family.
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SRC = os.path.join(ROOT, "assets", "textures", "pc-tiers", "pc-tiers-atlas.png")
OUT = os.path.join(ROOT, "assets", "textures", "camera-tiers", "camera-tiers-atlas.png")
TEMPLATE = (6, 1)                                # red: a saturated swatch with the family's highlight band
NEW = {(0, 1): ((238, 172, 0), (255, 232, 84)),  # YELLOW: dark end, light end
       (5, 2): ((10, 12, 30), (118, 132, 246))}  # GLASS


def box(cell, size):
    w, h = size[0] // 8, size[1] // 4
    return cell[0] * w, size[1] - (cell[1] + 1) * h, w, h      # image rows run down, atlas rows up


def main():
    im = Image.open(SRC).convert("RGB")
    px = im.load()
    x0, y0, w, h = box(TEMPLATE, im.size)
    luma = [sum(0.2126 * px[x0 + w // 2, y0 + j][0] + 0.7152 * px[x0 + w // 2, y0 + j][1] + 0.0722 * px[x0 + w // 2, y0 + j][2] for _ in (0,)) for j in range(h)]
    lo, hi = min(luma), max(luma)
    share = [(v - lo) / (hi - lo) for v in luma]
    for cell, (dark, light) in NEW.items():
        cx, cy, w, h = box(cell, im.size)
        for j in range(h):
            colour = tuple(round(dark[k] + (light[k] - dark[k]) * share[j]) for k in range(3))
            for i in range(w):
                px[cx + i, cy + j] = colour
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im.save(OUT)
    print(OUT, im.size)


if __name__ == "__main__":
    main()
