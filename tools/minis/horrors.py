"""Horrors and the uncanny: the long-haired crawler, a possessed mannequin, a marionette, the living nightmare,
the manta-bat thing, a plague ogre, a lich, a skeleton with a blunderbuss, a zombie with a machine gun, and the
seven-armed blue figure. See GUIDE.md.
"""
import numpy as np

from body import Figure, base, sgn, scale_joints, flight_stand, R, L
from monsters import Frame, beast_head
from scene import unit, shade, perp_frame, rot_point
from characters2 import (std_material, legs, robe, cape, skirt, arm_down, head_frame, skeleton_body, sword, shaft,
                         IDLE, WIDE, STRIDE, BONE, GOLD, IRON, BRASS, WOOD, WOOD_DK, LEATHER, LEATHER_DK, SILVER)
from squad import place_hand, hold
from horde import hold_shaft
from beasts import hit, limb, claw, TEETH, MOUTH
from oddities import catmull, splat, tooth, eyeball, BLOOD, BLOOD_DK, DROOL


def finger_tips(f, side, wrist, fwd, palm, style):
    """Where Figure.hand puts each fingertip and the thumb tip (same maths), for nails, paint, claws."""
    hs = 1.1 if f.m > 1.1 else (0.92 if f.female or f.elf else 1.0)
    fd = unit(fwd)
    palm = np.asarray(palm if palm is not None else [0, 0, -1] if abs(fd[2]) < 0.7 else [0, -1, 0], float)
    n = unit(palm - fd * palm.dot(fd))
    s = np.cross(fd, n) * (1 if side == R else -1)
    w = np.asarray(wrist, float)
    curls, splay, thumb = f.POSES[style]
    tips = []
    for i, (off, segs) in enumerate(f.FINGERS):
        p = w + fd * 0.98 * hs + s * off * hs - n * 0.02
        d0 = unit(fd + s * splay * (1.5 - i))
        ang = 0.0
        for j, ln in enumerate(segs):
            ang += curls[j] * (1.0 + 0.06 * i)
            d = unit(d0 * np.cos(ang) + n * np.sin(ang))
            p = p + d * ln * hs
        tips.append((p, d))
    return tips


def hand_at(f, side, wrist, fwd, palm, style, sk=None):
    """A hand on an extra arm (Figure.hand for any wrist), optionally in another colour."""
    old = f.skin
    if sk:
        f.skin = sk
    f.hand(side, wrist, fwd, palm, style)
    f.skin = old
    return finger_tips(f, side, wrist, fwd, palm, style)


# ---------------------------------------------------------------- the crawler
def crawler(sc):
    """Something pale crawling low on all fours, elbows and knees jutting high, black hair pouring over its face
    and spilling onto the ground. Long grey fingers end in black claws."""
    SKIN, VEIN, HAIR, SHIFT, CLAW_, EYE = "#b4b8b0", "#6a6e7a", "#0a0a0c", "#6e665a", "#141010", "#e8f0e0"
    std_material(sc); sc.material("gloss", HAIR, CLAW_); sc.material("glow", EYE)
    base(sc, ground="#3a3a38", rock="#4e4e4a", rocks=[(7.5, 5.0, 1.4, 1.1, 0.5)])
    with sc.part("base"):  # a bit of cracked floor
        for (x, y, a) in ((-5.5, 5.5, 0.4), (5.0, -6.0, -0.3)):
            sc.box((x, y, 3.05), (2.2, 0.05, 0.05), 0.02, "#202020", axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)),
                   k=0.02)
    pelvis, chest = np.array([0.0, 3.6, 7.6]), np.array([0.0, -1.2, 6.6])
    sc.capsule(pelvis, chest, 1.45, 1.75, SKIN, k=0.6)
    for i in range(6):  # spine knuckles showing through the back
        p = pelvis + (chest - pelvis) * (i + 0.5) / 6 + np.array([0, 0, 1.55 + 0.1 * np.sin(i)])
        sc.sphere(p, 0.42, SKIN, k=0.3)
    for s in (-1, 1):  # shoulder blades jutting
        sc.ellipsoid(chest + (s * 1.2, 1.0, 1.2), (0.9, 1.1, 0.35), SKIN, axes=((1, 0, s * 0.4), (0, 1, 0)), k=0.4)
    neck = chest + np.array([0, -1.6, -0.6])
    H = np.array([0.0, -4.4, 5.4])
    sc.capsule(chest + (0, -0.5, 0.2), H + (0, 0.6, 0.2), 0.75, 0.7, SKIN, k=0.4)
    sc.sphere(H, 1.55, SKIN, k=0.3)
    sc.ellipsoid(H + (0, -0.7, -0.9), (0.95, 0.9, 0.8), SKIN, k=0.4)  # jaw
    # the dress: a filthy shift over the torso, rags hanging to the ground
    sc.capsule(pelvis + (0, 0.3, -0.1), chest + (0, 0, -0.2), 1.75, 1.95, SHIFT, k=0.5, shell=0.18,
               clip=((0, 0, 1), chest + (0, 0, 1.1)), clipk=0.3, noise=(0.08, 3, 0))
    rng = np.random.default_rng(13)
    for t in np.linspace(0.08, 0.92, 6):  # torn strips of the shift hanging off its sides and belly, short of the ground
        for s in (-1, 1):
            top = pelvis + (chest - pelvis) * t + np.array([s * 1.45, 0, -0.5])
            ln = rng.uniform(1.3, 2.4)
            bot = top + np.array([s * rng.uniform(0.15, 0.5), rng.uniform(-0.3, 0.3), -ln])
            bot[2] = max(bot[2], 3.9)
            sc.box((top + bot) / 2, (0.42, np.linalg.norm(top - bot) / 2, 0.07), 0.04, SHIFT,
                   axes=((0, 1, 0), unit(bot - top)), k=0.25, noise=(0.05, 4, 0))
    # arms: elbows high like a spider's, hands flat and splayed
    for s in (-1, 1):
        sh = chest + np.array([s * 2.0, -0.6, 0.4])
        el = sh + np.array([s * 2.8, -0.8, 3.0])
        wr = np.array([s * 4.6 + (0.5 if s > 0 else 0), -6.4 - (1.5 if s > 0 else 0), 3.75])  # one hand reaching further
        limb(sc, [sh, el, wr], [0.82, 0.6, 0.48], SKIN, k=0.3)
        sc.sphere(el, 0.65, SKIN, k=0.3)
        sc.ellipsoid(wr + (0, -0.7, -0.2), (0.8, 1.0, 0.32), SKIN, k=0.3)  # palm
        for j, a in enumerate(np.linspace(-0.55, 0.55, 4)):
            d = unit(np.array([np.sin(a) + s * 0.15, -np.cos(a), 0]))
            k1 = wr + (0, -1.4, 0) + d * 0.3 + (0, 0, 0.1)
            k2 = k1 + d * 1.3 + (0, 0, 0.55)
            tip = k2 + d * 1.2 + (0, 0, -0.75)
            limb(sc, [wr + (0, -0.9, 0), k1, k2, tip], [0.28, 0.24, 0.22, 0.18], SKIN, k=0.1)
            claw(sc, tip, d, 0.9, 0.17, CLAW_, curl=0.6)
        thumb = wr + np.array([-s * 0.7, -0.6, 0.1])
        limb(sc, [wr, thumb, thumb + (-s * 0.7, -0.9, -0.3)], [0.3, 0.26, 0.2], SKIN, k=0.15)
    # legs: folded under, knees jutting up and out, feet splayed behind
    for s in (-1, 1):
        hp = pelvis + np.array([s * 1.2, 0.4, -0.5])
        kn = hp + np.array([s * 2.6, -2.2, 2.3])
        an = np.array([s * 4.6, 6.6, 4.0])
        limb(sc, [hp, kn, an], [1.05, 0.75, 0.5], SKIN, k=0.3)
        sc.sphere(kn, 0.75, SKIN, k=0.3)
        sc.ellipsoid(an + (s * 0.2, 1.0, -0.4), (0.55, 1.3, 0.35), SKIN, axes=((1, 0, 0), unit((s * 0.2, 1, -0.3))), k=0.3)
    with sc.detail(0.08):  # veins over the back and arms
        for k_ in range(5):
            x0 = rng.uniform(-1.5, 1.5)
            for t in np.linspace(0, 1, 18):
                q = hit(sc, np.array([x0 + np.sin(t * 5 + k_) * 0.5, 4.0 - 7.0 * t, 14.0]), (0, 0, -1))
                if q is not None and q[2] > 7.0:
                    sc.point(q, VEIN, 0.6)
    # hair: dozens of long strands from the crown, pouring forward over the face onto the ground
    crown = H + np.array([0, 0.5, 1.2])
    for i in range(30):
        a = rng.uniform(-1.3, 1.3)
        src = crown + np.array([np.sin(a) * 1.2, np.cos(a) * 0.4 - 0.3 + rng.uniform(-0.3, 0.4), rng.uniform(-0.3, 0.2)])
        spread = rng.uniform(-1, 1)
        ctrl = [src, src + np.array([spread * 0.6, -1.3, 0.1]), H + np.array([spread * 1.4, -1.9, -1.0]),
                np.array([spread * 3.0 + rng.uniform(-0.5, 0.5), H[1] - 2.6 - rng.uniform(0, 2.2), 3.25])]
        pts = catmull(ctrl, 8)
        sc.chain(pts, np.linspace(0.3, 0.22, len(pts)), HAIR, k=0.12, mat="gloss")
    for i in range(10):  # down the back of the head and shoulders too
        a = rng.uniform(-1.4, 1.4)
        src = crown + np.array([np.sin(a) * 1.1, 0.5, 0.2])
        sc.chain(catmull([src, src + (np.sin(a) * 1.0, 1.6, -0.4), chest + (np.sin(a) * 2.0, 0.6, 1.2)], 6),
                 [0.3] * 6, HAIR, k=0.15, mat="gloss")
    q = sc.surface(H + np.array([0.5, -6, -0.2]), (0, 1, 0), reach=8)  # one eye catching the light through the hair
    if q is not None:
        sc.sphere(q + (0, 0.1, 0), 0.26, EYE, k=0.05, mat="glow")
    return _fig(H)


class _Fig:
    def __init__(self, J):
        self.J = J


def _fig(head):
    return _Fig({"head": np.asarray(head, float)})


# ---------------------------------------------------------------- possessed mannequin
def mannequin(sc):
    """A wooden display mannequin that has stepped off its stand: bald turned-wood head cocked too far, one arm
    bent the wrong way, the wood split along the grain."""
    PLASTIC, PLASTIC_DK, KNOT, STAND = "#c08c56", "#7e5434", "#5e3a22", "#2e2e30"  # turned beech, darker ball joints
    std_material(sc); sc.material("matte", PLASTIC, PLASTIC_DK, KNOT)
    sc.texture((0.045, 7.0, 1), PLASTIC, PLASTIC_DK)  # grain, not rings
    sc.material("metal", STAND)
    base(sc, ground="#6a6660", rock="#7a766e", rocks=[])
    with sc.part("base"):  # its display stand, left behind, the pole snapped
        sc.cylinder((4.4, 4.2, 3.3), (0, 0, 1), 2.3, 0.22, 0.15, STAND, k=0.1)
    sc.capsule((4.4, 4.2, 3.3), (4.5, 4.1, 6.4), 0.3, 0.26, STAND, k=0.05)
    sc.octa((4.5, 4.1, 6.6), 0.32, 1.2, STAND, k=0.05)
    P = np.array([0.0, 0.4, 15.6])  # pelvis
    C = np.array([0.6, -0.1, 21.8])  # chest, leaning over to one side
    sc.ellipsoid(P, (2.3, 1.6, 1.6), PLASTIC, k=0.5)
    sc.capsule(P + (0, 0, 1.0), C + (0, 0, -1.6), 1.45, 1.6, PLASTIC, k=0.8)  # waist
    sc.ellipsoid(C, (2.6, 1.6, 2.2), PLASTIC, axes=(unit((1, 0, -0.18)), (0, 1, 0)), k=0.6)
    sc.torus(P + C * 0 + (0.3, 0, 3.2), unit((0.1, 0, 1)), 1.55, 0.08, colour=PLASTIC_DK, k=0.05)  # seam at the waist
    sh = {R: C + np.array([-2.5, 0.1, 1.4]), L: C + np.array([2.4, 0.1, 0.9])}
    # head on a neck that bends too far: cocked over almost onto its shoulder
    N = C + np.array([0.2, 0.1, 2.2])
    H = N + np.array([-1.7, -0.5, 1.6])
    sc.capsule(C + (0, 0, 1.6), N + (0, 0, 0.6), 0.75, 0.7, PLASTIC, k=0.3)
    sc.capsule(N + (0, 0, 0.6), H, 0.7, 0.7, PLASTIC, k=0.3)
    with sc.dense(1.5):
        F = Frame(H, (0.15, -1, 0.1), unit((-0.75, 0, 0.66)), 1.0)
        sc.ellipsoid(F(0, 0, 0), (1.45, 1.6, 1.95), PLASTIC, axes=(F.r, F.f), k=0.2)  # featureless egg of a head
        sc.ellipsoid(F(0, 1.2, -0.15), (0.3, 0.35, 0.55), PLASTIC, axes=(F.r, F.f), k=0.4)  # the merest nose
        for x in (-1, 1):  # shallow eye hollows
            sc.ellipsoid(F(x * 0.55, 1.45, 0.35), (0.35, 0.2, 0.22), None, axes=(F.r, F.f), op="s", k=0.25)
    # arms: right reaching forward with the hand clawed; left bent backwards at the elbow
    elR, wrR = sh[R] + (-0.6, -2.6, -1.6), sh[R] + (-0.3, -5.6, -1.0)
    elL, wrL = sh[L] + (0.9, 1.6, -2.4), sh[L] + (1.9, -0.6, -5.2)  # hinged the wrong way
    for s_, el, wr in ((R, elR, wrR), (L, elL, wrL)):
        sc.sphere(sh[s_], 1.0, PLASTIC_DK, k=0.2)
        sc.capsule(sh[s_], el, 0.85, 0.62, PLASTIC, k=0.2)
        sc.sphere(el, 0.58, PLASTIC_DK, k=0.1)  # ball joints showing
        sc.capsule(el, wr, 0.6, 0.45, PLASTIC, k=0.15)
        b = unit(wr - el)
        _, v = perp_frame(b)
        sc.ellipsoid(wr + b * 0.6, (0.5, 0.75, 0.22), PLASTIC, axes=(np.cross(b, (0, 0, 1)) if abs(b[2]) < 0.9 else (1, 0, 0), b), k=0.15)
        for i, a in enumerate(np.linspace(-0.5, 0.5, 4)):  # long rigid fingers, splayed
            side_ = unit(np.cross(b, (0, 0, 1))) if abs(b[2]) < 0.9 else np.array([1.0, 0, 0])
            d = unit(b + side_ * a * (1.3 if s_ == R else 0.4) + (0, 0, -0.3 if s_ == R else 0))
            p0 = wr + b * 1.1 + side_ * a * 0.55
            k_ = p0 + d * 0.8
            sc.chain([p0, k_, k_ + unit(d + (0, 0, -0.9 if s_ == R else 0.0)) * 0.7], [0.16, 0.14, 0.12], PLASTIC, k=0.05)
    # legs: one planted, one knee buckled inward
    for s_, kn, an, fd in ((R, (-1.6, -1.2, 9.6), (-1.9, -1.0, 4.0), (-0.2, -1, 0)),
                           (L, (0.6, -0.4, 9.3), (2.6, 1.2, 3.9), (0.6, -0.6, 0))):
        hip = P + np.array([sgn(s_) * 1.2, 0, -0.5])
        kn, an = np.array(kn), np.array(an)
        sc.capsule(hip, kn, 1.05, 0.75, PLASTIC, k=0.2)
        sc.sphere(kn, 0.72, PLASTIC_DK, k=0.1)
        sc.capsule(kn, an, 0.72, 0.5, PLASTIC, k=0.15)
        fd = unit(np.array(fd, float))
        sc.ellipsoid(an + fd * 0.8 + (0, 0, -0.45), (0.55, 1.35, 0.45), PLASTIC, axes=(np.cross(fd, (0, 0, 1)), fd), k=0.2)
    sc.capsule(P + (0, 0.4, -1.4), P + (0.1, 0.5, -2.6), 0.3, 0.28, STAND, k=0.05)  # the snapped stand pin
    for p, n, r in ((C + (-1.3, -1.6, -0.4), (0, -1, 0), 0.42), (P + (-1.6, -1.2, -2.4), (0, -1, 0), 0.36),
                    (C + (1.2, 1.6, 0.2), (0, 1, 0), 0.4)):  # knots in the wood, flush with the surface
        q = sc.surface(np.asarray(p) + np.asarray(n) * 3, -np.asarray(n, float), reach=6)
        if q is not None:
            sc.ellipsoid(q - np.asarray(n) * 0.12, (r, 0.16, r * 1.5), KNOT, axes=((1, 0, 0), n), k=0.08)
            sc.torus(q - np.asarray(n) * 0.06, n, r * 1.45, 0.05, colour=PLASTIC_DK, k=0.04)
    # splits in the wood (face, chest, a thigh): each one a real crack carved along the grain, a few forked
    with sc.dense(2.0), sc.detail(0.05):
        for (c, d, n, L_) in ((F(0.3, 1.5, 0.5), F.d(0.2, 0, -1), F.f, 14), (C + (0.4, -1.6, 0.6), (0.3, 0, -1), (0, -1, 0), 18),
                              (P + (1.0, -1.5, -1.0), (0.2, 0, -1), (0, -1, 0), 14)):
            c, d, n = np.asarray(c, float), unit(d), unit(np.asarray(n, float))
            rng = np.random.default_rng(int(abs(c[2] * 10)))
            paths = []
            p, path = c.copy(), []
            for i in range(L_):
                q = sc.surface(p + n * 3, -n, reach=6)
                if q is not None:
                    path.append(q)
                p = p + d * 0.2 + np.cross(d, n) * rng.uniform(-0.16, 0.16)
            paths.append((path, 0.15))
            for j in (L_ // 3, 2 * L_ // 3):  # forks
                if j < len(path):
                    b = path[j].copy(); side = rng.choice((-1, 1)); br = []
                    for i in range(5):
                        b = b + unit(d * 0.6 + np.cross(d, n) * side) * 0.2
                        q = sc.surface(b + n * 3, -n, reach=6)
                        if q is not None:
                            br.append(q); b = q
                    paths.append((br, 0.1))
            for path, r in paths:
                if len(path) > 2:
                    sc.chain(path, np.linspace(r, r * 0.5, len(path)), None, k=0.03, op="s")
    return _fig(H)


# ---------------------------------------------------------------- marionette
def marionette(sc):
    """A wooden marionette dangling from its control bar: limbs slack, head lolled, painted grin and one glass eye
    that still follows you. The bar hangs from its own taut strings, the toes on the boards; nobody is holding it."""
    WOOD_L, WOOD_M, PAINT, CHEEK, COAT, COAT_DK, STRING = ("#d8b48a", "#a8784a", "#f0e6d8", "#c8404a", "#5a1a2a",
                                                           "#3a0e1a", "#d8d0c0")
    std_material(sc); sc.material("satin", WOOD_L, WOOD_M, PAINT, COAT); sc.material("gloss", "#0c0a0a")
    base(sc, ground="#5a4a3a", rock="#6a5a4a", rocks=[(7, -4.5, 1.3, 1.0, 0.5)])
    with sc.part("base"):  # stage boards
        for x in (-4.5, -1.5, 1.5, 4.5):
            sc.box((x, 0, 3.05), (0.05, np.sqrt(max(8.8 ** 2 - x ** 2, 1)), 0.05), 0.02, "#3a2c20", k=0.02)
    # body: wooden blocks on pins
    P = np.array([0.4, 0.0, 13.2])
    C = np.array([0.0, -0.3, 18.6])
    sc.box(P, (1.6, 1.0, 1.0), 0.45, WOOD_M, axes=(unit((1, 0, 0.15)), (0, 1, 0)), k=0.1)
    sc.box(C, (2.0, 1.25, 2.3), 0.7, COAT, axes=(unit((1, 0, -0.1)), (0, 1, 0)), k=0.1)  # painted waistcoat torso
    for z in (19.6, 18.6, 17.6):
        sc.sphere(C + (0.05, -1.3, z - 18.6), 0.16, GOLD, k=0.03)
    sc.capsule(P + (0, 0, 0.6), C + (0, 0, -1.8), 0.45, None, WOOD_L, k=0.1)  # waist pin
    sc.box(C + (0, 0.1, -2.1), (2.1, 1.35, 0.5), 0.2, COAT_DK, k=0.1, noise=(0.04, 4, 0))  # coat tails
    for x in (-1, 1):
        sc.box(C + (x * 1.0, 0.6, -3.2), (0.8, 0.15, 1.2), 0.1, COAT_DK, axes=((1, 0, 0), unit((0, 1, -0.15))), k=0.1)
    # head, lolled to one side and forward
    H = C + np.array([1.0, -0.6, 4.0])
    sc.capsule(C + (0, 0, 2.0), H + (-0.2, 0.3, -1.5), 0.4, None, WOOD_L, k=0.1)
    F = Frame(H, (0.25, -1, -0.35), unit((0.45, 0, 1)), 1.0)
    with sc.dense(1.8):
        sc.ellipsoid(F(0, 0, 0.2), (1.55, 1.5, 1.75), PAINT, axes=(F.r, F.f), k=0.2)
        sc.box(F(0, 0.35, -1.25), (1.0, 0.85, 0.42), 0.3, PAINT, axes=(F.r, F.f), k=0.15)  # hinged jaw
        for x in (-1, 1):  # jaw slot lines
            sc.capsule(F(x * 0.72, 1.3, -0.65), F(x * 0.78, 1.15, -1.6), 0.06, None, None, op="s", k=0.02)
        sc.sphere(F(0, 1.5, -0.1), 0.35, CHEEK, k=0.1)  # nose
        for x in (-1, 1):
            q = sc.surface(F(x * 0.75, 3, -0.3), -F.f)
            if q is not None:
                splat(sc, q + F.f * 0.5, F.f, 0.35, CHEEK, seed=int(x + 3), density=0.06, mat=None)  # rouge
        sc.capsule(F(-0.85, 1.25, -0.6), F(0.85, 1.25, -0.6), 0.07, None, None, op="s", k=0.02)  # carved grin line
        for i, x in enumerate(np.linspace(-0.7, 0.7, 7)):  # painted teeth along it
            q = sc.surface(F(x, 3, -0.68 + 0.08 * x * x), -F.f)
            if q is not None:
                sc.point(q, "#fbf8f0" if i % 2 else "#2a1818", 1.0)
        sc.sphere(F(-0.55, 1.28, 0.4), 0.33, "#0c0a0a", k=0.05, mat="gloss")  # glass eye
        sc.sphere(F(-0.5, 1.55, 0.48), 0.08, "#ffffff", k=0.02)
        sc.ellipsoid(F(0.55, 1.35, 0.4), (0.35, 0.15, 0.12), None, axes=(F.r, F.f), op="s", k=0.05)  # empty socket
        sc.ellipsoid(F(0, -0.1, 1.3), (1.6, 1.6, 0.8), "#2a1a12", axes=(F.r, F.f), k=0.2, noise=(0.06, 5, 1))  # painted hair
        splat(sc, F(0.2, 3, 0.9), -F.f * -1 if False else F.f, 0.5, "#8a7a6a", seed=9, density=0.05, mat=None)  # chipped paint
    # arms hanging slack from the strings, legs dangling, toes just brushing the boards
    joints = {}
    for s_, sh, el, wr in ((R, C + (-2.2, 0, 1.6), C + (-3.0, -0.3, -1.4), C + (-2.6, -1.6, -3.6)),
                           (L, C + (2.2, 0, 1.4), C + (3.4, 0.6, 3.2), C + (4.2, -0.6, 5.0))):
        sc.sphere(sh, 0.55, WOOD_L, k=0.1)
        sc.capsule(sh, el, 0.45, 0.4, COAT, k=0.1)
        sc.sphere(el, 0.42, WOOD_L, k=0.1)
        sc.capsule(el, wr, 0.38, 0.32, WOOD_L, k=0.1)
        b = unit(wr - el)
        sc.ellipsoid(wr + b * 0.6, (0.45, 0.65, 0.25), WOOD_L, axes=(perp_frame(b)[0], b), k=0.1)  # carved mitten hand
        joints["hand" + s_] = wr + b * 0.6
    for s_, kn, an, fd in ((R, (-0.9, -1.2, 8.6), (-1.0, 0.2, 4.3), (0, -1, -0.6)),
                           (L, (1.8, -0.8, 9.6), (2.2, -1.4, 5.4), (0.2, -1, -0.8))):
        hip = P + np.array([sgn(s_) * 0.9, 0, -0.6])
        kn, an = np.array(kn), np.array(an)
        sc.sphere(hip, 0.5, WOOD_L, k=0.1)
        sc.capsule(hip, kn, 0.55, 0.45, "#2a2a3a", k=0.1)  # breeches
        sc.sphere(kn, 0.45, WOOD_L, k=0.1)
        sc.capsule(kn, an, 0.4, 0.33, PAINT, k=0.1)  # stockings
        fd = unit(fd)
        sc.ellipsoid(an + fd * 0.6 + (0, 0, -0.3), (0.4, 0.9, 0.35), "#1a1414", axes=(np.cross(fd, (0, 0, 1)) if abs(fd[2]) < 0.9 else (1, 0, 0), fd),
                     k=0.1, mat="gloss")
        joints["knee" + s_] = kn
    sc.chain([np.array([-1.0, -1.2, 3.6]), np.array([-1.0, -0.4, 4.0])], [0.3, 0.3], "#1a1414", k=0.3)  # toe on the boards
    # the control bar and its strings
    bar = np.array([0.6, 1.4, 31.5])
    sc.box(bar, (3.4, 0.28, 0.28), 0.1, WOOD_M, k=0.05)
    sc.box(bar + (0, 0, 0.1), (0.28, 2.6, 0.28), 0.1, WOOD_M, k=0.05)
    for x in (-3.4, 3.4):
        sc.sphere(bar + (x, 0, 0), 0.36, WOOD_L, k=0.05)
    strings = [(bar + (-3.3, 0, 0), joints["hand" + R]), (bar + (3.3, 0, 0), joints["hand" + L]),
               (bar + (0, -2.5, 0), F(0, 0, 1.6)), (bar + (-1.4, 0, 0), joints["knee" + R]),
               (bar + (1.4, 0, 0), joints["knee" + L]), (bar + (0, 2.5, 0), C + (0, 1.3, 1.5))]
    for a, b in strings:
        sc.capsule(a, b, 0.14, None, STRING, k=0.03)
    return _fig(H)


# ---------------------------------------------------------------- the nightmare
def nightmare(sc):
    """The living embodiment of a nightmare: a churning black mass that rises into a tall, wrong body; a cracked
    white mask with nothing behind it; arms too long and too many; eyes and mouths opening all over it."""
    VOID, VOID_LT, MASK, EYE, GUM, SMOKE = "#0c0a10", "#2a2236", "#ece6dc", "#ffd23a", "#6a1a2a", "#3e3650"
    std_material(sc); sc.material("gloss", VOID, MASK, GUM); sc.material("glow", EYE)
    sc.texture((0.12, 1.4, 0), VOID)
    base(sc, ground="#1e1a22", rock="#2e2a34", rocks=[(7.5, -4.5, 1.5, 1.2, 0.5)])
    rng = np.random.default_rng(66)
    for i in range(14):  # the churning mass it rises out of
        a = rng.uniform(0, 2 * np.pi)
        r = rng.uniform(1.5, 6.5)
        sc.sphere((np.cos(a) * r, np.sin(a) * r, 3.4 + rng.uniform(0, 1.2)), rng.uniform(1.2, 2.4), VOID, k=1.2)
    spine = catmull([(0, 0.5, 4.0), (0.6, 0.8, 10.0), (-0.6, 0.0, 17.0), (0.2, -1.0, 24.0), (0.0, -2.2, 29.0)], 14)
    sc.chain(spine, np.linspace(3.2, 1.3, len(spine)), VOID, k=1.2)
    C = spine[9]
    sc.ellipsoid(C + (0, 0.2, 0), (3.4, 2.0, 2.6), VOID, k=1.0)  # hunched shoulders
    for i in range(7):  # smoke tendrils peeling off upward
        a = rng.uniform(0, 2 * np.pi)
        p0 = spine[rng.integers(3, 11)] + np.array([np.cos(a), np.sin(a), 0]) * 1.8
        pts = catmull([p0, p0 + (np.cos(a) * 2.0, np.sin(a) * 2.0, 2.0), p0 + (np.cos(a) * 2.6, np.sin(a) * 3.0, 4.5),
                       p0 + (np.cos(a + 1) * 2.0, np.sin(a + 1) * 3.4, 6.5)], 8)
        sc.chain(pts, np.linspace(0.8, 0.14, len(pts)), SMOKE, k=0.4)
    # the mask: a cracked white face on a neck too long
    Hc = spine[-1] + np.array([0, -0.8, 1.6])
    F = Frame(Hc, (0.1, -1, -0.25), (0, -0.1, 1), 1.6)
    sc.capsule(spine[-1], Hc + (0, 0.8, -0.5), 1.1, 0.9, VOID, k=0.6)
    with sc.dense(1.8):
        S = F.s
        back = (-F.f, F(0, 0.45, 0))
        # not an egg: a broad brow and cheekbones over a narrowing jaw and a squared chin
        sc.ellipsoid(F(0, 0.72, 0.42), (1.28 * S, 0.55 * S, 0.98 * S), MASK, axes=(F.r, F.f), k=0.2, shell=0.13,
                     clip=back, clipk=0.05)
        sc.ellipsoid(F(0, 0.72, -0.55), (0.8 * S, 0.5 * S, 0.95 * S), MASK, axes=(F.r, F.f), k=0.3, shell=0.13,
                     clip=back, clipk=0.05)
        sc.box(F(0, 0.86, -1.35), (0.4 * S, 0.3 * S, 0.24 * S), 0.12 * S, MASK, axes=(F.r, F.f), k=0.25, clip=back)
        sc.ellipsoid(F(0, 0, 0), (1.05 * S, 0.9 * S, 1.35 * S), VOID, axes=(F.r, F.f), k=0.3)  # nothing behind it
        for x in (-1, 1):
            sc.ellipsoid(F(x * 0.78, 1.08, -0.15), (0.38 * S, 0.22 * S, 0.28 * S), MASK, axes=(F.r, F.f), k=0.25)  # cheekbone
            # a heavy brow ridge in a V, driven down at the middle into a scowl
            sc.capsule(F(x * 0.06, 1.2, 0.5), F(x * 0.95, 1.08, 0.98), 0.19 * S, 0.11 * S, MASK, k=0.15)
        for x in (-0.09, 0.09):  # furrows pinched between the brows
            sc.capsule(F(x, 1.42, 0.62), F(x * 1.8, 1.36, 1.05), 0.03 * S, None, None, op="s", k=0.02)
        for x in (-1, 1):  # empty eyes, slanted hard down at the inner corners, under the brow
            sc.ellipsoid(F(x * 0.45, 1.25, 0.22), (0.3 * S, 0.5 * S, 0.13 * S), None, axes=(F.d(1, 0, x * 0.7), F.f),
                         op="s", k=0.04)
        mz = lambda x: -0.58 - 0.55 * x * x  # noqa: E731  the mouth: a wide slot whose corners drag right down
        for x in np.linspace(-0.68, 0.68, 11):
            sl = -1.1 * x
            sc.ellipsoid(F(x, 1.2, mz(x)), (0.11 * S, 0.5 * S, (0.06 + 0.05 * (1 - (x / 0.68) ** 2)) * S), None,
                         axes=(F.d(1, 0, sl), F.f), op="s", k=0.04)
        for x in np.linspace(-0.6, 0.6, 9):  # needle teeth along the scowl, upper and lower
            tooth(sc, F(x, 0.98, mz(x) + 0.1), F.d(-0.3 * x, 0.25, -1), 0.26, 0.06 * S)
            if abs(x) < 0.5:
                tooth(sc, F(x + 0.07, 0.98, mz(x + 0.07) - 0.11), F.d(0.3 * x, 0.25, 1), 0.18, 0.05 * S)
        sc.capsule(F(0.2, 1.24, 1.3), F(0.45, 1.3, 0.55), 0.04 * S, None, None, op="s", k=0.02)  # a crack
        sc.capsule(F(0.45, 1.3, 0.55), F(0.25, 1.28, 0.05), 0.035 * S, None, None, op="s", k=0.02)
        for x in (-1, 1):
            q = sc.surface(F(x * 0.45, 4, 0.22), -F.f, reach=8)
            if q is not None:
                sc.sphere(q - F.f * 0.2, 0.12, EYE, k=0.02, mat="glow")  # pinpricks of light deep in the holes
        for x in (-1, 1):  # antler-like spikes of black bone from the mask's crown
            sc.chain([F(x * 0.6, 0.3, 1.2), F(x * 1.4, 0.2, 2.4), F(x * 1.3, -0.3, 3.4), F(x * 1.8, -0.4, 4.0)],
                     [0.26, 0.2, 0.15, 0.1], VOID, k=0.1, sharp=1.0, mat="gloss")
    # arms: two too long and reaching, two folded like a mantis, one dragging the ground
    arms = [((-1, 3.0, 1.0), [(-5.5, -1.0, 23.0), (-8.0, -4.5, 19.5), (-7.0, -7.5, 15.0)]),
            ((1, 3.0, 1.0), [(6.0, -0.8, 24.5), (8.5, -4.0, 22.5), (8.0, -7.0, 18.0)]),
            ((-1, 2.4, -1.0), [(-4.0, -2.0, 19.0), (-3.0, -4.0, 21.5), (-1.8, -4.8, 19.5)]),
            ((1, 2.4, -1.0), [(4.2, -2.0, 19.5), (3.4, -4.2, 21.8), (2.0, -5.0, 20.0)]),
            ((1, 2.2, -2.5), [(4.6, 1.0, 15.0), (6.8, 1.6, 9.0), (7.4, -1.0, 3.6)])]
    for (sx, off, dz), pts in arms:
        root = C + np.array([sx * off, 0.3, dz])
        P_ = [root] + [np.array(p, float) for p in pts]
        sc.chain(P_, [1.1, 0.7, 0.5, 0.35], VOID, k=0.4)
        sc.sphere(P_[2], 0.6, VOID, k=0.3)
        tip = P_[-1]
        d = unit(P_[-1] - P_[-2])
        side = unit(np.cross(d, (0, 0, 1))) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
        for a in np.linspace(-0.6, 0.6, 4):  # long thin fingers
            fd = unit(d + side * a + (0, 0, -0.2))
            sc.chain([tip, tip + fd * 1.3, tip + fd * 2.4 + (0, 0, -0.5)], [0.3, 0.2, 0.08], VOID, k=0.1, mat="gloss")
    # eyes and mouths opening over the body
    for i in range(11):
        p = spine[rng.integers(2, 12)] + np.array([rng.uniform(-2.5, 2.5), -4.0, rng.uniform(-1, 1)])
        q = sc.surface(p, (0, 1, 0), reach=6)
        if q is None:
            continue
        if i % 3 == 2:  # a mouth
            Fm = Frame(q, (0, -1, 0), (0, 0, 1), 0.7)
            sc.ellipsoid(Fm(0, 0.2, 0), (0.9, 0.35, 0.35), GUM, axes=(Fm.r, Fm.f), k=0.2)
            for x in np.linspace(-0.6, 0.6, 5):
                tooth(sc, Fm(x, 0.35, 0.28), Fm.d(0, 0.2, -1), 0.3, 0.08)
                tooth(sc, Fm(x + 0.1, 0.35, -0.28), Fm.d(0, 0.2, 1), 0.25, 0.07)
        else:
            r = rng.uniform(0.35, 0.7)
            sc.sphere(q + (0, -0.1, 0), r, EYE, k=0.15, mat="glow")
            sc.ellipsoid(q + (0, -0.1 - r * 0.9, 0), (r * 0.2, 0.06, r * 0.65), "#0c0a0a", k=0.03)  # slit pupil
    return _fig(Hc)


# ---------------------------------------------------------------- manta-bat horror
def manta_horror(sc):
    """A huge flat flying thing, part ray and part bat and part neither: rippling wings on finger-bones, a
    hooked mouth underneath, a cluster of eyes, a long barbed tail. It hangs over its base on a clear stand."""
    TOP, TOP_DK, BELLY, BONE_, EYE, GUM = "#2a2632", "#18141e", "#9a8a96", "#d0c4b0", "#b8ff5a", "#7a2a3a"
    std_material(sc); sc.material("satin", TOP, TOP_DK, BELLY); sc.material("glow", EYE); sc.material("gloss", GUM)
    base(sc, ground="#3a3640", rock="#4e4a54", rocks=[(-7, 5, 1.6, 1.3, 0.6), (6.5, -5, 1.1, 0.9, 0.4)])
    O = np.array([0.0, 0.0, 17.0])
    PITCH, ROLL = 0.2, -0.28  # diving nose-down and banking hard: one wing high, one low
    tilt = lambda p: rot_point(rot_point(p, (1, 0, 0), PITCH, O), (0, 1, 0), ROLL, O)  # noqa: E731
    with sc.rotated((0, 1, 0), ROLL, pivot=O), sc.rotated((1, 0, 0), PITCH, pivot=O):
        sc.ellipsoid(O, (4.2, 6.0, 1.7), BELLY, k=0.6)
        sc.ellipsoid(O + (0, 0, 0.55), (4.0, 5.8, 1.35), TOP, k=0.4)  # dark back
        for i in range(5):  # ridge of knobs down the back
            sc.sphere(O + (0, -2.4 + 1.4 * i, 1.75 - 0.1 * i), 0.5 - 0.05 * i, TOP_DK, k=0.3)
        for s in (-1, 1):
            ribs = []
            for j, (ang, L_) in enumerate(((-0.55, 13.0), (-0.15, 15.5), (0.3, 14.0), (0.75, 10.5), (1.15, 7.0))):
                d = unit(np.array([s * np.cos(ang), np.sin(ang), 0.0]))
                root = O + np.array([s * 3.0, np.sin(ang) * 2.4, 0.3])
                pts = [root + d * L_ * t + np.array([0, 0, 2.2 * np.sin(np.pi * t) - 1.4 * t * t + 0.7 * np.sin(5 * t + j)])
                       for t in np.linspace(0, 1, 7)]
                sc.chain(pts, np.linspace(0.5, 0.12, 7), BONE_, k=0.15)
                ribs.append(pts)
            for a, b in zip(ribs[:-1], ribs[1:]):  # membrane between neighbouring bones: chains of flat ellipsoids
                for t in range(1, 7):
                    p, q = a[t], b[t]
                    m = (p + q) / 2
                    w = np.linalg.norm(q - p)
                    along = unit(q - p)
                    nrm = unit(np.cross(along, unit(a[t] - a[t - 1])))
                    if nrm[2] < 0:
                        nrm = -nrm
                    sc.ellipsoid(m - nrm * 0.1 * t / 6, (w * 0.62, 1.3, 0.16), TOP if t % 2 else TOP_DK,
                                 axes=(along, np.cross(nrm, along)), k=0.4)
            for t in range(1, 6):  # ragged trailing hooks at the bone tips
                tip = ribs[t - 1][-1]
                sc.capsule(tip, tip + unit(tip - ribs[t - 1][-2]) * 0.9 + (0, 0, -0.5), 0.14, 0.06, BONE_, k=0.05)
        # head: blunt front with cephalic hooks, a cluster of eyes and a hooked mouth underneath
        Hf = O + np.array([0, -6.0, -0.2])
        sc.ellipsoid(Hf, (2.6, 1.6, 1.3), TOP, k=0.6)
        for s in (-1, 1):
            sc.chain([Hf + (s * 2.0, -0.6, 0), Hf + (s * 2.6, -2.4, -0.2), Hf + (s * 1.8, -3.4, -0.9), Hf + (s * 1.0, -3.2, -1.6)],
                     [0.55, 0.42, 0.28, 0.1], TOP_DK, k=0.2)  # horn-like lobes curled down
        for (x, y, z, r) in ((0, -1.3, 1.0, 0.42), (-0.8, -1.0, 0.9, 0.32), (0.85, -1.05, 0.85, 0.35), (-0.4, -1.5, 0.45, 0.25),
                             (0.5, -1.45, 0.4, 0.28), (-1.4, -0.6, 0.7, 0.22), (1.35, -0.55, 0.65, 0.24)):
            sc.sphere(Hf + (x, y, z), r, EYE, k=0.08, mat="glow")
        M = Hf + np.array([0, -0.8, -1.2])
        sc.ellipsoid(M, (1.8, 0.8, 0.45), GUM, k=0.2)
        for x in np.linspace(-1.5, 1.5, 9):
            h = 1 - (x / 1.8) ** 2
            tooth(sc, M + (x, -0.3 * h, 0.25), (0, -0.3, -1), 0.55 * h + 0.25, 0.13)
        # tail: long whip ending in a barb, curling under
        tl = catmull([O + (0, 5.5, 0), O + (0.8, 10.0, -1.0), O + (-1.5, 13.0, -4.0), O + (-0.5, 12.0, -7.5),
                      O + (1.8, 10.5, -8.5)], 16)
        sc.chain(tl, np.linspace(1.0, 0.2, len(tl)), TOP_DK, k=0.3)
        e, dd = tl[-1], unit(tl[-1] - tl[-2])
        sc.octa(e + dd * 0.5, 0.45, 2.0, BONE_, k=0.05)
    flight_stand(sc, tilt(O + (0, 1.0, -1.0)))
    return _fig(tilt(Hf))


# ---------------------------------------------------------------- plague ogre
def plague_ogre(sc):
    """A hulking, rotting ogre-thing: bloated, pustuled, wrapped in filthy bandages, dragging a rusted cleaver.
    One eye milked over; tusks brown; something wrong under the skin."""
    SKIN, SKIN_DK, BOIL, SORE, BANDAGE, RAG, RUST = ("#8a9468", "#5e6a44", "#d8d050", "#9a3a2a", "#c8b890", "#4a3e2a",
                                                     "#7a4a2a")
    BOIL_R = "#b02a22"
    std_material(sc); sc.material("gloss", BOIL, SORE, BOIL_R); sc.material("metal", RUST)
    sc.texture((0.06, 2.5, 0), SKIN)
    base(sc, ground="#4a4434", rock="#5e5644", rocks=[(7.5, 5.0, 1.6, 1.3, 0.6)])
    with sc.part("base"):
        splat(sc, np.array([-3.0, -4.0, 4.0]), (0, 0, 1), 2.2, "#5a5a2a", seed=21, density=0.15)  # a puddle of muck
    with sc.scaled(1.32):
        f = Figure(sc, SKIN, build="heavy", lean=0.32, drop=1.0, head_turn=-0.2, head_tilt=0.15, eye="#c8c0a0", nose=1.4)
        legs(f, WIDE)
        f.torso()
        sc.ellipsoid(f.t(0, -1.6, 18.4), (3.0, 2.4, 2.6), SKIN, k=0.8)  # the bloated belly
        sc.ellipsoid(f.t(0.8, 1.6, 24.0), (2.4, 1.6, 1.6), SKIN, k=0.8)  # hunched hump
        for (x, y, z, r) in ((1.6, -3.6, 19.0, 0.55), (-1.2, -3.8, 17.8, 0.45), (0.4, -3.9, 20.6, 0.4), (2.4, 2.4, 24.0, 0.6),
                             (-2.2, -1.6, 22.4, 0.45), (1.0, 2.6, 25.2, 0.4), (-0.6, -3.2, 21.8, 0.35)):
            q = sc.surface(f.t(x, y * 3, z), -unit(np.array([x * 0.3, y, 0])), reach=12)
            if q is not None:
                sc.sphere(q, r, BOIL, k=0.15, mat="gloss")
                splat(sc, q + unit(q - f.t(0, 0, z)) * 0.6, unit(q - f.t(0, 0, z)), r * 1.8, SORE, seed=int(z * 10),
                      density=0.1, mat=None)
        # loincloth: hangs along the torso's lean from a rag wrap gathered tight round the hips, so it hugs the waist
        sc.ellipsoid(f.J["pelvis"] + [0, -0.1, 0.35], (2.0 * f.w + 0.35, 1.85, 1.5), RAG, k=0.6, noise=(0.06, 3, 0))
        skirt(sc, f, 17.4, 12.9, 2.45, 3.0, RAG, folds=6, famp=0.4, shell=0.16, expo=1.4, k=0.5, squash=1.15,
              noise=(0.08, 3, 0))
        f.belt(17.0, LEATHER_DK, RUST, thick=0.5)
        place_hand(f, R, f.J["shoulderR"] + (-1.0, -2.6, -7.8), (0, -0.4, -1), (1, 0, 0), "grip", pole=(-1, 0.3, 0))
        arm_down(f, L, "open", out=1.6)
        for s_ in (R, L):
            wr, el = f.J["wrist" + s_], f.J["elbow" + s_]
            for t in (0.25, 0.45, 0.65):  # bandage wraps
                sc.torus(el + (wr - el) * t, wr - el, 0.62, 0.18, colour=BANDAGE, k=0.1, noise=(0.03, 6, 0))
        for t in (0.3, 0.5):
            kn, an = f.J["kneeL"], f.J["ankleL"]
            sc.torus(kn + (an - kn) * t, an - kn, 0.78, 0.2, colour=BANDAGE, k=0.1)
        rng = np.random.default_rng(17)
        segs = [("shoulderR", "elbowR", 4), ("elbowR", "wristR", 3), ("shoulderL", "elbowL", 4), ("elbowL", "wristL", 3),
                ("kneeR", "ankleR", 3), ("kneeL", "ankleL", 2), ("hipR", "kneeR", 2), ("hipL", "kneeL", 2)]
        spots = [(f.J[a] + (f.J[b] - f.J[a]) * rng.uniform(0.15, 0.85), n) for a, b, n in segs for _ in range(n)]
        spots = [(p, 1) for p, _ in spots]
        spots += [(f.t(rng.uniform(-2, 2), rng.uniform(-1.5, 2.0), rng.uniform(17.5, 25.5)), 0) for _ in range(16)]
        for p, limb_ in spots:  # red boils all over: arms, legs, back, flanks, shoulders
            d = unit(rng.normal(size=3) * (1, 1, 0.4))
            if limb_ and p[2] > 12.6 and p[2] < 17.6:
                continue  # under the loincloth
            q = sc.surface(p + d * 6, -d, reach=7)
            if q is None or q[2] < 4.5 or 12.6 < q[2] < 17.4:
                continue
            r = rng.uniform(0.2, 0.48)
            sc.sphere(q, r, BOIL_R if rng.random() < 0.7 else SORE, k=0.12, mat="gloss")
            if rng.random() < 0.55:
                sc.sphere(q + d * r * 0.75, r * 0.38, BOIL, k=0.05, mat="gloss")  # a yellow head on it
        g, ax = f.J["gripR"], unit(f.J["gripaxisR"])
        sc.capsule(g - ax * 0.9, g + ax * 1.0, 0.3, None, WOOD_DK, k=0.05)
        w, _ = perp_frame(ax)
        blade_c = g + ax * 3.2 + w * 0.0
        sc.box(blade_c, (0.16, 2.2, 1.6), 0.1, RUST, axes=(np.cross(ax, (0, 1, 0)) if abs(ax[1]) < 0.9 else (1, 0, 0), ax),
               k=0.05)  # cleaver
        sc.sphere(blade_c + ax * 1.2, 0.5, None, op="s", k=0.05)  # notch
        with sc.dense(1.6):
            f.head(ears=True)
            hp = f.hp
            sc.ellipsoid(hp(0, -0.6, -0.9), (1.35, 1.1, 0.8), SKIN, k=0.5)  # heavy jaw
            for x in (-1, 1):
                sc.capsule(hp(x * 0.6, -1.4, -1.05), hp(x * 0.75, -1.7, -0.2), 0.22, 0.08, "#a89060", k=0.05)  # tusks
            sc.ellipsoid(hp(0, -0.5, 0.85), (1.45, 1.4, 0.7), SKIN_DK, k=0.4)  # brow
            sc.sphere(hp(0.62, -1.38, 0.15), 0.26, "#e8e8e0", k=0.05)  # the milked-over eye
            for (x, z, r) in ((-0.9, 0.9, 0.3), (0.5, 1.2, 0.25), (1.2, -0.4, 0.22)):
                sc.sphere(hp(x, -1.0, z), r, BOIL, k=0.1, mat="gloss")
            f.brows("#2a2418", 1.2)
            sc.chain([hp(0.3, -1.7, -1.25), hp(0.35, -1.9, -2.0), hp(0.3, -1.95, -2.6)], [0.12, 0.1, 0.16], DROOL, k=0.05,
                     mat="gloss")
    scale_joints(f, 1.32)
    return f


# ---------------------------------------------------------------- lich
def lich(sc):
    """A lich in rotted finery: skull crowned, sockets burning, a bony hand raised with a cold flame, the other on
    a staff that holds its phylactery. Robes hang tattered over nothing."""
    ROBE_, ROBE_DK, TRIM, FLAME, CORE = "#2a1e3a", "#140e1e", "#b8962a", "#7affd8", "#e8fff8"
    std_material(sc); sc.material("satin", ROBE_, ROBE_DK); sc.material("metal", TRIM, GOLD)
    sc.material("glow", FLAME, CORE)
    base(sc, ground="#2e2c30", rock="#46424a", rocks=[(-7, 4.5, 1.6, 1.3, 0.6), (6.8, -4.5, 1.0, 0.8, 0.4)])
    with sc.part("base"):
        for (x, y, a) in ((-4.0, -6.0, 0.3), (5.0, 5.5, -0.5)):  # scattered bones
            sc.capsule((x, y, 3.25), (x + 1.6 * np.cos(a), y + 1.6 * np.sin(a), 3.25), 0.22, None, BONE, k=0.1)
    f = Figure(sc, BONE, build="slim", lean=0.05, head_tilt=-0.08, head_turn=0.15)
    skeleton_body(sc, f, IDLE)
    robe(sc, f, ROBE_, r0=5.6, folds=9, famp=0.55, trim=TRIM)
    with sc.detail(0.15):  # tattered hem: rags hanging lower here and there
        rng = np.random.default_rng(31)
        for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):
            d = np.array([np.cos(a), np.sin(a), 0])
            L_ = rng.uniform(0.6, 1.8)
            sc.box(d * 5.55 + (0, 0, 3.3 + L_ * 0.4), (0.5, L_ * 0.5, 0.08), 0.05, ROBE_DK,
                   axes=(np.cross((0, 0, 1), d), (0, 0, 1)), k=0.2)
    cape(sc, f, ROBE_DK, z0=3.6, r0=6.2, high=True)
    hold_shaft(f, R, f.J["shoulderR"] + (-1.4, -2.4, -3.0), (0, 0, 1), (1, 0, 0), pole=(-1, 0.3, -1))
    place_hand(f, L, f.J["shoulderL"] + (1.6, -3.6, 1.4), (0, -0.3, 1), (0, -1, 0.2), "open", pole=(1, 0.2, -1))
    for s_ in (R, L):
        f.sleeve(s_, ROBE_, thick=0.3, flare=0.9, to=0.7, cuff=TRIM)
    g = f.J["gripR"]
    lo, hi = shaft(sc, g, (0, 0, 1), g[2] - 3.1, 32.0 - g[2], 0.22, WOOD_DK)
    for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):  # claw cradling the phylactery
        d = np.array([np.cos(a), np.sin(a), 0])
        sc.chain([hi, hi + d * 0.9 + (0, 0, 0.7), hi + d * 0.6 + (0, 0, 2.0), hi + d * 0.1 + (0, 0, 2.5)],
                 [0.16, 0.14, 0.1, 0.06], "#5a5a62", k=0.06, mat="metal")
    sc.octa(hi + (0, 0, 1.3), 0.62, 1.6, FLAME, k=0.05, mat="glow")  # phylactery
    w = f.J["wristL"]
    sc.capsule(w + (0, -0.8, 1.4), w + (0.2, -0.9, 3.4), 0.6, 0.1, FLAME, k=0.5, mat="glow", sharp=0.3)  # cold flame
    sc.sphere(w + (0, -0.8, 1.6), 0.6, CORE, k=0.5, mat="glow", sharp=0.3)
    SK = 1.3  # a big, heroic skull: the lich is all skull
    hc = f.J["head"]
    up_ = unit(f.hp(0, 0, 1) - hc)
    hp = lambda x, y, z: f.hp(x * SK, y * SK, z * SK) + up_ * 0.45  # noqa: E731  head space, scaled and raised
    from skeletons import bone_skull
    with sc.dense(2.0):  # an anatomical skull (deep orbits, cheek arches, nasal cavity, teeth), not a cartoon one
        hf = head_frame(f, 1.55 * SK)
        SF = Frame(hc + (f.hp(0, 0.2, 0) - hc) * SK + up_ * 0.45, hf.f, hf.u, hf.s)
        bone_skull(sc, SF, BONE, dark="#0d0d0d", gape=0.05)
    for s_ in (-1, 1):  # dark, deep sockets: a black filler at the back of each orbit
        sc.sphere(SF(s_ * 0.36, 0.6, 0.03), 0.24 * SF.s, "#0d0d0d", k=0.02, sharp=1.0, mat="matte")
        # a cold pinprick burning deep in each socket, not a lit-up eyeball
        sc.sphere(SF(s_ * 0.36, 0.83, 0.03), 0.07 * SF.s, FLAME, k=0.02, sharp=1.0, mat="glow")
    for i, a in enumerate(np.linspace(-1.3, 1.3, 7)):  # spiked crown
        d = np.array([np.sin(a), -np.cos(a), 0])
        b = hp(0, 0.2, 1.0) + d * 1.45 * SK
        sc.capsule(b, b + np.array([0, 0, 1.3 if i % 2 else 0.75]) + d * 0.25, 0.22, 0.06, GOLD, k=0.05, mat="metal")
    sc.torus(hp(0, 0.2, 1.05), (0, 0, 1), 1.5 * SK, 0.22, colour=GOLD, k=0.06)
    sc.torus(f.J["neck"] + (0, 0.2, -0.4), (0, 0.2, 1), 1.6, 0.5, colour=ROBE_DK, k=0.2)  # high collar
    return f


# ---------------------------------------------------------------- skeleton with a blunderbuss
def blunderbuss(sc, g, d, u, wood=WOOD, metal=BRASS):
    """Flintlock blunderbuss: g = the right-hand grip at the wrist of the stock, d = muzzle direction."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    v = np.cross(d, u)
    sc.box(g - d * 1.5 - u * 0.25, (0.32, 1.5, 0.48), 0.2, wood, axes=(v, unit(d + u * 0.25)), k=0.15)  # butt
    sc.capsule(g - d * 0.2, g + d * 2.6 + u * 0.35, 0.3, 0.26, wood, k=0.1)  # stock and fore-end
    sc.capsule(g + d * 0.4 + u * 0.55, g + d * 6.4 + u * 0.55, 0.24, 0.28, metal, k=0.06)  # barrel
    sc.cylinder(g + d * 6.6 + u * 0.55, d, 0.75, 0.25, 0.1, metal, k=0.1)  # the flared bell
    sc.cylinder(g + d * 6.75 + u * 0.55, d, 0.5, 0.3, 0.1, None, op="s", k=0.05)
    sc.box(g + d * 0.5 + u * 0.75 + v * 0.3, (0.12, 0.3, 0.25), 0.05, IRON, axes=(v, d), k=0.03)  # lock
    sc.capsule(g + d * 0.6 + u * 0.95 + v * 0.3, g + d * 0.4 + u * 1.35 + v * 0.3, 0.07, None, IRON, k=0.02)  # hammer
    for t in (1.8, 3.6, 5.2):
        sc.torus(g + d * t + u * 0.55, d, 0.27, 0.06, colour=metal, k=0.02)
    return g + d * 2.4 + u * 0.15


def skeleton_blunderbuss(sc):
    """A skeleton sea-dog in a rotted coat and tricorn, blunderbuss shouldered and aimed, jaw hanging in a grin."""
    COAT, COAT_DK, HAT, GHOST = "#3a2a3a", "#22182a", "#1a1414", "#5effc8"
    std_material(sc); sc.material("satin", BONE, COAT); sc.material("glow", GHOST); sc.material("metal", BRASS)
    base(sc, ground="#6a6050", rock="#7a7060", rocks=[(-7, 4.5, 1.6, 1.2, 0.6)], tufts=[(6.5, 5, 4, 1.0)])
    with sc.part("base"):  # sand and a bit of wreck
        sc.box((5.6, -4.0, 3.2), (2.0, 0.45, 0.25), 0.1, WOOD_DK, axes=((0.8, 0.6, 0), (-0.6, 0.8, 0)), k=0.1)
    f = Figure(sc, BONE, build="slim", head_tilt=0.32, head_turn=-0.12, lean=0.1)
    pose = (((-2.4, 0.6, 9.8), (-2.8, 1.8, 4.1), (-0.4, -1, 0)), ((2.2, -2.0, 10.0), (2.5, -2.4, 4.1), (0.3, -1, 0)))
    skeleton_body(sc, f, pose)
    d = unit((0.07, -1, 0.03))
    GS = 1.45  # a heroic, oversized blunderbuss
    butt = f.J["shoulderR"] + np.array([0.9, -0.9, 0.5])  # butt in the shoulder pocket, sighting down the barrel
    g = butt + d * 3.0 * GS + np.array([0, 0, 0.25])
    with sc.scaled(GS, g):
        blunderbuss(sc, g, d, (0, 0, 1))
    fore = g + d * 1.7 * GS + np.array([0, 0, 0.15 * GS])
    place_hand(f, R, g, d, (0.6, 0, -0.8), "grip", pole=(-1, 0.2, -0.3))
    place_hand(f, L, fore, unit(np.cross(d, (0, 0, 1))) * -1, (0, 0, 1), "grip", pole=(1, -0.2, -1))
    # rotted coat: open, long tails, ragged
    sc.cone(0, 0.6, 11.0, 23.8, 3.6, 2.4, COAT, folds=7, famp=0.4, shell=0.14, expo=1.1, k=0.3,
            clip=((0, -1, 0), (0, -0.8, 0)), clipk=0.2, noise=(0.08, 3, 0))
    for s_ in (R, L):
        f.sleeve(s_, COAT, thick=0.22, to=0.75, cuff=BRASS)
    sc.torus(f.J["neck"] + (0, 0.4, -0.6), (0, 0.3, 1), 1.9, 0.4, colour=COAT_DK, k=0.2)  # collar
    with sc.dense(2.0):
        beast_head(sc, "skull", head_frame(f, 1.55), BONE, dark="#0d0d0d")
    fwd = unit(f.hp(0, -1, 0) - f.J["head"])
    for s_ in (-1, 1):
        p_ = f.hp(s_ * 0.5, -1.0, 0.1)
        q = sc.surface(p_ + fwd * 3, -fwd)
        sc.sphere((q if q is not None else p_) - fwd * 0.25, 0.22, "#140f0c", k=0.02, sharp=1.0)  # dark socket, no glow
    # tricorn: low crown, brim cocked up into three walls meeting in points (one at the front)
    hc = f.hp(0, 0.1, 1.0)
    sc.ellipsoid(hc + (0, 0, 0.1), (1.45, 1.5, 0.8), HAT, k=0.2)
    sc.ellipsoid(f.hp(0, 0.1, 0.75), (2.0, 2.0, 0.14), HAT, axes=(f.hp(1, 0, 0) - f.J["head"], f.hp(0, 1, 0) - f.J["head"]),
                 k=0.2)
    for a in np.radians((90, 210, 330)):
        n_ = unit(f.hp(np.cos(a), np.sin(a), 0) - f.J["head"])
        t_ = unit(f.hp(-np.sin(a), np.cos(a), 0) - f.J["head"])
        c = f.hp(np.cos(a) * 1.1, np.sin(a) * 1.1, 1.25)
        sc.ellipsoid(c, (2.05, 0.15, 0.62), HAT, axes=(t_, unit(n_ * 1.0 + unit(f.hp(0, 0, 1) - f.J["head"]) * -0.35)),
                     k=0.12, sharp=0.95)
    return f


# ---------------------------------------------------------------- zombie gunner
def mgun(sc, P0, d, u, G="#2e2e30", W=WOOD):
    """Old belt-fed machine gun: perforated barrel jacket, box receiver, pistol grip, wooden stock, belt hanging."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    v = np.cross(d, u)
    ax = (v, d)
    sc.box(P0, (0.45, 1.7, 0.6), 0.15, G, axes=ax, k=0.05)  # receiver
    sc.capsule(P0 + d * 1.5, P0 + d * 6.2, 0.42, 0.4, G, k=0.05)  # jacket
    for t in np.linspace(2.0, 5.8, 6):
        sc.sphere(P0 + d * t + v * 0.4, 0.15, None, op="s", k=0.03)
    sc.capsule(P0 + d * 6.2, P0 + d * 7.0, 0.15, None, G, k=0.03)
    sc.box(P0 - d * 2.6 - u * 0.2, (0.3, 1.1, 0.45), 0.15, W, axes=(v, unit(d + u * 0.2)), k=0.1)  # stock
    sc.capsule(P0 - d * 0.6 - u * 0.4, P0 - d * 0.9 - u * 1.5, 0.22, 0.22, W, k=0.05)  # pistol grip
    sc.capsule(P0 + d * 1.8 + u * 0.4, P0 + d * 1.8 + u * 1.3, 0.1, None, G, k=0.03)  # carry handle post
    sc.capsule(P0 + d * 1.8 + u * 1.3, P0 + d * 0.2 + u * 1.3, 0.1, None, G, k=0.03)
    sc.capsule(P0 + u * 0.6, P0 + u * 1.3, 0.1, None, G, k=0.03)
    belt = catmull([P0 - v * 0.5, P0 - v * 1.8 - u * 1.2, P0 - v * 2.0 - u * 3.8 + d * 0.5, P0 - v * 1.2 - u * 6.0 + d * 1.6], 14)
    for i, p in enumerate(belt):
        sc.capsule(p - d * 0.35, p + d * 0.35, 0.13, None, BRASS if i % 2 == 0 else "#8a7030", k=0.03)
    sc.chain(belt, [0.12] * len(belt), "#3a3226", k=0.05)
    for b in (P0 + d * 6.0 - u * 0.4,):
        for s in (-1, 1):  # bipod legs flopping open
            sc.capsule(b, b - u * 1.8 + v * s * 0.9 + d * 0.4, 0.08, None, G, k=0.02)


def zombie_gunner(sc):
    """A zombie that has picked up a machine gun and has no idea: holding it by the jacket and the stock, upside down,
    muzzle wandering at the ground, head cocked in mild puzzlement."""
    SKIN, SHIRT, PANTS, HAIR = "#8e9a80", "#6a6458", "#3d4048", "#3a3228"
    std_material(sc); sc.material("metal", "#2e2e30", BRASS)
    base(sc, ground="#4f4a3c", rocks=[(-6.5, 5, 1.4, 1.1, 0.5)], tufts=[(6.5, 4, 5, 1.1)], grass="#5a5a33")
    with sc.part("base"):
        for (x, y) in ((4.6, -4.6), (5.6, -3.8), (3.8, -5.8)):  # dropped cartridges
            sc.capsule((x, y, 3.2), (x + 0.5, y + 0.3, 3.2), 0.12, None, BRASS, k=0.02)
    f = Figure(sc, SKIN, build="avg", lean=0.2, head_tilt=0.35, head_turn=0.55, eye="#e6e8c0", drop=0.4)
    f.leg(R, (-1.6, 0.2, 10.3), (-1.9, 1.2, 4.2), foot=(-0.5, -1, 0))
    f.leg(L, (2.0, -1.6, 10.2), (2.4, -1.9, 4.1), foot=(0.6, -1, 0))
    f.trousers(PANTS, thick=0.22, to=0.75)
    f.boots(LEATHER_DK, height=0.3)
    f.torso()
    f.shirt(SHIRT, thick=0.17, noise=(0.07, 4, 0))
    for p in ((1.2, -2.2, 20.2, 0.7), (-1.0, -2.0, 18.4, 0.55)):  # torn holes
        sc.sphere(f.t(*p[:3]), p[3], None, op="s", k=0.1)
    # the gun: upside down, carried across the body, muzzle drooping to the ground on the right
    d = unit((-0.75, -0.45, -0.5))
    P0 = f.t(0.4, -3.4, 17.6)
    u = np.array([0, 0.2, -1.0])  # top facing down: it's upside down
    mgun(sc, P0, d, u)
    hold_shaft(f, R, P0 + d * 3.6, d, (0, 0, 1), pole=(-1, 0.3, -1))  # grabbing the hot jacket
    place_hand(f, L, P0 - d * 2.4 + u * -0.6, unit(-d + (0, 0, -0.3)), (0, -1, 0), "relaxed", pole=(1, 0.5, -1))
    f.sleeve(R, SHIRT, thick=0.15, to=0.45, noise=(0.07, 4, 0))
    f.sleeve(L, SHIRT, thick=0.15, to=0.6, noise=(0.07, 4, 0))
    f.head()
    f.brows("#3a3a30", 0.6)
    f.hair("short", HAIR)
    sc.sphere(f.hp(0.9, -0.6, 0.9), 0.55, None, op="s", k=0.1)  # scalp wound
    sc.ellipsoid(f.hp(0, -1.45, -0.95), (0.45, 0.2, 0.25), None, op="s", k=0.1)  # slack mouth hanging open
    from risen import sunk_sockets
    sunk_sockets(sc, f, SKIN)  # deep dark sockets, dull eyes sunk far back
    return f


# ---------------------------------------------------------------- seven-armed figure
def seven_arms(sc):
    """Something wearing a person's shape: tall, hairless, cold blue, wrapped in a high-collared black gown, with
    five extra arms worming out of its back at wrong angles, every fingertip wet red. Asymmetric on purpose."""
    SKIN, RED, GOWN, GOWN_DK = "#6f93c9", "#c8141e", "#24242a", "#141418"
    std_material(sc); sc.material("satin", GOWN, GOWN_DK); sc.material("gloss", RED)
    base(sc, ground="#4e4c48", rock="#625e58", rocks=[(-7, 5, 1.3, 1.0, 0.5)])
    f = Figure(sc, SKIN, build="slim", head_tilt=0.12, head_turn=0.25, lean=0.06, nose=0.8, eye="#06060a")
    legs(f, (((-1.5, -0.6, 10.4), (-1.7, -0.3, 4.1), (-0.3, -1, 0)), ((1.5, -0.6, 10.4), (1.7, -0.3, 4.1), (0.3, -1, 0))))
    f.torso(colour=GOWN, chest=False)
    sc.cone(0, 0.2, 3.3, 23.0, 4.2, 2.6, GOWN, folds=7, famp=0.35, shell=0.16, expo=1.15, k=0.3, noise=(0.04, 4, 0))
    hc = f.J["head"]  # tall collar standing up round the jaw
    sc.ellipsoid(hc + (0, 0.5, -2.2), (2.2, 1.9, 1.9), GOWN_DK, shell=0.12, k=0.2, sharp=0.9,
                 clip=((0, -1, 0.15), hc + (0, -0.6, 0)), clip2=((0, 0, -1), hc + (0, 0, -3.4)), clipk=0.1)
    tips_all = []
    # its own two arms: one hanging slack, one with fingers resting on its lips
    place_hand(f, R, f.J["shoulderR"] + (-0.7, -1.0, -6.6), (0, -0.15, -1), (1, 0, 0), "relaxed", pole=(-1, 0.4, 0))
    lip_fd, lip_palm = unit((-0.25, 0.1, 1)), (0, 1, 0)
    place_hand(f, L, f.hp(0.35, -2.1, -1.1), lip_fd, lip_palm, "relaxed", pole=(1, 0.3, -1))
    tips_all += finger_tips(f, R, f.J["wristR"], (0, -0.15, -1), (1, 0, 0), "relaxed")
    tips_all += finger_tips(f, L, f.J["wristL"], lip_fd, lip_palm, "relaxed")
    for s_ in (R, L):
        f.sleeve(s_, GOWN, thick=0.18, to=0.8)
    # five more from the back, at different heights, none matching
    extra = [(R, (-2.3, 0.9, 22.0), (-5.6, -1.5, 20.5), (-4.0, -4.8, 19.0), (0.6, -0.6, -0.3), "relaxed"),
             (L, (2.2, 1.1, 20.5), (4.8, 1.2, 16.0), (5.2, -0.8, 12.6), (0.1, -0.4, -1), "open"),
             (R, (-1.4, 1.4, 24.0), (-3.2, 2.8, 28.5), (-1.6, 1.0, 31.0), (0.3, -0.8, -0.4), "relaxed"),
             (L, (1.6, 1.5, 23.0), (3.6, 3.6, 25.5), (5.8, 2.0, 28.0), (0.5, -0.2, 0.8), "open"),
             (R, (-1.8, 0.6, 18.5), (-4.6, -0.6, 15.0), (-2.4, -3.2, 13.0), (0.7, -0.5, -0.2), "relaxed")]
    for s_, root, el, wr, fd, style in extra:
        root, el, wr = f.t(*root), np.array(el, float), np.array(wr, float)
        sc.capsule(root, el, 0.62, 0.48, SKIN, k=0.4, sharp=0.97)
        sc.sphere(el, 0.5, SKIN, k=0.2, sharp=0.97)  # knobbly elbow
        sc.capsule(el, wr, 0.48, 0.36, SKIN, k=0.3, sharp=0.97)
        palm = unit(np.cross(unit(fd), (1, 0, 0)))
        if palm[1] > 0:
            palm = -palm
        tips_all += hand_at(f, s_, wr, fd, palm, style)
        sc.ellipsoid(root, (0.9, 0.7, 0.9), GOWN_DK, k=0.3)  # where it tore through the gown
    for p, d in tips_all:  # fingertips wet red
        sc.sphere(p - d * 0.08, 0.13, RED, k=0.04)
    f.head()
    with sc.dense(1.5):  # hairless, no brows: smooth crown
        sc.ellipsoid(f.hp(0, 0.35, 0.55), (1.55, 1.75, 1.65), SKIN, k=0.3, sharp=0.97)
    return f


def limb_heap(sc):
    """A tangled mass of arms and legs knotted into one heap: mismatched skins, torn sleeves and trouser legs, one
    boot, a few belongings caught up in it (a pocket watch on its chain, a lantern, a lost shoe, a book)."""
    std_material(sc)
    SKINS = ("#d9a98a", "#8a5a3e", "#c9b2a0", "#a9ae9c", "#e6c3a8", "#6a4632", "#b88a6a")  # one corpse-grey
    CLOTH = ("#5a554c", "#6e6450", "#48505a", "#5e4c40", "#9a9282", "#4c5044")  # plain, faded workaday cloth
    sc.material("satin", *CLOTH)
    base(sc, ground="#4a4038", rock="#5a524a", radius=12.5, rocks=[(8.5, 6.5, 1.4, 1.1, 0.5)], tufts=[])
    rng = np.random.default_rng(13)
    f = Figure(sc, SKINS[0])
    core = np.array([0.4, 0.6, 11.0])
    spine = [np.array([0.3, 0.8, 8.0]), np.array([0.6, 0.4, 11.5]), np.array([0.0, 0.9, 15.0])]
    for i, c0 in enumerate(spine):  # a small knot of flesh and cloth at each level
        for j in range(2):
            c = c0 + rng.normal(0, 0.9, 3)
            col = CLOTH[(i * 2 + j) % len(CLOTH)] if j else SKINS[(i + j) % len(SKINS)]
            sc.ellipsoid(c, tuple(rng.uniform(1.6, 2.4, 3)), col, k=1.2, noise=(0.06, 4, i * 2 + j))
    for i in range(18):  # limb segments crossing through the knot, so it reads as limbs rather than lumps
        c = spine[i % 3] + rng.normal(0, 0.8, 3)
        d = unit(rng.normal(size=3))
        ln = rng.uniform(2.2, 3.2)
        r_ = rng.uniform(0.6, 1.0)
        col = SKINS[rng.integers(len(SKINS))] if i % 3 else CLOTH[rng.integers(len(CLOTH))]
        sc.capsule(c - d * ln, c + d * ln, r_, r_ * 0.8, col, k=0.4, sharp=0.95)
        sc.sphere(c + d * ln * rng.choice([-1, 1]), r_ * 0.95, col, k=0.3, sharp=0.95)  # a knee or elbow knuckle
    for i in range(3):  # torn cloth draped over the knot
        c = spine[i] + rng.normal(0, 0.6, 3)
        sc.ellipsoid(c, (2.8, 2.5, 2.2), CLOTH[(i * 2 + 1) % len(CLOTH)], shell=0.2, k=0.4, noise=(0.12, 5, i + 3),
                     clip=(unit(rng.normal(size=3)), c + rng.normal(size=3) * 0.4), clipk=0.2)

    def bend(a, d, ln):
        p = a + d * ln
        p[2] = max(p[2], 4.0)
        return p

    hands = []
    n_arms = 14
    for i in range(n_arms):  # arms reach out of the knot every which way, most clawing upward
        ang = 2 * np.pi * i / n_arms + rng.uniform(-0.25, 0.25)
        out = np.array([np.cos(ang), np.sin(ang), 0])
        sh = spine[i % 3] + out * rng.uniform(1.0, 2.0) + np.array([0, 0, rng.uniform(-1.2, 1.2)])
        d1 = unit(out + np.array([0, 0, rng.uniform(-0.3, 1.2)]) + rng.normal(0, 0.3, 3))
        el = bend(sh, d1, rng.uniform(3.2, 3.9))
        d2 = unit(d1 + rng.normal(0, 0.7, 3) + np.array([0, 0, 0.35]))
        d2[2] = max(d2[2], -0.15)
        d2 = unit(d2)
        wr = bend(el, d2, rng.uniform(3.0, 3.5))
        sk = SKINS[rng.integers(len(SKINS))]
        sc.capsule(sh, el, 0.8, 0.62, sk, k=0.35, sharp=0.97)
        sc.sphere(el, 0.62, sk, k=0.3, sharp=0.97)
        sc.capsule(el, wr, 0.6, 0.43, sk, k=0.3, sharp=0.97)
        if rng.random() < 0.45:  # a torn sleeve on this one
            col = CLOTH[rng.integers(len(CLOTH))]
            end = el + (wr - el) * rng.uniform(0.0, 0.6)
            sc.capsule(sh, el, 1.02, 0.86, col, k=0.3, sharp=0.9, noise=(0.06, 5, i))
            sc.capsule(el, end, 0.86, 0.8, col, k=0.3, sharp=0.9, noise=(0.08, 5, i))
        fw = unit(d2 + rng.normal(0, 0.35, 3))
        fw[2] = max(fw[2], -0.2)
        fw = unit(fw)
        palm = unit(np.cross(fw, rng.normal(size=3)))
        style = ("open", "relaxed", "open", "fist", "grip")[rng.integers(5)]
        hand_at(f, R if i % 2 else L, wr, fw, palm, style, sk=sk)
        hands.append((wr, fw, palm, style, sk))
    feet = []
    for i in range(7):  # legs: five planted like a spider's to carry the knot, two kicking at the air from the top
        ang = 2 * np.pi * (i + 0.5) / 7 + rng.uniform(-0.3, 0.3)
        out = np.array([np.cos(ang), np.sin(ang), 0])
        kick = i in (1, 4)
        if kick:
            hip = spine[2] + out * 1.4
            kn = hip + out * 3.0 + np.array([0, 0, 3.6]) + rng.normal(0, 0.4, 3)
            an = kn + out * 1.8 + np.array([0, 0, 3.8])
        else:
            hip = spine[0] + out * 1.6 + np.array([0, 0, rng.uniform(0.0, 1.5)])
            kn = hip + out * 3.4 + np.array([0, 0, 2.0]) + rng.normal(0, 0.3, 3)
            an = np.array([*(hip[:2] + out[:2] * 7.2), 4.1])
        an[2] = max(an[2], 3.9)
        kn[2] = max(kn[2], 4.4)
        sk = SKINS[rng.integers(len(SKINS))]
        sc.capsule(hip, kn, 1.2, 0.82, sk, k=0.5, sharp=0.97)
        sc.sphere(kn, 0.78, sk, k=0.3, sharp=0.97)
        sc.capsule(kn, an, 0.76, 0.48, sk, k=0.3, sharp=0.97)
        if i % 3 != 2:  # trouser leg, rucked up to a different height on each
            col = CLOTH[(i + 2) % len(CLOTH)]
            t = rng.uniform(0.3, 1.0)
            sc.capsule(hip, kn, 1.45, 1.1, col, k=0.4, sharp=0.9, noise=(0.05, 5, i))
            sc.capsule(kn, kn + (an - kn) * t, 1.1, 1.0, col, k=0.3, sharp=0.9, noise=(0.07, 5, i))
        fd = unit(out * 0.8 + np.array([-out[1], out[0], 0]) * rng.uniform(-0.4, 0.4))
        if kick:
            fd = unit(out * 0.6 + np.array([0, 0, 0.2]) + np.array([-out[1], out[0], 0]) * 0.3)
        if fd[2] < -0.1:
            fd[2] = -0.1
            fd = unit(fd)
        c = an + fd * 0.85 + np.array([0, 0, -0.35])
        c[2] = max(c[2], 3.6)
        boot = i == 3
        col = "#2a1c14" if boot else sk
        sc.ellipsoid(c, (0.68, 1.5, 0.58), col, axes=(np.cross(fd, (0, 0, 1)) + 1e-6, fd), k=0.3, sharp=0.9)
        sc.sphere(an - fd * 0.2 + np.array([0, 0, -0.2]), 0.62, col, k=0.3, sharp=0.9)
        if boot:
            sc.capsule(an + np.array([0, 0, -0.3]), an + (kn - an) * 0.35, 0.82, 0.86, col, k=0.2, sharp=0.9)
        else:
            for t in (-0.36, -0.12, 0.12, 0.36):  # toes
                tip = c + fd * 1.45 + np.cross(fd, (0, 0, 1)) * t * 1.2
                sc.sphere(tip, 0.18, sk, k=0.1, sharp=0.97)
        feet.append(c)
    # belongings caught in the tangle
    wr, fw, palm, style, sk = max(hands, key=lambda h: h[0][2])  # the highest hand dangles a pocket watch
    links = [wr + fw * 1.1 + np.array([0.1 * np.sin(j), 0, -0.5 * j]) for j in range(6)]
    for a_, b_ in zip(links, links[1:]):
        sc.capsule(a_, b_, 0.07, None, "#c49a3a", k=0.02)
    w_ = links[-1] + np.array([0, 0, -0.6])
    sc.cylinder(w_, (0, 1, 0), 0.6, 0.15, 0.08, "#c49a3a", k=0.03)
    sc.cylinder(w_ - np.array([0, 0.16, 0]), (0, 1, 0), 0.5, 0.03, 0.01, "#f0ead8", k=0.01)
    lo = min(hands, key=lambda h: h[0][2])  # a lantern hooked on the lowest fingers, resting on the ground
    lc = np.array([lo[0][0] + lo[1][0] * 1.6, lo[0][1] + lo[1][1] * 1.6, 4.4])
    sc.capsule(lo[0] + lo[1] * 1.0, lc + np.array([0, 0, 1.3]), 0.08, None, "#2a2622", k=0.02)
    sc.cylinder(lc + np.array([0, 0, 1.15]), (0, 0, 1), 0.6, 0.12, 0.05, "#2a2622", k=0.03)
    sc.cylinder(lc - np.array([0, 0, 1.15]), (0, 0, 1), 0.65, 0.15, 0.05, "#2a2622", k=0.03)
    sc.capsule(lc - np.array([0, 0, 1.0]), lc + np.array([0, 0, 1.0]), 0.5, None, "#ffc860", k=0.1, mat="glow")
    sc.material("glow", "#ffc860")
    for x, y in ((0.45, 0.0), (-0.45, 0.0), (0.0, 0.45), (0.0, -0.45)):
        sc.capsule(lc + (x, y, -1.1), lc + (x, y, 1.1), 0.06, None, "#2a2622", k=0.02)
    # a lost shoe and a fallen book on the base, tucked against the heap
    sc.ellipsoid((-7.6, -5.4, 3.6), (0.7, 1.5, 0.55), "#5a2a1e", axes=((0.8, 0.6, 0), (-0.6, 0.8, 0)), k=0.2)
    sc.ellipsoid((-7.4, -5.0, 3.95), (0.45, 0.8, 0.3), None, axes=((0.8, 0.6, 0), (-0.6, 0.8, 0)), op="s", k=0.1)
    sc.box((6.8, -6.2, 3.45), (1.1, 1.5, 0.35), 0.1, "#4a3424", axes=((0.9, -0.4, 0), (0.4, 0.9, 0)), k=0.05)
    sc.box((6.85, -6.2, 3.45), (1.0, 1.42, 0.27), 0.05, "#e8e0cc", axes=((0.9, -0.4, 0), (0.4, 0.9, 0)), k=0.03)
    return _fig(spine[2] + np.array([0, 0, 1.0]))


HORRORS = {"limb_heap": limb_heap, "crawler": crawler, "mannequin": mannequin, "marionette": marionette, "nightmare": nightmare,
           "manta_horror": manta_horror, "plague_ogre": plague_ogre, "lich": lich,
           "skeleton_blunderbuss": skeleton_blunderbuss, "zombie_gunner": zombie_gunner, "seven_arms": seven_arms}
