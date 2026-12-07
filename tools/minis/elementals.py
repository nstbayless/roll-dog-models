"""Elementals: frost, water, air (a cloudy guy), carbon, lithium, porkbrains, sakura and uranium.

They share one hulking skeleton (SKEL: a body rising out of its element, one arm swiping low, the other raised) and
each draws it in its own stuff. Asymmetric on purpose. Helpers: bones (the skeleton's segments), shard, puffs,
gyri (raised squiggles walked over a surface).
"""
import numpy as np

from body import base
from scene import unit, perp_frame
from characters2 import _beast_fig, std_material
from oddities import catmull
from specialists import wisp

SKEL = dict(root=(0, 0.6, 3.2), waist=(0, 0.4, 11.0), chest=(0, -0.4, 16.8), neck=(0, -1.0, 20.4),
            head=(0, -1.7, 22.8), shR=(-3.8, -0.2, 19.0), elR=(-6.1, -1.8, 15.4), hdR=(-5.4, -4.8, 13.0),
            shL=(3.8, 0.0, 19.4), elL=(6.3, -0.8, 22.4), hdL=(5.0, -3.0, 25.8))
SKEL = {k: np.array(v, float) for k, v in SKEL.items()}


def bones(J=SKEL):
    """(a, b, ra, rb) for the trunk and arms."""
    return [(J["root"], J["waist"], 3.0, 2.0), (J["waist"], J["chest"], 2.0, 3.0), (J["chest"], J["neck"], 2.8, 1.4),
            (J["shR"], J["elR"], 1.5, 1.2), (J["elR"], J["hdR"], 1.2, 1.0), (J["shL"], J["elL"], 1.5, 1.2),
            (J["elL"], J["hdL"], 1.2, 1.0), (J["chest"] + (0, 0, 1.4), J["shR"], 2.2, 1.6),
            (J["chest"] + (0, 0, 1.4), J["shL"], 2.2, 1.6)]


def shard(sc, p, d, length, r, colour, k=0.15, mat=None):
    """A pointed crystal: a tapered capsule from p along d."""
    p = np.asarray(p, float)
    sc.capsule(p, p + unit(d) * length, r, 0.03, colour, k=k, sharp=0.95, mat=mat)


def puffs(sc, a, b, r, n, rng, colours, k=0.6):
    """Cloud puffs strung along a segment."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for i in range(n):
        t = (i + rng.uniform(0, 1)) / n
        p = a + (b - a) * t + rng.normal(size=3) * r * 0.35
        rr = r * rng.uniform(0.6, 1.0)
        sc.sphere(p, rr, colours[0], k=k, sharp=0.6, noise=(0.12, 1.6, 0))
        sc.sphere(p - (0, 0, rr * 0.45), rr * 0.75, colours[1], k=k * 0.8, sharp=0.6)  # shaded underside


def gyri(sc, centre, reach, n, rng, colour, steps=14, r=0.22, zmin=3.4):
    """Raised squiggly ridges walked over whatever surface surrounds centre (brain folds)."""
    centre = np.asarray(centre, float)
    for _ in range(n):
        d = unit(rng.normal(size=3))
        u, v = perp_frame(d)
        ang = rng.uniform(0, 2 * np.pi)
        x = y = 0.0
        pts = []
        for _s in range(steps):
            q = sc.surface(centre + d * reach + u * x + v * y, -d, reach=reach + 1)
            if q is None or q[2] < zmin:
                break
            pts.append(q)
            ang += rng.uniform(-1.3, 1.3)
            x, y = x + 0.45 * np.cos(ang), y + 0.45 * np.sin(ang)
        if len(pts) > 2:
            sc.chain(pts, [r] * len(pts), colour, k=0.12, sharp=0.9)


def eyes(sc, J, colour, r=0.32, spread=0.62, fwd=-1.65, z=0.1, mat="glow"):
    for s in (-1, 1):
        p = J["head"] + (s * spread, fwd, z)
        sc.sphere(p + (0, 0.25, 0), r * 1.3, None, op="s", k=0.1)
        sc.sphere(p + (0, 0.1, 0), r, colour, k=0.03, mat=mat)


# ---------------------------------------------------------------- the elementals
def frost_elemental(sc):
    """Built of ice: a blue-white core bristling with jagged shards, icicle claws, a crown of broken spikes."""
    ICE, ICE_LT, ICE_DK, SNOW, GLOW = "#9fd2ee", "#dcf3ff", "#5f9ac4", "#eef4f8", "#9ff8ff"
    std_material(sc)
    sc.material("gloss", ICE, ICE_LT, ICE_DK)
    sc.material("glow", GLOW)
    base(sc, ground="#cfdbe4", rock="#8aa4b8", grass="#b8c8d4", rocks=[(-7, 5, 1.6, 1.2, 0.7)])
    rng = np.random.default_rng(1)
    with sc.part("base"):
        for _ in range(6):  # ice spikes jutting from the frozen ground
            a = rng.uniform(0, 2 * np.pi); r_ = rng.uniform(5.5, 8.5)
            p = np.array([r_ * np.cos(a), r_ * np.sin(a), 2.9])
            shard(sc, p, (np.cos(a) * 0.4, np.sin(a) * 0.4, 1), rng.uniform(1.5, 3.0), rng.uniform(0.35, 0.6), ICE_LT)
    J = SKEL
    for a, b, ra, rb in bones():
        sc.capsule(a, b, ra, rb, ICE, k=0.8, sharp=0.6, noise=(0.08, 2.5, 0))
        for _ in range(int(5 + 3 * (ra + rb))):  # shards bursting out along the limb
            t = rng.uniform(0.1, 0.9)
            p = a + (b - a) * t
            out = unit(np.cross(b - a, rng.normal(size=3)))
            out = unit(out + np.array([0, 0.4, 0.6]))
            rr = (ra + (rb - ra) * t)
            shard(sc, p + out * rr * 0.4, out, rng.uniform(1.4, 3.4) * (0.7 + 0.3 * rr), rng.uniform(0.4, 0.75),
                  (ICE_LT, ICE_DK, ICE)[rng.integers(3)])
    sc.ellipsoid(J["head"], (1.7, 1.6, 1.9), ICE, k=0.8, sharp=0.6, noise=(0.06, 3, 0))
    for (x, y, z, l) in ((-0.9, 0.4, 1.2, 2.6), (0.3, 0.5, 1.5, 3.4), (1.2, 0.8, 1.0, 2.0), (0.0, 1.4, 0.6, 1.8),
                         (-1.4, 0.9, 0.4, 1.6)):  # crown of broken spikes, swept back
        shard(sc, J["head"] + (x, y, z), (x * 0.5, 0.7, 1), l, 0.42, ICE_LT)
    eyes(sc, J, GLOW, r=0.3)
    sc.box(J["head"] + (0, -1.55, -0.8), (0.6, 0.3, 0.07), 0.04, None, op="s", k=0.05)
    for hd, d in ((J["hdR"], (0, -0.4, -1)), (J["hdL"], (-0.3, -0.5, 1))):  # icicle claws
        sc.sphere(hd, 1.2, ICE, k=0.6, sharp=0.6)
        u, v = perp_frame(unit(d))
        for i in range(4):
            a = i * np.pi / 2 + 0.3
            shard(sc, hd + (u * np.cos(a) + v * np.sin(a)) * 0.7, unit(d) + (u * np.cos(a) + v * np.sin(a)) * 0.35,
                  2.4 + 0.4 * (i % 2), 0.32, ICE_LT)
    for _ in range(5):  # frost rime round the root
        a = rng.uniform(0, 2 * np.pi)
        sc.ellipsoid(J["root"] + (2.8 * np.cos(a), 2.8 * np.sin(a), -0.1), (1.5, 1.2, 0.6), SNOW, k=0.6, sharp=0.6)
    return _beast_fig({"head": J["head"]})


def water_elemental(sc):
    """A spiralling column out of a pool, a wave curling over its head from the raised arm, a whip of water
    lashing down from the other hand."""
    DEEP, MID, LT, FOAM, GLOW = "#1f5f96", "#3a8cc4", "#7ccbec", "#eaf7fb", "#bff6ff"
    std_material(sc)
    sc.material("gloss", DEEP, MID, LT, FOAM)
    sc.material("glow", GLOW)
    base(sc, ground="#4a5a5e", rock="#6a7478", rocks=[(7, -5, 1.4, 1.0, 0.5)])
    with sc.part("base"):
        sc.ellipsoid((0, 0.5, 2.95), (8.6, 8.2, 0.5), DEEP, k=0.3, sharp=0.9, noise=(0.05, 1.5, 0))  # pool
        sc.torus((0, 0.6, 3.25), (0, 0, 1), 3.4, 0.35, colour=FOAM, k=0.3, noise=(0.12, 2, 0))       # ripple
        sc.torus((0, 0.6, 3.1), (0, 0, 1), 5.6, 0.22, colour=LT, k=0.3, noise=(0.1, 2, 0))
    # a water maiden: the shared skeleton narrowed at the shoulders, slender arms and neck, a cinched waist over
    # hips that flare into the column, a bust, a small oval face and long hair streaming down her back
    J = dict(SKEL)
    J["shR"], J["shL"] = SKEL["shR"] + (0.7, 0, 0), SKEL["shL"] + (-0.7, 0, 0)
    hip = J["waist"] + (0, 0.1, -2.6)
    for ph in (0.0, np.pi):  # twin spirals winding up the column
        pts = [J["root"] + (np.cos(ph + t * 5) * (3.0 - 1.0 * t), np.sin(ph + t * 5) * (3.0 - 1.0 * t), 6.0 * t)
               for t in np.linspace(0, 1, 12)]
        sc.chain(pts, list(np.linspace(1.2, 0.7, 12)), LT, k=0.6, sharp=0.7)
    ch1 = J["chest"] + (0, 0, 1.4)
    segs = [(J["root"], hip, 3.1, 2.5), (hip, J["waist"] + (0, 0, 0.6), 2.5, 1.4), (J["waist"] + (0, 0, 0.6),
            J["chest"], 1.4, 2.0), (J["chest"], J["neck"], 1.9, 0.75), (ch1, J["shR"], 1.6, 0.95),
            (ch1, J["shL"], 1.6, 0.95), (J["shR"], J["elR"], 0.95, 0.75), (J["elR"], J["hdR"], 0.75, 0.55),
            (J["shL"], J["elL"], 0.95, 0.75), (J["elL"], J["hdL"], 0.75, 0.55)]
    for a, b, ra, rb in segs:
        sc.capsule(a, b, ra, rb, MID, k=0.8, sharp=0.5, noise=(0.12, 1.1, 0))
    sc.ellipsoid(hip, (2.7, 2.1, 2.2), MID, k=0.9, sharp=0.5, noise=(0.1, 1.2, 0))  # flaring hips
    sc.ellipsoid(J["chest"] + (0, -0.4, 0.2), (1.9, 1.4, 1.9), LT, k=0.8, sharp=0.5)  # paler, sunlit front
    for x in (-1, 1):  # bust
        sc.ellipsoid(J["chest"] + (x * 0.95, -1.45, -0.35), (1.0, 0.85, 0.9), LT, k=0.55, sharp=0.6)
    for hd in ("hdR", "hdL"):  # slim hands
        e_ = "elR" if hd == "hdR" else "elL"
        d = unit(J[hd] - J[e_])
        sc.ellipsoid(J[hd] + d * 0.6, (0.55, 0.3, 0.85), MID, axes=(perp_frame(d)[0], perp_frame(d)[1]), k=0.4)
    H = J["head"] + (0, 0.1, 0)
    sc.ellipsoid(H, (1.25, 1.35, 1.6), MID, k=0.9, sharp=0.5, noise=(0.08, 1.2, 0))
    sc.ellipsoid(H + (0, -0.55, -0.95), (0.85, 0.85, 0.75), MID, k=0.7, sharp=0.5)  # narrow jaw and chin
    sc.capsule(H + (0, -1.45, 0.25), H + (0, -1.6, -0.35), 0.13, 0.17, LT, k=0.2)  # little nose
    sc.ellipsoid(H + (0, -1.38, -0.8), (0.32, 0.14, 0.1), LT, k=0.15)  # lips
    eyes(sc, {"head": H}, GLOW, r=0.2, spread=0.5, fwd=-1.3, z=0.15)
    for i, x in enumerate(np.linspace(-1.0, 1.0, 7)):  # long hair flowing down her back in waves
        p0 = H + (x * 0.9, 0.2, 1.1 - 0.2 * abs(x))
        hair = catmull([p0, H + (x * 1.3, 1.5, 0.2), H + (x * 1.7 + 0.3 * np.sin(i), 2.3, -2.6),
                        H + (x * 1.5 - 0.4 * np.sin(i * 1.7), 2.2, -5.4), J["chest"] + (x * 1.1, 2.0, -2.2 - 0.4 * (i % 3))], 10)
        sc.chain(hair, list(np.linspace(0.55, 0.25, 10)), LT if i % 2 else MID, k=0.45, sharp=0.6)
    # the wave: from the raised hand, up and over the head, its crest curling forward in foam
    w = [J["hdL"], J["hdL"] + (-1.0, 0.8, 2.4), J["head"] + (1.0, 1.2, 5.0), J["head"] + (-1.6, 0.0, 5.4),
         J["head"] + (-2.8, -1.6, 4.2), J["head"] + (-3.0, -2.6, 2.8)]
    sc.chain(w, [1.1, 1.2, 1.2, 1.0, 0.8, 0.5], MID, k=0.4, sharp=0.6, noise=(0.12, 1.5, 0))
    for i, p in enumerate(w[2:]):
        sc.sphere(p + (0, -0.3, 0.6), 0.75 - 0.1 * i, FOAM, k=0.4, sharp=0.7, noise=(0.15, 2.5, 0))
    # the whip: lashing from the low hand down into the pool
    wp = [J["hdR"], J["hdR"] + (-1.4, -1.6, -2.6), J["hdR"] + (-0.6, -3.4, -6.4), np.array([-4.4, -7.6, 3.2])]
    sc.chain(wp, [0.9, 0.7, 0.55, 0.7], MID, k=0.4, sharp=0.6, noise=(0.1, 2, 0))
    sc.torus(wp[-1] + (0, 0, 0.1), (0, 0, 1), 1.0, 0.3, colour=FOAM, k=0.3, noise=(0.15, 2.5, 0))  # splash ring
    for k_ in range(5):  # splash spray, each drop on a thin stalk of water
        a = k_ * 1.25
        tip = wp[-1] + (1.6 * np.cos(a), 1.6 * np.sin(a), 1.4 + 0.5 * (k_ % 2))
        sc.capsule(wp[-1] + (0.8 * np.cos(a), 0.8 * np.sin(a), 0.2), tip, 0.2, 0.12, LT, k=0.2)
        sc.sphere(tip, 0.3, FOAM, k=0.15)
    return _beast_fig({"head": J["head"]})


def air_elemental(sc):
    """A cloudy guy: billowing puffs riding a twister, storm-dark underneath, a blowing mouth and a fist of
    lightning raised."""
    WHITE, SHADE, STORM, BOLT, EYE = "#f2f4f6", "#b8c0c8", "#6a7480", "#fff6b0", "#a8e0ff"
    std_material(sc)
    sc.material("glow", BOLT, EYE)
    base(sc, ground="#8a8070", rock="#9a9488", grass="#8a9a5a", rocks=[(-6, -6, 1.3, 1.0, 0.5)])
    rng = np.random.default_rng(4)
    J = SKEL
    for i, z in enumerate(np.linspace(3.3, 11.0, 9)):  # the twister: rings widening, wandering, as it rises
        t = (z - 3.3) / 7.7
        c = np.array([0.8 * np.sin(t * 4), 0.6 + 0.5 * np.cos(t * 3), z])
        sc.torus(c, unit((0.15 * np.sin(i), 0.1, 1)), 0.5 + 2.2 * t, 0.45 + 0.35 * t, colour=SHADE if i % 2 else STORM,
                 k=0.5, noise=(0.1, 2, 0))
        sc.sphere(c, 0.5 + 1.2 * t, SHADE, k=0.5)
    for a, b, ra, rb in bones():
        puffs(sc, a, b, (ra + rb) * 0.55, int(3 + np.linalg.norm(b - a) / 1.6), rng, (WHITE, STORM))
    for _ in range(6):  # big billows on the shoulders and back
        p = J["chest"] + rng.normal(size=3) * np.array([2.5, 1.5, 1.5]) + (0, 1.2, 1.6)
        sc.sphere(p, rng.uniform(1.6, 2.4), WHITE, k=0.7, sharp=0.6, noise=(0.15, 1.4, 0))
    hd = J["head"]
    for o in ((0, 0, 0, 1.9), (-1.2, 0.5, 1.0, 1.3), (1.0, 0.7, 1.3, 1.4), (0.0, 1.0, 1.9, 1.2)):
        sc.sphere(hd + o[:3], o[3], WHITE, k=0.6, sharp=0.6, noise=(0.12, 1.6, 0))
    eyes(sc, J, EYE, r=0.34, fwd=-1.8)
    sc.ellipsoid(hd + (0, -1.8, -0.9), (0.55, 0.6, 0.45), None, op="s", k=0.1)  # blowing mouth
    sc.sphere(hd + (0, -1.5, -0.9), 0.4, STORM, k=0.05)
    for k_ in range(3):  # gust streamers out of the mouth
        a = (k_ - 1) * 0.35
        p0 = hd + (0, -2.0, -0.9)
        pts = [p0 + (np.sin(a) * 2.5 * t, -3.5 * t, 0.6 * np.sin(t * 6 + k_)) for t in np.linspace(0, 1, 6)]
        sc.chain(pts, list(np.linspace(0.32, 0.08, 6)), WHITE, k=0.2, sharp=0.7)
    # lightning: a forked bolt crackling up from the raised fist
    p = J["hdL"] + (0, 0, 0.8)
    pts = [p]
    for i in range(6):
        p = p + (rng.uniform(-0.8, 0.8), rng.uniform(-0.6, 0.6), 0.9)
        pts.append(p)
    sc.chain(pts, [0.2] * len(pts), BOLT, k=0.03, mat="glow")
    fork = [pts[3], pts[3] + (1.0, -0.4, 0.6), pts[3] + (1.4, -0.2, 1.6)]
    sc.chain(fork, [0.15] * 3, BOLT, k=0.03, mat="glow")
    for _ in range(3):  # sparks inside the storm-dark underside
        q = J["waist"] + rng.normal(size=3) * 0.8 + (0, -1.6, 2.0)
        sc.chain([q, q + (0.5, -0.4, 0.6), q + (0.1, -0.6, 1.2)], [0.12] * 3, BOLT, k=0.02, mat="glow")
    return _beast_fig({"head": J["head"]})


def carbon_elemental(sc):
    """Coal and graphite heaped into a brute, embers glowing in the seams, diamond clusters erupting from the
    shoulders and fist where the pressure is greatest."""
    COAL, GRAPH, ASH, EMBER, DIAM, DIAM2 = "#1c1c1e", "#3c3d42", "#5a5856", "#ff6a1a", "#eaf6ff", "#bfe0f4"
    std_material(sc)
    sc.material("satin", GRAPH)
    sc.material("gloss", DIAM, DIAM2)
    sc.material("glow", EMBER)
    base(sc, ground="#3a3634", rock="#24221f", grass="#4a4a3a", rocks=[(6, 5, 1.6, 1.2, 0.7), (-7, -3, 1.2, 1.0, 0.5)])
    rng = np.random.default_rng(6)
    J = SKEL
    for a, b, ra, rb in bones():
        sc.capsule(a, b, ra * 0.7, rb * 0.7, EMBER, k=0.4, sharp=0.9, mat="glow")  # molten core in the seams
        n = int(2 + np.linalg.norm(b - a) / 1.3)
        for i in range(n):  # coal chunks over it, leaving glowing gaps
            t = (i + 0.5) / n
            r_ = (ra + (rb - ra) * t)
            for _ in range(2):
                p = a + (b - a) * t + rng.normal(size=3) * r_ * 0.35
                ax = unit(rng.normal(size=3))
                sc.box(p, (r_ * 0.75, r_ * 0.6, r_ * 0.55), 0.25, (COAL, GRAPH)[rng.integers(2)],
                       axes=(ax, unit(np.cross(ax, rng.normal(size=3)))), k=0.12, sharp=0.97, noise=(0.08, 4, 0))
    hd = J["head"]
    # head: a rough lump of coal, not a block; a jutting jaw, a V of graphite brow, shale flakes on the crown and a
    # jagged furnace-crack of a mouth
    sc.ellipsoid(hd + (0, 0.15, 0.15), (1.55, 1.5, 1.75), COAL, axes=((1, 0.15, 0), (0, 1, 0.1)), k=0.3,
                 noise=(0.12, 2.2, 0))
    sc.ellipsoid(hd + (0, -0.75, -0.95), (1.3, 1.0, 0.85), COAL, axes=((1, 0, 0), unit((0, 1, -0.3))), k=0.45,
                 noise=(0.1, 3.0, 0))  # heavy underslung jaw
    for s_ in (-1, 1):
        sc.capsule(hd + (s_ * 1.35, -1.05, 0.75), hd + (s_ * 0.1, -1.45, 0.42), 0.4, 0.34, GRAPH, k=0.25,
                   noise=(0.05, 4, 0))  # brow ridge, scowling down to the middle
        sc.ellipsoid(hd + (s_ * 1.2, -1.15, -0.25), (0.55, 0.5, 0.45), COAL, k=0.3)  # cheek knuckles
    for _ in range(6):  # shale flakes splitting off the crown and the back of the head
        a = rng.uniform(-2.4, 2.4)
        c = hd + np.array([1.2 * np.sin(a), 0.9 * np.cos(a) + 0.3, 1.35 + rng.uniform(-0.2, 0.3)])
        nrm = unit(c - hd + rng.normal(size=3) * 0.3)
        t1 = unit(np.cross(nrm, rng.normal(size=3)))
        sc.box(c, (rng.uniform(0.55, 0.8), rng.uniform(0.45, 0.6), 0.1), 0.06, GRAPH, axes=(t1, np.cross(nrm, t1)),
               k=0.12, sharp=0.97)
    eyes(sc, J, EMBER, r=0.3, fwd=-1.45, z=0.1)
    mp = [hd + (x, -1.66 + 0.1 * abs(x), -0.95 + z) for x, z in ((-0.8, 0.1), (-0.45, -0.12), (-0.1, 0.08),
                                                                  (0.25, -0.14), (0.6, 0.06), (0.85, 0.16))]
    sc.chain(mp, [0.2] * len(mp), None, k=0.06, op="s")  # the mouth: a jagged split
    with sc.dense(1.5):
        sc.chain([q + (0, 0.12, 0) for q in mp], [0.15] * len(mp), EMBER, k=0.05, mat="glow", sharp=1.0)

    def diamonds(c, d, n, size):
        for i in range(n):
            dd = unit(np.asarray(d, float) + rng.normal(size=3) * 0.45)
            L = size * rng.uniform(0.7, 1.2)
            p = np.asarray(c, float) + dd * L * 0.3
            sc.octa(p + dd * L * 0.4, L * 0.45, zstretch=1.6, colour=(DIAM, DIAM2)[i % 2], k=0.05)
    diamonds(J["shR"] + (0, 0.6, 1.2), (-0.4, 0.3, 1), 5, 2.4)
    diamonds(J["shL"] + (0, 0.8, 1.0), (0.5, 0.4, 1), 3, 1.8)
    diamonds(J["chest"] + (0, 2.2, 1.6), (0, 1, 0.6), 4, 2.0)
    diamonds(J["hdL"], (0, -0.2, 1), 4, 1.8)  # raised fist crusted with diamonds
    sc.sphere(J["hdR"], 1.3, COAL, k=0.4, noise=(0.1, 4, 0))
    with sc.part("base"):  # spilled coal and a few loose diamonds
        for _ in range(7):
            a = rng.uniform(0, 2 * np.pi); r_ = rng.uniform(4.5, 8.5)
            sc.box((r_ * np.cos(a), r_ * np.sin(a), 3.1), (0.6, 0.5, 0.4), 0.15, COAL, k=0.2,
                   axes=(unit(rng.normal(size=3)), (0, 0, 1)), noise=(0.06, 4, 0))
        sc.octa((5.5, -4.5, 3.4), 0.5, colour=DIAM, k=0.05)
    return _beast_fig({"head": J["head"]})


def lithium_elemental(sc):
    """Raw lithium: a soft, lumpy metal that slumps and sags like cold butter, gone dull grey and crusted black with
    nitride where the air has had it, but bright silver wherever it has been sliced open: flat knife-cut facets all
    over it, its face one clean cut. Crimson lithium flame licks from the cuts and its crown; it stands out of a
    salt flat studded with pink lepidolite."""
    BRIGHT, DULL, DULL_DK, NITRIDE, CRIMSON, CRIM_LT, PINK = "#eef2f6", "#5e5f64", "#4c4d52", "#262428", "#d8183c", \
        "#ff5a7a", "#c88aa8"
    std_material(sc)
    sc.material("gloss", BRIGHT)
    sc.material("satin", DULL, DULL_DK)
    sc.material("glow", CRIMSON, CRIM_LT)
    sc.material("gloss", PINK)
    base(sc, ground="#d8d4cc", rock="#b8b0a8", grass="#c8c0b0", rocks=[(-6, 6, 1.3, 1.0, 0.5)])  # salt flat
    rng = np.random.default_rng(8)
    with sc.part("base"):  # pink lepidolite crystals in the salt
        for _ in range(4):
            a = rng.uniform(0, 2 * np.pi); r_ = rng.uniform(5, 8)
            for j in range(3):
                sc.octa((r_ * np.cos(a) + rng.uniform(-0.6, 0.6), r_ * np.sin(a) + rng.uniform(-0.6, 0.6), 3.3),
                        rng.uniform(0.4, 0.7), zstretch=2.0, colour=PINK, k=0.05)
    J = SKEL
    hd = J["head"]
    # body: soft, rounded, slumping lumps of dull metal, sagging into drips on the undersides
    for a, b, ra, rb in bones():
        sc.capsule(a, b, ra * 0.85, rb * 0.8, DULL, k=0.6, sharp=0.9, noise=(0.12, 1.4, 0))
        L = np.linalg.norm(b - a)
        for t in np.linspace(0.2, 0.8, max(2, int(L / 2.5))):
            c = a + (b - a) * t
            r_ = (ra + (rb - ra) * t) * 0.85
            sc.ellipsoid(c + (0, 0, -r_ * 0.55), (r_ * 0.75, r_ * 0.75, r_ * 0.6), DULL, k=0.5)  # sagging belly
    sc.ellipsoid(J["root"] + (0, 0, 0.4), (3.6, 3.2, 1.3), DULL, k=0.8, noise=(0.1, 1.5, 0))  # slumped puddle-foot
    for (c, r_) in ((J["shR"], 1.8), (J["shL"], 1.7), (J["chest"] + (0, 0.3, 0.6), 2.9), (J["waist"], 2.2)):
        sc.sphere(c, r_, DULL, k=0.7, noise=(0.1, 1.6, 0))
    for p_ in (J["elR"] + (0, 0, -0.7), J["hdR"] + (0.3, 0, -1.2), J["waist"] + (2.0, -0.6, -1.2)):
        q = np.asarray(p_)  # a soft sag of metal off the low points, beading at the bottom
        sc.chain([q, q + (0, 0, -0.7), q + (rng.uniform(-0.15, 0.15), 0, -1.1)], [0.6, 0.38, 0.42], DULL, k=0.4)
    # head: a rounded lump, its front sliced clean off
    fn, fc = unit((0.08, -1, 0.15)), hd + np.array([0, -0.9, 0.1])
    sc.capsule(J["neck"], hd + (0, 0.4, -0.5), 1.3, 1.1, DULL, k=0.6)
    sc.ellipsoid(hd + (0, 0.2, 0.15), (1.6, 1.5, 1.75), DULL, k=0.4, noise=(0.1, 1.8, 0), clip=(fn, fc), clipk=0.1)
    sc.ellipsoid(J["hdR"], (1.5, 1.4, 1.6), DULL, k=0.5, noise=(0.1, 2, 0))  # heavy lump of a fist
    sc.ellipsoid(J["hdL"], (1.2, 1.15, 1.35), DULL, k=0.5, noise=(0.1, 2, 0))

    def cut(c, n, w, h, proud=0.08):
        """A flat knife-cut facet of bright fresh metal on the surface at c, facing n (a flat plate set just proud of
        the dull skin, so its paint isn't buried under it)."""
        n = unit(n)
        t1 = unit(np.cross(n, (0, 0, 1))) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0])
        t1 = unit(t1 * np.cos(0.3) + np.cross(n, t1) * np.sin(0.3))
        t2 = np.cross(n, t1)
        sc.box(c + n * (proud - 0.3), (w, h, 0.3), 0.1, BRIGHT, axes=(t1, t2), k=0.08, sharp=0.98, mat="gloss")
    # the face: one clean slice, with the eyes burning crimson in it
    cut(fc, fn, 0.88, 1.0, proud=0.03)
    with sc.dense(2.0):
        for s_ in (-1, 1):
            e = fc + np.array([s_ * 0.42, -0.05, 0.25])
            sc.sphere(e + (0, -0.15, 0), 0.34, None, op="s", k=0.05)
            sc.sphere(e + (0, 0.08, 0), 0.28, CRIM_LT, k=0.02, sharp=1.0, mat="glow")
    sc.capsule(fc + (-0.35, -0.05, -0.5), fc + (0.3, -0.05, -0.58), 0.1, None, None, op="s", k=0.03)  # thin mouth
    # more cuts about the body, where it's been hacked at
    for p_, d_ in ((J["chest"] + (-1.0, -1.0, 1.0), (-0.4, -1, 0.3)), (J["chest"] + (1.4, -1.2, -0.4), (0.5, -1, -0.1)),
                   (J["waist"] + (0, -1.0, 0.2), (0.1, -1, 0)), (J["shL"] + (0.6, -0.6, 0.6), (0.6, -0.5, 0.6)),
                   (J["hdR"] + (0, 0, 0), (-0.2, -1, -0.2)), (J["elR"], (-0.7, -0.6, 0.2)),
                   (J["chest"] + (0.5, 1.2, 1.0), (0.2, 1, 0.3)), (J["waist"] + (-1.0, 0.9, -2.0), (-0.4, 1, 0))):
        d_ = unit(d_)
        q = sc.surface(np.asarray(p_) + d_ * 4, -d_, reach=6)
        if q is not None:
            cut(q, d_, rng.uniform(0.5, 0.75), rng.uniform(0.55, 0.85))
    # black nitride crust and dull-dark tarnish where the air has been at it longest
    for _ in range(26):
        d = unit(rng.normal(size=3) * (1, 1, 0.6))
        o = np.asarray((J["root"], J["waist"], J["chest"], J["shR"], J["elR"], J["shL"], hd)[rng.integers(7)])
        q = sc.surface(o + d * 5, -d, reach=6)
        if q is not None and q[2] > 4.0 and np.linalg.norm(q - hd) > 2.2:  # keep the face clean
            col = NITRIDE if rng.random() < 0.55 else DULL_DK
            t1 = unit(np.cross(d, rng.normal(size=3)))
            sc.ellipsoid(q, (rng.uniform(0.5, 0.9), rng.uniform(0.4, 0.7), 0.16), col, axes=(t1, np.cross(d, t1)),
                         k=0.15, sharp=0.95, noise=(0.05, 5, 0))
    # crimson flames licking up from the crown, the raised fist and the fresh cuts
    for p, n in ((hd + (0, 0.3, 1.5), 5), (J["hdL"] + (0, 0, 0.8), 5), (J["shR"] + (-0.4, 0, 1.4), 3),
                 (J["shL"] + (0.4, 0.2, 1.4), 2), (J["chest"] + (-1.2, -1.6, 1.6), 2), (J["elR"] + (0, 0, 0.9), 2)):
        for i in range(n):
            o = np.clip(rng.normal(size=3), -1.5, 1.5) * np.array([0.35, 0.35, 0.15])
            q = np.asarray(p) + o
            tip = q + (rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.6), rng.uniform(1.6, 3.0))
            mid = (q + tip) / 2 + (rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0)
            sc.chain([q, mid, tip], [rng.uniform(0.4, 0.6), 0.28, 0.03], CRIMSON if i % 2 else CRIM_LT, k=0.3,
                     sharp=0.5, mat="glow")
    return _beast_fig({"head": J["head"]})


def porkbrains_elemental(sc):
    """A great wobbling brain on a body of brains, sausage-link arms ending in fists of folded brain, bacon draped over
    the shoulders like a stole, standing in a puddle of gravy."""
    BRAIN, BRAIN_DK, VEIN, SAUS, SAUS_DK, HAM, BONE, BACON, FAT, GRAVY = "#e6a8ae", "#c47884", "#9a3a4a", \
        "#a8543a", "#7a3a28", "#d08070", "#efe6d2", "#b03a30", "#f2dcc8", "#6a4220"
    std_material(sc)
    sc.material("gloss", BRAIN, BRAIN_DK, GRAVY, SAUS)
    base(sc, ground="#6a5a48", rock="#7a6a58", rocks=[(7, -4, 1.2, 1.0, 0.5)])
    rng = np.random.default_rng(13)
    with sc.part("base"):
        sc.ellipsoid((0.4, 0.2, 2.95), (6.8, 6.0, 0.45), GRAVY, k=0.4, sharp=0.9, noise=(0.06, 1.6, 0))  # gravy
    J = {k: v.copy() for k, v in SKEL.items()}
    J["head"] = J["head"] + (0, 0.2, 1.2)
    for s in (-1, 1):  # stumpy sausage legs
        hip = J["root"] + (s * 1.6, 0, 6.0)
        ft = np.array([s * 2.6, -0.6 + s * 0.8, 3.9])
        pts = [hip, (hip + ft) / 2 + (s * 0.4, -0.3, 0), ft]
        for a, b in zip(pts[:-1], pts[1:]):
            sc.capsule(a, b, 1.25, 1.2, SAUS, k=0.15, sharp=0.9)
            sc.torus(b, unit(b - a), 0.95, 0.12, colour=BONE, k=0.05)  # string ties between links
        sc.ellipsoid(ft + (0, -0.7, -0.4), (1.4, 1.9, 0.9), HAM, k=0.4)
    # the body: a heap of brains
    for c, r in ((J["waist"] + (0, 0, -0.4), (3.0, 2.4, 3.2)), (J["chest"] + (0, 0, -0.6), (3.6, 2.8, 3.4)),
                 (J["chest"] + (0, 0.6, 2.4), (3.2, 2.4, 2.4)), (J["neck"] + (0, 0.4, 1.6), (2.0, 1.8, 2.0))):
        sc.ellipsoid(c, r, BRAIN, k=0.8, sharp=0.6, noise=(0.12, 2.0, 0))
    hd = J["head"]
    sc.ellipsoid(hd + (0, 0.4, 0.6), (2.6, 3.0, 2.2), BRAIN, k=0.6, sharp=0.6, noise=(0.1, 2.0, 0))
    sc.capsule(hd + (0, -2.2, 2.6), hd + (0, 2.8, 2.4), 0.25, None, None, op="s", k=0.2)  # the two hemispheres
    for s in (-1, 1):  # eyes on stalks, one droopier
        st = hd + (s * 0.9, -2.0, -0.2 + (0.4 if s < 0 else -0.5))
        sc.capsule(hd + (s * 0.6, -1.2, 0.2), st, 0.3, 0.28, BRAIN_DK, k=0.2)
        sc.sphere(st, 0.6, BONE, k=0.1)
        sc.sphere(st + (s * 0.05, -0.5, 0.05), 0.24, "#2a1a14", k=0.03)
    gyri(sc, hd + (0, 0.4, 0.8), 3.5, 20, rng, BRAIN_DK, r=0.2)
    gyri(sc, J["chest"], 4.0, 22, rng, BRAIN_DK, r=0.2)
    for _ in range(6):  # veins
        a = J["chest"] + rng.normal(size=3) * 1.5
        d = unit(rng.normal(size=3))
        q = sc.surface(a + d * 4, -d, reach=5)
        if q is not None:
            sc.chain([q, q + rng.normal(size=3) * 0.6, q + rng.normal(size=3) * 1.1], [0.1] * 3, VEIN, k=0.06)
    # sausage-link arms and ham-hock fists with the bone sticking out
    for sh, el, hd_, bone_d in ((J["shR"], J["elR"], J["hdR"], (-0.3, 0.6, 0.6)),
                                (J["shL"], J["elL"], J["hdL"], (0.6, 0.6, 0.3))):
        pts = [sh, (sh + el) / 2 + (0, 0, 0.4), el, (el + hd_) / 2, hd_]
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            sc.capsule(a, b, 1.0, 0.95, SAUS if i % 2 else SAUS_DK, k=0.15, sharp=0.9)
            sc.torus(b, unit(b - a), 0.75, 0.1, colour=BONE, k=0.05)
        # fists of brain: a clenched lump of brain matter with knuckles that are smaller lobes, all folded
        sc.ellipsoid(hd_, (1.55, 1.45, 1.7), BRAIN, k=0.5, sharp=0.6, noise=(0.1, 2.2, 0))
        fw = unit(hd_ - el)
        side = unit(np.cross(fw, (0, 0, 1)))
        for o in (-1.5, -0.5, 0.5, 1.5):  # knuckle lobes across the front of the fist
            sc.ellipsoid(hd_ + fw * 1.25 + side * o * 0.62 + (0, 0, 0.15 - 0.1 * abs(o)), (0.6, 0.55, 0.62),
                         BRAIN, k=0.3, sharp=0.6, noise=(0.08, 3, 0))
        sc.ellipsoid(hd_ + side * 1.35 - fw * 0.1, (0.6, 1.0, 0.55), BRAIN, axes=(side, fw), k=0.35, sharp=0.6)  # thumb lobe
        sc.capsule(hd_ - fw * 1.6 + (0, 0, 1.6), hd_ + fw * 1.8 + (0, 0, 1.6), 0.18, None, None, op="s", k=0.15)  # fissure
        gyri(sc, hd_, 3.0, 9, rng, BRAIN_DK, steps=10, r=0.17)
        for _ in range(2):  # veins running onto the fist
            d = unit(rng.normal(size=3))
            q = sc.surface(hd_ + d * 3.5, -d, reach=4.5)
            if q is not None:
                sc.chain([q, q + rng.normal(size=3) * 0.5, q + rng.normal(size=3) * 0.9], [0.09] * 3, VEIN, k=0.05)
    # bacon stole: two wavy rashers draped over the shoulders, fat stripe along each
    for s in (-1, 1):
        pts = [J["chest"] + (s * 1.4, -2.4, -2.5), J["chest"] + (s * 2.2, -2.6, 0.6),
               J["shR" if s < 0 else "shL"] + (0, 0, 1.6), J["chest"] + (s * 2.6, 2.6, 1.0),
               J["chest"] + (s * 2.2, 3.0, -2.0)]
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
            d = unit(b - a)
            w = unit(np.cross(d, (0, 0, 1)) if abs(d[2]) < 0.9 else np.cross(d, (1, 0, 0)))
            c = (a + b) / 2 + np.array([0, 0, 0.25 * np.sin(i * 2.1)])
            sc.box(c, (0.55, np.linalg.norm(b - a) / 2 + 0.25, 0.12), 0.08, BACON,
                   axes=(w, d), k=0.15, noise=(0.05, 3, 0))
            sc.box(c + w * 0.4, (0.15, np.linalg.norm(b - a) / 2 + 0.2, 0.14), 0.06, FAT, axes=(w, d), k=0.08)
    for _ in range(5):  # gravy dripping off it
        p = J["waist"] + rng.normal(size=3) * np.array([2, 1.5, 1]) + (0, -1.2, 0)
        q = sc.surface(p + (0, -4, 0), (0, 1, 0), reach=5)
        if q is not None:
            sc.chain([q, q + (0, -0.15, -1.0), q + (0, -0.2, -1.8)], [0.32, 0.25, 0.3], GRAVY, k=0.15)
    return _beast_fig({"head": hd})


def sakura_elemental(sc):
    """A cherry-blossom spirit: a body of dark, twisting cherry-bark limbs rooted in mossy ground, its head and
    shoulders great clouds of pale blossom around a small bark face, a soft pink glow caged in its chest. Loose
    petals swirl round it along thin curving trails, one spilling from its raised hand, one from its shoulder,
    both running down to the ground. A mossy stone lantern stands behind it, petals fallen all about."""
    BARK, BARK_DK, BARK_LT, MOSS, MOSS_DK, STONE, STONE_DK = ("#3e2824", "#2a1a18", "#4e342e", "#5e7036", "#44542a",
                                                              "#8a867c", "#6c6860")
    PINKS = ("#f6d6e0", "#efbfce", "#f9e6ec", "#eab0c2", "#f3cad7")
    PINK_DK, PETAL, CORE, GLOW, LAMP = "#d898ae", "#e6b2c2", "#fff2f6", "#ffc4da", "#ffd8a0"
    std_material(sc)
    sc.material("matte", BARK, BARK_DK, BARK_LT, MOSS, MOSS_DK, STONE, STONE_DK)
    sc.material("matte", *PINKS, PINK_DK)
    sc.material("glow", PETAL)
    sc.material("glow", CORE, GLOW, LAMP)
    base(sc, ground="#4c4a36", rock="#6c6860", grass="#55683a", rocks=[], tufts=[(7.5, -4.5, 5, 1.2)])
    rng = np.random.default_rng(23)
    J = SKEL

    # ---- the lantern: a squat, mossy stone lantern behind it, its little fire lit
    L0 = np.array([-6.6, 4.6, 3.0])
    sc.box(L0 + (0, 0, 0.35), (1.0, 1.0, 0.35), 0.15, STONE_DK, k=0.1, noise=(0.04, 4, 0))
    sc.cylinder(L0 + (0, 0, 1.7), (0, 0, 1), 0.45, 1.05, 0.1, STONE, k=0.1, noise=(0.04, 5, 0))
    sc.box(L0 + (0, 0, 2.95), (1.1, 1.1, 0.2), 0.1, STONE, k=0.08, noise=(0.03, 5, 0))
    fb = L0 + (0, 0, 3.8)
    sc.box(fb, (0.75, 0.75, 0.65), 0.1, STONE, k=0.06, noise=(0.03, 5, 0))
    sc.box(fb, (0.42, 1.0, 0.36), 0.05, None, op="s", k=0.04)  # windows through it, both ways
    sc.box(fb, (1.0, 0.42, 0.36), 0.05, None, op="s", k=0.04)
    with sc.dense(1.5):
        sc.sphere(fb, 0.5, LAMP, k=0.05, mat="glow")
    sc.box(L0 + (0, 0, 4.6), (1.4, 1.4, 0.16), 0.12, STONE_DK, k=0.06, noise=(0.03, 5, 0))  # roof
    sc.octa(L0 + (0, 0, 4.72), 1.25, zstretch=0.5, colour=STONE_DK, k=0.08)
    sc.sphere(L0 + (0, 0, 5.45), 0.3, STONE_DK, k=0.08)  # finial
    for (c, r_) in (((-0.6, 0.5, 4.95), (0.75, 0.6, 0.2)), ((0.5, -0.3, 4.95), (0.55, 0.7, 0.18)),
                    ((0.4, 0.6, 0.72), (0.6, 0.5, 0.15)), ((-0.6, -0.5, 0.72), (0.5, 0.55, 0.14))):
        sc.ellipsoid(L0 + c, r_, MOSS, k=0.15, sharp=0.95, noise=(0.04, 6, 0))  # moss on the roof and the foot

    # ---- the body: twisting strands of cherry bark round each bone, with pale lenticel bands across them
    for bi, (a, b, ra, rb) in enumerate(bones()):
        ra, rb = ra * 0.78, rb * 0.78
        d = unit(b - a)
        u, v = perp_frame(d)
        sc.capsule(a, b, ra * 0.62, rb * 0.62, BARK_DK, k=0.4)
        for k_ in range(3):
            pts, rad = [], []
            for t in np.linspace(0, 1, 7):
                ph = 2 * np.pi * k_ / 3 + 2.4 * t + bi
                rr = ra + (rb - ra) * t
                pts.append(a + (b - a) * t + rr * 0.55 * (np.cos(ph) * u + np.sin(ph) * v))
                rad.append(rr * 0.5)
            sc.chain(pts, rad, BARK if k_ % 2 else BARK_DK, k=0.3, noise=(0.04, 8, 1))
        for t in np.linspace(0.2, 0.8, 3):  # faint horizontal lenticel bands, the cherry tree's tell
            sc.torus(a + (b - a) * t + d * rng.uniform(-0.3, 0.3), d, (ra + (rb - ra) * t) * 0.95, 0.04, colour=BARK_LT,
                     k=0.1, sharp=0.95)
    for j_ in ("waist", "chest", "shR", "shL", "elR", "elL"):
        sc.sphere(J[j_], 1.35 if j_ in ("waist", "chest") else 0.95, BARK, k=0.5, noise=(0.04, 6, 1))
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False) + 0.3:  # roots spreading over the ground
        d = np.array([np.cos(a), np.sin(a), 0])
        r0 = J["root"] + d * 1.6 + (0, 0, 1.2)
        sc.chain([r0, r0 + d * 2.0 + (0, 0, -0.9), r0 + d * 4.0 + (0, 0, -1.25) + np.cross(d, (0, 0, 1)) * 0.6],
                 [0.8, 0.5, 0.25], BARK, k=0.35, noise=(0.03, 8, 1))
    # chest: a soft glow caged behind bark ribs
    C = J["chest"]
    sc.sphere(C + (0, -1.55, 0.2), 1.15, GLOW, k=0.3, mat="glow", sharp=0.5)
    sc.sphere(C + (0, -1.95, 0.2), 0.6, CORE, k=0.3, mat="glow", sharp=0.5)
    for dz in (-0.9, 0.15, 1.2):
        sc.chain([C + (-1.6, -1.4, dz), C + (-0.6, -2.75, dz + 0.15), C + (0.6, -2.75, dz + 0.15), C + (1.6, -1.4, dz)],
                 [0.3, 0.24, 0.24, 0.3], BARK, k=0.2, noise=(0.03, 8, 1))
    # twig fingers, some tipped with blossom
    for hd_, el in ((J["hdR"], J["elR"]), (J["hdL"], J["elL"])):
        sc.sphere(hd_, 0.9, BARK, k=0.4)
        fw = unit(hd_ - el)
        for i in range(5):
            dd = unit(fw + rng.normal(size=3) * 0.5)
            L_ = rng.uniform(1.8, 2.6)
            m = hd_ + dd * L_ * 0.5 + rng.normal(size=3) * 0.2
            tip = hd_ + dd * L_
            sc.chain([hd_, m, tip], [0.35, 0.2, 0.08], BARK_DK, k=0.15)
            if i % 2 == 0:
                sc.sphere(tip, 0.55, PINKS[i % len(PINKS)], k=0.2, sharp=0.6, noise=(0.05, 4, 0))

    # ---- blossom clouds: head and shoulders
    def cloud(c, spread, n, rmin, rmax, skip=None):
        c = np.asarray(c, float)
        for i in range(n):
            o = np.clip(rng.normal(size=3), -1.5, 1.5) * np.asarray(spread)  # no stray puffs off on their own
            if skip is not None and skip(o):
                continue
            r_ = rng.uniform(rmin, rmax)
            col = PINKS[rng.integers(len(PINKS))]
            sc.sphere(c + o, r_, col, k=0.45, sharp=0.55, noise=(0.06, 3.5, 0))
            for _ in range(3):  # sprays bulging out of each cluster, the same soft shade or near it
                dd = unit(rng.normal(size=3) + (0, 0, 0.4))
                sc.sphere(c + o + dd * r_ * 0.85, r_ * rng.uniform(0.35, 0.45),
                          PINKS[(PINKS.index(col) + rng.integers(2)) % len(PINKS)], k=0.25, sharp=0.55)
            if o[2] < -0.2:
                sc.sphere(c + o + (0, 0, -r_ * 0.4), r_ * 0.7, PINK_DK, k=0.35, sharp=0.5)  # shaded underside
    hd = J["head"]
    sc.capsule(J["neck"], hd + (0, 0.1, -0.6), 1.1, 0.95, BARK, k=0.4, noise=(0.04, 8, 1))
    with sc.dense(1.6):
        F = hd + np.array([0, -1.75, -0.45])  # a small bark face peering out of the blossom
        sc.ellipsoid(F + (0, 0.5, 0), (1.0, 1.0, 1.2), BARK, k=0.3, noise=(0.03, 7, 1))
        sc.capsule(F + (-0.6, -0.45, 0.45), F + (0.6, -0.45, 0.45), 0.16, None, BARK_DK, k=0.15)  # brow
        sc.ellipsoid(F + (0, -0.62, -0.15), (0.22, 0.32, 0.42), BARK_LT, axes=((1, 0, 0), unit((0, 1, -0.3))), k=0.15,
                     noise=(0.02, 8, 1))  # a knot of a nose
        for s_ in (-1, 1):
            e = F + np.array([s_ * 0.4, -0.5, 0.2])
            sc.sphere(e + (0, -0.1, 0), 0.3, None, op="s", k=0.04)
            sc.sphere(e + (0, 0.06, 0), 0.24, CORE, k=0.02, sharp=1.0, mat="glow")
        sc.chain([F + (-0.36, -0.46, -0.58), F + (0, -0.52, -0.66), F + (0.36, -0.46, -0.6)], [0.11, 0.14, 0.11], None,
                 k=0.03, op="s")  # a thin carved mouth
    cloud(hd + (0, 0.3, 0.4), (1.5, 1.2, 1.1), 24, 0.85, 1.35,  # the face peers out of a hood of blossom
          skip=lambda o: o[1] < 0.2 and abs(o[0]) < 1.4 and -2.0 < o[2] < 0.6)
    cloud(J["shR"] + (-0.2, 0.3, 0.9), (1.1, 1.0, 0.7), 11, 0.75, 1.15)
    cloud(J["shL"] + (0.3, 0.4, 0.8), (1.0, 1.0, 0.7), 9, 0.7, 1.05)
    cloud(J["elL"] + (0.2, 0.3, 0.6), (0.6, 0.6, 0.5), 4, 0.55, 0.8)

    def flowers(c, reach, n, avoid=None):
        """Small five-petalled flowers probed onto a blossom cloud's surface, so it reads as massed flowers."""
        c = np.asarray(c, float)
        for _ in range(n):
            d = unit(rng.normal(size=3) + (0, 0, 0.35))
            q = sc.surface(c + d * (reach + 2.5), -d, reach=reach + 3.5)
            if q is None or np.linalg.norm(q - c) > reach + 0.6 or (avoid is not None and avoid(q)):
                continue
            t1 = unit(np.cross(d, rng.normal(size=3)))
            t2 = np.cross(d, t1)
            col = PINKS[rng.integers(len(PINKS))]
            a0 = rng.uniform(0, 2 * np.pi)
            for k_ in range(5):
                a = a0 + 2 * np.pi * k_ / 5
                dr = np.cos(a) * t1 + np.sin(a) * t2
                ax = unit(dr + d * 0.3)  # cupped a little
                sc.ellipsoid(q + dr * 0.23 + d * 0.04, (0.26, 0.17, 0.07), col, axes=(ax, np.cross(d, dr)), k=0.03,
                             sharp=0.95)
            sc.sphere(q + d * 0.07, 0.08, PINK_DK, k=0.02, sharp=1.0)  # the flower's heart
    with sc.dense(1.3):
        flowers(hd + (0, 0.3, 0.4), 3.2, 280, avoid=lambda q: np.linalg.norm(q - (F + (0, -0.3, 0))) < 1.3)
        flowers(J["shR"] + (-0.2, 0.3, 0.9), 2.6, 130)
        flowers(J["shL"] + (0.3, 0.4, 0.8), 2.5, 110)
        flowers(J["elL"] + (0.2, 0.3, 0.6), 1.6, 30)

    # ---- swirling petals on thin trails, every trail anchored at both ends
    def stream(ctrl, n, seed):
        r_ = np.random.default_rng(seed)
        pts = catmull(ctrl, n)
        sc.chain(pts, [0.085] * len(pts), PETAL, k=0.05, sharp=0.5, mat="glow")  # a faint thread of light
        for i, p in enumerate(pts[1:-1]):
            off = unit(r_.normal(size=3))  # each petal tumbles a little off the line, at its own angle,
            ln = r_.uniform(0.6, 0.78)     # its near tip still just touching the thread
            tilt = unit(-off + unit(r_.normal(size=3)) * r_.uniform(0.2, 0.6))
            cen = p + off * (ln * np.dot(-tilt, off) * 0.85)
            nrm = unit(np.cross(tilt, r_.normal(size=3)))
            sc.ellipsoid(cen, (ln, ln * 0.62, 0.1), PINKS[r_.integers(len(PINKS))],
                         axes=(tilt, np.cross(nrm, tilt)), k=0.05, sharp=0.9)
    hL = J["hdL"]
    stream([hL + (0.4, -0.3, 1.0), hL + (2.0, 0.5, 0.4), (6.8, 1.5, 23.0), (3.0, 6.6, 20.5), (-4.0, 5.6, 18.0),
            (-6.8, 0.5, 17.6), (-3.5, -5.8, 15.5), (2.8, -6.2, 12.5), (6.6, -1.0, 10.0), (5.2, 4.5, 7.5),
            (0.5, 7.0, 5.2), (-2.4, 7.4, 3.15)], 64, 1)
    stream([J["shR"] + (-0.8, 0.4, 1.5), (-6.8, 1.6, 21.6), (-8.0, 4.4, 17.0), (-5.6, 7.2, 12.0), (-3.0, 6.8, 7.5),
            (-3.4, 2.6, 4.6), (-4.8, 0.6, 3.15)], 34, 2)

    # ---- fallen petals all over the ground and the lantern
    with sc.part("base"):
        for _ in range(55):
            a = rng.uniform(0, 2 * np.pi); r_ = np.sqrt(rng.uniform(9, 90))
            x, y = r_ * np.cos(a), r_ * np.sin(a)
            nrm = unit((rng.normal() * 0.15, rng.normal() * 0.15, 1))
            t1 = unit(np.cross(nrm, rng.normal(size=3)))
            gz = 2.6 + 0.62 * np.sqrt(max(0.0, 1 - (r_ / 10.2) ** 2)) + 0.07  # on the ground's dome
            sc.ellipsoid((x, y, gz), (0.42, 0.3, 0.07), PINKS[rng.integers(len(PINKS))],
                         axes=(t1, np.cross(nrm, t1)), k=0.05, sharp=0.9)
    for (x, y, z) in ((-0.5, -0.6, 4.82), (0.7, 0.4, 4.85), (-0.2, 0.9, 4.8), (0.6, -0.9, 0.75), (-0.9, 0.2, 0.75)):
        sc.ellipsoid(L0 + (x, y, z), (0.42, 0.3, 0.07), PINKS[rng.integers(len(PINKS))],
                     axes=(unit((1, rng.normal(), 0)), unit((rng.normal(), 1, 0.1))), k=0.05, sharp=0.9)
    return _beast_fig({"head": hd})


def uranium_elemental(sc):
    """A hulk of pitchblende and uraninite: dark grey-green ore heaped into a brute, toxic green light burning in
    every seam between the chunks, glassy green crystals bursting from the shoulders, back and fist, a faint haze of
    glowing motes drifting up off it, and the ground under it scorched with a glowing green seep."""
    ORE, ORE_LT, ORE_DK, CRYS, CRYS_LT, GLOW, GLOW_LT = ("#343a30", "#4e5644", "#22261f", "#7ccf4a", "#b8f080",
                                                         "#7dff3a", "#d8ff9a")
    std_material(sc)
    sc.material("satin", ORE_LT)
    sc.material("gloss", CRYS, CRYS_LT)
    sc.material("glow", GLOW, GLOW_LT)
    base(sc, ground="#3e4234", rock="#2a2e26", grass="#5a6a34", rocks=[(6.5, 4.5, 1.5, 1.1, 0.6), (-7, -3.5, 1.2, 1.0, 0.5)])
    rng = np.random.default_rng(92)
    J = SKEL
    for a, b, ra, rb in bones():
        sc.capsule(a, b, ra * 0.72, rb * 0.72, GLOW, k=0.4, sharp=0.9, mat="glow")  # the hot core in the seams
        n = int(2 + np.linalg.norm(b - a) / 1.3)
        for i in range(n):  # ore chunks over it, leaving the seams glowing between
            t = (i + 0.5) / n
            r_ = ra + (rb - ra) * t
            for _ in range(2):
                p = a + (b - a) * t + rng.normal(size=3) * r_ * 0.35
                ax = unit(rng.normal(size=3))
                sc.box(p, (r_ * 0.78, r_ * 0.62, r_ * 0.56), 0.3, (ORE, ORE_LT, ORE_DK)[rng.integers(3)],
                       axes=(ax, unit(np.cross(ax, rng.normal(size=3)))), k=0.14, sharp=0.97, noise=(0.08, 4, 0))
    sc.ellipsoid(J["root"] + (0, 0, 0.3), (3.4, 3.0, 1.2), ORE_DK, k=0.6, noise=(0.1, 2, 0))  # rooted in a heap
    hd = J["head"]
    sc.capsule(J["neck"], hd + (0, 0.3, -0.4), 1.4, 1.2, ORE, k=0.5)
    sc.ellipsoid(hd + (0, 0.15, 0.1), (1.6, 1.5, 1.6), ORE, axes=((1, 0.1, 0), (-0.1, 1, 0)), k=0.3, noise=(0.08, 3, 0))
    sc.box(hd + (0, -1.1, 0.75), (1.35, 0.45, 0.32), 0.2, ORE_DK, axes=((1, 0, 0), (0, 1, 0.3)), k=0.15)  # heavy brow
    sc.ellipsoid(hd + (0, -0.9, -0.95), (1.2, 0.8, 0.6), ORE_LT, k=0.25, noise=(0.06, 4, 0))  # jutting jaw
    eyes(sc, J, GLOW_LT, r=0.3, spread=0.6, fwd=-1.5, z=0.2)
    sc.capsule(hd + (-0.55, -1.55, -0.55), hd + (0.5, -1.55, -0.6), 0.14, None, GLOW, k=0.04, mat="glow")  # mouth
    for c, r_ in ((J["hdR"], 1.55), (J["hdL"], 1.3)):  # great lumps of fists
        sc.ellipsoid(c, (r_, r_ * 0.95, r_ * 1.05), ORE, k=0.4, noise=(0.1, 3, 0))
        for _ in range(3):
            d = unit(rng.normal(size=3))
            sc.box(c + d * r_ * 0.7, (0.6, 0.5, 0.45), 0.2, ORE_DK, axes=(d, unit(np.cross(d, (0, 0, 1)))), k=0.15)
    # glassy uraninite crystals bursting out where the pressure is greatest
    for c, d0, n, L0 in ((J["shR"] + (-0.6, 0.6, 1.0), (-0.5, 0.4, 1), 5, 3.0), (J["shL"] + (0.6, 0.6, 1.0), (0.5, 0.4, 1), 4, 2.6),
                         (J["chest"] + (0, 2.4, 1.6), (0, 1, 0.8), 5, 2.8), (J["hdL"] + (0, 0, 1.0), (0.1, 0, 1), 3, 1.8),
                         (J["waist"] + (1.8, 1.0, 0.6), (0.8, 0.6, 0.3), 2, 1.6)):
        for i in range(n):
            d = unit(np.asarray(d0) + rng.normal(size=3) * 0.4)
            p = np.asarray(c) + rng.normal(size=3) * 0.35
            shard(sc, p - d * 0.6, d, L0 * rng.uniform(0.9, 1.4), rng.uniform(0.42, 0.62), (CRYS, CRYS_LT)[i % 2],
                  mat="gloss")
    # glowing cracks walked over the ore
    gyri(sc, J["chest"], 4.5, 6, rng, GLOW, steps=8, r=0.12)
    gyri(sc, J["waist"], 4.5, 4, rng, GLOW, steps=8, r=0.12)
    # the haze: tiny glowing motes beading all over the ore, thickest on the shoulders and crown
    for _ in range(46):
        o = np.asarray((J["chest"], J["shR"], J["shL"], hd, J["waist"], J["elL"], J["elR"])[rng.integers(7)])
        d = unit(rng.normal(size=3) * (1, 1, 0.7) + (0, 0, 0.4))
        q = sc.surface(o + d * 5, -d, reach=6)
        if q is not None and q[2] > 4.5:
            sc.sphere(q + d * 0.05, rng.uniform(0.14, 0.24), GLOW_LT, k=0.03, mat="glow")
    for src in (J["shR"] + (-0.5, 0.3, 1.2), J["shL"] + (0.6, 0.3, 1.0)):  # a faint shimmer curling off them
        for i in range(2):
            e = np.asarray(src) + (rng.uniform(-0.8, 0.8), rng.uniform(0, 1.0), rng.uniform(1.0, 1.6))
            wisp(sc, src, e, GLOW, seed=int(rng.integers(1000)), curl=0.25, r0=0.14, r1=0.1)
    with sc.part("base"):  # a glowing green seep round its foot
        for i in range(5):
            a = rng.uniform(0, 2 * np.pi)
            rr = rng.uniform(3.6, 6.2)
            r0 = rng.uniform(0.6, 1.2)
            sc.ellipsoid((rr * np.cos(a), rr * np.sin(a), 3.02), (r0, r0 * rng.uniform(0.6, 1.0), 0.1), GLOW, k=0.1,
                         mat="glow")
    return _beast_fig({"head": hd})

ELEMENTALS = {"frost_elemental": frost_elemental, "water_elemental": water_elemental, "air_elemental": air_elemental,
              "carbon_elemental": carbon_elemental, "lithium_elemental": lithium_elemental,
              "porkbrains": porkbrains_elemental, "sakura_elemental": sakura_elemental,
              "uranium_elemental": uranium_elemental}
