"""Saints and sinners, blades and fae: the holy nun and the friar, the chainsaw nun, a three-winged war angel, a
kindly demon with a knife and a gun, an anime swordfighter, a ninja, a shrine maiden in a storm of seals, a fae
knight with an energy sword, a changeling, and a cyclops. Original designs. Helpers: wimple (nun's headdress),
open_book, feather_wing, leaves, shuriken.
"""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from monsters import tail
from scene import unit, shade, perp_frame
from characters2 import (std_material, legs, robe, hood_up, ribbon, sword, shaft, grin, plate_armour, arm_down,
                         IDLE, WIDE, IRON, STEEL, GOLD, SILVER, WOOD, WOOD_DK, LEATHER, LEATHER_DK)
from squad import place_hand, hold, anchor
from horde import hold_shaft
from oddities import splat, eyeball
from legion import revolver
from specialists import chainsaw, star_burst, burst, frame, magic_materials, HOLY, HOLY_LT

BLOOD = "#7a1010"


# ---------------------------------------------------------------- helpers
def wimple(sc, f, white, black):
    """Nun's headdress: a white coif framing the face, white guimpe over the shoulders, black veil behind."""
    hp = f.hp
    opening = unit(hp(0, -1, -0.1) - f.J["head"])
    up = unit(hp(0, 0, 1) - f.J["head"])
    with sc.dense(1.4):
        sc.ellipsoid(hp(0, 0.15, 0.0), (1.72, 1.95, 2.05), white, shell=0.15, k=0.2, sharp=0.95,
                     clip=(opening, hp(0, -1.25, 0)), clip2=((0, 0, -1), hp(0, 0, -2.4)), clipk=0.12)
        sc.ellipsoid(f.J["neck"] + (0, -0.1, -0.5), (2.5, 2.05, 1.3), white, k=0.3, sharp=0.9)
        sc.ellipsoid(hp(0, 0.35, 0.45), (1.98, 2.1, 1.8), black, shell=0.14, k=0.2, sharp=0.95,
                     clip=(opening, hp(0, -0.85, 0)), clip2=((0, 0, -1), hp(0, 0, -1.0)), clipk=0.12)
        sc.torus(hp(0, 0.05, 0.75), up, 1.86, 0.11, colour=white, k=0.04)  # bandeau at the brow
        sc.chain([hp(0, 1.3, -0.3), f.t(0, 2.3, 23.2), f.t(0, 2.6, 19.8)], [1.75, 1.85, 1.5], black, k=0.4,
                 noise=(0.04, 4, 0))  # veil falling down the back


def open_book(sc, c, n, spine, cover, pages, spread=0.22):
    n, spine = unit(n), unit(spine)
    x = unit(np.cross(spine, n))
    for s_ in (-1, 1):
        px = unit(x * s_ + n * spread)
        sc.box(c + px * 0.82 - n * 0.1, (0.84, 1.08, 0.08), 0.04, cover, axes=(px, spine), k=0.04)
        sc.box(c + px * 0.76 + n * 0.06, (0.74, 0.98, 0.13), 0.04, pages, axes=(px, spine), k=0.04)


def feather_wing(sc, root, out, up, span, colour, tip=None, droop=0.0):
    """Feathered wing in the plane of out/up: a bone arc along the leading edge, long primaries toward the tip,
    shorter coverts over them. Feathers hang toward -up and sweep outward near the tip."""
    out, up = unit(out), unit(up)
    up = unit(up - out * np.dot(up, out))
    nrm = unit(np.cross(out, up))
    s = span / 8.0
    root = np.asarray(root, float)
    elbow = root + out * span * 0.42 + up * span * 0.25
    end = elbow + out * span * 0.55 + up * span * (0.1 - droop)
    sc.chain([root, elbow, end], [0.45 * s, 0.32 * s, 0.16 * s], colour, k=0.2, sharp=0.95)

    def bone(t):
        return root + (elbow - root) * (t / 0.45) if t < 0.45 else elbow + (end - elbow) * ((t - 0.45) / 0.55)
    for row, (lf, wf, off) in enumerate(((1.0, 0.55, -0.06), (0.55, 0.6, 0.1))):
        n = 11 if row == 0 else 9
        for i in range(n):
            t = 0.08 + 0.92 * i / (n - 1)
            p = bone(t)
            ln = span * (0.3 + 0.38 * t) * lf
            fd = unit(-up * (1.0 - 0.75 * t) + out * (0.15 + 0.95 * t))
            wa = unit(np.cross(nrm, fd))
            col = tip if (tip and row == 0 and i >= n - 4) else colour
            sc.ellipsoid(p + fd * ln * 0.48 + nrm * off, (ln * 0.5, wf * s * 1.1, 0.16), col, axes=(fd, wa), k=0.12,
                         sharp=0.9)
    return end


def leaves(sc, f, spots, colours, seed=0, size=0.55):
    """Leaves stuck all over: each spot is probed onto the body from outside."""
    rng = np.random.default_rng(seed)
    for i, (p, d) in enumerate(spots):
        q = sc.surface(np.asarray(p, float) - unit(d) * 4, unit(d), reach=6)
        if q is None:
            continue
        n = -unit(d)
        a = rng.uniform(0, 2 * np.pi)
        u, v = perp_frame(n)
        ax = u * np.cos(a) + v * np.sin(a)
        sc.ellipsoid(q + n * 0.08, (size * rng.uniform(0.8, 1.2), size * 0.5, 0.1), colours[i % len(colours)],
                     axes=(ax, np.cross(n, ax)), k=0.06, sharp=0.9)


def hanging_leaves(sc, spots, colours, seed=0, length=1.5, width=0.75, droop=0.85):
    """Big leaves hung on the body like shingles: each spot (p, inward dir) is probed onto the surface and a leaf
    hangs from it, tip down, standing slightly off the body. Overlapping rows read as a leaf garment."""
    rng = np.random.default_rng(seed)
    for i, (p, d) in enumerate(spots):
        d = unit(d)
        q = sc.surface(np.asarray(p, float) - d * 1.5, d, reach=3.5)
        if q is None:
            continue
        n = -d
        down = unit(np.array([0, 0, -droop]) + n * (0.25 - droop * n[2]))  # hang, tilted out a little
        side = unit(np.cross(n, down))
        a = rng.uniform(-0.35, 0.35)
        down, side = down * np.cos(a) + side * np.sin(a), side * np.cos(a) - down * np.sin(a)
        ln, wd = length * rng.uniform(0.85, 1.15), width * rng.uniform(0.85, 1.15)
        c = q + n * 0.12 + down * ln * 0.42
        col = colours[int(rng.integers(len(colours)))]
        sc.ellipsoid(c, (ln * 0.5, wd * 0.5, 0.11), col, axes=(down, side), k=0.08, sharp=0.95)
        sc.capsule(q + n * 0.05, c + down * ln * 0.3 + n * 0.08, 0.06, 0.04, shade(col, 0.85), k=0.04)  # midrib


def shuriken(sc, c, n, r=0.9, colour="#9aa2ae"):
    n = unit(n)
    u, v = perp_frame(n)
    for a in (0.0, np.pi / 2):
        ax = u * np.cos(a) + v * np.sin(a)
        sc.box(c, (r, 0.24, 0.1), 0.03, colour, axes=(ax, np.cross(n, ax)), k=0.03, sharp=1.0)
    for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):
        ax = u * np.cos(a + np.pi / 4) + v * np.sin(a + np.pi / 4)
        sc.sphere(c + ax * r * 0.42, 0.16, None, op="s", k=0.02)  # notches between the points
    sc.cylinder(c, n, 0.18, 0.2, 0.02, None, op="s", k=0.02)


def belted_skirt(sc, f, colour, belt_z, hem, r_hem, belt=None, buckle=None, ry=1.65, expo=0.75, folds=8, famp=0.4,
                 shell=0.18, noise=None, foot_off=(0.0, 0.0), belt_thick=0.34, **kw):
    """Skirt/kilt/hakama that joins the torso all the way round: its top rim runs exactly under the belt (same
    radii), it follows the torso lean/drop, and flares fast enough (expo < 1) to clear the hips."""
    top = f.t(0, 0.08, belt_z)
    rw = 1.95 * f.w + 0.28
    bot = np.array([foot_off[0], 0.08 + foot_off[1]])
    sc.cone(bot[0], bot[1], hem, top[2], r_hem, rw, colour, folds=folds, famp=famp, shell=shell, expo=expo,
            squash=rw / ry, lean=(top[0] - bot[0], top[1] - bot[1]), k=0.3, noise=noise, **kw)
    if belt:
        f.belt(belt_z, belt, buckle, thick=belt_thick, rw=rw, ry=ry)
    return top


def fitted_robe(sc, f, colour, hem=3.05, r0=5.0, top=21.2, folds=8, famp=0.4, feet=None, trim=None, expo=1.7):
    """Floor-length robe whose top runs up inside the ribcage, so it reads as one garment with the bodice rather
    than a cone with a shelf at the waist (front and back). Builds the torso too, like characters2.robe."""
    for s, x in ((R, -1.3), (L, 1.4)):
        f.J["ankle" + s], f.J["foot" + s] = np.array([x, -0.6, 4.0]), unit((0.2 * np.sign(x), -1, 0))
        f.foot(s, feet or LEATHER_DK, 1.05)
    tp = f.t(0, 0.15, top)
    r1 = 2.0 * f.w
    sc.cone(0, 0.1, hem, tp[2], r0, r1, colour, folds=folds, famp=famp, expo=expo, squash=1.2,
            lean=(tp[0], tp[1] - 0.1), k=0.45)
    if trim:
        sc.torus((0, 0.1, hem + 0.35), (0, 0, 1), r0 - 0.05, 0.25, Rv=(r0 - 0.05) / 1.2, colour=trim, k=0.15)
    f.torso(colour=colour, chest=False)


# ---------------------------------------------------------------- holy
def nun_cleric(sc):
    """A nun reading from an open book, a small sun of holy light held up in her other hand."""
    SKIN, HABIT, WHITE = "#e8c2a4", "#1c1c22", "#ece8de"
    std_material(sc); magic_materials(sc); sc.material("satin", HABIT, WHITE)
    base(sc, ground="#6d6656", rock="#857d70", rocks=[(6.8, 5, 1.3, 1.0, 0.5), (-7, -4, 1.0, 0.8, 0.4)])
    f = Figure(sc, SKIN, build="slim", female=True, head_tilt=0.18, head_turn=0.12, nose=0.9, eye="#3a4a6a")
    fitted_robe(sc, f, HABIT, r0=4.8, folds=8)
    f.belt(18.4, "#2e2018", None, thick=0.25, ry=1.55)
    for i, t in enumerate(np.linspace(0, 1, 9)):  # prayer beads hanging from the belt
        p = f.t(1.2 + 0.3 * t, -1.45 - 0.4 * np.sin(np.pi * t * 0.8), 18.0 - 5.0 * t)
        out = unit(np.array([p[0], p[1] - 0.1, 0]))
        q = sc.surface(p + out * 4, -out)
        if q is not None:  # lying on the habit, not hanging in the air
            sc.sphere(q + out * 0.1, 0.2, "#5a3a22", k=0.06)
            last, lout = q, out
    sc.cylinder(last + lout * 0.12 - np.array([0, 0, 0.5]), lout, 0.42, 0.08, 0.04, GOLD, k=0.06)
    c = f.t(1.1, -4.0, 19.4)
    n = unit((0, 0.55, 1))
    spine = unit(np.cross(n, (1, 0, 0)))
    place_hand(f, L, c - n * 0.05, unit((-0.35, -1, 0.3)), n, "open", pole=(1, 0.3, -0.8))
    open_book(sc, c, n, spine, "#5a1e1a", "#efe6cc")
    fw = unit((0.1, -1, 0.35))
    place_hand(f, R, f.J["shoulderR"] + (-0.5, -3.4, 4.2), fw, unit(np.array([0, 0.35, 1]) - fw * np.dot((0, 0.35, 1), fw)),
               "open", pole=(-1, 0.3, -0.6))
    for sd in (R, L):
        f.sleeve(sd, HABIT, thick=0.22, flare=0.45, to=0.85, cuff=WHITE)
    orb = f.J["gripR"] + np.array([0, 0, 1.2])
    sc.sphere(orb, 0.62, HOLY_LT, k=0.1, sharp=0.6, mat="glow")
    sc.torus(orb, (0, -1, 0.3), 1.0, 0.1, colour=HOLY, k=0.03, mat="glow")
    star_burst(sc, orb, HOLY, count=18, r_in=0.7, r_out=2.8, rad=0.14, seed=21, min_z=-0.5)
    sc.capsule(f.J["gripR"], orb, 0.14, None, HOLY, k=0.04, mat="glow")
    f.head()
    f.brows("#5a3a2a", 0.6)
    wimple(sc, f, WHITE, HABIT)
    return f


def friar(sc):
    """A round, cheerful friar: tonsure, rope belt, a staff crowned with a little sun and a lantern of holy light."""
    SKIN, ROBE, ROPE, HAIR = "#d9a47e", "#6a4a2e", "#c8b48a", "#8a6a4a"
    std_material(sc); magic_materials(sc); sc.material("satin", ROBE)
    base(sc, ground="#5f6a45", grass="#5a7a33", tufts=[(-6, 4, 5, 1.1), (6.5, -4, 4, 1.0)], rocks=[(7, 5, 1.2, 1.0, 0.5)])
    f = Figure(sc, SKIN, build="heavy", head_turn=0.2, head_tilt=0.02, nose=1.3)
    robe(sc, f, ROBE, r0=5.6, folds=8, feet=LEATHER)
    sc.ellipsoid(f.t(0, -0.6, 19.0), (2.9, 2.6, 2.8), ROBE, k=0.8, sharp=0.75, noise=(0.04, 4, 0))  # round belly
    sc.torus(f.J["neck"] + (0, 0.55, -0.4), (0, 0.35, 1), 1.95, 0.55, colour=ROBE, k=0.3, noise=(0.04, 4, 0))
    sc.ellipsoid(f.t(0, 2.5, 23.2), (1.7, 0.8, 1.3), ROBE, k=0.4)  # hood lying down the back
    sc.torus(f.t(0, -0.3, 17.6), (0, 0, 1), 3.05, 0.2, Rv=2.75, colour=ROPE, k=0.08, noise=(0.03, 10, 2))
    out = unit((0.72, 0.7, 0))  # a little book of hours hung from the rope, on his left hip at the back
    q = sc.surface(f.t(0, 0.1, 15.2) + out * 7, -out)
    if q is not None:
        tan = unit(np.cross((0, 0, 1), out))
        up_ = unit(np.array([0, 0, 1]) + out * 0.12)
        bc = q + out * 0.3
        ax = (tan, unit(out - up_ * np.dot(out, up_)))
        with sc.scaled(1.4, pivot=q):  # big enough to read at table distance
            for sd in (-1, 1):  # covers
                sc.box(bc + ax[1] * 0.26 * sd, (0.78, 0.06, 1.0), 0.05, "#5a1c1c", axes=ax, k=0.04, sharp=1.0)
            sc.box(bc - tan * 0.74, (0.07, 0.3, 1.0), 0.06, "#5a1c1c", axes=ax, k=0.04, sharp=1.0)  # spine
            sc.box(bc + tan * 0.04, (0.72, 0.22, 0.94), 0.03, "#e8dcbc", axes=ax, k=0.03, sharp=1.0)  # pages
            sc.box(bc + tan * 0.8, (0.06, 0.34, 0.16), 0.03, GOLD, axes=ax, k=0.03, sharp=1.0)  # clasp
        top_ = q + (bc + up_ * 0.95 - tan * 0.3 - q) * 1.4
        bt = f.t(0, -0.3, 17.6) + np.array([3.05 * out[0], 2.75 * out[1], 0]) * 0.97
        sc.chain([top_, top_ + up_ * 0.6 + out * 0.15, bt], [0.12, 0.12, 0.13], LEATHER, k=0.05)
    cord = [f.t(-1.3, -3.0, 17.4), f.t(-1.45, -3.0, 14.5), f.t(-1.55, -2.7, 11.2)]
    sc.chain(cord, [0.17] * 3, ROPE, k=0.1, noise=(0.03, 10, 2))
    for p in cord[1:]:
        sc.sphere(p, 0.3, ROPE, k=0.08)
    hold_shaft(f, L, f.J["shoulderL"] + (1.4, -2.6, -3.0), (0.05, -0.05, 1), (-1, 0, 0), pole=(1, 0.4, -0.8))
    g, d = f.J["gripL"], unit((0.05, -0.05, 1))
    _, top = shaft(sc, g, d, g[2] - 3.1, 7.0, 0.2, WOOD)
    sc.torus(top + d * 0.7, (0, -1, 0), 0.75, 0.12, colour=GOLD, k=0.04)
    sc.sphere(top + d * 0.7, 0.4, HOLY_LT, k=0.08, mat="glow")
    burst(sc, top + d * 0.7, (0, -1, 0), HOLY, count=12, r_in=0.55, r_out=1.8, rad=0.12, seed=22)
    place_hand(f, R, f.J["shoulderR"] + (-0.8, -2.8, -5.6), (0, -1, 0), (0, 0, -1), "grip", pole=(-1, 0.4, -0.3))
    for sd in (R, L):
        f.sleeve(sd, ROBE, thick=0.25, flare=0.5, to=0.85)
    gr = f.J["gripR"]
    lc = gr + np.array([0, 0, -1.9])
    sc.capsule(gr + (0, 0, 0.25), lc + (0, 0, 1.0), 0.1, None, IRON, k=0.03)
    for z in (0.95, -0.95):
        sc.cylinder(lc + (0, 0, z), (0, 0, 1), 0.68, 0.13, 0.05, IRON, k=0.04)
    sc.capsule(lc - (0, 0, 0.8), lc + (0, 0, 0.8), 0.5, None, HOLY_LT, k=0.1, mat="glow")
    star_burst(sc, lc, HOLY, count=14, r_in=0.75, r_out=2.4, rad=0.13, seed=23, min_z=-0.7)
    f.head()
    f.brows(HAIR, 1.2)
    up = unit(f.hp(0, 0, 1) - f.J["head"])
    with sc.detail(0.15):  # tonsure: a ring of hair round a bald crown
        sc.torus(f.hp(0, 0.25, 0.55), up, 1.48, 0.38, colour=HAIR, k=0.2, noise=(0.05, 9, 1),
                 clip=(unit(f.hp(0, -1, 0.3) - f.J["head"]), f.hp(0, -1.0, 0.5)), clipk=0.15)
    for s_ in (-1, 1):  # round rosy cheeks
        q = sc.surface(f.hp(s_ * 0.85, -3, -0.45), unit(f.J["head"] - f.hp(0, -1, 0)))
        if q is not None:
            sc.sphere(q, 0.3, "#d98a78", k=0.15)
    return f


# ---------------------------------------------------------------- sinners
def chainsaw_nun(sc):
    """A nun who has decided to take matters into her own hands: chainsaw raised, habit spattered, grinning."""
    SKIN, HABIT, WHITE, EYE = "#e2c0a8", "#1a1a20", "#e6e0d2", "#e0281c"
    std_material(sc); magic_materials(sc); sc.material("satin", HABIT, WHITE); sc.material("gloss", BLOOD)
    sc.material("glow", EYE)
    base(sc, ground="#5a5450", rock="#6e6862", rocks=[(-7, 5, 1.4, 1.0, 0.5)])
    with sc.part("base"):
        splat(sc, (3.5, -3.5, 5), (0, 0, 1), 1.6, BLOOD, seed=3, density=0.15)
        splat(sc, (-5.0, -1.0, 5), (0, 0, 1), 1.0, BLOOD, seed=4, density=0.15)
    f = Figure(sc, SKIN, build="avg", female=True, lean=0.15, drop=0.8, head_tilt=-0.05, head_turn=0.2, eye=EYE)
    # skirt first (so the slit cutter below only touches it), then the legs striding out under the hem
    belted_skirt(sc, f, HABIT, 17.6, 3.5, 5.0, ry=1.7, expo=0.8, folds=9, famp=0.5, noise=(0.05, 4, 0),
                       foot_off=(-0.2, -0.35), clip=(unit((0.15, -0.45, -1)), (0, 0, 5.6)), clipk=0.2)
    for a in np.linspace(0.3, np.pi - 0.3, 6):  # torn hem at the back
        x, y = 4.6 * np.cos(a), 0.3 + 3.6 * np.sin(a)
        sc.sphere((x, y, max(3.8, 5.6 + 0.15 * x - 0.45 * y)), 0.7, None, op="s", k=0.15)
    legs(f, (((-1.5, -2.3, 9.9), (-1.9, -3.6, 4.2), (-0.3, -1, 0)), ((1.6, 1.0, 9.6), (2.2, 2.7, 4.2), (0.3, -1, 0))))
    f.boots("#141414", height=0.4)
    f.torso(colour=HABIT)
    f.shirt(HABIT, thick=0.2, noise=(0.03, 4, 0))
    f.belt(17.6, "#2a1e16", "#8a8a80", thick=0.34, rw=1.95 * f.w + 0.28, ry=1.7)
    d, u = unit((-0.25, -0.55, 0.8)), unit((0.0, 0.8, 0.55))
    P0 = anchor(f, 1.0, -2.6, -3.4)
    hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.6))
    dd, uu, vv = frame(d, u)
    hold_shaft(f, L, P0 + dd * 1.7 + uu * 1.47, dd, -uu, pole=(1, 0.2, -0.8))
    for sd in (R, L):
        f.sleeve(sd, HABIT, thick=0.2, to=0.7, cuff=WHITE)
    chainsaw(sc, P0, d, u, body="#c8b432")
    with sc.detail(0.08):
        for i, (x, z) in enumerate(((-0.8, 21.5), (0.9, 19.0), (-0.3, 15.2), (1.4, 11.0), (-1.6, 8.0))):
            splat(sc, f.t(x, -6, z), (0, -1, 0), 0.75, BLOOD, seed=10 + i, density=0.12)
    f.head()
    f.brows("#3a2a1e", 0.8)
    grin(sc, f, width=0.62, lift=0.24)
    wimple(sc, f, WHITE, HABIT)
    with sc.detail(0.08):
        splat(sc, f.hp(0.9, -4, -0.6), unit(f.hp(0, -1, 0) - f.J["head"]), 0.45, BLOOD, seed=20, density=0.1)
        splat(sc, f.hp(-1.2, -4, 0.6), unit(f.hp(0, -1, 0) - f.J["head"]), 0.4, BLOOD, seed=21, density=0.1)
    return f


def war_angel(sc):
    """An angel come to fight: silver plate, a flanged mace raised, three great wings, and a face of perfect calm."""
    SKIN, HAIR, ARM, ROBE, FEATH, FEATH_DK = "#f0d6c0", "#e8d090", SILVER, "#f2eee4", "#f6f3ec", "#cfc8b6"
    std_material(sc); magic_materials(sc); sc.material("metal", ARM, GOLD); sc.material("satin", ROBE, FEATH, FEATH_DK)
    base(sc, ground="#7a7468", rock="#9a9488", rocks=[(-7, 5, 1.4, 1.1, 0.6), (7, -4, 1.0, 0.8, 0.4)])
    f = Figure(sc, SKIN, build="muscular", female=True, head_tilt=-0.04, head_turn=-0.08, nose=0.9, eye="#5a7aa0")
    legs(f, WIDE)
    f.trousers(ROBE, thick=0.2)
    f.boots(ARM, height=0.45)
    f.torso(colour=ROBE)
    f.shirt(ROBE, thick=0.18)
    sc.cone(0, 0.2, 7.0, 17.6, 3.7, 2.5, ROBE, folds=9, famp=0.45, shell=0.16, expo=1.1, k=0.3,
            clip=((0, -1, 0), (0, -1.6, 0)), clipk=0.2)  # skirt, split at the front for the stride
    hold_shaft(f, R, f.J["shoulderR"] + (-1.3, -2.4, 3.4), unit((0.15, -0.35, 1)), (1, 0, 0), pole=(-1, 0.3, -0.6))
    place_hand(f, L, f.J["shoulderL"] + (2.4, -3.4, -3.0), (0.4, -0.8, -0.2), (0, 0, -1), "open", pole=(1, 0.3, -0.6))
    for sd in (R, L):
        f.sleeve(sd, ROBE, thick=0.15, to=0.55)
    plate_armour(sc, f, ARM, trim=GOLD)
    f.belt(17.6, GOLD, GOLD, thick=0.3)
    g, d = f.J["gripR"], unit(f.J["gripaxisR"])
    shaft(sc, g, d, 1.3, 5.6, 0.3, WOOD_DK)  # a long, heavy haft
    h = g + d * 6.6
    sc.sphere(h, 1.25, ARM, k=0.05, sharp=1.0)  # big flanged head
    u_, v_ = perp_frame(d)
    for a in np.linspace(0, np.pi, 4, endpoint=False):
        sc.box(h, (1.95, 0.16, 1.4), 0.08, ARM, axes=(u_ * np.cos(a) + v_ * np.sin(a), d), k=0.04, sharp=1.0)
    sc.octa(h + d * 1.8, 0.55, 2.0, GOLD, k=0.04)
    sc.torus(h - d * 1.45, d, 0.55, 0.16, colour=GOLD, k=0.03)  # collar under the head
    for t in (0.0, 1.2):
        sc.torus(g + d * (3.8 + t), d, 0.38, 0.12, colour=GOLD, k=0.02)
    for sx, out, up, span in ((-1, (-1, 0.45, 0.35), (0, 0.2, 1), 10.0), (1, (1, 0.45, 0.35), (0, 0.2, 1), 10.0),
                              (1, (1, 0.6, -0.55), (0.3, 0.3, 1), 7.5)):
        root = f.t(sx * 0.85, 1.45, 22.6 if span > 9 else 20.6)
        feather_wing(sc, root, out, up, span, FEATH, tip=FEATH_DK)
    f.head()
    f.brows(shade(HAIR, 0.8), 0.6)
    f.hair("long", HAIR, length=1.1)
    for s_ in (-1, 1):  # eyes closed: lids drawn down over them
        q = sc.surface(f.hp(s_ * 0.52, -3, 0.0), unit(f.J["head"] - f.hp(0, -1, 0)))
        if q is not None:
            sc.ellipsoid(q + (0, 0.04, 0.02), (0.3, 0.12, 0.16), SKIN, k=0.05)
            sc.capsule(q + (-0.24, -0.06, -0.08), q + (0.24, -0.06, -0.08), 0.04, None, shade(SKIN, 0.6), k=0.02)
    hc = f.hp(0, 1.5, 0.9)
    n = unit(f.hp(0, 1, 0.15) - f.J["head"])
    sc.torus(hc, n, 2.0, 0.14, colour=HOLY, k=0.03, mat="glow")
    burst(sc, hc, n, HOLY, count=8, r_in=0.5, r_out=2.0, rad=0.11, seed=24)
    return f


def human_demon(sc):
    """A demon you'd lend your car to: warm smile, neat bob, cardigan, pearls and pressed slacks; red horns, a spaded
    tail, a knife held like a bouquet and a big revolver raised beside her shoulder, muzzle politely to the sky."""
    SKIN, HAIR, HILT, BLOUSE, CARDI, SLACKS, TAIL = ("#e9b3a2", "#3a1e2a", "#2a2024", "#efe8da", "#3f7f7a",
                                                     "#3a3440", "#9a2a3a")
    HORN = shade(TAIL, 0.92)  # horns the same red as the tail
    std_material(sc); sc.material("satin", BLOUSE, CARDI, SLACKS); sc.material("gloss", HORN, HILT, "#f4f0e8")
    base(sc, ground="#5a524c", rock="#706660", rocks=[(7, 5, 1.2, 1.0, 0.5)])
    f = Figure(sc, SKIN, build="slim", female=True, head_tilt=0.1, head_turn=-0.15, nose=0.9, eye="#6a3a1a",
               lips="#b0505a")
    legs(f, IDLE)
    f.trousers(SLACKS, thick=0.2)
    for sd in (R, L):  # pressed crease down the front of each leg
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        sc.capsule(hip + (kn - hip) * 0.2 + (0, -1.3, 0), kn + (0, -0.95, 0), 0.07, None, SLACKS, k=0.15)
    f.boots("#2a1e1e", height=0.22)
    f.torso(colour=BLOUSE)
    f.shirt(BLOUSE, thick=0.16, to_hips=False)
    f.shirt(CARDI, thick=0.34, noise=(0.03, 6, 1), to_hips=False)
    f.belt(17.2, SLACKS, None, thick=0.3)  # slacks' waistband
    for z in (22.2, 21.0, 19.8, 18.6):
        q = sc.surface(f.t(0.15, -5, z))
        if q is not None:
            sc.sphere(q, 0.15, "#e8dcc0", k=0.03)
    for s_ in (-1, 1):  # blouse collar points over the cardigan
        sc.box(f.t(s_ * 0.55, -1.5, 24.0), (0.4, 0.08, 0.3), 0.06, BLOUSE,
               axes=((1, 0, -0.35 * s_), (0, 1, 0)), k=0.08)
    sc.torus(f.J["neck"] + (0, -0.1, -0.35), (0, 0.25, 1), 1.15, 0.13, colour="#f4f0e8", k=0.04)  # pearls
    fw = unit((-0.08, -0.3, 1))  # pistol grip: fingers along the bore, barrel up beside the shoulder
    s_up = unit(np.array([0.3, 1.0, 0]) - fw * np.dot((0.3, 1.0, 0), fw))  # top of the gun toward her
    place_hand(f, R, f.J["shoulderR"] + (-0.2, -2.0, -1.6), fw, np.cross(s_up, fw), pole=(-0.6, 0.3, -1))
    hold_shaft(f, L, f.J["shoulderL"] + (-0.9, -3.0, -5.0), (0.1, -0.15, 1), (-1, 0, 0), pole=(1, 0.4, -0.6))
    for sd in (R, L):
        f.sleeve(sd, CARDI, thick=0.24, to=0.9, cuff=shade(CARDI, 0.8), noise=(0.03, 6, 1))
    revolver(sc, f.J["gripR"], unit(f.J["gripaxisR"]), fw, s=1.7)
    sword(sc, f.J["gripL"], f.J["gripaxisL"], length=3.6, width=0.42, blade="#c9ccd1", hilt=HILT, grip=HILT,
          guard=0.45, face=(1, 0, 0), thick=0.1)
    tail(sc, f.t(0, 1.6, 16.4), (0.35, 1, -0.5), 8.0, 0.35, TAIL, droop=0.15, curl=1.4, n=12, tip="spade")
    f.head()
    f.brows(HAIR, 0.6)
    f.hair("short", HAIR)
    with sc.detail(0.15):  # a neat chin-length bob
        for s_ in (-1, 1):
            sc.ellipsoid(f.hp(s_ * 1.3, 0.3, -0.5), (0.55, 1.4, 1.25), HAIR, k=0.35, noise=(0.04, 9, 1))
        sc.ellipsoid(f.hp(0, 0.9, -0.6), (1.5, 1.0, 1.3), HAIR, k=0.35, noise=(0.04, 9, 1))
    for s_ in (-1, 1):  # small swept-back horns
        sc.chain([f.hp(s_ * 0.85, -0.5, 1.35), f.hp(s_ * 1.2, 0.2, 2.05), f.hp(s_ * 1.3, 1.1, 2.3)], [0.3, 0.2, 0.08],
                 HORN, k=0.08, sharp=0.95)
        sc.sphere(f.hp(s_ * 1.5, -0.1, -0.85), 0.15, "#f4f0e8", k=0.03)  # pearl earrings
        q = sc.surface(f.hp(s_ * 0.72, -1.4 - 3, -1.0), unit(f.J["head"] - f.hp(0, -1, 0)))
        if q is not None:  # the corners of the mouth turned up
            sc.capsule(q, q + unit(f.hp(s_ * 1, 0, 0.8) - f.J["head"]) * 0.25, 0.05, None, shade(SKIN, 0.7), k=0.02)
    return f


# ---------------------------------------------------------------- blades
def blade_rush(sc):
    """Anime swordfighter: spiky hair, crouched low and coiled to spring, a sword of light trailing behind and
    energy boiling up off the ground around her."""
    SKIN, HAIR, GI, JACKET, SASH, AURA, CORE = ("#efc8a8", "#c8203a", "#1e2a4a", "#ece6da", "#c8203a", "#6ff0ff",
                                                "#e8ffff")
    std_material(sc); sc.material("glow", AURA, CORE); sc.material("satin", GI, JACKET, SASH, HAIR)
    base(sc, ground="#4a4a52", rock="#5e5e66", rocks=[(-7, 5, 1.2, 1.0, 0.5)])
    rng = np.random.default_rng(31)
    with sc.part("base"):  # energy boiling up off the ground
        sc.group = "figure"  # the tall tongues of it shape the profile: figure part (impostor), not base
        for a in np.linspace(0, 2 * np.pi, 13, endpoint=False):
            r0 = rng.uniform(3.8, 5.2)
            p0 = np.array([r0 * np.cos(a), r0 * np.sin(a) + 0.5, 3.1])
            h = rng.uniform(2.5, 5.5)
            sc.capsule(p0, p0 + (-np.cos(a) * 0.8, -np.sin(a) * 0.8 + 0.4, h), 0.42, 0.1, AURA, k=0.15,
                       sharp=0.5, mat="glow")
        sc.group = "base"
        sc.torus((0, 0.5, 3.15), (0, 0, 1), 4.6, 0.22, colour=AURA, k=0.1, mat="glow")
    f = Figure(sc, SKIN, build="slim", female=True, lean=0.4, drop=4.6, head_tilt=-0.45, head_turn=-0.1,
               eye="#1a6a8a")
    legs(f, (((-2.0, -4.4, 8.6), (-2.3, -3.9, 4.1), (-0.3, -1, 0)), ((2.1, 3.0, 6.0), (2.6, 7.0, 4.4), (0.15, -1, 0))))
    f.trousers(GI, thick=0.32)
    f.boots("#1a1a1a", height=0.3)
    f.torso(colour=JACKET)
    f.shirt(JACKET, thick=0.22)
    with sc.tag("sash"):  # tagged: the sash shares the hair's red, but colour schemes can part them
        sc.torus(f.t(0, 0.1, 17.3), (0, 0, 1), 2.1, 0.35, Rv=1.65, colour=SASH, k=0.15)
        sc.chain([f.t(1.6, 1.2, 17.0), f.t(2.4, 3.6, 17.6), f.t(2.8, 6.0, 18.6)], [0.4, 0.32, 0.2], SASH, k=0.2)
    hold_shaft(f, R, anchor(f, -1.0, 1.4, -5.6), unit((-0.15, 1, 0.55)), (1, 0, 0), pole=(-1, 0.2, -0.6))
    place_hand(f, L, f.J["shoulderL"] + (0.2, -5.6, -2.4), (0, -1, -0.3), (0, 0, -1), "open", pole=(1, 0.3, -0.6))
    for sd in (R, L):
        f.sleeve(sd, JACKET, thick=0.2, to=0.55)
        f.wraps(sd, "#e8e0d0", 0.5)
    g, d = f.J["gripR"], unit(f.J["gripaxisR"])
    sword(sc, g, d, length=8.6, width=0.34, blade=CORE, hilt="#2a2a2a", grip=SASH, guard=0.6, curved=0.06,
          face=(1, 0, 0), thick=0.1)
    tipp = g + d * 9.3
    sc.capsule(g + d * 1.2, tipp, 0.32, 0.12, AURA, k=0.2, sharp=0.5, mat="glow")  # light sheathing the blade
    for i in range(3):  # crackle off the forward hand
        w = f.J["gripL"]
        pts = [w]
        for k in range(4):
            pts.append(pts[-1] + np.array([rng.uniform(-0.7, 0.7), -0.6, rng.uniform(-0.6, 0.6)]))
        sc.chain(pts, [0.13] * len(pts), AURA, k=0.05, mat="glow")
    f.head()
    f.brows(HAIR, 0.8)
    hp = f.hp
    with sc.detail(0.15), sc.tag("hair"):  # a wild mane of spikes swept up and back, no cap or band: the spikes ARE the silhouette
        sc.ellipsoid(hp(0, 0.3, 0.4), (1.55, 1.8, 1.75), HAIR, k=0.15, noise=(0.05, 9, 1),
                     clip=(unit(hp(0, -1, -0.6) - f.J["head"]), hp(0, -0.75, 0.65)), clipk=0.15)
        for i in range(34):  # spikes from all over the scalp, longest at the crown and the back
            a = rng.uniform(-1.6, 1.6)  # around the head (0 = straight back)
            e = rng.uniform(-0.5, 1.25)  # elevation
            dr = unit(np.array([np.sin(a) * np.cos(e), 0.35 + 0.75 * np.cos(a) * np.cos(e), np.sin(e) + 0.35]))
            p0 = hp(*(dr * 1.25))
            ln = rng.uniform(1.8, 3.6) * (1.0 + 0.3 * max(0.0, np.cos(a)))
            bend = np.array([0, 0.5, 0.25]) + rng.uniform(-0.25, 0.25, 3)
            p1 = hp(*(dr * (1.25 + ln * 0.55) + bend * 0.4))
            p2 = hp(*(dr * (1.25 + ln) + bend))
            sc.chain([p0, p1, p2], [0.5, 0.3, 0.05], HAIR, k=0.15, sharp=0.97)
        for x, z0 in ((-0.85, 1.25), (-0.3, 1.45), (0.3, 1.45), (0.85, 1.25)):  # jagged fringe over the brow
            sc.chain([hp(x, -0.85, z0), hp(x * 1.15, -1.6, z0 - 0.45), hp(x * 1.35 + 0.15, -1.95, z0 - 1.15)],
                     [0.36, 0.2, 0.05], HAIR, k=0.12, sharp=0.97)
        for s_ in (-1, 1):  # long spiky side locks framing the face
            sc.chain([hp(s_ * 1.3, -0.5, 0.6), hp(s_ * 1.55, -0.8, -0.6), hp(s_ * 1.5, -0.7, -2.0)], [0.4, 0.28, 0.05],
                     HAIR, k=0.15, sharp=0.97)
    return f


def ninja(sc):
    """Mid-lunge: the throwing star just leaving the fingertips, nunchaku whirling round behind."""
    CLOTH, CLOTH2, WRAP, METAL = "#1c1e26", "#2a2e3a", "#4a4e5c", "#9aa2ae"
    std_material(sc); sc.material("matte", CLOTH, CLOTH2); sc.material("metal", METAL)
    base(sc, ground="#4e4a44", rock="#66605a", rocks=[(7, 4.5, 1.6, 1.2, 0.7), (-6.5, 5, 1.0, 0.8, 0.4)])
    f = Figure(sc, "#d9b090", build="slim", lean=0.18, drop=1.2, head_turn=0.25, head_tilt=0.05)
    legs(f, (((-2.4, -3.2, 9.0), (-2.7, -3.8, 4.1), (-0.3, -1, 0)), ((2.3, 1.8, 9.2), (2.7, 4.4, 4.2), (0.5, -1, 0))))
    f.trousers(CLOTH, thick=0.28)
    for sd in (R, L):
        an, kn = f.J["ankle" + sd], f.J["knee" + sd]
        for t in np.linspace(0.1, 0.55, 4):
            sc.torus(an + (kn - an) * t, unit(kn - an), 0.72, 0.12, colour=WRAP, k=0.05)
        f.foot(sd, CLOTH2, 1.05)
    f.torso(colour=CLOTH)
    f.shirt(CLOTH2, thick=0.22)
    sc.torus(f.t(0, 0.1, 17.4), (0, 0, 1), 2.1, 0.32, Rv=1.6, colour=WRAP, k=0.15)
    fw = unit((-0.05, -1, 0.08))
    place_hand(f, L, f.J["shoulderL"] + (-0.6, -6.4, 0.6), fw, (0, 0, -1), "open", pole=(1, 0.2, -0.5))
    star = f.J["wristL"] + fw * 2.3 + np.array([0, 0, 0.05])
    shuriken(sc, star, (0.1, 0.15, 1), 0.95, METAL)
    hold_shaft(f, R, f.J["shoulderR"] + (-1.8, 1.0, 3.4), unit((-0.2, -0.1, 1)), (1, 0, 0), pole=(-1, 0.2, -0.6))
    for sd in (R, L):
        f.sleeve(sd, CLOTH2, thick=0.2, to=0.65)
        f.wraps(sd, WRAP, 0.55)
    g, s_ = f.J["gripR"], unit(f.J["gripaxisR"])
    a, b = g - s_ * 0.6, g + s_ * 2.3
    sc.capsule(a, b, 0.24, None, WOOD_DK, k=0.04)
    c2 = b + np.array([1.2, 1.8, 0.4])
    sc.chain([b, b + np.array([0.5, 0.8, 0.6]), c2], [0.12] * 3, METAL, k=0.04)
    for p in (b + np.array([0.25, 0.4, 0.3]), b + np.array([0.85, 1.3, 0.55])):
        sc.sphere(p, 0.2, METAL, k=0.04)
    sc.capsule(c2, c2 + unit((0.7, 0.6, -0.4)) * 2.8, 0.24, None, WOOD_DK, k=0.04)  # second stick swinging out
    sc.capsule(f.t(1.9, 2.1, 26.0), f.t(-2.1, 2.1, 15.5), 0.34, None, "#14141a", k=0.08)  # sword across the back
    sc.capsule(f.t(1.9, 2.1, 26.0), f.t(2.5, 2.1, 27.8), 0.22, None, WRAP, k=0.05)
    sc.cylinder(f.t(1.95, 2.1, 26.1), unit((-0.37, 0, -0.93)), 0.42, 0.06, 0.03, GOLD, k=0.03)
    f.head()
    f.brows("#1a1210", 0.9)
    hood_up(sc, f, CLOTH)
    with sc.dense(1.4):  # mask sized from the head: it wraps nose, jaw and chin and runs back under the hood
        top_n = unit(f.hp(0, -0.25, 1) - f.J["head"])
        sc.ellipsoid(f.hp(0, -0.2, -0.85), (1.62, 1.98, 1.5), CLOTH, k=0.2, sharp=0.95,
                     clip=(top_n, f.hp(0, -1.5, -0.22)), clipk=0.1)
        sc.capsule(f.J["neck"] + (0, -0.1, 0.2), f.hp(0, 0.1, -1.6), 1.05, 1.15, CLOTH, k=0.3)  # wrapped neck
    sc.chain([f.hp(0, 1.9, 0.6), f.hp(0.5, 3.6, 0.4), f.hp(1.1, 5.2, 0.9)], [0.22, 0.18, 0.12], WRAP, k=0.1)
    return f


def shrine_maiden(sc):
    """A shrine maiden in undyed hemp and a deep indigo hakama, a fan of paper seals between her fingers and one
    more raised in her other hand; seals pasted all over her, on her robe, sleeves, back and hair."""
    SKIN, HAIR, TOP, HAKAMA, PAPER, INK, SASH = ("#f0d2bc", "#14101a", "#dde2e2", "#2e3756", "#f3ecd6", "#5a2430",
                                                 "#5e6a4a")
    COLLAR_IN = "#4a5268"  # dark inner collar band
    std_material(sc); sc.material("satin", TOP, HAKAMA, SASH); sc.material("matte", PAPER, INK)
    base(sc, ground="#7a7064", rock="#8e8476", rocks=[(7, 5, 1.2, 1.0, 0.5)])

    def seal(c, axis_long, axis_w):
        axis_long, axis_w = unit(axis_long), unit(axis_w)
        sc.box(c, (0.36, 1.0, 0.09), 0.03, PAPER, axes=(axis_w, axis_long), k=0.03, sharp=0.97)
        n = np.cross(axis_w, axis_long)
        with sc.detail(0.08):
            for t in (-0.5, -0.15, 0.2, 0.55):
                for sn in (-1, 1):
                    sc.point(c + axis_long * t + n * 0.1 * sn, INK)

    def paste(p, d, roll=0.0):  # a seal stuck flat onto whatever the ray from p along d hits first
        d = unit(d)
        q = sc.surface(np.asarray(p, float), d)
        if q is None:
            return
        n = -d
        up = unit(np.array([0, 0, 1.0]) - n * n[2])
        w = unit(np.cross(n, up))
        up, w = up * np.cos(roll) + w * np.sin(roll), w * np.cos(roll) - up * np.sin(roll)
        seal(q + n * 0.1, up, w)
    f = Figure(sc, SKIN, build="slim", female=True, head_tilt=0.05, head_turn=0.15, eye="#3a2418", nose=0.85)
    legs(f, IDLE)
    for sd in (R, L):
        f.foot(sd, PAPER, 1.0)
    belted_skirt(sc, f, HAKAMA, 18.0, 3.3, 4.2, ry=1.6, expo=0.9, folds=10, famp=0.45)  # hakama, tied high
    f.torso(colour=TOP)
    f.shirt(TOP, thick=0.22)
    f.belt(18.0, SASH, None, thick=0.36, ry=1.6)
    sc.ellipsoid(f.t(0, 2.45, 18.0), (1.1, 0.45, 0.55), HAKAMA, k=0.2)  # hakama ties knotted at the back
    for s_ in (-1, 1):
        sc.ellipsoid(f.t(s_ * 0.95, 2.5, 18.0), (0.85, 0.3, 0.5), HAKAMA, axes=((1, 0, -0.3 * s_), (0, 1, 0)), k=0.15)
    # crossed V collar, left over right: the wearer's right panel goes under (its edge runs from the right of the
    # neck down toward her left), then the left panel on top; each edge has a dark inner band along the V
    for s_ in (-1, 1):  # under panel stops where the edges meet; the top panel runs on down under the sash
        end = [(0.0, 21.3)] if s_ < 0 else [(-0.35, 20.6), (-0.7, 18.6)]
        ribbon(sc, f, [(s_ * 1.05, 24.5), (s_ * 0.5, 22.8)] + end, 0.6, TOP, thick=0.2, k=0.05, sharp=0.97)
    with sc.detail(0.08):
        for s_ in (-1, 1):  # inner collar peeking out along the inside of the V
            ribbon(sc, f, [(s_ * 0.55, 24.55), (s_ * 0.12, 22.9), (0.0, 21.9)], 0.24, COLLAR_IN, thick=0.12,
                   k=0.03, sharp=1.0)
    c = f.t(0, 0.08, 18.0) + np.array([0.9, -1.75, 0])  # sash knot at the front, off to her left, ends hanging
    sc.ellipsoid(c, (0.5, 0.35, 0.42), SASH, k=0.1, sharp=0.97)
    for sx, ln in ((-0.25, 2.4), (0.35, 1.9)):
        sc.chain([c + (sx * 0.6, -0.1, -0.2), c + (sx * 1.2, -0.25, -ln * 0.5), c + (sx * 1.5, -0.3, -ln)],
                 [0.24, 0.22, 0.2], SASH, k=0.08, sharp=0.97)
    place_hand(f, R, f.J["shoulderR"] + (1.4, -3.8, -1.6), (0.1, -0.2, 1), (0, -1, 0), "relaxed", pole=(-1, 0.3, -0.7))
    place_hand(f, L, f.J["shoulderL"] + (0.9, -4.6, 1.2), (0, -0.1, 1), (0, -1, 0), "open", pole=(1, 0.2, -0.8))
    sleeves = []
    for sd in (R, L):
        f.sleeve(sd, TOP, thick=0.26, flare=0.7, to=0.75)
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        ax = unit(wr - el)
        c = el + (wr - el) * 0.45 + np.array([0, 0.3, -1.3])
        side = unit(np.cross(ax, (0, 0, 1)))
        sc.ellipsoid(c, (0.32, 1.1, 1.05), TOP, axes=(side, ax), k=0.35, sharp=0.85)  # hanging sleeve
        dn = unit(np.cross(side, ax))
        if dn[2] > 0:
            dn = -dn
        for t in (-0.7, -0.2, 0.3, 0.75):  # fold creases running down the hanging cloth
            for sg in (-1, 1):
                a0 = c + ax * t * 0.9 + side * sg * 0.27 + dn * -0.5
                sc.capsule(a0, a0 + dn * 1.25 + ax * 0.12, 0.08, 0.05, TOP, k=0.06)
        sleeves.append((c, side))
    g = f.J["gripR"]
    for a in np.linspace(-0.6, 0.6, 5):  # fan of seals between the fingers
        dr = unit(np.array([np.sin(a) * 0.7, -0.15, 1]))
        seal(g + dr * 1.25, dr, unit(np.cross(dr, (0, 1, 0))))
    gl = f.J["gripL"]
    seal(gl + np.array([0, -0.05, 0.75]), (0, -0.1, 1), (1, 0, 0))  # one seal held up between two fingers
    # seals pasted on her: chest, hakama front and sides, back, sleeves
    for p, d, r in ((f.t(1.0, -6, 21.0), (0, 1, 0), 0.15), (f.t(-1.3, -6, 19.6), (0, 1, 0), -0.2),
                    ((-1.4, -7, 11.5), (0, 1, 0), 0.1), ((1.6, -7, 7.6), (0, 1, 0), -0.15),
                    ((0.2, -7, 14.6), (0, 1, 0), 0.05), ((7, 0.3, 10.2), (-1, 0, 0), 0.2),
                    ((-7, 0.6, 12.8), (1, 0, 0), -0.1), ((-7, -0.2, 6.4), (1, 0, 0), 0.15),
                    (f.t(0.2, 6, 21.4), (0, -1, 0), 0.1), (f.t(-1.4, 6, 19.8), (0, -1, 0), -0.25),
                    ((0.9, 7, 10.0), (0, -1, 0), -0.1), ((-1.2, 7, 6.2), (0, -1, 0), 0.2)):
        paste(p, d, r)
    for c, side in sleeves:
        paste(c + side * 4, -side, 0.1)
        paste(c - side * 4, side, -0.1)
    f.head()
    f.brows(HAIR, 0.6)
    f.hair("long", HAIR, length=1.3)
    sc.ellipsoid(f.hp(0, 1.95, -2.6), (0.7, 0.35, 0.45), PAPER, k=0.15)  # paper ribbon tying the hair low
    for s_ in (-1, 1):
        sc.ellipsoid(f.hp(s_ * 0.6, 2.05, -2.7), (0.6, 0.25, 0.35), PAPER, axes=((1, 0, -0.4 * s_), (0, 1, 0)), k=0.1)
        sc.capsule(f.hp(s_ * 1.55, -0.6, 0.2), f.hp(s_ * 1.6, -0.6, -2.2), 0.3, 0.25, HAIR, k=0.2)  # side locks
    seal(f.hp(1.3, 0.6, 1.4), unit(f.hp(0.6, 0.2, 1) - f.J["head"]), unit(f.hp(0, 1, 0) - f.J["head"]))  # in her hair
    return f


def fae_knight(sc):
    """A fairy knight in leaf armour diving to strike, a sword of light in her fist; on a clear flight stand."""
    SKIN, HAIR, ARM, WING, ROD, BLADE, AURA = ("#f2d6c4", "#e86f8a", "#8fc0a0", "#dff4ff", "#d6ecf5", "#eaffff",
                                               "#7af0ff")
    std_material(sc); sc.material("clear", WING, ROD); sc.material("glow", BLADE, AURA); sc.material("metal", ARM)
    base(sc, ground="#55603e", grass="#5a7a33", tufts=[(-6, 4, 6, 1.3), (6.5, -3, 5, 1.1)], rocks=[(7, 5, 1.3, 1.0, 0.5)])
    pivot = (0.0, 0.0, 21.2)
    sc.capsule((0, 1.0, 2.9), (0, 1.0, 19.4), 0.42, 0.42, ROD, k=0.05, sharp=1.0)
    sc.sphere((0, 1.0, 19.5), 0.6, ROD, k=0.2, sharp=1.0)
    with sc.scaled(0.45, pivot=pivot):
        f = Figure(sc, SKIN, build="slim", female=True, elf=True, lean=0.32, head_tilt=-0.25, head_turn=-0.15,
                   nose=0.85, eye="#3d7a5a")
        f.leg(R, (-1.2, 1.9, 10.7), (-1.3, 4.6, 6.4), foot=(0, 0.5, -1), grounded=False)
        f.leg(L, (1.3, 0.4, 10.3), (1.2, 2.8, 5.0), foot=(0, 0.4, -1), grounded=False)
        for s_, ft in ((R, (0, 0.5, -1)), (L, (0, 0.4, -1))):
            an = f.J["ankle" + s_]
            sc.capsule(an - unit(ft) * 0.3, an + unit(ft) * 1.6, 0.62, 0.38, ARM, k=0.2)  # greaves to the toe
            sc.capsule(an, f.J["knee" + s_], 0.7, 0.85, ARM, k=0.2)
        f.trousers("#3e6a3a", thick=0.16)
        f.torso(colour="#3e6a3a")
        f.shirt("#3e6a3a", thick=0.14)
        sc.ellipsoid(f.J["chest"] + (0, -0.1, -0.1), (2.6, 1.9, 2.3), ARM, shell=0.3, k=0.1, sharp=0.95,
                     clip=((0, 1, 0), f.J["chest"] + (0, -0.3, 0)), clipk=0.05)
        hold_shaft(f, R, f.J["shoulderR"] + (-1.0, -3.4, 2.4), unit((0.25, -0.6, 0.75)), (1, 0, 0),
                   pole=(-1, 0.3, -0.6))
        f.arm(L, (4.3, 0.8, 20.8), (5.8, 3.2, 20.2), "open", palm=(0, 0, -1), fwd=(0.4, 0.8, -0.2))
        for s_ in (R, L):
            f.sleeve(s_, "#3e6a3a", thick=0.14, to=0.6)
        g, d = f.J["gripR"], unit(f.J["gripaxisR"])
        sword(sc, g, d, length=8.0, width=0.75, blade=BLADE, hilt=ARM, grip="#3e6a3a", guard=1.1, face=(1, 0, 0),
              thick=0.3)
        sc.capsule(g + d * 1.3, g + d * 8.4, 0.6, 0.25, AURA, k=0.3, sharp=0.5, mat="glow")
        for s in (-1, 1):  # two pairs of dragonfly wings
            root = f.t(s * 0.45, 1.5, 22.4)
            for dirn, ln, wd in (((s, 0.55, 0.75), 9.0, 1.8), ((s, 0.6, -0.35), 7.0, 1.35)):
                dd = unit(dirn)
                n = unit(np.array([0, 1.0, -0.15]) - dd * dd[1])
                wv = np.cross(n, dd)
                sc.ellipsoid(root + dd * ln * 0.52, (ln * 0.52, wd, 0.32), WING, axes=(dd, wv), k=0.15, sharp=1.0)
                sc.capsule(root, root + dd * ln * 0.95, 0.2, 0.06, shade(WING, 0.8), k=0.1, mat="clear")
        f.head()
        f.brows(HAIR, 0.6)
        f.hair("ponytail", HAIR, length=1.2)
        sc.torus(f.hp(0, 0.1, 0.8), unit(f.hp(0, 0.05, 1) - f.J["head"]), 1.62, 0.16, Rv=1.82, colour=ARM, k=0.05)
    scale_joints(f, 0.45, pivot=pivot)
    return f


def changeling(sc):
    """Changeling, an elf gone back to the wild: crouched, leaf-clad, moss in the hair, a huge knife in each hand."""
    SKIN, HAIR, LEAF, LEAF2, LEAF3, BARK, BLADE = ("#c9b49a", "#5a6a2a", "#4e7a2e", "#8a9a2a", "#a8601e",
                                                   "#4a3a2a", "#b8bcbc")
    std_material(sc); sc.material("satin", LEAF, LEAF2, LEAF3, HAIR); sc.material("metal", BLADE)
    base(sc, ground="#4f5a3a", grass="#5a7a33", tufts=[(-6, 4, 6, 1.3), (6, -5, 5, 1.2)], rocks=[(6.5, 4.5, 1.2, 1.0, 0.5)])
    with sc.part("base"):
        rng0 = np.random.default_rng(5)
        for _ in range(9):  # fallen leaves
            x, y = rng0.uniform(-8, 8, 2)
            if np.hypot(x, y) < 8.5:
                a = rng0.uniform(0, np.pi)
                sc.ellipsoid((x, y, 3.05), (0.6, 0.3, 0.1), [LEAF2, LEAF3][int(x > 0)],
                             axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)), k=0.05)
    f = Figure(sc, SKIN, build="slim", elf=True, lean=0.4, drop=3.6, head_tilt=-0.35, head_turn=0.2, eye="#c8e040",
               nose=0.85)
    legs(f, (((-2.6, -3.4, 8.6), (-2.8, -2.2, 4.1), (-0.5, -1, 0)), ((2.6, -1.0, 8.0), (3.0, 1.4, 4.1), (0.5, -1, 0))))
    f.torso()
    hold_shaft(f, R, f.J["shoulderR"] + (-2.4, -3.4, -3.0), unit((-0.75, -0.6, 0.25)), (0, 0, 1), pole=(-1, 0.3, -0.5))
    hold_shaft(f, L, f.J["shoulderL"] + (1.8, -2.8, 1.0), unit((0.35, 0.25, -1)), (-1, 0, 0), pole=(1, 0.3, -0.5))
    for sd in (R, L):
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        sc.capsule(el + (wr - el) * 0.3, wr, 0.62, 0.55, BARK, k=0.1, noise=(0.05, 6, 1))  # bark bracers
    for sd, d in ((R, f.J["gripaxisR"]), (L, f.J["gripaxisL"])):
        sword(sc, f.J["grip" + sd], unit(d), length=6.2, width=0.7, blade=BLADE, hilt=BARK, grip=BARK, guard=0.3,
              curved=0.14, face=(0, 0, 1), thick=0.1)
    # big leaves hung in overlapping rows: a leaf kilt over the hips, leaf leggings down each thigh to the knee,
    # leaves on the shoulders and a few across the chest. Built top row last so each row overlaps the one below.
    rows = []
    for sd in (R, L):  # thighs: rings of leaves from the hip down to the knee
        hip, kn = f.J["hip" + sd], f.J["knee" + sd]
        ax = unit(kn - hip)
        u_, v_ = perp_frame(ax)
        for j, t in enumerate((0.9, 0.68, 0.46, 0.24)):
            c = hip + (kn - hip) * t
            for a in np.linspace(0, 2 * np.pi, 9, endpoint=False) + 0.35 * j:
                o = u_ * np.cos(a) + v_ * np.sin(a)
                rows.append((c + o * 1.05, -o))
    hanging_leaves(sc, rows, (LEAF, LEAF2, LEAF3, LEAF), seed=7, length=2.3, width=1.15)
    rows = []
    for j, z in enumerate((13.6, 14.9, 16.2, 17.5)):  # leaf kilt round the hips
        for a in np.linspace(0, 2 * np.pi, 13, endpoint=False) + 0.3 * j:
            rows.append((f.t(np.cos(a) * 2.0, 0.1 + np.sin(a) * 1.5, z), (-np.cos(a), -np.sin(a), 0)))
    hanging_leaves(sc, rows, (LEAF, LEAF2, LEAF3, LEAF), seed=8, length=2.7, width=1.3)
    rows = []
    for sd in (R, L):  # shoulders and upper arms
        sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
        x = sgn(sd)
        for o in ((x * 0.3, -0.5, 1.0), (x * 1.0, 0.0, 0.7), (x * 0.5, 0.7, 0.9), (x * 0.8, -0.6, 0.4)):
            rows.append((sh + np.array(o) * 0.6, -unit(np.array(o))))
    for x, z in ((-1.2, 21.6), (1.0, 22.6), (0.2, 20.2), (-0.6, 23.3)):  # a few on the chest
        rows.append((f.t(x, -1.0, z), (0, 1, 0)))
    hanging_leaves(sc, rows, (LEAF2, LEAF, LEAF3), seed=9, length=2.1, width=1.05)
    f.head()
    f.brows(HAIR, 1.3)
    grin(sc, f, width=0.55, lift=0.05)
    rng = np.random.default_rng(8)
    with sc.detail(0.15):  # wild mossy hair, twigs and leaves caught in it
        sc.ellipsoid(f.hp(0, 0.35, 0.4), (1.7, 1.95, 1.9), HAIR, k=0.2, noise=(0.08, 6, 1),
                     clip=(unit(f.hp(0, -1, -0.6) - f.J["head"]), f.hp(0, -0.7, 0.6)), clipk=0.15)
        for i in range(10):
            a = rng.uniform(-1.6, 1.6)
            dr = unit(np.array([np.sin(a), 0.7 + 0.5 * np.cos(a), rng.uniform(-0.6, 0.6)]))
            p0 = f.hp(*(dr * 1.4))
            p1 = f.hp(*(dr * (1.4 + rng.uniform(1.5, 3.2)) + np.array([0, 0.5, -0.8])))
            sc.capsule(p0, p1, 0.45, 0.12, HAIR, k=0.2, noise=(0.05, 8, 1))
            if i % 3 == 0:
                sc.capsule(p1, p1 + unit(p1 - p0) * 1.0 + np.array([0, 0, 0.5]), 0.1, None, BARK, k=0.03)
    hair_spots = [(f.hp(x, 0.5, 1.6), unit(f.J["head"] - f.hp(x, 0.5, 2.6))) for x in (-0.9, 0.0, 0.8)]
    leaves(sc, f, hair_spots, (LEAF3, LEAF2, LEAF), seed=9, size=0.5)
    with sc.detail(0.08):  # green war-stripes
        for s_ in (-1, 1):
            for dz in (0.0, -0.3):
                for x in np.linspace(0.6, 1.2, 4):
                    q = sc.surface(f.hp(s_ * x, -3.5, -0.45 + dz), unit(f.J["head"] - f.hp(0, -1, 0)))
                    if q is not None:
                        sc.point(q, "#2e4a1e")
    return f


def cyclops(sc):
    """A hulking one-eyed giant, slate-blue hide against his brown furs, a knotted club resting on his shoulder."""
    SKIN, HAIR, HIDE, IRIS, CLUB = "#6f86a4", "#2e2622", "#7a5a36", "#c89a2a", "#5a4028"
    std_material(sc); sc.material("satin", HIDE)
    base(sc, ground="#6a604e", rock="#7e7464", rocks=[(-7.5, 5, 1.8, 1.4, 0.7), (7, -5, 1.2, 1.0, 0.5)])
    S = 1.3
    rng = np.random.default_rng(41)
    with sc.scaled(S, pivot=(0, 0, 3)):
        f = Figure(sc, SKIN, build="heavy", lean=0.12, head_tilt=0.08, head_turn=0.15, nose=1.35)
        legs(f, WIDE)
        f.torso()
        sc.ellipsoid(f.t(0, -0.95, 18.7), (3.15, 2.75, 2.95), SKIN, k=1.0, sharp=0.8)  # big round gut
        sc.ellipsoid(f.t(0, -0.3, 17.0), (2.6, 2.0, 1.6), SKIN, k=0.8, sharp=0.8)  # its underside rolling over the belt
        # hide kilt: its top rim runs round under the belly and close over the seat behind, so the back fits
        belted_skirt(sc, f, HIDE, 16.4, 11.6, 3.15, belt="#3a2a1a", ry=1.75, expo=0.85, folds=7, famp=0.45,
                     noise=(0.05, 5, 0), belt_thick=0.36)
        # club resting ON the shoulder: its line passes just over the deltoid instead of through it
        d = unit((0.1, 1.0, 0.62))
        rest = f.J["shoulderR"] + np.array([0.05, 0.3, 1.95])
        G = rest - d * 3.3
        hold_shaft(f, R, G, d, (1, 0, 0), pole=(-1, -0.2, -1))
        arm_down(f, L, "fist", out=0.6)
        g = f.J["gripR"]
        sc.capsule(g - d * 1.0, g + d * 8.0, 0.4, 1.15, CLUB, k=0.1, noise=(0.06, 5, 1))
        for t in (4.6, 5.8, 7.0):
            sc.sphere(g + d * t + perp_frame(d)[0] * (0.55 + 0.1 * t), 0.45, CLUB, k=0.2)
        sc.ellipsoid(f.J["shoulderL"] + (-0.6, 0.2, 0.2), (2.0, 1.9, 1.0), HIDE, k=0.4, noise=(0.05, 5, 0))
        f.head()
        hp = f.hp
        for s_ in (-1, 1):  # no eyes where eyes should be
            sc.sphere(hp(s_ * 0.52, -1.5, 0.0), 0.36, SKIN, k=0.2)
        sc.capsule(hp(-1.0, -1.45, 1.05), hp(1.0, -1.45, 1.05), 0.36, None, SKIN, k=0.35)  # heavy brow
        fwd = unit(hp(0, -1, 0) - f.J["head"])
        sc.sphere(hp(0, -1.6, 0.42), 0.7, None, op="s", k=0.1)
        eyeball(sc, hp(0, -1.2, 0.42), 0.62, fwd, IRIS)
        f.brows(HAIR, 1.7)
        f.beard("full", HAIR, length=1.1)
        with sc.dense(1.3), sc.detail(0.15):  # a wild, matted beard: clumps sticking out every which way
            for i in range(14):
                x = rng.uniform(-1.25, 1.25)
                z = rng.uniform(-2.6, -1.0)
                p0 = hp(x * 0.8, -1.0 - 0.25 * (1 - abs(x)), z)
                out = unit(np.array([x * 0.9, -0.7, -0.6 + rng.uniform(-0.3, 0.3)]))
                p1 = hp(*(np.array([x * 0.8, -1.0, z]) + out * rng.uniform(0.7, 1.4)))
                sc.capsule(p0, p1, 0.32, 0.07, HAIR, k=0.15, noise=(0.05, 9, 1), sharp=0.97)
            for x in (-0.5, 0.15, 0.6):  # a few long straggling hanks
                sc.chain([hp(x, -1.3, -1.9), hp(x * 1.2, -1.75, -3.0), hp(x * 1.5 + 0.2, -1.7, -3.9)], [0.35, 0.22, 0.06],
                         HAIR, k=0.2, noise=(0.05, 9, 1), sharp=0.97)
        sc.ellipsoid(hp(0, 0.8, 1.35), (0.95, 0.85, 0.5), HAIR, k=0.3, noise=(0.06, 9, 1))  # a matted tuft at the crown
    scale_joints(f, S)
    return f


SAINTS = {"nun_cleric": nun_cleric, "friar": friar, "chainsaw_nun": chainsaw_nun, "war_angel": war_angel,
          "human_demon": human_demon, "blade_rush": blade_rush, "ninja": ninja, "shrine_maiden": shrine_maiden,
          "fae_knight": fae_knight, "changeling": changeling, "cyclops": cyclops}
