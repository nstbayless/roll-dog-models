"""Tiny signed-distance-field toolkit: Numba scalar primitives + sparse coarse/refine meshing.

A scene is an @njit function f(x, y, z) -> float (negative inside). build_mesh() evaluates it
on a coarse grid of blocks first, then only refines blocks the surface can pass through.
"""
import math
import time

import numpy as np
import pyvista as pv
from numba import njit, prange

# ---------------- scalar primitives ----------------
@njit(inline="always", cache=True)
def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)

@njit(inline="always", cache=True)
def smin(a, b, k):
    h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)

@njit(inline="always", cache=True)
def smax(a, b, k):
    return -smin(-a, -b, k)

@njit(inline="always", cache=True)
def sphere(x, y, z, cx, cy, cz, r):
    return math.sqrt((x - cx)**2 + (y - cy)**2 + (z - cz)**2) - r

@njit(inline="always", cache=True)
def ellipsoid(x, y, z, cx, cy, cz, rx, ry, rz):
    px, py, pz = (x - cx) / rx, (y - cy) / ry, (z - cz) / rz
    k0 = math.sqrt(px * px + py * py + pz * pz)
    k1 = math.sqrt((px / rx)**2 + (py / ry)**2 + (pz / rz)**2)
    return k0 * (k0 - 1) / max(k1, 1e-6)

@njit(inline="always", cache=True)
def cone_seg(x, y, z, ax, ay, az, bx, by, bz, ra, rb):
    """Capsule from a to b with radius tapering linearly ra -> rb."""
    bax, bay, baz = bx - ax, by - ay, bz - az
    pax, pay, paz = x - ax, y - ay, z - az
    h = clamp((pax * bax + pay * bay + paz * baz) / (bax * bax + bay * bay + baz * baz), 0.0, 1.0)
    dx, dy, dz = pax - bax * h, pay - bay * h, paz - baz * h
    return math.sqrt(dx * dx + dy * dy + dz * dz) - (ra + (rb - ra) * h)

@njit(cache=True)
def chain(x, y, z, pts, radii, k):
    """Smooth-joined sequence of tapered capsules through pts (n,3) with radii (n,)."""
    d = 1e9
    for i in range(pts.shape[0] - 1):
        s = cone_seg(x, y, z, pts[i, 0], pts[i, 1], pts[i, 2],
                     pts[i + 1, 0], pts[i + 1, 1], pts[i + 1, 2], radii[i], radii[i + 1])
        d = s if i == 0 else smin(d, s, k)
    return d

@njit(inline="always", cache=True)
def rbox(x, y, z, cx, cy, cz, hx, hy, hz, r):
    qx, qy, qz = abs(x - cx) - hx, abs(y - cy) - hy, abs(z - cz) - hz
    out = math.sqrt(max(qx, 0.0)**2 + max(qy, 0.0)**2 + max(qz, 0.0)**2)
    return out + min(max(qx, max(qy, qz)), 0.0) - r


# ---------------- sparse evaluation ----------------
def make_evaluator(scene):
    @njit(parallel=True, cache=False)
    def eval_points(x0, y0, z0, h, step, nx, ny, nz):
        out = np.empty((nx, ny, nz), np.float32)
        for i in prange(nx):
            for j in range(ny):
                for k in range(nz):
                    out[i, j, k] = scene(x0 + i * step * h, y0 + j * step * h, z0 + k * step * h)
        return out

    @njit(parallel=True, cache=False)
    def refine(x0, y0, z0, h, B, coarse, near, fine):
        cx, cy, cz = near.shape
        n = cx * cy * cz
        # pass 1: blocks the surface can't reach get filled with their (uniform-sign) corner value
        for b in prange(n):
            bi, bj, bk = b // (cy * cz), (b // cz) % cy, b % cz
            if near[bi, bj, bk]:
                continue
            v = coarse[bi, bj, bk]
            for i in range(bi * B, min(bi * B + B + 1, fine.shape[0])):
                for j in range(bj * B, min(bj * B + B + 1, fine.shape[1])):
                    for k in range(bk * B, min(bk * B + B + 1, fine.shape[2])):
                        fine[i, j, k] = v
        # pass 2: evaluate exactly inside blocks near the surface (wins on shared faces)
        for b in prange(n):
            bi, bj, bk = b // (cy * cz), (b // cz) % cy, b % cz
            if not near[bi, bj, bk]:
                continue
            for i in range(bi * B, min(bi * B + B + 1, fine.shape[0])):
                for j in range(bj * B, min(bj * B + B + 1, fine.shape[1])):
                    for k in range(bk * B, min(bk * B + B + 1, fine.shape[2])):
                        fine[i, j, k] = scene(x0 + i * h, y0 + j * h, z0 + k * h)

    return eval_points, refine


def sample(scene, lo, hi, h, block=8, margin=2.0, verbose=True):
    """Return (fine grid values, origin, stats). margin scales the near-surface test to
    tolerate SDFs that aren't exact distances (smooth blends, wobble, scaled fields)."""
    eval_points, refine = make_evaluator(scene)
    t0 = time.perf_counter()
    n = [int(math.ceil((hi[a] - lo[a]) / h / block)) * block + 1 for a in range(3)]
    nc = [(n[a] - 1) // block + 1 for a in range(3)]
    coarse = eval_points(lo[0], lo[1], lo[2], h, block, *nc)
    # a block is "near" if its corners change sign or any corner is within reach of the surface
    c = coarse
    corners = np.stack([c[:-1, :-1, :-1], c[1:, :-1, :-1], c[:-1, 1:, :-1], c[:-1, :-1, 1:],
                        c[1:, 1:, :-1], c[1:, :-1, 1:], c[:-1, 1:, 1:], c[1:, 1:, 1:]])
    reach = margin * block * h * math.sqrt(3) / 2
    near = (corners.min(0) < reach) & (corners.max(0) > -reach)
    fine = np.empty(n, np.float32)
    refine(lo[0], lo[1], lo[2], h, block, coarse, near, fine)
    dt = time.perf_counter() - t0
    stats = dict(points=int(np.prod(n)), near_frac=float(near.mean()), seconds=dt)
    if verbose:
        print(f"sampled {stats['points']:,} pts at {h}mm: {near.mean()*100:.1f}% of blocks refined, {dt:.2f}s")
    return fine, lo, stats


def build_mesh(scene, lo, hi, h, target_tris=60000, smooth_iter=20, **kw):
    fine, origin, _ = sample(scene, lo, hi, h, **kw)
    t0 = time.perf_counter()
    grid = pv.ImageData(dimensions=fine.shape, spacing=(h, h, h), origin=origin)
    grid.point_data["sdf"] = fine.ravel(order="F")

    def faces_only(m):  # contouring can emit stray line/vertex cells
        return pv.PolyData(m.points, faces=m.faces).triangulate().clean()

    mesh = faces_only(grid.contour([0.0], scalars="sdf", method="flying_edges"))
    mesh = faces_only(mesh.connectivity("largest").extract_surface(algorithm="dataset_surface"))
    raw = mesh.n_cells
    if smooth_iter:
        mesh = mesh.smooth_taubin(n_iter=smooth_iter, pass_band=0.1)
    if target_tris and mesh.n_cells > target_tris:
        mesh = mesh.decimate_pro(1 - target_tris / mesh.n_cells, feature_angle=50,
                                 preserve_topology=True, boundary_vertex_deletion=False)
    print(f"meshed {raw:,} -> {mesh.n_cells:,} tris, open edges {mesh.n_open_edges}, "
          f"{time.perf_counter() - t0:.2f}s")
    return mesh


# ---------------- colour from sparse points ----------------
@njit(parallel=True, cache=True)
def _blend_colours(verts, P, C, S, tmax):
    """Per vertex: weights exp(-(d_i - d_near) / T_i), with T_i = (1 - max(s_i, s_near)) * tmax.
    sharpness 1 -> hard Voronoi cells; 0 -> smooth blending over ~tmax mm. C is linear RGB."""
    n, m = verts.shape[0], P.shape[0]
    out = np.empty((n, 3), np.float32)
    for v in prange(n):
        d = np.empty(m, np.float32)
        near, dmin = 0, 1e30
        for i in range(m):
            dx, dy, dz = verts[v, 0] - P[i, 0], verts[v, 1] - P[i, 1], verts[v, 2] - P[i, 2]
            d[i] = math.sqrt(dx * dx + dy * dy + dz * dz)
            if d[i] < dmin:
                dmin, near = d[i], i
        r = g = b = wsum = 0.0
        for i in range(m):
            T = (1.0 - max(S[i], S[near])) * tmax + 1e-4
            w = math.exp(-(d[i] - dmin) / T)
            r += w * C[i, 0]; g += w * C[i, 1]; b += w * C[i, 2]; wsum += w
        out[v, 0], out[v, 1], out[v, 2] = r / wsum, g / wsum, b / wsum
    return out


def _srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _lin_to_srgb(c):
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)


def colourize(mesh, points, tmax=1.5):
    """points: iterable of (x, y, z, '#rrggbb', sharpness). Adds uint8 'RGB' point data."""
    P = np.array([p[:3] for p in points], np.float32)
    C = np.array([[int(p[3][k:k + 2], 16) / 255 for k in (1, 3, 5)] for p in points], np.float32)
    S = np.array([p[4] for p in points], np.float32)
    lin = _blend_colours(np.asarray(mesh.points, np.float32), P, _srgb_to_lin(C).astype(np.float32), S, tmax)
    mesh.point_data["RGB"] = (np.clip(_lin_to_srgb(lin), 0, 1) * 255 + 0.5).astype(np.uint8)
    return mesh


def ring(center, axis, radius, n, colour, sharp, phase=0.0, squash_y=1.0, skip=None):
    """n colour points on a circle around `axis` through `center` (handy for trims/cuffs)."""
    c, a = np.asarray(center, float), np.asarray(axis, float)
    a /= np.linalg.norm(a)
    u = np.cross(a, [0, 0, 1] if abs(a[2]) < 0.9 else [1, 0, 0]); u /= np.linalg.norm(u)
    w = np.cross(a, u)
    pts = []
    for k in range(n):
        t = phase + 2 * math.pi * k / n
        p = c + radius * (math.cos(t) * u + math.sin(t) * w)
        p[1] = c[1] + (p[1] - c[1]) / squash_y
        if skip is None or not skip(p):
            pts.append((*p, colour, sharp))
    return pts
