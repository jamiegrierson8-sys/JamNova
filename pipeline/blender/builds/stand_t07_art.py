# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 7, the surveillance mast: its swatch atlas (the sign, the tyre's tread and the
concrete are painted by position).

    cd pipeline/blender/builds && uv run -q stand_t07_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-07-v1")
    A.atlas({"X0": ((112, 110, 106), (200, 196, 188)),      # CONCRETE
             "X1": ((214, 150, 6), (255, 214, 46)),         # YELLOW   the warning plate
             "X2": ((98, 106, 108), (180, 188, 188)),      # BOXGREY  the junction box
             "X3": ((150, 16, 14), (255, 76, 52)),          # RED      the status light
             "X4": ((18, 92, 100), (72, 190, 192)),         # TEAL     the camera's own colour: latch, label, ties
             "X5": ((84, 96, 112), (186, 198, 212)),       # GALV     galvanised steel
             "X6": ((14, 14, 17), (70, 70, 78))})           # TYRE
