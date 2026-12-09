"""Shapes and paint helpers shared by the choppable foods built after the apple (cucumber, orange,
watermelon, potato, strawberry). Nothing here knows about cutting: see `cut_v1`.
"""
import math

import bmesh
import numpy as np

import jamnova_kit as kit


def turned_x(profile, sides, z0, bend=None, lump=None, squash=(1.0, 1.0)):
    """A closed, smooth solid turned round a line along x at height z0. `profile` is [(x, r), ...]
    with r = 0 at both ends. `bend(x)` moves the centre in y; `lump(x, theta)` multiplies the
    radius; `squash` scales it in y and in z."""
    bm = bmesh.new()
    rows = []
    for x, r in profile:
        cy = bend(x) if bend else 0.0
        if r <= 1e-9:
            rows.append([bm.verts.new((x, cy, z0))])
            continue
        row = []
        for j in range(sides):
            th = 2 * math.pi * j / sides
            k = r * (lump(x, th) if lump else 1.0)
            row.append(bm.verts.new((x, cy + k * squash[0] * math.cos(th), z0 + k * squash[1] * math.sin(th))))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    for f in bm.faces:
        f.smooth = True
    return kit.solid(bm)


def radius(profile, x):
    """The profile's radius at positions x (0 beyond its ends)."""
    xs = np.array([p[0] for p in profile])
    rs = np.array([p[1] for p in profile])
    return np.interp(x, xs, rs, left=0.0, right=0.0)


def mix(col, other, k):
    """col towards other by k (0..1, one value a point)."""
    k = np.clip(k, 0, 1)[:, None]
    return col * (1 - k) + np.asarray(other, dtype=float) * k


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def sheen(col, N, broad=0.16, spot=0.42, tight=0.955, L=(-0.42, -0.50, 0.76)):
    """A broad painted sheen and one crisp window of light, as on the apple."""
    L = np.array(L) / np.linalg.norm(L)
    d = np.clip(N @ L, 0, 1)
    return np.clip(col + broad * (d ** 5)[:, None] + spot * (np.clip((d - tight) / (0.985 - tight), 0, 1) ** 1.5)[:, None], 0, 1)
