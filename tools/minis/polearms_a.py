"""Halberdiers and battle-hammer wielders (batch A): one of each for lg, sq, rd, ma, pa and ct, each with a long
two-handed weapon in its army's idiom and a pose of its own, built from that army's body, kit and face helpers.
  lg_halberd   legionary set against a charge in a deep lunge, the halberd's butt planted by his back boot
  lg_hammer    trench pioneer just landed a two-handed maul blow into a heap of broken brick
  sq_halberd   trooper driving his breaching halberd's powered spike down through a crawling drone
  sq_hammer    trooper striding along with a powered thunder-maul resting on his shoulder
  rd_halberd   biker charging on foot with a front-fork halberd couched under his arm like a lance
  rd_hammer    biker at the top of the swing with an engine-block sledgehammer
  ma_halberd   marine stalking in on guard, the boarding hook's head levelled at the enemy
  ma_hammer    marine wound right back for a flat sidearm swing with a breaching hammer
  pa_halberd   armoured halberdier at the top of an overhead chop, the energy blade up behind the helm
  pa_hammer    armoured brute finishing a rising uppercut swing, the power maul flung high
  ct_halberd   masked reaper sweeping a crescent-bladed ritual bill low across the ground
  ct_hammer    cult executioner stalking in, dragging a great maul behind him by its haft
Long hafts either rest their butt or head on the base or are held in both fists at least 0.8 mm thick.
Shared pieces: stance/take from quarterstaffs (legs by IK, fists on a shaft), grip from pikemen, frame (an
orthonormal weapon frame), blade/fluke/spike (halberd-head parts)."""
import numpy as np

from body import R, L
from scene import unit, perp_frame
from marines import rot
from pikemen import grip, butt_from
from quarterstaffs import stance
import squad as sq
import legion as lg
import raiders as rd
import marines as mr
import powerarmour as pa
import cultists as ct
from martial import strap
from whips import snarl

Z = np.array([0, 0, 1.0])
GROUND = 3.0


# ---------------------------------------------------------------- shared
def frame(d, w):
    """Weapon frame: d along the haft toward the head, w across it (the way the edge faces), n = d x w."""
    d = unit(np.asarray(d, float))
    w = np.asarray(w, float)
    w = unit(w - d * np.dot(w, d))
    return d, w, np.cross(d, w)


def blade(sc, c, d, w, h, wid, colour, edge, thick=0.15, **kw):
    """An axe blade on the haft at c (its middle), edge facing w: a cheek out to wid, flaring to a curved edge h
    tall, with a bright ground strip along it."""
    sc.box(c + w * wid * 0.42, (wid * 0.42, h * 0.3, thick), 0.05, colour, axes=(w, d), k=0.04, sharp=1.0, **kw)
    e = c + w * wid * 0.62
    sc.ellipsoid(e, (wid * 0.4, h * 0.5, thick * 0.9), colour, axes=(w, d), k=0.05, sharp=1.0, clip=(-w, e), **kw)
    sc.ellipsoid(e + w * 0.04, (wid * 0.4, h * 0.5, thick * 0.75), edge, axes=(w, d), k=0.02, sharp=1.0,
                 clip=(-w, e + w * wid * 0.24), **kw)
    return c + w * wid * 1.02


def fluke(sc, c, d, w, length, colour, r=0.3, droop=0.6, **kw):
    """The back hook: a tapering curved fluke off the haft at c on the side away from w, curling back down."""
    pts = [c - w * 0.2, c - w * length * 0.55 + d * 0.15, c - w * length * 0.95 - d * droop * 0.4,
           c - w * length * 1.1 - d * droop]
    sc.chain(pts, [r, r * 0.8, r * 0.55, 0.13], colour, k=0.05, sharp=1.0, **kw)
    return pts[-1]


def spike(sc, c, d, length, r, colour, **kw):
    """The top spike: a tapering square-ish point along d from c."""
    u, v = perp_frame(d)
    sc.capsule(c, c + d * length, r, 0.1, colour, k=0.04, sharp=1.0, **kw)
    sc.box(c + d * length * 0.3, (r * 0.95, r * 0.95, length * 0.3), 0.05, colour, axes=(u, v), k=0.06, **kw)
    return c + d * length


def lead(f, g, d, most, least=1.4):
    """The lead fist on the haft line g + t d: as near the left shoulder as the line allows, between least and most
    along d from g, so the left arm is never stretched past its reach."""
    t = float(np.clip(np.dot(f.J["shoulderL"] - g, d), least, most))
    return g + d * t


def seg_gap(a, b, c):
    """Distance from point c to the segment a-b (haft clearance from a head)."""
    ab = b - a
    t = float(np.clip(np.dot(c - a, ab) / np.dot(ab, ab), 0, 1))
    return float(np.linalg.norm(a + ab * t - c))


def bands(sc, a, b, ts, r, colour, rr=0.1, **kw):
    for t in ts:
        sc.torus(a + (b - a) * t, unit(b - a), r, rr, colour=colour, k=0.03, **kw)


# ---------------------------------------------------------------- legion: period halberd, set against a charge
def lg_halberd_pole(sc, B, d, length, w):
    """A regimental halberd: ash haft with a brass butt cap planted in the ground, nailed steel langets, a red cord
    and tassel under the head; a broad axe blade, a hooked back fluke and a long square top spike."""
    C = lg.C
    d, w, n = frame(d, w)
    top = B + d * length
    sc.capsule(B, top, 0.42, 0.4, C["WOOD"], k=0.04, noise=(0.02, 8, 1))
    sc.capsule(B - d * 0.2, B + d * 1.2, 0.52, 0.48, C["BRASS"], k=0.05, mat="metal")         # butt cap
    sc.sphere(B - Z * 0.1, 0.55, C["BRASS"], k=0.1)
    for s_ in (-1, 1):                                                                     # langets
        sc.capsule(top - d * 5.0 + n * s_ * 0.38, top + n * s_ * 0.38, 0.13, 0.15, C["STEEL"], k=0.03, mat="metal")
        for t in (0.8, 2.2, 3.6):
            sc.sphere(top - d * t + n * s_ * 0.5, 0.1, C["BRASS"], k=0.02)
    sc.capsule(top - d * 0.6, top + d * 3.4, 0.55, 0.5, C["STEEL"], k=0.04, mat="metal")    # socket
    bands(sc, top - d * 0.6, top + d * 3.4, (0.05, 0.95), 0.56, C["BRASS"], mat="metal")
    sc.torus(top - d * 5.4, d, 0.5, 0.16, colour=C["RED"], k=0.03)                         # cord and tassel
    q = top - d * 5.4 - n * 0.5
    sc.capsule(q, q - Z * 1.3, 0.1, None, C["RED"], k=0.03)
    sc.ellipsoid(q - Z * 1.9, (0.3, 0.3, 0.6), C["RED"], k=0.05, noise=(0.03, 10, 1))
    c = top + d * 1.4
    blade(sc, c, d, w, 4.4, 3.0, C["STEEL"], "#a9adb3", mat="metal")
    fluke(sc, c + d * 0.3, d, w, 2.6, C["STEEL"], droop=1.0, mat="metal")
    tip = spike(sc, top + d * 3.3, d, 5.0, 0.36, C["STEEL"], mat="metal")
    return c, tip


def lg_halberd(sc):
    """Legionary set against a charge: dropped into a deep lunge, the halberd's butt planted beside his back boot
    and the shaft slanting forward past his right side so the spike meets a horse's chest, both fists clenched on
    it, chin down behind it. Helmet on, rifle slung across his back."""
    C = lg.C
    drop, w = 3.4, 1.12
    legs = stance(drop, w, (((-3.6, 5.2, 4.1), (-0.8, -1, 0.1), (-0.35, -1, 0)),
                            ((3.0, -4.4, 4.1), (0.4, -1, 0.3), (0.25, -1, 0))))
    f = lg.soldier(sc, 201, legs=legs, drop=drop, lean=0.3, twist=-0.3, head_turn=0.3, head_tilt=0.08, skin=2)
    lg.dress_body(sc, f, cross_strap=False)
    d = unit(rot(f, (-0.2, -0.6, 0.78)))
    gR = f.J["shoulderR"] + rot(f, (0.0, -2.0, -5.2))
    B = butt_from(gR, d)
    gL = lead(f, gR, d, 4.4)
    grip(f, R, gR, d, pole=(-1, 0.5, -0.6))
    grip(f, L, gL, d, pole=(1, -0.2, -1))
    print(f"  lg halberd butt {np.round(B, 1)} r {np.hypot(B[0], B[1]):.1f}")
    lg.dress_arms(sc, f)
    lg_halberd_pole(sc, B, d, 31.0, Z)
    lg.rifle(sc, f.t(0.4, 2.45, 19.8), unit(rot(f, (-0.72, 0.05, 0.7))), rot(f, (0, 1, 0)), T=lg.RIFLE_T)
    strap(sc, f, C["LEATHER"], side=-1)
    lg.helmet(sc, f)
    lg.canteen(sc, f)
    return f


# ---------------------------------------------------------------- legion: trench maul, smashed into brick
def rubble(sc, c, rng, cols, n=9, spread=2.6, size=0.8):
    """A heap of broken brick and masonry round c on the ground."""
    c = np.asarray(c, float)
    for i in range(n):
        a = rng.uniform(0, 2 * np.pi)
        r = spread * np.sqrt(rng.uniform(0.05, 1))
        o = np.array([np.cos(a), np.sin(a), 0])
        s = size * rng.uniform(0.6, 1.2)
        p = c + o * r + Z * (s * 0.4 + (spread - r) * 0.12)
        ax = unit(o + rng.normal(size=3) * 0.5)
        sc.box(p, (s * 1.3, s * 0.65, s * 0.5), 0.1, cols[i % len(cols)], axes=(ax, unit(np.cross(Z, ax) + Z * 0.3)),
               k=0.05, noise=(0.04, 6, 0))


def trench_maul(sc, a, b, w):
    """A pioneer's maul: long ash haft, rag-bound grip at the butt (a), a heavy square steel head on an iron collar at
    b with a flat striking face along w and a short blunt peen behind; iron straps down the haft."""
    C = lg.C
    d, w, n = frame(b - a, w)
    sc.capsule(a, b + d * 1.2, 0.42, 0.45, C["WOOD"], k=0.04, noise=(0.02, 8, 1))
    sc.sphere(a - d * 0.1, 0.55, C["BRASS"], k=0.05)
    for t in np.arange(0.4, 2.8, 0.2):
        sc.torus(a + d * t, d, 0.46, 0.09, colour=C["KHAKI"], k=0.03, noise=(0.02, 10, 2))
    for s_ in (-1, 1):
        sc.capsule(b - d * 4.0 + n * s_ * 0.4, b + n * s_ * 0.4, 0.12, None, C["STEEL"], k=0.03, mat="metal")
    hc = b + d * 0.6
    sc.box(hc, (2.2, 1.05, 1.05), 0.2, C["STEEL"], axes=(w, d), k=0.05, mat="metal")       # head
    sc.cylinder(hc + w * 2.3, w, 1.15, 0.25, 0.12, "#7a7e84", k=0.04, mat="metal")          # striking face
    sc.box(hc - w * 2.3, (0.35, 0.8, 0.8), 0.12, C["STEEL"], axes=(w, d), k=0.05, mat="metal")  # peen
    bands(sc, hc - w * 1.0, hc + w * 1.0, (0.0, 1.0), 1.12, C["BRASS"], rr=0.12, mat="metal")
    return hc + w * 2.55


def lg_hammer(sc):
    """Trench pioneer the instant after a full two-handed blow: knees bent and feet wide, hunched over, both fists
    together at the end of the haft, the maul's head driven down into a heap of broken brick in front of him.
    Sleeves rolled, helmet on, a pick slung on his back."""
    C = lg.C
    drop = 4.2
    legs = stance(drop, 1.16, (((-3.8, 3.6, 4.1), (-0.8, -1, 0.2), (-0.45, -1, 0)),
                               ((3.0, -3.6, 4.1), (0.6, -1, 0.3), (0.4, -1, 0))))
    f = lg.soldier(sc, 202, legs=legs, drop=drop, lean=0.55, twist=-0.6, head_turn=0.1, head_tilt=0.25, skin=4)
    lg.dress_body(sc, f, cross_strap=False)
    face = np.array([-2.8, -8.8, GROUND + 0.8])                  # the striking face, down in the brick
    gR = f.J["shoulderR"] + rot(f, (2.6, -4.2, -4.8))
    hw = frame(face - gR, -Z)[1]                                  # the head's axis: face down
    hc = face - hw * 2.55
    d = unit(hc - gR)
    gL = gR - d * 1.6
    grip(f, R, gR, d, pole=(-1, 0.6, -0.4))
    grip(f, L, gL, d, pole=(1, 0.2, -0.8))
    a = gL - d * 1.4
    b = hc - d * 0.6
    hit = face
    lg.dress_arms(sc, f, bare=(R, L))
    with sc.part("base"):
        rubble(sc, (hit[0], hit[1], GROUND), np.random.default_rng(202), ("#8a4a34", "#6e3a2a", "#7a756d"))
    trench_maul(sc, a, b, hw)
    print(f"  lg maul head {np.round(hit, 1)} haft {np.linalg.norm(b - a):.1f}")
    lg.helmet(sc, f)
    lg.canteen(sc, f)
    return f


# ---------------------------------------------------------------- squad: breaching halberd, pinning a drone
def drone(sc, c, yaw, rng):
    """A small crawling combat drone: an armoured disc body on four splayed jointed legs, a red sensor lens and a
    stubby gun, sparking where it has been run through."""
    c = np.asarray(c, float)
    fw = np.array([np.cos(yaw), np.sin(yaw), 0.0])
    sd = np.cross(Z, fw)
    body = c + Z * 1.5
    DK, LT = "#3a3f46", "#5d636b"
    sc.ellipsoid(body, (1.9, 1.5, 0.75), DK, axes=(fw, sd), k=0.1, mat="metal")
    sc.ellipsoid(body + Z * 0.45, (1.35, 1.05, 0.45), LT, axes=(fw, sd), k=0.1, mat="metal")
    sc.torus(body, Z, 1.6, 0.14, Rv=1.25, u=fw, colour=sq.P["STRIPE"], k=0.03)
    sc.sphere(body + fw * 1.75 + Z * 0.05, 0.4, "#2a1a1a", k=0.05)
    sc.sphere(body + fw * 2.0 + Z * 0.1, 0.24, "#ff3a2a", k=0.03, mat="glow")              # sensor lens, failing
    sc.capsule(body + fw * 1.1 + sd * 0.8 + Z * 0.3, body + fw * 2.7 + sd * 0.9 + Z * 0.5, 0.2, 0.17, DK, k=0.04,
               mat="metal")                                                                  # stub gun
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        hip = body + fw * sx * 0.9 + sd * sy * 0.9
        kn = hip + fw * sx * 0.7 + sd * sy * 1.3 + Z * (0.9 + 0.3 * rng.uniform())
        ft = c + fw * sx * (1.7 + 0.3 * i % 2) + sd * sy * 2.6 + Z * 0.3
        sc.chain([hip, kn, ft], [0.3, 0.24, 0.2], DK, k=0.05, mat="metal")
        sc.sphere(kn, 0.3, LT, k=0.04, mat="metal")
        sc.sphere(ft, 0.32, LT, k=0.05)
    return body + Z * 0.8


def breach_halberd(sc, a, top, w):
    """Squad breaching halberd: gunmetal haft with rubber grip sleeves and a stripe band, a heavy butt cap, and at
    the head a power housing with a cyan cell, a broad steel blade with a glowing field edge, a back hook and a long
    ribbed breaching spike."""
    P = sq.P
    G, GL, AD = P["GUN"], P["GUN_LT"], P["ARMOR_DK"]
    d, w, n = frame(top - a, w)
    Ls = np.linalg.norm(top - a)
    sc.capsule(a, top, 0.45, None, G, k=0.03, mat="metal")
    sc.capsule(a - d * 0.3, a + d * 1.3, 0.62, 0.56, GL, k=0.04, mat="metal")               # butt cap
    sc.torus(a + d * 1.0, d, 0.58, 0.1, colour=P["STRIPE"], k=0.02)
    for t0, t1 in ((0.12, 0.3), (0.48, 0.64)):
        sc.capsule(a + d * Ls * t0, a + d * Ls * t1, 0.55, None, AD, k=0.03, noise=(0.02, 12, 2))
    sc.torus(a + d * Ls * 0.75, d, 0.5, 0.12, colour=P["STRIPE"], k=0.02)
    hc = top + d * 0.8                                                                      # power housing
    sc.box(hc, (0.9, 1.3, 0.75), 0.2, GL, axes=(w, d), k=0.05, mat="metal")
    sc.box(hc - w * 0.2, (0.8, 1.0, 0.82), 0.12, P["ARMOR"], axes=(w, d), k=0.03)
    for s_ in (-1, 1):
        sc.cylinder(hc + n * s_ * 0.85, n, 0.36, 0.06, 0.03, P["LAMP"], k=0.02, mat="glow")
    sc.torus(top - d * 0.4, d, 0.62, 0.12, colour=P["STRIPE"], k=0.02)
    c = hc + d * 0.4
    sc.box(c + w * 1.2, (0.9, 1.5, 0.16), 0.05, "#b8c0c6", axes=(w, d), k=0.04, sharp=1.0, mat="metal")
    e = c + w * 1.9
    sc.ellipsoid(e, (0.9, 2.1, 0.15), "#b8c0c6", axes=(w, d), k=0.04, sharp=1.0, clip=(-w, e), mat="metal")
    sc.ellipsoid(e + w * 0.05, (0.9, 2.1, 0.11), P["LAMP"], axes=(w, d), k=0.02, sharp=1.0,
                 clip=(-w, e + w * 0.62), mat="glow")                                       # field edge
    fluke(sc, c - w * 0.6, d, w, 1.9, G, r=0.32, droop=0.9, mat="metal")
    s0 = hc + d * 1.2
    tip = spike(sc, s0, d, 5.2, 0.42, GL, mat="metal")
    for t in (0.8, 1.6, 2.4):
        sc.torus(s0 + d * t, d, 0.36 - 0.04 * t, 0.07, colour=P["LAMP"], k=0.02, mat="glow")
    return tip


def sq_halberd(sc):
    """Trooper finishing a crawling drone: lunged in over it, rear fist high at the chest and lead fist low on the
    haft, driving the breaching halberd's spike straight down through its back; head down watching it die."""
    drop = 3.2
    legs = stance(drop, 1.14, (((-3.2, 4.8, 4.1), (-0.6, -1, 0.1), (-0.35, -1, 0)),
                               ((2.6, -3.8, 4.1), (0.5, -1, 0.3), (0.3, -1, 0))), female=True)
    f = sq.soldier(sc, 203, legs=legs, drop=drop, female=True, build="avg", lean=0.42, twist=0.3, head_turn=-0.15,
                   head_tilt=0.4)
    dc = np.array([-4.2, -8.2, GROUND])
    with sc.scaled(1.35, pivot=dc):
        T = drone(sc, dc, 2.3, np.random.default_rng(203))
    T = dc + (T - dc) * 1.35
    tip = T - Z * 1.2
    gR = f.J["shoulderR"] + rot(f, (0.2, -2.0, -3.2))
    d = unit(tip - gR)
    gL = lead(f, gR, d, 3.6)
    grip(f, R, gR, d, pole=(-1, 0.6, -0.2))
    grip(f, L, gL, d, pole=(1, -0.2, -0.8))
    top = tip - d * 7.2
    a = gR - d * 1.8
    sq.kit(sc, f)
    breach_halberd(sc, a, top, (-1, 0, 0))
    for i in range(4):                                                                       # sparks off the wound
        o = unit(np.array([np.cos(i * 1.7), np.sin(i * 1.7), 0.9]))
        sc.capsule(T + o * 0.4, T + o * 1.3, 0.1, 0.05, "#bfefff", k=0.02, mat="glow")
    sq.helmet(sc, f)
    sq.gear(sc, f, "holster", "grenades")
    print(f"  sq spike tip {np.round(tip, 1)} butt {np.round(a, 1)}")
    return f


# ---------------------------------------------------------------- squad: thunder-maul, rising uppercut
def thunder_maul(sc, a, b, w):
    """Powered thunder-maul: gunmetal haft with a rubber grip and heavy pommel, and at b a drum head across the haft:
    armour-plated faces, two cyan field coils and vent slots round the barrel, a stripe band."""
    P = sq.P
    G, GL, AD = P["GUN"], P["GUN_LT"], P["ARMOR_DK"]
    d, w, n = frame(b - a, w)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.48, None, G, k=0.03, mat="metal")
    sc.capsule(a - d * 0.4, a + d * 0.5, 0.66, 0.58, GL, k=0.04, mat="metal")               # pommel
    sc.capsule(a + d * 0.8, a + d * Ls * 0.45, 0.58, None, AD, k=0.03, noise=(0.02, 12, 2))
    sc.torus(a + d * Ls * 0.5, d, 0.52, 0.12, colour=P["STRIPE"], k=0.02)
    hc = b + d * 1.2
    sc.cylinder(hc, w, 1.45, 2.3, 0.3, GL, k=0.05, mat="metal")
    for s_ in (-1, 1):
        sc.cylinder(hc + w * s_ * 2.35, w, 1.3, 0.25, 0.15, P["ARMOR"], k=0.04)                # striking faces
        sc.torus(hc + w * s_ * 1.4, w, 1.47, 0.15, colour=P["LAMP"], k=0.02, mat="glow")       # field coils
        for i in range(6):
            ang = i * np.pi / 3
            o = d * np.cos(ang) + n * np.sin(ang)
            sc.box(hc + w * s_ * 0.6 + o * 1.4, (0.45, 0.1, 0.12), 0.04, AD, axes=(w, o), k=0.02)
    sc.torus(hc, w, 1.5, 0.15, colour=P["STRIPE"], k=0.02)
    sc.capsule(b - d * 0.3, b + d * 0.6, 0.75, 0.75, GL, k=0.05, mat="metal")                # collar
    return hc


def sq_hammer(sc):
    """Trooper at the end of a rising uppercut with a powered thunder-maul: weight driven onto the front foot, back
    heel off the ground, torso whipped round to his left, both fists up by the left shoulder and the drum head flung
    high out in front, eyes following it."""
    drop = 1.6
    legs = stance(drop, 1.12, (((-2.8, 4.0, 4.6), (-0.5, -1, 0.1), (-0.2, -0.7, -0.5)),
                               ((2.6, -3.0, 4.1), (0.4, -1, 0.3), (0.5, -1, 0))))
    f = sq.soldier(sc, 204, legs=legs, drop=drop, lean=0.05, twist=0.75, head_turn=0.25, head_tilt=-0.35)
    gR = f.J["shoulderL"] + rot(f, (-0.6, -3.2, -1.2))
    d = unit(rot(f, (0.25, -0.55, 0.8)))
    gL = lead(f, gR, d, 1.8)
    grip(f, R, gR, d, pole=(-1, -0.4, -1))
    grip(f, L, gL, d, pole=(1, 0.2, -1))
    a = gR - d * 1.6
    b = gR + d * 11.0
    sq.kit(sc, f)
    hc = thunder_maul(sc, a, b, rot(f, (1, 0, 0)))
    sq.helmet(sc, f)
    sq.gear(sc, f, "holster", "knife")
    print(f"  sq maul head {np.round(hc, 1)}")
    return f


# ---------------------------------------------------------------- raiders: front-fork halberd, couched charge
def fork_halberd(sc, a, top, w, rng):
    """Junk halberd: an exhaust-pipe haft bound in tape and hose clamps, and a motorcycle front fork welded on the
    end: triple clamp with the old headlamp and a mirror still fitted, two fork legs, a circular saw blade bolted
    through the axle, a sharpened kickstand welded on as the spike and a bent handlebar for the hook."""
    K = rd.K
    d, w, n = frame(top - a, w)
    Ls = np.linalg.norm(top - a)
    sc.capsule(a, top, 0.5, None, K["CHROME"], k=0.03, mat="metal", noise=(0.02, 6, 0))      # exhaust pipe
    for t0, t1 in ((0.2, 0.32), (0.55, 0.62)):
        sc.capsule(a + d * Ls * t0, a + d * Ls * t1, 0.56, None, K["RUST"], k=0.03, noise=(0.04, 6, 0))
    for t0, t1, col in ((0.0, 0.12, K["RUBBER"]), (0.36, 0.5, K["RUBBER"]), (0.66, 0.72, K["CLOTH"])):
        sc.capsule(a + d * (Ls * t0 + 0.2), a + d * Ls * t1, 0.58, None, col, k=0.03, noise=(0.025, 10, 2))
    for t in (0.14, 0.52, 0.8):                                                              # hose clamps
        sc.torus(a + d * Ls * t, d, 0.58, 0.1, colour=K["SCRAP"], k=0.02, mat="metal")
    sc.sphere(a - d * 0.2, 0.62, K["RUBBER"], k=0.1)                                         # taped-up end
    tc = top + d * 0.3                                                                       # triple clamp
    sc.box(tc, (0.5, 0.7, 1.6), 0.2, K["SCRAP_DK"], axes=(w, d), k=0.05, mat="metal")
    for s_ in (-1, 1):
        sc.sphere(tc + n * s_ * 0.6 + w * 0.5, 0.2, K["CHROME"], k=0.02)                    # weld blobs
    sc.sphere(top, 0.75, K["SCRAP_DK"], k=0.15, noise=(0.06, 8, 0))                         # ugly weld bead
    ax = top + d * 5.4                                                                       # the axle
    for s_ in (-1, 1):
        q0, q1 = tc + n * s_ * 1.1, ax + n * s_ * 1.1
        sc.capsule(q0, q0 + (q1 - q0) * 0.45, 0.4, None, K["CHROME"], k=0.04, mat="metal")    # stanchions
        sc.capsule(q0 + (q1 - q0) * 0.42, q1, 0.55, 0.5, K["PAINT"], k=0.04)                  # sliders
        sc.cylinder(q1, n, 0.5, 0.18, 0.06, K["SCRAP"], k=0.03, mat="metal")                  # dropouts
    sc.box(tc + d * 0.2, (0.45, 0.55, 1.5), 0.15, K["SCRAP"], axes=(w, d), k=0.04, mat="metal")
    sc.capsule(ax - n * 1.4, ax + n * 1.4, 0.22, None, K["CHROME"], k=0.03, mat="metal")    # axle bolt
    # the circular saw blade, in the plane of the fork, bolted on the axle
    sc.cylinder(ax, n, 2.6, 0.09, 0.03, "#9aa0a6", k=0.03, mat="metal")
    sc.cylinder(ax, n, 0.75, 0.16, 0.05, K["RUST"], k=0.03)
    for i in range(18):
        ang = i * 2 * np.pi / 18
        o = d * np.cos(ang) + w * np.sin(ang)
        t_ = d * -np.sin(ang) + w * np.cos(ang)
        sc.box(ax + o * 2.62 + t_ * 0.15, (0.28, 0.22, 0.09), 0.02, "#c9ccd1", axes=(t_, o), k=0.02, mat="metal")
        if i % 3 == 0:
            sc.sphere(ax + o * 1.7, 0.16, K["RUST"], k=0.04)                                 # rust spots
    sc.box(ax + w * 0.0 + d * 0.1, (0.35, 0.2, 0.11), 0.03, K["FIRE"], axes=(w, d), k=0.02)  # brand sticker
    # sharpened kickstand welded on as the spike, past the blade
    s0 = tc + n * 1.1 + d * 1.0
    sc.capsule(s0, ax + d * 3.6 + n * 0.3, 0.32, 0.1, K["SCRAP"], k=0.04, mat="metal")
    sc.sphere(s0, 0.42, K["SCRAP_DK"], k=0.1)
    # bent handlebar for the hook, its grip rubber still on
    h0 = tc - w * 0.4
    pts = [h0, h0 - w * 1.4 + d * 0.3, h0 - w * 2.4 - d * 0.4, h0 - w * 2.6 - d * 1.6]
    sc.chain(pts, [0.3, 0.3, 0.3, 0.3], K["CHROME"], k=0.06, mat="metal")
    sc.capsule(pts[2] - d * 0.1, pts[3] - d * 0.2, 0.42, None, K["RUBBER"], k=0.04, noise=(0.02, 10, 2))
    sc.capsule(pts[1], pts[1] + d * 0.8 - w * 0.6, 0.12, 0.1, K["SCRAP"], k=0.03)             # brake lever
    # the old headlamp on the clamp, and a little round mirror on a stalk
    hl = tc + w * 1.1 + d * 0.4
    sc.cylinder(hl, d, 0.75, 0.45, 0.2, K["CHROME"], k=0.04, mat="metal")
    sc.cylinder(hl + d * 0.45, d, 0.58, 0.06, 0.04, "#e8e2b8", k=0.02, mat="gloss")
    m0 = tc - n * 0.8
    m1 = m0 - n * 1.2 - d * 1.0 + w * 0.6
    sc.capsule(m0, m1, 0.17, None, K["SCRAP_DK"], k=0.03)
    sc.cylinder(m1 - n * 0.3, unit(-n + w * 0.4), 0.55, 0.08, 0.05, K["CHROME"], k=0.03, mat="metal")
    q = tc - w * 0.3 - d * 0.4 + n * 0.5                                                     # streamer of rag
    sc.chain([q, q - Z * 0.9 - d * 0.5, q - Z * 1.7 - d * 1.3, q - Z * 2.2 - d * 2.3], [0.3, 0.28, 0.24, 0.2],
             "#a83020", k=0.08, noise=(0.03, 6, 0))
    return ax


def rd_halberd(sc):
    """Biker charging on foot like a jouster, the fork-halberd couched tight under his right arm and levelled at
    whoever is in front, left fist steadying it far up the pipe; leaning into the run with the back foot just off
    the ground, grinning like a maniac behind his goggles."""
    K = rd.K
    RUN = (((-2.0, 3.0, 10.2), (-2.3, 6.2, 7.2), (-0.2, -0.4, -1)), ((2.2, -3.6, 9.8), (2.5, -4.6, 4.1), (0.3, -1, 0)))
    f = rd.raider(sc, 205, "#6e4630", legs=RUN, build="heavy", lean=0.42, twist=-0.45, drop=1.0, head_turn=0.35,
                  head_tilt=-0.2, roll=0.05, lifted=R)
    f.trousers(K["CLOTH"], thick=0.24)
    kn, an = f.J["kneeR"], f.J["ankleR"]
    rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["SCRAP"], free={R: -np.cross(unit(kn - an), (1, 0, 0))})
    f.torso(colour=K["CLOTH"])
    f.shirt("#3a4a5a", thick=0.18, noise=(0.05, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER"], open_=0.8)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    rd.chain(sc, f.t(-1.6, -1.8, 17.1), f.t(-2.6, 0.4, 15.8), 0.2, K["CHROME"])
    d = unit(rot(f, (0.22, -1.0, -0.1)))
    gR = f.J["shoulderR"] + rot(f, (1.0, -2.6, -3.4))
    gL = lead(f, gR, d, 3.4)
    grip(f, R, gR, d, pole=(-1, 0.6, -0.4))
    grip(f, L, gL, d, pole=(1, 0.2, -1))
    a = gR - d * 5.6
    top = gL + d * 5.0
    for sd in (R, L):
        f.wraps(sd, K["RUBBER"], 0.5)
    rd.hubcap_pauldron(sc, f, L, spike=True)
    ax = fork_halberd(sc, a, top, rot(f, (-0.3, 0, 1)), np.random.default_rng(205))
    print(f"  rd fork axle {np.round(ax, 1)} butt {np.round(a, 1)}")
    f.head()
    rd.knit_brows(sc, f, "#1a1210", 1.2)
    snarl(sc, f, gape=0.45, width=0.65)
    rd.goggles(sc, f, on_eyes=True)
    f.beard("moustache", "#3a2a1a", length=0.9)
    rd.bandana(sc, f, "#a83020")
    return f


# ---------------------------------------------------------------- raiders: engine-block sledge, top of the swing
def block_sledge(sc, a, b, w):
    """Sledgehammer from junk: a scaffold-pipe haft with a handlebar grip, and for a head a little two-cylinder
    engine block welded on across it: finned barrels with spark plugs sticking out of the heads, a rusty pulley on
    one end and a cracked sump."""
    K = rd.K
    d, w, n = frame(b - a, w)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.5, None, K["SCRAP"], k=0.03, mat="metal", noise=(0.02, 6, 0))
    sc.capsule(a - d * 0.3, a + d * 2.6, 0.62, 0.6, K["RUBBER"], k=0.04, noise=(0.02, 14, 2))  # handlebar grip
    for t in np.arange(0.35, 0.55, 0.03):
        sc.torus(a + d * Ls * t, d, 0.55, 0.08, colour=K["CLOTH"], k=0.03)
    sc.capsule(b - d * 2.0 + n * 0.5, b + n * 0.5, 0.18, None, K["SCRAP_DK"], k=0.04)        # gusset strap
    hc = b + d * 1.4
    sc.box(hc, (2.3, 1.2, 1.1), 0.25, K["RUST"], axes=(w, d), k=0.05, noise=(0.03, 6, 0))   # block
    sc.box(hc - d * 1.2, (2.0, 0.35, 0.9), 0.2, K["SCRAP_DK"], axes=(w, d), k=0.05)          # sump
    sc.sphere(b + d * 0.1, 0.8, K["SCRAP_DK"], k=0.15, noise=(0.06, 8, 0))                  # weld
    for s_ in (-1, 1):                                                                       # finned barrels
        bc = hc + w * s_ * 1.0 + d * 1.6
        sc.cylinder(bc, d, 0.85, 0.9, 0.1, K["SCRAP"], k=0.05, mat="metal")
        for t in (-0.6, -0.2, 0.2, 0.6):
            sc.cylinder(bc + d * t, d, 1.05, 0.07, 0.03, K["SCRAP"], k=0.02, mat="metal")
        sc.box(bc + d * 1.05, (0.85, 0.25, 0.85), 0.15, K["SCRAP_DK"], axes=(w, d), k=0.04)   # head
        sc.capsule(bc + d * 1.3, bc + d * 2.1, 0.22, None, "#e8e2d4", k=0.03, mat="gloss")    # spark plug
        sc.capsule(bc + d * 2.1, bc + d * 2.6, 0.14, 0.12, K["CHROME"], k=0.03, mat="metal")
    sc.cylinder(hc + w * 2.5, w, 0.95, 0.22, 0.08, K["RUST"], k=0.04)                        # pulley
    sc.torus(hc + w * 2.5, w, 0.8, 0.12, colour=K["RUBBER"], k=0.02)
    sc.box(hc - w * 2.4, (0.15, 0.9, 0.8), 0.1, K["SCRAP"], axes=(w, d), k=0.05, mat="metal")  # flat striking plate
    return hc


def rd_hammer(sc):
    """Road-gang wrecker at the top of the swing: planted wide, back arched, both fists high above her head on
    an engine-block sledgehammer whose head hangs down behind her shoulders, about to bring it over onto a
    traffic cone; roaring, mohawk up."""
    K = rd.K
    drop = 2.0
    legs = stance(drop, 1.12, (((-3.8, 2.2, 4.1), (-0.8, -1, 0.1), (-0.45, -1, 0)),
                               ((3.2, -2.6, 4.1), (0.6, -1, 0.2), (0.45, -1, 0))), female=True)
    f = rd.raider(sc, 206, "#c8946a", legs=legs, build="avg", female=True, lean=-0.22, twist=-0.35, drop=drop,
                  head_turn=0.35, head_tilt=-0.1, roll=0.08, lips="#8a3a3a")
    f.trousers(K["LEATHER_DK"], thick=0.22)
    rd.boots(f, K["LEATHER"], height=0.6, cuff=K["SCRAP"])
    f.torso(colour=K["LEATHER"])
    f.shirt(K["LEATHER"], thick=0.2, to_hips=False)
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.4, hem=19.0)
    f.belt(17.6, K["LEATHER_DK"], K["CHROME"])
    # fists up above her left ear, the haft running behind her head and out past the right shoulder to the head
    d = unit(rot(f, (-0.78, 0.52, -0.2)))
    gL = f.J["head"] + rot(f, (2.4, 1.9, 2.3))
    gR = gL + d * 1.8
    grip(f, L, gL, d, flip=True, pole=(1, 0.2, 0.2))
    grip(f, R, gR, d, flip=True, pole=(-1, 0.2, -0.4))
    a = gL - d * 0.8
    b = gL + d * 9.4
    print(f"  rd haft-head gap {seg_gap(a, b, f.J['head']):.2f}")
    rd.spiked_band(sc, f, R, K["LEATHER_DK"], at=0.3, n=5)
    rd.sign_pauldron(sc, f, L)
    hc = block_sledge(sc, a, b, rot(f, (1, 0, 0)))
    print(f"  rd sledge head {np.round(hc, 1)}")
    cone = np.array([1.6, -7.2, GROUND])                      # the traffic cone she is about to flatten
    sc.cylinder(cone + Z * 0.15, Z, 1.6, 0.15, 0.08, "#d8501a", k=0.04)
    sc.cone(cone[0], cone[1], cone[2] + 0.2, cone[2] + 3.6, 1.1, 0.3, "#d8501a", k=0.05)
    for z in (1.2, 2.2):
        sc.torus(cone + Z * z, Z, 0.95 - 0.22 * z, 0.12, colour="#e8e4d8", k=0.03)
    rd.spiked_collar(sc, f, spikes=7)
    f.head()
    f.brows("#1a1210", 0.8)
    with sc.dense(1.4):
        sc.ellipsoid(f.hp(0, 0.15, 0.3), (1.48, 1.72, 1.78), "#2a1a14", k=0.1, sharp=0.95,
                     clip=((0, 0, -1), f.hp(0, 0, 0.25)), clip2=(unit(f.hp(0, -1, 0.4) - f.J["head"]), f.hp(0, -1.2, 0)))
    rd.mohawk(sc, f, "#3a8a9a", 1.3)
    rd.war_paint(sc, f, "#2a4a7a")
    rd.goggles(sc, f, on_eyes=False)
    return f


# ---------------------------------------------------------------- marines: boarding hook, levelled on guard
def boarding_hook(sc, a, top, w):
    """Marine boarding polearm: a black polymer haft in knurled sections joined at grey threaded collars, and a
    compact gunmetal head: a narrow chisel blade, a long boarding hook curling back toward the wielder, a short
    spike, a tiny red status lamp in the socket."""
    M = mr.M
    d, w, n = frame(top - a, w)
    Ls = np.linalg.norm(top - a)
    sc.capsule(a, top, 0.44, None, M["GUN_LT"], k=0.03, mat="metal")
    for t in np.linspace(0, 1, 5)[1:-1]:
        sc.cylinder(a + d * Ls * t, d, 0.54, 0.35, 0.08, M["BLACK"], k=0.03, mat="metal")
    for t0, t1 in ((0.04, 0.2), (0.42, 0.6)):
        for t in np.arange(t0, t1, 0.012):
            sc.torus(a + d * Ls * t, d, 0.46, 0.07, colour=M["TAN"], k=0.02)
    sc.capsule(a - d * 0.3, a + d * 0.6, 0.55, 0.5, M["GUN_LT"], k=0.04, mat="metal")        # butt cap
    sc.capsule(top - d * 1.0, top + d * 1.6, 0.6, 0.5, M["GUN"], k=0.04, mat="metal")         # socket
    sc.sphere(top + n * 0.55, 0.16, M["LENS"], k=0.02, mat="glow")                            # status lamp
    c = top + d * 1.0
    blade(sc, c, d, w, 2.4, 1.9, M["GUN_LT"], "#9aa09a", thick=0.14, mat="metal")
    hk = [c - w * 0.2 + d * 0.3, c - w * 1.4 + d * 0.6, c - w * 2.3 - d * 0.2, c - w * 2.2 - d * 1.4,
          c - w * 1.4 - d * 1.9]
    sc.chain(hk, [0.36, 0.33, 0.3, 0.26, 0.18], M["GUN"], k=0.05, sharp=1.0, mat="metal")
    spike(sc, c + d * 0.5, d, 3.0, 0.34, M["GUN"], mat="metal")
    return c - w * 1.5 - d * 0.8                                                             # the hook's throat


def ma_halberd(sc):
    """Boarding marine stalking in on guard: left boot forward, knees bent and shoulders hunched over the haft, the
    right fist locked at his hip on the butt end and the left fist far up the haft, the hook-and-spike head levelled
    at the enemy's chest, blade up; helmet low, rifle slung."""
    M = mr.M
    drop = 2.6
    legs = stance(drop, 1.12, (((-2.2, 3.4, 4.1), (-0.4, -1, 0.2), (-0.45, -0.9, 0)),
                               ((2.0, -3.4, 4.1), (0.3, -1, 0.45), (0.1, -1, 0))))
    f = mr.marine(sc, 207, legs, drop=drop, lean=0.22, twist=-0.4, head_turn=0.3, head_tilt=0.12)
    d = unit((-0.4, -1, 0.34))                          # levelled forward and a little up, across his front
    gR = f.J["shoulderR"] + rot(f, (0.4, -1.6, -5.0))   # rear fist at the hip
    gL = gR + d * 4.6                                   # lead fist out in front
    grip(f, R, gR, d, pole=(-1, 0.6, -0.8))
    grip(f, L, gL, d, pole=(0.6, -0.3, -1))
    a = gR - d * 2.2
    top = gL + d * 7.2
    mr.finish(sc, f, 207, web_kw=dict(pouches=2, canteen=True))
    boarding_hook(sc, a, top, (0, 0, 1))
    mr.mr_rifle(sc, f.t(0.2, 2.75, 21.0), unit(rot(f, (0.72, 0.05, -0.68))), rot(f, (0, 1, 0)))
    strap(sc, f, M["WEB"], side=1)
    print(f"  ma halberd butt {np.round(a, 1)} head {np.round(top, 1)} haft {np.linalg.norm(top - a):.1f}")
    return f


# ---------------------------------------------------------------- marines: breaching hammer, wound back
def breach_hammer(sc, a, b, w):
    """Breaching sledge: a black haft wrapped in olive tape, a square gunmetal head with a flat striking face and a
    splitting wedge behind, a rubber shock collar and a lanyard loop at the butt."""
    M = mr.M
    d, w, n = frame(b - a, w)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.46, None, M["BLACK"], k=0.03, mat="metal")
    for t0, t1 in ((0.0, 0.3), (0.58, 0.68)):
        sc.capsule(a + d * (Ls * t0 + 0.3), a + d * Ls * t1, 0.53, None, M["TAN"], k=0.03, noise=(0.02, 12, 2))
    sc.capsule(a - d * 0.3, a + d * 0.3, 0.6, None, M["GUN_LT"], k=0.04, mat="metal")
    sc.torus(a - d * 0.7, n, 0.5, 0.1, colour=M["WEB"], k=0.03)                                # lanyard
    sc.capsule(b - d * 1.6, b - d * 0.4, 0.62, 0.6, M["POLY"], k=0.04)                         # shock collar
    hc = b + d * 0.7
    sc.box(hc, (2.4, 0.95, 0.95), 0.15, M["GUN"], axes=(w, d), k=0.05, mat="metal")
    sc.box(hc + w * 2.3, (0.25, 1.1, 1.1), 0.1, M["GUN_LT"], axes=(w, d), k=0.04, mat="metal")  # striking face
    sc.box(hc - w * 2.6, (0.6, 0.85, 0.3), 0.1, M["GUN_LT"], axes=(w, d), k=0.05, mat="metal")  # wedge
    sc.box(hc + n * 0.98, (1.2, 0.5, 0.04), 0.02, M["OLIVE"], axes=(w, d), k=0.02)              # stencil patch
    return hc


def ma_hammer(sc):
    """Marine wound right back for a flat sidearm swing with a breaching sledge: side-on in a wide stance, weight
    sunk on the back leg, both fists choked together by the right shoulder and the head cocked up behind, eyes
    fixed on the target over the front shoulder."""
    M = mr.M
    drop = 2.4
    legs = stance(drop, 1.12, (((-3.4, 2.0, 4.1), (-0.8, -1, 0.1), (-0.8, -0.6, 0)),
                               ((3.6, -1.6, 4.1), (0.4, -1, 0.3), (0.4, -1, 0))), female=True)
    f = mr.marine(sc, 208, legs, drop=drop, female=True, build="avg", lean=0.1, twist=-0.5, head_turn=0.65,
                  head_tilt=0.05)
    gR = f.J["shoulderR"] + rot(f, (1.0, -2.4, -2.4))
    d = unit(rot(f, (-0.85, 0.4, 0.45)))
    gL = gR - d * 1.5  # the left fist below the right toward the butt, out in front of her chest
    grip(f, R, gR, d, pole=(-1, 0.3, -1))
    grip(f, L, gL, d, pole=(0.6, -1, -1))
    a = gL - d * 1.0
    b = gR + d * 12.0
    mr.finish(sc, f, 208, web_kw=dict(pouches=2, canteen=False))
    hc = breach_hammer(sc, a, b, rot(f, (0, -1, 0.2)))
    print(f"  ma hammer head {np.round(hc, 1)}")
    return f


# ---------------------------------------------------------------- power armour: energy halberd, overhead chop
def energy_halberd(sc, a, top, w):
    """Heavy power halberd: gunmetal haft with olive armour sleeves and orange trim, a thick collar with a cyan
    reactor cell, a broad steel blade whose edge is a cyan power field, a hooked back fluke and a spike with
    glowing channels."""
    A = pa.A
    d, w, n = frame(top - a, w)
    Ls = np.linalg.norm(top - a)
    sc.capsule(a, top, 0.52, None, A["GUN"], k=0.03, mat="metal")
    for t0, t1 in ((0.0, 0.1), (0.62, 0.75)):
        sc.capsule(a + d * Ls * t0, a + d * Ls * t1, 0.7, 0.7, A["PLATE"], k=0.05)
        sc.torus(a + d * Ls * t1, d, 0.7, 0.12, colour=A["ACC"], k=0.03)
    for t in np.arange(0.18, 0.5, 0.016):
        sc.torus(a + d * Ls * t, d, 0.55, 0.08, colour=A["BRONZE_DK"], k=0.02)
    sc.capsule(a - d * 0.4, a, 0.6, 0.4, A["PLATE_DK"], k=0.05)
    hc = top + d * 0.6
    sc.box(hc, (0.85, 1.3, 0.85), 0.2, A["GUN_LT"], axes=(w, d), k=0.05, mat="metal")
    sc.torus(top - d * 0.9, d, 0.7, 0.14, colour=A["ACC"], k=0.03)
    for s_ in (-1, 1):
        sc.cylinder(hc + n * s_ * 0.88, n, 0.4, 0.06, 0.03, A["CORE"], k=0.02, mat="glow")
    c = hc + d * 0.7
    blade(sc, c, d, w, 5.2, 3.6, A["BLADE"], A["CORE"], thick=0.18, mat="metal")
    sc.capsule(c + w * 0.6 - d * 1.2, c + w * 2.2 - d * 1.3, 0.09, None, A["ACC"], k=0.02)  # trim line
    fluke(sc, c, d, w, 2.4, A["GUN"], r=0.38, droop=1.2, mat="metal")
    s0 = hc + d * 1.2
    tip = spike(sc, s0, d, 4.6, 0.45, A["GUN_LT"], mat="metal")
    for s_ in (-1, 1):
        sc.capsule(s0 + d * 0.4 + n * s_ * 0.3, s0 + d * 2.6 + n * s_ * 0.18, 0.08, 0.06, A["CORE"], k=0.02,
                   mat="glow")
    return tip


def pa_halberd(sc):
    """Armoured halberdier at the top of an overhead chop: stepping in on the front foot, both gauntlets raised above
    the helm, the halberd cocked back over his head so the glowing blade hangs behind his shoulders."""
    drop = 1.4
    legs = stance(drop, 1.22, (((-2.6, 4.2, 4.1), (-0.5, -1, 0.1), (-0.4, -1, 0)),
                               ((2.8, -3.6, 4.1), (0.4, -1, 0.3), (0.25, -1, 0))))
    with pa.suit(sc, 209, legs, drop=drop, lean=-0.12, twist=0.2, head_turn=-0.15, head_tilt=-0.2) as f:
        gR = f.J["shoulderR"] + rot(f, (-0.3, -1.0, 2.8))          # fists up to the right of the helm
        d = unit(rot(f, (-0.45, 0.5, 0.74)))                       # haft back over the right shoulder
        gL = gR - d * 1.6
        grip(f, R, gR, d, pole=(-1, 0.0, -0.4))
        grip(f, L, gL, d, pole=(1, -0.2, -0.6))
        a = gL - d * 0.5
        top = gR + d * 11.5
        tip = energy_halberd(sc, a, top, rot(f, (0.3, 0.5, -1)))
        pa.finish(sc, f, marks=1)
        print(f"  pa halberd tip {np.round(tip, 1)} haft-helm gap {seg_gap(a, top, f.J['head']):.2f}")
    return f


# ---------------------------------------------------------------- power armour: power maul on the shoulder
def power_maul(sc, a, b, w):
    """Power maul: a thick gunmetal haft with armour sleeves and orange trim, and a great block head across it,
    plated on every face, a cyan field ring round the middle and vent slots."""
    A = pa.A
    d, w, n = frame(b - a, w)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.56, None, A["GUN"], k=0.03, mat="metal")
    sc.capsule(a - d * 0.5, a + d * 0.4, 0.75, 0.62, A["PLATE_DK"], k=0.05)
    for t in np.arange(0.06, 0.4, 0.018):
        sc.torus(a + d * Ls * t, d, 0.6, 0.08, colour=A["BRONZE_DK"], k=0.02)
    sc.capsule(a + d * Ls * 0.55, a + d * Ls * 0.8, 0.72, None, A["PLATE"], k=0.05)
    sc.torus(a + d * Ls * 0.55, d, 0.72, 0.12, colour=A["ACC"], k=0.03)
    hc = b + d * 1.4
    sc.box(hc, (2.6, 1.5, 1.5), 0.3, A["PLATE"], axes=(w, d), k=0.05)
    for s_ in (-1, 1):
        sc.box(hc + w * s_ * 2.5, (0.35, 1.65, 1.65), 0.2, A["GUN_LT"], axes=(w, d), k=0.04, mat="metal")
        sc.box(hc + w * s_ * 1.3, (0.12, 1.58, 1.58), 0.05, A["ACC"], axes=(w, d), k=0.02)
        for t in (-0.6, 0.0, 0.6):
            sc.box(hc + w * s_ * 0.6 + n * 1.52 + d * t, (0.25, 0.08, 0.04), 0.02, A["BAND"], axes=(w, d), k=0.01)
    sc.torus(hc, w, 1.8, 0.16, Rv=1.8, colour=A["CORE"], k=0.02, mat="glow")
    sc.capsule(b - d * 0.4, b + d * 0.4, 0.85, None, A["GUN_LT"], k=0.05, mat="metal")
    return hc


def pa_hammer(sc):
    """Armoured brute striding in with a power maul resting on his right pauldron, the right gauntlet low on the
    haft, the left thrust forward, palm up, beckoning the next one on."""
    from squad import place_hand
    drop = 1.0
    legs = stance(drop, 1.2, (((-1.6, -3.8, 4.1), (-0.3, -1, 0.3), (-0.2, -1, 0)),
                              ((2.2, 3.8, 4.6), (0.4, -1, 0.1), (0.25, -0.6, -0.5))))
    with pa.suit(sc, 210, legs, drop=drop, lean=0.12, twist=-0.25, head_turn=0.25, head_tilt=0.05) as f:
        rest = f.J["shoulderR"] + rot(f, (0.1, 0.6, 2.0))
        gR = f.J["shoulderR"] + rot(f, (0.4, -3.4, -1.6))
        d = unit(rest - gR)
        grip(f, R, gR, d, pole=(-1, 0.4, -0.8))
        place_hand(f, L, f.J["shoulderL"] + rot(f, (0.9, -5.2, 0.4)), rot(f, (0.1, -1, 0.5)), (0, 0, 1), "open",
                   pole=(1, 0.2, -1))
        a = gR - d * 2.0
        b = rest + d * 3.2
        hc = power_maul(sc, a, b, rot(f, (-1, 0.2, 0)))
        pa.finish(sc, f, marks=2)
        print(f"  pa maul head {np.round(hc, 1)}")
    return f


# ---------------------------------------------------------------- cultists: crescent bill, reaping sweep
def crescent_bill(sc, a, top, w):
    """Ritual bill of the Ninth Eye: a black-stained haft spiral-wound with an oxblood ribbon and bound in brass,
    and a great crescent blade, horns turned back toward the haft, with a hooked bill-point at the top, a back
    spike and a brass eye on the socket; a stub of black candle melted onto the socket, wax running down."""
    C = ct.C
    WOOD = "#2a1e18"
    d, w, n = frame(top - a, w)
    Ls = np.linalg.norm(top - a)
    c = top + d * 2.4                                                                        # the crescent's middle
    sc.ellipsoid(c + w * 0.3, (2.7, 4.4, 0.17), C["BLADE"], axes=(w, d), k=0.03, sharp=1.0, mat="metal")
    sc.ellipsoid(c - w * 0.85, (2.7, 4.0, 1.0), None, axes=(w, d), op="s", k=0.05)          # hollow of the crescent
    sc.ellipsoid(c + w * 0.36, (2.7, 4.4, 0.12), "#d8dce0", axes=(w, d), k=0.02, sharp=1.0,
                 clip=(-w, c + w * 2.4), mat="metal")                                        # bright edge
    sc.capsule(c + d * 3.7 + w * 0.3, c + d * 4.6 - w * 0.9, 0.28, 0.12, C["IRON"], k=0.05, mat="metal")  # bill hook
    sc.capsule(top, top + d * 2.0, 0.55, 0.45, C["IRON"], k=0.04, mat="metal")              # socket
    sc.capsule(c, c + w * 1.6, 0.3, 0.26, C["IRON"], k=0.04, mat="metal")                    # crescent's tang
    sc.capsule(c + d * 0.4, c + d * 3.4, 0.36, 0.12, C["IRON"], k=0.04, mat="metal")         # top spike
    sc.capsule(c - w * 0.3, c - w * 1.8 - d * 0.7, 0.28, 0.1, C["IRON"], k=0.04, mat="metal")  # back spike
    sc.capsule(a, top, 0.44, 0.4, WOOD, k=0.04, noise=(0.02, 7, 1))
    sc.capsule(a - d * 0.2, a + d * 1.0, 0.52, 0.48, C["BRASS_DK"], k=0.04, mat="metal")
    u, v = perp_frame(d)
    m = int(Ls * 0.45 / 0.35)
    pts = [a + d * (Ls * 0.4 + i * 0.35) + (u * np.cos(i * 0.9) + v * np.sin(i * 0.9)) * 0.42 for i in range(m)]
    sc.chain(pts, [0.12] * m, C["SEAL"], k=0.03)                                             # ribbon
    bands(sc, a, top, (0.38, 0.86, 0.995), 0.48, C["BRASS"], mat="metal")
    sc.ellipsoid(top + d * 1.0 + n * 0.55, (0.45, 0.3, 0.15), C["BRASS"], axes=(d, w), k=0.03, mat="metal")
    sc.sphere(top + d * 1.0 + n * 0.68, 0.14, C["SEAL"], k=0.02)                             # the brass eye
    cn = top + d * 0.6 - n * 0.6 - w * 0.2                                                   # candle stub
    sc.capsule(cn, cn + Z * 1.1, 0.3, 0.28, "#2a2224", k=0.05)
    for i in range(3):
        q = cn + Z * 0.9 + np.array([np.cos(i * 2.1), np.sin(i * 2.1), 0]) * 0.28
        sc.chain([q, q - Z * 0.6, q - Z * 1.2 + d * 0.1], [0.12, 0.1, 0.12], C["WAX"], k=0.05)
    sc.capsule(cn + Z * 1.15, cn + Z * 1.75, 0.13, 0.04, C["FLAME"], k=0.04, mat="glow")
    return c


def ct_halberd(sc):
    """Masked reaper of the Ninth Eye bent low into a sweep, the crescent bill swung round from his right across
    the ground before him, its blade skimming the floor at the far left of the stroke; lunged out to the left,
    robe swirling, free elbow high."""
    drop = 3.4
    legs = stance(drop, 1.0, (((-2.6, 4.2, 4.1), (-0.6, -1, 0.1), (-0.3, -1, 0)),
                              ((5.2, -1.6, 4.1), (1, -0.6, 0.2), (0.8, -0.6, 0))), female=True)
    f = ct.cultist(sc, 211, legs, drop=drop, female=True, lean=0.6, twist=0.6, head_turn=0.2, head_tilt=0.25)
    tgt = np.array([5.0, -8.8, GROUND + 4.6])                     # the crescent's middle, low over the floor
    gR = f.J["shoulderR"] + rot(f, (1.4, -3.2, -4.6))
    d0 = unit(tgt - gR)
    gL = lead(f, gR, d0, 3.6)
    grip(f, R, gR, d0, pole=(-1, 0.6, -0.2))
    grip(f, L, gL, d0, pole=(1, 0.4, -0.6))
    top = tgt - d0 * 2.4
    a = gR - d0 * 2.6
    ct.finish(sc, f)
    c = crescent_bill(sc, a, top, (1, 0, -0.3))
    print(f"  ct crescent centre {np.round(c, 1)}")
    return f


# ---------------------------------------------------------------- cultists: executioner's maul, dragged
def ritual_maul(sc, a, b, w):
    """The executioner's maul: a black haft with a rope grip and an iron ring pommel, and a great black-iron head
    bound in brass, a brass eye boss on each face, a short chain of bone charms hanging off it."""
    C = ct.C
    WOOD = "#2a1e18"
    d, w, n = frame(b - a, w)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.48, 0.5, WOOD, k=0.04, noise=(0.02, 7, 1))
    for t in np.arange(0.06, 0.3, 0.014):
        sc.torus(a + d * Ls * t, d, 0.5, 0.08, colour=C["ROPE"], k=0.03)
    sc.torus(a - d * 0.6, n, 0.55, 0.16, colour=C["IRON"], k=0.03, mat="metal")              # ring pommel
    sc.capsule(a - d * 0.2, a + d * 0.3, 0.58, None, C["IRON"], k=0.04, mat="metal")
    hc = b + d * 1.2
    sc.box(hc, (2.4, 1.3, 1.3), 0.25, C["IRON"], axes=(w, d), k=0.05, mat="metal", noise=(0.03, 6, 0))
    for s_ in (-1, 1):
        sc.box(hc + w * s_ * 1.7, (0.18, 1.4, 1.4), 0.08, C["BRASS_DK"], axes=(w, d), k=0.03, mat="metal")
        sc.cylinder(hc + w * s_ * 2.5, w, 0.75, 0.15, 0.08, C["BRASS"], k=0.03, mat="metal")
        sc.sphere(hc + w * s_ * 2.62, 0.3, C["SEAL"], k=0.03)
    sc.capsule(b - d * 1.6, b, 0.62, 0.65, C["BRASS_DK"], k=0.04, mat="metal")
    return hc


def altar(sc, c, C, rng):
    """A squat altar stone daubed with the third eye, split by the blow: a dark crack across the top, chips at the
    foot, two stubby candles on the back corners."""
    c = np.asarray(c, float)
    top = c + Z * 2.7
    sc.box(c + Z * 1.35, (2.3, 1.7, 1.35), 0.3, "#6a6460", k=0.05, noise=(0.04, 5, 0))
    sc.box(top + Z * 0.05, (2.45, 1.85, 0.2), 0.12, "#7a7470", k=0.05)
    sc.chain([top + (-2.4, 0.3, 0.3), top + (-1.0, -0.2, 0.32), top + (0.3, 0.4, 0.32), top + (2.4, -0.3, 0.3)],
             [0.14, 0.16, 0.16, 0.12], "#1a1414", k=0.02)                                   # the crack
    sc.chain([top + (-2.4, 0.3, 0.0), top + (-2.5, 0.2, -1.6)], [0.12, 0.08], "#1a1414", k=0.02)
    sc.torus(c + (0, -1.75, 1.5), (0, 1, 0), 0.6, 0.1, Rv=0.35, colour=C["SEAL"], k=0.02)   # painted eye
    sc.sphere(c + (0, -1.8, 1.5), 0.2, C["SEAL"], k=0.02)
    for i in range(5):                                                                       # chips at the foot
        a = rng.uniform(0, 2 * np.pi)
        p = c + np.array([np.cos(a) * 2.9, np.sin(a) * 2.3, 0.25])
        sc.box(p, (0.4, 0.3, 0.25), 0.08, "#6a6460", k=0.04)
    for x in (-1.8, 1.8):
        q = top + (x, 1.2, 0.2)
        sc.capsule(q, q + Z * 1.0, 0.3, 0.28, C["WAX"], k=0.05)
        sc.chain([q + Z * 0.9 + (0.28, 0, 0), q + (0.32, 0, 0.3), q + (0.4, 0, -0.1)], [0.1, 0.1, 0.12], C["WAX"],
                 k=0.05)
        sc.capsule(q + Z * 1.1, q + Z * 1.7, 0.13, 0.04, C["FLAME"], k=0.04, mat="glow")
    return top + Z * 0.25


def ct_hammer(sc):
    """Cult executioner at the top of his swing over an altar stone: braced on bent knees, both fists cocked up before
    his right shoulder on the haft, the great maul hoisted high above the stone at the instant before it comes down (the
    stone already split by earlier blows); a black candle stuck to the maul's head with its own wax, still burning."""
    C = ct.C
    drop = 2.2
    legs = stance(drop, 1.1, (((-3.0, 3.8, 4.1), (-0.8, -1, 0.1), (-0.4, -1, 0)),
                              ((3.2, -2.6, 4.1), (0.6, -1, 0.3), (0.45, -1, 0))))
    f = ct.cultist(sc, 212, legs, drop=drop, build="heavy", lean=-0.08, twist=0.0, head_turn=0.0, head_tilt=0.3)
    face = altar(sc, (-2.6, -7.6, GROUND), C, np.random.default_rng(212))
    gR = f.J["shoulderR"] + rot(f, (1.0, -2.0, 2.0))             # fists cocked up before the right shoulder
    hc = face + np.array([1.0, 3.4, 26.0])                        # the head hoisted high over the stone
    d = unit(hc - gR)
    hw = frame(d, -Z)[1]                                          # striking face turned down toward the stone
    gL = gR - d * 1.7
    grip(f, R, gR, d, pole=(-1, 0.6, -0.4))
    grip(f, L, gL, d, pole=(1, 0.2, -0.8))
    a = gL - d * 0.9
    b = hc - d * 1.2
    ct.finish(sc, f)
    hc = ritual_maul(sc, a, b, hw)
    hn = np.cross(d, hw)                                          # candle stuck on the head's uppermost face
    up = max((hn, -hn, -hw), key=lambda v: v[2])
    q = hc + up * 1.3 - hw * 1.2
    sc.capsule(q, q + Z * 1.3, 0.34, 0.3, "#2a2224", k=0.05)
    for i in range(3):
        p = q + Z * 0.9 + np.array([np.cos(i * 2.1), np.sin(i * 2.1), 0]) * 0.3
        sc.chain([p, p - Z * 0.6, p - Z * 1.0], [0.14, 0.12, 0.14], C["WAX"], k=0.06)
    sc.capsule(q + Z * 1.4, q + Z * 2.0, 0.14, 0.04, C["FLAME"], k=0.04, mat="glow")
    print(f"  ct maul head {np.round(hc, 1)} above stone {hc[2] - face[2]:.1f} haft {np.linalg.norm(b - a):.1f} "
          f"grip reach L {np.linalg.norm(gL - f.J['shoulderL']):.1f} R {np.linalg.norm(gR - f.J['shoulderR']):.1f}")
    return f


POLEARMS_A = {"lg_halberd": lg_halberd, "lg_hammer": lg_hammer, "sq_halberd": sq_halberd, "sq_hammer": sq_hammer,
              "rd_halberd": rd_halberd, "rd_hammer": rd_hammer, "ma_halberd": ma_halberd, "ma_hammer": ma_hammer,
              "pa_halberd": pa_halberd, "pa_hammer": pa_hammer, "ct_halberd": ct_halberd, "ct_hammer": ct_hammer}
