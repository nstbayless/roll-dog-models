"""Fairies with ideas above their station. See GUIDE.md.
  fairy_pistol  a fairy with an ordinary pistol, far too big for her, braced into her shoulder like a rifle
  fairy_grenade a fairy lugging a pineapple grenade nearly her own size, hugged to her chest, pin ring on a finger"""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from scene import unit, shade, perp_frame
from characters2 import std_material
from squad import place_hand
from marines import aim_dir, rot

S = 0.45  # fairy scale; the pistol is built at 1/S so it comes out at ordinary human size


def revolver(sc, F, d, u, k_=1.0):
    """A big old revolver: frame at F, bore along d, top towards u; sizes multiplied by k_. Returns (muzzle, grip
    axis pointing from the frame down to the butt, butt)."""
    d, u = unit(d), unit(np.asarray(u, float) - unit(d) * np.dot(u, unit(d)))
    s = np.cross(d, u)
    BL, BL_DK, WOOD, BRASS = "#3a3c42", "#24262a", "#6a3e22", "#c49a3a"
    sc.box(F, (0.32 * k_, 0.55 * k_, 0.9 * k_), 0.12 * k_, BL, axes=(s, u), k=0.05 * k_)  # frame
    cyl = F + d * 0.55 * k_ + u * 0.1 * k_
    sc.cylinder(cyl, d, 0.62 * k_, 0.55 * k_, 0.12 * k_, BL_DK, k=0.05 * k_)  # cylinder
    for i in range(6):  # flutes
        a = i * np.pi / 3
        sc.capsule(cyl + (s * np.cos(a) + u * np.sin(a)) * 0.62 * k_ - d * 0.4 * k_,
                   cyl + (s * np.cos(a) + u * np.sin(a)) * 0.62 * k_ + d * 0.4 * k_, 0.1 * k_, None, None, op="s",
                   k=0.02 * k_)
    b0 = F + d * 1.0 * k_ + u * 0.3 * k_
    muzzle = b0 + d * 3.2 * k_
    sc.capsule(b0, muzzle, 0.26 * k_, None, BL, k=0.05 * k_)  # barrel
    sc.box(b0 + d * 1.6 * k_ + u * 0.22 * k_, (0.12 * k_, 0.1 * k_, 1.55 * k_), 0.04 * k_, BL, axes=(s, u), k=0.03 * k_)  # rib
    sc.capsule(muzzle - d * 0.25 * k_ + u * 0.3 * k_, muzzle - d * 0.1 * k_ + u * 0.45 * k_, 0.06 * k_, None, BL,
               k=0.02 * k_)  # front sight
    sc.sphere(muzzle + d * 0.05 * k_, 0.15 * k_, None, op="s", k=0.02 * k_)  # bore
    sc.capsule(F - d * 0.5 * k_ + u * 0.5 * k_, F - d * 0.85 * k_ + u * 0.95 * k_, 0.12 * k_, 0.08 * k_, BL_DK,
               k=0.03 * k_)  # hammer
    gax = unit(-u * 0.85 - d * 0.5)  # grip, raked back
    butt = F - d * 0.3 * k_ + gax * 2.6 * k_
    sc.capsule(F - d * 0.3 * k_ - u * 0.3 * k_, butt, 0.42 * k_, 0.5 * k_, WOOD, k=0.08 * k_, noise=(0.02, 6, 1))
    sc.sphere(butt, 0.4 * k_, BRASS, k=0.05 * k_)  # brass butt cap
    sc.torus(F + d * 0.15 * k_ - u * 0.85 * k_, s, 0.38 * k_, 0.07 * k_, colour=BL, k=0.02 * k_)  # trigger guard
    sc.capsule(F + d * 0.1 * k_ - u * 0.55 * k_, F + d * 0.2 * k_ - u * 0.85 * k_, 0.06 * k_, None, BL, k=0.02 * k_)
    return muzzle, gax, butt


def fairy_pistol(sc):
    """Hovering on her flight stand, a full-size revolver braced into her shoulder like a rifle, butt in the shoulder,
    sighting down the barrel with one eye screwed shut; wings blurred, legs kicked back against the weight."""
    SKIN, HAIR, PETAL, PETAL_LT, WING, ROD = "#efd2bd", "#f0a8c8", "#c84a6a", "#f08aa0", "#dff4ff", "#d6ecf5"
    std_material(sc)
    sc.material("clear", WING, ROD)
    sc.material("satin", PETAL, PETAL_LT)
    sc.material("metal", "#3a3c42", "#24262a", "#c49a3a")
    base(sc, ground="#55603e", grass="#5a7a33", tufts=[(-6, 4, 6, 1.3), (6.5, -3, 5, 1.1)], rocks=[(7, 5, 1.3, 1.0, 0.5)])
    for i, (x, y) in enumerate([(-4.5, -5.0), (4.6, -5.2), (5.0, 2.5), (-7.0, -1.0)]):  # flowers
        sc.capsule((x, y, 3.0), (x, y, 4.0), 0.1, None, "#4a7a2a", k=0.05)
        sc.sphere((x, y, 4.2), 0.42, ("#f2d14b", "#e86f8a", "#f4f1e8", "#b88af0")[i], k=0.08)
    pivot = np.array([0.0, 0.0, 21.0])
    sc.capsule((0, 1.0, 2.9), (0, 1.0, 19.0), 0.42, 0.42, ROD, k=0.05, sharp=1.0, mat="clear")  # flight stand
    sc.sphere((0, 1.0, 19.1), 0.6, ROD, k=0.2, sharp=1.0, mat="clear")
    with sc.scaled(S, pivot=pivot):
        f = Figure(sc, SKIN, build="slim", female=True, elf=True, lean=-0.08, twist=-0.75, head_turn=-0.6,
                   head_tilt=0.15, nose=0.85, eye="#3d7a5a")
        f.leg(R, (-1.3, 1.2, 10.8), (-1.6, 4.4, 7.2), foot=(0, 0.6, -1), grounded=False)  # kicked back, braced
        f.leg(L, (1.4, -1.6, 10.6), (1.5, -0.6, 5.6), foot=(0.1, -0.2, -1), grounded=False)
        for s_, ft in ((R, (0, 0.6, -1)), (L, (0.1, -0.2, -1))):
            an = f.J["ankle" + s_]
            sc.capsule(an, an + unit(ft) * 1.6, 0.5, 0.3, SKIN, k=0.2)
        f.torso()
        f.shirt(PETAL, thick=0.14, to_hips=True)
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 7, endpoint=False)):  # petal skirt
            dd = np.array([np.cos(a), np.sin(a), 0])
            c = f.t(1.75 * dd[0], 0.1 + 1.35 * dd[1], 15.6)
            sc.ellipsoid(c, (1.0, 0.22, 2.0), PETAL if i % 2 else PETAL_LT,
                         axes=(np.cross(dd, (0, 0, 1)), unit(dd * 0.35 + (0, 0, -1))), k=0.2, sharp=0.9)
        # the gun: butt in the right shoulder pocket, frame up at her cheek, barrel out along the aim
        K = 1 / S
        d = aim_dir(f.twist, 0.04)
        u = np.array([0, 0, 1.0])
        shoulder = f.J["shoulderR"] + rot(f, (0.6, -0.9, -0.2))
        gax = unit(-u * 0.85 - d * 0.5)
        F = shoulder - d * 0.3 * K * 0 - gax * 2.6 * K + d * 0.3 * K
        muzzle, gax, butt = revolver(sc, F, d, u, K)
        gp = F + gax * 1.3 * K  # right hand round the (enormous) grip, finger stretching for the trigger
        place_hand(f, R, gp, d, np.cross(-gax, d), "grip", pole=(-1, 0.3, -1))
        place_hand(f, L, F + d * 2.2 * K + u * 0.1 * K - u * 0.55 * K, np.cross(d, u), u, "open", pole=(1, 0.2, -1))
        for s in (-1, 1):  # two pairs of dragonfly wings, flared with effort
            root = f.t(s * 0.45, 1.5, 22.4)
            for dirn, ln, wd in (((s, 0.65, 0.9), 9.0, 1.8), ((s, 0.7, -0.25), 7.0, 1.35)):
                dd = unit(dirn)
                n = unit(np.array([0, 1.0, -0.15]) - dd * dd[1])
                wv = np.cross(n, dd)
                sc.ellipsoid(root + dd * ln * 0.52, (ln * 0.52, wd, 0.32), WING, axes=(dd, wv), k=0.15, sharp=1.0)
                sc.capsule(root, root + dd * ln * 0.95, 0.2, 0.06, shade(WING, 0.8), k=0.1, mat="clear")
        f.head()
        hp = f.hp
        sc.capsule(hp(-0.75, -1.55, 0.05), hp(-0.25, -1.6, 0.0), 0.07, None, "#3a2a2a", k=0.02)  # one eye screwed shut
        sc.capsule(hp(-0.05, -1.55, -1.05), hp(0.2, -1.55, -1.12), 0.05, None, "#a04a52", k=0.02)  # mouth set tight
        f.brows("#c87898", 0.6)
        f.hair("ponytail", HAIR)
        for x in (-0.6, 0.0, 0.6):  # flower crown
            q = hp(x, -0.9 + abs(x) * 0.6, 1.45 - abs(x) * 0.3)
            sc.sphere(q, 0.32, "#f2d14b" if x else "#e86f8a", k=0.08, sharp=1.0)
    scale_joints(f, S, pivot=pivot)
    return f


def fairy_grenade(sc):
    """Lugging a pineapple grenade nearly as big as she is, hugged to her chest in both arms: wings a straining
    blur, legs dangling, tongue poking out in concentration, the pin still in with its ring looped over a finger."""
    SKIN, HAIR, PETAL, PETAL_LT, WING, ROD = "#efd2bd", "#9ad0f0", "#5a8ac8", "#8ab4e8", "#dff4ff", "#d6ecf5"
    OLIVE, OLIVE_DK, FUZE, SPOON = "#56603a", "#434b2c", "#7a7868", "#8c8a7a"
    std_material(sc)
    sc.material("clear", WING, ROD)
    sc.material("satin", PETAL, PETAL_LT)
    sc.material("metal", FUZE, SPOON)
    base(sc, ground="#55603e", grass="#5a7a33", tufts=[(-6, 4, 6, 1.3), (6.5, -3, 5, 1.1)], rocks=[(7, 5, 1.3, 1.0, 0.5)])
    for i, (x, y) in enumerate([(-4.5, -5.0), (4.6, -5.2), (5.0, 2.5), (-7.0, -1.0)]):  # flowers
        sc.capsule((x, y, 3.0), (x, y, 4.0), 0.1, None, "#4a7a2a", k=0.05)
        sc.sphere((x, y, 4.2), 0.42, ("#f2d14b", "#e86f8a", "#f4f1e8", "#b88af0")[i], k=0.08)
    pivot = np.array([0.0, 0.0, 21.0])
    sc.capsule((0, 1.0, 2.9), (0, 1.0, 19.0), 0.42, 0.42, ROD, k=0.05, sharp=1.0, mat="clear")  # flight stand
    sc.sphere((0, 1.0, 19.1), 0.6, ROD, k=0.2, sharp=1.0, mat="clear")
    with sc.scaled(S, pivot=pivot):
        f = Figure(sc, SKIN, build="slim", female=True, elf=True, lean=-0.14, head_turn=0.15, head_tilt=0.4,
                   nose=0.85, eye="#3d5a8a")
        # legs dangling under the weight, one knee bent, toes pointed
        f.leg(R, (-1.2, -0.5, 10.8), (-1.1, 0.5, 6.2), foot=(0, -0.3, -1), grounded=False)
        f.leg(L, (1.3, -1.4, 11.2), (1.6, 0.4, 7.4), foot=(0.1, 0.2, -1), grounded=False)
        for s_, ft in ((R, (0, -0.3, -1)), (L, (0.1, 0.2, -1))):
            an = f.J["ankle" + s_]
            sc.capsule(an, an + unit(ft) * 1.6, 0.5, 0.3, SKIN, k=0.2)
        f.torso()
        f.shirt(PETAL, thick=0.14, to_hips=True)
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 7, endpoint=False)):  # petal skirt
            dd = np.array([np.cos(a), np.sin(a), 0])
            c = f.t(1.75 * dd[0], 0.1 + 1.35 * dd[1], 15.6)
            sc.ellipsoid(c, (1.0, 0.22, 2.0), PETAL if i % 2 else PETAL_LT,
                         axes=(np.cross(dd, (0, 0, 1)), unit(dd * 0.35 + (0, 0, -1))), k=0.2, sharp=0.9)
        # the grenade: a fat segmented pineapple pressed against her chest and belly
        G = f.t(0, -3.9, 18.3)  # pressed into her chest and belly
        RX, RZ = 3.9, 4.8
        sc.ellipsoid(G, (RX, RX, RZ), OLIVE, k=0.3)
        for j, el in enumerate(np.linspace(-1.0, 1.0, 6)):  # rows of square knobs
            for i in range(10):
                a = 2 * np.pi * (i + 0.5 * (j % 2)) / 10
                n_ = np.array([np.cos(a) * np.cos(el) / RX, np.sin(a) * np.cos(el) / RX, np.sin(el) / RZ])
                n_ = unit(n_)
                q = G + np.array([np.cos(a) * np.cos(el) * RX, np.sin(a) * np.cos(el) * RX, np.sin(el) * RZ])
                t1 = unit(np.cross((0, 0, 1), n_))
                sc.box(q, (0.85, 0.32, 0.72), 0.25, OLIVE if (i + j) % 3 else OLIVE_DK, axes=(t1, n_), k=0.12)
        top = G + (0, 0, RZ - 0.3)
        sc.cylinder(top + (0, 0, 0.6), (0, 0, 1), 1.35, 0.8, 0.15, FUZE, k=0.15)  # fuze body
        sc.cylinder(top + (0, 0, 1.6), (0, 0, 1), 0.9, 0.35, 0.1, FUZE, k=0.1)
        sc.box(top + (0, -1.25, 0.3), (0.55, 0.18, 1.3), 0.12, SPOON, axes=((1, 0, 0), unit((0, -1, -0.35))),
               k=0.1)  # the spoon, pressed down the side
        pin_end = top + (1.9, -0.2, 0.9)
        sc.capsule(top + (0.3, -0.2, 0.9), pin_end, 0.17, None, FUZE, k=0.05)  # the pin, still in
        ring = pin_end + (0.85, -0.1, 0.1)
        sc.torus(ring, (0, 1, 0.2), 0.78, 0.17, colour=FUZE, k=0.05, sharp=1.0)  # the ring...
        # ... looped over her right index finger; her left arm wraps under the grenade's belly
        place_hand(f, R, ring + (0.1, 0.2, -0.2), (0, -1, -0.2), (-1, 0, -0.3), "grip", pole=(-1, 0.5, -0.6))
        place_hand(f, L, G + (RX * 0.75, 0.6, -RZ * 0.45), (-0.4, -1, 0.2), unit((-1, 0, 0.6)), "open",
                   pole=(1, 0.6, -1))
        for s in (-1, 1):  # two pairs of dragonfly wings, each drawn three times fanned out: a straining blur
            root = f.t(s * 0.45, 1.5, 22.4)
            for dirn, ln, wd in (((s, 0.65, 0.9), 9.0, 1.8), ((s, 0.7, -0.25), 7.0, 1.35)):
                for g_, lift in enumerate((-0.35, 0.0, 0.35)):
                    dd = unit(np.array(dirn) + (0, 0, lift))
                    n = unit(np.array([0, 1.0, -0.15]) - dd * dd[1])
                    wv = np.cross(n, dd)
                    sc.ellipsoid(root + dd * ln * 0.52, (ln * 0.52, wd, 0.22 if g_ != 1 else 0.32), WING,
                                 axes=(dd, wv), k=0.15, sharp=1.0)
                    if g_ == 1:
                        sc.capsule(root, root + dd * ln * 0.95, 0.2, 0.06, shade(WING, 0.8), k=0.1, mat="clear")
        f.head()
        hp = f.hp
        sc.ellipsoid(hp(0.35, -1.6, -1.15), (0.32, 0.3, 0.16), "#d0606e", axes=((1, 0, 0), (0, 0.4, -1)), k=0.06,
                     mat="gloss")  # tongue poking out of the corner of her mouth
        sc.capsule(hp(-0.4, -1.55, -1.0), hp(0.45, -1.55, -1.08), 0.05, None, "#a04a52", k=0.02)  # mouth
        sc.sphere(hp(-0.95, -1.15, 0.9), 0.17, "#cfeaff", k=0.04, mat="gloss")  # a bead of sweat
        f.brows("#5a8ab0", 0.7)
        f.hair("ponytail", HAIR)
        for x in (-0.6, 0.0, 0.6):  # flower crown
            q = hp(x, -0.9 + abs(x) * 0.6, 1.45 - abs(x) * 0.3)
            sc.sphere(q, 0.32, "#f4f1e8" if x else "#b88af0", k=0.08, sharp=1.0)
    scale_joints(f, S, pivot=pivot)
    return f


FAIRIES = {"fairy_pistol": fairy_pistol, "fairy_grenade": fairy_grenade}
