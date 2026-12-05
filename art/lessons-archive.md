# Lessons archive

Older log entries moved out of `LESSONS_LEARNED.md` on 2026-12-05. Their rules stay there.

### 2026-12-04 — gaming PC, version 1 → version 2

**L-001 — Presented version 1 on technical checks alone.**
*What:* v1 was declared done after checking triangles, part names, scale and face directions,
and after viewing it only in Blender's material preview from flattering angles.
*Why:* I treated "valid for Roblox" as "finished", and had no step that looked at the asset
the way a player or an art lead would.
*Effect:* a generic blockout was presented as a finished asset; the user had to respond by
asking for a quality system.
*Fix:* built `bin/jamnova qa` and the gate in `QA.md`; re-reviewed v1 with it and reworked it.
→ Rules 1–4.

**L-002 — The asset was invisible from the gameplay camera.**
*What:* v1's roof was a flat vent; every interesting feature faced sideways behind glass.
From an elevated camera it was a dark box.
*Why:* modelled and judged from the reference photo's eye-level angle.
*Fix:* v2 puts the three glowing fans in the roof. → Rule 5.

**L-003 — Details below the size the camera can resolve.**
*What:* 0.05-stud LED dots (84 triangles), 0.08-stud roof slats, 0.03-stud lines on the screen.
In the distance tile the slats became a moiré checker and the dots vanished.
*Why:* copied the reference's fine detail literally instead of translating it.
*Fix:* dashes of 0.2 × 0.08 stud (36 triangles), fewer and larger screen blocks, no slats.
→ Rule 6.

**L-004 — Flat "sticker" details on open surfaces.**
*What:* v1's back panel, roof vent and ports were coloured quads floating 0.02 stud off the
surface. They looked like paper. The first v2 roof fans repeated it: stacked discs showed
slivers of background at low angles, caught in the silhouette tile.
*Why:* stacking was the cheapest way to add colour, and it looked fine face-on.
*Fix:* raised chamfered plates, a recessed screen, recessed roof fans with a real rim and hub.
Stacking kept only behind glass and on the screen. → Rule 7.

**L-005 — Milky glass.**
*What:* glass `#BFE9F2` at 12–20 % opacity laid a pale film over the interior and washed out
the glow, which is the whole point of the subject.
*Why:* chose a "glass-looking" colour instead of thinking about what it does over a dark
background.
*Fix:* `#1E2F38` at 22 %; QA render switches off the specular on transparent materials.
→ Rule 10.

**L-006 — Near-black shell and dark-on-dark interior.**
*What:* shell, walls, fan frames and CPU block all used `#1C1E23`. Nothing inside separated.
*Fix:* shell `#2B2F38`, cavity `#14161B`, machinery `#3A404B`, light metal for the card.
→ Rule 11.

**L-007 — Unshaped silhouette.**
*What:* v1 filled black was a plain block; only the roof had a bevel.
*Fix:* chamfered cap and base that overhang the body, corner chamfers, inset glowing plinth.
The result is better but still fundamentally a box (see the review in `references/`).
→ Rule 8.

**L-008 — Triangles spent in the wrong order.**
*What:* v1 used 84 triangles on LED dots and none on silhouette bevels.
*Fix:* v2 spends 108 on the whole shell including bevels and 36 on the LEDs. → Rule 9.

**L-009 — Overwrote version 1 while making version 2.**
*What:* the v2 build was saved over `gaming-pc-edit.blend`, the raw export and the build
script. With no git commit, v1's source is gone. Its prepped `.glb`, `.fbx` and prep `.blend`
were copied to `assets/roblox-ready/gaming-pc-v1/` and `assets/blender/gaming-pc-v1.blend`
before prep overwrote them, so v1 can still be imported, but not rebuilt from script.
*Why:* iterated in place on an asset that had already been shown.
*Effect:* if the user prefers v1, it can be delivered but not edited procedurally.
→ Rule 14.

**L-010 — Prep assumptions that did not fit hand-built meshes.** (caught before damage)
*What:* `roblox_prep.py` recalculated normals on every mesh and renamed kept parts to
`slug_01…`. On open flat details the recalculation guesses, and a wrong guess makes the face
invisible in Roblox; the renaming would have destroyed the role names.
*Why:* prep was written for closed, generated meshes.
*Fix:* `--keep-normals`; kept parts keep their names. Found by reading the script before
running it. → Rules 15, 16.

**L-011 — `view_layer.objects` held `None` after a rebuild.**
*What:* building and exporting in one script failed with
`'NoneType' object has no attribute 'select_set'`.
*Why:* objects were removed and created without refreshing the view layer.
*Fix:* `bpy.context.view_layer.update()` at the end of `build()`. → Rule 19.

**L-015 — Material preview flattered the model.**
*What:* every v1 review image came from Blender's material preview with studio lighting and a
close camera. All of L-002 to L-007 were present in those images and none were noticed.
*Fix:* the QA sheet uses one sun, flat ambient, a ground plane, and distance and silhouette
tiles. → Rule 2.

**L-016 — Elements at different depths merging in view.**
*What:* v2 first hung the fan bodies under the roof, directly behind the top LED strip. From
the front the two fused into a green outline around the blue dashes.
*Fix:* removed the under-roof bodies (also saved 132 triangles). → Rule 12.

**L-017 — Blades too wide.**
*What:* at about 60 % coverage the fans read as a green disc with a dark asterisk.
*Fix:* about 48 % coverage. Seen obliquely on the roof it is still not ideal. → Rule 13.

### 2026-12-04 — gaming PC, version 2 → version 3 (the user's refinement brief)

**L-018 — What the user had to ask for.**
*What:* v2 passed my own gate, and the user then asked for: much larger, rounded bevels on the
case and components; thinner cap and base; layered panels, a raised window frame, chunky feet;
recessed roof fans instead of protruding rims; a real fan design; a bigger layered graphics
card; RAM, CPU block, tubes, heatsinks and a PSU shroud to fill the empty interior; a plain
recessed screen; one continuous strip instead of rows of dashes.
*Why:* my standard for "stylised" stopped at a small single chamfer and a tidy box, I let
details stand proud of surfaces, and I left the interior sparse to stay inside 1,500 triangles.
*Fix:* all of it built in v3; direction recorded as ART_STYLE C6–C11. → Rules 8, 10, 11, 22–24.

**L-019 — Interior laid out without checking the sight lines.** (caught on the first look)
*What:* the first v3 build put the tubes and the top of the CPU block above the window's upper
edge, two RAM sticks behind the frame, and the PSU shroud's corner straight through the
45-degree wall, where it showed as a lump on the screen face.
*Why:* parts were placed against the cavity's bounding box, not its real outline or the
visible rectangle.
*Fix:* shroud follows the angled wall; CPU, tubes and RAM moved into the visible rectangle;
front fans scaled to show whole inside the strip. From the three-quarter view on the screen
side the motherboard is still mostly hidden behind the screen corner. → Rule 25.

**L-020 — `--keep-normals` did not keep the normals.**
*What:* prep welded vertices even with `--keep-normals`. That re-based the custom normals and
moved the shading by up to 45 degrees. Version 2's export had the same fault (26 degrees) and
nobody saw it, because the checker only compared face directions.
*Fix:* prep skips the weld when normals are kept; `check_glb.py` now reports vertex-normal
drift (v3: 0.03 degrees). → Rules 16, 17.

**L-021 — Boolean leftovers became a zero-area triangle.**
*What:* bevelling a roof-well rim after the boolean left a sliver that prep deleted, changing
the normals around it.
*Fix:* `dissolve_limit` right after every boolean. → Rule 26.

**L-022 — `check_glb.py` crashed on instanced parts.**
*What:* it asserted that every node had an identity transform; the nine rotors share a mesh
and carry transforms in the raw export.
*Fix:* the checker applies node transforms.

**L-023 — My own gate demanded what the user forbade.**
*What:* `QA.md` required a rendered sheet; the brief said not to render, add cameras or
lights, or prepare presentations.
*Fix:* the gate now inspects solid-shaded viewport captures and renders only on request.
→ Rule 2.
