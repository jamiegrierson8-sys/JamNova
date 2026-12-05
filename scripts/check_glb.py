"""Independent check of a GLB: parts, triangles, bounds, and (vs a reference GLB) face directions
and vertex normals. Node transforms are applied, so instanced parts in a raw export compare correctly."""
import json, struct, sys, math
from collections import defaultdict

def load(path):
    data = open(path, "rb").read()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF"
    off = 12
    chunks = {}
    while off < length:
        clen, ctype = struct.unpack_from("<I4s", data, off)
        chunks[ctype] = data[off + 8: off + 8 + clen]
        off += 8 + clen
    return json.loads(chunks[b"JSON"]), chunks.get(b"BIN\x00", b"")

def accessor(gltf, binary, idx):
    acc = gltf["accessors"][idx]
    view = gltf["bufferViews"][acc["bufferView"]]
    fmt = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}[acc["componentType"]]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    size = struct.calcsize(fmt) * ncomp
    stride = view.get("byteStride", size)
    base = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    out = []
    for i in range(acc["count"]):
        vals = struct.unpack_from("<" + fmt * ncomp, binary, base + i * stride)
        out.append(vals if ncomp > 1 else vals[0])
    return out

def local_matrix(node):
    if "matrix" in node:
        m = node["matrix"]                       # column-major
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = node.get("translation", [0, 0, 0]); x, y, z, w = node.get("rotation", [0, 0, 0, 1]); sc = node.get("scale", [1, 1, 1])
    rot = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
           [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
           [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[rot[r][c] * sc[c] for c in range(3)] + [t[r]] for r in range(3)] + [[0, 0, 0, 1]]

def world_matrix(gltf, index):
    parent = {c: i for i, n in enumerate(gltf["nodes"]) for c in n.get("children", [])}
    m = local_matrix(gltf["nodes"][index])
    while index in parent:
        index = parent[index]
        a = local_matrix(gltf["nodes"][index])
        m = [[sum(a[r][k] * m[k][c] for k in range(4)) for c in range(4)] for r in range(4)]
    return m

def parts(path):
    gltf, binary = load(path)
    result = {}
    for index, node in enumerate(gltf["nodes"]):
        if "mesh" not in node:
            continue
        m = world_matrix(gltf, index)
        def point(v):
            return tuple(m[r][0] * v[0] + m[r][1] * v[1] + m[r][2] * v[2] + m[r][3] for r in range(3))
        def direction(v):
            d = [m[r][0] * v[0] + m[r][1] * v[1] + m[r][2] * v[2] for r in range(3)]
            length = math.sqrt(sum(x * x for x in d)) or 1.0
            return tuple(x / length for x in d)
        mesh = gltf["meshes"][node["mesh"]]
        tris, mats, corners = [], [], []
        for prim in mesh["primitives"]:
            assert prim.get("mode", 4) == 4
            pos = [point(v) for v in accessor(gltf, binary, prim["attributes"]["POSITION"])]
            idx = accessor(gltf, binary, prim["indices"])
            if "NORMAL" in prim["attributes"]:
                nor = [direction(v) for v in accessor(gltf, binary, prim["attributes"]["NORMAL"])]
                corners += [(pos[i], nor[i]) for i in idx]
            mat = gltf["materials"][prim["material"]]
            mats.append((mat["name"], [round(c, 3) for c in mat.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1])], mat.get("alphaMode", "OPAQUE")))
            for i in range(0, len(idx), 3):
                tris.append(tuple(pos[idx[i + k]] for k in range(3)))
        result[node["name"]] = {"tris": tris, "materials": mats, "corners": corners,
                                "uv": "TEXCOORD_0" in mesh["primitives"][0]["attributes"]}
    return result, gltf

def bounds(ps):
    lo, hi = [1e9] * 3, [-1e9] * 3
    for p in ps.values():
        for t in p["tris"]:
            for v in t:
                for i in range(3):
                    lo[i] = min(lo[i], v[i]); hi[i] = max(hi[i], v[i])
    return lo, hi

def normal_drift(final, ref, shift):
    """Largest angle between a vertex normal in `final` and the nearest one at the same place in `ref`.

    Positions are matched on a 0.001 grid, looking in the neighbouring cells too: after prep's
    shift a vertex can round into the next cell, which used to read as drift on small parts.
    """
    worst, compared, missing = 0.0, 0, 0
    near = [(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]
    for name, p in final.items():
        table = defaultdict(list)
        for pos, nor in ref.get(name, {}).get("corners", []):
            table[tuple(round(x * 1000) for x in pos)].append((pos, nor))
        for pos, nor in p["corners"]:
            at = [pos[i] + shift[i] for i in range(3)]
            cell = [round(x * 1000) for x in at]
            options = [o for d in near for o in table.get((cell[0] + d[0], cell[1] + d[1], cell[2] + d[2]), ())
                       if sum((o[0][i] - at[i]) ** 2 for i in range(3)) < 2.5e-7]          # within 0.0005
            if not options:
                missing += 1
                continue
            best = max(sum(a * b for a, b in zip(nor, o[1])) for o in options)
            worst = max(worst, math.degrees(math.acos(max(-1.0, min(1.0, best)))))
            compared += 1
    return worst, compared, missing

def planes(ps, shift=(0, 0, 0)):
    """Area per (part, facing direction, plane): a flipped face lands in a different bucket."""
    out = defaultdict(float)
    for name, p in ps.items():
        for t in p["tris"]:
            a, b, c = [[v[i] + shift[i] for i in range(3)] for v in t]
            u = [b[i] - a[i] for i in range(3)]; w = [c[i] - a[i] for i in range(3)]
            n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
            length = math.sqrt(sum(x * x for x in n))
            if length < 1e-12:
                continue
            n = [x / length for x in n]
            dist = sum(n[i] * a[i] for i in range(3))
            key = (name, tuple(round(x, 2) + 0.0 for x in n), round(dist, 2) + 0.0)
            out[key] += length / 2
    return out

final, gltf = parts(sys.argv[1])
total = 0
for name, p in sorted(final.items()):
    total += len(p["tris"])
    print(f"{name:10s} tris={len(p['tris']):4d} uv={p['uv']} materials={p['materials']}")
lo, hi = bounds(final)
print("total triangles:", total)
print("bounds min", [round(x, 3) for x in lo], "max", [round(x, 3) for x in hi], "size", [round(hi[i] - lo[i], 3) for i in range(3)])
print("images:", len(gltf.get("images", [])), "textures:", len(gltf.get("textures", [])), "skins:", len(gltf.get("skins", [])), "animations:", len(gltf.get("animations", [])))

if len(sys.argv) > 2:
    ref, _ = parts(sys.argv[2])
    rlo, _ = bounds(ref)
    shift = [rlo[i] - lo[i] for i in range(3)]
    A, B = planes(final, shift), planes(ref)
    bad = [(k, round(A.get(k, 0), 4), round(B.get(k, 0), 4)) for k in set(A) | set(B) if abs(A.get(k, 0) - B.get(k, 0)) > 1e-3]
    # A plane that sits on a rounding boundary lands in the next bucket after prep's shift: the
    # same area, same part, same facing, 0.01 away. That is not a flipped face, so pair those off.
    paired = 0
    for k, a, b in list(bad):
        twin = next((r for r in bad if r is not None and r[0][:2] == k[:2] and abs(r[0][2] - k[2]) < 0.011 and r[0] != k
                     and abs((r[1] - r[2]) + (a - b)) < 1e-3), None)
        if twin and (k, a, b) in bad:
            bad.remove((k, a, b))
            bad.remove(twin)
            paired += 1
    print("shift applied by prep (glTF axes):", [round(-x, 3) for x in shift])
    print("plane buckets:", len(B), "mismatched:", len(bad), f"({paired} rounding pairs set aside)" if paired else "")
    for row in sorted(bad)[:12]:
        print("  MISMATCH", row)
    worst, compared, missing = normal_drift(final, ref, shift)
    print(f"vertex normals: {compared} corners compared, largest drift {worst:.2f} degrees, {missing} without a match")
