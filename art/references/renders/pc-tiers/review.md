# PC tiers (nine progression towers) — review

Status: **superseded; rebuilt as `pc-tier-NN-v2`, approved by C36** · judged 2026-12-06 (ART_STYLE C29, confirmed by C34): technically sound, "slightly too bubbly, rounded and toy-like"; "they need to be updated to the new style" · built 2026-12-06 · brief: ART_STYLE C28. Everything below describes the first build as it was presented, before the verdict.
Brief: "create nine additional PC models, each progressively more sophisticated, modern and
visually impressive than the last… a coherent progression system for a Roblox game." Low-end 1–3,
mid-range 4–6, high-end 7–9; PC V5 "as the primary benchmark"; "Make sure all of them are textured."
References: `art/references/user/pc-tiers/ref-01 … ref-09` (inspiration, not copied).
Captures (solid-shaded viewport, textures shown; no renders, by instruction):
`v1-row-distance-viewport.png`, `v1-low-end-01-03-viewport.png`, `v1-mid-range-04-06-viewport.png`,
`v1-high-end-07-09-viewport.png`, `v1-pc06-viewport.png` … `v1-pc09-viewport.png`.
Source: `pipeline/blender/builds/pc_tiers.py` (uses `desk_set_common.py`, the kit and V5's fan) ·
scene `assets/blender/pc-tiers.blend` (the nine in a row, a copy of V5 at the end for comparison) ·
each tower separately: `assets/roblox-ready/pc-tier-0N/` (`.glb`, `.fbx`, manifest) and
`assets/blender/pc-tier-0N.blend` · atlas `assets/textures/pc-tiers/pc-tiers-atlas.png`
(1024 px, one material for all nine).

PC V5 was not modified: `gaming_pc.py`, `desk_set_common.py`, the kit, `desk-set.blend`, the desk
set's atlas and `assets/roblox-ready/gaming-pc/` are unchanged (git and file dates checked).

| Tier | Slug · prefix | Concept | Size X × Y × Z, studs | Objects | Triangles |
|---|---|---|---|---|---|
| 1 | `pc-tier-01` · `PC01` | Beige nineties box: moulded bezel, two drive bays, floppy slot, round button, green LED, slot vents | 1.90 × 1.10 × 1.86 | 7 | 2,880 |
| 2 | `pc-tier-02` · `PC02` | Grey tower: bulging bezel, dark arched inlay with a big power button, stamped side plates, two stabiliser bars | 1.94 × 1.37 × 1.77 | 7 | 2,156 |
| 3 | `pc-tier-03` · `PC03` | White office tower: overhanging lid, dark plinth, port strip, slim drive, blocks of square vents | 1.91 × 1.15 × 1.97 | 6 | 2,840 |
| 4 | `pc-tier-04` · `PC04` | First black case: cut top-front corner with the controls on the slope, honeycomb mesh front, angular side panels, small blue bars | 1.96 × 1.24 × 2.05 | 9 | 3,158 |
| 5 | `pc-tier-05` · `PC05` | Black prow: pointed nose with red bars and a plain diamond mark, slanted cheek vents, red slash on the side, red belt | 2.11 × 1.35 × 2.12 | 10 | 3,342 |
| 6 | `pc-tier-06` · `PC06` | Stocky cube with two steel carry handles, round-holed side panels and the first lit fans: two big blue ones in a deep front frame | 1.96 × 1.52 × 1.93 | 12 | 8,878 |
| 7 | `pc-tier-07` · `PC07` | White glass tower on two skids: glass side and front, three ice-lit fans, board, tower cooler, lit memory, two-fan card | 1.87 × 1.23 × 2.06 | 21 | 9,326 |
| 8 | `pc-tier-08` · `PC08` | Black angular showcase: cut corners, light belt, lit window, two very large front fans, two roof fans, pump and tubes, four lit memory sticks, three-fan card, angular rails | 1.99 × 1.40 × 2.29 | 25 | 12,126 |
| 9 | `pc-tier-09` · `PC09` | Prestige showpiece: stepped pedestal, glass on two sides ringed with full-spectrum light, three roof fans, reservoir and hard tubes, two cards, four graphite pillars with gold collars and a gold crown rail | 2.05 × 1.60 × 2.63 | 25 | 17,170 |

Sizes are Blender's (Z up; front towards +X). Total 61,876 triangles. V5 for comparison:
2.07 × 1.40 × 2.08, 24 objects, 14,866 triangles. All nine are at V5's scale (two-thirds).

## How the progression is carried

- **Colour:** beige → grey → white; then black with blue, red, blue; then white glass, black with
  violet-magenta, black with gold and the whole spectrum.
- **Light:** tiers 1–3 a green power LED only; 4–5 small flat-colour bars and a belt; 6 the first
  lit fans; 7 one cool band of the spectrum; 8 a violet-to-magenta band, a belt and a lit window;
  9 the full spectrum (as V5) plus gold.
- **Form:** boxes with moulded fronts; then cut corners, a prow, handles; then windows with the
  parts on show, and on 9 a pedestal and a crown.
- **Geometry:** 2–3 thousand triangles for 1–5, about 9 thousand once fans appear, 17 thousand for
  the last. Objects per tower 6 → 25.

## Method (unchanged from V5 and Desk V2)

Kit forms, one wide chamfer per piece, 10-sided rounds, vents and ports cut as slots with painted
floors, V5's own fan (`gaming_pc.fan_parts()`), V5's back layout on tiers 4–9, the gradient-swatch
atlas with each piece mapped to one cell by height, spectrum lights mapped without a seam. Objects
are split by intended Roblox colour and material (`Case`, `Case_Panels`, `Glow_…`, `Glass`,
`Fan_Rotor` instances sharing one mesh, `Trim_Gold`).

The one addition: the tiers have **their own atlas** in the desk set's layout. The spectrum strip,
the screen and the case, metal and light cells are the desk set's, unchanged; the eight furniture
cells (wood, upholstery), which a tower never uses, hold beige, beige shadow, old grey, old grey
shadow, off-white, black, red and blue; and green and gold take the lamp and mouse-pad cells. The
desk set's atlas file is never rewritten.

## Checks

- `kit.coplanar`: nothing on any of the nine (hits found and cleared on the way: PC06's back
  panels and front frame, PC08's rails on the deck, PC09's pillars in the shell and gold collars).
- Export (`jamnova prep --source-units studs --keep-parts --keep-normals --no-preview`, then
  `scripts/check_glb.py`): triangle counts unchanged through prep on all nine; 0 mismatched plane
  buckets on all nine; vertex-normal drift at most 0.05 degrees.
- PC07 first failed the export check (9,344 → 9,343 triangles, drift 70 degrees): the side-window
  cut ran through the back wall's rounded inner corner and left a zero-area triangle. The opening
  now stops short of the corner; rebuilt, re-exported, passes (L-046).
- Audit warnings on every tower, explained rather than chased (L-030): raw corners 0.22–0.31
  (references up to 0.20): edges behind frames, inside cavities and on the backs of embedded
  panels; chamfer-to-piece 0.03–0.06: the figure divides by the middle dimension of large flat
  shells and panels; flat-edge share 0.22–0.38: the short chords of rounded outlines and the
  splits left by slot cuts. Tertiary share 0.48 on PC01 and 0.53 on PC09 (references up to 0.40):
  buttons, studs, drive lips; gold collars, finials and studs.

## Weaknesses that remain (most serious first)

1. **Tiers 4, 5 and 6 are close in value.** All three are black with gunmetal panels; at distance
   they differ by accent colour and by 6's handles and fans more than by mass. The step from 3 to 4
   is large, the steps 4 → 5 → 6 are smaller.
2. **PC09's prestige rests on trim.** Pillars, gold collars and a crown rail around a case whose
   body is a larger PC08; the four pillars make it read a little like a display cabinet. The
   reference's skull was not reproduced.
3. **PC07 reads silver-blue, not white.** It uses the desk set's white cell, whose shadow end is a
   cool blue; tier 3's office white is the whiter of the two.
4. **From behind, tiers 4–9 share V5's back layout.** They differ there by colour and size only.
5. **PC08's angular rails and PC06's handles are the same idea twice.**
6. **The low-end sides are plain** (one vent or stamped plate each), and PC02's dark inlay is the
   only dark thing in the low-end group.
7. **Heights vary** from 1.77 (PC02) to 2.63 studs (PC09, a quarter taller than V5); PC09 is also
   heavier than V5 (17,170 triangles against 14,866).

## Resting on my interpretation (not confirmed)

- The nine concepts themselves, which reference fed which tier, and the names (`pc-tier-01…09`,
  prefixes `PC01…PC09`).
- A separate atlas and its ten new swatches (beige and its shadow, old grey and its shadow,
  off-white, black, red, blue, green, gold); gold as the mark of the top tier.
- The light progression (LED → flat bars → lit fans → one band → two-colour band → full spectrum).
- "Consistent in scale" read as: all at V5's two-thirds scale with footprints within about 10 % of
  V5's, heights free to grow with the tier.
- Ref 9's skull and ref 5's emblem are someone's designs: a crowned showpiece and a plain diamond
  stand in (A13).
- Tier 6 already has lit fans (the brief places RGB fans in the high end; these are one flat blue).
- White tower with a dark interior (V5's cavity colours) so the lights have something to sit on.
- Glass as V5's: one smoked, see-through material (`JamNova_Glass`).

## Not checked

- Nothing imported into Roblox Studio, by standing instruction (C18): how the nine GLBs import,
  each embedding its own copy of the atlas; glass and Neon in engine; rotor pivots.
- No renders, silhouette tiles or distance tiles (C11): the distance read is a small viewport
  capture of the row.
- The reference models (rule 28) were opened but framed too small to learn from; the build leaned
  on V5 and the kit instead.
- `pipeline/roblox/style_parts.luau` does not know the `PC01_…` prefixes.
