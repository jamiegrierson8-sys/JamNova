# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Chair tier 4, the professional's mesh chair: its swatch atlas (mesh, fabric and stitching are painted by position).

    cd pipeline/blender/builds && uv run -q chair_t04_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("chairs", "chair-tier-04-v1")
    A.atlas({"X0": ((84, 44, 190), (176, 124, 255)),        # VIOLET  the one accent: dial, buttons, the spine's inlay
             "X1": ((30, 32, 40), (86, 90, 106)),           # CHAR    charcoal fabric
             "X2": ((14, 15, 20), (50, 53, 66)),            # MESH    the back's mesh, before its weave
             "X3": ((34, 36, 46), (92, 96, 114))})          # COMP    the frame's charcoal composite (the desk's steel)
