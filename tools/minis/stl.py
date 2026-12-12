#!/usr/bin/env python3
"""Print files on demand: a binary STL from a model's full-resolution master (or its PLY if it has none).

    uv run tools/minis/stl.py NAME [NAME...] [--part figure|base] [--out FILE]

Writes models/original/<name>[_part].stl (or --out, with one NAME). The build no longer writes STLs: the .master
keeps the full build mesh, so nothing is lost by making them only when printing.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import read_ply, master_path  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models", "original")


def export(name, part=None, out=None):
    ply = os.path.join(ROOT, name + (f"_{part}" if part else "") + ".ply")
    src = master_path(ply)
    if not os.path.exists(src):
        src = ply
    if not os.path.exists(src):
        raise FileNotFoundError(f"{name}{'_' + part if part else ''}: no .master or .ply (build it first)")
    mesh = read_ply(src)
    out = out or ply[:-4] + ".stl"
    mesh.save(out, binary=True)
    print(f"{os.path.basename(out)}: {mesh.n_cells:,} triangles from {os.path.basename(src)}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="+")
    ap.add_argument("--part", choices=["figure", "base"])
    ap.add_argument("--out", help="output file (one NAME only)")
    a = ap.parse_args()
    if a.out and len(a.names) > 1:
        sys.exit("--out takes one NAME")
    for n in a.names:
        export(n, a.part, a.out)


if __name__ == "__main__":
    main()
