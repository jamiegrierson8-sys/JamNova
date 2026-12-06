# Lessons archive

Log entries moved out of `LESSONS_LEARNED.md` on 2026-12-06, when the framework was
consolidated (ART_STYLE C33). They cover 2026-12-04 to 2026-12-06: gaming PC versions 1 to 5,
the study of the KayKit reference models, the desk set, the style experiments that were set
aside, the chair's third version, the nine PC tiers, and the workstation setup. Every rule
that came out of them is still in `LESSONS_LEARNED.md` under its number; this file is the
history behind those rules. Most of it was written inside the moulded-toy approach, before the
user's Roblox references arrived: read its artistic conclusions with that in mind.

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

### 2026-12-06 — nine PC tier towers (ART_STYLE C28; judged by C29, confirmed by C34: to be rebuilt in the new style)

**L-046 — A window cut through a corner, found only at the end.**
*What:* PC07 lost a triangle in prep and its normals drifted 70 degrees. The side-window cutter
reached 0.04 into the back wall and crossed the shell's rounded inner corner, leaving two vertices
on one spot. `kit.coplanar` and the viewport showed nothing.
*Why:* the opening was sized for the view, not checked against the wall it cuts; and I exported
all nine in one batch after inspecting them, so the export check came last.
*Fix:* the opening stops short of the corner; rebuilt and re-exported, 0.02 degrees. → Rule 51.

**L-047 — `kit.ring` failed on an angular outline.**
*What:* PC08's shell raised an `AssertionError`: the outer outline's 45-degree corners rounded to
two steps and the inset one's to one, so the two rings had different point counts.
*Fix:* `round_poly(..., segs=4)` on both. → Rule 52.

**L-048 — Values, again (rule 35), at both ends of the scale.**
*What:* the first low-end towers read olive, near-black and grey instead of beige, grey and white,
with navy steel backs; the first mid-range towers were black panels on a black body.
*Why:* swatches were picked as hex values, not looked at under the viewport's light beside their
neighbours; a light colour needs a light shadow end, and a black case needs gunmetal panels.
*Fix:* lighter gradients for the five pale cells, office backs in the case's own greys, mesh and
side panels in gunmetal. Rule 35 already says it: check values on the first look, every time.

**L-049 — Reference models consulted in name only.**
*What:* the three nearest KayKit models were imported into a throwaway collection but framed too
small to learn anything from; the build leaned on V5 and the kit. Reported as such.
*Next time:* frame each reference model on its own, solid and wireframe, before closing it.

**What worked:** V5's parts reused whole (fan, back layout, slots, feet, belts) kept nine towers
in one hand; `kit.coplanar` cleared six overlaps before anyone saw them; a diagonal row with a
copy of V5 at the end made the ladder and the benchmark visible in one capture. → T33, T34.

### 2026-12-04 — workstation setup (tool lessons worth keeping)

**L-012 — Leftover default cube.** The first test asset was built in a scene that still held
Blender's default cube, which intersected the model. The multi-view render caught it.
→ Rule 20.

**L-013 — Blender started from a script died with the shell.** Launch it through
`bin/jamnova blender` (which uses `open`), never as a child process.

**L-014 — Studio answers "no studios" for a moment after its MCP proxy starts**, and nothing
that needs Studio can be checked while it is closed. Wait for a session to attach; when Studio
is not running, say so instead of skipping the check silently.
