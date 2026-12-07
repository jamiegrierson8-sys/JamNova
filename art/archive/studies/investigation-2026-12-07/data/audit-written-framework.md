# Audit of the written art framework (read-only), 2026-12-07

Made by a helper agent for the investigation; read-only (nothing in the project was edited). It
read in full `CLAUDE.md`, `art/ART_STYLE.md`, `art/LESSONS_LEARNED.md`, `art/lessons-archive.md`,
`art/QA.md`, `art/references/BENCHMARK.md`, `art/references/modelling-method/findings.md`, the
skill's `SKILL.md`, `roblox-styles.md`, `asset-pipeline.md`, `style-bible.md`, and also `INDEX.md`,
`ROBLOX_GAMES.md`, `MODELS.md`, `TEXTURES.md` and 12 `review.md` files. Line numbers are as the
files stood on 2026-12-07. **[Inf]** marks the helper's inference; everything else is quoted.
Spot checks of its quotations are listed at the end of the main report.

Abbreviations: CM = `CLAUDE.md`; AS = `art/ART_STYLE.md`; LL = `art/LESSONS_LEARNED.md`;
QA = `art/QA.md`; BM = `art/references/BENCHMARK.md`; FD = `art/references/modelling-method/findings.md`;
SK, RS, AP, SB = `SKILL.md`, `references/roblox-styles.md`, `references/asset-pipeline.md`,
`references/style-bible.md` under `.claude/skills/roblox-environment-artist/`. C rows sit at AS
line 19+n (C1 = AS:20, C53 = AS:72).

## 1. Inventory

| File | Lines / words | Numbered content |
|---|---|---|
| CM | 138 / 2,009 | 5-step art procedure; one 795-word bullet of build scripts and their verdict status (CM:24-45) |
| AS | 632 / 17,273 | 53 C rows (10,088 words); 19 assumptions (14 "all new work", 5 moulded-toy); 18 open questions; 49 change-log entries |
| LL | 672 / 8,321 | 66 rules; 49 techniques (T1–T49); 12 log entries (L-050–L-061); 14 "not yet verified" items |
| lessons-archive | 371 / 3,832 | 49 log entries |
| QA | 108 / 1,242 | 8 gate steps; 13 rubric rows; 7-section review template |
| BM | 128 / 1,433 | 4-version table; 8-heading table |
| FD (draft) | 264 / 3,122 | 6 causes, 7 principles, 6 steps, 8 component kinds |
| SK | 350 / 3,682 | 8 judgement items, 5 standing rules, 9 phases |
| RS | 313 / 3,361 | 4 approaches; 36 judgement bullets; 9 pre-modelling steps; 8 checks |
| AP / SB | 200 / 1,534 · 157 / 1,430 | budget table; bible template |

**Required before any art task:** about 43,000 words (CM + AS + LL + INDEX + BM + RS + QA + SK).
AS and LL must be read "in full before doing anything else on an art task… however small"
(CM:64-66); then `INDEX.md` (594 lines / 5,896 words), BM, RS and reference captures (CM:68-73).
QA:9-19 repeats this; SK:332-334: "Read before every task; update after every task"; RS:254:
"Work through this before any geometry" (9 steps).

## 2. Numbers and mandates

The text disclaims its own numbers: "Numbers are starting points" (AS:155); "where one approved
asset landed, offered as a starting point" (RS:11-12); "judgement prompts, not limits" (LL:32).
The wording is still imperative.

**Worded as universal:**

| Mandate | Quote | Origin per the text |
|---|---|---|
| Planar big forms | "big forms of built things stay planar" (CM:100-101); "get them planar and believable first" (RS:97); "Built things planar" (QA:53) | C29 study, test PC |
| Structure/function sort | "what holds or encloses is planar, what turns, flows, is gripped or pressed is properly round" (AS:212-213); "Is every round part a working part, and every working part truly round?" (RS:291) | C32 on the PC; the gloss is "my reading" (AS:211) |
| Raw by default | "A raw corner is where to start" (AS:190); "no taper, bulge, flare or rounded plan corner without a reason" (LL:74); readings 0.28 / 0.84 / 0.48 (AS:192-193) | references, four PCs |
| Crisp by default | "Crisp by default, soft by decision. A chamfer is a facet with two hard borders" (LL:85); "`soft=True` is for cushions only" (LL:89); "Smooth shading follows roundness; flat facets everywhere else" (RS:151) | C17 (PC v4 feet), C19 (desk set) |
| Minimum size | "Nothing smaller than 3 % of the longest dimension" (AS:239; LL:127; RS:130) | PC v1 LED dots |
| Complexity ration | "one to three features carry the asset… keep everything else as plain as it can be" (AS:222-224) | C30, references |
| Exaggeration ration | "Exaggerate only the one or two features… Thickening every rim, foot and handle… makes a toy" (LL:101-102) | reference study |
| Large planes | "one structural reason to exist and then quiet" (LL:155; QA:56) | C31, test PC |
| Secondary places | "a moving part, its centre and its housing take three values… a built thing has a stance" (AS:215-216; QA:60); "Nothing manufactured sits flat on the floor" (RS:107) | C32's six PC touches |
| Colour | step "about 6–8 % lighter or darker" (LL:152); "Two or three colours per asset" (AS:197); "at most ten flat colours… No pure black or pure white" (AS:248-249); "every colour is a palette swatch" (QA:55) | references; agent |
| Grey and texture | "Models are neutral grey by default. Texturing is opt-in" (CM:119); "Never highlights or outlines painted on" (RS:154); "a drawn texture only for printed flat things" (SK:120) | C8 (PC pass), C15, C28 |
| Triangle tiers | "hero prop up to 10,000 triangles, mid prop 1,500–3,000, filler 150–800" (AS:269; AP:35); "filler 50–250, props 400–1,500, heroes 1,500–5,000… not a target or a cap" (AS:225-226); "20,000 triangles per mesh" (AP:41) | agent's guess; references; Roblox |
| Side counts | "6 for bolt heads… 8… 12… 16 for a main ring" (AS:230-232); "24 on a lit ring… 16… 12… 6" (RS:84-85) | "My working scale"; benchmark |
| One-asset numbers | "about half the disc is blade" (LL:95); "within 0.02 stud" (QA:36); thin parts "want about half as much again as feels right" (LL:619-620); T41/T43/T44 recipes (LL:366-379) | PC v2 fan; PC v4; camera tripods |
| Process | "Name at least three weaknesses" (LL:26); "never mix them inside one asset" (LL:36-37); "use it for every scripted build" (CM:24); "simple techniques, no extra deliverables" (LL:229); "One improvement at a time" (LL:214) | C5, C29, C11, C23 |

**Scoped:** the dark hard-surface recipe, from reference 3 (an awards hall): "value under 0.2",
"One accent hue", "Real proportions… Not chunky" (RS:226-232). Moulded toy, "only on request"
(AS:286): "at most 20 % of feature edges stay raw", chamfer "about 12 %", "about twice as thick
as the real thing", "at most about 40 %" (AS:299-316). Draft thresholds (5 %, 8 %, 0.4 %):
"questions, never pass marks" (FD:208-210). Benchmark figures: "Do not carry the numbers" (BM:126).

## 3. Contradictions and tensions

| # | Side A | Side B | Resolved? |
|---|---|---|---|
| 1 | Planar mandates (above); "Change an outline with a cut, a step, a lean… not with rounding" (RS:102-103); stale "Faceted versus rounded is settled: rounded (C7)" (AS:132) | C53 "Avoid excessive reliance on rectangular bodies, parallel surfaces and predictable right angles"; C52 "primary shapes are too predictable" | Only as "per component" (AS:199-209); the mandates and rubric row 5 remain |
| 2 | "what holds or encloses is planar" (AS:213) | C50 "A mouse should have a smooth, organic outer shell" | No |
| 3 | "Real proportions… Not chunky" (RS:232); "The dark hard-surface approach uses real proportions" (SB:60) | C38 "Make lenses larger, grips chunkier"; C44 "Make the desks chunkier"; C47 "chunkier, more substantial proportions" | No (held out of rules) |
| 4 | "let large faces stay empty" (AS:224; LL:114) | "Plain is not empty" (LL:155); "large planes were empty, not calm" (BM:68) | No; both are in the same rules list |
| 5 | C13 "High geometric detail"; C38 "too simplistic"; C47 "additional purposeful geometric detail" | C52 "five beautifully shaped components than fifty"; rubric "few large pieces" (QA:57), yet the benchmark has "163 (23 / 44 / 96)" pieces (`renders/gaming-pc-hs-v3/review.md`:39) | No |
| 6 | Grey default (CM:119-120; AS:257) | Every asset since C16 textured; C18 "Typically in-game they will be textured"; palette, value rules, painted screens (C42) | No: "Is textured now the default?… I keep asking per assignment until told" (AS:392-393) |
| 7 | "Do not render… or build presentation sheets" (CM:77-78) | Rubric rows 1–3 need "the gameplay tile", "the distance tile", "Filled black" (QA:49-51), which exist only in the rendered sheet; "render again" (QA:43); C38 asks for "close-up and gameplay-distance perspectives" | Partly: viewport captures substitute. Reviews record "No renders, silhouette tiles or distance tiles (C11)" (`pc-tiers-v2/review.md`:133) |
| 8 | "The count is neither a goal nor a fault" (AS:269) | Budget tables; "No single mesh over its tier budget" (SK:318); "<n> of <budget> triangles" (QA:98); reviews lead with cost: "Triangles are up by 42 per cent" (`camera-tiers-v5/review.md`:130) | In words only |
| 9 | "Converge, do not swing… change only what is named" (CM:109; LL:43-45) | C38 "conservative and visually uninteresting"; C46 "creatively too conservative"; C44 "Be more ambitious and creative" | No |
| 10 | "never mix them inside one asset" (LL:36-37) | C50 "Even within a single asset, there should often be a combination of sharp, rounded, flat and smooth surfaces" | No |
| 11 | C33 "Future modelling tasks should benefit from everything we have learned" | Holds from C38 on: "No rule, kit default… changed" / "Nothing in the rules changed" (22 times in AS) | By freezing: rules and lessons end at L-061 (first camera build, LL:607) |
| 12 | "If the reference is calmer, the asset is over-worked" (LL:46-47); "no busier" (QA:48) | "My tower alone is 14,866 triangles in 2 studs" against a whole reference setup of "326 to 11,100" (`ROBLOX_GAMES.md`:59-61) | Only through the "one to three features" exception |

## 4. Over-generalisation

**(a) One asset's feedback worded generally** (the text often admits it):

- C7: "Said of the PC; I read it as general taste" (AS:26), which became "Every hard edge of every piece is chamfered" (AS:299).
- C8: "Stated as a technical requirement of the PC pass; kept as the default for every asset" (AS:27).
- C11 (PC pass) became the standing no-render and "simple techniques" rules.
- C17's five PC v4 faults: "The faults are general" (AS:36), which became A14 and rules 39–42.
- C19: "How I turned C19 into rules is mine: every chamfer a hard-bordered facet" (AS:121-122).
- C32's six PC touches became rubric row 12, rule 65 and A19; the fan note became "wheel, hub, arch; drawer, pull, carcass" (RS:145-146).
- Reference 3 (a hall) became the recipe for "Electronics, vehicles, machines, tools, weapons, appliances" (RS:35).
- The text's own diagnoses: "one observation turned into a rule for everything" (LL:533); "My rules (55, 58) were written as prohibitions, so I obeyed them as prohibitions" (LL:479-480); "A verdict on one thing became a setting for everything" (FD:19); the framework "is my reading of four versions of one manufactured object, and has not been tried on any other asset type" (AS:116-118).

**(b) Director warnings** (all in AS section 1):

- C19: "This does not mean making everything hard-surface or harsh."
- C22: "Avoid both extremes"; "Do not apply artistic techniques uniformly across every component".
- C29: "Do not attempt to average all the styles into a single aesthetic."
- C30: "be careful not to overcorrect".
- C31: "Avoid creating overly rigid rules from individual observations… not simply replace one set of restrictions with another."
- C33: "Avoid creating rigid universal rules from decisions that were specific to this PC."
- C47: "Do not overcorrect."
- C49: "you have interpreted my feedback too literally"; "Do not enforce these techniques universally."
- C50: "Neither should be treated as a universal artistic rule"; "Do not interpret criticism of one component as an instruction to globally change our artistic style"; "rather than applying a universal thickness multiplier".
- C51: "be careful not to overengineer… excessive bureaucracy or rigid classifications".
- C53: "Do not apply every stylistic technique to every camera."
- C18: "Focus on practical production output rather than long documentation."

## 5. Oscillation timeline

| Row, date | Asset | Director | Agent's next step | Result |
|---|---|---|---|---|
| C7, 12-04 | PC v2 | "Increase bevel sizes significantly… noticeably rounded" | Chamfer every edge; KayKit rules | **FLAG:** C19, C29 too soft |
| C19, 12-05 | Desk set | "too soft, rounded or over-smoothed" | "I applied "crisper" (C19) to the upholstery too" (archive:316) | **FLAG:** C26 "not to over-sharpen or over-bevel" |
| C20–22, 12-05 | Style studies | "too generically cartoony", then "Avoid both extremes" | "Each time I rewrote the whole style to answer the latest note" (archive:301) | **FLAG:** reverted by C23 |
| C26, 12-05 | Chair | "smoother and cleaner" | Upholstery only | Approved (C27); no swing |
| C29, 12-06 | PC tiers v1 | "too bubbly, rounded and toy-like" | Raw corners, flat colour, 5,026-triangle test PC | **FLAG:** C31 "overcorrected… sacrificed too much visual quality", after C30's warning |
| C31, 12-06 | Test PC | Component list; tools "perfectly acceptable" | Each component its own tool | Approved (C32, C33); converged |
| C38, 12-06 | Cameras v1 | "too simplistic, conservative"; more colour | Bigger lenses, 8 new swatches | **FLAG:** C39 "too toy-like, almost like a Fisher-Price product"; v3 approved |
| C42, 12-06 | Desk v3 | Paint screens "rather than using extra geometry"; earlier mouse shape "was better" | v4 | Approved (C43) |
| C44, 12-07 | Desk tiers | "chunkier"; "Be more ambitious" | Tier-by-tier redesign | C45 "im a fan" |
| C47, 12-07 | Cameras v4 | "unnecessarily faceted"; "too thin"; "Do not overcorrect" | Soft bevels by tier list; others "a quarter wider"; legs "about 1.4 times as thick" (v5 review:73-80) | **FLAG:** selective note became global switches (FD:38-49) |
| C48, 12-07 | Method | "assemblies of individual shapes" | One continuous surface per study; casing "at 4.5 times the triangles" (FD:33) | **FLAG:** C49 "do not interpret continuous geometry as a requirement to make everything rounded" |
| C49, 12-07 | Cameras v6 | Apply to complete assets | "The skull is cleaner but plainer" (v6 review:91) | C50 "You frequently oscillate…" |
| C50, 12-07 | Method | Investigate; build judgement | Briefs, 8 kinds, thresholds | **FLAG:** C51 "be careful not to overengineer" |
| C52, 12-07 | Cameras v7 | "primary shapes are too predictable" | Earlier passes had left bodies alone: "The hard-surface parts were not redesigned" (v7 review:179) | Restart |
| C53, 12-07 | Cameras v8 | "Do not apply every stylistic technique to every camera" | "The lens is a cone, and it is too big"; "Nothing is level and nothing is square" (v8 review:26-28); own note "close to a featureless bean" (:108) | **FLAG [Inf]:** three universal devices, detail dropped; awaiting verdict |

## 6. How work is evaluated

**The gate (QA:21-74), classified** as (a) technical correctness, (b) compliance with instructions, (c) aesthetic judgement against a reference:

- Step 1, technical checks: (a). The audit against "the ranges for that approach" is (b) by numbers, softened to "a question to answer, not a number to chase" (QA:32-33).
- Steps 2–3 (viewport views) and 6–8 (file, record, report): procedure.
- Step 4, the 13 rubric rows: (b) compliance with the framework's own rules: 4 Proportion, 5 Edges, 6 Depth, 7 Value and colour, 8 Detail, 11 Every side, 12 Secondary places, and half of 0 ("one stated approach… neither inflated nor stripped"). Readability, with no reference: 1, 2, 3. (c) against a reference: 0 ("no softer, and no busier"), 9 ("it looks like the same hand made it: few large pieces"), 10 (fidelity to the supplied reference).
- Step 5: "at least three" weaknesses.

**Side-by-side with approved work:** not required as a step. It is implied in rows 0 and 9 and
RS:288-289 ("as calm, and as finished?"), but no capture is required and the template has no
section for it. The first comparator is the Roblox environment captures; the test is restraint and
consistency. Practice: "Not compared side by side with the approved third-version cameras" (v6
review:126); "I judged new work against the last version, close up" (FD:70). v7 and v8 compared
only after C51 asked. L-060's "put the approved asset in the presentation beside the new work"
(LL:603-604) is a log note, not a rule. FD's proposed gate change adds only "briefs before
building, `method.measure` before export" (FD:224-225).

**Appeal, desirability or hero quality:** no criterion. "appeal", "desirable", "personality",
"expressive" and "memorable" occur only in director quotes in AS; they are absent from QA, the 66
rules, SK and RS (grep). The director's terms have no rubric row: "desirable, playful and
interesting as unlockable equipment" (C38), "commercially usable" (C43). FD: "The measure cannot
see ugly" (FD:217).

**"At least three weaknesses" in practice:** only what "can be fixed inside the budget" must be
fixed; stop at "matters of taste" (QA:62-65). All 20 reviews list 5–11 remaining weaknesses (153
in total) and present anyway, for example "The upper jaw is a rounded block" (v5 review:138).
After approval "the weaknesses listed… stay notes" (LL:604-605). On the benchmark: "three of the
six were on my own list… I reported them instead of fixing them" (LL:512-515). Only 1 of 20
reviews has the template's Rubric section (the "overcorrected" test PC); only 2 have "Qualities
worth reproducing". 8 are organised as a request-to-response map, e.g. "What changed, against
each line of the feedback" (v5 review:31).

## 7. Constraints that discourage technique

- **Simple techniques:** "Use simple modelling techniques" (C11, AS:30), kept as standing: "Simple techniques, fast turnaround" (SK:92); LL:229.
- **Kit and primitives:** "use it for every scripted build" (CM:24; LL:231). Its vocabulary is "prisms, turned shapes and blocks, pushed into each other" (FD:54). `MODELS.md`:66-67: "Whole solids pushed into each other… Never model the join."
- **Booleans:** "T12 — Boolean only for holes… everything else is built directly" (LL:277-278).
- **Topology and subdivision:** "make no cut that leaves a face flat" (LL:132); "spend on shape, not subdivision" (`MODELS.md`:53); "Nothing is subdivided for smoothness" (`ROBLOX_GAMES.md`:102). Sculpting and subdivision appear only as "experimental, not a rule" (CM:38).
- **Shading:** cushions-only `soft=True` (LL:89); the kit "keeps an edge hard above 40°" (FD:46).
- **Texturing:** "no colours, textures, UVs, emission, transparency, baked lighting or lights. Detail is geometry" (AS:257-258); "Do not automatically unwrap UVs" (C15); "UVs are projections, not unwraps" (`TEXTURES.md`:26); "Texture only what geometry cannot say cheaply" (RS:158-159).
- **Normal maps, high-to-low baking, remeshing:** never mentioned as a JamNova method, and not forbidden. The only mention is a world-bible option, "Stylised PBR — real normal/roughness maps" (SB:98).
- **Triangles:** see section 3, row 8; prep "decimates each mesh to `--max-tris`" (AP:118).
- **Viewing:** no renders; judge "in "solid"" shading (LL:523-524); "nothing has been seen in Roblox Studio" (BM:128).
- **Change friction:** "prove approved assets still rebuild identically" (CM:135); approved scripts "must not be edited (it imports both earlier builds' helpers, so those are not edited either)" (CM:35).
- **Audit bias:** "The audit's corner figures were made for boxes" (LL:621-622).

## 8. Signs of over-engineering

- **Reading load:** about 43,000 words for any task "however small". AS section 1 is 10,088 words; C37–C53 alone are 5,942; the change log is 2,506.
- **Duplication:** the structure/function principle in 8 files (CM:101, AS:211, LL:57, SK:49, RS:50, BM:79, SB:56, `INDEX.md`:83); the inflated/stripped pair in 8 files; the no-render rule in 5 (CM:77, QA:39, LL:21, SK:92, AS:30); two different triangle-tier sets and four side-count lists (AS:230, RS:84, RS:233, FD:177).
- **Rules about rules:** confirmed/assumed protocol (AS:6-14); "How this file changes" (AS:366-377); three feedback types (QA:76-86); status table (`INDEX.md`:8-13); numbering and maintenance policy (LL:13-14, 669-672).
- **Layered drafts:** kit, then `jamnova_forms.py` ("experimental, not a rule", CM:38), then `jamnova_method.py` ("a draft awaiting review", CM:42), then FD's 7 principles, 6 steps and 8 kinds, then C51's corrections. None is adopted.
- **Per-asset ceremony:** versioned script, atlas, exports, a review of 1,300–3,400 words (20 so far), an INDEX entry, an AS row, a change-log line and a CM line.
- **Hedging and staleness:** "my reading / not confirmed / mine" about 40 times in AS. Stale lines persist against LL's own policy "do not leave it in place under a correcting note" (LL:671-672), for example AS:132, "PC v3… still awaits a verdict" (AS:306-307) and "never used on an asset" (LL:297).

## 9. What the records credit for the successes

**PC benchmark:** "structure angular, function round… edges by manufacture… joints designed… one
structural move per large plane… colour as value steps" (BM:79-88); "the same triangle count as
V5, spent where the identity is. The count was never the problem" (BM:91-92); "Six touches, none
of them a primary form" (BM:96). Kept from both failures: "the atlas and palette; fused rotors;
slots sunk into one-piece plates" and "planar primary forms; the cut-corner motif; sides chosen
per form" (`gaming-pc-hs-v2/review.md`:62-65). A controlled comparison: "One subject, the same
feature list and the same size four times" (BM:28). "The benchmark was never one treatment; my
later builds flattened it into one" (FD:107-108).

**PC tiers v2:** "one chassis class for the whole family… calling its own fan, seated plates and
mappings" (LL:579-581); "the concepts did not change; the grammar did… its parts were called
rather than imitated, and the user was shown the row with the approved PC standing at the end"
(LL:599-602).

**Desks:** no rule, lesson or "qualities worth reproducing" exists, because of the holds. The
reviews show the benchmark's approach was used: "a narrow stretch of one gradient swatch, as the
benchmark" (`desk-setup-v3/review.md`:76-77); the approved mouse is the older Desk V2 form
re-lofted "through a spline, so the planes flow instead of faceting" (`desk-setup-v4/review.md`:44-45),
at the director's instruction and then hand-scaled by the director (AS:63); desk tiers v2 followed
tier-by-tier notes: "a creative design and progression problem, not a fundamental artistic style
problem" (C44).

**[Inf] Common factors:** manufactured subjects that fit the kit ("For a PC or a film camera that
is how the real thing is made", FD:55); primary forms accepted early; specific component-level
notes. On the chair: "One note, applied to the thing named at the strength given, was accepted
without a further round" (archive:325-326).

## 10. Hero assets versus background props

**Present only as budget and finish depth:** hero, mid and filler triangle tiers (AS:269;
AP:33-37); "How close the camera gets decides how far to finish" (RS:39); "Close-view interaction
props… get the geometry their definition needs" (AS:268).

**Absent:** one rubric "applies to every model" (QA:3); there is no separate criterion, method or
reference set for hero or unlockable items. The approaches come from three environments.
Reference 3 is "a backdrop for avatars and light" (RS:224); the only cute or collectible approach
is "only on request… wrong as a default" (RS:36). The skill frames the job as "to make a place
that reads as one world" (SK:8-9). The director's hero language sits only in C rows:
"aspirational endgame unlocks in a Roblox simulator" (C44); "expressive, cartoony" (C52).

## The helper's observations (its own)

1. The operative rules stop at C37. Sixteen later verdicts (C38–C53), including the approved cameras and desks, are recorded but unsynthesised, so the working rules are those drawn from one PC and three environment references.
2. Most rubric rows check compliance with rules that trace to notes on that PC. Nothing checks appeal, and nothing requires a comparison with approved work.
3. The prose says "judgement", but the imperatives, the rubric and the numbers act as rules. The text says so itself (LL:479-480, LL:546-547, FD:40).
4. The grey-versus-textured question has been open since 12-05, and the rubric still names render tiles the gate forbids.
