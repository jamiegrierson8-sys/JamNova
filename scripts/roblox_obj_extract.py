#!/usr/bin/env python3
"""Pull part of a Roblox Studio OBJ export out into a small OBJ that Blender opens quickly.

    python3 scripts/roblox_obj_extract.py <index.json> <out.obj> [--box x0 x1 z0 z1] [--name REGEX]
                                          [--max-dim STUDS] [--ids 3,17,...] [--keep-place]

<index.json> comes from roblox_obj_scan.py. Groups are chosen by the centre of their bounding box
(--box, in the export's X and Z), by name, or by position in the index; --max-dim leaves out water
volumes and terrain slabs. The piece is moved so its centre is at the origin and its lowest point
at height 0 (unless --keep-place), and gets its own .mtl with absolute texture paths. Read only on
the source.
"""
import argparse
import json
import os
import re
import struct


def default_tile(path):
    """Studio writes its 128 x 2048 strip of stud patterns for every part without a texture of its
    own: such a part is flat-coloured (the .mtl's Kd), so the strip is left out."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(24)
        return struct.unpack(">II", head[16:24]) == (128, 2048)
    except OSError:
        return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("index")
    ap.add_argument("out")
    ap.add_argument("--box", nargs=4, type=float)
    ap.add_argument("--name")
    ap.add_argument("--max-dim", type=float)
    ap.add_argument("--ids")
    ap.add_argument("--keep-place", action="store_true")
    a = ap.parse_args()

    d = json.load(open(a.index))
    src, mats = d["source"], d["materials"]
    ids = set(int(i) for i in a.ids.split(",")) if a.ids else None
    rx = re.compile(a.name) if a.name else None
    chosen = []
    for i, g in enumerate(d["groups"]):
        if not g.get("tris") or "min" not in g:
            continue
        if ids is not None and i not in ids:
            continue
        if rx and not rx.search(g["name"]):
            continue
        dims = [g["max"][k] - g["min"][k] for k in range(3)]
        if a.max_dim and max(dims) > a.max_dim:
            continue
        if a.box:
            cx, cz = (g["min"][0] + g["max"][0]) / 2, (g["min"][2] + g["max"][2]) / 2
            if not (a.box[0] <= cx <= a.box[1] and a.box[2] <= cz <= a.box[3]):
                continue
        chosen.append((i, g))
    if not chosen:
        raise SystemExit("nothing matched")

    lo = [min(g["min"][k] for _, g in chosen) for k in range(3)]
    hi = [max(g["max"][k] for _, g in chosen) for k in range(3)]
    shift = (0.0, 0.0, 0.0) if a.keep_place else ((lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    stem = os.path.splitext(os.path.basename(a.out))[0]
    used, offset, tris = set(), 0, 0
    with open(src, "rb") as fh, open(a.out, "w") as out:
        out.write(f"mtllib {stem}.mtl\n")
        for i, g in chosen:
            fh.seek(g["at"][0])
            block = fh.read(g["at"][1] - g["at"][0]).decode(errors="replace")
            delta = offset - g["base"]
            out.write(f"g {i:05d}_{g['name']}\n")
            for line in block.splitlines():
                if line.startswith("v "):
                    x, y, z = (float(t) for t in line.split()[1:4])
                    out.write(f"v {x - shift[0]:.4f} {y - shift[1]:.4f} {z - shift[2]:.4f}\n")
                elif line.startswith("f "):
                    parts = []
                    for t in line.split()[1:]:
                        parts.append("/".join(str(int(n) + delta) if n else "" for n in t.split("/")))
                    out.write("f " + " ".join(parts) + "\n")
                elif line.startswith(("vt ", "vn ")):
                    out.write(line + "\n")
                elif line.startswith("usemtl"):
                    used.add(line.split()[1])
                    out.write(line + "\n")
            offset += g["nv"]
            tris += g["tris"]

    folder = os.path.dirname(os.path.abspath(src))
    with open(os.path.join(os.path.dirname(os.path.abspath(a.out)), stem + ".mtl"), "w") as out:
        for name in sorted(used):
            m = mats.get(name, {})
            kd = m.get("kd", [0.8, 0.8, 0.8])
            out.write(f"newmtl {name}\nKd {kd[0]} {kd[1]} {kd[2]}\nd {m.get('d', 1)}\n")
            tex = os.path.join(folder, m["map_Kd"]) if "map_Kd" in m else None
            if tex and not default_tile(tex):
                out.write(f"map_Kd {tex}\n")
            out.write("\n")
    print(f"{a.out}: {len(chosen)} groups, {tris:,} triangles, {len(used)} materials, "
          f"size {hi[0] - lo[0]:.0f} x {hi[1] - lo[1]:.0f} x {hi[2] - lo[2]:.0f} studs, moved by {[round(-s, 1) for s in shift]}")


if __name__ == "__main__":
    main()
