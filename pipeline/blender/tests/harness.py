"""Shared by the toolkit tests. Each test file runs inside background Blender:

    Blender -b --factory-startup --python-exit-code 1 --python pipeline/blender/tests/test_<name>.py [-- --out DIR]

`python3 pipeline/blender/tests/run.py` runs them all. A test asserts geometric facts (closed,
facing outwards, a volume, a count, a position), not appearances. With `--out DIR` a test also
saves its test pieces as a .blend there, to be looked at in the viewport; nothing is written
otherwise. Test pieces are made here from nothing or from CC0 geometry, never from a paid pack.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLKIT = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(TOOLKIT))
if TOOLKIT not in sys.path:
    sys.path.insert(0, TOOLKIT)


def out_dir():
    """The folder given with `-- --out DIR`, made if missing; None when the test should write nothing."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--out" not in argv:
        return None
    path = os.path.abspath(argv[argv.index("--out") + 1])
    os.makedirs(path, exist_ok=True)
    return path


class Run:
    """Counts checks and fails the Blender process if any did not hold."""

    def __init__(self, name):
        self.name, self.passed, self.failed = name, 0, []
        print(f"[{name}] start", flush=True)

    def section(self, title):
        print(f"[{self.name}] -- {title}", flush=True)

    def check(self, label, ok, detail=""):
        if ok:
            self.passed += 1
        else:
            self.failed.append(label)
            print(f"[{self.name}] FAIL {label} {detail}", flush=True)
        return ok

    def near(self, label, got, want, tol=1e-4):
        return self.check(label, got is not None and abs(got - want) <= tol, f"(got {got}, want {want} within {tol})")

    def between(self, label, got, lo, hi):
        return self.check(label, got is not None and lo <= got <= hi, f"(got {got}, want {lo} to {hi})")

    def equal(self, label, got, want):
        return self.check(label, got == want, f"(got {got!r}, want {want!r})")

    def sound(self, label, surface):
        """The usual closing check on a surface: closed, outward, nothing stray."""
        state = surface.check()
        return self.check(f"{label}: sound", state["sound"], f"({state})")

    def done(self):
        total = self.passed + len(self.failed)
        if self.failed:
            print(f"[{self.name}] FAILED {len(self.failed)} of {total}: {', '.join(self.failed)}", flush=True)
            raise AssertionError(f"{self.name}: {len(self.failed)} checks failed")
        print(f"[{self.name}] ok: {total} checks", flush=True)
