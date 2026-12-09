# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The house's porch kit (post, steps, gable truss, chimney, mailbox): its swatch atlas. Stone
courses, shingles, grain and the lit window are painted by position in `house_porch.paint`.

    cd pipeline/blender/builds && uv run -q house_porch_art.py
"""
import props_artlib as A

if __name__ == "__main__":
    A.begin("house", "house-porch-v1")
    A.atlas({"X0": ((112, 106, 100), (184, 178, 168)),      # STONE   warm grey stone, #9A948C at six tenths
             "X1": ((206, 190, 158), (250, 242, 222)),      # CREAM   the gable's shingles, #EFE3C8
             "X2": ((214, 208, 196), (255, 253, 246)),      # TRIM    white trim, #F7F3EA
             "X3": ((140, 90, 44), (232, 176, 104)),        # TIMBER  honey timber, #C98E4E
             "X4": ((150, 44, 36), (238, 96, 72)),          # CORAL   the mailbox, #D9523F
             "X5": ((146, 74, 46), (216, 130, 86)),         # TERRA   chimney pots
             "X6": ((138, 96, 34), (244, 204, 108)),        # BRASS   the star and its plate
             "X7": ((236, 150, 62), (255, 236, 170))})      # GLOW    the round window, lit
