# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 1, the pine kitchen table used as an island: the swatch atlas.

    cd pipeline/blender/builds && uv run -q island_t01_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "island-tier-01-v1")
    A.atlas({"X0": ((112, 74, 34), (212, 160, 92)),         # WICKER   the basket
             "X1": ((186, 168, 128), (252, 242, 214)),      # CREAM    the enamel pot (the oven's cream)
             "X2": ((150, 30, 28), (236, 84, 66)),          # RED      gingham, apples, the pot's rim
             "X3": ((96, 140, 52), (176, 214, 104)),        # GREEN    one apple
             "X4": ((214, 200, 170), (252, 246, 228))})     # CLOTH    the runner's cream
