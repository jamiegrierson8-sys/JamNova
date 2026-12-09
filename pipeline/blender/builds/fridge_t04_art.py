# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 4, the oak-fronted column: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q fridge_t04_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-04-v1")
    A.atlas({"X0": ((180, 182, 180), (250, 250, 246)),      # WHITE    the matt white carcass (the oven's)
             "X1": ((172, 132, 86), (242, 210, 160)),       # OAK      pale oak doors
             "X2": ((12, 12, 14), (62, 62, 66)),            # BLK      handles, plinth
             "X3": ((186, 198, 206), (250, 252, 252)),      # LINER    the white inside
             "X4": ((150, 192, 202), (228, 246, 248)),      # SHELF    glass shelves
             "X5": ((240, 226, 180), (255, 252, 236)),      # LED      the light strips
             "X6": ((40, 100, 56), (138, 196, 112)),        # GREEN    the trailing plant
             "X7": ((170, 168, 160), (240, 238, 230)),      # STONE    its stoneware pot
             "X8": ((120, 170, 212), (226, 242, 254))})     # FROST    freezer drawer, ice
