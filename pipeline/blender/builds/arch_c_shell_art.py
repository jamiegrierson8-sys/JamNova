# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the loft garage shell (experiment C, C82): plum brick, dark mortar, light cool
concrete, the blue-grey floor slab, signal-orange steel, the dark of the walls' unseen backs; and
the bay number stencilled on the floor."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import props_artlib as A

FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


def bay_number(text="03", w=720, h=480):
    """A big stencilled number in white, its stencil bridges cut through, edges a little worn."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, int(h * 0.98))
    box = d.textbbox((0, 0), text, font=font)
    x = (w - (box[2] - box[0])) / 2 - box[0]
    y = (h - (box[3] - box[1])) / 2 - box[1]
    d.text((x, y), text, font=font, fill=(236, 240, 244, 255))
    a = np.array(img)
    # stencil bridges: a horizontal gap through the middle of each glyph
    mid = h // 2
    a[mid - h // 40: mid + h // 40, :, 3] = 0
    # wear: soft patches where the paint has gone thin
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:h, 0:w]
    wear = np.zeros((h, w))
    for _ in range(26):
        cx, cy, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(h * 0.04, h * 0.16)
        wear += np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)) * rng.uniform(0.2, 0.55)
    a[..., 3] = (a[..., 3] * np.clip(1.0 - wear, 0.35, 1.0)).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


if __name__ == "__main__":
    A.begin("arch-study", "arch-c-shell-v1")
    A.atlas({
        "X0": ((56, 20, 50), (100, 40, 86)),          # aubergine brick (#4A1C42)
        "X1": ((30, 14, 28), (52, 26, 46)),           # dark mortar
        "X2": ((104, 116, 132), (176, 186, 198)),     # light cool concrete (base course, piers)
        "X3": ((50, 60, 78), (92, 106, 128)),         # the floor slab, deep blue-grey (#4C5A6E)
        "X4": ((178, 58, 18), (255, 132, 44)),        # signal-orange steel (#F26B1D)
        "X5": ((22, 18, 30), (46, 40, 58)),           # the walls' backs and the slab's body
    })
    A.save("bay-number", bay_number(), reduce=False)
