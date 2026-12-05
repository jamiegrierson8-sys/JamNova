# Reference library

Images that set the standard, and what to take from each. Look here before starting an asset
and again at the critique step (`../QA.md`).

**Status decides how an image may be used.**

| Status | Meaning | Use as a benchmark? |
|---|---|---|
| Approved | The user said it is good, in their words | Yes |
| User-supplied | The user gave it as a reference for a task | For what the note says (subject or style) |
| Awaiting verdict | Passed my own gate; the user has not judged it | No. Compare against it, but it proves nothing |
| Superseded / rejected | Kept as an example of what not to do | Only as a warning |

Only the user's words move anything into **Approved**.

Layout: `user/` holds references the user supplied; `models/` holds reference 3D models and
their measured figures; `renders/<slug>/` holds QA sheets, close-ups and `review.md` for each
JamNova asset.

## The style standard

### `models/kaykit/` — 177 models in three KayKit packs — 2026-12-04

Supplied by the user as a **style** reference: "These assets represent the standard of
stylised 3D modelling I want you to achieve." This is the benchmark for form, proportion,
bevels, layering and construction on every asset. How to consult them, what they measure and
the techniques taken from them: `MODELS.md`. Their textures and materials: `TEXTURES.md`
(knowledge only; texturing is opt-in). Not taken from them: 8-sided rounds.

## Approved benchmarks

No JamNova asset yet.

## User-supplied references

### `user/gaming-pc-product-render.webp` — 2026-12-04

A product render of a custom gaming PC in a panoramic glass case, given with "can you make
this in blender for me?". A **subject** reference: it says what to build, not what style to
build it in (the user asked for "stylised, roblox style").

What makes it effective, and worth carrying into any asset:

- **Three-colour discipline.** Black, one dominant glow (green) and one minor glow (blue).
  Nothing else competes.
- **Glow against dark.** Every bright thing sits on a near-black surround, so a small amount of
  light reads as a lot.
- **A clear order of attention.** The screen first, then the ring of fans, then the graphics
  card. Each is a different shape: rectangle, circles, slab.
- **Rhythm by repetition.** Seven identical fans in rows; the dotted LED strips echo it at a
  smaller scale.
- **One signature shape.** The corner cut off at 45° to hold the screen is what makes this
  case this case.

What not to take from it: photographic detail, real proportions, the eye-level viewpoint, and
the branding. The mascot and the "Unseen Barriers" name are someone's brand and are not
reproduced; a neutral placeholder stands in.

## Awaiting verdict

### gaming PC, version 4 — 2026-12-04

No images filed: the user asked for no renders or presentations. Open
`assets/blender/gaming-pc-edit.blend` (set the viewport's solid colour to Texture); the review
is `renders/gaming-pc/review.md`. 14,426 triangles, 3 × 3 × 2 studs, 24 objects, one 1024 px
atlas. The first asset built with `jamnova_kit.py` and the first coloured one (ART_STYLE C16).

Qualities I believe are worth reproducing (my judgement, unconfirmed):

- Cap and base as lofts that belly out; turned feet, pump, hubs and fittings.
- One wide chamfer per piece; slots cut through panels over a dark floor.
- Roof rails with collars: silhouette and a light-value focal point on top.
- A spectrum strip mapped round each light part with a triangle wave, so there is no seam.
- Three clear case values (graphite caps, gunmetal shell, slate frames) under aluminium trim.

## Superseded

### gaming PC, version 3 — 2026-12-04

Neutral grey, built to the refinement brief (C6–C11). No verdict; the user then asked for it
to be rebuilt with the reference models' techniques. Against those models it fell short in
five ways (`MODELS.md`, last section): straight extrusions, 45 % raw corners, multi-segment
bevels, 137 pieces of which 77 tiny, bare joints. Files: `assets/roblox-ready/gaming-pc-v3/`,
`assets/blender/gaming-pc-v3-edit.blend`, `pipeline/blender/builds/gaming_pc_v3.py`.

### `renders/gaming-pc/gaming-pc-v2-qa.png` — gaming PC, version 2 — 2026-12-04

Passed my own gate; the user then asked for a refinement pass rather than approving it. What
they asked to change is the lesson (LESSONS L-018): the single 0.12 chamfer was far too small,
the roof fan rims stood proud, the interior was sparse, and the dashes round the window were
"disconnected decorative rectangles". What survived into v3: the silhouette, the proportions,
the 45-degree screen corner, fans on the roof. Files: `assets/roblox-ready/gaming-pc-v2/`,
`assets/blender/gaming-pc-v2-edit.blend`, `pipeline/blender/builds/gaming_pc_v2.py`.

### `renders/gaming-pc/gaming-pc-v1-qa.png` — gaming PC, version 1 — 2026-12-04

Presented to the user without a critical review; no verdict was given, and my own review then
failed it. Kept as the "generic low-poly" example:

- Dark box from the gameplay camera: nothing on the roof.
- Plain block silhouette.
- Milky glass hiding a dark-on-dark interior.
- Dots, slats and lines too small to survive distance (see the moiré in the distance tile).
- Flat stickers for every exterior detail.

The deliverables are archived in `assets/roblox-ready/gaming-pc-v1/` in case the user prefers
it; its build script was overwritten (LESSONS L-009).
