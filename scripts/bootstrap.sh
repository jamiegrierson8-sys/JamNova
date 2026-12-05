#!/bin/bash
# JamNova workstation bootstrap (macOS, Apple Silicon). Idempotent: safe to re-run.
#
#   scripts/bootstrap.sh            install what is missing, configure, verify
#   scripts/bootstrap.sh --check    change nothing; only report (same as bin/jamnova doctor)
#
# It never overwrites configuration without a copy in backups/<timestamp>/, never touches
# Claude's own config files, and never asks for or stores API keys.
set -euo pipefail

JAMNOVA_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="/opt/homebrew/bin:/opt/homebrew/sbin:$HOME/.local/bin:/usr/local/bin:$PATH"

BLENDER_MCP_VERSION="2.5.0"
WORLD_BUILDER_REPO="https://github.com/Top3d-ai/world-builder.git"
WORLD_BUILDER_COMMIT="9f37da563ae6ec3a86755df536489d0d52991c09"
BLENDER_APP="/Applications/Blender.app"
BLENDER_BIN="$BLENDER_APP/Contents/MacOS/Blender"
STUDIO_APP="/Applications/RobloxStudio.app"
BLENDER_USER_DIR="$HOME/Library/Application Support/Blender"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="$JAMNOVA_HOME/backups/$STAMP"

say()  { printf '\n\033[1m== %s\033[0m\n' "$*"; }
note() { printf '   %s\n' "$*"; }
warn() { printf '   \033[33mwarning:\033[0m %s\n' "$*"; }
die()  { printf '   \033[31merror:\033[0m %s\n' "$*" >&2; exit 1; }

if [ "${1:-}" = "--check" ]; then
  exec "$JAMNOVA_HOME/bin/jamnova" doctor
fi

say "1. Platform"
[ "$(uname -s)" = "Darwin" ] || die "this bootstrap is for macOS"
ARCH="$(uname -m)"
note "macOS $(sw_vers -productVersion), $ARCH"
[ "$ARCH" = "arm64" ] || warn "not Apple Silicon; everything still works but native arm64 was the target"

say "2. Homebrew and command-line tools"
if ! command -v brew >/dev/null 2>&1; then
  die "Homebrew is not installed. Install it from https://brew.sh (needs your password), then re-run."
fi
note "brew $(brew --version | head -1 | awk '{print $2}') at $(brew --prefix)"
need_formula() {  # command, formula
  if command -v "$1" >/dev/null 2>&1; then
    note "$1: $("$1" --version 2>&1 | head -1)"
  else
    note "installing $2 with Homebrew"
    brew install "$2"
  fi
}
need_formula git git
need_formula node node
need_formula python3 python
need_formula uv uv

say "3. Applications"
if [ -d "$BLENDER_APP" ]; then
  note "Blender: $("$BLENDER_BIN" --version 2>/dev/null | head -1) ($(lipo -archs "$BLENDER_BIN" 2>/dev/null))"
else
  note "installing Blender with Homebrew (native Apple Silicon build)"
  brew install --cask blender
fi
if [ -d "$STUDIO_APP" ]; then
  note "Roblox Studio: $(defaults read "$STUDIO_APP/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)"
  [ -x "$STUDIO_APP/Contents/MacOS/StudioMCP" ] || warn "StudioMCP binary missing: update Roblox Studio"
else
  warn "Roblox Studio is not installed. Download it from https://create.roblox.com, sign in, then re-run."
fi

say "4. Blender MCP server (mcp-for-blender $BLENDER_MCP_VERSION)"
INSTALLED_TOOLS="$(uv tool list 2>/dev/null || true)"
if printf '%s\n' "$INSTALLED_TOOLS" | grep "^mcp-for-blender v$BLENDER_MCP_VERSION" >/dev/null; then
  note "already installed"
else
  uv tool install --force "mcp-for-blender==$BLENDER_MCP_VERSION"
fi
command -v mcp-for-blender >/dev/null 2>&1 || die "mcp-for-blender not on PATH after install (expected in ~/.local/bin)"

say "5. Backups"
mkdir -p "$BACKUP_DIR"
if [ -d "$BLENDER_USER_DIR" ]; then
  cp -Rp "$BLENDER_USER_DIR" "$BACKUP_DIR/Blender-userdir"
  note "Blender preferences and add-ons -> backups/$STAMP/Blender-userdir"
fi
DESKTOP_CFG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
if [ -f "$DESKTOP_CFG" ]; then
  cp -p "$DESKTOP_CFG" "$BACKUP_DIR/claude_desktop_config.json"
  note "Claude Desktop config snapshot (not modified by this script) -> backups/$STAMP/"
fi
chmod -R go-rwx "$BACKUP_DIR"

say "6. Blender add-on"
if [ -x "$BLENDER_BIN" ]; then
  mcp-for-blender install-addon | sed 's/^/   /'
  "$BLENDER_BIN" -b --python-exit-code 1 --python-expr "
import bpy, addon_utils
addon_utils.enable('blender_mcp', default_set=True, persistent=True)
bpy.ops.wm.save_userpref()
print('JAMNOVA_ADDON_ENABLED', 'blender_mcp' in bpy.context.preferences.addons)
" 2>&1 | grep -E "JAMNOVA_ADDON_ENABLED|Error" | sed 's/^/   /' || die "could not enable the add-on"
else
  warn "skipped: Blender not installed"
fi

say "7. World Builder (pinned checkout)"
WB_DIR="$JAMNOVA_HOME/vendor/world-builder"
if [ -d "$WB_DIR/.git" ]; then
  note "present at $(git -C "$WB_DIR" rev-parse --short HEAD)"
else
  mkdir -p "$JAMNOVA_HOME/vendor"
  git clone --quiet "$WORLD_BUILDER_REPO" "$WB_DIR"
  git -C "$WB_DIR" -c advice.detachedHead=false checkout --quiet "$WORLD_BUILDER_COMMIT"
  note "cloned at $(git -C "$WB_DIR" rev-parse --short HEAD)"
fi
note "reference only: its settings.json and hooks are NOT installed into this workspace"

say "8. Workspace folders and .env"
for d in assets/generated/meshy assets/generated/tripo assets/generated/roblox assets/generated/fal \
         assets/generated/blender assets/reference assets/textures assets/blender assets/roblox-ready \
         assets/previews worlds input logs; do
  mkdir -p "$JAMNOVA_HOME/$d"
done
if [ ! -f "$JAMNOVA_HOME/.env" ]; then
  cp "$JAMNOVA_HOME/.env.example" "$JAMNOVA_HOME/.env"
  note "created .env from the template (all keys empty)"
fi
chmod 600 "$JAMNOVA_HOME/.env"
chmod +x "$JAMNOVA_HOME/bin/jamnova" "$JAMNOVA_HOME"/mcp/launchers/blender.sh "$JAMNOVA_HOME"/mcp/launchers/meshy-local.sh

say "9. MCP configuration (.mcp.json)"
python3 "$JAMNOVA_HOME/scripts/gen_mcp_config.py" | sed 's/^/   /'

say "10. Verification"
"$JAMNOVA_HOME/bin/jamnova" doctor | sed 's/^/   /' || true

cat <<EOF

== Steps only you can do (sign-ins and permissions)
   1. Open this folder in Claude Code and approve the project's MCP servers when asked.
   2. Roblox Studio: open a place, then Assistant > ... > Manage MCP Servers >
      turn on "Enable Studio as MCP server".
   3. In Claude Code run /mcp and choose Authenticate for: meshy, tripo, fal-ai.
   4. To import models: in Studio open Assistant > ... > Settings > MCP Permissions,
      enable Publish & manage assets (asset:read, asset:write) and add
      $JAMNOVA_HOME/assets/roblox-ready as an upload folder.
   5. Optional keys go in $JAMNOVA_HOME/.env (edit the file yourself), then run
      bin/jamnova mcp-config.
   Then: bin/jamnova blender   and   bin/jamnova test
EOF
