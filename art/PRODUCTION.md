# Running a production

How a collection is made here at a sensible cost. The art direction is in `GUIDE.md` and
`KNOWLEDGE.md`, the tools in `TOOLKIT.md`; this page is the operating procedure. The measured
reasons for every rule are in `docs/EFFICIENCY.md`.

## Where the money goes

In the runs measured (cameras, PCs, desks, the creator house; Fable 5.2), every model request
carried a context of about 250,000 tokens, both the lead's and the builders'. Builders were
**forks** of the lead: each started with the lead's whole conversation (190,000 to 370,000
tokens) and then printed the shared modules in full to learn the API. Builders were 50 to 76%
of each run's cost. Cost per request is roughly *context × cache-read price + new tokens ×
cache-write price + output × output price*, so the size of the context every request carries
is the first thing to control.

## Models (C80)

Opus (Opus 5.5, `claude-opus-5-5`) is the permanent primary production model: the lead session
and every `asset-builder` run on it (the agent file says `model: opus`). Commits carry
`Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. The one routine exception is the
`roblox-publisher`, which only carries out the fixed Studio routine; it runs on Sonnet and makes
no artistic decisions. Earlier productions (cameras, PCs, desks, the creator house) ran on
Fable 5.2; their measured costs in `docs/EFFICIENCY.md` are Fable's.

## Roles

| Who | Does | Starts with |
|---|---|---|
| Lead (the main session) | designs the collection, writes each builder's brief, judges all work side by side at one scale, sends weak work back, commits, keeps the backlog | CLAUDE.md, this page, the production's `BACKLOG.md`; `art/KNOWLEDGE.md` before designing, briefing or judging |
| `asset-builder` agent (`.claude/agents/asset-builder.md`) | one asset in its own two files; judges its own pictures; reports briefly | CLAUDE.md (GUIDE), `art/KNOWLEDGE.md` in full, its brief, `bin/jamnova context <family>`, one worked example |
| `roblox-publisher` agent (`.claude/agents/roblox-publisher.md`, Sonnet; the lead gives it the account's userId in the brief, never in a file) | batch, upload, insert, install, capture, save, write the IDs to the install log, within what the user allowed | CLAUDE.md, its brief (no art documents: the art is judged before it reaches it) |

- **Start builders fresh, never as forks.** `Agent(subagent_type="asset-builder", prompt=<brief>)`.
  The brief is self-contained: the worktree, the asset, its files, slug, prefix, family, the
  design in a paragraph, what it is paired with, what must be true at the end. (The briefs of
  the creator-house run already were; only the fork was wasted.)
- **At most four builders at once** (C78; and four painted builds fill this Mac's cores).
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

## Building

    bin/jamnova context chairs                         what a builder needs, from the code (~6,000 tokens)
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
3. Git checkpoints of scripts and records; `backups/` for what git ignores.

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
- **Selective reading.** `grep -n` to find, `sed -n START,ENDp` to read the part; a script's own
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
verdict rests on them), the inspection and the Studio check before an asset is called finished,
`art/KNOWLEDGE.md` for anyone doing artistic work, and Opus for design and judgement. These are where the quality comes from; the savings above come from not paying
again and again for context that no decision needed.
