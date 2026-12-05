# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.9", "httpx>=0.27"]
# ///
"""Independent smoke test for each JamNova MCP integration.

Run with:  bin/jamnova test            (or: uv run mcp/smoke_test.py)
           bin/jamnova test --only blender roblox

Each server is started exactly as .mcp.json starts it, then exercised with the real
MCP protocol: initialize -> tools/list -> one read-only tool call. Nothing here spends
credits, uploads assets or edits a place.

Result levels
  PASS     protocol handshake and a live tool call both worked
  PARTIAL  the server works but something it depends on is not ready (app closed,
           toggle off, not signed in). The detail says what to do.
  FAIL     the server could not be started or spoke no MCP
  SKIP     not configured on this machine
"""
from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import os
import sys
from pathlib import Path

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HOME = Path(__file__).resolve().parent.parent
TIMEOUT = 45


def load_config() -> dict:
    path = HOME / ".mcp.json"
    if not path.exists():
        raise SystemExit("no .mcp.json - run: bin/jamnova mcp-config")
    return json.loads(path.read_text())["mcpServers"]


def pick(obj, *names):
    """The MCP SDK renamed result fields from camelCase to snake_case; accept both."""
    for name in names:
        if hasattr(obj, name):
            return getattr(obj, name)
    return None


def describe(exc: BaseException) -> str:
    """Flatten ExceptionGroups (anyio task groups) down to the real cause."""
    inner = getattr(exc, "exceptions", None)
    if inner:
        return "; ".join(describe(e) for e in inner)
    return f"{type(exc).__name__}: {exc}"


def text_of(result) -> str:
    parts = []
    for block in getattr(result, "content", []) or []:
        if getattr(block, "type", "") == "text":
            parts.append(block.text)
        else:
            parts.append(f"<{getattr(block, 'type', 'block')}>")
    return "\n".join(parts)


async def stdio_probe(spec: dict, calls: list[tuple[str, dict]], wait_for: dict | None = None) -> dict:
    """Start a stdio server, handshake, list tools, run the given read-only calls.

    wait_for maps a tool name to a predicate on its text result; that call is repeated for up
    to ~15 s until the predicate holds (Studio attaches to a new StudioMCP process a moment
    after it starts, so the first answer can be an empty list).
    """
    wait_for = wait_for or {}
    out: dict = {"transport": "stdio", "command": spec["command"]}
    params = StdioServerParameters(command=spec["command"], args=spec.get("args", []),
                                   env={**os.environ, **spec.get("env", {})})
    errlog = open(os.devnull, "w")
    try:
        async with stdio_client(params, errlog=errlog) as (read, write):
            async with ClientSession(read, write) as session:
                init = await asyncio.wait_for(session.initialize(), TIMEOUT)
                info = pick(init, "serverInfo", "server_info")
                out["server"] = f"{getattr(info, 'name', '?')} {getattr(info, 'version', '?')}"
                out["protocol"] = str(pick(init, "protocolVersion", "protocol_version"))
                tools = await asyncio.wait_for(session.list_tools(), TIMEOUT)
                out["tools"] = sorted(t.name for t in tools.tools)
                out["calls"] = {}
                for name, arguments in calls:
                    if name not in out["tools"]:
                        out["calls"][name] = {"ok": False, "text": "tool not offered by this server version"}
                        continue
                    try:
                        predicate = wait_for.get(name)
                        for attempt in range(30 if predicate else 1):
                            res = await asyncio.wait_for(session.call_tool(name, arguments), TIMEOUT)
                            if not predicate or predicate(text_of(res)):
                                break
                            await asyncio.sleep(0.5)
                        failed = bool(pick(res, "isError", "is_error"))
                        out["calls"][name] = {"ok": not failed, "text": text_of(res)[:1500]}
                    except Exception as exc:  # noqa: BLE001 - report every failure mode
                        out["calls"][name] = {"ok": False, "text": f"{type(exc).__name__}: {exc}"}
    finally:
        errlog.close()
    return out


async def http_probe(spec: dict) -> dict:
    """Hosted servers need a browser sign-in we cannot do here: confirm the endpoint is a
    live MCP server that advertises OAuth, and say so plainly."""
    out: dict = {"transport": "http", "url": spec["url"]}
    body = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "jamnova-smoke-test", "version": "1.0"}}}
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    async with httpx.AsyncClient(timeout=TIMEOUT, follow_redirects=True) as client:
        resp = await client.post(spec["url"], json=body, headers=headers)
        out["http_status"] = resp.status_code
        challenge = resp.headers.get("www-authenticate", "")
        if resp.status_code == 200:
            out["handshake"] = "ok without sign-in"
        elif resp.status_code == 401 and "resource_metadata=" in challenge:
            meta_url = challenge.split("resource_metadata=", 1)[1].strip('"').split('"')[0]
            meta = await client.get(meta_url)
            if meta.status_code == 200:
                data = meta.json()
                out["authorization_servers"] = data.get("authorization_servers", [])
                out["scopes"] = data.get("scopes_supported", [])
    return out


# ----------------------------------------------------------------------------- per-server tests
async def test_roblox(spec: dict) -> tuple[str, str, dict]:
    if not Path(spec["command"]).exists():
        return "FAIL", f"{spec['command']} missing - install or update Roblox Studio", {}
    def attached(text: str) -> bool:
        try:
            return bool(json.loads(text).get("studios"))
        except (json.JSONDecodeError, AttributeError):
            return False

    data = await stdio_probe(spec, [("list_roblox_studios", {})], wait_for={"list_roblox_studios": attached})
    call = data.get("calls", {}).get("list_roblox_studios", {})
    n_tools = len(data.get("tools", []))
    if not n_tools:
        return "FAIL", "server started but listed no tools", data
    text = call.get("text", "")
    connected = bool(call.get("ok")) and attached(text)
    if connected:
        return "PASS", f"{n_tools} tools; Studio session visible: {text[:160]}", data
    return ("PARTIAL", f"{n_tools} tools listed, but no Studio session is attached "
            f"(open a place in Studio, then Assistant > ... > Manage MCP Servers > Enable Studio as MCP server). "
            f"Server said: {text[:160] or 'nothing'}", data)


async def test_blender(spec: dict) -> tuple[str, str, dict]:
    code = "import bpy\nprint('JAMNOVA_OK', bpy.app.version_string, len(bpy.data.objects))"
    data = await stdio_probe(spec, [("get_addon_status", {}), ("execute_blender_code", {"code": code}),
                                    ("get_scene_info", {})])
    n_tools = len(data.get("tools", []))
    if not n_tools:
        return "FAIL", "server started but listed no tools", data
    exec_call = data["calls"].get("execute_blender_code", {})
    if exec_call.get("ok") and "JAMNOVA_OK" in exec_call.get("text", ""):
        line = next((ln for ln in exec_call["text"].splitlines() if "JAMNOVA_OK" in ln), "")
        return "PASS", f"{n_tools} tools; ran Python inside live Blender: {line.strip()}", data
    return ("PARTIAL", f"{n_tools} tools listed, but Blender did not answer on the socket "
            f"(start it with: bin/jamnova blender). Server said: {exec_call.get('text', '')[:160]}", data)


async def test_hosted(spec: dict) -> tuple[str, str, dict]:
    data = await http_probe(spec)
    if data.get("handshake"):
        return "PASS", "handshake succeeded", data
    if data.get("authorization_servers"):
        return ("PARTIAL", f"live MCP endpoint, OAuth via {data['authorization_servers'][0]}; "
                "sign in once from Claude Code (/mcp > select server > Authenticate). "
                "Tool calls are untested until then.", data)
    return "FAIL", f"unexpected response (HTTP {data.get('http_status')})", data


async def test_meshy(spec: dict) -> tuple[str, str, dict]:
    if spec.get("type") == "http":
        return await test_hosted(spec)
    data = await stdio_probe(spec, [("meshy_check_balance", {})])
    n_tools = len(data.get("tools", []))
    call = data.get("calls", {}).get("meshy_check_balance", {})
    if n_tools and call.get("ok"):
        return "PASS", f"{n_tools} tools; balance check answered (no credits spent)", data
    if n_tools:
        return "PARTIAL", f"{n_tools} tools listed; balance check failed: {call.get('text', '')[:160]}", data
    return "FAIL", "local Meshy server did not start (check MESHY_API_KEY in .env and Node 18+)", data


TESTS = {
    "Roblox_Studio": test_roblox,
    "blender": test_blender,
    "meshy": test_meshy,
    "tripo": test_hosted,
    "fal-ai": test_hosted,
}
ALIASES = {"roblox": "Roblox_Studio", "studio": "Roblox_Studio", "fal": "fal-ai", "world-builder": "fal-ai"}


async def run(selected: list[str]) -> int:
    config = load_config()
    results = []
    for name in selected:
        if name not in config:
            results.append({"server": name, "status": "SKIP", "detail": "not in .mcp.json", "data": {}})
            continue
        try:
            status, detail, data = await TESTS[name](config[name])
        except BaseException as exc:  # noqa: BLE001 - includes ExceptionGroup from stdio teardown
            if isinstance(exc, (KeyboardInterrupt, SystemExit)):
                raise
            status, detail, data = "FAIL", describe(exc)[:400], {}
        results.append({"server": name, "status": status, "detail": detail, "data": data})
        print(f"[{status:7}] {name:14} {detail}", flush=True)

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = HOME / "docs" / "test-results"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"mcp-smoke-{stamp}.json"
    out_path.write_text(json.dumps({"when": stamp, "results": results}, indent=2) + "\n")
    print(f"\nfull results: {out_path.relative_to(HOME)}")
    return 1 if any(r["status"] == "FAIL" for r in results) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", help="server names: roblox blender meshy tripo fal-ai")
    args = ap.parse_args()
    selected = [ALIASES.get(n, n) for n in (args.only or list(TESTS))]
    unknown = [n for n in selected if n not in TESTS]
    if unknown:
        raise SystemExit(f"unknown server(s): {', '.join(unknown)}")
    return asyncio.run(run(selected))


if __name__ == "__main__":
    sys.exit(main())
