"""The Elven host: a polished, aristocratic elf army (kept apart from the leafy fern-soldiers of fae.py).
Silver leaf-shaped plate and scale over forest-green under-dress, long ivory tabards, high-collared forest-green
cloaks lined in ivory, pale gold as the one accent; the emblem is a crescent moon cradling a star, worn on the
breastplate, tabard, helm brow and banners. Open sallet-like helms with a swept-back blade crest leave the long
ears free. Weapons are graceful and oversized: long rifles with carved pale stocks and crescent butt plates,
curved moon-blades with a crescent guard.
Shared pieces: elf (body on its stance: greaves, split surcoat skirt, belt), armour (breastplate, leaf-scale fauld,
lamellar leaf pauldrons, vambraces), tabard, cloak, helm, bare_head, crescent (the emblem); weapons long_rifle,
repeater, fowler (double shotgun), pistol, moon_blade; elf_base (sage turf, a sunk marble flagstone, fallen leaves).
"""
import numpy as np

from body import Figure, base, sgn, R, L, base_part, flight_stand
from scene import unit, shade, perp_frame, rot_point
from characters2 import plate, cplate, cape, mantle, ribbon, hood_up, skirt
from squad import place_hand, hold, cross_patch, KNEEL, KNEEL_DROP
from specialists import frame, star_burst, burst, thrust_rays, wisp, WISPS, HOLY, HOLY_LT
import marines as mr

E = dict(SILVER="#c4cad1", SILVER_DK="#8d959e", IVORY="#e6e0cf", IVORY_DK="#bfb7a1", NIGHT="#2f4a2c",
         NIGHT_DK="#1f3220", NIGHT_LT="#4d6b42", GOLD="#c8a44c", WOOD="#d0b588", WOOD_DK="#9a7b50",
         LEATHER="#3b2f2c", BOOT="#2b2a22", MOON="#d2f5c4", MOON_LT="#f3ffee", STEEL="#9aa3ad")
SKINS = ("#f0d2bc", "#e0b898", "#b9875f", "#8a5b3d", "#f5dccb", "#6f4732")
HAIRS = ("#e6e1d6", "#1b1715", "#d6bd78", "#6e3420", "#3a2a20", "#cfcac0")
EYES = ("#4a7a4a", "#4a6a3a", "#6a5a3a", "#3a5a4a", "#5a4a2a", "#5a7a3a")

STRIDE, BRACED, LUNGE, CROUCH, THROW = mr.STRIDE, mr.BRACED, mr.LUNGE, mr.CROUCH, mr.THROW
POISED = (((-2.3, 0.6, 10.2), (-2.6, 2.6, 4.2), (-0.55, -0.85, 0)), ((2.1, -2.6, 10.0), (2.4, -3.2, 4.1), (0.2, -1, 0)))
WS = 1.4   # heroic weapon scale
rot = mr.rot


def materials(sc):
    sc.material("metal", E["GOLD"], E["STEEL"])
    # the forest-green cloth (cloaks, under-dress) stays matte so the satin plate is what catches the light
    sc.material("satin", E["SILVER"], E["SILVER_DK"], E["IVORY"], E["IVORY_DK"], E["WOOD"], E["WOOD_DK"])
    sc.material("leather", E["LEATHER"], E["BOOT"])
    sc.material("glow", E["MOON"], E["MOON_LT"])


@base_part
def elf_base(sc, seed, radius=10.5, slab=True):
    """Sage turf, a sunk and tilted marble flagstone behind the figure, a few fallen gold and silver leaves."""
    rng = np.random.default_rng(900 + seed)
    base(sc, ground="#48513f", rock="#b4b0a4", grass="#5d7048", radius=radius,
         rocks=[(rng.uniform(-7, 7), rng.uniform(5, 8), 1.0, 0.8, 0.35)],
         tufts=[(rng.uniform(-7, -3), rng.uniform(-7, -4), 4, 0.9)])
    if slab:
        a = rng.uniform(0.6, 2.5)
        c = np.array([6.0 * np.cos(a), 6.0 * np.sin(a), 3.05])
        yaw = rng.uniform(0, np.pi)
        sc.box(c, (1.7, 1.15, 0.34), 0.12, "#aaa597", axes=((np.cos(yaw), np.sin(yaw), 0.08), (-np.sin(yaw), np.cos(yaw), 0)),
               k=0.1, sharp=0.9, noise=(0.03, 4, 0))
    for i in range(5):  # fallen leaves lying flat
        a = rng.uniform(0, 2 * np.pi)
        r = rng.uniform(4.5, radius - 1.2)
        p = np.array([r * np.cos(a), r * np.sin(a), 3.12])
        b = rng.uniform(0, np.pi)
        ax = (np.cos(b), np.sin(b), 0.0)
        sc.ellipsoid(p, (0.42, 0.22, 0.06), ("#b4974e", "#9a9a86", "#8a7a46")[i % 3],
                     axes=(ax, (-ax[1], ax[0], 0.0)), k=0.05)


# ---------------------------------------------------------------- the emblem
def crescent(sc, c, n, up=(0, 0, 1), size=0.8, colour=None, star=True, probe=True, mat=None):
    """The host's sigil: a crescent moon, horns up, cradling a small star. Sat on the surface near c facing n."""
    colour = colour or E["GOLD"]
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    side = np.cross(up, n)
    q = sc.surface(np.asarray(c, float) + n * 3, -n, reach=4.5) if probe else np.asarray(c, float)
    if q is None:
        return None
    with sc.detail(0.06):
        pts, rad = [], []
        for a in np.linspace(-2.25, 2.25, 9):
            pts.append(q + (side * np.sin(a) - up * np.cos(a)) * size + n * 0.02)
            rad.append(max(0.05, size * 0.27 * np.cos(a * 0.66)))
        sc.chain(pts, rad, colour, k=0.04, sharp=1.0, mat=mat)
        if star:
            s = q + up * size * 0.28 + n * 0.05
            sc.octa(s, size * 0.26, 1.0, colour, k=0.02, mat=mat)
    return q


# ---------------------------------------------------------------- the body
def elf(sc, seed, legs, drop=0.4, female=False, build="slim", lifted=None, feet=None, skirt_=True, hem=7.0,
        greaves=True, toes=None, split=True, robe=None, radius=10.5, buckle=True, **kw):
    """Under-dress, greaves and split surcoat skirt on its stance.
    lifted: side (or sides) whose foot is off the ground, toes along toes[side] if given;
    feet: {side: ground z} plants a foot on raised ground. robe: skirt colour (split=False closes it).
    radius: the base's (riders need a bigger one)."""
    lifted = tuple(lifted) if isinstance(lifted, (tuple, list)) else ((lifted,) if lifted else ())
    materials(sc)
    elf_base(sc, seed, radius=radius)
    feet = feet or {}
    f = Figure(sc, SKINS[seed % len(SKINS)], build=build, female=female, elf=True, drop=drop,
               eye=EYES[seed % len(EYES)], nose=0.9, **kw)
    f._seed = seed
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=(side not in lifted and side not in feet))
    if legs is KNEEL:
        sc.ellipsoid(np.array(legs[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), E["NIGHT"], k=0.4)
    f.trousers(E["NIGHT"], thick=0.17, sharp=0.95)
    boots(sc, f, lifted, feet, toes)
    if greaves:
        for sd in (R, L):
            greave(sc, f, sd)
    f.torso(chest=False)
    f.shirt(E["NIGHT"], thick=0.18, sharp=0.95)
    if skirt_:
        surcoat(sc, f, hem=hem + (2.5 if legs is KNEEL else 0.0), colour=robe, split=split)
    belt(sc, f, emblem=buckle)
    return f


def boots(sc, f, lifted=(), feet=None, toes=None):
    """Tall close-fitting boots; a lifted foot is drawn in the air, a foot in `feet` stands on raised ground."""
    feet, toes = feet or {}, toes or {}
    B = E["BOOT"]
    for sd in (R, L):
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        sc.capsule(an - unit(kn - an) * 0.3, an + (kn - an) * 0.62, 0.6, 0.7, B, sharp=0.9, k=0.3)
        fh = f.J["foot" + sd]
        if sd in lifted:
            fd = unit(toes[sd]) if sd in toes else unit(np.cross(unit(kn - an), (1, 0, 0)) * -1)
            sc.ellipsoid(an + fd * 0.9 + unit(an - kn) * 0.3, (0.62, 1.5, 0.55), B,
                         axes=(np.array([1.0, 0, 0]), fd), k=0.3, sharp=0.9)
        elif sd in feet:
            s_ = 1.12 * 1.12
            fh = unit(fh * (1, 1, 0))
            g = an[2] - feet[sd]
            sc.ellipsoid(an + fh * 0.75 * s_ - (0, 0, g - 0.5 * s_), (0.6 * s_, 1.38 * s_, 0.5 * s_), B,
                         axes=(np.cross(fh, (0, 0, 1)), fh), sharp=0.85, k=0.3)
            sc.sphere(an - fh * 0.25 - (0, 0, g - 0.55 * s_), 0.55 * s_, B, sharp=0.85, k=0.3)
        else:
            f.foot(sd, B, scale=1.1)


def greave(sc, f, sd):
    """Silver greave down the shin with a leaf-tipped knee cop pointing up the thigh."""
    S = E["SILVER"]
    hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
    a = unit(an - kn)
    n = mr._perp(a, (sgn(sd) * 0.15, -1, 0))
    if np.linalg.norm(n) < 0.4:
        n = mr._perp(a, (0, 0, 1))
    n = unit(n)
    g0, g1 = kn + a * 0.5, an - a * 0.25
    sc.capsule(g0, g1, 0.92, 0.74, S, k=0.05, sharp=0.97, clip=(-n, (g0 + g1) / 2 - n * 0.15), clipk=0.04)
    th_ = unit(hip - kn)
    lat = unit(np.cross(th_, n))
    nk = unit(mr._perp(th_, n) + n * 0.3) if np.linalg.norm(mr._perp(th_, n)) > 0.2 else n
    sc.capsule(kn + nk * 0.5 - th_ * 0.15, kn + nk * 0.45 + th_ * 1.5, 0.62, 0.08, S, k=0.1, sharp=0.95)  # knee cop
    sc.capsule(kn + nk * 0.62 + th_ * 0.1 - lat * 0.01, kn + nk * 0.55 + th_ * 1.2, 0.1, 0.04, E["SILVER_DK"], k=0.03)


def surcoat(sc, f, hem=7.0, colour=None, split=True):
    """Forest-green surcoat skirt from under the ribs, split at the front like coat tails, longer behind."""
    colour = colour or E["NIGHT"]
    kw = dict(clip=(unit(rot(f, (0, -1, -0.5))), f.t(0, -1.0, 17.2)), clipk=0.15) if split else {}
    w = f.J["pelvis"]
    tc = f.t(0, 0.15, 19.5)
    bx, by = w[0], w[1] + 0.5
    sc.cone(bx, by, hem - f.drop * 0.5, tc[2], 3.6, 1.6 * f.w, colour, folds=8, famp=0.4, shell=0.2, expo=0.75,
            squash=1.25, k=0.5, noise=(0.03, 4, 0), lean=(tc[0] - bx, tc[1] - by), **kw)


def belt(sc, f, z=17.5, emblem=True):
    c = f.belt(z, E["LEATHER"], None, thick=0.3)
    fw = rot(f, (0, -1, 0))
    if emblem:
        crescent(sc, c + fw * 1.6 + (0, 0, 0.05), fw, size=0.42, star=False)
    return c


def armour(sc, f, pauldrons=True, vambraces=True, scale=True, emblem=True):
    """Leaf-shaped silver plate: a ridged breastplate with the gilt crescent, a fauld of overlapping leaf scales,
    lamellar leaf pauldrons and leaf vambraces."""
    S, SD = E["SILVER"], E["SILVER_DK"]
    ch = f.J["chest"]
    fw = rot(f, (0, -1, 0))
    w, m = f.w, f.m
    sd_ = rot(f, (1, 0, 0))

    def reach(c, dirn, far=6.0):  # depth of the clothed body from c along dirn
        q = sc.surface(c + dirn * far, -dirn, reach=far)
        return far * 0.4 if q is None else float(np.dot(q - c, dirn))

    ab = f.t(0, 0.05, 19.4)
    for c, rz, k_ in ((ch, 2.45, 0.35), (ab, 2.0, 0.5)):  # fitted cuirass sized off the shirt it covers
        rx = float(np.clip(max(reach(c, sd_, 3.3), reach(c, -sd_, 3.3)), 1.6 * w, 2.4 * w + 0.3)) + 0.16
        for n_, back in ((fw, False), (-fw, True)):
            ry = float(np.clip(reach(c, n_, 3.0), 1.2, 1.55 * min(m, 1.12) + 0.45)) + (0.08 if back else 0.14)
            sc.ellipsoid(c, (rx, ry, rz), S, axes=(sd_, n_), sharp=0.97, k=k_,
                         clip=(-n_, c + n_ * 0.02), clipk=0.08)
            if not back:
                rxa, rya = rx, ry
    # two waist lames: shallow raised bands following the cuirass round the front (a straight bar laid on the
    # front would poke out past the curving flanks as horizontal spikes)
    for z, sz in ((19.9, 0.968), (19.1, 0.989)):
        cz = f.t(0, 0.05, z)
        sc.ellipsoid(cz, (rxa * sz + 0.09, rya * sz + 0.09, 0.24), SD, axes=(sd_, fw), k=0.1, sharp=0.97,
                     clip=(-fw, cz - fw * 0.2), clipk=0.08)
    for x_ in (-1, 1):  # engraved leaf panels either side of the keel
        pts = []
        for t in np.linspace(0, 1, 7):
            q = sc.surface(f.t(x_ * (0.35 + 1.1 * np.sin(t * np.pi)), -6, 23.2 - 2.8 * t), -fw)
            if q is not None:
                pts.append(q + fw * 0.02)
        if len(pts) > 2:
            sc.chain(pts, [0.07] * len(pts), SD, k=0.03)
    kl = [sc.surface(f.t(0, -6, z), -fw) for z in np.linspace(23.4, 19.6, 6)]  # keel ridge
    kl = [v for v in kl if v is not None]
    if len(kl) > 1:
        sc.chain(kl, [0.12] * len(kl), S, k=0.05)
    if emblem:
        crescent(sc, f.t(0, -5, 22.2), fw, size=0.62)
    if scale:
        fauld(sc, f)
    if pauldrons:
        for sd in (R, L):
            pauldron(sc, f, sd)
    if vambraces:
        for sd in (R, L):
            vambrace(sc, f, sd)


def fauld(sc, f, rows=(18.6,)):
    """Rows of overlapping leaf scales round the belly below the breastplate."""
    for r_, z in enumerate(rows):
        for i in range(11):
            a = -2.2 + i * 0.44 + r_ * 0.22
            dh = rot(f, (np.sin(a), -np.cos(a), 0))
            q = sc.surface(f.t(0, 0.1, z) + dh * 4.5, -dh, reach=4.5)
            if q is None:
                continue
            down = unit(rot(f, (0, 0, -1)) + dh * 0.15)
            lat = unit(np.cross(down, dh))
            col = E["SILVER"] if (i + r_) % 2 else E["SILVER_DK"]
            # short, thick scales hanging down and lying on the hips (not a thin frill)
            sc.ellipsoid(q + dh * 0.12 + down * 0.55, (0.5, 0.85, 0.18), col, axes=(lat, down), k=0.08, sharp=0.97)
            sc.capsule(q + dh * 0.12 + down * 1.05, q + dh * 0.08 + down * 1.5, 0.2, 0.07, col, k=0.06, sharp=0.97)


def pauldron(sc, f, sd):
    """Three leaf-shaped lames stepping down the upper arm, the last one drawn to a point."""
    S = E["SILVER"]
    sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
    a = unit(el - sh)
    out = unit(mr._perp(a, (sgn(sd), 0, 0.2)) if np.linalg.norm(mr._perp(a, (sgn(sd), 0, 0.2))) > 0.3 else (sgn(sd), 0, 0))
    sc.ellipsoid(sh + a * 0.3 + (0, 0, 0.2), (1.2, 1.2, 1.05), E["NIGHT"], k=0.2)  # padding keeps the cap attached
    for i, (t, r_) in enumerate(((0.35, 1.3), (0.95, 1.2), (1.5, 1.08))):
        c = sh + a * t + out * (0.12 + 0.1 * i) + (0, 0, 0.3 - 0.1 * i)
        n_ = unit(-a * 0.35 + out * 0.6 + np.array([0, 0, 0.6]))  # solid lames: crisp silver edge on the sleeve
        sc.ellipsoid(c, (r_, r_ * 0.95, 0.85 - 0.1 * i), S, k=0.05, sharp=0.97, clip=(-n_, c - n_ * 0.2), clipk=0.04)
    tip0 = sh + a * 1.8 + out * 0.8
    sc.capsule(tip0, tip0 + a * 1.0 + out * 0.12, 0.36, 0.06, S, k=0.1, sharp=0.97)


def vambrace(sc, f, sd):
    el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
    a = unit(wr - el)
    mid = el + (wr - el) * 0.5
    n = mr._perp(a, mid - f.J["chest"])
    if np.linalg.norm(n) < 0.3:
        n = mr._perp(a, (sgn(sd), 0, 0))
    n = unit(n)
    q = mr._on_limb(sc, mid, n, reach=1.8, near=1.3)
    if q is None:
        return
    lat = unit(np.cross(a, n))
    sc.ellipsoid(q + n * 0.02 - a * 0.1, (0.55, 0.12, 1.25), E["SILVER"], axes=(lat, n), k=0.08, sharp=0.95)
    sc.capsule(q + n * 0.08 + a * 0.9, q + n * 0.05 - a * 1.35, 0.11, 0.05, E["SILVER_DK"], k=0.03)  # leaf midrib
    sc.capsule(q - a * 1.1 + n * 0.02, q - a * 1.9 + n * 0.02, 0.34, 0.05, E["SILVER"], k=0.08)       # point to the elbow


def sleeves(sc, f, colour=None, to=0.88):
    for sd in (R, L):
        f.sleeve(sd, colour or E["NIGHT"], thick=0.16, to=to, sharp=0.95)


def tabard(sc, f, emblem=True, z_bot=9.0, width=2.2):
    """Long ivory tabard hanging from the belt down the front, the crescent on it in forest-green."""
    path = [(0.0, z) for z in np.arange(17.3, z_bot - 0.01, -0.7)]
    pts = ribbon(sc, f, path, width, E["IVORY"], thick=0.09, k=0.4)
    if emblem and len(pts) > 5:
        fw = rot(f, (0, -1, 0))
        crescent(sc, pts[4], fw, size=0.55, colour=E["NIGHT"], star=True)
    if len(pts) > 1:  # a gold hem
        d = unit(pts[-1] - pts[-2])
        across = unit(np.cross(d, rot(f, (0, -1, 0))))
        e = pts[-1] + d * 0.1 + rot(f, (0, -0.12, 0))
        sc.capsule(e - across * width * 0.5, e + across * width * 0.5, 0.1, None, E["GOLD"], k=0.04)
    return pts


def collar(sc, f, colour=None):
    """A stiff standing collar flaring up behind the jaw, open at the throat."""
    colour = colour or E["NIGHT"]
    nk = f.J["neck"]
    fw = rot(f, (0, -1, 0))
    b = nk + rot(f, (0, 0.35, -0.7))
    sc.cone(b[0], b[1], b[2], b[2] + 2.6, 1.75, 2.35, colour, folds=5, famp=0.06, shell=0.16, expo=1.0, squash=1.05,
            clip=(fw, nk + fw * 0.25), clipk=0.1, k=0.2, sharp=0.95)
    sc.torus(np.array([b[0], b[1], b[2] + 2.6]), (0, 0, 1), 2.35, 0.1, colour=E["SILVER"], k=0.04,
             clip=(fw, nk + fw * 0.25), clipk=0.05)


def cloak(sc, f, z0=5.5, r0=4.9, colour=None, lining=None):
    """High-collared forest-green cloak, fastened with gilt clasps."""
    cape(sc, f, colour or E["NIGHT"], z0=z0, r0=r0, collar=False, lining=lining)
    collar(sc, f, colour)
    fw = rot(f, (0, -1, 0))
    for x in (-1, 1):
        q = sc.surface(f.t(x * 1.55, -5, 23.75), fw)
        if q is not None:
            sc.cylinder(q - fw * 0.05, fw, 0.36, 0.1, 0.05, E["GOLD"], k=0.04)
    sc.capsule(f.t(-1.55, -1.6, 23.7), f.t(1.55, -1.6, 23.7), 0.07, None, E["GOLD"], k=0.03)  # chain between


def short_cloak(sc, f, colour=None):
    """Shoulder cape to the hips (scouts, gunners): mantle plus a short back panel."""
    colour = colour or E["NIGHT"]
    mantle(sc, f, colour)
    top = f.t(0, 0.45, 23.8)
    bot = f.t(0, 1.4, 16.0)
    sc.cone(bot[0], bot[1], bot[2], top[2], 4.1, 2.9, colour, folds=8, famp=0.45, shell=0.22, expo=1.7, squash=1.35,
            lean=(top[0] - bot[0], top[1] - bot[1]), clip=(unit(rot(f, (0, -1, 0))), f.t(0, -0.35, 20)), clipk=0.3,
            k=0.45)


# ---------------------------------------------------------------- heads
def helm(sc, f, seed=0, plume=None, crest=True, cheeks=True):
    """Open silver sallet: cap to the brow, sides cut away over the long ears, leaf cheek guards, a swept-back
    blade crest, the gilt crescent on the brow. plume: colour of a horsehair plume streaming from the crest."""
    hp, hc = f.hp, f.J["head"]
    f.head()
    f.brows(HAIRS[seed % len(HAIRS)], 0.7)
    hn = unit(hp(0, 0, 1) - hc)
    fw = unit(hp(0, -1, 0) - hc)
    hx = unit(hp(1, 0, 0) - hc)
    S = E["SILVER"]
    with sc.dense(1.6):
        sc.ellipsoid(hp(0, 0.18, 0.45), (1.74, 1.98, 1.85), S, k=0.15, sharp=0.95,
                     clip=(-hn, hp(0, 0, -0.35)), clip2=(unit(hp(0, -0.35, -1) - hc), hp(0, -1.4, 0.72)), clipk=0.08)
        sc.capsule(hp(0, 1.95, -0.1), hp(0, 2.6, -1.4), 0.6, 0.25, S, k=0.25)  # tail over the nape
        sc.torus(hp(0, -1.0, 0.95), unit(hp(0, -0.35, 1) - hc), 1.0, 0.09, Rv=0.7, colour=E["SILVER_DK"], k=0.04,
                 clip=(-fw, hp(0, -0.9, 0)), clipk=0.03)  # brow rim
        crescent(sc, hp(0, -2.0, 1.15), unit(fw + hn * 0.35), up=hn, size=0.34)
        if cheeks:
            for s_ in (-1, 1):  # leaf cheek guards hung from the temples
                c = hp(s_ * 1.32, -0.75, -0.55)
                n = unit(hp(s_ * 1, -0.35, 0) - hc)
                d = unit(hp(s_ * -0.15, -0.35, -1) - hc)
                sc.ellipsoid(c, (0.16, 0.55, 1.05), S, axes=(n, unit(np.cross(d, n))), k=0.1, sharp=0.95)
                sc.capsule(c - d * 0.6, c + d * 1.25, 0.22, 0.05, S, k=0.08)
                sc.capsule(hp(s_ * 1.45, -0.6, 0.35), c - d * 0.5, 0.2, None, S, k=0.08)
        if crest:  # a swept-back blade, rising from the brow and trailing down behind
            pts = [hp(0, -1.3, 1.65), hp(0, -0.3, 2.35), hp(0, 0.9, 2.55), hp(0, 2.1, 2.2), hp(0, 3.1, 1.2),
                   hp(0, 3.6, -0.2)]
            hh = [0.28, 0.55, 0.62, 0.55, 0.4, 0.15]
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                dd = unit(b - a)
                upn = unit(np.cross(hx, dd))
                if np.dot(upn, hn) < 0:
                    upn = -upn
                m = (a + b) / 2
                sc.ellipsoid(m - upn * 0.1, (0.1, np.linalg.norm(b - a) / 2 + 0.35, (hh[i] + hh[i + 1]) / 2), S,
                             axes=(hx, dd), k=0.2, sharp=0.97)
            if plume:
                sc.chain([hp(0, 0.9, 2.6), hp(0, 2.4, 2.4), hp(0, 3.8, 1.0), hp(0.3, 4.4, -1.4), hp(0.5, 4.6, -3.2)],
                         [0.35, 0.5, 0.45, 0.32, 0.12], plume, k=0.25, noise=(0.04, 10, 1))


def bare_head(sc, f, seed=0, style=None, circlet=True, hair=None):
    hair = hair or HAIRS[seed % len(HAIRS)]
    style = style or ("long", "braid", "ponytail")[seed % 3]
    f.head()
    f.brows(hair, 0.7)
    f.hair(style, hair, length=1.1)
    if circlet:
        hc = f.J["head"]
        hn = unit(f.hp(0, 0.05, 1) - hc)
        sc.torus(f.hp(0, 0.1, 0.78), hn, 1.6, 0.1, Rv=1.8, colour=E["SILVER"], k=0.04)
        g = sc.surface(f.hp(0, -4, 0.95), unit(f.hp(0, 1, 0) - f.hp(0, 0, 0)), reach=5)
        if g is not None:
            sc.octa(g + unit(f.hp(0, -1, 0) - hc) * 0.1, 0.2, 1.4, E["MOON"], k=0.03, mat="glow")


def hood(sc, f, seed=0, colour=None):
    f.head()
    f.brows(HAIRS[seed % len(HAIRS)], 0.7)
    c = colour or E["NIGHT"]
    hood_up(sc, f, c)
    # cowl: the hood's skirt laid round the neck and over the shoulders, so hood and cloak are one garment
    sc.ellipsoid(f.t(0, 0.35, 24.5), (2.15 * f.w, 1.75, 0.9), c, k=0.45, sharp=0.9,
                 clip=((0, 0, -1), f.t(0, 0, 23.7)), clipk=0.3)
    sc.capsule(f.hp(0, 1.2, -0.6), f.t(0, 1.55, 22.6), 0.95, 0.75, c, k=0.45, sharp=0.9)  # back of the hood falling
    sc.capsule(f.hp(0, -0.6, -1.9), f.t(0, -1.45, 23.2), 0.5, 0.35, c, k=0.4, sharp=0.9)  # dip at the throat


def finish(sc, f, seed, head="helm", cloak_=True, tab=True, arm_kw=None, plume=None, sleeve_to=0.88):
    sleeves(sc, f, to=sleeve_to)
    armour(sc, f, **(arm_kw or {}))
    if tab:
        tabard(sc, f)
    if cloak_ == "short":
        short_cloak(sc, f)
    elif cloak_:
        cloak(sc, f)
    if head == "helm":
        helm(sc, f, seed, plume=plume)
    elif head == "hood":
        hood(sc, f, seed)
    elif head == "bare":
        bare_head(sc, f, seed)


# ---------------------------------------------------------------- weapons (P0 = bore point above the grip)
def _grip(d, u):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return -unit(u - d * 0.25) * 0.85


def p0_for(point, off, d, u, ws=WS):
    """P0 such that the unscaled offset `off` (from P0) of a gun drawn ws-scaled about its grip lands on point."""
    go = _grip(d, u)
    G = np.asarray(point, float) - ws * (np.asarray(off, float) - go)
    return G - go


def scaled_pt(P0, off, d, u, ws=WS):
    go = _grip(d, u)
    return P0 + go + (np.asarray(off, float) - go) * ws


def scaled(sc, P0, d, u, s=WS):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return sc.scaled(s, pivot=P0 + _grip(d, u))


def shoulder(f, d, ws=WS, pocket=None, butt=(-3.55, -0.55)):
    """P0 that seats the scaled butt (offset `butt` = (along d, along u) from P0) in the right shoulder pocket."""
    d = unit(d)
    u = unit(np.array([0, 0, 1.0]) - d * d[2])
    B = f.J["shoulderR"] + rot(f, (0.45, -0.75, -0.45)) if pocket is None else pocket
    go = _grip(d, u)
    bo = d * butt[0] + u * butt[1]
    G = B - ws * (bo - go)
    return G - go, d, u


def crescent_butt(sc, b, d, u, v, colour):
    """A butt plate swept into a crescent, horns curling back along the stock."""
    pts = [b + u * 0.78 + d * 0.35, b + u * 0.45, b, b - u * 0.45, b - u * 0.82 + d * 0.38]
    sc.chain(pts, [0.06, 0.15, 0.17, 0.15, 0.06], colour, k=0.04)


def long_rifle(sc, P0, d, u, scope=False, bayonet=False, length=8.2, ws=WS):
    with scaled(sc, P0, d, u, ws):
        _long_rifle(sc, P0, d, u, scope, bayonet, length)


def _long_rifle(sc, P0, d, u, scope, bayonet, length):
    """Long rifle: carved pale stock with a crescent butt plate, a slender silver barrel with gilt bands,
    a leaf-shaped muzzle; optional moonstone scope and leaf bayonet."""
    d, u, v = frame(d, u)
    ax = (v, d)
    W, WD, S, SD, G = E["WOOD"], E["WOOD_DK"], E["SILVER"], E["SILVER_DK"], E["GOLD"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.2, P0 - g * 0.98, 0.25, 0.22, W, k=0.06)                                   # grip
    sc.box(P0 - d * 1.95 - u * 0.42, (0.3, 1.5, 0.46), 0.18, W, axes=(v, unit(d + u * 0.12)), k=0.15)  # stock
    sc.box(P0 - d * 1.6 + u * 0.05, (0.26, 0.9, 0.14), 0.08, W, axes=ax, k=0.08)                     # comb
    for t in (-1.2, -2.0, -2.8):  # carved grooves along the stock
        sc.capsule(P0 + d * (t + 0.5) - u * 0.42 + v * 0.31, P0 + d * (t - 0.3) - u * 0.55 + v * 0.31, 0.05, None,
                   WD, k=0.02)
    crescent_butt(sc, P0 - d * 3.45 - u * 0.55, d, u, v, S)
    sc.capsule(P0 + d * 0.3 - u * 0.25, P0 + d * (length * 0.68) - u * 0.18, 0.3, 0.2, W, k=0.08)  # fore-stock
    sc.box(P0 + d * 0.35, (0.27, 0.75, 0.3), 0.08, S, axes=ax, k=0.04, sharp=1.0)                     # receiver
    sc.capsule(P0 + d * 0.0 + v * 0.3 + u * 0.1, P0 - d * 0.25 + v * 0.55 + u * 0.35, 0.08, None, SD, k=0.02)
    sc.torus(P0 + d * 0.25 - u * 0.6, v, 0.26, 0.07, colour=S, k=0.02, sharp=1.0)                      # guard
    sc.capsule(P0, P0 + d * length, 0.17, 0.15, S, k=0.03, sharp=1.0)                                   # barrel
    for t in (0.33, 0.55):
        sc.torus(P0 + d * length * t - u * 0.1, d, 0.33, 0.07, colour=G, k=0.02, sharp=1.0)
    m = P0 + d * (length + 0.1)
    sc.ellipsoid(m, (0.26, 0.42, 0.26), S, axes=(v, d), k=0.05, sharp=1.0)                             # muzzle
    sc.cylinder(m + d * 0.32, d, 0.1, 0.2, 0.02, None, op="s", k=0.02)
    sc.box(P0 + d * (length - 0.3) + u * 0.22, (0.04, 0.12, 0.12), 0.02, S, axes=ax, k=0.02)           # sight
    if scope:
        Sc = P0 + u * 0.68
        sc.capsule(Sc - d * 0.6, Sc + d * 2.6, 0.2, 0.2, S, k=0.03)
        sc.capsule(Sc + d * 2.6, Sc + d * 3.1, 0.2, 0.3, S, k=0.03)
        for t in (0.0, 1.9):
            sc.box(P0 + d * t + u * 0.42, (0.15, 0.14, 0.26), 0.04, SD, axes=ax, k=0.02)
        sc.sphere(Sc + d * 3.1, 0.24, E["MOON"], k=0.02, mat="glow")
        sc.torus(Sc + d * 1.0, d, 0.22, 0.06, colour=G, k=0.02)
    if bayonet:  # leaf-shaped blade under the muzzle
        bb = m - u * 0.35 + d * 0.3
        sc.cylinder(bb, d, 0.16, 0.25, 0.03, S, k=0.02)
        sc.ellipsoid(bb + d * 1.6, (0.42, 1.55, 0.09), E["STEEL"], axes=(u, d), k=0.03, sharp=1.0)
        sc.capsule(bb + d * 2.9, bb + d * 3.5, 0.12, 0.02, E["STEEL"], k=0.03)


def repeater(sc, P0, d, u, ws=WS):
    with scaled(sc, P0, d, u, ws):
        _repeater(sc, P0, d, u)


def _repeater(sc, P0, d, u):
    """Heavy repeating rifle: carved stock, an ivory drum magazine on top, a long barrel inside a jacket of
    leaf-shaped cooling vanes, a crescent carry handle, folded bipod."""
    d, u, v = frame(d, u)
    ax = (v, d)
    W, S, SD, G, I = E["WOOD"], E["SILVER"], E["SILVER_DK"], E["GOLD"], E["IVORY"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.2, P0 - g * 0.98, 0.26, 0.23, W, k=0.06)
    sc.box(P0 - d * 1.9 - u * 0.35, (0.32, 1.4, 0.5), 0.18, W, axes=(v, unit(d + u * 0.1)), k=0.15)
    crescent_butt(sc, P0 - d * 3.35 - u * 0.48, d, u, v, S)
    sc.box(P0 + d * 0.8, (0.45, 1.5, 0.55), 0.14, S, axes=ax, k=0.05, sharp=1.0)                       # receiver
    sc.cylinder(P0 + d * 0.9 + u * 0.95, u, 0.95, 0.32, 0.12, I, k=0.05)                               # drum
    sc.torus(P0 + d * 0.9 + u * 1.28, u, 0.92, 0.08, colour=G, k=0.02)
    sc.sphere(P0 + d * 0.9 + u * 1.32, 0.22, S, k=0.03)
    sc.capsule(P0 + d * 2.2, P0 + d * 7.6, 0.4, 0.34, SD, k=0.04, sharp=1.0)                         # jacket
    for i, t in enumerate(np.linspace(2.6, 6.8, 7)):  # leaf vanes round the jacket
        for a in (0.0, np.pi / 2, np.pi, 1.5 * np.pi):
            o = u * np.cos(a + i * 0.4) + v * np.sin(a + i * 0.4)
            sc.ellipsoid(P0 + d * t + o * 0.45, (0.06, 0.38, 0.16), S, axes=(np.cross(d, o), d), k=0.04)
    sc.capsule(P0 + d * 7.6, P0 + d * 8.6, 0.2, 0.18, S, k=0.03)
    sc.ellipsoid(P0 + d * 8.75, (0.3, 0.38, 0.3), S, axes=(v, d), k=0.05)
    sc.chain([P0 + d * 0.4 + u * 0.6, P0 + d * 1.6 + u * 1.75, P0 + d * 3.2 + u * 1.3, P0 + d * 3.6 + u * 0.45],
             [0.11, 0.13, 0.12, 0.1], G, k=0.04)                                                        # carry handle
    for s_ in (-1, 1):  # folded bipod
        sc.capsule(P0 + d * 6.6 - u * 0.35, P0 + d * 4.6 - u * 0.5 + v * s_ * 0.3, 0.09, None, SD, k=0.02)


def fowler(sc, P0, d, u, ws=WS):
    with scaled(sc, P0, d, u, ws):
        _fowler(sc, P0, d, u)


def _fowler(sc, P0, d, u):
    """Double-barrelled fowling piece: side-by-side silver barrels with flared muzzles, carved stock, gilt
    side plates."""
    d, u, v = frame(d, u)
    ax = (v, d)
    W, S, G = E["WOOD"], E["SILVER"], E["GOLD"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.2, P0 - g * 0.98, 0.25, 0.22, W, k=0.06)
    sc.box(P0 - d * 1.9 - u * 0.4, (0.32, 1.45, 0.5), 0.18, W, axes=(v, unit(d + u * 0.12)), k=0.15)
    crescent_butt(sc, P0 - d * 3.4 - u * 0.52, d, u, v, S)
    sc.box(P0 + d * 0.3, (0.42, 0.7, 0.42), 0.12, S, axes=ax, k=0.05)
    for s_ in (-1, 1):
        sc.box(P0 + d * 0.3 + v * s_ * 0.43, (0.03, 0.5, 0.28), 0.02, G, axes=ax, k=0.02)                 # side plates
        sc.capsule(P0 + d * 0.8 + v * s_ * 0.23 + u * 0.05, P0 + d * 5.6 + v * s_ * 0.23 + u * 0.05, 0.24, 0.22, S,
                   k=0.03, sharp=1.0)
        sc.capsule(P0 + d * 5.5 + v * s_ * 0.23, P0 + d * 6.1 + v * s_ * 0.26, 0.22, 0.34, S, k=0.04)    # flare
        sc.cylinder(P0 + d * 6.15 + v * s_ * 0.26, d, 0.2, 0.2, 0.02, None, op="s", k=0.02)
    sc.capsule(P0 + d * 0.9 - u * 0.3, P0 + d * 3.6 - u * 0.3, 0.3, 0.24, W, k=0.08)                   # fore-end
    sc.torus(P0 + d * 4.4, d, 0.52, 0.07, Rv=0.32, colour=G, k=0.02)


def pistol(sc, g, gax, d, ws=1.8):
    """Long-barrelled pistol: carved grip with a crescent pommel, silver barrel. Grip runs along gax."""
    with sc.scaled(ws, pivot=g):
        d, gax = unit(d), unit(gax)
        u = unit(gax - d * np.dot(gax, d))
        P0 = g + u * 0.7
        v = np.cross(d, u)
        sc.capsule(g - u * 0.6 - d * 0.15, P0, 0.22, 0.19, E["WOOD"], k=0.05)
        crescent_butt(sc, g - u * 0.72 - d * 0.2, u, d, v, E["SILVER"])
        sc.box(P0 + d * 0.25, (0.2, 0.55, 0.28), 0.07, E["SILVER"], axes=(v, d), k=0.04)
        sc.capsule(P0 + d * 0.4, P0 + d * 2.6, 0.15, 0.13, E["SILVER"], k=0.03, sharp=1.0)
        sc.torus(P0 + d * 1.6, d, 0.17, 0.05, colour=E["GOLD"], k=0.02)
        sc.ellipsoid(P0 + d * 2.65, (0.2, 0.28, 0.2), E["SILVER"], axes=(v, d), k=0.04)
        sc.torus(P0 + d * 0.15 - u * 0.4, v, 0.2, 0.05, colour=E["SILVER"], k=0.02)


def moon_blade(sc, g, h, b, L=8.6, colour=None):
    """Curved moon-blade through the fist at g: green-wrapped grip, a crescent guard whose horns sweep up
    the blade, a long slender curved silver blade with a gilt line along the back."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    colour = colour or E["STEEL"]
    sc.capsule(g - h * 0.85, g + h * 0.55, 0.24, 0.23, E["NIGHT"], k=0.04, noise=(0.02, 10, 2))
    sc.ellipsoid(g - h * 1.0, (0.24, 0.24, 0.34), E["SILVER"], axes=(b, h), k=0.04)
    sc.octa(g - h * 1.32, 0.16, 1.4, E["MOON"], k=0.02, mat="glow")
    gc = g + h * 0.72
    for s_ in (-1, 1):  # crescent guard: horns sweeping up along the blade
        sc.chain([gc, gc + b * s_ * 0.8 + h * 0.05, gc + b * s_ * 1.15 + h * 0.65], [0.22, 0.17, 0.07], E["SILVER"],
                 k=0.04)
    prev = None
    for t in np.arange(0.75, L, 0.2):
        c = g + h * t - b * 0.02 * t * t
        tan = unit(h - b * 0.04 * t)
        bt = unit(b - tan * np.dot(b, tan))
        w = 0.64 - 0.016 * t
        sc.box(c, (w, 0.24, 0.08), 0.04, colour, axes=(bt, tan), k=0.05, sharp=1.0, mat="metal")
        prev = (c, tan, bt, w)
    c, tan, bt, w = prev
    sc.box(c + tan * 0.7 - bt * 0.15, (w * 0.9, 0.75, 0.08), 0.03, colour, axes=(bt, tan), k=0.05, sharp=1.0,
           mat="metal", clip=(unit(tan + bt * 1.1), c + tan * 0.6 - bt * 0.15))
    spine = [g + h * t - b * 0.02 * t * t - unit(b - h * 0.04 * t) * (0.6 - 0.016 * t) for t in np.arange(0.9, L - 0.4, 0.8)]
    sc.chain(spine, [0.07] * len(spine), E["GOLD"], k=0.02)


def scabbard(sc, top, d, L=7.0, colour=None):
    d = unit(d)
    colour = colour or E["NIGHT_DK"]
    sc.capsule(top, top + d * L, 0.38, 0.26, colour, k=0.06)
    for t in (0.1, L - 0.4):
        sc.torus(top + d * t, d, 0.38, 0.08, colour=E["SILVER"], k=0.02)
    sc.capsule(top - d * 0.2, top - d * 1.4, 0.2, 0.2, E["NIGHT"], k=0.04)
    sc.ellipsoid(top - d * 1.55, (0.22, 0.22, 0.3), E["SILVER"], axes=perp_frame(d), k=0.03)


def flash(sc, tip, d, seed=0):
    star_burst(sc, tip + unit(d) * 0.6, "#ffe6a8", count=10, r_in=0.2, r_out=1.5, rad=0.12, seed=seed, min_z=-1.0)
    sc.sphere(tip + unit(d) * 0.5, 0.42, E["MOON_LT"], k=0.05, mat="glow")


def head_axes(f):
    hc = f.J["head"]
    return unit(f.hp(0, -1, 0) - hc), unit(f.hp(1, 0, 0) - hc), unit(f.hp(0, 0, 1) - hc)


def mouth_open(sc, f, w=0.4, h=0.3):
    fw, hx, _ = head_axes(f)
    with sc.dense(2.0):
        sc.ellipsoid(f.hp(0, -1.65, -1.05), (w, 0.3, h), None, axes=(hx, fw), op="s", k=0.05)
        sc.ellipsoid(f.hp(0, -1.3, -1.05), (w * 0.9, 0.22, h * 0.85), "#3a1418", axes=(hx, fw), k=0.04)


# ---------------------------------------------------------------- line troops
def elf_rifleman(sc):
    """Braced and turned into the shot, long rifle shouldered, cheek on the carved comb; cloak swept behind."""
    f = elf(sc, 1, BRACED, drop=0.8, lean=-0.02, twist=-0.8, head_tilt=0.12, female=True)
    P0, d, u = shoulder(f, mr.aim_dir(f.twist, 0.02))
    hold(f, P0, d, u, fore=3.2, scale=WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    long_rifle(sc, P0, d, u)
    finish(sc, f, 1)
    return f


def elf_kneeling(sc):
    """Down on one knee, rifle shouldered, the cloak pooled on the ground behind."""
    f = elf(sc, 2, KNEEL, drop=KNEEL_DROP, lean=0.22, twist=0.45, head_tilt=0.16)
    P0, d, u = shoulder(f, mr.aim_dir(f.twist, 0.0))
    hold(f, P0, d, u, fore=3.0, scale=WS, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    long_rifle(sc, P0, d, u)
    finish(sc, f, 2, cloak_=False)
    cloak(sc, f, z0=3.4, r0=4.4)
    return f


def elf_officer(sc):
    """Bare-headed captain in a circlet, striding on with the moon-blade thrust forward and up to point the line
    on, a long pistol at the hip, the high-collared cloak flaring."""
    f = elf(sc, 3, STRIDE, drop=0.7, lean=0.08, twist=-0.35, head_turn=-0.05, head_tilt=-0.1, build="avg")
    h = unit(rot(f, (-0.15, -1, 0.55)))
    mr.grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.6, -5.0, 1.4)), h, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.6))
    moon_blade(sc, f.J["gripR"], h, rot(f, (0, 0, 1)), L=9.2)
    place_hand(f, L, f.J["hipL"] + rot(f, (0.9, -0.6, 0.3)), (0, -0.2, -1), (-1, 0, 0), "relaxed", pole=(1, 0.4, -0.3))
    finish(sc, f, 3, head="bare")
    hl = f.J["hipL"] + rot(f, (1.35, 0.25, -1.0))  # holstered pistol under the left hand
    hax = unit(rot(f, (0.15, 0.4, -1)))
    sc.box(hl, (0.36, 0.55, 1.0), 0.15, E["LEATHER"], axes=(rot(f, (1, 0, 0)), unit(np.cross(hax, rot(f, (1, 0, 0))))),
           k=0.08)
    sc.capsule(hl - hax * 1.0, hl - hax * 1.0 + unit(rot(f, (0.1, -0.5, 0.8))) * 1.2, 0.24, 0.2, E["WOOD"], k=0.05)
    mouth_open(sc, f, 0.32, 0.22)
    return f


def elf_sergeant(sc):
    """Plumed sergeant halted mid-stride, rifle with a leaf bayonet held at the trail in the left hand, right
    fist raised to call the line forward."""
    f = elf(sc, 4, POISED, drop=0.6, lean=0.04, twist=0.3, head_turn=-0.45, head_tilt=-0.08, build="avg")
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.6, -0.3, 5.6)), (0, -0.1, 1), (0, -1, 0), "fist",
               pole=(-1, 0.2, -0.3))
    d = unit(rot(f, (0.1, -1, -0.42)))
    u = unit(np.cross(d, rot(f, (1, 0, 0))))
    if u[2] < 0:
        u = -u
    g = f.J["shoulderL"] + rot(f, (0.9, -0.6, -4.6))
    mr.grip_on(f, L, g, d, -u, pole=(1, 0.4, -0.5))
    P0 = p0_for(f.J["gripL"], d * 2.2 - u * 0.3, d, u)
    long_rifle(sc, P0, d, u, bayonet=True)
    finish(sc, f, 4, plume=E["IVORY"])
    mouth_open(sc, f, 0.36, 0.3)
    return f


def elf_gunner(sc):
    """Heavy repeater fired from the hip, leaning into the recoil, short shoulder cape, spent cases spilling."""
    f = elf(sc, 5, BRACED, drop=1.0, lean=-0.15, twist=-0.35, head_tilt=-0.08, build="muscular", hem=8.0)
    P0, d, u = mr.hip_ready(f, pitch=0.06)
    P0 = P0 + rot(f, (0.4, 0.3, 0.6))
    hold(f, P0, d, u, fore=3.6, scale=WS, poleR=(-1, 0.6, -0.6), poleL=(0.6, 0.2, -1))
    repeater(sc, P0, d, u)
    flash(sc, scaled_pt(P0, d * 8.9, d, u), d, 5)
    finish(sc, f, 5, cloak_="short")
    for i in range(5):  # spent cases tumbling out
        p = P0 + rot(f, (1.1 + 0.3 * i, 0.3 * i, -0.6 - 0.9 * i))
        sc.capsule(p, p + (0.3, 0.1, -0.2), 0.12, None, E["GOLD"], k=0.02)
    return f


def column_drum(sc, c, r=1.9, h=1.4, tilt=0.06):
    """A fallen fluted marble column drum. Tall enough to shape the profile: figure part (impostor), not base."""
    with sc.part("figure"):
        c = np.asarray(c, float)
        sc.cylinder(c, (tilt, 0, 1), r, h / 2, 0.25, "#b9b4a6", k=0.1, noise=(0.03, 4, 0))
        for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
            sc.capsule(c + (r * 1.02 * np.cos(a), r * 1.02 * np.sin(a), -h * 0.4),
                       c + (r * 1.02 * np.cos(a), r * 1.02 * np.sin(a), h * 0.4), 0.16, None, None, op="s", k=0.05)
    return c[2] + h / 2


def elf_sniper(sc):
    """Marksman with one boot up on a fallen column drum, leaning into a long scoped rifle, hood down."""
    top = column_drum(sc, (2.4, -3.2, 3.0 + 1.6), r=2.0, h=3.2)
    LEGS = (((-2.4, 0.4, 10.0), (-2.7, 2.4, 4.2), (-0.5, -0.85, 0)), ((2.4, -3.0, 12.6), (2.5, -3.6, top + 1.05), (0.2, -1, 0)))
    f = elf(sc, 6, LEGS, drop=0.9, lean=0.2, twist=-0.55, head_tilt=0.18, feet={L: top}, female=True)
    P0, d, u = shoulder(f, mr.aim_dir(f.twist, -0.02))
    hold(f, P0, d, u, fore=3.4, scale=WS, poleR=(-1, 0.4, -0.6), poleL=(0.6, -0.2, -1))
    long_rifle(sc, P0, d, u, scope=True, length=9.0)
    finish(sc, f, 6, head=None, cloak_=False)
    cloak(sc, f, z0=6.5, r0=4.6)
    bare_head(sc, f, 6, style="bun")  # hair gathered up, clear of the high collar
    return f


def elf_scout(sc):
    """Outrider sprinting, back foot kicked up, carbine across the chest, hood up, short cape streaming."""
    RUN = (((-2.0, 2.4, 10.4), (-2.2, 5.8, 7.6), (-0.2, -0.4, -1)), ((2.0, -3.2, 10.8), (2.2, -3.8, 4.1), (0.2, -1, 0)))
    f = elf(sc, 7, RUN, drop=0.7, lean=0.3, twist=-0.4, head_turn=0.3, head_tilt=0.1, lifted=R, hem=9.0)
    P0 = f.t(0.2, -2.8, 21.4)
    d, u = unit(rot(f, (0.6, -0.8, 0.25))), np.array([0, 0, 1.0])
    hold(f, P0, d, u, fore=2.6, scale=WS, poleR=(-1, 0.2, -1), poleL=(1, -0.2, -1))
    long_rifle(sc, P0, d, u, length=6.0)
    finish(sc, f, 7, head="hood", cloak_="short", arm_kw=dict(pauldrons=False, scale=False))
    return f


def crystal_grenade(sc, c, s=1.0):
    sc.sphere(c, 0.55 * s, "#e2f5dc", k=0.05, mat="clear")
    sc.octa(c, 0.32 * s, 1.5, E["MOON"], k=0.03, mat="glow")
    for a in (0, 2.1, 4.2):
        sc.capsule(c + (0, 0, 0.5 * s), c + (0.45 * np.cos(a) * s, 0.45 * np.sin(a) * s, -0.2 * s), 0.07, None,
                   E["SILVER"], k=0.02)
    sc.cylinder(c + (0, 0, 0.6 * s), (0, 0, 1), 0.2 * s, 0.12 * s, 0.03, E["GOLD"], k=0.02)


def elf_grenadier(sc):
    """Mid-throw: wound back with a crystal grenade cocked behind the head, the other arm flung out to aim."""
    f = elf(sc, 8, THROW, drop=1.0, lean=-0.12, twist=-0.8, head_turn=0.65, head_tilt=-0.05, female=True)
    sc.material("clear", "#e2f5dc")
    place_hand(f, R, f.J["shoulderR"] + np.array([0.4, 2.8, 2.9]), (0, -0.3, 1), (0, -1, 0), "fist", pole=(-0.6, 1, -0.6))
    place_hand(f, L, f.J["shoulderL"] + np.array([-0.6, -5.8, 1.6]), (-0.1, -1, 0.15), (0, 0, -1), "open",
               pole=(1, 0, -1))
    crystal_grenade(sc, f.J["gripR"] + (0, 0, 0.25), 1.2)
    finish(sc, f, 8, cloak_=False)
    for i in range(3):  # spare grenades on a bandolier
        q = sc.surface(f.t(-1.4 + 0.6 * i, -5, 19.4 + 0.3 * i), rot(f, (0, -1, 0)))
        if q is not None:
            crystal_grenade(sc, q + rot(f, (0, -0.35, 0)), 0.7)
    b = f.t(0, 2.4, 20.5)  # rifle slung across the back
    dd = unit(rot(f, (1, 0.1, 0.9)))
    sc.capsule(b - dd * 4.0, b + dd * 4.0, 0.26, 0.22, E["WOOD"], k=0.05)
    sc.capsule(b + dd * 2.0, b + dd * 6.0, 0.16, None, E["SILVER"], k=0.04)
    short_cloak(sc, f)
    return f


def elf_shotgunner(sc):
    """Close-quarters lunge, the double fowler fired from the hip, both barrels flaring."""
    f = elf(sc, 9, LUNGE, drop=1.8, lean=0.2, twist=-0.6, head_tilt=0.15, build="avg")
    P0, d, u = mr.hip_ready(f, pitch=0.02)
    P0 = P0 + rot(f, (0.2, 0.0, 0.8))
    hold(f, P0, d, u, fore=2.6, scale=WS, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    fowler(sc, P0, d, u)
    flash(sc, scaled_pt(P0, d * 6.3, d, u), d, 9)
    finish(sc, f, 9)
    return f


def elf_sword_pistol(sc):
    """Duellist turning in: the moon-blade cocked high behind the head for a downward cut, the long pistol
    levelled at arm's length with the other hand."""
    LEGS = (((-2.6, 0.8, 9.4), (-3.0, 3.6, 4.2), (-0.8, -0.5, 0)), ((2.3, -3.4, 9.6), (2.6, -4.8, 4.1), (0.15, -1, 0)))
    f = elf(sc, 10, LEGS, drop=1.6, lean=0.08, twist=-0.5, head_turn=0.25, head_tilt=0.05, female=True)
    aim = mr.aim_dir(f.twist + 0.35, 0.06)
    place_hand(f, L, f.J["shoulderL"] + aim * 6.0 + np.array([0, 0, 0.3]), aim, rot(f, (-1, 0, 0)), "grip",
               pole=(1, 0, -1))
    gax = f.J["gripaxisL"] if f.J["gripaxisL"][2] >= 0 else -f.J["gripaxisL"]
    pistol(sc, f.J["gripL"], gax, aim)
    h = mr.grip_on(f, R, f.J["shoulderR"] + rot(f, (-0.9, 1.0, 6.0)), rot(f, (0.3, 0.8, 0.5)), rot(f, (1, -0.4, 0)),
                   pole=rot(f, (-1, 0.3, -0.2)))
    moon_blade(sc, f.J["gripR"], h, rot(f, (0, -0.3, 1)), L=9.0)
    finish(sc, f, 10, head="bare")
    return f

# ---------------------------------------------------------------- support
MED = dict(CROSS="#8a1a3c", AMBER="#8a4e18", CORK="#b08a5a", STONE="#8e8a80", STONE_DK="#5e5a52", HERB="#5f8a3c",
           HERB_DK="#3e6a2a", LINEN="#ece6d4", TWINE="#a08458", CLOAK="#eeece6")


def med_cross(sc, c, n, up=(0, 0, 1), size=0.7, follow=False):
    """The healer's sign in place of the host's crescent: a raised dark-magenta cross, probed onto the surface.
    follow: lay each arm in short pieces probed onto a curved surface (a cloak's back), so no end lifts off or sinks
    in; c is then a point well out in front of the surface along n."""
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    side = np.cross(up, n)
    if follow:
        c = np.asarray(c, float)
        with sc.detail(0.06):
            for ax in (side, up):
                pts = []
                for t in np.linspace(-size, size, 9):
                    q = sc.surface(c + ax * t, -n, reach=8.0)
                    if q is not None:
                        pts.append(q)
                for a, b in zip(pts, pts[1:]):
                    tg = unit(b - a)
                    nn = unit(n - tg * np.dot(n, tg))
                    sc.box((a + b) / 2 + nn * 0.06, (size * 0.3, np.linalg.norm(b - a) / 2 + 0.06, 0.09), 0.03,
                           MED["CROSS"], axes=(unit(np.cross(nn, tg)), tg), k=0.02, sharp=1.0)
        return
    q = sc.surface(np.asarray(c, float) + n * 1.2, -n, reach=3.5)
    if q is None:
        return
    with sc.detail(0.06):
        sc.box(q + n * 0.05, (size, size * 0.3, 0.07), 0.03, MED["CROSS"], axes=(side, up), k=0.02, sharp=1.0)
        sc.box(q + n * 0.05, (size * 0.3, size, 0.07), 0.03, MED["CROSS"], axes=(side, up), k=0.02, sharp=1.0)


def tincture(sc, g, d):
    """A corked brown-glass tincture bottle with a linen label (no magic in it)."""
    d = unit(d)
    sc.capsule(g - d * 0.55, g + d * 0.75, 0.4, 0.36, MED["AMBER"], k=0.06)
    sc.capsule(g + d * 0.8, g + d * 1.25, 0.18, 0.16, MED["AMBER"], k=0.05)   # neck
    sc.cylinder(g + d * 1.4, d, 0.2, 0.2, 0.05, MED["CORK"], k=0.03)
    sc.cylinder(g + d * 0.05, d, 0.43, 0.38, 0.03, MED["LINEN"], k=0.02)       # label band


def herb_sprig(sc, a, d, n=5, size=0.45, colour=None, seed=0):
    """A sprig of a healing herb: a thin stalk with paired leaves."""
    d = unit(d)
    rng = np.random.default_rng(seed)
    colour = colour or MED["HERB"]
    tip = a + d * size * (n + 1) * 0.55
    sc.capsule(a, tip, 0.1, 0.1, MED["HERB_DK"], k=0.03)
    u_, v_ = perp_frame(d)
    for i in range(n):
        p = a + d * size * (i + 1) * 0.55
        for s in (-1, 1):
            o = unit(d * 0.6 + (u_ * np.cos(i * 1.9) + v_ * np.sin(i * 1.9)) * s + rng.normal(0, 0.1, 3))
            sc.ellipsoid(p + o * size * 0.45, (size * 0.18, size * 0.48, 0.09), colour,
                         axes=(unit(np.cross(o, d)) if np.linalg.norm(np.cross(o, d)) > 1e-3 else u_, o), k=0.03)
    sc.ellipsoid(tip, (size * 0.2, size * 0.2, size * 0.4), colour, axes=(u_, v_), k=0.03)


def elf_medic(sc):
    """Field surgeon of the host, kneeling at her work with no magic about her: one fist cradling a stone mortar
    at her knee, the pestle standing in a green poultice of herbs, the other holding up a corked brown tincture bottle to the light; at her
    knee a linen roll laid open with a scalpel, forceps and a rolled bandage, bundles of dried herbs tied in twine
    and stoppered bottles beside it; herbs spilling from the satchel. The host's crescent is replaced by the
    healer's dark-magenta cross on her breastplate and tabard, and on her satchel and armbands; over the host's
    green cloak a white cloaklet covers her shoulders and upper back, the cross large across it."""
    f = elf(sc, 11, KNEEL, drop=KNEEL_DROP, lean=0.32, twist=0.3, head_turn=-0.3, head_tilt=0.4, female=True,
            buckle=False)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.3, -3.0, 2.2)), (0, -0.2, 1), (1, 0, 0), "grip",
               pole=(-1, 0.4, -0.6))
    tincture(sc, f.J["gripR"], unit(f.J["gripaxisR"]) if f.J["gripaxisR"][2] > 0 else -unit(f.J["gripaxisR"]))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.6, -3.6, -4.4)), rot(f, (0, -1, 0)), rot(f, (-1, 0, 0)), "grip",
               pole=(1, 0.3, -0.4))
    finish(sc, f, 11, head=None, cloak_=False, tab=False, arm_kw=dict(emblem=False))
    bare_head(sc, f, 11, circlet=False)
    fw = rot(f, (0, -1, 0))
    med_cross(sc, f.t(0, -1.6, 21.6), fw, size=0.62)
    tp = tabard(sc, f, emblem=False)
    if len(tp) > 5:
        med_cross(sc, tp[4], fw, size=0.55)
    cloak(sc, f, z0=3.4, r0=4.4)   # the host's green cloak, and over it the healer's white cloaklet
    W = MED["CLOAK"]
    mantle(sc, f, W, thick=0.6, k=0.3)  # over the shoulders, burying the cloak's own mantle
    top = f.t(0, 0.45, 23.6)  # the cloak's cone (characters2.cape), widened: so the cloaklet keeps clear of it
    bot = np.array([0.0, 0.5 + max(0.0, f.lean) * 1.5, 3.4])
    hz = f.t(0, 0, 18.0)[2]  # the cloaklet's hem, at the small of the back
    th = (hz - 3.4) / (top[2] - 3.4)
    hc = bot + (top - bot) * th  # the cloak's axis there
    dr = 1.15
    r_hem = 2.9 + 1.5 * (1 - th) ** 1.35 + dr
    sc.cone(hc[0], hc[1], hz, top[2], r_hem, 2.9 + dr, W, folds=6, famp=0.3, shell=0.2, expo=1.0, squash=1.6,
            lean=(top[0] - hc[0], top[1] - hc[1]), clip=((0, -1, 0), (0, -0.35, 0)), clipk=0.2, k=0.15)
    bk = rot(f, (0, 1, 0))
    med_cross(sc, f.t(0, 5.5, 21.0), bk, size=1.1, follow=True)  # the magenta cross large across its back
    g = f.J["gripL"]
    # the stone mortar cradled in her left fist at her knee, the pestle standing in a green poultice of herbs
    mc = g + rot(f, (-0.95, 0, 0)) - np.array([0, 0, 0.75])
    sc.cylinder(mc + (0, 0, 0.55), (0, 0, 1), 0.95, 0.6, 0.25, MED["STONE"], k=0.1)
    sc.torus(mc + (0, 0, 1.15), (0, 0, 1), 0.85, 0.15, colour=MED["STONE_DK"], k=0.05)
    sc.sphere(mc + (0, 0, 1.45), 0.68, None, op="s", k=0.1)
    sc.ellipsoid(mc + (0, 0, 0.95), (0.62, 0.62, 0.16), MED["HERB_DK"], k=0.05, noise=(0.04, 6, 0))  # poultice
    pd = unit(rot(f, (-0.35, -0.25, 1)))
    sc.capsule(mc + (0, 0, 0.9), mc + (0, 0, 0.9) + pd * 2.4, 0.3, 0.2, MED["STONE_DK"], k=0.04)  # pestle
    for j in range(3):  # leaves still to go in
        a = 0.8 + j * 2.1
        herb_sprig(sc, mc + (0.55 * np.cos(a), 0.55 * np.sin(a), 1.15), (np.cos(a), np.sin(a), 0.7), n=3,
                   size=0.4, seed=50 + j)
    with sc.part("base"):
        # the linen instrument roll laid open by her right knee
        kn = f.J["kneeR"]
        rc = np.array([kn[0] - 2.8, kn[1] - 2.6, 3.05])
        ra = unit(rot(f, (1, -0.25, 0)) * (1, 1, 0))
        rb = unit(np.cross((0, 0, 1), ra))
        sc.box(rc, (2.1, 1.25, 0.06), 0.05, MED["LINEN"], axes=(ra, rb), k=0.05)
        sc.capsule(rc + ra * 2.1 - rb * 1.2, rc + ra * 2.1 + rb * 1.2, 0.3, None, MED["LINEN"], k=0.05)  # rolled end
        for i, t in enumerate((-1.3, -0.6, 0.1)):  # scalpel, forceps, probe in their loops
            a0 = rc + ra * t - rb * 0.95 + (0, 0, 0.12)
            sc.capsule(a0, a0 + rb * 1.9, 0.1, 0.07, E["SILVER"], k=0.02)
            if i == 1:
                sc.capsule(a0 + ra * 0.15, a0 + rb * 1.9, 0.08, 0.06, E["SILVER"], k=0.02)
            sc.capsule(a0 + rb * 0.7 - ra * 0.18, a0 + rb * 0.7 + ra * 0.18, 0.08, None, MED["LINEN"], k=0.02)
        bc = rc + ra * 0.95 + (0, 0, 0.45)  # a rolled bandage, its tail unrolled across the linen
        sc.cylinder(bc, rb, 0.42, 0.45, 0.1, MED["LINEN"], k=0.05)
        sc.box(rc + ra * 0.95 - rb * 0.8 + (0, 0, 0.12), (0.38, 0.8, 0.04), 0.03, MED["LINEN"], axes=(ra, rb), k=0.04)
        for j, (dx, dy) in enumerate(((-2.8, 1.8), (-3.2, 0.6))):  # stoppered bottles of remedies
            p = rc + ra * dx * 0.5 + rb * dy
            col = (MED["AMBER"], "#3f5a3a")[j]
            sc.capsule(p + (0, 0, 0.0), p + (0, 0, 1.0 + 0.3 * j), 0.42, 0.4, col, k=0.06)
            sc.capsule(p + (0, 0, 1.1 + 0.3 * j), p + (0, 0, 1.5 + 0.3 * j), 0.17, None, col, k=0.04)
            sc.cylinder(p + (0, 0, 1.65 + 0.3 * j), (0, 0, 1), 0.2, 0.18, 0.05, MED["CORK"], k=0.03)
        hb = rc - ra * 2.8 - rb * 0.6 + (0, 0, 0.3)  # a bundle of dried herbs tied in twine
        hd = unit(rb + ra * 0.3)
        for j in range(4):
            o = (ra * (j - 1.5) * 0.18) + (0, 0, 0.05 * j)
            herb_sprig(sc, hb - hd * 0.9 + o, hd + ra * (j - 1.5) * 0.12, n=4, size=0.42, colour=MED["HERB_DK"],
                       seed=60 + j)
        sc.torus(hb, hd, 0.32, 0.09, colour=MED["TWINE"], k=0.03)
    sat = f.J["hipR"] + rot(f, (-1.7, 0.2, -0.8))
    sc.box(sat, (0.8, 1.5, 1.2), 0.3, E["IVORY_DK"], k=0.12)
    sc.box(sat + rot(f, (-0.05, 0, 1.15)), (0.9, 1.6, 0.18), 0.12, E["IVORY"], k=0.06)
    sc.capsule(sat + (0, 0, 1.0), f.J["shoulderL"] + rot(f, (-0.4, -0.6, 0.6)), 0.14, None, E["LEATHER"], k=0.05)
    cross_patch(sc, sat + rot(f, (-0.85, 0, 0.1)), rot(f, (-1, 0, 0)), size=0.75, cross=MED["CROSS"])
    for j in range(3):  # herbs spilling out under the satchel flap
        herb_sprig(sc, sat + rot(f, (-0.2 + 0.3 * j, -0.6 + 0.5 * j, 0.9)), rot(f, (-0.3, -0.2 + 0.2 * j, 1)), n=3,
                   size=0.4, seed=70 + j)
    for sd in (R, L):
        el, sh = f.J["elbow" + sd], f.J["shoulder" + sd]
        a = unit(el - sh)
        p = sh + (el - sh) * 0.7
        sc.torus(p, a, 1.02, 0.24, colour=E["IVORY"], k=0.05)
        cross_patch(sc, p, unit(mr._perp(a, (sgn(sd), -0.3, 0))), up=-a, size=0.4, cross=MED["CROSS"])
    return f


def elf_radio(sc):
    """Signaller on the move: a speaking-stone on a silver back frame, a big moonstone in a crescent cradle and a
    tall slender aerial; ivory horn handset at the ear, carbine low in the other hand."""
    f = elf(sc, 12, STRIDE, drop=0.9, lean=0.08, twist=0.25, head_turn=-0.2, head_tilt=-0.05, build="avg")
    hc = f.J["head"]
    hx = unit(f.hp(1, 0, 0) - hc)
    ear, mouth = f.hp(1.7, -0.35, -0.45), f.hp(1.0, -1.35, -1.4)
    hs_ = unit(ear - mouth)
    mr.grip_on(f, L, (ear + mouth) / 2 + hx * 0.5, hs_, -hx, pole=(1, -0.5, -1))
    P0, d, u = mr.hip_ready(f, pitch=-0.25)
    place_hand(f, R, P0 + _grip(d, u), d, np.cross(-_grip(d, u) / 0.85, d), pole=(-1, 0.4, -0.6))
    long_rifle(sc, P0, d, u, length=6.0)
    finish(sc, f, 12, cloak_=False)
    sc.capsule(mouth + hx * 0.4, ear + hx * 0.4, 0.26, 0.36, E["IVORY"], k=0.05)   # horn handset
    sc.sphere(mouth + hx * 0.4, 0.3, E["IVORY"], k=0.05)
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    b = f.t(0, 2.9, 20.6)
    for x in (-1.3, 1.3):  # silver frame rails
        sc.capsule(f.t(x, 1.9, 24.0), f.t(x * 1.1, 2.2, 16.5), 0.16, None, E["SILVER"], k=0.05)
    sc.box(b, (1.5, 0.8, 2.1), 0.35, E["NIGHT_DK"], axes=(X, Y), k=0.2)
    sc.box(b + Y * 0.82, (1.1, 0.06, 1.5), 0.05, E["SILVER_DK"], axes=(X, Y), k=0.03)
    cr = b + Y * 0.9 + np.array([0, 0, 2.6])
    pts = [cr + X * 1.3 * np.sin(a) - np.array([0, 0, 1.2 * np.cos(a)]) + Y * 0.1 for a in np.linspace(-1.9, 1.9, 9)]
    sc.chain(pts, [0.08, 0.14, 0.18, 0.2, 0.2, 0.2, 0.18, 0.14, 0.08], E["SILVER"], k=0.05)   # crescent cradle
    sc.capsule(cr - np.array([0, 0, 1.2]) + Y * 0.1, b + np.array([0, 0, 1.9]), 0.2, None, E["SILVER"], k=0.05)
    sc.octa(cr - np.array([0, 0, 0.25]), 0.85, 1.4, E["MOON"], k=0.05, mat="glow")
    m0 = b - X * 1.2 + np.array([0, 0, 2.0])
    mast = [m0 + np.array([0, 0.4 * t * t, 13.0 * t]) for t in np.linspace(0, 1, 6)]
    sc.chain(mast, [0.15, 0.13, 0.12, 0.11, 0.1, 0.1], E["SILVER"], k=0.03)
    for p in mast[2:5]:
        sc.torus(p, (0, 0, 1), 0.28, 0.08, colour=E["GOLD"], k=0.02)
    crescent(sc, mast[-1] + np.array([0, 0, 0.5]), Y * -1, size=0.55, colour=E["SILVER"], probe=False)
    # the handset cord: hangs from the handset, falls outside the raised forearm, passes under the arm and round
    # the left flank to the pack, kept clear of the cloth all the way (pushed out of anything it would cut through)
    hs0 = mouth + hx * 0.4
    route = [hs0, hs0 + np.array([0.3, -0.3, -1.0]), f.t(3.0, -1.4, 21.0), f.t(2.9, -0.4, 18.6), f.t(2.8, 1.2, 18.4),
             b + X * 1.6 - Y * 0.2 - np.array([0, 0, 1.0]), b + X * 1.3 - np.array([0, 0, 1.0])]
    cord = clear_path(sc, route, clear=0.24, anchor=1)
    sc.chain(cord, [0.12] * len(cord), E["NIGHT_DK"], k=0.04)
    return f


def clear_path(sc, pts, clear=0.3, seg=0.3, iters=8, anchor=1):
    """Resample a polyline and push every point out of the scene built so far until it sits `clear` mm off the
    surface (cords, straps and wires that must wrap round a body instead of passing through it). The first and
    last `anchor` points stay put (they sit in the things the cord plugs into)."""
    from sdf import eval_list
    P = sc.table
    pts = [np.asarray(p, float) for p in pts]
    dense = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / seg)))
        dense += [a + (b - a) * t for t in np.linspace(0, 1, n + 1)[1:]]
    q = np.array(dense)
    free = np.ones(len(q), bool)
    free[:anchor], free[len(q) - anchor:] = False, False
    e = 0.04

    def push(q):
        d = eval_list(P, q.astype(np.float32))
        g = np.stack([eval_list(P, (q + o).astype(np.float32)) - eval_list(P, (q - o).astype(np.float32))
                      for o in np.eye(3) * e], 1)
        g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
        return q + g * (np.clip(clear - d, 0, None) * free)[:, None]

    for _ in range(iters):
        q = push(push(q))
        q[1:-1] = np.where(free[1:-1, None], q[1:-1] * 0.5 + (q[:-2] + q[2:]) * 0.25, q[1:-1])
    for _ in range(3):
        q = push(q)
    return list(q)


def war_axe(sc, g, h, b, L=10.5, below=1.4):
    """Great axe: a long carved haft along h from below the fist at g; a broad crescent blade toward b near the
    top, a back spike and a leaf-blade point."""
    h, b = unit(h), unit(b)
    b = unit(b - h * np.dot(b, h))
    s = np.cross(h, b)
    sc.capsule(g - h * below, g + h * L, 0.27, 0.24, E["WOOD_DK"], k=0.04, noise=(0.02, 8, 1))
    for t in (0.0, L * 0.45, L - 2.6):
        sc.torus(g + h * t, h, 0.28, 0.08, colour=E["GOLD"], k=0.02)
    sc.ellipsoid(g - h * (below + 0.2), (0.32, 0.32, 0.4), E["SILVER"], axes=(b, s), k=0.04)
    c = g + h * (L - 1.4)
    sc.box(c + b * 0.55, (0.55, 0.9, 0.16), 0.08, E["SILVER"], axes=(b, h), k=0.06)          # neck
    arc = [c + b * (1.0 + 1.25 * np.cos(a)) + h * (2.3 * np.sin(a)) for a in np.linspace(-1.35, 1.35, 9)]
    for i in range(len(arc) - 1):
        p, q = arc[i], arc[i + 1]
        m = (p + q) / 2
        w = 0.62 * np.cos(np.linspace(-1.35, 1.35, 9)[i] * 0.85) + 0.12
        tg = unit(q - p)
        inn = unit(np.cross(s, tg))
        if np.dot(inn, b) > 0:
            inn = -inn
        sc.box(m + inn * w * 0.6, (w, np.linalg.norm(q - p) / 2 + 0.08, 0.1), 0.04, E["STEEL"], axes=(inn, tg),
               k=0.05, sharp=1.0, mat="metal")
    sc.chain(arc, [0.08] * len(arc), E["SILVER"], k=0.03)                                        # bright edge
    sc.capsule(c - b * 0.2, c - b * 1.5 + h * 0.4, 0.26, 0.05, E["SILVER"], k=0.04)               # back spike
    sc.ellipsoid(g + h * (L + 0.9), (0.3, 1.1, 0.08), E["STEEL"], axes=(b, h), k=0.04)            # top point


def war_paint(sc, f, colour=None):
    colour = colour or E["NIGHT_LT"]
    fw, hx, hn = head_axes(f)
    with sc.detail(0.08):
        for x in np.arange(-1.2, 1.21, 0.1):  # a band across the eyes
            for z in (0.02, -0.12, 0.16):
                q = sc.surface(f.hp(x, -4, z), -fw, reach=5)
                if q is not None and abs(x) > 0.25:
                    sc.point(q, colour, mat="matte")


def elf_axe(sc):
    """Berserker: helm lost, silver hair loose and wild, war-painted and screaming, leaping into a lunge with a
    great crescent axe swung high overhead in both hands."""
    seed = 13
    f = elf(sc, seed, LUNGE, drop=1.9, lean=0.15, twist=-0.4, head_turn=0.25, head_tilt=-0.25, build="muscular")
    h = unit(rot(f, (0.15, 0.55, 0.82)))
    g1 = f.J["head"] + rot(f, (-0.6, -1.9, 1.6))
    mr.grip_on(f, R, g1, h, rot(f, (-1, 0, 0)), pole=rot(f, (-1, 0.2, -0.4)))
    mr.grip_on(f, L, g1 + h * 1.25, h, rot(f, (1, 0, 0)), pole=rot(f, (1, 0.2, -0.4)))
    war_axe(sc, f.J["gripR"], h, rot(f, (0, -1, 0.3)), L=10.0)
    finish(sc, f, seed, head=None, cloak_="short", arm_kw=dict(scale=False))
    f.head()
    hair = "#e8e4da"
    f.brows(hair, 0.9)
    f.hair("short", hair)
    hp = f.hp
    for i, (x, z) in enumerate(((-1.2, 0.6), (-0.6, 1.3), (0.2, 1.5), (0.9, 1.0), (1.3, 0.3), (0.0, 0.6))):
        a = hp(x * 0.8, 0.9, z)
        sc.chain([a, hp(x * 1.3, 2.4, z - 0.6), hp(x * 1.7, 3.6, z - 2.4), hp(x * 1.9, 3.9 + 0.3 * (i % 2), z - 4.4)],
                 [0.45, 0.4, 0.3, 0.1], hair, k=0.25, noise=(0.05, 9, 1), sharp=0.97)  # wild locks streaming back
    fw, hx, hn = head_axes(f)
    with sc.dense(2.0):
        for s_ in (-1, 1):
            sc.capsule(hp(s_ * 0.15, -1.62, 0.36), hp(s_ * 0.95, -1.4, 0.62), 0.14, 0.1, hair, sharp=0.97, k=0.08)
        sc.ellipsoid(hp(0, -1.7, -1.15), (0.45, 0.42, 0.5), None, axes=(hx, fw), op="s", k=0.05)
        sc.ellipsoid(hp(0, -1.2, -1.15), (0.42, 0.28, 0.45), "#2a0c0e", axes=(hx, fw), sharp=0.97, k=0.03)
        sc.box(hp(0, -1.38, -0.8), (0.3, 0.08, 0.05), 0.03, "#e8e0cc", axes=(hx, fw), sharp=0.97, k=0.02)
    with sc.detail(0.07):
        for x in np.arange(-1.15, 1.16, 0.1):  # forest-green war band across the eyes
            for z in (-0.12, 0.0, 0.12, 0.24):
                q = sc.surface(hp(x, -4, z), -fw, reach=5)
                if q is not None:
                    sc.point(q, E["NIGHT_LT"], mat="matte")
    return f


def elf_cursed_blade(sc):
    """Recoiling in horror from her own sword arm: she holds the cursed arm out stiff in front of her, staring
    down at it aghast, mouth open, her other hand flown up before her mouth, weight thrown onto the back foot.
    The living blade has grown into her bloodstream: black veins burst the silver vambrace and run as blood
    tendrils into the fleshy hilt; the blade wavy and blood-red, toothed and bone-spined, an eye at its root,
    dripping onto the base."""
    seed = 14
    RECOIL = (((-1.7, -2.6, 10.2), (-2.0, -3.6, 4.1), (-0.35, -1, 0)), ((1.8, 1.4, 9.9), (2.3, 3.4, 4.1), (0.3, -1, 0.15)))
    f = elf(sc, seed, RECOIL, drop=0.7, lean=-0.16, twist=0.25, head_turn=-0.55, head_tilt=0.3, female=True, hem=9.0)
    h = unit((-0.3, -0.55, -0.78))  # the blade hangs from the outstretched fist, forward and down
    gp = f.J["shoulderR"] + np.array([-0.9, -6.0, 0.7])
    mr.grip_on(f, R, gp, h, (1, -0.1, -0.2), pole=(-0.6, 0.3, -1))
    g = f.J["gripR"]
    gc, s_ = mr.cursed_blade(sc, g, h, (0.15, 0.1, -1), L=7.0)
    hp = f.hp
    place_hand(f, L, hp(0.75, -2.55, -1.35), unit(hp(-0.25, -0.2, 1) - hp(0, 0, 0)), unit(hp(0, 1, 0.1) - hp(0, 0, 0)),
               "open", pole=(1, -0.2, -1))
    sleeves(sc, f)
    armour(sc, f, vambraces=False)
    vambrace(sc, f, L)
    tabard(sc, f)
    bare_head(sc, f, seed, style="ponytail", hair=HAIRS[1])
    fw, hx, hn = head_axes(f)
    with sc.dense(2.0):  # aghast: the mouth dropped open
        sc.ellipsoid(hp(0, -1.7, -1.12), (0.3, 0.3, 0.36), None, axes=(hx, fw), op="s", k=0.05)
        sc.ellipsoid(hp(0, -1.38, -1.12), (0.28, 0.22, 0.32), "#3a1210", axes=(hx, fw), k=0.04)
        for s in (-1, 1):  # brows flung up and pinched together
            sc.capsule(hp(s * 0.18, -1.6, 0.66), hp(s * 0.9, -1.4, 0.55), 0.12, 0.09, HAIRS[1], sharp=0.97, k=0.06)
    el, wr = f.J["elbowR"], f.J["wristR"]
    ends = []
    for k_, a0 in enumerate((-0.7, 0.0, 0.7)):
        path = [(t, a0 + 0.25 * np.sin(t * 9 + k_)) for t in np.linspace(-0.05, 0.75, 7)]
        q = mr.on_limb(sc, el, wr, path, mr.CURSE_DK, [0.16, 0.16, 0.15, 0.15, 0.15, 0.14, 0.14], sink=0.05)
        if q:
            ends.append(q[-1])
    mr.on_head(sc, f, [(-0.95, -0.2, -1.6), (-1.15, -0.6, -1.1), (-1.25, -0.9, -0.6), (-1.2, -1.1, -0.2)],
               mr.CURSE_DK, (0.12, 0.11, 0.1, 0.1), sink=0.04)
    a = unit(wr - el)
    Lf = np.linalg.norm(wr - el)
    top = unit(np.array([0, 0, 1.0]) - a * a[2])
    sc.capsule(el + a * 0.15, el + a * Lf * 0.3, 0.8, 0.76, E["SILVER"], shell=0.12, k=0.05, sharp=0.95)
    sc.capsule(el + a * Lf * 0.3, wr - a * Lf * 0.22, 0.76, 0.66, E["SILVER"], shell=0.12, k=0.05, sharp=0.95,
               clip=(top, el + a * Lf * 0.5 - top * 0.1))
    sc.capsule(wr - a * Lf * 0.22, wr - a * 0.1, 0.66, 0.6, E["SILVER"], shell=0.12, k=0.05, sharp=0.95)
    side = np.cross(a, top)
    for t, e in ((0.38, 1), (0.55, -1), (0.66, 1)):  # shards peeled out of the split
        p = el + a * Lf * t + side * e * 0.68
        d = unit(side * e + top * 0.8)
        sc.box(p + d * 0.25, (0.08, 0.28, 0.2), 0.03, E["SILVER_DK"], axes=(np.cross(a, d), d), k=0.03)
    for i, q in enumerate(ends):
        tgt = (g - h * 0.6, gc - unit(np.cross(h, s_)) * 0.4, gc + s_ * 0.2)[i % 3]
        mid = (q + tgt) / 2 + top * 0.9 + side * (i - 1) * 0.3
        sc.chain([q, mid, tgt], [0.17, 0.16, 0.15], mr.CURSE, k=0.05, mat="gloss")
    low = np.array([0, 0, -1.0])
    edge = np.array([0.15, 0.1, -1.0])
    for t in (1.6, 3.2, 4.8, 6.0):
        bb = unit(edge - h * np.dot(edge, h))
        e = bb if bb[2] < 0 else -bb
        p = g + h * t + e * (0.78 - 0.06 * t) + bb * 0.14 * np.sin(t * 2.1)
        sc.chain([p, p + low * 0.45, p + low * 0.85], [0.15, 0.12, 0.15], mr.CURSE, k=0.05, mat="gloss")
    with sc.part("base"):
        rng = np.random.default_rng(seed)
        under = g + h * 4.5
        for i in range(9):  # blood pooled on the turf under the dripping blade
            x, y = under[0] + rng.uniform(-1.8, 1.8), under[1] + rng.uniform(-2.2, 2.2)
            if x * x + y * y > 9.6 ** 2:
                continue
            r = rng.uniform(0.3, 0.8)
            sc.ellipsoid((x, y, 3.15), (r, r * rng.uniform(0.5, 1.0), 0.1), mr.CURSE, k=0.05, mat="gloss")
    cloak(sc, f, z0=6.0, r0=4.6)
    return f


def dropped_helm(sc, c, yaw=0.7):
    """An empty elf helm lying on its side on the base (figure part: it stands up into the profile)."""
    with sc.part("figure"):
        c = np.asarray(c, float)
        ax = np.array([np.cos(yaw), np.sin(yaw), 0.0])
        up = unit(np.array([0, 0, 1.0]) * 0.3 + np.cross((0, 0, 1), ax))
        sc.ellipsoid(c, (1.7, 1.9, 1.8), E["SILVER"], axes=(ax, np.cross(up, ax)), shell=0.18, k=0.12, sharp=0.95,
                     clip=(-up, c - up * 0.3))
        sc.capsule(c + up * 1.6 - ax * 1.2, c + up * 1.4 + ax * 2.4, 0.22, 0.1, E["SILVER"], k=0.08)


def elf_psycho(sc):
    """A seer lifted off her feet by the power: hanging in the air on a flight stand, toes pointed down, head
    thrown back with blazing white eyes, arms flung wide; electric blue-white wisps pour from her eyes and palms
    and coil up from the ground to her feet; her helm lies where it fell, her hair stands out on end at every angle, crackling with static."""
    seed = 15
    FLOAT = (((-1.5, -0.9, 12.0), (-1.6, 0.6, 7.0), (0, 0, 0)), ((1.6, -1.8, 12.4), (1.8, -1.0, 7.6), (0, 0, 0)))
    f = elf(sc, seed, FLOAT, drop=-2.4, lean=-0.22, twist=0.25, head_tilt=-0.55, female=True, lifted=(R, L),
            toes={R: (0.05, -0.35, -1), L: (-0.05, -0.45, -1)}, hem=8.5)
    sc.material("glow", *WISPS)
    shL, shR = f.J["shoulderL"], f.J["shoulderR"]
    place_hand(f, R, shR + rot(f, (-5.0, -1.6, 2.6)), rot(f, (-0.8, -0.2, 0.6)), rot(f, (0, -1, 0.3)), "open",
               pole=(-0.5, 0.5, -1))
    place_hand(f, L, shL + rot(f, (4.8, -2.4, 3.4)), rot(f, (0.7, -0.3, 0.7)), rot(f, (0, -1, 0.3)), "open",
               pole=(0.5, 0.5, -1))
    finish(sc, f, seed, head=None, cloak_=False, arm_kw=dict(pauldrons=False))
    flight_stand(sc, f.J["pelvis"] + np.array([0, 0.3, 0.0]), foot=(0.0, 0.6))
    hp, hc = f.hp, f.J["head"]
    f.head()
    hair = HAIRS[2]
    f.brows(hair, 0.7)
    f.hair("short", hair)
    fw, hx, hn = head_axes(f)
    rng = np.random.default_rng(seed)
    # hair charged with static: every lock stands straight out from the scalp, splaying at all angles like a hand
    # on a plasma globe (Fibonacci directions over the cap, the face left clear), each with a little crackle-kink
    hc0 = np.array([0, 0.28, 0.4])
    hr = np.array([1.58, 1.82, 1.82])
    gold_a = np.pi * (3 - np.sqrt(5))
    NH = 170  # a dense shock: about 90 locks (3.6x the old 25) once the face and nape are left clear
    with sc.detail(0.1):
        for i in range(NH):
            z = 1 - 2 * (i + 0.5) / NH
            r = np.sqrt(max(0.0, 1 - z * z))
            dl = np.array([r * np.cos(gold_a * i), r * np.sin(gold_a * i), z])
            if dl[2] < -0.45 or (dl[1] < -0.35 and dl[2] < 0.5):  # under the cap line, or over the face
                continue
            dl = unit(dl + rng.normal(0, 0.14, 3))
            root = hc0 + dl * hr * rng.uniform(0.8, 0.86)
            ln = rng.uniform(1.6, 3.6)
            side = unit(np.cross(dl, rng.normal(0, 1, 3)))
            pts = [root, root + dl * ln * 0.35 + side * 0.18, root + dl * ln * 0.7 - side * 0.14, root + dl * ln]
            sc.chain([hp(*p) for p in pts], [0.27, 0.19, 0.14, 0.1], hair, k=0.08, noise=(0.02, 10, 1),
                     sharp=0.97)
    eyes = []
    with sc.dense(2.0):
        for s_ in (-1, 1):
            e = hp(s_ * 0.52, -1.5, 0.0)
            sc.ellipsoid(e, (0.27, 0.14, 0.17), WISPS[3], axes=(hx, fw), k=0.03, mat="glow")
            eyes.append(e)
        mouth_open(sc, f, 0.3, 0.3)
    for i, e in enumerate(eyes):  # light streaming from the eyes, pouring up high over her head
        for j in range(4):
            dd = unit(fw * (0.8 - 0.18 * j) + hn * (0.6 + 0.55 * j) + hx * (i - 0.5) * (0.8 - 0.15 * j))
            wisp(sc, e, e + dd * (2.8 + 1.3 * j), WISPS[(i + j * 2) % 5], seed=60 + i * 4 + j, curl=0.45 + 0.1 * j,
                 r0=0.2, r1=0.11)
    brow = hp(0, -1.45, 0.55)                  # and a thick plume boiling straight up off the brow
    for j in range(3):
        dd = unit(hn * 1.0 + fw * (0.35 - 0.2 * j) + hx * (j - 1) * 0.35)
        wisp(sc, brow, brow + dd * (5.0 + 1.0 * j), WISPS[(j + 1) % 5], seed=90 + j, curl=0.6, r0=0.24, r1=0.12)
    sc.torus(hp(0, 0.1, 0.78), unit(hp(0, 0.05, 1) - hc), 1.6, 0.1, Rv=1.8, colour=E["SILVER"], k=0.04)  # circlet
    for sd in (R, L):  # wisps pouring from the palms
        g = f.J["grip" + sd]
        o = unit(g - f.J["wrist" + sd])
        for j in range(4):
            dd = unit(o + rng.normal(0, 0.45, 3) + np.array([0, 0, 0.3]))
            wisp(sc, g, g + dd * rng.uniform(2.2, 3.4), WISPS[(j + (sd == L)) % 5], seed=70 + j + 5 * (sd == L),
                 curl=0.6, r0=0.17, r1=0.1)
    for sd in (R, L):  # power coiling up from the ground into the feet
        an = f.J["ankle" + sd]
        tip = an + unit(f.J["foot" + sd] if False else np.array([0, -0.4, -1.0])) * 1.2
        for j in range(2):
            a0 = np.array([an[0] + (j - 0.5) * 1.6, an[1] + 0.8 * (j - 0.5), 3.1])
            wisp(sc, a0, tip, WISPS[(j * 2 + (sd == L)) % 5], seed=80 + j + 3 * (sd == L), curl=0.7, r0=0.16, r1=0.12)
    dropped_helm(sc, (4.6, 4.2, 4.4), yaw=0.9)
    return f


# ---------------------------------------------------------------- the moon-priest, the harper
def elf_chaplain(sc):
    """Moon-priest in an ivory robe and forest-green stole, raising a tall staff crowned with a silver crescent that
    cradles a glowing gold sunstone; the other hand lifted in blessing, gold holy light about the palm."""
    seed = 16
    f = elf(sc, seed, POISED, drop=0.4, lean=-0.05, twist=0.15, head_turn=-0.1, head_tilt=-0.12, build="avg",
            robe=E["IVORY"], split=False, hem=3.3)
    sc.material("glow", E["MOON"], E["MOON_LT"], HOLY, HOLY_LT)
    gs = f.J["shoulderL"] + rot(f, (1.6, -2.4, 0.4))
    mr.grip_on(f, L, gs, (0.04, -0.06, 1), rot(f, (-1, 0, 0)), pole=(1, 0.3, -1))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.8, -3.4, 4.2)), (0, -0.1, 1), (0, -1, 0.1), "open",
               pole=(-1, 0.3, -0.6))
    sleeves(sc, f, colour=E["IVORY"], to=0.85)
    for sd in (R, L):
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        e = el + (wr - el) * 0.85
        sc.torus(e, wr - el, 0.75, 0.16, colour=E["GOLD"], k=0.05)
    armour(sc, f, scale=False, vambraces=False, emblem=False)
    fw = rot(f, (0, -1, 0))
    for x in (-1.0, 1.0):  # the stole
        pts = ribbon(sc, f, [(x * 1.1, 23.6), (x * 1.0, 21.0), (x * 0.95, 18.0), (x * 0.95, 15.0), (x * 0.95, 12.0),
                             (x * 0.95, 9.0), (x * 0.95, 6.5)], 0.9, E["NIGHT"], thick=0.09)
        if len(pts) > 5:
            crescent(sc, pts[5], fw, size=0.32, star=False)
    belt(sc, f, z=17.8)
    cloak(sc, f, z0=4.0, r0=5.0)
    g = f.J["gripL"]
    lo, hi = np.array([g[0], g[1], 3.3]), np.array([g[0], g[1], 35.5])
    sc.capsule(lo, hi, 0.22, 0.2, E["SILVER"], k=0.04)
    for z in (g[2] + 1.0, g[2] - 1.0, 30.5):
        sc.torus(np.array([g[0], g[1], z]), (0, 0, 1), 0.27, 0.08, colour=E["GOLD"], k=0.02)
    top = hi + np.array([0, 0, 1.7])
    crescent(sc, top, (0, -1, 0), size=1.9, colour=E["SILVER"], star=False, probe=False)
    sc.capsule(hi, top + np.array([0, 0, 0.1]), 0.2, None, E["SILVER"], k=0.05)  # finial holding the sunstone
    c = f.J["gripR"] + np.array([0, -0.8, 0.7])
    with sc.tag("holy"):  # holy magic is gold: the sunstone on the staff and the blessing light in the palm
        sc.sphere(top + np.array([0, 0, 0.1]), 0.75, HOLY_LT, k=0.05, mat="glow")
        burst(sc, top + np.array([0, 0, 0.1]), (0, -1, 0), HOLY, count=10, r_in=0.75, r_out=1.6, rad=0.1, seed=22)
        sc.sphere(c, 0.5, HOLY_LT, k=0.1, sharp=0.6, mat="glow")
        sc.capsule(f.J["gripR"], c, 0.15, None, HOLY, k=0.03, mat="glow")
        star_burst(sc, c, HOLY, count=16, r_in=0.5, r_out=2.3, rad=0.13, seed=21, min_z=-0.6)
    bare_head(sc, f, seed, style="long", hair=HAIRS[0])
    return f


def harp(sc, B, up, out, n, H=8.0, Wd=3.6):
    """Crescent harp: a straight silver pillar from B up, a carved soundbox out along `out`, and a neck swept in
    a crescent from the pillar head to the soundbox; strings between neck and soundbox."""
    up, out = unit(up), unit(out)
    T = B + up * H
    K = B + out * Wd + up * 1.4
    sc.capsule(B, T, 0.22, 0.2, E["SILVER"], k=0.05)
    sc.capsule(B + up * 0.2, K, 0.55, 0.32, E["WOOD"], k=0.1)
    sc.capsule(B + up * 0.3 + n * 0.3, K + n * 0.2, 0.12, 0.08, E["GOLD"], k=0.03)
    neck = [T + (K + up * 1.4 - T) * t + unit(up + out) * 1.2 * np.sin(np.pi * t) for t in np.linspace(0, 1, 7)]
    neck[-1] = K + up * 0.2
    sc.chain(neck, [0.28, 0.3, 0.3, 0.27, 0.23, 0.2, 0.22], E["WOOD"], k=0.08)
    sc.sphere(T + up * 0.15, 0.34, E["GOLD"], k=0.04)
    crescent(sc, T + up * 0.9, n, up=up, size=0.5, colour=E["SILVER"], probe=False)
    for t in np.linspace(0.12, 0.88, 6):
        a = B + up * 0.2 + (K - B - up * 0.2) * t
        bpt = neck[0] + (neck[-1] - neck[0]) * t + unit(up + out) * 1.2 * np.sin(np.pi * t)
        sc.capsule(a + up * 0.3, bpt - up * 0.2, 0.1, None, E["IVORY"], k=0.02)
    return T, K


def elf_bard(sc):
    """Harper singing as she walks, a crescent harp held up against the left shoulder, plucking with the right."""
    seed = 17
    f = elf(sc, seed, STRIDE, drop=0.6, lean=0.0, twist=0.2, head_turn=-0.35, head_tilt=-0.15, female=True)
    up = unit(rot(f, (0.1, 0.15, 1)))
    out = unit(rot(f, (-1, -0.25, 0.0)))
    n = unit(np.cross(out, up))
    if n[1] > 0:
        n = -n
    B = f.J["hipL"] + rot(f, (0.8, -2.8, -0.6))
    T, K = harp(sc, B, up, out, n)
    mr.grip_on(f, L, B + up * 5.0, up, rot(f, (-1, 0, 0)), pole=(1, 0.2, -1))
    mid = B + up * 3.2 + out * 1.6
    place_hand(f, R, mid + n * 0.2, unit(-out * 0.5 + up * 0.2 - n * 0.3), -n, "relaxed", pole=(-1, 0.2, -0.8))
    finish(sc, f, seed, head="bare")
    mouth_open(sc, f, 0.28, 0.24)
    return f


# ---------------------------------------------------------------- druid, martial artist, standard bearer
def elf_druid(sc):
    """A knight of the host being taken by the wood: ivy and birch bark creeping over the silver plate, moss on
    the pauldrons, roots spilling from the greaves into the ground; her spear has rooted and leafed into a living
    sapling budding leaves all the way up, green light welling in her open palm, a small owl on her shoulder. Her
    elf ears have become a stag's broad furred ears; a leaf wreath with twig antlers crowns her; a mantle of leaves
    is shingled down her cloak and its hem has gone to leaf; ferns, toadstools and blossoms spring up round her."""
    import druids as dr
    seed = 18
    f = elf(sc, seed, POISED, drop=0.5, lean=0.04, twist=-0.25, head_turn=0.3, head_tilt=0.1, female=True)
    dr.materials(sc)
    GLOW = "#b8ffa0"
    sc.material("glow", GLOW)
    gs = f.J["shoulderR"] + rot(f, (-1.6, -2.2, 0.0))
    mr.grip_on(f, R, gs, (-0.03, -0.05, 1), rot(f, (1, 0, 0)), pole=(-1, 0.3, -1))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.6, -4.6, -1.0)), rot(f, (0.1, -0.6, 0.8)), (0, 0, 1), "open",
               pole=(1, 0.3, -1))
    finish(sc, f, seed, head=None, cloak_=False)
    cloak(sc, f, z0=5.0, r0=4.8)
    rng = np.random.default_rng(seed)
    druid_head(sc, f, rng, dr)
    g = f.J["gripR"]
    lo, hi = np.array([g[0], g[1], 3.2]), np.array([g[0], g[1] + 0.2, 33.0])
    sc.capsule(lo, hi, 0.26, 0.18, "#c8c0b0", k=0.04, noise=(0.03, 7, 1))           # birch-white living shaft
    for z in np.arange(6.0, 32.0, 1.7):  # dark birch marks
        sc.box(np.array([g[0], g[1], z]) + rng.normal(0, 0.03, 3) - (0, 0.24, 0), (0.18, 0.05, 0.06), 0.03, "#3a3430",
               k=0.02)
    for i, (z, a) in enumerate(((27.0, 0.5), (29.5, 2.4), (31.2, 4.0), (33.0, 1.3))):  # branches with leaves
        d = np.array([np.cos(a), np.sin(a), 0.9])
        p0 = np.array([g[0], g[1] + 0.1, z])
        pts = [p0, p0 + d * 1.2, p0 + d * 2.4 + (0, 0, 0.3)]
        dr.vine(sc, pts, r=0.13, colour="#c8c0b0", rng=rng, size=0.8, start=1)
    sc.capsule(hi, hi + np.array([0.4, -0.2, 1.4]), 0.18, 0.08, E["SILVER"], k=0.05)   # old spearhead grown over
    for k_ in range(3):  # roots from the foot of the shaft into the ground
        a = k_ * 2.1 + 0.4
        dr.vine(sc, [lo + (0, 0, 1.2), lo + np.array([np.cos(a) * 1.0, np.sin(a) * 1.0, 0.2]),
                     lo + np.array([np.cos(a) * 2.0, np.sin(a) * 2.0, -0.1])], r=0.2, colour=dr.ROOT, rng=rng,
                leaves=dr.LEAVES, every=3, size=0.5)
    for sd in (R, L):  # ivy up the greaves and roots spreading from the boots
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        dr.wrap_vine(sc, an + (0, 0, -0.6), kn + (0, 0, 0.6), 0.95, turns=1.2, phase=rng.uniform(0, 6), rng=rng,
                     size=0.55, every=2)
        for k_ in range(2):
            a = rng.uniform(0, 2 * np.pi)
            p0 = an + np.array([0, 0, -0.4])
            sc.chain([p0, p0 + np.array([np.cos(a) * 1.5, np.sin(a) * 1.5, -0.6]),
                      np.array([an[0] + np.cos(a) * 2.6, an[1] + np.sin(a) * 2.6, 3.05])], [0.24, 0.18, 0.12], dr.ROOT,
                     k=0.06)
    spots = [(f.J["shoulder" + sd] + np.array([0, 0, 4]), (0, 0, -1)) for sd in (R, L)]
    spots += [(f.t(x, -5, z), rot(f, (0, 1, 0))) for x, z in ((-1.2, 21.5), (0.9, 20.3), (-0.6, 18.4))]
    dr.moss(sc, spots, rng, size=0.75, hang=0.8)
    ch = f.J["chest"]
    pts = []
    for t in np.linspace(0, 1, 9):  # ivy crossing the breastplate
        q = sc.surface(f.t(-1.8 + 3.4 * t, -5, 19.2 + 3.6 * t + 0.4 * np.sin(t * 7)), rot(f, (0, 1, 0)))
        if q is not None:
            pts.append(q + rot(f, (0, -0.1, 0)))
    if len(pts) > 2:
        dr.vine(sc, pts, r=0.13, rng=rng, outs=[rot(f, (0, -1, 0))] * len(pts), size=0.6)
    w = f.J["gripL"]
    c = w + np.array([0, -0.3, 1.0])
    sc.sphere(c, 0.55, GLOW, k=0.15, sharp=0.6, mat="glow")
    sc.capsule(w, c, 0.2, 0.3, GLOW, k=0.1, mat="glow")
    for i in range(5):
        d = unit(np.array([np.cos(i * 1.3), np.sin(i * 1.3) - 0.4, 1.2]))
        dr.leaf(sc, c + d * 0.5, d, np.cross(d, (0, 0, 1)) + 0.01, 0.6, dr.LEAF_LT, mat="glow")
    o = f.J["shoulderL"] + np.array([0.2, 0.2, 0.9])  # the owl
    OW, OW_LT = "#8a7a64", "#c8b89a"
    sc.material("matte", OW, OW_LT)
    sc.ellipsoid(o + (0, 0, 0.9), (0.7, 0.65, 1.0), OW, k=0.3, noise=(0.03, 10, 1))
    sc.ellipsoid(o + (0, -0.35, 0.85), (0.5, 0.35, 0.7), OW_LT, k=0.2)
    oh = o + np.array([0, -0.05, 2.1])
    sc.sphere(oh, 0.62, OW, k=0.25)
    for x in (-1, 1):
        sc.sphere(oh + (x * 0.27, -0.45, 0.05), 0.2, "#e8c040", k=0.03, mat="gloss")
        sc.sphere(oh + (x * 0.27, -0.6, 0.05), 0.09, "#141010", k=0.01)
        sc.capsule(oh + (x * 0.35, 0, 0.45), oh + (x * 0.5, 0.05, 0.95), 0.16, 0.05, OW, k=0.05)
    sc.capsule(oh + (0, -0.55, -0.05), oh + (0, -0.7, -0.3), 0.1, 0.04, "#3a3028", k=0.02)
    # the wood claiming her: leaf clusters budding all up the living spear
    for i, z in enumerate(np.arange(14.0, 27.0, 2.6)):
        a = i * 2.4 + 0.7
        d = np.array([np.cos(a), np.sin(a), 0.7])
        dr.leaf_cluster(sc, np.array([g[0], g[1] + 0.1, z]), d, rng, n=4, size=0.75, colour="#c8c0b0")
    # a mantle of overlapping leaves shingled over the shoulders and down the back of the cloak
    for j, z in enumerate(np.arange(24.6, 12.0, -1.5)):
        for a in np.linspace(0.35, np.pi - 0.35, 7 if z > 21 else 6):
            a2 = a + 0.2 * (j % 2)
            o = rot(f, (np.cos(a2), np.sin(a2) * 0.9 + 0.25, 0))
            o = unit(o * (1, 1, 0))
            q = sc.surface(f.t(0, 0.4, z) + o * 7, -o, reach=8)
            if q is None:
                continue
            col = (dr.LEAF, dr.LEAF_DK, dr.LEAF_LT, dr.LEAF, dr.AUTUMN)[(j * 3 + int(a * 5)) % 5]
            dr.leaf(sc, q + o * 0.08, unit(np.array([0, 0, -1.0]) + o * 0.25), o, 1.15 * rng.uniform(0.85, 1.15), col)
    # the cloak's hem gone to leaf and fern, trailing on the turf
    for a in np.linspace(-0.3, np.pi + 0.3, 13):
        o = rot(f, (np.cos(a), np.sin(a), 0))
        o = unit(o * (1, 1, 0))
        q = sc.surface(f.t(0, 0.6, 5.6) + o * 8, -o, reach=9)
        if q is not None:
            dr.leaf(sc, q, unit(np.array([0, 0, -1.0]) + o * 0.6), o, 1.0 * rng.uniform(0.8, 1.2),
                    dr.LEAVES[int(rng.integers(3))])
    # the ground waking where she stands: ferns, toadstools, blossoms and seedlings round her feet
    with sc.part("base"):
        druid_ground(sc, rng, dr)
    return f


def druid_ground(sc, rng, dr):
    """Ferns, toadstools, seedlings and wood blossoms springing up round the druid's feet (base part)."""
    from fae import frond
    for x, y, a in ((-5.0, -3.4, 3.9), (5.6, -1.4, 5.9), (-3.8, 5.0, 2.2), (2.6, 6.0, 1.3), (-6.4, 1.2, 2.6)):
        for j in range(3):
            aa = a + (j - 1) * 0.6
            frond(sc, np.array([x, y, 3.05]), (np.cos(aa), np.sin(aa), 0.35), (0, 0, 1), 2.0 + 0.35 * j,
                  colour=(dr.LEAF, dr.LEAF_LT, dr.LEAF_DK)[j], n=7)
    for (x, y), cap in (((4.6, -5.6), "#b8762a"), ((5.4, -4.6), "#e2d4b0"), ((-6.6, -1.0), "#b8762a")):
        dr.shroom(sc, np.array([x, y, 3.0]), (0.1, 0, 1), h=0.9, r=0.6, cap=cap)
    for i, (x, y) in enumerate(((-2.8, -6.4), (1.4, -7.0), (3.6, -6.8), (-6.6, 3.8), (7.2, 2.6), (-1.0, -7.6))):
        dr.sprout(sc, np.array([x, y, 3.05]), (0, 0, 1), 0.9, rng, size=0.6)
        bl = np.array([x + 0.6, y + 0.3, 3.05])
        sc.capsule(bl, bl + (0.1, 0, 1.1), 0.11, None, dr.LEAF_DK, k=0.04)
        for k_ in range(5):  # five-petalled wood blossom
            aa = k_ * 2 * np.pi / 5
            sc.ellipsoid(bl + (0.1 + 0.25 * np.cos(aa), 0.25 * np.sin(aa), 1.2), (0.26, 0.17, 0.11),
                         ("#f4eee0", "#e8b4c8")[i % 2], axes=((np.cos(aa), np.sin(aa), 0), (-np.sin(aa), np.cos(aa), 0)),
                         k=0.04)
        sc.sphere(bl + (0.1, 0, 1.25), 0.15, "#e8c040", k=0.03)


DEER_FUR, DEER_LT, DEER_DK = "#9a6c44", "#e8d4bc", "#3a2a1e"


def druid_head(sc, f, rng, dr):
    """The druid's head: long hair, the elf ears given way to a stag's broad furred ears (pale and cupped inside,
    dark at the tips), and a living crown: a wreath of leaves round the brow, twig antlers budding from it."""
    import fae
    hair = HAIRS[0]
    f.head(ears=False)
    f.brows(hair, 0.7)
    f.hair("long", hair, length=1.1)
    hp, hc = f.hp, f.J["head"]
    W = lambda v: hp(*v) - hc  # noqa: E731  head-local direction to world
    fw, hx, hn = head_axes(f)
    sc.material("matte", DEER_FUR, DEER_LT, DEER_DK)
    with sc.tag("deer_ears"), sc.detail(0.1):
        for s in (-1, 1):
            root = hp(s * 1.3, 0.15, 0.15)
            along = unit(W((s * 1.0, 0.25, 0.32)))
            nrm = unit(fw - along * np.dot(fw, along))
            wid = np.cross(nrm, along)
            c = root + along * 1.3
            sc.ellipsoid(c, (1.45, 0.66, 0.26), DEER_FUR, axes=(along, wid), k=0.2, sharp=0.97,
                         noise=(0.03, 10, 1))
            sc.ellipsoid(c + nrm * 0.2 - along * 0.05, (1.15, 0.46, 0.1), DEER_LT, axes=(along, wid), k=0.04,
                         sharp=0.98)
            sc.ellipsoid(c + along * 1.05, (0.42, 0.5, 0.26), DEER_DK, axes=(along, wid), k=0.12, sharp=0.97)
            sc.capsule(root - along * 0.2, root + along * 0.5, 0.42, 0.34, DEER_FUR, k=0.15)  # the ear's root
    # the wreath: a band of twined twig round the brow, leaves shingled along it
    ring_c, ring_n = hp(0, 0.1, 0.72), unit(hp(0, 0.05, 1) - hc)
    sc.torus(ring_c, ring_n, 1.62, 0.13, Rv=1.82, colour=dr.OAK, k=0.04)
    u0, v0 = hx, unit(np.cross(ring_n, hx))
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 16, endpoint=False)):
        o = u0 * np.cos(a) * 1.62 + v0 * np.sin(a) * 1.82
        p = ring_c + o
        tg = unit(np.cross(ring_n, o))
        dr.leaf(sc, p + unit(o) * 0.05, unit(tg + ring_n * 0.3), unit(o), 0.85,
                (dr.LEAF, dr.LEAF_LT, dr.LEAF_DK)[i % 3])
    # twig antlers rising from the wreath, a few leaves at their tines
    fae.antlers(sc, hp(0, 0.2, 1.4), fw, hn, size=0.55, tines=3, colour=dr.OAK, asym=0.12, spread=1.15)
    for s in (-1, 1):
        for t, up_ in ((2.3, 2.6), (2.8, 4.2)):
            p = hp(0, 0.2, 1.4) + (hx * s * t * 1.15 + hn * up_) * 0.55 * 1.06
            dr.leaf(sc, p, unit(hx * s + hn * 0.8), fw, 0.7, dr.LEAF_LT)
    return hc


def elf_martial(sc):
    """Barehanded duellist in a one-legged crane stance, knee drawn high, one palm driving forward and the other
    hand cocked up behind like a beak; the moon-blade stays in its scabbard at the hip."""
    seed = 19
    CRANE = (((-1.5, -3.4, 15.4), (-1.7, -2.4, 10.4), (0, -1, 0)), ((1.7, -0.4, 10.3), (1.9, 0.3, 4.1), (0.3, -1, 0)))
    f = elf(sc, seed, CRANE, drop=0.5, lean=-0.06, twist=0.35, head_turn=-0.3, head_tilt=0.05, lifted=R,
            toes={R: (0.05, -0.5, -1)}, hem=10.0, build="avg")
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-1.4, -5.6, 0.2)), (0, 0.05, 1), rot(f, (0, -1, 0)), "open",
               pole=(1, 0.2, -1))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.8, 2.2, 3.4)), rot(f, (0.2, -0.4, -1)), rot(f, (0, 1, 0)),
               "relaxed", pole=(-1, -0.4, -0.2))
    finish(sc, f, seed, head="bare", cloak_=False, arm_kw=dict(pauldrons=False))
    collar(sc, f)
    hip = f.J["hipL"]
    top = hip + np.array([1.3, -1.4, 0.4])
    d = unit((0.2, 0.75, -0.65))
    scabbard(sc, top, d, L=7.0)
    sc.capsule(top + d * 0.3, hip + np.array([0.6, 0.2, 1.1]), 0.14, None, E["LEATHER"], k=0.05)  # frog strap
    return f


def banner_cloth(sc, top_left, across, w, h, colour, seed=0, amp=0.3, n=14, thick=0.12, tail=0.35):
    """A swallow-tailed banner: rippling vertical strips, the middle cut up in a V."""
    rng = np.random.default_rng(seed)
    across = unit(across)
    down = np.array([0, 0, -1.0])
    nrm = unit(np.cross(across, down))
    if nrm[1] > 0:
        nrm = -nrm
    ph = rng.uniform(0, 6)

    def off(u):
        return nrm * amp * np.sin(u * w * 1.25 + ph)
    sw = w / n
    for i in range(n):
        u = (i + 0.5) / n
        hh = h * (1 - tail + tail * abs(2 * u - 1))
        c = top_left + across * (u * w) + down * (hh / 2) + off(u)
        sc.box(c, (sw / 2 + 0.1, thick, hh / 2), 0.08, colour, axes=(across, nrm), k=0.25)

    def at(u, v, lift=0.0):
        return top_left + across * (u * w) + down * (v * h) + off(u) + nrm * (thick + lift), nrm
    return at


def elf_bearer(sc):
    """Standard bearer striding on: a tall silver staff crowned with the crescent, a swallow-tailed forest-green
    banner bearing the crescent and star in silver inside an ivory border."""
    import support as sup
    seed = 20
    f = elf(sc, seed, STRIDE, drop=0.6, lean=0.04, head_turn=0.2, head_tilt=-0.1, build="avg")
    g = sup.pole_arm(f)
    place_hand(f, L, f.J["shoulderL"] + np.array([0.6, -4.8, -3.2]), (0, -1, -0.2), (-1, 0, 0), "fist",
               pole=(1, 0.3, -0.7))
    finish(sc, f, seed, plume=E["IVORY"])
    lo, hi = sup.pole(sc, g, 46.0, E["SILVER"], r=0.3)
    for z in (g[2] + 1.0, g[2] - 1.0, 12.0):
        sc.torus(np.array([g[0], g[1], z]), (0, 0, 1), 0.28, 0.08, colour=E["GOLD"], k=0.02)
    crescent(sc, hi + np.array([0, 0, 2.0]), (0, -1, 0), size=2.0, colour=E["SILVER"], probe=False)
    bar = hi + np.array([0, 0, -0.8])
    sc.capsule(bar, bar + np.array([10.4, 0, 0]), 0.2, None, E["SILVER"], k=0.04)
    for e in (bar + np.array([10.55, 0, 0]),):
        sc.octa(e, 0.34, 1.0, E["GOLD"], k=0.03)
    at = banner_cloth(sc, bar + np.array([0.15, 0, -0.1]), (1, 0, 0), 10.2, 15.0, E["NIGHT"], seed=6, amp=0.4, n=20, thick=0.14)
    with sc.detail(0.1):
        for i in range(16):  # ivory border along the top and both sides
            u = (i + 0.5) / 16
            sup.flat(sc, at, u, 0.04, (10.2 / 32 + 0.05, 0.25), E["IVORY"])
        for j in range(10):
            v = 0.05 + 0.55 * (j + 0.5) / 10
            for u in (0.03, 0.97):
                sup.flat(sc, at, u, v, (0.25, 15.0 * 0.55 / 20 + 0.05), E["IVORY"])
        p, n = at(0.5, 0.33)
        crescent(sc, p, n, size=2.6, colour=E["SILVER"], probe=False)
        for u, v in ((0.2, 0.14), (0.8, 0.14)):
            q, n2 = at(u, v)
            sc.octa(q, 0.5, 0.5, E["SILVER"], k=0.03)
    for u in (0.08, 0.92):  # gold tassels on the tails
        q, n = at(u, 0.98)
        sc.capsule(q, q + np.array([0, 0, -1.0]), 0.14, 0.2, E["GOLD"], k=0.04)
    return f


# ---------------------------------------------------------------- flamer, emplacement, cavalry
SUNFIRE, SUNFIRE_LT = "#ffd27a", "#fff3d2"


def sunfire(sc, tip, d, u, length=4.6, r1=1.3, seed=0):
    """A roll of pale white-gold flame from the nozzle."""
    rng = np.random.default_rng(seed)
    for i in range(9):
        t = i / 8
        p = tip + d * length * t + u * (0.8 * t * t) + rng.normal(0, 0.18, 3) * t
        r = 0.28 + (r1 - 0.28) * t ** 0.8
        sc.sphere(p, r, SUNFIRE_LT if i < 3 else SUNFIRE, k=0.35, sharp=0.5, mat="glow", noise=(0.08, 3, 1))
    for j in range(4):
        a = rng.uniform(0.4, 0.9)
        p = tip + d * length * a + u * 0.8 * a * a
        sc.capsule(p, p + u * rng.uniform(1.0, 1.6) + d * 0.6 + rng.normal(0, 0.4, 3) * (1, 0, 0), 0.4, 0.1, SUNFIRE,
                   k=0.2, sharp=0.5, mat="glow")


def sun_lance(sc, P0, d, u, ws=1.3):
    with scaled(sc, P0, d, u, ws):
        d, u, v = frame(d, u)
        S, SD, G, W = E["SILVER"], E["SILVER_DK"], E["GOLD"], E["WOOD"]
        g = unit(u - d * 0.25)
        sc.capsule(P0 - u * 0.2, P0 - g * 0.98, 0.25, 0.22, W, k=0.06)
        sc.box(P0 - d * 1.3 - u * 0.2, (0.3, 0.9, 0.42), 0.15, W, axes=(v, d), k=0.12)
        sc.capsule(P0 - d * 0.4, P0 + d * 6.0, 0.36, 0.3, S, k=0.04, sharp=1.0)
        for t in (1.2, 3.0, 4.8):
            sc.torus(P0 + d * t, d, 0.38, 0.08, colour=G, k=0.02)
        sc.capsule(P0 + d * 2.6 - u * 0.25, P0 + d * 2.6 - u * 1.15, 0.22, 0.2, W, k=0.05)       # fore grip
        n = P0 + d * 6.2
        for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):  # lily-petal nozzle
            o = u * np.cos(a) + v * np.sin(a)
            sc.ellipsoid(n + d * 0.5 + o * 0.4, (0.1, 0.75, 0.32), S, axes=(np.cross(d, o), unit(d + o * 0.6)), k=0.05)
        sc.sphere(n + d * 0.2, 0.3, SUNFIRE_LT, k=0.05, mat="glow")
        sc.capsule(P0 - d * 0.6 - u * 0.1, P0 - d * 0.6 - u * 0.1 + v * 0.6, 0.18, None, SD, k=0.03)  # hose port
    return scaled_pt(P0, d * 6.6, d, u, ws)


def elf_flamer(sc):
    """Sunfire bearer braced against the gout: twin ivory tanks with gilt domes on her back, a long silver lance
    with a lily-petal nozzle, white-gold fire rolling out."""
    seed = 21
    f = elf(sc, seed, BRACED, drop=1.0, lean=0.1, twist=-0.4, head_tilt=0.05, female=True, hem=8.0)
    sc.material("glow", SUNFIRE, SUNFIRE_LT)
    P0, d, u = mr.hip_ready(f, pitch=0.12)
    P0 = P0 + rot(f, (0.3, 0.0, 1.0))
    hold(f, P0, d, u, fore=2.6, scale=1.3, poleR=(-1, 0.5, -0.6), poleL=(0.6, -0.2, -1))
    tip = sun_lance(sc, P0, d, u)
    sunfire(sc, tip, d, np.array([0, 0, 1.0]), seed=seed)
    finish(sc, f, seed, cloak_=False)
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    for x in (-0.95, 0.95):  # tanks
        b = f.t(x, 2.7, 20.2)
        sc.capsule(b - np.array([0, 0, 2.6]), b + np.array([0, 0, 2.2]), 0.85, 0.85, E["IVORY"], k=0.1)
        sc.sphere(b + np.array([0, 0, 2.4]), 0.7, E["GOLD"], k=0.15)
        for z in (-1.4, 0.6):
            sc.torus(b + np.array([0, 0, z]), (0, 0, 1), 0.88, 0.1, colour=E["GOLD"], k=0.03)
    sc.sphere(f.t(0, 3.4, 18.0), 0.6, E["SILVER"], k=0.1)
    sc.box(f.t(0, 1.9, 20.5), (1.6, 0.35, 2.0), 0.2, E["SILVER_DK"], axes=(X, Y), k=0.15)  # back plate frame
    hp_ = scaled_pt(P0, -d * 0.6 - u * 0.1 + np.cross(d, u) * 0.6, d, u, 1.3)
    sc.chain([f.t(0, 3.6, 17.6), f.J["hipR"] + rot(f, (-1.6, 1.0, -1.2)), f.J["hipR"] + rot(f, (-1.8, -1.2, -0.6)), hp_],
             [0.22, 0.22, 0.22, 0.2], E["NIGHT_DK"], k=0.08)
    return f


def balustrade(sc, cy, width=8.0):
    """Marble parapet: plinth, a row of vase balusters and a rail. Returns the height of the rail top."""
    M, M2 = "#bcb7aa", "#a8a397"
    sc.material("satin", M, M2)
    with sc.part("base"):
        sc.box((0, cy, 3.6), (width / 2, 1.1, 0.7), 0.2, M2, k=0.1, noise=(0.03, 4, 0))
    for x in np.linspace(-width / 2 + 0.7, width / 2 - 0.7, 6):
        sc.capsule((x, cy, 4.2), (x, cy, 10.6), 0.42, 0.42, M, k=0.2)
        sc.ellipsoid((x, cy, 6.6), (0.78, 0.78, 1.5), M, k=0.4)
        sc.sphere((x, cy, 9.6), 0.6, M, k=0.3)
    sc.box((0, cy, 11.2), (width / 2 + 0.2, 1.15, 0.6), 0.2, M, k=0.1, noise=(0.03, 4, 0))
    return 11.8


def volley_gun(sc, P0, d, u, top, s=1.3):
    """Five slender silver barrels bound in gilt rings, a crescent gun shield, spade grips; on a tripod."""
    import specialists as sp
    with sc.scaled(s, pivot=P0):
        d, u, v = frame(d, u)
        S, SD, G = E["SILVER"], E["SILVER_DK"], E["GOLD"]
        ax = (v, d)
        sc.box(P0 + d * 1.2, (0.62, 1.4, 0.62), 0.18, SD, axes=ax, k=0.06, sharp=1.0)
        for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
            o = u * np.cos(a) + v * np.sin(a)
            sc.capsule(P0 + d * 2.4 + o * 0.34, P0 + d * 8.6 + o * 0.3, 0.17, 0.15, S, k=0.03, sharp=1.0)
        for t in (3.2, 5.6, 8.0):
            sc.torus(P0 + d * t, d, 0.5, 0.1, colour=G, k=0.03)
        sh = P0 + d * 2.9 + u * 0.3
        pts = [sh + v * 2.2 * np.sin(a) + u * (0.9 - 1.6 * np.cos(a)) for a in np.linspace(-1.7, 1.7, 9)]
        for p, q in zip(pts, pts[1:]):  # crescent shield, horns up either side
            m = (p + q) / 2
            tg = unit(q - p)
            sc.box(m, (0.6, np.linalg.norm(q - p) / 2 + 0.1, 0.08), 0.05, S, axes=(unit(np.cross(d, tg)), tg), k=0.1)
        sc.box(P0 + d * 2.9 - u * 0.1, (0.7, 0.1, 0.6), 0.05, S, axes=ax, k=0.08)
        crescent(sc, P0 + d * 2.75 + u * 0.4, -d, up=u, size=0.45, probe=True)
        sp.spade_grips(sc, P0, d, u, E["WOOD"], SD)
    sp.tripod(sc, P0, d, u, top, SD, s=s)


def elf_emplacement(sc):
    """Gunner kneeling behind a marble parapet at a five-barrelled volley gun with a crescent shield."""
    import specialists as sp
    seed = 22
    f = elf(sc, seed, KNEEL, drop=KNEEL_DROP, head_tilt=0.25, lean=0.22)
    top = balustrade(sc, -8.6)
    P0, d, u = sp.gun_frame(f, top)
    sp.man_the_gun(f, P0, d, u)
    finish(sc, f, seed, cloak_=False)
    volley_gun(sc, P0, d, u, top)
    return f


def elf_cavalry(sc):
    """Knight on a white stag in silver barding: a crescent on the chanfron, a forest-green caparison trimmed in gold;
    a long leaf-bladed lance with a swallow-tailed pennon held upright, the cloak spread over the stag's back."""
    import mounts as mt
    import fae
    seed = 23
    materials(sc)
    COAT, MANE = "#d8d4ca", "#eeeae2"
    sc.material("satin", COAT, MANE)
    mt.mount_base(sc, "#48513f", "#b4b0a4", grass="#5d7048", tufts=False)
    J = mt.horse(sc, COAT, MANE, hoof="#4a4440", sock="#b8b2a6")
    fae.antlers(sc, J["poll"] + J["hu"] * 0.5 - J["hf"] * 0.2, unit(J["hf"] * (1, 1, 0)), (0, 0, 1), size=1.25,
                colour="#e2dccb", spread=1.1)
    mt.peytral(sc, J, E["SILVER"], th=0.22)
    F = mt.chanfron(sc, J, E["SILVER"])
    crescent(sc, F(0, 2.0, 1.6), J["hu"], up=-J["hf"], size=0.5)
    mt.saddle(sc, J, E["LEATHER"], cloth=E["NIGHT"], trim=E["GOLD"])
    for x in (-1, 1):  # caparison crescents
        c = J["saddle"] + np.array([x * 3.9, 0.3, -4.2])
        crescent(sc, c, (x, 0, 0), size=0.9, colour=E["IVORY"])
    rings = mt.bridle(sc, J, E["NIGHT_DK"], E["SILVER"])
    f = mt.rider(sc, J, SKINS[4], E["NIGHT"], E["BOOT"], iron=E["SILVER"], build="slim", head_turn=-0.2, head_tilt=0.0,
                 elf=True, eye=EYES[1], nose=0.9)
    f._seed = seed
    f.torso(chest=False)
    f.shirt(E["NIGHT"], thick=0.18)
    belt(sc, f, z=17.5 - mt.SEAT)
    dl = unit((0.05, -0.28, 1.0))
    g = f.J["shoulderR"] + np.array([-0.8, -2.6, -3.0])
    place_hand(f, R, g, (-1, 0, 0), (0, -1, 0), "grip", pole=(-1, 0.4, -0.6))
    gr = f.J["gripR"]
    sc.capsule(gr - dl * 4.0, gr + dl * 15.5, 0.32, 0.26, E["WOOD"], k=0.04)
    sc.cylinder(gr + dl * 1.4, dl, 0.7, 0.35, 0.1, E["SILVER"], k=0.05)   # vamplate
    tip = gr + dl * 15.5
    sc.ellipsoid(tip + dl * 1.6, (0.6, 0.12, 2.0), E["STEEL"], axes=(unit(np.cross(dl, (0, 1, 0))), (0, 1, 0)), k=0.05)
    sc.torus(tip, dl, 0.24, 0.08, colour=E["GOLD"], k=0.02)
    at = banner_cloth(sc, tip - dl * 0.4 + np.array([0.1, 0, 0]), (1, 0.15, 0), 3.4, 2.4, E["NIGHT"], seed=3,
                      amp=0.2, n=8, thick=0.1, tail=0.5)
    p, n = at(0.35, 0.35)
    crescent(sc, p, n, size=0.45, colour=E["SILVER"], probe=False)
    hand = mt.rein_hand(f)
    f.foot = lambda *a, **k: None
    sleeves(sc, f)
    armour(sc, f)
    cape(sc, f, E["NIGHT"], z0=15.0, r0=4.4, collar=False)
    collar(sc, f)
    helm(sc, f, seed, plume=E["IVORY"])
    mt.reins(sc, rings, hand, E["NIGHT_DK"])
    return f


# ---------------------------------------------------------------- the ghillie sniper
STRIPS = ("#59614f", "#6a6d5a", "#4c5546", "#7a7966", "#3f4a41", "#5f6655")   # grey-green cloth strips
FALLEN = ("#9a8248", "#7a6a3e", "#a89a6a")                                    # dry fallen leaves


def elf_ghillie(sc):
    """Prone sniper on an oversized base, propped on the elbows behind a long scoped rifle on its bipod, one knee
    drawn up; the cloak is a shag of grey-green cloth strips with dry fallen leaves caught in it, the hood round
    the face."""
    seed = 24
    materials(sc)
    elf_base(sc, seed, radius=12.5, slab=False)
    skin = SKINS[seed % len(SKINS)]
    a, yaw = 1.3, -0.85
    c_, s_ = np.cos(a), np.sin(a)
    Rm = np.array([[1, 0, 0], [0, c_, -s_], [0, s_, c_]])
    q_pel = np.array([0, 0.1, 16.9])
    P = np.array([0, 1.0, 4.6])
    A = (np.eye(3) - Rm)[1:, 1:]
    pv = np.zeros(3)
    pv[1:] = np.linalg.solve(A, (P - Rm @ q_pel)[1:])
    W = lambda p: pv + Rm @ (np.asarray(p, float) - pv)  # noqa: E731
    B = lambda p: pv + Rm.T @ (np.asarray(p, float) - pv)  # noqa: E731
    Bd = lambda v: Rm.T @ np.asarray(v, float)  # noqa: E731
    with sc.rotated((0, 0, 1), yaw):
        with sc.rotated((1, 0, 0), a, pivot=pv):
            f = Figure(sc, skin, build="slim", elf=True, eye=EYES[seed % 6], nose=0.9, drop=0.0, head_tilt=-1.05,
                       head_turn=-0.12)
            f._seed = seed
            hR, hL = W(f.J["hipR"]), W(f.J["hipL"])
            knR = hR + np.array([-4.6, 4.2, 0]); knR[2] = 3.85
            anR = knR + np.array([2.4, 4.8, 0]); anR[2] = 4.0
            knL = hL + np.array([1.4, 5.9, 0]); knL[2] = 3.85
            anL = knL + np.array([1.3, 5.0, 0]); anL[2] = 4.1
            toes = {R: unit((-0.7, 0.7, -0.15)), L: unit((0.7, 0.7, -0.15))}
            for sd, kn, an in ((R, knR, anR), (L, knL, anL)):
                f.leg(sd, B(kn), B(an), foot=Bd(toes[sd]), grounded=False)
            f.trousers(E["NIGHT"], thick=0.17, sharp=0.95)
            for sd in (R, L):
                kn, an = f.J["knee" + sd], f.J["ankle" + sd]
                fd = Bd(toes[sd])
                up = unit(kn - an)
                sc.capsule(an - up * 0.3, an + (kn - an) * 0.6, 0.6, 0.7, E["BOOT"], sharp=0.9, k=0.3)
                sc.ellipsoid(an + fd * 0.6 - up * 0.2, (0.62, 1.25, 0.55), E["BOOT"],
                             axes=(unit(np.cross(fd, up)), fd), k=0.3, sharp=0.9)
            f.torso(chest=False)
            f.shirt(E["NIGHT"], thick=0.18, sharp=0.95)
            u_w = np.array([0, 0, 1.0])
            butt = W(f.J["shoulderR"] + np.array([0.9, -0.8, -0.1])) + u_w * 0.3
            eye = W(f.hp(-0.52, -1.62, 0.0)) + np.array([0, -0.9, 0]) - u_w * 1.15
            d_w = unit(eye - butt)
            d, u = Bd(d_w), Bd(u_w)
            P0 = p0_for(B(butt), d * -3.55 + u * -0.55, d, u)
            hold(f, P0, d, u, fore=3.2, scale=WS, poleR=Bd((-1, 0.2, -1.2)), poleL=Bd((1, 0.2, -1.2)))
            long_rifle(sc, P0, d, u, scope=True, length=9.0)
            hinge = scaled_pt(P0, d * 5.6 - u * 0.35, d, u)
            v_w = unit(np.cross(d_w, u_w))
            hw = W(hinge)
            for sgn_ in (-1, 1):  # bipod onto the ground
                ft = np.array([*(hw + d_w * 0.8 + v_w * sgn_ * 1.1)[:2], 3.15])
                sc.capsule(hinge, B(ft), 0.14, 0.12, E["SILVER_DK"], k=0.03)
            for t in np.linspace(1.5, 7.5, 6):  # cloth strips wound round the barrel
                sc.torus(scaled_pt(P0, d * t, d, u), d, 0.3, 0.15, colour=STRIPS[int(t) % 6], k=0.04)
            sleeves(sc, f)
            f.head()
            f.brows(HAIRS[seed % 6], 0.8)
            hp, hc = f.hp, f.J["head"]
            fw_h = unit(hp(0, -1, 0) - hc)
            for c, r in ((f.t(0, 0.9, 21.5), (2.7, 1.7, 3.6)), (f.t(0, 0.9, 17.2), (2.5, 1.6, 2.2))):  # shag mantle
                sc.ellipsoid(c, r, STRIPS[5], k=0.4, sharp=0.8, noise=(0.14, 3.5, 1))
            for sd in (R, L):
                hip_, kn_ = f.J["hip" + sd], f.J["knee" + sd]
                sc.capsule(hip_ + (0, 0.5, 0), kn_ + (kn_ - hip_) * -0.1 + Bd((0, 0, 0.5)), 1.45, 1.05, STRIPS[5],
                           k=0.4, sharp=0.8, noise=(0.12, 3.5, 1))
            with sc.dense(1.4):  # hood open at the face, the ears tucked under it
                sc.ellipsoid(hp(0, 0.35, 0.35), (1.95, 2.1, 2.05), STRIPS[4], k=0.2, sharp=0.9,
                             clip=(fw_h, hp(0, -1.05, 0)), noise=(0.04, 8, 1))
        J = {k_: W(v_) for k_, v_ in f.J.items() if np.ndim(v_) == 1 and len(v_) == 3}
        rng = np.random.default_rng(seed)
        segs = [("pelvis", "neck", 1.9, 70), ("neck", "head", 1.3, 24), ("hipR", "kneeR", 1.1, 26),
                ("kneeR", "ankleR", 0.9, 16), ("hipL", "kneeL", 1.1, 26), ("kneeL", "ankleL", 0.9, 16),
                ("shoulderR", "elbowR", 0.9, 14), ("shoulderL", "elbowL", 0.9, 14)]
        back = np.array([0, 1.0, 0])
        for a_, b_, w_, n_ in segs:
            for i in range(n_):
                t = rng.uniform(-0.05, 1.0)
                p = J[a_] + (J[b_] - J[a_]) * t + np.array([rng.uniform(-w_, w_), rng.uniform(-0.5, 0.5), 0])
                q = sc.surface(p + np.array([0, 0, 4.5]), (0, 0, -1), reach=6)
                if q is None or q[2] < 3.6:
                    continue
                if a_ == "neck" and np.dot(q - J["head"], W(fw_h + pv) - W(pv)) > 0.6:
                    continue
                bk = unit(back + np.array([rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.3), 0]))
                ln = rng.uniform(1.4, 2.6)
                p1 = q + bk * ln * 0.5 + np.array([0, 0, 0.05])
                p2 = q + bk * ln + np.array([rng.uniform(-0.4, 0.4), 0, -rng.uniform(0.3, 1.0)])
                p2[2] = max(p2[2], 3.25)
                sc.chain([q - np.array([0, 0, 0.14]), p1, p2], [0.26, 0.21, 0.15], STRIPS[i % len(STRIPS)], k=0.06)
        for i in range(18):  # dry leaves caught in the strips
            a_, b_ = (("pelvis", "neck"), ("hipL", "kneeL"), ("hipR", "kneeR"), ("neck", "head"))[i % 4]
            p = J[a_] + (J[b_] - J[a_]) * rng.uniform(0.1, 0.9) + np.array([rng.uniform(-1, 1), 0, 0])
            q = sc.surface(p + np.array([0, 0, 4.5]), (0, 0, -1), reach=6)
            if q is None or q[2] < 3.6:
                continue
            ang = rng.uniform(0, np.pi)
            ax = np.array([np.cos(ang), np.sin(ang), 0.15])
            sc.ellipsoid(q + np.array([0, 0, 0.05]), (0.55, 0.3, 0.07), FALLEN[i % 3], axes=(ax, np.cross((0, 0, 1), ax)),
                         k=0.05)
        hcw = J["head"]
        for i in range(20):  # hood strips hanging round the head
            ang = rng.uniform(-np.pi * 0.85, np.pi * 0.85) + np.pi / 2
            dd = unit((np.cos(ang), np.sin(ang) * 0.9 + 0.35, rng.uniform(0.1, 0.9)))
            q = sc.surface(hcw + dd * 4, -dd, reach=4)
            if q is None:
                continue
            ln = rng.uniform(1.0, 1.8)
            p2 = q + dd * 0.5 * ln + np.array([0, 0.2, -ln])
            p2[2] = max(p2[2], 3.3)
            sc.chain([q - dd * 0.12, q + dd * 0.35 + np.array([0, 0.1, -0.3]), p2], [0.2, 0.17, 0.14],
                     STRIPS[i % len(STRIPS)], k=0.05)
    for k_, v_ in J.items():
        f.J[k_] = rot_point(v_, (0, 0, 1), yaw)
    return f


# ---------------------------------------------------------------- vehicles (drawn small, scaled by vehicles._mk)
def _vh():
    import vehicles as vh
    return vh


ES = dict(body=E["IVORY"], dark=E["NIGHT"], trim=E["GOLD"], metal=E["SILVER"], glass="#2a3a2e", tyre="#1e2028",
          accent=E["MOON"], light=E["MOON"], mark=E["SILVER"], spokes=True)


def on_front(sc, p, sink=0.3):
    """Pull a lamp/badge position back along +y onto the body surface so it can't float off the nose."""
    p = np.asarray(p, float)
    q = sc.surface(p - np.array([0, 4.0, 0]), (0, 1, 0), reach=9.0)
    return p if q is None else q + np.array([0, sink, 0])


def v_materials(sc):
    _vh().materials(sc, ES)
    materials(sc)


def elf_wheel(sc, c, r, w):
    """A slender elven wheel: a narrow dark tyre on a silver rim, seven curved spokes of pale wood sweeping from
    the hub like the veins of a leaf, a silver hub set with a moonstone."""
    c = np.asarray(c, float)
    X_ = np.array([1.0, 0, 0])
    side = 1.0 if c[0] >= 0 else -1.0
    tr = w * 0.48
    sc.torus(c, X_, r - tr, tr, Rv=r - tr, colour=ES["tyre"], k=0.05)
    rim = r - tr * 1.9
    sc.torus(c, X_, rim, 0.2, colour=E["SILVER"], k=0.04)
    o = c + X_ * side * 0.15
    for i in range(7):
        a = 2 * np.pi * i / 7
        d = np.array([0, np.cos(a), np.sin(a)])
        t = np.array([0, -np.sin(a), np.cos(a)])
        sc.chain(bez(o + d * 0.45, o + d * rim * 0.55 + t * rim * 0.28 + X_ * side * 0.1, o + d * rim * 0.97, n=6),
                 [0.17, 0.15, 0.13, 0.13, 0.14, 0.16], E["WOOD"], k=0.05)
    sc.cylinder(c, X_, 0.62, w * 0.42, 0.15, E["SILVER"], k=0.05)
    sc.sphere(c + X_ * side * (w * 0.42 + 0.05), 0.3, E["MOON"], k=0.04, mat="glow")


def wheels(sc, xs, ys, r, w, top, spokes=True, elven=False):
    """Spoked silver-hubbed wheels on axles, with struts up into the body bottom at z=top."""
    vh = _vh()
    z = vh.wheel_z(r)
    for y in ys:
        for x in xs:
            if elven:  # no axle: each wheel hangs on a swept silver arm grown up into the hull
                elf_wheel(sc, (x, y, z), r, w)
                s = 1.0 if x > 0 else -1.0
                sc.chain(bez((x - s * 0.3, y, z), (x - s * 1.6, y, z + 0.2), (s * 1.6, y, top + 0.6), n=6),
                         [0.4, 0.38, 0.36, 0.36, 0.38, 0.45], E["SILVER_DK"], k=0.1)
                continue
            vh.tyre(sc, (x, y, z), r, w, ES, spokes=spokes, hub=E["SILVER"])
        if elven:
            continue
        sc.capsule((xs[0], y, z), (xs[-1], y, z), 0.45, 0.45, E["SILVER_DK"], k=0.1)
        for s in (-1, 1):
            sc.capsule((s * 1.8, y, z), (s * 1.6, y, top + 0.8), 0.45, 0.4, E["SILVER_DK"], k=0.1)


def leaf_veins(sc, c, half, n=4, colour=None, side=1):
    """Silver vein lines raked back along a flank (probed on)."""
    colour = colour or E["SILVER"]
    for i in range(n):
        y0 = c[1] - half[1] * 0.7 + i * half[1] * 1.4 / max(1, n - 1)
        pts = []
        for t in np.linspace(0, 1, 5):
            p = np.array([side * (half[0] + 4), y0 + t * 2.2, c[2] - half[2] * 0.3 + t * half[2] * 0.8])
            q = sc.surface(p, (-side, 0, 0), reach=8)
            if q is not None:
                pts.append(q)
        if len(pts) > 2:
            sc.chain(pts, [0.12] * len(pts), colour, k=0.04)


# ---------------------------------------------------------------- elven craft: lofted hulls, living wood, filigree
def bez(*ctrl, n=9):
    """Points along a Bezier curve through the control points (quadratic or cubic)."""
    ctrl = [np.asarray(c, float) for c in ctrl]
    out = []
    for t in np.linspace(0, 1, n):
        pts = list(ctrl)
        while len(pts) > 1:
            pts = [a + (b - a) * t for a, b in zip(pts[:-1], pts[1:])]
        out.append(pts[0])
    return out


def loft(sc, secs, colour, step=0.45, k=0.5, **kw):
    """A smooth hull through cross-sections (y, half-width, z centre, half-height), laid as overlapping
    ellipsoids (each reaches 1.3 mm fore and aft past its section)."""
    secs = np.asarray(secs, float)
    for y in np.arange(secs[0, 0], secs[-1, 0] + 1e-6, step):
        wx, zc, hz = (float(np.interp(y, secs[:, 0], secs[:, i])) for i in (1, 2, 3))
        sc.ellipsoid((0, y, zc), (wx, 1.3, hz), colour, k=k, **kw)


def probe(sc, pts, dirs, lift=0.0):
    """Points dropped onto the surface along their directions (from outside); returns points and normals."""
    out, nrm = [], []
    for p, d in zip(pts, dirs):
        d = unit(d)
        q = sc.surface(np.asarray(p, float) - d * 7, d, reach=16)
        if q is not None:
            out.append(q - d * lift)
            nrm.append(-d)
    return out, nrm


def blade(sc, pts, nrms, widths, colour, th=0.12, k=0.06, **kw):
    """A thin curved blade along pts, its face toward nrms, half-width per point (a leaf, a fender, a petal)."""
    for i in range(len(pts) - 1):
        a, b = np.asarray(pts[i], float), np.asarray(pts[i + 1], float)
        tg = unit(b - a)
        n = np.asarray(nrms[i], float) + np.asarray(nrms[i + 1], float)
        n = unit(n - tg * np.dot(n, tg))
        sd = np.cross(n, tg)
        w = max(0.09, (widths[i] + widths[i + 1]) / 2)
        sc.box((a + b) / 2, (w, np.linalg.norm(b - a) / 2 + 0.05, th), min(0.05, th * 0.45), colour, axes=(sd, tg),
               k=k, **kw)


def carved_leaf(sc, pts, nrms, W, colour, vein=None, th=0.12, side_veins=True, k=0.06):
    """A carved leaf laid along pts (stem first), pointed at both ends, a raised midrib and side veins."""
    pts = [np.asarray(p, float) for p in pts]
    nrms = [unit(n) for n in nrms]
    t = np.linspace(0, 1, len(pts))
    widths = W * np.sin(np.pi * (0.04 + 0.92 * t)) ** 0.75 * (1 - 0.25 * t)
    blade(sc, pts, nrms, widths, colour, th=th, k=k)
    if vein:
        sc.chain([p + n * th for p, n in zip(pts, nrms)], [0.08] * len(pts), vein, k=0.03)
        if side_veins:
            for i in range(1, len(pts) - 1, max(1, len(pts) // 7)):
                tg = unit(pts[i + 1] - pts[i - 1])
                sd = np.cross(nrms[i], tg)
                for s in (-1, 1):
                    a = pts[i] + nrms[i] * th
                    sc.capsule(a, a + (sd * s * 0.8 + tg * 0.55) * widths[i] + nrms[i] * 0.02, 0.06, None, vein,
                               k=0.02)


def smooth_leaf(sc, pts, nrms, W, colour, vein=None, th=0.14, k=0.15, mat=None):
    """A leaf as one smooth blended body (overlapping flattened ellipsoids, no box steps) along pts, its face
    toward nrms: pointed at both ends, an optional raised midrib and side veins in `vein`."""
    pts = [np.asarray(p, float) for p in pts]
    nrms = [unit(n) for n in nrms]
    n_ = len(pts)
    t = np.linspace(0, 1, n_)
    widths = W * np.sin(np.pi * (0.03 + 0.94 * t)) ** 0.8 * (1 - 0.2 * t)
    for i in range(n_ - 1):
        a, b = pts[i], pts[i + 1]
        tg = unit(b - a)
        n = unit(nrms[i] + nrms[i + 1])
        n = unit(n - tg * np.dot(n, tg))
        sd = np.cross(n, tg)
        w = max(0.1, (widths[i] + widths[i + 1]) / 2)
        sc.ellipsoid((a + b) / 2, (w, np.linalg.norm(b - a) * 0.75 + 0.05, th), colour, axes=(sd, tg), k=k, mat=mat)
    if vein:
        sc.chain([p + n * th * 0.8 for p, n in zip(pts[1:-1], nrms[1:-1])], [0.07] * (n_ - 2), vein, k=0.04)
        for i in range(2, n_ - 2, 2):
            tg = unit(pts[i + 1] - pts[i - 1])
            sd = np.cross(nrms[i], tg)
            for s in (-1, 1):
                a = pts[i] + nrms[i] * th * 0.8
                sc.capsule(a, a + (sd * s * 0.55 + tg * 0.3) * widths[i] - nrms[i] * 0.02, 0.05, None, vein, k=0.03)


def filigree(sc, pts, nrms, colour=None, r=0.07, curls=(), size=0.55):
    """Silver filigree on a surface: a line along pts with scroll curls budding off it at the indices in curls,
    alternately to either side."""
    colour = colour or E["SILVER"]
    pts = [np.asarray(p, float) for p in pts]
    sc.chain([p + n * 0.03 for p, n in zip(pts, nrms)], [r] * len(pts), colour, k=0.03)
    for j, i in enumerate(curls):
        if i <= 0 or i >= len(pts) - 1:
            continue
        p, n = pts[i], unit(nrms[i])
        tg = unit(pts[i + 1] - pts[i - 1])
        sd = unit(np.cross(n, tg)) * (1 if j % 2 == 0 else -1)
        c = p + sd * size
        sp = [c + (-sd * np.cos(a) + tg * np.sin(a)) * size * (1 - a / (3.3 * np.pi)) + n * 0.03
              for a in np.linspace(0, 2.3 * np.pi, 15)]
        sc.chain(sp, [r] * len(sp), colour, k=0.03)


def living_wood(sc, pts, r0, r1, colour=None, strand=True, leaves=(), leaf_size=0.9, seed=0):
    """A grown branch along pts tapering r0 -> r1, a thinner second strand twining round it, and small leaves
    budding at the indices in `leaves`."""
    colour = colour or E["WOOD"]
    pts = [np.asarray(p, float) for p in pts]
    n = len(pts)
    rads = list(np.linspace(r0, r1, n))
    sc.chain(pts, rads, colour, k=0.1, noise=(0.025, 7, 1))
    rng = np.random.default_rng(seed)
    if strand:
        fine, fr = [], []
        for i in range(n - 1):
            for t in np.linspace(0, 1, 4, endpoint=False):
                fine.append(pts[i] + (pts[i + 1] - pts[i]) * t)
                fr.append(rads[i] + (rads[i + 1] - rads[i]) * t)
        fine.append(pts[-1]); fr.append(rads[-1])
        tw = []
        ph = rng.uniform(0, 2 * np.pi)
        for i, p in enumerate(fine):
            tg = unit(fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)])
            u, v = perp_frame(tg)
            a = ph + i * 0.75
            tw.append(p + (u * np.cos(a) + v * np.sin(a)) * fr[i] * 0.95)
        sc.chain(tw, [max(0.07, r * 0.42) for r in fr], colour, k=0.06)
    for i in leaves:
        i = min(max(i, 1), n - 2)
        tg = unit(pts[i + 1] - pts[i - 1])
        u, v = perp_frame(tg)
        for s in (-1, 1):
            o = unit(tg * 0.6 + (u * np.cos(i * 1.7) + v * np.sin(i * 1.7)) * s)
            ln = leaf_size * rng.uniform(0.85, 1.15)
            lp = [pts[i] + o * ln * t for t in np.linspace(0, 1, 5)]
            nn = unit(np.cross(o, tg)) if np.linalg.norm(np.cross(o, tg)) > 1e-3 else u
            carved_leaf(sc, lp, [nn] * 5, ln * 0.32, E["NIGHT_LT"], th=0.07, vein=None)


def leaf_fender(sc, c, r, w, colour, vein=None, a0=15, a1=172, tail=0.9):
    """A leaf-shaped mudguard arching over the wheel at c, its pointed tip trailing back and down."""
    c = np.asarray(c, float)
    R_ = r + 0.6
    pts, nrms = [], []
    for a in np.radians(np.linspace(a0, a1, 12)):
        nn = np.array([0, -np.cos(a), np.sin(a)])
        pts.append(c + nn * R_)
        nrms.append(nn)
    pts.append(pts[-1] + np.array([0, tail, 0.1 * tail]))
    nrms.append(nrms[-1])
    carved_leaf(sc, pts, nrms, w / 2 + 0.62, colour, vein=vein, th=0.16, side_veins=False)
    return pts


def moon_lamp(sc, c, n, r=0.5):
    """A moonstone lamp cupped in two silver leaves."""
    n = unit(n)
    u, v = perp_frame(n)
    with sc.dense(2.0):  # a round moonstone, meshed finely, in a silver bezel so its glow stops at a clean rim
        sc.torus(c + n * 0.05, n, r * 0.92, 0.14, colour=E["SILVER"], k=0.04)
        sc.sphere(c + n * 0.2, r * 0.9, E["MOON"], k=0.01, mat="glow")
    for s in (-1, 1):
        base_ = c - n * 0.2
        lp = [base_ + (u * s * 0.75 + n * 0.25) * t * 1.6 + v * 0.15 * np.sin(np.pi * t) for t in np.linspace(0, 1, 5)]
        carved_leaf(sc, lp, [unit(u * s * -0.3 + n)] * 5, 0.42, E["SILVER"], th=0.08)


def tail_curl(sc, start, length=1.0, colour=None, back=1):
    """The hull's end swept up and curled over like an unfurling frond (back=1 at the stern, -1 at the prow)."""
    colour = colour or E["IVORY"]
    s = np.asarray(start, float)
    k_ = np.array([1, back, 1.0]) * length
    rel = ((0, 0, 0), (0, 1.6, 0.7), (0, 2.7, 2.0), (0, 2.6, 3.3), (0, 1.8, 3.8), (0, 1.25, 3.25), (0, 1.6, 2.75))
    pts = [s + np.array(p) * k_ for p in rel]
    sc.chain(pts, [x * length for x in (0.8, 0.62, 0.48, 0.38, 0.3, 0.24, 0.2)], colour, k=0.2)
    return pts


def elf_tank_b(sc):
    """Elven tank: a low leaf-shaped ivory hull over tracks screened by overlapping silver leaf skirts, a
    low faceted forest-green turret with the crescent on each cheek, and a very long slender gun bound in gilt rings
    ending in a leaf muzzle."""
    vh = _vh()
    v_materials(sc)
    r, w = 2.4, 2.6
    for s in (-1, 1):
        vh.track(sc, s * 6.8, -10.5, 10.5, r, w, ES, n=6)
    sc.box((0, 0, 4.3), (5.6, 11.5, 1.3), 0.4, E["NIGHT_DK"], k=0.2)
    # long low hull: a flat deck with a raked glacis and a sloped rear deck (no egg), the keel run down its spine
    sc.box((0, 0.5, 5.6), (7.4, 12.6, 1.4), 0.5, E["IVORY"], k=0.2, clip=(unit((0, -1, 1)), (0, -11.0, 6.8)),
           clip2=(unit((0, 1, 1.3)), (0, 11.6, 6.8)), clipk=0.15)
    sc.chain([(0, -12.0, 5.2), (0, -10.4, 6.95), (0, 9.8, 6.95), (0, 12.6, 5.4)], [0.2, 0.22, 0.22, 0.2], E["SILVER"],
             k=0.08)
    for s in (-1, 1):
        sc.box((s * 7.8, 0, 6.2), (1.0, 11.6, 0.3), 0.15, E["SILVER"], k=0.08)          # skirt rail
        for i, y in enumerate(np.arange(-10.4, 10.5, 1.75)):  # carved leaf skirts, overlapping, tips down and back
            col, vn = (E["SILVER"], E["SILVER_DK"]) if i % 2 else (E["SILVER_DK"], E["SILVER"])
            x_ = s * (8.85 + 0.12 * (i % 2))
            lp = [np.array([x_, y - 0.7 + 1.7 * t, 6.4 - 4.2 * t + 0.5 * np.sin(np.pi * t)]) for t in np.linspace(0, 1, 8)]
            carved_leaf(sc, lp, [(s, 0, 0)] * 8, 1.2, col, vein=vn, th=0.14, side_veins=True, k=0.05)
        # a twined rail of living wood along the top of each skirt, budding leaves
        living_wood(sc, [np.array([s * 8.2, y, 6.75]) for y in np.linspace(-11.2, 11.2, 9)], 0.3, 0.3, E["WOOD"],
                    leaves=(2, 4, 6), leaf_size=0.8, seed=20 + s)
    d = vh.aim(0.45, 0.04)
    tb = np.array([0, 1.5, 7.0])
    Lf, lt, bk = vh.turret_frame(tb, d)
    sc.box(Lf(0, 0.6, 1.15), (3.6, 4.8, 1.15), 0.55, E["NIGHT"], axes=(lt, bk), k=0.2,  # low faceted turret
           clip=(unit(-bk + np.array([0, 0, 1.1])), Lf(0, -2.8, 1.6)), clipk=0.12)
    sc.torus(tb + (0, 0, 0.3), (0, 0, 1), 4.1, 0.25, Rv=5.0, u=lt, colour=E["SILVER"], k=0.08)
    sc.ellipsoid(Lf(0, 1.8, 2.4), (1.2, 1.5, 0.5), E["NIGHT_DK"], axes=(lt, bk), k=0.2)                # cupola
    sc.sphere(Lf(0, 1.8, 2.9), 0.45, E["MOON"], k=0.05, mat="glow")
    m0 = Lf(0, -4.6, 1.4)
    sc.capsule(Lf(0, -3.0, 1.4), m0 + d * 16.0, 0.55, 0.42, E["SILVER"], k=0.05, sharp=1.0)
    for t in (1.0, 5.0, 9.0, 13.0):
        sc.torus(m0 + d * t, d, 0.6, 0.14, colour=E["GOLD"], k=0.03)
    sc.ellipsoid(m0 + d * 16.6, (0.75, 1.1, 0.75), E["SILVER"], axes=(lt, d), k=0.1)
    sc.cylinder(m0 + d * 17.4, d, 0.32, 0.5, 0.05, None, op="s", k=0.03)
    sc.capsule(Lf(0, -3.4, 1.4), Lf(0, -5.4, 1.4), 0.95, 0.7, E["NIGHT"], k=0.2)                         # mantlet
    for s in (-1, 1):
        crescent(sc, Lf(s * 3.6, 0.0, 1.15), lt * s, size=1.0, colour=E["GOLD"])
        moon_lamp(sc, on_front(sc, (s * 4.6, -11.7, 5.6)), (s * 0.3, -1, 0.1), 0.5)
    _tank_ornament(sc, Lf, lt, bk, d, m0, tb)
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": Lf(0, 1.8, 2.9)})


def _tank_ornament(sc, Lf, lt, bk, d, m0, tb):
    """The elven tank's finery: a carved leaf down the glacis under the crescent, filigree scrolling round the deck
    edge and the turret roof, silver petals cupping the turret, leaf-shaped moonstone vision blocks, a silver vine
    wound round the gun and leaf fins at its muzzle, a slender aerial with a leaf pennant, and a filigreed wooden
    chest and a rolled green cloak stowed on the engine deck behind leaf-shaped grilles."""
    IV, WD, SV, GD = E["IVORY"], E["WOOD"], E["SILVER"], E["GOLD"]
    # the glacis: a great carved wooden leaf, a silver midrib, and the crescent at its tip
    pts, nrms = probe(sc, [(0, y, 14) for y in np.linspace(-6.4, -11.8, 14)], [(0, 0, -1)] * 14, lift=-0.02)
    if len(pts) > 4:
        carved_leaf(sc, pts, nrms, 1.7, WD, vein=SV, th=0.14, k=0.1)
    crescent(sc, (0, -11.6, 6.2), unit((0, -1, 0.9)), size=0.8, colour=GD)
    # filigree scrolling along both deck edges, and across the stern
    for s in (-1, 1):
        pts, nrms = probe(sc, [(s * 6.7, y, 14) for y in np.linspace(-9.8, 11.0, 17)], [(0, 0, -1)] * 17)
        if len(pts) > 4:
            filigree(sc, pts, nrms, r=0.1, curls=(2, 5, 8, 11, 14), size=0.5)
    pts, nrms = probe(sc, [(x, 20, 6.0) for x in np.linspace(-5.6, 5.6, 11)], [(0, -1, 0)] * 11)
    if len(pts) > 4:
        filigree(sc, pts, nrms, r=0.1, curls=(2, 5, 8), size=0.45)
    # the engine deck: three leaf-shaped grilles of dark slats, a wooden chest with silver bands, a rolled cloak
    for x in (-3.2, 0.0, 3.2):
        lp, ln_ = probe(sc, [(x, y, 14) for y in np.linspace(8.4, 11.3, 7)], [(0, 0, -1)] * 7, lift=-0.02)
        if len(lp) > 3:
            carved_leaf(sc, lp, ln_, 0.9, E["NIGHT_DK"], vein=SV, th=0.1, side_veins=True, k=0.04)
    sc.box((-4.8, 9.6, 7.75), (1.0, 1.5, 0.75), 0.2, WD, k=0.1)
    sc.box((-4.8, 9.6, 8.5), (1.05, 1.55, 0.1), 0.08, E["WOOD_DK"], k=0.05)
    for y in (8.6, 10.6):
        sc.box((-4.8, y, 7.85), (1.07, 0.1, 0.8), 0.04, SV, k=0.03)
    cp, cn = probe(sc, [(-5.9, 9.6 + 1.0 * np.sin(a), 7.75 + 0.5 * np.cos(a)) for a in np.linspace(-1.2, 1.2, 7)],
                   [(1, 0, 0)] * 7)
    if len(cp) > 3:
        filigree(sc, cp, cn, r=0.07, curls=(2, 4), size=0.3)
    sc.capsule((2.6, 11.0, 7.5), (6.0, 11.0, 7.5), 0.62, 0.62, E["NIGHT_LT"], k=0.12)
    for x in (3.3, 5.3):
        sc.torus((x, 11.0, 7.5), (1, 0, 0), 0.64, 0.09, colour=E["LEATHER"], k=0.03)
    # the turret: silver petals cupping its flanks (the gun's quarter left open), a filigree border on its roof
    for i in range(10):
        a = 2 * np.pi * (i + 0.5) / 10
        rad = lt * np.cos(a) + bk * np.sin(a)
        if np.dot(rad, -bk) > 0.75:
            continue
        lp, ln_ = probe(sc, [tb + np.array([0, 0, 0.6 + 1.3 * t]) + rad * 7.0 for t in np.linspace(0, 1, 6)],
                        [-rad] * 6, lift=0.02)
        if len(lp) > 3:
            carved_leaf(sc, lp, ln_, 0.75, SV, vein=E["IVORY_DK"], th=0.1, side_veins=False, k=0.05)
    rim = [Lf(3.0 * np.cos(a), 0.6 + 4.1 * np.sin(a), 6) for a in np.linspace(0, 2 * np.pi, 25)]
    rp, rn = probe(sc, rim, [(0, 0, -1)] * 25)
    if len(rp) > 6:
        filigree(sc, rp, rn, r=0.08, curls=(3, 9, 15, 21), size=0.4)
    lp, ln_ = probe(sc, [Lf(0, -2.6 + 2.6 * t, 6) for t in np.linspace(0, 1, 6)], [(0, 0, -1)] * 6, lift=-0.02)
    if len(lp) > 3:
        carved_leaf(sc, lp, ln_, 0.8, SV, vein=GD, th=0.08, side_veins=True, k=0.04)
    for s in (-1, 1):  # leaf-shaped moonstone vision blocks on the turret's front cheeks
        q = sc.surface(Lf(s * 2.0, -8, 1.5), bk, reach=9)
        if q is not None:
            lp = [q + lt * s * (-0.7 + 1.4 * t) + np.array([0, 0, 0.18 * np.sin(np.pi * t)]) for t in np.linspace(0, 1, 6)]
            with sc.dense(2.5):  # a smooth polished moonstone standing proud, dense enough that its glow is crisp
                # a silver leaf setting a little larger than the stone, so the glow stops at a silver rim
                smooth_leaf(sc, [p - bk * 0.08 for p in lp], [-bk] * 6, 0.52, E["SILVER"], th=0.16, k=0.08)
                smooth_leaf(sc, [p - bk * 0.28 for p in lp[1:-1]], [-bk] * 4, 0.3, E["MOON"], th=0.14, k=0.02)
    # the aerial: a slender silver stalk from the turret's rear, a green leaf pennant at its tip
    a0 = Lf(-2.2, 3.6, 1.8)
    a1 = a0 + np.array([0, 0, 7.5]) + bk * 0.8
    sc.capsule(a0 - np.array([0, 0, 0.3]), a1, 0.2, 0.13, SV, k=0.05)
    sc.sphere(a0, 0.35, SV, k=0.05)
    pp = [a1 - np.array([0, 0, 0.2]) + bk * 1.6 * t + np.array([0, 0, -0.5 * t + 0.25 * np.sin(np.pi * t)])
          for t in np.linspace(0, 1, 6)]
    carved_leaf(sc, pp, [lt] * 6, 0.55, E["NIGHT_LT"], vein=SV, th=0.08, side_veins=False)
    sc.sphere(a1, 0.18, GD, k=0.03)
    # the gun: a silver vine wound round the barrel between the gilt bands, leaf fins at the muzzle
    gu, gv = perp_frame(d)
    vine = [m0 + d * t + (gu * np.cos(t * 1.4) + gv * np.sin(t * 1.4)) * (0.6 - 0.008 * t)
            for t in np.linspace(0.4, 14.0, 52)]
    sc.chain(vine, [0.1] * len(vine), SV, k=0.03)
    for i in range(4, len(vine) - 2, 6):
        o = unit(vine[i] - (m0 + d * np.dot(vine[i] - m0, d)))
        lp = [vine[i] + (o * 0.55 + d * 0.5) * t for t in np.linspace(0, 1, 5)]
        carved_leaf(sc, lp, [unit(np.cross(o, d))] * 5, 0.24, E["NIGHT_LT"], th=0.06)
    for j in range(3):  # three swept leaf fins round the muzzle
        a = 2 * np.pi * j / 3 + 0.5
        o = gu * np.cos(a) + gv * np.sin(a)
        lp = [m0 + d * (14.6 + 1.6 * t) + o * (0.5 + 0.55 * np.sin(np.pi * t * 0.8)) for t in np.linspace(0, 1, 6)]
        carved_leaf(sc, lp, [unit(np.cross(o, d))] * 6, 0.32, SV, vein=GD, th=0.08, side_veins=False)


def elf_jeep_b(sc):
    """Open light runabout: a slender leaf-shaped ivory tub, pointed at the prow and swept up into a frond curl at
    the tail, on four tall spoked wheels under leaf mudguards; a great arch of living wood springs from both
    flanks over the seats (leaves budding along it) and carries the pintle-mounted long rifle on a twisted grown
    stem; a silver filigree windscreen frame curling at its ends, seats with leaf-shaped backs, a carved leaf on
    the bonnet, filigree along the flanks, moonstone lamps cupped in silver leaves."""
    vh = _vh()
    v_materials(sc)
    sc.material("clear", "#e2f5dc")
    IV, WD, SV = E["IVORY"], E["WOOD"], E["SILVER"]
    r, w = 2.6, 1.1
    ys = (-6.9, 6.2)
    wheels(sc, (-5.0, 5.0), ys, r, w, 3.6, elven=True)
    loft(sc, [(-10.2, 0.5, 4.9, 0.5), (-8.8, 2.1, 4.8, 1.1), (-5.5, 3.6, 4.9, 1.6), (-1.0, 4.0, 5.0, 1.75),
              (3.5, 3.9, 5.0, 1.75), (7.0, 3.1, 5.1, 1.5), (9.0, 1.6, 5.4, 1.0), (10.0, 0.6, 5.8, 0.6)], IV,
         clip=((0, 0, -1), (0, 0, 3.4)), clipk=0.1)
    sc.ellipsoid((0, 2.0, 7.1), (3.2, 5.0, 1.9), None, op="s", k=0.2)                                    # cockpit
    rim, _ = probe(sc, [(3.2 * np.sin(a), 2.0 - 4.95 * np.cos(a), 14) for a in np.linspace(0, 2 * np.pi, 29)],
                   [(0, 0, -1)] * 29)
    sc.chain(rim, [0.16] * len(rim), SV, k=0.06)                                                         # silver coaming
    tail_curl(sc, (0, 9.4, 5.6), length=0.85, colour=IV)
    tail_curl(sc, (0, -9.8, 5.0), length=0.55, colour=SV, back=-1)
    pts, nrms = probe(sc, [(0, y, 14) for y in np.linspace(-3.6, -9.6, 16)], [(0, 0, -1)] * 16, lift=-0.02)
    carved_leaf(sc, pts, nrms, 1.3, WD, vein=SV, th=0.13, k=0.12)
    for s in (-1, 1):
        for y in ys:
            leaf_fender(sc, (s * 5.0, y, vh.wheel_z(r)), r, w, E["NIGHT"], vein=SV)
            living_wood(sc, [(s * 3.0, y - 0.6, 4.2), (s * 4.1, y - 0.3, 5.0), (s * 4.7, y, 5.75)], 0.32, 0.26, WD,
                        strand=False)
        moon_lamp(sc, on_front(sc, (s * 2.0, -8.8, 5.1)), (s * 0.2, -1, 0.05), 0.42)
    flank_filigree(sc, -8.0, 8.2, 5.4, curls=(2, 4, 7, 10, 12), n=14)
    for s in (-1, 1):
        crescent(sc, (s * 6.0, -2.4, 4.6), (s, 0, 0), size=0.75, colour=E["GOLD"])
    for x, y in ((-1.55, -0.2), (1.55, -0.2), (-1.55, 4.0), (1.55, 4.0)):  # seats with leaf-shaped backs
        sc.box((x, y, 5.6), (1.1, 1.0, 0.45), 0.3, E["NIGHT_DK"], k=0.15)
        # the seat back: one smooth leaf, cupped and leaning back, its tip curling over to the rear
        ts = np.linspace(0, 1, 15)
        back = [np.array([x, y + 1.0 + 0.3 * t + 0.5 * t ** 3, 5.7 + 3.1 * t - 0.25 * t ** 3]) for t in ts]
        bn = [unit((0, -1, 0.1 + 0.6 * t ** 2)) for t in ts]
        smooth_leaf(sc, back, bn, 1.2, E["NIGHT_DK"], vein=E["NIGHT_LT"], th=0.2, k=0.18)
    # windscreen: a silver filigree arch, its feet curling into scrolls on the coaming
    ws = [np.array([-2.7 * np.cos(a), -2.6, 6.1 + 2.0 * np.sin(a)]) for a in np.linspace(0.0, np.pi, 13)]
    sc.chain(ws, [0.15] * 13, SV, k=0.05)
    for s in (-1, 1):
        c_ = np.array([s * 2.7, -2.6, 6.1])
        sc.chain([c_ + np.array([s * (0.45 - 0.45 * np.cos(a)) * (1 - a / 9), 0, 0.45 * np.sin(a) * (1 - a / 9)])
                  for a in np.linspace(0, 1.6 * np.pi, 10)], [0.12] * 10, SV, k=0.04)
    sc.box((0, -2.6, 7.0), (2.55, 0.07, 1.0), 0.05, "#e2f5dc", k=0.05, mat="clear",
           clip=((0, 0, 1), (0, -2.6, 8.0)))
    # the great arch of living wood over the seats, springing from both flanks
    arch = bez((-3.9, 2.2, 4.6), (-3.8, 1.8, 12.8), (3.8, 1.8, 12.8), (3.9, 2.2, 4.6), n=15)
    living_wood(sc, arch, 0.5, 0.5, WD, leaves=(3, 6, 8, 11), leaf_size=1.0, seed=3)
    top = arch[7]
    # the gun: a long rifle on a twisted grown stem rising from the arch's crown
    yoke = top + np.array([0, 0.3, 1.2])
    living_wood(sc, [top, top + np.array([0, 0.15, 0.6]), yoke], 0.32, 0.28, WD, strand=False)
    sc.sphere(yoke, 0.5, E["SILVER_DK"], k=0.08)
    d = vh.aim(0.45, 0.05)
    P0 = yoke - d * 0.5
    long_rifle(sc, P0, d, (0, 0, 1), ws=1.3, length=8.5)
    for off in ((-3.55, -0.55), (-2.2, -0.5)):  # brace from the yoke along the stock to the butt
        sc.capsule(yoke, scaled_pt(P0, d * off[0] + np.array([0, 0, off[1]]), d, (0, 0, 1), ws=1.3),
                   0.22, None, E["SILVER_DK"], k=0.08)
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": np.array((0, -2.6, 7.5))})


def elf_apc_b(sc):
    """Elven troop carrier: a long seed-pod hull of ivory on six tall spoked wheels, ribbed like a boat's hull by
    flat carved arches of grown wood (a silver vein down each) that spring from the skirts and sweep over the roof,
    a grown spine running from the prow's frond curl to the stern; a green skirt over the wheels, its lower edge
    scalloped into leaf points with a silver leaf carved on each,
    leaf-shaped moonstone windows glow down each flank under a line of silver filigree, a twined wooden
    rubbing strake runs round the waist, the crescent on each flank; the turret opens like a bud of silver
    petals round a green dome with the heavy repeater; an arched, filigreed rear ramp."""
    vh = _vh()
    v_materials(sc)
    IV, WD, SV = E["IVORY"], E["WOOD"], E["SILVER"]
    r, w = 2.6, 1.3
    ys = (-9.0, 0.0, 9.0)
    wheels(sc, (-6.2, 6.2), ys, r, w, 4.6, elven=True)
    sc.box((0, 0, 5.4), (4.2, 11.6, 1.4), 0.6, E["NIGHT_DK"], k=0.3)                                      # belly
    loft(sc, [(-14.2, 0.5, 9.4, 0.5), (-12.8, 2.6, 8.9, 1.9), (-9.5, 5.2, 8.5, 2.9), (-2.0, 6.0, 8.4, 3.1),
              (5.0, 6.0, 8.4, 3.1), (10.0, 5.6, 8.3, 2.9), (12.6, 4.4, 8.1, 2.5), (13.8, 3.0, 7.9, 2.0)], IV,
         clip=((0, 0, -1), (0, 0, 5.6)), clipk=0.15)
    for s in (-1, 1):  # the sponson shelf the skirts hang from
        sc.box((s * 5.9, 0, 6.75), (1.5, 11.4, 0.4), 0.3, E["NIGHT"], k=0.25)
    # ribs of living wood sprung from the skirts, over the roof
    for j, y in enumerate((-10.2, -6.2, 2.4, 7.4)):
        a_s = np.linspace(-1.8, 1.8, 13)
        pts, nr = probe(sc, [(9 * np.sin(a), y, 8.4 + 9 * np.cos(a)) for a in a_s],
                        [(-np.sin(a), 0, -np.cos(a)) for a in a_s], lift=-0.05)
        if len(pts) > 4:  # a flat carved band of grown wood, a silver vein down its middle
            blade(sc, pts, nr, [0.5] * len(pts), WD, th=0.2, k=0.12, noise=(0.02, 7, 1))
            filigree(sc, [p + n * 0.18 for p, n in zip(pts, nr)], nr, r=0.07, curls=(3, len(pts) - 4), size=0.4)
    ridge, _ = probe(sc, [(0, y, 16) for y in np.linspace(-12.2, 12.0, 17)], [(0, 0, -1)] * 17, lift=0.05)
    ridge = [p for p in ridge if abs(p[1] + 2.0) > 3.4]  # the spine stops short of the turret ring
    fore = [p for p in ridge if p[1] < -2.0]
    aft = [p for p in ridge if p[1] > -2.0]
    for k_, seg in enumerate((fore, aft)):
        if len(seg) > 2:
            living_wood(sc, seg, 0.36, 0.3, WD, leaves=(1,), seed=30 + k_)
    tail_curl(sc, (0, -14.0, 9.6), length=0.9, colour=IV, back=-1)  # the prow's frond curl
    # the waist: a twined wooden strake, and silver leaf-plate skirts over the wheels
    for s in (-1, 1):
        strake = bez((s * 4.6, -12.6, 7.4), (s * 7.9, -11.6, 6.8), (s * 7.6, 0, 6.8), (s * 7.9, 11.6, 6.8),
                     (s * 4.6, 12.8, 7.4), n=21)
        living_wood(sc, strake, 0.36, 0.36, WD, strand=True, seed=40 + s)
        # the skirt: one green panel over the wheels, its lower edge scalloped into leaf points, a silver leaf
        # carved on each scallop
        ys_ = np.linspace(-11.2, 11.2, 57)
        sk = [np.array([s * 7.35, y, 5.6]) for y in ys_]
        blade(sc, sk, [(s, 0, 0)] * len(sk), [1.25 + 0.55 * abs(np.sin(np.pi * (y + 11.2) / 2.8)) for y in ys_],
              E["NIGHT"], th=0.16, k=0.08)
        for i, y in enumerate(np.arange(-9.8, 9.9, 2.8)):
            lp = [np.array([s * 7.55, y, 6.4 - 2.4 * t]) for t in np.linspace(0, 1, 7)]
            carved_leaf(sc, lp, [(s, 0, 0)] * 7, 0.6, SV, vein=E["IVORY_DK"], th=0.1, side_veins=True, k=0.06)
        # leaf windows of moonstone along the flank, under a filigree line
        for y in np.arange(-7.8, 8.0, 2.6):
            q = sc.surface((s * 12, y, 9.3), (-s, 0, 0), reach=12)
            if q is not None:
                lp = [q + np.array([0, -0.9 + 1.8 * t, 0.35 * np.sin(np.pi * t)]) for t in np.linspace(0, 1, 6)]
                carved_leaf(sc, lp, [(s, 0, 0)] * 6, 0.42, E["MOON"], th=0.12, k=0.04)
        crescent(sc, (s * 7.5, 1.3, 9.2), (s, 0, 0), size=0.85, colour=E["GOLD"])
        moon_lamp(sc, on_front(sc, (s * 2.6, -13.2, 7.6)), (s * 0.2, -1, 0.05), 0.5)
    flank_filigree(sc, -11.0, 11.0, 10.6, curls=(2, 4, 6, 9, 11, 13), n=16, x_out=11.0)
    # the rear ramp: an arched door, filigreed, hinged at the foot
    sc.box((0, 14.4, 7.2), (2.3, 0.4, 1.9), 0.3, E["NIGHT"], axes=((1, 0, 0), (0, 1, 0.2)), k=0.15)
    door, dn = probe(sc, [(-2.0 * np.cos(a), 22, 5.8 + 3.0 * np.sin(a) ** 0.8) for a in np.linspace(0, np.pi, 13)],
                     [(0, -1, 0)] * 13)
    if len(door) > 3:
        filigree(sc, door, dn, r=0.13, curls=(3, len(door) - 4), size=0.5)
    # the turret: a green dome in a bud of silver petals, the repeater thrust out between them
    tb = np.array([0, -2.0, 11.0])
    d = vh.aim(0.45, 0.03)
    Lf, lt, bk = vh.turret_frame(tb, d)
    sc.ellipsoid(tb + (0, 0, 0.5), (2.2, 2.5, 1.6), E["NIGHT"], axes=(lt, bk), k=0.2)
    sc.torus(tb, (0, 0, 1), 2.5, 0.24, colour=SV, k=0.06)
    for i in range(7):
        a = 2 * np.pi * (i + 0.5) / 7
        rad = np.array([np.cos(a), np.sin(a), 0])
        if np.dot(rad, unit(np.array([d[0], d[1], 0]))) > 0.8:
            continue  # leave the gun's petal open
        pts = [tb + rad * (2.3 + 0.7 * t * t) + np.array([0, 0, -0.2 + 2.6 * t]) for t in np.linspace(0, 1, 7)]
        carved_leaf(sc, pts, [unit(rad * 1.0 - np.array([0, 0, 0.3]))] * 7, 0.85, SV, vein=E["IVORY_DK"], th=0.14,
                    side_veins=False, k=0.08)
    repeater(sc, Lf(0, -1.6, 1.2), d, (0, 0, 1), ws=1.2)
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": tb + (0, 0, 1.5)})


def flank_filigree(sc, y0, y1, z, curls, n=15, x_out=9.0):
    """A filigree line probed along both flanks at height z, from y0 to y1, scroll curls at the given indices."""
    for s in (-1, 1):
        pts, nrms = probe(sc, [(s * x_out, y, z) for y in np.linspace(y0, y1, n)], [(-s, 0, 0)] * n)
        if len(pts) > 3:
            filigree(sc, pts, nrms, curls=[c for c in curls if c < len(pts) - 1])


def elf_car_b(sc):
    """Elven touring carriage: a long, low ivory hull swept like a seed pod, a silver keel curling up over its prow
    and its stern curling up like an unfurling frond; a cabin of green glass under three arches of living wood
    grown over it and knotted along the roof; leaf-shaped mudguards with silver midribs over tall spoked wheels;
    a great carved leaf down the bonnet, silver filigree scrolling along the flanks over a twined wooden sill,
    moonstone lamps cupped in silver leaves and the crescent on each door."""
    v_materials(sc)
    IV, WD, SV = E["IVORY"], E["WOOD"], E["SILVER"]
    r, w = 2.3, 1.0
    ys = (-6.6, 6.4)
    wheels(sc, (-4.6, 4.6), ys, r, w, 3.4, elven=True)
    loft(sc, [(-10.8, 0.5, 4.7, 0.5), (-9.6, 2.0, 4.55, 1.0), (-7.0, 3.1, 4.5, 1.3), (-3.0, 3.6, 4.6, 1.45),
              (2.0, 3.7, 4.7, 1.5), (6.5, 3.3, 4.8, 1.35), (9.2, 2.1, 5.1, 1.05), (10.6, 0.7, 5.6, 0.6)], IV,
         clip=((0, 0, -1), (0, 0, 3.15)), clipk=0.1)
    # the cabin: a dome of green glass with three arches of living wood grown over it, knotted along the roof
    cc, cr = np.array([0, 1.8, 5.7]), np.array([2.75, 4.4, 2.2])
    sc.ellipsoid(cc, cr, ES["glass"], k=0.15, mat="gloss", clip=((0, 0, -1), (0, 0, 5.3)), clipk=0.05)
    for j, y in enumerate((-1.5, 1.8, 5.0)):
        fy = np.sqrt(max(0.05, 1 - ((y - cc[1]) / cr[1]) ** 2))
        arch = [cc + np.array([cr[0] * fy * np.sin(a) * 1.04, y - cc[1], cr[2] * fy * np.cos(a) * 1.04])
                for a in np.linspace(-2.05, 2.05, 11)]
        living_wood(sc, arch, 0.34, 0.34, WD, strand=True, leaves=(5,) if j != 1 else (), leaf_size=0.8, seed=j)
    spine = [cc + np.array([0, cr[1] * np.sin(a) * 1.02, cr[2] * np.cos(a) * 1.03]) for a in np.linspace(-1.35, 1.6, 9)]
    spine += [np.array([0, 8.6, 6.2]), np.array([0, 10.0, 5.9])]
    living_wood(sc, spine, 0.3, 0.26, WD, leaves=(2, 6), seed=5)
    # bonnet: a great carved leaf, stem at the windscreen, tip at the prow, silver-veined
    pts, nrms = probe(sc, [(0, y, 14) for y in np.linspace(-2.6, -10.2, 18)], [(0, 0, -1)] * 18, lift=-0.02)
    carved_leaf(sc, pts, nrms, 1.5, WD, vein=SV, th=0.13, k=0.12)
    tail_curl(sc, (0, -10.3, 4.8), length=0.7, colour=SV, back=-1)  # prow: a silver keel curling up and over
    tail_curl(sc, (0, 10.0, 5.4), length=0.9, colour=IV)  # the stern frond
    for s in (-1, 1):
        for y in ys:  # leaf mudguards on grown brackets
            leaf_fender(sc, (s * 4.6, y, _vh().wheel_z(r)), r, w, E["NIGHT"], vein=SV)
            living_wood(sc, [(s * 2.8, y - 0.6, 4.0), (s * 3.8, y - 0.3, 4.6), (s * 4.3, y, 5.3)], 0.32, 0.26, WD,
                        strand=False)
        # the sill: a twined branch from wing to wing below the doors, grown into the hull on two brackets
        living_wood(sc, bez((s * 4.5, ys[0] + 3.3, 2.5), (s * 3.9, 0.0, 2.9), (s * 4.5, ys[1] - 2.6, 3.3), n=9),
                    0.34, 0.34, WD, leaves=(4,), seed=10 + s)
        for y in (-1.4, 1.8):
            living_wood(sc, [(s * 2.4, y, 3.9), (s * 3.3, y, 3.5), (s * 4.0, y + 0.2, 3.0)], 0.3, 0.26, WD,
                        strand=False)
        moon_lamp(sc, on_front(sc, (s * 2.1, -9.4, 4.9)), (s * 0.2, -1, 0.05), 0.45)
        crescent(sc, (s * 6.0, 0.4, 4.3), (s, 0, 0), size=0.8, colour=E["GOLD"])  # on each door
    flank_filigree(sc, -8.6, 8.6, 5.15, curls=(2, 4, 6, 9, 11, 13))
    _vh().ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": np.array((0, 1.8, 7.5))})


def elf_tanker_b(sc):
    """Elven tanker: a low ivory cab swept like a seed pod (a silver keel curling over its prow, a carved leaf down
    the bonnet, a canopy of green glass under two arches of living wood), drawing a long gourd-shaped vessel of
    ivory bound by flat carved hoops of grown wood each veined in silver, a great carved leaf laid down its back
    and the crescent on each flank; the filler is a silver bud of petals; six tall spoked wheels under leaf
    mudguards on a green chassis, filigree along the flanks, moonstone lamps, a frond curl at the tail."""
    vh = _vh()
    v_materials(sc)
    IV, WD, SV = E["IVORY"], E["WOOD"], E["SILVER"]
    r, w = 2.4, 1.1
    ys = (-9.4, 2.4, 8.8)
    wheels(sc, (-4.9, 4.9), ys, r, w, 3.8, elven=True)
    sc.box((0, 0.0, 4.4), (2.8, 12.0, 0.7), 0.4, E["NIGHT"], k=0.2)                                     # chassis
    # the cab
    loft(sc, [(-13.2, 0.5, 5.0, 0.5), (-12.2, 2.0, 5.0, 1.2), (-10.0, 3.4, 5.4, 1.9), (-7.5, 3.6, 5.8, 2.3),
              (-5.8, 3.0, 6.0, 2.2)], IV, clip=((0, 0, -1), (0, 0, 3.6)), clipk=0.1)
    cc, cr = np.array([0, -7.6, 7.2]), np.array([2.7, 2.2, 2.0])
    sc.ellipsoid(cc, cr, ES["glass"], k=0.15, mat="gloss", clip=((0, 0, -1), (0, 0, 7.0)), clipk=0.05)
    for j, y in enumerate((-8.6, -6.6)):
        fy = np.sqrt(max(0.05, 1 - ((y - cc[1]) / cr[1]) ** 2))
        arch = [cc + np.array([cr[0] * fy * np.sin(a) * 1.05, y - cc[1], cr[2] * fy * np.cos(a) * 1.05])
                for a in np.linspace(-1.8, 1.8, 9)]
        living_wood(sc, arch, 0.3, 0.3, WD, leaves=(4,) if j else (), leaf_size=0.75, seed=60 + j)
    pts, nrms = probe(sc, [(0, y, 14) for y in np.linspace(-9.6, -12.6, 10)], [(0, 0, -1)] * 10, lift=-0.02)
    if len(pts) > 3:
        carved_leaf(sc, pts, nrms, 1.1, WD, vein=SV, th=0.12, k=0.1)
    tail_curl(sc, (0, -12.8, 5.0), length=0.6, colour=SV, back=-1)
    # the vessel
    loft(sc, [(-4.4, 1.2, 8.0, 1.2), (-3.2, 3.0, 8.0, 3.0), (2.0, 3.5, 8.0, 3.4), (8.0, 3.3, 8.0, 3.2),
              (11.0, 2.4, 8.1, 2.4), (12.2, 0.8, 8.4, 0.8)], IV, clip=((0, 0, -1), (0, 0, 4.6)), clipk=0.15)
    for j, y in enumerate((-2.2, 2.0, 6.2, 9.8)):  # flat carved hoops of grown wood, silver-veined
        a_s = np.linspace(-2.3, 2.3, 15)
        hp_, hn_ = probe(sc, [(9 * np.sin(a), y, 8.0 + 9 * np.cos(a)) for a in a_s],
                         [(-np.sin(a), 0, -np.cos(a)) for a in a_s], lift=-0.05)
        if len(hp_) > 4:
            blade(sc, hp_, hn_, [0.45] * len(hp_), WD, th=0.2, k=0.12, noise=(0.02, 7, 1))
            filigree(sc, [p + n * 0.18 for p, n in zip(hp_, hn_)], hn_, r=0.07, curls=(4, len(hp_) - 5), size=0.4)
    pts, nrms = probe(sc, [(0, y, 16) for y in np.linspace(-3.4, 11.6, 22)], [(0, 0, -1)] * 22, lift=-0.02)
    pts = [p for p in pts if abs(p[1] - 4.0) > 1.6]
    for seg in ([p for p in pts if p[1] < 4.0], [p for p in pts if p[1] > 4.0]):  # leaves either side of the cap
        if len(seg) > 3:
            carved_leaf(sc, seg, [(0, 0, 1)] * len(seg), 1.0, E["NIGHT_LT"], vein=SV, th=0.12, k=0.1)
    cap = np.array([0, 4.0, 11.25])  # the filler: a bud of silver petals round a moonstone
    sc.cylinder(cap, (0, 0, 1), 0.9, 0.3, 0.1, SV, k=0.1)
    sc.sphere(cap + np.array([0, 0, 0.6]), 0.45, E["MOON"], k=0.05, mat="glow")
    for i in range(6):
        a = 2 * np.pi * i / 6
        rad = np.array([np.cos(a), np.sin(a), 0])
        bp = [cap + rad * (0.7 + 0.35 * t * t) + np.array([0, 0, 0.2 + 1.4 * t]) for t in np.linspace(0, 1, 5)]
        carved_leaf(sc, bp, [rad] * 5, 0.42, SV, th=0.1, k=0.05)
    tail_curl(sc, (0, 12.0, 8.0), length=0.8, colour=IV)
    for s in (-1, 1):
        for y in ys:
            leaf_fender(sc, (s * 4.9, y, vh.wheel_z(r)), r, w, E["NIGHT"], vein=SV)
            living_wood(sc, [(s * 2.4, y - 0.6, 4.6), (s * 3.8, y - 0.3, 4.9), (s * 4.6, y, 5.35)], 0.3, 0.26, WD,
                        strand=False)
        moon_lamp(sc, on_front(sc, (s * 1.9, -12.2, 5.0)), (s * 0.2, -1, 0.05), 0.42)
        crescent(sc, (s * 5.0, 4.1, 8.0), (s, 0, 0), size=1.1, colour=E["GOLD"])
        fp, fn = probe(sc, [(s * 9, y, 6.0) for y in np.linspace(-3.0, 11.0, 13)], [(-s, 0, 0)] * 13)
        if len(fp) > 3:
            filigree(sc, fp, fn, curls=(2, 4, 8, 10), size=0.45)
    vh.ground_cut(sc)
    from characters2 import _beast_fig
    return _beast_fig({"head": np.array((0, -7.6, 8.5))})


# ---------------------------------------------------------------- the hypnotist
VIOLET, VIOLET_LT, MAGENTA = "#9a5cff", "#e2c4ff", "#e05ad0"


def elf_hypnotist(sc):
    """Hypnotist of the host: a crescent moonstone on a long silver chain swung mid-arc from raised, pinching
    fingers; the other hand splayed toward the viewer, a violet spiral turning off the palm; violet light in her
    eyes, a violet ring round the swinging stone. Her rifle is slung across her back."""
    seed = 25
    f = elf(sc, seed, POISED, drop=0.5, lean=0.06, twist=-0.3, head_turn=0.15, head_tilt=0.12, female=True)
    sc.material("glow", VIOLET, VIOLET_LT, MAGENTA)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-2.0, -3.0, 4.4)), rot(f, (-0.2, -0.5, 0.3)), (0, 0, -1), "relaxed",
               pole=(-1, 0.3, -0.6))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.2, -5.4, 0.4)), (0.1, 0, 1), rot(f, (0, -1, 0)), "open",
               pole=(1, 0.3, -1))
    finish(sc, f, seed, head="bare")
    # pendulum: chain from the fingertips, swung out to the figure's left, mid-arc
    q = sc.surface(f.J["gripR"] - np.array([0, 0, 1.0]), (0, 0, 1), reach=2.5)  # underside of the pinching fingers
    top = (f.J["gripR"] if q is None else q) + np.array([0, 0, 0.12])
    sc.sphere(top, 0.26, E["SILVER"], k=0.05)  # the chain's end ring, held in the fingers
    sw = 0.5
    dn = np.array([-np.sin(sw), -0.12, -np.cos(sw)])  # swung out to her right, clear of the palm
    Lc = 6.2
    pts = [top + dn * t for t in np.linspace(0, Lc, 22)]
    for i, p in enumerate(pts[:-1]):  # links
        sc.capsule(p, pts[i + 1], 0.1, None, E["SILVER"], k=0.04)
        sc.sphere(p, 0.17, E["SILVER"], k=0.03)  # beaded links read as chain
    wc = top + dn * (Lc + 1.0)
    sc.torus(top + dn * (Lc + 0.15), unit(np.cross(dn, (0, 1, 0))), 0.3, 0.1, colour=E["GOLD"], k=0.03)
    crescent(sc, wc + dn * 0.3, (0, -1, 0), up=-dn, size=1.25, colour=E["SILVER"], star=False, probe=False)
    sc.sphere(wc, 0.75, VIOLET, k=0.06, mat="glow")
    sc.octa(wc, 0.55, 1.2, VIOLET_LT, k=0.04, mat="glow")
    sc.capsule(top + dn * Lc, wc, 0.16, None, E["SILVER"], k=0.04)
    sc.torus(wc, (0, 1, 0), 1.55, 0.1, colour=MAGENTA, k=0.03, mat="glow")              # ring round the stone
    for a in (0.0, np.pi / 2, np.pi, 1.5 * np.pi):
        sc.capsule(wc + np.array([np.cos(a), 0, np.sin(a)]) * 0.6, wc + np.array([np.cos(a), 0, np.sin(a)]) * 1.55,
                   0.1, None, MAGENTA, k=0.03, mat="glow")
    for k_, back in enumerate((1, 2)):  # ghosts of the swing: fading arcs back along the path, joined to the chain
        a0 = sw - 0.22 * back
        d0 = np.array([-np.sin(a0), -0.12, -np.cos(a0)])
        arc = [top + unit(dn + (d0 - dn) * t) * (Lc + 1.0) for t in np.linspace(0, 1, 6)]
        sc.chain(arc, [0.22, 0.2, 0.17, 0.14, 0.12, 0.1], VIOLET if k_ == 0 else VIOLET_LT, k=0.05, mat="glow")
    # spiral off the splayed palm, in a plane facing the viewer
    g = f.J["gripL"]
    c = (f.J["wristL"] + g) / 2 + np.array([0, -0.55, 0.35])
    ex, ez = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    sp = [c + (ex * np.cos(t) + ez * np.sin(t)) * (0.12 + 0.28 * t) + np.array([0, -0.08 * t, 0])
          for t in np.linspace(0, 3.4 * np.pi, 30)]
    sc.chain(sp, list(np.linspace(0.18, 0.1, 30)), VIOLET, k=0.04, mat="glow")
    sc.sphere(c, 0.3, VIOLET_LT, k=0.08, mat="glow")
    sc.capsule(c, (f.J["wristL"] + g) / 2, 0.2, None, VIOLET_LT, k=0.05, mat="glow")
    hp = f.hp
    fw, hx, hn = head_axes(f)
    for s_ in (-1, 1):  # violet light in the eyes
        sc.ellipsoid(hp(s_ * 0.52, -1.5, 0.0), (0.2, 0.1, 0.12), VIOLET, axes=(hx, fw), k=0.02, mat="glow")
    b = f.t(0, 2.6, 20.5)  # rifle slung across the back
    dd = unit(rot(f, (1, 0.1, 0.9)))
    sc.capsule(b - dd * 4.0, b + dd * 3.0, 0.28, 0.22, E["WOOD"], k=0.05)
    sc.capsule(b + dd * 2.0, b + dd * 6.5, 0.17, None, E["SILVER"], k=0.04)
    sc.capsule(f.t(1.4, -1.6, 23.5), f.t(-1.6, -1.5, 18.6), 0.12, None, E["LEATHER"], k=0.04)  # sling
    return f


# ---------------------------------------------------------------- the death-mage
GHOST, GHOST_LT, BONE, BONE_DK = "#6cff8e", "#d6ffdf", "#ddd2b8", "#b5a786"


def elf_necromancer(sc):
    """Death-mage of the host in a deep green hooded robe: a tall staff of carved bone bound in silver, crowned
    with a silver crescent and bone tines round a spectral green orb; a small skull hangs in the air beside the
    head of the staff, joined to it by a trailing green wisp. The free hand is raised, green light curling off it."""
    from bards import skull
    seed = 31
    f = elf(sc, seed, POISED, drop=0.4, lean=0.05, twist=-0.15, head_turn=0.2, head_tilt=0.08, build="slim",
            robe=E["NIGHT_DK"], split=False, hem=3.3)
    sc.material("glow", GHOST, GHOST_LT)
    fw = rot(f, (0, -1, 0))
    side = rot(f, (1, 0, 0))
    gs = f.J["shoulderL"] + rot(f, (1.6, -2.4, 0.4))
    mr.grip_on(f, L, gs, (0.04, -0.06, 1), rot(f, (-1, 0, 0)), pole=(1, 0.3, -1))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.8, -4.0, 1.8)), rot(f, (0, -0.4, 1)), rot(f, (0, -1, 0.2)), "open",
               pole=(-1, 0.3, -0.8))
    sleeves(sc, f, colour=E["NIGHT_DK"], to=0.85)
    for sd in (R, L):
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        sc.torus(el + (wr - el) * 0.85, wr - el, 0.75, 0.16, colour=E["SILVER"], k=0.05)
    belt(sc, f, z=17.8)
    for x in (-1.0, 1.0):  # bone-pale stole
        ribbon(sc, f, [(x * 1.1, 23.6), (x * 1.0, 21.0), (x * 0.95, 18.0), (x * 0.95, 15.0), (x * 0.95, 12.0),
                       (x * 0.95, 9.0), (x * 0.95, 6.5)], 0.8, BONE, thick=0.09)
    cloak(sc, f, z0=4.0, r0=5.0)
    hood(sc, f, seed, colour=E["NIGHT_DK"])
    hx = head_axes(f)[1]
    for s_ in (-1, 1):  # green light in the eyes under the hood
        sc.ellipsoid(f.hp(s_ * 0.52, -1.5, 0.0), (0.2, 0.1, 0.12), GHOST, axes=(hx, fw), k=0.02, mat="glow")
    # the staff: carved bone, ridged like a spine, bound in silver
    g = f.J["gripL"]
    lo, hi = np.array([g[0], g[1], 3.3]), np.array([g[0], g[1], 33.0])
    sc.capsule(lo, hi, 0.26, 0.2, BONE, k=0.04)
    for z in np.arange(5.0, 32.5, 1.5):
        if abs(z - g[2]) > 1.2:
            sc.torus(np.array([g[0], g[1], z]), (0, 0, 1), 0.27, 0.08, colour=BONE_DK, k=0.03)
    for z in (g[2] + 1.0, g[2] - 1.0, 31.6):
        sc.torus(np.array([g[0], g[1], z]), (0, 0, 1), 0.3, 0.09, colour=E["SILVER"], k=0.02)
    top = hi + np.array([0, 0, 1.6])
    crescent(sc, top, fw, size=1.7, colour=E["SILVER"], star=False, probe=False)
    for x in (-1, 1):  # bone tines curling up inside the crescent
        sc.chain([hi, hi + side * x * 0.7 + np.array([0, 0, 1.0]), hi + side * x * 0.55 + np.array([0, 0, 2.3])],
                 [0.18, 0.13, 0.05], BONE, k=0.05)
    sc.capsule(hi, top, 0.2, None, E["SILVER"], k=0.05)
    sc.sphere(top, 0.62, GHOST, k=0.05, mat="glow")
    # the skull wisp: a small skull hanging in the air off the staff head, trailing green light back to the orb
    sk = top + side * 2.1 + fw * 0.6 + np.array([0, 0, 1.3])
    skull(sc, sk, fw + side * 0.3, (0, 0, 1), s=0.6)
    sv = unit(np.cross(unit(fw + side * 0.3), (0, 0, 1)))
    for x in (-1, 1):
        sc.sphere(sk + unit(fw + side * 0.3) * 0.45 + sv * x * 0.22, 0.13, GHOST_LT, k=0.02, mat="glow")
    tail = [sk - np.array([0, 0, 0.45]), (sk + top) / 2 + side * 0.4 - np.array([0, 0, 0.9]), top + side * 0.3]
    sc.chain(tail, [0.32, 0.2, 0.16], GHOST, k=0.08, mat="glow")
    for j in range(3):  # wisps curling off the skull
        a = sk + np.array([0, 0, 0.3])
        wisp(sc, a, a + np.array([0.4 * (j - 1), 0.3, 1.4 + 0.3 * j]), (GHOST, GHOST_LT)[j % 2], seed=90 + j,
             curl=0.5, r0=0.13, r1=0.08)
    # green light curling up off the raised palm
    c = f.J["gripR"] + fw * 0.6 + np.array([0, 0, 0.3])
    sc.sphere(c, 0.42, GHOST_LT, k=0.1, sharp=0.6, mat="glow")
    sc.capsule(f.J["gripR"], c, 0.18, None, GHOST, k=0.05, mat="glow")
    for j in range(4):
        wisp(sc, c, c + np.array([0.5 * np.cos(j * 1.6), 0.5 * np.sin(j * 1.6), 2.0 + 0.4 * (j % 2)]),
             (GHOST, GHOST_LT)[j % 2], seed=95 + j, curl=0.45, r0=0.14, r1=0.09)
    necro_bones(sc, f, seed)
    return f


def long_bone(sc, a, b, r=0.22, colour=None):
    """A long bone: a shaft with knobbed ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    colour = colour or BONE
    ax = unit(b - a)
    u_, _ = perp_frame(ax)
    sc.capsule(a, b, r, r, colour, k=0.05)
    for e, s in ((a, 1), (b, -1)):
        for o in (-1, 1):
            sc.sphere(e + u_ * o * r * 0.8 + ax * s * r * 0.3, r * 1.25, colour, k=0.08)


def necro_bones(sc, f, seed):
    """Bones about the death-mage: rib spurs over each shoulder, a vertebra necklace with a skull, skulls and
    finger bones strung from the belt, bones hung from the staff's crescent, a skull and bones in the turf."""
    from bards import skull
    fw, bk, side = rot(f, (0, -1, 0)), rot(f, (0, 1, 0)), rot(f, (1, 0, 0))
    # rib spurs: three ribs arching over each shoulder, front to back
    for sd in (R, L):
        sh = f.J["shoulder" + sd]
        for j in range(3):
            o = np.array([0.0, 0.0, 0.0]) + side * sgn(sd) * (-0.55 + 0.6 * j)
            pts = []
            for a in np.linspace(-1.25, 1.25, 7):
                p = sh + o + fw * 2.2 * np.sin(a) + np.array([0, 0, 2.2 * np.cos(a) - 0.6])
                q = sc.surface(p + (p - sh - o) * 2.0, -(p - sh - o), reach=6)
                if q is not None and np.linalg.norm(q - p) < 0.9:  # not caught on the standing collar
                    pts.append(q + unit(q - sh - o) * 0.15)
            if len(pts) > 3:
                sc.chain(pts, [0.2 - 0.012 * abs(i - 3) for i in range(len(pts))], (BONE, BONE_DK)[j % 2], k=0.05)
    # a necklace of vertebrae round the throat, a skull at the breastbone
    nk = []
    for t in np.linspace(-1, 1, 11):
        q = sc.surface(f.t(1.7 * t, -6, 22.0 + 1.6 * t * t), bk, reach=8)
        if q is not None:
            nk.append(q - bk * 0.15)
    for i, p in enumerate(nk):
        sc.ellipsoid(p, (0.24, 0.2, 0.17), (BONE, BONE_DK)[i % 2], k=0.04)
    if nk:
        sk0 = nk[len(nk) // 2] - np.array([0, 0, 0.6]) + fw * 0.2
        skull(sc, sk0, fw, (0, 0, 1), s=0.42)
    # skulls and finger bones strung from the belt
    for x, s_ in ((-2.0, 0.5), (-0.9, 0.42), (2.1, 0.46)):
        q = sc.surface(f.t(x, -6, 16.9), bk, reach=8)
        if q is None:
            continue
        sc.capsule(q + np.array([0, 0, 0.6]), q - np.array([0, 0, 0.3]), 0.08, None, E["LEATHER"], k=0.03)
        skull(sc, q - np.array([0, 0, 0.85]) + fw * 0.3, fw + side * x * 0.15, (0, 0, 1), s=s_)
    for j in range(5):  # finger bones on a thong at the left hip
        q = sc.surface(f.t(1.2 + 0.25 * j, -6, 17.2), bk, reach=8)
        if q is not None:
            sc.capsule(q, q - np.array([0, 0, 0.9 + 0.25 * (j % 2)]) + fw * 0.15, 0.1, 0.08, BONE, k=0.03)
    # bones hung from the crescent's horns
    g = f.J["gripL"]
    top = np.array([g[0], g[1], 34.6])
    for x in (-1, 1):
        horn = top + side * x * 1.3 + np.array([0, 0, 0.95])
        prev = horn
        for j in range(4):  # a string of vertebrae
            p = horn - np.array([0, 0, 0.45 * (j + 1)])
            sc.capsule(prev, p, 0.06, None, E["LEATHER"], k=0.02)
            sc.ellipsoid(p, (0.2, 0.2, 0.14), (BONE, BONE_DK)[j % 2], k=0.03)
            prev = p
        sc.capsule(prev, prev - np.array([0, 0, 1.1]), 0.11, 0.09, BONE, k=0.03)
    # in the turf: a skull half sunk, crossed long bones and a broken ribcage
    with sc.part("base"):
        skull(sc, np.array([3.6, -4.6, 3.35]), (-0.3, -1, 0.3), (0, 0.2, 1), s=0.8)
        long_bone(sc, (-5.6, -2.4, 3.15), (-2.6, -4.8, 3.2), r=0.24)
        long_bone(sc, (-5.2, -5.0, 3.2), (-3.0, -2.0, 3.35), r=0.2)
        rc = np.array([4.6, 3.6, 3.0])
        sc.capsule(rc + (-1.6, 0, 0.2), rc + (1.6, 0, 0.2), 0.22, 0.18, BONE_DK, k=0.05)  # spine
        for i in range(5):
            y0 = -1.3 + 0.65 * i
            for s in (-1, 1):
                pts = [rc + (y0, 0, 0.2), rc + (y0 + 0.2, s * 1.1, 0.9 - 0.08 * i), rc + (y0 + 0.4, s * 1.7, 0.1)]
                sc.chain(pts, [0.13, 0.12, 0.09], BONE, k=0.04)


# ---------------------------------------------------------------- the artificer
def armillary(sc, A, r=2.4):
    """Silver armillary on a slender column: three crossed rings, a polar axis, a moonstone core."""
    A = np.asarray(A, float)
    S, G = E["SILVER"], E["GOLD"]
    with sc.part("base"):
        sc.cylinder((A[0], A[1], 3.35), (0, 0, 1), 1.3, 0.35, 0.15, S, k=0.1)
    sc.capsule((A[0], A[1], 3.5), A - (0, 0, r - 0.1), 0.3, 0.22, S, k=0.05)
    sc.cylinder(A - (0, 0, r + 0.2), (0, 0, 1), 0.45, 0.25, 0.08, G, k=0.05)
    sc.torus(A, (0, 1, 0), r, 0.16, colour=S, k=0.04)                         # meridian
    sc.torus(A, unit((0.35, 0, 1)), r * 0.92, 0.14, colour=G, k=0.04)          # ecliptic
    sc.torus(A, unit((1, 0.2, 0.3)), r * 0.82, 0.13, colour=S, k=0.04)
    ax = unit((0.15, 0.1, 1))
    sc.capsule(A - ax * r, A + ax * (r + 0.6), 0.12, None, S, k=0.03)          # polar axis
    sc.sphere(A + ax * (r + 0.7), 0.22, G, k=0.03)
    sc.sphere(A, 0.7, E["MOON"], k=0.05, mat="glow")
    sc.sphere(A + np.array([1.2, -0.6, 0.9]) * 0.95, 0.28, E["GOLD"], k=0.03)  # a planet on its arm
    sc.capsule(A, A + np.array([1.2, -0.6, 0.9]) * 0.95, 0.08, None, S, k=0.02)


def clock_bird(sc, p, yaw=2.4):
    """A small silver mechanical bird standing on the base, wings half open, moonstone eye."""
    with sc.part("base"):
        p = np.asarray(p, float)
        fw = np.array([np.cos(yaw), np.sin(yaw), 0.0])
        lt = np.cross((0, 0, 1), fw)
        b = p + np.array([0, 0, 1.6])
        for s_ in (-1, 1):
            sc.capsule(p + lt * s_ * 0.3, b + lt * s_ * 0.25 - np.array([0, 0, 0.3]), 0.1, None, E["SILVER_DK"], k=0.02)
            sc.box(p + lt * s_ * 0.3 + fw * 0.2, (0.15, 0.4, 0.06), 0.03, E["SILVER_DK"], axes=(lt, fw), k=0.02)
        sc.ellipsoid(b, (0.6, 0.95, 0.6), E["SILVER"], axes=(lt, fw), k=0.1)
        h = b + fw * 0.85 + np.array([0, 0, 0.6])
        sc.sphere(h, 0.42, E["SILVER"], k=0.1)
        sc.capsule(h + fw * 0.3, h + fw * 0.9 - np.array([0, 0, 0.1]), 0.14, 0.03, E["GOLD"], k=0.02)
        for s_ in (-1, 1):
            sc.sphere(h + lt * s_ * 0.3 + fw * 0.15, 0.12, E["MOON"], k=0.02, mat="glow")
            w0 = b + lt * s_ * 0.5 + np.array([0, 0, 0.2])
            sc.box(w0 + lt * s_ * 0.6 - fw * 0.3 + np.array([0, 0, 0.5]), (0.7, 0.45, 0.06), 0.03, E["SILVER"],
                   axes=(unit(lt * s_ + np.array([0, 0, 0.6])), fw), k=0.04)
        sc.box(b - fw * 1.1 + np.array([0, 0, 0.1]), (0.35, 0.6, 0.05), 0.03, E["GOLD"], axes=(lt, unit(-fw + (0, 0, 0.3))),
               k=0.03)                                                                                       # tail
        sc.cylinder(b + lt * 0.62, lt, 0.22, 0.06, 0.02, E["GOLD"], k=0.02)  # winding key boss
        sc.capsule(b + lt * 0.66, b + lt * 1.0, 0.06 * 2, None, E["GOLD"], k=0.02)


def elf_engineer(sc):
    """Artificer of the host bent over a silver armillary on its column, steadying a ring with one hand and
    trimming the moonstone core with a long calibrating key; jeweller's loupes over one eye, the other flipped up;
    a roll of fine tools at the hip, a clockwork bird on the base. Rifle slung across the back."""
    seed = 26
    f = elf(sc, seed, POISED, drop=1.0, lean=0.24, twist=0.15, head_turn=0.1, head_tilt=0.35, build="avg")
    sc.material("clear", "#e2f5dc")
    A = np.array([0.8, -5.6, 17.0])
    armillary(sc, A)
    mr.grip_on(f, L, A + np.array([2.4, 0, 0.3]), (0, 0, 1), (-1, 0, 0), pole=(1, 0.3, -0.8))
    tgt = A + np.array([-2.6, 1.6, 1.6])
    h = unit(A - tgt)
    mr.grip_on(f, R, tgt, h, (0, 0, 1), pole=(-1, 0.4, -0.6))
    g = f.J["gripR"]
    sc.capsule(g - h * 0.9, g + h * 0.6, 0.26, 0.24, E["WOOD"], k=0.04)                      # key handle
    sc.capsule(g + h * 0.6, g + h * 2.4, 0.13, 0.1, E["SILVER"], k=0.03)
    sc.torus(g + h * 2.45, h, 0.22, 0.08, colour=E["GOLD"], k=0.02)                         # forked tip
    finish(sc, f, seed, head="bare", cloak_="short", arm_kw=dict(pauldrons=False))
    hp, hc = f.hp, f.J["head"]
    fw, hx, hn = head_axes(f)
    sc.torus(hp(0, 0.1, 0.55), hn, 1.62, 0.14, Rv=1.85, colour=E["LEATHER"], k=0.05)          # loupe band
    lens = hp(-0.52, -2.0, 0.02)
    sc.cylinder(lens, fw, 0.48, 0.42, 0.1, E["GOLD"], k=0.04)
    sc.cylinder(lens + fw * 0.4, fw, 0.36, 0.08, 0.04, "#e2f5dc", k=0.02, mat="clear")
    sc.capsule(lens - hx * 0.4, hp(-1.55, -0.4, 0.45), 0.12, None, E["GOLD"], k=0.03)
    up_l = hp(0.55, -1.7, 1.15)
    sc.cylinder(up_l, unit(fw + hn * 1.4), 0.4, 0.3, 0.08, E["GOLD"], k=0.04)                 # second loupe flipped up
    sc.capsule(up_l + hx * 0.4, hp(1.55, -0.4, 0.5), 0.12, None, E["GOLD"], k=0.03)
    hip = f.J["hipR"]
    c = hip + rot(f, (-1.2, -1.3, -0.7))
    ax = unit(rot(f, (0.35, -1, 0)))
    sc.capsule(c - ax * 1.4, c + ax * 1.4, 0.62, 0.62, E["LEATHER"], k=0.1)                   # tool roll
    sc.torus(c, ax, 0.66, 0.08, colour=E["GOLD"], k=0.02)
    for i, t in enumerate(np.linspace(-1.1, 1.1, 5)):
        b0 = c + ax * t + np.array([0, 0, 0.4])
        tip = b0 + np.array([0.1 * (i - 2), 0, 1.4])
        sc.capsule(b0, tip, 0.17, 0.15, (E["WOOD"], E["SILVER"], E["WOOD_DK"], E["SILVER"], E["WOOD"])[i], k=0.03)
        sc.sphere(tip, 0.2 if i % 2 else 0.14, (E["SILVER"], E["GOLD"])[i % 2], k=0.03)
    sc.capsule(c - ax * 0.8 + np.array([0, 0, 0.5]), f.J["hipR"] + rot(f, (0.4, -1.4, 1.1)), 0.12, None,
               E["LEATHER"], k=0.04)
    # rifle slung across the back, laid on the outside of the cape (probed off its surface so no part of it
    # runs inside the cloth), the sling over the left shoulder and down across the chest
    b = f.t(0, 2.7, 20.5)
    dd = unit(rot(f, (1, 0.1, 0.9)))
    bk = rot(f, (0, 1, 0))
    need = 0.0
    for t in np.linspace(-4.2, 6.6, 19):
        p = b + dd * t
        q = sc.surface(p + bk * 6, -bk, reach=7)
        if q is not None:
            need = max(need, float(np.dot(q - p, bk)) + 0.34)
    b = b + bk * need
    sc.capsule(b - dd * 4.0, b + dd * 3.0, 0.3, 0.24, E["WOOD"], k=0.05)
    sc.box(b - dd * 3.6 + bk * 0.05, (0.3, 0.55, 0.32), 0.12, E["WOOD"], axes=(unit(np.cross(dd, bk)), dd), k=0.08)
    sc.capsule(b + dd * 2.0, b + dd * 6.5, 0.17, None, E["SILVER"], k=0.04)
    for t in (-2.4, 1.6):
        sc.torus(b + dd * t, dd, 0.3, 0.07, colour=E["GOLD"], k=0.02)
    s0, s1 = b - dd * 3.0, b + dd * 2.6  # the sling: rifle to shoulder, over it and down the front
    shL = f.J["shoulderL"]
    over = sc.surface(shL + np.array([0, 0, 5.0]), (0, 0, -1), reach=6)
    over = (over if over is not None else shL + np.array([0, 0, 1.0])) + np.array([0, 0, 0.12])
    sc.chain([s1, over + bk * 0.6, over], [0.12] * 3, E["LEATHER"], k=0.04)
    diag = [sc.surface(f.t(1.7 - 2.9 * t, -2.9, 23.6 - 4.6 * t), rot(f, (0, 1, 0)), reach=3)
            for t in np.linspace(0, 1, 8)]
    diag = [over] + [q - bk * 0.1 for q in diag if q is not None]
    if len(diag) > 2:
        sc.chain(diag, [0.12] * len(diag), E["LEATHER"], k=0.04)
    clock_bird(sc, (5.6, 3.6, 3.0))
    return f


ELF_ARMY = {
    "elf_rifleman": elf_rifleman, "elf_kneeling": elf_kneeling, "elf_officer": elf_officer,
    "elf_sergeant": elf_sergeant, "elf_gunner": elf_gunner, "elf_sniper": elf_sniper, "elf_scout": elf_scout,
    "elf_grenadier": elf_grenadier, "elf_shotgunner": elf_shotgunner, "elf_sword_pistol": elf_sword_pistol,
    "elf_medic": elf_medic, "elf_radio": elf_radio, "elf_axe": elf_axe, "elf_cursed_blade": elf_cursed_blade,
    "elf_psycho": elf_psycho, "elf_chaplain": elf_chaplain, "elf_bard": elf_bard,
    "elf_druid": elf_druid, "elf_martial": elf_martial, "elf_bearer": elf_bearer, "elf_flamer": elf_flamer,
    "elf_emplacement": elf_emplacement, "elf_cavalry": elf_cavalry, "elf_ghillie": elf_ghillie,
    "elf_hypnotist": elf_hypnotist, "elf_engineer": elf_engineer, "elf_necromancer": elf_necromancer,
}


def _vehicle(fn):
    def build(sc):
        return _vh()._mk(fn)(sc)
    build.__doc__ = fn.__doc__
    return build


for _k, _fn in (("tank", elf_tank_b), ("jeep", elf_jeep_b), ("apc", elf_apc_b), ("car", elf_car_b),
                ("tanker", elf_tanker_b)):
    ELF_ARMY["elf_" + _k] = _vehicle(_fn)
