# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 1, second candidate: the broken garden chair. Its swatch atlas.

    cd pipeline/blender/builds && uv run -q chair_t01_v2_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-01-v2")
    A.atlas({"X0": ((150, 26, 30), (234, 66, 48)),          # RED     the moulded plastic
             "X1": ((112, 120, 140), (212, 218, 230)),      # TAPE    silver duct tape
             "X2": ((206, 140, 28), (250, 200, 62)),        # MUSTARD the cushion, the broom's bristles
             "X3": ((18, 120, 124), (52, 190, 180))})       # TEAL    the cushion's stripes, the broom's head
