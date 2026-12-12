#!/usr/bin/env python3
"""Contact sheets of the built minis: cast (full figures), faces and hands.
Usage: uv run tools/minis/sheets.py   (reads models/original/*.ply, writes models/original/previews/)"""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np  # noqa: E402
import pyvista as pv  # noqa: E402

from characters import CHARACTERS  # noqa: E402
from scene import Scene  # noqa: E402
from materials import read_ply, add_painted, save_image  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "models", "original")
pv.OFF_SCREEN = True
BG = dict(color="#2b2d35", top="#4a4e5c")


def yup(p):  # model (Z-up, front -Y) -> render frame (Y-up, front +Z)
    return np.array([p[0], p[2], -p[1]])


def add(pl, mesh, label=None):
    pl.set_background(**BG)
    add_painted(pl, mesh)
    if label:
        pl.add_text(label, position="upper_left", font_size=10, color="white")


def main():
    """Args: [names...] [--prefix P] [--cols N]; defaults to the whole cast."""
    a = sys.argv[1:]
    prefix, cols = "", 4
    if "--prefix" in a:
        i = a.index("--prefix"); prefix = a[i + 1]; del a[i:i + 2]
    if "--cols" in a:
        i = a.index("--cols"); cols = int(a[i + 1]); del a[i:i + 2]
    names = a or list(CHARACTERS)
    figs = {n: CHARACTERS[n](Scene()) for n in names}
    meshes = {n: read_ply(os.path.join(ROOT, n + ".ply")).rotate_x(-90) for n in names}
    out = os.path.join(ROOT, "previews")
    rows = (len(names) + cols - 1) // cols

    pl = pv.Plotter(shape=(rows, cols), window_size=(500 * cols, 640 * rows), border=False)
    for i, n in enumerate(names):
        pl.subplot(i // cols, i % cols); add(pl, meshes[n], n.replace("_", " "))
        pl.view_vector((0.35, 0.15, 1), viewup=(0, 1, 0)); pl.reset_camera(); pl.camera.zoom(1.25)
    save_image(pl.screenshot(return_img=True), os.path.join(out, prefix + "cast.webp"))

    pl = pv.Plotter(shape=(rows, cols), window_size=(500 * cols, 520 * rows), border=False)
    for i, n in enumerate(names):
        h = yup(figs[n].J["head"])
        pl.subplot(i // cols, i % cols); add(pl, meshes[n], n.replace("_", " "))
        pl.camera.focal_point = h + (0, -0.6, 0)
        pl.camera.position = h + (-3.0, 0.6, 12.5)
        pl.camera.up = (0, 1, 0); pl.camera.view_angle = 30
    save_image(pl.screenshot(return_img=True), os.path.join(out, prefix + "faces.webp"))

    names = [n for n in names if "wristR" in figs[n].J]
    rows = (len(names) + cols - 1) // cols
    pl = pv.Plotter(shape=(rows, 2 * cols), window_size=(400 * 2 * cols, 400 * rows), border=False)
    for i, n in enumerate(names):
        J = figs[n].J
        for k, side in enumerate("RL"):
            w, e = J["wrist" + side], J["elbow" + side]
            c = yup(w + (w - e) / np.linalg.norm(w - e) * 0.9)
            d = np.array([0.6 * np.sign(c[0]) if abs(c[0]) > 1 else 0.3, 0.35, 1.0])
            pl.subplot(i // cols, 2 * (i % cols) + k); add(pl, meshes[n], f"{n.replace('_', ' ')} {side}")
            pl.camera.focal_point = c
            pl.camera.position = c + d / np.linalg.norm(d) * 8
            pl.camera.up = (0, 1, 0); pl.camera.view_angle = 30
    save_image(pl.screenshot(return_img=True), os.path.join(out, prefix + "hands.webp"))
    print("wrote", prefix + "cast/faces/hands.webp")


if __name__ == "__main__":
    main()
