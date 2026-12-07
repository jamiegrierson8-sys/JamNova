# Why the weaknesses recur, and a method to address them — draft

Status: **draft, awaiting review** · written 2026-12-07 · asked for by C50 (in full in
`art/ART_STYLE.md` and `renders/camera-tiers-v6/feedback-2026-12-07.md`):
"I want you to investigate why these weaknesses keep occurring and develop reusable modelling
techniques and decision-making principles to address them. Do not globally change our existing
geometry, smoothing or bevel defaults."

Nothing here is a rule yet. The kit (`jamnova_kit.py`) has no diff; no default, rule, benchmark
note or lesson was changed; no asset was built or edited. What exists is this document, one new
module (`pipeline/blender/jamnova_method.py`), one new technique in `jamnova_forms.py` (`seam`)
and a worked example (`builds/camera_tiers_v6_briefs.py`). The figures are in
`audit-2026-12-07.json`, read from Blender.

## 1. Why they keep occurring

Six causes. Each is something I can point to in the records or the code, not a guess.

**1. A verdict on one thing became a setting for everything.** The history swings:

| Verdict | The user's words |
|---|---|
| C7 | "Increase bevel sizes significantly across the case and individual components." |
| C19 | "Some parts are a little too soft, rounded or over-smoothed." |
| C29 | "slightly too bubbly, rounded and toy-like" |
| C31 | "we've overcorrected somewhat and sacrificed too much visual quality" |
| C48 | "assemblies of individual shapes rather than properly modelled forms" |
| C49 | "I think you have interpreted my feedback too literally." |

Each time I turned a remark about some components into a treatment for all of them. Two cases
I can show in the code: after C47 asked for more weight and softer edges where it suits, the
fifth cameras got one switch per tier (below); after C48, the casing study was made one
continuous rounded surface at 4.5 times the triangles, which C49 corrected.

The framework already says the right thing. A18 (from C31) quotes "The previous issue was their
indiscriminate application, not their existence" and says each component is asked what it is.
But that sentence lives in prose. In the build, the decision is taken once for a whole asset:
`camera_tiers_v5.py` has `SOFT_TIERS = (1, 2, 3, 6)`, and its `box` and `slab` helpers round
every block of a tier in that list and widen every chamfer of every other tier by a quarter.
A principle that no line of code and no check asks for does not survive a deadline.

**2. The four controls are tied together in the helpers.** C50: "Distinguish between geometric
curvature, bevel width, mesh resolution and smooth shading." In the fifth cameras one flag
(`soft`) changes the plan-corner radius (curvature), the bevel width (×1.6) and the bevel steps
(resolution) at once. And when C47 asked for smoother surfaces I raised side counts for every
turned part (`ROUND = {8: 12, 10: 14, …}`), because the kit keeps an edge hard above 40°, so an
8-sided rod shades faceted: a shading problem answered with resolution, on everything.

**3. Thickness was a multiplier.** The same file: `max(r * 1.35, 0.075)` for every rod on ten
cameras. C50 point 3 names exactly this. The existing rule A4 (nothing under 3 % of the longest
dimension) is prose too: no check measured thickness, so thin parts were found by the user.

**4. The kit was tuned on machines, then used on bone and icing.** Its vocabulary is prisms,
turned shapes and blocks, pushed into each other. For a PC or a film camera that is how the
real thing is made, and the audit agrees (section 2): the approved PC, the approved cameras and
the approved desk have no smooth form pushed into another smooth form. When the briefs turned
to themed subjects (C46: chocolate, skull, lava), I built organic and fluid things with the
same moves. On the two tiers studied, pieces pushed into pieces went from 14 and 14 (approved
third version) to 57 and 92 (fourth); the fifth skull has 36 smooth forms pushed into smooth
forms and its support 23. Nothing in my gate measured it: the gate counts triangles, open
edges, coplanar faces and floating parts, and `kit.audit` compares a whole asset with one range
for one "approach". Every check I had was per asset.

**5. References were read for features, not construction.** The C48 study skull is literally
`quad_ball` with sockets sunk in: "a sphere with eye sockets". The first time I drew a
silhouette before modelling was C49 (the skull's side profile as an outline). No step of the
workflow asked for the outline, the proportions or the construction of a reference before any
geometry was made.

**6. I judged new work against the last version, close up.** The sixth-version review says it
itself: "Not compared side by side with the approved third-version cameras". Better than a weak
predecessor passed as good.

## 2. What the assets measure

`jamnova_method.measure_file` on the exports. "Pushed" is a pair of closed pieces, one sunk
into the other deeper than 0.4 % of the asset's longest dimension. "Smooth into smooth" is the
part of that where both pieces are smooth-shaded forms. "Slight" is a free-standing piece
thinner than 5 % of the longest dimension and over five times as long as it is thick. Shading
is the share of triangles in pieces that are hard, mixed or smooth.

| Asset | Triangles | Closed pieces | Pushed | Smooth into smooth | Slight | Hard / mixed / smooth |
|---|---|---|---|---|---|---|
| **Approved** | | | | | | |
| gaming-pc-hs-v3 (the benchmark) | 15,744 | 162 | 84 | 0 | 18 | 0.44 / 0.51 / 0.05 |
| pc-tier-09-v2 | 17,598 | 172 | 66 | 0 | 13 | 0.43 / 0.51 / 0.06 |
| gaming-chair | 7,396 | 55 | 81 | 14 | 2 | 0.19 / 0.29 / 0.52 |
| gaming-desk-v4 | 4,816 | 60 | 10 | 0 | 6 | 0.60 / 0.32 / 0.08 |
| mouse-v4 | 2,268 | 11 | 10 | 0 | 0 | 0.12 / 0.88 / 0.00 |
| camera-tier-06-v3 | 6,084 | 55 | 14 | 0 | 2 | 0.45 / 0.55 / 0.00 |
| camera-tier-07-v3 | 4,700 | 44 | 14 | 0 | 1 | 0.49 / 0.51 / 0.00 |
| **Judged, not approved** | | | | | | |
| camera-tier-06-v4 chocolate | 4,222 | 52 | 57 | 0 | 4 | 0.54 / 0.45 / 0.01 |
| camera-tier-07-v4 skull | 4,542 | 81 | 92 | 0 | 2 | 0.56 / 0.42 / 0.02 |
| **Awaiting verdict** | | | | | | |
| camera-tier-06-v5 chocolate | 4,866 | 52 | 57 | 0 | 3 | 0.44 / 0.53 / 0.04 |
| camera-tier-07-v5 skull | 9,128 | 106 | 136 | 36 | 3 | 0.20 / 0.32 / 0.48 |
| camera-stand-07-v5 | 3,072 | 47 | 86 | 23 | 2 | 0.28 / 0.05 / 0.67 |
| camera-tier-06-v6 chocolate | 7,508 | 45 | 49 | 3 | 3 | 0.20 / 0.28 / 0.52 |
| camera-tier-07-v6 skull | 11,292 | 103 | 132 | 35 | 4 | 0.16 / 0.26 / 0.58 |
| camera-stand-06-v6 | 3,962 | 21 | 25 | 7 | 2 | 0.04 / 0.26 / 0.70 |

What it shows:

- **The approved assets already do what C50 asks, component by component.** The chair's fabric
  is 0.92 smooth and its frame 0.10: "a chair cushion should be considerably softer and rounder
  than its structural frame". The mouse body is 0.77 and its base 0.20. The PC case is 0.00 to
  0.02. The benchmark was never one treatment; my later builds flattened it into one.
- **Pushing pieces together is not the fault in itself.** The benchmark has 84 such pairs:
  fans in frames, bolts in plates. It is the fault when both pieces are meant to be one form.
- **The fourth chocolate camera was icing, cream and a skull built as hard machine parts**
  (0.54 hard, 0.01 smooth). The sixth is the first where the icing reads as poured (its icing
  went from 0.13 smooth in five pieces to 1.00 in one).
- **A count cannot tell good from bad on its own.** The sixth skull has 35 smooth-into-smooth
  pairs, the fifth 36. In the fifth they were the brow, cheeks and upper jaw set on the skull.
  In the sixth they are teeth (separate by design), the spine, and a bone handle that is still
  balls on a rod. Only a statement of what each component is meant to be tells them apart.
  That is why the method starts with a brief.
- **"Slight" flags approved things too:** the benchmark's fan blades are 0.5 % thick, and that
  is right for a fan blade. So thickness cannot be one threshold. It has to be asked per
  component, which is C50 point 3.

## 3. The method

### Principles

1. **The component is the unit of every stylistic decision.** Never the asset, the tier or the
   collection. No helper may take a style decision for more than one component.
2. **Feedback is recorded at the scope it was given.** "The icing drips need more thickness"
   changes what I do for poured layers. It does not change bevels on a chassis.
3. **Four controls, set separately, each for its own job.**
   - *Curvature* is the shape itself: the outline, the section, the silhouette.
   - *Bevel width* says how a thing is made: cut, machined, folded, moulded.
   - *Mesh resolution* only decides how true a curve looks. It is raised where a curve shows
     against the background and nowhere else.
   - *Smooth shading* changes no outline. It decides which edges read as edges.
4. **One thing, one surface; separate things, separate pieces.** The test: in the real object,
   could you pick this part up on its own? A tooth, a lens, a bolt: yes, keep it separate. A
   brow ridge, a drip, a knuckle on a bone: no, it is made out of the surface it belongs to.
5. **Weight is decided per component** and stated before modelling: fine, normal or heavy.
6. **Silhouette before features.** A reference is studied for its outline, proportions and
   construction first; features are placed on a form that is already right.
7. **Looks and construction are both required.** The asset is shown beside the approved asset
   of the nearest kind, and it is measured. Neither excuses the other.

### The steps, for every asset

1. **Reference sheet.** For each reference: the side and front outlines drawn as points, three
   or four proportions written down (for a skull: cranium to face, socket size, jaw depth),
   and how each main form is constructed. Before any geometry.
2. **Component briefs.** The seven questions of C50 point 4 answered for each main component
   with `method.brief(...)`: material; manufactured, organic, soft, rigid or fluid; which
   surfaces are flat or curved; which edges stay sharp; how features run into each other; its
   weight; the technique and why. Plus whether it is one form or an assembly. A brief with a
   question unanswered is an error, so the step cannot be skipped. The briefs go into the
   review as a table (`method.card`).
3. **Build**, each component with the technique its brief names. `TREATMENTS` gives a starting
   point for the four controls for eight kinds of component; it is a place to start, not a
   rule, and a brief may leave it out.
4. **Measure** with `method.measure(objects, briefs)`. It reports, per component: whether a
   form briefed as one is built as one; its thinnest piece against its briefed weight; how it
   is shaded against its treatment. Each mismatch is a question about that component.
5. **Compare** in one capture with the approved asset of the nearest kind.
6. **Review** as now, with the brief table and the questions answered or fixed.

### Starting points by kind of component (`TREATMENTS`)

| Kind | Example from C50 | Curvature | Bevel | Resolution | Shading | Made with |
|---|---|---|---|---|---|---|
| casing | PC chassis | planes; a curve only where designed | narrow, by how it is made | the least that holds the outline | hard | kit blocks, recesses |
| moulded shell | mouse | drawn double curvature | none; panels separated by cut seams | sections or one subdivision level | smooth; seams and rims hard | `forms.shell`, `subdivide`, `seam` |
| timber | wooden tabletop | broad flat faces | one restrained chamfer | the least | hard | kit block |
| cushion | chair cushion | pillowed, rounder than its frame | none | one or two levels | smooth | `forms.subdivide` |
| poured | chocolate icing | flowing: shoulder, lip, drops | none | columns per run | smooth | `forms.pour`, `glaze_ring` |
| organic | skull | drawn silhouette, defined features | none; rims creased | one level over a cage | smooth; rims held | `forms.polar`, `sculpt`, `to_outline` |
| turned | lens, knob, wheel | a designed profile, turned | hard ring at each bend | sides by size and role | smooth round, hard rings | kit lathe |
| member | leg, handle, rail | straight or one bend | small | 8 to 12 sides | by material | kit pipe, `forms.sweep` |

One technique was missing for this table and is added: `forms.seam` cuts a panel line into a
smooth shell, so two panels of one surface are separated by a groove and not by a second piece
set on the first.

## 4. The method tried on the sixth-version cameras

Briefs written after the fact for the main components of both cameras
(`builds/camera_tiers_v6_briefs.py`) and checked against what was built. It raises these:

| Component | Briefed | Built | In studs |
|---|---|---|---|
| Skull camera: bone handle | one form, heavy | 5 pieces (balls on a rod), 5.9 % | 0.16 |
| Skull camera: lower jaw | heavy (8 %) | 5.8 % | 0.15 |
| Skull camera: teeth | normal (5 %) | 4.6 % | 0.12 |
| Skull camera: reel flanges | fine (3 %) | 1.2 % | 0.03 |
| Skull camera: foot plate | normal (5 %) | 4.0 % | 0.11 |
| Chocolate camera: hood walls | normal (5 %) | 2.8 % | 0.07 |
| Chocolate camera: foot plate | normal (5 %) | 4.2 % | 0.11 |
| Chocolate camera: cream swirl | heavy (8 %) | 7.0 % | 0.18 |
| Chocolate camera: wafer roll | heavy (8 %) | 7.7 % | 0.19 |
| Chocolate camera: cherry stalk | fine (3 %) | 2.0 % | 0.05 |

The skull, the jaw as one sweep, the icing and the chassis match their briefs. So the method
agrees with C50 on where the sixth version is still weak: thin structural and decorative
parts, and a bone that is still assembled. None of this is fixed; the sixth version stands as
shown, awaiting its verdict.

## 5. Weaknesses of this work

1. **The figures are proxies and the thresholds are mine.** 5 % and 8 % for weight, the
   shading bands, 0.4 % for "pushed" come from about twenty assets. They flag approved things
   (fan blades), so they are questions, never pass marks.
2. **A brief forces the question, not a good answer.** Judgement is still judgement. And I
   wrote the example briefs after building, which is the easy direction.
3. **Eight kinds are not enough.** The first real use found a gap: a chocolate bar is a cast
   solid with eased edges, none of the eight. Cloth, glass, foliage and rock are missing too.
4. **Nothing has been built with the method yet.** `seam` is tested for its geometry (closed,
   the groove at the asked depth) and has not been seen on an asset.
5. **The measure cannot see ugly.** An asset can answer every question and still look worse
   than the benchmark. Step 5, the side-by-side capture, is the only guard, and it is my eye.
6. **Thickness is the typical wall of a piece.** A piece that is heavy for most of its length
   and thin at one point passes.

## 6. If approved, what would change (nothing has)

- The gate in `CLAUDE.md` gains two lines: briefs before building, `method.measure` before
  export.
- A18 in `art/ART_STYLE.md` gains the seven questions and the four controls, and section 6
  gains "feedback is recorded at the scope it was given".
- The kit's defaults stay exactly as they are (C50: "Do not globally change our existing
  geometry, smoothing or bevel defaults").

## Corrections from C51 (2026-12-07)

C51 (`feedback-2026-12-07.md`) accepted the direction and corrected its weight: "be careful not
to overengineer the solution. The framework should facilitate better artistic judgement rather
than introduce excessive bureaucracy or rigid classifications." What changed in the draft:

- **Briefs are proportionate.** The full seven questions are for the components that carry the
  asset. A small part gets one line (`method.minor`) or nothing. The measure no longer asks why
  a part has no brief.
- **The eight kinds are starting points.** A brief may name one kind, several or none; the
  chocolate bar on the seventh-version camera names none.
- **Looks decide.** "Technical measurements should help identify potential weaknesses, not
  dictate whether an asset is aesthetically successful." The report's lines are questions to
  look at in a capture; none of them fails an asset.
- **Still a draft.** "Do not permanently adopt the methodology or modify our established
  defaults until we have evaluated the results." Section 6 above remains a proposal. The method
  was tried on the seventh-version cameras: `renders/camera-tiers-v7/review.md`.

## Readings (mine, not the user's words)

- "Investigate why these weaknesses keep occurring" → causes found in my own records and code,
  with measurements, not a restatement of the feedback.
- "Develop reusable modelling techniques and decision-making principles" → a module that asks
  the questions and measures the answers, a principles list, and the one technique the six
  examples showed missing. Offered as a draft because C49's hold on the framework stands.
- "These improvements should benefit our entire asset production pipeline" → the tools work on
  any exported asset, and were run on PCs, the chair, the desk and the mouse as well as cameras.
- No verdict on the sixth-version cameras was given, so they stay awaiting verdict and unedited.

## Not checked

- No asset built with the method; no Roblox Studio; no new captures.
- The audit covers 21 assets, not all of them.
- Nothing is committed.
