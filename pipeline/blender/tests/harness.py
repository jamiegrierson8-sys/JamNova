"""Shared by the toolkit tests. Each test file runs inside background Blender:

    Blender -b --factory-startup --python-exit-code 1 --python pipeline/blender/tests/test_<name>.py [-- --out DIR]

`python3 pipeline/blender/tests/run.py` runs them all. A test asserts geometric facts (closed,
facing outwards, a volume, a count, a position), not appearances. With `--out DIR` a test also
saves its test pieces as a .blend there, to be looked at in the viewport; nothing is written
otherwise. Test pieces are made here from nothing or from CC0 geometry, never from a paid pack.
"""
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLKIT = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(TOOLKIT))
if TOOLKIT not in sys.path:
    sys.path.insert(0, TOOLKIT)


def out_dir():
    """The folder given with `-- --out DIR`, made if missing; None when the test should write nothing."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--out" not in argv:
        return None
    path = os.path.abspath(argv[argv.index("--out") + 1])
    os.makedirs(path, exist_ok=True)
    return path


class Run:
    """Counts checks and fails the Blender process if any did not hold."""

    def __init__(self, name):
        self.name, self.passed, self.failed = name, 0, []
        print(f"[{name}] start", flush=True)

    def section(self, title):
        print(f"[{self.name}] -- {title}", flush=True)

    def check(self, label, ok, detail=""):
        if ok:
            self.passed += 1
        else:
            self.failed.append(label)
            print(f"[{self.name}] FAIL {label} {detail}", flush=True)
        return ok

    def near(self, label, got, want, tol=1e-4):
        return self.check(label, got is not None and abs(got - want) <= tol, f"(got {got}, want {want} within {tol})")

    def between(self, label, got, lo, hi):
        return self.check(label, got is not None and lo <= got <= hi, f"(got {got}, want {lo} to {hi})")

    def equal(self, label, got, want):
        return self.check(label, got == want, f"(got {got!r}, want {want!r})")

    def sound(self, label, surface):
        """The usual closing check on a surface: closed, outward, nothing stray."""
        state = surface.check()
        return self.check(f"{label}: sound", state["sound"], f"({state})")

    def done(self):
        total = self.passed + len(self.failed)
        if self.failed:
            print(f"[{self.name}] FAILED {len(self.failed)} of {total}: {', '.join(self.failed)}", flush=True)
            raise AssertionError(f"{self.name}: {len(self.failed)} checks failed")
        print(f"[{self.name}] ok: {total} checks", flush=True)


# --------------------------------------------------------------------------- comparing exports
def read_glb(path):
    """Every mesh object in a GLB: its points, normals, UVs, triangle count and placement."""
    data = open(path, "rb").read()
    length = struct.unpack_from("<I", data, 8)[0]
    offset, chunks = 12, {}
    while offset < length:
        size, kind = struct.unpack_from("<I4s", data, offset)
        chunks[kind] = data[offset + 8: offset + 8 + size]
        offset += 8 + size
    gltf, blob = json.loads(chunks[b"JSON"]), chunks[b"BIN\x00"]
    kinds = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    widths = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def accessor(index):
        a = gltf["accessors"][index]
        view = gltf["bufferViews"][a["bufferView"]]
        kind, width = np.dtype(kinds[a["componentType"]]), widths[a["type"]]
        assert view.get("byteStride") in (None, kind.itemsize * width), "interleaved data is not expected from Blender"
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(blob, dtype=kind, count=a["count"] * width, offset=start).reshape(a["count"], width)

    out = {}
    for node in gltf.get("nodes", []):
        if "mesh" not in node:
            continue
        parts = gltf["meshes"][node["mesh"]]["primitives"]
        rows = []
        for part in parts:
            attributes = part["attributes"]
            position = accessor(attributes["POSITION"])
            normal = accessor(attributes["NORMAL"]) if "NORMAL" in attributes else np.zeros_like(position)
            uv = accessor(attributes["TEXCOORD_0"]) if "TEXCOORD_0" in attributes else np.zeros((len(position), 2), np.float32)
            rows.append(np.hstack([position, normal, uv]).astype(np.float64))
        placement = [node.get(key) for key in ("translation", "rotation", "scale")]
        out[node["name"]] = {"rows": np.vstack(rows), "parts": len(parts),
                             "triangles": sum(len(accessor(part["indices"])) // 3 for part in parts), "placement": placement}
    return out


_MIX = np.random.default_rng(7).uniform(-1.0, 1.0, (8, 16))      # fixed blends of the eight columns


def compare(built, stored, tolerance=1e-4, normals=True):
    """None if two exports hold the same objects with the same geometry, else what differs.
    `normals=False` leaves the normals out of the comparison.

    The order of points in a mesh is not the same from one run to the next (the builds walk
    sets), so rows are not compared one by one. Each column is sorted and compared, and so are
    sixteen fixed blends of the columns: two meshes that agree in all of those hold the same
    points with the same normals and UVs, in whatever order."""
    if sorted(built) != sorted(stored):
        return f"different objects: only built {sorted(set(built) - set(stored))[:4]}, only stored {sorted(set(stored) - set(built))[:4]}"
    for name in built:
        a, b = built[name], stored[name]
        if (a["triangles"], a["parts"], a["rows"].shape) != (b["triangles"], b["parts"], b["rows"].shape):
            return (f"{name}: {a['triangles']} triangles and {len(a['rows'])} points built, "
                    f"{b['triangles']} and {len(b['rows'])} stored")
        pa, pb = [[v for part in o["placement"] for v in (part or [])] for o in (a, b)]
        if len(pa) != len(pb) or any(abs(x - y) > tolerance for x, y in zip(pa, pb)):
            return f"{name}: placed differently"
        ra, rb = a["rows"], b["rows"]
        if not len(ra):
            continue
        if not normals:
            ra, rb = ra.copy(), rb.copy()
            ra[:, 3:6] = rb[:, 3:6] = 0.0
        gaps = np.abs(np.sort(ra, axis=0) - np.sort(rb, axis=0)).max(axis=0)
        off = [f"{what} by up to {gaps[cols].max():.4f}" for what, cols in (("points", slice(0, 3)), ("normals", slice(3, 6)), ("UVs", slice(6, 8)))
               if gaps[cols].max() > tolerance]
        if off:
            return f"{name}: differs in " + ", ".join(off)
        blend = np.abs(np.sort(ra @ _MIX, axis=0) - np.sort(rb @ _MIX, axis=0)).max()
        if blend > tolerance * 8:
            return f"{name}: the same values, differently combined (by up to {blend:.4f})"
    return None
