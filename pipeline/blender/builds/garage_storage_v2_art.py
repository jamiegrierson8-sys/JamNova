# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""The swatches of the converted garage's storage, v2 (C84, stripped back): blue-grey steel, the decks
a step lighter, cardboard, tomato-red plastic, slate-blue plastic, black feet. No labels."""
import props_artlib as A


if __name__ == "__main__":
    A.begin("garage-room", "garage-storage-v2")
    A.atlas({
        "X0": ((92, 100, 116), (156, 164, 180)),      # boltless steel, blue-grey
        "X1": ((128, 134, 148), (196, 202, 212)),     # the decks, a step lighter
        "X2": ((160, 120, 72), (214, 172, 112)),      # cardboard (#C49A62)
        "X3": ((168, 46, 38), (238, 98, 80)),         # tomato-red plastic (#E0473A)
        "X4": ((62, 76, 110), (120, 138, 178)),       # slate-blue plastic (#5A6E9A)
        "X5": ((26, 26, 30), (58, 58, 64)),           # black plastic feet
    })
