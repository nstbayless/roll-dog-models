"""Big beasts: dragon, dread bear, shoggoth, kraken, dinosaurs, mammoth.

Large creatures may overhang their bases (wings, tails, tusks): that's normal for big minis.
All face -Y on a base whose top is at z = 3. See GUIDE.md.
"""
import numpy as np

from body import base
from monsters import Frame, wing
from scene import unit, shade, perp_frame
from characters2 import std_material, socket_eye, GOLD, WOOD, _beast_fig

TEETH = "#ece4cf"
MOUTH = "#4a141a"


# ---------------------------------------------------------------- shared helpers
def hit(sc, p, d):
    """Surface probe with a long reach (big creatures: Scene.surface defaults to 6 mm)."""
    return sc.surface(p, d, reach=30.0)


def bez(P, n):
    """n points on the Bezier curve through control points P (de Casteljau)."""
    P = np.asarray(P, float)
    out = []
    for t in np.linspace(0, 1, n):
        Q = P.copy()
        while len(Q) > 1:
            Q = Q[:-1] * (1 - t) + Q[1:] * t
        out.append(Q[0])
    return np.array(out)


def limb(sc, pts, radii, colour, k=0.35, **kw):
    sc.chain([np.asarray(p, float) for p in pts], radii, colour, k=k, **kw)


def claw(sc, p, d, length, r, colour, curl=0.35):
    """Hooked claw from p along d, curling down."""
    p, d = np.asarray(p, float), unit(d)
    down = np.array([0, 0, -1.0])
    sc.chain([p, p + d * length * 0.55 + down * length * curl * 0.2, p + d * length + down * length * curl],
             [r, r * 0.65, max(0.06, r * 0.2)], colour, k=0.04, sharp=1.0, mat="satin")


def toes(sc, c, fwd, n, spread, length, r, skin, claw_col, claw_len=None):
    """n toes fanned around horizontal fwd from foot centre c, each tipped with a claw."""
    fwd = unit(np.array([fwd[0], fwd[1], 0.0]))
    side = np.cross(fwd, (0, 0, 1))
    for a in np.linspace(-spread, spread, n):
        d = unit(fwd * np.cos(a) + side * np.sin(a))
        tip = c + d * length + np.array([0, 0, -0.15 * r])
        sc.capsule(c, tip, r, r * 0.75, skin, k=0.25 * r)
        claw(sc, tip + d * r * 0.4, d, claw_len or r * 1.8, r * 0.5, claw_col)


def jaws_head(sc, F, skin, length=2.5, width=1.0, height=0.9, gape=0.45, n_teeth=8, eye="#d9a520",
              eye_mat="gloss", tooth_len=0.35, mouth=MOUTH, teeth=TEETH):
    """Reptile head in frame F (size s): cranium, long snout, hinged lower jaw open by `gape` radians,
    rows of teeth along both jaws, brow ridges and sunken eyes. Returns (hinge, jaw direction, jaw up)."""
    s = F.s
    sc.ellipsoid(F(0, 0, 0.15), (width * s, 1.1 * s, height * s), skin, axes=(F.r, F.f), k=0.3 * s)
    a, b = F(0, 0.4, 0.05), F(0, length, -0.15)
    r0, r1 = 0.8 * width * s, 0.45 * width * s
    sc.capsule(a, b, r0, r1, skin, k=0.3 * s)
    hinge = F(0, -0.3, -0.5)
    jd = unit(F.f * np.cos(gape) - F.u * np.sin(gape))
    ju = unit(F.u * np.cos(gape) + F.f * np.sin(gape))
    jl = length * 0.95 * s
    sc.capsule(hinge, hinge + jd * jl, 0.62 * width * s, 0.32 * width * s, skin, k=0.25 * s)
    sc.capsule(hinge + jd * 0.5 * s + ju * 0.3 * s, hinge + jd * jl * 0.62 + ju * 0.2 * s, 0.4 * width * s,
               0.22 * width * s, mouth, k=0.1 * s)  # tongue and gullet
    tr = max(0.1, 0.07 * s)
    for t in np.linspace(0.22, 0.95, n_teeth):
        rad = (r0 + (r1 - r0) * t) / s
        y = 0.4 + (length - 0.4) * t
        cz = 0.05 - 0.2 * t
        for x in (-1, 1):
            base_ = F(x * 0.62 * rad, y, cz - 0.62 * rad)
            tip = F(x * 0.55 * rad, y + 0.05, cz - rad - tooth_len * (1.1 - 0.4 * t))
            sc.capsule(base_, tip, tr * (1.3 - 0.5 * t), max(0.06, tr * 0.25), teeth, k=0.03, sharp=1.0, mat="gloss")
            rj = (0.62 + (0.32 - 0.62) * t) * width * s
            pj = hinge + jd * jl * (0.15 + 0.8 * t)
            jb = pj + F.r * x * 0.6 * rj + ju * 0.55 * rj
            sc.capsule(jb, jb + ju * tooth_len * s * (1.0 - 0.35 * t), tr * (1.2 - 0.5 * t), max(0.06, tr * 0.25),
                       teeth, k=0.03, sharp=1.0, mat="gloss")
    for x in (-1, 1):
        sc.capsule(F(x * width * 0.72, 0.1, 0.62), F(x * width * 0.62, 0.95, 0.5), 0.24 * s, 0.16 * s, skin,
                   k=0.15 * s)  # brow ridge
        sc.sphere(F(x * 0.3 * width, length + 0.08, 0.1), 0.1 * s, None, op="s", k=0.04 * s)  # nostrils
        socket_eye(sc, F(x * width * 0.78, 0.55, 0.38), 0.19 * s, eye, out=F.d(x, 0.7, 0.25), mat=eye_mat)
    return hinge, jd, ju


def spines(sc, path, colour, h, r, every=1, up=(0, 0, 1), back=(0, 0.35, 0)):
    """Dorsal spikes standing on the top surface above each path point."""
    up = unit(up)
    for i, p in enumerate(path):
        if i % every:
            continue
        q = hit(sc, np.asarray(p, float) + up * 9, -up)
        if q is None:
            continue
        hh = h(i) if callable(h) else h
        sc.capsule(q - up * 0.2, q + up * hh + np.asarray(back) * hh, r * hh, 0.04, colour, k=0.08, sharp=0.97,
                   mat="satin")


# ---------------------------------------------------------------- dragon
def dragon(sc):
    """Roaring dragon, one forefoot raised, wings spread high over a hoard."""
    SCALE, SCALE_DK, BELLY, HORN, WING, EYE = "#6b1d18", "#4a1310", "#c59a5c", "#e2d8c0", "#8a3324", "#ffb21a"
    std_material(sc); sc.material("satin", SCALE, SCALE_DK, BELLY, WING); sc.material("glow", EYE)
    sc.texture((0.06, 6.0, 0), SCALE)
    base(sc, ground="#4e463e", radius=18, rock="#6a6058",
         rocks=[(-12, 8, 3.0, 2.4, 1.6), (12, 9, 2.4, 2.0, 1.0), (13, -8, 1.8, 1.5, 0.8)])
    for (x, y) in ((-6, -10), (7, -11), (-11, -4), (-8, -9), (9, -6), (5, -13)):  # the hoard
        sc.cylinder((x, y, 3.2), (0.1, 0.05, 1), 0.5, 0.08, 0.04, GOLD, k=0.03)
    sc.ellipsoid((-9, -9, 3.0), (1.8, 1.4, 0.9), GOLD, k=0.4, noise=(0.15, 3, 0))
    C, M, H = np.array([0, -4.0, 14.5]), np.array([0, 1.0, 13.0]), np.array([0, 6.5, 13.5])
    sc.ellipsoid(C, (4.0, 4.6, 4.5), SCALE, k=0.8)
    sc.ellipsoid(M, (3.6, 6.0, 3.7), SCALE, k=0.9)
    sc.ellipsoid(H, (3.4, 3.8, 3.8), SCALE, k=0.8)
    for y in np.arange(-7.5, 6.5, 1.15):  # overlapping belly plates
        q = hit(sc, (0, y, 3.5), (0, 0, 1))
        if q is not None and q[2] < 12.5:
            sc.ellipsoid(q + (0, 0, 0.12), (2.4, 0.62, 0.3), BELLY, k=0.45, sharp=0.9)
    neck = bez([C + (0, -2.0, 2.5), (0, -9.0, 19.0), (0, -7.5, 25.0), (0, -10.0, 27.5)], 6)
    limb(sc, neck, [3.0, 2.7, 2.4, 2.1, 1.9, 1.8], SCALE, k=0.6)
    for p in neck[:-1]:  # throat plates
        q = hit(sc, p + (0, -6, -1.5), (0, 1, 0.3))
        if q is not None:
            sc.ellipsoid(q + (0, 0.12, 0), (1.5, 0.28, 0.62), BELLY, k=0.45, sharp=0.9)
    F = Frame((0, -12.2, 27.6), (0, -1, -0.5), (0, 0, 1), 2.25)
    with sc.dense(1.5):
        jaws_head(sc, F, SCALE, length=2.5, width=1.0, gape=0.6, n_teeth=7, eye=EYE, eye_mat="glow")
        for x in (-1, 1):
            sc.chain([F(x * 0.55, -0.2, 0.75), F(x * 1.0, -1.4, 1.35), F(x * 1.25, -2.6, 1.45), F(x * 1.15, -3.4, 0.95)],
                     [0.4 * F.s, 0.3 * F.s, 0.16 * F.s, 0.05 * F.s], HORN, k=0.1, sharp=0.97, mat="satin")
            sc.capsule(F(x * 0.95, 0.2, 0.1), F(x * 1.75, -0.7, 0.15), 0.18 * F.s, 0.04, HORN, k=0.08)
            sc.capsule(F(x * 0.7, -0.4, -0.55), F(x * 1.3, -1.1, -1.1), 0.15 * F.s, 0.04, HORN, k=0.08)
    # forelegs: right planted, left raised and clawing
    for x, raised in ((-1, False), (1, True)):
        sh = C + (x * 3.0, 0.3, -1.2)
        if raised:
            el, wr = np.array([x * 4.6, -4.0, 9.8]), np.array([x * 4.0, -8.6, 8.4])
            fc = wr + (0, -0.9, -0.4)
        else:
            el, wr = np.array([x * 4.4, -2.0, 8.2]), np.array([x * 4.0, -6.0, 4.6])
            fc = np.array([x * 4.0, -7.0, 3.7])
        sc.ellipsoid(sh + (x * 0.4, 0, -1.4), (1.7, 2.1, 2.6), SCALE, k=0.6)
        limb(sc, [sh, el, wr], [1.9, 1.45, 1.05], SCALE)
        sc.ellipsoid(fc, (1.1, 1.4, 0.7), SCALE, k=0.4)
        toes(sc, fc + (0, -0.4, 0), (0, -1, 0), 4, 0.5, 1.2, 0.36, SCALE, HORN, claw_len=0.95)
    for x in (-1, 1):  # haunches and hind legs
        hp_ = H + (x * 3.0, 0, -1.0)
        kn, hk, fc = np.array([x * 4.7, 2.5, 9.5]), np.array([x * 4.4, 8.6, 6.0]), np.array([x * 4.3, 6.6, 3.7])
        sc.ellipsoid(H + (x * 2.6, -0.4, -1.8), (2.2, 3.3, 3.6), SCALE, k=0.7)
        limb(sc, [hp_, kn, hk, fc], [2.1, 1.5, 1.1, 1.0], SCALE)
        sc.ellipsoid(fc, (1.2, 1.5, 0.7), SCALE, k=0.4)
        toes(sc, fc + (0, -0.5, 0), (0, -1, 0), 3, 0.45, 1.3, 0.4, SCALE, HORN, claw_len=1.0)
    tl = bez([H + (0, 3.5, 0.5), (0, 15, 13), (0, 19, 4), (-9, 22, 3.6), (-16, 15, 3.6), (-17, 8, 3.8)], 12)
    tl[:, 2] = np.maximum(tl[:, 2], 3.7)
    limb(sc, tl, np.linspace(2.7, 0.35, 12), SCALE, k=0.6)
    end, dd = tl[-1], unit(tl[-1] - tl[-2])
    sc.ellipsoid(end + dd * 0.9, (1.0, 1.4, 0.18), SCALE_DK, axes=(np.cross(dd, (0, 0, 1)), dd), k=0.2)  # tail blade
    for x in (-1, 1):  # wings spread high
        root = C + (x * 2.4, 1.8, 3.4)
        wing(sc, root, (x, 0.25, 0.55), (0, 0.1, 1), (0, 1, -0.1), 19.0, WING, SCALE_DK, folded=0.0)
    path = list(neck[::-1]) + [C + (0, 0, 2), M + (0, -2, 2.5), M + (0, 2, 2.5), H + (0, 0, 2)] + list(tl[:7])
    spines(sc, path, HORN, lambda i: 1.4 if i < 6 else 1.1, 0.35)
    return _beast_fig({"head": F(0, 0.5, 0)})


# ---------------------------------------------------------------- dread bear
def dread_bear(sc):
    """Rearing, roaring bear with glowing red eyes."""
    FUR, FUR_LT, CLAW, EYE, DARK = "#2e231c", "#4a3a2e", "#d9d0bf", "#ff2a1a", "#120e0c"
    std_material(sc); sc.material("glow", EYE); sc.material("satin", CLAW)
    sc.texture((0.12, 3.5, 1), FUR, FUR_LT)
    base(sc, ground="#4d4a3e", radius=13, rocks=[(-9, 6, 2.2, 1.8, 1.0), (8.5, 6.5, 1.6, 1.3, 0.6)],
         tufts=[(-8, -6, 6, 1.3)], grass="#4f5a34")
    sc.capsule((6.5, -6.5, 3.3), (9.0, -4.5, 3.4), 0.3, 0.25, "#d8cfbc", k=0.05)  # gnawed bone
    for x in (-1, 1):
        sh = np.array([x * 2.4, 1.8, 12.5])
        kn, an = np.array([x * 3.0, -0.6, 8.0]), np.array([x * 2.7, 2.4, 4.6])
        sc.ellipsoid((x * 2.3, 1.6, 11.0), (2.2, 2.6, 3.4), FUR, k=0.7)
        limb(sc, [sh, kn, an], [2.1, 1.6, 1.2], FUR, k=0.5)
        fc = np.array([x * 2.7, 1.4, 3.7])
        sc.ellipsoid(fc, (1.3, 2.0, 0.8), FUR, k=0.5)
        for a in np.linspace(-0.35, 0.35, 5):
            d = unit((np.sin(a) + x * 0.1, -1, 0))
            claw(sc, fc + d * 1.8 + (0, 0, 0.2), d, 0.8, 0.2, CLAW, curl=0.5)
    sc.ellipsoid((0, 1.8, 13.5), (3.6, 3.2, 3.6), FUR, k=0.9)
    sc.ellipsoid((0, 1.0, 17.2), (3.9, 3.5, 4.2), FUR, k=1.0)
    sc.ellipsoid((0, 0.0, 21.5), (4.4, 3.8, 4.2), FUR, k=1.0)
    sc.ellipsoid((0, 2.0, 24.4), (3.4, 2.8, 2.6), FUR, k=0.9)  # hump
    sc.capsule((0, -0.4, 23.4), (0, -2.2, 26.0), 2.7, 2.3, FUR, k=0.8)
    F = Frame((0, -3.3, 27.4), (0, -0.85, 0.42), (0, 0.3, 1), 1.9)  # head thrown up, roaring
    s = F.s
    with sc.dense(1.6):
        sc.ellipsoid(F(0, 0, 0.15), (1.2 * s, 1.05 * s, 0.95 * s), FUR, axes=(F.r, F.f), k=0.3 * s)
        sc.capsule(F(-0.5, 0.6, 0.52), F(0.5, 0.6, 0.52), 0.33 * s, None, FUR, k=0.2 * s)  # scowling brow
        sc.capsule(F(0, 0.6, -0.05), F(0, 1.55, -0.12), 0.62 * s, 0.48 * s, FUR_LT, k=0.3 * s)
        sc.ellipsoid(F(0, 1.93, 0.05), (0.21 * s, 0.13 * s, 0.15 * s), DARK, axes=(F.r, F.f), k=0.06 * s, mat="gloss")
        for i in range(3):  # snarl wrinkles on the muzzle
            sc.capsule(F(-0.35, 1.0 + 0.2 * i, 0.45), F(0.35, 1.0 + 0.2 * i, 0.45), 0.08 * s, None, FUR_LT, k=0.05)
        hinge, gape = F(0, 0.15, -0.45), 0.75
        jd = unit(F.f * np.cos(gape) - F.u * np.sin(gape))
        ju = unit(F.u * np.cos(gape) + F.f * np.sin(gape))
        sc.capsule(hinge, hinge + jd * 1.5 * s, 0.46 * s, 0.32 * s, FUR_LT, k=0.2 * s)
        sc.ellipsoid(F(0, 0.95, -0.62), (0.42 * s, 0.6 * s, 0.32 * s), MOUTH, axes=(F.r, F.f), k=0.1 * s)
        for x in (-1, 1):
            sc.capsule(F(x * 0.36, 1.5, -0.48), F(x * 0.34, 1.52, -0.98), 0.09 * s, 0.06, TEETH, k=0.03, sharp=1.0,
                       mat="gloss")  # upper fangs
            jb = hinge + jd * 1.35 * s + F.r * x * 0.3 * s + ju * 0.2 * s
            sc.capsule(jb, jb + ju * 0.42 * s, 0.085 * s, 0.06, TEETH, k=0.03, sharp=1.0, mat="gloss")
            for t in (0.55, 0.8):
                sc.capsule(F(x * 0.42, t + 0.3, -0.5), F(x * 0.42, t + 0.3, -0.75), 0.07 * s, 0.06, TEETH, k=0.02)
            sc.sphere(F(x * 0.78, -0.45, 0.72), 0.3 * s, FUR, k=0.15 * s)  # ears pinned back
            socket_eye(sc, F(x * 0.44, 0.86, 0.3), 0.15 * s, EYE, out=F.d(x * 0.4, 1, 0.15))
    for x in (-1, 1):  # forelegs raised, claws spread
        sh = np.array([x * 3.6, 0.3, 23.0])
        el, wr = np.array([x * 6.0, -1.0, 24.4]), np.array([x * 6.5, -3.4, 27.0])
        limb(sc, [sh, el, wr], [1.8, 1.35, 1.1], FUR, k=0.5)
        pc = wr + (x * 0.1, -0.7, 0.7)
        sc.ellipsoid(pc, (1.15, 0.8, 1.3), FUR, k=0.4)
        for a in np.linspace(-0.5, 0.5, 5):
            d = unit((x * 0.15 + np.sin(a) * 0.9, -1.0, 0.5))
            p = pc + unit((np.sin(a), -0.2, 0.9)) * 1.0
            sc.chain([p, p + d * 0.9 + (0, 0, 0.3), p + d * 1.6 + (0, -0.2, -0.4)], [0.2, 0.13, 0.06], CLAW, k=0.04,
                     sharp=1.0, mat="satin")
    return _beast_fig({"head": F(0, 0.5, 0)})


# ---------------------------------------------------------------- shoggoth
def shoggoth(sc):
    """Shapeless heaving protoplasm, budding eyes and mouths at random."""
    BODY, SHEEN, EYE_W, PUPIL, GUM, BUBBLE = "#1c221f", "#2f3d36", "#e6e2b8", "#0d0d0d", "#5a1426", "#4a6a58"
    std_material(sc); sc.material("gloss", BODY, SHEEN, EYE_W, PUPIL, BUBBLE, GUM)
    base(sc, ground="#3a3a36", rock="#4a4a44", radius=14, rocks=[(-10, 7, 1.8, 1.4, 0.7)])
    rng = np.random.default_rng(7)
    c = np.array([0, 0, 9.0])
    sc.ellipsoid((0, 0, 3.6), (9.0, 8.5, 1.2), BODY, k=1.5, noise=(0.3, 0.8, 0))  # spreading slick
    sc.ellipsoid(c, (6.5, 6.0, 6.2), BODY, k=1.5, noise=(0.4, 0.7, 0))
    for i in range(16):
        d = unit(rng.normal(size=3) + (0, 0, 0.6))
        sc.sphere(c + d * rng.uniform(4.5, 6.0), rng.uniform(2.0, 3.3), SHEEN if i % 3 == 0 else BODY, k=1.5,
                  noise=(0.25, 0.9, 0))
    for d, ln in (((-1, -0.6, 0), 10), ((0.9, -0.8, 0.1), 9), ((0.2, 1, 0), 10), ((-0.8, 0.7, 0.2), 8),
                  ((1, 0.4, 0.6), 7), ((-0.3, -1, 0.9), 8)):  # pseudopods
        d = unit(d)
        st = c + d * 5.0
        ctrl = [st, st + d * ln * 0.4 + (0, 0, 3), st + d * ln * 0.8 + (0, 0, 1.5), st + d * ln + (0, 0, -3)]
        pts = bez(ctrl, 8)
        pts[:, 2] = np.maximum(pts[:, 2], 3.8)
        limb(sc, pts, np.linspace(1.6, 0.3, 8), BODY, k=0.5)
        if ln < 10:  # a stalked eye on most pods
            sc.sphere(pts[-1], 0.65, EYE_W, k=0.15)
            sc.sphere(pts[-1] + unit(pts[-1] - pts[-2]) * 0.45, 0.28, PUPIL, k=0.05)
    for i in range(30):  # eyes everywhere, every size
        d = unit(rng.normal(size=3) + (0, -0.4, 0.5))
        if d[2] < -0.05:
            continue
        q = hit(sc, c + d * 16, -d)
        if q is None or q[2] < 5.0:
            continue
        r = rng.uniform(0.35, 1.0)
        e = q + d * r * 0.25
        sc.sphere(e, r, EYE_W, k=0.05, sharp=1.0)
        look = unit(d + rng.normal(size=3) * 0.35)
        sc.sphere(e + look * r * 0.82, r * 0.36, PUPIL, k=0.03, sharp=1.0)
    for d in ((0, -1, 0.15), (-0.9, -0.4, 0.4), (0.8, -0.2, 0.7), (0.3, 0.9, 0.3)):  # mouths
        d = unit(d)
        q = hit(sc, c + d * 16, -d)
        if q is None:
            continue
        rm = 1.3
        sc.torus(q - d * 0.1, d, rm, 0.32, colour=GUM, k=0.2)
        sc.sphere(q - d * 0.3, rm * 0.95, None, op="s", k=0.2)
        u, v = perp_frame(d)
        for a in np.linspace(0, 2 * np.pi, 11, endpoint=False):
            rad = u * np.cos(a) + v * np.sin(a)
            p = q + rad * rm * 0.95 - d * 0.1
            sc.capsule(p, p - rad * rm * 0.5 - d * 0.35, 0.17, 0.06, TEETH, k=0.03, sharp=1.0)
        f_ = hit(sc, q + d * 3, -d)
        if f_ is not None:
            for o in ((0, 0), (0.4, 0), (-0.4, 0), (0, 0.4), (0, -0.4)):
                sc.point(f_ + u * o[0] + v * o[1], "#1a0608")
    for i in range(14):  # surface bubbles
        d = unit(rng.normal(size=3) + (0, 0, 0.7))
        q = hit(sc, c + d * 16, -d)
        if q is not None and q[2] > 5.0 and d[2] > 0:
            sc.sphere(q, rng.uniform(0.3, 0.7), BUBBLE, k=0.2, sharp=1.0)
    return _beast_fig({"head": c + (0, -4, 3)})


# ---------------------------------------------------------------- kraken
def tentacle(sc, ctrl, r0, r1, skin, sucker, n=14, foam=None, water=4.6):
    pts = bez(ctrl, n)
    radii = np.linspace(r0, r1, n)
    limb(sc, pts, radii, skin, k=0.3)
    for i in range(1, n - 1):  # suckers on the inside of the curl
        cv = pts[i - 1] + pts[i + 1] - 2 * pts[i]
        if np.linalg.norm(cv) < 1e-4 or pts[i][2] < water:
            continue
        nrm = unit(cv)
        sc.sphere(pts[i] + nrm * radii[i] * 0.78, radii[i] * 0.32, sucker, k=0.08, sharp=1.0)
    if foam:  # froth where the arm breaks the surface
        for i in range(n - 1):
            a, b = pts[i], pts[i + 1]
            if (a[2] - water) * (b[2] - water) < 0:
                t = (water - a[2]) / (b[2] - a[2])
                p = a + (b - a) * t
                sc.torus(p, (0, 0, 1), radii[i] + 0.35, 0.28, colour=foam, k=0.2, noise=(0.08, 3, 0))
    return pts


def kraken(sc):
    """Kraken surfacing beside a wreck: a dome of mantle, one huge eye, arms rising out of the sea."""
    SKIN, SKIN_DK, SUCK, WATER, FOAM, EYE = "#6e2a3a", "#4d1c2a", "#d8a8a0", "#1f4a5a", "#dfe9ea", "#e8b830"
    std_material(sc); sc.material("gloss", WATER, SKIN, SKIN_DK, EYE)
    base(sc, ground=WATER, radius=15.5, rocks=[])
    W = 4.6
    with sc.part("base"):  # the sea fills the whole base: it belongs to the base
        sc.cylinder((0, 0, 3.8), (0, 0, 1), 15.4, 0.8, 0.3, WATER, k=0.3, noise=(0.18, 0.7, 0))  # the sea
    sc.base_top = 4.4  # the figure on its own is cut at the waterline
    sc.ellipsoid((1.0, 3.0, 2.8), (5.5, 6.2, 7.4), SKIN, k=0.6, noise=(0.15, 1.2, 0),
                 clip=((0, 0, -1), (0, 0, 2.2)))  # mantle dome, cut flat inside the base
    for (x, y, z, r) in ((-2.5, 1, 8.5, 0.6), (2.8, 0, 8, 0.5), (0.5, 5, 9.6, 0.7), (3.5, 5.5, 7.6, 0.5)):
        sc.sphere((x, y, z), r, SKIN_DK, k=0.3)  # warts
    for x in (-1, 1):  # eyes on the sides of the head, just above the waterline, staring out
        q = hit(sc, (x * 3.0, -10, 6.4), (0, 1, 0))
        if q is None:
            continue
        o = unit((x * 0.45, -1, 0.1))
        sc.ellipsoid(q + o * -0.2, (1.4, 1.0, 1.1), SKIN, axes=(np.cross((0, 0, 1), o), o), k=0.4)  # eye bulge
        side = np.cross((0, 0, 1), o)
        sc.ellipsoid(q + o * 0.35, (1.0, 0.7, 0.8), EYE, axes=(side, o), k=0.1, sharp=1.0)
        sc.capsule(q + o * 1.0 - side * 0.55, q + o * 1.0 + side * 0.55, 0.16, None, "#0d0a08", k=0.05, sharp=1.0)
        sc.capsule(q + o * 0.3 + (-1.1, 0, 0.95), q + o * 0.3 + (1.1, 0, 0.8), 0.24, 0.2, SKIN_DK, k=0.25)  # brow
    rng = np.random.default_rng(3)
    for i in range(18):  # mottled skin
        d = unit(rng.normal(size=3) * (1, 1, 0.5) + (0, 0, 0.9))
        q = hit(sc, np.array([1.0, 3.0, 4.0]) + d * 14, -d)
        if q is not None and q[2] > 5.2:
            sc.ellipsoid(q, (rng.uniform(0.4, 0.9),) * 2 + (0.1,), SKIN_DK, axes=perp_frame(d), k=0.2, sharp=0.6)
    arms = [
        ([(-5, -2, 1.5), (-9, -5, 13), (-6, -9, 22), (-1, -8, 24), (-1.5, -5, 19.5)], 1.6, 0.18),
        ([(4, -5, 2.0), (6, -10, 10), (9, -11, 9), (10, -7.5, 2.0)], 1.2, 0.5),
        ([(-7, 4, 2.0), (-11, 6, 9), (-12, 9, 8), (-9.5, 9.5, 2.0)], 1.0, 0.45),
        ([(6, 6, 1.5), (10, 7, 12), (8, 3, 18), (5.5, 1.5, 17)], 1.2, 0.18),
        ([(1, 9, 1.5), (2, 12, 7), (5, 12.5, 8.5), (6.5, 11.5, 7)], 0.9, 0.15),
        ([(-3, -8, 2.0), (-2, -12, 6), (1, -12.5, 5), (2, -11, 2.0)], 0.7, 0.35),
    ]
    for ctrl, r0, r1 in arms:
        tentacle(sc, ctrl, r0, r1, SKIN, SUCK, foam=FOAM, water=W)
    sc.capsule((-4, -12.5, 4.4), (5, -13.5, 5.4), 0.38, 0.32, WOOD, k=0.1, noise=(0.03, 6, 1))  # broken mast
    sc.box((0.5, -13.0, 5.9), (2.0, 1.05, 0.07), 0.04, "#d6ccb0", axes=((0.99, -0.11, 0), (0, 0, 1)), k=0.1,
           noise=(0.12, 1.6, 0))  # torn sail
    for (x, y) in ((1, -7), (6, 1), (-5, 6), (-6, -3)):  # wake around the mantle
        sc.torus((x, y, W), (0, 0, 1), 1.2, 0.25, colour=FOAM, k=0.3, noise=(0.1, 2, 0))
    return _beast_fig({"head": np.array([-1.2, -8, 6.2])})


# ---------------------------------------------------------------- dinosaurs
def t_rex(sc):
    """Tyrant lizard mid-stride, jaws open."""
    SKIN, BELLY, CLAW, EYE = "#4f5a3a", "#a9a07a", "#d8ccb0", "#c88a1a"
    std_material(sc); sc.material("satin", SKIN, BELLY)
    sc.texture((0.06, 5.0, 0), SKIN)
    base(sc, ground="#6a5a40", radius=16, grass="#5a6a30", rocks=[(-11, -6, 2.0, 1.6, 0.9)],
         tufts=[(10, -8, 6, 1.5), (-9, 9, 5, 1.3)])
    H = np.array([0, 3.0, 17.5])
    sc.ellipsoid((0, -2.4, 17.4), (3.4, 4.0, 3.6), SKIN, k=0.9)  # chest, kept up under the neck
    sc.ellipsoid((0, 0.4, 15.9), (3.7, 5.0, 3.6), SKIN, k=0.9)
    sc.ellipsoid(H + (0, 0.5, 0), (3.2, 3.6, 3.6), SKIN, k=0.9)
    sc.ellipsoid((0, 0.8, 13.9), (3.0, 5.0, 2.1), BELLY, axes=((1, 0, 0), unit((0, 1, 0.12))), k=1.0,
                 sharp=0.6)  # countershaded underside, tucked back between the legs
    neck = bez([(0, -5.5, 18.0), (0, -8.5, 21.5), (0, -10.5, 22.0)], 4)
    limb(sc, neck, [3.1, 2.8, 2.5, 2.3], SKIN, k=0.7)
    F = Frame((0, -13.2, 22.4), (0, -1, -0.12), (0, 0, 1), 2.95)
    with sc.dense(1.4):
        jaws_head(sc, F, SKIN, length=2.7, width=1.05, height=1.0, gape=0.42, n_teeth=8, eye=EYE, tooth_len=0.3)
    for x in (-1, 1):  # tiny two-fingered arms
        sh = np.array([x * 2.0, -4.4, 15.6])
        el, wr = np.array([x * 2.6, -5.4, 13.6]), np.array([x * 2.2, -6.7, 13.9])
        limb(sc, [sh, el, wr], [0.75, 0.55, 0.42], SKIN, k=0.3)
        for a in (-0.3, 0.3):
            d = unit((a, -1, 0.1))
            claw(sc, wr + d * 0.3, d, 0.7, 0.18, CLAW)
    for x, fy in ((-1, 3.5), (1, -2.5)):  # striding legs: right back, left forward
        hp_ = H + (x * 2.6, 0, -1.5)
        kn = np.array([x * 3.4, fy - 3.0, 10.0])
        an = np.array([x * 3.2, fy + 2.2, 5.6])
        fc = np.array([x * 3.1, fy, 3.7])
        sc.ellipsoid(H + (x * 2.4, -0.6, -2.5), (1.9, 3.3, 3.7), SKIN, k=0.8)
        limb(sc, [hp_, kn, an, fc], [2.2, 1.3, 0.9, 0.85], SKIN, k=0.5)
        toes(sc, fc, (x * 0.1, -1, 0), 3, 0.38, 1.9, 0.5, SKIN, CLAW, claw_len=0.8)
    tl = bez([H + (0, 3, 0), (0, 14, 17.5), (1.5, 22, 14.5), (7, 28, 12), (13.5, 29.5, 9.5)], 10)
    limb(sc, tl, np.linspace(3.0, 0.25, 10), SKIN, k=0.7)
    for i, p in enumerate(tl[:7]):  # darker saddle stripes over the back and tail
        q = hit(sc, p + (0, 0, 8), (0, 0, -1))
        if q is not None and i % 2 == 0:
            sc.ellipsoid(q, (1.6, 0.5, 0.15), shade(SKIN, 0.65), k=0.3)
    return _beast_fig({"head": F(0, 0.5, 0)})


def velociraptor(sc):
    """Feathered raptor on the hunt, sickle claws raised."""
    FEATH, FEATH_DK, BELLY, CLAW, EYE, SKIN = "#7a4a2a", "#4a2c18", "#d8c4a0", "#2a221c", "#e0a020", "#6a5a48"
    std_material(sc); sc.material("satin", CLAW)
    sc.texture((0.03, 9.0, 1), FEATH, FEATH_DK, BELLY)
    base(sc, ground="#6a5a40", grass="#5a6a30", rocks=[(-7, 4, 1.4, 1.1, 0.6)], tufts=[(6.5, -4, 5, 1.2)])
    H = np.array([0, 1.8, 11.4])
    sc.ellipsoid((0, -0.6, 11.4), (1.6, 3.4, 1.8), FEATH, k=0.6)
    sc.ellipsoid((0, -2.6, 11.4), (1.6, 1.9, 1.9), FEATH, k=0.6)
    sc.ellipsoid((0, -1.5, 10.3), (1.2, 3.0, 1.0), BELLY, k=0.6)
    sc.ellipsoid(H, (1.4, 1.8, 1.6), FEATH, k=0.6)
    neck = bez([(0, -3.6, 12.0), (0, -5.8, 12.6), (0, -5.9, 14.1)], 4)  # short S-curved neck
    limb(sc, neck, [1.25, 1.0, 0.85, 0.8], FEATH, k=0.4)
    F = Frame((0, -6.9, 14.4), (0, -1, -0.15), (0, 0, 1), 1.05)
    with sc.dense(2.0):
        jaws_head(sc, F, SKIN, length=2.3, width=0.62, height=0.58, gape=0.28, n_teeth=4, eye=EYE, tooth_len=0.14,
                  teeth="#d6ccb2")
        for i, y in enumerate((-0.6, -0.2, 0.2)):  # crest feathers
            sc.capsule(F(0, y, 0.45), F(0, y - 0.9, 0.95 - 0.15 * i), 0.18, 0.06, FEATH_DK, k=0.1)
    for x in (-1, 1):  # feathered arms, hands open
        sh = np.array([x * 1.3, -3.6, 10.8])
        el, wr = np.array([x * 1.8, -3.2, 8.9]), np.array([x * 1.6, -5.2, 9.4])
        limb(sc, [sh, el, wr], [0.45, 0.35, 0.28], FEATH, k=0.2)
        for t in (0.3, 0.6, 0.9):  # flight feathers trailing back from the forearm
            p = el + (wr - el) * t
            sc.ellipsoid(p + (x * 0.1, 0.6, -0.5), (0.12, 0.9, 0.35), FEATH_DK, axes=((1, 0, 0), (0, 0.7, -0.7)), k=0.1)
        for a in (-0.35, 0, 0.35):
            d = unit((x * 0.2 + a, -1, -0.3))
            claw(sc, wr + d * 0.2, d, 0.75, 0.13, CLAW, curl=0.5)
    for x, fy in ((-1, -1.2), (1, 2.6)):
        hp_ = H + (x * 1.3, 0, -0.6)
        kn = np.array([x * 1.6, fy - 1.8, 7.8])
        an = np.array([x * 1.5, fy + 1.5, 5.1])
        fc = np.array([x * 1.5, fy, 3.6])
        sc.ellipsoid(H + (x * 1.2, -0.3, -1.0), (0.95, 1.8, 2.0), FEATH, k=0.5)
        limb(sc, [hp_, kn, an, fc], [1.0, 0.55, 0.38, 0.35], SKIN, k=0.3)
        toes(sc, fc, (0, -1, 0), 2, 0.12, 1.1, 0.24, SKIN, CLAW, claw_len=0.5)
        d = unit((x * 0.3, -0.6, 0.0))  # the raised sickle claw on the second toe
        p = fc + d * 0.4 + (0, 0, 0.25)
        sc.chain([p, p + (0, -0.25, 0.65), p + (0, -0.85, 0.75), p + (0, -1.05, 0.3)], [0.2, 0.16, 0.1, 0.06], CLAW,
                 k=0.04, sharp=1.0, mat="satin")
    tl = bez([H + (0, 1.6, 0.3), (1.0, 8, 12.0), (3.6, 12.8, 12.6), (7.4, 15.8, 12.8)], 7)
    limb(sc, tl, np.linspace(1.3, 0.2, 7), FEATH, k=0.4)
    for t, p in enumerate(tl[4:]):  # feather fan on the end of the stiff tail
        sc.ellipsoid(p + (0, 0.5, 0), (0.7 + 0.35 * t, 1.3, 0.14), FEATH_DK, k=0.5, sharp=0.6)
    return _beast_fig({"head": F(0, 0.5, 0)})


def triceratops(sc):
    """Three-horned plant-eater, head lowered behind its frill."""
    SKIN, BELLY, FRILL, HORN, BEAK = "#6b6a4e", "#a19c78", "#a8552e", "#e0d6bd", "#2e2a24"
    std_material(sc); sc.material("satin", SKIN, FRILL, HORN, BEAK)
    sc.texture((0.07, 4.0, 0), SKIN)
    base(sc, ground="#6a6040", radius=16, grass="#5d7a33", tufts=[(-11, -7, 7, 1.6), (11, 7, 6, 1.4)],
         rocks=[(10, -9, 1.8, 1.4, 0.8)])
    sc.ellipsoid((0, 1.0, 12.4), (4.3, 7.4, 4.5), SKIN, k=1.0)
    sc.ellipsoid((0, -4.8, 11.6), (3.8, 3.4, 3.9), SKIN, k=0.9)
    sc.ellipsoid((0, 6.0, 13.4), (3.9, 3.6, 4.3), SKIN, k=0.9)
    sc.ellipsoid((0, 0.5, 9.4), (3.0, 6.5, 1.8), BELLY, k=1.0)
    for x in (-1, 1):
        for sh, el, fc, r in (((x * 3.4, -5.0, 10.2), (x * 4.6, -5.6, 7.0), (x * 4.0, -6.1, 3.8), 1.5),
                              ((x * 3.3, 6.2, 11.2), (x * 3.8, 4.8, 7.6), (x * 3.6, 6.4, 3.8), 1.9)):
            limb(sc, [sh, el, fc], [r * 1.2, r, r * 0.85], SKIN, k=0.6)
            sc.ellipsoid(np.asarray(fc) + (0, -0.1, -0.2), (r * 0.95, r * 1.05, 0.6), SKIN, k=0.4)
            for a in np.linspace(-0.6, 0.6, 4 if r > 1.6 else 3):
                d = unit((np.sin(a), -np.cos(a), 0))
                sc.ellipsoid(np.asarray(fc) + d * r * 0.85 + (0, 0, -0.3), (0.32, 0.3, 0.3), HORN, k=0.1)
    sc.capsule((0, -6.4, 12.2), (0, -8.8, 10.2), 2.6, 2.3, SKIN, k=0.8)
    F = Frame((0, -10.4, 9.6), (0, -1, -0.28), (0, 0, 1), 2.2)
    s = F.s
    with sc.dense(1.4):
        sc.ellipsoid(F(0, 0, 0), (1.0 * s, 1.4 * s, 1.0 * s), SKIN, axes=(F.r, F.f), k=0.3 * s)
        sc.capsule(F(0, 1.0, -0.3), F(0, 2.3, -0.55), 0.75 * s, 0.38 * s, SKIN, k=0.3 * s)
        sc.capsule(F(0, 2.3, -0.6), F(0, 2.85, -0.95), 0.36 * s, 0.1, BEAK, k=0.1 * s, sharp=1.0)
        sc.chain([F(0, 1.8, 0.2), F(0, 2.05, 0.6), F(0, 2.15, 0.95)], [0.3 * s, 0.18 * s, 0.05 * s], HORN, k=0.1)
        for x in (-1, 1):
            sc.chain([F(x * 0.5, 0.3, 0.6), F(x * 0.62, 1.3, 1.35), F(x * 0.65, 2.5, 1.75)],
                     [0.32 * s, 0.2 * s, 0.04 * s], HORN, k=0.1 * s, sharp=0.97)
            socket_eye(sc, F(x * 0.8, 0.5, 0.2), 0.13 * s, "#1a1410", out=F.d(x, 0.5, 0.2), mat="gloss")
        fd = unit(-F.f * 0.55 + F.u)  # frill sweeps up and back
        fr = unit(np.cross(fd, F.r))
        fc_ = F(0, -0.9, 0.7) + fd * 1.6 * s
        sc.ellipsoid(fc_, (2.3 * s, 1.9 * s, 0.24 * s), FRILL, axes=(F.r, fd), k=0.3 * s)
        for a in np.linspace(-1.35, 1.35, 11):  # knobs around the rim
            p = fc_ + (F.r * np.sin(a) * 2.25 + fd * np.cos(a) * 1.85) * s
            sc.sphere(p, 0.24 * s, HORN, k=0.1 * s)
        for (x, y) in ((-0.9, 0.5), (0.9, 0.5), (0, 1.1), (-1.5, -0.2), (1.5, -0.2)):  # eye-spots on the frill
            q = hit(sc, fc_ + (F.r * x + fd * y) * s + fr * 3, -fr)
            if q is not None:
                sc.ellipsoid(q, (0.35, 0.35, 0.06), "#5a2412", axes=(F.r, fd), k=0.05)
    tl = bez([(0, 9.0, 13.0), (0, 15, 11), (3, 19, 6.5), (7.5, 20.5, 4.5)], 6)
    limb(sc, tl, np.linspace(2.8, 0.35, 6), SKIN, k=0.6)
    return _beast_fig({"head": F(0, 0.5, 0)})


def mammoth(sc):
    """Woolly mammoth, trunk curled, great spiral tusks."""
    FUR, FUR_DK, SKIN, IVORY_ = "#6a4228", "#4a2c1a", "#3a2c24", "#e6dcc2"
    std_material(sc); sc.material("satin", IVORY_)
    sc.texture((0.11, 5.0, 1), FUR, FUR_DK)
    base(sc, ground="#d8dde0", radius=16, rock="#7c7e80", rocks=[(-11, 7, 2.2, 1.7, 1.0), (11, -9, 1.6, 1.2, 0.6)],
         tufts=[])
    sc.ellipsoid((0, 1.0, 16.8), (5.4, 7.0, 5.8), FUR, k=1.2)  # well-fed barrel
    sc.ellipsoid((0, -3.0, 20.0), (4.6, 3.8, 4.9), FUR, k=1.2)  # shoulder hump
    sc.ellipsoid((0, 5.0, 15.5), (4.6, 3.8, 4.4), FUR, k=1.2)
    sc.ellipsoid((0, 0.5, 13.2), (4.6, 6.0, 2.6), FUR, k=1.2)  # belly hanging low between the legs
    for x in (-1, 1):
        for top, kn, ft in (((x * 2.8, -3.0, 13.0), (x * 3.0, -3.4, 8.0), (x * 3.0, -3.2, 3.6)),
                            ((x * 2.8, 5.0, 13.0), (x * 3.0, 5.4, 8.0), (x * 3.0, 5.0, 3.6))):
            limb(sc, [top, kn, ft], [1.9, 1.6, 1.5], FUR, k=0.6)
            sc.ellipsoid(np.asarray(ft) + (0, 0, -0.2), (1.6, 1.6, 0.6), SKIN, k=0.3)
            for a in (-0.5, 0, 0.5):
                d = unit((np.sin(a), -np.cos(a), 0))
                sc.ellipsoid(np.asarray(ft) + d * 1.35 + (0, 0, -0.3), (0.35, 0.3, 0.3), IVORY_, k=0.1)
        for i, y in enumerate(np.linspace(-6, 7.5, 13)):  # long shaggy coat hanging from the flanks
            p = hit(sc, (x * 9, y, 14.8 + 0.6 * np.sin(i * 1.7)), (-x, 0, 0))
            if p is not None:
                ln = 4.2 + 1.2 * np.sin(i * 2.3)
                sc.capsule(p + (-x * 0.5, 0, 1.0), p + (x * 0.35, 0.3, -ln), 0.75, 0.25, FUR_DK if i % 3 else FUR,
                           k=0.6, noise=(0.15, 3, 1))
    sc.ellipsoid((0, -6.5, 21.0), (2.6, 2.4, 3.0), FUR, k=0.9)
    sc.sphere((0, -6.2, 23.8), 1.8, FUR_DK, k=0.9)  # high domed crown
    for x in (-1, 1):
        sc.ellipsoid((x * 2.5, -5.6, 21.0), (0.5, 1.0, 1.2), FUR_DK, k=0.4)  # small ears
        # small, mild elephant eye: a brown gloss eyeball under a heavy wrinkled lid, set in a shallow fold
        out = unit((x * 0.6, -1, 0.1))
        q = sc.surface(np.array([x * 1.9, -8.0, 21.3]) + out * 3, -out)
        side = unit(np.cross(out, (0, 0, 1)))
        if q is not None:
            sc.sphere(q - out * 0.12, 0.27, "#2e1c10", k=0.04, mat="gloss")
            sc.sphere(q + out * 0.06 + (0, 0, 0.02), 0.13, "#0e0806", k=0.02, mat="gloss")  # pupil
            sc.ellipsoid(q + (0, 0, 0.32), (0.48, 0.28, 0.18), FUR_DK, axes=(side, out), k=0.12)
            sc.ellipsoid(q + (0, 0, -0.24), (0.4, 0.22, 0.13), FUR, axes=(side, out), k=0.12)
            sc.capsule(q + out * 0.05 + (x * 0.2, 0, 0.5) - side * 0.45,
                       q + out * 0.05 + (x * 0.2, 0, 0.5) + side * 0.45, 0.14, None, FUR_DK,
                       k=0.2)  # wrinkle over the lid
    tr = bez([(0, -8.6, 19.0), (0, -10.2, 15.0), (0, -9.6, 11.0), (0, -8.2, 8.5), (0, -7.0, 8.8), (0, -6.9, 10.2)], 9)
    limb(sc, tr, np.linspace(1.15, 0.45, 9), FUR_DK, k=0.4)
    for p in ((0, -8.6, 13.0), (0, -9.0, 15.0), (1.5, -8.0, 16.5), (-1.5, -8.0, 16.5)):  # beard of the throat
        sc.capsule(np.asarray(p, float) + (0, 1.0, 1.0), np.asarray(p, float) + (0, 1.4, -3.0), 0.8, 0.3, FUR_DK, k=0.6)
    sc.capsule((0, -6.4, 25.2), (0, -4.8, 26.0), 0.9, 0.4, FUR_DK, k=0.5)  # crown tuft
    for x in (-1, 1):
        tk = bez([(x * 1.2, -8.2, 17.6), (x * 2.6, -11.5, 12.0), (x * 4.4, -14.5, 13.2), (x * 3.6, -14.5, 17.0),
                  (x * 1.6, -12.8, 18.2)], 10)
        limb(sc, tk, np.linspace(0.6, 0.14, 10), IVORY_, k=0.2, sharp=0.95)
    sc.chain([(0, 7.6, 16.5), (0, 9.6, 14.0), (0, 10.0, 12.5)], [0.4, 0.3, 0.4], FUR_DK, k=0.2)  # tail and tuft
    return _beast_fig({"head": np.array([0, -7.5, 21.0])})


def giant_lizard(sc):
    """Giant monitor lizard on the prowl: body thrown into the side-to-side S-bend of a walking monitor, the right
    forefoot lifted mid-stride, head raised and swung toward the viewer, tongue tasting the air, tail sweeping round
    behind. Dark bands lie flush across the back like pattern, not bumps."""
    SKIN, BAND, BELLY, CLAW, TONGUE = "#5a5f3a", "#3a3d24", "#a8a07a", "#2a241c", "#8a2a3a"
    std_material(sc); sc.material("satin", SKIN, BAND, BELLY)
    sc.texture((0.04, 8.0, 0), SKIN, BAND)
    base(sc, ground="#7a6a4a", radius=16, rock="#8a7a62", rocks=[(10, -8, 2.6, 2.0, 1.4), (-11, -7, 1.6, 1.3, 0.6)],
         tufts=[(9, 9, 5, 1.2)], grass="#6a7a3a")
    n = 18
    sp = bez([(-2.4, -11.2, 8.9), (0.8, -7.0, 8.4), (2.6, -1.5, 7.9), (0.8, 4.5, 7.6), (-4.0, 10.0, 5.4),
              (-10.5, 14.5, 3.9), (-15.5, 12.0, 3.9), (-17.0, 7.5, 4.3)], n)
    rad = np.interp(np.arange(n), [0, 3, 6, 9, 11, 17], [1.9, 2.8, 3.0, 2.6, 1.6, 0.25])
    sp[:, 2] = np.maximum(sp[:, 2], 3.0 + rad * 0.85)
    limb(sc, sp, rad, SKIN, k=0.6)
    tang = [unit(sp[min(i + 1, n - 1)] - sp[max(i - 1, 0)]) for i in range(n)]
    side = [unit(np.cross(t, (0, 0, 1))) for t in tang]
    for i in range(1, 10):  # pale underside
        sc.ellipsoid(sp[i] + (0, 0, -rad[i] * 0.42), (rad[i] * 0.85, 1.3, rad[i] * 0.6), BELLY, axes=(side[i], tang[i]),
                     k=0.6, sharp=0.6)
    for i in range(2, 15, 2):  # dark bands sunk flush into the back, following the curve of the spine
        q = hit(sc, sp[i] + (0, 0, 8), (0, 0, -1))
        if q is not None:
            ra = q[2] - sp[i][2] + 0.04  # the body's real radius here, a hair proud of it
            sc.ellipsoid(sp[i], (ra, 0.55, ra), BAND, axes=(side[i], tang[i]), k=0.15, sharp=0.9,
                         clip=((0, 0, -1), sp[i] + (0, 0, ra * 0.25)), clipk=0.1)
    # sprawling legs: shoulders at sp[4], hips at sp[9]; side[] points to the lizard's left
    for ia, legs_ in ((4, (("L", 6.4, -2.4, 0.0), ("R", 5.4, -3.6, 2.4))), (9, (("L", 6.4, 2.6, 0.0), ("R", 6.4, -1.6, 0.0)))):
        c, t, s_ = sp[ia], tang[ia], side[ia]
        r = 1.0 if ia == 4 else 1.2
        for sd_, out, fwd_, lift in legs_:
            x = 1 if sd_ == "L" else -1
            sh = c + s_ * x * 1.8 - np.array([0, 0, 0.4])
            fc = c + s_ * x * out - t * fwd_
            fc[2] = 3.8 + lift
            el = (sh + fc) / 2 + s_ * x * 1.6 + np.array([0, 0, 2.0 + lift * 0.3])
            limb(sc, [sh, el, fc], [r * 1.4, r, r * 0.8], SKIN, k=0.4)
            sc.ellipsoid(fc, (r * 0.9, r * 1.0, 0.45), SKIN, axes=(s_, t), k=0.3)
            toes(sc, fc, -t + s_ * x * 0.4, 5, 0.9, 1.3 * r, 0.25, SKIN, CLAW, claw_len=0.6)
    hd = unit((-0.5, -1, 0.1))
    F = Frame(sp[0] + hd * 2.0 + np.array([0, 0, 0.3]), hd, (0, 0, 1), 1.7)
    with sc.dense(1.6):
        jaws_head(sc, F, SKIN, length=2.4, width=0.9, height=0.72, gape=0.12, n_teeth=6, eye="#c89a20",
                  tooth_len=0.18)
        t0 = F(0, 2.0, -0.55)
        sc.chain([F(0, 1.0, -0.5), t0, F(0, 3.1, -0.65)], [0.18, 0.16, 0.13], TONGUE, k=0.08, mat="gloss")
        for x in (-1, 1):  # forked tip
            sc.capsule(F(0, 3.1, -0.65), F(x * 0.35, 3.8, -0.6), 0.12, 0.1, TONGUE, k=0.04, mat="gloss")
    return _beast_fig({"head": F(0, 0.5, 0)})


BEASTS = {"giant_lizard": giant_lizard,"dragon": dragon, "dread_bear": dread_bear, "shoggoth": shoggoth, "kraken": kraken, "t_rex": t_rex,
          "velociraptor": velociraptor, "triceratops": triceratops, "mammoth": mammoth}
