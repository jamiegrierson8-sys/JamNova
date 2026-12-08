# Setup: what was configured and how to reproduce it

Configured on 4 December 2026 on a MacBook Pro (Apple M4 Max, 16 cores, 48 GB, macOS 26.4, arm64).

## 1. Reproduce on another Mac

1. Install the three things a script should not install for you:
   Homebrew (<https://brew.sh>), Roblox Studio (<https://create.roblox.com>, then sign in), and
   Claude Code or the Claude desktop app.
2. Copy this folder to `~/JamNova` (or clone it if you keep it in git). Assets, `.env`,
   `.mcp.json`, `vendor/` and `backups/` are git-ignored and are recreated.
3. Run:

   ```bash
   ~/JamNova/scripts/bootstrap.sh
   ```

   It installs anything missing with Homebrew (`git`, `node`, `python`, `uv`, the Blender cask),
   installs the pinned Blender MCP server, backs up Blender's preferences, installs and enables
   the add-on, clones World Builder at its pinned commit, creates `.env` and the folders,
   generates `.mcp.json` for that machine's paths, and runs the checks. It is idempotent;
   `scripts/bootstrap.sh --check` only reports.
4. Do the five sign-in and permission steps it prints (section 4 below).
5. `bin/jamnova blender`, then `bin/jamnova test`.

## 2. Verified environment

Everything is native Apple Silicon; nothing runs under Rosetta.

| Component | Version | Source | Arch |
|---|---|---|---|
| Homebrew | 7.0.19 | pre-installed, `/opt/homebrew` | arm64 |
| Git | 2.56.1 | Homebrew | arm64 |
| Node.js / npm | 26.14.0 / 11.21.3 | Homebrew | arm64 |
| Python | 3.15.2 | Homebrew | arm64 |
| uv | 0.13.12 | Homebrew | arm64 |
| Blender | 5.3.0 | pre-installed | arm64 |
| Roblox Studio | 0.749.0.7491426 | pre-installed | arm64 (`StudioMCP` too) |
| mcp-for-blender | 2.5.0 (add-on 2.2) | **installed by this setup**: `uv tool install` → `~/.local/bin` | pure Python |
| World Builder | commit `9f37da5` (2026-05-23) | **cloned by this setup** → `vendor/world-builder` | — |

Nothing else was installed. No Homebrew packages were added, no global npm packages, no shell
profile changes (`~/.local/bin` is not added to your PATH; the launchers and CLI add it
themselves).

## 3. The five integrations

### Roblox Studio — official, built in

- Source: <https://create.roblox.com/docs/studio/mcp>. The standalone
  `Roblox/studio-rust-mcp-server` repository is archived; the server now ships inside Studio.
- Config: `command = /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP` (stdio).
- Needs: a place open in Studio and *Assistant → … → Manage MCP Servers → Enable Studio as MCP
  server* switched on (it already was on this machine).
- Uploads and other Open Cloud calls go through Studio's own permission dialog
  (*Assistant → … → Settings → MCP Permissions*); the client never sees credentials.

### Blender — `mcp-for-blender` 2.5.0

- Source: <https://github.com/ahujasid/mcp-for-blender> (37k stars; the PyPI package
  `blender-mcp` was renamed to `mcp-for-blender`).
- Installed with `uv tool install "mcp-for-blender==2.5.0"`; add-on copied by
  `mcp-for-blender install-addon` to
  `~/Library/Application Support/Blender/5.3/scripts/addons/blender_mcp.py` and enabled
  headlessly (this created `userpref.blend`; the prior state is in `backups/`).
- Config: `mcp/launchers/blender.sh` → `mcp-for-blender --host localhost --port 9876`.
- Start Blender with `bin/jamnova blender`. That launches it as a normal app with
  `--online-mode` (network access for that session only; Blender's saved "Allow Online Access"
  preference is left off) and a startup hook that turns on Poly Haven and, if their keys are in
  `.env`, the Meshy / Tripo / Poly Pizza generators.
- Telemetry: the launcher sets `DISABLE_TELEMETRY=true`. Change it in `.env` if you want to
  share usage data with the project.
- Safe mode: `BLENDER_MCP_SAFE_MODE=1` in `.env` makes the server vet every script before it
  runs in Blender. Off by default (upstream default).
- Security note from upstream: the add-on's socket has no authentication. It listens on
  `localhost` only; do not change the bind address.

### Meshy — official

- Source: <https://docs.meshy.ai/api/ai>, <https://github.com/meshy-dev/meshy-mcp-server>.
- Default: hosted server `https://mcp.meshy.ai/mcp` with browser sign-in. Works on any plan,
  stores no key, returns download links (saved with `bin/jamnova fetch`).
- Optional: put `MESHY_API_KEY` in `.env` (paid plan) and run `bin/jamnova mcp-config`; the
  config switches to the local server `@meshy-ai/meshy-mcp-server@0.6.13` through
  `mcp/launchers/meshy-local.sh`, which can save models straight into `assets/generated/meshy/`.
  The key is read from `.env` at launch and never written into a config file.

### Tripo — official (Tripo Studio MCP)

- Hosted server `https://msapi.tripo3d.ai/mcp`, browser sign-in through `oauth.tripo3d.ai`.
- **Why not the older `tripo-mcp` package:** it is alpha, last released April 2025, and needs
  the Tripo Blender add-on, which registers the same `blendermcp_port` setting inside Blender
  as the Blender MCP add-on. The two cannot run in one Blender session. The hosted server avoids
  the clash and needs no key.
- Optional: `TRIPO_API_KEY` in `.env` enables Tripo inside Blender's `generate_3d` tool.

### World Builder — Top3d-ai/world-builder

- "World Builder" is not an MCP server of its own: it is a Claude Code skill pack that builds a
  Blender scene from one reference image, using a Blender MCP server and fal.ai. That is the
  closest match to the name; if you meant a different product, say so and it can be swapped.
- Installed as a pinned checkout in `vendor/world-builder` plus its generation backend, the
  hosted fal MCP server `https://mcp.fal.ai/mcp` (browser sign-in), registered as `fal-ai`.
- Its Node scripts need `FAL_KEY` in `.env`; a run costs roughly $4–12 of fal credit.
- Deliberately **not** installed: its `.claude/settings.json` (auto-approves broad file and
  shell access) and its setup hook (asks for keys to be pasted into chat). Its docs also
  recommend running with permissions skipped; this workspace does not.
- It targets a different Blender MCP server and Windows paths. The adaptation table is in
  `.claude/skills/roblox-environment-artist/references/world-builder.md`.

## 4. Steps only you can do

| # | Step | Why it needs you |
|---|---|---|
| 1 | Open `~/JamNova` in Claude Code and approve the project MCP servers | Claude Code asks before trusting a project's servers |
| 2 | In Claude Code: `/mcp` → **meshy** → Authenticate; same for **tripo** and **fal-ai** | account sign-in |
| 3 | Studio: *Assistant → … → Settings → MCP Permissions* → add `~/JamNova/assets/roblox-ready` as an upload folder | only you can change Studio's MCP permissions (`asset:read` / `asset:write` are already on for the current game) |
| 4 | Optional keys: edit `~/JamNova/.env`, then `bin/jamnova mcp-config` | secrets stay out of chat and out of config files |
| 5 | Decide where test uploads may go (see TEST-REPORT) | uploads are permanent and owned by the game's group |

## 5. Where configuration lives

| File | Purpose | Tracked in git |
|---|---|---|
| `.mcp.json` | project-scoped MCP servers; generated by `scripts/gen_mcp_config.py` with this machine's paths | no |
| `.env` | optional keys and switches, mode 600 | no |
| `.env.example` | template for `.env` | yes |
| `art/` | the art guide, what we have learned, the reference register and the toolkit page (`GUIDE.md`, `KNOWLEDGE.md`, `REFERENCES.md`, `TOOLKIT.md`), with the history in `art/archive/`; `CLAUDE.md` says which to read first | yes |
| `mcp/launchers/*.sh` | start local servers with the right PATH and environment | yes |
| `~/Library/Application Support/Blender/5.3/scripts/addons/blender_mcp.py` | Blender add-on | n/a |
| `~/Library/Application Support/Blender/5.3/config/userpref.blend` | Blender preferences (add-on enabled) | n/a |
| `~/.local/share/uv/tools/mcp-for-blender/` | Blender MCP server | n/a |

**Not modified:** `~/.claude.json`, `~/.claude/settings.json`, and Claude Desktop's
`claude_desktop_config.json`. Servers are registered at project scope only, so they load when
Claude Code is opened in this folder. Registering the same Blender server in two clients at
once makes them fight over Blender's single socket, so the Chat tab was left alone on purpose.
To add the local servers to Claude Desktop's Chat tab anyway, merge the output of
`bin/jamnova mcp-config --desktop` into its config by hand.

## 6. Backups

`backups/<timestamp>/` holds a copy of Blender's user folder and Claude Desktop's config taken
before anything was changed (first run: `backups/20261204-185857/`), and any `.mcp.json` that a
later `mcp-config` replaced.

## 7. Undo

```bash
uv tool uninstall mcp-for-blender
rm "$HOME/Library/Application Support/Blender/5.3/scripts/addons/blender_mcp.py"
# restore Blender preferences from backups/<first timestamp>/Blender-5.3-userdir if wanted
rm -rf ~/JamNova    # removes the workspace, config, vendor checkout and assets
```

## 8. Updating

- Blender MCP: `uvx mcp-for-blender@latest update`, then bump `PINNED_VERSION` in
  `mcp/launchers/blender.sh` and `BLENDER_MCP_VERSION` in `scripts/bootstrap.sh`.
- Roblox Studio updates itself; the MCP binary path does not change.
- Hosted servers need nothing.
- After any update: `bin/jamnova test`.
