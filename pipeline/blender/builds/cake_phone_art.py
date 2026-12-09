# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The cake phone: its swatch atlas. Everything else on it is painted by position (`cake_phone.paint`).

    cd pipeline/blender/builds && uv run -q cake_phone_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-phone-v1")
    A.atlas({"X0": ((14, 16, 26), (40, 46, 70)),            # CASE
             "X1": ((130, 12, 20), (190, 30, 40)),          # SPONGE  red velvet
             "X2": ((40, 20, 90), (255, 160, 60)),          # GLASS   the screen
             "X3": ((100, 112, 150), (160, 175, 215))})     # KEY
