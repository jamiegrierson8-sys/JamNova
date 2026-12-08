"""Build, paint and picture single desks while working on them (the runner the C72 builders used).

    Blender -b --factory-startup --python pipeline/blender/builds/desk_v3_run.py -- 1 [7 ...] [--source] [--fast] [--close] [--inspect]

--source pictures the unpainted parts in studio light and stops; --fast paints at half size with
8 samples (speckle and stair-steps in a fast picture are not paint faults); --close adds three
close views of the equipment; --inspect prints `jamnova_inspect`'s report, and again without the
glass. Pictures go to assets/generated/desk-tiers-v3-run/tNN*.png (git-ignored). It overwrites
the desk's textures and raw export; the whole collection is rebuilt by `desk_v3_collect.py`.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import desk_tiers_v3 as D        # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
flags = [a for a in args if a.startswith("--")]
out = os.path.join(D.common.ROOT, "assets", "generated", "desk-tiers-v3-run")
os.makedirs(out, exist_ok=True)
for n in [int(a) for a in args if not a.startswith("--")]:
    t = time.time()
    tris = D.build(n)
    print(f"T{n}: source {tris} triangles, {len(D.objects(n))} parts, {time.time() - t:.0f}s", flush=True)
    if "--source" in flags:
        D.look(n, f"{out}/t{n:02d}-source.png", source=True, light="STUDIO", glass=0.0)
        continue
    fast = "--fast" in flags
    obs = D.finish(n, size=1024 if fast else 2048, out=1024, samples=8 if fast else 32)
    print(f"T{n}: final " + ", ".join(f"{o.name} {D.triangles([o])}" for o in obs) + f", {time.time() - t:.0f}s", flush=True)
    D.look(n, f"{out}/t{n:02d}.png")
    D.look(n, f"{out}/t{n:02d}-studio.png", light="STUDIO", views=D.VIEWS[:3])
    if "--close" in flags:
        D.look(n, f"{out}/t{n:02d}-close.png", views=[("gear, left", (-0.5, -1.2, 0.9)), ("gear, right", (0.6, -1.1, 0.8)), ("keys", (0.0, -0.6, 1.4))], radius=2.2, centre=(0.0, -0.2, D.TOP + 0.7))
    if "--inspect" in flags:
        import jamnova_inspect as ji
        r = ji.inspect(obs)
        print(ji.text(r, D.slug(n)), flush=True)
        main = [o for o in obs if "GlassPane" not in o.name]
        if len(main) != len(obs):
            print("without glass:", ji.text(ji.inspect(main), D.slug(n)), flush=True)
    print(D.export(n), flush=True)
