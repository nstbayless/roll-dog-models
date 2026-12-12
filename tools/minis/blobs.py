"""Blob creatures. Faces -Y on a base whose top is at z = 3 (see GUIDE.md).
  fluffball  a big pudgy pear-shaped white furball with long floppy bunny ears, huge glossy eyes and a wide grin
             full of sharp teeth: adorable, and a little bit hungry
"""
import numpy as np

from body import base
from scene import unit, perp_frame
from characters2 import _beast_fig

FUR, FUR_SH, FUR_DK = "#f3f0ea", "#e6ddd0", "#d8ccba"  # soft white, warm cream in the shadows
EYE, SHINE, MOUTH, TONGUE, TEETH, PINK = "#140e16", "#ffffff", "#6e1e30", "#c04a62", "#f6f2e6", "#e8aab4"


def _hit(sc, p, d):
    return sc.surface(p, d, reach=30.0)


def fluffball(sc):
    """A large, pudgy, pear-shaped white furball: squat and wide at the bottom, narrowing to a round crown, two long
    ears flopping over at the tips, tiny stubby feet, enormous glossy eyes and a wide open grin with rows of
    needle teeth."""
    sc.material("gloss", EYE, SHINE)
    sc.material("satin", TEETH, TONGUE)
    sc.texture((0.06, 3.0, 1), FUR, FUR_SH, FUR_DK)
    base(sc, ground="#6a7a44", radius=13, grass="#5d7a33", rocks=[(-10, 7, 1.6, 1.3, 0.7)],
         tufts=[(10, 6, 5, 1.2), (-10, -6, 4, 1.0)])
    # ---- the body: a pear, lumpy with fluff
    sc.ellipsoid((0, 0.6, 9.4), (9.2, 8.6, 6.6), FUR, k=3.0, noise=(0.2, 2.2, 0))
    sc.ellipsoid((0, 0.0, 15.6), (7.0, 6.6, 5.6), FUR, k=3.0, noise=(0.15, 1.4, 0))
    sc.ellipsoid((0, -0.3, 20.6), (4.8, 4.5, 4.0), FUR, k=2.6, noise=(0.12, 1.6, 0))
    sc.ellipsoid((0, 0.8, 4.4), (8.4, 7.8, 1.6), FUR_SH, k=1.6)  # warm shadowed bottom where it squashes down
    # ---- the mouth: a wide grin carved across the front, dark pink inside
    mz, mw, mh = 12.0, 5.6, 1.7
    sc.ellipsoid((0, -8.0, mz), (mw, 3.2, mh), None, op="s", k=0.5)
    for s_ in (-1, 1):  # corners curling up into a smile
        sc.ellipsoid((s_ * (mw - 0.2), -7.0, mz + 0.6), (1.0, 2.2, 0.9), None, op="s", k=0.4)
    sc.ellipsoid((0, -4.2, mz), (mw - 0.2, 1.2, mh + 0.2), MOUTH, k=0.05)  # the throat: lines the back of the grin
    sc.ellipsoid((0, -5.6, mz - 1.0), (3.2, 1.8, 0.8), TONGUE, k=0.06)  # tongue lolling in the bottom
    # paint the inside of the grin through probes (parts inside the carved body don't keep their own paint)
    tc, tr = np.array([0, -5.6, mz - 1.0]), np.array([3.2, 1.8, 0.8])
    with sc.detail(0.12):
        for x in np.arange(-mw + 0.4, mw - 0.35, 0.22):
            for z in np.arange(mz - mh, mz + mh + 0.01, 0.22):
                q = _hit(sc, (x, -20, z), (0, 1, 0))
                if q is not None and q[1] > -6.7:
                    inside = np.sum(((q - tc) / (tr + 0.25)) ** 2) < 1.0
                    sc.point(q, TONGUE if inside else MOUTH)
    for row, (sgn_z, n, ln) in enumerate(((1, 9, 1.7), (-1, 8, 1.3))):  # needle teeth, upper and lower rows
        for x in np.linspace(-mw + 0.9, mw - 0.9, n):
            ez = mz + sgn_z * mh * np.sqrt(max(0.0, 1 - (x / mw) ** 2)) + sgn_z * 0.1
            q = _hit(sc, (x, -20, ez + sgn_z * 0.35), (0, 1, 0))
            if q is None:
                continue
            root = q + np.array([0, 0.45, -sgn_z * 0.25])
            ll = ln * (1.0 - 0.3 * abs(x) / mw)
            sc.capsule(root, root + np.array([0, -0.3, -sgn_z * ll]), 0.42, 0.04, TEETH, k=0.05, sharp=0.95)
    # ---- the eyes: huge, glossy, set into the fluff, each with two catchlights
    for s_ in (-1, 1):
        c0 = np.array([s_ * 3.0, -6.0, 17.3])
        q = _hit(sc, c0 + (0, -10, 0), (0, 1, 0))
        out = unit((s_ * 0.35, -1, 0.1))
        c = (q if q is not None else c0) + out * 0.2 - out * 1.1
        sc.ellipsoid(c, (1.5, 1.6, 1.75), EYE, axes=perp_frame(out)[:2], k=0.3)
        sc.torus(c + out * 0.6, out, 1.65, 0.3, colour=FUR_SH, k=0.4)  # fluffy rim
        u, v = perp_frame(out)
        up = unit(np.array([0, 0, 1.0]) - out * out[2])
        sd = unit(np.cross(out, up))
        sc.sphere(c + unit(out + up * 0.55 - sd * s_ * 0.35) * 1.55, 0.42, SHINE, k=0.05)
        sc.sphere(c + unit(out - up * 0.45 + sd * s_ * 0.4) * 1.6, 0.2, SHINE, k=0.03)
    # ---- the ears: long, rising from the crown, flopping over outward at the tips
    for s_ in (-1, 1):
        pts = [np.array(p, float) for p in ((s_ * 1.9, 0.6, 22.6), (s_ * 2.6, 0.9, 26.6), (s_ * 3.6, 1.0, 29.8),
                                            (s_ * 5.4, 0.8, 31.2), (s_ * 7.0, 0.5, 30.2), (s_ * 7.8, 0.3, 28.4))]
        for a, b, r0, r1 in zip(pts[:-1], pts[1:], (1.3, 1.45, 1.4, 1.2, 0.95), (1.45, 1.4, 1.2, 0.95, 0.7)):
            t = unit(b - a)
            n = unit(np.cross(t, (1, 0, 0)) if abs(t[0]) < 0.7 else np.cross(t, (0, 1, 0)))
            m = (a + b) / 2
            fl = unit(np.cross(t, (0, -1, 0)) + np.array([0, 0, 1e-3]))  # flatten front-to-back
            sc.ellipsoid(m, ((r0 + r1) / 2 * 1.15, np.linalg.norm(b - a) * 0.62 + 0.4, (r0 + r1) / 2 * 0.62), FUR,
                         axes=(fl, t), k=0.5, noise=(0.08, 2.5, 0))
            if r1 > 0.8:  # pink inner ear on the front face
                sc.ellipsoid(m + np.array([0, -0.55, 0]), ((r0 + r1) / 2 * 0.6, np.linalg.norm(b - a) * 0.5,
                                                           0.2), PINK, axes=(fl, t), k=0.2)
    # ---- fur: tufts round the outline and over the body, kept off the face
    rng = np.random.default_rng(41)
    for i in range(420):  # small soft locks lying down the body, their tips lifting into a fluffy outline
        z = rng.uniform(4.2, 23.5)
        a = rng.uniform(0, 2 * np.pi)
        d = np.array([np.cos(a), np.sin(a), 0.0])
        if np.sin(a) < -0.5 and 9.0 < z < 20.5 and abs(np.cos(a)) < 0.75:  # the face
            continue
        q = _hit(sc, np.array([0, 0.3, z]) + d * 14, -d)
        if q is None:
            continue
        n = unit(q - np.array([0, 0.3, z]) + np.array([0, 0, 0.3]))
        dn = unit(np.array([0, 0, -1.0]) - n * (-n[2]) + rng.normal(0, 0.3, 3))  # down along the surface
        col = FUR_SH if (z < 7.0 or rng.random() < 0.15) else FUR
        ln = rng.uniform(1.0, 1.6)
        sc.chain([q - n * 0.2, q + dn * ln * 0.5 + n * 0.35, q + dn * ln + n * 0.7], [0.6, 0.42, 0.14], col, k=0.45,
                 noise=(0.04, 4, 1))
    for i in range(7):  # a curl of fluff on the crown between the ears
        a = i * 0.9
        p = np.array([0.5 * np.cos(a), 0.2 + 0.5 * np.sin(a), 24.0 + 0.2 * i])
        sc.capsule(p - (0, 0, 1.0), p + (0.4 * np.cos(a), 0.4 * np.sin(a) - 0.3, 0.7), 0.6, 0.2, FUR, k=0.5)
    for s_ in (-1, 1):  # cheek fluff framing the grin
        sc.ellipsoid((s_ * 6.0, -5.2, 13.5), (1.6, 1.4, 1.8), FUR, k=1.0, noise=(0.1, 2.5, 0))
    # ---- tiny stubby feet with pink toe pads peeking out in front
    for s_ in (-1, 1):
        ft = np.array([s_ * 3.8, -7.4, 3.75])
        sc.ellipsoid(ft, (1.9, 2.1, 1.05), FUR, k=0.8)
        for t in (-0.6, 0.0, 0.6):
            sc.sphere(ft + np.array([t, -1.95, -0.2]), 0.3, PINK, k=0.1)
    return _beast_fig({"head": np.array([0, -5.0, 17.0])})


BLOBS = {"fluffball": fluffball}
