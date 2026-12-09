# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 1, the hand-me-down kitchen chair: its swatch atlas (the gingham is painted by position).

    cd pipeline/blender/builds && uv run -q chair_t01_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-01-v1")
    A.atlas({"X0": ((150, 30, 28), (236, 84, 66)),          # RED    the cushion's check and its ties
             "X1": ((214, 200, 170), (252, 246, 228))})     # CREAM  the cushion's ground
