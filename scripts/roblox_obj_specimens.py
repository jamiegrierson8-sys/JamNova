#!/usr/bin/env python3
"""Lay one example of every kind of asset in a Roblox Studio OBJ export out on a grid.

    python3 scripts/roblox_obj_specimens.py <index.json> <out.obj> [--per-family 6] [--max-size 160]
                                            [--cell 14] [--fit 10] [--skip REGEX]

A world export holds thousands of placed copies of a few hundred assets. Groups are sorted into
families by the file they were modelled in (Studio names a MeshPart `Meshes/<file>_<shape>.<n>`),
each family's groups are clustered by position into placed objects, and objects are told apart by
their part count and triangle count. The commonest distinct objects of each family are written
side by side, each scaled to fit one grid cell, with a table of what is where and how big it
really is (studs). Read only on the source.
"""
import argparse
import collections
import json
import os
import re
import struct

SHAPES = r"(cube|cylinder|plane|sphere|circle|torus|cone|icosphere|mball|ball|grid|text|curve|bezier)"


def family(name):
    n = re.sub(r"\d+$", "", name)
    if n.startswith("Meshes"):
        n = re.sub(SHAPES + r"$", "", n[6:]) or n[6:]
        n = re.sub(r"\d+$", "", n)
        return "m:" + n
    return "p:" + (n or "unnamed")


def default_tile(path):
    try:
        with open(path, "rb") as fh:
            head = fh.read(24)
        return struct.unpack(">II", head[16:24]) == (128, 2048)
    except OSError:
        return True


def clusters(groups, reach):
    """Single-link clusters of groups whose boxes come within `reach` studs of each other."""
    cell = max(reach * 4, 8.0)
    grid = collections.defaultdict(list)
    for k, (_, g) in enumerate(groups):
        c = [(g["min"][i] + g["max"][i]) / 2 for i in range(3)]
        grid[(int(c[0] // cell), int(c[1] // cell), int(c[2] // cell))].append(k)
    parent = list(range(len(groups)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def gap(a, b):
        return max(max(a["min"][i] - b["max"][i], b["min"][i] - a["max"][i], 0.0) for i in range(3))

    for (cx, cy, cz), members in grid.items():
        near = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    near += grid.get((cx + dx, cy + dy, cz + dz), [])
        for a in members:
            for b in near:
                if a < b and gap(groups[a][1], groups[b][1]) <= reach:
                    parent[find(a)] = find(b)
    out = collections.defaultdict(list)
    for k in range(len(groups)):
        out[find(k)].append(groups[k])
    return list(out.values())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("index")
    ap.add_argument("out")
    ap.add_argument("--per-family", type=int, default=6)
    ap.add_argument("--max-size", type=float, default=160.0)
    ap.add_argument("--min-tris", type=int, default=13)
    ap.add_argument("--cell", type=float, default=14.0)
    ap.add_argument("--fit", type=float, default=10.0)
    ap.add_argument("--cols", type=int, default=12)
    ap.add_argument("--reach", type=float, default=0.6)
    ap.add_argument("--skip", default=r"^p:(Handle|Part|Swimpart|unnamed)$")
    a = ap.parse_args()

    d = json.load(open(a.index))
    src, mats = d["source"], d["materials"]
    skip = re.compile(a.skip) if a.skip else None
    fams = collections.defaultdict(list)
    for i, g in enumerate(d["groups"]):
        if g.get("tris") and "min" in g:
            f = family(g["name"])
            if not (skip and skip.search(f)):
                fams[f].append((i, g))

    chosen = []                                            # (family, members, count of copies)
    for f in sorted(fams):
        seen = collections.OrderedDict()
        for cl in clusters(fams[f], a.reach):
            lo = [min(g["min"][k] for _, g in cl) for k in range(3)]
            hi = [max(g["max"][k] for _, g in cl) for k in range(3)]
            size = max(hi[k] - lo[k] for k in range(3))
            tris = sum(g["tris"] for _, g in cl)
            if size > a.max_size or tris < a.min_tris:
                continue
            sig = (len(cl), tris)
            seen.setdefault(sig, [cl, 0])[1] += 1
        ranked = sorted(seen.values(), key=lambda v: -v[1])[: a.per_family]
        chosen += [(f, cl, n) for cl, n in ranked]

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    stem = os.path.splitext(os.path.basename(a.out))[0]
    used, offset, table = set(), 0, []
    with open(src, "rb") as fh, open(a.out, "w") as out:
        out.write(f"mtllib {stem}.mtl\n")
        for n, (f, cl, copies) in enumerate(chosen):
            lo = [min(g["min"][k] for _, g in cl) for k in range(3)]
            hi = [max(g["max"][k] for _, g in cl) for k in range(3)]
            dims = [hi[k] - lo[k] for k in range(3)]
            s = a.fit / max(max(dims), 1e-6)
            ox, oz = (n % a.cols) * a.cell, (n // a.cols) * a.cell
            cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
            colours = set()
            for i, g in sorted(cl, key=lambda t: t[0]):
                fh.seek(g["at"][0])
                block = fh.read(g["at"][1] - g["at"][0]).decode(errors="replace")
                delta = offset - g["base"]
                out.write(f"g S{n:03d}_{f[2:]}_{i}\n")
                for line in block.splitlines():
                    if line.startswith("v "):
                        x, y, z = (float(t) for t in line.split()[1:4])
                        out.write(f"v {(x - cx) * s + ox:.4f} {(y - lo[1]) * s:.4f} {(z - cz) * s + oz:.4f}\n")
                    elif line.startswith("f "):
                        out.write("f " + " ".join("/".join(str(int(t) + delta) if t else "" for t in p.split("/")) for p in line.split()[1:]) + "\n")
                    elif line.startswith(("vt ", "vn ")):
                        out.write(line + "\n")
                    elif line.startswith("usemtl"):
                        used.add(line.split()[1])
                        colours.add(tuple(mats.get(line.split()[1], {}).get("kd", [0, 0, 0])))
                        out.write(line + "\n")
                offset += g["nv"]
            table.append({"n": n, "family": f, "copies": copies, "parts": len(cl), "tris": sum(g["tris"] for _, g in cl),
                          "size": [round(v, 1) for v in dims], "scale": round(s, 3), "colours": len(colours),
                          "ids": [i for i, _ in cl], "at": [round(ox, 1), round(oz, 1)]})

    folder = os.path.dirname(os.path.abspath(src))
    base = os.path.join(os.path.dirname(os.path.abspath(a.out)), stem)
    with open(base + ".mtl", "w") as out:
        for name in sorted(used):
            m = mats.get(name, {})
            kd = m.get("kd", [0.8, 0.8, 0.8])
            out.write(f"newmtl {name}\nKd {kd[0]} {kd[1]} {kd[2]}\nd {m.get('d', 1)}\n")
            tex = os.path.join(folder, m["map_Kd"]) if "map_Kd" in m else None
            if tex and not default_tile(tex):
                out.write(f"map_Kd {tex}\n")
            out.write("\n")
    json.dump(table, open(base + ".json", "w"))
    print(f"{a.out}: {len(table)} specimens of {len(set(t['family'] for t in table))} families, {sum(t['tris'] for t in table):,} triangles")
    for t in table:
        print(f"  S{t['n']:03d} {t['family'][:30]:30s} x{t['copies']:<4d} parts={t['parts']:<3d} tris={t['tris']:<6d} size={t['size']} colours={t['colours']}")


if __name__ == "__main__":
    main()
