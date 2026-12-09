# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 7, the baker's table: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q island_t07_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "island-tier-07-v1")
    A.atlas({"X0": ((14, 44, 32), (56, 116, 84)),           # GREEN    forest-green paint (the units')
             "X1": ((196, 196, 194), (252, 252, 250)),      # MARBLE   the top
             "X2": ((120, 78, 22), (250, 210, 112)),        # BRASS    cup pulls, rails, leg cups, the shaker
             "X3": ((8, 20, 15), (36, 62, 48)),             # DEEP     (spare)
             "X4": ((132, 92, 46), (232, 190, 124)),        # WICKER   the baskets
             "X5": ((188, 182, 166), (250, 246, 234)),      # LINEN    the cloths, the flour sack
             "X6": ((176, 166, 140), (246, 238, 214)),      # STONE    the cream stoneware bowl
             "X7": ((140, 80, 36), (236, 180, 100)),        # BREAD    crust
             "X8": ((150, 28, 24), (232, 80, 60)),          # APPLE    apples
             "X9": ((206, 190, 150), (250, 240, 212))})     # DOUGH    dough
