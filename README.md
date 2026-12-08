# JamNova workstation

An AI-assisted Roblox game-development workspace: five MCP integrations, a central asset
library, a generate → clean → export → import pipeline, and an environment-artist skill.

| Integration | What it is | How it connects |
|---|---|---|
| **Roblox Studio** | Roblox's official MCP server, built into Studio | local binary inside `RobloxStudio.app` |
| **Blender** | `mcp-for-blender` 2.5.0 (ahujasid) + its add-on | local server ↔ add-on socket on `localhost:9876` |
| **Meshy** | Meshy's official MCP server | hosted, browser sign-in (or local with an API key) |
| **Tripo** | Tripo Studio's official MCP server | hosted, browser sign-in |
| **World Builder** | Top3d-ai/world-builder skill pack + fal.ai MCP | vendored checkout + hosted fal server |

## Daily use

```bash
bin/jamnova blender        # start Blender with the MCP bridge
bin/jamnova studio         # open Roblox Studio (open a place; MCP server enabled in Assistant)
bin/jamnova test           # confirm all five integrations
```

Then open this folder in Claude Code and ask for what you want, for example
*"Build a small sun-bleached fishing dock next to the spawn"* or
*"Generate a treasure chest, 4 studs tall, and bring it into Studio"*.
The `roblox-environment-artist` skill takes it from there.

Without an agent, the pipeline is three commands:

```bash
bin/jamnova fetch "<download url>" --provider meshy --slug treasure-chest
bin/jamnova prep assets/generated/meshy/treasure-chest/treasure-chest.glb --slug treasure-chest --height-studs 4
bin/jamnova list
```

## Where things live

```
assets/reference/            reference and concept images
assets/generated/<provider>/ raw AI output, untouched (meshy, tripo, fal, roblox, blender)
assets/textures/             texture sets and palettes
assets/blender/              Blender projects (one working .blend per prepped asset)
assets/roblox-ready/<slug>/  final .glb + .fbx + manifest — the Studio upload folder
assets/previews/             a preview render per asset; QA sheets under qa/<slug>/
assets/registry.jsonl        every prepped asset, its size, triangle count and Roblox asset ID
worlds/<slug>/               per-environment brief, style bible, plan, captures, log
art/                         the art framework: GUIDE.md, KNOWLEDGE.md, REFERENCES.md, TOOLKIT.md;
                             references/ (pictures, captures, reviews); archive/ (history)
pipeline/                    Blender prep script and Luau recipes for Studio
mcp/                         launchers, smoke test, shell tool-caller
.claude/skills/              the environment-artist skill
vendor/world-builder/        third-party checkout (reference only)
backups/                     copies of every config this setup touched
```

## Documentation

- [docs/SETUP.md](docs/SETUP.md) — what was installed and why, and how to reproduce it on another Mac
- [docs/WORKFLOW.md](docs/WORKFLOW.md) — the asset pipeline and environment workflow in detail
- [docs/TEST-REPORT.md](docs/TEST-REPORT.md) — the environment and integration tests of 4 December 2026 (the modelling toolkit's tests: `art/TOOLKIT.md`)
- [art/GUIDE.md](art/GUIDE.md) — the art direction, how the agent works and judges, and how knowledge is kept
- [art/KNOWLEDGE.md](art/KNOWLEDGE.md) — what has been learned so far, by kind of asset, with open questions
- [art/REFERENCES.md](art/REFERENCES.md) — what the agent looks at, the state of every asset, and pack licences
- [art/TOOLKIT.md](art/TOOLKIT.md) — the modelling toolkit and its tests
- [art/archive/](art/archive/README.md) — your notes word for word, the earlier framework and the studies
