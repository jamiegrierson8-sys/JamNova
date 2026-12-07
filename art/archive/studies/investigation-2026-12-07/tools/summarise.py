"""Summarise survey.py outputs: one line of medians per group (research tool, 2026-12-07 investigation).

python3 summarise.py data_dir [--csv out.csv]
"""
import json
import os
import re
import statistics as st
import sys

D = sys.argv[1]


def load(name):
    return json.load(open(os.path.join(D, name)))["models"]


def q(vals, p):
    vals = sorted(v for v in vals if v is not None)
    if not vals:
        return float("nan")
    k = (len(vals) - 1) * p
    lo, hi = int(k), min(int(k) + 1, len(vals) - 1)
    return vals[lo] + (vals[hi] - vals[lo]) * (k - lo)


def get(m, path):
    cur = m
    for k in path.split("."):
        if cur is None:
            return None
        cur = cur.get(k) if isinstance(cur, dict) else None
    return cur


COLS = [
    ("tris", "tris"), ("objs", "objects"), ("isl", "islands.count"), ("closed", None), ("cut", None),
    ("dens", "density"), ("curved", "area.curved"), ("axis", "area.flat_axis"), ("obliq", "area.flat_oblique"),
    ("e5-25", "edges.curve_5_25"), ("e25-50", "edges.soft_25_50"), ("e50-75", "edges.firm_50_75"), ("e75+", "edges.hard_75_plus"),
    ("f.smooth", "edges.feature_smooth_shaded"), ("f.concave", "edges.feature_concave"),
    ("uv.pt", "uv.point"), ("uv.line", "uv.line"), ("uv.area", "uv.area"), ("uv.isl", "uv.islands"), ("uv.ovl", "uv.overlap"),
    ("n90", "colour.colours_for_90pct"), ("hues", "colour.hue_families"), ("sat", "colour.mean_sat"), ("val", "colour.mean_val"),
    ("neutral", "colour.neutral_area"), ("emis", "colour.emissive_area"),
]


def derived(m, name):
    isl = m.get("islands", {})
    if name == "closed":
        return isl.get("closed", 0) / max(1, isl.get("count", 1))
    if name == "cut":
        if "cutting_into_another" not in isl:
            return None
        return isl["cutting_into_another"] / max(1, isl["count"])


def row(models):
    out = []
    for label, path in COLS:
        vals = [derived(m, label) if path is None else get(m, path) for m in models]
        vals = [v for v in vals if v is not None]
        out.append((q(vals, 0.25), q(vals, 0.5), q(vals, 0.75)) if vals else (float("nan"),) * 3)
    return out


def fmt(v):
    if v != v:
        return "-"
    if abs(v) >= 100:
        return f"{v:.0f}"
    if abs(v) >= 10:
        return f"{v:.1f}"
    return f"{v:.2f}"


groups = []


def add(label, models):
    models = list(models)
    if models:
        groups.append((label, models))


kk = load("kaykit-restaurant-bits.json")
add("KayKit restaurant (all)", kk.values())
add("  KayKit appliances/furniture", [m for k, m in kk.items() if re.match(r"(oven|fridge|stove|extractor|kitchen|dishrack|chair|table|shelf|door|crate\.|menu)", k)])
add("  KayKit food", [m for k, m in kk.items() if k.startswith("food")])
qp = load("quaternius-fantasy-props.json")
add("Quaternius fantasy props", qp.values())
nb = load("nature-blends.json")
add("Nature blends", nb.values())
sf = load("scifi-props.json")
add("Sci-fi props (all)", sf.values())
big = ("Desk", "Terminal", "Vending_Machine", "Turret", "Generator", "Security_cam", "Drone", "Cargo_drone", "Delivery_drone", "Capsule", "Container", "Armchair", "Chair", "Sofa", "Mini_farm")
for c in big:
    add(f"  sci-fi {c}", [m for m in sf.values() if m.get("collection") == c])
add("  sci-fi structure (wall/floor/ceiling)", [m for m in sf.values() if m.get("collection") in ("Wall", "Floor", "Ceiling")])
add("Fantasy weapons, game-ready", load("fantasy-weapons-gameready.json").values())
add("Fantasy weapons, HD", load("fantasy-weapons-hd.json").values())
jn = load("jamnova-roblox-ready.json")


def pick(pattern):
    return [m for k, m in jn.items() if re.fullmatch(pattern, k)]


add("OURS benchmark PC (hs-v3)", pick(r"gaming-pc-hs-v3\.glb"))
add("OURS PC tiers v2 (approved)", pick(r"pc-tier-0\d-v2\.glb"))
add("OURS desk setup v4 (approved)", pick(r"(gaming-desk|monitor|monitor-side|keyboard|mouse)-v4\.glb"))
add("OURS desk tiers v2 desks (approved)", pick(r"desk-tier-\d\d-v2\.glb"))
add("OURS monitors of tiers", pick(r"monitor-tier-\d\d(-[lrb])?\.glb"))
add("OURS cameras v3 (approved, plain)", pick(r"camera-tier-\d\d-v3\.glb"))
add("OURS cameras v4 (themed)", pick(r"camera-tier-\d\d-v4\.glb"))
add("OURS cameras v5", pick(r"camera-tier-\d\d-v5\.glb"))
add("OURS cameras v6 (skull, chocolate)", pick(r"camera-tier-\d\d-v6\.glb"))
add("OURS cameras v7", pick(r"camera-tier-\d\d-v7\.glb"))
add("OURS cameras v8 (shape study)", pick(r"camera-tier-\d\d-v8\.glb"))
add("OURS form studies", pick(r"form-study-.*\.glb"))
add("OURS PC V5 (moulded toy)", pick(r"gaming-pc-v5\.glb"))
add("OURS PC hs test (stripped)", pick(r"gaming-pc-hs\.glb"))

head = ["group", "n"] + [c[0] for c in COLS]
print(" | ".join(head))
lines = []
for label, models in groups:
    r = row(models)
    print(f"{label} | {len(models)} | " + " | ".join(fmt(m) for _, m, _ in r))
    lines.append((label, len(models), r))
if "--csv" in sys.argv:
    out = sys.argv[sys.argv.index("--csv") + 1]
    with open(out, "w") as fh:
        fh.write("group,n," + ",".join(f"{c[0]}_q25,{c[0]}_med,{c[0]}_q75" for c in COLS) + "\n")
        for label, n, r in lines:
            fh.write(f"\"{label.strip()}\",{n}," + ",".join(f"{a:.4g},{b:.4g},{c:.4g}" for a, b, c in r) + "\n")
