# Gaming chair `gaming-chair-v4` (C76)

The refinement pass on `gaming-chair-v3` (`../gaming-chair-v3/`), asked for in C76: fix the
geometric artefacts at the shoulders seen in Roblox, make the upholstery construction, surface
transitions and materials more sophisticated, keep the RGB lighting and the chair's identity, and
put quality ahead of triangle count. Made on the Opus branch (`experiment/opus-production`).
Version 3 is kept exactly as it was, beside it. Status: **awaiting the user's verdict.**

The reference's maker's name is still not reproduced; the invented pulse mark stays.

## What changed from version 3

- **Shoulders (the reported defect).** In version 3 the back was a shell with separate bolster
  and head pieces pushed into it, and their edges met at the shoulders. The fringe seen in
  Roblox came from those meeting edges. Version 4 builds the front of the back as **one
  moulding**: the bolsters, shoulders, neck and head rim are a single subdivided surface
  shaped by profile tables, so there is no edge to show. The head rim follows the outline's
  rounded corners, so the top of the head has no pinch or mitre either.
- **Upholstery construction.** The fabric centre is now a separate padded insert sewn into the
  moulding, not a painted area:
  - Each channel is quilted, with a rounded roll at its edges.
  - The chevrons are real grooves pulled into the padding, each with a lime cord laid in it.
  - A dark welt (piping) runs round the insert where it meets the leather.
  - Double rows of stitching run beside the welt, and lime stitching beside each cord.
  - The seat has the same build: a moulded leather frame with waterfall bolsters, a padded
    insert quilted into three channels, and its own welt.
- **Surface transitions.** Bolster to valley, valley to insert, seat to waterfall front, and
  head rim to head all run through smooth profiles (no hard creases or stepped joins). The seat
  front was softened to a gentle drop.
- **Materials.** Leather has a fine grain, soft gloss and a few low creases on the back moulding
  where it would flex. Fabric has a twill weave, duller than the leather. Cords have a twist;
  welts and stitches are slightly glossy. Hard parts are as in version 3, plus a ribbed grip band
  on the arm sleeves, which are now tapered lofts rather than boxes. Everything stays within the
  painted style: no photographic texture, no weathering.
- **Kept.** The silhouette, proportions, colours, pillow, lumbar cushion, grommets, arms,
  mechanism and base. The six LED strips keep their rainbow dot-matrix look, glow mask and
  Roblox setup. The front strips are now laid on the new moulding so they still follow it.

## Numbers

| | |
|---|---|
| Meshes | `CHAIRv4` 10,348; `CHAIRv4_Back` 12,896; `CHAIRv4_Seat` 14,580; `CHAIRv4_Base` 7,630; `CHAIRv4_Light` 2,354; total 47,808 triangles (v3: 17,728). Each mesh is under Roblox's 20,000 limit. |
| Texture | one 2048 colour texture shared by all five meshes (painted at 4096), plus a 2048 glow mask (v3: 1024 and 1024) |
| Texel density | 175 per stud typical in the prepared file (10th to 90th percentile 95 to 209); v3 had 93. 43% of the texture used |
| Inspection | back faces 0.000% of what is seen (v3: 0.042%); 1 pair of surfaces in one plane (below the listing threshold); 0 loose pieces |
| Thin texture | only under the seat (pan and mechanism), as in v3, deliberately given little room |
| `check_glb.py` | prepared file against the raw export: 0 mismatched planes, normals within 0.28 degrees |
| Size | 3.25 x 5.20 x 3.59 studs (Roblox X, Y, Z); 4 hundredths taller than v3 at the head rim |

The triangle count went up deliberately, as C76 allowed: the single moulding and the padded
inserts need a dense, smooth surface. The work is split across five meshes only to keep each
under Roblox's per-mesh limit; they share one material and texture.

## In Roblox Studio

Published as new assets to the personal account and inserted in the private test place
(placeId 76060754118731). Both chairs are in `Workspace.GamingChairTest` (the version 3 folder,
renamed), in front of desk tier 6 at z 41.49 facing +Z. The place was saved with both (not published): place version 22. Version 4 is at x 0.1 and version 3 at
x 5.1, so they can be compared side by side. Nothing was deleted or overwritten.

| | Asset ID |
|---|---|
| Model | 93359875598181 |
| Texture (made by the model upload) | 123629058614940 |
| Glow mask (Decal) | 90818652741360; its image 87993655705512 |

Settings applied in the place, not in the asset: all five meshes SmoothPlastic and anchored. On
`CHAIRv4_Light` a SurfaceAppearance with `ColorMap` = the texture, `EmissiveMaskContent` = the
glow-mask image, `EmissiveStrength` 1.5, white tint (as v3).

Checks there:
- It arrived as five MeshParts at exactly the manifest size, with the texture bound on each,
  standing on the ground and facing the desk (back height 5.18 behind, 0.51 in front).
- **Shoulders.** Compared from the same close camera, offset for each chair:
  - `roblox-shoulder-v4.jpg`: one continuous surface from the bolster over the shoulder into the
    head rim. No fringe, step or slot.
  - `roblox-shoulder-v3.jpg`: the step where the bolster meets the head, the dark slot beside
    the top of the insert, and the flat painted chevrons.
  - `roblox-front.jpg` shows both chairs in one frame.
- Side, back and about 40 studs (`roblox-side.jpg`, `roblox-back.jpg`, `roblox-far.jpg`): no
  defects. The lights read the same as in v3, and at distance both chairs read correctly at the
  desk.

## Weaknesses

- The leather still reads plum rather than black under the test place's warm, cyan-tinted light,
  as in v3; in the renders it is near black. This is the place's lighting, not the texture.
- Many more triangles than v3 (47,808 against 17,728). Fine for a single hero chair; for many
  chairs in one server, a lighter version could be made from the same profile tables at lower
  subdivision.
- The welt round the back insert is dark and only visible up close; from a distance the insert
  is outlined by shading rather than by the welt.
- The underside (seat pan, mechanism) remains simple and thinly textured, as intended.
- The glow is a brighter surface with no halo: the test place has no bloom.

## Capabilities developed for it (in `chair_v4.py`, not moved into the kit)

As C76 asked, these stay in the chair's own scripts for the user to review before any are adopted
into the shared toolkit. Each is demonstrated on this chair only:

- **`moulded()`**: one-piece upholstery from rows of front profiles, a flat back and perimeter
  walls, then Catmull-Clark subdivision. Gives bolsters, shoulders and rims with no joins.
- **Profile shaping**:
  - `bump()`: bolster cross-section.
  - `valley()`, `crest()`, `ci()`, `hw()`: how the cross-section changes up the back.
  - `smax()`: a smooth maximum so two raised rims meet without a mitre.
  - `edge_distance()`: a rim of even width that follows an outline's rounded corners.
  - `clustered()`: places the grid's columns densely where the surface turns.
- **`insert_surface()` with `roll()`**: a padded panel with rounded edges, to sit in a recess.
- **Chevron-warped quilting** (`insert_rows()`, `chevron_drop()`): channels whose seams follow a
  chevron line, pulled into the padding as grooves, with puff between them. The seat uses the
  straight form (`seat_insert_rows()`).
- **Welts and cords**: piping laid along seam paths on the built surfaces (using v3's `tree()`,
  `lay()` and `piping()`), in two sizes: a dark welt and a lime cord in a groove.
- **Painting**:
  - `near_line()`: a mask of how near each texel is to a 3D seam line.
  - `stitches()`: dashed stitch rows a set distance from a seam.
  - `twill()`: a woven fabric pattern.
  - `creases()`: sparse low creases where leather flexes.
  - `cord()`: a twisted cord pattern.
- **Multi-mesh split with one shared texture**: the painter writes one texture for several
  meshes. This keeps a dense hero asset under Roblox's per-mesh limit without extra materials.

## Files

- Scripts:
  - `pipeline/blender/builds/chair_v4.py`: parts, paint, export, views. It imports v3's helpers;
    v3's scripts are unchanged.
  - `chair_v4_art.py`: atlas and pictures.
- Texture, glow mask, pictures: `assets/textures/gaming-chair-v4/`.
- Blender file: `assets/blender/gaming-chair-v4.blend`.
- Roblox-ready: `assets/roblox-ready/gaming-chair-v4/`.
- These are git-ignored, like v3's; a copy with checksums is in
  `backups/2026-12-09-gaming-chair-v4/` in the main checkout.
- Pictures here:
  - Studio-light render sheet (`chair-studio.png`).
  - Close views (`chair-close.png`, `chair-close-2.png`, `chair-shoulder.png`, `chair-head.png`).
  - One-sided inspection sheet (`one-sided.png`).
  - Studio captures (`roblox-*.jpg`).
