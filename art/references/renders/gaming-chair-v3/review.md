# Gaming chair `gaming-chair-v3` (C74)

A racing-style gaming chair after the user's reference picture (kept out of git at
`art/references/user/gaming-chair-rgb/`), reinterpreted in the painted style of the approved
cameras, PCs and desks. The first asset made on the Opus branch (`experiment/opus-production`),
the experiment that changes only the model. Status: **judged in C76**: "promising", the glow
mask and surface-following geometry welcomed, but "slightly short of our established hero asset
quality", with geometric artefacts at the shoulders in Roblox. Kept unchanged for comparison;
refined as version 4 (`../gaming-chair-v4/`).

The reference's maker's name is not reproduced anywhere; the pillow, lumbar cushion and rear
panel carry an invented pulse mark instead.

## What it is

- **Upholstery.** A sculpted shell with deep wing bolsters, a separate head section, a charcoal
  fabric centre with three lime chevrons, a padded seat with raised side bolsters, a headrest
  pillow and a lumbar cushion, and a raised rear panel with the mark pressed in. Black leather
  (soft gloss, a fine grain, no pale flecks) against dull woven fabric.
- **Lights.** Six LED strips that follow the upholstery: the front edges of the back bolsters,
  the rim of the shell seen from behind, and the tops and fronts of the seat bolsters. Each is a
  two-row staggered dot matrix under a diffuser, painted in a rainbow (red to lime on the seat,
  green to violet up the back) with a little spill on the leather beside it.
- **Hard parts.** Shaped recline-hinge covers with a gunmetal boss and lever; 4D-style arms
  (bracket, sleeve, post, button, padded top); a seat pan and mechanism with a paddle; collar,
  steel gas piston, ribbed shroud; a five-star base with tapered legs and twin-wheel castors.
- **Scale.** 3.25 x 5.16 x 3.59 studs (Roblox X, Y, Z). Seat about 2.05, arm pads 2.80, top of
  the back 5.16; the desks' tops are about 2.95. In the test place it sits in front of desk
  tier 6 and reads at the right size beside it and along the row.

## Numbers

| | |
|---|---|
| Meshes | `CHAIRv3` 15,888 triangles; `CHAIRv3_Light` 1,840; total 17,728 (Roblox limit 20,000 a mesh) |
| Texture | one 1024 colour texture shared by both meshes (painted at 2048), plus a 1024 glow mask |
| Texel density | 93 per stud typical (10th to 90th percentile 47 to 103); 50% of the texture used |
| Inspection | back faces 0.042% of what is seen (hairline slivers at the head's lower corners, not visible at the closest zoom); 0 surfaces in one plane; 0 loose pieces |
| Thin texture | only under the seat (27 to 46 per stud), deliberately given little room |
| `check_glb.py` | prepared file against the raw export: 0 mismatched planes, normals within 0.07 degrees |

## In Roblox Studio

Published as new assets to the personal account and inserted in the private test place
(placeId 76060754118731), folder `Workspace.GamingChairV3Test`, centred on desk tier 6 at
z 41.49, facing +Z (towards the desk, the way its user looks). The place was saved with it
(not published) as C75 asked: place version 20.

| | Asset ID |
|---|---|
| Model | 72335849009367 |
| Texture (made by the model upload) | 131204372416402 |
| Glow mask (Decal) | 131960729421187; its image 72623206612723 |

Settings applied in the place, not in the asset: both meshes SmoothPlastic and anchored. On
`CHAIRv3_Light` a SurfaceAppearance with `ColorMap` = the texture, `EmissiveMaskContent` = the
glow-mask image, `EmissiveStrength` 1.5, white tint.

Checks there: it arrived as two MeshParts at exactly the manifest size, standing on the ground,
with its texture bound, facing the right way and not mirrored (the lights and marks match the
renders). The glow was compared from one camera at strength 0, 1.5 and 3
(`studio-front-no-glow.jpg`, `studio-front-glow.jpg`): it brightens the dots; at 3 the blues
wash towards cyan, so 1.5 was kept. It was also looked at from behind and from about 40 studs.

## Weaknesses

- The leather reads plum rather than black under the test place's warm, cyan-tinted light;
  in the renders it is near black.
- The chevrons and LED strips are the main accents; seen from the side the chair is mostly a
  dark mass, and the arms' sleeves are plain boxes.
- The underside (seat pan, mechanism) is simple and thinly textured, as intended.
- Hairline back-face slivers remain where the head section meets the bolsters.
- The glow is a brighter surface with no halo: the test place has no bloom.

## Capabilities developed for it (in `chair_v3.py`, not yet moved into the kit)

Demonstrated on this chair only:

- `cushion()`: upholstery lofted through five rings to a domed front, ear-clipped caps, then
  smoothed; works on concave outlines (bolsters, the head's neck).
- `offset()`: a polygon inset that holds on concave outlines and straight runs.
- `tree()` and `lay()`: ray casting onto built surfaces, to place things on them.
- `piping()`: a flattened tube swept along points laid on a surface, with its ends sunk in; the
  LED strips follow the upholstery's contours with it.
- Painting: a rainbow dot-matrix LED strip with a diffuser, `hide()` for black leather, `weave()`
  for fabric, and `glow_mask()`, an emissive mask in the texture's layout.
- Roblox: glow from a painted, multicoloured texture through a SurfaceAppearance emissive mask,
  in place of a single-colour Neon part. Shown working in the test place.

## Files

- Scripts: `pipeline/blender/builds/chair_v3.py` (parts, paint, export, views),
  `chair_v3_art.py` (atlas and pictures).
- Texture, glow mask, pictures: `assets/textures/gaming-chair-v3/`.
- Blender file: `assets/blender/gaming-chair-v3.blend`. Roblox-ready: `assets/roblox-ready/gaming-chair-v3/`.
- Pictures here: renders in flat and studio light, close views, the one-sided inspection sheet,
  and Studio captures.
