# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Kitchenware set A, the gameplay tools and cookware: the swatch atlas.

    cd pipeline/blender/builds && uv run -q kitchenware_tools_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("kitchenware", "kitchenware-tools-v1")
    A.atlas({"X0": ((190, 170, 128), (253, 244, 218)),      # CREAM     warm cream enamel
             "X1": ((156, 38, 34), (246, 98, 78)),          # CORAL     handles, knobs, trim
             "X2": ((178, 130, 78), (248, 216, 164)),       # BEECH     pale wood
             "X3": ((18, 92, 100), (70, 180, 180)),         # TEAL      the jug, the spatula's blade
             "X4": ((40, 42, 52), (104, 108, 122)),         # NONSTICK  the dark bakeware and the frying pan's inside
             "X5": ((122, 128, 140), (238, 242, 248)),      # METAL     steel, repainted by what it mirrors
             "X6": ((204, 204, 198), (253, 253, 248))})     # DIAL      the scales' face
