"""Survey how reference and project models are built (research tool for the 2026-12-07 investigation).

Not part of the modelling framework: nothing here builds, edits or saves a model. Files are
imported or appended into an empty background session, measured and dropped.

  blender -b --factory-startup --disable-autoexec --python survey.py -- --out out.json [--mode files|blend|roots] paths...

  --mode files   one asset per model file (.fbx .glb .gltf .obj)                       (default)
  --mode blend   one asset per .blend file (every mesh object in it)
  --mode roots   one .blend holding many assets: one asset per parentless object and its children
                 (--only Collection,Collection limits which collections are read)

Per asset (every share is 0..1):
  tris, objects, dims, L              evaluated triangles, mesh objects, size, longest dimension
  src                                 polygons of the stored mesh by side count, modifiers, custom normals
  islands                             connected pieces after welding by position: count, how many are
                                      closed, how many cut into another piece, size tiers (as measure_models)
  open_len, nonmanifold               boundary and non-manifold edge length / L
  edges                               share of edge length (edges of 5 degrees or more) by dihedral angle band,
                                      share of feature edges (25+) that are concave, and that are shaded smooth
  area                                share of surface that is curved (smooth-shaded across a bend), flat and
                                      axis-aligned, flat and oblique
  density                             triangles per L^2 of surface
  uv                                  share of surface whose polygon maps to a single point (palette), to a
                                      line (gradient strip) or to an area; islands; overlap; texel spread
  materials                           each material's maps and its share of the surface
  colour                              area-weighted colours sampled from the base colour map
"""
import argparse
import colorsys
import json
import math
import os
import sys
from collections import Counter, defaultdict

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

AXIS_COS = math.cos(math.radians(10))


def import_file(path):
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext == ".fbx":
        if hasattr(bpy.ops.wm, "fbx_import"):
            bpy.ops.wm.fbx_import(filepath=path)
        else:
            bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise ValueError(f"unsupported file type: {ext}")
    return [o for o in bpy.data.objects if o not in before]


def append_blend(path, only=None):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        if only:
            dst.collections = [c for c in src.collections if c in only]
        else:
            dst.objects = list(src.objects)
    objs = []
    if only:
        for c in dst.collections:
            if c is not None:
                objs += list(c.all_objects)
    else:
        objs = [o for o in dst.objects if o is not None]
    scene = bpy.context.scene
    for o in objs:
        if o.name not in scene.collection.objects:
            scene.collection.objects.link(o)
    return objs


def clear_all():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.collections, bpy.data.node_groups):
        for b in list(coll):
            if b.users == 0:
                coll.remove(b)


# ----------------------------------------------------------------------------- materials
_pixels = {}


def image_pixels(img):
    key = img.name
    if key in _pixels:
        return _pixels[key]
    try:
        w, h = img.size
        if w == 0 or h == 0:
            _pixels[key] = None
            return None
        src = img
        if max(w, h) > 1024:
            src = img.copy()
            src.scale(min(w, 1024), min(h, 1024))
            w, h = src.size
        buf = np.empty(w * h * 4, np.float32)
        src.pixels.foreach_get(buf)
        _pixels[key] = buf.reshape(h, w, 4)
        if src is not img:
            bpy.data.images.remove(src)
    except Exception:
        _pixels[key] = None
    return _pixels[key]


def upstream_image(socket, depth=0):
    """First image texture feeding a socket, looking through mixes and maths."""
    if depth > 6 or not socket.is_linked:
        return None
    node = socket.links[0].from_node
    if node.bl_idname == "ShaderNodeTexImage":
        return node.image
    for s in node.inputs:
        img = upstream_image(s, depth + 1)
        if img is not None:
            return img
    return None


def lin2srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def material_info(mat):
    d = {"name": mat.name if mat else None, "base_tex": None, "base_size": None, "normal_tex": None, "mr_tex": None,
         "emission": 0.0, "emission_tex": None, "alpha": 1.0, "alpha_tex": False, "base": [0.8, 0.8, 0.8],
         "metallic": 0.0, "roughness": 0.5, "vertex_colour": False}
    if not mat or not mat.node_tree:
        return d, None
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
    d["vertex_colour"] = any(n.bl_idname in ("ShaderNodeVertexColor", "ShaderNodeAttribute") and any(o.is_linked for o in n.outputs) for n in nt.nodes)
    img = None
    if bsdf:
        s = bsdf.inputs.get("Base Color")
        if s is not None:
            img = upstream_image(s)
            if img is None:
                d["base"] = [round(lin2srgb(max(0.0, min(1.0, v))), 3) for v in s.default_value[:3]]
        if img is not None:
            d["base_tex"], d["base_size"] = img.name, list(img.size)
        n = upstream_image(bsdf.inputs["Normal"]) if bsdf.inputs.get("Normal") is not None else None
        d["normal_tex"] = n.name if n else None
        for k in ("Metallic", "Roughness"):
            s = bsdf.inputs.get(k)
            if s is None:
                continue
            m = upstream_image(s)
            if m is not None:
                d["mr_tex"] = m.name
            elif not s.is_linked:
                d[k.lower()] = round(float(s.default_value), 3)
        es = bsdf.inputs.get("Emission Strength")
        ec = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if es is not None and ec is not None:
            lit = ec.is_linked or max(ec.default_value[:3]) > 0.001
            strength = float(es.default_value) if not es.is_linked else 1.0
            d["emission"] = round(strength, 2) if lit else 0.0
            e = upstream_image(ec)
            d["emission_tex"] = e.name if e else None
        a = bsdf.inputs.get("Alpha")
        if a is not None:
            d["alpha_tex"] = a.is_linked
            if not a.is_linked:
                d["alpha"] = round(float(a.default_value), 3)
    return d, img


# ----------------------------------------------------------------------------- geometry
def mesh_arrays(ob, dg):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    nv, nl, npoly = len(me.vertices), len(me.loops), len(me.polygons)
    if npoly == 0:
        ev.to_mesh_clear()
        return None
    co = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get("co", co)
    M = np.array(ob.matrix_world, dtype=np.float64)
    co = co.reshape(-1, 3).astype(np.float64) @ M[:3, :3].T + M[:3, 3]
    lv = np.empty(nl, np.int32)
    me.loops.foreach_get("vertex_index", lv)
    ls = np.empty(npoly, np.int32)
    lt = np.empty(npoly, np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    sm = np.empty(npoly, bool)
    me.polygons.foreach_get("use_smooth", sm)
    mi = np.empty(npoly, np.int32)
    me.polygons.foreach_get("material_index", mi)
    cn = np.empty(nl * 3, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    try:
        Nm = np.linalg.inv(M[:3, :3]).T
    except np.linalg.LinAlgError:
        Nm = np.eye(3)
    cn = cn.reshape(-1, 3).astype(np.float64) @ Nm.T
    cn /= np.linalg.norm(cn, axis=1, keepdims=True) + 1e-12
    uv = None
    layer = me.uv_layers.active
    if layer is not None and len(layer.data) == nl:
        uv = np.empty(nl * 2, np.float32)
        layer.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2).astype(np.float64)
    vcol = None
    ca = me.color_attributes.active_color if len(me.color_attributes) else None
    if ca is not None:
        n = len(ca.data)
        buf = np.empty(n * 4, np.float32)
        ca.data.foreach_get("color", buf)
        buf = buf.reshape(-1, 4)[:, :3]
        vcol = [float(buf.min()), float(buf.mean()), float((buf.min(axis=1) < 0.98).mean())]
    me.calc_loop_triangles()
    nt = len(me.loop_triangles)
    tl = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get("loops", tl)
    tp = np.empty(nt, np.int32)
    me.loop_triangles.foreach_get("polygon_index", tp)
    flipped = np.linalg.det(M[:3, :3]) < 0
    mats = [s.material for s in ob.material_slots] or [None]
    out = dict(co=co, lv=lv, ls=ls, lt=lt, sm=sm, mi=mi, cn=cn, uv=uv, tl=tl.reshape(-1, 3), tp=tp, mats=mats, flipped=flipped, vcol=vcol)
    ev.to_mesh_clear()
    return out


def stored_topology(objs):
    c = Counter()
    mods = Counter()
    custom = False
    sharp = 0
    for o in objs:
        me = o.data
        for p in me.polygons:
            c["tri" if p.loop_total == 3 else "quad" if p.loop_total == 4 else "ngon"] += 1
        for m in o.modifiers:
            mods[m.type if m.type != "NODES" else f"NODES:{m.node_group.name if m.node_group else ''}"] += 1
        custom = custom or bool(getattr(me, "has_custom_normals", False))
        attr = me.attributes.get("sharp_edge")
        if attr is not None:
            buf = np.empty(len(me.edges), bool)
            attr.data.foreach_get("value", buf)
            sharp += int(buf.sum())
    total = sum(c.values()) or 1
    return {"polys": sum(c.values()), "tri": round(c["tri"] / total, 3), "quad": round(c["quad"] / total, 3),
            "ngon": round(c["ngon"] / total, 3), "modifiers": dict(mods), "custom_normals": custom, "sharp_edges": sharp,
            "uv_layers": max((len(o.data.uv_layers) for o in objs), default=0),
            "colour_attrs": max((len(o.data.color_attributes) for o in objs), default=0)}


class UF:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, a):
        p = self.p
        while p[a] != a:
            p[a] = p[p[a]]
            a = p[a]
        return a

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[b] = a


def measure(objs, heavy_limit=250000):
    meshes = [o for o in objs if o.type == "MESH" and o.data and len(o.data.polygons)]
    if not meshes:
        return None
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in meshes:
        a = mesh_arrays(o, dg)
        if a is not None:
            parts.append(a)
    if not parts:
        return None
    res = {"objects": len(meshes), "src": stored_topology(meshes)}

    # ---- concatenate
    voff = loff = poff = 0
    co, lv, ls, lt, sm, cn, tl, tp, pmat = [], [], [], [], [], [], [], [], []
    uv_parts, has_uv, uvok_parts, vcols = [], False, [], []
    mat_list, mat_index = [], {}
    for a in parts:
        co.append(a["co"])
        lv.append(a["lv"] + voff)
        ls.append(a["ls"] + loff)
        lt.append(a["lt"])
        sm.append(a["sm"])
        cn.append(a["cn"])
        tl.append(a["tl"] + loff)
        tp.append(a["tp"] + poff)
        if a["uv"] is None:
            uv_parts.append(np.zeros((len(a["lv"]), 2)))
            uvok_parts.append(np.zeros(len(a["ls"]), bool))
        else:
            has_uv = True
            uv_parts.append(a["uv"])
            uvok_parts.append(np.ones(len(a["ls"]), bool))
        if a["vcol"] is not None:
            vcols.append(a["vcol"])
        ids = []
        for m in a["mats"]:
            key = m.name if m else None
            if key not in mat_index:
                mat_index[key] = len(mat_list)
                mat_list.append(m)
            ids.append(mat_index[key])
        ids = np.array(ids, np.int32)
        pmat.append(ids[np.clip(a["mi"], 0, len(ids) - 1)])
        voff += len(a["co"])
        loff += len(a["lv"])
        poff += len(a["ls"])
    co = np.concatenate(co)
    lv = np.concatenate(lv)
    ls = np.concatenate(ls)
    lt = np.concatenate(lt)
    sm = np.concatenate(sm)
    cn = np.concatenate(cn)
    tl = np.concatenate(tl)
    tp = np.concatenate(tp)
    uv = np.concatenate(uv_parts)
    uvok = np.concatenate(uvok_parts)
    if vcols:
        res["vertex_colour"] = {"min": round(min(v[0] for v in vcols), 3), "mean": round(sum(v[1] for v in vcols) / len(vcols), 3),
                                "tinted_share": round(sum(v[2] for v in vcols) / len(vcols), 3)}
    pmat = np.concatenate(pmat)
    nl, npoly = len(lv), len(ls)

    lo, hi = co.min(axis=0), co.max(axis=0)
    dims = hi - lo
    L = float(dims.max()) or 1.0
    res["dims"] = [round(float(x), 4) for x in dims]
    res["L"] = round(L, 4)
    ntri = len(tl)
    res["tris"] = int(ntri)

    # ---- triangles, polygon normals / areas / centres
    P = co[lv]                                   # per-loop position
    t0, t1, t2 = P[tl[:, 0]], P[tl[:, 1]], P[tl[:, 2]]
    tn = np.cross(t1 - t0, t2 - t0)
    ta = np.linalg.norm(tn, axis=1) / 2
    pn = np.zeros((npoly, 3))
    np.add.at(pn, tp, tn)
    pa = np.zeros(npoly)
    np.add.at(pa, tp, ta)
    pc = np.zeros((npoly, 3))
    np.add.at(pc, tp, (t0 + t1 + t2) / 3 * ta[:, None])
    pc /= np.maximum(pa, 1e-20)[:, None]
    pn /= np.linalg.norm(pn, axis=1, keepdims=True) + 1e-20
    area = float(pa.sum()) or 1e-12
    res["area_L2"] = round(area / (L * L), 3)
    res["density"] = round(ntri / (area / (L * L)), 1)
    res["smooth_faces"] = round(float(sm.sum()) / npoly, 3)
    if ntri > heavy_limit:
        res["heavy"] = True

    # ---- weld by position, build edges
    tol = L * 2e-5
    q = np.round(co / tol).astype(np.int64)
    _, wid = np.unique(q, axis=0, return_inverse=True)
    wid = wid.reshape(-1)
    nw = int(wid.max()) + 1
    lw = wid[lv]                                  # welded vertex per loop
    pol = np.repeat(np.arange(npoly), lt)         # polygon of each loop (loops are stored per polygon, in order)
    contiguous = bool(np.all(ls[1:] == ls[:-1] + lt[:-1])) and ls[0] == 0
    if not contiguous:
        order = np.argsort(ls)
        pol = np.empty(nl, np.int64)
        for i in order:
            pol[ls[i]:ls[i] + lt[i]] = i
    nxt = np.arange(nl) + 1
    nxt[ls + lt - 1] = ls
    a, b = lw, lw[nxt]
    keep = a != b
    ea = np.minimum(a, b).astype(np.int64)
    eb = np.maximum(a, b).astype(np.int64)
    key = ea * nw + eb
    idx = np.nonzero(keep)[0]
    order = idx[np.argsort(key[idx], kind="stable")]
    ks = key[order]
    start = np.nonzero(np.concatenate(([True], ks[1:] != ks[:-1])))[0]
    count = np.diff(np.concatenate((start, [len(ks)])))
    elen_all = np.linalg.norm(P[order[start]] - P[nxt[order[start]]], axis=1)

    two = count == 2
    l1 = order[start[two]]
    l2 = order[start[two] + 1]
    p1, p2 = pol[l1], pol[l2]
    elen = elen_all[two]
    dot = np.clip(np.einsum("ij,ij->i", pn[p1], pn[p2]), -1, 1)
    ang = np.degrees(np.arccos(dot))
    concave = np.einsum("ij,ij->i", pc[p2] - pc[p1], pn[p1]) > 1e-7 * L
    same_dir = lw[l1] == lw[l2]
    # corner normals at the two ends of the edge, in each face
    n1a, n1b = cn[l1], cn[nxt[l1]]
    n2a = np.where(same_dir[:, None], cn[l2], cn[nxt[l2]])
    n2b = np.where(same_dir[:, None], cn[nxt[l2]], cn[l2])
    sm_edge = (np.einsum("ij,ij->i", n1a, n2a) > 0.9995) & (np.einsum("ij,ij->i", n1b, n2b) > 0.9995)

    bands = {"curve_5_25": (5, 25), "soft_25_50": (25, 50), "firm_50_75": (50, 75), "hard_75_plus": (75, 181)}
    nonflat = ang >= 5
    tot = float(elen[nonflat].sum()) or 1e-12
    feat = ang >= 25
    ftot = float(elen[feat].sum()) or 1e-12
    res["edges"] = {k: round(float(elen[(ang >= lo_) & (ang < hi_)].sum()) / tot, 3) for k, (lo_, hi_) in bands.items()}
    res["edges"]["feature_len_L"] = round(ftot / L, 2)
    res["edges"]["feature_concave"] = round(float(elen[feat & concave].sum()) / ftot, 3)
    res["edges"]["feature_smooth_shaded"] = round(float(elen[feat & sm_edge].sum()) / ftot, 3)
    right = (ang >= 80) & (ang <= 100)
    res["edges"]["right_angle_of_features"] = round(float(elen[right].sum()) / ftot, 3)
    res["open_len_L"] = round(float(elen_all[count == 1].sum()) / L, 2)
    res["nonmanifold_len_L"] = round(float(elen_all[count > 2].sum()) / L, 2)

    # ---- surface character
    curved = np.zeros(npoly, bool)
    bend = sm_edge & (ang >= 2.0) & (ang < 60)
    curved[p1[bend]] = True
    curved[p2[bend]] = True
    axis = np.abs(pn).max(axis=1) > AXIS_COS
    res["area"] = {"curved": round(float(pa[curved].sum()) / area, 3),
                   "flat_axis": round(float(pa[~curved & axis].sum()) / area, 3),
                   "flat_oblique": round(float(pa[~curved & ~axis].sum()) / area, 3)}

    # ---- islands (pieces joined through shared edges)
    uf = UF(npoly)
    grp = np.repeat(np.arange(len(start)), count)
    first = pol[order[start]][grp]
    others = pol[order]
    for x, y in zip(first.tolist(), others.tolist()):
        if x != y:
            uf.union(x, y)
    root = np.array([uf.find(i) for i in range(npoly)])
    _, isl = np.unique(root, return_inverse=True)
    nisl = int(isl.max()) + 1
    open_isl = np.zeros(nisl, bool)
    open_isl[isl[pol[order[start[count == 1]]]]] = True
    lo_i = np.full((nisl, 3), np.inf)
    hi_i = np.full((nisl, 3), -np.inf)
    np.minimum.at(lo_i, isl[pol], P)
    np.maximum.at(hi_i, isl[pol], P)
    ext = np.sort(hi_i - lo_i, axis=1)
    size = ext[:, 2] / L
    tri_isl = np.bincount(isl[tp], minlength=nisl)
    res["islands"] = {"count": nisl, "closed": int((~open_isl).sum()),
                      "tiers": [int((size > 0.5).sum()), int(((size >= 0.15) & (size <= 0.5)).sum()), int((size < 0.15).sum())],
                      "largest_tri_share": round(float(tri_isl.max()) / ntri, 3)}
    # where the triangles are spent: on the big forms or on the small parts
    tier_of = np.where(size > 0.5, 0, np.where(size >= 0.15, 1, 2))
    res["islands"]["tier_tri_share"] = [round(float(tri_isl[tier_of == k].sum()) / ntri, 3) for k in range(3)]
    area_isl = np.bincount(isl, weights=pa, minlength=nisl)
    res["islands"]["tier_area_share"] = [round(float(area_isl[tier_of == k].sum()) / area, 3) for k in range(3)]
    # the main body: the piece with the most surface
    main = int(np.argmax(area_isl))
    mp = isl == main
    res["main_body"] = {"tris": int(tri_isl[main]), "tri_share": round(float(tri_isl[main]) / ntri, 3),
                        "area_share": round(float(area_isl[main]) / area, 3), "size_L": round(float(size[main]), 3),
                        "closed": bool(not open_isl[main]),
                        "curved": round(float(pa[mp & curved].sum()) / max(float(pa[mp].sum()), 1e-20), 3),
                        "flat_axis": round(float(pa[mp & ~curved & axis].sum()) / max(float(pa[mp].sum()), 1e-20), 3)}
    # outline: how much of its bounding rectangle the model fills from three sides, and how notched it is
    if ntri <= 400000:
        sil = {}
        rng = np.random.default_rng(2)
        n_s = np.maximum(1, np.round(ta / max(area, 1e-20) * 600000)).astype(np.int64)
        rep = np.repeat(np.arange(ntri), n_s)
        r1, r2 = rng.random(len(rep)), rng.random(len(rep))
        sq = np.sqrt(r1)
        pts = (1 - sq)[:, None] * t0[rep] + (sq * (1 - r2))[:, None] * t1[rep] + (sq * r2)[:, None] * t2[rep]
        for label, (i, j) in (("front", (0, 2)), ("side", (1, 2)), ("top", (0, 1))):
            w, h = dims[i], dims[j]
            if w <= 0 or h <= 0:
                continue
            res_px = 200
            nx = max(8, int(round(res_px * w / max(w, h))))
            ny = max(8, int(round(res_px * h / max(w, h))))
            gx = np.clip(((pts[:, i] - lo[i]) / w * nx).astype(np.int64), 0, nx - 1)
            gy = np.clip(((pts[:, j] - lo[j]) / h * ny).astype(np.int64), 0, ny - 1)
            grid = np.zeros((nx, ny), bool)
            grid[gx, gy] = True
            fill = float(grid.mean())
            cells = np.argwhere(grid).astype(np.float64)
            hull = convex_hull(cells)
            ha = polygon_area(hull) + len(hull) * 0.5
            sil[label] = {"fill": round(fill, 3), "solidity": round(min(1.0, float(grid.sum()) / max(ha, 1.0)), 3)}
        res["silhouette"] = sil

    # ---- which pieces cut into other pieces
    if nisl > 1 and nisl <= 400 and ntri <= 80000:
        trees = []
        for i in range(nisl):
            sel = np.nonzero(isl[tp] == i)[0]
            verts = np.concatenate((t0[sel], t1[sel], t2[sel]))
            n = len(sel)
            polys = [(j, j + n, j + 2 * n) for j in range(n)]
            trees.append(BVHTree.FromPolygons(verts.tolist(), polys, epsilon=0.0))
        touch = np.zeros(nisl, bool)
        pairs = 0
        pad = L * 1e-4
        for i in range(nisl):
            for j in range(i + 1, nisl):
                if np.any(lo_i[i] > hi_i[j] + pad) or np.any(lo_i[j] > hi_i[i] + pad):
                    continue
                if trees[i].overlap(trees[j]):
                    touch[i] = touch[j] = True
                    pairs += 1
        res["islands"]["cutting_into_another"] = int(touch.sum())
        res["islands"]["cut_pairs"] = pairs
        res["islands"]["free"] = int((~touch).sum())

    # ---- UVs
    if has_uv:
        umin = np.full(npoly, np.inf); umax = np.full(npoly, -np.inf)
        vmin = np.full(npoly, np.inf); vmax = np.full(npoly, -np.inf)
        np.minimum.at(umin, pol, uv[:, 0]); np.maximum.at(umax, pol, uv[:, 0])
        np.minimum.at(vmin, pol, uv[:, 1]); np.maximum.at(vmax, pol, uv[:, 1])
        du, dv = umax - umin, vmax - vmin
        eps = 2e-4
        point = uvok & (du < eps) & (dv < eps)
        line = uvok & ~point & ((du < eps) | (dv < eps))
        u0, u1, u2 = uv[tl[:, 0]], uv[tl[:, 1]], uv[tl[:, 2]]
        tuv = np.abs((u1[:, 0] - u0[:, 0]) * (u2[:, 1] - u0[:, 1]) - (u2[:, 0] - u0[:, 0]) * (u1[:, 1] - u0[:, 1])) / 2
        puv = np.zeros(npoly)
        np.add.at(puv, tp, tuv)
        mapped = uvok & ~point & ~line & (puv > 1e-10)
        d = {"none": round(float(pa[~uvok].sum()) / area, 3), "point": round(float(pa[point].sum()) / area, 3), "line": round(float(pa[line].sum()) / area, 3),
             "area": round(float(pa[mapped].sum()) / area, 3),
             "bounds": [round(float(uv[uvok[pol], 0].min()), 3), round(float(uv[uvok[pol], 1].min()), 3), round(float(uv[uvok[pol], 0].max()), 3), round(float(uv[uvok[pol], 1].max()), 3)],
             "outside_01": round(float(((uv[uvok[pol]] < -1e-4) | (uv[uvok[pol]] > 1 + 1e-4)).any(axis=1).mean()), 3),
             "total_uv_area": round(float(puv.sum()), 4)}
        if mapped.any():
            ratio = np.sqrt(puv[mapped] / np.maximum(pa[mapped], 1e-20)) * L
            w = pa[mapped]
            mean = float((ratio * w).sum() / w.sum())
            sd = math.sqrt(float((((ratio - mean) ** 2) * w).sum() / w.sum()))
            d["texel_spread"] = round(sd / mean, 3) if mean else 0.0
            # seams and UV islands among mapped polygons
            ua1, ub1 = uv[l1], uv[nxt[l1]]
            ua2 = np.where(same_dir[:, None], uv[l2], uv[nxt[l2]])
            ub2 = np.where(same_dir[:, None], uv[nxt[l2]], uv[l2])
            joined = (np.abs(ua1 - ua2).max(axis=1) < 1e-4) & (np.abs(ub1 - ub2).max(axis=1) < 1e-4)
            both = mapped[p1] & mapped[p2]
            uf2 = UF(npoly)
            for x, y in zip(p1[both & joined].tolist(), p2[both & joined].tolist()):
                uf2.union(x, y)
            roots = {uf2.find(i) for i in np.nonzero(mapped)[0].tolist()}
            d["islands"] = len(roots)
            d["seam_share"] = round(float(elen[both & ~joined].sum()) / (float(elen[both].sum()) or 1e-12), 3)
            # overlap: sample UV triangles on a 256 grid, 8 samples a cell
            if ntri <= 120000:
                tm = mapped[tp] & (tuv > 0)
                n_s = np.maximum(1, np.round(tuv[tm] * 256 * 256 * 8)).astype(np.int64)
                n_s = np.minimum(n_s, 4000)
                rep = np.repeat(np.nonzero(tm)[0], n_s)
                rng = np.random.default_rng(1)
                r1, r2 = rng.random(len(rep)), rng.random(len(rep))
                s = np.sqrt(r1)
                pts = (1 - s)[:, None] * u0[rep] + (s * (1 - r2))[:, None] * u1[rep] + (s * r2)[:, None] * u2[rep]
                cell = (np.floor((pts[:, 0] % 1.0) * 256).astype(np.int64) % 256) * 256 + (np.floor((pts[:, 1] % 1.0) * 256).astype(np.int64) % 256)
                union = len(np.unique(cell)) / 65536.0
                d["coverage"] = round(union, 4)
                d["overlap"] = round(float(tuv[tm].sum()) / union, 2) if union else 0.0
        res["uv"] = d
    else:
        res["uv"] = None

    # ---- materials and colour
    mats = []
    rgb = np.zeros((npoly, 3))
    lit = np.zeros(npoly, bool)
    glass = np.zeros(npoly, bool)
    centre_uv = np.zeros((npoly, 2))
    if has_uv:
        np.add.at(centre_uv, pol, uv)
        centre_uv /= lt[:, None]
    for i, m in enumerate(mat_list):
        info, img = material_info(m)
        sel = pmat == i
        info["area"] = round(float(pa[sel].sum()) / area, 3)
        mats.append(info)
        px = image_pixels(img) if img is not None else None
        sel_uv = sel & uvok
        rgb[sel] = info["base"]
        if px is not None and sel_uv.any():
            h, w = px.shape[:2]
            x = np.floor((centre_uv[sel_uv, 0] % 1.0) * w).astype(np.int64) % w
            y = np.floor((centre_uv[sel_uv, 1] % 1.0) * h).astype(np.int64) % h
            rgb[sel_uv] = px[y, x, :3]
        lit[sel] = info["emission"] > 0.0
        glass[sel] = info["alpha"] < 0.99 or info["alpha_tex"]
    res["materials"] = mats
    hsv = np.array([colorsys.rgb_to_hsv(*np.clip(c, 0, 1)) for c in rgb]) if npoly <= 400000 else None
    col = {"emissive_area": round(float(pa[lit].sum()) / area, 3), "transparent_area": round(float(pa[glass].sum()) / area, 3)}
    if hsv is not None:
        w = pa / area
        bins = (np.clip(rgb, 0, 0.999) * 12).astype(np.int64)
        code = bins[:, 0] * 144 + bins[:, 1] * 12 + bins[:, 2]
        share = np.bincount(code, weights=w, minlength=1728)
        sums = np.zeros((1728, 3))
        np.add.at(sums, code, rgb * w[:, None])
        top = np.argsort(share)[::-1]
        swatches = []
        run = 0.0
        n90 = 0
        for c in top:
            if share[c] <= 0:
                break
            mean = sums[c] / share[c]
            if len(swatches) < 10:
                swatches.append(["#%02x%02x%02x" % tuple(int(round(v * 255)) for v in np.clip(mean, 0, 1)), round(float(share[c]), 3)])
            if run < 0.9:
                n90 += 1
            run += share[c]
        col["swatches"] = swatches
        col["colours_for_90pct"] = n90
        sat, val, hue = hsv[:, 1], hsv[:, 2], hsv[:, 0]
        col["mean_sat"] = round(float((sat * w).sum()), 3)
        col["mean_val"] = round(float((val * w).sum()), 3)
        col["val_p10_p90"] = [round(float(v), 3) for v in weighted_q(val, w, (0.1, 0.9))]
        chroma = sat > 0.25
        col["neutral_area"] = round(float(w[~chroma].sum()), 3)
        sect = np.bincount((hue[chroma] * 12).astype(np.int64) % 12, weights=w[chroma], minlength=12)
        col["hue_families"] = int((sect > 0.03).sum())
        col["hue_sectors"] = [round(float(v), 3) for v in sect]
    res["colour"] = col
    return res


def convex_hull(points):
    pts = sorted(map(tuple, points))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def polygon_area(poly):
    a = 0.0
    for k in range(len(poly)):
        x0, y0 = poly[k]
        x1, y1 = poly[(k + 1) % len(poly)]
        a += x0 * y1 - x1 * y0
    return abs(a) / 2


def weighted_q(values, weights, qs):
    order = np.argsort(values)
    v, w = values[order], weights[order]
    c = np.cumsum(w) / w.sum()
    return [v[min(len(v) - 1, int(np.searchsorted(c, q)))] for q in qs]


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(prog="survey")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", default="files", choices=("files", "blend", "roots"))
    ap.add_argument("--only", default="")
    ap.add_argument("paths", nargs="+")
    args = ap.parse_args(argv)
    clear_all()
    report, failed = {}, {}
    for path in args.paths:
        name = os.path.basename(path)
        try:
            if args.mode == "files":
                objs = import_file(path)
                r = measure(objs)
                if r:
                    report[name] = r
            elif args.mode == "blend":
                objs = append_blend(path)
                r = measure(objs)
                if r:
                    report[name] = r
            else:
                only = [s for s in args.only.split(",") if s]
                if args.only.startswith("@"):
                    only = [l.strip() for l in open(args.only[1:], encoding="utf-8") if l.strip()]
                objs = append_blend(path, only or None)
                kids = defaultdict(list)
                for o in objs:
                    if o.parent is not None:
                        kids[o.parent.name].append(o)

                def family(o):
                    out = [o]
                    for k in kids.get(o.name, []):
                        out += family(k)
                    return out

                for o in objs:
                    if o.parent is None and o.type == "MESH":
                        group = family(o)
                        col = o.users_collection[0].name if o.users_collection else ""
                        try:
                            r = measure(group)
                        except Exception as exc:
                            failed[o.name] = repr(exc)
                            continue
                        if r:
                            r["collection"] = col
                            report[o.name] = r
        except Exception as exc:
            import traceback
            failed[name] = traceback.format_exc()[-600:]
        if args.mode != "roots":
            clear_all()
            _pixels.clear()
    with open(args.out, "w") as fh:
        json.dump({"models": report, "failed": failed}, fh, indent=1)
    print(f"[survey] {len(report)} measured, {len(failed)} failed -> {args.out}")


if __name__ == "__main__":
    main()
