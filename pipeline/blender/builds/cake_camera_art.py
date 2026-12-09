# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Real or Cake, the camera: its swatch atlas. Everything else on it is painted by position (`cake_camera.paint`).

    cd pipeline/blender/builds && uv run -q cake_camera_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("cakes", "cake-camera-v1")
    A.atlas({"X0": ((4, 96, 96), (40, 190, 180)),        # the outside
             "X1": ((70, 36, 20), (130, 76, 44)),        # the sponge
             "X2": ((16, 16, 20), (70, 72, 84)),        # the dark parts
             "X3": ((150, 154, 164), (230, 232, 238))})       # the silver parts
