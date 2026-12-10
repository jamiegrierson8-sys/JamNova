"""Painted materials that know the density they are seen at, and light that shifts hue (C93).

`jamnova_paint`'s materials size their marks in studs, so a call that reads well on a camera
(about 150 texels a stud) blotches on a desk (30 to 50), and each collection has corrected that
by hand. The functions here size every mark from the density the finished texture will carry:
where there is less room they draw fewer, broader, fainter marks, and a mark that cannot be
drawn at all is left out. They take a `jamnova_paint.Painter` and add to it. Nothing in
`jamnova_paint` changes, so every approved asset paints exactly as before.

    density(p, mask)          texels per stud as the finished texture will carry them
    legible(width, d)         a width no narrower than the texture can draw
    drawable(width, d)        how fully a mark that wide can be drawn: 0 (it would blotch) to 1
    ramp(p, mask)             form light as painters give it: lit faces warmer, shaded ones cooler and richer
    cathedral(P, ...)         the grain field of flat-sawn wood, nested arches, for `carved`
    carved(p, mask, axis)     stylised wood: drawn grain strokes that start and stop, knots, a calm tone
    fabric(p, mask, kind)     upholstery cloth: velvet's pile, linen's weave, wool's heather, boucle's loops
    crease(p, mask, line)     a fold pulled into cloth along a line: a soft rich valley with a lit lip

What they come from (C93, `art/research/reference-pack-study-c93.md`): stylised wood is a few
deliberate, drawn marks, not noise; in shadow a colour moves away from yellow and in light
towards it, so a shaded yellow goes orange rather than olive; what can be painted depends on
texels per stud, not on how important the asset is.
"""
import numpy as np

import jamnova_paint as jp

KEY = (0.45, -0.35, 0.82)          # the painter's key light (`Painter.light`)


# ---------------------------------------------------------------------- density
def density(p, mask, out=1024):
    """Texels per stud (per unit of the build) on the texels of `mask`, as the finished texture
    will carry them: measured between neighbouring texels of one face at the painted size
    `p.size`, then scaled to the written size `out`. props_v1 paints at twice what it writes and
    its fast pictures at what it writes, so out=1024 is right for both."""
    m = mask & p.mask
    steps = []
    for a, b in (((slice(None), slice(None, -1)), (slice(None), slice(1, None))),
                 ((slice(None, -1), slice(None)), (slice(1, None), slice(None)))):
        same = m[a] & m[b] & (p.poly[a] == p.poly[b])
        if same.any():
            steps.append(np.linalg.norm(p.P[a][same] - p.P[b][same], axis=-1))
    if not steps:
        return float("nan")
    step = np.concatenate(steps)
    step = step[step > 1e-9]
    return float(out / p.size / np.median(step)) if len(step) else float("nan")


def legible(width, d, least=2.5):
    """`width` (studs), widened to `least` texels where the texture is too thin to draw it."""
    return max(float(width), least / d) if d and d > 0 else float(width)


def drawable(width, d, lo=1.5, hi=4.0):
    """How fully a mark `width` studs wide can be drawn at density d: 0 where it would span
    under `lo` texels (it could only blotch), 1 from `hi` texels."""
    return float(jp.smooth(lo, hi, width * d)) if d and d > 0 else 1.0


# ---------------------------------------------------------------------- colour
def hsv(c):
    """Colours (.., 3) to hue (0..1, red at 0), saturation and value."""
    c = np.asarray(c, dtype=np.float64)
    mx, mn = c.max(axis=-1), c.min(axis=-1)
    d = mx - mn
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    safe = np.where(d > 1e-12, d, 1.0)
    h = np.where(mx == r, ((g - b) / safe) % 6.0, np.where(mx == g, (b - r) / safe + 2.0, (r - g) / safe + 4.0)) / 6.0
    h = np.where(d > 1e-12, h, 0.0)
    s = np.where(mx > 1e-12, d / np.where(mx > 1e-12, mx, 1.0), 0.0)
    return h % 1.0, s, mx


def rgb(h, s, v):
    """The inverse of `hsv`."""
    h6 = (np.asarray(h, dtype=np.float64) % 1.0) * 6.0
    i = np.floor(h6).astype(int) % 6
    f = h6 - np.floor(h6)
    lo, fall, rise = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    return np.stack([np.choose(i, [v, fall, lo, lo, rise, v]), np.choose(i, [rise, v, v, fall, lo, lo]),
                     np.choose(i, [lo, lo, rise, v, v, fall])], axis=-1)


def toward(h, target, amount):
    """Hue moved towards `target` the short way round, by at most `amount`, never past it."""
    d = (target - h + 0.5) % 1.0 - 0.5
    return (h + np.sign(d) * np.minimum(np.abs(d), amount)) % 1.0


def _shift(c, light, shade, shift=0.05, warm=0.13, cool=0.75, rich=0.30, pale=0.12, gain=None):
    """Colours lit (`light` 0..1) or shaded (`shade` 0..1): hue towards `warm` or `cool`, richer in
    shade, paler in light; value times `gain` if given."""
    h, s, v = hsv(c)
    h = toward(toward(h, warm, shift * light), cool, shift * shade)
    s = np.clip(s * (1.0 + rich * shade - pale * light), 0.0, 1.0)
    if gain is not None:
        v = np.clip(v * gain, 0.0, 1.0)
    return rgb(h, s, v)


def ramp(p, mask=None, light=KEY, amount=0.22, sky=0.10, shift=0.05, warm=0.13, cool=0.75, rich=0.30, pale=0.12):
    """Form light as a painter gives it, in place of `Painter.light` (same `amount` and `sky`):
    faces turned to the key light are lifted and move towards a warm hue (`warm`, a little short
    of yellow); faces turned away are lowered and move towards a cool one (`cool`, violet) and
    grow richer (`rich` adds saturation in shade, `pale` takes a little away in light). A shaded
    yellow goes orange, not olive; a shaded cyan goes blue; a shaded orange goes towards red,
    not mud. `shift` is the most the hue moves (0.05 is eighteen degrees). Greys stay grey."""
    m = p.mask if mask is None else (mask & p.mask)
    if not m.any():
        return
    d = np.array(light, dtype=np.float64)
    d /= np.linalg.norm(d)
    N = p.N[m]
    t = np.clip(amount * (N @ d) + sky * N[:, 2], -1.0, 1.0)
    full = max(amount + sky, 1e-6)
    p.colour[m] = _shift(p.colour[m], np.clip(t, 0, None) / full, np.clip(-t, 0, None) / full,
                         shift, warm, cool, rich, pale, gain=1.0 + t)


# ---------------------------------------------------------------------- wood
def _unit(v):
    v = np.zeros(3) + (np.eye(3)[v] if isinstance(v, (int, np.integer)) else np.asarray(v, dtype=np.float64))
    return v / np.linalg.norm(v)


def _across(a):
    """Two directions across the grain `a`."""
    helper = np.array([0.0, 0.0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    b = np.cross(a, helper)
    b /= np.linalg.norm(b)
    return b, np.cross(a, b)


def cathedral(P, pith, along, across, slope=0.3, offset=0.0):
    """The grain field (studs) of a flat-sawn board, for `carved`. A tree's growth rings are
    cylinders round its pith; a board's face cuts them at a slight angle (`slope`, the rise of
    the face from the pith per stud of length), so each ring shows as an arch: its two arms run
    with the grain (`along`) and close in a crown further along the board, the next ring's
    arch nested round it. `pith` is where the face would meet the pith (put it beyond the
    board's end, so the arches crown one way); `across` is the direction across the face.
    `offset` book-matches: two arch systems mirrored about the pith's line, each that far from
    it."""
    rel = np.asarray(P, dtype=np.float64) - np.asarray(pith, dtype=np.float64)
    a, c = rel @ _unit(along), rel @ _unit(across)
    if offset:
        c = np.abs(c) - offset
    return np.sqrt(c * c + (slope * np.maximum(a, 0.0)) ** 2)


def carved(p, mask, axis=0, seed=3, pitch=0.11, stroke=0.012, knots=0.10, field=None, tone=0.09, contrast=0.55,
           lip=0.30, warm=0.6, breaks=0.5, out=1024):
    """Stylised wood, drawn rather than generated (C93): grain strokes that run with the grain,
    wander, and start and stop with tapered ends, each a dark groove with a lighter lip as if
    carved; knots the grain bends round; a slow change of tone along the board, lighter towards
    yellow and darker towards red.

    Sizes are in studs and are widened to what the texture can draw (`density`): where it is
    thin the strokes become fewer, broader and fainter, and where it cannot draw them at all
    only the tone is painted. `axis` is the grain (0, 1, 2 or a vector). `field`, if given, is
    the grain coordinate of each texel of `mask` (studs; a stroke lies on each multiple of
    `pitch`), for a figure such as `cathedral`; otherwise the grain is straight. `knots` per
    square stud. `breaks` from 0 (every stroke runs unbroken) to 1 (a few short marks). `lip` is
    the carved look: high for rustic, hand-worked wood, near 0 for a smooth furniture finish,
    where grain is colour in the wood and not a groove in it. Returns what it used: density,
    stroke width, pitch, knots."""
    m = mask & p.mask
    if not m.any():
        return None
    d = density(p, m, out)
    width = legible(stroke, d, 2.2)
    room = min(1.0, stroke / width) ** 0.5                            # widened marks are drawn fainter
    if room < 0.25:                                                   # far too thin a texture: tone only
        room = 0.0
    pitch = max(pitch, width * 5.0)
    a = _unit(axis)
    b, c = _across(a)
    P = p.P[m]
    along = P @ a
    q = P - 0.85 * along[:, None] * a[None, :]                       # noise long along the grain
    f = (P @ b + P @ c) if field is None else np.asarray(field, dtype=np.float64).copy()
    f += pitch * (1.2 * (jp.noise(q, pitch * 7.0, seed) - 0.5) + 0.45 * (jp.noise(q, pitch * 2.2, seed + 1) - 0.5))
    rng = np.random.default_rng(seed)
    painted = d * p.size / out                                       # texels per stud as painted
    count = int(rng.poisson(knots * m.sum() / painted ** 2)) if room > 0.15 else 0
    rings = np.zeros(len(P))
    for k in rng.choice(len(P), size=min(count, len(P)), replace=False) if count else []:
        r = legible(0.045, d, 3.0) * rng.uniform(0.8, 1.5)
        rel = P - P[k]
        da = rel @ a
        db = np.linalg.norm(rel - da[:, None] * a[None, :], axis=1)
        e = np.sqrt((da / (2.4 * r)) ** 2 + (db / r) ** 2)
        f += pitch * 0.9 * np.exp(-e * e)                              # the grain swells round the knot
        e = np.sqrt((da / (1.7 * r)) ** 2 + (db / r) ** 2)
        line = width / r
        rings = np.maximum(rings, np.maximum(1.0 - jp.smooth(0.0, line, np.abs(e - 1.0)),
                                             np.maximum(0.7 * (1.0 - jp.smooth(0.0, line, np.abs(e - 0.55))),
                                                        1.0 - jp.smooth(0.18, 0.3, e))))
    s = f / pitch
    near = np.round(s)
    off = (s - near) * pitch                                           # studs from the nearest stroke's centre
    key = q + near[:, None] * np.array([3.17, 1.73, 2.41])           # each stroke its own run of noise
    lo = 0.15 + 0.5 * breaks
    there = jp.smooth(lo, lo + 0.22, jp.noise(key, pitch * 4.0, seed + 2))
    w = width * (0.35 + 0.65 * there)
    groove = (1.0 - jp.smooth(w * 0.35, w, np.abs(off))) * there * room
    lit = jp.smooth(w * 0.5, w * 0.95, off) * (1.0 - jp.smooth(w * 1.3, w * 2.4, off)) * there * room
    slow, streak = jp.noise(q, 0.55, seed + 3) - 0.5, jp.noise(q, pitch * 1.4, seed + 4) - 0.5
    col = p.colour[m] * (1.0 + tone * (2.0 * slow + 0.8 * streak))[:, None]
    col = col * (1.0 + warm * tone * 2.0 * slow[:, None] * np.array([0.25, 0.05, -0.35]))
    dark = np.clip(contrast * groove + 0.8 * contrast * rings * room, 0.0, 1.0)
    col = col * (1.0 - dark[:, None] * np.array([0.72, 0.86, 0.95]))
    col = 1.0 - (1.0 - np.clip(col, 0.0, 1.0)) * (1.0 - (lip * lit)[:, None] * np.array([1.0, 0.92, 0.74]))
    p.colour[m] = np.clip(col, 0.0, 1.0)
    return dict(density=round(d, 1), width=round(width, 4), pitch=round(pitch, 4), knots=count)


# ---------------------------------------------------------------------- cloth
def _plane(P, N):
    """Two coordinates in the surface, chosen by the axis the surface faces most (seams at 45
    degrees are lost in cloth this fine)."""
    ax = np.argmax(np.abs(N), axis=1)
    u = np.where(ax == 0, P[:, 1], P[:, 0])
    v = np.where(ax == 2, P[:, 1], P[:, 2])
    return u, v


def fabric(p, mask, kind="velvet", seed=11, amount=1.0, out=1024):
    """Upholstery cloth, at the density it is seen (C93). The cloth's own light and shade come
    from the form (`ramp`, `occlude`) and, for velvet, a broad sheen on its crests
    (`jp.gloss` with a low power); this paints only the surface:

    velvet   a fine pile mottle, and faint broad crushing (its light along its turns is `sheen`)
    linen    a slubbed weave of crossing threads
    wool     a heather of lighter and darker flecks of nearby hue
    boucle   small loops, lit above and shaded below

    Each mark is drawn only as far as the texture can carry it (`drawable`); below that the cloth
    keeps its broad patches and nothing finer. Returns the density."""
    m = mask & p.mask
    if not m.any():
        return None
    d = density(p, m, out)
    P, N = p.P[m], p.N[m]
    col = p.colour[m]
    if kind == "velvet":
        fine = legible(0.016, d, 2.5)
        k = drawable(0.016, d) * amount
        mottle = jp.noise(P, fine, seed) - 0.5
        crush = jp.noise(P * np.array([1.0, 1.0, 0.6]), 0.45, seed + 1) - 0.5
        col = col * (1.0 + 0.10 * k * mottle + 0.04 * amount * crush)[:, None]
    elif kind == "linen":
        pitch = legible(0.026, d, 3.0)
        k = drawable(0.026, d, 2.0, 5.0) * amount
        u, v = _plane(P, N)
        slub = jp.noise(P * np.array([1.0, 1.0, 1.0]), pitch * 5.0, seed) - 0.5
        warp = np.abs(np.sin(np.pi * (u / pitch + 0.25 * slub)))
        weft = np.abs(np.sin(np.pi * (v / pitch - 0.25 * slub)))
        weave = (warp * weft) - 0.5
        col = col * (1.0 + 0.16 * k * weave + 0.10 * amount * slub)[:, None]
    elif kind == "wool":
        fleck = legible(0.014, d, 2.5)
        k = drawable(0.014, d) * amount
        n = jp.noise(P, fleck, seed)
        light, dark = jp.smooth(0.62, 0.78, n), jp.smooth(0.38, 0.22, n)
        col = _shift(col, light * 0.6 * k, dark * 0.6 * k, shift=0.03, rich=0.2, pale=0.2,
                     gain=1.0 + 0.16 * k * (light - dark))
        col = col * (1.0 + 0.08 * amount * (jp.noise(P, 0.4, seed + 1) - 0.5))[:, None]
    elif kind == "boucle":
        loop = legible(0.03, d, 4.0)
        k = drawable(0.03, d, 3.0, 7.0) * amount
        n1, n2 = jp.noise(P, loop, seed), jp.noise(P + np.array([0.0, 0.0, loop * 0.35]), loop, seed)
        top = np.clip(n1 - n2, 0, None) * 6.0                         # a loop's upper edge catches light
        under = np.clip(n2 - n1, 0, None) * 6.0
        broad = jp.noise(P, 0.18, seed + 1) - 0.5                     # clumps of loops, kept when the loops cannot be
        col = col * (1.0 + k * (0.18 * jp.smooth(0.0, 1.0, top) - 0.22 * jp.smooth(0.0, 1.0, under)) + 0.12 * amount * broad)[:, None]
    else:
        raise ValueError(f"no cloth called {kind!r}")
    p.colour[m] = np.clip(col, 0.0, 1.0)
    return round(d, 1)


def convexity(p, mask=None, smooth=2):
    """How sharply the surface turns at each texel, in turns per stud: about 1/r on a ball of
    radius r, 1/2r on a roll (the mean of the two directions), 0 on a flat face, below 0 in
    hollows and sewn valleys. Measured from neighbouring texels' positions and normals on the
    same part, so it follows the form and not the mesh's density (Blender's pointiness does
    not); a hard edge is not a turn here (`Painter.edges` paints those). `smooth` passes of
    averaging calm it. Returns a (size, size) array, 0 off `mask`."""
    m = p.mask if mask is None else (mask & p.mask)
    pairs = []
    with np.errstate(invalid="ignore", divide="ignore"):
        for axis in (0, 1):
            for step in (1, -1):
                ok = m & np.roll(p.mask, step, axis=axis) & (np.roll(p.id, step, axis=axis) == p.id)
                dP = np.roll(p.P, step, axis=axis) - p.P
                dN = np.roll(p.N, step, axis=axis) - p.N
                pairs.append((ok, np.einsum("...d,...d->...", dP, dP), np.einsum("...d,...d->...", dN, dP)))
        spacing = np.median(np.sqrt(np.concatenate([L2[ok & (L2 > 0)] for ok, L2, _ in pairs])))
        total, count = np.zeros(m.shape), np.zeros(m.shape)
        for ok, L2, dot in pairs:
            ok = ok & (L2 > 0) & (L2 < (3.0 * spacing) ** 2)        # the same face of the form, not another island
            dN2 = np.einsum("...d,...d->...", np.roll(p.N, step, axis=axis) - p.N, np.roll(p.N, step, axis=axis) - p.N)
            ok = ok & (dN2 < 0.36)                                     # nor across a hard edge (caught edges are `edges`)
            total += np.where(ok, dot / np.where(ok, L2, 1.0), 0.0)
            count += ok
    k = np.where(count > 0, total / np.maximum(count, 1), 0.0)
    has = m & (count > 0)
    for _ in range(smooth):
        acc, n = np.zeros(m.shape), np.zeros(m.shape)
        for axis in (0, 1):
            for step in (1, -1):
                acc += np.roll(np.where(has, k, 0.0), step, axis=axis)
                n += np.roll(has, step, axis=axis)
        k = np.where(has, (k + acc) / (1.0 + n), 0.0)
    return np.where(m, k, 0.0)


def sheen(p, mask, amount=0.25, lo=0.6, hi=4.0, colour=(1.0, 0.95, 0.85), deep=0.0, light=None):
    """Pile or a soft finish catching the light where the form turns: lighter and a little paler
    on rolls, crests, welts and rounded edges, in proportion to how sharply they turn
    (`convexity`, from `lo` to `hi` turns per stud), while flat faces keep their colour. This is
    how velvet reads in a picture that cannot know where the viewer stands: deep colour in its
    faces, light along its turns. `deep` also darkens and richens the hollows; `light` (a
    direction) favours turns that face it."""
    m = mask & p.mask
    if not m.any():
        return
    k = convexity(p, m)[m]
    rim = jp.smooth(lo, hi, k)
    if light is not None:
        L = np.asarray(light, dtype=np.float64) / np.linalg.norm(light)
        rim = rim * (0.55 + 0.45 * np.clip(p.N[m] @ L, 0.0, 1.0))
    col = 1.0 - (1.0 - p.colour[m]) * (1.0 - np.array(colour) * (amount * rim)[:, None])
    if deep:
        hollow = jp.smooth(-lo, -hi, k) * deep
        col = _shift(col, np.zeros(len(col)), hollow, shift=0.04, rich=0.3, pale=0.0, gain=1.0 - 0.5 * hollow)
    p.colour[m] = np.clip(col, 0.0, 1.0)


def crease(p, mask, line, width=0.05, depth=0.35, lip=0.18, ends=0.35, light=KEY, out=1024):
    """A fold pulled into cloth along `line` (points, studs, on or near the surface): a soft
    valley that grows darker and richer towards its centre (as `ramp` shades), its side that
    faces the light a little lit, fading out over `ends` (a share of its length) at both ends,
    as a pull does between buttons or where cloth gathers. `width` is half the valley's width,
    widened to what the texture can draw."""
    m = mask & p.mask
    pts = np.asarray(line, dtype=np.float64)
    if not m.any() or len(pts) < 2:
        return
    d = density(p, m, out)
    w = legible(width, d, 2.5)
    lo, hi = pts.min(axis=0) - 3 * w, pts.max(axis=0) + 3 * w
    idx = np.flatnonzero(m)
    P = p.P[np.unravel_index(idx, m.shape)]
    inside = np.all((P >= lo) & (P <= hi), axis=1)
    idx, P = idx[inside], P[inside]
    if not len(idx):
        return
    A, B = pts[:-1], pts[1:]
    AB = B - A
    L = np.linalg.norm(AB, axis=1)
    t = np.clip(np.einsum("nkd,kd->nk", P[:, None, :] - A[None], AB) / np.maximum(L * L, 1e-12), 0.0, 1.0)
    near = A[None] + t[..., None] * AB[None]
    dist = np.linalg.norm(P[:, None, :] - near, axis=2)
    k = np.argmin(dist, axis=1)
    rows = np.arange(len(P))
    v = dist[rows, k]
    s = (np.concatenate([[0.0], np.cumsum(L)])[k] + t[rows, k] * L[k]) / max(L.sum(), 1e-12)
    fade = jp.smooth(0.0, ends, s) * jp.smooth(0.0, ends, 1.0 - s)
    valley = np.exp(-(v / w) ** 2) * fade * depth
    N = p.N[np.unravel_index(idx, m.shape)]
    L3 = np.array(light, dtype=np.float64) / np.linalg.norm(light)
    tangent = L3[None] - (N @ L3)[:, None] * N
    side = np.einsum("nd,nd->n", P - near[rows, k], tangent) > 0
    lit = lip * fade * np.exp(-((v - 1.4 * w) / (0.6 * w)) ** 2) * side
    touched = (valley > 1e-4) | (lit > 1e-4)
    at = np.unravel_index(idx[touched], m.shape)
    valley, lit = valley[touched], lit[touched]
    p.colour[at] = _shift(p.colour[at], lit, valley, shift=0.04, rich=0.35, pale=0.1, gain=1.0 - valley + 0.5 * lit)
