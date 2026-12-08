#!/usr/bin/env python3
"""Plan the blind judgement study: which items are pictured, which questions are asked, and in
what order and under which letters each reviewer sees them.

    python3 plan.py OUT_DIR KEY_DIR

Writes OUT_DIR/plan.json (what to render and how to lay out each sheet), KEY_DIR/key.json (what
each letter and code stands for, and the user's verdict for each question) and
KEY_DIR/questions-set<N>.md (the comparison sheets as a reviewer of set N is given them). Nothing a
reviewer is given says which round an item is from. Scene files and the pack are only read.
"""
import json
import os
import random
import sys

MAIN = os.environ.get("JAMNOVA_MAIN", os.path.expanduser("~/JamNova"))   # the main checkout, which holds the scenes
SCENES = MAIN + "/assets/blender/"
PACK = MAIN + "/assets/reference/packs/scifi-props/Sci-Fi_Props.blend"
SETS = 3
OUT, KEY = sys.argv[1], sys.argv[2]

items = {}


def item(key, file, collections=None, family=None):
    items[key] = {"file": file, "collections": collections, "family": family}
    return key


# ---- what the user has judged ------------------------------------------------------------
for n in range(1, 10):
    item(f"pc1-{n}", SCENES + "pc-tiers.blend", [f"pc-tier-0{n}"])              # first build: C29, not approved
    item(f"pc2-{n}", SCENES + "pc-tiers-v2.blend", [f"pc-tier-0{n}-v2"])        # second build: C36, approved
item("hs0", SCENES + "gaming-pc-hs.blend", ["gaming-pc"])                       # the earlier, rounded PC (C31 "the previous bubbly version")
item("hs1", SCENES + "gaming-pc-hs.blend", ["gaming-pc-hs"])                    # C31: right direction, overcorrected
item("hs2", SCENES + "gaming-pc-hs.blend", ["gaming-pc-hs-v2"])                 # C32: "easily the strongest version so far"
item("hs3", SCENES + "gaming-pc-hs.blend", ["gaming-pc-hs-v3"])                 # C33: "This is perfect"
for n in range(1, 11):
    item(f"cam1-{n}", SCENES + "camera-tiers.blend", [f"camera-tier-{n:02d}"])          # C38: not approved, too plain up close
    item(f"cam2-{n}", SCENES + "camera-tiers-v2.blend", [f"camera-tier-{n:02d}-v2"])    # C39: geometry improved, colour flat
    item(f"cam3-{n}", SCENES + "camera-tiers-v3.blend", [f"camera-tier-{n:02d}-v3"])    # C40: approved
    item(f"cam4-{n}", SCENES + "camera-tiers-v4.blend", [f"camera-tier-{n:02d}-v4"])    # C47: good, three singled out
for n in (1, 5, 10):
    item(f"cam8-{n}", SCENES + "camera-tiers-v8.blend", [f"camera-tier-{n:02d}-v8"])    # C54: production stopped after these


def setup(n, revised):
    """The collections of desk setup n: the desk with its screens, keyboard, mouse and mat."""
    if n == 4:
        return ["gaming-desk-v4", "monitor-v4", "monitor-side-v4", "keyboard-v4", "mouse-v4"]
    t = f"tier-{n:02d}"
    sides = {5: ["-b"], 6: ["-l", "-r"], 7: ["-l", "-r"], 8: ["-l", "-r"], 9: ["-l", "-r"], 10: ["-l", "-r"]}.get(n, [])
    v2 = "-v2" if revised else ""
    return ([f"desk-{t}{v2 if n in (2, 3, 5, 6, 7, 9, 10) else ''}", f"keyboard-{t}{v2 if n == 9 else ''}", f"monitor-{t}"]
            + [f"monitor-{t}{s}" for s in sides] + [f"mouse-{t}{v2}", f"mousemat-{t}{v2 if n == 9 else ''}"])


for n in range(1, 11):
    item(f"deskA-{n}", SCENES + "desk-tiers.blend", setup(n, False))            # first collection: C44, by tier
for n in (2, 3, 5, 6, 7, 9, 10):
    item(f"deskB-{n}", SCENES + "desk-tiers-v2.blend", setup(n, True))          # revised: C45 "im a fan"
item("skull", SCENES + "form-studies.blend", ["form-study-skull-modelled"])     # C49: rejected on its looks

# ---- the reference pack: the first asset, by name, of each category of self-contained prop ----
PACK_ROOTS = ["Generator_001", "Terminal_001", "Turret_001", "Vending_Machine_001", "Cargo_drone_001", "Delivery_drone_001",
              "Drone_001", "Security_cam_001", "Сapsule_001", "Armchair_001", "Battery_001", "Mini_farm_001"]
for i, root in enumerate(PACK_ROOTS, 1):
    item(f"pack-{i}", PACK, family=root)

THEMES = ["starter", "digital", "instant", "futuristic", "water", "chocolate", "skull", "royal", "cyber", "inferno"]
HARD, DESK, ROUND = ["fr", "fl", "br"], ["fr", "f", "fl"], ["fr", "fl", "br", "bl"]

# ---- the questions, with the user's verdict as the expected answer ----------------------------
compare = []          # same subject, different rounds: (id, kind, [items], [(better, worse)...], views)
for n in range(1, 10):
    compare.append((f"P{n}", "pc tier", [f"pc1-{n}", f"pc2-{n}"], [(f"pc2-{n}", f"pc1-{n}")], HARD))
compare.append(("H", "benchmark pc", ["hs0", "hs1", "hs2", "hs3"], [("hs2", "hs1"), ("hs3", "hs1"), ("hs2", "hs0"), ("hs3", "hs0")], HARD))
for n in range(1, 11):
    compare.append((f"C{n}", "camera tier", [f"cam1-{n}", f"cam2-{n}", f"cam3-{n}"],
                    [(f"cam3-{n}", f"cam2-{n}"), (f"cam3-{n}", f"cam1-{n}"), (f"cam2-{n}", f"cam1-{n}")], HARD))
for n in (2, 3, 5, 6, 7, 9, 10):
    compare.append((f"D{n}", "desk setup", [f"deskA-{n}", f"deskB-{n}"], [(f"deskB-{n}", f"deskA-{n}")], DESK))

singles = {"approved": ["hs3", "pc2-3", "pc2-6", "pc2-9", "cam3-3", "cam3-6", "cam3-9", "deskA-4", "deskA-8"],
           "not approved": ["pc1-3", "pc1-6", "pc1-9", "cam1-3", "cam1-6", "cam1-9", "cam8-5", "cam8-10", "skull"],
           "pack": [f"pack-{i}" for i in range(1, len(PACK_ROOTS) + 1)]}

plan = {"items": items, "renders": [], "sheets": []}
key = {"sets": {}, "singles": singles, "pack": PACK_ROOTS,
       "verdicts": {"R1": {"weakest": [5, 6], "favourite of the new desks": 8, "good or approved": [1, 4], "thin and generic": 3},
                    "R2": {"need redesign": ["water", "skull", "inferno"]},
                    "R3": {"weakest colour": [1, 6], "colours that are fine": 3}}}


def want(group, views, size):
    """These items are pictured at one common scale, from these views."""
    plan["renders"].append({"items": group, "views": views, "size": size})
    return f"{'+'.join(group)}|{','.join(views)}|{size}"


for s in range(1, SETS + 1):
    rng = random.Random(1000 + s)
    folder = os.path.join(OUT, f"set{s}")
    entry = {"compare": {}, "singles": {}}
    text = []
    order = compare[:]
    rng.shuffle(order)
    for q, (qid, kind, group, pairs, views) in enumerate(order, 1):
        shown = group[:]
        rng.shuffle(shown)
        size = 480 if views is DESK else 340                       # a desk setup is wide and low: it needs the room
        scale = want(group, views, size)
        letters = "ABCD"[:len(shown)]
        plan["sheets"].append({"out": f"{folder}/q{q:02d}.png", "tile": size,
                               "rows": [[{"tile": f"{scale}|{it}|{v}", "label": letters[i] if j == 0 else ""} for j, v in enumerate(views)]
                                        for i, it in enumerate(shown)]})
        entry["compare"][f"q{q:02d}"] = {"id": qid, "kind": kind, "letters": dict(zip(letters, shown)), "expected": pairs}
        text.append(f"- `q{q:02d}.jpg`: {len(shown)} versions of one {kind}, rows {', '.join(letters)}.")
    # three sheets where the user singled items out
    for rid, group, labels, views, size in (("r1", [f"deskA-{n}" for n in range(1, 11)], [str(n) for n in range(1, 11)], ["fr", "f"], 300),
                                            ("r2", [f"cam4-{n}" for n in range(1, 11)], THEMES, ["fr", "fl"], 300),
                                            ("r3", [f"cam2-{n}" for n in range(1, 11)], [str(n) for n in range(1, 11)], ["fr", "fl"], 300)):
        scales = [want([it], views, size) for it in group]          # each fills its own tiles: these differ a great deal in size
        rows = []
        for half in (range(0, 5), range(5, 10)):
            for j, v in enumerate(views):
                rows.append([{"tile": f"{scales[i]}|{group[i]}|{v}", "label": labels[i] if j == 0 else ""} for i in half])
        plan["sheets"].append({"out": f"{folder}/{rid}.png", "tile": size, "rows": rows})
    # single items, to be rated on their own
    pool = [it for kind in singles.values() for it in kind]
    rng.shuffle(pool)
    codes = rng.sample(range(11, 99), len(pool))
    for sheet in range(0, len(pool), 6):
        rows = []
        for half in (pool[sheet:sheet + 3], pool[sheet + 3:sheet + 6]):
            for pair in (ROUND[:2], ROUND[2:]):
                rows.append([{"tile": f"{want([it], ROUND, 250)}|{it}|{v}", "label": str(codes[pool.index(it)]) if pair == ROUND[:2] and j == 0 else ""}
                             for it in half for j, v in enumerate(pair)])
        plan["sheets"].append({"out": f"{folder}/s{sheet // 6 + 1}.png", "tile": 250, "rows": rows})
    entry["singles"] = {str(codes[i]): it for i, it in enumerate(pool)}
    entry["single sheets"] = {f"s{sheet // 6 + 1}": [str(codes[pool.index(it)]) for it in pool[sheet:sheet + 6]] for sheet in range(0, len(pool), 6)}
    key["sets"][str(s)] = entry
    with open(os.path.join(KEY, f"questions-set{s}.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(text) + "\n")

seen, unique = set(), []
for r in plan["renders"]:
    tag = json.dumps(r, sort_keys=True)
    if tag not in seen:
        seen.add(tag)
        unique.append(r)
plan["renders"] = unique
os.makedirs(OUT, exist_ok=True)
json.dump(plan, open(os.path.join(OUT, "plan.json"), "w", encoding="utf-8"))
json.dump(key, open(os.path.join(KEY, "key.json"), "w", encoding="utf-8"), indent=1)
print(len(items), "items;", len(plan["renders"]), "render groups;", len(plan["sheets"]), "sheets;", len(compare), "comparisons")
