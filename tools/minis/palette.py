#!/usr/bin/env python3
"""Paint palettes and named colour schemes for the minis, without remeshing.

Every vertex of a built mini takes its colour from the paint points around it and its material from the nearest
one. That nearest point's paint, a (hex, material) pair, is the vertex's palette entry. A sidecar next to each PLY
records it:

    models/original/<name>[_base|_figure].pal.npz
        idx    uint16 per vertex: index into hex / mat
        hex    the model's paint colours ("#rrggbb", lower case)
        mat    their materials (materials.NAMES)
        nv     vertex count, check   a fingerprint of the vertex positions (a stale sidecar is ignored)

build.py writes it with every PLY. For PLYs built before that, the backfill regenerates the paint points by
running the model's code again, without meshing, and repeats the build's nearest-point query against the
saved vertices:

    uv run tools/minis/palette.py [names...] [--force]

It checks itself against the PLY: the paint it predicts must match the saved colours and materials. Where the
PLY is older than the model's code, the vertices that don't match look for a nearby paint point of the colour
they actually have. The count of such vertices is printed; a lot of them means the model wants a rebuild.

Colour schemes (current form): schemes.py re-runs the model's code without meshing for each scheme (with
sc.scheme set, so the code may lay paint out differently), applies the scheme's rules per paint point (tags,
patterns: see schemes.py and palettes/README.md) and blends the result onto the PLY's vertices exactly as the build
does. It writes a generated sidecar:

    models/original/<name>[_base|_figure].schemes.npz
        names  scheme names            rgb  uint8 (schemes, verts, 3)      mat  uint8 (schemes, verts)
        nv, check                      the vertex fingerprint, as for .pal.npz (a stale file is ignored)

variants() gives the viewer and the strips the schemes of a PLY: from the .schemes.npz when it is current, else
from the old JSON maps below.

Legacy colour schemes are small committed files written by older schemes.py: models/original/schemes/<name>.json, for
example {"schemes": [{"name": "blue", "map": {"#2f4a2c": ["#2a3a5a", "satin"], ...}}, ...]}. A map key is a
hex, or "hex/material" to recolour only that material's use of the hex. A value is [new hex or null,
new material or null]. Unmapped paint keeps its colour. A vertex is recoloured by the shift of its entry
(new minus old, in linear light), so blends and soft edges between paints survive. recolour() applies a scheme;
the viewer and schemes.py --render use it.
"""
import json
import os
import sys
import time

from math import sqrt as math_sqrt, exp as math_exp

import numpy as np
from numba import njit, prange

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..", "models", "original")
SCHEMES = os.path.join(ROOT, "schemes")
PARTS = ("", "_base", "_figure")


def norm_hex(h):
    h = h.lstrip("#").lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h[:6]


def lin(rgb):
    c = np.asarray(rgb, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def hex01(h):
    h = norm_hex(h)
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def fingerprint(V):
    V = np.asarray(V, np.float64)
    return float(V[::97].sum()) if len(V) else 0.0


def pal_path(ply):
    return ply[:-4] + ".pal.npz"


def paint_keys(pts, mats):
    """Palette (hexes, materials) of a scene's paint points and each point's index into it."""
    keys, kidx = {}, np.empty(len(pts), np.int64)
    for i, p in enumerate(pts):
        k = (norm_hex(p[3]), p[6] or mats.get(p[3], "matte"))
        kidx[i] = keys.setdefault(k, len(keys))
    hexes = [k[0] for k in keys]
    mats_ = [k[1] for k in keys]
    return hexes, mats_, kidx


def pal_arrays(scene):
    """(palette index per vertex, hexes, materials) of the mesh Scene.build just made, or None."""
    lp = getattr(scene, "last_paint", None)
    if lp is None:
        return None
    pts, nearest = lp
    hexes, mats_, kidx = paint_keys(pts, scene.mats)
    return kidx[nearest], hexes, mats_


def write_pal(ply, scene, mesh):
    """Sidecar for a PLY just written by build.py: Scene.build left (paint points, nearest point per vertex)."""
    pa = pal_arrays(scene)
    if pa is not None:
        save_pal(ply, *pa, np.asarray(mesh.points))


def _savez(path, **kw):
    """np.savez_compressed to a temp file renamed into place (readers never see half a file)."""
    tmp = os.path.join(os.path.dirname(path), f".{os.path.basename(path)}.{os.getpid()}.tmp")
    with open(tmp, "wb") as fh:
        np.savez_compressed(fh, **kw)
    os.replace(tmp, path)


def save_pal(ply, idx, hexes, mats_, V):
    _savez(pal_path(ply), idx=np.asarray(idx, np.uint16), hex=np.array(hexes), mat=np.array(mats_),
           nv=len(V), check=fingerprint(V))


def read_pal(ply, mesh=None):
    """The sidecar as a dict (idx, hex, mat), or None if missing or not made for this mesh."""
    p = pal_path(str(ply))
    if not os.path.exists(p):
        return None
    try:
        z = np.load(p)
        d = dict(idx=z["idx"], hex=[str(h) for h in z["hex"]], mat=[str(m) for m in z["mat"]])
        if mesh is not None:
            V = np.asarray(mesh.points)
            if int(z["nv"]) != len(V) or abs(float(z["check"]) - fingerprint(V)) > 1e-3 * max(1.0, abs(float(z["check"]))):
                return None
        return d
    except Exception:
        return None


def model_of(stem):
    for s in PARTS[1:]:
        if stem.endswith(s):
            return stem[: -len(s)]
    return stem


def load_schemes(stem):
    """Named schemes for a model (or one of its parts): [{"name", "map"}, ...]; [] if it has none."""
    p = os.path.join(SCHEMES, model_of(stem) + ".json")
    try:
        with open(p) as fh:
            return json.load(fh).get("schemes", [])
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def recolour(rgb, mat, pal, scheme):
    """New (RGB uint8, material uint8) per vertex for a scheme {"name", "map"}."""
    from materials import ID
    m = scheme.get("map", {})
    n = len(pal["hex"])
    shift = np.zeros((n, 3), np.float32)
    newmat = np.full(n, -1, np.int16)
    for j, (h, mt) in enumerate(zip(pal["hex"], pal["mat"])):
        v = m.get(f"{h}/{mt}", m.get(h))
        if v is None:
            continue
        if isinstance(v, str):
            v = [v, None]
        if v[0]:
            shift[j] = lin(hex01(v[0])) - lin(hex01(h))
        if len(v) > 1 and v[1]:
            newmat[j] = ID[v[1]]
    idx = np.asarray(pal["idx"], np.int64)
    out = lin(np.asarray(rgb, np.float32) / 255) + shift[idx]
    rgb2 = (srgb(out) * 255 + 0.5).astype(np.uint8)
    nm = newmat[idx]
    mat2 = np.where(nm >= 0, nm, np.asarray(mat)).astype(np.uint8)
    return rgb2, mat2


def schemes_path(ply):
    return str(ply)[:-4] + ".schemes.npz"


def save_schemes(ply, names, rgb, mat, V):
    _savez(schemes_path(ply), names=np.array(names), rgb=np.asarray(rgb, np.uint8),
           mat=np.asarray(mat, np.uint8), nv=len(V), check=fingerprint(V))


def read_schemes(ply, mesh=None):
    """The .schemes.npz as a dict (names, rgb, mat), or None if missing or not made for this mesh."""
    p = schemes_path(ply)
    if not os.path.exists(p):
        return None
    try:
        z = np.load(p)
        if mesh is not None:
            V = np.asarray(mesh.points)
            if int(z["nv"]) != len(V) or abs(float(z["check"]) - fingerprint(V)) > 1e-3 * max(1.0, abs(float(z["check"]))):
                return None
        return dict(names=[str(n) for n in z["names"]], rgb=z["rgb"], mat=z["mat"])
    except Exception:
        return None


def scheme_names(ply):
    """Names of a PLY's schemes, cheaply (no mesh check): from the .schemes.npz, else the legacy JSON."""
    z = read_schemes(ply)
    if z is not None:
        return z["names"]
    return [s["name"] for s in load_schemes(os.path.basename(str(ply))[:-4])]


def variants(mesh, ply):
    """[(label, mesh)] of a PLY's colour schemes (not the original). From the .schemes.npz if it was made for
    this mesh; otherwise the legacy JSON maps (labelled "(old map)"; "(no palette)" if even the sidecar is gone)."""
    z = read_schemes(ply, mesh)
    out = []
    if z is not None:
        for k, n in enumerate(z["names"]):
            m = mesh.copy()
            m.point_data["RGB"], m.point_data["material"] = z["rgb"][k], z["mat"][k]
            out.append((n, m))
        return out
    for s in load_schemes(os.path.basename(str(ply))[:-4]):
        m, ok = apply_scheme(mesh, ply, s)
        out.append((s["name"] + (" (old map)" if ok else " (no palette)"), m))
    return out


def apply_scheme(mesh, ply, scheme):
    """A copy of a PLY mesh (from materials.read_ply) in a scheme; the mesh itself if its sidecar is missing."""
    pal = read_pal(ply, mesh)
    if pal is None or scheme is None:
        return mesh, pal is not None
    m = mesh.copy()
    m.point_data["RGB"], m.point_data["material"] = recolour(mesh.point_data["RGB"], mesh.point_data["material"],
                                                             pal, scheme)
    return m, True


# ---------------------------------------------------------------- backfill: nearest paint point per vertex
@njit(cache=True)
def _grid(P, lo, cs, dims):
    nx, ny, nz = dims
    cell = np.empty(len(P), np.int64)
    for i in range(len(P)):
        ix = min(max(int((P[i, 0] - lo[0]) / cs), 0), nx - 1)
        iy = min(max(int((P[i, 1] - lo[1]) / cs), 0), ny - 1)
        iz = min(max(int((P[i, 2] - lo[2]) / cs), 0), nz - 1)
        cell[i] = (ix * ny + iy) * nz + iz
    order = np.argsort(cell)
    start = np.zeros(nx * ny * nz + 1, np.int64)
    for i in range(len(P)):
        start[cell[i] + 1] += 1
    for c in range(nx * ny * nz):
        start[c + 1] += start[c]
    return order, start


@njit(parallel=True, cache=True)
def _nearest(V, P, reach, S, C, PM, Vlin, VM, tmax, window, lo, cs, dims, order, start, near, ok, fixed):
    """Per vertex: the paint point with the least build distance (Scene.build / sdf.blend_colours), the blended
    colour the build would have given it, and whether that matches the PLY. A mismatch looks within `window`
    of the nearest for a point of the vertex's actual colour and material instead."""
    nx, ny, nz = dims
    for v in prange(V.shape[0]):
        cx = min(max(int((V[v, 0] - lo[0]) / cs), 0), nx - 1)
        cy = min(max(int((V[v, 1] - lo[1]) / cs), 0), ny - 1)
        cz = min(max(int((V[v, 2] - lo[2]) / cs), 0), nz - 1)
        best, bi = 1e30, -1
        rmax = max(nx, max(ny, nz))
        for r in range(rmax):
            for ix in range(cx - r, cx + r + 1):
                if ix < 0 or ix >= nx:
                    continue
                for iy in range(cy - r, cy + r + 1):
                    if iy < 0 or iy >= ny:
                        continue
                    edge = ix == cx - r or ix == cx + r or iy == cy - r or iy == cy + r
                    for iz in range(cz - r, cz + r + 1):
                        if iz < 0 or iz >= nz:
                            continue
                        if not edge and iz != cz - r and iz != cz + r:
                            continue
                        c = (ix * ny + iy) * nz + iz
                        for k in range(start[c], start[c + 1]):
                            i = order[k]
                            dx, dy, dz = V[v, 0] - P[i, 0], V[v, 1] - P[i, 1], V[v, 2] - P[i, 2]
                            q = math_sqrt(dx * dx + dy * dy + dz * dz)
                            if q > reach[i]:
                                q += 4.0 * (q - reach[i])
                            if q < best or (q == best and i < bi):
                                best, bi = q, i
            if bi >= 0 and best <= r * cs:
                break
        near[v] = bi
        # the build's blend over everything within the window, and the best colour match there
        R = int((best + window) / cs) + 1
        r_ = g_ = b_ = ws = 0.0
        fb, fd = -1, 1e30
        for ix in range(max(cx - R, 0), min(cx + R + 1, nx)):
            for iy in range(max(cy - R, 0), min(cy + R + 1, ny)):
                for iz in range(max(cz - R, 0), min(cz + R + 1, nz)):
                    c = (ix * ny + iy) * nz + iz
                    for k in range(start[c], start[c + 1]):
                        i = order[k]
                        dx, dy, dz = V[v, 0] - P[i, 0], V[v, 1] - P[i, 1], V[v, 2] - P[i, 2]
                        q = math_sqrt(dx * dx + dy * dy + dz * dz)
                        if q > reach[i]:
                            q += 4.0 * (q - reach[i])
                        if q - best > window:
                            continue
                        T = (1.0 - max(S[i], S[bi])) * tmax + 1e-4
                        e = (q - best) / T
                        if e <= 30:
                            w = math_exp(-e)
                            r_ += w * C[i, 0]; g_ += w * C[i, 1]; b_ += w * C[i, 2]; ws += w
                        cd = abs(C[i, 0] - Vlin[v, 0]) + abs(C[i, 1] - Vlin[v, 1]) + abs(C[i, 2] - Vlin[v, 2])
                        cd += 0.05 * q + (0.5 if PM[i] != VM[v] else 0.0)
                        if cd < fd:
                            fd, fb = cd, i
        err = 0.0
        if ws > 0:
            err = max(abs(_to_srgb(r_ / ws) - _to_srgb(Vlin[v, 0])), abs(_to_srgb(g_ / ws) - _to_srgb(Vlin[v, 1])),
                      abs(_to_srgb(b_ / ws) - _to_srgb(Vlin[v, 2])))
        ok[v] = err < 8.0 / 255 and PM[bi] == VM[v]
        fixed[v] = False
        if not ok[v] and fb >= 0 and fd < 0.25:
            near[v] = fb
            fixed[v] = True


@njit(parallel=True, cache=True)
def blend_grid(V, P, C, S, reach, tmax, ecut, lo, cs, dims, order, start, out, near):
    """sdf.blend_colours (the build's paint blend) on a cell grid: same nearest point, same weights, but only the
    points whose weight exp(-e) has e <= ecut are summed (ecut 16: the rest change no uint8 colour). C may hold
    several colourings side by side (m, 3k): they share the weights, so k schemes cost about one blend."""
    nx, ny, nz = dims
    nch = C.shape[1]
    for v in prange(V.shape[0]):
        cx = min(max(int((V[v, 0] - lo[0]) / cs), 0), nx - 1)
        cy = min(max(int((V[v, 1] - lo[1]) / cs), 0), ny - 1)
        cz = min(max(int((V[v, 2] - lo[2]) / cs), 0), nz - 1)
        best, bi = 1e30, -1
        rmax = max(nx, max(ny, nz))
        for r in range(rmax):
            for ix in range(cx - r, cx + r + 1):
                if ix < 0 or ix >= nx:
                    continue
                for iy in range(cy - r, cy + r + 1):
                    if iy < 0 or iy >= ny:
                        continue
                    edge = ix == cx - r or ix == cx + r or iy == cy - r or iy == cy + r
                    for iz in range(cz - r, cz + r + 1):
                        if iz < 0 or iz >= nz:
                            continue
                        if not edge and iz != cz - r and iz != cz + r:
                            continue
                        c = (ix * ny + iy) * nz + iz
                        for k in range(start[c], start[c + 1]):
                            i = order[k]
                            dx, dy, dz = V[v, 0] - P[i, 0], V[v, 1] - P[i, 1], V[v, 2] - P[i, 2]
                            q = math_sqrt(dx * dx + dy * dy + dz * dz)
                            if q > reach[i]:
                                q += 4.0 * (q - reach[i])
                            if q < best or (q == best and i < bi):
                                best, bi = q, i
            if bi >= 0 and best <= r * cs:
                break
        near[v] = bi
        if ecut < 0:  # nearest point only
            continue
        Tn = (1.0 - S[bi]) * tmax + 1e-4  # the largest T any pair with the nearest point can have
        lim = best + ecut * Tn
        R = int(lim / cs) + 1
        acc = np.zeros(nch)
        ws = 0.0
        for ix in range(max(cx - R, 0), min(cx + R + 1, nx)):
            for iy in range(max(cy - R, 0), min(cy + R + 1, ny)):
                for iz in range(max(cz - R, 0), min(cz + R + 1, nz)):
                    c = (ix * ny + iy) * nz + iz
                    for k in range(start[c], start[c + 1]):
                        i = order[k]
                        dx, dy, dz = V[v, 0] - P[i, 0], V[v, 1] - P[i, 1], V[v, 2] - P[i, 2]
                        q = math_sqrt(dx * dx + dy * dy + dz * dz)
                        if q > lim:
                            continue
                        if q > reach[i]:
                            q += 4.0 * (q - reach[i])
                        T = (1.0 - max(S[i], S[bi])) * tmax + 1e-4
                        e = (q - best) / T
                        if e > ecut:
                            continue
                        w = math_exp(-e)
                        for ch in range(nch):
                            acc[ch] += w * C[i, ch]
                        ws += w
        for ch in range(nch):
            out[v, ch] = acc[ch] / ws


class Blender:
    """The build's colour blend (Scene.build: blend_colours, tmax 1.2) of paint points onto fixed vertices."""

    def __init__(self, V, cs=0.6):
        self.V = np.ascontiguousarray(V, np.float32)
        self.cs = cs

    def nearest(self, Pp, S, reach):
        """The build's nearest paint point per vertex (what the material and the palette sidecar use)."""
        return self(Pp, np.zeros((len(Pp), 1), np.float32), S, reach, ecut=-1.0)[1]

    def __call__(self, Pp, lin_rgb, S, reach, tmax=1.2, ecut=16.0):
        """(linear RGB per vertex, nearest point per vertex). lin_rgb (points, 3k) blends k colourings at once."""
        V = self.V
        Pp = np.ascontiguousarray(Pp, np.float32)
        lo = np.minimum(Pp.min(0), V.min(0)) - 0.01
        hi = np.maximum(Pp.max(0), V.max(0)) + 0.01
        cs = max(self.cs, float(np.prod(hi - lo) / 8e6) ** (1 / 3))
        dims = np.array([int(np.ceil((hi[a] - lo[a]) / cs)) + 1 for a in range(3)], np.int64)
        order, start = _grid(Pp, lo.astype(np.float64), cs, dims)
        out = np.empty((len(V), lin_rgb.shape[1]), np.float32)
        near = np.empty(len(V), np.int64)
        blend_grid(V, Pp, np.ascontiguousarray(lin_rgb, np.float32), np.asarray(S, np.float32),
                   np.asarray(reach, np.float32), tmax, ecut, lo.astype(np.float64), cs, dims, order, start, out, near)
        return out, near


def to_u8(lin_rgb):
    return (np.clip(srgb(lin_rgb), 0, 1) * 255 + 0.5).astype(np.uint8)


@njit(cache=True)
def _to_srgb(c):
    c = min(max(c, 0.0), 1.0)
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def backfill_one(name, sc_factory, force=False, verbose=True, check=False):
    """Write the sidecars of one model's PLYs (whole, _base, _figure) that lack a current one.
    check: only report how well the model's current code explains each PLY (writes nothing).
    A sidecar that matches its PLY (e.g. one build.py wrote) is never replaced by a worse guess: if the code
    no longer explains the PLY (it was built from other code), the existing sidecar is kept and the part is
    reported as stale."""
    from materials import read_ply, ID
    todo = []
    for suf in PARTS:
        ply = os.path.join(ROOT, name + suf + ".ply")
        if not os.path.exists(ply):
            continue
        pp = pal_path(ply)
        if not (force or check) and os.path.exists(pp) and os.path.getmtime(pp) >= os.path.getmtime(ply):
            continue
        todo.append((suf, ply))
    if not todo:
        return []
    sc = sc_factory(name)
    out = []
    for suf, ply in todo:
        t = time.perf_counter()
        s_ = sc if not suf else sc.select({suf[1:]})
        pts = s_.paint_points()
        mesh = read_ply(ply)
        V = np.asarray(mesh.points, np.float32)
        Pp = np.array([p[:3] for p in pts], np.float32)
        hexes, mats_, kidx = paint_keys(pts, s_.mats)
        C = lin(np.array([hex01(p[3]) for p in pts], np.float32))
        S = np.array([p[4] for p in pts], np.float32)
        reach = np.array([max(p[7], 0.05) for p in pts], np.float32)
        PM = np.array([ID[m] for m in mats_], np.int64)[kidx]
        Vlin = lin(np.asarray(mesh.point_data["RGB"], np.float32) / 255)
        VM = np.asarray(mesh.point_data["material"], np.int64)
        lo = np.minimum(Pp.min(0), V.min(0)) - 0.01
        hi = np.maximum(Pp.max(0), V.max(0)) + 0.01
        cs = max(0.4, float(np.prod(hi - lo) / 6e6) ** (1 / 3))
        dims = tuple(int(np.ceil((hi[a] - lo[a]) / cs)) + 1 for a in range(3))
        order, start = _grid(Pp, lo.astype(np.float64), cs, np.array(dims, np.int64))
        near = np.empty(len(V), np.int64)
        ok = np.empty(len(V), np.bool_)
        fixed = np.empty(len(V), np.bool_)
        _nearest(V, Pp, reach, S, C, PM, Vlin, VM, 1.2, 2.0, lo.astype(np.float64), cs, np.array(dims, np.int64),
                 order, start, near, ok, fixed)
        bad = 1 - ok.mean()
        stale = bad - fixed.mean() > 0.05
        kept = stale and read_pal(ply, mesh) is not None  # the PLY's own sidecar beats a guess from other code
        if not check and not kept:
            save_pal(ply, kidx[near], hexes, mats_, V)
        stat = dict(part=name + suf, verts=len(V), paints=len(hexes), mismatch=float(bad), fixed=float(fixed.mean()),
                    secs=time.perf_counter() - t)
        if verbose:
            print(f"  {name + suf}: {len(V):,} verts, {len(hexes)} paints, {bad * 100:.1f}% mismatched "
                  f"({fixed.mean() * 100:.1f}% re-matched by colour), {stat['secs']:.1f}s"
                  + ("   STALE: the code differs from what built this PLY; rebuild it" if stale else "")
                  + ("   (kept its existing sidecar, which matches the PLY)" if kept else "")
                  + ("   [check only]" if check else ""), flush=True)
        out.append(stat)
    return out


def main():
    import argparse
    sys.path.insert(0, HERE)
    ap = argparse.ArgumentParser(description="Backfill palette sidecars for PLYs built before build.py wrote them.")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--force", action="store_true", help="redo even if a sidecar newer than the PLY exists")
    ap.add_argument("--check", action="store_true", help="only report mismatches; write nothing")
    ap.add_argument("--log", help="append one JSON line per part to this file")
    a = ap.parse_args()
    from characters import CHARACTERS
    from scene import Scene

    def make(name):
        sc = Scene()
        CHARACTERS[name](sc)
        return sc

    for name in a.names or list(CHARACTERS):
        if name not in CHARACTERS:
            print(f"{name}: not a model")
            continue
        try:
            stats = backfill_one(name, make, a.force, check=a.check)
        except Exception as e:  # keep going: one broken model shouldn't stop the batch
            print(f"  {name}: FAILED {type(e).__name__}: {e}", flush=True)
            stats = [dict(part=name, error=f"{type(e).__name__}: {e}")]
        if a.log and stats:
            with open(a.log, "a") as fh:
                for s in stats:
                    fh.write(json.dumps(s) + "\n")


if __name__ == "__main__":
    main()
