# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 6, the chef's reach-in: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q fridge_t06_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-06-v1")
    A.atlas({"X0": ((104, 108, 116), (244, 246, 248)),      # METAL    brushed stainless steel (the range's)
             "X1": ((176, 52, 8), (255, 128, 36)),          # ENAMEL   signal orange: the grips
             "X2": ((16, 16, 18), (70, 70, 74)),            # IRON     castors, gaskets, the grille's dark
             "X3": ((190, 200, 208), (250, 252, 252)),      # LINER    the white inside
             "X4": ((232, 236, 226), (255, 255, 248)),      # LED      the light strips
             "X5": ((6, 7, 9), (30, 32, 36)),               # SCREEN   the display's dark ground
             "X6": ((150, 196, 214), (232, 246, 250)),      # PANE     the door's glass, the crates
             "X7": ((120, 170, 212), (226, 242, 254))})     # FROST    the freezer's drawer and ice
