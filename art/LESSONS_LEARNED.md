# Lessons learned

What went wrong, what worked, and the rules that came out of it. Read the **Rules** before any
modelling task; add to the **Log** at the end of every assignment in which something
meaningful went wrong or unusually right (`QA.md`, step 7).

How entries work: each log entry says what happened, why, what it did to the result and how it
was fixed. If the same kind of mistake appears twice, or once with a clear cause, it becomes a
numbered rule. Rules are instructions, not history: keep them short and checkable.

## Rules

**Judging the work**

1. Technical validity is not quality. Triangle counts, normals and scale passing says nothing
   about whether the asset is good. Never present on technical checks alone. (L-001)
2. Judge critically from several fixed angles, including above and square on, not from one
   flattering orbit. Use solid-shaded viewport captures (`look`, shading "solid"). Do not
   render, add cameras or lights, or make presentation sheets (`bin/jamnova qa`) unless the
   user asks for renders: they said not to (ART_STYLE C11). (L-001, L-015, L-023)
3. Look at the gameplay tile and the distance tile first. If the asset is dull or unreadable
   there, fix that before anything else. (L-002, L-003)
4. Name at least three weaknesses before calling anything done. If none come to mind, the look
   was not critical enough.

**Design**

5. Put the identifying feature where the gameplay camera sees it, usually on top. (L-002)
6. Nothing smaller than about 3 % of the asset's longest dimension. Fine repeated detail
   (dots, slats, thin lines) shimmers at distance: use a few chunky shapes instead. (L-003)
7. Outside the case, details have depth. Flat layers stacked a hair apart are for behind glass
   and for screens only: on open surfaces they float, and the gaps show at low angles. (L-004)
8. Chamfer every hard edge of every piece, back rims and small parts included, sized from the
   piece: one 45-degree chamfer about 12 % of its middle dimension, smooth-shaded with weighted
   normals (`kit.chamfer`). Keep multi-segment bevels for a hero's main silhouette rims. Round
   the plan corners of main bodies, and give the silhouette a shape (overhangs, steps) before
   adding any detail. (L-007, L-018, L-024)
9. Spend triangles in order: silhouette and bevels, big forms, accents. Count what the small
   details cost before building them, and make no cut that leaves a face flat. (L-008, L-024)
10. Deliver neutral grey: one material, no colour, texture, UVs, emission or transparency; the
    user colours in Studio. Texturing is opt-in: only when the user asks for it on that asset,
    and then by `art/references/TEXTURES.md`. Never leave detail for a texture to supply.
    (ART_STYLE C8, C15, L-027) Only if asked to colour: glass is smoked, never a pale
    tint (L-005), and shell, cavity and accent are three clear values (L-006).
11. Every colour break needs its own piece or edge loop. Join static geometry by the colour
    and material it will get in Roblox; keep glass, glow
    parts, screens and anything animated as separate, clearly named objects. Model repeated
    parts once and place copies; animated copies share one mesh. (ART_STYLE C10)
12. Check the main views for elements at different depths that line up with each other: they
    merge into one confusing shape. Move one or remove it. (L-016)
13. A fan reads as a fan when about half the disc is blade. More and it becomes a blob with a
    dark asterisk. (L-017)
22. Features sit in the form, not on it: recess fans, screens and strips; never leave
    cylinders standing proud of a surface. (L-018)
23. Detail comes from a few meaningful, chunky shapes. One continuous strip beats a row of
    dashes; three fat fins beat ten thin ones. (L-018)
24. Every cylinder has exactly 10 radial sides. (ART_STYLE C9)
25. Lay out an interior from what the window actually shows. Work out the visible rectangle
    (opening minus frame and strip, and what the walls cut off from the main angles) first,
    and test every part against the cavity's real outline, angled walls included. (L-019)

28. Before modelling, open the two or three nearest reference models
    (`art/references/MODELS.md`) and look at them in solid and wireframe. (ART_STYLE C12)
29. No untouched primitives. Taper, bulge or lean every box (`kit.loft`, `kit.block`); turn
    every round form from a profile with a flare, waist, collar or lip (`kit.lathe`). (L-024)
30. Cover every joint between two pieces with a band, strap or stepped lip (`kit.collar`), and
    let lids, rims and bases overhang what they sit on. (L-024)
31. Fewer, bigger pieces: one to three masses, four to fifteen secondary forms, tertiary
    accents at most 40 % of the pieces and only in small clusters at joints, rims and ends.
    No separate piece shorter than about 0.08 of the longest dimension. (L-024)
39. Compose every side, the back included: features on a centre line or a grid, in a few zones
    of matching width. Scattered, lopsided plates read as leftovers. (L-034)
40. Parts must read as what they are: a tube leaves its fitting straight through a nut on the
    same axis and only then bends; a handle stands clear of the surface. (L-034)
41. Turned and lofted hard parts get a hard ring wherever the profile bends (the kit marks
    them); `soft=True` is for cushions only. Booleans forget the marks: `kit.crease` after. (L-034)
46. Crisp by default, soft by decision. A chamfer is a facet with two hard borders; flat tops
    stay flat; a lofted body gets hard character lines. Before calling a part done, ask of each
    soft edge whether it was meant to be soft. (L-040)
47. Close-view props the player handles (keyboard, mouse) get real geometry: individual
    flat-topped keys, split button plates, a wheel. Do not simplify them for a budget nobody
    set. (L-040)
48. Build every asset the way round it is used and check it in the layout: the first mouse had
    its buttons towards the chair. (L-041)
49. Upholstery is layers, not a pillow: shell, bolsters standing forward, a centre panel, stripes
    or inserts. On the chair its rims are rolled in three steps and its outline is one flowing
    curve, not facets and steps (ART_STYLE C26); the hard parts stay crisp. Follow a reference's
    layout before adding parts it does not have. (L-042, L-045)

**Process and files**

14. Before changing an asset that has been shown to the user, keep the old version: commit, or
    copy its `.blend`, exports and build script under a versioned name. (L-009)
15. Read a pipeline script before trusting it with a new kind of input. (L-010)
16. Hand-built meshes go through
    `jamnova prep --source-units studs --keep-parts --keep-normals --no-preview`. (L-010, L-020)
17. Verify an export against its source with `scripts/check_glb.py <final> <raw>`: zero
    mismatched plane buckets means no face changed direction, and the vertex-normal drift must
    be about 0 degrees, or the shading in Roblox is not the shading that was built. (T5, L-020)
18. Say plainly what could not be checked, every time. So far nothing has been seen in Roblox
    itself. (see "Not yet verified")

32. Before export, run `kit.audit(objects)` or `bin/jamnova measure <slug>` and compare with
    the table in `art/references/MODELS.md`. The figures find faults; they do not prove
    quality (rule 1 still holds). (L-024)
33. Reference files are read-only: import them into a throwaway collection, look, remove the
    collection, and do not save the scene with them in it. (L-026)

35. On the first look at a coloured asset, check values before anything else: neighbouring
    materials must differ in lightness from across the room, not only in hue. (L-029)
36. Read the audit with the asset in mind: raw corners count edges nobody sees, and
    chamfer-to-piece is low on large flat panels. Explain a miss; do not chase the number
    with hidden bevels. (L-030)
42. Run `kit.coplanar(objects)` before export and clear it: no two same-facing faces of
    different pieces within 0.02 stud. Never add a separate dark floor behind a slot or under
    a light; paint the floor dark inside the panel's own piece (`slotted`). (L-034, L-035)
43. A family is built from one shared module (palette, atlas, components) and looked at
    together at set scale before any piece is called done. (L-038)
50. Iterate incrementally from the Desk V2 baseline (ART_STYLE C23). One improvement at a time,
    shown to the user and judged before the next. No sweeping change to the workflow, the
    kit's defaults or the art direction unless explicitly requested. Apply a note to the thing
    named, at the strength given; leave what works alone; do only what was asked. (L-044)

**Blender scripting**

19. After creating or removing objects in a script, call `bpy.context.view_layer.update()`
    before touching selection or `view_layer.objects`. (L-011)
20. Look at what is already in the scene before building, build in a named collection, and
    rebuild only that collection. (L-012)
21. Build every face with an explicit outward direction, and keep back-face culling on in the
    materials so a wrong face is visible as a hole. (T1, T2)
26. After a boolean, dissolve flat leftovers (`bmesh.ops.dissolve_limit`, half a degree) before
    bevelling or exporting. (L-021)
27. Do only what the brief asks, quickly: simple techniques, no extra deliverables.
    (ART_STYLE C11)
34. Build with `pipeline/blender/jamnova_kit.py` instead of copying helpers into each build
    script; add a new helper there when a shape is needed twice.
37. A clamped chamfer and a boolean both leave geometry an exporter turns into zero-area
    triangles. The kit now welds after every chamfer and splits many-sided faces itself; if
    prep's triangle count differs from the build's, find out why before delivering. (L-031)
38. Derive paths in a build script from a known anchor and print them once. (L-032)
44. After a boolean, split concave many-sided faces before bevelling (`kit._boolean` does):
    a bevel on a face with holes fills the holes. Cutters in one boolean must not touch. (L-036)
45. Reload a shared module in one place only and rebuild everything that uses it; a second
    reload makes two copies of every class. Print `traceback.format_exc()`: the Blender MCP
    does not return `print_exc()`. (L-037)

## Techniques that worked

- **T1 — Frames and hints.** Draw on a plane with its own right / up / out axes, and pass the
  intended outward direction with every face; the helper flips the face if the winding
  disagrees. No inside-out faces in three builds. (`pipeline/blender/builds/gaming_pc.py`)
- **T2 — Back-face culling in the viewport materials.** Blender then shows what Roblox shows.
- **T3 — Cheap real depth.** Three shapes cover most hard-surface detail: a *picture-frame
  recess* (four sloped quads plus the floor), a *raised chamfered plate* (five quads), and a
  *puck* (tube plus cap; add an inward tube and a ring for a recessed one). Ten triangles buys
  an edge that catches light.
- **T4 — The QA sheet.** Reference beside hero, front, right, back, gameplay, silhouette and a
  distance-read tile. The silhouette tile also exposes floating layers as slivers of white.
- **T5 — Plane-bucket export check.** Compare area per (part, facing, plane) between the raw
  and final GLB; any flipped face shows up as a mismatch.
- **T6 — One object per colour.** Each becomes a single-colour MeshPart; a name prefix
  (`Glow…`, `Glass`) drives material and transparency in `pipeline/roblox/style_parts.luau`.
- **T7 — Sandwich silhouette.** Cap and base overhang the body by about 3 % and are chamfered;
  a glowing plinth is inset under the base. Turns a box into something with a profile.
- **T8 — Dark cavity, smoked glass, saturated glow.** The combination that made the PC's
  interior read; each one alone did not.
- **T9 — Glow on top.** Exposing the roof fans gave the gameplay view its focal point for
  about 400 triangles. (v3: keep them on top, but recessed in wells.)
- **T10 — Rounded solids from three moves.** A 2D outline with rounded corners (`round_poly`),
  extruded as a closed prism or ring, then a multi-segment bevel on the rims picked by plane.
  Finish with smooth faces, sharp edges over 40° and a baked WeightedNormal modifier. Closed
  shells let `recalc_face_normals` settle every face direction. (`gaming_pc.py`, version 3)
- **T11 — One asset, many places.** Model a part along +Z at the origin, keep it as plain
  vertex and face lists, and place copies with a matrix (position, facing, scale). Static
  copies merge into one object; animated copies become objects sharing one mesh.
- **T12 — Boolean only for holes.** Wells and window openings are cut with one exact boolean
  per solid, using a cutter that holds all the holes; everything else is built directly.
- **T13 — Embed, don't stack.** Raised panels and frames start a few hundredths inside the
  surface they sit on, so there is never a gap behind them or two faces in the same plane.

- **T14 — Measure the standard.** `bin/jamnova measure` turns "does it look like the
  references?" into figures relative to the model's size: chamfer width per piece, raw
  corners, piece tiers, flat cuts. It found faults in PC v3 that five viewport rounds had not.
- **T15 — One wide chamfer.** A single 45-degree chamfer of about 12 % of the piece, smooth
  shading and weighted normals: the references' whole edge treatment, at half the triangles
  of a two-segment bevel. (`kit.chamfer`; proven on the references, not yet on a JamNova asset.)
- **T16 — Turned profiles and lofts.** `kit.lathe` with five or six profile points makes a
  wheel, pot, knob or foot with a lip and a waist; `kit.loft` through two or three scaled
  outlines makes a box that tapers or bulges.
- **T17 — Collars.** A chamfered band at each joint hides the intersection and bumps the
  silhouette. (`kit.collar`; `kit.stud` for the rivets on it.)

- **T18 — Gradient-swatch colouring (opt-in).** The references colour a whole pack from one
  atlas of 32 vertical gradients: each piece in one swatch, mapped by height, so the texture
  is the top light and the grounding shadow and all detail stays in the geometry.
  (`uv="swatch"` in the kit; self-tested only, never used on an asset.)

- **T19 — Spectrum without a seam.** Map a light strip round its centre with a triangle wave
  of the angle (0 → 1 → 0), per vertex, onto a horizontal colour sweep: continuous, no wrap
  seam. Give each copy a different phase. (`around()` in `gaming_pc.py`)
- **T20 — Painted top light.** In the swatch mapping, let a face's upward tilt as well as its
  height choose how far up the gradient it sits (`kit.TOP_LIGHT`), and paint a soft glint band
  under the top of metal swatches (`kit.write_atlas`, third value of a cell).
- **T21 — Slots, not stickers.** Cut vents and ports through the panel, chamfer the rims in
  the same pass as the panel's edge, and put a dark floor behind. (`slotted()`)
- **T22 — One-piece rotor.** Union the blades into the hub (`kit.fuse`): one connected piece
  per fan instead of six, and a painted mapping can still colour hub and blades differently.

- **T23 — One atlas, one module, one family.** `desk_set_common.py` holds the swatches, the
  atlas painter and the shared parts (`foot`, `belt`, `light_bar`, `io_plate`, `slotted`,
  `plate`); `Asset` collects pieces by colour group and builds, places, exports and checks
  them. Nine assets took less code than the PC alone.
- **T24 — Bars from a path.** `kit.fillet` rounds the corners of a 3D polyline and `kit.pipe`
  runs a 10-sided bar along it: handles, tubes, lamp arms, headbands, drawer pulls.
- **T25 — A signature that repeats.** The spectrum belt or bar, the turned steel foot and the
  three-slot plate appear on nearly every asset; that, more than the palette, makes the set
  read as one hand.
- **T27 — Hard lines on a soft loft.** Loft with `soft=True`, then mark the lengthwise edges
  through chosen section points hard (`lines`): shoulder and skirt lines on the mouse, a
  nearly flat top between them.
- **T28 — Wedges by slicing.** `kit.trim` cuts any prism with a tilted plane and caps it: the
  keyboard's sloped case with cut corners, keys built on the same tilted frame.
- **T29 — One silhouette, drawn once.** `round_poly` now rounds inward corners, so a waisted,
  winged outline is a single list of points that every layer of the chair's back reuses.
- **T30 — Rolled rims.** A three-segment bevel turns 30 degrees a step, under the 40-degree limit,
  so a rim shades as one curve without marking the piece soft, and its hidden back rim stays
  crisp. Keep the outline's corner radii at or above the roll's width or the bevel clamps.
  (`kit.bevel(bm, width, 3, where)`, the chair)
- **T31 — A radius per corner.** `corners([(x, y, r), ...])` in `desk_set.py`: long flowing curves
  and tight ends in one outline; `wedge` tilts a prism's front face (a bolster that rises).
- **T32 — A lineup of twins.** `desk_set.lineup()` puts every asset in a row as objects sharing
  the scene's meshes (`JamNova_lineup`): nothing is duplicated or exported, and the scene's own
  objects do not move. Drop an asset's twins before rebuilding it or they keep the old mesh.
- **T26 — Measure overlap, don't look for it.** `kit.coplanar` clips same-facing faces against
  each other and skips buried ones. It found a covered roof fan that the viewport hid.

## Log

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

### 2026-12-04 — study of the reference models (no asset built)

**L-024 — What measuring the references showed about my own work.**
*What:* against 177 KayKit models the user set as the standard, gaming PC v3 had 45 % of its
feature edges as raw corners (references 5–20 %), bevel segments 0.037 of the piece wide
(references one chamfer of 0.05–0.19), 31 % of edge length on cuts that leave faces flat
(6–21 %), 137 pieces of which 77 tertiary and the smallest 0.038 of the length (references
2–6 pieces, complex ones 15–30, smallest 0.12 or more), 78 % smooth faces (100 %). Every
piece was a straight extrusion of a rounded rectangle, and joints had no bands.
*Why:* I judged roundness by the big rims only, added detail by adding parts, and had one
shape-making move (extrude an outline). My gate looked; it never measured.
*Fix:* `jamnova_kit.py` (`chamfer`, `block`, `loft`, `lathe`, `collar`, `stud`, `audit`),
`bin/jamnova measure`, targets in `art/references/MODELS.md`. The PC was not rebuilt (out of
scope; it awaits a verdict). → Rules 8, 9, 28–32, 34.

**L-025 — Measuring-tool faults caught on the first runs.**
*What:* two files with the same name (`gaming-pc.glb`, v2 and v3) overwrote each other in the
results; triangulated GLBs showed no chamfer strips at all.
*Fix:* the key gains the parent folder on a clash; triangles are paired back into quads
before strips are looked for. Compare like with like: a figure of 0 strips means "not
detected", not "no bevels".

**L-026 — Reference inspection left clutter in the live scene.**
*What:* looking at reference models in the open `gaming-pc-edit.blend` left an empty
collection and an unused material behind after the models were removed. The file was not
saved, so nothing on disk changed.
*Fix:* a throwaway collection, removed with its data, and no save. → Rule 33.

**L-027 — Threw away half of the reference.** (the user's correction)
*What:* I recorded the references' colours and textures as "do not take" because we deliver
grey, and never looked at them. The user corrected it: learn from them, apply only on request.
Separately, the new kit box-mapped UVs onto every mesh by default, which is an automatic
texturing step nobody asked for.
*Why:* I treated "not delivered" as "not worth knowing", and carried the UV call over from
the PC script without asking whether it was wanted.
*Fix:* `art/references/TEXTURES.md`; UVs in the kit are off unless asked. The PC's own build
script still box-maps (existing asset, left untouched). A rule about what to deliver is not a
rule about what to learn. → Rules 10, 11.

### 2026-12-04 — gaming PC, version 3 → version 4 (rebuilt with the kit, coloured)

**L-028 — What carried over from the study, and what the first build got right.**
*What:* the kit built the whole asset on the first run to exactly 3 × 2 × 3, and the swatch
mapping, atlas and spectrum strips worked first time. Pieces fell from 137 to 95, tertiary
from 56 % to 29 %, raw corners from 45 % to 30 %.
*Why it worked:* shapes were chosen per part before coding (loft, lathe, cut corners), and
the layout numbers were taken from v3 instead of re-derived.

**L-029 — First palette merged into one dark mass.** (caught on the first look)
*What:* shell, caps and frames were three near-blacks; only the lights read.
*Fix:* three clear steps (graphite caps, gunmetal shell, slate frames), lighter board, steel
feet. → Rule 35.

**L-030 — The audit flagged what could not be seen.**
*What:* raw corners 30 % and chamfer-to-piece 4 % after every visible edge was chamfered. The
rest were lining, glass, shell edges behind frames and the backs of embedded panels; the
chamfer figure divides by the middle dimension of large flat panels. Splitting many-sided
faces also raises the "flat cuts" figure.
*Fix:* none to the asset; the caveats are stated in the review. → Rule 36.

**L-031 — Zero-area triangles, twice.** (caught by the export check)
*What:* prep dropped 38 triangles and normals drifted 103 degrees: clamped chamfers meeting
rounded corners left zero-length edges. After welding those, 5 more went and drift was 90
degrees: the exporter ear-clipped many-sided boolean faces whose corners lie in a line.
*Fix:* in the kit, weld and dissolve after every bevel, and split faces of five or more
sides with the beauty method (after UVs are assigned). Final: 14,426 → 14,426, drift 0.03
degrees. → Rule 37.

**L-032 — Atlas written to the wrong folder.**
*What:* the workspace root was one `dirname` short, so the atlas went to `pipeline/assets/`.
Removed. → Rule 38.

**L-033 — Studio recipe edited blind.**
*What:* `style_parts.luau` was rewritten for v4 (textured parts keep their look, glass made
see-through, collision on the shell only). The compile check failed because Studio was not
reachable, so it is unverified.

### 2026-12-05 — gaming PC version 5 and the desk set (ten assets, textured)

**L-034 — What the user had to point out on version 4.**
*What:* approved "broadly", at "approximately 90%". The rest: a back that was "too sporadic and
too asymmetrical"; over-smoothed edges under the feet; a tube that met the pump at a tangent;
z-fighting at the base control panel; roof rails too low to read as handles.
*Why:* I composed the front and the roof and filled the back; the 40-degree sharp limit let
shallow profile bends melt; the dark slot floor was a separate piece in the plane of the light
band; nothing in the gate measured coplanar faces or asked whether a part reads as its job.
*Fix:* v5: back in three centred zones, creases marked by `lathe`/`loft`, port nuts and
concentric bends, floors painted into the panel, rails 0.26 clear of the roof. → Rules 39–42.

**L-035 — Seven more near-coplanar layers nobody had seen.**
*What:* the first `kit.coplanar` run on the PC found the lining 0.015 from the shell, cavity
floors, the screen face, a belt 0.015 proud, slot floors 0.005 from the panel behind, and well
walls shared between deck and cap. The new assets had their own (monitor bezel and back
sharing side walls, mouse shell and buttons, shelf back panel, chair spine slot).
*Fix:* removed the lining (inner shell faces are painted dark), 0.02–0.03 of clearance
everywhere else. All ten assets now report nothing. → Rule 42.

**L-036 — A bevel filled two roof wells.**
*What:* after boolean and dissolve, the deck's top was one face with three holes; bevelling
its rim capped two of them, so two roof fans were covered. Found by the coplanar check.
*Fix:* `connect_verts_concave` on many-sided faces after every boolean. → Rule 44.

**L-037 — Two copies of one class.**
*What:* `gaming_pc.py` reloaded the shared module a second time; `isinstance(x, Piece)` then
failed in the keyboard build with an unrelated-looking error. → Rule 45.

**L-038 — Critique that only the family view gave.**
*What:* alone, the chair base, desk legs, drawer pulls, footrest and headset band passed; next
to the tower they were spindly, and the mouse was a featureless pebble. All thickened or
reshaped after the first group capture. → Rule 43.

**L-039 — The export checker's own faults.**
*What:* `check_glb.py` reported flipped faces on the mouse that were one plane rounding into
two buckets after prep's recentring. *Fix:* matching pairs are set aside and reported as
rounding pairs; normal matching looks in neighbouring cells. Unexplained and left: normals
drift 1.4 degrees on `PC_Case_Frames` and 0.7 on `Chair_Accent` through prep.

### 2026-12-05 — desk set, second pass (crisper; new keyboard, mouse, chair)

**L-040 — What the user had to ask for.**
*What:* "too soft, rounded or over-smoothed", "puffy", "blob-like keycaps", and more geometry
on the keyboard and mouse.
*Why:* the kit kept an edge hard only above 40 degrees. A chamfer on a square part is 45 and
stayed crisp; on a tapered or bellied part it is 35 and melted, so keycaps, the speaker and
every cushion went soft while the PC looked fine. The speaker had no hard edge at all. I had
also kept the keyboard and mouse simple against a budget nobody set (516 triangles for the
mouse).
*Fix:* `kit.bevel` marks both borders of every single-segment chamfer hard; the crease angle
for profile bends is 15 degrees, down from 24; cushions are firm, faceted layers. Keyboard: 67
flat-topped keys in a staggered layout on a wedge case. Mouse: chassis, palm cover and two
button plates along a hard shoulder line. → Rules 46, 47.

**L-041 — The mouse was back to front.**
*What:* its buttons pointed at the chair through the whole first pass. Found only when
rebuilding it. → Rule 48.

**L-042 — The chair, towards the user's reference.**
*What:* the first chair's back was a slab with a border ring and two pillows. The reference's
character is its outline (hip wings, waist, shoulder wings, head) and its padding breakdown.
*Fix:* one waisted outline for every layer; bolsters with wing blocks that stand forward;
quilted centre panels, straps, harness slots, loop armrests, inlaid base legs. The set's
violet stands where the reference has red. → Rule 49.

**L-043 — Checks that earned their keep again.** `kit.coplanar` found a slot floor 0.01 above
the cushion under it, a wing block 0.009 inside its bolster's wall and the mouse's lit seam
0.01 above the chassis. Its result can differ by position: run it through `check(slug)`.

### 2026-12-05 — style experiments after Desk V2, set aside

**L-044 — Three reinventions, then back to the baseline.**
*What:* after Desk V2 the user gave new references and notes three times (ART_STYLE C20–C22).
Each time I rewrote the whole style to answer the latest note: angular and faceted with
hand-painted textures, then "selective exaggeration", then a hybrid. Two speaker studies and a
texture painter were built; the user judged each a step in the wrong direction and chose Desk
V2 as "the strongest version artistically" (C23).
*Why:* I treated a note about one fault as a mandate to replace the style, applied each new
rule to every part, changed things that had just been praised, and rebuilt when asked only to
record.
*Fix:* everything restored to the Desk V2 state; the experiments are kept in git
(`archive/style-experiments-2026-12-05`), not in the working tree. → Rule 50.

### 2026-12-05 — gaming chair, third version, and the asset lineup

**L-045 — What the user had to ask for on the chair.**
*What:* "smoother and cleaner" edges, "much closer to the reference", no forms over-sharpened or
over-bevelled until they look "awkward or inconsistent" (ART_STYLE C26).
*Why:* in the second pass I applied "crisper" (C19) to the upholstery too: every cushion rim a
hard-bordered facet, the outline a stepped polygon, wing blocks and inserts stacked on top. On a
seat that reads as awkward, not crisp. I had also followed the first chair reference loosely and
kept pillows, straps and inserts of my own.
*Fix:* one flowing outline, rims rolled in three steps, bolsters as single wedges, the new
reference's layout (bands, stripes, light strips along the bolsters, head slot, bucket seat,
arched armrests). Base, posts and hinge keep the single chamfer. No other asset touched; the
Desk V2 chair is kept (`gaming-chair-v2/`, `desk-set-v2.blend`, tag `baseline/desk-v2`).
First build passed `kit.coplanar` and the export check unchanged. → Rule 49.
*Verdict:* approved as built, 2026-12-05: "Approve chair v3" (ART_STYLE C27). One note, applied
to the thing named at the strength given, was accepted without a further round.

### 2026-12-04 — workstation setup (tool lessons worth keeping)

**L-012 — Leftover default cube.** The first test asset was built in a scene that still held
Blender's default cube, which intersected the model. The multi-view render caught it.
→ Rule 20.

**L-013 — Blender started from a script died with the shell.** Launch it through
`bin/jamnova blender` (which uses `open`), never as a child process.

**L-014 — Studio answers "no studios" for a moment after its MCP proxy starts**, and nothing
that needs Studio can be checked while it is closed. Wait for a session to attach; when Studio
is not running, say so instead of skipping the check silently.

## Not yet verified

Nothing below has been observed; treat it as a risk until it has.

- How any JamNova asset looks in Roblox Studio: lighting, Neon, transparent glass.
- Whether 0.02-stud stacked layers z-fight in Roblox at distance.
- What Studio's importer does with the 24-part textured GLB (names, pivots, the eight identical
  rotors, the embedded atlas, the glass material), and whether it keeps the baked normals.
- Whether a textured part set to Neon still shows its texture, and how painted light parts
  look under Roblox lighting.
- Rotor pivots: each rotor is centred on its axis in Blender, but the export bakes transforms,
  so the pivot in Studio will be whatever the importer chooses.
- `pipeline/roblox/style_parts.luau` (now for version 4) has never been compiled or run in
  Studio.


- The desk set in Roblox: ten textured GLBs sharing one atlas (each import would embed its own
  copy), object names now prefixed per asset (`PC_…`, `Desk_…`), which
  `pipeline/roblox/style_parts.luau` does not yet understand.
- How the set reads at play distance: judged from viewport captures only.

## Maintenance

When the log passes about forty entries, fold the oldest into their rules, move the detail to
`art/lessons-archive.md`, and keep this file short enough to read in full before a task.
