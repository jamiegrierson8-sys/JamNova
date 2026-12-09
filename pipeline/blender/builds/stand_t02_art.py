# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 2, the travel tripod: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q stand_t02_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-02-v1")
    A.atlas({"X0": ((10, 52, 180), (40, 128, 246)),         # BLUE    the compact camera's own blue: locks, knobs, the lever
             "X1": ((14, 30, 92), (40, 78, 170)),           # BAG     the carry bag's cloth, a deeper blue
             "X2": ((120, 170, 30), (214, 244, 96)),        # LEVEL   the bubble level
             "X3": ((150, 156, 166), (236, 240, 246))})     # TUBE    anodised aluminium tube, paler than the castings
