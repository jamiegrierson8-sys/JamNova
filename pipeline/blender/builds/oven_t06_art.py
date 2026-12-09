# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 6, the chef's range: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q oven_t06_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("ovens", "oven-tier-06-v1")
    A.atlas({"X0": ((104, 108, 116), (244, 246, 248)),      # METAL    brushed stainless steel (neutral, not lilac)
             "X1": ((176, 52, 8), (255, 128, 36)),          # ENAMEL   signal-orange enamel: the door, the knobs, the casserole
             "X2": ((16, 16, 18), (70, 70, 74)),            # IRON     cast iron grates, the hob tray, rubber feet
             "X3": ((20, 22, 26), (82, 86, 94)),            # CAVITY   graphite oven enamel
             "X4": ((10, 12, 16), (70, 84, 100)),           # WINDOW   the door's dark glass
             "X5": ((236, 170, 70), (255, 240, 190)),       # BULB     the oven's lamp
             "X6": ((6, 7, 9), (30, 32, 36)),               # SCREEN   the display's dark ground
             "X7": ((232, 84, 14), (255, 196, 96)),         # EMBER    the salamander's glowing element
             "X8": ((200, 198, 190), (252, 251, 246))})     # CLOTH    the towel, the knobs' pointers
