"""Mounted figures on the creatures.horse_body rig: a Legion trooper on a horse in leather-and-brass barding, a Squad
rider on an armoured cyber-mount, a raider on a scrap-plated nag with a pipe lance, and an unarmoured noble with a
falcon on the fist. Shared pieces: rider (seated legs, boots, stirrups), saddle, bridle, reins, and barding helpers
(peytral, crinet, chanfron, crupper) that follow the horse's joints.
"""
import numpy as np

from body import Figure, base, sgn, R, L
from monsters import Frame
from scene import unit, shade, perp_frame
from characters2 import std_material, sword, cape, skirt, GOLD, SILVER
from creatures import horse_body
from squad import place_hand, hold, gun, P as SQ, kit, helmet as sq_helmet, materials as sq_materials
import legion as lg
import raiders as rd

OY = 1.5  # shift the horse so the saddle sits over y = 0, under the rider
SEAT = -4.9  # Figure drop that puts the rider's hips just above the saddle


def mount_base(sc, ground, rock, grass="#5a7a33", tufts=True):
    base(sc, ground=ground, rock=rock, grass=grass, radius=15,
         tufts=[(-10, 6, 6, 1.4), (10, -6, 5, 1.2)] if tufts else [], rocks=[(10, 8, 1.5, 1.2, 0.6), (-9, -9, 1.2, 1.0, 0.4)])


def horse(sc, coat, mane, **kw):
    return horse_body(sc, coat, mane, oy=OY, pose="walk", **kw)


# ---------------------------------------------------------------- tack
def saddle(sc, J, leather, cloth=None, trim=None):
    s = J["saddle"]
    if cloth:  # saddle cloth draped over the barrel, cut along the bottom
        sc.ellipsoid(s + (0, 0.2, -4.1), (3.68, 3.1, 4.15), cloth, shell=0.2, k=0.15, sharp=0.95,
                     clip=((0, 0, -1), s + (0, 0, -6.4)), clipk=0.1)
        if trim:
            for x in (-1, 1):
                sc.capsule(s + (x * 3.1, -2.6, -5.9), s + (x * 3.1, 2.9, -5.9), 0.16, None, trim, k=0.05)
    sc.ellipsoid(s + (0, 0.1, -0.15), (2.3, 2.9, 0.75), leather, k=0.3)
    sc.ellipsoid(s + (0, -2.6, 0.5), (1.3, 0.8, 0.9), leather, k=0.3)      # pommel
    sc.ellipsoid(s + (0, 2.6, 0.6), (1.9, 0.6, 1.0), leather, k=0.3)       # cantle
    for x in (-1, 1):  # flaps under the thighs
        sc.ellipsoid(s + (x * 2.6, -0.6, -1.9), (0.25, 1.8, 2.0), leather, k=0.3)
    sc.torus(s + (0, 0.2, -4.2), (0, 1, 0.12), 3.72, 0.22, Rv=4.1, colour=shade(leather, 0.8), k=0.05,
             clip=((0, 0, -1), s + (0, 0, -6.2)), clipk=0.05)  # girth strap


def bridle(sc, J, leather, bit=SILVER):
    F = Frame(J["poll"], J["hf"], J["hu"], 1.0)
    m = J["muzzle"]
    sc.torus(m - J["hf"] * 0.6, J["hf"], 1.12, 0.14, colour=leather, k=0.04)            # noseband
    sc.torus(F(0, 0.2, 0.2), J["hf"], 1.45, 0.14, colour=leather, k=0.04)               # headpiece behind the ears
    for x in (-1, 1):
        sc.capsule(F(x * 1.3, 0.2, 0.2), m - J["hf"] * 0.6 + F.d(x, 0, 0) * 1.05, 0.13, None, leather, k=0.04)
        sc.torus(m + F.d(x * 1.0, -0.2, -0.5) * 1.0, F.d(1, 0, 0), 0.3, 0.09, colour=bit, k=0.02)  # bit rings
    return [m + F.d(x * 1.05, -0.2, -0.5) for x in (-1, 1)]


def reins(sc, rings, hand, colour, sag=1.2):
    for r_ in rings:
        mid = (r_ + hand) / 2 - np.array([0, 0, sag])
        sc.chain([r_, (r_ + mid) / 2 - (0, 0, 0.2), mid, (mid + hand) / 2, hand], [0.12] * 5, colour, k=0.04)


# ---------------------------------------------------------------- the rider
SEAT_LEGS = {R: ((-4.0, -3.4, 16.6), (-3.9, -1.7, 11.1)), L: ((4.0, -3.4, 16.6), (3.9, -1.7, 11.1))}


def rider(sc, J, skin, leg_col, boot, iron=SILVER, build="avg", **kw):
    """Seated Figure astride the saddle: thighs gripping the barrel, boots in the stirrups."""
    f = Figure(sc, skin, build=build, drop=SEAT, **kw)
    for sd in (R, L):
        kn, an = SEAT_LEGS[sd]
        f.leg(sd, kn, an, foot=(sgn(sd) * 0.1, -1, 0), grounded=False)
    f.trousers(leg_col, thick=0.22)
    for sd in (R, L):
        kn, an = (np.array(p) for p in SEAT_LEGS[sd])
        sc.capsule(an + (0, 0, -0.2), an + (kn - an) * 0.7, 0.72, 0.95, boot, k=0.2, sharp=0.9)      # riding boot
        sc.ellipsoid(an + (0, -1.0, -0.65), (0.62, 1.45, 0.55), boot, k=0.3, sharp=0.9)              # foot
        st = an + (0, -1.0, -1.2)
        sc.torus(st + (0, 0, 0.75), (0, 1, 0), 0.85, 0.13, colour=iron, k=0.03, sharp=1.0)          # stirrup
        sc.box(st + (0, 0, -0.05), (0.85, 0.35, 0.08), 0.04, iron, k=0.02)
        sc.capsule(st + (0, 0, 1.55), J["saddle"] + (sgn(sd) * 2.4, -0.8, -1.0), 0.12, None, shade(boot, 1.3), k=0.04)
    return f


def rein_hand(f):
    g = f.J["shoulderL"] + np.array([-1.0, -4.4, -4.6])
    place_hand(f, L, g, (-0.3, -0.4, -1), (0, -1, 0), "fist", pole=(1, 0.3, -0.6))
    return f.J["wristL"] + unit((-0.3, -1.0, -0.1)) * 1.1


# ---------------------------------------------------------------- barding
def peytral(sc, J, colour, th=0.22, z_top=19.4):
    c = J["chest"] + np.array([0, 1.6, -0.4])
    sc.ellipsoid(c, (3.75, 3.6, 4.3), colour, shell=th, k=0.12, sharp=0.95,
                 clip=((0, 1, 0), c + (0, 0.8, 0)), clipk=0.08)
    return c


def crinet(sc, J, colour, n=5, th=0.2, studs=None):
    """Overlapping plates down the top of the neck."""
    nk = J["neck"]
    pts = [nk[0] + (nk[1] - nk[0]) * t for t in np.linspace(0.15, 1, 3)] + [nk[1] + (nk[2] - nk[1]) * t for t in (0.5, 1.0)]
    radii = np.interp(np.linspace(0, 1, len(pts)), [0, 0.5, 1], [2.75, 2.25, 1.75])
    for i, (p, r_) in enumerate(zip(pts[:n], radii[:n])):
        ax = unit(nk[2] - nk[0])
        dn = unit(np.cross(np.cross(ax, (0, 0, 1)), ax))  # "up" across the neck (crest side)
        sc.ellipsoid(p, (r_ + 0.22, 1.15, r_ + 0.22), colour, axes=((1, 0, 0), ax), shell=th, k=0.08, sharp=0.95,
                     clip=(-dn, p - dn * 0.3), clipk=0.05)
        if studs:
            q = p + dn * (r_ + 0.3)
            sc.sphere(q, 0.24, studs, k=0.04, sharp=1.0)


def chanfron(sc, J, colour, th=0.2, crest=None, eyes=None):
    """Face plate from the poll down the nose, open at the eyes."""
    F = Frame(J["poll"], J["hf"], J["hu"], 1.0)
    c = (J["poll"] + J["muzzle"]) / 2 + J["hu"] * 0.25
    v = np.cross(J["hf"], J["hu"])
    sc.ellipsoid(c, (1.6, 2.9, 1.55), colour, axes=(v, J["hf"]), shell=th, k=0.08, sharp=0.95,
                 clip=(-J["hu"], c - J["hu"] * 0.3), clipk=0.05)
    for x in (-1, 1):  # eye openings
        sc.sphere(F(x * 1.15, 1.6, 0.35), 0.55, None, op="s", k=0.05)
        if eyes:
            sc.sphere(F(x * 1.15, 1.6, 0.35), 0.32, eyes, k=0.03, mat="glow")
    if crest:
        sc.capsule(F(0, 0.9, 1.3), F(0, 1.4, 2.6), 0.32, 0.08, crest, k=0.05)
    return F


def crupper(sc, J, colour, th=0.22):
    r = J["rump"] + np.array([0, 0.3, -3.6])
    sc.ellipsoid(r, (3.85, 4.3, 4.3), colour, shell=th, k=0.12, sharp=0.95,
                 clip=((0, -1, 0), r + (0, -2.2, 0)), clipk=0.08)
    return r


# ---------------------------------------------------------------- the riders
def lg_cavalry(sc):
    """Legion trooper at a walk, sabre at the slope, on a bay in red-leather barding with brass studs and face plate."""
    C = lg.C
    lg.materials(sc); std_material(sc)
    COAT, MANE = "#6a3e22", "#1a1210"
    sc.material("satin", COAT, MANE)
    mount_base(sc, "#55524d", "#7a756d", tufts=False)
    J = horse(sc, COAT, MANE, sock="#2a1c14")
    peytral(sc, J, C["PAD"])
    for a in np.linspace(-1.1, 1.1, 7):
        p = J["chest"] + np.array([3.9 * np.sin(a), -3.2 * np.cos(a) + 1.6 - 0.6, 1.2])
        q = sc.surface(p + (0, -2, 0), (0, 1, 0))
        if q is not None:
            sc.sphere(q, 0.24, C["BRASS"], k=0.03, sharp=1.0)
    crinet(sc, J, C["PAD_DK"], studs=C["BRASS"])
    chanfron(sc, J, C["BRASS"], crest=C["RED"])
    crupper(sc, J, C["PAD"])
    saddle(sc, J, C["LEATHER"], cloth=C["WOOL_DK"], trim=C["BRASS"])
    rings = bridle(sc, J, C["LEATHER"], C["BRASS"])
    f = rider(sc, J, C["SKIN"][0], C["TROUSERS"], C["BOOT"], iron=C["STEEL"], head_turn=-0.15)
    f.torso(colour=C["WOOL"], chest=False)
    f.shirt(C["WOOL"], thick=0.2, noise=(0.025, 4, 0))
    f.belt(17.6 - SEAT, C["LEATHER"], C["BRASS"], thick=0.34)
    sc.torus(f.t(0, 0.2, 21.0), unit((-0.6, 0.02, 0.8)), 2.95, 0.12, Rv=1.95, colour=C["LEATHER"], k=0.08)
    sc.torus(f.t(0, 0.3, 24.3), (0, 0.15, 1), 1.0, 0.32, Rv=0.95, colour=C["WOOL"], k=0.2)
    place_hand(f, R, f.J["shoulderR"] + np.array([-1.4, -3.0, -2.6]), (0, -1, 0.2), (1, 0, 0), pole=(-1, 0.2, -0.6))
    hand = rein_hand(f)
    lg.dress_arms(sc, f)
    sword(sc, f.J["gripR"], f.J["gripaxisR"], 8.0, width=0.22, curved=0.1, blade="#c3c7cf", hilt=C["BRASS"],
          grip=C["LEATHER"], guard=1.2)
    reins(sc, rings, hand, C["LEATHER"])
    lg.helmet(sc, f)
    return f


def sq_cavalry(sc):
    """Squad outrider on an armoured cyber-mount: blue plate barding, glowing visor slits, carbine propped on the thigh."""
    sq_materials(sc); std_material(sc)
    A, AD, U = SQ["ARMOR"], SQ["ARMOR_DK"], SQ["UNDER"]
    COAT, MANE = "#3a3a3e", "#18181a"
    sc.material("satin", COAT, MANE)
    mount_base(sc, "#4f4d48", "#6f6a62", tufts=False)
    J = horse(sc, COAT, MANE, hoof=SQ["GUN"], sock=SQ["GUN_LT"])
    peytral(sc, J, A, th=0.26)
    crinet(sc, J, AD, th=0.24)
    F = chanfron(sc, J, A, eyes=SQ["LENS"])
    sc.box(F(0, 2.4, 1.4), (0.7, 0.9, 0.08), 0.04, SQ["STRIPE"], axes=(np.cross(J["hf"], J["hu"]), J["hf"]), k=0.03)
    crupper(sc, J, A, th=0.26)
    for x in (-1, 1):  # armoured flank panels with stripes and vents
        c = J["saddle"] + np.array([x * 3.75, 0.4, -4.0])
        sc.box(c, (0.16, 3.2, 1.8), 0.1, AD, axes=((1, 0, 0), (0, 1, 0)), k=0.1)
        sc.box(c + (x * 0.15, 0, 1.1), (0.08, 3.0, 0.12), 0.03, SQ["STRIPE"], k=0.03)
        for yy in (-1.6, -0.8, 0.0):
            sc.box(c + (x * 0.18, yy + 1.2, -0.5), (0.08, 0.25, 0.7), 0.03, None, op="s", k=0.02)
    saddle(sc, J, AD)
    rings = bridle(sc, J, U, SQ["GUN_LT"])
    f = rider(sc, J, U, U, SQ["GUN"], iron=SQ["GUN_LT"], build="muscular", head_turn=-0.2)
    sc.material("matte", U)
    f.torso(chest=False)
    d, u = unit((-0.05, -0.35, 1.0)), np.array([0, 1.0, 0.3])
    P0 = f.J["shoulderR"] + np.array([-1.2, -3.4, -3.0])
    d_, u_ = unit(d), unit(u - d * np.dot(u, d))
    place_hand(f, R, P0 - unit(u_ - d_ * 0.25) * 0.85, d_, np.cross(unit(u_ - d_ * 0.25), d_), pole=(-1, 0.4, -0.6))
    hand = rein_hand(f)
    f.foot = lambda *a, **k: None  # kit's boots would plant feet on the base; the rider has stirrup boots
    kit(sc, f)
    gun(sc, P0, d_, u_, "carbine")
    reins(sc, rings, hand, U)
    sq_helmet(sc, f)
    return f


def rd_cavalry(sc):
    """Raider on a scrawny dun nag in hubcap-and-tyre barding, couching a sharpened pipe lance."""
    K = rd.K
    rd.materials(sc); std_material(sc)
    COAT, MANE = "#a08060", "#3a2a1c"
    sc.material("satin", COAT, MANE)
    mount_base(sc, "#9a7f5a", "#8a7a64", grass="#7a6a3a", tufts=False)
    J = horse(sc, COAT, MANE, tail_col="#5a4632")
    for i, x in enumerate((-2.0, 0.0, 2.0)):  # hubcaps riveted over the chest
        c = J["chest"] + np.array([x * 1.25, -0.4 - 0.9 * (1 - abs(x) / 2), 0.4 - 0.3 * abs(x)])
        q = sc.surface(c + (0, -3, 0), (0, 1, 0))
        if q is not None:
            n = unit(np.array([x * 0.35, -1.0, 0.1]))
            sc.cylinder(q - n * 0.1, n, 1.25, 0.18, 0.08, K["CHROME"], k=0.05)
            sc.sphere(q + n * 0.15, 0.35, K["SCRAP_DK"], k=0.05)
            sc.capsule(q + n * 0.2, q + n * 1.1, 0.22, 0.04, K["SCRAP"], k=0.03)  # spike
    crinet(sc, J, K["RUBBER"], n=4, th=0.3)  # tyre strips on the crest
    F = Frame(J["poll"], J["hf"], J["hu"], 1.0)
    c = (J["poll"] + J["muzzle"]) / 2 + J["hu"] * 0.6
    v = np.cross(J["hf"], J["hu"])
    sc.box(c + J["hu"] * 0.6, (1.1, 1.9, 0.1), 0.06, K["RUST"], axes=(v, J["hf"]), k=0.08, noise=(0.05, 4, 0))
    rd.rivets(sc, c + J["hu"] * 0.7, (v, J["hf"]), (1.0, 1.7), 6)
    sc.capsule(F(0, 1.2, 1.6), F(0, 1.9, 3.4), 0.3, 0.05, K["SCRAP"], k=0.05)  # welded horn spike
    saddle(sc, J, K["LEATHER"], cloth="#6e5c48")
    for x in (-1, 1):  # scrap side plate
        s = J["saddle"] + np.array([x * 3.25, 3.4, -3.4])
        sc.box(s, (0.3, 1.8, 1.4), 0.06, K["SCRAP"], axes=((1, 0, 0), (0, 1, 0.1)), k=0.05, noise=(0.04, 4, 0))
        rd.rivets(sc, s + (x * 0.3, 0, 0), ((0, 1, 0), (0, 0, 1)), (1.6, 1.2), 4)
    rings = bridle(sc, J, K["LEATHER_DK"], K["CHROME"])
    rng = np.random.default_rng(7)
    for t in np.linspace(-7, 6, 9):  # ribs showing through the coat
        q = sc.surface(np.array([-6.0, t + OY, 14.2]), (1, 0, 0))
        if q is not None and abs(t) > 3.6:
            sc.capsule(q + (0.05, 0, 1.6), q + (0.05, 0.4, -0.6), 0.24, 0.24, shade(COAT, 0.88), k=0.2)
    f = rider(sc, J, "#b07a52", K["LEATHER_DK"], K["LEATHER"], iron=K["SCRAP"], head_turn=-0.1, nose=1.1)
    f.torso()
    rd.scrap_plate(sc, f)
    f.belt(17.3 - SEAT, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    d = unit((0.18, -1, 0.12))
    g = f.J["shoulderR"] + np.array([-0.1, -1.6, -4.2])
    place_hand(f, R, g, d, (1, 0, 0), pole=(-1, 0.6, -0.4))
    hand = rein_hand(f)
    rd.tyre_pauldron(sc, f, R)
    for sd in (R, L):
        rd.wraps(sc, f, sd)
    A, B = g - d * 4.5, g + d * 11.5
    sc.capsule(A, B, 0.24, 0.24, K["SCRAP_DK"], k=0.04)
    sc.capsule(B, B + d * 2.0, 0.24, 0.04, K["SCRAP"], k=0.03, sharp=1.0)  # ground point
    sc.cylinder(g + d * 1.2, d, 0.75, 0.9, 0.1, K["SCRAP"], k=0.05)  # vamplate from a pot lid
    for t in (4.5, 8.0):
        sc.torus(g + d * t, d, 0.3, 0.1, colour=K["CLOTH"], k=0.03, noise=(0.03, 8, 1))
    sc.capsule(g + d * 8.0, g + d * 8.0 + (0.3, 0.6, -2.0), 0.08, None, K["CLOTH"], k=0.02)  # streamer
    reins(sc, rings, hand, K["LEATHER_DK"])
    f.head()
    f.brows("#2a1a12", 1.2)
    rd.goggles(sc, f, on_eyes=False)
    rd.war_paint(sc, f)
    rd.mohawk(sc, f, "#d8b030", 1.0)
    return f


def noble_rider(sc):
    """A noble out hawking on a dappled grey: velvet doublet, fur-trimmed cape, plumed hat, falcon on the fist."""
    std_material(sc)
    COAT, MANE, VELVET, GOLD_, FUR, CLOAK = "#d8d6d0", "#8a8884", "#5a1e3a", GOLD, "#e2dccf", "#2e3a5a"
    sc.material("satin", COAT, MANE); sc.material("metal", GOLD_)  # velvet, wool and fur stay matte
    mount_base(sc, "#5f6a45", "#6c675f")
    J = horse(sc, COAT, MANE, hoof="#3a3430")
    rng = np.random.default_rng(3)
    for _ in range(26):  # dapples
        p = np.array([rng.choice([-1, 1]) * 4.5, rng.uniform(-8, 10) + OY, rng.uniform(13.5, 19.5)])
        q = sc.surface(p, (-np.sign(p[0]), 0, 0))
        if q is not None:
            sc.ellipsoid(q, (0.12, 0.7, 0.6), shade(COAT, 0.86), k=0.15)
    saddle(sc, J, "#3e2418", cloth=VELVET, trim=GOLD_)
    rings = bridle(sc, J, "#3e2418", GOLD_)
    f = rider(sc, J, "#e0b48e", "#e8e0cc", "#2a1c14", iron=GOLD_, build="slim", head_turn=-0.35, head_tilt=-0.05)
    f.torso(colour=VELVET, chest=False)
    f.shirt(VELVET, thick=0.24)
    # doublet skirts: a short peplum flaring from under the belt over the thighs, its top sunk into the waist
    skirt(sc, f, 18.2, 16.3, 2.45, 3.35, VELVET, folds=9, famp=0.16, shell=0.18, sharp=0.97, k=0.3, expo=1.6,
          clip=((0, -1, 0), f.t(0, -1.2, 16)), clipk=0.2)
    f.belt(17.8, "#3e2418", GOLD_, thick=0.3)
    with sc.detail(0.06):
        for z in (23.0, 21.9, 20.8, 19.7):
            q = sc.surface(f.t(0, -5, z))
            if q is not None:
                sc.sphere(q, 0.19, GOLD_, k=0.03, sharp=1.0)
    sc.torus(f.t(0, 0.3, 24.3), (0, 0.1, 1), 1.15, 0.45, Rv=1.05, colour="#ece8e0", k=0.3, noise=(0.02, 10, 0))  # ruff
    place_hand(f, L, f.J["shoulderL"] + np.array([0.6, -3.2, 1.4]), (0, 0, 1), (0, -1, 0), "fist", pole=(1, 0.2, -0.8))
    fist = f.J["wristL"] + np.array([0, -0.2, 0.9])
    place_hand(f, R, f.J["shoulderR"] + np.array([0.4, -4.2, -4.8]), (0.3, -0.4, -1), (0, -1, 0), "fist",
               pole=(-1, 0.3, -0.6))
    hand = f.J["wristR"] + unit((0.3, -1.0, -0.1)) * 1.1
    for sd in (R, L):
        f.sleeve(sd, VELVET, thick=0.18, flare=0.25, to=0.85, cuff="#f2efe8")
    sc.capsule(f.J["wristL"], f.J["wristL"] + (f.J["elbowL"] - f.J["wristL"]) * 0.4, 0.75, 0.65, "#8a6a3a", k=0.2)  # gauntlet
    # the falcon
    b = fist + np.array([0, 0.1, 0.5])
    BR, BR_LT = "#6a4a2e", "#d8c8a8"
    sc.ellipsoid(b + (0, 0.2, 1.2), (0.75, 0.85, 1.35), BR, axes=((1, 0, 0), unit((0, 0.35, 1))), k=0.3)
    sc.ellipsoid(b + (0, -0.25, 1.0), (0.55, 0.45, 0.95), BR_LT, k=0.3)
    hc = b + np.array([0, -0.05, 2.75])
    sc.sphere(hc, 0.55, BR, k=0.25)
    sc.capsule(hc + (0, -0.4, -0.05), hc + (0, -0.85, -0.3), 0.18, 0.05, "#e0b030", k=0.05)
    for x in (-1, 1):
        sc.sphere(hc + (x * 0.33, -0.35, 0.1), 0.13, "#141010", k=0.02, mat="gloss")
        sc.ellipsoid(b + (x * 0.7, 0.45, 1.2), (0.25, 0.6, 1.3), shade(BR, 0.8), axes=((1, 0, 0), unit((0, 0.3, 1))), k=0.2)
        sc.capsule(b + (x * 0.25, 0, 0.3), b + (x * 0.25, -0.15, -0.1), 0.14, 0.1, "#e0b030", k=0.05)
    sc.ellipsoid(b + (0, 1.0, -0.2), (0.45, 0.25, 1.0), BR, axes=((1, 0, 0), unit((0, 1, -0.6))), k=0.2)  # tail
    sc.capsule(b + (0, 0, 0.2), b + (0.2, 0.3, -1.6), 0.06, None, "#c8a060", k=0.02)  # jess
    reins(sc, rings, hand, "#3e2418")
    # riding cloak: hung from the shoulders, falling down his back to spill over the cantle, open at the front
    # a short Tudor shoulder cape, hung from the fur collar to mid-back and close over the shoulders
    top, bot = f.t(0, 0.6, 24.4), f.t(0, 0.9, 19.6)
    sc.cone(bot[0], bot[1], bot[2], top[2], 3.7, 2.5, CLOAK, folds=8, famp=0.22, shell=0.2, expo=1.7,
            lean=(top[0] - bot[0], top[1] - bot[1]), clip=((0, -1, 0), f.t(0, -0.6, 22.0)), clipk=0.3, k=0.4, sharp=0.97)
    sc.torus(f.t(0, 0.6, 24.0), (0, 0.4, 1), 2.6, 0.5, Rv=1.6, colour=FUR, k=0.35, noise=(0.03, 10, 1))  # fur collar
    f.head()
    f.brows("#5a3a22", 0.8)
    f.hair("long", "#5a3a22", length=0.7)
    f.beard("short", "#5a3a22")
    hp = f.hp
    sc.cylinder(hp(0, 0.1, 1.0), (0, 0.1, 1), 2.6, 0.12, 0.06, VELVET, k=0.08)          # brim
    sc.ellipsoid(hp(0, 0.2, 1.5), (1.65, 1.7, 0.9), VELVET, k=0.3)                       # crown
    with sc.detail(0.06):
        sc.torus(hp(0, 0.2, 1.2), (0, 0.1, 1), 1.68, 0.16, colour=GOLD_, k=0.03, sharp=1.0)
    pl = [hp(1.3, 0.6, 1.6), hp(2.2, 1.6, 2.4), hp(2.6, 3.2, 2.2), hp(2.4, 4.2, 1.4)]
    sc.chain(pl, [0.35, 0.5, 0.4, 0.15], "#f2efe8", k=0.2, noise=(0.05, 10, 1))   # plume
    return f


MOUNTS = {"lg_cavalry": lg_cavalry, "sq_cavalry": sq_cavalry, "rd_cavalry": rd_cavalry, "noble_rider": noble_rider}
