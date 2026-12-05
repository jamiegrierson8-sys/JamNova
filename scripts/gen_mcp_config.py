#!/usr/bin/env python3
"""Generate the project-scoped MCP config (.mcp.json) for the JamNova workspace.

Stdlib only. Never writes secrets: API keys stay in .env and are read by the
launcher scripts at spawn time. An existing .mcp.json is backed up before it is
replaced. Use --print to preview without writing, --desktop to also print a
block you can merge into Claude Desktop's config by hand.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import shutil
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
STUDIO_MCP = Path("/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP")

HOSTED = {
    "meshy": "https://mcp.meshy.ai/mcp",
    "tripo": "https://msapi.tripo3d.ai/mcp",
    "fal-ai": "https://mcp.fal.ai/mcp",
}


def read_env(path: Path) -> dict[str, str]:
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def build(env: dict[str, str]) -> dict:
    launchers = HOME / "mcp" / "launchers"
    servers: dict[str, dict] = {
        # Built into Roblox Studio. Needs "Enable Studio as MCP server" switched on in Studio.
        "Roblox_Studio": {"type": "stdio", "command": str(STUDIO_MCP), "args": []},
        # mcp-for-blender; needs Blender running with the add-on (bin/jamnova blender).
        "blender": {"type": "stdio", "command": str(launchers / "blender.sh"), "args": []},
    }
    if env.get("MESHY_API_KEY"):
        servers["meshy"] = {"type": "stdio", "command": str(launchers / "meshy-local.sh"), "args": []}
    else:
        servers["meshy"] = {"type": "http", "url": HOSTED["meshy"]}
    servers["tripo"] = {"type": "http", "url": HOSTED["tripo"]}
    # World Builder's generation backend (Tripo P1 / PATINA materials via fal).
    servers["fal-ai"] = {"type": "http", "url": HOSTED["fal-ai"]}
    return {"mcpServers": servers}


def desktop_block(config: dict) -> dict:
    """Claude Desktop (Chat) only runs stdio servers from its JSON config."""
    out = {}
    for name, spec in config["mcpServers"].items():
        if spec.get("type") == "stdio":
            out[name] = {"command": spec["command"], "args": spec.get("args", [])}
    return {"mcpServers": out}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--print", action="store_true", help="print the config, write nothing")
    ap.add_argument("--desktop", action="store_true", help="print a Claude Desktop block for manual merging")
    args = ap.parse_args()

    env = read_env(HOME / ".env")
    config = build(env)
    text = json.dumps(config, indent=2) + "\n"

    if args.desktop:
        print(json.dumps(desktop_block(config), indent=2))
        return 0
    if args.print:
        print(text, end="")
        return 0

    target = HOME / ".mcp.json"
    if target.exists():
        if target.read_text() == text:
            print(f"unchanged: {target}")
            return 0
        stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_dir = HOME / "backups" / stamp
        backup_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, backup_dir / ".mcp.json")
        print(f"backed up previous config to {backup_dir / '.mcp.json'}")
    target.write_text(text)
    mode = "local (API key in .env)" if env.get("MESHY_API_KEY") else "hosted (browser sign-in)"
    print(f"wrote {target}")
    print(f"  servers: {', '.join(config['mcpServers'])}")
    print(f"  meshy:   {mode}")
    if not STUDIO_MCP.exists():
        print(f"  warning: {STUDIO_MCP} not found - install or update Roblox Studio", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
