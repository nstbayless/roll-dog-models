"""Wild beasts: a mangy giant rat, a gaping crocodile, a coiled giant constrictor, a giant scorpion, the owl bear
and a laden pack pony. Original designs; all face -Y on a base whose top is at z = 3 (see GUIDE.md).
"""
import numpy as np

from body import base
from monsters import Frame
from scene import unit, shade, perp_frame, rot_point
from characters2 import std_material, socket_eye, _beast_fig
from beasts import hit, bez, limb, claw, toes
from creatures import hound
from oddities import catmull, tooth


def _rot_z(p, pivot, a):
    """p turned by a radians about the vertical axis through pivot (positive turns -Y toward +X)."""
    p, pv = np.asarray(p, float), np.asarray(pivot, float)
    d = p - pv
    c, s = np.cos(a), np.sin(a)
    return pv + np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c, d[2]])


def _catch(sc, c, out, r, colour="#f4f0e8"):
    """A small glossy catchlight on an eye of centre c and radius r, looking along out."""
    q = sc.surface(np.asarray(c, float) + unit(out) * 3, -unit(out))
    if q is not None:
        u, v = perp_frame(out)
        with sc.detail(0.04):
            sc.point(q + (u * 0.3 + v * 0.35) * r, colour, mat="gloss")


# ---------------------------------------------------------------- giant rat
def giant_rat(sc):
    """A dog-sized sewer rat, hunched and hissing: hindquarters bunched high, the right forepaw raised, head thrust
    up and toward the viewer with the jaws open on long yellow incisors. Mangy: bald, scabbed patches in a thin
    brindled coat; a long naked, ringed tail curled round on the flagstones behind it."""
    FUR, FUR_DK, BELLY, SKIN, BALD, SORE = "#5b5046", "#3e352e", "#8c7f6c", "#c48a80", "#9a7468", "#6e221c"
    TOOTH, EYE, CLAW, GUM, BONE_ = "#d6a83a", "#8a1612", "#d8ccb0", "#5a1c22", "#d8cfbc"
    IRON, SLUDGE, BRICK, DROOL = "#2e2c2a", "#4a5226", "#6e4a3a", "#c8ccb0"
    std_material(sc); sc.material("skin", SKIN, BALD); sc.material("matte", FUR, FUR_DK, BELLY)
    sc.material("gloss", SLUDGE, DROOL); sc.material("metal", IRON)
    sc.texture((0.03, 10.0, 0), FUR, FUR_DK, BELLY)
    base(sc, ground="#3e3a34", rock="#5a554c", radius=10.5, rocks=[(9, -7, 1.6, 1.3, 0.7), (-10, -6, 1.1, 0.9, 0.5)])
    with sc.part("base"):  # a sewer floor: an iron drain grate oozing sludge, broken bricks, wet flags
        gc = np.array([-5.6, -5.4, 3.05])
        sc.cylinder(gc, (0, 0, 1), 2.3, 0.14, 0.05, "#1a1816", k=0.05)  # the dark drain under the grate
        sc.torus(gc + (0, 0, 0.16), (0, 0, 1), 2.3, 0.2, colour=IRON, k=0.05, sharp=0.97)
        for o in np.linspace(-1.6, 1.6, 5):  # grate bars
            hw = np.sqrt(max(2.3 ** 2 - o ** 2, 0.1))
            sc.capsule(gc + (o, -hw, 0.17), gc + (o, hw, 0.17), 0.17, None, IRON, k=0.04, sharp=0.97)
        sc.ellipsoid(gc + (2.8, -2.0, -0.02), (2.6, 1.6, 0.1), SLUDGE, k=0.3, sharp=0.9,
                     noise=(0.05, 2.0, 0))  # sludge spilling from the drain
        sc.ellipsoid(gc + (0.6, -0.4, 0.05), (1.6, 1.2, 0.08), SLUDGE, k=0.2, sharp=0.9)
        for c, a in (((5.2, -8.6, 3.25), 0.4), ((-8.6, 3.8, 3.25), -0.7), ((4.0, 7.6, 3.2), 1.1)):  # broken bricks
            d = np.array([np.cos(a), np.sin(a), 0])
            sc.box(np.array(c), (0.95, 0.45, 0.3), 0.12, BRICK, axes=(d, (0, 0, 1)), k=0.05)
    sc.capsule((6.8, 2.5, 3.3), (8.2, -1.0, 3.35), 0.32, 0.26, BONE_, k=0.05)  # a gnawed bone
    sc.sphere((8.3, -1.2, 3.4), 0.45, BONE_, k=0.1)
    g, H = 2.6, 4.1  # low-slung and long: a rat's arched length, not a ball on sticks
    S = np.array([0.4, -3.3, 6.4])
    Hp = np.array([-0.3, 4.0, 7.9])
    nt = S + np.array([0.5, -1.7, 1.2])
    feet = {"fR": (-2.0, -7.4, 4.4), "fL": (2.1, -6.2, 3.0), "rR": (-2.8, 5.0, 3.0), "rL": (2.6, 6.6, 3.0)}
    J = hound(sc, FUR, S, Hp, nt, g, H, feet, leg_r=0.72, paw=SKIN, claws=CLAW)
    sd, sx, up = J["sd"], J["sx"], J["up"]
    sc.ellipsoid((S + Hp) / 2 - up * 0.55 * g, (g * 0.62, 3.6, g * 0.45), BELLY, axes=(sx, sd), k=0.6, sharp=0.6)
    sc.ellipsoid((S + Hp) / 2 + up * 0.62 * g + sd * 0.9, (g * 0.8, 4.1, g * 0.6), FUR, axes=(sx, sd), k=1.0)  # arch
    sc.ellipsoid(Hp + sd * 0.5 + up * 0.1, (g * 0.92, g * 1.35, g * 0.92), FUR, axes=(sx, sd), k=0.8)  # long rump
    sc.ellipsoid(S - sd * 0.2 * g + up * 0.25 * g, (g * 0.72, g * 0.8, g * 0.8), FUR, axes=(sx, sd), k=0.8)  # scruff
    sc.ellipsoid((S + Hp) / 2 - up * 0.2 * g, (g * 0.85, 3.4, g * 0.7), FUR, axes=(sx, sd), k=0.9)  # a tucked waist
    for key in ("rR", "rL"):  # big drumstick haunches and long, flat, five-toed hind feet
        x = 1 if key[1] == "L" else -1
        kn, hl = J[key + "_mid"], J[key]
        sc.ellipsoid(Hp + sx * x * 0.62 * g + sd * 0.25 * g - up * 0.25 * g, (g * 0.42, g * 0.95, g * 0.85), FUR,
                     axes=(sx, sd), k=0.6)
        sc.capsule(Hp + sx * x * 0.55 * g - up * 0.3 * g, kn, 1.3, 0.85, FUR, k=0.5)
        ft = np.asarray(feet[key], float)
        fwd = unit(np.array([-sd[0], -sd[1], 0.0]))
        heel = np.array([hl[0], hl[1], 3.45]) + sd * 0.4
        sc.capsule(hl, heel, 0.5, 0.45, SKIN, k=0.25)
        toe0 = ft + fwd * 0.9 + np.array([0, 0, 0.35])
        sc.capsule(heel, toe0, 0.5, 0.55, SKIN, k=0.25)  # the long sole, flat to the stones
        side = np.cross(fwd, (0, 0, 1))
        for i, a in enumerate(np.linspace(-0.7, 0.55, 5)):
            d = unit(fwd * np.cos(a) + side * np.sin(a) * x)
            ln = 1.2 if i in (1, 2, 3) else 0.75
            tp = toe0 + d * ln + np.array([0, 0, -0.08])
            sc.capsule(toe0, tp, 0.26, 0.2, SKIN, k=0.12)
            sc.capsule(tp, tp + d * 0.5 + np.array([0, 0, -0.18]), 0.12, 0.05, CLAW, k=0.03, sharp=1.0, mat="satin")
    for key in ("fR", "fL"):  # front legs: a meaty forearm into the little grasping hand
        x = 1 if key[1] == "L" else -1
        sc.capsule(S + sx * x * 0.6 * g - up * 0.2 * g, J[key + "_mid"], 1.15, 0.75, FUR, k=0.45)
    # the head, thrust forward and up, hissing
    hf = unit((0.35, -1.0, 0.3))
    F = Frame(nt + hf * 1.25 + np.array([0, 0, 0.2]), hf, (0, 0, 1), 1.85)
    s = F.s
    with sc.dense(1.6):
        sc.ellipsoid(F(0, 0, 0), (0.78 * s, 0.95 * s, 0.68 * s), FUR, axes=(F.r, F.f), k=0.3 * s)
        sc.capsule(F(0, 0.5, -0.05), F(0, 1.75, -0.22), 0.5 * s, 0.2 * s, FUR, k=0.3 * s)  # tapering snout
        for x in (-1, 1):  # cheek muscle bunched behind the jaw hinge, fur tufts swept back off it
            sc.ellipsoid(F(x * 0.55, 0.25, -0.3), (0.35 * s, 0.5 * s, 0.35 * s), FUR, axes=(F.r, F.f), k=0.2 * s)
            for j, z in enumerate((-0.15, -0.45)):
                c0 = F(x * 0.78, -0.1 - 0.15 * j, z)
                sc.capsule(c0, c0 + F.d(x * 0.6, -1.0, -0.3) * 0.75 * s, 0.16 * s, 0.03 * s, FUR_DK, k=0.05 * s)
        for x in (-1, 1):
            sc.sphere(F(x * 0.24, 1.35, -0.3), 0.26 * s, FUR_DK, k=0.15 * s)  # whisker pads
            sc.capsule(F(x * 0.5, 0.45, 0.42), F(x * 0.22, 0.75, 0.42), 0.14 * s, 0.1 * s, FUR, k=0.1 * s)  # brow
        sc.sphere(F(0, 1.92, -0.2), 0.16 * s, SKIN, k=0.06 * s, sharp=1.0, mat="gloss")  # nose
        hg, gape = F(0, 0.25, -0.42), 0.6
        jd = unit(F.f * np.cos(gape) - F.u * np.sin(gape))
        ju = unit(F.u * np.cos(gape) + F.f * np.sin(gape))
        sc.capsule(hg, hg + jd * 1.25 * s, 0.3 * s, 0.15 * s, FUR, k=0.15 * s)  # lower jaw dropped
        sc.ellipsoid(F(0, 0.95, -0.55), (0.3 * s, 0.55 * s, 0.25 * s), GUM, axes=(F.r, F.f), k=0.08 * s)  # mouth
        for x in (-1, 1):  # long chisel incisors, stained yellow
            sc.capsule(F(x * 0.075, 1.72, -0.32), F(x * 0.07, 1.82, -0.88), 0.1 * s, 0.08 * s, TOOTH, k=0.02,
                       sharp=1.0, mat="gloss")
            jt = hg + jd * 1.27 * s + F.r * x * 0.07 * s
            sc.capsule(jt - jd * 0.1 * s, jt + jd * 0.1 * s + ju * 0.5 * s, 0.09 * s, 0.07 * s, TOOTH, k=0.02,
                       sharp=1.0, mat="gloss")
        for x in (-1, 1):  # thin round ears, pink inside
            ec = F(x * 0.66, -0.25, 0.62)
            eo = F.d(x * 0.55, 0.6, 0.2)
            sc.ellipsoid(ec, (0.48 * s, 0.46 * s, 0.1 * s), SKIN, axes=perp_frame(eo), k=0.12 * s)
            sc.ellipsoid(ec + eo * 0.09 * s, (0.33 * s, 0.32 * s, 0.05 * s), BALD, axes=perp_frame(eo), k=0.04,
                         sharp=0.97)
            if x < 0:  # a ragged notch bitten out of one ear
                eu, ev = perp_frame(eo)
                sc.sphere(ec + eu * 0.46 * s + ev * 0.12 * s, 0.17 * s, None, op="s", k=0.03)
            ep = F(x * 0.47, 0.68, 0.2)  # small mean red eyes under a heavy scowl, with a catchlight
            with sc.detail(0.05):
                sc.sphere(ep, 0.18 * s, EYE, k=0.04, sharp=1.0, mat="gloss")
            _catch(sc, ep, F.d(x * 0.6, 0.8, 0.2), 0.18 * s)
            sc.capsule(F(x * 0.62, 0.55, 0.5), F(x * 0.2, 0.86, 0.36), 0.15 * s, 0.11 * s, FUR_DK,
                       k=0.08 * s)  # brow knotted down toward the snout
            for a in (-0.25, 0.1, 0.4):  # stiff whiskers
                p0 = F(x * 0.35, 1.4, -0.28)
                d = F.d(x * 1.0, 0.25 + a * 0.5, a)
                sc.capsule(p0, p0 + d * 1.25, 0.12, 0.1, FUR_DK, k=0.03)
    # mange: bald, scabbed patches in the coat
    rng = np.random.default_rng(11)
    for i in range(11):
        t = rng.uniform(0.05, 1.0)
        c = S + (Hp - S) * t
        d = unit(up * rng.uniform(0.3, 1.2) + sx * rng.choice([-1, 1]) * rng.uniform(0.4, 1.0) + sd * rng.uniform(-0.3, 0.3))
        q = hit(sc, c + d * 8, -d)
        if q is None:
            continue
        r_ = rng.uniform(0.45, 0.85)
        sc.ellipsoid(q, (r_, r_ * 0.75, 0.12), BALD, axes=perp_frame(d), k=0.12, noise=(0.04, 7, 0), sharp=0.95)
        if i % 3 == 0:
            sc.ellipsoid(q + d * 0.08, (r_ * 0.45, r_ * 0.3, 0.08), SORE, axes=perp_frame(d), k=0.05, sharp=0.97,
                         mat="gloss")
    # hackles: the coat bristling up along the spine in stiff wet spikes, highest over the shoulders
    roots = []  # probe every root first, so no spike lands on the tip of an earlier one
    for i, t in enumerate(np.linspace(-0.05, 0.85, 18)):
        for o in (-0.45, 0.0, 0.45):
            c = S + (Hp - S) * t + sx * (o + 0.12 * ((i % 2) - 0.5))
            roots.append((t, o, hit(sc, c + up * 8, -up)))
    for t, o, q in roots:
            if q is None:
                continue
            ht = 0.62 * (1.0 - 0.6 * abs(t - 0.2))
            sc.capsule(q - up * 0.25, q + up * ht + sd * 0.9 * ht + sx * o * 0.6, 0.24, 0.06, FUR_DK, k=0.1)
    # sewer-wet fur: matted clumps hanging in points along the lower flanks and the belly
    for i, t in enumerate(np.linspace(0.05, 0.95, 11)):
        for x in (-1, 1):
            d = unit(sx * x * 1.0 - up * 0.55)
            c = S + (Hp - S) * t
            q = hit(sc, c + d * 8, -d)
            if q is None:
                continue
            tip = q + d * 0.25 - up * (0.7 + 0.25 * ((i + (x > 0)) % 3)) + sd * 0.35
            sc.capsule(q - d * 0.2, tip, 0.3, 0.06, FUR_DK, k=0.12)
    # ropes of drool strung between the jaws, and a drip off the chin
    for x in (-1, 1):
        a0, a1 = F(x * 0.24, 1.25, -0.5), hg + jd * 0.95 * s + F.r * x * 0.24 * s + ju * 0.15 * s
        mid = (a0 + a1) / 2 - F.u * 0.12 * s + F.f * 0.08 * s
        sc.chain([a0, mid, a1], [0.13, 0.11, 0.13], DROOL, k=0.06, sharp=0.97)
    chin = hg + jd * 1.2 * s - ju * 0.15 * s
    sc.chain([chin, chin - np.array([0, 0, 0.7]), chin - np.array([0, 0, 1.1])], [0.14, 0.12, 0.17], DROOL, k=0.06,
             sharp=0.97)
    # the naked tail, ringed, curling round on the ground
    tl = catmull([Hp + sd * 2.2 - up * 0.5, Hp + sd * 4.4 - up * 2.2 + sx * 0.3, (0.4, 9.4, 3.55), (-3.0, 9.6, 3.4),
                  (-6.6, 7.6, 3.35), (-8.6, 4.0, 3.3), (-8.4, 0.6, 3.3)], 18)
    tl[:, 2] = np.maximum(tl[:, 2], 3.3)
    limb(sc, tl, np.linspace(0.6, 0.16, 18), SKIN, k=0.2, noise=(0.03, 12, 2))
    return _beast_fig({"head": F(0, 0.4, 0)})


# ---------------------------------------------------------------- crocodile
def crocodile(sc):
    """A big crocodile hauled out on a mudbank, lunging with its jaws gaping wide: the long low body swung in an
    S-bend, the left forefoot thrown forward, the head raised and the tail sweeping round behind. Rows of keeled
    scutes down the back become a double crest along the tail."""
    HIDE, SCUTE, BELLY, MOUTH_, TEETH_, EYE = "#4e5a34", "#363f24", "#b5aa7c", "#d8c49a", "#ece4cf", "#c8b030"
    CLAW, WATER = "#2a241c", "#2e3a2e"
    std_material(sc); sc.material("satin", HIDE, SCUTE, BELLY); sc.material("gloss", WATER)
    sc.texture((0.04, 8.0, 0), HIDE, SCUTE)
    base(sc, ground="#5e5240", radius=17, rock="#7a6e5a", rocks=[(10.5, -8.5, 1.8, 1.4, 0.8)],
         tufts=[(9, 2, 7, 2.2), (-3, -11, 6, 1.8)], grass="#5f7034")
    with sc.part("base"):  # a muddy pool behind
        sc.ellipsoid((5.5, 9.5, 3.02), (6.5, 4.8, 0.24), WATER, k=0.3, sharp=0.9)
    n = 30
    ctrl = [(-1.5, -6.0), (1.8, -1.0), (2.6, 4.5), (0.2, 9.5), (-6.0, 13.5), (-12.0, 11.5), (-14.0, 5.5),
            (-12.5, 0.5)]
    sp2 = bez([(x, y, 0) for x, y in ctrl], n)
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp2, axis=0), axis=1))])
    u = ln / ln[-1]
    w = np.interp(u, [0, 0.08, 0.3, 0.45, 0.6, 0.8, 1.0], [2.3, 3.2, 3.8, 3.3, 2.3, 1.3, 0.35])
    h = np.interp(u, [0, 0.08, 0.3, 0.45, 0.6, 0.8, 1.0], [1.7, 2.0, 2.2, 2.05, 1.8, 1.25, 0.45])
    clr = np.interp(u, [0, 0.1, 0.5, 0.75, 1.0], [1.4, 0.8, 0.7, 0.25, 0.1])
    sp = sp2.copy()
    sp[:, 2] = 3.0 + h + clr
    tang = [unit(sp[min(i + 1, n - 1)] - sp[max(i - 1, 0)]) for i in range(n)]
    side = [unit(np.cross(t, (0, 0, 1))) for t in tang]  # toward the croc's left
    for i in range(n):
        sc.ellipsoid(sp[i], (w[i], 1.45, h[i]), HIDE, axes=(side[i], tang[i]), k=0.7)
    for i in range(1, 20):  # pale belly
        sc.ellipsoid(sp[i] - np.array([0, 0, h[i] * 0.42]), (w[i] * 0.86, 1.3, h[i] * 0.6), BELLY,
                     axes=(side[i], tang[i]), k=0.6, sharp=0.6)
    # keeled scutes: rows down the back, a double crest down the tail that merges into one
    for i in range(2, n - 1):
        if u[i] < 0.56:
            offs = (-0.62, -0.3, 0.0, 0.3, 0.62) if u[i] > 0.12 else (-0.3, 0.3)
            for o in offs:
                q = hit(sc, sp[i] + side[i] * o * w[i] + np.array([0, 0, 8]), (0, 0, -1))
                if q is None:
                    continue
                big = 1.0 if abs(o) > 0.5 or o == 0 else 0.85
                sc.ellipsoid(q, (0.42 * big, 0.55, 0.22), SCUTE, axes=(side[i], tang[i]), k=0.06, sharp=0.95)
                sc.capsule(q + tang[i] * 0.35, q - tang[i] * 0.35 + np.array([0, 0, 0.22 * big]), 0.14, 0.1, SCUTE,
                           k=0.05)
        else:
            offs = (-0.35, 0.35) if u[i] < 0.8 else (0.0,)
            for o in offs:
                q = hit(sc, sp[i] + side[i] * o * w[i] + np.array([0, 0, 8]), (0, 0, -1))
                if q is None:
                    continue
                hh = 0.6 * (1.15 - u[i])
                sc.ellipsoid(q + np.array([0, 0, hh * 0.4]), (0.6, hh + 0.12, 0.17), SCUTE, axes=(tang[i], (0, 0, 1)),
                             k=0.06, sharp=0.95)
    # sprawled legs: shoulders and hips
    ish, ihp = int(np.searchsorted(u, 0.14)), int(np.searchsorted(u, 0.47))
    for idx, front in ((ish, True), (ihp, False)):
        c, t, s_ = sp[idx], tang[idx], side[idx]
        for x in (-1, 1):
            r = 0.85 if front else 1.05
            fwd = (2.6 if x > 0 else -0.4) if front else (-0.6 if x > 0 else 1.4)
            sh = c + s_ * x * w[idx] * 0.6 - np.array([0, 0, 0.5])
            fc = c + s_ * x * (w[idx] + 2.8) - t * fwd
            fc[2] = 3.45
            el = (sh + fc) / 2 + s_ * x * 1.1 + np.array([0, 0, 1.6])
            limb(sc, [sh, el, fc + np.array([0, 0, 0.3])], [r * 1.35, r, r * 0.75], HIDE, k=0.4)
            sc.ellipsoid(fc, (r * 0.95, r * 1.05, 0.4), HIDE, axes=(s_, t), k=0.3)
            toes(sc, fc, -t + s_ * x * 0.5, 5 if front else 4, 0.95, 1.3 * r, 0.24, HIDE, CLAW, claw_len=0.5)
    # the head: skull and upper jaw thrown up, lower jaw down, a forest of teeth
    hd = unit(np.array([*(sp[0] - sp[2])[:2], 0.0]))
    hd = unit(_rot_z(hd, (0, 0, 0), -0.25))  # swung toward the viewer
    H0 = sp[0] + hd * 0.4 + np.array([0, 0, -0.5])
    sc.capsule(sp[0], H0 + np.array([0, 0, 0.6]), 2.0, 1.8, HIDE, k=0.6)
    up_ = np.array([0, 0, 1.0])
    a, b = 0.45, 0.12
    U = Frame(H0, hd * np.cos(a) + up_ * np.sin(a), -hd * np.sin(a) + up_ * np.cos(a), 1.0)
    Lw = Frame(H0, hd * np.cos(b) - up_ * np.sin(b), hd * np.sin(b) + up_ * np.cos(b), 1.0)
    with sc.dense(1.3):
        sc.ellipsoid(U(0, 0.9, 0.75), (2.1, 1.9, 1.15), HIDE, axes=(U.r, U.f), k=0.5)  # skull
        for t in np.linspace(0, 1, 9):  # long flat snout
            y = 1.8 + 6.6 * t
            sc.ellipsoid(U(0, y, 0.55 - 0.15 * t), (1.75 - 0.8 * t, 0.85, 0.72 - 0.25 * t), HIDE, axes=(U.r, U.f),
                         k=0.5)
            sc.ellipsoid(U(0, y, 0.0 - 0.1 * t), ((1.75 - 0.8 * t) * 0.72, 0.85, 0.16), MOUTH_, axes=(U.r, U.f),
                         k=0.2, sharp=0.9)  # pale roof of the mouth
        sc.ellipsoid(U(0, 8.55, 0.4), (1.1, 0.75, 0.6), HIDE, axes=(U.r, U.f), k=0.4)  # bulbous tip
        sc.ellipsoid(U(0, 8.6, 0.95), (0.55, 0.45, 0.3), HIDE, axes=(U.r, U.f), k=0.3)  # nostril knob
        for x in (-1, 1):
            sc.sphere(U(x * 0.2, 8.7, 1.2), 0.14, None, op="s", k=0.04)
        for t in np.linspace(0, 1, 7):  # lower jaw
            y = 0.4 + 7.8 * t
            sc.ellipsoid(Lw(0, y, -0.55), (1.8 - 0.85 * t, 0.85, 0.55 - 0.15 * t), HIDE, axes=(Lw.r, Lw.f), k=0.45)
            sc.ellipsoid(Lw(0, y, -0.12), ((1.8 - 0.85 * t) * 0.72, 0.85, 0.14), MOUTH_, axes=(Lw.r, Lw.f), k=0.2,
                         sharp=0.9)  # tongue and floor
        sc.ellipsoid(Lw(0, 8.4, -0.5), (0.95, 0.6, 0.45), HIDE, axes=(Lw.r, Lw.f), k=0.35)
        for i, t in enumerate(np.linspace(0.08, 1.0, 10)):
            big = 1.45 if i in (3, 8) else 1.0
            for x in (-1, 1):
                wu = 1.75 - 0.8 * t if t < 0.97 else 1.05
                p = U(x * (wu - 0.22), 1.8 + 6.6 * t, 0.55 - 0.15 * t - (0.72 - 0.25 * t) * 0.6)
                tooth(sc, p, U.d(x * 0.15, 0.1, -1), 0.5 * big, 0.14 * min(big, 1.2), TEETH_)
                wl = 1.8 - 0.85 * t
                p = Lw(x * (wl - 0.25), 0.4 + 7.8 * t, -0.55 + (0.55 - 0.15 * t) * 0.55)
                tooth(sc, p, Lw.d(x * 0.15, 0.1, 1), 0.45 * (1.3 if i in (0, 3) else 1.0), 0.13, TEETH_)
        for x in (-1, 1):  # raised eyes on top of the skull
            sc.sphere(U(x * 0.85, 1.1, 1.75), 0.6, HIDE, k=0.3)
            sc.capsule(U(x * 0.6, 1.7, 2.15), U(x * 1.15, 0.7, 2.0), 0.18, 0.12, SCUTE, k=0.1)  # bony lid
            ep = U(x * 0.98, 1.45, 1.85)
            socket_eye(sc, ep, 0.32, EYE, out=U.d(x * 0.7, 0.6, 0.5), mat="gloss")
            q = sc.surface(ep + U.d(x * 0.7, 0.6, 0.5) * 3, -U.d(x * 0.7, 0.6, 0.5))
            if q is not None:
                with sc.detail(0.04):
                    for dz in np.linspace(-0.16, 0.16, 5):
                        sc.point(q + U.u * dz, "#100c08", mat="gloss")
    return _beast_fig({"head": U(0, 3.0, 1.0)})


# ---------------------------------------------------------------- giant snake
def giant_snake(sc):
    """A huge constrictor coiled on itself, a loop thrown over the coil, the neck drawn back in a tight S and the
    head reared to strike: jaws gaping wide on rows of hooked teeth, tongue flicking. Dark saddles down the back,
    a pale banded belly up the raised neck."""
    SKIN, BLOTCH, BELLY, MOUTH_, TEETH_, EYE, TONGUE = "#7d6c3c", "#3a2e1a", "#d4c898", "#c87a78", "#ece4cf", \
        "#d09a2a", "#2a1a1e"
    std_material(sc); sc.material("satin", SKIN, BLOTCH, BELLY)
    sc.texture((0.025, 10.0, 0), SKIN, BLOTCH)
    base(sc, ground="#5a5240", radius=13.5, rock="#6c6658", rocks=[(-10, -8, 1.8, 1.4, 0.8), (10.5, -7, 1.2, 1.0, 0.5)],
         tufts=[(-6, -10.5, 5, 1.3)], grass="#5a6a34")
    R0 = 1.9
    a_end = 3.25 * np.pi
    th0 = np.pi / 2 - a_end - 0.25
    pts, rad = [], []
    for a in np.linspace(0, a_end, 66):
        r = min(R0, 0.3 + (R0 - 0.3) * a / np.pi)
        if a <= 2.15 * np.pi:  # flat spiral on the ground, tail tip outermost
            rho, z = 10.4 - 2.0 * a / np.pi, 3.0 + r * 0.92
        else:  # a loop thrown back over the coil
            t = (a - 2.15 * np.pi) / (a_end - 2.15 * np.pi)
            sm = t * t * (3 - 2 * t)
            rho, z = 6.1 + 1.7 * sm, 3.0 + R0 * 0.92 + (2 * R0 * 0.82) * sm
        th = th0 + a
        pts.append(np.array([rho * np.cos(th), rho * np.sin(th), z]))
        rad.append(r)
    E = pts[-1]
    neck_ctrl = [pts[-3], E, E + np.array([-0.4, -0.6, 3.2]), np.array([-0.6, 5.2, 13.5]),
                 np.array([0.0, 2.6, 17.4]), np.array([0.6, -0.8, 18.0]), np.array([0.9, -2.6, 16.6]),
                 np.array([1.2, -4.4, 17.0])]
    neck = catmull(neck_ctrl, 22)[4:]  # samples past E (the first three lead up to it)
    pts = pts + list(neck)
    rad = rad + list(np.interp(np.arange(len(neck)), [0, 8, len(neck) - 1], [R0, 1.65, 1.25]))
    pts, rad = np.array(pts), np.array(rad)
    limb(sc, pts, rad, SKIN, k=0.5)
    N = len(pts)
    tang = [unit(pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]) for i in range(N)]
    nc = 66  # first neck index
    dors = []
    for i in range(N):
        if i < nc:
            dors.append(np.array([0, 0, 1.0]))
        else:  # the neck curls in the y-z plane: its back faces away from the curl, or up where it runs along x
            d = np.cross(tang[i], (1, 0, 0))
            if np.linalg.norm(d) < 0.5:
                d = d + np.array([0, 0, 1.0]) * (0.5 - np.linalg.norm(d))
            d = d - tang[i] * tang[i].dot(d)
            dors.append(unit(d))
    for j, i in enumerate(range(4, N - 3, 4)):  # broad dark saddles across the back, flush with the scales
        q = hit(sc, pts[i] + dors[i] * 8, -dors[i])  # the real radius: smooth union swells the chain
        dq = np.linalg.norm(q - pts[i]) if q is not None else 9.0
        ra = (dq if dq < rad[i] * 1.3 else rad[i] * 1.12) + 0.05  # a hit on another coil doesn't count
        side = unit(np.cross(tang[i], dors[i]))
        ln_ = 1.25 if j % 2 else 0.95
        sc.ellipsoid(pts[i], (ra, ln_, ra), BLOTCH, axes=(side, tang[i]), k=0.15, sharp=0.9,
                     clip=(-dors[i], pts[i] - dors[i] * ra * 0.3), clipk=0.1)
        if i + 2 < N - 2:  # and a smaller blotch low on alternate flanks between them
            k_ = i + 2
            sd_ = unit(np.cross(tang[k_], dors[k_])) * (1 if j % 2 else -1)
            q = hit(sc, pts[k_] + sd_ * 8, -sd_)
            dq = np.linalg.norm(q - pts[k_]) if q is not None else 9.0
            rb = (dq if dq < rad[k_] * 1.3 else rad[k_] * 1.12) + 0.05
            sc.ellipsoid(pts[k_], (rb, 0.55, rb), BLOTCH, axes=(sd_, tang[k_]), k=0.15, sharp=0.9,
                         clip=(-sd_, pts[k_] + sd_ * rb * 0.55), clipk=0.1)
    for i in range(nc - 2, N - 1):  # pale belly scutes up the raised neck
        side = unit(np.cross(tang[i], dors[i]))
        sc.ellipsoid(pts[i] - dors[i] * rad[i] * 0.62, (rad[i] * 0.62, 0.34, rad[i] * 0.42), BELLY,
                     axes=(side, tang[i]), k=0.25, sharp=0.95)
    # the head, reared and gaping
    hf = unit((0.3, -1.0, -0.12))
    hb = pts[-1]
    upv = np.array([0, 0, 1.0])
    a, b = 0.5, 0.85
    F = Frame(hb, hf, upv, 1.0)
    U = Frame(F(0, 0.2, 0.1), F.f * np.cos(a) + F.u * np.sin(a), -F.f * np.sin(a) + F.u * np.cos(a), 1.0)
    Lw = Frame(F(0, 0.2, -0.2), F.f * np.cos(b) - F.u * np.sin(b), F.f * np.sin(b) + F.u * np.cos(b), 1.0)
    with sc.dense(1.5), sc.scaled(1.25, pivot=hb):
        sc.ellipsoid(U(0, 0.9, 0.35), (1.45, 1.7, 0.85), SKIN, axes=(U.r, U.f), k=0.4)  # broad back of the head
        sc.ellipsoid(U(0, 2.7, 0.25), (1.0, 1.4, 0.62), SKIN, axes=(U.r, U.f), k=0.4)  # snout
        sc.ellipsoid(U(0, 1.9, -0.25), (1.05, 1.9, 0.14), MOUTH_, axes=(U.r, U.f), k=0.15, sharp=0.9)  # palate
        sc.ellipsoid(U(0, 1.7, 0.95), (0.35, 1.5, 0.12), BLOTCH, axes=(U.r, U.f), k=0.1, sharp=0.9)  # crown stripe
        for x in (-1, 1):
            sc.capsule(U(x * 0.65, 1.0, 0.95), U(x * 0.85, 2.1, 0.75), 0.24, 0.16, SKIN, k=0.12)  # brow scale
            sc.sphere(U(x * 0.25, 3.95, 0.35), 0.1, None, op="s", k=0.03)  # nostrils
            ep = U(x * 1.0, 1.9, 0.5)
            out = U.d(x, 0.35, 0.25)
            sc.sphere(ep, 0.36, EYE, k=0.05, sharp=1.0, mat="gloss")
            q = sc.surface(ep + out * 3, -out)
            if q is not None:
                with sc.detail(0.04):
                    for dz in np.linspace(-0.22, 0.22, 7):
                        sc.point(q + U.u * dz, "#0c0a08", mat="gloss")
            _catch(sc, ep, out, 0.36)
            for t in np.linspace(0, 1, 6):  # hooked teeth, upper and palatine rows
                p = U(x * (0.88 - 0.35 * t), 0.9 + 2.9 * t, -0.2)
                tooth(sc, p, U.d(0, -0.45, -1), 0.42 - 0.12 * t, 0.12, TEETH_)
                p = U(x * (0.42 - 0.15 * t), 1.0 + 2.2 * t, -0.25)
                tooth(sc, p, U.d(0, -0.45, -1), 0.3, 0.1, TEETH_)
            sc.capsule(Lw(x * 1.0, 0.0, 0.0), Lw(x * 0.35, 3.8, -0.05), 0.34, 0.22, SKIN, k=0.15)  # jaw rami
            for t in np.linspace(0.15, 1, 5):
                p = Lw(x * (1.0 - 0.6 * t), 0.2 + 3.4 * t, 0.15)
                tooth(sc, p, Lw.d(0, -0.4, 1), 0.36 - 0.1 * t, 0.11, TEETH_)
        sc.capsule(Lw(-0.35, 3.75, -0.05), Lw(0.35, 3.75, -0.05), 0.22, None, SKIN, k=0.12)  # chin
        sc.ellipsoid(Lw(0, 1.9, 0.0), (0.85, 1.9, 0.16), MOUTH_, axes=(Lw.r, Lw.f), k=0.15, sharp=0.9)  # floor
        sc.capsule(Lw(0, 0.6, -0.4), hb - hf * 0.6 - upv * 0.3, 1.2, 1.3, SKIN, k=0.5)  # throat
        sc.capsule(Lw(0, 1.2, 0.15), Lw(0, 1.6, 0.25), 0.18, 0.14, MOUTH_, k=0.05)  # glottis
        t0, t1 = Lw(0, 1.8, 0.2), Lw(0, 4.6, 0.75)  # forked tongue flicking out
        sc.chain([t0, (t0 + t1) / 2 + Lw.u * 0.2, t1], [0.16, 0.14, 0.12], TONGUE, k=0.06, mat="gloss")
        for x in (-1, 1):
            sc.capsule(t1, t1 + Lw.d(x * 0.5, 1, 0.25) * 0.85, 0.12, 0.1, TONGUE, k=0.03, mat="gloss")
    return _beast_fig({"head": hb + (U(0, 1.6, 0.3) - hb) * 1.25})


# ---------------------------------------------------------------- giant scorpion
def giant_scorpion(sc):
    """A giant scorpion braced on eight legs, both pincers raised and open (the right higher, as if about to snap),
    the segmented tail arched high over its back with the stinger poised forward, a bead of venom at its point."""
    CHITIN, SEAM, LEG, CLAW_T, STING, VENOM, EYE = "#5a3220", "#2a1810", "#6a3c26", "#2a1a12", "#1a1210", "#a8d84a", \
        "#0c0a0a"
    std_material(sc); sc.material("gloss", CHITIN, LEG, CLAW_T, STING, VENOM); sc.material("satin", SEAM)
    base(sc, ground="#b09468", radius=14, rock="#8c7a5e", rocks=[(-10, 8, 2.2, 1.8, 1.0), (10, 9, 1.6, 1.3, 0.6),
                                                                 (11, -6, 1.2, 1.0, 0.5)])
    sc.capsule((-7.5, -9.0, 3.25), (-4.5, -10.5, 3.3), 0.3, 0.25, "#d8cfbc", k=0.05)  # sun-bleached bone
    zb = 6.0
    sc.ellipsoid((0, 3.0, zb - 0.2), (2.7, 5.0, 1.15), SEAM, k=0.3)  # soft body under the plates
    sc.ellipsoid((0, -3.4, zb + 0.4), (2.9, 3.0, 1.3), CHITIN, k=0.2)  # carapace
    sc.capsule((0, -5.6, zb + 1.3), (0, -1.2, zb + 1.5), 0.25, None, SEAM, k=0.15)  # median groove ridge
    for i in range(7):  # overlapping back plates
        y = -0.6 + i * 1.25
        wi = [2.9, 3.1, 3.25, 3.3, 3.2, 2.9, 2.2][i]
        sc.ellipsoid((0, y, zb + 0.15 + 0.08 * np.sin(i * 0.5)), (wi, 0.85, 1.35 - 0.05 * i), CHITIN, k=0.05,
                     sharp=0.97)
        sc.capsule((-0.25, y - 0.4, zb + 1.45 - 0.05 * i), (0.25, y - 0.4, zb + 1.45 - 0.05 * i), 0.16, None,
                   CHITIN, k=0.05)
    for x in (-1, 1):  # eyes: a pair on the crown, clusters at the front corners
        sc.sphere((x * 0.35, -3.8, zb + 1.65), 0.28, EYE, k=0.06, sharp=1.0, mat="gloss")
        for j in range(3):
            sc.sphere((x * (1.5 + 0.25 * j), -5.75 + 0.3 * j, zb + 1.0), 0.17, EYE, k=0.04, sharp=1.0, mat="gloss")
        sc.chain([(x * 0.5, -6.0, zb + 0.2), (x * 0.55, -6.9, zb + 0.1), (x * 0.4, -7.3, zb - 0.25)],
                 [0.35, 0.28, 0.12], CHITIN, k=0.08)  # chelicerae
    # walking legs, splayed
    for x in (-1, 1):
        for j, (yr, ang) in enumerate(((-4.2, -42), (-3.0, -12), (-1.8, 18), (-0.6, 46))):
            an = np.radians(ang + (5 if x > 0 else -3) * (j % 2))
            d = np.array([x * np.cos(an), np.sin(an), 0])
            root = np.array([x * 2.2, yr, zb - 0.3])
            kn = root + d * 3.0 + np.array([0, 0, 3.2 - 0.2 * j])
            ak = root + d * 5.9 + np.array([0, 0, 1.4])
            ft = root + d * 7.4
            ft[2] = 3.05
            sc.chain([root, kn, ak, ft], [0.75, 0.62, 0.45, 0.22], LEG, k=0.1)
            for p, r in ((kn, 0.68), (ak, 0.5)):
                sc.sphere(p, r, CHITIN, k=0.1)
    # pincers raised and open
    for x in (-1, 1):
        hi = 1.8 if x < 0 else 0.0
        root = np.array([x * 1.9, -5.6, zb + 0.2])
        fem = np.array([x * 4.6, -6.9, zb + 2.3 + hi * 0.5])
        pat = np.array([x * 5.6, -9.4, zb + 4.4 + hi])
        hand = pat + np.array([x * 0.3, -2.6, 0.6 + hi * 0.2])
        sc.chain([root, fem, pat], [0.85, 0.8, 0.8], CHITIN, k=0.15)
        sc.sphere(fem, 0.9, CHITIN, k=0.1)
        sc.sphere(pat, 0.9, CHITIN, k=0.1)
        dn = unit(hand - pat + np.array([0, 0, 0.0]))
        sv = unit(np.cross(dn, (0, 0, 1)))
        uv = np.cross(sv, dn)
        sc.capsule(pat, hand, 0.8, 1.3, CHITIN, k=0.25)
        sc.ellipsoid(hand, (2.0, 2.7, 1.65), CHITIN, axes=(sv, dn), k=0.3)  # the swollen hand
        sc.capsule(hand + uv * 1.45 - dn * 1.4, hand + uv * 1.3 + dn * 1.5, 0.18, 0.15, SEAM, k=0.05)  # keel
        b = hand + dn * 2.2
        op = 0.6 + (0.2 if x < 0 else 0.0)
        fx = unit(dn * np.cos(0.15) - uv * np.sin(0.15))
        mv = unit(dn * np.cos(op) + uv * np.sin(op))
        sc.chain([b - uv * 0.4, b - uv * 0.4 + fx * 1.9, b - uv * 0.15 + fx * 3.5 + uv * 0.45],
                 [0.85, 0.58, 0.16], CLAW_T, k=0.12)  # fixed finger
        sc.chain([b + uv * 0.45, b + uv * 0.45 + mv * 1.9, b + uv * 0.45 + mv * 3.3 - uv * 0.6 + dn * 0.25],
                 [0.75, 0.5, 0.15], CLAW_T, k=0.12)  # moving finger, opened
        for t in np.linspace(0.2, 0.85, 5):  # serrations
            p = b - uv * 0.4 + fx * 3.2 * t
            sc.capsule(p, p + uv * (0.62 - 0.3 * t), 0.13, 0.08, CLAW_T, k=0.03)
    # the tail, five segments arched over the back
    tp = bez([(0, 8.1, zb + 0.3), (0, 12.2, zb + 2.0), (0, 12.6, zb + 10.0), (0, 6.5, zb + 14.0), (0, 1.0, zb + 12.6),
              (0, -1.2, zb + 9.8)], 7)
    tr = [1.5, 1.4, 1.3, 1.25, 1.2, 1.25]
    for i in range(6):
        a_, b_ = tp[i], tp[i + 1]
        d = unit(b_ - a_)
        L_ = np.linalg.norm(b_ - a_)
        sv = unit(np.cross(d, (1, 0, 0)))
        sc.capsule(a_, b_, tr[i] * 0.68, tr[min(i + 1, 5)] * 0.68, SEAM, k=0.1)
        if i < 5:
            sc.ellipsoid((a_ + b_) / 2 + d * 0.1, (tr[i], L_ * 0.57, tr[i] * 0.85), CHITIN, axes=((1, 0, 0), d), k=0.06,
                         sharp=0.97)
            for x in (-1, 1):  # keels
                sc.capsule((a_ + b_) / 2 - d * L_ * 0.35 + np.array([x * tr[i] * 0.45, 0, 0]) - sv * tr[i] * 0.72,
                           (a_ + b_) / 2 + d * L_ * 0.35 + np.array([x * tr[i] * 0.45, 0, 0]) - sv * tr[i] * 0.72,
                           0.14, None, CHITIN, k=0.05)
    end = tp[-1]
    d = unit(tp[-1] - tp[-2])
    ves = end + d * 1.0
    sc.ellipsoid(ves, (1.25, 1.7, 1.15), CHITIN, axes=((1, 0, 0), d), k=0.2)  # venom bulb
    fw = np.array([0, -1.0, 0.0])
    sting = [ves + d * 1.2, ves + d * 1.9 + fw * 0.8, ves + d * 2.0 + fw * 2.0 + np.array([0, 0, 0.5]),
             ves + d * 1.6 + fw * 3.0 + np.array([0, 0, 1.0])]
    sc.chain(sting, [0.6, 0.42, 0.24, 0.1], STING, k=0.1)
    tipd = unit(sting[-1] - sting[-2])
    sc.sphere(sting[-1] + tipd * 0.12 + np.array([0, 0, -0.18]), 0.24, VENOM, k=0.08, sharp=1.0)
    return _beast_fig({"head": np.array([0, -4.0, zb + 1.0])})


# ---------------------------------------------------------------- owl bear
def _feathers(sc, centre, dirs, colours, size=(0.75, 1.15), seed=0):
    """Shingled feathers: one flat, down-pointing vane on the surface hit from each direction around centre, laid
    in order so later rows overlap earlier ones."""
    centre = np.asarray(centre, float)
    for i, d in enumerate(dirs):
        d = unit(d)
        q = hit(sc, centre + d * 12, -d)
        if q is None:
            continue
        v = np.array([0, 0, -1.0]) - d * (-d[2])
        if np.linalg.norm(v) < 0.2:
            v = perp_frame(d)[0]
        v = unit(v)
        uu = np.cross(v, d)
        sc.ellipsoid(q + d * 0.05 + v * size[1] * 0.45, (size[0], size[1], 0.2), colours[i % len(colours)],
                     axes=(uu, v), k=0.08, sharp=0.95, noise=(0.03, 10, 1))


def owl_bear(sc):
    """The owl bear rearing up to roar: a bear's body on its hind legs, one hind foot up on a rock, the torso
    twisted toward the viewer and leaning in, the left forepaw raised high and the right swiping low. Its head is an
    owl's: a feathered dome with a pale split facial disc ringed in dark ruff, huge round amber eyes under a scowling
    feathered brow, tufted feather 'horns' and a heavy hooked beak gaping open. Barred feathers shingle the neck,
    shoulders and upper arms and fade into the fur."""
    FUR, FUR_LT, FEATH, FEATH_DK, FACE, RIM = "#4e3a2a", "#6e5640", "#8a7052", "#5e4a34", "#d6c6a2", "#33261a"
    BEAK, CLAW_, EYE, PUPIL, MOUTH_ = "#3a3632", "#ddd4bf", "#e0861a", "#0c0a08", "#5a1a1e"
    std_material(sc); sc.material("matte", FUR, FUR_LT, FEATH, FEATH_DK, FACE, RIM)
    sc.material("satin", CLAW_); sc.material("gloss", BEAK)
    sc.texture((0.03, 10.0, 1), FUR, FUR_LT)
    base(sc, ground="#55503e", radius=14, rock="#77705f", rocks=[(3.6, -1.0, 2.6, 2.4, 1.7), (-10, 7, 1.8, 1.4, 0.8)],
         tufts=[(-9, -6, 6, 1.4), (9, 8, 5, 1.2)], grass="#56663a")
    # hind legs: the right planted, the left up on the rock
    for x, sh, kn, an, fc in ((-1, (-2.4, 1.8, 12.5), (-3.0, -0.8, 8.0), (-2.7, 2.4, 4.6), (-2.7, 1.4, 3.7)),
                              (1, (2.4, 1.6, 12.8), (3.5, -2.4, 10.0), (3.7, 0.0, 6.6), (4.0, -0.9, 5.4))):
        sh, kn, an, fc = (np.array(p, float) for p in (sh, kn, an, fc))
        sc.ellipsoid((x * 2.3, 1.4, 11.2), (2.3, 2.7, 3.5), FUR, k=0.7)
        limb(sc, [sh, kn, an], [2.15, 1.65, 1.25], FUR, k=0.5)
        sc.ellipsoid(fc, (1.35, 2.05, 0.8), FUR, k=0.5)
        for a in np.linspace(-0.35, 0.35, 5):
            d = unit((np.sin(a) + x * 0.1, -1, 0))
            claw(sc, fc + d * 1.85 + (0, 0, 0.2), d, 0.9, 0.22, CLAW_, curl=0.5)
    sc.ellipsoid((0, 1.8, 13.4), (3.7, 3.3, 3.6), FUR, k=0.9)  # belly and hips
    TW, LN, PV = 0.38, 0.16, np.array([0, 1.6, 13.0])
    with sc.rotated((0, 0, 1), TW, pivot=PV), sc.rotated((1, 0, 0), LN, pivot=PV):
        # torso, then a thick feathered neck
        sc.ellipsoid((0.0, 0.9, 17.3), (4.0, 3.5, 4.2), FUR_LT, k=1.0)
        sc.ellipsoid((0.0, -0.2, 21.4), (4.5, 3.8, 4.2), FUR, k=1.0)
        sc.ellipsoid((0.0, 1.8, 24.2), (3.5, 2.9, 2.7), FUR, k=0.9)  # hump
        sc.capsule((0.0, -0.6, 23.4), (0.3, -2.4, 26.0), 2.8, 2.4, FEATH, k=0.8)
        # arms: the left raised high, the right swiping low and forward
        arms = {1: ((3.8, 0.0, 23.2), (6.4, -0.8, 25.4), (6.6, -2.8, 28.6)),
                -1: ((-3.6, 0.2, 22.6), (-6.0, -1.8, 20.6), (-5.0, -5.6, 19.4))}
        for x, (sh, el, wr) in arms.items():
            sh, el, wr = (np.array(p, float) for p in (sh, el, wr))
            limb(sc, [sh, el, wr], [1.95, 1.45, 1.2], FUR, k=0.5)
            ad = unit(wr - el)
            pc = wr + ad * 0.75
            sd_ = unit(np.cross(ad, (0, 1, 0)) if abs(ad[1]) < 0.9 else np.cross(ad, (0, 0, 1)))
            sc.ellipsoid(pc, (1.3, 1.35, 0.9), FUR, axes=(sd_, ad), k=0.4)
            fwd = unit(np.cross(sd_, ad)) * (1 if np.cross(sd_, ad)[1] < 0 else -1)  # palm side, toward the foe
            for a in np.linspace(-0.55, 0.55, 5):  # long hooked claws
                p = pc + ad * 1.0 + sd_ * np.sin(a) * 1.05
                d = unit(ad + fwd * 0.5 + sd_ * a * 0.3)
                sc.chain([p, p + d * 1.1, p + d * 1.9 + fwd * 0.6], [0.24, 0.15, 0.06], CLAW_, k=0.04, sharp=1.0,
                         mat="satin")
        # the owl's head, thrown up to screech
        F = Frame((0.5, -3.6, 27.6), (0.15, -0.85, 0.42), (0, 0.3, 1), 2.0)
        s = F.s
        with sc.dense(1.6):
            sc.ellipsoid(F(0, -0.1, 0.05), (1.18 * s, 1.0 * s, 1.08 * s), FEATH, axes=(F.r, F.f), k=0.3 * s)
            for x in (-1, 1):  # facial disc: two pale, shallow dishes split by a feathered ridge, ringed in dark ruff
                dc = F(x * 0.45, 0.55, 0.1)
                sc.ellipsoid(dc, (0.62 * s, 0.6 * s, 0.22 * s), FACE, axes=(F.r, F.u), k=0.15 * s, sharp=0.95)
                sc.torus(dc + F.f * 0.05 * s, F.d(x * 0.25, 1, 0), 0.62 * s, 0.12 * s, colour=RIM, k=0.06 * s,
                         sharp=0.95)
                ep = F(x * 0.45, 0.62, 0.1)  # deep-set, smaller eyes, hooded by a heavy slanted lid: a predator's
                with sc.detail(0.05):    # glare instead of a cartoon stare
                    sc.sphere(ep, 0.24 * s, EYE, k=0.03, sharp=1.0, mat="gloss")
                    sc.ellipsoid(F(x * 0.45, 0.8, 0.08), (0.1 * s, 0.1 * s, 0.1 * s), PUPIL, k=0.02, sharp=1.0,
                                 mat="gloss")
                    lid = F(x * 0.45, 0.72, 0.3)
                    sc.ellipsoid(lid, (0.34 * s, 0.26 * s, 0.13 * s), FEATH_DK, axes=(F.d(1, 0, x * 0.4), F.f),
                                 k=0.04 * s, sharp=0.97)  # upper lid, low at the inner corner
                _catch(sc, ep + F.u * -0.03 * s, F.d(x * 0.1, 1, -0.05), 0.24 * s)
                sc.capsule(F(x * 0.1, 0.9, 0.42), F(x * 0.95, 0.55, 0.85), 0.2 * s, 0.13 * s, FEATH_DK, k=0.08 * s,
                           noise=(0.03, 10, 1))  # scowling brow, pulled down over the eye
                sc.chain([F(x * 0.55, 0.1, 0.85), F(x * 0.95, -0.15, 1.55), F(x * 1.1, -0.55, 2.05)],
                         [0.3 * s, 0.18 * s, 0.06 * s], FEATH_DK, k=0.1 * s, noise=(0.03, 10, 1))  # feather horns
            sc.capsule(F(0, 0.72, 0.75), F(0, 0.82, -0.1), 0.15 * s, 0.1 * s, FEATH, k=0.08 * s)  # ridge
            # hooked beak, gaping on a dark throat
            sc.ellipsoid(F(0, 0.78, -0.62), (0.26 * s, 0.25 * s, 0.24 * s), MOUTH_, axes=(F.r, F.f), k=0.08 * s)
            sc.ellipsoid(F(0, 0.82, 0.05), (0.32 * s, 0.32 * s, 0.34 * s), BEAK, axes=(F.r, F.f), k=0.1 * s,
                         mat="gloss")
            sc.chain([F(0, 0.95, 0.1), F(0, 1.32, -0.08), F(0, 1.48, -0.42), F(0, 1.36, -0.75)],
                     [0.3 * s, 0.22 * s, 0.12 * s, 0.05 * s], BEAK, k=0.06 * s, sharp=1.0, mat="gloss")
            sc.chain([F(0, 0.62, -0.5), F(0, 0.98, -0.98), F(0, 1.12, -1.18)], [0.25 * s, 0.16 * s, 0.06 * s], BEAK,
                     k=0.05 * s, sharp=1.0, mat="gloss")  # lower mandible
        # giant owl wings from the shoulder blades, half raised and spread to loom over the foe: broad, round-tipped,
        # barred with dark bands; the left held higher than the right
        from saints import feather_wing
        with sc.tag("feathers"):
            for x, out, up, span in ((1, (1, 0.75, 0.55), (0, 0.45, 1), 17.0), (-1, (-1, 0.85, 0.3), (0, 0.5, 1), 15.5)):
                root = np.array([x * 2.3, 3.0, 23.6])
                sc.ellipsoid(root + (0, -0.4, 0), (2.0, 1.8, 2.2), FEATH, k=0.9)  # wing root muscle on the back
                feather_wing(sc, root, out, up, span, FEATH, tip=FEATH_DK, droop=0.05)
                o, u_ = unit(out), unit(up)
                u_ = unit(u_ - o * np.dot(u_, o))
                nb = unit(np.cross(o, u_))
                elbow = root + o * span * 0.42 + u_ * span * 0.25  # the same bone line feather_wing draws
                end = elbow + o * span * 0.55 + u_ * span * 0.05
                for i in range(11):  # dark bars across each flight feather, on both faces
                    t = 0.08 + 0.92 * i / 10
                    b = root + (elbow - root) * (t / 0.45) if t < 0.45 else elbow + (end - elbow) * ((t - 0.45) / 0.55)
                    ln = span * (0.3 + 0.38 * t)
                    fd = unit(-u_ * (1.0 - 0.75 * t) + o * (0.15 + 0.95 * t))
                    wa = unit(np.cross(nb, fd))
                    for f_ in (0.42, 0.7):
                        for sg in (1, -1):
                            q = sc.surface(b + fd * ln * f_ + nb * sg * 3, -nb * sg, reach=5)
                            if q is not None:
                                sc.ellipsoid(q, (0.6, 0.22, 0.08), FEATH_DK, axes=(wa, fd), k=0.03, sharp=0.97)
        # shingled barred feathers: neck ruff, shoulders, upper arms, fading into the fur
        with sc.tag("feathers"):  # bottom rows first, so each higher row overlaps the one below
            for i, z in enumerate((18.8, 20.0, 21.2, 22.4, 23.6, 24.8, 26.0)):
                n_ = 22 if z < 24 else 16
                dirs = [(np.cos(a), np.sin(a), 0.3) for a in np.linspace(0, 2 * np.pi, n_, endpoint=False) + i * 0.15]
                _feathers(sc, (0.0, -0.3, z), dirs, [FEATH, FEATH_DK] if i % 2 else [FEATH], size=(0.55, 0.95))
            for x, (sh, el, wr) in arms.items():  # upper arms
                sh, el = np.array(sh, float), np.array(el, float)
                ad = unit(el - sh)
                o = unit(np.array([x, -0.4, 0.6]) - ad * ad.dot((x, -0.4, 0.6)))
                for t in (0.15, 0.4, 0.65):
                    c = sh + (el - sh) * t
                    for j, a in enumerate(np.linspace(-1.4, 1.4, 5)):
                        d = np.cos(a) * o + np.sin(a) * np.cross(ad, o)
                        _feathers(sc, c, [d], [(FEATH_DK, FEATH)[(j + int(t * 4)) % 2]], size=(0.5, 0.85))
    head = rot_point(rot_point(F(0, 0.5, 0), (1, 0, 0), LN, PV), (0, 0, 1), TW, PV)
    return _beast_fig({"head": head})


# ---------------------------------------------------------------- pack pony
def _pony_body(sc, coat, mane, hoof, D):
    """A stocky pony on the horse rig's plan, its body dropped by D over shorter, thicker legs (walking: near
    forefoot lifted, off hind reaching back). Returns the hoof points."""
    Z = np.array([0, 0, -D])
    for c, r in (((0, 0, 15.6), (3.75, 8.8, 4.0)), ((0, -6.9, 16.4), (3.35, 3.5, 4.0)), ((0, 7.3, 16.9), (3.65, 3.9, 3.85)),
                 ((0, -5.2, 19.2), (1.7, 2.6, 1.45))):
        sc.ellipsoid(np.array(c) + Z, r, coat, k=0.8)
    for x in (-1, 1):
        sc.ellipsoid(np.array((x * 2.3, 7.5, 15.5)) + Z, (1.75, 3.4, 3.4), coat, k=0.7)  # haunches
        sc.ellipsoid(np.array((x * 2.05, -6.6, 15.0)) + Z, (1.5, 2.4, 3.0), coat, k=0.7)  # shoulders
    with sc.detail(0.15):  # a full tail, flicked to one side
        sc.chain([np.array(p) + Z for p in ((0, 11.0, 18.2), (0.4, 12.4, 15.8), (1.2, 12.9, 12.2), (2.0, 12.3, 9.2))],
                 [0.95, 1.2, 1.1, 0.6], mane, k=0.4, noise=(0.06, 7, 1))
    legs = {
        "fR": [(-1.9, -7.4, 14.2 - D), (-1.9, -8.4, 10.4), (-1.9, -10.0, 8.2), (-1.9, -9.0, 6.0), (-1.9, -9.2, 5.1)],
        "fL": [(1.9, -7.4, 14.2 - D), (1.9, -7.3, 10.0), (1.8, -7.6, 6.7), (1.8, -7.8, 4.2), (1.8, -8.2, 3.5)],
        "rR": [(-2.3, 7.4, 15.0 - D), (-2.4, 5.8, 10.6), (-2.1, 8.7, 7.4), (-1.9, 8.4, 4.2), (-1.9, 8.0, 3.5)],
        "rL": [(2.3, 7.4, 15.0 - D), (2.4, 5.2, 10.8), (2.1, 7.6, 7.6), (1.9, 6.4, 4.2), (1.9, 6.0, 3.5)],
    }
    J = {}
    for key, pts in legs.items():
        Q = [np.array(p, float) for p in pts]
        radii = [1.75, 1.25, 0.88, 0.75, 0.78] if key[0] == "f" else [2.05, 1.4, 0.88, 0.75, 0.78]
        sc.chain(Q[:4], radii[:4], coat, k=0.3)
        sc.sphere(Q[2], 0.95, coat, k=0.2)  # knee / hock
        sc.capsule(Q[3], Q[4], 0.75, 0.85, coat, k=0.15)
        up = unit(Q[3] - Q[4])
        sc.cylinder(Q[4] - up * 0.05, up, 0.98, 0.5, 0.14, hoof, k=0.1)
        sc.ellipsoid(Q[3] + up * 0.1 - np.array([0, 0, 0.1]), (1.05, 1.1, 1.05), mane, k=0.25,
                     noise=(0.05, 8, 1))  # shaggy feathering over the hoof
        J[key] = Q[4]
    return J


def pack_pony(sc):
    """A shaggy, stocky pack pony plodding along under a full load, no rider: head swung round toward the viewer and
    carried low, the near forefoot lifted. A wooden pack saddle over a striped blanket carries leather panniers, a
    bedroll and a rolled tarp; a cook pot hangs on one side, a coil of rope and a horn lantern on the other. The lead
    rope loops from the halter back to the saddle."""
    COAT, MANE, HOOF, BLANKET, LEATHER, LEATHER_DK = "#8a6a44", "#2a2018", "#2a2420", "#7a2e24", "#6a4428", "#4a2e1c"
    WOOD, WOOL, CANVAS, IRON, ROPE, HORN, BRASS = "#7a5a34", "#8e8a7c", "#b8aa86", "#3a3836", "#b89a64", "#d9c890", \
        "#a8823a"
    std_material(sc); sc.material("matte", COAT, MANE, BLANKET, WOOL, CANVAS, ROPE)
    sc.material("leather", LEATHER, LEATHER_DK); sc.material("metal", IRON, BRASS); sc.material("satin", WOOD)
    sc.material("gloss", HORN)
    sc.texture((0.05, 8.0, 1), MANE)
    sc.texture((0.04, 9.0, 0), WOOL, BLANKET)
    base(sc, ground="#6a6044", radius=13, grass="#5a7a33", tufts=[(-10, 6, 6, 1.4), (9, -8, 5, 1.2)],
         rocks=[(10, 7, 1.5, 1.2, 0.6), (-9, -9, 1.2, 1.0, 0.5)])
    D = 2.2  # the body sits this much lower than a horse's
    T = lambda x, y, z: np.array([x, y, z - D], float)  # noqa: E731  horse-plan point, dropped
    sp = 0.86  # pony scale, about the base-top centre
    with sc.scaled(sp):
        _pony_body(sc, COAT, MANE, HOOF, D)
        # head and neck, swung round toward the viewer and carried low
        yaw = 0.4
        N0 = T(0, -7.6, 18.0)
        Rz = lambda p: _rot_z(p, N0, yaw)  # noqa: E731
        neck = [Rz(p) for p in (T(0, -7.6, 18.0), T(0, -10.0, 20.2), T(0, -11.8, 21.9))]
        sc.chain(neck, [3.1, 2.5, 1.9], COAT, k=0.6)
        poll, muzzle = Rz(T(0, -12.6, 22.8)), Rz(T(0, -15.6, 19.2))
        sc.capsule(poll, muzzle, 1.5, 1.1, COAT, k=0.4)
        hf = unit(muzzle - poll)
        hu = unit(np.cross(np.cross(hf, (0, 0, 1)), hf) * -1)
        F = Frame(poll, hf, hu, 1.0)
        sc.ellipsoid(F(0, 1.0, -0.6), (1.45, 1.6, 1.55), COAT, axes=(F.r, F.f), k=0.4)  # cheeks
        sc.ellipsoid(muzzle, (1.2, 1.15, 1.05), COAT, axes=(F.r, F.f), k=0.3)
        with sc.dense(1.4):
            for x in (-1, 1):
                sc.capsule(F(x * 0.55, 0.3, 1.0), F(x * 0.75, -0.3, 2.3), 0.42, 0.1, COAT, k=0.15)  # short ears
                sc.ellipsoid(F(x * 1.15, 1.5, 0.7), (0.45, 0.75, 0.32), COAT, axes=(F.d(1, 0, 0), F.f), k=0.2)
                ep = F(x * 1.32, 1.65, 0.3)
                sc.sphere(ep, 0.44, "#141010", k=0.05, sharp=1.0, mat="gloss")
                _catch(sc, ep, F.d(x, 0.3, 0.2), 0.44)
                sc.sphere(muzzle + F.d(x * 0.45, 0.7, -0.2) * 1.0, 0.25, None, op="s", k=0.05)  # nostrils
            sc.capsule(muzzle + F.d(0, 0.3, -1) * 0.8, muzzle + F.d(0, -1, -0.9) * 1.3, 0.08, None, None, op="s",
                       k=0.03)
            # halter: noseband, cheek straps, headpiece, a ring under the chin
            sc.torus(muzzle - hf * 0.7, hf, 1.3, 0.16, colour=LEATHER, k=0.04)
            sc.torus(F(0, 0.25, 0.2), hf, 1.6, 0.16, colour=LEATHER, k=0.04)
            for x in (-1, 1):
                sc.capsule(F(x * 1.45, 0.25, 0.2), muzzle - hf * 0.7 + F.d(x, 0, 0) * 1.25, 0.15, None, LEATHER,
                           k=0.04)
            ring = muzzle - hf * 0.6 - hu * 1.4
            sc.torus(ring, F.r, 0.32, 0.1, colour=BRASS, k=0.02)
        with sc.detail(0.15):  # thick mane down the crest, a bushy forelock
            for p in bez([Rz(T(0, -12.4, 23.6)), Rz(T(0, -10.6, 22.4)), Rz(T(0, -7.4, 20.8)), T(0, -5.0, 20.4)], 10):
                sc.ellipsoid(p + np.array([0.5, 0.3, 0.3]), (0.75, 1.0, 1.75), MANE, axes=((1, 0, -0.5), (0, 1, 0)),
                             k=0.3, noise=(0.05, 8, 1))
            sc.capsule(F(0, 0.6, 1.0), F(0, 1.8, 0.5), 0.55, 0.25, MANE, k=0.2, noise=(0.05, 8, 1))
        # blanket, girth, pack saddle
        sc.ellipsoid(T(0, -1.0, 15.6), (4.0, 5.2, 4.3), BLANKET, shell=0.25, k=0.15, sharp=0.95,
                     clip=((0, 0, -1), T(0, 0, 13.0)), clipk=0.1)
        for z in (13.6, 14.4):  # woven stripes near the blanket's edge
            f_ = np.sqrt(1 - ((z - 15.6) / 4.3) ** 2)
            sc.torus(T(0, -1.0, z), (0, 0, 1), 4.0 * f_ + 0.2, 0.13, Rv=5.2 * f_ + 0.2, colour=WOOL, k=0.05,
                     sharp=0.97)
        sc.torus(T(0, -1.6, 15.6), (0, 1, 0), 4.05, 0.24, Rv=4.05, colour=LEATHER_DK, k=0.05)  # girth
        for y in (-3.8, 1.8):  # the two crossed bucks of the sawbuck
            for x in (-1, 1):
                sc.capsule(T(x * 2.0, y, 19.4), T(-x * 1.0, y, 22.6), 0.32, 0.3, WOOD, k=0.08, noise=(0.03, 8, 1))
        for x in (-1, 1):
            sc.capsule(T(x * 2.55, -4.5, 19.15), T(x * 2.55, 2.6, 19.15), 0.45, None, WOOD, k=0.1)  # side bars
        # panniers
        bags = {}
        for x in (-1, 1):
            xa = unit((1, 0, x * 0.22))
            za = np.cross(xa, (0, 1, 0))
            c = T(x * 4.6, -0.9, 15.9)
            BP = lambda lx, ly, lz, c=c, xa=xa, za=za: c + lx * xa + ly * np.array([0, 1.0, 0]) + lz * za  # noqa
            bags[x] = BP
            sc.box(c, (0.95, 3.0, 2.1), 0.6, LEATHER, axes=(xa, (0, 1, 0)))
            sc.box(BP(x * 0.06, 0, 1.75), (1.05, 3.08, 0.5), 0.3, LEATHER_DK, axes=(xa, (0, 1, 0)))  # flap
            for ly in (-1.6, 1.6):
                sc.capsule(BP(x * 1.0, ly, 2.0), BP(x * 1.0, ly, 0.1), 0.14, None, LEATHER_DK, k=0.04)
                sc.box(BP(x * 1.05, ly, 0.35), (0.12, 0.3, 0.24), 0.05, BRASS, axes=(xa, (0, 1, 0)))  # buckle
                sc.capsule(T(x * 2.55, ly - 0.9, 19.2), BP(x * 0.2, ly, 2.1), 0.15, None, LEATHER_DK, k=0.04)
        # bedroll across the top, a rolled tarp behind it
        q = hit(sc, T(0, -0.9, 30), (0, 0, -1))
        cz = (q[2] if q is not None else 20.0 - D) + 1.1
        sc.cylinder((0, -0.9, cz), (1, 0, 0), 1.35, 3.3, 0.7, WOOL, k=0.1)
        for x in (-1, 1):
            sc.torus((x * 1.9, -0.9, cz), (1, 0, 0), 1.37, 0.16, colour=LEATHER_DK, k=0.04)
            sc.torus((x * 3.32, -0.9, cz), (1, 0, 0), 0.7, 0.12, colour=shade(WOOL, 0.7), k=0.04)
        q = hit(sc, T(0, 4.2, 30), (0, 0, -1))
        cz2 = (q[2] if q is not None else 20.0 - D) + 0.8
        sc.cylinder((0, 4.2, cz2), (1, 0, 0), 1.0, 2.8, 0.5, CANVAS, k=0.1)
        for x in (-1, 1):
            sc.torus((x * 1.5, 4.2, cz2), (1, 0, 0), 1.02, 0.14, colour=LEATHER_DK, k=0.04)
        # cook pot on the left pannier
        BP = bags[1]
        pc = BP(1.7, 1.2, -0.5)
        sc.cylinder(pc, (0, 0, 1), 1.0, 0.8, 0.3, IRON, k=0.1)
        sc.torus(pc + np.array([0, 0, 0.8]), (0, 0, 1), 1.0, 0.12, colour=IRON, k=0.05)
        sc.torus(pc + np.array([0, 0, 0.8]), (0, 1, 0), 1.0, 0.09, colour=IRON, k=0.03,
                 clip=((0, 0, -1), pc + np.array([0, 0, 0.8])), clipk=0.02)  # bail handle
        sc.capsule(pc + np.array([-1.0, 0, 0.85]), BP(0.9, 1.2, 0.6), 0.12, None, LEATHER_DK, k=0.04)
        # rope coil and lantern on the right pannier
        BP = bags[-1]
        xa = unit((1, 0, -0.22))
        rc = BP(-1.15, 0.8, -0.3)
        for i, o in enumerate((0.0, 0.22, 0.44)):
            sc.torus(rc - xa * o, xa, 1.3 - 0.06 * i, 0.27, colour=ROPE, k=0.06, noise=(0.03, 12, 2))
        sc.capsule(BP(-1.0, 0.8, 1.6), BP(-1.4, 0.8, -1.9), 0.14, None, LEATHER_DK, k=0.04)  # tie
        lc = BP(-0.6, -3.75, -0.2)
        sc.cylinder(lc, (0, 0, 1), 0.62, 0.75, 0.15, HORN, k=0.05)
        sc.cylinder(lc + np.array([0, 0, 0.9]), (0, 0, 1), 0.72, 0.18, 0.08, IRON, k=0.05)
        sc.cylinder(lc - np.array([0, 0, 0.85]), (0, 0, 1), 0.72, 0.15, 0.08, IRON, k=0.05)
        sc.capsule(lc + np.array([0, 0, 1.0]), lc + np.array([0, 0, 1.4]), 0.35, 0.12, IRON, k=0.1)
        for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):
            sc.capsule(lc + np.array([np.cos(a) * 0.62, np.sin(a) * 0.62, -0.8]),
                       lc + np.array([np.cos(a) * 0.62, np.sin(a) * 0.62, 0.8]), 0.1, None, IRON, k=0.03)
        sc.torus(lc + np.array([0, 0, 1.65]), (1, 0, 0), 0.32, 0.1, colour=IRON, k=0.02)
        sc.capsule(lc + np.array([0, 0, 1.95]), BP(-0.2, -2.9, 1.3), 0.12, None, IRON, k=0.03)  # hook to the flap
        # lead rope: from the chin ring, sagging under the neck, tied off at the front buck
        lr = catmull([ring, ring + np.array([0.4, 0.6, -2.4]), T(-3.4, -8.4, 15.8), T(-3.1, -5.6, 17.6),
                      T(-1.9, -3.8, 19.6)], 12)
        sc.chain(list(lr), [0.17] * 12, ROPE, k=0.05)
    head = sp * (F(0, 1.8, 0) - np.array([0, 0, 3.0])) + np.array([0, 0, 3.0])
    return _beast_fig({"head": head})


WILDBEASTS = {"giant_rat": giant_rat, "crocodile": crocodile, "giant_snake": giant_snake,
              "giant_scorpion": giant_scorpion, "owl_bear": owl_bear, "pack_pony": pack_pony}
