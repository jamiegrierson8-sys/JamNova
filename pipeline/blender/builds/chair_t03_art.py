# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 3, the entry racing seat: its swatch atlas and the mark moulded into its back.

    cd pipeline/blender/builds && uv run -q chair_t03_art.py
"""
import props_artlib as A
from props_artlib import C

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-03-v1")
    A.atlas({"X0": ((15, 16, 20), (60, 62, 72)),            # FABRIC  black woven cloth
             "X1": ((104, 8, 14), (222, 36, 34)),          # REDF    red cloth (the bolsters)
             "X2": ((11, 11, 14), (50, 52, 60)),            # PLASTIC the black shell, arms and base
             "X3": ((140, 10, 14), (252, 58, 46)),          # REDP    red plastic (grommets, hub caps, hinge rings)
             "X4": ((22, 22, 26), (66, 68, 76))})           # PAD     the arm caps
    A.save("mark", C.zigzag_mark(256, (236, 44, 40)), reduce=False)
