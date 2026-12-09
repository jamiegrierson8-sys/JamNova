# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 4, the Scandinavian kitchen units: the swatch atlas.

    cd pipeline/blender/builds && uv run -q counter_t04_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "counter-tier-04-v1")
    A.atlas({"X0": ((180, 182, 180), (250, 250, 246)),      # WHITE    matt white fronts and carcasses
             "X1": ((172, 132, 86), (242, 210, 160)),       # OAK      pale oak
             "X2": ((12, 12, 14), (62, 62, 66)),            # BLK      handles, plinth, tap, brackets
             "X3": ((198, 200, 198), (250, 250, 247)),      # TILE     white wall tiles
             "X4": ((170, 168, 160), (240, 238, 230)),      # STONE    stoneware
             "X5": ((190, 196, 200), (252, 253, 253)),      # CERAMIC  the sink
             "X6": ((40, 100, 56), (138, 196, 112)),        # GREEN    plants
             "X7": ((108, 132, 112), (178, 200, 180)),      # SAGE     a cookbook, a bowl
             "X8": ((84, 110, 136), (160, 186, 208)),       # BLUE     a cookbook
             "X9": ((158, 98, 72), (226, 160, 128)),        # CLAY     a cookbook, a bowl
             "X10": ((188, 188, 186), (244, 244, 242)),     # MARBLE   the pastry stone
             "X11": ((150, 160, 166), (216, 224, 228))})    # LINEN    folded cloths
