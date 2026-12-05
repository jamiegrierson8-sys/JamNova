# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.9"]
# ///
"""Call one tool on a stdio MCP server from the shell, using the workspace's .mcp.json.

    uv run mcp/call.py SERVER --list                 list tools (add --schema for inputs)
    uv run mcp/call.py SERVER TOOL '{"arg": 1}'      call a tool with JSON arguments
    uv run mcp/call.py SERVER TOOL @args.json        read arguments from a file
    ... --save-images DIR                            write returned images to DIR

Useful for scripted pipeline steps and for debugging outside an agent session.
Hosted (HTTP + OAuth) servers are not supported here: use them from Claude Code.
"""
from __future__ import annotations

import argparse
import asyncio
import base64
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HOME = Path(__file__).resolve().parent.parent


def pick(obj, *names):
    for name in names:
        if hasattr(obj, name):
            return getattr(obj, name)
    return None


async def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("server")
    ap.add_argument("tool", nargs="?")
    ap.add_argument("arguments", nargs="?", default="{}")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--schema", action="store_true")
    ap.add_argument("--save-images", metavar="DIR")
    ap.add_argument("--timeout", type=float, default=600)
    args = ap.parse_args()

    servers = json.loads((HOME / ".mcp.json").read_text())["mcpServers"]
    spec = servers.get(args.server)
    if not spec:
        raise SystemExit(f"unknown server {args.server!r}; have: {', '.join(servers)}")
    if spec.get("type") != "stdio":
        raise SystemExit(f"{args.server} is a hosted server (sign-in required); call it from Claude Code")

    raw = args.arguments
    if raw.startswith("@"):
        raw = Path(raw[1:]).read_text()
    arguments = json.loads(raw)

    params = StdioServerParameters(command=spec["command"], args=spec.get("args", []), env=dict(os.environ))
    with open(os.devnull, "w") as errlog:
        async with stdio_client(params, errlog=errlog) as (read, write):
            async with ClientSession(read, write) as session:
                await asyncio.wait_for(session.initialize(), 60)
                if args.list or not args.tool:
                    tools = await session.list_tools()
                    for tool in sorted(tools.tools, key=lambda t: t.name):
                        if args.schema and (not args.tool or tool.name == args.tool):
                            schema = pick(tool, "inputSchema", "input_schema")
                            print(f"## {tool.name}\n{(tool.description or '').strip()}\n{json.dumps(schema, indent=1)}\n")
                        elif not args.schema:
                            print(f"{tool.name}: {(tool.description or '').strip().splitlines()[0][:110] if tool.description else ''}")
                    return 0
                if args.server == "Roblox_Studio" and args.tool != "list_roblox_studios":
                    # Studio attaches to a freshly started StudioMCP process a moment after it
                    # starts; wait for it, and fill in studio_id when the caller left it out.
                    studio_id = None
                    for _ in range(30):
                        listing = await session.call_tool("list_roblox_studios", {})
                        text = "".join(getattr(b, "text", "") for b in listing.content)
                        try:
                            studios = json.loads(text).get("studios", [])
                        except json.JSONDecodeError:
                            studios = []
                        if studios:
                            studio_id = studios[0]["id"]
                            break
                        await asyncio.sleep(0.5)
                    if not studio_id:
                        raise SystemExit("no Roblox Studio session attached (open a place and enable the Studio MCP server)")
                    arguments.setdefault("studio_id", studio_id)
                result = await asyncio.wait_for(session.call_tool(args.tool, arguments), args.timeout)
                index = 0
                for block in result.content:
                    kind = getattr(block, "type", "")
                    if kind == "text":
                        print(block.text)
                    elif kind == "image":
                        index += 1
                        mime = pick(block, "mimeType", "mime_type") or "image/png"
                        if args.save_images:
                            out_dir = Path(args.save_images)
                            out_dir.mkdir(parents=True, exist_ok=True)
                            ext = "jpg" if "jpeg" in mime else mime.split("/")[-1]
                            path = out_dir / f"{args.tool}-{index}.{ext}"
                            path.write_bytes(base64.b64decode(block.data))
                            print(f"[image saved: {path}]")
                        else:
                            print(f"[image {mime}, {len(block.data) * 3 // 4} bytes; pass --save-images DIR to keep it]")
                    else:
                        print(f"[{kind} block]")
                return 1 if pick(result, "isError", "is_error") else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
