# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 9, the hover seat: its swatch atlas (the desk's cold plasma; everything else is painted by position).

    cd pipeline/blender/builds && uv run -q chair_t09_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-09-v1")
    A.atlas({"X0": ((0, 165, 235), (130, 246, 255)),        # GLOW   cyan light (NeonA), as the desk's
             "X1": ((170, 236, 255), (250, 253, 255)),      # HOT    its near-white cores (NeonB)
             "X2": ((4, 7, 18), (24, 35, 72)),              # HULL   the shell: the desk's deep navy
             "X3": ((9, 15, 34), (40, 57, 104)),            # PLATE  navy a step lighter: the collar, the base's upper step
             "X4": ((14, 16, 24), (50, 56, 72)),            # PAD    graphite padding
             "X5": ((24, 28, 40), (74, 82, 104))})          # PAD2   the cushions, a step lighter
