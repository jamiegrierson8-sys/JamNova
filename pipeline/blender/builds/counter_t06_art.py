# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 6, the chef's steel tables: the swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q counter_t06_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "counter-tier-06-v1")
    A.atlas({"X0": ((104, 108, 116), (244, 246, 248)),      # METAL    brushed stainless steel (the range's)
             "X1": ((176, 52, 8), (255, 128, 36)),          # ENAMEL   signal orange: grips, lids, the bucket
             "X2": ((16, 16, 18), (70, 70, 74)),            # IRON     rubber feet, knife handles, the spray's grip
             "X3": ((204, 206, 204), (252, 252, 250)),      # TILE     white wall tiles, plates, towels, tubs
             "X4": ((190, 146, 92), (246, 218, 170)),       # MAPLE    the board, the knife strip, the mill
             "X5": ((6, 7, 9), (30, 32, 36)),               # SCREEN   the prep fridge's read-out
             "X6": ((150, 30, 20), (236, 70, 48))})         # FOOD     the cold rail's tubs (painted by position)
