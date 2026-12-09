# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 9, the hovering laboratory island: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q island_t09_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "island-tier-09-v1")
    A.atlas({"X0": ((166, 176, 188), (242, 245, 249)),      # SHELL   white gloss (the oven's)
             "X1": ((118, 128, 140), (206, 212, 220)),      # SEAM    pale grey
             "X2": ((10, 13, 18), (58, 68, 82)),            # GRAPH   graphite glass: the sheet let into the top
             "X3": ((20, 150, 190), (110, 244, 255)),       # CYAN    the energy colour
             "X4": ((170, 236, 250), (245, 254, 255)),      # HOT     its white-hot core
             "X5": ((70, 140, 50), (190, 236, 130)),        # GREEN   the shoots
             "X6": ((96, 104, 114), (226, 232, 238)),       # METAL   satin metal: the canisters
             "X7": ((16, 20, 26), (64, 72, 84)),            # DARK    the feet, the necks
             "X8": ((170, 196, 208), (240, 248, 250))})     # JAR     specimen jars, coloured by what is in them
