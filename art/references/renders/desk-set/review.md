# desk set — review

Status: the chair's **third version is approved** (2026-12-05, "Approve chair v3", C27; section at
the end); the asset lineup awaits a verdict; everything else
is the second pass ("Desk V2"), the **baseline** since 2026-12-05: "the strongest version
artistically" (the user, ART_STYLE C23); to be refined one improvement at a time · briefs: C18, C19
First pass: "a strong result overall", but "too soft, rounded or over-smoothed" in places
(the user, C19). Kept as `desk_set_v1.py`, `desk-set-v1.blend`, `assets/roblox-ready/<slug>-v1/`
(the tower as `gaming-pc-v5/`); capture `v1-family-viewport.png`.
Captures: `v2-family-viewport.png`, `v2-chair-viewport.png`, `v2-keyboard-viewport.png`,
`v2-mouse-viewport.png` (solid-shaded viewport, textures shown; no renders by instruction)
Source: `pipeline/blender/builds/desk_set_common.py`, `desk_set.py`, `gaming_pc.py` ·
scene `assets/blender/desk-set.blend` · exports `assets/roblox-ready/<slug>/` ·
atlas `assets/textures/desk-set/desk-set-atlas.png` (1024 px, one material for all ten)

| Asset (slug) | Size X × Y × Z, studs | Objects | Triangles (first pass) |
|---|---|---|---|
| gaming-desk (hero) | 9.0 × 4.0 × 2.95 | 7 | 3,984 (3,984) |
| gaming-chair (hero) | 3.26 × 3.0 × 5.25 | 8 | 5,964 (4,700) |
| gaming-pc (hero, v5) | 2.07 × 1.4 × 2.08 | 24 | 14,866 (14,866) |
| monitor | 3.47 × 1.2 × 2.63 | 5 | 1,606 (1,606) |
| keyboard | 2.66 × 1.01 × 0.37 | 8 | 4,506 (2,582) |
| mouse | 0.68 × 1.08 × 0.42 | 6 | 1,362 (516) |
| headset (on a stand) | 1.33 × 1.28 × 2.08 | 5 | 1,742 (1,742) |
| wall-shelf | 5.0 × 1.32 × 2.6 | 5 | 1,260 (1,260) |
| desk-lamp | 1.0 × 1.54 × 2.27 | 4 | 828 (828) |
| speaker | 1.01 × 1.04 × 1.52 | 5 | 1,430 (1,590) |

Sizes are Blender's (Z up). Total 37,548 triangles (33,674). With the chair's third version
(7,396 triangles, 7 objects, 3.26 × 3.0 × 5.27) the total is 38,980.

## What changed in the second pass

- **Every asset:** a chamfer is now a flat facet with two hard borders whatever its angle, and
  profile bends over 15 degrees are creased. Before, only chamfers on square parts were crisp.
- **Keyboard:** rebuilt. A wedge case with cut corners, a slate top frame, 67 flat-topped,
  hard-edged keycaps in a staggered 65 % layout with sculpted rows, a knob, a cable port.
- **Mouse:** rebuilt, and turned the right way round. Dark chassis with a thumb ledge, a palm
  cover and two button plates overhanging it along a hard shoulder line, a nearly flat top,
  a lit seam, a wheel and mode button in the channel, two side buttons, a pinched waist.
- **Chair:** rebuilt towards the user's reference. Winged, waisted back; bolsters with wing
  blocks standing forward and accent inserts; four quilted centre panels with straps; harness
  slots; head and lumbar pillows; a seat with bolsters, panels and a chevron; loop armrests;
  inlaid base legs; an accent welt outlining seat and back. Firm, faceted upholstery.
- **Speaker:** straight walls and cut corners in place of the belly.

## Checks

`kit.coplanar`: nothing on any asset (three spots found and cleared on the way). Export:
triangle counts unchanged through prep on all ten; 0 mismatched plane buckets (mouse: 2
rounding pairs); normal drift at most 0.14 degrees except `PC_Case_Frames` 1.43 (unexplained,
as before).

## Weaknesses that remain (most serious first)

1. The chair's seat is boxier than its back, and the wings are stepped layers, not one swept
   surface; from the side the back reads as a stack.
2. The mouse's palm cover is still its least designed surface: a plain dome between two hard
   lines.
3. The desk, shelf, lamp, headset and monitor changed only through the edge rule; their
   silhouettes are as before.
4. The set is still dark overall with a light strip on nearly everything.
5. The tower is 40 % of the set's triangles; the keys are small at set scale (0.15 pitch).
6. The approved look of the tower shifted slightly: its tapered parts are crisper too.

## Resting on my interpretation

As the first pass (scale, palette, drawn screen, wall shelf, one speaker twice), plus: how
"crisper" became rules (facets, 15 degrees); the set's violet where the chair reference has
red; no footrest; slate centre panels on the chair for value separation; a 65 % key layout.

## Not checked

No renders, silhouette or distance tiles. Nothing imported into Roblox, by instruction.

## Gaming chair, third version — approved 2026-12-05 ("Approve chair v3", C27; brief C26)

Brief: "Make the edges smoother and cleaner where appropriate. Push the design much closer to the
reference image(s), while still fitting the established art style of the set." Reference:
`art/references/user/desk-setups/chair-rgb-grey-white.webp`. Captures `v3-chair-viewport.png`,
`v3-chair-closeup-viewport.png`, `v3-scene-viewport.png`. Desk V2's chair is kept:
`assets/roblox-ready/gaming-chair-v2/`, `assets/blender/desk-set-v2.blend`, git tag `baseline/desk-v2`.

What changed (the chair only): upholstery rims rolled in three steps instead of hard facets; one
flowing winged outline with the head built in; single deep bolsters with a light strip along their
inner edge that runs on into the seat; two white bands and two white stripes on the centre panel; a
head slot in a moulded surround; a bucket seat with a white outline; arched armrest pads on leaning
posts. Gone: violet welt, inserts, quilted panels, straps, pillows, loop armrests, leg inlays.
Unchanged: the base's shape, the spine and light bar on the back, size and position in the scene.
Objects: `Chair_Shell`, `_Fabric`, `_Trim` (white), `_Glow`, `_Rubber`, `_Metal`, `_Frame`
(`_Accent` and `_Panels` are gone).

Checks: `kit.coplanar` nothing; prep 7,396 → 7,396 triangles; 0 mismatched plane buckets (5 rounding
pairs); normal drift 0.05 degrees. Audit: flat-edge share 0.32 (references up to 0.21): the many
short chords of the rounded outlines on flat faces.

Weaknesses that remain (as reported when it was approved; the user did not ask for any to be fixed):

1. From the side the back is still a straight slab; the reference's back curves.
2. From behind (the gameplay camera) the chair is darker than Desk V2's, which had a violet welt
   round its outline; only the spine's light bar relieves it.
3. The armrest posts are plain leaning bars; the reference's are curved and sculpted.
4. Bolsters and centre panel are one charcoal, as in the reference: they separate by form only.
5. The base is plain and the casters are discs without forks; the head slot is a recess, not a hole.

Resting on my interpretation: no violet on the chair (the reference has none; the light strips carry
the set's spectrum); white from the atlas's existing white cell; a plain mark where the reference
has a logo; the Desk V2 base and spine kept; "where appropriate" read as upholstery smooth, hard
parts crisp. The approval supports these on this chair; the user has not stated any as a rule.

Qualities worth reproducing: rims rolled in three steps so upholstery shades as one curve while
hard parts keep the set's single crisp chamfer; one flowing outline reused by every layer; single
wedge bolsters; the reference's own layout (bands, stripes, light strips, head slot, bucket seat)
instead of added parts; the set's spectrum carried by the light strips.

## Asset lineup — awaiting a verdict (2026-12-05, C26)

`desk_set.lineup()`: all ten assets on the floor in one row, front towards the viewer, desk first,
1.5 studs apart, centred 14 studs in front of the desk scene, in the collection `JamNova_lineup`.
The row's objects share the scene's meshes: view only, never exported; the scene's 81 objects were
verified unmoved. Captures `v3-lineup-viewport.png`, `v3-lineup-right-viewport.png`,
`v3-scene-and-lineup-viewport.png`. Hide `JamNova_lineup` in the outliner to see the scene alone.

