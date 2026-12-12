"""Creatures: horse (and the shared horse_body rig used by the unicorn, the centaur and the mounted soldiers), the
hydra, a shark breaching the sea, an ethereal coiled koi, the cù-sìth, a giant mosquito, a giant beetle, a fleshy
apocalyptic hound and an innocent, mischievous cat. Original designs.
"""
import numpy as np

from body import Figure, base, flight_stand, sgn, R, L
from monsters import Frame, quadruped, tail, beast_head
from scene import unit, shade, perp_frame
from characters2 import std_material, _beast_fig, legs, GOLD
from beasts import hit, bez, limb, claw, jaws_head, spines, TEETH, MOUTH
from oddities import catmull, eyeball, tooth, splat


# ---------------------------------------------------------------- horse rig
class HorseXf:
    """Maps horse-design coordinates (horse ~20 units at the withers, nose toward -Y) into the scene: scale s about
    the ground, shifted oy along Y."""
    def __init__(self, s=1.0, oy=0.0):
        self.s, self.oy = s, oy

    def __call__(self, x, y, z):
        return np.array([x * self.s, y * self.s + self.oy, 3.0 + (z - 3.0) * self.s])


def horse_body(sc, coat, mane, hoof="#2a2420", s=1.0, oy=0.0, head=True, pose="stand", tail_col=None,
               sock=None, blaze=None):
    """A horse. pose: 'stand' (square), 'walk' (front right raised), 'rear' is not supported.
    Returns joints: saddle (top of the back), withers, chest, head, poll, muzzle, rump."""
    P = HorseXf(s, oy)
    J = {}
    sc.ellipsoid(P(0, 0, 15.8), (3.4 * s, 9.2 * s, 3.8 * s), coat, k=0.8 * s)                  # barrel
    sc.ellipsoid(P(0, -7.0, 16.6), (3.1 * s, 3.4 * s, 3.9 * s), coat, k=0.8 * s)               # chest
    sc.ellipsoid(P(0, 7.4, 17.0), (3.5 * s, 3.9 * s, 3.8 * s), coat, k=0.8 * s)                # rump
    sc.ellipsoid(P(0, -5.2, 19.4), (1.6 * s, 2.6 * s, 1.4 * s), coat, k=0.8 * s)               # withers
    for x in (-1, 1):
        sc.ellipsoid(P(x * 2.2, 7.6, 15.6), (1.6 * s, 3.4 * s, 3.4 * s), coat, k=0.7 * s)      # haunches
        sc.ellipsoid(P(x * 2.0, -6.6, 15.2), (1.4 * s, 2.4 * s, 3.0 * s), coat, k=0.7 * s)     # shoulders
    J["saddle"], J["withers"], J["chest"], J["rump"] = P(0, -1.5, 19.9), P(0, -5.2, 20.6), P(0, -8.8, 17.0), P(0, 7.4, 20.6)
    if head:
        neck = [P(0, -7.6, 18.0), P(0, -10.2, 21.8), P(0, -12.2, 25.0)]
        sc.chain(neck, [2.7 * s, 2.1 * s, 1.55 * s], coat, k=0.6 * s)
        J["neck"] = neck
        poll, muzzle = P(0, -13.0, 26.0), P(0, -16.6, 21.9)
        sc.capsule(poll, muzzle, 1.35 * s, 0.95 * s, coat, k=0.4 * s)
        sc.ellipsoid(P(0, -13.4, 24.3), (1.3 * s, 1.7 * s, 1.5 * s), coat, k=0.4 * s)          # cheeks
        sc.ellipsoid(muzzle + P(0, -0.2, 3.0) - P(0, 0, 3.0), (1.05 * s, 1.0 * s, 0.9 * s), coat, k=0.3 * s)
        hf = unit(muzzle - poll)
        hu = unit(np.cross(np.cross(hf, (0, 0, 1)), hf) * -1)
        F = Frame(poll, hf, hu, s)
        for x in (-1, 1):
            sc.capsule(F(x * 0.55, 0.3, 1.0), F(x * 0.7, -0.4, 2.6), 0.42 * s, 0.08 * s, coat, k=0.15 * s)  # ears
            sc.ellipsoid(F(x * 1.12, 1.5, 0.7), (0.45 * s, 0.75 * s, 0.32 * s), coat, axes=(F.d(1, 0, 0), F.f),
                         k=0.2 * s)                                                                      # brow ridge
            sc.sphere(F(x * 1.3, 1.65, 0.3), 0.44 * s, "#141010", k=0.05 * s, sharp=1.0, mat="gloss")    # eyes
            with sc.detail(0.05):
                sc.point(F(x * 1.68, 1.85, 0.45), "#f0f0f0", mat="gloss")                               # catchlight
            sc.sphere(muzzle + F.d(x * 0.45, 0.7, -0.2) * 0.85 * s, 0.24 * s, None, op="s", k=0.05)      # nostrils
        sc.capsule(muzzle + F.d(0, 0.3, -1) * 0.7 * s - F.u * 0.0, muzzle + F.d(0, -1, -0.9) * 1.2 * s, 0.08 * s, None,
                   None, op="s", k=0.03)  # mouth line
        if blaze:
            q = hit(sc, F(0, 2.0, 3.0), -F.u)
            for t in np.linspace(0, 1, 7):
                q2 = hit(sc, F(0, 1.0 + 3.0 * t, 3.0), -F.u)
                if q2 is not None:
                    sc.sphere(q2, 0.38 * s, blaze, k=0.1 * s)
        with sc.detail(0.15 * s):  # mane down the crest, forelock
            for t in np.linspace(0, 1, 9):
                p = bez([P(0, -12.4, 26.4), P(0, -10.6, 24.6), P(0, -7.4, 21.0), P(0, -5.0, 20.4)], 9)[int(t * 8)]
                sc.ellipsoid(p + np.array([0.5 * s, 0.4 * s, 0.2 * s]), (0.55 * s, 0.9 * s, 1.5 * s), mane,
                             axes=((1, 0, -0.5), (0, 1, 0)), k=0.3 * s, noise=(0.05, 8, 1))
            sc.capsule(F(0, 0.6, 1.0), F(0, 1.6, 0.6), 0.45 * s, 0.2 * s, mane, k=0.2 * s, noise=(0.05, 8, 1))
        J["head"], J["poll"], J["muzzle"], J["hf"], J["hu"] = F(0, 1.8, 0), poll, muzzle, hf, hu
    tc = tail_col or mane
    with sc.detail(0.15 * s):
        sc.chain([P(0, 11.2, 18.4), P(0, 12.6, 16.0), P(0.3, 13.2, 12.0), P(0.6, 12.8, 8.2)],
                 [0.8 * s, 1.0 * s, 0.9 * s, 0.45 * s], tc, k=0.4 * s, noise=(0.07, 7, 1))
    stand = {
        "fR": [(-1.9, -7.4, 14.2), (-1.9, -7.2, 11.4), (-1.8, -7.6, 7.6), (-1.8, -7.8, 4.4), (-1.8, -8.2, 3.5)],
        "fL": [(1.9, -7.4, 14.2), (1.9, -7.2, 11.4), (1.8, -7.6, 7.6), (1.8, -7.8, 4.4), (1.8, -8.2, 3.5)],
        "rR": [(-2.3, 7.4, 15.0), (-2.4, 5.6, 11.4), (-2.1, 9.0, 8.0), (-1.9, 8.4, 4.4), (-1.9, 8.0, 3.5)],
        "rL": [(2.3, 7.4, 15.0), (2.4, 5.6, 11.4), (2.1, 9.0, 8.0), (1.9, 8.4, 4.4), (1.9, 8.0, 3.5)],
    }
    if pose == "walk":
        stand["fR"] = [(-1.9, -7.4, 14.2), (-1.9, -8.4, 11.2), (-1.9, -11.0, 9.0), (-1.9, -9.6, 6.6), (-1.9, -9.6, 5.6)]
        stand["rL"] = [(2.3, 7.4, 15.0), (2.4, 4.8, 11.6), (2.1, 8.0, 8.4), (1.9, 6.6, 4.4), (1.9, 6.2, 3.5)]
    for key, pts in stand.items():
        front = key[0] == "f"
        Q = [P(*p) for p in pts]
        radii = ([1.5, 1.0, 0.72, 0.6, 0.62] if front else [1.8, 1.2, 0.72, 0.6, 0.62])
        sc.chain(Q[:4], [r * s for r in radii[:4]], coat, k=0.3 * s)
        sc.sphere(Q[2], 0.78 * s, coat, k=0.2 * s)  # knee / hock
        sc.sphere(Q[3], 0.68 * s, sock or coat, k=0.15 * s)  # fetlock
        sc.capsule(Q[3], Q[4], 0.6 * s, 0.7 * s, sock or coat, k=0.15 * s)
        up = unit(Q[3] - Q[4])
        sc.cylinder(Q[4] - up * 0.05 * s, up, 0.82 * s, 0.45 * s, 0.12 * s, hoof, k=0.1 * s)
        J[key] = Q[4]
    return J


def horse(sc):
    """A bay horse walking on, near forefoot lifted, loose with no halter or rope.
    Sculpted over the shared rig: pectorals, forearm and gaskin muscle, the point of the hock, chestnuts, coronet
    bands and fetlock tufts, a windpipe and jowls, hollowed ears, flared nostrils, a long mane falling in locks to
    the off side and a stranded tail."""
    COAT, MANE, HOOF_ = "#7a4a2a", "#1e1612", "#2a2420"
    ROPE, BRASS, HORN_ = "#7a6a4c", "#a8843a", "#3a2c22"
    std_material(sc); sc.material("matte", COAT, MANE)  # a dry, dusty coat, not a polished one
    sc.material("satin", ROPE, HORN_); sc.material("metal", BRASS)
    base(sc, ground="#5f6a45", grass="#5a7a33", radius=15, tufts=[(-10, 6, 6, 1.4), (10, -6, 5, 1.2)],
         rocks=[(10, 8, 1.5, 1.2, 0.6)])
    J = horse_body(sc, COAT, MANE, pose="walk", sock="#e8e0d0", blaze="#efe8dc")
    legs_ = {"fR": [(-1.9, -7.4, 14.2), (-1.9, -8.4, 11.2), (-1.9, -11.0, 9.0), (-1.9, -9.6, 6.6), (-1.9, -9.6, 5.6)],
             "fL": [(1.9, -7.4, 14.2), (1.9, -7.2, 11.4), (1.8, -7.6, 7.6), (1.8, -7.8, 4.4), (1.8, -8.2, 3.5)],
             "rR": [(-2.3, 7.4, 15.0), (-2.4, 5.6, 11.4), (-2.1, 9.0, 8.0), (-1.9, 8.4, 4.4), (-1.9, 8.0, 3.5)],
             "rL": [(2.3, 7.4, 15.0), (2.4, 4.8, 11.6), (2.1, 8.0, 8.4), (1.9, 6.6, 4.4), (1.9, 6.2, 3.5)]}
    # body musculature: twin pectorals, a crest along the neck, the windpipe under it, a shallow flank crease
    for x in (-1, 1):
        sc.ellipsoid((x * 1.25, -9.4, 15.4), (1.35, 1.0, 1.9), COAT, k=0.6)
        sc.capsule((x * 3.3, 3.6, 13.4), (x * 3.25, 5.0, 16.6), 0.14, None, None, op="s", k=0.25)  # flank crease
        sc.ellipsoid((x * 2.6, -6.9, 16.8), (0.8, 1.7, 2.3), COAT, k=0.8)  # triceps behind the shoulder
    sc.chain([(0, -7.2, 21.0), (0, -9.8, 23.3), (0, -11.9, 25.6)], [1.3, 1.15, 0.85], COAT, k=0.8)  # crest
    sc.chain([(0, -9.4, 17.4), (0, -11.6, 20.8), (0, -12.7, 23.0)], [0.85, 0.75, 0.65], COAT, k=0.7)  # windpipe
    for key, pts in legs_.items():
        Q = [np.array(p, float) for p in pts]
        x = np.sign(Q[0][0])
        if key[0] == "f":  # forearm muscle bulging above the knee; a horny chestnut inside it
            sc.capsule(Q[1] + (0, -0.2, 0.2), Q[1] + (Q[2] - Q[1]) * 0.6, 1.0, 0.68, COAT, k=0.35)
            c = Q[1] + (Q[2] - Q[1]) * 0.72
            sc.ellipsoid(c - np.array([x * 0.62, 0, 0]), (0.18, 0.28, 0.42), HORN_, k=0.06, sharp=0.97)
        else:  # gaskin muscle, the point of the hock
            sc.capsule(Q[1] + (0, 0.3, 0), Q[1] + (Q[2] - Q[1]) * 0.55 + np.array([0, 0.25, 0]), 1.25, 0.8, COAT,
                       k=0.4)
            sc.sphere(Q[2] + unit(Q[2] - Q[1]) * 0.3 + np.array([0, 0.55, 0.35]), 0.5, COAT, k=0.25)
        up = unit(Q[3] - Q[4])
        sc.torus(Q[4] + up * 0.6, up, 0.72, 0.12, colour="#e8e0d0", k=0.08, sharp=0.97)  # coronet band
        bk = unit(np.cross(up, (1, 0, 0)))
        bk = bk if bk[1] > 0 else -bk  # toward the back of the leg
        sc.capsule(Q[3] + bk * 0.45, Q[3] + bk * 0.85 - up * 0.55, 0.32, 0.1, MANE, k=0.15,
                   noise=(0.04, 10, 1))  # fetlock tuft
    # head: jowls, flared nostril rims, a lip and chin, pricked ears with hollows and a longer forelock
    F = Frame(J["poll"], J["hf"], (0, 0, 1), 1.0)  # u = up off the forehead (the rig's hu points under the jaw)
    mz = J["muzzle"]
    for x in (-1, 1):
        sc.ellipsoid(F(x * 0.95, 1.1, -0.95), (0.38, 1.05, 1.0), COAT, axes=(F.r, F.f), k=0.45)  # round jowl
        sc.capsule(F(x * 0.9, 1.9, -0.2), F(x * 0.75, 3.6, -0.1), 0.22, 0.16, COAT, k=0.2)  # facial crest bone
        nd = F.d(x * 0.45, 0.7, 0.2)
        sc.torus(mz + nd * 0.97, nd, 0.27, 0.1, colour=COAT, k=0.08)  # flared nostril rim
        sc.chain([F(x * 0.5, -0.1, 1.0), F(x * 0.62, -0.25, 2.0), F(x * 0.78, -0.5, 2.9)], [0.5, 0.36, 0.07], COAT,
                 k=0.15)  # pricked ear
        sc.ellipsoid(F(x * 0.64, 0.12, 2.0), (0.17, 0.15, 0.55), None, axes=(F.r, F.f), op="s", k=0.08)  # its hollow
    sc.ellipsoid(mz + F.d(0, 0.1, -1) * 0.85, (0.62, 0.55, 0.35), COAT, axes=(F.r, F.f), k=0.25)  # lower lip
    sc.sphere(mz + F.d(0, -0.6, -1) * 1.1, 0.48, COAT, k=0.3)  # chin
    with sc.detail(0.15):
        sc.chain([F(0, 0.4, 1.3), F(0.35, 1.4, 1.1), F(0.55, 2.2, 0.55)], [0.42, 0.32, 0.12], MANE, k=0.2,
                 noise=(0.05, 9, 1))  # forelock falling over the brow
        crest = bez([(0, -12.6, 26.6), (0, -10.8, 24.8), (0, -7.6, 21.4), (0, -5.0, 20.6)], 13)
        for i, p in enumerate(crest[1:]):  # locks falling to the off side, longest mid-neck
            ln = 2.0 + 1.6 * np.sin(np.pi * (i + 1) / 13)
            d = unit(np.array([1.0, 0.25 + 0.1 * (i % 3), -1.6]))
            sc.chain([p + (0.4, 0, 0.2), p + d * ln * 0.55 + (0.15, 0, 0), p + d * ln + (0.1 * (i % 2), 0.2, 0)],
                     [0.48, 0.36, 0.12], MANE, k=0.25, noise=(0.05, 9, 1))
        for a in np.linspace(-0.8, 0.8, 5):  # tail: separate hanks
            r0 = np.array([0.15 * a, 11.6, 17.6])
            sc.chain([r0, (0.5 * a + 0.2, 12.9 + 0.2 * abs(a), 14.2), (0.9 * a + 0.5, 13.0, 10.4),
                      (1.1 * a + 0.8, 12.6 - 0.3 * a, 7.4 + abs(a))], [0.45, 0.42, 0.3, 0.1], MANE, k=0.25,
                     noise=(0.06, 9, 1))
    # no rope: no halter and no lead, the horse stands loose
    return _beast_fig({"head": J["head"]})


def unicorn(sc):
    """A white unicorn, foreleg raised, pearl horn spiralled with gold, mane and tail in pale rainbow."""
    COAT, HORN, HOOF = "#f4f1ec", "#f8f0dc", "#c9a84a"
    MANES = ("#f2b8d8", "#c8b8f4", "#b8e4f4", "#c8f0c8")
    std_material(sc); sc.material("satin", COAT, *MANES, HORN); sc.material("metal", HOOF, GOLD)
    base(sc, ground="#5f6a45", grass="#5a7a33", radius=15, tufts=[(-10, 6, 6, 1.4), (10, -6, 5, 1.2)],
         rocks=[(10, 8, 1.5, 1.2, 0.6)])
    J = horse_body(sc, COAT, MANES[0], hoof=HOOF, pose="walk", tail_col=MANES[1])
    F = Frame(J["poll"], J["hf"], J["hu"], 1.0)
    # the horn grows from the forehead between the eyes, pointing forward and up (world frame, not the face's)
    dh = unit((0, -0.62, 0.8))
    brow = F(0, 1.7, 0.2)
    q = hit(sc, brow + dh * 6, -dh)
    base_ = (q if q is not None else F(0, 1.7, 1.0)) - dh * 0.5
    sc.capsule(base_, base_ + dh * 7.0, 0.62, 0.07, HORN, k=0.15, sharp=0.97)
    sc.sphere(base_ + dh * 0.3, 0.72, COAT, k=0.3)  # a little boss of hide round the root
    u, v = perp_frame(dh)
    pts = [base_ + dh * (0.6 + 5.8 * t) + (u * np.cos(11 * t) + v * np.sin(11 * t)) * 0.6 * (1 - t * 0.95)
           for t in np.linspace(0, 0.88, 28)]
    sc.chain(pts, [0.12] * len(pts), GOLD, k=0.03)
    with sc.detail(0.15):  # rainbow streaks through the mane and tail
        for i, t in enumerate(np.linspace(0.1, 0.9, 8)):
            p = bez([J["poll"], J["withers"] + (0, -1.5, 1.5)], 8)[i]
            sc.ellipsoid(p + np.array([-0.6, 0.3, 0.5]), (0.5, 0.9, 1.6), MANES[i % 4], axes=((1, 0, 0.5), (0, 1, 0)),
                         k=0.3, noise=(0.05, 8, 1))
        for i, z in enumerate((15.5, 12.5, 9.5)):
            sc.ellipsoid((0.4, 13.0, z), (0.7, 0.7, 1.4), MANES[(i + 2) % 4], k=0.4, noise=(0.05, 8, 1))
    return _beast_fig({"head": J["head"]})


def centaur(sc):
    """A centaur rifleman: chestnut horse body, the man in a laced leather jerkin whose skirt hides the join, a
    bandolier across it, a long bolt rifle shouldered and aimed; ammunition bag at the flank."""
    import legion as lg
    from squad import aimed, hold
    from characters2 import skirt
    COAT, MANE, SKIN, HAIR, JERK, JERK_DK = "#8a4e2a", "#2a1a12", "#c99a72", "#2a1a12", "#5a4632", "#3a2a1e"
    std_material(sc); sc.material("satin", MANE); sc.material("leather", JERK, JERK_DK)
    base(sc, ground="#5f6a45", grass="#5a7a33", radius=15, tufts=[(-10, 6, 6, 1.4), (10, -6, 5, 1.2)],
         rocks=[(10, 8, 1.5, 1.2, 0.6)])
    s, oy = 0.85, 5.6
    J = horse_body(sc, COAT, MANE, s=s, oy=oy, head=False, pose="walk")
    f = Figure(sc, SKIN, build="muscular", drop=0.6, lean=0.05, head_turn=0.0, head_tilt=0.25, nose=1.05)
    f.J["hipR"], f.J["hipL"] = f.t(-1.4, 0.6, 15.8), f.t(1.4, 0.6, 15.8)
    sc.capsule(f.t(0, 0.6, 15.0), J["chest"] + (0, 1.0, 0.8), 2.6, 2.9, COAT, k=1.0, sharp=0.97)  # man becomes horse
    sc.ellipsoid(f.t(0, 0.9, 13.4), (3.0, 2.7, 1.6), COAT, k=0.9, noise=(0.04, 9, 1), sharp=0.97)  # hair at the join
    f.torso(colour=JERK, chest=False)  # a jerkin, not bare pecs
    skirt(sc, f, 18.0, 14.4, 2.6, 3.25, JERK, folds=6, famp=0.1, shell=0.2, sharp=0.97, k=0.3)  # covers the join
    sc.torus(f.t(0, 0.1, 17.6), (0, 0.05, 1), 2.75, 0.24, Rv=2.15, colour=JERK_DK, k=0.06, sharp=0.97)  # belt
    for z in (19.0, 20.4, 21.8):  # lacing down the front
        q = sc.surface(f.t(0, -5, z), (0, 1, 0))
        if q is not None:
            sc.capsule(q + (-0.35, 0, 0.12), q + (0.35, 0, -0.12), 0.08, None, JERK_DK, k=0.03, sharp=1.0)
    P0, d, u = aimed(f, scale=1.0)
    hold(f, P0, d, u, fore=2.8, poleR=(-1, 0.3, -0.25), poleL=(0.5, 0, -1), girth=0.2)
    lg.rifle(sc, P0, d, u, scope=False, T=lg.RIFLE_T)
    sc.torus(f.t(0, 0.2, 21.0), unit((-0.6, 0.02, 0.8)), 2.95, 0.22, Rv=1.95, colour=JERK_DK, k=0.06, sharp=0.97)
    bg = J["chest"] + np.array([2.7, 3.0, -0.2])  # ammunition bag hung at the horse's flank
    sc.box(bg, (0.5, 1.3, 1.1), 0.35, JERK_DK, k=0.15)
    sc.box(bg + (0.35, 0, 0.75), (0.25, 1.35, 0.45), 0.2, JERK, k=0.1)  # flap
    sc.capsule(bg + (0, -1.0, 1.0), f.t(1.5, 0.3, 17.6), 0.12, None, JERK_DK, k=0.05)  # strap up to the belt
    f.head()
    f.brows(HAIR, 1.0)
    f.hair("long", HAIR, length=0.9)
    f.beard("short", HAIR)
    return f


def centaur_bow(sc):
    """The original centaur archer, restored beside the rifleman: chestnut horse body, a lean human torso, bow
    drawn in hand and arrows in a quiver at the flank. The bow is held out past the left shoulder, clear of the
    head, and the join is coat, not skin."""
    from troupe import bow_draw
    COAT, MANE, SKIN, HAIR = "#8a4e2a", "#2a1a12", "#c99a72", "#2a1a12"
    std_material(sc); sc.material("satin", COAT, MANE)
    base(sc, ground="#5f6a45", grass="#5a7a33", radius=15, tufts=[(-10, 6, 6, 1.4), (10, -6, 5, 1.2)],
         rocks=[(10, 8, 1.5, 1.2, 0.6)])
    s, oy = 0.85, 5.6
    J = horse_body(sc, COAT, MANE, s=s, oy=oy, head=False, pose="walk")
    f = Figure(sc, SKIN, build="muscular", drop=0.6, lean=0.05, head_turn=-0.2, head_tilt=0.0, nose=1.05)
    f.J["hipR"], f.J["hipL"] = f.t(-1.4, 0.6, 15.8), f.t(1.4, 0.6, 15.8)
    sc.capsule(f.t(0, 0.6, 15.0), J["chest"] + (0, 1.0, 0.8), 2.6, 2.9, COAT, k=1.0, sharp=0.97)  # man becomes horse
    sc.ellipsoid(f.t(0, 0.9, 14.6), (3.1, 2.8, 2.0), COAT, k=0.9, noise=(0.05, 6, 1), sharp=0.97)  # hair at the join
    f.torso()
    aim = f.J["shoulderL"] + np.array([1.4, -6.0, 0.5])
    bow_draw(sc, f, aim, "#5a3a22", length=6.0)
    sc.torus(f.t(0, 0.2, 21.0), unit((-0.6, 0.02, 0.8)), 2.95, 0.14, Rv=1.95, colour="#4a3022", k=0.06)
    qv = J["chest"] + np.array([2.6, 3.0, 0.4])  # quiver hung at the horse's flank
    sc.capsule(qv + (0, 0, -1.8), qv + (0, 0.6, 2.4), 0.6, 0.5, "#4a3022", k=0.1)
    for i in range(4):
        sc.capsule(qv + (-0.2 + 0.15 * i, 0.6, 2.4), qv + (-0.3 + 0.2 * i, 0.8, 3.8), 0.07, None, "#d8d0bc", k=0.02)
    f.head()
    f.brows(HAIR, 1.0)
    f.hair("long", HAIR, length=0.9)
    f.beard("moustache", HAIR)  # clean-chinned, so the drawn string passes the jaw instead of through a beard
    return f


# ---------------------------------------------------------------- monsters
def hydra(sc):
    """A many-headed water serpent: a heavy squat body, five necks writhing up, every head snapping."""
    SKIN, BELLY, CLAW, EYE = "#3a5a4a", "#a8a878", "#d8ccb0", "#e8c020"
    std_material(sc); sc.material("satin", SKIN, BELLY); sc.material("glow", EYE)
    sc.texture((0.06, 5.0, 0), SKIN)
    base(sc, ground="#4a5040", radius=16, rock="#5e6456", rocks=[(-11, 8, 2.0, 1.5, 0.8), (11, -8, 1.4, 1.1, 0.5)])
    with sc.part("base"):  # a swampy pool
        sc.cylinder((2, -2, 3.05), (0, 0, 1), 9.0, 0.08, 0.05, "#2a3a34", k=0.3, noise=(0.1, 0.8, 0))
    sc.material("gloss", "#2a3a34")
    body = np.array([0.0, 3.0, 9.0])
    sc.ellipsoid(body, (6.0, 7.5, 5.2), SKIN, k=1.0)
    sc.ellipsoid(body + (0, -1.0, -2.6), (5.0, 6.5, 3.0), BELLY, k=1.0, sharp=0.35)
    for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)):  # stubby clawed legs
        top = body + (x * 4.6, y * 4.0, -1.0)
        ft = np.array([x * 6.4, body[1] + y * 4.8 - 0.8, 3.6])
        limb(sc, [top, (top + ft) / 2 + (x * 0.8, 0, 0.6), ft], [2.0, 1.4, 1.0], SKIN, k=0.6)
        for a in (-0.4, 0.0, 0.4):
            d = unit((x * 0.3 + np.sin(a), -1, 0))
            claw(sc, ft + d * 0.9 + (0, 0, -0.2), d, 1.0, 0.3, CLAW)
    # a long tail sweeping round behind and out past the rim of the base
    tl = catmull([body + (0, 6.5, 0), (1.5, 12.5, 6.0), (6.5, 16.5, 4.6), (13.0, 17.0, 4.0), (18.5, 13.0, 3.9),
                  (21.5, 8.0, 4.4), (22.5, 4.5, 5.4)], 20)
    tr = np.linspace(3.0, 0.22, 20)
    tl[:, 2] = np.maximum(tl[:, 2], 3.0 + tr * 0.8)
    limb(sc, tl, tr, SKIN, k=0.6)
    spines(sc, tl[2:15], shade(SKIN, 0.7), 0.6, 0.35, every=2)
    necks = [((-3.0, -3.5, 12.0), (-7.0, -7.0, 15.0), (-6.5, -9.0, 21.0), (-4.5, -11.0, 22.5), (-0.35, -1, -0.15)),
             ((-1.0, -4.5, 13.0), (-2.0, -7.5, 19.0), (-1.0, -6.5, 25.0), (-0.5, -9.0, 28.0), (0.05, -1, -0.3)),
             ((1.5, -4.0, 13.0), (3.5, -8.0, 17.5), (5.5, -9.0, 20.0), (6.5, -11.5, 18.5), (0.3, -1, -0.05)),
             ((3.5, -2.0, 12.5), (7.0, -3.0, 18.0), (9.5, -5.0, 22.5), (11.0, -7.5, 23.5), (0.6, -1, -0.2)),
             ((-3.5, -1.0, 12.5), (-8.0, -1.0, 17.0), (-10.5, -3.5, 19.0), (-12.0, -6.0, 17.5), (-0.7, -1, 0.1))]
    # a raised chest that swells up into the necks, so they grow out of one trunk instead of sitting on the body
    chest = body + np.array([0, -4.2, 2.6])
    sc.ellipsoid(chest, (5.0, 4.2, 4.4), SKIN, k=1.6)
    sc.ellipsoid(chest + (0, -1.2, -2.4), (3.8, 3.0, 3.0), BELLY, k=1.2, sharp=0.35)
    for i, (a, b, c, h, hf) in enumerate(necks):
        pts = bez([a, b, c, h], 9)
        a_ = np.asarray(a, float)
        root = chest + (a_ - chest) * 0.25
        limb(sc, [root, a_, pts[1], pts[2]], [3.3, 2.7, 2.15, 1.9], SKIN, k=1.3)  # flared root, blended wide
        limb(sc, pts, np.interp(np.linspace(0, 1, 9), [0, 0.3, 1], [2.3, 1.7, 1.15]), SKIN, k=0.6)
        spines(sc, pts[2:-1], shade(SKIN, 0.7), 0.7, 0.35, every=2)
        F = Frame(np.asarray(h) + unit(hf) * 0.6, hf, (0, 0, 1), 1.7)
        with sc.dense(1.4):
            jaws_head(sc, F, SKIN, length=2.2, width=0.9, height=0.85, gape=0.35 + 0.1 * (i % 3), n_teeth=6, eye=EYE,
                      eye_mat="glow", tooth_len=0.3)
            for x in (-1, 1):  # swept-back horns
                sc.capsule(F(x * 0.55, -0.2, 0.7), F(x * 0.8, -1.4, 1.4), 0.22 * F.s, 0.05, CLAW, k=0.05)
    return _beast_fig({"head": np.array([-0.5, -9.0, 28.0])})


def shark(sc):
    """A great white breaching: a heavy torpedo body bursting up out of the sea at a slant, rolled to show its
    flank, the conical snout overhanging a gaping underslung mouth ringed with triangular teeth; a tall triangular
    dorsal fin, long swept pectorals, five gill slits, a sharp-lined white belly; foam and spray round the break."""
    SKIN, BELLY, WATER, FOAM, GUM, EYE = "#5e6c78", "#e2e0da", "#1f4a5a", "#dfe9ea", "#8a3a44", "#0a0a0c"
    std_material(sc); sc.material("gloss", WATER, EYE); sc.material("satin", SKIN, BELLY, GUM)
    base(sc, ground=WATER, radius=15.5, rocks=[])
    W = 4.6
    with sc.part("base"):
        sc.cylinder((0, 0, 3.8), (0, 0, 1), 15.4, 0.8, 0.3, WATER, k=0.3, noise=(0.18, 0.7, 0))
    sc.base_top = 4.4
    O = np.array([1.0, 3.4, W])  # where the axis breaks the water
    with sc.scaled(1.4, pivot=O):  # a big fish that fills its base
        A = unit((0.22, -0.55, 0.8))  # body axis, tail to snout
        D0 = unit(np.array([0, 0, 1.0]) - A * A[2])
        X0 = np.cross(A, D0)
        roll = 0.5
        D = D0 * np.cos(roll) + X0 * np.sin(roll)  # back (dorsal)
        X = np.cross(A, D)  # one flank
        LN = 15.5  # snout tip at s = LN

        def Pt(s, x=0.0, z=0.0):
            return O + A * s + X * x + D * z

        ss = np.linspace(-5.0, LN - 0.9, 20)
        rr = np.interp(ss, [-5, 0, 4, 8, 11, 13, LN], [2.2, 2.8, 3.1, 2.8, 2.1, 1.35, 0.5])
        for s_, r_ in zip(ss, rr):  # deeper than wide, back straighter than the belly
            sc.ellipsoid(Pt(s_, 0, -0.08 * r_), (r_ * 0.86, 1.6, r_), SKIN, axes=(X, A), k=0.9)
        sc.ellipsoid(Pt(LN - 1.4, 0, 0.2), (1.15, 1.5, 0.85), SKIN, axes=(X, A), k=0.6)  # conical snout
        for s_, r_ in zip(ss, rr):  # countershading: white below a crisp line
            if s_ > LN - 2.2:
                continue
            sc.ellipsoid(Pt(s_, 0, -0.5 * r_), (r_ * 0.72, 1.5, r_ * 0.62), BELLY, axes=(X, A), k=0.6, sharp=0.97)
        # the mouth: a cavity under the snout, red inside, the lower jaw dropped open
        sc.ellipsoid(Pt(LN - 3.1, 0, -1.7), (1.5, 1.9, 1.35), None, axes=(X, A), op="s", k=0.3)
        sc.ellipsoid(Pt(LN - 3.9, 0, -0.55), (1.2, 1.1, 0.9), GUM, axes=(X, A), k=0.3, sharp=0.97)  # throat
        G = 0.8
        jd, ju = A * np.cos(G) - D * np.sin(G), D * np.cos(G) + A * np.sin(G)
        hc = Pt(LN - 4.6, 0, -1.2)
        jaw = [hc + X * 1.3, hc + jd * 1.8 + X * 1.0, hc + jd * 3.0, hc + jd * 1.8 - X * 1.0, hc - X * 1.3]
        jaw = catmull(jaw, 11)
        sc.chain(list(jaw), list(np.interp(np.linspace(0, 1, 11), [0, 0.5, 1], [0.7, 0.42, 0.7])), BELLY, k=0.35,
                 sharp=0.97)
        sc.ellipsoid(hc + jd * 1.45 - ju * 0.12, (1.0, 1.55, 0.34), GUM, axes=(X, jd), k=0.3, sharp=0.97)  # jaw floor
        p0, p1 = Pt(LN - 8.0, 0, -np.interp(LN - 8.0, ss, rr) * 0.8), hc + jd * 2.5 - ju * 0.72
        for t in np.linspace(0, 1, 7):  # throat skin under the jaw: the belly runs on unbroken out to the chin
            sc.ellipsoid(p0 + (p1 - p0) * t, (1.45 - 0.75 * t, 1.0, 0.6 - 0.2 * t), BELLY, axes=(X, unit(p1 - p0)),
                         k=0.6, sharp=0.97)
        sc.ellipsoid(hc + jd * 1.0 + ju * 0.25, (0.85, 0.95, 0.22), GUM, axes=(X, jd), k=0.2, sharp=0.97)  # tongue
        for p in jaw[2:-2]:  # lower teeth
            tooth(sc, p + ju * 0.3, unit(ju + jd * 0.1), 0.55, 0.17)
        for a_ in np.linspace(-1.25, 1.25, 9):  # upper teeth, hung from the roof of the mouth's rim
            p0 = Pt(LN - 2.9 + 1.25 * np.cos(a_), 1.3 * np.sin(a_), -3.2)
            q = hit(sc, p0, D)
            if q is not None:
                tooth(sc, q - D * 0.05, unit(-D - A * 0.1), 0.65, 0.19)
        for x in (-1, 1):
            q = hit(sc, Pt(LN - 3.4, x * 5, 0.3), -X * x)  # small black eye
            if q is not None:
                with sc.detail(0.05):
                    sc.sphere(q, 0.3, EYE, k=0.04, sharp=1.0, mat="gloss")
                    sc.point(q + X * x * 0.28 + D * 0.12 + A * 0.08, "#f0f0f0", mat="gloss")
            for g in range(5):  # gill slits
                q = hit(sc, Pt(LN - 5.4 - 0.5 * g, x * 5, -0.2), -X * x)
                if q is not None:
                    sc.capsule(q + D * (0.85 - 0.05 * g) + A * 0.15, q - D * (0.75 - 0.05 * g), 0.13, None, None, op="s",
                               k=0.04)
        # tall dorsal fin, swept back; long pectorals swept out, back and down
        tip = Pt(1.2, 0, 3.1 + 4.0)
        for t in np.linspace(0, 1, 10):
            b0 = Pt(5.4 - 3.8 * t, 0, np.interp(5.4 - 3.8 * t, ss, rr) * 0.8)
            sc.capsule(b0, tip + A * 0.6 * t * (1 - t), 0.32 - 0.1 * t, 0.07, SKIN, k=0.15)
        for x in (-1, 1):
            ptip = Pt(5.2, x * 6.4, -3.4)
            for t in np.linspace(0, 1, 8):
                b0 = Pt(9.4 - 2.2 * t, x * 1.9, -1.3)
                sc.capsule(b0, ptip + A * 0.5 * t, 0.28 - 0.08 * t, 0.07, SKIN, k=0.15)
        # foam collar round the break, sheets of spray
        hA = unit(np.array([A[0], A[1], 0]))
        sc.torus(O + (0, 0, 0.1), (0, 0, 1), 3.9, 0.45, Rv=3.0, u=hA, colour=FOAM, k=0.35, noise=(0.1, 2, 0))
        rng = np.random.default_rng(5)
        for i in range(12):
            a_ = i * 2 * np.pi / 12 + rng.uniform(-0.2, 0.2)
            p = O + np.array([3.6 * np.cos(a_), 3.6 * np.sin(a_), 0.3])
            up_ = np.array([np.cos(a_) * 0.6, np.sin(a_) * 0.6, 1.0])
            sc.capsule(p, p + up_ * rng.uniform(1.4, 2.6), 0.38, 0.12, FOAM, k=0.25)
        for i in range(3):  # water streaming off the flank
            q = hit(sc, Pt(2.0 + 1.6 * i, (-1) ** i * 5, 0.5), -X * (-1) ** i)
            if q is not None:
                sc.chain([q, q - A * 1.2 + (0, 0, -0.3), q - A * 2.4 + (0, 0, -0.9)], [0.22, 0.18, 0.12], FOAM, k=0.15)
    return _beast_fig({"head": O + 1.4 * (Pt(LN - 3.0, 0, 0.5) - O)})


def koi(sc):
    """A great koi swimming through the air, coiled round on itself, fins trailing like veils; on a clear stand."""
    SKIN, RED, GOLD_, FIN, GLOW = "#f4efe6", "#e0501e", "#f0b030", "#f6e8dc", "#fff0c8"
    std_material(sc); sc.material("satin", SKIN, RED, GOLD_); sc.material("clear", FIN); sc.material("glow", GLOW)
    base(sc, ground="#3e4a50", rock="#56606a", rocks=[(-7, 5, 1.3, 1.0, 0.5)])
    with sc.part("base"):  # a still pond under it
        sc.cylinder((0, 0, 3.05), (0, 0, 1), 7.5, 0.08, 0.05, "#2a4a5a", k=0.3)
        for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
            sc.ellipsoid((5.5 * np.cos(a), 5.5 * np.sin(a), 3.15), (1.0, 0.7, 0.1), "#4a7a3a", k=0.1)  # lily pads
    sc.material("gloss", "#2a4a5a")
    pts = []
    for t in np.linspace(0, 1, 26):  # coil: head high, wrapping round and down to the tail
        a = 0.6 + 2 * np.pi * 1.15 * t
        r = 4.8 - 1.0 * t
        pts.append(np.array([r * np.cos(a), r * np.sin(a), 21.0 - 7.0 * t + 1.5 * np.sin(np.pi * t)]))
    pts = pts[::-1]  # tail first ... head last
    # thin at the tail, full through the shoulders right up to the head (a koi is thickest just behind it)
    radii = list(np.interp(np.linspace(0, 1, 26), [0, 0.25, 0.55, 0.8, 0.92, 1.0], [0.25, 0.75, 1.3, 1.45, 1.4, 1.25]))
    limb(sc, pts, radii, SKIN, k=0.4)
    rng = np.random.default_rng(12)
    for i in range(6, 24, 2):  # orange and gold patches
        p = pts[i]
        d = unit(np.array([p[0], p[1], 0]) + np.array([0, 0, 1.2]) * rng.uniform(-0.5, 1))
        q = hit(sc, p + d * 6, -d)
        if q is not None:
            sc.ellipsoid(q - d * 0.08, (rng.uniform(0.8, 1.3), rng.uniform(0.6, 1.0), 0.12), RED if i % 4 else GOLD_,
                         axes=perp_frame(d), k=0.3, sharp=0.95)
    head, nk = pts[-1], pts[-3]
    hd = unit(head - nk)
    F = Frame(head, hd, (0, 0, 1), 1.0)
    sc.ellipsoid(F(0, 0.8, -0.1), (1.2, 1.3, 1.05), SKIN, axes=(F.r, F.f), k=0.3)
    sc.ellipsoid(F(0, 0.4, 0.6), (0.9, 1.1, 0.4), RED, axes=(F.r, F.f), k=0.2)  # red cap (tancho)
    for x in (-1, 1):
        sc.sphere(F(x * 0.85, 1.2, 0.2), 0.22, "#101010", k=0.04, mat="gloss")
        sc.chain([F(x * 0.5, 1.9, -0.4), F(x * 1.3, 2.6, -0.9), F(x * 2.0, 2.4, -1.7)], [0.14, 0.12, 0.1], SKIN, k=0.05)
    sc.torus(F(0, 2.0, -0.3), F.f, 0.45, 0.14, colour=SKIN, k=0.05)  # round mouth
    tl, tn = pts[0], pts[2]
    td = unit(tl - tn)
    for s_ in (-1, 1):  # long veil tail
        dd = unit(td + perp_frame(td)[0] * 0.6 * s_ + np.array([0, 0, -0.3]))
        sc.ellipsoid(tl + dd * 3.0, (3.3, 1.4, 0.18), FIN, axes=(dd, np.cross(dd, (0, 0, 1)) if abs(dd[2]) < 0.9 else (1, 0, 0)), k=0.3)
    for i in (8, 15, 21):  # trailing fins off the coil
        p, n_ = pts[i], unit(pts[i + 1] - pts[i - 1])
        out = unit(np.array([p[0], p[1], 0]))
        dd = unit(out * 0.6 - n_ * 0.7 + np.array([0, 0, -0.4]))
        sc.ellipsoid(p + dd * 2.0, (2.4, 1.0, 0.16), FIN, axes=(dd, np.cross(dd, out)), k=0.3)
    sc.ellipsoid(pts[13] + np.array([0, 0, 1.8]), (0.2, 2.6, 1.3), FIN, axes=((1, 0, 0), unit(pts[14] - pts[12])), k=0.3)
    for i in range(5):  # motes of light drifting off it
        p = pts[4 + 4 * i] + np.array([0, 0, radii[4 + 4 * i] + 0.2])
        sc.sphere(p, 0.25, GLOW, k=0.15, mat="glow")
    flight_stand(sc, pts[9] - np.array([0, 0, radii[9] * 0.4]))
    return _beast_fig({"head": head})


def _ik2(a, c, l1, l2, pole):
    """Middle joint of a two-bone limb from a to c (bone lengths l1, l2), bending toward `pole`."""
    a, c = np.asarray(a, float), np.asarray(c, float)
    dn = unit(c - a)
    L = float(np.clip(np.linalg.norm(c - a), abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3))
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    pv = np.asarray(pole, float)
    return a + dn * x + unit(pv - dn * np.dot(pv, dn)) * np.sqrt(max(l1 * l1 - x * x, 0.0))


def hound(sc, skin, S, Hp, nt, g, H, feet, leg_r=0.6, belly=None, paw=None, claws="#d8ccb0"):
    """Posable hound body (the head is the caller's): shoulder and hip centres S / Hp anywhere (drop the front to
    stalk, offset them sideways to bend and yaw the body), neck top nt, girth g, leg height H, and foot targets
    {fR, fL, rR, rL}; a foot lifted off the ground becomes a raised, curled paw. Returns joints and the body frame."""
    S, Hp, nt = (np.asarray(p, float) for p in (S, Hp, nt))
    sd = unit(Hp - S)                       # along the spine, front to back
    sx = unit(np.cross(sd, (0, 0, 1)))      # toward the left flank
    up = unit(np.cross(sx, sd))
    belly, paw = belly or skin, paw or skin
    Lb = np.linalg.norm(Hp - S)
    J = {"shoulder": S, "hip": Hp, "neck": nt, "sd": sd, "sx": sx, "up": up}
    sc.ellipsoid(S + sd * 0.25 * g - up * 0.1 * g, (g * 0.85, g * 1.05, g * 1.05), skin, axes=(sx, sd), k=0.6)
    sc.ellipsoid((S + Hp) / 2 - up * 0.15 * g, (g * 0.78, Lb * 0.5, g * 0.82), belly, axes=(sx, sd), k=0.8)
    sc.ellipsoid(Hp - sd * 0.1 * g, (g * 0.78, g * 0.95, g * 0.88), skin, axes=(sx, sd), k=0.6)
    for x in (-1, 1):  # shoulder blades, haunches
        sc.ellipsoid(S + sx * x * 0.55 * g + sd * 0.15 * g + up * 0.25 * g, (g * 0.35, g * 0.6, g * 0.7), skin,
                     axes=(sx, sd), k=0.5)
        sc.ellipsoid(Hp + sx * x * 0.5 * g + sd * 0.1 * g - up * 0.1 * g, (g * 0.42, g * 0.75, g * 0.8), skin,
                     axes=(sx, sd), k=0.5)
    sc.capsule(S + up * 0.2 * g, nt, g * 0.62, g * 0.45, skin, k=0.5)
    for key, ft in feet.items():
        x = 1 if key[1] == "L" else -1
        front = key[0] == "f"
        ft = np.asarray(ft, float)
        lifted = ft[2] > 3.6
        top = (S if front else Hp) + sx * x * 0.55 * g - up * 0.35 * g
        fwd = unit(np.array([-sd[0], -sd[1], 0.0]))
        if front:
            wr = ft + (fwd * 0.45 + np.array([0, 0, 0.9])) if lifted else ft + np.array([0, 0, H * 0.13]) + sd * 0.05
            el = _ik2(top, wr, 0.42 * H, 0.37 * H, sd - up * 0.3)
            sc.capsule(top, el, leg_r * 1.25, leg_r, skin, k=0.4)
            sc.capsule(el, wr, leg_r, leg_r * 0.72, skin, k=0.3)
            mid = el
        else:
            wr = ft + (sd * 0.6 + np.array([0, 0, 1.2])) if lifted else ft + sd * 0.55 * g + np.array([0, 0, H * 0.28])
            kn = _ik2(top, wr, 0.36 * H, 0.45 * H, -sd + up * 0.2)
            sc.capsule(top, kn, leg_r * 1.5, leg_r * 0.95, skin, k=0.45)
            sc.capsule(kn, wr, leg_r * 0.9, leg_r * 0.62, skin, k=0.3)
            mid = kn
        pd = unit(fwd * 0.4 - np.array([0, 0, 1.0])) if lifted else fwd  # a lifted paw curls down
        pc = ft + np.array([0, 0, leg_r * 0.55]) - pd * 0.25 * leg_r
        sc.capsule(wr, pc, leg_r * 0.62, leg_r * 0.62, skin, k=0.25)
        side = unit(np.cross(pd, (0, 0, 1))) if abs(pd[2]) < 0.95 else sx
        pu = np.cross(side, pd)
        sc.ellipsoid(pc, (leg_r * 0.95, leg_r * 1.25, leg_r * 0.6), paw, axes=(side, pd), k=0.25)
        for tx in (-0.55, -0.18, 0.18, 0.55):  # toes with claws
            tp = pc + side * tx * leg_r * 1.1 + pd * leg_r * (1.0 - 0.25 * abs(tx)) - pu * 0.1 * leg_r
            sc.sphere(tp, leg_r * 0.32, paw, k=0.15)
            sc.capsule(tp + pd * leg_r * 0.2, tp + pd * leg_r * 0.6 - pu * leg_r * 0.25, leg_r * 0.14, leg_r * 0.03,
                       claws, k=0.04, sharp=1.0, mat="satin")
        J[key], J[key + "_mid"] = wr, mid
    return J


def cu_sith(sc):
    """The fairy hound, big as a calf, baying its warning: braced on splayed forelegs, body twisted, head thrown up
    with the jaw dropped. Its face is a bare, lichen-stained skull with green embers deep in the sockets; moss grows
    in clumps and hanging beards over its hackles, back and throat; its braided tail curls over its back."""
    FUR, DARK, BONE_, EYE, GUM = "#2c4030", "#1a281c", "#c2bf9e", "#c8ff8a", "#2a1a18"
    MOSS = ("#4a6630", "#3e5a2a", "#56703a")
    std_material(sc); sc.material("glow", EYE)
    sc.texture((0.04, 9.0, 1), FUR)
    base(sc, ground="#4a5236", radius=13, grass="#5a7a33", tufts=[(-9, -5, 6, 1.4), (9, 6, 5, 1.2)],
         rocks=[(-9, 6, 1.8, 1.4, 0.8)])
    with sc.part("base"):  # a fairy ring of little mushrooms
        for a in np.linspace(0, 2 * np.pi, 9, endpoint=False):
            p = np.array([9.5 * np.cos(a), 9.5 * np.sin(a), 3.0])
            sc.capsule(p, p + (0, 0, 0.7), 0.15, None, "#e6dcc8", k=0.05)
            sc.ellipsoid(p + (0, 0, 0.8), (0.45, 0.45, 0.25), "#e8e0c8", k=0.05)
    g, H = 2.7, 8.0
    S = np.array([0.8, -3.6, 3 + 8.8])
    Hp = np.array([-0.6, 4.6, 3 + 7.4])
    nt = S + np.array([0.7, -1.5, 3.6])
    feet = {"fR": (-3.0, -8.4, 3.0), "fL": (3.3, -6.6, 3.0), "rR": (-2.6, 6.6, 3.0), "rL": (1.6, 3.6, 3.0)}
    J = hound(sc, FUR, S, Hp, nt, g, H, feet, leg_r=0.7, paw=DARK)
    sd, sx, up = J["sd"], J["sx"], J["up"]
    # the skull, thrown back: muzzle up and forward, crown toward the tail
    hf = unit((0.4, -0.55, 0.75))
    hc = nt + hf * 1.0 + np.array([0, 0.3, 0.4])
    F = Frame(hc, hf, (0, 1.0, 0.25), 1.55)
    s = F.s
    sc.ellipsoid(F(0, -0.25, 0), (0.85 * s, 1.0 * s, 0.8 * s), FUR, axes=(F.r, F.f), k=0.3 * s)  # back of the head
    sc.ellipsoid(F(0, 0.15, 0.05), (0.78 * s, 0.85 * s, 0.7 * s), BONE_, axes=(F.r, F.f), k=0.2 * s, sharp=0.97)
    sc.capsule(F(0, 0.5, -0.05), F(0, 1.95, -0.25), 0.46 * s, 0.22 * s, BONE_, k=0.25 * s, sharp=0.97)  # muzzle bone
    sc.capsule(F(0, 0.5, 0.62), F(0, -0.6, 0.62), 0.1 * s, None, BONE_, k=0.1 * s)  # crest
    sc.ellipsoid(F(0, 2.0, -0.12), (0.17 * s, 0.2 * s, 0.13 * s), None, axes=(F.r, F.f), op="s", k=0.04 * s)  # nose hole
    for x in (-1, 1):
        sc.capsule(F(x * 0.22, 0.5, 0.52), F(x * 0.62, 0.72, 0.4), 0.15 * s, 0.12 * s, BONE_, k=0.1 * s)  # brow
        sc.capsule(F(x * 0.56, 0.95, -0.12), F(x * 0.8, 0.0, -0.05), 0.14 * s, 0.12 * s, BONE_, k=0.1 * s)  # cheekbone
        sc.sphere(F(x * 0.45, 0.72, 0.18), 0.27 * s, None, op="s", k=0.05 * s)  # deep socket
        sc.sphere(F(x * 0.38, 0.6, 0.16), 0.13 * s, EYE, k=0.02, sharp=1.0, mat="glow")  # ember far inside
        sc.capsule(F(x * 0.45, -0.45, 0.45), F(x * 0.8, -1.05, 1.0), 0.28 * s, 0.05 * s, FUR, k=0.12 * s)  # torn ears
    for t in np.linspace(0.0, 1.0, 6):  # upper teeth along the muzzle's edge
        for x in (-1, 1):
            p = F(x * (0.36 - 0.14 * t), 0.75 + 1.05 * t, -0.42 + 0.06 * t)
            tooth(sc, p, F.d(x * 0.1, 0.05, -1), (0.28 if t > 0.75 else 0.2) * s, 0.075 * s, "#e0dac4")
    gp = 0.6  # the jaw, dropped open
    jd = unit(F.f * np.cos(gp) - F.u * np.sin(gp))
    ju = unit(F.u * np.cos(gp) + F.f * np.sin(gp))
    hg = F(0, 0.15, -0.45)
    sc.capsule(hg + F.r * 0.1, hg + jd * 1.55 * s, 0.25 * s, 0.13 * s, GUM, k=0.1 * s)  # tongue and throat
    for x in (-1, 1):  # two rami meeting at the chin
        sc.capsule(hg + F.r * x * 0.5 * s, hg + jd * 1.7 * s + F.r * x * 0.1 * s, 0.17 * s, 0.11 * s, BONE_,
                   k=0.08 * s, sharp=0.97)
        for t in np.linspace(0.25, 0.9, 4):
            p = hg + F.r * x * (0.5 - 0.4 * t) * s + jd * 1.7 * t * s + ju * 0.12 * s
            tooth(sc, p, ju, (0.26 if t > 0.8 else 0.18) * s, 0.075 * s, "#e0dac4")
    rng = np.random.default_rng(4)
    # moss: lumpy clumps over hackles, back and the back of the skull, hanging beards under throat and belly
    for i in range(46):
        t = rng.uniform(-0.25, 1.0)
        c = S + (Hp - S) * max(t, 0.0) + (nt - S) * max(-t * 4, 0.0)
        d = unit(up * 1.2 + sx * rng.uniform(-1.1, 1.1) + sd * rng.uniform(-0.3, 0.3))
        q = hit(sc, c + d * 10, -d)
        if q is not None:
            r_ = rng.uniform(0.45, 0.9) * (1.25 if t < 0.35 else 1.0)
            sc.ellipsoid(q + d * r_ * 0.15, (r_, r_ * 0.9, r_ * 0.55), MOSS[i % 3], axes=perp_frame(d), k=0.35,
                         noise=(0.08, 6, 0), sharp=0.95)
    for i in range(7):  # moss on the back of the skull and nape
        d = unit(F.d(rng.uniform(-0.8, 0.8), -0.8, 0.6) )
        q = hit(sc, F(0, -0.6, 0.2) + d * 8, -d)
        if q is not None:
            sc.ellipsoid(q, (0.6, 0.55, 0.35), MOSS[i % 3], axes=perp_frame(d), k=0.3, noise=(0.08, 6, 0), sharp=0.95)
    for i in range(9):  # hanging beards: throat and belly
        if i < 4:
            c0 = nt + (S - nt) * (0.25 * i) - up * 0.4 * g
        else:
            c0 = S + (Hp - S) * (0.2 + 0.13 * (i - 4)) + sx * (1 if i % 2 else -1) * 0.5 * g - up * 0.55 * g
        q = hit(sc, c0 - np.array([0, 0, 6]), (0, 0, 1))
        if q is None:
            continue
        ln = rng.uniform(1.4, 2.4)
        pts = [q + (0, 0, 0.25), q + np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), -ln * 0.5]),
               q + np.array([rng.uniform(-0.4, 0.4), 0.2, -ln])]
        sc.chain(pts, [0.42, 0.3, 0.14], MOSS[(i + 1) % 3], k=0.2, noise=(0.05, 7, 0), sharp=0.95)
    pts = []
    for t in np.linspace(0, 1, 14):  # braided tail coiled up over the back
        a = np.pi * 1.6 * t
        pts.append(Hp + sd * 1.8 + up * 1.2 + sx * 0.6 * t + sd * 2.4 * np.sin(a) * (1 - 0.4 * t)
                   + up * 2.4 * (1 - np.cos(a)) * (1 - 0.4 * t))
    limb(sc, pts, np.linspace(0.8, 0.45, 14), FUR, k=0.3)
    for i, p in enumerate(pts[2:-1]):  # braid bumps, bound with moss
        if i % 2 == 0:
            sc.sphere(p, 0.72, DARK if i % 4 else MOSS[1], k=0.2)
    return _beast_fig({"head": F(0, 0.7, 0.1)})


def mosquito(sc):
    """A giant mosquito diving in to feed: pitched nose-down and banked, proboscis lancing at the ground, the
    swollen blood-red abdomen cocked up behind, wings swept, front legs reaching, hind legs raised high and trailing
    the way mosquitoes hold them; on a clear flight stand."""
    from scene import rot_point
    BODY, DARK, STRIPE, BLOODB, WING = "#4a4238", "#2a2420", "#b8b0a0", "#8a1c1c", "#dfeaf0"
    std_material(sc); sc.material("satin", BODY, DARK, STRIPE, BLOODB); sc.material("clear", WING)
    base(sc, ground="#4a5040", rock="#5e6456", rocks=[(-7, 5, 1.3, 1.0, 0.5)], tufts=[(6, -5, 6, 1.6)])
    th = np.array([0.0, 0.5, 16.0])  # thorax
    ROT = [((1, 0, 0), 0.5), ((0, 1, 0), -0.3), ((0, 0, 1), 0.55)]  # nose down, banked, turned to the camera

    def W(p):
        for ax, an in ROT:
            p = rot_point(p, ax, an, th)
        return p

    with sc.rotated(*ROT[2], pivot=th), sc.rotated(*ROT[1], pivot=th), sc.rotated(*ROT[0], pivot=th):
        sc.ellipsoid(th, (1.6, 2.0, 1.9), BODY, k=0.4)
        sc.ellipsoid(th + (0, -0.2, 1.2), (1.2, 1.6, 0.9), shade(BODY, 1.15), k=0.4)  # humped scutum
        ab = bez([th + (0, 1.6, -0.5), th + (0, 4.0, -1.0), th + (0, 7.0, -0.6), th + (0, 8.8, 0.4)], 8)
        limb(sc, ab, [1.1, 1.6, 2.0, 2.2, 2.2, 1.9, 1.4, 0.6], BLOODB, k=0.4)
        for i, p in enumerate(ab[1:-1]):  # segment bands, low contrast
            d = unit(ab[i + 2] - ab[i])
            sc.torus(p, d, [1.6, 2.0, 2.2, 2.2, 1.9, 1.4][i] * 0.97, 0.14, colour=STRIPE if i % 2 else DARK, k=0.06)
        hd = th + np.array([0, -2.6, -0.2])
        sc.sphere(hd, 1.05, BODY, k=0.3)
        for x in (-1, 1):  # compound eyes
            sc.ellipsoid(hd + (x * 0.7, -0.4, 0.15), (0.55, 0.65, 0.75), "#2a1414", k=0.1, mat="gloss")
            with sc.detail(0.05):
                sc.point(hd + (x * 1.2, -0.75, 0.55), "#e8e4dc", mat="gloss")
            sc.chain([hd + (x * 0.3, -0.9, 0.3), hd + (x * 0.9, -2.2, 0.9), hd + (x * 1.2, -3.0, 0.5)], [0.12, 0.1, 0.1],
                     DARK, k=0.05)  # feathery antennae
            for t in np.linspace(0.2, 0.8, 4):
                p = hd + (x * 0.3, -0.9, 0.3) + (np.array([x * 0.6, -1.3, 0.6])) * t
                sc.capsule(p, p + (x * 0.4, 0, 0.35), 0.1, None, DARK, k=0.03)
            sc.capsule(hd + (x * 0.2, -0.9, -0.5), hd + (x * 0.35, -2.4, -1.6), 0.13, 0.1, DARK, k=0.04)  # palps
        sc.capsule(hd + (0, -0.9, -0.3), hd + (0, -6.4, -3.4), 0.26, 0.1, DARK, k=0.05)  # proboscis
        for x in (-1, 1):  # wings swept back over the abdomen
            for dy, ln in ((0.0, 7.0), (0.9, 5.0)):
                dd = unit((x * 0.8, 1.0 + dy * 0.3, 0.45))
                root = th + (x * 0.8, 0.2 + dy, 1.4)
                sc.ellipsoid(root + dd * ln * 0.5, (ln * 0.52, 1.1, 0.16), WING, axes=(dd, np.cross(dd, (0, 0, 1))),
                             k=0.15)
                sc.capsule(root, root + dd * ln * 0.9, 0.16, 0.08, shade(WING, 0.75), k=0.05, mat="clear")
        for x in (-1, 1):
            legs_ = [((-1.2), (x * 2.2, -2.2, -0.6), (x * 1.0, -4.0, -5.0)),   # front: reaching forward and down
                     ((-0.2), (x * 3.0, 0.2, 0.6), (x * 1.8, 0.8, -7.2)),      # middle: dangling out to the sides
                     ((0.8), (x * 2.2, 2.6, 0.8), (x * 1.6, 5.6, 3.6))]        # hind: raised high and trailing
            for i, (yo, kn_o, ft_o) in enumerate(legs_):
                hip = th + (x * 1.1, yo, -1.2)
                kn = hip + np.array(kn_o)
                ft = kn + np.array(ft_o)
                sc.chain([hip, kn, ft], [0.22, 0.17, 0.11], DARK, k=0.05)
                for t in (0.3, 0.6):
                    sc.torus(kn + (ft - kn) * t, unit(ft - kn), 0.17, 0.1, colour=STRIPE, k=0.02)
    flight_stand(sc, W(th + np.array([0, 0.6, -1.2])))
    return _beast_fig({"head": W(th + np.array([0, -2.6, -0.2]))})


def beetle(sc):
    """A giant stag beetle squaring up for a fight, forequarters reared and turned: chestnut wing cases with a fine
    seam, a black shield-like pronotum, a broad head as wide as the body carrying two great antler mandibles (inner
    tine, forked tips, toothed inner edge), elbowed antennae ending in comb clubs, and six long legs that leave the
    body from underneath (thick femur, toothed flattened shin, thin jointed foot with paired hooks)."""
    from scene import rot_point
    ELY, ELY_DK, BLACK, MAND, EYE = "#5a2c1a", "#3a1e14", "#231a16", "#5c2c18", "#0c0808"
    std_material(sc); sc.material("satin", ELY, MAND, EYE); sc.material("leather", BLACK, ELY_DK)
    base(sc, ground="#5a5040", radius=14, rock="#6e6454", rocks=[(-10, 8, 1.8, 1.4, 0.7)], tufts=[(10, 7, 5, 1.2)])
    with sc.part("base"):  # oak leaves and a twig in the litter
        for (x, y, a, col) in ((7.5, -7.0, 0.6, "#7a5a2e"), (-8.0, -4.5, -0.9, "#8a6a34"), (4.0, 9.5, 2.2, "#6a4e2a")):
            d = np.array([np.cos(a), np.sin(a), 0])
            sc.ellipsoid((x, y, 3.08), (2.0, 0.9, 0.1), col, axes=(d, (-d[1], d[0], 0)), k=0.1, noise=(0.05, 3, 0))
        sc.capsule((-9.5, 2.0, 3.3), (-4.5, 7.5, 3.3), 0.35, 0.28, "#5a4430", k=0.1)
    PV = np.array([0.0, 1.5, 6.9])
    PITCH, YAW = -0.2, 0.3  # front reared up, turned toward its left

    def W(p):
        return rot_point(rot_point(p, (1, 0, 0), PITCH, PV), (0, 0, 1), YAW, PV)

    with sc.rotated((0, 0, 1), YAW, pivot=PV), sc.rotated((1, 0, 0), PITCH, pivot=PV):
        E, ER = np.array([0.0, 4.6, 7.2]), np.array([3.8, 5.7, 2.6])
        sc.ellipsoid((0, 4.6, 6.0), (3.3, 5.0, 1.3), ELY_DK, k=0.3)  # abdomen underneath
        sc.ellipsoid((0, 0.6, 6.0), (2.4, 2.6, 1.1), BLACK, k=0.3)  # thorax underneath, where the legs root
        sc.ellipsoid(E, ER, ELY, k=0.08, sharp=1.0, clip=((0, 0, -1), (0, 0, 6.15)), clipk=0.08)  # wing cases
        sc.torus(E + (0, 0, -1.05), (0, 0, 1), 3.5, 0.16, Rv=5.25, colour=ELY, k=0.1)  # rolled lower edge
        ys = np.linspace(-0.6, 9.8, 12)
        seam = [E + (0, y - E[1], ER[2] * np.sqrt(max(0.0, 1 - ((y - E[1]) / ER[1]) ** 2)) + 0.02) for y in ys]
        for a, b in zip(seam, seam[1:]):
            sc.capsule(a, b, 0.13, None, None, op="s", k=0.04)  # the seam where the wing cases meet
        P = np.array([0.0, -1.7, 7.5])  # pronotum: a broad black shield
        sc.ellipsoid(P, (3.6, 2.0, 1.55), BLACK, k=0.12, sharp=1.0)
        sc.torus(P + (0, 0, -0.35), (0, 0, 1), 3.45, 0.18, Rv=1.85, colour=BLACK, k=0.12)  # its raised margin
        sc.sphere((0, -3.4, 7.2), 1.3, BLACK, k=0.3)  # neck
        H = np.array([0.0, -4.7, 7.6])  # the head, as wide as the body
        sc.ellipsoid(H, (3.1, 1.6, 1.05), BLACK, k=0.2)
        sc.capsule((-2.0, -5.7, 8.35), (2.0, -5.7, 8.35), 0.36, None, BLACK, k=0.2)  # front crest
        for x in (-1, 1):
            sc.sphere((x * 2.4, -4.0, 7.6), 1.0, BLACK, k=0.4)  # cheek corners
            e = np.array([x * 3.05, -4.4, 7.7])
            sc.sphere(e, 0.55, EYE, k=0.05, sharp=1.0, mat="gloss")
            sc.capsule((x * 2.4, -5.0, 7.95), (x * 3.4, -4.55, 7.85), 0.22, 0.18, BLACK, k=0.08)  # canthus over the eye
            with sc.detail(0.05):
                sc.point(e + (x * 0.4, -0.25, 0.3), "#f0ece4", mat="gloss")
            # mandibles: out, forward and up, curving in to forked tips
            m = catmull([(x * 1.5, -5.9, 7.5), (x * 2.9, -7.8, 8.2), (x * 3.4, -10.0, 9.0), (x * 2.7, -12.0, 9.7),
                         (x * 1.3, -13.0, 9.95)], 12)
            sc.chain(list(m), list(np.linspace(0.9, 0.24, 12)), MAND, k=0.12, sharp=0.97)
            mid = m[6]
            sc.capsule(mid, mid + (-x * 1.4, -0.5, 0.8), 0.36, 0.1, MAND, k=0.08)  # inner tine
            sc.capsule(m[10], m[10] + (-x * 0.1, 0.1, 1.2), 0.24, 0.08, MAND, k=0.06)  # forked tip
            for j in (3, 5, 8):  # small teeth along the inner edge
                sc.capsule(m[j], m[j] + (-x * 0.75, -0.1, 0.05), 0.2, 0.07, MAND, k=0.04)
            # elbowed antenna: long scape, bent funicle, comb club
            a0, a1, a2 = np.array([x * 2.6, -5.5, 8.0]), np.array([x * 4.0, -6.5, 9.0]), np.array([x * 5.1, -7.7, 8.6])
            sc.capsule(a0, a1, 0.22, 0.18, BLACK, k=0.06)
            sc.capsule(a1, a2, 0.17, 0.16, BLACK, k=0.05)
            ad = unit(a2 - a1)
            for j in range(3):
                sc.ellipsoid(a2 + ad * (0.2 + 0.32 * j), (0.45, 0.14, 0.3), BLACK, axes=(np.cross(ad, (0, 0, 1)), ad),
                             k=0.05)
    # six legs from the underside: front pair forward, middle out, hind back; feet planted round the base
    legs_ = [((2.0, -1.6, 6.2), (6.2, -7.8), True), ((2.2, 1.0, 6.0), (9.0, 0.8), False),
             ((2.3, 3.4, 6.0), (7.8, 9.0), False)]
    for x in (-1, 1):
        for i, (cx, (fx, fy), front) in enumerate(legs_):
            C = W(np.array([x * cx[0], cx[1], cx[2]]))
            ft = rot_point(np.array([x * fx, fy, 3.3]), (0, 0, 1), YAW, PV)
            ft[2] = 3.3
            h = unit(np.array([ft[0] - C[0], ft[1] - C[1], 0.0]))
            dist = np.linalg.norm((ft - C)[:2])
            kn = C + h * dist * 0.42 + np.array([0, 0, 2.3 - 0.3 * i])
            an = ft - h * 1.7 + np.array([0, 0, 0.75])
            sc.capsule(C, kn, 0.72, 0.58, BLACK, k=0.2)   # femur
            sc.sphere(kn, 0.55, BLACK, k=0.15)
            sc.capsule(kn, an, 0.5, 0.36, BLACK, k=0.12)  # tibia
            td = unit(an - kn)
            side = unit(np.cross(td, (0, 0, 1))) * x
            for t in ((0.3, 0.55, 0.8) if front else (0.5, 0.85)):  # teeth on the outer edge of the shin
                p = kn + (an - kn) * t
                tooth(sc, p + side * 0.25, unit(side * 0.6 + td * 0.4 + (0, 0, 0.2)), 0.75 if front else 0.5,
                      0.2, BLACK)
            tar = [an + (ft - an) * t for t in np.linspace(0, 1, 5)]
            for j, p in enumerate(tar):  # jointed foot
                sc.sphere(p, 0.3 - 0.02 * j, BLACK, k=0.1)
            sc.chain(tar, [0.22] * 5, BLACK, k=0.1)
            for s_ in (-1, 1):
                claw(sc, ft + (0, 0, 0.1), h + side * 0.35 * s_, 0.7, 0.16, ELY_DK)
    return _beast_fig({"head": W(np.array([0.0, -5.6, 8.0]))})


def flesh_hound(sc):
    """An apocalyptic hound of raw flesh, stalking in to lunge: forequarters dropped, hips high, head thrust low
    and snarling, one forepaw raised to claw. Skinless hide stretched over a ribcage of graded ribs (long and deep at
    the chest, short floating ribs toward the loin), bone spurs, too many teeth, an eye in the wrong place."""
    FLESH, FLESH_DK, BONE_, SORE, EYE = "#b06a5e", "#7a3a36", "#e2d6bc", "#d8b04a", "#e8d020"
    std_material(sc); sc.material("gloss", SORE); sc.material("satin", FLESH, FLESH_DK, BONE_); sc.material("glow", EYE)
    base(sc, ground="#4e463e", radius=13, rock="#625a50", rocks=[(-9, 6, 1.8, 1.4, 0.7), (9, -6, 1.2, 1.0, 0.5)])
    with sc.part("base"):
        splat(sc, (2, -4, 6), (0, 0, 1), 2.0, "#5a1a16", seed=2, density=0.14)
    g, H = 2.6, 8.5
    S = np.array([0.5, -4.6, 3 + 7.0])
    Hp = np.array([-0.7, 4.0, 3 + 8.6])
    nt = S + np.array([-0.6, -2.2, 0.7])
    feet = {"fR": (-2.2, -8.8, 5.6), "fL": (2.3, -7.6, 3.0), "rR": (-2.6, 6.8, 3.0), "rL": (2.1, 2.6, 3.0)}
    J = hound(sc, FLESH, S, Hp, nt, g, H, feet, leg_r=0.62, belly=FLESH_DK, paw=FLESH_DK, claws=BONE_)
    sd, sx, up = J["sd"], J["sx"], J["up"]
    hf = unit((-0.35, -1, -0.2))
    hc = nt + hf * 1.7 * 0.6 + up * 0.3
    F = Frame(hc, hf, (0, 0, 1), 1.7)
    beast_head(sc, "wolf", F, FLESH, dark="#2a0e0c", eye=EYE, snarl=True, glow_eyes=True)
    sc.capsule(nt, hc, g * 0.45, 0.8, FLESH, k=0.4)
    for i, t in enumerate(np.linspace(0.12, 0.82, 8)):  # graded ribs, slanting back as they curve down
        c = S + (Hp - S) * t - up * 0.25 * g
        rr = g * np.interp(t, [0.12, 0.35, 0.6, 0.82], [0.9, 1.0, 0.93, 0.84])
        tube = np.interp(t, [0.12, 0.4, 0.82], [0.27, 0.25, 0.16])
        reach = np.interp(t, [0.12, 0.4, 0.82], [0.75, 0.6, -0.05]) * g  # how far down the rib runs
        n = unit(sd + up * 0.4)
        sc.torus(c, n, rr, tube, colour=BONE_, k=0.15, clip=(-up, c - up * reach), clipk=0.1, sharp=0.97)
    spines(sc, [S + (Hp - S) * t for t in np.linspace(0.05, 0.95, 8)], BONE_, lambda i: 1.0 + 0.6 * np.sin(i * 0.45),
           0.3, up=up)  # bone spurs
    rng = np.random.default_rng(6)
    for i in range(10):  # weeping sores
        d = unit(rng.normal(size=3) * (1, 0.4, 0.6) + (0, 0, 0.6))
        q = hit(sc, (S + Hp) / 2 + d * 10, -d)
        if q is not None:
            sc.sphere(q, rng.uniform(0.3, 0.55), SORE if i % 2 else FLESH_DK, k=0.15)
    for x in (-1, 1):  # extra teeth splitting the cheeks
        for k_ in range(4):
            tooth(sc, F(x * 0.7, 0.75 + 0.28 * k_, -0.35), F.d(x * 0.6, 0.4, -0.6), 0.7, 0.18, "#efe6d0")
    q = hit(sc, S + sx * 2.5 + np.array([0, 0, 6]), (0, 0, -1))
    if q is not None:  # an eye opening on the shoulder
        eyeball(sc, q + np.array([0, 0, 0.3]), 0.55, (0.6, -0.6, 0.5), EYE)
    return _beast_fig({"head": hc})


def cat(sc):
    """A cat sitting very properly, looking up with enormous innocent eyes, one forepaw lifted and curled, about to
    bat at something only she can see. Soft grey with a white bib and socks; even, matte fur."""
    FUR, WHITE, PINK, EYE, STRIPE = "#8a8a8e", "#e6e3dc", "#d8a4a0", "#8ac83a", "#78787e"
    std_material(sc); sc.material("gloss", EYE, "#1a1a1a")
    base(sc, ground="#6a5a48", rock="#806e5a", rocks=[(-7, 5, 1.0, 0.8, 0.4), (6.5, -5.5, 0.9, 0.7, 0.3)])
    c = np.array([0.0, 0.9, 3.0])
    sc.ellipsoid(c + (0, 0.6, 3.0), (2.8, 3.0, 3.0), FUR, k=0.8)  # haunches
    sc.ellipsoid(c + (0, -0.6, 5.8), (2.1, 1.9, 2.7), FUR, k=0.8)  # chest
    sc.ellipsoid(c + (0, -1.9, 5.6), (1.3, 0.6, 1.9), WHITE, k=0.6, sharp=0.95)  # white bib
    for x in (-1, 1):  # folded hind paws
        sc.ellipsoid(c + (x * 2.0, -1.4, 0.6), (0.8, 1.5, 0.6), WHITE, k=0.4, sharp=0.95)
    sc.capsule(c + (-1.0, -1.2, 5.4), c + (-1.1, -1.9, 0.7), 0.7, 0.6, FUR, k=0.4)  # right foreleg, planted
    sc.ellipsoid(c + (-1.1, -2.3, 0.6), (0.7, 0.9, 0.55), WHITE, k=0.3, sharp=0.95)
    paw = c + np.array([1.7, -3.6, 6.9])  # left forepaw raised, curled, ready to bat
    sc.chain([c + (1.0, -1.2, 6.2), c + (1.6, -2.7, 5.6), paw], [0.7, 0.62, 0.55], FUR, k=0.4)
    sc.ellipsoid(paw + (0.05, -0.2, 0.1), (0.62, 0.55, 0.7), WHITE, axes=((1, 0, 0), unit((0, -0.4, 1))), k=0.25,
                 sharp=0.95)
    hc = c + np.array([0, -1.3, 9.6])
    F = Frame(hc, (0.15, -1, 0.35), (0, 0, 1), 2.3)
    sc.ellipsoid(hc, (2.55, 2.2, 2.1), FUR, k=0.4)
    sc.ellipsoid(F(0, 0.75, -0.45), (0.95, 0.6, 0.55), WHITE, axes=(F.r, F.f), k=0.3, sharp=0.95)  # muzzle
    sc.sphere(F(0, 0.98, -0.2), 0.18, PINK, k=0.05, sharp=0.97)  # nose
    for x in (-1, 1):
        sc.capsule(F(x * 0.6, 0.0, 0.75), F(x * 0.85, -0.15, 1.6), 0.55, 0.08, FUR, k=0.2)  # ears
        sc.capsule(F(x * 0.62, 0.15, 0.85), F(x * 0.8, 0.05, 1.35), 0.3, 0.06, PINK, k=0.08, sharp=0.97)
        e = F(x * 0.48, 0.82, 0.25)
        with sc.dense(1.5), sc.detail(0.05):  # big round eyes, looking up: fine paint so they read clean
            sc.ellipsoid(e, (0.5, 0.25, 0.55), EYE, axes=(F.r, F.f), k=0.06, sharp=1.0)
            sc.ellipsoid(e + F.f * 0.18 + F.u * 0.08, (0.3, 0.1, 0.38), "#1a1a1a", axes=(F.r, F.f), k=0.03, sharp=1.0)
            sc.sphere(e + F.f * 0.27 + F.u * 0.25 + F.r * 0.12 * x, 0.1, "#ffffff", k=0.01, sharp=1.0)
        for dz in (-0.05, -0.25):  # whiskers
            a = F(x * 0.55, 0.85, -0.45 + dz)
            sc.capsule(a, a + F.d(x * 1, 0.1, dz * 0.4) * 1.7, 0.08, None, "#d8d4cc", k=0.02)
    tl = [c + (0, 3.1, 2.6), c + (0, 3.05, 1.4)]  # tail from the rump, down to the ground behind her
    for t in np.linspace(0, 1, 11):  # then wrapped round her left side to the feet, the tip curling up
        a = np.pi * (0.5 + 0.68 * t)
        tl.append(c + np.array([-2.7 * np.cos(a) * (1 - 0.08 * t), 2.7 * np.sin(a), 0.7 + 2.2 * t ** 4]))
    limb(sc, tl, np.linspace(0.62, 0.4, len(tl)), FUR, k=0.3)
    return _beast_fig({"head": hc})


def hermit_crab(sc):
    """A tentacled hermit crab: an iridescent spiral shell (pastel bands blending like nacre) on its back, coral
    tentacles spilling out to walk on, two curling up, a big claw and a little one, eyes on stalks.
    Beach base: sand, a starfish, seaweed, little shells."""
    IRI = ("#c8a8e8", "#8ce0e0", "#f0b8d0", "#b8f0c8", "#a0c8f0")
    NACRE, CORAL, CORAL_LT, CHITIN, EYE = "#f6dde0", "#e07a68", "#f4c0b0", "#d8603a", "#141018"
    std_material(sc)
    sc.material("gloss", *IRI, NACRE, EYE)
    base(sc, ground="#dcc794", rock="#c8b48a", grass="#6a8a3a", radius=12.5, rocks=[(-8, 7, 1.3, 1.0, 0.4)])
    rng = np.random.default_rng(31)
    with sc.part("base"):
        st = np.array([7.4, -5.6, 3.25])  # starfish
        for i in range(5):
            a = i * 2 * np.pi / 5 + 0.3
            sc.capsule(st, st + (1.5 * np.cos(a), 1.5 * np.sin(a), -0.05), 0.42, 0.12, "#e8743a", k=0.15)
        for i in range(4):  # little shells
            a = rng.uniform(0, 2 * np.pi); r_ = rng.uniform(6, 9)
            p = np.array([r_ * np.cos(a), r_ * np.sin(a), 3.15])
            sc.ellipsoid(p, (0.5, 0.4, 0.25), IRI[i], k=0.1)
        for k_ in range(3):  # seaweed strands lying in the sand
            p = np.array([-6.5 + k_ * 0.6, -5.5 + k_ * 0.4, 3.2])
            sc.chain([p + (0.8 * np.sin(t * 5 + k_), 2.4 * t, 0) for t in np.linspace(0, 1, 6)], [0.2] * 6, "#3e6a30",
                     k=0.1)
    # the shell: spheres along a log spiral, apex up and back, big whorl low and forward
    A = unit((0.25, 0.7, 1.0))
    u, v = perp_frame(A)
    C0 = np.array([0.4, 2.2, 6.4])
    n = 34
    pts = []
    for i in range(n):
        t = i / (n - 1)
        th = t * 3.4 * np.pi
        p = C0 + A * (1 - t) ** 1.3 * 7.5 + (u * np.cos(th) + v * np.sin(th)) * 2.4 * t ** 1.2
        r_ = 0.35 + 3.0 * t ** 1.4
        pts.append((p, r_))
        sc.sphere(p, r_, IRI[i % 5], k=0.9, sharp=0.45, mat="gloss")
    for (p0, r0), (p1, r1) in zip(pts[2::3], pts[5::3]):  # the suture ridge following the spiral
        sc.capsule(p0 + unit(p0 - C0 - A * np.dot(p0 - C0, A) + 1e-6) * r0 * 0.9,
                   p1 + unit(p1 - C0 - A * np.dot(p1 - C0, A) + 1e-6) * r1 * 0.9, 0.16, None, NACRE, k=0.2)
    rng2 = np.random.default_rng(7)
    for j, (p, r_) in enumerate(pts[-9:]):  # nacre patches so every side of the big whorls shimmers
        for m in range(6):
            th = m * np.pi / 3 + j * 0.7
            d = unit(u * np.cos(th) + v * np.sin(th) + A * rng2.uniform(-0.6, 0.6))
            sc.sphere(p + d * r_ * 0.78, r_ * 0.34, IRI[(j + m) % 5], k=0.4, mat="gloss")
    mouth, mr = pts[-1]
    ap = mouth + np.array([0, -1, -0.2]) * mr * 0.75
    sc.ellipsoid(ap, (mr * 0.75, mr * 0.45, mr * 0.7), None, op="s", k=0.3)  # aperture
    sc.ellipsoid(ap + np.array([0, 0.4, 0]), (mr * 0.65, mr * 0.3, mr * 0.6), NACRE, k=0.3, mat="gloss")
    body = ap + np.array([0, -0.4, -0.3])
    sc.ellipsoid(body, (2.0, 1.4, 1.6), CORAL, k=0.5)
    # tentacles: walking ones fanning out over the sand, two curling up
    for i in range(7):
        a = np.radians(-150 + i * 40)
        out = np.array([np.cos(a), np.sin(a) * 0.8 - 0.4, 0])
        side = np.array([-out[1], out[0], 0]) * (1 if i % 2 else -1)
        q0 = body + out * 1.2 - (0, 0, 0.4)
        tp = []
        for t in np.linspace(0, 1, 8):  # arching up off the body, down to the sand, curling at the tip
            z = q0[2] + (3.7 - q0[2]) * t + 1.4 * np.sin(np.pi * min(t * 1.3, 1)) * (1 - t)
            tp.append(np.array([q0[0], q0[1], 0]) + out * 6.2 * t + side * 1.2 * np.sin(t * 5 + i) * t
                      + np.array([0, 0, z]))
        sc.chain(tp, list(np.linspace(0.9, 0.18, 8)), CORAL, k=0.25, sharp=0.8)
        for pp in tp[3:7]:  # suckers along the underside
            sc.sphere(pp - (0, 0, 0.4), 0.17, CORAL_LT, k=0.06)
    for sx, ph in ((-1, 0.0), (1, 1.4)):  # two raised and curling
        q = body + (sx * 1.2, -0.8, 0.6)
        cur = [q]
        for t in np.linspace(0.2, 1, 6):
            ang = ph + t * 4.0
            cur.append(q + np.array([sx * (1.0 + 1.2 * t), -1.6 * t + 0.6 * np.sin(ang), 3.6 * t + 0.8 * np.cos(ang)]))
        sc.chain(cur, list(np.linspace(0.55, 0.12, len(cur))), CORAL, k=0.15)
    # claws
    for sx, size in ((-1, 1.4), (1, 0.8)):
        sh = body + (sx * 1.5, -0.8, 0.2)
        el = sh + np.array([sx * 1.6, -1.6, 1.0]) * size
        hand = el + np.array([sx * 0.4, -2.0, 0.4]) * size
        sc.chain([sh, el, hand], [0.55 * size, 0.6 * size, 0.7 * size], CHITIN, k=0.2)
        sc.ellipsoid(hand + np.array([0, -0.9, 0]) * size, (1.0 * size, 1.4 * size, 0.9 * size), CHITIN, k=0.3,
                     noise=(0.04, 6, 0))
        for zz, op_ in ((0.45, 0.5), (-0.35, -0.2)):  # the two pincers, gaping
            b0 = hand + np.array([0, -1.9, zz]) * size
            sc.chain([b0, b0 + np.array([sx * 0.1, -1.5, op_]) * size, b0 + np.array([0, -2.4, op_ * 0.4]) * size],
                     [0.5 * size, 0.35 * size, 0.08], CHITIN, k=0.1)
    for sx, lean in ((-1, 0.0), (1, 0.35)):  # eye stalks, one cocked
        b0 = body + (sx * 0.5, -1.0, 1.0)
        tip = b0 + (sx * (0.6 + lean), -0.8, 3.0 - lean)
        sc.capsule(b0, tip, 0.3, 0.22, CORAL, k=0.15)
        sc.sphere(tip, 0.5, EYE, k=0.08, mat="gloss")
        sc.sphere(tip + (0.12, -0.32, 0.2), 0.12, "#ffffff", k=0.01)
    return _beast_fig({"head": body + (0, -1.8, 3.6)})


def walking_clam(sc):
    """A giant clam out for a walk on six knobbly fleshy legs, one lifted mid-step. Ribbed valves crusted with
    barnacles and draped in weed, agape just enough to show the frilled mantle, a row of little blue eyes along
    both lips, a pearl in the dark. A rusty cutlass is clamped in its mouth: is it wielding it, or did someone
    stab it and leave? Unclear."""
    from characters2 import sword
    SHELL, SHELL_DK, SHELL_LT, FLESH, FLESH_DK, NACRE, EYEB = "#a8a294", "#6e6a60", "#d4ccb8", "#e89a8a", "#a04a52", "#f0e4ec", "#2a6ad8"
    std_material(sc)
    sc.material("satin", SHELL, SHELL_DK, SHELL_LT)
    sc.material("gloss", FLESH, FLESH_DK, NACRE, EYEB)
    sc.material("metal", "#8a6a52", "#5a4a3a")
    base(sc, ground="#dcc794", rock="#c8b48a", grass="#6a8a3a", radius=12.5, rocks=[(8, 6, 1.2, 1.0, 0.4)])
    rng = np.random.default_rng(17)
    with sc.part("base"):
        for i in range(3):  # little shells and a puddle of weed
            a = rng.uniform(0, 2 * np.pi); r_ = rng.uniform(7, 9.5)
            sc.ellipsoid((r_ * np.cos(a), r_ * np.sin(a), 3.15), (0.5, 0.4, 0.25), ("#e8b8c8", "#c8e0e8", "#f0e0b0")[i], k=0.1)
        for k_ in range(3):
            p = np.array([6.0 + k_ * 0.5, -6.5 + k_ * 0.3, 3.2])
            sc.chain([p + (0.8 * np.sin(t * 5 + k_), 2.2 * t, 0) for t in np.linspace(0, 1, 6)], [0.2] * 6, "#3e6a30", k=0.1)
    C = np.array([0.0, 0.5, 9.4])
    RX, RY, RZ = 6.0, 4.6, 3.6
    HINGE = C + (0, RY * 0.9, 0)

    def valve(s, open_):
        """One ribbed valve (s=1 top, -1 bottom), hinged at the back, swung open by open_ radians."""
        with sc.rotated((1, 0, 0), -s * open_, pivot=HINGE):
            sc.ellipsoid(C, (RX, RY, RZ), SHELL, k=0.4, noise=(0.05, 3, 1), clip=((0, 0, -s), C + (0, 0, s * 0.35)),
                         clipk=0.15)
            for i, a in enumerate(np.linspace(-1.15, 1.15, 11)):  # radial ribs from the hinge
                pts = []
                for t in np.linspace(0.08, 0.92, 9):
                    ph = np.pi * t
                    pts.append(C + np.array([RX * np.sin(a) * np.sin(ph), RY * np.cos(ph),
                                             s * (0.35 + (RZ - 0.35) * np.cos(a) * np.sin(ph))]) * 1.0)
                sc.chain(pts, [0.2, 0.3, 0.36, 0.38, 0.38, 0.36, 0.32, 0.26, 0.2], SHELL_LT if i % 2 else SHELL, k=0.25)
            for i in range(7):  # barnacles
                a, b_ = rng.uniform(-1.1, 1.1), rng.uniform(0.25, 0.85)
                p = C + np.array([RX * np.sin(a) * np.sin(np.pi * b_), RY * np.cos(np.pi * b_),
                                  s * RZ * np.cos(a) * np.sin(np.pi * b_)])
                n = unit(p - C)
                sc.capsule(p - n * 0.2, p + n * 0.4, 0.42, 0.25, "#e0dccc", k=0.1)
                sc.sphere(p + n * 0.5, 0.16, None, op="s", k=0.02)
            # the lip: a frilled pink mantle edge with a row of little blue eyes
            pts = []
            for t in np.linspace(-0.92, 0.92, 17):
                a = t * np.pi / 2
                pts.append(C + (RX * 0.93 * np.sin(a), -RY * 0.93 * np.cos(a), s * (0.45 + 0.15 * np.sin(t * 19))))
            sc.chain(pts, [0.45] * len(pts), FLESH, k=0.15, noise=(0.06, 6, 0))
            for p in pts[1:-1:2]:
                out = unit(p - C - (0, 0, p[2] - C[2]))
                sc.sphere(p + out * 0.3 - (0, 0, s * 0.2), 0.24, EYEB, k=0.02, sharp=1.0, mat="gloss")
            if s > 0:
                top = C + (0, 0.5, RZ)
                for k_ in range(4):  # weed draped over the top
                    pts = [top + (-1.5 + k_, 0.2 * k_, 0.2)]
                    for t in np.linspace(0.2, 1, 5):
                        pts.append(top + (-1.5 + k_ + 0.6 * np.sin(t * 4 + k_), 0.3, 0.2)
                                   + (RX * 0.6 * t * (1 if k_ % 2 else -1), 0, -3.0 * t * t))
                    sc.chain(pts, [0.22] * len(pts), "#3e6a30", k=0.15, noise=(0.05, 6, 0))

    with sc.rotated((1, 0, 0), 0.2, pivot=C), sc.rotated((0, 1, 0), -0.17, pivot=C):  # pitched forward, rolled: lurching
        sc.ellipsoid(C + (0, 0.3, 0), (RX * 0.85, RY * 0.82, 1.4), FLESH_DK, k=0.4)  # the soft body inside
        sc.ellipsoid(C + (0, -RY * 0.5, 0.0), (RX * 0.6, RY * 0.35, 0.9), FLESH, k=0.4, noise=(0.08, 4, 0))
        sc.sphere(C + (1.4, -RY * 0.72, 0.15), 0.7, NACRE, k=0.05, sharp=1.0)  # the pearl
        sc.capsule(HINGE + (-RX * 0.3, -0.3, 0), HINGE + (RX * 0.3, -0.3, 0), 0.75, None, SHELL_DK, k=0.5)  # hinge
        valve(1, 0.26)
        valve(-1, 0.0)
        # the cutlass is jammed deep in the gape, hilt jutting out and up. Clamped there like a pirate's knife in his
        # teeth, or driven in by someone who ran? A ribbon of mantle has crept out along the blade to the guard and
        # lies across the grip: holding it, or just feeling the wound. A dark weep where the steel goes in.
        g = C + (-4.4, -RY - 4.4, 3.9)
        tgt = C + (-0.9, -RY * 0.45, 0.35)
        d = unit(tgt - g)
        sword(sc, g, d, length=9.5, width=0.45, blade="#8a6a52", hilt="#5a4a3a", grip="#3a2a20", guard=1.3, curved=0.1,
              face=(0.3, 0, 1))
        entry = C + (-1.55, -RY * 0.9, 0.45)
        sc.ellipsoid(entry, (0.9, 0.5, 0.45), FLESH_DK, k=0.3, sharp=0.95)  # the weep round the blade
        m0 = C + (-0.6, -RY * 0.88, 0.2)
        tp = catmull([m0, entry + (-0.2, -0.6, 0.35), g + d * 1.6 + (0.1, 0, 0.45), g + d * 0.55 + (0.05, 0, 0.42),
                      g + (-0.05, 0.05, 0.38)], 10)
        sc.chain(list(tp), list(np.linspace(0.42, 0.24, 10)), FLESH, k=0.15, noise=(0.03, 7, 0))
    # legs: one big muscular foot under the shell, splitting into six fleshy limbs that splay out to sucker pads
    F0 = C + (0, 0.2, -RZ * 0.75)
    sc.ellipsoid(F0, (3.4, 3.0, 1.6), FLESH, k=0.6, noise=(0.05, 4, 0))
    for i, (ang, reach, lift) in enumerate(((-140, 5.0, 0), (-95, 4.6, 2.2), (-40, 5.4, 0), (35, 4.8, 0), (85, 5.2, 0),
                                              (145, 4.4, 0))):
        a = np.radians(ang)
        out = np.array([np.cos(a), np.sin(a), 0])
        side = np.array([-out[1], out[0], 0])
        hip = F0 + out * 2.2 - (0, 0, 0.4)
        foot = np.array([F0[0], F0[1], 0]) + out * reach + side * 0.6 * np.sin(i * 1.7)
        foot[2] = 3.5 + lift
        mid = hip + out * reach * 0.45 + (0, 0, 1.0 + 0.4 * (i % 2) + lift * 0.4)
        pts = catmull([hip, mid, foot + out * -0.6 + (0, 0, 0.8), foot], 9)
        sc.chain(list(pts), list(np.linspace(1.15, 0.55, 9)), FLESH, k=0.35, noise=(0.05, 5, 0))
        for t_ in (2, 4, 6):  # wrinkled muscle bands
            sc.torus(pts[t_], pts[t_ + 1] - pts[t_ - 1], 0.95 - 0.07 * t_, 0.12, colour=FLESH_DK, k=0.08)
        pad = foot - (0, 0, 0.05 if not lift else 0)
        for k_ in range(3):  # splayed toes of flesh
            b = a + (k_ - 1) * 0.6
            sc.ellipsoid(pad + np.array([np.cos(b), np.sin(b), 0]) * 0.7, (0.6, 0.35, 0.3), FLESH_DK,
                         axes=((np.cos(b), np.sin(b), 0), (-np.sin(b), np.cos(b), 0)), k=0.2)
    return _beast_fig({"head": C + (0, -RY, 0.5)})

CREATURES = {"horse": horse, "unicorn": unicorn, "centaur": centaur, "centaur_bow": centaur_bow, "hydra": hydra, "shark": shark, "koi": koi,
             "cu_sith": cu_sith, "mosquito": mosquito, "beetle": beetle, "flesh_hound": flesh_hound, "cat": cat,
             "hermit_crab": hermit_crab, "walking_clam": walking_clam}
