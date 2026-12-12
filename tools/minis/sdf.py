"""Numba core: a scene is a float32 table of parts (one row each), evaluated in order.

Row layout (NCOL floats):
  0 type  1 op (0 union, 1 subtract, 2 intersect)  2 blend k
  3-5 bound centre  6 bound radius (parts are skipped where they can't change the result)
  7 noise amp  8 noise freq  9 noise mode (0 lumpy, 1 strands, 2 rings)
  10-13 clip plane 1 (nx ny nz d: part removed where n.p + d > 0)  14-17 clip plane 2  18 clip blend
  19 shell thickness (0 = solid)  20.. type params
"""
import math

import numpy as np
from numba import njit, prange

NCOL = 44
PRM = 20
T_ELLIP, T_CAPS, T_BOX, T_TORUS, T_CONE, T_BRIM, T_OCTA, T_CYL = range(8)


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


@njit(cache=True)
def part_sdf(q, x, y, z):
    t = int(q[0])
    if t == T_ELLIP:
        px, py, pz = x - q[20], y - q[21], z - q[22]
        ux, uy, uz, vx, vy, vz = q[26], q[27], q[28], q[29], q[30], q[31]
        if ux * ux + uy * uy + uz * uz > 0:
            wx, wy, wz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            px, py, pz = px * ux + py * uy + pz * uz, px * vx + py * vy + pz * vz, px * wx + py * wy + pz * wz
        rx, ry, rz = q[23], q[24], q[25]
        ax, ay, az = px / rx, py / ry, pz / rz
        k0 = math.sqrt(ax * ax + ay * ay + az * az)
        k1 = math.sqrt((ax / rx) ** 2 + (ay / ry) ** 2 + (az / rz) ** 2)
        d = k0 * (k0 - 1) / max(k1, 1e-6)
    elif t == T_CAPS:
        bax, bay, baz = q[23] - q[20], q[24] - q[21], q[25] - q[22]
        pax, pay, paz = x - q[20], y - q[21], z - q[22]
        h = clamp((pax * bax + pay * bay + paz * baz) / (bax * bax + bay * bay + baz * baz), 0.0, 1.0)
        dx, dy, dz = pax - bax * h, pay - bay * h, paz - baz * h
        d = math.sqrt(dx * dx + dy * dy + dz * dz) - (q[26] + (q[27] - q[26]) * h)
    elif t == T_BOX:
        px, py, pz = x - q[20], y - q[21], z - q[22]
        ux, uy, uz, vx, vy, vz = q[27], q[28], q[29], q[30], q[31], q[32]
        if ux * ux + uy * uy + uz * uz > 0:
            wx, wy, wz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            px, py, pz = px * ux + py * uy + pz * uz, px * vx + py * vy + pz * vz, px * wx + py * wy + pz * wz
        r = q[26]
        qx, qy, qz = abs(px) - q[23] + r, abs(py) - q[24] + r, abs(pz) - q[25] + r
        d = math.sqrt(max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2 + max(qz, 0.0) ** 2) \
            + min(max(qx, max(qy, qz)), 0.0) - r
    elif t == T_TORUS:  # elliptical ring: centre, normal n, in-plane axis u, radii Ru Rv, tube r
        px, py, pz = x - q[20], y - q[21], z - q[22]
        nx, ny, nz, ux, uy, uz = q[23], q[24], q[25], q[26], q[27], q[28]
        vx, vy, vz = ny * uz - nz * uy, nz * ux - nx * uz, nx * uy - ny * ux
        lx, ly, lz = px * ux + py * uy + pz * uz, px * vx + py * vy + pz * vz, px * nx + py * ny + pz * nz
        a = math.atan2(ly / q[30], lx / q[29])
        ex, ey = q[29] * math.cos(a), q[30] * math.sin(a)
        d = math.sqrt((lx - ex) ** 2 + (ly - ey) ** 2 + lz * lz) - q[31]
    elif t == T_CONE:  # flared, folded, elliptical skirt/robe between z0 and z1
        z0, z1 = q[22], q[23]
        tz = clamp((z - z0) / (z1 - z0), 0.0, 1.0)
        dx, dy = x - (q[20] + q[31] * tz), (y - (q[21] + q[32] * tz)) * q[27]
        re = math.sqrt(dx * dx + dy * dy)
        th = math.atan2(dy, dx)
        R = q[25] + (q[24] - q[25]) * (1 - tz) ** q[26] \
            + q[29] * (1 - tz) * math.sin(q[28] * th + q[30] + 0.9 * math.sin(3 * th))
        d = (re - R) * 0.8
        if q[19] > 0:
            d = abs(d) - q[19]
        d = smax(smax(d, z0 - z, 0.12), z - z1, 0.12)
    elif t == T_BRIM:
        dx, dy = x - q[20], y - q[21]
        hr = math.sqrt(dx * dx + dy * dy)
        zc = q[22] - q[25] * hr * hr + q[26] * math.sin(3 * math.atan2(dy, dx) + q[27])
        d = smax(abs(z - zc) - q[24], hr - q[23], 0.2)
    elif t == T_OCTA:
        d = (abs(x - q[20]) + abs(y - q[21]) + abs(z - q[22]) / q[24] - q[23]) * 0.5
    else:  # T_CYL: centre, unit axis, radius, half height, rounding
        px, py, pz = x - q[20], y - q[21], z - q[22]
        lz = px * q[23] + py * q[24] + pz * q[25]
        rad = math.sqrt(max(px * px + py * py + pz * pz - lz * lz, 0.0))
        r = q[28]
        dx, dz = rad - q[26] + r, abs(lz) - q[27] + r
        d = math.sqrt(max(dx, 0.0) ** 2 + max(dz, 0.0) ** 2) + min(max(dx, dz), 0.0) - r
    if q[19] > 0 and t != T_CONE:
        d = abs(d) - q[19]
    amp = q[7]
    if amp != 0:
        f, m = q[8], int(q[9])
        if m == 0:
            n = math.sin(f * x + 1.7 * math.sin(f * 0.73 * y)) * math.sin(f * 0.91 * z + 1.3 * math.sin(f * 0.6 * x)) \
                * math.sin(f * 0.8 * y + 0.5)
        elif m == 1:
            n = math.sin(f * (0.8 * x + 0.6 * y) + 0.25 * f * math.sin(0.15 * f * z))
        else:
            n = math.sin(f * z + 0.8 * math.sin(f * 0.5 * x + 0.3 * y))
        d += amp * n
    if q[10] != 0 or q[11] != 0 or q[12] != 0:
        d = smax(d, q[10] * x + q[11] * y + q[12] * z + q[13], q[18])
    if q[14] != 0 or q[15] != 0 or q[16] != 0:
        d = smax(d, q[14] * x + q[15] * y + q[16] * z + q[17], q[18])
    return d


@njit(cache=True)
def scene_sdf(P, x, y, z):
    d = 1e9
    for i in range(P.shape[0]):
        q = P[i]
        op, k = q[1], q[2]
        bd = math.sqrt((x - q[3]) ** 2 + (y - q[4]) ** 2 + (z - q[5]) ** 2) - q[6]
        if op == 0:
            if bd > d + k:
                continue
            p = part_sdf(q, x, y, z)
            d = p if d > 1e8 else smin(d, p, k)
        elif op == 1:
            if bd > -d + k:
                continue
            d = smax(d, -part_sdf(q, x, y, z), k)
        else:
            d = smax(d, part_sdf(q, x, y, z), k)
    return d


@njit(cache=True)
def nearest_part(P, x, y, z):
    """Index of the union part whose surface is closest (used to keep only visible paint)."""
    best, bi = 1e9, -1
    for i in range(P.shape[0]):
        if P[i, 1] != 0:
            continue
        v = abs(part_sdf(P[i], x, y, z))
        if v < best:
            best, bi = v, i
    return bi


@njit(parallel=True, cache=True)
def hidden(P, owner, pts, eps, cid):
    """True where a sample lies more than eps inside some other union part of a different colour
    (e.g. skin under a sleeve). cid = per-part colour id (-1 = unpainted)."""
    out = np.zeros(pts.shape[0], np.bool_)
    for i in prange(pts.shape[0]):
        x, y, z = pts[i, 0], pts[i, 1], pts[i, 2]
        for j in range(P.shape[0]):
            if j == owner[i] or P[j, 1] != 0 or cid[j] == cid[owner[i]]:
                continue
            if math.sqrt((x - P[j, 3]) ** 2 + (y - P[j, 4]) ** 2 + (z - P[j, 5]) ** 2) - P[j, 6] > 0:
                continue
            if part_sdf(P[j], x, y, z) < -eps:
                out[i] = True
                break
    return out


@njit(parallel=True, cache=True)
def eval_part(P, idx, pts):
    """One part's own field (with its clips/shell/noise) at each point."""
    out = np.empty(pts.shape[0], np.float32)
    for i in prange(pts.shape[0]):
        out[i] = part_sdf(P[idx], pts[i, 0], pts[i, 1], pts[i, 2])
    return out


@njit(parallel=True, cache=True)
def eval_list(P, pts):
    out = np.empty(pts.shape[0], np.float32)
    for i in prange(pts.shape[0]):
        out[i] = scene_sdf(P, pts[i, 0], pts[i, 1], pts[i, 2])
    return out


@njit(parallel=True, cache=True)
def eval_grid(P, x0, y0, z0, h, step, nx, ny, nz):
    out = np.empty((nx, ny, nz), np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                out[i, j, k] = scene_sdf(P, x0 + i * step * h, y0 + j * step * h, z0 + k * step * h)
    return out


@njit(parallel=True, cache=True)
def refine(P, x0, y0, z0, h, B, coarse, near, fine):
    cx, cy, cz = near.shape
    n = cx * cy * cz
    for b in prange(n):  # far blocks: uniform sign, fill with corner value
        bi, bj, bk = b // (cy * cz), (b // cz) % cy, b % cz
        if near[bi, bj, bk]:
            continue
        v = coarse[bi, bj, bk]
        for i in range(bi * B, min(bi * B + B + 1, fine.shape[0])):
            for j in range(bj * B, min(bj * B + B + 1, fine.shape[1])):
                for k in range(bk * B, min(bk * B + B + 1, fine.shape[2])):
                    fine[i, j, k] = v
    for b in prange(n):  # near blocks: exact
        bi, bj, bk = b // (cy * cz), (b // cz) % cy, b % cz
        if not near[bi, bj, bk]:
            continue
        for i in range(bi * B, min(bi * B + B + 1, fine.shape[0])):
            for j in range(bj * B, min(bj * B + B + 1, fine.shape[1])):
                for k in range(bk * B, min(bk * B + B + 1, fine.shape[2])):
                    fine[i, j, k] = scene_sdf(P, x0 + i * h, y0 + j * h, z0 + k * h)


@njit(parallel=True, cache=True)
def blend_colours(verts, Pp, C, S, tmax, reach):
    """Weights exp(-(d_i - d_near) / T_i), T_i = (1 - max(s_i, s_near)) * tmax: sharp -> Voronoi.
    Distances beyond a point's reach (its sample spacing) are penalised 4x, so small, finely sampled
    details (lacing, buttons) don't claim surface far from themselves."""
    n, m = verts.shape[0], Pp.shape[0]
    out = np.empty((n, 3), np.float32)
    nearest = np.empty(n, np.int64)
    for v in prange(n):
        d = np.empty(m, np.float32)
        near, dmin = 0, 1e30
        for i in range(m):
            dx, dy, dz = verts[v, 0] - Pp[i, 0], verts[v, 1] - Pp[i, 1], verts[v, 2] - Pp[i, 2]
            q = math.sqrt(dx * dx + dy * dy + dz * dz)
            if q > reach[i]:
                q += 4.0 * (q - reach[i])
            d[i] = q
            if d[i] < dmin:
                dmin, near = d[i], i
        r = g = b = wsum = 0.0
        for i in range(m):
            T = (1.0 - max(S[i], S[near])) * tmax + 1e-4
            e = (d[i] - dmin) / T
            if e > 30:
                continue
            w = math.exp(-e)
            r += w * C[i, 0]; g += w * C[i, 1]; b += w * C[i, 2]; wsum += w
        out[v, 0], out[v, 1], out[v, 2] = r / wsum, g / wsum, b / wsum
        nearest[v] = near
    return out, nearest


@njit(parallel=True, cache=True)
def density_field(verts, Pd, D, radius):
    """1 + max_i (D_i - 1) * smoothstep falloff over `radius` from each dense paint point."""
    n, m = verts.shape[0], Pd.shape[0]
    out = np.ones(n, np.float32)
    r2 = radius * radius
    for v in prange(n):
        best = 0.0
        for i in range(m):
            dx, dy, dz = verts[v, 0] - Pd[i, 0], verts[v, 1] - Pd[i, 1], verts[v, 2] - Pd[i, 2]
            q = dx * dx + dy * dy + dz * dz
            if q >= r2:
                continue
            t = 1.0 - math.sqrt(q) / radius
            f = (D[i] - 1.0) * t * t * (3.0 - 2.0 * t)
            if f > best:
                best = f
        out[v] = 1.0 + best
    return out
