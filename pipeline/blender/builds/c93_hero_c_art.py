# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Hero C (C93), the pearl scallop throne: its swatch atlas. Coral leads, teal holds the
middle, gold and pearl are the accents.

    cd pipeline/blender/builds && uv run -q c93_hero_c_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("c93-heroes", "c93-hero-c-scallop-v1")
    A.atlas({"X0": ((158, 26, 74), (255, 150, 118)),         # CORAL   raspberry at the hinge to peach at the rim
             "X1": ((6, 58, 74), (46, 176, 170)),            # TEAL    the cushion and drum
             "X2": ((150, 96, 18), (255, 218, 104)),         # GOLD    piping, band, the pearl's cup
             "X3": ((214, 196, 222), (255, 250, 244))})      # PEARL
