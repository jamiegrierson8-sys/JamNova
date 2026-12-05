#!/bin/bash
# Meshy LOCAL MCP server (official @meshy-ai/meshy-mcp-server, stdio).
# Only used when MESHY_API_KEY is set in .env; otherwise the workspace uses the hosted
# server at https://mcp.meshy.ai/mcp with browser sign-in. The key is read from .env
# and passed in the process environment: it is never written to any MCP config file.
. "$(dirname "$0")/_env.sh"

PINNED_VERSION="0.6.13"
[ -n "${MESHY_API_KEY:-}" ] || jamnova_die "MESHY_API_KEY is empty in $JAMNOVA_HOME/.env. Add it, or run 'bin/jamnova mcp-config' to switch back to the hosted Meshy server."
command -v npx >/dev/null 2>&1 || jamnova_die "npx not found. Install Node.js 18+ (brew install node)."

# Downloads land in assets/generated/meshy/meshy_output unless a tool call passes save_to.
mkdir -p "$JAMNOVA_HOME/assets/generated/meshy"
cd "$JAMNOVA_HOME/assets/generated/meshy" || exit 1
export MESHY_API_KEY
exec npx -y "@meshy-ai/meshy-mcp-server@$PINNED_VERSION"
