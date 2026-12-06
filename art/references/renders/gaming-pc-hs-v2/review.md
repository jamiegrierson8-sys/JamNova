# Gaming PC, hard-surface revision (`gaming-pc-hs-v2`) — review, and the three versions compared

Status: **approved 2026-12-06** — "easily the strongest version so far… I want to retain this as
our new artistic benchmark, with a few minor refinements" (ART_STYLE C32). Kept as built; the
refinements are `gaming-pc-hs-v3` (`../gaming-pc-hs-v3/review.md`). · built 2026-12-06 · brief: ART_STYLE C31
Brief: the test was "a step in the right direction" but "overcorrected… sacrificed too much visual
quality"; "produce a significantly more polished iteration of this asset, using the new version as
your starting point"; "Cylinders, rounded components, bevels, smooth shading and gradients are all
perfectly acceptable artistic tools. The previous issue was their indiscriminate application, not
their existence"; "Learn from both versions and exercise artistic judgement about which techniques
are appropriate for each component"; then "compare all three versions".
Approach: **dark hard-surface**, finished component by component (`roblox-styles.md` sections 2 and 5).
Captures (solid-shaded viewport; no renders, by instruction): `v2-three-versions-viewport.png`
(front: V5, test, revision from left; back: revision, test, V5 from left),
`v2-three-versions-wireframe-viewport.png`, `v2-six-views-viewport.png`, `v2-closeups-viewport.png`.
Source: `pipeline/blender/builds/gaming_pc_hs_v2.py` (kit and `desk_set_common.py` unchanged) ·
scene `assets/blender/gaming-pc-hs.blend` (all three in a row) · exports
`assets/roblox-ready/gaming-pc-hs-v2/` (`.glb`, `.fbx`, manifest).

Nothing earlier was modified: `gaming_pc.py` (V5), `gaming_pc_hs.py` (the test), their exports, the
kit, `desk_set_common.py` and the desk set's atlas are unchanged (git and file dates checked).

## What changed from the test, against the user's list

| The user asked | In the revision |
|---|---|
| "PC fans should appear circular and have recognisable, well-defined blades" | 24-sided lit rings, smooth shaded; seven swept blades fused to a 16-sided hub with a bright cap; four struts and a motor boss behind; the square frame kept, with cut corners |
| "Pipes, cables, buttons and screws should use appropriate cylindrical geometry" | 12-sided smooth tubes and fittings, two 10-sided cables from the card, 16-sided button and pump, 12-sided thumbscrews, 6-sided screw heads |
| "Manufactured components can have subtle bevels and chamfers" | A narrow chamfer down each case corner, one wider one round the roof, a small chamfer on the front rim of every plate, trim, stick and bar; edges inside the case stay raw |
| "Window frames should feel properly integrated into the chassis" | A slim steel trim seated in each opening with 45-degree cut corners, glass behind it, a line of light behind that; the screen sits in a pocket with the same trim |
| "Large surfaces should have enough structural detail and value variation" | Far side: a panel seated in a pocket with a seam, a step lighter, with the louvres, a line of light and two thumbscrews. Back: every plate in its own pocket. Roof: a darker cap over a shadow gap. Base: a plate with a line of light above it |
| "Internal components should feel deliberately modelled" | Round pump head on a bracket with four screws; manifold, fittings and tubes into a radiator; two finned heatsinks; memory in a socket with chamfered spreaders; a card with wells, a bridge, a top bar and cables; a supply cover with slanted slots |
| "visual depth, material separation, detailing and perceived quality" | The desk set's gradient atlas: graphite roof and base, gunmetal shell, slate panel, steel trims and plates, aluminium rails and fittings, near-black cavities; lights in two stretches of the spectrum |

## The three versions

| | V5 (moulded toy) | Test (hard-surface, stripped) | Revision |
|---|---|---|---|
| Triangles | 14,866 | 5,026 | 14,890 |
| Objects | 24 | 18 | 29 |
| Pieces (primary / secondary / tertiary) | 97 (26 / 38 / 33) | 141 (15 / 35 / 91) | 150 (23 / 44 / 83) |
| Raw 90-degree corners (`measure`) | 0.28 | 0.84 | 0.48 |
| Smooth-shaded share | 0.73 | 0.35 | 0.56 |
| Size, studs | 2.07 × 1.40 × 2.08 | 2.00 × 1.33 × 2.11 | 2.05 × 1.41 × 2.11 |
| Round sides | 10 everywhere | 16 / 12 / 8, shown as facets | 24 / 16 / 12 / 6, smooth |
| Colour | gradient atlas, full spectrum | flat colours, two light hues | the same atlas, narrow stretches; two stretches of the spectrum |

Decision by decision:

| Decision | V5 | Test | Revision | What I take from it |
|---|---|---|---|---|
| Big forms | Bellied base and cap, rounded plan corners | One sharp box, one cut corner | The test's box | The big forms set the genre. V5's inflation is in its primary masses; no amount of detail work would have removed it |
| Edges | One wide chamfer on every edge of every part | None but the roof | Narrow on the case corners, small on plates, none inside | Edge width says how a part is made. One width everywhere makes one material; none makes paper |
| Round things | 10 sides, and rounding on things that are not round (windows, frames) | Square frames, visible polygons | Round only what turns, flows or is pressed, with enough sides to read round | Roundness follows function, and when used it should commit |
| Where parts meet | Fat frames standing 0.07 proud | Bare holes and inset planes | Pockets with seams, slim trims, shadow gaps | The joint is where finish is read |
| Large planes | Covered in plates and bars | Left empty | One structural move each, then quiet | Plain is not empty |
| Value and gradient | Full gradient and glint on everything, light slate frames | Flat, three values | A narrow stretch on big planes, the full gradient on small metal | Gradient strength runs against the size of the plane; a value step between parts does more |
| Light | Whole spectrum on every light, fat bars | Two flat hues | Cool perimeter, warm core, thin lines and rings | A scheme reads as design |
| Internals | Chunky turned parts | Boxes | Parts with their fixings | Recognition comes from construction, not from triangle count |
| Triangles | 14,866 spread evenly | 5,026 in three features | 14,890, about 60 % in the fans | The count was never the problem; where it went was |

**Worth keeping from V5:** the atlas and palette; fused rotors; slots sunk into one-piece plates;
a back composed in zones on a centre line; turned fittings; lights mapped without a seam.
**Worth keeping from the test:** planar primary forms; the cut-corner motif; sides chosen per
form; inset glass; calm on large planes; a light scheme by zone.

What went into the skill is in `roblox-styles.md` section 2, as questions to ask per component and
two named failures (inflated, stripped), not as rules: these observations come from one
manufactured object in one approach.

## Technical checks

- `kit.coplanar`: nothing within 0.012 stud.
- Prep: 14,890 → 14,890 triangles. `check_glb.py`: 5,067 plane buckets, 0 mismatched; largest
  vertex-normal drift 0.13 degrees.
- 29 objects by intended Roblox colour and material: `PCH2_Case_Shell`, `_Case_Frame` (roof and
  base), `_Case_Panels`, `_Case_Dark`, `_Trim`, `_Metal_Light`, `_Metal_Dark`, `_Rubber`,
  `_Fan_Frames`, `_Fan_Rotor_01…09` (one mesh), `_Glow_Fan_Rings`, `_Glow_Accents`, `_Glow_RAM`,
  `_Glow_Base`, `_Glow_Button`, `_Tubes`, `_Cables`, `_Motherboard`, `_Components_Dark`, `_Glass`,
  `_Screen`. One atlas material plus the glass.

## Weaknesses that remain

1. **The upper interior is still hidden from the gameplay camera.** Pump, tubes and memory sit
   under the roof; from above the window shows the card and the supply cover. Unchanged from the
   test, and inherent in the layout.
2. **The value range is narrow.** Roof, shell and panel are three steps of dark slate. It reads
   calm and sharp, but beside V5 at distance it is the darker, quieter object.
3. **The motherboard is a plain indigo slab** with two heatsinks; the back wall of the cavity
   has nothing else on it.
4. **About 60 % of the triangles are fans** (nine rotors of 456, seven frames and rings). Right
   for the brief, heavy if the PC is instanced many times.
5. **The window-side face has only its trim and thin borders.** Nothing structural happens
   between the window and the edges of the case.
6. **Thumbscrews and rails stand proud**, the one place parts sit on the form rather than in it.
7. **It keeps V5's layout and footprint**, as the test did: still not a test of a new silhouette.

## Decisions that rest on my assumptions

- **Colour and the gradient atlas.** C31 names gradients as an acceptable tool and asks for
  "material separation" and "value variation"; I took that as leave to use the desk set's atlas
  (liked: C25) on this asset. Grey is still the default elsewhere (C15, open question 16).
- How subtle "subtle bevels" is: 0.035 authored (about 1 % of the asset) on the case corners.
- Steel trims round the windows rather than a frame in the case's own colour; their width.
- The light scheme (cyan to violet outside, violet to magenta inside) and the indigo board.
- Side counts (24 / 16 / 12 / 10 / 6); seven blades; the cross-and-ring exhaust guard.
- Keeping the carry rails, the footprint and the scale; the slug and the `PCH2_` prefix.
- That roughly V5's triangle count is acceptable here ("do not… assume that minimising triangle
  counts is always desirable").

## Not checked

- Nothing has been imported into Roblox Studio (C18): the atlas on import, Neon on the glow
  parts, the glass, the rotors' pivots.
- No renders; judged from solid-shaded viewport captures only, not at play distance in engine.
- `pipeline/roblox/style_parts.luau` does not know the `PCH2_` prefix.
