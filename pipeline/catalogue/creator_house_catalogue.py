"""Writes the creator-house asset catalogue from what the pipeline already records.

    python3 pipeline/catalogue/creator_house_catalogue.py

Reads every manifest `assets/generated/blender/<slug>/<slug>.props.json` of the creator-house
families and the Studio installer's reports kept in
`art/production/creator-house/roblox_installs.txt`, and writes
`art/production/creator-house/CATALOGUE.md` (for people) and `catalogue.json` (for tools) beside
it. An asset without a line in the installs file is listed as not yet in Roblox.

Axes in the manifests: studs, x right, y back, z up, origin = placement point. In the asset's
Roblox Model (x, y, z) is (-x, z, y) and its front faces the Model's -Z.
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DOCS = os.path.join(ROOT, "art", "production", "creator-house")
ORDER = ["desks", "chairs", "stands", "ovens", "fridges", "counters", "foods", "kitchenware", "baking", "cakes", "furnishings", "house"]
TITLES = {"desks": "Desks, split (the approved painted desks, furniture and each item apart)", "chairs": "Chairs", "stands": "Camera stands", "ovens": "Ovens", "fridges": "Fridges",
          "counters": "Counter collections and islands", "foods": "Choppable foods", "kitchenware": "Kitchenware",
          "baking": "Baking", "cakes": "Real or Cake", "furnishings": "Furnishings", "house": "House kits"}


def installs():
    ids, batches = {}, {}
    path = os.path.join(DOCS, "roblox_installs.txt")
    bad = []
    for n, line in enumerate(open(path), 1):        # the format: see the roblox-publisher agent
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if re.fullmatch(r"batch [\w.-]+ \d+", line):
            _, name, asset = line.split()
            batches[name] = asset
            continue
        m = re.fullmatch(r"([a-z0-9][\w.-]*): (\w+=\d+\|\d*(; \w+=\d+\|\d*)*)", line)
        if not m:
            bad.append(f"  line {n}: {line[:100]}")
            continue
        for item in m.group(2).split("; "):
            name, rest = item.split("=")
            mesh, tex = rest.split("|")
            ids.setdefault(m.group(1), {})[name] = {"mesh": mesh, "texture": tex}
    if bad:
        raise SystemExit(f"{path}: lines not in the log's format (a note starts with #):\n" + "\n".join(bad))
    return ids, batches


def num(v):
    return ("%.3f" % v).rstrip("0").rstrip(".")


def vec(v):
    return "(" + ", ".join(num(x) for x in v) + ")"


def main():
    ids, batches = installs()
    assets = []
    for path in sorted(glob.glob(os.path.join(ROOT, "assets", "generated", "blender", "*", "*.props.json"))):
        d = json.load(open(path))
        if d.get("family") in ORDER:
            assets.append(d)
    assets.sort(key=lambda d: (ORDER.index(d["family"]), d["info"].get("tier", 0), d["slug"]))
    out = ["# Creator house: asset catalogue", "",
           "Written by `pipeline/catalogue/creator_house_catalogue.py` from the manifests and the Studio installer's",
           "reports. Do not edit by hand. Sizes in studs (width x depth x height). An asset's placement point is its",
           "origin; in its Roblox Model, (x, y, z) here is (-x, z, y) and the front faces the Model's -Z. Roblox ids are",
           "`mesh | texture` on the personal account; every asset is installed in the private test place under",
           "`Workspace.CreatorHouse.<Family>.<slug>`.", "",
           "Uploaded batches: " + ", ".join("%s = %s" % kv for kv in batches.items()) + ".", ""]
    data = []
    for family in ORDER:
        group = [d for d in assets if d["family"] == family]
        if not group:
            continue
        out += ["## " + TITLES[family], ""]
        for d in group:
            info = d["info"]
            got = ids.get(d["slug"], {})
            head = "### %s" % d["slug"]
            if info.get("name"):
                head += " — " + info["name"]
            out += [head, ""]
            line = []
            if "tier" in info:
                line.append("tier %s" % info["tier"])
            line.append("size %s x %s x %s" % tuple(num(x) for x in d["size"]))
            line.append("%d triangles" % d["triangles"])
            line.append("texture %d" % d.get("texture", 1024))
            line.append("in Roblox" if got else "**not yet in Roblox**")
            out += ["- " + "; ".join(line)]
            for k, v in info.items():
                if k not in ("tier", "name", "category") and isinstance(v, (str, int, float)):
                    out += ["- %s: %s" % (k, v)]
            out += ["", "| Mesh | Role | Triangles | Moves / stands | Roblox mesh \\| texture |", "|---|---|---|---|---|"]
            for m in d["meshes"]:
                how = ""
                if m.get("hinge"):
                    how = "hinge at %s about %s, %s to %s degrees" % (vec(m["hinge"]), vec(m["axis"]), num(m["range"][0]), num(m["range"][1]))
                elif m.get("place") is not None:
                    how = "module, placement point %s" % vec(m["place"])
                elif m.get("shift"):
                    how = "slides %s" % vec(m["shift"])
                if m.get("of"):
                    how += (" " if how else "") + "(part of %s)" % m["of"]
                if m.get("colour"):
                    how += (" " if how else "") + "Neon, colour %s" % vec(m["colour"])
                if m.get("transparency"):
                    how += (" " if how else "") + "transparency %s" % num(m["transparency"])
                i = got.get(m["name"], {})
                out += ["| %s | %s | %d | %s | %s |" % (m["name"], m.get("role", ""), m.get("triangles", 0), how,
                                                    ("%s \\| %s" % (i.get("mesh", ""), i.get("texture") or "none")) if i else "")]
            if d.get("attach"):
                out += ["", "| Placement point | At | Faces (yaw) | Note |", "|---|---|---|---|"]
                for name, a in d["attach"].items():
                    out += ["| %s | %s | %s | %s |" % (name, vec(a["at"]), num(a.get("yaw", 0)), a.get("note", ""))]
            out += [""]
            data.append({"slug": d["slug"], "family": family, "info": info, "size": d["size"], "triangles": d["triangles"],
                         "meshes": [dict(m, roblox=got.get(m["name"])) for m in d["meshes"]], "attach": d.get("attach", {})})
    open(os.path.join(DOCS, "CATALOGUE.md"), "w").write("\n".join(out) + "\n")
    json.dump({"batches": batches, "assets": data}, open(os.path.join(DOCS, "catalogue.json"), "w"), indent=1)
    missing = [d["slug"] for d in assets if d["slug"] not in ids]
    print("%d assets catalogued; not in Roblox: %s" % (len(assets), ", ".join(missing) or "none"))


if __name__ == "__main__":
    main()
