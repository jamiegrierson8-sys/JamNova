# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Fridge tier 9, the cryo capsule: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q fridge_t09_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("fridges", "fridge-tier-09-v1")
    A.atlas({"X0": ((166, 176, 188), (242, 245, 249)),      # SHELL   white gloss (the oven's)
             "X1": ((118, 128, 140), (206, 212, 220)),      # SEAM    pale grey: ledges, the bins
             "X2": ((8, 20, 28), (54, 92, 108)),            # GRAPH   the canopy's tinted glass
             "X3": ((20, 150, 190), (110, 244, 255)),       # CYAN    the energy colour
             "X4": ((170, 236, 250), (245, 254, 255)),      # HOT     its white-hot core, the light strips
             "X5": ((160, 188, 206), (242, 249, 252)),      # LINER   the cold white inside
             "X6": ((96, 104, 114), (226, 232, 238)),       # METAL   satin metal: the cooling stack, the grip
             "X7": ((16, 20, 26), (64, 72, 84)),            # DARK    the foot
             "X8": ((112, 170, 210), (226, 244, 254))})     # FROST   frosted shelves and drawers
