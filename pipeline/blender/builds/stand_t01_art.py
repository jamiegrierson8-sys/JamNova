# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Camera stand tier 1, the make-do stand: its swatch atlas.

    cd pipeline/blender/builds && uv run -q stand_t01_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("stands", "camera-stand-01-v1")
    A.atlas({"X0": ((150, 34, 30), (236, 88, 70)),          # RED     a book
             "X1": ((28, 74, 140), (76, 150, 220)),         # BLUE    a book
             "X2": ((30, 110, 96), (96, 196, 170)),         # GREEN   a book
             "X3": ((214, 204, 176), (252, 248, 232)),      # PAGES
             "X4": ((150, 112, 66), (214, 176, 120)),       # CARD    corrugated cardboard
             "X5": ((120, 126, 134), (214, 220, 228)),      # TAPE    silver tape
             "X6": ((214, 150, 20), (255, 214, 70)),        # YELLOW  the pencil, the camera's own colour
             "X7": ((200, 96, 110), (250, 160, 170))})      # PINK    the eraser
