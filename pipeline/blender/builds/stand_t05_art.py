# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 5, the video tripod on its dolly: its swatch atlas (marks are painted by position).

    cd pipeline/blender/builds && uv run -q stand_t05_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-05-v1")
    A.atlas({"X0": ((222, 88, 12), (255, 170, 56)),         # ORANGE  the camcorder's own accent: pan grip, brake pedals, lock rings
             "X1": ((90, 170, 30), (214, 255, 120)),        # GREEN   the lit bubble level
             "X2": ((70, 76, 94), (196, 201, 216))})        # SILVER  the camcorder's own silver: tubes, plate, pan base
