"""Tests of the production tools that run outside Blender: python3 -m unittest discover pipeline/tools/tests

- session_cost: a request streamed as several records is counted once; sub-agents are found and
  priced apart; tool output and re-reads are measured; the time window filters.
- jn_build: imports are followed through local modules (including H.module("name")), literal
  constants are read, a stamp changes when any file in the closure changes and only then, a
  missing or changed output makes a module stale, and the state is written atomically.
- context_pack: every helper props_v1 re-exports resolves to a definition, and the pack holds
  the contract, the card and the family's standards (guards against the card drifting from the code).
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import context_pack  # noqa: E402
import jn_build  # noqa: E402
import session_cost  # noqa: E402


def rec(**k):
    return json.dumps(k) + "\n"


class SessionCost(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.main = os.path.join(self.d, "s.jsonl")
        u = {"input_tokens": 10, "cache_read_input_tokens": 100_000, "output_tokens": 1000,
             "cache_creation": {"ephemeral_5m_input_tokens": 0, "ephemeral_1h_input_tokens": 2000}}
        with open(self.main, "w") as f:
            f.write(rec(type="user", timestamp="2026-01-01T00:00:00Z", message={"content": "build the chair"}))
            for _ in range(3):        # one request streamed as three records
                f.write(rec(type="assistant", timestamp="2026-01-01T00:00:01Z", requestId="r1",
                            message={"model": "claude-opus-5-5", "usage": u, "content": [
                                {"type": "tool_use", "id": "t1", "name": "Read", "input": {"file_path": "/a.py"}}]}))
            f.write(rec(type="user", timestamp="2026-01-01T00:00:02Z", message={"content": [
                {"type": "tool_result", "tool_use_id": "t1", "content": "x" * 400}]}))
            f.write(rec(type="assistant", timestamp="2026-01-01T00:00:03Z", requestId="r2",
                        message={"model": "claude-opus-5-5", "usage": u, "content": [
                            {"type": "tool_use", "id": "t2", "name": "Read", "input": {"file_path": "/a.py"}}]}))
            f.write(rec(type="assistant", timestamp="2026-02-01T00:00:00Z", requestId="late",
                        message={"model": "claude-opus-5-5", "usage": u, "content": []}))
        sub = os.path.join(self.d, "s", "subagents")
        os.makedirs(sub)
        with open(os.path.join(sub, "agent-x.jsonl"), "w") as f:
            f.write(rec(type="user", timestamp="2026-01-01T00:00:04Z", message={"content": "brief " * 10}))
            f.write(rec(type="assistant", timestamp="2026-01-01T00:00:05Z", requestId="s1",
                        message={"model": "claude-fable-5-2", "usage": u, "content": []}))

    def test_counts_and_prices(self):
        r = session_cost.analyse([self.main], until="2026-01-31")
        self.assertEqual(r["requests"], 3)                       # r1 once, r2, s1; "late" outside the window
        opus = r["models"]["claude-opus-5-5"]["tokens"]
        self.assertEqual(opus["requests"], 2)
        self.assertEqual(opus["read"], 200_000)
        one = (10 * 4 + 2000 * 4 * 2 + 100_000 * 0.20 + 1000 * 20) / 1e6
        self.assertAlmostEqual(r["cost_main"], round(2 * one, 2), places=2)
        fable = (10 * 8 + 2000 * 8 * 2 + 100_000 * 0.20 + 1000 * 40) / 1e6
        self.assertAlmostEqual(r["cost_subagents"], round(fable, 2), places=2)
        self.assertEqual(r["subagents"]["count"], 1)
        self.assertEqual(r["tool_results"]["Read"]["chars"], 400)
        self.assertEqual(r["reads_repeated"]["rereads"], 1)
        self.assertEqual(r["context"]["main"]["median"], 102_010)


class Build(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.builds = os.path.join(self.d, "pipeline", "blender", "builds")
        os.makedirs(self.builds)
        self.saved = {k: getattr(jn_build, k) for k in ("ROOT", "LIB", "BUILDS", "GEN", "STATE", "LOGS", "RUN")}
        jn_build.ROOT = self.d
        jn_build.LIB = os.path.dirname(self.builds)
        jn_build.BUILDS = self.builds
        jn_build.GEN = os.path.join(self.d, "assets", "generated")
        jn_build.STATE = os.path.join(jn_build.GEN, "build-state")
        jn_build.LOGS = os.path.join(jn_build.GEN, "build-logs")
        jn_build.RUN = os.path.join(jn_build.GEN, "props-run")
        jn_build._bv = "Blender test"
        self.w("shared.py", "import os\nX = 1\n")
        self.w("helper.py", "import shared\n")
        self.w("chair_t01.py", 'import props\nFAMILY, SLUG, PREFIX, HEIGHT = "chairs", "chair-tier-01-v1", "C01", 5.0\n')
        self.w("props.py", "import helper\ndef module(n): pass\nmodule('chair_t09')\n")
        self.w("chair_t09.py", "X = 2\n")
        self.w("chair_t01_art.py", "import artlib\n")
        self.w("artlib.py", "Y = 1\n")

    def tearDown(self):
        for k, v in self.saved.items():
            setattr(jn_build, k, v)

    def w(self, name, text):
        with open(os.path.join(self.builds, name), "w") as f:
            f.write(text)

    def test_closure_and_constants(self):
        j = jn_build.Job("chair_t01", ["--inspect"])
        names = sorted(os.path.basename(f) for f in j.files)
        self.assertEqual(names, ["chair_t01.py", "chair_t09.py", "helper.py", "props.py", "shared.py"])
        self.assertEqual(j.slug, "chair-tier-01-v1")
        self.assertEqual(j.family, "chairs")
        self.assertEqual(sorted(os.path.basename(f) for f in j.art_files), ["artlib.py", "chair_t01_art.py"])

    def test_staleness(self):
        j = jn_build.Job("chair_t01", ["--inspect"])
        self.assertEqual(j.why(), "never built here")
        for o in j.outputs():
            os.makedirs(os.path.dirname(o), exist_ok=True)
            open(o, "w").write("out")
        j.save(1.0, ["ok"])
        self.assertIsNone(jn_build.Job("chair_t01", ["--inspect"]).why())
        self.assertIsNotNone(jn_build.Job("chair_t01", ["--fast"]).why())        # other flags: other stamp
        self.w("shared.py", "import os\nX = 2\n")                                  # a file deep in the closure
        self.assertIn("shared.py", jn_build.Job("chair_t01", ["--inspect"]).why())
        self.w("shared.py", "import os\nX = 1\n")
        self.assertIsNone(jn_build.Job("chair_t01", ["--inspect"]).why())        # back as it was: up to date
        self.w("artlib.py", "Y = 2\n")                                            # the art script's import
        self.assertIsNotNone(jn_build.Job("chair_t01", ["--inspect"]).why())
        self.w("artlib.py", "Y = 1\n")
        glb = [o for o in j.outputs() if o.endswith(".glb")][0]
        os.remove(glb)
        self.assertIn("missing", jn_build.Job("chair_t01", ["--inspect"]).why())
        self.assertFalse(any(f.endswith(".tmp") for f in os.listdir(jn_build.STATE)))

    def test_expand(self):
        self.assertEqual(jn_build.expand(["chair_t0*"]), ["chair_t01", "chair_t09"])
        with self.assertRaises(SystemExit):
            jn_build.expand(["nothing_*"])


class Context(unittest.TestCase):
    def test_reexports_resolve(self):
        import ast
        src = os.path.join(context_pack.BUILDS, "props_v1.py")
        if not os.path.exists(src):
            self.skipTest("props_v1 not in this checkout")
        names = [a.name for n in ast.parse(open(src).read()).body
                 if isinstance(n, ast.ImportFrom) and n.module == "desk_tiers_v3" for a in n.names]
        missing = [n for n in names if not context_pack.find_def(n, os.path.join(context_pack.BUILDS, "desk_tiers_v3.py"))]
        self.assertEqual(missing, [])

    def test_pack(self):
        if not os.path.exists(os.path.join(context_pack.BUILDS, "props_v1.py")):
            self.skipTest("props_v1 not in this checkout")
        text = context_pack.pack("chairs")
        for want in ("## The asset contract", "`box(", "class `Painter`", "### Chairs", "chair_t01",
                     ".add(", "from Thing", "`kit.loft(", "`v1.rod(",      # inherited methods, helpers the examples call
                     "## Capability index", "`pillow(", "`ramp(", "`carved(", "`moulded(", "`soft_chamfer(",
                     "`inspect(", "`.recess`", "chair_t10"):           # the whole arsenal is in view (C99)
            self.assertIn(want, text)
        self.assertNotIn("cut (cut_v1)", text)                  # food only
        self.assertIn("cut (cut_v1)", context_pack.pack("food"))
        self.assertIn("c93_hero_a", context_pack.pack("heroes"))
        self.assertLess(len(text), 45_000)                       # a map, not the modules again (about 10,000 tokens)


if __name__ == "__main__":
    unittest.main()
