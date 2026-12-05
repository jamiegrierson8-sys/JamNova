#!/bin/bash
# Shared environment for JamNova MCP launchers. Sourced, never executed.
# - Resolves JAMNOVA_HOME from this file's location (works wherever the workspace lives).
# - Puts Homebrew (Apple Silicon first) and uv tool bins on PATH, because GUI-launched
#   MCP clients do not inherit the terminal's PATH.
# - Loads .env (if present) without printing anything: stdout belongs to the MCP protocol.

JAMNOVA_HOME="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export JAMNOVA_HOME
export PATH="/opt/homebrew/bin:/opt/homebrew/sbin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH"

if [ -f "$JAMNOVA_HOME/.env" ]; then
  set -a
  # shellcheck disable=SC1091
  . "$JAMNOVA_HOME/.env"
  set +a
fi

jamnova_die() {
  echo "[jamnova] $*" >&2
  exit 1
}
