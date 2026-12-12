"""Cambrian beach: vaguely menacing early-sea creatures out on the sand, and an ammonite. See GUIDE.md.

All of them are monster-sized tabletop enemies standing, crawling or rearing on a sandy beach base (sand ripples,
little shells, stranded weed). Original, freely stylised designs.
"""
import numpy as np

from body import base
from scene import unit, perp_frame
from characters2 import std_material, _beast_fig
from beasts import tentacle
from oddities import catmull, eyeball, tooth

SAND, SAND_DK, ROCK, WEED = "#dcc794", "#c6ad7c", "#c8b48a", "#3e6a30"
WHITE = "#ffffff"
Z = np.array([0.0, 0.0, 1.0])


# ---------------------------------------------------------------- helpers
def beach(sc, radius, seed, rocks=(), shells=("#e8b8c8", "#c8e0e8", "#f0e0b0", "#d8c8e8")):
    """Sandy beach base: wind ripples, a few little shells and a strand of weed."""
    base(sc, ground=SAND, rock=ROCK, grass="#6a8a3a", radius=radius, rocks=rocks)
    rng = np.random.default_rng(seed)
    with sc.part("base"):
        for j in range(6):  # ripples in the sand
            a0 = rng.uniform(0, 2 * np.pi)
            r0 = rng.uniform(0.25, 0.8) * radius
            c = np.array([r0 * np.cos(a0), r0 * np.sin(a0), 0.0])
            d = np.array([np.cos(a0 + 1.4), np.sin(a0 + 1.4), 0.0])
            pts = []
            for t in np.linspace(-1, 1, 7):
                p = c + d * t * 2.6 + np.array([-d[1], d[0], 0]) * 0.35 * np.sin(t * 3 + j)
                if np.hypot(p[0], p[1]) > radius - 0.8:
                    continue
                q = sc.surface((p[0], p[1], 5.0), (0, 0, -1))
                if q is not None:
                    pts.append(q - Z * 0.04)
            if len(pts) >= 3:
                sc.chain(pts, [0.16] * len(pts), SAND_DK, k=0.15, sharp=0.5)
        for i, col in enumerate(shells):  # little shells: cockles and periwinkles
            a = rng.uniform(0, 2 * np.pi); r_ = rng.uniform(0.62, 0.86) * radius
            p = np.array([r_ * np.cos(a), r_ * np.sin(a), 3.1])
            if i % 2:
                sc.ellipsoid(p, (0.6, 0.5, 0.3), col, k=0.1)
                for m in range(3):
                    sc.capsule(p + (-0.45 + 0.45 * m, -0.35, 0.05), p + (-0.2 + 0.2 * m, 0.3, 0.22), 0.08, None, "#ffffff", k=0.05)
            else:
                sc.sphere(p, 0.45, col, k=0.1)
                sc.sphere(p + (0.35, 0.2, 0.15), 0.25, col, k=0.15)
        a = rng.uniform(0, 2 * np.pi)
        p = np.array([0.72 * radius * np.cos(a), 0.72 * radius * np.sin(a), 3.15])
        for k_ in range(3):  # a strand of weed
            q = p + (k_ * 0.5, k_ * 0.35, 0)
            sc.chain([q + (0.7 * np.sin(t * 5 + k_), 2.2 * t * (1 if p[1] < 0 else -1), 0) for t in np.linspace(0, 1, 6)],
                     [0.2] * 6, WEED, k=0.1)


def segframe(P, i):
    """Tangent (toward the head), side (horizontal) and up (dorsal) at point i of a body spine."""
    P = np.asarray(P, float)
    t = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
    sv = unit(np.cross(t, Z))
    return t, sv, np.cross(sv, t)


def hz(v):
    """Horizontal unit part of v."""
    return unit(np.array([v[0], v[1], 0.0]))


def lobopod(sc, hip, foot, out, fwd, r, col, pad, claw_col, lift=1.0):
    """Stubby fleshy leg from hip to a foot on the sand, with a pad and two hooked claws."""
    hip, foot = np.asarray(hip, float), np.asarray(foot, float)
    knee = (hip + foot) / 2 + out * 0.7 * r + Z * lift
    sc.chain([hip, knee, foot + Z * 0.35], [r, r * 0.85, r * 0.75], col, k=0.25, noise=(0.03, 8, 0))
    sc.ellipsoid(foot + Z * 0.2, (r * 1.05, r * 1.15, r * 0.55), pad, k=0.15)
    for a in (-0.35, 0.35):
        d = unit(fwd * np.cos(a) + out * np.sin(a))
        b = foot + d * r * 0.7 + Z * 0.2
        sc.chain([b, b + d * r * 0.7 + Z * 0.1, b + d * r * 1.3 - Z * 0.25], [r * 0.3, r * 0.2, 0.07], claw_col, k=0.04,
                 sharp=1.0, mat="satin")


def stalk_eye(sc, b, tip, r, eye, stalk, rim=None, look=None):
    """Eye on a stalk: glossy ball, a rim/brow and a catchlight facing `look`."""
    b, tip = np.asarray(b, float), np.asarray(tip, float)
    d = unit(tip - b)
    look = unit(look if look is not None else d)
    sc.capsule(b, tip, r * 0.55, r * 0.42, stalk, k=0.2)
    sc.sphere(tip + d * r * 0.5, r, eye, k=0.12, sharp=0.95, mat="gloss")
    if rim:
        sc.torus(tip + d * r * 0.25, d, r * 0.85, r * 0.22, colour=rim, k=0.1)
    q = sc.surface(tip + d * r * 0.5 + look * (r + 2), -look)
    if q is not None:
        u, v = perp_frame(look)
        sc.sphere(q + (u + v) * r * 0.28 - look * 0.05, max(0.12, r * 0.15), WHITE, k=0.01, sharp=1.0, mat="gloss")


def toothed_mouth(sc, c, n, R, lip, teeth, throat, count=12, tlen=0.6):
    """Circular mouth facing n at c: a raised lip ring, a dark throat and teeth pointing inward."""
    c, n = np.asarray(c, float), unit(n)
    u, v = perp_frame(n)
    sc.torus(c, n, R, R * 0.36, colour=lip, k=0.2)
    sc.sphere(c + n * 0.15, R * 0.72, None, op="s", k=0.1)
    sc.sphere(c - n * R * 1.15, R * 0.7, throat, k=0.05, sharp=1.0)
    for j in range(count):
        a = j * 2 * np.pi / count
        d = np.cos(a) * u + np.sin(a) * v
        tooth(sc, c + d * R * 0.8 + n * 0.1, unit(-d - n * 0.45), tlen, max(0.13, R * 0.14), teeth)


# ---------------------------------------------------------------- anomalocaris
def cb_anomalocaris(sc):
    """A big anomalocarid striding up the beach on stubby clawed lobopods, its lobed side flaps drooping, front end
    reared: two spined grasping arms raised (one high and curling, one reaching), a round mouth of inward teeth under
    the head, eyes on stalks, a tail fan of oily blue blades."""
    RED, RED_DK, RED_LT, FLAP, EDGE, EYE, TEETH_C, MOUTH_C, SPINE = ("#a3302c", "#5a1824", "#d0604a", "#b8483a",
                                                                     "#3c6e8c", "#101018", "#efe0b0", "#2a0a12", "#e8c890")
    std_material(sc)
    sc.material("gloss", RED, RED_DK, RED_LT, EDGE, EYE, TEETH_C, MOUTH_C)
    sc.material("satin", FLAP, SPINE)
    beach(sc, 15.0, 3, rocks=[(9, 8, 1.4, 1.1, 0.5)])
    ctrl = [(1.4, 10.5, 4.4), (0.8, 6.8, 5.0), (0.0, 3.0, 6.1), (-0.6, -0.8, 7.9), (-0.9, -4.2, 10.4)]
    n = 11
    S = catmull(ctrl, n)
    W = [1.3, 1.7, 2.1, 2.5, 2.8, 3.0, 3.1, 3.1, 3.0, 2.9, 2.8]
    for i, p in enumerate(S):  # body segments, banded at the joins
        t, sv, up = segframe(S, i)
        w = W[i]
        sc.ellipsoid(p, (w, 1.3, 0.6 * w), RED if i % 2 else RED_LT, axes=(sv, t), k=0.35, sharp=0.6)
        if i < n - 1:
            m = (p + S[i + 1]) / 2
            sc.ellipsoid(m + up * 0.05, (w * 1.0, 0.22, 0.62 * w), RED_DK, axes=(sv, t), k=0.15, sharp=0.9)
        sc.ellipsoid(p + up * 0.5 * w, (0.5, 1.2, 0.3), RED_DK, axes=(sv, t), k=0.3)  # dorsal ridge
        if i >= 1:
            for s in (-1, 1):  # lobed swimming flaps, drooping on land
                droop = 0.45 + 0.1 * np.sin(i * 1.7 + s)
                out = unit(s * sv - up * droop)
                c = p + s * sv * w * 0.7 + out * 1.6 - t * 0.35
                fl = 1.2 + 0.9 * np.sin(np.pi * i / n)
                sc.ellipsoid(c, (fl + 0.5, 1.35, 0.22), FLAP, axes=(out, t), k=0.25, sharp=0.6)
                sc.ellipsoid(c + out * (fl + 0.1), (0.6, 1.25, 0.25), EDGE, axes=(out, t), k=0.15, sharp=0.6, mat="gloss")
    # stubby lobopods under the body, mid-stride
    for i in (1, 3, 5, 7):
        p = S[i]
        t, sv, up = segframe(S, i)
        th = hz(t)
        for s in (-1, 1):
            stride = (1.4 if (i // 2 + (s > 0)) % 2 else -1.0) + (0.3 if s > 0 else 0)
            hip = p - up * 0.45 * W[i] + s * sv * W[i] * 0.45
            foot = hip + s * sv * (2.0 + 0.15 * i) + th * stride
            foot[2] = 3.15
            lobopod(sc, hip, foot, s * sv, th, 0.7, RED, RED_DK, SPINE, lift=0.8)
    # tail fan: three pairs of blades, slightly upturned
    t, sv, up = segframe(S, 0)
    tb = hz(-t)
    for j, (spread, L) in enumerate(((0.3, 3.4), (0.75, 2.9), (1.15, 2.3))):
        for s in (-1, 1):
            d = unit(tb * np.cos(spread) + s * sv * np.sin(spread) + Z * (0.2 + 0.1 * j))
            perp = unit(np.cross(Z, d))
            sc.ellipsoid(S[0] + d * (L * 0.5 + 0.4), (L * 0.55, 0.7, 0.16), EDGE if j % 2 else FLAP, axes=(d, perp),
                         k=0.2, sharp=0.6)
    # head
    t, sv, up = segframe(S, n - 1)
    F = hz(t)
    hc = S[-1] + t * 1.8
    sc.ellipsoid(hc, (2.7, 2.4, 1.9), RED, axes=(sv, t), k=0.5)
    sc.ellipsoid(hc + up * 0.7 + t * 0.2, (2.3, 2.5, 1.4), RED_DK, axes=(sv, t), k=0.25, sharp=0.7)  # head shield
    mn = unit(-up * 0.8 + t * 0.6)
    q = sc.surface(hc + mn * 5, -mn)
    q = q if q is not None else hc + mn * 1.8
    toothed_mouth(sc, q, mn, 1.15, RED_LT, TEETH_C, MOUTH_C, count=12, tlen=0.65)
    for s, lift in ((-1, 1.2), (1, 0.7)):  # eyes on stalks, one cocked higher
        b = hc + s * sv * 1.7 + up * 0.9 - t * 0.3
        tip = b + s * sv * 1.9 + up * 1.4 * lift + t * 0.3
        stalk_eye(sc, b, tip, 0.85, EYE, RED, rim=RED_DK, look=unit(F * 1.0 + s * sv * 0.4 + Z * 0.2))
    # frontal grasping appendages: (side, forward, up) offsets from the root
    arms = {-1: [(0, 0, 0), (0.6, 1.1, 2.0), (1.2, 1.7, 4.5), (1.6, 2.6, 6.6), (1.9, 4.2, 7.4), (1.8, 5.5, 6.3),
                 (1.4, 5.5, 4.8), (1.0, 4.6, 4.2)],
            1: [(0, 0, 0), (0.5, 1.8, 0.5), (1.0, 3.6, 1.0), (1.3, 5.4, 0.7), (1.3, 6.8, -0.3), (1.1, 7.2, -1.6),
                (0.8, 6.4, -2.4)]}
    for s, offs in arms.items():
        root = hc + t * 1.6 - up * 0.5 + s * sv * 0.9
        pts = catmull([root + s * sv * a + F * b_ + Z * c for a, b_, c in offs], 16)
        rr = np.linspace(0.9, 0.3, len(pts))
        sc.chain(pts, rr, RED_LT, k=0.15, sharp=0.6)
        prev = -up
        for i in range(1, len(pts) - 1):
            tg = unit(pts[i + 1] - pts[i - 1])
            sc.torus(pts[i], tg, rr[i] * 0.92, max(0.12, rr[i] * 0.18), colour=RED_DK, k=0.08)
            cv = pts[i - 1] + pts[i + 1] - 2 * pts[i]
            nrm = unit(cv - tg * tg.dot(cv)) if np.linalg.norm(cv) > 1e-3 else prev
            prev = nrm
            if i % 2 == 0 or i < 3:
                continue
            side = unit(np.cross(tg, nrm))
            for o in (-1, 1):  # paired spines on the grasping side
                tooth(sc, pts[i] + nrm * rr[i] * 0.5 + side * o * rr[i] * 0.35, unit(nrm + tg * 0.35 + side * o * 0.2),
                      0.55 + 0.8 * rr[i], max(0.13, rr[i] * 0.3), SPINE)
        tooth(sc, pts[-1], unit(pts[-1] - pts[-2]), 0.7, 0.2, SPINE)
    return _beast_fig({"head": hc})


# ---------------------------------------------------------------- hallucigenia
def cb_hallucigenia(sc):
    """A long pale worm on seven pairs of clawed tentacle legs, a double row of oily violet-to-teal spines up its
    back, the front pair of legs lifted, the blind head blob raised and turned toward you, sniffing, ringed with
    little teeth."""
    FLESH, FLESH_DK, SP1, SP2, CLAWC, EYE, MOUTHC, TEETH_C = ("#d9b8a8", "#9a6a64", "#2a2440", "#58c8b8", "#2a2020",
                                                             "#0c0a0e", "#5a1424", "#efe4c8")
    std_material(sc)
    sc.material("gloss", SP1, SP2, EYE, MOUTHC, TEETH_C)
    sc.material("satin", FLESH, FLESH_DK, CLAWC)
    beach(sc, 14.0, 5, rocks=[(-9, -6, 1.2, 1.0, 0.45)])
    ctrl = [(1.5, 11.5, 3.9), (1.0, 8.5, 7.2), (0.2, 4.0, 9.4), (-0.4, -1.0, 9.8), (-0.6, -4.6, 10.4),
            (-1.1, -7.0, 12.2), (-2.0, -9.0, 14.4)]
    S = catmull(ctrl, 30)
    n = len(S)
    rad = [0.45 + 1.05 * min(1, i / 9) if i < 22 else 1.5 - 0.35 * (i - 22) / 7 for i in range(n)]
    sc.chain(S, rad, FLESH, k=0.3, sharp=0.7)
    for i in range(1, n - 2, 2):  # annulations
        t, sv, up = segframe(S, i)
        sc.torus(S[i], t, rad[i] * 0.97, 0.13, colour=FLESH_DK, k=0.1, sharp=0.6)
    # head blob, sniffing upward and toward the viewer
    hd = unit(S[-1] - S[-4])
    hb = S[-1] + hd * 0.6
    u, v = perp_frame(hd)
    sc.ellipsoid(hb, (1.75, 1.6, 2.1), FLESH, axes=(u, v), k=0.4, noise=(0.04, 9, 0))
    q = sc.surface(hb + hd * 5, -hd)
    q = q if q is not None else hb + hd * 2.0
    toothed_mouth(sc, q, hd, 0.75, FLESH_DK, TEETH_C, MOUTHC, count=10, tlen=0.45)
    side = unit(np.cross(hd, Z))
    top = unit(np.cross(side, hd))
    for s, a in ((-1, 0.0), (1, 0.0), (-1, 0.6), (1, 0.6)):  # four beady eyes
        d = unit(top * 0.8 + s * side * (0.5 + a * 0.4) + hd * (0.5 - a))
        q = sc.surface(hb + d * 5, -d)
        if q is not None:
            sc.sphere(q, 0.28 - 0.06 * (a > 0), EYE, k=0.04, sharp=1.0, mat="gloss")
            sc.sphere(q + d * 0.18 + top * 0.08, 0.12, WHITE, k=0.01, sharp=1.0)
    # head feelers, waving
    for j, (s, ph) in enumerate(((-1, 0.0), (1, 1.2), (-1, 2.0), (1, 2.9))):
        i = 25 - j
        t, sv, up = segframe(S, i)
        b = S[i] - up * rad[i] * 0.4 + s * sv * rad[i] * 0.4
        pts = [b, b + s * sv * 1.0 - Z * 0.6 + hz(t) * 0.8,
               b + s * sv * (1.6 + 0.4 * np.sin(ph)) - Z * 1.2 + hz(t) * 2.0,
               b + s * sv * (1.8 + 0.6 * np.cos(ph)) - Z * (0.6 + 0.8 * np.sin(ph)) + hz(t) * 3.0]
        sc.chain(catmull(pts, 7), list(np.linspace(0.38, 0.16, 7)), FLESH, k=0.12)
    # back spines: two rows, longest mid-body
    for j in range(7):
        i = 6 + j * 3
        t, sv, up = segframe(S, i)
        L = 4.0 + 2.2 * np.sin(np.pi * (j + 0.5) / 7)
        for s in (-1, 1):
            lean = 0.35 + 0.12 * np.sin(j * 2.1 + s)
            d = unit(up + s * sv * lean - t * 0.4)
            b = S[i] + up * rad[i] * 0.4 + s * sv * rad[i] * 0.35
            m = b + d * L * 0.55 - t * 0.15
            sc.capsule(b, m, 0.5, 0.3, SP1, k=0.15, sharp=0.6, mat="gloss")
            sc.capsule(m, m + unit(d - t * 0.15) * L * 0.45, 0.3, 0.07, SP2, k=0.05, sharp=0.5, mat="gloss")
    # seven pairs of tentacle legs; the front pair lifted, feeling the air
    for j in range(7):
        i = 4 + j * 3
        t, sv, up = segframe(S, i)
        th = hz(t)
        for s in (-1, 1):
            hip = S[i] - up * rad[i] * 0.55 + s * sv * rad[i] * 0.45
            stride = 1.2 * np.sin(j * 1.9 + (s > 0) * 2.2)
            if j == 6:
                foot = hip + s * sv * (1.6 + 0.6 * (s > 0)) + th * 3.2 + Z * (0.5 if s > 0 else -1.5)
                mid = hip + s * sv * 1.0 - Z * 1.6 + th * 1.0
            else:
                foot = hip + s * sv * (2.8 + 0.3 * j) + th * stride
                foot[2] = 3.15
                mid = (hip + foot) / 2 + s * sv * 0.9 + Z * 0.8
            pts = catmull([hip, mid, foot + Z * 0.35], 8)
            sc.chain(pts, list(np.linspace(0.62, 0.36, 8)), FLESH, k=0.2, sharp=0.7)
            fd = unit(th + s * sv * 0.3)
            for o in (-0.3, 0.3):  # two claws
                c0 = foot + Z * 0.3
                d = unit(fd + s * sv * o - Z * 0.2)
                sc.chain([c0, c0 + d * 0.6 + Z * 0.15, c0 + d * 1.0 - Z * 0.25], [0.22, 0.16, 0.07], CLAWC, k=0.04,
                         sharp=1.0)
    return _beast_fig({"head": hb})


# ---------------------------------------------------------------- opabinia
def cb_opabinia(sc):
    """A segmented olive-and-ochre hunter on stubby legs, gill flaps sheened violet, a fan of orange tail blades,
    five mushroom eyes on stalks staring every way, and a long ringed proboscis arched high over its head, its
    spiny claw gaping down at you."""
    BODY, BAND, GILL, GILL_LT, EYEC, RIM, CLAWC, BELLY, TAIL = ("#4a5a3a", "#b89a4a", "#5a3a7a", "#9a7ac0",
                                                               "#141014", "#e08a2a", "#e8d4a0", "#8a8a5a", "#d0602a")
    std_material(sc)
    sc.material("gloss", GILL, GILL_LT, EYEC, CLAWC)
    sc.material("satin", BODY, BAND, BELLY, TAIL, RIM)
    beach(sc, 14.5, 9, rocks=[(9, 6, 1.3, 1.0, 0.45)])
    ctrl = [(0.8, 9.0, 4.5), (0.4, 5.2, 5.3), (0.0, 1.4, 6.5), (-0.3, -2.4, 7.9)]
    n = 10
    S = catmull(ctrl, n)
    W = [1.2, 1.5, 1.8, 2.0, 2.1, 2.1, 2.0, 1.9, 1.8, 1.7]
    for i, p in enumerate(S):
        t, sv, up = segframe(S, i)
        w = W[i]
        sc.ellipsoid(p, (w, 1.05, 0.75 * w), BODY, axes=(sv, t), k=0.35, sharp=0.7, noise=(0.03, 9, 0))
        sc.ellipsoid(p - up * 0.35 * w, (w * 0.8, 0.9, 0.45 * w), BELLY, axes=(sv, t), k=0.3, sharp=0.6)
        if i < n - 1:
            sc.ellipsoid((p + S[i + 1]) / 2 + up * 0.1, (w * 0.98, 0.25, 0.73 * w), BAND, axes=(sv, t), k=0.15)
        for s in (-1, 1):  # gill flaps overlapping backward
            out = unit(s * sv - up * 0.3 - t * 0.25)
            c = p + s * sv * w * 0.75 + out * 1.0
            sc.ellipsoid(c, (1.5, 1.1, 0.2), GILL, axes=(out, t), k=0.2, sharp=0.6)
            sc.ellipsoid(c + out * 0.9 + up * 0.08, (0.6, 0.95, 0.22), GILL_LT, axes=(out, t), k=0.12, sharp=0.5)
    for i in (1, 3, 5, 7, 8):
        t, sv, up = segframe(S, i)
        th = hz(t)
        for s in (-1, 1):
            stride = 0.9 * np.sin(i * 1.3 + (s > 0) * 2.5)
            hip = S[i] - up * 0.5 * W[i] + s * sv * W[i] * 0.4
            foot = hip + s * sv * 1.9 + th * stride
            foot[2] = 3.15
            lobopod(sc, hip, foot, s * sv, th, 0.55, BODY, BELLY, CLAWC, lift=0.6)
    t, sv, up = segframe(S, 0)
    tb = hz(-t)
    for j, (spread, L) in enumerate(((0.3, 2.9), (0.75, 2.5), (1.15, 2.0))):  # tail fan, blades upturned
        for s in (-1, 1):
            d = unit(tb * np.cos(spread) + s * sv * np.sin(spread) + Z * (0.45 + 0.15 * j))
            perp = unit(np.cross(Z, d))
            sc.ellipsoid(S[0] + d * (L * 0.5 + 0.3), (L * 0.55, 0.65, 0.15), TAIL if j != 1 else GILL, axes=(d, perp),
                         k=0.2, sharp=0.6)
    # head
    t, sv, up = segframe(S, n - 1)
    F = hz(t)
    hc = S[-1] + t * 1.5
    sc.ellipsoid(hc, (1.9, 1.9, 1.5), BODY, axes=(sv, t), k=0.45)
    eyes = [(0.0, 0.2, 2.6, 0.0), (-1.0, -0.4, 2.0, -0.5), (1.0, -0.5, 1.8, 0.6), (-1.1, 0.7, 2.2, -0.2),
            (1.0, 0.8, 2.4, 0.3)]
    for k_, (a, b_, L, tilt) in enumerate(eyes):  # five eyes on stalks, each looking its own way
        base_p = hc + sv * a * 0.9 + t * b_ * 0.9 + up * 1.1
        d = unit(up + sv * (a * 0.5 + tilt) + t * (b_ * 0.5 + 0.15))
        look = unit(F + sv * (a * 0.8 + tilt) + Z * 0.2)
        stalk_eye(sc, base_p, base_p + d * L, 0.62, EYEC, BODY, rim=RIM, look=look)
    # proboscis: up from under the head, arching high, claw gaping down-forward
    pb = hc + t * 1.2 - up * 0.6
    offs = [(0, 0, 0), (0.2, 1.4, -0.3), (0.5, 2.8, 1.0), (0.9, 3.3, 3.6), (1.4, 3.6, 6.4), (1.8, 4.9, 8.0),
            (2.0, 6.5, 7.6), (2.1, 7.6, 6.2)]
    pts = catmull([pb + sv * a + F * b_ + Z * c for a, b_, c in offs], 20)
    rr = np.linspace(0.62, 0.36, len(pts))
    sc.chain(pts, rr, BODY, k=0.15, sharp=0.7)
    for i in range(1, len(pts) - 1, 2):
        sc.torus(pts[i], unit(pts[i + 1] - pts[i - 1]), rr[i] * 0.95, 0.13, colour=BAND, k=0.08)
    end = pts[-1]
    d = unit(pts[-1] - pts[-2])
    side = unit(np.cross(d, Z))
    jup = unit(np.cross(side, d))
    sc.sphere(end, 0.55, BODY, k=0.2)
    for o, gape in ((1, 0.75), (-1, 0.7)):  # the two jaws of the claw, spined on the inside
        n_ = jup * o
        a0 = end + d * 0.2
        jaw = [a0, a0 + d * 0.9 + n_ * gape, a0 + d * 1.9 + n_ * gape * 0.8, a0 + d * 2.5 + n_ * 0.1]
        sc.chain(jaw, [0.42, 0.36, 0.26, 0.1], CLAWC, k=0.1, sharp=0.9, mat="gloss")
        for m in (1, 2):
            tooth(sc, jaw[m] - n_ * 0.2, unit(-n_ + d * 0.3), 0.55, 0.14, CLAWC)
    return _beast_fig({"head": hc + up * 1.5})


# ---------------------------------------------------------------- wiwaxia
def cb_wiwaxia(sc):
    """A huge armoured slug inching forward, its back humped mid-step, shingled all over with oily petrol-sheen
    scales and two rows of tall sword-like blades; under the front lip a rasping mouth of hooked teeth."""
    SCALES = ("#1c2a3c", "#24504e", "#4a3466", "#5e6a2c", "#8a6428", "#2c3c6a")
    SPINE_C, SPINE_TIP, FOOT, FOOT_DK, TEETH_C, MOUTHC = "#22262e", "#9ac8d0", "#b88878", "#6a3a3a", "#e8dcc0", "#2a0a10"
    std_material(sc)
    sc.material("gloss", *SCALES, SPINE_C, SPINE_TIP, TEETH_C, MOUTHC)
    sc.material("satin", FOOT, FOOT_DK)
    beach(sc, 15.0, 11, rocks=[(-9, 7, 1.3, 1.1, 0.5)])
    ctrl = [(0.6, 10.0, 4.3), (0.3, 5.5, 6.3), (0.0, 0.8, 7.8), (-0.4, -4.2, 6.8), (-0.7, -8.8, 4.9)]
    n = 14
    S = catmull(ctrl, n)
    W = [1.6 + 3.3 * np.sin(np.pi * (i + 0.6) / (n + 0.2)) ** 0.6 for i in range(n)]
    for i, p in enumerate(S):  # the soft body
        t, sv, up = segframe(S, i)
        sc.ellipsoid(p, (W[i], 1.5, 0.62 * W[i]), FOOT, axes=(sv, t), k=0.5, sharp=0.6)
    for i in (0, 1, 2, n - 3, n - 2, n - 1):  # the creeping sole, gripping at both ends of the arch
        p = S[i]
        t, sv, up = segframe(S, i)
        sc.ellipsoid((p[0], p[1], 3.5), (W[i] * 0.9, 1.6, 0.7), FOOT_DK, axes=(sv, hz(t)), k=0.5, sharp=0.5,
                     noise=(0.05, 6, 0))
    rng = np.random.default_rng(4)
    for i in range(n):  # shingled scales, staggered rows
        t, sv, up = segframe(S, i)
        angs = np.linspace(-100, 100, 9) + (11 if i % 2 else 0)
        for a in np.radians(angs):
            if abs(a) > np.radians(104):
                continue
            dr = up * np.cos(a) + sv * np.sin(a)
            q = sc.surface(S[i] + dr * (W[i] + 3), -dr)
            if q is None:
                continue
            around = unit(np.cross(dr, t))
            sc.ellipsoid(q + dr * 0.05 - t * 0.2, (0.9, 1.15, 0.17), SCALES[rng.integers(len(SCALES))],
                         axes=(around, unit(t - dr * 0.3)), k=0.08, sharp=0.9)
    # two rows of tall blades along the back, sweeping back and out
    for i in range(3, n - 2):
        t, sv, up = segframe(S, i)
        for s in (-1, 1):
            a = np.radians(48 + 8 * np.sin(i * 1.3 + s))
            dr = up * np.cos(a) + s * sv * np.sin(a)
            q = sc.surface(S[i] + dr * (W[i] + 4), -dr)
            if q is None:
                continue
            L = 4.0 + 3.0 * np.sin(np.pi * (i - 2) / (n - 4)) + 0.6 * np.sin(i * 2.7 + s)
            d = unit(dr * 1.0 + up * 0.5 - t * (0.45 + 0.04 * i))
            tp = unit(t - d * d.dot(t))
            sc.ellipsoid(q + d * (L * 0.5 - 0.4), (L * 0.5, 0.55, 0.13), SPINE_C, axes=(d, tp), k=0.1, sharp=0.6)
            sc.ellipsoid(q + d * (L * 0.76 - 0.4), (L * 0.26, 0.42, 0.15), SPINE_TIP, axes=(d, tp), k=0.05, sharp=0.5)
            sc.capsule(q - d * 0.3, q + d * (L - 0.6), 0.22, 0.08, SPINE_C, k=0.06)
    # the mouth: a rasp of hooked teeth under the front lip
    t, sv, up = segframe(S, n - 1)
    F = hz(t)
    front = S[-1] + t * 1.0
    mn = unit(F - Z * 0.35)
    q = sc.surface(front + mn * 5 - up * 0.3, -mn)
    q = q if q is not None else front + mn * 1.4
    sc.ellipsoid(q, (1.5, 0.7, 0.75), None, axes=(sv, mn), op="s", k=0.2)
    sc.ellipsoid(q - mn * 1.0, (1.4, 0.8, 0.7), MOUTHC, axes=(sv, mn), k=0.05, sharp=1.0)
    for row, zz in ((0, -0.35), (1, 0.3)):
        for x in np.linspace(-1.05, 1.05, 6 - row):
            b = q - mn * 0.4 + sv * x + Z * zz
            tooth(sc, b, unit(mn * 1.0 - Z * zz * 1.5 + sv * x * 0.2), 0.7, 0.17, TEETH_C)
    return _beast_fig({"head": front + up * 0.8})


# ---------------------------------------------------------------- trilobite
def cb_trilobite(sc):
    """A giant trilobite reared up like a cobra on its rear legs, tail plate on the sand, a fringe of jointed legs
    clawing at the air, its bronze carapace sheened with verdigris; long genal spines, antennae, and compound eyes
    raised on stalks to watch you."""
    CARA, CARA_LT, SHEEN, LEG, LEG_DK, VENT, EYEC, FACET = ("#4a3424", "#8a6a3a", "#3e6a66", "#b8705a", "#6a3a2a",
                                                           "#d8a888", "#2a1a08", "#e8c860")
    std_material(sc)
    sc.material("gloss", CARA, CARA_LT, SHEEN, EYEC, FACET)
    sc.material("satin", LEG, LEG_DK, VENT)
    beach(sc, 14.0, 21, rocks=[(-9, 6, 1.3, 1.0, 0.45)])
    ctrl = [(0.6, 9.6, 4.0), (0.4, 6.8, 4.4), (0.1, 4.4, 6.2), (-0.2, 3.1, 9.4), (-0.4, 2.2, 12.8),
            (-0.6, 0.7, 16.2), (-0.9, -1.6, 18.6)]
    n = 13
    S = catmull(ctrl, n)
    sc.chain(S, [1.8] * n, VENT, k=0.3)  # the soft ventral body joining everything
    for i in range(2, n):  # thoracic segments: axial ring, pleurae, pleural spines
        p = S[i]
        t, sv, up = segframe(S, i)
        sc.ellipsoid(p + up * 0.7, (1.5, 0.78, 1.0), CARA_LT, axes=(sv, t), k=0.15, sharp=0.8)
        for s in (-1, 1):
            out = unit(s * sv - up * 0.18)
            sc.ellipsoid(p + up * 0.2 + out * 2.6, (2.5, 0.72, 0.38), CARA, axes=(out, t), k=0.15, sharp=0.8)
            tip = p + up * 0.0 + out * 4.9
            sc.capsule(tip - out * 0.4, tip - t * 1.3 + out * 0.5, 0.36, 0.1, CARA, k=0.1)
    # pygidium: the tail shield on the sand
    t, sv, up = segframe(S, 0)
    pg = S[0] - t * 0.4
    sc.ellipsoid(pg + up * 0.3, (3.6, 2.6, 0.9), CARA, axes=(sv, t), k=0.3)
    for j in range(3):
        sc.ellipsoid(pg + up * 0.85 + t * (0.9 - 0.8 * j), (1.2 - 0.25 * j, 0.4, 0.55), CARA_LT, axes=(sv, t), k=0.15)
    # cephalon
    t, sv, up = segframe(S, n - 1)
    hc = S[-1] + t * 2.2 + up * 0.3
    sc.ellipsoid(hc, (5.0, 3.0, 1.3), CARA, axes=(sv, t), k=0.3)
    sc.torus(hc - up * 0.1, up, 5.0, 0.4, Rv=3.0, u=sv, colour=CARA_LT, k=0.2)  # rim
    sc.ellipsoid(hc + up * 0.9 + t * 0.5, (1.7, 2.4, 1.4), SHEEN, axes=(sv, t), k=0.3, sharp=0.8, mat="gloss")
    for j in range(2):  # glabellar furrows
        sc.ellipsoid(hc + up * 1.9 + t * (-0.4 + 0.9 * j), (1.5, 0.12, 0.3), CARA, axes=(sv, t), k=0.05)
    for s, sw in ((-1, 0.3), (1, -0.2)):  # genal spines sweeping back
        b = hc + s * sv * 4.4 - t * 1.6
        sc.chain([b, b + s * sv * 1.3 - t * 3.0 - up * 0.3, b + s * sv * (1.6 + sw) - t * 7.0 - up * 0.8],
                 [0.6, 0.4, 0.12], CARA_LT, k=0.15)
    for s, lean in ((-1, 0.25), (1, -0.15)):  # stalked compound eyes, turned to the viewer
        b = hc + s * sv * 2.5 + up * 0.7 - t * 0.2
        d = unit(up + s * sv * (0.3 + lean) + t * 0.5)
        top = b + d * 2.6
        sc.capsule(b, top, 0.55, 0.42, CARA, k=0.2)
        ec = top + d * 0.6
        sc.ellipsoid(ec, (0.85, 0.85, 1.0), EYEC, axes=(sv, unit(np.cross(d, sv))), k=0.12, mat="gloss")
        with sc.detail(0.08):  # facets
            for zz in np.linspace(-0.75, 0.75, 6):
                for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):
                    rr = np.sqrt(max(0.0, 1 - zz * zz))
                    dirn = rr * (np.cos(a + zz * 3) * sv + np.sin(a + zz * 3) * unit(np.cross(d, sv))) + zz * d
                    sc.point(ec + 0.85 * rr * (np.cos(a + zz * 3) * sv + np.sin(a + zz * 3) * unit(np.cross(d, sv)))
                             + d * zz * 1.0 + dirn * 0.02, FACET, 1.0, mat="gloss")
        sc.torus(top + d * 0.1, d, 0.7, 0.2, colour=CARA_LT, k=0.1)  # brow ring
    # antennae, curling forward and down
    for s, ph in ((-1, 0.0), (1, 1.0)):
        b = hc - up * 0.7 + t * 2.4 + s * sv * 0.9
        F = np.array([0.0, -1.0, 0.0])
        pts = catmull([b, b + F * 1.6 + s * sv * 0.8 - Z * 0.4, b + F * 3.4 + s * sv * (2.0 + ph) - Z * 1.6,
                       b + F * 4.6 + s * sv * (3.0 + ph) - Z * (3.6 - ph), b + F * 4.2 + s * sv * (3.8 + ph) - Z * (5.0 - ph)], 12)
        sc.chain(pts, list(np.linspace(0.34, 0.15, 12)), LEG_DK, k=0.1)
    # legs: rear pairs planted in the sand, the rest a fringe clawing at the air
    rng = np.random.default_rng(8)
    for i in range(1, n):
        p = S[i]
        t, sv, up = segframe(S, i)
        for s in (-1, 1):
            hip = p - up * 1.1 + s * sv * 1.0
            if i <= 4:
                foot = hip + s * sv * (2.8 + 0.3 * i) + np.array([0, -1.2 + 0.9 * (i % 2) - 0.6 * (s > 0), 0])
                foot[2] = 3.2
                knee = (hip + foot) / 2 + s * sv * 0.8 + Z * 1.0
            else:
                reach = rng.uniform(1.8, 3.0)
                knee = hip + s * sv * 1.4 - up * 1.0 + t * 0.2
                foot = knee + unit(-up * 1.0 + s * sv * 0.5 - t * rng.uniform(0.2, 0.8)) * reach
            pts = catmull([hip, knee, foot], 6)
            sc.chain(pts, list(np.linspace(0.48, 0.2, 6)), LEG, k=0.12, sharp=0.8)
            for m in (1, 3):
                sc.torus(pts[m], unit(pts[m + 1] - pts[m - 1]), 0.4 - 0.04 * m, 0.12, colour=LEG_DK, k=0.06)
            d = unit(pts[-1] - pts[-2])
            sc.chain([pts[-1], pts[-1] + d * 0.5 - Z * 0.15, pts[-1] + d * 0.8 - Z * 0.45], [0.2, 0.13, 0.06], LEG_DK,
                     k=0.04, sharp=1.0)
            if i > 4:  # feathery gill branch over the leg
                g = hip + s * sv * 0.5 - up * 0.3
                sc.ellipsoid(g + unit(s * sv - up * 0.4) * 1.1, (1.2, 0.35, 0.14), VENT,
                             axes=(unit(s * sv - up * 0.4), t), k=0.1)
    return _beast_fig({"head": hc + up * 2.0})


# ---------------------------------------------------------------- ammonite
def cb_ammonite(sc):
    """A giant ammonite hauling itself over the sand: a ribbed, flame-banded coil with frilly painted sutures and a
    nacre-lined aperture, a leathery hood, a big slit-pupilled golden eye, a black beak, and ten suckered tentacles
    dragging it forward, two raised and curling."""
    SH, SH_DK, SUT, NAC, FL, FL_LT, HOOD, BEAK, IRIS = ("#e6d6b4", "#9a6236", "#4a2e1c", "#efe0ee", "#6a2442",
                                                        "#d88aa0", "#3a1a2a", "#141012", "#e0a020")
    std_material(sc)
    sc.material("gloss", SH, SH_DK, NAC, BEAK, FL, FL_LT)
    sc.material("satin", SUT, HOOD)
    beach(sc, 15.0, 13, rocks=[(9, -7, 1.3, 1.0, 0.45)])
    D = unit((-0.45, -0.89, 0.0))  # crawl direction
    A = unit(np.cross(D, Z))  # coil axis
    e = lambda ps: np.cos(ps) * D + np.sin(ps) * Z  # noqa: E731
    ps_e = np.radians(-70)
    b = np.log(2.3) / (2 * np.pi)
    rho_e = 7.2
    rho = lambda ps: rho_e * np.exp(b * (ps - ps_e))  # noqa: E731
    tang = lambda ps: unit(b * e(ps) + (-np.sin(ps) * D + np.cos(ps) * Z))  # noqa: E731
    C = np.array([0.0, 0.0, 0.0]) - D * 2.2
    C[2] = 3.2 + rho(np.radians(-90)) * 1.46
    N = 110
    for j, ps in enumerate(np.linspace(ps_e - 3 * 2 * np.pi, ps_e, N)):  # the coil, flame-banded
        r = rho(ps)
        tau = 0.46 * r
        col = SH_DK if (j // 2) % 3 == 0 else SH
        sc.ellipsoid(C + r * e(ps), (0.8 * tau, tau, tau), col, axes=(A, e(ps)), k=0.5 * tau, sharp=0.6)
    for ps in np.arange(ps_e - 0.15, ps_e - 2.4 * np.pi, -0.17):  # ribs
        r = rho(ps)
        tau = 0.46 * r
        if tau < 0.7:
            break
        sc.torus(C + r * e(ps), tang(ps), 0.8 * tau * 1.0, max(0.13, 0.075 * tau), Rv=tau * 1.0, u=A, colour=SH,
                 k=0.12, sharp=0.7)
    with sc.detail(0.1):  # frilly sutures painted on the outer whorl
        for ps in np.arange(ps_e - 0.5, ps_e - 2 * np.pi, -0.55):
            r = rho(ps)
            tau = 0.46 * r
            T = tang(ps)
            for ph in np.linspace(-2.6, 2.6, 46):
                dl = 0.35 * np.sin(5 * ph) + 0.15 * np.sin(13 * ph)
                dirn = unit(np.cos(ph) * e(ps) + np.sin(ph) * A * 0.8)
                q = sc.surface(C + r * e(ps) + T * dl + dirn * (tau + 2.5), -dirn)
                if q is not None:
                    sc.point(q + dirn * 0.02, SUT, 1.0)
    # aperture, nacre lining and the animal
    Ap = C + rho_e * e(ps_e)
    T = tang(ps_e)
    tau = 0.46 * rho_e
    E = e(ps_e)  # outer side (down toward the sand)
    U = -E  # toward the coil (up)
    sc.ellipsoid(Ap + T * 0.9, (0.66 * tau, 0.82 * tau, 1.3), None, axes=(A, E), op="s", k=0.3)
    sc.ellipsoid(Ap - T * 0.3, (0.66 * tau, 0.8 * tau, 0.8), NAC, axes=(A, E), k=0.2, sharp=0.9)
    B = Ap + T * 0.6
    sc.ellipsoid(B, (0.62 * tau, 0.7 * tau, 1.8), FL, axes=(A, E), k=0.4)
    sc.ellipsoid(B + U * tau * 0.55 + T * 0.6, (0.7 * tau, 1.1, 1.7), HOOD, axes=(A, E), k=0.3, noise=(0.05, 7, 0))
    eyes = []
    for s, r_ in ((1, 1.3), (-1, 1.0)):  # big eye on each side; the near one is huge
        c = B + s * A * tau * 0.62 + U * 0.4 + T * 0.3
        look = unit(s * A * 0.8 + D * 0.7 + Z * 0.1)
        eyes.append(eyeball(sc, c, r_, look, IRIS, slit=True))
        sc.capsule(c + U * r_ * 0.85 - T * 0.6, c + U * r_ * 0.75 + T * 0.9, 0.38, 0.3, HOOD, k=0.2)  # brow
    Cr = B + T * 1.6
    for o in (1, -1):  # the beak, gaping
        bb = Cr + T * 0.3 + U * o * 0.25
        sc.chain([bb, bb + T * 0.9 + U * o * 0.5, bb + T * 1.4 - U * o * 0.15], [0.5, 0.35, 0.1], BEAK, k=0.08,
                 sharp=1.0)
    # ten tentacles: eight dragging over the sand, two raised and curling
    for j in range(10):
        a = j * 2 * np.pi / 10 + 0.3
        rd = np.cos(a) * A + np.sin(a) * U
        root = Cr + rd * tau * 0.45
        if j in (2, 4):
            ctrl = [root, root + T * 2.0 + rd * 1.2, root + T * 3.4 + Z * 4.0 + rd * 1.5, root + T * 2.8 + Z * 6.5 + rd * 2.8,
                    root + T * 1.4 + Z * 5.2 + rd * 3.2]
            r1 = 0.2
        else:
            spread = np.cos(a)
            far = Cr + D * (5.5 + 2.5 * np.sin(j * 1.7) ** 2) + A * spread * 4.5
            far[2] = 3.3
            near = Cr + D * 2.5 + A * spread * 2.0
            near[2] = 3.4
            tip = far + D * 1.2 + A * (1.0 if j % 2 else -1.0) * 1.2 + Z * 0.9
            ctrl = [root, root + T * 1.8 + rd * 0.6, near, far, tip]
            r1 = 0.22
        tentacle(sc, ctrl, 0.78, r1, FL, FL_LT, n=16, water=0.0)
    return _beast_fig({"head": eyes[0]})


CAMBRIAN = {"cb_anomalocaris": cb_anomalocaris, "cb_hallucigenia": cb_hallucigenia, "cb_opabinia": cb_opabinia,
            "cb_wiwaxia": cb_wiwaxia, "cb_trilobite": cb_trilobite, "cb_ammonite": cb_ammonite}
