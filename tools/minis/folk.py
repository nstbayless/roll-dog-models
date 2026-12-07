"""Fae, fiends, common folk and children; the kitsune. See GUIDE.md for how figures are put together."""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from monsters import Frame, wing, tail, quadruped
from scene import unit, shade
from characters2 import (std_material, sword, shaft, pointy_ears, grin, legs, arm_staff, robe, hood_up, skirt, ribbon,
                         WIDE, STRIDE,
                         IDLE, IRON, STEEL, BRASS, GOLD, WOOD, WOOD_DK, LEATHER, LEATHER_DK, BONE, IVORY, _beast_fig)


def flowers(sc, spots, colours=("#f2d14b", "#e86f8a", "#f4f1e8")):
    for i, (x, y) in enumerate(spots):
        sc.capsule((x, y, 2.9), (x + 0.2, y, 4.2), 0.08, None, "#4f7a2e", k=0.05)
        sc.sphere((x + 0.2, y, 4.3), 0.32, colours[i % len(colours)], k=0.05, sharp=1.0)


def braces(sc, f, colour, button, width=0.42):
    """Trouser braces laid on the shirt: two straps up the front, over the shoulders, crossing in an X at the
    back, buttoned to the waistband front and back."""
    ends = []
    for x in (-1, 1):
        fr = ribbon(sc, f, [(x * 1.1, 24.3), (x * 1.05, 22.6), (x * 0.95, 20.0), (x * 0.85, 17.4)], width, colour,
                    thick=0.15, k=0.06, hang=False, sharp=0.97)
        bk = ribbon(sc, f, [(x * 1.1, 24.3), (x * 0.55, 22.0), (-x * 0.25, 19.8), (-x * 0.85, 17.4)], width, colour,
                    back=True, thick=0.15, k=0.06, hang=False, sharp=0.97)
        top = sc.surface(f.t(x * 1.15, 0.35, 30.0), (0, 0, -1), reach=8)  # over the top of the shoulder
        if fr and bk and top is not None:
            sc.chain([fr[0], top + np.array([0, 0, 0.06]), bk[0]], [0.13, 0.14, 0.13], colour, k=0.06, sharp=0.97)
        for q in ([fr[-1]] if fr else []) + ([bk[-1]] if bk else []):
            ends.append(q)
    for q in ends:
        sc.sphere(q, 0.2, button, k=0.04, sharp=1.0)


# ---------------------------------------------------------------- fae
def fairy(sc):
    """Flying fairy on a clear acrylic flight stand (the usual tabletop solution for fliers)."""
    SKIN, HAIR, PETAL, PETAL_LT, WING, ROD, MOTE = "#efd2bd", "#d6c3ef", "#6fa35a", "#a5cf7a", "#dff4ff", "#d6ecf5", "#fff3a0"
    std_material(sc); sc.material("clear", WING, ROD); sc.material("glow", MOTE); sc.material("satin", PETAL, PETAL_LT)
    base(sc, ground="#55603e", grass="#5a7a33", tufts=[(-6, 4, 6, 1.3), (6.5, -3, 5, 1.1)], rocks=[(7, 5, 1.3, 1.0, 0.5)])
    flowers(sc, [(-4.5, -5.0), (-3.6, -5.8), (5.0, 2.5), (-7.0, -1.0)])
    pivot = (0.0, 0.0, 21.2)  # with s = 0.45 this lifts the feet to z ~13: flying
    sc.capsule((0, 1.0, 2.9), (0, 1.0, 19.4), 0.42, 0.42, ROD, k=0.05, sharp=1.0)  # flight stand
    sc.sphere((0, 1.0, 19.5), 0.6, ROD, k=0.2, sharp=1.0)
    with sc.scaled(0.45, pivot=pivot):
        f = Figure(sc, SKIN, build="slim", elf=True, lean=0.28, head_tilt=-0.2, head_turn=0.25, nose=0.85,
                   eye="#3d7a5a")
        f.leg(R, (-1.2, 1.9, 10.7), (-1.3, 4.6, 6.4), foot=(0, 0.5, -1), grounded=False)  # legs trailing behind in flight
        f.leg(L, (1.3, 0.4, 10.3), (1.2, 2.8, 5.0), foot=(0, 0.4, -1), grounded=False)
        for s_, ft in ((R, (0, 0.5, -1)), (L, (0, 0.4, -1))):  # pointed bare feet, joined to the ankles
            an = f.J["ankle" + s_]
            sc.capsule(an, an + unit(ft) * 1.6, 0.5, 0.3, SKIN, k=0.2)
        f.torso()
        f.shirt(PETAL, thick=0.12, to_hips=False)
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 7, endpoint=False)):  # petal skirt
            d = np.array([np.cos(a), np.sin(a), 0])
            c = f.t(1.75 * d[0], 0.1 + 1.35 * d[1], 15.6)
            sc.ellipsoid(c, (1.0, 0.22, 2.0), PETAL if i % 2 else PETAL_LT, axes=(np.cross(d, (0, 0, 1)), unit(d * 0.35 + (0, 0, -1))),
                         k=0.2, sharp=0.9)
        f.arm(R, (-3.5, -2.4, 21.6), (-2.9, -5.4, 23.0), "open", palm=(0, 0, 1), fwd=(0.15, -1, 0.25))
        f.arm(L, (4.3, 0.8, 20.8), (5.6, 3.0, 19.6), "relaxed", palm=(0, 0, -1), fwd=(0.4, 0.8, -0.3))
        mote = f.J["wristR"] + np.array([0.15, -1.1, 1.0])
        sc.sphere(mote, 0.55, MOTE, k=0.3, sharp=0.5, mat="glow")  # a light cupped in the palm
        for s in (-1, 1):  # two pairs of dragonfly wings
            root = f.t(s * 0.45, 1.5, 22.4)
            for dirn, ln, wd in (((s, 0.55, 0.75), 9.0, 1.8), ((s, 0.6, -0.35), 7.0, 1.35)):
                dd = unit(dirn)
                n = unit(np.array([0, 1.0, -0.15]) - dd * dd[1])
                wv = np.cross(n, dd)
                sc.ellipsoid(root + dd * ln * 0.52, (ln * 0.52, wd, 0.32), WING, axes=(dd, wv), k=0.15, sharp=1.0)
                sc.capsule(root, root + dd * ln * 0.95, 0.2, 0.06, shade(WING, 0.8), k=0.1, mat="clear")  # vein
        f.head()
        f.brows(HAIR, 0.6)
        f.hair("long", HAIR, length=0.9)
        for x in (-0.6, 0.0, 0.6):  # flower crown
            q = f.hp(x, -0.9 + abs(x) * 0.6, 1.45 - abs(x) * 0.3)
            sc.sphere(q, 0.32, "#f2d14b" if x else "#e86f8a", k=0.08, sharp=1.0)
    scale_joints(f, 0.45, pivot=pivot)
    return f


def redcap(sc):
    """Murderous old fae: blood-red cap, iron-shod boots, a long pike and far too many teeth."""
    SKIN, CAP, BEARD, COAT, EYE = "#b49b84", "#9d1219", "#cfc8bc", "#4a3a2c", "#e0281c"
    std_material(sc); sc.material("satin", CAP); sc.material("glow", EYE); sc.material("metal", "#4a4d52")
    base(sc, ground="#4d473d", rock="#66605a", rocks=[(-7, 4.5, 2.0, 1.6, 1.0), (6.5, 5, 1.3, 1.0, 0.5)])
    sc.ellipsoid((5.4, -3.6, 3.4), (0.75, 0.9, 0.7), BONE, k=0.1)  # a skull in the dirt
    for x in (-0.3, 0.3):
        sc.sphere((5.4 + x, -4.4, 3.5), 0.2, None, op="s", k=0.05)
    with sc.scaled(0.68):
        f = Figure(sc, SKIN, build="slim", nose=1.6, lean=0.22, drop=0.9, head_tilt=-0.1, head_turn=0.3, eye=EYE)
        legs(f, (((-2.2, -0.6, 9.6), (-2.5, 0.8, 4.2), (-0.4, -1, 0)), ((2.2, -2.2, 9.8), (2.5, -2.4, 4.1), (0.4, -1, 0))))
        f.trousers(COAT, thick=0.2, to=0.6)
        for s_ in (R, L):  # heavy iron boots
            an, kn = f.J["ankle" + s_], f.J["knee" + s_]
            sc.capsule(an - (0, 0, 0.3), an + (kn - an) * 0.38, 0.92, 1.0, "#4a4d52", k=0.25, sharp=0.97)
            f.foot(s_, "#4a4d52", 1.35)
            for t in (0.1, 0.3):
                sc.torus(an + (kn - an) * t, kn - an, 1.0, 0.1, colour="#2e3034", k=0.05)
        f.torso(colour=COAT)
        f.shirt(COAT, thick=0.2, noise=(0.05, 5, 0))
        # coat skirt: top edge starts under the ribs inside the coat and follows the lean and crouch, so it flows
        # out of the body all the way round instead of standing off it as a separate hoop
        skirt(sc, f, 19.4, 12.8, 1.55 * f.w, 2.9, COAT, folds=9, famp=0.35, shell=0.15, expo=0.8, k=0.45,
              squash=1.25, noise=(0.05, 5, 0))
        f.belt(17.6, LEATHER_DK, BONE, rw=2.25, ry=1.75)
        d0 = unit((0.35, -0.75, 0.55))
        fr, fl = unit((0.3, -0.85, 0.2)), unit((-0.2, -0.9, 0.3))
        f.arm(R, (-4.2, 0.6, 19.4), (-2.8, -1.4, 17.2), "grip", palm=np.cross(d0, fr), fwd=fr)
        f.arm(L, (3.4, -2.2, 20.0), (1.0, -3.6, 21.2), "grip", palm=np.cross(fl, d0), fwd=fl)
        for s_ in (R, L):
            f.sleeve(s_, COAT, thick=0.18, to=0.8, noise=(0.05, 5, 0))
        gr, gl = f.J["gripR"], f.J["gripL"]
        d = unit(gl - gr)
        A, B = gr - d * 3.5, gl + d * 7.5
        sc.capsule(A, B, 0.2, 0.18, WOOD_DK, k=0.06, noise=(0.025, 7, 1))
        side = unit(np.cross(d, (0, 0, 1)))
        sc.capsule(B, B + d * 2.6, 0.24, 0.02, "#4a4d52", k=0.04, sharp=1.0)          # spike
        sc.box(B + side * 0.9 - d * 0.1, (0.9, 0.7, 0.08), 0.1, "#4a4d52", axes=(side, d), k=0.05, sharp=1.0)  # hook-blade
        sc.capsule(B + side * 1.7 + d * 0.5, B + side * 1.3 - d * 0.6, 0.12, 0.04, "#4a4d52", k=0.04, sharp=1.0)
        sc.torus(B - d * 0.3, d, 0.26, 0.07, colour=LEATHER, k=0.03)
        f.head(ears=False)
        pointy_ears(sc, f, SKIN, 1.2)
        f.brows(BEARD, 1.5)
        f.beard("long", BEARD, length=0.8)
        grin(sc, f, width=0.62, lift=0.14)
        with sc.detail(0.12):  # the cap: tall, drooping back, dyed in blood
            sc.chain([f.hp(0, 0.15, 0.9), f.hp(0, 0.5, 2.3), f.hp(0, 1.4, 3.2), f.hp(0, 2.6, 3.0), f.hp(0, 3.1, 2.3)],
                     [1.62, 1.15, 0.7, 0.35, 0.18], CAP, k=0.25, noise=(0.03, 5, 0))
            sc.torus(f.hp(0, 0.15, 0.85), unit(f.hp(0, 0, 1) - f.J["head"]), 1.58, 0.16, Rv=1.72, colour=shade(CAP, 0.8), k=0.1)
            for x, z in ((-1.2, 0.2), (1.1, 0.0), (0.4, 0.7)):  # drips
                q = f.hp(x, -0.9, z + 0.6)
                sc.capsule(q, q + (0, 0, -0.5), 0.1, 0.06, CAP, k=0.06)
    scale_joints(f, 0.68)
    return f


def demon(sc):
    """Towering fiend: charcoal hide split by ember cracks, ram horns, bat wings, hooves and a burning blade."""
    SKIN, EMBER, HORN, WING, LOIN = "#33282a", "#ff6a1a", "#1c1513", "#2a1616", "#241a18"
    std_material(sc); sc.material("glow", EMBER, "#ffcf5a"); sc.material("satin", HORN)
    sc.texture((0.06, 5.0, 0), SKIN)
    base(sc, ground="#2e2826", rock="#4a3e38", radius=14, rocks=[(-9, 5, 2.2, 1.7, 1.0), (8.5, 6, 1.6, 1.3, 0.7)])
    for (x, y) in ((-4, -6), (6, -2), (-6, 2), (2, 7)):
        sc.capsule((x, y, 3.1), (x + 1.2, y + 0.6, 3.1), 0.12, None, EMBER, k=0.05, mat="glow")  # lava cracks
    with sc.scaled(1.3):
        f = Figure(sc, SKIN, build="muscular", lean=0.1, drop=0.6, head_tilt=0.08, head_turn=-0.1, eye="#ffb21a")
        legs(f, WIDE)
        for s_ in (R, L):  # hooves
            an = f.J["ankle" + s_]
            sc.capsule(an, an + (0, -0.3, -0.7), 0.7, 0.78, HORN, k=0.2)
            sc.box(an + (0, -0.6, -0.95), (0.72, 0.85, 0.2), 0.15, HORN, k=0.15)
        f.torso()
        f.belt(17.3, IRON, IRON, thick=0.4)
        sc.box(f.t(0, -2.0, 15.0), (1.3, 0.12, 2.1), 0.08, LOIN, k=0.2, noise=(0.05, 4, 0))
        sc.box(f.t(0, 2.0, 15.0), (1.5, 0.12, 2.1), 0.08, LOIN, k=0.2)
        f.arm(R, (-4.9, 0.1, 21.6), (-5.1, -2.0, 24.4), "grip", palm=(1, 0, 0), fwd=(0, -0.4, 0.9))
        f.arm(L, (4.7, -1.6, 20.0), (4.0, -4.6, 20.8), "open", palm=(0, 0, -1), fwd=(-0.1, -1, 0.1))
        g, d = f.J["gripR"], unit(f.J["gripaxisR"])
        sword(sc, g, d, 9.0, width=0.42, blade="#2c2a2e", hilt=IRON, grip=LEATHER_DK, guard=1.4)
        for t in np.linspace(1.6, 9.2, 7):  # flames along the blade
            p_ = g + d * t
            off = unit(np.cross(d, (0, 1, 0))) * (0.35 if int(t * 3) % 2 else -0.35)
            sc.capsule(p_ + off * 0.5, p_ + off + d * 0.9 + (0, 0, 0.3), 0.18, 0.03, EMBER if t < 7 else "#ffcf5a",
                       k=0.12, sharp=0.6, mat="glow")
        w = f.J["wristL"]
        for i in range(4):  # claws
            tip = w + np.array([0.35 - 0.23 * i, -1.85, -0.45])
            sc.capsule(tip, tip + np.array([0, -0.35, -0.3]), 0.08, 0.01, IVORY, k=0.03, sharp=1.0)
        for p_ in ((0.9, -5, 22.4), (-0.6, -5, 20.6), (1.6, -5, 19.2), (-1.4, -5, 18.4)):  # ember cracks in the hide
            q = sc.surface(f.t(*p_))
            if q is not None:
                sc.capsule(q + (0, -0.02, 0), q + (0.5, -0.02, -0.7), 0.07, 0.04, EMBER, k=0.03, mat="glow")
        for s_ in (-1, 1):
            wing(sc, f.t(s_ * 1.0, 1.4, 23.0), (s_, 0.35, 0.12), (0, 0.2, 1), (0, 1, -0.2), 13.0, WING, SKIN, folded=0.15)
        tail(sc, f.J["pelvis"] + (0, 1.6, -0.4), (0, 1, -0.4), 8.5, 0.7, SKIN, droop=0.1, curl=0.9, tip="spade")
        f.head(ears=False)
        pointy_ears(sc, f, SKIN, 1.0)
        f.brows(HORN, 1.7)
        for s_ in (-1, 1):  # ribbed ram horns curling back and down
            sc.chain([f.hp(s_ * 0.8, -0.5, 1.2), f.hp(s_ * 1.9, 0.1, 2.1), f.hp(s_ * 2.7, 1.1, 1.4), f.hp(s_ * 2.5, 1.5, 0.2),
                      f.hp(s_ * 2.0, 0.7, -0.4)], [0.48, 0.42, 0.33, 0.22, 0.07], HORN, k=0.1, noise=(0.04, 9, 2))
            sc.capsule(f.hp(s_ * 0.2, -1.62, -1.0), f.hp(s_ * 0.22, -1.65, -1.32), 0.07, 0.01, IVORY, k=0.02)  # fangs
    scale_joints(f, 1.3)
    return f


# ---------------------------------------------------------------- common folk
def farmer(sc):
    SKIN, HAIR, SHIRT, PANTS, HAT = "#c99a72", "#5a3e26", "#e6dcc4", "#5f4a34", "#d8c07a"
    std_material(sc)
    base(sc, ground="#6a6242", grass="#6a8a3a", tufts=[(-6, 4, 6, 1.4), (6, -4, 6, 1.3)], rocks=[(7, 4, 1.2, 1.0, 0.5)])
    f = Figure(sc, SKIN, build="slim", head_turn=-0.15, head_tilt=0.04, nose=1.15)  # wiry, narrow-shouldered
    legs(f, IDLE)
    f.trousers(PANTS, thick=0.24)
    sc.box(f.J["kneeL"] + (0, -0.9, 0.9), (0.45, 0.08, 0.5), 0.06, shade(PANTS, 0.8), k=0.05)  # patch
    f.boots(LEATHER_DK, height=0.3)
    f.torso(colour=SHIRT)
    f.shirt(SHIRT, thick=0.14, noise=(0.04, 4, 0))
    braces(sc, f, LEATHER, BRASS)
    f.belt(17.6, LEATHER_DK, None)
    arm_staff(f, R)
    f.arm(L, (4.6, 0.6, 19.6), (2.9, -0.4, 17.8), "fist", palm=(-1, 0, 0))  # hand on hip
    for s_ in (R, L):
        f.sleeve(s_, SHIRT, thick=0.15, to=0.5, cuff=shade(SHIRT, 0.9))  # rolled sleeves
    g = f.J["gripR"]
    top = g + np.array([0, 0, 31.0 - g[2]])
    shaft(sc, g, (0, 0, 1), g[2] - 3.2, top[2] - g[2], 0.18, WOOD)
    sc.capsule(top + (-0.9, 0, 0), top + (0.9, 0, 0), 0.12, None, IRON, k=0.05)
    for x in (-0.85, 0.0, 0.85):  # pitchfork tines
        sc.capsule(top + (x, 0, 0), top + (x * 1.05, -0.1, 3.2), 0.12, 0.03, IRON, k=0.04, sharp=1.0)
    f.head()
    f.brows(HAIR, 1.0)
    f.beard("short", HAIR)
    f.hair("short", HAIR)
    hc = f.hp(0, 0.15, 1.2)  # straw hat: the crown sits over the hair, deep enough to swallow it
    sc.ellipsoid(hc, (1.95, 2.05, 1.2), HAT, k=0.2, noise=(0.03, 9, 2), clip=((0, 0, -1), hc + (0, 0, -0.25)))
    sc.brim(hc + (0, 0, -0.25), 3.4, 0.09, droop=0.08, wave=0.12, colour=HAT, k=0.15, noise=(0.03, 9, 2))
    sc.torus(hc + (0, 0, 0.05), (0, 0, 1), 1.92, 0.16, Rv=2.02, colour="#6a4a2a", k=0.06)  # hat band
    sc.torus(hc + (0, 0, -0.05), (0, 0, 1), 1.62, 0.12, colour="#8a3a2a", k=0.05)
    return f


def peasant_woman(sc):
    SKIN, HAIR, DRESS, APRON, SCARF, BASKET = "#e3b896", "#6b3a1e", "#5b6e8a", "#e9e2d0", "#9a4a32", "#a8844a"
    std_material(sc)
    base(sc, ground="#6a6242", grass="#6a8a3a", tufts=[(6, 4, 6, 1.3)], rocks=[(-7, 4, 1.4, 1.1, 0.5)])
    f = Figure(sc, SKIN, build="avg", female=True, head_turn=0.25, head_tilt=0.0)
    robe(sc, f, DRESS, r0=5.0, folds=8, famp=0.35)
    f.shirt(DRESS, thick=0.16, noise=(0.03, 4, 0))
    sc.cone(0, 0.1, 3.05, 20.4, 5.0 + 0.1, 2.6 + 0.1, APRON, folds=8, famp=0.35, expo=1.7, shell=0.1, k=0.1,
            clip=((0, 1, 0), (0, -1.1, 0)), clip2=((0, 0, 1), (0, 0, 18.3)), clipk=0.1)  # apron over the skirt front
    f.belt(18.2, APRON, None, thick=0.22)
    f.arm(R, (-3.8, 0.4, 19.6), (-3.6, -1.0, 16.4), "relaxed", palm=(1, 0, 0))
    f.arm(L, (4.4, 0.2, 19.6), (3.8, -2.2, 18.4), "grip", palm=(0, 0, 1), fwd=(-0.5, -0.8, 0.1))
    for s_ in (R, L):
        f.sleeve(s_, DRESS, thick=0.22, to=0.8, cuff=APRON)
    g = f.J["gripL"]  # basket on the hip, handle in the hand
    bc = g + np.array([0.9, 0.2, -1.6])
    sc.ellipsoid(bc, (1.6, 1.15, 0.95), BASKET, k=0.15, noise=(0.05, 8, 2), clip=((0, 0, 1), bc + (0, 0, 0.55)))
    sc.torus(bc + (0, 0, 0.55), (0, 0, 1), 1.45, 0.12, Rv=1.05, colour=shade(BASKET, 0.8), k=0.05)
    sc.torus(g + (0.6, 0.1, -0.5), (0, 1, 0), 1.0, 0.1, colour=shade(BASKET, 0.8), k=0.05, clip=((0, 0, -1), g + (0, 0, -1.0)))
    for i, (x, y) in enumerate(((-0.6, -0.3), (0.1, 0.4), (0.7, -0.2))):  # apples and a loaf
        sc.sphere(bc + (x, y, 0.7), 0.42, "#b5322a" if i != 1 else "#c98a46", k=0.1, sharp=1.0)
    f.head()
    f.brows(HAIR, 0.8)
    f.hair("short", HAIR)
    hood_up(sc, f, SCARF)  # headscarf
    sc.capsule(f.hp(-0.6, -0.7, -1.9), f.hp(0.6, -0.7, -1.9), 0.25, None, SCARF, k=0.15)  # knot under the chin
    return f


# ---------------------------------------------------------------- children
CHILD_HEAD = 1.38


def _child(sc, skin, nose=0.7, **kw):
    """Children: the adult rig built inside sc.scaled(~0.6), head built inside sc.scaled(CHILD_HEAD, pivot=neck)
    so it is relatively larger; call big_head(f) before scale_joints so J["head"] follows."""
    return Figure(sc, skin, build="slim", nose=nose, **kw)


def big_head(f):
    f.J["head"] = f.J["neck"] + CHILD_HEAD * (f.J["head"] - f.J["neck"])


def child_sword(sc):
    SKIN, HAIR, TUNIC, PANTS, POT = "#8a5a3a", "#1a1210", "#c8742e", "#4a5a6a", "#8e9196"
    std_material(sc); sc.material("metal", POT)
    base(sc, ground="#6a6242", grass="#6a8a3a", tufts=[(-5, 4, 5, 1.1)], rocks=[(6, 4, 1.2, 1.0, 0.4)])
    with sc.scaled(0.6):
        f = _child(sc, SKIN, head_turn=-0.2, head_tilt=-0.1)
        legs(f, STRIDE)
        f.trousers(PANTS, thick=0.2, to=0.55)
        for s_ in (R, L):
            f.foot(s_, LEATHER, 1.1)
        f.torso(colour=TUNIC)
        f.shirt(TUNIC, thick=0.2, noise=(0.03, 4, 0))
        f.belt(17.4, LEATHER, None)
        f.arm(R, (-4.6, -0.4, 21.6), (-4.4, -2.0, 24.6), "grip", palm=(1, 0, 0), fwd=(0, -0.45, 0.9))  # sword aloft
        f.arm(L, (4.6, -0.6, 20.6), (5.6, -2.2, 22.2), "open", palm=(0, -1, 0), fwd=(0.3, -0.3, 0.9))
        for s_ in (R, L):
            f.sleeve(s_, TUNIC, thick=0.2, to=0.6)
        g, d = f.J["gripR"], unit(f.J["gripaxisR"])
        sc.capsule(g - d * 0.6, g + d * 0.6, 0.18, None, WOOD_DK, k=0.04)
        sc.box(g + d * 0.75, (0.7, 0.12, 0.14), 0.05, WOOD_DK, axes=(unit(np.cross(d, (0, 1, 0))), d), k=0.04)
        sc.box(g + d * 3.6, (0.32, 2.8, 0.14), 0.12, WOOD, axes=(unit(np.cross(d, (0, 1, 0))), d), k=0.05)  # wooden blade
        with sc.scaled(CHILD_HEAD, pivot=f.J["neck"]):
            f.head()
            f.brows(HAIR, 0.6)
            f.hair("short", HAIR)
            # a saucepan for a helmet, handle sticking out behind: playing knights
            up = unit(f.hp(0, 0, 1) - f.J["head"])
            pc = f.hp(0, 0.1, 1.45)
            sc.cylinder(pc, up, 1.95, 0.8, 0.2, POT, k=0.1, shell=0.12)
            sc.torus(pc - up * 0.72, up, 1.98, 0.1, colour=POT, k=0.05)  # rolled rim
            h0, h1 = f.hp(-0.6, 1.8, 1.0), f.hp(-1.4, 4.0, 1.5)
            sc.capsule(h0, h1, 0.26, 0.22, "#3a2a20", k=0.08)  # handle
            sc.sphere(h1, 0.3, "#3a2a20", k=0.06)
    big_head(f)
    scale_joints(f, 0.6)
    return f


def child_lantern(sc):
    SKIN, HAIR, DRESS, SHAWL, LIGHT = "#f0c8a8", "#c8862e", "#7a3e5a", "#3d5a4a", "#ffd27a"
    std_material(sc); sc.material("glow", LIGHT)
    base(sc, ground="#575348", rock="#6c675f", rocks=[(-6.5, 4.5, 1.4, 1.1, 0.5)])
    with sc.scaled(0.58):
        f = _child(sc, SKIN, female=True, head_turn=0.15, head_tilt=0.12)
        robe(sc, f, DRESS, r0=4.6, folds=7, famp=0.35)
        f.shirt(DRESS, thick=0.16)
        sc.cone(0, 0.6, 19.0, 24.2, 3.3, 2.4, SHAWL, folds=6, famp=0.3, shell=0.18, expo=1.2, k=0.3,
                clip=((0, -1, 0), (0, -1.2, 0)), clipk=0.2)  # shawl
        f.arm(R, (-3.6, -1.6, 19.4), (-1.4, -3.6, 18.8), "grip", palm=(0, 0, 1), fwd=(0.7, -0.5, 0))
        f.arm(L, (3.6, -1.6, 19.4), (1.4, -3.6, 18.8), "relaxed", palm=(0, 0, 1), fwd=(-0.7, -0.5, 0))
        for s_ in (R, L):
            f.sleeve(s_, SHAWL, thick=0.2, to=0.75)
        g = f.J["gripR"]  # lantern held out in front
        sc.capsule(g + (-0.5, 0, 0), g + (0.5, 0, 0), 0.19, None, IRON, k=0.03)  # handle bar filling the grip
        sc.capsule(g, g + (0, -0.1, -1.0), 0.2, None, IRON, k=0.03)  # >= 0.1 mm after the 0.6 child scale
        lc = g + np.array([0, -0.1, -2.1])
        sc.box(lc + (0, 0, 1.1), (0.8, 0.8, 0.15), 0.08, IRON, k=0.05)
        sc.box(lc + (0, 0, -1.1), (0.8, 0.8, 0.15), 0.08, IRON, k=0.05)
        for x, y in ((-0.7, -0.7), (0.7, -0.7), (-0.7, 0.7), (0.7, 0.7)):
            sc.capsule(lc + (x, y, -1.1), lc + (x, y, 1.1), 0.08, None, IRON, k=0.03)
        sc.box(lc, (0.62, 0.62, 0.95), 0.2, LIGHT, k=0.05, mat="glow")
        with sc.scaled(CHILD_HEAD, pivot=f.J["neck"]):
            f.head()
            f.brows(HAIR, 0.5)
            f.hair("braid", HAIR, length=0.8)
    big_head(f)
    scale_joints(f, 0.58)
    return f


def child_hoop(sc):
    SKIN, HAIR, SHIRT, PANTS, CAP = "#d9a882", "#3a2a1e", "#d8d2c0", "#6a5a44", "#4a4e5a"
    std_material(sc)
    base(sc, ground="#575348", rock="#6c675f", rocks=[(6.5, 4.5, 1.2, 0.9, 0.4)])
    sc.box((0, 1.5, 3.05), (7, 3.0, 0.12), 0.05, "#6a665f", k=0.05)  # cobbles
    with sc.scaled(0.6):
        f = _child(sc, SKIN, head_turn=0.3, head_tilt=0.05, lean=0.12)
        legs(f, STRIDE)
        f.trousers(PANTS, thick=0.2, to=0.6)
        for s_ in (R, L):
            sc.torus(f.J["ankle" + s_] + (0, 0, 0.6), (0, 0, 1), 0.55, 0.12, colour="#d8d2c0", k=0.05)  # socks
            f.foot(s_, LEATHER_DK, 1.15)
        f.torso(colour=SHIRT)
        f.shirt(SHIRT, thick=0.16, noise=(0.03, 4, 0))
        sc.torus(f.t(0, 0.1, 17.4), (0, 0, 1), 1.95 * f.w + 0.3, 0.3, Rv=1.7, colour=PANTS, k=0.15)  # waistband
        braces(sc, f, LEATHER, "#d8c07a", width=0.5)
        f.arm(R, (-4.0, -1.6, 19.4), (-4.2, -4.6, 18.4), "grip", palm=(1, 0, 0), fwd=(0, -0.9, -0.3))
        f.arm(L, (4.2, 0.4, 19.4), (4.6, 1.6, 16.4), "relaxed", palm=(-1, 0, 0))
        for s_ in (R, L):
            f.sleeve(s_, SHIRT, thick=0.2, to=0.5)
        g = f.J["gripR"]  # stick down to the rolling hoop
        hc = np.array([-4.6, -7.0, 7.4])
        sc.capsule(g, hc + (0, 0.6, 1.6), 0.13, 0.1, WOOD, k=0.04)
        sc.torus(hc, (1, 0.15, 0), 4.3, 0.22, colour=WOOD_DK, k=0.05)  # hoop touching the ground
        with sc.scaled(CHILD_HEAD, pivot=f.J["neck"]):
            f.head()
            f.brows(HAIR, 0.6)
            f.hair("short", HAIR)
            # newsboy cap: a soft crown pulled down over the hair and puffed forward, a band, a short stiff peak
            up = unit(f.hp(0, 0, 1) - f.J["head"])
            fw = unit(f.hp(0, -1, 0) - f.J["head"])
            rt = np.cross(fw, up)
            sc.ellipsoid(f.hp(0, -0.2, 1.05), (1.78, 2.1, 1.0), CAP, k=0.2, sharp=0.95, noise=(0.03, 6, 0),
                         clip=(-up, f.hp(0, 0, 0.55)), clipk=0.1)
            sc.torus(f.hp(0, 0.0, 0.62), up, 1.6, 0.14, Rv=1.82, colour=shade(CAP, 0.85), k=0.08)  # band
            peak = unit(fw - up * 0.35)
            sc.ellipsoid(f.hp(0, -1.85, 0.55), (1.15, 0.75, 0.08), shade(CAP, 0.9), axes=(rt, peak), k=0.1, sharp=0.95)
            sc.sphere(f.hp(0, -0.3, 2.02), 0.16, shade(CAP, 0.8), k=0.05)  # button on top
    big_head(f)
    scale_joints(f, 0.6)
    return f


# ---------------------------------------------------------------- kitsune
def kitsune(sc):
    """Seven-tailed fox spirit with white-tipped tails, foxfire at three tips and a red ribbon with a bell."""
    FUR, BELLY, TIP, DARK, FIRE = "#d9772b", "#f3e7d6", "#fbf6ee", "#3a2418", "#8fe6ff"
    std_material(sc); sc.material("satin", FUR, BELLY, TIP); sc.material("glow", FIRE); sc.material("metal", GOLD)
    sc.texture((0.07, 5.0, 1), FUR)
    base(sc, ground="#4f5536", radius=13, grass="#5a7a33", tufts=[(-8, -5, 6, 1.4), (8, 6, 5, 1.2)],
         rocks=[(-8, 6, 1.8, 1.4, 0.8)])
    J = quadruped(sc, 6.2, 6.0, 1.8, FUR, head="wolf", head_size=1.35, leg_r=0.52, paw=DARK, stride=0.7,
                  neck_up=0.75, head_kw=dict(dark="#1a1210", eye="#ffd23a", glow_eyes=True))
    hc = J["head"]
    hf = unit((0, -1, -0.35 + 0.75 * 0.3))
    F = Frame(hc, hf, (0, 0, 1), 1.35)
    for x in (-1, 1):  # big upright fox ears with dark backs
        sc.capsule(F(x * 0.42, -0.1, 0.55), F(x * 0.7, -0.35, 2.1), 0.46, 0.05, FUR, k=0.15)
        sc.capsule(F(x * 0.6, -0.42, 1.4), F(x * 0.7, -0.42, 2.05), 0.25, 0.03, DARK, k=0.08)
    sc.ellipsoid(F(0, 1.2, -0.6), (0.55, 0.9, 0.35), TIP, axes=(F.r, F.f), k=0.2)  # white muzzle and chin
    sc.ellipsoid(J["shoulder"] + (0, -1.5, -0.3), (1.1, 0.9, 1.5), BELLY, k=0.5)  # white chest ruff
    for key in ("fL", "fR", "rL", "rR"):  # dark socks
        p_ = J[key]
        sc.capsule(p_ + (0, 0, 0.6), np.array([p_[0], p_[1] - 0.15, 3.3]), 0.5, 0.5, DARK, k=0.2)
    nk = J["neck"]
    sc.torus(nk + (0, -0.3, -0.2), unit((0, -0.6, 1)), 1.25, 0.16, colour="#b3202a", k=0.06, mat="satin")
    sc.sphere(nk + (0, -1.55, -0.75), 0.32, GOLD, k=0.04, sharp=1.0)
    root = J["hip"] + np.array([0, 1.2, 0.3])
    for i, a in enumerate(np.linspace(-1.0, 1.0, 7)):  # fanned, fluffy tails: thickest in the middle
        dirn = unit(np.array([a * 0.9, 1.0, 1.15 - 0.35 * abs(a)]))
        ln = 7.0 - 1.0 * abs(a)
        side = unit(np.cross(dirn, (0, 0, 1)))
        pts = [root + dirn * ln * t + np.array([0, 0, -0.9 * ln * t * t * 0.15]) + side * a * 0.6 * t * t
               for t in (0, 0.25, 0.5, 0.75, 0.95)]
        sc.chain(pts, [0.45, 0.95, 1.1, 0.95, 0.6], FUR, k=0.25, noise=(0.06, 5, 1))
        tip = pts[-1] + unit(pts[-1] - pts[-2]) * 0.55
        sc.sphere(tip, 0.72, TIP, k=0.35, noise=(0.05, 5, 1))  # white tip
        if i in (0, 3, 6):  # foxfire
            sc.capsule(tip + (0, 0, 0.5), tip + (0, 0.2, 2.2), 0.42, 0.03, FIRE, k=0.2, sharp=0.5, mat="glow")
    return _beast_fig(J)


def aristocrat(sc):
    """Androgynous noble: long brocade coat, lace jabot, breeches and buckled shoes, cane in hand,
    hair in a low ribbon-tied queue; one gloved hand raised in a languid gesture."""
    SKIN, HAIR, COAT, VEST, TRIM, LACE, STOCK, GEM = ("#e8c9b4", "#e4dccd", "#4a2347", "#c9b57a", "#d4a72c",
                                                      "#f3efe4", "#ece6da", "#3fa7c9")
    std_material(sc); sc.material("satin", COAT, VEST, "#1c1414"); sc.material("metal", TRIM); sc.material("gloss", GEM)
    base(sc, ground="#5e5a56", rock="#77726c", rocks=[(7, 5, 1.2, 1.0, 0.3)])
    sc.box((0, 0.5, 3.05), (6.8, 3.6, 0.12), 0.05, "#d8d2c4", k=0.05)  # marble floor
    for x in (-3.4, 0.0, 3.4):
        sc.box((x, 0.5, 3.12), (0.04, 3.6, 0.04), 0.02, "#b8b0a0", k=0.02)
    f = Figure(sc, SKIN, build="slim", head_turn=-0.25, head_tilt=-0.08, nose=0.95, eye="#3a5a7a")
    legs(f, (((-1.5, -0.6, 10.4), (-1.6, -0.6, 4.1), (-0.35, -1, 0)), ((1.6, -0.2, 10.4), (2.0, 0.6, 4.1), (0.6, -1, 0))))
    f.trousers(COAT, thick=0.2, to=0.25, folds=False)  # breeches to the knee
    for s_ in (R, L):
        kn, an = f.J["knee" + s_], f.J["ankle" + s_]
        sc.capsule(kn, an, 0.82, 0.55, STOCK, k=0.2)  # silk stockings
        sc.torus(kn + (an - kn) * 0.08, kn - an, 0.85, 0.12, colour=TRIM, k=0.04)  # knee buckle band
        f.foot(s_, "#1c1414", 1.02)
        q = sc.surface(an + (0, -4.0, -0.6), (0, 1, 0))
        if q is not None:
            sc.box(q + (0, 0.1, 0.1), (0.35, 0.05, 0.25), 0.04, TRIM, k=0.02)  # shoe buckle
    f.torso(colour=VEST)
    f.shirt(VEST, thick=0.18, noise=(0.03, 9, 2))  # brocade waistcoat
    for z in np.arange(17.6, 22.6, 0.6):
        q = sc.surface(f.t(0, -5, z))
        if q is not None:
            sc.sphere(q, 0.11, TRIM, k=0.02, sharp=1.0)
    sc.cone(0, 0.4, 9.6, 22.2, 3.8, 2.45, COAT, folds=7, famp=0.3, shell=0.18, expo=1.4, k=0.3,
            clip=((0, -1, 0), (0, -1.0, 0)), clipk=0.2)  # long coat, open at the front
    # the coat's body: a fitted shell over chest, back and shoulders that the skirts flow out of
    cut = ((0, -1, 0), f.J["chest"] + (0, -1.15, 0))
    w_, th = f.w, 0.32
    sc.ellipsoid(f.J["chest"], (2.4 * w_ + th, 1.55 + th, 2.1 + th), COAT, k=0.7, clip=cut, clipk=0.2)
    sc.ellipsoid(f.t(0, 0.05, 19.4), (1.75 * w_ + th, 1.3 + th, 2.0 + th), COAT, k=0.7, clip=cut, clipk=0.2)
    for s_ in (R, L):
        sc.capsule(f.t(sgn(s_) * 0.7, 0.45, 24.6), f.J["shoulder" + s_] + [0, 0.1, 0.3], 0.72 + th, 0.62 + th, COAT,
                   k=0.5)
    for s_ in (-1, 1):
        sc.ellipsoid(f.t(s_ * 1.15 * w_, 1.35, 22.6), (0.95 * w_ + th, 0.45 + th, 1.25 + th), COAT, k=0.5)
    for s_ in (-1, 1):  # gold-trimmed front edges of the coat
        sc.capsule(f.t(s_ * 1.5, -1.2, 23.0), (s_ * 2.9, -1.15, 9.8), 0.14, None, TRIM, k=0.08)
    sc.torus((0, 0.4, 9.8), (0, 0, 1), 3.75, 0.12, Rv=3.75 / 1.15, colour=TRIM, k=0.08,
             clip=((0, -1, 0), (0, -1.0, 0)), clipk=0.1)
    with sc.detail(0.1):  # lace jabot cascading down the chest
        for i, z in enumerate((23.6, 23.0, 22.4, 21.8)):
            q = sc.surface(f.t(0, -5, z))
            if q is not None:
                sc.ellipsoid(q + (0, -0.15, 0), (0.6 - 0.08 * i, 0.22, 0.38), LACE, k=0.12, noise=(0.04, 8, 2))
        q = sc.surface(f.t(0, -5, 23.4))
        if q is not None:
            sc.sphere(q + (0, -0.4, 0.05), 0.2, GEM, k=0.02, sharp=1.0)  # brooch
    sc.torus(f.J["neck"] + (0, 0.05, -0.15), (0, 0.15, 1), 0.85, 0.2, colour=LACE, k=0.08)
    f.arm(R, (-3.9, 0.2, 19.6), (-3.6, -1.5, 16.6), "grip", palm=(1, 0, 0), fwd=(0.1, -0.5, -0.86))  # on the cane
    f.arm(L, (4.4, -0.8, 20.8), (3.9, -3.1, 22.6), "relaxed", palm=(-0.4, -0.3, 0.85), fwd=(-0.2, -0.6, 0.75))
    for s_ in (R, L):
        f.sleeve(s_, COAT, thick=0.2, to=0.82, cuff=TRIM, flare=0.25)
        w, e = f.J["wrist" + s_], f.J["elbow" + s_]
        sc.torus(w + unit(e - w) * 0.25, w - e, 0.55, 0.2, colour=LACE, k=0.06, noise=(0.04, 8, 2))  # lace cuffs
    g = f.J["gripR"]
    tipc = np.array([g[0] + 0.3, g[1] - 1.6, 3.2])
    sc.capsule(g, tipc, 0.16, 0.13, "#1c1414", k=0.04)  # ebony cane
    sc.sphere(g + unit(g - tipc) * 0.5, 0.34, TRIM, k=0.04, sharp=1.0)
    sc.capsule(tipc, tipc + (0, 0, 0.5), 0.15, None, TRIM, k=0.02)
    f.head()
    f.brows(shade(HAIR, 0.75), 0.6)
    f.hair("ponytail", HAIR, length=0.9)
    sc.torus(f.hp(0, 1.55, -0.9), unit((0, 1, -0.6)), 0.35, 0.14, colour="#1c1414", k=0.04, mat="satin")  # queue ribbon
    for s_ in (-1, 1):
        sc.capsule(f.hp(s_ * 0.2, 1.7, -1.0), f.hp(s_ * 0.35, 2.0, -2.0), 0.12, 0.05, "#1c1414", k=0.04)
    return f


FOLK = {"aristocrat": aristocrat, "fairy": fairy, "redcap": redcap, "demon": demon, "farmer": farmer, "peasant_woman": peasant_woman,
        "child_sword": child_sword, "child_lantern": child_lantern, "child_hoop": child_hoop, "kitsune": kitsune}
