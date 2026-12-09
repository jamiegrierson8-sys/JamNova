# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 6, the creator studio's lounge chair: its swatch atlas (everything else is painted by position).

    cd pipeline/blender/builds && uv run -q chair_t06_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-06-v1")
    A.atlas({"X0": ((172, 132, 86), (240, 210, 164)),       # PALEOAK  the desk's pale oak, here as bent plywood
             "X1": ((92, 42, 20), (186, 100, 50)),          # TAN      the leather: cognac
             "X2": ((226, 118, 24), (255, 192, 92)),        # AMBER    the welt round each cushion
             "X3": ((255, 120, 20), (255, 204, 120))})      # GLOW     the ring of light under the seat
