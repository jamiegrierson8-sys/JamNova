# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Counter set tier 1, the hand-me-down kitchen units: the swatch atlas.

    cd pipeline/blender/builds && uv run -q counter_t01_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "counter-tier-01-v1")
    A.atlas({"X0": ((186, 168, 128), (252, 242, 214)),      # CREAM    the carcasses (the oven's enamel cream)
             "X1": ((184, 158, 104), (246, 226, 180)),      # DOOR     doors and drawers: the same cream a tone deeper, buttery
             "X2": ((178, 118, 58), (246, 200, 126)),       # LAM      pine-effect laminate
             "X3": ((120, 176, 150), (206, 238, 220)),      # MINT     tiles, the mixing bowl
             "X4": ((196, 196, 188), (250, 250, 244)),      # TILE     white tiles
             "X5": ((40, 34, 32), (92, 80, 72)),            # PLINTH   the kickboard
             "X6": ((150, 30, 28), (236, 84, 66)),          # RED      gingham, a cookbook, one replacement knob
             "X7": ((40, 84, 140), (96, 160, 216)),         # BLUE     a cookbook, the cold tap
             "X8": ((176, 124, 24), (244, 196, 76))})       # MUSTARD  a cookbook
