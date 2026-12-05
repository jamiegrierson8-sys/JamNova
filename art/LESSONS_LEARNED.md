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
8. Bevels are generous but controlled. Default: one wide chamfer, about 12 % of the piece, with
   hard borders (`kit.chamfer`). Rounder on soft or moulded parts, crisper on machined, thin or
   flat ones; never one treatment for every piece. Settle the silhouette (the object's real
   shape) before adding any detail. (L-007, L-018, L-044, L-050)
9. Spend triangles in order: silhouette and bevels, big forms, accents. Count what the small
   details cost before building them, and make no cut that leaves a face flat. (L-008, L-024)
10. Deliver neutral grey: one material, no colour, texture, UVs, emission or transparency; the
    user colours in Studio. Texturing is opt-in: only when the user asks for it on that asset,
    and then hand-painted by `art/references/PRIMARY.md` (rule 53). Never leave detail for a texture to supply.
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

28. Before modelling, open the benchmark (gaming PC v4/v5, `art/references/INDEX.md`), then the
    primary references with their limits (`art/references/PRIMARY.md`). The reference models
    (`art/references/MODELS.md`) are for construction. (ART_STYLE C12, C20, C22)
29. No untouched primitives. Taper, bulge or lean every box (`kit.loft`, `kit.block`); turn
    every round form from a profile with a flare, waist, collar or lip (`kit.lathe`). (L-024)
30. Cover a joint with a stepped lip, or a band where the object has one (`kit.collar`). No
    oversized caps, plinths or borders. (L-024, L-048)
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
49. Upholstery is layers, not a pillow: shell, a welt in the accent colour, bolsters, wing
    blocks standing forward, panels with seams, accent inserts. (L-042)
50. Aim between the two extremes (ART_STYLE section 2): not uniformly round and puffy, not
    uniformly cut-cornered and faceted. The gaming PC is the style to evolve; the primary
    references add defined edges, flatter surfaces and deliberate shape language. (L-044, L-050)
51. Decide hard or soft for each part and make the difference visible: hard parts crisp-bordered
    and flat-faced, soft parts rounded and fully smooth. Facet a whole part only where the
    object is faceted. The form must read in plain grey before any colour goes on. (L-044, L-050)
52. Rich, layered detail, placed with purpose: recessed where the object is recessed, raised
    where it is raised. No single trim on every asset, no decoration, no bare stripped
    surfaces. (L-044, L-048, L-050)
53. When texture is asked for, keep it cohesive and restrained: thin highlights, saturation only
    on accents with dark and neutral colours carrying the bulk, shading that follows the form.
    Never a line on every edge or every colour pushed. Use the painter in its first form
    (`jamnova_paint.handpaint`) or the gradient atlas. (L-045, L-050)
54. Judge a painted texture under flat viewport lighting and open the texture image itself once
    (wasted space, blur, smears); then restore the viewport. (L-045)
55. Stylised, not cartoonish. Natural, recognisable proportions; emphasis only on the one or two
    features that make the object what it is, and modest. No hourglass or heavy taper, no thick
    rims or slabs, no decorative attachments. (L-048, L-050)
56. Every detail must be nameable by its job (handle, port, control, vent, seam) or have a clear
    artistic purpose. If it cannot be named, remove it. (L-048)
57. Before modelling, write one line: what the object is, and which features identify it. Check
    the grey capture against that line before anything else. (L-048)
58. Apply a correction at the strength and scope it was given. Change the thing named, leave
    what was praised exactly as it was, and compare before and after at the same framing
    before presenting. A note adjusts the style; it never replaces it. (L-050)
59. No technique on every component. List the parts and choose each one's treatment
    (ART_STYLE A15). (L-050)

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
    the table in `art/references/MODELS.md` for piece tiers and sizes; its raw-corner and
    chamfer targets no longer bind (ART_STYLE C20). The figures find faults; they do not prove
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
- **T25 — A signature that repeats.** *Withdrawn 2026-12-05: the user asked for "less reliance
  on repetitive trims" (rule 52).* The spectrum belt or bar, the turned steel foot and the
  three-slot plate appear on nearly every asset; that, more than the palette, makes the set
  read as one hand.
- **T27 — Hard lines on a soft loft.** Loft with `soft=True`, then mark the lengthwise edges
  through chosen section points hard (`lines`): shoulder and skirt lines on the mouse, a
  nearly flat top between them.
- **T28 — Wedges by slicing.** `kit.trim` cuts any prism with a tilted plane and caps it: the
  keyboard's sloped case with cut corners, keys built on the same tilted frame.
- **T29 — One silhouette, drawn once.** `round_poly` now rounds inward corners, so a waisted,
  winged outline is a single list of points that every layer of the chair's back reuses.
- **T26 — Measure overlap, don't look for it.** `kit.coplanar` clips same-facing faces against
  each other and skips buried ones. It found a covered roof fan that the viewport hid.
- **T30 — Painting from the model.** `jamnova_paint.handpaint` rasterises the UV layout with each
  texel's world position, normal and patch, then paints in 3D terms: distance to the nearest
  lit hard edge (highlight), to a crease (dark line), ray-cast occlusion (contact shadow),
  face light, height. Buried faces are left out of the layout. About 4 s per prop.
- **T31 — Cut-corner lofts.** `cutrect` outlines through `kit.loft`, then `kit.facet`: a faceted
  mass in three lines. For objects that really are angular; as a house style it was rejected
  (L-048, L-050).
- **T34 — Turned rings.** `kit.hoop` sweeps a closed profile round an axis: flanges, rolled
  surrounds, port flares. With `kit.lathe` for the parts that reach the axis, a driver is five
  short profiles. The surround alone is smooth-shaded: selective smooth in practice.
- **T32 — A plane on a leaning wall.** `lean(p0, p1, out)` (in `style_study.py`) gives a drawing
  frame on a sloped wall, so wells, inset panels and plates sit true to it.
- **T33 — Nicks.** A diamond across an edge, lofted to nothing both ways and cut out (`chip`).
  Reads as struck, and the painter lights its rim and darkens its floor without being told.

## Log

L-001 to L-023 (gaming PC versions 1 to 3) are in `art/lessons-archive.md`.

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

### 2026-12-05 — primary references, style study (no asset delivered)

**L-044 — What the user had to say.**
*What:* after two passes on the desk set: "technically good, but they look too generically
cartoony", with seven images as the style wanted: angular, broad flat chamfers, selective
smooth shading, pushed silhouettes, varied components, saturated colour, hand-painted texture,
"less reliance on repetitive trims, rounded rectangles and uniformly soft geometry".
*Why:* I had taken my form language from the first reference models and my own habits: every
outline an `rrect`, every edge chamfered alike, everything smooth-shaded, one trim set on every
asset as a "signature" (T25), greys with an accent, one gradient per piece. Each was defensible
alone; together they are the generic look. I also never asked what game the style should
belong to, and measured against models rather than against a picture of the result wanted.
*Fix:* ART_STYLE C20 and A2, A3, A7, A8, A12; `art/references/PRIMARY.md`; the kit gains
`facet`, `warp` and painted pieces; `jamnova_paint.py`; a speaker rebuilt as a test.
→ Rules 8, 30, 50–53.

**L-045 — The painter's first result.** (caught on the first looks)
*What:* blurry edge lines, crater-like dents with rims, near-black shadows, a dull glow, and a
third of the texture spent on faces nobody can see. Blender's studio lighting also darkened
the painted colours, so the first judgement was of the viewport, not the texture.
*Fix:* a crisp core line with a soft halo; dents without rims, counted per colour; a floor
under shadow values and more saturation in them; buried faces excluded from the layout; the
key light moved nearly overhead so no side goes dull; judged under flat lighting. → Rule 54.

**L-046 — Same path mistake as L-032.** `style_study.py` first wrote its texture under
`pipeline/assets/`: the root was one `dirname` short again. Caught by the printed path (rule 38
worked as a check, not as prevention). Count the levels from the file, every time.

**L-047 — A study that reloads the kit breaks the set.** `style_study.py` reloads
`jamnova_kit`; after running it, reload `desk_set` (which reloads the rest) before building
any set asset, or `Piece` exists twice (L-037 again).

**L-048 — Overshot into cartoonish.** (the user's correction to the first style study)
*What:* "The hourglass silhouette is unnecessarily exaggerated", rims "disproportionately
thick", drivers too small and undefined, rear and side details "somewhat arbitrary", highlights
"too uniform". "I want sophisticated, recognisable objects with selectively exaggerated
features, not ordinary objects made cartoonish by excessive tapering, thick borders and
decorative attachments."
*Why:* I read "exaggerated, sculpted silhouettes" as "distort the whole mass", and answered
"less reliance on repetitive trims" by swapping the old trims for bigger ones (cap, plinth,
grips, a bolted plate, nicks). I spent the shape budget on the box and left the drivers, the
only thing that makes it a speaker, small and simple. I never asked what each detail was for.
*Fix:* version 2: a stout, nearly straight cabinet; a woofer nearly the width of the baffle in
five layers; carry handles, bass port, terminal cup, volume knob; no nicks; highlight strokes
that vary. ART_STYLE C21, A2, A6, A7. → Rules 55–57.

**L-049 — Varied highlight strokes: rejected.** The user asked for "more natural variation in
their intensity and width"; I gave every stroke a random weight, brightness, swell and corner
dab, then raised all the floors when they came out thin. Result: "too thick, bright and
uniform". Withdrawn; see L-050.

**L-050 — Third overcorrection in a row.** (the user, on the second style study)
*What:* "The latest texturing changes are a significant regression. The previous texture style
was considerably better." "Do not interpret hand-painted stylisation as outlining every edge
or exaggerating every colour." And on modelling: "Avoid both extremes"; "Do not apply artistic
techniques uniformly across every component"; "The original gaming PC is still a strong
artistic benchmark. We should be evolving that style, not abandoning it entirely."
*Why:* each time the user named a fault I rewrote the whole style to its opposite and applied
the new rule to every part: soft became faceted everywhere, plain became hourglass and slabs,
"vary the highlights" became a new stroke system on a texture they had just praised. I also
changed a praised result without putting old and new side by side; the regression would have
been obvious. And I rebuilt and repainted when asked only to record a distinction.
*Fix:* painter restored to its first form; the study repainted with a calmer palette; ART_STYLE
C22, section 2 (two extremes), A15. The benchmark is the gaming PC again, adjusted, not
replaced. → Rules 8, 50–53, 58, 59.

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

- Whether the single wide chamfer and the gradient-atlas colouring (first used on gaming PC
  v4) are what the user wants: no verdict yet.

- The desk set in Roblox: ten textured GLBs sharing one atlas (each import would embed its own
  copy), object names now prefixed per asset (`PC_…`, `Desk_…`), which
  `pipeline/roblox/style_parts.luau` does not yet understand.
- How the set reads at play distance: judged from viewport captures only.
- Hand-painted textures (`jamnova_paint.py`): never seen in Roblox, never used on a large asset,
  on instanced parts sharing a mesh, or on scaled objects; no drawn graphics yet.
- Whether the second style study is the look the user means: no verdict.

## Maintenance

When the log passes about forty entries, fold the oldest into their rules, move the detail to
`art/lessons-archive.md`, and keep this file short enough to read in full before a task.
