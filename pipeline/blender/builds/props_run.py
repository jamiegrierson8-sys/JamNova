"""Build, paint and picture single assets of the creator-house run while working on them.

    Blender -b --factory-startup --python pipeline/blender/builds/props_run.py -- oven_t01 [more ...] [--source] [--fast] [--open] [--cut] [--inspect] [--studio] [--export] [--with]

--source pictures the unpainted parts in studio light and stops; --fast paints at half size with
8 samples (speckle and stair-steps in a fast picture are not paint faults); --open adds a sheet
with moving parts in their open pose; --studio adds a sheet in studio light; --inspect prints
`jamnova_inspect`'s report and writes the one-sided picture; --export writes the raw GLB and the
manifest; --cut adds a cuttable's sheets (whole, pieces in place, pieces apart); --with adds a sheet
of the asset beside the approved assets it is used with (the module's `WITH`). Pictures go to assets/generated/props-run/<slug>*.png (git-ignored).
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import props_v1 as H        # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
flags = [a for a in args if a.startswith("--")]
os.makedirs(H.RUN, exist_ok=True)
for name in [a for a in args if not a.startswith("--")]:
    t = time.time()
    mod = H.module(name)
    out = os.path.join(H.RUN, mod.SLUG)
    tris = H.build(mod)
    print(f"{mod.SLUG}: source {tris} triangles, {len(H.objects(mod))} parts, {time.time() - t:.0f}s", flush=True)
    if "--source" in flags:
        H.look(mod, f"{out}-source.png", source=True, light="STUDIO", glass_alpha=0.0)
        continue
    fast = "--fast" in flags
    size = getattr(mod, "PAINT", 2 * getattr(mod, "TEXTURE", 1024))
    obs = H.finish(mod, size=size // 2 if fast else size, out=min(getattr(mod, "TEXTURE", 1024), size // 2 if fast else size), samples=8 if fast else 32)
    print(f"{mod.SLUG}: final " + ", ".join(f"{o.name} {H.triangles([o])}" for o in obs) + f", {time.time() - t:.0f}s", flush=True)
    H.look(mod, f"{out}.png")
    if "--studio" in flags:
        H.look(mod, f"{out}-studio.png", light="STUDIO")
    if "--open" in flags:
        H.look(mod, f"{out}-open.png", opened=True)
    if "--cut" in flags:                                        # a cuttable: the whole beside its pieces in place, then the pieces apart
        v = [("front", (-0.5, -1.3, 0.7)), ("right", (1.2, -0.9, 0.6)), ("above", (0.1, -0.5, 1.6))]
        H.look(mod, f"{out}-whole.png", views=v, only=[mod.PREFIX], size=420)
        H.look(mod, f"{out}-pieces.png", views=v, only=[mod.PREFIX + "_P*"], size=420)
        H.look(mod, f"{out}-apart.png", views=[("apart, front", (-0.35, -1.3, 0.6)), ("apart, back", (0.5, 1.3, 0.6)), ("apart, above", (0.0, -0.3, 1.6))], only=[mod.PREFIX + "_P*"], opened=True, size=640)
    if "--inspect" in flags:
        import jamnova_inspect as ji
        if any(o.name.startswith(mod.PREFIX + "_P") for o in obs) and hasattr(mod, "CUT"):   # a cuttable: whole and pieces lie in one place, so each is inspected alone
            for label, some in (("whole", [o for o in obs if not o.name.startswith(mod.PREFIX + "_P")]), ("pieces", [o for o in obs if o.name.startswith(mod.PREFIX + "_P")])):
                r = ji.inspect(some, texture=getattr(mod, "TEXTURE", 1024))
                print(label + ": " + ji.text(r, mod.SLUG), flush=True)
            obs = [o for o in obs if o.name.startswith(mod.PREFIX + "_P")]
        else:
            r, text = H.inspect(mod)
            print(text, flush=True)
        try:
            ji.picture(obs, f"{out}-one-sided.png")
        except Exception as e:                                  # the picture is a help, never a reason to stop
            print("one-sided picture:", e, flush=True)
    if "--export" in flags or "--inspect" in flags:
        print(H.export(mod), flush=True)
    if "--with" in flags:                                       # last: it brings other assets into the scene
        H.look_with(mod, f"{out}-with.png")
