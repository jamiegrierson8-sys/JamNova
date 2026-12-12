# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""C104 arm A, the rocket microphone: its swatch atlas. Cream and red lead the body, chrome the
grille, a dark pad under it, and the exhaust's orange the one light.

    cd pipeline/blender/builds && uv run -q c104_mic_a_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("c104-experiment", "c104-mic-a-v1")
    A.atlas({"X0": ((206, 178, 140), (255, 244, 220)),       # CREAM   enamel: body and tip
             "X1": ((112, 8, 22), (214, 30, 38)),           # RED     fins and band
             "X2": ((92, 98, 110), (232, 238, 246)),         # CHROME  grille, collar, bell, bezel
             "X3": ((22, 24, 32), (70, 74, 88)),             # PAD     dark machined metal
             "X4": ((255, 96, 18), (255, 214, 120)),         # FLAME   the exhaust and the porthole
             "X5": ((255, 178, 20), (255, 210, 60))})        # HAZARD  stripes (painted)
