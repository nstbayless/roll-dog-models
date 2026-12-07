#!/usr/bin/env python3
"""Build minis: uv run tools/minis/build.py [names...] [--vox 0.1] [--tris 135000] [--no-render] [--parts all]

Writes models/original/<name>.ply (vertex colours + materials) + .stl (print), <name>.pal.npz (which paint each
vertex took: see palette.py; colour schemes recolour with it), and
models/original/previews/<name>.png (front / side / back + face close-up).

--parts (experimental) picks what goes into the output: all (default, merged), base (just the base and its
rocks / grass), figure (just the model, cut flat where the base top was), or split (all three, written as
<name>, <name>_base, <name>_figure). Seams where a part merged into the base may look a little different
in the separate pieces: each is meshed on its own.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import pyvista as pv  # noqa: E402

from characters import CHARACTERS  # noqa: E402
from scene import Scene  # noqa: E402
from materials import write_ply, add_painted  # noqa: E402
from palette import write_pal  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "models", "original")


def render(mesh, out, head_z=27.6):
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
    pl.screenshot(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--vox", type=float, default=0.1)
    ap.add_argument("--tris", type=int, default=135000)
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--parts", choices=["all", "base", "figure", "split"], default="all")
    a = ap.parse_args()
    os.makedirs(os.path.join(ROOT, "previews"), exist_ok=True)
    for name in a.names or list(CHARACTERS):
        t = time.perf_counter()
        print(name)
        sc = Scene()
        fig = CHARACTERS[name](sc)
        head_z = fig.J["head"][2] if fig is not None else 27.6
        jobs = {"all": [("", None)], "base": [("_base", {"base"})], "figure": [("_figure", {"figure"})],
                "split": [("", None), ("_base", {"base"}), ("_figure", {"figure"})]}[a.parts]
        for suffix, groups in jobs:
            s_ = sc if groups is None else sc.select(groups)
            if not s_.rows:
                print(f"  no {'/'.join(groups)} parts: skipped")
                continue
            if suffix:
                print(f"  part {suffix[1:]}")
            mesh = s_.build(h=a.vox, target_tris=a.tris)
            write_ply(os.path.join(ROOT, name + suffix + ".ply"), mesh)
            write_pal(os.path.join(ROOT, name + suffix + ".ply"), s_, mesh)  # paint palette, for colour schemes
            mesh.save(os.path.join(ROOT, name + suffix + ".stl"), binary=True)
            if not a.no_render:
                render(mesh, os.path.join(ROOT, "previews", name + suffix + ".png"), head_z)
            b = mesh.bounds
            print(f"  {b[1]-b[0]:.1f} x {b[3]-b[2]:.1f} x {b[5]-b[4]:.1f} mm, {time.perf_counter()-t:.1f}s total")


if __name__ == "__main__":
    main()
