# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Hero A (C93), the honey chest: its swatch atlas. Brown here is a saturated dark orange whose
calm comes from value, not from grey (the study's woods sit near saturation 0.7).

    cd pipeline/blender/builds && uv run -q c93_hero_a_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("c93-heroes", "c93-hero-a-chest-v1")
    A.atlas({"X0": ((84, 36, 14), (206, 120, 54)),           # TEAK    the carcass, top and legs
             "X1": ((100, 44, 14), (222, 138, 62)),          # FIGURE  the fronts: one board, a little lighter
             "X2": ((36, 20, 12), (112, 66, 40)),            # WALNUT  the knobs
             "X3": ((58, 24, 12), (160, 78, 38))})           # CASE    the top, sides and legs: a deeper teak that frames the fronts
