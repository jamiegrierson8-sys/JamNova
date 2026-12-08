# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 4, the white minimalist PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t04_art.py
"""
import camera_v10_artlib as C
import pc_v3_artlib as A

T = 4
PALE, BLUE, DEEP, ICE = (150, 212, 255), (84, 164, 255), (40, 96, 200), (226, 242, 255)
WEB, WEB_DARK = (206, 213, 228), (120, 132, 160)


def gpu(w=600, h=80):
    """The card's edge, as it faces the glass: satin white, a shallow grey channel for its line of light, cooling fins at the end."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((204, 211, 228), (246, 248, 253), A.smooth(0.0, 1.0, y)))
    A.rounded(im, 0.035, 0.20, 0.845, 0.80, 0.012, (176, 186, 208, 255))
    A.rounded(im, 0.040, 0.20, 0.840, 0.74, 0.010, (190, 199, 219, 255))
    for k in range(7):
        x0 = 0.870 + k * 0.016
        A.rounded(im, x0, 0.16, x0 + 0.007, 0.84, 0.002, (128, 140, 168, 255))
    return im


def cap():
    """The cooler's cap: white, a ring pressed into it, our pulse mark lit pale blue."""
    im = A.new(160, 160, (234, 239, 249))
    A.disc(im, 0.5, 0.5, 0.40, (198, 207, 226, 255))
    A.disc(im, 0.5, 0.5, 0.37, (240, 244, 252, 255))
    glow = C.zigzag_mark(160, BLUE)
    A.over(im, A.blur(glow, 6))
    A.paste(im, C.zigzag_mark(160, (70, 150, 250)), 0.5, 0.5, 0.60)
    return im


if __name__ == "__main__":
    A.atlas(T, {"X0": ((40, 128, 255), (132, 206, 255)),         # GLOW    the pale blue light
                "X1": ((168, 179, 200), (252, 253, 255)),        # SHELL   satin white steel
                "X2": ((148, 158, 181), (236, 240, 249)),        # PART    white plastic inside: a step greyer and cooler
                "X3": ((178, 186, 208), (255, 255, 255))})       # SLEEVE  white tubing and cable sleeving
    fan = A.fan(256, ring=(ICE, BLUE), blade=((58, 98, 158), (228, 243, 255)), well=(14, 22, 40), hub=(212, 220, 236), cap=(255, 255, 255))
    A.save(T, "fan", fan)
    under = A.fan(256, ring=(PALE, BLUE), blade=((22, 60, 140), (150, 212, 255)), well=(8, 14, 30), hub=(120, 170, 235), cap=(226, 242, 255), glow=1.0)   # as seen through the roof's mesh: deeper, to read
    A.save(T, "board", A.pcb(480, 400, base=((20, 25, 38), (46, 55, 76)), trace=(66, 84, 120), accent=PALE, seed=7,
                             slots=[(0.05, 0.05, 0.62, 0.09)], sockets=[(0.675, 0.61, 0.20)],
                             clear=[(0.0, 0.40, 0.44, 0.92), (0.80, 0.30, 1.0, 0.92), (0.0, 0.08, 1.0, 0.26)]))
    A.save(T, "ram", A.sweep(64, 256, [ICE, PALE, BLUE, PALE], upright=True))
    A.save(T, "cap", cap())
    A.save(T, "gpu", gpu())
    A.save(T, "mark", C.zigzag_mark(128, (164, 176, 202)))
    A.save(T, "ports", A.ports(256, 72))
    A.save(T, "vent-front", A.hexmesh(48, 704, cell=0.30, web=(150, 180, 226), hole=(24, 56, 122), ambient=(PALE, 0.80),
                                      lights=[(0.5, k, 3.2, ICE, 0.45) for k in (0.18, 0.5, 0.82)]))
    A.save(T, "vent-roof", A.behind_mesh(400, 265, [(under, 0.275, 0.5, 0.40), (under, 0.725, 0.5, 0.40)], cell=0.05, web=WEB, ground=(10, 14, 24)))
    A.save(T, "rear", A.rear_panel(360, 552, plate=((176, 184, 204), (236, 240, 249)), metal=(126, 136, 160), dark=(16, 18, 28), glow=PALE))
    A.save(T, "side", A.side_panel(560, 544, plate=((190, 198, 218), (247, 249, 254)), seam=(110, 122, 150), screws=(170, 178, 196),
                                   vent=(0.14, 0.20, 0.44, 0.80, A.hexmesh(168, 336, cell=0.085, web=WEB, hole=(96, 108, 138)))))
