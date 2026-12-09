# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The RGB racing chair, version 4 (C76): its swatch atlas and pictures, drawn exactly as version 3's
(`chair_v3_art.py`, kept unchanged) into version 4's own folder. The chevrons are no longer a
picture: version 4 sews them as lime cords in moulded channels.

    cd pipeline/blender/builds && uv run -q chair_v4_art.py
"""
import os

import chair_v3_art as V3

V3.OUT = os.path.join(V3.A.C.ROOT, "assets", "textures", "gaming-chair-v4")
V3.SLUG = "gaming-chair-v4"

if __name__ == "__main__":
    V3.atlas()
    V3.save("mark", V3.mark())
    V3.save("emboss", V3.emboss())
