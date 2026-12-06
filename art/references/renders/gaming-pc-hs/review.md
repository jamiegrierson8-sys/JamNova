# Gaming PC, hard-surface test (`gaming-pc-hs`) — review

Status: **judged 2026-12-06** — "a step in the right direction… considerably more appropriate for
Roblox than the previous bubbly version, but… we've overcorrected somewhat and sacrificed too much
visual quality" (ART_STYLE C31). Kept as built; revised as `gaming-pc-hs-v2`
(`../gaming-pc-hs-v2/review.md`). · built 2026-12-06 · brief: ART_STYLE C29, C30
Brief: "You have my approval to proceed with the new gaming PC as a test." "Be careful not to
overcorrect… Retain your ability to produce sophisticated, detailed assets whilst being much more
selective about where that complexity is applied." "Keep V5 untouched so we can directly compare
the two approaches."
Approach: **dark hard-surface** (`roblox-styles.md` section 5). My choice (A15), tested here.
Captures (solid-shaded viewport; no renders, by instruction): `v1-beside-v5-viewport.png` (V5 left,
test right), `v1-beside-v5-wireframe-viewport.png`, `v1-beside-v5-distance-viewport.png`,
`v1-six-views-viewport.png` (three-quarter, window side, front, back, far side, gameplay).
Source: `pipeline/blender/builds/gaming_pc_hs.py` (the kit and `desk_set_common.py`, both
unchanged) · scene `assets/blender/gaming-pc-hs.blend` (the test at the origin, a copy of V5 beside
it) · exports `assets/roblox-ready/gaming-pc-hs/` (`.glb`, `.fbx`, manifest).

PC V5 was not modified: `gaming_pc.py`, `desk_set_common.py`, `desk_set.py`, the kit, the desk
set's atlas and `assets/roblox-ready/gaming-pc/` are unchanged (git and file dates checked).

## What it is

The same subject and the same feature list as V5, so the comparison is about the approach and
not the design: a two-thirds-scale showcase tower with a glass side and front, a screen on a
45-degree corner, three roof fans, three front fans, a rear fan, a two-fan graphics card, pump
and tubes, four lit memory sticks, carry rails and an underglow.

| | V5 (moulded toy) | Test (dark hard-surface) |
|---|---|---|
| Size X × Y × Z, studs | 2.07 × 1.40 × 2.08 | 2.00 × 1.33 × 2.11 |
| Triangles | 14,866 | 5,026 |
| Objects | 24 | 18 |
| Pieces (primary / secondary / tertiary) | 97 (26 / 38 / 33) | 141 (15 / 35 / 91) |
| Raw 90-degree corners (`measure`) | 0.28 | 0.84 |
| Smooth-shaded share (`measure`) | 0.73 | 0.35 |
| Triangles per stud of size | 794 | 314 |
| Colour | gradient atlas, full spectrum lights | flat part colours, two light hues; only the screen textured |

## Where the complexity went (C30)

Three things carry a gaming PC: the fans, the lit interior, and the vent and port fields.

- **Fans, about three-fifths of the triangles (roughly 3,000).** Nine rotors sharing one mesh
  (130 triangles: an 8-sided hub and seven separate flat blades), seven square frames with a
  16-sided opening and a 16-sided light ring. The square frame is the hard-surface move; the
  round opening is where the sides were spent.
- **Interior.** Board, shroud following the angled wall, a graphics card with a diagonal cut and
  two fan wells, pump with a lit disc, two coolant tubes, four memory sticks with light bars,
  five fins. Each a plain solid with a gap and a value step from its neighbour.
- **Vent and port fields.** 29 real through-holes cut in one pass with dark backings behind:
  six ports, four card slots, eight supply-grille squares, a round exhaust, seven slanted
  louvres on the far side.
- **Everything else is plain.** The shell is one sharp ring with raw corners. The only bevel on
  the case is one flat chamfer round the roof, whose job is the outline of the main mass. The
  45-degree screen corner is the one bold planar cut. Glass and screen are inset planes.

Side counts (C30, A17): 16 for the fan openings and light rings and the rear exhaust; 12 for the
power button, the pump cap and the card's fan wells; 8 for the fan hubs, the coolant tubes and
their fittings; 6 for the thumbscrews.

## Technical checks

- `kit.coplanar`: nothing within 0.012 stud.
- Prep: 5,026 → 5,026 triangles. `check_glb.py`: 1,592 plane buckets, 0 mismatched; largest
  vertex-normal drift 0.02 degrees.
- Objects split by intended Roblox colour and material: `PCH_Case`, `PCH_Case_Dark`,
  `PCH_Internals`, `PCH_Components`, `PCH_Metal`, `PCH_Glass`, `PCH_Glow_Primary`,
  `PCH_Glow_Secondary`, `PCH_Screen`, `PCH_Fan_Rotor_01…09` (one shared mesh).
- The kit's audit warns on raw corners (0.87) and tertiary share (0.65). Both warnings are
  written against the KayKit figures; a high raw-corner share is the point of this approach, and
  the tertiary pieces are the 63 fan blades.

## Rubric (my own judgement; the user has not judged it)

| | |
|---|---|
| Approach | One approach held throughout; no moulded-toy parts carried over except the subject itself |
| Silhouette | A sharp box with one cut corner, two flat rails and skids. Clear, but V5's outline with the rounding removed, not a new idea |
| Gameplay view | Three lit roof fans in a recessed tray, rails and button read from above |
| Value | Case, cavity and lights separate; the case had to be lifted twice to stop merging with the cavity |
| Detail | Concentrated in fans, interior and vent fields; large faces left empty |
| Finish | No coplanar faces, holes are real, tubes leave fittings on axis |

## Weaknesses that remain

1. **The upper interior is hidden from the gameplay camera.** Pump, tubes, memory and fins sit
   under the roof, so from above the window shows only the card and the shroud. The roof fans
   carry that view alone.
2. **It is V5 with the rounding removed, not a redesign.** Same footprint, corner, rails and
   layout. Chosen so the comparison is clean, but it means the test says little about how bold
   a hard-surface silhouette I would design from nothing.
3. **Beside V5 at distance it is darker and less colourful.** Two flat light hues against V5's
   spectrum and gradients. That is the approach, but it may read as less "premium gaming".
4. **The far side is one louvre field on a large empty plane.** Calm by intent; possibly bare.
5. **Piece count is high (141) because every blade is a separate solid.** Cheap in triangles,
   but 91 tertiary pieces is far above the references' habit of a few chunky pieces.
6. **The light-metal rails and skids are the brightest neutral** and pull the eye a little from
   the lights; the 8-sided coolant tubes show their facets up close.
7. **The back's port holes are plain squares** with nothing in them; it is composed (three
   centred zones, as V5) but the least designed face.

## Decisions that rest on my assumptions

- The approach itself: dark hard-surface for electronics (A15, open question 15).
- **Flat part colours on an asset whose default is grey** (C15, open question 16). Given because
  one flat value per face is part of the approach and V5, its comparison, is coloured.
- The palette (case `#414858`, cavity `#0C0E12`, cyan `#19E6FF`, magenta `#FF2EC4`) and two
  light hues, cyan on the perimeter and magenta in the core, in place of a spectrum.
- Only the screen is textured, reusing the desk set's screen art from its atlas.
- Carry rails kept from V5 in a squared form; glass inset, not proud; thumbscrews on the glass.
- The side counts above; V5's size and scale; the slug and the `PCH_` prefix.
- "Do not overcorrect" read as: about a third of V5's triangles, kept in the three features.
  Whether that is still too plain, or not plain enough, is the user's to say.

## Not checked

- Nothing has been imported into Roblox Studio (C18): how flat GLB colours arrive as part
  colours, Neon on the glow parts, the glass, pivots of the nine rotors.
- No renders; judged from solid-shaded viewport captures only, not at play distance in engine.
- `pipeline/roblox/style_parts.luau` does not know the `PCH_` prefix.
