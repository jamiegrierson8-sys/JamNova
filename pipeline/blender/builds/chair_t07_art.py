# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 7, the battlestation's cockpit seat: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q chair_t07_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-07-v1")
    A.atlas({"X0": ((0, 168, 232), (130, 246, 255)),         # GLOW   cyan light (the desk's main wing)
             "X1": ((216, 26, 168), (255, 132, 236)),        # GLOW2  magenta light (the desk's return)
             "X2": ((30, 36, 56), (94, 108, 144)),          # ARMOUR the lighter, blue gunmetal plates
             "X3": ((13, 13, 19), (50, 50, 66)),             # PAD    the black cushions
             "X4": ((22, 25, 36), (74, 80, 102)),            # SHELL  the dark shell under the plates
             "X5": ((104, 110, 126), (206, 210, 222)),       # BELT   the harness webbing
             "X6": ((0, 150, 204), (96, 232, 252))})         # PIPE   the cushions' cyan piping
