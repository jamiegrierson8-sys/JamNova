"""C104 research: material light designed from the player's view, on a copy of the rocket microphone.

The baseline (`c104-mic-a-v1`, C106 "brilliant") is not edited; this runs on a copy in memory.
Judged at full size from the player's view before painting (C106 withdrew my first composition,
which darkened the hazard band by rule; the band is the launchpad's identity and stays):

1. The chrome cage (twelve ribs, two rings, the collar and the bezel) is an even, flat grey: it
   reads as grey plastic. Polished metal is told by its reflection: the sky in its upper half, a
   dark horizon below, and one bright streak. Painted as one reflection across every rib and ring
   at once, it reads as one polished cage.
2. The cream tip and the red band are enamel with no gloss: one soft highlight each, shaped and
   placed where the key light would catch them as the player sees them.
3. The flame lights the pad and nothing above it: its light carried onto the nozzle's lip and the
   underside of the body and fins that face it.
Restraint: no outlines, no texture, nothing new on the pad."""
import numpy as np


def ellipse(res, cx, cy, rx, ry, angle, rgb, alpha=1.0, soft=0.5):
    y, x = np.mgrid[0:res, 0:res].astype(float) + 0.5
    c, s = np.cos(angle), np.sin(angle)
    u = ((x - cx) * c + (y - cy) * s) / rx
    v = (-(x - cx) * s + (y - cy) * c) / ry
    t = np.hypot(u, v)
    a = np.clip((1 - t) / soft, 0, 1) ** 1.5
    out = np.zeros((res, res, 4))
    out[..., :3] = rgb
    out[..., 3] = a * alpha
    return out


def compose(p, view, View, radial, linear, polygon, at, centre, size, mod=None):
    import props_v1 as H
    m = p.mask
    res = view.res
    P, N = p.P, p.N
    lum = p.colour @ np.array([0.3, 0.59, 0.11])

    def box_of(mask):
        k = mask[m] & view.seen
        xs, ys = view.px[k], view.py[k]
        return xs.min(), ys.min(), xs.max(), ys.max()

    # 1. one reflection across the polished cage
    grille = H.part(p, "Grille")
    chrome = (grille & (lum > 0.30)) | H.part(p, "Collar", "Bezel", "Rib*", "Ring*")
    x0, y0, x1, y1 = box_of(H.part(p, "Grille"))
    w, h = x1 - x0, y1 - y0
    horizon = y0 + 0.58 * h
    # the ground below the horizon: a dark, slightly warm band, densest just under the line
    ground = linear(res, (0, horizon - 0.04 * h), (0, y1), (0.34, 0.31, 0.33), (0.62, 0.58, 0.60))
    ground[..., 3] = np.where(np.mgrid[0:res, 0:res][0] + 0.5 > horizon - 0.04 * h, 1.0, 0.0)
    view.lay(ground, "multiply", amount=0.85, only=chrome.astype(float))
    # the sky above it: cooler and lighter
    sky = linear(res, (0, y0), (0, horizon), (0.95, 0.98, 1.0), (0.80, 0.86, 0.95), a0=0.35, a1=0.15)
    sky[..., 3] *= np.where(np.mgrid[0:res, 0:res][0] + 0.5 < horizon - 0.04 * h, 1.0, 0.0)
    view.lay(sky, "screen", only=chrome.astype(float))
    # one bright streak, a little left of centre, upright as the cage is
    sx = x0 + 0.30 * w
    view.lay(polygon(res, [(sx - 0.035 * w, y0), (sx + 0.035 * w, y0), (sx + 0.02 * w, y1), (sx - 0.05 * w, y1)],
                     (1.0, 1.0, 1.0), alpha=0.75, soft=0.02 * w), "screen", only=chrome.astype(float))

    # 2. enamel gloss: one shaped highlight on the tip, one on the band, on the key-lit side
    tip = H.part(p, "Tip")
    tx0, ty0, tx1, ty1 = box_of(tip)
    view.lay(ellipse(res, tx0 + 0.34 * (tx1 - tx0), ty0 + 0.50 * (ty1 - ty0), 0.09 * (tx1 - tx0), 0.30 * (ty1 - ty0),
                     0.35, (1.0, 1.0, 0.97), alpha=0.55), "screen", only=tip.astype(float))
    band = H.part(p, "Band")
    bx0, by0, bx1, by1 = box_of(band)
    view.lay(ellipse(res, bx0 + 0.27 * (bx1 - bx0), by0 + 0.45 * (by1 - by0), 0.07 * (bx1 - bx0), 0.32 * (by1 - by0),
                     0.25, (1.0, 0.88, 0.85), alpha=0.45), "screen", only=band.astype(float))

    # 3. the flame's light onto what is above it and turned towards it
    flame = H.part(p, "NeonA*")
    f3 = P[flame].mean(axis=0) if flame.any() else centre
    near = H.part(p, "Nozzle", "Body", "Fin*", "Collar", "Shoe*")
    towards = f3 - P
    dist = np.linalg.norm(towards, axis=2) + 1e-6
    facing = np.clip(np.einsum("ijk,ijk->ij", N, towards) / dist, 0, 1)
    reach = np.clip(1 - dist / 0.75, 0, 1) ** 1.3
    fx, fy = view.to_pixel(f3)
    view.lay(radial(res, fx, fy, res * 0.30, (1.0, 0.58, 0.20), alpha=0.9, power=1.2), "screen",
             only=near * facing * reach * 1.5, through=True)
