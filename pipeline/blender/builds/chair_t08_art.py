# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 8, the buttoned leather wing chair: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q chair_t08_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-08-v1")
    A.atlas({"WALNUT": ((34, 17, 11), (112, 58, 31)),          # the desk's deeper, redder walnut
             "GOLD": ((92, 54, 10), (236, 180, 72)),            # and its brass, a little deeper
             "X0": ((38, 5, 9), (126, 24, 28)),                # OXBLOOD the leather
             "X1": ((72, 34, 16), (156, 90, 42)),               # BURL    the scroll facings
             "X2": ((28, 4, 8), (100, 16, 22))})                # WELT    piping and the leather in shadow
