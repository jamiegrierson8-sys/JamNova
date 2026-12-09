#!/usr/bin/env python3
"""Build assets incrementally, in parallel, and resumably: `bin/jamnova build`.

    bin/jamnova build chair_t02 'oven_t0*' [--source | --fast] [--inspect] [--with] [--open] [--cut] [--studio]
                      [--jobs N] [--force] [--status] [--verify DIR] [--verbose]

For each build module (`pipeline/blender/builds/<name>.py`, a `props_v1` asset) it works out
what the result depends on: the module, every local module it imports (followed through
`pipeline/blender/` and `builds/`), its art script `<name>_art.py` and that script's imports,
the Blender version and the flags asked for. A content hash of all of that is the module's
stamp. A module whose stamp and outputs are unchanged since its last successful run is
skipped; anything else is run:

1. the art script with uv, if it or its imports changed or its atlas is missing;
2. Blender in the background (`props_run.py`), with its whole output written to
   `assets/generated/build-logs/<name>.log`, and only the lines that matter printed:
   triangles, time, the inspection's findings, the export.

Up to `--jobs` Blenders run at once (default 4: a painted build keeps about three of this
Mac's cores busy). State is kept per module in `assets/generated/build-state/<name>.json`,
written when a build succeeds, so an interrupted run resumes where it stopped: run the same
command again. `--status` says what would run and why, without running anything.
`--verify DIR` compares each finished GLB and manifest byte for byte with the same files under
another checkout's `assets/generated/blender/` (builds are deterministic: a difference is a
real change). Exit status is 0 only if every module built (and verified).
"""

from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import fnmatch
import hashlib
import json
import os
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = os.path.join(ROOT, "pipeline", "blender")
BUILDS = os.path.join(LIB, "builds")
GEN = os.path.join(ROOT, "assets", "generated")
STATE = os.path.join(GEN, "build-state")
LOGS = os.path.join(GEN, "build-logs")
RUN = os.path.join(GEN, "props-run")
BLENDER = os.environ.get("BLENDER") or "/Applications/Blender.app/Contents/MacOS/Blender"
STAGES = ("--source", "--fast")
PASS = ("--inspect", "--export", "--with", "--open", "--cut", "--studio")
KEEP = ("triangles", "texels", "back faces", " - ", "Error", "Traceback", "error:", ".glb", "whole:", "pieces:")
_print = threading.Lock()


def say(*a):
    with _print:
        print(*a, flush=True)


# ----------------------------------------------------------------- what a module depends on
def local(name: str) -> str | None:
    for d in (BUILDS, LIB):
        p = os.path.join(d, name + ".py")
        if os.path.exists(p):
            return p
    return None


def imports(path: str) -> set[str]:
    try:
        tree = ast.parse(open(path, encoding="utf-8").read(), path)
    except SyntaxError:
        return set()
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out.update(a.name.split(".")[0] for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
            out.add(n.module.split(".")[0])
        elif isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) in ("module", "import_module"):
            if n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                out.add(n.args[0].value)              # H.module("chair_t01"): a module a build pulls in by name
    return out


def closure(path: str) -> list[str]:
    seen, todo = set(), [path]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        for name in imports(p):
            q = local(name)
            if q and q not in seen:
                todo.append(q)
    return sorted(seen)


def constants(path: str) -> dict:
    """Literal module-level assignments (FAMILY, SLUG, ...), including tuple assignments."""
    out = {}
    for n in ast.parse(open(path, encoding="utf-8").read(), path).body:
        if not isinstance(n, ast.Assign):
            continue
        for t in n.targets:
            if isinstance(t, ast.Name) and isinstance(n.value, ast.Constant):
                out[t.id] = n.value.value
            elif isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) and len(t.elts) == len(n.value.elts):
                for a, b in zip(t.elts, n.value.elts):
                    if isinstance(a, ast.Name) and isinstance(b, ast.Constant):
                        out[a.id] = b.value
    return out


def digest(files: list[str], extra: str = "") -> str:
    h = hashlib.sha256(extra.encode())
    for f in files:
        h.update(os.path.relpath(f, ROOT).encode())
        with open(f, "rb") as fh:
            h.update(hashlib.sha256(fh.read()).digest())
    return h.hexdigest()[:20]


_bv = None


def blender_version() -> str:
    global _bv
    if _bv is None:
        try:
            _bv = subprocess.run([BLENDER, "--version"], capture_output=True, text=True, timeout=60).stdout.split("\n")[0]
        except (OSError, subprocess.TimeoutExpired):
            _bv = "unknown"
    return _bv


class Job:
    def __init__(self, name: str, flags: list[str]):
        self.name = name
        self.path = os.path.join(BUILDS, name + ".py")
        self.const = constants(self.path)
        self.slug = self.const.get("SLUG", name)
        self.family = self.const.get("FAMILY", "")
        self.flags = flags
        art = os.path.join(BUILDS, name + "_art.py")
        self.art = art if os.path.exists(art) else None
        self.art_files = closure(self.art) if self.art else []
        self.art_stamp = digest(self.art_files) if self.art else ""
        self.files = closure(self.path)
        self.stamp = digest(self.files, "|".join([blender_version(), " ".join(sorted(flags)), self.art_stamp]))
        self.state_path = os.path.join(STATE, name + ".json")
        self.log = os.path.join(LOGS, name + ".log")

    def outputs(self) -> list[str]:
        out = []
        if "--source" in self.flags:
            return [os.path.join(RUN, f"{self.slug}-source.png")]
        out.append(os.path.join(RUN, f"{self.slug}.png"))
        if "--inspect" in self.flags or "--export" in self.flags:
            base = os.path.join(GEN, "blender", self.slug)
            out += [os.path.join(base, f"{self.slug}.glb"), os.path.join(base, f"{self.slug}.props.json")]
        for f, suffix in (("--with", "-with"), ("--open", "-open"), ("--studio", "-studio")):
            if f in self.flags:
                out.append(os.path.join(RUN, f"{self.slug}{suffix}.png"))
        return out

    def atlas(self) -> str:
        return os.path.join(ROOT, "assets", "textures", self.family, f"{self.slug}-atlas.png")

    def state(self) -> dict:
        try:
            return json.load(open(self.state_path))
        except (OSError, ValueError):
            return {}

    def why(self) -> str | None:
        """None if up to date; otherwise the reason to run."""
        s = self.state()
        if not s:
            return "never built here"
        if s.get("stamp") != self.stamp:
            changed = [os.path.relpath(f, BUILDS) for f in self.files + self.art_files
                       if s.get("hashes", {}).get(os.path.relpath(f, ROOT)) != digest([f])]
            return "changed: " + (", ".join(changed[:4]) + (" …" if len(changed) > 4 else "") if changed else "flags or Blender")
        for o in self.outputs():
            rec = s.get("outputs", {}).get(os.path.relpath(o, ROOT))
            if not os.path.exists(o):
                return "missing " + os.path.basename(o)
            st = os.stat(o)
            if rec != [st.st_size, st.st_mtime_ns]:
                return "output changed since: " + os.path.basename(o)
        return None

    def art_stale(self, s: dict) -> bool:
        return bool(self.art) and (s.get("art_stamp") != self.art_stamp or not os.path.exists(self.atlas()))

    def save(self, seconds: float, summary: list[str]):
        os.makedirs(STATE, exist_ok=True)
        rec = {
            "name": self.name, "slug": self.slug, "stamp": self.stamp, "art_stamp": self.art_stamp,
            "flags": self.flags, "blender": blender_version(), "seconds": round(seconds, 1),
            "finished": time.strftime("%Y-%m-%dT%H:%M:%S"), "summary": summary,
            "hashes": {os.path.relpath(f, ROOT): digest([f]) for f in self.files + self.art_files},
            "outputs": {os.path.relpath(o, ROOT): [os.stat(o).st_size, os.stat(o).st_mtime_ns]
                        for o in self.outputs() if os.path.exists(o)},
        }
        tmp = self.state_path + ".tmp"
        with open(tmp, "w") as fh:
            json.dump(rec, fh, indent=1)
        os.replace(tmp, self.state_path)               # never a half-written state after an interruption


def summarise(text: str) -> list[str]:
    lines = [l.rstrip() for l in text.splitlines()]
    keep = [l for l in lines if any(k in l for k in KEEP) and not l.startswith(("Info", "Read ", "Blender "))]
    return [l.replace(ROOT + "/", "") for l in keep][-14:]


def run(job: Job, verbose: bool, verify: str | None) -> tuple[bool, str]:
    os.makedirs(LOGS, exist_ok=True)
    began = time.time()
    s = job.state()
    with open(job.log, "w") as log:
        if job.art_stale(s):
            r = subprocess.run(["uv", "run", "-q", os.path.basename(job.art)], cwd=BUILDS, stdout=log,
                               stderr=subprocess.STDOUT, text=True)
            if r.returncode:
                log.flush()
                return False, f"{job.name}: art script failed (log {os.path.relpath(job.log, ROOT)})\n" + \
                    "\n".join("    " + l for l in open(job.log).read().splitlines()[-12:])
        cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
               "--python", os.path.join(BUILDS, "props_run.py"), "--", job.name] + job.flags
        r = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, text=True, cwd=ROOT)
    text = open(job.log, errors="replace").read()
    summary = summarise(text)
    took = time.time() - began
    missing = [o for o in job.outputs() if not os.path.exists(o)]
    ok = r.returncode == 0 and not missing and "Traceback" not in text
    notes = []
    if ok and verify:
        for o in job.outputs():
            if o.endswith((".glb", ".props.json")):
                ref = os.path.join(verify, os.path.relpath(o, ROOT))
                same = os.path.exists(ref) and open(o, "rb").read() == open(ref, "rb").read()
                notes.append(f"  verify {os.path.basename(o)}: {'identical' if same else 'DIFFERS from ' + ref}")
                ok = ok and same
    if ok:
        job.save(took, summary)
    head = f"{job.name}: {'ok' if ok else 'FAILED'} in {took:.0f}s ({os.path.relpath(job.log, ROOT)})"
    body = summary if (verbose or not ok) else [l for l in summary if not l.startswith("  -") or "thin" not in l]
    if not ok:
        body = body or [l for l in text.splitlines() if l.strip()][-15:]
        if missing:
            body.append("  missing: " + ", ".join(os.path.basename(m) for m in missing))
    return ok, "\n".join([head] + ["    " + l.strip() for l in body] + notes)


def expand(patterns: list[str]) -> list[str]:
    names = sorted(f[:-3] for f in os.listdir(BUILDS) if f.endswith(".py") and not f.endswith("_art.py"))
    out = []
    for p in patterns:
        hit = [n for n in names if fnmatch.fnmatch(n, p)]
        if not hit:
            raise SystemExit(f"no build module matches {p!r}")
        out += [n for n in hit if n not in out]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="jamnova build", description=__doc__.split("\n")[0])
    ap.add_argument("modules", nargs="+")
    for f in STAGES + PASS:
        ap.add_argument(f, action="store_true")
    ap.add_argument("--jobs", type=int, default=int(os.environ.get("JAMNOVA_JOBS", 4)))
    ap.add_argument("--force", action="store_true", help="run even if up to date")
    ap.add_argument("--status", action="store_true", help="say what would run and why; run nothing")
    ap.add_argument("--verify", metavar="DIR", help="compare finished GLBs and manifests with another checkout")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args(argv)
    flags = [f for f in STAGES + PASS if getattr(a, f.lstrip("-"))]
    jobs = [Job(n, flags) for n in expand(a.modules)]
    todo, fresh = [], []
    for j in jobs:
        why = "forced" if a.force else j.why()
        (todo if why else fresh).append((j, why))
    for j, _ in fresh:
        say(f"{j.name}: up to date ({j.state().get('finished', '?')})")
    if a.status:
        for j, why in todo:
            say(f"{j.name}: would run: {why}")
        return 0
    if not todo:
        return 0
    say(f"building {len(todo)} of {len(jobs)} ({', '.join(flags) or 'full'}), {min(a.jobs, len(todo))} at once")
    failed = 0
    began = time.time()
    with cf.ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        futs = {ex.submit(run, j, a.verbose, a.verify): j for j, _ in todo}
        for f in cf.as_completed(futs):
            ok, text = f.result()
            failed += not ok
            say(text)
    say(f"done: {len(todo) - failed} built, {len(fresh)} up to date, {failed} failed, {time.time() - began:.0f}s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
