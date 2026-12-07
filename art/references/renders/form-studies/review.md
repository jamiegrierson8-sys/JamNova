# Form studies — modelled forms beside the kit — review

Status: **judged (C49): promising technically, not at the standard of the approved assets aesthetically; kept as judged, not edited** · built 2026-12-07 · asked for by C48 (in full in `art/ART_STYLE.md`):
"Our current assets frequently look like assemblies of individual shapes rather than properly
modelled forms. I want you to expand your modelling capabilities beyond primitive-based
construction."

Nothing here is a rule. This is an experiment: a new module of techniques
(`pipeline/blender/jamnova_forms.py`) and four study pieces that show them
(`pipeline/blender/builds/form_studies.py`). The kit (`jamnova_kit.py`) is unchanged (no diff), no
rule, kit default, benchmark note or lesson was changed, and no approved or judged asset, script
or export was touched. The fifth camera version is still awaiting its own verdict and was only
read (its helpers and atlases supply the "as now" versions and the paint).

The four references are filed in `art/references/user/modelling-methodology/` and were used for
method only: every study is in a JamNova tier palette, at JamNova proportions.

## What was made

Each subject was built twice, same size, same palette, side by side:

- **assembled** — the way the collections are made now: kit primitives pushed into each other.
- **modelled** — with the new module: one surface per physical part, features made out of it.

| Study (reference it answers) | Assembled: triangles / objects / separate shells | Modelled: triangles / objects / separate shells | Quads in the modelled version |
|---|---|---|---|
| Skull (the skull: anatomy in one mesh) | 2,216 / 6 / 21 | 1,768 / 2 / 2 | 878 of 890 faces |
| Icing (the cake: drips part of the icing) | 932 / 4 / 7 | 1,718 / 3 / 3 | 736 of 982 |
| Boss on a plate (the boss blending into its plate) | 668 / 5 / 5 | 976 / 3 / 3 | 408 of 568 |
| Casing (the shaped casing with vents and panels) | 428 / 6 / 10 | 1,912 / 3 / 3 | 896 of 1,016 |

Triangle counts are read from Blender (evaluated meshes), not estimated. "Separate shells" is the
number of unconnected closed pieces: the measure of how much of an asset is things set on things.
The parts left separate in the modelled versions are physically separate things (C48: "Separate
meshes remain appropriate for naturally separate physical components"): the lower jaw; the lens
barrel and glass; the hood and the grip; the cake and its filling under the icing.

Captures (lit solid viewport, textures shown, each with its wireframe; no renders, by standing
instruction):

- All four modelled studies with their wireframes: `overview-modelled-forms-viewport.png`
- Skull: `skull-assembled-vs-modelled-viewport.png`, `skull-front-assembled-vs-modelled-viewport.png`
- Icing: `icing-assembled-vs-modelled-viewport.png`, `icing-side-assembled-vs-modelled-viewport.png`
- Boss: `boss-assembled-vs-modelled-viewport.png`, `boss-close-assembled-vs-modelled-viewport.png`
- Casing: `casing-assembled-vs-modelled-viewport.png`, `casing-far-side-assembled-vs-modelled-viewport.png`

## The techniques, against the list in C48

Every function returns a mesh that goes into the kit's `Piece.of(...)`, so a modelled form is
painted, built, checked and exported exactly as a kit part is.

| Asked for | In the module | Shown on |
|---|---|---|
| Custom vertex and face generation | `loops` (a surface through rings of points, poles and caps), `quad_ball` (an all-quad ball), `drape` | skull, icing |
| Connected edge loops | `loops`, `sweep` (a section carried along a path), `slice` (adds a loop where a feature must start and stop) | jaw, casing |
| Profile-based mesh construction | `shell` (a form through cross-sections that change size and roundness), `superellipse`, `resample` | casing body, hood |
| Extrusion, inset and bridging | `recess` (inset a patch, push it in or out, wall and floor stay in the surface), `to_circle`, `tunnel` (two holes joined through a form) | eye sockets, nose, teeth, vents, panel, band, hood |
| Boolean unions with topology cleanup | `weld` (exact union, leftovers dissolved, doubles merged, the seam found and turned into a fillet) | boss |
| Subdivision and controlled smoothing | `subdivide` (Catmull-Clark with held edges), `relax` (smoothing of chosen vertices only) | grip |
| Organic construction, continuous transitions | `sculpt` with `bulge` and `ridge`, `warp`, `drape` and `drips` | skull, icing |
| (support) | `region` (pick faces by where they are), `tagger` (paint a feature by what it is), `respace` | all |

What each study shows:

- **Skull.** One all-quad ball shaped into a cranium and face; brow, cheekbones, the hollows under
  them and the temples are raised and sunk in that one surface; eye sockets and nose are patches
  of it made round, inset and pushed in; the upper teeth are faces of its jaw line pulled down.
  The lower jaw is one section swept round a path with its teeth pulled out of its top. 2 shells
  where the assembled version has 21, and 448 fewer triangles.
- **Icing.** The whole layer is one surface: a level top, a rounded shoulder, a skirt whose every
  column runs to its own length, a rounded hem tucked into the cake. A drip is a longer stretch
  of the hem, not a plate hung under a slab. `drape` works over any outline, so the same call
  does glaze, lava, slime or snow.
- **Boss.** The lens mount and the grip are fused into the plate and the seam is turned into a
  fillet (0.22 and 0.12 authored units), so they grow out of the body. The barrel and glass stay
  separate because they are separate parts.
- **Casing.** One shell lofted through eight sections (a wedge, taller behind, ends drawn in),
  then worked into: four vents and a side panel sunk into it, a band raised out of a loop of its
  own faces. The hood is one flared surface with a tunnel through it. The grip is an eight-corner
  cage subdivided twice with its back edges held. Corners are kept tight so it stays in the
  hard-surface style (C47: "We are not trying to return to excessively bubbly geometry").

## Checks

- Triangles: read from Blender per object (table above).
- Closed surfaces: 0 open or non-manifold edges on all eight studies.
- Z-fighting: `kit.coplanar` reports 0 on all eight (the first pass found five on the "as now"
  icing and casing and one shared by both icing versions; all were in the comparison set-up and
  were moved apart).
- Export: the four modelled studies went through the normal path (`common.export_raw` →
  `jamnova prep --source-units studs --keep-parts --keep-normals --no-preview` →
  `scripts/check_glb.py`). All four: triangles in = out, 0 mismatched plane buckets, largest
  vertex-normal drift 0.21°, `roblox_ready` true, no warnings. Files:
  `assets/roblox-ready/form-study-<name>-modelled/`.
- Scene: `assets/blender/form-studies.blend` (all eight, side by side).

## Weaknesses

1. **Cost.** The modelled casing is 4.5 times the assembled one (1,912 against 428) and the
   icing nearly twice (1,718 against 932). Loops run right round the form even when the feature
   is on one face: the vent cuts also divide the sides and underside. On flat hard-surface
   bodies that is a lot of triangles for a small visible gain. The skull is the opposite case:
   cheaper and better.
2. **The boss is not clean quad topology.** A boolean leaves the flat faces as fans of long
   triangles round the fillet. They are flat, so they shade and export correctly, but it is not
   the quad flow of the reference, and it would not subdivide well.
3. **The icing top** is a single 88-sided flat face, triangulated into long slivers. Cheap and
   flat, but untidy in wireframe; a gridded top would cost about 800 more triangles. The drips
   also read as broad scallops rather than the narrow runs of the reference.
4. **The skull is a study, not a finished design.** The sockets are 12-sided and read slightly
   angular up close; the upper teeth are small and mostly hidden behind the lower row from the
   front; from the front the lower jaw reads as a hoop because its rising ends are thin that way;
   there is no cheek arch.
5. **`slice` and `recess` are fragile together.** A loop cut a hair from an existing loop leaves
   slivers and the inset then throws faces out of the form (this happened on the casing; fixed by
   moving the cuts). The caller has to choose cut positions; there is no guard yet.
6. **The casing's softness is a style call.** Its corners are rounder than the hard-surface
   benchmark PCs and the subdivided grip is a soft pad. I kept it tight, but whether this much
   roundness is JamNova is the user's judgement, not mine.
7. **Slower to author and less tested.** Features are placed by position tests, which need care;
   the module has four studies behind it and no self-test of its own.

## Where it would apply (proposals only, nothing done)

- Skull camera (tier 7): the skull housing as one sculpted surface with real sockets and teeth.
- Chocolate, toxic and inferno cameras (tiers 6, 5, 10): icing, ooze and lava as `drape` layers.
- Lens mounts, grips and handle roots on every camera and PC: `weld` instead of pushed-in parts.
- Vents, panels and ports on PCs and casings: `recess` into the case instead of boxes set on it,
  used where the body is already curved or the feature is a hero detail (see weakness 1).

## Readings (mine, not the user's words)

- "Expand your modelling capabilities" → a module beside the kit, not a change to the kit, since
  C47's hold on the framework still stands until results are reviewed.
- "Investigate and experiment" → study pieces, not a rework of any camera. The fifth camera
  version is awaiting its verdict and was left alone.
- "Do not simply join intersecting primitives into a single Blender object" → every modelled
  study is measured by closed shells, not by object count.
- "Retain our established JamNova artistic style" → tier palettes, chunky proportions, tight
  corners on the casing; nothing was taken from the references' look.

## Not checked

- Not seen in Roblox Studio (not opened, by standing instruction).
- Not tried on a real collection asset; costs on a full camera are unknown.
- Lit viewport captures only; no renders.
- Nothing is committed.
