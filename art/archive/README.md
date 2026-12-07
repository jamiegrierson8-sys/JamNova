# The archive

Everything that used to be required reading, kept in order so it can be consulted. **Nothing
here is an instruction.** The working framework is [GUIDE.md](../GUIDE.md),
[KNOWLEDGE.md](../KNOWLEDGE.md), [REFERENCES.md](../REFERENCES.md) and
[TOOLKIT.md](../TOOLKIT.md). Where the archive and the working framework disagree, the working
framework holds; where either disagrees with the user's words in the record, the words hold.

## What is here

| Folder | Contents |
|---|---|
| [`record/`](record/) | [`direction.md`](record/direction.md): every note the user has given, word for word, C1 onwards, with my reading at the time. `requests/`: long messages in full. This is the one part of the archive that is still added to. |
| [`framework-until-2026-12-07/`](framework-until-2026-12-07/) | The framework as it stood before C55, frozen. `ART_STYLE.md` (the style file: conventions, assumptions, palette, change log; its rows C1 to C54 continue in the record). `LESSONS_LEARNED.md` (66 rules, techniques T1 to T49, the log) and `lessons-archive.md` (the older log). `QA.md` (the gate and its scoring table). `INDEX.md` (notes on every reference and asset). `CLAUDE.md` (the old project notes, with a paragraph on each build script). `skill/` (the skill file and its `roblox-styles.md` as they were). |
| [`studies/`](studies/) | [`investigation-2026-12-07/`](studies/investigation-2026-12-07/investigation.md): the artistic and technical investigation, with figures, measurements and two audits. `modelling-method/`: the findings and draft method written for C50, never adopted. `BENCHMARK.md`: the benchmark PC and the four versions that led to it. `ROBLOX_GAMES.md`: three Roblox games studied from exports. `MODELS.md` and `TEXTURES.md`: the KayKit models and the gradient-atlas method. [`blind-judgement-2026-12-07/`](studies/blind-judgement-2026-12-07/README.md): fresh reviewers judging, from pictures alone, work the user had already judged. |

Per-asset reviews, briefs, feedback and captures were not moved. They are beside each asset in
`art/references/renders/<folder>/`.

## When to look here

- **What exactly did the user say about this?** `record/direction.md`. Search for the asset or
  the word.
- **How was that built?** `LESSONS_LEARNED.md`, "Techniques that worked": seating a plate (T41),
  the shadow gap (T43), the fan (T44), the bolted handle (T45), hard lines on a soft loft (T27),
  rationing a tier ladder (T34), proving a kit change changed nothing (T48).
- **A Blender scripting problem.** `LESSONS_LEARNED.md`, the rules under "Process and files"
  and "Blender scripting": booleans, zero-area triangles, module reloads, export checks.
- **Why a rule was withdrawn.** The table below, and section 10 of the investigation.
- **An older asset or reference.** `INDEX.md`, then the asset's review.
- **Background props for an environment.** `ROBLOX_GAMES.md`, `MODELS.md`.

## Where things went

Paths written inside archived files, in reviews and in build scripts are as they were when
written. This is the map.

| Old path | Now |
|---|---|
| `art/ART_STYLE.md`, section 1 (rows C1 to C54) | `art/archive/record/direction.md` |
| `art/ART_STYLE.md`, the rest | `art/archive/framework-until-2026-12-07/ART_STYLE.md` (the whole file, frozen) |
| `art/LESSONS_LEARNED.md`, `art/lessons-archive.md`, `art/QA.md` | `art/archive/framework-until-2026-12-07/` |
| `art/references/INDEX.md` | `art/archive/framework-until-2026-12-07/INDEX.md`; the register of assets is now in `art/REFERENCES.md` |
| `art/references/BENCHMARK.md`, `ROBLOX_GAMES.md`, `MODELS.md`, `TEXTURES.md` | `art/archive/studies/` |
| `art/references/investigation-2026-12-07/`, `art/references/modelling-method/` | `art/archive/studies/` |
| `.claude/skills/roblox-environment-artist/references/roblox-styles.md` | `art/archive/framework-until-2026-12-07/skill/roblox-styles.md` |

## The consolidation of 2026-12-07

Asked for by C55, after the investigation found the framework too large, contradictory, and
worded as universal rules.

**What was required reading.** About 43,000 words before any art task: the style file, the
lessons, the index, the benchmark notes, the skill and its style reference, the gate. The
working framework that replaces it is the four documents named at the top.

**The twelve contradictions the audit found, and what became of each.**

| # | The contradiction | Resolution |
|---|---|---|
| 1 | Big forms planar, against "avoid excessive reliance on rectangular bodies" (C53) | The planar rule is withdrawn. Direction now: character from slopes, tapers, chamfers and changes of angle on firm forms (C55) |
| 2 | "What encloses is planar", against a mouse's smooth shell (C50) | Different kinds of thing. KNOWLEDGE keeps "angular structure, rounded function" for assembled hardware and the smooth shell for moulded housings |
| 3 | "Real proportions, not chunky", against "chunkier, more substantial" (C38, C44, C47) | The earlier rule came from one environment reference and is withdrawn. Thickness is judged part by part |
| 4 | "Let large faces stay empty", against "plain is not empty" | One entry: detail is welcome where it has a purpose and sits on a good form |
| 5 | "High geometric detail" and "too simplistic", against "five beautifully shaped components" | Both hold in order: shape first, then purposeful detail. Detail is no substitute for shape |
| 6 | Grey by default, against every asset since C16 being textured | Withdrawn. Colour and texture are chosen per asset (C55) |
| 7 | "Do not render", against a scoring table that needed rendered tiles | The table is retired. Looking is by viewport capture beside references; renders only when asked |
| 8 | "The count is neither a goal nor a fault", against budget tables and reviews that led with cost | Budgets remain only as starting points for environment props. Mesh and triangle counts are not aims (C55) |
| 9 | "Converge, change only what is named", against "creatively too conservative" | Both hold in different jobs: refinement changes what is named; a new design is ambitious |
| 10 | "Never mix approaches inside one asset", against C50's mix of sharp, round, flat and smooth | Withdrawn. Treatment is chosen component by component |
| 11 | "Future tasks should benefit from everything learned" (C33), against the holds that froze the rules at C37 | The holds ended with C55. C38 to C55 are digested in KNOWLEDGE |
| 12 | "If the reference is calmer, the asset is over-worked", against hero assets | Kept for background props only. Heroes are judged for appeal beside hero references |

**Universal rules withdrawn** are listed at the end of KNOWLEDGE.

**What was kept, and where it is.** The seating grammar, the mouse's lofted shells, edge-by-edge
chamfers, the gradient atlas, the tier ladders, reading counts from Blender and the export
checks: as conventions in KNOWLEDGE and in TOOLKIT. The techniques T1 to T49 and the scripting
rules: here, in `LESSONS_LEARNED.md`, unchanged. The user's words: the record.
