# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Kitchenware set B, tableware, storage and small appliances: the swatch atlas and the jar's label.

    cd pipeline/blender/builds && uv run -q kitchenware_table_art.py
"""
from PIL import Image, ImageDraw

import props_artlib as A


def label(w=512, h=384):
    """The storage jar's label: a cream oval with a coral line round it and an ear of wheat."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 6, w - 6, h - 6], fill=(252, 244, 220, 255), outline=(214, 78, 60, 255), width=18)
    d.ellipse([40, 40, w - 40, h - 40], outline=(238, 200, 160, 255), width=5)
    stem = (196, 140, 40, 255)
    grain = (232, 176, 60, 255)
    cx = w // 2
    d.line([(cx, h * 0.84), (cx, h * 0.22)], fill=stem, width=12)
    for k in range(4):                                             # the grains, in pairs up the stem
        y = h * (0.62 - 0.12 * k)
        for s in (-1, 1):
            box = [cx + s * 14 - 30 + (0 if s < 0 else 0), y - 26, cx + s * 14 + 30, y + 26]
            leaf = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
            ImageDraw.Draw(leaf).ellipse([28, 8, 92, 112], fill=grain, outline=stem, width=5)
            leaf = leaf.rotate(-38 * s, resample=Image.BICUBIC)
            im.alpha_composite(leaf, (int(cx + s * 44 - 60), int(y - 60)))
            del box
    d.ellipse([cx - 26, h * 0.12, cx + 26, h * 0.12 + 86], fill=grain, outline=stem, width=5)
    return im.resize((w // 2, h // 2), Image.LANCZOS)


if __name__ == "__main__":
    A.begin("kitchenware", "kitchenware-table-v1")
    A.atlas({"X0": ((186, 168, 128), (252, 242, 214)),      # CREAM   enamel and china (the oven's cream)
             "X1": ((170, 46, 36), (250, 108, 84)),         # CORAL   the mixer, the blender, lids, rims
             "X2": ((20, 98, 106), (84, 190, 184)),         # TEAL    the kettle, the serving dish
             "X3": ((140, 196, 208), (236, 250, 252)),      # AQUA    glass
             "X4": ((170, 204, 194), (242, 250, 246)),      # FROST   the storage tub's frosted plastic
             "X5": ((150, 104, 62), (224, 180, 126)),       # CORK
             "X6": ((204, 138, 60), (252, 218, 146)),       # TOAST   the crumb
             "X7": ((118, 64, 26), (192, 120, 56)),         # CRUST
             "X8": ((30, 30, 36), (86, 82, 92))})           # INK     feet, slots, pointers
    A.save("label", label(), reduce=False)
