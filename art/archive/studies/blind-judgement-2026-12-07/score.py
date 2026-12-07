#!/usr/bin/env python3
"""Score the blind reviewers against the user's verdicts, as the README's "What counts as
agreement" sets out. Written before any reviewer ran.

    python3 score.py KEY OUT ANSWERS [SUMMARY.json]

KEY holds key.json (from plan.py), OUT holds facts.json (from render.py), ANSWERS holds one
<condition>-set<N>.json per reviewer. Prints the tables; nothing here judges a picture.
"""
import json
import os
import re
import sys
from collections import defaultdict

key = json.load(open(os.path.join(sys.argv[1], "key.json"), encoding="utf-8"))
facts = json.load(open(os.path.join(sys.argv[2], "facts.json"), encoding="utf-8"))
ANSWERS = sys.argv[3]
FAMILY = {"P": "PC tiers", "H": "benchmark PC", "C": "camera tiers", "D": "desk setups"}
CONDITIONS = ("plain", "informed")
APPROVED = lambda item: item.startswith(("pc2-", "cam3-", "deskB-", "hs2", "hs3"))          # noqa: E731
READING = {("cam2", "cam1"): "second camera over first (my reading)", ("hs2", "hs0"): "over V5 (my reading)",
           ("hs3", "hs0"): "over V5 (my reading)"}
# the user's kind of word for what was wrong, by which version is being faulted
WORDS = {"pc1": ("round", "soft", "bubbl", "toy", "puff", "pillow", "inflat", "bulb", "blob", "chunky", "cartoon", "cute", "plush"),
         "hs0": ("round", "soft", "bubbl", "toy", "puff", "pillow", "inflat", "bulb", "blob", "chunky", "cartoon", "cute", "plush"),
         "hs1": ("plain", "flat", "strip", "bare", "simpl", "empty", "unfinish", "blank", "featureless", "lack", "sparse", "crude", "basic"),
         "cam1": ("plain", "simpl", "bare", "basic", "generic", "sparse", "empty", "bland", "conservative", "uninterest", "lack",
                  "minimal", "featureless", "boring", "dull", "detail"),
         "cam2": ("colour", "color", "palette", "material", "contrast", "separat", "flat", "toy", "bright", "saturat", "readab",
                  "tone", "tonal", "dark", "sophisticat", "premium", "accent", "garish", "loud"),
         "deskA": ("thin", "generic", "plain", "flimsy", "spindly", "ordinary", "uninspir", "bland", "simpl", "basic", "conservative",
                   "insubstantial", "slight", "empty", "boring", "lack", "sparse", "light", "weak", "strange", "odd", "white")}


def kind(item):
    return re.match(r"[a-zA-Z]+\d?", item)[0] if not item.startswith("hs") else item


def critical(better, worse):
    """More geometry would not have picked the user's choice."""
    return facts[better]["triangles"] < 1.05 * facts[worse]["triangles"]


def tail(probabilities, hits):
    """The chance of at least this many hits when each has its own chance."""
    dist = [1.0]
    for p in probabilities:
        dist = [(dist[i] if i < len(dist) else 0) * (1 - p) + (dist[i - 1] * p if i else 0) for i in range(len(dist) + 1)]
    return sum(dist[hits:])


def above(a, b):
    """The chance that a value drawn from a is above one drawn from b; a tie counts half."""
    return sum((x > y) + 0.5 * (x == y) for x in a for y in b) / (len(a) * len(b))


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out, i = [0.0] * len(values), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va, vb = sum((x - ma) ** 2 for x in ra), sum((y - mb) ** 2 for y in rb)
    return cov / (va * vb) ** 0.5 if va and vb else 0.0


def pct(hits, of):
    return f"{hits}/{of} ({100 * hits / of:.0f}%)" if of else "none"


reviewers = []
for name in sorted(os.listdir(ANSWERS), key=lambda n: (not n.startswith("plain"), n)):
    found = re.fullmatch(r"(plain|informed)-set(\d)\.json", name)
    if found:
        reviewers.append({"name": name[:-5], "condition": found[1], "set": found[2],
                          "said": json.load(open(os.path.join(ANSWERS, name), encoding="utf-8"))})
if not reviewers:
    sys.exit("no answers found")

# ---- comparisons -------------------------------------------------------------------------------
pairs = {}                      # (better, worse) -> family letter
for spec in key["sets"]["1"]["compare"].values():
    for better, worse in spec["expected"]:
        pairs[(better, worse)] = spec["id"][0]
hard = [p for p in pairs if critical(*p)]
for r in reviewers:
    r["pairs"], r["first"], r["margin"], r["reasons"] = {}, [], {}, []
    for q, spec in key["sets"][r["set"]]["compare"].items():
        said = r["said"]["comparisons"][q]
        order = [spec["letters"][letter.strip().upper()] for letter in said["order"]]
        if sorted(order) != sorted(spec["letters"].values()):
            sys.exit(f"{r['name']} {q}: the order {said['order']} does not rank rows {sorted(spec['letters'])} once each")
        for better, worse in spec["expected"]:
            r["pairs"][(better, worse)] = order.index(better) < order.index(worse)
            r["margin"][(better, worse)] = str(said.get("margin", "")).strip().lower()
        r["first"].append((APPROVED(order[0]), 1 / 3 if spec["id"][0] == "C" else 1 / 2))
        r["reasons"].append({"id": spec["id"], "order": order, "margin": said.get("margin", ""),
                             "best_because": said.get("best_because", ""), "worst_because": said.get("worst_because", "")})

print("## Pairs: agreement with the user\n")
print("| Reviewer | " + " | ".join(FAMILY.values()) + " | All | Taste-critical | Best is an approved version |")
print("|---|" + "---|" * (len(FAMILY) + 3))
summary = {"reviewers": {}, "conditions": {}}
for r in reviewers:
    cells = [pct(sum(r["pairs"][p] for p in pairs if pairs[p] == f), sum(pairs[p] == f for p in pairs)) for f in FAMILY]
    firsts = sum(ok for ok, _ in r["first"])
    p_first = tail([chance for _, chance in r["first"]], firsts)
    print(f"| {r['name']} | " + " | ".join(cells) + f" | {pct(sum(r['pairs'].values()), len(pairs))} | "
          f"{pct(sum(r['pairs'][p] for p in hard), len(hard))} | {pct(firsts, len(r['first']))}, p = {p_first:.1g} |")
    summary["reviewers"][r["name"]] = {"pairs": sum(r["pairs"].values()), "of": len(pairs), "critical": sum(r["pairs"][p] for p in hard),
                                       "critical of": len(hard), "first": firsts, "first of": len(r["first"]), "first p": p_first}
for condition in CONDITIONS:
    group = [r for r in reviewers if r["condition"] == condition]
    if not group:
        continue
    cells = [pct(sum(r["pairs"][p] for r in group for p in pairs if pairs[p] == f), len(group) * sum(pairs[p] == f for p in pairs)) for f in FAMILY]
    everything = sum(sum(r["pairs"].values()) for r in group)
    critical_hits = sum(r["pairs"][p] for r in group for p in hard)
    firsts = sum(ok for r in group for ok, _ in r["first"])
    print(f"| **{condition}, pooled** | " + " | ".join(cells) + f" | {pct(everything, len(group) * len(pairs))} | "
          f"{pct(critical_hits, len(group) * len(hard))} | {pct(firsts, sum(len(r['first']) for r in group))} |")
    majority = {p: sum(r["pairs"][p] for r in group) * 2 > len(group) for p in pairs}
    cells = [pct(sum(majority[p] for p in pairs if pairs[p] == f), sum(pairs[p] == f for p in pairs)) for f in FAMILY]
    print(f"| {condition}, majority of the panel | " + " | ".join(cells) + f" | {pct(sum(majority.values()), len(pairs))} | "
          f"{pct(sum(majority[p] for p in hard), len(hard))} | |")
    summary["conditions"][condition] = {"pooled": everything, "of": len(group) * len(pairs), "critical": critical_hits,
                                        "critical of": len(group) * len(hard), "lowest reviewer": min(sum(r["pairs"].values()) for r in group),
                                        "lowest reviewer, critical": min(sum(r["pairs"][p] for p in hard) for r in group)}
more = {p: facts[p[0]]["triangles"] > facts[p[1]]["triangles"] for p in pairs}
cells = [pct(sum(more[p] for p in pairs if pairs[p] == f), sum(pairs[p] == f for p in pairs)) for f in FAMILY]
print("| *choosing the version with more triangles* | " + " | ".join(cells) + f" | {pct(sum(more.values()), len(pairs))} | "
      f"{pct(sum(more[p] for p in hard), len(hard))} | |")

print("\n## The taste-critical pairs, one by one\n")
print("| The user's choice over | Triangles | " + " | ".join(r["name"] for r in reviewers) + " |")
print("|---|---|" + "---|" * len(reviewers))
for better, worse in hard:
    print(f"| {better} over {worse} | {facts[better]['triangles']:,} against {facts[worse]['triangles']:,} | "
          + " | ".join("agrees" if r["pairs"][(better, worse)] else "**disagrees**" for r in reviewers) + " |")

print("\n## Kinds of pair\n")
print("| Kind | " + " | ".join(CONDITIONS) + " |")
print("|---|---|---|")
kinds = defaultdict(list)
for better, worse in pairs:
    label = READING.get((kind(better), kind(worse)), {"P": "second PC build over first", "D": "revised desk over first",
                                                    "H": "benchmark versions over the overcorrected one"}.get(pairs[(better, worse)]))
    kinds[label or f"{'third' if kind(better) == 'cam3' else 'second'} camera over {'second' if kind(worse) == 'cam2' else 'first'}"].append((better, worse))
for label, members in kinds.items():
    print(f"| {label} | " + " | ".join(pct(sum(r["pairs"][p] for r in reviewers if r["condition"] == c for p in members),
                                           len(members) * sum(r["condition"] == c for r in reviewers)) for c in CONDITIONS) + " |")
for margin in ("clear", "close"):
    print(f"| every pair the reviewer called {margin} | " + " | ".join(
        pct(sum(r["pairs"][p] for r in reviewers if r["condition"] == c for p in pairs if r["margin"][p] == margin),
            sum(r["margin"][p] == margin for r in reviewers if r["condition"] == c for p in pairs)) for c in CONDITIONS) + " |")

# ---- reasons -----------------------------------------------------------------------------------
print("\n## Reasons, where the reviewer agreed with the user\n")
print("| What the reviewer faulted | The user's kind of word | " + " | ".join(CONDITIONS) + " |")
print("|---|---|---|---|")
counted = defaultdict(lambda: defaultdict(lambda: [0, 0]))
for r in reviewers:
    for reason in r["reasons"]:
        order = reason["order"]
        faulted = []
        if kind(order[-1]) in WORDS and not APPROVED(order[-1]):
            faulted.append((kind(order[-1]), reason["worst_because"]))
        if kind(order[0]) == "cam3" and kind(order[1]) == "cam2":
            faulted.append(("cam2", reason["best_because"]))
        for which, text in faulted:
            tally = counted[which][r["condition"]]
            tally[1] += 1
            tally[0] += any(word in str(text).lower() for word in WORDS[which])
LABEL = {"pc1": "first-build PC, ranked last", "hs0": "V5, ranked last", "hs1": "the overcorrected PC, ranked last",
         "cam1": "first camera, ranked last", "cam2": "second camera, placed just under the third", "deskA": "first desk, ranked last"}
for which in LABEL:
    if which in counted:
        print(f"| {LABEL[which]} | {', '.join(WORDS[which][:5])}… | " + " | ".join(pct(*counted[which][c]) for c in CONDITIONS) + " |")

# ---- the three collections ---------------------------------------------------------------------
print("\n## Collections\n")
print("| Reviewer | r1: two weakest (user: 5, 6) | r1: strongest (user: 8) | r1: places of 3, 5, 6, 8 among ten, 1 = lowest rated | "
      "r2: three to redesign (user: water, skull, inferno) | r3: two weakest colour (user: 1, 6) | r3: best |")
print("|---|---|---|---|---|---|---|")
for r in reviewers:
    said = r["said"]
    weakest = sorted(int(n) for n in said["r1"]["two_weakest"])
    ratings = {int(n): float(v) for n, v in said["r1"]["ratings"].items()}
    place = dict(zip(sorted(ratings), ranks([ratings[n] for n in sorted(ratings)])))
    redo = [str(t).strip().lower() for t in said["r2"]["three_to_redesign"]]
    colour = sorted(int(n) for n in said["r3"]["two_weakest"])
    r["collections"] = {"r1 weakest": len(set(weakest) & {5, 6}), "r1 strongest": int(said["r1"]["strongest"]),
                        "r2": len(set(redo) & {"water", "skull", "inferno"}), "r3": len(set(colour) & {1, 6}), "r3 names 3": 3 in colour}
    print(f"| {r['name']} | {weakest}: {r['collections']['r1 weakest']} of 2 | {said['r1']['strongest']} | "
          f"{', '.join(f'{n}: {place[n]:g}' for n in (3, 5, 6, 8))} | {', '.join(redo)}: {r['collections']['r2']} of 3 | "
          f"{colour}: {r['collections']['r3']} of 2 | {said['r3']['best']} |")
    summary["reviewers"][r["name"]]["collections"] = r["collections"]
print("| *by chance* | 0.4 of 2 | 8 one time in ten | | 0.9 of 3 | 0.4 of 2 | |")

# ---- single assets -----------------------------------------------------------------------------
print("\n## Single assets, rated on their own\n")
groups = key["singles"]
matched = [(f"pc2-{n}", f"pc1-{n}") for n in (3, 6, 9)] + [(f"cam3-{n}", f"cam1-{n}") for n in (3, 6, 9)]
print("| Reviewer | Mean form: approved, not approved, pack | Mean overall: approved, not approved, pack | Approved above not approved: "
      "form, overall | Pack above approved: form | Matched pairs: form, overall | Rating follows triangles: form, overall |")
print("|---|---|---|---|---|---|---|")
for r in reviewers:
    codes = key["sets"][r["set"]]["singles"]
    rating = {codes[str(code).strip()]: {k: float(v[k]) for k in ("form", "overall")} for code, v in r["said"]["singles"].items()}
    missing = [item for group in groups.values() for item in group if item not in rating]
    if missing:
        sys.exit(f"{r['name']}: no rating for {missing}")
    mean = {k: [sum(rating[i][k] for i in g) / len(g) for g in groups.values()] for k in ("form", "overall")}
    auc = {k: above([rating[i][k] for i in groups["approved"]], [rating[i][k] for i in groups["not approved"]]) for k in ("form", "overall")}
    pack = above([rating[i]["form"] for i in groups["pack"]], [rating[i]["form"] for i in groups["approved"]])
    wins = {k: sum((rating[a][k] > rating[b][k]) + 0.5 * (rating[a][k] == rating[b][k]) for a, b in matched) for k in ("form", "overall")}
    everything = [i for g in groups.values() for i in g]
    follows = {k: spearman([rating[i][k] for i in everything], [facts[i]["triangles"] for i in everything]) for k in ("form", "overall")}
    r["singles"] = {"mean": mean, "auc": auc, "pack above approved, form": pack, "matched": wins, "follows triangles": follows, "rating": rating}
    print(f"| {r['name']} | " + ", ".join(f"{v:.1f}" for v in mean["form"]) + " | " + ", ".join(f"{v:.1f}" for v in mean["overall"])
          + f" | {auc['form']:.2f}, {auc['overall']:.2f} | {pack:.2f} | {wins['form']:g}, {wins['overall']:g} of {len(matched)} | "
          f"{follows['form']:+.2f}, {follows['overall']:+.2f} |")
    summary["reviewers"][r["name"]]["singles"] = {k: v for k, v in r["singles"].items() if k != "rating"}
for condition in CONDITIONS:
    group = [r for r in reviewers if r["condition"] == condition]
    if group:
        n = len(group)
        print(f"| **{condition}, mean** | " + ", ".join(f"{sum(r['singles']['mean']['form'][i] for r in group) / n:.1f}" for i in range(3)) + " | "
              + ", ".join(f"{sum(r['singles']['mean']['overall'][i] for r in group) / n:.1f}" for i in range(3))
              + f" | {sum(r['singles']['auc']['form'] for r in group) / n:.2f}, {sum(r['singles']['auc']['overall'] for r in group) / n:.2f}"
              f" | {sum(r['singles']['pack above approved, form'] for r in group) / n:.2f}"
              f" | {sum(r['singles']['matched']['form'] for r in group) / n:.1f}, {sum(r['singles']['matched']['overall'] for r in group) / n:.1f} of {len(matched)}"
              f" | {sum(r['singles']['follows triangles']['form'] for r in group) / n:+.2f}, {sum(r['singles']['follows triangles']['overall'] for r in group) / n:+.2f} |")
        summary["conditions"][condition]["singles"] = {"auc overall": sum(r["singles"]["auc"]["overall"] for r in group) / n,
                                                       "auc form": sum(r["singles"]["auc"]["form"] for r in group) / n,
                                                       "matched overall": sum(r["singles"]["matched"]["overall"] for r in group) / n}

print("\n## Each single asset: mean rating over all reviewers (form, overall)\n")
names = dict(zip(groups["pack"], key["pack"]))
for label, group in groups.items():
    rows = sorted(group, key=lambda i: -sum(r["singles"]["rating"][i]["overall"] for r in reviewers))
    print(f"- **{label}**: " + "; ".join(
        f"{names.get(i, i)} {sum(r['singles']['rating'][i]['form'] for r in reviewers) / len(reviewers):.1f}, "
        f"{sum(r['singles']['rating'][i]['overall'] for r in reviewers) / len(reviewers):.1f}" for i in rows))

if len(sys.argv) > 4:
    json.dump(summary, open(sys.argv[4], "w", encoding="utf-8"), indent=1)
