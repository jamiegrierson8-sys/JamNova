# Desk setup, third version (desk, two monitors, keyboard, mouse) — review

Status: **judged 2026-12-06 (C42): very close, not approved — a polish pass asked for.** "This iteration is
already very close, and the overall style, proportions and direction are working well." Asked: painted
screens instead of geometry; the mouse rebuilt on the earlier mouse's shape at this size, its errors
fixed; small refinements only elsewhere. The verdict in full: `feedback-2026-12-06.md`. Followed by the
fourth version (`../desk-setup-v4/review.md`); kept. Everything below is the review as presented. · built 2026-12-06 · brief: ART_STYLE C41, in full in
`brief-2026-12-06.md` ("revisit our previous desk setup and recreate it using our newly
established JamNova artistic style… Desk, Monitor(s), Keyboard, Mouse. Do not include PCs or
chairs at this stage.").
Approach: dark hard-surface, finished part by part, as the benchmark `gaming-pc-hs-v3`
(`../../BENCHMARK.md`, C33) and the approved cameras (C40). Nothing here is a rule: by the brief's
last sentence the permanent framework is not changed until the user has reviewed this.

Captures (solid-shaded viewport, textures shown; no renders, by instruction):

- The set together, close: `setup-close-viewport.png` (four views).
- Each asset on its own, close: `desk-close-viewport.png`, `monitors-close-viewport.png`,
  `keyboard-mouse-close-viewport.png`; all five apart at true relative scale:
  `assets-separately-true-scale-viewport.png`.
- Old against new: `setup-old-vs-new-viewport.png` (the two setups, same view),
  `assets-old-vs-new-viewport.png` (desk, monitor, keyboard, mouse, each pair from one view).
- Gameplay distance: `gameplay-distance-old-vs-new-viewport.png` (each setup at 460 px a tile,
  about what a 9-stud desk takes on a 1080p screen from roughly 20 studs),
  `gameplay-distance-both-true-scale-viewport.png` (both in one frame). Viewport captures scaled
  down — **a stand-in for gameplay distance, not Roblox** (no Studio lighting or materials).

Source: `pipeline/blender/builds/desk_setup_v3.py` · atlas
`pipeline/blender/builds/desk_setup_v3_atlas.py` → `assets/textures/desk-setup-v3/desk-setup-v3-atlas.png`
(the cameras' third atlas with two unused cells repainted: violet, indigo) · scene
`assets/blender/desk-setup-v3.blend` (the new setup at the origin; copies of the four original
assets stand 13 studs to its left for comparison) · each asset separately:
`assets/roblox-ready/<slug>/` (`.glb`, `.fbx`, manifest) and `assets/blender/<slug>.blend`.

The originals are untouched: `desk_set.py`, `desk_set_common.py`, the slugs `gaming-desk`,
`monitor`, `keyboard`, `mouse`, their exports and `desk-set.blend`. Nothing approved was edited
(the benchmark, the PC tiers, the cameras, the kit).

## The five assets

| Slug | What it is | Size X × Y × Z, studs | Triangles (original) | Objects |
|---|---|---|---|---|
| `gaming-desk-v3` | Three-plank oak top between bolted end rails; graphite carcass with three seated drawer fronts and bar pulls; a light line under the lip; two trestle frames with a raked front, a window and a slotted plate; slotted back panel; round footrest; a riser shelf on raked brackets; mat; two grommets | 9.24 × 4.09 × 3.58 (top at 2.95, as the original) | 4,816 (3,984) | 14 |
| `monitor-v3` | Thick graphite shell, black bezel plate seated in it, glass deep in the window showing a dashboard (title bar, ring gauge, bars, a list, a dock); lit chin with the mark and a power button; stepped housing with vents and ports; hinge barrel, raked neck with a cable slot, cut-corner base with a slotted inlay | 3.53 × 1.25 × 3.00 | 2,504 (1,606) | 17 |
| `monitor-side-v3` | The same display upright, showing a message feed; round column with a clamp block and dial on a cut-square foot | 1.67 × 1.16 × 3.27 | 2,096 (new) | 16 |
| `keyboard-v3` | Wedge tub under a lighter metal top plate; 58 separate hard-edged caps in five sculpted rows standing in a dark well; cream alphas, slate modifiers, violet escape and enter; ribbed dial, the mark and a light line on the brow | 2.67 × 1.37 × 0.43 | 1,944 (4,506) | 10 |
| `mouse-v3` | Dark chassis with a thumb ledge; a palm shell and two button plates that overhang it along a hard shoulder line, lofted finely enough to shade smooth; lit seam between palm and buttons; ribbed wheel and a violet mode button in the channel; two thumb buttons | 0.80 × 1.19 × 0.44 | 1,988 (1,362) | 8 |

Total 13,348 triangles (the four originals: 11,458).

## What was kept, and what was changed, against the originals

- **Kept (identity).** Warm plank top on a dark frame; three drawer fronts in a row with pale
  chunky pulls; the light line under the lip; the mat; the footrest bar; the slotted back panel;
  cable grommets. The monitor's dashboard with a ring gauge and bars, its lit chin, its cut-corner
  base. The keyboard's pale alphas, darker modifiers, two accent keys and its knob. The mouse's
  lit seam, wheel in a channel and two thumb buttons. Sizes within a tenth of the originals,
  except where noted below.
- **Desk.** Four splayed legs became two trestle frames with a raked front edge and a window;
  the plank ends are held by bolted end rails; drawer fronts are plates seated in pockets with a
  seam (were stuck on); a riser shelf gives the silhouette a second level and the monitors a
  place; vents are sunk into one-piece plates.
- **Monitors.** One monitor became two (the brief says "Monitor(s)"). The bulged back became a
  stepped housing (shell 0.28 stud thick, 0.59 with the housing); the bezel is a separate black
  plate with the glass 0.07 stud behind its face; the screen content is built as two levels of
  flat marks on the glass instead of a painted texture, so it stays sharp at any distance.
- **Keyboard.** 67 small caps became 58 larger ones (unit 0.167 stud, was 0.15) with 0.033 stud
  between them at the base and 0.063 at the top, standing 0.07–0.09 stud above the plate; the
  case is two materials (tub and top plate) instead of one; the underglow belt became one light
  line on the brow, visible from above.
- **Mouse.** The faceted shell became a finer loft (10 points across, 10–17 sections along) that
  shades smooth, with hard lines only where parts meet; the underglow was dropped; palm and
  buttons are two values of graphite over a near-black chassis.
- **Colour.** One palette for the set: charcoal and graphite; warm oak; pale metal and cream;
  one violet accent (two keys, the mode button, marks on the screens); one light line per asset
  taken from the middle stretch of the spectrum. No painted highlights; every part is a narrow
  stretch of one gradient swatch, as the benchmark.

## Checks

- `kit.coplanar`: nothing on any of the five, checked three ways (each at the origin, apart in
  a row, and assembled). One report in the assembled position only, on the mouse (a button facet
  against the chassis under it): it is absent at the origin and in the row, so I read it as the
  known position-dependent false report on nearly flat tilted facets, not a real pair. Cleared on
  the way: the screens' panel backs 0.01 stud from the glass back (glass thickened); the mouse's
  chassis ends flush with the shells' ends and its glide plate flush with the chassis end.
- `kit.audit(approach="hard-surface")`: no notes on the monitor or the keyboard. Notes left as
  they are: desk raw corners 0.34 (range from 0.35) and chamfer over piece 0.083 (range to
  0.08); side monitor chamfer over piece 0.087; mouse 0.09 (a curved body, which the measure was
  not made for). The desk's figures come from the plank and frame chamfers, which I kept.
- `kit.values`: read on all five. Changed because of it: the keyboard's top plate lifted off
  the tub. Pairs still reported close and left: keyboard tub and top plate (0.03; the plate's
  average includes its dark well), desk mat and frame, monitor base and housing, mouse glide
  plate and chassis (none of these touch where it shows).
- Export (`jamnova prep --source-units studs --keep-parts --keep-normals --no-preview`, then
  `scripts/check_glb.py`) on all five: triangle counts unchanged through prep, 0 mismatched
  plane buckets, vertex-normal drift 0.01 degrees (0.23 on the mouse).

## Weaknesses that remain (most serious first)

1. **The mouse is dark on dark.** Palm, buttons and chassis separate by seams and a value step,
   but from the rear or at distance it reads as one dark shape with a lit line; its nose is still
   blunt, and the wheel's ribs are coarse.
2. **The screens are quieter than the original's.** The marks are flat and muted (violet, teal,
   white on indigo); at gameplay distance the original's painted screen is the punchier of the
   two. There is no glow.
3. **The wood is one swatch.** Planks differ by a small value step and a gradient front to back;
   there is no grain, and the top between mat and riser is a large plain field.
4. **The desk's light line sits under the lip**, so from a high camera the overhanging top hides
   part of it; it shows fully from the front.
5. **The main monitor's neck is a plain raked slab from the front**; the hinge barrel and vents
   only show from behind.
6. **The keyboard's alphas read khaki rather than cream** under the viewport's lighting, and the
   layout is simplified (58 keys, no function row, as the original had none).
7. **Two kinds of accent.** Violet parts and a spectrum light line on every asset; "restrained"
   is arguable for the keyboard, which carries both plus the bright dial.
8. **The riser decides where monitors stand.** Their bases were sized to it (the main base is
   1.24 studs deep on a 1.27-stud shelf); on a plain desk top they stand 0.6 stud lower.
9. **Heavier in places.** Desk +21 %, monitor +56 % triangles; the keyboard is 57 % lighter.

## Resting on my interpretation (not confirmed)

- "Monitor(s)": two different monitors (a main one and an upright one), not one or two copies.
- A riser shelf on the desk and trestle frames instead of four legs count as "improve weaker
  design choices" while keeping the identity; the mat stays part of the desk, as in the original.
- The front of the set faces -Y, as the original set (the PCs and cameras face +X).
- The palette: violet as the one accent, the light lines kept from the original's glow but cut
  to the middle of the spectrum; cream keys; oak from the cameras' tan swatch.
- "Exaggerate moderately": keys a ninth larger and fewer, the mouse about a tenth larger, the
  monitor a little thicker and taller, pulls and rails chunky. Sizes otherwise as the originals.
- Screen content as geometry rather than a painted texture (the cameras' approved method, not
  the benchmark PC's, which uses a painted screen).
- Slugs end in `-v3` to follow "Desk V2"; the object prefixes are `DESKv3_`, `MONv3_`,
  `MON2v3_`, `KEYBv3_`, `MOUSEv3_`.
- Gameplay distance shown as scaled-down viewport captures.

## Not checked

- Nothing imported into Roblox Studio, by standing instruction (C18): how the GLBs import, each
  embedding its own copy of the atlas; the colours under Studio lighting; light lines as Neon.
- No renders, silhouette tiles or distance tiles (C11).
- The set beside a chair or a PC (excluded by the brief): knee room under the carcass is 1.83
  studs, the original's 1.86; no PC position was tried on the top.
- Of the user's desk references only `setup-purple-dual-monitor.png` was looked at again; the
  originals were studied from `desk_set.py` and the filed captures.
- `pipeline/roblox/style_parts.luau` does not know the new prefixes.
- The undersides were not captured.
