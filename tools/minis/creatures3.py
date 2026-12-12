"""Creatures, third batch: the smearmeier, a giant ant, an acid-spraying ant and a halberdier cow.

- smearmeier: a hulking bog slug-toad that pushes its enormous shovel of a lower lip along the ground, smearing a
  glistening trail; mournful lidded eyes on stalks, a bulbous nose, drooping slime moustaches, and the trinkets it
  has collected (a key, a spoon, coins, a button, a snail shell) stuck in the slime of its back.
- giant_ant: a long-jawed soldier ant charging in a tripod gait, forebody raised, toothed mandibles agape, two-node
  waist, sting out under the gaster.
- acid_ant: a wood ant of another species reared up on stiff legs, gaster curled forward under its body, spraying a
  thick arcing jet of acid that lands sizzling in a puddle on the base.
- cow_halberd: an upright cow at grave attention, a halberd clamped in the cleft of its right forehoof. Nothing
  human about it but the posture and the weapon.

All face -Y on a base whose top is at z = 3 (see GUIDE.md).
"""
import numpy as np

from body import base
from monsters import Frame
from scene import unit, shade, perp_frame, rot_point
from characters2 import std_material, glossy_eye, _beast_fig
from beasts import hit, bez, limb, claw
from oddities import catmull, tooth

GROUND_Z = 3.2


def _h(v):
    """Horizontal unit vector of v."""
    v = np.asarray(v, float)
    return unit(np.array([v[0], v[1], 0.0]))


# ---------------------------------------------------------------- ant anatomy
def ant_leg(sc, root, foot, lift, r, col, tars, claw_col, front=False, joint=None):
    """An insect leg from the coxa root under the body to a tarsal tip planted on the ground: a short coxa, a long
    femur arching up and out to a high knee, a slimmer tibia dropping to the ankle with a spur, and a five-bead
    tarsus lying on the ground ending in a pair of hooked claws."""
    root, foot = np.asarray(root, float), np.asarray(foot, float)
    h = _h(foot - root)
    dist = np.linalg.norm((foot - root)[:2])
    cx = root + h * r * 1.6 + np.array([0, 0, -r * 1.1])                   # coxa, slanting down and out
    knee = root + h * dist * 0.4 + np.array([0, 0, lift])
    tl = min(dist * 0.3, 3.4)
    ankle = foot - h * tl + np.array([0, 0, 1.0])
    sc.capsule(root, cx, r * 1.15, r * 1.0, col, k=0.15)
    joint = joint or col
    sc.sphere(cx, r * 0.95, joint, k=0.1)                                     # trochanter
    fd = unit(knee - cx)
    sc.capsule(cx, knee, r * 1.0, r * 0.82, col, k=0.1)                       # femur
    sc.ellipsoid(cx + (knee - cx) * 0.45, (r * 1.4, np.linalg.norm(knee - cx) * 0.38, r * 1.3), col,
                 axes=(np.cross(fd, (0, 0, 1)) + 1e-6, fd), k=0.15)            # its muscle swell
    sc.sphere(knee, r * 0.86, joint, k=0.08)
    sc.capsule(knee, ankle, r * 0.85, r * 0.62, col, k=0.08)                  # tibia
    sc.sphere(ankle, r * 0.6, joint, k=0.06)
    td = unit(ankle - knee)
    sc.capsule(ankle - td * 0.1, ankle + unit(td + h * 0.6) * (0.9 if front else 0.6), r * 0.32, 0.1, claw_col,
               k=0.03)                                                        # tibial spur
    pts = catmull([ankle, ankle + (foot - ankle) * 0.45 + np.array([0, 0, 0.2]), foot + np.array([0, 0, 0.12])], 6)
    sc.chain(list(pts), list(np.linspace(r * 0.48, r * 0.36, 6)), tars, k=0.06)
    for j, p in enumerate(pts[1:-1]):                                         # tarsomeres, beaded
        sc.sphere(p, r * (0.58 - 0.05 * j), tars, k=0.05)
    side = np.cross(h, (0, 0, 1))
    for s_ in (-1, 1):
        claw(sc, foot + np.array([0, 0, 0.12]), h + side * 0.45 * s_, 0.75, 0.15, claw_col, curl=0.6)
    return knee


def ant_antenna(sc, base_pt, elbow, tip, r, col, club=4, n=12):
    """Elbowed antenna: a long straight scape, then the funiculus of n beads bending away, thickening to a club."""
    base_pt, elbow, tip = (np.asarray(p, float) for p in (base_pt, elbow, tip))
    sc.sphere(base_pt, r * 1.5, col, k=0.08)                                  # the socket's bulb
    sc.capsule(base_pt, elbow, r * 1.05, r * 1.25, col, k=0.05)               # scape
    sc.sphere(elbow, r * 1.2, col, k=0.05)
    mid = elbow + (tip - elbow) * 0.5 + np.array([0, 0, 0.5])
    pts = bez([elbow, mid, tip], n)
    for i, p in enumerate(pts[1:]):
        rr = r * (0.95 + (0.55 * (i - (n - 1 - club)) / club if i >= n - 1 - club else 0.0))
        sc.sphere(p, rr, col, k=0.06)
    sc.chain(list(pts), [r * 0.8] * n, col, k=0.06)


def ant_head(sc, F, col, dark, eye, mand, kind="long", gape=0.5, ant_col=None):
    """An ant head in frame F (x right, y forward, z up, F.s): heart-shaped capsule with occipital lobes, compound
    eyes, a clypeus over the mouth, frontal ridges and the mandibles. kind 'long': slender, toothed jaws held
    agape; 'short': broad triangular toothed blades. Returns the antenna sockets."""
    s = F.s
    ax = (F.r, F.f)
    sc.ellipsoid(F(0, 0.05, 0), (1.0 * s, 1.0 * s, 0.7 * s), col, axes=ax, k=0.15 * s)
    for x in (-1, 1):
        sc.sphere(F(x * 0.42, -0.5, 0.12), 0.55 * s, col, k=0.25 * s)          # occipital lobes: heart-shaped
    sc.capsule(F(0, -0.7, 0.42), F(0, 0.55, 0.62), 0.06 * s, None, None, op="s", k=0.03 * s)  # mid-line groove
    sc.ellipsoid(F(0, 0.88, -0.12), (0.52 * s, 0.32 * s, 0.3 * s), col, axes=ax, k=0.1 * s)   # clypeus
    sc.capsule(F(-0.4, 1.02, -0.05), F(0.4, 1.02, -0.05), 0.08 * s, None, dark, k=0.04 * s)    # its rim
    sockets = []
    for x in (-1, 1):
        sc.capsule(F(x * 0.2, 0.75, 0.3), F(x * 0.32, -0.05, 0.58), 0.1 * s, 0.07 * s, col, k=0.05 * s)  # carina
        sockets.append(F(x * 0.36, 0.62, 0.36))
        # compound eye: a glossy dome on each side, bigger on the long-jawed hunter
        er = (0.24, 0.46, 0.34) if kind == "long" else (0.2, 0.34, 0.26)
        ec = F(x * 0.84, 0.18, 0.2)
        sc.ellipsoid(ec, (er[0] * s, er[1] * s, er[2] * s), eye, axes=ax, k=0.12 * s, sharp=1.0, mat="gloss")
        with sc.detail(0.04):
            q = sc.surface(ec + F.r * x * 3 + F.u * 0.6 + F.f * 0.5, -unit(F.r * x * 3 + F.u * 0.6 + F.f * 0.5))
            if q is not None:
                sc.point(q, "#f2f0ea", mat="gloss")
        # mandibles from the front corners under the clypeus
        b = F(x * 0.5, 0.9, -0.3)
        if kind == "long":  # long slender jaws, curving in at the tips, a row of teeth along the inner edge
            d = F.d(x * np.sin(gape), np.cos(gape), -0.08)
            inn = unit(np.cross(F.u, d) * x)  # toward the mid-line
            L_ = 2.2 * s
            pts = [b, b + d * L_ * 0.45, b + d * L_ * 0.8 + inn * L_ * 0.1, b + d * L_ * 0.92 + inn * L_ * 0.36]
            sc.chain(pts, [0.22 * s, 0.17 * s, 0.14 * s, 0.06 * s], mand, k=0.04 * s, sharp=0.97, mat="satin")
            sc.chain(pts[2:], [0.155 * s, 0.065 * s], dark, k=0.02 * s, sharp=0.97)  # dark hooked tips
            for t in (0.3, 0.45, 0.6, 0.75):
                p = b + d * L_ * t
                tooth(sc, p + inn * 0.12 * s, unit(inn + d * 0.5), 0.26 * s, 0.08 * s, dark)
        else:  # short broad blades, toothed along the cutting edge
            d = F.d(x * np.sin(gape), np.cos(gape), -0.1)
            inn = unit(np.cross(F.u, d) * x)
            L_ = 0.95 * s
            sc.chain([b, b + d * L_ * 0.6 + inn * 0.1 * s, b + d * L_ + inn * 0.45 * s],
                     [0.3 * s, 0.24 * s, 0.1 * s], mand, k=0.06 * s, sharp=0.97, mat="satin")
            sc.ellipsoid(b + d * L_ * 0.4 + inn * 0.2 * s, (0.3 * s, L_ * 0.42, 0.18 * s), mand,
                         axes=(inn, d), k=0.08 * s, sharp=0.97, mat="satin")
            for t in np.linspace(0.25, 0.95, 5):
                p = b + d * L_ * t + inn * (0.3 * s + 0.15 * s * t)
                tooth(sc, p, unit(inn * 1.0 + d * 0.2 - F.u * 0.1), 0.22 * s, 0.08 * s, dark)
    sc.ellipsoid(F(0, 0.72, -0.55), (0.35 * s, 0.25 * s, 0.18 * s), dark, axes=ax, k=0.05 * s)  # mouthparts
    return sockets


def gaster(sc, c, ax, up, R, col, rim, n=4, sting=None):
    """The gaster: a glossy egg along ax with radii R=(lateral, long, vertical) and n overlapping tergite plates
    (a raised rim and a groove at each segment margin). sting: colour of a sting at the tip."""
    c, ax = np.asarray(c, float), unit(ax)
    up = unit(np.asarray(up, float) - ax * np.dot(up, ax))
    rt = np.cross(ax, up)
    sc.ellipsoid(c, (R[0], R[1], R[2]), col, axes=(rt, ax), k=0.2, sharp=0.97)
    for t in np.linspace(-0.55, 0.6, n):
        w = np.sqrt(max(0.05, 1 - t * t))
        p = c + ax * R[1] * t
        sc.torus(p, ax, R[0] * w * 0.99, 0.09, Rv=R[2] * w * 0.99, u=rt, colour=rim, k=0.08, sharp=0.97, mat="gloss")
        sc.torus(p + ax * 0.28, ax, R[0] * w * 1.0, 0.07, Rv=R[2] * w * 1.0, u=rt, colour=None, op="s", k=0.04)
    tip = c + ax * R[1]
    if sting:
        sc.capsule(tip - ax * 0.3, tip + ax * 1.3 - up * 0.35, 0.22, 0.06, sting, k=0.04, sharp=1.0, mat="gloss")
    return tip


# ---------------------------------------------------------------- giant ant
def giant_ant(sc):
    """A long-jawed soldier ant charging in a tripod gait: forebody raised off the ground, head up and jaws agape,
    antennae swept forward, the two-node waist and the glossy black gaster held up behind with the sting out.
    Rust-red head and thorax, amber jaws, six jointed legs all planted round the base."""
    HEAD, BODY, GAST, RIM, LEG, TARS, MAND, EYE, CLAW = (
        "#3e1612", "#461a14", "#141214", "#2e2624", "#4a1c14", "#5a2618", "#7a3a16", "#1c1612", "#1a1210")
    JOINT = "#24100c"
    std_material(sc); sc.material("satin", HEAD, BODY, GAST, MAND, LEG, TARS, CLAW, JOINT)
    base(sc, ground="#6a5a42", radius=15, rock="#7a7060", rocks=[(-9.5, 8.5, 1.8, 1.4, 0.7), (11, -3, 1.1, 0.9, 0.5)],
         tufts=[(-11, -4, 5, 1.3), (6, 10, 4, 1.1)], grass="#6a7a3a")
    with sc.part("base"):  # dry leaf litter and a few crumbs of soil kicked up
        for (x, y, a, col) in ((7.0, -9.0, 0.6, "#8a6a34"), (-6.5, 10.5, 2.0, "#7a5a2e")):
            d = np.array([np.cos(a), np.sin(a), 0])
            sc.ellipsoid((x, y, 3.1), (1.9, 0.85, 0.1), col, axes=(d, (-d[1], d[0], 0)), k=0.1, noise=(0.05, 3, 0))
        for (x, y) in ((-3.5, -11.5), (-2.0, -12.2), (2.8, -11.8)):
            sc.sphere((x, y, 3.05), 0.45, "#5a4a36", k=0.2)
    YAW = 0.42
    PV = np.array([0.0, 0.0, 3.0])
    with sc.rotated((0, 0, 1), YAW, pivot=PV):
        # mesosoma: propodeum, mesonotum and a high pronotum, rising toward the raised head
        meso = [((0, 2.4, 7.0), (1.45, 1.55, 1.25)), ((0, 0.0, 7.8), (1.6, 1.85, 1.4)), ((0, -2.6, 8.9), (2.0, 1.75, 1.8))]
        for c, r in meso:
            sc.ellipsoid(c, r, BODY, k=0.35, sharp=0.97)
        sc.capsule((0, 3.3, 7.5), (0, 3.7, 8.3), 0.45, 0.25, BODY, k=0.15)   # propodeal spine
        sc.torus((0, -1.25, 8.45), unit((0, 1, -0.4)), 1.65, 0.09, Rv=1.4, colour=None, op="s", k=0.03)  # sutures
        sc.torus((0, 1.25, 7.5), unit((0, 1, -0.3)), 1.45, 0.09, Rv=1.25, colour=None, op="s", k=0.03)
        sc.capsule((0, -3.6, 9.4), (0, -5.3, 10.4), 0.8, 0.65, BODY, k=0.2)   # neck
        # two-node waist: petiole and postpetiole, each with a raised node
        sc.capsule((0, 3.0, 6.8), (0, 5.8, 7.0), 0.5, 0.55, BODY, k=0.2)
        sc.ellipsoid((0, 4.0, 7.35), (0.8, 0.7, 1.05), BODY, k=0.2)
        sc.ellipsoid((0, 5.5, 7.3), (1.05, 0.85, 0.95), BODY, k=0.2)
        # gaster held up behind, tipped down toward the sting
        g_ax = unit((0, 1, -0.22))
        gaster(sc, (0, 9.6, 7.0), g_ax, (0, 0, 1), (3.0, 4.2, 2.6), GAST, RIM, n=4, sting="#d8b060")
        # head, raised, turned a little to its right toward the viewer, jaws flung wide
        hc = np.array([-0.4, -7.5, 11.0])
        hf = unit((-0.22, -1, 0.02))
        F = Frame(hc, hf, (0, 0, 1), 2.5)
        with sc.dense(1.5):
            sockets = ant_head(sc, F, HEAD, CLAW, EYE, MAND, kind="long", gape=0.5)
            for x in (-0.25, 0.0, 0.25):  # three ocelli on the crown
                sc.sphere(F(x, -0.05 - 0.15 * abs(x) * 4, 0.7), 0.1 * F.s, EYE, k=0.02, sharp=1.0, mat="gloss")
        for x, sk in zip((-1, 1), sockets):  # antennae swept forward and out over the jaws
            el = sk + F.d(x * 0.9, -0.15, 0.85) * 3.4
            tip = el + F.d(x * 0.7, 1.0, -0.15) * 6.0
            ant_antenna(sc, sk, el, tip, 0.22, LEG)
        # six legs in a tripod gait: L1, R2, L3 reaching forward; R1, L2, R3 pushing back
        legs_ = [((-1.0, -2.8, 7.8), (-6.4, -7.0), 3.8, True), ((1.0, -2.8, 7.8), (5.6, -10.4), 4.2, True),
                 ((-1.1, -0.3, 7.0), (-9.4, -2.0), 3.6, False), ((1.1, -0.3, 7.0), (9.2, 2.6), 3.2, False),
                 ((-1.1, 1.7, 6.7), (-7.4, 10.4), 3.0, False), ((1.1, 1.7, 6.7), (8.8, 7.4), 3.4, False)]
        for root, (fx, fy), lift, front in legs_:
            f_ = np.array([fx, fy]) * 0.82  # low, splayed and close in: an ant's stance, not a harvestman's
            ant_leg(sc, root, (f_[0], f_[1], GROUND_Z), lift * 0.8, 0.6, LEG, TARS, CLAW, front=front, joint=JOINT)
    return _beast_fig({"head": rot_point(hc, (0, 0, 1), YAW, PV)})


# ---------------------------------------------------------------- acid ant
ACID, ACID_LT, ACID_DK, STEAM = "#a6d82a", "#e2f86a", "#6a8a1a", "#c2cab4"


def acid_ant(sc):
    """A wood ant of another kind, rearing up on stiff legs to defend: gaster curled forward under its body so the
    acid pore points ahead between its forelegs, a thick sickly green jet arcing out past its raised head and
    landing in a sizzling, bubbling puddle on the base. Short broad toothed jaws open in threat, a single scale
    for a waist; rusty red head and thorax, a dull black gaster."""
    HEAD, BODY, GAST, RIM, LEG, TARS, MAND, EYE, CLAW = (
        "#8a3a1c", "#94401e", "#1e1a18", "#4a3a2a", "#6e3018", "#7e3a1c", "#3a1c0e", "#1c1612", "#241812")
    JOINT = "#3a180c"
    std_material(sc); sc.material("satin", HEAD, BODY, MAND, GAST, LEG, TARS, CLAW, RIM, JOINT)
    sc.material("glow", ACID, ACID_LT)
    base(sc, ground="#5c5040", radius=15, rock="#6a6252", rocks=[(10, 8.5, 1.7, 1.3, 0.7), (-11, 4, 1.1, 0.9, 0.5)],
         tufts=[(-9, 10, 5, 1.2), (11, -2, 4, 1.0)], grass="#5a6a34")
    YAW = -0.38
    PV = np.array([0.0, 0.0, 3.0])
    land = np.array([0.4, -12.2, GROUND_Z])  # where the jet lands (local, before the yaw)
    with sc.part("base"):  # the puddle: flat, scorched round its edge, bubbling
        L = rot_point(land, (0, 0, 1), YAW, PV)
        sc.ellipsoid(L + (0, 0, -0.1), (3.6, 2.9, 0.14), "#2e2a1a", k=0.4, noise=(0.06, 1.5, 0))  # scorch
        sc.ellipsoid(L + (0, 0, 0.0), (2.8, 2.2, 0.18), ACID_DK, k=0.3, sharp=0.9, noise=(0.05, 2.0, 0))
        sc.ellipsoid(L + (0.2, 0.1, 0.06), (2.2, 1.7, 0.16), ACID, k=0.3, sharp=0.9, mat="glow")
        rng = np.random.default_rng(4)
        for _ in range(9):  # bubbles breaking on the surface
            a, r_ = rng.uniform(0, 2 * np.pi), rng.uniform(0.4, 2.0)
            c = L + np.array([np.cos(a) * r_ * 1.1, np.sin(a) * r_ * 0.85, 0.12])
            sc.sphere(c, rng.uniform(0.2, 0.38), ACID_LT, k=0.08, sharp=0.97, mat="glow")
    with sc.rotated((0, 0, 1), YAW, pivot=PV):
        # mesosoma held high on stilted legs
        meso = [((0, 2.0, 11.2), (1.2, 1.35, 1.05)), ((0, -0.3, 11.6), (1.3, 1.5, 1.15)), ((0, -2.5, 12.0), (1.55, 1.4, 1.4))]
        for c, r in meso:
            sc.ellipsoid(c, r, BODY, k=0.35, sharp=0.97)
        sc.torus((0, -1.3, 11.8), unit((0, 1, -0.1)), 1.3, 0.08, Rv=1.15, colour=None, op="s", k=0.03)
        sc.capsule((0, -3.4, 12.2), (0, -4.4, 12.6), 0.6, 0.5, BODY, k=0.2)   # neck
        # a single upright scale for a waist
        sc.capsule((0, 2.9, 10.8), (0, 4.0, 10.4), 0.45, 0.45, BODY, k=0.15)
        sc.ellipsoid((0, 3.4, 11.2), (1.05, 0.3, 1.0), BODY, axes=((1, 0, 0), unit((0, 1, 0.2))), k=0.15)
        # gaster curled forward under the body: a bent egg from the waist down and forward to the acid pore
        sc.ellipsoid((0, 4.9, 9.2), (2.3, 2.0, 2.4), GAST, axes=((1, 0, 0), unit((0, 0.5, -1))), k=0.6, sharp=0.97)
        tip = gaster(sc, (0, 1.6, 7.3), unit((0, -0.9, -0.2)), unit((0, -0.2, 1)), (2.3, 2.6, 2.0), GAST, RIM, n=3)
        sc.ellipsoid((0, 4.2, 8.1), (2.25, 1.6, 2.0), GAST, axes=((1, 0, 0), unit((0, 0.4, -1))), k=0.8)  # the bend
        sc.ellipsoid((0, 3.2, 7.5), (2.3, 1.6, 2.0), GAST, axes=((1, 0, 0), unit((0, -0.5, -1))), k=0.8)
        nd = unit((0, -1, 0.42))  # the acid pore and its fringe of hairs
        pore = tip + np.array([0, -0.1, 0.25])
        sc.torus(pore + nd * 0.05, nd, 0.42, 0.12, colour=RIM, k=0.04, sharp=0.97)
        # head lifted, jaws open in threat
        hc = np.array([0.0, -5.9, 13.3])
        F = Frame(hc, unit((0.1, -1, 0.35)), (0, 0, 1), 1.75)
        with sc.dense(1.5):
            sockets = ant_head(sc, F, HEAD, CLAW, EYE, MAND, kind="short", gape=0.55)
        for x, sk in zip((-1, 1), sockets):  # antennae raised and flicked back, alarmed
            el = sk + F.d(x * 1.0, -0.4, 0.9) * 2.6
            tip_a = el + F.d(x * 0.7, 0.6, 0.6) * 4.8
            ant_antenna(sc, sk, el, tip_a, 0.2, LEG)
        # stiff, stilted legs splayed wide so the jet passes between the forelegs
        legs_ = [((-0.9, -2.6, 11.2), (-5.6, -7.2), 2.4, True), ((0.9, -2.6, 11.2), (6.2, -6.6), 2.4, True),
                 ((-1.0, -0.4, 10.8), (-10.2, -0.4), 2.6, False), ((1.0, -0.4, 10.8), (10.0, 0.8), 2.6, False),
                 ((-1.0, 1.4, 10.6), (-8.2, 8.0), 2.4, False), ((1.0, 1.4, 10.6), (7.6, 9.4), 2.4, False)]
        for root, (fx, fy), lift, front in legs_:
            f_ = np.array([fx, fy]) * 0.76
            ant_leg(sc, root, (f_[0], f_[1], GROUND_Z), lift * 0.7, 0.55, LEG, TARS, CLAW, front=front, joint=JOINT)
        # the jet: a thick rope of acid arcing forward from the pore, under the jaws, down into the puddle
        ctrl = [pore + nd * 0.2, pore + nd * 2.2 + np.array([0, 0, 0.4]), np.array([0.15, -6.4, 9.2]),
                np.array([0.3, -9.6, 8.6]), np.array([0.4, -11.7, 5.4]), land + np.array([0, 0, 0.3])]
        jet = catmull(ctrl, 30)
        rad = list(0.5 + 0.22 * np.sin(np.linspace(0, 1, 30) * np.pi * 0.8) + 0.06 * np.sin(np.arange(30) * 1.9))
        sc.chain(list(jet), rad, ACID, k=0.2, sharp=0.9, mat="glow")
        core = jet[2:-3]
        sc.chain(list(core + np.array([0, 0, 0.32])), [0.22] * len(core), ACID_LT, k=0.1, sharp=0.9, mat="glow")
        sc.sphere(pore + nd * 0.3, 0.55, ACID, k=0.2, mat="glow")
        # the splash where it lands: a ragged crown of droplets, and sizzle curling up off it
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 7, endpoint=False)):
            d = np.array([np.cos(a), np.sin(a), 0])
            b0 = land + d * 0.5 + np.array([0, 0, 0.1])
            ht = 0.9 + 0.5 * (i % 3) * 0.5
            sc.chain([b0, b0 + d * 0.8 + np.array([0, 0, ht * 0.7]), b0 + d * 1.3 + np.array([0, 0, ht])],
                     [0.35, 0.24, 0.2], ACID, k=0.12, mat="glow")
            sc.sphere(b0 + d * 1.35 + np.array([0, 0, ht + 0.12]), 0.24, ACID_LT, k=0.08, mat="glow")
        rng = np.random.default_rng(9)
        for i in (8, 13, 17, 21, 24):  # droplets pinching off the underside of the arc
            t_ = unit(jet[i + 1] - jet[i - 1])
            n_ = unit(np.cross(t_, (1, 0, 0)) * (1 if i % 2 else -1) + np.array([rng.uniform(-0.5, 0.5), 0, -0.6]))
            sc.sphere(jet[i] + n_ * (rad[i] + 0.12), 0.3, ACID, k=0.06, mat="glow")
        for (dx, dy, h_) in ((-1.6, 0.4, 2.2), (1.4, -0.6, 1.6), (0.4, 1.6, 1.9)):  # steam puffing off the puddle
            b0 = land + np.array([dx, dy, 0.1])
            for j, t in enumerate(np.linspace(0, 1, 5)):
                c = b0 + np.array([0.35 * np.sin(4 * t + dx), 0.25 * np.cos(3 * t), h_ * t])
                sc.sphere(c, 0.62 - 0.22 * t, STEAM, k=0.35, noise=(0.05, 4, 0))
    return _beast_fig({"head": rot_point(hc, (0, 0, 1), YAW, PV)})


# ---------------------------------------------------------------- smearmeier
def smearmeier(sc):
    """The smearmeier: a hulking bog slug-toad that shoves its vast lower lip along the ground like a shovel,
    smearing a glistening trail. Mournful, heavy-lidded eyes on stalks; a bulbous nose; slime moustaches drooping
    to the lip; stubby arms with three fat fingers spreading the smear; and every trinket it has ever slid over
    (a key, a spoon, coins, a button, a snail shell) stuck fast in the slime of its humped back."""
    SKIN, SKIN_DK, BELLY, LIP, MOUTH, SLIME, EYE, LID, WART = (
        "#6a6c48", "#4a4c30", "#b2a47c", "#a46a62", "#2a1414", "#b4c88a", "#d8b028", "#5c5e3e", "#848660")
    NOSE = "#8a6a58"
    BRASS_, SILVER_, SHELL, SHELL_DK, BUTTON = "#a8843a", "#b8bcc0", "#c8a878", "#6a4a2a", "#3a5a7a"
    std_material(sc); sc.material("skin", SKIN, SKIN_DK, BELLY, LID, WART, NOSE); sc.material("satin", LIP)
    sc.material("gloss", SLIME, EYE, MOUTH); sc.material("metal", BRASS_, SILVER_); sc.material("satin", SHELL,
                                                                                                 SHELL_DK, BUTTON)
    sc.texture((0.04, 8.0, 0), SKIN, SKIN_DK)
    base(sc, ground="#4a4636", radius=13, rock="#5e5a4a", rocks=[(9.5, -6.5, 1.5, 1.2, 0.6)],
         tufts=[(-10, -5, 5, 1.3), (8, 8, 4, 1.1)], grass="#55663a")
    with sc.part("base"):  # the trail it leaves: a glossy smear curling round behind it, and smeared handprints
        trail = catmull([(0.5, 4, 3.15), (-1.5, 8.5, 3.15), (-6.0, 10.0, 3.15), (-9.5, 7.0, 3.1)], 14)
        for i, p in enumerate(trail):
            w = 3.6 - 0.18 * i
            sc.ellipsoid(p + np.array([0, 0, -0.06]), (w, 1.6, 0.1), SLIME, axes=(unit(np.array([1.0, 0.3 * (i - 7) / 7, 0])), (0, 0, 1)),
                         k=0.2, sharp=0.9)
        sc.ellipsoid((0, -10.2, 3.12), (4.4, 1.6, 0.1), SLIME, k=0.2, sharp=0.9)  # smeared ahead
    # the foot: one broad muscular sole, rippled along its edge
    sc.ellipsoid((0, 1.8, 3.9), (5.0, 7.6, 1.5), BELLY, k=0.6, noise=(0.04, 4, 0))
    for i, y in enumerate(np.linspace(-3.5, 8.0, 9)):
        w = 5.0 * np.sqrt(max(0.1, 1 - ((y - 1.8) / 7.8) ** 2))
        for x in (-1, 1):
            sc.sphere((x * w * 0.98, y, 3.7), 0.55, BELLY, k=0.4)
    # the body: tail low behind, rising to a great hump, a thick neck, the head thrust forward
    spine = [(0.3, 8.6, 5.2), (0.2, 5.2, 8.4), (0.0, 1.6, 11.6), (-0.3, -1.6, 13.6), (-0.6, -3.8, 15.0)]
    radii = [(2.4, 2.4, 2.0), (4.0, 3.6, 3.4), (4.8, 4.0, 4.4), (4.0, 3.2, 3.6), (3.5, 3.0, 3.2)]
    for c, r in zip(spine, radii):
        sc.ellipsoid(c, r, SKIN, k=1.2)
    sc.ellipsoid((0, -0.4, 9.4), (4.4, 4.0, 4.2), BELLY, k=1.0, sharp=0.6)        # pale belly under the hump
    sc.ellipsoid((0, 2.2, 14.6), (4.0, 4.4, 1.8), SKIN_DK, axes=((1, 0, 0), unit((0, 1, -0.45))), k=0.9,
                 noise=(0.06, 5, 0))                                               # the mantle over the hump
    sc.sphere((-4.2, 3.4, 12.2), 0.55, None, op="s", k=0.2)                        # its breathing pore
    for t in np.linspace(0.05, 0.95, 9):  # a low keel down the back
        p = bez([(0, -1.2, 17.2), (0, 3.0, 16.2), (0.2, 6.8, 11.0), (0.3, 9.6, 6.6)], 9)[int(t * 8)]
        sc.sphere(p, 0.9 - 0.4 * t, SKIN_DK, k=0.6)
    for z, y in ((12.0, -3.4), (13.2, -4.4)):  # slack folds of throat
        sc.torus((-0.4, y, z), unit((0, -1, 0.9)), 3.0, 0.32, Rv=2.6, colour=SKIN, k=0.3)
    rng = np.random.default_rng(23)
    for _ in range(26):  # warts
        a, t = rng.uniform(-2.2, 2.2), rng.uniform(0.1, 0.95)
        c = bez([np.array(p) for p in spine], 12)[int(t * 11)]
        d = unit(np.array([np.sin(a), 0.25, np.cos(a)]))
        q = hit(sc, c + d * 12, -d)
        if q is not None:
            sc.sphere(q, rng.uniform(0.25, 0.5), WART, k=0.15, sharp=0.9)
    # the head: low brow, mournful lidded eyes on short stalks
    H = np.array([-0.6, -4.2, 15.4])
    F = Frame(H, unit((-0.1, -1, -0.12)), (0, 0, 1), 1.0)
    with sc.dense(1.6):
        sc.ellipsoid(F(0, 0.6, 0.2), (3.5, 2.9, 2.6), SKIN, axes=(F.r, F.f), k=0.8)
        sc.capsule(F(-1.8, 1.6, 1.1), F(1.8, 1.6, 1.1), 0.75, None, SKIN, k=0.5)      # heavy low brow
        for x in (-1, 1):
            st0, st1 = F(x * 1.3, 1.0, 1.6), F(x * 2.1, 1.7, 3.6)
            sc.capsule(st0, st1, 0.75, 0.6, SKIN, k=0.3)                                # eye stalk
            ec = st1 + F.d(0, 0.35, 0.3) * 0.55
            look = F.d(x * 0.25, 1.0, -0.25)
            glossy_eye(sc, ec, look, 0.82, EYE)
            inner = -F.r * x
            n_ = unit(-F.u - look * 0.2 + inner * 0.35)  # removed side: under the lid line
            sc.sphere(ec, 0.9, LID, k=0.06, sharp=0.97, clip=(n_, ec + F.u * 0.3), clipk=0.06)  # heavy drooping lid
            sc.capsule(ec + F.u * 0.75 - inner * 0.6, ec + F.u * 0.95 + inner * 0.5, 0.24, 0.18, SKIN, k=0.15)  # brow
        # bulbous drooping nose over the mouth
        sc.sphere(F(0, 2.9, 0.1), 1.35, NOSE, k=0.5)
        sc.ellipsoid(F(0, 3.4, -0.8), (1.1, 1.0, 1.2), NOSE, axes=(F.r, F.f), k=0.5)
        for x in (-1, 1):
            sc.sphere(F(x * 0.5, 4.0, -1.3), 0.28, None, op="s", k=0.1)                 # nostrils
        # the mouth: a long dark slit over the vast lower lip
        sc.capsule(F(-2.4, 2.4, -1.85), F(2.4, 2.4, -1.85), 0.42, None, MOUTH, k=0.2, sharp=0.97)
        sc.ellipsoid(F(0, 2.5, -1.4), (2.7, 0.9, 0.55), SKIN, axes=(F.r, F.f), k=0.3)   # upper lip overhang
    # the lower lip: a vast shovel of flesh pouring forward and down from the mouth onto the ground
    lip = catmull([F(0, 2.2, -2.3), F(0, 3.4, -3.8), (-0.5, -8.6, 7.4), (-0.4, -10.0, 4.4), (-0.3, -10.6, 3.35)], 12)
    for i, p in enumerate(lip):
        t = i / (len(lip) - 1)
        nxt = lip[min(i + 1, len(lip) - 1)] - lip[max(i - 1, 0)]
        sc.ellipsoid(p, (2.6 + 2.2 * t, 1.3, 0.85 - 0.2 * t), LIP, axes=((1, 0, 0), unit(nxt)), k=0.8, sharp=0.9)
    sc.torus(lip[-1] + np.array([0, -0.2, 0.25]), (0, 0, 1), 4.6, 0.45, Rv=1.3, colour=LIP, k=0.4)  # its rolled edge
    for x in (-1, 1):  # slime moustaches drooping from under the nose down onto the lip
        a = F(x * 0.9, 3.1, -1.6)
        pts = [a, a + np.array([x * 1.4, -0.8, -1.4]), a + np.array([x * 2.3, -1.0, -3.6]),
               a + np.array([x * 2.6, -1.4, -6.0])]
        q = hit(sc, pts[-1] + np.array([0, -3, 0]), (0, 1, 0))
        if q is not None:
            pts[-1] = q + np.array([0, 0.25, 0])
        sc.chain(pts, [0.55, 0.45, 0.35, 0.3], SKIN_DK, k=0.25, noise=(0.03, 8, 1))
    for (x, z) in ((-2.1, 8.4), (1.8, 6.4), (2.6, 9.6)):  # drool ropes off the lip's edge
        q = hit(sc, np.array([x, -14, z]), (0, 1, 0))
        if q is not None:
            sc.chain([q + np.array([0, 0.2, 0]), q + np.array([0, -0.3, -1.2]), q + np.array([0, -0.2, -2.0])],
                     [0.3, 0.22, 0.28], SLIME, k=0.12, sharp=0.97)
    # stubby arms: the right pushes the smear forward and out, the left props near the body
    for x, sh, el, hd, fan in ((-1, (-3.8, -2.4, 12.4), (-6.4, -4.2, 8.6), (-7.4, -7.0, 3.5), 0.5),
                               (1, (3.6, -2.0, 12.0), (5.6, -2.6, 7.8), (6.4, -4.4, 3.5), -0.2)):
        sh, el, hd = (np.array(p, float) for p in (sh, el, hd))
        sc.chain([sh, el, hd + np.array([0, 0, 0.8])], [1.5, 1.1, 0.9], SKIN, k=0.5)
        sc.ellipsoid(hd + np.array([0, 0, 0.55]), (1.2, 1.1, 0.6), SKIN, k=0.4)               # palm, flat down
        for a in (-0.7, 0.0, 0.7):  # three fat fingers splayed on the ground
            d = unit(np.array([np.sin(a + fan) * 1.0, -np.cos(a + fan), 0]))
            sc.capsule(hd + d * 0.6 + np.array([0, 0, 0.5]), hd + d * 2.0 + np.array([0, 0, 0.42]), 0.5, 0.42, SKIN,
                       k=0.2)
    # trinkets stuck in the slime of its back: key, spoon, coins, button, snail shell
    def stuck(p, d):
        q = hit(sc, np.asarray(p, float) + unit(d) * 12, -unit(d))
        return q if q is not None else np.asarray(p, float)
    k0 = stuck((2.6, 4.0, 11.6), (1, 0.4, 0.8))
    kd = unit(np.array([0.2, 1.0, -0.6]))
    sc.capsule(k0 - kd * 1.2, k0 + kd * 1.4, 0.22, None, BRASS_, k=0.05, sharp=0.97)       # an old key
    sc.torus(k0 - kd * 1.75, np.cross(kd, (1, 0, 0.6)) + 1e-6, 0.55, 0.2, colour=BRASS_, k=0.05, sharp=0.97)
    sc.box(k0 + kd * 1.2 + np.array([0.3, 0, 0.15]), (0.35, 0.2, 0.12), 0.05, BRASS_, axes=((1, 0, 0), kd), k=0.04)
    s0 = stuck((-3.0, 1.0, 14.0), (-1, -0.1, 0.8))
    sd = unit(np.array([-0.3, 0.9, -0.3]))
    sc.capsule(s0 - sd * 1.6, s0 + sd * 0.6, 0.2, 0.18, SILVER_, k=0.05, sharp=0.97)      # a bent spoon
    sc.ellipsoid(s0 + sd * 1.3, (0.6, 0.85, 0.22), SILVER_, axes=(unit(np.cross(sd, (0, 0, 1))), sd), k=0.05,
                 sharp=0.97)
    for i, (p, d) in enumerate((((0.8, 6.2, 9.8), (0.2, 1, 0.7)), ((-1.8, 6.8, 8.6), (-0.5, 1, 0.5)),
                                ((1.4, -0.4, 16.0), (0.3, 0.2, 1)))):  # coins, half sunk
        q = stuck(p, d)
        sc.cylinder(q, unit(np.array(d) + np.array([0.3 * i, 0, 0.2])), 0.62, 0.1, 0.05, BRASS_, k=0.05, sharp=0.97)
    b0 = stuck((-3.4, 5.4, 8.4), (-1, 0.4, 0.3))
    sc.cylinder(b0, unit((-1, 0.4, 0.3)), 0.55, 0.14, 0.08, BUTTON, k=0.05, sharp=0.97)    # a coat button
    for o in ((0.18, 0.18), (-0.18, -0.18)):
        u_, v_ = perp_frame(unit((-1, 0.4, 0.3)))
        sc.sphere(b0 + unit((-1, 0.4, 0.3)) * 0.15 + u_ * o[0] + v_ * o[1], 0.1, None, op="s", k=0.02)
    sh0 = stuck((0.6, 9.0, 6.2), (0.3, 1, 0.6))  # a little snail shell riding the tail
    for i, t in enumerate(np.linspace(0, 1, 8)):
        a = t * 3.6 * np.pi
        r_ = 1.0 * (1 - 0.75 * t)
        sc.sphere(sh0 + np.array([np.cos(a) * r_ * 0.8, 0.2 + 0.3 * t, 0.6 + np.sin(a) * r_ * 0.8 + 0.4 * t]),
                  0.65 * (1 - 0.6 * t), SHELL if i % 2 else SHELL_DK, k=0.2)
    # glistening slime: drips and runs down the flanks
    for (p, d) in (((4.6, -0.6, 10.0), (1, -0.2, 0.2)), ((-4.8, 0.8, 9.2), (-1, 0, 0.2)), ((3.4, 5.4, 7.0), (1, 0.3, 0.3))):
        q = stuck(p, d)
        sc.chain([q, q + np.array([0, 0, -1.2]), q + np.array([0, 0.1, -2.0])], [0.32, 0.26, 0.34], SLIME, k=0.15,
                 sharp=0.97)
    return _beast_fig({"head": F(0, 1.8, 1.2)})


# ---------------------------------------------------------------- cow with a halberd
def halberd(sc, butt, top_z, blade_dir, wood="#6a4a2c", iron="#4a4c50", edge="#9aa0a8", tassel="#7a2a2a"):
    """A halberd standing upright from butt to top_z: an iron-shod ash shaft with langets, a broad convex axe
    blade facing blade_dir, a back hook, a long top spike and a little tassel under the head."""
    butt = np.asarray(butt, float)
    bd = _h(blade_dir)
    up = np.array([0, 0, 1.0])
    sd = np.cross(up, bd)
    top = np.array([butt[0], butt[1], top_z])
    hz = top_z - 6.2  # the head's socket
    sc.capsule(butt + up * 0.1, np.array([butt[0], butt[1], hz + 0.5]), 0.4, 0.36, wood, k=0.05, noise=(0.02, 9, 1))
    sc.capsule(butt - up * 0.05, butt + up * 0.9, 0.48, 0.44, iron, k=0.04, sharp=0.97)      # iron shoe
    sock = np.array([butt[0], butt[1], hz])
    sc.capsule(sock, sock + up * 2.6, 0.5, 0.46, iron, k=0.04, sharp=0.97)                  # socket
    for s_ in (-1, 1):  # langets riveted down the shaft
        sc.box(sock - up * 1.6 + sd * s_ * 0.36, (0.07, 0.2, 1.8), 0.03, iron, axes=(sd, bd), k=0.03)
        for z in (-2.6, -1.0):
            sc.sphere(sock + up * z + sd * s_ * 0.44, 0.13, edge, k=0.02)
    c = sock + up * 1.6
    # the axe blade: a broad convex edge, its upper horn swept up, the lower one cut back to the shaft
    pts = [c + bd * 0.4 + up * 1.2, c + bd * 2.4 + up * 2.0, c + bd * 3.4 + up * 0.6, c + bd * 3.3 - up * 1.4,
           c + bd * 2.2 - up * 2.4, c + bd * 0.4 - up * 1.0]
    mid = c + bd * 1.8 - up * 0.1
    sc.ellipsoid(mid, (1.75, 2.05, 0.16), iron, axes=(bd, up), k=0.05, sharp=0.97)
    sc.ellipsoid(mid + bd * 0.9 - up * 0.15, (1.0, 2.15, 0.17), iron, axes=(bd, up), k=0.3, sharp=0.97)
    edge_pts = catmull([pts[1], pts[2], pts[3], pts[4]], 10)
    sc.chain(list(edge_pts), [0.14] * len(edge_pts), edge, k=0.08, sharp=0.97)              # the bright edge
    sc.sphere(mid - bd * 0.6 + up * 0.3, 0.28, None, op="s", k=0.05)                       # a pierced hole
    # the back hook, curving down
    h0 = c - bd * 0.4 + up * 0.5
    sc.chain([h0, h0 - bd * 1.4 + up * 0.1, h0 - bd * 2.4 - up * 0.5, h0 - bd * 2.6 - up * 1.3],
             [0.42, 0.3, 0.2, 0.1], iron, k=0.06, sharp=0.97)
    sc.box(h0 - bd * 1.0, (0.6, 0.14, 0.45), 0.05, iron, axes=(bd, sd), k=0.08)
    # the top spike: square-section, long
    sc.capsule(sock + up * 2.5, top, 0.36, 0.06, iron, k=0.05, sharp=0.97)
    sc.box(sock + up * 3.4, (0.3, 0.3, 0.9), 0.08, iron, axes=(bd, sd), k=0.06)
    # a tassel hanging under the head
    t0 = sock - up * 0.1 + sd * 0.45
    sc.torus(sock - up * 0.1, up, 0.5, 0.14, colour=tassel, k=0.04)
    sc.chain([t0, t0 + sd * 0.4 - up * 1.0, t0 + sd * 0.5 - up * 2.0], [0.3, 0.38, 0.22], tassel, k=0.2,
             noise=(0.04, 10, 1))
    return sock


def cow_halberd(sc):
    """An upright cow standing at grave attention, chin up, a halberd held upright before it, the haft clamped in the
    clefts of both forehooves. A cow in every other respect: white with a
    black hide over the back, a pink face and muzzle, white horns, a long tufted tail, no udder. The comedy is in
    how seriously it takes the duty."""
    WHITE, BLACK, BELLY, FACE, MUZZLE, NOSTRIL, HOOF, HORN, EYE, TUFT = (
        "#ece8e0", "#1e1c1c", "#ebe6dc", "#f0d8d2", "#e2a2a0", "#5a2a2c", "#3a302a", "#eee8d8", "#140e0c", "#2a2624")
    std_material(sc); sc.material("matte", WHITE, BLACK, BELLY, FACE, TUFT); sc.material("skin", MUZZLE)
    sc.material("satin", HOOF, HORN); sc.material("gloss", EYE, NOSTRIL)
    base(sc, ground="#5f6a45", grass="#5a7a33", radius=12, tufts=[(-10, 7, 6, 1.4), (10, 6, 5, 1.2), (8, -9, 4, 1.0)],
         rocks=[(9, 9, 1.3, 1.0, 0.5)])

    def cloven(fet, toe, sole, col=HOOF, spread=0.0, s=1.0):
        """A cloven hoof from the fetlock: pastern, then two claws side by side along toe, soles facing sole."""
        fet, toe, sole = np.asarray(fet, float), unit(toe), unit(sole)
        side = unit(np.cross(toe, sole))
        p0 = fet + toe * 0.7 * s
        sc.capsule(fet, p0, 0.62 * s, 0.6 * s, WHITE, k=0.2)                                # pastern
        for s_ in (-1, 1):
            c = p0 + side * s_ * (0.34 + spread) * s + toe * 0.55 * s
            sc.ellipsoid(c, (0.36 * s, 0.75 * s, 0.5 * s), col, axes=(side, toe), k=0.06, sharp=0.97)
            sc.capsule(fet - toe * 0.25 * s - sole * 0.4 * s + side * s_ * 0.3 * s,
                       fet - toe * 0.4 * s - sole * 0.75 * s + side * s_ * 0.3 * s, 0.16 * s, 0.12 * s, col,
                       k=0.04)                                                                # dew claws
        sc.torus(p0 + toe * 0.05, toe, 0.62 * s, 0.1 * s, colour=WHITE, k=0.06)              # coronet
        return p0 + toe * 0.55 * s

    # hind legs: a cow's, stood upright: flat thigh, the stifle forward, the hock angled back, a straight cannon
    # down to cloven hooves set a little apart, toes turned out
    for x in (-1, 1):
        hip = np.array([x * 2.3, 1.0, 14.6])
        stifle = np.array([x * 2.5, -1.0, 11.2])
        hock = np.array([x * 2.1, 1.6, 7.4])
        fet = np.array([x * 2.0, 0.9, 4.6])
        sc.ellipsoid(hip + np.array([x * 0.3, 0.5, -0.8]), (1.6, 2.9, 3.3), WHITE, k=0.8)       # flat thigh
        sc.capsule(hip, stifle, 1.6, 1.2, WHITE, k=0.6)
        sc.capsule(stifle, hock, 1.05, 0.62, WHITE, k=0.35)                                    # gaskin
        sc.capsule(hock + np.array([0, 0.5, 0.3]), hock + np.array([0, 0.1, 2.4]), 0.32, 0.2, WHITE, k=0.3)  # tendon
        sc.sphere(hock + np.array([0, 0.35, 0.2]), 0.62, WHITE, k=0.15)                       # point of the hock
        sc.capsule(hock, fet, 0.55, 0.5, WHITE, k=0.12)                                        # straight cannon
        sc.sphere(fet, 0.62, WHITE, k=0.1)
        toe = unit(np.array([x * 0.45, -1, -1.3]))
        cloven(fet, toe, unit(np.array([0, 0.3, -1])))
    # the body: one deep bovine barrel, no waist, narrowing up into the shoulders; a bony pelvis below it
    sc.ellipsoid((0, 1.0, 15.0), (3.7, 3.0, 2.6), WHITE, k=1.0)                                 # pelvis
    for x in (-1, 1):
        sc.sphere((x * 3.6, 1.6, 16.2), 0.85, WHITE, k=0.5)                                     # hip points
        sc.sphere((x * 1.3, 3.6, 13.6), 0.65, WHITE, k=0.5)                                     # pin bones
    sc.ellipsoid((0, 0.2, 19.4), (4.5, 4.1, 6.0), BELLY, k=1.4)                                 # the barrel
    sc.ellipsoid((0, 0.8, 23.4), (3.6, 3.4, 3.4), WHITE, k=1.2)                                 # narrow chest
    sc.ellipsoid((0, 2.0, 25.0), (2.6, 1.8, 2.4), BLACK, k=1.0)                                 # withers
    for x in (-1, 1):  # shoulder blades lying flat on the sides of the chest
        sc.ellipsoid((x * 3.0, 1.6, 23.6), (0.8, 1.8, 2.6), WHITE if x < 0 else BLACK,
                     axes=((1, 0, 0), unit((0, 1, 0.5))), k=0.9)
    # the black hide over the back: shoulders, spine and rump, reaching round onto the flanks in ragged lobes
    sc.ellipsoid((0, 1.05, 19.6), (4.4, 3.8, 6.4), BLACK, k=1.4, clip=((0, -1, 0), (0, 0.9, 0)), clipk=0.9,
                 noise=(0.25, 0.7, 0))
    for (x, y, z, r) in ((-3.7, 1.2, 22.0, 1.7), (3.8, 1.4, 17.6, 1.9), (-3.4, 1.6, 15.8, 1.5), (2.9, 1.6, 24.0, 1.5)):
        sc.ellipsoid((x, y, z), (r * 0.6, r, r * 1.2), BLACK, k=0.9)
    # the tail: from the top of the rump, hanging to the ground behind the heels, the switch spread on the grass
    tl = catmull([(0, 3.4, 15.8), (0.2, 4.9, 13.4), (0.4, 5.4, 9.0), (0.5, 5.2, 5.6), (0.6, 5.4, 4.0)], 12)
    sc.chain(list(tl), list(np.linspace(0.55, 0.32, 12)), BLACK, k=0.2)
    sc.ellipsoid(tl[-1] + np.array([0.2, 0.6, -0.1]), (0.9, 1.3, 0.55), TUFT, k=0.3, noise=(0.06, 9, 1))
    sc.capsule(tl[-3], tl[-1], 0.6, 0.85, TUFT, k=0.3, noise=(0.06, 9, 1))
    # the neck and a hanging dewlap of loose skin under it
    sc.capsule((0, 0.9, 25.0), (0, -0.4, 28.4), 2.6, 2.1, WHITE, k=0.8)
    sc.capsule((0, 1.6, 26.0), (0, 0.9, 28.8), 2.0, 1.7, BLACK, k=0.8)                          # black crest
    dew = catmull([(0, -1.6, 28.0), (0, -2.5, 26.9), (0, -2.8, 25.9)], 5)
    for i, p in enumerate(dew):
        sc.ellipsoid(p, (0.4, 0.7 - 0.06 * i, 0.8), WHITE, k=0.6)
    # forelegs: cow legs from the elbow down (forearm, knobbly knee, straight cannon, fetlock), both clamping the
    # haft, held upright before it, in the clefts of the hooves: right high, left low
    shaft_xy = np.array([-3.4, -6.0])
    for x, el, kn, hz in ((-1, (-3.3, -1.6, 22.2), (-4.4, -4.0, 21.2), 23.4), (1, (3.0, -1.8, 21.4), (0.6, -5.0, 19.6), 19.4)):
        el, kn = np.array(el, float), np.array(kn, float)
        grip = np.array([shaft_xy[0], shaft_xy[1], hz])
        toe = unit(np.array([grip[0] - kn[0], grip[1] - kn[1] + 0.6, 0.0]))
        fet = grip - toe * 1.25 + np.array([0, 0, -0.1])
        sc.capsule(el + np.array([0, 1.2, 0.6]), el, 1.4, 1.15, WHITE, k=0.7)                   # forearm root
        sc.capsule(el, kn, 1.0, 0.6, WHITE, k=0.3)                                               # tapering forearm
        sc.sphere(kn, 0.72, WHITE, k=0.12)                                                       # knobbly knee
        sc.box(kn + unit(kn - el) * 0.2, (0.55, 0.5, 0.6), 0.25, WHITE, axes=((1, 0, 0), unit(fet - kn)), k=0.15)
        sc.capsule(kn, fet, 0.5, 0.46, WHITE, k=0.08)                                            # straight cannon
        sc.sphere(fet, 0.58, WHITE, k=0.1)
        cloven(fet, toe, np.array([0, 0, -1.0]), spread=0.14)
    # the halberd, butt planted before its hooves, held upright in the clefts of both forehooves
    halberd(sc, (shaft_xy[0], shaft_xy[1], 3.0), 41.0, (-1, -0.35, 0))
    # the head: chin up, a stern level gaze straight ahead
    poll, muzzle = np.array([0, 0.3, 31.4]), np.array([0, -4.4, 30.0])
    hf = unit(muzzle - poll)
    F = Frame(poll, hf, (0, 0, 1), 1.0)
    with sc.dense(1.8):
        sc.capsule(poll, muzzle, 1.7, 1.3, FACE, k=0.6)
        sc.ellipsoid(F(0, 0.9, 0.3), (2.0, 1.5, 1.35), FACE, axes=(F.r, F.f), k=0.6)            # broad forehead
        sc.ellipsoid(F(0, 1.0, 0.6), (2.0, 1.3, 1.2), BLACK, axes=(F.r, F.f), k=0.6,
                     clip=(F.d(0, 1, -0.4), F(0, 1.25, 0.6)), clipk=0.4)                         # black poll
        sc.ellipsoid(F(0, -0.05, 0.2), (1.85, 1.7, 1.85), BLACK, axes=(F.r, F.f), k=0.6,
                     clip=(F.d(0, 1, -0.15), F(0, 0.95, 0.0)), clipk=0.4)                       # black back of the head
        for x in (-1, 1):
            sc.ellipsoid(F(x * 1.05, 1.5, -1.0), (0.7, 1.2, 1.0), FACE, axes=(F.r, F.f), k=0.5)  # jowls
        mz = muzzle + F.d(0, 0.3, -0.2) * 0.4
        sc.ellipsoid(mz, (1.45, 1.05, 1.15), MUZZLE, axes=(F.r, F.f), k=0.4, sharp=0.9)           # broad pink muzzle
        for x in (-1, 1):
            n_ = mz + F.d(x * 0.55, 1.0, 0.25) * 0.95
            sc.sphere(n_, 0.28, None, op="s", k=0.08)
            q = sc.surface(n_ + F.d(x * 0.55, 1.0, 0.25) * 2, -F.d(x * 0.55, 1.0, 0.25))
            if q is not None:
                with sc.detail(0.05):
                    sc.point(q, NOSTRIL, 1.0)
        sc.capsule(mz + F.d(-1, 0.5, -0.8) * 1.0, mz + F.d(1, 0.5, -0.8) * 1.0, 0.07, None, None, op="s", k=0.03)
        sc.ellipsoid(mz + F.d(0, -0.1, -1) * 1.0, (0.9, 0.7, 0.45), MUZZLE, axes=(F.r, F.f), k=0.3)  # chin
        # eyes on the sides, under low lids: grave, unblinking
        for x in (-1, 1):
            ec = F(x * 1.55, 1.55, 0.35)
            out = F.d(x * 1.0, 0.45, 0.05)
            sc.sphere(ec, 0.48, EYE, k=0.04, sharp=1.0, mat="gloss")
            with sc.detail(0.04):
                q = sc.surface(ec + out * 3 + F.u * 0.4, -unit(out * 3 + F.u * 0.4))
                if q is not None:
                    sc.point(q, "#f2f0ea", mat="gloss")
            sc.ellipsoid(ec + F.u * 0.22 + out * 0.08, (0.62, 0.6, 0.36), FACE, axes=(F.r, F.f), k=0.08,
                         sharp=0.97)                                                                 # heavy upper lid
            sc.capsule(ec + F.u * 0.5 - F.f * 0.4, ec + F.u * 0.55 + F.f * 0.4, 0.2, None, FACE, k=0.2)  # orbit
            # ears sticking straight out sideways, pink inside, below the horns
            e0 = F(x * 1.6, 0.0, 0.3)
            ed = F.d(x * 1.0, -0.15, -0.25)
            sc.ellipsoid(e0 + ed * 1.5, (1.6, 0.85, 0.2), BLACK, axes=(ed, unit(np.cross(ed, F.f) * x)), k=0.3)
            sc.ellipsoid(e0 + ed * 1.55 + F.f * 0.14, (1.2, 0.55, 0.14), MUZZLE,
                         axes=(ed, unit(np.cross(ed, F.f) * x)), k=0.04, sharp=1.0)
            # white horns: out sideways from the poll, curving forward and up to blunt tips
            h0 = F(x * 1.2, 0.3, 1.0)
            hp = [h0, h0 + F.d(x, 0, 0.2) * 1.6, h0 + F.d(x * 1.0, 0.5, 0.8) * 2.7, h0 + F.d(x * 0.75, 0.9, 1.5) * 3.2]
            sc.chain(hp, [0.55, 0.45, 0.3, 0.12], HORN, k=0.1, sharp=0.97)
        sc.chain([F(0, 0.4, 1.3), F(0.2, 1.0, 1.5), F(0.1, 1.5, 1.2)], [0.5, 0.4, 0.15], TUFT, k=0.2,
                 noise=(0.05, 9, 1))                                                                  # poll tuft
    return _beast_fig({"head": F(0, 1.8, 0.2)})


CREATURES3 = {"smearmeier": smearmeier, "giant_ant": giant_ant, "acid_ant": acid_ant, "cow_halberd": cow_halberd}
