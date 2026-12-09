# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The cake soap: its swatch atlas. Everything else on it is painted by position (`cake_soap.paint`).

    cd pipeline/blender/builds && uv run -q cake_soap_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-soap-v1")
    A.atlas({"X0": ((128, 92, 199), (219, 199, 252)),       # BAR
             "X1": ((230, 200, 110), (255, 240, 170)),      # SPONGE  lemon
             "X2": ((50, 24, 100), (100, 60, 160)),         # JAM     blueberry
             "X3": ((170, 190, 250), (245, 250, 255))})     # FOAM
