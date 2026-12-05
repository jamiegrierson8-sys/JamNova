# Quality gate

No asset is presented as finished until it has been through this. It applies to every model,
whether built in Blender, generated, or assembled in Studio. The point is to find the obvious
problems before the user has to.

## Before starting

Read `ART_STYLE.md` and the Rules in `LESSONS_LEARNED.md`. Open `references/INDEX.md` and look
at the approved benchmark (gaming PC v4/v5) and then the primary references with their limits
(`references/PRIMARY.md`). List the asset's parts and decide each one's treatment
(`ART_STYLE.md` A15). Note which conventions are confirmed and which
are assumed, so you know which decisions to flag later.

## The gate

1. **Technical checks.**
   `bin/jamnova prep …` reports triangles, size and warnings.
   `python3 scripts/check_glb.py <roblox-ready .glb> <raw .glb>` must report 0 mismatched plane
   buckets (no face changed direction on the way through prep) and about 0 degrees of
   vertex-normal drift.
   `bin/jamnova measure <slug>` (or `kit.audit` in Blender): compare chamfer size, raw
   corners, piece tiers and flat cuts with the table in `references/MODELS.md`. The figures
   are guides, not pass marks: explain what is outside the range.
   `kit.coplanar(objects)` in Blender must report nothing: same-facing faces of different
   pieces within 0.02 stud z-fight in game (the user caught this on gaming PC v4).
2. **Capture fixed views in the viewport.** Blender `look`, mode "angles", shading "solid":
   three-quarter, square on to each main face, from above (gameplay), and the back. First in
   one grey (viewport colour Single): the form must be stylised before any paint. A painted
   asset is then judged with viewport lighting Flat and colour Texture; put the viewport back
   afterwards. This is
   inspection only: the user has said not to render, add cameras or lights, or prepare
   presentations (ART_STYLE C11). `bin/jamnova qa <slug> --reference <image>` (the rendered
   sheet with silhouette and distance tiles) is run only when the user asks for renders.
3. **Look at them.** Then take close-ups of anything doubtful from low and grazing angles.
4. **Critique**, in this order. Stop at the first failure, fix it, and render again: a later
   check is meaningless while an earlier one fails.

   | # | Check | Passes when |
   |---|---|---|
   | 1 | Gameplay read | In the gameplay tile the asset is identifiable and has a focal point |
   | 2 | Distance read | In the distance tile the big shapes survive and nothing shimmers |
   | 3 | Silhouette | Filled black it is recognisable as the object it is; the overall shape is not warped (no hourglass, no heavy taper); no slivers of background inside it |
   | 4 | Proportion | Chunky, nothing fragile; the identifying features are enlarged and the best-modelled parts; rims, bases and borders are not thick |
   | 5 | Edges | Bevels generous but controlled and chosen per part: soft parts rounder and smooth, hard parts crisp-bordered and flat; not one treatment on everything; visible from the gameplay view |
   | 6 | Depth | No flat stickers on open surfaces |
   | 7 | Value and colour | Shell, cavity and accent separate when you squint; dark and neutral colours carry the bulk and saturation is on accents; a texture is cohesive and restrained, with no line on every edge |
   | 8 | Detail | Every detail can be named by its job or artistic purpose; nothing under the minimum size; busy areas have quiet ones beside them; no elements fusing across depths |
   | 9 | Identity | Beside the gaming PC benchmark it reads as the next step of the same style: layered, premium, neither uniformly round nor uniformly faceted, no trim repeated for its own sake |
   | 10 | Against the reference | Subject, palette and signature shapes are there; every departure is deliberate and listed |
   | 11 | Every side | Back, top and underside are finished, not forgotten |

5. **Name the weaknesses.** Write down at least three, most serious first. Fix every one that
   can be fixed inside the budget, capture again, and repeat from step 3. Three rounds is normal.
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
