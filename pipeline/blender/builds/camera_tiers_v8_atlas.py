# /// script
# dependencies = ["pillow"]
# ///
"""Paint the atlases of the cameras' eighth version (C53): one 1024 x 1024 atlas a camera.

    uv run pipeline/blender/builds/camera_tiers_v8_atlas.py

The established painter (`camera_tiers_v4_atlas.py`, imported and not edited: the approved desk atlas with six
theme cells repainted) with new colours for three conventional cameras. C53: "Use interesting, sophisticated colour
combinations, but do not rely on colours to compensate for uninteresting geometry." No display content is painted:
these three are a study of shape.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera_tiers_v4_atlas as a4  # noqa: E402

T1, T2, T3, T4, T5, T6 = a4.T1, a4.T2, a4.T3, a4.T4, a4.T5, a4.T6
THEME = {
    1: {T1: ((208, 142, 18), (255, 214, 84)),      # the cheap consumer camera: butter yellow
        T2: ((12, 104, 112), (72, 192, 188)),      # teal
        T3: ((34, 36, 44), (98, 102, 116)),        # charcoal
        T4: ((224, 210, 182), (255, 249, 234)),    # cream
        T5: ((206, 64, 48), (255, 140, 112))},     # coral
    5: {T1: ((146, 136, 118), (238, 230, 210)),    # the photography camera: champagne metal
        T2: ((12, 54, 42), (54, 124, 94)),         # racing green
        T3: ((26, 28, 34), (86, 90, 102)),         # graphite
        T4: ((160, 106, 28), (246, 204, 104)),     # brass
        T5: ((216, 206, 186), (252, 247, 235)),    # ivory
        T6: ((118, 22, 30), (208, 64, 60))},       # oxblood
    10: {T1: ((14, 24, 56), (60, 86, 150)),        # the cinema camera: midnight blue
         T2: ((146, 70, 32), (240, 156, 98)),      # copper
         T3: ((18, 18, 24), (72, 72, 86)),         # near black
         T4: ((212, 202, 182), (252, 246, 232)),   # ivory
         T5: ((168, 24, 24), (246, 86, 66)),       # signal red
         T6: ((82, 94, 114), (178, 192, 212))},    # steel blue
}

if __name__ == "__main__":
    a4.THEME, a4.SHOWS = THEME, {}
    a4.OUT = os.path.join(a4.ROOT, "assets", "textures", "camera-tiers-v8", "camera-tier-{:02d}-v8-atlas.png")
    a4.main()
