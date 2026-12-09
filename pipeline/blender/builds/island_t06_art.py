# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 6, the chef's pass: the swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q island_t06_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "island-tier-06-v1")
    A.atlas({"X0": ((104, 108, 116), (244, 246, 248)),      # METAL    brushed stainless steel (the range's)
             "X1": ((176, 52, 8), (255, 128, 36)),          # ENAMEL   signal orange: the drawers, the lamps' shades, lids
             "X2": ((16, 16, 18), (70, 70, 74)),            # IRON     the plinth, rubber feet, the lamps' cords
             "X3": ((204, 206, 204), (252, 252, 250)),      # TILE     white: plates, bins, towels, tickets
             "X4": ((190, 146, 92), (246, 218, 170)),       # MAPLE    the board
             "X5": ((232, 120, 30), (255, 226, 150)),       # EMBER    the heat lamps' bulbs
             "X6": ((150, 104, 36), (250, 214, 120))})      # BRASS    the bell
