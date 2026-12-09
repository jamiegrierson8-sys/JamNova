# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 4, the slatted oak island: the swatch atlas.

    cd pipeline/blender/builds && uv run -q island_t04_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "island-tier-04-v1")
    A.atlas({"X0": ((180, 182, 180), (250, 250, 246)),      # WHITE    matt white fronts
             "X1": ((172, 132, 86), (242, 210, 160)),       # OAK      pale oak
             "X2": ((12, 12, 14), (62, 62, 66)),            # BLK      handles, plinth, legs
             "X3": ((170, 168, 160), (240, 238, 230)),      # STONE    stoneware
             "X4": ((214, 160, 20), (255, 228, 76)),        # LEMON    the lemons
             "X5": ((108, 132, 112), (178, 200, 180)),      # SAGE     a cookbook
             "X6": ((84, 110, 136), (160, 186, 208)),       # BLUE     a cookbook
             "X7": ((158, 98, 72), (226, 160, 128)),        # CLAY     a cookbook
             "X8": ((34, 27, 22), (92, 72, 54))})           # SHADE    the dark board behind the slats
