# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 4, the carbon studio tripod: its swatch atlas (weave, ticks and knurls are painted by position).

    cd pipeline/blender/builds && uv run -q stand_t04_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-04-v1")
    A.atlas({"X0": ((14, 15, 18), (62, 66, 76)),            # CARBON  the woven legs
             "X1": ((66, 34, 150), (176, 128, 255)),        # VIOLET  anodised: the camera's violet glass
             "X2": ((104, 92, 60), (190, 174, 128)),        # CANVAS  the sandbag
             "X3": ((130, 180, 30), (224, 255, 120)),       # VIAL    the spirit levels' liquid
             "X4": ((8, 8, 10), (40, 42, 48))})             # PAD     rubber and webbing
