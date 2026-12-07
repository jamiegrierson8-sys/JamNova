# Camera tiers (ten progression cameras, each with a stand) — review

Status: **judged 2026-12-06 (C38): good, to be refined** — effective at gameplay distance with a
clear progression; up close "slightly too simplistic, conservative and visually uninteresting
compared with our PC assets" (`feedback-2026-12-06.md`). Superseded by the second version
(`../camera-tiers-v2/review.md`); kept. Everything below is the review as presented. · built 2026-12-06 · brief: ART_STYLE C37 (ten cameras, each more
valuable, sophisticated and geometrically complex than the last, in the framework of the final PC
assets, following the six supplied references; a stand for each camera; all ten in a grid).
Approach: dark hard-surface, finished part by part, as the benchmark `gaming-pc-hs-v3`
(`../../BENCHMARK.md`, C33) and the approved PC tiers (`../pc-tiers-v2/review.md`, C36).
Captures (solid-shaded viewport, textures shown; no renders, by instruction):
`grid-cameras-on-stands-viewport.png` (tiers 1–5 above, 6–10 below, each on its stand, front
three-quarter), `grid-backs-viewport.png` (the same from behind), `cameras-close-viewport.png`
(the cameras alone), `stands-viewport.png` (the stands alone),
`scene-grid-true-scale-viewport.png` (the scene itself: two rows of five, at true relative size).
The first four are ten captures taken from one direction and laid side by side, each framed to
its own subject, so they do not show relative size; the last does.
Source: `pipeline/blender/builds/camera_tiers.py` · atlas script
`pipeline/blender/builds/camera_tiers_atlas.py` → `assets/textures/camera-tiers/camera-tiers-atlas.png`
· scene `assets/blender/camera-tiers.blend` (the grid) · each asset separately:
`assets/roblox-ready/camera-tier-NN/`, `assets/roblox-ready/camera-stand-NN/` (`.glb`, `.fbx`,
manifest) and `assets/blender/camera-tier-NN.blend`, `camera-stand-NN.blend`.
References: `../../user/camera-tiers/` (six images, in the order supplied).

Nothing approved was changed: `gaming_pc_hs_v3.py` and `pc_tiers_v2.py` are imported and read,
not edited; the PC tiers' atlas is copied, not repainted; `pc-tiers-v2.blend` was saved under a
new name before anything was removed from the scene.

## What was carried over from the PCs

- **Structure angular.** Bodies, grips, finders, magazines, matte boxes, handles and stand heads
  are sharp planar blocks with the benchmark's 0.035 folded chamfer on their upright corners.
- **Function round.** Lenses, dials, buttons, drums, rods, tripod tubes, wheels: lathes at the
  benchmark's side counts (24, 16, 12, 8).
- **Parts sit in the form.** Every plate (lens panels, flashes, screens, badges, control panels,
  accessory plates, leatherette) is seated in a pocket with a seam; slots, louvres and mounting
  holes are sunk into one-piece plates with dark floors; trim lines lie in grooves. The plate
  and slot code is the benchmark's (`bench.plate`, `bench.sunk`) and the tiers'
  (`tiers.sunk_into`, `tiers.louvres`).
- **Colour as value steps**, each part a narrow stretch of one swatch mapped by height over the
  whole asset. The atlas is the PC tiers' with two cells repainted for this family: a yellow
  (the disposable's sleeve) and a lens-glass blue.
- **Scale**: authored at 1.5 and built at two-thirds, as the PCs.

## The ten cameras

| Tier | Slug · prefix | Concept (silhouette idea in italics) | Lens | Size X × Y × Z, studs | Objects | Triangles |
|---|---|---|---|---|---|---|
| 1 | `camera-tier-01` · `CAM01` | Disposable film camera (reference 1): *a black shell in a yellow card sleeve*; flash, viewfinder, wind wheel, red band, printed label on the back | fixed, two steps | 0.62 × 1.27 × 0.76 | 11 | 1,332 |
| 2 | `camera-tier-02` · `CAM02` | Compact digital (reference 2): *a slim silver slab*; flash, shutter on a collar, rear screen and keys | telescoping, three stages on a trim ring | 0.65 × 1.25 × 0.75 | 10 | 1,856 |
| 3 | `camera-tier-03` · `CAM03` | Instant camera (reference 3): *a white hood over a black film base, its back falling away*; round flash, red button, print slot, a stripe of the spectrum | large fixed, one grip ring | 1.30 × 1.27 × 1.11 | 8 | 1,572 |
| 4 | `camera-tier-04` · `CAM04` | Entry reflex (reference 4): *body, hand grip and prism housing*; hot shoe, dial, eyepiece, rear screen, strap lugs | kit zoom: grip ring, bright ring | 1.37 × 1.51 × 1.29 | 10 | 2,250 |
| 5 | `camera-tier-05` · `CAM05` | Professional reflex outfit: *tall, on a battery grip, a flash gun over the lens*; top screen, red dot | fast zoom: two grip rings, gold ring, hood | 1.85 × 1.51 × 2.65 | 14 | 3,648 |
| 6 | `camera-tier-06` · `CAM06` | Sports rig: *a pro body hung on a long white telephoto that stands on its own foot* | telephoto: collar, lock knob, focus ring, gold ring, flared white barrel, deep hood | 2.79 × 1.51 × 1.51 | 12 | 3,606 |
| 7 | `camera-tier-07` · `CAM07` | Medium-format studio camera: *a bright metal cube with a digital back, a prism finder and a side grip, under a square shade*; black leatherette, wind crank | leaf-shutter lens: three bright rings, grip ring, square shade | 2.33 × 1.54 × 1.46 | 12 | 2,764 |
| 8 | `camera-tier-08` · `CAM08` | Compact cinema camera (reference 5): *a long body on a shoulder block, top handle, viewfinder on an arm, battery on the back*; control panel, louvre panel, two rods | cine prime: gear ring, grip ring, bright rings, flared front | 2.89 × 1.29 × 1.53 | 17 | 3,538 |
| 9 | `camera-tier-09` · `CAM09` | Production cinema camera, rigged (reference 6): *a matte box with a flag, and equipment bolted to every side*; long handle, follow focus, accessory plate, wireless link and aerial, dovetail and bridge plate | cine lens: two gear rings, inside the matte box | 3.28 × 1.56 × 2.05 | 20 | 5,150 |
| 10 | `camera-tier-10` · `CAM10` | The flagship, a studio film camera: *a twin-drum magazine on top, gold on every trim*; two batteries, monitor on an arm, two aerials, wide matte box with top and side flags | long zoom: three gear rings, two gold rings, two lens motors, lens supports | 4.11 × 2.44 × 2.32 | 22 | 6,822 |

Sizes are Blender's (Z up; lens towards +X). Total 32,538 triangles for the ten cameras.

## The ten stands

| Tier | Slug · prefix | What it is | Plate height, studs | Objects | Triangles |
|---|---|---|---|---|---|
| 1 | `camera-stand-01` · `STD01` | Display post: weighted disc, column, plate | 1.53 | 3 | 278 |
| 2 | `camera-stand-02` · `STD02` | Light tripod, small ball head | 1.67 | 7 | 860 |
| 3 | `camera-stand-03` · `STD03` | Tripod with a centre column and ball head | 1.80 | 8 | 1,018 |
| 4 | `camera-stand-04` · `STD04` | Photo tripod (bright legs), pan-tilt head with its handle | 2.33 | 9 | 914 |
| 5 | `camera-stand-05` · `STD05` | Three-section tripod, large ball head | 2.53 | 8 | 1,234 |
| 6 | `camera-stand-06` · `STD06` | Tripod with a gimbal head (upright and cradle) for the long lens | 2.60 | 7 | 1,194 |
| 7 | `camera-stand-07` · `STD07` | Studio column stand: cross base on castors, square column with a rail, carriage with a hand wheel, arm | 2.80 | 8 | 760 |
| 8 | `camera-stand-08` · `STD08` | Video tripod: twin-tube legs, mid spreader, fluid head with a pan bar | 3.00 | 10 | 1,428 |
| 9 | `camera-stand-09` · `STD09` | Heavy cinema tripod on a floor spreader, large fluid head with two pan bars | 3.20 | 10 | 1,492 |
| 10 | `camera-stand-10` · `STD10` | Dolly on three gold-hubbed castors, cinema tripod, geared head with two gold hand wheels | 3.33 | 13 | 2,500 |

Total 11,678 triangles for the ten stands. A camera placed at its stand's origin, raised by the
plate height, sits on the plate (tier 6 by its lens foot, 9 and 10 by their dovetails).

## Checks

- `kit.coplanar`: nothing on any of the twenty. Found and cleared on the way: hidden caps inside
  the lens helper lying 0.01 apart (every camera); the hood collar on 5 and 6 was a solid disc
  across the front of the lens; brackets that shared faces (follow focus, lens motors, monitor
  arm, gimbal head); the shade and matte-box back plates crossed the lens (now cut with a hole).
- `kit.audit(approach="hard-surface")`: cameras 1–9 inside every range (raw corners 0.50–0.61;
  chamfer over piece 0.035–0.076). **Outside:** camera 10's chamfer over piece is 0.087 (range
  to 0.08): it has the most small turned parts. **All ten stands** are outside on raw corners
  (0.17–0.26 against 0.35–0.75; the column stand 0.58 is inside) and eight on chamfer over piece
  (0.087–0.142): a tripod is almost all tubes with turned ends, and the figure was made for
  boxes. I did not add hidden corners to move the numbers (the kit warns against it).
- `kit.values`: read on all twenty. Changed because of it: tier 9's control panel had the same
  value as its body (panel darkened, body lifted). Pairs still close and left: black body
  against black lens barrel and rubber grip on 4, 5, 6, 8 and 10 (a bright mount ring or gold
  ring separates them); tripod crown, head and plate on the black stands.
- Export (`jamnova prep --source-units studs --keep-parts --keep-normals --no-preview`, then
  `scripts/check_glb.py`), each of the twenty checked as exported: triangle counts unchanged;
  0 mismatched plane buckets; vertex-normal drift at most 0.02 degrees. Tier 7 first showed a
  134.9-degree drift on three corners: a zero-area sliver where a plate's pocket ended exactly
  on the body's top chamfer; the pocket was shortened and the camera exported again (0.01).
- Looked at and changed before filing: the yellow was dull (atlas cell repainted twice, sleeve
  moved to the light end); the compact was blue-grey, not silver; the medium-format camera was
  the same slate as the cinema cameras (now bright metal and black); the tripod legs were
  spindly (radii raised by half or more, heads and spreaders with them); tier 8 and tier 9
  bodies were the same slate (9 is now neutral grey).

## Weaknesses that remain (most serious first)

1. **Tiers 4, 5 and 6 share one reflex body.** 5 adds a battery grip, a flash gun, a top screen
   and a better lens; 6 swaps the lens for the telephoto. Their silhouettes differ; the body
   itself is the same block, grip and prism housing.
2. **Black on black.** From tier 4 up the bodies, grips, lens barrels, hoods and matte boxes are
   all near-black, as the real things are. Parts separate by seams and bright rings more than by
   value, and the dark viewport flatters none of it.
3. **The yellow reads mustard in the viewport**, not the reference's clean yellow. The swatch is
   brighter than it shows under the viewport's lighting; how it looks in Roblox is unchecked.
4. **The stands are thin beside the cameras.** They were thickened once and are still the
   slightest things in the family; legs are plain tubes with collars, and the audit puts all the
   tripods outside the hard-surface ranges (above).
5. **Tiers 9 and 10 are close in kind.** 10 is 9 with a magazine, a monitor, motors, side flags
   and gold; its prestige rests on gold trim and more equipment (as PC tier 9's did).
6. **Plain backs low down.** The instant camera's back is one eyepiece block on a blank slope;
   the disposable's has a label and a wheel.
7. **The lens glass is one flat blue dome on every camera**: no inner elements, no reflections;
   only its size and the throat round it change.
8. **Cameras are at prop scale**, not true scale to the PCs: the disposable is 1.27 studs wide,
   where a PC tower is about 2 studs tall.

## Resting on my interpretation (not confirmed)

- "Stand" read as a camera support, one separate asset per camera, growing with the tier
  (display post → tripods → gimbal head → studio column → video tripods → dolly).
- The six references mapped to tiers 1, 2, 3, 4, 8 and 9; tiers 5, 6, 7 and 10 are my inventions
  to fill "DSLRs, professional photography equipment and ultimately high-end cinema cameras".
- One invented mark (two slanted bars on a small plate) stands for all branding; the instant
  camera's rainbow is replaced by the project's spectrum stripe; no real name, logo or lettering.
- The camera atlas: the PC tiers' swatches plus a yellow and a lens blue.
- The grid: tiers 1–5 in the front row, 6–10 behind, every lens the same way.
- Names (`camera-tier-NN`, `camera-stand-NN`, prefixes `CAMNN`, `STDNN`) and part groups.

## Not checked

- Nothing imported into Roblox Studio, by standing instruction (C18): how the twenty GLBs import,
  each embedding its own copy of the atlas; how thin tubes and aerials survive import; colour
  under engine lighting.
- No renders, silhouette tiles or distance tiles (C11).
- The undersides were not captured.
- `pipeline/roblox/style_parts.luau` does not know the `CAMNN_…` and `STDNN_…` prefixes.
- No part is transparent or glowing in Blender: glass, screens and lights are painted swatches.
