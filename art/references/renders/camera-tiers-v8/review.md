# Three conventional cameras, a study of shape (eighth version) — review

Status: **no verdict of its own; treated as an unsuccessful experiment (art/REFERENCES.md)** · built 2026-12-07 · asked for by C53 (in full in `art/archive/framework-until-2026-12-07/ART_STYLE.md` and
`feedback-2026-12-07.md` in this folder):
"I want to completely restart the camera collection from a creative design perspective. Abandon the
previous themed concepts entirely. ... create a progression of conventional photography and cinema
cameras with considerably more expressive, exaggerated and appealing proportions. The focus is shape
design, not thematic decoration or geometric complexity. ... I want to evaluate the underlying shape
language before generating the remaining seven."

Three new assets, drawn from nothing: `camera-tier-01-v8` (a cheap consumer camera),
`camera-tier-05-v8` (a sophisticated photography camera), `camera-tier-10-v8` (an extravagant
professional cinema camera). Every earlier version is kept and was not edited. No shape function is
taken from an earlier camera file; what is shared is the asset container, the frames, the atlas
method and the kit's lathe. Nothing here is a rule: the kit (`jamnova_kit.py`) has no diff, and no
rule, kit default, benchmark note or lesson was changed.

C53 replaced C52, sent a little earlier the same day. Two themed drafts begun under C52 (a
chocolate camera and an inferno camera) were set aside unshown; they are not in the files or the
scene.

## The shape language

Each camera is a handful of forms, each one mesh. Three ideas run through all three:

1. **The lens is a cone, and it is too big.** None has a straight barrel. Each opens towards the
   front, is tipped up a few degrees, and is the largest thing in the silhouette.
2. **Nothing is level and nothing is square.** Tops slope or droop away from the grip; bodies lean
   into the shot; thickness changes along every body.
3. **One feature per camera is pushed much too far.** The shutter button, the prism, the film
   magazine.

Rounded or angular was chosen part by part (C53: "Do not apply every stylistic technique to every
camera"):

| Camera | The forms | Rounded or angular, and why |
|---|---|---|
| 1 cheap consumer | A pillow of a body, tall and fat at the grip and sloping away; a megaphone lens nearly as tall as the camera; a finder that is the lens again, small; a mushroom shutter button; a pill of a flash | All soft: a cheap moulded plastic camera. The lens rims are the only crisp edges |
| 5 photography | A body that is all grip at one end (hooked forward, its top sloping to the finger) and droops away at the other; a top plate that rises into a prism raked forward like a prow; one lens mesh with a wide mount, a pinched waist, a fat focus ring and a flare into a four-petal hood | Firm: flat faces with held, rounded edges, as a machined camera has. The prism is the angular accent; the lens is turned |
| 10 cinema | A faceted wedge of a body, heavy at the back, leaning forward on a small foot; a film magazine drawn as one form, two unequal reels raked back; a lens that grows from a round barrel into a wide matte box with a brow, in one surface; a finder that sweeps back along the side into an outsized eyecup | Mixed: the body is faceted and hard, the magazine is round with a bevelled edge, the matte box passes from round to square along its length |

Colour (C53: "interesting, sophisticated colour combinations, but do not rely on colours to
compensate for uninteresting geometry"): three new palettes painted with the established atlas
method (`camera_tiers_v8_atlas.py`). Butter yellow, teal, coral and cream; racing green, champagne
metal, brass and graphite; midnight blue, ivory, copper and near black. Colour bands on a lens
(brass rings, the dark inside of a hood) are painted onto the one mesh, not added as parts. No
display content is painted on these three.

## The assets

Triangle counts are read from Blender (evaluated meshes), not estimated. Sizes in studs.

| Asset | Triangles | Objects | Size (x × y × z) | Approved third version, same tier |
|---|---|---|---|---|
| `camera-tier-01-v8` cheap consumer | 2,538 | 10 | 1.71 × 2.26 × 1.87 | 0.85 × 1.39 × 1.01 |
| `camera-tier-05-v8` photography | 6,178 | 8 | 3.08 × 2.59 × 2.23 | 2.00 × 1.63 × 2.92 |
| `camera-tier-10-v8` cinema | 2,440 | 10 | 4.72 × 2.56 × 3.63 | 4.43 × 2.66 × 2.55 |

Largest parts: body 960, lens 524 (consumer); top plate 2,432, body 2,176, lens 1,004
(photography); lens and matte box 700, magazine 440, hubs 424 (cinema). The cinema camera's body is
92 triangles.

Captures (lit solid viewport, textures shown; no renders, by standing instruction):

- All three at one scale, two views: `lineup-one-scale-viewport.png`
- Against the approved third-version cameras of the same tiers, one scale:
  `approved-third-vs-eighth-viewport.png`
- Four views of each: `tier-01-inspection-viewport.png`, `tier-05-inspection-viewport.png`,
  `tier-10-inspection-viewport.png`
- Wireframes: `wireframes-viewport.png`

## Against the approved third version

`approved-third-vs-eighth-viewport.png`. What I see, as my eye and not a verdict:

- The approved cameras are small, upright boxes carrying many small parts. The new ones are a few
  large shapes, and each can be told from the others by outline alone.
- The new ones lose almost all the fine detail the approved ones have: no screens, grips, dials,
  rods, text plates. That was asked for, but it is also what made the approved cameras read as
  finished products.
- The new consumer camera is about twice the size of the approved one. I sized all three for
  presence ("substantial proportions"); whether the bottom of the progression should be that large
  is open.

## Checks

- Closed surfaces: 0 open edges on all three.
- Z-fighting: `kit.coplanar` reports 0 with each asset at the origin.
- Floating parts: 0.
- Export: all three through the normal path (`common.export_raw` → `jamnova prep --source-units
  studs --keep-parts --keep-normals --no-preview` → `scripts/check_glb.py`): `roblox_ready` true, no
  warnings, 0 mismatched plane buckets (1,673 / 3,155 / 1,485), largest vertex-normal drift 0.16° /
  0.06° / 0.47°. Files in `assets/roblox-ready/<slug>/`.
- Source `pipeline/blender/builds/camera_tiers_v8.py`; palettes
  `pipeline/blender/builds/camera_tiers_v8_atlas.py`; scene `assets/blender/camera-tiers-v8.blend`
  (it also holds the fifth to seventh versions of two tiers from the earlier comparison; the
  approved imports used for the comparison sheet were added after the save and are not in the
  file).

## Weaknesses

1. **The cinema camera is bold but not yet extravagant.** It is five forms with almost no
   secondary detail. Beside the approved cinema camera it has the stronger outline and far less to
   look at. It may want one more grand shape (a carrying handle, a second magazine, a side
   monitor) once the language is agreed.
2. **The cinema camera's body is the plainest form of the three.** A faceted wedge of 92
   triangles, largely hidden between the magazine and the matte box.
3. **The consumer camera's body is close to a featureless bean.** The slope and the fat grip read
   from the front; from the show side it is a rounded lump with a cone on it.
4. **The three lenses are the same idea three times.** A flare with dark inside and a small glass.
   Across ten cameras that would need more variety (a long taper, a droop, a stepped zoom).
5. **The photography camera's hood is very large and thin at its rim**, and from the show side it
   reads as a fishtail more than a lens hood.
6. **The photography camera is the heaviest at 6,178 triangles**, nearly all in two smooth forms
   subdivided twice. One level would roughly quarter that; I kept two for the edge quality.
7. **Scale is my choice.** See the size note above.
8. **No painted display content and no supports.** C53 asked for cameras and for shape; screens
   and tripods are left out, so these cannot yet be compared like for like with a finished tier.

## Readings (mine, not the user's words)

- "Produce three entirely new cameras: a cheap consumer camera, a sophisticated photography
  camera, an extravagant professional cinema camera" → tiers 1, 5 and 10 of a new ten-step
  progression, as `-v8` assets. The numbering of the middle one is a placeholder.
- "Do not reuse the previous camera geometry" → no shape function imported from any earlier camera
  file; `camera_tiers_v5.py` is imported for the container, frames and atlas cell names only.
- "Create cohesive, deliberately shaped meshes rather than assemblies of generic primitives" →
  bodies, top plate, magazine and matte box are each one lofted surface; each lens is one turned
  mesh with its colour bands painted on.
- "Use interesting, sophisticated colour combinations" → three new palettes, painted by the
  existing atlas painter; the atlas layout and method are unchanged.
- "Preserve our previous assets and do not permanently modify our artistic framework yet" →
  nothing earlier edited; the draft method (`jamnova_method.py`) was not used or changed here, and
  stays a draft.
- The seventh version has no verdict of its own; it stays awaiting verdict.

## Not checked

- Not seen in Roblox Studio (not opened, by standing instruction).
- Lit viewport captures only; no renders.
- Triangle counts of the approved third-version cameras of these tiers were not re-read for this
  review, so none are quoted.
- Not measured with the draft method's tools.
- Nothing is committed.
