# style-study — review

Status: **study; both versions corrected by the user.** Not a delivered asset and not a
benchmark. Version 1 (C21): texture "much closer to what I want", geometry cartoonish. Version 2
(C22): "The latest texturing changes are a significant regression... highlights are too thick,
bright and uniform, the colours are excessively saturated, and the surface shading looks
artificial"; and for modelling, a hybrid that evolves the gaming PC rather than "overly angular,
faceted models".
Now (2b): version 2's geometry, the painter restored to its first form, palette taken down a
step. Unjudged. `v2b-painted-viewport.png`. The rejected texture is kept in
`assets/textures/style-study-v2-varied/` and shown in `v2-painted-viewport.png`.
Version / date: 2 — 2026-12-05
Result: 1,654 triangles, 7 objects, 1.08 × 0.95 × 1.63 studs, one 1024 px painted texture.
`kit.coplanar` clean. Not exported, not through prep.
Source: `pipeline/blender/builds/style_study.py` · `pipeline/blender/jamnova_paint.py` ·
texture `assets/textures/style-study/style-study.png` · scene copy
`assets/blender/style-study.blend` (collection `JamNova_style-study`, beside the set at x = 7)
Captures: `v2-grey-viewport.png` (form only; taken before the dust cap was made smaller),
`v2-painted-viewport.png` (flat viewport light)
Version 1 kept: `style_study_v1.py`, `assets/blender/style-study-v1.blend`,
`assets/textures/style-study-v1/`, `v1-*.png`.

## The user's notes on version 1, and what version 2 does

| Note | Change |
|---|---|
| "The hourglass silhouette is unnecessarily exaggerated" | A stout, upright cabinet: walls two per cent in from base to top, broad cut corners, one broad flat chamfer round the top |
| Rims "disproportionately thick"; "oversized trims" | Cap and plinth gone. The base is a 0.07 recessed step |
| Drivers "larger, more recognisable and more geometrically defined" | Woofer 0.67 across on a 0.74 baffle, in five layers: chamfered flange, sunken light ring, rolled surround, faceted cone, domed cap. Tweeter: flange, faceted horn, dome. Both stand slightly proud of a dark recessed baffle |
| Rear and side details "somewhat arbitrary" | Sides: a carry handle (bar across a pocket). Rear, on the centre line: a flared bass port over a terminal cup with two posts. Top: a volume knob in a lit well. Grips, bolted plate and nicks removed |
| Highlights "too uniform" | Varied strokes with corner dabs: rejected in C22 ("too thick, bright and uniform") and withdrawn. The painter is back in its first form |
| "Retain crisp edges, broad chamfers and selective smooth shading" | Everything faceted except the surround and the two domes |
| "Use more polygons where they meaningfully improve the shape" | 1,150 → 1,654 triangles, the increase almost all in the drivers |

## Weaknesses that remain

1. The cabinet is cut-cornered and faceted throughout: the angular extreme C22 rules out. Under
   the hybrid it would have generous controlled bevels and smooth housing surfaces, with the
   drivers' hard flanges against a soft surround. Not rebuilt, by instruction.
2. The cabinet's sides, back and top are large plain faces: short of "rich geometric detail".
3. The painter still puts a thin line on every lit hard edge; a painter would choose a few.
4. Ten-sided flanges and cones read as decagons (the user's 10-side rule).
5. The dark surround sits on a dark baffle, so the woofer reads as rings more than one driver.

## Resting on my interpretation

That "the previous texturing methodology" is the painter before its last change, not the
gradient atlas; the calmer palette (slate indigo, muted magenta, cyan glow); keeping version
2's geometry as the "useful geometric improvements".

## Not checked

No export or prep, no renders, nothing in Roblox (by instruction). The painter has not been
tried on a large or instanced asset.
