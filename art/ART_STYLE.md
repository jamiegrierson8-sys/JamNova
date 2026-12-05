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
| C20 | 2026-12-05 | Seven images (`references/primary/`): "These attached images represent almost exactly the artistic style I want. Treat them as our primary artistic references going forward." "Our current assets are technically good, but they look too generically cartoony." Wanted: "More defined, angular geometry." "Broad, flat chamfers rather than excessive rounding." "Deliberate use of sharp edges and selective smooth shading." "Exaggerated, sculpted silhouettes." "More variation in component shapes and proportions." "Rich, saturated colours." "Hand-painted textures with intentional edge highlights, gradients, shadows and surface details." "Strong contrast between adjacent surfaces." "Less reliance on repetitive trims, rounded rectangles and uniformly soft geometry." "Pay particular attention to the untextured reference. The underlying geometry is already highly stylised without relying on textures." "When texturing, I want a genuine hand-painted game-art aesthetic, rather than simply assigning colours and applying generic gradients." "Retain your existing technical modelling capabilities and toolkit, but revise our artistic framework substantially." "Artistic guidance, not a quality ceiling. Learn their shared characteristics rather than copying individual designs." | All work. The style standard is now these images; the KayKit models (C12) are second to them. Whether texturing is now the default was not said (open question 9) |
| C21 | 2026-12-05 | Of the style study (a speaker, hand-painted): "The new texture direction is much closer to what I want, particularly the painted highlights, saturated colours and defined edges. However, the geometry still needs stylistic refinement." "The hourglass silhouette is unnecessarily exaggerated. Stylisation should enhance the object's distinctive features rather than distort its entire shape." "The upper and lower rims are disproportionately thick. Stop relying on oversized trims to make objects look detailed." "The speaker drivers should be larger, more recognisable and more geometrically defined." "The rear and side details feel somewhat arbitrary. Details should have an apparent functional or artistic purpose." "The painted edge highlights are too uniform. Introduce more natural variation in their intensity and width." "Retain crisp edges, broad chamfers and selective smooth shading." "Use more polygons where they meaningfully improve the shape." "I want sophisticated, recognisable objects with selectively exaggerated features, not ordinary objects made cartoonish by excessive tapering, thick borders and decorative attachments." "Do not overhaul the entire asset set yet." | All work: the last sentence is the rule. The speaker notes are the worked example. The existing set stays as it is until told |
| C22 | 2026-12-05 | Of the second style study: "The latest texturing changes are a significant regression. The previous texture style was considerably better. The painted highlights are too thick, bright and uniform, the colours are excessively saturated, and the surface shading looks artificial. Revert to the previous texturing methodology." "Do not interpret hand-painted stylisation as outlining every edge or exaggerating every colour." Modelling: "a hybrid between the original gaming setup style and the latest artistic direction". Retain from the original: "Sophisticated, layered geometry." "Generous but controlled bevelling." "Smooth, rounded forms where appropriate." "Rich geometric detail." "Cohesive, premium-looking textures." "Natural and recognisable proportions." Retain from the newer: "More defined edges and flatter surfaces where appropriate." "Less excessive smoothing." "More deliberate shape language." "Stronger distinction between soft and hard surfaces." "More purposeful placement of geometric details." "Avoid both extremes. I do not want excessively rounded cartoon models, nor do I want overly angular, faceted models with exaggerated proportions and harsh textures." "Do not apply artistic techniques uniformly across every component. Use artistic judgement based on the object being modelled." "The original gaming PC is still a strong artistic benchmark. We should be evolving that style, not abandoning it entirely." "We will refine the artistic direction further using my own historical Roblox assets. Do not make additional sweeping stylistic changes or rebuild the entire set for now." | All work. This is the current statement of the style; where C20 or C21 pull further towards angular, faceted or saturated, C22 limits them |

**Not confirmed yet** (do not behave as if it were):

- The hybrid as written in section 2 and in A2, A3, A6, A7, A8, A12 and A15 is my reading of
  C22. No asset has been built to it. The style study still has the cut-corner, faceted
  geometry C22 rules out; it was not rebuilt, by instruction.
- "The previous texturing methodology" I read as the painter before its last change (thin edge
  lights), not the gradient atlas of the original set. Open question 15.
- Gaming PC v4 is approved "broadly" (C17) and "still a strong artistic benchmark" (C22): its
  method (kit forms, one wide chamfer per piece, layered geometry, features recessed into the
  form, three case values with spectrum lights) is the base to evolve. What to evolve away
  from: C17's five faults and the over-smoothing named in C19.
- The desk set's second pass was not judged piece by piece. C20 called the set "too generically
  cartoony"; C22 names what in "the original gaming setup style" is worth keeping.
- How I turned C19 into rules is mine: chamfer borders hard, profile bends over 15 degrees
  creased, soft shading only for parts meant to be soft.
- The palette (now in `pipeline/blender/builds/desk_set_common.py`) was my choice under
  "creative freedom"; v4's use of it was approved as "texture quality", the wood, violet and
  fabric swatches added for the set were not.
- The set's sizes (desk 9 × 4 × 2.95, the tower at two-thirds of its old size) are mine.
- The primary references (C20) remain the user's references. C22 says how far to take them:
  defined edges, flatter surfaces, deliberate shape language, soft against hard, purposeful
  detail; not angular faceting, exaggerated proportions or harsh textures. The reference models
  (C12) remain a construction reference. The user's own historical Roblox assets, promised in
  C22, will outrank my reading of both when they arrive.
- The numbers and techniques I took from the reference models are my reading of them. The
  user confirmed the models, not my measurements.

## 2. The two extremes, and the style wanted

C22 fixes the target between two faults I have committed in turn. (C3's "generic low-poly",
a real object with polygons removed, stays ruled out as well.)

| | Too round (ruled out) | Too angular (ruled out) | The hybrid wanted (C22) |
|---|---|---|---|
| In the user's words | "excessively rounded cartoon models"; "too soft, rounded or over-smoothed", "puffy" (C19); "too generically cartoony" (C20) | "overly angular, faceted models with exaggerated proportions and harsh textures"; "cartoonish by excessive tapering, thick borders and decorative attachments" (C21) | "evolving" the gaming PC's style, "not abandoning it" |
| Example | Desk set, first pass | Style study, versions 1 and 2 | Gaming PC v4 with its faults fixed and its edges better defined |
| Form | Every part a rounded rectangle | Every part cut-cornered; masses warped | "Sophisticated, layered geometry"; each part's shape chosen for what it is |
| Bevels | One soft bevel everywhere | Flat facets everywhere | "Generous but controlled": rounder where a part is soft, crisper where it is hard |
| Surfaces | Bulged and puffy | Faceted planes | "Flatter surfaces where appropriate", "smooth, rounded forms where appropriate" |
| Soft and hard | Everything soft | Everything hard | A "stronger distinction between soft and hard surfaces" |
| Proportion | Chunky by habit | Exaggerated | "Natural and recognisable" |
| Detail | One trim repeated on everything | Decoration added, or surfaces stripped bare | "Rich geometric detail" with "purposeful placement" |
| Texture | One flat gradient treated as finished | Every edge outlined, every colour pushed, artificial shading | "Cohesive, premium-looking": restrained highlights, controlled saturation |

"Do not apply artistic techniques uniformly across every component. Use artistic judgement
based on the object being modelled." Every convention in section 3 is therefore a choice made
part by part (A15), not a setting applied to an asset.

**Stylised, not cartoonish (C21, still in force).** "Sophisticated, recognisable objects with
selectively exaggerated features, not ordinary objects made cartoonish by excessive tapering,
thick borders and decorative attachments."

| Ruled out | Wanted |
|---|---|
| The whole shape warped: hourglass bodies, heavy tapers | The overall shape stays what the object really is |
| Thick rims, caps, plinths and borders to look detailed | Rims and bases at believable thickness |
| Plates, grips and bolts added to fill a surface | Every detail has an apparent function or a clear artistic purpose |
| Every part exaggerated a little | The one or two features that make it *that* object get the emphasis and the polygons |

## 3. Working conventions (assumed unless marked)

Numbers are starting points for a mid-size prop (2–6 studs). Scale them with the asset.

Since C8 and C15, assets are delivered in one neutral grey material with no UVs, and the user
colours them in Studio. A8, A9 and the painting method in `references/PRIMARY.md` apply
only when the user explicitly asks for colour, texture or materials on an asset; what always
matters at build time is which pieces must be *separate objects* (A10).

**A1 — Design for the gameplay camera first.** Players look down from above and behind a
5-stud character. The surface they see most is usually the top. The feature that identifies the
asset must be visible from an elevated three-quarter view, not only from the front.
*Evidence: gaming PC v1 had a plain roof and read as a dark box from above (L-002).*

**A2 — Silhouette and form (C6, C21, C22).** Natural, recognisable proportions: the overall shape
is the object's real shape, with no warping, hourglass or heavy taper. The geometry is layered
(a primary mass, secondary forms set into or onto it, accents) and the shape language is
deliberate: decide for each part whether it is a slab, a housing, a turned form, a cushion.
Emphasis goes to the one or two features that identify the object, and stays modest. No piece
is an untouched primitive (`kit.loft`, `kit.lathe`, `kit.hoop`), and no piece is distorted to
avoid being one.

**A3 — Bevels (C7, C13, C19, C22: "generous but controlled").** The default is the gaming PC's:
one wide chamfer about 12 % of the piece's middle dimension, with both borders hard so it
reads as a defined edge (`kit.chamfer`). From there it is chosen per part. Rounder (a two- or
three-segment bevel, rounded plan corners) where the part is soft or moulded: cushions, grips,
housings. Crisper (a narrow chamfer or a plain hard edge) where it is machined, thin or flat:
plates, keys, panel edges. Never the same treatment on every piece of an asset. Cut corners and
whole-part faceting are for objects that really are angular, not a house style.

**A4 — Minimum feature size.** Nothing smaller than 3 % of the longest dimension in its
smallest visible dimension (about 0.1 stud on a 3-stud prop). Anything smaller turns to noise
or shimmer at play distance: remove it or merge it into a bigger shape.
*Evidence: 0.05-stud LED dots and roof slats became moiré in the distance tile (L-003).*

**A5 — Depth over decals.** Anything on the outside that the camera can see edge-on has real
geometry: a raised chamfered plate, a recess, a puck. Flat coloured layers stacked a hair apart
are allowed only behind glass and for the picture on a screen. (L-004)

**A6 — Proportion (C6, C21, C22).** Natural and recognisable, a little chunky, nothing fragile
and nothing thinner than the minimum feature size. Rims, bases, frames and borders at
believable thickness. The features that carry identity may be somewhat larger than life and are
the most finely modelled parts of the asset.

**A7 — Detail (C12, C13, C21, C22: "rich geometric detail", "purposeful placement").** One to
three primary masses, four to fifteen secondary forms, and accents in small clusters at joints,
rims and ends, as on the gaming PC. Every detail has an apparent function or a clear artistic
purpose and is placed deliberately (A14); neither decoration to fill a surface nor surfaces
stripped bare. Features sit in the form (recesses, slots, wells) where the object has them and
stand proud where it does. Joints get a stepped lip, or a band where the object has one
(`kit.collar`). Polygons go where they improve a shape. A set may share components that do a
job; it does not get one trim on every asset (C20).

**A8 — Colour and texture (C16, C17, C20, C22; only when colour is asked for).** "Cohesive,
premium-looking". A small named palette with clear value steps; dark and neutral colours carry
most of the surface and saturation is kept for accents and focal features, rich but controlled
("excessively saturated" was rejected in C22, greys-only called generic in C20). No pure black
or white; shadows keep their colour. Texture is restrained: "Do not interpret hand-painted
stylisation as outlining every edge or exaggerating every colour." Two methods stand: the
painter in its first form (`jamnova_paint.py`: thin edge lights, a gradient in each face,
painted contact shadows) and the gradient atlas the gaming PC was approved with
(`references/TEXTURES.md`). Which to use on an asset is open (question 15).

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

**A12 — Shading (C9, C19, C22).** Smooth-shaded with baked weighted normals, so flat faces stay
flat and bevels carry the turn, and with hard borders wherever an edge is meant to be defined:
chamfer borders, profile bends over 15 degrees, character lines on a lofted body. Soft parts
are fully smooth and rounded, hard parts crisp and flat-faced, and the contrast between them
on one asset is intended. Whole-part faceting (`kit.facet`) only where the object itself is
faceted. Every cylinder has exactly 10 radial sides (C9).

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

**A15 — Judgement per part (C22).** Before building, list the asset's parts and decide for each:
hard or soft, bevel rounder / standard / crisper, flat or curved, plain or detailed. No
technique goes on every component, and no correction from the user becomes a new style applied
to everything: it adjusts the part or quality named, at the strength given (LESSONS rule 58).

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

This is the gaming PC's palette, "still a strong artistic benchmark" (C22). Keep its structure
(dark neutrals, a light metal, glow accents); base colours may carry more hue where the subject
suits it (C20), without becoming "excessively saturated" (C22).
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

1. ~~Faceted or smooth?~~ Answered 2026-12-05 (C22): neither as a rule; chosen per part.
2. **How far to push stylisation?** Partly answered: the roof fans that v2 added were kept, but
   had to be recessed (C7). Whether departures from a reference are welcome in general is open.
3. ~~Glow~~ and 5. ~~Palette~~: set aside. The user colours and lights assets in Studio (C8).
4. **Scale.** Is slightly larger than life right, or true to the 5-stud character?
6. ~~Standing or one-off?~~ Answered 2026-12-04: C8–C10 are "my existing requirements" (C13).
7. ~~One wide chamfer or a multi-segment round?~~ Answered 2026-12-05 (C22): "generous but
   controlled bevelling"; the wide chamfer is the default, rounder or crisper by part (A3).
8. **"High geometric detail".** I read it as richly shaped forms, not many small parts (A7).
9. **Is textured now the default?** "Typically in-game they will be textured" (C18) was said of
   the desk set, and C20 says how to texture ("when texturing"), not when. C15 still says grey
   unless asked. I keep asking per assignment until told.
10. **Set scale.** The tower was shrunk to two-thirds to sit on a 9-stud desk beside a 5-stud
    character. Right, or should the desk grow instead?
11. **Radial sides.** The primary references use about 6–8 sides on small round parts and 12–16
    on large rings; the rule is exactly 10 (C9). I keep 10 until told.
12. **Repeated parts.** I read "repetitive trims" (C20) as the belt, foot and slotted plate I put
    on every asset, and will drop them as a signature. Right?
13. **Wear.** Chips, cracks and dents on everything, or only where the subject suits it (stone,
    wood, weapons) and not on new electronics?
14. ~~The existing assets.~~ Answered 2026-12-05 (C22): no rebuild "for now"; the direction is to
    be refined first with the user's own historical Roblox assets.
15. **Which texturing was "the previous"?** I restored the painter to how it was before its last
    change (thin edge lights). If the gradient atlas of the original set was meant, say so.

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
- 2026-12-05 — C20 recorded: seven primary references; our work "too generically cartoony".
  Section 2 rewritten; A2, A3, A7, A8 and A12 rewritten for angular, faceted, broad-chamfered
  forms and hand-painted texture; the reference models moved to second place; open questions
  11–14 added. `references/PRIMARY.md` holds the reading and the techniques.
- 2026-12-05 — C21 recorded: stylised, not cartoonish. Selective exaggeration of an object's
  distinctive features; no whole-shape distortion, thick borders or decorative attachments;
  details need a purpose; painted highlights vary. Section 2 gains the distinction; A2, A6 and
  A7 rewritten. The asset set is not to be overhauled yet.
- 2026-12-05 — C22 recorded: avoid both extremes; a hybrid that evolves the gaming PC's style.
  The varied, thicker highlight strokes and the saturated palette are withdrawn and the painter
  is back in its first form. Section 2 rewritten around the two extremes; A2, A3, A6, A7, A8
  and A12 rewritten; A15 (judgement per part) added; the gaming PC restored as the benchmark.
  No asset rebuilt. Next input: the user's historical Roblox assets.
