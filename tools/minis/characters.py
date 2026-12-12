"""Character definitions. Each function fills a Scene. Figure faces -Y, its right is -X.

New figures: read GUIDE.md (architecture, API, recipe) and NOTES.md (pitfalls), then register the function in
a module dict that is merged into CHARACTERS at the bottom of this file."""
import numpy as np

from body import Figure, base, sgn, R, L
from scene import unit, shade, perp_frame

GOLD = "#d4a72c"


def wizard(sc):
    SKIN, BEARD = "#5a3823", "#dcd6c8"
    PURPLE, PURPLE_DK, HAT = "#5b2c86", "#3b1c5e", "#4c2474"
    LEATHER, WOOD, BOOT = "#5a3920", "#5e4027", "#33241a"
    sc.material("metal", GOLD); sc.material("glow", "#62e0ff"); sc.material("leather", LEATHER, BOOT)
    sc.material("satin", WOOD)
    base(sc, rocks=[(-6.8, 4.2, 2.2, 1.8, 1.1), (7.8, 4.4, 1.5, 1.2, 0.8), (-8.8, -3.6, 1.1, 1.4, 0.7)])
    f = Figure(sc, SKIN, build="avg", head_tilt=-0.1, nose=1.25)
    for s, x in ((R, -1.35), (L, 1.45)):
        f.J["ankle" + s], f.J["foot" + s] = np.array([x, -0.6, 4.0]), unit((0.2 * np.sign(x), -1, 0))
        f.foot(s, BOOT, 1.1)
    sc.cone(0, 0.1, 3.05, 20.4, 6.2, 2.7, PURPLE, folds=7, famp=0.45, expo=1.7)
    sc.torus((0, 0.1, 3.4), (0, 0, 1), 6.15, 0.3, Rv=6.15 / 1.15, colour=GOLD, k=0.15)
    f.torso(colour=PURPLE, chest=False)
    sc.cone(0, 0.45, 3.1, 23.6, 7.0, 3.15, PURPLE_DK, folds=5, famp=0.5, shell=0.32, expo=1.5,
            clip=((0, -1, 0), (0, -0.3, 0)), clipk=0.3, k=0.4)
    # the cloak rises over the shoulders to the collar instead of stopping flat at shoulder height
    for x in (-1, 1):
        sc.ellipsoid(f.t(x * 2.15, 0.6, 24.15), (2.05, 1.8, 0.8), PURPLE_DK, axes=((x, 0, -0.4), (0, 1, 0)), k=0.5,
                     clip=((0, -1, 0), (0, -0.9, 0)), clipk=0.35)
    sc.ellipsoid(f.t(0, 2.1, 23.0), (3.45, 1.75, 1.65), PURPLE_DK, k=0.8)                    # yoke across the back
    for x in (-1, 1):  # rounds the cloak's top edge into the shoulders
        sc.ellipsoid(f.t(x * 2.6, 1.6, 23.1), (1.3, 1.9, 1.4), PURPLE_DK, k=0.7)
    sc.torus(f.t(0, 0.35, 24.35), (0, 0.15, 1), 1.75, 0.38, Rv=1.45, colour=GOLD, k=0.2)
    f.belt(18.9, LEATHER, GOLD, rw=2.75, ry=2.25)
    sc.box(f.t(2.2, -1.75, 17.8), (0.55, 0.3, 0.7), 0.22, "#6e4a2a", k=0.1)
    # right hand grips the staff, left hand raised casting
    f.arm(R, (-4.3, 1.1, 20.0), (-5.0, -2.4, 20.8), "grip", palm=(1, 0, 0))
    f.sleeve(R, PURPLE, thick=0.22, flare=0.4, to=0.72, cuff=GOLD)
    f.arm(L, (4.7, -1.9, 20.7), (4.3, -4.85, 23.0), "open", palm=(0, -1, 0.3), fwd=(-0.05, -0.4, 0.92))
    f.sleeve(L, PURPLE, thick=0.22, flare=0.4, to=0.72, cuff=GOLD)
    f.head()
    f.beard("long", BEARD)
    f.brows(BEARD, 1.35)
    f.hair("short", BEARD)
    # hat: wide brim sitting high so the face shows, bent crown
    sc.brim(f.hp(0, 0.2, 1.65), 4.7, 0.24, droop=0.028, wave=0.12, colour=HAT, k=0.2)
    sc.chain([f.hp(0, 0.2, 1.5), f.hp(0, 0.45, 3.6), f.hp(0.1, 1.0, 5.4), f.hp(0.15, 2.0, 6.7), f.hp(0.1, 3.3, 7.1)],
             [2.0, 1.55, 1.0, 0.55, 0.2], HAT, k=0.45, noise=(0.06, 4.0, 0))
    sc.torus(f.hp(0, 0.22, 2.05), (0, 0, 1), 1.95, 0.24, colour=GOLD, k=0.1)
    # staff
    sx, sy = f.J["gripR"][0], f.J["gripR"][1]
    pts = [(sx + 0.1 * np.sin(z), sy + 0.08 * np.cos(z * 1.3), z) for z in np.linspace(3.0, 32.5, 7)]
    sc.chain(pts, [0.5, 0.47, 0.46, 0.45, 0.46, 0.5, 0.56], WOOD, k=0.08, noise=(0.035, 7.0, 1))  # grain, not rings
    for z, a in ((11.5, 0.6), (24.0, 3.4)):  # knots off to one side
        sc.ellipsoid((sx + 0.42 * np.cos(a), sy + 0.42 * np.sin(a), z), (0.22, 0.22, 0.4), shade(WOOD, 0.8), k=0.2)
    for a in (0.0, 2.09, 4.19):
        c = np.array([sx, sy, 32.5])
        sc.chain([c, c + (0.85 * np.cos(a), 0.85 * np.sin(a), 1.0), c + (0.4 * np.cos(a), 0.4 * np.sin(a), 2.8)],
                 [0.38, 0.28, 0.1], WOOD, k=0.15)
    sc.octa((sx, sy, 33.9), 0.72, 1.9, "#62e0ff", k=0.1)
    return f




def druid(sc):
    SKIN, HAIR = "#b47c55", "#2e1d12"
    GREEN, MOSS, ROPE, WOOD = "#3f6b3a", "#5a7430", "#c2a36b", "#5b4128"
    LEAF, ORB = "#6f9a3a", "#b6f58a"
    sc.material("glow", ORB); sc.material("satin", WOOD, LEAF); sc.material("leather", "#7a5532", "#6b4a2e")
    base(sc, ground="#5e5236", rocks=[(7.2, 4.8, 1.7, 1.4, 0.9)],
         tufts=[(-6.5, 3.5, 7, 1.6), (6.0, -5.5, 6, 1.4), (-3.5, 8.0, 6, 1.5), (8.5, -1.0, 5, 1.2)])
    sc.capsule((-6.5, -3.1, 3.0), (-6.6, -3.0, 4.4), 0.32, 0.26, "#e8dfc8", k=0.15)   # mushroom
    sc.ellipsoid((-6.6, -3.0, 4.55), (0.95, 0.95, 0.45), "#a8452f", k=0.12, clip=((0, 0, -1), (0, 0, 4.4)))
    f = Figure(sc, SKIN, build="slim", female=True, head_tilt=0.05, head_turn=-0.15, nose=1.05)
    for s, x in ((R, -1.2), (L, 1.25)):
        f.J["ankle" + s], f.J["foot" + s] = np.array([x, -0.4, 4.0]), unit((0.25 * np.sign(x), -1, 0))
        f.foot(s, "#6b4a2e", 1.0)
    # gown: the skirt starts inside the hips (no ledge at the waist) and a fitted bodice flows into it
    sc.cone(0, 0.1, 3.05, 18.2, 5.0, 1.5, GREEN, folds=6, famp=0.4, expo=1.5, k=0.5)
    f.torso(colour=GREEN)
    f.shirt(GREEN, thick=0.18, noise=(0.03, 4, 0))
    # mossy, leafy mantle over the shoulders with the hood bunched behind the neck
    sc.ellipsoid(f.t(0, 0.35, 23.4), (3.35, 2.35, 1.7), MOSS, sharp=0.5, k=0.4, noise=(0.16, 3.6, 0),
                 clip=((0, 0, -1), f.t(0, 0, 22.3)), clipk=0.3)
    sc.torus(f.t(0, 0.75, 24.7), (0, 0.3, 1), 1.55, 0.55, Rv=1.35, colour=MOSS, k=0.3, noise=(0.1, 4.0, 0))
    sc.torus(f.t(0, 0.08, 18.0), (0, 0.05, 1), 1.78, 0.24, Rv=1.5, colour=ROPE, k=0.1, noise=(0.04, 9.0, 2))
    q = sc.surface(f.t(0.9, -6, 17.9))
    sc.chain([q, q + (0.2, -0.25, -1.7), q + (0.1, -0.45, -3.6)], [0.2, 0.18, 0.15], ROPE, k=0.1)
    # satchel on the right hip, strap across the body
    sc.torus(f.t(0, 0.2, 20.6), unit((0.55, 0.05, 0.84)), 2.85, 0.18, Rv=1.9, colour="#7a5532", k=0.12)
    sc.box(f.t(-2.45, -0.6, 16.9), (0.4, 1.05, 0.9), 0.3, "#7a5532", k=0.2)
    # left hand grips the staff; right hand reaches forward, palm down
    f.arm(L, (4.1, 1.0, 19.9), (4.8, -2.0, 20.6), "grip", palm=(-1, 0, 0))
    f.sleeve(L, GREEN, thick=0.18, to=0.92)
    f.arm(R, (-3.9, -1.5, 20.0), (-4.5, -4.5, 19.5), "open", palm=(0, 0, -1), fwd=(-0.2, -0.97, -0.1))
    f.sleeve(R, GREEN, thick=0.18, to=0.92)
    f.head()
    f.hair("braid", HAIR)
    f.brows(HAIR, 0.8)
    sc.torus(f.hp(0, 0.15, 0.95), unit((0, -0.25, 1)), 1.6, 0.16, Rv=1.85, colour=WOOD, k=0.08)  # circlet
    for a in np.linspace(-0.9, 0.9, 5):
        p = f.hp(1.6 * np.sin(a), 0.15 - 1.85 * np.cos(a), 1.1 + 0.1 * abs(a))
        sc.ellipsoid(p, (0.35, 0.12, 0.55), LEAF, k=0.08, axes=((np.cos(a), np.sin(a), 0), (0, 0, 1)))
    # gnarled staff, spiral top cradling a glowing orb, leaves
    g = f.J["gripL"][:2]
    pts = [(g[0] + 0.15 * np.sin(z * 0.9), g[1] + 0.12 * np.cos(z * 1.1), z) for z in np.linspace(3.0, 30.5, 7)]
    sc.chain(pts, [0.5, 0.47, 0.46, 0.45, 0.46, 0.49, 0.52], WOOD, k=0.08, noise=(0.035, 7.0, 1))
    top = np.array([g[0], g[1], 30.5])
    spiral = [top + (1.0 * np.cos(t), 1.0 * np.sin(t), 0.55 * t) for t in np.linspace(0, 4.2, 9)]
    sc.chain(spiral, list(np.linspace(0.45, 0.15, 9)), WOOD, k=0.2)
    sc.sphere(top + (0, 0, 1.35), 0.82, ORB, sharp=1.0, k=0.1)
    for a, z in ((0.5, 29.6), (2.4, 29.9), (4.2, 29.4), (1.4, 31.9)):
        c = np.array([g[0] + 0.7 * np.cos(a), g[1] + 0.7 * np.sin(a), z])
        sc.ellipsoid(c, (0.4, 0.13, 0.75), LEAF, k=0.1, axes=((np.cos(a), np.sin(a), 0.4), (-np.sin(a), np.cos(a), 0)))
    return f


def brawler(sc):
    SKIN, BEARD = "#3a2419", "#15100c"
    RED, SASH, WRAP = "#8a2424", "#d39b2a", "#e6dcc8"
    sc.material("satin", SASH, RED)  # silk sash and trousers
    base(sc, ground="#6a6158", rocks=[(-7.5, -4.5, 1.6, 1.3, 0.7), (6.5, 6.0, 2.0, 1.5, 0.9)])
    f = Figure(sc, SKIN, build="muscular", head_tilt=0.12, lean=0.06, nose=1.3, drop=0.6)
    f.leg(R, (-2.9, 1.3, 10.2), (-3.5, 2.2, 4.1), foot=(-0.35, -1, 0))
    f.leg(L, (2.6, -1.9, 10.4), (3.1, -2.6, 4.1), foot=(0.25, -1, 0))
    f.trousers(RED, thick=0.45, to=0.82)
    for s in (R, L):  # ankle wraps
        kn, an = f.J["knee" + s], f.J["ankle" + s]
        sc.capsule(an, an + (kn - an) * 0.22, 0.62, 0.66, WRAP, sharp=0.9, k=0.15, noise=(0.05, 7.0, 2))
    f.torso()
    sc.torus(f.t(0, 0.1, 17.9), (0, 0.06, 1), 2.45, 0.42, Rv=1.85, colour=SASH, k=0.15, noise=(0.04, 5, 2))
    sc.chain([f.t(1.6, -1.6, 17.6), f.t(2.1, -1.9, 15.6), f.t(2.4, -1.95, 13.4)], [0.38, 0.3, 0.22], SASH, k=0.15)
    # guard: right fist by the chin, left fist leading
    f.arm(R, (-4.3, -0.9, 19.7), (-2.7, -3.5, 22.7), "fist", palm=(1, 0, 0))
    f.arm(L, (4.4, -2.6, 21.0), (3.0, -5.9, 23.2), "fist", palm=(-1, 0, 0))
    for s in (R, L):
        f.wraps(s, WRAP, upto=0.55)
        w, e = f.J["wrist" + s], f.J["elbow" + s]
        fw = (w - e) / np.linalg.norm(w - e)
        n_ = np.array((1.0, 0, 0) if s == R else (-1.0, 0, 0))
        n_ = unit(n_ - fw * n_.dot(fw))
        sc.box(w + fw * 0.45, (0.5, 0.42, 0.24), 0.14, WRAP, axes=(np.cross(fw, n_), fw), sharp=0.9, k=0.08,
               noise=(0.02, 8, 2))  # palm band, shaped to the palm (knuckles stay bare)
    f.head()
    f.beard("short", BEARD)
    f.brows(BEARD, 1.1)
    return f


def elf_longbow(sc):
    # a wood-elf archer: fair skin, golden hair, green
    # eyes, a forest-green cloak over brown leathers
    SKIN, HAIR, EYE = "#e9c9ad", "#d9b25e", "#3f7a4a"
    CLOAK, ARMOUR, PANTS, BOOT = "#3d5a2e", "#6a4a2c", "#4e4a34", "#3a2a1c"
    WOOD, SILVER, LEATHER = "#6a4a2a", "#c3c7cf", "#4a3420"
    GEM = "#3fae5a"
    sc.material("metal", SILVER, "#cfcfd6"); sc.material("gloss", GEM); sc.material("leather", LEATHER, BOOT, ARMOUR)
    sc.material("satin", WOOD)
    base(sc, ground="#55603e", grass="#5a7a33", rock="#6c675f",
         rocks=[(7.0, 5.0, 1.6, 1.2, 0.8), (-7.6, -3.2, 1.3, 1.1, 0.6)])
    for (x, y) in ((-5.1, 4.9), (5.8, -3.9)):  # woodland toadstools
        sc.capsule((x, y, 3.0), (x + 0.1, y, 4.2), 0.18, 0.14, "#eae2d0", k=0.1)
        sc.ellipsoid((x + 0.1, y, 4.3), (0.6, 0.6, 0.25), "#a8642e", k=0.1, clip=((0, 0, -1), (0, 0, 4.2)))
    f = Figure(sc, SKIN, build="slim", female=True, elf=True, head_turn=0.3, head_tilt=-0.04, nose=0.85, eye=EYE,
               lips="#b8786a")
    f.leg(R, (-1.4, 0.1, 10.4), (-1.6, 0.5, 4.1), foot=(-0.2, -1, 0))
    f.leg(L, (1.5, -0.9, 10.5), (1.9, -1.1, 4.1), foot=(0.4, -1, 0))
    f.trousers(PANTS, thick=0.16)
    f.boots(BOOT, height=0.8, cuff=SILVER)
    f.torso(colour=ARMOUR)
    f.shirt(ARMOUR, thick=0.14)
    sc.cone(0, 0.1, 13.8, 17.6, 2.8, 2.2, ARMOUR, folds=8, famp=0.15, expo=1.0, k=0.3)  # armoured skirt
    sc.torus(f.t(0, 0.1, 13.95), (0, 0, 1), 2.78, 0.1, Rv=2.42, colour=SILVER, k=0.05)
    f.belt(17.6, LEATHER, SILVER)
    # cloak with a jewelled clasp; hood down at the shoulders
    sc.cone(0, 0.5, 3.4, 23.8, 6.2, 3.0, CLOAK, folds=6, famp=0.45, shell=0.3, expo=1.35,
            clip=((0, -1, 0), (0, -0.6, 0)), clipk=0.3, k=0.4)
    sc.torus(f.t(0, 0.55, 24.5), (0, 0.35, 1), 1.75, 0.6, Rv=1.5, colour=CLOAK, k=0.3, noise=(0.06, 4, 0))
    clasp = f.t(1.3, -1.5, 23.9)
    sc.cylinder(clasp, (0, 1, 0), 0.42, 0.08, 0.04, SILVER, k=0.05)
    sc.sphere(clasp + (0, -0.12, 0), 0.16, GEM, k=0.03)
    # quiver on the back
    qa, qb = np.array([1.6, 2.7, 16.0]), np.array([-1.5, 3.1, 25.0])
    sc.capsule(qa, qb, 0.85, 0.85, LEATHER, k=0.2)
    sc.torus(qb, qb - qa, 0.85, 0.12, colour=SILVER, k=0.05)
    qd = (qb - qa) / np.linalg.norm(qb - qa)
    for o in ((0.3, 0, 0), (-0.3, 0.1, 0), (0, -0.3, 0), (0.05, 0.3, 0)):
        st = qb + np.array(o)
        sc.capsule(st, st + qd * 1.6, 0.11, None, WOOD, k=0.05)
        sc.box(st + qd * 1.4, (0.05, 0.3, 0.38), 0.03, "#e2dccb", axes=(np.cross(qd, (1, 0, 0)), qd), k=0.04)
    # bow held low in the left hand, through the grip; right hand holds an arrow pointing down
    f.arm(L, (4.0, -0.6, 19.9), (4.7, -2.4, 16.8), "grip", palm=(-1, 0, 0))
    f.sleeve(L, ARMOUR, thick=0.12, to=0.8)
    gx, gy, gz = f.J["gripL"]
    bow = [(gx, gy + 1.25, gz + 9.3), (gx, gy + 0.15, gz + 6.3), (gx, gy - 0.2, gz + 2.9), (gx, gy, gz),
           (gx, gy - 0.2, gz - 2.9), (gx, gy + 0.15, gz - 6.3), (gx, gy + 1.25, gz - 9.2)]
    sc.chain(bow, [0.13, 0.22, 0.27, 0.34, 0.27, 0.22, 0.13], WOOD, k=0.15)
    for tip in (bow[0], bow[-1]):
        sc.sphere(tip, 0.2, SILVER, k=0.05)
    sc.capsule(bow[0], bow[-1], 0.14, None, "#cfcfd6", k=0.05)
    f.arm(R, (-3.8, 0.1, 19.8), (-3.5, -2.8, 18.4), "grip", palm=(1, 0, 0))
    f.sleeve(R, ARMOUR, thick=0.12, to=0.8)
    g, ax = f.J["gripR"], f.J["gripaxisR"]
    a0, a1 = g + ax * 3.6, g - ax * 6.0
    sc.capsule(a0, a1, 0.12, None, WOOD, k=0.05)
    ad = unit(a1 - a0)
    sc.octa(a1 + ad * 0.4, 0.28, 1.8, SILVER, k=0.05)
    sc.box(a0 + ad * 0.3, (0.05, 0.3, 0.42), 0.03, "#e2dccb", axes=(np.cross(ad, (1, 0, 0)), ad), k=0.04)
    f.head()
    f.hair("short", HAIR)
    f.hair("ponytail", HAIR, length=1.2)
    f.brows(HAIR, 0.7)
    return f


def barbarian(sc):
    SKIN, HAIR = "#a8644a", "#6a2c14"
    LEATHER, LEATHER_DK, FUR, STEEL, WOOD = "#6b4426", "#4a2e1a", "#8a7660", "#a9adb3", "#5e4027"
    sc.material("metal", STEEL); sc.material("leather", LEATHER, LEATHER_DK); sc.material("satin", WOOD)
    base(sc, ground="#6b6052", rocks=[(-7.6, 4.6, 2.3, 1.8, 1.2), (7.9, -4.2, 1.4, 1.2, 0.8), (5.5, 7.2, 1.0, 0.9, 0.6)])
    f = Figure(sc, SKIN, build="muscular", head_tilt=0.08, nose=1.15)
    f.leg(R, (-2.4, 0.3, 10.4), (-2.9, 0.8, 4.1), foot=(-0.3, -1, 0))
    f.leg(L, (2.5, -1.0, 10.4), (3.0, -1.4, 4.1), foot=(0.3, -1, 0))
    for s in (R, L):  # fur boots with leather straps
        kn, an = f.J["knee" + s], f.J["ankle" + s]
        sc.capsule(an - (0, 0, 0.2), an + (kn - an) * 0.45, 0.72, 0.82, FUR, sharp=0.6, k=0.25, noise=(0.12, 5, 0))
        f.foot(s, LEATHER_DK, 1.15)
        for t in (0.15, 0.32):
            p = an + (kn - an) * t
            sc.torus(p, kn - an, 0.84, 0.1, colour=LEATHER_DK, k=0.05)
    f.torso()
    # wide belt, round buckle, loincloth panels
    c = f.belt(17.3, LEATHER, None, thick=0.5, rw=2.5, ry=1.85)
    sc.cylinder(c + (0, -2.3, 0), (0, 1, 0), 0.6, 0.12, 0.08, STEEL, k=0.05)
    sc.box(f.t(0, -1.75, 14.9), (1.05, 2.0, 0.12), 0.08, LEATHER, axes=((1, 0, 0), unit((0, -0.12, -1))), k=0.3,
           noise=(0.04, 3, 0))
    sc.box(f.t(0, 1.85, 14.9), (1.1, 2.0, 0.12), 0.08, LEATHER, axes=((1, 0, 0), unit((0, 0.12, -1))), k=0.3)
    # crossed chest straps with a ring, fur over the left shoulder
    for sx in (-1, 1):
        sc.torus(f.t(0, 0.2, 21.2), unit((sx * 0.62, 0.02, 0.78)), 2.95, 0.17, Rv=1.98, colour=LEATHER_DK, k=0.1)
    sc.torus(f.t(0, -1.95, 21.6), (0, 1, 0), 0.32, 0.1, colour=STEEL, k=0.04)
    sc.ellipsoid(f.t(2.5, 0.3, 24.2), (2.0, 1.9, 1.15), FUR, sharp=0.5, k=0.35, noise=(0.18, 4.0, 0))
    # two-handed axe held across the body: hands oriented to the haft, haft run through both grips
    d0 = unit((0.55, -0.04, 0.83))
    fr, fl = unit((0.3, -0.85, 0.2)), unit((-0.2, -0.9, 0.3))
    f.arm(R, (-4.8, 0.0, 19.4), (-3.6, -2.3, 16.9), "grip", palm=np.cross(d0, fr), fwd=fr)
    f.arm(L, (3.6, -2.0, 19.8), (0.8, -2.9, 21.8), "grip", palm=np.cross(fl, d0), fwd=fl)
    gr, gl = f.J["gripR"], f.J["gripL"]
    d = unit(gl - gr)
    A, B = gr - d * 1.6, gl + d * 7.4
    sc.capsule(A - d * 1.0, B + d * 0.6, 0.3, 0.32, WOOD, k=0.1, noise=(0.02, 8, 2))
    sc.capsule(gr - d * 0.6, gr + d * 1.2, 0.35, None, LEATHER_DK, k=0.05, noise=(0.03, 9, 2))
    for s_ in (R, L):
        f.wraps(s_, LEATHER, upto=0.6)
    perp = unit((-d[2], 0, d[0]))
    if perp[0] < 0:
        perp = -perp
    sc.box(B, (0.45, 0.65, 0.45), 0.12, STEEL, axes=(perp, d), k=0.08)
    sc.ellipsoid(B + perp * 1.75, (2.0, 2.4, 0.22), STEEL, axes=(perp, d), k=0.15,
                 clip=(-perp, B + perp * 0.45), clipk=0.1)
    sc.capsule(B - perp * 0.3, B - perp * 1.3, 0.3, 0.06, STEEL, k=0.08)
    f.head()
    f.hair("long", HAIR, length=1.0)
    f.beard("braided", HAIR)
    f.brows(HAIR, 1.4)
    if sc.scheme == "winter":  # layout branch (paint only): blue woad across the eyes and slashed on the thighs
        WOAD = "#2a4c8c"
        back = f.hp(0, 0, 0) - f.hp(0, -1, 0)  # looking from in front of the face toward it
        with sc.tag("warpaint"):
            sc.daub([f.hp(-1.5, -3, 0.25), f.hp(1.5, -3, 0.25)], back, WOAD, width=0.5)
            for x in (-0.6, 0.6):  # two drips down from the band over the cheeks
                sc.daub([f.hp(x, -3, 0.0), f.hp(x * 1.2, -3, -0.9)], back, WOAD, width=0.22)
            for x in (-2.6, 2.6):  # three slashes down each thigh
                for dz in (0.0, 0.9, 1.8):
                    sc.daub([f.t(x - 0.7, -6, 13.2 - dz), f.t(x + 0.7, -6, 12.6 - dz)], (0, 1, 0), WOAD, width=0.3,
                            spacing=0.08)
    return f


def thief(sc):
    SKIN, HAIR = "#d9a982", "#16110e"
    HOOD, JERKIN, PANTS, BOOT, MASK = "#1f4a4d", "#2b2f36", "#3a3530", "#1f1a17", "#24272c"
    LEATHER, ROPE, STEEL = "#5a3a22", "#b8a47a", "#b9bec4"
    sc.material("metal", STEEL); sc.material("leather", LEATHER, BOOT, JERKIN)
    base(sc, ground="#575049", rocks=[(-6.5, -5.0, 2.0, 1.4, 0.35), (-2.5, -8.4, 1.8, 1.3, 0.3), (2.3, 7.4, 2.1, 1.5, 0.3),
                                      (6.5, 4.0, 1.7, 1.6, 0.3), (7.4, -3.5, 1.5, 1.2, 0.3), (-7.5, 3.2, 1.6, 1.8, 0.3)],
         rock="#77716a")
    f = Figure(sc, SKIN, build="slim", lean=0.14, drop=1.4, head_tilt=0.12, head_turn=0.35)
    f.leg(R, (-1.6, 1.4, 9.3), (-1.8, 3.2, 4.4), foot=(-0.1, -1, -0.2))
    f.leg(L, (1.7, -2.6, 9.8), (1.9, -2.6, 4.1), foot=(0.3, -1, 0))
    f.trousers(PANTS, thick=0.2)
    f.boots(BOOT, height=0.7, cuff=LEATHER)
    f.torso(colour=JERKIN)
    f.shirt(JERKIN, thick=0.18, noise=(0.03, 4, 0))
    # jerkin: short skirt below the belt, raised collar, laced front
    sc.cone(0, 0.15, 14.6, 17.4, 2.45, 2.15, JERKIN, folds=6, famp=0.1, shell=0.14, expo=1.0, lean=(0, -0.35), k=0.3)
    sc.torus(f.J["neck"] + (0, 0.1, -0.15), (0, 0.15, 1), 1.0, 0.24, colour=JERKIN, k=0.2)
    def front(x, z):
        return sc.surface(f.t(x, -5, z))
    with sc.detail(0.06):
        for z in np.arange(18.2, 23.6, 0.55):
            for sx in (-1, 1):  # crossed lacing
                sc.capsule(front(-0.28 * sx, z), front(0.28 * sx, z + 0.5), 0.07, None, ROPE, k=0.03, sharp=1.0)
    # baldric with throwing knives
    sc.torus(f.t(0, 0.15, 20.8), unit((-0.62, 0.02, 0.78)), 2.85, 0.13, Rv=1.85, colour=LEATHER, k=0.08)
    for i in range(3):
        q = front(0.9 + 0.35 * i, 22.7 - 0.45 * i)
        with sc.detail(0.06):
            sc.box(q + (0, -0.12, 0), (0.09, 0.06, 0.42), 0.02, STEEL, axes=(unit((1, 0, 0.8)), unit((-0.8, 0, 1))),
                   k=0.02, sharp=1.0)
    c = f.belt(16.9, LEATHER, STEEL)
    for p in ((1.9, -0.9, -0.5), (-1.6, -1.2, -0.6)):
        sc.box(c + p, (0.42, 0.32, 0.5), 0.18, LEATHER, k=0.12)
    sc.torus(c + (-2.25, 0.5, -0.9), (1, 0, 0.15), 0.95, 0.24, colour=ROPE, k=0.12, noise=(0.04, 10, 2))
    sc.box(c + (2.3, 0.4, -1.7), (0.2, 0.25, 1.2), 0.1, LEATHER, axes=((1, 0, 0), unit((0, 0.3, -1))), k=0.1)
    # capelet over the shoulders and a fitted hood (face left open)
    sc.cone(0, 0.35, 18.2, 24.6, 4.3, 1.6, HOOD, folds=6, famp=0.3, shell=0.22, expo=1.3, lean=(0, -1.2),
            clip=((0, -1, -0.15), (0, -1.0, 21)), clipk=0.3, k=0.35)
    # hood: opening tilted so the peak overhangs the brow and it opens wide under the chin
    opening = unit(f.hp(0, -1, -0.55) - f.J["head"])
    sc.ellipsoid(f.hp(0, 0.2, 0.35), (1.85, 2.2, 2.1), HOOD, shell=0.18, k=0.25, sharp=0.95,
                 clip=(opening, f.hp(0, -1.4, 0.35)), clip2=((0, 0, -1), f.hp(0, 0, -1.35)), clipk=0.15)
    sc.capsule(f.hp(0, 1.7, 0.6), f.hp(0, 2.5, -1.1), 0.55, 0.2, HOOD, k=0.4)
    sc.torus(f.hp(0, 0.35, -1.55), (0, 0.2, 1), 1.45, 0.42, Rv=1.6, colour=HOOD, k=0.3)
    # arms: right low with a reverse-grip dagger, left forward for balance
    f.arm(R, (-3.7, -0.4, 17.8), (-3.9, -2.7, 15.4), "grip", palm=(1, 0, 0))
    f.sleeve(R, JERKIN, thick=0.14, to=0.8)
    f.wraps(R, LEATHER, upto=0.55)  # leather bracer
    g, bd = f.J["gripR"], -f.J["gripaxisR"]
    sc.capsule(g - bd * 0.75, g + bd * 0.5, 0.15, None, LEATHER, k=0.05)
    sc.sphere(g - bd * 0.85, 0.2, STEEL, k=0.05)
    sc.box(g + bd * 0.65, (0.55, 0.12, 0.1), 0.05, STEEL, axes=((1, 0, 0), bd), k=0.05)
    sc.ellipsoid(g + bd * 2.0, (0.3, 1.35, 0.08), STEEL, axes=((1, 0, 0), bd), k=0.05)
    f.arm(L, (3.9, -2.4, 19.0), (3.3, -5.3, 19.8), "open", palm=(0, 0, -1), fwd=(-0.15, -1, 0.05))
    f.sleeve(L, JERKIN, thick=0.14, to=0.8)
    f.wraps(L, LEATHER, upto=0.55)
    f.head()
    f.brows(HAIR, 0.8)
    hp = f.hp
    with sc.detail(0.1):  # a dark fringe swept out from under the hood
        for a_, b_, r in (((-1.0, -1.1, 1.3), (0.2, -1.47, 0.95), 0.2), ((-0.45, -1.22, 1.38), (0.75, -1.42, 0.98), 0.18),
                          ((0.95, -1.08, 1.25), (1.22, -0.98, 0.62), 0.17)):
            sc.capsule(hp(*a_), hp(*b_), r, r * 0.5, HAIR, sharp=0.97, k=0.1)
    mask_up = unit(f.hp(0, -0.35, 1) - f.J["head"])  # cloth over nose and jaw, below the eyes
    with sc.detail(0.1):
        # sized from the head: wraps jaw, chin and the jaw angles with clearance, so nothing pokes through
        sc.ellipsoid(f.hp(0, -0.62, -1.05), (1.52, 1.48, 1.3), MASK, k=0.04, sharp=0.97,
                     clip=(mask_up, f.hp(0, -1.4, -0.42)), clipk=0.08)
        for s_ in (-1, 1):  # cloth gathered over the cheeks into the hood
            sc.ellipsoid(f.hp(s_ * 1.05, -0.35, -0.8), (0.55, 0.9, 0.75), MASK, k=0.1, sharp=0.97,
                         clip=(mask_up, f.hp(0, -1.4, -0.42)), clipk=0.08)
    return f


def soldier(sc):
    """Urban-fantasy rifleman, c.1930: brown service dress, reddish armour pads, Sam Browne belt, puttees, peaked cap,
    bolt-action rifle at port arms, scabbarded bayonet at the left hip (hilt up). Arcane touch: a
    warded cap badge and rune-etched bayonet hilt in teal."""
    SKIN, HAIR = "#b98a60", "#1a1512"
    WOOL, WOOL_DK, KHAKI, LEATHER, BOOT = "#6b4a2b", "#523720", "#7a6244", "#4e2f1a", "#2a1c14"
    TROUSERS = "#564432"  # breeches a darker, greyer wool than the tunic (palettes/legion.py TROUSERS)
    BRASS, STEEL, WOOD, RED, ARCANE = "#c49a3a", "#5c6066", "#6e4524", "#8c2a22", "#3fc6b4"
    PAD, PAD_DK = "#9a3f2a", "#62251a"  # reddish armour pads
    sc.material("metal", BRASS, STEEL); sc.material("glow", ARCANE); sc.material("leather", LEATHER, PAD, PAD_DK)
    sc.material("gloss", BOOT); sc.material("satin", WOOD, RED, "#2f4f8a", "#d8c36a")  # polished boots, ribbons
    base(sc, ground="#55524d", rim="#2a2724", rock="#7a756d",
         rocks=[(-7.0, 4.5, 1.6, 1.2, 0.3), (6.8, 5.6, 1.4, 1.1, 0.25), (7.6, -3.6, 1.1, 0.9, 0.25)])
    sc.box((0.0, 2.0, 3.05), (7.0, 2.4, 0.12), 0.05, "#6a665f", k=0.05)  # flagstones
    f = Figure(sc, SKIN, build="avg", head_turn=-0.15, head_tilt=0.03)
    f.leg(R, (-1.7, -0.2, 10.4), (-2.0, 0.2, 4.1), foot=(-0.25, -1, 0))
    f.leg(L, (1.8, -0.5, 10.4), (2.1, -0.2, 4.1), foot=(0.25, -1, 0))
    # breeches flared at the thigh, wool puttees spiralled up the shins, ankle boots
    f.trousers(TROUSERS, thick=0.22, to=0.35)
    for sd in (R, L):
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        sc.ellipsoid(hip + (kn - hip) * 0.45 + (sgn(sd) * 0.55, 0, 0), (1.25, 1.2, 2.0), TROUSERS, k=0.6, sharp=0.75)
        ax = unit(kn - an)
        for t in np.linspace(0.12, 0.78, 8):
            sc.torus(an + (kn - an) * t, unit(ax + (0.18 if (t * 10) % 2 < 1 else -0.18, 0.12, 0)),
                     0.55 + 0.25 * t, 0.12, colour=KHAKI, sharp=0.85, k=0.12)
    f.boots(BOOT, height=0.14)
    # tunic with skirts to mid-thigh, red collar tabs, brass buttons, pocket flaps, medal ribbons
    f.torso(colour=WOOL)
    f.shirt(WOOL, thick=0.2, noise=(0.025, 4, 0))
    sc.cone(0, 0.1, 14.6, 17.8, 2.55, 2.3, WOOL, folds=5, famp=0.08, shell=0.16, expo=1.0, k=0.3)
    sc.torus(f.t(0, 0.3, 24.3), (0, 0.15, 1), 1.0, 0.32, Rv=0.95, colour=WOOL, k=0.2)
    for sx in (-1, 1):
        sc.box(f.t(sx * 0.6, -0.55, 24.2), (0.22, 0.08, 0.17), 0.05, RED, k=0.05, sharp=1.0)
    def front(x, z, out=0.0):  # point on the tunic front (probed), pushed `out` toward the viewer
        q = sc.surface(f.t(x, -5, z))
        return q + (0, -out, 0)
    for z in (23.0, 21.8, 20.6, 19.4, 18.3):
        sc.sphere(front(0.0, z, 0.02), 0.15, BRASS, sharp=1.0, k=0.03)
    for sx in (-1, 1):
        sc.box(front(sx * 1.25, 22.4, 0.05), (0.6, 0.1, 0.26), 0.06, WOOL_DK, k=0.06)  # breast pocket flaps
        sc.sphere(front(sx * 1.25, 22.35, 0.15), 0.12, BRASS, sharp=1.0, k=0.03)
    for i, c_ in enumerate((RED, "#2f4f8a", "#d8c36a")):  # ribbon bar over the left pocket
        sc.box(front(1.25 + (i - 1) * 0.3, 22.95, 0.05), (0.14, 0.07, 0.1), 0.02, c_, sharp=1.0, k=0.02)
    # Sam Browne: belt, brass buckle, cross strap over the right shoulder
    c = f.belt(17.6, LEATHER, BRASS, thick=0.34)
    sc.torus(f.t(0, 0.2, 21.0), unit((-0.6, 0.02, 0.8)), 2.95, 0.12, Rv=1.95, colour=LEATHER, k=0.08)
    for p in ((-1.6, -1.25, -0.45), (1.6, -1.25, -0.45), (-0.55, -1.75, -0.45)):  # ammunition pouches
        sc.box(c + p, (0.42, 0.28, 0.42), 0.12, LEATHER, k=0.08)
        sc.sphere(c + p + (0, -0.3, 0.25), 0.07, BRASS, sharp=1.0, k=0.02)
    # bayonet in its scabbard at the left hip, hilt up behind the frog
    fwd_tilt = unit((0.15, -0.35, -1))
    hilt = c + (2.25, 0.55, -0.1)
    sc.box(hilt + fwd_tilt * 0.6, (0.22, 0.12, 0.45), 0.08, LEATHER, axes=((1, 0, 0), fwd_tilt), k=0.06)  # frog
    sc.capsule(hilt + fwd_tilt * 0.9, hilt + fwd_tilt * 5.6, 0.2, 0.1, BOOT, k=0.04, sharp=1.0)  # scabbard
    sc.sphere(hilt + fwd_tilt * 5.7, 0.13, STEEL, k=0.03, sharp=1.0)
    sc.box(hilt + fwd_tilt * 0.75, (0.42, 0.09, 0.08), 0.04, STEEL, axes=((1, 0, 0), fwd_tilt), k=0.03, sharp=1.0)
    sc.capsule(hilt + fwd_tilt * 0.7, hilt - fwd_tilt * 0.6, 0.15, 0.14, WOOD, k=0.03, sharp=1.0)
    sc.sphere(hilt - fwd_tilt * 0.7, 0.17, STEEL, k=0.03, sharp=1.0)
    sc.point(hilt - fwd_tilt * 0.05 + (0, -0.15, 0), ARCANE, 1.0)
    # rifle at port arms: hands oriented to the stock, rifle run through both grips
    d0 = unit((0.55, -0.04, 0.83))
    fr, fl = unit((0.3, -0.85, 0.2)), unit((-0.2, -0.9, 0.3))
    f.arm(R, (-4.3, 0.2, 19.6), (-3.2, -2.3, 17.0), "grip", palm=np.cross(d0, fr), fwd=fr)
    f.arm(L, (3.4, -1.9, 20.0), (0.8, -2.9, 22.0), "grip", palm=np.cross(fl, d0), fwd=fl)
    for sd in (R, L):
        f.sleeve(sd, WOOL, thick=0.1, to=0.9, cuff=WOOL_DK)
    for sd in (R, L):  # reddish armour pads: two-lame pauldrons, forearm bracers, knee cops
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        o = np.array([sgn(sd), 0, 0])
        sc.ellipsoid(sh + o * 0.45 + (0, 0, 0.1), (1.5, 1.45, 1.05), PAD, shell=0.12, k=0.12, sharp=0.95,
                     clip=((0, 0, -1), sh + (0, 0, -0.15)), clip2=(-o, sh - o * 0.55), clipk=0.08)
        sc.ellipsoid(sh + o * 0.6 + (0, 0, -0.35), (1.45, 1.4, 1.1), PAD_DK, shell=0.12, k=0.1, sharp=0.95,
                     clip=((0, 0, -1), sh + (0, 0, -0.85)), clip2=((0, 0, 1), sh + (0, 0, -0.1)), clipk=0.08)
        a = unit(wr - el)
        sc.ellipsoid(el + (wr - el) * 0.45, (0.85, 0.85, 0.36 * np.linalg.norm(wr - el)), PAD, axes=perp_frame(a),
                     shell=0.1, k=0.1, sharp=0.95)
        for t in (0.25, 0.65):
            sc.torus(el + (wr - el) * t, a, 0.92 - 0.12 * t, 0.07, colour=LEATHER, k=0.04, sharp=1.0)
        kn = f.J["knee" + sd]
        sc.ellipsoid(kn + (0, -0.45, 0.1), (0.95, 0.7, 1.1), PAD, shell=0.13, k=0.12, sharp=0.95,
                     clip=((0, 1, 0), kn + (0, -0.15, 0)), clipk=0.08)
        sc.sphere(kn + (0, -1.2, 0.1), 0.16, STEEL, sharp=1.0, k=0.04)  # rivet boss
    for sd in (R, L):  # tassets hanging from the belt over the outer thighs
        hip = f.J["hip" + sd]
        dwn = unit((sgn(sd) * 0.12, -0.25, -1))
        top = sc.surface(hip + (sgn(sd) * 1.0, -5, 0.3)) + (0, -0.15, 0)
        sc.box(top + dwn * 1.25, (0.9, 1.25, 0.1), 0.08, PAD, axes=(unit((1, sgn(sd) * 0.5, 0)), dwn),
               k=0.15, sharp=0.95)
        sc.sphere(top + dwn * 0.35, 0.12, STEEL, sharp=1.0, k=0.03)
    for sd in (R, L):  # epaulettes with a brass pip, sat on the shoulder top
        sh = f.J["shoulder" + sd]
        top = sc.surface(sh + (-sgn(sd) * 0.3, 0, 4), (0, 0, -1))
        sc.box(top, (0.95, 0.42, 0.1), 0.06, WOOL_DK, k=0.15)
        sc.sphere(top + (sgn(sd) * 0.5, 0, 0.1), 0.13, BRASS, sharp=1.0, k=0.03)
    gr, gl = f.J["gripR"], f.J["gripL"]
    d = unit(gl - gr)
    dn = unit(np.array([0.0, -1.0, 0.0]) - d * d[1])  # underside (trigger guard, magazine) faces out
    side = np.cross(d, dn)
    ax = (side, d)
    sc.capsule(gr - d * 0.4, gr + d * 1.1, 0.3, 0.33, WOOD, k=0.08)  # wrist of the stock
    sc.box(gr - d * 2.2 + dn * 0.4, (0.32, 1.75, 0.6), 0.15, WOOD, axes=ax, k=0.25)  # butt stock, deepening to the heel
    sc.box(gr - d * 3.9 + dn * 0.5, (0.35, 0.12, 0.72), 0.06, STEEL, axes=ax, k=0.04, sharp=1.0)  # butt plate
    sc.box(gr + d * 1.9 - dn * 0.1, (0.26, 0.95, 0.26), 0.08, STEEL, axes=ax, k=0.05, sharp=1.0)  # receiver
    sc.capsule(gr + d * 1.2 - dn * 0.2, gr + d * 1.0 - dn * 0.2 - side * 0.75, 0.08, None, STEEL, k=0.02, sharp=1.0)
    sc.sphere(gr + d * 1.0 - dn * 0.2 - side * 0.82, 0.15, STEEL, k=0.02, sharp=1.0)  # bolt knob
    sc.box(gr + d * 2.0 + dn * 0.45, (0.2, 0.45, 0.3), 0.06, STEEL, axes=ax, k=0.05, sharp=1.0)  # magazine
    sc.torus(gr + d * 1.3 + dn * 0.42, side, 0.26, 0.07, colour=STEEL, k=0.02, sharp=1.0)  # trigger guard
    sc.capsule(gr + d * 1.6 + dn * 0.1, gr + d * 7.6 + dn * 0.06, 0.32, 0.27, WOOD, k=0.08)  # fore-stock
    sc.capsule(gr + d * 2.4 - dn * 0.2, gr + d * 7.7 - dn * 0.16, 0.2, 0.18, WOOD, k=0.05)  # handguard
    sc.capsule(gr + d * 7.0 - dn * 0.05, gr + d * 9.8 - dn * 0.05, 0.13, 0.12, STEEL, k=0.03, sharp=1.0)  # barrel
    for t in (4.6, 7.4):
        sc.torus(gr + d * t, d, 0.33, 0.07, colour=STEEL, k=0.02, sharp=1.0)  # barrel bands
    sc.box(gr + d * 9.55 - dn * 0.22, (0.06, 0.12, 0.12), 0.03, STEEL, axes=ax, k=0.02, sharp=1.0)  # foresight
    sc.box(gr + d * 2.9 - dn * 0.34, (0.15, 0.25, 0.1), 0.04, STEEL, axes=ax, k=0.02, sharp=1.0)  # rear sight
    sc.capsule(gr - d * 2.8 + dn * 0.95, gr + d * 4.6 + dn * 0.55, 0.08, None, LEATHER, k=0.03)  # sling
    # head: short dark hair under a peaked cap with a warded badge
    f.head()
    f.brows(HAIR, 0.9)
    f.hair("short", HAIR)
    up = f.hp(0, 0, 1) - f.J["head"]
    sc.cylinder(f.hp(0, 0.05, 1.1), up, 1.8, 0.4, 0.15, WOOL_DK, k=0.15)  # band
    sc.ellipsoid(f.hp(0, 0.25, 1.75), (2.1, 2.3, 0.62), WOOL, k=0.25)  # stiffened crown, wider than the band
    vis = unit(f.hp(0, -1, -0.45) - f.J["head"])
    sc.ellipsoid(f.hp(0, -1.75, 0.8), (1.45, 1.0, 0.08), BOOT, axes=((1, 0, 0), vis), k=0.08, sharp=1.0,
                 clip=(-vis, f.hp(0, -1.45, 0.85)), clipk=0.05)  # visor
    sc.ellipsoid(f.hp(0, -1.85, 1.3), (0.38, 0.1, 0.38), BRASS, k=0.04, sharp=1.0)  # badge
    sc.point(f.hp(0, -1.97, 1.3), ARCANE, 1.0)
    return f


def trooper(sc):
    """Military sci-fi trooper: olive plate armour over black fatigues, closed helmet with a wraparound
    dark visor and rebreather, power pack, bullpup carbine at low ready (pistol grip in the right hand,
    left hand under the handguard)."""
    UNDER, ARMOR, ARMOR_DK, STRIPE = "#1a1d24", "#22315a", "#151d36", "#a9bedf"  # the Squad's palette
    GUN, GUN_LT, VISOR, LAMP, LENS = "#2a2d32", "#474c54", "#0f151d", "#7fdcff", "#56d8ff"
    sc.material("metal", GUN, GUN_LT); sc.material("gloss", VISOR); sc.material("glow", LAMP, LENS)
    sc.material("satin", ARMOR, ARMOR_DK, STRIPE)
    base(sc, ground="#4f4d48", rock="#6f6a62", rocks=[(-7.2, 4.0, 1.8, 1.4, 0.9), (6.9, 5.2, 1.3, 1.1, 0.6)])
    sc.box((5.5, -4.5, 3.4), (1.2, 0.9, 0.5), 0.2, "#5a5650", axes=((0.8, 0.6, 0), (-0.6, 0.8, 0)), k=0.1)  # debris
    f = Figure(sc, UNDER, build="muscular", drop=0.5, head_turn=0.12, head_tilt=0.1)
    sc.material("matte", UNDER)
    hs = 1.1
    f.leg(R, (-2.0, -0.4, 9.9), (-2.5, 1.0, 4.1), foot=(-0.35, -1, 0))
    f.leg(L, (2.0, -2.0, 10.2), (2.4, -1.8, 4.1), foot=(0.2, -1, 0))
    f.torso(chest=False)  # no sculpted pecs/abs under the plate

    def plate(c, r, n, cut, colour=ARMOR, axes=None, th=0.16, k=0.1):
        """Armour plate: an ellipsoid shell keeping only the side toward n (cut = depth of the cut plane)."""
        n = unit(n)
        sc.ellipsoid(c, r, colour, axes=axes, shell=th, k=k, sharp=0.95, clip=(-n, np.asarray(c) + n * cut), clipk=0.05)

    def cplate(a_, b_, ra, rb, n, cut, colour=ARMOR, th=0.14):
        """Tapered armour plate following a limb: capsule shell keeping the side toward n."""
        n = unit(n)
        m_ = (np.asarray(a_) + b_) / 2
        sc.capsule(a_, b_, ra, rb, colour, shell=th, k=0.1, sharp=0.95, clip=(-n, m_ + n * cut), clipk=0.05)

    # torso armour: chest and back plates, segmented abdomen, belt with pouches
    ch = f.J["chest"]
    plate(ch + (0, -0.1, 0.1), (2.75, 2.0, 2.35), (0, -1, 0), 0.2)
    plate(ch + (0, 0.25, 0.1), (2.7, 1.9, 2.35), (0, 1, 0), 0.4)
    sc.box(ch + (0, -2.15, 0.2), (0.18, 0.2, 1.4), 0.1, ARMOR_DK, k=0.15)  # sternum ridge
    for row, z in enumerate((19.9, 18.9)):
        for sx in (-1, 1):
            q = sc.surface(f.t(sx * 0.65, -5, z))
            sc.box(q + (0, 0.05, 0), (0.6, 0.2, 0.42), 0.12, ARMOR, k=0.08, sharp=0.95)
    c = f.belt(17.4, ARMOR_DK, GUN_LT, thick=0.4)
    for p_ in ((-1.7, -1.2, -0.3), (1.7, -1.2, -0.3), (2.35, 0.5, -0.3), (-2.35, 0.5, -0.3)):
        sc.box(c + p_, (0.45, 0.35, 0.5), 0.12, ARMOR_DK, k=0.08)
    # power pack
    sc.box(f.t(0, 2.6, 21.6), (1.7, 0.75, 2.0), 0.4, ARMOR_DK, k=0.2)
    for i in range(3):
        sc.box(f.t(-0.7 + 0.7 * i, 3.35, 21.4), (0.12, 0.08, 1.3), 0.05, GUN, k=0.03, sharp=1.0)  # vents
    sc.point(f.t(1.25, 3.4, 22.9), LAMP)
    # arms: carbine at low ready; hands posed to the weapon, then the weapon run through the grips
    d = unit((0.12, -1, -0.2))
    u = unit(np.array([0, 0, 1.0]) - d * d[2])
    g = unit(u - d * 0.25)                       # pistol grip axis, raked back
    gr = np.array([-1.3, -3.0, 19.6])            # where the right hand closes on the grip
    nR, fR = unit(np.cross(g, d)), d
    f.arm(R, (-4.2, 0.3, 20.2), gr - fR * 0.95 * hs - nR * 0.42 * hs, "grip", palm=nR, fwd=fR)
    P0 = f.J["gripR"] + f.J["gripaxisR"] * 0.85   # bore line, above the grip
    gl = P0 + d * 3.1                             # support hand on the (now longer) handguard
    nL, fL = u, unit(np.cross(d, u))
    f.arm(L, (2.9, -3.1, 20.1), gl - fL * 0.95 * hs - nL * 0.42 * hs, "grip", palm=nL, fwd=fL)
    for sd in (R, L):  # sleeves, pauldrons, upper-arm plates, vambraces
        f.sleeve(sd, UNDER, thick=0.12, to=0.85)
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        o = np.array([sgn(sd), 0, 0])
        a = unit(el - sh)
        plate(sh + o * 0.45 + (0, 0, 0.3), (1.6, 1.5, 0.95), o * 0.6 + (0, 0, 1), -0.1, th=0.16)  # pauldron
        plate(sh + o * 0.75 + (0, 0, -0.35), (1.4, 1.4, 0.8), o, 0.15, th=0.14,
              colour=STRIPE if sd == L else ARMOR_DK)                                            # lame (unit colour)
        cplate(sh + a * 1.6, el - a * 0.45, 1.0, 0.85, o + (0, -0.4, 0), -0.25, colour=ARMOR_DK)
        b = unit(wr - el)
        sc.capsule(el + b * 0.9, wr - b * 0.35, 0.78, 0.66, ARMOR, k=0.1, sharp=0.95)  # vambrace
        sc.sphere(el - a * 0.1, 0.62, ARMOR_DK, k=0.1, sharp=0.95)                   # elbow cop
    # legs: thigh plates, knee pads, shin guards, armoured boots
    for sd in (R, L):
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        th_ = unit(kn - hip); sh_ = unit(an - kn)
        cplate(hip + (kn - hip) * 0.15, kn - (kn - hip) * 0.15, 1.62, 1.1, (sgn(sd) * 0.6, -1, 0), -0.2)
        sc.box(kn + (0, -0.75, 0.1), (0.62, 0.35, 0.7), 0.25, ARMOR_DK, k=0.12, sharp=0.95)
        cplate(kn + (an - kn) * 0.18, an + (kn - an) * 0.3, 0.95, 0.72, (0, -1, 0), -0.15)
        f.foot(sd, ARMOR_DK, 1.18)
        sc.capsule(an - (0, 0, 0.2), an + (kn - an) * 0.25, 0.78, 0.8, ARMOR_DK, k=0.2, sharp=0.95)
    # carbine (bullpup: magazine behind the grip, optic on top), heroically oversized: ~1.5x long, chunky
    v = np.cross(d, u)
    ax = (v, d)
    sc.box(P0 - d * 0.6, (0.42, 3.0, 0.68), 0.2, GUN, axes=ax, k=0.06, sharp=1.0)               # receiver
    sc.box(P0 - d * 3.65 - u * 0.05, (0.44, 0.16, 0.85), 0.08, GUN_LT, axes=ax, k=0.04, sharp=1.0)  # butt pad
    sc.box(P0 - d * 2.0 - u * 1.2, (0.28, 0.5, 0.8), 0.1, GUN_LT, axes=(v, unit(d + u * 0.3)), k=0.04, sharp=1.0)  # mag
    sc.capsule(P0 - u * 0.35, f.J["gripR"] - f.J["gripaxisR"] * 0.65, 0.24, 0.22, GUN, k=0.06, sharp=1.0)  # pistol grip
    sc.torus(P0 + d * 0.55 - u * 0.66, v, 0.32, 0.07, colour=GUN, k=0.02, sharp=1.0)              # trigger guard
    sc.box(P0 + d * 3.8, (0.36, 1.4, 0.44), 0.15, GUN_LT, axes=ax, k=0.06, sharp=1.0)            # handguard
    for i in range(4):  # cooling slots along the handguard
        sc.box(P0 + d * (3.3 + 0.5 * i) + v * 0.4, (0.06, 0.16, 0.2), 0.03, None, axes=ax, op="s", k=0.02)
    sc.capsule(P0 + d * 5.0, P0 + d * 7.1, 0.18, None, GUN, k=0.03, sharp=1.0)                     # barrel
    sc.box(P0 + d * 7.25, (0.27, 0.45, 0.27), 0.07, GUN_LT, axes=ax, k=0.03, sharp=1.0)           # muzzle brake
    sc.box(P0 + u * 0.98 + d * 0.3, (0.26, 1.05, 0.3), 0.1, GUN, axes=ax, k=0.04, sharp=1.0)      # optic
    sc.point(P0 + u * 0.98 + d * 1.37, LENS)
    for i in range(7):
        sc.box(P0 + u * 0.68 + d * (-2.2 + 0.45 * i), (0.32, 0.09, 0.07), 0.02, GUN, axes=ax, k=0.02, sharp=1.0)  # rail
    # helmet: dome, wraparound visor, brow, jaw rebreather, ear modules, antenna, sensor lamps
    hp = f.hp
    hf = unit(hp(0, -1, 0) - f.J["head"])
    with sc.dense(1.6):
        sc.ellipsoid(hp(0, 0.2, 0.35), (1.85, 2.05, 1.95), ARMOR, k=0.2, sharp=0.95,
                     clip=((0, 0, -1), hp(0, 0, -0.9)), clipk=0.15)                                     # dome
        sc.ellipsoid(hp(0, 0.95, -1.05), (1.65, 1.05, 0.85), ARMOR, k=0.3, sharp=0.95)                 # neck guard
        with sc.detail(0.08):
            sc.ellipsoid(hp(0, 0.1, -0.05), (1.98, 2.22, 0.55), VISOR, k=0.04, sharp=1.0,
                         clip=(-hf, hp(0, -0.55, 0)), clipk=0.05)                                       # wraparound visor
        sc.torus(f.J["neck"] + (0, 0.1, 0.2), (0, 0.15, 1), 1.05, 0.35, colour=ARMOR_DK, k=0.2, sharp=0.95)  # neck seal
        sc.capsule(hp(-1.3, -1.6, 0.62), hp(1.3, -1.6, 0.62), 0.17, None, ARMOR_DK, k=0.12, sharp=0.95)  # brow
        for sx in (-1, 1):
            side_fwd = unit(hp(sx * 0.6, -1, 0) - f.J["head"])
            sc.box(hp(sx * 0.95, -1.15, -0.95), (0.5, 0.6, 0.45), 0.22, ARMOR, axes=(np.cross(side_fwd, (0, 0, 1)), side_fwd),
                   k=0.12, sharp=0.95)                                                                  # cheek plates
            sc.cylinder(hp(sx * 1.9, 0.1, -0.05), (1, 0, 0), 0.5, 0.12, 0.1, ARMOR_DK, k=0.06)          # ear module
        sc.box(hp(0, -1.75, -0.95), (0.42, 0.35, 0.45), 0.16, GUN_LT, axes=((1, 0, 0), hf), k=0.1, sharp=1.0)  # rebreather
        for z in (-0.8, -0.95, -1.1):
            sc.box(hp(0, -2.1, z), (0.3, 0.12, 0.03), 0.02, None, axes=((1, 0, 0), hf), op="s", k=0.02)   # grille slots
        sc.capsule(hp(-2.0, 0.3, 0.3), hp(-2.2, 0.9, 3.6), 0.07, 0.04, GUN, k=0.05, sharp=1.0)          # antenna
        for t_ in (0.0, 0.3):
            q = sc.surface(hp(-2.8, -0.2 - t_, -0.05), (1, 0, 0))
            if q is not None:
                sc.point(q, LAMP)
        for x in (-1.25, -1.1, 1.1, 1.25):  # amber HUD glints at the visor's edges
            q = sc.surface(hp(x, -3.2, 0.05), -hf)
            if q is not None:
                sc.point(q, LAMP)
    return f


CHARACTERS = {"wizard": wizard, "druid": druid, "brawler": brawler, "elf_longbow": elf_longbow,
              "barbarian": barbarian, "thief": thief, "lg_soldier": soldier,
              "sq_trooper": trooper}

from characters2 import MORE  # noqa: E402

CHARACTERS.update(MORE)

from squad import SQUAD  # noqa: E402

CHARACTERS.update(SQUAD)

from folk import FOLK  # noqa: E402
from legion import LEGION  # noqa: E402
from raiders import RAIDERS  # noqa: E402

CHARACTERS.update(FOLK)
CHARACTERS.update(LEGION)
CHARACTERS.update(RAIDERS)
from beasts import BEASTS  # noqa: E402
CHARACTERS.update(BEASTS)
from horde import HORDE  # noqa: E402
CHARACTERS.update(HORDE)
from troupe import TROUPE  # noqa: E402
CHARACTERS.update(TROUPE)
from oddities import ODDITIES  # noqa: E402
CHARACTERS.update(ODDITIES)
from horrors import HORRORS  # noqa: E402
CHARACTERS.update(HORRORS)
from specialists import SPECIALISTS  # noqa: E402
CHARACTERS.update(SPECIALISTS)
from saints import SAINTS  # noqa: E402
CHARACTERS.update(SAINTS)
from creatures import CREATURES  # noqa: E402
CHARACTERS.update(CREATURES)
from variants import VARIANTS  # noqa: E402
CHARACTERS.update(VARIANTS)
from mounts import MOUNTS  # noqa: E402
CHARACTERS.update(MOUNTS)
from machines import MACHINES  # noqa: E402
CHARACTERS.update(MACHINES)
from vehicles import VEHICLES  # noqa: E402
CHARACTERS.update(VEHICLES)
from marines import MARINES  # noqa: E402
CHARACTERS.update(MARINES)
from rustbots import RUSTBOTS  # noqa: E402
CHARACTERS.update(RUSTBOTS)
from elementals import ELEMENTALS  # noqa: E402
CHARACTERS.update(ELEMENTALS)
from cultists import CULTISTS  # noqa: E402
CHARACTERS.update(CULTISTS)
from gothic import GOTHIC  # noqa: E402
CHARACTERS.update(GOTHIC)
from fae import FAE  # noqa: E402
CHARACTERS.update(FAE)
from cambrian import CAMBRIAN  # noqa: E402
CHARACTERS.update(CAMBRIAN)
from fairies import FAIRIES  # noqa: E402
CHARACTERS.update(FAIRIES)
from bards import BARDS  # noqa: E402
CHARACTERS.update(BARDS)
from skeletons import SKELETONS  # noqa: E402
CHARACTERS.update(SKELETONS)
from druids import DRUIDS  # noqa: E402
CHARACTERS.update(DRUIDS)
from martial import MARTIAL  # noqa: E402
CHARACTERS.update(MARTIAL)
from support import SUPPORT  # noqa: E402
CHARACTERS.update(SUPPORT)
from heavy import HEAVY  # noqa: E402
CHARACTERS.update(HEAVY)
from assault import ASSAULT  # noqa: E402
CHARACTERS.update(ASSAULT)
from kobolds import KOBOLDS  # noqa: E402
CHARACTERS.update(KOBOLDS)
from elfarmy import ELF_ARMY  # noqa: E402
CHARACTERS.update(ELF_ARMY)
from greenskins import GREENSKINS  # noqa: E402
CHARACTERS.update(GREENSKINS)
from mushrooms import MUSHROOMS  # noqa: E402
CHARACTERS.update(MUSHROOMS)
from blobs import BLOBS  # noqa: E402
CHARACTERS.update(BLOBS)
from succubi import SUCCUBI  # noqa: E402
CHARACTERS.update(SUCCUBI)
from engineers import ENGINEERS  # noqa: E402
CHARACTERS.update(ENGINEERS)
from hypnotists import HYPNOTISTS  # noqa: E402
CHARACTERS.update(HYPNOTISTS)
from selkies import SELKIES  # noqa: E402
CHARACTERS.update(SELKIES)
from captives import CAPTIVES  # noqa: E402
CHARACTERS.update(CAPTIVES)
from hostages import HOSTAGES  # noqa: E402
CHARACTERS.update(HOSTAGES)
from skelarmy import SKELARMY  # noqa: E402
CHARACTERS.update(SKELARMY)
from wasteland import WASTELAND  # noqa: E402
CHARACTERS.update(WASTELAND)
from outriders import OUTRIDERS  # noqa: E402
CHARACTERS.update(OUTRIDERS)
from wanderers import WANDERERS  # noqa: E402
CHARACTERS.update(WANDERERS)
from fillers import FILLERS  # noqa: E402
CHARACTERS.update(FILLERS)
from pikemen import PIKEMEN  # noqa: E402
CHARACTERS.update(PIKEMEN)
from spearmen import SPEARMEN  # noqa: E402
CHARACTERS.update(SPEARMEN)
from heavies import HEAVIES  # noqa: E402
CHARACTERS.update(HEAVIES)
from gnomes import GNOMES  # noqa: E402
CHARACTERS.update(GNOMES)
from riders import RIDERS  # noqa: E402
CHARACTERS.update(RIDERS)
from powerarmour import POWER_ARMOUR  # noqa: E402
CHARACTERS.update(POWER_ARMOUR)
from crews_b import CREWS_B  # noqa: E402
CHARACTERS.update(CREWS_B)
from crews_a import CREWS_A  # noqa: E402
CHARACTERS.update(CREWS_A)
from chainsaws import CHAINSAWS  # noqa: E402
CHARACTERS.update(CHAINSAWS)
from neanderthals import NEANDERTHALS  # noqa: E402
CHARACTERS.update(NEANDERTHALS)
from butchers import BUTCHERS  # noqa: E402
CHARACTERS.update(BUTCHERS)
from skyborne import SKYBORNE  # noqa: E402
CHARACTERS.update(SKYBORNE)
from wildbeasts import WILDBEASTS  # noqa: E402
CHARACTERS.update(WILDBEASTS)
from tombfolk import TOMBFOLK  # noqa: E402
CHARACTERS.update(TOMBFOLK)
from quarterstaffs import QUARTERSTAFFS  # noqa: E402
CHARACTERS.update(QUARTERSTAFFS)
from correspondents import CORRESPONDENTS  # noqa: E402
CHARACTERS.update(CORRESPONDENTS)
from aliens import ALIENS  # noqa: E402
CHARACTERS.update(ALIENS)
from pirates import PIRATES  # noqa: E402
CHARACTERS.update(PIRATES)
from whips import WHIPS  # noqa: E402
CHARACTERS.update(WHIPS)
from linetroops import LINETROOPS  # noqa: E402
CHARACTERS.update(LINETROOPS)
from pirates_crew import PIRATES_CREW  # noqa: E402
CHARACTERS.update(PIRATES_CREW)
from polearms_b import POLEARMS_B  # noqa: E402
CHARACTERS.update(POLEARMS_B)
from risen import RISEN  # noqa: E402
CHARACTERS.update(RISEN)
from creatures3 import CREATURES3  # noqa: E402
CHARACTERS.update(CREATURES3)
from polearms_a import POLEARMS_A  # noqa: E402
CHARACTERS.update(POLEARMS_A)
from devout import DEVOUT  # noqa: E402
CHARACTERS.update(DEVOUT)
from gorgons import GORGONS  # noqa: E402
CHARACTERS.update(GORGONS)
