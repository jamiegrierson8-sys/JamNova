"""Soft and organic forms, built light (C93).

What the study showed (`art/research/reference-pack-study-c93.md`): soft is a silhouette and a
shading, not a density. A convincing cushion is a few hundred quads with rounded corners, smooth
normals and a crown; cushions read as separate masses with dark gaps between them; a sewn seam
is a crisp line in an otherwise smooth form. (Our earlier chair spent 47,808 triangles on
smoothness and still read as a blob.) These build such forms from low cages, sweeps and
parametric sheets as `jamnova_surface.Surface`s, so they can be tagged, cut and finished like any
other surface, and go into an asset with `Asset.soft` (or `.piece()`).

    pillow(w, d, h)        a cushion from a low box cage: corners rounded by where its loops lie,
                           crowned, its seams held; returns the surface and its seams as lines
    plan_rect, plan_round, plan_d     where a cushion's cage lies in plan
    spline(points)         the smooth line subdivision draws through a held loop of cage points
    circle(r, n)           a round (or oval) section
    frames(path, closed, up)   tangent, up and side along a path, as `sweep` carries a section
    sweep(path, section)   a section carried along a path: piping, tubes, rails, coral, rolled
                           arms, a wall with a profile; round, flat or open ends; per-point taper
                           and a hook to reshape any section point (channels, flutes)
    shell(fn, nu, nv, t)   a thick sheet from a parametric surface: shells, petals, leaves, fins

Nothing here changes `jamnova_surface` or the kit.
"""
import math

import numpy as np

import jamnova_surface as js


# ---------------------------------------------------------------------- plans
def plan_rect(w, d):
    """A rectangle w by d (subdivision rounds its corners)."""
    return lambda u, v: (u * w / 2.0, v * d / 2.0)


def plan_round(w, d, roundness=1.0, back=None):
    """Between a rectangle (`roundness` 0) and an ellipse (1), w by d. `back` = -1 or +1 rounds
    only that half in y: a D-shaped seat with its round side at the back."""
    def f(u, v):
        r = roundness if back is None or v * back > 0 else 0.0
        x = u * (1.0 - r + r * math.sqrt(max(0.0, 1.0 - v * v / 2.0)))
        y = v * (1.0 - r + r * math.sqrt(max(0.0, 1.0 - u * u / 2.0)))
        return x * w / 2.0, y * d / 2.0
    return f


def plan_d(w, d, back=-1):
    """A D: square in front, a half ellipse behind (`back` the side the round is on)."""
    return plan_round(w, d, 1.0, back)


# ---------------------------------------------------------------------- lines and sections
def spline(points, closed=True, levels=3):
    """The smooth line subdivision draws through a held loop of cage points: a uniform cubic
    B-spline, found by refining the loop `levels` times. An open line keeps its ends."""
    P = [np.asarray(p, dtype=np.float64) for p in points]
    for _ in range(levels):
        n, out = len(P), []
        for i in range(n):
            if closed or 0 < i < n - 1:
                out.append((P[(i - 1) % n] + 6.0 * P[i] + P[(i + 1) % n]) / 8.0)
            else:
                out.append(P[i])
            if closed or i < n - 1:
                out.append((P[i] + P[(i + 1) % n]) / 2.0)
        P = out
    return [tuple(p) for p in P]


def circle(r, n=10, start=0.0):
    """A round section of radius r, or an oval of (rx, ry): n points, counter-clockwise."""
    rx, ry = (r, r) if np.isscalar(r) else r
    return [(rx * math.cos(start + 2 * math.pi * k / n), ry * math.sin(start + 2 * math.pi * k / n)) for k in range(n)]


def frames(P, closed, up):
    """Tangent, up and side at every point of a path. With `up` the section keeps that direction
    as near as the path allows (a path in plan, a wall); without, it is carried along without
    twisting (parallel transport), and a closed path shares out what twist is left."""
    n = len(P)
    T = np.empty_like(P)
    for i in range(n):
        a = P[(i - 1) % n] if (closed or i > 0) else P[i]
        b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
        T[i] = (b - a) / np.linalg.norm(b - a)
    U = np.empty_like(P)
    if up is not None:
        w = np.asarray(up, dtype=np.float64)
        for i in range(n):
            u = w - (w @ T[i]) * T[i]
            U[i] = u / np.linalg.norm(u)
    else:
        helper = np.array([0.0, 0.0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0.0, 0.0])
        u = helper - (helper @ T[0]) * T[0]
        U[0] = u / np.linalg.norm(u)
        for i in range(1, n):
            u = U[i - 1] - (U[i - 1] @ T[i]) * T[i]
            U[i] = u / np.linalg.norm(u)
        if closed:
            u = U[-1] - (U[-1] @ T[0]) * T[0]
            u /= np.linalg.norm(u)
            twist = math.atan2(np.cross(u, U[0]) @ T[0], u @ U[0])
            for i in range(n):
                a = twist * i / n
                U[i] = U[i] * math.cos(a) + np.cross(T[i], U[i]) * math.sin(a)
    return T, U, np.cross(T, U)


def sweep(path, section, closed=False, ends="round", up=None, scale=None, shape=None, end_steps=3):
    """`section` carried along `path` (points): a radius, an (rx, ry) oval, or a closed outline
    [(a, b), ...] across the path (a to its side, b to its up). `up` keeps the section's up in
    that direction (a path in plan: a wall, a rail); without it the section is carried without
    twisting. `scale` is a number per point (a taper). `shape(i, s, j, a, b) -> (a, b)` may move
    any section point (ring i, s from 0 to 1 along the path, point j): channels, flutes, a lip.
    `ends`: "round" domes each end, "flat" caps it; a closed path has none. Returns a Surface."""
    P = np.asarray(path, dtype=np.float64)
    sec = circle(section, 12) if np.isscalar(section) else (circle(section, 12) if len(section) == 2 and np.isscalar(section[0]) else section)
    T, U, S = frames(P, closed, up)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    run = np.concatenate([[0.0], np.cumsum(seg)])
    run = run / run[-1] if run[-1] > 0 else run
    k = np.ones(len(P)) if scale is None else (np.full(len(P), float(scale)) if np.isscalar(scale) else np.asarray(scale, dtype=np.float64))

    def ring(i, size=1.0, back=0.0):
        pts = []
        for j, (a, b) in enumerate(sec):
            if shape is not None:
                a, b = shape(i, run[i], j, a, b)
            pts.append(tuple(P[i] + (a * S[i] + b * U[i]) * k[i] * size + T[i] * back))
        return pts

    rings = [ring(i) for i in range(len(P))]
    if not closed and ends == "round":
        reach = max(math.hypot(a, b) for a, b in sec)
        dome = [(math.cos(t), math.sin(t)) for t in np.linspace(0, math.pi / 2, end_steps + 2)[1:-1]] + [(0.2, 0.98)]
        rings = [ring(0, c, -reach * k[0] * s) for c, s in reversed(dome)] + rings + [ring(len(P) - 1, c, reach * k[-1] * s) for c, s in dome]
    return js.Surface.loft(rings, caps=(not closed and ends in ("round", "flat")), wrap=closed)


# ---------------------------------------------------------------------- cushions
def _stations(size, r, inner):
    h = size / 2.0
    r = max(1e-3, min(r, h * 0.45))
    mid = [(-h + r) + 2.0 * (h - r) * (i + 1) / (inner + 1) for i in range(inner)]
    return [-h, -h + r] + mid + [h - r, h]


def pillow(w, d, h, plan=None, rounding=0.12, crown=0.06, sag=0.0, seam=0.8, boxed=True, inner=(1, 1), levels=1,
           pinch=0.35, belly=0.0, at=(0.0, 0.0, 0.0), hard=False):
    """A cushion from a low box cage, as soft furniture is modelled: `w` by `d` in plan (laid out
    by `plan(u, v)`, u and v from -1 to 1; a rectangle if None), `h` thick, its foot at `at`.
    Its loops lie `rounding` in from every face, so its corners round by about that much; `inner`
    adds loops across (x, y) for the top to bend on; the top rises `crown` in the middle and
    the underside drops `sag`.

    A boxed cushion has a band round its side between two seams (its top and bottom edges);
    `boxed=False` makes a knife-edge cushion, its side pinched in (`pinch` of h) to one seam
    round its middle. `belly` swells a boxed cushion's band outward between its seams, as a
    filled cushion's border does. `seam` holds the seams under subdivision (1 crisp, 0 melted);
    `hard` also shades them as hard lines. `levels` of subdivision: 1 is usually enough with
    smooth shading.

    Returns (surface, seams): the seams as smooth closed lines (piping is `sweep` along one)."""
    plan = plan or plan_rect(w, d)
    X = _stations(2.0, 2.0 * rounding / max(w, 1e-6), inner[0])
    Y = _stations(2.0, 2.0 * rounding / max(d, 1e-6), inner[1])
    rr = min(rounding, h * 0.3)
    Z = ([0.0, rr] + ([h / 2.0] if belly else []) + [h - rr, h]) if boxed else [0.0, h / 2.0, h]
    nx, ny, nz = len(X), len(Y), len(Z)
    index, points = {}, []

    def where(i, j, k):
        u, v = X[i], Y[j]
        x, y = plan(u, v)
        z = Z[k]
        rim = i in (0, nx - 1) or j in (0, ny - 1)
        bump = max(0.0, (1.0 - u * u) * (1.0 - v * v))
        if k == nz - 1:
            z += crown * bump
        elif k == 0:
            z -= sag * bump
        if not boxed and rim and k in (0, nz - 1):                 # a knife edge: top and bottom drawn in to the seam
            cx, cy = plan(u * 0.6, v * 0.6)
            reach = math.hypot(cx - x, cy - y)
            if reach > 1e-9:
                x, y = x + (cx - x) / reach * pinch * h, y + (cy - y) / reach * pinch * h
        if boxed and belly and rim and 0 < k < nz - 1:             # the band swells most at its middle
            cx, cy = plan(u * 0.6, v * 0.6)
            reach = math.hypot(x - cx, y - cy)
            swell = belly * (1.0 - abs(2.0 * Z[k] / h - 1.0)) ** 0.5
            if reach > 1e-9:
                x, y = x + (x - cx) / reach * swell, y + (y - cy) / reach * swell
        return (x + at[0], y + at[1], z + at[2])

    def vert(i, j, k):
        key = (i, j, k)
        if key not in index:
            index[key] = len(points)
            points.append(where(i, j, k))
        return index[key]

    faces = []
    for i in range(nx - 1):
        for j in range(ny - 1):
            faces.append([vert(i, j, nz - 1), vert(i + 1, j, nz - 1), vert(i + 1, j + 1, nz - 1), vert(i, j + 1, nz - 1)])
            faces.append([vert(i, j + 1, 0), vert(i + 1, j + 1, 0), vert(i + 1, j, 0), vert(i, j, 0)])
    for k in range(nz - 1):
        for i in range(nx - 1):
            faces.append([vert(i, 0, k), vert(i + 1, 0, k), vert(i + 1, 0, k + 1), vert(i, 0, k + 1)])
            faces.append([vert(i + 1, ny - 1, k), vert(i, ny - 1, k), vert(i, ny - 1, k + 1), vert(i + 1, ny - 1, k + 1)])
        for j in range(ny - 1):
            faces.append([vert(nx - 1, j, k), vert(nx - 1, j + 1, k), vert(nx - 1, j + 1, k + 1), vert(nx - 1, j, k + 1)])
            faces.append([vert(0, j + 1, k), vert(0, j, k), vert(0, j, k + 1), vert(0, j + 1, k + 1)])
    surface = js.Surface.from_data(points, faces)
    surface.face_outwards()

    def perimeter(k):
        return ([(i, 0, k) for i in range(nx)] + [(nx - 1, j, k) for j in range(1, ny)]
                + [(i, ny - 1, k) for i in range(nx - 2, -1, -1)] + [(0, j, k) for j in range(ny - 2, 0, -1)])

    loops = [perimeter(0), perimeter(nz - 1)] if boxed else [perimeter(nz // 2)]
    bm = surface.bm
    bm.verts.ensure_lookup_table()
    held = []
    for loop in loops:
        ids = [index[key] for key in loop]
        for a, b in zip(ids, ids[1:] + ids[:1]):
            e = bm.edges.get((bm.verts[a], bm.verts[b]))
            if e is not None:
                held.append(e)
    if seam > 0:
        surface.crease(held, seam)
    if hard:
        surface.sharp(held)
    seams = [spline([points[index[key]] for key in loop], closed=True) for loop in loops]
    if levels:
        surface.subdivide(levels)
    return surface, seams


# ---------------------------------------------------------------------- sheets
def shell(fn, nu, nv, thickness, rim=0.5, both=False):
    """A thick sheet from a parametric surface `fn(u, v) -> (x, y, z)`, u and v from 0 to 1, of
    `nu` by `nv` quads: `thickness` deep (a number, or fn(u, v) -> number) behind its face (the
    face looks along du x dv), or centred on it if `both`. Its rim is a wall that bulges `rim`
    of the thickness outwards: 0 flat, 0.5 round. Returns a closed Surface."""
    U, V = np.linspace(0.0, 1.0, nu + 1), np.linspace(0.0, 1.0, nv + 1)
    F = np.array([[fn(u, v) for v in V] for u in U], dtype=np.float64)
    du, dv = np.gradient(F, axis=0), np.gradient(F, axis=1)
    n = np.cross(du, dv)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    t = np.array([[thickness(u, v) if callable(thickness) else thickness for v in V] for u in U])[..., None]
    front, back = (F + n * t * 0.5, F - n * t * 0.5) if both else (F, F - n * t)
    border = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    side = {}
    for i, j in border:
        o = np.zeros(3)
        if j == 0:
            o -= dv[i, j]
        if j == nv:
            o += dv[i, j]
        if i == 0:
            o -= du[i, j]
        if i == nu:
            o += du[i, j]
        o -= (o @ n[i, j]) * n[i, j]
        side[(i, j)] = o / max(np.linalg.norm(o), 1e-12)
    grid = (nu + 1) * (nv + 1)
    points = [tuple(p) for p in front.reshape(-1, 3)] + [tuple(p) for p in back.reshape(-1, 3)]
    points += [tuple((front[i, j] + back[i, j]) / 2.0 + rim * t[i, j, 0] * side[(i, j)]) for i, j in border]
    at = lambda i, j: i * (nv + 1) + j                                         # noqa: E731
    faces = []
    for i in range(nu):
        for j in range(nv):
            faces.append([at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)])
            faces.append([grid + at(i, j + 1), grid + at(i + 1, j + 1), grid + at(i + 1, j), grid + at(i, j)])
    mid = 2 * grid
    for k, (a, b) in enumerate(zip(border, border[1:] + border[:1])):
        k1 = (k + 1) % len(border)
        faces.append([at(*b), at(*a), mid + k, mid + k1])
        faces.append([mid + k1, mid + k, grid + at(*a), grid + at(*b)])
    surface = js.Surface.from_data(points, faces)
    surface.face_outwards()
    return surface
