# gaming-pc — review

Status: **version 5 approved, "perfect"** (the user, 2026-12-05, ART_STYLE C24: "To me the PC in
V5 was / is perfect. The PC that is currently on the desk in the workspace is perfect."). Do
not change it unless asked. Version 4 was "broadly approved in style and quality" before it
(C17: "approximately 90% of the way towards the artistic standard I want").
Version / date: 5 — 2026-12-05
Result: 14,866 triangles, 24 objects, 2.07 × 2.08 × 1.40 studs (Roblox X/Y/Z): two-thirds of
v4's size, to sit on the set's desk. Multiply by 1.5 for the old 3 × 3 × 2.
Source: `pipeline/blender/builds/gaming_pc.py` · scene `assets/blender/desk-set.blend`
(collection `JamNova_gaming-pc`) · export `assets/roblox-ready/gaming-pc/` · the set's atlas
`assets/textures/desk-set/desk-set-atlas.png`
Version 4 kept: `gaming_pc_v4.py`, `assets/blender/gaming-pc-v4-edit.blend`,
`assets/roblox-ready/gaming-pc-v4/`, `assets/textures/gaming-pc-v4/`. The v4 review is in git
(commit 831fedb). Capture: `v5-roof-back-far-side-viewport.png`; the user's marked-up
screenshots of v4 are in `v4-feedback/`.

## The user's notes on version 4, and what version 5 does

| Note | Change |
|---|---|
| Back "too sporadic and too asymmetrical", "needs more detail" | Rebuilt on the centre line in three zones: exhaust ring with a dished grille and boss between two slotted I/O plates; a five-slot expansion plate; a supply plate with two slots and studs. The far side is centred the same way |
| Edges under the feet "over-smoothed" | `lathe` and `loft` now mark a hard ring wherever the profile bends; feet, pump, fittings and hubs are crisp; the cap is re-creased after its cuts |
| Tube "does not bend into the slot properly" | A manifold block with two port nuts; each tube leaves its nut straight, bends once (concentric radii) and rises into a roof fitting |
| "Z-fighting at the bottom" | The separate dark floor is gone: the control panel is one slotted piece with its recess painted dark, and the light band is cut away behind it. A new check (`kit.coplanar`) then found and cleared seven more near-coplanar layers (lining, floors, screen face, belt, well walls) |
| Rail "slightly raised so it reads more like a handle" | Both rails are one bent bar on two posts, 0.26 clear of the roof |

Also changed: built from the set's shared parts (feet, belt, light bars, I/O plates) and atlas;
the lining is replaced by painting the shell's inner faces dark; objects are now `PC_…`.

## Weaknesses that remain

1. The body is still a straight-walled box; the shaping is in the cap, base and fittings.
2. 14,866 triangles: 44 % of the set's total and three times the next heaviest asset (the
   chair, 4,700). Eight chamfered rotors are most of it.
3. Ten-sided fans and rings read as decagons close up.
4. At set scale the interior detail (memory, tubes, pump) is under 0.1 stud and will not read
   from a gameplay camera.
5. Normals drift 1.4 degrees on `PC_Case_Frames` through prep; cause not found, not visible.

## Resting on my interpretation

The two-thirds scale; the layout of the new back; removing the lining; the object prefix.

## Not checked

No renders or distance tile (by instruction). Nothing imported into Roblox (by instruction).

## Qualities worth reproducing (from the approval of v4)

The user's words: "stylisation, bevelling, layered geometry, texture quality and overall
proportions", at an 11-minute turnaround. In practice: shaped forms from the kit, one wide
chamfer per piece, slots and recesses cut in, collars at joints, gradient swatches with value
steps between neighbours, spectrum lights as the only saturated colour.
