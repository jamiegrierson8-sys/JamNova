# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.9"]
# ///
"""Run Python in the Blender that is open, through the workspace's Blender connection.

    uv run pipeline/blender/live.py step.py            run a file
    uv run pipeline/blender/live.py -c "print(s)"      or a line
    ... --session NAME      `s` is that session: jamnova_session.Session(NAME)
    ... --step "TITLE"      the code is the session's next step (s.step); its report is printed
    ... --look              afterwards, print the path of a picture of the work (s.look())
    ... --port 9877         the Blender listening there (default: BLENDER_PORT, else 9876)
    ... --reload            take up edits made to the jamnova_* modules since Blender started

What the code prints comes back; the exit status is 1 if it raised. The toolkit is importable.
Nothing is kept between calls (a session keeps its state in the Blender file and its folder),
so a call is one whole thought: attach, make a move, print what I need to know. Pictures are
files: `print(s.look())` gives the path to read.

This is the same server the workspace's Blender tools use (mcp-for-blender); it is here so that
a second Blender, on its own port and its own working file, can be driven without touching the
first, and so that a step can be a file rather than a string inside JSON. A second Blender:

    open -n -a Blender --env JAMNOVA_HOME="$PWD" --env BLENDER_PORT=9877 --args work.blend \\
        --python "$PWD/pipeline/blender/jamnova_startup.py"
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
MODULES = ("jamnova_kit", "jamnova_workshop", "jamnova_surface", "jamnova_organic", "jamnova_bake", "jamnova_paint", "jamnova_session")
DONE = "Code executed successfully: "


def wrap(source: str, name: str, session: str | None, reload: bool, step: str | None, look: bool) -> str:
    """The code as sent: the toolkit on the path, the session in `s`, and errors given their own line numbers."""
    lines = ["import sys", f"sys.path.insert(0, {str(HERE)!r}) if {str(HERE)!r} not in sys.path else None"]
    if reload:
        lines += ["import importlib", f"[importlib.reload(sys.modules[m]) for m in {MODULES!r} if m in sys.modules]"]
    lines += ["scope = {'__name__': '__live__'}"]
    if session:
        lines += ["import jamnova_session", f"scope['s'] = jamnova_session.Session({session!r})"]
    lines += [f"print(scope['s'].step({step!r}, {source!r}))" if step else f"exec(compile({source!r}, {name!r}, 'exec'), scope)"]
    if look:
        lines += ["print(scope['s'].look())"]
    return "\n".join(lines)


async def run(code: str, port: int, timeout: float) -> int:
    env = {"PATH": f"{Path.home()}/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin", "HOME": str(Path.home()),
           "DISABLE_TELEMETRY": "true"}
    params = StdioServerParameters(command="mcp-for-blender", args=["--host", "localhost", "--port", str(port)], env=env)
    with open(os.devnull, "w") as errlog:
        async with stdio_client(params, errlog=errlog) as (read, write):
            async with ClientSession(read, write) as client:
                await asyncio.wait_for(client.initialize(), 60)
                result = await asyncio.wait_for(client.call_tool("execute_blender_code", {"code": code}), timeout)
    text = "".join(getattr(block, "text", "") for block in result.content)
    ok = text.startswith(DONE) and not getattr(result, "isError", False)
    if not ok and "{" in text:                      # Blender's error arrives as JSON: show its traceback as it was
        try:
            text = json.loads(text[text.index("{"):]).get("traceback") or text
        except ValueError:
            pass
    print(text[len(DONE):].rstrip("\n") if ok else text.rstrip("\n"))
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?")
    ap.add_argument("-c", dest="code")
    ap.add_argument("--session")
    ap.add_argument("--step", metavar="TITLE")
    ap.add_argument("--look", action="store_true")
    ap.add_argument("--port", type=int, default=int(os.environ.get("BLENDER_PORT") or 9876))
    ap.add_argument("--reload", action="store_true")
    ap.add_argument("--timeout", type=float, default=600)
    args = ap.parse_args()
    if args.file and args.code:
        ap.error("give a file or -c CODE, not both")
    if (args.step or args.look) and not args.session:
        ap.error("--step and --look need --session")
    if args.step and not (args.file or args.code):
        ap.error("--step needs the step's code")
    source = args.code if args.code else Path(args.file).read_text(encoding="utf-8") if args.file else ""
    name = "<live>" if not args.file else str(Path(args.file).resolve())
    return asyncio.run(run(wrap(source, name, args.session, args.reload, args.step, args.look), args.port, args.timeout))


if __name__ == "__main__":
    sys.exit(main())
