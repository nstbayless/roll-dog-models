"""Aliens (sci-fi): alien_warrior, a hunched, digitigrade alien line soldier advancing behind a shouldered energy rifle.

Original design. Slate hide grown through with dark glossy carapace plates and dull alloy armour, a swept-back
bony crown and four eyes under a heavy V brow, a lipless mouth of needle teeth, three clawed four-jointed fingers
and a thumb. A cloth tabard hangs from the belt, painted with an angular script. The rifle is organic-mechanical
and asymmetric: a bony stock, a caged power cell on its right flank, vents on top, an emitter of coil rings round a
glowing core, a curved lower prong and a charged glow at the muzzle.
Read NOTES.md first.
"""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from monsters import Frame
from scene import unit, perp_frame
from squad import hold, paint, stroke, trot
from tombfolk import strip

HIDE, HIDE_DK = "#4b5560", "#343c46"
CARA, CARA_LT = "#3b3344", "#6a5a74"
ALLOY, ALLOY_DK = "#7c8590", "#3c424c"
CLOTH, GLYPH = "#6a2a1e", "#d8c79a"
GLOW, GLOW_HI = "#b06cff", "#ecdcff"
EYE, TEETH, MOUTH, CLAW = "#ff3a26", "#d8d0b8", "#2a0e14", "#1c181e"

S = 1.12  # a bit taller and heavier than a human mini


def rz(v, a):
    c, s_ = np.cos(a), np.sin(a)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


class AlienFigure(Figure):
    """Figure with three long, four-jointed clawed fingers and a clawed thumb."""
    A_FINGERS = ((0.3, (0.34, 0.27, 0.22, 0.17)), (0.0, (0.38, 0.29, 0.23, 0.18)), (-0.3, (0.32, 0.25, 0.2, 0.16)))
    A_POSES = {
        "open": ((0.1, 0.12, 0.1, 0.1), 0.15, "out"),
        "relaxed": ((0.35, 0.45, 0.4, 0.3), 0.06, "side"),
        "fist": ((1.2, 1.25, 1.1, 0.7), 0.0, "across"),
        "grip": ((0.95, 1.05, 1.0, 0.6), 0.0, "wrap"),
    }

    def hand(self, side, wrist, fwd, palm, style):
        sc, sk = self.sc, self.skin
        hs = 1.1
        with sc.dense(2.0):
            f = unit(fwd)
            palm = np.asarray(palm if palm is not None else [0, 0, -1] if abs(f[2]) < 0.7 else [0, -1, 0], float)
            n = unit(palm - f * palm.dot(f))
            s = np.cross(f, n) * (1 if side == R else -1)
            w = np.asarray(wrist, float)
            curls, splay, thumb = self.A_POSES[style]
            sc.box(w + f * 0.5 * hs, (0.46 * hs, 0.5 * hs, 0.18 * hs), 0.12 * hs, sk, axes=(s, f), sharp=0.97, k=0.15)
            sc.ellipsoid(w + f * 0.32 * hs + s * 0.26 * hs + n * 0.1 * hs, (0.26 * hs, 0.36 * hs, 0.16 * hs), sk,
                         axes=(s, f), sharp=0.97, k=0.15)
            r0 = 0.14 * hs
            for i, (off, segs) in enumerate(self.A_FINGERS):
                p = w + f * 0.98 * hs + s * off * hs - n * 0.02
                sc.sphere(p, r0 * 1.15, sk, sharp=0.97, k=0.08)
                d0 = unit(f + s * splay * (1 - i))
                ang, rad = 0.0, r0
                for j, ln in enumerate(segs):
                    ang += curls[j]
                    d = unit(d0 * np.cos(ang) + n * np.sin(ang))
                    q = p + d * ln * hs
                    sc.capsule(p, q, rad, rad * 0.9, sk, sharp=0.97, k=0.04)
                    if j < len(segs) - 1:
                        sc.sphere(q, rad * 1.02, sk, sharp=0.97, k=0.04)  # knobbed joints
                    p, rad = q, rad * 0.9
                d = unit(d0 * np.cos(ang + 0.35) + n * np.sin(ang + 0.35))
                sc.capsule(p - d * 0.05, p + d * 0.3, rad * 0.95, 0.04, CLAW, sharp=1.0, k=0.03, mat="gloss")
            tb = w + f * 0.22 * hs + s * 0.36 * hs + n * 0.05 * hs
            if thumb == "out":
                dirs = [unit(f * 0.55 + s * 0.75 + n * 0.25), unit(f * 0.75 + s * 0.6 + n * 0.1), unit(f * 0.85 + s * 0.45)]
            elif thumb == "side":
                dirs = [unit(f * 0.7 + s * 0.4 + n * 0.45), unit(f * 0.75 + s * 0.1 + n * 0.6), unit(f * 0.6 + n * 0.75)]
            elif thumb == "across":
                dirs = [unit(f * 0.7 + s * 0.2 + n * 0.65), unit(f * 0.35 - s * 0.55 + n * 0.75),
                        unit(f * 0.1 - s * 0.95 + n * 0.3)]
            else:
                dirs = [unit(f * 0.6 + s * 0.25 + n * 0.75), unit(f * 0.55 - s * 0.2 + n * 0.8),
                        unit(f * 0.35 - s * 0.55 + n * 0.75)]
            p, rad = tb, 0.18 * hs
            for d, ln in zip(dirs, (0.48, 0.34, 0.26)):
                q = p + d * ln * hs
                sc.capsule(p, q, rad, rad * 0.85, sk, sharp=0.97, k=0.06 if ln < 0.4 else 0.12)
                p, rad = q, rad * 0.85
            sc.capsule(p - d * 0.05, p + d * 0.25, rad * 0.95, 0.04, CLAW, sharp=1.0, k=0.03, mat="gloss")
        self.J["grip" + side] = w + f * 0.95 * hs + n * 0.42 * hs
        self.J["gripaxis" + side] = s


# ---------------------------------------------------------------- armour helpers
def frame_z(f, z):
    """Torso yaw (twist ramps in from the hips) at height z, and the torso's up axis (lean)."""
    return f.twist * float(np.clip((z - 16.3) / 7.6, 0.0, 1.0)), unit(np.array([0, -f.lean, 1.0]))


def facet_band(sc, f, z, rx, ry, hh, thick, colour, n=12, y0=0.0, flare=0.0, arc=None, rnd=0.1, mat=None):
    """A ring of flat bevelled plates round the torso at height z (an n-sided armour band on the ellipse rx, ry):
    crisp, angular armour that wraps. flare > 0 tilts each plate's lower edge outward (shingled lames).
    arc = (a0, a1) limits it to part of the ring (angle 0 = the figure's left, -pi/2 = the front)."""
    a0, a1 = arc if arc is not None else (-np.pi / 2, 1.5 * np.pi)
    da = (a1 - a0) / n
    tw, za0 = frame_z(f, z)
    for i in range(n):
        a = a0 + (i + 0.5) * da
        tl = np.array([-rx * np.sin(a), ry * np.cos(a), 0.0])
        chord = np.linalg.norm(tl) * da
        nl = unit(np.array([ry * np.cos(a), rx * np.sin(a), 0.0]))
        tv, nv = rz(unit(tl), tw), rz(nl, tw)
        za = unit(za0 - nv * flare)
        c = f.t(rx * np.cos(a), y0 + ry * np.sin(a), z) - nv * 0.25
        sc.box(c, (chord / 2 * 1.1, hh, thick + 0.25), rnd, colour, axes=(tv, za), k=0.03, sharp=1.0, mat=mat)


def slab(sc, c, along, out, half, colour, rnd=0.12, mat=None, deep=0.5):
    """A bevelled plate centred at c: long axis `along`, face normal roughly `out`; half = (across, along, thick).
    `deep` thickens it inward (the outer face stays put) so its underside sits inside the body: a plate whose
    underside hovers over a curved limb paints its colour onto the hide below it."""
    along = unit(along)
    out = unit(np.asarray(out, float) - along * np.dot(out, along))
    across = np.cross(along, out)
    c = np.asarray(c, float) - out * deep / 2
    sc.box(c, (half[0], half[1], half[2] + deep / 2), rnd, colour, axes=(across, along), k=0.03, sharp=1.0, mat=mat)


# ---------------------------------------------------------------- the rifle
RIFLE_SCALE = 1.3


def energy_rifle(sc, P0, d, u, scale=RIFLE_SCALE):
    """Bore through P0 along d, top toward u; pistol grip under P0 (as squad.gun), butt at P0 - 3.35 d before
    scaling. Drawn scaled about the pistol grip; the ventral foregrip spar runs under P0 + 2.6 d - 0.55 u."""
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    g = unit(u - d * 0.25)
    with sc.scaled(scale, pivot=P0 - g * 0.85), sc.detail(0.06), sc.tag("rifle"):
        _rifle(sc, P0, d, u)


def _rifle(sc, P0, d, u):
    v = np.cross(d, u)  # the rifle's right flank
    ax = (v, d)
    g = unit(u - d * 0.25)
    G = P0 - g * 0.85
    # pistol grip and a hooked bony trigger guard
    sc.capsule(P0 - u * 0.2, G - g * 0.55, 0.3, 0.27, CARA, k=0.08, sharp=1.0)
    sc.torus(P0 + d * 0.6 - u * 0.62, v, 0.34, 0.09, colour=CARA, k=0.03, sharp=1.0)
    # main housing (alloy), a grown carapace shell over its back half, set off to one side
    sc.box(P0 + d * 0.6 + u * 0.35, (0.5, 2.7, 0.62), 0.2, ALLOY_DK, axes=ax, k=0.05, sharp=1.0)
    sc.box(P0 - d * 0.4 + u * 0.95 - v * 0.08, (0.48, 2.2, 0.3), 0.2, CARA, axes=ax, k=0.05, sharp=1.0)
    for i in range(4):  # ribs on the shell
        sc.box(P0 - d * (1.8 - 0.8 * i) + u * 1.15, (0.44, 0.12, 0.16), 0.08, CARA_LT, axes=ax, k=0.03, sharp=1.0)
    # stock: a bony limb back to the shoulder pad, with a gap between it and its lower strut
    sc.chain([P0 - d * 1.4 + u * 0.45, P0 - d * 2.4 + u * 0.25, P0 - d * 3.2 + u * 0.0],
             [0.48, 0.44, 0.4], CARA, k=0.12, sharp=1.0)
    sc.chain([P0 - d * 1.2 - u * 0.2, P0 - d * 2.3 - u * 0.45, P0 - d * 3.15 - u * 0.5],
             [0.26, 0.24, 0.28], CARA, k=0.1, sharp=1.0)
    sc.box(P0 - d * 3.3 - u * 0.2, (0.46, 0.14, 0.78), 0.1, CARA_LT, axes=ax, k=0.05, sharp=1.0)
    # power cell in a cage on the right flank
    cc = P0 + d * 0.9 + u * 0.3 + v * 0.5
    sc.cylinder(cc, d, 0.36, 1.0, 0.12, GLOW, k=0.03, sharp=1.0, mat="glow")
    for t in (-0.95, -0.3, 0.3, 0.95):
        sc.torus(cc + d * t, d, 0.38, 0.1, colour=ALLOY, k=0.02, sharp=1.0)
    sc.box(cc + v * 0.32, (0.08, 1.05, 0.1), 0.04, ALLOY, axes=ax, k=0.02, sharp=1.0)
    # three vents on top, forward of the shell: glowing slots set into an alloy block
    sc.box(P0 + d * 2.3 + u * 0.95, (0.42, 0.75, 0.12), 0.08, ALLOY, axes=ax, k=0.03, sharp=1.0)
    for i in range(3):
        sc.box(P0 + d * (1.85 + 0.45 * i) + u * 1.06, (0.28, 0.1, 0.05), 0.03, GLOW, axes=ax, k=0.01, sharp=1.0,
               mat="glow")
    # ventral foregrip spar for the left hand
    sc.capsule(P0 + d * 1.7 - u * 0.5, P0 + d * 3.4 - u * 0.55, 0.3, 0.28, CARA, k=0.1, sharp=1.0)
    sc.box(P0 + d * 2.5 - u * 0.15, (0.22, 0.85, 0.3), 0.1, CARA, axes=ax, k=0.06, sharp=1.0)
    # emitter: a glowing core inside chunky coil rings, an alloy spine on top, a curved prong below
    sc.capsule(P0 + d * 3.0 + u * 0.3, P0 + d * 6.8 + u * 0.3, 0.3, 0.26, GLOW, k=0.03, sharp=1.0, mat="glow")
    for i, t in enumerate(np.linspace(3.6, 6.2, 5)):
        sc.torus(P0 + d * t + u * 0.3, d, 0.5 - 0.03 * i, 0.16, colour=ALLOY, k=0.02, sharp=1.0)
    sc.box(P0 + d * 4.7 + u * 0.88, (0.2, 1.8, 0.16), 0.08, ALLOY_DK, axes=ax, k=0.04, sharp=1.0)
    sc.chain([P0 + d * 2.6 - u * 0.3, P0 + d * 4.6 - u * 0.42, P0 + d * 6.4 - u * 0.28, P0 + d * 7.5 + u * 0.05],
             [0.26, 0.22, 0.16, 0.09], CARA, k=0.08, sharp=1.0)
    sc.torus(P0 + d * 6.85 + u * 0.3, d, 0.44, 0.17, colour=ALLOY, k=0.02, sharp=1.0)
    # the charged muzzle glow, thrusting forward
    m = P0 + d * 7.1 + u * 0.3
    sc.sphere(m, 0.42, GLOW_HI, k=0.06, sharp=0.95, mat="glow")
    for a, ln, r in ((0.0, 1.1, 0.24), (2.1, 0.7, 0.17), (4.0, 0.85, 0.19)):
        e = u * np.cos(a) + v * np.sin(a)
        sc.capsule(m, m + d * ln + e * 0.25, r, 0.06, GLOW_HI, k=0.06, sharp=0.95, mat="glow")


# ---------------------------------------------------------------- the head
def alien_head(sc, F):
    z = F.s
    with sc.dense(2.0), sc.detail(0.08):
        sc.ellipsoid(F(0, -0.4, 0.05), (1.0 * z, 1.5 * z, 0.92 * z), HIDE, k=0.3, sharp=0.95)        # cranium
        sc.ellipsoid(F(0, 0.8, -0.45), (0.78 * z, 1.1 * z, 0.6 * z), HIDE, k=0.4, sharp=0.95)        # muzzle
        sc.ellipsoid(F(0, 0.5, -0.92), (0.72 * z, 0.95 * z, 0.3 * z), HIDE, k=0.3, sharp=0.95)       # jaw, closed
        # a thin snarling mouth slit, a dark throat, small teeth set deep
        sc.ellipsoid(F(0, 1.45, -0.74), (0.5 * z, 0.5 * z, 0.075 * z), None, op="s", k=0.04)
        sc.ellipsoid(F(0, 1.12, -0.74), (0.44 * z, 0.4 * z, 0.06 * z), MOUTH, k=0.02, sharp=1.0)
        for i, a in enumerate(np.linspace(-0.8, 0.8, 6)):
            up_ = i % 2 == 0
            z0, z1 = (-0.68, -0.78) if up_ else (-0.82, -0.73)
            y = 1.0 + 0.45 * np.cos(a)
            sc.capsule(F(0.48 * np.sin(a), y - 0.05, z0), F(0.48 * np.sin(a), y, z1), 0.08, 0.03, TEETH, k=0.02,
                       sharp=1.0, mat="gloss")
        for s in (-1, 1):  # small tusks at the jaw corners
            sc.chain([F(s * 0.55, 1.1, -0.9), F(s * 0.66, 1.32, -0.78), F(s * 0.7, 1.45, -0.55)],
                     [0.1, 0.075, 0.03], TEETH, k=0.03, sharp=1.0)
        # helm crest: two plates meeting in a ridge, an arrowhead in plan swept forward to a point over the eyes,
        # sloping down over the temples; a blade runs back off the skull; cheek plates frame the jaw
        for s in (-1, 1):
            slab(sc, F(s * 0.45, 0.8, 0.72), F.d(-0.4 * s, 1, -0.45), F.d(s * 0.7, 0, 1),
                 (0.5 * z, 0.95 * z, 0.12 * z), CARA, deep=0.3)
            slab(sc, F(s * 0.5, -0.9, 0.95), F.d(0.1 * s, 1, 0.22), F.d(s * 0.7, 0, 1),
                 (0.52 * z, 1.15 * z, 0.12 * z), CARA, deep=0.3)
            slab(sc, F(s * 0.92, 0.75, -0.62), F.d(-0.35 * s, 1, 0.05), F.d(s, 0.2, -0.2),
                 (0.38 * z, 0.72 * z, 0.11 * z), CARA, deep=0.3)
        slab(sc, F(0, -0.4, 1.05), F.d(0, 1, -0.12), F.u, (0.13 * z, 1.9 * z, 0.13 * z), CARA_LT, rnd=0.06)
        slab(sc, F(0, -2.8, 0.5), F.d(0, 1, 0.45), F.u, (0.16 * z, 0.9 * z, 0.14 * z), CARA_LT, rnd=0.06)
        # recessed eye cluster: a dark slot under the brow, four glowing red eyes inside it
        sc.box(F(0, 1.55, 0.04), (0.58 * z, 0.5 * z, 0.13 * z), 0.06, None, axes=(F.r, F.f), op="s", k=0.04)
        sc.box(F(0, 1.0, 0.04), (0.55 * z, 0.3 * z, 0.12 * z), 0.05, MOUTH, axes=(F.r, F.f), k=0.02, sharp=1.0)
        for s in (-1, 1):
            for (x, zz, r) in ((0.24, 0.0, 0.12 * z), (0.52, 0.07, 0.095 * z)):
                q = sc.surface(F(s * x, 4.0, zz), -F.f, reach=6)
                if q is None:
                    continue
                sc.sphere(q - F.f * r * 0.3, r, EYE, k=0.02, sharp=1.0, mat="glow")


# ---------------------------------------------------------------- the soldier
def alien_warrior(sc):
    """Low and advancing behind a shouldered rifle aimed off to its right, the lead leg stepped forward, head down
    behind the sights. Heavy frame in a full armour system: a faceted cuirass, shingled belly lames, a skirt of
    tassets, angular layered pauldrons, plates on the thighs, knees, shins, upper arms and forearms."""
    sc.material("gloss", CARA, CARA_LT)
    sc.material("metal", ALLOY, ALLOY_DK)
    sc.material("glow", GLOW, GLOW_HI, EYE)
    sc.material("matte", CLOTH)
    sc.material("satin", TEETH)
    base(sc, ground="#3d3a42", rock="#5a5560", radius=12.5,
         rocks=[(-8.5, 5.0, 1.8, 1.4, 0.7), (7.5, 6.5, 1.3, 1.0, 0.5), (-6.0, -7.0, 1.0, 0.8, 0.4)])
    TW = -0.5  # chest and rifle turned to its right: the front view sees the rifle across the body
    with sc.scaled(S, pivot=(0, 0, 3.0)), sc.detail(0.15):
        f = AlienFigure(sc, HIDE, build="heavy", lean=0.45, drop=2.6, twist=TW)
        J = f.J
        J["head"] = f.t(-0.75, -0.55, 26.5)
        # digitigrade legs: thigh, a long shin back to a high hock, then the foot bones down to clawed toes
        legs = {L: ((2.1, -4.1, 10.0), (2.1, -2.4, 6.0), (1.9, -3.9, 3.5), (-0.2, -1, 0)),
                R: ((-2.4, 1.0, 9.2), (-2.9, 4.4, 6.2), (-3.0, 3.4, 3.5), (-0.45, -1, 0))}
        for side, (kn, hk, ball, fd) in legs.items():
            kn, hk, ball, fd = np.array(kn), np.array(hk), np.array(ball), unit(fd)
            f.leg(side, kn, hk, grounded=False)
            sc.sphere(hk, 0.68, HIDE, k=0.2)
            sc.capsule(hk, ball, 0.6, 0.5, HIDE, k=0.25)
            sc.ellipsoid(ball + (0, 0, -0.05), (0.75, 0.85, 0.5), HIDE, axes=(np.cross(fd, (0, 0, 1)), fd), k=0.25)
            sd = np.cross(fd, (0, 0, 1))
            for a in (-0.45, 0.0, 0.45):  # three toes
                e = unit(fd * np.cos(a) + sd * np.sin(a))
                t0 = ball + e * 0.5
                t1 = t0 + e * 0.8 + np.array([0, 0, -0.1])
                sc.capsule(t0, t1, 0.27, 0.22, HIDE, k=0.1)
                sc.chain([t1, t1 + e * 0.38 + np.array([0, 0, -0.15])], [0.18, 0.05], CLAW, k=0.03, mat="gloss")
            sc.chain([hk - fd * 0.3 + np.array([0, 0, -0.2]), hk - fd * 0.8 + np.array([0, 0, -0.9])], [0.24, 0.05],
                     CLAW, k=0.05, mat="gloss")  # spur behind the hock
            hip = J["hip" + side]
            th, sh_d, mt = unit(kn - hip), unit(hk - kn), unit(ball - hk)
            # heavy thigh and calf muscle over the rig's leg
            e1, e2 = perp_frame(th)
            sc.ellipsoid(hip + (kn - hip) * 0.45, (1.75, 1.75, np.linalg.norm(kn - hip) * 0.5), HIDE,
                         axes=(e1, e2), k=0.4)
            e1, e2 = perp_frame(sh_d)
            sc.ellipsoid(kn + (hk - kn) * 0.38, (1.1, 1.1, np.linalg.norm(hk - kn) * 0.4), HIDE, axes=(e1, e2), k=0.3)
            out = np.array([sgn(side), 0, 0])
            front = np.array([sgn(side) * 0.3, -1.0, 0.25])
            # thigh plate (alloy) over a chitin under-plate, a knee guard, a greave and a plate on the foot bones
            slab(sc, hip + (kn - hip) * 0.5 + unit(front - th * np.dot(front, th)) * 1.85, th, front,
                 (1.05, 2.0, 0.24), ALLOY)
            slab(sc, hip + (kn - hip) * 0.45 + unit(out - th * np.dot(out, th)) * 1.8, th, out,
                 (0.95, 1.8, 0.22), CARA)
            kf = unit(np.array([0, -1, 0.15]))
            slab(sc, kn + kf * 0.98, unit(th + sh_d), kf, (0.72, 0.8, 0.22), CARA_LT)
            sf = unit(np.array([0, -1, -0.6]) - sh_d * np.dot((0, -1, -0.6), sh_d))
            slab(sc, kn + sh_d * 2.3 + sf * 1.15, sh_d, sf, (0.62, 1.7, 0.2), ALLOY)
            mf = unit(np.array([0, -1, 0.4]) - mt * np.dot((0, -1, 0.4), mt))
            slab(sc, hk + mt * 1.3 + mf * 0.66, mt, mf, (0.48, 1.05, 0.16), CARA)
        f.torso(colour=HIDE, chest=False)
        # cuirass: a faceted chest band with alloy rims, a high collar, shingled belly lames, a belt and tassets
        facet_band(sc, f, 22.6, 3.2, 2.1, 1.35, 0.3, CARA, n=12, y0=0.3)
        facet_band(sc, f, 23.95, 3.25, 2.15, 0.14, 0.34, ALLOY, n=12, y0=0.3, rnd=0.06)
        facet_band(sc, f, 21.25, 3.0, 2.0, 0.14, 0.34, ALLOY, n=12, y0=0.25, rnd=0.06)
        facet_band(sc, f, 24.45, 2.35, 1.75, 0.45, 0.22, CARA, n=10, y0=0.45, flare=-0.35)
        for i, (z, rx, ry) in enumerate(((20.45, 2.8, 1.85), (19.45, 2.65, 1.75), (18.45, 2.55, 1.7))):
            facet_band(sc, f, z, rx, ry, 0.55, 0.24, CARA if i % 2 == 0 else ALLOY_DK, n=10, y0=0.1, flare=0.2)
        facet_band(sc, f, 17.55, 2.6, 1.8, 0.4, 0.26, ALLOY_DK, n=10, y0=0.1)
        facet_band(sc, f, 16.3, 2.95, 2.05, 1.15, 0.2, CARA, n=9, y0=0.1, flare=0.4)
        facet_band(sc, f, 15.25, 3.3, 2.4, 0.12, 0.22, ALLOY, n=9, y0=0.1, flare=0.4, rnd=0.05)
        fw = rz(np.array([0, 1.0, 0]), TW)
        # a keel down the chest; the alloy breast boss on the left with a clean glowing cell
        _, za = frame_z(f, 22.6)
        slab(sc, f.t(0, -1.9, 22.4), za, -fw, (0.28, 1.25, 0.22), ALLOY)
        with sc.dense(2.0), sc.detail(0.06):
            slab(sc, f.t(1.4, -2.0, 22.7), za, rz(np.array([0.35, -1, 0]), TW), (0.55, 0.55, 0.16), ALLOY)
        with sc.dense(2.0), sc.detail(0.06):
            slab(sc, f.t(1.4, -2.18, 22.7), za, rz(np.array([0.35, -1, 0]), TW), (0.3, 0.3, 0.08), GLOW, rnd=0.05,
             mat="glow")
        # back: a powerpack with a caged glowing cell, and a row of short dorsal spurs above it
        with sc.detail(0.06):
            sc.box(f.t(0, 2.7, 21.6), (1.35, 0.55, 1.5), 0.25, ALLOY_DK, axes=(rz(np.array([1.0, 0, 0]), TW), fw),
                   k=0.05, sharp=1.0)
            pc = f.t(0, 3.35, 21.6)
            sc.cylinder(pc, za, 0.42, 1.05, 0.12, GLOW, k=0.03, sharp=1.0, mat="glow")
            for dz in (-0.75, 0.0, 0.75):
                sc.torus(pc + za * dz, za, 0.45, 0.1, colour=ALLOY, k=0.02, sharp=1.0)
        for i, z in enumerate((24.2, 23.4)):
            p = f.t(0, 2.0 + 0.2 * i, z)
            sc.capsule(p, p + fw * 1.0 + np.array([0, 0, 0.5]), 0.28, 0.05, CARA_LT, k=0.05, sharp=1.0)
        # the glyph tabard: a narrow strip hanging from the belt front over the tassets
        with sc.tag("tabard"):
            p0 = f.t(-0.2, -2.05, 17.4)
            tab = strip(sc, [p0, p0 + (0, -0.75, -1.6), p0 + (0, -1.15, -3.6), p0 + (0.05, -1.3, -5.2)],
                        CLOTH, width=1.15, thick=0.12, up=(0, -1, 0), n=6, noise=(0.03, 5, 0))
        with sc.detail(0.05), sc.tag("glyphs"):
            rays = []
            for gi, t in enumerate((0.2, 0.45, 0.7)):
                k = int(t * (len(tab) - 1))
                c, nxt = tab[k], tab[min(k + 1, len(tab) - 1)]
                dn = unit(nxt - c)
                fwd_ = np.array([0, -1.0, 0])
                nrm = unit(fwd_ - dn * np.dot(fwd_, dn))
                acr = unit(np.cross(dn, nrm))
                o = c + nrm * 2.0
                strokes = [((-0.28, 0.0), (0.28, 0.0)), ((0.0, 0.0), (0.0, 0.75)),
                           ((-0.25, 0.4 + 0.1 * gi), (0.2, 0.65)), ((0.28, 0.0), (0.28, 0.3 + 0.15 * gi))]
                for (a0, b0), (a1, b1) in strokes[: 3 + gi % 2]:
                    rays += stroke(o + acr * a0 + dn * b0, o + acr * a1 + dn * b1, -nrm, width=0.12, side=dn)
            paint(sc, rays, colour=GLYPH, reach=3.0)
        # the rifle, butt in the right shoulder pocket, aimed along the turned chest
        d = rz(np.array([0.06, -1, 0.0]), TW)
        u = np.array([0, 0, 1.0])
        g = unit(u - d * np.dot(u, d) - d * 0.25)
        butt = J["shoulderR"] + rz(np.array([1.15, -1.0, 1.1]), TW)
        P0 = butt + d * 3.35 * RIFLE_SCALE - g * 0.85 * (RIFLE_SCALE - 1)
        hold(f, P0, d, u, fore=2.6, poleR=(-1, 0.3, -0.35), poleL=(0.3, 0, -1), scale=RIFLE_SCALE,
             girth=0.55 * RIFLE_SCALE)
        energy_rifle(sc, P0, d, u)
        # arm armour: an upper-arm plate, an angular vambrace with a glowing cell, an elbow spur
        for s_ in (R, L):
            sh, el, wr = J["shoulder" + s_], J["elbow" + s_], J["wrist" + s_]
            a, b = unit(el - sh), unit(wr - el)
            ou = np.array([sgn(s_), 0.0, 0.5])
            slab(sc, sh + (el - sh) * 0.55 + unit(ou - a * np.dot(ou, a)) * 1.15, a, ou, (0.75, 1.15, 0.2), CARA)
            vo = np.array([sgn(s_) * 0.5, -0.3, 1.0])
            vo = unit(vo - b * np.dot(vo, b))
            with sc.detail(0.06), sc.dense(2.0):
                sc.box(el + (wr - el) * 0.55, (1.15, 0.82, 0.8), 0.2, ALLOY,
                       axes=(b, np.cross(vo, b)), k=0.03, sharp=1.0)
                slab(sc, el + (wr - el) * 0.55 + vo * 0.82, b, vo, (0.3, 0.6, 0.08), GLOW, rnd=0.05, mat="glow")
            sc.chain([el - b * 0.2, el - b * 1.0 - a * 0.2], [0.34, 0.07], CARA_LT, k=0.06, sharp=1.0)
            # pauldron: three angular lames shingled down over the shoulder, bigger on the left
            big = 1.15 if s_ == L else 1.0
            yv = rz(np.array([0, 1.0, 0]), TW)
            for j in range(3):
                ov = rz(np.array([sgn(s_), 0, 0]), TW) * 1.0 + np.array([0, 0, 1.1 - 0.4 * j])
                xa = unit(np.cross(yv, ov))  # down the slope
                c = sh + rz(np.array([sgn(s_) * (0.4 + 0.42 * j), 0, 0]), TW) + np.array([0, 0, 0.55 - 0.5 * j])
                slab(sc, c, yv, ov, ((1.35 - 0.12 * j) * big, (1.65 - 0.15 * j) * big, 0.22),
                     CARA if j != 1 else ALLOY, rnd=0.1)
            top = sh + rz(np.array([sgn(s_) * 0.3, 0, 0]), TW) + np.array([0, 0, 0.85])
            slab(sc, top, yv, np.array([0, 0, 1.0]), (0.14, 1.5 * big, 0.2), CARA_LT, rnd=0.07)
            sc.capsule(top + yv * 0.9 + np.array([0, 0, 0.1]), top + yv * 1.8 + np.array([sgn(s_) * 0.2, 0, 0.65]),
                       0.22, 0.05, CARA_LT, k=0.05, sharp=1.0)
        # the head on a short, plated neck, thrust forward and down behind the sights
        F = Frame(J["head"], f.hp(0, -1, 0) - J["head"], f.hp(0, 0, 1) - J["head"], 1.2)
        for i in range(2):
            p = f.hp(0, 1.0 + 0.6 * i, -1.15 - 0.55 * i)
            slab(sc, p, F.d(0, -1, 1.1), F.d(0, -1, -0.9) * -1, (0.8, 0.55, 0.16), CARA)
        alien_head(sc, F)
    scale_joints(f, S, (0, 0, 3.0))
    return f


ALIENS = {"alien_warrior": alien_warrior}
