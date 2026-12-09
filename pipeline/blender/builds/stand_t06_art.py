# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 6, the wooden portrait tripod: its swatch atlas (stripe and photos are painted by position).

    cd pipeline/blender/builds && uv run -q stand_t06_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-06-v1")
    A.atlas({"X0": ((150, 88, 34), (240, 178, 92)),         # HONEY   the legs
             "X1": ((186, 166, 132), (252, 244, 224)),      # CREAM   the camera's own enamel
             "X2": ((96, 56, 8), (248, 188, 52)),          # BRASS
             "X3": ((84, 44, 24), (176, 104, 58)),          # LEATHER the strap
             "X4": ((206, 202, 192), (255, 253, 246)),      # PAPER   the prints
             "X5": ((124, 92, 56), (214, 180, 128)),        # CORD
             "X6": ((104, 56, 26), (196, 124, 62))})        # GRIP    the handle, a darker turned wood
