# Camera tiers and their stands, third version (colour, materials and surfaces, to C39) — review

Status: **approved 2026-12-06** — "I approve all 10 cameras. Lets proceed." (ART_STYLE C40). The ten
stands were shown with them and not named. Everything below is the review as it was presented,
before the verdict; the weaknesses listed were not asked to be fixed. · built 2026-12-06 · brief: ART_STYLE C37 (the ten cameras and a
stand each), C38 (refine, do not remake) and C39 (the second version: "improved geometrically,
but they still feel visually flat. Do not substantially redesign the models. Instead, improve
their colour design, material separation and surface readability"; darker bodies with restrained
accents; tier 3's colours fine; tier 1 toy-like; the green telephoto weak; the full text is
`../camera-tiers-v2/feedback-2026-12-06.md`).
Approach: dark hard-surface, finished part by part, as the benchmark `gaming-pc-hs-v3`
(`../../BENCHMARK.md`, C33) — unchanged. Nothing here is a rule yet (C38's hold).

**The models are the second version's**: the same blocks, lenses, grips, dials and stands at the
same sizes and positions. What was added is listed under "Surfaces" below; nothing was removed
or reshaped.

Captures (solid-shaded viewport, textures shown; no renders, by instruction):

- Close: `close-second-vs-third-tiers-01-05-viewport.png`,
  `close-second-vs-third-tiers-06-10-viewport.png` (second version above, third below, same
  view), `cameras-close-viewport.png`, `backs-close-viewport.png` (the screens),
  `on-stands-viewport.png`, `stands-viewport.png`.
- Gameplay distance: `gameplay-distance-second-vs-third-viewport.png` (200 px a tile),
  `scene-true-scale-second-vs-third-viewport.png` (the whole set at true relative scale). Scaled
  viewport captures — **a stand-in for gameplay distance, not Roblox**.

Source: `pipeline/blender/builds/camera_tiers_v3.py` (imports the first and second builds'
helpers; changes neither) · atlas `pipeline/blender/builds/camera_tiers_v3_atlas.py` →
`assets/textures/camera-tiers-v3/camera-tiers-v3-atlas.png` (the second atlas with two cells
repainted: graphite, and a lens-coating teal) · scene `assets/blender/camera-tiers-v3.blend` ·
each asset: `assets/roblox-ready/<slug>/` and `assets/blender/<slug>.blend`, slugs
`camera-tier-NN-v3`, `camera-stand-NN-v3` (prefixes `CAMNNv3_`, `STDNNv3_`).

Nothing approved or earlier was changed: the benchmark, the PC tiers, the kit, and the first and
second camera builds with their atlases, exports and scenes are as they were.

## Colour: base, secondary, accent

| Tier | Base (body) | Secondary | Accent | Was (second version) |
|---|---|---|---|---|
| 1 | charcoal shell | cream card sleeve | red: shutter button, stripe | teal, yellow, red, cream |
| 2 | dark navy | silver deck and lens barrel | pale blue: one lens ring, the lamp | powder blue, silver, amber |
| 3 | cream | brick red base | the spectrum stripe, red button | unchanged (judged fine) |
| 4 | graphite | black rubber grip, dark lens | pale blue: one lens ring, the lamp | brick red, black, silver, red |
| 5 | black | silver deck and prism | tan leather grip | black, silver, tan, brass |
| 6 | charcoal | white telephoto barrel | red: one lens ring, the sight | olive, white, amber |
| 7 | gunmetal | black leather and grip | gold: lens ring and bezel, crank, screws, button, mark | bright metal, burgundy, wood, brass |
| 8 | slate blue | black rig | amber: lens ring, dial caps, microphone band | the same, slightly darker body |
| 9 | graphite | black rig | red anodising: mount ring, lens ring, clamps, bolts | ivory, black, red |
| 10 | navy | black rig | gold, with the spectrum as its light | unchanged |

Stands follow: red bands on a charcoal post (1), pale blue locks (2, 4), brick (3, kept), tan
sleeves (5), graphite foam with red locks and pivot (6), gunmetal column with a black carriage
and gold hand wheel (7), amber (8), red (9), navy and gold (10).

## Materials, told apart by value

- **Body**: one coated colour, a narrow value range.
- **Grips and zoom rings**: the near-black rubber swatch, ribbed; always the darkest thing on
  the camera.
- **Lens barrels**: satin graphite, a clear step lighter than the rubber (in the second version
  barrel and rubber were the same black).
- **Lens rings**: bright metal or the accent colour; every lens stage is now chamfered at both
  ends, so a dark seam shows either side of each ring and it reads as a separate part.
- **Buttons, dial caps, mounts, hot shoes, strap lugs**: bright aluminium; dial edges dark steel.
- **Lens glass**: set deeper and in more levels — rim, a dark baffle, a bezel, the glass dome, a
  teal coating ring, the dark centre element (the small lenses of tiers 1–3 keep three levels).
- **Screens**: the glass lies deeper in its bezel and shows something: framing guides, a record
  dot and a battery block (2, 10); three lines of settings, a block and a battery (4, 5, 6); a
  histogram and a dot (7). Marks stand off the glass as geometry, in dimmed white, green, red
  and pale blue.

## Surfaces (the only geometry added)

A card door on the side of each reflex grip (4, 5, 6); finger grooves on the back of tier 1's
grip end and a film-door seam under its wind wheel; the seams between lens stages; the lens
baffle and coating ring; the screen marks.

## Figures

Cameras, triangles (second version in brackets): 2,312 (2,120) · 3,352 (2,992) · 2,978 (2,834) ·
4,824 (4,088) · 6,760 (6,072) · 6,084 (5,252) · 4,700 (4,076) · 5,862 (5,242) · 6,680 (6,060) ·
11,216 (10,284); total 54,768 (49,020). Stands unchanged: 13,252. Sizes as the second version.

## Checks

- `kit.coplanar`: nothing on any of the twenty, checked in the grid and again with each asset at
  the origin (the check's plane buckets depend on position, so both were run). Cleared on the
  way: the screen glass 0.013 from the back of its bezel plate, then the screen marks 0.008 from
  the back of the glass (the window was deepened so glass, marks and bezel each clear by 0.02+).
- `kit.audit(approach="hard-surface")`: no notes on any camera. Raw 90-degree corners 0.44–0.58
  (range 0.35–0.75); chamfer over piece 0.035–0.067 (range up to 0.08). The stands carry the
  tube notes, as before.
- `kit.values`: read on all twenty. Pairs reported close and left: dark parts that are not
  neighbours (battery and matte box), and rubber grip against rubber zoom ring (the same
  material on purpose).
- Export (`jamnova prep --source-units studs --keep-parts --keep-normals --no-preview`, then
  `scripts/check_glb.py`) on all twenty: triangle counts unchanged through prep, 0 mismatched
  plane buckets, vertex-normal drift at most 0.02 degrees.

## Weaknesses that remain (most serious first)

1. **The set leans dark and grey again.** Tiers 4, 6, 7 and 9 are graphite, charcoal or gunmetal
   bodies; they are told apart by secondary and accent (and silhouette), not by body colour.
   This is what C39 asks for, but it walks back towards what C38 called "too many rely on black,
   grey and silver".
2. **Tier 4 is the plainest colour treatment.** Graphite and black with one thin pale-blue ring;
   the accent barely shows at distance.
3. **Tier 9's body colour is hard to see** behind its black rig; red carries it.
4. **Tier 7's grip lost its contrast.** The finger slots are black on black now that the wood is
   gone.
5. **Red is the accent on three cameras** (1, 6, 9) and pale blue on two (2, 4); gold on two
   (7, 10). Ten cameras share five accent families.
6. **The screen marks are geometry**: part of the 200–900 triangles each camera gained, and at 0.06 thick they
   are chunky on tier 2's small screen.
7. **The glass is still one violet dome**; the teal ring and deeper setting add depth, but the
   ten lenses share one treatment (gold bezels on 7 and 10 aside).
8. **Large flat faces were broken up only where it was cheap**: tier 3's rear slope, tier 2's
   front and the tops of most bodies are as they were.

## Resting on my interpretation (not confirmed)

- That "do not substantially redesign" means the second version's geometry is kept exactly, and
  this is a third version beside it.
- The base, secondary and accent chosen for each tier (table above), in particular: tier 4 and
  tier 9 losing their red and ivory bodies for graphite; tier 7 losing burgundy and wood; tier 5
  keeping tan leather as its accent and losing brass.
- That tier 3 should not change at all beyond the shared lens and glass treatment.
- Screen graphics as raised geometry rather than a texture, and how bright they should be.
- Carried over, still unconfirmed: the mapping of the references to tiers, the invented tiers,
  one invented mark, prop scale.

## Not checked

- Nothing imported into Roblox Studio, by standing instruction (C18): import, the dark palette
  under Studio lighting (near-black parts may merge there), the screen marks and lights as Neon.
- No renders, silhouette tiles or distance tiles (C11).
- The six reference images were not looked at again for this round.
- `pipeline/roblox/style_parts.luau` does not know the `CAMNNv3_…` / `STDNNv3_…` prefixes.
- The undersides were not captured.
