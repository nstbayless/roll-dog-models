#!/usr/bin/env python3
"""Build minis: uv run tools/minis/build.py [names...] [--vox 0.1] [--tris 135000] [--no-render] [--parts all] [--stl]

Writes, in models/original/:
    <name>.master    the full-resolution mesh (paint, materials, palette), lossless: print and repaint source
    <name>.ply       the slim display mesh (slim.py: dense only where shape or paint changes fast), with
    <name>.pal.npz   which paint each vertex took (palette.py) and <name>.schemes.npz its colour schemes
                     (schemes.py runs as part of the build, from the master, so scheme patterns stay crisp)
    previews/<name>.webp   front / side / back + face close-up of the full-resolution mesh
--stl also writes <name>.stl for printing (any time later: uv run tools/minis/stl.py NAME).
Without meshoptimizer in the environment (an old uv env), it falls back to the old output: a full PLY and its
.pal.npz (slim.py --stale converts those later).

--parts (experimental) picks what goes into the output: all (default, merged), base (just the base and its
rocks / grass), figure (just the model, cut flat where the base top was), or split (all three, written as
<name>, <name>_base, <name>_figure). Seams where a part merged into the base may look a little different
in the separate pieces: each is meshed on its own. Only the whole model gets a preview (or the one part built).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import pyvista as pv  # noqa: E402

from characters import CHARACTERS  # noqa: E402
from scene import Scene  # noqa: E402
from materials import write_ply, read_ply, add_painted, save_image, master_path  # noqa: E402
from palette import write_pal, pal_arrays  # noqa: E402
import slim  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "models", "original")


def render(mesh, out, head_z=27.6):
    """The preview strip; out .webp (or .png)."""
    pv.OFF_SCREEN = True
    m = mesh.rotate_x(-90)  # Z-up -> Y-up; model front (-Y) faces +Z
    pl = pv.Plotter(shape=(1, 4), window_size=(2000, 700), border=False)
    for i, v in enumerate([(0.25, 0.12, 1), (1, 0.12, -0.15), (-0.25, 0.12, -1)]):
        pl.subplot(0, i)
        pl.set_background("#2b2d35", top="#4a4e5c")
        add_painted(pl, m)
        pl.view_vector(v, viewup=(0, 1, 0)); pl.reset_camera(); pl.camera.zoom(1.3)
    pl.subplot(0, 3)
    pl.set_background("#2b2d35", top="#4a4e5c")
    add_painted(pl, m)
    pl.camera.focal_point = (0, head_z - 1.6, 0)
    pl.camera.position = (-6, head_z + 0.6, 24)
    pl.camera.up = (0, 1, 0)
    pl.camera.view_angle = 30
    save_image(pl.screenshot(return_img=True), out)
    pl.close()
    old = os.path.splitext(out)[0] + ".png"
    if out.endswith(".webp") and os.path.exists(old):
        os.remove(old)  # the old PNG preview


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--vox", type=float, default=0.1)
    ap.add_argument("--tris", type=int, default=135000)
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--parts", choices=["all", "base", "figure", "split"], default="all")
    ap.add_argument("--stl", action="store_true", help="also write <name>.stl (full resolution) for printing")
    a = ap.parse_args()
    if not slim.available():
        print("WARNING: no meshoptimizer in this environment (uv sync): writing full PLYs, no masters", flush=True)
    os.makedirs(os.path.join(ROOT, "previews"), exist_ok=True)
    for name in a.names or list(CHARACTERS):
        t = time.perf_counter()
        print(name)
        sc = Scene()
        fig = CHARACTERS[name](sc)
        head_z = fig.J["head"][2] if fig is not None else 27.6
        jobs = {"all": [("", None)], "base": [("_base", {"base"})], "figure": [("_figure", {"figure"})],
                "split": [("", None), ("_base", {"base"}), ("_figure", {"figure"})]}[a.parts]
        built, shown = [], None
        for suffix, groups in jobs:
            s_ = sc if groups is None else sc.select(groups)
            if not s_.rows:
                print(f"  no {'/'.join(groups)} parts: skipped")
                continue
            if suffix:
                print(f"  part {suffix[1:]}")
            mesh = s_.build(h=a.vox, target_tris=a.tris)
            ply = os.path.join(ROOT, name + suffix + ".ply")
            if slim.available():
                slim.master_from_mesh(ply, mesh, pal_arrays(s_))  # the slim .ply + sidecars come after schemes
                built.append(suffix)
            else:
                write_ply(ply, mesh)
                write_pal(ply, s_, mesh)  # paint palette, for colour schemes
            if a.stl:
                mesh.save(os.path.join(ROOT, name + suffix + ".stl"), binary=True)
            if shown is None or suffix == "":
                shown = ply
            b = mesh.bounds
            print(f"  {b[1]-b[0]:.1f} x {b[3]-b[2]:.1f} x {b[5]-b[4]:.1f} mm, {time.perf_counter()-t:.1f}s total")
        if built:
            slim.finish(name, built)
        if shown is not None and not a.no_render:
            src = master_path(shown) if os.path.exists(master_path(shown)) else shown  # the full mesh, not the slim one
            render(read_ply(src), os.path.join(ROOT, "previews", os.path.basename(shown)[:-4] + ".webp"), head_z)
        print(f"  done, {time.perf_counter()-t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
