"""The Legion: twelve urban-fantasy soldiers c.1930 in matching brown service dress with reddish armour pads,
brimmed steel helmets (peaked caps for officer and bearer) and a spread of period kit. Companion to
characters.soldier. Shared pieces: dress_body / dress_arms (uniform), helmet / cap / gas_mask, and a weapon
family (rifle, smg, lmg, flamer, revolver, stick grenade, trench club). Poses use squad.hold / place_hand."""
import numpy as np

from body import Figure, base, sgn, R, L, base_part
from scene import unit, perp_frame, rot_point
from squad import cross_patch, hold, place_hand, low_ready, aimed, anchor, STAND, AIM, WIDE, ATTN, KNEEL, KNEEL_DROP
from characters2 import sword, mantle

C = dict(SKIN=("#b98a60", "#e0b48e", "#7a5034", "#d9a679", "#9a6a46"), HAIR="#1a1512",
         WOOL="#6b4a2b", WOOL_DK="#523720", TROUSERS="#564432", KHAKI="#7a6244", LEATHER="#4e2f1a", BOOT="#2a1c14",
         BRASS="#c49a3a",
         STEEL="#5c6066", WOOD="#6e4524", RED="#8c2a22", ARCANE="#3fc6b4", PAD="#9a3f2a", PAD_DK="#62251a",
         HELM="#5a5040", GLASS="#24303a", FLAME="#ff8a2a", WHITE="#e8e4d8", STONE="#6e2620")


def materials(sc):
    sc.material("metal", C["BRASS"], C["STEEL"])
    sc.material("glow", C["ARCANE"], C["FLAME"])
    sc.material("leather", C["LEATHER"], C["PAD"], C["PAD_DK"])
    sc.material("gloss", C["BOOT"], C["GLASS"])
    sc.material("satin", C["WOOD"], C["RED"], C["HELM"], "#2f4f8a", "#d8c36a")


@base_part
def legion_base(sc, seed, radius=10.5):
    rng = np.random.default_rng(100 + seed)
    rocks = [(rng.uniform(-8, 8), rng.choice([-1, 1]) * rng.uniform(4, 8), rng.uniform(1.0, 1.6), rng.uniform(0.8, 1.2),
              0.3) for _ in range(2)]
    base(sc, ground="#55524d", rock="#7a756d", rocks=rocks, radius=radius)
    a = rng.uniform(-0.4, 0.4)
    sc.box((0, 2.0, 3.05), (7.0, 2.4, 0.12), 0.05, "#6a665f", axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)),
           k=0.05)  # flagstones


def soldier(sc, seed, legs=STAND, drop=0.0, skin=0, **kw):
    materials(sc)
    legion_base(sc, seed)
    f = Figure(sc, C["SKIN"][skin % len(C["SKIN"])], build="avg", drop=drop, **kw)
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft)
    if legs is KNEEL:
        sc.ellipsoid(np.array(legs[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), C["TROUSERS"], k=0.4)
    return f


def dress_body(sc, f, cross_strap=True, pouches=True, breeches=1.0):
    """Breeches, puttees, boots, tunic with skirts, collar tabs, buttons, pocket flaps, Sam Browne belt.
    breeches: how far the riding-breeches flare out over the thigh (0 = straight trousers)."""
    W, WD, T = C["WOOL"], C["WOOL_DK"], C["TROUSERS"]
    f.trousers(T, thick=0.22, to=0.35)
    for sd in (R, L):
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        if breeches:  # a modest flare: a big one made the thighs read as chicken legs over thin puttees
            sc.ellipsoid(hip + (kn - hip) * 0.45 + (sgn(sd) * 0.3 * breeches, 0, 0),
                         (0.9 + 0.15 * breeches, 0.9 + 0.12 * breeches, 1.9), T, k=0.6, sharp=0.75)
        ax = unit(kn - an)
        for t in np.linspace(0.12, 0.78, 8):
            sc.torus(an + (kn - an) * t, unit(ax + (0.18 if (t * 10) % 2 < 1 else -0.18, 0.12, 0)), 0.62 + 0.3 * t, 0.13,
                     colour=C["KHAKI"], sharp=0.85, k=0.12)
    f.boots(C["BOOT"], height=0.14)
    f.torso(colour=W, chest=False)
    f.shirt(W, thick=0.2, noise=(0.025, 4, 0))
    s0, s1 = f.t(0, 0.1, 14.6), f.t(0, 0.1, 17.8)  # skirts follow the torso's lean, not the vertical
    sc.cone(s0[0], s0[1], s0[2], s1[2], 2.55, 2.3, W, folds=5, famp=0.08, shell=0.16, expo=1.0, k=0.3,
            lean=(s1[0] - s0[0], s1[1] - s0[1]))
    sc.torus(f.t(0, 0.3, 24.3), (0, 0.15, 1), 1.0, 0.32, Rv=0.95, colour=W, k=0.2)
    for sx in (-1, 1):
        sc.box(f.t(sx * 0.6, -0.55, 24.2), (0.22, 0.08, 0.17), 0.05, C["RED"], k=0.05, sharp=1.0)

    def front(x, z, out=0.0):
        q = sc.surface(f.t(x, -5, z))
        return None if q is None else q + (0, -out, 0)
    for z in (23.0, 21.8, 20.6, 19.4, 18.3):
        q = front(0.0, z, 0.02)
        if q is not None:
            sc.sphere(q, 0.15, C["BRASS"], sharp=1.0, k=0.03)
    for sx in (-1, 1):
        q = front(sx * 1.25, 22.4, 0.05)
        if q is not None:
            sc.box(q, (0.6, 0.1, 0.26), 0.06, WD, k=0.06)
            sc.sphere(q + (0, -0.1, -0.05), 0.12, C["BRASS"], sharp=1.0, k=0.03)
    c = f.belt(17.6, C["LEATHER"], C["BRASS"], thick=0.34)
    if cross_strap:
        sc.torus(f.t(0, 0.2, 21.0), unit((-0.6, 0.02, 0.8)), 2.95, 0.12, Rv=1.95, colour=C["LEATHER"], k=0.08)
    if pouches:
        for p in ((-1.6, -1.25, -0.45), (1.6, -1.25, -0.45)):
            sc.box(c + p, (0.42, 0.28, 0.42), 0.12, C["LEATHER"], k=0.08)
            sc.sphere(c + p + (0, -0.3, 0.25), 0.07, C["BRASS"], sharp=1.0, k=0.02)
    for sd in (R, L):  # tassets and knee cops
        hip, kn = f.J["hip" + sd], f.J["knee" + sd]
        dwn = unit((sgn(sd) * 0.12, -0.25, -1))
        top = sc.surface(hip + (sgn(sd) * 1.0, -5, 0.3))
        if top is not None:
            top = top + (0, -0.15, 0)
            sc.box(top + dwn * 1.25, (0.9, 1.25, 0.1), 0.08, C["PAD"], axes=(unit((1, sgn(sd) * 0.5, 0)), dwn), k=0.15,
                   sharp=0.95)
            sc.sphere(top + dwn * 0.35, 0.12, C["STEEL"], sharp=1.0, k=0.03)
        sc.ellipsoid(kn + (0, -0.45, 0.1), (0.95, 0.7, 1.1), C["PAD"], shell=0.13, k=0.12, sharp=0.95,
                     clip=((0, 1, 0), kn + (0, -0.15, 0)), clipk=0.08)
    return c


def dress_arms(sc, f, armband=None, sigil=True, bare=(), follow=()):
    """Sleeves, two-lame pauldrons, bracers, epaulettes. Call after the arms are posed.
    bare: sides whose sleeve is rolled up past the elbow (no bracer).
    follow: sides whose arm is raised high; their pauldron turns with the upper arm instead of sitting level
    (a level pad pokes through an arm lifted to the head)."""
    for sd in (R, L):
        f.sleeve(sd, C["WOOL"], thick=0.1, to=0.12 if sd in bare else 0.9, cuff=C["WOOL_DK"])
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        if sd in follow:  # small pad strapped on the outside of the upper arm, following it
            a_ = unit(el - sh)
            o_ = ortho_(a_, np.array([sgn(sd), 0, 0.3]))
            sc.ellipsoid(sh + a_ * 0.9 + o_ * 0.55, (1.05, 1.05, 1.45), C["PAD"], axes=perp_frame(a_), shell=0.12,
                         k=0.12, sharp=0.95, clip=(-o_, sh + o_ * 0.1), clipk=0.08)
            sc.ellipsoid(sh + a_ * 1.9 + o_ * 0.5, (0.95, 0.95, 0.8), C["PAD_DK"], axes=perp_frame(a_), shell=0.12,
                         k=0.1, sharp=0.95, clip=(-o_, sh + a_ * 1.9 + o_ * 0.05), clipk=0.08)
        else:
            o = np.array([sgn(sd), 0, 0])
            sc.ellipsoid(sh + o * 0.45 + (0, 0, 0.1), (1.5, 1.45, 1.05), C["PAD"], shell=0.12, k=0.12, sharp=0.95,
                         clip=((0, 0, -1), sh + (0, 0, -0.15)), clip2=(-o, sh - o * 0.55), clipk=0.08)
            sc.ellipsoid(sh + o * 0.6 + (0, 0, -0.35), (1.45, 1.4, 1.1), C["PAD_DK"], shell=0.12, k=0.1, sharp=0.95,
                         clip=((0, 0, -1), sh + (0, 0, -0.85)), clip2=((0, 0, 1), sh + (0, 0, -0.1)), clipk=0.08)
        a = unit(wr - el)
        if sd in bare:
            continue
        sc.ellipsoid(el + (wr - el) * 0.45, (0.85, 0.85, 0.36 * np.linalg.norm(wr - el)), C["PAD"], axes=perp_frame(a),
                     shell=0.1, k=0.1, sharp=0.95)
        for t in (0.25, 0.65):
            sc.torus(el + (wr - el) * t, a, 0.92 - 0.12 * t, 0.07, colour=C["LEATHER"], k=0.04, sharp=1.0)
        top = sc.surface(sh + (-sgn(sd) * 0.3, 0, 4), (0, 0, -1))
        if top is not None:
            sc.box(top, (0.95, 0.42, 0.1), 0.06, C["WOOL_DK"], k=0.15)
            sc.sphere(top + (sgn(sd) * 0.5, 0, 0.1), 0.13, C["BRASS"], sharp=1.0, k=0.03)
    if armband:  # left upper arm
        sh, el = f.J["shoulderL"], f.J["elbowL"]
        a = unit(el - sh)
        c = sh + (el - sh) * 0.55
        sc.torus(c, a, 1.0, 0.22, colour=armband, k=0.08)
        q = sc.surface(c + np.array([0, -3, 0]), (0, 1, 0))
        if q is not None and sigil:
            sc.sphere(q, 0.18, C["STONE"], k=0.02, sharp=1.0)  # a plain stone stud on the armband


def ortho_(a, b):
    """b made perpendicular to unit a, unit length."""
    b = np.asarray(b, float)
    return unit(b - a * np.dot(b, a))


# ---------------------------------------------------------------- headgear
def helmet(sc, f, tip=None):
    """Brimmed steel helmet with a chinstrap. The default brim is world-level (fine on a level head); pass tip
    (radians, + pushes the helmet back off the brow) to seat the whole helmet on a pitched head instead."""
    hp, H = f.hp, C["HELM"]
    f.head()
    f.brows(C["HAIR"], 0.9)
    up = unit(hp(0, 0, 1) - f.J["head"])
    c = hp(0, 0.1, 0.75)
    if tip is None:
        sc.ellipsoid(c + up * 0.15, (1.85, 1.95, 1.2), H, k=0.15, sharp=0.97, clip=(-up, c - up * 0.1), clipk=0.05)
        sc.brim(c, 2.75, 0.1, droop=0.06, wave=0.0, colour=H, k=0.1)
    else:  # the helmet follows the head, tipped back about the head's side axis so the brim clears the face
        hx = unit(hp(1, 0, 0) - f.J["head"])
        fw = unit(np.cross(hx, up))
        up = unit(up * np.cos(tip) - fw * np.sin(tip))
        fw = unit(np.cross(hx, up))
        c = hp(0, 0.1, 0.85) + fw * 0.05
        sc.ellipsoid(c + up * 0.15, (1.85, 1.95, 1.2), H, axes=(hx, fw), k=0.15, sharp=0.97,
                     clip=(-up, c - up * 0.1), clipk=0.05)
        sc.cylinder(c, up, 2.5, 0.1, 0.08, H, k=0.1)  # the brim, oriented with the helmet, drooping at the edge
        sc.torus(c - up * 0.12, up, 2.55, 0.12, colour=H, k=0.12)
    sc.torus(c + up * 0.05, up, 1.82, 0.08, Rv=1.92, colour=C["STEEL"], k=0.04)
    sc.capsule(hp(-1.35, -0.2, -0.3), hp(0, -1.0, -1.85), 0.07, None, C["LEATHER"], k=0.04)
    sc.capsule(hp(1.35, -0.2, -0.3), hp(0, -1.0, -1.85), 0.07, None, C["LEATHER"], k=0.04)
    if tip is None:
        q = sc.surface(hp(0, -4, 1.0), unit(f.J["head"] - hp(0, -1, 0)))
    else:  # on the dome above the brim, not the brow under it
        q = sc.surface(c + up * 0.7 + fw * 4.0, -fw)
    if q is not None:
        sc.sphere(q, 0.16, C["STONE"], k=0.02, sharp=1.0)  # a plain dark-red stone set at the front


def cap(sc, f, hair_style="short", ward=False):
    """Peaked service cap with a brass badge set with a plain stone (officers, bearer). ward=True: the stone is the
    glowing teal ward, kept only for a few (lg_officer, lg_scout)."""
    f.head()
    f.brows(C["HAIR"], 0.9)
    if hair_style:
        f.hair(hair_style, C["HAIR"])
    else:  # close crop at the back and sides only: nothing to poke out under the visor on a turned head
        fw_ = unit(f.hp(0, -1, 0) - f.J["head"])
        sc.ellipsoid(f.hp(0, 0.3, 0.15), (1.62, 1.62, 1.45), C["HAIR"], k=0.15, sharp=0.97,
                     clip=(fw_, f.hp(0, -0.2, 0)), clip2=(-unit(f.hp(0, 0, 1) - f.J["head"]), f.hp(0, 0, -0.75)),
                     clipk=0.1)
    up = f.hp(0, 0, 1) - f.J["head"]
    sc.cylinder(f.hp(0, 0.05, 1.1), up, 1.8, 0.4, 0.15, C["WOOL_DK"], k=0.15)
    sc.ellipsoid(f.hp(0, 0.25, 1.75), (2.1, 2.3, 0.62), C["WOOL"], k=0.25)
    vis = unit(f.hp(0, -1, -0.45) - f.J["head"])
    hx = unit(f.hp(1, 0, 0) - f.J["head"])  # the head's own side axis (world x skews it on a turned head)
    sc.ellipsoid(f.hp(0, -1.75, 0.8), (1.45, 1.0, 0.08), C["BOOT"], axes=(hx, vis), k=0.08, sharp=1.0,
                 clip=(-vis, f.hp(0, -1.45, 0.85)), clipk=0.05)
    sc.ellipsoid(f.hp(0, -1.85, 1.3), (0.38, 0.1, 0.38), C["BRASS"], k=0.04, sharp=1.0)
    sc.point(f.hp(0, -1.97, 1.3), C["ARCANE"] if ward else C["STONE"], 1.0)  # the badge stone (ARCANE paints as glow)


def gas_mask(sc, f):
    """Full-face respirator: dark rubber face-piece sized from the head (nose and chin inside), big brass-rimmed
    goggle eyes, a ribbed filter snout and a corrugated hose down to a canister on the chest."""
    hp, hc = f.hp, f.J["head"]
    fwd = unit(hp(0, -1, 0) - hc)
    MASK = "#3a3a30"
    sc.material("gloss", MASK)
    sc.ellipsoid(hp(0, -0.75, -0.55), (1.45, 1.25, 1.5), MASK, k=0.15, sharp=0.97,
                 clip=(unit(hp(0, 1, 0) - hc), hp(0, -0.1, 0)), clipk=0.1)
    for s_ in (-1, 1):
        e = hp(s_ * 0.58, -1.75, 0.1)
        sc.cylinder(e, fwd, 0.46, 0.14, 0.05, C["BRASS"], k=0.04, mat="metal")
        sc.cylinder(e + fwd * 0.12, fwd, 0.36, 0.05, 0.03, C["GLASS"], k=0.02, mat="gloss")
        sc.torus(hp(s_ * 1.35, 0.1, 0.1), unit(hp(s_, 0, 0) - hc), 0.25, 0.08, colour=C["BRASS"], k=0.03)  # strap stud
    for z in (0.15, -0.7):  # head straps
        sc.torus(hp(0, 0.35, z), unit(hp(0, 0, 1) - hc), 1.55, 0.1, Rv=1.75, colour=MASK, k=0.05,
                 clip=(unit(hp(0, -1, 0) - hc), hp(0, -0.6, 0)), clipk=0.05)
    sn = hp(0, -2.05, -1.0)
    sc.cylinder(sn, fwd, 0.5, 0.32, 0.1, C["STEEL"], k=0.05)  # filter snout
    for t in (-0.15, 0.15):
        sc.torus(sn + fwd * t, fwd, 0.5, 0.07, colour=C["STEEL"], k=0.02)
    can = f.t(0.9, -2.2, 20.4)
    sc.box(can, (0.7, 0.5, 0.85), 0.2, C["KHAKI"], k=0.1)  # canister bag on the chest
    pts = [sn - fwd * 0.2 + (0, 0, -0.4), (sn + can) / 2 + (0.2, -0.8, 0), can + (0, -0.2, 0.8)]
    sc.chain(pts, [0.22] * 3, MASK, k=0.08)
    for a_, b_ in zip(pts[:-1], pts[1:]):  # corrugations
        for t in (0.2, 0.4, 0.6, 0.8):
            sc.torus(a_ + (b_ - a_) * t, unit(b_ - a_), 0.22, 0.07, colour=MASK, k=0.03)


# ---------------------------------------------------------------- weapons (P0 = bore point above the hand, d forward, u up)
def _frame(d, u):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return d, u, np.cross(d, u)


RIFLE_T = 1.45  # the bolt rifle is already leg-long: heroic scale goes into its girth (NOTES: weapons too small)
SMG_S, LMG_S, REVOLVER_S, SHOTGUN_S = 1.4, 1.3, 1.9, 1.3  # the rest grow uniformly about the pistol grip


def grip_scaled(sc, P0, d, u, s):
    d = unit(d); u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return sc.scaled(s, pivot=P0 - unit(u - d * 0.25) * 0.85)


def rifle(sc, P0, d, u, bayonet=False, scope=False, T=1.0):
    """Bolt rifle. T thickens it (legion models pass RIFLE_T; other armies already scale it themselves)."""
    d, u, v = _frame(d, u)
    ax, W, S = (v, d), C["WOOD"], C["STEEL"]
    sc.capsule(P0 - u * 0.45 + d * 0.1, P0 - d * 1.6 - u * 0.75, 0.28 * T, 0.3 * T, W, k=0.08)  # wrist of the stock
    sc.box(P0 - d * 2.9 - u * 0.85, (0.3 * T, 1.25, 0.55 * T), 0.15, W, axes=ax, k=0.2)         # butt
    sc.box(P0 - d * 4.1 - u * 0.9, (0.33 * T, 0.1, 0.62 * T), 0.05, S, axes=ax, k=0.04, sharp=1.0)  # butt plate
    sc.box(P0 + d * 0.8, (0.25 * T, 0.85, 0.27 * T), 0.08, S, axes=ax, k=0.05, sharp=1.0)       # receiver
    sc.capsule(P0 + d * 0.3, P0 + d * 0.15 + v * 0.75 * T, 0.08 * T, None, S, k=0.02, sharp=1.0)  # bolt
    sc.sphere(P0 + d * 0.15 + v * 0.82 * T, 0.15 * T, S, k=0.02, sharp=1.0)
    sc.box(P0 + d * 0.9 - u * 0.55 * T, (0.18 * T, 0.4, 0.3 * T), 0.06, S, axes=ax, k=0.05, sharp=1.0)  # magazine
    sc.torus(P0 + d * 0.25 - u * 0.6 * T, v, 0.26 * T, 0.07 * T, colour=S, k=0.02, sharp=1.0)  # trigger guard
    sc.capsule(P0 + d * 1.5 - u * 0.3 * T, P0 + d * 6.6 - u * 0.25 * T, 0.3 * T, 0.26 * T, W, k=0.08)  # fore-stock
    sc.capsule(P0 + d * 2.3 + u * 0.05, P0 + d * 6.6 + u * 0.03, 0.18 * T, 0.17 * T, W, k=0.05)  # handguard
    sc.capsule(P0 + d * 6.0, P0 + d * 8.6, 0.12 * T, 0.11 * T, S, k=0.03, sharp=1.0)            # barrel
    for t in (4.0, 6.4):
        sc.torus(P0 + d * t - u * 0.1 * T, d, 0.32 * T, 0.07 * T, colour=S, k=0.02, sharp=1.0)
    sc.box(P0 + d * 8.4 + u * 0.2 * T, (0.06 * T, 0.12, 0.12 * T), 0.03, S, axes=ax, k=0.02, sharp=1.0)
    sc.capsule(P0 - d * 3.6 - u * 1.1 * T, P0 + d * 4.0 - u * 0.5 * T, 0.08 * T, None, C["LEATHER"], k=0.03)  # sling
    if bayonet:
        sc.torus(P0 + d * 8.3, d, 0.17 * T, 0.06 * T, colour=S, k=0.02, sharp=1.0)
        sc.box(P0 + d * 10.1 - u * 0.22 * T, (0.07 * T, 1.6, 0.2 * T), 0.03, S, axes=ax, k=0.02, sharp=1.0)
        sc.ellipsoid(P0 + d * 11.7 - u * 0.22 * T, (0.07 * T, 0.4, 0.2 * T), S, axes=ax, k=0.02, sharp=1.0,
                     clip=(-d, P0 + d * 11.7))
    if scope:
        T = min(T, 1.15)  # a fat scope would cover the aiming eye
        so = P0 + u * 0.68 * T
        sc.capsule(so - d * 0.5, so + d * 2.3, 0.2 * T, None, C["BOOT"], k=0.03, sharp=1.0)
        for t in (-0.5, 2.3):
            sc.sphere(so + d * t, 0.27 * T, C["BOOT"], k=0.03, sharp=1.0)
        for t in (0.2, 1.6):
            sc.capsule(so + d * t, P0 + u * 0.2 + d * t, 0.08 * T, None, S, k=0.02)
        sc.point(so + d * (2.3 + 0.27 * T), C["GLASS"])


def smg(sc, P0, d, u):
    with grip_scaled(sc, P0, d, u, SMG_S):
        _smg(sc, P0, d, u)


def lmg(sc, P0, d, u, s=1.0):
    with grip_scaled(sc, P0, d, u, s):
        _lmg(sc, P0, d, u)


def _smg(sc, P0, d, u):
    d, u, v = _frame(d, u)
    ax, W, S = (v, d), C["WOOD"], C["STEEL"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.35, P0 - g * 0.85, 0.24, 0.22, W, k=0.06)                              # pistol grip
    sc.box(P0 - d * 1.9 - u * 0.4, (0.28, 1.2, 0.45), 0.15, W, axes=(v, unit(d + u * 0.15)), k=0.15)  # stock
    sc.capsule(P0 - d * 0.5, P0 + d * 1.6, 0.3, None, S, k=0.05, sharp=1.0)                      # receiver
    sc.capsule(P0 + d * 1.6, P0 + d * 3.7, 0.24, None, S, k=0.04, sharp=1.0)                     # finned barrel
    for t in np.linspace(1.8, 3.3, 6):
        sc.torus(P0 + d * t, d, 0.25, 0.06, colour=S, k=0.02, sharp=1.0)
    sc.box(P0 + d * 3.85, (0.22, 0.2, 0.22), 0.05, S, axes=ax, k=0.03, sharp=1.0)
    sc.box(P0 + d * 0.9 - u * 1.05, (0.15, 0.25, 0.75), 0.05, S, axes=ax, k=0.03, sharp=1.0)     # box magazine
    sc.capsule(P0 + d * 2.4 - u * 0.25, P0 + d * 2.4 - u * 0.95, 0.19, 0.17, W, k=0.04)          # foregrip
    sc.capsule(P0 - d * 2.8 - u * 0.6, P0 + d * 1.5 - u * 0.3, 0.06, None, C["LEATHER"], k=0.03)


def _lmg(sc, P0, d, u):
    d, u, v = _frame(d, u)
    ax, W, S = (v, d), C["WOOD"], C["STEEL"]
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.35, P0 - g * 0.85, 0.24, 0.22, W, k=0.06)
    sc.box(P0 - d * 2.4 - u * 0.45, (0.3, 1.6, 0.5), 0.15, W, axes=(v, unit(d + u * 0.12)), k=0.15)
    sc.capsule(P0 - d * 0.6, P0 + d * 1.0, 0.33, None, S, k=0.05, sharp=1.0)
    sc.capsule(P0 + d * 0.9, P0 + d * 5.4, 0.5, 0.45, "#3c3f44", k=0.05, sharp=1.0)               # cooling shroud
    for t in np.linspace(1.3, 5.0, 8):
        sc.torus(P0 + d * t, d, 0.48, 0.05, colour=S, k=0.02)
    sc.capsule(P0 + d * 5.4, P0 + d * 6.6, 0.14, None, S, k=0.03, sharp=1.0)
    sc.cylinder(P0 + u * 0.72 + d * 0.2, u, 1.15, 0.17, 0.08, "#3c3f44", k=0.05)                # pan magazine
    sc.cylinder(P0 + u * 0.92 + d * 0.2, u, 0.3, 0.06, 0.03, S, k=0.02)
    for s_ in (-1, 1):  # folded bipod
        sc.capsule(P0 + d * 4.8 - u * 0.4, P0 + d * 3.0 - u * 0.6 + v * s_ * 0.35, 0.07, None, S, k=0.03)
    sc.capsule(P0 + d * 2.0 - u * 0.4, P0 + d * 2.0 - u * 1.1, 0.19, 0.17, W, k=0.04)            # front grip
    sc.capsule(P0 - d * 3.6 - u * 0.8, P0 + d * 4.0 - u * 0.4, 0.07, None, C["LEATHER"], k=0.03)


def flamer(sc, f, P0, d, u):
    """Big flame projector, as thick as the forearm: a ribbed barrel shroud, a flared nozzle with an igniter and
    pilot flame, a fat valve block with a big brass fuel wheel on top and a pressure gauge, a wooden pistol grip
    and a vertical front grip, and a ribbed pipeline from the gun round the right hip to the twin tanks."""
    d, u, v = _frame(d, u)
    S, DK = C["STEEL"], "#3c3f44"
    g = unit(u - d * 0.25)
    sc.capsule(P0 + d * 0.2, P0 + d * 5.6, 0.3, None, S, k=0.04, sharp=1.0)                       # inner tube
    sc.capsule(P0 + d * 1.0, P0 + d * 5.0, 0.62, 0.58, DK, k=0.06, sharp=1.0)                    # barrel shroud
    for t in np.arange(1.4, 4.9, 0.7):
        sc.torus(P0 + d * t, d, 0.62, 0.09, colour=S, k=0.03)                                     # cooling ribs
    sc.box(P0 + d * 3.0 + u * 0.62, (0.12, 1.9, 0.1), 0.05, S, axes=(v, d), k=0.03)               # top strap
    sc.capsule(P0 + d * 5.0, P0 + d * 6.5, 0.46, 0.56, S, k=0.05, sharp=1.0)                      # flared nozzle
    sc.cylinder(P0 + d * 6.75, d, 0.32, 0.3, 0.04, None, op="s", k=0.03)
    sc.torus(P0 + d * 6.4, d, 0.56, 0.08, colour=C["BRASS"], k=0.03)
    sc.capsule(P0 + d * 4.4 - u * 0.72, P0 + d * 6.3 - u * 0.72, 0.18, None, C["BRASS"], k=0.03)  # igniter tube
    sc.sphere(P0 + d * 6.6 - u * 0.7, 0.3, C["FLAME"], k=0.05, sharp=0.6, mat="glow")            # pilot flame
    sc.capsule(P0 + d * 6.6 - u * 0.7, P0 + d * 7.2 - u * 0.1, 0.2, 0.04, C["FLAME"], k=0.05, mat="glow")
    vb = P0 - d * 0.25
    sc.box(vb, (0.55, 0.85, 0.6), 0.15, DK, axes=(v, d), k=0.06)                                  # valve block
    sc.cylinder(vb + u * 0.75, u, 0.18, 0.2, 0.04, S, k=0.03)                                     # valve stem
    sc.torus(vb + u * 1.0, u, 0.62, 0.11, colour=C["BRASS"], k=0.03)                              # fuel wheel
    for a_ in (0, np.pi / 2):
        e = v * np.cos(a_) + d * np.sin(a_)
        sc.capsule(vb + u * 1.0 - e * 0.6, vb + u * 1.0 + e * 0.6, 0.07, None, C["BRASS"], k=0.03)
    sc.cylinder(vb - v * 0.6 + d * 0.3, v, 0.34, 0.1, 0.04, C["BRASS"], k=0.03)                   # pressure gauge
    sc.cylinder(vb - v * 0.68 + d * 0.3, v, 0.26, 0.04, 0.02, C["WHITE"], k=0.01)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.95, 0.26, 0.24, C["WOOD"], k=0.05)                       # pistol grip
    fg = P0 + d * 3.0
    sc.capsule(fg - u * 0.5, fg - u * 1.75, 0.26, 0.24, C["WOOD"], k=0.05)                        # front grip
    for z in (-1, 1):  # twin fuel tanks and a pressure bottle on the back
        sc.capsule(f.t(z * 0.95, 2.85, 18.2), f.t(z * 0.95, 2.85, 23.8), 0.95, None, "#4a4436", k=0.1, sharp=0.97,
                   mat="satin")
    sc.capsule(f.t(0, 3.4, 19.2), f.t(0, 3.4, 22.6), 0.55, None, S, k=0.08, sharp=1.0)
    sc.capsule(f.t(-0.95, 2.85, 17.0), f.t(0.95, 2.85, 17.0), 0.3, None, DK, k=0.08)                # manifold
    hose = [P0 - d * 0.9 - u * 0.1, P0 - d * 1.9 - u * 1.2, f.t(-3.0, -0.4, 15.2), f.t(-2.6, 2.4, 15.4),
            f.t(-1.0, 3.0, 16.6)]
    sc.chain(hose, [0.28] * len(hose), "#2a2622", k=0.12)
    for a_, b_ in zip(hose[:-1], hose[1:]):  # ribbing
        for t in (0.25, 0.5, 0.75):
            sc.torus(a_ + (b_ - a_) * t, unit(b_ - a_), 0.28, 0.07, colour="#2a2622", k=0.03)


def revolver(sc, grip, g, d, s=1.0):
    """Revolver in a hand: grip along g (gripaxis), barrel along d (the hand's fingers). Heroic scale: drawn s times
    bigger about the grip (the size of the hand and forearm)."""
    with sc.scaled(s, pivot=grip):
        _revolver(sc, grip, g, d)


def _revolver(sc, grip, g, d):
    S = C["STEEL"]
    sc.capsule(grip - g * 0.5, grip + g * 0.45, 0.2, 0.22, C["WOOD"], k=0.04)
    top = grip + g * 0.75
    sc.cylinder(top + d * 0.35, d, 0.3, 0.26, 0.06, S, k=0.03)
    sc.capsule(top + d * 0.6, top + d * 1.9, 0.11, None, S, k=0.03, sharp=1.0)
    sc.box(top + d * 0.2 + g * 0.1, (0.15, 0.5, 0.25), 0.05, S, axes=(np.cross(d, g), d), k=0.03)


def holster(sc, f):
    hip = f.J["hipR"]
    c = hip + np.array([-1.7, -0.3, -0.6])
    sc.box(c, (0.25, 0.5, 0.75), 0.15, C["LEATHER"], k=0.08)
    sc.capsule(c + (0, -0.15, 0.6), c + (0, 0.1, 1.15), 0.2, 0.18, C["WOOD"], k=0.04)


def canteen(sc, f):
    c = f.t(1.75 * f.w + 0.3, 1.3, 16.6)
    sc.ellipsoid(c, (0.5, 0.35, 0.7), "#5d6650", k=0.1, mat="satin")
    sc.cylinder(c + (0, 0, 0.78), (0, 0, 1), 0.16, 0.1, 0.04, C["STEEL"], k=0.02)


def satchel(sc, f, colour=None, sigil=False):
    c = f.t(1.9, -0.6, 16.4)
    sc.box(c, (0.4, 0.9, 0.85), 0.2, colour or C["KHAKI"], k=0.1)
    sc.torus(f.t(0, 0.2, 20.6), unit((0.62, 0.02, 0.78)), 2.9, 0.1, Rv=1.95, colour=C["LEATHER"], k=0.06)
    if sigil:
        q = sc.surface(c + (3, 0, 0), (-1, 0, 0))
        if q is not None:
            sc.sphere(q, 0.2, C["STONE"], k=0.02, sharp=1.0)  # a plain stone stud on the flap


# ---------------------------------------------------------------- the twelve
def lg_rifleman(sc):
    f = soldier(sc, 1, head_turn=0.1, head_tilt=0.08, skin=0)
    dress_body(sc, f)
    P0, d, u = low_ready(f); P0 = P0 + (0, 0.4, 0.3)
    hold(f, P0, d, u, fore=2.4, girth=0.2)
    dress_arms(sc, f); rifle(sc, P0, d, u, bayonet=True, T=RIFLE_T); helmet(sc, f); canteen(sc, f)
    return f


def lg_marksman(sc):
    f = soldier(sc, 2, legs=AIM, head_tilt=0.3, lean=0.05, skin=1)
    dress_body(sc, f)
    P0, d, u = aimed(f)
    hold(f, P0, d, u, fore=2.8, poleR=(-1, 0.3, -0.25), poleL=(0.5, 0, -1), girth=0.2)
    dress_arms(sc, f); rifle(sc, P0, d, u, scope=True, T=RIFLE_T); cap(sc, f); holster(sc, f)
    return f


def lg_kneeling(sc):
    f = soldier(sc, 3, legs=KNEEL, drop=KNEEL_DROP, head_tilt=0.3, lean=0.04, skin=2)
    dress_body(sc, f)
    P0, d, u = aimed(f)
    hold(f, P0, d, u, fore=2.8, poleR=(-1, 0.3, -0.3), poleL=(0.3, 0, -1), girth=0.2)
    dress_arms(sc, f); rifle(sc, P0, d, u, bayonet=True, T=RIFLE_T); helmet(sc, f); canteen(sc, f)
    return f


def lg_officer(sc):
    f = soldier(sc, 4, legs=AIM, head_turn=-0.2, head_tilt=-0.05, skin=3)
    dress_body(sc, f, pouches=False)
    place_hand(f, R, anchor(f, -0.9, -2.0, 3.6), (0, -1, 0.2), (1, 0, 0), pole=(-1, 0.4, -0.5))  # sabre raised
    fwd = unit((0.1, -1, -0.15))
    s_ = unit(np.array([0, 0, 1.0]) - fwd * fwd[2])
    place_hand(f, L, f.J["shoulderL"] + (0.2, -6.3, -1.2), fwd, -np.cross(s_, fwd), pole=(1, 0.2, -0.6))
    dress_arms(sc, f)
    with sc.scaled(1.3, pivot=f.J["gripR"].copy()):  # heroic sabre: broad blade, big basket guard
        sword(sc, f.J["gripR"], f.J["gripaxisR"], 7.5, width=0.42, curved=0.08, blade="#c3c7cf", hilt=C["BRASS"],
              grip=C["LEATHER"], guard=1.3, thick=0.12)
    revolver(sc, f.J["gripL"], unit(f.J["gripaxisL"]), fwd, s=REVOLVER_S)
    cap(sc, f, ward=True)  # the senior officer keeps the glowing ward
    for i, c_ in enumerate((C["RED"], "#2f4f8a", "#d8c36a")):
        q = sc.surface(f.t(1.25 + (i - 1) * 0.3, -5, 22.95))
        if q is not None:
            sc.box(q + (0, -0.05, 0), (0.14, 0.07, 0.1), 0.02, c_, sharp=1.0, k=0.02)
    if sc.scheme == "jubilee":  # layout branch (paint only): a gold parade sash from the right shoulder to the left hip
        with sc.tag("sash"):
            sc.daub([f.t(-1.7, -6, 23.4), f.t(0.0, -6, 19.6), f.t(1.9, -6, 15.6)], (0, 1, 0), "#d8aa3e", width=0.75,
                    mat="metal")
    return f


def lg_sergeant(sc):
    f = soldier(sc, 5, legs=STAND, head_turn=0.35, head_tilt=0.05, skin=4)
    dress_body(sc, f)
    P0, d, u = low_ready(f, turn=-0.1)
    hold(f, P0, d, u, fore=2.4, scale=SMG_S)
    dress_arms(sc, f); smg(sc, P0, d, u); helmet(sc, f); holster(sc, f)
    q = sc.surface(f.t(-1.0, -5, 22.6))  # whistle on a chain from the pocket button
    if q is not None:
        sc.capsule(q + (0, -0.1, 0), q + (0.4, -0.15, -0.7), 0.04, None, C["BRASS"], k=0.02)
        sc.capsule(q + (0.4, -0.2, -0.75), q + (0.4, -0.2, -1.15), 0.1, None, C["BRASS"], k=0.02)
    return f


def lg_gunner(sc):
    f = soldier(sc, 6, legs=WIDE, head_turn=0.1, skin=1)
    dress_body(sc, f, cross_strap=False)
    gr = anchor(f, 1.0, -3.4, -5.0)  # held out from the belly so the scaled-up gun clears the body
    d, u = unit((0.1, -1, 0.1)), np.array([0, 0, 1.0])
    g = unit(u - d * np.dot(u, d) - d * 0.25)
    P0 = gr + g * 0.85
    hold(f, P0, d, u, fore=2.0, scale=LMG_S)
    dress_arms(sc, f); lmg(sc, P0, d, u, s=LMG_S); helmet(sc, f)
    q = sc.surface(f.t(0.0, 7.0, 21.0), (0, -1, 0))  # spare pans strapped flat on the back
    if q is not None:
        for i in range(2):
            sc.cylinder(q + (0, 0.1 + 0.34 * i, 0), (0, 1, 0), 1.1, 0.2, 0.06, "#3c3f44", k=0.05)
        sc.capsule(q + (-1.3, 0.4, 0.9), q + (1.3, 0.4, -0.9), 0.14, None, C["LEATHER"], k=0.05)
    return f


def lg_bomber(sc):
    f = soldier(sc, 7, legs=AIM, head_turn=0.45, head_tilt=-0.1, lean=-0.14, twist=-0.55, skin=0)  # wound up
    dress_body(sc, f)
    place_hand(f, R, anchor(f, -0.6, 1.8, 3.4), (0, 0.3, 1), (1, 0, 0), pole=(-1, 0.6, -0.5))  # winding up to throw
    place_hand(f, L, f.J["shoulderL"] + (0.6, -5.6, 1.8), (0.1, -1, 0.35), (0, 0, -1), "open", pole=(1, 0, -0.6))
    dress_arms(sc, f)
    g, s_ = f.J["gripR"], unit(f.J["gripaxisR"])
    sc.capsule(g - s_ * 1.1, g + s_ * 0.7, 0.15, None, C["WOOD"], k=0.03)  # stick grenade
    sc.cylinder(g + s_ * 1.3, s_, 0.42, 0.55, 0.12, "#4f5a46", k=0.04, mat="satin")
    for i in range(3):  # more on the belt
        c = f.t(-1.4 + 0.7 * i, -2.0, 16.2)
        sc.capsule(c + (0, 0, -1.2), c + (0, 0, 0.2), 0.12, None, C["WOOD"], k=0.03)
        sc.cylinder(c + (0, 0, 0.75), (0, 0, 1), 0.38, 0.5, 0.1, "#4f5a46", k=0.04)
    helmet(sc, f)
    f.beard("full", "#3a2618")
    return f


def lg_flamer(sc):
    f = soldier(sc, 8, legs=AIM, head_turn=0.15, skin=2, twist=-0.45, lean=0.05)
    dress_body(sc, f, cross_strap=False)
    d, u = unit((np.sin(f.twist), -np.cos(f.twist), -0.05)), np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + _rot(f, (1.0, -3.6, -3.2))  # held at the hip, clear of the belly
    hold(f, P0, d, u, left=False, poleR=(-1, 0.5, -0.5))
    place_hand(f, L, P0 + d * 3.0 - u * 1.15, d, np.cross(d, u), pole=(0.6, -0.3, -1))  # fist round the front grip
    dress_arms(sc, f); flamer(sc, f, P0, d, u); helmet(sc, f); gas_mask(sc, f)
    flame_jet(sc, P0 + d * 6.6, d, u, length=10.0, r1=2.5, seed=8)  # a long roll of fire, readable from afar
    return f


def flame_jet(sc, tip, d, u, length=10.0, r1=2.5, seed=0):
    """A flamethrower's jet: a tight white-hot rod out of the nozzle, widening through yellow into a rolling orange
    billow, ragged red-orange tongues licking off its edges and tips (some curling up), a little dark smoke rolling
    off the far end. Every tongue starts inside the billow and stays at least 0.6 mm thick (printable)."""
    rng = np.random.default_rng(seed)
    d, u, v = _frame(d, u)
    CORE, YEL, ORA, RED, SMOKE = "#fff4cc", "#ffc84a", C["FLAME"], "#e0461c", "#4a403a"

    def axis(t):  # the jet's centre line, rising a little as it goes
        return tip + d * length * t + u * 1.2 * t * t

    jet = [axis(t) for t in np.linspace(0, 0.34, 6)]  # the tight jet: white core, then yellow
    sc.chain(jet, list(np.linspace(0.38, 0.95, 6)), CORE, k=0.2, sharp=0.7, mat="glow")
    for t in np.linspace(0.12, 0.4, 4):
        sc.sphere(axis(t), 0.55 + 1.2 * t, YEL, k=0.3, sharp=0.6, mat="glow", noise=(0.06, 4, 1))
    for i, t in enumerate(np.linspace(0.36, 0.96, 8)):  # the billow: lumpy lobes swelling to r1
        r = 1.0 + (r1 - 1.0) * min(1.0, (t - 0.3) / 0.5)
        o = (v * rng.uniform(-0.5, 0.5) + u * rng.uniform(-0.3, 0.6)) * r * 0.3
        sc.ellipsoid(axis(t) + o, (r, r * 0.95, r * 0.85), YEL if t < 0.45 else ORA, axes=(v, d), k=0.45,
                     sharp=0.55, mat="glow", noise=(0.12, 2.5, i))
    for j in range(14):  # tongues licking off the edges and tips, a few curling up
        t0 = rng.uniform(0.5, 0.95)
        a = rng.uniform(0, 2 * np.pi)
        o = unit(v * np.cos(a) + u * (np.sin(a) if np.sin(a) > 0 else 0.35 * np.sin(a)))  # fire licks upward
        curl = j % 3 == 0
        r = 1.0 + (r1 - 1.0) * min(1.0, (t0 - 0.3) / 0.5)
        p0 = axis(t0) + o * r * 0.55
        ln = rng.uniform(1.6, 2.8)
        bend = u * (1.5 if curl else 0.7)
        pts = [p0, p0 + o * ln * 0.45 + d * ln * 0.35, p0 + o * ln * 0.75 + d * ln * 0.6 + bend * 0.6,
               p0 + o * ln * 0.85 + d * ln * 0.7 + bend * 1.3]
        sc.chain(pts, [0.6, 0.48, 0.38, 0.3], (RED, ORA, RED)[j % 3], k=0.18, sharp=0.6, mat="glow",
                 noise=(0.05, 5, j))
    for i in range(5):  # flicks off the front of the billow
        a = rng.uniform(0, 2 * np.pi)
        o = v * np.cos(a) + u * np.sin(a)
        p0 = axis(0.98) + o * rng.uniform(0.4, 1.4)
        pts = [p0, p0 + d * 1.2 + o * 0.4, p0 + d * 2.0 + o * 0.6 + u * 0.5]
        sc.chain(pts, [0.55, 0.42, 0.3], RED, k=0.18, sharp=0.6, mat="glow")
    c = axis(0.9) + u * (r1 * 0.7)  # a little dark smoke rolling off the top of the far end
    for i in range(4):
        sc.sphere(c + d * 0.7 * i + u * 0.35 * i + v * (0.5 * (-1) ** i), 0.55 + 0.1 * i, SMOKE, k=0.35,
                  sharp=0.6, noise=(0.1, 3, i))


def lg_signaller(sc):
    f = soldier(sc, 9, legs=STAND, head_turn=0.3, skin=3)
    dress_body(sc, f)
    ear = f.hp(1.6, -0.3, -0.3)
    place_hand(f, L, ear + (0.45, -0.3, -0.2), (0, -0.1, 1), (-1, 0, 0), pole=(1, 0.4, -0.2))  # handset to the ear
    place_hand(f, R, anchor(f, 0.4, -1.4, -6.2), (0, -0.3, -1), (1, 0, 0), "relaxed", pole=(-1, 0.5, -0.4))
    dress_arms(sc, f)
    g = f.J["gripL"]
    sc.capsule(g + (0, -0.3, 0.7), g + (0, 0.1, -0.8), 0.22, 0.24, "#2a2622", k=0.05, mat="gloss")  # handset
    sc.box(f.t(0, 2.6, 21.0), (1.6, 0.8, 1.9), 0.25, C["WOOD"], k=0.15)  # field telephone case
    sc.box(f.t(0, 3.42, 21.0), (1.2, 0.05, 1.4), 0.1, C["LEATHER"], k=0.05)
    sc.cylinder(f.t(0, 2.6, 23.3), (1, 0, 0), 0.7, 0.9, 0.1, "#3c3f44", k=0.08)  # wire reel
    sc.chain([g + (0, 0.1, -0.8), g + (0.4, 1.4, -2.6), f.t(1.6, 2.4, 20.6)], [0.06] * 3, "#2a2622", k=0.1)
    helmet(sc, f); holster(sc, f)
    return f


def lg_medic(sc):
    f = soldier(sc, 10, legs=STAND, head_turn=-0.2, head_tilt=0.05, skin=1)
    dress_body(sc, f, pouches=False)
    place_hand(f, R, anchor(f, 0.9, -3.6, -3.0), (0.1, -0.2, -1), (1, 0, 0), pole=(-1, 0.5, -0.6))  # lantern
    place_hand(f, L, f.J["shoulderL"] + (0.4, -1.0, -6.8), (0, -0.2, -1), (-1, 0, 0), "relaxed", pole=(1, 0.5, -0.6))
    dress_arms(sc, f, armband=C["WHITE"], sigil=False)
    g = f.J["gripR"]
    lc = g + np.array([0, 0, -1.9])
    sc.capsule(g + (0, 0, 0.2), lc + (0, 0, 1.0), 0.07, None, C["STEEL"], k=0.03)
    sc.cylinder(lc + (0, 0, 0.9), (0, 0, 1), 0.65, 0.12, 0.05, C["BRASS"], k=0.04)
    sc.cylinder(lc - (0, 0, 0.9), (0, 0, 1), 0.7, 0.12, 0.05, C["BRASS"], k=0.04)
    sc.capsule(lc - (0, 0, 0.8), lc + (0, 0, 0.8), 0.48, None, C["ARCANE"], k=0.1, mat="glow")
    satchel(sc, f, C["WHITE"]); helmet(sc, f)
    cross_patch(sc, f.t(1.9, -0.6, 16.4) + (0.45, 0, 0), (1, -0.3, 0), size=0.45)  # satchel
    sh, el = f.J["shoulderL"], f.J["elbowL"]
    cross_patch(sc, sh + (el - sh) * 0.55, (1, -0.6, 0), up=sh - el, size=0.36, white=C["WHITE"])  # armband
    hc = f.hp(0, 0.1, 0.75)
    cross_patch(sc, hc + (0, -1.2, 0.5), (0, -1, 0.6), size=0.32)  # helmet front
    return f


def lg_bearer(sc):
    f = soldier(sc, 11, legs=ATTN, head_tilt=-0.03, skin=4)
    dress_body(sc, f, breeches=0.0)
    x = -1
    f.arm(R, (x * 4.3, 1.1, 20.0), (x * 5.0, -2.4, 20.8), "grip", palm=(-x, 0, 0))
    place_hand(f, L, f.J["shoulderL"] + (0.4, -0.6, -6.8), (0, 0, -1), (-1, 0, 0), "relaxed", pole=(1, 0.5, -0.6))
    dress_arms(sc, f)
    g = f.J["gripR"]
    lo, hi = g + (0, 0, -(g[2] - 3.3)), g + (0, 0, 44.0 - g[2])
    sc.capsule(lo, hi, 0.24, 0.2, C["WOOD"], k=0.04, noise=(0.02, 7, 1))
    with sc.scaled(2.3, pivot=hi.copy()):  # big standard, readable across the table
        sc.octa(hi + (0, 0, 0.6), 0.38, 2.2, C["BRASS"], k=0.04)
        sc.capsule(hi - (0, 0, 0.3), hi + (0, 0, 0.3), 0.16, None, C["BRASS"], k=0.04)  # finial socket
        top = hi + np.array([0, 0, -0.5])
        sc.capsule(top + (0, 0, 0), top + (4.8, 0, 0), 0.12, None, C["BRASS"], k=0.03)  # crossbar
        from support import billow  # lazy: support imports this module
        W_, H_ = 4.6, 4.8
        with sc.tag("banner"), sc.detail(0.13):  # one continuous sheet pinned along the crossbar and down the pole; schemes recolour it
            at = billow(sc, top + (0.06, 0, -0.06), (1, 0, 0), W_, H_, C["RED"], seed=11, amp=0.42, nu=26, nv=26,
                        thick=0.07, waves=1.0, k=0.03)
        # the emblem is paint, not mesh: a brass ring of eight rays round the regiment's dark red stone, laid on
        # both faces of the cloth (tagged apart from "banner" so the schemes' field patterns don't swallow it)
        cu, cv = 0.56, 0.46
        with sc.tag("emblem"), sc.detail(0.06):
            for x in np.arange(-1.5, 1.5, 0.04):
                for y in np.arange(-1.5, 1.5, 0.04):
                    r_, a_ = np.hypot(x, y), np.arctan2(y, x)
                    ray = abs(((a_ / (2 * np.pi) * 8) % 1.0) - 0.5) > 0.36 and 1.05 < r_ < 1.42 - 0.0
                    if r_ < 0.42:
                        col = C["STONE"]
                    elif 0.72 < r_ < 0.98 or ray:
                        col = C["BRASS"]
                    else:
                        continue
                    u, v = cu + x / W_, cv + y / H_
                    for sg in (1, -1):   # front face, then back face: probed onto the actual cloth surface
                        q, n = at(u, v, -0.07)
                        hit = sc.surface(q + n * sg * 0.25, -n * sg, reach=0.5, step=0.01)
                        if hit is not None:
                            sc.point(hit + n * sg * 0.004, col, sharp=0.97)
    cap(sc, f)
    return f


def lg_arcanist(sc):
    f = soldier(sc, 12, legs=AIM, head_tilt=0.05, head_turn=-0.1, skin=2)
    dress_body(sc, f)
    place_hand(f, R, anchor(f, 0.2, -1.6, -5.4), (0, -0.4, -1), (1, 0, 0), pole=(-1, 0.5, -0.4))  # rune club
    hand = f.J["shoulderL"] + np.array([-0.4, -6.6, 0.4])
    place_hand(f, L, hand, (0, -0.15, 1), (0, -1, 0), "open", pole=(1, 0.2, -0.8))
    dress_arms(sc, f)
    g, s_ = f.J["gripR"], unit(f.J["gripaxisR"])
    end = g - s_ * 0.0 + unit(f.J["wristR"] - f.J["elbowR"]) * 3.6
    a = unit(end - g)
    sc.capsule(g - a * 0.6, end, 0.17, 0.32, C["WOOD"], k=0.08)  # trench club
    for t in np.linspace(0.45, 0.95, 4):
        sc.torus(g + (end - g) * t, a, 0.3, 0.07, colour=C["STEEL"], k=0.02)
        sc.sphere(g + (end - g) * t + perp_frame(a)[0] * 0.33, 0.1, C["ARCANE"], k=0.02, mat="glow")
    w = f.J["wristL"]  # ward circle in front of the open palm, tied to the fingers by rays of light
    n = np.array([0, -1.0, 0])
    c = w + np.array([0, -1.4, 1.2])
    sc.torus(c, n, 1.35, 0.13, colour=C["ARCANE"], k=0.03, mat="glow")
    for ang in (0.6, 2.6, 4.6):
        p_ = c + np.array([np.cos(ang), 0, np.sin(ang)]) * 1.35
        sc.capsule(w + (0, -0.4, 0.4), p_, 0.12, None, C["ARCANE"], k=0.02, mat="glow")  # thinner than ~0.1 vanishes
    sc.sphere(c, 0.4, C["ARCANE"], k=0.05, mat="glow")
    from specialists import thrust_rays  # lazy: specialists imports this module
    sc.capsule(w + (0, -0.4, 0.4), c, 0.14, None, C["ARCANE"], k=0.03, mat="glow")  # the core hangs off the palm
    thrust_rays(sc, c, n, C["ARCANE"], count=11, length=4.0, spread=0.7, bias=(0.3, 0, 0.25), seed=12, r_in=0.15)
    helmet(sc, f); satchel(sc, f, sigil=True)
    return f


def lg_reporter(sc):
    """Embedded war correspondent: trench coat, fedora with a press card, a hulking bellows camera at the
    chest and a magnesium flash pan held high, mid-flash."""
    COAT, HAT, CAM, BELLOWS, FLASH = "#9c8660", "#4a4038", "#1e1c1c", "#2c2624", "#fff3cf"
    materials(sc); sc.material("gloss", CAM); sc.material("glow", FLASH); sc.material("leather", BELLOWS)
    legion_base(sc, 13)
    f = Figure(sc, "#d9a882", build="slim", head_turn=0.2, head_tilt=0.12, nose=1.15)
    for side, (kn, an, ft) in zip((R, L), STAND):
        f.leg(side, kn, an, foot=ft)
    f.trousers("#4e4a44", thick=0.22)
    f.boots("#2a1c14", height=0.12)
    f.torso(colour="#d8d2c0", chest=False)
    f.shirt("#d8d2c0", thick=0.16)
    sc.box(f.t(0, -1.75, 22.4), (0.18, 0.08, 1.1), 0.04, "#6a2a2a", k=0.05)  # tie
    # trench coat, open at the front: the skirt is gathered in under a cloth yoke laid over the shoulders and back,
    # so it hangs from the body instead of standing off it; long lapels run from the collar down to the belt
    sc.cone(0, 0.35, 9.4, 22.8, 3.7, 2.35, COAT, folds=8, famp=0.35, shell=0.18, expo=1.3, k=0.3, squash=1.25,
            clip=((0, -1, 0), (0, -1.1, 0)), clipk=0.25)
    mantle(sc, f, COAT, thick=0.3, k=0.45)
    sc.torus(f.t(0, 0.1, 17.6), (0, 0, 1), 2.4, 0.22, Rv=1.85, colour=COAT, k=0.1)  # belt, loosely tied
    sc.torus(f.t(0, 0.3, 24.3), (0, 0.15, 1), 1.15, 0.3, Rv=1.05, colour=COAT, k=0.15)  # turned-up collar
    for s_ in (-1, 1):
        pts = []
        for x, z in ((0.75, 24.0), (1.35, 22.4), (1.45, 20.4), (1.3, 18.2)):
            q = sc.surface(f.t(s_ * x, -6, z), (0, 1, 0), reach=8)
            if q is not None:
                pts.append(q + (0, -0.12, 0))
        if len(pts) > 1:
            sc.chain(pts, [0.42, 0.5, 0.42, 0.32][:len(pts)], COAT, k=0.12)  # lapel and coat front edge
    cam = f.J["chest"] + np.array([0.3, -3.4, -2.0])
    place_hand(f, L, cam + (0.55, 0.1, -1.05), (-0.4, -1, 0), (0, 0, 1), pole=(1, 0.3, -1))  # cradling the camera
    place_hand(f, R, anchor(f, -0.9, -1.4, 4.6), (0, -1, 0.2), (1, 0, 0), pole=(-1, 0.3, -0.6))  # flash aloft
    for s_ in (R, L):
        f.sleeve(s_, COAT, thick=0.22, to=0.85, cuff=COAT)
    # the camera: body, extended bellows, lens board and lens, viewfinder frame, film holder
    sc.box(cam + (0, 0.5, 0), (1.1, 0.55, 1.05), 0.12, CAM, k=0.05)
    for i, t in enumerate(np.linspace(0, 1, 5)):
        sc.box(cam + (0, -0.2 - 1.0 * t, 0), (0.95 - 0.15 * t, 0.14, 0.9 - 0.14 * t), 0.06, BELLOWS, k=0.04)
    sc.box(cam + (0, -1.45, 0), (0.85, 0.1, 0.8), 0.06, CAM, k=0.04)
    sc.cylinder(cam + (0, -1.75, 0), (0, -1, 0), 0.45, 0.25, 0.05, C["STEEL"], k=0.03)
    sc.cylinder(cam + (0, -2.0, 0), (0, -1, 0), 0.32, 0.03, 0.02, C["GLASS"], k=0.02)
    sc.box(cam + (0, 0.0, 1.35), (0.5, 0.05, 0.35), 0.03, C["STEEL"], k=0.02)  # wire viewfinder
    sc.box(cam + (0, 1.15, 0), (0.95, 0.12, 0.85), 0.05, "#4e2f1a", k=0.04)  # plate holder
    sc.capsule(cam + (-1.1, 0.4, 0.6), f.J["neck"] + (0, -0.6, -0.3), 0.07, None, "#4e2f1a", k=0.03)  # neck strap
    sc.capsule(cam + (1.1, 0.4, 0.6), f.J["neck"] + (0, -0.6, -0.3), 0.07, None, "#4e2f1a", k=0.03)
    g, s_ = f.J["gripR"], unit(f.J["gripaxisR"])
    top = g + s_ * 2.0
    sc.capsule(g - s_ * 0.7, top, 0.13, None, C["STEEL"], k=0.03)  # flash stick
    sc.box(top, (0.9, 0.3, 0.12), 0.06, C["STEEL"], k=0.03)  # powder trough
    for x, z, r in ((-0.4, 0.5, 0.45), (0.3, 0.7, 0.55), (0.0, 1.2, 0.6), (-0.2, 1.8, 0.4)):  # the flash
        sc.sphere(top + (x, 0, z), r, FLASH, k=0.3, sharp=0.4, mat="glow")
    sc.box(f.t(1.9, -0.6, 16.4), (0.4, 0.9, 0.85), 0.2, "#4e2f1a", k=0.1)  # plate satchel
    q = sc.surface(f.t(-1.75, -7, 17.0), (0, 1, 0), reach=9)  # a revolver in a flap holster on the coat belt
    if q is not None:
        hc_ = q + (0, -0.3, -0.7)
        sc.box(hc_, (0.42, 0.36, 1.05), 0.16, C["LEATHER"], k=0.08)  # holster, heroic size
        sc.box(hc_ + (0, 0.05, 0.95), (0.46, 0.4, 0.14), 0.06, C["LEATHER"], k=0.05)
        sc.capsule(hc_ + (0, -0.1, 1.0), hc_ + (0, -0.75, 1.85), 0.3, 0.33, C["WOOD"], k=0.05)  # the revolver's butt
        sc.sphere(hc_ + (0, -0.8, 1.95), 0.2, C["STEEL"], k=0.03)
        sc.capsule(hc_ + (0, 0.15, 1.05), hc_ + (0, 0.3, 1.5), 0.14, None, C["STEEL"], k=0.03)  # hammer
    sc.torus(f.t(0, 0.2, 20.6), unit((0.62, 0.02, 0.78)), 2.9, 0.1, Rv=1.95, colour="#4e2f1a", k=0.06)
    f.head()
    f.brows(C["HAIR"], 0.9)
    f.hair("short", C["HAIR"])
    hc = f.hp(0, 0.1, 1.3)  # fedora with a press card in the band
    up = unit(f.hp(0, 0, 1) - f.J["head"])
    sc.ellipsoid(hc + up * 0.2, (1.55, 1.7, 0.95), HAT, k=0.15, clip=(-up, hc - up * 0.15), clipk=0.05)
    sc.box(hc + up * 1.05, (0.12, 0.9, 0.2), 0.05, None, op="s", k=0.1)  # pinched crown
    sc.brim(hc - up * 0.1, 2.7, 0.08, droop=0.06, wave=0.12, colour=HAT, k=0.12)
    sc.torus(hc + up * 0.05, up, 1.56, 0.14, Rv=1.7, colour="#1e1c1c", k=0.04)
    q = sc.surface(hc + (1.2, -4.0, 0.25), (0, 1, 0))
    if q is not None:
        sc.box(q + (0, -0.05, 0.1), (0.35, 0.04, 0.25), 0.03, "#f2eee4", k=0.02)
    return f


# ---------------------------------------------------------------- later additions: psycho, axe man, ghillie sniper
def _rotm(axis, angle):
    k = unit(axis)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K


def _rot(f, v):
    """Torso-frame offset turned by the figure's twist."""
    c, s = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]])


def _hold_shaft(f, side, g, d, hint, pole=None, style="grip"):
    """Closed hand round a shaft running along d through g, palm toward hint."""
    d = unit(d)
    hint = np.asarray(hint, float)
    n = unit(hint - d * np.dot(hint, d))
    fwd = np.cross(n, d) if side == R else np.cross(d, n)
    place_hand(f, side, g, fwd, n, style, pole=pole)


def trench_axe(sc, g, s, fwd, length=5.0, head=1.0, rune=True):
    """Axe gripped at g: haft along s, edge facing fwd. Ash haft, brass ferrule, steel head, a burning ward rune."""
    s = unit(s)
    w = unit(np.asarray(fwd, float) - s * np.dot(fwd, s))
    v = np.cross(w, s)
    S = C["STEEL"]
    sc.capsule(g - s * 1.0, g + s * length, 0.19, 0.16, C["WOOD"], k=0.04, noise=(0.02, 7, 1))
    sc.sphere(g - s * 1.05, 0.25, C["BRASS"], k=0.03, sharp=1.0)
    t = g + s * (length - 0.45 * head)
    sc.torus(t - s * 0.75 * head, s, 0.2, 0.07, colour=C["BRASS"], k=0.02, sharp=1.0)
    sc.box(t, (0.32 * head, 0.5 * head, 0.24), 0.06, S, axes=(w, s), k=0.04, sharp=1.0)               # socket
    sc.box(t + w * 0.75 * head, (0.6 * head, 0.38 * head, 0.12), 0.05, S, axes=(w, s), k=0.04, sharp=1.0)  # cheek
    sc.ellipsoid(t + w * 1.1 * head - s * 0.15 * head, (0.55 * head, 1.15 * head, 0.12), S, axes=(w, s), k=0.06,
                 sharp=1.0, clip=(-w, t + w * 1.15 * head))                                             # flared edge
    sc.capsule(t + w * 1.62 * head - s * 1.25 * head, t + w * 1.62 * head + s * 0.95 * head, 0.07, None, "#a9adb3",
               k=0.04, sharp=1.0)                                                                      # bright edge
    sc.capsule(t - w * 0.25, t - w * 0.9 * head, 0.2, 0.09, S, k=0.03, sharp=1.0)                     # back spike
    if rune:
        sc.torus(t + w * 0.85 * head + v * 0.13, v, 0.22 * head, 0.06, colour=C["ARCANE"], k=0.02, mat="glow")
        sc.torus(t + w * 0.85 * head - v * 0.13, v, 0.22 * head, 0.06, colour=C["ARCANE"], k=0.02, mat="glow")


def _bolt(sc, p, o, rng, n=4, seg=0.7, r0=0.15, lift=0.2, fork=True):
    """Jagged glowing arc from p heading along o; one short fork."""
    pts = [np.asarray(p, float)]
    o = unit(o)
    for _ in range(n):
        pts.append(pts[-1] + o * seg + rng.normal(size=3) * seg * 0.45 + np.array([0, 0, lift]))
    rad = list(np.linspace(r0, 0.08, len(pts)))
    sc.chain(pts, rad, C["ARCANE"], k=0.03, mat="glow")
    if fork and n > 2:
        a = pts[2]
        b = a + unit(o + rng.normal(size=3) * 0.8) * seg * 1.1
        sc.capsule(a, b, rad[2], 0.08, C["ARCANE"], k=0.03, mat="glow")


def lg_psycho(sc):
    """Psychic shell-shock case: helmet knocked off at his feet, reeling back on buckling crossed legs, one hand
    clawing at a skull split by glowing arcane cracks, the other arm flung out in a spasm with arcs crackling off the
    fingers; head wrenched sideways, bulging eyes, clenched teeth, veins standing out. The psychic energy is the
    same kind as every army's psycho (specialists.WISPS, electric blues through to white): the cracks glow in
    them, and curling wisps rise out of them and off the fingertips."""
    from specialists import wisp, WISPS
    STAGGER = (((-3.0, 1.8, 8.8), (-4.2, 4.2, 4.2), (-0.6, -1, 0.15)), ((1.0, -3.2, 8.7), (-0.2, -2.8, 4.1), (-0.4, -1, 0)))
    f = soldier(sc, 14, legs=STAGGER, drop=1.6, skin=1, lean=-0.15, twist=0.45, head_turn=-0.7, head_tilt=-0.25)
    dress_body(sc, f, pouches=False)
    A, VEIN = WISPS[0], "#c07a78"
    sc.material("glow", *WISPS)
    hc = f.J["head"]
    fwd = unit(f.hp(0, -1, 0) - hc)
    ROLL, pv = -0.42, f.hp(0, 0.25, -1.6)
    rp = lambda p: rot_point(p, fwd, ROLL, pivot=pv)  # noqa: E731  head point, rolled
    hv = lambda v: rp(f.hp(*v)) - rp(hc)  # noqa: E731
    place_hand(f, R, rp(f.hp(-1.3, -0.65, 0.4)), hv((0.15, 0.4, 1)), hv((1, 0, 0.1)), "relaxed", pole=(-0.6, -1, 0.0))
    wL = f.J["shoulderL"] + np.array([5.6, 1.6, 2.2])  # left arm flung out and back in a spasm
    place_hand(f, L, wL, (0.75, 0.3, 0.55), (0.1, -1, 0.1), "open", pole=(0.2, 0.4, -1))
    dress_arms(sc, f, follow=(R, L))
    rng = np.random.default_rng(14)
    for j in range(4):  # wisps curling off the splayed fingers
        a_ = f.J["wristL"] + (f.J["gripL"] - f.J["wristL"]) * 0.55 + np.array([0.08 * j, 0, 0.05 * j])  # in the palm
        wisp(sc, a_, a_ + np.array([1.4, -0.6 + 0.5 * j, 0.8 + 0.5 * j]), WISPS[(j + 1) % 5], seed=40 + j, curl=0.4,
             r0=0.15, r1=0.12)
    with sc.rotated(fwd, ROLL, pivot=pv):
        f.head()
        f.hair("short", C["HAIR"])
        hp = f.hp
        hx, hy = unit(hp(1, 0, 0) - hc), unit(hp(0, 1, 0) - hc)

        def on(v, out=0.0):
            d_ = unit(hp(*v) - hc)
            q = sc.surface(hc + d_ * 3.5, -d_)
            return None if q is None else q + d_ * out
        with sc.dense(2.0):
            for s in (-1, 1):  # brows shot up and knotted in the middle
                sc.capsule(hp(s * 0.16, -1.6, 0.42), hp(s * 0.95, -1.36, 0.92), 0.13, 0.09, C["HAIR"], sharp=0.97, k=0.08)
            for s in (-1, 1):  # bulging eyeballs, pinprick pupils in a teal ring
                sc.sphere(hp(s * 0.52, -1.42, 0.03), 0.25, C["WHITE"], sharp=1.0, k=0.02)
                sc.sphere(hp(s * 0.5, -1.62, 0.05), 0.12, A, sharp=1.0, k=0.01, mat="glow")
                sc.sphere(hp(s * 0.5, -1.7, 0.05), 0.065, "#101010", sharp=1.0, k=0.01)
            sc.box(hp(0, -1.75, -1.02), (0.52, 0.3, 0.22), 0.12, None, op="s", k=0.05, axes=(hx, hy))  # grimace
            sc.box(hp(0, -1.5, -1.02), (0.44, 0.12, 0.16), 0.08, C["WHITE"], sharp=1.0, k=0.02, axes=(hx, hy))  # teeth
            for z, w_ in ((-0.8, 0.58), (-1.24, 0.5)):  # lips stretched thin and wide
                sc.capsule(hp(-w_, -1.52, z), hp(w_, -1.52, z), 0.08, None, f.lips, sharp=0.97, k=0.05)
        with sc.detail(0.06):
            for x in np.linspace(-0.38, 0.38, 11):
                q = sc.surface(hp(x, -3.0, -1.02), hy)
                if q is not None:
                    sc.point(q, "#5a4a3e", 1.0)
        # the cracks: zigzag grooves over the scalp, glowing from inside
        paths = [[(-0.05, 0.15, 1), (-0.25, -0.35, 0.9), (-0.3, -0.7, 0.62), (-0.2, -0.86, 0.5)],
                 [(-0.05, 0.15, 1), (-0.55, 0.3, 0.75), (-0.85, 0.35, 0.35)],
                 [(-0.05, 0.15, 1), (0.25, 0.65, 0.75), (0.2, 0.95, 0.25)]]
        ends = []
        for ip, path in enumerate(paths):
            dirs = []
            for a_, b_ in zip(path[:-1], path[1:]):
                a_, b_ = unit(a_), unit(b_)
                j = unit(np.cross(b_ - a_, a_)) * (0.12 if len(dirs) % 4 else -0.12)
                dirs += [a_, unit((a_ + b_) / 2 + j)]
            dirs.append(unit(path[-1]))
            pts = [p for p in (on(v) for v in dirs) if p is not None]
            if len(pts) < 2:
                continue
            nrm = [unit(p - hc) for p in pts]
            sc.chain([p + n * 0.05 for p, n in zip(pts, nrm)], [0.22 - 0.015 * j for j in range(len(pts))], None,
                     op="s", k=0.04)
            sc.chain([p - n * 0.04 for p, n in zip(pts, nrm)], [0.15 - 0.01 * j for j in range(len(pts))],
                     WISPS[(2 * ip) % 5], k=0.03, mat="glow")
            ends.append(pts)
        if ends:  # many-coloured wisps curling up out of the fractures, leaning away to one side
            k_ = 0
            for pts in ends:
                for p in pts[1::2]:
                    dv = unit(unit(p - hc) + hz_(hp, hc) * 0.9 + hx * -0.35)
                    wisp(sc, p, p + dv * (2.2 + 0.4 * (k_ % 3)), WISPS[k_ % 5], seed=60 + k_, curl=0.5, r0=0.16,
                         r1=0.1)
                    k_ += 1
            p = ends[0][-1]  # a trickle of light running down the brow
            q = on((-0.22, -1, 0.35), 0.03)
            if q is not None:
                sc.capsule(p, q, 0.11, 0.09, WISPS[1], k=0.04, mat="glow")
                sc.sphere(q, 0.12, WISPS[1], k=0.04, mat="glow")
        with sc.dense(2.0):  # veins standing out on the forehead and the left temple
            for path in ([(0.3, -1.2, 1.0), (0.42, -1.3, 0.8), (0.32, -1.4, 0.6)],
                         [(1.25, -0.9, 0.95), (1.32, -0.7, 0.6), (1.28, -0.85, 0.3), (1.35, -0.55, 0.05)]):
                pts = [p for p in (on(v, 0.02) for v in path) if p is not None]
                if len(pts) > 1:
                    sc.chain(pts, [0.085] * len(pts), VEIN, k=0.05, sharp=0.9)
    # his helmet, knocked off and tipped on the flagstones
    hu = unit((0.55, 0.3, 0.75))
    e1 = unit(np.cross(hu, (0, 0, 1)))
    c = np.array([4.6, -5.0, 4.35])
    sc.ellipsoid(c + hu * 0.15, (1.85, 1.95, 1.2), C["HELM"], axes=(e1, np.cross(hu, e1)), k=0.1, sharp=0.97,
                 clip=(-hu, c - hu * 0.1), clipk=0.05)
    sc.cylinder(c, hu, 2.6, 0.08, 0.06, C["HELM"], k=0.1)
    sc.torus(c + hu * 0.06, hu, 1.82, 0.08, colour=C["STEEL"], k=0.04)
    q = sc.surface(c + hu * 4 + e1 * 0.6, -hu)
    if q is not None:
        sc.sphere(q, 0.16, A, k=0.02, sharp=1.0, mat="glow")
    sc.chain([c - e1 * 1.6, c - e1 * 1.9 + (0.6, -0.8, -1.0), c + (-0.4, -2.2, -1.25)], [0.08] * 3, C["LEATHER"], k=0.05)
    return f


def hz_(hp, hc):
    return unit(hp(0, 0, 1) - hc)


def lg_axe(sc):
    """Trench berserker mid-charge: deep lunge, bandaged bare head thrust forward screaming, a long felling axe
    swung up and out in the right hand, a hatchet chopping forward in the left, ward runes burning on the blades."""
    CHARGE = (((-2.5, 3.2, 8.4), (-2.9, 6.4, 4.3), (-0.4, -1, 0.35)), ((2.3, -4.0, 8.7), (2.6, -4.9, 4.1), (0.25, -1, 0)))
    f = soldier(sc, 15, legs=CHARGE, drop=2.1, skin=4, lean=0.3, twist=-0.55, head_turn=-0.05, head_tilt=-0.18)
    dress_body(sc, f, cross_strap=False)
    face = unit(_rot(f, (0, -1, 0)))
    gR = f.J["shoulderR"] + np.array([-2.2, 1.0, 5.0])
    sR = unit((-0.55, 0.35, 0.75))
    _hold_shaft(f, R, gR, sR, face, pole=(-1, 0.4, -0.3))
    gL = f.J["shoulderL"] + _rot(f, (-2.2, -5.4, -0.2))
    sL = unit(_rot(f, (-0.2, -0.35, 1)))
    _hold_shaft(f, L, gL, sL, (0, 0, 1), pole=(1, 0.2, -0.8))
    dress_arms(sc, f)
    with sc.scaled(1.2, pivot=f.J["gripR"].copy()):  # plain steel, no ward runes; a fifth bigger
        trench_axe(sc, f.J["gripR"] - sR * 0.1, sR, unit(face + np.array([-0.4, 0, 0.6])), length=6.4, head=1.8,
                   rune=False)
    with sc.scaled(1.2, pivot=f.J["gripL"].copy()):
        trench_axe(sc, f.J["gripL"], sL, face, length=3.6, head=1.1, rune=False)
    # a huge machine gun slung across his back, butt at the right hip, the shrouded barrel jutting up past the left
    # shoulder, pan magazine outward; a webbing strap holds it across the chest
    Pb = f.t(-0.3, 2.6, 20.2)
    db = unit(f.t(0.62, 2.6, 21.0) - f.t(0, 2.6, 20.2))
    ub = unit(f.t(0, 3.6, 20.2) - Pb)
    lmg(sc, Pb, db, ub, s=1.6)
    sc.torus(f.t(0, 0.4, 20.6), unit(_rot(f, (0.62, 0.0, 0.78))), 2.95, 0.16, Rv=2.15, colour=C["LEATHER"], k=0.06)
    for i in range(2):  # stick grenades shoved through the belt
        c = f.t(1.4 + 0.6 * i, -1.9, 16.4)
        sc.capsule(c + (0, 0, -1.1), c + (0, 0.2, 0.2), 0.12, None, C["WOOD"], k=0.03)
        sc.cylinder(c + (0, 0.1, 0.75), (0, 0.15, 1), 0.38, 0.5, 0.1, "#4f5a46", k=0.04)
    f.head()
    f.hair("short", C["HAIR"])
    hp, hc = f.hp, f.J["head"]
    hx_, hy_ = unit(hp(1, 0, 0) - hc), unit(hp(0, 1, 0) - hc)
    with sc.dense(2.0):
        # lunatic: one brow shot up, the other knotted down, eyes bulging white with pinprick pupils looking two
        # ways, a wide manic grin-scream
        for s, lift in ((-1, 0.55), (1, 0.05)):
            sc.capsule(hp(s * 0.16, -1.6, 0.36 + lift * 0.3), hp(s * 0.98, -1.34, 0.72 + lift), 0.14, 0.1, C["HAIR"],
                       sharp=0.97, k=0.08)
        for s, (lx, lz) in ((-1, (0.06, 0.04)), (1, (-0.08, -0.03))):
            sc.sphere(hp(s * 0.52, -1.4, 0.05), 0.29, C["WHITE"], sharp=1.0, k=0.02)
            sc.sphere(hp(s * 0.52 + lx, -1.7, 0.05 + lz), 0.075, "#101010", sharp=1.0, k=0.01)
        sc.ellipsoid(hp(0, -1.62, -1.15), (0.62, 0.4, 0.42), None, op="s", k=0.08)  # mouth stretched wide
        sc.sphere(hp(0, -1.2, -1.12), 0.36, "#3a1210", k=0.05)
        sc.box(hp(0, -1.4, -0.84), (0.5, 0.09, 0.08), 0.04, C["WHITE"], k=0.03, sharp=1.0, axes=(hx_, hy_))  # teeth
        sc.box(hp(0, -1.36, -1.46), (0.42, 0.09, 0.07), 0.04, C["WHITE"], k=0.03, sharp=1.0, axes=(hx_, hy_))
    up = hz_(hp, hc)
    sc.torus(hp(0, 0.1, 0.75), up, 1.62, 0.24, Rv=1.86, colour=C["WHITE"], k=0.08, noise=(0.03, 7, 2))  # bandage
    q = sc.surface(hp(0.5, -4.0, 0.8), unit(hp(0, 1, 0) - hc))
    if q is not None:
        sc.ellipsoid(q, (0.32, 0.1, 0.22), C["RED"], k=0.03, sharp=1.0)  # seeping through
    sc.chain([hp(0.35, 1.85, 0.7), hp(0.7, 3.0, 0.5), hp(0.9, 3.9, -0.2)], [0.22, 0.18, 0.12], C["WHITE"], k=0.08,
             noise=(0.03, 7, 2))
    sc.chain([hp(-0.2, 1.85, 0.65), hp(-0.3, 2.9, 0.0), hp(-0.1, 3.5, -0.9)], [0.2, 0.16, 0.11], C["WHITE"], k=0.08,
             noise=(0.03, 7, 2))
    return f


def lg_radio(sc):
    """Wireless operator in a hunched, running crouch: a big valve wireless set on his back, its valves glowing orange, and
    a tall whip antenna, handset clamped to his ear, his free hand knifing forward to call the shot onto a target."""
    HUNCH = (((-2.6, -3.0, 8.9), (-2.9, -1.4, 4.1), (-0.35, -1, 0)), ((2.3, 1.6, 7.6), (2.5, 4.6, 4.2), (0.2, -1, 0.3)))
    f = soldier(sc, 17, legs=HUNCH, drop=3.0, skin=2, lean=0.38, twist=-0.45, head_turn=-0.25, head_tilt=-0.2)
    dress_body(sc, f)
    hp, hc = f.hp, f.J["head"]
    hx = unit(hp(1, 0, 0) - hc)
    ear = hp(1.55, -0.2, -0.25)
    place_hand(f, L, ear + hx * 0.35 + (hp(0, -1, 0) - hc) * 0.3, unit(hp(0, -0.15, 1) - hc), -hx, pole=(1, -0.3, -0.6))
    pt = unit(_rot(f, (-0.35, -1, 0.25)))
    place_hand(f, R, f.J["shoulderR"] + pt * 6.4 + np.array([0, 0, 0.6]), pt, _rot(f, (1, 0, 0)), "open",
               pole=(-1, 0.3, -0.5))
    dress_arms(sc, f)
    g = f.J["gripL"]
    hs_d = unit(hp(0, -0.6, -1) - hc)
    sc.capsule(g - hs_d * 0.7, g + hs_d * 0.9, 0.22, 0.24, "#2a2622", k=0.05, mat="gloss")  # handset
    sc.sphere(g - hs_d * 0.8, 0.3, "#2a2622", k=0.05, mat="gloss")
    sc.sphere(g + hs_d * 1.0, 0.3, "#2a2622", k=0.05, mat="gloss")
    # the wireless set: a big crated box on a pack frame, dials, a cage of lit valves, the whip antenna
    BOX = "#5d6650"
    sc.material("satin", BOX)
    ux = _rot(f, (1, 0, 0))
    c = f.t(0, 3.05, 21.0)
    up = unit(f.t(0, 0, 22.0) - f.t(0, 0, 20.0))  # the set lies along his bent back, not upright
    uy = ortho_(up, _rot(f, (0, 1, 0)))
    ux = ortho_(up, ux)
    sc.box(c, (2.0, 1.05, 2.6), 0.2, BOX, axes=(ux, uy), k=0.15)
    sc.box(c + uy * 1.1, (1.75, 0.06, 2.3), 0.08, C["WOOD"], axes=(ux, uy), k=0.05)  # lid
    for z in (-1.6, 1.6):
        sc.torus(c + up * z, up, 2.05, 0.12, Rv=1.1, u=ux, colour=C["LEATHER"], k=0.05)  # straps
    for sx in (-1, 1):
        sc.torus(f.t(sx * 1.6, 0.6, 22.6), unit(_rot(f, (1, 0, 0.15 * sx))), 1.6, 0.14, Rv=2.2, colour=C["LEATHER"],
                 k=0.06)
    top = c + up * 2.6
    for i, sx in enumerate((-0.9, -0.3, 0.3)):  # valves in a brass cage
        p = top + ux * sx + _rot(f, (0, -0.2, 0))
        # a thermionic valve: clear glass envelope, its heater glowing orange through the lower half, and the
        # silvery getter flash on top; electric, not arcane
        sc.capsule(p, p + (0, 0, 0.75), 0.22, 0.18, "#d9d2bf", k=0.05, mat="clear")
        sc.capsule(p + (0, 0, 0.1), p + (0, 0, 0.38), 0.228, None, C["FLAME"], k=0.04, mat="glow")
        sc.sphere(p + (0, 0, 0.8), 0.13, C["STEEL"], k=0.04, mat="metal")
        sc.torus(p + (0, 0, 0.35), (0, 0, 1), 0.27, 0.05, colour=C["BRASS"], k=0.02)
    sc.capsule(top + ux * -1.1 + (0, 0, 0.95), top + ux * 0.5 + (0, 0, 0.95), 0.07, None, C["BRASS"], k=0.03)
    for sx in (-1.1, 0.5):
        sc.capsule(top + ux * sx, top + ux * sx + (0, 0, 0.95), 0.07, None, C["BRASS"], k=0.03)
    for sx in (-1.0, 0.0, 1.0):  # dials on the side facing out
        q = c + ux * 2.05 + up * (sx * 0.9)
        sc.cylinder(q, ux, 0.32, 0.1, 0.05, C["BOOT"], k=0.03)
        sc.box(q + ux * 0.1 + (0, 0, 0.12), (0.04, 0.05, 0.18), 0.02, C["WHITE"], k=0.01)
    base_a = top + ux * 1.3 + _rot(f, (0, 0.4, 0))
    sc.cylinder(base_a + (0, 0, 0.2), (0, 0, 1), 0.3, 0.25, 0.08, C["BRASS"], k=0.04)
    whip = [base_a, base_a + (0.3, 0.6, 4.0), base_a + (0.9, 1.6, 8.0), base_a + (1.8, 3.0, 11.0)]
    sc.chain(whip, [0.16, 0.14, 0.12, 0.1], C["STEEL"], k=0.03)
    sc.sphere(whip[-1], 0.24, C["STEEL"], k=0.04, mat="metal")  # plain steel ball on the whip's tip
    cord = [g + hs_d * 1.0]  # coiled cord down to the set
    end = c + ux * 2.0 + (0, 0, -1.2)
    for t in np.linspace(0.12, 1, 8):
        cord.append(cord[0] + (end - cord[0]) * t + np.array([0, 0, -1.2 * np.sin(np.pi * t)]) +
                    hx * 0.18 * (1 if (t * 8) % 2 < 1 else -1))
    sc.chain(cord, [0.09] * len(cord), "#2a2622", k=0.05)
    helmet(sc, f, tip=0.3)  # tipped back off his brow: the hunch pitches his head down
    f.beard("short", "#2a1c14")
    return f


def lg_sniper(sc):
    """Sniper braced on a boulder: left boot up on the rock, weight thrown forward over the raised knee, a long
    scoped rifle aimed down-range with the cheek on the stock, the right leg braced far back."""
    ROCK = np.array([2.7, -4.2, 3.0])
    materials(sc)
    legion_base(sc, 18)
    sc.ellipsoid(ROCK + (0, 0.3, 0), (2.7, 2.5, 4.3), "#7a756d", k=0.3, noise=(0.1, 2.5, 0), clip=((0, 0, -1), (0, 0, 2.9)))
    sc.ellipsoid(ROCK + (1.6, 1.4, 0), (1.6, 1.4, 2.4), "#6f6a62", k=0.6, noise=(0.1, 3, 0), clip=((0, 0, -1), (0, 0, 2.9)))
    with sc.part("base"):  # a scree of smaller rocks round the boulder and across the base
        for x, y, rx, ry, rz, col in ((-5.5, -5.0, 1.5, 1.2, 1.1, "#7a756d"), (-7.5, 1.5, 1.1, 1.3, 0.9, "#6f6a62"),
                                      (6.8, -0.5, 1.2, 1.0, 1.0, "#6f6a62"), (-6.2, 6.9, 1.4, 1.0, 0.8, "#7a756d"),
                                      (4.4, 6.8, 0.9, 0.8, 0.6, "#827d74"), (0.4, -7.6, 0.8, 0.7, 0.5, "#827d74"),
                                      (5.3, -6.4, 0.7, 0.6, 0.45, "#6f6a62"), (-7.8, -2.6, 0.6, 0.5, 0.4, "#827d74")):
            sc.ellipsoid((x, y, 2.9), (rx, ry, rz), col, k=0.3, noise=(0.08, 3, 0), clip=((0, 0, -1), (0, 0, 2.7)))
    f = Figure(sc, C["SKIN"][0], build="avg", drop=1.2, lean=0.4, twist=-0.5, head_tilt=0.3, head_turn=0.1)
    f.leg(R, (-2.6, 2.8, 9.6), (-3.3, 5.4, 4.2), foot=(-0.5, -1, 0.15))
    f.leg(L, (2.5, -4.6, 13.0), (2.5, -4.5, 7.9), grounded=False)

    def foot(side, colour, scale=1.0):  # the raised boot stands on the rock top, not the base
        if side == L:
            an = f.J["ankleL"]
            sc.ellipsoid(an + (0.1, -0.85, -0.45), (0.7, 1.5, 0.58), colour, axes=((1, 0, 0), (0, 1, 0)), k=0.3,
                         sharp=0.85)
            sc.sphere(an + (0, 0.25, -0.35), 0.62, colour, k=0.3, sharp=0.85)
        else:
            Figure.foot(f, side, colour, scale)
    f.foot = foot
    dress_body(sc, f)
    d = unit((np.sin(f.twist), -np.cos(f.twist), -0.08))
    u = np.array([0, 0, 1.0])
    butt = f.J["shoulderR"] + _rot(f, (0.45, -0.75, -0.45))
    P0 = butt + d * 3.4 + u * 0.3
    hold(f, P0, d, u, fore=2.8, poleR=(-1, 0.4, -0.5), poleL=(0.5, -0.2, -1), girth=0.2)
    dress_arms(sc, f)
    rifle(sc, P0, d, u, scope=True, T=RIFLE_T)
    sc.capsule(P0 + d * 8.5, P0 + d * 10.4, 0.17, 0.16, C["STEEL"], k=0.03, sharp=1.0)  # long barrel
    sc.cylinder(P0 + d * 10.4, d, 0.25, 0.3, 0.05, C["STEEL"], k=0.03)
    cap(sc, f)
    return f


def lg_cursed_blade(sc):
    """Cursed blade: a soldier dropped into a deep side lunge, torso wrenched round, the right arm flung out with a
    living sword that has grown into him: swollen black veins and blood tendrils run from the bared forearm into a
    fleshy hilt, the ribbed, tooth-edged blade carries a staring eye; his left hand clutches the cursed arm."""
    BLOOD, FLESH, DARK, BONE, VEIN, EYE = "#7a1018", "#8a3a3a", "#2a0a12", "#d8cdb0", "#3a1424", "#ff4a2a"
    SIDE = (((-4.6, -1.6, 7.6), (-5.8, -1.0, 4.1), (-0.6, -1, 0)), ((3.2, 0.8, 9.2), (5.4, 1.6, 4.1), (0.5, -1, 0.2)))
    f = soldier(sc, 19, legs=SIDE, drop=3.0, skin=3, lean=0.3, twist=-0.8, head_turn=-0.3, head_tilt=-0.15)
    sc.material("gloss", BLOOD, FLESH, EYE)
    sc.material("glow", EYE)
    dress_body(sc, f)
    d = unit((-0.8, -0.35, 0.5))  # the blade sweeps out to his right, edge-on to the front camera
    g = f.J["shoulderR"] + np.array([-5.6, -2.4, 1.8])
    _hold_shaft(f, R, g, d, (0, 1, -0.3), pole=(0, 0.6, -1))
    el, wr = f.J["elbowR"], f.J["wristR"]
    fa = unit(wr - el)
    _hold_shaft(f, L, el + (wr - el) * 0.35, fa, (0, 0.3, -1), pole=(0.6, -0.4, -1))  # clutching the cursed arm
    dress_arms(sc, f, bare=(R,))
    g = f.J["gripR"]
    w = unit(np.cross((0, -1, 0), d))  # edge direction (blade flat faces the camera)
    n = np.cross(d, w)
    # hilt: a fleshy grip, a bony knuckled guard, a pommel knot
    sc.capsule(g - d * 0.9, g + d * 0.9, 0.24, 0.26, FLESH, k=0.05, noise=(0.03, 8, 0))
    sc.sphere(g - d * 1.05, 0.36, DARK, k=0.08, noise=(0.03, 8, 0))
    gd = g + d * 1.05
    for s_ in (-1, 1):
        sc.chain([gd, gd + w * s_ * 0.8 + d * 0.15, gd + w * s_ * 1.4 - d * 0.35], [0.3, 0.22, 0.08], BONE, k=0.08)
    sc.ellipsoid(gd + d * 0.25, (0.55, 0.45, 0.42), DARK, axes=(w, d), k=0.12)
    # the eye, set in the root of the blade
    e = gd + d * 0.75 + n * 0.25
    sc.ellipsoid(e, (0.75, 0.55, 0.35), FLESH, axes=(d, w), k=0.1)
    sc.sphere(e + n * 0.15, 0.42, BONE, k=0.03, sharp=1.0)
    sc.sphere(e + n * 0.45, 0.2, EYE, k=0.02, sharp=1.0, mat="glow")
    sc.sphere(e + n * 0.6, 0.08, "#100404", k=0.01, sharp=1.0)
    for s_ in (-1, 1):  # lids
        sc.capsule(e + d * -0.4 + w * s_ * 0.3 + n * 0.3, e + d * 0.4 + w * s_ * 0.3 + n * 0.3, 0.1, None, FLESH, k=0.05)
    # blade: ribbed flesh-steel segments tapering to a hooked tip, teeth along both edges
    L_ = 7.0
    for i in range(8):
        t = 2.3 + L_ * i / 8
        wd = 0.85 - 0.07 * i
        c = g + d * t
        sc.box(c, (wd, 0.5, 0.13), 0.08, BLOOD if i % 2 else DARK, axes=(w, d), k=0.12)
        sc.torus(c + d * 0.42, d, wd * 0.55, 0.09, Rv=0.13, u=w, colour=BONE, k=0.05)
        for s_ in (-1, 1):
            if (i + (s_ > 0)) % 2 == 0 or i > 6:
                continue
            b = c + w * s_ * (wd - 0.05)
            sc.capsule(b, b + w * s_ * 0.45 + d * 0.3, 0.13, 0.05, BONE, k=0.03)  # teeth
    tip = g + d * (2.3 + L_)
    sc.chain([tip - d * 0.6, tip, tip + d * 0.8 + w * 0.35], [0.28, 0.2, 0.07], DARK, k=0.08)
    sc.chain([g + d * 1.9, g + d * 5.0 - w * 0.05, tip], [0.1, 0.09, 0.07], EYE, k=0.03, mat="glow")  # blood channel
    # veins and blood tendrils binding forearm to hilt
    rng = np.random.default_rng(19)
    a0, b0 = perp_frame(fa)
    for i in range(4):
        ang = i * np.pi / 2 + 0.4
        pts = []
        for j, t in enumerate(np.linspace(-0.1, 1.0, 6)):
            r_ = 0.58 - 0.12 * t
            q = el + (wr - el) * t + (a0 * np.cos(ang + 0.6 * t) + b0 * np.sin(ang + 0.6 * t)) * r_
            pts.append(q)
        pts.append(g - d * 0.6 + (a0 * np.cos(ang) + b0 * np.sin(ang)) * 0.28)
        sc.chain(pts, [0.13] * len(pts), VEIN, k=0.04, sharp=0.95)
    for i in range(3):  # tendrils arcing off the wrist into the guard
        o = unit(rng.normal(size=3))
        sc.chain([wr + o * 0.4, (wr + gd) / 2 + o * 0.9 + (0, 0, 0.3), gd + o * 0.3], [0.15, 0.13, 0.11], BLOOD, k=0.05)
    for i in range(3):  # blood dripping from the blade onto the stones
        c = g + d * (3.0 + 1.8 * i) - w * 0.5
        sc.chain([c, c + (0, 0, -0.5), c + (0, 0, -1.0)], [0.12, 0.1, 0.13], BLOOD, k=0.04)
    helmet(sc, f)
    return f


def trench_shotgun(sc, P0, d, u, pump=0.0):
    """Pump trench gun: P0 = bore above the grip, d forward, u up. pump: how far the slide is racked back."""
    with grip_scaled(sc, P0, d, u, SHOTGUN_S):
        _trench_shotgun(sc, P0, d, u, pump)


def _trench_shotgun(sc, P0, d, u, pump=0.0):
    d, u, v = _frame(d, u)
    ax, W, S = (v, d), C["WOOD"], C["STEEL"]
    sc.capsule(P0 - u * 0.45 + d * 0.1, P0 - d * 1.5 - u * 0.75, 0.27, 0.3, W, k=0.08)          # wrist
    sc.box(P0 - d * 2.7 - u * 0.85, (0.3, 1.2, 0.52), 0.15, W, axes=ax, k=0.2)                # butt
    sc.box(P0 - d * 3.85 - u * 0.9, (0.33, 0.1, 0.6), 0.05, S, axes=ax, k=0.04, sharp=1.0)
    sc.box(P0 + d * 0.7, (0.3, 1.0, 0.42), 0.1, S, axes=ax, k=0.05, sharp=1.0)                # receiver
    sc.torus(P0 + d * 0.15 - u * 0.55, v, 0.26, 0.07, colour=S, k=0.02, sharp=1.0)
    sc.capsule(P0 + d * 1.5, P0 + d * 5.6, 0.17, None, S, k=0.03, sharp=1.0)                  # barrel
    sc.capsule(P0 + d * 1.5 - u * 0.36, P0 + d * 4.9 - u * 0.36, 0.15, None, S, k=0.03, sharp=1.0)  # magazine tube
    f0 = P0 + d * (2.4 - pump) - u * 0.4
    sc.capsule(f0 - d * 0.6, f0 + d * 0.6, 0.27, None, W, k=0.05)                            # slide
    for t in np.linspace(-0.45, 0.45, 4):
        sc.torus(f0 + d * t, d, 0.27, 0.05, colour=C["WOOD"], k=0.02)
    for t in np.linspace(2.0, 5.0, 6):                                                        # heat shield
        sc.torus(P0 + d * t + u * 0.02, d, 0.29, 0.06, colour="#3c3f44", k=0.02, sharp=1.0)
    sc.capsule(P0 + d * 1.9 + u * 0.3, P0 + d * 5.2 + u * 0.3, 0.07, None, "#3c3f44", k=0.03)
    sc.box(P0 + d * 5.3 - u * 0.4, (0.12, 0.2, 0.18), 0.04, S, axes=ax, k=0.02)               # bayonet lug
    sc.capsule(P0 - d * 3.4 - u * 1.0, P0 + d * 4.4 - u * 0.5, 0.07, None, C["LEATHER"], k=0.03)


def muzzle_flash(sc, tip, d, rng):
    d = unit(d)
    a, b = perp_frame(d)
    sc.sphere(tip + d * 0.4, 0.45, C["FLAME"], k=0.1, mat="glow")
    for i in range(7):
        ang = i * 2 * np.pi / 7 + rng.uniform(-0.3, 0.3)
        o = unit(d * rng.uniform(1.0, 2.2) + (a * np.cos(ang) + b * np.sin(ang)) * rng.uniform(0.4, 0.9))
        sc.capsule(tip + d * 0.4, tip + d * 0.4 + o * rng.uniform(1.0, 2.0), 0.24, 0.1, C["FLAME"], k=0.05, mat="glow")


def lg_shotgunner(sc):
    """Trench sweeper walking his fire forward: mid-stride with the back heel kicked up on its toes, leaning back from
    the recoil, a pump trench gun fired from the hip with the slide racked and a flash at the muzzle."""
    STEP = (((-1.7, 2.6, 9.4), (-1.9, 5.2, 5.0), (-0.3, -1, 0)), ((2.0, -3.6, 10.0), (2.2, -4.9, 4.2), (0.25, -1, 0.15)))
    materials(sc)
    legion_base(sc, 20)
    f = Figure(sc, C["SKIN"][4], build="avg", drop=0.9, lean=-0.12, twist=-0.65, head_turn=0.2, head_tilt=0.05)
    for side, (kn, an, ft) in zip((R, L), STEP):
        f.leg(side, kn, an, foot=ft, grounded=side == L)

    def foot(side, colour, scale=1.0):  # the trailing boot stands on its toes
        if side == R:
            an = f.J["ankleR"]
            fd = unit((0.0, -0.45, -1))
            sc.ellipsoid(an + fd * 1.0 + (0, 0, 0.05), (0.7, 1.5, 0.58), colour, axes=((1, 0, 0), fd), k=0.3, sharp=0.85)
        else:
            Figure.foot(f, side, colour, scale)
    f.foot = foot
    dress_body(sc, f)
    d = unit((np.sin(f.twist), -np.cos(f.twist), 0.12))
    u = np.array([0, 0, 1.0])
    P0 = f.J["shoulderR"] + _rot(f, (1.4, -3.0, -3.3))
    pump = 0.6
    hold(f, P0, d, u, fore=2.4 - pump, poleR=(-1, 0.6, -0.4), poleL=(0.6, -0.3, -1), scale=SHOTGUN_S)
    dress_arms(sc, f)
    trench_shotgun(sc, P0, d, u, pump=pump)
    G0 = P0 - unit(u - d * 0.25) * 0.85
    muzzle_flash(sc, G0 + (P0 + d * 5.7 - G0) * SHOTGUN_S, d, np.random.default_rng(20))
    for i in range(6):  # shell loops on a bandolier across the chest
        q = sc.surface(f.t(-1.7 + 0.65 * i, -5, 18.9 + 0.55 * i), _rot(f, (0, 1, 0)))
        if q is not None:
            sc.capsule(q + (0, 0, -0.35), q + (0, 0, 0.35), 0.16, None, "#7a2a20", k=0.03)
            sc.cylinder(q + (0, 0, 0.42), (0, 0, 1), 0.17, 0.1, 0.04, C["BRASS"], k=0.02)
    helmet(sc, f)
    return f


def lg_sword_pistol(sc):
    """Duelling officer side-on in a fencer's guard, weight sunk on the back leg: sabre extended at the enemy, the
    revolver drawn in his free hand and held low at the hip, levelled the same way, on a short coiled lanyard;
    peaked cap and moustache."""
    GUARD = (((-4.2, -0.9, 9.6), (-5.7, -0.7, 4.1), (-1, -0.25, 0)), ((2.4, 0.9, 8.7), (3.2, 1.4, 4.1), (0.35, -1, 0)))
    f = soldier(sc, 21, legs=GUARD, drop=1.9, skin=1, lean=-0.04, twist=-1.0, head_turn=-0.25, head_tilt=0.05)
    dress_body(sc, f, pouches=False)
    face = unit(_rot(f, (0, -1, 0)))
    d = unit(face + np.array([0, 0, 0.3]))
    g = f.J["shoulderR"] + face * 5.6 + np.array([0, 0, -0.9])
    _hold_shaft(f, R, g, d, (0, 0, -1), pole=(0, 0.6, -1))
    fwd = unit(face + np.array([0, 0, -0.08]))
    s_ = unit(np.array([0, 0, 1.0]) - fwd * fwd[2])
    place_hand(f, L, f.J["shoulderL"] + _rot(f, (0.7, -2.9, -4.5)), fwd, -np.cross(s_, fwd), pole=(1, 0.6, -0.5))
    dress_arms(sc, f)
    revolver(sc, f.J["gripL"], unit(f.J["gripaxisL"]), fwd, s=REVOLVER_S)
    sword(sc, f.J["gripR"], f.J["gripaxisR"], 7.6, width=0.22, curved=0.06, blade="#c3c7cf", hilt=C["BRASS"],
          grip=C["LEATHER"], guard=1.2, face=(0, 0, 1))
    g_ = f.J["gripR"]
    sc.torus(g_ + unit(f.J["gripaxisR"]) * 0.2, unit(f.J["gripaxisR"]), 0.55, 0.08, colour=C["BRASS"], k=0.03)  # knuckle bow
    # the empty flap holster on the left hip, its flap hanging open; a short coiled lanyard from the revolver's butt
    c = f.J["hipL"] + np.array([1.5, -0.6, -0.3])
    sc.box(c, (0.32, 0.55, 0.85), 0.15, C["LEATHER"], k=0.08)
    sc.box(c + (0.05, -0.3, 0.55), (0.36, 0.1, 0.5), 0.06, C["LEATHER"], axes=((1, 0, 0), unit((0, -0.6, 1))), k=0.05)
    sc.sphere(c + (0.36, 0, 0.6), 0.1, C["BRASS"], k=0.02)
    butt = f.J["gripL"] - unit(f.J["gripaxisL"]) * 0.55 * REVOLVER_S
    ring = f.t(1.9, -0.9, 17.2)
    sc.torus(ring, _rot(f, (1, 0, 0)), 0.22, 0.08, colour=C["BRASS"], k=0.02)          # lanyard ring on the belt
    ax = ring - butt
    n_ = max(int(np.linalg.norm(ax) / 0.3), 3)
    u_, v_ = perp_frame(unit(ax))
    Z_ = np.array([0, 0, 1.0])
    coil = [butt + ax * t + Z_ * (-0.9 * np.sin(np.pi * t)) + (u_ * np.cos(a_) + v_ * np.sin(a_)) * 0.2
            for t, a_ in zip(np.linspace(0, 1, n_ * 4), np.linspace(0, 2 * np.pi * n_, n_ * 4))]
    sc.chain(coil, [0.1] * len(coil), C["WHITE"], k=0.03)                                 # sagging, curly
    cap(sc, f, hair_style=None)
    f.beard("moustache", C["HAIR"])
    for i, c_ in enumerate((C["RED"], "#2f4f8a", "#d8c36a")):  # medal ribbons
        q = sc.surface(f.t(1.25 + (i - 1) * 0.3, -5, 22.95), _rot(f, (0, 1, 0)))
        if q is not None:
            sc.box(q - face * 0.05, (0.14, 0.07, 0.1), 0.02, c_, sharp=1.0, k=0.02)
    return f


def lg_ghillie(sc):
    """Ghillie sniper lying prone, chest propped on his elbows, left leg frogged out, buried under a shaggy burlap
    mound of strips in uniform browns and olives; a long scoped rifle on a bipod, wrapped in rags, scope to his eye."""
    STRIPS = (C["WOOL"], C["WOOL_DK"], C["KHAKI"], "#5d6650", "#4a4436", "#3f4a32", "#7d6a48")
    LEAF = ("#4f5a3a", "#5d6650", "#6b6a3e")
    PITCH, YAW = 1.38, -1.05
    materials(sc)
    legion_base(sc, 16, radius=16.0)  # a big round base: the prone figure lies along its diameter
    f = Figure(sc, C["SKIN"][3], build="avg", head_tilt=-1.12, head_turn=0.18)
    Rp = _rotm((1, 0, 0), PITCH)
    Fd = lambda v: Rp.T @ np.asarray(v, float)  # noqa: E731
    d, u = unit((0.05, -1, 0.035)), np.array([0, 0, 1.0])
    target = np.array([0.0, 2.6, 3.15])
    for _ in range(2):  # second pass centres the figure (muzzle to heels) on the base
        A = f.t(0, -1.45, 16.3)
        pv = np.linalg.lstsq(np.eye(3) - Rp, target - Rp @ A, rcond=None)[0]
        W = lambda p: pv + Rp @ (np.asarray(p, float) - pv)  # noqa: E731  figure frame -> lying frame
        Fp = lambda p: pv + Rp.T @ (np.asarray(p, float) - pv)  # noqa: E731
        hipR, hipL = W(f.J["hipR"]), W(f.J["hipL"])
        knR = np.array([hipR[0] - 0.9, hipR[1] + 6.2, 3.55])  # right leg straight back, flat on the ground
        anR = np.array([knR[0] - 1.4, knR[1] + 5.0, 3.4])
        knL = np.array([hipL[0] + 3.6, hipL[1] + 4.4, 3.6])  # left leg frogged out
        anL = np.array([knL[0] - 0.6, knL[1] + 5.0, 3.4])
        eye = W(f.hp(-0.52, -1.6, 0.0))
        P0 = eye + d * 1.55 - u * 0.68 + np.array([-0.1, 0, 0])  # scope eyepiece just ahead of the right eye
        target[1] -= ((P0 + d * 10.0)[1] + anR[1] + 3.6) / 2  # muzzle may overhang a little, boots may not
    with sc.rotated((0, 0, 1), YAW, pivot=(0, 0, 3)):
        with sc.rotated((1, 0, 0), PITCH, pivot=pv):
            f.leg(R, Fp(knR), Fp(anR), grounded=False)
            f.leg(L, Fp(knL), Fp(anL), grounded=False)
            f.trousers(C["TROUSERS"], thick=0.22, to=0.6)
            for sd, fv in ((R, (-0.35, 0.75, -0.55)), (L, (0.35, 0.75, -0.55))):
                an, kn = f.J["ankle" + sd], f.J["knee" + sd]
                sc.capsule(an, an + (kn - an) * 0.4, 0.66, 0.74, C["BOOT"], k=0.3, sharp=0.9)
                fd = unit(Fd(fv))
                sc.ellipsoid(an + fd * 0.85, (0.68, 1.45, 0.58), C["BOOT"], axes=(perp_frame(fd)[0], fd), k=0.3,
                             sharp=0.9)
            f.torso(colour=C["WOOL"], chest=False)
            f.shirt(C["WOOL"], thick=0.2)
            hold(f, Fp(P0), Fd(d), Fd(u), fore=3.0, poleR=Fd((-1, 0.3, -1)), poleL=Fd((1, 0.2, -1)))
            for sd in (R, L):
                f.sleeve(sd, C["WOOL"], thick=0.14, to=0.9, cuff=C["WOOL_DK"])
            f.head()
            f.brows(C["HAIR"], 0.9)
            hp, hc = f.hp, f.J["head"]
            hu = hz_(hp, hc)
            c = hp(0, 0.1, 0.75)
            sc.ellipsoid(c + hu * 0.15, (1.85, 1.95, 1.2), C["HELM"], axes=(unit(hp(1, 0, 0) - hc), unit(hp(0, 1, 0) - hc)),
                         k=0.15, sharp=0.97, clip=(-hu, c - hu * 0.1), clipk=0.05)
            sc.cylinder(c, hu, 2.6, 0.08, 0.06, C["HELM"], k=0.1)
            with sc.detail(0.08):  # burnt-cork stripes across the face
                for x0, z0 in ((-0.9, -0.3), (0.9, -0.3), (-0.6, -0.75), (0.6, -0.75)):
                    for t in np.linspace(-0.25, 0.25, 6):
                        q = sc.surface(hp(x0 + t, -3.0, z0 + t * 0.4), unit(hp(0, 1, 0) - hc))
                        if q is not None:
                            sc.point(q, "#3a3426", 1.0)
        rifle(sc, P0, d, u, scope=True, T=RIFLE_T)
        sc.capsule(P0 + d * 8.5, P0 + d * 10.6, 0.17, 0.16, C["STEEL"], k=0.03, sharp=1.0)  # long barrel
        sc.cylinder(P0 + d * 10.6, d, 0.25, 0.3, 0.05, C["STEEL"], k=0.03)
        for s in (-1, 1):  # bipod
            sc.capsule(P0 + d * 6.6 - u * 0.3, P0 + d * 7.4 + np.array([s * 1.1, 0, 0]) - u * (P0[2] - 3.0), 0.1, None,
                       C["STEEL"], k=0.03)
        rng = np.random.default_rng(16)
        for t in np.linspace(-3.2, 7.6, 10):  # burlap wound round the rifle, rags hanging off it
            if -0.8 < t < 2.6:
                continue
            c = P0 + d * t - u * 0.15
            col = STRIPS[rng.integers(len(STRIPS))]
            sc.torus(c, d, 0.36, 0.12, colour=col, k=0.06, noise=(0.03, 8, 2))
            sc.capsule(c - u * 0.2, c + np.array([rng.uniform(-0.6, 0.6), rng.uniform(-0.3, 0.3), -1.1]), 0.16, 0.09,
                       col, k=0.08, noise=(0.03, 8, 0))
        # the ghillie: a draped burlap mound over back and thighs, then strips dropped over everything from above
        shC = (W(f.J["shoulderR"]) + W(f.J["shoulderL"])) / 2
        pel = W(f.J["pelvis"])
        clip = ((0, 0, -1), (0, 0, 3.0))
        for cc, rr in ((shC + (0, 1.0, 0.3), (3.5, 3.0, 1.9)), (pel + (0.3, 0, 0.2), (3.3, 4.2, 1.6)),
                       ((pel + (knR + knL) / 2) / 2 + (0.6, 1.0, -0.2), (4.0, 3.6, 1.25))):
            sc.ellipsoid(cc, rr, C["WOOL_DK"], k=0.9, noise=(0.12, 3, 0), clip=clip)
        hc_ = W(f.hp(0, 0.2, 0.9))
        mounds = [(shC + (0, 1.0, 0.3), (3.5, 3.0, 1.9), 75), (pel + (0.3, 0, 0.2), (3.3, 4.2, 1.6), 75),
                  ((pel + (knR + knL) / 2) / 2 + (0.6, 1.0, -0.2), (4.0, 3.6, 1.25), 65), (hc_, (2.0, 2.0, 1.3), 22)]
        for sd in (R, L):  # rags hanging off both sleeves
            sh_, el_, wr_ = (W(f.J[k_ + sd]) for k_ in ("shoulder", "elbow", "wrist"))
            for t in np.linspace(0.1, 1.85, 9):
                q = sh_ + (el_ - sh_) * t if t <= 1 else el_ + (wr_ - el_) * (t - 1)
                q = q + np.array([0, 0, 0.45])
                col = STRIPS[rng.integers(len(STRIPS))]
                end = q + np.array([rng.uniform(-0.7, 0.7), rng.uniform(-0.2, 0.6), -rng.uniform(0.9, 1.5)])
                end[2] = max(end[2], 3.05)
                sc.chain([q, (q + end) / 2 + (0, 0, 0.15), end], [0.24, 0.2, 0.12], col, k=0.1, noise=(0.04, 8, 0))
        for cc, rr, n in mounds:  # strips laid over the top of each mound (sampled analytically: no probes)
            for _ in range(n):
                a, rad = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(0, 0.8))
                dx, dy = np.cos(a) * rad, np.sin(a) * rad
                q = cc + np.array([dx * rr[0], dy * rr[1], rr[2] * np.sqrt(1 - rad * rad) - 0.08])
                if q[2] < 3.4:
                    continue
                col = STRIPS[rng.integers(len(STRIPS))]
                o = unit(np.array([dx + rng.normal() * 0.25, dy * 0.5 + 0.5 + rng.normal() * 0.25, 0]))

                def lie(p, drop):  # follow the mound's top, sagging past its edge
                    ex, ey = (p[0] - cc[0]) / rr[0], (p[1] - cc[1]) / rr[1]
                    e2 = ex * ex + ey * ey
                    z = cc[2] + rr[2] * np.sqrt(1 - e2) - 0.05 if e2 < 1 else q[2] - drop
                    return np.array([p[0], p[1], max(z, 3.05)])
                ln = rng.uniform(1.0, 1.8)
                mid = lie(q + o * ln * 0.5, 0.6)
                end = lie(q + o * ln, rng.uniform(0.9, 1.6))
                sc.chain([q, mid, end], [0.26, 0.22, 0.13], col, k=0.1, noise=(0.04, 8, 0))
                if rng.random() < 0.22:  # scraps of foliage tucked into the netting
                    b_ = rng.uniform(0, np.pi)
                    sc.ellipsoid(q + (0, 0, 0.14), (0.5, 0.28, 0.1), LEAF[rng.integers(len(LEAF))],
                                 axes=((np.cos(b_), np.sin(b_), 0), (-np.sin(b_), np.cos(b_), 0)), k=0.1,
                                 noise=(0.03, 9, 0))
    f.J["head"] = rot_point(W(f.J["head"]), (0, 0, 1), YAW)
    return f


LEGION = {"lg_reporter": lg_reporter, "lg_rifleman": lg_rifleman, "lg_marksman": lg_marksman, "lg_kneeling": lg_kneeling, "lg_officer": lg_officer,
          "lg_sergeant": lg_sergeant, "lg_gunner": lg_gunner, "lg_bomber": lg_bomber, "lg_flamer": lg_flamer,
          "lg_signaller": lg_signaller, "lg_medic": lg_medic, "lg_bearer": lg_bearer, "lg_arcanist": lg_arcanist,
          "lg_psycho": lg_psycho, "lg_radio": lg_radio, "lg_axe": lg_axe, "lg_sniper": lg_sniper,
          "lg_ghillie": lg_ghillie, "lg_cursed_blade": lg_cursed_blade,
          "lg_shotgunner": lg_shotgunner, "lg_sword_pistol": lg_sword_pistol}
