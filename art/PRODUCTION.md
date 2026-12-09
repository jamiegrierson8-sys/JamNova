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
| Lead (the main session) | designs the collection, writes each builder's brief, judges all work side by side at one scale, sends weak work back, commits, keeps the backlog | CLAUDE.md, this page, the production's `BACKLOG.md` |
| `asset-builder` agent (`.claude/agents/asset-builder.md`) | one asset in its own two files; judges its own pictures; reports briefly | CLAUDE.md (GUIDE, KNOWLEDGE), its brief, `bin/jamnova context <family>`, one worked example |
| `roblox-publisher` agent (`.claude/agents/roblox-publisher.md`, Sonnet; the lead gives it the account's userId in the brief, never in a file) | batch, upload, insert, install, capture, save, within what the user allowed | CLAUDE.md, its brief |

- **Start builders fresh, never as forks.** `Agent(subagent_type="asset-builder", prompt=<brief>)`.
  The brief is self-contained: the worktree, the asset, its files, slug, prefix, family, the
  design in a paragraph, what it is paired with, what must be true at the end. (The briefs of
  the creator-house run already were; only the fork was wasted.)
- **At most four builders at once** (C78; and four painted builds fill this Mac's cores).
- **The lead does not read builders' logs or sources.** It reads their short reports and
  looks at their pictures, together, at one scale.
- **Routine Studio work goes to `roblox-publisher`.** Each Studio call made by the lead carries
  the lead's whole context; the publisher's carry a few tens of thousands of tokens. The lead
  passes on, in the brief, exactly what the user has allowed (uploads, saving the place).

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

- Prefer commands that print little: `build` (a few lines an asset), `--status`, `tail -40` of a
  log, `sed -n` of the lines needed. Never `cat` a whole module to find one function.
- Look at a collection on one sheet (`props_collection.py`), not asset by asset.
- At a natural checkpoint (a collection done, a verdict recorded), write the backlog and
  commit; a compaction or a new session then costs little.
- Measure: `bin/jamnova cost <session>.jsonl --since <ISO> [--turns 10]` reports what a run
  cost, where the context went, and the most expensive turns.

## What not to economise

Looking at pictures (by the builders, and by the lead side by side), the inspection and the
Studio check before an asset is called finished, and Opus for design and judgement. These are where the quality comes from; the savings above come from not paying
again and again for context that no decision needed.
