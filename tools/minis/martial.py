"""Martial artists: one empty-handed fighter per army, in its uniform and palette, each with a different pose and
fighting style and a weapon stowed (slung, sheathed or holstered) so both hands stay free.
  lg_martial   trench brawler throwing a right cross: taped fists, sleeves rolled, a red bandana round the brow,
               bolt rifle slung on the back
  sq_martial   powered close-combat trooper driving a standing knee strike, one boot planted on the ground:
               armoured gauntlets with glowing knuckles, carbine locked to the pack
  rd_martial   pit fighter mid spinning back kick: bike chain wrapped round both fists, fire axe on the back
  ma_martial   combatives instructor in a low sweep: patrol cap, knife-hand guard, rifle slung, knife on the belt
  ct_martial   flagellant ascetic in a horse stance driving an open-palm strike: rope-wrapped hands, a
               sacrificial sword in a scabbard on the back, a knotted scourge at the belt
  fmr_martial  fern soldier in a dance-like side extension, arms flowing: cedar sword sheathed on the back
Built from each army's own body and kit helpers (see specialists.py / bards.py for the pattern)."""
import numpy as np

from body import sgn, R, L
from scene import unit, perp_frame
from squad import (P, soldier as sq_soldier, kit as sq_kit, helmet as sq_helmet, gear as sq_gear, gun as sq_gun,
                   place_hand)
import legion as lg
import raiders as rd
import marines as mr
import cultists as ct
import fae


def rot(f, v):
    """Turn a torso-frame direction by the figure's twist."""
    c, s_ = np.cos(f.twist), np.sin(f.twist)
    return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])


def free_foot(sc, f, side, fd, colour, s=1.18):
    """A boot drawn at the ankle's own height, toes along fd (kicks, leaps)."""
    an, kn = f.J["ankle" + side], f.J["knee" + side]
    up = unit(kn - an)
    fd = unit(fd)
    ax = np.cross(fd, up)
    ax = unit(ax) if np.linalg.norm(ax) > 1e-3 else np.array([1.0, 0, 0])
    sc.ellipsoid(an + fd * 0.85 * s - up * 0.3, (0.62 * s, 1.35 * s, 0.55 * s), colour, axes=(ax, fd), sharp=0.85,
                 k=0.3)
    sc.sphere(an - fd * 0.2 - up * 0.3, 0.55 * s, colour, sharp=0.85, k=0.3)


def strap(sc, f, colour, side=-1, z=21.0, r=0.16):
    """A sling strap over one shoulder (side -1: over the right shoulder) down to the opposite hip."""
    sc.torus(f.t(0, 0.2, z), unit(rot(f, (side * -0.6, 0.02, 0.8))), 2.95, r, Rv=1.95, colour=colour, k=0.06)


def scabbard_sword(sc, top, d, length, colour, hilt, grip, guard_w=1.2, r=0.48, chape=None):
    """A sword sheathed in a scabbard: d points from the mouth of the scabbard down toward its tip; the hilt
    stands out of `top` against d."""
    d = unit(d)
    u, v = perp_frame(d)
    sc.capsule(top, top + d * length, r, r * 0.75, colour, k=0.05, sharp=0.95)
    sc.cylinder(top + d * 0.15, d, r + 0.1, 0.2, 0.06, chape or hilt, k=0.04)                  # locket
    sc.capsule(top + d * (length - 0.5), top + d * (length + 0.15), r * 0.85, 0.2, chape or hilt, k=0.04)  # chape
    sc.box(top - d * 0.15, (guard_w, 0.16, 0.2), 0.06, hilt, axes=(u, d), k=0.04, sharp=1.0)  # crossguard
    sc.capsule(top - d * 0.2, top - d * 1.9, 0.22, 0.2, grip, k=0.04, noise=(0.02, 12, 2))  # grip
    sc.sphere(top - d * 2.1, 0.32, hilt, k=0.04, sharp=1.0)                                  # pommel


# ---------------------------------------------------------------- legion: trench brawler
def lg_martial(sc):
    """Trench brawler stepping into a full right cross, guard tight at the chin: sleeves rolled, fists taped, no
    helmet, a rolled bandana in the regiment's red knotted round the brow; his bolt rifle slung muzzle-up across
    his back."""
    C = lg.C
    f = lg.soldier(sc, 15, legs=lg.AIM, drop=1.0, lean=0.16, twist=0.5, head_turn=-0.35, head_tilt=0.12, skin=4)
    lg.dress_body(sc, f, cross_strap=False)
    cross = f.J["shoulderR"] + rot(f, (1.5, -6.9, 0.5))
    place_hand(f, R, cross, rot(f, (0.1, -1, 0)), (0, 0, -1), "fist", pole=(-1, 0.3, -0.3))
    chin = f.J["head"] + rot(f, (1.0, -2.1, -1.8))
    place_hand(f, L, chin, (0, -0.15, 1), rot(f, (-1, 0, 0)), "fist", pole=(1, 0.1, -1))
    lg.dress_arms(sc, f, bare=(R, L))
    for sd in (R, L):  # hand tape: over the knuckles and round the wrist
        f.wraps(sd, C["WHITE"], 0.35)
        g = f.J["grip" + sd]
        sc.sphere(g, 0.5, C["WHITE"], k=0.12, sharp=0.9, noise=(0.03, 8, 2))
    # bolt rifle slung across the back, muzzle up over the right shoulder
    P0 = f.t(0.4, 2.45, 20.2)
    d = unit(rot(f, (-0.72, 0.05, 0.7)))
    u = rot(f, (0, 1, 0))
    lg.rifle(sc, P0, d, u, T=lg.RIFLE_T)
    strap(sc, f, C["LEATHER"], side=-1)
    lg.canteen(sc, f)
    f.head()
    f.brows(C["HAIR"], 1.2)
    f.hair("short", C["HAIR"])
    with sc.detail(0.1):  # a rolled bandana in the regiment's red tied round the brow, knotted at the back
        hc = f.J["head"]
        hx, hn = unit(f.hp(1, 0, 0) - hc), unit(f.hp(0, 0.2, 1) - hc)
        sc.torus(f.hp(0, 0.2, 0.6), hn, 1.6, 0.27, Rv=1.78, u=hx, colour=C["RED"], k=0.1, noise=(0.03, 6, 0))
        sc.sphere(f.hp(0, 2.0, 0.3), 0.38, C["RED"], k=0.1, noise=(0.03, 6, 0))
        for o in (-0.3, 0.3):
            sc.capsule(f.hp(0, 2.05, 0.2), f.hp(o, 2.45, -1.0), 0.22, 0.12, C["RED"], k=0.08)
    return f


# ---------------------------------------------------------------- squad: powered close-combat
def power_gauntlet(sc, f, side):
    """An oversized armoured fist and vambrace with glowing knuckle studs."""
    A, AD, G, LAMP = P["ARMOR"], P["ARMOR_DK"], P["GUN"], P["LAMP"]
    el, wr, g = f.J["elbow" + side], f.J["wrist" + side], f.J["grip" + side]
    b = unit(wr - el)
    sc.capsule(el + b * 0.6, wr + b * 0.1, 0.95, 1.05, A, k=0.15, sharp=0.95)  # bulky powered vambrace
    sc.torus(wr - b * 0.25, b, 1.05, 0.15, colour=AD, k=0.04)
    h = unit(g - wr)
    u, v = perp_frame(h)
    sc.ellipsoid(g + h * 0.1, (0.95, 0.95, 0.95), AD, axes=(u, v), k=0.2, sharp=0.95)  # armoured mitt
    fwd = h
    for i, a in enumerate((-0.5, 0.0, 0.5)):  # knuckle studs across the front of the fist
        q = sc.surface(g + fwd * 3.0 + u * a, -fwd, reach=4)
        if q is not None:
            sc.sphere(q, 0.24, G, k=0.04, sharp=1.0)
            sc.sphere(q + fwd * 0.12, 0.13, LAMP, k=0.02, mat="glow")
    sc.capsule(wr + b * 0.1, f.J["shoulder" + side] + (0, 0.9, 0.2), 0.12, None, G, k=0.04)  # power cable


def sq_martial(sc):
    """Powered close-combat specialist driving a standing knee strike: the right boot planted, the left knee
    rammed up and forward, the right fist cocked by the ear in an armoured gauntlet, the left reaching out to
    drag the target down onto the knee; carbine locked to his pack."""
    legs = (((-1.7, 0.2, 9.9), (-2.0, 1.6, 4.1), (-0.3, -1, 0)),       # planted, the heel a little back
            ((1.3, -5.0, 14.6), (1.5, -2.3, 10.0), (0, 0.35, -1)))    # knee driven up, toes pointed down
    f = sq_soldier(sc, 23, legs=legs, drop=0.6, lean=-0.08, twist=-0.15, head_tilt=0.18, head_turn=-0.1,
                   grounded=(True, False))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-0.6, 1.0, 2.0)), (0, -1, 0.25), (1, 0, 0), "fist",
               pole=(-1, 0.4, -0.5))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.6, -6.0, -0.2)), (-0.1, -1, -0.2), (0, 0, -1), "relaxed",
               pole=(1, 0.2, -0.8))
    sq_kit(sc, f, feet=False)
    for sd, fd in ((R, (-0.3, -1, 0)), (L, (0, 0.35, -1))):
        free_foot(sc, f, sd, fd, P["ARMOR_DK"])
    for sd in (R, L):
        power_gauntlet(sc, f, sd)
    # carbine mag-locked diagonally on the back of the pack
    P0 = f.t(0.1, 3.55, 21.4)
    d = unit(rot(f, (0.62, 0.0, -0.78)))
    sq_gun(sc, P0, d, rot(f, (0, 1, 0)), "carbine")
    sq_helmet(sc, f)
    sq_gear(sc, f, "knife", "grenades")
    return f


# ---------------------------------------------------------------- raiders: pit fighter
def chain_wrap(sc, f, side, colour, turns=2.2, r=0.78):
    """Bike chain wound round the fist and wrist, a loose end hanging."""
    wr, g = f.J["wrist" + side], f.J["grip" + side]
    a = unit(g - wr)
    u, v = perp_frame(a)
    n = int(turns * 9)
    pts = [wr - a * 0.4 + a * (1.5 * i / n) + (u * np.cos(i * 2 * np.pi / 9) + v * np.sin(i * 2 * np.pi / 9)) * r
           for i in range(n + 1)]
    for i in range(n):
        dd = unit(pts[i + 1] - pts[i])
        sc.torus((pts[i] + pts[i + 1]) / 2, perp_frame(dd)[i % 2], 0.24, 0.08, u=dd, colour=colour, k=0.03)
    rd.chain(sc, pts[0], pts[0] + (0, 0, -2.4) + a * 0.3, 0.22, colour)


def rd_martial(sc):
    """Pit fighter landing a front push kick: the right knee driven high and the boot heel stamped out forward at
    belly height, torso leaning back over the bent standing leg to balance it, left fist up guarding the jaw, right
    fist pulled back to the hip; bike chain wrapped round both fists, a fire axe slung on his back."""
    K = rd.K
    SKIN = "#9a6648"
    legs = (((-1.5, -4.7, 18.6), (-1.6, -9.0, 16.6), (0, -0.4, 1)),
            ((1.9, -0.9, 9.8), (2.0, 0.7, 4.1), (0.3, -1, 0)))
    f = rd.raider(sc, 12, SKIN, legs=legs, build="muscular", lifted=R, lean=-0.18, twist=0.2, head_turn=-0.05,
                  head_tilt=0.1, drop=0.8)
    f.trousers(K["CLOTH"], thick=0.24)
    rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["SCRAP"], free={R: (0, -0.4, 1)})
    f.torso()
    place_hand(f, L, f.J["head"] + rot(f, (0.9, -2.0, -1.9)), (0, -0.1, 1), rot(f, (-1, 0, 0)), "fist",
               pole=(1, 0.2, -1))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (-1.5, 0.6, -4.4)), rot(f, (0, -1, 0.1)), rot(f, (1, 0, 0)),
               "fist", pole=(-1, 0.6, -0.4))
    rd.tyre_pauldron(sc, f, L)
    c = f.belt(17.3, K["LEATHER_DK"], K["CHROME"], thick=0.5)
    for sd in (R, L):
        f.wraps(sd, K["CLOTH"], 0.5)
        chain_wrap(sc, f, sd, K["CHROME"] if sd == R else K["SCRAP"])
    # fire axe slung on the back, head up over the right shoulder
    g = f.t(1.1, 2.3, 17.4)
    s = unit(rot(f, (-0.5, 0.12, 0.86)))
    rd.fire_axe(sc, g, s, rot(f, (-0.75, 0.2, -0.45)), length=7.0, head=1.25)
    strap(sc, f, K["LEATHER_DK"], side=-1, r=0.2)
    f.head()
    rd.knit_brows(sc, f, "#1a1210", 1.2)
    rd.bared_teeth(sc, f, 0.15)
    rd.war_paint(sc, f)
    rd.mohawk(sc, f, "#3a8a3a", 1.1)
    return f


# ---------------------------------------------------------------- marines: combatives instructor
def ma_martial(sc):
    """Combatives instructor dropping into a low sweep: deep on the left leg, the right leg scything round behind,
    knife-hand guard up, right fist chambered; patrol cap, rifle slung on the back, fighting knife on the belt."""
    M = mr.M
    legs = (((-4.6, 2.5, 6.0), (-8.2, 5.4, 3.95), (0.2, -1, 0.1)),
            ((2.8, -5.4, 9.8), (2.9, -2.6, 4.2), (0.25, -1, 0)))
    f = mr.marine(sc, 13, legs, drop=5.5, lean=0.25, twist=-0.4, head_turn=0.3, head_tilt=0.15)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-1.2, -4.6, 2.4)), rot(f, (0, -0.3, 1)), rot(f, (-1, 0, 0)), "open",
               pole=(1, 0.3, -1))
    place_hand(f, R, f.J["shoulderR"] + rot(f, (0.4, -1.4, -4.4)), rot(f, (0, -1, 0)), (0, 0, 1), "fist",
               pole=(-1, 0.6, -0.3))
    mr.finish(sc, f, 13, web_kw=dict(pouches=2, canteen=False), cap="patrol")
    # rifle slung diagonally on the back
    P0 = f.t(0.2, 2.75, 21.0)
    mr.mr_rifle(sc, P0, unit(rot(f, (0.72, 0.05, -0.68))), rot(f, (0, 1, 0)))
    strap(sc, f, M["WEB"], side=1)
    # fighting knife sheathed on the left hip, handle up
    hp = f.J["hipL"] + rot(f, (1.3, -0.5, 0.4))
    dn = unit(rot(f, (0.1, -0.15, -1)))
    sc.box(hp + dn * 1.3, (0.32, 0.18, 1.35), 0.12, M["BLACK"], axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))), k=0.06)
    sc.box(hp - dn * 0.05, (0.5, 0.22, 0.08), 0.03, M["GUN_LT"], axes=(rot(f, (0, 1, 0)), dn), k=0.02)
    sc.capsule(hp - dn * 0.1, hp - dn * 1.4, 0.24, 0.22, M["BROWN"], k=0.04, noise=(0.02, 12, 2))
    sc.sphere(hp - dn * 1.55, 0.27, M["GUN_LT"], k=0.03)
    sc.ellipsoid(f.hp(0, -1.55, -1.0), (0.38, 0.25, 0.3), "#3a1210", k=0.05)  # barking the count
    return f


# ---------------------------------------------------------------- cultists: flagellant ascetic
def ct_martial(sc):
    """Flagellant ascetic sunk in a deep horse stance, driving an open-palm strike, the other hand upright at the
    breast; sleeves pushed back over rope-wrapped forearms, a sacrificial sword sheathed on the back, a knotted
    scourge hanging from the rope belt."""
    C = ct.C
    HORSE = (((-4.0, -1.2, 8.2), (-4.5, -0.3, 4.1), (-0.5, -1, 0)), ((4.0, -1.2, 8.2), (4.5, -0.3, 4.1), (0.5, -1, 0)))
    f = ct.cultist(sc, 14, HORSE, drop=3.3, lean=0.08, twist=-0.45, head_turn=0.4, head_tilt=0.05)
    f.hand_mult = 1.15
    place_hand(f, R, f.J["shoulderR"] + rot(f, (1.3, -6.5, -0.3)), rot(f, (0, -0.15, 1)), rot(f, (0, -1, 0)),
               "open", pole=(-1, 0.3, -0.6))
    place_hand(f, L, f.J["chest"] + rot(f, (0.2, -2.7, 1.1)), (0, 0, 1), rot(f, (-1, 0, 0)), "open",
               pole=(1, 0.4, -1))
    for sd in (R, L):
        f.sleeve(sd, C["ROBE"], thick=0.24, flare=0.25, to=0.55, noise=(0.04, 5, 0))
        f.wraps(sd, C["ROPE"], 0.85)
        wr, el = f.J["wrist" + sd], f.J["elbow" + sd]
        b = unit(wr - el)
        for t in np.linspace(0.12, 0.8, 6):  # rope turns standing proud of the wrap
            sc.torus(wr + (el - wr) * t, unit(b + rot(f, (0.25, 0, 0))), 0.72, 0.09, colour=C["ROPE"], k=0.04)
    ct.hood(sc, f)
    ct.mask(sc, f)
    # sacrificial sword sheathed on the back, hilt over the left shoulder
    top = f.t(1.75, 2.15, 25.0)
    d = unit(rot(f, (-0.42, 0.05, -0.9)))
    scabbard_sword(sc, top, d, 8.4, C["UNDER"], C["BRASS"], C["ROBE_DK"], chape=C["BRASS_DK"])
    strap(sc, f, C["ROPE"], side=1, r=0.18)
    # knotted scourge at the rope belt
    c = f.J["pelvis"] + rot(f, (-1.9, -1.2, 0.5))
    sc.capsule(c, c + (0, 0, -1.6), 0.24, 0.22, lg.C["WOOD"], k=0.04)
    for i, dx in enumerate((-0.35, 0.0, 0.35)):
        p0 = c + (0, 0, -1.6)
        pts = [p0, p0 + rot(f, (dx, -0.2, -1.4)), p0 + rot(f, (dx * 1.6, -0.1, -2.9))]
        sc.chain(pts, [0.12, 0.11, 0.1], C["ROPE"], k=0.04)
        for p in pts[1:]:
            sc.sphere(p, 0.2, C["ROPE"], k=0.04)
    return f


# ---------------------------------------------------------------- the misremembered: dance
def fmr_martial(sc):
    """Fern soldier fighting like a dance: poised on one foot, the other leg driving out in a waist-high push
    kick, one arm curving overhead and the other flung wide; cedar sword sheathed on her back."""
    legs = (((-2.6, -5.5, 16.3), (-4.4, -10.0, 12.7), (-0.2, -0.4, 1.0)),
            ((1.5, -0.7, 10.0), (1.7, -0.3, 4.1), (0.3, -1, 0)))
    f = fae.fern_soldier(sc, 13, legs, drop=0.3, lean=-0.05, twist=0.35, head_turn=-0.45, head_tilt=-0.1, lifted=R)
    place_hand(f, R, f.J["shoulderR"] + rot(f, (0.6, -0.6, 6.6)), unit(rot(f, (0.5, 0, 1))), rot(f, (1, 0, 0)),
               "open", pole=(-1, 0.3, 0.3))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (6.3, -1.4, 0.8)), rot(f, (1, -0.1, 0.1)), (0, 0, -1), "open",
               pole=(1, 0.3, -0.6))
    fae.finish(sc, f, 13)
    # bark scabbard on the back, cedar hilt over the right shoulder
    d = unit(rot(f, (0.38, 0.06, -0.92)))
    top = f.t(-1.45, 2.05, 24.4)
    sc.capsule(top, top + d * 8.6, 0.6, 0.45, fae.BARK, k=0.06, noise=(0.03, 7, 1))
    for t in (0.6, 3.5, 7.0):
        sc.torus(top + d * t, d, 0.62, 0.11, colour=fae.MOSS, k=0.03)
    sc.capsule(top + d * 8.3, top + d * 9.1, 0.4, 0.15, fae.CEDAR_DK, k=0.05)
    fae.cedar_sword(sc, top - d * 1.25, d, rot(f, (0, 1, 0)), L=6.0)
    strap(sc, f, fae.MOSS, side=-1, r=0.17)
    return f


MARTIAL = {"lg_martial": lg_martial, "sq_martial": sq_martial, "rd_martial": rd_martial, "ma_martial": ma_martial,
           "ct_martial": ct_martial, "fmr_martial": fmr_martial}
