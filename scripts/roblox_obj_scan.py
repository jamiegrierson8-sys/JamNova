#!/usr/bin/env python3
"""Index a Roblox Studio OBJ export (one `g` group per Part or MeshPart) without loading it whole.

    python3 scripts/roblox_obj_scan.py <export.obj> <out.json>

Per group: name, material, where it sits in the file (so single groups can be pulled out later),
vertex and triangle counts, bounding box in studs, surface area, how it is shaded (share of face
corners whose normal differs from the face's: smooth shading), and the edge mix by length
(flat < 5 deg, curve 5-25, soft 25-50, firm 50-75, hard > 75, open). Plus the materials from the
.mtl (colour, texture, opacity). Read only.
"""
import json
import os
import sys

import numpy as np


def read_mtl(path):
    mats, cur = {}, None
    if not os.path.exists(path):
        return mats
    for line in open(path, errors="replace"):
        t = line.split()
        if not t:
            continue
        if t[0] == "newmtl":
            cur = mats.setdefault(t[1], {})
        elif cur is not None:
            if t[0] == "Kd":
                cur["kd"] = [round(float(x), 4) for x in t[1:4]]
            elif t[0] == "d":
                cur["d"] = float(t[1])
            elif t[0] in ("map_Kd", "map_Bump", "map_Ke", "map_Ns"):
                cur[t[0]] = t[1]
    return mats


def measure(name, mtl, v, vn, f, base):
    out = {"name": name, "mtl": mtl, "nv": int(len(v)), "tris": int(len(f))}
    if not len(v) or not len(f):
        return out
    f = f - base
    if f.min() < 0 or f.max() >= len(v):
        out["bad_index"] = True
        return out
    lo, hi = v.min(0), v.max(0)
    out["min"], out["max"] = [round(float(x), 3) for x in lo], [round(float(x), 3) for x in hi]
    p = v[f]                                                # (n, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    dbl = np.linalg.norm(n, axis=1)
    out["area"] = round(float(dbl.sum() / 2), 3)
    ok = dbl > 1e-9
    fn = np.zeros_like(n)
    fn[ok] = n[ok] / dbl[ok, None]
    if len(vn) == len(v):
        cn = vn[f]                                          # corner normals
        dot = np.einsum("ncj,nj->nc", cn, fn)
        out["smooth"] = round(float((dot[ok] < 0.99).mean()) if ok.any() else 0.0, 3)
    # weld by position, then the dihedral angle on every edge shared by exactly two triangles
    key = np.round((v - lo) * 1000).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    w = inv[f]
    out["welded"] = int(inv.max() + 1)
    a = np.concatenate([w[:, 0], w[:, 1], w[:, 2]])
    b = np.concatenate([w[:, 1], w[:, 2], w[:, 0]])
    face = np.tile(np.arange(len(f)), 3)
    e = np.minimum(a, b) * (inv.max() + 2) + np.maximum(a, b)
    order = np.argsort(e, kind="stable")
    e, face = e[order], face[order]
    pa = np.concatenate([p[:, 0], p[:, 1], p[:, 2]])[order]
    pb = np.concatenate([p[:, 1], p[:, 2], p[:, 0]])[order]
    length = np.linalg.norm(pa - pb, axis=1)
    start = np.r_[True, e[1:] != e[:-1]]
    idx = np.flatnonzero(start)
    count = np.diff(np.r_[idx, len(e)])
    mix = dict(flat=0.0, curve=0.0, soft=0.0, firm=0.0, hard=0.0, open=0.0)
    two = idx[count == 2]
    if len(two):
        d = np.clip(np.einsum("ij,ij->i", fn[face[two]], fn[face[two + 1]]), -1, 1)
        ang = np.degrees(np.arccos(d))
        ln = length[two]
        for label, lo_, hi_ in (("flat", -1, 5), ("curve", 5, 25), ("soft", 25, 50), ("firm", 50, 75), ("hard", 75, 181)):
            mix[label] = float(ln[(ang >= lo_) & (ang < hi_)].sum())
    mix["open"] = float(length[idx[count == 1]].sum())
    total = sum(mix.values()) or 1.0
    out["edges"] = {k: round(val / total, 3) for k, val in mix.items()}
    out["edge_len"] = round(total, 2)
    return out


def scan(path):
    groups, name, mtl = [], None, None
    vl, nl, fl = [], [], []
    base, seen_v, start = 0, 0, 0

    def flush(end):
        nonlocal vl, nl, fl, base
        if name is not None:
            v = np.array(" ".join(vl).split(), dtype=np.float64).reshape(-1, 3) if vl else np.zeros((0, 3))
            vn = np.array(" ".join(nl).split(), dtype=np.float64).reshape(-1, 3) if nl else np.zeros((0, 3))
            tris = []
            for line in fl:
                ids = [int(t.split("/")[0]) - 1 for t in line.split()]
                tris.extend((ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1))
            f = np.array(tris, dtype=np.int64).reshape(-1, 3)
            g = measure(name, mtl, v, vn, f, base)
            g["at"] = [start, end]
            g["base"] = base
            groups.append(g)
        base += len(vl)
        vl, nl, fl = [], [], []

    with open(path, "rb") as fh:
        pos = 0
        for raw in fh:
            head = raw[:2]
            if head == b"v ":
                vl.append(raw[2:].decode())
            elif head == b"vn":
                nl.append(raw[3:].decode())
            elif head == b"f ":
                fl.append(raw[2:].decode())
            elif head == b"g ":
                flush(pos)
                name, mtl, start = raw[2:].decode().strip(), None, pos
            elif raw[:6] == b"usemtl":
                mtl = raw[7:].decode().strip()
            pos += len(raw)
        flush(pos)
    return groups


def main():
    src, out = sys.argv[1], sys.argv[2]
    groups = scan(src)
    mats = read_mtl(os.path.splitext(src)[0] + ".mtl")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({"source": src, "groups": groups, "materials": mats}, open(out, "w"))
    print(f"{os.path.basename(src)}: {len(groups)} groups, {sum(g['tris'] for g in groups):,} triangles, {len(mats)} materials -> {out}")


if __name__ == "__main__":
    main()
