"""A first projected composition (C104 research): value designed from the player's view.

The light falls from the top of the asset to its base as the player sees it, the focal part is
lifted, and the base is held down: one gradient across the whole asset, which part-by-part
painters cannot make. Settings are deliberately visible, for a first test of the mechanics."""
import numpy as np


def compose(p, view, View, radial, linear, polygon, at, centre, size):
    m = p.mask
    P = p.P[m]
    top = centre.copy(); top[2] = P[:, 2].max()
    bottom = centre.copy(); bottom[2] = P[:, 2].min()
    tx, ty = view.to_pixel(top)
    bx, by = view.to_pixel(bottom)
    res = view.res
    # 1. one fall of light over the whole asset, top to base, from where the player stands
    view.lay(linear(res, (tx, ty), (bx, by), (1.0, 0.96, 0.88), (1.0, 1.0, 1.0), a0=0.16, a1=0.0), "screen")
    view.lay(linear(res, (tx, ty), (bx, by), (1.0, 1.0, 1.0), (0.55, 0.52, 0.62), a0=0.0, a1=0.55), "multiply")
    # 2. the focal part lifted: a soft pool of light where the head sits (the top third)
    hx, hy = view.to_pixel(centre + np.array([0, 0, (top[2] - centre[2]) * 0.55]))
    view.lay(radial(res, hx, hy, res * 0.16, (1.0, 0.95, 0.85), alpha=0.22), "screen")
