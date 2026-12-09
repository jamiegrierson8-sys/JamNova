# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Island tier 3, the diner counter: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q island_t03_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("counters", "island-tier-03-v1")
    A.atlas({"X0": ((96, 168, 150), (188, 236, 218)),       # MINT     the enamel body
             "X1": ((112, 10, 26), (198, 34, 46)),          # LAM      cherry-red laminate
             "X2": ((150, 14, 30), (240, 56, 62)),          # CHERRY   pulls, buttons, the ketchup
             "X3": ((198, 190, 170), (252, 248, 232)),      # VINYL    the quilted cream panel, the cake stand
             "X4": ((22, 22, 24), (76, 72, 72)),            # PLINTH   the kick
             "X5": ((176, 120, 56), (240, 196, 124)),       # CRUST    the pie
             "X6": ((212, 152, 24), (252, 210, 70))})       # MUSTARD  a squeeze bottle
