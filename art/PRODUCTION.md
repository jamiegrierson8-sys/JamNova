# Running a production

How a collection is made here at a sensible cost. The art direction is in `GUIDE.md` and
`KNOWLEDGE.md`, the tools in `TOOLKIT.md`; this page is the operating procedure. The measured
reasons for every rule are in `docs/EFFICIENCY.md`.

**A routine revision, in short:** read `KNOWLEDGE.md`, the asset's `review.md`, its two scripts
and its latest picture, and `bin/jamnova context <family>` once; build it yourself with `bin/jamnova
build <name> --source`, `--fast`, then `--inspect --with`; judge it beside the approved asset;
record it (backlog, review) and leave the Roblox check to the next batch unless it uses
something TOOLKIT lists as not yet tested there. The rest of this page is for larger work.

## Where the money goes

In the runs measured (cameras, PCs, desks, the creator house; Fable 5.2), every model request
carried a context of about 250,000 tokens, both the lead's and the builders'. Builders were
**forks** of the lead: each started with the lead's whole conversation (190,000 to 370,000
tokens) and then printed the shared modules in full to learn the API. Builders were 50 to 76%
of each run's cost. Cost per request is roughly *context × cache-read price + new tokens ×
cache-write price + output × output price*, so the size of the context every request carries
is the first thing to control.

## Models (C86, replacing C80)

Fable (Fable 5.2, `claude-fable-5-2`) is the preferred model for artistic production: the lead
session runs on it, and every `asset-builder` takes the lead's model (the agent file says
`model: inherit`, so the lead must itself be on Fable). Commits carry the attribution of the
model that made them. Reasoning effort is being lowered
by experiment to find the cheapest setting that keeps the quality; the agent file sets none,
and whether a builder then takes the lead's effort is not confirmed, so a run that depends on
it passes `effort` in the `Agent` call and says which was used. The one routine exception is the
`roblox-publisher`, which only carries out the fixed Studio routine; it runs on Sonnet and makes
no artistic decisions. Earlier productions (cameras, PCs, desks, the creator house) ran on
Fable 5.2; their measured costs in `docs/EFFICIENCY.md` are Fable's.

## What to read, by task

Measured on 2026-12-10, a lead that read the whole framework before a four-asset revision had
145,000 tokens in context before modelling; only about 11,000 of them were artistic knowledge.
Read in three layers. Nothing is removed from any document: the layers decide when it is read.

**1. Always.** `GUIDE.md` (in every agent through CLAUDE.md). For any artistic work (designing,
modelling, painting, briefing, judging): `KNOWLEDGE.md` **in full**, once per session (about
7,000 tokens; it is the accumulated knowledge and is not split).

**2. What the task names.**

| Task | Read |
|---|---|
| Revising an existing asset | its `review.md` (in `art/references/renders/<folder>/`), its two build scripts, its latest picture beside the approved one, its rows in `REFERENCES.md` (`grep -n <slug>`), `bin/jamnova context <family>` once per family |
| A new asset in an established family | the above for the nearest approved asset, plus the one worked example the context card lists |
| A new category, a set or a major experiment | the above, `BUILDERS.md` of the production (sets), "What to look at" in `REFERENCES.md`, TOOLKIT's "Capability index" and the sections the construction needs |
| Rooms and architecture (C81 to C84) | KNOWLEDGE's rooms entry; then `art/research/next-style-direction.md` by section for its pictures and experiments |
| Publishing, installing, verification, tooling | the brief and the command's own docstring; no art documents |

**3. When a question needs it** (find with `grep -n '^## '` or `grep -n <word>`, read with `sed -n`):
TOOLKIT sections ("Painting an asset down" before painting a hero, "What a game shows that
Blender does not" before an asset goes to Roblox, "Roblox facts", "Tests" after changing the
toolkit); the research in full; `archive/record/direction.md` (only to record a note, or to
look up a C-row); `archive/` studies and reference analyses; `REFERENCES.md` in full.

Habits that keep this cheap: read a document once per session and do not reread it; read each
document with its own command (a long joined output is saved to a file
and must be read again); look at a picture once per stage and at the size the verdict needs;
do routine administration (model changes, notes) in a session apart from production.

## A lean session (the recommended environment for asset production)

Individual asset production runs in the terminal, from the repository root:

    bin/jamnova session                    Fable, Blender and Roblox, nothing else
    bin/jamnova session --effort low       any further arguments go to `claude`

`bin/jamnova session` starts Claude Code in the terminal with only what asset production uses:
Blender and Roblox Studio (their tools loaded on demand), the file, shell and agent tools, Fable
by default; no browser, artifacts, computer use, simulator or skills. Its arguments go to
`claude` (`bin/jamnova session --effort low`). Measured at the first request (2026-12-10, Fable,
a one-word prompt in this repository):

| Configuration | Context at start |
|---|---|
| Desktop app (from the C87 session's records) | about 80,000, and about 90,000 once its connectors joined |
| Terminal, default | 49,400 |
| Terminal, only Blender and Roblox as servers | 47,500 |
| `bin/jamnova session` | 25,400 |

Every request carries the starting context, and a lapsed cache rewrites it, so the lean session
saves about 55,000 to 65,000 tokens on every request over the desktop app. For environment work,
which uses the `roblox-environment-artist` skill, run plain `claude`.

## Roles

| Who | Does | Starts with |
|---|---|---|
| Lead (the main session) | **builds revisions and small assignments itself, one asset after another**; designs the collection; briefs a builder only where it pays (below); judges all work side by side at one scale, sends weak work back, commits, keeps the backlog | CLAUDE.md, this page, the production's `BACKLOG.md`; `art/KNOWLEDGE.md` before designing, briefing or judging |
| `asset-builder` agent (`.claude/agents/asset-builder.md`) | one asset in its own two files; judges its own pictures; reports briefly | CLAUDE.md (GUIDE), `art/KNOWLEDGE.md` in full, its brief, `bin/jamnova context <family>`, one worked example (for a revision, the asset's own scripts instead) |
| `roblox-publisher` agent (`.claude/agents/roblox-publisher.md`, Sonnet; the lead gives it the account's userId in the brief, never in a file) | batch, upload, insert, install, capture, save, write the IDs to the install log, within what the user allowed | CLAUDE.md, its brief (no art documents: the art is judged before it reaches it) |

- **Who builds** (C88). Sequential work is preferred to parallel work: time is cheap, repeated
  start-up is not.
  - **The lead builds it itself** when the assignment is a revision of an existing asset, or a
    small or simple new asset in an established family. It works one asset at a time with the
    "What to read" layers: no brief, no builder start-up, its knowledge and the context card
    already loaded. Measured on C87: four builders spent about $5.40 between them, mostly
    each reading the same 45,000 tokens of start-up; done by the lead, each revision adds about
    15,000.
  - **A builder** (one `asset-builder`) when it gives a real quality or cost advantage: a new
    category or a complex original asset whose exploration would fill the lead's context with
    scripts, logs and discarded pictures; work that needs a long stretch of steps the lead does
    not need to see; or when the lead's context is past the threshold below and a fresh agent
    is cheaper than a fresh session.
  - **One builder at a time**, the next started after the last is judged. Parallel builders
    (at most four, C78) only when the user asks for speed.
- **Start builders fresh, never as forks.** `Agent(subagent_type="asset-builder", prompt=<brief>)`.
  The brief is self-contained: the worktree, the asset, its files, slug, prefix, family, the
  design in a paragraph, what it is paired with, what must be true at the end. (The briefs of
  the creator-house run already were; only the fork was wasted.)
- **The lead does not read builders' logs or sources.** It reads their short reports and
  looks at their pictures, together, at one scale.
- **Every upload and install goes through `roblox-publisher`; the lead does not run them.**
  Each Studio call made by the lead carries the lead's whole context, and an install's data
  (8–10 KB a batch) and its report of IDs would pass through it several times; the publisher
  carries them once, writes the IDs to `roblox_installs.txt`, refreshes the catalogue and
  reports a few lines. The lead passes on, in the brief, exactly what the user has allowed
  (uploads, saving the place), the batch, the slugs, where they stand and any settling to do
  (renames, moving glow into a Model). The lead keeps for itself only Studio work that is a
  decision: looking at a finished asset in the game, arranging a scene.
- **Who needs the art knowledge.** `art/GUIDE.md` is in every agent's context through CLAUDE.md.
  `art/KNOWLEDGE.md` is read by those doing artistic work: the lead when designing, briefing or
  judging, and every builder. Publishers, verification and tooling agents do not load it;
  their briefs carry whatever artistic fact they need (a glow colour, a transparency).

## When to start a fresh session (advisory)

A fresh lean session costs about 40,000 tokens to set up: 25,000 of start (`bin/jamnova
session`), `KNOWLEDGE.md` and the next task's reading, written once at $10 a million on Fable,
**about $0.40**. Carrying context that the next task does not need costs $0.20 a million on
every request, and a lapsed cache rewrites all of it at $10 a million. So:

- **Check the context between assets, never in the middle of one.** Above about **120,000
  tokens**, with another asset of 20 or more requests still to do, finish the current asset,
  record it (backlog, review, commit) and say so: a fresh session is then cheaper (100,000
  unneeded tokens over 20 requests is the $0.40 it costs to start again, and one cache lapse
  alone would cost $1). Below it, or with little left to do, carry on.
- **Hand over through the files, not the conversation:** the backlog says what is done and
  next; the new session reads that, the layers its task names, and nothing else.
- The threshold is advice, not a rule: a long judgement that needs the earlier pictures in
  view is worth its context.

## Building

    bin/jamnova context chairs                         what a builder needs: the capability index and the API, from the code (~10,000 tokens)
    bin/jamnova build chair_t04 --source               form only, seconds
    bin/jamnova build chair_t04 --fast                 painted at half size
    bin/jamnova build chair_t04 --inspect --with       the full run
    bin/jamnova build 'chair_t*' --inspect --status    what is out of date, and why; runs nothing
    bin/jamnova build 'chair_t*' --inspect             rebuild only what changed, four at a time
    bin/jamnova build 'chair_t*' --inspect --verify ../creator-house    and compare byte for byte

`build` hashes each module with everything it imports and its art script, skips what is up to
date, runs the art script only when it changed, keeps the full Blender log on disk and prints
a few lines per asset. Builds are deterministic, so `--verify` is a real reproducibility check.
A change to a shared module makes every asset that imports it stale, and only those.

## Resuming

State lives on disk, not in a conversation:

1. The production's `BACKLOG.md` (what is done, in flight, next; IDs) — updated at every
   checkpoint, read first on resuming.
2. `assets/generated/build-state/<module>.json` — which builds finished, with what inputs.
   After an interruption, run the same `bin/jamnova build` command: finished modules are
   skipped, the rest run.
3. Git checkpoints of scripts and records; `backups/` for what git ignores. When an export is
   shown for approval, commit the scripts that made it first: counter tier 1's approved export
   came from an edit never committed, and can no longer be rebuilt.

A builder that was cut off leaves its files as drafts: say so in the backlog (the creator-house
kitchen drafts for tiers 5 and 7 are kept as a patch in `art/production/creator-house/wip/`).

## Keeping the lead's context small

These are standing practice, for the lead and every agent.

- **Short tool output.** Prefer commands that print little: `build` (a few lines an asset),
  `--status`, `bin/jamnova master build|verify` (a line or two; the full log in `logs/`),
  `tail -40` of a log. A script that reports a lot writes it to a file and prints a summary and
  anything that failed; read the file only for what the summary flags.
- **Incremental work.** Rebuild, re-split or re-upload only what changed: `build` skips what is
  up to date; one-off scripts take the items to redo as arguments (`desk_split.py -- <root> 02 04`).
- **Selective reading** (the layers above). `grep -n` to find, `sed -n START,ENDp` to read the part; a script's own
  docstring for how to call it. Never `cat` a whole module to find one function, and never
  print a data file to pass it on: give its path to the agent or command that uses it.
- **One picture for a set.** Look at a collection on one sheet (`props_collection.py`, the
  split script's `desk-split-sheet.jpg`), not asset by asset.
- **Pictures at the size the question needs.** For whether something arrived, where it stands
  or whether it moves, a small or cropped capture is enough, and a value that can be read (a
  name, a sign's text, a position) is read, not photographed. For artistic judgement, close
  views and anything to be compared side by side, use full resolution. Never shrink a picture
  that a verdict will rest on.
- **Phases in fresh contexts.** A run is phases: design and build, judge, publish, document.
  Hand a separable phase to a fresh agent with a short brief (publishing always; a long
  technical job such as a library rebuild too) so the lead keeps decisions and pictures, not
  logs. At a natural checkpoint (a collection done, a verdict recorded, a phase handed back),
  write the backlog and commit; a compaction or a new session then costs little.
- Measure: `bin/jamnova cost <session>.jsonl --since <ISO> [--turns 10]` reports what a run
  cost, where the context went, and the most expensive turns.

## What not to economise

Looking at pictures (by the builders, and by the lead side by side, at full resolution where a
verdict rests on them), the inspection, the Roblox check (in batches, or alone for anything
untested there; GUIDE, "In the game"), the reproduction tests after a toolkit change,
`art/KNOWLEDGE.md` for anyone doing artistic work, and Fable for design and judgement (C86). These are where the quality comes from; the savings above come from not paying
again and again for context that no decision needed.
