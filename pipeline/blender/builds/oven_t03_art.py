# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Oven tier 3, the diner cooker: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q oven_t03_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("ovens", "oven-tier-03-v1")
    A.atlas({"X0": ((96, 168, 150), (188, 236, 218)),       # MINT    the enamel
             "X1": ((14, 18, 30), (64, 74, 104)),           # CAVITY  dark blue oven enamel
             "X2": ((24, 24, 26), (92, 90, 92)),            # COIL    the rings and the hob
             "X3": ((150, 14, 30), (240, 56, 62)),          # CHERRY  knobs, the grip, the clock's hands
             "X4": ((236, 170, 70), (255, 240, 190)),       # BULB    the oven's light, the lamp
             "X5": ((10, 14, 22), (70, 96, 120)),           # WINDOW  the door's dark glass
             "X6": ((204, 200, 188), (252, 250, 240))})     # WHITE   the clock's face, the checker's white
