# Production efficiency: measurements and changes (2026-12-09)

What the art productions cost, where the cost came from, what was changed on
`experiment/production-efficiency`, and what was measured after. Every figure is marked
**measured** (from session records, build logs or timed runs) or **estimated** (worked out
from measured figures; the working is given). How to run a production with these changes is
in [`art/PRODUCTION.md`](../art/PRODUCTION.md).

Measured with `bin/jamnova cost` (`pipeline/tools/session_cost.py`) over the Claude Code
session records. A streamed response is written several times; each request is counted
once, by request ID. Prices per million tokens: Fable 5.2 $8 in, $40 out; Opus 5.5 $4 / $20;
Sonnet 5.5 $2 / $10; cache reads 2.5% of input on Fable and Opus (5% on Sonnet), cache writes
1.25 × input (5-minute) or 2 × (1-hour).

## 1. Baseline (measured)

All of these runs used Fable 5.2 for the lead and the builders, except C74 (Opus 5.5, no
builders). The difference between Fable and Opus results is a model difference, not a
framework one, and is not used below.

| Run | Cost | Lead | Builders | Builders' share | Requests | Builders | Median context, lead / builder |
|---|---:|---:|---:|---:|---:|---:|---|
| Cameras (C62) | $74.0 | $20.4 | $53.6 | 72% | 377 | 4 | 274K / 255K |
| PCs (C70) | $57.3 | $27.8 | $29.5 | 51% | 298 | 7 | 238K / 248K |
| Desks (C72) | $121.9 | $23.5 | $98.4 | 81% | 527 | 9 | 256K / 252K |
| Creator house (C77) | $312.1 | $73.6 | $238.5 | 76% | 1,292 | 36 | 243K / 259K |
| Whole session d791 (2 days) | $791.3 | $305.0 | $486.3 | 61% | 3,772 | 69 | 237K / 239K |

Where it went (creator house, measured):

- **Every request carried about 250,000 tokens.** The builders were *forks*: each began with
  the lead's whole conversation (median first context 221,313 tokens) although its brief was
  self-contained (median 3,172 characters). Builders' input side (cache writes $79.7 + reads
  $45.5) was $125 of their $238.5; output (code and reasoning) $113.3.
- **Builders paid to write the inherited context to the cache**: 37 whole-context cache writes
  of 50,000 tokens or more, $34.2.
- **Builders learned the toolkit by printing it.** 80% of the text the builders' tools
  returned was source files printed whole with `cat`/`sed`/`head`: 2.1 million characters
  (about 520,000 tokens) over 341 calls. Each of those tokens was then re-read on every later
  request of that builder.
- **The lead's cache was rewritten whole 14 times** ($27.8): a large context that expires
  while the lead waits for builders is paid for again.
- **Routine Studio work ran in the lead's context**: 196 Roblox calls (60 `execute_luau`,
  57 `open_cloud_invoke`, 47 `screen_capture`, 14 `insert_asset`, 9 `list_roblox_studios`,
  9 `save_place`), each a request of about 240,000 tokens.
- Per builder (18 chair and stand builders): median $4.95, 22 requests, 0.12–0.69 h.

Local compute (measured on this Mac, M4 Max, 16 cores, Blender 5.3.0):

- A painted chair build takes 30 s to several minutes; Blender's start is under a second, so
  one process per build costs nothing worth saving. The time is in the asset's own painting
  (NumPy) and in UV packing, both single-threaded: builds parallelise cleanly.
- Builds are deterministic: a rebuild is byte-identical, GLB and manifest.
- There was no build record: what was out of date after a change or an interruption was
  judged by hand. In the creator house the builders ran 229 Blender builds and the lead 26
  more (measured from the commands).
- The regression suite took 266 s; 236 s of it is the paint test, 97% of which is
  `uv.pack_islands(shape_method="CONCAVE")` (12 calls, about 18 s each; profiled).

## 2. Changes

| Overhead | Change |
|---|---|
| Builders inherit the lead's context | `.claude/agents/asset-builder.md`: builders start **fresh** with the brief; `BUILDERS.md` and `PRODUCTION.md` say never fork |
| Builders print shared modules to learn them | `bin/jamnova context <family>`: contract, API card read from the code (every re-exported helper with its line), the family's standards and worked-example outlines, about 6,000 tokens; the agent reads one function with `sed -n` when it needs more |
| Verbose build output in context | `bin/jamnova build`: the full log to a file, a few lines per asset to the agent |
| Rebuilding what has not changed; no record after an interruption | `bin/jamnova build`: content hash of each module with its import closure, art script, flags and Blender version; skip what is up to date; state written atomically on success; same command resumes |
| Builds one after another | `bin/jamnova build` runs stale modules four at a time (`--jobs`) |
| Checking reproducibility by eye | `--verify DIR`: byte comparison with another checkout |
| Routine Studio work in the lead's context | `.claude/agents/roblox-publisher.md`: the documented routine in a fresh Sonnet agent with its hard rules (private place only, new assets only, save only when allowed) |
| Cost invisible until afterwards | `bin/jamnova cost`: a run's cost by thread and kind, context sizes, large cache writes, re-reads, the most expensive turns |
| Resuming from conversation memory | `PRODUCTION.md` "Resuming": the backlog, build state and git checkpoints; the creator house's cut-off kitchen drafts saved as a patch |

Unchanged on purpose: the art direction and how work is judged; every shared modelling
module; every approved asset, its scripts and exports; the strongest model for design and
judgement; looking at the pictures.

## 3. After (measured)

### Local builds (measured; the ten creator-house chairs, `--inspect`)

| Case | Before (one Blender per chair, one after another) | After (`bin/jamnova build`) |
|---|---:|---:|
| All ten, cold | 1,360 s | 500 s (four at once), −63% |
| Nothing changed | 1,360 s if rebuilt to be sure; otherwise judged by hand | 2 s: all ten reported up to date |
| One chair's script changed (tier 7) | 1,360 s, or knowing by hand which one | 367 s: that chair only |
| Is the output what the creator house exported? | look at pictures | 20 of 20 files byte-identical (`--verify`) |
| What is out of date across 24 modules | by hand | `--status`: 15 would run, each with its reason |

CPU time is the same either way; the runner saves wall-clock and repeated work, not compute.
The parallel run is bounded by its two slowest chairs (tiers 7 and 10, about 6 minutes each:
their own NumPy painting on one core). Both runs shared the machine with the regression suite,
the A/B builder and a running Roblox Player, so absolute times carry some contention.

### A builder started fresh (measured; one A/B run, Fable 5.2 as the original builders)

A general-purpose agent given the `asset-builder` instructions and the original chair-tier-2
brief (renamed `bench_chair02`, told not to look at the approved chair), compared with the nine
chair builders of the creator house, all forks, same model, same family, same kind of brief:

| | Fork builders (9 chairs) | Fresh builder |
|---|---:|---:|
| Context at the first request | 207,704 | 41,613 (−80%) |
| Median context per request | about 270,000 | 123,400 (−54%) |
| Whole-context cache writes (≥ 50K tokens) | 37 across the house's 36 builders, $34.2 | 0 |
| Cost per request, median | $0.206 | $0.124 (−40%) |
| Input side per request (cache writes + reads) | $0.091 | $0.073 (−20%) |
| Requests; cost of the asset | 12–31; $2.12–$9.03 (median $5.10; tier 2: 12 and $2.12) | 25; $3.10 |
| Build output per build | 717 characters | 535 characters |
| Source printed to learn the toolkit | median 28,819 characters | 42,961 characters, plus the 23,065-character context pack |
| Result | approved chairs, inspection clean | inspection clean (0 back faces, 0 surfaces in one plane, 0 pieces touching nothing), 9,306 triangles, 101 texels per unit |

Read with care: this is one run. The fresh builder iterated twice as much as the tier-2 fork
(6 builds against 4), so the asset cost more in total than that fork while each request cost
less. The fork builders printed less source because the lead's conversation they inherited
already held the toolkit; the context pack replaces about 150,000 inherited tokens with about
6,000 written for the purpose. By eye the result stands with the approved tier-2 chair: the
same clear tier, clean painted plastic and fabric, and a memorable touch (a sticker cluster on
the back shell). The builder's notes on what the card lacked (`Asset.add/t/done`, `v1.rod`,
`kit.loft`, `kit.rrect`) were acted on: the card now lists inherited methods and every helper
the worked examples call, and a test holds it to that.

### Regression tests (measured)

All eight test files pass after the changes: bake 73, inspect 38, organic 73, paint 56,
reproduce 11, session 114, surface 154 checks, and the new `tools` tests (session cost,
incremental builds, context pack). No test was removed. No approved asset's script, texture,
scene or export was changed on this branch (`git diff` since the merge touches only documents,
`bin/jamnova` and `tests/run.py`), and the rebuilt chairs are byte-identical to the
creator-house exports.

## 4. Overhead reduction

Avoidable overhead is cost or time that no decision needed. At the creator house's scale
(estimated from the measured parts above; the working is given):

| Overhead | Before | After | Reduction |
|---|---:|---:|---:|
| Builders reading inherited context: 973 requests × about 150,000 tokens × $0.20/M | $29 | about $0 | ~100% |
| Builders' whole-context cache writes | $34.2 (measured) | about $16: a fresh builder writes its own start, about 45,000 tokens, $0.45 × 36 | ~53% |
| Routine Studio work in the lead's context: 196 requests × 240,000 tokens × $0.20/M | $9.4 | about $0.8 in `roblox-publisher` (Sonnet, about 40,000 tokens) | ~91% |
| **Inference overhead, total** | **about $73** | **about $17** | **~77%** |
| Rebuilding ten chairs to be sure (wall-clock) | 1,360 s | 2 s | 99.9% |
| Rebuilding after one change | 1,360 s | 367 s | 73% |
| A full collection rebuild (wall-clock) | 1,360 s | 500 s | 63% |

That is above the 50% target on each line, with two cautions. The builder line rests on one
A/B run (the per-request saving was measured; the total for a run is worked out from it). The
publisher line is an estimate only: the agent is written and checked against the routine the
creator house used, but it was not run, since uploading and saving the place need the user's
yes.

What this is not: a halving of the whole bill. In the creator house the builders' output
tokens (code and reasoning, $113 of $238.5) and the lead's design, judging and reporting are
the work itself, and are left as they were.

## 5. Remaining bottlenecks

1. **Builders' output tokens** (47% of builder cost): the modelling and the reasoning about
   it. Not cut, by design. The one lever is fewer rounds: `--source`, then `--fast`, then one
   full run, which the agent's instructions already say.
2. **The lead's own context.** About 240,000 tokens a request, and rewritten whole when it
   expires while the lead waits for builders (14 times, $27.8, in the creator house). Fresh
   builders with short reports and Studio work in the publisher slow its growth; checkpointing
   the backlog and starting a new lead session at natural breaks would cut it further. This is
   a habit `PRODUCTION.md` asks for, not something a tool enforces.
3. **The critical path in a build** is an asset's own painting: chairs 7 and 10 take about 6
   minutes each on one core, so a collection cannot finish sooner than its slowest asset.
   Approved scripts are not touched; new assets can be profiled the same way
   (`cProfile` under background Blender).
4. **UV packing.** `uv.pack_islands(shape_method="CONCAVE")` is 97% of the paint test (236 s
   of the suite's 266 s) and a large share of every painted build. A cache of packed UVs keyed
   on the mesh would remove it from rebuilds of an unchanged mesh. It belongs in a shared
   module, so it needs its own reproducibility tests and the user's agreement first.
5. **Unmeasured until used:** the publisher agent (needs an upload the user allows) and a
   second A/B builder on a different family. `bin/jamnova cost` measures both after the next
   production.
6. **Builder notes still open:** `--fast` at half size shows speckled occlusion on pale
   plastic that full size does not; a paired asset with no picture in `props-run` (desk tier
   2) can only be seen through `--with`.

## 6. Where things are

- Branch `experiment/production-efficiency`: cut from the creator house's checkpoint
  `cf9d1c3` (which already held the Fable framework and toolkit), with
  `experiment/opus-production` merged in (Opus chairs v3 and v4, its handover archived) and
  later `experiment/creator-house` up to `a34dd07` (kitchen tiers 5–10, baking sets). It
  contains `main`, `experiment/framework-and-toolkit`, `record-pc-tiers-verdict` and
  `desk-v2-baseline`; nothing was merged into `main`, and every source branch is as it was.
  Git-ignored assets were copied in (APFS clones, then newer files from the creator house);
  the creator house's kitchen drafts as they stood when cut off are kept as a patch in
  `art/production/creator-house/wip/`.
- Tools: `pipeline/tools/` (`jn_build.py`, `context_pack.py`, `session_cost.py`) through
  `bin/jamnova build|context|cost`; tests in `pipeline/tools/tests`, part of
  `pipeline/blender/tests/run.py`.
- Agents: `.claude/agents/asset-builder.md`, `.claude/agents/roblox-publisher.md`.
- How to run a production: `art/PRODUCTION.md`. The A/B builder's two scripts:
  `art/archive/benchmarks/2026-12-09-fresh-builder/`.
