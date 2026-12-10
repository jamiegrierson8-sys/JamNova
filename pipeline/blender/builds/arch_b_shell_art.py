# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of Scene B, "Pop Block Studio" (C82), the shell: one palette for both halves of the scene.
Warm white fill, cobalt structure, sunny yellow frames, coral accent, a teal floor in two tones, navy to anchor."""
import props_artlib as A

if __name__ == "__main__":
    A.begin("arch-study", "arch-b-shell-v1")
    A.atlas({
        "X0": ((228, 210, 182), (255, 251, 240)),      # warm white fill (#FFF3DC)
        "X1": ((14, 36, 132), (72, 122, 246)),         # cobalt structure (#2350D8)
        "X2": ((236, 150, 18), (255, 230, 96)),        # sunny yellow frames (#FFC72C)
        "X3": ((190, 46, 44), (255, 130, 104)),        # coral accent (#FF5A4A)
        "X4": ((226, 176, 112), (248, 208, 150)),      # deeper sand floor tile (#F2C285)
        "X5": ((236, 112, 40), (255, 160, 90)),        # tangerine floor tile (#FF8A3D)
        "X6": ((12, 16, 46), (50, 62, 124)),           # navy anchor (#1B2456)
        "X7": ((36, 96, 206), (112, 172, 255)),        # sky blue lower wall (#4A8CF2)
        "X8": ((150, 205, 240), (228, 246, 255)),      # window glass
        "X9": ((255, 64, 136), (255, 170, 206)),       # neon pink
    })
