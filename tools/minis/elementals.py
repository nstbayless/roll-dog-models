"""Elementals: frost, water, air (a cloudy guy), carbon, lithium, porkbrains, sakura, uranium and unununium.

They share one skeleton's joints (SKEL: a body rising out of its element, one arm swiping low, the other raised),
which water keeps; the rest each take their own pose of it from rig() (crouching, throwing, recoiling, twirling...),
so no two stand alike, and each draws it in its own stuff. Asymmetric on purpose. Helpers: bones (the skeleton's segments), shard, puffs,
gyri (raised squiggles walked over a surface).
"""
import numpy as np

from body import base, flight_stand
from scene import unit, perp_frame
from characters2 import _beast_fig, std_material
from oddities import catmull
from specialists import wisp

SKEL = dict(root=(0, 0.6, 3.2), waist=(0, 0.4, 11.0), chest=(0, -0.4, 16.8), neck=(0, -1.0, 20.4),
            head=(0, -1.7, 22.8), shR=(-3.8, -0.2, 19.0), elR=(-6.1, -1.8, 15.4), hdR=(-5.4, -4.8, 13.0),
            shL=(3.8, 0.0, 19.4), elL=(6.3, -0.8, 22.4), hdL=(5.0, -3.0, 25.8))
SKEL = {k: np.array(v, float) for k, v in SKEL.items()}


def rig(root, waist, chest, head, elR, hdR, elL, hdL, yaw=0.0, roll=0.0, span=3.8, neck=0.6):
    """Each elemental's own pose, in SKEL's joints: the shoulders hang off the chest as SKEL's do, turned by yaw
    (degrees about z; + swings the left shoulder back) and rolled by roll (degrees about the facing axis; + drops the
    left shoulder); the neck sits `neck` of the way from the chest to the head."""
    J = {k: np.array(v, float) for k, v in dict(root=root, waist=waist, chest=chest, head=head, elR=elR, hdR=hdR,
                                                 elL=elL, hdL=hdL).items()}
    cy, sy, cr, sr = np.cos(np.radians(yaw)), np.sin(np.radians(yaw)), np.cos(np.radians(roll)), np.sin(np.radians(roll))
    for k, o in (("shR", (-span, 0.2, 2.2)), ("shL", (span, 0.4, 2.6))):
        x, y, z = o
        x, y = x * cy - y * sy, x * sy + y * cy
        x, z = x * cr + z * sr, -x * sr + z * cr
        J[k] = J["chest"] + (x, y, z)
    J["neck"] = J["chest"] + (J["head"] - J["chest"]) * neck
    return J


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
    # rearing back mid-throw: the body bowed back over its weight, the left arm cocked behind the head with a
    # javelin of ice, the right thrust out ahead to aim it
    J = rig(root=(0, 0.6, 3.2), waist=(-0.4, 2.0, 10.0), chest=(-1.0, 3.4, 14.8), head=(-1.4, 1.8, 20.4),
            elL=(5.8, 5.6, 18.4), hdL=(4.6, 7.0, 22.6), elR=(-5.8, -1.2, 16.6), hdR=(-7.2, -4.6, 18.4), yaw=35, roll=10)
    for a, b, ra, rb in bones(J):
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
    jd = unit((-0.45, -1, 0.2))  # the ice javelin, levelled over the shoulder at its mark
    j0, j1 = J["hdL"] - jd * 3.0, J["hdL"] + jd * 7.0
    sc.capsule(j0, j1, 0.55, 0.5, ICE_LT, k=0.2, sharp=0.9, noise=(0.04, 4, 0))
    shard(sc, j1 - jd * 0.4, jd, 3.0, 0.85, ICE_LT, k=0.2)  # a long head of clear ice
    for s_ in (-1, 1):  # barbs flaring back off it
        shard(sc, j1 - jd * 0.2, -jd + perp_frame(jd)[0] * s_ * 0.6, 1.3, 0.4, ICE, k=0.1)
    shard(sc, j0 + jd * 0.4, -jd, 1.6, 0.55, ICE_LT, k=0.2)
    for hd, d in ((J["hdL"], (-0.2, 0.6, -1)), (J["hdR"], (0, -1, 0.15))):  # icicle claws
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
    # a water spirit with a man's front and a dancer's curves: a flat, broad-pectoral chest and a firmer jaw, short
    # hair slicked straight back off the brow, but a drawn-in waist over softly flaring hips
    J = dict(SKEL)
    J["shR"], J["shL"] = SKEL["shR"] + (0.2, 0, 0), SKEL["shL"] + (-0.2, 0, 0)
    hip = J["waist"] + (0, 0.1, -2.6)
    for ph in (0.0, np.pi):  # twin spirals winding up the column
        pts = [J["root"] + (np.cos(ph + t * 5) * (3.0 - 1.0 * t), np.sin(ph + t * 5) * (3.0 - 1.0 * t), 6.0 * t)
               for t in np.linspace(0, 1, 12)]
        sc.chain(pts, list(np.linspace(1.2, 0.7, 12)), LT, k=0.6, sharp=0.7)
    ch1 = J["chest"] + (0, 0, 1.4)
    segs = [(J["root"], hip, 3.05, 2.4), (hip, J["waist"] + (0, 0, 0.6), 2.4, 1.7), (J["waist"] + (0, 0, 0.6),
            J["chest"], 1.7, 2.5), (J["chest"], J["neck"], 2.35, 1.05), (ch1, J["shR"], 1.9, 1.3),
            (ch1, J["shL"], 1.9, 1.3), (J["shR"], J["elR"], 1.2, 0.95), (J["elR"], J["hdR"], 0.95, 0.75),
            (J["shL"], J["elL"], 1.2, 0.95), (J["elL"], J["hdL"], 0.95, 0.75)]
    for a, b, ra, rb in segs:
        sc.capsule(a, b, ra, rb, MID, k=0.8, sharp=0.5, noise=(0.12, 1.1, 0))
    sc.ellipsoid(hip, (2.45, 2.0, 2.0), MID, k=0.9, sharp=0.5, noise=(0.1, 1.2, 0))  # softly flaring hips
    sc.ellipsoid(J["chest"] + (0, -1.15, 0.25), (2.05, 1.55, 2.15), LT, k=0.8, sharp=0.5)  # paler, sunlit front
    # a broad, flat chest: one wide slab of pectoral across the front, a shallow sternum line, no separate lobes
    sc.ellipsoid(J["chest"] + (0, -1.95, 1.1), (2.4, 0.85, 1.1), LT, k=0.9, sharp=0.6)
    sc.capsule(J["chest"] + (0, -3.05, 1.8), J["chest"] + (0, -2.95, 0.4), 0.13, None, None, op="s", k=0.3)  # sternum
    for hd in ("hdR", "hdL"):  # slim hands
        e_ = "elR" if hd == "hdR" else "elL"
        d = unit(J[hd] - J[e_])
        sc.ellipsoid(J[hd] + d * 0.6, (0.65, 0.36, 0.95), MID, axes=(perp_frame(d)[0], perp_frame(d)[1]), k=0.4)
    H = J["head"] + (0, 0.1, 0)
    sc.ellipsoid(H, (1.42, 1.42, 1.75), MID, k=0.9, sharp=0.5, noise=(0.11, 1.2, 0))
    sc.ellipsoid(H + (0, -0.55, -0.95), (1.15, 0.95, 0.85), MID, k=0.6, sharp=0.5)  # a firmer, squarer jaw
    sc.ellipsoid(H + (0, -1.2, -1.45), (0.55, 0.35, 0.35), MID, k=0.3, sharp=0.5)  # chin
    sc.capsule(H + (-0.72, -1.25, 0.55), H + (0.72, -1.25, 0.55), 0.2, None, MID, k=0.25, sharp=0.5)  # brow ridge
    sc.capsule(H + (0, -1.5, 0.25), H + (0, -1.68, -0.4), 0.15, 0.2, LT, k=0.2)  # nose
    eyes(sc, {"head": H}, GLOW, r=0.24, spread=0.55, fwd=-1.4, z=0.15)
    for i, x in enumerate(np.linspace(-1.0, 1.0, 5)):  # short hair slicked straight back, ending at the nape
        p0 = H + (x * 0.85, -0.6, 1.45 - 0.25 * abs(x))
        hair = catmull([p0, H + (x * 1.1, 0.6, 1.55 - 0.3 * abs(x)), H + (x * 1.25, 1.45, 0.6),
                        H + (x * 1.1, 1.75, -0.6 - 0.15 * (i % 2))], 8)
        sc.chain(hair, list(np.linspace(0.45, 0.28, 8)), LT if i % 2 else MID, k=0.35, sharp=0.6)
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
    # aloft mid-gust on the clear rod, spinning: the body corkscrews round, one arm flung overhead with the
    # lightning, the other swept back in the wind, and the whole of it winds down into its twister tail
    J = rig(root=(2.0, 1.8, 9.2), waist=(0.4, 0.8, 13.6), chest=(-1.4, -0.4, 18.0), head=(-2.6, -1.8, 22.8),
            elR=(-6.6, 2.0, 19.4), hdR=(-9.0, 3.6, 20.4), elL=(2.6, -0.8, 24.6), hdL=(0.4, -2.0, 27.8), yaw=35,
            roll=-18)
    tail = catmull([J["root"] + (-0.6, -0.4, 2.0), J["root"], J["root"] + (2.6, -1.6, -1.4),
                    J["root"] + (3.0, 1.8, -3.0), J["root"] + (0.2, 2.6, -4.4), J["root"] + (-1.4, 0.6, -5.1)], 13)
    for i, c in enumerate(tail):  # the twister: rings narrowing as they corkscrew down to its tip
        t = 1 - i / (len(tail) - 1)
        tg = unit(tail[max(i - 1, 0)] - tail[min(i + 1, len(tail) - 1)])
        sc.torus(c, tg, 0.3 + 2.2 * t, 0.32 + 0.4 * t, colour=SHADE if i % 2 else STORM, k=0.5, noise=(0.1, 2, 0))
        sc.sphere(c, 0.42 + 1.2 * t, SHADE, k=0.5)
    flight_stand(sc, J["root"] + (0, 0, 0.6))
    # a gust spiralling up round it with the spin, out of the twister and into the swept-back shoulder
    ax0, ax1 = J["root"], J["chest"]
    ctrl = [tail[5]] + [ax0 + (ax1 - ax0) * t + 4.2 * np.array([np.cos(a), np.sin(a), 0])
                        for t, a in zip(np.linspace(0.05, 0.85, 5), np.linspace(-0.6, 3.6, 5))] + [J["shR"] + (0, 0.6, 0.4)]
    gust = catmull(ctrl, 44)
    sc.chain(gust, list(0.42 + 0.12 * np.sin(np.linspace(0, np.pi, 44))), WHITE, k=0.25, sharp=0.7,
             noise=(0.06, 3, 0))
    for i, p in enumerate(gust[4:-4:3]):  # billowing along it, swelling and thinning
        sc.sphere(p, 0.65 + 0.35 * np.sin(i * 1.7) ** 2, (WHITE, SHADE)[i % 3 == 2], k=0.45, sharp=0.6,
                  noise=(0.1, 2, 0))
    for a, b, ra, rb in bones(J):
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
    sc.sphere(J["hdL"], 1.0, WHITE, k=0.5, sharp=0.6, noise=(0.1, 2, 0))  # the fist the bolt is held in
    p = J["hdL"] + (0, 0, 0.2)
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
    # a low, heavy brute crouch: hunched over on its knuckles like a great ape, the shoulders massive, the head
    # sunk low and forward between them
    J = rig(root=(0, 1.6, 3.2), waist=(0, 1.6, 8.4), chest=(0.2, -0.6, 12.4), head=(0.3, -3.8, 13.8),
            elR=(-6.6, -1.4, 10.2), hdR=(-6.0, -4.6, 4.3), elL=(6.4, -2.2, 10.8), hdL=(5.0, -6.0, 4.4), yaw=-12,
            roll=6, span=4.7, neck=0.45)
    for a, b, ra, rb in bones(J):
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
    for s_ in ("shR", "shL"):  # great slabs of coal heaped on the shoulders
        for _ in range(3):
            ax = unit(rng.normal(size=3))
            sc.box(J[s_] + rng.normal(size=3) * 0.5 + (0, 0.4, 0.5), (1.5, 1.2, 1.0), 0.3, (COAL, GRAPH)[rng.integers(2)],
                   axes=(ax, unit(np.cross(ax, rng.normal(size=3)))), k=0.2, sharp=0.97, noise=(0.08, 4, 0))
    diamonds(J["hdL"] + (0, 0, 0.6), (0, -0.2, 1), 4, 1.8)  # knuckles crusted with diamonds
    sc.sphere(J["hdR"], 1.35, COAL, k=0.4, noise=(0.1, 4, 0))
    sc.sphere(J["hdL"], 1.25, COAL, k=0.4, noise=(0.1, 4, 0))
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
    # recoiling: flinching away to its left from something on its right, the body bent aside, the head ducked
    # toward the low shoulder, the right arm thrown up across the face and the left flung up and out
    J = rig(root=(0, 0.6, 3.2), waist=(1.4, 1.2, 9.8), chest=(3.4, 2.0, 14.2), head=(5.8, 1.0, 17.4),
            elR=(-2.6, -1.0, 16.2), hdR=(-4.8, -2.8, 18.8), elL=(8.8, 2.4, 17.0), hdL=(6.4, 0.8, 20.8), yaw=22,
            roll=26, neck=0.55)
    hd = J["head"]
    # body: soft, rounded, slumping lumps of dull metal, sagging into drips on the undersides
    for a, b, ra, rb in bones(J):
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
    # sparks crackling off the side it flinches from: jagged crimson forks, each rooted in the metal
    for o in (J["hdR"], J["hdR"], J["elR"], J["shR"], J["chest"], J["waist"], J["hdR"] + (0, 0, 1.0)):
        d = unit(np.array([-1.0, -0.4, 0.3]) + rng.normal(size=3) * 0.4)
        q = sc.surface(np.asarray(o) + d * 5, -d, reach=6)
        if q is None:
            continue
        pts = [q - d * 0.2]
        for i in range(3):  # a zigzag, kinking hard at each step
            side = unit(np.cross(d, rng.normal(size=3)))
            pts.append(pts[-1] + d * rng.uniform(0.55, 0.8) + side * 0.5 * (1 if i % 2 else -1))
        sc.chain(pts, [0.42, 0.34, 0.26, 0.05], CRIM_LT, k=0.04, sharp=0.9, mat="glow")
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
    # a dancer's twirl, poised on one slender root: the body turning, the left arm curved up over the head, the right
    # sweeping out wide and low in the arc of the turn, the head tilted down after it
    J = rig(root=(0, 0.6, 3.2), waist=(1.9, 0.5, 10.6), chest=(0.0, -0.7, 16.4), head=(-2.2, -1.5, 21.6),
            elR=(-6.6, -0.4, 19.4), hdR=(-9.2, 1.6, 18.6), elL=(4.0, -0.8, 24.2), hdL=(0.9, -1.8, 27.4), yaw=25,
            roll=-10)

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
    for bi, (a, b, ra, rb) in enumerate(bones(J)):
        ra, rb = (ra * 0.55 if bi == 0 else ra * 0.78), rb * 0.78  # a slender foot to turn on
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
    # slumped and menacing: hunched far forward under its own weight, the head sunk low between the shoulders,
    # both hands cradling its burning core against the chest
    J = rig(root=(0, 1.2, 3.2), waist=(0, 1.8, 9.6), chest=(-0.2, 0.4, 14.0), head=(-0.4, -2.8, 16.0),
            elR=(-4.8, -1.2, 11.0), hdR=(-2.0, -4.6, 11.4), elL=(4.6, -0.8, 11.6), hdL=(1.9, -4.4, 11.9), yaw=-8,
            roll=6, span=4.0, neck=0.5)
    for a, b, ra, rb in bones(J):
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
    # the core it cradles: a burning lump of its own heart held out of the ore, glassy points growing from it
    core = (J["hdR"] + J["hdL"]) / 2 + (0, -0.6, 0.3)
    sc.sphere(core, 1.45, GLOW, k=0.3, mat="glow", noise=(0.1, 3, 0))
    with sc.dense(1.5):
        sc.sphere(core + (0, -0.5, 0.2), 0.95, GLOW_LT, k=0.3, mat="glow")
    for d0 in ((-0.4, -1, 0.6), (0.6, -0.8, 0.3), (0.1, -0.6, -1), (0.2, -1, 1.2)):
        d = unit(d0)
        shard(sc, core + d * 0.9, d, rng.uniform(1.4, 2.0), 0.42, CRYS_LT, mat="gloss")
    # glassy uraninite crystals bursting out where the pressure is greatest
    for c, d0, n, L0 in ((J["shR"] + (-0.6, 0.6, 1.0), (-0.5, 0.4, 1), 5, 3.0), (J["shL"] + (0.6, 0.6, 1.0), (0.5, 0.4, 1), 4, 2.6),
                         (J["chest"] + (0, 2.4, 1.6), (0, 1, 0.8), 5, 2.8), (J["hdL"] + (0.9, 0.3, 0.4), (1, 0.2, 0.5), 3, 1.8),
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


def unununium_elemental(sc):
    """Unununium, the superheavy metal that barely exists: a hulk of dense, mirror-bright platinum cast in heavy
    ingot planes, caught mid-decay. Square chunks are missing from it with a cold blue-white light in their floors,
    its raised forearm has already come apart into a loose fist of shards still holding formation round a thread of
    that light, and trails of flakes, slivers and droplets peel off its shoulder, crown and back, shrinking to motes.
    Its face is a smooth mask with two slits of the light; it stands in a puddle of its own metal."""
    SKY, PLAT, HORIZON, GROUND, BOUNCE, GLOW, GLOW_LT = ("#efebe3", "#c9c4ba", "#2c2f35", "#77726a", "#a49e94",
                                                         "#7cc4ff", "#e6f4ff")
    std_material(sc)
    sc.material("metal", SKY, PLAT, HORIZON, GROUND, BOUNCE)
    sc.material("glow", GLOW, GLOW_LT)
    base(sc, ground="#3a3d44", rock="#26282d", grass="#4c5058", rocks=[(-6.8, 4.6, 1.4, 1.1, 0.6)])
    rng = np.random.default_rng(111)
    # staggering: lurching off to its right mid-step, one leg of metal thrown out to catch it, the low fist swung
    # out for balance and the broken arm flung up behind
    J = rig(root=(0.6, 0.8, 3.2), waist=(-0.6, 0.2, 9.8), chest=(-2.6, -0.8, 14.6), head=(-4.0, -2.6, 19.2),
            elR=(-7.6, -1.6, 12.8), hdR=(-8.0, -4.0, 9.4), elL=(1.8, 2.2, 19.8), hdL=(3.4, 4.0, 22.8), yaw=20,
            roll=-20, neck=0.55)
    hd = J["head"]
    with sc.part("base"):  # a puddle of spilt metal round its foot
        sc.ellipsoid((0.2, 0.3, 2.98), (6.0, 5.2, 0.32), SKY, k=0.4, sharp=0.9, noise=(0.15, 0.8, 0))

    def slab(a, b, w, h, col=SKY, round_=0.35, k=0.35, up=(0, 0, 1)):
        """An ingot-like block from a to b, w wide and h deep (half sizes)."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = unit(b - a)
        s_ = unit(np.cross(d, up)) if abs(np.dot(d, unit(up))) < 0.95 else perp_frame(d)[0]
        sc.box((a + b) / 2, (np.linalg.norm(b - a) / 2, w, h), round_, col, axes=(d, s_), k=k, sharp=0.9)

    # the trunk: poured out of the puddle, setting into heavy cast planes as it rises
    sc.capsule(J["root"], J["waist"] + (0, 0, -1.0), 3.0, 2.1, SKY, k=0.8, sharp=0.6)
    sc.ellipsoid(J["root"] + (0, 0, 0.3), (4.0, 3.6, 1.5), SKY, k=0.9)
    sc.capsule(J["waist"] + (0, 0, -1.2), J["chest"], 2.1, 2.7, SKY, k=0.8, sharp=0.6)
    sc.box(J["chest"] + (0, 0.2, 0.9), (3.0, 2.0, 2.3), 1.1, SKY, axes=((1, 0, 0.05), unit((0, 1, -0.3))), k=0.7)
    for s_ in (-1, 1):  # breast plates, tilted up to catch the sky; belly plates tilted down to the ground
        sc.box(J["chest"] + (s_ * 1.45, -1.75, 1.3), (1.35, 0.5, 1.05), 0.35, SKY,
               axes=(unit((1, s_ * 0.3, 0)), unit((-s_ * 0.3, 1, -0.35))), k=0.2)
        sc.box(J["waist"] + (s_ * 0.85, -1.6, 1.6), (0.8, 0.45, 0.85), 0.2, SKY,
               axes=(unit((1, s_ * 0.2, 0)), unit((-s_ * 0.2, 1, 0.25))), k=0.2)
    sc.capsule(J["chest"] + (0, 0.2, 1.4), J["neck"], 2.2, 1.3, SKY, k=0.6)
    sc.capsule(J["neck"], hd + (0, 0.4, -0.6), 1.05, 0.85, SKY, k=0.5)
    # shoulders, arms, the low fist: blocky cast masses
    for sh, el in ((J["shR"], J["elR"]), (J["shL"], J["elL"])):
        sc.capsule(J["chest"] + (0, 0, 1.4), sh, 2.0, 1.5, SKY, k=0.6)
        slab(sh + unit(sh - el) * 1.0 + (0, 0, 0.3), sh + unit(el - sh) * 1.3, 1.6, 1.45, round_=0.8, k=0.6)
        sc.capsule(sh, el, 1.35, 1.1, SKY, k=0.4)
    slab(J["elR"] + unit(J["elR"] - J["hdR"]) * 0.4, J["hdR"], 1.0, 0.9, round_=0.45, k=0.5,
         up=(0, -1, 0.2))  # forearm
    slab(J["hdR"] + unit(J["hdR"] - J["elR"]) * -0.4, J["hdR"] + unit(J["hdR"] - J["elR"]) * 1.5, 1.2, 1.1,
         round_=0.6, k=0.4)  # fist
    sc.chain([J["hdR"] + (0.2, -0.4, -1.5), J["hdR"] + (0.25, -0.45, -2.3), J["hdR"] + (0.3, -0.5, -2.8)],
             [0.7, 0.34, 0.5], SKY, k=0.25)  # a heavy drop of metal sagging off the fist
    # the stumbling step: a leg poured out of the trunk, thrown out to the right and slammed down on a blocky foot
    hip, knee, foot = J["waist"] + (-0.8, -0.6, -1.6), np.array([-3.6, -2.6, 6.6]), np.array([-4.4, -3.6, 3.6])
    leg = [(hip, knee, 1.7, 1.25), (knee, foot, 1.25, 1.0)]
    for a, b, ra, rb in leg:
        sc.capsule(a, b, ra, rb, SKY, k=0.5)
    slab(knee + unit(knee - hip) * 0.5, knee + unit(foot - knee) * 1.2, 1.0, 0.9, round_=0.5, k=0.5)  # knee block
    slab(foot + (0.2, 0.9, -0.1), foot + (-0.3, -1.4, -0.3), 1.0, 0.55, round_=0.3, k=0.4)  # the foot, flat down
    # the stump of the raised forearm, its broken end sheared flat
    fa = unit(J["hdL"] - J["elL"])
    stump = J["elL"] + fa * 1.2
    slab(J["elL"] - fa * 0.3, stump, 1.05, 0.95, round_=0.1, k=0.3, up=(0, -1, 0.3))
    # head: a smooth mask, its face one flat plane tilted to the sky
    fn, fc = unit((0, -1, 0.42)), hd + np.array([0, -1.0, 0.1])
    sc.ellipsoid(hd + (0, 0.15, 0.15), (1.35, 1.4, 1.7), SKY, k=0.4, clip=(fn, fc), clipk=0.08)
    # the light inside: a cold core glimpsed through the holes, and a thread of it up the lost forearm
    for a, b, ra, rb in bones(J)[:5]:
        sc.capsule(a, b, ra * 0.35, rb * 0.35, GLOW, k=0.3, sharp=0.9, mat="glow")
    sc.capsule(stump - fa * 0.5, J["hdL"], 0.45, 0.4, GLOW, k=0.2, sharp=0.9, mat="glow")

    def frag(p, s, kind, col, tang=None, k=0.04):
        """One piece of decay: 0 a chunk, 1 a thin flake, 2 a sliver, 3 a droplet (never under 0.6 mm thick)."""
        p = np.asarray(p, float)
        ax = unit(rng.normal(size=3))
        ax2 = unit(np.cross(ax, rng.normal(size=3)))
        th = max(0.3, s * 0.3)
        if kind == 0:
            sc.box(p, (s, s * 0.8, s * 0.7), 0.06, col, axes=(ax, ax2), k=k, sharp=0.97)
        elif kind == 1:
            sc.box(p, (s * 1.3, s * 0.8, th), 0.05, col, axes=(ax, ax2), k=k, sharp=0.97)
        elif kind == 2:
            d = unit(tang + rng.normal(size=3) * 0.5) if tang is not None else ax
            sc.box(p, (s * 1.3, max(th, s * 0.45), th), 0.08, col, axes=(d, unit(np.cross(d, rng.normal(size=3)))), k=k,
                   sharp=0.97)
        else:
            r_ = max(0.3, s * 0.8)
            back = -unit(tang) if tang is not None else np.array([0, 0, -1.0])
            sc.capsule(p, p + back * r_ * 1.3, r_, 0.3, col, k=k)  # a drop with its tail

    # chunks gone out of it: square bites, each with a glowing floor
    holes = []
    for p_, d_, s_ in ((J["chest"] + (-1.4, -1.6, 0.4), (-0.3, -1, 0.1), 1.0),
                       (J["chest"] + (-0.2, -1.8, -1.2), (0, -1, -0.1), 0.6),
                       (J["waist"] + (1.6, -0.9, -0.6), (0.6, -0.8, 0), 0.85),
                       (J["waist"] + (1.9, -0.2, 0.8), (0.8, -0.3, 0.1), 0.55),
                       (J["shL"] + (0.4, -0.3, 1.0), (0.4, -0.3, 1), 0.85),
                       (hd + (0.9, 0.5, 1.0), (0.6, 0.3, 1), 0.7),
                       (J["waist"] + (-1.2, 1.4, 1.5), (-0.4, 1, 0.2), 0.95),
                       (J["elR"] + (0, -0.3, 0.3), (-0.3, -0.7, 0.6), 0.7),
                       (J["root"] + (-1.3, -1.8, 3.2), (-0.3, -1, 0.2), 0.7)):
        d_ = unit(d_)
        q = sc.surface(np.asarray(p_) + d_ * 5, -d_, reach=7)
        if q is None:
            continue
        t1 = unit(np.cross(d_, rng.normal(size=3)))
        ax = (t1, np.cross(d_, t1))
        sc.box(q, (s_, s_ * 0.9, s_ * 1.1), 0.03, None, axes=ax, op="s", k=0.03)
        for _ in range(2):  # stepped: smaller cubes gone off its edges too
            o = ax[0] * rng.choice((-1, 1)) * s_ * rng.uniform(0.8, 1.1) + ax[1] * rng.uniform(-0.6, 0.6) * s_
            sc.box(q + o + d_ * 0.2 * s_, (s_ * 0.5, s_ * 0.5, s_ * 0.7), 0.03, None, axes=ax, op="s", k=0.03)
        holes.append((q, d_, s_, ax))
    for q, d_, s_, ax in holes:  # the floor of each bite: a plate of the cold light, sunk under the bright walls
        with sc.dense(3.0):
            sc.box(q - d_ * (s_ * 1.1 - 0.08), (s_ * 0.95, s_ * 0.85, 0.15), 0.03, GLOW_LT, axes=ax, k=0.03,
                   sharp=0.98, mat="glow")
    for q, d_, s_, ax in holes:  # hairline cracks of light running out from the bigger holes
        if s_ > 0.8:
            gyri(sc, q, 2.4, 2, rng, GLOW, steps=6, r=0.1, zmin=4.0)
    # eyes: two narrow slits in the mask, a bar of the light standing just proud of the face in each
    slits = []
    for s_ in (-1, 1):
        e = sc.surface(hd + (s_ * 0.62, -3.0, 0.35), (0, 1, 0), reach=4)
        a, b = e + (s_ * -0.24, 0.1, -0.1), e + (s_ * 0.24, 0.1, 0.06)  # tilted down to the middle: a scowl
        sc.capsule(a, b, 0.17, None, None, op="s", k=0.03)
        sc.capsule(a + (0, -0.08, 0), b + (0, -0.08, 0), 0.11, None, GLOW_LT, k=0.02, sharp=1.0, mat="glow")
        slits.append((a, b))

    # the raised fist: shards still holding the shape of a hand round the thread of light, each touching the next
    fist = J["hdL"] + fa * 0.3
    u, v = perp_frame(fa)
    L = np.linalg.norm(fist - stump)
    for i, t in enumerate(np.linspace(0.7, L - 1.2, 3)):  # the forearm, in pieces strung up the thread
        o = (u * np.cos(i * 2.1) + v * np.sin(i * 2.1)) * 0.35
        frag(stump + fa * t + o, 0.8 - 0.08 * i, (0, 1, 2)[i], (SKY, PLAT, SKY)[i], tang=fa)
    for i in range(8):  # the fist itself: chunks, flakes and slivers
        a = i * 2 * np.pi / 8
        p = fist + (u * np.cos(a) + v * np.sin(a)) * 0.85 + fa * rng.uniform(-0.4, 0.5)
        frag(p, rng.uniform(0.55, 0.72), (0, 1, 2, 0, 1, 0, 2, 1)[i], (SKY, PLAT, SKY)[i % 3], tang=fa)
    frag(fist + fa * 1.1, 0.7, 2, SKY, tang=fa)
    sc.sphere(fist, 0.9, GLOW, k=0.2, mat="glow")

    def trail(ctrl, s0, seed):
        """Pieces peeling off the body along ctrl, shrinking from chunks and flakes through slivers and droplets to
        fine motes, each close on the next, with a thin silver thread through them all."""
        r = np.random.default_rng(seed)
        pts = catmull(ctrl, 80)
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        s, at = s0, 0.0
        while at < seg[-1] - 0.3:
            i = min(int(np.searchsorted(seg, at)), len(pts) - 1)
            tang = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            a1, a2 = perp_frame(tang)
            ang = r.uniform(0, 2 * np.pi)
            side = a1 * np.cos(ang) + a2 * np.sin(ang)
            p = pts[i] + side * s * 0.3
            if s > 0.62:
                kind = int(r.choice((0, 1, 1, 1)))
            elif s > 0.42:
                kind = int(r.choice((1, 1, 2, 3, 3)))
            else:
                kind = 3
            frag(p, s, kind, (SKY, PLAT)[int(r.integers(2))], tang=tang, k=0.03)
            if s > 0.5 and r.random() < 0.6:  # a sliver or drop flaking off this one
                sd = unit(-side + r.normal(size=3) * 0.6)
                frag(p + sd * s * 1.0, s * 0.55, int(r.choice((1, 3, 3))), SKY, tang=tang, k=0.03)
            at += max(s * 1.3, 0.55)
            s = max(0.3, s * 0.88)
        n = max(2, min(int(np.searchsorted(seg, at - 0.5)), len(pts)))
        sc.chain(pts[:n], [0.3] * n, PLAT, k=0.08, sharp=0.9)

    trail([J["shL"] + (0.8, 0.4, 1.2), J["shL"] + (2.4, 1.4, 2.2), J["shL"] + (3.6, 3.0, 3.4),
           J["shL"] + (3.8, 4.8, 5.0)], 0.9, 1)
    trail([hd + (0.6, 1.0, 0.9), hd + (0.7, 2.2, 1.3), hd + (0.0, 3.4, 1.5), hd + (-1.2, 4.4, 1.3)], 0.75, 2)
    trail([J["waist"] + (-1.4, 1.8, 1.6), J["waist"] + (-2.6, 3.2, 2.2), J["waist"] + (-3.8, 4.4, 3.6),
           J["waist"] + (-4.2, 5.4, 5.4)], 0.85, 3)
    trail([J["elR"] + (-0.6, 0.6, 0.6), J["elR"] + (-1.8, 1.6, 1.4), J["elR"] + (-2.4, 3.0, 2.4)], 0.7, 4)

    # paint (no geometry), laid on the finished surface by probing it
    from sdf import eval_list

    def probe(origins, d, reach=3.0, step=0.025):
        """First hit along d from each origin (None where nothing is hit), with the surface normal there."""
        t = np.arange(0, reach, step, dtype=np.float32)
        out = []
        for k0 in range(0, len(origins), 512):
            o = np.asarray(origins[k0:k0 + 512], np.float32)
            dd = np.broadcast_to(np.asarray(d, np.float32), o.shape) if np.ndim(d) == 1 else \
                np.asarray(d[k0:k0 + 512], np.float32)
            P = (o[:, None, :] + t[None, :, None] * dd[:, None, :]).reshape(-1, 3)
            ins = (eval_list(sc.table, P) < 0).reshape(len(o), len(t))
            hit = ins.any(1)
            q = o + t[np.argmax(ins, 1)][:, None] * dd
            e = 0.02
            g = np.stack([eval_list(sc.table, (q + off).astype(np.float32)) -
                          eval_list(sc.table, (q - off).astype(np.float32)) for off in np.eye(3, dtype=np.float32) * e], 1)
            g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
            out += [(qq, nn) if h else (None, None) for qq, nn, h in zip(q, g, hit)]
        return out

    with sc.dense(3.0):
        # the cold light welling up in the floor of every bite
        for q, d_, s_, ax in holes:
            g = np.arange(-1.3 * s_, 1.3 * s_, 0.07)
            O = [q + d_ * 0.6 + ax[0] * x + ax[1] * y for x in g for y in g]
            for hq, _ in probe(O, -d_, reach=2.6):
                if hq is None:
                    continue
                depth = (q - hq).dot(d_)
                off = max(abs((hq - q).dot(ax[0])) / s_, abs((hq - q).dot(ax[1])) / (0.9 * s_))
                if off > 1.02 or depth > s_ * 1.3:
                    continue  # outside the bite: the body curving away round it
                if depth > s_ * 0.75:  # the floor: white-hot in the middle, cold blue to its edges
                    sc.point(hq + d_ * 0.01, GLOW_LT if off < 0.45 else GLOW, mat="glow")
                elif depth > s_ * 0.4:  # light spilling up the lower walls
                    sc.point(hq + d_ * 0.01, GLOW, mat="glow", sharp=0.6)
        # the mask: clean bright metal right up to the edges of the slits, so their light stays in them
        O = [hd + (x, -3.0, z) for x in np.arange(-1.3, 1.3, 0.06) for z in np.arange(-0.8, 1.2, 0.06)]
        for hq, n in probe(O, (0, 1, 0), reach=3.0):
            if hq is None or np.linalg.norm(hq - hd) > 2.0:
                continue
            gap = min(np.linalg.norm(hq - (a + (b - a) * np.clip((hq - a).dot(b - a) / (b - a).dot(b - a), 0, 1)))
                      for a, b in slits)
            if gap > 0.24:
                sc.point(hq + n * 0.01, SKY, sharp=1.0)
            elif gap < 0.16:
                sc.point(hq + n * 0.01, GLOW_LT, mat="glow")
        # mirror: every surface shows what it faces, the pale sky above, a hard dark horizon line, the ground
        # below it and a little light bounced back up from the puddle
        rays, dirs, mids = [], [], []
        for a, b, ra, rb in bones(J)[:7] + leg + [(J["root"] + (0, 0, -0.5), J["root"] + (0, 0, 1.4), 4.0, 3.6),
                                             (J["hdR"] + (0, 0, -1.6), J["hdR"] + (0, 0, 1.6), 1.7, 1.7)]:
            ax_ = unit(b - a)
            u_, v_ = perp_frame(ax_)
            L = np.linalg.norm(b - a)
            m, ext = (a + b) / 2, L / 2 + ra
            for tt in np.arange(0, L, 0.09):
                R = ra + (rb - ra) * tt / L + 2.2
                for ang in np.arange(0, 2 * np.pi, 0.09 / R):
                    w = u_ * np.cos(ang) + v_ * np.sin(ang)
                    rays.append(a + ax_ * tt + w * R)
                    dirs.append(-w)
                    mids.append((m[2], ext))
        far = [h[0] for h in holes]
        for (hq, n), (mz, ext) in zip(probe(rays, np.array(dirs), reach=3.6, step=0.03), mids):
            if hq is None or hq[2] < 3.5 or np.linalg.norm((hq - hd) / (1.4, 1.5, 1.8)) < 1.05:
                continue  # (the mask stays clean)
            if any(np.linalg.norm(hq - f) < 1.9 for f in far):
                continue
            # by the facing, and a little by height on the form, so flat faces still get a horizon across them
            z = n[2] + 0.4 * (hq[2] - mz) / ext + 0.03 * np.sin(2.3 * hq[0] + 1.7 * hq[1] + 0.9 * hq[2])
            if z > 0.5:
                continue  # the sky: the bright base metal
            col = PLAT if z > 0.1 else HORIZON if z > -0.06 else GROUND if z > -0.5 else BOUNCE
            sc.point(hq + n * 0.01, col, sharp=1.0)
    return _beast_fig({"head": hd})


ELEMENTALS = {"frost_elemental": frost_elemental, "water_elemental": water_elemental, "air_elemental": air_elemental,
              "carbon_elemental": carbon_elemental, "lithium_elemental": lithium_elemental,
              "porkbrains": porkbrains_elemental, "sakura_elemental": sakura_elemental,
              "uranium_elemental": uranium_elemental, "unununium_elemental": unununium_elemental}


def gold_elemental(sc):
    """Native gold heaved up out of a quartz reef: a hulk of raw, nugget-lumpy gold, rough and crusted with the coins
    it has swallowed on its back and shoulders, polished smooth and hammer-dented across its chest, so heavy and soft
    it sags at the belly, the jowls and the elbows. A stolen crown has sunk crooked into its skull, a silver goblet is
    half swallowed by its raised fist, and the low fist pours itself out in a thick stream onto a hoard of coins.
    Set rubies for eyes. No glow anywhere: gold that glows is holy, and this is greed."""
    GOLD, GOLD_LT, GOLD_DK, GOLD_DEEP = "#d9a634", "#f3d06a", "#a8741c", "#6e4a12"
    QUARTZ, QUARTZ_SH, ORE, ORE_DK = "#ece6da", "#c6beb0", "#4e463e", "#302b27"
    SILVER, COPPER, RUBY, SAPPH = "#c4c8ce", "#b4683a", "#9e1024", "#1c3896"
    std_material(sc)
    sc.material("metal", GOLD, GOLD_LT, GOLD_DK, GOLD_DEEP, SILVER, COPPER)
    sc.material("satin", QUARTZ, QUARTZ_SH)
    sc.material("gloss", RUBY, SAPPH)
    base(sc, ground="#5a5048", rock=ORE, grass="#6a6050", rocks=[(7.5, 4.5, 1.3, 1.0, 0.5)])
    rng = np.random.default_rng(79)
    # regal and still: standing tall and square over its reef, chin up, one arm held straight out palm-down and
    # pouring itself from the fingers onto its hoard, the other hand low at its side round a goblet
    J = rig(root=(1.2, 1.4, 3.2), waist=(1.3, 1.6, 11.6), chest=(1.4, 1.4, 17.6), head=(1.4, 0.4, 24.0),
            elR=(-4.0, 0.0, 19.0), hdR=(-5.6, -1.9, 18.6), elL=(7.0, 1.6, 14.6), hdL=(7.2, -0.2, 11.2), yaw=5,
            roll=-3, neck=0.55)
    hd = J["head"]

    def coin(c, n, r, col, h=0.12):
        sc.cylinder(c, n, r, h, 0.05, col, k=0.04, sharp=0.97)
        sc.torus(np.asarray(c) + unit(n) * h * 0.6, n, r * 0.78, 0.07, colour=col, k=0.02)  # raised rim

    # ---- the quartz reef it rises out of: milky boulders and dark ore, threaded with gold
    for (c, h, yaw, col) in (((-3.3, 2.1, 4.6), (2.1, 1.6, 1.7), 0.4, QUARTZ),
                             ((3.1, 2.6, 4.3), (1.9, 1.4, 1.4), -0.6, QUARTZ_SH),
                             ((2.6, -2.3, 4.0), (1.5, 1.2, 1.1), 0.9, QUARTZ),
                             ((-2.7, -2.0, 3.9), (1.3, 1.1, 1.0), -0.2, QUARTZ),
                             ((0.2, 4.2, 3.9), (1.6, 1.1, 1.1), 1.3, QUARTZ_SH)):
        ax = np.array([np.cos(yaw), np.sin(yaw), 0.12])
        sc.box(c, h, 0.6, col, axes=(ax, (-np.sin(yaw), np.cos(yaw), 0.1)), k=0.3, sharp=0.9, noise=(0.16, 2.2, 0))
        sc.box(np.asarray(c) + (ax * h[0] * 0.5) + (0, 0, h[2] * 0.4), np.asarray(h) * 0.6, 0.45, QUARTZ_SH,
               axes=(unit(ax + (0, 0, 0.5)), (-np.sin(yaw), np.cos(yaw), 0.3)), k=0.3, sharp=0.9,
               noise=(0.12, 3.0, 0))  # a second, broken-off lump on it
    for c in ((-4.4, -0.2, 3.3), (4.2, 0.2, 3.3), (-0.8, -3.2, 3.3), (3.6, 3.9, 3.3)):
        sc.box(c, (0.9, 0.7, 0.6), 0.25, ORE_DK, axes=(unit(rng.normal(size=3)), (0, 0, 1)), k=0.2, noise=(0.07, 4, 0))
    # ---- the body: raw gold, nugget-lumpy, the bones thickened
    for a, b, ra, rb in bones(J):
        sc.capsule(a, b, ra * 1.02, rb * 1.0, GOLD, k=0.8, sharp=0.8, noise=(0.12, 3.2, 0))
        L = np.linalg.norm(b - a)
        for t in np.linspace(0.15, 0.85, max(2, int(L / 1.6))):  # nuggets clotted over it
            r_ = ra + (rb - ra) * t
            p = a + (b - a) * t + unit(rng.normal(size=3)) * r_ * 0.6
            sc.ellipsoid(p, (r_ * 0.55, r_ * 0.45, r_ * 0.5), (GOLD, GOLD_DK)[rng.integers(2)],
                         axes=(unit(rng.normal(size=3)), unit(rng.normal(size=3))), k=0.35, sharp=0.85,
                         noise=(0.1, 3.5, 0))
    sc.ellipsoid(J["root"] + (0, 0, 1.0), (2.6, 2.3, 1.7), GOLD, k=0.8, noise=(0.12, 3.0, 0))  # spilling over the reef
    for (c, r_) in ((J["shR"], 2.0), (J["shL"], 1.9), (J["chest"] + (0, 0.5, 0.6), 3.0), (J["waist"], 2.3)):
        sc.sphere(c, r_, GOLD, k=0.7, noise=(0.12, 1.7, 0))
    # it is too heavy and too soft: the belly sags over the reef, the elbows droop
    sc.ellipsoid(J["waist"] + (0, -1.0, -1.4), (2.5, 1.9, 2.1), GOLD, k=0.8, noise=(0.05, 2.0, 0))
    for p_, n in ((J["elR"] + (0, 0.1, -0.9), 3), (J["elL"] + (0.2, 0.3, -1.0), 2),
                  (J["waist"] + (1.4, -1.6, -3.0), 2), (J["waist"] + (-1.6, -1.4, -2.8), 1)):
        q = np.asarray(p_)
        for i in range(n):
            o = np.array([(i - (n - 1) / 2) * 0.6, rng.uniform(-0.2, 0.2), 0])
            ln = rng.uniform(1.0, 1.8)
            sc.chain([q + o, q + o + (0, 0, -ln * 0.55), q + o + (0, 0.05, -ln)], [0.62, 0.4, 0.46], GOLD_LT, k=0.35,
                     sharp=0.8)
    # rough native gold: a crust of pitted nuggets over the lower body and the shoulders, against the polished front
    for _ in range(130):
        zone = rng.integers(3)
        o = (J["root"] + (0, 0, 2.5), J["shR"] + (0, 0.4, 0.6), J["shL"] + (0, 0.4, 0.6))[zone]
        d = unit(rng.normal(size=3) * (1, 1, 0.5) + ((0, 0, 0.2) if zone else (0, 0.3, 0)))
        if zone == 0:
            o = o + (0, 0, rng.uniform(-1.5, 5.0))
        q = sc.surface(o + d * 5, -d, reach=6)
        if q is None or q[2] < 3.4 or (d[1] < -0.45 and q[2] > 9.5):  # the polished front stays clear
            continue
        r_ = rng.uniform(0.3, 0.55)
        t1 = unit(np.cross(d, rng.normal(size=3)))
        sc.ellipsoid(q + d * r_ * 0.12, (r_, r_ * 0.8, r_ * 0.6), (GOLD_DK, GOLD, GOLD_DK)[rng.integers(3)],
                     axes=(t1, np.cross(d, t1)), k=0.15, sharp=0.9, noise=(0.07, 7, 0))
    # crystalline gold where it rises out of the quartz: little octahedra, sharp and bright
    for _ in range(16):
        a = rng.uniform(0, 2 * np.pi)
        d = np.array([np.cos(a), np.sin(a), 0.5])
        q = sc.surface(J["root"] + (0, 0, 1.2) + d * 6, -unit(d), reach=7)
        if q is not None and q[2] > 3.3:
            sc.octa(q, rng.uniform(0.32, 0.48), zstretch=1.0, colour=GOLD_LT, k=0.04)
    # gold running down over the quartz in thick tongues
    for a in (0.3, 1.5, 2.6, 3.8, 5.0):
        d = np.array([np.cos(a), np.sin(a), 0])
        q0 = J["root"] + d * 2.4 + (0, 0, 1.6)
        pts = [q0, q0 + d * 1.6 + (0, 0, 0.1), q0 + d * 2.8 + (0, 0, -0.9)]
        ends = [sc.surface(p + (0, 0, 3), (0, 0, -1), reach=5) for p in pts]
        pts = [e + (0, 0, 0.05) if e is not None else p for p, e in zip(pts, ends)]
        sc.chain(pts, [0.85, 0.6, 0.45], GOLD, k=0.45, sharp=0.85)
    for c in ((-3.3, 2.1, 4.6), (3.1, 2.6, 4.3), (2.6, -2.3, 4.0), (-2.7, -2.0, 3.9), (0.2, 4.2, 3.9)):
        c = np.asarray(c)  # gold veins painted through the quartz, crossing its outer faces and over the top
        out = unit((c[0], c[1], 0))
        tg = np.cross((0, 0, 1), out)
        for k_ in range(3):
            z0 = c[2] + rng.uniform(-0.6, 0.6)
            s0 = rng.uniform(0, 6)
            pts = [c + out * 4 + tg * t + (0, 0, z0 - c[2] + 0.35 * np.sin(t * 2.3 + s0) + 0.2 * t * (k_ - 1))
                   for t in np.linspace(-2.2, 2.2, 14)]
            sc.daub(pts, -out, GOLD_LT, width=0.26 if k_ else 0.4, reach=6)
        pts = [c + (0, 0, 4) + tg * t + out * (0.5 * np.sin(t * 2 + 1)) for t in np.linspace(-1.8, 1.8, 10)]
        sc.daub(pts, (0, 0, -1), GOLD_LT, width=0.3, reach=6)

    # ---- head: a cast mask going soft, sagging jowls, rubies set in its sockets, a drooping slot of a mouth
    sc.capsule(J["neck"], hd + (0, 0.4, -0.5), 1.45, 1.25, GOLD, k=0.6, noise=(0.1, 2, 0))
    with sc.rotated((1, 0, 0), -0.24, pivot=J["neck"]):  # the chin lifted: it looks down its nose at you
        sc.ellipsoid(hd + (0, 0.1, 0.1), (1.6, 1.5, 1.7), GOLD, k=0.4, noise=(0.07, 2.5, 0))
        sc.box(hd + (0, -1.05, 0.62), (1.3, 0.42, 0.3), 0.25, GOLD, axes=((1, 0, 0), (0, 1, 0.25)), k=0.3)  # brow
        for s_ in (-1, 1):
            sc.ellipsoid(hd + (s_ * 0.95, -0.85, -1.05), (0.75, 0.7, 0.95), GOLD, k=0.45)  # jowls
            sc.chain([hd + (s_ * 1.05, -0.95, -1.7), hd + (s_ * 1.1, -0.95, -2.3), hd + (s_ * 1.12, -0.9, -2.6)],
                     [0.45, 0.32, 0.36], GOLD_LT, k=0.3)  # sagging off them
        sc.ellipsoid(hd + (0, -1.05, -1.2), (0.85, 0.55, 0.55), GOLD, k=0.35)  # chin
        sc.capsule(hd + (0, -1.38, 0.62), hd + (0, -1.68, -0.3), 0.3, 0.26, GOLD, k=0.45)  # brow-and-nose ridge
        with sc.dense(2.0), sc.detail(0.07):
            for s_ in (-1, 1):
                e = hd + np.array([s_ * 0.6, -1.5, 0.12])
                sc.sphere(e + (0, -0.1, 0), 0.45, None, op="s", k=0.06)
                sc.ellipsoid(e + (0, 0.16, 0), (0.3, 0.2, 0.28), RUBY, k=0.02, sharp=1.0)  # a cabochon ruby, set
            # a heavy downturned slot, its corners sagging, the lower lip drooping off it like soft metal
            mp = [hd + (x, -1.5 + 0.1 * x * x, -0.78 - 0.45 * x * x) for x in np.linspace(-0.75, 0.75, 9)]
            sc.chain(mp, [0.13, 0.15, 0.17, 0.19, 0.2, 0.19, 0.17, 0.15, 0.13], None, k=0.12, op="s")
            sc.chain([hd + (x, -1.55 + 0.1 * x * x, -1.12 - 0.4 * x * x - 0.12 * (1 - abs(x) / 0.6))
                      for x in np.linspace(-0.6, 0.6, 5)], [0.16, 0.2, 0.22, 0.2, 0.16], GOLD_LT, k=0.25)
        # the crown it swallowed: sunk crooked into the top of its head, the far side under the gold
        cn = unit((0.45, 0.2, 1))
        cc = hd + (0.35, 0.35, 1.25)
        cu = unit(np.cross(cn, (0, 1, 0)))
        cv = np.cross(cn, cu)
        sc.torus(cc, cn, 1.15, 0.24, colour=GOLD_LT, k=0.08, sharp=0.95)
        for i in range(7):
            a = i * 2 * np.pi / 7 + 0.2
            rd = np.cos(a) * cu + np.sin(a) * cv
            rp = cc + rd * 1.15
            sc.capsule(rp, rp + cn * 0.85 + rd * 0.12, 0.2, 0.08, GOLD_LT, k=0.06)
            sc.sphere(rp + cn * 0.9 + rd * 0.13, 0.17, GOLD_LT, k=0.04)
            if i % 2 == 0:
                sc.sphere(rp + rd * 0.18, 0.17, (RUBY, SAPPH)[(i // 2) % 2], k=0.03, sharp=1.0)

    # ---- the low hand at its side, a silver goblet half swallowed by the fist
    hL = J["hdL"]
    sc.ellipsoid(hL, (1.45, 1.35, 1.5), GOLD, k=0.5, noise=(0.1, 2.5, 0))
    g = unit((0.3, -0.45, 1))
    gu, gv = perp_frame(g)
    bowl = hL + g * 2.9
    sc.capsule(hL + g * 0.2, bowl - g * 0.8, 0.32, 0.28, SILVER, k=0.08)  # stem, its foot already in the gold
    sc.sphere(hL + g * 1.6, 0.42, SILVER, k=0.06)  # knop
    sc.ellipsoid(bowl, (1.25, 1.25, 1.05), SILVER, axes=(gu, gv), shell=0.3, clip=(g, bowl + g * 0.35), k=0.1)
    sc.torus(bowl + g * 0.35, g, 1.2, 0.13, colour=SILVER, k=0.05)  # lip
    for i in range(4):
        a = i * np.pi / 2 + 0.4
        sc.sphere(bowl + (np.cos(a) * gu + np.sin(a) * gv) * 1.3 - g * 0.15, 0.2, (RUBY, SAPPH)[i % 2], k=0.03,
                  sharp=1.0)
    sc.chain([hL + g * 1.0 + gu * 0.95, hL + g * 1.7 + gu * 0.5, bowl - g * 0.7 + gu * 1.0, bowl + gu * 1.25],
             [0.5, 0.36, 0.32, 0.26], GOLD, k=0.2)  # gold creeping up it

    # ---- the outstretched hand, palm down, pouring itself out of its fingertips onto a hoard
    hR = J["hdR"]
    fw = unit(J["hdR"] - J["elR"])
    fs = unit(np.cross(fw, (0, 0, 1)))
    sc.ellipsoid(hR + fw * 0.3, (1.35, 1.3, 0.75), GOLD, axes=(fw, fs), k=0.5, noise=(0.08, 2.5, 0))  # flat palm
    tips = []
    for o in (-1.5, -0.5, 0.5, 1.5):  # four heavy fingers drooping from it, soft as wax
        f0 = hR + fw * 1.2 + fs * o * 0.42
        tip = f0 + fw * (1.1 - 0.15 * abs(o)) + (0, 0, -0.9)
        sc.chain([f0, f0 + fw * 0.7 + (0, 0, -0.15), tip], [0.36, 0.33, 0.32], GOLD, k=0.15)
        tips.append(tip)
    sc.capsule(hR - fs * 1.0 + fw * 0.2, hR - fs * 1.4 + fw * 1.2 + (0, 0, -0.5), 0.4, 0.34, GOLD, k=0.2)  # thumb
    top = (tips[1] + tips[2]) / 2
    pool = np.array([top[0], top[1], 3.0])
    # the pour: a thick rope of molten gold falling plumb from the two middle fingers, beading as it falls
    zs = np.linspace(top[2] + 0.1, 3.4, 14)
    pts = [np.array([top[0] + 0.1 * np.sin(z * 0.7), top[1] + 0.08 * np.cos(z * 0.6), z]) for z in zs]
    sc.chain(pts, list(np.linspace(0.62, 0.4, 11)) + [0.5, 0.7, 1.0], GOLD_LT, k=0.3, sharp=0.85)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):  # the splash crown where it lands
        dd = np.array([np.cos(a), np.sin(a), 0])
        sc.chain([pool + (0, 0, 0.5) + dd * 0.6, pool + (0, 0, 0.9) + dd * 1.1, pool + (0, 0, 1.2) + dd * 1.35],
                 [0.36, 0.3, 0.34], GOLD_LT, k=0.12)
    for t in (tips[0], tips[3]):  # thinner drips off the outer fingers
        sc.chain([t, t + (0, 0, -0.7), t + (0, 0, -1.2)], [0.32, 0.3, 0.38], GOLD_LT, k=0.15)
    sc.torus(pool + (0, 0, 0.45), (0, 0, 1), 0.75, 0.22, colour=GOLD_LT, k=0.2)  # where it lands, a thick ripple
    with sc.part("base"):
        sc.ellipsoid(pool, (1.6, 1.4, 0.42), GOLD_LT, k=0.3, sharp=0.9)
        for _ in range(26):  # the hoard: coins of every metal, heaped and scattered
            a = rng.uniform(0, 2 * np.pi); r_ = rng.uniform(1.6, 4.0)
            c = pool + (r_ * np.cos(a) * 0.9, r_ * np.sin(a) * 0.7 + 1.2, 0.0)
            if np.hypot(c[0], c[1]) > 9.3:
                continue
            gz = 2.6 + 0.62 * np.sqrt(max(0.0, 1 - (np.hypot(c[0], c[1]) / 10.2) ** 2)) + 0.12
            n = unit((rng.normal() * 0.25, rng.normal() * 0.25, 1))
            coin(np.array([c[0], c[1], gz]), n, rng.uniform(0.5, 0.62),
                 (GOLD_LT, GOLD, SILVER, COPPER, GOLD_LT)[rng.integers(5)])

    # ---- coins it has swallowed, crusted over its back, shoulders and belly, half sunk
    for _ in range(34):
        o = np.asarray((J["chest"], J["shR"], J["shL"], J["waist"], J["chest"] + (0, 1.0, 0), J["elR"])[rng.integers(6)])
        d = unit(rng.normal(size=3) * (1, 1, 0.6) + (0, 0.7, 0.3))
        q = sc.surface(o + d * 5, -d, reach=6)
        if q is None or q[2] < 6.0 or np.linalg.norm(q - hd) < 2.4 or d[1] < -0.25:  # not on the polished front
            continue
        coin(q - d * 0.04, unit(d + rng.normal(size=3) * 0.35), rng.uniform(0.5, 0.65),
             (GOLD_LT, SILVER, COPPER, GOLD_LT, SILVER)[rng.integers(5)])
    # the chest: polished smooth and dented, as if hammered
    sc.ellipsoid(J["chest"] + (0, -1.7, 0.5), (2.3, 1.0, 1.9), GOLD_LT, k=0.7, sharp=0.8)
    for _ in range(22):
        q = sc.surface(J["chest"] + (rng.uniform(-2.0, 2.0), -6, rng.uniform(-1.4, 2.0)), (0, 1, 0), reach=8)
        if q is not None:
            r_ = rng.uniform(0.38, 0.52)
            sc.sphere(q + (0, -r_ + 0.1, 0), r_, None, op="s", k=0.15)
    # wire gold: crinkled threads growing out of the quartz
    for start in ((-3.6, 2.4, 7), (2.8, -2.6, 7)):
        q = sc.surface(start, (0, 0, -1), reach=4)
        if q is None:
            continue
        pts, dd = [q - (0, 0, 0.1)], unit((rng.normal(), rng.normal(), 1.4))
        for _ in range(7):
            dd = unit(dd + rng.normal(size=3) * 0.7 + (0, 0, 0.25))
            pts.append(pts[-1] + dd * 0.38)
        sc.chain(pts, [0.32] * len(pts), GOLD_LT, k=0.08, sharp=0.9)
    return _beast_fig({"head": hd})


def prism(sc, p, d, L, w, colour, rng=None, flat=0.85, tip=1.8, spin=None, mat=None, k=0.06):
    """A faceted crystal point: a square prism from p along d, its free end cut by two planes to a sharp point at
    one corner (an off-centre termination, as real points grow). w is the half-width."""
    p, d = np.asarray(p, float), unit(d)
    u0, v0 = perp_frame(d)
    a = rng.uniform(0, 2 * np.pi) if spin is None else spin
    u = np.cos(a) * u0 + np.sin(a) * v0
    v = np.cross(d, u)
    w2 = w * flat
    T = min(tip * w, L * 0.6)
    apex = p + d * L - u * w - v * w2
    sc.box(p + d * L / 2, (w, w2, L / 2), 0.03, colour, axes=(u, v), k=k, sharp=0.97, mat=mat,
           clip=(unit(u + d * (2 * w / T)), apex), clip2=(unit(v + d * (2 * w2 / T)), apex), clipk=0.02)


def crystal_elemental(sc):
    """A geode come to life: its chest a broken stone nodule, a grey rind round banded agate, cracked wide open on a
    hollow lined with amethyst points. Its body grows as amethyst crystal, straight faceted prisms bundled into a trunk
    and limbs, clusters bursting from the shoulders and elbows, the low fist a claw of points and the raised one a
    cluster, clear quartz among them. A cut gem of a head with dark slit eyes. It stands on the broken rind it hatched
    from. No glow: it is stone."""
    AME_DK, AME, AME_LT, AME_PALE, ROSE = "#3c1c5e", "#673a9a", "#9a70cc", "#cdb6ea", "#d8a8c0"
    QUARTZ, RIND, RIND_DK, BAND, BAND_DK, HOLLOW = "#e8ecf6", "#7c7064", "#544a42", "#e2e6ea", "#a4acb8", "#160c1e"
    std_material(sc)
    sc.material("gloss", AME_DK, AME, AME_LT, AME_PALE, ROSE)
    sc.material("clear", QUARTZ)
    sc.material("satin", BAND, BAND_DK)
    base(sc, ground="#4a4650", rock="#38343e", grass="#5a5662", rocks=[(7, -4.5, 1.3, 1.0, 0.5)])
    rng = np.random.default_rng(31)
    # half out of the ground and down on one knee: the right leg broken free with the knee up and the forearm
    # resting on it, the left arm one long crystal stabbed down into the earth, points growing up round the wound
    J = rig(root=(0, 1.4, 3.2), waist=(0.2, 0.8, 7.6), chest=(0.9, -1.8, 11.2), head=(1.6, -4.0, 15.0),
            elL=(6.0, -2.4, 8.8), hdL=(5.4, -4.4, 6.0), elR=(-3.7, -3.9, 8.2), hdR=(-2.8, -7.2, 9.6), yaw=15,
            roll=18, span=3.6, neck=0.5)
    hd = J["head"]
    AMES = (AME_DK, AME, AME, AME_LT)
    tk = np.linalg.norm(J["chest"] - J["root"]) / 13.6  # the trunk's length against the old standing one
    td = unit(J["chest"] - J["root"])

    def cluster(c, d0, n, L0, w0, spread=0.45, cols=AMES, quartz=0.0):
        c, d0 = np.asarray(c, float), unit(d0)
        for i in range(n):
            d = unit(d0 + rng.normal(size=3) * spread)
            L_ = L0 * rng.uniform(0.7, 1.25)
            w_ = max(0.32, w0 * rng.uniform(0.75, 1.15))
            col = QUARTZ if rng.random() < quartz else cols[rng.integers(len(cols))]
            prism(sc, c - d * 0.5, d, L_, w_, col, rng)

    # ---- the trunk: great prisms rising out of a stony matrix into the bottom of the geode
    sc.ellipsoid(J["root"] + (0, 0, 0.3), (4.2, 3.8, 1.6), RIND_DK, k=0.5, noise=(0.1, 2.4, 0))  # still half in it
    prism(sc, J["root"] + (0, 0, -0.4), td, 11.0 * tk, 1.55, AME, spin=0.3)
    for i in range(6):
        a = i * 2 * np.pi / 6 + 0.4
        o = np.array([np.cos(a), np.sin(a), 0])
        prism(sc, J["root"] + o * 1.3 + (0, 0, -0.3), o * 0.18 + td, rng.uniform(6.5, 9.0) * tk,
              rng.uniform(0.85, 1.1), (AME_DK, AME, AME_LT)[i % 3], rng)
    for i in range(7):  # shorter points flaring out at its foot
        a = i * 2 * np.pi / 7 + 0.1
        o = np.array([np.cos(a), np.sin(a), 0])
        prism(sc, J["root"] + o * 2.2 + (0, 0, -0.2), o * 0.8 + (0, 0, 1), rng.uniform(2.0, 3.4),
              rng.uniform(0.45, 0.65), (AME, AME_LT, AME_PALE, QUARTZ)[i % 4], rng)

    # ---- the chest: great prisms crossing up from the waist through the shoulders, round a dark core
    C = J["chest"]
    sc.box(C + (0, 0.6, -1.0), (2.1, 1.6, 3.2), 0.1, AME_DK, axes=((1, 0.1, 0), (-0.1, 1, 0)), k=0.3)
    for s_, sh in ((-1, J["shR"]), (1, J["shL"])):
        a0 = J["waist"] + (s_ * 0.5, 0.3, 0.6)
        tip = sh + (s_ * 0.9, 0.5, 2.2)
        prism(sc, a0, tip - a0, np.linalg.norm(tip - a0), 1.3, (AME, AME_LT)[s_ > 0], rng)
        sc.sphere(sh, 1.15, AME_DK, k=0.3)
    sp0 = J["waist"] + (0, 0.3, 0)
    prism(sc, sp0, hd - (0, 0, 0.8) - sp0, np.linalg.norm(hd - (0, 0, 0.8) - sp0) - 0.8, 1.2, AME_DK,
          spin=0.8)  # the spine, up through the neck
    cluster(C + (0, 1.6, 0.4), (0, 1, 0.9), 4, 3.6, 0.72, spread=0.35, quartz=0.25)  # bursting from the back
    cluster(C + (-1.2, 1.4, -2.0), (-0.5, 1, 0.3), 3, 2.6, 0.6, spread=0.3)
    # ---- the geode: a stone nodule set in its chest, broken open on a hollow of points
    G = C + (0.7, -1.4, -0.7)
    R = np.array([1.95, 1.55, 2.25])
    no = unit((0.2, -1, 0.12))
    cut = G + no * 0.45
    sc.ellipsoid(G, R - 0.55, None, op="s", k=0.1)  # the hollow, cut back into the crystal behind it
    sc.ellipsoid(G, R, RIND, shell=0.4, clip=(no, cut), clipk=0.04, k=0.2, sharp=0.95, noise=(0.1, 3.5, 0))
    sc.ellipsoid(G, R - 0.45, BAND, shell=0.1, clip=(no, cut), clipk=0.03, k=0.03, sharp=0.97)
    sc.ellipsoid(G, R - 0.68, BAND_DK, shell=0.1, clip=(no, cut), clipk=0.03, k=0.03, sharp=0.97)
    sc.ellipsoid(G, R - 0.88, AME_DK, shell=0.12, clip=(no, cut), clipk=0.03, k=0.03, sharp=0.97)
    u_, v_ = perp_frame(no)
    for i in range(6):  # bites out of the rim, so it reads broken, not sawn
        a = i * 2 * np.pi / 6 + rng.uniform(-0.3, 0.3)
        rr = np.cos(a) * u_ + np.sin(a) * v_
        rim = sc.surface(cut + rr * 4.0 + no * 0.05, -rr, reach=4)
        if rim is None or np.linalg.norm(rim - cut) > 2.6:
            continue
        ax = unit(rng.normal(size=3))
        sc.box(rim + no * 0.2, (rng.uniform(0.35, 0.6), rng.uniform(0.3, 0.5), 0.45), 0.03, None,
               axes=(ax, unit(np.cross(ax, rng.normal(size=3)))), op="s", k=0.04)
    Ri = R - 0.95
    for _ in range(40):  # the druse: points on the inner wall, all reaching in toward the opening
        dd = unit(rng.normal(size=3))
        if dd.dot(no) > 0.2:
            continue
        P = G + dd / np.linalg.norm(dd / Ri)
        prism(sc, P + dd * 0.15, unit(-dd + no * 1.1), rng.uniform(0.8, 1.3), rng.uniform(0.3, 0.38),
              (AME, AME_LT, AME_PALE, AME)[rng.integers(4)], rng, k=0.03)

    # ---- the limbs: bundled prisms along each bone round a dark core
    for sh, el, hd_ in ((J["shR"], J["elR"], J["hdR"]), (J["shL"], J["elL"], J["hdL"])):
        for a, b, r_ in ((sh, el, 1.35), (el, hd_, 1.15)):
            d = unit(b - a)
            L = np.linalg.norm(b - a)
            u, v = perp_frame(d)
            sc.box((a + b) / 2, (r_ * 0.55, r_ * 0.5, L / 2 + 0.3), 0.05, AME_DK, axes=(u, v), k=0.1)
            for j in range(3):
                ph = j * 2 * np.pi / 3 + rng.uniform(0, 1)
                o = (np.cos(ph) * u + np.sin(ph) * v) * r_ * 0.45
                prism(sc, a + o - d * 0.3, unit(d + o * 0.05), L + 0.4, r_ * 0.52, AMES[rng.integers(4)], rng)
        sc.sphere(el, 1.0, AME_DK, k=0.3)
    cluster(J["shR"] + (-0.3, 0.4, 0.8), (-0.6, 0.3, 1), 6, 3.0, 0.62, quartz=0.3)
    cluster(J["shL"] + (0.4, 0.5, 0.7), (0.6, 0.4, 1), 5, 2.6, 0.55, quartz=0.3)
    cluster(J["elR"] + (0, 0.3, 0.3), (-0.6, 0.6, 0.4), 3, 1.8, 0.45)
    cluster(J["elL"] + (0.3, 0.3, 0), (0.7, 0.5, -0.2), 3, 1.6, 0.42)
    # the stabbing arm: the forearm runs on into one great point driven down through the hand into the earth, and
    # points have grown up round where it went in
    fd = unit(J["hdL"] - J["elL"])
    sc.box(J["hdL"], (1.0, 0.95, 1.05), 0.1, AME_DK, axes=(fd, perp_frame(fd)[0]), k=0.3)
    prism(sc, J["elL"], fd, (J["elL"][2] - 2.4) / -fd[2], 0.8, AME_LT, spin=0.5)
    cluster(J["hdL"] + fd * 0.4, (0.6, -0.2, 0.7), 3, 1.4, 0.38, spread=0.4, cols=(AME, AME_LT, AME_PALE))
    hit = J["elL"] + fd * ((J["elL"][2] - 3.1) / -fd[2])
    cluster(hit, (0, 0, 1), 7, 2.0, 0.45, spread=0.6, cols=(AME, AME_LT, AME_PALE), quartz=0.3)
    # the right leg, broken free of the ground: knee up, foot planted, bundled prisms like the arms
    hip, knee, foot = J["root"] + (-1.7, -0.6, 1.6), np.array([-3.3, -4.0, 6.4]), np.array([-3.5, -5.6, 3.2])
    for a, b, r_ in ((hip, knee, 1.4), (knee, foot, 1.2)):
        d = unit(b - a)
        L = np.linalg.norm(b - a)
        u, v = perp_frame(d)
        sc.box((a + b) / 2, (r_ * 0.55, r_ * 0.5, L / 2 + 0.3), 0.05, AME_DK, axes=(u, v), k=0.1)
        for j in range(3):
            ph = j * 2 * np.pi / 3 + rng.uniform(0, 1)
            o = (np.cos(ph) * u + np.sin(ph) * v) * r_ * 0.45
            prism(sc, a + o - d * 0.3, unit(d + o * 0.05), L + 0.4, r_ * 0.52, AMES[rng.integers(4)], rng)
    sc.sphere(knee, 1.1, AME_DK, k=0.3)
    cluster(knee + (-0.2, -0.3, 0.3), (-0.3, -1, 0.6), 3, 1.6, 0.4)
    sc.box(foot + (0, -0.6, -0.2), (1.0, 1.5, 0.55), 0.1, AME_DK, k=0.2)  # the foot, a flat block
    # the right hand, its forearm resting on the knee: a cluster thrust forward
    sc.box(J["hdR"], (0.95, 0.9, 1.0), 0.1, AME_DK, axes=(unit(J["hdR"] - J["elR"]), (1, 0, 0)), k=0.3)
    cluster(J["hdR"] + (0, -0.2, 0.3), (-0.2, -0.8, 0.6), 5, 2.2, 0.45, spread=0.4, quartz=0.35)

    # ---- the head: a cut gem set edge-on, flat facets and a pointed crown, angry slits cut in the two front faces
    hc = hd + (0, 0.15, 0.05)
    nk = J["neck"] + (0, 0.2, -0.6)
    sc.box((nk + hc) / 2, (1.0, 0.95, np.linalg.norm(hc - nk) / 2), 0.05, AME_DK,
           axes=perp_frame(unit(hc - nk)), k=0.2)  # the neck
    hw = 1.05  # a double-terminated crystal: a short square prism, a pyramid above it and one sunk into the neck
    sc.box(hc, (hw, hw, 0.62), 0.03, AME, axes=((1, 1, 0), (-1, 1, 0)), k=0.04, sharp=0.97)
    sc.octa(hc + (0, 0, 0.6), hw * np.sqrt(2), zstretch=1.05, colour=AME, k=0.04)
    sc.octa(hc - (0, 0, 0.6), hw * np.sqrt(2), zstretch=0.8, colour=AME_DK, k=0.25)
    with sc.dense(2.0), sc.detail(0.07):
        for s_ in (-1, 1):
            n_ = unit((s_, -1, 0))
            t_ = unit((-s_, -1, 0))
            e = hc + n_ * hw + t_ * 0.4 + (0, 0, 0.25)
            ax = unit(t_ - np.array([0, 0, 0.45]))
            sc.box(e, (0.42, 0.16, 0.42), 0.03, None, axes=(ax, (0, 0, 1)), op="s", k=0.03)
            sc.daub([e + n_ * 0.6 + ax * t for t in np.linspace(-0.36, 0.36, 7)], -n_, HOLLOW, width=0.26,
                    reach=1.5)  # the slit's floor and walls, dark
    cluster(hd + (0.4, 0.4, 1.0), (0.45, 0.7, 1), 5, 2.4, 0.42, spread=0.3, cols=(AME, AME_LT, AME_PALE))
    cluster(hd + (-0.6, 0.6, 0.9), (-0.3, 0.8, 0.9), 2, 1.6, 0.36, spread=0.25, cols=(AME_LT, AME_PALE))

    # ---- the base: halves of broken rind it hatched from, and small clusters of points
    with sc.part("base"):
        for (x, y, yaw) in ((5.4, -4.2, 5.6), (-6.2, -3.0, 3.6), (4.8, 5.4, 0.9)):
            c = np.array([x, y, 3.3])  # half a shell tipped on its side, the agate lining facing out
            n_ = unit((np.cos(yaw), np.sin(yaw), 0.6))
            sc.ellipsoid(c, (1.6, 1.6, 1.2), RIND, shell=0.3, clip=(n_, c - n_ * 0.2), k=0.2, noise=(0.08, 3, 0))
            sc.ellipsoid(c, (1.25, 1.25, 0.85), BAND, shell=0.1, clip=(n_, c - n_ * 0.2), k=0.05)
    for (x, y) in ((-5.8, 4.2), (6.4, 0.8)):
        cluster((x, y, 3.0), (0, 0, 1), 4, 1.7, 0.42, spread=0.5, cols=(AME, AME_LT, ROSE), quartz=0.25)
    return _beast_fig({"head": hd})


ELEMENTALS.update({"gold_elemental": gold_elemental, "crystal_elemental": crystal_elemental})
