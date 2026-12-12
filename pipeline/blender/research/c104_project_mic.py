"""C104 research: a painter's correction of the word-arm microphone, made from the player's view.

What I judged weakest in its paint, seen from the player's camera (written before painting):
1. The brightest, most saturated large area is the hazard band at the pad's near rim: the eye
   goes to the floor, not to the head.
2. The flame lights the pad but nothing else: the fins and the body beside it stay cold, so the
   flame reads as a sticker, not as light.
3. The head (cage, band, porthole) is the focal part but sits at mid value in even light.
Each is answered once, where it is seen, across the parts it spans."""
import numpy as np


def compose(p, view, View, radial, linear, polygon, at, centre, size, mod=None):
    import props_v1 as H
    m = p.mask
    res = view.res
    P, N = p.P, p.N
    pad = H.part(p, "Pad")
    head = H.part(p, "Grille", "Band", "Tip", "Bezel", "LitPort", "Ribs*")
    near_flame = H.part(p, "Fin*", "Body", "Nozzle", "Shoe*", "Collar", "Pad")
    flame = H.part(p, "NeonA*")
    f3 = P[flame].mean(axis=0) if flame.any() else centre
    top = P[m][:, 2].max()

    # 1. the hazard band held down where the player sees it, most at the near rim
    fx, fy = view.to_pixel(f3)
    nx, ny = view.to_pixel(np.array([f3[0], f3[1] - 1.0, 0.05]))
    view.lay(linear(res, (fx, fy - res * 0.05), (nx, ny), (1, 1, 1), (0.50, 0.46, 0.50), a0=0.0, a1=1.0), "multiply",
             amount=0.75, only=pad.astype(float))

    # 2. the flame's light carried up the fins and body: shaped in the view, falling off with
    #    the distance in the picture, and only on faces that turn towards the flame
    towards = f3 - P
    dist = np.linalg.norm(towards, axis=2) + 1e-6
    facing = np.clip(np.einsum("ijk,ijk->ij", N, towards) / dist, 0, 1)
    reach = np.clip(1 - dist / 0.9, 0, 1) ** 1.5
    view.lay(radial(res, fx, fy, res * 0.30, (1.0, 0.55, 0.18), alpha=0.85, power=1.6), "screen",
             only=near_flame * facing * reach * 1.6)

    # 3. the head made the focal point: a key light pooled on its upper, lit side, and its
    #    underside let go a little darker, so it holds the brightest value range on the asset
    hx, hy = view.to_pixel(np.array([centre[0], centre[1], top - 0.55]))
    view.lay(radial(res, hx - res * 0.04, hy - res * 0.05, res * 0.16, (1.0, 0.97, 0.90), alpha=0.30, power=1.4), "screen",
             only=head.astype(float))
    lx, ly = view.to_pixel(np.array([centre[0], centre[1], top - 1.15]))
    view.lay(linear(res, (hx, hy), (lx, ly), (1, 1, 1), (0.62, 0.60, 0.70), a0=0.0, a1=1.0), "multiply", amount=0.5,
             only=head.astype(float))
