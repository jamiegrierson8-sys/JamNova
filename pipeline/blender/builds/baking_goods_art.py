# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Baking set B, unbaked and baked goods: the swatch atlas (everything else is painted by place).

    cd pipeline/blender/builds && uv run -q baking_goods_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("baking", "baking-goods-v1")
    A.atlas({"X0": ((224, 186, 108), (255, 238, 172)),      # BATTER   raw cake batter
             "X1": ((196, 124, 44), (250, 194, 98)),        # SPONGE   baked sponge
             "X2": ((128, 66, 24), (214, 136, 60)),         # CRUST    bread crust
             "X3": ((204, 178, 136), (252, 238, 206)),      # DOUGH    raw bread dough
             "X4": ((206, 92, 122), (255, 168, 190)),       # PINK     strawberry icing
             "X5": ((50, 24, 14), (120, 66, 38)),           # CHOC     chocolate
             "X6": ((204, 190, 160), (255, 250, 234)),      # CREAM    whipped cream, china, paper
             "X7": ((150, 16, 30), (242, 58, 58)),          # BERRY    strawberries, the cherry
             "X8": ((40, 42, 52), (104, 108, 122)),         # TIN      dark non-stick (the kitchenware's)
             "X9": ((176, 50, 40), (252, 116, 92)),         # PAPER    coral paper cases
             "X10": ((176, 108, 46), (244, 188, 106)),      # COOKIE   baked cookie
             "X11": ((196, 156, 102), (248, 218, 166))})    # CDOUGH   raw cookie dough
