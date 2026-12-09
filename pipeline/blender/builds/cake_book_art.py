# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The cake book: its swatch atlas. Everything else on it is painted by position (`cake_book.paint`).

    cd pipeline/blender/builds && uv run -q cake_book_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-book-v1")
    A.atlas({"X0": ((115, 10, 23), (189, 23, 33)),          # CLOTH
             "X1": ((220, 170, 80), (250, 214, 130)),       # SPONGE  vanilla
             "X2": ((215, 200, 165), (250, 240, 212)),      # PAGE
             "X3": ((190, 140, 40), (250, 205, 90))})       # GILT
