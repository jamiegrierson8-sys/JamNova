# desk set — review

Status: second pass ("Desk V2") is the **baseline** since 2026-12-05: "the strongest version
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

Sizes are Blender's (Z up). Total 37,548 triangles (33,674).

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
