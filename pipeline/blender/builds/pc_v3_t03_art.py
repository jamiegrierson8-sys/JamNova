# /// script
# dependencies = ["pillow", "numpy"]
# ///
"""Tier 3, the budget gaming PC: its swatch atlas and its pictures.

    uv run pipeline/blender/builds/pc_v3_t03_art.py
"""
import camera_v10_artlib as C
import pc_v3_artlib as A

T = 3
RED, HOT, DEEP = (255, 44, 40), (255, 150, 120), (150, 12, 16)


def gpu(w=560, h=96):
    """The card's edge, as the window shows it: a dark shroud, lighter angled plates, one red flash."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((18, 18, 23), (46, 47, 56), A.smooth(0.0, 1.0, y)))
    A.poly(im, [(0.0, 0.0), (0.30, 0.0), (0.36, 0.42), (0.0, 0.42)], (62, 64, 76, 255))
    A.poly(im, [(0.62, 1.0), (0.68, 0.50), (1.0, 0.50), (1.0, 1.0)], (62, 64, 76, 255))
    glow = A.new(w, h)
    A.line(glow, [(0.38, 0.30), (0.46, 0.70), (0.62, 0.70)], (*RED, 255), 0.022)
    A.over(im, A.blur(glow, 4))
    return A.over(im, glow)


def psu(w=640, h=100):
    """The supply's cover along the floor: a plain dark panel, a pressed rectangle, our pulse mark in red."""
    im = A.new(w, h)
    x, y = A.grid(im)
    im = A.from_array(A.lerp((15, 15, 19), (40, 41, 49), A.smooth(0.0, 1.0, y)))
    A.rounded(im, 0.035, 0.16, 0.30, 0.84, 0.01, (9, 9, 12, 255))
    A.rounded(im, 0.039, 0.19, 0.296, 0.81, 0.01, (30, 31, 38, 255))
    mark = C.zigzag_mark(128, RED)
    A.paste(im, A.blur(C.zigzag_mark(128, DEEP), 4), 0.82, 0.5, 0.11)
    A.paste(im, mark, 0.82, 0.5, 0.11)
    return im


def top_ports():
    """The sockets on top of the front, drawn to run across the PC."""
    return A.ports(256, 72).rotate(90, expand=True)


if __name__ == "__main__":
    A.atlas(T, {"X0": ((214, 14, 18), (255, 96, 76)),          # GLOW   the red light
                "X1": ((120, 10, 14), (236, 48, 42)),          # SLEEVE red cable sleeving
                "X2": ((140, 12, 16), (242, 50, 44))})         # FOOT   the red feet
    fan = A.fan(256, ring=(RED, HOT), blade=((52, 10, 12), (255, 120, 104)), glow=0.8)
    A.save(T, "fan", fan)
    A.save(T, "fan-cooler", A.fan(192, lit=False, blade=((30, 30, 38), (124, 126, 142)), blades=9, cap=(226, 40, 36)))
    A.save(T, "board", A.pcb(448, 384, accent=RED, seed=3, slots=[(0.06, 0.08, 0.72, 0.12)], sockets=[(0.55, 0.62, 0.24)],
                             clear=[(0.0, 0.42, 0.42, 1.0), (0.38, 0.40, 0.72, 0.86)]))
    A.save(T, "gpu", gpu())
    A.save(T, "psu", psu())
    A.save(T, "ports", top_ports())
    dim = A.fan(256, ring=(RED, DEEP), blade=((70, 10, 12), (255, 96, 80)), glow=1.0)
    A.save(T, "mesh", A.behind_mesh(256, 486, [(dim, 0.5, 0.72, 0.84), (dim, 0.5, 0.33, 0.84)], cell=0.085))
    A.save(T, "vent-roof", A.slats(416, 160, 9, upright=True))
    A.save(T, "rear", A.rear_panel(352, 440, glow=RED))
    A.save(T, "side", A.side_panel(520, 440, vent=(0.14, 0.22, 0.46, 0.78, A.holes(180, 260, 9, 13, round_=True))))
