"""Scene builder: parts -> numba table, surface paint points, meshing and colouring."""
import math
import os
import sys
import time
from contextlib import contextmanager

import numpy as np
import pyvista as pv

from sdf import (density_field, NCOL, PRM, T_ELLIP, T_CAPS, T_BOX, T_TORUS, T_CONE, T_BRIM, T_OCTA, T_CYL,
                 eval_grid, refine, eval_list, eval_part, blend_colours, hidden)

V = lambda *a: np.array(a, float)  # noqa: E731


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def rot_point(p, axis, angle, pivot=(0.0, 0.0, 3.0)):
    """Rotate a point the way Scene.rotated rotates parts."""
    k = unit(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    Rm = np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K
    pv_ = np.asarray(pivot, float)
    return pv_ + Rm @ (np.asarray(p, float) - pv_)


def perp_frame(n):
    """Two unit vectors orthogonal to n (and to each other)."""
    n = unit(n)
    u = unit(np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0]))
    return u, np.cross(n, u)


def hexrgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def shade(h, f):
    """Darken (f<1) or lighten (f>1) a hex colour."""
    r, g, b = hexrgb(h)
    if f < 1:
        r, g, b = r * f, g * f, b * f
    else:
        r, g, b = (1 - (1 - r) / f, 1 - (1 - g) / f, 1 - (1 - b) / f)
    return "#%02x%02x%02x" % tuple(int(min(max(c, 0), 1) * 255 + 0.5) for c in (r, g, b))


_HERE = os.path.dirname(os.path.abspath(__file__))
_NOT_MODEL = {"scene.py", "sdf.py", "materials.py", "palette.py", "schemes.py", "build.py"}
_CODE_TAG = {}  # code object -> its name if it is model code (a tools/minis module), else ""


def _code_tag(co):
    r = _CODE_TAG.get(co)
    if r is None:
        fn = co.co_filename
        r = co.co_name if (os.path.dirname(os.path.abspath(fn)) == _HERE and os.path.basename(fn) not in _NOT_MODEL
                           and not co.co_name.startswith("<") and co.co_name not in ("inner", "wrapper")) else ""
        _CODE_TAG[co] = r
    return r


def auto_tag(depth=2):
    """The model-code functions on the call stack, outermost first ("barbarian/figure/arm/axe"): which part a
    paint sample came from. Frames outside tools/minis model modules (scene.py, the drivers, lambdas) are skipped."""
    f, names = sys._getframe(depth), []
    while f is not None:
        r = _code_tag(f.f_code)
        if r:
            names.append(r)
        f = f.f_back
    return "/".join(reversed(names))


MAX_CELLS = 60e6  # dense voxel budget per build (~240 MB of float32); larger scenes get coarser voxels


class Scene:
    def __init__(self, spacing=0.3):
        self.rows, self.samples, self.extra = [], [], []
        self.spacing = spacing
        self.density = 1.0  # mesh density factor (1-2) carried by paint points added now
        self.mats = {}  # colour -> material name (see materials.py); unlisted colours are matte
        self.textures = {}  # colour -> default surface noise (fur, scales, bark, stone)
        self.group = "figure"  # which output part new rows belong to (see part() / select())
        self.row_group, self.extra_group = [], []
        self.floor = None  # base underside z, set by base(); nothing may extend below it
        self.base_top = None  # base top z, set by base(); the figure alone is cut flat here
        self.clip_z = None  # when set, everything below this z is cut away (applied in table)
        self.keep_pieces = False  # keep every sizeable piece, not just the largest (figure cut off its base)
        self.tags = []  # explicit part tags (sc.tag("shield")), stored with every paint sample after the auto tag
        self._scheme, self.scheme_read = None, False  # colour scheme being laid out (see the scheme property)

    @property
    def scheme(self):
        """The colour scheme being painted (None for the build). Model code may branch on it to lay paint out
        differently (a quartered tabard, warpaint), but must never change geometry: schemes.py asserts the
        part table matches the build. Reading it marks the model as having layout branches."""
        self.scheme_read = True
        return self._scheme

    @scheme.setter
    def scheme(self, v):
        self._scheme = v

    @contextmanager
    def tag(self, *names):
        """Paint added inside carries these part tags (nestable), for scheme rules: with sc.tag("shield"): ..."""
        n = len(self.tags)
        self.tags.extend(names)
        try:
            yield
        finally:
            del self.tags[n:]

    def _tag(self):
        t = auto_tag(3)
        return t + "|" + "/".join(self.tags) if self.tags else t

    @contextmanager
    def part(self, g):
        """Rows added inside belong to output part g ("base" or "figure"), for split output."""
        old, self.group = self.group, g
        try:
            yield
        finally:
            self.group = old

    def select(self, groups):
        """A copy holding only the rows of the given parts ("base", "figure"), cut at the right floor."""
        groups = set(groups)
        out = Scene(self.spacing)
        out.mats, out.textures = dict(self.mats), dict(self.textures)
        out.floor, out.base_top = self.floor, self.base_top
        remap = {}
        for i, (row, g) in enumerate(zip(self.rows, self.row_group)):
            if g in groups:
                remap[i] = len(out.rows)
                out.rows.append(row.copy()); out.row_group.append(g)
        out.samples = [(remap[s[0]], *s[1:]) for s in self.samples if s[0] in remap]
        out.extra = [e for e, g in zip(self.extra, self.extra_group) if g in groups]
        out.extra_group = [g for g in self.extra_group if g in groups]
        if groups == {"figure"} and self.base_top is not None:
            out.clip_z = self.base_top  # sits flat where the base top was
            out.keep_pieces = True  # e.g. kraken arms rising separately out of the sea
        else:
            out.clip_z = self.floor
        return out

    @contextmanager
    def dense(self, d):
        """Parts/points added inside get mesh density factor d (1 = base, 2 = twice the triangles per area).

        WARNING: don't abuse this. Save it for small areas of real importance (faces, hands, maybe a key
        prop detail). The triangle budget is fixed, so every dense area takes triangles from the rest of the
        figure: mark too much and the dense parts gain nothing while robes, bases and props go faceted.
        Keep the dense total to roughly 10-15% of the surface; the build prints the actual share."""
        old, self.density = self.density, d
        olds, self.spacing = self.spacing, self.spacing / d  # dense areas also get finer paint sampling
        try:
            yield
        finally:
            self.density, self.spacing = old, olds

    @contextmanager
    def detail(self, spacing):
        """Finer paint-sample spacing for parts added inside (thin brows, hairlines); no mesh-density change."""
        olds, self.spacing = self.spacing, min(self.spacing, spacing)
        try:
            yield
        finally:
            self.spacing = olds

    @contextmanager
    def scheme_detail(self, spacing):
        """Finer paint sampling only while a colour scheme is painted (sc.scheme set), so a scheme's pattern
        edges (chevrons, stripes, quarters) come out crisp on this part. The build, its mesh and its colours are
        unchanged; the model is re-run per scheme (as for any layout branch)."""
        if self.scheme is None:
            yield
        else:
            with self.detail(spacing):
                yield

    # ---------------- core ----------------
    def _add(self, t, params, centre, radius, samples, colour, sharp, op="u", k=0.2,
             noise=None, clip=None, clip2=None, clipk=0.1, shell=0.0, mat=None):
        row = np.zeros(NCOL, np.float32)
        row[0] = t
        row[1] = {"u": 0, "s": 1, "i": 2}[op]
        row[2] = max(k, 1e-4)
        amp = 0.0
        if noise is None and colour in self.textures:
            noise = self.textures[colour]
        if noise:
            amp, f, mode = noise
            row[7], row[8], row[9] = amp, f, mode
        row[3:6] = centre
        row[6] = radius + abs(amp) + shell + 0.3
        for j, c in enumerate((clip, clip2)):
            if c is not None:
                n, p0 = unit(c[0]), np.asarray(c[1], float)  # plane through p0, removing the n side
                row[10 + 4 * j:13 + 4 * j] = n
                row[13 + 4 * j] = -n.dot(p0)
        row[18] = clipk
        row[19] = shell
        row[PRM:PRM + len(params)] = params
        self.rows.append(row)
        self.row_group.append(self.group)
        if colour is not None and samples is not None and len(samples):
            if shell:
                samples = samples  # outer surface approx; filtered later
            self.samples.append((len(self.rows) - 1, np.asarray(samples, np.float32), colour, sharp, self.density, mat,
                                 self.spacing, self._tag()))
        return len(self.rows) - 1

    def point(self, p, colour, sharp=1.0, density=None, mat=None):
        """A hand-placed paint point."""
        self.extra.append((*p, colour, sharp, self.density if density is None else density, mat, 0.15, self._tag(),
                           self.group))
        self.extra_group.append(self.group)

    def daub(self, pts, direction, colour, width=0.5, spacing=0.08, sharp=0.97, mat=None, reach=8.0):
        """Paint only (no geometry): a stroke of `width` mm along the polyline pts, laid on the first surface
        found looking from each point along `direction` (so start the points in front of the surface). For warpaint, tattoos, sigils,
        typically inside a layout branch (if sc.scheme == ...). Call it after the parts it paints exist."""
        d = unit(direction)
        pts = [np.asarray(p, float) for p in pts]
        for a, b in zip(pts, pts[1:]):
            L = np.linalg.norm(b - a)
            u = (b - a) / max(L, 1e-9)
            w = np.cross(d, u)
            w = w / max(np.linalg.norm(w), 1e-9)
            for t in np.arange(0, L + 1e-6, spacing):
                for o in np.arange(-width / 2, width / 2 + 1e-6, spacing):
                    q = self.surface(a + u * t + w * o, d, reach=reach)
                    if q is not None:
                        self.point(q - d * 0.01, colour, sharp=sharp, mat=mat)

    def texture(self, noise, *colours):
        """Default surface noise (amp, freq, mode) for parts of these colours, e.g. fur = (0.06, 6, 1)."""
        for c in colours:
            self.textures[c] = noise

    @contextmanager
    def scaled(self, s, pivot=(0.0, 0.0, 3.0)):
        """Everything added inside is scaled by s about pivot (default: base-top centre).
        Lets the humanoid rig make goblins (0.6), dwarves (0.8) or ogres (1.3). Probes inside the block
        see unscaled parts; joints (Figure.J) need scale_joints() afterwards."""
        r0, s0, e0 = len(self.rows), len(self.samples), len(self.extra)
        yield
        pv_ = np.asarray(pivot, float)
        P = lambda q: pv_ + s * (np.asarray(q, float) - pv_)  # noqa: E731
        for i in range(r0, len(self.rows)):
            row = self.rows[i]
            t, q = int(row[0]), row[PRM:]
            row[3:6] = P(row[3:6]); row[6] *= s; row[2] *= s
            row[7] *= s
            if row[8]:
                row[8] /= s
            for j in (10, 14):
                n = row[j:j + 3]
                if np.any(n):
                    row[j + 3] = s * row[j + 3] + (s - 1) * n.dot(pv_)
            row[18] *= s; row[19] *= s
            if t == T_ELLIP:
                q[0:3] = P(q[0:3]); q[3:6] *= s
            elif t == T_CAPS:
                q[0:3] = P(q[0:3]); q[3:6] = P(q[3:6]); q[6:8] *= s
            elif t == T_BOX:
                q[0:3] = P(q[0:3]); q[3:7] *= s
            elif t == T_TORUS:
                q[0:3] = P(q[0:3]); q[9:12] *= s
            elif t == T_CONE:
                q[0:2] = P([q[0], q[1], 0])[:2]; q[2] = P([0, 0, q[2]])[2]; q[3] = P([0, 0, q[3]])[2]
                q[4:6] *= s; q[9] *= s; q[11:13] *= s
            elif t == T_BRIM:
                q[0:3] = P(q[0:3]); q[3:5] *= s; q[5] /= s; q[6] *= s
            elif t == T_OCTA:
                q[0:3] = P(q[0:3]); q[3] *= s
            elif t == T_CYL:
                q[0:3] = P(q[0:3]); q[6:9] *= s
        for i in range(s0, len(self.samples)):
            idx, pts, *rest = self.samples[i]
            self.samples[i] = (idx, (pv_ + s * (pts - pv_)).astype(np.float32), *rest)
        for i in range(e0, len(self.extra)):
            x = self.extra[i]
            self.extra[i] = (*P(x[:3]), *x[3:])

    @contextmanager
    def rotated(self, axis, angle, pivot=(0.0, 0.0, 3.0)):
        """Everything added inside is turned by angle (radians) about axis through pivot: tilt a whole creature
        for drama. Skirt cones, brims and octahedra are axis-locked: only their centres move. Probes inside the
        block see unrotated parts; returned joints are not rotated (use rot_point)."""
        r0, s0, e0 = len(self.rows), len(self.samples), len(self.extra)
        yield
        k = unit(axis)
        K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        Rm = np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K
        pv_ = np.asarray(pivot, float)
        P = lambda q: pv_ + Rm @ (np.asarray(q, float) - pv_)  # noqa: E731
        for i in range(r0, len(self.rows)):
            row = self.rows[i]
            t, q = int(row[0]), row[PRM:]
            row[3:6] = P(row[3:6])
            for j in (10, 14):  # clip planes n.x + d = 0
                n = row[j:j + 3].astype(float)
                if np.any(n):
                    n2 = Rm @ n
                    row[j + 3] = row[j + 3] + n.dot(pv_) - n2.dot(pv_)
                    row[j:j + 3] = n2
            if t in (T_ELLIP, T_BOX):
                o = 6 if t == T_ELLIP else 7
                q[0:3] = P(q[0:3])
                u, v = q[o:o + 3].astype(float), q[o + 3:o + 6].astype(float)
                if not np.any(u):
                    u, v = np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
                q[o:o + 3], q[o + 3:o + 6] = Rm @ u, Rm @ v
            elif t == T_CAPS:
                q[0:3] = P(q[0:3]); q[3:6] = P(q[3:6])
            elif t == T_TORUS:
                q[0:3] = P(q[0:3]); q[3:6] = Rm @ q[3:6]; q[6:9] = Rm @ q[6:9]
            elif t == T_CYL:
                q[0:3] = P(q[0:3]); q[3:6] = Rm @ q[3:6]
            elif t in (T_BRIM, T_OCTA):
                q[0:3] = P(q[0:3])
            elif t == T_CONE:
                c0 = P([q[0], q[1], (q[2] + q[3]) / 2]) - np.array([q[0], q[1], (q[2] + q[3]) / 2])
                q[0] += c0[0]; q[1] += c0[1]; q[2] += c0[2]; q[3] += c0[2]
        for i in range(s0, len(self.samples)):
            idx, pts, *rest = self.samples[i]
            self.samples[i] = (idx, (pv_ + (pts - pv_) @ Rm.T).astype(np.float32), *rest)
        for i in range(e0, len(self.extra)):
            x = self.extra[i]
            self.extra[i] = (*P(x[:3]), *x[3:])

    def material(self, name, *colours):
        """Paint these colours with a material (metal, gloss, satin, leather, skin, glow, matte).
        A part's own mat= overrides this."""
        from materials import ID
        assert name in ID, name
        for c in colours:
            self.mats[c] = name

    # ---------------- primitives ----------------
    def ellipsoid(self, c, r, colour=None, sharp=0.85, axes=None, **kw):
        c, r = np.asarray(c, float), np.asarray(r, float)
        params = [*c, *r, 0, 0, 0, 0, 0, 0]
        if axes is not None:
            u, v = unit(axes[0]), unit(axes[1])
            v = unit(v - u * u.dot(v))
            params[6:12] = [*u, *v]
        n = int(max(12, 4 * math.pi * (r.prod() ** (2 / 3)) / self.spacing ** 2))
        g = np.pi * (3 - np.sqrt(5)) * np.arange(n)
        zz = 1 - 2 * (np.arange(n) + 0.5) / n
        rr = np.sqrt(1 - zz * zz)
        loc = np.stack([rr * np.cos(g) * r[0], rr * np.sin(g) * r[1], zz * r[2]], 1)
        if axes is not None:
            w = np.cross(u, v)
            loc = loc[:, :1] * u + loc[:, 1:2] * v + loc[:, 2:3] * w
        shell = kw.get("shell", 0.0)
        if shell:
            loc *= (1 + shell / r.min())
        return self._add(T_ELLIP, params, c, r.max(), c + loc, colour, sharp, **kw)

    def sphere(self, c, r, colour=None, **kw):
        return self.ellipsoid(c, (r, r, r), colour, **kw)

    def capsule(self, a, b, ra, rb=None, colour=None, sharp=0.85, **kw):
        a, b = np.asarray(a, float), np.asarray(b, float)
        rb = ra if rb is None else rb
        L = np.linalg.norm(b - a)
        ax = (b - a) / max(L, 1e-9)
        u, v = perp_frame(ax)
        pts = []
        nr = max(2, int(L / self.spacing) + 1)
        for t in np.linspace(0, 1, nr):
            r = ra + (rb - ra) * t
            m = max(6, int(2 * math.pi * r / self.spacing))
            ang = np.linspace(0, 2 * math.pi, m, endpoint=False)
            pts.append(a + (b - a) * t + r * (np.outer(np.cos(ang), u) + np.outer(np.sin(ang), v)))
        for end, r, s in ((a, ra, -1), (b, rb, 1)):  # cap tips
            pts.append([end + s * ax * r])
        pts = np.vstack(pts)
        return self._add(T_CAPS, [*a, *b, ra, rb], (a + b) / 2, L / 2 + max(ra, rb), pts, colour, sharp, **kw)

    def chain(self, pts, radii, colour=None, k=0.25, sharp=0.85, **kw):
        for i in range(len(pts) - 1):
            self.capsule(pts[i], pts[i + 1], radii[i], radii[i + 1], colour, sharp=sharp, k=k, **kw)

    def box(self, c, half, round_=0.1, colour=None, sharp=0.9, axes=None, **kw):
        c, half = np.asarray(c, float), np.asarray(half, float)
        params = [*c, *half, round_, 0, 0, 0, 0, 0, 0]
        u, v = np.eye(3)[0], np.eye(3)[1]
        if axes is not None:
            u = unit(axes[0]); v = unit(np.asarray(axes[1], float) - u * u.dot(axes[1]))
            params[7:13] = [*u, *v]
        w = np.cross(u, v)
        pts = []
        for axis, (e1, e2) in enumerate(((1, 2), (0, 2), (0, 1))):
            for s in (-1, 1):
                a1 = np.linspace(-half[e1], half[e1], max(2, int(2 * half[e1] / self.spacing) + 1))
                a2 = np.linspace(-half[e2], half[e2], max(2, int(2 * half[e2] / self.spacing) + 1))
                A1, A2 = np.meshgrid(a1, a2)
                loc = np.zeros((A1.size, 3))
                loc[:, axis] = s * half[axis]
                loc[:, e1], loc[:, e2] = A1.ravel(), A2.ravel()
                pts.append(loc)
        loc = np.vstack(pts)
        pts = c + loc[:, :1] * u + loc[:, 1:2] * v + loc[:, 2:3] * w
        return self._add(T_BOX, params, c, np.linalg.norm(half), pts, colour, sharp, **kw)

    def torus(self, c, normal, Ru, r, Rv=None, u=None, colour=None, sharp=0.9, **kw):
        c, n = np.asarray(c, float), unit(normal)
        Rv = Ru if Rv is None else Rv
        if u is None:
            u, _ = perp_frame(n)
            if abs(n[2]) > 0.7:  # horizontal ring: keep u along X so Ru/Rv mean width/depth
                u = unit(np.array([1.0, 0, 0]) - n * n[0])
        u = unit(np.asarray(u, float) - n * n.dot(u))
        v = np.cross(n, u)
        m = max(12, int(2 * math.pi * max(Ru, Rv) / self.spacing))
        k2 = max(6, int(2 * math.pi * r / self.spacing))
        a, b = np.meshgrid(np.linspace(0, 2 * math.pi, m, endpoint=False), np.linspace(0, 2 * math.pi, k2, endpoint=False))
        a, b = a.ravel(), b.ravel()
        ring = np.outer(Ru * np.cos(a), u) + np.outer(Rv * np.sin(a), v)
        radial = np.outer(np.cos(a), u) + np.outer(np.sin(a), v)
        pts = c + ring + r * (radial * np.cos(b)[:, None] + n * np.sin(b)[:, None])
        return self._add(T_TORUS, [*c, *n, *u, Ru, Rv, r], c, max(Ru, Rv) + r, pts, colour, sharp, **kw)

    def cone(self, cx, cy, z0, z1, r0, r1, colour=None, expo=1.6, squash=1.15, folds=7, famp=0.4,
             phase=0.0, lean=(0, 0), sharp=0.8, **kw):
        params = [cx, cy, z0, z1, r0, r1, expo, squash, folds, famp, phase, lean[0], lean[1]]
        pts = []
        for z in np.arange(z0, z1 + 1e-6, self.spacing):
            tz = (z - z0) / (z1 - z0)
            m = max(12, int(2 * math.pi * r0 / self.spacing))
            th = np.linspace(-math.pi, math.pi, m, endpoint=False)
            R = r1 + (r0 - r1) * (1 - tz) ** expo + famp * (1 - tz) * np.sin(folds * th + phase + 0.9 * np.sin(3 * th))
            R = R + kw.get("shell", 0.0) / 0.8
            pts.append(np.stack([cx + lean[0] * tz + R * np.cos(th), cy + lean[1] * tz + R * np.sin(th) / squash,
                                 np.full(m, z)], 1))
        c = (cx + lean[0] / 2, cy + lean[1] / 2, (z0 + z1) / 2)
        rad = math.hypot((z1 - z0) / 2, max(r0, r1) + famp + abs(lean[0]) + abs(lean[1]))
        return self._add(T_CONE, params, c, rad, np.vstack(pts), colour, sharp, **kw)

    def brim(self, c, R, thick, droop=0.03, wave=0.1, phase=0.0, colour=None, sharp=0.85, **kw):
        c = np.asarray(c, float)
        pts = []
        for rr in np.arange(0, R, self.spacing):
            m = max(6, int(2 * math.pi * rr / self.spacing))
            th = np.linspace(-math.pi, math.pi, m, endpoint=False)
            zc = c[2] - droop * rr * rr + wave * np.sin(3 * th + phase)
            for s in (-1, 1):
                pts.append(np.stack([c[0] + rr * np.cos(th), c[1] + rr * np.sin(th), zc + s * thick], 1))
        return self._add(T_BRIM, [*c, R, thick, droop, wave, phase], c, R + droop * R * R + 1, np.vstack(pts),
                         colour, sharp, **kw)

    def octa(self, c, size, zstretch=1.8, colour=None, sharp=1.0, **kw):
        c = np.asarray(c, float)
        pts = [c + d for d in ([size, 0, 0], [-size, 0, 0], [0, size, 0], [0, -size, 0],
                               [0, 0, size * zstretch], [0, 0, -size * zstretch])]
        pts += [c + np.array([sx, sy, sz * zstretch]) * size / 3 for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        return self._add(T_OCTA, [*c, size, zstretch], c, size * zstretch, np.array(pts), colour, sharp, **kw)

    def cylinder(self, c, axis, r, half_h, round_=0.3, colour=None, sharp=0.9, **kw):
        c, n = np.asarray(c, float), unit(axis)
        u, v = perp_frame(n)
        pts = []
        for h in np.linspace(-half_h, half_h, max(2, int(2 * half_h / self.spacing) + 1)):
            m = max(12, int(2 * math.pi * r / self.spacing))
            a = np.linspace(0, 2 * math.pi, m, endpoint=False)
            pts.append(c + n * h + r * (np.outer(np.cos(a), u) + np.outer(np.sin(a), v)))
        for rr in np.arange(0, r, self.spacing):
            m = max(6, int(2 * math.pi * rr / self.spacing))
            a = np.linspace(0, 2 * math.pi, m, endpoint=False)
            for s in (-1, 1):
                pts.append(c + n * s * half_h + rr * (np.outer(np.cos(a), u) + np.outer(np.sin(a), v)))
        return self._add(T_CYL, [*c, *n, r, half_h, round_], c, math.hypot(r, half_h), np.vstack(pts),
                         colour, sharp, **kw)

    # ---------------- build ----------------
    @property
    def table(self):
        rows = self.rows
        if self.clip_z is not None:  # one sharp intersect with the half-space above clip_z, applied last
            if getattr(self, "_clip_cache", (None,))[0] != self.clip_z:
                n = len(self.rows)
                half = (400.0, 400.0, 150.0)  # direct row: box() would sample its whole surface for paint
                self._add(T_BOX, [0, 0, self.clip_z + 150.0, *half, 0, 0, 0, 0, 0, 0, 0], (0, 0, self.clip_z + 150.0),
                          float(np.linalg.norm(half)), None, None, 1.0, op="i", k=1e-4)
                self._clip_cache = (self.clip_z, self.rows.pop())
                self.row_group.pop()
                assert len(self.rows) == n
            rows = rows + [self._clip_cache[1]]
        return np.vstack(rows).astype(np.float32)

    def bounds(self):
        P = self.table
        U = P[P[:, 1] == 0]
        lo = (U[:, 3:6] - U[:, 6:7]).min(0)
        hi = (U[:, 3:6] + U[:, 6:7]).max(0)
        lo = np.maximum(lo, [-100, -100, -0.6 if self.clip_z is None else self.clip_z - 0.3])  # models may overhang their bases (wings, tails, vehicles)
        hi = np.minimum(hi, [100, 100, 90])
        return lo - 0.4, hi + 0.4

    def surface(self, p, direction=(0, 1, 0), reach=6.0, step=0.02):
        """First point where a ray from p along `direction` enters the scene built so far, or None.
        Handy for sitting buttons, badges etc. on clothing whose exact depth isn't known."""
        d = unit(direction)
        t = np.arange(0, reach, step, dtype=np.float32)
        pts = (np.asarray(p, np.float32) + t[:, None] * d.astype(np.float32)).astype(np.float32)
        inside = eval_list(self.table, pts) < 0
        return pts[np.argmax(inside)].astype(float) if inside.any() else None

    def paint_points(self, eps=0.02):
        """Keep each part's samples that lie on the final surface and aren't buried inside another part.
        Each: (x, y, z, hex, sharp, density, material or None, reach, tag, group)."""
        P = self.table
        cols = {}
        cid = np.full(len(P), -1, np.int64)
        for idx, _, col, *_ in self.samples:
            cid[idx] = cols.setdefault(col, len(cols))
        solid = P.copy()
        solid[:, 19] = 0.0  # a shell's hollow (hood, cloak, armour plate) hides what's inside it
        out = []
        for idx, pts, col, sharp, dens, mat, spc, tag in self.samples:
            if P[idx, 19] > 0:  # shell: project samples onto the visible outer face (solid field == shell)
                e = np.float32(0.01)
                g = np.stack([eval_part(solid, idx, pts + off) - eval_part(solid, idx, pts - off)
                              for off in np.eye(3, dtype=np.float32) * e], 1)
                g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
                pts = (pts + g * (P[idx, 19] - eval_part(solid, idx, pts))[:, None]).astype(np.float32)
            d = eval_list(P, pts)
            keep = (d > -0.3) & (d < 0.3) & (np.abs(eval_part(P, idx, pts)) < 0.06)  # on its own (clipped) surface
            if P[idx, 1] == 0:
                keep &= ~hidden(solid, np.full(len(pts), idx, np.int64), pts, eps, cid)
            g = self.row_group[idx]
            out += [(*p, col, sharp, dens, mat, spc, tag, g) for p in pts[keep]]
        return out + list(self.extra)

    @staticmethod
    def decimate(mesh, target_tris, Pp, Dp, radius, levels=(2.0, 1.75, 1.5, 1.25, 1.0)):
        """Quadric edge collapse, then extra collapsing of lower-density bands (selected faces only),
        so an area of density factor D ends with ~D/1 the triangles per area of a density-1 area.
        (No global pass after the bands: quadric collapse equalises error and would eat dense areas first.)"""
        import pymeshlab as ml
        V = np.asarray(mesh.points, np.float64)
        F = np.asarray(mesh.faces).reshape(-1, 4)[:, 1:].astype(np.int32)
        hot = Dp > 1.0
        dens = density_field(V.astype(np.float32), Pp[hot], Dp[hot], radius) if hot.any() else np.ones(len(V), np.float32)
        ms = ml.MeshSet()
        ms.add_mesh(ml.Mesh(vertex_matrix=V, face_matrix=F, v_scalar_array=dens.astype(np.float64)))
        kw = dict(qualitythr=0.4, preservenormal=True, preservetopology=True, optimalplacement=True, autoclean=True)
        lv = np.array(levels)
        if hot.any():
            n0 = min(2 * target_tris, mesh.n_cells)
            ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n0), **kw)
            m = ms.current_mesh()
            band = np.abs(m.vertex_scalar_array()[m.face_matrix()].mean(1)[:, None] - lv[None]).argmin(1)
            ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target_tris / (lv[band] / lv[0]).mean()), **kw)
            for hi, lo in zip(lv, lv[1:]):
                ms.compute_selection_by_condition_per_face(condselect=f"(q0+q1+q2)/3 < {(hi + lo) / 2}")
                ns = ms.current_mesh().selected_face_number()
                if ns:  # with selected=True the target counts selected faces
                    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(ns * lo / hi), selected=True, **kw)
            ms.set_selection_none()
        else:
            ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target_tris), **kw)
        m = ms.current_mesh()
        f = m.face_matrix()
        out = pv.PolyData(m.vertex_matrix(), faces=np.hstack([np.full((len(f), 1), 3), f]).ravel())
        return out, m.vertex_scalar_array().astype(np.float32)

    def build(self, h=0.15, target_tris=60000, block=8, margin=2.0, tmax=1.2, dense_radius=1.2,
              verbose=True):
        P = self.table
        lo, hi = self.bounds()
        t0 = time.perf_counter()
        cells = np.prod((hi - lo) / h)
        if cells > MAX_CELLS:  # big creatures and vehicles: coarser voxels instead of running out of memory
            h *= (cells / MAX_CELLS) ** (1 / 3)
            if verbose:
                print(f"  large scene: voxel size raised to {h:.3f} mm")
        n = [int(math.ceil((hi[a] - lo[a]) / h / block)) * block + 1 for a in range(3)]
        nc = [(n[a] - 1) // block + 1 for a in range(3)]
        coarse = eval_grid(P, lo[0], lo[1], lo[2], h, block, *nc)
        c = coarse
        corners = np.stack([c[:-1, :-1, :-1], c[1:, :-1, :-1], c[:-1, 1:, :-1], c[:-1, :-1, 1:],
                            c[1:, 1:, :-1], c[1:, :-1, 1:], c[:-1, 1:, 1:], c[1:, 1:, 1:]])
        reach = margin * block * h * math.sqrt(3) / 2
        near = (corners.min(0) < reach) & (corners.max(0) > -reach)
        fine = np.empty(n, np.float32)
        refine(P, lo[0], lo[1], lo[2], h, block, coarse, near, fine)
        t1 = time.perf_counter()
        grid = pv.ImageData(dimensions=fine.shape, spacing=(h, h, h), origin=lo)
        grid.point_data["sdf"] = fine.ravel(order="F")

        def faces_only(m):
            return pv.PolyData(m.points, faces=m.faces).triangulate().clean()

        mesh = faces_only(grid.contour([0.0], scalars="sdf", method="flying_edges"))
        parts = mesh.connectivity("all")
        sizes = np.bincount(np.asarray(parts.point_data["RegionId"]).astype(int))
        if self.keep_pieces:
            rid = np.asarray(parts.point_data["RegionId"]).astype(int)
            keep = np.flatnonzero(sizes > 300)
            mesh = faces_only(parts.extract_points(np.isin(rid, keep), adjacent_cells=False)
                              .extract_surface(algorithm="dataset_surface"))
            sizes = sizes[:1]
        if len(sizes) > 1 and np.sort(sizes)[-2] > 300:  # any real prop, not just meshing crumbs
            rid = np.asarray(parts.point_data["RegionId"]).astype(int)
            body = faces_only(mesh.connectivity("largest").extract_surface(algorithm="dataset_surface"))
            for r in np.argsort(sizes)[::-1][1:]:
                if sizes[r] <= 300:
                    break
                P_ = parts.points[rid == r]
                # a piece wholly inside the body is the wall of a sealed air pocket (e.g. under a breastplate):
                # invisible, and dropping it makes the print solid. Only pieces outside the body are lost props.
                probe = pv.PolyData(P_[:: max(1, len(P_) // 24)])
                inside = np.asarray(probe.select_enclosed_points(body, check_surface=False)["SelectedPoints"])
                if inside.mean() > 0.9:
                    continue
                print(f"  WARNING: dropped a floating piece of {sizes[r]:,} verts at "
                      f"{np.round(P_.min(0), 1)}..{np.round(P_.max(0), 1)}: join it to the body")
        if not self.keep_pieces:
            mesh = faces_only(mesh.connectivity("largest").extract_surface(algorithm="dataset_surface"))
        raw = mesh.n_cells
        mesh = mesh.smooth_taubin(n_iter=15, pass_band=0.12)
        pts = self.paint_points()
        Pp = np.array([p[:3] for p in pts], np.float32)
        Dp = np.array([p[5] for p in pts], np.float32)
        dens = None
        if target_tris and mesh.n_cells > target_tris:
            mesh, dens = self.decimate(mesh, target_tris, Pp, Dp, dense_radius)
        t2 = time.perf_counter()
        C = np.array([hexrgb(p[3]) for p in pts], np.float32)
        S = np.array([p[4] for p in pts], np.float32)
        lin = np.where(C <= 0.04045, C / 12.92, ((C + 0.055) / 1.055) ** 2.4).astype(np.float32)
        reach = np.array([max(p[7], 0.05) for p in pts], np.float32)
        out, nearest = blend_colours(np.asarray(mesh.points, np.float32), Pp, lin, S, tmax, reach)
        self.last_paint = (pts, nearest)  # for the palette sidecar (palette.write_pal)
        from materials import ID
        M = np.array([ID[p[6] or self.mats.get(p[3], "matte")] for p in pts], np.uint8)
        mesh.point_data["material"] = M[nearest]
        srgb = np.where(out <= 0.0031308, out * 12.92, 1.055 * np.clip(out, 0, None) ** (1 / 2.4) - 0.055)
        mesh.point_data["RGB"] = (np.clip(srgb, 0, 1) * 255 + 0.5).astype(np.uint8)
        t3 = time.perf_counter()
        if verbose:
            print(f"  {len(self.rows)} parts | sdf {t1-t0:.1f}s ({near.mean()*100:.0f}% refined) | "
                  f"mesh {raw:,}->{mesh.n_cells:,} tris {t2-t1:.1f}s, open edges {mesh.n_open_edges} | "
                  f"paint {len(pts):,} pts {t3-t2:.1f}s")
            if dens is not None:
                print("  density factor:", " ".join(f">={q}: {(dens >= q).mean()*100:.0f}% of verts" for q in (1.25, 1.5, 1.75)))
        return mesh
