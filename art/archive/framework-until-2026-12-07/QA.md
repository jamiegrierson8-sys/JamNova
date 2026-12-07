# Quality gate

No asset is presented as finished until it has been through this. It applies to every model,
whether built in Blender, generated, or assembled in Studio. The point is to find the obvious
problems before the user has to.

## Before starting

Read `ART_STYLE.md` and the Rules in `LESSONS_LEARNED.md`. Choose the modelling approach
(`.claude/skills/roblox-environment-artist/references/roblox-styles.md` section 1, ART_STYLE
A15) and look at the captures of the user's Roblox references nearest the task
(`references/user/roblox-games/`, `references/ROBLOX_GAMES.md`). Look at the approved benchmark
and how it was reached (`references/BENCHMARK.md`, `references/benchmark/`): it is the standard
of finish for any manufactured or built asset, and its questions apply to every asset. Open
`references/INDEX.md` and look at the other benchmark images closest to the task. Name, for
this asset, what the two failures would look like: inflated, and stripped. In the moulded-toy approach, also open the
two or three nearest reference models from `references/MODELS.md` in Blender, in solid and in
wireframe. Note which conventions are confirmed and which
are assumed, so you know which decisions to flag later.

## The gate

1. **Technical checks.**
   `bin/jamnova prep …` reports triangles, size and warnings.
   `python3 scripts/check_glb.py <roblox-ready .glb> <raw .glb>` must report 0 mismatched plane
   buckets (no face changed direction on the way through prep) and about 0 degrees of
   vertex-normal drift.
   `bin/jamnova measure <slug>` (or `kit.audit(objects, approach=...)` in Blender, which reads
   the figures against the approach the asset is built in): compare raw corners, bevel size,
   pieces, triangles for the size and ring sides with the ranges for that approach in
   `references/ROBLOX_GAMES.md` (moulded toy: `references/MODELS.md`) and with the benchmark's
   figures (`references/BENCHMARK.md`). A figure outside its range is a question to answer,
   not a number to chase: answer it, or fix what it found.
   On a coloured asset, `kit.values(objects)`: neighbouring parts must differ in value.
   `kit.coplanar(objects)` in Blender must report nothing: same-facing faces of different
   pieces within 0.02 stud z-fight in game (the user caught this on gaming PC v4).
2. **Capture fixed views in the viewport.** Blender `look`, mode "angles", shading "solid":
   three-quarter, square on to each main face, from above (gameplay), and the back. This is
   inspection only: the user has said not to render, add cameras or lights, or prepare
   presentations (ART_STYLE C11). `bin/jamnova qa <slug> --reference <image>` (the rendered
   sheet with silhouette and distance tiles) is run only when the user asks for renders.
3. **Look at them.** Then take close-ups of anything doubtful from low and grazing angles.
4. **Critique**, in this order. Stop at the first failure, fix it, and render again: a later
   check is meaningless while an earlier one fails.

   | # | Check | Passes when |
   |---|---|---|
   | 0 | Approach | It sits in one stated approach, the same as its neighbours; beside the nearest Roblox reference capture at the same on-screen size it is no softer, and no busier except in the one to three features chosen to carry it; it is neither inflated nor stripped |
   | 1 | Gameplay read | In the gameplay tile the asset is identifiable and has a focal point |
   | 2 | Distance read | In the distance tile the big shapes survive and nothing shimmers |
   | 3 | Silhouette | Filled black it has a profile of its own, not a bare box or cylinder; no slivers of background inside it |
   | 4 | Proportion | The one or two identifying features enlarged, the rest plain; nothing fragile (moulded toy: chunky throughout) |
   | 5 | Edges | Built things planar; each edge treated by how the part is made (raw, narrow or wide), every bevel with a stated job; what turns or flows is properly round and smooth; neither inflated nor stripped (moulded toy: every piece chamfered, back rims and small parts included) |
   | 6 | Depth | No flat stickers on open surfaces |
   | 7 | Value and colour | Shell, cavity and accent separate when you squint; neighbouring parts differ by a value step; gradients are strongest on small parts and near-flat on large planes; every colour is a palette swatch (grey assets: skip the colour half) |
   | 8 | Detail | Nothing under the minimum size; complexity sits in the features that identify the asset and each piece is a part one could name; large planes are quiet but have one structural reason to exist; no elements fusing across depths |
   | 9 | Identity | Beside the references for its approach and the approved benchmarks in that approach it looks like the same hand made it: few large pieces, material told by construction |
   | 10 | Against the reference | Subject, palette and signature shapes are there; every departure is deliberate and listed |
   | 11 | Every side | Back, top and underside are finished, not forgotten |
   | 12 | Secondary places | Each attachment is seated or visibly fastened; a built thing has a stance (feet, a gap or a shadow line); moving part, centre and housing differ in value; layouts follow how the real thing works (`roblox-styles.md` section 2) |

5. **Name the weaknesses.** Write down at least three, most serious first. Fix every one that
   can be fixed inside the budget (a named weakness that is cheap to fix is fixed, not
   reported), capture again, and repeat from step 3. Three rounds is normal.
   Stop when the remaining weaknesses are matters of taste or need the user's decision.
6. **File it.** Copy the final sheet, if one was rendered, to
   `references/renders/<slug>/`, write or update `references/renders/<slug>/review.md` from the
   template below, and add the asset to `references/INDEX.md` under **Awaiting verdict**.
   Only the user's words move it to **Approved**.
7. **Record lessons.** Anything that went wrong for a reason, or worked unusually well, goes in
   `LESSONS_LEARNED.md`. A repeated or clearly-caused mistake becomes a rule.
8. **Report.** When presenting the asset, say: what it is and where; the weaknesses that
   remain; every decision that rested on an assumption rather than confirmed direction; and
   every check that could not be performed.

## Feedback

When the user comments on an asset, decide which kind of comment it is before acting.

- **About this asset** ("the screen is too small"): fix the asset; note it in the asset's
  `review.md`.
- **About taste in general** ("I like chunkier edges", "too dark", anything stated as a
  preference or that would apply equally to the next asset): fix the asset **and** record it in
  `ART_STYLE.md` section 1 with the date and their words; amend the assumption it replaces.
- **Could be either:** apply it to the asset, record it in `ART_STYLE.md` section 7 as a
  probable preference, and ask once which they meant.

A verdict is also feedback. "Good" on an asset supports the assumptions it used and makes its
renders a benchmark. A rejection goes in `LESSONS_LEARNED.md` with the assumption that led
to it.

## review.md template

```markdown
# <slug> — review
Status: awaiting verdict | approved (date, user's words) | rejected (date, why) | superseded by <version>
Version / date:
Budget and result: <n> of <budget> triangles, <x × y × z> studs, <parts> parts
Reference: <file or "none">

## What it is trying to do
## Departures from the reference (deliberate)
## Rubric (pass / fail with a line each)
## Weaknesses that remain (most serious first)
## Decisions resting on assumptions (ART_STYLE IDs)
## Checks not performed
## Qualities worth reproducing (filled in fully only after approval)
```
