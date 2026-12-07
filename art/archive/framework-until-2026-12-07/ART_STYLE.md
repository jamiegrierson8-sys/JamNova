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
| C9 | 2026-12-04 | "All cylinders must have exactly 10 radial sides." | **Withdrawn by C30** (2026-12-06): sides are now chosen from the form's size, purpose, silhouette and viewing distance. Assets built under it (the desk set, PC V5, the tiers) keep their 10 |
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
| C28 | 2026-12-06 | The PC tiers: "create nine additional PC models, each progressively more sophisticated, modern and visually impressive than the last", "a coherent progression system for a Roblox game. Players should immediately recognise that each successive PC is an upgrade over the previous one." "PCs 1–3 — Low-end: Older, inexpensive-looking computers. Use white, beige and grey colour palettes, boxier silhouettes, older ventilation designs and simple front panels… relatively simple geometry." "PCs 4–6 — Mid-range: … black cases, red or blue accents, improved ventilation, angular detailing… Begin introducing gaming-oriented aesthetics." "PCs 7–9 — High-end: … transparent side panels, visible internal components, illuminated RAM, graphics cards, cooling systems, RGB fans… The final PC should feel genuinely prestigious." "Adhere to the final artistic and technical decisions we established for PC V5. Use that model as the primary benchmark for modelling quality, proportions, geometric complexity, texturing and overall stylisation. Do not introduce a new artistic direction." "Preserve the previous texturing methodology, avoiding exaggerated painted highlights, excessive saturation and unnecessary edge outlining." "Increase geometric complexity deliberately rather than simply adding decorative noise." "Ensure each PC has a distinctive silhouette and visual identity. They should not merely be recolours." "Keep all nine models consistent in scale." Nine reference images "as inspiration… Do not attempt to reproduce them photorealistically; reinterpret them through our established artistic style." "Save each PC separately with clear, consistent naming, and preserve the original PC V5 without modification." "Make sure all of them are textured." | The nine tier towers (`pc_tiers.py`, `references/renders/pc-tiers/review.md`). The texturing request is explicit for these nine (C15 still stands elsewhere). What to avoid in texturing ("exaggerated painted highlights, excessive saturation and unnecessary edge outlining") and "complexity… rather than… decorative noise" read as general taste, in line with C25 and C6. **Judged by C29, as confirmed by C34**: technically sound, "slightly too bubbly, rounded and toy-like"; to be rebuilt in the new style |
| C29 | 2026-12-06 | "I'm happy with the technical quality of the assets you're producing, but I'm not entirely satisfied with the artistic style. The models are well constructed, sufficiently detailed and visually coherent. However, they feel slightly too bubbly, rounded and toy-like compared to the artistic direction I want to achieve." Three exports of earlier Roblox games supplied: "the building and modelling styles vary considerably between the references. This is intentional. I want you to learn from a diverse range of high-quality Roblox assets, rather than becoming overly specialised in one particular aesthetic." "Identify both the universal principles shared across the references and the artistic decisions specific to each style. Do not attempt to average all the styles into a single aesthetic. Instead, develop an understanding of multiple artistic approaches and when each is appropriate." "Use your findings to expand and refine your environmental artist skill. Where previous artistic assumptions conflict with the supplied references, give greater weight to the references." "I want to retain your current level of technical quality whilst significantly improving your artistic judgement, versatility and understanding of Roblox-specific modelling." "Do not generate any new assets until you have completed your analysis and presented your findings to me." | All work. Taste: less bubbly, rounded and toy-like. The references (`references/ROBLOX_GAMES.md`) outweigh my assumptions (A15–A17 below); they do not by themselves overturn earlier confirmed rows, and the conflicts are listed in open questions 13–15. It was said straight after the nine PC tiers were presented and **is the verdict on them** (confirmed by C34; I had left this open and the tiers stood as "awaiting a verdict" until then). Whether it also reopens PC V5, the chair or the desk set is not stated: no existing asset was changed |
| C30 | 2026-12-06 | Of the reference study: "Excellent analysis. I'm particularly happy that you've identified distinct artistic approaches rather than attempting to merge all the references into one style." "You have my approval to proceed with the new gaming PC as a test." "However, be careful not to overcorrect. I don't necessarily want to achieve the extreme geometric simplicity of some of the reference assets. The objective is to improve artistic judgement, not indiscriminately reduce complexity." "Retain your ability to produce sophisticated, detailed assets whilst being much more selective about where that complexity is applied." "You may also remove the fixed 10-sided cylinder rule. Determine the appropriate number of sides based on the object's size, purpose, silhouette and expected viewing distance." "Keep V5 untouched so we can directly compare the two approaches." "You should treat this as an evolution of your artistic capabilities, rather than a replacement of everything you have previously learned." | All work. Distinct approaches, not a merged style: confirmed. Complexity is to be placed selectively, not cut: the references' triangle counts are not targets. **C9 is withdrawn**: side counts are chosen per form. The test is one asset, a new gaming PC beside V5 (`references/renders/gaming-pc-hs/`); V5 stays as it is |
| C31 | 2026-12-06 | Of the hard-surface test PC: "a step in the right direction. It feels considerably more appropriate for Roblox than the previous bubbly version, but I also think we've overcorrected somewhat and sacrificed too much visual quality in the process." "Produce a significantly more polished iteration of this asset, using the new version as your starting point." "Do not be afraid to use more sophisticated geometry where appropriate. Cylinders, rounded components, bevels, smooth shading and gradients are all perfectly acceptable artistic tools. The previous issue was their indiscriminate application, not their existence." Examples: "PC fans should appear circular and have recognisable, well-defined blades." "Pipes, cables, buttons and screws should use appropriate cylindrical geometry." "Manufactured components can have subtle bevels and chamfers to communicate their construction." "Window frames should feel properly integrated into the chassis." "Large surfaces should have enough structural detail and value variation to avoid looking unfinished." "Internal components should feel deliberately modelled rather than excessively simplified." Also: "improve the overall visual depth, material separation, detailing and perceived quality". "You have freedom to make meaningful geometric changes. Do not restrict yourself to minor adjustments or assume that minimising triangle counts is always desirable." "The original version had several qualities worth preserving. Learn from both versions and exercise artistic judgement about which techniques are appropriate for each component." "The target is a high-quality, polished, stylised Roblox asset that feels intentionally designed, without the excessive roundness and inflated appearance of the original." Then: "compare all three versions and identify which artistic decisions are worth incorporating into your wider environmental artist skill. Avoid creating overly rigid rules from individual observations. We want to develop your artistic judgement and versatility, not simply replace one set of restrictions with another." | All work. The verdict is on the test PC (`gaming-pc-hs`): right direction, overcorrected. General: roundness, bevels, smooth shading and gradients are tools to be applied per component, not banned and not applied everywhere; triangle count is not a goal in itself; rules drawn from one asset are to stay loose. The revision is `gaming-pc-hs-v2`; the test and V5 are kept as they are |
| C32 | 2026-12-06 | Of the hard-surface revision (`gaming-pc-hs-v2`): "This is easily the strongest version so far. You've achieved a very good balance between visual quality, stylisation and Roblox suitability. I want to retain this as our new artistic benchmark, with a few minor refinements": "Top handles: Improve their mounting points slightly so they feel more naturally integrated into the chassis." "Fans: Introduce slightly more contrast between the blades, central hubs and surrounding housing to improve readability." "Internal components: Improve the separation between the GPU, motherboard and surrounding components through subtle colour and value variation." "Rear panel: Refine the arrangement of ports, ventilation and fasteners so the layout feels slightly more purposeful and representative of actual PC hardware." "Base: Give the feet or underside slightly more definition so the chassis doesn't appear to sit directly on the floor." "Surface treatment: Introduce a very subtle amount of additional tonal variation where it would improve depth and material distinction." "These are minor finishing touches. Do not substantially change the silhouette, proportions, bevel treatment or overall artistic direction." "I'm particularly happy with the balance between angular structural components and rounded functional components. This is a principle I want you to carry forward into other asset types." "Once completed, document the successful artistic decisions from this iteration process within your skill. Focus on transferable artistic principles rather than rules specific to PCs." "Preserve the current version for comparison." | The revision is the **new artistic benchmark** (approved, with six finishing touches asked for). General taste, all asset types: **angular structural components, rounded functional components**. The refinements are built as `gaming-pc-hs-v3`; the revision is kept as it is. V5 and chair v3 stay approved and unchanged; whether they are to be redone in the new benchmark's approach has not been said (open question 14) |
| C33 | 2026-12-06 | Of the refined benchmark (`gaming-pc-hs-v3`): "This is perfect. I'm extremely happy with the final result, and I consider this asset officially approved." Then, to consolidate: "Review the entire progression from the original bubbly PC, through the reference-informed angular version, to the final approved model. Identify why each iteration succeeded or failed, and incorporate the resulting lessons into your artistic framework. In particular, preserve your understanding of: Selective bevels and controlled edge treatment. Appropriate use of cylindrical, curved and angular geometry. Geometry that follows function and material. Visual hierarchy, proportions and silhouettes. Material separation, colour variation and shading. Meaningful geometric complexity rather than unnecessary detail. Balancing visual sophistication with Roblox suitability. Choosing appropriate artistic approaches for different asset types." "Update anything that conflicts with what we have learned. Remove or supersede outdated assumptions, particularly those responsible for the excessively bubbly aesthetic or the subsequent overcorrection towards excessive simplicity." "Where appropriate, improve reusable modelling utilities so that future assets benefit programmatically from these lessons." "Avoid creating rigid universal rules from decisions that were specific to this PC. The objective is transferable artistic judgement." "Preserve this final approved PC as a reference asset and document why it represents the desired balance of quality and stylisation. Retain the previous versions as historical comparisons where useful." "This is our new approved baseline. Future modelling tasks should benefit from everything we have learned today without requiring me to repeat the same artistic feedback." "Do not make any further changes to the approved PC itself." | `gaming-pc-hs-v3` is **approved without reservation and is the benchmark** (`references/BENCHMARK.md`); it is not to be changed. The framework as consolidated on this date (section 3, the skill, the kit) is the **approved baseline**, in place of Desk V2 (C23), whose assets stay approved as they are. The eight headings are what the framework must keep; its wording under them is mine |
| C34 | 2026-12-06 | Of the nine PC tiers, which the records still showed as awaiting a verdict: "already gave the verdict on the nine PC tiers last night as we changed the style to make the new one". Asked whether they are to be rebuilt: "yes, they need to be updated to the new style." | The nine tier towers (C28). **Judged**: C29 was their verdict (technically sound, too bubbly and toy-like), and the change of style that led to the benchmark (C30–C33) came out of it. **They are to be rebuilt in the new style**: the approved baseline and the benchmark `gaming-pc-hs-v3` (C33). The versions built on 2026-12-06 are superseded and kept as built. Nothing was said about PC V5, the chair or the desk set (question 14), or about what the rebuild keeps of the first nine (question 18) |
| C35 | 2026-12-06 | "I want you to remake the 9 PCs, considering extremely closely the PC that I called perfect last night." | The brief for the tiers' rebuild (C34): all nine, modelled closely on the approved benchmark `gaming-pc-hs-v3` (C33). Built as `pc-tier-01-v2` … `pc-tier-09-v2` (`pipeline/blender/builds/pc_tiers_v2.py`, `references/renders/pc-tiers-v2/review.md`), beside the first build. **Approved by C36.** It says how closely to follow the benchmark; it does not say which of the first build's concepts to keep (question 18). |
| C36 | 2026-12-06 | Of the tiers' second build, shown as a row of the nine towers with the benchmark at the end: "I approve of all 10." | `pc-tier-01-v2` … `pc-tier-09-v2` are **approved** assets, and the benchmark `gaming-pc-hs-v3` (C33) is approved again. Leave them as they are; new versions go beside them. "10" is read as the nine towers plus the benchmark in the row (my reading; no other tenth asset was shown). It approves these assets. It does not make their concepts, palette or the weaknesses I listed into rules, and the benchmark remains `gaming-pc-hs-v3`. The first build (`pc-tier-01` … `09`) stays superseded and kept. |
| C37 | 2026-12-06 | "Your next task is to create 10 cameras, each progressively more valuable, sophisticated and geometrically complex than the previous one. Use the artistic framework, modelling utilities and stylistic decisions we established for the final PC assets. Do not reinvent or modify our established artistic direction. Follow the supplied references for the general proportions, silhouettes and distinguishing features of each camera. The lower tiers should be simple consumer cameras, progressing through digital cameras, DSLRs, professional photography equipment and ultimately high-end cinema cameras. Ensure that: Every camera has a distinct, recognisable silhouette. Progression in value is visually obvious. Lens assemblies become increasingly detailed and sophisticated. Higher-tier cameras introduce additional physical components rather than relying exclusively on colour changes. Geometry, bevels, smoothing and texturing remain consistent with our established style. The models remain stylised Roblox assets rather than photorealistic replicas. Real-world branding is replaced with fictional branding where appropriate. Arrange all 10 cameras in a grid for visual inspection, as you did with the PCs. Apply everything you have learned so far. This task is intended to test the versatility of our existing artistic framework." And, in the user's own line with it: "Each camera needs to be able to sit on a stand, so also model a stand for each." Six reference images supplied (`references/user/camera-tiers/`). | The brief for a second family in the approved approach: ten cameras `camera-tier-01` … `10` and ten stands `camera-stand-01` … `10` (`pipeline/blender/builds/camera_tiers.py`, `references/renders/camera-tiers/review.md`). **Judged by C38: good, to be refined.** It confirms that the PCs' framework is the one to use for other subjects ("do not reinvent or modify"). It gives six references for ten tiers and does not say which tier each is, what the other four are, or what kind of stand: those are my readings, listed in the review. |
| C38 | 2026-12-06 | Of the first camera build: "The first iteration of the cameras is good. When viewed from a typical gameplay distance, they look particularly effective, and the progression between tiers is clear. However, when viewed up close, they feel slightly too simplistic, conservative and visually uninteresting compared with our PC assets. I want you to refine the existing cameras rather than completely remake them." Then six lists (proportions, colour, detailing, progression, stands, constraints), kept in full in `references/renders/camera-tiers/feedback-2026-12-06.md`, ending: "The goal is not to make the cameras more realistic. The goal is to make them more desirable, playful and interesting as unlockable equipment in a Roblox game. Once complete, present the updated cameras from both close-up and gameplay-distance perspectives so we can evaluate the improvements before incorporating any new stylistic lessons into our permanent framework." | The first build (`camera-tier-NN`, `camera-stand-NN`) is **not approved**: good at distance, too plain up close. The refinement is built beside it as `camera-tier-NN-v2`, `camera-stand-NN-v2` (`pipeline/blender/builds/camera_tiers_v2.py`). Asked for: exaggerated proportions (larger lenses, chunkier grips, pronounced buttons), considerably more colour between cameras (muted blues, reds, creams, whites; not saturation or painted highlights), purposeful detail particular to each camera, better lens glass, a selling point each, stands that carry the progression. Constraints: keep what works, keep the method, no sweeping change to the framework, judge at gameplay distance, the PC progression as the benchmark for personality. **It holds new stylistic lessons out of the permanent framework until the user has evaluated the result**: nothing from this round goes into the rules, the kit defaults or BENCHMARK.md before then. |
| C39 | 2026-12-06 | Of the refined cameras (second version), sent twice; the fuller second wording governs: "The camera models have improved geometrically, but they still feel visually flat. Do not substantially redesign the models. Instead, improve their colour design, material separation and surface readability. We should focus primarily on darker body colours with restrained accent colours. The Polaroid camera colours are fine and are directionally a good reference. However, the first camera currently looks too toy-like, almost like a Fisher-Price product, and the green telephoto camera also has a weak colour treatment." Goals, kept in full with the first wording in `references/renders/camera-tiers-v2/feedback-2026-12-06.md`: a hierarchy per camera (one dominant base, one supporting secondary, one restrained accent); "Prefer darker, more sophisticated palettes such as charcoal, black, graphite, dark navy, muted metallics and dark greys, with accents in red, gold, cream, silver, muted blue or similar tones"; no arbitrary colour placement; more contrast between component types (body shell, grip panels, lens barrel, lens rings, buttons and dials, display screens, mounts and support structures); "Display screens can contain simple stylised UI graphics such as recording indicators, battery icons, framing guides or abstract interface elements, but keep them subtle and readable"; materials that read (painted plastic or coated metal, darker rubberised grips, lens rings as "separate premium components", lens glass "more dimensional and visually appealing"); large flat faces broken up with "subtle panel transitions, seams, recesses or functionally meaningful details"; "Preserve the established stylised Roblox look. Avoid returning to the overly playful toy-like look from the previous iteration. Make restrained, tasteful improvements rather than dramatic redesigns or loud novelty styling." Ending: "Focus most strongly on improving the weakest colour treatments while preserving the stronger designs." | The second version (`camera-tier-NN-v2`, `camera-stand-NN-v2`) is **not approved**: geometry improved, colour still flat; tier 1 toy-like, tier 6's green weak; tier 3's colours fine and a direction. The models are kept; a third version beside it (`camera-tier-NN-v3`, `camera-stand-NN-v3`, `pipeline/blender/builds/camera_tiers_v3.py`) changes colour, material separation and surface detail only. C38's hold still stands: nothing from the camera rounds enters the rules until the user says so. |
| C40 | 2026-12-06 | Of the cameras' third version: "I approve all 10 cameras. Lets proceed." | The ten cameras `camera-tier-01-v3` … `10-v3` (`pipeline/blender/builds/camera_tiers_v3.py`, its atlas, exports and `camera-tiers-v3.blend`) are **approved** and are not edited from here on. The ten stands were shown in the same captures and were not named; I read them as going with the cameras (not confirmed). The weaknesses in the review were not asked to be fixed. |
| C41 | 2026-12-06 | "Your next task is to revisit our previous desk setup and recreate it using our newly established JamNova artistic style… Assets to recreate: Desk, Monitor(s), Keyboard, Mouse. Do not include PCs or chairs at this stage." "Use our latest successful PC and camera assets as stylistic benchmarks. Preserve the general identity of the original desk setup, but feel free to improve weaker design choices." Desk: "an interesting silhouette with substantial structural components… Avoid making it feel like a generic tabletop with four legs." Monitors: "slightly exaggerated thickness, interesting stands, defined bezels and convincing screen content." Keyboard: "sufficient geometric definition and readable separation… substantial and tactile." Mouse: "curvature, smoothing, proportions and separation between functional components." "Establish a cohesive colour palette across the entire setup… restrained accent colours." Present together as a setup and each asset separately, close-up and at gameplay distance; "Preserve the original assets so we can compare the old and new versions directly." "Each asset should remain a separate, reusable model." Ending: "Do not modify our permanent artistic framework until we have reviewed the results." In full: `references/renders/desk-setup-v3/brief-2026-12-06.md`. | A new build beside the Desk V2 assets, which stay as they are: `gaming-desk-v3`, `monitor-v3`, `keyboard-v3`, `mouse-v3` (`pipeline/blender/builds/desk_setup_v3.py`). No PC, no chair. Nothing is written into the rules, kit defaults, `BENCHMARK.md` or `LESSONS_LEARNED.md` until the user has reviewed it; I read that as covering the camera rounds' lessons too, since C38's hold was never lifted in words. |
| C42 | 2026-12-06 | Of the desk setup's third version: "This iteration is already very close, and the overall style, proportions and direction are working well. Do not redesign the set. I want a focused refinement pass only." Screens: "switch to a painted / texture-based screen treatment rather than using extra geometry to represent screen interface details… The screen content should feel like a graphic applied to the display surface, not separate physical geometry." Mouse: "The current mouse size is better and should be preserved. However, the overall shape of the mouse in the previous version was better. Use the previous mouse shape / silhouette as the main reference… Fix the errors present in the current new mouse. Pay attention to the side buttons, scroll wheel area, base separation and overall silhouette." "The keyboard is already strong." Desk and monitor "already close to the target". "This is a polish pass, not a new concept pass." "Keep the previous versions available for comparison." In full: `references/renders/desk-setup-v3/feedback-2026-12-06.md`. | Not an approval: the third version is judged very close and kept. A polish version beside it, `-v4` slugs (`pipeline/blender/builds/desk_setup_v4.py`): the screens become one painted graphic each in the atlas; the mouse is rebuilt on the Desk V2 mouse's form at the third version's size. I read "the previous version" of the mouse as the Desk V2 original (the only earlier mouse), and "the errors" as the ones visible in my captures (side buttons hanging under the shell, the oversized toothed wheel and tall mode button, no clear base line, a blunt nose); neither reading is confirmed. Desk and keyboard are not changed. The C41 hold on the permanent framework stands. |
| C43 | 2026-12-06 | Of the desk setup's fourth version: "I am very happy with the latest desk setup. Consider this version approved and use it as the primary quality and stylistic benchmark for your next task." Then the next task: "I want you to create 9 additional desk setups, giving us a total of 10, including the existing approved desk at tier 4." A suggested progression (starter, student, modern gaming, the existing desk, streamer, creator, elite battlestation, luxury, cyber, inferno), lists on progression, equipment (monitors, keyboards, mice, "Mouse mats where appropriate"; "Do not include PCs or chairs."), art and technique, kept in full in `references/renders/desk-tiers/brief-2026-12-06.md`, ending: "Present all 10 setups together at their true relative scales, alongside individual inspection views. Trust our established framework, exercise your artistic judgement and aim to produce a complete, commercially usable collection in one pass, similarly to our successful PC progression." | The five assets `gaming-desk-v4`, `monitor-v4`, `monitor-side-v4`, `keyboard-v4`, `mouse-v4` (`pipeline/blender/builds/desk_setup_v4.py`, its atlas, exports, `desk-setup-v4.blend`) are **approved** and are not edited from here on ("Keep this completely unchanged", "Do not modify the existing approved desk"); `desk_setup_v3.py`, which it imports, is therefore not edited either. They are the benchmark **for the ten desk setups**; whether they replace `gaming-pc-hs-v3` as the benchmark in general was not said, so `BENCHMARK.md` is not changed. The approval does not make the weaknesses or readings in its review into rules. The nine new setups are built beside it (`pipeline/blender/builds/desk_tiers.py`), tier 4 being the approved set as it is. The C41 hold ("Do not modify our permanent artistic framework until we have reviewed the results") is read as still standing for rules, kit defaults and lessons, since the review happened but no change was asked for (my reading). |
| C44 | 2026-12-07 | Of the ten desk setups' first collection: "The underlying modelling style is good, but several desk designs need improvement, particularly the progression and creative direction." General: "Make the desks chunkier, more substantial and geometrically interesting." "Improve silhouettes, structural details, colour contrast and material separation." "The desks themselves should communicate progression independently of the number of monitors." "Be more ambitious and creative with the higher tiers." "The mice MUST be smaller. They are disproportionately large across the collection. Use the manually corrected mouse size from our approved desk as the reference and verify the relative dimensions programmatically. This is a strict requirement." By tier: 1 "Good. Keep unchanged."; 2 "The white tabletop looks strange. Use a more natural wooden colour palette, similar to tier 1, while preserving its improved construction."; 3 "Too thin and generic. Give it more gaming-oriented personality and more substantial geometry."; 4 "Approved. Keep unchanged."; 5 "Probably the weakest desk in the collection. It looks like a significant downgrade from tier 4. Substantially redesign it…"; 6 "Also particularly weak. The monitor arrangement is good, but the desk itself is extremely uninspiring. Make it feel like a genuinely professional creator setup."; 7 "Good foundation, but the right-hand extension feels unnecessarily empty. Improve its visual interest and functionality."; 8 "My favourite of the new desks. Preserve its luxury aesthetic, colour palette and general design. Only make minor refinements where necessary."; 9 "Not futuristic enough. Push the geometry, technology, lighting and peripheral designs considerably further."; 10 "Not volcanic enough. Introduce stylised obsidian rock formations, molten lava channels and glowing structural elements. The volcanic theme should be immediately recognisable from the geometry alone." "For the final two tiers, stop restricting yourself to furniture that could realistically exist. These are aspirational endgame unlocks in a Roblox simulator." "Prioritise desks 5 and 6 for substantial redesigns, followed by 9 and 10 for stronger thematic designs." "Maintain our established JamNova modelling and texturing style. This is a creative design and progression problem, not a fundamental artistic style problem." "Preserve the previous versions for comparison and present the updated collection at its true relative scale." In full: `references/renders/desk-tiers/feedback-2026-12-07.md`. | Not an approval of the collection: the style stands, the designs are revised. Tier 1 is judged "Good" and tier 4 stays approved; tier 8 is the favourite. The first collection (`desk_tiers.py`, its 56 assets, exports, scene and captures) is kept as it is; the revision is built beside it (`pipeline/blender/builds/desk_tiers_v2.py`, `-v2` slugs, `references/renders/desk-tiers-v2/`). "The manually corrected mouse size" is measured, not assumed: in `desk-setup-v4.blend` the approved mouse's objects carry a hand-set object scale of 0.7483, which makes it 0.581 x 0.903 x 0.336 studs (the script and the export are 0.776 x 1.207 x 0.449). That is the reference. My readings, not confirmed: "Keep unchanged" for tiers 1 and 4 covers their desks, screens, keyboards and mats, while the strict mouse rule covers their mice too (tier 1's mouse is the same model built smaller; tier 4's mouse stands at the user's own scale and its export is not touched); the C41 hold on the permanent framework still stands. |
| C45 | 2026-12-07 | Of the ten desk setups, revised: "verdict on the revised collection is that im a fan". Before it, asked whether the approved mouse should be exported again at the hand-corrected size: "the current size is fine." | The revised collection (`references/renders/desk-tiers-v2/`, `pipeline/blender/builds/desk_tiers_v2.py`, the 18 `-v2` assets with the reused ones) is filed as approved. That is my reading of "im a fan" given as the verdict; the user did not use the word "approved" and named no tier, so no single desk is singled out as a benchmark by it and the weaknesses listed in its review stand as written. The export of `mouse-v4` stays the size the script builds. The first collection stays kept for comparison. No rule follows from this row; the C41 hold on the permanent framework is read as still standing. |
| C46 | 2026-12-07 | A new brief, with concept images: "I want to revisit our 10-camera collection using everything we have learned from our successful PC and desk collections. The previous cameras were technically good, but creatively too conservative. This time, I want a much more interesting, playful and memorable progression." Ten themes (starter, digital, instant, futuristic, water, chocolate, skull, royal, cyber, inferno), lists on progression, stands, art and technique, kept in full in `references/renders/camera-tiers-v4/brief-2026-12-07.md`. Among them: "Use our latest approved desk collection as the primary stylistic benchmark."; "Design your own tripods and stands."; "Preserve our previous camera collection for comparison."; "Do not update the permanent artistic framework until we have reviewed the results." | A fourth camera collection is built beside the earlier three (`pipeline/blender/builds/camera_tiers_v4.py`, `-v4` slugs, `references/renders/camera-tiers-v4/`); the approved third version (C40) and the two before it are not edited. The benchmark for this task is the approved revised desk collection (C45), which also confirms that C45 was an approval. The concept images are inspiration, not a specification ("exercise your own artistic judgement"). The hold on the permanent framework is restated: no rule, kit default, benchmark note or lesson changes. My reading, not confirmed: two of the images show tripods although the brief says they were left out; I treat those tripods as not binding and design the supports myself. |
| C47 | 2026-12-07 | On the fourth camera collection: "Overall, the camera collection is good, but I want a targeted improvement pass. Keep the successful designs broadly unchanged, while addressing the following". Individual changes: "Water: Replace this entirely with a Toxic Reactor camera. Incorporate containment chambers, glowing green fluid, pipes, reinforced panels and reactor-inspired geometry. Make it visually interesting and substantial."; "Skull: The skull should be the centrepiece of the asset. Model an actual smooth, three-dimensional skull rather than a flat skull-shaped decoration. Build the camera around this form."; "Inferno: The current design is underdeveloped for the final tier. Make it considerably more extravagant, with more substantial volcanic geometry, molten channels, layered rock formations and a more impressive cinema camera silhouette." General (ten points, kept in full in `references/renders/camera-tiers-v4/feedback-2026-12-07.md`): "Increase the use of smoothing across the collection. Currently, too many curved surfaces feel unnecessarily faceted and angular."; "Apply smooth shading selectively to curved surfaces, particularly lenses, cylindrical components, organic shapes and rounded housings."; "Preserve sharp edges and intentional hard-surface transitions where appropriate."; "Introduce slightly softer bevels where components currently feel excessively rigid."; "Increase the thickness of components where appropriate. Some parts feel too thin, fragile or insubstantial."; "Aim for chunkier, more substantial proportions without simply increasing the overall size of every asset."; "Introduce additional purposeful geometric detail where surfaces feel excessively plain."; "Make the higher-tier cameras feel increasingly sophisticated, extravagant and desirable."; "Maintain strong colour hierarchy and material separation." And: "These are controlled stylistic refinements. Do not overcorrect. We are not trying to return to excessively bubbly geometry or abandon our established hard-surface style. The goal is a better balance between sharpness, smoothness and thickness, resulting in more appealing, substantial Roblox assets. Use our approved PCs and desks as stylistic benchmarks. Preserve the previous versions for comparison and do not permanently update our artistic framework until we have reviewed the results." | The fourth collection is judged "good" with a targeted pass asked for: not an approval of it as final, and not a rejection. It is kept exactly as judged; the pass is a fifth version beside it (`pipeline/blender/builds/camera_tiers_v5.py`, `-v5` slugs, `references/renders/camera-tiers-v5/`). Tier 5 becomes a Toxic Reactor, tier 7 is rebuilt round a modelled skull, tier 10 and its support are redrawn; the other seven keep their designs and get the smoothing, bevel and thickness pass. The hold on the permanent framework is restated, so nothing here is a rule yet: no rule, kit default, benchmark note or lesson changes, and the smoothing is done inside the fifth script, not in the kit. My readings, not confirmed: which tiers get softer two-step bevels (1, 2, 3 and 6; the armoured, lacquered, rock and reactor tiers keep hard chamfers); glass on the reactor as a see-through material of its own. The fifth version awaits a verdict. |
| C48 | 2026-12-07 | With four modelling references (`references/user/modelling-methodology/`: a skull, a chocolate cake with icing drips, a boss blending into a plate, a shaped casing): "I have attached several modelling references demonstrating a recurring weakness in our current methodology. Study the underlying geometry and topology, not just the finished appearance. Notice how: The skull's anatomical features are integrated into a coherent mesh. The chocolate icing drips are constructed directly into the continuous icing surface. Mechanical protrusions can transition naturally into their surrounding geometry. Complex casings are deliberately shaped rather than assembled exclusively from primitive objects. Our current assets frequently look like assemblies of individual shapes rather than properly modelled forms. I want you to expand your modelling capabilities beyond primitive-based construction. Investigate and experiment with: Custom vertex and face generation. Connected edge loops. Profile-based mesh construction. Extrusion, inset and bridging operations. Boolean unions followed by appropriate topology cleanup. Subdivision and controlled smoothing. Organic mesh construction and continuous surface transitions. Do not simply join intersecting primitives into a single Blender object. That does not solve the underlying problem. Separate meshes remain appropriate for naturally separate physical components. The objective is not to minimise object count, but to improve the quality and coherence of individual forms. Use these references to develop reusable modelling techniques that can benefit our entire asset pipeline. Retain our established JamNova artistic style. These references are for modelling methodology, not artistic direction." | A criticism of method across the assets, and a request to investigate, not yet a rule. My reading: an experimental module beside the kit (`pipeline/blender/jamnova_forms.py`) covering each technique listed, shown on four study pieces each made twice, assembled as now and modelled (`pipeline/blender/builds/form_studies.py`, `references/renders/form-studies/review.md`, awaiting review). The kit, the rules and every approved or judged asset are untouched (C47's hold on the framework stands); applying the techniques to a collection waits for the user's word. |
| C49 | 2026-12-07 | On the form studies, with four more references (`references/user/modelling-methodology/` 05 to 08: two stylised skulls, glazed doughnuts, a hard-surface security camera): "The technical experiments are promising, but aesthetically the results are not at the standard of our previously approved assets. I think you have interpreted my feedback too literally. I do not want you to replace our established modelling methodology or force every asset into a single continuous mesh. I want you to expand your capabilities so you can choose the appropriate modelling technique for each individual form. Feedback on the demonstrations: Skull: The continuous mesh is an improvement, but the anatomy, proportions and silhouette are poor. Study the supplied skull references properly. Icing: The construction technique is much better, but the drips should have more natural curvature, thickness and rounded transitions. Camera: The integrated geometry is interesting, but we have sacrificed considerable artistic quality compared with our approved cameras. Casing: A promising construction technique, but do not interpret continuous geometry as a requirement to make everything rounded. Study the supplied references, including their underlying meshes where available. Identify how experienced artists construct complex forms while maintaining attractive silhouettes, appropriate topology and intentional surface transitions. Our objective is to expand our modelling toolkit to include: Custom mesh construction. Continuous organic geometry. Smooth and naturally integrated transitions. Controlled subdivision. Properly integrated recesses and protrusions. More sophisticated hard-surface construction. Selective use of sharp edges and smooth shading. Do not enforce these techniques universally. Use them where they produce a better result. Our approved PCs, desks and cameras remain the artistic benchmark. Better topology is not an excuse for worse-looking assets. After studying the references, apply these techniques to the actual skull and chocolate cameras. I want to evaluate complete assets rather than further isolated technical demonstrations. Preserve our existing versions and do not permanently modify the artistic framework until we approve the results." | The form studies are judged: promising technically, below the approved standard aesthetically, and read too literally. The correction: the kit method stays; the new techniques are extra tools chosen form by form, never a requirement for one mesh or for roundness, and looks come first. My reading of the work asked for: the skull camera (tier 7) and the chocolate camera (tier 6) rebuilt as complete assets in a sixth version beside the fifth, modelled forms only where they look better (the skull and its jaw, icing, cream, glaze), kit construction kept for the hard-surface parts. Earlier versions and the studies are kept as judged; no rule, kit default, benchmark note or lesson changes until the user approves. |
| C50 | 2026-12-07 | In reply to the sixth-version skull and chocolate cameras (first arrived cut off in point 4, then sent again in full; `references/renders/camera-tiers-v6/feedback-2026-12-07.md` keeps its layout): "There are several recurring weaknesses in your interpretation of our artistic direction and your modelling methodology that need to be addressed. 1. Contextual stylisation You frequently oscillate between excessively rounded, bubbly geometry and excessively flat, angular geometry. Neither should be treated as a universal artistic rule. Different assets, materials and individual components require different levels of curvature, smoothing, beveling and geometric exaggeration. For example: A PC chassis should predominantly use sharp, deliberate hard-surface geometry. A mouse should have a smooth, organic outer shell with defined panel separation. Chocolate icing should have soft, flowing, rounded geometry. A skull should have smooth organic curvature alongside defined anatomical features. A wooden tabletop should have broad flat surfaces with restrained bevels. A chair cushion should be considerably softer and rounder than its structural frame. Even within a single asset, there should often be a combination of sharp, rounded, flat and smooth surfaces. Do not interpret criticism of one component as an instruction to globally change our artistic style. 2. Cohesive mesh construction Too many of your assets look like collections of primitive shapes assembled together rather than deliberately modelled, coherent objects. You need to improve your ability to construct complex, continuous forms with natural transitions between different features. Use custom geometry where primitive shapes are insufficient. Develop connected topology that supports the intended curvature and silhouette. Integrate features into the surrounding geometry where appropriate. Avoid obvious intersections, disconnected shapes and unnatural surface transitions. Do not simply join multiple primitives into one object and consider the problem solved. Naturally separate mechanical components should remain separate. Continuous forms should be modelled as continuous forms. 3. Thickness and visual weight Some components are unnecessarily thin, fragile or insubstantial. Increase thickness where appropriate, particularly on structural components, handles, supports, casing sections and decorative features. However, this should be determined on a component-by-component basis rather than applying a universal thickness multiplier. 4. Artistic judgement Before modelling an individual component, consider: What material does it represent? Is it manufactured, organic, soft, rigid or fluid? Which surfaces should be flat or curved? Which edges should remain sharp? How should connected features transition into one another? Would increased thickness improve its silhouette? Which modelling technique is best suited to producing the intended form? Distinguish between geometric curvature, bevel width, mesh resolution and smooth shading. These are different tools that solve different problems. 5. Reference interpretation Study the actual construction, proportions, silhouettes and curvature of reference assets. Do not simply approximate recognisable features using primitive geometry. Understand how those features contribute to the overall form and how they should be constructed. A skull should resemble a properly stylised skull, not a sphere with eye sockets and a jaw attached. Icing should resemble a continuous flowing substance, not an assembly of overlapping blobs. 6. Framework improvements I want you to investigate why these weaknesses keep occurring and develop reusable modelling techniques and decision-making principles to address them. Do not globally change our existing geometry, smoothing or bevel defaults. Do not sacrifice artistic quality for technically improved topology. Equally, do not accept poor mesh construction simply because an asset looks acceptable from a distance. Our previously approved assets remain the minimum visual benchmark. The objective is to develop a flexible, sophisticated modelling methodology capable of producing different types of geometry within one cohesive artistic style. We are not establishing a universally bubbly style or a universally angular style. We are developing the artistic judgement necessary to know when each treatment is appropriate. These improvements should benefit our entire asset production pipeline, not just the current cameras." | General direction on method, and a request: find out why these weaknesses recur and develop reusable techniques and decision principles for the whole pipeline. My reading: (1) how round, sharp, flat or smooth a part is, is decided part by part from what the part is, never as one style for an asset or a collection, and criticism of one part is not an instruction about the rest; (2) a form that is one thing is modelled as one thing with its features worked into it, parts that are separate things stay separate, and joining primitives into one object does not count; (3) thin structural parts, handles, supports, casing sections and decoration get thicker, each judged on its own, never by one multiplier; (4) seven questions are answered for a part before it is modelled, and curvature, bevel width, mesh resolution and smooth shading are treated as four different controls; (5) a reference is studied for construction, proportion, silhouette and curvature, not for a list of features; (6) the work asked for is an investigation, tools and principles, offered as a draft: no geometry, smoothing or bevel default is changed, looks are not traded for topology nor poor construction excused by distance, and the approved assets stay the minimum. No verdict on the sixth-version cameras is stated, so they stay awaiting verdict. |
| C51 | 2026-12-07 | On the findings and the draft method (`references/modelling-method/`): "This is a much better investigation and direction. I particularly like that you have identified concrete architectural weaknesses, measured our previously approved assets, separated the stylistic controls and acknowledged the limitations of automated metrics. However, be careful not to overengineer the solution. The framework should facilitate better artistic judgement rather than introduce excessive bureaucracy or rigid classifications. Component briefs should be proportionate to the complexity and importance of the component. We do not need an extensive decision-making process for every simple screw, button or minor detail. The eight component categories should be useful starting points rather than restrictive classifications. You should be able to combine or depart from them when appropriate. Most importantly, artistic quality remains the ultimate acceptance criterion. Technical measurements should help identify potential weaknesses, not dictate whether an asset is aesthetically successful. Proceed with applying the proposed methodology to the skull and chocolate cameras as a seventh version. Compare the results against both the previous versions and our approved artistic benchmarks. I want to see genuinely improved complete assets, not merely evidence that the new methodology has been followed correctly. Do not permanently adopt the methodology or modify our established defaults until we have evaluated the results." | The investigation and its direction are accepted as a direction, not adopted: the method stays a draft and no default changes until the results are judged. Corrections to the draft: briefs in proportion to a component's importance (none needed for a screw or a button); the eight kinds are starting points that may be combined or left; measurements point at possible weaknesses and never decide whether an asset succeeds, which is judged by eye. The work asked for: the skull camera (tier 7) and the chocolate camera (tier 6) as a seventh version beside the sixth, compared with the earlier versions and with the approved benchmarks, and judged as complete assets on their looks. My reading: their supports are part of the complete asset and are reworked where they are weak. |
| C52 | 2026-12-07 | In reply to the seventh-version cameras (`references/renders/camera-tiers-v7/feedback-2026-12-07.md`; the bullet list is run together here): "I want to restart the 10-camera collection from a creative design perspective. Preserve the previous versions, but do not use their geometry as the foundation for this experiment. The fundamental problem is that the primary shapes are too predictable and lack artistic personality. This time, I want simpler designs with much more expressive geometry. Exaggerate proportions considerably where appropriate. Experiment with tapered, flared and cone-shaped lenses rather than straight cylindrical barrels. Introduce sloping surfaces, droops, curves, angled transitions and changes in thickness. Avoid constantly relying on rectangular bodies, parallel surfaces and predictable 90-degree angles. Make the primary forms interesting before introducing secondary details. Reduce the reliance on attached decorative components. Make the themes intrinsic to the shapes themselves. Use contextual judgement when choosing between smooth, rounded, angular and flat geometry. I would rather have five beautifully shaped components than fifty uninteresting components assembled together. The cameras should feel deliberately designed, expressive, cartoony and appropriate for a Roblox simulator. Retain our established colour and texturing methodology, but allow yourself considerably more freedom with the geometry and proportions. Before producing the entire collection, create three representative camera designs: one basic camera, one mid-tier themed camera and one extravagant endgame cinema camera. I want to evaluate the new shape language before committing to all ten designs. Do not permanently change our artistic framework yet." | A restart of the ten-camera collection as a design experiment, in reply to the seventh version (no separate verdict on it, so it stays awaiting verdict). The diagnosis is the primary shapes, not the finish. Earlier versions are kept and their geometry is not the starting point. Asked for now: three cameras only, a basic one, a mid-tier themed one and an endgame cinema camera, to judge the shape language before the other seven. Fewer, better-shaped components; the theme in the form, not in attachments; flared and tapered lenses; slopes, droops and changing thickness; the colour and texture method kept; no change to the framework. My reading: tier 1 (starter), tier 6 (chocolate) and tier 10 (inferno) as an eighth version drawn from nothing, with the existing atlases; cameras only, no supports, since three camera designs were asked for. |
| C53 | 2026-12-07 | Replacing C52 before its results were shown (`references/renders/camera-tiers-v8/feedback-2026-12-07.md`; the bullet lists are run together here): "I want to completely restart the camera collection from a creative design perspective. Abandon the previous themed concepts entirely. No chocolate, skulls, lava, water or other fantasy themes. Do not reuse the previous camera geometry. Instead, create a progression of conventional photography and cinema cameras with considerably more expressive, exaggerated and appealing proportions. The focus is shape design, not thematic decoration or geometric complexity. Experiment with tapered, flared and cone-shaped lens barrels rather than conventional straight cylinders. Introduce sloping surfaces, droops, curves and unexpected changes in angles. Vary the thickness of components where appropriate. Exaggerate important features to create more interesting silhouettes. Avoid excessive reliance on rectangular bodies, parallel surfaces and predictable right angles. Make the primary forms themselves visually appealing without relying on additional decorations. Create cohesive, deliberately shaped meshes rather than assemblies of generic primitives. Use a combination of angular and rounded geometry according to the needs of each individual component. Do not apply every stylistic technique to every camera. Exercise contextual artistic judgement. I would rather have five beautifully shaped components than fifty boring components assembled together. The progression should begin with basic consumer cameras and gradually evolve into increasingly extravagant professional photography and cinema equipment. Use interesting, sophisticated colour combinations, but do not rely on colours to compensate for uninteresting geometry. The target is expressive, cartoony Roblox equipment with strong silhouettes, substantial proportions and a recognisable identity. Initially, produce three entirely new cameras: A cheap consumer camera. A sophisticated photography camera. An extravagant professional cinema camera. I want to evaluate the underlying shape language before generating the remaining seven. Preserve our previous assets and do not permanently modify our artistic framework yet." | Replaces C52, sent while its first drafts were being built and before any was shown: the restart stands, and the themes go. The ten cameras become a progression of conventional photography and cinema cameras, from cheap consumer ones to extravagant professional equipment; the design effort goes into the primary shapes (tapered and flared lenses, slopes, droops, changing thickness, exaggeration, cohesive meshes, angular and rounded each where it suits), not into decoration or complexity, and not every device on every camera. Colour: interesting and sophisticated, never a substitute for shape. Asked for now: three new cameras, a cheap consumer camera, a sophisticated photography camera and an extravagant professional cinema camera, to judge the shape language before the other seven. Earlier assets kept; no change to the framework. My reading: an eighth version drawn from nothing as tiers 1, 5 and 10 of the new progression, cameras only, each with a new palette painted by the established atlas method; the chocolate and inferno drafts begun under C52 are set aside unshown. |
| C54 | 2026-12-07 | In reply to the eighth-version cameras, with one image and five asset packs; headed "Artistic and Technical Research" (in full, word for word, in `references/investigation-2026-12-07/request-2026-12-07.md`; excerpts here): "I want to temporarily stop asset production and conduct a comprehensive investigation into our artistic direction, modelling methodology and recurring weaknesses. We have achieved excellent results with our approved PCs and desks, but our recent camera experiments have demonstrated significant limitations and inconsistencies in your artistic judgement and modelling capabilities." "Our approved PCs and desks are extremely close to the artistic quality and style I want. They should remain the primary benchmarks for my personal artistic preferences. The additional references are intended to broaden your artistic understanding and technical capabilities, not necessarily replace our established style." "Our PCs, desks, cameras and other unlockable equipment are HERO ASSETS. They are not background props or incidental environmental objects." "They must be desirable, memorable and exciting." "Do not use the simplicity of ordinary environmental assets as justification for underdeveloped hero assets. I am willing to allocate more geometry, texture detail and production effort to these assets where it meaningfully improves their appearance." "One of our most persistent weaknesses is the tendency to interpret stylistic feedback as a universal rule. You frequently oscillate between excessively rounded geometry and excessively flat geometry, excessive detail and excessive simplification, or insufficient exaggeration and extreme distortion." "Do not attempt to reduce all of the supplied references into one universal style. Avoid establishing more rigid geometric defaults, numerical multipliers or mandatory stylistic treatments. Measurements can support your understanding, but they cannot replace artistic judgement." "Low-poly should describe the finished asset where appropriate, not impose an unnecessary restriction on the modelling process." "Many of your unsuccessful assets look like collections of primitive shapes assembled together rather than deliberately modelled, coherent objects." "Do not confuse joining separate objects with actually constructing a coherent mesh." "Do not assume that the existing framework is fundamentally correct simply because it has produced successful assets in the past. Equally, do not discard successful techniques unnecessarily." "Technical correctness does not imply artistic success." "Do not justify poor artistic results through technical accomplishments or adherence to instructions." "Do not create new production assets, modify our existing assets or change our permanent modelling framework during this investigation. Preserve everything that has already been approved. For now, I want you to study, analyse, investigate and document your findings. We will review the findings together before deciding how to proceed. The ultimate objective is not to create a more complicated procedural modelling system. It is to develop a versatile, artistically capable 3D production workflow that can reliably produce exceptional Roblox assets across a wide variety of categories." | A stop to asset production and a request for an investigation, not for an asset. Nine numbered sections: reference analysis; Roblox's artistic language; hero assets; contextual judgement; modelling capabilities; cohesive mesh construction; the existing framework; artistic evaluation; the expected outcome. No separate verdict on the eighth-version cameras, so they stay awaiting verdict; the message says the recent camera experiments showed limitations in my judgement and modelling. Direction it states, in the words quoted: the approved PCs and desks remain the primary benchmarks; unlockable equipment is hero work and may be given more geometry, texture detail and effort; no new rigid defaults, multipliers or mandatory treatments. Answered by `references/investigation-2026-12-07/investigation.md` (findings **awaiting review**; nothing adopted). No production asset was made, and no approved asset, script, export, rule, kit default, benchmark note or lesson was changed. |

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
- The nine PC tiers (C28) are judged (C29, confirmed by C34): technically sound, too bubbly and
  toy-like, to be rebuilt in the new style. The verdict was on their style. Their concepts,
  names, sizes, the light progression, gold for the top tier and the ten swatches added in their
  own atlas (beige, greys, off-white, black, red, blue, green, gold;
  `pipeline/blender/builds/pc_tiers.py`) are my choices and were neither praised nor faulted:
  what the rebuild keeps of them is open (question 18).
- The tiers' second build (`pc-tier-0N-v2`) is approved as nine assets (C36). The approval did not
  single out their concepts, silhouette ideas, names or the reused atlas, so those stay my
  choices if they come up for other assets; and nothing was said about the seven weaknesses in
  their review.
- The camera tiers and their stands (C37) were judged good but too plain up close (C38); the
  refinement was judged improved in geometry and still flat in colour (C39); the third version's
  ten cameras are approved (C40). Approval covers the cameras as built; it does not make rules of
  my choices if they come up for other assets: the base,
  secondary and accent given to each tier, the screen graphics as geometry, how far the proportions were pushed, the stands taking
  their camera's accent, and from before: the mapping of the six references
  to tiers 1, 2, 3, 4, 8 and 9, the four invented tiers (5, 6, 7, 10), the kind of stand, the
  invented mark, the camera atlas and the prop scale are all my choices.
- The Roblox game references (C29) are confirmed as references, and the study was called
  "Excellent analysis" with distinct approaches welcomed (C30). The detail of my reading is still
  mine: the approaches' names, the figures, the list of shared principles, the diagnosis of why
  my assets look toy-like, and A15–A17. One asset has been built with them (the test PC, below).
- The hard-surface line has its verdicts: the test "right direction, overcorrected" (C31), the
  revision "our new artistic benchmark" (C32), the refined version "perfect… officially
  approved" (C33). That approves the asset and supports the choices it rests on, on this asset:
  how narrow the chamfers are, the steel trims, the desk set's atlas in narrow stretches, the
  light scheme, the side counts, the triangle count, tabs and seated mounts, the back's layout.
  The user has stated one of them as a principle for other assets (angular structure, rounded
  function, C32) and named eight headings the framework must keep (C33). The wording of the
  framework under those headings (A15–A19, `roblox-styles.md`, `references/BENCHMARK.md`) is
  my reading of four versions of one manufactured object, and has not been tried on any other
  asset type.
- Whether C29's "too bubbly, rounded and toy-like" is meant to reopen PC V5 ("perfect", C24),
  the approved chair (C27) or the liked texturing (C25) is not said. They stand as approved.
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
designed. The table is my understanding (assumed), sharpened by the verdicts up to C33: the
first version of the right-hand column read "exaggerated and chunky" and "chamfered" as goals
in themselves, and that is where the bubbly look came from.

| | Generic low-poly | Professionally stylised |
|---|---|---|
| Starting point | The real object, simplified | A shape idea: one silhouette decision that makes it recognisable |
| Proportions | Real-world | Believable weight overall, with the one or two identifying features enlarged; nothing fragile, nothing inflated |
| Edges | Razor 90° everywhere, or one bevel on everything | Treated by how each part is made: raw where cut or built, a narrow chamfer where folded or machined, soft only where the thing is soft |
| Detail | Even everywhere, often too fine for the camera | Three tiers: one big read, a few medium forms, a handful of accents; busy areas next to quiet ones |
| How detail is made | Coloured polygons lying on a surface | Depth and construction: parts seated in pockets, seams, slots, fasteners; round where the part turns or flows |
| Camera | Looks right from the modelling viewport | Designed for where the player's camera actually is |
| Colour | Pure black, pure white, unplanned saturation | A small named palette with clear value steps; saturation saved for the focal point |
| Consistency | Each asset its own style | Recognisably the same hand as its neighbours |

## 3. Working conventions (assumed unless marked)

Numbers are starting points for a mid-size prop (2–6 studs). Scale them with the asset.

This section was consolidated on 2026-12-06 (C33). **3a is the framework for all new work.**
**3b is the moulded-toy approach**, which was the whole of this section until C29: its
conventions (chamfer everything, no plain boxes, everything chunky, smooth shading throughout)
are what produced the look the user called "slightly too bubbly, rounded and toy-like". They
are kept, unchanged, because the desk set, PC V5, the chair and the tiers were built by them
and must stay rebuildable, and because the approach is still available on request. They do
not apply to anything else. How the framework was arrived at, and the asset that shows it:
`references/BENCHMARK.md`.

Since C8 and C15, assets are delivered in one neutral grey material with no UVs, and the user
colours them in Studio. A8, A9, the palette in section 5 and `references/TEXTURES.md` apply
only when the user explicitly asks for colour, texture or materials on an asset; what always
matters at build time is which pieces must be *separate objects* (A10).

### 3a. The framework (all new work)

The user's eight headings (C33) and where each is answered: choosing an approach for the asset
type (A15); geometry that follows function and material (A16, A19); selective bevels and edge
treatment, and round, curved or angular geometry (A18, A19, A17 for side counts); hierarchy,
proportion and silhouette (A1, A16, A17, A13); meaningful complexity (A17, A4, A5); material
separation, colour and shading (A18, A19, A8, A9, A10); sophistication balanced against Roblox
suitability (A17, A11, A14, section 4).

**A15 — Choose the approach first (C29; my reading of the references).** There is no single
house look. Each assignment is built in one of four approaches, chosen from what the game
needs and stated when presenting: *faceted low-poly world* (outdoor worlds, props seen from
afar), *classic part-built* (stations and rooms the player stands in, the native Roblox look),
*dark hard-surface* (stages, modern interiors, electronics and machines), or *moulded toy*
(section 3b; only on request or to match an asset approved in it). The recipe
for each is in `.claude/skills/roblox-environment-artist/references/roblox-styles.md`.

**A16 — What holds in every approach (C29; measured from the references).** Form follows the
material: built and mineral things are flat planes with hard edges, grown and soft things are
rounded and smooth. A raw corner is where to start and a bevel is a decision with a stated job
(the outline of a main mass, a designed plane, how the part is made: A18); it is one flat
facet. The raw-corner share is a reading, not a pass mark (references 0.7–0.99; the inflated
PC 0.28, the stripped one 0.84, the approved one 0.48). A plain box is a legitimate shape:
taper, lean, step or break an outline for a reason, never bulge it by default. One value per
face is where colour starts (A18 says where it goes from there). Detail is a few separate chunky pieces with a real gap and a
small value step. Exaggerate the one or two identifying features and leave the rest plain.
Hand-made subjects get designed irregularity. Two or three colours per asset.

**A18 — The tool for each component (C31; my reading of four versions of one PC).** "Cylinders,
rounded components, bevels, smooth shading and gradients are all perfectly acceptable artistic
tools. The previous issue was their indiscriminate application, not their existence." So A16's
defaults (raw corners, flat values, plain boxes) describe where to start, not where to stop. The
approach settles the big forms; inside it each component is asked what it is: how it is made
(edge width), whether it turns or flows (round, with enough sides, smooth), where it meets its
neighbour (a seam, a trim, a gap), how large its plane is (one structural move; gradient
strength against size), how it is fixed on (construction makes it recognisable). Two failures
to steer between: inflated (V5) and stripped (the test). These are leanings from one
manufactured object, to be held loosely: "avoid creating overly rigid rules from individual
observations". Detail in `roblox-styles.md` section 2.

**A19 — What the benchmark teaches beyond its subject (C32; the first sentence is the user's
principle, the rest my reading).** Structural components are angular, functional components are
round: what holds or encloses is planar, what turns, flows, is gripped or pressed is properly
round. Beyond that, from what was approved and what still had to be asked for: attachments are
seated and visibly fastened; a moving part, its centre and its housing take three values;
layouts follow how the real thing is put together; a built thing has a stance (feet, a gap, a
shadow line); tonal variation is small and reads as depth; finish is judged at mounts, joints,
feet, fasteners and backs. Detail in `roblox-styles.md` section 2 and `references/BENCHMARK.md`.

**A17 — Complexity placed, not spread (C29, C30).** "Be careful not to overcorrect": the aim
is not the references' "extreme geometric simplicity" but being "much more selective about where
that complexity is applied" (C30). So: decide which one to three features carry the asset (on
a gaming PC: the fans, the lit interior, the vent and port fields) and build those with real
sophistication; keep everything else as plain as it can be, and let large faces stay empty.
The references' counts (median 450 triangles; filler 50–250, props 400–1,500, heroes
1,500–5,000) are where they sit, not a target or a cap: use them to ask what any excess is
for. A hero prop of mine may well carry several thousand triangles if they are in the
features that identify it. C19's "do not be overly conservative with geometry on important
props" stands. **Side counts** (C30): chosen per form from its size, purpose, silhouette and
viewing distance. My working scale: 6 for bolt heads and hex fittings, 8 for thin tubes,
small buttons and hubs, 12 for mid drums and secondary openings, 16 for a main ring or opening
that is lit or carries the identity, more only for a large canopy or a hero drum seen close.

**A1 — Design for the gameplay camera first.** Players look down from above and behind a
5-stud character. The surface they see most is usually the top. The feature that identifies the
asset must be visible from an elevated three-quarter view, not only from the front.
*Evidence: gaming PC v1 had a plain roof and read as a dark box from above (L-002).*

**A4 — Minimum feature size.** Nothing smaller than 3 % of the longest dimension in its
smallest visible dimension (about 0.1 stud on a 3-stud prop). Anything smaller turns to noise
or shimmer at play distance: remove it or merge it into a bigger shape.
*Evidence: 0.05-stud LED dots and roof slats became moiré in the distance tile (L-003).*

**A5 — Depth over decals.** Anything on the outside that the camera can see edge-on has real
geometry: a raised chamfered plate, a recess, a puck. Flat coloured layers stacked a hair apart
are allowed only behind glass and for the picture on a screen. (L-004)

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
definition needs; quality first, optimise later (C19). Otherwise, as a first guess: hero prop up to 10,000 triangles, mid prop 1,500–3,000, filler 150–800; the approved benchmark, a hero seen close, is 15,744. The count is neither a goal nor a fault (C31): ask what each thousand buys (A17).
When the user gives a figure for an asset, that figure wins. (C2 gave 1,500 for the PC; C10
then lifted it "for now": v3 is 11,244. Even without a budget, no hidden bevels, no rounding
on parts too small to show it, no detail the window never shows.)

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

### 3b. The moulded-toy approach (historical; only on request or to match an asset approved in it)

Drawn from the KayKit reference models (C12, `references/MODELS.md`). Read with the caveat
above: applied to every asset, these are the source of the bubbly look.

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

**A12 — Shading (C7, C19; C9 withdrawn).** Crisp by default, soft by decision: a chamfer is a facet,
a profile that bends more than 15 degrees gets a hard ring, and a lofted body gets hard
character lines along its shoulders (`lines` in `desk_set.py`). `soft=True` is only for parts
meant to feel soft, and even upholstery is built firm and faceted (the chair's rims are rolled
instead since C26, approved on the chair by C27; whether that goes further is open question 11). Every face smooth-shaded (the references are 100 % smooth; PC v3
was 78 %), with edges over 40° kept sharp and face-weighted
normals baked in, so flat faces stay flat and the bevels carry the curve. Every cylinder had
exactly 10 radial sides (36° per side, so it shades round under the 40° limit) until C30
withdrew the rule; side counts now follow A17.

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
12. **Tier sizes.** I read "consistent in scale" (C28) as one scale (V5's) with heights free to
    grow with the tier: 1.77 to 2.63 studs, the last a quarter taller than V5. Or should all nine
    fit one envelope? Still open, and now a question for the rebuild (C34).
13. ~~Side counts.~~ Answered 2026-12-06: the fixed 10 is removed; choose per form (C30).
14. **Does C29 reach the approved assets?** PC V5 is "perfect" (C24), chair v3 approved (C27),
    the Desk V2 texturing liked (C25); all three are in the moulded-toy approach that C29
    describes. Are they to be left as they are, or re-done in another approach? Answered for
    the nine PC tiers on 2026-12-06: rebuild them in the new style (C34). Still open for V5,
    the chair and the desk set, which stand as approved.
15. **Which approach for the rest of the desk family?** Answered for the gaming PC: dark
    hard-surface, finished component by component, approved (C32, C33). For the furniture and
    the other desk assets nothing has been said; my recommendation is the same judgement
    (planar structure, round function, seated parts) in whichever approach the scene uses.
17. **How far does the benchmark reach?** `gaming-pc-hs-v3` is the approved benchmark and the
    framework consolidated from it is "our new approved baseline" (C33). I take it as the
    standard for manufactured and built assets, its named principle (angular structure,
    rounded function) for all asset types, and the rest as judgement to be tested on the next
    subject. The tiers are to be redone to it (C34); whether the desk set and PC V5 are is not
    said (question 14).
16. **Colour on the test PCs.** Grey is the default and colour is opt-in (C15). The test had
    flat part colours; C31 judged it without objecting to them, named gradients as an
    acceptable tool and asked for "material separation" and "value variation", so the revision
    uses the desk set's atlas. Whether new assets outside this line are coloured by default is
    still open (question 9).
18. **What the tiers' rebuild keeps.** C34 says the nine tiers are to be rebuilt in the new
    style; C28's brief (the three bands, a distinct silhouette each, one scale, all textured)
    was not withdrawn. My working assumption until told otherwise: the same nine concepts and
    progression, in the dark hard-surface approach finished component by component as the
    benchmark is, textured, each as a new version beside the old one. C35 asked for "the 9
    PCs", so all nine were built and are shown together (not one at a time, as first assumed).
    **Settled for the tiers by C36**: the second build, which kept the nine concepts, is
    approved ("I approve of all 10.").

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
- 2026-12-06 — C28 recorded: nine PC tier towers built to V5's method, textured on explicit
  request, awaiting a verdict. No rule, kit default or existing asset changed; V5 untouched. The
  tiers have their own atlas (the desk set's layout, ten new swatches in cells a tower never
  used). Open question 12 added.
- 2026-12-06 — C29 recorded: the assets are "slightly too bubbly, rounded and toy-like"; three
  Roblox games supplied as a broad standard that outweighs my assumptions. Study in
  `references/ROBLOX_GAMES.md`. A15–A17 added and given precedence over A2, A3, A6, A7, A11 and
  A12, which are kept as the moulded-toy approach. No asset, kit default or confirmed row
  changed; conflicts with C9, C24, C25 flagged as open questions 13–15. No asset generated.
- 2026-12-06 — C30 recorded: the study approved ("Excellent analysis"), distinct approaches
  confirmed, a test gaming PC approved, "be careful not to overcorrect", the fixed 10-sided rule
  (C9) withdrawn, "an evolution… rather than a replacement". A17 rewritten: complexity is placed
  selectively, reference counts are not targets, side counts are chosen per form. Open
  question 13 closed, 16 added. V5 untouched.
- 2026-12-06 — The test PC built (`gaming-pc-hs`, dark hard-surface, flat colours, 5,026
  triangles), awaiting a verdict beside V5. No rule changed by it; V5, the kit and the desk-set
  module untouched.
- 2026-12-06 — C31 recorded: the test PC is "a step in the right direction" but "overcorrected…
  sacrificed too much visual quality". Round forms, bevels, smooth shading and gradients are
  tools for chosen components. A polished revision is to be built from the test and the three
  versions compared; rules from single observations are to stay loose.
- 2026-12-06 — The revision built (`gaming-pc-hs-v2`, 14,890 triangles, the desk set's atlas),
  awaiting a verdict; the three versions compared. A18 added (the tool for each component) as
  my reading, to be held loosely; A16 stays as the starting point. V5, the test, the kit and
  the desk-set module untouched.
- 2026-12-06 — C32 recorded: the revision is "easily the strongest version so far" and "our new
  artistic benchmark"; six minor refinements asked for, without changing silhouette,
  proportions, bevel treatment or direction; "angular structural components and rounded
  functional components" is a principle to carry to other asset types. The revision is kept;
  the refinements are a new version (`gaming-pc-hs-v3`).
- 2026-12-06 — The refined version built (`gaming-pc-hs-v3`, 15,744 triangles), awaiting a
  verdict. A19 added (what the benchmark teaches beyond its subject); open question 17 added.
  The revision, the test, V5, the kit and the desk-set module untouched.
- 2026-12-06 — C33 recorded: `gaming-pc-hs-v3` is "perfect… officially approved", the benchmark,
  and not to be changed; the framework is "our new approved baseline". Consolidation, at the
  user's request: section 3 reordered so the framework for new work (3a: A15–A19, A1, A4, A5,
  A8–A11, A13, A14) comes first and the moulded-toy conventions (3b: A2, A3, A6, A7, A12) stand
  apart as one approach; A16's "at least half its edges raw" replaced by a reading; the table
  in section 2 corrected ("exaggerated and chunky", "chamfered" as goals were the source of the
  bubbly look); A11 no longer reads as a cap. No confirmed row was altered. The benchmark and
  the progression are in `references/BENCHMARK.md`; the kit gained helpers for the framework
  (`edge`, `sides`, `seat`, `sunk`, `tone`, `values`, `audit(approach=)`); the lessons log
  before the Roblox reference study moved to `lessons-archive.md`.
- 2026-12-06 — C34 recorded: the nine PC tiers were judged by C29 (the user: "already gave the
  verdict… last night") and are to be rebuilt in the new style. A correction to the record, not
  a new build: C28 and C29's scopes, "Not confirmed yet", open questions 12, 14 and 17 amended;
  question 18 added; the tiers moved from "Awaiting verdict" to "Superseded" in
  `references/INDEX.md`. No asset, script, kit default or rule changed.
- 2026-12-06 — C35 recorded: the brief for the tiers' rebuild. Nine towers built as
  `pc-tier-0N-v2` on one shared chassis that follows the benchmark and reuses its fan, plates,
  back and interior (`pipeline/blender/builds/pc_tiers_v2.py`); the first build, the benchmark,
  the kit and both atlases untouched. "Not confirmed yet" and question 18 amended; the build
  added to "Awaiting verdict" in `references/INDEX.md`. No kit default or rule changed.
- 2026-12-06 — C36 recorded: "I approve of all 10." The tiers' second build is approved (the
  nine towers; the tenth in the row was the benchmark). C35's scope, "Not confirmed yet" and
  question 18 amended; the build moved from "Awaiting verdict" to "Approved benchmarks" in
  `references/INDEX.md`; its review's status updated. No asset, script, kit default or rule
  changed.
- 2026-12-06 — C37 recorded: the camera brief and the stand for each camera. Built as
  `camera-tier-01` … `10` and `camera-stand-01` … `10` (`pipeline/blender/builds/camera_tiers.py`),
  on the benchmark's and the tiers' plate, slot and chamfer code, with an atlas copied from the
  PC tiers' (two cells repainted: yellow, lens glass). References filed under
  `references/user/camera-tiers/`; the build added to "Awaiting verdict" in
  `references/INDEX.md`. "Not confirmed yet" amended. No approved asset, script, kit default or
  rule changed.
- 2026-12-06 — C38 recorded: the verdict on the first cameras (good at gameplay distance, too
  simplistic up close; refine, do not remake) and its six lists, kept in full in
  `references/renders/camera-tiers/feedback-2026-12-06.md`. The refinement is a second version
  beside the first. By C38's last sentence no new stylistic lesson enters the rules until the
  user has evaluated it. No approved asset, script, kit default or rule changed.
- 2026-12-06 — The camera refinement built to C38 as a second version (`camera-tier-NN-v2`,
  `camera-stand-NN-v2`; `pipeline/blender/builds/camera_tiers_v2.py` and a wider atlas beside
  the first). Review, before-and-after and gameplay-distance captures in
  `references/renders/camera-tiers-v2/`; listed under "Awaiting verdict" in
  `references/INDEX.md`. As C38 asks, no stylistic lesson from it was added to the rules, the
  kit defaults, `BENCHMARK.md` or `LESSONS_LEARNED.md`. No approved asset or script changed.
- 2026-12-06 — C39 recorded: the verdict on the refined cameras (geometry improved, "still feel
  visually flat"; darker colours with accents; a base, a secondary and one restrained accent per
  camera; clearer materials; something on the screens; tier 3's colours fine, tier 1 toy-like,
  the olive disliked), in full in `references/renders/camera-tiers-v2/feedback-2026-12-06.md`.
  A third version is built beside the second. No approved asset, script, kit default or rule changed.
- 2026-12-06 — The cameras' third version built to C39 (`camera-tier-NN-v3`,
  `camera-stand-NN-v3`; `pipeline/blender/builds/camera_tiers_v3.py`, atlas beside the second):
  the second version's models, recoloured to a base, a secondary and one accent each, with
  clearer materials, layered glass, screen graphics and a few seams. Review and
  second-versus-third captures in `references/renders/camera-tiers-v3/`; listed under "Awaiting
  verdict". By C38 no stylistic lesson from it was added to the rules, the kit defaults,
  `BENCHMARK.md` or `LESSONS_LEARNED.md`. No approved asset or script changed.
- 2026-12-06 — C40 recorded: the ten cameras' third version approved ("I approve all 10
  cameras. Lets proceed."). C41 recorded: the brief to recreate the desk setup (desk, monitors,
  keyboard, mouse) in the approved style, beside the originals, in full in
  `references/renders/desk-setup-v3/brief-2026-12-06.md`. Statuses updated in the cameras'
  review, `references/INDEX.md` and `CLAUDE.md`. No rule, kit default, benchmark note or lesson
  changed (C41's last sentence).
- 2026-12-06 — Desk setup, third version built to C41 and filed as awaiting verdict:
  `gaming-desk-v3`, `monitor-v3`, `monitor-side-v3`, `keyboard-v3`, `mouse-v3`
  (`pipeline/blender/builds/desk_setup_v3.py`, review `references/renders/desk-setup-v3/review.md`).
  The originals and everything approved are untouched. No rule, kit default, benchmark note or
  lesson changed.
- 2026-12-06 — C42 recorded: the desk setup's third version judged "very close… a focused
  refinement pass only" (painted screens; the mouse on the earlier mouse's shape at the new
  size). Its review and the index now say judged, not approved. No rule changed.
- 2026-12-06 — Desk setup, fourth version built to C42 and filed as awaiting verdict
  (`references/renders/desk-setup-v4/review.md`): painted screens, the mouse on the Desk V2
  mouse's form at the third version's size, desk and keyboard unchanged. The third version and
  the originals are untouched. No rule, kit default, benchmark note or lesson changed.
- 2026-12-06 — C43 recorded: the desk setup's fourth version approved and named the benchmark
  for the next task, ten desk setups (brief in `references/renders/desk-tiers/`). Its review, the
  index and CLAUDE.md now say approved. No rule, kit default, benchmark note or lesson changed.
- 2026-12-07 — The ten desk setups built to C43 and filed as awaiting verdict
  (`references/renders/desk-tiers/review.md`): nine new setups, 56 assets, beside the approved
  setup, which is tier 4 and was not touched. No rule, kit default, benchmark note or lesson
  changed.
- 2026-12-07 — C44 recorded (the first collection judged: style good, designs to be revised,
  mice too large) and the revision built and filed as awaiting verdict
  (`references/renders/desk-tiers-v2/review.md`): 18 new `-v2` assets beside the first collection,
  which is kept as judged; every mouse at the approved mouse's hand-set size. No rule, kit default,
  benchmark note or lesson changed.
- 2026-12-07 — C45 recorded: the revised desk setups judged "im a fan", filed as approved (my
  reading); `mouse-v4`'s export left as it is ("the current size is fine."). Its review, the index
  and CLAUDE.md updated. No rule, kit default, benchmark note or lesson changed.
- 2026-12-07 — C46 recorded (a new brief for the ten cameras, with concept images) and the fourth
  camera collection built and filed as awaiting verdict
  (`references/renders/camera-tiers-v4/review.md`): twenty new `-v4` assets beside the three
  earlier collections, which are kept untouched. No rule, kit default, benchmark note or lesson
  changed.
- 2026-12-07 — C47 recorded (the fourth camera collection judged good, a targeted improvement pass
  asked for) and the fifth camera version built and filed as awaiting verdict
  (`references/renders/camera-tiers-v5/review.md`): twenty new `-v5` assets beside the fourth
  collection, which is kept as judged. No rule, kit default, benchmark note or lesson changed.
- 2026-12-07 — C48 recorded (modelling methodology: assets read as assemblies of shapes; modelled forms
  asked for, with four references). An experimental forms module and four study pieces built and
  filed as awaiting review (`references/renders/form-studies/review.md`). No rule, kit default,
  benchmark note or lesson changed; the kit file is unchanged.
- 2026-12-07 — C49 recorded (the form studies judged: promising technique, looks below the approved
  standard, read too literally; techniques to be chosen form by form; the skull and chocolate cameras
  to be rebuilt as complete assets). Nothing in the rules changed.
- 2026-12-07 — The skull and chocolate cameras built as a sixth version beside the fifth, to C49
  (`renders/camera-tiers-v6/`, awaiting verdict): modelled forms where they look better, kit
  construction elsewhere. Nothing in the rules changed.
- 2026-12-07 — C50 recorded in full (general direction on method: stylisation chosen part by part,
  cohesive forms, thickness judged per part, seven questions before modelling, references studied
  for construction; an investigation and a reusable methodology asked for, defaults not to be
  changed). It first arrived cut off and was sent again. Nothing in the rules changed.
- 2026-12-07 — For C50: why the weaknesses recur and a draft method written up
  (`references/modelling-method/findings.md`), with tools beside the kit (`jamnova_method.py`,
  `forms.seam`). A draft awaiting review. Nothing in the rules or the kit's defaults changed.
- 2026-12-07 — C51 recorded (the findings and the draft method accepted as a direction, to be kept
  light: proportionate briefs, kinds as starting points, looks decide; a seventh version of the skull
  and chocolate cameras asked for, compared with earlier versions and the approved benchmarks).
  Nothing in the rules changed.
- 2026-12-07 — The skull and chocolate cameras and both supports built as a seventh version beside
  the sixth and fifth, to C51 (`renders/camera-tiers-v7/`, awaiting verdict), compared with the
  earlier versions and with the approved benchmark PC and third-version cameras. The method stays a
  draft. Nothing in the rules or the kit's defaults changed.
- 2026-12-07 — C52 recorded (a restart of the ten cameras as a design experiment: simpler, more
  expressive primary shapes, themes in the form, earlier geometry not the starting point; three
  representative cameras first). The seventh version has no verdict of its own. Nothing in the rules
  changed.
- 2026-12-07 — C53 recorded, replacing C52 before its results were shown (the restart stands, the
  themes go: conventional photography and cinema cameras with expressive, exaggerated shapes; three
  cameras first, cheap consumer, sophisticated photography, professional cinema). Nothing in the
  rules changed.
- 2026-12-07 — Three conventional cameras built from nothing as an eighth version, to C53
  (`renders/camera-tiers-v8/`, awaiting verdict): a cheap consumer camera, a photography camera and
  a professional cinema camera, as a study of shape before the other seven. Two themed drafts begun
  under C52 were set aside unshown. Nothing in the rules or the kit's defaults changed.
- 2026-12-07 — C54 recorded: asset production stopped for an artistic and technical investigation
  (`references/investigation-2026-12-07/`, findings awaiting review). Five new reference packs and
  one image studied, the approved families and the camera experiments compared, the framework
  examined, and two technique probes run in a scratch area. No asset built. Nothing in the rules,
  the kit, the benchmark notes or the lessons changed.
