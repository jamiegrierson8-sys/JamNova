#!/usr/bin/env python3
"""The short context a builder needs, made from the code and the standards: `bin/jamnova context`.

    bin/jamnova context chairs                 for a family (as STANDARDS.md names them)
    bin/jamnova context chair_t04              for a module: its family, plus its own outline
    bin/jamnova context chairs --out FILE      write it instead of printing

A builder used to learn the toolkit by reading whole modules: in the creator-house run 80% of
the text the builders' tools returned was source files printed in full (2.1 million characters,
about 520,000 tokens, over 36 builders; measured from the session records). This prints, in
about 6,000 tokens:

1. the asset contract (`props_v1`'s opening comment: what a module declares);
2. the capability index (`art/TOOLKIT.md`, "Capability index"): every modelling, painting and
   checking technique, what it achieves, when to reach for it and when something else is
   better, so the whole arsenal is in view at the moment of building (C99);
3. an API card: every public function and class of the modules a builder calls (`props_v1`,
   the desk helpers it re-exports, `soft_v1`, `jamnova_soft`, `jamnova_lean`, `jamnova_material`,
   `Surface`, the Painter, `props_artlib`, the inspection; `cut_v1` for food), each as its
   signature and the first line of its docstring, read from the source with `ast` so it is
   never out of date;
4. the standards that apply to the family, and the general ones (STANDARDS.md);
5. the worked examples to open if needed, with their outline (functions and constants), so a
   builder reads one example in full, not five.

It is a map, not a replacement for judgement: when a signature is not enough, read that one
function (`sed -n` by the line number given). Standard library only.
"""

from __future__ import annotations

import argparse
import ast
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = os.path.join(ROOT, "pipeline", "blender")
BUILDS = os.path.join(LIB, "builds")
STANDARDS = os.path.join(ROOT, "art", "production", "creator-house", "STANDARDS.md")
TOOLKIT_MD = os.path.join(ROOT, "art", "TOOLKIT.md")

# What a builder calls, in the order it meets it. (module, label, only these names or None for all public)
API = [
    ("builds/props_v1.py", "H (props_v1): the asset", None),
    ("REEXPORTS", "helpers re-exported by props_v1 (call as H.box, H.lathe, ...; frames UP FA FF FX FK)", None),
    ("builds/soft_v1.py", "soft (soft_v1): one-piece moulded upholstery, piping laid on a surface, painted hide and cloth, glow mask", None),
    ("jamnova_soft.py", "F (jamnova_soft): tailored soft forms from low cages: pillows, welts, channels, shells, C93 (`import jamnova_soft as F`)", None),
    ("jamnova_lean.py", "L (jamnova_lean): economical topology, C97 (TOOLKIT, 'Economical topology')",
     ["sweep", "loft", "dissolve_loops", "merge_flats", "lean", "soft_chamfer", "soft_piece", "seen"]),
    ("jamnova_surface.py", "Surface (jamnova_surface): designed shells; methods by name (`from jamnova_surface import Surface`)", ["Surface"]),
    ("builds/cut_v1.py", "cut (cut_v1): cuttables", None),
    ("jamnova_paint.py", "jp / p (jamnova_paint): painting; p is a Painter", None),
    ("jamnova_material.py", "M (jamnova_material): density-aware painters and hue-shifting light, C93 (`import jamnova_material as M`)",
     ["density", "legible", "drawable", "ramp", "carved", "cathedral", "fabric", "crease", "convexity", "sheen", "toward"]),
    ("builds/props_artlib.py", "A (props_artlib): art scripts (Pillow); it also carries every drawing helper of desk_v3_artlib, pc_v3_artlib and camera_v10_artlib (TOOLKIT, 'Pictures and shared parts')", None),
    ("jamnova_inspect.py", "ji (jamnova_inspect): what a game shows that Blender does not; reads, never changes",
     ["inspect", "text", "picture", "owners"]),
]
COMPACT = {"jamnova_surface.py"}           # classes whose methods are listed by name only: the docstrings are in the module
ONLY_FOR = {"builds/cut_v1.py": {"food"}}  # cards a family needs and the others do not
# Worked examples by family: (module, why), first is the one to read in full.
EXAMPLES = {
    "chairs": [("chair_t10", "the Inferno Throne, half of the C90 benchmark: one idea carried by construction, material, light and colour; NEON"),
               ("chair_t01", "the plainest complete chair: furniture, a cushion, WITH"),
               ("c93_hero_b", "tailored upholstery on jamnova_soft and jamnova_material (C93, C94)"),
               ("chair_t05", "moulded upholstery in earnest (soft_v1), glow strips")],
    "desks": [("desk_t02_v4", "a desk on props_v1 (the C87 tier 2 candidate)"),
              ("desk_v3_t10", "the lava desk, the C90 benchmark; built on desk_tiers_v3, so read it for design, not for the API"),
              ("desk_v3_t08", "the luxury desk (C93: exceptional): walnut, burr and tooled leather")],
    "c93-heroes": [("c93_hero_a", "the honey chest: drawn, exaggerated grain (M.carved, M.cathedral)"),
                   ("c93_hero_b", "the tub chair: tailored upholstery, velvet, sheen, hue-shifted light"),
                   ("c93_hero_c", "the pearl scallop throne: a parametric shell (F.shell) and extreme colour")],
    "stands": [("stand_t02", "a tripod: legs, collars"), ("stand_t08", "a rich pedestal")],
    "ovens": [("oven_t01", "an appliance with a hinged door"), ("oven_t06", "a rich range")],
    "fridges": [("fridge_t01", "doors, shelves, MOVING"), ("fridge_t06", "glass door")],
    "counters": [("counter_t01", "a SET: modules with place="), ("counter_t05", "a richer set")],
    "islands": [("island_t01", "an island"), ("island_t07", "a richer island")],
    "food": [("food_apple", "a cuttable: CUT, pieces"), ("food_banana", "cuts across the length")],
    "kitchenware": [("kitchenware_tools", "small props as a set"), ("kitchenware_table", "tableware")],
    "rooms": [("room_rec_floor", "a furnishing set"), ("room_vlog_wall", "a wall set")],
}
ALIASES = {"heroes": "c93-heroes"}
FAMILY_HEADING = {"chairs": "Chairs", "stands": "Camera stands", "ovens": "Kitchen", "fridges": "Kitchen",
                  "counters": "Kitchen", "islands": "Kitchen", "food": "Food", "kitchenware": "Kitchenware",
                  "rooms": "Kitchenware", "house": "House"}
GENERAL = ("Measured", "Axes", "Names")


def find_def(name: str, path: str, depth: int = 0):
    """Where `name` is defined, following `from X import name` through local modules."""
    if depth > 8 or not os.path.exists(path):
        return None
    tree = ast.parse(open(path, encoding="utf-8").read(), path)
    aliases = {}
    for n in tree.body:
        if isinstance(n, ast.Import):
            for a in n.names:
                aliases[a.asname or a.name] = a.name
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name:
            return path, n
        if isinstance(n, ast.Assign):
            for t in n.targets:
                pairs = [(t, n.value)] if isinstance(t, ast.Name) else (
                    list(zip(t.elts, n.value.elts)) if isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) else [])
                for a, v in pairs:
                    if isinstance(a, ast.Name) and a.id == name:
                        if isinstance(v, ast.Attribute) and isinstance(v.value, ast.Name) and v.value.id in aliases:
                            for d in (BUILDS, LIB):          # box = v1.box: follow it into that module
                                q = os.path.join(d, aliases[v.value.id] + ".py")
                                if os.path.exists(q):
                                    return find_def(v.attr, q, depth + 1) or (path, n)
                        return path, n
    for n in tree.body:
        if isinstance(n, ast.Import):
            for a in n.names:
                if (a.asname or a.name) == name:
                    return path, ast.Constant(value=f"module {a.name}", lineno=n.lineno)
        if isinstance(n, ast.ImportFrom) and n.module and any(a.name == name or a.asname == name for a in n.names):
            for d in (BUILDS, LIB):
                q = os.path.join(d, n.module.split(".")[0] + ".py")
                if os.path.exists(q):
                    return find_def(name, q, depth + 1)
    return None


def reexports(label: str) -> list[str]:
    src = os.path.join(BUILDS, "props_v1.py")
    names = []
    for n in ast.parse(open(src).read()).body:
        if isinstance(n, ast.ImportFrom) and n.module == "desk_tiers_v3":
            names = [a.name for a in n.names]
    out = [f"### {label}"]
    modules = []
    for name in names:
        hit = find_def(name, os.path.join(BUILDS, "desk_tiers_v3.py"))
        if not hit:
            continue
        path, node = hit
        where = f"{os.path.basename(path)} L{node.lineno}"
        if isinstance(node, ast.FunctionDef):
            d = (ast.get_docstring(node) or "").strip().split("\n")[0][:150]
            out.append(f"- `{name}({ast.unparse(node.args)})` {where}" + (f": {d}" if d else ""))
        elif isinstance(node, ast.ClassDef):
            d = (ast.get_docstring(node) or "").strip().split("\n")[0][:150]
            out.append(f"- class `{name}` {where}" + (f": {d}" if d else ""))
        elif isinstance(node, ast.Constant):
            modules.append(f"{name} = {node.value}")
        else:
            modules.append(f"{name} ({where})")
    if modules:
        out.append("- constants and modules: " + ", ".join(modules))
    return out


def card(rel: str, label: str, only=None) -> list[str]:
    if rel == "REEXPORTS":
        return reexports(label)
    path = os.path.join(LIB, rel)
    if not os.path.exists(path):
        return []
    tree = ast.parse(open(path, encoding="utf-8").read(), path)
    out = [f"### {label}  ({os.path.relpath(path, ROOT)})"]

    def sig(fn) -> str:
        a = ast.unparse(fn.args)
        return f"{fn.name}({a})"

    def first(node) -> str:
        d = ast.get_docstring(node) or ""
        return d.strip().split("\n")[0][:150] if d else ""

    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and not n.name.startswith("_") and (only is None or n.name in only):
            out.append(f"- `{sig(n)}` L{n.lineno}" + (f": {first(n)}" if first(n) else ""))
        elif isinstance(n, ast.ClassDef) and not n.name.startswith("_") and (only is None or n.name in only):
            out.append(f"- class `{n.name}` L{n.lineno}" + (f": {first(n)}" if first(n) else ""))
            if rel in COMPACT:
                names = [m.name for m in n.body if isinstance(m, ast.FunctionDef) and not m.name.startswith("_")]
                out.append("    - methods: " + ", ".join(f"`.{x}`" for x in names))
                continue
            for m in n.body:
                if isinstance(m, ast.FunctionDef) and (not m.name.startswith("_") or m.name == "__init__"):
                    out.append(f"    - `.{sig(m)}`" + (f": {first(m)}" if first(m) else ""))
            out += inherited(n, {m.name for m in n.body if isinstance(m, ast.FunctionDef)})
    return out


def capabilities() -> list[str]:
    """The capability index, read from TOOLKIT.md so that there is one copy of it."""
    if not os.path.exists(TOOLKIT_MD):
        return []
    text = open(TOOLKIT_MD, encoding="utf-8").read()
    m = re.search(r"(?ms)^## Capability index\n(.*?)^They join up", text)
    return ["## Capability index (from art/TOOLKIT.md; the section named in a row says more)", "", m.group(1).strip()] if m else []


def contract() -> list[str]:
    d = ast.get_docstring(ast.parse(open(os.path.join(BUILDS, "props_v1.py")).read())) or ""
    return ["## The asset contract (props_v1)", "", "```", d.strip(), "```"]


def standards(family: str) -> list[str]:
    if not os.path.exists(STANDARDS):
        return []
    text = open(STANDARDS, encoding="utf-8").read()
    parts = re.split(r"(?m)^## ", text)
    want = [FAMILY_HEADING.get(family, family)] + list(GENERAL)
    out = ["## Standards (from art/production/creator-house/STANDARDS.md)"]
    for p in parts[1:]:
        if any(p.startswith(w) for w in want):
            out += ["", "### " + p.strip()]
    return out


def module_file(alias: str):
    """The file of a module props_v1 makes available under `alias` (as `H.v1`, `kit`, ...)."""
    hit = find_def(alias, os.path.join(BUILDS, "props_v1.py"))
    if hit and isinstance(hit[1], ast.Constant) and str(hit[1].value).startswith("module "):
        for d in (BUILDS, LIB):
            q = os.path.join(d, str(hit[1].value)[7:].split(".")[0] + ".py")
            if os.path.exists(q):
                return q
    return None


def inherited(cls: ast.ClassDef, own: set) -> list[str]:
    """Public methods a props_v1 class gets from its bases (Asset from v1.Thing), not overridden."""
    out = []
    for b in cls.bases:
        if isinstance(b, ast.Attribute) and isinstance(b.value, ast.Name):
            q = module_file(b.value.id)
            hit = find_def(b.attr, q) if q else None
            if hit and isinstance(hit[1], ast.ClassDef):
                for m in hit[1].body:
                    if isinstance(m, ast.FunctionDef) and not m.name.startswith("_") and m.name not in own:
                        d = (ast.get_docstring(m) or "").strip().split("\n")[0][:150]
                        out.append(f"    - `.{m.name}({ast.unparse(m.args)})` from {b.attr}, "
                                   f"{os.path.basename(hit[0])} L{m.lineno}" + (f": {d}" if d else ""))
    return out


CARDED = {"H", "soft", "cut", "jp", "A", "F", "L", "M", "ji", "np", "math", "bpy", "sys", "os", "self"}


def used_by_examples(family: str) -> list[str]:
    """Helpers the family's worked examples call through other module names (`v1.rod`, `kit.loft`):
    the card above does not list those modules whole, so list what the examples actually use."""
    seen = {}
    for name, _ in EXAMPLES.get(family, []):
        path = os.path.join(BUILDS, name + ".py")
        if not os.path.exists(path):
            continue
        for n in ast.walk(ast.parse(open(path, encoding="utf-8").read())):
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name)
                    and n.func.value.id not in CARDED):
                seen.setdefault((n.func.value.id, n.func.attr), None)
    out = []
    for alias, attr in sorted(seen):
        q = module_file(alias)
        hit = find_def(attr, q) if q else None
        if hit and isinstance(hit[1], ast.FunctionDef):
            d = (ast.get_docstring(hit[1]) or "").strip().split("\n")[0][:150]
            out.append(f"- `{alias}.{attr}({ast.unparse(hit[1].args)})` {os.path.relpath(hit[0], ROOT)} L{hit[1].lineno}"
                       + (f": {d}" if d else ""))
    return (["### other helpers the worked examples call (import them as the example does)"] + out) if out else []


def outline(name: str) -> list[str]:
    path = os.path.join(BUILDS, name + ".py")
    if not os.path.exists(path):
        return []
    src = open(path, encoding="utf-8").read()
    tree = ast.parse(src)
    consts = [t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name) and t.id.isupper()]
    fns = [f"{n.name} L{n.lineno}" for n in tree.body if isinstance(n, ast.FunctionDef)]
    return [f"- `{os.path.relpath(path, ROOT)}` ({src.count(chr(10))} lines): constants {', '.join(consts)}; functions {', '.join(fns)}"]


def family_of(name: str) -> str:
    path = os.path.join(BUILDS, name + ".py")
    for n in ast.parse(open(path).read()).body:
        if isinstance(n, ast.Assign):
            for t, v in ((n.targets[0], n.value),):
                if isinstance(t, ast.Name) and t.id == "FAMILY" and isinstance(v, ast.Constant):
                    return v.value
                if isinstance(t, ast.Tuple) and isinstance(v, ast.Tuple):
                    for a, b in zip(t.elts, v.elts):
                        if isinstance(a, ast.Name) and a.id == "FAMILY" and isinstance(b, ast.Constant):
                            return b.value
    return ""


def pack(target: str) -> str:
    module = target if os.path.exists(os.path.join(BUILDS, target + ".py")) else None
    family = family_of(module) if module else ALIASES.get(target, target)
    lines = [f"# Builder context: {target}", "",
             "Made by `bin/jamnova context` from the code and the standards; regenerate rather than edit.",
             "Line numbers (L…) are where to read a function with `sed -n` when its signature is not enough.", ""]
    lines += contract() + [""]
    lines += capabilities() + [""]
    lines += ["## API card", ""]
    for rel, label, only in API:
        if rel in ONLY_FOR and family not in ONLY_FOR[rel]:
            continue
        lines += card(rel, label, only) + [""]
    lines += used_by_examples(family) + [""]
    lines += standards(family) + [""]
    ex = EXAMPLES.get(family, [])
    if ex or module:
        lines += ["## Worked examples (read the first in full; the others only where they help)", ""]
        for name, why in ex:
            lines += [o + f" — {why}" for o in outline(name)]
        if module and module not in [e[0] for e in ex]:
            lines += ["", "## Your module as it stands"] + outline(module)
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="jamnova context", description=__doc__.split("\n")[0])
    ap.add_argument("target", help="a family (chairs, desks, heroes, stands, ovens, fridges, counters, islands, food, kitchenware, rooms, house) or a module")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    text = pack(a.target)
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        open(a.out, "w").write(text)
        print(f"{a.out}: {len(text):,} characters (about {len(text) // 4:,} tokens)")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
