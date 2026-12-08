# Camera tier 4, ninth version: a new interpretation of the approved camera

Asked for in C60 after three faceted body shells were rejected: "make a better version of the
approved camera", keeping its proportions, silhouette, construction, hierarchy and restraint.
Verdict (C61): **"It is a geometric improvement, but not a stylistic one."** The approved
`camera-tier-04-v3` is untouched.

Built by `pipeline/blender/builds/camera_tier_04_v9.py`, in the approved build's units, with
its helpers, its atlas and its colours. Pictures here show approved above, new below, from the
same views at one scale: three-quarter views, straight views, the grip close up, form only,
and gameplay size.

## What is the approved camera's, unchanged

Overall size (1.57 x 1.63 x 1.40 studs), body block, prism housing, lens stages and glass,
screen, buttons, mode dial, badge, doors, every colour and the order of importance
(lens, then body and housing, then grip, then trim). 23 parts, as before.

## What was remade, and why

1. **The grip.** The approved grip is a block with cut corners. The new one is a single
   moulded shape: round at its two front corners, a finger hook where the front steps back
   under the head, a shutter deck that falls towards the front with the button tilted on it,
   and a crisp chamfer round the deck. It is the part a hand would hold, and the only part
   whose form I judged plainly weaker than the rest of the camera.
2. **Small hardware drawn as what it is.** The hot shoe has rails and a stop where it was a
   plate; the strap lugs have an eye where they were cubes; the eyecup has cut corners.
3. **Two lines on the body.** One seam under the top cover, and a dark base plate under the
   body.
4. **A rounder lens.** The barrel and mount are turned with 32 sides, not 24. Nothing else
   about the lens changed.

## Tried beside the approved form, and not kept

- A prism housing that narrows towards its top, and one that also spreads into a collar at
  its foot. Both looked weaker than the approved block next to the rectangular body; the
  collar read as a pedestal. The approved housing is kept exactly.
- A line across the housing for a flash lid: it split the camera's second-largest form in two.
- A soft, rounded edge round the grip's deck: it lost the definition the approved grip has.

## Looking at it honestly

- At gameplay size the two cannot be told apart. The silhouette was kept on purpose, so the
  gain is in close views only.
- Close up, the grip is where the difference shows, and that is a judgement the user may not
  share: the new grip is rounder and darker, with fewer highlight lines than the approved one.
- The finger hook is subtle from the front; it reads from the side.
- The large plain area of the top cover on the grip side is as it was.
- Nothing was changed in colour or material.

## Technical checks (not a reason to like it)

5,908 triangles (the approved has 4,824; most of the difference is the 32-sided lens). 23
parts. `kit.audit(approach="hard-surface")`: no notes. Export with `jamnova prep
--source-units studs --keep-parts --keep-normals --no-preview`, then `scripts/check_glb.py`:
triangles unchanged through prep, 0 mismatched plane buckets, vertex-normal drift at most
0.01 degrees. Not imported into Roblox.
