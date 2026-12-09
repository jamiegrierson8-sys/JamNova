#!/usr/bin/env python3
"""Run the toolkit tests in background Blender.

    python3 pipeline/blender/tests/run.py                 every test_*.py here
    python3 pipeline/blender/tests/run.py surface bake    only these
    python3 pipeline/blender/tests/run.py cameras         a slow_*.py check: run only when named
    python3 pipeline/blender/tests/run.py --out DIR       also save each test's pieces as .blend files in DIR
    python3 pipeline/blender/tests/run.py tools           the production tools' tests (plain Python; part of every full run)

Exit status is 0 only if every test passed. Set BLENDER to use another Blender.
"""
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = (os.environ.get("BLENDER") or shutil.which("blender")
           or "/Applications/Blender.app/Contents/MacOS/Blender")


def main(argv):
    out = None
    if "--out" in argv:
        i = argv.index("--out")
        out = os.path.abspath(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    names = argv or sorted(f[5:-3] for f in os.listdir(HERE) if f.startswith("test_") and f.endswith(".py")) + ["tools"]
    failed = []
    for name in names:
        if name == "tools":                                 # pipeline/tools: no Blender needed
            began = time.time()
            tools = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools", "tests")
            run = subprocess.run([sys.executable, "-W", "ignore", "-m", "unittest", "discover", "-s", tools],
                                 capture_output=True, text=True)
            last = (run.stderr.strip().splitlines() or ["?"])[-1]
            print(f"[tools] {'ok' if run.returncode == 0 else 'FAIL'}: {last}")
            if run.returncode != 0:
                failed.append(name)
                print(run.stderr[-3000:])
            print(f"[tools] {'passed' if run.returncode == 0 else 'FAILED'} in {time.time() - began:.1f} s")
            continue
        path = os.path.join(HERE, f"test_{name}.py")
        if not os.path.exists(path):
            path = os.path.join(HERE, f"slow_{name}.py")       # long checks are never part of the ordinary run
        if not os.path.exists(path):
            print(f"no such test: {name}")
            failed.append(name)
            continue
        cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "--python", path]
        if out:
            cmd += ["--", "--out", out]
        began = time.time()
        env = dict(os.environ)
        env.setdefault("JAMNOVA_UV_CACHE", "off")      # tests unwrap and pack for real (test_uvcache sets its own cache)
        run = subprocess.run(cmd, capture_output=True, text=True, env=env)
        lines = [l for l in run.stdout.splitlines() if l.startswith(f"[{name}]") or "Error" in l or "Traceback" in l]
        shown = [l for l in lines if "FAIL" in l or " ok: " in l or "Error" in l or "Traceback" in l]
        print("\n".join(shown) if shown else f"[{name}] no result line")
        if run.returncode != 0:
            failed.append(name)
            print(run.stdout[-3000:])
            print(run.stderr[-2000:])
        print(f"[{name}] {'passed' if run.returncode == 0 else 'FAILED'} in {time.time() - began:.1f} s")
    print(f"\n{len(names) - len(failed)} of {len(names)} test files passed" + (f"; failed: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
