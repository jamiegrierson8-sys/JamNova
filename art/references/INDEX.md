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

### gaming PC, version 5 — approved 2026-12-05 ("perfect")

"To me the PC in V5 was / is perfect. The PC that is currently on the desk in the workspace is
perfect." (C24) The first benchmark to compare any new work with, and not to be changed unless
the user asks. Files: collection `JamNova_gaming-pc` in `assets/blender/desk-set.blend`,
`pipeline/blender/builds/gaming_pc.py`, `assets/roblox-ready/gaming-pc/`; capture
`renders/gaming-pc/v5-roof-back-far-side-viewport.png`; review `renders/gaming-pc/review.md`.
14,866 triangles, 2.07 × 2.08 × 1.40 studs (two-thirds of version 4's size), the set's atlas.

### gaming chair, third version — approved 2026-12-05 ("Approve chair v3")

"Approve chair v3" (C27), given on the build made for C26: "smoother and cleaner" edges, "much
closer to the reference" (`user/desk-setups/chair-rgb-grey-white.webp`). The set's approved
upholstered asset. Files: collection `JamNova_gaming-chair` in `assets/blender/desk-set.blend`,
`chair()` in `pipeline/blender/builds/desk_set.py`, `assets/roblox-ready/gaming-chair/`;
captures `renders/desk-set/v3-chair-viewport.png`, `v3-chair-closeup-viewport.png`,
`v3-scene-viewport.png`; review `renders/desk-set/review.md` (the chair's section). 7,396
triangles, 3.26 wide × 3.00 deep × 5.27 tall in studs, the set's atlas.

Reproduce: upholstery rims rolled in three steps, with the hidden back rim and every hard part
(base, posts, hinge) kept on the single crisp chamfer; one flowing outline drawn once and reused
by every layer; bolsters as single wedges; the reference's own layout followed before adding
parts it does not have.

What the approval does not say: the weaknesses listed in the review were not asked to be fixed,
and were not praised either; dropping the violet, the plain mark and the kept Desk V2 base are
supported on this chair only, not stated as rules (ART_STYLE, "Not confirmed yet"); whether
other assets should be smoothed the same way is open (question 11). The Desk V2 chair is kept
as `assets/roblox-ready/gaming-chair-v2/`.

### gaming PC, version 4 — approved 2026-12-05 ("broadly approved in style and quality")

"Approximately 90% of the way towards the artistic standard I want… particularly the
stylisation, bevelling, layered geometry, texture quality and overall proportions." (C17)
Files: `assets/blender/gaming-pc-v4-edit.blend` (viewport solid colour: Texture),
`assets/roblox-ready/gaming-pc-v4/`, `pipeline/blender/builds/gaming_pc_v4.py`. 14,426
triangles, 3 × 3 × 2 studs, one 1024 px atlas.

Reproduce: cap and base as lofts that belly out; turned feet, pump, hubs, fittings; one wide
chamfer per piece; slots cut into panels; roof rails with collars; spectrum lights mapped
without a seam; three clear case values under aluminium trim.

Do not reproduce (what the user marked down, `renders/gaming-pc/v4-feedback/`): the scattered,
lopsided back; feet whose flare melted into the cap; the tube meeting the pump at a tangent;
a dark slot floor in the plane of the light bar (z-fighting); rails lying on the roof.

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

### `user/desk-setups/` — five in-game desk setups — 2026-12-05

Supplied as references "closer to the subject matter" for "gaming setup / desk environment
assets" (C18). **Subject and art direction**: purple dual-monitor, toxic yellow-green, white,
fire and skeleton themes, all on the same wooden desk against a striped blue wall.

What to take: a warm plank desk with a row of drawer fronts and pale chunky pulls; the tower
about as tall as the monitor's screen and a keyboard about as wide as the tower; keyboards
with fat individual keycaps in two tones; each setup held to two or three colours with its
lights as the accent; dark screens; everything oversized and simple enough to read from a
high camera. What I did not take: the themes themselves (flames, skulls) and plain black
screens (I drew a dim dashboard; say if they should be off).

### `user/desk-setups/chair-racing-red-black.png` — racing gaming chair — 2026-12-05

Supplied for the chair (C19): "overall silhouette", "seat and backrest proportions", "side
bolsters", "padding breakdown", "sharper, more sculpted upholstery forms", "premium
gaming-chair character". "Guidance, not a strict copy target."

What to take: the winged, waisted back; bolsters that stand forward of a quilted centre;
accent inserts on the wings; harness slots; strapped head and lumbar pillows; loop armrests;
accent inlays on the base legs. Not taken: its red (the set's violet is used), the footrest,
any maker's marks.

### `user/desk-setups/chair-rgb-grey-white.webp` — racing gaming chair with light strips — 2026-12-05

Supplied for the chair's third version (C26): "Push the design much closer to the reference
image(s), while still fitting the established art style of the set." "A cleaner, more faithful
result."

What to take: smooth charcoal upholstery; one winged back with the head built in; deep side
bolsters with a light strip along their inner edge, running on into the seat; two white bands
across the upper back and a white stripe each side of the lumbar; a slot under the head; a
bucket seat with a white outline; arched armrest pads on leaning posts; a plain five-star base
with pale hubs. Not taken: the maker's logo (a plain mark stands in), the carbon pattern on the
bolster sides, the room.

## Baseline

### the desk set, second pass ("Desk V2") — baseline since 2026-12-05

"Having reviewed the different iterations, I believe Desk V2 is the strongest version
artistically. Let's revert to Desk V2 and use that as our baseline for further development."
"The objective is to refine what already works, not reinvent it." (C23) The version to refine,
one improvement at a time; not declared finished. Its texturing, with the PC's, is liked as it
is: "I am a big fan of the texturing style used in desk v2 and pc v5." (C25)

The first pass (`renders/desk-set/v1-family-viewport.png`) was "a strong result overall" but
"too soft, rounded or over-smoothed" in places (C19); kept as `desk_set_v1.py`,
`assets/blender/desk-set-v1.blend`, `assets/roblox-ready/<slug>-v1/`.

Second pass: every chamfer a crisp facet across all ten assets; new keyboard, mouse and
chair. Captures `renders/desk-set/v2-*.png`; review `renders/desk-set/review.md`; scene
`assets/blender/desk-set-v2.blend`; exports `assets/roblox-ready/<slug>/` (the chair's as
`gaming-chair-v2/`).

The one asset changed since the baseline is the chair: its third version (C26) is approved
(C27) and listed under "Approved benchmarks" above. Every other asset is as in Desk V2.

### the asset lineup — awaiting a verdict — 2026-12-05

The second composition asked for in C26: all ten assets in one row in front of the desk scene,
as view-only twins (`JamNova_lineup`). The user has not judged it. Captures
`renders/desk-set/v3-lineup-viewport.png`, `v3-lineup-right-viewport.png`,
`v3-scene-and-lineup-viewport.png`. Scene with both compositions: `assets/blender/desk-set.blend`.

## Set aside (kept in git, tag `archive/style-experiments-2026-12-05`)

### `primary/` — seven style images, and the two speaker style studies — 2026-12-05

The user supplied seven images as "primary artistic references" (C20) and I built two style
studies and a texture painter towards them. After reviewing the iterations the user returned
to Desk V2 (C23). The images stay in `primary/` as the user's material; they are not a working
standard. The studies, the painter and the framework written for them are at the tag.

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
