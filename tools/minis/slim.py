#!/usr/bin/env python3
"""Slim display meshes: keep triangles where shape or paint changes fast, drop them where both are smooth.

A build mesh has ~135k triangles everywhere, but most of a mini is smooth single-colour cloth, skin or base, and
the detail that needs them is paint: eyes, insignia, trim, stripes, camo. A fixed triangle budget (pymeshlab's
quadric collapse to 8k / 30k) smears exactly that paint. Here meshoptimizer's simplifier collapses edges until the
error would pass TAU (an absolute 0.01 mm of shape), where the error also counts colour (the original paint and
every colour scheme), material and normals. So each model gets its own budget: a slime ~25k triangles, a figure
~60k, a decal-covered vehicle 100k+, a plain base ~13k. The normal weight is what keeps small curved features
(faces, noses, brows) smoothly shaded: at 0.02 mm with a light normal weight faces came out visibly faceted.

The simplifier keeps a subset of the master's vertices (no new positions), so colours, materials and the
.pal.npz / .schemes.npz rows of the kept vertices are exact: they are just subset.

Files (models/original/<name>[_base|_figure].*):
    .master      full-resolution build mesh, lossless (materials.py): print source (stl.py), repaint source
    .ply         the slim display mesh (header "comment slim ..."); what the viewer, pfp and impostors read
    .pal.npz / .schemes.npz   sidecars of the slim .ply

Usage:
    uv run tools/minis/slim.py NAME [NAME...]     convert / re-slim these models (every part present)
    uv run tools/minis/slim.py --stale            every model with a full (not yet slimmed) PLY, or one slimmed at
                                                  another TAU (re-slimmed from its master, schemes repainted)
    uv run tools/minis/slim.py --stale --skip pirate_ kobold_ --older 7200
            ... skipping name prefixes, and parts whose files changed in the last 7200 s
A full PLY (from an older build) is first written to its .master (with its palette), then slimmed with its current
colour schemes; nothing is lost. An already slim PLY at the current TAU is left alone (schemes.py NAME re-slims it
from the master); one slimmed at another TAU is re-slimmed from its master, with its schemes repainted.
"""
import ctypes
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import read_ply, write_ply, read_master, write_master, canonical, master_path, is_slim  # noqa: E402
import palette as pal_  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models", "original")
TAU = 0.01  # mm: shape + weighted attribute error allowed per collapse
W_COLOUR, W_MAT, W_NORMAL = 0.5, 0.25, 0.3  # weights: sRGB in 0..1, material one-hot, unit normals
MAX_ATTR = 32  # meshoptimizer's attribute limit

try:
    import meshoptimizer as _mo
    from meshoptimizer._loader import lib as _lib
    _P = ctypes.POINTER
    _lib.meshopt_simplifyWithAttributes.argtypes = [  # the python binding leaves these out
        _P(ctypes.c_uint), _P(ctypes.c_uint), ctypes.c_size_t, _P(ctypes.c_float), ctypes.c_size_t, ctypes.c_size_t,
        _P(ctypes.c_float), ctypes.c_size_t, _P(ctypes.c_float), ctypes.c_size_t, _P(ctypes.c_ubyte),
        ctypes.c_size_t, ctypes.c_float, ctypes.c_uint, _P(ctypes.c_float)]
    _lib.meshopt_simplifyWithAttributes.restype = ctypes.c_size_t
except Exception:  # noqa: BLE001 (an older environment: build.py falls back to full PLYs)
    _mo = None


def available():
    return _mo is not None


def vertex_normals(V, F):
    V = np.asarray(V, np.float64)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])  # area weighted
    n = np.zeros_like(V)
    for k in range(3):
        np.add.at(n, F[:, k], fn)
    return (n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)).astype(np.float32)


def simplify(V, F, rgb, mat, extra=None, tau=TAU, target=None):
    """(kept vertex indices, faces into the kept vertices). tau: error stop (mm); target: a fixed triangle count
    instead (LODs). extra: more colourings, uint8 (k, n, 3): colour schemes, so their patterns survive too."""
    V = np.ascontiguousarray(V, np.float32)
    F = np.asarray(F, np.int64)
    cols, w = [np.asarray(rgb, np.float32) / 255], [W_COLOUR] * 3
    cols.append(vertex_normals(V, F)); w += [W_NORMAL] * 3
    present = np.unique(mat)
    if len(present) > 1:
        cols.append((np.asarray(mat)[:, None] == present[None]).astype(np.float32)); w += [W_MAT] * len(present)
    for e in ([] if extra is None else extra):
        if len(w) + 3 > MAX_ATTR:
            print(f"  slim: more colour schemes than attribute slots; the last ones are not protected", flush=True)
            break
        cols.append(np.asarray(e, np.float32) / 255); w += [W_COLOUR] * 3
    A = np.ascontiguousarray(np.hstack(cols), np.float32)
    idx = np.ascontiguousarray(F.ravel(), np.uint32)
    dest = np.zeros_like(idx)
    err = np.zeros(1, np.float32)
    n = _mo.simplify_with_attributes(dest, idx, V, A, np.array(w, np.float32),
                                     target_index_count=3 * (target or 64), target_error=1e9 if target else tau,
                                     options=_mo.SIMPLIFY_ERROR_ABSOLUTE, result_error=err)
    Fi = dest[:n].reshape(-1, 3).astype(np.int64)
    used = np.unique(Fi)
    remap = np.full(len(V), -1, np.int64)
    remap[used] = np.arange(len(used))
    return used, remap[Fi]


def finish_part(ply, mesh, pal=None, names=None, srgb=None, smat=None, tau=TAU, verbose=True):
    """Slim a master mesh (with RGB, material; pal dict or None; scheme names + rgb/mat (k, n, ...) or None) and
    write <ply>, its .pal.npz and .schemes.npz."""
    import pyvista as pv
    t = time.perf_counter()
    V = np.asarray(mesh.points, np.float32)
    F = np.asarray(mesh.faces).reshape(-1, 4)[:, 1:].astype(np.int64)
    rgb, mat = np.asarray(mesh.point_data["RGB"]), np.asarray(mesh.point_data["material"])
    used, f = simplify(V, F, rgb, mat, srgb if names else None, tau)
    Vs = V[used]
    out = pv.PolyData(Vs, faces=np.hstack([np.full((len(f), 1), 3, np.int64), f]).ravel())
    out.point_data["RGB"], out.point_data["material"] = rgb[used], mat[used]
    write_ply(ply, out, comment=f"slim tau {tau} of {len(F)} tris ({os.path.basename(master_path(ply))})")
    if pal is not None:
        pal_.save_pal(ply, np.asarray(pal["idx"])[used], pal["hex"], pal["mat"], Vs)
    if names:
        pal_.save_schemes(ply, names, np.asarray(srgb)[:, used], np.asarray(smat)[:, used], Vs)
    if verbose:
        print(f"  slim {os.path.basename(ply)}: {len(F):,} -> {len(f):,} tris"
              + (f" ({len(names)} schemes kept crisp)" if names else "") + f", {time.perf_counter() - t:.2f}s", flush=True)
    return len(f)


def master_from_mesh(ply, mesh, pal=None, schemes=None):
    """Write <ply>'s .master from a full mesh (canonical order). pal: (idx, hexes, mats) or None; schemes: dict
    (names, rgb, mat) or None. Returns (canonical mesh, pal dict or None, schemes reordered or None)."""
    import pyvista as pv
    V = np.asarray(mesh.points, np.float32)
    F = np.asarray(mesh.faces).reshape(-1, 4)[:, 1:]
    rgb, mat = np.asarray(mesh.point_data["RGB"]), np.asarray(mesh.point_data["material"])
    k = 0 if schemes is None else len(schemes["names"])
    per = [rgb, mat, None if pal is None else np.asarray(pal[0])]
    if k:  # scheme arrays ride along as (n, k, ...) per vertex
        per += [np.moveaxis(np.asarray(schemes["rgb"]), 0, 1), np.moveaxis(np.asarray(schemes["mat"]), 0, 1)]
    Vc, Fc, *pv_ = canonical(V, F, *per)
    write_master(master_path(ply), Vc, Fc, pv_[0], pv_[1], None if pal is None else (pv_[2], pal[1], pal[2]))
    m = pv.PolyData(Vc, faces=np.hstack([np.full((len(Fc), 1), 3, np.int64), Fc]).ravel())
    m.point_data["RGB"], m.point_data["material"] = pv_[0], pv_[1]
    pd = None if pal is None else dict(idx=pv_[2], hex=list(pal[1]), mat=list(pal[2]))
    sd = None if not k else dict(names=list(schemes["names"]), rgb=np.moveaxis(pv_[3], 1, 0), mat=np.moveaxis(pv_[4], 1, 0))
    return m, pd, sd


def source(ply):
    """The mesh to (re)paint for a part: its .master when that is current (the PLY is missing, slim, or older than
    the master), else the PLY itself (a full PLY written by an older build)."""
    mp = master_path(ply)
    if os.path.exists(mp) and (not os.path.exists(ply) or is_slim(ply)
                               or os.path.getmtime(mp) >= os.path.getmtime(ply)):
        return mp
    return ply


def slim_tau(ply):
    """The TAU a slim PLY was made with (None if it is not slim)."""
    from materials import ply_header
    try:
        h = ply_header(ply)
    except OSError:
        return None
    for line in h.split("\n"):
        if line.startswith("comment slim tau "):
            return float(line.split()[3])
    return None


def convert_part(ply, verbose=True):
    """Slim one full PLY in place: it becomes the master first (with its palette, and its colour schemes when they
    match it), then the slim mesh and sidecars are written. An already slim PLY is left alone (schemes.py NAME
    re-slims from the master with freshly painted schemes). Returns the slim triangle count, or None."""
    if is_slim(ply):
        if slim_tau(ply) != TAU and os.path.exists(master_path(ply)):  # made at another TAU: redo from the master
            stem = os.path.basename(ply)[:-4]
            name = pal_.model_of(stem)
            finish(name, (stem[len(name):],), verbose=verbose)
            return True
        if verbose:
            print(f"  {os.path.basename(ply)}: already slim", flush=True)
        return None
    mesh = read_ply(ply)
    pd = pal_.read_pal(ply, mesh)
    sd = pal_.read_schemes(ply, mesh)
    m, pal, sch = master_from_mesh(ply, mesh, None if pd is None else (pd["idx"], pd["hex"], pd["mat"]), sd)
    return finish_part(ply, m, pal, *(() if sch is None else (sch["names"], sch["rgb"], sch["mat"])), verbose=verbose)


def finish(name, parts=pal_.PARTS, verbose=True):
    """After build.py wrote masters for `parts` of a model: repaint its colour schemes from them (schemes.py, which
    slims each part it paints) and slim the parts no scheme covers."""
    done = set()
    try:
        import schemes as sch
        from characters import CHARACTERS
        if name not in CHARACTERS:
            raise KeyError(f"{name} is not a registered model")
        st = sch.repaint(name, sch.palette_modules(), sch._categories(),
                         getattr(CHARACTERS[name], "__module__", ""), verbose=verbose, parts=parts)
        if st is not None:
            done = {p["part"][len(name):] for p in st["parts"]}
    except Exception as e:  # noqa: BLE001 (schemes are optional: still write a slim mesh)
        print(f"  {name}: colour schemes FAILED ({type(e).__name__}: {e}); slimming on the original paint only",
              flush=True)
    for suf in parts:
        ply = os.path.join(ROOT, name + suf + ".ply")
        if suf in done or not os.path.exists(master_path(ply)):
            continue
        m, pal = read_master(master_path(ply))
        finish_part(ply, m, pal, verbose=verbose)


def stale_parts():
    out = []
    for f in sorted(os.listdir(ROOT)):
        if f.endswith(".ply") and not f.startswith("."):
            p = os.path.join(ROOT, f)
            if not is_slim(p) or slim_tau(p) != TAU:
                out.append(p)
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("names", nargs="*")
    ap.add_argument("--stale", action="store_true", help="every part whose PLY is still a full build mesh")
    ap.add_argument("--skip", nargs="*", default=[], help="skip models starting with these prefixes")
    ap.add_argument("--older", type=float, default=0, help="skip parts whose files changed in the last N seconds")
    a = ap.parse_args()
    if not available():
        sys.exit("slim.py needs meshoptimizer (uv sync)")
    if a.stale:
        plys = stale_parts()
    else:
        plys = [os.path.join(ROOT, n + s + ".ply") for n in a.names for s in pal_.PARTS
                if os.path.exists(os.path.join(ROOT, n + s + ".ply"))]
    now = time.time()
    for ply in plys:
        stem = os.path.basename(ply)[:-4]
        if any(stem.startswith(p) for p in a.skip):
            continue
        if a.older:
            fs = [ply, pal_.pal_path(ply), pal_.schemes_path(ply), master_path(ply)]
            if max(os.path.getmtime(f) for f in fs if os.path.exists(f)) > now - a.older:
                print(f"  {stem}: changed in the last {a.older:.0f}s: skipped", flush=True)
                continue
        try:
            convert_part(ply)
        except Exception as e:  # noqa: BLE001
            print(f"  {stem}: FAILED {type(e).__name__}: {e}", flush=True)


if __name__ == "__main__":
    main()
