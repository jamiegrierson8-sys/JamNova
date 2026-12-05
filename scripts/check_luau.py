#!/usr/bin/env python3
"""Compile-check the Luau recipes in pipeline/roblox against the real Studio compiler.

Each file is sent to Studio wrapped in loadstring(), which COMPILES it and returns any syntax
error but does not run it, so the open place is never modified. Needs Studio open with the
MCP server enabled.

    python3 scripts/check_luau.py            # all recipes
    python3 scripts/check_luau.py scatter    # one recipe
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
WRAPPER = """local source = [=====[
%s
]=====]
local fn, err = loadstring(source, %s)
if fn then
	return "ok"
end
return "COMPILE ERROR: " .. tostring(err)
"""


def main() -> int:
    wanted = set(sys.argv[1:])
    files = sorted((HOME / "pipeline" / "roblox").glob("*.luau"))
    if wanted:
        files = [f for f in files if f.stem in wanted]
    env = dict(os.environ)
    env["PATH"] = f"/opt/homebrew/bin:{Path.home()}/.local/bin:" + env.get("PATH", "")
    uv = shutil.which("uv", path=env["PATH"])
    if not uv:
        raise SystemExit("uv not found")
    failed = 0
    for path in files:
        code = WRAPPER % (path.read_text(), json.dumps(path.name))
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump({"datamodel_type": "Edit", "code": code}, fh)
            args_path = fh.name
        try:
            proc = subprocess.run([uv, "run", "--quiet", str(HOME / "mcp/call.py"), "Roblox_Studio",
                                   "execute_luau", "@" + args_path], capture_output=True, text=True,
                                  env=env, timeout=180)
        finally:
            os.unlink(args_path)
        out = (proc.stdout + proc.stderr).strip()
        ok = proc.returncode == 0 and out.strip().strip('"') == "ok"
        failed += 0 if ok else 1
        print(f"[{'ok' if ok else 'FAIL'}] {path.name}" + ("" if ok else f"\n       {out[:400]}"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
