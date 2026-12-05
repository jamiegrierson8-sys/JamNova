# JamNova art style

The standard every JamNova asset is held to. Read it before any modelling, generation or
set-dressing task, and update it whenever the user gives artistic direction.

**Two kinds of statement live here and must never be mixed up.**

- **Confirmed** — the user said it. Quoted or closely paraphrased, dated, with its scope.
- **Assumed** — my working rule, chosen because nothing confirmed covers the point yet. It is
  followed by default, flagged when it drives a visible decision, and replaced the moment the
  user says otherwise.

An assumption never becomes confirmed by being repeated or by the user saying nothing. Only the
user's words move it.

## 1. Confirmed direction

| ID | Date | What the user said | Scope |
|---|---|---|---|
| C1 | 2026-12-04 | The goal is "cohesive, stylised Roblox environments". | All work |
| C2 | 2026-12-04 | Gaming PC: "stylised, roblox style"; "no fancy lighting or anything"; "it can be almost entirely grey blocked if you wish"; under 1,500 triangles; "make sure its roblox compatible". | The triangle figure is for that prop. The rest reads as general, but that reading is mine (see A10, A11). |
| C3 | 2026-12-04 | Assets must be "professionally stylised Roblox assets", not "generic low-poly modelling". | All work |
| C4 | 2026-12-04 | "Maintain a consistent visual identity across all JamNova assets." | All work |
| C5 | 2026-12-04 | Self-critique is expected: "Do not wait for me to identify every obvious visual mistake." The aim is to "progressively reduce the amount of manual artistic direction I need to provide". | How I work |
| C6 | 2026-12-04 | The style: "Premium stylised Roblox environmental art. Chunky proportions, generous bevels, layered geometry and strong silhouettes. Create detail through meaningful shapes rather than numerous tiny components." | All work |
| C7 | 2026-12-04 | "Increase bevel sizes significantly across the case and individual components. The edges should feel noticeably rounded and stylised." Features sit *in* the form, not on it: "Replace the protruding roof cylinders with recessed cooling fans"; a "recessed screen with a rounded frame"; "a continuous inset strip" instead of "disconnected decorative rectangles". | Said of the PC; I read it as general taste |
| C8 | 2026-12-04 | "Everything must be neutral grey. No colours, textures, emission or transparency materials. I will handle these in Roblox Studio." | Stated as a technical requirement of the PC pass; kept as the default for every asset until told otherwise |
| C9 | 2026-12-04 | "All cylinders must have exactly 10 radial sides." | As C8 |
| C10 | 2026-12-04 | "Join relevant static geometry according to intended Roblox colour and material. Keep independently coloured, transparent or animated components separate." "Reuse and duplicate geometry wherever possible." "Model one good fan and duplicate it." "Ignore the overall triangle budget for now, but avoid wasteful geometry." | As C8; the budget waiver is "for now" |
| C11 | 2026-12-04 | "Do not render, create cameras, configure lighting or prepare presentations." "Work efficiently. Use simple modelling techniques." "Prioritise fast turnaround and meaningful artistic improvements. Do not undertake additional work beyond the requested changes." | How I work |
| C12 | 2026-12-04 | Of the reference models in `references/models/` (three KayKit packs): "These assets represent the standard of stylised 3D modelling I want you to achieve." To learn from them: "bevel widths relative to component dimensions", "exaggerated proportions and rounded shapes", "layering of primary, secondary and tertiary shapes", "interesting silhouettes", "how artists prevent models from looking like collections of basic primitives", "how geometric detail is distributed without creating visual clutter". "Consult relevant reference models when creating new assets." | All work. Their textures are to be learned from too (C14) but applied only on request (C15); side counts stay the user's rule (C13) |
| C13 | 2026-12-04 | "Preserve my existing requirements: neutral-grey geometry. Exactly 10 radial sides for cylinders. Generous, visually significant bevels. High geometric detail. Logical mesh grouping for independent Roblox colouring. No strict overall triangle budget for now. Fast modelling iterations." | All work: this makes C8–C10 standing rules. "High geometric detail" is new; how I read it is in A7 |
| C14 | 2026-12-04 | "One correction to my previous artistic direction: I want you to learn from the textures and materials in the reference library, not ignore them entirely." What to learn: palettes and colour separation, stylised shading, painted highlights and shadows, atlas organisation and UV mapping, "how textures complement geometry", "how artists communicate surface detail without additional geometry", "how different materials are represented in stylised art". | Knowledge, kept in `references/TEXTURES.md` |
| C15 | 2026-12-04 | "Texturing must remain strictly opt-in. All models must be neutral grey by default. Only apply textures, colours or materials when I explicitly request them. Do not automatically unwrap UVs, create texture atlases or generate materials. Continue organising meshes for independent colouring in Roblox Studio. Do not use textures as a substitute for geometric detail when producing untextured models." "I want you to develop texturing as an additional capability, not introduce it as an additional step in every modelling assignment." | All work |
| C16 | 2026-12-04 | "Improve the existing gaming PC using the artistic principles, reference models and modelling techniques you have recently learned. I want a substantial improvement in artistic quality, geometric sophistication and stylisation." "For this assignment, I also want you to fully colour and texture the model": "a cohesive, premium gaming colour palette", "painted highlights, subtle shading and material separation where appropriate", "Make the RGB accents visually distinctive", "Ensure textures complement the geometry rather than compensate for insufficient detail", "Keep everything compatible with Roblox Studio". "This is an explicit request for texturing this particular asset. Neutral-grey geometry remains the default for future assignments unless requested otherwise." | The PC, version 4. The texture wishes are how to texture when asked; they do not make texturing a default |
| C17 | 2026-12-05 | Gaming PC v4: "approximately 90% of the way towards the artistic standard I want. I'm very happy with the progression, particularly the stylisation, bevelling, layered geometry, texture quality and overall proportions. The 11-minute turnaround is also acceptable." "Record version 4 as broadly approved in style and quality." What kept it from 100 %: a back that "feels too sporadic and too asymmetrical" and "needs more detail"; edges not "marked sharp where appropriate" ("the edges around the bottom of the feet are being over-smoothed and look silly"); a tube that "does not bend into the slot properly"; "Z-fighting at the bottom", "remove the overlapping geometry"; a rail that "should be slightly raised so it reads more like a handle". | The verdict is on v4. The faults are general: every side composed, crisp creases, clean joints, no coplanar faces, parts that read as what they are (A14) |
| C18 | 2026-12-05 | The desk set: "build a consistent themed set of assets", heroes desk, chair and PC tower, "as a consistent family, with shared proportions, detail language and reused components where appropriate". "Use textures for the assets in this set. Typically in-game they will be textured." Five in-game desk setups supplied as references "closer to the subject matter", to "improve the artistic direction, especially for gaming setup / desk environment assets". "For now, do not connect to Roblox Studio. I want to get the general art framework right first." "Focus on practical production output rather than long documentation." | Texturing: this set (C15's grey default still stands elsewhere until told otherwise; see open question 9). No Studio work until the user says so |
| C19 | 2026-12-05 | The desk set, first pass: "a strong result overall, but I want to push the style further in a more defined and intentional direction." "Some parts are a little too soft, rounded or over-smoothed." Push towards "clearer shape definition", "sharper edge transitions where appropriate", "flatter and more intentional surfaces", "less 'puffy' or overly softened forms", "more confident silhouette design". "This does not mean making everything hard-surface or harsh. It means controlling where forms are soft and where they should feel crisp and structured." Geometry: "Do not be overly conservative with geometry on important props" such as "the mouse", "the keyboard", "other close-view interaction props"; "Prioritise artistic quality first. We can optimise later." Keyboard: "flatter top surfaces", key edges "more defined and crisp", "more mechanical and intentional", no "blob-like keycaps". Chair: move "much closer" to a supplied racing-chair reference for silhouette, proportions, "side bolsters", "padding breakdown", "sharper, more sculpted upholstery forms"; "guidance, not a strict copy target". "Focus on artistic improvement, not a full redesign." | General taste (A3, A11, A12 changed); the keyboard, mouse and chair notes are about those assets |
| C20 | 2026-12-05 | Seven images given as "primary artistic references"; the set called "technically good, but... too generically cartoony"; asked for angular geometry, broad flat chamfers, saturated colour and hand-painted textures. | **Set aside by C23.** Not a working rule. The full text and the work it led to are in git, tag `archive/style-experiments-2026-12-05` |
| C21 | 2026-12-05 | Of the first style study: "sophisticated, recognisable objects with selectively exaggerated features, not ordinary objects made cartoonish by excessive tapering, thick borders and decorative attachments". | **Set aside by C23**, same tag |
| C22 | 2026-12-05 | Of the second style study: its texturing "a significant regression"; "Avoid both extremes"; "Do not apply artistic techniques uniformly across every component"; "The original gaming PC is still a strong artistic benchmark. We should be evolving that style, not abandoning it entirely." | **Set aside by C23**, same tag |
| C23 | 2026-12-05 | "Having reviewed the different iterations, I believe Desk V2 is the strongest version artistically. Let's revert to Desk V2 and use that as our baseline for further development." "Please restore the associated modelling methodology, artistic direction and workflow, rather than simply restoring the model itself. Preserve the existing versions in Git so that we can revisit them if necessary." "From this point onwards, I want us to iterate incrementally. Avoid making sweeping changes to the established workflow or artistic direction unless explicitly requested." "The objective is to refine what already works, not reinvent it." "For now, restore Desk V2 and its associated workflow without introducing any further artistic changes. We will evaluate improvements individually from there." | All work, and how I work. Desk V2 is the desk set's second pass. Everything below this table is as it stood when Desk V2 was built; it changes only one evaluated improvement at a time |
| C24 | 2026-12-05 | "To me the PC in V5 was / is perfect. The PC that is currently on the desk in the workspace is perfect." | The gaming PC as it stands in the Desk V2 scene (version 5, `gaming_pc.py`). Approved without reservation: the benchmark for the set, and not to be changed unless the user asks |
| C25 | 2026-12-05 | "I am a big fan of the texturing style used in desk v2 and pc v5." | How to texture when an asset is textured: the shared gradient atlas and palette of Desk V2 and PC v5 (`references/TEXTURES.md`, `desk_set_common.py`). It does not say when to texture (C15, open question 9) |
| C26 | 2026-12-05 | The gaming chair, with a new reference (`references/user/desk-setups/chair-rgb-grey-white.webp`): "Make the edges smoother and cleaner where appropriate. Push the design much closer to the reference image(s), while still fitting the established art style of the set. Be especially careful not to over-sharpen or over-bevel forms in a way that makes the chair look awkward or inconsistent. I want a cleaner, more faithful result." The presentation: "keep the existing desk scene" and add "a second presentation/composition where the scene assets are stripped out and shown individually", "separately in a row", the desk included: "a neat showcase / breakdown presentation, not a cluttered scene". How to work: "Focus on one change at a time. Do not overhaul the artistic direction. Do not degrade assets that are already working well." | The chair (its third version) and how the set is shown. Whether "smoother, not over-bevelled" is taste for all upholstery or for every asset is open (question 11); no other asset was changed |
| C27 | 2026-12-05 | "Approve chair v3" | The gaming chair's third version (C26), as it stands in the desk scene: approved. A verdict on that chair. Nothing was said about the asset lineup, or about where "smoother" applies beyond the chair (question 11) |

**Not confirmed yet** (do not behave as if it were):

- Gaming PC v4 is approved "broadly", "in style and quality" (C17): the method (kit forms, one
  wide chamfer, gradient atlas, spectrum lights) is a confirmed benchmark. The desk set's first
  pass was "a strong result overall" (C19): encouragement with a correction, not an approval.
  Its second pass, Desk V2 (crisper edges, new keyboard, mouse and chair), is "the strongest
  version artistically" and the baseline (C23): the version to refine, not a finished one.
- The chair's third version (C26: rolled rims, the grey, white and light-strip layout of the new
  reference, no violet) is approved as a whole (C27). That supports the choices it rested on,
  on this chair: no violet accent, a plain mark in place of the reference's logo, the Desk V2
  base and spine kept, upholstery smooth and hard parts crisp. The user has not stated any of
  them as a rule, so they stay my choices elsewhere.
- The asset lineup (C26) has not been judged.
- How I turned C19 into rules is mine: every chamfer a hard-bordered facet, profile bends over
  15 degrees creased, soft shading only for parts meant to be soft.
- The palette (now in `pipeline/blender/builds/desk_set_common.py`) was my choice under
  "creative freedom". Its use on Desk V2 and PC v5 is now liked as a whole (C25: "a big fan of
  the texturing style"); no single swatch has been singled out either way.
- The set's sizes (desk 9 × 4 × 2.95, the tower at two-thirds of its old size) are mine.
- The style standard is the reference models (C12, `references/MODELS.md`). The one image
  supplied so far is a *subject* reference (see `references/INDEX.md`).
- The numbers and techniques I took from the reference models are my reading of them. The
  user confirmed the models, not my measurements.
- How far to exaggerate proportions, and how closely to follow a reference when it conflicts
  with readability, are still open (section 7). Faceted versus rounded is settled: rounded (C7).

## 2. Generic low-poly versus professionally stylised

This is the distinction C3 asks for. The left column is what a model looks like when polygons
were merely removed from a realistic object; the right is what it looks like when it was
designed. The table is my understanding (assumed) until the user's verdicts sharpen it.

| | Generic low-poly | Professionally stylised |
|---|---|---|
| Starting point | The real object, simplified | A shape idea: one silhouette decision that makes it recognisable |
| Proportions | Real-world | Exaggerated and chunky: thick frames, oversized key features, nothing fragile |
| Edges | Razor 90° everywhere | Chamfered where the silhouette turns, so edges catch light |
| Detail | Even everywhere, often too fine for the camera | Three tiers: one big read, a few medium forms, a handful of accents; busy areas next to quiet ones |
| How detail is made | Coloured polygons lying on a surface | Depth: insets, raised plates, overlaps |
| Camera | Looks right from the modelling viewport | Designed for where the player's camera actually is |
| Colour | Pure black, pure white, unplanned saturation | A small named palette with clear value steps; saturation saved for the focal point |
| Consistency | Each asset its own style | Recognisably the same hand as its neighbours |

## 3. Working conventions (assumed unless marked)

Numbers are starting points for a mid-size prop (2–6 studs). Scale them with the asset.

Since C8 and C15, assets are delivered in one neutral grey material with no UVs, and the user
colours them in Studio. A8, A9, the palette in section 5 and `references/TEXTURES.md` apply
only when the user explicitly asks for colour, texture or materials on an asset; what always
matters at build time is which pieces must be *separate objects* (A10).

**A1 — Design for the gameplay camera first.** Players look down from above and behind a
5-stud character. The surface they see most is usually the top. The feature that identifies the
asset must be visible from an elevated three-quarter view, not only from the front.
*Evidence: gaming PC v1 had a plain roof and read as a dark box from above (L-002).*

**A2 — Silhouette and form (C12; the techniques are my reading of the references).** Filled
black, the asset must still be identifiable and must not be a plain box or cylinder. No piece
is an untouched primitive: boxes taper, bulge or lean (`kit.loft`), round forms are turned
profiles with a flare, waist, collar or lip (`kit.lathe`). Lids, rims and bases overhang what
they sit on, and every joint between two pieces is covered by a band, strap or stepped lip
(`kit.collar`). Not by added clutter.

**A3 — Bevels (direction confirmed by C7, C12, C13; numbers measured from the references).**
Every hard edge of every piece is chamfered, back rims and small parts included: at most 20 %
of feature edges stay raw (references 5–20 %; PC v3 had 45 %). The default is one 45-degree
chamfer about 12 % of the piece's middle dimension (references 5–19 %), smooth-shaded with
weighted normals, and since C19 kept as a flat facet with both borders hard whatever its angle
(`kit.chamfer`; before, chamfers on tapered parts melted). Small parts get proportionally fatter
chamfers than large ones. Plan corners of main bodies stay rounded (about 12 % of the shortest
main dimension). A two- or three-segment bevel is kept for the main silhouette rims of a hero
shape. *Assumed: that one wide chamfer meets "noticeably rounded" (C7). PC v3 used
multi-segment rims of 0.11–0.14 and still awaits a verdict; see open question 7.*

**A4 — Minimum feature size.** Nothing smaller than 3 % of the longest dimension in its
smallest visible dimension (about 0.1 stud on a 3-stud prop). Anything smaller turns to noise
or shimmer at play distance: remove it or merge it into a bigger shape.
*Evidence: 0.05-stud LED dots and roof slats became moiré in the distance tile (L-003).*

**A5 — Depth over decals.** Anything on the outside that the camera can see edge-on has real
geometry: a raised chamfered plate, a recess, a puck. Flat coloured layers stacked a hair apart
are allowed only behind glass and for the picture on a screen. (L-004)

**A6 — Proportion.** Frames, posts and slabs at least 6 % of the asset's size; rims, handles,
straps and legs about twice as thick as the real thing (as in the references); the two or
three features that carry identity enlarged until they are obvious; no part thinner than the
minimum feature size.

**A7 — Detail (C12, C13; figures measured from the references).** One to three primary masses,
four to fifteen secondary forms, and tertiary accents (rivets, bolts, buttons) for at most
about 40 % of the pieces, placed in clusters of two to five at joints, rims and ends. Large
faces stay calm. No separate piece shorter than about 0.08 of the asset's longest dimension.
Spend triangles on shape, in order: silhouette and chamfers, then big forms, then accents
(L-008); none on cuts that leave a face flat. *Assumed: "high geometric detail" (C13) means
richly shaped forms (profiles, steps, collars, layered secondary pieces), not a high count of
small parts, because the same brief asks for detail "without creating visual clutter" and the
reference models have few pieces. See open question 8.*

**A8 — Colour and value.** A prop uses at most ten flat colours, each a named swatch from the
palette in section 5. No pure black or pure white: the darkest shell colour is a charcoal whose
planes still separate under light, and true darks are kept for cavities and recesses so glows
have something to sit on. One or two saturated accents per asset, used on the focal features.
Squint test: shell, cavity and accents must separate into three clear tones.

**A9 — Glass.** Smoked, not tinted light: a dark colour at low opacity. A pale tint over a
dark interior turns milky and hides what is behind it (L-005).

**A10 — Surface and parts (C8, C10, C15).** One neutral grey material on everything; no colours,
textures, UVs, emission, transparency, baked lighting or lights. Detail is geometry: never
leave a surface plain for a texture to fill. Split where a colour will change: every colour
break needs its own piece or edge loop (two to four colour groups on a simple prop, in about
70 / 20 / 10 proportions, as the references do). Static geometry that will share a
Roblox colour and material is joined into one object; anything independently coloured (glow
strips, rings, accents, screen), transparent (glass) or animated (each fan rotor) stays a
separate object named for its role. Repeated parts are modelled once and duplicated; animated
duplicates share one mesh. Which pieces "will share a colour" is my judgement each time: say
how the asset was split when handing it over.

**A11 — Budgets.** Close-view interaction props (keyboard, mouse) get the geometry their
definition needs; quality first, optimise later (C19). Otherwise: hero prop up to 10,000 triangles, mid prop 1,500–3,000, filler 150–800.
When the user gives a figure for an asset, that figure wins. (C2 gave 1,500 for the PC; C10
then lifted it "for now": v3 is 11,244. Even without a budget, no hidden bevels, no rounding
on parts too small to show it, no detail the window never shows.)

**A12 — Shading (C7, C9, C19).** Crisp by default, soft by decision: a chamfer is a facet,
a profile that bends more than 15 degrees gets a hard ring, and a lofted body gets hard
character lines along its shoulders (`lines` in `desk_set.py`). `soft=True` is only for parts
meant to feel soft, and even upholstery is built firm and faceted (the chair's rims are rolled
instead since C26, approved on the chair by C27; whether that goes further is open question 11). Every face smooth-shaded (the references are 100 % smooth; PC v3
was 78 %), with edges over 40° kept sharp and face-weighted
normals baked in, so flat faces stay flat and the bevels carry the curve. Every cylinder has
exactly 10 radial sides (36° per side, so it shades round under the 40° limit).

**A13 — Faithfulness.** A reference fixes the subject, palette and signature shapes. It does
not fix proportions or where features sit: move or enlarge them when readability needs it, and
say so. Brand names, logos and mascots in a reference are not reproduced; a neutral placeholder
takes their place unless the user supplies their own artwork to use.

**A14 — Finish (C17).** Every side is composed, not filled: lay features out on a centre line or
a grid, in a few zones of matching width. Turned and lofted parts get a hard ring where the
profile bends (the kit does it); soft shading is for cushions. A tube or cable leaves its
fitting straight, through a nut or collar on the same axis, and only then bends. No two faces of
different pieces lie in one plane or within 0.02 stud of each other facing the same way
(`kit.coplanar` finds them). A handle has daylight under it.

## 4. Roblox specifics (assumed, engine behaviour unverified)

- 1 unit = 1 stud; a character is about 5 studs tall; props are usually modelled a little
  larger than life.
- Base at the origin, transforms applied, every face pointing outward (back faces are not
  drawn). Materials in Blender have back-face culling on so the viewport shows the truth.
- Materials in Studio: SmoothPlastic by default, Neon for `Glow…` parts, a transparent part for
  glass; applied by `pipeline/roblox/style_parts.luau`.
- Collision on the main body only, as a box.
- None of this has been checked in Studio yet (see `LESSONS_LEARNED.md`, "Not yet verified").

## 5. Palette (assumed; grows as assets are approved)

| Swatch | Hex | Use |
|---|---|---|
| Case | `#2B2F38` | dark hard-surface shells |
| CaseDark | `#14161B` | cavities, recesses, the inside of things |
| Internals | `#3A404B` | secondary panels and machinery |
| Metal | `#AEB6C2` | light metal, ports, plates |
| White | `#F2F5F7` | small highlights only |
| Glass | `#1E2F38` at 22 % opacity | smoked glass |
| GlowGreen | `#3DFF5E` | primary glow accent |
| GlowBlue | `#3F62FF` | secondary glow accent |
| Screen | `#0E4A52` | display background |
| ScreenUI | `#35B3C7` | display elements |

A new asset reuses these before adding a swatch; a new swatch is added here with its use.
Not applied to delivered assets since C8: this is only my proposal if asked to colour one.
If asked, follow the reference models' method in `references/TEXTURES.md`: value separation
before hue, shadows that shift hue rather than grey out, no pure black, saturation kept for
accents.

## 6. How this file changes

- **New direction from the user** → add or amend a row in section 1 with the date and their
  words, then rewrite any assumption it replaces and note the change in section 8.
- **Feedback on one asset** → decide whether it is about that asset or about taste in general
  (`QA.md`, "Feedback"). General taste goes in section 1. If it could be either, apply it to
  the asset, record it in section 7 as a probable preference, and ask once.
- **An approval** → the asset's renders move to "approved" in `references/INDEX.md`, and the
  assumptions it relied on are noted as supported by that approval (still not the same as the
  user stating the rule).
- **A rejection** → record what was rejected and why in `LESSONS_LEARNED.md`, and change the
  assumption that produced it.

## 7. Open questions for the user

Answer any of these in passing and it moves to section 1.

1. ~~Faceted or smooth?~~ Answered 2026-12-04: rounded (C7).
2. **How far to push stylisation?** Partly answered: the roof fans that v2 added were kept, but
   had to be recessed (C7). Whether departures from a reference are welcome in general is open.
3. ~~Glow~~ and 5. ~~Palette~~: set aside. The user colours and lights assets in Studio (C8).
4. **Scale.** Is slightly larger than life right, or true to the 5-stud character?
6. ~~Standing or one-off?~~ Answered 2026-12-04: C8–C10 are "my existing requirements" (C13).
7. **One wide chamfer or a multi-segment round?** The reference models use a single 45-degree
   chamfer, smooth-shaded. I now default to that and keep multi-segment bevels for hero rims.
8. **"High geometric detail".** I read it as richly shaped forms, not many small parts (A7).
9. **Is textured now the default?** "Typically in-game they will be textured" (C18) was said of
   this set; C15 still says grey unless asked. I keep asking per assignment until told.
10. **Set scale.** The tower was shrunk to two-thirds to sit on a 9-stud desk beside a 5-stud
    character. Right, or should the desk grow instead?
11. **Smoother where?** C26 asked for smoother, cleaner edges on the chair and warned against
    over-sharpening and over-bevelling. I applied it to the chair's upholstery only and left every
    hard part and every other asset crisp (C19). Should other soft or hand-held parts follow?
    The chair built that way is approved (C27); the question for other assets is still open.

## 8. Change log

- 2026-12-04 — File created. C1–C5 recorded from the user's three messages so far. A1–A13
  drafted from the self-critique of gaming PC v1 and the rework into v2. Nothing approved.
- 2026-12-04 — Refinement brief for the PC recorded as C6–C11. A3 (bevels), A10 (surface and
  parts), A11 and A12 (shading) rewritten to match; colour rules parked behind C8; open
  questions 1, 3 and 5 closed or set aside. Still nothing approved.
- 2026-12-04 — Reference models supplied as the style standard (C12) and the existing
  requirements restated (C13). A2, A3, A6, A7 and A12 rewritten from what the models measure
  (`references/MODELS.md`). Open question 6 closed; 7 and 8 opened. No JamNova asset approved.
- 2026-12-04 — Correction recorded: learn from the reference textures (C14), texturing strictly
  opt-in (C15). Findings in `references/TEXTURES.md`. A10 now also forbids UVs by default and
  says where to split for colour. The kit no longer makes UVs unless asked.
- 2026-12-04 — C16 recorded: gaming PC rebuilt as version 4 with the kit, coloured and textured
  on explicit request. Grey remains the default. Still nothing approved.
- 2026-12-05 — C19 recorded (crisper, flatter, more defined; more geometry on close-view props).
  A3, A11 and A12 changed with it.
- 2026-12-05 — First approval: gaming PC v4, "broadly", "in style and quality" (C17). Its five
  faults became A14. The desk set brief recorded as C18; open questions 9 and 10 added.
- 2026-12-05 — C23 recorded: Desk V2 is the baseline. This file, the lessons, the gate, the
  reference index and the kit were restored to their state when Desk V2 was built; C20–C22 and
  the style studies are set aside and kept in git (`archive/style-experiments-2026-12-05`).
  No artistic change was made in the restoration. From here: one improvement at a time.
- 2026-12-05 — C24 recorded: gaming PC version 5, as on the desk in the Desk V2 scene, is
  "perfect". It is the approved benchmark and is left untouched.
- 2026-12-05 — C25 recorded: the texturing style of Desk V2 and PC v5 is the one to use when
  an asset is textured. No change to the method.
- 2026-12-05 — C26 recorded: the chair rebuilt as its third version (smoother upholstery, the new
  reference's layout) and an asset lineup added beside the desk scene. A12 notes the chair's
  rolled rims; open question 11 added. No other asset, kit default or rule changed.
- 2026-12-05 — C27 recorded: the chair's third version is approved ("Approve chair v3"). The
  choices it rested on are noted as supported on this chair, not as rules; the lineup is still
  unjudged and open question 11 stays open. No asset, kit default or rule changed.
