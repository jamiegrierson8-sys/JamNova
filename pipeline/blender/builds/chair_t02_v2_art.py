# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 2, second version (C87), the budget task chair: its swatch atlas.

    cd pipeline/blender/builds && uv run -q chair_t02_v2_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-02-v2")
    A.atlas({"X0": ((14, 50, 158), (46, 118, 240)),          # BLUE      royal-blue fabric
             "X1": ((226, 146, 8), (255, 210, 54)),          # YELLOW    the lever and the tag
             "X2": ((28, 31, 40), (86, 92, 110)),            # CHARCOAL  the plastic
             "X3": ((150, 156, 170), (232, 235, 242))})      # LIGHT     the column, the wheel caps
