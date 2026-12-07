# Camera tiers and their stands, second version (the refinement asked for in C38) — review

Status: **judged 2026-12-06 (C39): geometry improved, colour still flat — not approved.** "The camera
models have improved geometrically, but they still feel visually flat." Tier 3's colours are
fine; tier 1 "looks like its from fisher price"; "the green one also doesnt look great". The
verdict in full: `feedback-2026-12-06.md`. Superseded by the third version
(`../camera-tiers-v3/review.md`); kept. Everything below is the review as presented. · built 2026-12-06 · brief: ART_STYLE C37 (the ten cameras and a
stand for each) and C38 (the first build judged "good… particularly effective" at gameplay
distance, "slightly too simplistic, conservative and visually uninteresting" up close; "refine
the existing cameras rather than completely remake them"; the full text is
`../camera-tiers/feedback-2026-12-06.md`).
Approach: dark hard-surface, finished part by part, as the benchmark `gaming-pc-hs-v3`
(`../../BENCHMARK.md`, C33) — unchanged. This is the first build's ten concepts, method and
helpers with proportions, colour and detail pushed. Nothing here is a rule yet: by C38's last
sentence, no stylistic lesson from this round enters the permanent framework until the user has
evaluated it.

Captures (solid-shaded viewport, textures shown; no renders, by instruction). "Before and after"
sheets put the first build's filed captures above this build's, same view:

- Close: `close-before-after-tiers-01-05-viewport.png`, `close-before-after-tiers-06-10-viewport.png`,
  `cameras-close-viewport.png` (the ten alone, larger), `backs-close-viewport.png`,
  `on-stands-viewport.png`, `stands-viewport.png`.
- Gameplay distance: `gameplay-distance-before-after-viewport.png` (each camera on its stand at
  200 px a tile, about the size a 3–5 stud prop takes on a 1080p screen from roughly 20 studs),
  `scene-true-scale-before-after-viewport.png` (the whole set at true relative scale). Both are
  viewport captures scaled down — **a stand-in for gameplay distance, not Roblox** (no Studio
  lighting, no engine materials).

Source: `pipeline/blender/builds/camera_tiers_v2.py` (imports the first build's helpers and
changes nothing in it) · atlas `pipeline/blender/builds/camera_tiers_v2_atlas.py` →
`assets/textures/camera-tiers-v2/camera-tiers-v2-atlas.png` · scene
`assets/blender/camera-tiers-v2.blend` · each asset separately: `assets/roblox-ready/<slug>/`
(`.glb`, `.fbx`, manifest) and `assets/blender/<slug>.blend`, slugs `camera-tier-NN-v2` and
`camera-stand-NN-v2` (object prefixes `CAMNNv2_`, `STDNNv2_`).

Nothing approved or earlier was changed: the benchmark, the PC tiers, the kit, the first camera
build (`camera_tiers.py`, its atlas, its exports and `camera-tiers.blend`) are as they were.

## What changed, against C38's lists

- **Proportions.** Lens barrels a tenth to a third wider across the set (tier 1 the most) and longer; grips
  deeper and taller (the reflex grip stands 0.54 off the body, was 0.40, authored units); shutter buttons on
  collars, dials with ribbed edges, a taller prism housing; bodies a little thicker. Structure is
  still sharp blocks with the same folded chamfer; only functional parts are round.
- **Colour.** Eight muted swatches added to the atlas (teal, navy, sky, burgundy, cream, tan,
  olive, brick), each a narrow value gradient like the rest. One identity per tier (table below).
  No swatch is more saturated than the PC tiers' red and blue; no painted highlights.
- **Detail, each belonging to its camera.** Tier 1: wind wheel through the back, frame counter,
  finder hump, ridged flash, finger grooves. 2: mode dial, telescoping barrel in four steps,
  bezelled screen, four-way pad, port door. 3: a print leaving the slot, lighten/darken switch,
  film door, eyepiece with a rubber cup, grooved base. 4–6: ribbed zoom ring, finger pad on the
  grip, thumb pad, port door, strap lugs, lens-release button; 5 adds a silver top deck, tan
  leather, a brass ring and a flash gun with its own screen and lock ring; 6 a sight in the hot
  shoe and an olive band and hood on the white lens. 7: wood grip with finger slots, brass
  thumbscrews on the shade, a ribbed winding dial, a digital back. 8: a microphone on the handle,
  two audio dials, a port plate. 9: red anodised mount ring, clamps and hub, a media door, a roof
  vent. 10: gold reel plates with five holes on both faces of two separate magazines, a lit ring
  on the lens, gold motors.
- **Lens glass.** Three levels instead of one dome: a dark bezel set back inside the rim, the
  glass dome with a bevelled edge, a dark centre element standing on it (gold bezels on 7 and 10).
- **Stands.** Same ten kinds. Legs 20–50 % thicker (the cine tripods the most), heavier crowns and locks, and each takes its
  camera's accent: yellow bands (1), sky (2), brick (3), bright legs with red locks (4), tan
  leather sleeves (5), olive sleeves (6), burgundy carriage and a brass hand wheel (7), amber
  locks and trim (8), red (9), navy dolly arms with gold (10).

## The ten

| Tier | Camera · identity | Selling point | Camera X × Y × Z, studs | Camera tris (first build) | Stand tris (first) |
|---|---|---|---|---|---|
| 1 | Single-use film camera · teal shell, yellow sleeve, red button | big red shutter button, wind wheel | 0.85 × 1.39 × 1.01 | 2,120 (1,332) | 462 (278) |
| 2 | Pocket digital · powder blue under a silver deck | stepped telescoping zoom | 0.83 × 1.35 × 0.82 | 2,992 (1,856) | 860 (860) |
| 3 | Instant camera · cream over brick red | a print on its way out, spectrum stripe | 1.60 × 1.43 × 1.19 | 2,834 (1,572) | 1,018 (1,018) |
| 4 | Entry reflex · brick red with a black grip | first big lens, ribbed zoom ring | 1.57 × 1.63 × 1.40 | 4,088 (2,250) | 984 (914) |
| 5 | Pro reflex outfit · black, silver deck, tan leather, brass | battery grip, flash gun, hooded fast zoom | 2.00 × 1.63 × 2.92 | 6,072 (3,648) | 1,342 (1,234) |
| 6 | Wildlife rig · olive body, white telephoto | the long white lens and hood, a sight | 3.02 × 1.65 × 1.91 | 5,252 (3,606) | 1,302 (1,194) |
| 7 | Medium-format studio · bright metal, burgundy leather, wood, brass | the cube under a square shade | 2.45 × 1.70 × 1.59 | 4,076 (2,764) | 1,096 (760) |
| 8 | Compact cinema · slate blue with amber | first shoulder camera, microphone | 3.10 × 1.42 × 1.95 | 5,242 (3,538) | 1,428 (1,428) |
| 9 | Production cinema · ivory in a black rig, red anodising | matte box, flag, kit on every side | 3.60 × 1.69 × 2.25 | 6,060 (5,150) | 1,492 (1,492) |
| 10 | Studio film flagship · navy, gold, the spectrum | twin gold reels, motorised zoom, monitor | 4.43 × 2.66 × 2.55 | 10,284 (6,822) | 3,268 (2,500) |

Totals: cameras 49,020 triangles (first build 32,538), stands 13,252 (11,678).

## Checks

- `kit.coplanar`: nothing on any of the twenty. Cleared on the way: finder glass 0.01 proud of
  its housing (1); viewfinder arm 0.01 inside the handle post (8); gimbal pivot cap flush with
  the swing arm (stand 6); the two magazines of tier 10 overlapping each other after being
  enlarged (moved apart — they are now two separate reels); and one false report on tier 6,
  where the almost-flat glass dome was matched against a rim on the other side of the lens
  (it disappeared when the asset was moved to the origin; the dome is now flat-crowned with a
  real bevel, which removes it at any position).
- `kit.audit(approach="hard-surface")`: no notes on any camera. Raw 90-degree corners 0.48–0.61
  (range 0.35–0.75); chamfer over piece 0.035–0.077 (range up to 0.08). The ten stands carry
  notes, as in the first build: they are tubes, and the corner figures were made for boxes.
- `kit.values`: read on all twenty. Changed because of it: tier 10's navy lifted so the body
  separates from the black lens. Pairs still reported close and left: dark parts that are not
  neighbours (battery, matte box, barrel), and matches that are intended (olive body and olive
  hood; silver deck and silver lens ring).
- Export (`jamnova prep --source-units studs --keep-parts --keep-normals --no-preview`, then
  `scripts/check_glb.py`) on all twenty: triangle counts unchanged through prep, 0 mismatched
  plane buckets, vertex-normal drift at most 0.02 degrees.
- Looked at and fixed before filing: tier 3's print was grey (now paper white) and its eyepiece
  a blank black cube (now a housing with a rubber cup and glass); the cine tripods' legs still
  read thin on the first pass (thickened again).

## Weaknesses that remain (most serious first)

1. **Tiers 9 and 10 are still mostly black from the front.** The matte box, rods and rig cover
   the ivory and navy bodies; their colour shows from the side and back more than head-on.
2. **The lens glass is one blue-violet on all ten.** It has more depth than before, but nothing
   in the glass itself says "cheap" or "expensive" except the gold bezel on 7 and 10.
3. **Some backs and sides are still quiet.** Tier 1's back is two flat fields with a label and a
   wheel; tier 3's rear slope is plain cream with one eyepiece; tiers 4–6 share one back layout
   (one helper builds all three).
4. **Two identity colours are partly hidden.** Tier 7's burgundy leather sits behind the wood
   grip on the show side (it shows fully on the far side); tier 6's white barrel is largely
   behind its olive hood from the front.
5. **The yellow sleeve still reads mustard** under the viewport's lighting (as in the first build).
6. **Heavier.** Cameras are half as heavy again in triangles; tier 10 is 10,284 and 4.4 studs
   long with its matte box.
7. **Stand 7 is the plainest stand** (a column on a cross base), and the low stands (2 and 3)
   differ from each other mainly by colour and a centre column.
8. **Tier 2's powder blue is close to grey** at distance; of the ten identities it is the weakest.

## Resting on my interpretation (not confirmed)

- That "refine, not remake" means a second version beside the first, same concepts and stands,
  rather than editing the first build in place.
- The colour identity chosen for each tier, and that the stands should take their camera's accent.
- How far "exaggerate" goes: lenses up by a tenth to a third, grips by about a third, legs by a fifth to a half, not more.
- "Artistic freedom beyond realism" used lightly: twin gold reels and a lit lens ring on tier
  10, a wood grip on 7, an olive wildlife body on 6. Every camera still follows a real type.
- Gameplay distance shown as scaled-down viewport captures (see above).
- Carried over from the first build, still unconfirmed: the mapping of the six references to
  tiers 1, 2, 3, 4, 8 and 9; the four invented tiers; one invented mark for all ten; prop scale.

## Not checked

- Nothing imported into Roblox Studio, by standing instruction (C18): how the GLBs import, each
  embedding its own copy of the atlas; how the new muted colours look under Studio lighting;
  the spectrum and tally lights as Neon.
- No renders, silhouette tiles or distance tiles (C11).
- The six reference images were not looked at again for this round; the concepts were carried
  from the first build.
- `pipeline/roblox/style_parts.luau` does not know the `CAMNNv2_…` / `STDNNv2_…` prefixes.
- The undersides were not captured.
