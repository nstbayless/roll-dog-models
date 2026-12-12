"""The Cult (the order of the Ninth Eye): oxblood robes over black, bone-white masks with a painted third eye,
hoods, tarnished brass, candles everywhere. Armed with old bolt rifles, blunderbusses, wavy ritual daggers,
a sacrificial sword, censers on chains and an eye-painted tower shield. Poses lean, lunge and twist.
Shared pieces: cultist (body + robe), robe_skirt, mask, hood, rope_belt, candle; weapons kris, blunderbuss, censer,
tower_shield; ct_base with a chalk circle and candle stubs.
"""
import numpy as np

from body import Figure, base, sgn, R, L, base_part, flight_stand
from scene import unit, perp_frame, shade
from squad import place_hand, hold, KNEEL, KNEEL_DROP
from specialists import star_burst, burst, HOLY, HOLY_LT, wisp, WISPS
from characters2 import hood_up, sword
from marines import aim_dir, rot, shouldered, hip_ready, STRIDE, BRACED, LUNGE, CROUCH, THROW, muzzle_flash
from marines import cursed_blade, on_limb, CURSE, CURSE_DK, WS
import legion as lg

C = dict(ROBE="#5a1a1e", ROBE_DK="#3e1014", UNDER="#1e1719", MASK="#e2d8c4", MASK_DK="#b8aa90", BRASS="#a8843a",
         BRASS_DK="#7a5e28", WAX="#efe6c8", FLAME="#ffb040", SIGIL="#ff3a2a", ROPE="#8a7450", BOOT="#1a1414",
         CHALK="#d8d4c8", IRON="#4a4646", BLADE="#b8bcc0",
         SEAL="#8a1a1a", PARCH="#d8cba4")
SKINS = ("#e0b48e", "#8a5a3c", "#c99a72", "#5a3a26", "#f0c8a8", "#a8764e")


def materials(sc):
    lg.materials(sc)
    sc.material("metal", C["BRASS"], C["BRASS_DK"], C["IRON"], C["BLADE"])
    sc.material("glow", C["FLAME"], C["SIGIL"])
    sc.material("matte", C["ROBE"], C["ROBE_DK"], "#2a0c10")  # cloth, not plastic
    sc.material("gloss", C["MASK"], C["SEAL"])


@base_part
def ct_base(sc, seed, candles=True):
    rng = np.random.default_rng(700 + seed)
    base(sc, ground="#3a3230", rock="#4e4642", grass="#4a4a34",
         rocks=[(rng.uniform(-7, 7), rng.choice([-1, 1]) * rng.uniform(5, 8), 1.2, 1.0, 0.4)])
    a0 = rng.uniform(0, 2 * np.pi)  # an arc of chalk circle with sigil ticks
    for i in range(40):
        a = a0 + i * 0.05
        sc.point((8.0 * np.cos(a), 8.0 * np.sin(a), 3.25), C["CHALK"])
        if i % 8 == 0:
            for t in np.linspace(-0.5, 0.5, 6):
                sc.point(((8.0 + t) * np.cos(a), (8.0 + t) * np.sin(a), 3.25), C["CHALK"])
    wax = (C["WAX"], "#e8dcb0", "#d8c8a0", "#2a2224", "#cfc19a")  # mostly tallow, the odd black candle
    groups = rng.integers(2, 4) if candles else 0
    for k in range(groups):  # candles in puddles of wax: singles and clusters, stubs to tall tapers, some lit
        a = a0 + 0.5 + k * rng.uniform(0.8, 1.4)
        rr = rng.uniform(6.6, 8.2)
        p = np.array([rr * np.cos(a), rr * np.sin(a), 3.1])
        n = int(rng.integers(1, 4))
        sc.ellipsoid(p, (0.9 + 0.3 * n, 0.8 + 0.25 * n, 0.2), C["WAX"], k=0.2)
        for j in range(n):
            q = p + (np.array([np.cos(a + 2.1 * j), np.sin(a + 2.1 * j), 0]) * (0.55 if n > 1 else 0.0))
            r = rng.uniform(0.22, 0.42)
            hh = rng.uniform(0.25, 1.1)
            col = wax[int(rng.integers(0, 5))] if rng.uniform() < 0.35 else C["WAX"]
            sc.cylinder(q + (0, 0, hh), (rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), 1), r, hh, 0.08, col, k=0.1)
            if rng.uniform() < 0.6:
                sc.capsule(q + (0, 0, 2 * hh), q + (0, 0, 2 * hh + 0.6), 0.15, 0.02, C["FLAME"], k=0.05, mat="glow")


def candle_flame(sc, p, s=1.0):
    sc.capsule(p, p + (0, 0, 0.7 * s), 0.16 * s, 0.02, C["FLAME"], k=0.05, mat="glow")


def cultist(sc, seed, legs, drop=0.4, build="avg", female=False, skirt=True, robe=None, feet=None, head_at=None,
            candles=True, **kw):
    """Body on its stance in black under-robe, oxblood over-robe skirt from the waist, rope belt.
    feet: {side: ground_z} plants that foot on raised ground (a rock), {side: direction} leaves it in the air.
    head_at(f): where to put the head instead (a neck craned down to a rifle scope)."""
    materials(sc)
    ct_base(sc, seed, candles=candles)
    robe = robe or C["ROBE"]
    f = Figure(sc, SKINS[seed % len(SKINS)], build=build, female=female, drop=drop, **kw)
    f._seed = seed
    feet = feet or {}
    if head_at is not None:
        f.J["head"] = head_at(f)
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=side not in feet)
    if legs is KNEEL:
        sc.ellipsoid(np.array(legs[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), C["UNDER"], k=0.4)
    f.trousers(C["UNDER"], thick=0.26)
    if feet:
        ct_boots(sc, f, feet)
    else:
        f.boots(C["BOOT"], height=0.4)
    f.torso(chest=False)
    f.shirt(robe, thick=0.26, noise=(0.04, 5, 0))
    if skirt:
        robe_skirt(sc, f, robe)
    rope_belt(sc, f)
    return f


def ct_boots(sc, f, feet, height=0.4):
    """Boots where a foot may stand on raised ground (feet[side] = z) or hang in the air (feet[side] = toe dir)."""
    for sd in (R, L):
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        sc.capsule(an - unit(kn - an) * 0.3, an + (kn - an) * height, 0.62, 0.72, C["BOOT"], sharp=0.9, k=0.3)
        spec = feet.get(sd)
        if spec is None:
            f.foot(sd, C["BOOT"], scale=1.12)
        elif np.isscalar(spec):  # planted on ground at height spec
            s_ = 1.12 * 1.12
            fh = unit(f.J["foot" + sd] * (1, 1, 0))
            g = an[2] - spec
            sc.ellipsoid(an + fh * 0.75 * s_ - (0, 0, g - 0.5 * s_), (0.62 * s_, 1.35 * s_, 0.52 * s_), C["BOOT"],
                         axes=(np.cross(fh, (0, 0, 1)), fh), sharp=0.85, k=0.3)
            sc.sphere(an - fh * 0.25 - (0, 0, g - 0.55 * s_), 0.55 * s_, C["BOOT"], sharp=0.85, k=0.3)
        else:  # in the air: toes along spec
            fd = unit(spec)
            side_ax = unit(np.cross(fd, unit(kn - an))) if abs(np.dot(fd, unit(kn - an))) < 0.95 else perp_frame(fd)[0]
            sc.ellipsoid(an + fd * 0.9, (0.7, 1.5, 0.6), C["BOOT"], axes=(side_ax, fd), k=0.3, sharp=0.9)


def robe_skirt(sc, f, colour, hem=7.5, split=True, shift=(0.0, 0.0)):
    """Over-robe skirt whose top edge starts under the ribs, tucked inside the shirt (no ledge), following the
    torso's lean, flaring over the hips. split: cut away at the front, longer behind, like coat tails, so striding
    legs come through clean. shift: (x, y) to move the hem (not the waist), so the tails hang over a trailing leg."""
    w = f.J["pelvis"]
    tc = f.t(0, 0.15, 19.5)
    bx, by = w[0] + shift[0], w[1] + 0.3 + shift[1]
    kw = {}
    if split:
        kw["clip"] = (unit((0, -1, -0.45)), f.t(0, -1.1, 17.2))
    sc.cone(bx, by, hem - f.drop * 0.5, tc[2], 3.4, 1.6 * f.w, colour, folds=7, famp=0.45, shell=0.22, expo=0.8,
            squash=1.25, k=0.5, noise=(0.05, 4, 0), lean=(tc[0] - bx, tc[1] - by), clipk=0.15, **kw)


def rope_belt(sc, f, charms=True):
    c = f.belt(17.4, C["ROPE"], None, thick=0.28)
    sc.chain([c + (0.9, -1.4, -0.1), c + (1.1, -1.6, -1.8), c + (1.0, -1.5, -3.6)], [0.18, 0.17, 0.16], C["ROPE"],
             k=0.06)  # knotted cord end
    sc.sphere(c + (1.0, -1.5, -3.7), 0.3, C["ROPE"], k=0.05)
    if charms:
        sc.cylinder(c + (-1.6, -1.2, -0.8), (0, 1, 0), 0.45, 0.06, 0.02, C["BRASS"], k=0.03)  # eye medallion
        sc.sphere(c + (-1.6, -1.27, -0.8), 0.17, C["SIGIL"], k=0.01, mat="glow")
    return c


def mask(sc, f, kind="eye"):
    """Bone-white mask: smooth, eyeless but for two thin slits, a third eye painted red on the brow.
    kind='brass': a pierced brass face plate instead."""
    hp = f.hp
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    up = unit(hp(0, 0, 1) - f.J["head"])
    right = np.cross(fwd, up)
    col = C["MASK"] if kind == "eye" else C["BRASS"]
    with sc.dense(1.8):
        sc.ellipsoid(hp(0, -0.95, -0.1), (1.65, 1.0, 2.05), col, axes=(right, fwd), shell=0.16, k=0.1, sharp=0.97,
                     clip=(-fwd, hp(0, -0.8, 0)), clipk=0.05, mat="gloss" if kind == "eye" else "metal")
        for s in (-1, 1):
            sc.box(hp(s * 0.6, -1.95, 0.1), (0.38, 0.4, 0.05), 0.03, None, axes=(right, fwd), op="s", k=0.03)
        if kind == "eye":
            for t in np.linspace(-0.3, 0.3, 7):  # the third eye on the brow
                q = sc.surface(hp(t, -4, 1.0 + 0.12 * np.cos(t * 5)), -fwd, reach=5)
                if q is not None:
                    sc.point(q + fwd * 0.02, C["SIGIL"], mat="glow")
            q = sc.surface(hp(0, -4, 1.0), -fwd, reach=5)
            if q is not None:
                sc.sphere(q, 0.14, C["SIGIL"], k=0.01, mat="glow")
            if sc.scheme == "drowned":  # layout branch (paint only): three gill-slashes on each cheek, no tears
                with sc.tag("insignia"):
                    for s in (-1, 1):
                        for z in (-0.55, -0.9, -1.25):
                            sc.daub([hp(s * 0.55, -4, z + 0.08), hp(s * 1.2, -4, z - 0.08)], -fwd, "#0c3234",
                                    width=0.13, spacing=0.05, reach=5)
            else:
                for t in np.linspace(-0.25, 0.25, 5):  # weeping red line down from each slit
                    for s in (-1, 1):
                        q = sc.surface(hp(s * 0.6, -4, -0.3 - abs(t) * 2.4), -fwd, reach=5)
                        if q is not None:
                            sc.point(q + fwd * 0.02, "#7a1414")
            if sc.scheme == "exalted":  # layout branch (paint only): an ivory sunburst of rays round the third eye
                with sc.tag("insignia"):
                    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
                        c, s_ = np.cos(a), np.sin(a)
                        sc.daub([hp(0.3 * c, -4, 1.0 + 0.3 * s_), hp(0.75 * c, -4, 1.0 + 0.62 * s_)], -fwd,
                                "#f6f0e0", width=0.12, spacing=0.05, mat="gloss", reach=5)
        else:
            for x in np.linspace(-0.8, 0.8, 5):
                for z in (-0.6, -1.0):
                    sc.sphere(hp(x, -2.0, z), 0.12, None, op="s", k=0.02)


def hood(sc, f, colour=None):
    f.head()
    col = colour or C["ROBE"]
    hood_up(sc, f, col)
    cowl(sc, f, col)


def cowl(sc, f, colour):
    """Close the hood down onto the shoulders: cloth wrapped round the neck, front, sides and back, and a short
    collar settling over the shoulder line, so no neck shows anywhere (the mask covers the face)."""
    nk = f.J["neck"]
    sc.capsule(nk - np.array([0, 0, 0.5]), f.hp(0, 0.35, -1.2), 1.45, 1.4, colour, k=0.4, sharp=0.9,
               noise=(0.03, 5, 0))
    sc.ellipsoid(nk + rot(f, (0, 0.25, -0.75)), (2.0 * f.w, 1.75, 0.95), colour, k=0.45, sharp=0.9,
                 noise=(0.03, 5, 0))


def sleeves(sc, f, colour=None, flare=0.35):
    for sd in (R, L):
        f.sleeve(sd, colour or C["ROBE"], thick=0.24, flare=flare, to=0.9, noise=(0.04, 5, 0))


def finish(sc, f, kind="eye", colour=None, flare=0.35):
    sleeves(sc, f, colour, flare)
    hood(sc, f, colour)
    mask(sc, f, kind)
    seed = getattr(f, "_seed", 0)
    if seed % 3 != 1:
        purity_seal(sc, f, f.t(0.9 if seed % 2 else -0.9, -5, 21.2), rot(f, (0, 1, 0)), seed)
    if seed % 3 != 0:
        belt_candles(sc, f, 1 + seed % 2, seed)


def purity_seal(sc, f, start, d, seed=0):
    """Blob of red sealing wax pressed onto the robe with parchment strips hanging from it."""
    d = unit(d)
    q = sc.surface(np.asarray(start, float), d)
    if q is None:
        return
    side = unit(np.cross(d, (0, 0, 1)))
    sc.cylinder(q - d * 0.05, d, 0.45, 0.14, 0.08, C["SEAL"], k=0.06, noise=(0.03, 6, 0))
    sc.torus(q - d * 0.22, d, 0.24, 0.06, colour=shade(C["SEAL"], 0.7), k=0.02)
    rng = np.random.default_rng(seed + 5)
    for s_ in (-0.2, 0.2):
        ln = rng.uniform(0.7, 1.1)
        top = q + side * s_ - d * 0.05
        sc.box(top + np.array([0, 0, -ln]) - d * 0.05, (0.15, ln, 0.08), 0.03, C["PARCH"],
               axes=(side, np.array([0, 0, 1.0])), k=0.03)
        for z in np.arange(0.2, 2 * ln - 0.2, 0.25):  # lines of tiny script
            sc.point(top + np.array([0, 0, -z]) - d * 0.15, "#3a2a20")


def belt_candles(sc, f, n=2, seed=0):
    """Short spare candles in brass cups hung on the rope belt, unlit."""
    c = f.t(0, 0.08, 17.4)
    rw, ry = 1.95 * f.w + 0.28, 1.5
    for k, a in enumerate((np.radians(235), np.radians(305), np.radians(200))[:n]):
        p = c + np.array([rw * np.cos(a), ry * np.sin(a), 0]) * 1.08
        sc.cylinder(p + (0, 0, 0.1), (0, 0, 1), 0.36, 0.2, 0.06, C["BRASS"], k=0.05)
        hh = 0.45 + 0.15 * ((seed + k) % 3)
        sc.cylinder(p + (0, 0, 0.3 + hh), (0, 0, 1), 0.24, hh, 0.06, C["WAX"], k=0.06)
        sc.capsule(p + (0, 0, 0.3 + 2 * hh), p + (0, 0, 0.55 + 2 * hh), 0.07, 0.05, "#2a2224", k=0.02)  # unlit wick


# ---------------------------------------------------------------- weapons
def kris(sc, g, d, length=3.4):
    """Wavy ritual dagger: the blade snakes along d from a brass hilt (heroic scale about the fist)."""
    with sc.scaled(WS * 1.1, pivot=g):
        _kris(sc, g, d, length)


def scaled_gun(sc, fn, P0, d, u, **kw):
    """Draw a legion-pattern gun at heroic scale about its grip."""
    with sc.scaled(WS, pivot=P0):
        fn(sc, P0, d, u, **kw)


def _kris(sc, g, d, length=3.4):
    d = unit(d)
    w, _ = perp_frame(d)
    sc.capsule(g - d * 0.6, g + d * 0.5, 0.2, 0.18, C["BRASS_DK"], k=0.03)
    sc.box(g + d * 0.6, (0.5, 0.1, 0.12), 0.04, C["BRASS"], axes=(w, d), k=0.02)
    pts = [g + d * (0.7 + t * length) + w * 0.18 * np.sin(t * 9) * (1 - t) for t in np.linspace(0, 1, 9)]
    sc.chain(pts, list(np.linspace(0.2, 0.03, 9)), C["BLADE"], k=0.03, sharp=1.0)


def blunderbuss(sc, P0, d, u):
    """Flared-muzzle blunderbuss: dark wood stock, brass barrel, a lit slow-match wound round the wrist."""
    with sc.scaled(WS * 1.1, pivot=P0):
        _blunderbuss(sc, P0, d, u)


def _blunderbuss(sc, P0, d, u):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d)); v = np.cross(d, u)
    W = lg.C["WOOD"]
    sc.capsule(P0 - u * 0.45, P0 - d * 2.4 - u * 0.9, 0.32, 0.42, W, k=0.1)
    sc.box(P0 - d * 2.9 - u * 1.0, (0.36, 0.15, 0.62), 0.06, C["BRASS_DK"], axes=(v, d), k=0.03)
    sc.capsule(P0 + d * 0.2, P0 + d * 3.0 - u * 0.15, 0.32, 0.3, W, k=0.08)
    sc.capsule(P0 + d * 0.0 + u * 0.15, P0 + d * 4.6 + u * 0.15, 0.24, 0.3, C["BRASS"], k=0.03, sharp=1.0)
    sc.cylinder(P0 + d * 4.9 + u * 0.15, d, 0.62, 0.35, 0.08, C["BRASS"], k=0.06)           # bell muzzle
    sc.cylinder(P0 + d * 5.15 + u * 0.15, d, 0.42, 0.3, 0.02, None, op="s", k=0.02)
    sc.box(P0 - d * 0.2 + u * 0.15 + v * 0.3, (0.08, 0.4, 0.25), 0.04, C["IRON"], axes=(v, d), k=0.02)  # lock
    sc.capsule(P0 + d * 0.3 + u * 0.4 + v * 0.3, P0 + d * 0.1 + u * 0.75 + v * 0.35, 0.07, None, C["IRON"], k=0.02)


def censer(sc, hand, bottom, chains=3):
    """Brass censer swung on chains from the hand, smoke trailing behind."""
    hand, bottom = np.asarray(hand, float), np.asarray(bottom, float)
    d = unit(bottom - hand)
    u, v = perp_frame(d)
    top = bottom - d * 0.7
    for i in range(chains):
        a = i * 2 * np.pi / chains
        sc.capsule(hand, top + (u * np.cos(a) + v * np.sin(a)) * 0.5, 0.07, None, C["BRASS_DK"], k=0.02)
    sc.ellipsoid(bottom, (0.85, 0.85, 0.95), C["BRASS"], axes=(u, v), k=0.1)
    sc.cylinder(top, d, 0.6, 0.12, 0.05, C["BRASS_DK"], k=0.04)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        sc.sphere(bottom + (u * np.cos(a) + v * np.sin(a)) * 0.82, 0.18, None, op="s", k=0.02)
    sc.sphere(bottom, 0.55, C["FLAME"], k=0.05, mat="glow")
    p = bottom
    pts = [p]
    for i in range(4):  # smoke wisp trailing behind and up
        p = p + (0.4 * np.sin(i), 0.9, 0.7)
        pts.append(p)
    sc.chain(pts, [0.35, 0.5, 0.65, 0.8, 0.9], "#8a8480", k=0.3, noise=(0.12, 3, 0))


def tower_shield(sc, c, n, up=(0, 0, 1), w=2.4, h=4.4):
    """Tall iron-rimmed wooden shield with an eye painted on it, nail-studded."""
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    x = np.cross(up, n)
    sc.box(c, (w, 0.22, h), 0.2, C["ROBE_DK"], axes=(x, n), k=0.05, noise=(0.03, 5, 0))
    for s_ in (-1, 1):
        sc.capsule(c + x * s_ * w + up * h, c + x * s_ * w - up * h, 0.2, None, C["IRON"], k=0.04)
        sc.capsule(c + up * s_ * h + x * w, c + up * s_ * h - x * w, 0.2, None, C["IRON"], k=0.04)
    e = c + n * 0.24 + up * 0.8  # the eye: almond of bone-white, red iris, black pupil
    sc.ellipsoid(e, (1.5, 0.06, 0.8), C["MASK"], axes=(x, n), k=0.02)
    sc.cylinder(e + n * 0.04, n, 0.55, 0.04, 0.02, C["SIGIL"], k=0.01)
    sc.cylinder(e + n * 0.08, n, 0.22, 0.04, 0.01, "#120c0c", k=0.01)
    for s_ in (-1, 1):  # tears of red running down
        sc.capsule(e + x * s_ * 0.6 - up * 0.6 + n * 0.02, e + x * s_ * 0.7 - up * 3.2 + n * 0.02, 0.1, 0.05,
                   "#7a1414", k=0.02)
    for i in range(10):
        a = i / 10
        for s_ in (-1, 1):
            sc.sphere(c + x * s_ * (w - 0.45) + up * (h - 0.5 - a * (2 * h - 1.0)) + n * 0.25, 0.1, C["IRON"], k=0.01)


# ---------------------------------------------------------------- the cult
def ct_acolyte(sc):
    """Rushing in, ritual kris raised overhead in the right hand, a candle guttering in the left."""
    f = cultist(sc, 1, LUNGE, drop=1.6, lean=0.2, twist=0.3, head_tilt=0.1)
    place_hand(f, R, f.J["shoulderR"] + np.array([0.2, -0.8, 4.6]), (0.1, -0.4, 1), (1, 0, 0), "grip",
               pole=(-1, 0.4, -0.5))
    kris(sc, f.J["gripR"], unit((0.1, -0.6, 1)))
    place_hand(f, L, f.J["shoulderL"] + np.array([1.2, -4.2, -1.2]), (0, -1, 0.3), (0, 0, 1), "grip",
               pole=(1, 0.3, -0.8))
    g = f.J["gripL"]
    sc.cylinder(g + (0, 0, 0.9), (0, 0, 1), 0.32, 0.9, 0.08, C["WAX"], k=0.08)
    sc.ellipsoid(g + (0, 0, 0.15), (0.75, 0.75, 0.15), C["BRASS"], k=0.05)
    candle_flame(sc, g + (0, 0, 1.85))
    finish(sc, f)
    return f


def ct_rifle(sc):
    """Firing an old bolt rifle from a wide brace, the robe swinging, twisted into the shot."""
    f = cultist(sc, 2, BRACED, drop=0.8, lean=0.1, twist=-0.6, head_tilt=0.12)
    P0, d, u = shouldered(f, ws=WS)
    hold(f, P0, d, u, fore=2.9 * WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    scaled_gun(sc, lg.rifle, P0, d, u, bayonet=True)
    muzzle_flash(sc, P0 + d * 7.6 * WS, d, 2)
    finish(sc, f)
    return f


def ct_kneeling(sc):
    f = cultist(sc, 3, KNEEL, drop=KNEEL_DROP, lean=0.12, twist=-0.55, head_tilt=0.12, female=True, skirt=False)
    P0, d, u = shouldered(f, ws=WS)
    hold(f, P0, d, u, fore=2.7 * WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    scaled_gun(sc, lg.rifle, P0, d, u)
    finish(sc, f)
    return f


def ct_marksman(sc):
    """Crouched low with a scoped rifle, robe pooled round the boots."""
    f = cultist(sc, 4, CROUCH, drop=3.2, lean=0.32, twist=-0.65, head_tilt=0.2, skirt=False)
    P0, d, u = shouldered(f, pitch=-0.04, ws=WS)
    hold(f, P0, d, u, fore=3.0 * WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    scaled_gun(sc, lg.rifle, P0, d, u, scope=True)
    finish(sc, f, kind="brass")
    return f


def ct_gunner(sc):
    f = cultist(sc, 5, BRACED, drop=0.6, lean=-0.08, twist=-0.55, build="heavy")
    P0, d, u = hip_ready(f, pitch=0.05, yaw=0.3)
    P0 = P0 + rot(f, (-3.0, -1.2, 0.6))  # held well out and yawed so the stock trails off the hip, clear of the robe
    hold(f, P0, d, u, fore=3.0 * WS, poleR=(-1, 0.6, -0.6), poleL=(0.6, 0.2, -1))
    scaled_gun(sc, lg.lmg, P0, d, u)
    muzzle_flash(sc, P0 + d * 5.6 * WS, d, 5)
    finish(sc, f, flare=0.2)
    return f


def ct_censer(sc):
    """Grenadier of the cult: a burning censer whirled overhead on its chains, about to be let fly."""
    f = cultist(sc, 6, THROW, drop=1.0, lean=-0.1, twist=-0.7, head_turn=0.6)
    hand = f.J["shoulderR"] + np.array([0.4, 1.8, 4.4])
    place_hand(f, R, hand, (0, 0.2, 1), (1, 0, 0), "fist", pole=(-0.6, 1, -0.6))
    place_hand(f, L, f.J["shoulderL"] + np.array([-0.6, -5.6, 1.4]), (-0.1, -1, 0.15), (0, 0, -1), "open",
               pole=(1, 0, -1))
    censer(sc, f.J["gripR"], f.J["gripR"] + np.array([1.6, 2.8, 0.8]))
    finish(sc, f)
    return f


def ct_priest(sc):
    """High priest: tall brass mitre-crown, staff topped by an eye in a ring of candles, hand raised to curse."""
    f = cultist(sc, 7, STRIDE, drop=0.6, lean=0.05, twist=-0.2, head_tilt=-0.1, build="avg")
    stf = f.J["shoulderR"] + np.array([-1.6, -2.6, -2.0])
    place_hand(f, R, stf, (0, 0, 1), (1, 0, 0), "grip", pole=(-1, 0.4, -0.6))
    lh = f.J["shoulderL"] + np.array([1.5, -4.4, 2.6])
    grip_on(f, L, lh, rot(f, (1, 0, 0)), (0, 0.3, -1), pole=(1, 0.2, -0.6))
    g = f.J["gripR"]
    top = np.array([g[0], g[1], 33.0])
    sc.capsule(np.array([g[0], g[1], 3.3]), top, 0.26, 0.22, lg.C["WOOD"], k=0.05)
    sc.torus(top + (0, 0, 1.3), (0, 1, 0.1), 1.4, 0.14, colour=C["BRASS"], k=0.05)
    sc.sphere(top + (0, 0, 1.3), 0.6, C["MASK"], k=0.05)
    sc.sphere(top + (0, -0.42, 1.3), 0.3, C["SIGIL"], k=0.02, mat="glow")
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        p = top + (0, 0, 1.3) + np.array([1.4 * np.cos(a), 0, 1.4 * np.sin(a)])
        sc.cylinder(p + (0, 0, 0.35), (0, 0, 1), 0.16, 0.3, 0.05, C["WAX"], k=0.05)
        candle_flame(sc, p + (0, 0, 0.7), 0.7)
    sc.material("glow", HOLY, HOLY_LT)
    lantern(sc, f, f.J["gripL"], rot(f, (1, 0, 0)))
    finish(sc, f, colour="#2a0c10", flare=0.5)
    hp = f.hp
    with sc.dense(1.6):  # the mitre-crown, rising through the hood
        sc.cone(hp(0, 0.1, 1.5)[0], hp(0, 0.1, 1.5)[1], hp(0, 0, 1.0)[2], hp(0, 0, 4.6)[2], 1.6, 0.5, C["BRASS"],
                folds=8, famp=0.15, expo=0.9, k=0.2)
        sc.sphere(hp(0, -0.55, 3.0), 0.3, C["SIGIL"], k=0.02, mat="glow")
    sc.ellipsoid(f.t(0, 0.4, 22.0), (3.6, 2.4, 2.2), "#2a0c10", shell=0.2, k=0.4, noise=(0.04, 5, 0),
                 clip=((0, 0, -1), f.t(0, 0, 20.4)), clipk=0.2)  # mantle
    for s in (-1, 1):  # stole with eye sigils
        sc.box(f.t(s * 0.9, -1.9, 16.0), (0.45, 0.12, 4.6), 0.08, C["BRASS_DK"], axes=((1, 0, 0), (0, 1, 0.12)), k=0.15)
    # a golden halo ring behind the mitre radiating light, on a brass rod from the mantle
    n = unit(rot(f, (0, 1, 0.12)))
    hc = f.hp(0, 1.9, 1.4)
    sc.capsule(f.t(0, 2.1, 22.4), hc, 0.2, 0.16, C["BRASS_DK"], k=0.05)
    sc.torus(hc, n, 3.0, 0.2, colour=HOLY, k=0.04, mat="glow")
    u_, v_ = perp_frame(n)
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        sc.capsule(hc, hc + (u_ * np.cos(a) + v_ * np.sin(a)) * 3.0, 0.11, None, HOLY_LT, k=0.03, mat="glow")
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 18, endpoint=False)):  # rays radiating off the ring
        dr = u_ * np.cos(a) + v_ * np.sin(a)
        sc.capsule(hc + dr * 2.95, hc + dr * (4.6 if i % 2 == 0 else 3.9), 0.14, 0.06, HOLY, k=0.04, mat="glow")
    # candles all over him: on the shoulders of the mantle, on the belt, and crowded round his feet
    for sd in (R, L):
        p = f.J["shoulder" + sd] + rot(f, (sgn(sd) * 0.2, 0.4, 0))
        q = sc.surface(p + np.array([0, 0, 3.0]), (0, 0, -1), reach=5)
        if q is not None:
            for j, (dx, hh) in enumerate(((0.0, 0.55), (0.55, 0.35))):
                b = q + rot(f, (sgn(sd) * dx, 0.3 * j, -0.15))
                sc.cylinder(b + (0, 0, hh), (0, 0, 1), 0.22, hh, 0.05, C["WAX"], k=0.08)
                candle_flame(sc, b + (0, 0, 2 * hh), 0.75)
            sc.capsule(q + rot(f, (0, -0.2, 0.1)), q + rot(f, (0, -0.5, -0.8)), 0.16, 0.12, C["WAX"], k=0.08)  # drip
    belt_candles(sc, f, 3, 7)
    with sc.part("base"):
        for a in np.linspace(0.3, 2 * np.pi + 0.3, 7, endpoint=False):
            p = np.array([6.8 * np.cos(a), 6.8 * np.sin(a), 3.1])
            hh = 0.3 + 0.35 * (1 + np.sin(a * 3))
            sc.ellipsoid(p, (0.75, 0.7, 0.18), C["WAX"], k=0.2)
            sc.cylinder(p + (0, 0, hh), (0, 0, 1), 0.3, hh, 0.08, C["WAX"], k=0.1)
            sc.capsule(p + (0, 0, 2 * hh), p + (0, 0, 2 * hh + 0.65), 0.15, 0.02, C["FLAME"], k=0.05, mat="glow")
    return f


def lantern(sc, f, h, ax, s=1.35):
    """A brass cage lantern hanging from its bail in the fist at h, a fat candle burning inside, golden faith
    rays streaming up off its crown."""
    with sc.scaled(s, pivot=h):
        ax = unit(ax)
        sc.capsule(h - ax * 0.55, h + ax * 0.55, 0.12, None, C["BRASS"], k=0.03)  # the bail bar in the fist
        cap = h - np.array([0, 0, 1.15])
        for sd in (-1, 1):
            sc.chain([h + ax * sd * 0.5, h + ax * sd * 0.75 - np.array([0, 0, 0.5]), cap + ax * sd * 0.25],
                     [0.08, 0.08, 0.08], C["BRASS"], k=0.03)
        sc.cone(cap[0], cap[1], cap[2] - 0.55, cap[2] + 0.1, 0.95, 0.2, C["BRASS_DK"], folds=6, famp=0.05, expo=1.0,
                k=0.08)
        sc.sphere(cap + np.array([0, 0, 0.15]), 0.22, C["BRASS"], k=0.04)
        bot = cap - np.array([0, 0, 2.9])
        sc.cylinder(bot, (0, 0, 1), 0.95, 0.14, 0.05, C["BRASS_DK"], k=0.04)
        sc.cylinder(bot - np.array([0, 0, 0.22]), (0, 0, 1), 0.55, 0.1, 0.04, C["BRASS"], k=0.03)
        by = np.cross((0, 0, 1.0), ax)
        for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):  # the cage
            o = (ax * np.cos(a) + by * np.sin(a)) * 0.82
            sc.capsule(bot + o, cap - np.array([0, 0, 0.45]) + o * 1.02, 0.07, None, C["BRASS"], k=0.02)
        sc.torus(bot + np.array([0, 0, 1.5]), (0, 0, 1), 0.82, 0.06, colour=C["BRASS"], k=0.02)
        sc.cylinder(bot + np.array([0, 0, 0.85]), (0, 0, 1), 0.42, 0.72, 0.08, C["WAX"], k=0.06)  # the candle
        sc.capsule(bot + np.array([0, 0, 1.4]), bot + np.array([0, 0, 1.35]) + by * 0.25, 0.1, 0.06, C["WAX"], k=0.03)
        sc.capsule(bot + np.array([0, 0, 1.6]), bot + np.array([0, 0, 2.3]), 0.24, 0.03, HOLY_LT, k=0.06, mat="glow")
    # faith rays bursting out through the cage bars from the flame at the lantern's heart; none aimed back at
    # the bearer or up into his fist
    mid = h - np.array([0, 0, 2.55 * s])
    away = np.array([*(mid - f.J["chest"])[:2], 0.0])
    away = unit(away) if np.linalg.norm(away) > 1e-6 else np.array([0, -1.0, 0])
    rng = np.random.default_rng(7)
    i = 0
    for el_deg in (-40, -12, 16):
        for az in np.linspace(0, 2 * np.pi, 9, endpoint=False) + np.radians(el_deg):
            el = np.radians(el_deg + rng.uniform(-6, 6))
            dv = np.array([np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)])
            if np.dot(dv, away) < -0.25:
                continue
            ln = (2.3 if i % 2 else 3.2) + rng.uniform(-0.3, 0.3)
            sc.capsule(mid + dv * 0.5 * s, mid + dv * (1.0 * s + ln), 0.15, 0.04, HOLY if i % 2 else HOLY_LT,
                       k=0.04, mat="glow")
            i += 1


def ct_bloodletter(sc):
    """The cult's medic: kneeling, bone saw in one hand, a bowl of something dark in the other, apron stained."""
    f = cultist(sc, 8, KNEEL, drop=KNEEL_DROP, lean=0.3, twist=0.35, head_turn=-0.3, head_tilt=0.3, female=True,
                skirt=False)
    place_hand(f, R, f.J["shoulderR"] + np.array([-0.6, -3.2, -1.0]), (0, -1, -0.1), (1, 0, 0), "grip",
               pole=(-1, 0.4, -0.6))
    g = f.J["gripR"]
    with sc.scaled(1.7, pivot=g):  # heroic: the bone saw
        sc.capsule(g - (0, 0.5, 0), g + (0, 0.4, 0), 0.2, 0.2, "#e8e0c8", k=0.03)
        sc.box(g + (0, -1.9, 0.0), (0.06, 1.4, 0.4), 0.03, C["BLADE"], axes=((1, 0, 0), (0, 1, 0)), k=0.02)
        for t in np.linspace(-1.2, 1.2, 9):
            sc.sphere(g + (0, -1.9 + t, -0.42), 0.08, C["BLADE"], k=0.01)
    place_hand(f, L, f.J["shoulderL"] + np.array([0.4, -3.4, -2.6]), (0, -1, 0), (0, 0, 1), "open", pole=(1, 0.2, -0.6))
    gl = f.J["gripL"]
    b = gl + (0, 0, 0.75)
    with sc.scaled(1.6, pivot=gl):  # heroic: the bowl
        sc.ellipsoid(gl + (0, 0, 0.5), (0.9, 0.9, 0.45), C["BRASS"], k=0.05, clip=((0, 0, 1), gl + (0, 0, 0.7)))
        sc.ellipsoid(gl + (0, 0, 0.65), (0.75, 0.75, 0.08), "#3a0a0a", k=0.02)
    finish(sc, f)
    sc.ellipsoid(f.t(0, -1.75, 18.4), (1.9, 0.4, 3.2), "#a89c88", k=0.2, sharp=0.9, noise=(0.05, 4, 0))  # apron
    for i in range(5):
        q = sc.surface(f.t(-0.8 + 0.4 * i, -5, 17.0 + 0.6 * np.sin(i * 2)), (0, 1, 0))
        if q is not None:
            sc.ellipsoid(q, (0.4, 0.1, 0.5), "#5a1210", k=0.05)
    return f


def ct_bellringer(sc):
    """Signaller: striding, swinging a great handbell high, a horn slung at the hip."""
    f = cultist(sc, 9, STRIDE, drop=0.9, lean=0.15, twist=0.3, head_turn=-0.3)
    place_hand(f, R, f.J["shoulderR"] + np.array([-1.2, -1.4, 4.0]), (0, -0.2, 1), (1, 0, 0), "grip",
               pole=(-1, 0.4, -0.5))
    g = f.J["gripR"]
    sc.capsule(g - (0, 0, 0.6), g + (0, 0, 0.6), 0.22, 0.22, lg.C["WOOD"], k=0.03)
    bc = g + np.array([0.6, -0.4, 2.2])
    sc.cone(bc[0], bc[1], bc[2] - 1.0, bc[2] + 0.7, 1.15, 0.55, C["BRASS"], folds=1, famp=0.0, expo=1.6, k=0.1,
            shell=0.15)
    sc.capsule(g + (0, 0, 0.5), bc + (0, 0, 0.7), 0.2, None, C["BRASS_DK"], k=0.05)
    sc.sphere(bc + (0.2, 0, -0.9), 0.3, C["IRON"], k=0.05)
    sc.capsule(bc + (0, 0, 0.4), bc + (0.2, 0, -0.8), 0.07, None, C["IRON"], k=0.02)
    # flintlock pistol levelled in the left hand
    pd = unit(rot(f, (0.15, -1, 0.05)))
    pg = f.J["shoulderL"] + rot(f, (0.9, -4.4, -2.6))
    grip_on(f, L, pg, unit(np.array([0, 0, -1.0]) + pd * 0.35), rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.7))
    flintlock(sc, f.J["gripL"], pd, s=2.2)  # a great horse pistol
    finish(sc, f)
    # sword sheathed on the left hip, hilt forward
    from martial import scabbard_sword  # lazy: martial imports this module
    top = f.J["hipL"] + rot(f, (1.35, -1.3, 0.9))
    scabbard_sword(sc, top, unit(rot(f, (0.2, 0.75, -0.62))), 6.6, C["UNDER"], C["BRASS"], C["ROBE_DK"],
                   chape=C["BRASS_DK"], r=0.42)
    h = f.J["hipR"] + rot(f, (-1.5, 0.9, -0.6))  # horn at the hip, behind
    sc.chain([h, h + rot(f, (-0.2, 0.8, -0.6)), h + rot(f, (-0.1, 1.4, -0.4))], [0.2, 0.3, 0.45], "#d8ccb0", k=0.1)
    return f


def flintlock(sc, g, d, s=1.45):
    """Flintlock pistol: grip in the fist at g, barrel along d (heroic scale about the grip)."""
    d = unit(d)
    up = unit(np.array([0, 0, 1.0]) - d * d[2])
    with sc.scaled(s, pivot=g):
        sc.capsule(g - up * 0.55 + d * 0.25, g + up * 0.35 - d * 0.05, 0.22, 0.2, lg.C["WOOD"], k=0.05)
        sc.sphere(g - up * 0.6 + d * 0.3, 0.27, C["BRASS"], k=0.04)  # butt cap
        sc.capsule(g + up * 0.4 - d * 0.2, g + up * 0.45 + d * 2.3, 0.19, 0.16, lg.C["WOOD"], k=0.04)
        sc.capsule(g + up * 0.55 - d * 0.1, g + up * 0.58 + d * 2.7, 0.13, 0.13, C["BRASS"], k=0.03)
        sc.cylinder(g + up * 0.58 + d * 2.75, d, 0.17, 0.06, 0.02, C["BRASS_DK"], k=0.02)
        sc.box(g + up * 0.55 + d * 0.15 + np.cross(d, up) * 0.18, (0.08, 0.3, 0.18), 0.03, C["IRON"],
               axes=(np.cross(d, up), d), k=0.02)  # the lock
        sc.capsule(g + up * 0.75 - d * 0.0, g + up * 1.0 - d * 0.2, 0.07, 0.05, C["IRON"], k=0.02)  # cock


def ct_shield(sc):
    """Breacher: shouldering forward behind the eye shield, kris held low and ready around its edge."""
    f = cultist(sc, 10, LUNGE, drop=2.0, lean=0.28, twist=-0.35, head_tilt=0.25, build="heavy")
    sh = f.J["shoulderL"]
    el = sh + rot(f, (0.7, -1.6, -3.3))
    wr = el + rot(f, (-3.1, -0.45, 0.7))  # forearm across the body, parallel to the shield face
    f.arm(L, el, wr, "fist", palm=(0, 1, 0), fwd=unit(wr - el))
    n = unit(rot(f, (0.15, -1, 0.05)))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.2, -4.6, -2.2)), rot(f, (0.1, -1, 0.2)), (0, 0, -1), "grip",
               pole=(-1, 0.3, -0.6))
    kris(sc, f.J["gripR"], rot(f, (0.1, -1, 0.25)))
    finish(sc, f, flare=0.2)
    c = el + (wr - el) * 0.5 + n * 1.6 + np.array([0, 0, -0.6])  # held clear of the sleeve and the fist
    tower_shield(sc, c, n, w=3.3, h=6.2)
    for t in (0.25, 0.75):
        p = el + (wr - el) * t
        sc.capsule(p, p + n * 1.6, 0.25, None, C["ROPE"], k=0.08)
    return f


def ct_shotgun(sc):
    """Blunderbuss fired from the hip mid-lunge, the slow-match smoking."""
    f = cultist(sc, 12, LUNGE, drop=1.8, lean=0.2, twist=-0.6, head_tilt=0.15, build="muscular")
    P0, d, u = hip_ready(f, pitch=0.04)
    P0 = P0 + rot(f, (0.2, 0.0, 0.8))
    hold(f, P0, d, u, fore=2.8 * WS * 1.1, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    blunderbuss(sc, P0, d, u)
    muzzle_flash(sc, P0 + (d * 5.4 + u * 0.15) * WS * 1.1, d, 12)
    star_burst(sc, P0 + d * 6.2 * WS * 1.1, "#8a8480", count=8, r_in=0.6, r_out=1.8, rad=0.25, seed=3, min_z=-0.2)
    finish(sc, f)
    return f


def ct_zealot(sc):
    """Swordsman: a heavy curved sacrificial blade swept back two-handed for a killing cut, a pistol at the waist."""
    f = cultist(sc, 13, LUNGE, drop=1.6, lean=0.15, twist=0.55, head_turn=-0.55, build="muscular")
    d = unit(rot(f, (-0.8, 0.3, 0.75)))  # blade cocked back up and out past the right shoulder, clear of it
    g = f.J["shoulderR"] + rot(f, (-0.6, -3.4, -1.2))
    grip_on(f, R, g, d, (1, 0, 0), pole=(-1, -0.4, -0.6))
    grip_on(f, L, g - d * 1.05, d, (-1, 0, 0), pole=(1, -0.6, -0.8))
    sc.capsule(g - d * 1.7, g - d * 0.6, 0.19, 0.17, C["ROBE_DK"], k=0.04, noise=(0.02, 12, 2))  # long two-hand grip
    sc.sphere(g - d * 1.8, 0.26, C["BRASS"], k=0.04)
    sword(sc, g, d, length=8.0, width=0.5, blade=C["BLADE"], hilt=C["BRASS"], grip=C["ROBE_DK"], curved=0.6)
    finish(sc, f, flare=0.2)
    h = f.J["hipR"] + np.array([-1.7, -0.6, -0.4])  # flintlock pistol tucked in the rope belt
    sc.capsule(h + (0, 0, 0.8), h + (0, -0.4, -0.6), 0.22, 0.25, lg.C["WOOD"], k=0.05)
    sc.capsule(h + (0, -0.4, -0.6), h + (0, -2.4, -0.7), 0.16, 0.18, C["BRASS"], k=0.03)
    return f


def ct_possessed(sc):
    """Psychic of the cult: lifted off the ground on the clear flight stand, arms flung wide, robes streaming
    down, the third eye blazing."""
    materials(sc)
    ct_base(sc, 14)
    f = Figure(sc, SKINS[2], build="slim", drop=-3.0, lean=-0.15, head_tilt=-0.4)
    for side, kn, an in ((R, (-1.3, -0.6, 9.9), (-1.2, 0.6, 5.2)), (L, (1.3, -0.2, 10.2), (1.3, 1.2, 5.6))):
        f.leg(side, np.array(kn) + (0, 0, 3.0), np.array(an) + (0, 0, 3.0), foot=(0.0, -0.4, -1), grounded=False)
    f.trousers(C["UNDER"], thick=0.26)
    ct_boots(sc, f, {R: (0.0, -0.4, -1), L: (0.0, -0.4, -1)})  # boots on the dangling feet
    f.torso(chest=False)
    f.shirt(C["ROBE"], thick=0.26, noise=(0.04, 5, 0))
    rope_belt(sc, f, charms=False)
    robe_skirt(sc, f, C["ROBE"], hem=4.7, split=False)
    for sd in (R, L):
        x = sgn(sd)
        place_hand(f, sd, f.J["shoulder" + sd] + np.array([x * 5.4, -1.0, 2.6]), (x, -0.2, 0.3), (0, -1, 0.3), "open",
                   pole=(x * 0.2, 0.5, -1))
        g = f.J["grip" + sd]
        burst(sc, g + (x * 0.5, -0.2, 0.2), (x, -0.3, 0.2), C["SIGIL"], count=12, r_in=0.4, r_out=3.4, rad=0.13,
              seed=14 + int(x), core_r=0.55)
        pts = []  # a smooth ribbon of red power coiling from each palm round the body down to the ground ring
        N = 48
        cx, cy = f.J["pelvis"][0], f.J["pelvis"][1] + 0.6  # centred on the ground ring
        a0 = np.arctan2(g[1] - cy, g[0] - cx)
        r0 = np.hypot(g[0] - cx, g[1] - cy)
        for t in np.linspace(0, 1, N):
            e = t * t * (3 - 2 * t)
            ang = a0 + x * 3.6 * t
            rr = r0 * (1 - e) + 3.0 * e + 0.8 * np.sin(np.pi * t) * (1 - t)
            pts.append(np.array([cx + rr * np.cos(ang), cy + rr * np.sin(ang), g[2] + (3.15 - g[2]) * e]))
        sc.chain(pts, list(np.linspace(0.28, 0.2, N)), C["SIGIL"], k=0.08, mat="glow")
    finish(sc, f, flare=0.6)
    eye = f.hp(0, -2.1, 1.0)
    sc.sphere(eye, 0.5, C["SIGIL"], k=0.05, mat="glow")
    star_burst(sc, eye, C["SIGIL"], count=24, r_in=0.4, r_out=4.2, rad=0.13, seed=4, min_z=-0.5)
    st = f.J["pelvis"] + (0, 0.6, 0)
    hem = 4.7 - f.drop * 0.5
    for k_ in range(5):  # a vortex of power pouring from the hem down onto the ring
        a0 = k_ * 2 * np.pi / 5 + 0.3
        pts = []
        for t in np.linspace(0, 1, 24):
            ang = a0 + 1.4 * t
            rr = 2.7 + 0.35 * t
            pts.append(np.array([st[0] + rr * np.cos(ang), st[1] + rr * np.sin(ang), hem + 0.6 + (3.15 - hem - 0.6) * t]))
        sc.chain(pts, list(np.linspace(0.3, 0.22, 24)), C["SIGIL"], k=0.08, mat="glow")
    rc = np.array([st[0], st[1], 3.12])  # the sigil ring burned into the ground beneath him
    sc.torus(rc, (0, 0, 1), 3.0, 0.16, colour=C["SIGIL"], k=0.04, mat="glow")
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        sc.capsule(rc + np.array([np.cos(a), np.sin(a), 0]) * 0.4, rc + np.array([np.cos(a), np.sin(a), 0]) * 3.0,
                   0.12, None, C["SIGIL"], k=0.03, mat="glow")
    return f


def ct_turret(sc):
    """The cult's gun altar: a black stone altar draped in oxblood, an old water-cooled gun bolted on top behind
    a brass eye-shield, candles crowded round, and a skull-masked effigy for a gun crew."""
    materials(sc)
    ct_base(sc, 15)
    c = np.array([0, 0.5, 5.6])
    sc.box(c, (3.4, 2.4, 2.4), 0.3, "#2a2628", k=0.2, noise=(0.05, 3, 0))            # altar block
    sc.box(c + (0, 0, 2.45), (3.8, 2.8, 0.3), 0.15, "#3a3436", k=0.1)                 # slab top
    sc.box(c + (0, -2.45, 0.6), (2.6, 0.12, 2.2), 0.1, C["ROBE"], k=0.2, noise=(0.05, 4, 0))  # altar cloth
    q = c + np.array([0, -2.6, 1.0])
    sc.cylinder(q, (0, 1, 0), 0.7, 0.05, 0.02, C["BRASS"], k=0.02)
    sc.sphere(q + (0, -0.05, 0), 0.25, C["SIGIL"], k=0.01, mat="glow")
    d = unit((-0.55, -1, 0.08))
    v = unit(np.cross(d, (0, 0, 1)))
    up = np.cross(v, d)
    m = c + np.array([0, 0, 3.6])
    sc.cylinder(m - (0, 0, 0.6), (0, 0, 1), 0.7, 0.5, 0.2, C["IRON"], k=0.1)            # pintle
    P0 = m + up * 0.7
    lg.lmg(sc, P0, d, up)
    sc.box(P0 + d * 1.6 + up * 0.4, (2.0, 0.12, 1.4), 0.1, C["BRASS"], axes=(v, d), k=0.05)  # gun shield
    sc.cylinder(P0 + d * 1.7 + up * 0.8, d, 0.5, 0.06, 0.02, C["MASK"], k=0.02)
    sc.sphere(P0 + d * 1.78 + up * 0.8, 0.22, C["SIGIL"], k=0.01, mat="glow")
    rng = np.random.default_rng(15)
    for i in range(9):  # candles crowding the slab and the base
        if i < 5:
            p = c + np.array([rng.uniform(-3.2, 3.2), rng.uniform(0.6, 2.4), 2.75])
        else:
            a = rng.uniform(0, 2 * np.pi)
            p = np.array([5.0 * np.cos(a), 5.0 * np.sin(a), 3.1])
        hgt = rng.uniform(0.5, 1.3)
        sc.cylinder(p + (0, 0, hgt / 2), (0, 0, 1), 0.3, hgt / 2, 0.08, C["WAX"], k=0.08)
        candle_flame(sc, p + (0, 0, hgt + 0.05), 0.8)
    for s in (-1, 1):  # chains binding it to the ground
        sc.chain([c + (s * 3.3, -1.0, 1.0), c + (s * 4.6, -1.4, -1.0), np.array([s * 5.4, -1.0, 3.1])],
                 [0.2] * 3, C["IRON"], k=0.05)
    return None


# ---------------------------------------------------------------- second wave
def head_axes(f):
    """Unit right (+x head), back (+y head) and up vectors of the posed head."""
    H = f.J["head"]
    return unit(f.hp(1, 0, 0) - H), unit(f.hp(0, 1, 0) - H), unit(f.hp(0, 0, 1) - H)


def rock(sc, c, r, top):
    """A boulder, its top sliced flat enough to stand or sit on. It shapes the profile, so it belongs to the
    figure part (and its impostor), not the base."""
    with sc.part("figure"):
        sc.ellipsoid(c, r, "#4e4642", k=0.4, noise=(0.25, 1.2, 0), clip=((0, 0, 1), (0, 0, top)), clipk=0.4)


def long_rifle(sc, P0, d, u, scope=True):
    """Long-barrelled bolt rifle: the old rifle with a barrel extension, brass muzzle brake and a brass scope."""
    lg.rifle(sc, P0, d, u)
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d)); v = np.cross(d, u)
    sc.capsule(P0 + d * 8.3, P0 + d * 11.8, 0.14, 0.13, C["IRON"], k=0.03, sharp=1.0)
    sc.cylinder(P0 + d * 11.9, d, 0.22, 0.35, 0.05, C["BRASS"], k=0.03)
    for t in (11.7, 12.0):
        sc.box(P0 + d * t, (0.24, 0.05, 0.08), 0.02, None, axes=(v, d), op="s", k=0.01)
    if scope:
        a, b = P0 + u * 0.78 - d * 0.9, P0 + u * 0.78 + d * 3.4
        sc.capsule(a, b, 0.22, None, C["BRASS"], k=0.03, sharp=1.0)
        sc.cylinder(a - d * 0.05, d, 0.3, 0.3, 0.06, C["BRASS_DK"], k=0.04)
        sc.cylinder(b + d * 0.3, d, 0.36, 0.45, 0.06, C["BRASS_DK"], k=0.04)
        for t in (0.1, 2.0):
            sc.capsule(P0 + u * 0.78 + d * t, P0 + u * 0.15 + d * t, 0.1, None, C["IRON"], k=0.02)
        sc.cylinder(P0 + u * 0.78 + d * 1.0 + v * 0.3, v, 0.13, 0.12, 0.03, C["BRASS_DK"], k=0.02)
        sc.point(b + d * 0.76, C["SIGIL"], mat="glow")


def rag_strips(sc, rng, root, out, n=3, length=1.8, r=0.24, cols=None):
    """Shaggy hanging rags from root, flaring along `out` and falling, never below the base top."""
    cols = cols or (C["ROBE"], C["ROBE_DK"], "#2a0c10", C["UNDER"], "#4a3a2a", C["ROPE"])
    out = np.asarray(out, float)
    for _ in range(n):
        o = unit(out + rng.normal(0, 0.45, 3))
        pts, p = [root], np.asarray(root, float)
        for i in range(3):
            p = p + o * length * 0.33 + np.array([0, 0, -length * 0.3 * (i + 1) / 2])
            p[2] = max(p[2], 3.2)
            pts.append(p.copy())
        sc.chain(pts, [r, r * 0.9, r * 0.8, r * 0.7], cols[rng.integers(len(cols))], k=0.08, noise=(0.05, 6, 1))


def ritual_axe(sc, g, s, fwd, length=5.0, kind="crescent"):
    """kind='crescent': brass-bound haft, a crescent blade with an eye pierced through it.
    kind='headsman': long haft and a broad square cleaver blade."""
    s = unit(s)
    w = unit(np.asarray(fwd, float) - s * np.dot(fwd, s))
    x = np.cross(s, w)
    sc.capsule(g - s * 1.0, g + s * length, 0.2, 0.18, lg.C["WOOD"], k=0.04, noise=(0.03, 6, 1))
    sc.sphere(g - s * 1.05, 0.26, C["BRASS"], k=0.03)
    t = g + s * (length - 0.6)
    sc.capsule(t - s * 0.7, t + s * 0.7, 0.26, None, C["BRASS_DK"], k=0.03)  # socket
    if kind == "crescent":
        c = t + w * 0.9
        sc.ellipsoid(c, (1.3, 2.0, 0.13), C["BLADE"], axes=(w, s), k=0.05, sharp=1.0, clip=(-w, t + w * 0.3))
        sc.box(t + w * 0.4, (0.4, 0.45, 0.16), 0.05, C["BLADE"], axes=(w, s), k=0.04, sharp=1.0)
        e = t + w * 1.25
        sc.cylinder(e, x, 0.26, 0.3, 0.02, None, op="s", k=0.02)  # the pierced eye
        sc.capsule(t - w * 0.2, t - w * 1.2 + s * 0.4, 0.16, 0.05, C["BLADE"], k=0.03)  # back spike
    else:
        sc.box(t + w * 1.3 - s * 0.25, (1.2, 1.35, 0.11), 0.08, C["BLADE"], axes=(w, s), k=0.04, sharp=1.0)
        sc.box(t + w * 0.4, (0.4, 0.5, 0.2), 0.06, C["IRON"], axes=(w, s), k=0.04)
        sc.cylinder(t + w * 1.5 + s * 0.6, x, 0.2, 0.3, 0.02, None, op="s", k=0.02)  # hanging hole
        for i in range(6):  # notched, bloodied edge
            q = t + w * 2.5 + s * (-1.4 + i * 0.5)
            sc.point(q + x * 0.12, "#6a1010"); sc.point(q - x * 0.12, "#6a1010")


def grip_on(f, side, g, s, n, pole=None, style="grip"):
    """Close the hand round a shaft along s at g, the palm facing roughly n."""
    s = unit(s)
    n = unit(np.asarray(n, float) - s * np.dot(n, s))
    fwd = np.cross(n, s) if side == R else np.cross(s, n)
    place_hand(f, side, g, fwd, n, style, pole=pole)


def ct_psycho(sc):
    """Psychic maniac: mid-stagger on buckling knees, the bone mask still on but blazing, electric-blue wisps
    pouring out of its eye slits; one hand clawing at the temple, the other flung out with crackling fingers;
    hood thrown back, glowing cracks running back over the shaven skull and through the mask."""
    STAGGER = (((-2.9, 0.6, 9.4), (-3.8, 2.0, 4.2), (-0.6, -1, 0.1)), ((1.3, -3.0, 9.9), (2.9, -3.4, 4.1), (0.5, -1, 0)))
    f = cultist(sc, 16, STAGGER, drop=1.6, build="slim", lean=0.3, twist=0.45, head_turn=-0.15, head_tilt=-0.3)
    rng = np.random.default_rng(16)
    hx, hy, hz = head_axes(f)
    hp = f.hp
    # right hand clawing at the temple, elbow flared out
    place_hand(f, R, hp(-1.2, -0.25, 0.55), unit(hz + hy * 0.4 - hx * 0.1), hx, "relaxed", pole=(-1, -0.4, 0.1))
    # left arm flung out, fingers splayed and crackling
    place_hand(f, L, f.J["shoulderL"] + rot(f, (4.4, -2.0, 2.4)), unit(rot(f, (1, -0.3, 0.5))), unit(rot(f, (0, -0.3, 1))),
               "open", pole=(0.6, 0.6, -1))
    sleeves(sc, f, flare=0.2)
    # the hood thrown back into a cowl behind the neck
    sc.ellipsoid(f.t(0, 1.5, 24.5), (2.1, 1.1, 1.2), C["ROBE"], k=0.4, noise=(0.04, 5, 0))
    sc.torus(f.t(0, 0.4, 24.5), (0, 0, 1), 1.55, 0.42, colour=C["ROBE"], k=0.3)
    f.head()
    mask(sc, f)
    sc.material("glow", *WISPS)
    fwd = -hy
    with sc.dense(1.6):
        # the eye slits blaze: a glowing core behind each slit, wisps boiling out of it
        for s_ in (-1, 1):
            e = hp(s_ * 0.6, -1.78, 0.1)
            sc.ellipsoid(e, (0.42, 0.22, 0.22), WISPS[3], axes=(hx, fwd), k=0.05, mat="glow")
            for i in range(5):
                dd = unit(fwd * 1.1 + hz * rng.uniform(0.1, 1.2) + hx * s_ * rng.uniform(0.1, 1.0))
                wisp(sc, e + fwd * 0.1, e + dd * rng.uniform(2.0, 3.6), WISPS[(i + (s_ > 0)) % len(WISPS)],
                     seed=160 + i + 10 * (s_ > 0), curl=0.45, r0=0.15, r1=0.11)
        # a crack through the mask from the brow down past the right slit, lit from within
        crack = [sc.surface(hp(x, -4, z), -fwd, reach=5) for x, z in ((-0.15, 1.6), (-0.35, 0.9), (-0.2, 0.45),
                                                                      (-0.55, -0.6))]
        crack = [p for p in crack if p is not None]
        if len(crack) > 2:
            sc.chain(crack, [0.1] * len(crack), None, op="s", k=0.02)
            with sc.detail(0.05):
                for a_, b_ in zip(crack[:-1], crack[1:]):
                    for t in np.linspace(0, 1, 6):
                        c_ = sc.surface(a_ + (b_ - a_) * t + fwd * 2, -fwd, reach=4)
                        if c_ is not None:
                            sc.point(c_, WISPS[2], mat="glow")
        # glowing cracks running back over the bare skull from the mask's top edge
        for k_ in range(4):
            a0 = -0.8 + k_ * 0.55
            pts = []
            for i in range(8):
                el = 0.95 + i * 0.17
                az = a0 + 0.25 * np.sin(i * 1.7 + k_)
                dirn = unit(hx * np.sin(az) * np.cos(el) * 1.0 - hy * np.cos(az) * np.cos(el) + hz * np.sin(el))
                p = sc.surface(hp(0, 0.15, 0.25) + dirn * 4, -dirn, reach=5)
                if p is not None:
                    pts.append(p)
            if len(pts) > 2:
                sc.chain([p - (p - f.J["head"]) * 0.03 for p in pts], [0.1] * len(pts), None, op="s", k=0.03)
                with sc.detail(0.05):
                    for a_, b_ in zip(pts[:-1], pts[1:]):
                        for t in np.linspace(0, 1, 5):
                            pp = a_ + (b_ - a_) * t
                            c_ = sc.surface(pp + (pp - f.J["head"]) * 0.5, f.J["head"] - pp, reach=3)
                            if c_ is not None:
                                sc.point(c_, WISPS[2], mat="glow")
    g = f.J["gripL"]
    for i in range(5):  # wisps crackling off the splayed fingers
        dd = unit(rot(f, (1, -0.4, 0.6)) + rng.normal(0, 0.5, 3))
        wisp(sc, g, g + dd * rng.uniform(1.8, 3.0), WISPS[(i + 2) % len(WISPS)], seed=180 + i, curl=0.4, r0=0.15,
             r1=0.11)
    return f


def candle_heap(sc, xy, top, seed=0):
    """A heap of old candles fused in their own melted wax, flat-topped enough to stand on: fat stumps and
    tapers stuck in at all angles round it, only a few still lit."""
    rng = np.random.default_rng(seed)
    x, y = xy
    with sc.part("figure"):  # a heap he stands on shapes the profile: figure part (impostor), not base
        c = np.array([x, y, 2.6])
        sc.ellipsoid(c, (2.6, 2.3, top - 2.4), C["WAX"], k=0.4, noise=(0.06, 2.5, 0),
                     clip=((0, 0, 1), (0, 0, top)), clipk=0.3)
        sc.ellipsoid(c + (1.4, 1.0, 0.3), (1.6, 1.4, 1.0), "#e8dcb0", k=0.5)  # spill of wax at its foot
        lit = 0
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 11, endpoint=False) + rng.uniform(0, 0.4)):
            rr = rng.uniform(1.7, 2.4)
            zz = rng.uniform(3.4, top - 0.6)
            q0 = np.array([x + rr * np.cos(a), y + rr * np.sin(a), zz + 2.0])
            q = sc.surface(q0, unit(np.array([-np.cos(a), -np.sin(a), -0.6])), reach=4.0)
            if q is None:
                continue
            tilt = unit(np.array([np.cos(a) * 0.5, np.sin(a) * 0.5, 1.0]) + rng.normal(0, 0.15, 3))
            hh = rng.uniform(0.5, 1.3)
            r = rng.uniform(0.28, 0.5)
            col = ("#efe6c8", "#e8dcb0", "#d8c8a0", "#2a2224")[int(rng.integers(0, 4)) if rng.uniform() < 0.3 else 0]
            sc.cylinder(q + tilt * (hh - 0.3), tilt, r, hh, 0.08, col, k=0.12)
            tip = q + tilt * (2 * hh - 0.3)
            if i % 4 == 1 and lit < 3:
                lit += 1
                candle_flame(sc, tip + tilt * 0.05, 0.85)
            else:
                sc.capsule(tip, tip + tilt * 0.22, 0.07, 0.05, "#2a2224", k=0.02)
            if rng.uniform() < 0.5:  # a drip running down its side
                sc.capsule(tip - tilt * 0.1 + np.array([np.cos(a), np.sin(a), 0]) * r,
                           tip - tilt * 0.9 + np.array([np.cos(a), np.sin(a), 0]) * r * 1.05, 0.12, 0.16, col, k=0.06)
        for j in range(3):  # stumps on the flat top, round the boot
            a = rng.uniform(0, 2 * np.pi)
            p = np.array([x + 1.6 * np.cos(a), y + 1.4 * np.sin(a), top])
            q = sc.surface(p + (0, 0, 3), (0, 0, -1), reach=5)
            if q is not None:
                sc.cylinder(q + (0, 0, 0.35), (0, 0, 1), 0.32, 0.4, 0.08, C["WAX"], k=0.1)
                sc.capsule(q + (0, 0, 0.75), q + (0, 0, 0.95), 0.07, 0.05, "#2a2224", k=0.02)


def ct_radio(sc):
    """Vox-caller: one boot up on a boulder, leaning on the raised knee and pointing out the target, the brass
    speaking-horn of a valve set on his back held to the hood; a tall ritual-staff antenna hung with bells."""
    UP = (((-2.2, 1.3, 9.8), (-2.6, 3.1, 4.2), (-0.4, -1, 0)), ((2.5, -4.3, 12.4), (2.8, -4.5, 7.3), (0.25, -1, 0)))
    candle_heap(sc, np.array([2.9, -4.4]), 6.15, seed=17)
    f = cultist(sc, 17, UP, drop=0.8, lean=0.3, twist=-0.35, head_turn=-0.15, head_tilt=0.05, build="muscular",
                feet={L: 6.15})
    hx, hy, hz = head_axes(f)
    hp = f.hp
    # handset: ear cup at the right side of the hood, a flared mouth-horn before the mask
    ear, mid, mouth = hp(-2.05, -0.1, -0.1), hp(-2.45, -1.3, -1.0), hp(-0.8, -2.3, -1.4)
    a = unit(mouth - ear)
    n = unit(hx - a * np.dot(hx, a))
    place_hand(f, R, mid, np.cross(a, n), n, "grip", pole=(-1, -0.2, -0.6))
    # left arm thrust out, pointing at the target
    fd = unit((1.0, -0.35, 0.3))
    place_hand(f, L, f.J["shoulderL"] + fd * 6.3, fd, (0, 0, -1), "fist", pole=(1, 0.2, -0.8))
    gL = f.J["gripL"]
    nn = np.array([0, 0, -1.0]) - fd * -fd[2]
    th_ = -np.cross(fd, unit(nn))
    base_ = gL - unit(nn) * 0.4 + th_ * 0.3
    sc.capsule(base_ - fd * 0.2, base_ + fd * 1.3, 0.14, 0.11, f.skin, k=0.05, sharp=0.97)  # pointing index finger
    finish(sc, f, flare=0.3)
    with sc.dense(1.4):
        sc.chain([ear, mid, mouth], [0.2, 0.2, 0.2], C["BRASS_DK"], k=0.06)
        sc.cylinder(ear, hx, 0.5, 0.15, 0.06, C["BRASS"], k=0.04)
        sc.cylinder(mouth + a * 0.2, a, 0.5, 0.22, 0.05, C["BRASS"], k=0.05)
        sc.cylinder(mouth + a * 0.36, a, 0.36, 0.1, 0.02, None, op="s", k=0.02)
    # the valve set: an iron-bound chest on the back
    X, Y = rot(f, (1, 0, 0)), unit(rot(f, (0, 1, 0.3)))
    U = np.cross(X, Y)
    b = f.t(0, 3.1, 20.6)
    sc.box(b, (2.0, 1.2, 2.5), 0.25, lg.C["WOOD"], axes=(X, Y), k=0.25)
    for sx in (-1, 1):
        for sz in (-1, 1):
            sc.box(b + X * sx * 1.95 + U * sz * 2.4, (0.25, 1.3, 0.25), 0.05, C["BRASS"], axes=(X, Y),
                   k=0.04)
    sc.cylinder(b + Y * 1.25 + U * 0.6, Y, 0.75, 0.08, 0.04, C["MASK"], k=0.03)  # eye dial
    sc.sphere(b + Y * 1.33 + U * 0.6, 0.25, C["SIGIL"], k=0.02, mat="glow")
    for i in range(3):  # glowing valves standing in a row on top
        p = b + X * (-1.2 + 0.8 * i) + U * 2.65
        sc.cylinder(p + (0, 0, 0.15), (0, 0, 1), 0.3, 0.2, 0.05, C["BRASS_DK"], k=0.03)
        sc.capsule(p + (0, 0, 0.4), p + (0, 0, 1.1), 0.25, 0.2, C["FLAME"], k=0.03, mat="glow")
    # a great brass horn curling up out of the chest over the left shoulder
    h0 = b + X * 1.6 + Y * 0.3 + U * 2.2
    hpts = [h0, h0 + X * 0.9 + U * 1.4, h0 + X * 1.6 + U * 2.8 - Y * 0.2, h0 + X * 1.9 + U * 3.8 - Y * 1.0]
    sc.chain(hpts, [0.35, 0.42, 0.55, 0.75], C["BRASS"], k=0.1)
    mdir = unit(hpts[3] - hpts[2])
    sc.cylinder(hpts[3] + mdir * 0.3, mdir, 1.2, 0.3, 0.1, C["BRASS"], k=0.15)
    sc.cylinder(hpts[3] + mdir * 0.5, mdir, 0.9, 0.35, 0.05, None, op="s", k=0.05)
    # the ritual-staff antenna, an eye ring and bells at its crown
    a0 = b - X * 1.5 + Y * 0.6 + U * 1.0
    top = a0 + np.array([-0.3, 0.6, 12.5])
    sc.capsule(a0, top, 0.22, 0.14, lg.C["WOOD"], k=0.05, noise=(0.03, 6, 1))
    for t in (0.35, 0.6, 0.8):
        sc.torus(a0 + (top - a0) * t, unit(top - a0), 0.24, 0.08, colour=C["BRASS"], k=0.03)
    ring = top + (0, 0, 0.9)
    sc.torus(ring, Y, 0.9, 0.13, colour=C["BRASS"], k=0.04)
    sc.sphere(ring, 0.38, C["MASK"], k=0.05)
    sc.sphere(ring - Y * 0.28, 0.2, C["SIGIL"], k=0.02, mat="glow")
    sc.capsule(top + X * -0.9 + (0, 0, -0.5), top + X * 0.9 + (0, 0, -0.5), 0.12, None, C["BRASS_DK"], k=0.04)
    for sx in (-1, 1):
        p = top + X * sx * 0.85 + (0, 0, -0.5)
        sc.capsule(p, p - (0, 0, 0.6), 0.1, None, C["BRASS_DK"], k=0.02)
        sc.cone(p[0], p[1], p[2] - 1.15, p[2] - 0.55, 0.4, 0.22, C["BRASS"], folds=1, famp=0.0, expo=1.5, k=0.06)
    # shoulder straps, and the horn's cord
    for sx in (-1, 1):
        sc.chain([b + X * sx * 1.2 + Y * -1.0 + U * 2.2, f.t(sx * 1.4, -0.6, 24.6), f.t(sx * 1.6, -1.7, 21.2)],
                 [0.2] * 3, C["ROPE"], k=0.1)
    sc.chain([ear - hy * 0.2, ear + hy * 1.2 - hz * 1.5, b - X * 1.9 + Y * -0.4 + U * 1.5], [0.12] * 3, "#1a1414",
             k=0.06)
    return f


def ct_axe(sc):
    """Axe lunatic leaping into the charge, rear boot kicked off the ground: a headsman's axe wound back high over
    the shoulder and a crescent ritual axe slashing out low in front."""
    LEAP = (((-1.9, 2.6, 10.6), (-2.1, 6.2, 8.0), (-0.2, -0.3, -1)), ((2.1, -3.6, 10.4), (2.5, -4.6, 4.2), (0.3, -1, 0)))
    f = cultist(sc, 18, LEAP, drop=0.7, lean=0.38, twist=0.5, head_turn=-0.6, head_tilt=0.1, build="muscular",
                feet={R: (0.0, 0.25, -1)})
    # right: headsman's axe cocked high behind, haft up and back
    # right: headsman's axe cocked high and out to the side, haft up and back
    sR = unit((-0.55, 0.55, 0.65))
    grip_on(f, R, f.J["shoulderR"] + np.array([-2.6, 0.8, 4.0]), sR, (1, 0.3, 0), pole=(-1, 0.3, -0.6))
    with sc.scaled(1.5, pivot=f.J["gripR"]):  # heroic, oversized axes that read at table distance
        ritual_axe(sc, f.J["gripR"], sR, (-0.3, -0.5, 0.7), length=6.4, kind="headsman")
    # left: crescent axe swung out wide and low, blade leading
    sL = unit(rot(f, (0.85, -0.3, 0.45)))
    grip_on(f, L, f.J["shoulderL"] + rot(f, (3.8, -2.6, -3.0)), sL, rot(f, (0, 1, -0.4)), pole=(1, 0.3, -0.6))
    with sc.scaled(1.55, pivot=f.J["gripL"]):
        ritual_axe(sc, f.J["gripL"], sL, rot(f, (0.1, -1, -0.2)), length=5.0, kind="crescent")
    finish(sc, f, flare=0.5)
    grin(sc, f)
    for sd in (R, L):  # rag ribbons streaming back from the sleeves
        sc.chain([f.J["elbow" + sd], f.J["elbow" + sd] + (0, 1.2, -0.4), f.J["elbow" + sd] + (0.3, 2.4, -0.2)],
                 [0.25, 0.2, 0.15], C["ROBE_DK"], k=0.1)
    return f


def grin(sc, f, ink="#2a1214"):
    """A creepy painted smile across the lower mask: a wide crescent mouth, upturned at the corners, full of
    square bone teeth left in the mask's own white (dark gaps between them, a dark line where they meet)."""
    hp = f.hp
    fwd = unit(hp(0, -1, 0) - f.J["head"])
    with sc.detail(0.05):
        for x in np.arange(-1.15, 1.151, 0.045):
            zu = -0.62 + 0.42 * x * x   # upper lip line
            zl = -1.28 + 0.55 * x * x   # lower lip line
            if zl >= zu - 0.08:
                zl = zu - 0.08
            zm = (zu + zl) / 2
            for z in np.arange(zl, zu + 0.001, 0.045):
                edge = z - zl < 0.07 or zu - z < 0.07
                mid = abs(z - zm) < 0.035
                gap = ((x + 1.2) % 0.24) < 0.06
                if not (edge or mid or gap):
                    continue
                q = sc.surface(hp(x, -4, z), -fwd, reach=5)
                if q is not None:
                    sc.point(q + fwd * 0.02, ink)
        for s_ in (-1, 1):  # little upturned ticks at the corners
            for t in np.linspace(0, 1, 6):
                x = s_ * (1.15 + 0.12 * t)
                q = sc.surface(hp(x, -4, -0.1 + 0.35 * t), -fwd, reach=5)
                if q is not None:
                    sc.point(q + fwd * 0.02, ink)


def ct_sniper(sc):
    """Sniper sitting braced on a boulder, elbows on drawn-up knees, a long brass-scoped rifle trained off
    to the right; a brass sighting lens over one eye-slit of the mask."""
    rock(sc, np.array([0.3, 1.8, 4.5]), (3.0, 2.7, 2.6), 6.9)
    SIT = (((-2.7, -4.5, 9.9), (-2.9, -5.6, 4.2), (-0.3, -1, 0)), ((2.8, -4.3, 9.9), (3.5, -4.8, 4.2), (0.35, -1, 0)))
    def cheek(f):  # head down on the stock, just behind the scope
        d = aim_dir(f.twist, -0.02)
        return f.J["shoulderR"] + rot(f, (0.45, -0.75, -0.45)) + d * 0.5 + rot(f, (0.9, 0, 0)) + (0, 0, 2.2)
    f = cultist(sc, 19, SIT, drop=8.6, lean=0.42, twist=-0.5, head_tilt=0.3, head_turn=-0.05, female=True,
                skirt=False, head_at=cheek)
    P0, d, u = shouldered(f, pitch=-0.02)
    hold(f, P0, d, u, fore=3.3, poleR=(-0.6, 0.2, -1), poleL=(0.6, 0.2, -1))
    long_rifle(sc, P0, d, u)
    finish(sc, f)
    hx, hy, hz = head_axes(f)
    q = sc.surface(f.hp(-0.6, -4, 0.1), hy, reach=5)
    if q is not None:  # brass sighting lens over the right eye slit
        sc.cylinder(q - hy * 0.2, -hy, 0.42, 0.3, 0.06, C["BRASS"], k=0.04)
        sc.cylinder(q - hy * 0.5, -hy, 0.3, 0.05, 0.02, lg.C["GLASS"], k=0.01, mat="gloss")
    # the over-robe spread over the boulder behind, and draped across the lap
    sc.ellipsoid(f.t(0, 0.6, 16.6), (2.3, 1.0, 1.2), C["ROBE"], k=0.5, noise=(0.05, 4, 0))
    for sd in (R, L):
        h, kn = f.J["hip" + sd], f.J["knee" + sd]
        sc.capsule(h + unit(kn - h) * 0.6 + (0, 0, 0.2), kn + (0, 0, 0.3), 1.1, 1.0, C["ROBE"], k=0.35,
                   noise=(0.05, 4, 0))
    return f


def ct_ghillie(sc):
    """Ghillie sniper lying prone, chest up on the elbows, buried under a ghillie suit of candle wax: a mass of
    stubby candles, some lit and some long out, standing in runs and sheets of melting wax that drip down the
    body onto the floor; the long rifle's barrel propped on a stack of fat candles, the bone mask just showing."""
    materials(sc)
    ct_base(sc, 20)
    th, yaw = 1.2, -0.6
    c_, s_ = np.cos(th), np.sin(th)
    Rm = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]])
    pel_b, pel_w = np.array([0, 0.1, 16.9]), np.array([0, 4.0, 4.75])
    A = np.eye(3) - Rm
    pv = np.zeros(3)
    pv[1:] = np.linalg.solve(A[1:, 1:], (pel_w - Rm @ pel_b)[1:])
    W = lambda p: pv + Rm @ (np.asarray(p, float) - pv)  # noqa: E731  body -> world (before the yaw)
    B = lambda q: pv + Rm.T @ (np.asarray(q, float) - pv)  # noqa: E731
    Bv = lambda v: Rm.T @ np.asarray(v, float)  # noqa: E731
    rng = np.random.default_rng(20)
    # castle-ruin camouflage: dark moss, lichen, wet slate and soot
    WAXES = ("#e8dcc0", "#dccca6", "#cdb98e", "#efe6d2", "#b89a6e", "#8a1a14", "#2a2220")  # tallow, ivory, red, black
    CLOTH = C["ROBE"]  # the cult's oxblood robes under the shag
    with sc.rotated((0, 0, 1), yaw, pivot=(0, 0, 3)):
        with sc.rotated((1, 0, 0), th, pivot=pv):
            f = Figure(sc, SKINS[5], build="slim", head_tilt=-th + 0.15)
            # neck craned back so the head rides over the right shoulder, cheek down to the stock
            shR = W(f.J["shoulderR"])
            f.J["head"] = B(shR + np.array([1.3, -0.2, 1.5]))
            legs_w = {R: ((-3.2, 8.6, 4.0), (-4.2, 13.6, 3.95)), L: ((4.8, 6.6, 4.0), (5.0, 11.6, 3.95))}
            for sd, (kn, an) in legs_w.items():
                f.leg(sd, B(kn), B(an), foot=Bv((0, 0.3, -1)), grounded=False)
            f.trousers(C["UNDER"], thick=0.26)
            for sd in (R, L):
                kn, an = f.J["knee" + sd], f.J["ankle" + sd]
                sc.capsule(an - unit(kn - an) * 0.3, an + (kn - an) * 0.4, 0.62, 0.72, C["BOOT"], sharp=0.9, k=0.3)
                fd = Bv(unit((0, 0.45, -1)))
                sc.ellipsoid(an + fd * 0.8, (0.7, 1.4, 0.6), C["BOOT"], axes=(Bv((1, 0, 0)), fd), k=0.3, sharp=0.9)
            f.torso(chest=False)
            f.shirt(CLOTH, thick=0.26)
            butt = shR + np.array([0.35, 0.1, -0.55])
            d_w, u_w = unit((0.15, -1, 0.02)), np.array([0, 0, 1.0])  # angled in across the base
            P0_w = butt + d_w * 3.0 + u_w * 0.45
            hold(f, B(P0_w), Bv(d_w), Bv(u_w), fore=2.6, poleR=Bv((-1, 0.2, -1)), poleL=Bv((1, 0.2, -1)))
            sleeves(sc, f, CLOTH, flare=0.3)
            sc.capsule(f.J["neck"], f.hp(0, 0.3, -1.2), 0.85, 0.8, CLOTH, k=0.3)
            hood(sc, f, CLOTH)
            mask(sc, f)
        # world frame (before the yaw) from here
        long_rifle(sc, P0_w, d_w, u_w)
        sc.material("satin", *WAXES)
        def wax_col():  # tallow and ivory only: every candle reads as a candle
            return WAXES[rng.integers(5)]

        def candle(q, h, r, col, lit, tilt=0.12, n=None):
            ax = unit(np.array([rng.normal(0, tilt), rng.normal(0, tilt), 1.0]))
            n = np.array([0, 0, 1.0]) if n is None else n
            sc.cylinder(q + ax * (h / 2 - 0.1), ax, r, h / 2, 0.06, col, k=0.12, noise=(0.03, 6, 1))
            sc.torus(q + n * 0.02, n, r + 0.12, 0.12, colour=col, k=0.15)  # pooled wax at the foot, on the surface
            top = q + ax * (h - 0.1)
            for _ in range(rng.integers(1, 3)):  # drips running down the side
                a_ = rng.uniform(0, 2 * np.pi)
                o = np.array([np.cos(a_), np.sin(a_), 0.0]) * r
                sc.capsule(top + o * 0.95, top + o * 1.05 - ax * rng.uniform(0.5, h * 0.9), 0.08, 0.12, col, k=0.06)
            if lit:
                sc.capsule(top, top + ax * 0.2, 0.04, None, "#1a1210", k=0.01)  # wick
                candle_flame(sc, top + ax * 0.18, 0.9)
            return top

        # a stack of fat candles under the forend, just ahead of the support hand, all standing on the base
        stack = ((0.0, 0.0, 0.7), (0.8, 0.35, 0.45), (-0.75, 0.4, 0.5), (0.15, 1.0, 0.4))
        t_rest = 7.2
        while t_rest > 3.5 and max(np.linalg.norm((P0_w + d_w * t_rest)[:2] + (dx, dy)) + r
                                   for dx, dy, r in stack) > 9.6:
            t_rest -= 0.1
        rest = P0_w + d_w * t_rest - u_w * 0.35
        for k_, (dx, dy, r) in enumerate(stack):
            base_q = np.array([rest[0] + dx, rest[1] + dy, 3.3])
            h = (rest[2] - base_q[2]) if k_ == 0 else rng.uniform(1.4, 2.8)
            candle(base_q, h, r, wax_col() if k_ else WAXES[0], lit=(k_ == 1), tilt=0.02 if k_ == 0 else 0.22)
        sc.ellipsoid(rest + u_w * 0.05, (0.75, 0.75, 0.35), WAXES[0], k=0.2)  # the barrel bedded in soft wax
        for t in np.linspace(3.6, 10.6, 6):  # wax dripped along the barrel
            q = P0_w + d_w * t + u_w * 0.25
            sc.ellipsoid(q, (0.32, 0.4, 0.18), wax_col(), k=0.12)
            sc.capsule(q, q - u_w * rng.uniform(0.6, 1.3), 0.1, 0.13, WAXES[rng.integers(5)], k=0.06)
        # the wax ghillie: probe down onto the body; sheets and runs of melted wax, and candles stood in them
        head_w = W(f.J["head"])

        def normal_at(p0, q):  # the surface normal under a downward probe, from two neighbouring probes
            q1 = sc.surface(p0 + (0.3, 0, 0), (0, 0, -1), reach=8.0)
            q2 = sc.surface(p0 + (0, 0.3, 0), (0, 0, -1), reach=8.0)
            if q1 is None or q2 is None or abs(q1[2] - q[2]) > 0.6 or abs(q2[2] - q[2]) > 0.6:
                return np.array([0, 0, 1.0])
            n = unit(np.cross(q1 - q, q2 - q))
            return n if n[2] > 0 else -n
        for y in np.arange(head_w[1] - 1.5, 13.0, 0.75):
            for x in np.arange(-5.4, 5.8, 0.8):
                p0 = np.array([x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), 11.5])
                q = sc.surface(p0, (0, 0, -1), reach=8.0)
                if q is None or q[2] < 3.7:
                    continue
                if np.linalg.norm((q - head_w)[:2]) < 1.6 and q[1] < head_w[1] + 0.2:
                    continue  # keep the face clear
                col = wax_col()
                n = normal_at(p0, q)
                t1 = unit(np.cross(n, (0, 1.0, 0)))
                t1 = t1 if np.linalg.norm(np.cross(n, (0, 1.0, 0))) > 1e-3 else np.array([1.0, 0, 0])
                t2 = np.cross(n, t1)
                sc.ellipsoid(q - n * 0.04, (rng.uniform(0.5, 0.8), rng.uniform(0.5, 0.8), 0.2), col, axes=(t1, t2),
                             k=0.25, noise=(0.05, 5, 1))  # a sheet of melted wax, lying along the surface
                side_ = np.sign(x - 0.3)
                if abs(x) > 2.6 and rng.random() < 0.6:  # runs pouring off the flanks to the floor
                    e = q + np.array([side_ * rng.uniform(0.6, 1.4), rng.normal(0, 0.3), 0])
                    e[2] = 3.35
                    mid = (q + e) / 2 + np.array([side_ * 0.5, 0, 0.3])
                    sc.chain([q, mid, e], [0.22, 0.2, 0.3], col, k=0.1)
                    sc.ellipsoid(e, (0.6, 0.5, 0.12), col, k=0.15)  # puddle on the floor
                if rng.random() < 0.45:
                    candle(q + n * 0.1, rng.uniform(0.6, 2.0), rng.uniform(0.2, 0.36), col,
                           lit=rng.random() < 0.09, tilt=rng.uniform(0.1, 0.4), n=n)
        # more candles crowding the floor down both flanks, leaning every which way, a few still burning
        for sd_ in (-1, 1):
            for y in np.linspace(head_w[1] + 0.5, 11.5, 7):
                p0 = np.array([sd_ * rng.uniform(6.0, 7.6), y + rng.uniform(-0.4, 0.4), 11.5])
                if np.linalg.norm(p0[:2]) > 9.4:
                    p0[:2] *= 9.4 / np.linalg.norm(p0[:2])
                q = sc.surface(p0, (0, 0, -1), reach=9.0)
                if q is None or q[2] > 4.0:
                    continue  # landed on the body or a prop
                col = wax_col()
                sc.ellipsoid(q + (0, 0, 0.02), (rng.uniform(0.7, 1.1), rng.uniform(0.6, 0.9), 0.16), col, k=0.15)
                for j in range(rng.integers(1, 3)):
                    o = np.array([rng.normal(0, 0.45), rng.normal(0, 0.45), 0]) if j else np.zeros(3)
                    candle(q + o, rng.uniform(0.9, 2.6), rng.uniform(0.25, 0.42), wax_col(),
                           lit=rng.random() < 0.1, tilt=rng.uniform(0.1, 0.45))
    return f


def ct_arcanist(sc):
    """Seer of the Ninth Eye: reeling back on a braced heel, robe swinging, one arm thrust out to open a ragged
    arcane circle of violet light in the air with an eye at its heart, its rays jabbing forward; the other hand
    dragged low and behind, dripping the same light; the mask's third eye lit."""
    SICK, SICK_DK = "#b866ff", "#6a28c0"
    REEL = (((-2.7, -3.6, 9.5), (-3.3, -4.9, 4.1), (-0.5, -1, 0)), ((2.3, 2.0, 9.7), (2.9, 4.0, 4.2), (0.4, -1, 0.1)))
    f = cultist(sc, 21, REEL, drop=1.0, lean=-0.18, twist=-0.55, head_tilt=-0.15, head_turn=-0.2, female=True)
    sc.material("glow", SICK, SICK_DK)
    rng = np.random.default_rng(21)
    n = unit(rot(f, (-0.15, -1, 0.15)))
    place_hand(f, R, f.J["shoulderR"] + n * 5.9 + np.array([0, 0, 0.4]), unit(rot(f, (0, -0.15, 1))), n, "open",
               pole=(-1, 0.3, -0.7))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (1.8, 3.6, -4.6)), unit(rot(f, (0.2, 0.5, -1))), rot(f, (0, 1, 0)),
               "open", pole=(1, -0.2, -0.6))
    finish(sc, f, flare=0.55)
    q = sc.surface(f.hp(0, -4, 1.0), unit(f.J["head"] - f.hp(0, -1, 0)), reach=5)
    if q is not None:
        sc.sphere(q, 0.22, SICK, k=0.02, mat="glow")
    # the eye in the air before the palm: two ragged lids, an iris, a slit pupil
    c = f.J["gripR"] + n * 1.9
    u = unit(np.cross(n, (0, 0, 1))) * -1
    v = np.cross(u, n) * -1
    sc.torus(c, n, 2.4, 0.2, colour=SICK, k=0.04, mat="glow")  # outer circle
    sc.torus(c, n, 1.75, 0.12, colour=SICK, k=0.04, mat="glow")  # inner circle
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):  # runes between the two circles
        p = c + (u * np.cos(a) + v * np.sin(a)) * 2.07
        t_ = -u * np.sin(a) + v * np.cos(a)
        sc.capsule(p - t_ * 0.16 - (p - c) * 0.06, p + t_ * 0.16 + (p - c) * 0.06, 0.09, None, SICK_DK, k=0.03,
                   mat="glow")
    sc.torus(c, n, 0.75, 0.14, colour=SICK, k=0.04, mat="glow")  # the iris
    sc.ellipsoid(c + n * 0.05, (0.18, 0.12, 0.95), SICK_DK, axes=(u, n), k=0.03, mat="glow")
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):  # spokes tie the iris to the circles
        sc.capsule(c + (u * np.cos(a) + v * np.sin(a)) * 0.75, c + (u * np.cos(a) + v * np.sin(a)) * 2.4,
                   0.1, None, SICK, k=0.03, mat="glow")
    sc.capsule(f.J["gripR"], c - n * 0.1, 0.17, 0.13, SICK, k=0.05, mat="glow")
    for i in range(8):  # rays jabbing forward, lopsided and uneven
        a = rng.uniform(0, 2 * np.pi)
        o = u * np.cos(a) * rng.uniform(0.6, 2.0) + v * np.sin(a) * rng.uniform(0.3, 1.0)
        dd = unit(n * rng.uniform(1.6, 2.6) + o * 0.5 + u * rng.uniform(-0.6, 0.2))
        sc.capsule(c + o * 0.9, c + o * 0.9 + dd * rng.uniform(1.6, 3.8), 0.15, 0.09, SICK, k=0.04, mat="glow")
    # light dripping from the trailing hand
    g = f.J["gripL"]
    for k_ in range(3):
        p = g + rng.normal(0, 0.25, 3)
        pts = [g, p + (0, 0.3, -0.8), p + (rng.uniform(-0.3, 0.3), 0.6, -1.8)]
        sc.chain(pts, [0.22, 0.17, 0.13], SICK, k=0.06, mat="glow")
        sc.sphere(pts[-1] + (0, 0, -0.1), 0.2, SICK, k=0.05, mat="glow")
    return f


def ct_cursed_blade(sc):
    """Kneeling in ecstasy, back arched and masked face thrown up, a living blade held straight up overhead in the
    fist it has grown into: the sleeve torn away, black veins swelling up the forearm through a split brass bracer
    and pouring as blood tendrils into the fleshy hilt; blood runs down the arm, the other arm flung wide."""
    seed = 22
    f = cultist(sc, seed, KNEEL, drop=KNEEL_DROP, lean=-0.22, twist=0.3, head_turn=-0.2, head_tilt=-0.45,
                skirt=False, female=True)
    h = unit((-0.2, 0.25, 1))
    grip_on(f, R, f.J["shoulderR"] + np.array([-0.9, -0.4, 5.9]), h, (1, -0.3, 0), pole=(-1, 0.2, -0.3))
    g = f.J["gripR"]
    gc, s_ = cursed_blade(sc, g, h, (0, -1, 0.1), L=7.2)
    place_hand(f, L, f.J["shoulderL"] + np.array([4.6, -1.2, 1.0]), (1, -0.2, 0.15), (0, 0, 1), "open",
               pole=(1, 0.6, -1))
    f.sleeve(R, C["ROBE"], thick=0.24, to=0.08, noise=(0.06, 5, 0))   # sleeve torn off at the elbow
    f.sleeve(L, C["ROBE"], thick=0.24, flare=0.45, to=0.9, noise=(0.04, 5, 0))
    for t in (0.0, 0.5, 1.0):  # rags hanging from the torn edge
        el = f.J["elbowR"]
        p = el + unit(f.J["wristR"] - el) * 0.3 + rot(f, (np.cos(t * 6) * 0.7, np.sin(t * 6) * 0.7, 0))
        sc.chain([p, p + np.array([0, 0, -0.8]), p + np.array([0.1, 0.2, -1.5])], [0.2, 0.17, 0.14], C["ROBE_DK"],
                 k=0.08)
    hood(sc, f)
    mask(sc, f)
    el, wr = f.J["elbowR"], f.J["wristR"]
    a = unit(wr - el)
    Lf = np.linalg.norm(wr - el)
    up = unit(np.array([0, -1.0, 0]) - a * a[1])  # the side facing the viewer counts as the top here
    ends = []
    for k_, a0 in enumerate((-0.7, 0.0, 0.7)):
        path = [(t, a0 + 0.25 * np.sin(t * 9 + k_)) for t in np.linspace(0.12, 0.78, 6)]
        q = on_limb(sc, el, wr, path, CURSE_DK, [0.16, 0.16, 0.15, 0.15, 0.15, 0.14], sink=0.05, up=up)
        if q:
            ends.append(q[-1])
    for k_, a0 in enumerate((2.4, 3.6)):  # blood running down the inside of the arm
        on_limb(sc, el, wr, [(t, a0 + 0.2 * np.sin(t * 7)) for t in np.linspace(0.95, 0.15, 5)], CURSE,
                [0.13, 0.12, 0.12, 0.12, 0.15], sink=0.06, up=up)
    side = np.cross(a, up)
    sc.capsule(wr - a * Lf * 0.3, wr - a * 0.12, 0.7, 0.62, C["BRASS"], shell=0.12, k=0.05, sharp=0.95,
               clip=(up, wr - a * Lf * 0.2 + up * 0.15))   # bracer split open toward the viewer
    for t, e in ((0.72, 1), (0.82, -1)):
        p = el + a * Lf * t + side * e * 0.62
        d = unit(side * e + up * 0.9)
        sc.box(p + d * 0.22, (0.08, 0.26, 0.18), 0.03, C["BRASS_DK"], axes=(np.cross(a, d), d), k=0.03)
    for i, q in enumerate(ends):
        tgt = (g - h * 0.6, gc + s_ * 0.25, gc - s_ * 0.25)[i % 3]
        mid = (q + tgt) / 2 + up * 0.8 + side * (i - 1) * 0.35
        sc.chain([q, mid, tgt], [0.17, 0.16, 0.15], CURSE, k=0.05, mat="gloss")
    with sc.part("base"):  # a pool of what has run down
        rng = np.random.default_rng(seed)
        for i in range(8):
            x, y = -2.5 + rng.uniform(-2.0, 2.0), -1.5 + rng.uniform(-2.0, 2.0)
            r = rng.uniform(0.4, 1.0)
            sc.ellipsoid((x, y, 3.15), (r, r * rng.uniform(0.6, 1.0), 0.1), CURSE, k=0.1, mat="gloss")
    return f


CULTISTS = {"ct_acolyte": ct_acolyte, "ct_rifle": ct_rifle, "ct_kneeling": ct_kneeling, "ct_marksman": ct_marksman,
            "ct_gunner": ct_gunner, "ct_censer": ct_censer, "ct_priest": ct_priest, "ct_bloodletter": ct_bloodletter,
            "ct_bellringer": ct_bellringer, "ct_shield": ct_shield, "ct_shotgun": ct_shotgun, "ct_zealot": ct_zealot,
            "ct_possessed": ct_possessed, "ct_turret": ct_turret,
            "ct_psycho": ct_psycho, "ct_radio": ct_radio, "ct_axe": ct_axe, "ct_sniper": ct_sniper,
            "ct_ghillie": ct_ghillie, "ct_arcanist": ct_arcanist,
            "ct_cursed_blade": ct_cursed_blade}
