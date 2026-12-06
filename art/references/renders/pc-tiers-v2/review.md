# PC tiers, second build (nine progression towers in the approved style) — review

Status: **approved 2026-12-06** — "I approve of all 10." (ART_STYLE C36: the nine towers, shown
in a row with the benchmark as the tenth.) Everything below is the review as it was presented,
before the verdict; the weaknesses listed were not asked to be fixed. · built 2026-12-06 · brief: ART_STYLE C28 (the nine tiers), C29 and
C34 (the first build judged "slightly too bubbly, rounded and toy-like"; "they need to be updated
to the new style"), and the request for this build: "remake the 9 PCs, considering extremely
closely the PC that I called perfect last night."
Approach: dark hard-surface, finished part by part, as the benchmark `gaming-pc-hs-v3`
(`../../BENCHMARK.md`, C33). The three office boxes are the same grammar in light colours.
Captures (solid-shaded viewport, textures shown; no renders, by instruction):
`v2-row-with-benchmark-viewport.png` (tiers 1–5 above, 6–9 below, the benchmark last),
`v2-low-end-01-03-viewport.png`, `v2-mid-range-04-06-viewport.png`,
`v2-high-end-07-09-viewport.png` (front three-quarter above, back three-quarter below),
`v2-interiors-07-08-viewport.png`, `v2-pc09-beside-benchmark-viewport.png` (benchmark left).
Source: `pipeline/blender/builds/pc_tiers_v2.py` · scene `assets/blender/pc-tiers-v2.blend` (the
nine in a row, a copy of the benchmark at the end for comparison) · each tower separately:
`assets/roblox-ready/pc-tier-0N-v2/` (`.glb`, `.fbx`, manifest) and
`assets/blender/pc-tier-0N-v2.blend` · atlas: the first build's,
`assets/textures/pc-tiers/pc-tiers-atlas.png`, read and not repainted.

Nothing approved or earlier was changed: `gaming_pc_hs_v3.py`, the benchmark's exports and scene,
the first nine tiers (`pc_tiers.py`, `pc-tier-01…09`, `pc-tiers.blend`), the kit,
`desk_set_common.py` and both atlases have last night's dates (checked), and git shows only the
new script, this folder, the asset registry and the records as changed.

## What was taken from the benchmark

One shared chassis (`Tower` in the script) builds all nine, so they cannot drift apart:

- **Structure angular.** Each tower is one sharp shell extruded from a plan outline; a 0.035
  folded chamfer down its corners; a darker lid over a shadow gap with one wider flat chamfer
  (tiers 3–9). No bulge, taper, loft or rounded plan corner anywhere (the first build's faults).
- **Function round.** Fans, buttons, screws, pump, tubes and fittings, at the benchmark's side
  counts. The fan is the benchmark's own (`gaming_pc_hs_v3.fan_parts()`), unchanged.
- **Parts sit in the form.** Every plate in a pocket with a seam; every vent sunk into a
  one-piece plate with dark floors; windows with the benchmark's slim trim; lights as thin lines
  lying in grooves.
- **Stance.** Pads and a dark rail (1), stabiliser bars (2), a plinth set back (3), the
  benchmark's skids on rubber pads (4, 5, 7, 8), corner blocks (6), a stepped plinth (9); a line
  of shadow or light under every body.
- **The back as hardware.** Tiers 1–3: supply at the top, IO shield, card slots with their
  screws. Tiers 4–9: the benchmark's back (exhaust between IO shield and vent, card bracket,
  supply), with a hex grille instead of a fan on 4–5 and two brackets on 9.
- **The interior** of 7–9 is the benchmark's, part for part (supply cover, board, card with fans
  in wells, memory with light bars, pump with two tubes to a radiator; an air cooler with its own
  fan on 7), riding up with the lid on the taller towers.
- **Colour as value steps**: each part a narrow stretch of one swatch, mapped by height over the
  whole tower.

## The nine

| Tier | Slug · prefix | Concept (silhouette idea in italics) | Size X × Y × Z, studs | Objects | Triangles |
|---|---|---|---|---|---|
| 1 | `pc-tier-01-v2` · `PC01v2` | Beige office box: *a bezel slab standing off the cover on a dark seam*; two drive bays, floppy drive, round button, green LED, slot vent | 1.85 × 1.05 × 1.83 | 11 | 1,830 |
| 2 | `pc-tier-02-v2` · `PC02v2` | Grey tower: *a bezel whose chin and brow are cut back as flat planes*, on two stabiliser bars; dark inlay with a big round button; a removable panel each side | 1.86 × 1.31 × 1.70 | 11 | 1,998 |
| 3 | `pc-tier-03-v2` · `PC03v2` | White office tower: *the first lid over a shadow gap, on a plinth set back*; front panel with port strip, slim drive and square vents | 1.79 × 1.16 × 1.97 | 11 | 2,406 |
| 4 | `pc-tier-04-v2` · `PC04v2` | First black gaming case: *a thick lid whose front edge is one wide slope*, carrying a blue line; honeycomb front panel, louvred sides, skids | 1.84 × 1.39 × 2.04 | 9 | 4,136 |
| 5 | `pc-tier-05-v2` · `PC05v2` | Black and red: *the plan drawn to a prow*; chevron louvres on the two cheeks, a red line down the nose, a red slash on the side, a red line at the foot | 1.93 × 1.45 × 2.11 | 10 | 3,850 |
| 6 | `pc-tier-06-v2` · `PC06v2` | Stocky cube: *two bolted carry rails*; the first lit fans, two large blue ones in an open trimmed bay; intake plate, slotted slate panels, corner-block feet, a lit exhaust fan | 1.79 × 1.65 × 1.98 | 15 | 8,488 |
| 7 | `pc-tier-07-v2` · `PC07v2` | White glass tower (the benchmark's proportions): glass side and front, three ice-lit fans, air cooler, lit memory, two-fan card; one cool band of light | 2.05 × 1.41 × 2.01 | 26 | 11,668 |
| 8 | `pc-tier-08-v2` · `PC08v2` | Black showcase: *both front corners cut away, on outrigger skids*; two very large front fans, two in the roof, pump and tubes, three-fan card; violet to magenta, a line down each cut corner | 2.05 × 1.55 × 2.11 | 28 | 13,362 |
| 9 | `pc-tier-09-v2` · `PC09v2` | The showpiece, the benchmark's own design grown: *a storey taller, on a stepped plinth with a gold band*; screen on the 45-degree corner, gold trims and rails, three large front fans, three in the roof, two cards, the whole spectrum | 2.19 × 1.52 × 2.63 | 33 | 17,598 |

Sizes are Blender's (Z up; front towards +X). Total 65,336 triangles (first build 61,876). The
benchmark for comparison: 2.05 × 1.41 × 2.11, 29 objects, 15,744 triangles. All nine are at the
benchmark's scale (two-thirds).

Progression, as the first build's (C28): colour beige → grey → white; black with blue, red, blue;
white glass, black with violet, gunmetal with gold. Light: a power LED (1–3); thin lines (4–5);
the first lit fans (6); one cool band (7); a warm band (8); the whole spectrum (9). Openings:
slots; mesh and louvres; an open fan bay; glass.

## Checks

- `kit.coplanar`: nothing on any of the nine. Found and cleared on the way: the dark seam slab
  behind the bezel within 0.01 of the cover's underside (1 and 2); the air cooler's core ending
  0.015 behind the face of its last fin (7).
- `kit.audit(approach="hard-surface")`: no notes on any tower. Raw 90-degree corners 0.46–0.55
  (benchmark 0.50; range 0.35–0.75); chamfer over piece 0.026–0.043 (benchmark 0.047; range up to
  0.08). Tertiary share 0.47–0.65 (benchmark 0.59).
- `kit.values`: read on every tower. Changed because of it and of the captures: the lids of the
  four black towers a clear step darker than their shells; tier 7's shell lifted to white; tier
  3's plinth darkened. Pairs still reported close and left: lid against cavity black (not
  neighbours in view); the interior pieces of 8 and 9 (the benchmark's own colours and pairs).
- Export (`jamnova prep --source-units studs --keep-parts --keep-normals --no-preview`, then
  `scripts/check_glb.py`), each tower checked as it was exported: triangle counts unchanged
  through prep on all nine; 0 mismatched plane buckets on all nine; vertex-normal drift at most
  0.12 degrees.
- Looked at and fixed before filing: tier 6's front was a narrow fan slot in an empty face, and
  its exhaust fan showed through between the front fans (now a taller bay against a dark
  bulkhead, with an intake plate below); on 7 and 8 the end of the supply cover showed as a loose
  block behind the front fans (the cover now stops short of the fan bay).

## Weaknesses that remain (most serious first)

1. **Tiers 4, 5 and 6 share one palette.** Black shell, slate panels, one accent colour. Their
   silhouettes now differ (sloped lid, prow, cube with rails), but from the far side 4 and 5 are
   the same louvred panel (5 adds a red line).
2. **The backs repeat.** 1–3 share one office back; 4–9 share the benchmark's. Only the exhaust
   (grille or fan), the number of brackets and the colour change.
3. **The low end is plain on its sides and top.** Tier 1's side is one vent plate and two
   screws, and no office tower has anything on its lid. Simple is the brief for these, but it is
   close to the "stripped" fault.
4. **Tier 9 is the benchmark with more of everything**, not a new idea: taller, a plinth, gold,
   a second card. Its prestige rests on gold trim and height. It is also a quarter taller than
   the rest (2.63 studs) and heavier than the benchmark (17,598 triangles against 15,744).
5. **Tier 7 is the benchmark's chassis without the cut corner**: of the nine it has the least
   silhouette idea of its own; white and glass carry it.
6. **The slate panels read blue** beside the neutral black shells (the atlas's frame swatch).
7. **Tier 8's interior and tier 9's are near-identical** below the lid (same card, pump, tubes
   and memory; 9 adds a second card).

## Resting on my interpretation (not confirmed)

- That the same nine concepts and progression carry over (ART_STYLE question 18); which
  silhouette idea each tower got; the names (`pc-tier-0N-v2`, prefixes `PC0Nv2`).
- All nine built and shown together, because the request was for the nine (question 18 had
  assumed one at a time).
- The first build's atlas reused as it is: its beige, greys, off-white, black, red, blue, green
  and gold swatches were made for the first build and never judged on their own.
- Office boxes in the benchmark's grammar: the benchmark is a dark gaming tower, and how far its
  lid, shadow gap and seated panels belong on a beige nineties box is my reading.
- Tier 6 has lit fans (the brief puts RGB fans in the high end; these are one flat blue).
- White tower with a dark interior and a light supply cover; glass as the benchmark's.
- The skull and emblem in the user's references 9 and 5 are someone's designs and are not
  reproduced (A13).

## Not checked

- Nothing imported into Roblox Studio, by standing instruction (C18): how the nine GLBs import,
  each embedding its own copy of the atlas; glass and Neon in engine; rotor pivots.
- No renders, silhouette tiles or distance tiles (C11): the distance read is the viewport capture
  of the row.
- The user's nine reference images (`art/references/user/pc-tiers/`) were not looked at again
  for this build; the concepts were carried from the first build's reading of them.
- `pipeline/roblox/style_parts.luau` does not know the `PC0Nv2_…` prefixes.
- The undersides were not captured.
