# Desks, third version: the painted collection of ten

C72 asked for the ten-tier desk collection to be revisited with what the painted cameras and PCs
established: "I want you to substantially improve upon the existing collection, not merely
repaint it", each desk with its monitor(s), keyboard and mouse and no PC or chair, and "the later
tiers should be genuinely exceptional hero assets". Status: **approved by the user (C73: "I am
extremely happy with the entire desk collection. All ten are artistically approved.")**, after
being built, inspected and validated in Roblox Studio. The weaknesses listed below were judged
acceptable, with no further artistic revision (C73). The earlier approved desks
(`desk_tiers_v2.py`, `desk_setup_v4.py`) are untouched.

Built by `pipeline/blender/builds/desk_v3_tNN.py` (geometry and painting) and
`desk_v3_tNN_art.py` (swatches and pictures), on `desk_tiers_v3.py`, `desk_v3_parts.py` (the
monitor, keyboard, mouse and mat the desks share), `desk_v3_artlib.py` and `jamnova_paint.py`;
all ten are rebuilt, inspected and exported by `desk_v3_collect.py`. Tier 1 was made first and
taken as far as Studio; the other nine were then built side by side by separate agents on the
shared modules, each in its own two files, and reviewed together at one scale. Tier 9 was sent
back once: beside tiers 8 and 10 its thin plates on poles of light read slighter than tier 5.

## The ladder

| Tier | Desk | Meshes (triangles) | Studs (w x d x h) | Light |
|---|---|---|---|---|
| 1 | Starter: pine table, beige tube monitor, desk lamp | furniture 1,062, equipment 842 | 6.20 x 3.36 x 5.17 | a lamp, painted |
| 2 | Student: trestle and teal drawers, pinboard, shelf | 1,298, 1,773 | 7.20 x 3.12 x 5.75 | a clip lamp, painted |
| 3 | Modern gaming: black top on red Z legs, speakers | 1,563, 1,925, Neon 86 | 9.61 x 3.50 x 5.63 | red |
| 4 | Pro gaming: butcher block on a steel frame, two screens | 1,875, 2,655, Neon 18 | 9.52 x 4.06 x 6.72 | violet |
| 5 | Streamer: walnut under a lighting truss, LIVE sign, hex panels | 1,207, 4,120, Neon 243 + 168 | 10.93 x 4.10 x 8.07 | pink and teal |
| 6 | Creator studio: white and oak with sculpted cheeks, music keyboard, rack | 2,868, 5,645, Neon 24 | 11.52 x 5.22 x 6.97 | amber |
| 7 | Battlestation: armoured L desk, four screens, cabinet with fans | 2,916, 2,610, Neon 357 + 376 | 12.04 x 6.68 x 7.04 | cyan and pink |
| 8 | Luxury: walnut and burr executive desk, tooled leather, gilt screens | 3,307, 4,507 | 12.46 x 4.68 x 6.30 | a banker's lamp, painted |
| 9 | Cyber: three plates on armoured pylons over a reactor, holograms | 2,590, 2,193, Neon 2,703 + 292, glass 144 | 13.67 x 4.60 x 6.72 | cyan and white |
| 10 | Inferno: obsidian slab on basalt, volcanoes, lava falls and pools | 4,197, 1,234, Neon 1,003 + 820 | 15.54 x 6.29 x 8.39 | orange and yellow |

Every desk top is at 2.95 studs (tier 8's leather is let in 0.02 below it) and every mouse body
is the approved size (0.58 x 0.90 x 0.335; C44), measured in `desks-source.blend`; tier 9's
carries two small fins beyond it.

Each desk is two painted meshes with a 1024 texture each (painted at 2048): the furniture
(`DESKnnv3`) and the equipment (`DESKnnv3_Gear`), because one texture is too soft for a setup of
this size. Geometry is otherwise apart only where Roblox must treat it differently: what glows
(`_NeonGlowA`, `_NeonGlowB`) and tier 9's hologram panes (`_Gear_GlassPane`). Screens, key
legends, grain, panels, stitching and wear are pictures. No real maker's name or mark is drawn.
Painted edge highlights are kept faint, as C72 asked.

## In Roblox Studio

Published as new Model assets to the personal account and inserted in the private test place
(placeId 76060754118731), folder `Workspace.DeskTiersV3`, in a row at z = 46 with tier 1 on the
left as seen from the user's side (the user's side of each desk faces -Z). The place was saved
(not published) with them in it after the approval, as C73 asked: place version 17.

| Tier | Asset ID | | Tier | Asset ID |
|---|---|---|---|---|
| 1 | 114407400629212 | | 6 | 81157042242526 |
| 2 | 117177754078719 | | 7 | 132398574877873 |
| 3 | 101900250448879 | | 8 | 119289549071447 |
| 4 | 110490113324318 | | 9 | 114715256143236 |
| 5 | 128380115576645 | | 10 | 136768507820975 |

(75238427101796 is the tier 1 checkpoint upload, superseded; its instance was removed.)

Settings applied there, and written by the collect script to
`assets/generated/blender/desk-tiers-v3-studio.json`: every mesh SmoothPlastic and anchored;
`NeonGlow` meshes Material Neon, TextureID removed, and the tier's colour (`NEON` in its
script); tier 9's pane Transparency 0.3, CastShadow off.

Two things happened there that the files do not show. Tier 5 would not insert as a package
("Request Failed", three times) and was loaded with `game:GetObjects` instead; it is the same
asset. Tier 10's yellow lava cores first drew nearly black: their texture had been removed while
it was still loading and stayed bound. Setting the texture again, waiting and removing it put
it right. Each desk was then looked at from the user's side; captures of tiers 1, 5, 9 and 10
are beside this file.

## Checks

- `desk_v3_collect.py`, all ten in one run: 0 findings. No pair of surfaces in one plane, no
  back faces in view, nothing loose except what is meant to be (tier 10's six embers; with
  tier 9's panes taken away, the four pieces of light that hang on them).
- `jamnova prep --keep-parts --keep-normals` on each, then `check_glb.py` against the raw
  export: no mismatched planes; vertex normals drift at most 0.11 degrees.
- The toolkit's tests: 7 of 7 files pass.
- Texture: tiers 1 to 4 are at 60 to 108 texels a stud. The larger desks are lower, by their
  size: 38 to 57 typical on tiers 5 to 8, 32 and 35 on tier 9, and 23 on tier 10's rock with
  its equipment at 57. Tops, screens and keys are held at 60 to 100 on all of them by weights,
  and hidden undersides are given little on purpose. In Studio none of it reads as soft from
  where a player stands.

## Known weaknesses

Stated when the collection was presented; accepted as they are (C73).

- Tier 10's furniture texture is the thinnest of the set. Close to, the rock is soft painted
  gradient rather than crisp detail; a third texture for the largest desks would sharpen it.
- In Roblox the lava is two flat Neon colours; the richer painted lava of the Blender pictures
  does not come through, and the warmth it throws on the rock is painted, so it does not vary
  with the place's lighting.
- Tier 5's two key lights are painted lit, not glowing; under daylight they look switched off.
- Tiers 7 and 9 both use a dark body with cyan light. Tier 9 was moved to a colder cyan and
  white with almost no violet to part them, but they are the closest pair in the collection.
- Tier 3 is the plainest step: one screen and little on the top beside tier 2's clutter.
- Triangle budgets are mostly half used; several silhouettes (tier 8's decanter, tier 7's
  headset band) are simple turnings.
