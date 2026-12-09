# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 3, the enthusiast's photo tripod: its swatch atlas.

    cd pipeline/blender/builds && uv run -q stand_t03_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-03-v1")
    A.atlas({"X0": ((132, 12, 18), (250, 62, 52)),          # RED     anodised collars, the camera's red
             "X1": ((30, 30, 34), (88, 88, 96)),            # FOAM    the leg grips and handle grips
             "X2": ((110, 170, 24), (224, 255, 120)),       # LIME    the bubble level's vial
             "X3": ((16, 16, 20), (70, 72, 80))})           # ANOD    black anodised tube
