"""Selkie: one of the seal-folk caught mid-change, perched on a wave-washed rock with her sealskin half off."""
import numpy as np

from body import Figure, base, R, L
from scene import unit, perp_frame
from squad import place_hand
from characters2 import cape

SKIN, HAIR, EYE, BROW = "#cdc6be", "#262c30", "#2e2019", "#4a4642"
PELT, SPOT, PELT_LT, NOSE = "#a4a9aa", "#5c534b", "#c4c7c4", "#2e3236"
LINEN, HEM, KELP, KELP_DK = "#88aaa5", "#4d6c68", "#3e6550", "#30503f"
SEAL_EYE = "#16120f"
SEA, SEA_DK, FOAM, PEARL = "#3f6e64", "#2f5652", "#dfe3dd", "#ece6da"
ROCK, ROCK_DK, SHELL = "#575d64", "#4b5057", "#d6c5b8"


def flat_spot(sc, p, n, rng, colour=SPOT, s=1.0):
    """A low-contrast pelt spot laid flush on the surface at p (normal n)."""
    u, v = perp_frame(n)
    a = rng.uniform(0, np.pi)
    ax, ay = u * np.cos(a) + v * np.sin(a), u * -np.sin(a) + v * np.cos(a)
    rx, ry = rng.uniform(0.45, 0.65), rng.uniform(0.32, 0.45)
    rosette = rng.random() < 0.5
    offs = []
    for a_ in np.linspace(0, 2 * np.pi, 10, endpoint=False):  # the ring
        for f_ in ((0.75, 1.0) if rosette else (0.35, 0.7, 1.0)):
            offs.append((np.cos(a_) * rx * f_ + rng.uniform(-0.05, 0.05), np.sin(a_) * ry * f_))
    if not rosette:
        offs.append((0, 0))
    with sc.detail(0.12):
        for dx, dy in offs:
            o = p + (ax * dx + ay * dy) * s
            q = sc.surface(o + n * 1.0, -n, reach=2.0)
            if q is not None:
                sc.point(q, colour, 0.95)


def spots_on(sc, centre, rng, n, zr, ang, rad=8.0, s=1.0):
    """Probe `n` spots onto whatever lies round `centre` (z range zr, angles ang about +Y = 0)."""
    centre = np.asarray(centre, float)
    for _ in range(n):
        a, z = rng.uniform(*ang), rng.uniform(*zr)
        d = np.array([np.sin(a), np.cos(a), 0.0])
        q = sc.surface(np.array([centre[0], centre[1], z]) + d * rad, -d, reach=rad)
        if q is not None:
            flat_spot(sc, q, d, rng, s=s)


def sea_base(sc, rng):
    base(sc, ground=SEA_DK, rim="#22302f")
    with sc.part("base"):
        # the sea over the whole base, gently heaving
        sc.ellipsoid((0, 0, 3.0), (10.2, 10.2, 0.55), SEA, k=0.3, sharp=0.6, noise=(0.07, 1.6, 0), mat="gloss")
        # the rock: a weathered drum with a flat seat, and a lower shelf at the front-left for the raised foot.
        # It shapes the silhouette, so it (and everything on it) belongs to the figure part, not the base
        with sc.part("figure"):
            sc.ellipsoid((0.4, 0.3, 6.0), (4.9, 4.6, 7.0), ROCK, k=0.4, noise=(0.22, 1.2, 0),
                         clip=((0, 0, 1), (0, 0, 10.0)), clipk=0.4)
            sc.box((2.6, -3.5, 6.4), (2.0, 1.9, 3.6), 0.9, ROCK, k=0.6, noise=(0.18, 1.3, 0))
        sc.ellipsoid((-4.6, 3.6, 3.4), (2.2, 1.8, 1.6), ROCK_DK, k=0.5, noise=(0.15, 1.5, 0))  # a second, low stone
        sc.ellipsoid((5.2, -5.6, 3.2), (1.3, 1.1, 0.9), ROCK_DK, k=0.4, noise=(0.12, 1.8, 0))
        # rock pools on the top and the shelf: shallow scoops filled level with glossy water
        for (x, y, r) in ((-3.0, 2.0, 0.85), (3.4, 1.5, 0.6), (3.2, -4.3, 0.5)):
            top = 10.0
            with sc.part("figure"):
                sc.sphere((x, y, top + 0.55), r + 0.1, None, op="s", k=0.15)
                sc.ellipsoid((x, y, top - 0.3), (r, r * 0.85, 0.32), SEA, k=0.05, sharp=0.95, mat="gloss")
        # wavelets curling round the rock, crested with foam
        for a0, a1, rr, h in ((-2.6, -0.9, 6.6, 0.45), (-0.4, 1.0, 7.0, 0.4), (1.5, 2.9, 6.4, 0.42),
                              (3.4, 4.6, 8.2, 0.36), (-1.9, -0.2, 8.9, 0.3)):
            ts = np.linspace(a0, a1, 9)
            pts = [np.array([rr * np.cos(t), rr * np.sin(t), 3.35 + h * 0.4]) for t in ts]
            sc.chain(pts, [0.1] + [h] * 7 + [0.1], SEA, k=0.25, sharp=0.7, mat="gloss")
            crest = [p + (0, 0, h * 0.6) for p in pts[2:-2]]
            sc.chain(crest, [0.12] + [h * 0.55] * (len(crest) - 2) + [0.12], FOAM, k=0.2, sharp=0.85,
                     noise=(0.04, 4, 0))
        # foam lacing the foot of the rock
        ring = []
        for t in np.linspace(0, 2 * np.pi, 25):
            r_ = 5.0 + 0.25 * np.sin(3 * t)
            ring.append(np.array([0.4 + r_ * np.cos(t), 0.3 + r_ * np.sin(t) * 0.95, 3.5]))
        sc.chain(ring, [0.42 + 0.12 * np.sin(5 * i) for i in range(len(ring))], FOAM, k=0.3, sharp=0.8,
                 noise=(0.05, 3, 0))
        # shells and a mussel cluster
        for (x, y, z, a) in ((-6.2, -4.4, 3.5, 0.4), (6.8, 2.6, 3.5, 2.0), (-3.4, 3.1, 10.05, 1.1)):
            sc.group = "figure" if z > 5 else "base"  # the one up on the rock goes with the rock
            fwd = np.array([np.cos(a), np.sin(a), 0.0])
            sc.ellipsoid((x, y, z), (0.62, 0.52, 0.22), SHELL, axes=(fwd, np.cross([0, 0, 1], fwd)), k=0.1,
                         sharp=0.95)
            for t in np.linspace(-0.9, 0.9, 5):  # scallop ribs fanning from the hinge
                d = fwd * np.cos(t) + np.cross([0, 0, 1], fwd) * np.sin(t)
                sc.capsule((x, y, z + 0.12) - fwd * 0.4, np.array([x, y, z + 0.14]) + d * 0.5, 0.1, 0.1, SHELL,
                           k=0.05, sharp=0.95)
            sc.group = "base"
    with sc.part("figure"):  # mussels and kelp on the rock
        for (x, y) in ((-4.3, -1.2), (-4.0, -0.6), (-4.5, -0.2)):
            sc.ellipsoid((x, y, 6.2), (0.25, 0.5, 0.2), "#2c3240", axes=((0, 0.4, 1), (1, 0, 0)), k=0.1,
                         mat="gloss")
        # kelp strands slung over the rock's shoulder
        for i, (x, y) in enumerate(((-3.9, -1.9), (-3.5, -2.6), (4.6, 2.2))):
            s = np.sign(x)
            pts = [np.array([x - s * 0.8, y, 10.0]), np.array([x, y, 9.4]), np.array([x + s * 0.7, y - 0.3, 7.0]),
                   np.array([x + s * 0.9, y - 0.2, 4.6]), np.array([x + s * 1.6, y - 0.6, 3.4])]
            sc.chain(pts, [0.25, 0.3, 0.28, 0.26, 0.2], KELP if i % 2 else KELP_DK, k=0.2, noise=(0.04, 6, 0))


def seal_hood(sc, f, rng):
    """The seal's head worn as the hood: pushed back off the brow, snout and whiskers jutting over her forehead,
    the seal's own eyes shut."""
    hp, H = f.hp, f.J["head"]
    opening = unit(hp(0, -1, -0.25) - H)
    sc.ellipsoid(hp(0, 0.4, 0.5), (1.95, 2.25, 2.15), PELT, shell=0.26, k=0.25, sharp=0.95, noise=(0.03, 9, 0),
                 clip=(opening, hp(0, -0.85, 0.5)), clip2=((0, 0, -1), hp(0, 0, -1.4)), clipk=0.2)
    sc.capsule(hp(0, 1.6, 0.2), f.t(0, 1.6, 22.3), 1.2, 1.4, PELT, k=0.5)  # neck of the pelt into the cloak
    # the seal's head on the crown: a rounded skull and a blunt muzzle over her brow
    sc.ellipsoid(hp(0, -0.35, 2.1), (1.25, 1.5, 0.85), PELT, k=0.4, sharp=0.95, noise=(0.03, 9, 0))
    sc.ellipsoid(hp(0, -1.55, 2.05), (0.85, 1.05, 0.62), PELT, k=0.35, sharp=0.95, noise=(0.03, 9, 0))
    for s in (-1, 1):
        sc.sphere(hp(s * 0.38, -2.35, 1.9), 0.4, PELT_LT, k=0.2, sharp=0.95)  # whisker pads
    sc.ellipsoid(hp(0, -2.7, 2.08), (0.36, 0.2, 0.26), NOSE, k=0.1, sharp=0.98, mat="gloss")
    for s in (-1, 1):
        sc.capsule(hp(s * 0.08, -2.82, 2.0), hp(s * 0.22, -2.78, 1.94), 0.06, None, None, op="s", k=0.03)  # nostrils
        for dz, sp in ((0.06, 0.18), (-0.12, -0.15)):  # fine whiskers fanning back
            p0 = hp(s * 0.6, -2.45, 1.88 + dz)
            sc.capsule(p0, hp(s * 1.25, -2.3, 1.86 + dz + sp * 0.6), 0.1, 0.1, PELT_LT, k=0.01, sharp=0.99)
        # the seal's own eyes, glossy and dark under a soft brow where the muzzle meets the skull
        n = unit(hp(s * 0.7, -0.75, 0.35) - H)
        q = sc.surface(hp(s * 0.62, -1.35, 2.25) + n * 3, -n, reach=4)
        if q is not None:
            with sc.dense(2.5):
                sc.sphere(q - n * 0.12, 0.3, SEAL_EYE, k=0.03, sharp=1.0, mat="gloss")
                br = unit(hp(0, 0, 1) - H)
                fw = unit(hp(0, -1, 0) - H)
                sc.capsule(q + br * 0.25 - fw * 0.3, q + br * 0.28 + fw * 0.22, 0.14, 0.12, PELT, k=0.12)
                with sc.detail(0.05):
                    c = sc.surface(q + n * 1.0 + br * 0.12 - fw * 0.05, -n, reach=2)
                    if c is not None:
                        sc.point(c, "#f4f2ec", mat="gloss")
    spots_on(sc, f.J["head"], rng, 5, (f.J["head"][2] - 0.5, f.J["head"][2] + 1.8), (-0.8, 0.8), rad=5, s=0.7)


def seal_eyes(sc, f):
    """Large, dark, liquid seal eyes in place of the painted ones."""
    hp, H = f.hp, f.J["head"]
    hx, hy = hp(1, 0, 0) - H, hp(0, 1, 0) - H
    sc.material("gloss", EYE)
    with sc.dense(3.0), sc.detail(0.06):
        _seal_eyes(sc, f, hp, H, hx, hy)


def _seal_eyes(sc, f, hp, H, hx, hy):
    back = unit(hp(0, 1, 0) - H)
    up = unit(hp(0, 0, 1) - H)
    for s in (-1, 1):
        q = sc.surface(hp(s * 0.52, -4.0, -0.02), back, reach=4)
        if q is None:
            continue
        a = s * 0.12  # outer corner lifted a touch: an almond, not a disc
        ax = unit(hx) * np.cos(a) + up * np.sin(a)
        ay = np.cross(-back, ax)
        e = q + back * 0.16
        sc.ellipsoid(e, (0.46, 0.3, 0.3), None, axes=(ax, ay), op="s", k=0.05)  # a clean socket edge
        sc.ellipsoid(e, (0.42, 0.26, 0.25), EYE, axes=(ax, ay), k=0.02, sharp=1.0, mat="gloss")
        sc.capsule(e - back * 0.1 + ay * 0.25 - ax * 0.4, e - back * 0.12 + ay * 0.27 + ax * 0.38, 0.08, None, SKIN,
                   k=0.05, sharp=0.9)  # upper lid
        with sc.detail(0.05):
            c = sc.surface(hp(s * 0.52 - 0.09, -4.0, 0.07), back, reach=4)
            if c is not None:
                sc.point(c, "#f4f2ec", mat="gloss")  # one small catchlight


def selkie(sc):
    """Selkie caught mid-change on a wave-washed rock: big dark seal eyes and wet swept-back hair, the spotted
    sealskin half off and worn as a hooded cloak with the seal's head for a hood, one hand lifting it from her
    brow; a kelp-and-linen shift, pearls at her throat and in her hand, foam, shells and rock pools."""
    rng = np.random.default_rng(71)
    sc.material("gloss", SEA, NOSE, PEARL, SEAL_EYE)
    sc.material("satin", PELT, SPOT, PELT_LT, KELP, KELP_DK)
    sc.material("matte", LINEN, HEM)
    sea_base(sc, rng)
    f = Figure(sc, SKIN, build="slim", female=True, drop=5.3, lean=0.12, twist=-0.15, head_turn=0.5,
               head_tilt=-0.1, eye=EYE, lips="#a89090")
    # left knee drawn up, foot on the shelf; right leg hanging over the edge, toes just in the sea
    f.leg(R, (-1.9, -6.5, 10.0), (-2.2, -7.5, 5.0), grounded=False)
    f.leg(L, (2.1, -5.2, 15.6), (2.4, -3.7, 10.7), grounded=False)
    fd = unit((-0.1, -0.55, -1))
    an = f.J["ankleR"]
    sc.ellipsoid(an + fd * 0.85, (0.55, 1.3, 0.45), SKIN, axes=(unit(np.cross(fd, (0, 0, 1))), fd), k=0.3)
    sc.sphere(an - fd * 0.15, 0.5, SKIN, k=0.3)
    an = f.J["ankleL"]
    fh = unit((0.2, -1, 0))
    sc.ellipsoid((an[0], an[1], 10.45) + fh * 0.8, (0.6, 1.4, 0.45), SKIN, axes=(np.cross(fh, (0, 0, 1)), fh), k=0.3)
    sc.sphere((an[0] - fh[0] * 0.2, an[1] - fh[1] * 0.2, 10.55), 0.55, SKIN, k=0.3)
    f.torso()
    f.shirt(LINEN, thick=0.24, noise=(0.03, 5, 0))
    sc.ellipsoid(f.t(0, -0.35, 21.4), (2.15, 1.45, 1.7), LINEN, k=0.45, noise=(0.03, 5, 0),
                 clip=((0, 1, 0), f.t(0, 0.2, 21.4)), clipk=0.3)  # bodice over the bust
    sc.torus(f.t(0, -0.15, 23.5), unit(f.t(0, -0.55, 24.5) - f.t(0, 0, 23.5)), 1.45, 0.15, colour=HEM, k=0.12)
    # the shift over the thighs, its hem loose above the knees, and the lap between
    for sd in (R, L):
        h, kn = f.J["hip" + sd], f.J["knee" + sd]
        e = h + (kn - h) * 1.02
        sc.capsule(h + (0, 0, 0.15), e, 1.6, 1.15, LINEN, k=0.4, noise=(0.04, 5, 0))
        sc.torus(e, unit(kn - h), 1.2, 0.2, colour=HEM, k=0.12)
    kn = f.J["kneeR"]  # the shift's loose hem drooping off the hanging knee
    sc.ellipsoid(kn + (0, 0.5, -0.8), (1.25, 0.95, 1.2), LINEN, k=0.4, noise=(0.05, 4, 0))
    sc.ellipsoid(f.t(0, -1.1, 16.0), (2.2, 2.0, 1.1), LINEN, k=0.5, noise=(0.04, 5, 0))
    # kelp girdle and hanging fronds
    sc.torus(f.t(0, 0.1, 17.7), (0, 0, 1), 2.05, 0.3, Rv=1.6, colour=KELP, k=0.15, noise=(0.03, 7, 0))
    for x, ln in ((-0.6, 3.2), (-0.2, 3.8), (0.3, 2.9)):
        p0 = f.t(x, -1.5, 17.4)
        sc.chain([p0, p0 + (x * 0.4, -0.9, -1.0), p0 + (x * 0.7, -1.6, -ln * 0.55), p0 + (x, -1.8, -ln)],
                 [0.24, 0.26, 0.22, 0.12], KELP_DK if x > 0 else KELP, k=0.2, noise=(0.03, 7, 0))
    # the sealskin cloak, pooling on the rock behind her; fore-flippers hanging over the shoulders
    cape(sc, f, PELT, z0=10.0, r0=4.0, collar=False, lining=PELT_LT)
    for sd, s in ((L, 1),):  # (the right arm is raised; only the left flipper hangs on her chest)
        q = sc.surface(f.t(s * 1.9, -3.2, 21.0), (0, 1, 0), reach=3.0)
        if q is not None:
            top = f.J["shoulder" + sd] + (0, -0.2, 0.5)
            mid = q + (0, -0.2, 0.3)
            sc.capsule(top, mid, 0.55, 0.5, PELT, k=0.3)
            tip = q + (s * 0.15, -0.35, -1.6)
            sc.ellipsoid((mid + tip) / 2, (0.62, 1.1, 0.2), PELT, axes=((1, 0, 0), unit(tip - mid)), k=0.3)
            for c in (-0.3, -0.1, 0.1, 0.3):  # claws
                sc.capsule(tip + (c, 0, 0.35), tip + (c * 1.1, -0.15, -0.15), 0.11, 0.1, NOSE, k=0.05, sharp=0.97)
    # the hind end of the skin spilling off the rock to her left, rear flippers trailing in the sea
    hind = [np.array(p) for p in ((2.6, 3.0, 10.4), (4.2, 3.6, 9.6), (5.3, 3.4, 7.6), (5.6, 3.2, 5.2),
                                  (6.2, 3.0, 3.8))]
    sc.chain(hind, [1.5, 1.3, 1.05, 0.8, 0.55], PELT, k=0.4, noise=(0.03, 9, 0))
    for a in (-0.6, 0.6):
        d = unit((0.8 + 0.1 * a, a, -0.3))
        sc.ellipsoid(hind[-1] + d * 1.0, (0.2, 1.2, 0.75), PELT, axes=(unit(np.cross(d, (0, 0, 1))), d),
                     k=0.25, sharp=0.95)
    spots_on(sc, (0.0, 1.0, 0), rng, 22, (10.3, 18.0), (-1.9, 1.9), rad=9)
    spots_on(sc, (5.0, 1.0, 0), rng, 10, (4.5, 10.0), (-0.4, 2.4), rad=6)
    # arms: the right hand lifting the hood off her brow, the left forearm on the raised knee, pearls in hand
    n0 = len(sc.extra)
    f.head()
    hp, H = f.hp, f.J["head"]
    eyes = [hp(sd * 0.52, -1.6, 0) for sd in (-1, 1)]
    keep = [i for i in range(n0, len(sc.extra))  # drop head()'s painted eyes: the seal eyes replace them
            if min(np.linalg.norm(np.array(sc.extra[i][:3]) - c) for c in eyes) > 0.6]
    sc.extra[n0:] = [sc.extra[i] for i in keep]
    sc.extra_group[n0:] = [sc.extra_group[i] for i in keep]
    seal_eyes(sc, f)
    f.brows(BROW, 0.38)
    f.hair("long", HAIR, 1.15)
    hp, H = f.hp, f.J["head"]
    with sc.detail(0.15):  # wet locks clinging to the neck and over the left shoulder
        for i, x in enumerate((0.9, 1.2, 1.45)):
            sc.chain([hp(x, 0.5, 0.3), hp(x + 0.4, 0.3, -1.6), f.t(1.4 + 0.3 * i, -0.9 - 0.15 * i, 22.0 - 0.4 * i)],
                     [0.32, 0.28, 0.14], HAIR, k=0.25, sharp=0.97, noise=(0.04, 9, 1))
    seal_hood(sc, f, rng)
    q = sc.surface(hp(-4.0, -0.2, 0.6), hp(1, 0, 0) - H, reach=5)
    G = (q if q is not None else hp(-2.1, -0.2, 0.6)) + (hp(-1, 0, 0) - H) * 0.1
    place_hand(f, R, G, unit(hp(0, 0.35, 1) - H), unit(hp(1, 0, 0) - H), pole=(-1, 0.4, -0.7))
    kn = f.J["kneeL"]
    GL = kn + (0.25, -1.0, -0.2)
    place_hand(f, L, GL, (0.1, -0.3, -1), (-1, 0, 0), "relaxed", pole=(1, 0.6, -0.2))
    for sd in (R, L):  # short loose sleeves, hemmed darker
        f.sleeve(sd, LINEN, thick=0.22, flare=0.2, to=0.55, cuff=HEM)
    # pearls: a strand at the throat, and one trailing from the left hand
    sc.material("gloss", PEARL)
    for a in np.linspace(-1.5, 1.5, 15):
        d = np.array([np.sin(a), -np.cos(a), 0.0])
        z = 23.3 - 1.0 * np.cos(a) ** 2
        q = sc.surface(f.t(0, 0.2, z) + d * 4, -d, reach=4.5)
        if q is not None:
            sc.sphere(q + d * 0.05, 0.17, PEARL, k=0.02, sharp=1.0)
    g = f.J["gripL"]
    pts = [g + (0.05 * np.sin(i), -0.08 * i, -0.3 * i) for i in range(10)]
    for p in pts:
        sc.sphere(p, 0.18, PEARL, k=0.02, sharp=1.0)
    return f


SELKIES = {"selkie": selkie}
