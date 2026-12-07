# Desk setup, fourth version (the third version polished) — review

Status: **approved 2026-12-06 (C43)**: "I am very happy with the latest desk setup. Consider this
version approved and use it as the primary quality and stylistic benchmark for your next task." Not to
be edited. Everything below is the review as presented. · built 2026-12-06 · asked for by C42 (in full:
`../desk-setup-v3/feedback-2026-12-06.md`): "This iteration is already very close… Do not redesign
the set. I want a focused refinement pass only."
Approach: unchanged from the third version (dark hard-surface, finished part by part). Nothing here
is a rule: the C41 hold on the permanent framework stands.

Captures (solid-shaded viewport, textures shown; no renders, by instruction):

- The updated setup: `setup-close-viewport.png` (four views), `desk-top-close-viewport.png`
  (the top of the desk; keyboard and mouse).
- The mouse from eight angles: `mouse-angles-viewport.png`.
- The three mice, same views: `mouse-old-v3-v4-viewport.png` (original, third version, this one);
  in one frame at true relative scale: `mice-true-scale-viewport.png`.
- The screens: `screens-v3-vs-v4-viewport.png` (built marks against painted, front and from the
  side), `monitors-close-viewport.png` (front and back).
- The three setups, same view: `setup-old-v3-v4-viewport.png`.
- Gameplay distance: `gameplay-distance-old-v3-v4-viewport.png` (460 px a tile, about what a
  9-stud desk takes on a 1080p screen from roughly 20 studs). Viewport captures scaled down —
  **a stand-in for gameplay distance, not Roblox**.

Source: `pipeline/blender/builds/desk_setup_v4.py` (imports `desk_setup_v3.py` read-only) · atlas
`pipeline/blender/builds/desk_setup_v4_atlas.py` → `assets/textures/desk-setup-v4/desk-setup-v4-atlas.png`
(the third version's atlas with the two screens painted into swatches the set does not use) · scene
`assets/blender/desk-setup-v4.blend` (this version at the origin; the third version 13 studs to its
right, the four originals 13 studs to its left) · each asset separately:
`assets/roblox-ready/<slug>/` (`.glb`, `.fbx`, manifest) and `assets/blender/<slug>.blend`.

Previous versions are all kept and untouched: the originals (`gaming-desk`, `monitor`, `keyboard`,
`mouse`, `desk_set.py`, `desk-set.blend`) and the third version (its five slugs, exports, script,
atlas, `desk-setup-v3.blend`). Nothing approved was edited.

## What changed against the third version, point by point

| C42 asked | Done |
|---|---|
| "switch to a painted / texture-based screen treatment rather than using extra geometry" | Both screens are now one painted graphic each, mapped onto the glass. The 30-odd marks that stood on the glass (`Screen_Panels`, `Screen_UI`) are gone: the monitor is 1,872 triangles (was 2,504), the upright one 1,680 (was 2,096), each two objects fewer. |
| "Keep the screen visuals stylised, clean and readable" | The third version's layouts, redrawn: rounded cards and pills, a ring gauge with a graded arc and round ends, faint grid lines behind the bars, a background that darkens downwards. Drawn in the screen's own proportions, four times oversize, scaled down. No painted glint. |
| "Retain the overall monitor design and proportions" | Shell, bezel, chin, housing, stands and bases are the third version's geometry, not touched. Same sizes. |
| "The current mouse size is better and should be preserved" | 0.78 × 1.21 × 0.45 studs (third version 0.80 × 1.19 × 0.44). |
| "Use the previous mouse shape / silhouette as the main reference" | The Desk V2 mouse's eight sections (`desk_set.py`) scaled to this size: wide rear hump, waist, flared front; a flat deck between two creases with planar shoulders down to a hard shoulder line; palm cover and two button plates overhanging a dark chassis with a belly and a thumb rest. |
| "Refine the curvature, smoothing and panel separation" | 12–22 sections along the body (the original had 8) through a spline, so the planes flow instead of faceting; hard lines kept only at the deck creases, the shell edges and the belly. The shells' edges hang deeper where the body is tall (0.03–0.05 authored), with an even shadow gap under them. |
| "the side buttons" | Two cut-cornered plates lying on the sloped wall above the thumb rest, as the original's, clear of the shell's edge and of each other (were boxes pushed into the wall). |
| "scroll wheel area" | A smaller bevelled wheel (16 sides, no coarse ribs) and a low cut-cornered mode button, both standing in a clear channel between the buttons. |
| "base separation" | A slate flange under the chassis, wider than its foot, chamfered, over a dark glide plate: the body visibly sits on something. |
| "overall silhouette" | The original's: see the top and side views in `mouse-old-v3-v4-viewport.png`. |
| Keyboard: "Only make small refinements if needed" | Not changed (the third version's geometry and colours, built under the new name). |
| Desk and monitor: "Only make restrained refinements where necessary" | Desk not changed. Monitors: the screens only. |

## The five assets

| Slug | Changed? | Size X × Y × Z, studs | Triangles (third version) | Objects |
|---|---|---|---|---|
| `gaming-desk-v4` | no | 9.24 × 4.09 × 3.58 | 4,816 (4,816) | 14 |
| `monitor-v4` | screen painted | 3.53 × 1.25 × 3.00 | 1,872 (2,504) | 15 |
| `monitor-side-v4` | screen painted | 1.67 × 1.16 × 3.27 | 1,680 (2,096) | 14 |
| `keyboard-v4` | no | 2.67 × 1.37 × 0.43 | 1,944 (1,944) | 10 |
| `mouse-v4` | rebuilt | 0.78 × 1.21 × 0.45 | 2,268 (1,988; original 1,362) | 9 |

Total 12,580 triangles (third version 13,348; the four originals 11,458).

## Checks

- `kit.coplanar`: nothing on any of the five at the origin or apart in a row. One report on the
  mouse in the assembled position only (the lit seam against the chassis, 0.007 stud). Tested
  further: it is absent at the origin under four different turns and at three other positions, and
  by the numbers the seam's faces are 0.016–0.027 stud from the chassis faces under them. I read it
  as the known position-dependent false report, not a real pair — but it is a reading, not a proof.
- `kit.audit(approach="hard-surface")`: no notes on the monitor or keyboard. Notes left: desk raw
  corners 0.34 and chamfer over piece 0.083 (as the third version); upright monitor raw corners
  0.346 (range from 0.35; it was inside the range before, the removed marks were mostly raw
  corners) and chamfer over piece 0.087; mouse chamfer over piece 0.089 (a curved body).
- `kit.values`: read on all five; the same close pairs as the third version (none touch where it
  shows), plus mouse base and buttons (0.03 apart in value, separated by the dark chassis).
- Export on all five: triangle counts unchanged through prep, 0 mismatched plane buckets,
  vertex-normal drift 0.01 degrees (0.06 on the mouse).

## Weaknesses that remain (most serious first)

1. **The painted screens soften up close.** The dashboard is 384 × 256 px and the feed 256 × 256 px
   of a 1024 px atlas shared by the whole set; from the side or a few studs away they read clean,
   but pressed against the screen the edges blur where the built marks stayed sharp. The feed has
   fewer pixels per stud vertically than horizontally. A larger or separate screen texture would
   fix it; I did not add one in a polish pass.
2. **The screens are now flat.** The slight depth between cards and marks is gone (as asked), and
   nothing glows: in the viewport they are a lit-looking picture, not a light source.
3. **The mouse is still dark on dark.** Palm, buttons and chassis separate by seams, a value step
   and the shadow gap, but from the far side the lower body is one near-black band, and in the
   viewport it shows glossy streaks.
4. **Two things of the original mouse were not brought back:** its lit belt round the base (here a
   plain slate flange; the set's rule so far is one light line per asset, and the mouse has its
   seam) and its violet thumb buttons (here slate; violet stays on the mode button only).
5. **The mouse's button plates end in flat cut faces** at the front, and the wheel is plain.
6. **Everything listed for the desk and keyboard in the third version's review still holds** (one
   wood swatch, the light line under the lip, alphas that read khaki), because they were not
   touched.
7. **Five new slugs for two changed designs.** The desk and keyboard are duplicates of the third
   version under new names so the set shares one atlas; that is ten near-identical exports to
   keep straight.

## Resting on my interpretation (not confirmed)

- "The previous version" of the mouse = the Desk V2 original (`mouse`), the only earlier mouse
  with a different shape.
- "The errors present in the current new mouse" were not listed; I fixed the ones I could see in
  my own captures (thumb buttons pushed into the wall, a coarse ribbed wheel crowding its channel,
  no step between body and mat, a soft blunt outline). If others were meant, they may remain.
- "Small refinements if needed" for the keyboard and desk read as: none needed. Nothing was
  changed on them.
- The screens keep the third version's layouts; only the treatment changed.
- "Preserve the current size" read as within 0.02 stud on each axis, not identical.
- Thumb buttons slate and no base light (weakness 4).
- All five get `-v4` slugs; object prefixes `DESKv4_`, `MONv4_`, `MON2v4_`, `KEYBv4_`, `MOUSEv4_`.

## Not checked

- Nothing imported into Roblox Studio, by standing instruction (C18): how the painted screens
  filter and compress there, colours under Studio lighting, light lines and screens as Neon.
- No renders, silhouette tiles or distance tiles (C11).
- The mouse's underside was not captured.
- `pipeline/roblox/style_parts.luau` does not know the new prefixes.
