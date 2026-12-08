# The skull and chocolate cameras, sixth version — review

Status: **no verdict of its own; treated as an unsuccessful experiment (art/REFERENCES.md)** · built 2026-12-07 · asked for by C49 (in full in `art/archive/framework-until-2026-12-07/ART_STYLE.md`
and `renders/form-studies/feedback-2026-12-07.md`):
"After studying the references, apply these techniques to the actual skull and chocolate cameras.
I want to evaluate complete assets rather than further isolated technical demonstrations.
Preserve our existing versions and do not permanently modify the artistic framework until we
approve the results."

Three new assets beside the fifth version, which is kept and was only read:
`camera-tier-07-v6` (skull), `camera-tier-06-v6` (chocolate), `camera-stand-06-v6` (the chocolate
support). The skull camera stands on the fifth version's support, unchanged. Nothing here is a
rule: the kit (`jamnova_kit.py`) has no diff, and no rule, kit default, benchmark note or lesson
was changed. The form studies are kept as judged and still build to the same triangle counts
with the extended module (checked).

## What the references taught

The four new references are in `art/references/user/modelling-methodology/` (05 to 08). They were
used for method; palettes and proportions are JamNova's.

- **The two skulls.** The silhouette is decided first and it is not a ball: a long cranium, a
  flat face, a muzzle that steps forward, a brow that overhangs. Sockets are large, angled
  shapes with a rim, not round holes. Teeth are separate blocks set against the bone. The jaw is
  a bar with a tall plate rising to the hinge. Planes meet at soft but definite ridges (brow,
  cheek arch); only the hollows are deep.
- **The doughnuts.** A poured layer has thickness: it rounds over at the top, ends in a rolled
  lip, and its hem wanders. A drip is a narrow run with a heavier drop at its end, not a tab.
- **The security camera.** Hard-surface parts stay planar with wide bevels, cut lines and
  bolted detail. Roundness is not what makes it look modelled; that is the approved method
  already, so those parts are left to the kit.

## Which technique for which form

C49: "choose the appropriate modelling technique for each individual form … Do not enforce these
techniques universally."

| Form | Fifth version | Sixth version | Why |
|---|---|---|---|
| Skull | a smooth ball with features set in | one surface warped to a drawn side profile; socket and nose outlines drawn and sunk into it with creased rims; brow, cheekbone and arch raised in it; one level of subdivision | anatomy and silhouette were the complaint |
| Teeth | pulled out of the bone | separate tapered pieces fitted to the surface by ray casts | separate things read better separate (both references) |
| Jawbone | a box bar | one section swept along a path: deep side bar, rising plates to the hinges, a lower chin | the reference jaw shape |
| Icing, support melt | slab with plates hung under it | one poured layer: rounded shoulder, wavy hem, bead lip, drips ending in drops | "more natural curvature, thickness and rounded transitions" |
| Cream | stacked discs | one rope piped up a shrinking spiral | reads as piped cream |
| Doughnut and glaze | a turned ring with a flat pink band | a round ring with glaze poured over it, hems beaded | the doughnut reference |
| Chassis, lens, hood, reels, magazine, strap, bar segments, wafer, legs | kit | kit, unchanged in design | the approved method; "do not interpret continuous geometry as a requirement to make everything rounded" |

## The assets

Triangle counts are read from Blender (evaluated meshes), not estimated. Sizes in studs.

| Asset | Triangles | Fifth version | Objects | Size (x × y × z) |
|---|---|---|---|---|
| `camera-tier-06-v6` chocolate | 7,508 | 4,866 | 27 | 2.52 × 1.58 × 2.07 |
| `camera-tier-07-v6` skull | 11,292 | 9,128 | 29 | 2.55 × 1.68 × 2.64 |
| `camera-stand-06-v6` chocolate support | 3,962 | 2,360 | 9 | 1.86 × 1.96 × 2.48 |
| `camera-stand-07-v5` (kept, not rebuilt) | 3,072 | 3,072 | | |

Largest parts: icing 3,210 and cream 496 (chocolate); skull 2,832, teeth 1,248, spine 940,
reels 880 (skull).

Captures (lit solid viewport, textures shown; no renders, by standing instruction):

- Fifth against sixth, cameras alone: `tier-07-fifth-vs-sixth-viewport.png`,
  `tier-06-fifth-vs-sixth-viewport.png`
- On their supports: `tier-07-on-support-fifth-vs-sixth-viewport.png`,
  `tier-06-on-support-fifth-vs-sixth-viewport.png`
- Four views of each sixth-version camera: `tier-07-inspection-viewport.png`,
  `tier-06-inspection-viewport.png`
- The chocolate support: `support-06-fifth-vs-sixth-viewport.png`
- Wireframes: `wireframes-viewport.png`

## Checks

- Closed surfaces: 0 open edges on all three.
- Z-fighting: `kit.coplanar` reports 0 with each asset at the origin and 0 for each
  camera-on-support pair placed at the origin. (Checked at the origin because the check gives
  false finds far from it; the one it gave there, glaze against doughnut, measured about 0.035
  studs apart.)
- Floating parts: 0. Camera and support touch face to face by design.
- Export: all three through the normal path (`common.export_raw` → `jamnova prep
  --source-units studs --keep-parts --keep-normals --no-preview` → `scripts/check_glb.py`):
  `roblox_ready` true, no warnings, triangles in = out, 0 mismatched plane buckets, largest
  vertex-normal drift 0.46°. Files in `assets/roblox-ready/<slug>/`.
- Source `pipeline/blender/builds/camera_tiers_v6.py`; scene
  `assets/blender/camera-tiers-v6.blend` (the sixth versions, with the fifth beside them for
  comparison only).

## Weaknesses

1. **The skull is cleaner but plainer.** The fifth version's bone chips and brow plates are
   gone and nothing replaced them, so the cranium is a large blank area, most of all from the
   side. It may want cracks, sutures or a painted detail to carry the tier.
2. **The nose is small and the upper front teeth are missing.** The lens passes through the
   mouth, so there are upper teeth only at the sides, and the nose sits just above the lens
   ring. From the front the face is sockets, a small nose and the lens.
3. **The brow is softer than the planar reference.** There is an overhang and angled sockets,
   but the faceted, carved quality of the second skull reference is not there; one level of
   subdivision rounds it off.
4. **Cost.** Chocolate camera +54%, skull camera +24%, chocolate support +68% against the fifth
   version. The icing alone is 3,210 triangles. I did not look for savings before showing it.
5. **The cream swirl leans** and its coils are loose at the bottom; it reads as cream but is
   not as tidy as the fifth version's stack from every angle.
6. **The skull's support was not redrawn** and the hard-surface parts of both cameras are the
   fifth version's designs. "More sophisticated hard-surface construction" from the C49 list is
   not shown on these two; nothing on them asked for it more than the organic forms did.
7. **The drips are regular.** Lengths and widths vary, but they are evenly spread round the
   cake and all hang straight; the reference glaze is lazier and less even.

## Readings (mine, not the user's words)

- "Apply these techniques to the actual skull and chocolate cameras" → tier 7 and tier 6 as a
  sixth version beside the fifth, plus the chocolate support, since its doughnut and melt are
  the same kind of form. The other eight tiers are untouched.
- "Preserve our existing versions" → the fifth version, the form studies and every earlier
  version are kept and not edited; `camera_tiers_v5.py` is imported read-only.
- "Use them where they produce a better result" → only the organic forms were remodelled.
- "Our approved PCs, desks and cameras remain the artistic benchmark" → the comparison shown is
  against the fifth version of the same camera, because that is what these replace; whether
  they reach the approved benchmark is the user's judgement.

## Not checked

- Not seen in Roblox Studio (not opened, by standing instruction).
- Lit viewport captures only; no renders.
- Not compared side by side with the approved third-version cameras in one capture.
- Nothing is committed.
