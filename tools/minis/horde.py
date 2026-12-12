"""Humanoid monsters and oddballs: witch, crowfolk, orcs, goblins, kobolds, fish person, hammer dwarf,
eyestalk warlock, ant person. See GUIDE.md."""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from monsters import Frame, tail, beast_head
from scene import unit, shade, perp_frame
from characters2 import (std_material, sword, shaft, pointy_ears, grin, legs, arm_staff, robe, cape, hood_up,
                         round_shield, blade_frame, plate, IDLE, WIDE, STRIDE, IRON, STEEL, BRASS, GOLD, WOOD,
                         WOOD_DK, LEATHER, LEATHER_DK, BONE, IVORY, SILVER)
from squad import place_hand
from beasts import toes, claw, bez, limb, hit, TEETH, MOUTH


def grip_axes(side, d, hint):
    """Finger direction and palm normal so a closed hand's grip axis runs along d (palm toward hint)."""
    d = unit(d)
    hint = np.asarray(hint, float)
    n = unit(hint - d * np.dot(hint, d))
    fwd = np.cross(n, d) if side == R else np.cross(d, n)
    return fwd, n


def hold_shaft(f, side, g, d, hint, pole=None, style="grip"):
    fwd, n = grip_axes(side, d, hint)
    place_hand(f, side, g, fwd, n, style, pole=pole)


def mushrooms(sc, spots, cap="#a8281e", stem="#e6dcc8"):
    for (x, y, h) in spots:
        sc.capsule((x, y, 2.9), (x, y, 3.0 + h), 0.22, 0.18, stem, k=0.1)
        sc.ellipsoid((x, y, 3.05 + h), (0.7 * h / 1.2, 0.7 * h / 1.2, 0.35), cap, k=0.1,
                     clip=((0, 0, -1), (0, 0, 3.0 + h)))


def skirt(sc, f, colour, z0, z1, r0, r1, cy=0.1, k=0.35, **kw):
    """A skirt/robe cone whose top follows the torso (lean, drop, twist) so it joins the body all the way round.
    z1 is in rig coordinates (before drop); the hem stays put at z0."""
    top = f.t(0, cy, z1)
    sc.cone(0, cy, z0, top[2], r0, r1, colour, lean=(top[0], top[1] - cy), k=k, **kw)


def leaned_robe(sc, f, colour, r0=5.0, folds=8, famp=0.45, trim=None, feet=None):
    """robe() with its top tapered into the chest and leaning with the torso (no shelf at the back)."""
    for s, x in ((R, -1.3), (L, 1.4)):
        f.J["ankle" + s], f.J["foot" + s] = np.array([x, -0.6, 4.0]), unit((0.2 * np.sign(x), -1, 0))
        f.foot(s, feet or LEATHER_DK, 1.05)
    skirt(sc, f, colour, 3.05, 21.4, r0, 1.75 * f.w, folds=folds, famp=famp, expo=1.7, k=0.5)
    if trim:
        sc.torus((0, 0.1, 3.4), (0, 0, 1), r0 - 0.05, 0.25, Rv=(r0 - 0.05) / 1.15, colour=trim, k=0.15)
    f.torso(colour=colour, chest=False)


def leaned_cape(sc, f, colour, z0=4.0, r0=5.6, collar=True, r1=3.0, y=0.6):
    """cape() whose top sits on the (leaning) back, with the front cut by a plane that leans with the torso."""
    top = f.t(0, y, 24.0)
    bot = np.array([0, y + max(0.0, f.lean) * 1.5, z0])  # the hem hangs behind, the top rides the shoulders
    a = top - bot
    sc.cone(bot[0], bot[1], z0, top[2], r0, r1, colour, folds=6, famp=0.45, shell=0.28, expo=1.35,
            lean=(a[0], a[1]), k=0.4, clip=(unit((0, -a[2], a[1])), f.t(0, -0.35, 20.0)), clipk=0.3)
    if collar:
        sc.torus(f.t(0, 0.45, 24.4), (0, 0.3 - f.lean, 1), 1.75, 0.5, Rv=1.5, colour=colour, k=0.3)


# ---------------------------------------------------------------- witch
def witch(sc):
    """Hunched hag with a rusty sickle, clawing at the viewer, grinning too wide."""
    SKIN, HAIR, DRESS, SHAWL, HAT, EYE = "#b9b49a", "#d8d4cc", "#2c2430", "#463a3a", "#1e1a22", "#9dff4a"
    std_material(sc); sc.material("glow", EYE)
    base(sc, ground="#3f3a32", rock="#5a544a", rocks=[(-7, 4.5, 1.6, 1.3, 0.7)])
    mushrooms(sc, [(5.5, 3.5, 1.2), (6.4, 2.6, 0.8), (-5.0, -4.5, 1.0)])
    sc.ellipsoid((5.8, -4.6, 3.4), (0.7, 0.85, 0.65), BONE, k=0.1)  # a small skull
    f = Figure(sc, SKIN, build="slim", female=True, lean=0.3, head_tilt=0.2, head_turn=0.15, nose=1.9, eye=EYE)
    leaned_robe(sc, f, DRESS, r0=4.9, folds=9, famp=0.6)
    sc.cone(0, 0.1, 3.05, 7.5, 5.2, 4.4, DRESS, folds=13, famp=0.7, expo=1.2, k=0.3, noise=(0.18, 1.6, 0))  # rags
    leaned_cape(sc, f, SHAWL, z0=13.0, r0=4.3, collar=False)
    # shawl hood fallen back onto the shoulders: a thick cowl wrapping the neck, blended into the shawl
    nk = f.J["neck"]
    sc.torus(f.t(0, 0.35, 23.9), (0, 0.45 - f.lean, 1), 2.05, 0.62, Rv=1.75, colour=SHAWL, k=0.4, noise=(0.05, 4, 0))
    sc.ellipsoid(nk + (0, 1.6, -0.2), (1.7, 1.0, 1.25), SHAWL, k=0.6, noise=(0.05, 4, 0))  # bunched behind the neck
    place_hand(f, R, f.J["shoulderR"] + (-0.6, -5.6, 1.6), (0.1, -0.55, 0.85), (0, -1, 0.25), "open",
               pole=(-1, 0.4, -0.7))  # clawing hand reaching out
    hold_shaft(f, L, f.J["shoulderL"] + (1.4, -2.4, -5.6), (0.05, -0.35, 1), (-1, 0, 0), pole=(1, 0.5, -0.4))
    for s_ in (R, L):
        f.sleeve(s_, DRESS, thick=0.24, flare=0.5, to=0.82)
    g, s = f.J["gripL"], unit(f.J["gripaxisL"])
    sc.capsule(g - s * 0.7, g + s * 0.85, 0.17, None, WOOD_DK, k=0.04)
    w = unit(np.array([0, -1.0, 0]) - s * s[1])  # sickle blade curls forward from the top of the handle
    c = g + s * 0.9 + w * 1.15
    arc = [c - w * 1.15 * np.cos(a) + s * 1.15 * np.sin(a) for a in np.linspace(0, np.pi * 1.15, 8)]
    sc.chain(arc, list(np.linspace(0.2, 0.08, 8)), "#6e6a62", k=0.04, sharp=1.0, mat="metal")
    sc.point(arc[-1], "#5a0e10")
    f.head()
    f.brows(HAIR, 1.3)
    f.hair("long", HAIR, length=1.1)
    for a in (0.5, 1.4, 2.4, 3.6, 4.5, 5.5):  # wild stray locks
        d = np.array([np.cos(a), np.sin(a) * 0.7 + 0.4, 0.2])
        sc.chain([f.hp(d[0] * 1.3, d[1] * 1.3, 0.6), f.hp(d[0] * 2.3, d[1] * 2.0, 0.2), f.hp(d[0] * 2.9, d[1] * 2.4, -0.9)],
                 [0.2, 0.13, 0.07], HAIR, k=0.1)
    grin(sc, f, width=0.74, lift=0.3)
    sc.sphere(f.hp(0.3, -1.98, -0.2), 0.15, SKIN, k=0.06)  # warts
    sc.sphere(f.hp(-0.35, -1.5, -1.5), 0.13, SKIN, k=0.06)
    hc = f.hp(0, 0.1, 1.45)  # battered pointed hat, the tip flopping back
    sc.brim(hc, 3.3, 0.12, droop=0.06, wave=0.25, colour=HAT, k=0.15, noise=(0.05, 3, 0))
    sc.chain([hc, f.hp(0, 0.3, 3.1), f.hp(0.2, 0.9, 4.6), f.hp(0.6, 2.0, 5.5), f.hp(1.2, 2.8, 5.2)],
             [1.55, 1.1, 0.68, 0.36, 0.14], HAT, k=0.3)
    sc.torus(hc + (0, 0, 0.18), unit(f.hp(0, 0, 1) - f.J["head"]), 1.55, 0.14, colour="#4a1e2a", k=0.05)
    nk = f.J["neck"] + np.array([0, -0.2, -0.4])
    for a in np.linspace(-2.2, 2.2, 9):  # necklace of little bones
        sc.capsule(nk + (np.sin(a) * 1.45, -np.cos(a) * 1.25, -0.5 - 0.3 * np.cos(a)),
                   nk + (np.sin(a) * 1.5, -np.cos(a) * 1.3, -0.95 - 0.3 * np.cos(a)), 0.12, None, BONE, k=0.05)
    return f


# ---------------------------------------------------------------- crowfolk
def crowfolk(sc):
    """Crow-headed wanderer in a cloak of feathers, one wing-sleeve flung wide, a staff hung with stolen shinies."""
    FEATH, FEATH_HI, BEAK, LEG, EYE = "#16161c", "#2c2e3e", "#2b2a28", "#3a3634", "#d8a820"
    std_material(sc); sc.material("gloss", BEAK, EYE); sc.material("satin", FEATH, FEATH_HI)
    sc.texture((0.07, 5.0, 1), FEATH, FEATH_HI)
    base(sc, ground="#4d4a40", rocks=[(-6.5, 4.5, 1.6, 1.2, 0.8)], tufts=[(6, 4, 5, 1.2)])
    f = Figure(sc, LEG, build="slim", lean=0.12, head_turn=-0.3, head_tilt=0.08)
    for s_, kn, an in ((R, (-1.2, -0.8, 10.6), (-1.4, 0.2, 5.0)), (L, (1.3, -1.6, 10.4), (1.5, -1.2, 5.0))):
        f.leg(s_, kn, an, grounded=False)
        a = np.asarray(an, float)
        c = np.array([a[0], a[1] - 0.2, 3.35])
        sc.capsule(a, c, 0.32, 0.26, LEG, k=0.1, noise=(0.03, 8, 2))
        toes(sc, c, (sgn(s_) * 0.25, -1, 0), 3, 0.5, 1.3, 0.2, LEG, "#1a1816", claw_len=0.5)
        sc.capsule(c, c + (0, 0.9, -0.05), 0.18, 0.12, LEG, k=0.08)  # back toe
    skirt(sc, f, FEATH, 6.2, 21.6, 4.4, 1.6, cy=0.3, folds=14, famp=0.55, expo=1.3, k=0.5)  # feather cloak
    f.torso(colour=FEATH, chest=False)
    arm_staff(f, R)
    place_hand(f, L, f.J["shoulderL"] + (4.6, -1.2, -1.6), (1, -0.2, -0.2), (0, -0.3, -1), "open",
               pole=(0.2, 1, -0.4))  # wing-sleeve flung out
    for s_ in (R, L):
        f.sleeve(s_, FEATH, thick=0.3, flare=0.5, to=0.85)
    sh, wr = f.J["shoulderL"], f.J["wristL"]
    for i, t in enumerate(np.linspace(0.05, 1.0, 8)):  # primaries hanging from the flung arm
        p = sh + (wr - sh) * t
        ln = 2.0 + 1.6 * t
        sc.ellipsoid(p + (0, 0.25, -ln * 0.85), (0.38, ln, 0.11), FEATH_HI if i % 2 else FEATH,
                     axes=((0, 1, 0), unit((0.3, 0.15, -1))), k=0.2)
    nk = f.J["neck"]
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 16, endpoint=False)):  # ruff of feathers at the shoulders
        d = np.array([np.cos(a), np.sin(a) * 0.85, 0])
        sc.ellipsoid(nk + d * 2.0 + (0, 0, -0.9), (0.55, 1.4, 0.13), FEATH_HI if i % 2 else FEATH,
                     axes=(np.cross((0, 0, 1), d), unit(d * 0.6 + (0, 0, -1))), k=0.15)
    g = f.J["gripR"]
    lo, hi = shaft(sc, g, (0, 0, 1), g[2] - 3.1, 31.5 - g[2], 0.2, WOOD_DK)
    sc.chain([hi, hi + (0.6, -0.3, 0.8), hi + (1.4, -0.4, 0.6), hi + (1.5, -0.4, -0.3)], [0.2, 0.18, 0.15, 0.12],
             WOOD_DK, k=0.08)  # crook
    end = hi + np.array([1.5, -0.4, -0.3])
    sc.capsule(end, end + (0, 0, -1.6), 0.1, None, LEATHER, k=0.03)
    sc.cylinder(end + (0, 0, -1.9), (0, 1, 0), 0.42, 0.06, 0.03, GOLD, k=0.03)  # a coin
    sc.capsule(hi + (0.1, -0.2, 0), hi + (0.4, -0.2, -1.4), 0.1, None, LEATHER, k=0.03)
    sc.ellipsoid(hi + (0.4, -0.2, -1.75), (0.28, 0.2, 0.4), BONE, k=0.05)  # a finger bone
    sc.sphere(hi + (0.9, -0.5, 0.9), 0.26, "#62e0ff", k=0.05, mat="glow")  # a blue bead
    c = f.J["head"]
    F = Frame(f.hp(0, 0, 0), f.hp(0, -1, 0) - c, f.hp(0, 0, 1) - c, 1.0)
    with sc.dense(1.8):
        sc.ellipsoid(F(0, 0, 0.1), (1.25, 1.45, 1.3), FEATH, axes=(F.r, F.f), k=0.3)
        sc.chain([F(0, 1.0, 0.0), F(0, 2.3, -0.2), F(0, 3.2, -0.65)], [0.55, 0.32, 0.07], BEAK, k=0.15, mat="gloss")
        sc.capsule(F(0, 1.0, -0.42), F(0, 2.6, -0.72), 0.38, 0.08, BEAK, k=0.12, mat="gloss")
        for x in (-1, 1):
            sc.sphere(F(x * 0.98, 0.62, 0.38), 0.3, EYE, k=0.06, sharp=1.0)
            sc.sphere(F(x * 1.18, 0.72, 0.4), 0.15, "#0a0a0a", k=0.03, sharp=1.0)
        for i, a in enumerate(np.linspace(-0.8, 0.8, 5)):  # ragged crest
            sc.capsule(F(np.sin(a) * 0.5, -0.4, 1.1), F(np.sin(a) * 0.7, -1.4, 1.5 - 0.1 * i), 0.25, 0.06, FEATH, k=0.15)
    return f


# ---------------------------------------------------------------- orcs
def orc_head(sc, f, skin, hair, tusk=1.0):
    with sc.dense(2.0):
        f.head(ears=False)
    pointy_ears(sc, f, skin, 0.9)
    for s in (-1, 1):
        sc.capsule(f.hp(s * 0.38, -1.5, -1.25), f.hp(s * 0.46, -1.62, -1.25 + 0.6 * tusk), 0.13 * tusk, 0.05, IVORY,
                   k=0.06, sharp=1.0)
    f.brows(hair, 1.6)


def axe(sc, g, s, fwd, length=4.4, head=1.0, colour=STEEL):
    """One-handed bearded axe: haft along s from the grip, blade facing fwd."""
    s = unit(s)
    w = unit(np.asarray(fwd, float) - s * np.dot(fwd, s))
    sc.capsule(g - s * 0.9, g + s * length, 0.17, 0.15, WOOD_DK, k=0.04)
    t = g + s * (length - 0.5)
    sc.box(t + w * 0.55 * head - s * 0.2 * head, (0.55 * head, 0.42 * head, 0.13), 0.06, colour, axes=(w, s), k=0.04,
           sharp=1.0, mat="metal")  # cheek of the blade
    sc.ellipsoid(t + w * 1.0 * head - s * 0.3 * head, (0.5 * head, 1.25 * head, 0.13), colour, axes=(w, s), k=0.06,
                 sharp=1.0, clip=(-w, t + w * 1.0 * head), mat="metal")  # curved, bearded edge
    sc.box(t, (0.3, 0.45, 0.22), 0.06, colour, axes=(w, s), k=0.04, mat="metal")
    sc.capsule(t - w * 0.2, t - w * 0.95 * head, 0.15, 0.04, colour, k=0.03, mat="metal")  # back spike


def orc_berserker(sc):
    """Bare-chested orc charging with an axe in each hand, torso wound round for the blow, a crossed leather
    harness over the chest and war paint across the eyes."""
    SKIN, HAIR, KILT, PAINT = "#6b7a4a", "#16120f", "#5a4a38", "#8a1a14"
    std_material(sc)
    sc.texture((0.08, 4.0, 1), KILT)
    base(sc, ground="#5e5444", rocks=[(-7, 4.5, 1.6, 1.3, 0.7), (6.5, 5, 1.2, 1.0, 0.5)], tufts=[(6, -5, 5, 1.2)])
    # torso wrenched round to wind up the overhead axe, face still on the enemy
    f = Figure(sc, SKIN, build="muscular", nose=1.45, head_tilt=-0.08, lean=0.18, drop=0.5, eye="#c23a1a",
               twist=-0.5, head_turn=0.4)
    legs(f, STRIDE)
    f.trousers(LEATHER_DK, thick=0.22)
    f.boots(LEATHER_DK, height=0.35, cuff=KILT)
    f.torso(chest=False)
    w_ = f.w
    # one broad, flat slab of chest split by a shallow sternum groove (not two separate cushions), then abs
    sc.ellipsoid(f.t(0, -0.85, 22.5), (2.15 * w_, 0.75, 1.15), SKIN, sharp=0.8, k=0.7)
    sc.capsule(f.t(0, -1.75, 23.3), f.t(0, -1.65, 21.4), 0.16, None, None, op="s", k=0.3)
    for row, z in enumerate((20.7, 19.8, 18.9)):
        for s in (-1, 1):
            sc.ellipsoid(f.t(s * 0.48, -1.15 + 0.05 * row, z), (0.42, 0.22, 0.38), SKIN, sharp=0.8, k=0.3)
    # crossed leather harness over the chest, an iron ring at the crossing
    inw = lambda x, z: unit(f.t(x, 0, z) - f.t(x, -4, z))  # noqa: E731  probe straight in at the chest
    xc = sc.surface(f.t(0, -4, 21.6), inw(0, 21.6), reach=6)
    xc = xc if xc is not None else f.t(0, -1.6, 21.6)
    for s in (-1, 1):  # each strap probed down onto the chest along its length so it hugs the body
        pts = []
        for t in np.linspace(0, 1, 9):
            x_, z_ = s * 1.9 * (1 - t) - s * 1.7 * t, 24.2 * (1 - t) + 18.6 * t
            p = sc.surface(f.t(x_, -4, z_), inw(x_, z_), reach=6)
            if p is not None:
                pts.append(p - inw(x_, z_) * 0.05)
        if len(pts) > 2:
            sc.chain(pts, [0.24] * len(pts), LEATHER_DK, k=0.12)
    sc.torus(xc + (0, -0.15, 0), unit(f.t(0, -1, 21.6) - f.t(0, 0, 21.6)), 0.38, 0.11, colour=IRON, k=0.03)
    sc.cone(0, 0.1, 12.8, 17.6, 3.2, 2.6, KILT, folds=10, famp=0.35, shell=0.18, expo=1.0, k=0.3)  # fur kilt
    f.belt(17.4, LEATHER_DK, BONE, thick=0.5)
    hold_shaft(f, R, f.J["shoulderR"] + (-1.0, -1.4, 5.4), (0.15, 0.35, 1), (1, 0, 0), pole=(-1, 0.4, -0.3))
    hold_shaft(f, L, f.J["shoulderL"] + (1.2, -3.6, -3.4), (0.1, -0.9, 0.45), (-1, 0, 0), pole=(1, 0.3, -1))
    f.wraps(R, LEATHER, 0.6); f.wraps(L, LEATHER, 0.6)
    with sc.scaled(1.65, pivot=f.J["gripR"]):  # heroically oversized, scaled about the fist so the grip stays put
        axe(sc, f.J["gripR"], f.J["gripaxisR"], (-1, -0.3, 0))  # blades turned outward so they read from the front
    with sc.scaled(1.6, pivot=f.J["gripL"]):
        axe(sc, f.J["gripL"], f.J["gripaxisL"], (1, 0, 0.3), head=0.9)
    orc_head(sc, f, SKIN, HAIR, tusk=1.15)
    f.hair("topknot", HAIR)
    for s in (-1, 1):  # paint across the eyes
        p = sc.surface(f.hp(s * 0.55, -3, 0.05), unit(f.J["head"] - f.hp(0, -1, 0)))
        if p is not None:
            sc.ellipsoid(p, (0.42, 0.05, 0.1), PAINT, k=0.04, sharp=1.0)
    if sc.scheme in ("redsun", "checkmaw", "rimefang"):  # layout branch (paint only): each clan's war paint
        back = f.J["head"] - f.hp(0, -1, 0)
        with sc.tag("warpaint"):
            if sc.scheme == "redsun":  # a red sun on the belly, under the crossing of the harness
                for dz in np.arange(-1.0, 1.01, 0.2):
                    half = 1.15 * np.sqrt(max(1 - dz * dz, 0.0))
                    sc.daub([f.t(-half, -4, 19.4 + dz), f.t(half, -4, 19.4 + dz)], inw(0, 19.4), "#c41e14",
                            width=0.24)
            elif sc.scheme == "checkmaw":  # a white mask band across the eyes, black bars down the cheeks
                sc.daub([f.hp(-1.5, -3, 0.25), f.hp(1.5, -3, 0.25)], back, "#ece6d6", width=0.5)
                for x in (-0.9, -0.5, 0.5, 0.9):
                    sc.daub([f.hp(x, -3, -0.1), f.hp(x, -3, -0.8)], back, "#141210", width=0.18)
            else:  # three woad claw-slashes down each side of the chest
                for s in (-1, 1):
                    for i in range(3):
                        x0 = s * (0.7 + 0.45 * i)
                        sc.daub([f.t(x0, -4, 23.4), f.t(x0 - s * 0.25, -4, 21.6)], inw(x0, 22.5), "#2a4c9a",
                                width=0.24)
    return f


def orc_shaman(sc):
    """Old orc in hides and furs: skull-topped staff, green witchfire in an open hand, antler headdress."""
    SKIN, HAIR, HIDE, FUR, FIRE = "#5e6e5a", "#a8a49a", "#6a5238", "#4a3e30", "#7dff6a"
    std_material(sc); sc.material("glow", FIRE)
    sc.texture((0.12, 3.5, 1), FUR)
    base(sc, ground="#5a5444", rocks=[(-7, 4.5, 1.8, 1.4, 0.8)], tufts=[(6.5, 4, 5, 1.2)])
    sc.ellipsoid((5.5, -4.5, 3.3), (0.8, 0.8, 0.5), "#3a3430", k=0.2)  # a little fire pit
    sc.sphere((5.5, -4.5, 3.9), 0.45, FIRE, k=0.2, mat="glow")
    f = Figure(sc, SKIN, build="avg", nose=1.4, head_tilt=0.05, lean=0.22, head_turn=0.2, eye="#d8d030")
    leaned_robe(sc, f, HIDE, r0=4.8, folds=8, famp=0.5)
    sc.torus(f.t(0, 0.4, 23.6), (0, 0.2 - f.lean, 1), 2.6, 0.85, Rv=2.2, colour=FUR, k=0.4)  # fur mantle
    arm_staff(f, R)
    place_hand(f, L, f.J["shoulderL"] + (1.4, -4.8, -0.6), (0.2, -0.7, 0.7), (0, 0, 1), "open", pole=(1, 0.3, -1))
    for s_ in (R, L):
        f.sleeve(s_, HIDE, thick=0.24, flare=0.4, to=0.8)
    w, nrm = f.J["wristL"], np.array([0, 0, 1.0])
    for i, (dx, dy, dz, r) in enumerate(((0, -1.1, 1.0, 0.55), (0.15, -1.2, 1.7, 0.4), (-0.1, -1.0, 2.3, 0.25))):
        sc.sphere(w + (dx, dy, dz), r, FIRE, k=0.3, mat="glow", sharp=0.3)
    g = f.J["gripR"]
    lo, hi = shaft(sc, g, (0, 0, 1), g[2] - 3.1, 30.5 - g[2], 0.21, WOOD_DK)
    sc.capsule(hi, hi + (0, 0, 1.2), 0.21, None, WOOD_DK, k=0.05)  # runs up into the skull
    sc.capsule(hi + (-0.7, 0, -0.2), hi + (0.7, 0, -0.2), 0.15, None, WOOD_DK, k=0.05)  # crossbar for the charms
    with sc.dense(1.3):
        beast_head(sc, "skull", Frame(hi + (0, -0.1, 0.9), (0, -1, 0.1), (0, 0, 1), 0.7), BONE, dark="#101010")
    for x in (-0.5, 0.5):  # feathers and charms hanging below the skull
        sc.capsule(hi + (x * 1.2, 0, -0.2), hi + (x * 1.4, -0.1, -1.6), 0.12, None, LEATHER, k=0.03)
        sc.ellipsoid(hi + (x * 1.5, -0.1, -2.3), (0.12, 0.25, 0.75), "#a8402a", k=0.05)
    orc_head(sc, f, SKIN, HAIR, tusk=0.8)
    f.hair("long", HAIR, length=1.1)
    f.beard("braided", HAIR, length=1.0)
    for s in (-1, 1):  # antler headdress
        b = f.hp(s * 0.8, 0.3, 1.4)
        sc.chain([b, f.hp(s * 1.6, 0.6, 2.6), f.hp(s * 2.0, 1.0, 3.6)], [0.22, 0.16, 0.08], BONE, k=0.08)
        sc.capsule(f.hp(s * 1.6, 0.6, 2.6), f.hp(s * 2.4, 0.3, 3.0), 0.12, 0.06, BONE, k=0.05)
    nk = f.J["neck"] + np.array([0, -0.3, -0.7])
    for a in np.linspace(-1.6, 1.6, 7):  # tooth necklace
        p = nk + (np.sin(a) * 1.6, -np.cos(a) * 1.35, -0.4 * np.cos(a))
        sc.capsule(p, p + (0, -0.1, -0.5), 0.13, 0.06, IVORY, k=0.05)
    return f


# ---------------------------------------------------------------- goblins
def goblin_body(sc, SKIN, RAGS, crouch=1.3, lean=0.22, turn=0.3, legs_=None, twist=0.0):
    f = Figure(sc, SKIN, build="slim", nose=1.8, lean=lean, drop=crouch, head_tilt=-0.1, head_turn=turn, eye="#e8c22a",
               twist=twist)
    legs_ = legs_ or (((-2.4, 0.4, 9.0), (-2.8, 1.8, 4.1), (-0.45, -1, 0)), ((2.4, -2.2, 9.3), (2.6, -2.3, 4.1), (0.4, -1, 0)))
    for s_, (kn, an, ft) in zip((R, L), legs_):
        f.leg(s_, kn, an, foot=ft)
    f.trousers(RAGS, thick=0.2, to=0.55)
    for s_ in (R, L):
        f.foot(s_, SKIN, 1.25)
    f.torso()
    return f


def goblin_head(sc, f, SKIN, HAIR, hood=None):
    with sc.scaled(1.15, pivot=f.J["head"]):
        f.head(ears=False)
        pointy_ears(sc, f, SKIN, 2.3)
        f.brows(HAIR, 1.2)
        if hood:
            hood_up(sc, f, hood)


def goblin_archer(sc):
    """Goblin drawing a crooked shortbow, tongue poking out in concentration."""
    SKIN, RAGS, HAIR, CAP = "#7d8f3a", "#6b5a3e", "#2a2418", "#5a3e24"
    std_material(sc)
    base(sc, ground="#5f5a46", rocks=[(-6, 4, 1.8, 1.4, 0.7)], tufts=[(5.5, 4.5, 5, 1.1)])
    with sc.scaled(0.62):
        # side-on archer's stance: chest swung round so the bow shoulder leads, head turned back to the target
        f = goblin_body(sc, SKIN, RAGS, crouch=0.9, lean=0.1, turn=1.05, twist=-0.6,
                        legs_=(((-2.6, 0.6, 9.6), (-3.0, 1.8, 4.1), (-0.5, -1, 0)), ((2.4, -1.6, 9.6), (2.7, -1.8, 4.1), (0.4, -1, 0))))
        sc.cone(0, 0.1, 13.6, 18.0, 2.6, 2.1, RAGS, folds=9, famp=0.35, shell=0.15, expo=1.0, k=0.3, noise=(0.06, 5, 0))
        f.shirt(RAGS, thick=0.16, noise=(0.06, 5, 0))
        f.belt(17.6, LEATHER_DK, None)
        bow_g = f.J["shoulderL"] + np.array([2.8, -5.3, 0.9])  # aiming out to the front-left
        hold_shaft(f, L, bow_g, (0, 0.1, 1), (-1, 0, 0), pole=(1, 0.2, -1))
        draw = f.hp(-1.65, -0.6, -1.85)  # string drawn to the corner of the jaw, the fist clear of the face
        place_hand(f, R, draw, (0.8, -0.6, 0), (0, 0, -1), "fist", pole=(-1, 0.9, 0))
        for s_ in (R, L):
            f.sleeve(s_, RAGS, thick=0.16, to=0.5)
        g = f.J["gripL"]
        back = unit(f.J["shoulderL"] - g) * np.array([1, 1, 0])
        back = unit(back)
        top, bot = g + back * 1.0 + np.array([0, 0, 4.2]), g + back * 1.0 + np.array([0, 0, -4.0])
        sc.chain([top, g + back * 0.25 + (0, 0, 2.3), g, g + back * 0.25 + (0, 0, -2.2), bot],
                 [0.14, 0.22, 0.28, 0.22, 0.14], WOOD_DK, k=0.15)
        nock = f.J["gripR"]
        for tip in (top, bot):
            sc.capsule(tip, nock, 0.1, None, "#d8d0bc", k=0.03)
        ad = unit(g - nock)
        sc.capsule(nock, g + ad * 1.6, 0.1, None, WOOD, k=0.03)
        sc.octa(g + ad * 1.9, 0.25, 1.6, IRON, k=0.04)
        qa, qb = f.t(1.4, 2.4, 16.5), f.t(-0.6, 2.8, 23.5)  # quiver
        sc.capsule(qa, qb, 0.7, 0.7, LEATHER, k=0.2)
        for o in ((0.2, 0, 0), (-0.2, 0.1, 0)):
            sc.capsule(qb + o, qb + o + unit(qb - qa) * 1.4, 0.1, None, WOOD, k=0.03)
        goblin_head(sc, f, SKIN, HAIR)
        hc = f.hp(0, 0.15, 0.9)
        sc.ellipsoid(hc, (1.75, 1.95, 1.3), CAP, k=0.2, clip=((0, 0, -1), hc + (0, 0, -0.1)))  # leather cap
        sc.ellipsoid(f.hp(0.25, -1.55, -1.25), (0.22, 0.25, 0.12), "#c25a6a", k=0.06)  # tongue
    scale_joints(f, 0.62)
    return f


def goblin_sneak(sc):
    """Hooded goblin creeping low with two knives, one held reversed."""
    SKIN, RAGS, HAIR, CLOAK = "#8b9a3c", "#4a4034", "#2a2418", "#3a3a2c"
    std_material(sc)
    base(sc, ground="#55524a", rocks=[(5.5, 4.5, 1.8, 1.4, 1.0)], tufts=[(-6, -4, 5, 1.0)])
    with sc.scaled(0.62):
        f = goblin_body(sc, SKIN, RAGS, crouch=2.6, lean=0.45, turn=-0.25,
                        legs_=(((-2.6, -1.6, 8.0), (-3.0, 0.6, 4.1), (-0.5, -1, 0)), ((2.6, -3.2, 8.3), (2.9, -2.4, 4.1), (0.5, -1, 0))))
        f.shirt(RAGS, thick=0.16, noise=(0.06, 5, 0))
        # round shield slung flat against the hunched back, tilted with it
        nb = unit((0, 1.0, f.lean))
        ub = unit((0, -f.lean, 1.0))
        q = sc.surface(f.t(0, 0, 20.6) + nb * 6, -nb, reach=8)
        sc_c = (q if q is not None else f.t(0, 1.5, 20.6)) + nb * 0.2
        round_shield(sc, sc_c, nb, R=2.9, face="#5a4630", rim=IRON, boss=IRON)
        for s_ in (-1, 1):  # straps over the shoulders
            sc.capsule(sc_c + ub * 2.2 + (s_ * 1.1, 0, 0) - nb * 0.1, f.t(s_ * 1.5, -1.0, 23.9), 0.17, 0.15,
                       LEATHER_DK, k=0.1)
        hold_shaft(f, R, f.J["shoulderR"] + (-1.2, -4.0, -2.0), (0.1, -0.8, 0.4), (1, 0, 0), pole=(-1, 0.2, -1))
        hold_shaft(f, L, f.J["shoulderL"] + (1.6, -2.6, -3.2), (0, 0.2, -1), (-1, 0, 0), pole=(1, 0.5, -0.5))
        for s_ in (R, L):
            f.sleeve(s_, RAGS, thick=0.16, to=0.6)
        sword(sc, f.J["gripR"], f.J["gripaxisR"], length=6.2, width=0.9, blade=STEEL, hilt=IRON, guard=1.0)
        sword(sc, f.J["gripL"], f.J["gripaxisL"], length=5.6, width=0.85, blade=STEEL, hilt=IRON, guard=0.9,
              curved=0.14)
        goblin_head(sc, f, SKIN, HAIR, hood=CLOAK)
    scale_joints(f, 0.62)
    return f


# ---------------------------------------------------------------- kobolds
KOBOLD_HEAD = 1.55


KOBOLD_TEETH, KOBOLD_GUM, KOBOLD_BLOOD = "#e6dcc0", "#2a0e0c", "#6e1410"
KOBOLD_THROAT = "#140807"  # the inside of the grin: near-black, so the mouth reads as a dark, vacant hollow


def kobold_bloody(seed):
    """About one kobold in four has blood on its teeth (deterministic in the seed)."""
    return ((int(seed) * 2654435761) >> 9) % 4 == 0


def kobold_grin(sc, F, skin, zm=-0.72, span=1.45, gape=0.46, centre=(0, 0.3), blood=False, seed=0, depth=0.3):
    """The kobold's huge Pac-Man grin: a wedge-shaped mouth cut from outside along the probed surface, wrapping
    round the snout almost to the jaw hinges, its corners turned up; a dark mouth inside, and a row of big, chunky,
    slightly irregular ivory teeth on both jaws. blood: a few teeth tipped dark red and a dribble at one corner."""
    rng = np.random.default_rng(int(seed) + 101)
    o0 = F(centre[0], centre[1], 0)
    ths = np.linspace(-span, span, 25)
    rim = []
    for th in ths:
        t = abs(th) / span
        z = zm + 0.28 * t ** 2  # the corners turn up
        d = F.d(np.sin(th), np.cos(th), 0)
        o = o0 + F.u * z
        q = sc.surface(o + d * 5, -d, reach=5)
        if q is None or np.linalg.norm(q - o) > 2.6:  # hit a prop held in front of the face: no mouth there
            continue
        h = gape * (1 - t ** 1.6) + 0.07  # wedge: widest at the front, closing to the hinges
        rim.append((th, q, d, h))
    for th, q, d, h in rim:  # cut the slot, carve a deep hollow behind it, then line its back with the dark mouth
        sc.sphere(q - d * depth, h + depth * 0.55, None, op="s", k=0.04)
        sc.sphere(q - d * (depth + 0.4), h * 0.9 + 0.12, None, op="s", k=0.04)
    for th, q, d, h in rim:
        sc.sphere(q - d * (depth + h + 0.95), h + 0.35, KOBOLD_THROAT, k=0.05, sharp=0.97)
    with sc.detail(0.05):  # line the hollow's roof, floor and back with dark throat paint: a shadowed, vacant mouth
        for th, q, d, h in rim:
            for t in (0.3, 0.5, 0.75, 1.0):
                c = q - d * t
                for dirn in (F.u, -F.u, -d):
                    hit = sc.surface(c, dirn, reach=h + 1.2)
                    if hit is not None and np.linalg.norm(hit - c) > 0.01:
                        for o in (0.0, 0.06, -0.06):
                            sc.point(hit + F.r * o, KOBOLD_THROAT)
    tips = []
    for jaw in (1, -1):  # upper teeth point down, lower teeth point up, staggered
        for i, (th, q, d, h) in enumerate(rim):
            if (i + (jaw < 0)) % 2 or abs(th) > span * 0.92:
                continue
            up = F.u
            lip = q - d * 0.12 + up * jaw * (h + 0.02)
            ln = (0.55 * h + 0.18) * rng.uniform(0.8, 1.15)
            tip = lip - up * jaw * ln + d * 0.03 + F.r * rng.uniform(-0.05, 0.05)
            r0 = 0.15 + 0.12 * h / gape
            with sc.detail(0.06):  # fine samples so the skin above never claims the tooth
                sc.capsule(lip + up * jaw * 0.02, tip, r0 * rng.uniform(0.9, 1.1), 0.035, KOBOLD_TEETH, k=0.03,
                           sharp=1.0, mat="gloss")
            tips.append((tip, lip, up * jaw, d))
    bloody = set(rng.choice(len(tips), size=min(4, len(tips)), replace=False)) if blood else set()
    with sc.detail(0.05):  # paint points probed onto each tooth's face: the snout's samples must not claim them
        for j, (tip, lip, dirn, d) in enumerate(tips):
            for t in np.linspace(0.1, 0.95, 7):
                for o in (-0.1, 0.0, 0.1):
                    a = lip + (tip - lip) * t
                    q = sc.surface(a + F.r * o + d * 1.5, -d, reach=2.0)
                    if q is not None and np.linalg.norm(q - a) < 0.32 and np.dot(q - a, d) > 0.02:  # on the tooth
                        sc.point(q, KOBOLD_BLOOD if (j in bloody and t > 0.5) else KOBOLD_TEETH, mat="gloss")
    if blood:
        for j in bloody:
            tip, lip, dirn, d = tips[j]
            with sc.detail(0.05):
                sc.capsule(tip + (lip - tip) * 0.45, tip - (lip - tip) * 0.03, 0.12, 0.045, KOBOLD_BLOOD, k=0.03,
                           sharp=1.0, mat="gloss")
        th, q, d, h = rim[5] if rng.random() < 0.5 else rim[-6]  # dribble from a corner down the chin
        pts = []
        for k_ in range(4):
            p = q - F.u * (h + 0.1 + 0.3 * k_)
            hit = sc.surface(p + d * 2, -d, reach=2.5)
            if hit is not None and np.linalg.norm(hit - p) < 0.8:
                pts.append(hit - d * 0.03)
        if len(pts) >= 2:
            with sc.detail(0.05):
                sc.chain(pts, [0.13, 0.12, 0.11, 0.14][:len(pts)], KOBOLD_BLOOD, k=0.03, mat="gloss")
    return rim


def kobold_head(sc, f, skin, horn="#e8dcc0", eye="#120c0a", blood=None, seed=None, cute=False, soft=None, F=None,
                creepy=False):
    """Round, big-eyed face. The standard round kobold face is the kobold_crossbow's (soft, the default): a wide
    closed grin with a row of little fangs over the lip, the eyes sitting proud with big pupils and two eye-shines,
    and a low brow ridge over each; no blush.
    soft=False: the old face split by an enormous Pac-Man grin of chunky teeth (see kobold_grin); blood: True/False
    forces blood on its teeth, None picks it from the seed (or the skin colour), about one kobold in four.
    cute: instead of the grin, a small closed smile with two tiny fangs, blushing cheeks and glossy eye-shines
    (kobold_miner only).
    creepy (with soft): the grin stretched nearly ear to ear, its corners hooked up into the cheeks with creases,
    a crowded row of needle fangs over the lip and a few under it.
    F: the head Frame to draw in (default: centred on the rig's head joint). The Frame comes back with F.eyes set."""
    if soft is None:
        soft = not cute
    c = f.J["head"]
    if F is None:
        F = Frame(f.hp(0, 0, 0), f.hp(0, -1, 0) - c, f.hp(0, 0, 1) - c, 1.0)
    F.eyes = []
    belly = shade(skin, 1.25)
    if seed is None:
        seed = int(skin.lstrip("#"), 16)
    if blood is None:
        blood = kobold_bloody(seed)
    with sc.dense(2.0):
        sc.sphere(F(0, -0.1, 0.25), 1.75, skin, k=0.3)
        sc.ellipsoid(F(0, 1.25, -0.35), (0.85, 0.85, 0.7), skin, axes=(F.r, F.f), k=0.4)  # short snout
        sc.ellipsoid(F(0, 1.0, -0.95), (0.9, 0.9, 0.45), belly, axes=(F.r, F.f), k=0.4, sharp=0.5)  # pale chin
        hc_ = F(0, -0.1, 0.25)

        def face_pt(x, z):  # probe the face from the front; None if a prop in front of the face caught the probe
            q = sc.surface(F(x, 4.0, z), -F.f, reach=4)
            return q if q is not None and np.dot(q - hc_, F.f) < 2.45 else None  # the snout tip is ~2.2 forward
        if soft and creepy:  # the grin stretched ear to ear, hooked up into the cheeks, crowded with needle fangs
            xs = np.linspace(-1.42, 1.42, 19)
            sm = [face_pt(x, -0.8 + 0.2 * x * x + 0.1 * x ** 4) for x in xs]
            sm = [q for q in sm if q is not None]
            if len(sm) > 2:
                for q in sm:  # a deep-cut slot along the grin, lined dark
                    sc.sphere(q, 0.14, None, op="s", k=0.03)
                sc.chain([q - F.f * 0.06 for q in sm], [0.11] * len(sm), shade(skin, 0.2), k=0.04)
            for x in (-1, 1):  # deep creases curling up from each corner
                cr = [face_pt(x * (1.3 + 0.1 * t), -0.12 + 0.36 * t) for t in np.linspace(0, 1, 4)]
                cr = [q for q in cr if q is not None]
                if len(cr) > 1:
                    sc.chain(cr, [0.09, 0.08, 0.06, 0.05][:len(cr)], shade(skin, 0.4), k=0.04)
            xs = np.linspace(-1.08, 1.08, 13)
            for j, x in enumerate(xs):  # upper needle fangs over the lip, longest at the front and at the canines
                p_ = face_pt(x, -0.82 + 0.2 * x * x + 0.1 * x ** 4)
                if p_ is not None:
                    ln = (0.46 if j in (3, 9) else 0.32 if j % 2 else 0.25) * (1.0 - 0.25 * abs(x))
                    sc.capsule(p_ + F.f * 0.02, p_ + F.f * 0.05 - F.u * ln, 0.075, 0.015, horn, k=0.02, sharp=1.0,
                               mat="gloss")
            for x in (-0.62, -0.2, 0.2, 0.62):  # a few lower fangs pointing up past the lip
                p_ = face_pt(x, -0.8 + 0.2 * x * x + 0.1 * x ** 4 - 0.05)
                if p_ is not None:
                    sc.capsule(p_ + F.f * 0.02, p_ + F.f * 0.05 + F.u * 0.2, 0.065, 0.015, horn, k=0.02, sharp=1.0,
                               mat="gloss")
        elif soft:  # a wide closed grin, corners up, a neat row of little fangs hanging over the lip
            sm = [face_pt(x, -0.74 + 0.26 * x * x) for x in np.linspace(-1.05, 1.05, 11)]
            sm = [q for q in sm if q is not None]
            if len(sm) > 2:
                sc.chain(sm, [0.08] * len(sm), shade(skin, 0.4), k=0.04)
            for j, x in enumerate((-0.72, -0.43, -0.14, 0.14, 0.43, 0.72)):
                p_ = face_pt(x, -0.76 + 0.26 * x * x)
                if p_ is not None:
                    ln = 0.3 if j in (1, 4) else 0.2  # two longer fangs
                    sc.capsule(p_ + F.f * 0.02, p_ + F.f * 0.05 - F.u * ln, 0.08, 0.02, horn, k=0.02, sharp=1.0,
                               mat="gloss")
        elif not cute:
            kobold_grin(sc, F, skin, zm=-0.62, span=1.5, gape=0.5, centre=(0, 0.2), blood=blood, seed=seed)
        else:
            sm = [sc.surface(F(x, 4.0, -0.72 + 0.2 * x * x), -F.f, reach=4) for x in np.linspace(-0.75, 0.75, 7)]
            sm = [q for q in sm if q is not None]
            if len(sm) > 2:
                sc.chain(sm, [0.07] * len(sm), shade(skin, 0.45), k=0.04)  # small closed smile, corners up
            for x in (-0.3, 0.3):  # two tiny fangs peeking over the lip
                p_ = sc.surface(F(x, 4.0, -0.74), -F.f, reach=4)
                if p_ is not None:
                    sc.capsule(p_ + F.f * 0.02, p_ + F.f * 0.04 - F.u * 0.22, 0.07, 0.02, horn, k=0.02)
            for x in (-1, 1):  # blushing cheeks
                dn = unit(F.d(x * 0.7, 0.7, -0.15))
                q = sc.surface(F(0, 0.3, -0.2) + dn * 4, -dn, reach=4)
                if q is not None:
                    sc.ellipsoid(q, (0.3, 0.08, 0.2), "#a07488", axes=(unit(np.cross(F.u, dn)), dn), k=0.12)  # faint dusky rose
        for x in (-1, 1):
            e = F(x * 0.76, 1.2 if (cute or soft) else 1.0, 0.45)  # cute/soft: eyes sit proud so they read round
            F.eyes.append(e)
            with sc.dense(4.0 if (cute or soft) else 2.0):  # fine paint sampling so iris/pupil/shine edges stay clean
                sc.sphere(e, 0.62 if cute else 0.55, "#e8b030", k=0.05, sharp=1.0, mat="gloss")  # big round eyes
                look = unit(F.d(x * (0.05 if (cute or soft) else 0.15), 1, 0.05))
                sc.sphere(e + look * (0.26 if (cute or soft) else 0.3), 0.4 if soft else 0.44 if cute else 0.34,
                          eye, k=0.02, sharp=1.0, mat="gloss")  # wide pupils
                if soft:  # a low brow ridge over each eye, and the cute eye-shines
                    sc.chain([F(x * 0.3, 1.3, 1.0), F(x * 0.8, 1.15, 1.2), F(x * 1.25, 0.9, 1.0)],
                             [0.2, 0.24, 0.16], shade(skin, 0.85), k=0.15)
                if cute or soft:  # big round eye-shines
                    er = 0.66 if cute else 0.59
                    sc.sphere(e + unit(F.d(-x * 0.3, 0.75, 0.55)) * er, 0.15, "#ffffff", k=0.01, sharp=1.0,
                              mat="gloss")
                    sc.sphere(e + unit(F.d(x * 0.25, 0.85, -0.35)) * er, 0.08, "#ffffff", k=0.01, sharp=1.0,
                              mat="gloss")
            hl = e + unit(F.d(-x * 0.25, 0.8, 0.5)) * 0.6
            if not (cute or soft):
                with sc.detail(0.05):
                    sc.point(hl, "#ffffff", mat="gloss")
                    sc.point(hl + F.u * 0.05, "#ffffff", mat="gloss")
            sc.chain([F(x * 0.6, -0.5, 1.5), F(x * 0.8, -1.2, 1.8), F(x * 0.85, -1.8, 1.7)], [0.3, 0.2, 0.08], horn,
                     k=0.1)  # nubby horns
            sc.ellipsoid(F(x * 1.65, -0.35, 0.35), (0.14, 0.75, 0.5), shade(skin, 0.8),
                         axes=(F.r, unit(F.d(0, -1, 0.4))), k=0.15)  # ear frills
            sc.sphere(F(x * 0.24, 2.05, -0.05), 0.08, None, op="s", k=0.02)  # nostrils
    return F


def kobold_body(sc, SKIN, legs_, turn=0.0, tilt=0.05, lean=0.15):
    f = Figure(sc, SKIN, build="slim", nose=0.7, lean=lean, drop=0.8, head_turn=turn, head_tilt=tilt, eye="#120c0a")
    for s_, (kn, an, ft) in zip((R, L), legs_):
        f.leg(s_, kn, an, foot=ft)
        a = f.J["ankle" + s_]
        for dx in (-0.35, 0, 0.35):  # claws on the toes
            p = np.array([a[0] + dx, a[1] - 2.1, 3.4])
            claw(sc, p, (0, -1, 0), 0.5, 0.16, "#2a221c")
    f.torso()
    sc.ellipsoid(f.t(0, -0.9, 19.5), (1.7, 0.8, 2.8), shade(SKIN, 1.25), k=0.6, sharp=0.5)  # pale belly
    tail(sc, f.J["pelvis"] + (0, 1.3, -0.4), (0, 1, -0.5), 7.0, 0.85, SKIN, droop=0.05, curl=0.8)
    return f


def kobold_spear(sc):
    """Kobold lunging with a gnarly, crooked spear: twisted haft, jagged scrap head, bone and rag bindings."""
    SKIN, RAG = "#c4622d", "#7a6a4a"
    std_material(sc); sc.material("satin", SKIN)
    sc.texture((0.04, 8.0, 0), SKIN)
    base(sc, ground="#6a5a44", rock="#7a6e5e", rocks=[(6, 4.5, 2.0, 1.6, 1.1), (-6.5, -4, 1.2, 1.0, 0.5)])
    with sc.scaled(0.55):
        f = kobold_body(sc, SKIN, (((-2.0, 1.2, 10.0), (-2.4, 3.4, 4.2), (-0.3, -1, 0)),
                                   ((2.0, -2.6, 10.2), (2.4, -2.2, 4.1), (0.3, -1, 0))), turn=-0.1, lean=0.3)
        f.belt(17.4, LEATHER_DK, None)
        sc.box(f.t(0, -1.9, 15.6), (1.1, 0.12, 1.6), 0.08, RAG, k=0.2, noise=(0.05, 4, 0))
        d = unit((-0.55, -0.85, 0.38))
        g1 = f.t(-0.4, -3.4, 18.0)
        g2 = g1 + d * 2.6
        hold_shaft(f, R, g1, d, (0.6, 0.5, -1), pole=(-1, 0.5, -0.5))
        hold_shaft(f, L, g2, d, (-0.4, 0.3, -1), pole=(1, 0.3, -1))
        a, b = g1 - d * 6.0, g1 + d * 9.0
        side, up = perp_frame(d)
        pts = [a + (b - a) * t + side * 0.18 * np.sin(t * 17) + up * 0.15 * np.cos(t * 11) for t in np.linspace(0, 1, 9)]
        sc.chain(pts, [0.36, 0.32, 0.37, 0.31, 0.35, 0.3, 0.34, 0.31, 0.3], WOOD_DK, k=0.1, noise=(0.05, 5, 1))  # twisted
        for t in (0.15, 0.42):  # knots
            sc.sphere(a + (b - a) * t + side * 0.2, 0.3, WOOD_DK, k=0.1)
        tip = b + d * 0.3
        sc.ellipsoid(tip + d * 1.5, (0.75, 1.9, 0.12), "#7a6e62", axes=(side, d), k=0.05, sharp=1.0,
                     noise=(0.08, 3, 0), mat="metal")  # crude scrap blade
        for sgn_, t in ((1, 0.6), (-1, 1.0), (1, 1.4)):  # jagged barbs
            p = tip + d * t + side * sgn_ * 0.55
            sc.capsule(p, p + side * sgn_ * 0.55 - d * 0.45, 0.13, 0.06, "#7a6e62", k=0.04, mat="metal")
        for t in (-0.2, 0.1, 0.4):  # rag and sinew lashing
            sc.torus(b + d * t, d, 0.28, 0.1, colour=RAG if t else LEATHER, k=0.04, noise=(0.03, 6, 0))
        sc.capsule(b, b + side * 0.4 - up * 1.4, 0.08, None, LEATHER, k=0.03)
        sc.ellipsoid(b + side * 0.45 - up * 1.8, (0.18, 0.18, 0.4), BONE, k=0.05)  # dangling finger bone
        for s_ in (R, L):
            f.sleeve(s_, RAG, thick=0.14, to=0.35)
        with sc.scaled(KOBOLD_HEAD, pivot=f.J["neck"]):
            kobold_head(sc, f, SKIN)
    scale_joints(f, 0.55)
    return f


def kobold_miner(sc):
    """Kobold tunneller: pick over the shoulder, candle stub stuck to its head, lantern swinging."""
    SKIN, APRON, WAX, FLAME = "#4a6a9a", "#6a4a30", "#e8e0c4", "#ffd46a"
    std_material(sc); sc.material("satin", SKIN); sc.material("glow", FLAME)
    sc.texture((0.04, 8.0, 0), SKIN)
    base(sc, ground="#5a5246", rock="#6a645a", rocks=[(-6, 4.5, 2.0, 1.6, 1.0), (6.5, -3.5, 1.4, 1.2, 0.6)])
    for (x, y) in ((5.5, 3.5), (6.2, 4.4)):  # glittering ore
        sc.octa((x, y, 3.5), 0.4, 1.4, "#62e0ff", k=0.05, mat="glow")
    with sc.scaled(0.55):
        f = kobold_body(sc, SKIN, (((-1.8, -0.4, 10.2), (-2.1, 0.4, 4.1), (-0.3, -1, 0)),
                                   ((1.9, -0.9, 10.2), (2.2, -0.6, 4.1), (0.3, -1, 0))), turn=0.25, tilt=0.1)
        sc.box(f.t(0, -1.75, 17.5), (1.7, 0.12, 3.0), 0.1, APRON, k=0.25)  # leather apron
        f.belt(17.6, LEATHER_DK, BRASS)
        d = unit((0.55, 0.75, 0.6))  # pick haft resting on the right shoulder, head behind
        g = f.J["shoulderR"] + np.array([-0.6, -2.4, -0.6])
        hold_shaft(f, R, g, d, (1, 0, 0), pole=(-1, 0, -1))
        place_hand(f, L, f.J["shoulderL"] + (1.2, -1.6, -5.4), (0, 0, -1), (-1, 0, 0), "grip", pole=(1, 0.4, -0.3))
        for s_ in (R, L):
            f.sleeve(s_, APRON, thick=0.14, to=0.35)
        top = g + d * 9.2  # a heroic, oversized pick, its head standing clear above and behind the big head
        sc.capsule(g - d * 1.2, top, 0.32, 0.29, WOOD, k=0.04)
        sc.torus(top - d * 0.6, d, 0.36, 0.12, colour=IRON, k=0.03)  # iron collar
        w = unit(np.cross(d, (1, 0, 0)))
        sc.box(top, (0.6, 0.55, 0.55), 0.12, IRON, axes=(w, d), k=0.05, mat="metal")  # eye of the head
        for sgn_, ln in ((-1, 3.0), (1, 2.6)):  # two long curved picks
            e = top + w * sgn_ * ln
            sc.chain([top, top + w * sgn_ * ln * 0.55 + d * 0.15, e - d * 0.45],
                     [0.42, 0.33, 0.1], IRON, k=0.05, sharp=1.0, mat="metal")
        lg = f.J["gripL"]  # lantern on a short chain
        sc.capsule(lg, lg + (0, 0, -0.8), 0.15, None, IRON, k=0.03)
        lc = lg + np.array([0, 0, -1.9])
        sc.cylinder(lc + (0, 0, 0.95), (0, 0, 1), 0.65, 0.12, 0.05, IRON, k=0.04)
        sc.cylinder(lc - (0, 0, 0.95), (0, 0, 1), 0.65, 0.12, 0.05, IRON, k=0.04)
        sc.cylinder(lc, (0, 0, 1), 0.5, 0.85, 0.1, FLAME, k=0.05, mat="glow")
        for a in np.linspace(0, 2 * np.pi, 4, endpoint=False):
            sc.capsule(lc + (0.6 * np.cos(a), 0.6 * np.sin(a), -0.95), lc + (0.6 * np.cos(a), 0.6 * np.sin(a), 0.95),
                       0.1, None, IRON, k=0.03)
        with sc.scaled(KOBOLD_HEAD, pivot=f.J["neck"]):
            F = kobold_head(sc, f, SKIN, cute=True)  # an adorable little miner, not a monster
            cb = F(0.2, -0.2, 1.85)  # candle stub stuck on with its own wax
            sc.ellipsoid(cb, (0.6, 0.6, 0.3), WAX, k=0.2)
            sc.capsule(cb, cb + F.u * 1.0, 0.32, 0.3, WAX, k=0.1)
            sc.ellipsoid(cb + F.u * 1.5, (0.18, 0.18, 0.38), FLAME, k=0.05, mat="glow")
    scale_joints(f, 0.55)
    return f


# ---------------------------------------------------------------- fish person
def fish_person(sc):
    """Reverse merfolk: a whole fish standing on human legs, face pointing straight up, fishing."""
    SCALE, BELLY, FIN, SHORTS, SKIN, EYE = "#5f8a8e", "#dfe6d2", "#d0743a", "#c43a4a", "#d9a882", "#f4f0e0"
    std_material(sc); sc.material("gloss", SCALE, BELLY, EYE); sc.material("satin", FIN)
    sc.texture((0.05, 7.0, 0), SCALE)
    base(sc, ground="#cdbb8a", rock="#a09a8a", rocks=[(-6.5, 4.5, 1.4, 1.1, 0.6)], tufts=[])
    with sc.part("base"):  # a rock pool sunk into the base, a stone at its edge
        sc.ellipsoid((5.5, -3.5, 3.0), (2.6, 1.9, 0.25), "#3e7a8a", k=0.3, mat="gloss")
        sc.ellipsoid((7.4, -2.0, 3.2), (1.1, 0.9, 0.7), "#a09a8a", k=0.3, noise=(0.06, 4, 1))
    f = Figure(sc, SKIN, build="avg", head_turn=0.0)
    legs(f, IDLE)
    f.trousers(SHORTS, thick=0.24, to=0.3)
    sc.ellipsoid(f.t(0, 0.1, 16.6), (2.35, 1.65, 1.9), SHORTS, k=0.5)
    body_c = np.array([0, 0.3, 22.0])
    sc.ellipsoid(body_c, (1.9, 2.9, 7.6), SCALE, k=0.8)  # the fish, nose to the sky
    sc.ellipsoid(body_c + (0, -0.9, -0.6), (1.4, 2.0, 6.4), BELLY, k=0.8, sharp=0.4)
    top = np.array([0, 0.1, 29.5])
    sc.torus(top + (0, 0, -0.15), (0, 0, 1), 0.62, 0.32, colour=shade(SCALE, 1.2), k=0.2)  # pouting lips
    sc.sphere(top + (0, 0, 0.1), 0.48, None, op="s", k=0.1)
    with sc.dense(1.8):
        for x in (-1, 1):
            e = np.array([x * 1.45, -0.4, 26.6])
            sc.sphere(e, 0.8, EYE, k=0.1, sharp=1.0)  # goggling eyes
            sc.sphere(e + unit((x * 0.6, -0.75, 0.3)) * 0.62, 0.36, "#0e0e10", k=0.05, sharp=1.0)
            for z in (24.4, 24.0):  # gill slits
                sc.torus((x * 1.75, 0.5, z), (x, 0, 0.25), 1.0, 0.07, colour=None, op="s", k=0.03,
                         clip=((0, -1, 0), (0, 0.6, 0)))
            sc.ellipsoid((x * 1.9, 0.3, 22.6), (0.15, 1.2, 0.7), FIN, axes=((1, 0, 0), unit((0, 1, -0.6))), k=0.2)
    sc.ellipsoid((0, 3.05, 21.5), (0.14, 1.3, 4.5), FIN, k=0.3)  # dorsal fin down the back
    for z in np.linspace(18.0, 25.0, 7):
        sc.capsule((0, 3.1, z), (0, 4.2, z + 0.5), 0.1, 0.04, shade(FIN, 0.8), k=0.05)
    for s_ in (R, L):
        f.J["shoulder" + s_] = np.array([sgn(s_) * 1.7, 0.2, 21.8])
    place_hand(f, R, np.array([-2.9, -3.4, 19.6]), (0, -0.4, 0.9), (1, 0, 0), "grip", pole=(-1, 0.3, -1))
    place_hand(f, L, np.array([2.6, -2.4, 17.4]), (0, -1, 0), (-1, 0, 0), "grip", pole=(1, 0.3, -1))
    g, s = f.J["gripR"], unit(f.J["gripaxisR"])
    rod = unit(s + np.array([0, -0.9, -0.15]))
    sc.capsule(g - rod * 1.2, g + rod * 11.0, 0.18, 0.12, WOOD, k=0.04)
    tip = g + rod * 11.0
    hook = np.array([tip[0], tip[1], 6.5])
    sc.capsule(tip, hook, 0.1, None, "#e8e4d8", k=0.02)  # line
    sc.ellipsoid(hook + (0, 0, -0.5), (0.25, 0.7, 0.4), "#9ab0b6", axes=((1, 0, 0), (0, 0.3, -1)), k=0.1, mat="gloss")
    sc.ellipsoid(hook + (0, 0.2, -1.2), (0.05, 0.35, 0.35), FIN, k=0.05)  # a very small catch
    gl = f.J["gripL"]
    sc.cylinder(gl + (0, 0, -0.9), (0, 0, 1), 0.7, 0.75, 0.15, "#8a8e92", k=0.05, mat="metal")  # tin of worms
    for a in (0.3, 2.0, 4.1):
        p = gl + (0.4 * np.cos(a), 0.4 * np.sin(a), -0.1)
        sc.chain([p, p + (0.1, 0, 0.5), p + (0.3, 0.1, 0.7)], [0.1, 0.1, 0.08], "#c86a7a", k=0.05)
    return f


# ---------------------------------------------------------------- dwarf with a battlehammer
def dwarf_hammer(sc):
    """Dwarf in mail and plate, great two-handed battlehammer held ready."""
    SKIN, HAIR, MAIL, PLATE = "#c98d6a", "#3a2a1e", "#8e9298", "#7a7e86"
    std_material(sc); sc.material("metal", MAIL, PLATE)
    base(sc, ground="#6a6152", rocks=[(-6.5, 4.5, 1.6, 1.3, 0.6), (6.2, -4.5, 1.1, 0.9, 0.4)])
    with sc.scaled(0.8):
        f = Figure(sc, SKIN, build="heavy", nose=1.4, head_tilt=0.02, head_turn=-0.15)
        legs(f, WIDE)
        f.trousers("#4a3a2c", thick=0.25)
        f.boots(LEATHER_DK, height=0.45, cuff=PLATE)
        f.torso(colour=MAIL)
        f.shirt(MAIL, thick=0.22, noise=(0.05, 9, 0))
        sc.cone(0, 0.1, 13.2, 17.8, 3.1, 2.6, MAIL, folds=8, famp=0.15, shell=0.16, expo=1.0, k=0.3,
                noise=(0.04, 9, 0))
        plate(sc, f.J["chest"] + (0, -0.15, 0.0), (2.9, 2.0, 2.4), (0, -1, 0), 0.35, PLATE, th=0.18)
        f.belt(17.6, LEATHER, BRASS, thick=0.5)
        d = unit((-0.7, -0.35, 1))
        g1 = f.t(0.4, -2.9, 18.0)
        g2 = g1 + d * 2.2
        hold_shaft(f, L, g1, d, (-0.3, 1, -0.6), pole=(1, 0.3, -1))
        hold_shaft(f, R, g2, d, (0.3, 1, -0.4), pole=(-1, 0.4, -1))
        for s in (R, L):
            f.sleeve(s, MAIL, thick=0.18, to=0.6, noise=(0.04, 9, 0))
            o = np.array([sgn(s), 0, 0])
            plate(sc, f.J["shoulder" + s] + o * 0.5 + (0, 0, 0.3), (1.6, 1.55, 1.0), o * 0.6 + (0, 0, 1), -0.1, PLATE)
        sc.capsule(g1 - d * 1.8, g1 + d * 7.4, 0.25, 0.23, WOOD_DK, k=0.04)
        sc.torus(g1 - d * 1.6, d, 0.24, 0.1, colour=BRASS, k=0.03)
        hc = g1 + d * 7.8
        w = unit(np.cross(d, (0, 1, 0)))
        sc.box(hc, (1.8, 0.95, 0.95), 0.18, IRON, axes=(w, d), k=0.05, sharp=1.0)  # the great head
        for e in (-1, 1):
            sc.box(hc + w * e * 1.85, (0.14, 1.05, 1.05), 0.1, BRASS, axes=(w, d), k=0.03, sharp=1.0)  # striking faces
        sc.capsule(hc + d * 0.75, hc + d * 1.8, 0.28, 0.06, IRON, k=0.04)  # top spike
        for t in (-0.4, 0.4):  # runes
            q = sc.surface(hc + w * t + np.cross(w, d) * 3, -np.cross(w, d))
            if q is not None:
                sc.point(q, "#62e0ff", mat="glow")
        with sc.scaled(1.12, pivot=f.J["head"]):
            f.head()
            f.brows(HAIR, 1.5)
            f.beard("braided", HAIR, length=1.3)
            f.hair("short", HAIR)
            hcap = f.hp(0, 0.15, 0.6)
            sc.ellipsoid(hcap, (1.7, 1.9, 1.75), IRON, shell=0.12, k=0.15, sharp=0.97,
                         clip=((0, 0, -1), hcap + (0, 0, -0.05)))
            for s in (-1, 1):  # horned helm
                sc.chain([f.hp(s * 1.3, 0.1, 1.2), f.hp(s * 2.2, 0.0, 1.9), f.hp(s * 2.5, -0.3, 3.0)],
                         [0.32, 0.2, 0.05], IVORY, k=0.1, mat="satin")
    scale_joints(f, 0.8)
    return f


# ---------------------------------------------------------------- eyestalk warlock
def eye_warlock(sc):
    """Warlock in high-collared robes; instead of hair, a writhing crown of eyestalks looking every way."""
    SKIN, ROBE, ROBE_DK, TRIM, STALK, IRIS, MAGIC = ("#c7a38e", "#2a1838", "#1a0f24", "#b08a3a", "#9a6a7a",
                                                     "#b8302a", "#c07aff")
    std_material(sc); sc.material("glow", MAGIC); sc.material("metal", TRIM); sc.material("satin", ROBE, ROBE_DK)
    base(sc, ground="#3a3440", rock="#4a4450", rocks=[(-6.5, 4, 1.6, 1.3, 0.7)])
    for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):  # a faint summoning circle
        sc.point((7.5 * np.cos(a), 7.5 * np.sin(a), 3.35), MAGIC, mat="glow")
    f = Figure(sc, SKIN, female=True, build="slim", head_turn=-0.2, head_tilt=-0.05, nose=0.95, eye="#e8d04a")
    robe(sc, f, ROBE, r0=5.0, folds=8, famp=0.45, trim=TRIM)
    cape(sc, f, ROBE_DK, z0=3.6, r0=5.6, high=True)
    sc.box(f.t(0, -1.95, 17.0), (0.55, 0.1, 3.6), 0.08, ROBE_DK, k=0.2)  # front panel
    f.belt(18.2, LEATHER_DK, TRIM, thick=0.4)
    hold_shaft(f, R, f.J["shoulderR"] + (-1.6, -2.4, -4.2), (0, -0.2, -1), (1, 0, 0), pole=(-1, 0.3, -0.5))
    place_hand(f, L, f.J["shoulderL"] + (1.0, -5.2, 1.0), (-0.3, -0.6, 0.75), (-0.4, -0.4, 0.8), "open",
               pole=(1, 0.2, -1))
    for s_ in (R, L):
        f.sleeve(s_, ROBE, thick=0.26, flare=0.6, to=0.8, cuff=TRIM)
    g, s = f.J["gripR"], unit(f.J["gripaxisR"])  # a pact tome gripped by its spine, hanging at her side
    bw = unit(np.cross(s, (1, 0, 0)))  # the book's width runs forward from the spine in the fist
    if bw[1] > 0:
        bw = -bw
    bt = unit(np.cross(s, bw))  # cover normal
    bc = g + s * 0.35 + bw * 1.05
    sc.box(bc, (1.05, 0.42, 1.35), 0.12, "#3a1a1a", axes=(bw, bt), k=0.05)
    sc.box(bc + bw * 0.08, (0.97, 0.36, 1.25), 0.05, "#e6dcc0", axes=(bw, bt), k=0.02)  # page block
    sc.capsule(g - s * 1.3, g + s * 1.9, 0.2, None, "#2a1010", k=0.05)  # rounded spine through the fist
    q = sc.surface(bc - bt * 3 * np.sign(bt[0] or 1), bt * np.sign(bt[0] or 1), reach=4)
    if q is not None:
        sc.sphere(q, 0.32, IRIS, k=0.05, mat="gloss")  # an eye on the outer cover
    w = f.J["wristL"]  # orb hovering above the upturned palm, tied to it by a thread of light
    palm = w + np.array([0, -0.75, 0.35])
    orb = w + np.array([0, -1.1, 2.2])
    sc.sphere(orb, 0.62, MAGIC, k=0.1, mat="glow")
    sc.capsule(w + (0, -0.4, 0.1), palm, 0.22, None, MAGIC, k=0.1, mat="glow")  # the light pooled in the palm
    sc.capsule(palm, orb, 0.18, 0.11, MAGIC, k=0.08, mat="glow")
    for a in np.linspace(0, 2 * np.pi, 3, endpoint=False):  # motes spiralling off the orb
        p = orb + np.array([np.cos(a) * 0.95, np.sin(a) * 0.95, 0.3])
        sc.capsule(orb + (p - orb) * 0.5, p, 0.12, 0.07, MAGIC, k=0.06, mat="glow")
    f.head()
    f.brows("#3a2a30", 0.8)
    rng = np.random.default_rng(11)
    with sc.dense(1.6):
        for i in range(26):  # the eyestalks
            d = unit(rng.normal(size=3) * (1, 1, 0.6) + (0, 0.45, 0.85))
            root = f.hp(*(d * np.array([1.35, 1.5, 1.45]) + np.array([0, 0.15, 0.25])))
            ln = rng.uniform(1.6, 3.6)
            bend = unit(rng.normal(size=3))
            hd = f.J["head"]
            out = unit(root - hd)
            pts = [root, root + out * ln * 0.45 + bend * 0.5, root + out * ln * 0.8 + bend * 1.0 + (0, 0, 0.3),
                   root + out * ln + bend * 1.2]
            sc.chain(pts, [0.24, 0.19, 0.16, 0.15], STALK, k=0.12)
            er = rng.uniform(0.3, 0.45)
            e = pts[-1] + unit(pts[-1] - pts[-2]) * er * 0.7
            sc.sphere(e, er, "#efe8d8", k=0.06, sharp=1.0, mat="gloss")
            look = unit(unit(pts[-1] - pts[-2]) + rng.normal(size=3) * 0.4)
            sc.sphere(e + look * er * 0.75, er * 0.45, IRIS, k=0.03, sharp=1.0, mat="gloss")
            sc.sphere(e + look * er * 0.92, er * 0.22, "#0a0a0a", k=0.02, sharp=1.0)
    return f


# ---------------------------------------------------------------- ant person
def ant_person(sc):
    """Upright giant ant warrior: four arms, spear and shield, mandibles wide."""
    CHITIN, CHITIN_HI, EYE, CLAW = "#4a1e14", "#6e3020", "#0c0a0a", "#1e1410"
    std_material(sc); sc.material("gloss", CHITIN, CHITIN_HI, EYE)
    base(sc, ground="#7a6646", rock="#8a7a5e", rocks=[(-6.5, 4, 1.8, 1.4, 0.8)], tufts=[(6, 4, 5, 1.1)])
    for x in (-1, 1):  # legs: thin, jointed, on tiptoe claws
        hp_ = np.array([x * 0.9, 0.6, 13.6])
        kn = np.array([x * 1.9, -1.4, 9.2])
        an = np.array([x * 1.7, 0.6, 4.6])
        ft = np.array([x * 1.9, -1.0, 3.3])
        limb(sc, [hp_, kn], [0.7, 0.5], CHITIN, k=0.15)
        sc.sphere(kn, 0.52, CHITIN_HI, k=0.1)
        limb(sc, [kn, an, ft], [0.48, 0.36, 0.28], CHITIN, k=0.15)
        for a in (-0.3, 0.3):
            d = unit((x * 0.3 + a, -1, 0))
            claw(sc, ft + d * 0.2, d, 0.7, 0.18, CLAW)
    sc.sphere((0, 0.6, 14.3), 0.9, CHITIN, k=0.2)  # petiole node
    sc.ellipsoid((0, 3.5, 13.4), (2.2, 3.1, 2.4), CHITIN, axes=((1, 0, 0), unit((0, 1, -0.35))), k=0.3)  # gaster
    for i in range(3):  # gaster bands
        sc.torus((0, 2.6 + 1.0 * i, 13.7 - 0.35 * i), unit((0, 1, -0.35)), 1.9 - 0.25 * abs(i - 1), 0.09,
                 Rv=2.1 - 0.3 * abs(i - 1), colour=CHITIN_HI, k=0.08)
    sc.capsule((0, 0.6, 14.6), (0, 0.3, 16.0), 0.6, 0.7, CHITIN, k=0.2)
    sc.ellipsoid((0, 0.2, 18.8), (1.5, 1.6, 2.9), CHITIN, k=0.4)  # thorax
    sc.ellipsoid((0, -0.2, 22.0), (1.6, 1.5, 1.4), CHITIN_HI, k=0.4)
    sc.capsule((0, -0.2, 23.0), (0, -0.5, 24.6), 0.6, 0.55, CHITIN, k=0.2)
    hc = np.array([0, -0.7, 26.0])
    with sc.dense(1.8):
        sc.ellipsoid(hc, (1.75, 1.5, 1.7), CHITIN, k=0.3)
        for x in (-1, 1):
            sc.ellipsoid(hc + (x * 1.35, -0.5, 0.25), (0.45, 0.65, 0.75), EYE, axes=((x, -0.3, 0), (0, 0, 1)), k=0.1,
                         sharp=1.0)  # compound eyes
            sc.chain([hc + (x * 0.5, -1.2, -0.7), hc + (x * 1.1, -2.2, -0.9), hc + (x * 0.6, -3.0, -1.1),
                      hc + (x * 0.1, -3.1, -1.0)], [0.35, 0.28, 0.18, 0.08], CHITIN_HI, k=0.1)  # mandibles
            sc.chain([hc + (x * 0.4, -1.1, 1.1), hc + (x * 0.8, -1.6, 2.6), hc + (x * 1.8, -3.0, 2.9),
                      hc + (x * 2.3, -3.6, 2.3)], [0.15, 0.13, 0.12, 0.13], CHITIN, k=0.06)  # elbowed antennae
    # four arms: upper pair spear (R) + gesturing (L), lower pair shield (L) + folded (R)
    for x, sh, el, wr in ((-1, (-1.4, -0.1, 21.6), (-3.2, -0.6, 19.6), (-2.7, -2.9, 20.6)),
                          (1, (1.4, -0.1, 21.6), (3.4, -0.8, 22.6), (3.6, -3.0, 24.0)),
                          (-1, (-1.3, 0.2, 19.0), (-2.6, -1.0, 17.0), (-0.8, -2.2, 17.4)),
                          (1, (1.3, 0.2, 19.0), (2.9, -0.8, 17.2), (2.6, -2.8, 16.8))):
        sh, el, wr = np.array(sh), np.array(el), np.array(wr)
        limb(sc, [sh, el], [0.45, 0.35], CHITIN, k=0.12)
        sc.sphere(el, 0.36, CHITIN_HI, k=0.08)
        limb(sc, [el, wr], [0.35, 0.28], CHITIN, k=0.12)
        for a in (-0.4, 0.4):
            d = unit(unit(wr - el) + np.array([a, 0, 0]))
            claw(sc, wr, d, 0.55, 0.15, CLAW, curl=0.6)
    sp = np.array([-2.7, -2.9, 20.6])
    with sc.tag("spear"):
        sc.capsule(sp + (0, 0, -16.5), sp + (0, 0, 11.0), 0.2, 0.18, WOOD, k=0.04)  # spear
        sc.ellipsoid(sp + (0, 0, 12.4), (0.4, 0.12, 1.5), "#6e7a5a", k=0.05, sharp=1.0)  # chitin-shard point
    # a big upright shield of beetle shell, its inner face gripped by the lower left claw
    sn = unit((0.3, -1, 0))  # facing out, front-left
    sx = unit(np.cross((0, 0, 1), sn))
    wr = np.array([2.6, -2.8, 16.8])
    sh_c = wr + sn * 0.75 + np.array([0, 0, 0.6])
    with sc.tag("shield"):  # tagged, so colour schemes can paint the shell apart from the ant's own chitin
        sc.ellipsoid(sh_c, (2.6, 0.38, 3.4), CHITIN_HI, axes=(sx, sn), k=0.1, sharp=0.9,
                     clip=(-sn, sh_c - sn * 0.12), clipk=0.08)  # domed outer face, flat back
        sc.capsule(sh_c - sn * 0.12 + (0, 0, -0.5), sh_c - sn * 0.12 + (0, 0, 0.5), 0.2, None, CHITIN, k=0.05)
    sc.capsule(wr, sh_c - sn * 0.1, 0.22, 0.2, CHITIN, k=0.08)  # the claw hooked into the grip
    with sc.tag("shield"):
        sc.sphere(sh_c + sn * 0.33, 0.7, CHITIN, k=0.1)  # boss
        for i in range(3):  # growth ridges across the shell
            sc.torus(sh_c + sn * 0.2, sn, 0.8 + 0.55 * i, 0.07, colour=CHITIN, k=0.05,
                     clip=(-sn, sh_c + sn * 0.05))
    return _fig_with_head(hc)


class _Fig:
    def __init__(self, J):
        self.J = J


def _fig_with_head(hc):
    return _Fig({"head": np.asarray(hc, float)})


HORDE = {"witch": witch, "crowfolk": crowfolk, "orc_berserker": orc_berserker, "orc_shaman": orc_shaman,
         "goblin_archer": goblin_archer, "goblin_sneak": goblin_sneak, "kobold_spear": kobold_spear,
         "kobold_miner": kobold_miner, "fish_person": fish_person, "dwarf_hammer": dwarf_hammer,
         "eye_warlock": eye_warlock, "ant_person": ant_person}
