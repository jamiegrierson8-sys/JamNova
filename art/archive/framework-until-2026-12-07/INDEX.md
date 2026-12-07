# Reference library

Images that set the standard, and what to take from each. Look here before starting an asset
and again at the critique step (`../QA.md`).

**Status decides how an image may be used.**

| Status | Meaning | Use as a benchmark? |
|---|---|---|
| Approved | The user said it is good, in their words | Yes |
| User-supplied | The user gave it as a reference for a task | For what the note says (subject or style) |
| Awaiting verdict | Passed my own gate; the user has not judged it | No. Compare against it, but it proves nothing |
| Superseded / rejected | Kept as an example of what not to do | Only as a warning |

Only the user's words move anything into **Approved**.

Layout: `user/` holds references the user supplied; `models/` holds reference 3D models and
their measured figures; `renders/<slug>/` holds QA sheets, close-ups and `review.md` for each
JamNova asset.

## The style standard

### `user/roblox-games/` — three Roblox games (Studio exports) — 2026-12-06

Supplied by the user as a broad **style** standard after judging the JamNova assets
"slightly too bubbly, rounded and toy-like" (ART_STYLE C29): "learn from a diverse range of
high-quality Roblox assets", "Do not attempt to average all the styles into a single
aesthetic", and where they conflict with my earlier assumptions "give greater weight to the
references". An island adventure world (2.86 M triangles), a room of six desk setups, and a
dark awards hall and stage. The exports stay in the user's `~/Documents` (too large for git,
read-only); `user/roblox-games/*.jpg` are 35 viewport captures of them (specimen sheets,
props in solid and wireframe, islands, interiors). The study, the figures and what each
approach is for: `ROBLOX_GAMES.md`; the working playbook: the skill's `roblox-styles.md`.
Look at the captures nearest the task before modelling. The reading of them is mine.

### `models/kaykit/` — 177 models in three KayKit packs — 2026-12-04

Supplied by the user as a **style** reference: "These assets represent the standard of
stylised 3D modelling I want you to achieve." Since C29 I treat this as the benchmark for one
approach, the moulded toy (the desk set, PC V5), not for every asset: the Roblox references
above come first. It was the benchmark for form, proportion,
bevels, layering and construction on every asset until then. How to consult them, what they measure and
the techniques taken from them: `MODELS.md`. Their textures and materials: `TEXTURES.md`
(knowledge only; texturing is opt-in). Not taken from them: 8-sided rounds.

## Approved benchmarks

### gaming PC, hard-surface, refined (`gaming-pc-hs-v3`) — approved 2026-12-06 — **the benchmark**

"This is perfect. I'm extremely happy with the final result, and I consider this asset
officially approved." "This is our new approved baseline." "Do not make any further changes to
the approved PC itself." (ART_STYLE C33.) The revision below with the six finishing touches the
user asked for: handles on bolted tabs and seated mounts, fans in three values, card, board and
cover each in a value of their own, a back laid out as the hardware is, defined feet, a slightly
longer fall of tone; 15,744 triangles, 2.05 × 1.41 × 2.11 studs. **Look at it before any
manufactured or built asset; carry its questions, not its numbers, to every other asset type.**
Why it is the balance and how the four versions led to it: `BENCHMARK.md`. Reference model
(tracked, read-only) `benchmark/gaming-pc-hs-v3.glb`, its three predecessors in
`benchmark/history/`; captures and review `renders/gaming-pc-hs-v3/`; source
`pipeline/blender/builds/gaming_pc_hs_v3.py` (not to be edited); scene
`assets/blender/gaming-pc-hs.blend`; exports `assets/roblox-ready/gaming-pc-hs-v3/`.

### the PC tiers, second build (`pc-tier-01-v2` … `pc-tier-09-v2`) — approved 2026-12-06 ("I approve of all 10.")

Nine progression towers built for C35 ("remake the 9 PCs, considering extremely closely the PC
that I called perfect last night"), shown in a row with the benchmark as the tenth. The user:
"I approve of all 10." (C36: the nine towers, and the benchmark again.) The same nine concepts
and progression as the first build (C28), in the benchmark's approach: one shared sharp chassis
(`Tower` in the script), a darker lid over a shadow gap, every plate seated in a pocket, vents
sunk into one-piece plates, the benchmark's own fan, back and interior, value steps from the
first build's atlas. **Use for:** how the benchmark's grammar carries across a family, light
colours and plain office forms included; the ladder from a beige box to the showpiece. They are
approved assets, to be left as they are; **the benchmark is still `gaming-pc-hs-v3`**, and
the approval was of these ten assets, not of a rule (the seven weaknesses I listed in the
review were neither asked about nor asked to be fixed). Captures `renders/pc-tiers-v2/v2-*.png`;
review `renders/pc-tiers-v2/review.md`; source `pipeline/blender/builds/pc_tiers_v2.py`; scene
`assets/blender/pc-tiers-v2.blend`; exports `assets/roblox-ready/pc-tier-0N-v2/`.

### gaming PC, hard-surface revision (`gaming-pc-hs-v2`) — approved 2026-12-06 ("our new artistic benchmark"); refined into the benchmark above

"This is easily the strongest version so far. You've achieved a very good balance between visual
quality, stylisation and Roblox suitability. I want to retain this as our new artistic benchmark,
with a few minor refinements." "I'm particularly happy with the balance between angular
structural components and rounded functional components. This is a principle I want you to carry
forward into other asset types." (ART_STYLE C32.) Dark hard-surface approach, finished component
by component: a sharp planar chassis, round lit fans with swept blades, seated panels and slim
trims, narrow chamfers, shadow gaps, a modelled interior, the desk set's gradient atlas in narrow
stretches; 14,890 triangles. What it teaches beyond PCs: `roblox-styles.md` section 2. The six
refinements asked for are `gaming-pc-hs-v3`, approved and now the benchmark; this version is
kept as it is, as the step before it. Captures
`renders/gaming-pc-hs-v2/v2-*.png` (the three versions side by side); review and three-way
comparison `renders/gaming-pc-hs-v2/review.md`; source `pipeline/blender/builds/gaming_pc_hs_v2.py`;
scene `assets/blender/gaming-pc-hs.blend`; exports `assets/roblox-ready/gaming-pc-hs-v2/`.

### gaming PC, version 5 — approved 2026-12-05 ("perfect")

"To me the PC in V5 was / is perfect. The PC that is currently on the desk in the workspace is
perfect." (C24) Approved, and not to be changed unless the user asks. It is the benchmark for the
moulded-toy approach only: the work in that approach was later judged "slightly too bubbly,
rounded and toy-like" as a direction (C29), and new work is compared with `gaming-pc-hs-v3`
above. A copy of its export is `benchmark/history/1-gaming-pc-v5-moulded-toy.glb`. Files: collection `JamNova_gaming-pc` in `assets/blender/desk-set.blend`,
`pipeline/blender/builds/gaming_pc.py`, `assets/roblox-ready/gaming-pc/`; capture
`renders/gaming-pc/v5-roof-back-far-side-viewport.png`; review `renders/gaming-pc/review.md`.
14,866 triangles, 2.07 × 2.08 × 1.40 studs (two-thirds of version 4's size), the set's atlas.

### gaming chair, third version — approved 2026-12-05 ("Approve chair v3")

"Approve chair v3" (C27), given on the build made for C26: "smoother and cleaner" edges, "much
closer to the reference" (`user/desk-setups/chair-rgb-grey-white.webp`). The set's approved
upholstered asset. Files: collection `JamNova_gaming-chair` in `assets/blender/desk-set.blend`,
`chair()` in `pipeline/blender/builds/desk_set.py`, `assets/roblox-ready/gaming-chair/`;
captures `renders/desk-set/v3-chair-viewport.png`, `v3-chair-closeup-viewport.png`,
`v3-scene-viewport.png`; review `renders/desk-set/review.md` (the chair's section). 7,396
triangles, 3.26 wide × 3.00 deep × 5.27 tall in studs, the set's atlas.

Reproduce: upholstery rims rolled in three steps, with the hidden back rim and every hard part
(base, posts, hinge) kept on the single crisp chamfer; one flowing outline drawn once and reused
by every layer; bolsters as single wedges; the reference's own layout followed before adding
parts it does not have.

What the approval does not say: the weaknesses listed in the review were not asked to be fixed,
and were not praised either; dropping the violet, the plain mark and the kept Desk V2 base are
supported on this chair only, not stated as rules (ART_STYLE, "Not confirmed yet"); whether
other assets should be smoothed the same way is open (question 11). The Desk V2 chair is kept
as `assets/roblox-ready/gaming-chair-v2/`.

### gaming PC, version 4 — approved 2026-12-05 ("broadly approved in style and quality")

"Approximately 90% of the way towards the artistic standard I want… particularly the
stylisation, bevelling, layered geometry, texture quality and overall proportions." (C17)
Files: `assets/blender/gaming-pc-v4-edit.blend` (viewport solid colour: Texture),
`assets/roblox-ready/gaming-pc-v4/`, `pipeline/blender/builds/gaming_pc_v4.py`. 14,426
triangles, 3 × 3 × 2 studs, one 1024 px atlas.

Reproduce: cap and base as lofts that belly out; turned feet, pump, hubs, fittings; one wide
chamfer per piece; slots cut into panels; roof rails with collars; spectrum lights mapped
without a seam; three clear case values under aluminium trim.

Do not reproduce (what the user marked down, `renders/gaming-pc/v4-feedback/`): the scattered,
lopsided back; feet whose flare melted into the cap; the tube meeting the pump at a tangent;
a dark slot floor in the plane of the light bar (z-fighting); rails lying on the roof.

## User-supplied references

### `user/gaming-pc-product-render.webp` — 2026-12-04

A product render of a custom gaming PC in a panoramic glass case, given with "can you make
this in blender for me?". A **subject** reference: it says what to build, not what style to
build it in (the user asked for "stylised, roblox style").

What makes it effective, and worth carrying into any asset:

- **Three-colour discipline.** Black, one dominant glow (green) and one minor glow (blue).
  Nothing else competes.
- **Glow against dark.** Every bright thing sits on a near-black surround, so a small amount of
  light reads as a lot.
- **A clear order of attention.** The screen first, then the ring of fans, then the graphics
  card. Each is a different shape: rectangle, circles, slab.
- **Rhythm by repetition.** Seven identical fans in rows; the dotted LED strips echo it at a
  smaller scale.
- **One signature shape.** The corner cut off at 45° to hold the screen is what makes this
  case this case.

What not to take from it: photographic detail, real proportions, the eye-level viewpoint, and
the branding. The mascot and the "Unseen Barriers" name are someone's brand and are not
reproduced; a neutral placeholder stands in.

### `user/desk-setups/` — five in-game desk setups — 2026-12-05

Supplied as references "closer to the subject matter" for "gaming setup / desk environment
assets" (C18). **Subject and art direction**: purple dual-monitor, toxic yellow-green, white,
fire and skeleton themes, all on the same wooden desk against a striped blue wall.

What to take: a warm plank desk with a row of drawer fronts and pale chunky pulls; the tower
about as tall as the monitor's screen and a keyboard about as wide as the tower; keyboards
with fat individual keycaps in two tones; each setup held to two or three colours with its
lights as the accent; dark screens; everything oversized and simple enough to read from a
high camera. What I did not take: the themes themselves (flames, skulls) and plain black
screens (I drew a dim dashboard; say if they should be off).

### `user/desk-setups/chair-racing-red-black.png` — racing gaming chair — 2026-12-05

Supplied for the chair (C19): "overall silhouette", "seat and backrest proportions", "side
bolsters", "padding breakdown", "sharper, more sculpted upholstery forms", "premium
gaming-chair character". "Guidance, not a strict copy target."

What to take: the winged, waisted back; bolsters that stand forward of a quilted centre;
accent inserts on the wings; harness slots; strapped head and lumbar pillows; loop armrests;
accent inlays on the base legs. Not taken: its red (the set's violet is used), the footrest,
any maker's marks.

### `user/desk-setups/chair-rgb-grey-white.webp` — racing gaming chair with light strips — 2026-12-05

Supplied for the chair's third version (C26): "Push the design much closer to the reference
image(s), while still fitting the established art style of the set." "A cleaner, more faithful
result."

What to take: smooth charcoal upholstery; one winged back with the head built in; deep side
bolsters with a light strip along their inner edge, running on into the seat; two white bands
across the upper back and a white stripe each side of the lumbar; a slot under the head; a
bucket seat with a white outline; arched armrest pads on leaning posts; a plain five-star base
with pale hubs. Not taken: the maker's logo (a plain mark stands in), the carbon pattern on the
bolster sides, the room.

### `user/camera-tiers/` — six camera images — 2026-12-06

Supplied with C37: "Follow the supplied references for the general proportions, silhouettes and
distinguishing features of each camera." **Subject** references, in the order supplied: `ref-01`
single-use film camera (yellow sleeve on a black shell), `ref-02` silver compact digital, `ref-03`
instant camera (white over black, a rainbow stripe, a red button), `ref-04` entry reflex camera
with a kit zoom, `ref-05` compact cinema camera (cine lens, top handle, viewfinder, rods, battery),
`ref-06` production cinema camera fully rigged (matte box, long handle, viewfinder on an arm,
battery, aerial, base plate). All six are photographs of real branded products.

What to take: proportions, silhouette and the parts that make each recognisable. What not to
take: any name, logo, lettering or trade dress (the rainbow became the project's spectrum
stripe; one invented mark stands in for every badge), and photographic realism. My mapping
(unconfirmed): tiers 1, 2, 3, 4, 8 and 9; tiers 5, 6, 7 and 10 have no reference.

### `user/pc-tiers/` — nine PC case images — 2026-12-06

Supplied with C28 "as inspiration for case designs, component arrangements, silhouettes and visual
progression. Do not attempt to reproduce them photorealistically; reinterpret them through our
established artistic style." **Subject** references, numbered in the order supplied (not one per tier): `ref-01` beige office tower,
`ref-02` black mesh tower, `ref-03` black hex-front tower, `ref-04` white cube with a striped
front, `ref-05` black tower with a green emblem, `ref-06` silver grille with handles, `ref-07`
white glass with blue fans, `ref-08` black angular with purple fans, `ref-09` skull showpiece.

What to take: the ladder itself (pale and boxy, then black with one accent, then glass and light);
moulded bezels and drive bays for the old machines; mesh, honeycomb and slanted vents, cut corners
and handles for the middle; windows, fan walls, lit memory and cooling loops for the top. What I
did not take: any maker's emblem (a plain diamond stands in), the skull (a crowned, gold-trimmed
case stands in), photographic detail and real proportions.

## Baseline

The approved baseline for new work is the framework as consolidated on 2026-12-06 with the
benchmark `gaming-pc-hs-v3` ("This is our new approved baseline", C33): ART_STYLE section 3a,
the skill's `roblox-styles.md`, `BENCHMARK.md`. The desk set below was the baseline before it
and remains the version of the desk family to refine; its assets stay as they are.

### the desk set, second pass ("Desk V2") — the baseline from 2026-12-05 to 2026-12-06 (git tag `baseline/desk-v2`)

"Having reviewed the different iterations, I believe Desk V2 is the strongest version
artistically. Let's revert to Desk V2 and use that as our baseline for further development."
"The objective is to refine what already works, not reinvent it." (C23) The version to refine,
one improvement at a time; not declared finished. Its texturing, with the PC's, is liked as it
is: "I am a big fan of the texturing style used in desk v2 and pc v5." (C25)

The first pass (`renders/desk-set/v1-family-viewport.png`) was "a strong result overall" but
"too soft, rounded or over-smoothed" in places (C19); kept as `desk_set_v1.py`,
`assets/blender/desk-set-v1.blend`, `assets/roblox-ready/<slug>-v1/`.

Second pass: every chamfer a crisp facet across all ten assets; new keyboard, mouse and
chair. Captures `renders/desk-set/v2-*.png`; review `renders/desk-set/review.md`; scene
`assets/blender/desk-set-v2.blend`; exports `assets/roblox-ready/<slug>/` (the chair's as
`gaming-chair-v2/`).

The one asset changed since the baseline is the chair: its third version (C26) is approved
(C27) and listed under "Approved benchmarks" above. Every other asset is as in Desk V2.

### the asset lineup — awaiting a verdict — 2026-12-05

The second composition asked for in C26: all ten assets in one row in front of the desk scene,
as view-only twins (`JamNova_lineup`). The user has not judged it. Captures
`renders/desk-set/v3-lineup-viewport.png`, `v3-lineup-right-viewport.png`,
`v3-scene-and-lineup-viewport.png`. Scene with both compositions: `assets/blender/desk-set.blend`.

## Awaiting verdict

(The asset lineup, under "Baseline" above, is also still unjudged.)

### The ten desk setups, revised — `renders/desk-tiers-v2/` — built 2026-12-07 — APPROVED (C45: "im a fan")

Asked for by C44. The first collection is kept as judged; the revision stands beside it as 18 new
`-v2` assets (seven desks, nine mice, tier 9's keyboard and mat), everything else reused. Tiers 1,
4 and 8 keep their desks. Tier 2 in pine and walnut; tier 3 a heavier gaming frame; tier 5 a
broadcast desk under a lighting rig; tier 6 a studio production desk; tier 7's return fitted out;
tier 9 a hovering reactor desk; tier 10 an obsidian outcrop with lava channels, falls and pools.
Every mouse at the approved mouse's hand-set size (0.581 x 0.903 x 0.336 studs, object scale 0.7483
in the approved scene), verified from Blender: all within 0.85-1.05 of it. 48,024 triangles new,
112,318 for the ten setups, counts read from Blender. Passed my gate (coplanar 0 at the origin, one
position-dependent report in the lineup; supports; export check explained for one). Review, mouse
table, nine weaknesses, readings, what is unchecked: `renders/desk-tiers-v2/review.md`. Captures:
`before-after-true-scale-viewport.png`, `lineup-true-scale-viewport.png`,
`lineup-perspective-viewport.png`, `tier-NN-inspection-viewport.png`,
`mice-true-scale-viewport.png`. Source `pipeline/blender/builds/desk_tiers_v2.py` (imports
`desk_tiers.py` read-only); scene `assets/blender/desk-tiers-v2.blend`. The export of
`mouse-v4` stays as it is (the user, 2026-12-07: "the current size is fine.").

### The ten desk setups, first collection — `renders/desk-tiers/` — built 2026-12-07 — judged 2026-12-07 (C44): style good, designs to be revised; kept for comparison

Asked for by C43: nine new setups beside the approved desk setup, which is tier 4 unchanged.
Starter, student, modern gaming, (approved), streamer, creator, elite battlestation (an L),
luxury (walnut and gold), cyber (hexagonal ring legs, cyan to violet), inferno (obsidian slab on
basalt columns, lava). 56 new assets, each its own model: `desk-tier-NN`, `monitor-tier-NN`
(`-b`, `-l`, `-r`), `keyboard-tier-NN`, `mouse-tier-NN`, `mousemat-tier-NN`; 86,596 triangles
(99,176 with tier 4), counts read from Blender. Passed my gate (coplanar 0 at the origin, one
position-dependent report in the lineup; every asset rests on its support; export checks
explained for three). Review, per-asset table, nine weaknesses, readings, what is unchecked:
`renders/desk-tiers/review.md`. Captures: `lineup-true-scale-viewport.png`,
`lineup-one-frame-viewport.png`, `tier-NN-inspection-viewport.png`,
`keyboards-mice-true-scale-viewport.png`, `gameplay-distance-viewport.png` (a stand-in).
Source `pipeline/blender/builds/desk_tiers.py` with `desk_tiers_parts.py`,
`desk_tiers_layout.py`, `desk_tiers_atlas.py`; scene `assets/blender/desk-tiers.blend`.

### Desk setup, fourth version (the third polished) — `renders/desk-setup-v4/` — built 2026-12-06 — APPROVED (C43)

"I am very happy with the latest desk setup. Consider this version approved and use it as the
primary quality and stylistic benchmark for your next task." Not to be edited; tier 4 of the ten
desk setups. (Kept in this section until the index is next reorganised.)

The polish pass C42 asked for, nothing redesigned: both monitor screens are one painted graphic
each instead of built marks; the mouse is rebuilt on the Desk V2 mouse's form at the third
version's size (side buttons, wheel area, base and outline reworked); desk and keyboard unchanged.
Five assets: `gaming-desk-v4`, `monitor-v4`, `monitor-side-v4`, `keyboard-v4`, `mouse-v4`. Review,
weaknesses and what is unconfirmed: `renders/desk-setup-v4/review.md`. Source
`pipeline/blender/builds/desk_setup_v4.py` (imports the third version read-only); scene
`assets/blender/desk-setup-v4.blend` (the third version and the four originals stand beside it).

### Desk setup, third version — `renders/desk-setup-v3/` — built 2026-12-06 — JUDGED (C42): very close, not approved; kept

"This iteration is already very close… I want a focused refinement pass only." Verdict in full:
`renders/desk-setup-v3/feedback-2026-12-06.md`. Followed by the fourth version.

Brief C41 (in full: `renders/desk-setup-v3/brief-2026-12-06.md`): the Desk V2 desk, monitor,
keyboard and mouse drawn again in the approved hard-surface style, beside the originals. Five
assets: `gaming-desk-v3`, `monitor-v3`, `monitor-side-v3`, `keyboard-v3`, `mouse-v3`. Review,
weaknesses and what is unconfirmed: `renders/desk-setup-v3/review.md`. Source
`pipeline/blender/builds/desk_setup_v3.py`; scene `assets/blender/desk-setup-v3.blend` (copies of
the four originals stand beside the new set). Proves nothing until the user judges it, and by
C41 nothing from it enters the rules before then.

### Form studies: modelled forms beside the kit — `renders/form-studies/` — built 2026-12-07 — judged (C49): promising technique, looks below the approved standard; kept as judged

An experiment asked for by C48 (four modelling references in `user/modelling-methodology/`, used
for method, not look): "Our current assets frequently look like assemblies of individual shapes
rather than properly modelled forms." A new module, `pipeline/blender/jamnova_forms.py` (surfaces
from edge loops and sections, sculpting of one surface, inset/extrude/bridge, boolean union with
a filleted seam, held-edge subdivision, a draped layer), and four study pieces each built twice,
assembled as now and modelled, same size and palette (`pipeline/blender/builds/form_studies.py`):
a skull (2,216 triangles in 21 shells → 1,768 in 2), icing (932 → 1,718), a boss on a plate
(668 → 976), a casing (428 → 1,912). Counts read from Blender. All eight closed, coplanar 0; the
four modelled ones passed the export check. Not game assets and not in any collection. Review,
technique table, costs, weaknesses, readings, what is unchecked: `renders/form-studies/review.md`.
Captures (lit solid viewport, each with wireframe): `overview-modelled-forms-viewport.png`,
`<study>-assembled-vs-modelled-viewport.png` and a second view of each. Scene
`assets/blender/form-studies.blend`. The kit, the rules, the benchmark notes and the lessons are
unchanged, and no approved or judged asset was touched.

### Artistic and technical research — `investigation-2026-12-07/` — written 2026-12-07 — findings awaiting review

Asked for by C54 (`investigation-2026-12-07/request-2026-12-07.md`, word for word), which stopped
asset production: "For now, I want you to study, analyse, investigate and document your findings.
We will review the findings together before deciding how to proceed." No asset built and nothing
adopted. `investigation-2026-12-07/investigation.md`: a catalogue of the references (five new
packs read mesh by mesh, 1,391 models; the approved families; the earlier Roblox references; the
chest image supplied with the request), examples of what the successful work does, why the
approved assets work and why the camera experiments did not, what coherent construction is, our
capabilities and limits, five construction routes with two probes (reduce, unwrap and bake; an
organic form built dense first), the six questions about the framework answered, eleven
recommendations for discussion and seven questions for the user. Figures in `img/` (viewport
captures; figures 8, 9, 10 and 13 show a pack whose licence forbids redistribution, so they stay
out of any public repository). Data and tools in `data/` and `tools/` (research tools only, not
part of the pipeline). The packs are in `assets/reference/packs/` (git-ignored). New user
reference: `user/investigation-2026-12-07/ref-01-chest-and-machine.webp`. Not a rule: the kit,
its defaults, the rules, the benchmark notes and the lessons are unchanged, and no approved or
judged asset was touched.

### Why the weaknesses recur, and a draft method — `modelling-method/` — written 2026-12-07 — draft, awaiting review

Asked for by C50 (`renders/camera-tiers-v6/feedback-2026-12-07.md`): "investigate why these
weaknesses keep occurring and develop reusable modelling techniques and decision-making
principles to address them. Do not globally change our existing geometry, smoothing or bevel
defaults." No asset built. `modelling-method/findings.md`: six causes found in the records and
the code (a verdict on one thing turned into a setting for everything; the four controls tied
together in helpers; thickness as a multiplier; a kit tuned on machines used on bone and icing;
references read for features; new work judged against the last version), an audit of 21
approved and recent assets (`audit-2026-12-07.json`, read from Blender), seven principles, the
steps for every asset, starting points for eight kinds of component, the method tried on the
sixth-version cameras, weaknesses. Tools: `pipeline/blender/jamnova_method.py` (the seven
questions as a brief per component; measurement per component) and `forms.seam`; worked example
`pipeline/blender/builds/camera_tiers_v6_briefs.py`. Not a rule: the kit, its defaults, the
rules, the benchmark notes and the lessons are unchanged.

### Three conventional cameras, a study of shape (eighth version) — `renders/camera-tiers-v8/` — built 2026-12-07 — awaiting verdict

Asked for by C53 (`renders/camera-tiers-v8/feedback-2026-12-07.md`), which replaced C52
(`renders/camera-tiers-v7/feedback-2026-12-07.md`) before anything built to C52 was shown: "Abandon
the previous themed concepts entirely. ... create a progression of conventional photography and
cinema cameras with considerably more expressive, exaggerated and appealing proportions. The focus
is shape design, not thematic decoration or geometric complexity." Three new `-v8` assets drawn from
nothing, cameras only: a cheap consumer camera (tier 1: a pillow body sloping away from a fat grip,
a megaphone lens, a mushroom shutter button), a photography camera (tier 5: a body that is all grip
at one end and droops at the other, a top plate rising into a raked prism, one lens mesh pinched to
a waist and flared into a petal hood) and a professional cinema camera (tier 10: a faceted wedge
leaning forward, a magazine of two unequal reels as one form, a lens that opens into a browed matte
box in one surface, a finder sweeping back into an outsized eyecup). Three new palettes by the
established atlas method. Triangles (read from Blender): 2,538 / 6,178 / 2,440. Passed my gate (open
edges 0, coplanar 0, floating 0, export check for all three). Review with the shape language,
comparison with the approved third version, weaknesses, readings, what is unchecked:
`renders/camera-tiers-v8/review.md`. Captures (lit solid viewport): `lineup-one-scale-viewport.png`,
`approved-third-vs-eighth-viewport.png`, `tier-NN-inspection-viewport.png`,
`wireframes-viewport.png`. Source `pipeline/blender/builds/camera_tiers_v8.py`, palettes
`pipeline/blender/builds/camera_tiers_v8_atlas.py`; scene `assets/blender/camera-tiers-v8.blend`.
No rule, kit default, benchmark note or lesson changed (C53: "do not permanently modify our
artistic framework yet"). The other seven cameras wait for the verdict on these.

### The skull and chocolate cameras, seventh version — `renders/camera-tiers-v7/` — built 2026-12-07 — awaiting verdict

Asked for by C51 (`modelling-method/feedback-2026-12-07.md`): "Proceed with applying the proposed
methodology to the skull and chocolate cameras as a seventh version. Compare the results against
both the previous versions and our approved artistic benchmarks. I want to see genuinely improved
complete assets, not merely evidence that the new methodology has been followed correctly." Four
new `-v7` assets beside the sixth and fifth versions, which are kept: the skull camera (tier 7),
the chocolate camera (tier 6) and both supports. Skull: a full upper row of teeth biting the
lens, a larger nose, a heavier brow, a cheek bar with an opening under it, three nicks pressed
into the bone, a deeper jaw, bones (handle and support legs) each modelled as one surface,
thicker reels. Chocolate: thicker icing with uneven runs, a tidy three-ring piped cream with the
cherry seated, a curved stalk, a chocolate drizzle, a thicker hood, thicker melt and glaze on the
support. Hard-surface parts keep the fifth version's designs and kit construction. Triangles
(read from Blender): chocolate camera 8,430 (sixth 7,508, fifth 4,866, approved third 6,084),
skull camera 11,596 (11,292, 9,128, 4,700), chocolate support 4,090 (3,962, 2,360), skull support
2,004 (fifth 3,072). Passed my gate (open edges 0, coplanar 0 at the origin and assembled, export
check for all four). Review with what changed part by part, the comparison with the approved
benchmark PC and third-version cameras, proportionate briefs, measurement questions stated as
prompts, weaknesses, readings, what is unchecked: `renders/camera-tiers-v7/review.md`. Captures
(lit solid viewport): `tier-NN-versions-viewport.png`,
`tier-07-front-fifth-sixth-seventh-viewport.png`,
`tier-06-show-side-fifth-sixth-seventh-viewport.png`, `tier-NN-on-support-viewport.png`,
`against-approved-benchmarks-viewport.png`, `tier-NN-inspection-viewport.png`,
`wireframes-viewport.png`. Source `pipeline/blender/builds/camera_tiers_v7.py`; scene
`assets/blender/camera-tiers-v7.blend`. The method stays a draft: no rule, kit default, benchmark
note or lesson changed (C51: "Do not permanently adopt the methodology or modify our established
defaults until we have evaluated the results").

### The skull and chocolate cameras, sixth version — `renders/camera-tiers-v6/` — built 2026-12-07 — awaiting verdict

Asked for by C49 (`renders/form-studies/feedback-2026-12-07.md`; four more references in
`user/modelling-methodology/`, 05 to 08): "apply these techniques to the actual skull and
chocolate cameras. I want to evaluate complete assets rather than further isolated technical
demonstrations." Three new `-v6` assets beside the fifth version, which is kept: the skull camera
(tier 7), the chocolate camera (tier 6) and the chocolate support. The technique is chosen form by
form: the skull is one surface warped to a drawn side profile with drawn socket and nose outlines,
its teeth and jawbone separate pieces fitted to it; the icing, the support's melt and the
doughnut's glaze are poured layers with a rounded shoulder, a bead lip and drop-ended drips; the
cream is one piped rope. Chassis, lens, hood, reels, bar, wafer and legs stay kit construction, as
in the fifth version. The skull's support is the fifth version's, unchanged. Triangles (read from
Blender): chocolate camera 7,508 (fifth 4,866), skull camera 11,292 (fifth 9,128), chocolate
support 3,962 (fifth 2,360). Passed my gate (open edges 0, coplanar 0 at the origin and assembled,
export check for all three). Review, what the references taught, technique by form, weaknesses,
readings, what is unchecked: `renders/camera-tiers-v6/review.md`. Captures (lit solid viewport):
`tier-06-fifth-vs-sixth-viewport.png`, `tier-07-fifth-vs-sixth-viewport.png`,
`tier-NN-on-support-fifth-vs-sixth-viewport.png`, `tier-NN-inspection-viewport.png`,
`support-06-fifth-vs-sixth-viewport.png`, `wireframes-viewport.png`. Source
`pipeline/blender/builds/camera_tiers_v6.py`; scene `assets/blender/camera-tiers-v6.blend`. No
rule, kit default, benchmark note or lesson changed (C49: "do not permanently modify the artistic
framework until we approve the results").

### The ten cameras, fifth version — `renders/camera-tiers-v5/` — built 2026-12-07 — awaiting verdict

The targeted improvement pass asked for by C47 (`renders/camera-tiers-v4/feedback-2026-12-07.md`).
Twenty new `-v5` assets beside the fourth collection, which is kept as judged. Tier 5 is replaced
by a Toxic Reactor (containment chambers of lit green fluid, copper pipes, bolted reinforced
panels, hazard yellow); tier 7 is rebuilt round a smooth modelled skull with the lens in its open
jaw; tier 10 and its crag are redrawn (plates two deep over lava, a stepped volcano, lava channels,
long curved horns, strata, claws). The other seven keep their designs and get the pass: finer
turned parts so curves shade round, softer two-step bevels on tiers 1, 2, 3 and 6 only, thicker
legs, handles, rails and trim. 74,026 triangles for the twenty (cameras 53,904, supports
20,122), read from Blender; the fourth collection was 52,086. Passed my gate (coplanar 0 at the
origin and assembled, floating parts 0, export check for all twenty). Review, sizes, weaknesses,
readings, what is unchecked: `renders/camera-tiers-v5/review.md`. Captures (lit solid viewport):
`lineup-true-scale-viewport.png`, `lineup-perspective-viewport.png`,
`tier-NN-inspection-viewport.png`, `fourth-vs-fifth-true-scale-tiers-01-05-viewport.png`,
`…-06-10-viewport.png`. Source `pipeline/blender/builds/camera_tiers_v5.py` and
`camera_tiers_v5_atlas.py`; scene `assets/blender/camera-tiers-v5.blend`. No rule, kit default,
benchmark note or lesson changed (C47: "do not permanently update our artistic framework until we
have reviewed the results").

### The ten cameras, fourth collection — `renders/camera-tiers-v4/` — built 2026-12-07 — judged good, a targeted pass asked for (C47); kept for comparison

Asked for by C46 (`renders/camera-tiers-v4/brief-2026-12-07.md`; concept images in
`user/camera-tiers-v4/`, used as direction). Twenty new `-v4` assets beside the three earlier
collections, which are kept untouched (the third is the approved one, C40): starter (disposable),
digital (compact), instant (cream and red), futuristic (white armour, cyan), water (see-through
chamber, coral), chocolate (layered bar, icing), skull (bone mask, reels), royal (lacquer, gold,
crown), cyber (armoured cinema camera, neon), inferno (obsidian plates over lava). Ten different
supports, from a plain tripod to a jointed walker and a rock crag. One painted atlas a tier;
displays painted. 52,086 triangles for the twenty (cameras 38,464, supports 13,622), read from
Blender. Passed my gate (coplanar 0 at the origin and assembled, floating parts 0, export check
for all twenty). Review, sizes, eleven weaknesses, readings, what is unchecked:
`renders/camera-tiers-v4/review.md`. Captures: `lineup-true-scale-viewport.png`,
`lineup-perspective-viewport.png`, `tier-NN-inspection-viewport.png`,
`third-vs-fourth-true-scale-tiers-01-05-viewport.png`, `…-06-10-viewport.png`. Source
`pipeline/blender/builds/camera_tiers_v4.py` and `camera_tiers_v4_atlas.py`; scene
`assets/blender/camera-tiers-v4.blend`. No rule, kit default, benchmark note or lesson changed
(C46: "Do not update the permanent artistic framework until we have reviewed the results.").

### Camera tiers and their stands, third version — `renders/camera-tiers-v3/` — built 2026-12-06 — the ten cameras APPROVED (C40)

"I approve all 10 cameras. Lets proceed." Not to be edited. (Kept in this section until the index
is next reorganised; the stands were shown with the cameras and not named.)

The second version's models with colour, materials and surfaces reworked to C39
(`camera-tier-01-v3` … `10-v3`, `camera-stand-01-v3` … `10-v3`): a dark body, one secondary and
one restrained accent per camera; rubber, satin barrel and bright rings told apart by value;
deeper, layered lens glass; screens that show framing guides, settings or a histogram; a few
seams and doors. No model reshaped; tier 3's colours kept. Passed my own gate (nothing coplanar
in the grid or at the origin; cameras inside the audit ranges; the stands carry the tube notes);
eight weaknesses listed in `renders/camera-tiers-v3/review.md`. Captures: second-versus-third
sheets close and at gameplay distance (scaled viewport captures, not Roblox), backs, stands.
Source `pipeline/blender/builds/camera_tiers_v3.py`; scene `assets/blender/camera-tiers-v3.blend`.
No lesson from it has been written into the rules yet (C38, C41).

### Camera tiers and their stands, second version — `renders/camera-tiers-v2/` — built 2026-12-06 — judged (C39), superseded, kept

Judged "improved geometrically, but they still feel visually flat"; tier 1 toy-like, the green
telephoto weak, tier 3's colours fine (the verdict in full:
`renders/camera-tiers-v2/feedback-2026-12-06.md`). The third version above is the answer to it.

The refinement asked for in C38: the same ten cameras (`camera-tier-01-v2` … `10-v2`) and stands
(`camera-stand-01-v2` … `10-v2`) with proportions pushed, a colour identity per tier (eight muted
swatches added to a new atlas), detail that belongs to each camera, three-level lens glass and
heavier stands in each camera's accent. Same approach and helpers; nothing approved changed.
Passed my own gate (nothing coplanar; cameras inside the audit ranges; the stands carry the tube
notes); eight weaknesses listed in `renders/camera-tiers-v2/review.md`. Captures: close
before-and-after sheets, backs, stands, and two gameplay-distance sheets (scaled viewport
captures, not Roblox). Source `pipeline/blender/builds/camera_tiers_v2.py`; scene
`assets/blender/camera-tiers-v2.blend`.

### Camera tiers and their stands, first build — `renders/camera-tiers/` — built 2026-12-06 — judged (C38), superseded, kept

Judged "good… particularly effective" at gameplay distance and "slightly too simplistic,
conservative and visually uninteresting" up close; to be refined, not remade (the verdict in
full: `renders/camera-tiers/feedback-2026-12-06.md`). The second version above is that refinement.

Ten cameras (`camera-tier-01` … `10`) and a stand for each (`camera-stand-01` … `10`), to C37, in
the approved approach (benchmark `gaming-pc-hs-v3`; the approved PC tiers' code reused). Passed my
own gate with exceptions written in `renders/camera-tiers/review.md` (camera 10 and the stands
sit outside some audit ranges; eight weaknesses listed). Captures:
`grid-cameras-on-stands-viewport.png`, `grid-backs-viewport.png`, `cameras-close-viewport.png`,
`stands-viewport.png`, `scene-grid-true-scale-viewport.png`. Source
`pipeline/blender/builds/camera_tiers.py`; scene `assets/blender/camera-tiers.blend`. Proves
nothing until the user judges it.

## Set aside (kept in git, tag `archive/style-experiments-2026-12-05`)

### `primary/` — seven style images, and the two speaker style studies — 2026-12-05

The user supplied seven images as "primary artistic references" (C20) and I built two style
studies and a texture painter towards them. After reviewing the iterations the user returned
to Desk V2 (C23). The images stay in `primary/` as the user's material; they are not a working
standard. The studies, the painter and the framework written for them are at the tag.

## Superseded

### the PC tiers — nine progression towers, first build — judged 2026-12-06: technically sound, too bubbly and toy-like; **to be rebuilt in the new style**

Built for C28: nine towers from an outdated beige office box (`pc-tier-01`) to a gold-crowned
showpiece (`pc-tier-09`), in V5's method (the moulded-toy approach) and at V5's scale, textured
on request from their own atlas. The user's verdict, given when they were presented: "I'm happy
with the technical quality of the assets you're producing, but I'm not entirely satisfied with
the artistic style… slightly too bubbly, rounded and toy-like" (C29). I recorded that as general
direction and left these as "awaiting a verdict"; the user corrected the record on the same
date: "already gave the verdict on the nine PC tiers last night as we changed the style to make
the new one", and "yes, they need to be updated to the new style" (C34). The rebuild is the
second build, approved 2026-12-06 (under "Approved benchmarks"). Use these as the example of the inflated failure across a family, and for what
the verdict did not fault (the ladder of concepts, one scale, a silhouette each); the standard
for the rebuild is the benchmark `gaming-pc-hs-v3` and `BENCHMARK.md`. Kept as built. Captures
`renders/pc-tiers/v1-*.png`; review `renders/pc-tiers/review.md` (concepts, figures, weaknesses,
assumptions); source `pipeline/blender/builds/pc_tiers.py`; scene `assets/blender/pc-tiers.blend`;
exports `assets/roblox-ready/pc-tier-0N/`.

### gaming PC, hard-surface test (`gaming-pc-hs`) — judged 2026-12-06: right direction, overcorrected

The first test of the reference study (C30): V5's subject in the dark hard-surface approach, sharp
and flat-coloured, 5,026 triangles. The user: "a step in the right direction… considerably more
appropriate for Roblox than the previous bubbly version, but… we've overcorrected somewhat and
sacrificed too much visual quality" (C31). Use it as the example of the stripped failure, and for
what it got right (planar big forms, the cut corner, calm planes). Captures
`renders/gaming-pc-hs/v1-*.png`; review `renders/gaming-pc-hs/review.md`; source
`pipeline/blender/builds/gaming_pc_hs.py`; exports `assets/roblox-ready/gaming-pc-hs/`. Kept as built.

### gaming PC, version 3 — 2026-12-04

Neutral grey, built to the refinement brief (C6–C11). No verdict; the user then asked for it
to be rebuilt with the reference models' techniques. Against those models it fell short in
five ways (`MODELS.md`, last section): straight extrusions, 45 % raw corners, multi-segment
bevels, 137 pieces of which 77 tiny, bare joints. Files: `assets/roblox-ready/gaming-pc-v3/`,
`assets/blender/gaming-pc-v3-edit.blend`, `pipeline/blender/builds/gaming_pc_v3.py`.

### `renders/gaming-pc/gaming-pc-v2-qa.png` — gaming PC, version 2 — 2026-12-04

Passed my own gate; the user then asked for a refinement pass rather than approving it. What
they asked to change is the lesson (LESSONS L-018): the single 0.12 chamfer was far too small,
the roof fan rims stood proud, the interior was sparse, and the dashes round the window were
"disconnected decorative rectangles". What survived into v3: the silhouette, the proportions,
the 45-degree screen corner, fans on the roof. Files: `assets/roblox-ready/gaming-pc-v2/`,
`assets/blender/gaming-pc-v2-edit.blend`, `pipeline/blender/builds/gaming_pc_v2.py`.

### `renders/gaming-pc/gaming-pc-v1-qa.png` — gaming PC, version 1 — 2026-12-04

Presented to the user without a critical review; no verdict was given, and my own review then
failed it. Kept as the "generic low-poly" example:

- Dark box from the gameplay camera: nothing on the roof.
- Plain block silhouette.
- Milky glass hiding a dark-on-dark interior.
- Dots, slats and lines too small to survive distance (see the moiré in the distance tile).
- Flat stickers for every exterior detail.

The deliverables are archived in `assets/roblox-ready/gaming-pc-v1/` in case the user prefers
it; its build script was overwritten (LESSONS L-009).
