#!/bin/bash
# Blender MCP server (ahujasid/mcp-for-blender, stdio). Talks to the add-on's socket
# server inside a running Blender (start Blender with: bin/jamnova blender).
. "$(dirname "$0")/_env.sh"

PINNED_VERSION="2.5.0"
export BLENDER_HOST="${BLENDER_HOST:-localhost}"
export BLENDER_PORT="${BLENDER_PORT:-9876}"
export DISABLE_TELEMETRY="${DISABLE_TELEMETRY:-true}"
[ "${BLENDER_MCP_SAFE_MODE:-0}" = "1" ] && export BLENDER_MCP_SAFE_MODE=1 || unset BLENDER_MCP_SAFE_MODE

if command -v mcp-for-blender >/dev/null 2>&1; then
  exec mcp-for-blender --host "$BLENDER_HOST" --port "$BLENDER_PORT"
elif command -v uvx >/dev/null 2>&1; then
  exec uvx "mcp-for-blender==$PINNED_VERSION" --host "$BLENDER_HOST" --port "$BLENDER_PORT"
fi
jamnova_die "mcp-for-blender not found. Run scripts/bootstrap.sh (needs uv: brew install uv)."
