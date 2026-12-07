# /// script
# dependencies = ["pillow"]
# ///
"""Paint the atlas of the cameras' third version: the second camera atlas (read, never rewritten)
with two swatches the third version needs, in cells it no longer uses. Same layout.

    uv run pipeline/blender/builds/camera_tiers_v3_atlas.py

    (6, 3) teal  -> GRAPHITE   a neutral dark grey between the blacks and the greys: coated metal
    (7, 1) olive -> COAT       the teal of a lens coating, for the second level of the glass

C39 asked for darker bodies, clearer materials and better glass; the blacks in the atlas (shell,
rubber, caps) are too close to each other to tell a satin barrel from a rubber ring.
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SRC = os.path.join(ROOT, "assets", "textures", "camera-tiers-v2", "camera-tiers-v2-atlas.png")
OUT = os.path.join(ROOT, "assets", "textures", "camera-tiers-v3", "camera-tiers-v3-atlas.png")
TEMPLATE = (6, 1)                                # red: a saturated swatch with the family's highlight band
NEW = {(6, 3): ((40, 43, 50), (112, 117, 128)),    # GRAPHITE
       (7, 1): ((6, 44, 56), (92, 200, 206))}      # COAT


def box(cell, size):
    w, h = size[0] // 8, size[1] // 4
    return cell[0] * w, size[1] - (cell[1] + 1) * h, w, h      # image rows run down, atlas rows up


def main():
    im = Image.open(SRC).convert("RGB")
    px = im.load()
    x0, y0, w, h = box(TEMPLATE, im.size)
    luma = [0.2126 * px[x0 + w // 2, y0 + j][0] + 0.7152 * px[x0 + w // 2, y0 + j][1] + 0.0722 * px[x0 + w // 2, y0 + j][2] for j in range(h)]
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
