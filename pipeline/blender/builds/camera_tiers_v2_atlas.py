# /// script
# dependencies = ["pillow"]
# ///
"""Paint the atlas of the cameras' second version: the first camera atlas (read, never rewritten)
with eight muted colours in cells the cameras never used. Same layout, so every shared cell stays
where it is.

    uv run pipeline/blender/builds/camera_tiers_v2_atlas.py

    (6, 3) board     -> TEAL      (7, 3) component -> NAVY
    (2, 2) cyan      -> SKY       (3, 2) magenta   -> BURGUNDY
    (6, 2) blade     -> CREAM     (1, 1) beige dk  -> TAN
    (7, 1) blue      -> OLIVE     (0, 3) shell     -> BRICK

Each new swatch borrows the fall of light of the red swatch, as the first two did. The colours are
muted on purpose (C38: more variation, not more saturation).
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SRC = os.path.join(ROOT, "assets", "textures", "camera-tiers", "camera-tiers-atlas.png")
OUT = os.path.join(ROOT, "assets", "textures", "camera-tiers-v2", "camera-tiers-v2-atlas.png")
TEMPLATE = (6, 1)                                # red: a saturated swatch with the family's highlight band
NEW = {(6, 3): ((22, 92, 98), (96, 182, 174)),     # TEAL
       (7, 3): ((20, 30, 66), (74, 100, 162)),     # NAVY
       (2, 2): ((92, 128, 168), (190, 216, 238)),  # SKY: powder blue
       (3, 2): ((70, 16, 30), (160, 56, 72)),      # BURGUNDY
       (6, 2): ((194, 172, 130), (250, 240, 214)), # CREAM
       (1, 1): ((124, 78, 42), (216, 168, 114)),   # TAN: leather, wood
       (7, 1): ((60, 72, 40), (150, 162, 100)),    # OLIVE
       (0, 3): ((138, 38, 36), (224, 98, 82))}     # BRICK: a muted red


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
